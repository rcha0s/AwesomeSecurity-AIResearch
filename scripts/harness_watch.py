#!/usr/bin/env python3
"""
harness_watch.py - between scans, catch a new harness-engineering post early.

Rohan, 2026-12-07: building and tuning your own harness from the labs' latest research is
one of the main things the pipeline must catch early. The daily scan runs once a day on the
Mac, so a post published just after it waits up to a day. This watch is the fast path that
needs no model and no Mac: a GitHub Actions job (.github/workflows/harness-watch.yml, every
3 hours) reads the registered feeds named in config.yaml `limits.harness_watch_sources`,
keeps items of the last `harness_watch_days` days that name a `batch_eff_terms` phrase, and
drops what the pools, the archive or an entry's covering sources already hold
(`held_urls`). The feeds are a hand-picked allowlist, so no source-rank floor applies.

Besides the feeds, three lanes that are not feeds (Hacker News stories, new repos of lab GitHub
organizations, new Hugging Face Spaces from the keyless Hub API) are tagged `radar` by this
module's own fetchers only, never read from a feed.

With --alert, each new post opens one GitHub issue labelled `harness-radar` (at most
`harness_watch_max` a run and `harness_watch_daily_max` in 24 hours), so Rohan is notified within hours. One issue per post: its body
carries a key built from the post's URL, and a URL already in any harness-radar issue (open
or closed) never opens a second. Nothing is written to the pools or the site here.

Every issue gets an outcome (Rohan, 2026-12-28: "why are these just being dumped in there and
nothing happening about it?"). The scan's `pre` runs --stage: each open issue's link joins the
candidates tagged `watch_issue`, and select_batch.py gives those their own slots
(`batch_watch_max`), so the session judges them. This job then closes an issue when the
pipeline holds its link, or as "not planned" after `watch_issue_days` when no scan kept it.
Only issues the Actions bot opened are read or closed (`hot_watch.bot_issues`).

It also checks that no Anthropic or OpenAI research post was missed (Rohan, 2026-12-26:
"never miss them"): `lab_candidates` reads those labs' own listings and any research post
still not in the pipeline `priority_labs.miss_after_days` days after it was published opens a
"Missed lab post" issue the same way.

The issue is public, so it carries only what the feed already published: the headline (plain
text, no markup, no @mentions) and an https link. No model runs here and nothing is logged
beyond those public headlines. If no watched source answers, the job exits non-zero so the
failure shows in Actions.

Usage:
    python scripts/harness_watch.py            # print what is new
    python scripts/harness_watch.py --alert    # ...and open an issue for each; close the settled
    python scripts/harness_watch.py --resolve [--dry-run]  # only close (or list) the settled
    python scripts/harness_watch.py --stage    # stage the open issues' links for this scan
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import timedelta
from urllib.parse import urlparse

import aggregate as agg
import common as c
import hot_incidents as hot
import hot_watch as hw
import ingest_sitemap as ism
import requests
import select_batch as sb
import sources_registry as sr
import streams

HN_URL = "https://hn.algolia.com/api/v1/search_by_date"
SPACES_URL = "https://huggingface.co/api/spaces"  # the keyless Hub API
SPACE_PART = r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}"  # one half of a Hub id: it becomes a path
SPACE_ID_RE = re.compile(f"{SPACE_PART}/{SPACE_PART}")
DAY_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
ORG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{0,38}$")  # a GitHub login: it becomes a path
REPO_RE = re.compile(r"^[A-Za-z0-9._-]{1,100}$")
# Set only by this module's own fetchers, never read from a feed.
RADARS = ("hn", "org", "space", "lab")
LABEL = "harness-radar"
KEY_RE = re.compile(
    r"^<!-- harness-key: ([a-f0-9]{16}) -->$", re.M
)  # a whole line: a link cannot forge one
DEFAULT_DAYS = 3
DEFAULT_MAX = 5
DEFAULT_DAILY_MAX = 10
DEFAULT_MISSED_MAX = 2
DEFAULT_SPACE_MAX = 1  # Space alerts a run


def watch_sources(conf: c.Config) -> list[dict]:
    """The active registry rows named in `limits.harness_watch_sources`."""
    wanted = [
        str(x) for x in (conf.limits.get("harness_watch_sources") or []) if isinstance(x, str)
    ]
    by_id = {s["id"]: s for s in sr.load_sources() if s.get("active", True) is not False}
    for missing in (i for i in wanted if i not in by_id):
        print(f"harness watch: watch source {missing} is not an active registry source")
    return [by_id[i] for i in wanted if i in by_id]


inert = hw.inert


def link_ok(url: str) -> bool:
    """An https link with printable ASCII only, no userinfo (`https://github.com@evil.example`
    reads as GitHub and goes to evil.example) and no backslash, on top of `hot._https`."""
    host = urlparse(url).netloc
    return bool(
        hot._https(url)
        and re.fullmatch(r"https://[\x21-\x7e]+", url)
        and "@" not in host
        and "\\" not in url
    )


def ident(url: str) -> str:
    """What names a post: the normalized URL without `www.`, and a GitHub link collapsed to
    owner/repo (a repo and its /tree/main page are one item). Equal to `normalize_url` for
    every other URL, so the keys of issues already opened do not change."""
    norm = c.normalize_url(url).replace("://www.", "://", 1)
    parts = urlparse(norm)
    if parts.hostname == "github.com":
        segs = [s for s in parts.path.split("/") if s]
        if len(segs) >= 2:
            return f"https://github.com/{segs[0]}/{segs[1]}"
    return norm


def key_for(url: str) -> str:
    return hashlib.sha256(ident(url).encode()).hexdigest()[:16]


def missed_key(url: str) -> str:
    """Its own key: the "Harness:" issue a post got on day 0 ("the next scan ingests it")
    must not silence the "Missed lab post" issue when the scan then did not."""
    return hashlib.sha256(f"missed:{ident(url)}".encode()).hexdigest()[:16]


def swamps(cand: dict) -> bool:
    """A GitHub repo or a Hacker News item: their volume would swamp the watch. Not
    github.blog, which newsworthy.publisher also files under GitHub."""
    sid = str(cand.get("source_id") or "")
    host = urlparse(str(cand.get("source_url") or "")).hostname or ""
    return (
        sid.split(":", 1)[0] in ("github_query", "github_user", "hackernews")
        or cand.get("discovered_via") == "hackernews"
        or host in ("github.com", "www.github.com", "news.ycombinator.com")
    )


def detect(cands: list[dict], conf: c.Config, known: set[str]) -> list[dict]:
    """New harness posts among `cands`, newest first: [{key, title, url, source, published}].
    The watched feeds are a hand-picked allowlist, so there is no rank floor (a source's rank
    decays with its hit rate and would mute half the list); an item needs a `batch_eff_terms`
    phrase, an independent publisher (not GitHub or HN) and a link `hot_incidents._https`
    accepts (https, no whitespace, quotes, angle brackets or backticks), one item per URL."""
    out: list[dict] = []
    seen: set[str] = set()
    for cand in cands:
        url = str(cand.get("source_url") or "")
        nurl = ident(url)
        if not link_ok(url) or not nurl or nurl in seen:
            continue
        if nurl in known or c.normalize_url(url) in known:  # held under either spelling
            continue
        text = f"{cand.get('title') or ''} {cand.get('excerpt') or ''}".lower()
        radar = cand.get("radar") in RADARS  # already filtered by its own rule (below)
        lab = cand.get("radar") == "lab"  # a missed lab post counts whatever its wording
        if (c.news_denylist_hit(cand) and not lab) or (swamps(cand) and not radar):
            continue
        if not radar and not sb.lab_terms_hit(text, conf, "batch_eff_terms"):
            continue
        seen.add(nurl)
        out.append(
            {
                "key": missed_key(url) if lab else key_for(url),
                "title": inert(cand.get("title")),
                "url": url,
                "source": inert(cand.get("source_name")),
                "published": str(cand.get("published") or "")[:10],
                "radar": radar and not lab,
                "missed": lab,
                "space": cand.get("radar") == "space",
            }
        )
    # Newest first, but a feed item ahead of a Hacker News or repo item, so the radar lanes
    # cannot use up the per-run and daily caps while a lab's own post waits.
    out.sort(key=lambda x: x["published"], reverse=True)
    # A missed Anthropic or OpenAI post goes ahead of both.
    out.sort(key=lambda x: (not x["missed"], x["radar"]))
    return out


def _term_in(text: str, term: str) -> bool:
    """`term` as a phrase in `text`: its words in order, separated by space, hyphen or
    underscore, the last one a word prefix ("agent harness" finds "Agent-Harnesses" and
    "agent_harness_kit", not "harness for agents"). Names are lowercased by the caller."""
    words = term.lower().split()
    if not words:
        return False
    sep = r"[\s_-]+"
    return bool(re.search(r"(?<![a-z0-9])" + sep.join(map(re.escape, words)), text))


def _strs(conf: c.Config, key: str) -> list[str]:
    return [x.strip() for x in (conf.limits.get(key) or []) if isinstance(x, str) and x.strip()]


def hn_candidates(conf: c.Config, days: int) -> tuple[list[dict], int]:
    """(Hacker News stories of the last `days` days with at least `harness_watch_hn_min_points`
    points whose own title names every word of a `harness_watch_hn_terms` term and that link
    out, as candidate-shaped dicts; how many searches answered). Hacker News was kept out of
    the feed watch because its volume swamps it; the points floor and the title rule are what
    keep it small. Best effort: a failed search is skipped."""
    floor = int(conf.limits.get("harness_watch_hn_min_points", 40))
    since = int((c.utcnow() - timedelta(days=days)).timestamp())
    out: list[dict] = []
    answered = 0
    for term in _strs(conf, "harness_watch_hn_terms"):
        params = {
            "query": term,
            "tags": "story",
            "numericFilters": f"created_at_i>={since},points>={floor}",
            "hitsPerPage": 20,
        }
        try:
            resp = requests.get(
                HN_URL, params=params, timeout=30, headers={"User-Agent": c.HTTP_USER_AGENT}
            )
            resp.raise_for_status()
            hits = resp.json().get("hits") or []
        except Exception as exc:  # noqa: BLE001 - best effort, never fatal
            print(f"harness watch: HN search {term!r} failed: {type(exc).__name__}")
            continue
        answered += 1
        for hit in hits if isinstance(hits, list) else []:
            if not isinstance(hit, dict):
                continue
            title, url = str(hit.get("title") or ""), str(hit.get("url") or "")
            points = hit.get("points") if isinstance(hit.get("points"), int) else 0
            if url and points >= floor and _term_in(title.lower().replace("_", " "), term):
                out.append(
                    {
                        "title": title,
                        "source_url": url,
                        "article_url": url,
                        "source_name": f"Hacker News, {points} points",
                        "published": str(hit.get("created_at") or "")[:10],
                        "radar": "hn",
                    }
                )
    return out, answered


def repo_candidates(conf: c.Config) -> tuple[list[dict], int]:
    """(repos created in the last `harness_watch_repo_days` days by a `harness_watch_orgs`
    organization that have at least `harness_watch_repo_min_stars` stars, are not forks or
    archived, and whose name or description names a `harness_watch_repo_terms` word, as
    candidate-shaped dicts; how many organizations answered). This is what catches a lab's
    new tool repo (openai/mcpfs: created 2026-12-01, 3,000 stars in a week) that no feed
    carries. The link is built here from the validated login and name, not taken from the
    API's URL field. Best effort: a failed organization is skipped."""
    floor = int(conf.limits.get("harness_watch_repo_min_stars", 50))
    window = int(conf.limits.get("harness_watch_repo_days", 10))
    terms = _strs(conf, "harness_watch_repo_terms")
    cutoff = (c.utcnow() - timedelta(days=window)).strftime("%Y-%m-%d")
    out: list[dict] = []
    answered = 0
    for org in _strs(conf, "harness_watch_orgs"):
        if not ORG_RE.fullmatch(org):
            print(f"harness watch: {org!r} is not a GitHub organization login; skipped")
            continue
        try:
            raw = hw._gh(
                f"orgs/{org}/repos?sort=created&direction=desc&per_page=100",
                "--jq",
                ".[] | {n: .name, d: .description, c: .created_at, s: .stargazers_count,"
                " f: .fork, a: .archived} | @json",
            )
        except (RuntimeError, OSError) as exc:  # OSError: no `gh` on this machine
            print(f"harness watch: org {org} failed: {str(exc)[:80]}")
            continue
        answered += 1
        for line in raw.splitlines():
            try:
                row = _row(line)
            except ValueError:
                continue
            name, desc = str(row.get("n") or ""), str(row.get("d") or "")
            stars = row.get("s") if isinstance(row.get("s"), int) else 0
            created = str(row.get("c") or "")[:10]
            text = f"{name} {desc}".lower().replace("_", " ")
            if (
                REPO_RE.fullmatch(name)
                and created >= cutoff
                and stars >= floor
                and not row.get("f")
                and not row.get("a")
                and any(_term_in(text, t) for t in terms)
            ):
                out.append(
                    {
                        "title": f"{org}/{name}: {desc}" if desc else f"{org}/{name}",
                        "source_url": f"https://github.com/{org}/{name}",
                        "article_url": f"https://github.com/{org}/{name}",
                        "source_name": f"GitHub {org}, {stars} stars",
                        "published": created,
                        "radar": "org",
                    }
                )
    return out, answered


def _space_term_in(text: str, term: str) -> bool:
    """`term` as whole words in a Space's id, title or description: its words in order, separated by
    space, hyphen or underscore, an optional plural `s`/`es`, then no letter or digit. Stricter
    than `_term_in` (a word prefix): "harnessing" is not "harness", a common demo-name word
    that would keep every "Harnessing the power of ..." Space with a few likes."""
    words = term.lower().split()
    pattern = r"[\s_-]+".join(map(re.escape, words)) + r"(?:es|s)?(?![a-z0-9])"
    return bool(words and re.search(r"(?<![a-z0-9])" + pattern, text))


def _space_row(row: object, cutoff: str, floor: int, terms: list[str], orgs: tuple) -> dict | None:
    """One Hub API row as a candidate, or None. The id is validated (`author/name`, no `..`)
    and the link is built from it, never from a URL field of the response; a private, gated
    or disabled Space and one created before `cutoff` are dropped. It stays when a `terms`
    phrase is in its id, card title or short description and it has `floor` likes, or when its
    organization is in `orgs[0]` (any new Space) or in `orgs[1]` (a term needed, no likes)."""
    if not isinstance(row, dict):
        return None
    sid = row.get("id")
    if not isinstance(sid, str) or not SPACE_ID_RE.fullmatch(sid) or ".." in sid:
        return None
    created = str(row.get("createdAt") or "")[:10]
    if row.get("private") or row.get("disabled") or row.get("gated"):
        return None
    if not DAY_RE.fullmatch(created) or created < cutoff:
        return None
    likes = row.get("likes") if type(row.get("likes")) is int else 0
    card = row.get("cardData") if isinstance(row.get("cardData"), dict) else {}
    # Most Spaces carry a card title and no short description (seen live 2026-12-26).
    title, desc = (
        card.get(k) if isinstance(card.get(k), str) else "" for k in ("title", "short_description")
    )
    text = f"{sid} {title} {desc}".lower().replace("_", " ")
    named = any(_space_term_in(text, t) for t in terms)
    org = sid.split("/", 1)[0].lower()
    if not (org in orgs[0] or (named and (org in orgs[1] or likes >= floor))):
        return None
    link = f"https://huggingface.co/spaces/{sid}"
    return {
        "title": f"{sid}: {desc or title}" if desc or title else sid,
        "source_url": link,
        "article_url": link,
        "source_name": f"Hugging Face Space, {likes} likes",
        "published": created,
        "radar": "space",
    }


def _orgs(conf: c.Config, key: str) -> set[str]:
    """Hub organization names from config, lowercased; one that is no valid name is dropped."""
    return {o.lower() for o in _strs(conf, key) if SPACE_ID_RE.fullmatch(f"{o}/x")}


def space_candidates(conf: c.Config) -> tuple[list[dict], int]:
    """(new Hugging Face Spaces that look like harness work, as candidate-shaped dicts; how
    many Hub searches answered). The only Hugging Face feed is its blog, so a Space such as
    harness-hub/harness-leaderboard reached us by hand. One search per
    `harness_watch_space_terms` term and one listing per organization in
    `harness_watch_space_orgs` (any new Space) and `harness_watch_space_lab_orgs` (a term is
    needed), newest first, `harness_watch_space_limit` rows each; `_space_row` applies the
    window (`harness_watch_space_days`) and the like floor (`harness_watch_space_min_likes`).
    Best effort: a failed search is skipped."""
    days = int(conf.limits.get("harness_watch_space_days", 10))
    cutoff = (c.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
    floor = int(conf.limits.get("harness_watch_space_min_likes", 5))
    size = max(1, min(int(conf.limits.get("harness_watch_space_limit", 50)), 100))
    terms = _strs(conf, "harness_watch_space_terms")
    orgs = (_orgs(conf, "harness_watch_space_orgs"), _orgs(conf, "harness_watch_space_lab_orgs"))
    asks = [{"search": t} for t in terms] + [{"author": o} for o in sorted(orgs[0] | orgs[1])]
    out: list[dict] = []
    seen: set[str] = set()
    answered = 0
    for ask in asks:
        params = {**ask, "sort": "createdAt", "direction": -1, "limit": size, "full": "true"}
        try:
            resp = requests.get(
                SPACES_URL, params=params, timeout=30, headers={"User-Agent": c.HTTP_USER_AGENT}
            )
            resp.raise_for_status()
            rows = resp.json()
            if not isinstance(rows, list):  # a changed API must read as a dead lane
                raise TypeError("not a list")
        except Exception as exc:  # noqa: BLE001 - best effort, never fatal
            what = next(iter(ask.values()))
            print(f"harness watch: Hub Spaces {what!r} failed: {type(exc).__name__}")
            continue
        answered += 1
        for row in rows[:size]:
            item = _space_row(row, cutoff, floor, terms, orgs)
            if item and item["source_url"] not in seen:
                seen.add(item["source_url"])
                out.append(item)
    return out, answered


def lab_sources(conf: c.Config) -> list[dict]:
    """The active feeds and sitemap sources on a first-tier lab's own site."""
    first = (conf.limits.get("priority_labs") or {}).get("first")
    return [
        s for s in sr.load_sources()
        if s.get("active", True) is not False and s.get("type") in ("rss", "research_index")
        and c.url_under(s.get("url") or s.get("handle"), first)
    ]  # fmt: skip


def lab_candidates(conf: c.Config, held: set[str]) -> tuple[list[dict], int]:
    """(research posts of the first-tier labs that a scan should hold by now and doesn't,
    how many listings were asked). Read from the labs' own feeds and sitemaps, the same way
    the scan reads them, for posts `miss_after_days` to `miss_window_days` old. A page's own
    publish date decides, so a site rebuild that re-dates old posts raises nothing."""
    labs = conf.limits.get("priority_labs") or {}
    sources = lab_sources(conf)
    if not sources:
        return [], 0
    rules = c.load_yaml(c.SOURCES_FILE)["classification"]
    cutoff = c.utcnow() - timedelta(days=int(labs.get("miss_window_days", 10)))
    due = (c.utcnow() - timedelta(days=int(labs.get("miss_after_days", 2)))).strftime("%Y-%m-%d")
    found: list[dict] = []
    for source in (s for s in sources if s["type"] == "rss"):
        feed = agg.feed_from_source(source)
        parsed = agg.parse_feed(feed["url"])
        if not parsed.entries:
            print(f"::warning::harness watch: {source['name']} listed nothing this run")
        for entry in parsed.entries or []:
            if c.in_ingest_window(c.entry_datetime(entry), cutoff, None):
                found.append(agg.build_candidate(entry, feed, rules) or {})
    index = [s for s in sources if s["type"] == "research_index"]
    found += ism.collect(
        rules,
        cutoff,
        sources=index,
        held=held,
        max_pages=int(labs.get("miss_max_pages", 15)),
        deadline_s=float(labs.get("miss_deadline_s", 240)),
    )
    missed = [
        {**x, "radar": "lab"} for x in found
        if c.lab_research(x, conf) and str(x.get("published") or "")[:10] <= due
        and c.normalize_url(x["article_url"]) not in held
    ]  # fmt: skip
    return missed, len(sources)


def held_urls() -> set[str]:
    """What the pipeline already holds: the pools, the archive, every story-ledger source,
    the standing resources, and the covering sources of every entry (a post the scan folded
    into a story as a copy)."""
    urls = set(c.known_urls()) | sb.ledger_urls()
    try:
        urls |= {c.normalize_url(r["url"]) for r in streams.load_resources()}
    except ValueError as exc:  # the render and the gate refuse a bad file; the watch goes on
        print(f"::warning::harness watch: standing resources unreadable: {type(exc).__name__}")
    for entry in c.load_json(c.ARCHIVE_FILE, default=[]) or []:
        if isinstance(entry, dict):
            urls |= {
                c.normalize_url(str(entry.get(k) or "")) for k in ("source_url", "article_url")
            }
    for entry in c.all_pool_entries():
        for src in entry.get("corroborating_sources") or []:
            if isinstance(src, dict):
                urls.add(c.normalize_url(str(src.get("url") or "")))
    urls.discard("")
    return urls


def _next_step(item: dict) -> str:
    if item.get("missed"):  # never closed by age: `settled`
        return (
            "The next daily scan reads it while its page is inside the scan window (7 days)."
            " After that, add it with /add-resource. This issue closes itself only when the"
            " pipeline holds the post."
        )
    out = (
        "The next daily scan reads and judges it. This issue closes itself with the outcome:"
        " in the pipeline, or not kept."
    )
    if item.get("space"):
        out += " A Space worth keeping for good belongs in data/resources.json."
    return out


def issue_body(item: dict) -> str:
    return "\n".join(
        [
            (
                "An Anthropic or OpenAI research post the daily scan has not picked up."
                if item.get("missed")
                else "A new harness-engineering item the watch found, not yet in the pipeline."
            ),
            "",
            f"- {item['title']}",
            f"- Source: {item['source']}" + (f", {item['published']}" if item["published"] else ""),
            f"- Link: <{item['url']}>",  # an autolink: nothing inside is read as markdown
            "",
            _next_step(item),
            "",
            f"<!-- harness-key: {item['key']} -->",
        ]
    )


def _row(line: str) -> dict:
    """One `--jq '... | @json'` line. `gh` prints that string raw, so it is one JSON object;
    a quoted (double-encoded) line is read too. Anything else is no row. (The first version
    decoded twice and crashed on the second run, once an issue existed: 2026-12-08.)"""
    row = json.loads(line)
    if isinstance(row, str):
        row = json.loads(row)
    return row if isinstance(row, dict) else {}


def known_keys(repo: str) -> tuple[set[str], int]:
    """(every key in every `harness-radar` issue, open or closed, all pages; how many of
    those issues were opened in the last 24 hours)."""
    raw = hw._gh(
        f"repos/{repo}/issues?state=all&labels={LABEL}&per_page=100",
        "--paginate",
        "--jq",
        ".[] | {c: .created_at, b: .body} | @json",
    )
    rows = [_row(line) for line in raw.splitlines() if line.strip()]
    cutoff = (c.utcnow() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
    keys = {m for row in rows for m in KEY_RE.findall(row.get("b") or "")}
    return keys, sum(1 for row in rows if str(row.get("c") or "") >= cutoff)


def alert(
    items: list[dict],
    repo: str,
    limit: int,
    daily: int = DEFAULT_DAILY_MAX,
    missed_max: int = DEFAULT_MISSED_MAX,
    space_max: int = DEFAULT_SPACE_MAX,
) -> int:
    """Open one `harness-radar` issue per new item: at most `limit` a run and `daily` in any
    24 hours (an unexpected flood must not become 40 notifications); returns how many. At
    most `missed_max` a run are missed lab posts, so a backlog of them leaves room, and at
    most `space_max` are Spaces: five likes are cheap to get, a place in the daily cap is not."""
    if not items:
        return 0
    try:
        hw._gh(f"repos/{repo}/labels", "--method", "POST", "--input", "-",
               body={"name": LABEL, "color": "1d76db", "description": "A new harness-engineering post"})  # fmt: skip
    except RuntimeError as exc:
        if "already_exists" not in str(exc):
            raise
    seen, last_day = known_keys(repo)
    opened = failed = missed = spaces = 0
    for item in items:
        if opened >= limit or last_day + opened >= daily:
            break
        if item["key"] in seen or (item.get("missed") and missed >= missed_max):
            continue
        if item.get("space") and spaces >= space_max:
            continue
        try:
            hw._gh(f"repos/{repo}/issues", "--method", "POST", "--input", "-",
                   body={"title": f"{'Missed lab post' if item.get('missed') else 'Harness'}: {item['title']}"[:200], "body": issue_body(item), "labels": [LABEL]})  # fmt: skip
        except RuntimeError as exc:  # one rejected issue must not block the ones behind it
            print(f"harness watch: could not open an issue for {item['key']}: {str(exc)[:120]}")
            failed += 1
            continue
        seen.add(item["key"])
        opened += 1
        missed += bool(item.get("missed"))
        spaces += bool(item.get("space"))
    if failed:
        raise RuntimeError(f"{failed} issue(s) could not be opened ({opened} were)")
    return opened


# --- closing what was opened ------------------------------------------------------
LINK_LINE = re.compile(r"^- Link: <?(https://[^\s<>]+)>?$", re.M)  # the first alerts had no <>
SOURCE_LINE = re.compile(r"^- Source: (.*?)(?:, (\d{4}-\d{2}-\d{2}))?\n- Link: ", re.M)
MISSED = "Missed lab post: "
TITLE_PREFIX = re.compile(rf"^(?:Harness: |{MISSED})")
# A repo or Space page carries no post date; the same hosts' blogs do.
UNDATED_RE = re.compile(r"https://(github\.com|huggingface\.co/spaces)/")
STAGE_AGE_DAYS = 14  # a new repo or Space is alerted up to 10 days after it was created
FALLBACK_LABEL = "air.agents"  # the router label of a link no keyword class matched


def held_where() -> dict[str, str]:
    """ident(url) -> what the pipeline did with it, for every link `held_urls` knows."""
    out = {ident(u): "A daily scan read it and filed it under a story it already covers." for u in held_urls()}  # fmt: skip
    conf, sources = c.load_config(), c.load_sources_by_id()
    rows = [(e, False) for e in c.load_json(c.ARCHIVE_FILE, default=[]) or []]
    rows += [(e, True) for e in c.all_pool_entries()]
    for entry, live in rows:
        if not isinstance(entry, dict):
            continue
        hidden = live and not c.is_shown(entry, conf, sources) and not c.is_editorial(entry)
        held = " It is held in REVIEW.md, below the bar for the main lists." if hidden else ""
        for key in ("source_url", "article_url"):
            if entry.get(key):
                out[ident(str(entry[key]))] = f"In the pipeline as: {inert(entry.get('title'))}.{held}"  # fmt: skip
    return out


def issue_link(row: dict) -> str:
    """The link in an issue this module wrote, or "" when there is none it would accept."""
    found = LINK_LINE.search(row["body"])
    return found.group(1) if found and link_ok(found.group(1)) else ""


def settled(rows: list[dict], held: dict[str, str], days: int) -> list[tuple[int, bool, str]]:
    """(number, done, why) for every open issue that is finished, one way or the other."""
    out = []
    for row in rows:
        url = issue_link(row)
        if url and ident(url) in held:
            out.append((row["n"], True, held[ident(url)]))
        elif row["title"].startswith(MISSED):
            continue  # an Anthropic or OpenAI post stays open until the pipeline holds it
        elif hw.issue_age_days(row) >= days:
            out.append((row["n"], False, f"No daily scan kept this in {days} days, so it is closed. Reopening does not re-queue it; add it with /add-resource."))  # fmt: skip
    return out


def issue_candidate(row: dict, rules: dict) -> dict:
    """An open issue's link in the shape every ingestor stages."""
    url = issue_link(row)
    title = TITLE_PREFIX.sub("", row["title"])
    source = SOURCE_LINE.search(row["body"])
    published = source.group(2) if source else None
    label = agg.classify_domain(title, rules, []) or FALLBACK_LABEL
    return {
        "id": c.make_id(title, c.normalize_url(url)),
        "discovered_via": "harness-watch",
        "title": title,
        "source_name": source.group(1) if source else "Harness watch",
        "source_type": "Harness watch",
        "source_url": url,
        "article_url": url,
        "tweet_url": None,
        "author": None,
        "published": published,
        "date": published[:7] if published else None,
        "excerpt": title,
        "raw_path": None,
        **agg.guess_fields(title, label, rules, topic="ai-research"),
        "source_id": None,
        "source_rank": None,
        "source_topics": [],
        "retrieved_at": c.utcnow_iso(),
        "watch_issue": row["n"],
    }


def stage(rows: list[dict], held: dict[str, str], days: int) -> tuple[int, int]:
    """(links staged, already-staged candidates tagged). An open issue whose link an ingestor
    staged this run tags that candidate instead of adding a copy, so it takes a watch slot
    rather than sinking below the cut again. Run by `run_scan.sh pre` after the ingestors."""
    rules = c.load_yaml(c.SOURCES_FILE)["classification"]
    open_ = {
        ident(issue_link(r)): r
        for r in rows
        if issue_link(r) and ident(issue_link(r)) not in held and hw.issue_age_days(r) < days
    }
    candidates = c.load_candidates()
    tagged: set[str] = set()
    for cand in candidates:
        key = ident(str(cand.get("article_url") or cand.get("source_url") or ""))
        if key in open_ and key not in tagged:
            cand["watch_issue"] = open_[key]["n"]
            tagged.add(key)
    if tagged:
        c.save_candidates(candidates)
    new = [issue_candidate(r, rules) for key, r in open_.items() if key not in tagged]
    # A page older than the scan window is refused by fetch_raw.py, so staging it would
    # only take a slot from a readable one every day.
    pages = [x for x in new if UNDATED_RE.match(x["source_url"])]
    posts = [x for x in new if x not in pages]
    added = c.add_candidates(pages, max_age=STAGE_AGE_DAYS) + c.add_candidates(posts)
    return len(added), len(tagged)


def issue_command(args: argparse.Namespace, repo: str, conf: c.Config) -> int:
    """--stage or --resolve: the two commands that read the open issues."""
    rows = hw.bot_issues(repo, LABEL)
    held = held_where()
    if args.stage:
        added, tagged = stage(rows, held, hw.issue_days(conf))
        print(f"harness watch: {len(rows)} open issue(s); {added} link(s) staged, {tagged} already staged")  # fmt: skip
        return 0
    closed = hw.close_issues(repo, settled(rows, held, hw.issue_days(conf)), args.dry_run)
    print(f"harness watch: closed {closed} of {len(rows)} open issue(s)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--alert", action="store_true", help="open a GitHub issue for each")
    ap.add_argument("--resolve", action="store_true", help="only close the settled issues")
    ap.add_argument("--stage", action="store_true", help="stage the open issues' links")
    ap.add_argument("--dry-run", action="store_true", help="with --resolve: list, close nothing")
    ap.add_argument("--repo", default="", help="owner/name (default: GITHUB_REPOSITORY)")
    args = ap.parse_args(argv)
    conf = c.load_config()
    repo = args.repo or os.environ.get("GITHUB_REPOSITORY", "")
    if (args.alert or args.resolve or args.stage) and not hw.REPO_RE.fullmatch(repo):
        print("harness watch: --repo owner/name (or GITHUB_REPOSITORY) is needed")
        return 2
    if args.resolve or args.stage:
        return issue_command(args, repo, conf)
    if args.alert:
        # First, and on its own: a dead feed below must not leave settled issues open.
        try:
            issue_command(args, repo, conf)
        except Exception as exc:  # noqa: BLE001 - it must never stop the detection below
            print(f"::warning::harness watch: could not close settled issues: {str(exc)[:120]}")
    sources = watch_sources(conf)
    if not sources:
        if conf.limits.get("harness_watch_sources"):
            print("harness watch: none of the configured watch sources is active; failing")
            return 1
        print("harness watch: no harness_watch_sources in config.yaml; nothing to do")
        return 0
    days = int(conf.limits.get("harness_watch_days", DEFAULT_DAYS))
    limit = int(conf.limits.get("harness_watch_max", DEFAULT_MAX))
    daily = int(conf.limits.get("harness_watch_daily_max", DEFAULT_DAILY_MAX))
    if limit <= 0 or days <= 0:
        print("harness watch: switched off (harness_watch_max or harness_watch_days is 0)")
        return 0
    cands, answered = hw.fetch(sources, days)
    for cand in cands:
        cand.pop("radar", None)  # only this module's own fetchers below may set it
    hn, hn_ok = hn_candidates(conf, days)
    repos, repo_ok = repo_candidates(conf)
    spaces, space_ok = space_candidates(conf)
    held = held_urls()
    try:
        missed, listings = lab_candidates(conf, held)
    except Exception as exc:  # noqa: BLE001 - this check must never stop the harness watch
        print(f"::warning::harness watch: the missed-lab-post check failed: {type(exc).__name__}")
        missed, listings = [], 0
    # First, so the feed watch's copy of the same post can't take its place in `detect`.
    cands = missed + cands + hn + repos + spaces
    print(
        f"harness watch: {len(hn)} Hacker News, {len(repos)} new-repo and"
        f" {len(spaces)} new-Space candidate(s) ({space_ok} Hub searches answered)"
    )
    print(f"harness watch: {len(missed)} missed lab post(s) in {listings} lab listing(s)")
    if not answered:  # the feeds alone decide this: a live radar lane must not hide a dead one
        print(f"harness watch: none of the {len(sources)} watched sources answered; failing")
        return 1
    for lane, asked, ok in (
        ("Hacker News", _strs(conf, "harness_watch_hn_terms"), hn_ok),
        ("GitHub organizations", _strs(conf, "harness_watch_orgs"), repo_ok),
        (
            "Hugging Face Spaces",
            _strs(conf, "harness_watch_space_terms")
            + sorted(
                _orgs(conf, "harness_watch_space_orgs")
                | _orgs(conf, "harness_watch_space_lab_orgs")
            ),
            space_ok,
        ),
    ):
        if asked and not ok:
            print(f"::warning::harness watch: the {lane} lane answered nothing this run")
    items = detect(cands, conf, held)
    for item in items:
        print(f"HARNESS: {item['title']} [{item['source']}, {item['published']}]")
    print(f"harness watch: {len(items)} new post(s) from {len(sources)} sources")
    if args.alert and items:
        labs = conf.limits.get("priority_labs") or {}
        missed_max = int(labs.get("miss_max_issues", DEFAULT_MISSED_MAX))
        space_max = int(conf.limits.get("harness_watch_space_max", DEFAULT_SPACE_MAX))
        opened = alert(items, repo, limit, daily, missed_max, space_max)
        print(f"harness watch: opened {opened} issue(s)")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())

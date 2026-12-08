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

With --alert, each new post opens one GitHub issue labelled `harness-radar` (at most
`harness_watch_max` a run and `harness_watch_daily_max` in 24 hours), so Rohan is notified within hours. One issue per post: its body
carries a key built from the post's URL, and a URL already in any harness-radar issue (open
or closed) never opens a second. The next daily scan ingests and analyzes the post; nothing
is written to the pools or the site here.

The issue is public, so it carries only what the feed already published: the headline (plain
text, no markup, no @mentions) and an https link. No model runs here and nothing is logged
beyond those public headlines. If no watched source answers, the job exits non-zero so the
failure shows in Actions.

Usage:
    python scripts/harness_watch.py            # print what is new
    python scripts/harness_watch.py --alert    # ...and open an issue for each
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

import common as c
import hot_incidents as hot
import hot_watch as hw
import select_batch as sb
import sources_registry as sr

LABEL = "harness-radar"
KEY_RE = re.compile(
    r"^<!-- harness-key: ([a-f0-9]{16}) -->$", re.M
)  # a whole line: a link cannot forge one
DEFAULT_DAYS = 3
DEFAULT_MAX = 5
DEFAULT_DAILY_MAX = 10


def watch_sources(conf: c.Config) -> list[dict]:
    """The active registry rows named in `limits.harness_watch_sources`."""
    wanted = [
        str(x) for x in (conf.limits.get("harness_watch_sources") or []) if isinstance(x, str)
    ]
    by_id = {s["id"]: s for s in sr.load_sources() if s.get("active", True) is not False}
    for missing in (i for i in wanted if i not in by_id):
        print(f"harness watch: watch source {missing} is not an active registry source")
    return [by_id[i] for i in wanted if i in by_id]


def key_for(url: str) -> str:
    return hashlib.sha256(c.normalize_url(url).encode()).hexdigest()[:16]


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
        nurl = c.normalize_url(url)
        if not hot._https(url) or not nurl or nurl in known or nurl in seen:
            continue
        text = f"{cand.get('title') or ''} {cand.get('excerpt') or ''}".lower()
        if c.news_denylist_hit(cand) or swamps(cand):
            continue
        if not sb.lab_terms_hit(text, conf, "batch_eff_terms"):
            continue
        seen.add(nurl)
        out.append(
            {
                "key": key_for(url),
                "title": hw.plain(cand.get("title")),
                "url": url,
                "source": hw.plain(cand.get("source_name")),
                "published": str(cand.get("published") or "")[:10],
            }
        )
    out.sort(key=lambda x: x["published"], reverse=True)
    return out


def held_urls() -> set[str]:
    """What the pipeline already holds: the pools, the archive, and the covering sources of
    every entry (a post the scan folded into a story as a copy)."""
    urls = set(c.known_urls())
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


def issue_body(item: dict) -> str:
    return "\n".join(
        [
            "A new harness-engineering post from a watched source, not yet in the pipeline.",
            "",
            f"- {item['title']}",
            f"- Source: {item['source']}" + (f", {item['published']}" if item["published"] else ""),
            f"- Link: {item['url']}",
            "",
            "The next daily scan ingests it. To read it first, open the link.",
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


def alert(items: list[dict], repo: str, limit: int, daily: int = DEFAULT_DAILY_MAX) -> int:
    """Open one `harness-radar` issue per new item: at most `limit` a run and `daily` in any
    24 hours (an unexpected flood must not become 40 notifications); returns how many."""
    if not items:
        return 0
    try:
        hw._gh(f"repos/{repo}/labels", "--method", "POST", "--input", "-",
               body={"name": LABEL, "color": "1d76db", "description": "A new harness-engineering post"})  # fmt: skip
    except RuntimeError as exc:
        if "already_exists" not in str(exc):
            raise
    seen, last_day = known_keys(repo)
    opened = 0
    for item in items:
        if opened >= limit or last_day + opened >= daily:
            break
        if item["key"] in seen:
            continue
        hw._gh(f"repos/{repo}/issues", "--method", "POST", "--input", "-",
               body={"title": f"Harness: {item['title']}"[:200], "body": issue_body(item), "labels": [LABEL]})  # fmt: skip
        seen.add(item["key"])
        opened += 1
    return opened


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--alert", action="store_true", help="open a GitHub issue for each")
    ap.add_argument("--repo", default="", help="owner/name (default: GITHUB_REPOSITORY)")
    args = ap.parse_args(argv)
    conf = c.load_config()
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
    if not answered:
        print(f"harness watch: none of the {len(sources)} watched sources answered; failing")
        return 1
    items = detect(cands, conf, held_urls())
    for item in items:
        print(f"HARNESS: {item['title']} [{item['source']}, {item['published']}]")
    print(f"harness watch: {len(items)} new post(s) from {len(sources)} sources")
    if args.alert and items:
        repo = args.repo or os.environ.get("GITHUB_REPOSITORY", "")
        if not re.match(r"^[\w.-]+/[\w.-]+$", repo):
            print("harness watch: --alert needs --repo owner/name or GITHUB_REPOSITORY")
            return 2
        print(f"harness watch: opened {alert(items, repo, limit, daily)} issue(s)")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())

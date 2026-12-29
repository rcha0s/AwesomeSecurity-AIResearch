#!/usr/bin/env python3
"""
content_checks.py — content invariants a scan PR must keep (scripts/merge_gate.py).

The path guard (merge_guard.py) proves a PR touches content only. These checks
bound what that content can do once published:

  url_problems          every `url` / `*_url` field is an http(s) URL, so no
                        `javascript:` or quote-breakout link reaches the site.
  render_problems       docs/index.html is byte-equal to main's renderer applied
                        to the payload and stamp it carries: the page is main's
                        template plus data, never hand-written HTML or script.
  feed_problems         docs/feed.xml is byte-equal to main's render_feed() applied
                        to the payload and stamp docs/index.html carries; a
                        missing feed is refused while main has one.
  claim_history_problems no claim on main disappears, and an existing claim
                        (live or retired) only gains evidence; any other change
                        is refused as "claim change needs human review".
  new_claim_problems    a claim a scan adds must cite only URLs on the host of a
                        registered blog, org or newsletter feed (main's registry)
                        and carry no URL or shell command in its text; anything
                        else is "claim change needs human review".
  editorial_problems    an entry promoted on main keeps its promotion (every
                        copy) unless main's copy already failed integrity;
                        any other removal is refused as "editorial demotion
                        needs human review".
  readability_problems  an entry the site shows on main gains no
                        readability_hold in the PR ("readability hold of a
                        published entry needs human review").
  story_membership_problems every entry in main's story ledger stays in the
                        same story in the PR, and no story disappears: a PR can
                        only add stories, or add NEW entries to existing ones
                        (what a judge verdict does), never re-collapse old ones.
  story_id_problems     every rendered story row (findings + news lane) carries
                        a story id and no story renders twice (ISC-21; the
                        Phase 3 integrity eval and generate_html.py call it).
  history_problems      data/evals/history.json only grows by this run's one
                        row, and that row agrees with the budget ledger (its
                        charge is the run's effective charge there; measured
                        only for a local run) and with what the gate recomputes
                        (integrity, golden, the cap); a `backfill` mark, which
                        takes the row out of the gate, is its reservation's.

Pure functions over parsed data; merge_gate.py does the I/O.
"""

from __future__ import annotations

import html
import json
import re

from common import (
    integrity_lost,
    is_reddit_url,
    is_shown,
)  # the integrity floor; what the site shows

# Same rule as safeUrl() in scripts/templates/site.html: keep them in step.
HTTP_URL = re.compile(r"https?://[^\s\"<>`]+", re.IGNORECASE)

PAYLOAD = re.compile(r'<script id="site-data" type="application/json">(.*?)</script>', re.S)
STAMP = re.compile(r"<span>Generated <b>([^<]*)</b></span>")

# Policy (coordinator, 2026-10-20): a scan PR may ADD claims and APPEND evidence
# to existing ones (bumping `last_reviewed`), which is all a scan does (#68).
# Any other change to an existing claim, live or retired (status, statement,
# title, guidance, supersession edges, confidence, scope, ...), means the PR does
# not auto-merge: it stays open for a human. The ledger dates (`added_on`,
# `changed_on`) and a retired claim's `refuted_controls` are frozen the same way:
# `add_claim.py evidence`, the only claim write a scan makes, never touches them.
CLAIM_MUTABLE = frozenset({"evidence", "last_reviewed"})
NEEDS_REVIEW = "claim change needs human review"
DEMOTION_REVIEW = "editorial demotion needs human review"


def _is_url_key(key: object) -> bool:
    return isinstance(key, str) and (key == "url" or key.endswith("_url"))


def url_problems(obj: object, where: str = "") -> list[str]:
    """Every non-empty `url` / `*_url` value anywhere in `obj` must be http(s)."""
    out: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            here = f"{where}.{key}" if where else str(key)
            if _is_url_key(key) and value not in (None, ""):
                if not (isinstance(value, str) and HTTP_URL.fullmatch(value)):
                    out.append(f"{here}: not an http(s) URL")
                continue
            out += url_problems(value, here)
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            out += url_problems(value, f"{where}[{i}]")
    return out


def embedded(page: str) -> tuple[dict | None, str, list[str]]:
    """(payload, stamp, problems) of a rendered page: its one data block and one stamp."""
    payloads, stamps = PAYLOAD.findall(page), STAMP.findall(page)
    if len(payloads) != 1 or len(stamps) != 1:
        return (
            None,
            "",
            ["docs/index.html: expected exactly one data block and one generated stamp"],
        )
    try:
        payload = json.loads(payloads[0])
    except json.JSONDecodeError:
        return None, "", ["docs/index.html: the data block is not JSON"]
    return payload, html.unescape(stamps[0]), []


def render_problems(page: str, render) -> list[str]:
    """`render(payload, stamp)` (main's generate_html.render) must reproduce `page`."""
    payload, stamp, problems = embedded(page)
    if problems:
        return problems
    if render(payload, stamp) != page:
        return ["docs/index.html: not what main's renderer makes from its own data"]
    return []


def feed_problems(feed: str | None, page: str, render_feed, main_has_feed: bool) -> list[str]:
    """docs/feed.xml must be main's `render_feed(payload, stamp)` of the payload and
    stamp the PR's docs/index.html carries, byte for byte. A missing feed is a
    problem once main has one."""
    if feed is None:
        return ["docs/feed.xml is missing"] if main_has_feed else []
    payload, stamp, problems = embedded(page)
    if problems:
        return ["docs/feed.xml: cannot check it, docs/index.html carries no usable data"]
    if render_feed(payload, stamp) != feed:
        return ["docs/feed.xml: not what main's renderer makes from the page's data"]
    return []


def _claims_by_id(ledger: object) -> dict[str, dict]:
    claims = ledger.get("claims") if isinstance(ledger, dict) else None
    return {c["id"]: c for c in claims or [] if isinstance(c, dict) and "id" in c}


def _claim_change_problems(cid: str, old: dict, new: dict) -> list[str]:
    out = []
    for key in sorted((set(old) | set(new)) - CLAIM_MUTABLE):
        if old.get(key) != new.get(key):
            out.append(f"{NEEDS_REVIEW}: {cid} `{key}` changed")
    old_ev, new_ev = old.get("evidence") or [], new.get("evidence") or []
    if not isinstance(new_ev, list) or new_ev[: len(old_ev)] != old_ev:
        out.append(f"{NEEDS_REVIEW}: {cid} evidence was rewritten, not appended to")
    return out


def claim_history_problems(main_ledger: object, pr_ledger: object) -> list[str]:
    """Scan PRs may add claims and append evidence; nothing else about a claim."""
    old, new = _claims_by_id(main_ledger), _claims_by_id(pr_ledger)
    out = [f"claim {cid} on main is missing from the PR" for cid in sorted(set(old) - set(new))]
    for cid in sorted(set(old) & set(new)):
        out += _claim_change_problems(cid, old[cid], new[cid])
    return out


# Hosts anyone can publish on: a registered feed there says nothing about the page.
OPEN_HOSTS = frozenset(
    {
        "github.com", "gist.github.com", "raw.githubusercontent.com", "gitlab.com",
        "medium.com", "substack.com", "wordpress.com", "blogspot.com", "dev.to",
        "x.com", "twitter.com", "youtube.com", "youtu.be", "linkedin.com",
        "reddit.com", "news.ycombinator.com", "arxiv.org", "export.arxiv.org",
        "openreview.net", "huggingface.co", "pypi.org", "npmjs.com", "t.co",
        # vendor blogs that also host user content or redirect elsewhere
        "feeds.feedburner.com", "sourcegraph.com", "socket.dev", "semgrep.dev",
        "ampcode.com", "media.defcon.org", "snyk.io",
        # company sites that also carry community, seller or Medium-hosted pages
        "figma.com", "discord.com", "vercel.com", "aws.amazon.com",
        "netflixtechblog.com", "eng.lyft.com",
    }
)  # fmt: skip
ANCHOR_TYPES = frozenset({"rss", "research_index", "newsletter", "conference"})
_SHELL_TEXT = re.compile(
    r"\b(curl|wget|sudo|chmod|npx|uvx|iex|irm|powershell|pwsh)\b"
    r"|\b(npm|pnpm|yarn|pip3?|brew|gem|cargo)\s+(i|install|add)\b"
    r"|\b(python3?|node|perl|ruby|sh|bash|zsh)\s+-[ce]\b"
    r"|\|\s*(/bin/)?(ba|z)?sh\b|<\(",
    re.IGNORECASE,
)
# A bare domain in prose (arguments.LINKISH): a lure even without a scheme.
_BARE_DOMAIN = re.compile(
    r"\bwww\.|\b[a-z0-9-]+\.(?:com|io|net|org|dev|ai|xyz|co|app|sh|me|info|biz|us|uk|gg|ly)\b",
    re.IGNORECASE | re.ASCII,
)
# The whole URL, strictly: no userinfo, no backslash (a browser reads `\` as `/`, urlparse
# does not, so `https://evil\@ok.example/` has two different hosts), no whitespace or
# control characters, no trailing dot. Only the host is captured.
_EVIDENCE_URL = re.compile(
    r"^https?://([a-z0-9](?:[a-z0-9.-]*[a-z0-9])?)(?::\d{1,5})?(?:[/?#][^\s\\\x00-\x1f\x7f]*)?\Z",
    re.IGNORECASE,  # \Z, not $: `$` also matches before a trailing newline
)
_NOT_PROSE = frozenset({"id", "url", "supersedes", "superseded_by"})


def _host(url: object) -> str:
    match = _EVIDENCE_URL.match(url) if isinstance(url, str) else None
    return match.group(1).lower().removeprefix("www.") if match else ""


def registered_hosts(registry_rows: list) -> set[str]:
    """Hosts of the active blog, org and newsletter feeds on main's registry, which
    changes only through reviewed add-source PRs. Open-publishing hosts never count."""
    hosts = {
        _host(r.get("url"))
        for r in registry_rows
        if isinstance(r, dict) and r.get("active") and r.get("type") in ANCHOR_TYPES
    }
    return hosts - OPEN_HOSTS - {""}


def _prose(value: object):
    """Every free-text string a claim carries (the site renders title, statement,
    guidance, scope, basis, evidence titles and notes), not its ids or URLs."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            if key not in _NOT_PROSE:
                yield from _prose(item)
    elif isinstance(value, list):
        for item in value:
            yield from _prose(item)


def _claim_text_problem(claim: dict) -> bool:
    text = "\n".join(_prose(claim))
    return bool(HTTP_URL.search(text) or _SHELL_TEXT.search(text) or _BARE_DOMAIN.search(text))


def new_claim_problems(main_ledger: object, pr_ledger: object, hosts: set[str]) -> list[str]:
    """A claim is durable "do this now" advice, and the scan session writes its text
    after reading pages anyone can publish. A scan PR may add one only when every
    evidence URL is strictly http(s) on the host of a registered blog, org or newsletter
    feed (nothing the session writes is consulted), and none of its text carries a URL,
    a bare domain or a shell command. Anything else is a human merge."""
    old, new = _claims_by_id(main_ledger), _claims_by_id(pr_ledger)
    out = []
    for cid in sorted(set(new) - set(old)):
        claim = new[cid]
        ev = claim.get("evidence")
        items = ev if isinstance(ev, list) else []
        urls = [i.get("url") if isinstance(i, dict) else None for i in items]
        if not urls:
            out.append(f"{NEEDS_REVIEW}: new claim {cid} cites no evidence")
        elif not all(_host(u) in hosts for u in urls):
            out.append(
                f"{NEEDS_REVIEW}: new claim {cid} cites evidence not on a registered feed's host"
            )
        if _claim_text_problem(claim):
            out.append(f"{NEEDS_REVIEW}: new claim {cid} text carries a URL or shell command")
    return out


def _entries(doc: object) -> list:
    """Entries of a pool ({"entries": [...]}) or the archive (a bare list)."""
    rows = doc.get("entries") if isinstance(doc, dict) else doc
    return [e for e in rows if isinstance(e, dict)] if isinstance(rows, list) else []


def _promoted(entry: dict) -> bool:
    return isinstance(entry.get("editorial"), dict) and bool(entry["editorial"].get("promoted"))


def editorial_problems(main_docs: list, pr_docs: list) -> list[str]:
    """Promotions are sticky (news is kept like claims). A scan PR may drop one
    only when main's copy had already failed integrity (refuted or ungrounded:
    the same c.integrity_lost promote_editorial.py removes on). `verified` and
    `grounding_score` are session-writable, so integrity that fails inside this
    PR is not evidence: that removal, an explicit demotion, or an entry that
    vanished waits for a human. An id counts as kept only if every copy of it
    in the PR is still promoted. `*_docs` are pools + archive."""
    before = {e.get("id"): e for d in main_docs for e in _entries(d) if _promoted(e)}
    after: dict = {}
    for d in pr_docs:
        for e in _entries(d):
            after.setdefault(e.get("id"), []).append(e)
    out = []
    for eid in sorted(i for i in before if isinstance(i, str)):
        copies = after.get(eid) or []
        if not copies:
            out.append(f"{DEMOTION_REVIEW}: promoted entry {eid} is gone")
        elif not all(_promoted(e) for e in copies) and not integrity_lost(before[eid]):
            out.append(f"{DEMOTION_REVIEW}: {eid} lost its promotion with main's integrity intact")
    return out


READABILITY_REVIEW = "readability hold of a published entry needs human review"
REDDIT_SHOWN = "reddit-only citation on a shown entry"


def reddit_shown_problems(payload: dict) -> list[str]:
    """A Reddit thread alone is practitioner signal, never a finding: no row the site
    renders (vetted findings, the news lane, the Learn tab) may cite only Reddit URLs
    (its own link and its covering sources). Read from the rendered payload, so it holds
    whatever predicate let the row through. Only ever adds a refusal."""
    out = []
    shown = (payload.get("findings") or []) + (payload.get("editorial") or [])
    # A Learn row renders only its own link, so a `corroborators` key on it counts for nothing.
    learn = payload.get("learn")
    learn = learn if isinstance(learn, list) else []  # a bad shape is eval_integrity's refusal
    harness = payload.get("harness")  # renders only its own link, like a Learn row
    learn = learn + (harness if isinstance(harness, list) else [])
    for lane, row in [(0, r) for r in shown] + [(1, r) for r in learn]:
        if not isinstance(row, dict):
            continue
        covering = [] if lane else row.get("corroborators") or []
        urls = [row.get("url")] + [s.get("url") for s in covering if isinstance(s, dict)]
        urls = [u for u in urls if u and isinstance(u, str)]
        if urls and all(is_reddit_url(u) for u in urls):
            out.append(f"{REDDIT_SHOWN}: {row.get('id') or row.get('title', '?')}")
    return out


def shown_ids(main_docs: list, conf, sources_by_id: dict) -> set[str]:
    """Ids of every entry main's site shows (a vetted finding or a news story)."""
    return {
        e["id"]
        for d in main_docs
        for e in _entries(d)
        if isinstance(e.get("id"), str) and is_shown(e, conf, sources_by_id)
    }


def readability_problems(shown_on_main: set[str], pr_docs: list) -> list[str]:
    """A readability hold must not unpublish an entry under auto-merge: merge
    never sets one on a shown entry, so a shown-on-main id that gains a hold in
    the PR waits for a human."""
    held = {e.get("id") for d in pr_docs for e in _entries(d) if e.get("readability_hold")}
    return [f"{READABILITY_REVIEW}: {eid}" for eid in sorted(shown_on_main & held)]


def duplicate_story_ids(rows: list[dict]) -> list[str]:
    """Story ids that appear on more than one rendered row (sorted)."""
    seen: dict[str, int] = {}
    for row in rows:
        sid = row.get("story_id") or ""
        seen[sid] = seen.get(sid, 0) + 1
    return sorted(sid for sid, n in seen.items() if sid and n > 1)


def story_id_problems(rows: list[dict]) -> list[str]:
    """A rendered row with no story id, or a story rendered twice. [] = clean."""
    out = [
        f"row without story_id: {r.get('id') or r.get('title', '?')}"
        for r in rows
        if not r.get("story_id")
    ]
    out += [f"duplicate story id on the site: {sid}" for sid in duplicate_story_ids(rows)]
    return out


def site_story_problems(payload: dict) -> list[str]:
    """story_id_problems over a site payload's findings + news-lane rows."""
    return story_id_problems((payload.get("findings") or []) + (payload.get("editorial") or []))


def _stories(ledger: object) -> dict:
    if not isinstance(ledger, dict) or ledger.get("version") != 2:
        return {}  # main still on the pre-ledger index: nothing to hold steady
    stories = ledger.get("stories")
    return stories if isinstance(stories, dict) else {}


def story_membership_problems(main_ledger: object, pr_ledger: object) -> list[str]:
    """A scan PR may add stories and add new entries to stories; it may not move
    an entry main already placed, or drop a story."""
    old, new = _stories(main_ledger), _stories(pr_ledger)
    if old and not isinstance(pr_ledger, dict):
        return ["story ledger is not a ledger"]
    where = {e: sid for sid, row in new.items() for e in (row or {}).get("entry_ids") or []}
    out = [f"story {sid} on main is missing from the PR" for sid in sorted(set(old) - set(new))]
    for sid, row in sorted(old.items()):
        for eid in (row or {}).get("entry_ids") or []:
            if where.get(eid) != sid:
                out.append(f"entry {eid} moved from story {sid} to {where.get(eid) or 'nowhere'}")
    return out


def _history_rows(history: object) -> list:
    rows = history.get("runs") if isinstance(history, dict) else None
    return rows if isinstance(rows, list) else []


def _ledger_problems(row: dict, ledger_runs: list[dict]) -> list[str]:
    """The new row's run reserved on the ledger, and its cost is what the ledger says."""
    rid = row.get("run_id")
    mine = [r for r in ledger_runs if r.get("run_id") == rid]
    held = [r for r in mine if r.get("kind") == "reserve"]
    if not held:
        return [f"history: run {rid!r} has no reservation on the budget ledger"]
    out = []
    if (row.get("runner"), row.get("date")) != (held[0].get("runner"), held[0].get("date")):
        out.append(f"history: run {rid}'s runner/date disagree with its reservation")
    if row.get("ceiling_usd") != held[0].get("cost_usd"):
        out.append(f"history: run {rid}'s ceiling is not its reservation")
    return out + _backfill_problems(row, held[0]) + _charge_problems(row, mine, held[0])


BACKFILL_WINDOW = re.compile(r"^\d{4}-\d{2}-\d{2}\.\.\d{4}-\d{2}-\d{2}$")


def _backfill_problems(row: dict, held: dict) -> list[str]:
    """A row's `backfill` mark (FROM..TO) takes it out of the eval gate, so it
    must be well-formed and be its reservation's own label: a daily run can't
    claim one to hide a failing row, and a backfill run can't drop one."""
    rid, mark = row.get("run_id"), row.get("backfill")
    if mark is not None and not (isinstance(mark, str) and BACKFILL_WINDOW.fullmatch(mark)):
        return [f"history: run {rid}'s backfill mark is not a FROM..TO window"]
    if mark != held.get("backfill"):
        return [f"history: run {rid}'s backfill mark is not its reservation's"]
    if mark is not None and held.get("runner") != "local":
        # budget.check_backfill admits local runs only: a marked cloud
        # reservation is not one the guard made.
        return [f"history: run {rid} is marked a backfill but is not a local run"]
    return []


def _charge_problems(row: dict, mine: list[dict], held: dict) -> list[str]:
    """The row's charge is exactly what the ledger charges the run: its latest
    `actual` row if it has one, else its reservation (budget.effective_runs).
    A measured charge needs a local reservation: a cloud run can't measure its
    cost, so an `actual` row on one is not evidence of anything."""
    rid, basis = row.get("run_id"), row.get("cost_basis")
    actuals = [r for r in mine if r.get("kind") == "actual"]
    charge = actuals[-1] if actuals else held
    want = "measured" if actuals else "reserved"
    if basis == "measured" and held.get("runner") != "local":
        return [f"history: run {rid} claims a measured cost but is not a local run"]
    if basis != want or row.get("cost_usd") != charge.get("cost_usd"):
        return [f"history: run {rid}'s cost is not its {want} charge on the ledger"]
    return []


GOLDEN_FIELDS = ("score", "off_topic_rate", "cases", "generated", "file")


def _golden_key(golden: object) -> tuple | None:
    """The fields of a golden summary that identify the result (not its staleness,
    which depends on when you look)."""
    return tuple(golden.get(k) for k in GOLDEN_FIELDS) if isinstance(golden, dict) else None


def history_problems(
    main_history: object, pr_history: object, ledger_runs: list[dict], recomputed: dict
) -> list[str]:
    """data/evals/history.json in a scan PR: main's rows are an exact prefix, at
    most one row is new, and that row matches what the gate can check itself.

    `recomputed` is what merge_gate derives from the merged tree and main's
    config: {"integrity": bool, "golden": dict | None, "cap_usd": float | None}.
    The recall scores (overall, independent, per curator) need the network, so
    they are the values taken on trust; recall_shape_problems checks their shape."""
    old, new = _history_rows(main_history), _history_rows(pr_history)
    if new[: len(old)] != old:
        return ["history: rows on main were rewritten or removed"]
    added = new[len(old) :]
    if len(added) > 1:
        return [f"history: {len(added)} new rows; a scan adds at most one"]
    if not added:
        return []
    row = added[0] if isinstance(added[0], dict) else {}
    out = _ledger_problems(row, ledger_runs)
    if (row.get("integrity") or {}).get("passed") is not recomputed.get("integrity"):
        out.append("history: the new row's integrity disagrees with the merged tree")
    if _golden_key(row.get("golden")) != _golden_key(recomputed.get("golden")):
        out.append("history: the new row's golden result is not the newest on the tree")
    if row.get("cap_usd") != recomputed.get("cap_usd"):
        out.append("history: the new row's per-run cap is not main's")
    return out + recall_shape_problems(row.get("recall"))


CURATOR_NAME = re.compile(r"^[a-z0-9_-]{1,32}$")


def _share(value: object) -> bool:
    """A recall share: None, or a number in [0, 1] (bool is not a number here)."""
    if value is None:
        return True
    return isinstance(value, int | float) and not isinstance(value, bool) and 0 <= value <= 1


def recall_shape_problems(recall: object) -> list[str]:
    """The recall values are taken on trust (they need the network), the new
    independent and per-curator ones included; only their shape is checked, so
    a row can't smuggle markup or junk into the PR body's trend table."""
    if recall is None:
        return []
    if not isinstance(recall, dict):
        return ["history: the new row's recall is not an object"]
    out = [f"history: recall {k} is not a share in [0, 1]"
           for k in ("recall", "independent_recall") if not _share(recall.get(k))]  # fmt: skip
    per = recall.get("curator_recall")
    if per is None:
        return out
    if not isinstance(per, dict):
        return out + ["history: recall curator_recall is not an object"]
    for name, t in per.items():
        ok = CURATOR_NAME.match(str(name)) and isinstance(t, dict)
        if not ok or not all(_share(t.get(k)) for k in ("recall", "independent_recall")):
            out.append(f"history: recall curator_recall row {str(name)[:32]!r} is malformed")
    return out


ARGUMENTS_FILE = "arguments.json"


def arguments_problems(rows: object, cfg: dict | None = None) -> list[str]:
    """data/arguments.json ("what practitioners are arguing") in a scan PR: a list of at
    most `store_max` rows, each exactly the schema, every source link a Reddit thread or
    X post permalink whose label and kind agree with its URL, and the weight equal to
    score + 2 x comments + x authors x `x_author_weight`. The gitignored signal is not
    visible here, so "the link appeared in this run's signal" is arguments.py's job."""
    import arguments  # imported late: its settings read config.yaml

    cfg = cfg or arguments.settings()
    if not isinstance(rows, list):
        return [f"{ARGUMENTS_FILE}: not a list"]
    out = []
    if len(rows) > int(cfg["store_max"]):
        out.append(f"{ARGUMENTS_FILE}: more than {cfg['store_max']} rows")
    seen: set = set()
    for i, row in enumerate(rows):
        out += [f"{ARGUMENTS_FILE}[{i}]: {p}" for p in arguments.row_problems(row, cfg)]
        rid = row.get("id") if isinstance(row, dict) else None
        out += [f"{ARGUMENTS_FILE}[{i}]: duplicate id"] if rid in seen else []
        seen.add(rid)
    return out

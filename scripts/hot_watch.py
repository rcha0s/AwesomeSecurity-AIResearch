#!/usr/bin/env python3
"""
hot_watch.py - between scans, look for a hot incident the site has not called out yet.

The daily scan runs once a day on the Mac, so an incident disclosed just after it waits
up to a day (NGINX2Root, 2026-11-18: disclosed after the 2026-11-18 scan, and no scan
ran before Rohan looked). This watch is the fast path that needs no model and no Mac:
an hourly GitHub Actions job (.github/workflows/hot-watch.yml) reads CISA KEV and the
registered security news feeds named in config.yaml `hot_incidents.watch_sources`,
groups same-story copies the way the scan's story lane does (newsworthy.py), applies
the hot bar (hot_incidents.bar_reasons), and drops anything data/hot_incidents.json
already covers (a shared CVE, or the incident's name in a headline).

What is left is new and hot. With --alert, each one opens a GitHub issue labelled
`hot-incident` in this repo, so Rohan gets a GitHub notification within the hour. One
issue per incident: the body carries a key for each CVE and each copy's URL, and an
incident sharing ANY key with an issue already opened (open or closed) is the same
incident, so a CVE assigned later or a new outlet never opens a second issue. The next scan's hot fast path writes the summary
(research-scan skill, hot-incident step). Nothing is written to the pools or the site.

Every issue also gets closed by code (Rohan, 2026-12-28: "why are these just being dumped in
there and nothing happening about it?"). The hourly job closes an issue once
data/hot_incidents.json covers its incident, and as "not planned", saying so, when no scan
wrote it up within `limits.watch_issue_days`. The scan's `pre` runs --stage, which puts every
issue still open into data/_scan_hot.json as a flag of its own, so an incident the batch's
own grouping missed still reaches the session that writes the summaries. Only issues the
Actions bot opened are ever read or closed: anyone can open an issue in a public repo.

The issue is public, so it carries only what the feeds already published: each copy's
headline (plain text, no markup, no @mentions), its link (https only) and the CVE ids.
The job log prints those public headlines and nothing else; no model runs here.

If no watched source returns anything (all feeds down, or every id in watch_sources
wrong), the job exits non-zero so the failure shows in Actions instead of a quiet 0.

Usage:
    python scripts/hot_watch.py                # print what is new and hot
    python scripts/hot_watch.py --alert        # ...and open an issue for each; close the settled
    python scripts/hot_watch.py --resolve [--dry-run] # only close (or list) the settled issues
    python scripts/hot_watch.py --stage        # flag the open issues for this scan's session
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta

import aggregate as agg
import common as c
import hot_incidents as hot
import ingest_json_feeds as jf
import newsworthy as nw
import select_batch as sb
import sources_registry as sr

LABEL = "hot-incident"
WATCH_DAYS = 3  # how far back a copy may be published to count
KEY_RE = re.compile(r"<!-- hot-key: ([a-z0-9-]{1,40}) -->")
TITLE_MAX = 160
HIDDEN_RE = re.compile("[\x7f-\x9f\ud800-\udfff​-‏‪-‮⁠-⁩﻿]")
GH_TIMEOUT = 60  # seconds
BOT = "github-actions[bot]"  # the only author whose issues this code reads as its own
DEFAULT_ISSUE_DAYS = 6  # an unsettled issue is closed after this many days of daily scans
RESOLVE_MAX = 30  # closes a run: a bad match must not sweep the whole list
COPY_RE = re.compile(r"^- (.*): (https://\S+)$", re.M)
CVE_LINE = re.compile(r"^CVEs: (.*)$", re.M)
BAR_LINE = re.compile(r"clears the hot bar: ([^.\n]*)\.")
REPO_RE = re.compile(r"[\w.-]+/[\w.-]+")


def watch_sources(conf: c.Config) -> list[dict]:
    """The registry rows named in `hot_incidents.watch_sources` that are active."""
    wanted = [str(x) for x in (conf.hot.get("watch_sources") or []) if isinstance(x, str)]
    by_id = {s["id"]: s for s in sr.load_sources() if s.get("active", True) is not False}
    for missing in (i for i in wanted if i not in by_id):
        print(f"hot watch: watch_sources id {missing} is not an active registry source")
    return [by_id[i] for i in wanted if i in by_id]


def fetch(sources: list[dict], days: int = WATCH_DAYS) -> tuple[list[dict], int]:
    """(recent copies from the watched sources as staged-candidate-shaped dicts, how
    many sources answered at all). A dead feed is skipped, never fatal."""
    cutoff = c.utcnow() - timedelta(days=days)
    rules = c.load_yaml(c.SOURCES_FILE)["classification"]
    out: list[dict] = []
    answered = 0
    for source in sources:
        if source.get("type") == "kev_json":
            data = jf.fetch_json(source["handle"])
            if isinstance(data, dict):
                answered += 1
                out += jf.kev_candidates(data, source, rules, cutoff)
            continue
        feed = agg.feed_from_source(source)
        parsed = agg.parse_feed(feed["url"])
        if parsed.entries:
            answered += 1
        for entry in parsed.entries or []:
            if not c.in_ingest_window(c.entry_datetime(entry), cutoff, None):
                continue
            title = c.clean_summary(entry.get("title", ""), 300)
            link = entry.get("link") or ""
            if not title or not link:
                continue
            published = c.entry_datetime(entry)
            out.append(
                {
                    "id": c.make_id(title, c.normalize_url(link)),
                    "title": title,
                    "excerpt": c.clean_summary(entry.get("summary", ""), 320),
                    "source_url": link,
                    "published": published.strftime("%Y-%m-%d") if published else "",
                    "source_id": source["id"],
                    "source_rank": source.get("rank"),
                    "source_name": source.get("name", ""),
                }
            )
    return out, answered


def keys_for(cves: list[str], urls: list[str]) -> list[str]:
    """Stable identity markers: one per CVE and one per copy URL. Two runs that share
    any marker are the same incident, however the story grouped or got renamed."""
    out = [cve.lower() for cve in cves]
    out += ["url-" + hashlib.sha256(c.normalize_url(u).encode()).hexdigest()[:16] for u in urls]
    return out


def detect(cands: list[dict], conf: c.Config, incidents: list[dict], reference=None) -> list[dict]:
    """New hot stories among `cands`: [{keys, title, reasons, cves, copies}]."""
    if not cands:
        return []
    reference = sb.reference_docs() if reference is None else reference
    sigs = nw.analyze(cands, reference, nw.publisher, [])
    pos = {id(x): i for i, x in enumerate(cands)}
    out = []
    for group in sb.story_groups(cands, sigs, pos):
        reasons = sb.hot_reasons(cands, sigs, group, conf)
        if not reasons:
            continue
        copies = [cands[k] for k in group]
        ids = set().union(*(sigs[k].ids for k in group))
        if hot.covered([str(x.get("title") or "") for x in copies], ids, incidents):
            continue
        copies.sort(key=lambda x: -(float(x.get("source_rank") or 0)))
        cves = sorted(i.upper() for i in ids if i.startswith("cve-"))
        out.append(
            {
                "keys": keys_for(
                    cves, [x.get("source_url") or "" for x in copies if x.get("source_url")]
                ),
                "title": plain(copies[0].get("title")),
                "reasons": reasons,
                "cves": cves,
                "copies": [
                    {"title": plain(x.get("title")), "url": x.get("source_url") or ""}
                    for x in copies
                    if hot._https(x.get("source_url"))
                ],
            }
        )
    return out


def plain(text: object) -> str:
    """A feed headline as inert plain text for a public issue."""
    out = " ".join(str(text or "").split())
    out = re.sub(r"[\x00-\x1f<>\[\]()`*_|\\#!]", "", out)
    out = out.replace("@", "@​")  # never a GitHub mention
    return out[:TITLE_MAX]


def inert(text: object) -> str:
    """`plain`, plus what Opus found it leaves: an HTML entity such as `&commat;x`
    renders as a live @mention (verified through GitHub's markdown API), a bare URL or `www.`
    becomes a link, `GH-1` a cross-reference, and bidi, zero-width and C1 characters spoof the
    text; a lone surrogate (JSON allows one) would crash the print. `&` goes (an entity needs it) and the link and reference forms are broken up.
    """
    # Hidden characters go first: `plain` itself writes a zero-width space after every `@`.
    out = plain(HIDDEN_RE.sub("", str(text or ""))).replace("&", "")
    out = re.sub(r"(?i)www\.", "www .", out.replace("://", ": //"))
    return re.sub(r"(?i)\b(GH|PR)-(\d)", r"\1 \2", out)


def issue_body(item: dict) -> str:
    lines = [
        f"A new incident clears the hot bar: {hot.reasons_text(item['reasons'])}.",
        "",
        f"CVEs: {', '.join(item['cves']) or 'none named yet'}",
        "",
        "Covered by:",
        *[f"- {x['title']}: {x['url']}" for x in item["copies"]],
        "",
        f"Bar: {hot.BAR_NOTE}",
        "",
        "The next daily scan is asked to write the summary (root cause, conditions, "
        "exploitation, fix) into data/hot_incidents.json. This issue closes itself when the "
        "site has it.",
        "",
        *[f"<!-- hot-key: {k} -->" for k in item["keys"]],
    ]
    return "\n".join(lines)


def _gh(*args: str, body: dict | None = None) -> str:
    cmd = ["gh", "api", *args]
    try:
        res = subprocess.run(
            cmd,
            input=json.dumps(body) if body is not None else None,
            capture_output=True,
            text=True,
            check=False,
            timeout=GH_TIMEOUT,
        )
    except subprocess.TimeoutExpired as exc:  # a scan's `pre` runs this: never hang it
        raise RuntimeError(f"gh api {args[0]} gave no answer in {GH_TIMEOUT} s") from exc
    if res.returncode != 0:
        # gh puts the API's error body (e.g. "already_exists") on stdout, not stderr.
        detail = f"{res.stderr.strip()} {res.stdout.strip()}"[:400]
        raise RuntimeError(f"gh api {args[0]} failed: {detail}")
    return res.stdout


def known_keys(repo: str) -> set[str]:
    """Every key in every `hot-incident` issue, open or closed, all pages."""
    raw = _gh(
        f"repos/{repo}/issues?state=all&labels={LABEL}&per_page=100",
        "--paginate",
        "--jq",
        ".[].body | @json",
    )
    bodies = [json.loads(line) for line in raw.splitlines() if line.strip()]
    return {m for body in bodies for m in KEY_RE.findall(body or "")}


def alert(items: list[dict], repo: str) -> int:
    """Open one `hot-incident` issue per new item; returns how many were opened."""
    if not items:
        return 0
    try:
        _gh(f"repos/{repo}/labels", "--method", "POST", "--input", "-",
            body={"name": LABEL, "color": "b60205", "description": "A hot incident to call out"})  # fmt: skip
    except RuntimeError as exc:
        if "already_exists" not in str(exc):
            raise
    seen = known_keys(repo)
    opened = 0
    for item in items:
        if seen & set(item["keys"]):
            continue
        title = f"Hot incident: {item['title']}"[:200]
        _gh(f"repos/{repo}/issues", "--method", "POST", "--input", "-",
            body={"title": title, "body": issue_body(item), "labels": [LABEL]})  # fmt: skip
        seen |= set(item["keys"])  # a second group of the same incident in this run
        opened += 1
    return opened


# --- closing what was opened ------------------------------------------------------
def bot_issues(repo: str, label: str) -> list[dict]:
    """The open issues with `label` that the Actions bot opened, oldest first:
    [{n, title, created, body}]. Anyone can open an issue here, and a label can be added to
    one, so the author is checked: a person's issue is never read, staged or closed."""
    raw = _gh(
        f"repos/{repo}/issues?state=open&labels={label}&per_page=100",
        "--paginate",
        "--jq",
        ".[] | select(.pull_request | not) | {n: .number, title: .title, created: .created_at,"
        " body: .body, by: .user.login} | @json",
    )
    rows = []
    for line in raw.splitlines():
        row = json.loads(line) if line.strip() else {}
        row = json.loads(row) if isinstance(row, str) else row
        if isinstance(row, dict) and row.get("by") == BOT and isinstance(row.get("n"), int):
            rows.append({**row, "title": str(row.get("title") or ""), "body": str(row.get("body") or "")})  # fmt: skip
    return sorted(rows, key=lambda r: r["n"])


def issue_age_days(row: dict) -> float:
    """Days since the issue was opened; 0 when unreadable, so it is never expired by mistake."""
    try:
        made = datetime.fromisoformat(str(row.get("created") or "").replace("Z", "+00:00"))
        return (c.utcnow() - made).total_seconds() / 86400
    except (TypeError, ValueError):
        return 0.0


def issue_days(conf: c.Config) -> int:
    return max(1, int(conf.limits.get("watch_issue_days", DEFAULT_ISSUE_DAYS)))


def close_issues(repo: str, verdicts: list[tuple[int, bool, str]], dry_run: bool = False) -> int:
    """Close each (number, done, why) with its reason as a comment; how many were closed.
    Closed first, then commented, so a run that dies between the two never comments twice."""
    closed = 0
    for number, done, why in verdicts[:RESOLVE_MAX]:
        state = "completed" if done else "not_planned"
        print(f"{'WOULD CLOSE' if dry_run else 'CLOSE'} #{number} ({state}): {why}")
        if dry_run:
            continue
        try:
            _gh(f"repos/{repo}/issues/{number}", "--method", "PATCH", "--input", "-",
                body={"state": "closed", "state_reason": state})  # fmt: skip
            closed += 1
            _gh(f"repos/{repo}/issues/{number}/comments", "--method", "POST", "--input", "-",
                body={"body": why})  # fmt: skip
        except RuntimeError as exc:  # one refused close must not stop the rest
            print(f"::warning::could not finish closing #{number}: {str(exc)[:120]}")
    return closed


def parse_issue(row: dict) -> dict:
    """What an issue this module wrote says: its CVEs, copies (https only) and bar reasons."""
    cves = CVE_LINE.search(row["body"])
    bar = BAR_LINE.search(row["body"])
    named = {x.strip() for x in (bar.group(1) if bar else "").split(",")}
    return {
        "cves": re.findall(r"CVE-\d{4}-\d{4,}", cves.group(1)) if cves else [],
        "copies": [
            {"title": t, "url": u} for t, u in COPY_RE.findall(row["body"]) if hot._https(u)
        ],
        "reasons": [k for k in hot.REACH if hot.REASON_LABEL[k] in named],
    }


def written_up(item: dict, incidents: list[dict]) -> dict | None:
    """The curated incident that covers this issue: a shared CVE, the incident's name in a
    copy's headline, the scan's own record that it wrote this issue up, or a shared source
    page. A page often reports several flaws, so when both sides name CVEs and share none,
    a shared page proves nothing. None when no scan has written it up."""
    ids = {x.lower() for x in item["cves"]}
    pages = {hot._canon(x["url"]) for x in item["copies"]}
    for inc in incidents:
        cited = {hot._canon(s.get("url")) for s in inc.get("sources") or []}
        told_apart = ids and inc.get("cves")
        if (
            hot.covered([x["title"] for x in item["copies"]], ids, [inc])
            or (item.get("flag") and inc.get("flag") == item["flag"])
            or (pages & cited and not told_apart)
        ):
            return inc
    return None


def settled(rows: list[dict], incidents: list[dict], days: int) -> list[tuple[int, bool, str]]:
    """(number, done, why) for every open issue that is finished, one way or the other."""
    out = []
    for row in rows:
        inc = written_up({**parse_issue(row), "flag": f"issue-{row['n']}"}, incidents)
        if inc is not None:
            name = inert(inc.get("name") or inc.get("id"))
            out.append((row["n"], True, f"Written up on the site under Hot incidents: {name}."))
        elif issue_age_days(row) >= days:
            out.append((row["n"], False, f"No scan wrote this up in {days} days, so it is closed as aged out. Its coverage is still in the news pools."))  # fmt: skip
    return out


def stage(rows: list[dict], incidents: list[dict], days: int) -> int:
    """Add each open, unwritten issue to data/_scan_hot.json as a flag (`hot_incidents.add`
    needs one), unless the batch already flagged the same incident; returns how many. Run by
    `run_scan.sh pre` after select_batch.py wrote the file and before the URL snapshot."""
    flags = hot.scan_flags()
    seen = {c.normalize_url(str(u)) for f in flags for u in [f.get("url"), *(f.get("coverage") or [])] if u}  # fmt: skip
    # The batch's own flags name CVEs only in their headlines.
    named = " ".join(str(f.get("title") or "") for f in flags).upper()
    added = 0
    for row in rows:
        item = {**parse_issue(row), "flag": f"issue-{row['n']}"}
        urls = [x["url"] for x in item["copies"]]
        if not urls or not item["reasons"] or issue_age_days(row) >= days:
            continue
        if written_up(item, incidents) or seen & {c.normalize_url(u) for u in urls}:
            continue
        if any(cve in named for cve in item["cves"]):
            continue
        flag = {
            "id": item["flag"],
            "title": item["copies"][0]["title"],
            "url": urls[0],
            "reasons": item["reasons"],
            "coverage": urls[1:],
        }
        flags.append({**flag, "read": hot.read_targets(flag)})
        seen |= {c.normalize_url(u) for u in urls}
        added += 1
    if added:
        c.save_json(c.DATA_DIR / sb.HOT_FLAGS_NAME, flags)
    return added


def issue_command(args: argparse.Namespace, repo: str, conf: c.Config) -> int:
    """--stage or --resolve: the two commands that read the open issues."""
    rows = bot_issues(repo, LABEL)
    if args.stage:
        print(f"hot watch: {stage(rows, hot.load(), issue_days(conf))} open issue(s) flagged for this scan")  # fmt: skip
        return 0
    verdicts = settled(rows, hot.load(), issue_days(conf))
    closed = close_issues(repo, verdicts, args.dry_run)
    print(f"hot watch: closed {closed} of {len(rows)} open issue(s)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--alert", action="store_true", help="open a GitHub issue for each")
    ap.add_argument("--resolve", action="store_true", help="only close the settled issues")
    ap.add_argument("--stage", action="store_true", help="flag the open issues for this scan")
    ap.add_argument("--dry-run", action="store_true", help="with --resolve: list, close nothing")
    ap.add_argument("--repo", default="", help="owner/name (default: GITHUB_REPOSITORY)")
    args = ap.parse_args(argv)
    conf = c.load_config()
    repo = args.repo or os.environ.get("GITHUB_REPOSITORY", "")
    if (args.alert or args.resolve or args.stage) and not REPO_RE.fullmatch(repo):
        print("hot watch: --repo owner/name (or GITHUB_REPOSITORY) is needed")
        return 2
    if args.resolve or args.stage:
        return issue_command(args, repo, conf)
    if args.alert:
        # First, and on its own: a dead feed below must not leave settled issues open.
        try:
            issue_command(args, repo, conf)
        except Exception as exc:  # noqa: BLE001 - it must never stop the detection below
            print(f"::warning::hot watch: could not close settled issues: {str(exc)[:120]}")
    sources = watch_sources(conf)
    if not sources:
        print("hot watch: no watch_sources in config.yaml; nothing to do")
        return 0
    cands, answered = fetch(sources)
    if not answered:
        print(f"hot watch: none of the {len(sources)} watched sources answered; failing")
        return 1
    items = detect(cands, conf, hot.load())
    for item in items:
        print(f"HOT ({', '.join(item['reasons'])}): {item['title']} [{len(item['copies'])} copies]")
    print(f"hot watch: {len(items)} new hot incident(s) from {len(sources)} sources")
    if args.alert and items:
        print(f"hot watch: opened {alert(items, repo)} issue(s)")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())

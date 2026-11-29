#!/usr/bin/env python3
"""
learn_research.py - the code side of the weekly research pass (ISA F13).

Once a week the Mac wrapper runs one contained Sonnet session (the `weekly-research` skill)
that searches the web for the week's AI-security and AI-research items, opens each item's own
page, and stages what it found in data/_scan_research_out.json. The session reads untrusted
pages, so its output is a claim, never a fact. This script is what decides what reaches the
list. For every proposed item, code:

  * refuses anything that is not an https URL on a public host (no localhost, no private or
    metadata addresses, checked at every redirect hop),
  * refuses a date outside the window,
  * drops what the pools, the archive or the story ledger already hold (URL or near-identical
    title),
  * fetches the page ITSELF and keeps the item only if the session's verbatim quote appears in
    the page text. A quote that is not on the page means the model did not read it, or made it
    up: the item is dropped and counted,
  * makes every text field inert for markdown (learn_gap.plain), because the list is merged
    unseen.

Survivors go to data/learning_research.json (per ISO week, with the pass's measured cost),
and weekly_learn.py renders them as "Found by research". No model runs here.

    python scripts/learn_research.py merge [--cost USD] [--model NAME]
    python scripts/learn_research.py show
"""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import re
import socket
import sys
import time
import urllib.parse
from collections.abc import Callable
from datetime import datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path

import common as c
import learn_gap as lg

STAGE_FILE = c.DATA_DIR / "_scan_research_out.json"  # gitignored; the session writes only this
STATE_FILE = c.DATA_DIR / "learning_research.json"
LIMITS = {"title": 140, "quote": 240, "summary": 280, "learn": 220, "try_title": 90, "try": 260}
MIN_QUOTE_WORDS = 6
MAX_ITEMS = 16
PAGE_MAX = 1_500_000
REDIRECT_HOPS = 4
MERGE_TIME_CAP_S = 180
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

Fetcher = Callable[[str], tuple[int, str, str]]  # url -> (status, final_url, page text)


# --- Staged output -------------------------------------------------------------------------
def load_stage(path: Path | None = None) -> list[dict]:
    """The session's staged items, shape-checked: a list of dicts with string fields only.
    Anything else (a corrupt file, a non-list) reads as no items."""
    try:
        raw = json.loads((path or STAGE_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    items = raw.get("items") if isinstance(raw, dict) else raw
    if not isinstance(items, list):
        return []
    return [
        {k: str(v) for k, v in it.items() if isinstance(v, str | int | float)}
        for it in items[:MAX_ITEMS]
        if isinstance(it, dict)
    ]


def clean_item(raw: dict, cutoff: str, today: str) -> tuple[dict | None, str]:
    """(inert item, '') or (None, why it was refused). Field lengths, https URL, date window."""
    out: dict = {}
    for field, limit in LIMITS.items():
        text = lg.plain(raw.get(field, ""))
        if not text:
            return None, f"missing {field}"
        out[field] = text[:limit].rstrip()
    url = str(raw.get("url", "")).strip()
    if not (url.startswith("https://") and lg.SAFE_URL.fullmatch(url)):
        return None, "not a clean https url"
    day = str(raw.get("date", "")).strip()
    if not DATE_RE.match(day) or not (cutoff <= day <= today):
        return None, "date outside the window"
    if len(out["quote"].split()) < MIN_QUOTE_WORDS:
        return None, "quote too short to check"
    out["url"], out["date"] = url, day
    return out, ""


# --- Network safety ------------------------------------------------------------------------
def public_url(url: str, resolve: Callable[[str], list[str]] | None = None) -> bool:
    """True for an https URL whose host is a public address: not an IP literal in a private,
    loopback, link-local or metadata range, and every address the name resolves to is global.
    A page fetched from a model-chosen URL must not be a way into the user's network."""
    parts = urllib.parse.urlparse(url)
    host = (parts.hostname or "").lower()
    if parts.scheme != "https" or not host or host == "localhost" or host.endswith(".local"):
        return False
    try:
        addrs = [host] if ipaddress.ip_address(host) else []
    except ValueError:
        try:
            addrs = (resolve or _resolve)(host)
        except OSError:
            return False
    return bool(addrs) and all(ipaddress.ip_address(a).is_global for a in addrs)


def _resolve(host: str) -> list[str]:
    return sorted({info[4][0] for info in socket.getaddrinfo(host, 443, proto=socket.IPPROTO_TCP)})


def fetch_page(url: str, resolve: Callable[[str], list[str]] | None = None) -> tuple[int, str, str]:
    """GET `url` following redirects by hand, re-checking every hop is a public https URL.
    Returns (status, final url, text); (0, url, "") when a hop is refused or the fetch fails."""
    import requests  # local import keeps offline unit tests import-clean

    headers = {"User-Agent": c.HTTP_USER_AGENT}
    current = url
    for _ in range(REDIRECT_HOPS + 1):
        if not public_url(current, resolve):
            return 0, current, ""
        try:
            resp = requests.get(
                current, timeout=25, headers=headers, allow_redirects=False, stream=True
            )
        except Exception:  # noqa: BLE001 - a failed fetch is a dropped item
            return 0, current, ""
        if resp.status_code in (301, 302, 303, 307, 308) and resp.headers.get("location"):
            current = urllib.parse.urljoin(current, resp.headers["location"])
            continue
        body = b""
        for chunk in resp.iter_content(65536):
            body += chunk
            if len(body) > PAGE_MAX:
                break
        return resp.status_code, current, body.decode(resp.encoding or "utf-8", "replace")
    return 0, current, ""


# --- Grounding -----------------------------------------------------------------------------
class _Text(HTMLParser):
    """The visible text of a page: no scripts or styles."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in ("script", "style", "noscript"):
            self._skip += 1

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style", "noscript") and self._skip:
            self._skip -= 1

    def handle_data(self, data: str) -> None:
        if not self._skip:
            self.parts.append(data)


def norm(text: str) -> str:
    """Lowercase, quotes and dashes unified, everything but letters and digits as one space:
    the comparison ignores typography, markup whitespace and punctuation, not words."""
    text = text.lower().replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text).split())


def page_text(html: str) -> str:
    parser = _Text()
    parser.feed(html[:PAGE_MAX])
    return norm(" ".join(parser.parts))


def quote_on_page(quote: str, html: str) -> bool:
    """The session's verbatim quote appears in the page's visible text (typography ignored)."""
    needle = norm(quote)
    return len(needle.split()) >= MIN_QUOTE_WORDS and needle in page_text(html)


# --- Merge ---------------------------------------------------------------------------------
def week_id(now: str) -> str:
    year, week, _ = datetime.strptime(now, "%Y-%m-%d").isocalendar()
    return f"{year}-W{week:02d}"


def merge(
    raw_items: list[dict],
    now: str,
    days: int = 7,
    known: tuple[set[str], set[str]] | None = None,
    titles: list[frozenset[str]] | None = None,
    fetch: Fetcher = fetch_page,
    clock: Callable[[], float] = time.monotonic,
) -> tuple[list[dict], dict[str, int]]:
    """(verified items, {reason: how many were dropped}). Nothing is kept on the model's word."""
    cutoff = (datetime.strptime(now, "%Y-%m-%d") - timedelta(days=days)).strftime("%Y-%m-%d")
    ids, urls = known if known is not None else lg.load_known()
    held_titles = lg.load_known_titles() if titles is None and known is None else (titles or [])
    kept: list[dict] = []
    dropped: dict[str, int] = {}
    seen: set[str] = set()
    started = clock()

    def drop(why: str) -> None:
        dropped[why] = dropped.get(why, 0) + 1

    for raw in raw_items:
        item, why = clean_item(raw, cutoff, now)
        if item is None:
            drop(why)
            continue
        key = c.normalize_url(item["url"])
        if key in seen:
            drop("duplicate in this pass")
        elif key in urls or lg.arxiv_id(item["url"]) in ids:
            drop("already in the pipeline")
        elif lg.title_known(item["title"], held_titles):
            drop("already in the pipeline (title)")
        elif clock() - started > MERGE_TIME_CAP_S:
            drop("not checked: merge time cap")
        else:
            status, final, html = fetch(item["url"])
            if status != 200:
                drop(f"page not readable (status {status})")
            elif not quote_on_page(item["quote"], html):
                drop("quote not on the page")
            else:
                seen.add(key)
                kept.append(
                    {
                        "id": "res-" + hashlib.sha1(item["url"].encode()).hexdigest()[:12],
                        **item,
                        "page_checked": True,
                    }
                )
    return kept, dropped


def load_state(path: Path | None = None) -> dict:
    try:
        data = json.loads((path or STATE_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("weeks"), dict):
        return {"version": 1, "weeks": {}}
    return data


def record(
    state: dict, now: str, items: list[dict], dropped: dict[str, int], proposed: int,
    cost: float | None, model: str,
) -> dict:  # fmt: skip
    state["weeks"][week_id(now)] = {
        "generated": now,
        "model": model,
        "cost_usd": None if cost is None else round(float(cost), 4),
        "proposed": proposed,
        "kept": len(items),
        "dropped": dropped,
        "items": items,
    }
    # Keep the last 12 weeks: the state is a log, not an archive.
    for old in sorted(state["weeks"])[:-12]:
        del state["weeks"][old]
    return state


def current_items(state: dict, now: str) -> tuple[list[dict], dict]:
    """This ISO week's verified items and the week's meta (cost, counts)."""
    rec = state.get("weeks", {}).get(week_id(now)) or {}
    items = [i for i in rec.get("items") or [] if isinstance(i, dict) and i.get("page_checked")]
    return items, {k: v for k, v in rec.items() if k != "items"}


def session_cost(path: Path) -> str:
    """`total_cost_usd` from a `claude -p --output-format json` result, as a plain number
    string, or '' when the file has none (an unreadable cost is recorded as unknown)."""
    try:
        value = json.loads(path.read_text(encoding="utf-8")).get("total_cost_usd")
    except (OSError, ValueError, AttributeError):
        return ""
    if isinstance(value, bool) or not isinstance(value, int | float) or value < 0:
        return ""
    return f"{float(value):.4f}"


def summarize_session(path: Path) -> str:
    """One log line on how a `claude -p` session ended: subtype, turns, permission denials
    (the tool names, never their inputs) and the first 200 characters of its closing text,
    scrubbed of anything URL-like. Enough to tell an empty pass from a blocked one."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "[research] session result unreadable"
    if not isinstance(data, dict):
        return "[research] session result unreadable"
    denials = data.get("permission_denials")
    names = (
        sorted({str(d.get("tool_name", "?")) for d in denials if isinstance(d, dict)})
        if isinstance(denials, list)
        else []
    )
    closing = lg.plain(str(data.get("result") or ""))[:200]
    return (
        f"[research] ended: subtype={str(data.get('subtype', '?'))[:40]} turns={data.get('num_turns', '?')} "
        f"denied_tools={names or 'none'} closing={closing!r}"
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    sub = ap.add_subparsers(dest="cmd", required=True)
    mg = sub.add_parser("merge", help="verify the staged items and record the survivors")
    mg.add_argument("--cost", type=float, default=None, help="the session's measured USD cost")
    mg.add_argument("--model", default="")
    mg.add_argument("--days", type=int, default=7)
    sub.add_parser("show", help="print this week's recorded items")
    co = sub.add_parser("cost-of", help="print total_cost_usd from a `claude -p` JSON result")
    co.add_argument("file")
    sm = sub.add_parser("summarize", help="one line on how the session ended (for the log)")
    sm.add_argument("file")
    args = ap.parse_args(argv)
    now = c.utcnow().strftime("%Y-%m-%d")
    if args.cmd == "cost-of":
        print(session_cost(Path(args.file)))
        return 0
    if args.cmd == "summarize":
        print(summarize_session(Path(args.file)))
        return 0
    if args.cmd == "show":
        items, meta = current_items(load_state(), now)
        print(json.dumps({"meta": meta, "items": items}, indent=2))
        return 0
    raw = load_stage()
    items, dropped = merge(raw, now, args.days)
    c.save_json(
        STATE_FILE, record(load_state(), now, items, dropped, len(raw), args.cost, args.model)
    )
    cost = "unknown" if args.cost is None else f"${args.cost:.2f}"
    print(
        f"research pass: {len(items)} verified of {len(raw)} proposed (cost {cost}); dropped {dropped}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

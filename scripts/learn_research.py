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
import os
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
MIN_QUOTE_WORDS = 10
MAX_ITEMS = 16
STAGE_MAX_BYTES = 64_000  # a larger stage file is not read at all
FIELD_READ_FACTOR = 4  # a raw field is cut to this many times its limit before any pattern runs
PAGE_MAX = 1_500_000
REDIRECT_HOPS = 4
FETCH_DEADLINE_S = 30  # one page, all hops and reads together
MERGE_TIME_CAP_S = 180
DATE_SLACK_DAYS = 3
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

Fetcher = Callable[[str], tuple[int, str, str]]  # url -> (status, final_url, page text)


# --- Staged output -------------------------------------------------------------------------
def load_stage(path: Path | None = None) -> list[dict]:
    """The session's staged items, shape-checked: a list of dicts with string fields only.
    Anything else (a corrupt file, a non-list) reads as no items."""
    target = path or STAGE_FILE
    try:
        if target.stat().st_size > STAGE_MAX_BYTES:
            return []
        raw = json.loads(target.read_text(encoding="utf-8"))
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
        text = lg.plain(str(raw.get(field, ""))[: limit * FIELD_READ_FACTOR])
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
    A page fetched from a model-chosen URL must not be a way into the user's network. A
    backslash or userinfo is refused: `https://127.0.0.1\\@ok.example/` is ok.example to
    urlparse and 127.0.0.1 to requests."""
    parts = urllib.parse.urlparse(url)
    if not lg.SAFE_URL.fullmatch(url) or "@" in parts.netloc:
        return False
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


def fetch_page(
    url: str,
    resolve: Callable[[str], list[str]] | None = None,
    clock: Callable[[], float] = time.monotonic,
    allow: Callable[[str], bool] | None = None,
) -> tuple[int, str, str]:
    """GET `url` following redirects by hand, re-checking every hop is a public https URL
    (and one `allow` accepts, when given) before it is contacted.
    Returns (status, final url, text); (0, url, "") when a hop is refused, the fetch fails or
    FETCH_DEADLINE_S passes (a server that trickles one byte at a time cannot hold the merge)."""
    import requests  # local import keeps offline unit tests import-clean

    headers = {"User-Agent": c.HTTP_USER_AGENT}
    current = url
    started = clock()
    for _ in range(REDIRECT_HOPS + 1):
        refused = allow is not None and not allow(current)
        if refused or not public_url(current, resolve) or clock() - started > FETCH_DEADLINE_S:
            return 0, current, ""
        try:
            resp = requests.get(
                current, timeout=(5, 15), headers=headers, allow_redirects=False, stream=True
            )
        except Exception:  # noqa: BLE001 - a failed fetch is a dropped item
            return 0, current, ""
        try:
            if resp.status_code in (301, 302, 303, 307, 308) and resp.headers.get("location"):
                current = urllib.parse.urljoin(current, resp.headers["location"])
                continue
            body = b""
            for chunk in resp.iter_content(65536):
                body += chunk
                if len(body) > PAGE_MAX or clock() - started > FETCH_DEADLINE_S:
                    return 0, current, ""
            return resp.status_code, current, _decode(body, resp.encoding)
        except Exception:  # noqa: BLE001 - a read that fails is a dropped item
            return 0, current, ""
        finally:
            close = getattr(resp, "close", None)
            if close:
                close()
    return 0, current, ""


def _decode(body: bytes, encoding: str | None) -> str:
    """Text from the bytes; a charset the server names that Python does not know (or a codec
    that is not a text one) falls back to UTF-8 instead of crashing the merge."""
    try:
        return body.decode(encoding or "utf-8", "replace")
    except (LookupError, TypeError):
        return body.decode("utf-8", "replace")


# --- Grounding -----------------------------------------------------------------------------
VOID_TAGS = frozenset(
    "area base br col embed hr img input link meta param source track wbr".split()
)
# Not `form` (some sites wrap the whole page in one) and not `head` (</head> may be omitted, and
# the page would be blanked): script, style and template inside the head are skipped anyway.
SKIP_TAGS = frozenset("script style noscript template nav footer aside svg".split())
HIDDEN_STYLE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden", re.I)
MAX_DEPTH = 400  # open elements tracked; a page nested deeper stops being tracked


class _Text(HTMLParser):
    """The text a reader sees as the page's content: not scripts or styles, not navigation,
    footers, sidebars or templates, and not elements marked hidden. Boilerplate and hidden
    text can no longer 'ground' a quote. Linear in the page: an end tag is looked up in a
    count of open tags, and popping to its match is amortized over the pushes."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._open: list[str] = []
        self._count: dict[str, int] = {}
        self._skip_at: int | None = None  # stack depth at which skipping began

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag in VOID_TAGS or len(self._open) >= MAX_DEPTH:
            return
        self._open.append(tag)
        self._count[tag] = self._count.get(tag, 0) + 1
        if self._skip_at is None and self._is_hidden(tag, dict(attrs)):
            self._skip_at = len(self._open)

    @staticmethod
    def _is_hidden(tag: str, attrs: dict) -> bool:
        return (
            tag in SKIP_TAGS
            or "hidden" in attrs
            or str(attrs.get("aria-hidden", "")).lower() == "true"
            or bool(HIDDEN_STYLE.search(str(attrs.get("style") or "")))
        )

    def handle_endtag(self, tag: str) -> None:
        if not self._count.get(tag):
            return  # a stray end tag closes nothing
        while self._open:
            top = self._open.pop()
            self._count[top] -= 1
            if top == tag:
                break
        if self._skip_at is not None and len(self._open) < self._skip_at:
            self._skip_at = None

    def handle_data(self, data: str) -> None:
        if self._skip_at is None:
            self.parts.append(data)


BLOCK_TAGS = frozenset(
    "p div li ul ol h1 h2 h3 h4 h5 h6 section article main header blockquote figcaption figure "
    "table tr td th br hr pre dt dd".split()
)


class _Lines(_Text):
    """The same content text with a line break at each block element, so a sentence split by
    inline markup stays whole and two paragraphs never run together. Also the page title.
    A linked superscript is a footnote mark and is dropped ("windows1"); any other is written
    with a caret, so 10<sup>6</sup> does not become 106."""

    def __init__(self) -> None:
        super().__init__()
        self.title: list[str] = []
        self._sup: list[str] | None = None
        self._footnote = False

    def handle_starttag(self, tag: str, attrs: list) -> None:
        super().handle_starttag(tag, attrs)
        if tag == "sup":
            self._end_sup()
            self._sup, self._footnote = [], False
        elif tag in ("a", "button"):
            self._footnote = True
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        super().handle_endtag(tag)
        if not self._count.get("sup"):  # closed, or popped by the end of its paragraph
            self._end_sup()
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def _end_sup(self) -> None:
        if self._sup and not self._footnote:
            self.parts.append("^" + "".join(self._sup))
        self._sup = None

    def handle_data(self, data: str) -> None:
        if self._open and self._open[-1] == "title" and not self._count.get("body"):
            self.title.append(data)
        elif self._sup is not None and self._skip_at is None:
            self._sup.append(data)
        else:
            super().handle_data(data)


def readable_text(html: str) -> tuple[str, str]:
    """(title, content text) of a page, verbatim, one line per block (`common.fetch_direct`)."""
    parser = _Lines()
    parser.feed(html[:PAGE_MAX])
    lines = (" ".join(line.split()) for line in "".join(parser.parts).split("\n"))
    return " ".join("".join(parser.title).split()), "\n".join(x for x in lines if x)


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
    """The session's verbatim quote (at least MIN_QUOTE_WORDS words) appears, word for word, in
    the page's content text. Typography and punctuation are ignored; a partial word is not a
    match."""
    needle = norm(quote)
    return len(needle.split()) >= MIN_QUOTE_WORDS and f" {needle} " in f" {page_text(html)} "


PAGE_DATE = re.compile(
    r"""(?:article:published_time|datePublished|og:published_time|pubdate|"date"|itemprop=["']datePublished["'])"""
    r"""[^0-9]{0,40}(\d{4}-\d{2}-\d{2})""",
    re.I,
)
TIME_TAG = re.compile(r"<time\b[^>]{1,300}?datetime=[\"']?(\d{4}-\d{2}-\d{2})", re.I)
DATE_SCAN_BYTES = (
    200_000  # the publish date is near the top; the rest of a huge page is not scanned
)


def page_date(html: str) -> str:
    """The publish date the page itself declares (meta tag, JSON-LD or a <time datetime>), as
    YYYY-MM-DD, or '' when it declares none. The model's date is only a claim."""
    head = html[:DATE_SCAN_BYTES]
    found = PAGE_DATE.search(head) or TIME_TAG.search(head)
    return found.group(1) if found else ""


def date_matches(model_day: str, html: str) -> tuple[bool, bool]:
    """(consistent, declared): False/True when the page declares a date more than DATE_SLACK_DAYS
    from the model's; True/False when the page declares none (unverified, kept and flagged)."""
    declared = page_date(html)
    if not declared:
        return True, False
    try:
        gap = abs(
            (
                datetime.strptime(declared, "%Y-%m-%d") - datetime.strptime(model_day, "%Y-%m-%d")
            ).days
        )
    except ValueError:
        return True, False
    return gap <= DATE_SLACK_DAYS, True


# --- Merge ---------------------------------------------------------------------------------
def week_id(now: str) -> str:
    """The list's cycle, named by an ISO week: the ISO week of three days earlier, so Sunday
    through Wednesday (the list's day and its Monday-Wednesday catch-up) are one cycle and
    the next Sunday starts a new one. A plain ISO week would split Sunday from its Monday
    catch-up, which then ran a second pass and could not find Sunday's items."""
    year, week, _ = (datetime.strptime(now, "%Y-%m-%d") - timedelta(days=3)).isocalendar()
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
            elif not date_matches(item["date"], html)[0]:
                drop("date not the page's date")
            else:
                seen.add(key)
                kept.append(
                    {
                        "id": "res-" + hashlib.sha1(item["url"].encode()).hexdigest()[:12],
                        **item,
                        "page_checked": True,
                        "date_checked": date_matches(item["date"], html)[1],
                    }
                )
    return kept, dropped


def save_atomic(path: Path, data: dict) -> None:
    """Write to a temp file and rename: a merge killed by its alarm leaves the old file, never
    a truncated one that `git add -u` would commit."""
    tmp = path.with_name(path.name + ".tmp")
    c.save_json(tmp, data)
    os.replace(tmp, path)


def load_state(path: Path | None = None) -> dict:
    try:
        data = json.loads((path or STATE_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("weeks"), dict):
        return {"version": 1, "weeks": {}}
    return data


def combine(
    prev: dict | None, items: list[dict], dropped: dict[str, int], proposed: int, cost: float | None
) -> tuple[list[dict], dict[str, int], int, float | None]:
    """Fold one pass into the week's record (`merge --accumulate`): items joined (earlier first),
    drop counts and proposals summed, costs summed (unknown only if every pass's was)."""
    if not prev:
        return items, dropped, proposed, cost
    before = [t for t in map(trusted_item, prev.get("items") or []) if t]
    old = prev.get("dropped") if isinstance(prev.get("dropped"), dict) else {}
    total = {str(k)[:80]: v for k, v in old.items() if isinstance(v, int) and v >= 0}
    for why, n in dropped.items():
        total[why] = total.get(why, 0) + n
    costs = [
        x
        for x in (prev.get("cost_usd"), cost)
        if isinstance(x, int | float) and not isinstance(x, bool)
    ]
    before_proposed = prev.get("proposed")
    return (
        before + items,
        total,
        proposed
        + (before_proposed if isinstance(before_proposed, int) and before_proposed >= 0 else 0),
        round(sum(costs), 4) if costs else None,
    )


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


def trusted_item(item: object) -> dict | None:
    """A state-file record re-validated as if it had just been staged. The state file is a
    tracked data file; code that read it back on trust would render whatever anything wrote
    there. Fields are made inert again, the URL and date re-checked, the id re-derived."""
    if not isinstance(item, dict) or item.get("page_checked") is not True:
        return None
    out: dict = {}
    for field, limit in LIMITS.items():
        text = lg.plain(str(item.get(field, ""))[: limit * FIELD_READ_FACTOR])[:limit].rstrip()
        if not text:
            return None
        out[field] = text
    url, day = str(item.get("url", "")), str(item.get("date", ""))
    if not (url.startswith("https://") and lg.SAFE_URL.fullmatch(url) and DATE_RE.match(day)):
        return None
    out.update(
        url=url,
        date=day,
        id="res-" + hashlib.sha1(url.encode()).hexdigest()[:12],
        page_checked=True,
        date_checked=item.get("date_checked") is True,
    )
    return out


def current_items(state: dict, now: str) -> tuple[list[dict], dict]:
    """This ISO week's verified items (re-validated on read) and the week's meta."""
    rec = state.get("weeks", {}).get(week_id(now)) or {}
    items = [t for t in map(trusted_item, rec.get("items") or []) if t]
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
    closing = lg.plain(str(data.get("result") or "")[:600])[:200]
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
    mg.add_argument(
        "--accumulate",
        action="store_true",
        help="add to this cycle's record (a later pass) instead of replacing it",
    )
    sub.add_parser("show", help="print this week's recorded items")
    co = sub.add_parser("cost-of", help="print total_cost_usd from a `claude -p` JSON result")
    co.add_argument("file")
    sub.add_parser("cycle", help="print the current cycle id (used by run_weekly_research.sh)")
    sm = sub.add_parser("summarize", help="one line on how the session ended (for the log)")
    sm.add_argument("file")
    args = ap.parse_args(argv)
    now = c.utcnow().strftime("%Y-%m-%d")
    if args.cmd == "cycle":
        print(week_id(now))
        return 0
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
    state = load_state()
    prev = state["weeks"].get(week_id(now)) if args.accumulate else None
    held = [t for t in map(trusted_item, (prev or {}).get("items") or []) if t]
    ids, urls = lg.load_known()
    known = (ids, urls | {c.normalize_url(i["url"]) for i in held})
    titles = lg.load_known_titles() + [lg.tokens(i["title"]) for i in held]
    items, dropped = merge(raw, now, args.days, known=known, titles=titles)
    items, dropped, proposed, cost = combine(prev, items, dropped, len(raw), args.cost)
    save_atomic(STATE_FILE, record(state, now, items, dropped, proposed, cost, args.model))
    args.cost = cost
    raw = [None] * proposed  # the printed count below is the cycle's
    cost = "unknown" if args.cost is None else f"${args.cost:.2f}"
    print(
        f"research pass: {len(items)} verified of {len(raw)} proposed (cost {cost}); dropped {dropped}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

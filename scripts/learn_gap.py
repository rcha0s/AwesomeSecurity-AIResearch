#!/usr/bin/env python3
"""
learn_gap.py - the weekly list's gap sweep: what the daily scan does not hold (ISA F13).

The daily pipeline reads what its registered sources publish. Two things it leaves out on
purpose or by reach: arXiv preprints without a quality signal (the paper gate drops them),
and Hacker News threads below its velocity floor. This sweep pulls both for the last
`learning.weekly.days` days with keyless, dated APIs, keeps what matches the AI-security
terms, and drops everything the pools, the archive or the story ledger already hold. What is
left is "not in the pipeline yet": a candidate to read, not a vetted finding.

No model, no spend: arXiv's and Hacker News's public search APIs, about 40 requests a week.
Every field is the API's own (title, link, date, points, the abstract's first sentence).
A failure of either source is reported, never raised: the weekly list still builds.
"""

from __future__ import annotations

import hashlib
import re
import time
import urllib.parse
from collections.abc import Callable
from datetime import datetime, timedelta

import common as c
import ingest_conferences as conf
import ingest_hn as hn

ARXIV_CATS = "(cat:cs.CR OR cat:cs.AI OR cat:cs.LG OR cat:cs.CL)"
ARXIV_ID = re.compile(r"arxiv\.org/(?:abs|pdf)/([0-9]{4}\.[0-9]{4,5})", re.I)
GAP_DEFAULTS = {
    "gap_terms": [
        "prompt injection",
        "jailbreak",
        "agent security",
        "MCP",
        "backdoor",
        "data poisoning",
        "red teaming",
        "model supply chain",
        "guardrail",
        "tool poisoning",
    ],
    "gap_max": 10,
    "gap_arxiv_per_term": 25,
    "gap_hn_min_points": 40,
    # Stop issuing requests after this many seconds: a hung source must not stall the scan
    # (each request can wait 30 to 45 s, so 40 of them could run for half an hour).
    "gap_time_cap_s": 120,
}
Fetch = Callable[..., list]


def gap_settings(cfg: dict) -> dict:
    out = {**GAP_DEFAULTS, **{k: v for k, v in cfg.items() if k in GAP_DEFAULTS}}
    out["gap_terms"] = [str(t) for t in out["gap_terms"]]
    for key in ("gap_max", "gap_arxiv_per_term", "gap_hn_min_points", "gap_time_cap_s"):
        out[key] = int(out[key])
    return out


def arxiv_id(url: str) -> str:
    m = ARXIV_ID.search(url or "")
    return m.group(1) if m else ""


def known_keys(texts: list[str]) -> tuple[set[str], set[str]]:
    """(arXiv ids, normalized URLs) found anywhere in the given raw JSON texts: the pools,
    the archive and the story ledger. Text search, so a URL in any field counts."""
    ids: set[str] = set()
    urls: set[str] = set()
    for text in texts:
        ids.update(m.group(1) for m in ARXIV_ID.finditer(text))
        urls.update(
            c.normalize_url(u.rstrip(")],.;:'"))
            for u in re.findall(r'https?://[^"\s\\]+', text)
            if len(u) < 300
        )
    return ids, urls


def load_known() -> tuple[set[str], set[str]]:
    paths = [c.POOL_FILES[t] for t in c.TOPICS] + [c.ARCHIVE_FILE, c.DATA_DIR / "news_stories.json"]
    texts = [p.read_text(encoding="utf-8") for p in paths if p.exists()]
    return known_keys(texts)


def fetch_arxiv(term: str, limit: int) -> list[dict]:
    """Recent arXiv entries for one term, newest first ([] on failure; conf reports it)."""
    import requests  # local import keeps offline unit tests import-clean

    query = f'{ARXIV_CATS} AND all:"{term}"'
    url = (
        f"{conf.ARXIV_API}?search_query={urllib.parse.quote(query)}"
        f"&sortBy=submittedDate&sortOrder=descending&max_results={limit}"
    )
    try:
        resp = requests.get(url, timeout=45, headers={"User-Agent": c.HTTP_USER_AGENT})
        resp.raise_for_status()
    except Exception:  # noqa: BLE001 - best effort
        return []
    return [
        {
            "title": conf._tag(chunk, "title"),
            "summary": conf._tag(chunk, "summary"),
            "published": conf._tag(chunk, "published"),
            "link": conf._tag(chunk, "id"),
            "comment": conf._tag(chunk, "arxiv:comment"),
        }
        for chunk in conf.ENTRY_RE.findall(resp.text)
    ]


def fetch_hn(term: str, since_ts: int, min_points: int) -> list[dict]:
    return hn.search_stories(term, 20, since_ts, min_points)


def _item_id(url: str) -> str:
    return "gap-" + hashlib.sha1(url.encode()).hexdigest()[:12]


SAFE_URL = re.compile(r"https?://[^\s\"<>`]+")


def plain(text: str) -> str:
    """Third-party text made inert for a markdown line: no URLs, brackets, angle brackets,
    backticks or backslashes, so an arXiv or Hacker News title cannot add a live link or
    HTML to a file that is merged unseen."""
    text = re.sub(r"https?://\S+", "", str(text or ""))
    text = re.sub(r"[\[\]()<>`\\]", " ", text)
    return " ".join(text.split())


def _hits(text: str, terms: list[str]) -> int:
    low = text.lower()
    return sum(1 for t in terms if t.lower() in low)


def from_arxiv(entries: list[dict], terms: list[str], cutoff: str) -> list[dict]:
    out = []
    for e in entries:
        day = (e.get("published") or "")[:10]
        url = re.sub(r"v\d+$", "", (e.get("link") or "").replace("http://", "https://"))
        if not (e.get("title") and arxiv_id(url) and day and day >= cutoff):
            continue
        venue = conf.is_accepted(e.get("comment", ""))
        blob = f"{e['title']} {e.get('summary', '')}"
        # On topic: a term in the title, or two different terms in the abstract. The search
        # matches the term anywhere, which admits a music tool that mentions an "agent".
        if not (_hits(e["title"], terms) >= 1 or _hits(blob, terms) >= 2):
            continue
        out.append(
            {
                "id": _item_id(url),
                "title": plain(e["title"]),
                "url": url,
                "source": "arXiv",
                "date": day,
                "why": (
                    "accepted at a venue (per the authors)" if venue else "preprint, no review yet"
                ),
                "snippet": plain(c.clean_summary(e.get("summary", ""), 220)),
                "score": (3 if venue else 0) + _hits(blob, terms),
            }
        )
    return out


def from_hn(hits: list[dict], terms: list[str], cutoff: str) -> list[dict]:
    out = []
    for h in hits:
        title = plain(h.get("title"))
        oid = h.get("objectID")
        url = h.get("url") or (hn.HN_ITEM + str(oid) if oid else "")
        day = (h.get("created_at") or "")[:10]
        if not (title and SAFE_URL.fullmatch(url) and day and day >= cutoff):
            continue
        if not _hits(title, terms):  # Algolia matches the body too: the title must be on topic
            continue
        points, comments = int(h.get("points") or 0), int(h.get("num_comments") or 0)
        out.append(
            {
                "id": _item_id(url),
                "title": title,
                "url": url,
                "source": "Hacker News",
                "date": day,
                "why": f"{points} points, {comments} comments on Hacker News",
                "snippet": "",
                "score": _hits(title, terms) + points / 100,
            }
        )
    return out


def sweep(
    cfg: dict,
    now: str,
    days: int,
    known: tuple[set[str], set[str]] | None = None,
    arxiv: Fetch = fetch_arxiv,
    hacker: Fetch = fetch_hn,
    pause: float = conf.REQUEST_SPACING_SECONDS,
    clock: Callable[[], float] = time.monotonic,
) -> tuple[list[dict], list[str]]:
    """(candidates not in the pipeline, notes on any source that failed). Best first."""
    g = gap_settings(cfg)
    cutoff = (datetime.strptime(now, "%Y-%m-%d") - timedelta(days=days)).strftime("%Y-%m-%d")
    since_ts = int((datetime.strptime(cutoff, "%Y-%m-%d")).timestamp())
    ids, urls = known if known is not None else load_known()
    found: dict[str, dict] = {}
    notes: list[str] = []
    ax_ok = hn_ok = 0
    started = clock()
    for term in g["gap_terms"]:
        if clock() - started > g["gap_time_cap_s"]:
            notes.append(f"stopped at the {g['gap_time_cap_s']} s time cap, before {term!r}")
            break
        entries = arxiv(term, g["gap_arxiv_per_term"])
        ax_ok += bool(entries)
        for item in from_arxiv(entries, g["gap_terms"], cutoff):
            found.setdefault(item["url"], item)
        hits = hacker(term, since_ts, g["gap_hn_min_points"])
        hn_ok += bool(hits)
        for item in from_hn(hits, g["gap_terms"], cutoff):
            found.setdefault(item["url"], item)
        if pause:
            time.sleep(pause)
    if not ax_ok:
        notes.append("arXiv returned nothing (down, or no match)")
    if not hn_ok:
        notes.append("Hacker News returned nothing (down, or no match)")
    fresh = [
        i
        for i in found.values()
        if arxiv_id(i["url"]) not in ids and c.normalize_url(i["url"]) not in urls
    ]
    fresh.sort(key=lambda i: (i["score"], i["date"]), reverse=True)
    return fresh, notes  # all of them: the caller cuts to gap_max after marks and carry-over

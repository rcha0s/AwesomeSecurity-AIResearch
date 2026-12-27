#!/usr/bin/env python3
"""
ingest_sitemap.py — Discover recent pages from sitemap-only sources.

Some labs (Anthropic's blog is the motivating case) publish no RSS/Atom feed
and render their index pages client-side, so neither feedparser nor a plain
HTML scrape works. Most of those sites still serve a static `sitemap.xml`
with a `<lastmod>` per page — this script treats that as the feed substitute
for any `research_index`-type source registered in data/sources.json.

For each registered source, fetches `{scheme}://{netloc}/sitemap.xml`
(cached per host — several sources can share one sitemap), keeps only the
URLs whose path falls under that source's own URL path prefix, and — for
the ones with `<lastmod>` inside the freshness window — fetches the real
page text via the shared Jina Reader helper. A URL slug alone (e.g.
"disrupting-ai-espionage") is too terse for the keyword classifier to place
reliably; the real title + body is what RSS/GHSA candidates get for free
from their feed/API and what this source type otherwise lacks entirely.
A fresh `<lastmod>` only earns the fetch: when the fetched page states its
own `Published Time`, that date is the candidate's, and a page older than the
window is dropped (site rebuilds re-date old posts).
The fetched body is persisted immediately (raw_path), so fetch_article.py's
later pass has nothing left to do for these candidates.

A source with no working sitemap (missing, non-XML, or an app shell for any
path) falls back to its own index page: links that carry a "Published <date>"
line (alignment.anthropic.com). With neither it is skipped, not treated as a
hard error, and the log says 0 dated posts. red.anthropic.com is such a case and
loses nothing: since late 2026 it redirects to anthropic.com/research/team/
frontier-red-team, whose posts the anthropic.com sitemap lists. A page whose
fetch fails twice is dropped, not staged on its lastmod: without the page
there is no date of its own, and lastmod is often a rebuild's.

Usage:
    python scripts/ingest_sitemap.py --dry-run
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

import aggregate as agg
import common as c
import sources_registry as sr

try:
    import requests
except ImportError:  # pragma: no cover - environment guard
    sys.exit("Missing dependencies. Run: pip install -r requirements.txt")

SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def sitemap_url_for(source_url: str) -> str:
    """The site-root sitemap for any page URL, e.g. .../research -> .../sitemap.xml."""
    p = urlparse(source_url)
    return f"{p.scheme}://{p.netloc}/sitemap.xml"


def fetch_sitemap(url: str) -> list[tuple[str, str]]:
    """Return [(loc, lastmod), ...] from a sitemap.xml. [] on any network
    failure or a response that isn't real sitemap XML (some SPAs serve their
    app shell HTML for any path, including /sitemap.xml)."""
    try:
        resp = requests.get(url, timeout=20, headers={"User-Agent": c.HTTP_USER_AGENT})
        resp.raise_for_status()
    except Exception:  # noqa: BLE001 - discovery is best-effort
        return []
    try:
        root = ET.fromstring(resp.content)
    except ET.ParseError:
        return []
    out: list[tuple[str, str]] = []
    for url_el in root.findall(f"{SITEMAP_NS}url"):
        loc = (url_el.findtext(f"{SITEMAP_NS}loc") or "").strip()
        lastmod = (url_el.findtext(f"{SITEMAP_NS}lastmod") or "").strip()
        if loc:
            out.append((loc, lastmod))
    return out


class _Links(HTMLParser):
    """[(href, link text)] of a page, in linear time (a regex over `<a ...>...</a>` is
    quadratic on a page of unclosed tags)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.items: list[tuple[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list) -> None:
        if tag == "a":
            self._href, self._text = str(dict(attrs).get("href") or ""), []

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._href:
            self.items.append((self._href, " ".join(self._text)))
            self._href = None

    def handle_data(self, data: str) -> None:
        if self._href:
            self._text.append(data)


INDEX_DATE = re.compile(r"Published\s+([A-Z][a-z]+\s+\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})")
INDEX_MAX_CHARS = 2_000_000


def fetch_index(url: str) -> list[tuple[str, str]]:
    """[(post URL, publish date), ...] from a static index page, for a site with no
    sitemap. alignment.anthropic.com lists each post as one link whose text ends in
    "Published December 9th, 2026"; it was registered in July 2026 and gave nothing until
    December. Only links on the page's own host with such a date count. [] on any failure."""
    try:
        resp = requests.get(url, timeout=20, headers={"User-Agent": c.HTTP_USER_AGENT})
        resp.raise_for_status()
        links = _Links()
        links.feed(resp.content.decode("utf-8", "replace")[:INDEX_MAX_CHARS])
        out: list[tuple[str, str]] = []
        for href, text in links.items:
            stated = INDEX_DATE.search(text)
            dt = parse_full_date(f"{stated.group(1)}, {stated.group(2)}") if stated else None
            loc = urljoin(url, href)
            if dt and urlparse(loc)[:2] == urlparse(url)[:2]:
                out.append((loc, dt.strftime("%Y-%m-%d")))
    except Exception:  # noqa: BLE001 - discovery is best-effort
        return []
    return out


WATCH_EVERY_S = 3 * 3600  # how often the watch runs (.github/workflows/harness-watch.yml)


def turn_of(items: list, size: int | None) -> list:
    """`items`, or this run's share of `size` when there are more: a window that moves on
    each watch run, so a rebuild that re-dates fifty old pages can't hide a new one for good.
    It moves by the workflow's run number: GitHub starts the watch 5 to 9 hours apart, mostly
    at the same times of day, so a window moved by the clock kept missing the same pages."""
    if size is None or len(items) <= size:
        return items
    run = os.environ.get("GITHUB_RUN_NUMBER") or ""
    turn = int(run) if run.isdecimal() else int(c.utcnow().timestamp() // WATCH_EVERY_S)
    start = turn * size % len(items)
    return (items[start:] + items[:start])[:size]


def title_from_slug(url: str) -> str:
    """A readable placeholder title from the URL's last path segment; used
    when the real fetch fails or doesn't carry a parseable title."""
    slug = urlparse(url).path.rstrip("/").rsplit("/", 1)[-1]
    words = [w for w in re.split(r"[-_]+", slug) if w]
    return " ".join(w.capitalize() for w in words) or url


def title_from_reader_text(body: str, url: str) -> str:
    """r.jina.ai's Reader output starts with 'Title: <real title>'; fall back
    to the URL slug if the body doesn't carry that line."""
    first_line = (body or "").split("\n", 1)[0]
    if first_line.startswith("Title:"):
        title = first_line[len("Title:") :].strip()
        if title:
            return title
    return title_from_slug(url)


# The page-date helpers live in common (fetch_raw and merge use them too).
reader_published = c.page_published
parse_full_date = c.parse_full_date


def path_prefix_of(source_url: str) -> str:
    path = urlparse(source_url).path.rstrip("/")
    return f"{path}/"


def fetch_body(url: str, tries: int = 2) -> str | None:
    """Real page text via the shared Jina Reader helper, tried twice; None
    when every try fails."""
    for _ in range(tries):
        try:
            return c.fetch_readable(url, timeout=30, max_chars=20000)
        except Exception:  # noqa: BLE001 - a single page miss shouldn't halt ingestion
            continue
    return None


def url_to_candidate(loc: str, lastmod: str, source: dict, rules: dict) -> dict | None:
    """Map one sitemap (loc, lastmod) pair to a candidate; None if off-topic
    or unusable. Mirrors aggregate.build_candidate's shape/fields."""
    nurl = c.normalize_url(loc)
    if not nurl:
        return None
    # lastmod only earned the fetch. A page we couldn't read has no date of its
    # own, and lastmod is a rebuild's date: on 2026-10-25 three failed fetches
    # staged 2022 and Dec 2025 posts as Sep 28 news. Drop it; a real new post
    # is still in the sitemap tomorrow.
    body = fetch_body(loc)
    if not body:
        return None
    dt = reader_published(body) or (c.entry_datetime({"published": lastmod}) if lastmod else None)
    title = title_from_reader_text(body, loc)
    excerpt = c.clean_summary(body, 320)
    blob = f"{title} {body[:3000]}".lower()

    published = dt.strftime("%Y-%m-%d") if dt else c.date_from_url(loc)

    domain = agg.classify_domain(blob, rules, source.get("domains") or []) or agg.lab_label(
        {"article_url": loc, "title": title, "excerpt": excerpt, "published": published}
    )
    if domain is None:
        return None

    cand_id = c.make_id(title, nurl)
    raw_path = c.write_raw(cand_id, body)
    return {
        "id": cand_id,
        "discovered_via": "sitemap",
        "title": title,
        "source_name": source["name"],
        "source_type": source.get("notes", ""),
        "source_url": loc,
        "article_url": loc,
        "tweet_url": None,
        "author": None,
        "published": published,
        "date": dt.strftime("%Y-%m") if dt else None,
        "excerpt": excerpt,
        "raw_path": raw_path,
        **agg.guess_fields(blob, domain, rules),
        "source_id": source.get("id"),
        "source_rank": source.get("rank"),
        "source_topics": source.get("topics", []),
        "retrieved_at": c.utcnow_iso(),
    }


def is_stale(cand: dict, cutoff: datetime) -> bool:
    """True when the candidate's own publish date is older than the cutoff."""
    dt = c.entry_datetime({"published": cand.get("published") or ""})
    return dt is not None and dt < cutoff


def is_after(cand: dict, until: datetime | None) -> bool:
    """True when a backfill's candidate was published after its window (its
    page's own date, else the lastmod it fell back to). Undated is not after:
    add_candidates drops what a backfill can't date."""
    if until is None:
        return False
    dt = c.entry_datetime({"published": cand.get("published") or ""})
    return dt is not None and dt.date() > until.date()


def collect(
    rules: dict,
    cutoff: datetime,
    until: datetime | None = None,
    sources: list[dict] | None = None,
    held: set[str] | None = None,
    max_pages: int | None = None,
    deadline_s: float | None = None,
) -> list[dict]:
    """Fetch every registered research_index source's sitemap (or, without one, its
    static index page) and build fresh candidates for the URLs under that source's own
    path prefix. Team and index pages (`priority_labs.skip`) are never fetched.

    A backfill (`until` set) fetches every page whose lastmod is on or after
    its window's start, since a later rebuild can move lastmod past the window,
    and keeps those whose own publish date falls inside it.

    The 3-hourly watch passes its own `sources`, the URLs already `held` (not fetched
    again), a `max_pages` cap per source (each run takes the next share, `turn_of`) and a
    `deadline_s` after which no further page is fetched."""
    sources = sr.sources_of_type("research_index") if sources is None else sources
    skip_paths = (c.load_config().limits.get("priority_labs") or {}).get("skip")
    sitemap_cache: dict[str, list[tuple[str, str]]] = {}
    candidates: list[dict] = []
    started = time.monotonic()
    for source in sources:
        base = source.get("url") or source.get("handle") or ""
        if not base:
            continue
        sm_url = sitemap_url_for(base)
        if sm_url not in sitemap_cache:
            print(f"-> {source['name']}: {sm_url}")
            sitemap_cache[sm_url] = fetch_sitemap(sm_url)
            if not sitemap_cache[sm_url]:
                sitemap_cache[sm_url] = fetch_index(base)
                found = len(sitemap_cache[sm_url])
                print(f"   ! no usable sitemap; {found} dated post(s) on its index page")
        prefix = path_prefix_of(base)
        due: list[tuple[str, str]] = []
        for loc, lastmod in sitemap_cache[sm_url]:
            if not urlparse(loc).path.startswith(prefix) or c.url_under(loc, skip_paths):
                continue
            dt = c.entry_datetime({"published": lastmod}) if lastmod else None
            if dt is not None and dt < cutoff:
                continue
            if not (held and c.normalize_url(loc) in held):
                due.append((loc, lastmod))
        share = turn_of(due, max_pages)
        if len(share) < len(due):
            print(
                f"   ! {len(due)} pages to read; this run takes {len(share)}, later runs the rest"
            )
        for loc, lastmod in share:
            if deadline_s is not None and time.monotonic() - started > deadline_s:
                print("::warning::sitemap read stopped at its time limit; some pages not checked")
                return candidates
            cand = url_to_candidate(loc, lastmod, source, rules)
            if cand and (is_stale(cand, cutoff) or is_after(cand, until)):
                continue
            if cand:
                candidates.append(cand)
    return candidates


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="don't write changes")
    args = ap.parse_args()

    rules = c.load_yaml(c.SOURCES_FILE)["classification"]
    cutoff, until = c.ingest_window(c.ingest_age_days())
    candidates = collect(rules, cutoff, until)

    if args.dry_run:
        print(f"\n(dry run) {len(candidates)} candidate(s) would be staged:")
        for cand in candidates:
            print(f"   [{cand['guess_topic']}/{cand['guess_domain']}] {cand['title']}")
        return 0

    added = c.add_candidates(candidates)
    print(f"\nStaged {len(added)} new candidate(s) in {c.CANDIDATES_FILE.name}.")
    for cand in added:
        print(f"   [{cand['guess_topic']}/{cand['guess_domain']}] {cand['title']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

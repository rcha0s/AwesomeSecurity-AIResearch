#!/usr/bin/env python3
"""
ingest_json_feeds.py — Discover from keyless JSON feeds (no RSS/Atom exists).

Two registered source types:
  kev_json    CISA Known Exploited Vulnerabilities catalog. Every entry is a
              vulnerability CISA confirms is exploited in the wild, the strongest
              "this matters now" signal in the pipeline. Entries added inside the
              freshness window are staged (de-duped by CVE URL).
  hf_papers   Hugging Face Daily Papers. A listing there is one of the paper
              quality signals (paper_gate), so these papers are admitted by
              construction; each must still keyword-classify on-topic.
  incident_ledger
              hackingincidents.ai /incidents.json: a ledger of attacks where AI was
              used or strongly suspected, each with the articles that report it. The
              site has no feed and every sitemap lastmod is the same day, so the JSON
              is the only usable list. The ledger is a pointer, never the citation:
              each incident stages its primary article (else its first https source),
              and the scan fetches and dates that page itself. The ledger's data is
              untrusted: only http(s) URLs off the ledger's own host are kept, and at
              most MAX_LEDGER_PER_RUN incidents are staged per run, newest first.

Usage:
    python scripts/ingest_json_feeds.py --dry-run
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from urllib.parse import urlparse

import aggregate as agg
import common as c
import paper_gate as pg
import sources_registry as sr

try:
    import requests
except ImportError:  # pragma: no cover - environment guard
    sys.exit("Missing dependencies. Run: pip install -r requirements.txt")

NVD_URL = "https://nvd.nist.gov/vuln/detail/"
# KEV entries are product vulnerabilities; titles rarely hit the AI/web keyword
# rules, so without a fallback nearly all would be dropped. The fallback is a
# taxonomy ID: it routes to product-security like the old "Web Application
# Security" label did, and guess_domain refines it by keyword (ps.mobile, ...).
KEV_DEFAULT_DOMAINS = ["ps.appsec"]
LEDGER_DEFAULT_DOMAINS = ["ais.agent-security"]  # guess_domain refines it by keyword
MAX_LEDGER_PER_RUN = 8  # the ledger adds dozens a month; the batch cut takes few anyway
DAY_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
MONTH_RE = re.compile(r"\d{4}-\d{2}")


def fetch_json(url: str, **params) -> dict | list | None:
    try:
        resp = requests.get(
            url, params=params or None, timeout=45, headers={"User-Agent": c.HTTP_USER_AGENT}
        )
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:  # noqa: BLE001 - discovery is best-effort
        print(f"   ! fetch failed for {url}: {exc}", file=sys.stderr)
        return None


def _base(source: dict, title: str, url: str, published: str | None, excerpt: str) -> dict:
    return {
        "id": c.make_id(title, c.normalize_url(url)),
        "discovered_via": "rss",
        "title": title,
        "source_name": source["name"],
        "source_type": source.get("notes", ""),
        "source_url": url,
        "article_url": url,
        "tweet_url": None,
        "author": None,
        "published": published,
        "date": published[:7] if published else None,
        "excerpt": excerpt,
        "raw_path": None,
        "source_id": source.get("id"),
        "source_rank": source.get("rank"),
        "source_topics": source.get("topics", []),
        "retrieved_at": c.utcnow_iso(),
    }


def _classify(cand: dict, blob: str, fallback: list[str], rules: dict) -> dict | None:
    domain = agg.classify_domain(blob, rules, fallback)
    if domain is None:
        return None
    cand.update(agg.guess_fields(blob, domain, rules))
    return cand


def _day_in(day: str, cutoff: datetime, until: datetime | None) -> bool:
    """A YYYY-MM-DD inside [cutoff, until] (no upper bound without `until`)."""
    if not day or day < cutoff.date().isoformat():
        return False
    return until is None or day <= until.date().isoformat()


def kev_candidates(
    data: dict, source: dict, rules: dict, cutoff: datetime, until: datetime | None = None
) -> list[dict]:
    """KEV entries CISA added in [cutoff, until]: the catalog is the whole list,
    so a backfill window is exact (dateAdded)."""
    out = []
    vulns = data.get("vulnerabilities") if isinstance(data, dict) else None
    for vuln in vulns if isinstance(vulns, list) else []:
        if not isinstance(vuln, dict):
            continue
        added = vuln.get("dateAdded") or ""
        if not _day_in(added, cutoff, until):
            continue
        cve = vuln.get("cveID", "")
        name = vuln.get("vulnerabilityName") or f"{vuln.get('vendorProject')} {vuln.get('product')}"
        title = f"CISA KEV: {name} ({cve}) exploited in the wild"
        excerpt = c.clean_summary(vuln.get("shortDescription", ""), 320)
        cand = _base(source, title, NVD_URL + cve, added, excerpt)
        fallback = source.get("domains") or KEV_DEFAULT_DOMAINS
        cand = _classify(cand, f"{title} {excerpt}", fallback, rules)
        if cand:
            cand["kev"] = {
                k: vuln.get(k) for k in ("cveID", "vendorProject", "product", "dateAdded")
            }
            out.append(cand)
    return out


def hf_candidates(
    items: list[dict],
    source: dict,
    rules: dict,
    cutoff: datetime,
    security_terms: tuple[str, ...] = (),
    until: datetime | None = None,
) -> list[dict]:
    """HF Daily Papers is mostly general ML, so like the broad conference venues an
    item must also name a security concern (`security_terms`) on top of classifying.
    Papers published in [cutoff, until] only."""
    items = [i for i in items if isinstance(i, dict) and isinstance(i.get("paper"), dict)]
    signals = pg.Signals(
        hf_ids={str(i["paper"]["id"]).lower() for i in items if i["paper"].get("id")}
    )
    out = []
    for item in items:
        paper = item["paper"]
        published = (paper.get("publishedAt") or item.get("publishedAt") or "")[:10]
        if not paper.get("id") or not _day_in(published, cutoff, until):
            continue
        title = " ".join((paper.get("title") or "").split())
        url = f"https://arxiv.org/abs/{paper['id']}"
        excerpt = c.clean_summary(paper.get("summary", ""), 320)
        if security_terms and not any(t in f"{title} {excerpt}".lower() for t in security_terms):
            continue
        cand = _base(source, title, url, published, excerpt)
        cand["hf_upvotes"] = paper.get("upvotes")
        cand = _classify(cand, f"{title} {excerpt}", [], rules)  # strict: keywords only
        if cand and pg.admit(cand, signals)[0]:
            out.append(cand)
    return out


def _ledger_article(incident: dict, ledger_host: str) -> dict | None:
    """The incident's citation: its primary source, else its first usable one. Only an
    http(s) URL on another host counts: the ledger page itself is a pointer."""
    usable = []
    for src in incident.get("sources") if isinstance(incident.get("sources"), list) else []:
        url = src.get("url") if isinstance(src, dict) else None
        parts = urlparse(url) if isinstance(url, str) else None
        host = (parts.hostname or "").lower() if parts else ""
        if parts and parts.scheme in ("http", "https") and host and not host.endswith(ledger_host):
            usable.append(src)
    usable.sort(key=lambda s: not s.get("primary"))  # stable: primary first
    return usable[0] if usable else None


def _ledger_day(incident: dict, article: dict) -> str | None:
    """A day the ledger gives for this story (its article's, else the incident's), or None."""
    for value in (article.get("date"), incident.get("date")):
        if isinstance(value, str) and DAY_RE.fullmatch(value):
            return value
    return None


def _ledger_in_window(
    incident: dict, day: str | None, cutoff: datetime, until: datetime | None
) -> bool:
    """A day is judged exactly. A month-only incident stays when its month overlaps the
    window; the page's own date, checked when the scan fetches it, decides the rest."""
    if day:
        return _day_in(day, cutoff, until)
    month = incident.get("date")
    if not isinstance(month, str) or not MONTH_RE.fullmatch(month):
        return False
    return cutoff.strftime("%Y-%m") <= month <= (until or c.utcnow()).strftime("%Y-%m")


def incident_candidates(
    data: dict,
    source: dict,
    rules: dict,
    cutoff: datetime,
    until: datetime | None = None,
    limit: int = MAX_LEDGER_PER_RUN,
) -> list[dict]:
    """Stage each in-window incident through its own article (see the module docstring).
    Newest first (day-dated before month-only), at most `limit`."""
    ledger_host = (urlparse(source.get("handle") or "").hostname or "").lower()
    rows = data.get("incidents") if isinstance(data, dict) else None
    out = []
    for incident in rows if isinstance(rows, list) else []:
        if not isinstance(incident, dict) or not ledger_host:
            continue
        article = _ledger_article(incident, ledger_host)
        title = " ".join(str(incident.get("title") or "").split())
        if not article or not title:
            continue
        day = _ledger_day(incident, article)
        if not _ledger_in_window(incident, day, cutoff, until):
            continue
        excerpt = c.clean_summary(str(incident.get("summary") or ""), 320)
        cand = _base(source, title, article["url"], day, excerpt)
        cand["date"] = day[:7] if day else incident["date"]
        cand = _classify(
            cand, f"{title} {excerpt}", source.get("domains") or LEDGER_DEFAULT_DOMAINS, rules
        )
        if cand:
            cand["incident_ledger"] = {
                "id": str(incident.get("id") or "")[:120],
                "confidence": str(incident.get("confidence") or "")[:20],
            }
            out.append((day or cand["date"], cand))
    out.sort(key=lambda row: row[0], reverse=True)  # stable; "2026-11-23" sorts above "2026-11"
    return [cand for _, cand in out[:limit]]


def collect(
    rules: dict,
    cutoff: datetime,
    security_terms: tuple[str, ...] = (),
    until: datetime | None = None,
) -> list[dict]:
    """Stage KEV and HF independently: a failure in one never sinks the other.
    HF is asked for one day per call: the last week, or each day of a backfill."""
    out: list[dict] = []
    for source in sr.sources_of_type("kev_json"):
        print(f"-> {source['name']}: {source['handle']}")
        try:
            out += kev_candidates(fetch_json(source["handle"]), source, rules, cutoff, until)
        except Exception as exc:  # noqa: BLE001
            print(f"   ! KEV ingest failed: {exc}", file=sys.stderr)
    for source in sr.sources_of_type("incident_ledger"):
        print(f"-> {source['name']}: {source['handle']}")
        try:
            out += incident_candidates(fetch_json(source["handle"]), source, rules, cutoff, until)
        except Exception as exc:  # noqa: BLE001
            print(f"   ! incident ledger ingest failed: {exc}", file=sys.stderr)
    for source in sr.sources_of_type("hf_papers"):
        print(f"-> {source['name']}: {source['handle']}")
        try:
            items: list = []
            for day in c.window_days(pg.HF_LOOKBACK_DAYS):
                day_items = fetch_json(source["handle"], date=day, limit=100)
                if isinstance(day_items, list):
                    items += day_items
            out += hf_candidates(items, source, rules, cutoff, security_terms, until)
        except Exception as exc:  # noqa: BLE001
            print(f"   ! HF Daily Papers ingest failed: {exc}", file=sys.stderr)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="don't write changes")
    args = ap.parse_args()

    cfg = c.load_yaml(c.SOURCES_FILE)
    terms = tuple(t.lower() for t in cfg.get("conferences", {}).get("security_terms", []))
    cutoff, until = c.ingest_window(c.ingest_age_days())
    candidates = collect(cfg["classification"], cutoff, terms, until)
    print(f"\nFound {len(candidates)} JSON-feed candidate(s).")
    if args.dry_run:
        for cand in candidates:
            print(f"   [{cand['guess_topic']}/{cand['guess_domain']}] {cand['title'][:90]}")
        return 0
    added = c.add_candidates(candidates)
    print(f"Staged {len(added)} new candidate(s) in {c.CANDIDATES_FILE.name}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

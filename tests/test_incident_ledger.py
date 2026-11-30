"""hackingincidents.ai as a source: incidents.json is read, each incident is staged through
its own article, and nothing the ledger says is trusted beyond a URL and a title."""

from __future__ import annotations

import datetime as dt

import allowlist
import common as c
import ingest_json_feeds as ijf
import sources_registry as sr
from conftest import FIXED_NOW

RULES = c.load_yaml(c.SOURCES_FILE)["classification"]
SRC = {
    "id": "incident_ledger:x",
    "name": "Hacking Incidents",
    "rank": 55.0,
    "topics": ["ai-security"],
    "handle": "https://hackingincidents.ai/incidents.json",
}
NOW = FIXED_NOW  # the suite freezes common.utcnow to this
CUTOFF = NOW - dt.timedelta(days=7)
TODAY = NOW.date().isoformat()
THIS_MONTH = TODAY[:7]


def incident(slug="a", date=THIS_MONTH, sources=None, **extra):
    base = {
        "id": slug,
        "title": f"Attackers used an AI agent to breach {slug}",
        "date": date,
        "summary": "A ransomware crew used an autonomous AI agent for intrusion.",
        "confidence": "STRONG",
        "sources": (
            sources
            if sources is not None
            else [
                {"url": f"https://example.org/{slug}", "date": TODAY, "primary": False},
                {"url": f"https://vendor.example.com/{slug}", "date": TODAY, "primary": True},
            ]
        ),
    }
    return {**base, **extra}


def stage(*incidents, limit=8):
    return ijf.incident_candidates({"incidents": list(incidents)}, SRC, RULES, CUTOFF, None, limit)


def test_each_incident_stages_its_primary_article_not_the_ledger_page():
    (cand,) = stage(incident("a"))
    assert cand["source_url"] == "https://vendor.example.com/a"  # primary beats first
    assert cand["incident_ledger"] == {"id": "a", "confidence": "STRONG"}
    assert cand["source_id"] == "incident_ledger:x" and cand["guess_topic"] == "ai-security"
    assert cand["published"] == TODAY and cand["date"] == THIS_MONTH


def test_only_http_urls_off_the_ledgers_own_host_count():
    bad = [
        {"url": "javascript:alert(1)"},
        {"url": "file:///etc/passwd"},
        {"url": "https://hackingincidents.ai/incident/a/"},
        {"url": "https://www.hackingincidents.ai/incident/a/"},
        {"url": None},
        "junk",
    ]
    assert stage(incident("a", sources=bad)) == []
    ok = bad + [{"url": "http://news.example.net/story"}]
    assert [x["source_url"] for x in stage(incident("a", sources=ok))] == [
        "http://news.example.net/story"
    ]


def test_the_window_is_judged_by_day_when_the_ledger_gives_one():
    old_day = (NOW - dt.timedelta(days=40)).date().isoformat()
    old = incident("old", date=old_day, sources=[{"url": "https://x.example/o", "date": old_day}])
    assert stage(old) == []
    month_only = incident("m", sources=[{"url": "https://x.example/m", "date": THIS_MONTH}])
    assert [x["incident_ledger"]["id"] for x in stage(month_only)] == ["m"]  # month overlaps
    undated = incident("junk", date="sometime", sources=[{"url": "https://x.example/j"}])
    assert stage(undated) == []  # nothing dates it: refused
    last_year = incident("y", date="2025-01", sources=[{"url": "https://x.example/y"}])
    assert stage(last_year) == []


def test_newest_first_and_capped():
    days = [(NOW - dt.timedelta(days=n)).date().isoformat() for n in (3, 1, 2)]
    rows = [
        incident(f"d{i}", date=d, sources=[{"url": f"https://x.example/{i}", "date": d}])
        for i, d in enumerate(days)
    ]
    month_only = incident("m", sources=[{"url": "https://x.example/m"}])
    got = [x["incident_ledger"]["id"] for x in stage(month_only, *rows, limit=3)]
    assert got == ["d1", "d2", "d0"]  # day-dated ahead of month-only, newest first
    assert len(stage(*[incident(f"n{i}") for i in range(20)])) == ijf.MAX_LEDGER_PER_RUN


def test_hostile_json_never_raises():
    for data in (
        None,
        [],
        {"incidents": "x"},
        {"incidents": [None, 3, {"sources": 5}, {"title": 1}]},
    ):
        assert ijf.incident_candidates(data, SRC, RULES, CUTOFF) == []
    assert (
        ijf.incident_candidates(
            {"incidents": [incident("a")]}, {**SRC, "handle": ""}, RULES, CUTOFF
        )
        == []
    )


def test_the_type_is_registered_allowlisted_and_its_own_batch_class():
    import select_batch

    assert "incident_ledger" in sr.SOURCE_TYPES and "incident_ledger" in select_batch.OWN_CLASS
    host = allowlist.source_hosts([{"type": "incident_ledger", "handle": SRC["handle"]}])
    assert host == {"hackingincidents.ai"}

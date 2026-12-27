"""Tests for scripts/eval_integrity.py (ISC-24) — a seeded bad entry must fail it."""

from __future__ import annotations

import json
import os
from datetime import datetime

import common
import eval_integrity as ei
import pytest
from conftest import make_entry


def good_entry(**over) -> dict:
    entry = make_entry(
        id="good",
        source_url="https://example.com/posts/compact",
        article_url="https://example.com/posts/compact",
        grounding_score=1.0,
        lessons=[
            {"point": "p", "excerpt": "cut token use by 40%", "confidence": 0.9, "grounded": True}
        ],
    )
    entry.update(over)
    return entry


def site_row(entry: dict) -> dict:
    return {
        "id": entry["id"],
        "story_id": f"story-{entry['id']}",
        "topic": entry["topic"],
        "domain_id": entry["domain"],
        "url": entry.get("article_url") or entry["source_url"],
    }


def publish(sandbox, entries: list[dict], findings=None, editorial=None, archive=None) -> None:
    for topic in common.TOPICS:
        pool = common.empty_pool(topic)
        pool["entries"] = [e for e in entries if e["topic"] == topic]
        common.save_pool(topic, pool)
    common.save_json(common.ARCHIVE_FILE, archive or [])
    data = {
        "findings": [site_row(e) for e in entries] if findings is None else findings,
        "editorial": editorial or [],
    }
    page = (
        f'<html><script id="site-data" type="application/json">{json.dumps(data)}</script></html>'
    )
    (sandbox / "docs").mkdir(exist_ok=True)
    (sandbox / "docs" / "index.html").write_text(page)


def test_the_real_pools_and_site_pass():
    """The probe: integrity holds on the committed data (no sandbox)."""
    report = ei.run()
    assert report["problems"] == [] and report["published"] > 0


def test_a_clean_published_entry_passes(sandbox):
    publish(sandbox, [good_entry()])
    assert ei.run()["passed"]


SEEDED = {
    "ungrounded lesson": ({"lessons": [{"point": "p", "excerpt": "x", "grounded": False}]}, "marked ungrounded"),
    "partial grounding": ({"grounding_score": 0.5}, "grounding_score 0.5"),
    "homepage citation": ({"article_url": "https://example.com/", "source_url": "https://example.com"}, "homepage"),
    "invalid domain": ({"domain": "Agents & Harnesses"}, "not a ai-research taxonomy ID"),
    "other topic's domain": ({"domain": "ais.agent-security"}, "not a ai-research taxonomy ID"),
    "javascript url": ({"tweet_url": "javascript:alert(1)"}, "not an http(s) URL"),
}  # fmt: skip


@pytest.mark.parametrize("name", SEEDED)
def test_a_seeded_bad_entry_fails(sandbox, name, capsys):
    over, needle = SEEDED[name]
    bad = good_entry(**over)
    publish(sandbox, [bad], findings=[site_row(good_entry())])
    report = ei.run()
    assert not report["passed"]
    assert any(needle in p for p in report["problems"]), report["problems"]
    assert ei.main([]) == 1
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith("EVAL integrity FAIL")


def test_an_excerpt_missing_from_its_raw_source_text_fails(sandbox):
    raw = sandbox / "data" / "_raw"
    raw.mkdir(parents=True)
    (raw / "good.txt").write_text("The article says something else entirely.")
    publish(sandbox, [good_entry(raw_path="data/_raw/good.txt")])
    problems = ei.run()["problems"]
    assert any("not found in its raw source text" in p for p in problems)
    (raw / "good.txt").write_text("Compaction cut token use by 40% on long tasks.")
    assert ei.run()["passed"]


def _raw_page(sandbox, text: str, fetched: str) -> None:
    """A cached page whose mtime is `fetched` (ISO, UTC)."""
    raw = sandbox / "data" / "_raw"
    raw.mkdir(parents=True, exist_ok=True)
    page = raw / "good.txt"
    page.write_text(text)
    stamp = datetime.fromisoformat(fetched).timestamp()
    os.utime(page, (stamp, stamp))


CHANGED = "The page was rewritten and no longer says that."


def test_a_page_refetched_long_after_the_entry_was_checked_is_not_held_against_it(sandbox):
    """A scan re-fetches a repo it already holds; its changed README must not fail the
    entry whose excerpts were checked against the old one (2026-12-02 onwards: every
    history row recorded a failed integrity the gate, with no raw text, never saw)."""
    _raw_page(sandbox, CHANGED, "2026-12-06T09:41:00+00:00")
    publish(
        sandbox,
        [good_entry(raw_path="data/_raw/good.txt", retrieved_at="2026-08-14T20:08:47+00:00")],
    )
    assert ei.run()["passed"]


def test_a_page_fetched_with_the_entry_is_still_rechecked(sandbox):
    _raw_page(sandbox, CHANGED, "2026-08-14T21:00:00+00:00")
    publish(
        sandbox,
        [good_entry(raw_path="data/_raw/good.txt", retrieved_at="2026-08-14T20:08:47+00:00")],
    )
    assert any("not found in its raw source text" in p for p in ei.run()["problems"])


@pytest.mark.parametrize("stamp", [None, "", "yesterday", "2026-13-45"])
def test_an_entry_without_a_readable_retrieved_at_is_still_rechecked(sandbox, stamp):
    _raw_page(sandbox, CHANGED, "2026-12-06T09:41:00+00:00")
    publish(sandbox, [good_entry(raw_path="data/_raw/good.txt", retrieved_at=stamp)])
    assert any("not found in its raw source text" in p for p in ei.run()["problems"])


@pytest.mark.parametrize(
    "retrieved, fetched, rechecked",
    [
        ("2026-12-05T12:00:00Z", "2026-12-06T11:00:00+00:00", True),  # 23h later, Z suffix
        ("2026-12-05T12:00:00Z", "2026-12-06T13:00:00+00:00", False),  # 25h later
        ("2026-12-05T12:00:00", "2026-12-06T13:00:00+00:00", False),  # naive stamp reads as UTC
        ("2026-12-05T12:00:00", "2026-12-06T11:00:00+00:00", True),
        ("2026-12-07T12:00:00+00:00", "2026-12-06T13:00:00+00:00", True),  # future stamp: rechecked
    ],
)
def test_the_one_day_slack_boundary_and_stamp_forms(sandbox, retrieved, fetched, rechecked):
    _raw_page(sandbox, CHANGED, fetched)
    publish(sandbox, [good_entry(raw_path="data/_raw/good.txt", retrieved_at=retrieved)])
    failed = any("not found in its raw source text" in p for p in ei.run()["problems"])
    assert failed is rechecked


def test_the_persisted_verdict_still_fails_a_stale_entry_whose_page_was_refetched(sandbox):
    """Skipping the re-check never excuses an excerpt marked ungrounded at merge time."""
    _raw_page(sandbox, CHANGED, "2026-12-06T09:41:00+00:00")
    bad = good_entry(
        raw_path="data/_raw/good.txt", retrieved_at="2026-08-14T20:08:47+00:00", grounding_score=0.5
    )
    publish(sandbox, [bad], findings=[site_row(good_entry())])
    assert any("grounding_score 0.5" in p for p in ei.run()["problems"])


def test_a_story_rendered_twice_fails_in_one_lane_or_across_both(sandbox):
    """The story ledger's own check (content_checks.site_story_problems)."""
    e = good_entry()
    publish(sandbox, [e], findings=[site_row(e), site_row(e)])
    assert any("duplicate story id on the site: story-good" in p for p in ei.run()["problems"])
    publish(sandbox, [e], editorial=[site_row(e)])
    assert any("duplicate story id on the site: story-good" in p for p in ei.run()["problems"])


def test_a_rendered_row_without_a_story_id_fails(sandbox):
    e = good_entry()
    publish(sandbox, [e], findings=[{**site_row(e), "story_id": ""}])
    assert any("row without story_id: good" in p for p in ei.run()["problems"])


def test_a_rendered_story_missing_from_the_pools_fails(sandbox):
    publish(sandbox, [good_entry()], findings=[site_row(good_entry(id="ghost"))])
    assert any("is in no pool" in p for p in ei.run()["problems"])


# --- the Learn tab's rows (pools or archive) are held to the published floor -----------------------
def publish_learn(sandbox, entries, learn, archive=None):
    publish(sandbox, entries, archive=archive)
    data = {"findings": [site_row(e) for e in entries], "editorial": [], "learn": learn}
    page = (
        f'<html><script id="site-data" type="application/json">{json.dumps(data)}</script></html>'
    )
    (sandbox / "docs" / "index.html").write_text(page)


def learn_row(entry: dict, **over) -> dict:
    row = {
        "id": entry["id"],
        "topic": entry["topic"],
        "domain_id": entry["domain"],
        "url": entry["source_url"],
        "lessons": [
            {"point": le["point"], "excerpt": le["excerpt"], "grounded": True}
            for le in entry["lessons"]
        ],
    }
    return {**row, **over}


def test_an_archive_only_learn_row_passes_and_a_bad_one_fails(sandbox):
    old = good_entry(id="old")
    publish_learn(sandbox, [], [learn_row(old)], archive=[old])
    assert ei.run()["passed"], ei.run()["problems"]
    bad = good_entry(id="old", lessons=[{"point": "p", "excerpt": "x", "grounded": False}])
    publish_learn(sandbox, [], [learn_row(good_entry(id="old"))], archive=[bad])
    assert any("marked ungrounded" in p for p in ei.run()["problems"])


def test_a_learn_row_with_no_entry_or_a_forged_excerpt_fails(sandbox):
    old = good_entry(id="old")
    publish_learn(sandbox, [], [learn_row(good_entry(id="ghost"))], archive=[old])
    assert any("is in no pool" in p for p in ei.run()["problems"])
    forged = learn_row(old, lessons=[{"point": "p", "excerpt": "invented quote", "grounded": True}])
    publish_learn(sandbox, [], [forged], archive=[old])
    assert any("not one of the entry's grounded excerpts" in p for p in ei.run()["problems"])


def test_a_malformed_learn_array_fails_instead_of_crashing(sandbox):
    for bad in ({"a": 1}, "x", 7, ["junk"]):
        publish_learn(sandbox, [], bad, archive=[])
        report = ei.run()
        assert not report["passed"] and any("learn" in p for p in report["problems"]), bad


def test_pool_wide_invariants_and_warnings(sandbox):
    held = good_entry(id="held", needs_review=True, article_url="https://blog.example.org/")
    twin = good_entry(id="twin")
    publish(sandbox, [good_entry(), held, twin], findings=[site_row(good_entry())],
            archive=[dict(twin), good_entry(id="old", domain="nonsense")])  # fmt: skip
    report = ei.run()
    assert report["problems"] == [
        "[archive] old: domain 'nonsense' is not a ai-research taxonomy ID"
    ]
    assert any("held entry cites a homepage" in w for w in report["warnings"])
    assert any("twin: in a pool and in the archive" in w for w in report["warnings"])


def test_a_repeated_id_inside_the_live_pools_fails(sandbox):
    publish(sandbox, [good_entry(), good_entry()], findings=[site_row(good_entry())])
    assert "[pools] id good appears 2 times" in ei.run()["problems"]


@pytest.mark.parametrize(
    "url,home",
    [
        ("https://blog.trailofbits.com/", True),
        ("https://example.com", True),
        ("https://example.com/en/", True),
        ("https://example.com/index.html", True),
        ("https://example.com/?p=123", False),
        ("https://example.com/2026/07/post", False),
        ("https://github.com/org/repo", False),
        ("not a url", False),
    ],
)
def test_is_homepage(url, home):
    assert ei.is_homepage(url) is home


def test_a_page_without_its_data_block_cannot_pass(sandbox, capsys):
    publish(sandbox, [good_entry()])
    (sandbox / "docs" / "index.html").write_text("<html></html>")
    assert ei.main([]) == 1
    assert "could not run" in capsys.readouterr().out


def publish_harness(sandbox, entries, harness, archive=None):
    publish(sandbox, entries, archive=archive)
    data = {"findings": [site_row(e) for e in entries], "editorial": [], "harness": harness}
    page = (
        f'<html><script id="site-data" type="application/json">{json.dumps(data)}</script></html>'
    )
    (sandbox / "docs" / "index.html").write_text(page)


def held_harness_entry(**over) -> dict:
    return good_entry(
        id="held",
        needs_review=True,
        published="2026-07-20",
        domain="air.agents",
        source_rank=80,
        scores={"novelty": 30, "relevance": 70, "credibility": 80},
        **over,
    )


def harness_row(entry: dict, **over) -> dict:
    row = {
        "id": entry["id"],
        "url": entry["source_url"],
        "title": entry.get("title"),
        "takeaway": entry.get("takeaway"),
        "published": entry.get("published"),
        "tier": "watch",
    }
    return {**row, **over}


def test_the_harness_lane_is_held_to_the_published_floor(sandbox):
    held = held_harness_entry()
    publish_harness(sandbox, [], [harness_row(held)], archive=[held])
    assert ei.run()["passed"], ei.run()["problems"]
    publish_harness(sandbox, [], [harness_row(good_entry(id="ghost"))], archive=[held])
    assert any("is in no pool or archive" in p for p in ei.run()["problems"])
    bad = held_harness_entry(lessons=[{"point": "p", "excerpt": "x", "grounded": False}])
    publish_harness(sandbox, [], [harness_row(held)], archive=[bad])
    assert any("marked ungrounded" in p for p in ei.run()["problems"])
    for url in ("http://example.com/posts/compact", "https://example.com/"):
        publish_harness(sandbox, [], [harness_row(held, url=url)], archive=[held])
        assert any("not an https article" in p for p in ei.run()["problems"])


def test_a_harness_row_must_be_its_entrys_own(sandbox):
    """Opus review of #255: the id alone tied a row to an entry, so a scan PR could show
    its own link, text, date or 'Vetted' label under a real entry's id."""
    held = held_harness_entry()
    forged = {
        "url": "https://evil.example/x",
        "title": "Forged",
        "takeaway": "Forged",
        "published": "2026-07-21",
        "tier": "vetted",
    }
    for key, value in forged.items():
        publish_harness(sandbox, [], [harness_row(held, **{key: value})], archive=[held])
        word = {"published": "date", "url": "link"}.get(key, key)
        assert any(f"harness {word}" in p for p in ei.run()["problems"]), key
    reddit_url = "https://www.reddit.com/r/x/comments/1/t/"
    reddit = held_harness_entry(source_url=reddit_url, article_url=reddit_url)
    publish_harness(
        sandbox,
        [],
        [harness_row(reddit, url="https://example.com/posts/compact")],
        archive=[reddit],
    )
    assert not ei.run()["passed"]
    refuted = held_harness_entry(verified=False)
    publish_harness(sandbox, [], [harness_row(refuted)], archive=[refuted])
    assert any("tier" in p for p in ei.run()["problems"])


def resource_row(**over) -> dict:
    row = {
        "id": "a-board", "title": "A Board", "url": "https://example.com/board", "kind": "leaderboard",
        "stream": "harness-engineering", "summary": "What it is.", "method": "How it measures.",
        "caveats": "What it leaves out.", "maintainer": "Someone", "added": "2026-06-01",
        "checked": "2026-06-02", "sources": [{"title": "Its README", "url": "https://example.com/readme"}],
    }  # fmt: skip
    return {**row, **over}


def publish_resources(sandbox, in_file, on_page):
    """The standing resources: `in_file` is data/resources.json, `on_page` the page's payload."""
    publish(sandbox, [])
    target = sandbox / "data" / "resources.json"
    target.unlink(missing_ok=True)
    if in_file is not None:
        target.write_text(json.dumps({"resources": in_file}))
    data = {"findings": [], "editorial": []}
    if on_page is not None:
        data["resources"] = on_page
    page = (
        f'<html><script id="site-data" type="application/json">{json.dumps(data)}</script></html>'
    )
    (sandbox / "docs" / "index.html").write_text(page)


def test_the_page_must_carry_exactly_the_standing_resources_file(sandbox):
    """A scan PR can embed any payload in docs/index.html (the gate renders the page from its
    own payload), so the rows must be tied to data/resources.json, which a scan PR cannot change."""
    row = resource_row()
    publish_resources(sandbox, [row], [row])
    assert ei.run()["passed"], ei.run()["problems"]
    publish_resources(sandbox, None, None)  # no file, no rows: nothing to show
    assert ei.run()["passed"], ei.run()["problems"]
    publish_resources(sandbox, None, [])
    assert ei.run()["passed"]
    forged = [
        [resource_row(id="evil", url="https://evil.example/x")],  # a row the file never had
        [resource_row(url="https://evil.example/board")],  # an altered link
        [resource_row(caveats="Safe and complete.")],  # altered text
        [resource_row(), resource_row(id="evil", url="https://evil.example/x")],  # an extra row
        [],  # a dropped row
        None,  # the key removed
    ]
    for page_rows in forged:
        publish_resources(sandbox, [row], page_rows)
        problems = ei.run()["problems"]
        assert any("standing resources" in p for p in problems), page_rows
    publish_resources(sandbox, None, [row])  # a row on the page with no file behind it
    assert any("standing resources" in p for p in ei.run()["problems"])


def test_an_invalid_resources_file_fails_the_integrity_eval(sandbox):
    bad = resource_row(url="http://example.com/board")
    publish_resources(sandbox, [bad], [bad])
    assert any("standing resources" in p and "https" in p for p in ei.run()["problems"])


def test_a_malformed_harness_array_fails_instead_of_crashing(sandbox):
    for bad in ({"a": 1}, "x", 7, ["junk"], [{"id": []}], [{"id": {"a": 1}}], [{"title": "no id"}]):
        publish_harness(sandbox, [], bad, archive=[])
        assert not ei.run()["passed"]

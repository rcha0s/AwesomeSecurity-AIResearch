"""Research streams: data/streams.yaml rules (scripts/streams.py) and the renderer
(scripts/generate_stream.py)."""

from __future__ import annotations

import json
from datetime import date, datetime

import pytest

import common as c
import generate_stream as gs
import streams as st
import taxonomy as tx

RULES = {
    "streams": {
        "harness": {
            "name": "Harness",
            "blurb": "Build better harnesses.",
            "library_days": 90,
            "feed_max": 5,
            "watch_min_relevance": 60,
            "subcategories": [
                {"id": "cost", "name": "Cost", "domains": ["air.cost-efficiency"],
                 "from": ["air.agents"], "keywords": ["prompt caching"]},
                {"id": "speed", "name": "Speed", "domains": ["air.tooling"],
                 "from": ["air.agents"], "keywords": ["latency"]},
                {"id": "design", "name": "Design", "domains": ["air.agents"]},
            ],
        }
    }
}  # fmt: skip


def stream() -> st.Stream:
    return st.parse(RULES)["harness"]


def test_the_shipped_streams_file_names_only_taxonomy_domains():
    streams = st.load(known_domains=set(tx.get().domains))
    harness = streams["harness-engineering"]
    ids = [s.id for s in harness.subcategories]
    assert ids[0] == "cost-efficiency"  # cost efficiency is one sub-category, listed first
    assert {"air.cost-efficiency", "air.work-efficiency", "air.agents", "air.context"} <= harness.domains()
    # every domain a stream draws on is an ai-research domain
    assert {tx.get().domains[d].topic for d in harness.domains()} == {"ai-research"}


def test_an_unknown_domain_in_a_rule_is_an_error():
    bad = {"streams": {"s": {"subcategories": [{"id": "x", "domains": ["air.nope"]}]}}}
    with pytest.raises(ValueError, match="unknown domains"):
        st.parse(bad, known_domains={"air.agents"})


def test_from_without_keywords_is_an_error():
    bad = {"streams": {"s": {"subcategories": [{"id": "x", "from": ["air.agents"]}]}}}
    with pytest.raises(ValueError, match="no keywords"):
        st.parse(bad)


def test_domain_rule_wins_and_first_match_wins():
    s = stream()
    assert st.classify({"domain": "air.cost-efficiency", "title": "latency"}, s) == "cost"
    assert st.classify({"domain": "air.tooling"}, s) == "speed"
    # air.agents: a keyword moves it into an earlier sub-category, else the catch-all
    assert st.classify({"domain": "air.agents", "title": "Cutting tool latency in half"}, s) == "speed"
    assert st.classify({"domain": "air.agents", "takeaway": "Use prompt caching."}, s) == "cost"
    assert st.classify({"domain": "air.agents", "title": "A new agent loop"}, s) == "design"


def test_keywords_match_whole_words_and_tags():
    s = stream()
    assert st.classify({"domain": "air.agents", "title": "latencyfree"}, s) == "design"
    assert st.classify({"domain": "air.agents", "tags": ["prompt-caching"]}, s) == "cost"


def test_a_domain_outside_the_stream_is_not_in_it():
    assert st.classify({"domain": "ais.prompt-injection", "title": "latency"}, stream()) is None
    assert st.classify({"title": "latency"}, stream()) is None


def test_claims_classify_on_domain_and_statement():
    s = stream()
    claim = {"domain": "air.agents", "statement": "Parallel tool calls cut latency."}
    assert st.classify(claim, s) == "speed"


def test_library_window_counts_from_the_finding_date():
    now = datetime(2026, 11, 18)
    assert st.in_library({"published": "2026-09-01"}, now, 90)
    assert not st.in_library({"published": "2026-08-01"}, now, 90)
    assert st.in_library({"date": "2026-08"}, now, 90)  # a month counts from its last day
    assert not st.in_library({}, now, 90)  # undated findings stay out


def test_a_keyword_rule_may_not_take_a_later_subcategorys_own_domain():
    bad = {"streams": {"s": {"subcategories": [
        {"id": "a", "from": ["air.context"], "keywords": ["x"]},
        {"id": "b", "domains": ["air.context"]},
        {"id": "z", "domains": ["air.agents"]},
    ]}}}  # fmt: skip
    with pytest.raises(ValueError, match="owns them"):
        st.parse(bad)
    # the last sub-category is the catch-all: keywords may draw on its domains
    st.parse({"streams": {"s": {"subcategories": [
        {"id": "a", "from": ["air.agents"], "keywords": ["x"]},
        {"id": "z", "domains": ["air.agents"]},
    ]}}})  # fmt: skip


def entry(eid: str, domain: str, published: str, **extra) -> dict:
    base = {
        "id": eid, "topic": "ai-research", "domain": domain, "title": f"Finding {eid}",
        "takeaway": f"Takeaway {eid}.", "summary": "Summary.", "published": published,
        "date": published[:7], "article_url": f"https://example.com/{eid}",
        "source_name": "Example", "scores": {"novelty": 80, "relevance": 80},
        "needs_review": False, "verified": True, "grounding_score": 1.0,
    }  # fmt: skip
    base.update(extra)
    return base


def test_collect_keeps_vetted_and_watch_tiers_and_drops_refuted():
    conf = c.load_config()
    now = datetime(2026, 11, 18)
    pool = [
        entry("v", "air.agents", "2026-11-10"),
        entry("w", "air.agents", "2026-11-09", needs_review=True, scores={"novelty": 20, "relevance": 75}),
        entry("unchecked", "air.agents", "2026-11-09", needs_review=True, grounding_score=None,
              scores={"novelty": 20, "relevance": 75}),
        entry("low", "air.agents", "2026-11-08", needs_review=True, scores={"novelty": 20, "relevance": 30}),
        entry("refuted", "air.agents", "2026-11-07", needs_review=True, verified=False),
        entry("old", "air.agents", "2026-05-01"),
        entry("off", "ais.prompt-injection", "2026-11-10", topic="ai-security"),
    ]
    archive = [entry("arch", "air.tooling", "2026-10-01")]
    rows = gs.collect(stream(), conf, now, {"ai-research": pool}, archive, {})
    tiers = {r["id"]: r["_tier"] for r in rows}
    assert tiers == {"v": "vetted", "w": "watch", "arch": "vetted"}
    assert [r["id"] for r in rows] == ["v", "w", "arch"]  # newest first


def test_collect_lists_one_entry_per_story():
    conf = c.load_config()
    now = datetime(2026, 11, 18)
    a = entry("a", "air.agents", "2026-11-10")
    b = entry("b", "air.agents", "2026-11-10", scores={"novelty": 90, "relevance": 90})
    rows = gs.collect(stream(), conf, now, {"ai-research": [a, b]}, [], {"a": "s1", "b": "s1"})
    assert [r["id"] for r in rows] == ["b"]


def test_feed_is_json_feed_1_1_with_stream_extension():
    conf = c.load_config()
    now = datetime(2026, 11, 18)
    rows = gs.collect(stream(), conf, now, {"ai-research": [entry("v", "air.agents", "2026-11-10")]}, [], {})
    claims = gs.stream_claims(stream(), {"claims": [
        {"id": "k", "title": "Cache prompts", "statement": "Prompt caching cuts cost.",
         "domain": "air.agents", "status": "current"},
        {"id": "gone", "title": "Old", "statement": "x", "domain": "air.agents", "status": "superseded"},
    ]})  # fmt: skip
    feed = json.loads(gs.render_feed(stream(), rows, claims, {"v"}, "2026-11-18"))
    assert feed["version"] == "https://jsonfeed.org/version/1.1"
    assert feed["feed_url"].endswith("/streams/harness.json")
    item = feed["items"][0]
    assert item["url"] == "https://example.com/v" and item["date_published"] == "2026-11-10T00:00:00Z"
    assert item["_stream"]["subcategory"] == "design" and item["_stream"]["tier"] == "vetted"
    assert [x["id"] for x in feed["_stream"]["claims"]] == ["k"]
    assert feed["_stream"]["claims"][0]["subcategory"] == "cost"


def test_an_old_finding_is_vetted_as_if_fresh():
    conf = c.load_config()
    now = datetime(2026, 11, 18)
    old = entry("old", "air.agents", "2026-09-01")  # past the site window, inside the stream's
    rows = gs.collect(stream(), conf, now, {}, [old], {})
    assert [(r["id"], r["_tier"]) for r in rows] == [("old", "vetted")]


def test_feed_leaves_out_an_empty_url_and_pads_a_month_date():
    row = {**entry("m", "air.agents", "2026-10", article_url=""), "date": "2026-10",
           "_sub": "design", "_tier": "vetted", "_in_pool": False}  # fmt: skip
    item = gs.feed_item(row, stream(), set())
    assert "url" not in item and item["date_published"] == "2026-10-01T00:00:00Z"


def test_markdown_lists_every_subcategory():
    rows = [{**entry("v", "air.agents", "2026-11-10"), "_sub": "design", "_tier": "vetted", "_in_pool": True}]
    md = gs.render_md(stream(), rows, [], set(), "2026-11-18")
    for name in ("## Cost", "## Speed", "## Design", "Finding v"):
        assert name in md


# --- Standing resources (data/resources.json) ------------------------------------
STREAM_IDS = {"harness-engineering"}
TODAY = date(2026, 12, 23)


def resource(**over) -> dict:
    row = {
        "id": "a-board", "title": "A Board", "url": "https://example.com/board", "kind": "leaderboard",
        "stream": "harness-engineering", "summary": "What it is.", "method": "How it measures.",
        "caveats": "What it leaves out.", "maintainer": "Someone", "added": "2026-12-01",
        "checked": "2026-12-02", "sources": [{"title": "Its README", "url": "https://example.com/readme"}],
    }  # fmt: skip
    return {**row, **over}


def problems(*rows, today=TODAY) -> list[str]:
    return st.validate_resources({"resources": list(rows)}, STREAM_IDS, today)


def test_a_sound_resource_has_no_problems():
    assert problems(resource()) == []
    assert problems() == []  # no resource yet is fine


def test_the_shipped_resources_file_is_valid_and_has_the_leaderboard():
    """Structure only, so a refresh of a row's wording or facts does not break it."""
    rows = st.load_resources()  # the future-date rule runs in `streams.py check`
    doc = json.loads((c.ROOT / "data" / "resources.json").read_text(encoding="utf-8"))
    assert st.validate_resources(doc, {st.HARNESS_STREAM}) == []
    shown = st.resource_rows(st.HARNESS_STREAM)
    assert {r["id"] for r in shown} == {r["id"] for r in rows}
    by_id = sorted(shown, key=lambda r: r["id"])
    assert shown == sorted(by_id, key=lambda r: r["added"], reverse=True)  # newest first, then id
    url = "https://huggingface.co/spaces/harness-hub/harness-leaderboard"
    board = next(r for r in shown if r["url"] == url)
    assert board["kind"] == "leaderboard" and board["stream"] == st.HARNESS_STREAM
    assert board["caveats"] and board["method"] and board["sources"]


@pytest.mark.parametrize(
    ("over", "word"),
    [
        ({"url": "http://example.com/board"}, "https"),
        ({"url": "https://example.com/a b"}, "https"),
        ({"url": "https://user@example.com/board"}, "https"),
        ({"url": "javascript:alert(1)"}, "https"),
        ({"url": "https://example.com/" + "a" * 400}, "https"),
        ({"id": "Not Kebab"}, "kebab"),
        ({"kind": "blog"}, "kind"),
        ({"stream": "nope"}, "stream"),
        ({"stream": ["harness-engineering"]}, "stream"),
        ({"title": " ".join(["word"] * 13)}, "12 words"),
        ({"title": ""}, "title"),
        ({"summary": "x" * 401}, "over 400"),
        ({"method": "line one\nline two"}, "control"),
        ({"caveats": "a\u202ebidi"}, "control"),
        ({"maintainer": "zero\u200bwidth"}, "control"),
        ({"maintainer": 7}, "maintainer"),
        ({"title": " padded"}, "leading or trailing"),
        ({"summary": "padded "}, "leading or trailing"),
        ({"id": "a" * (st.ID_CAP + 1)}, "kebab"),
        ({"url": "https://example.com/a(b)"}, "https"),
        ({"url": "https://example.com/a\u202eb"}, "https"),
        ({"url": "https://example.com/a\u200bb"}, "https"),
        ({"url": "https://example.com/a\x00b"}, "https"),
        ({"sources": [{"title": "t" * (st.SOURCE_TITLE_CAP + 1), "url": "https://example.com/x"}]}, "over 160"),
        ({"sources": [{"title": "t\u202e", "url": "https://example.com/x"}]}, "control"),
        ({"sources": [{"title": "t", "url": "https://example.com/x(1)"}]}, "https"),
        ({"added": "12/01/2026"}, "added"),
        ({"added": "2026-02-30"}, "real date"),
        ({"checked": "2026-12-24"}, "future"),
        ({"checked": "2026-11-30"}, "before"),
        ({"sources": []}, "sources"),
        ({"sources": [{"title": "t", "url": "http://example.com/x"}]}, "https"),
        ({"sources": [{"title": "t", "url": "https://example.com/x", "extra": 1}]}, "exactly"),
        ({"sources": [{"title": "t", "url": "https://example.com/x"}] * 7}, "sources"),
    ],
)
def test_a_bad_resource_field_is_named(over, word):
    found = problems(resource(**over))
    assert found and any(word in p for p in found), found


def test_a_missing_or_unknown_field_is_a_problem():
    row = resource()
    del row["method"]
    assert any("no method" in p for p in problems(row))
    assert any("unknown field" in p for p in problems(resource(rank=1)))
    assert problems("junk") and problems(None)


def test_ids_and_urls_must_be_unique():
    twin = resource(url="https://example.com/other")
    assert any("id repeats" in p for p in problems(resource(), twin))
    same_url = resource(id="b-board")
    assert any("url repeats" in p for p in problems(resource(), same_url))


@pytest.mark.parametrize(
    "variant",
    [
        "https://example.com/board/",  # trailing slash
        "https://EXAMPLE.com/board",  # host case
        "https://example.com./board",  # trailing-dot host
        "https://example.com/board#top",  # fragment
    ],
)
def test_url_uniqueness_is_judged_on_a_normalized_form(variant):
    assert any("url repeats" in p for p in problems(resource(), resource(id="b-board", url=variant)))


def test_url_uniqueness_still_tells_different_pages_apart():
    other = [
        "https://example.com/Board",  # a path's case can name another page
        "https://example.com/board?tab=2",  # so can a query
        "https://example.com:8443/board",
        "https://example.org/board",
    ]
    for i, url in enumerate(other):
        assert problems(resource(), resource(id=f"b-{i}", url=url)) == [], url
    # a port past 65535 is not an error in the comparison (the URL rule is the regex's)
    assert st.url_key("https://example.com:99999/x") != st.url_key("https://example.com:88888/x")


@pytest.mark.parametrize("doc", [[], {}, {"resources": {}}, {"resources": [], "more": 1}, "x"])
def test_the_file_must_be_an_object_with_one_list(doc):
    assert st.validate_resources(doc, STREAM_IDS, TODAY)


def test_the_future_rule_is_skipped_without_a_date():
    assert st.validate_resources({"resources": [resource(checked="2999-01-01")]}, STREAM_IDS) == []


def test_load_resources_reads_the_data_dir_and_raises_on_a_bad_file(sandbox):
    assert st.load_resources() == [] and st.resource_rows() == []  # no file: nothing, not an error
    path = sandbox / "data" / "resources.json"
    path.write_text(json.dumps({"resources": [resource(url="http://insecure.example/")]}))
    with pytest.raises(ValueError, match="resources.json"):
        st.load_resources()
    path.write_text("{not json")
    with pytest.raises(ValueError, match="unreadable"):
        st.load_resources()


def test_resource_rows_are_newest_first_filtered_and_ordered_by_field(sandbox):
    rows = [
        resource(id="old", url="https://example.com/old", added="2026-10-01", checked="2026-10-01"),
        resource(id="b-new", url="https://example.com/b", added="2026-12-01"),
        resource(id="a-new", url="https://example.com/a", added="2026-12-01"),
    ]
    (sandbox / "data" / "resources.json").write_text(json.dumps({"resources": rows}))
    out = st.resource_rows("harness-engineering")
    assert [r["id"] for r in out] == ["a-new", "b-new", "old"]
    assert list(out[0]) == list(st.RESOURCE_FIELDS)
    assert st.resource_rows("some-other-stream") == []


def test_the_check_command_reports_a_bad_file(sandbox, capsys):
    path = sandbox / "data" / "resources.json"
    path.write_text(json.dumps({"resources": [resource(checked="2999-01-01")]}))
    assert st.main(["check"]) == 1 and "future" in capsys.readouterr().out
    past = resource(added="2026-06-01", checked="2026-06-02")  # the suite's clock is 2026-07-15
    path.write_text(json.dumps({"resources": [past]}))
    assert st.main(["check"]) == 0 and "1 standing resources" in capsys.readouterr().out


def test_the_stream_page_and_feed_carry_the_resources_at_the_top():
    rows = [resource(title="A [Board](https://evil.example)")]
    md = gs.render_md(stream(), [], [], set(), "2026-12-23", rows)
    assert md.index("## Standing resources") < md.index("## Cost")  # above every sub-category
    # the index comes first and lists the resources: its bullets do not sit under the last card
    top = md.index("## Standing resources")
    assert md.index("- [Standing resources](#resources): 1 resource") < md.index("- [Cost](#cost)") < top
    assert md.index("- [Design](#design)") < top
    assert "**How it measures:** How it measures." in md and "**Caveats:** What it leaves out." in md
    assert "[Its README](https://example.com/readme)" in md
    assert "[A \\[Board\\](https://evil.example)](https://example.com/board)" in md  # brackets escaped: no link
    feed = json.loads(gs.render_feed(stream(), [], [], set(), "2026-12-23", rows))
    assert [r["id"] for r in feed["_stream"]["resources"]] == ["a-board"]


def test_a_stream_without_resources_draws_none():
    assert "Standing resources" not in gs.render_md(stream(), [], [], set(), "2026-12-23")
    assert json.loads(gs.render_feed(stream(), [], [], set(), "2026-12-23"))["_stream"]["resources"] == []


def test_a_resource_is_not_aged_out_by_the_library_window(sandbox):
    old = resource(added="2025-01-01", checked="2025-01-02")
    (sandbox / "data" / "resources.json").write_text(json.dumps({"resources": [old]}))
    out = gs.build(c.load_config(), datetime(2026, 12, 23))["docs/streams/harness-engineering.md"]
    assert "## Standing resources" in out and "A Board" in out


def test_no_scan_session_may_edit_the_resources_file():
    """The daily scan (the golden run reuses it) and the weekly research session."""
    text = (c.ROOT / "scripts" / "scan_containment.sh").read_text()
    daily = text[text.index("SETTINGS='") : text.index("RESEARCH_STAGE=")]
    research = text[text.index("RESEARCH_SETTINGS=") :]
    assert '"Edit(data/resources.json)"' in daily
    assert '"Edit(data/resources.json)"' in research

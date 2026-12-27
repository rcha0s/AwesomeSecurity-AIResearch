"""Tests for scripts/merge_analysis.py — validation, routing, dedup, confidence."""

from __future__ import annotations

import common as c
import merge_analysis as m
from conftest import make_entry


def test_entry_confidence_takes_minimum():
    e = make_entry(
        lessons=[
            {"point": "a", "confidence": 0.9},
            {"point": "b", "confidence": 0.3},
        ]
    )
    assert m.entry_confidence(e) == 0.3
    assert m.entry_confidence(make_entry(lessons=[])) == 1.0


def test_match_index_by_url_and_title():
    existing = [make_entry(title="Existing", source_url="https://a/x", article_url="https://a/x")]
    assert (
        m.match_index(existing, make_entry(source_url="https://a/x/", article_url="https://a/x/"))
        == 0
    )
    assert (
        m.match_index(
            existing,
            make_entry(
                title="Existing", source_url="https://other/z", article_url="https://other/z"
            ),
        )
        == 0
    )
    assert (
        m.match_index(
            existing,
            make_entry(
                title="Totally different thing", source_url="https://n/q", article_url="https://n/q"
            ),
        )
        is None
    )


def test_merge_routes_and_flags_low_confidence(sandbox):
    conf = c.load_config()
    analyzed = [
        make_entry(topic="ai-research", domain="air.agents", source_url="https://a/ai"),
        make_entry(
            topic="ai-security",
            domain="ais.prompt-injection",
            subtype="Prompt Injection",
            title="Calendar prompt injection",
            source_url="https://a/sec",
            lessons=[{"point": "risky", "confidence": 0.2}],
        ),
        make_entry(topic="nope", domain="x", source_url="https://a/bad"),  # invalid domain/track
    ]
    merged, errors, _, _ = m.merge(analyzed, conf)
    assert len(merged) == 2 and len(errors) == 1
    assert len(c.load_pool("ai-research")["entries"]) == 1
    sec = c.load_pool("ai-security")["entries"]
    assert sec[0]["needs_review"] is True  # low confidence flagged


def test_low_credibility_unverified_flagged(sandbox):
    conf = c.load_config()
    # low-authority source (rank 20) whose excerpt can't be confirmed -> review
    low = make_entry(
        topic="ai-security",
        domain="ais.mcp-tools",
        source_url="https://a/low",
        source_rank=20,
        scores={"novelty": 90, "relevance": 90},
    )
    merged, _, _, _ = m.merge([low], conf)  # sandbox stubs grounding -> unverifiable
    assert merged[0]["needs_review"] is True


def test_high_credibility_not_flagged(sandbox):
    conf = c.load_config()
    high = make_entry(
        topic="ai-security",
        domain="ais.mcp-tools",
        source_url="https://a/high",
        source_rank=90,
        scores={"novelty": 90, "relevance": 90},
    )
    merged, _, _, _ = m.merge([high], conf)
    assert merged[0]["needs_review"] is False


def test_curation_gate_flags_low_novelty(sandbox):
    conf = c.load_config()
    # high confidence but derivative (low novelty) → held as needs_review
    derivative = make_entry(
        track="ai",
        domain="air.agents",
        source_url="https://a/deriv",
        scores={"novelty": 20, "relevance": 90},
        lessons=[{"point": "known", "confidence": 0.95}],
    )
    novel = make_entry(
        track="ai",
        domain="air.agents",
        source_url="https://a/novel",
        scores={"novelty": 85, "relevance": 90},
        lessons=[{"point": "fresh", "confidence": 0.95}],
    )
    merged, _, _, _ = m.merge([derivative, novel], conf)
    by_url = {e["source_url"]: e for e in merged}
    assert by_url["https://a/deriv"]["needs_review"] is True
    assert by_url["https://a/novel"]["needs_review"] is False


def test_corroboration_from_second_source(sandbox):
    conf = c.load_config()
    a = make_entry(
        topic="ai-security",
        domain="ais.mcp-tools",
        title="MCP tool poisoning wave",
        source_url="https://siteA.com/mcp",
        source_name="Site A",
    )
    # same story (same title), DIFFERENT source -> corroboration, not a 2nd entry
    b = make_entry(
        topic="ai-security",
        domain="ais.mcp-tools",
        title="MCP tool poisoning wave",
        source_url="https://siteB.com/mcp",
        source_name="Site B",
    )
    m.merge([a], conf)
    m.merge([b], conf)
    entries = c.load_pool("ai-security")["entries"]
    assert len(entries) == 1  # one canonical entry
    corr = entries[0]["corroborating_sources"]
    assert len(corr) == 1 and corr[0]["name"] == "Site B"
    assert c.credibility_of(entries[0]) == 55  # 50 base + 1 corroborating source * 5


def test_reconcile_same_source_updates(sandbox):
    existing = make_entry(source_url="https://a/x", source_name="A", summary="old")
    updated = make_entry(source_url="https://a/x", source_name="A", summary="new")
    out = m.reconcile(existing, updated)
    assert out["summary"] == "new" and out["corroborating_sources"] == []


def test_merge_is_idempotent(sandbox):
    conf = c.load_config()
    analyzed = [
        make_entry(topic="ai-security", domain="ais.prompt-injection", source_url="https://a/dup")
    ]
    m.merge(analyzed, conf)
    m.merge(analyzed, conf)
    assert len(c.load_pool("ai-security")["entries"]) == 1


def test_main_merges_and_reranks(sandbox):
    c.save_json(
        c.ANALYSIS_OUT,
        [make_entry(topic="ai-research", domain="air.agents", source_url="https://a/main")],
    )
    assert m.main() == 0
    entries = c.load_pool("ai-research")["entries"]
    assert len(entries) == 1 and "composite" in entries[0]["scores"]


def test_main_takes_the_feed_category_from_the_candidate_only(sandbox):
    """`common.lab_research` trusts `feed_sections`, so the analyzer must not set it."""
    urls = ["https://openai.com/index/a", "https://a/forged"]
    rows = [
        make_entry(topic="ai-research", domain="air.agents", title=t, source_url=u, article_url=u)
        for t, u in zip(["Animating worlds", "Another vendor's launch"], urls, strict=True)
    ]
    rows[1]["feed_sections"] = ["Research"]
    c.save_json(c.ANALYSIS_OUT, rows)
    staged = {"id": "x1", "source_url": urls[0], "article_url": urls[0]}
    c.save_json(c.CANDIDATES_FILE, [{**staged, "feed_sections": ["Publication"]}])
    assert m.main() == 0
    got = {e["source_url"]: e.get("feed_sections") for e in c.load_pool("ai-research")["entries"]}
    assert got == {urls[0]: ["Publication"], urls[1]: None}


def test_main_keeps_a_code_owned_merge_record(sandbox):
    good = make_entry(topic="ai-research", domain="air.agents", source_url="https://a/rec")
    c.save_json(c.ANALYSIS_OUT, [good, {"title": "invalid"}])
    m.main()
    assert c.merge_record() == {"merged": 1, "new": 1, "updated": 0, "skipped_invalid": 1}
    c.save_json(c.ANALYSIS_OUT, [good])
    m.main()  # a second merge in the same run adds to the record
    assert c.merge_record() == {"merged": 2, "new": 1, "updated": 1, "skipped_invalid": 1}


def test_merge_returns_only_new_on_remerge(sandbox):
    conf = c.load_config()
    analyzed = [make_entry(topic="ai-security", domain="ais.mcp-tools", source_url="https://a/x")]
    _, _, _, new1 = m.merge(analyzed, conf)
    _, _, _, new2 = m.merge(analyzed, conf)  # same input again (idempotent)
    assert len(new1) == 1  # first merge: appended
    assert new2 == []  # re-merge: in-place update, NOT re-counted


def test_hit_rate_credited_once(sandbox):
    import sources_registry as sr

    src = sr.new_source("rss", "https://feed", tier="medium")
    sr.add_source(src)
    entry = make_entry(
        topic="ai-security", domain="ais.mcp-tools", source_url="https://a/hit", source_id=src["id"]
    )
    c.save_json(c.ANALYSIS_OUT, [entry])
    m.main()
    m.main()  # second run must NOT double-count
    stats = sr.get_by_id(src["id"])["stats"]
    assert stats["ingested"] == 1 and stats["curated"] == 1


def test_clear_candidates_removes_merged(sandbox):
    c.add_candidates([{"id": "keep", "title": "Keep me", "source_url": "https://a/keep"}])
    c.add_candidates([{"id": "gone", "title": "Merge me", "source_url": "https://a/gone"}])
    removed = m.clear_candidates([{"id": "gone"}], {c.normalize_url("https://a/gone")})
    assert removed == 1
    assert [x["id"] for x in c.load_candidates()] == ["keep"]


# --- domain gate (ISC-15) ----------------------------------------------------
def _merged(entry: dict) -> dict:
    m.merge([entry], c.load_config())
    return c.load_pool(entry["topic"])["entries"][0]


def test_unknown_domain_is_held_not_published(sandbox):
    """An analyzer domain that is not a taxonomy ID is held for review (kept in
    the pool, never curated), filed under the nearest ID, label kept as a tag."""
    got = _merged(make_entry(topic="ai-security", domain="MCP Protocol Drift"))
    assert got["needs_review"] is True and got["domain_hold"]
    assert got["domain"] == "ais.mcp-tools"
    assert "mcp-protocol-drift" in got["tags"]
    assert not c.is_curated(got, c.load_config())


def test_valid_domain_id_is_not_held(sandbox):
    got = _merged(make_entry(topic="ai-security", domain="ais.mcp-tools"))
    assert "domain_hold" not in got and got["needs_review"] is False


def test_another_topics_id_is_held(sandbox):
    got = _merged(make_entry(topic="ai-research", domain="ais.prompt-injection"))
    assert got["domain_hold"] and got["domain"].startswith("air.")


def test_reanalysis_with_a_valid_id_clears_the_hold(sandbox):
    url = "https://a/held"
    _merged(make_entry(topic="ai-security", domain="Free Text", source_url=url))
    got = _merged(make_entry(topic="ai-security", domain="ais.guardrails", source_url=url))
    assert "domain_hold" not in got and got["domain"] == "ais.guardrails"
    assert got["needs_review"] is False


def test_main_records_a_verified_domain_proposal(sandbox):
    import taxonomy_proposals as tp

    proposal = {
        "name": "Agent Payments",
        "scope": "Agents that hold and spend money",
        "verifier": {"verdict": "pass", "nearest": "ais.agent-security", "reason": "money"},
    }
    entry = make_entry(topic="ai-security", domain="ais.agent-security", proposed_domain=proposal)
    c.save_json(c.ANALYSIS_OUT, [entry])
    m.main()
    rows = c.load_json(tp.proposals_file())
    assert [r["key"] for r in rows] == ["ai-security/agent-payments"]


def test_a_list_of_mitigations_is_merged_as_one_string(sandbox):
    e = make_entry(mitigations=["Upgrade lmcache", " Restrict ZeroMQ to localhost "], threat="RCE")
    merged, errors, _, _ = m.merge([e], c.load_config())
    assert not errors
    assert merged[0]["mitigations"] == "Upgrade lmcache; Restrict ZeroMQ to localhost"
    assert merged[0]["threat"] == "RCE"


def test_the_site_renders_a_legacy_list_of_mitigations():
    import generate_site

    out = generate_site._entry_tcm_md({"mitigations": ["Upgrade", "Restrict egress"]})
    assert "- **Mitigations:** Upgrade; Restrict egress" in out


def test_a_story_kind_label_is_kept_and_a_malformed_one_is_dropped_not_fatal():
    good = {"kind": "advisory", "kind_reason": "one vendor's patch notice"}
    m.clean_kind(good)
    assert good == {"kind": "advisory", "kind_reason": "one vendor's patch notice"}
    for bad in ({"kind": "news"}, {"kind": ["story"]}, {"kind": None}, {"kind_reason": "orphan"}):
        entry = dict(bad)
        m.clean_kind(entry)
        assert "kind" not in entry and "kind_reason" not in entry
    long_reason = {"kind": "story", "kind_reason": "x" * (c.KIND_REASON_MAX + 1)}
    m.clean_kind(long_reason)
    assert long_reason == {"kind": "story"}
    blank = {"kind": "story", "kind_reason": "  "}
    m.clean_kind(blank)
    assert blank == {"kind": "story"}
    padded = {"kind": "advisory", "kind_reason": "  one product's patch  "}
    m.clean_kind(padded)
    assert padded["kind_reason"] == "one product's patch"


def test_normalize_entry_carries_the_label_through_a_merge(sandbox):
    entry = make_entry(title="Vendor patches 9 flaws", source_url="https://e.com/p")
    entry["kind"] = "advisory"
    out = m.normalize_entry(entry, c.load_config())
    assert out["kind"] == "advisory"
    entry["kind"] = "bogus"
    assert "kind" not in m.normalize_entry(entry, c.load_config())

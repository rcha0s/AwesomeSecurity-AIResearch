"""Unit tests for scripts/common.py helpers, scoring, and validation."""

from __future__ import annotations

from datetime import UTC, datetime

import common as c
from conftest import make_entry


def test_normalize_url_strips_query_fragment_trailing():
    assert c.normalize_url("HTTPS://A.com/x/?q=1#frag") == "https://a.com/x"
    assert c.normalize_url("  https://a.com/x/  ") == "https://a.com/x"


def test_normalize_url_keeps_identity_query_on_watch_and_item_pages_only():
    # The query IS the page on these two; stripping it made every video one URL.
    a = c.normalize_url("https://www.youtube.com/watch?v=AbC_123xyz&utm_source=x&t=9s#c")
    b = c.normalize_url("https://youtube.com/watch?v=Other_vid01")
    assert a == "https://www.youtube.com/watch?v=AbC_123xyz"  # id keeps its case
    assert a != b
    assert c.normalize_url("https://m.youtube.com/watch?v=AbC_123xyz") != a  # host text differs
    assert c.normalize_url("https://news.ycombinator.com/item?id=42&p=2") == (
        "https://news.ycombinator.com/item?id=42"
    )
    # everywhere else (and on the same hosts' other pages) the query stays stripped
    assert c.normalize_url("https://a.com/watch?v=1") == "https://a.com/watch"
    assert c.normalize_url("https://www.youtube.com/channel?v=1") == (
        "https://www.youtube.com/channel"
    )
    assert c.normalize_url("https://www.youtube.com/watch") == "https://www.youtube.com/watch"
    assert c.normalize_url("https://news.ycombinator.com/item?id=") == (
        "https://news.ycombinator.com/item"
    )


def test_two_youtube_videos_both_stage(sandbox):
    """The YouTube lane closed after one entry: every watch URL was one URL."""
    one = {
        "id": "y1",
        "title": "Agent hijacking walkthrough",
        "source_url": "https://www.youtube.com/watch?v=aaaaaaaaaaa",
    }
    two = {
        "id": "y2",
        "title": "Sandbox escape deep dive",
        "source_url": "https://www.youtube.com/watch?v=bbbbbbbbbbb",
    }
    assert len(c.add_candidates([one, two])) == 2
    assert c.add_candidates([one]) == []  # the same video is still a duplicate


def test_make_id_is_deterministic_and_slugged():
    a = c.make_id("MCP Tool Poisoning!", "http://x/a")
    b = c.make_id("MCP Tool Poisoning!", "http://x/a")
    assert a == b and a.startswith("mcp-tool-poisoning")


def test_slugify_and_clean_summary():
    assert c.slugify("Hello, World!!") == "hello-world"
    assert c.clean_summary("<p>a   b</p>") == "a b"
    assert c.clean_summary("x" * 400).endswith("…")


def test_title_similar():
    assert c.title_similar("MCP tool poisoning", "MCP Tool Poisoning")
    assert not c.title_similar("prompt injection", "supply chain attack")
    assert not c.title_similar("", "anything")


def test_extract_urls_dedup_and_trim():
    urls = c.extract_urls("see https://a.com/x, and https://a.com/x also http://b.io/y).")
    assert urls == ["https://a.com/x", "http://b.io/y"]


def test_clean_source_url_strips_tracking():
    assert c.clean_source_url("https://a.com/x?utm_source=rss&utm_medium=rss") == "https://a.com/x"
    assert c.clean_source_url("https://a.com/x?id=5&utm_source=x") == "https://a.com/x?id=5"
    assert c.clean_source_url("https://a.com/x") == "https://a.com/x"
    assert c.clean_source_url("https://a.com/x?fbclid=abc") == "https://a.com/x"


def test_date_from_url():
    assert c.date_from_url("https://x.com/2026/05/13/post") == "2026-05-13"
    assert c.date_from_url("https://x.com/2026/05/post") == "2026-05"
    assert c.date_from_url("https://x.com/no-date-here") is None


def test_is_fresh_window():
    now = datetime(2026, 7, 13, tzinfo=UTC)
    assert c.is_fresh({"published": "2026-07-01"}, 31, now=now) is True
    assert c.is_fresh({"published": "2026-06-30"}, 31, now=now) is True
    assert c.is_fresh({"published": "2026-05-01"}, 31, now=now) is False
    # month-only is treated as end-of-month (lenient)
    assert c.is_fresh({"date": "2026-06"}, 31, now=now) is True
    assert c.is_fresh({"date": "2026-05"}, 31, now=now) is False
    # undated entries are kept (never dropped for lack of a date)
    assert c.is_fresh({}, 31, now=now) is True


def test_add_candidates_rejects_stale(sandbox):
    stale = {
        "id": "old",
        "title": "Old thing",
        "source_url": "https://a/old",
        "published": "2020-01-01",
    }
    assert c.add_candidates([stale]) == []


def test_newness_score_decays():
    now = datetime(2026, 7, 1, tzinfo=UTC)
    fresh = c.newness_score("2026-07", 45, now=now)
    old = c.newness_score("2026-01", 45, now=now)
    assert fresh > old
    assert c.newness_score("", 45, now=now) == 0
    assert 90 <= fresh <= 100


def test_composite_score_weights():
    scores = {"newness": 100, "novelty": 0, "relevance": 0}
    assert c.composite_score(scores, {"newness": 0.3, "novelty": 0.35, "relevance": 0.35}) == 30.0


def test_composite_includes_credibility():
    w = {"newness": 0.25, "novelty": 0.3, "relevance": 0.3, "credibility": 0.15}
    assert c.composite_score({"credibility": 100}, w) == 15.0
    assert c.composite_score({"credibility": 0}, w) == 0.0


def test_credibility_of_from_source_rank():
    assert c.credibility_of({"source_rank": 80}) == 80.0
    assert c.credibility_of({}) == 50.0  # unknown source -> neutral default


def test_credibility_corroboration_bonus():
    two = [{"url": "https://a"}, {"url": "https://b"}]
    assert c.credibility_of({"source_rank": 60, "corroborating_sources": two}) == 70.0  # +2*5
    # capped at 100
    many = [{"url": f"https://{i}"} for i in range(10)]
    assert c.credibility_of({"source_rank": 95, "corroborating_sources": many}) == 100.0


def test_resolve_redirects_skips_non_shortener():
    # a non-shortener URL is returned unchanged with no network call
    assert c.resolve_redirects("https://blog.example.com/post") == "https://blog.example.com/post"


def test_http_user_agent_is_shared_non_empty_constant():
    # Several sources (OpenAI Blog, Wired, tldr;sec, GitHub Security Lab)
    # 403 the default library User-Agent; every outbound request must
    # identify with this constant instead of a hand-rolled literal.
    assert isinstance(c.HTTP_USER_AGENT, str) and c.HTTP_USER_AGENT


def test_truststore_injected_into_ssl_module():
    # common.py must patch ssl.SSLContext to use the OS trust store at
    # import time, so a stale/unlucky `certifi` release can't silently
    # break ingestion the way it did for OpenAI/Anthropic/GitHub in Sept 2026.
    import ssl

    assert ssl.SSLContext.__module__ == "truststore._api"


def test_validate_entry_ok_and_errors():
    assert c.validate_entry(make_entry()) == []
    assert any("missing" in e for e in c.validate_entry({"topic": "ai-research"}))
    # a free-text domain is not a schema error: merge HOLDS it (taxonomy.enforce)
    assert c.validate_entry(make_entry(domain="Any Free Domain")) == []
    assert any("unknown topic" in e for e in c.validate_entry(make_entry(topic="nope")))
    # lessons, if provided, must be a list
    bad = make_entry(lessons="not-a-list")
    assert any("lessons must be a list" in e for e in c.validate_entry(bad))


def test_validate_entry_accepts_optional_related_claims_and_legacy_cluster():
    """`related_claims` (list, max 3) is optional. The old `cluster` letter is
    legacy data that the taxonomy's per-domain `claim_eligible` replaced: old
    entries still carry it, so it must not fail validation."""
    ok = make_entry(cluster="B", related_claims=["some-claim-id", "other-id"])
    assert c.validate_entry(ok) == []
    assert c.validate_entry(make_entry(cluster=None)) == []
    entry = make_entry()
    entry.pop("related_claims", None)
    assert c.validate_entry(entry) == []


def test_validate_entry_checks_proposed_domain_shape():
    good = {"name": "Agent Payments", "scope": "Agents that spend money", "nearest": "x"}
    assert c.validate_entry(make_entry(proposed_domain=good)) == []
    assert c.validate_entry(make_entry(proposed_domain=None)) == []
    assert any("must be an object" in e for e in c.validate_entry(make_entry(proposed_domain="x")))
    errs = c.validate_entry(make_entry(proposed_domain={"name": "Agent Payments"}))
    assert any("proposed_domain missing: scope" in e for e in errs)


def test_validate_entry_related_claims_must_be_list_of_strings_max_three():
    """related_claims: list of claim IDs, capped at 3 to bound drift-review cost."""
    assert any(
        "related_claims must be a list" in e
        for e in c.validate_entry(make_entry(related_claims="a-string"))
    )
    too_many = make_entry(related_claims=["a", "b", "c", "d"])
    assert any("related_claims exceeds cap" in e for e in c.validate_entry(too_many))
    non_string = make_entry(related_claims=["ok", 42])
    assert any("related_claims" in e for e in c.validate_entry(non_string))


def test_parse_month():
    assert c.parse_month("2026-07").year == 2026
    assert c.parse_month("2026-07-15").day == 15
    assert c.parse_month("garbage") is None


def test_add_candidates_dedup(sandbox):
    cand = {"id": "x1", "title": "A finding", "source_url": "https://a.com/x"}
    dup = {"id": "x2", "title": "A finding!", "source_url": "https://a.com/x/"}
    added = c.add_candidates([cand, dup])
    assert len(added) == 1
    # re-adding the same url is a no-op
    assert c.add_candidates([cand]) == []
    assert len(c.load_candidates()) == 1


def test_add_candidates_skips_pooled(sandbox):
    pool = c.load_pool("ai-security")
    pool["entries"].append(
        make_entry(
            topic="ai-security", domain="ais.prompt-injection", source_url="https://a.com/known"
        )
    )
    c.save_pool("ai-security", pool)
    assert (
        c.add_candidates([{"id": "n", "title": "New", "source_url": "https://a.com/known"}]) == []
    )


# --- News-lane gate --------------------------------------------------------
def _news_entry(**over):
    """Fresh news-shaped entry for gate testing. Track A (research) items
    have novelty/relevance scores; news items don't, so we deliberately keep
    them off unless a test wants to prove the gate ignores them."""
    from datetime import timedelta

    base = {
        "topic": "ai-security",
        "domain": "ais.mcp-tools",
        "title": "MCP 2026-07-28 spec drops stateful core for stateless HTTP",
        "summary": "The new spec targets serverless deployments.",
        "takeaway": "MCP is now HTTP-first — check your existing servers.",
        "source_url": "https://modelcontextprotocol.io/spec",
        "source_id": "rss:mcp-spec",
        "published": (c.utcnow() - timedelta(days=3)).strftime("%Y-%m-%d"),
    }
    base.update(over)
    return base


def test_news_denylist_hard_hits():
    """Stock, consumer noise, and hype fire the deny list unconditionally."""
    for title in [
        "Nvidia stock jumps 4% on AI hype",
        "OpenAI $10B valuation of $X — Wall Street analysts weigh in",
        "ChatGPT tips: 5 prompts to try for productivity",
        "AGI is here — why LLMs are coming for your job",
    ]:
        # Neutralize the fixture summary/takeaway so the assertion is on the
        # title alone; hard hits fire regardless, but keep the intent obvious.
        entry = _news_entry(title=title, summary="", takeaway="")
        assert c.news_denylist_hit(entry), title


def test_news_denylist_puff_with_technical_rescue():
    """Business-media puff terms only fire when no technical term co-occurs."""
    # Puff, no technical term anywhere → drop.
    puff_only = _news_entry(
        title="Microsoft signs cloud partnership with Palantir",
        summary="A commercial cloud agreement across sectors.",
        takeaway="",
    )
    assert c.news_denylist_hit(puff_only)
    # Puff + technical rescue → pass.
    rescued = _news_entry(
        title="Anthropic signs deal with former NSA cryptographer to lead red team",
        summary="",
        takeaway="",
    )
    assert not c.news_denylist_hit(rescued)


def test_news_denylist_lets_real_news_through():
    """None of the sample newsletter stories fire the deny list."""
    for title in [
        "Kimi K3 ships full weights",
        "MCP 2026-07-28 spec drops stateful core for stateless HTTP",
        "Gemini Robotics launches with whole-body humanoid control models",
        "Anthropic caught its own models breaching containment",
    ]:
        assert not c.news_denylist_hit(_news_entry(title=title)), title


def test_is_news_curated_requires_news_track_source():
    """A perfectly on-topic, fresh entry from a research-only source doesn't
    reach the news lane. It has to be sourced from a news-tagged feed."""
    conf = c.load_config()
    # Off-focus on purpose: a focus match also reaches the lane (next test).
    entry = _news_entry(
        source_id="rss:research-only",
        domain="ps.appsec",
        title="Cache poisoning in a CDN edge",
        summary="A cache key flaw.",
        takeaway="Check your cache keys.",
    )
    research_source = {"rss:research-only": {"track": "research", "tier": "high"}}
    both_source = {"rss:research-only": {"track": "both", "tier": "high"}}
    news_source = {"rss:research-only": {"track": "news", "tier": "high"}}
    assert not c.is_news_curated(entry, conf, research_source)
    assert c.is_news_curated(entry, conf, both_source)
    assert c.is_news_curated(entry, conf, news_source)


def test_is_news_curated_drops_a_factually_refuted_news_track_entry():
    """A story the verifier refuted on a fact (verify_reason "factual") stays out of
    the news lane, as it does for a brief and for a focus match. A scoring
    disagreement is only a low score, and an unlabeled verified:false keeps the
    behavior it had (the next test pins it), so both still show."""
    conf = c.load_config()
    news_source = {"rss:news": {"track": "news", "tier": "high"}}
    base = _news_entry(
        source_id="rss:news",
        domain="ps.appsec",
        title="Cache poisoning in a CDN edge",
        summary="A cache key flaw.",
        takeaway="Check your cache keys.",
    )
    assert c.is_news_curated(base, conf, news_source)
    assert not c.is_news_curated(
        {**base, "verified": False, "verify_reason": "factual"}, conf, news_source
    )
    assert c.is_news_curated({**base, "verified": False}, conf, news_source)
    assert c.is_news_curated(
        {**base, "verified": False, "verify_reason": "scoring"}, conf, news_source
    )
    assert c.is_news_curated({**base, "verified": True}, conf, news_source)


def test_a_focus_match_reaches_the_news_lane_from_a_research_source():
    """OWASP ACS (2026-09-01) came from a research-track feed and sat archived:
    a focus-area match keeps a story like news. Tier and the deny list still apply."""
    conf = c.load_config()
    entry = _news_entry(source_id="rss:research-only")  # an MCP story
    high = {"rss:research-only": {"track": "research", "tier": "high"}}
    low = {"rss:research-only": {"track": "research", "tier": "low"}}
    assert c.is_news_curated(entry, conf, high)
    assert not c.is_news_curated(entry, conf, low)
    assert c.is_news_story(entry, conf, high)  # so rerank never archives it
    medium = {"rss:research-only": {"track": "research", "tier": "medium"}}
    assert not c.is_news_curated(entry, conf, medium)  # high-tier feeds only
    assert not c.is_news_curated(
        {**entry, "discovered_via": "github"}, conf, high
    )  # repos are volume
    import dataclasses

    bare = dataclasses.replace(conf, focus={})
    assert not c.is_news_curated(entry, bare, high)


def test_a_verified_false_focus_match_needs_verify_reason_scoring():
    """verified:false is a factual refutation OR a scoring disagreement; only a
    labeled scoring disagreement (OWASP ACS) may be kept as focus news."""
    conf = c.load_config()
    src = {"rss:research-only": {"track": "research", "tier": "high"}}
    entry = _news_entry(source_id="rss:research-only", verified=False)
    assert not c.is_news_curated(entry, conf, src)
    assert not c.is_news_curated({**entry, "verify_reason": "factual"}, conf, src)
    assert c.is_news_curated({**entry, "verify_reason": "scoring"}, conf, src)
    # a news-track source is unaffected: the news gate never read `verified`
    news = {"rss:research-only": {"track": "news", "tier": "high"}}
    assert c.is_news_curated(entry, conf, news)


def test_an_ungrounded_focus_match_is_not_kept_as_news():
    conf = c.load_config()
    src = {"rss:research-only": {"track": "research", "tier": "high"}}
    entry = _news_entry(source_id="rss:research-only", grounding_score=0.75)
    assert not c.is_news_curated(entry, conf, src)


def test_is_news_curated_rejects_low_tier():
    conf = c.load_config()
    entry = _news_entry(source_id="rss:noname")
    sources = {"rss:noname": {"track": "news", "tier": "low"}}
    assert not c.is_news_curated(entry, conf, sources)


def test_is_news_curated_rejects_stale():
    conf = c.load_config()
    entry = _news_entry(published="2020-01-01", source_id="rss:news")
    sources = {"rss:news": {"track": "news", "tier": "high"}}
    assert not c.is_news_curated(entry, conf, sources)


def test_is_news_curated_enforces_7_day_display_window():
    """The news lane shows only the last 7 days — anything older is not news."""
    from datetime import timedelta

    conf = c.load_config()
    sources = {"rss:news": {"track": "news", "tier": "high"}}
    day_6 = (c.utcnow() - timedelta(days=6)).strftime("%Y-%m-%d")
    day_8 = (c.utcnow() - timedelta(days=8)).strftime("%Y-%m-%d")
    assert c.is_news_curated(_news_entry(published=day_6, source_id="rss:news"), conf, sources)
    assert not c.is_news_curated(_news_entry(published=day_8, source_id="rss:news"), conf, sources)


def test_is_news_curated_hn_standalone_needs_100_points():
    """A story discovered only via HN needs a higher points bar to stand
    alone as news. Corroboration from another source removes the bar."""
    conf = c.load_config()
    sources = {"rss:hn": {"track": "news", "tier": "high"}}

    weak = _news_entry(source_id="rss:hn", discovered_via="hackernews", signals={"hn_points": 50})
    assert not c.is_news_curated(weak, conf, sources)

    strong = _news_entry(
        source_id="rss:hn", discovered_via="hackernews", signals={"hn_points": 150}
    )
    assert c.is_news_curated(strong, conf, sources)

    # Below floor but corroborated by another source → passes.
    corroborated = _news_entry(
        source_id="rss:hn",
        discovered_via="hackernews",
        signals={"hn_points": 50},
        corroborating_sources=[{"source_name": "OpenAI Blog"}],
    )
    assert c.is_news_curated(corroborated, conf, sources)


def test_is_news_curated_rejects_denylist_stock_story():
    """Even from a valid news source, a stock story never reaches the lane."""
    conf = c.load_config()
    entry = _news_entry(
        title="Nvidia stock jumps 4% after AI benchmark leak",
        source_id="rss:news",
    )
    sources = {"rss:news": {"track": "news", "tier": "high"}}
    assert not c.is_news_curated(entry, conf, sources)


# --- Priority labs (Rohan, 2026-12-26: "never miss them") ----------------------
RISK = "https://www.anthropic.com/news/risk-report-updates"


def _lab_entry(url=RISK, **over):
    base = {"title": "Updates to our risk report", "source_url": url, "source_id": "x:none",
            "needs_review": True, "grounding_score": 1.0, "verified": True,
            "scores": {"novelty": 20, "relevance": 30}}  # fmt: skip
    return _news_entry(**{**base, **over})


def test_a_held_first_tier_lab_post_shows_as_news_without_a_track():
    """The Dec 10 risk-report update was analyzed, grounded and hidden: its source had no
    `track`. The same entry from an unlisted host still stays out."""
    conf = c.load_config()
    assert c.is_news_curated(_lab_entry(), conf, {})
    assert c.is_news_curated(_lab_entry("https://openai.com/index/x"), conf, {})
    assert not c.is_news_curated(_lab_entry("https://blog.example/x"), conf, {})


def test_a_priority_lab_post_still_needs_its_integrity():
    conf = c.load_config()
    assert not c.is_news_curated(_lab_entry(grounding_score=0.5), conf, {})
    refuted = {"verified": False, "verify_reason": "factual"}
    assert not c.is_news_curated(_lab_entry(**refuted), conf, {})
    assert not c.is_news_curated(_lab_entry(verified=False), conf, {})  # unlabeled: unknown
    assert c.is_news_curated(_lab_entry(verified=False, verify_reason="scoring"), conf, {})


def test_a_first_tier_business_post_needs_relevance_like_any_other():
    conf = c.load_config()
    deal = {"title": "Anthropic expands its discount deal", "takeaway": "", "summary": "Prices."}
    assert not c.is_news_curated(_lab_entry(**deal), conf, {})  # relevance 30
    relevant = {"scores": {"novelty": 20, "relevance": 60}}
    assert c.is_news_curated(_lab_entry(**deal, **relevant), conf, {})


def test_a_look_alike_title_does_not_drop_first_tier_research(sandbox):
    """ "GPT-6.3 system card" is 0.95 similar to "GPT-6.2 system card"."""

    def cand(n, host):
        url = f"https://{host}/index/card-{n}"
        return {"id": f"{host}{n}", "title": f"GPT-6.{n} system card", "source_url": url,
                "article_url": url, "published": c.utcnow().strftime("%Y-%m-%d")}  # fmt: skip

    lab = c.add_candidates([cand(2, "openai.com"), cand(3, "openai.com"), cand(3, "openai.com")])
    assert [x["id"] for x in lab] == ["openai.com2", "openai.com3"]  # the same URL still is one
    assert c.add_candidates([cand(4, "blog.example")]) == []


def test_index_team_and_undated_lab_pages_are_never_news():
    conf = c.load_config()
    for url in (
        "https://www.anthropic.com/research/team/interpretability",
        "https://www.anthropic.com/news/security",
        "https://openai.com/business/customer-stories/qodo",
    ):
        assert not c.is_news_curated(_lab_entry(url), conf, {}), url
    assert c.lab_tier(_lab_entry(published=None), conf) is None


def test_the_next_tier_needs_relevance_and_passes_the_deny_list():
    conf = c.load_config()
    url = "https://deepmind.google/blog/an-oversight-agent"
    assert c.lab_tier(_lab_entry(url), conf) == "next"
    assert not c.is_news_curated(_lab_entry(url), conf, {})  # relevance 30
    good = {"scores": {"novelty": 20, "relevance": 85}}
    assert c.is_news_curated(_lab_entry(url, **good), conf, {})
    stock = _lab_entry(url, title="Alphabet stock jumps 4% on AI hype", **good)
    assert not c.is_news_curated(stock, conf, {})


def test_a_fresh_vetted_lab_finding_stays_a_finding(monkeypatch):
    conf = c.load_config()
    monkeypatch.setattr(c, "is_curated", lambda entry, conf: True)
    assert not c.is_news_curated(_lab_entry(), conf, {})


def test_lab_research_reads_the_feeds_category_before_loose_words():
    conf = c.load_config()

    def post(title, section=None, url="https://openai.com/index/x", excerpt=""):
        return {"title": title, "article_url": url, "published": "2026-07-14",
                "excerpt": excerpt, "feed_sections": [section] if section else []}  # fmt: skip

    assert c.lab_research(post("Animating worlds", "Research"), conf)
    assert c.lab_research(post("A Sonnet for Another Machine", "Safety and Alignment"), conf)
    # A marketing post that says "customer research" is filed under Product...
    ad = "Turn customer research into campaign briefs"
    assert not c.lab_research(post("Market beyond your means", "Product", excerpt=ad), conf)
    # The two posts that were staged for days and never picked, in their real categories.
    human = "Preserving human understanding in the age of superintelligence"
    assert c.lab_research(post(human, "Company"), conf)
    leaps = "Access to the next major leaps in AI capabilities"
    assert c.lab_research(post("Introducing OpenAI Voyager", "Release", excerpt=leaps), conf)
    # A pool row's text is our own summary, so loose words count in its title only.
    credits = "Credits for science funders and research institutions"
    assert not c.lab_research(post("Expanding credits", excerpt=credits), conf, loose=False)
    assert c.lab_research(post("Blocking pretraining research"), conf, loose=False)
    # ...while a security term counts in any category, and "research" when there is none.
    assert c.lab_research(post("Fixing a sandbox vulnerability", "Product"), conf)
    assert c.lab_research(post("Pausing pretraining research"), conf)
    assert not c.lab_research(post("Opening an office in Canada", "Company"), conf)
    paper = "https://alignment.anthropic.com/2026/x/"
    assert c.lab_research(post("Untitled", url=paper), conf)
    assert not c.lab_research(post("AI safety research", url="https://deepmind.google/x"), conf)


def test_is_news_curated_rejects_untopiced():
    """The classifier assigns `topic` at ingest; without it, the item is out."""
    conf = c.load_config()
    entry = _news_entry(topic=None, source_id="rss:news")
    sources = {"rss:news": {"track": "news", "tier": "high"}}
    assert not c.is_news_curated(entry, conf, sources)

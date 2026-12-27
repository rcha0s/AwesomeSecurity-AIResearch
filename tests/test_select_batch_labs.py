"""The lab lane: recent, on-thesis posts from the major AI labs get batch slots
(Rohan, 2026-10-24), and leftover ones get a news brief, not the backlog."""

from __future__ import annotations

from datetime import timedelta

import common
import prefilter
import pytest
import select_batch
from test_prefilter import _cand
from test_select_batch import cands, conf

HOSTS = ["openai.com", "anthropic.com", "microsoft.com/en-us/research", "huggingface.co/blog"]
TERMS = ["securing", "security", "red team", "vulnerability", "safety", "evals"]
LAB = {"batch_lab_max": 2, "batch_lab_per_source": 1, "batch_lab_hosts": HOSTS}


def today(days_ago: int = 0) -> str:
    return (common.utcnow().date() - timedelta(days=days_ago)).isoformat()


def lab(i: int, title: str, url: str, days_ago: int = 0, **over) -> dict:
    return _cand(
        id=f"lab{i}",
        title=title,
        source_url=url,
        article_url=url,
        published=today(days_ago),
        source_id=over.pop("source_id", f"rss:{url.split('/')[2]}"),  # one feed per host
        source_rank=over.pop("source_rank", 30.0),  # below the neutral pile: no lane, no slot
        **over,
    )


@pytest.fixture
def table() -> prefilter.KeywordTable:
    return prefilter.KeywordTable(keywords={}, excluded=(), catch_alls=("AI Security",))


def lab_conf(cap: int = 3, margin: int = 0, **extra) -> common.Config:
    return conf(cap, margin, **{**LAB, "batch_lab_terms": TERMS, **extra})


@pytest.mark.parametrize(
    "url, hit",
    [
        ("https://openai.com/index/securing-x", True),
        ("https://alignment.openai.com/post", True),  # subdomain
        ("https://www.anthropic.com/research/x", True),  # www. stripped
        ("https://notopenai.com/securing", False),  # whole labels only
        ("https://www.microsoft.com/en-us/research/blog/x", True),  # path prefix
        ("https://www.microsoft.com/en-us/store/x", False),
        ("https://huggingface.co/papers/2610.1", False),  # papers are not the blog
        ("https://www.microsoft.com/en-us/researchx/a", False),  # whole path segments
        ("https://huggingface.co/blogs/x", False),
        ("https://openai.com./index/x", True),  # trailing-dot host
        ("https://OpenAI.com:443/index/x", True),
        ("http://[bad/x", False),  # unparseable: not a lab post, never a crash
    ],
)
def test_lab_source_matches_hosts_by_label_and_path(url, hit):
    assert select_batch.lab_source({"article_url": url}, lab_conf()) is hit


def test_lab_relevance_needs_a_security_or_safety_term():
    c = lab_conf()
    on = lab(1, "Securing our frontier model training environment", "https://openai.com/a")
    off = lab(2, "Uber brings ChatGPT Work to all employees", "https://openai.com/b")
    assert select_batch.lab_relevant(on, c) and not select_batch.lab_relevant(off, c)
    assert not select_batch.lab_relevant(on, conf(3, 0, **LAB))  # no terms: lane off


@pytest.mark.parametrize(
    "title, hit",
    [
        ("New security research", True),
        ("Our evals for agents", True),
        ("Trading securities with GPT", False),  # not "security"
        ("Faster retrievals at scale", False),  # not "evals"
    ],
)
def test_lab_terms_match_whole_words(title, hit):
    post = lab(1, title, "https://openai.com/a")
    assert select_batch.lab_relevant(post, lab_conf()) is hit


def test_relevant_lab_posts_get_lane_slots_ahead_of_the_deal(sandbox, table):
    labs = [
        lab(1, "Securing our frontier model training environment", "https://openai.com/a"),
        lab(2, "Red team findings on model safety", "https://openai.com/b"),  # same source
        lab(3, "Vulnerability research at scale", "https://www.anthropic.com/c", 1),
        lab(4, "Uber brings ChatGPT Work to all employees", "https://openai.com/d"),
        lab(5, "Old security post", "https://www.anthropic.com/e", 30),  # not recent
    ]
    batch, backlog = select_batch.select([*cands(6), *labs], lab_conf(), table)
    lane = [x["id"] for x in batch if x.get("batch_priority") == "lab"]
    assert lane == ["lab1", "lab3"]  # per-source cap 1, newest first, in batch_lab_max 2
    deep = [x for x in batch if x.get("batch_tier") != "news"]
    assert [x["id"] for x in deep][:2] == lane and len(deep) == 3
    ids = [x["id"] for x in batch + backlog]
    assert sorted(ids) == sorted(x["id"] for x in [*cands(6), *labs])


def test_leftover_lab_posts_get_a_news_brief(sandbox, table):
    labs = [
        lab(1, "Securing our frontier model training environment", "https://openai.com/a"),
        lab(2, "Red team findings on model safety", "https://openai.com/b"),
        lab(3, "Uber brings ChatGPT Work to all employees", "https://openai.com/d"),
    ]
    c = lab_conf(max_news_per_run=5, batch_news_per_source=5)
    batch, news, _ = select_batch.select_tiers([*cands(6), *labs], c, table)
    assert [x["id"] for x in batch if x.get("batch_priority") == "lab"] == ["lab1"]
    assert [(x["id"], x["batch_news"]["reason"]) for x in news] == [("lab2", "lab")]


def test_a_catch_all_drop_of_a_relevant_lab_post_is_rescued(sandbox, table):
    url = "https://openai.com/index/cloudflare-vulnerability-discovery"
    post = lab(1, "Cloudflare links vulnerability discovery to defense", url)
    post["guess_label"] = "AI Security"  # a catch-all with no marker: prefilter drops it
    other = lab(2, "Vendor stock rallies", "https://other.example/x", guess_label="AI Security")
    batch, backlog = select_batch.select([*cands(2), post, other], lab_conf(), table)
    assert "lab1" in [x["id"] for x in batch]
    dropped = {x["id"]: x["prefilter"]["reason"] for x in backlog if x.get("prefilter")}
    assert dropped.get("lab2", "").startswith("catch-all")  # only lab posts are rescued


def test_without_a_lab_lane_size_the_batch_is_unchanged(sandbox, table):
    labs = [lab(1, "Securing our frontier model training environment", "https://openai.com/a")]
    off = conf(3, 0, batch_lab_hosts=HOSTS, batch_lab_terms=TERMS)
    batch, _ = select_batch.select([*cands(6), *labs], off, table)
    assert not any(x.get("batch_priority") == "lab" for x in batch)


def test_with_the_lane_off_lab_posts_get_no_briefs_either(sandbox, table):
    labs = [lab(1, "Securing our frontier model training environment", "https://openai.com/a")]
    off = conf(3, 0, batch_lab_hosts=HOSTS, batch_lab_terms=TERMS, max_news_per_run=5)
    _, news, _ = select_batch.select_tiers([*cands(6), *labs], off, table)
    assert news == []


def test_a_rescued_lab_post_already_in_the_pools_stays_dropped(sandbox, table, monkeypatch):
    url = "https://openai.com/index/cloudflare-vulnerability-discovery"
    post = lab(1, "Cloudflare links vulnerability discovery to defense", url)
    post["guess_label"] = "AI Security"
    monkeypatch.setattr(common, "known_urls", lambda: {common.normalize_url(url)})
    batch, backlog = select_batch.select([*cands(2), post], lab_conf(), table)
    assert "lab1" not in [x["id"] for x in batch]
    assert [x["id"] for x in backlog if x.get("prefilter")] == ["lab1"]


def test_a_story_the_ledger_holds_gets_no_lab_slot_or_brief(sandbox, table, monkeypatch):
    post = lab(1, "Securing our frontier model training environment", "https://openai.com/a")
    held = select_batch.nw.Signal(markers=frozenset(), matches=(), sources=1, known=True)
    monkeypatch.setattr(select_batch, "story_signals", lambda pool, *a: [
        held if x["id"] == "lab1" else None for x in pool
    ])  # fmt: skip
    c = lab_conf(max_news_per_run=5)
    fresh = [  # outrank the post in the deal, one source each: only the lane could take it
        {**x, "source_id": f"rss:filler{i}"} for i, x in enumerate(cands(6, published=today()))
    ]
    batch, news, _ = select_batch.select_tiers([*fresh, post], c, table)
    assert "lab1" not in [x["id"] for x in batch + news]


# --- priority labs (Rohan, 2026-12-26) -------------------------------------------
PRIORITY = {"first": ["anthropic.com", "openai.com"], "next": ["microsoft.com/en-us/research"],
            "sections": ["Research"], "terms": ["alignment"]}  # fmt: skip


def priority_conf(cap: int = 5, **extra) -> common.Config:
    return lab_conf(cap, **{"priority_labs": PRIORITY, "batch_lab_max": 4, **extra})


def research(i: int, title: str, days_ago: int = 0, **over) -> dict:
    url = f"https://openai.com/index/p{i}"
    return lab(i, title, url, days_ago, feed_sections=["Research"], **over)


def test_first_tier_research_leads_the_lane_with_no_term_and_no_source_cap(sandbox, table):
    posts = [
        lab(1, "Security evals at scale", "https://huggingface.co/blog/a"),
        lab(2, "Security for agents", "https://www.microsoft.com/en-us/research/blog/b", 1),
        research(3, "Preserving human understanding", 2),  # no security word
        research(4, "Animating worlds", 2),  # the same feed: the cap is 1 elsewhere
        lab(5, "Uber brings ChatGPT Work to all employees", "https://openai.com/d"),
    ]
    batch, _ = select_batch.select([*cands(6), *posts], priority_conf(), table)
    lane = [x["id"] for x in batch if x.get("batch_priority") == "lab"]
    assert sorted(lane[:2]) == ["lab3", "lab4"]  # first tier, though older
    assert lane[2:] == ["lab2", "lab1"]  # the next frontier lab, then the other hosts


def test_leftover_first_tier_research_always_gets_a_brief(sandbox, table, monkeypatch):
    posts = [research(i, f"Study number {i}") for i in range(1, 4)]
    held = select_batch.nw.Signal(markers=frozenset(), matches=(), sources=1, known=True)
    monkeypatch.setattr(select_batch, "story_signals", lambda pool, *a: [
        held if x["id"].startswith("lab") else None for x in pool
    ])  # fmt: skip
    # One brief a source elsewhere, and only two briefs in all: these two take them.
    c = priority_conf(1, batch_lab_max=1, max_news_per_run=2, batch_news_per_source=1)
    batch, news, _ = select_batch.select_tiers([*cands(6), *posts], c, table)
    got = {x["id"] for x in [*batch, *news] if x["id"].startswith("lab")}
    assert got == {"lab1", "lab2", "lab3"}  # none lost, though the ledger may know them


def test_a_post_the_ledger_already_covers_is_not_dealt_again(sandbox, table, monkeypatch):
    """OpenAI's safety-cases update was judged `update` and has no pool entry, so it came
    back every day of the window."""
    post = research(1, "An update on safety cases")
    ledger = {"stories": {"s": {"sources": [{"url": post["article_url"]}]}}}
    c = priority_conf(9, max_news_per_run=5)  # room for everything

    def picked():
        batch, news, backlog = select_batch.select_tiers([*cands(3), post], c, table)
        return {x["id"] for x in [*batch, *news]}, [x["id"] for x in backlog]

    assert "lab1" in picked()[0]
    monkeypatch.setattr(select_batch.sl, "load_ledger", lambda: ledger)
    got, backlog = picked()
    assert "lab1" not in got and backlog.count("lab1") == 1  # waits, and is not lost


def incident_and_study(study_rank, outlets=(80.0, 70.0)):
    """Two outlets on an exploited flaw, and OpenAI's study that names the same CVE."""
    title = "Critical NGINX flaw CVE-2026-99200 exploited"
    return [
        lab(2, title, "https://wiz.example/blog/x", source_rank=outlets[0]),
        lab(3, title, "https://thn.example/x", source_rank=outlets[1]),
        {**research(1, "Studying exploit reliability for NGINX flaw CVE-2026-99200"),
         "source_rank": study_rank},
    ]  # fmt: skip


@pytest.mark.parametrize("ranks", [(60.0, (80.0, 70.0)), (64.6, (45.3, 44.5))])
def test_a_lab_study_and_the_incident_it_names_both_get_in(sandbox, table, ranks):
    """The second set is the real one: OpenAI, BleepingComputer, The Hacker News."""
    c = priority_conf(3, batch_story_max=2, batch_story_min_rank=0, max_news_per_run=5)
    batch, news, _ = select_batch.select_tiers([*cands(3), *incident_and_study(*ranks)], c, table)
    got = {x["id"]: x for x in [*batch, *news]}
    assert got["lab2"].get("batch_priority") == "story"  # the outlet leads the incident
    assert "lab1" in got and "lab3" not in got  # the study is its own item, a copy waits


def test_a_judged_lab_study_never_leads_the_incident(sandbox, table, monkeypatch):
    rows = incident_and_study(95.0)  # better ranked than both outlets
    ledger = {"stories": {"s": {"sources": [{"url": rows[2]["article_url"]}]}}}
    monkeypatch.setattr(select_batch.sl, "load_ledger", lambda: ledger)
    c = priority_conf(3, batch_story_max=2, batch_story_min_rank=0, max_news_per_run=5)
    batch, news, _ = select_batch.select_tiers([*cands(3), *rows], c, table)
    got = {x["id"] for x in [*batch, *news]}
    assert "lab2" in got and "lab1" not in got


def test_first_tier_research_survives_an_excluded_term_but_not_a_duplicate(sandbox, monkeypatch):
    excluded = prefilter.KeywordTable(keywords={}, excluded=("robotics",), catch_alls=())
    post = research(1, "Robotics and world models")
    batch, _ = select_batch.select([*cands(2), post], priority_conf(), excluded)
    assert "lab1" in [x["id"] for x in batch]
    held = {common.normalize_url(post["article_url"])}
    monkeypatch.setattr(common, "known_urls", lambda: held)
    batch, _ = select_batch.select([*cands(2), post], priority_conf(), excluded)
    assert "lab1" not in [x["id"] for x in batch]


# --- the efficiency lane (F9) --------------------------------------------------
EFF_TERMS = ["prompt caching", "token usage", "subagent", "harness"]
EFF = {"batch_eff_max": 3, "batch_eff_per_source": 1, "batch_eff_terms": EFF_TERMS}


def eff(i: int, title: str, host: str = "", days_ago: int = 0, **over) -> dict:
    host = host or f"eff{i}.example"
    return lab(i, title, f"https://{host}/p{i}", days_ago, source_id=f"rss:{host}", **over)


def eff_ids(batch: list[dict]) -> list[str]:
    return [x["id"] for x in batch if x.get("batch_priority") == "efficiency"]


def test_the_efficiency_lane_fills_with_recent_term_matches(sandbox, table):
    posts = [
        eff(1, "Cutting token usage with prompt caching"),
        eff(2, "Subagent patterns that save time", days_ago=1),
        eff(3, "Building a harness that verifies itself", days_ago=2),
        eff(4, "More prompt caching notes", days_ago=3),  # a fourth: over batch_eff_max
        eff(5, "Weekend reading list"),  # no term
        eff(6, "Old harness post", days_ago=30),  # not recent
    ]
    batch, backlog = select_batch.select([*cands(4), *posts], conf(6, 0, **EFF), table)
    assert eff_ids(batch) == ["lab1", "lab2", "lab3"]
    assert {x["id"] for x in backlog} >= {"lab4", "lab6"}  # over the lane size, and stale


def test_the_efficiency_lane_caps_each_source(sandbox, table):
    posts = [
        eff(1, "Prompt caching in practice", host="blog.example"),
        eff(2, "Token usage of a subagent", host="blog.example", days_ago=1),
        eff(3, "A harness for evals", host="other.example", days_ago=2),
    ]
    batch, _ = select_batch.select([*cands(3), *posts], conf(6, 0, **EFF), table)
    assert eff_ids(batch) == ["lab1", "lab3"]


def test_the_efficiency_lane_is_empty_without_matches_or_a_lane_size(sandbox, table):
    posts = [eff(1, "Weekend reading list"), eff(2, "Notes on a new model")]
    batch, _ = select_batch.select([*cands(3), *posts], conf(6, 0, **EFF), table)
    assert eff_ids(batch) == []
    match = [eff(3, "Prompt caching in practice")]
    off_conf = conf(6, 0, **{**EFF, "batch_eff_max": 0})
    off, _ = select_batch.select([*cands(3), *match], off_conf, table)
    assert eff_ids(off) == []


def test_the_efficiency_lane_never_takes_what_an_earlier_lane_took(sandbox, table):
    both = lab(1, "Securing our harness against prompt injection", "https://openai.com/a")
    other = eff(2, "Prompt caching in practice")
    extra = {**LAB, "batch_lab_terms": TERMS, **EFF}
    batch, _ = select_batch.select([*cands(3), both, other], conf(6, 0, **extra), table)
    tags = {x["id"]: x.get("batch_priority") for x in batch}
    assert tags["lab1"] == "lab" and tags["lab2"] == "efficiency"
    assert [x["id"] for x in batch].count("lab1") == 1

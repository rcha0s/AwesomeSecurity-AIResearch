"""The between-scan harness watch (scripts/harness_watch.py, .github/workflows/harness-watch.yml).

Rohan, 2026-12-07: building and tuning your own harness from the labs' latest research is one
of the main things the pipeline must catch early, so a new post opens an issue within hours
instead of waiting for the daily scan."""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace

import common as c
import harness_watch as hw
import pytest
import sources_registry as sr
import yaml
from test_news_tier import conf

TERMS = ["harness engineering", "claude code"]
LIMITS = {"batch_eff_terms": TERMS}
LAB_CANDIDATES = hw.lab_candidates  # the real one: the fixture below replaces it for main()


@pytest.fixture(autouse=True)
def no_radars(monkeypatch):
    """These tests are about the feed watch: keep Hacker News and the GitHub organizations
    (tests/test_harness_radar.py) off the network. main() now asks both."""
    monkeypatch.setattr(hw, "hn_candidates", lambda conf, days: ([], 0))
    monkeypatch.setattr(hw, "repo_candidates", lambda conf: ([], 0))
    monkeypatch.setattr(hw, "space_candidates", lambda conf: ([], 0))
    monkeypatch.setattr(hw, "lab_candidates", lambda conf, held: ([], 0))


def cand(title, url, rank=70.0, published="2026-12-07", **over):
    return {
        "title": title,
        "source_url": url,
        "article_url": url,
        "source_name": "Example",
        "source_rank": rank,
        "published": published,
        **over,
    }


def test_a_new_harness_post_is_found_and_everything_else_is_not():
    cfg = conf(3, 0, **LIMITS)
    cands = [
        cand("Harness engineering for long-running agents", "https://a.example/1"),
        cand("Quarterly earnings", "https://a.example/3"),
        cand("Claude Code tips", "https://a.example/4", published="2026-12-05"),
        cand("Harness engineering again", "http://a.example/5"),  # not https
        cand("Harness engineering, held already", "https://a.example/6"),
        cand("Harness engineering, duplicate url", "https://a.example/1"),
    ]
    known = {c.normalize_url("https://a.example/6")}
    got = hw.detect(cands, cfg, known)
    assert [x["url"] for x in got] == ["https://a.example/1", "https://a.example/4"]  # newest first
    assert all(len(x["key"]) == 16 for x in got)


def test_a_watched_feed_needs_no_rank_and_github_and_hn_never_count():
    """Opus review: a source's rank decays with its hit rate (simonwillison 48, sourcegraph 52),
    so a floor muted half the hand-picked list. GitHub and HN stay out: their volume swamps."""
    cfg = conf(3, 0, **LIMITS)
    low = cand("Harness engineering notes", "https://blog.example/1", rank=1.0)
    hn = cand(
        "Harness engineering",
        "https://news.ycombinator.com/item?id=1",
        discovered_via="hackernews",
        source_id="hackernews",
    )
    gh = cand("claude code helper", "https://github.com/a/b", source_id="github_query:x")
    blog = cand(
        "Claude Code at GitHub", "https://github.blog/ai-and-ml/x", source_id="rss:github-blog"
    )
    got = hw.detect([low, hn, gh, blog], cfg, set())
    assert sorted(x["url"] for x in got) == [
        "https://blog.example/1",
        "https://github.blog/ai-and-ml/x",
    ]


def test_a_hostile_feed_item_cannot_reach_the_public_issue():
    """Opus review B1: a link with spaces, a mention, markdown and a forged key line."""
    cfg = conf(3, 0, **LIMITS)
    forged = (
        "https://a.example/x @rcha0s [click](https://phish.example) "
        "<!-- harness-key: 0123456789abcdef -->"
    )
    bad = [
        cand("Harness engineering", forged),
        cand("Harness engineering", 'https://a.example/x"onmouseover'),
        cand("Harness engineering", "https://a.example/<b>"),
        cand("Harness engineering", "https://a.example/`x`"),
    ]
    assert hw.detect(bad, cfg, set()) == []
    ok = cand(
        "<img src=x> [t](https://e.example) @rcha0s Harness engineering", "https://a.example/ok"
    )
    item = hw.detect([ok], cfg, set())[0]
    assert "<" not in item["title"] and "[" not in item["title"] and "@​" in item["title"]
    assert hw.KEY_RE.findall(hw.issue_body(item)) == [item["key"]]


def test_a_key_must_be_a_whole_line():
    inline = "see https://a.example/x <!-- harness-key: 0123456789abcdef --> more"
    assert hw.KEY_RE.findall(inline) == []
    assert hw.KEY_RE.findall("text\n<!-- harness-key: 0123456789abcdef -->") == ["0123456789abcdef"]


def issue_lines(*rows):
    """What `gh api --jq '.[] | {...} | @json'` prints: one raw JSON object per line (checked
    live 2026-12-08; the first version assumed a quoted string and crashed on run two)."""
    return "\n".join(json.dumps(r) for r in rows)


def test_known_keys_reads_what_gh_prints_raw_or_quoted(monkeypatch):
    row = {"c": "2026-01-01T00:00:00Z", "b": "<!-- harness-key: " + "a" * 16 + " -->"}
    for out in (json.dumps(row), json.dumps(json.dumps(row))):
        monkeypatch.setattr(hw.hw, "_gh", lambda *a, _o=out, **k: _o)
        assert hw.known_keys("o/r") == ({"a" * 16}, 0)


def test_alert_dedupes_by_key_and_respects_the_run_cap(monkeypatch):
    calls = []

    def fake_gh(*args, body=None):
        calls.append((args[0], body))
        if "issues?state=all" in args[0]:
            row = {"c": "2026-01-01T00:00:00Z", "b": "x\n<!-- harness-key: " + "a" * 16 + " -->"}
            return issue_lines(row)
        return ""

    monkeypatch.setattr(hw.hw, "_gh", fake_gh)
    items = [
        {
            "key": k * 16,
            "title": "t",
            "url": "https://a.example/" + k,
            "source": "s",
            "published": "",
        }
        for k in "abcd"
    ]
    assert hw.alert(items, "o/r", limit=2) == 2  # "a" is already an issue; "b" and "c" open
    opened = [b for path, b in calls if path == "repos/o/r/issues"]
    assert [hw.KEY_RE.findall(b["body"]) for b in opened] == [["b" * 16], ["c" * 16]]
    assert all(b["labels"] == [hw.LABEL] for b in opened)
    assert hw.alert([], "o/r", limit=2) == 0


def test_a_daily_ceiling_stops_a_flood(monkeypatch):
    recent = c.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    posted = []

    def fake_gh(*args, body=None):
        if "issues?state=all" in args[0]:
            return issue_lines(
                *[{"c": recent, "b": f"<!-- harness-key: {i:016x} -->"} for i in range(8)]
            )
        if args[0] == "repos/o/r/issues":
            posted.append(body)
        return ""

    monkeypatch.setattr(hw.hw, "_gh", fake_gh)
    items = [
        {
            "key": f"{i + 100:016x}",
            "title": "t",
            "url": f"https://a.example/{i}",
            "source": "s",
            "published": "",
        }
        for i in range(5)
    ]
    assert hw.alert(items, "o/r", limit=5, daily=10) == 2  # 8 opened in the last day, ceiling 10
    assert len(posted) == 2


def test_the_job_fails_loudly_when_no_source_answers_or_none_resolves(monkeypatch):
    monkeypatch.setattr(hw, "watch_sources", lambda conf: [{"id": "x"}])
    monkeypatch.setattr(hw.hw, "fetch", lambda sources, days: ([], 0))
    assert hw.main([]) == 1
    monkeypatch.setattr(hw, "watch_sources", lambda conf: [])  # ids configured, none active
    assert hw.main([]) == 1


def test_a_zero_cap_switches_the_watch_off(monkeypatch):
    real = c.load_config()
    off = c.Config(**{**real.__dict__, "limits": {**real.limits, "harness_watch_max": 0}})
    monkeypatch.setattr(hw.c, "load_config", lambda: off)
    monkeypatch.setattr(hw, "watch_sources", lambda conf: [{"id": "x"}])

    def boom(*a):
        raise AssertionError("fetched")

    monkeypatch.setattr(hw.hw, "fetch", boom)
    assert hw.main([]) == 0


# --- missed lab posts (Rohan, 2026-12-26: "never miss them") ------------------------
def _lab_feed(monkeypatch, *days_ago):
    """One OpenAI feed listing a Research post per age; no sitemap sources."""
    source = {"id": "rss:o", "name": "OpenAI Blog", "type": "rss", "rank": 60.0,
              "handle": "https://openai.com/blog/rss.xml"}  # fmt: skip
    monkeypatch.setattr(sr, "load_sources", lambda *a, **k: [source])
    entries = [
        {"link": f"https://openai.com/index/p{d}", "title": f"Post {d}", "summary": "",
         "published": (c.utcnow() - timedelta(days=d)).strftime("%a, %d %b %Y %H:%M:%S GMT"),
         "tags": [{"term": "Research"}]}
        for d in days_ago
    ]  # fmt: skip
    monkeypatch.setattr(hw.agg, "parse_feed", lambda url: SimpleNamespace(entries=entries))


def test_a_lab_post_still_not_held_after_two_days_is_missed(monkeypatch):
    _lab_feed(monkeypatch, 0, 4, 40)  # today's waits for the scan; the oldest is out of reach
    missed, listings = LAB_CANDIDATES(c.load_config(), set())
    assert listings == 1 and [x["title"] for x in missed] == ["Post 4"]
    items = hw.detect(missed, conf(3, 0, **LIMITS), set())  # its title names no harness term
    assert [x["missed"] for x in items] == [True]
    assert "has not picked up" in hw.issue_body(items[0])
    held = {c.normalize_url("https://openai.com/index/p4")}
    assert LAB_CANDIDATES(c.load_config(), held)[0] == []


def test_a_missed_lab_post_goes_ahead_of_a_harness_post():
    old = cand("Quiet title", "https://openai.com/index/q", published="2026-12-01", radar="lab")
    new = cand("Claude Code tips", "https://a.example/4")
    items = hw.detect([new, old], conf(3, 0, **LIMITS), set())
    assert [x["url"] for x in items] == ["https://openai.com/index/q", "https://a.example/4"]


def test_a_post_the_story_ledger_holds_is_not_missed(monkeypatch):
    url = "https://openai.com/index/held"
    ledger = {"stories": {"s": {"sources": [{"url": url}]}}}
    monkeypatch.setattr(hw.sb.sl, "load_ledger", lambda: ledger)
    assert c.normalize_url(url) in hw.held_urls()


def test_both_first_tier_labs_have_their_listings_active():
    urls = {str(s.get("url") or s.get("handle")) for s in hw.lab_sources(c.load_config())}
    for want in (
        "www.anthropic.com/news",
        "www.anthropic.com/research",
        "alignment.anthropic.com",
        "openai.com/",
    ):
        assert any(want in u for u in urls), want


def _main_with_a_missed_post(monkeypatch, lab):
    monkeypatch.setattr(hw, "watch_sources", lambda conf: [{"id": "x"}])
    feed = cand("Claude Code tips", "https://a.example/4")
    monkeypatch.setattr(hw.hw, "fetch", lambda sources, days: ([feed], 1))
    monkeypatch.setattr(hw, "held_urls", lambda: set())
    monkeypatch.setattr(hw, "lab_candidates", lab)
    return hw.main([])


def test_main_reports_a_missed_lab_post(monkeypatch, capsys):
    post = cand("Quiet title", "https://openai.com/index/q", radar="lab")
    assert _main_with_a_missed_post(monkeypatch, lambda conf, held: ([post], 4)) == 0
    assert "HARNESS: Quiet title" in capsys.readouterr().out


def test_a_broken_lab_check_never_stops_the_harness_watch(monkeypatch, capsys):
    def broken(conf, held):
        raise ValueError("bad page")

    assert _main_with_a_missed_post(monkeypatch, broken) == 0
    out = capsys.readouterr().out
    assert "::warning::" in out and "HARNESS: Claude Code tips" in out


def test_missed_posts_have_their_own_key_and_their_own_cap(monkeypatch):
    url = "https://openai.com/index/claude-code-study"
    day0 = hw.detect([cand("Claude Code study", url)], conf(3, 0, **LIMITS), set())
    late = hw.detect([cand("Claude Code study", url, radar="lab")], conf(3, 0, **LIMITS), set())
    assert day0[0]["key"] != late[0]["key"]  # the day-0 issue does not silence the second
    posted = []

    def gh(path, *args, body=None):
        if path.endswith("/issues"):
            posted.append(body["title"])

    monkeypatch.setattr(hw.hw, "_gh", gh)
    monkeypatch.setattr(hw, "known_keys", lambda repo: (set(), 0))
    rows = [cand(f"Study {i}", f"https://openai.com/index/{i}", radar="lab") for i in range(4)]
    items = hw.detect([*rows, cand("Claude Code tips", "https://a.example/4")],
                      conf(3, 0, **LIMITS), set())  # fmt: skip
    assert hw.alert(items, "o/r", limit=5, daily=10, missed_max=2) == 3
    assert [t.split(":")[0] for t in posted] == ["Missed lab post"] * 2 + ["Harness"]


def test_every_configured_watch_source_is_an_active_registered_feed():
    real = c.load_config().limits
    wanted = real["harness_watch_sources"]
    active = {s["id"]: s for s in sr.load_sources() if s.get("active", True) is not False}
    assert wanted and not [i for i in wanted if i not in active]
    assert all(active[i]["type"] in ("rss", "blog", "newsletter") for i in wanted)
    assert 0 < real["harness_watch_max"] <= 10 and 1 <= real["harness_watch_days"] <= 7
    assert real["harness_watch_max"] <= real["harness_watch_daily_max"] <= 40


def test_the_workflow_can_only_read_the_repo_and_write_issues():
    path = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "harness-watch.yml"
    flow = yaml.safe_load(path.read_text())
    assert flow["permissions"] == {"contents": "read", "issues": "write"}
    triggers = flow.get(True) or flow.get("on")  # YAML 1.1 reads a bare `on` as True
    assert set(triggers) == {"schedule", "workflow_dispatch"}
    text = path.read_text()
    assert "secrets.GITHUB_TOKEN" in text and text.count("secrets.") == 1
    assert "persist-credentials: false" in text

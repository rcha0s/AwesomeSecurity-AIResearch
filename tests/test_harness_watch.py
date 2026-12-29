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
from conftest import make_entry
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


# --- every issue gets an outcome (Rohan, 2026-12-28) --------------------------------
def issue(n, url="https://a.example/post", days_old=1, by=hw.hw.BOT, prefix="Harness: ", **over):
    item = {"key": "0" * 16, "title": "Agent loops", "url": url, "source": "Example",
            "published": "2026-12-20", "missed": False, "space": False, **over}  # fmt: skip
    created = (c.utcnow() - timedelta(days=days_old)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"n": n, "title": f"{prefix}{item['title']}", "created": created, "by": by, "body": hw.issue_body(item)}  # fmt: skip


def gh_with(monkeypatch, rows, fail=()):
    calls = []

    def fake(path, *args, body=None):
        calls.append((path, body))
        if "issues?state=open" in path:
            return "\n".join(json.dumps(r) for r in rows)
        if path in fail:
            raise RuntimeError("refused")
        return "{}"

    monkeypatch.setattr(hw.hw, "_gh", fake)
    return calls


def test_only_issues_the_bot_opened_are_ever_read(monkeypatch):
    gh_with(monkeypatch, [issue(7), issue(3), issue(5, by="stranger"), issue(6, by="rcha0s")])
    assert [r["n"] for r in hw.hw.bot_issues("o/r", hw.LABEL)] == [3, 7]


def test_an_issue_is_settled_by_the_pipeline_or_by_age_and_otherwise_stays_open():
    held = {hw.ident("https://a.example/held"): "In the pipeline as: X."}
    rows = [
        issue(1, "https://www.a.example/held/?utm=1"),
        issue(2, "https://a.example/new", days_old=2),
        issue(3, "https://a.example/old", days_old=7),
        {**issue(4), "created": "not a date"},
        {**issue(5, "https://a.example/held"), "body": "- Link: https://a.example/held"},
    ]
    got = {n: done for n, done, _ in hw.settled(rows, held, 6)}
    assert got == {1: True, 3: False, 5: True}


def test_where_a_held_link_ended_up_is_said_plainly(sandbox, monkeypatch):
    pool = c.load_pool("ai-research")
    pool["entries"] = [make_entry(source_url="https://a.example/p", article_url="https://a.example/p", title="Hi @bob", needs_review=True)]  # fmt: skip
    c.save_pool("ai-research", pool)
    monkeypatch.setattr(hw, "held_urls", lambda: {"https://a.example/p", "https://a.example/story"})
    where = hw.held_where()
    assert "REVIEW.md" in where["https://a.example/p"]
    assert "@bob" not in where["https://a.example/p"]  # a public comment never mentions anyone
    assert "a story it already covers" in where["https://a.example/story"]
    # A lab post waits in needs_review and is shown in the news lane all the same.
    monkeypatch.setattr(c, "is_shown", lambda *a: True)
    assert "REVIEW.md" not in hw.held_where()["https://a.example/p"]


def test_closing_says_why_and_one_refusal_does_not_stop_the_rest(monkeypatch, capsys):
    calls = gh_with(monkeypatch, [], fail=("repos/o/r/issues/1",))
    assert hw.hw.close_issues("o/r", [(1, True, "a"), (2, False, "b")]) == 1
    assert "::warning::" in capsys.readouterr().out
    assert ("repos/o/r/issues/2", {"state": "closed", "state_reason": "not_planned"}) in calls
    assert ("repos/o/r/issues/2/comments", {"body": "b"}) in calls
    assert not any(p == "repos/o/r/issues/1/comments" for p, _ in calls)
    calls.clear()
    assert hw.hw.close_issues("o/r", [(2, False, "b")], dry_run=True) == 0 and calls == []
    many = [(n, True, "x") for n in range(1, 200)]
    assert hw.hw.close_issues("o/r", many) <= hw.hw.RESOLVE_MAX


def test_stage_adds_an_open_issues_link_and_tags_one_already_staged(sandbox):
    c.save_candidates([{**cand("Agent loops, from the feed", "https://a.example/feed"), "id": "f"}])
    rows = [
        issue(11, "https://a.example/feed", title="From the feed"),
        issue(12, "https://github.com/o/tool", title="A brand new tool"),
        issue(13, "https://a.example/held", title="Held already"),
        issue(14, "https://a.example/expired", title="Too old to stage", days_old=9),
        {**issue(15), "body": "- Link: <https://good.example@evil.example/x>"},
    ]
    held = {hw.ident("https://a.example/held"): "x"}
    assert hw.stage(rows, held, 6) == (1, 1)
    staged = {x["source_url"]: x for x in c.load_candidates()}
    assert set(staged) == {"https://a.example/feed", "https://github.com/o/tool"}
    assert staged["https://a.example/feed"]["watch_issue"] == 11
    new = staged["https://github.com/o/tool"]
    assert new["watch_issue"] == 12 and new["title"] == "A brand new tool"
    assert new["guess_topic"] and new["guess_domain"] and new["published"] == "2026-12-20"
    assert hw.stage(rows, held, 6) == (0, 2)  # asking twice adds nothing


def test_an_alert_run_closes_settled_issues_even_when_every_feed_is_down(monkeypatch):
    calls = gh_with(monkeypatch, [issue(3, days_old=30)])
    monkeypatch.setattr(hw, "held_where", dict)
    monkeypatch.setattr(hw, "watch_sources", lambda conf: [{"id": "x"}])
    monkeypatch.setattr(hw.hw, "fetch", lambda sources, days: ([], 0))
    assert hw.main(["--alert", "--repo", "o/r"]) == 1
    assert "repos/o/r/issues/3" in [p for p, _ in calls]
    monkeypatch.delenv("GITHUB_REPOSITORY", raising=False)  # set on GitHub
    assert hw.main(["--resolve"]) == 2  # no repo: nothing is guessed


def test_a_missed_lab_post_never_closes_by_age():
    """Rohan, 2026-12-26: "never miss them"."""
    late = {**issue(1, "https://openai.com/index/x", days_old=40), "title": "Missed lab post: X"}
    assert hw.settled([late], {}, 6) == []
    held = {hw.ident("https://openai.com/index/x"): "In the pipeline as: X."}
    assert [n for n, *_ in hw.settled([late], held, 6)] == [1]
    assert "/add-resource" in hw._next_step({"missed": True})


def test_a_post_too_old_for_the_scan_to_read_is_not_staged(sandbox, monkeypatch):
    old = (c.utcnow() - timedelta(days=10)).strftime("%Y-%m-%d")

    def dated(n, url):
        row = issue(n, url)
        return {**row, "body": hw.SOURCE_LINE.sub(f"- Source: S, {old}\n- Link: ", row["body"])}

    rows = [dated(1, "https://a.example/post"), dated(2, "https://github.com/o/tool"), dated(3, "https://github.blog/x"), dated(4, "https://huggingface.co/blog/x")]  # fmt: skip
    assert hw.stage(rows, {}, 6) == (1, 0)
    assert [x["source_url"] for x in c.load_candidates()] == ["https://github.com/o/tool"]


def test_a_title_cannot_pose_as_the_source_line():
    row = issue(1, "https://a.example/p", title="Source: Fake, 2026-12-28")
    source = hw.SOURCE_LINE.search(row["body"])
    assert source.group(1) != "Fake"


def test_a_resolver_crash_never_stops_the_watch(monkeypatch):
    monkeypatch.setattr(hw, "issue_command", lambda *a: {}["x"])
    asked = []
    monkeypatch.setattr(hw, "watch_sources", lambda conf: asked.append(1) or [])
    hw.main(["--alert", "--repo", "o/r"])
    assert asked

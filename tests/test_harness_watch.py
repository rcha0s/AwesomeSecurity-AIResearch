"""The between-scan harness watch (scripts/harness_watch.py, .github/workflows/harness-watch.yml).

Rohan, 2026-12-07: building and tuning your own harness from the labs' latest research is one
of the main things the pipeline must catch early, so a new post opens an issue within hours
instead of waiting for the daily scan."""

from __future__ import annotations

from pathlib import Path

import common as c
import harness_watch as hw
import sources_registry as sr
import yaml
from test_news_tier import conf

TERMS = ["harness engineering", "claude code"]
LIMITS = {
    "batch_eff_max": 6,
    "batch_eff_terms": TERMS,
    "batch_lab_hosts": ["anthropic.com"],
    "batch_story_min_rank": 55,
}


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
        cand("Harness engineering notes from a small blog", "https://b.example/2", rank=10.0),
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


def test_a_lab_host_post_needs_no_rank():
    cfg = conf(3, 0, **LIMITS)
    lab = cand("Harness engineering at scale", "https://www.anthropic.com/research/x", rank=5.0)
    assert [x["url"] for x in hw.detect([lab], cfg, set())] == [lab["source_url"]]


def test_the_issue_is_inert_plain_text_with_one_key():
    item = {
        "key": "0123456789abcdef",
        "title": hw.hw.plain("<img src=x> [t](https://e.example) @rcha0s"),
        "url": "https://a.example/1",
        "source": "S",
        "published": "2026-12-07",
    }
    body = hw.issue_body(item)
    assert "<img" not in item["title"] and "@​" in item["title"]
    assert hw.KEY_RE.findall(body) == ["0123456789abcdef"]


def test_alert_opens_one_issue_per_new_key_and_respects_the_cap(monkeypatch):
    calls = []

    def fake_gh(*args, body=None):
        calls.append((args[0], body))
        return (
            "" if "issues?state=all" not in args[0] else '"<!-- harness-key: aaaaaaaaaaaaaaaa -->"'
        )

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
    assert [b["labels"] for b in opened] == [[hw.LABEL], [hw.LABEL]]
    assert hw.alert([], "o/r", limit=2) == 0


def test_the_job_fails_loudly_when_no_source_answers(monkeypatch):
    monkeypatch.setattr(hw, "watch_sources", lambda conf: [{"id": "x"}])
    monkeypatch.setattr(hw.hw, "fetch", lambda sources, days: ([], 0))
    assert hw.main([]) == 1
    monkeypatch.setattr(hw, "watch_sources", lambda conf: [])
    assert hw.main([]) == 0


def test_every_configured_watch_source_is_an_active_registered_feed():
    real = c.load_config().limits
    wanted = real["harness_watch_sources"]
    active = {s["id"]: s for s in sr.load_sources() if s.get("active", True) is not False}
    assert wanted and not [i for i in wanted if i not in active]
    assert all(active[i]["type"] in ("rss", "blog", "newsletter") for i in wanted)
    assert 0 < real["harness_watch_max"] <= 10 and 1 <= real["harness_watch_days"] <= 7


def test_the_workflow_can_only_read_the_repo_and_write_issues():
    path = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "harness-watch.yml"
    flow = yaml.safe_load(path.read_text())
    assert flow["permissions"] == {"contents": "read", "issues": "write"}
    triggers = flow.get(True) or flow.get("on")  # YAML 1.1 reads a bare `on` as True
    assert set(triggers) == {"schedule", "workflow_dispatch"}
    text = path.read_text()
    assert "secrets.GITHUB_TOKEN" in text and text.count("secrets.") == 1

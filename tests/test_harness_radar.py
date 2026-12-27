"""The two watch sources that are not feeds (scripts/harness_watch.py, 2026-12-08): Hacker News
stories and new repos of the lab GitHub organizations.

Rohan, 2026-12-08: "we need some mechanism to catch these stories early". openai/mcpfs was
created 2026-12-01 and no feed carried it; harness posts reach Hacker News the day they are
published."""

from __future__ import annotations

import json
from pathlib import Path

import common as c
import harness_watch as hw
import pytest
import yaml
from test_harness_watch import cand
from test_news_tier import conf


@pytest.fixture(autouse=True)
def no_lab_listings(monkeypatch):
    """main() also reads the labs' own listings (tests/test_harness_watch.py): keep these
    tests off the network."""
    monkeypatch.setattr(hw, "lab_candidates", lambda conf, held: ([], 0))


class Resp:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


def today():
    return c.utcnow().strftime("%Y-%m-%d")


def hn_conf(**over):
    return conf(
        3,
        0,
        harness_watch_hn_terms=["agent harness"],
        harness_watch_hn_min_points=40,
        **over,
    )


def test_hn_keeps_a_story_that_names_the_term_in_its_title_and_links_out(monkeypatch):
    seen = []

    def fake_get(url, params=None, **kw):
        seen.append((url, params))
        return Resp(
            {
                "hits": [
                    {
                        "title": "A Visual Guide to Agent Harnesses",
                        "url": "https://a.example/g",
                        "points": 120,
                        "created_at": "2026-12-07T10:00:00Z",
                    },
                    {
                        "title": "Show HN: my tool",
                        "url": "https://a.example/t",
                        "points": 90,
                        "created_at": "2026-12-07T10:00:00Z",
                    },  # the term is not in the title
                    {
                        "title": "Agent harness question",
                        "url": "",
                        "points": 90,
                        "created_at": "2026-12-07T10:00:00Z",
                    },  # Ask HN: nothing to link
                    {
                        "title": "Agent harness, no points",
                        "url": "https://a.example/n",
                        "points": None,
                        "created_at": "2026-12-07T10:00:00Z",
                    },
                    "not a hit",
                ]
            }
        )

    monkeypatch.setattr(hw.requests, "get", fake_get)
    got, answered = hw.hn_candidates(hn_conf(), 3)
    assert answered == 1
    assert [x["source_url"] for x in got] == ["https://a.example/g"]
    assert got[0]["radar"] == "hn" and got[0]["source_name"] == "Hacker News, 120 points"
    url, params = seen[0]
    assert url == hw.HN_URL and params["query"] == "agent harness" and params["tags"] == "story"
    assert "points>=40" in params["numericFilters"] and "created_at_i>=" in params["numericFilters"]


def test_a_failed_hn_search_is_skipped_not_fatal(monkeypatch):
    def boom(*a, **k):
        raise OSError("down")

    monkeypatch.setattr(hw.requests, "get", boom)
    assert hw.hn_candidates(hn_conf(), 3) == ([], 0)


def repo_line(**over):
    row = {"n": "mcpfs", "d": "MCP Filesystem Tools", "c": today() + "T00:00:00Z", "s": 3000,
           "f": False, "a": False}  # fmt: skip
    return json.dumps({**row, **over})


def repo_conf(orgs):
    return conf(
        3,
        0,
        harness_watch_orgs=orgs,
        harness_watch_repo_terms=["mcp", "agent"],
        harness_watch_repo_min_stars=50,
        harness_watch_repo_days=10,
    )


def test_a_young_starred_agent_repo_of_a_lab_org_is_found(monkeypatch):
    calls = []
    lines = [
        repo_line(),
        repo_line(n="old", c="2020-01-01T00:00:00Z"),
        repo_line(n="quiet", s=3),
        repo_line(n="forked", f=True),
        repo_line(n="archived", a=True),
        repo_line(n="unrelated", d="A php checker"),
        repo_line(n="bad name!"),
        "not json",
    ]

    def fake_gh(*args, body=None):
        calls.append(args[0])
        return "\n".join(lines)

    monkeypatch.setattr(hw.hw, "_gh", fake_gh)
    got, answered = hw.repo_candidates(repo_conf(["openai", "../evil", "a b"]))
    assert answered == 1 and len(calls) == 1  # the two malformed logins never reach gh
    assert calls[0].startswith("orgs/openai/repos?sort=created")
    assert [x["source_url"] for x in got] == ["https://github.com/openai/mcpfs"]
    assert got[0]["title"] == "openai/mcpfs: MCP Filesystem Tools" and got[0]["radar"] == "org"


def test_a_failed_org_is_skipped_and_the_rest_still_answer(monkeypatch):
    def fake_gh(*args, body=None):
        if "orgs/down/" in args[0]:
            raise RuntimeError("gh api failed")
        return repo_line()

    monkeypatch.setattr(hw.hw, "_gh", fake_gh)
    got, answered = hw.repo_candidates(repo_conf(["down", "openai"]))
    assert answered == 1 and len(got) == 1


def test_radar_items_reach_the_alert_but_a_feed_item_cannot_borrow_the_flag(monkeypatch, capsys):
    cfg = hn_conf()
    gh = cand("Agent harness repo", "https://github.com/o/r", radar="org")
    assert [x["url"] for x in hw.detect([gh], cfg, set())] == ["https://github.com/o/r"]
    # A copy from a feed is dropped as GitHub, whatever its title says...
    assert hw.detect([cand("Claude Code tips", "https://github.com/o/r")], cfg, set()) == []
    # ...and main() strips a `radar` key a feed copy arrived with.
    forged = cand("Claude Code tips", "https://github.com/o/forged", radar="org")
    monkeypatch.setattr(hw.hw, "fetch", lambda sources, days: ([forged], 1))
    monkeypatch.setattr(hw, "hn_candidates", lambda conf, days: ([], 1))
    monkeypatch.setattr(hw, "repo_candidates", lambda conf: ([], 1))
    monkeypatch.setattr(hw, "held_urls", lambda: set())
    assert hw.main([]) == 0
    out = capsys.readouterr().out
    # Opus: "forged" was only in the URL, which main() never prints, so this once could not
    # fail. Without the pop the item passes detect() ("claude code" is a term) and prints.
    assert "0 new post(s)" in out and "HARNESS:" not in out


def run_main(monkeypatch, feeds, hn, repos):
    monkeypatch.setattr(hw.hw, "fetch", lambda sources, days: feeds)
    monkeypatch.setattr(hw, "hn_candidates", lambda conf, days: hn)
    monkeypatch.setattr(hw, "repo_candidates", lambda conf: repos)
    monkeypatch.setattr(hw, "held_urls", lambda: set())
    return hw.main([])


def test_a_dead_feed_lane_fails_even_when_the_radar_lanes_answer(monkeypatch, capsys):
    assert run_main(monkeypatch, ([], 0), ([], 1), ([], 1)) == 1
    assert "failing" in capsys.readouterr().out


def test_a_dead_radar_lane_is_flagged_not_hidden(monkeypatch, capsys):
    assert run_main(monkeypatch, ([], 1), ([], 0), ([], 0)) == 0
    out = capsys.readouterr().out
    assert "::warning::" in out and "Hacker News" in out and "GitHub organizations" in out


def test_text_from_hn_and_repos_is_inert_in_a_public_issue():
    """Opus (verified through GitHub's markdown API): `&commat;octocat` rendered as a live
    @mention, and bare URLs, `www.` and `GH-1` became links and cross-references."""
    bad = "x &commat;octocat &num;1 &#64;y @z https://phish.example/a www.phish.example GH-1 PR-2"
    out = hw.inert(bad + "‮​\x9b\x7f")
    assert "&" not in out and "@" not in out.replace("@​", "")
    assert "://" not in out and "www." not in out.lower() and "GH-1" not in out
    assert not any(ch in out for ch in "‮\x9b\x7f") and "@​" in out


def test_links_with_userinfo_hidden_characters_or_backslashes_are_refused():
    assert hw.link_ok("https://a.example/post")
    for bad in (
        "https://github.com@evil.example/x",
        "https://a.example/‮exe.txt",
        "https://a.example/a\\b",
        "https://a.example/\x1b[31m",
        "http://a.example/x",
    ):
        assert not hw.link_ok(bad), bad
    body = hw.issue_body(
        {
            "title": "t",
            "url": "https://a.example/p",
            "source": "s",
            "published": "",
            "key": "a" * 16,
        }
    )
    assert "- Link: <https://a.example/p>" in body


def test_one_post_has_one_identity_across_www_and_github_subpaths():
    assert hw.key_for("https://www.lab.example/post/") == hw.key_for("https://lab.example/post")
    assert hw.key_for("https://github.com/openai/mcpfs/tree/main") == hw.key_for(
        "https://github.com/openai/mcpfs"
    )
    assert hw.key_for("https://github.com/a/b") != hw.key_for("https://github.com/a/c")
    # The keys of the issues already open must not change (#258).
    url = "https://blog.github.com/ai-and-ml/copilot-fusion-1-among-coding-agents-at-one-third-the-cost/"
    assert hw.key_for(url) == "f58d010746dbdb64"
    got = hw.detect(
        [cand("Agent harness", "https://github.com/o/r/tree/main", radar="hn")],
        hn_conf(),
        {c.normalize_url("https://github.com/o/r")},
    )
    assert got == []


def test_a_feed_item_ranks_ahead_of_a_newer_radar_item():
    cfg = hn_conf(batch_eff_terms=["claude code"])
    items = hw.detect(
        [
            cand("Claude Code from HN", "https://a.example/hn", published="2026-12-08", radar="hn"),
            cand("Claude Code from a feed", "https://a.example/feed", published="2026-12-06"),
        ],
        cfg,
        set(),
    )
    assert [x["url"] for x in items] == ["https://a.example/feed", "https://a.example/hn"]


def test_one_rejected_issue_does_not_block_the_ones_behind_it(monkeypatch):
    posted = []

    def fake_gh(*args, body=None):
        if args[0] == "repos/o/r/issues":
            if body["title"].endswith("bad"):
                raise RuntimeError("422 rejected")
            posted.append(body["title"])
        return ""

    monkeypatch.setattr(hw.hw, "_gh", fake_gh)
    items = [
        {"key": k * 16, "title": t, "url": "https://a.example/" + k, "source": "s",
         "published": "", "radar": False}
        for k, t in (("a", "bad"), ("b", "good"))
    ]  # fmt: skip
    try:
        hw.alert(items, "o/r", limit=5)
        raise AssertionError("a failed issue must turn the run red")
    except RuntimeError as exc:
        assert "1 issue(s) could not be opened (1 were)" in str(exc)
    assert posted == ["Harness: good"]


def test_phrase_terms_need_their_words_in_order_and_see_snake_case():
    term = hw._term_in
    assert term("a visual guide to agent harnesses", "agent harness")
    assert term("agent-harness kit", "agent harness") and term("agent harness kit", "agent harness")
    assert not term("harness for agents", "agent harness")
    assert not term("show hn: a codec written with claude", "claude code")
    assert not term("engineering a better context menu", "context engineering")
    assert term("awesome llm", "llm") and not term("fullmatch", "llm")


def test_a_machine_without_gh_skips_the_org_lane(monkeypatch):
    def no_gh(*a, **k):
        raise FileNotFoundError("gh")

    monkeypatch.setattr(hw.hw, "_gh", no_gh)
    assert hw.repo_candidates(repo_conf(["openai"])) == ([], 0)


def test_the_real_config_names_valid_orgs_and_terms():
    limits = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text())[
        "limits"
    ]
    assert limits["harness_watch_orgs"] and limits["harness_watch_hn_terms"]
    assert all(hw.ORG_RE.fullmatch(o) for o in limits["harness_watch_orgs"])
    assert all(isinstance(t, str) and t.strip() for t in limits["harness_watch_repo_terms"])
    assert int(limits["harness_watch_hn_min_points"]) > 0
    assert int(limits["harness_watch_repo_min_stars"]) > 0

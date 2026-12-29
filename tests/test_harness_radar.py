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
    monkeypatch.setattr(hw, "space_candidates", lambda conf: ([], 1))
    monkeypatch.setattr(hw, "held_urls", lambda: set())
    assert hw.main([]) == 0
    out = capsys.readouterr().out
    # Opus: "forged" was only in the URL, which main() never prints, so this once could not
    # fail. Without the pop the item passes detect() ("claude code" is a term) and prints.
    assert "0 new post(s)" in out and "HARNESS:" not in out


def run_main(monkeypatch, feeds, hn, repos, spaces=([], 1)):
    monkeypatch.setattr(hw.hw, "fetch", lambda sources, days: feeds)
    monkeypatch.setattr(hw, "hn_candidates", lambda conf, days: hn)
    monkeypatch.setattr(hw, "repo_candidates", lambda conf: repos)
    monkeypatch.setattr(hw, "space_candidates", lambda conf: spaces)
    monkeypatch.setattr(hw, "held_urls", lambda: set())
    return hw.main([])


def test_a_dead_feed_lane_fails_even_when_the_radar_lanes_answer(monkeypatch, capsys):
    assert run_main(monkeypatch, ([], 0), ([], 1), ([], 1)) == 1
    assert "failing" in capsys.readouterr().out


def test_a_dead_radar_lane_is_flagged_not_hidden(monkeypatch, capsys):
    assert run_main(monkeypatch, ([], 1), ([], 0), ([], 0), ([], 0)) == 0
    out = capsys.readouterr().out
    assert "::warning::" in out and "Hacker News" in out and "GitHub organizations" in out
    assert "Hugging Face Spaces" in out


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


# ---- new Hugging Face Spaces (Rohan, 2026-12-23): harness-hub/harness-leaderboard, a Space that
# ranks coding agent harnesses, was found by hand; huggingface.co/blog is the only HF feed. ----


def space_row(sid="acme/harness-kit", **over):
    row = {
        "id": sid,
        "author": str(sid).split("/")[0],
        "createdAt": today() + "T08:00:00.000Z",
        "lastModified": today() + "T09:00:00.000Z",
        "likes": 9,
        "private": False,
        "sdk": "gradio",
        "cardData": {"short_description": "Compare agent setups"},
    }
    return {**row, **over}


def space_conf(**over):
    return conf(
        3,
        0,
        **{
            "harness_watch_space_terms": ["harness", "agent harness", "coding agent", "swarm"],
            "harness_watch_space_days": 10,
            "harness_watch_space_min_likes": 5,
            "harness_watch_space_limit": 50,
            "harness_watch_space_orgs": ["harness-hub"],
            "harness_watch_space_lab_orgs": ["huggingface"],
            **over,
        },
    )


def serve_spaces(monkeypatch, rows):
    calls = []

    def fake_get(url, params=None, **kw):
        calls.append((url, params, kw))
        return Resp(rows)

    monkeypatch.setattr(hw.requests, "get", fake_get)
    return calls


def test_a_new_harness_space_is_found_and_asked_for_the_documented_way(monkeypatch):
    rows = [
        space_row("harness-hub/harness-leaderboard", likes=12,
                  cardData={"short_description": "Ranks coding agent harnesses"}),
        space_row("acme/tool", cardData={"short_description": "A swarm of coding agents"}),
        space_row("acme/photo-editor", likes=500),  # no term
    ]  # fmt: skip
    calls = serve_spaces(monkeypatch, rows)
    got, answered = hw.space_candidates(space_conf())
    assert answered == len(calls) == 4 + 1 + 1  # four terms, harness-hub, huggingface
    url, params, kw = calls[0]
    assert url == "https://huggingface.co/api/spaces" and kw["timeout"] == 30
    assert params == {"search": "harness", "sort": "createdAt", "direction": -1, "limit": 50,
                      "full": "true"}  # fmt: skip
    assert [p.get("author") for _, p, _ in calls[4:]] == ["harness-hub", "huggingface"]
    assert [x["source_url"] for x in got] == [  # six answers, one entry each
        "https://huggingface.co/spaces/harness-hub/harness-leaderboard",
        "https://huggingface.co/spaces/acme/tool",
    ]
    first = got[0]
    assert first["radar"] == "space" and first["published"] == today()
    assert first["title"] == "harness-hub/harness-leaderboard: Ranks coding agent harnesses"
    assert first["source_name"] == "Hugging Face Space, 12 likes"
    item = hw.detect(got, space_conf(), set())  # a radar item needs no batch_eff_terms phrase
    assert [x["url"] for x in item] == [x["source_url"] for x in got]


def test_a_real_hub_row_is_read_by_its_card_title(monkeypatch):
    """Rows as the live API returned them on 2026-12-26 (file lists cut; dates and likes set):
    no short_description, no gated or disabled key, and the useful words are in the title."""
    rows = [
        {
            "_id": "6b2d378bd9826b02a56bcac6",
            "id": "AlElG/harness-recovery-explorer",
            "author": "AlElG",
            "cardData": {
                "title": "Retry or switch across 25 harnesses",
                "sdk": "static",
                "app_file": "index.html",
                "license": "apache-2.0",
                "datasets": ["AlElG/harness-recovery-analysis"],
            },
            "lastModified": today() + "T15:17:32.000Z",
            "likes": 5,
            "private": False,
            "sha": "e33cfe6da21c12bc8467b26fbc9cffe00eccddff",
            "subdomain": "alelg-harness-recovery-explorer",
            "sdk": "static",
            "tags": ["static", "region:us"],
            "createdAt": today() + "T15:17:31.000Z",
            "siblings": [{"rfilename": "README.md"}, {"rfilename": "index.html"}],
        }
    ]
    rows.append({**rows[0], "id": "AlElG/explorer"})  # the title alone names the term
    rows.append({**rows[0], "id": "AlElG/harness-new", "likes": 0})  # not liked yet
    rows.append({**rows[0], "id": "AlElG/harness-list-title", "cardData": {"title": ["x"]}})
    serve_spaces(monkeypatch, rows)
    got, _ = hw.space_candidates(space_conf())
    assert [x["title"] for x in got] == [
        "AlElG/harness-recovery-explorer: Retry or switch across 25 harnesses",
        "AlElG/explorer: Retry or switch across 25 harnesses",
        "AlElG/harness-list-title",
    ]


def test_a_space_alert_says_what_happens_to_it_next(monkeypatch):
    serve_spaces(monkeypatch, [space_row()])
    got, _ = hw.space_candidates(space_conf())
    body = hw.issue_body(hw.detect(got, space_conf(), set())[0])
    # True since 2026-12-28: the scan stages every open issue's link, a Space's included.
    assert "next daily scan reads and judges it" in body and "data/resources.json" in body


def test_a_space_reaches_the_alert_after_lab_and_feed_items(monkeypatch, capsys):
    """Through main(): the lane is wired in, ranks last, and an odd title cannot stop the watch."""
    space = space_row("acme/harness-kit", cardData={"title": "Broken \ud83d title"})
    serve_spaces(monkeypatch, [space])
    spaces = hw.space_candidates(space_conf())
    feed = cand("Harness engineering notes", "https://example.com/feed", published="2026-01-01")
    lab = {**cand("Lab post", "https://openai.com/index/x"), "radar": "lab"}
    lab["published"] = "2026-01-01"
    monkeypatch.setattr(hw, "lab_candidates", lambda conf, held: ([lab], 1))
    assert run_main(monkeypatch, ([feed], 1), ([], 1), ([], 1), spaces) == 0
    lines = [x for x in capsys.readouterr().out.splitlines() if x.startswith("HARNESS:")]
    assert [x.split(" ")[1] for x in lines] == ["Lab", "Harness", "acme/harness-kit:"]
    "\n".join(lines).encode("utf-8")


def test_a_bad_resources_file_does_not_stop_the_watch(monkeypatch, capsys):
    def broken():
        raise ValueError("resources.json: unreadable")

    monkeypatch.setattr(hw.streams, "load_resources", broken)
    assert isinstance(hw.held_urls(), set)
    assert "::warning::" in capsys.readouterr().out


def test_a_standing_resource_is_already_held():
    """The Harness Leaderboard is on the site for good, so the watch never alerts on it."""
    link = "https://huggingface.co/spaces/harness-hub/harness-leaderboard"
    row = {"title": "x", "source_url": link, "source_name": "x", "radar": "space"}
    held = hw.held_urls()
    assert hw.detect([row], space_conf(), held) == []
    assert hw.detect([row], space_conf(), held - {c.normalize_url(link)})


def test_a_space_that_is_old_quiet_hidden_or_off_topic_is_dropped(monkeypatch):
    rows = [
        space_row("acme/harness-kit"),  # kept
        space_row("acme/harness-old", createdAt="2020-01-01T00:00:00.000Z"),
        space_row("acme/harness-nodate", createdAt=None),
        space_row("acme/harness-junk", createdAt="yesterday"),
        space_row("acme/harness-quiet", likes=1),
        space_row("acme/harness-bool", likes=True),  # a bool is not a like count
        space_row("acme/harness-private", private=True),
        space_row("acme/harness-disabled", disabled=True),
        space_row("acme/harness-gated", gated="auto"),
        space_row("acme/dashboard", likes=900),
        space_row("superharness/x", likes=900),  # the term must start a word
        space_row("acme/harnessing-the-power", likes=900),  # whole word: not "harnessing"
        space_row("acme/demo", likes=900, cardData={"short_description": "Harnessing LLMs"}),
        "not a row",
        None,
    ]
    serve_spaces(monkeypatch, rows)
    got, _ = hw.space_candidates(space_conf())
    assert [x["source_url"] for x in got] == ["https://huggingface.co/spaces/acme/harness-kit"]


def test_an_org_space_needs_no_likes_and_a_lab_org_space_needs_a_term(monkeypatch):
    rows = [
        space_row("harness-hub/anything", likes=0, cardData={}),
        space_row("Harness-Hub/Cased", likes=0),  # org match ignores case
        space_row("harness-hub/too-old", likes=40, createdAt="2020-01-01T00:00:00Z"),
        space_row("harness-hub/hidden", likes=40, private=True),
        space_row("huggingface/agent-harness-demo", likes=0),
        space_row("huggingface/random-demo", likes=0, cardData={}),
        space_row("someone/harness-demo", likes=4),  # below the floor, not an org of ours
    ]
    serve_spaces(monkeypatch, rows)
    got, _ = hw.space_candidates(space_conf())
    assert sorted(x["source_url"].split("/spaces/")[1] for x in got) == [
        "Harness-Hub/Cased",
        "harness-hub/anything",
        "huggingface/agent-harness-demo",
    ]


def test_a_hostile_space_id_never_reaches_a_link(monkeypatch):
    bad = [
        "a/b/../c", "a/..", "../a/b", "acme/harness\nx", "acme/harness-ok\n", "acme/har ness",
        "acme/harness@evil", "acme/harness?x=1", "acme/harness#f", "acme\\harness", "acme/harness/x",
        "https://evil.example/harness", "/harness", "acme/", "acme/" + "h" * 97, "a" * 97 + "/harness",
        "acme/harness‮", 5, None, ["a", "b"],
    ]  # fmt: skip
    rows = [space_row("acme/harness-ok")] + [
        {**space_row("acme/harness-x"), "id": sid, "url": "https://evil.example/x"} for sid in bad
    ]
    serve_spaces(monkeypatch, rows)
    got, _ = hw.space_candidates(space_conf())
    assert [x["source_url"] for x in got] == ["https://huggingface.co/spaces/acme/harness-ok"]


def test_a_space_description_is_inert_in_the_public_issue(monkeypatch):
    desc = (
        "[click](https://phish.example) @octocat &commat;rcha0s <img src=x> GH-1 www.phish.example"
    )
    serve_spaces(monkeypatch, [space_row("acme/harness-x", cardData={"short_description": desc})])
    got, _ = hw.space_candidates(space_conf())
    item = hw.detect(got, space_conf(), set())[0]
    body = hw.issue_body(item)
    assert item["url"] == "https://huggingface.co/spaces/acme/harness-x"
    for bad in ("<", "[", "&", "://", "www.", "GH-1"):
        assert bad not in item["title"], bad
    assert "@" not in item["title"].replace("@​", "")
    assert body.count("https://") == 1 and hw.KEY_RE.findall(body) == [item["key"]]


def test_forty_qualifying_spaces_open_at_most_the_run_cap(monkeypatch):
    """The first run after deploy: the window, the like floor and the caps keep a flood out."""
    serve_spaces(monkeypatch, [space_row(f"acme/harness-{i:02d}", likes=50) for i in range(40)])
    real = c.load_config()
    got, _ = hw.space_candidates(real)
    assert len(got) == 40 and len({x["source_url"] for x in got}) == 40
    items = hw.detect(got, real, set())
    posted = []

    def fake_gh(*args, body=None):
        if args[0] == "repos/o/r/issues":
            posted.append(body)
        return ""

    monkeypatch.setattr(hw.hw, "_gh", fake_gh)
    limit, daily = int(real.limits["harness_watch_max"]), int(
        real.limits["harness_watch_daily_max"]
    )
    space_max = int(real.limits["harness_watch_space_max"])
    assert hw.alert(items, "o/r", limit, daily, space_max=space_max) == space_max == len(posted)
    assert space_max < limit  # room is left for a lab or feed post


def test_the_daily_ceiling_also_stops_a_space_flood(monkeypatch):
    serve_spaces(monkeypatch, [space_row(f"acme/harness-{i:02d}", likes=50) for i in range(40)])
    items = hw.detect(hw.space_candidates(space_conf())[0], space_conf(), set())
    recent = c.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
    posted = []

    def fake_gh(*args, body=None):
        if "issues?state=all" in args[0]:
            return "\n".join(
                json.dumps({"c": recent, "b": f"<!-- harness-key: {i:016x} -->"}) for i in range(8)
            )
        if args[0] == "repos/o/r/issues":
            posted.append(body)
        return ""

    monkeypatch.setattr(hw.hw, "_gh", fake_gh)
    assert hw.alert(items, "o/r", limit=5, daily=10, space_max=5) == 2 == len(posted)


def test_the_per_search_row_limit_is_applied_even_if_the_hub_sends_more(monkeypatch):
    serve_spaces(monkeypatch, [space_row(f"acme/harness-{i:02d}") for i in range(40)])
    got, _ = hw.space_candidates(space_conf(harness_watch_space_limit=10))
    assert len(got) == 10
    calls = serve_spaces(monkeypatch, [])
    hw.space_candidates(space_conf(harness_watch_space_limit=5000))
    assert calls[0][1]["limit"] == 100  # the Hub's own ceiling


def test_a_failed_space_search_is_skipped_not_fatal(monkeypatch):
    class Boom(Resp):
        def raise_for_status(self):
            raise hw.requests.HTTPError("500 Server Error")

    def fake_get(url, params=None, **kw):
        if params.get("search") == "harness":
            raise hw.requests.Timeout("slow")
        if params.get("search") == "swarm":
            return Boom([])
        if params.get("author") == "huggingface":
            return Resp({"error": "not a list"})
        return Resp([space_row("acme/harness-kit")])

    monkeypatch.setattr(hw.requests, "get", fake_get)
    got, answered = hw.space_candidates(space_conf())
    assert answered == 3 and len(got) == 1  # two of six failed and one was not a list

    monkeypatch.setattr(hw.requests, "get", lambda url, params=None, **kw: Boom([]))
    assert hw.space_candidates(space_conf()) == ([], 0)


def test_no_terms_and_no_orgs_asks_nothing(monkeypatch):
    calls = serve_spaces(monkeypatch, [space_row()])
    assert hw.space_candidates(conf(3, 0)) == ([], 0) and calls == []
    bad = conf(3, 0, harness_watch_space_orgs=["a/b", "x y", "../z"])
    assert hw.space_candidates(bad) == ([], 0) and calls == []  # invalid org names never queried


def test_space_terms_are_whole_words_with_an_optional_plural():
    yes = ["agent-harnesses", "my_harness_kit", "the harness: a demo", "coding agents", "swarms"]
    no = ["harnessing", "superharness", "harnessed", "coding-agentic", "harness2"]
    for text in yes:
        assert any(hw._space_term_in(text, t) for t in ("harness", "coding agent", "swarm")), text
    for text in no:
        assert not any(hw._space_term_in(text, t) for t in ("harness", "coding agent")), text
    assert hw._space_term_in("x", "") is False


def test_an_orgs_only_space_lane_that_answers_nothing_is_still_flagged(monkeypatch, capsys):
    real = c.load_config()
    only_orgs = c.Config(
        **{**real.__dict__, "limits": {**real.limits, "harness_watch_space_terms": []}}
    )
    monkeypatch.setattr(hw.c, "load_config", lambda: only_orgs)
    assert run_main(monkeypatch, ([], 1), ([], 1), ([], 1), ([], 0)) == 0
    assert "Hugging Face Spaces" in capsys.readouterr().out


def test_a_feed_item_cannot_borrow_the_space_flag(monkeypatch, capsys):
    forged = cand("Holiday photo tips", "https://huggingface.co/spaces/o/forged", radar="space")
    monkeypatch.setattr(hw.hw, "fetch", lambda sources, days: ([dict(forged)], 1))
    monkeypatch.setattr(hw, "hn_candidates", lambda conf, days: ([], 1))
    monkeypatch.setattr(hw, "repo_candidates", lambda conf: ([], 1))
    monkeypatch.setattr(hw, "space_candidates", lambda conf: ([], 1))
    monkeypatch.setattr(hw, "held_urls", lambda: set())
    assert hw.main([]) == 0
    out = capsys.readouterr().out
    assert "0 new-Space" in out and "HARNESS:" not in out  # main() stripped the flag
    assert hw.detect([forged], space_conf(), set())  # a fetcher's own item keeps it


def test_the_real_config_names_valid_space_settings():
    limits = yaml.safe_load((Path(__file__).resolve().parent.parent / "config.yaml").read_text())[
        "limits"
    ]
    names = limits["harness_watch_space_orgs"] + limits["harness_watch_space_lab_orgs"]
    assert "harness-hub" in names and all(hw.SPACE_ID_RE.fullmatch(f"{o}/x") for o in names)
    assert all(isinstance(t, str) and t.strip() for t in limits["harness_watch_space_terms"])
    assert 1 <= int(limits["harness_watch_space_days"]) <= 31
    assert int(limits["harness_watch_space_min_likes"]) >= 1
    assert 1 <= int(limits["harness_watch_space_limit"]) <= 100

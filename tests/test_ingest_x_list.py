"""Tests for scripts/ingest_x_list.py — the local-only X list lane.

The fixture is a recorded `interceptor read --text-only` of the list page and its
`interceptor links --json` (trimmed to public posts). No network, no Interceptor.
Fixture time: the newest post is 20 minutes old at NOW."""

from __future__ import annotations

import json
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

import common
import ingest_x_list as xl
import pytest
from conftest import make_entry

FIXTURES = Path(__file__).parent / "fixtures" / "x_list"
NOW = datetime(2026, 10, 29, 7, 25, 50, tzinfo=UTC)
HARNESS_ID = "2115700736084648177"  # dev_tooling, 20m: on-thesis (harness / MCP / skills)
NOTEBOOK_ID = "2115454036690510133"  # alpha_papers, 16h: on-thesis, a repost shown in the list
OLD_ID = "2115394340357116169"  # ml_hacker, 20h in the list but off-thesis
TCO = "https://t.co/abc123"
ARTICLE = "https://example.org/harness-config-post?utm_source=x"


@pytest.fixture(autouse=True)
def pinned(monkeypatch):
    monkeypatch.setattr(common, "utcnow", lambda: NOW)


def page() -> str:
    return (FIXTURES / "page.txt").read_text()


def links(extra: bool = False) -> list[dict]:
    raw = (FIXTURES / "links.json").read_text()
    data = json.loads(raw[raw.index("{") :])["data"]
    if extra:  # the harness post links an article through t.co
        at = next(i for i, x in enumerate(data) if x["href"].endswith(f"/status/{HARNESS_ID}"))
        data.insert(at + 1, {"href": TCO, "text": "example.org/harness-config-post"})
    return data


def rules() -> dict:
    return common.load_yaml(common.SOURCES_FILE)["classification"]


def posts(extra: bool = False) -> list[xl.Post]:
    out = xl.parse_posts(page())
    xl.attach_links(out, links(extra))
    return out


def run(cfg_over: dict | None = None, extra: bool = False, resolve=None) -> dict:
    cfg = {**xl.DEFAULTS, **(cfg_over or {})}
    return xl.select(posts(extra), cfg, rules(), resolve or (lambda u: ARTICLE), dry=False)


# --- Parsing and dating --------------------------------------------------------
def test_parses_posts_with_their_status_ids():
    out = posts()
    assert [p.handle for p in out][:3] == ["alpha_papers", "dev_tooling", "dev_tooling"]
    assert out[0].status_id == NOTEBOOK_ID and out[1].status_id == HARNESS_ID
    assert all(p.status_id for p in out)
    assert "Subscribe to Premium" not in " ".join(p.text for p in out)  # sidebar cut


def test_quoted_posts_fold_into_their_parent():
    parent = next(p for p in posts() if p.text.startswith("It's been amazing"))
    assert "[quoting @quote_a]" in parent.text


def test_snowflake_gives_the_exact_post_time():
    assert xl.snowflake_time(HARNESS_ID).isoformat().startswith("2026-10-29T07:02:17")


def test_only_posts_from_the_last_24_hours_stage(sandbox):
    result = run()
    kept = {c["tweet_url"].rsplit("/", 1)[1] for c in result["candidates"]}
    assert HARNESS_ID in kept and NOTEBOOK_ID in kept
    assert all(
        (NOW - datetime.fromisoformat(c["x_posted_at"])).total_seconds() <= 24 * 3600
        for c in result["candidates"]
    )


def test_the_lookback_is_hard(sandbox):
    result = run({"lookback_hours": 10})  # the 16h-old post is now out
    kept = {c["tweet_url"].rsplit("/", 1)[1] for c in result["candidates"]}
    assert NOTEBOOK_ID not in kept and HARNESS_ID in kept
    assert result["counts"]["too-old"] >= 1


def test_a_repost_is_dated_by_the_original_post(sandbox, monkeypatch):
    """The time link of a reposted item is the original's status id."""
    monkeypatch.setattr(common, "utcnow", lambda: datetime(2026, 10, 30, 6, 0, tzinfo=UTC))
    result = run()  # 15h later: the 16h-old original is 31h old, though the repost is fresh
    kept = {c["tweet_url"].rsplit("/", 1)[1] for c in result["candidates"]}
    assert NOTEBOOK_ID not in kept


def test_undated_posts_are_dropped(sandbox):
    out = posts()
    out[1].status_id = None
    result = xl.select(out, xl.DEFAULTS, rules(), lambda u: None, dry=False)
    assert result["counts"]["undated"] == 1


def test_off_thesis_and_replies_do_not_stage(sandbox):
    counts = run()["counts"]
    assert counts["off-thesis"] >= 1 and counts["reply"] == 1
    assert counts["read"] == sum(v for k, v in counts.items() if k != "read")


# --- Article vs text -----------------------------------------------------------
def test_a_linked_article_is_the_citation(sandbox):
    result = run(extra=True)
    cand = next(c for c in result["candidates"] if c["tweet_url"].endswith(HARNESS_ID))
    assert cand["source_url"] == cand["article_url"] == "https://example.org/harness-config-post"
    assert cand["tweet_url"] == f"https://x.com/dev_tooling/status/{HARNESS_ID}"
    assert cand["raw_path"] is None
    assert cand["discovered_via"] == "x-list" and cand["source_id"] == "x:list"
    assert cand["author"] == "@dev_tooling"


def test_a_post_with_no_article_stages_its_own_text(sandbox):
    result = run()
    cand = next(c for c in result["candidates"] if c["tweet_url"].endswith(HARNESS_ID))
    assert cand["article_url"] is None and cand["source_url"] == cand["tweet_url"]
    raw = (common.ROOT / cand["raw_path"]).read_text()
    assert "harness configuration" in raw  # the same mechanism as add.py --text


def test_x_links_never_count_as_articles():
    post = xl.Post("a", "1m", "x", "1", ["https://x.com/i/article/1", "https://pic.twitter.com/z"])
    assert xl.article_for(post, lambda u: None) is None


def test_an_unresolvable_tco_falls_back_to_the_post_text(sandbox):
    cand = next(
        c
        for c in run(extra=True, resolve=lambda u: None)["candidates"]
        if c["tweet_url"].endswith(HARNESS_ID)
    )
    assert cand["article_url"] is None and cand["raw_path"]


def test_dedupes_against_pools(sandbox):
    common.save_json(
        common.POOL_FILES["ai-research"],
        {"entries": [make_entry(source_url=f"https://x.com/dev_tooling/status/{HARNESS_ID}")]},
    )
    result = run()
    assert result["counts"]["held"] == 1
    assert not any(c["tweet_url"].endswith(HARNESS_ID) for c in result["candidates"])


def test_the_candidate_cap(sandbox):
    result = run({"max_candidates": 1})
    assert len(result["candidates"]) == 1 and result["counts"]["over-cap"] >= 1


def test_dry_run_leaves_no_raw_files(sandbox):
    xl.select(posts(), xl.DEFAULTS, rules(), lambda u: None, dry=True)
    assert not list((common.RAW_DIR).glob("*.txt")) if common.RAW_DIR.exists() else True


# --- Refusals and soft failures ------------------------------------------------
@pytest.mark.parametrize("name", ["CI", "GITHUB_ACTIONS"])
def test_refuses_under_ci(name):
    with pytest.raises(xl.Skip, match="never runs in CI"):
        xl.check_runner({name: "true", "SCAN_RUNNER": "local"})


@pytest.mark.parametrize("runner", [None, "cloud", ""])
def test_refuses_off_the_local_runner(runner):
    env = {} if runner is None else {"SCAN_RUNNER": runner}
    with pytest.raises(xl.Skip, match="local"):
        xl.check_runner(env)


def test_main_skips_without_touching_interceptor(monkeypatch, capsys):
    monkeypatch.setenv("CI", "true")
    monkeypatch.setenv("SCAN_RUNNER", "local")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: pytest.fail("ran a subprocess"))
    assert xl.main([]) == 0
    assert "skipped" in capsys.readouterr().out


def test_main_soft_fails_when_interceptor_is_missing(monkeypatch, capsys, sandbox):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setenv("SCAN_RUNNER", "local")
    monkeypatch.setattr(xl.shutil, "which", lambda name: None)
    assert xl.main([]) == 0
    assert "skipped (interceptor is not installed)" in capsys.readouterr().out
    assert common.load_candidates() == []


def test_main_soft_fails_when_the_profile_is_unavailable(monkeypatch, capsys, sandbox):
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    monkeypatch.setenv("SCAN_RUNNER", "local")
    monkeypatch.setattr(xl.shutil, "which", lambda name: "/bin/interceptor")
    monkeypatch.setattr(xl, "check_version", lambda: None)
    done = subprocess.CompletedProcess([], 1, stdout="", stderr="no context interceptor-test")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: done)
    assert xl.main([]) == 0
    assert "skipped (interceptor open unavailable" in capsys.readouterr().out


# --- Read-only enforcement -----------------------------------------------------
def test_the_verb_allowlist_is_read_only():
    assert xl.ALLOWED_VERBS == {"open", "read", "links", "scroll", "tab", "query", "html"}
    forbidden = ["click", "type", "act", "keys", "eval", "navigate", "select", "check", "drag"]
    for verb in forbidden:
        with pytest.raises(ValueError, match="not allowed"):
            xl.build_command(verb, [], xl.DEFAULTS, "1")


def test_scroll_and_tab_are_narrowed_and_pinned_to_our_tab():
    with pytest.raises(ValueError):
        xl.build_command("scroll", ["up"], xl.DEFAULTS, "1")
    with pytest.raises(ValueError):
        xl.build_command("tab", ["switch"], xl.DEFAULTS, "1")
    with pytest.raises(ValueError, match="own tab"):
        xl.build_command("scroll", ["down"], xl.DEFAULTS, None)  # never the active tab
    cmd = xl.build_command("scroll", ["down"], xl.DEFAULTS, "42")
    assert cmd[-2:] == ["--tab", "42"]
    assert cmd[cmd.index("--context") + 1] == "interceptor-test"
    assert cmd[cmd.index("--group") + 1] == "x-list"


def test_query_and_html_only_read_the_lists_posts():
    ok = xl.build_command("query", [xl.POST_CSS, "--json"], xl.DEFAULTS, "42")
    assert ok[1] == "query" and ok[-2:] == ["--tab", "42"]
    assert xl.build_command("html", ["e12"], xl.DEFAULTS, "42")[1:3] == ["html", "e12"]
    for verb, args in (
        ("query", ["button", "--json"]),
        ("query", [xl.POST_CSS]),
        ("html", ["button:Post"]),
        ("html", ["e1", "--main"]),
        ("html", ["e1\n"]),
        ("html", []),
    ):
        with pytest.raises(ValueError, match="limited to"):
            xl.build_command(verb, args, xl.DEFAULTS, "42")
    for verb, args in (("query", [xl.POST_CSS, "--json"]), ("html", ["e1"])):
        with pytest.raises(ValueError, match="own tab"):
            xl.build_command(verb, args, xl.DEFAULTS, None)


# --- Posts read from their own elements (a background tab's text has none) -------
def article(sid: str, age: str = "2h", inner: str = "", handle: str = "dev_tooling") -> str:
    return (
        '<article role="none"><div><a href="/alpha_papers">Alpha Papers reposted</a></div>'
        f'<article><div><a tabindex="-1" href="/{handle}/status/{sid}"></a>'
        f'<a href="/{handle}"><div>Dev Tooling</div></a><a href="/{handle}"><span>@{handle}</span></a>'
        f'<span><a href="/{handle}/status/{sid}">{age}</a><script>window.x?.run("t", {{"a":1}});'
        "</script></span><button><span>More</span></button></div>"
        f'<div lang="en"><span>A coding agent &amp; its harness{inner}</span></div>'
        f'<a href="/{handle}/status/{sid}/photo/1"></a>'
        "<div><button><svg><path></path></svg><span>12</span></button></div></article></article>"
    )


def test_a_post_is_read_from_its_own_element():
    link = f' <a href="{TCO}">example.org/post</a> by <a href="/someone">@someone</a>'
    post = xl.parse_article(article(HARNESS_ID, inner=link))
    assert (post.handle, post.age, post.status_id) == ("dev_tooling", "2h", HARNESS_ID)
    assert post.text == "A coding agent & its harness example.org/post by @someone"
    assert post.links == [TCO]


def test_a_quoted_post_folds_into_the_post_that_quotes_it():
    quote = f'<div>Quote A @quote_a</div><a href="/quote_a/status/{NOTEBOOK_ID}">Dec 24</a><div>old</div>'
    post = xl.parse_article(article(HARNESS_ID, inner=quote))
    assert post.status_id == HARNESS_ID and "[quoting @quote_a]\nold" in post.text


def test_a_quoted_posts_link_is_never_the_parents_citation():
    own = f'<a href="{TCO}">example.org/post</a>'
    quote = (
        f'<a href="/quote_a/status/{NOTEBOOK_ID}">3h</a><a href="https://quoted.example/x">q</a>'
    )
    assert xl.parse_article(article(HARNESS_ID, inner=own + quote)).links == [TCO]
    assert xl.parse_article(article(HARNESS_ID, inner=quote)).links == []


def test_a_quoted_author_never_stands_in_for_the_parent():
    """The parent's own link has no text and the quote's has an age: skip the post."""
    quote = '<article><a href="/quote/status/222">3h</a>quoted words</article>'
    assert xl.parse_article(f'<article><a href="/own/status/111"></a>{quote}</article>') is None
    twice = '<a href="/own/status/111"></a><a href="/own/status/111">3h</a>words'
    assert xl.parse_article(f"<article>{twice}</article>").status_id == "111"


def test_xs_quote_card_is_a_quote():
    """The card as X renders it (captured 2026-12-26): an empty link, then a nested
    post whose time is plain text."""
    own = f'<a href="{TCO}">example.org/post</a>'
    card = (
        f'</span></div><div role="link"><a aria-hidden="true" href="/quote_a/status/{NOTEBOOK_ID}"'
        ' tabindex="-1"></a><article><div><span><div dir="auto">Quote A</div></span><span><span'
        ' dir="ltr">@quote_a</span></span><span><span>2h</span><script>window.x("t")</script>'
        '</span></div><div lang="en"><span>old news <a href="https://quoted.example/x">q</a>'
        "</span></div></article></div><div><span>"
    )
    post = xl.parse_article(article(HARNESS_ID, inner=own + card))
    assert (post.handle, post.status_id, post.links) == ("dev_tooling", HARNESS_ID, [TCO])
    assert "[quoting @quote_a]\nQuote A" in post.text and "old news" in post.text
    empty_at_the_end = '<a href="/a/status/1">1h</a><a href="/b/status/2"></a>'
    assert xl.parse_article(empty_at_the_end).status_id == "1"


@pytest.mark.parametrize("reply", ["not json", "{}", '{"data": null}', None])
def test_a_failed_post_lookup_is_reported_and_keeps_the_posts(monkeypatch, capsys, reply):
    """The first pass reads a post; the second pass's lookup fails."""
    lookups = iter([json.dumps({"data": {"elements": [{"ref": "e1"}]}}), reply])

    def fake(verb, args, cfg, tab=None):
        if verb == "open":
            return json.dumps({"data": {"tabId": 5, "text": "Home"}})
        if verb == "query":
            out = next(lookups)
            if out is None:
                raise xl.Skip("interceptor query failed: TimeoutExpired")
            return out
        if verb == "links":
            return json.dumps({"data": links()})
        return article(HARNESS_ID) if verb == "html" else "Home"

    monkeypatch.setattr(xl, "interceptor", fake)
    found = xl.read_list_posts(xl.DEFAULTS, NOW - timedelta(days=4000), sleep=lambda s: None)
    assert [p.status_id for p in found] == [HARNESS_ID]
    assert "read cut short" in capsys.readouterr().out


def test_an_element_without_a_time_link_is_not_a_post():
    assert xl.parse_article("<article><a href='https://ads.example/x'>Ad</a></article>") is None


def _background_tab(monkeypatch, html: str | None):
    """Interceptor as it is since 2026-12-22: page text and links, but no post text."""

    def fake(verb, args, cfg, tab=None):
        xl.build_command(verb, args, cfg, tab)  # every call must pass the real allowlist
        if verb == "open":
            return json.dumps({"data": {"tabId": 5, "text": "Home\nAI Researchers\nTimeline"}})
        if verb == "links":
            return json.dumps({"data": links()})
        if verb == "query":
            found = [{"index": 0, "ref": "e1", "tag": "article"}] if html else []
            return json.dumps({"success": True, "data": {"count": len(found), "elements": found}})
        return html if verb == "html" else "Home\nAI Researchers\nTimeline"

    monkeypatch.setattr(xl, "interceptor", fake)
    monkeypatch.setattr(xl.time, "sleep", lambda s: None)
    monkeypatch.setattr(xl, "check_version", lambda: None)
    for name in xl.SKIP_ENV:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("SCAN_RUNNER", "local")


def test_a_background_tab_still_yields_its_posts(monkeypatch):
    _background_tab(monkeypatch, article(HARNESS_ID))
    found = xl.read_list_posts(xl.DEFAULTS, NOW - timedelta(hours=24), sleep=lambda s: None)
    assert [(p.handle, p.status_id) for p in found] == [("dev_tooling", HARNESS_ID)]


def test_a_read_that_finds_no_post_is_said_out_loud(monkeypatch, capsys, sandbox):
    record = common.DATA_DIR / "_scan_lane_outcomes.md"
    _background_tab(monkeypatch, None)
    assert xl.main(["--collect"]) == 0
    assert xl.BLIND in capsys.readouterr().out and not record.exists()
    assert xl.main([]) == 0
    assert xl.BLIND in capsys.readouterr().out and xl.BLIND in record.read_text()


def test_the_blind_note_reaches_the_scan_pr():
    script = (Path(__file__).parent.parent / "scripts" / "run_scan.sh").read_text()
    note = "data/_scan_lane_outcomes.md"
    pre = script[script.index("\nphase_pre() {") :]
    cleared = pre[pre.index("rm -f ") : pre.index("local rc=0 run_id")]
    assert note in cleared and pre.index(note) < pre.index('for ing in "${INGESTORS[@]}"')
    at = script.index("  for record in ")
    loop = script[at : script.index("\n  done", at)]
    assert note in loop[: loop.index("; do")] and 'scrub.py "$record"' in loop


def test_one_unreadable_post_never_costs_the_others(monkeypatch):
    def fake(verb, args, cfg, tab=None):
        if verb == "query":
            return json.dumps({"data": {"elements": [{"ref": r} for r in ("e1", "e2", "e3")]}})
        if args == ["e1"]:
            raise xl.Skip("interceptor html failed")
        bad_link = '<a href="https://[bad/x">y</a>'
        return article(HARNESS_ID, inner=bad_link if args == ["e2"] else "")

    monkeypatch.setattr(xl, "interceptor", fake)
    found = xl.read_articles(xl.DEFAULTS, "5")
    assert HARNESS_ID in [p.status_id for p in found]


def test_a_hung_browser_cannot_outlast_the_read_budget(monkeypatch, capsys):
    """Every call but the open hangs until its own timeout; the clock only moves with them."""
    clock = {"now": 1000.0}
    closed: list[float] = []

    def fake_run(argv, timeout, **kw):
        if argv[1] == "open":
            out = json.dumps({"data": {"tabId": 5, "text": page()}})
            return subprocess.CompletedProcess(argv, 0, stdout=out, stderr="")
        clock["now"] += timeout
        if argv[1] == "tab":
            closed.append(timeout)
        raise subprocess.TimeoutExpired(argv, timeout)

    monkeypatch.setattr(xl.shutil, "which", lambda name: "/bin/interceptor")
    monkeypatch.setattr(subprocess, "run", fake_run)
    monkeypatch.setattr(xl.time, "monotonic", lambda: clock["now"])
    assert xl.read_list_posts(xl.DEFAULTS, NOW - timedelta(hours=24), sleep=lambda s: None) == []
    assert "read cut short" in capsys.readouterr().out
    assert clock["now"] - 1000.0 <= xl.READ_BUDGET_S + xl.CLOSE_TIMEOUT_S and len(closed) == 1

    cfg = {**xl.DEFAULTS, "deadline": clock["now"] + 7}
    with pytest.raises(xl.Skip, match="TimeoutExpired"):
        xl.interceptor("links", [], cfg, "5")  # gets the 7 s that are left, not 90
    with pytest.raises(xl.Skip, match="budget is spent"):
        xl.interceptor("links", [], cfg, "5")


def test_a_read_cut_short_keeps_what_it_read(monkeypatch):
    def fake(verb, args, cfg, tab=None):
        if verb == "open":
            return json.dumps({"data": {"tabId": 5, "text": page()}})
        if verb == "scroll":
            raise xl.Skip("the 180 s read budget is spent")
        return json.dumps({"data": links()}) if verb == "links" else "ok"

    monkeypatch.setattr(xl, "interceptor", fake)
    # a lookback longer than the page, so the read has to scroll
    found = xl.read_list_posts(xl.DEFAULTS, NOW - timedelta(days=4000), sleep=lambda s: None)
    assert len(found) == 9


@pytest.mark.parametrize(
    "html",
    [
        "",
        "<article>",
        "</a></article>",
        "<a href",
        "<article><svg>",
        "<a>1h</a>",
        "&#xffffffff;",
        "<![x",
    ],
)
def test_broken_markup_is_no_post_and_no_crash(html):
    assert xl.parse_article(html) is None


def test_a_post_cannot_name_another_author_or_id():
    fake_post = '<a href="https://x.com/evil/status/1">x.com/evil/status/1</a>'
    post = xl.parse_article(article(HARNESS_ID, inner=fake_post))
    assert (post.handle, post.status_id, post.links) == ("dev_tooling", HARNESS_ID, [])


def test_nested_links_keep_both_urls():
    nested = '<a href="https://a.example/1">out <a href="https://b.example/2">in</a></a>'
    post = xl.parse_article(article(HARNESS_ID, inner=nested))
    assert sorted(post.links) == ["https://a.example/1", "https://b.example/2"]


def test_every_call_in_a_full_run_is_allowed_and_in_the_group(monkeypatch):
    """Drive collect() over a fake `interceptor` binary and check each argv."""
    calls: list[list[str]] = []
    reads = iter([page(), page(), page()])

    def fake_run(argv, **kw):
        calls.append(argv)
        verb = argv[1]
        if verb == "open":
            out = json.dumps({"success": True, "data": {"tabId": 77, "text": page()}})
        elif verb == "links":
            out = "[ab12cd34] → links\n" + json.dumps({"success": True, "data": links()})
        elif verb == "read":
            out = next(reads)
        else:
            out = "ok\nwarning: DOM has changed since last state read"
        return subprocess.CompletedProcess(argv, 0, stdout=out, stderr="")

    monkeypatch.setattr(xl.shutil, "which", lambda name: "/bin/interceptor")
    monkeypatch.setattr(subprocess, "run", fake_run)
    found = xl.read_list_posts(xl.DEFAULTS, NOW - timedelta(hours=24), sleep=lambda s: None)
    assert len(found) == 9
    verbs = [c[1] for c in calls]
    assert verbs[0] == "open" and verbs[-1] == "tab"
    assert set(verbs) <= xl.ALLOWED_VERBS
    for argv in calls:
        assert argv[argv.index("--context") + 1] == "interceptor-test"
        assert argv[argv.index("--group") + 1] == "x-list"
        assert argv[1] == "open" or argv[argv.index("--tab") + 1] == "77"
    opened = calls[0]
    assert opened[opened.index("--timeout") + 1] == "25000" and "--text-only" in opened


def test_an_empty_render_is_retried_once(monkeypatch):
    seen: list[str] = []
    state = {"reads": 0}

    def fake(verb, args, cfg, tab=None):
        seen.append(verb)
        if verb == "open":
            return "Tab: 5 | https://x.com/i/lists/1\nHome\nExplore"  # no posts yet
        if verb == "links":
            return json.dumps({"success": True, "data": links()})
        if verb == "query":  # what Interceptor answers for a page with no posts
            return json.dumps({"success": True, "data": {"count": 0, "elements": []}})
        if verb == "read":
            state["reads"] += 1
            return page()
        return "ok"

    monkeypatch.setattr(xl, "interceptor", fake)
    found = xl.read_list_posts(xl.DEFAULTS, NOW - timedelta(hours=24), sleep=lambda s: None)
    # one retry read of the empty render, then one after the scroll that loads nothing new
    assert seen.count("read") == 2 and seen.count("scroll") == 1 and len(found) == 9


# --- open arguments, version floor, tab id --------------------------------------
LIST = "https://x.com/i/lists/2115494675994071362"


def test_open_is_pinned_to_a_list_url_and_read_flags():
    ok = [LIST, "--text-only", "--full", "--json", "--timeout", "25000"]
    assert xl.build_command("open", ok, xl.DEFAULTS, None)[:2] == ["interceptor", "open"]
    for bad in (
        ["https://evil.example/i/lists/1"],
        ["https://x.com/home"],
        ["https://x.com/i/lists/12/members"],
        ["http://x.com/i/lists/12"],
        [],
    ):
        with pytest.raises(ValueError, match="limited to"):
            xl.build_command("open", bad, xl.DEFAULTS, None)


@pytest.mark.parametrize(
    "extra", [["--timeout", "abc"], ["--timeout"], ["--reuse"], ["--tree-only"]]
)
def test_open_refuses_other_flags(extra):
    with pytest.raises(ValueError, match="not allowed"):
        xl.build_command("open", [LIST, *extra], xl.DEFAULTS, None)


def test_open_never_activates_the_tab():
    with pytest.raises(ValueError, match="never foreground"):
        xl.build_command("open", [LIST, "--activate"], xl.DEFAULTS, None)


def _version(monkeypatch, text, code=0):
    monkeypatch.setattr(xl.shutil, "which", lambda name: "/bin/interceptor")
    done = subprocess.CompletedProcess([], code, stdout=text, stderr="")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: done)


def test_version_floor_passes_new_and_skips_old(monkeypatch):
    _version(monkeypatch, "interceptor 2.1.3 (250c6b1, 2026-10-14)")
    xl.check_version()
    _version(monkeypatch, "interceptor 0.16.0")
    xl.check_version()
    for text in ("interceptor 0.15.9", "interceptor 0.9", "garbage"):
        _version(monkeypatch, text)
        with pytest.raises(xl.Skip, match="or newer"):
            xl.check_version()


def test_tab_id_comes_from_structured_output_only():
    out = json.dumps({"success": True, "data": {"tabId": 9, "text": "Tab: 666 | evil"}})
    assert xl.parse_open(out) == ("9", "Tab: 666 | evil")
    assert xl.parse_open("Tab: 5 | https://x.com/i/lists/1\nbody") == ("5", "body")
    with pytest.raises(xl.Skip):  # a tab id inside the page text is never trusted
        xl.parse_open("Home\nTab: 7 | x")
    with pytest.raises(xl.Skip):  # not an int
        xl.parse_open(json.dumps({"data": {"tabId": "7; rm", "text": ""}}))
    with pytest.raises(xl.Skip):  # JSON-looking page text without structure
        xl.parse_open('Home\n{"data": {"tabId": 3}}')


def test_whats_happening_ends_the_feed():
    sidebar = "What’s happening\nMore\n@zz\n·\n1m\nzz"
    text = page().replace("Subscribe to Premium", sidebar)
    assert all(p.handle != "zz" for p in xl.parse_posts(text))


# --- fetch_raw never reaches X --------------------------------------------------
def test_fetch_raw_refuses_x_hosts_and_keeps_the_staged_text(sandbox, monkeypatch):
    import fetch_raw

    monkeypatch.setattr(common, "fetch_readable", lambda u: pytest.fail("fetched X"))
    for url in ("https://x.com/a/status/1", "https://twitter.com/a/status/1", "https://t.co/zz"):
        common.save_json(common.DATA_DIR / fetch_raw.URL_SNAPSHOT, {"c1": url})
        with pytest.raises(SystemExit, match="never fetched"):
            fetch_raw.fetch_one("c1")


# --- the 48h seen store ----------------------------------------------------------
def test_upsert_merges_by_id_and_prunes_past_48h(sandbox):
    old = xl.Post("a", "3d", "old", "2000000000000000000")  # long before NOW
    new = posts()[1]
    xl.upsert_seen([new, old], NOW)
    held = {p.status_id for p in xl.load_seen()}
    assert new.status_id in held and old.status_id not in held
    xl.upsert_seen([new], NOW)  # idempotent
    assert len(xl.load_seen()) == 1
    stored = xl.load_seen()[0]
    assert stored.text == new.text and stored.links == new.links


def test_merge_prefers_fresh_and_unions_stored(sandbox):
    out = posts()
    xl.upsert_seen(out[:2], NOW)
    fresh = [xl.Post("z", "1m", "fresh text", out[1].status_id)]
    merged = xl.merge_posts(fresh, xl.load_seen())
    assert len(merged) == 2
    assert next(p for p in merged if p.status_id == out[1].status_id).text == "fresh text"


def _local(monkeypatch):
    monkeypatch.setenv("SCAN_RUNNER", "local")
    monkeypatch.delenv("CI", raising=False)
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)


def test_scan_run_uses_stored_posts_when_the_read_is_skipped(sandbox, monkeypatch, capsys):
    xl.upsert_seen(posts(), NOW)
    _local(monkeypatch)
    monkeypatch.setattr(xl.shutil, "which", lambda name: None)
    assert xl.main(["--dry-run"]) == 0
    assert "using the seen store" in capsys.readouterr().out


def test_collect_mode_only_writes_the_store(sandbox, monkeypatch, capsys):
    _local(monkeypatch)
    monkeypatch.setattr(xl, "check_version", lambda: None)
    monkeypatch.setattr(xl, "read_list_posts", lambda cfg, since: posts())
    assert xl.main(["--collect"]) == 0
    assert len(xl.load_seen()) == 9 and common.load_candidates() == []
    assert "collected 9" in capsys.readouterr().out


def test_collect_mode_has_the_same_local_only_refusals(sandbox, monkeypatch, capsys):
    monkeypatch.setenv("CI", "1")
    monkeypatch.setattr(xl, "read_list_posts", lambda cfg, since: pytest.fail("read"))
    assert xl.main(["--collect"]) == 0
    assert "skipped" in capsys.readouterr().out


# --- The roster (Rohan, 2026-12-28) --------------------------------------------------
DAY = datetime(2026, 12, 28, 12, tzinfo=UTC)
CONF = {**xl.ROSTER_DEFAULTS}
CFG = {**xl.DEFAULTS, "group": "x-search", "scroll_wait_s": 0}


def sid(day: datetime) -> str:
    return str((int(day.timestamp() * 1000) - xl.TWITTER_EPOCH_MS) << 22)


def roster(*handles, **over):
    rows = [{"handle": h, "by": "seed", "added": "2026-12-01", **over} for h in handles]
    common.save_json(xl.roster_path(), {"accounts": rows})


@pytest.fixture
def store(sandbox, monkeypatch, tmp_path):
    monkeypatch.setenv(xl.SEEN_ENV, str(tmp_path / "clone" / "_x_list_seen.json"))
    return tmp_path / "clone"


def test_search_urls_are_the_only_other_page_the_lane_opens():
    ok = "https://x.com/search?q=from%3Asimonw&src=typed_query&f=live"
    xl.check_open_args([ok, "--text-only", "--json", "--timeout", "9"])
    for bad in (
        "https://x.com/compose/post",
        "https://x.com/search?q=a&src=typed_query&f=live#x",
        "https://x.com/search?q=a b&src=typed_query&f=live",
        "https://x.com/search?q=a&src=typed_query&f=live\n",
        "https://x.com.evil.example/search?q=a&src=typed_query&f=live",
    ):
        with pytest.raises(ValueError):
            xl.check_open_args([bad, "--json"])


def test_only_plain_handles_leave_the_roster_file(sandbox):
    roster("simonw", "a OR from:evil", "x" * 16, "ok_1", "é", "tail\n")
    assert [r["handle"] for r in xl.load_roster(CONF)] == ["simonw", "ok_1"]
    common.save_json(xl.roster_path(), ["not", "a", "roster"])
    assert xl.load_roster(CONF) == []


def test_every_roster_account_is_read_within_a_day(sandbox, monkeypatch):
    handles = [f"user{i}" for i in range(int(CONF["max_handles"]))]
    roster(*handles)
    asked: list[str] = []
    monkeypatch.setattr(xl, "search_posts", lambda q, *a: asked.append(q) or [])
    for run in range(8):  # the 3-hourly job, one day
        xl.read_roster(CFG, CONF, DAY + timedelta(hours=3 * run))
    assert all(any(f"from:{h} " in q or f"from:{h})" in q for q in asked) for h in handles)
    assert len(asked) == 8 * CONF["roster_searches"]


def test_a_roster_read_keeps_only_the_accounts_it_asked_for(sandbox, monkeypatch):
    roster("simonw")
    posts = [xl.Post("SimonW", "1h", "x", "1"), xl.Post("SomeAd", "1h", "buy", "2")]
    monkeypatch.setattr(xl, "search_posts", lambda *a: posts)
    assert [p.handle for p in xl.read_roster(CFG, CONF, DAY)] == ["SimonW"]


def test_only_vetted_recent_findings_are_asked_about(sandbox):
    pool = common.load_pool("ai-security")
    good = {"needs_review": False, "scores": {"novelty": 90, "relevance": 90, "newness": 90}}
    pool["entries"] = [
        make_entry(id="a", source_url="https://a.example/new", article_url="https://a.example/new", published="2026-12-27", **good),
        make_entry(id="b", source_url="https://a.example/held", article_url="https://a.example/held", published="2026-12-27", needs_review=True),
        make_entry(id="c", source_url="https://a.example/old", article_url="https://a.example/old", published="2026-11-01", **good),
        make_entry(id="d", source_url="https://x.com/a/status/1", article_url="https://x.com/a/status/1", published="2026-12-27", **good),
        make_entry(id="e", source_url="https://news.example/s", article_url="https://news.example/s", published="2026-12-27", **good),
    ]  # fmt: skip
    common.save_pool("ai-security", pool)
    conf = {**CONF, "news_hosts": ["news.example"]}
    assert xl.published_pages(conf, DAY) == [xl.icl.url_key("https://a.example/new")]


def test_a_sharer_counts_only_when_their_own_post_links_the_page(store, monkeypatch):
    key = xl.icl.url_key("https://a.example/new")
    monkeypatch.setattr(xl, "published_pages", lambda conf, now: [key])
    posts = [
        xl.Post("Finder", "1h", "x", sid(DAY), ["https://t.co/good"]),
        xl.Post("Advert", "1h", "x", sid(DAY), ["https://t.co/ad"]),
        xl.Post("NoLink", "1h", "x", sid(DAY)),
    ]
    monkeypatch.setattr(xl, "search_posts", lambda *a: posts)
    hops = {"https://t.co/good": "https://www.a.example/new?utm_source=x", "https://t.co/ad": None}
    for _ in range(2):  # the same page twice is one page
        xl.find_sharers(CFG, CONF, DAY, hops.get)
    book = xl.load_authors()
    assert book["shares"] == {"finder": {"handle": "Finder", "pages": {key: "2026-12-28"}}}
    assert book["asked"][key]


def test_pages_take_turns(store, monkeypatch):
    monkeypatch.setattr(xl, "published_pages", lambda conf, now: ["p1", "p2", "p3"])
    asked: list[str] = []
    monkeypatch.setattr(xl, "search_posts", lambda q, *a: asked.append(q.split('"')[1]) or [])
    xl.find_sharers(CFG, CONF, DAY, str)
    xl.find_sharers(CFG, CONF, DAY + timedelta(hours=3), str)
    assert asked == ["p1", "p2", "p3", "p1"]


def shared(**people):
    book = {k.lower(): {"handle": k, "pages": pages} for k, pages in people.items()}
    common.save_json(xl.authors_path(), {"asked": {}, "shares": book})


def test_an_account_joins_after_sharing_enough_pages_we_published(store):
    roster("simonw")
    recent = {"p1": "2026-12-20", "p2": "2026-12-22"}
    shared(Good=recent, simonw=recent, Once={"p1": "2026-12-20"}, Stale={"p1": "2026-09-01", "p2": "2026-12-20"})  # fmt: skip
    assert xl.update_roster(CONF, DAY) == ["added @Good: shared 2 pages this site published"]
    rows = {r["handle"]: r for r in xl.load_roster(CONF)}
    assert set(rows) == {"simonw", "Good"} and rows["Good"]["by"] == "code"
    assert "last_share" not in rows["simonw"]  # other rows stay as they were
    assert xl.update_roster(CONF, DAY) == []  # asking twice adds nothing


def test_joining_is_capped_and_best_first(store):
    roster("simonw")
    days = {f"p{i}": "2026-12-20" for i in range(5)}
    shared(**{f"u{n}": dict(list(days.items())[: n + 2]) for n in range(4)})
    xl.update_roster({**CONF, "max_adds_per_run": 2}, DAY)
    assert [r["handle"] for r in xl.load_roster(CONF)] == ["simonw", "u3", "u2"]
    xl.update_roster({**CONF, "max_handles": 3}, DAY)
    assert len(xl.load_roster(CONF)) == 3


def test_only_accounts_code_added_leave_and_only_when_quiet(store):
    common.save_json(xl.roster_path(), {"accounts": [
        {"handle": "hand", "by": "seed", "added": "2026-01-01"},
        {"handle": "quiet", "by": "code", "added": "2026-08-01", "last_share": "2026-08-20"},
        {"handle": "busy", "by": "code", "added": "2026-08-01"},
    ]})  # fmt: skip
    shared(busy={"p": "2026-12-01"})
    assert [n.split(":")[0] for n in xl.update_roster(CONF, DAY)] == ["dropped @quiet"]
    assert [r["handle"] for r in xl.load_roster(CONF)] == ["hand", "busy"]


def test_a_failed_search_never_costs_the_lists_posts(store, monkeypatch, capsys):
    _local(monkeypatch)
    roster("simonw")
    monkeypatch.setattr(xl, "check_version", lambda: None)
    monkeypatch.setattr(
        xl, "read_list_posts", lambda *a: [xl.Post("dev", "1h", "x", sid(common.utcnow()))]
    )

    def broken(*a):
        raise xl.Skip("the browser went away")

    monkeypatch.setattr(xl, "search_posts", broken)
    assert xl.main(["--collect"]) == 0
    out = capsys.readouterr().out
    assert "a search failed (the browser went away)" in out and "collected 1 post(s); 1 held" in out
    assert not common.load_json(xl.roster_path())["accounts"][0].get("last_share")  # a scan's job


def test_a_search_uses_its_own_tab_group_and_always_closes_it(monkeypatch):
    calls = []

    def fake(verb, args, cfg, tab=None):
        calls.append((verb, cfg["group"], tab, xl.build_command(verb, args, cfg, tab)))
        if verb == "query":
            raise xl.Skip("gone")
        return json.dumps({"data": {"tabId": 7, "text": ""}})

    monkeypatch.setattr(xl, "interceptor", fake)
    with pytest.raises(xl.Skip):
        xl.search_posts('url:"a.example/x" min_faves:5', "top", CFG, lambda s: None)
    assert [v for v, *_ in calls] == ["open", "query", "tab"]
    assert {g for _, g, *_ in calls} == {"x-search"} != {xl.DEFAULTS["group"]}


def test_the_committed_roster_is_clean_and_the_session_cannot_write_it():
    root = Path(__file__).resolve().parents[1]
    rows = json.loads((root / "data" / "x_roster.json").read_text())["accounts"]
    handles = [r["handle"].lower() for r in rows]
    assert rows and len(handles) == len(set(handles))
    assert all(xl.ROSTER_HANDLE_RE.fullmatch(r["handle"]) for r in rows)
    lock = (root / "scripts" / "scan_containment.sh").read_text()
    assert lock.count('"Edit(data/x_roster.json)"') == 2
    assert "data/_x_authors.json" in (root / ".gitignore").read_text().split()


def test_the_config_lists_news_outlets_but_no_place_research_is_published():
    conf = common.load_yaml(Path(__file__).resolve().parents[1] / "config.yaml")["x_roster"]
    assert set(conf) <= set(xl.ROSTER_DEFAULTS)
    assert "thehackernews.com" in conf["news_hosts"]
    assert not {"github.com", "openai.com", "anthropic.com", "arxiv.org"} & set(conf["news_hosts"])


@pytest.mark.parametrize(
    "bad", ["", '{"asked": {"p"', "[1]", '{"asked": 3, "shares": {"a": 7, "b": {"handle": 5}}}']
)
def test_a_broken_share_record_costs_nothing(store, monkeypatch, bad):
    """Review of #358: half a file made every later run raise before the list's posts were kept."""
    _local(monkeypatch)
    roster("simonw")
    xl.authors_path().parent.mkdir(parents=True, exist_ok=True)
    xl.authors_path().write_text(bad)
    monkeypatch.setattr(xl, "check_version", lambda: None)
    post = xl.Post("dev", "1h", "New MCP server prompt injection exploit", sid(common.utcnow()))
    monkeypatch.setattr(xl, "read_list_posts", lambda *a: [post])
    monkeypatch.setattr(xl, "search_posts", lambda *a: [])
    monkeypatch.setattr(xl, "published_pages", lambda conf, now: ["p1"])
    assert xl.main(["--collect"]) == 0
    assert [p.handle for p in xl.load_seen()] == ["dev"]
    assert xl.load_authors()["asked"]["p1"] and not xl.load_authors()["shares"]
    xl.authors_path().write_text(bad)
    assert xl.main([]) == 0
    assert [x["author"] for x in common.load_candidates()] == ["@dev"]


def test_a_scan_stages_its_posts_even_when_the_roster_file_is_broken(store, monkeypatch, capsys):
    _local(monkeypatch)
    xl.roster_path().write_text('{"accounts": [')
    monkeypatch.setattr(xl, "check_version", lambda: None)
    post = xl.Post("dev", "1h", "New MCP server prompt injection exploit", sid(common.utcnow()))
    monkeypatch.setattr(xl, "read_list_posts", lambda *a: [post])
    assert xl.main([]) == 0
    assert len(common.load_candidates()) == 1
    assert "X roster: WARNING not updated" in capsys.readouterr().out
    assert xl.roster_path().read_text() == '{"accounts": ['  # never overwritten


def test_a_backfill_leaves_the_roster_alone(store, monkeypatch):
    roster("simonw")
    shared(Good={"p1": "2026-12-20", "p2": "2026-12-22"})
    monkeypatch.setattr(common, "backfill_window", lambda: ("a", "b"))
    xl.refresh_roster(DAY)
    assert len(xl.load_roster(CONF)) == 1
    monkeypatch.setattr(common, "backfill_window", lambda: None)
    xl.refresh_roster(DAY)
    assert len(xl.load_roster(CONF)) == 2


def test_an_account_code_added_earns_no_extra_trust(sandbox):
    """Two posts with five likes each are enough to join, so joining must buy nothing: no
    list exemption, no weight in the arguments, never an independent outlet."""
    import newsworthy as nw

    common.save_json(xl.roster_path(), {"accounts": [{"handle": "Puppet", "by": "code"}, {"handle": "simonw", "by": "seed"}, {"handle": "odd"}]})  # fmt: skip
    cfg = {**xl.DEFAULTS, "vouched": xl.vouched()}
    assert cfg["vouched"] == {"simonw"}  # an unlabelled row counts as unproven
    link = "https://evil.example/rce"

    def staged(handle, from_roster):
        post = xl.Post(handle, "1h", "Critical RCE exploited", sid(DAY), [link], roster=from_roster)
        return xl.candidate(post, link, rules(), cfg)

    puppet = staged("Puppet", True)
    assert (puppet["discovered_via"], puppet["source_id"]) == ("x-roster", "x-roster:posts")
    assert puppet["source_rank"] == xl.UNPROVEN_RANK < 55
    assert nw.publisher(puppet) in nw.NON_INDEPENDENT
    assert staged("Dropped", True)["discovered_via"] == "x-roster"  # left the file since
    for trusted in (staged("simonw", True), staged("Puppet", False)):  # seeded; on the list too
        assert trusted["discovered_via"] == "x-list" and trusted["source_rank"] == 60
        assert nw.publisher(trusted) == "evil.example"


def test_a_post_seen_on_the_list_is_the_lists_whoever_read_it_first():
    a, b = xl.Post("x", "1h", "t", "1", roster=True), xl.Post("x", "1h", "t", "1")
    assert [p.roster for p in xl.merge_posts([a], [b])] == [False]
    assert [p.roster for p in xl.merge_posts([b], [a])] == [False]
    assert [p.roster for p in xl.merge_posts([a])] == [True]


def test_the_store_survives_a_field_this_version_does_not_know(store):
    row = {"handle": "a", "age": "1h", "text": "t", "status_id": sid(DAY), "links": [], "later": 1}
    common.save_json(xl.seen_path(), [row])
    assert xl.load_seen()[0].handle == "a"


def test_an_account_removed_by_hand_stays_removed(store):
    keep = {"handle": "@typo", "note": "kept as written"}
    common.save_json(xl.roster_path(), {"accounts": [keep], "removed": ["@Spammer"]})
    pages = {"p1": "2026-12-20", "p2": "2026-12-22"}
    shared(spammer=pages, Good=pages)
    assert xl.update_roster(CONF, DAY) == ["added @Good: shared 2 pages this site published"]
    data = common.load_json(xl.roster_path())
    assert data["accounts"][0] == keep and data["removed"] == ["@Spammer"]


def test_one_failed_search_costs_only_itself(store, monkeypatch):
    roster(*[f"u{i}" for i in range(16)])
    calls = []

    def flaky(q, *a):
        calls.append(q)
        if len(calls) % 2:
            raise xl.Skip("timed out")
        return [xl.Post("u0", "1h", "x", "1"), xl.Post("u8", "1h", "x", "2")]

    monkeypatch.setattr(xl, "search_posts", flaky)
    got = xl.read_roster(CFG, CONF, DAY)
    assert len(got) == 1 and got[0].roster
    monkeypatch.setattr(xl, "published_pages", lambda conf, now: ["p1", "p2", "p3"])
    calls.clear()
    xl.find_sharers(CFG, CONF, DAY, str)
    xl.find_sharers(CFG, CONF, DAY + timedelta(hours=3), str)
    assert ['"p3"' in q for q in calls] == [False, False, True, False]  # p1 failed, p3 still asked


def test_a_blind_roster_read_is_said_out_loud(sandbox, monkeypatch, capsys):
    roster("simonw")
    monkeypatch.setattr(xl, "search_posts", lambda *a: [])
    xl.read_roster(CFG, CONF, DAY)
    assert "X roster: WARNING 1 search(es) read no post" in capsys.readouterr().out


def test_a_page_address_cannot_change_the_search():
    news = ("news.example",)
    assert xl.askable("https://a.example/x", news)
    for bad in ('https://a.example/x" OR from:evil', "https://a.example/a b", "https://[bad", "https://news.example/x"):  # fmt: skip
        assert not xl.askable(bad, news)


def test_an_unreadable_roster_file_trusts_nobody(sandbox):
    xl.roster_path().write_text('{"accounts": [')
    assert xl.vouched() == frozenset()


def test_a_removed_account_is_not_read_even_when_a_merge_kept_its_row(sandbox):
    rows = [{"handle": "Spammer", "by": "code"}, {"handle": "simonw", "by": "seed"}]
    common.save_json(xl.roster_path(), {"accounts": rows, "removed": ["spammer"]})
    assert [r["handle"] for r in xl.load_roster(CONF)] == ["simonw"]


def test_a_page_not_asked_for_want_of_time_goes_first_next_run(store, monkeypatch):
    monkeypatch.setattr(xl, "published_pages", lambda conf, now: ["p1"])
    monkeypatch.setattr(xl, "search_posts", lambda *a: [])
    xl.find_sharers({**CFG, "deadline": 0}, CONF, DAY, str)
    assert not xl.load_authors()["asked"]

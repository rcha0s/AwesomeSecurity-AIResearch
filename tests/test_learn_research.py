"""The weekly research pass's code side (scripts/learn_research.py, run_weekly_research.sh):
what reaches the list is what code verified, never what the model said. Offline: the page
fetcher and the DNS resolver are injected; the shell test uses a stub `claude`."""

from __future__ import annotations

import json
import shutil
import subprocess
import types
from pathlib import Path

import learn_gap as lg
import learn_research as lr
import pytest
import weekly_learn as wl

NOW = "2026-11-29"
ROOT = Path(__file__).resolve().parent.parent
QUOTE = "Prompt injection and tool poisoning appeared in 22% of flagged MCP servers."
PAGE = (
    "<html><head><script>var x='Prompt injection and tool poisoning appeared';</script></head>"
    f"<body><article><p>{QUOTE.replace('22%', '22%')}</p></article></body></html>"
)


def raw(**over) -> dict:
    base = {
        "title": "Plug and Pray: agents take orders from strangers",
        "url": "https://www.ox.security/blog/plug-and-pray/",
        "date": "2026-11-23",
        "quote": QUOTE,
        "summary": "OX analysed 542,207 components and flagged MCP servers.",
        "learn": "Tool descriptions are an instruction channel.",
        "try_title": "Read the tool descriptions of your MCP servers",
        "try": "List each MCP server you run and read its tool descriptions for agent-directed text.",
    }
    base.update(over)
    return base


def page_fetch(html=PAGE, status=200):
    return lambda url: (status, url, html)


def merge(items, fetch=None, known=(set(), set()), titles=(), **kw):
    return lr.merge(
        items, NOW, 7, known=known, titles=list(titles), fetch=fetch or page_fetch(), **kw
    )


# ----------------------------------------------------------------------------- clean_item
def test_a_complete_item_in_the_window_is_cleaned():
    item, why = lr.clean_item(raw(), "2026-11-22", NOW)
    assert why == "" and item["url"].startswith("https://") and item["date"] == "2026-11-23"


@pytest.mark.parametrize(
    "over, reason",
    [
        ({"url": "http://x.io/a"}, "not a clean https url"),
        ({"url": "https://x.io/a\x00b"}, "not a clean https url"),
        ({"url": "javascript:alert(1)"}, "not a clean https url"),
        ({"date": "2026-11-01"}, "date outside the window"),
        ({"date": "2026-12-25"}, "date outside the window"),
        ({"date": "yesterday"}, "date outside the window"),
        ({"quote": "too short"}, "quote too short to check"),
        ({"summary": ""}, "missing summary"),
        ({"try": ""}, "missing try"),
    ],
)
def test_a_bad_item_is_refused_with_a_reason(over, reason):
    item, why = lr.clean_item(raw(**over), "2026-11-22", NOW)
    assert item is None and why == reason


def test_text_fields_are_made_inert_and_capped():
    item, _ = lr.clean_item(
        raw(
            summary="See [here](https://evil.example/x) <img src=x onerror=1> www.evil.io "
            + "a" * 500
        ),
        "2026-11-22",
        NOW,
    )
    text = item["summary"]
    assert not any(ch in text for ch in "[]()<>`") and "evil" not in text
    assert len(text) <= lr.LIMITS["summary"]


# ------------------------------------------------------------------------------ network safety
@pytest.mark.parametrize(
    "url",
    [
        "http://example.com/a",  # not https
        "https://localhost/a",
        "https://127.0.0.1/a",
        "https://169.254.169.254/latest/meta-data",  # cloud metadata
        "https://10.0.0.5/a",
        "https://192.168.1.1/a",
        "https://[::1]/a",
        "https://printer.local/a",
    ],
)
def test_private_and_non_https_hosts_are_refused(url):
    assert lr.public_url(url, resolve=lambda h: ["93.184.216.34"]) is False


def test_a_name_that_resolves_to_a_private_address_is_refused_and_a_public_one_is_not():
    assert lr.public_url("https://evil.example/a", resolve=lambda h: ["10.1.2.3"]) is False
    for url in ("https://127.0.0.1\\@good.example/a", "https://user@good.example/a"):
        assert lr.public_url(url, resolve=lambda h: ["93.184.216.34"]) is False
    assert (
        lr.public_url("https://evil.example/a", resolve=lambda h: ["93.184.216.34", "10.1.2.3"])
        is False
    )
    assert lr.public_url("https://good.example/a", resolve=lambda h: ["93.184.216.34"]) is True

    def boom(h):
        raise OSError("no such host")

    assert lr.public_url("https://nx.example/a", resolve=boom) is False


def test_a_redirect_into_a_private_address_is_not_followed(monkeypatch):
    import requests

    calls = []

    def fake_get(url, **kw):
        calls.append(url)
        return types.SimpleNamespace(
            status_code=302, headers={"location": "https://169.254.169.254/latest"},
            iter_content=lambda n: iter(()), encoding="utf-8",
        )  # fmt: skip

    monkeypatch.setattr(requests, "get", fake_get)
    status, final, text = lr.fetch_page(
        "https://good.example/a", resolve=lambda h: ["93.184.216.34"]
    )
    assert status == 0 and text == "" and calls == ["https://good.example/a"]


def test_a_normal_page_is_fetched_and_a_redirect_between_public_hosts_is_followed(monkeypatch):
    import requests

    def fake_get(url, **kw):
        if url.endswith("/old"):
            return types.SimpleNamespace(status_code=301, headers={"location": "/new"},
                                         iter_content=lambda n: iter(()), encoding="utf-8")  # fmt: skip
        return types.SimpleNamespace(status_code=200, headers={}, iter_content=lambda n: iter([b"<p>hello</p>"]),
                                     encoding="utf-8")  # fmt: skip

    monkeypatch.setattr(requests, "get", fake_get)
    status, final, text = lr.fetch_page(
        "https://good.example/old", resolve=lambda h: ["93.184.216.34"]
    )
    assert (status, final, text) == (200, "https://good.example/new", "<p>hello</p>")


# ---------------------------------------------------------------------------------- grounding
def test_the_quote_must_be_in_the_visible_text_and_typography_is_ignored():
    assert lr.quote_on_page(QUOTE, PAGE)
    curly = "Prompt injection and tool poisoning appeared in 22% of flagged MCP servers."
    assert lr.quote_on_page(curly.upper(), PAGE)  # case and punctuation do not matter
    assert not lr.quote_on_page(
        "Prompt injection appeared in 90% of all MCP servers ever seen.", PAGE
    )
    script_only = "<script>Prompt injection and tool poisoning appeared in 22% of flagged MCP servers</script>"
    assert not lr.quote_on_page(QUOTE, script_only)  # text inside <script> is not visible text
    assert not lr.quote_on_page("22% of flagged MCP", PAGE)  # under ten words


# --------------------------------------------------------------------------------------- merge
def test_an_item_whose_quote_is_on_its_page_is_kept_with_a_stable_id():
    kept, dropped = merge([raw()])
    assert dropped == {} and [i["page_checked"] for i in kept] == [True]
    assert kept[0]["id"].startswith("res-") and kept[0]["id"] == merge([raw()])[0][0]["id"]


def test_an_item_whose_quote_is_not_on_the_page_is_dropped_and_counted():
    """The core guarantee: a model that did not read the page, or invented the quote, adds nothing."""
    kept, dropped = merge([raw(quote="A sentence the page never contained, six words or more.")])
    assert kept == [] and dropped == {"quote not on the page": 1}


def test_unreadable_pages_known_urls_titles_and_repeats_are_dropped():
    held = (set(), {lg_norm("https://www.ox.security/blog/plug-and-pray/")})
    assert merge([raw()], known=held)[1] == {"already in the pipeline": 1}
    same_title = [lr.lg.tokens("Plug and Pray: agents take orders from strangers")]
    assert merge([raw(url="https://other.example/p")], titles=same_title)[1] == {
        "already in the pipeline (title)": 1
    }
    assert merge([raw()], fetch=page_fetch(status=404))[1] == {"page not readable (status 404)": 1}
    kept, dropped = merge([raw(), raw(title="Another title entirely different")])
    assert len(kept) == 1 and dropped == {"duplicate in this pass": 1}


def lg_norm(url):
    return lr.c.normalize_url(url)


def test_a_slow_merge_stops_at_its_time_cap():
    clock = iter([0, 0, 500, 500, 500])
    kept, dropped = merge([raw(), raw(url="https://b.example/p", title="Second different title")],
                          clock=lambda: next(clock))  # fmt: skip
    assert len(kept) == 1 and dropped == {"not checked: merge time cap": 1}


def test_the_stage_file_is_shape_checked(tmp_path):
    f = tmp_path / "stage.json"
    assert lr.load_stage(f) == []  # missing
    f.write_text("not json")
    assert lr.load_stage(f) == []
    f.write_text(json.dumps({"items": "nope"}))
    assert lr.load_stage(f) == []
    f.write_text(json.dumps({"items": [raw(), "junk", {"title": ["list"]}] + [raw()] * 40}))
    assert len(lr.load_stage(f)) == lr.MAX_ITEMS - 1  # the first 16 slots, minus the string one
    assert lr.load_stage(f)[0]["title"].startswith("Plug and Pray")


def test_state_records_the_week_the_cost_and_the_drops_and_keeps_twelve_weeks():
    state = {"version": 1, "weeks": {f"2026-W{n:02d}": {"items": []} for n in range(1, 20)}}
    kept, dropped = merge([raw(), raw(date="2026-11-01")])
    lr.record(state, NOW, kept, dropped, 2, 0.42, "claude-sonnet-5-5")
    assert len(state["weeks"]) == 12 and "2026-W48" in state["weeks"]
    items, meta = lr.current_items(state, NOW)
    assert len(items) == 1 and meta["cost_usd"] == 0.42 and meta["proposed"] == 2
    assert meta["dropped"] == {"date outside the window": 1}


def test_session_cost_reads_the_claude_json_and_never_guesses(tmp_path):
    f = tmp_path / "out.json"
    f.write_text(json.dumps({"total_cost_usd": 1.23456, "result": "x"}))
    assert lr.session_cost(f) == "1.2346"
    for bad in (
        '{"total_cost_usd": -1}',
        '{"total_cost_usd": "1"}',
        '{"total_cost_usd": true}',
        "{}",
        "[]",
        "nope",
    ):
        f.write_text(bad)
        assert lr.session_cost(f) == ""
    assert lr.session_cost(tmp_path / "missing.json") == ""


# ----------------------------------------------------------------------- the list's side of it
def test_research_items_render_in_their_own_section_with_the_cost_note_and_win_over_gap_items():
    res = lr.merge([raw()], NOW, 7, known=(set(), set()), titles=[], fetch=page_fetch())[0][0]
    pick = wl.research_item(res)
    gap = wl.gap_item({"id": "gap-1", "title": "Same page", "url": res["url"] + "?utm=x", "source": "News: X",
                       "date": "2026-11-24", "why": "w", "snippet": "s", "score": 1})  # fmt: skip
    assert wl.drop_duplicates_of([pick], [gap]) == []  # the research item wins
    note = wl.research_note({"model": "m", "cost_usd": 0.5, "kept": 1, "proposed": 3,
                             "dropped": {"quote not on the page": 2}})  # fmt: skip
    text = wl.render([pick], wl.empty_state(), wl.settings({}), NOW, research=note)
    assert (
        "## Found by the weekly research pass (a quote from the page was found on it) (1)" in text
    )
    assert "Learn: Tool descriptions are an instruction channel." in text
    assert "Try: **Read the tool descriptions of your MCP servers**" in text
    assert "1 kept of 3 proposed, cost $0.50; dropped: 2 quote not on the page" in text
    assert "the model's" in text  # says plainly which words are the model's


def test_research_settings_are_coerced_and_printable_for_the_shell():
    r = wl.settings({"weekly": {"research": {"max_usd": "2.5", "max_turns": "30", "enabled": 0}}})[
        "research"
    ]
    assert r["max_usd"] == 2.5 and r["max_turns"] == 30 and r["enabled"] is False
    assert wl.settings({})["research"]["max_usd"] <= 5  # a named, small cap


# ------------------------------------------------------------- run_weekly_research.sh, for real
def _sandbox(tmp_path, claude_body: str, enabled: bool = True) -> dict:
    """A throwaway copy of the scripts the research runner touches, with a stub `claude`."""
    shutil.copytree(
        ROOT / "scripts", tmp_path / "scripts", ignore=shutil.ignore_patterns("__pycache__")
    )
    (tmp_path / ".claude/skills").mkdir(parents=True)
    shutil.copytree(
        ROOT / ".claude/skills/weekly-research", tmp_path / ".claude/skills/weekly-research"
    )
    (tmp_path / "data").mkdir()
    for name in ("taxonomy.yaml",):
        shutil.copy(ROOT / "data" / name, tmp_path / "data" / name)
    cfg = (ROOT / "config.yaml").read_text()
    if not enabled:
        assert "research: {enabled: true" in cfg
        cfg = cfg.replace("research: {enabled: true", "research: {enabled: false", 1)
    (tmp_path / "config.yaml").write_text(cfg)
    stub = tmp_path / "claude_stub.sh"
    stub.write_text("#!/bin/bash\n" + claude_body)
    stub.chmod(0o755)
    return {
        "CLAUDE_BIN": str(stub),
        "SCAN_LOG": str(tmp_path / "log"),
        "PYTHON": shutil.which("python3") or "python3",
    }


def _run(tmp_path, env_extra):
    import os
    import sys

    env = {"PATH": os.environ["PATH"], "HOME": str(tmp_path), **env_extra}
    env["PYTHON"] = sys.executable
    return subprocess.run(
        ["/bin/bash", "scripts/run_weekly_research.sh"], cwd=tmp_path, env=env,
        capture_output=True, text=True, timeout=120,
    )  # fmt: skip


def test_the_runner_records_the_sessions_cost_and_checks_what_it_staged(tmp_path):
    """The stub claude stages one item whose page is unreachable (https on a private address),
    so code must drop it: the plumbing (limits, perl alarm, stage, cost, merge) is real."""
    # The runner is a subprocess, so the suite's frozen clock does not reach it: it judges the
    # item's date against the real week. A fixed date aged out of that window on 2026-12-01 and
    # made every scan PR's required `pytest` check fail, so date the item relative to today.
    from datetime import date, timedelta

    two_days_ago = (date.today() - timedelta(days=2)).isoformat()
    item = json.dumps({"items": [raw(url="https://127.0.0.1/never", date=two_days_ago)]})
    env = _sandbox(
        tmp_path,
        f"echo '{item}' > data/_scan_research_out.json\n"
        'echo "args: $*" >> "$SCAN_LOG.args"\necho \'{"total_cost_usd": 0.42}\'\n',
    )
    res = _run(tmp_path, env)
    assert res.returncode == 0, res.stdout + res.stderr
    state = json.loads((tmp_path / "data/learning_research.json").read_text())
    week = next(iter(state["weeks"].values()))
    # three passes accumulated into one record: each costs 0.42 and proposes the same dead URL
    assert week["cost_usd"] == 1.26 and week["proposed"] == 3 and week["kept"] == 0
    assert week["dropped"] == {"page not readable (status 0)": 3}
    args = (tmp_path / "log.args").read_text()
    # the lockdown reached the session: web read tools, one writable file, no shell
    assert "--tools Read,Write,WebSearch,WebFetch" in args
    # the write is allowed in the Edit(...) form (a Write(...) allow alone was denied in dontAsk
    # mode on the first real runs), and Edit is neither a tool nor denied wholesale
    assert "Edit(data/_scan_research_out.json)" in args and "--permission-mode dontAsk" in args
    first = args.split("args: ")[1]  # the first pass's whole argument list (one record per pass)
    disallowed = first.split("--disallowedTools")[1].split("--max-budget-usd")[0]
    assert '"Edit(**)"' not in first and "Edit" not in disallowed
    assert (
        "--max-budget-usd" in args
        and "--max-turns" in args
        and "Bash" in args.split("--disallowedTools")[1]
    )


def test_a_failing_session_never_fails_the_runner(tmp_path):
    env = _sandbox(tmp_path, "exit 3\n")
    assert _run(tmp_path, env).returncode == 0
    assert "ended with rc 3" in (tmp_path / "log").read_text()


def test_the_runner_is_silent_when_disabled(tmp_path):
    env = _sandbox(tmp_path, "echo SHOULD-NOT-RUN > ran\n", enabled=False)
    res = _run(tmp_path, env)
    assert res.returncode == 0 and not (tmp_path / "ran").exists()
    assert "disabled" in (tmp_path / "log").read_text()


# ================================================ PR #226 audit regressions (Opus, 2026-11-29)
def test_plain_is_bounded_on_hostile_input():
    """Finding 1: 20 KB of "a." took 3.7 s and 80 KB a minute; a run of "@" was cubic."""
    import time

    for hostile in ("a." * 40_000, "@" * 20_000, "a.a.a.a" * 5_000, "x" * 50_000):
        started = time.monotonic()
        lg.plain(hostile)
        assert time.monotonic() - started < 1.0
    assert lg.plain("a long " + "z" * 300 + " word") == "a long word"  # a 300-char token is junk
    # what it always removed, it still removes
    assert (
        lg.plain("see https://evil.example/x and mail me@evil.io or www.evil.xyz now")
        == "see and mail or now"
    )
    assert lg.plain("[click](http://evil.example) <b>`x`</b>") == "click b x /b"


def test_a_large_stage_file_is_not_read_and_a_huge_field_is_cut_before_any_pattern(tmp_path):
    import time

    f = tmp_path / "stage.json"
    f.write_text(json.dumps({"items": [raw(summary="@" * 100_000)]}))
    assert f.stat().st_size > lr.STAGE_MAX_BYTES and lr.load_stage(f) == []
    started = time.monotonic()
    item, why = lr.clean_item(raw(summary="@" * 60_000), "2026-11-22", NOW)
    assert time.monotonic() - started < 1.0 and item is None and why == "missing summary"


def test_the_closing_text_is_cut_before_it_is_sanitized(tmp_path):
    import time

    f = tmp_path / "out.json"
    f.write_text(json.dumps({"subtype": "success", "num_turns": 3, "result": "@" * 200_000}))
    started = time.monotonic()
    line = lr.summarize_session(f)
    assert time.monotonic() - started < 1.0 and line.startswith("[research] ended: subtype=success")


def test_a_trickling_server_is_cut_off_by_the_fetch_deadline(monkeypatch):
    import requests

    ticks = iter(range(0, 1000, 10))  # every clock() call is 10 s later

    class Slow:
        status_code, headers, encoding = 200, {}, "utf-8"

        def iter_content(self, n):
            while True:
                yield b"x"

        def close(self):
            self.closed = True

    monkeypatch.setattr(requests, "get", lambda *a, **k: Slow())
    status, _, text = lr.fetch_page("https://good.example/a", resolve=lambda h: ["93.184.216.34"],
                                    clock=lambda: next(ticks))  # fmt: skip
    assert status == 0 and text == ""


def test_an_unknown_charset_does_not_crash_the_fetch_and_responses_are_closed(monkeypatch):
    import requests

    closed = []

    def fake_get(url, **kw):
        resp = types.SimpleNamespace(
            status_code=200, headers={}, encoding="evil-charset",
            iter_content=lambda n: iter([b"<p>hello</p>"]),
            close=lambda: closed.append(url),
        )  # fmt: skip
        return resp

    monkeypatch.setattr(requests, "get", fake_get)
    status, _, text = lr.fetch_page("https://good.example/a", resolve=lambda h: ["93.184.216.34"])
    assert (status, text) == (200, "<p>hello</p>") and closed == ["https://good.example/a"]
    assert lr._decode(b"hi", "base64") == "hi"  # a non-text codec falls back too


QUOTE12 = "Prompt injection and tool poisoning appeared in 22% of flagged MCP servers."


@pytest.mark.parametrize(
    "html",
    [
        f"<body><footer>{QUOTE12}</footer></body>",
        f"<body><nav>{QUOTE12}</nav></body>",
        f"<body><aside>{QUOTE12}</aside></body>",
        f'<body><div style="display: none">{QUOTE12}</div></body>',
        f"<body><div hidden><p>{QUOTE12}</p></div></body>",
        f'<body><p aria-hidden="true">{QUOTE12}</p></body>',
        f"<body><template><p>{QUOTE12}</p></template></body>",
    ],
)
def test_boilerplate_and_hidden_text_cannot_ground_a_quote(html):
    """Finding 4: footers, nav, hidden elements and templates are not the article."""
    assert not lr.quote_on_page(QUOTE12, html)


def test_visible_article_text_still_grounds_a_quote_including_inside_a_form():
    assert lr.quote_on_page(
        QUOTE12, f"<body><nav>menu</nav><form><article><p>{QUOTE12}</p></article></form></body>"
    )
    # a hidden element closes properly: text after it is visible again
    html = f"<body><div hidden>secret</div><p>{QUOTE12}</p></body>"
    assert lr.quote_on_page(QUOTE12, html)


def test_the_quote_must_match_whole_words_and_be_long_enough():
    page = f"<p>xx {QUOTE12} yy</p>"
    assert lr.quote_on_page(QUOTE12, page)
    assert not lr.quote_on_page(
        "rompt injection and tool poisoning appeared in 22% of flagged MCP server", page
    )
    assert not lr.quote_on_page(
        "Prompt injection and tool poisoning appeared in 22%", page
    )  # 8 words


def test_the_pages_own_date_must_agree_with_the_models():
    meta = '<meta property="article:published_time" content="2026-11-23T08:00:00Z">'
    ld = '<script type="application/ld+json">{"datePublished": "2026-11-23"}</script>'
    tag = '<time datetime="2026-11-23">Nov 23</time>'
    for html in (meta, ld, tag):
        assert lr.page_date(html) == "2026-11-23"
        assert lr.date_matches("2026-11-24", html) == (True, True)
        assert lr.date_matches("2026-11-29", html) == (False, True)
    assert lr.date_matches("2026-11-29", "<p>no date here</p>") == (True, False)
    # in merge: a mismatched date drops the item, a missing one keeps it flagged
    stale = PAGE + '<meta property="article:published_time" content="2026-05-01">'
    assert merge([raw()], fetch=page_fetch(stale))[1] == {"date not the page's date": 1}
    kept, _ = merge([raw()])
    assert kept[0]["date_checked"] is False
    kept, _ = merge([raw()], fetch=page_fetch(PAGE + meta))
    assert kept[0]["date_checked"] is True


def test_state_records_are_revalidated_when_read_back():
    """Finding 2: the state file is a tracked data file; whatever is in it is re-sanitized."""
    good = merge([raw()])[0][0]
    forged = {
        **good,
        "title": "[click](https://evil.example/p) <img src=x>",
        "summary": "ok " + "@" * 5000,
    }
    state = {"weeks": {lr.week_id(NOW): {"items": [forged, {**good, "page_checked": False},
                                                   {**good, "url": "http://insecure.example/a"},
                                                   {**good, "url": "https://x.io/a b"}, "junk"]}}}  # fmt: skip
    items, _ = lr.current_items(state, NOW)
    assert len(items) == 1
    shown = items[0]["title"] + items[0]["summary"]
    assert (
        not any(ch in shown for ch in "[]()<>")
        and "evil" not in shown
        and len(items[0]["summary"]) <= 280
    )


def test_the_scan_session_cannot_write_the_learn_files():
    text = (ROOT / "scripts/scan_containment.sh").read_text()
    scan = text[text.index("SETTINGS='") : text.index("RESEARCH_STAGE=")]
    assert '"Edit(data/learning_*.json)"' in scan.split("RESEARCH_STAGE")[0]
    research = text[text.index("RESEARCH_SETTINGS=") :]
    assert "Glob" not in text.split("RESEARCH_TOOLS=")[1].splitlines()[0]
    assert '"Read(data/_*)"' not in research  # it also blocked the session's own stage file
    for rule in ('"Read(.claude/**)"', '"Read(data/_scan.log)"', '"Read(**/.env*)"', '"Bash(*)"'):
        assert rule in research


def test_the_wall_clock_alarm_kills_claude_itself(tmp_path):
    """Finding 3: claude was a child of the alarmed shell and survived it as an orphan."""
    import os
    import time

    env = _sandbox(tmp_path, 'echo $$ > "$PWD/claude.pid"\nexec sleep 60\n')
    env["RESEARCH_WALL_S"] = "2"
    started = time.monotonic()
    res = _run(tmp_path, env)
    assert res.returncode == 0 and time.monotonic() - started < 30
    pid = int((tmp_path / "claude.pid").read_text())
    time.sleep(0.5)
    with pytest.raises(ProcessLookupError):
        os.kill(pid, 0)  # the process that was claude is gone


def test_a_done_cycle_is_not_run_again_and_a_retry_gets_its_saved_items_back(tmp_path):
    """Audit re-check: a same-day retry resets the worktree; it must neither start a second
    capped session nor lose the first one's verified items."""
    env = _sandbox(tmp_path, "echo ran >> ran\necho '{\"total_cost_usd\": 0.1}'\n")
    assert _run(tmp_path, env).returncode == 0
    state = tmp_path / "data/learning_research.json"
    assert state.exists()
    state.unlink()  # the retry's reset worktree
    assert _run(tmp_path, env).returncode == 0
    assert (tmp_path / "ran").read_text().split() == ["ran"] * 3  # the three passes, once
    assert (
        "already ran for" in (tmp_path / "log").read_text()
        and "restored its saved items" in (tmp_path / "log").read_text()
    )
    assert state.exists()


def test_a_pass_that_never_finished_may_retry_twice_per_cycle_and_no_more(tmp_path):
    env = _sandbox(tmp_path, "echo ran >> ran\nexit 3\n")
    for _ in range(4):
        assert _run(tmp_path, env).returncode == 0
    assert (tmp_path / "ran").read_text().split() == ["ran"] * 6  # two attempts x three passes
    assert "two attempts already made for" in (tmp_path / "log").read_text()
    assert not (
        tmp_path / ".local/share/awesomesec-runner/research-cycle"
    ).exists()  # never marked done


def test_the_cycle_covers_the_list_day_and_its_catch_up_days():
    """Sunday-Wednesday are one cycle: a Monday catch-up finds Sunday's items, and the next
    Sunday starts a new cycle (a plain ISO week split them)."""
    cycles = {d: lr.week_id(d) for d in ("2026-11-29", "2026-11-30", "2026-12-01", "2026-12-02")}
    assert set(cycles.values()) == {"2026-W48"}
    assert lr.week_id("2026-12-03") == "2026-W49" and lr.week_id("2026-12-06") == "2026-W49"
    good = merge([raw()])[0][0]
    state = lr.record({"weeks": {}}, "2026-11-29", [good], {}, 1, 0.3, "m")
    assert [i["id"] for i in lr.current_items(state, "2026-11-30")[0]] == [good["id"]]
    assert lr.current_items(state, "2026-12-06")[0] == []


def test_a_page_with_no_closing_head_tag_is_not_blanked():
    html = f"<html><head><title>t</title><body><article><p>{QUOTE12}</p></article></body></html>"
    assert lr.quote_on_page(QUOTE12, html)


def test_page_parsing_stays_linear_on_hostile_pages():
    import time

    pages = [
        "<p>" * 4000 + "</q>" * 4000 + f"<p>{QUOTE12}</p>",
        "<time " * 20_000,
        "<div>" * 5000 + f"<p>{QUOTE12}</p>",
        "<aside>" * 3000,
        "<time datetime=" * 20_000,
    ]
    for html in pages:
        started = time.monotonic()
        lr.quote_on_page(QUOTE12, html)
        lr.page_date(html)
        assert time.monotonic() - started < 2.0, html[:20]


def test_the_note_under_the_list_survives_garbage_in_the_state_file():
    note = wl.research_note(
        {"model": "[x](https://evil.example) <b>", "cost_usd": "abc", "kept": "many", "proposed": None,
         "dropped": {"[a](http://evil.example)": "lots", "ok": 2}}
    )  # fmt: skip
    assert "evil" not in note and "[" not in note and "<" not in note
    assert "cost not recorded" in note and "0 kept of 0 proposed" in note


def test_the_state_file_is_written_atomically(tmp_path, monkeypatch):
    import os

    target = tmp_path / "state.json"
    lr.save_atomic(target, {"version": 1, "weeks": {}})
    assert json.loads(target.read_text())["version"] == 1 and not list(tmp_path.glob("*.tmp"))

    def boom(*a, **k):
        raise OSError("killed")

    monkeypatch.setattr(os, "replace", boom)
    with pytest.raises(OSError):
        lr.save_atomic(target, {"version": 2, "weeks": {}})
    assert json.loads(target.read_text())["version"] == 1  # the old file is intact, never truncated


def test_a_first_run_prints_no_shell_errors(tmp_path):
    """The attempts file does not exist on a first run; reading it must be silent."""
    env = _sandbox(tmp_path, "echo '{\"total_cost_usd\": 0.1}'\n")
    res = _run(tmp_path, env)
    assert res.returncode == 0 and "No such file" not in res.stdout + res.stderr


# ===================================================== three focused passes (Rohan, 2026-11-29)
def test_passes_are_validated_and_default_to_three():
    cfg = wl.settings({})["research"]
    assert [p["name"] for p in cfg["passes"]] == ["incidents", "research", "standards"]
    messy = [
        {"name": "Bad Name", "focus": "x"},
        {"name": "ok-1", "focus": "  two\n lines\t here "},
        {"name": "empty", "focus": ""},
        "junk",
        {"name": "a" * 40, "focus": "long name"},
    ] + [{"name": f"p{i}", "focus": "f"} for i in range(9)]
    bad = wl.settings({"weekly": {"research": {"passes": messy}}})["research"]["passes"]
    assert bad[0] == {"name": "ok-1", "focus": "two lines here"} and len(bad) == wl.MAX_PASSES
    nonsense = wl.settings({"weekly": {"research": {"passes": "nonsense"}}})["research"]["passes"]
    assert nonsense[0]["name"] == "incidents"


def test_the_passes_print_one_tab_separated_line_each(capsys):
    assert wl.main(["--research-passes"]) == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == 3 and all(line.count("\t") == 1 for line in lines)


def test_a_later_pass_accumulates_into_the_cycles_record():
    first = merge([raw()])[0]
    state = lr.record({"weeks": {}}, NOW, first, {"a": 1}, 2, 0.4, "m")
    prev = state["weeks"][lr.week_id(NOW)]
    other = raw(url="https://other.example/p", title="A different second article title")
    second = merge([other])[0]
    items, dropped, proposed, cost = lr.combine(prev, second, {"a": 2, "b": 1}, 3, 0.5)
    assert [i["url"] for i in items] == [first[0]["url"], "https://other.example/p"]
    assert dropped == {"a": 3, "b": 1} and proposed == 5 and cost == 0.9
    assert lr.combine(None, second, {"b": 1}, 3, 0.5) == (second, {"b": 1}, 3, 0.5)
    # unknown only when every pass's cost was unknown
    assert lr.combine({"cost_usd": None, "items": []}, [], {}, 0, None)[3] is None
    assert lr.combine({"cost_usd": None, "items": []}, [], {}, 0, 0.3)[3] == 0.3


def test_the_runner_runs_each_pass_with_its_own_focus(tmp_path):
    body = 'echo "args: $*" >> "$SCAN_LOG.args"\necho \'{"total_cost_usd": 0.1}\'\n'
    env = _sandbox(tmp_path, body)
    assert _run(tmp_path, env).returncode == 0
    args = (tmp_path / "log.args").read_text()
    for name in ("incidents", "research", "standards"):
        assert f'This pass is "{name}"' in args
    assert "Attacks and incidents" in args and "Papers, tools and repos" in args
    assert "Standards, vendor controls" in args
    log = (tmp_path / "log").read_text()
    assert log.count("starting:") == 3 and "pass incidents starting" in log
    assert (tmp_path / "data/_scan_research_result.standards.json").exists()


# ============================================ PR #227 audit: per-pass progress and total time cap
def test_a_retry_runs_only_the_pass_that_failed_and_adds_to_the_record(tmp_path):
    """A pass that fails in the middle must not make the retry pay for the finished ones again,
    and the retry adds to the restored record instead of replacing it."""
    body = (
        'n=$(cat "$PWD/count" 2>/dev/null || echo 0); n=$((n+1)); echo $n > "$PWD/count"\n'
        'echo "args: $*" >> "$SCAN_LOG.args"\necho ran >> ran\n'
        '[ "$n" = 2 ] && exit 3\n'
        "echo '{\"total_cost_usd\": 0.1}'\n"
    )
    env = _sandbox(tmp_path, body)
    assert _run(tmp_path, env).returncode == 0  # attempt 1: passes 1 and 3 finish, 2 fails
    state = tmp_path / "data/learning_research.json"
    state.unlink()  # the retry's reset worktree
    assert _run(tmp_path, env).returncode == 0  # attempt 2: only the failed pass runs
    assert (tmp_path / "ran").read_text().split() == ["ran"] * 4
    args = (tmp_path / "log.args").read_text()
    assert args.count('This pass is "research"') == 2  # the failed one, twice
    assert (
        args.count('This pass is "incidents"') == 1 and args.count('This pass is "standards"') == 1
    )
    week = next(iter(json.loads(state.read_text())["weeks"].values()))
    assert week["cost_usd"] == 0.3  # 0.1 + 0.1 from attempt 1, 0.1 added by the retry
    done = (tmp_path / ".local/share/awesomesec-runner/research-cycle").read_text().strip()
    assert done.startswith("20")  # every pass done: the cycle marker is written
    assert _run(tmp_path, env).returncode == 0
    assert (tmp_path / "ran").read_text().split() == ["ran"] * 4  # nothing runs again


def test_no_new_pass_starts_after_the_total_time_cap_and_a_retry_runs_the_rest(tmp_path):
    env = _sandbox(tmp_path, "sleep 2\necho ran >> ran\necho '{\"total_cost_usd\": 0.1}'\n")
    capped = {**env, "RESEARCH_TOTAL_S": "1"}
    assert _run(tmp_path, capped).returncode == 0
    assert (tmp_path / "ran").read_text().split() == ["ran"]  # one pass, then the cap
    assert "total time cap (1s) reached before pass" in (tmp_path / "log").read_text()
    (tmp_path / "data/learning_research.json").unlink()
    assert _run(tmp_path, env).returncode == 0  # the retry has the default total: the other two
    assert (tmp_path / "ran").read_text().split() == ["ran"] * 3


def test_a_pass_name_is_used_once_and_combine_survives_a_tampered_record():
    twice = [
        {"name": "a", "focus": "one"},
        {"name": "a", "focus": "two"},
        {"name": "b", "focus": "x"},
    ]
    got = wl.settings({"weekly": {"research": {"passes": twice}}})["research"]["passes"]
    assert [p["name"] for p in got] == ["a", "b"] and got[0]["focus"] == "one"
    tampered = {
        "items": [],
        "dropped": {"x": "lots", "y": -3, "ok": 2},
        "proposed": "many",
        "cost_usd": True,
    }
    items, dropped, proposed, cost = lr.combine(tampered, [], {"ok": 1}, 4, 0.5)
    assert dropped == {"ok": 3} and proposed == 4 and cost == 0.5 and items == []
    assert wl.settings({})["research"]["total_s"] == 2700

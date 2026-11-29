"""The weekly research pass's code side (scripts/learn_research.py, run_weekly_research.sh):
what reaches the list is what code verified, never what the model said. Offline: the page
fetcher and the DNS resolver are injected; the shell test uses a stub `claude`."""

from __future__ import annotations

import json
import shutil
import subprocess
import types
from pathlib import Path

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
    assert not lr.quote_on_page("22% of flagged MCP", PAGE)  # under six words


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
    assert "## Found by the weekly research pass (page checked by code) (1)" in text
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
    item = json.dumps({"items": [raw(url="https://127.0.0.1/never")]})
    env = _sandbox(
        tmp_path,
        f"echo '{item}' > data/_scan_research_out.json\n"
        'echo "args: $*" >> "$SCAN_LOG.args"\necho \'{"total_cost_usd": 0.42}\'\n',
    )
    res = _run(tmp_path, env)
    assert res.returncode == 0, res.stdout + res.stderr
    state = json.loads((tmp_path / "data/learning_research.json").read_text())
    week = next(iter(state["weeks"].values()))
    assert week["cost_usd"] == 0.42 and week["proposed"] == 1 and week["kept"] == 0
    assert week["dropped"] == {"page not readable (status 0)": 1}
    args = (tmp_path / "log.args").read_text()
    # the lockdown reached the session: web read tools, one writable file, no shell
    assert "--tools Read,Write,Glob,Grep,WebSearch,WebFetch" in args
    # the write is allowed in the Edit(...) form (a Write(...) allow alone was denied in dontAsk
    # mode on the first real runs), and Edit is neither a tool nor denied wholesale
    assert "Edit(data/_scan_research_out.json)" in args and "--permission-mode dontAsk" in args
    assert '"Edit(**)"' not in args and "Edit" not in args.split("--disallowedTools")[1]
    assert (
        "--max-budget-usd" in args
        and "--max-turns" in args
        and "Bash" in args.split("--disallowedTools")[1]
    )


def test_a_failing_session_never_fails_the_runner(tmp_path):
    env = _sandbox(tmp_path, "exit 3\n")
    assert _run(tmp_path, env).returncode == 0
    assert "session ended with rc 3" in (tmp_path / "log").read_text()


def test_the_runner_is_silent_when_disabled(tmp_path):
    env = _sandbox(tmp_path, "echo SHOULD-NOT-RUN > ran\n", enabled=False)
    res = _run(tmp_path, env)
    assert res.returncode == 0 and not (tmp_path / "ran").exists()
    assert "disabled" in (tmp_path / "log").read_text()

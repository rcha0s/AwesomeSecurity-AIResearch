"""The weekly learn-and-try list (scripts/weekly_learn.py, ISA F13): selection, tiers, the
state that makes it iterate, rendering, and the wrapper wiring. No network, no model."""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest
import weekly_learn as wl

NOW = "2026-11-29"  # a Sunday, ISO week 48
LEARNING = {
    "proof_hosts": ["github.com", "arxiv.org"],
    "goals": [
        {"id": "evals", "name": "Evals", "domains": [], "keywords": ["eval", "evals"]},
        {
            "id": "sec",
            "name": "AI security depth",
            "domains": ["ais.agent-security"],
            "keywords": [],
        },
    ],
}
CFG = wl.settings({})


def row(i: str, **over) -> dict:
    base = {
        "id": i,
        "story_id": f"s-{i}",
        "topic": "ai-security",
        "domain_id": "ais.agent-security",
        "title": f"Finding {i}",
        "url": f"https://example.com/{i}",
        "takeaway": "Run the check before you trust the agent.",
        "summary": "A summary.",
        "published": "2026-11-26",
        "updated": "",
        "composite": 50,
        "verified": True,
        "kind": "story",
        "corroborators": [],
        "lessons": [],
        "actionable": {"title": "Do the thing", "detail": "Run it on your own data."},
    }
    base.update(over)
    return base


def pick(rows, state=None, now=NOW):
    cands = wl.candidates(rows, LEARNING, CFG, now)
    return wl.select(cands, state or wl.empty_state(), CFG, now), cands


def test_a_row_with_proof_and_a_step_is_try_a_step_alone_understand_a_bare_brief_watch():
    proofed = row("a", url="https://github.com/acme/tool")
    bare = row("b")
    brief = row("c", actionable=None, lessons=[], lane="news")
    tiers = {
        i["row"]["id"]: i["tier"] for i in wl.candidates([proofed, bare, brief], LEARNING, CFG, NOW)
    }
    assert tiers == {"a": "try", "b": "understand", "c": "watch"}


def test_only_verified_non_advisory_ai_topics_in_the_window_qualify():
    rows = [
        row("ok"),
        row("unverified", verified=False),
        row("advisory", kind="advisory"),
        row("old", published="2026-10-01"),
        row("product", topic="product-security", domain_id="ps.appsec"),
        row("untitled", title=""),
    ]
    assert [i["row"]["id"] for i in wl.candidates(rows, LEARNING, CFG, NOW)] == ["ok"]


def test_a_goal_match_admits_a_product_security_row():
    goal = row("eval", topic="product-security", domain_id="ps.appsec", title="A new evals harness")
    assert [i["row"]["id"] for i in wl.candidates([goal], LEARNING, CFG, NOW)] == ["eval"]


def test_ranking_goals_then_proof_then_parties_then_composite():
    plain = row("plain", composite=90)
    goal = row("goal", domain_id="ais.agent-security", composite=10)
    other = row("other", domain_id="air.agents", topic="ai-research", composite=99)
    order = [i["row"]["id"] for i in wl.candidates([plain, other, goal], LEARNING, CFG, NOW)]
    assert order[0] in ("goal", "plain") and order.index("other") == 2


def test_one_item_per_story():
    rows = [row("a", story_id="same"), row("b", story_id="same")]
    assert len(wl.candidates(rows, LEARNING, CFG, NOW)) == 1


def test_tried_and_skipped_never_return_and_queued_stays_listed():
    state = wl.empty_state()
    picks, _ = pick([row("a"), row("b"), row("c")])
    state = wl.remember(state, picks, NOW)
    state["marks"] = {
        "a": {"status": "tried"},
        "b": {"status": "skip"},
        "c": {"status": "queued", "note": "after the offsite"},
    }
    later = "2026-12-06"
    nxt = wl.select(
        wl.candidates([row("a"), row("b"), row("c")], LEARNING, CFG, "2026-12-05"),
        state,
        CFG,
        later,
    )
    # marked items leave the weekly picks; a queued one is listed in its own section
    assert not {i["row"]["id"] for i in nxt} & {"a", "b", "c"}
    text = wl.render([], state, CFG, later)
    assert "## Queued (1)" in text and "after the offsite" in text and "Finding c" in text


def test_an_unmarked_item_drops_after_carry_weeks_and_new_ones_replace_it():
    state = wl.empty_state()
    rows = [row("old"), row("new", composite=1)]
    for now in ("2026-11-15", "2026-11-22"):  # two earlier weeks list it
        state = wl.remember(
            state, wl.select(wl.candidates(rows[:1], LEARNING, CFG, now), state, CFG, now), now
        )
    third = wl.select(wl.candidates(rows, LEARNING, CFG, "2026-11-29"), state, CFG, "2026-11-29")
    assert [i["row"]["id"] for i in third] == ["new"]


def test_rerunning_the_same_week_does_not_age_its_own_items():
    state = wl.empty_state()
    first = wl.select(wl.candidates([row("a")], LEARNING, CFG, NOW), state, CFG, NOW)
    state = wl.remember(state, first, NOW)
    again = wl.select(wl.candidates([row("a")], LEARNING, CFG, NOW), state, CFG, NOW)
    assert [i["row"]["id"] for i in again] == ["a"]


def test_the_cap_and_the_watch_ceiling():
    cfg = {**CFG, "max": 4}
    watch = [row(f"w{i}", actionable=None, lessons=[], composite=90 - i) for i in range(6)]
    good = [row(f"g{i}", composite=10 - i) for i in range(2)]
    cands = wl.candidates(watch + good, LEARNING, cfg, NOW)
    out = wl.select(cands, wl.empty_state(), cfg, NOW)
    assert len(out) == 4 and sum(1 for i in out if i["tier"] == "watch") <= 2


def test_a_corrupt_state_file_reads_as_empty(tmp_path):
    bad = tmp_path / "s.json"
    bad.write_text('{"weeks": [1], "marks": {"x": {"status": "bogus"}, "y": {"status": "tried"}}}')
    state = wl.load_state(bad)
    assert state["weeks"] == {} and list(state["marks"]) == ["y"]
    bad.write_text("not json")
    assert wl.load_state(bad) == wl.empty_state()


def test_the_state_never_grows_past_its_cap_and_keeps_queued_items():
    state = wl.empty_state()
    state["marks"]["keep"] = {"status": "queued"}
    state["items"]["keep"] = {"first_week": "2020-W01", "title": "t", "url": "https://x/y"}
    for n in range(wl.STATE_ITEMS_MAX + 20):
        state["items"][f"i{n}"] = {"first_week": f"2026-W{(n % 50) + 1:02d}"}
    wl.remember(state, [], NOW)
    assert len(state["items"]) <= wl.STATE_ITEMS_MAX + 1 and "keep" in state["items"]


def test_markdown_is_plain_and_escapes_titles():
    hostile = row("x", title="A [bad] (title) with ]( link", url="https://example.com/a b(c)")
    picks, _ = pick([hostile])
    text = wl.render(picks, wl.empty_state(), CFG, NOW)
    assert (
        "[A (bad) (title) with ]( link]" not in text
        and "](https://example.com/a%20b%28c%29)" in text
    )
    assert "## Understand (1)" in text and "id `x`" in text


def test_an_empty_week_says_so():
    assert "Nothing new cleared the filters this week." in wl.render([], wl.empty_state(), CFG, NOW)


def test_is_due_follows_the_weekday_and_the_override(monkeypatch):
    sunday = datetime(2026, 11, 29, tzinfo=UTC)
    monday = datetime(2026, 11, 30, tzinfo=UTC)
    monkeypatch.delenv("LEARN_WEEKDAY", raising=False)
    assert wl.is_due(CFG, sunday) and not wl.is_due(CFG, monday)
    assert wl.is_due(CFG, monday, override="0") and wl.is_due(CFG, monday, override="any")


def test_a_skipped_weekday_is_made_up_within_three_days_and_not_otherwise(monkeypatch):
    """A Sunday scan that was skipped or failed must not cost the week (review L5), but the
    catch-up is bounded: the runner sees state only after a scan PR merges, so an unbounded
    one would open a second PR a day while a PR waits for a human."""
    monkeypatch.delenv("LEARN_WEEKDAY", raising=False)
    monday = datetime(2026, 11, 30, tzinfo=UTC)
    thursday = datetime(2026, 12, 3, tzinfo=UTC)
    fresh = {"weeks": {"2026-W48": {"generated": "2026-11-29"}}}
    stale = {"weeks": {"2026-W46": {"generated": "2026-11-15"}}}
    assert not wl.is_due(CFG, monday, state=fresh)  # written yesterday: not due on Monday
    assert wl.is_due(CFG, monday, state=stale)  # nothing for 15 days: made up on Monday
    assert not wl.is_due(CFG, thursday, state=stale)  # more than 3 days past: wait for Sunday
    assert not wl.is_due(CFG, monday, state=wl.empty_state())  # empty or unreadable: never off-day
    assert not wl.is_due(CFG, monday)  # without state the weekday rule alone applies


def test_a_normal_sundays_list_whose_pr_has_not_merged_does_not_fire_again_on_monday(monkeypatch):
    """State is read from main: Sunday D wrote the list, Sunday D+7's PR is still open, so on
    Monday D+8 main's state is 8 days old. That must not open a second PR."""
    monkeypatch.delenv("LEARN_WEEKDAY", raising=False)
    monday_after_next_sunday = datetime(2026, 12, 7, tzinfo=UTC)
    state = {"weeks": {"2026-W48": {"generated": "2026-11-29"}}}  # 8 days before that Monday
    assert not wl.is_due(CFG, monday_after_next_sunday, state=state)


def _run_hook(tmp_path, due_rc, run_rc=0, backfill="", out="LIST MESSAGE", research_rc=0, slot=""):
    """Run the real weekly_learn() function from run_scan_local.sh against stub scripts. The
    stub research runner appends `research` to `order`, the stub list builder `list`."""
    import subprocess

    root = Path(__file__).resolve().parent.parent
    text = (root / "scripts/run_scan_local.sh").read_text()
    func = text[
        text.index("weekly_learn() {") : text.index("\n}\n", text.index("weekly_learn() {")) + 3
    ]
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/weekly_learn.py").write_text(
        "import sys\n"
        f"if '--due' in sys.argv: sys.exit({due_rc})\n"
        f"open('order', 'a').write('list\\n'); print({out!r}); sys.exit({run_rc})\n"
    )
    (tmp_path / "scripts/run_weekly_research.sh").write_text(
        f"echo research >> order\nexit {research_rc}\n"
    )
    # run_scan_local.sh runs under `set -Eeuo pipefail`: the hook must behave under it
    script = f'set -Eeuo pipefail\nDIGEST_MSG="digest."\nBACKFILL="{backfill}"\nLOG={tmp_path}/log\n{func}\nweekly_learn\necho "[$DIGEST_MSG]"\n'
    if slot:  # unset (the default) is how every run before the second scan looked
        script = f"SCAN_SLOT={slot}\n{script}"
    res = subprocess.run(
        ["/bin/bash", "-c", script],
        cwd=tmp_path,
        env={"PATH": "/usr/bin:/bin", "PYTHON": sys.executable},
        capture_output=True,
        text=True,
    )
    return res.stdout.strip(), (tmp_path / "log").read_text() if (tmp_path / "log").exists() else ""


def test_the_wrapper_hook_adds_its_message_only_when_due(tmp_path):
    out, _ = _run_hook(tmp_path, due_rc=0)
    assert out.endswith("[digest. LIST MESSAGE]")
    # the research pass runs first, so the list it builds can include the pass's items
    assert (tmp_path / "order").read_text().split() == ["research", "list"]


def test_the_second_daily_scan_runs_no_research_pass_and_no_list(tmp_path):
    """budget.daily_runs: 2 (2026-12-08): slot 2 must not pay for a second research pass."""
    (tmp_path / "one").mkdir()
    out, _ = _run_hook(tmp_path / "one", due_rc=0, slot="1")
    assert (tmp_path / "one" / "order").read_text().split() == ["research", "list"]
    (tmp_path / "two").mkdir()
    out, _ = _run_hook(tmp_path / "two", due_rc=0, slot="2")
    assert out == "[digest.]" and not (tmp_path / "two" / "order").exists()


def test_a_failing_research_pass_never_stops_the_list(tmp_path):
    out, log = _run_hook(tmp_path, due_rc=0, research_rc=1)
    assert (
        out.endswith("[digest. LIST MESSAGE]") and "weekly research failed (ignored)" in out + log
    )
    assert (tmp_path / "order").read_text().split() == ["research", "list"]


def test_research_never_runs_off_day_or_for_a_backfill(tmp_path):
    (tmp_path / "a").mkdir()
    _run_hook(tmp_path / "a", due_rc=1)
    (tmp_path / "b").mkdir()
    _run_hook(tmp_path / "b", due_rc=0, backfill="2026-09-09..2026-09-16")
    assert not (tmp_path / "a/order").exists() and not (tmp_path / "b/order").exists()


def test_the_wrapper_hook_is_silent_when_not_due_and_loud_when_it_crashes(tmp_path):
    (tmp_path / "a").mkdir()
    out, log = _run_hook(tmp_path / "a", due_rc=1)
    assert out.endswith("[digest.]") and "crashed" not in log + out
    (tmp_path / "b").mkdir()
    out, log = _run_hook(tmp_path / "b", due_rc=2)
    assert out.endswith("[digest.]") and "weekly learn --due crashed (rc 2" in out + log


def test_a_failing_list_build_is_logged_and_never_stops_the_scan(tmp_path):
    out, log = _run_hook(tmp_path, due_rc=0, run_rc=3)
    assert "weekly learn list failed (ignored)" in out + log


def test_the_wrapper_hook_never_runs_for_a_backfill_chunk(tmp_path):
    out, _ = _run_hook(tmp_path, due_rc=0, backfill="2026-09-09..2026-09-16")
    assert out.endswith("[digest.]")


def test_week_id_is_iso():
    assert wl.week_id("2026-11-29") == "2026-W48" and wl.week_id("2026-12-28") == "2026-W53"


def test_mark_refuses_an_unknown_id_and_records_a_known_one(tmp_path, monkeypatch):
    monkeypatch.setattr(wl, "STATE_FILE", tmp_path / "state.json")
    assert wl.cmd_mark("nope", "tried", "") == 1
    state = wl.remember(wl.empty_state(), pick([row("a")])[0], NOW)
    wl.c.save_json(tmp_path / "state.json", state)
    assert wl.cmd_mark("a", "queued", "  try   on friday ") == 0
    saved = wl.load_state(tmp_path / "state.json")
    assert (
        saved["marks"]["a"]["status"] == "queued" and saved["marks"]["a"]["note"] == "try on friday"
    )


def test_the_wrapper_builds_the_list_weekly_and_softly():
    text = (Path(__file__).resolve().parent.parent / "scripts/run_scan_local.sh").read_text()
    assert "weekly_learn.py --due" in text and "weekly learn list failed (ignored)" in text
    assert text.count("\n  weekly_learn\n") == 1  # called once, beside weekly_digest


def test_the_config_block_parses():
    import common as c

    cfg = wl.settings(c.load_config().learning)
    assert cfg["days"] >= 1 and cfg["max"] >= 1 and cfg["topics"]


@pytest.mark.parametrize("bad", ["weekday", "days"])
def test_settings_coerce_numbers(bad):
    assert wl.settings({"weekly": {bad: "3"}})[bad] == 3

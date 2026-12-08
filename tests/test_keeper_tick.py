"""Tests for scan_keeper.tick and the keeper launchd plist (2026-12-08).

GitHub runs automerge.yml's */30 cron every 8 to 10 hours, so the tick starts it (and
reopens and merges, under the keeper's existing rules) from the Mac every 10 minutes.
"""

from __future__ import annotations

import os
import plistlib
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
import scan_keeper as sk

SHA = "a" * 40
NOW = datetime(2026, 12, 8, 20, 0, tzinfo=UTC)
INSTALLER = Path(__file__).resolve().parent.parent / "scripts" / "install_launchd.sh"


def facts(**over) -> sk.Facts:
    base = dict(
        number=256, sha=SHA, age_h=0.5, guard_ok=True, guard_reasons=(), refused=(),
        gate_stalled=False, pytest="success", conflicts=False, behind=False,
        reopened=False, merge_tried=False, fix_pr=0, fixes_left=3, merge_enabled=True,
    )  # fmt: skip
    base.update(over)
    return sk.Facts(**base)


@pytest.fixture(autouse=True)
def keeper_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("KEEPER_DIR", str(tmp_path / "keeper"))
    return tmp_path / "keeper"


def run_row(runs):
    return {"workflow_runs": runs}


def automerge_runs(monkeypatch, runs):
    """am.gh answers the runs listing, and records every other call."""
    calls: list = []

    def fake(path, *args):
        if path.endswith("/runs?per_page=5"):
            return run_row(runs)
        calls.append((path, args))
        return None

    monkeypatch.setattr(sk.am, "gh", fake)
    return calls


def finished(minutes_ago):
    made = (NOW - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return {"status": "completed", "created_at": made}


# --- who owes the next step ----------------------------------------------------
@pytest.mark.parametrize(
    "over, action, owes",
    [
        (dict(conflicts=True), "wait", True),  # automerge rebuilds it
        (dict(behind=True), "wait", True),  # automerge updates the branch
        (dict(), "wait", True),  # green, waiting to be judged or merged
        (dict(pytest="pending"), "wait", False),  # a test is running: nothing to start
        (dict(conflicts=True), "report", False),
        (dict(), "merge", False),
        (dict(pytest="missing"), "reopen", False),
    ],
)
def test_automerge_owes(over, action, owes):
    assert sk.automerge_owes(facts(**over), action) is owes


# --- the dispatch -------------------------------------------------------------
def test_dispatch_starts_automerge_on_main_and_counts_it(monkeypatch):
    calls = automerge_runs(monkeypatch, [finished(30)])
    assert sk.dispatch_automerge(sk.REPO, NOW) == "dispatched automerge.yml"
    assert calls == [
        (
            f"repos/{sk.REPO}/actions/workflows/automerge.yml/dispatches",
            ("-X", "POST", "-f", "ref=main"),
        )
    ]
    assert sk.load_state(NOW)["dispatches"] == 1


def test_no_dispatch_while_a_run_is_queued_or_going(monkeypatch):
    calls = automerge_runs(monkeypatch, [finished(30), {"status": "in_progress", "created_at": ""}])
    assert "queued or running" in sk.dispatch_automerge(sk.REPO, NOW)
    assert calls == []


def test_no_dispatch_right_after_a_run(monkeypatch):
    calls = automerge_runs(monkeypatch, [finished(3)])
    assert "less than 8 minutes" in sk.dispatch_automerge(sk.REPO, NOW)
    assert calls == []


def test_a_day_has_a_dispatch_limit(monkeypatch):
    calls = automerge_runs(monkeypatch, [finished(30)])
    state = sk.load_state(NOW)
    state["dispatches"] = sk.DISPATCHES_PER_DAY
    sk.save_state(state)
    assert "already today" in sk.dispatch_automerge(sk.REPO, NOW)
    assert calls == []


def test_the_dispatch_count_restarts_on_a_new_day(monkeypatch):
    automerge_runs(monkeypatch, [])
    state = sk.load_state(NOW)
    state["dispatches"] = 5
    sk.save_state(state)
    assert sk.load_state(NOW + timedelta(days=1))["dispatches"] == 0


# --- report once ----------------------------------------------------------------
def test_a_report_is_logged_once_per_head_and_reason():
    f = facts(conflicts=True)
    first = sk.report_once(f, "report", "still waiting after 9h: conflicts", NOW)
    assert first and first.startswith("REPORT #256")
    assert sk.report_once(f, "report", "still waiting after 10h: conflicts", NOW) is None
    assert sk.report_once(f, "report", "the gate refused this head (claims)", NOW)


def test_a_failing_pr_is_reported_as_needing_a_session_never_fixed():
    line = sk.report_once(facts(pytest="failure"), "fix", "pytest failed on this head", NOW)
    assert line and "a session must fix it" in line
    assert sk.load_state(NOW)["fix_attempts"] == 0  # the tick never spends a fix attempt


# --- the tick -------------------------------------------------------------------
@pytest.fixture
def acts(monkeypatch):
    """plan() answers a given list; every write is recorded, none happens."""
    done: list = []
    monkeypatch.setattr(
        sk, "do_reopen", lambda r, n, s, now=None: done.append(("reopen", n)) or "reopened"
    )
    monkeypatch.setattr(
        sk,
        "do_merge",
        lambda r, n, s, now=None: done.append(("merge", n)) or "merged; render requested",
    )
    monkeypatch.setattr(sk, "merged_checks", lambda r, n: "LIVE OK")
    monkeypatch.setattr(sk, "merge_mode", lambda: True)
    monkeypatch.setattr(
        sk,
        "dispatch_automerge",
        lambda r, now=None: done.append(("dispatch",)) or "dispatched automerge.yml",
    )

    def planned(*rows):
        monkeypatch.setattr(sk, "plan", lambda repo: list(rows))
        return done

    return planned


def test_no_open_scan_pr_does_nothing(acts):
    done = acts()
    assert sk.tick(sk.REPO, NOW) == [] and done == []


def test_a_conflicting_pr_gets_automerge_started(acts):
    done = acts((facts(conflicts=True), "wait", "conflicts with main; automerge rebuilds it"))
    lines = sk.tick(sk.REPO, NOW)
    assert done == [("dispatch",)]
    assert lines == ["dispatched automerge.yml"]


def test_a_pr_waiting_on_a_running_test_gets_nothing(acts):
    done = acts((facts(pytest="pending"), "wait", "pytest is running"))
    assert sk.tick(sk.REPO, NOW) == [] and done == []


def test_reopen_and_merge_go_through_the_keepers_own_actions(acts):
    done = acts(
        (facts(number=1, pytest="missing"), "reopen", "no pull_request test run"),
        (facts(number=2, gate_stalled=True), "merge", "the gate passed"),
    )
    lines = sk.tick(sk.REPO, NOW)
    assert done == [("reopen", 1), ("merge", 2)]
    assert any(x.startswith("live-check #2: LIVE OK") for x in lines)


def test_a_refused_merge_is_not_live_checked(acts, monkeypatch):
    monkeypatch.setattr(sk, "do_merge", lambda *a, **k: "merge FAILED (GitHub refused it)")
    acts((facts(gate_stalled=True), "merge", "x"))
    lines = sk.tick(sk.REPO, NOW)
    assert lines == ["merge #256 aaaaaaaa: merge FAILED (GitHub refused it)"]


def test_a_gate_refusal_is_reported_and_never_acted_on(acts):
    done = acts((facts(refused=("claim change",)), "report", "the gate refused this head (claim)"))
    lines = sk.tick(sk.REPO, NOW)
    assert done == [] and lines[0].startswith("REPORT #256")


def test_every_line_lands_in_state_md(acts, keeper_dir):
    acts((facts(conflicts=True), "wait", "conflicts"))
    sk.tick(sk.REPO, NOW)
    assert "tick dispatched automerge.yml" in (keeper_dir / "STATE.md").read_text()


def test_tick_is_a_cli_command(monkeypatch, capsys):
    monkeypatch.setattr(sk, "tick", lambda repo: ["dispatched automerge.yml"])
    assert sk.main(["tick"]) == 0
    assert capsys.readouterr().out.strip() == "dispatched automerge.yml"


# --- after a merge --------------------------------------------------------------
def test_merged_checks_reads_the_merge_commit_and_the_scan_date(monkeypatch):
    seen = {}
    monkeypatch.setattr(
        sk.am,
        "gh",
        lambda path, *a: {
            "merge_commit_sha": "c" * 40,
            "head": {"ref": "claude/scan-2026-12-07-local-rebuilt-f85ac2cf"},
        },
    )
    monkeypatch.setattr(
        sk, "live_check", lambda repo, sha, day: seen.update(sha=sha, day=day) or []
    )
    assert sk.merged_checks(sk.REPO, 256) == "LIVE OK"
    assert seen == {"sha": "c" * 40, "day": "2026-12-07"}


def test_merged_checks_skips_what_it_cannot_date(monkeypatch):
    monkeypatch.setattr(sk.am, "gh", lambda path, *a: {"head": {"ref": "feature/x"}})
    assert sk.merged_checks(sk.REPO, 1).startswith("live check skipped")


def page(stamp):
    return f'{{"generated": "{stamp}"}}'


@pytest.mark.parametrize(
    "stamp, ok", [("2026-12-07", True), ("2026-12-08", True), ("2026-12-06", False), ("", False)]
)
def test_the_live_page_may_be_newer_than_the_scan_but_never_older(monkeypatch, stamp, ok):
    monkeypatch.setattr(sk, "pages_build_ok", lambda *a, **k: True)
    bodies = {"/": page(stamp), "/hot-incidents.md": "## one\n", "/feed.xml": "<feed/>"}
    monkeypatch.setattr(sk, "http_get", lambda url: (200, bodies[url.removeprefix(sk.SITE) or "/"]))
    assert (sk.live_check(sk.REPO, SHA, "2026-12-07") == []) is ok


# --- the launchd job --------------------------------------------------------------
def keeper_plist(tmp_path: Path, *extra_env: tuple[str, str]):
    env = dict(
        os.environ,
        SCAN_RUNNER_HOME=str(tmp_path / "runner"),
        KEEPER_CLONE_HOME=str(tmp_path / "kclone"),
    )
    env.update(extra_env)
    return subprocess.run(
        ["/bin/bash", str(INSTALLER), "--print-keeper-plist"],
        env=env,
        capture_output=True,
        text=True,
    )


def test_the_keeper_job_ticks_every_ten_minutes_from_its_own_clone(tmp_path):
    res = keeper_plist(tmp_path)
    assert res.returncode == 0, res.stderr
    plist = plistlib.loads(res.stdout.encode())
    assert plist["Label"] == "com.rcha0s.awesomesecurity.keeper"
    assert plist["StartInterval"] == 600
    command = plist["ProgramArguments"][2]
    assert str(tmp_path / "kclone") in command.split(";")[0]  # its own clone, not the runner's
    assert "reset -q --hard origin/main" in command
    assert "scan_keeper.py tick" in command
    assert not (tmp_path / "kclone").exists()  # printing changes nothing


@pytest.mark.parametrize("bad", ["a'b", "a&b", "a<b"])
def test_the_keeper_plist_refuses_paths_that_break_the_shell_or_xml(tmp_path, bad):
    res = keeper_plist(tmp_path, ("KEEPER_CLONE_HOME", str(tmp_path / bad)))
    assert res.returncode == 1 and "can't contain" in res.stderr


# --- failures never lose the audit trail (Opus audit of #264) ---------------------
def state_lines(keeper_dir):
    return (keeper_dir / "STATE.md").read_text()


def test_a_failing_dispatch_keeps_the_merge_and_the_report_already_logged(
    acts, monkeypatch, keeper_dir
):
    acts(
        (facts(number=1, gate_stalled=True), "merge", "the gate passed"),
        (facts(number=2, refused=("claim",)), "report", "the gate refused this head (claim)"),
        (facts(number=3, conflicts=True), "wait", "conflicts"),
    )

    def boom(repo, now=None):
        raise subprocess.CalledProcessError(1, "gh", stderr="403")

    monkeypatch.setattr(sk, "dispatch_automerge", boom)
    lines = sk.tick(sk.REPO, NOW)
    text = state_lines(keeper_dir)
    assert "merge #1" in text and "REPORT #2" in text and "dispatch failed" in text
    assert lines[-1].startswith("error: dispatch failed")


def test_a_report_is_marked_only_after_it_was_logged(keeper_dir):
    def failing_emit(line):
        raise OSError("disk full")

    with pytest.raises(OSError):
        sk.report_once(facts(), "report", "the gate refused this head", NOW, emit=failing_emit)
    again = sk.report_once(
        facts(), "report", "the gate refused this head", NOW, emit=lambda x: None
    )
    assert again  # not marked reported: the next tick reports it


def test_one_pr_failing_does_not_stop_the_rest(acts, monkeypatch, keeper_dir):
    done = acts(
        (facts(number=1, pytest="missing"), "reopen", "no run"),
        (facts(number=2, pytest="missing"), "reopen", "no run"),
    )

    def reopen(r, n, s, now=None):
        if n == 1:
            raise subprocess.CalledProcessError(1, "gh")
        done.append(("reopen", n))
        return "reopened"

    monkeypatch.setattr(sk, "do_reopen", reopen)
    lines = sk.tick(sk.REPO, NOW)
    assert done == [("reopen", 2)]
    assert lines[0].startswith("error #1") and lines[1].startswith("reopen #2")


def test_a_plan_that_cannot_be_read_is_logged_not_raised(monkeypatch, keeper_dir):
    monkeypatch.setattr(sk, "merge_mode", lambda: True)

    def broken(repo):
        raise subprocess.CalledProcessError(1, "gh")

    monkeypatch.setattr(sk, "plan", broken)
    assert sk.tick(sk.REPO, NOW)[0].startswith("error: could not plan")
    assert "could not plan" in state_lines(keeper_dir)


def test_shadow_mode_switches_the_whole_tick_off(monkeypatch, keeper_dir):
    monkeypatch.setattr(sk.am, "settings", lambda p: {"mode": "shadow"})
    monkeypatch.setattr(sk, "plan", lambda repo: pytest.fail("a tick in shadow mode planned"))
    assert sk.tick(sk.REPO, NOW) == []
    assert not (keeper_dir / "STATE.md").exists()


def test_an_unreadable_config_counts_as_not_merge_mode(monkeypatch):
    def boom(p):
        raise OSError("no config")

    monkeypatch.setattr(sk.am, "settings", boom)
    assert sk.merge_mode() is False


def test_a_fix_row_through_the_tick_spends_no_fix_attempt(acts):
    acts((facts(pytest="failure"), "fix", "pytest failed on this head"))
    lines = sk.tick(sk.REPO, NOW)
    assert lines and lines[0].startswith("FIX #256")
    assert sk.load_state(NOW)["fix_attempts"] == 0


def test_an_unreadable_last_run_time_means_no_dispatch(monkeypatch):
    calls = automerge_runs(monkeypatch, [{"status": "completed", "created_at": None}])
    assert "cannot read" in sk.dispatch_automerge(sk.REPO, NOW)
    assert calls == []


def test_a_hung_call_ends_the_tick_not_the_job(monkeypatch, keeper_dir):
    monkeypatch.setattr(sk, "TICK_SECONDS", 1)
    monkeypatch.setattr(sk, "tick", lambda repo: subprocess.run(["sleep", "30"]) and [])
    assert sk._run_tick(sk.REPO) == 0
    assert "TimeoutError" in state_lines(keeper_dir)


@pytest.mark.parametrize("date", ["", "yesterday", "2026-12-8", "2026-12-08x"])
def test_live_check_needs_a_real_scan_date(date):
    with pytest.raises(ValueError):
        sk.live_check(sk.REPO, SHA, date)


def test_the_scan_date_is_read_from_the_branch_name_only_when_it_is_a_whole_date(monkeypatch):
    monkeypatch.setattr(
        sk.am,
        "gh",
        lambda p, *a: {"merge_commit_sha": "c" * 40, "head": {"ref": "claude/scan-2026-12-077-x"}},
    )
    assert sk.merged_checks(sk.REPO, 1).startswith("live check skipped")


# --- installer -----------------------------------------------------------------
def test_the_keeper_cannot_share_the_runners_clone(tmp_path):
    res = keeper_plist(tmp_path, ("KEEPER_CLONE_HOME", str(tmp_path / "runner")))
    assert res.returncode == 1 and "own clone" in res.stderr


def test_the_keeper_job_bounds_its_fetch(tmp_path):
    command = plistlib.loads(keeper_plist(tmp_path).stdout.encode())["ProgramArguments"][2]
    assert "http.lowSpeedTime=60" in command

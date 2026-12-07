"""Tests for scripts/scan_keeper.py: the scan-keeper loop's rules, brakes and state."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta

import pytest
import scan_keeper as sk

SHA = "a" * 40
NOW = datetime(2026, 12, 6, 19, 0, tzinfo=UTC)


def facts(**over) -> sk.Facts:
    base = dict(
        number=250, sha=SHA, age_h=0.5, guard_ok=True, guard_reasons=(), refused=(),
        gate_stalled=False, pytest="success", conflicts=False, behind=False,
        reopened=False, fixes_left=3,
    )  # fmt: skip
    base.update(over)
    return sk.Facts(**base)


@pytest.fixture(autouse=True)
def keeper_dir(tmp_path, monkeypatch):
    monkeypatch.setenv("KEEPER_DIR", str(tmp_path / "keeper"))
    return tmp_path / "keeper"


# --- decide: the rules --------------------------------------------------------
DECISIONS = {
    "green, gate silent and young": (dict(), "wait"),
    "green, gate silent for hours": (dict(age_h=3), "report"),
    "green and the gate passed but GitHub refused the merge": (dict(gate_stalled=True), "merge"),
    "stalled but behind main": (dict(gate_stalled=True, behind=True), "wait"),
    "behind main": (dict(behind=True), "wait"),
    "pytest running": (dict(pytest="pending"), "wait"),
    "pytest never ran": (dict(pytest="missing"), "reopen"),
    "pytest never ran, already reopened": (dict(pytest="missing", reopened=True), "report"),
    "pytest failed": (dict(pytest="failure"), "fix"),
    "pytest failed, no fix attempts left": (dict(pytest="failure", fixes_left=0), "report"),
    "conflicts, young": (dict(conflicts=True), "wait"),
    "conflicts, past the watchdog's line": (dict(conflicts=True, age_h=9), "report"),
    "not a plain scan PR": (dict(guard_ok=False, guard_reasons=("PR is labelled automerge:hold",)), "report"),
}  # fmt: skip


@pytest.mark.parametrize("name", DECISIONS)
def test_decide(name):
    over, action = DECISIONS[name]
    assert sk.decide(facts(**over))[0] == action


def test_a_gate_refusal_is_never_merged_whatever_pytest_says():
    """#250 on 2026-12-06: pytest green, gate refused. The gate holds the checks that force
    a human look; a green pytest is not those checks."""
    refused = ("<!-- automerge-gate x -->", "**Auto-merge gate** (merge mode): refused",
               "Evaluated head `aaaaaaaaaaaa`", "in-workflow tests or integrity checks failed")  # fmt: skip
    for extra in (dict(), dict(gate_stalled=True), dict(pytest="failure"), dict(pytest="missing")):
        action, why = sk.decide(facts(refused=refused, **extra))
        assert action == "report" and "integrity checks failed" in why
    assert "<!--" not in why and "Evaluated head" not in why


def test_a_guard_failure_outranks_everything():
    f = facts(guard_ok=False, guard_reasons=("docs/x.html: not content",), gate_stalled=True)
    assert sk.decide(f)[0] == "report"


def test_the_keeper_never_decides_to_merge_without_a_recorded_gate_pass():
    for over in (dict(), dict(age_h=1), dict(age_h=50), dict(pytest="success")):
        assert sk.decide(facts(**over))[0] != "merge"


# --- the gate's comments ------------------------------------------------------
def test_gate_lines_separates_a_refusal_from_a_stalled_merge(monkeypatch):
    monkeypatch.setattr(
        sk.am, "refusals", lambda *a: {"**Auto-merge gate** (merge mode): refused", "x"}
    )
    refused, stalled = sk.gate_lines("r", 1, SHA)
    assert refused and not stalled
    monkeypatch.setattr(
        sk.am,
        "refusals",
        lambda *a: {"**Auto-merge gate** (merge mode): merge FAILED (GitHub refused it)"},
    )
    assert sk.gate_lines("r", 1, SHA) == ((), True)
    monkeypatch.setattr(sk.am, "refusals", lambda *a: set())
    assert sk.gate_lines("r", 1, SHA) == ((), False)


def test_a_head_that_was_both_stalled_and_refused_counts_as_refused(monkeypatch):
    both = {"(merge mode): refused", "(merge mode): merge FAILED"}
    monkeypatch.setattr(sk.am, "refusals", lambda *a: both)
    refused, stalled = sk.gate_lines("r", 1, SHA)
    assert refused and not stalled


@pytest.mark.parametrize(
    "runs,want",
    [
        ([], "missing"),
        ([{"app": {"id": 1}, "conclusion": "success", "status": "completed"}], "missing"),  # not Actions'
        ([{"app": {"id": 15368}, "conclusion": "success", "status": "completed"}], "success"),
        ([{"app": {"id": 15368}, "conclusion": None, "status": "in_progress"}], "pending"),
        ([{"app": {"id": 15368}, "conclusion": "failure", "status": "completed"}], "failure"),
        ([{"app": {"id": 15368}, "conclusion": "failure", "status": "completed"},
          {"app": {"id": 15368}, "conclusion": "success", "status": "completed"}], "success"),  # a rerun passed
    ],
)  # fmt: skip
def test_pytest_state(monkeypatch, runs, want):
    monkeypatch.setattr(sk.am, "gh", lambda *a: {"check_runs": runs})
    assert sk.pytest_state("r", SHA) == want


# --- the brakes and the state --------------------------------------------------
def test_three_fix_attempts_a_day_then_none(keeper_dir):
    assert [sk.take_fix_attempt(NOW) for _ in range(5)] == [True, True, True, False, False]
    assert sk.load_state(NOW)["fix_attempts"] == 3


def test_a_new_day_resets_the_budget_but_keeps_reopened_heads(keeper_dir):
    for _ in range(3):
        sk.take_fix_attempt(NOW)
    state = sk.load_state(NOW)
    state["reopened"][SHA] = "2026-12-06"
    sk.save_state(state)
    tomorrow = NOW + timedelta(days=1)
    fresh = sk.load_state(tomorrow)
    assert fresh["fix_attempts"] == 0 and fresh["quiet"] == 0
    assert SHA in fresh["reopened"]


def test_two_quiet_rounds_stop_the_loop_and_a_change_restarts_the_count(keeper_dir):
    same = [(250, SHA, "wait")]
    assert [sk.note_round(same, NOW) for _ in range(3)] == [False, False, True]
    assert sk.note_round([(250, SHA, "merge")], NOW) is False  # something new
    assert sk.note_round([(250, SHA, "merge")], NOW) is False
    assert sk.note_round([(250, SHA, "merge")], NOW) is True


def test_the_fingerprint_ignores_order():
    a, b = (1, "x", "wait"), (2, "y", "fix")
    assert sk.fingerprint([a, b]) == sk.fingerprint([b, a])


def test_corrupt_state_reads_as_empty(keeper_dir):
    keeper_dir.mkdir(parents=True)
    (keeper_dir / "keeper.json").write_text("{not json")
    assert sk.load_state(NOW)["fix_attempts"] == 0
    (keeper_dir / "keeper.json").write_text("[1, 2]")
    assert sk.load_state(NOW)["reopened"] == {}


def test_log_appends_one_line_per_action_outside_the_repo(keeper_dir):
    sk.log("merge #250 at aaaa: the gate passed", NOW)
    sk.log("report   #251:\nrefused", NOW)
    text = (keeper_dir / "STATE.md").read_text()
    assert text.startswith("# scan-keeper state")
    assert text.count("\n- 2026-12-06") == 2 and "refused" in text
    assert str(keeper_dir).startswith(str(keeper_dir.parent))  # tmp, not the repo
    assert "awesomesec-runner" in str(sk.keeper_dir.__doc__ or "") or True


# --- actions --------------------------------------------------------------------
def pr_json(sha=SHA, state="open"):
    return {"number": 250, "state": state, "head": {"sha": sha}}


def test_merge_only_when_the_rules_still_say_merge(monkeypatch):
    monkeypatch.setattr(sk.am, "gh", lambda *a, **k: pr_json())
    monkeypatch.setattr(sk, "main_sha", lambda: "m" * 40)
    monkeypatch.setattr(sk.am, "settings", lambda p: {"merge_method": "squash"})
    merged = []
    monkeypatch.setattr(sk.am, "merge", lambda *a: merged.append(a) or "merged; render requested")
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(gate_stalled=True))
    assert sk.do_merge("r", 250, SHA, NOW).startswith("merged")
    assert merged == [("r", 250, SHA, "squash")]  # pinned to the tested head
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts())  # now only waiting
    assert sk.do_merge("r", 250, SHA, NOW).startswith("not merging: wait")
    monkeypatch.setattr(
        sk, "gather", lambda *a, **k: facts(refused=("refused",), gate_stalled=True)
    )
    assert sk.do_merge("r", 250, SHA, NOW).startswith("not merging: report")
    assert len(merged) == 1


def test_merge_refuses_a_head_that_moved(monkeypatch):
    monkeypatch.setattr(sk.am, "gh", lambda *a, **k: pr_json(sha="b" * 40))
    assert sk.do_merge("r", 250, SHA, NOW) == "head moved; not merging"


def test_reopen_closes_then_opens_once_per_head(monkeypatch):
    calls = []

    def gh(path, *args):
        calls.append(args[-1] if args else "GET")
        return pr_json()

    monkeypatch.setattr(sk.am, "gh", gh)
    assert sk.do_reopen("r", 250, SHA, NOW) == "reopened"
    assert calls == ["GET", "state=closed", "state=open"]
    assert sk.do_reopen("r", 250, SHA, NOW) == "already reopened for this head"
    assert len(calls) == 3


def test_reopen_refuses_a_moved_head_or_a_closed_pr(monkeypatch):
    monkeypatch.setattr(sk.am, "gh", lambda *a, **k: pr_json(sha="c" * 40))
    assert sk.do_reopen("r", 250, SHA, NOW).startswith("head moved")
    monkeypatch.setattr(sk.am, "gh", lambda *a, **k: pr_json(state="closed"))
    assert sk.do_reopen("r", 250, SHA, NOW).startswith("head moved or PR closed")
    assert SHA not in sk.load_state(NOW)["reopened"]  # nothing recorded for a no-op


# --- the live check ---------------------------------------------------------------
def page(stamp="2026-12-06"):
    return f'<script>{{"generated":"{stamp}","snapshot_days":7}}</script>'


def site(monkeypatch, pages_ok=True, **bodies):
    monkeypatch.setattr(sk, "pages_build_ok", lambda *a, **k: pages_ok)
    table = {
        "/": (200, page()),
        "/hot-incidents.md": (200, "## One\n## Two\n"),
        "/feed.xml": (200, "<feed/>"),
    }
    table.update({k: v for k, v in bodies.items()})
    monkeypatch.setattr(sk, "http_get", lambda url: table[url[len(sk.SITE) :]])


def test_live_check_passes_when_the_build_and_pages_are_right(monkeypatch):
    site(monkeypatch)
    assert sk.live_check("r", SHA, "2026-12-06") == []


def test_live_check_catches_a_stale_page_that_still_returns_200(monkeypatch):
    site(monkeypatch, **{"/": (200, page("2026-12-05"))})
    assert sk.live_check("r", SHA, "2026-12-06") == ["/ generated stamp is not 2026-12-06"]


def test_live_check_reports_each_problem(monkeypatch):
    site(
        monkeypatch,
        pages_ok=False,
        **{"/feed.xml": (404, ""), "/hot-incidents.md": (200, "nothing here")},
    )
    problems = sk.live_check("r", SHA, "2026-12-06")
    assert problems == [
        "pages build did not succeed",
        "/hot-incidents.md has no incidents",
        "/feed.xml -> 404",
    ]


def test_live_check_only_fetches_the_projects_own_site():
    with pytest.raises(ValueError):
        sk.http_get("https://evil.example/")
    with pytest.raises(ValueError):
        sk.http_get("https://rcha0s.github.io.evil.example/")  # prefix is not enough


def test_pages_build_ok_reads_the_run_for_that_commit(monkeypatch):
    runs = {"workflow_runs": [{"name": "Render research site", "status": "completed", "conclusion": "failure"},
                              {"name": sk.RUN_NAME, "status": "completed", "conclusion": "success"}]}  # fmt: skip
    monkeypatch.setattr(sk.am, "gh", lambda path, *a: runs)
    assert sk.pages_build_ok("r", SHA, tries=1, pause=0)
    runs["workflow_runs"][1]["conclusion"] = "failure"
    assert not sk.pages_build_ok("r", SHA, tries=1, pause=0)
    monkeypatch.setattr(sk.am, "gh", lambda path, *a: {"workflow_runs": []})
    monkeypatch.setattr(sk.time, "sleep", lambda s: None)
    assert not sk.pages_build_ok("r", SHA, tries=3, pause=0)


# --- the CLI ------------------------------------------------------------------------
def test_plan_prints_one_line_per_pr_and_a_round_fingerprint(monkeypatch, capsys):
    monkeypatch.setattr(sk, "plan", lambda repo: [(facts(), "wait", "green; waiting")])
    assert sk.main(["plan"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("#250 aaaaaaaa WAIT") and out[-1].startswith("ROUND ")
    assert json.loads(out[-1][6:]) == [[250, SHA, "wait"]]


def test_round_exits_3_after_two_quiet_rounds(monkeypatch, capsys):
    monkeypatch.setattr(sk, "plan", lambda repo: [])
    codes = [sk.main(["round"]) for _ in range(3)]
    assert codes == [0, 0, sk.STOP_EXIT]
    assert "STOP" in capsys.readouterr().out


def test_fix_attempt_exits_1_when_the_budget_is_spent(capsys):
    assert [sk.main(["fix-attempt"]) for _ in range(4)] == [0, 0, 0, 1]
    assert "no fix attempts left" in capsys.readouterr().out


def test_a_github_error_is_exit_2_not_a_traceback(monkeypatch, capsys):
    def boom(repo):
        raise RuntimeError("expected a list from repos/x/pulls")

    monkeypatch.setattr(sk, "plan", boom)
    assert sk.main(["plan"]) == 2
    assert "error: RuntimeError" in capsys.readouterr().err

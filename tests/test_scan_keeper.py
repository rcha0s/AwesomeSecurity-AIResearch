"""Tests for scripts/scan_keeper.py: the scan-keeper loop's rules, brakes and state."""

from __future__ import annotations

import json
import subprocess
from datetime import UTC, datetime, timedelta

import pytest
import scan_keeper as sk

SHA = "a" * 40
MAIN = "b" * 40
NOW = datetime(2026, 12, 6, 19, 0, tzinfo=UTC)
BOT = "github-actions[bot]"


def facts(**over) -> sk.Facts:
    base = dict(
        number=250, sha=SHA, age_h=0.5, guard_ok=True, guard_reasons=(), refused=(),
        gate_stalled=False, pytest="success", conflicts=False, behind=False,
        reopened=False, merge_tried=False, fix_pr=0, fixes_left=3, merge_enabled=True,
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
    "the gate passed, GitHub refused the merge": (dict(gate_stalled=True), "merge"),
    "stalled, a merge was already tried on this main": (dict(gate_stalled=True, merge_tried=True), "report"),
    "stalled but behind main": (dict(gate_stalled=True, behind=True), "wait"),
    "stalled but merging is switched off": (dict(gate_stalled=True, merge_enabled=False), "report"),
    "behind main": (dict(behind=True), "wait"),
    "pytest running": (dict(pytest="pending"), "wait"),
    "no pull_request run": (dict(pytest="missing"), "reopen"),
    "stalled with only a dispatched run (no pull_request run)": (dict(pytest="missing", gate_stalled=True), "reopen"),
    "no pull_request run, already reopened": (dict(pytest="missing", reopened=True), "report"),
    "pytest failed": (dict(pytest="failure"), "fix"),
    "pytest failed, a fix PR is open for this head": (dict(pytest="failure", fix_pr=253), "report"),
    "pytest failed, no fix attempts left": (dict(pytest="failure", fixes_left=0), "report"),
    "conflicts, young": (dict(conflicts=True), "wait"),
    "conflicts, past the watchdog's line": (dict(conflicts=True, age_h=9), "report"),
    "pytest running for 9 hours": (dict(pytest="pending", age_h=9), "report"),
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


def test_the_keeper_only_merges_a_head_the_gate_passed_and_github_refused():
    for over in (dict(), dict(age_h=1), dict(age_h=50), dict(pytest="success"), dict(behind=True)):
        assert sk.decide(facts(**over))[0] != "merge"
    assert sk.decide(facts(gate_stalled=True))[0] == "merge"


# --- the gate's comments, through the gate's own comment writer -----------------------
def gate_comment(outcome, reasons, sha=SHA, login=BOT):
    import automerge as am

    return {"user": {"login": login}, "body": am.comment_body(sha, outcome, "merge", reasons)}


def comments(monkeypatch, *items):
    monkeypatch.setattr(sk.am, "gh_pages", lambda path: list(items))


def test_a_refusal_comment_reads_as_refused_and_never_stalled(monkeypatch):
    comments(monkeypatch, gate_comment("refused", ["in-workflow tests or integrity checks failed"]))
    refused, stalled = sk.gate_lines("r", 250, SHA, MAIN)
    assert refused and not stalled
    assert "integrity checks failed" in sk.refusal_reason(refused)


@pytest.mark.parametrize(
    "outcome",
    ["merge FAILED (GitHub refused it; see the job log)", "waiting (unblock request FAILED)"],
)
def test_a_stalled_merge_needs_the_current_main_in_the_gates_own_comment(monkeypatch, outcome):
    comments(monkeypatch, gate_comment(outcome, [sk.am.stalled_on(MAIN)]))
    assert sk.gate_lines("r", 250, SHA, MAIN) == ((), True)
    assert sk.gate_lines("r", 250, SHA, "c" * 40) == ((), False)  # main moved: the comment is old


def test_a_forged_or_misdirected_gate_comment_counts_for_nothing(monkeypatch):
    stalled = ["merge FAILED (GitHub refused it)", sk.am.stalled_on(MAIN)]
    comments(monkeypatch, gate_comment("merge FAILED", stalled, login="someone-else"))
    assert sk.gate_lines("r", 250, SHA, MAIN) == ((), False)
    comments(monkeypatch, gate_comment("merge FAILED", stalled, sha="d" * 40))  # another head
    assert sk.gate_lines("r", 250, SHA, MAIN) == ((), False)
    comments(monkeypatch)
    assert sk.gate_lines("r", 250, SHA, MAIN) == ((), False)


def test_a_head_that_was_both_refused_and_stalled_counts_as_refused(monkeypatch):
    comments(
        monkeypatch,
        gate_comment("refused", ["claim change needs human review"]),
        gate_comment("merge FAILED", [sk.am.stalled_on(MAIN)]),
    )
    refused, stalled = sk.gate_lines("r", 250, SHA, MAIN)
    assert refused and not stalled


def test_an_api_blip_refusal_is_not_a_verdict(monkeypatch):
    comments(monkeypatch, gate_comment("refused", ["could not evaluate: CalledProcessError"]))
    assert sk.gate_lines("r", 250, SHA, MAIN) == ((), False)


def test_a_blip_comment_never_hides_a_real_refusal_on_the_same_head(monkeypatch):
    """Each comment is judged on its own: 'could not evaluate' sorts before the real reason."""
    blip = gate_comment("refused", ["could not evaluate: CalledProcessError"])
    real = gate_comment("refused", ["in-workflow tests or integrity checks failed"])
    for order in ((blip, real), (real, blip)):
        comments(monkeypatch, *order)
        refused, stalled = sk.gate_lines("r", 250, SHA, MAIN)
        assert refused and not stalled
        assert "integrity checks failed" in sk.refusal_reason(refused)


# --- pull_request test runs only ------------------------------------------------------
def run(conclusion, status="completed", sha=SHA, jobs=("pytest",), run_id=1):
    return {
        "head_sha": sha,
        "status": status,
        "conclusion": conclusion,
        "id": run_id,
        "_jobs": jobs,
    }


def runs_api(monkeypatch, runs):
    """A fake gh: the runs list for tests.yml, and each run's jobs by id."""
    seen: list[str] = []

    def gh(path, *a):
        seen.append(path)
        if "/jobs" in path:
            rid = int(path.split("/runs/")[1].split("/")[0])
            return {"jobs": [{"name": n} for r in runs if r["id"] == rid for n in r["_jobs"]]}
        return {"workflow_runs": runs}

    monkeypatch.setattr(sk.am, "gh", gh)
    return seen


@pytest.mark.parametrize(
    "runs,want",
    [
        ([], "missing"),  # a dispatched run is not returned: the query asks for pull_request
        (
            [run("action_required", jobs=())],
            "missing",
        ),  # a bot-opened PR's run waiting for approval
        ([run(None, status="in_progress")], "pending"),
        ([run("success")], "success"),
        ([run("failure")], "failure"),
        ([run("timed_out")], "failure"),
        ([run("failure", jobs=())], "missing"),  # #170, #229: the bot's run, failed with no jobs
        ([run("cancelled")], "missing"),  # superseded, not a test failure
        (
            [run("failure", jobs=(), run_id=1), run("success", run_id=2)],
            "success",
        ),  # #229 after the reopen
        ([run("failure", jobs=(), run_id=1), run("failure", run_id=2)], "failure"),
        ([run("failure"), run("success", run_id=2)], "success"),  # a rerun passed
        ([run("success", sha="d" * 40)], "missing"),  # another head's run
    ],
)
def test_pytest_state(monkeypatch, runs, want):
    seen = runs_api(monkeypatch, runs)
    assert sk.pytest_state("r", SHA) == want
    assert (
        "event=pull_request" in seen[0] and f"head_sha={SHA}" in seen[0] and "tests.yml" in seen[0]
    )


def test_a_head_whose_only_pull_request_run_had_no_jobs_is_reopened_not_fixed(monkeypatch):
    """The observed stall (#170, #229): the decision must be reopen, never a fix attempt."""
    runs_api(monkeypatch, [run("failure", jobs=())])
    assert sk.decide(facts(pytest=sk.pytest_state("r", SHA), gate_stalled=True))[0] == "reopen"


def test_head_age_is_the_head_commits_not_the_prs(monkeypatch):
    stamp = (NOW - timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")
    monkeypatch.setattr(sk.am, "gh", lambda *a: {"commit": {"committer": {"date": stamp}}})
    assert sk.head_age_hours("r", SHA, NOW) == pytest.approx(3.0)


def test_merge_is_enabled_only_in_merge_mode_on_origin_main(monkeypatch):
    dirty = []
    monkeypatch.setattr(sk.am, "settings", lambda p: {"mode": "merge"})
    monkeypatch.setattr(sk.am, "git", lambda *a: " M scripts/x.py\n" if a[0] == "status" and dirty else
                        "" if a[0] == "status" else MAIN + "\n")  # fmt: skip
    assert sk.merge_enabled(MAIN)
    assert not sk.merge_enabled("c" * 40)  # a feature-branch checkout
    dirty.append(1)  # scripts/ or config.yaml edited on top of origin/main
    assert not sk.merge_enabled(MAIN)
    dirty.clear()
    monkeypatch.setattr(sk.am, "settings", lambda p: {"mode": "shadow"})  # the documented stop
    assert not sk.merge_enabled(MAIN)

    def boom(*a):
        raise subprocess.CalledProcessError(1, "git")

    monkeypatch.setattr(sk.am, "settings", lambda p: {"mode": "merge"})
    monkeypatch.setattr(sk.am, "git", boom)
    assert not sk.merge_enabled(MAIN)


@pytest.fixture
def github(monkeypatch):
    """gather's GitHub reads stubbed: a green pull_request run, a head commit an hour old."""
    monkeypatch.setattr(sk.am, "judge", lambda *a: sk.am.mg.Verdict(ok=True, reasons=[]))
    monkeypatch.setattr(sk.am, "gh", lambda path, *a: {"workflow_runs": [run("success")]} if "runs" in path else
                        {"commit": {"committer": {"date": "2026-12-06T18:00:00Z"}}})  # fmt: skip
    monkeypatch.setattr(sk.am, "conflicts_with_main", lambda *a: False)
    monkeypatch.setattr(sk.am, "behind_main", lambda *a: False)
    monkeypatch.setattr(sk, "merge_enabled", lambda m: True)


PR = {"number": 250, "head": {"sha": SHA}}


def test_gather_assembles_every_fact(monkeypatch, github):
    comments(
        monkeypatch, gate_comment("merge FAILED (GitHub refused it)", [sk.am.stalled_on(MAIN)])
    )
    sk.record_head("reopened", SHA, "2026-12-06", NOW)
    sk.record_head("fixing", SHA, 253, NOW)
    sk.take_fix_attempt(NOW)
    f = sk.gather("r", PR, MAIN, NOW)
    assert (f.number, f.sha, f.pytest, f.guard_ok) == (250, SHA, "success", True)
    assert f.gate_stalled and not f.refused and f.reopened and f.fix_pr == 253
    assert f.fixes_left == 2 and f.age_h == pytest.approx(1.0) and f.merge_enabled
    assert not f.merge_tried


def test_gather_carries_a_gate_refusal_through_to_the_decision(monkeypatch, github):
    """Mutation survivor: gather passing refused=() would let a refused head be merged."""
    comments(
        monkeypatch,
        gate_comment("refused", ["claim change needs human review"]),
        gate_comment("merge FAILED", [sk.am.stalled_on(MAIN)]),
    )
    f = sk.gather("r", PR, MAIN, NOW)
    assert f.refused and not f.gate_stalled
    action, why = sk.decide(f)
    assert action == "report" and "claim change needs human review" in why


def test_gather_knows_a_merge_was_already_tried_on_this_main_only(monkeypatch, github):
    comments(monkeypatch, gate_comment("merge FAILED", [sk.am.stalled_on(MAIN)]))
    sk.record_head("merging", SHA, MAIN, NOW)
    f = sk.gather("r", PR, MAIN, NOW)
    assert f.merge_tried and sk.decide(f)[0] == "report"
    comments(monkeypatch, gate_comment("merge FAILED", [sk.am.stalled_on("c" * 40)]))
    moved = sk.gather("r", PR, "c" * 40, NOW)  # main moved: GitHub is judging something new
    assert not moved.merge_tried and sk.decide(moved)[0] == "merge"


def _merge_put_fails(monkeypatch, stderr):
    """The real `am.merge`, with the merge PUT failing the way `gh` fails: the keeper test
    must run the real result strings, or rewording one would silently break the retry."""
    import subprocess

    def fake(path, *a, **k):
        if path.endswith("/merge"):
            raise subprocess.CalledProcessError(1, ["gh"], stderr=stderr)
        return pr_json()

    monkeypatch.setattr(sk.am, "gh", fake)
    monkeypatch.setattr(sk.am, "settings", lambda p: {"merge_method": "squash", "mode": "merge"})
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(gate_stalled=True))


def test_a_transient_merge_error_is_retried_once_on_this_main(monkeypatch, stubbed):
    """A timeout or 5xx says nothing about the head, so the next tick may try again; a second
    blip on the same main keeps the real marker (no retry every tick into a rate limit); a
    refusal GitHub answered stays on record at once (Sol and Fable, PR #304)."""
    _merge_put_fails(monkeypatch, "HTTP 502")
    assert sk.do_merge("r", 250, SHA, NOW).startswith("merge error (transient")
    assert sk.load_state(NOW)["merging"][SHA] == f"{MAIN}:retried"  # not "tried on this main"
    assert sk.do_merge("r", 250, SHA, NOW).startswith("merge error (transient")
    assert sk.load_state(NOW)["merging"][SHA] == MAIN  # the one retry is spent
    sk.record_head("merging", SHA, "d" * 40, NOW)
    _merge_put_fails(monkeypatch, "HTTP 405: not mergeable")
    assert sk.do_merge("r", 250, SHA, NOW).startswith("merge FAILED")
    assert sk.load_state(NOW)["merging"][SHA] == MAIN


def test_an_alarm_inside_the_merge_call_still_allows_one_retry(monkeypatch, stubbed):
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(gate_stalled=True))
    monkeypatch.setattr(sk.am, "settings", lambda p: {"merge_method": "squash", "mode": "merge"})

    def alarm(*a):
        raise TimeoutError("tick still running")

    monkeypatch.setattr(sk.am, "merge", alarm)
    with pytest.raises(TimeoutError):
        sk.do_merge("r", 250, SHA, NOW)
    assert sk.load_state(NOW)["merging"][SHA] == f"{MAIN}:retried"
    with pytest.raises(TimeoutError):  # a second alarm on this main spends the retry
        sk.do_merge("r", 250, SHA, NOW)
    assert sk.load_state(NOW)["merging"][SHA] == MAIN


# --- the brakes and the state --------------------------------------------------
def test_three_fix_attempts_a_day_then_none():
    assert [sk.take_fix_attempt(NOW) for _ in range(5)] == [True, True, True, False, False]
    assert sk.load_state(NOW)["fix_attempts"] == 3


def test_a_new_day_resets_the_counters_but_keeps_the_per_head_records():
    for _ in range(3):
        sk.take_fix_attempt(NOW)
    sk.record_head("reopened", SHA, "2026-12-06", NOW)
    sk.record_head("fixing", SHA, 253, NOW)
    fresh = sk.load_state(NOW + timedelta(days=1))
    assert fresh["fix_attempts"] == 0 and fresh["quiet"] == 0
    assert SHA in fresh["reopened"] and fresh["fixing"][SHA] == 253


def test_the_loop_stops_only_when_nothing_is_left_for_the_keeper_to_do():
    waiting = [(250, SHA, "wait")]
    assert [sk.note_round(waiting, NOW) for _ in range(5)] == [False] * 5  # progress is possible
    reported = [(250, SHA, "report")]
    assert [sk.note_round(reported, NOW) for _ in range(3)] == [False, False, True]
    # the count restarts after a STOP: a same-day restart is not stopped on its first round
    assert [sk.note_round(reported, NOW) for _ in range(2)] == [False, True]
    assert [sk.note_round([], NOW) for _ in range(3)] == [False, False, True]
    assert sk.note_round([(250, SHA, "merge")], NOW) is False


def test_a_change_between_rounds_restarts_the_count():
    assert sk.note_round([(250, SHA, "report")], NOW) is False
    assert sk.note_round([(250, SHA, "report")], NOW) is False
    assert sk.note_round([(251, "e" * 40, "report")], NOW) is False  # a new PR: not quiet


def test_the_fingerprint_ignores_order():
    a, b = (1, "x", "wait"), (2, "y", "fix")
    assert sk.fingerprint([a, b]) == sk.fingerprint([b, a])


@pytest.mark.parametrize(
    "content",
    [
        "{not json",
        "[1, 2]",
        '{"day": "%s"}',  # missing fields, same day
        '{"day": "%s", "fix_attempts": "3", "quiet": [], "fingerprint": 7, "reopened": 5, "fixing": []}',
        '{"day": "%s", "fix_attempts": -4, "quiet": true}',
    ],
)
def test_a_damaged_state_file_reads_as_clean_and_never_raises(keeper_dir, content):
    keeper_dir.mkdir(parents=True)
    (keeper_dir / "keeper.json").write_text(content.replace("%s", sk.today(NOW)))
    state = sk.load_state(NOW)
    assert (state["fix_attempts"], state["quiet"], state["fingerprint"]) == (0, 0, "")
    assert state["reopened"] == {} and state["fixing"] == {}
    assert sk.take_fix_attempt(NOW)  # and it is usable


def test_the_per_head_records_are_capped():
    for i in range(sk.KEEP_HEADS + 20):
        sk.record_head("reopened", f"{i:040d}", "d", NOW)
    kept = sk.load_state(NOW)["reopened"]
    assert (
        len(kept) == sk.KEEP_HEADS
        and f"{sk.KEEP_HEADS + 19:040d}" in kept
        and f"{0:040d}" not in kept
    )


def test_log_appends_one_line_per_action(keeper_dir):
    sk.log("merge #250 at aaaa: the gate passed", NOW)
    sk.log("report   #251:\nrefused", NOW)
    text = (keeper_dir / "STATE.md").read_text()
    assert text.startswith("# scan-keeper state")
    assert text.count("\n- 2026-12-06") == 2 and "report #251: refused" in text


def test_the_state_directory_defaults_outside_the_repo(monkeypatch):
    monkeypatch.delenv("KEEPER_DIR")
    assert str(sk.keeper_dir()).endswith(".local/share/awesomesec-runner/keeper")


# --- actions --------------------------------------------------------------------
def pr_json(sha=SHA, state="open"):
    return {"number": 250, "state": state, "head": {"sha": sha}}


@pytest.fixture
def stubbed(monkeypatch):
    """gather and main_sha stubbed: the action tests are about what is done with a decision."""
    monkeypatch.setattr(sk, "main_sha", lambda: MAIN)
    calls: list = []
    monkeypatch.setattr(
        sk.am, "gh", lambda path, *a, **k: calls.append(a[-1] if a else "GET") or pr_json()
    )
    monkeypatch.setattr(sk.time, "sleep", lambda s: None)
    return calls


def test_merge_only_when_the_rules_still_say_merge(monkeypatch, stubbed):
    monkeypatch.setattr(sk.am, "settings", lambda p: {"merge_method": "squash", "mode": "merge"})
    merged = []
    monkeypatch.setattr(sk.am, "merge", lambda *a: merged.append(a) or "merged; render requested")
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(gate_stalled=True))
    assert sk.do_merge("r", 250, SHA, NOW).startswith("merged")
    assert merged == [("r", 250, SHA, "squash")]  # pinned to the tested head
    assert sk.load_state(NOW)["merging"][SHA] == MAIN  # the attempt is on record, against this main
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts())  # now only waiting
    assert sk.do_merge("r", 250, SHA, NOW).startswith("not merging: wait")
    monkeypatch.setattr(
        sk, "gather", lambda *a, **k: facts(refused=("refused",), gate_stalled=True)
    )
    assert sk.do_merge("r", 250, SHA, NOW).startswith("not merging: report")
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(gate_stalled=True, merge_enabled=False))
    assert sk.do_merge("r", 250, SHA, NOW).startswith("not merging: report")
    assert len(merged) == 1


def test_merge_refuses_a_head_that_moved_or_a_closed_pr(monkeypatch, stubbed):
    monkeypatch.setattr(sk.am, "gh", lambda *a, **k: pr_json(sha="b" * 40))
    assert sk.do_merge("r", 250, SHA, NOW) == "not merging: head moved or PR closed"
    monkeypatch.setattr(sk.am, "gh", lambda *a, **k: pr_json(state="closed"))
    assert sk.do_merge("r", 250, SHA, NOW) == "not merging: head moved or PR closed"


def test_reopen_closes_then_opens_once_and_records_the_head(monkeypatch, stubbed):
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(pytest="missing"))
    assert sk.do_reopen("r", 250, SHA, NOW) == "reopened"
    assert stubbed == ["GET", "state=closed", "state=open"]
    assert SHA in sk.load_state(NOW)["reopened"]
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(pytest="missing", reopened=True))
    assert sk.do_reopen("r", 250, SHA, NOW).startswith("not reopening: report")  # once per head


def test_reopen_re_runs_the_rules_and_will_not_reopen_what_decide_would_not(monkeypatch, stubbed):
    for over in (
        dict(),
        dict(pytest="success", refused=("refused",)),
        dict(pytest="failure"),
        dict(guard_ok=False),
    ):
        monkeypatch.setattr(sk, "gather", lambda *a, _o=over, **k: facts(**_o))
        assert sk.do_reopen("r", 250, SHA, NOW).startswith("not reopening")
    assert "state=closed" not in stubbed  # nothing was ever closed
    assert SHA not in sk.load_state(NOW)["reopened"]


def test_a_close_that_errors_after_github_applied_it_still_reaches_the_reopen(monkeypatch, stubbed):
    """The close call can time out after GitHub closed the PR: re-read it, and reopen."""
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(pytest="missing"))
    sent: list = []

    def gh(path, *args, **k):
        sent.append(args[-1] if args else "GET")
        if args and args[-1] == "state=closed":
            raise subprocess.CalledProcessError(1, "gh")
        return pr_json(state="closed" if sent.count("GET") > 1 else "open")

    monkeypatch.setattr(sk.am, "gh", gh)
    assert sk.do_reopen("r", 250, SHA, NOW) == "reopened"
    assert sent == ["GET", "state=closed", "GET", "state=open"]


def test_a_close_that_never_happened_is_an_error_not_a_reopen(monkeypatch, stubbed):
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(pytest="missing"))

    def gh(path, *args, **k):
        if args and args[-1] == "state=closed":
            raise subprocess.CalledProcessError(1, "gh")
        return pr_json()  # still open

    monkeypatch.setattr(sk.am, "gh", gh)
    with pytest.raises(subprocess.CalledProcessError):
        sk.do_reopen("r", 250, SHA, NOW)
    assert SHA not in sk.load_state(NOW)["reopened"]


def test_a_reopen_that_fails_is_retried_and_never_left_closed_silently(monkeypatch, keeper_dir):
    monkeypatch.setattr(sk, "main_sha", lambda: MAIN)
    monkeypatch.setattr(sk, "gather", lambda *a, **k: facts(pytest="missing"))
    monkeypatch.setattr(sk.time, "sleep", lambda s: None)
    sent: list = []

    def gh(path, *args, **k):
        sent.append(args[-1] if args else "GET")
        if args and args[-1] == "state=open" and sent.count("state=open") < 3:
            raise subprocess.CalledProcessError(1, "gh")
        return pr_json()

    monkeypatch.setattr(sk.am, "gh", gh)
    assert sk.do_reopen("r", 250, SHA, NOW) == "reopened"  # the third try worked
    assert sent.count("state=open") == 3

    sent.clear()
    monkeypatch.setattr(sk.am, "gh", lambda path, *a, **k: (_ for _ in ()).throw(subprocess.CalledProcessError(1, "gh"))
                        if a and a[-1] == "state=open" else pr_json())  # fmt: skip
    sk.save_state({**sk.load_state(NOW), "reopened": {}})
    out = sk.do_reopen("r", 250, SHA, NOW)
    assert out.startswith("LEFT CLOSED")
    assert SHA not in sk.load_state(NOW)["reopened"]  # not recorded as reopened
    assert "LEFT CLOSED" in (keeper_dir / "STATE.md").read_text()  # and said loudly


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
    table.update(bodies)
    monkeypatch.setattr(sk, "http_get", lambda url: table[url[len(sk.SITE) :]])


def test_live_check_passes_when_the_build_and_pages_are_right(monkeypatch):
    site(monkeypatch)
    assert sk.live_check("r", SHA, "2026-12-06") == []


def test_an_empty_incident_list_is_valid(monkeypatch):
    site(
        monkeypatch, **{"/hot-incidents.md": (200, "# Hot incidents\n\n_No hot incidents yet._\n")}
    )
    assert sk.live_check("r", SHA, "2026-12-06") == []


def test_live_check_catches_a_stale_page_that_still_returns_200(monkeypatch):
    site(monkeypatch, **{"/": (200, page("2026-12-05"))})
    assert sk.live_check("r", SHA, "2026-12-06") == ["/ generated stamp is older than 2026-12-06"]


def test_live_check_reports_each_problem(monkeypatch):
    site(
        monkeypatch,
        pages_ok=False,
        **{"/feed.xml": (404, ""), "/hot-incidents.md": (200, "nothing here")},
    )
    assert sk.live_check("r", SHA, "2026-12-06") == [
        "pages build did not succeed",
        "/hot-incidents.md has neither an incident nor the empty notice",
        "/feed.xml -> 404",
    ]


def test_live_check_only_fetches_the_projects_own_site():
    for url in (
        "https://evil.example/",
        "https://rcha0s.github.io.evil.example/",
        sk.SITE + ".evil.example/",
    ):
        with pytest.raises(ValueError):
            sk.http_get(url)


def test_pages_build_waits_through_a_cancelled_duplicate(monkeypatch):
    monkeypatch.setattr(sk.time, "sleep", lambda s: None)
    rounds = iter([
        [{"name": sk.RUN_NAME, "status": "completed", "conclusion": "cancelled"},
         {"name": sk.RUN_NAME, "status": "in_progress", "conclusion": None}],
        [{"name": sk.RUN_NAME, "status": "completed", "conclusion": "cancelled"},
         {"name": sk.RUN_NAME, "status": "completed", "conclusion": "success"}],
    ])  # fmt: skip
    monkeypatch.setattr(sk.am, "gh", lambda path, *a: {"workflow_runs": next(rounds)})
    assert sk.pages_build_ok("r", SHA, tries=3, pause=0)


def test_pages_build_fails_when_every_run_finished_without_success(monkeypatch):
    runs = {"workflow_runs": [{"name": sk.RUN_NAME, "status": "completed", "conclusion": "failure"},
                              {"name": "Render research site", "status": "completed", "conclusion": "success"}]}  # fmt: skip
    monkeypatch.setattr(sk.am, "gh", lambda path, *a: runs)
    assert not sk.pages_build_ok("r", SHA, tries=1, pause=0)
    monkeypatch.setattr(sk.time, "sleep", lambda s: None)
    monkeypatch.setattr(sk.am, "gh", lambda path, *a: {"workflow_runs": []})
    assert not sk.pages_build_ok("r", SHA, tries=2, pause=0)


# --- the CLI ------------------------------------------------------------------------
def test_plan_prints_one_line_per_pr_and_a_round_fingerprint(monkeypatch, capsys):
    monkeypatch.setattr(sk, "plan", lambda repo: [(facts(), "wait", "green; waiting")])
    assert sk.main(["plan"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("#250 aaaaaaaa WAIT") and out[-1].startswith("ROUND ")
    assert json.loads(out[-1][6:]) == [[250, SHA, "wait"]]


def test_round_stops_with_exit_3_and_lists_what_is_still_open(monkeypatch, capsys):
    monkeypatch.setattr(
        sk, "plan", lambda repo: [(facts(), "report", "the gate refused this head")]
    )
    codes = [sk.main(["round"]) for _ in range(3)]
    assert codes == [0, 0, sk.STOP_EXIT]
    out = capsys.readouterr().out
    assert "STOP" in out and "STILL OPEN #250 aaaaaaaa REPORT the gate refused this head" in out


def test_fix_attempt_exits_1_when_the_budget_is_spent(capsys):
    assert [sk.main(["fix-attempt"]) for _ in range(4)] == [0, 0, 0, 1]
    assert "no fix attempts left" in capsys.readouterr().out


def test_fix_opened_is_remembered_per_head(capsys):
    assert sk.main(["fix-opened", SHA, "253"]) == 0
    assert sk.load_state()["fixing"][SHA] == 253


def test_a_github_error_is_exit_2_not_a_traceback(monkeypatch, capsys):
    def boom(repo):
        raise RuntimeError("expected a list from repos/x/pulls")

    monkeypatch.setattr(sk, "plan", boom)
    assert sk.main(["plan"]) == 2
    assert "error: RuntimeError" in capsys.readouterr().err

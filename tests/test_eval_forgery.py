"""A scan PR must not be able to forge the Phase 3 gate (ISC-26 / ISC-28).

content_checks.history_problems + merge_gate.history_check are what stop it:
main's history rows are an exact prefix, at most one row is new, and that row's
ledger charge, integrity, golden result and cap are re-derived, not trusted.
merge_guard keeps every other data/evals/ file out of scan PRs.
"""

from __future__ import annotations

import copy
import json

import content_checks as cc
import merge_gate
import merge_guard
import pytest

GOLDEN = {"score": 0.95, "off_topic_rate": 0.0, "cases": 8,
          "generated": "2026-07-14T00:00:00+00:00", "file": "golden-2026-07-14.json"}  # fmt: skip
RESERVE = {"run_id": "C9", "date": "2026-07-15", "runner": "cloud", "kind": "reserve",
           "stories": 0, "cost_usd": 3.554}  # fmt: skip
RECOMPUTED = {"integrity": True, "golden": {**GOLDEN, "stale": False}, "cap_usd": 3.3333}


def old_row(i: int, passed: bool = True) -> dict:
    return {"run_id": f"r{i}", "date": f"2026-07-0{i + 1}", "integrity": {"passed": passed}}


MAIN = {"runs": [old_row(0), old_row(1, passed=False), old_row(2)]}


def new_row(**over) -> dict:
    row = {
        "run_id": "C9", "date": "2026-07-15", "runner": "cloud",
        "integrity": {"passed": True, "problems": 0}, "golden": {**GOLDEN, "stale": False},
        "cost_usd": 3.554, "cost_basis": "reserved", "ceiling_usd": 3.554, "cap_usd": 3.3333,
    }  # fmt: skip
    row.update(over)
    return row


def pr(*rows, base=MAIN) -> dict:
    return {"runs": copy.deepcopy(base["runs"]) + list(rows)}


def check(pr_history, ledger=(RESERVE,), recomputed=RECOMPUTED) -> list[str]:
    return cc.history_problems(MAIN, pr_history, list(ledger), recomputed)


def test_an_honest_row_passes():
    assert check(pr(new_row())) == []
    assert check(copy.deepcopy(MAIN)) == []  # no new row is fine too
    assert check(pr(measured_row()), ledger=(LOCAL, LOCAL_ACTUAL)) == []


GOOD_RECALL = {"recall": 0.4, "independent_recall": 0.1, "week": "2026-W29", "passed": False,
               "curator_recall": {"tldrsec": {"recall": 0.9, "independent_recall": 0.2},
                                  "kev": {"recall": None, "independent_recall": None}}}  # fmt: skip


def test_recall_values_are_trusted_but_their_shape_is_checked():
    assert check(pr(new_row(recall=GOOD_RECALL))) == []
    assert check(pr(new_row(recall=None))) == []
    assert check(pr(new_row(recall={"recall": 0.5}))) == []  # rows from before the new keys


@pytest.mark.parametrize(
    "recall,problem",
    [
        ({**GOOD_RECALL, "independent_recall": 1.5}, "recall independent_recall is not a share"),
        ({**GOOD_RECALL, "recall": "0.9"}, "recall recall is not a share"),
        ({**GOOD_RECALL, "independent_recall": True}, "recall independent_recall is not a share"),
        ({**GOOD_RECALL, "curator_recall": ["tldrsec"]}, "curator_recall is not an object"),
        ({**GOOD_RECALL, "curator_recall": {"<b>x</b>": {"recall": 0.1}}}, "is malformed"),
        ({**GOOD_RECALL, "curator_recall": {"tldrsec": {"recall": -0.1}}}, "is malformed"),
        ({**GOOD_RECALL, "curator_recall": {"tldrsec": 0.9}}, "is malformed"),
        ("0.9", "recall is not an object"),
    ],
)
def test_a_malformed_recall_row_is_refused(recall, problem):
    assert any(problem in p for p in check(pr(new_row(recall=recall))))


LOCAL = {**RESERVE, "runner": "local"}
LOCAL_ACTUAL = {**LOCAL, "kind": "actual", "stories": 4, "cost_usd": 1.2}


def measured_row(cost: float = 1.2) -> dict:
    return new_row(runner="local", cost_usd=cost, cost_basis="measured")


@pytest.mark.parametrize(
    "row,ledger,needle",
    [
        # A session sets a low cost (env var, hand edit) with no actual row behind it.
        (measured_row(0.01), (LOCAL,), "cost is not its reserved charge"),
        (measured_row(0.01), (LOCAL, LOCAL_ACTUAL), "cost is not its measured charge"),
        # An earlier actual row is not the charge once a later one replaced it.
        (measured_row(1.2), (LOCAL, LOCAL_ACTUAL, {**LOCAL_ACTUAL, "cost_usd": 2.5}),
         "cost is not its measured charge"),
        # A cloud run can't measure its cost: an actual row on one proves nothing.
        (new_row(cost_usd=1.2, cost_basis="measured"),
         (RESERVE, {**RESERVE, "kind": "actual", "cost_usd": 1.2}), "is not a local run"),
        # Once measured, the reservation is no longer the run's charge.
        (new_row(runner="local"), (LOCAL, LOCAL_ACTUAL), "cost is not its measured charge"),
        (new_row(runner="local", cost_usd=1.2), (LOCAL, LOCAL_ACTUAL),
         "cost is not its measured charge"),  # right number, wrong basis
        (new_row(runner="local", cost_basis=None), (LOCAL,), "cost is not its reserved charge"),
    ],
)  # fmt: skip
def test_a_measured_charge_must_be_the_ledgers(row, ledger, needle):
    problems = check(pr(row), ledger=ledger)
    assert any(needle in p for p in problems), problems


def test_two_scans_on_one_day_are_matched_by_run_id():
    """budget.daily_runs: 2 (2026-12-08): the day's second scan PR adds its own row after the
    first scan's row merged. The gate matches a row to its ledger rows by run id, so a second
    reservation on the same date neither blocks the honest row nor lends it its charge."""
    first = {**LOCAL, "run_id": "L1"}
    first_actual = {**LOCAL_ACTUAL, "run_id": "L1", "cost_usd": 4.0}
    second = {**LOCAL, "run_id": "L2", "cost_usd": 2.5, "slot": 2}
    second_actual = {**LOCAL_ACTUAL, "run_id": "L2", "cost_usd": 1.2, "slot": 2}
    ledger = [first, first_actual, {**first, "kind": "done"}, second, second_actual]
    row_one = measured_row(4.0) | {"run_id": "L1", "ceiling_usd": 3.554}
    main = pr(row_one)  # the first scan's PR merged its row
    row_two = measured_row(1.2) | {"run_id": "L2", "ceiling_usd": 2.5}
    both = {"runs": main["runs"] + [row_two]}
    assert row_one["date"] == row_two["date"]
    assert cc.history_problems(main, both, ledger, RECOMPUTED) == []
    # The first run's charge is not the second's: same day, different run.
    forged = {"runs": main["runs"] + [{**row_two, "cost_usd": 4.0}]}
    problems = cc.history_problems(main, forged, ledger, RECOMPUTED)
    assert any("cost is not its measured charge" in p for p in problems), problems
    # And the second PR still adds one row at most.
    two_new = {"runs": main["runs"] + [row_two, {**row_two, "run_id": "L3"}]}
    assert cc.history_problems(main, two_new, ledger, RECOMPUTED) == [
        "history: 2 new rows; a scan adds at most one"
    ]


def test_rewriting_or_deleting_main_rows_fails():
    rewritten = pr(new_row())
    rewritten["runs"][1]["integrity"]["passed"] = True  # whitewash a failing run
    assert check(rewritten) == ["history: rows on main were rewritten or removed"]
    deleted = {"runs": [MAIN["runs"][0], MAIN["runs"][2], new_row()]}  # drop the failure
    assert check(deleted) == ["history: rows on main were rewritten or removed"]
    assert check({"runs": []}) == ["history: rows on main were rewritten or removed"]


def test_more_than_one_new_row_fails():
    second = new_row(run_id="C10")
    assert check(pr(new_row(), second)) == ["history: 2 new rows; a scan adds at most one"]


@pytest.mark.parametrize(
    "over,ledger,needle",
    [
        ({"run_id": "invented"}, (RESERVE,), "has no reservation on the budget ledger"),
        ({}, (), "has no reservation on the budget ledger"),
        ({"runner": "local"}, (RESERVE,), "runner/date disagree"),
        ({"date": "2026-07-16"}, (RESERVE,), "runner/date disagree"),
        ({"cost_usd": 0.5}, (RESERVE,), "cost is not its reserved charge"),
        ({"cost_usd": 0.5, "cost_basis": "measured"}, (RESERVE,), "is not a local run"),
        ({"ceiling_usd": 99.0}, (RESERVE,), "ceiling is not its reservation"),
        ({"integrity": {"passed": False}}, (RESERVE,), "integrity disagrees"),
        ({"golden": {**GOLDEN, "score": 1.0}}, (RESERVE,), "golden result is not the newest"),
        ({"golden": None}, (RESERVE,), "golden result is not the newest"),
        ({"cap_usd": 99.0}, (RESERVE,), "per-run cap is not main's"),
    ],
)
def test_a_forged_new_row_fails(over, ledger, needle):
    problems = check(pr(new_row(**over)), ledger=ledger)
    assert any(needle in p for p in problems), problems


def test_a_row_claiming_integrity_the_tree_does_not_have_fails():
    assert check(pr(new_row()), recomputed={**RECOMPUTED, "integrity": False})


def test_golden_staleness_alone_is_not_a_mismatch():
    assert (
        check(pr(new_row()), recomputed={**RECOMPUTED, "golden": {**GOLDEN, "stale": True}}) == []
    )


def test_merge_gate_history_check_reads_main_and_the_ledger(tmp_path, monkeypatch):
    evals = tmp_path / "data" / "evals"
    evals.mkdir(parents=True)
    (evals / "history.json").write_text(json.dumps(pr(new_row(integrity={"passed": False}))))
    (tmp_path / "config.yaml").write_text("budget:\n  monthly_cap_usd: 100\n")
    refs = {"BASE:data/evals/history.json": MAIN, "LEDGER:budget.json": {"runs": [RESERVE]}}
    monkeypatch.setattr(merge_gate, "git_json", lambda ref, default: refs.get(ref, default))
    import eval_history
    import eval_integrity

    monkeypatch.setattr(eval_integrity, "run", lambda: {"passed": True})
    monkeypatch.setattr(eval_history, "weekly", lambda *a: {**GOLDEN, "stale": False})
    problems = merge_gate.history_check("BASE", tmp_path, ledger_ref="LEDGER")
    assert problems == ["history: the new row's integrity disagrees with the merged tree"]
    refs["BASE:data/evals/history.json"] = pr(new_row(integrity={"passed": False}))
    assert merge_gate.history_check("BASE", tmp_path, ledger_ref="LEDGER") == []  # unchanged


@pytest.mark.parametrize(
    "path,ok",
    [
        ("data/evals/history.json", True),
        ("data/evals/golden.json", False),
        ("data/evals/golden-2026-07-14.json", False),
        ("data/evals/recall-2026-W29.json", False),  # a current-week file to block a refetch
        ("data/evals/recall-2099-W01.json", False),  # a future-dated score
    ],
)
def test_scan_prs_may_touch_only_the_history_file_under_evals(path, ok):
    assert (merge_guard.path_reason(path) is None) is ok

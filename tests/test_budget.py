"""Tests for scripts/budget.py — reserve before spend; the guard runs before LLM work (ISC-8)."""

from __future__ import annotations

import budget
import common
import pytest

TODAY = "2026-07-15"  # conftest pins the clock
MONTH = TODAY[:7]


def settings(cap=10.0, per_story=None, max_stories=8, uncalibrated=None) -> dict:
    return {
        "monthly_cap_usd": cap,
        "usd_per_story": per_story,
        "uncalibrated_run_usd": uncalibrated,
        "max_stories_per_run": max_stories,
    }


def row(run_id="r1", date="2026-07-02", kind="actual", cost=1.0, stories=4, runner="local"):
    return {
        "run_id": run_id,
        "date": date,
        "runner": runner,
        "kind": kind,
        "stories": stories,
        "cost_usd": cost,
    }


def test_no_cap_configured_skips():
    ok, reason = budget.check([], settings(cap=None), "local", TODAY)
    assert not ok and "monthly_cap_usd" in reason


def test_exhausted_month_skips_both_runners():
    runs = [row("a", cost=6.0), row("b", cost=4.0)]
    for runner in budget.RUNNERS:
        ok, reason = budget.check(runs, settings(cap=10.0), runner, TODAY)
        assert not ok and "exhausted" in reason


def test_reservation_counts_until_an_actual_replaces_it():
    reserved = [row("a", kind="reserve", cost=5.0, stories=0)]
    assert budget.month_spend(reserved, MONTH) == 5.0
    settled = reserved + [row("a", kind="actual", cost=1.5)]
    assert budget.month_spend(settled, MONTH) == 1.5


def test_failed_run_is_still_charged_its_reservation():
    runs = [row("a", kind="reserve", cost=10.0, stories=0, date="2026-07-02")]
    ok, reason = budget.check(runs, settings(cap=10.0, per_story=1.0), "cloud", TODAY)
    assert not ok and "exhausted" in reason


def test_previous_months_spend_does_not_count():
    runs = [row(date="2026-06-30", cost=50.0, stories=500)]
    ok, _ = budget.check(runs, settings(cap=10.0, per_story=0.1), "local", TODAY)
    assert ok


def test_a_finished_day_blocks_both_runners_unless_allowed():
    runs = [row("a", date=TODAY, kind="reserve", runner="cloud", cost=0.5, stories=0)]
    runs.append({**runs[0], "kind": "done", "cost_usd": 0, "stories": 5})
    for runner in budget.RUNNERS:
        ok, reason = budget.check(runs, settings(per_story=0.1), runner, TODAY)
        assert not ok and "finished" in reason
    ok, _ = budget.check(runs, settings(per_story=0.1), "local", TODAY, allow_repeat=True)
    assert ok


def test_a_failed_cloud_run_does_not_block_the_mac_fallback():
    failed_cloud = [row("c", date=TODAY, kind="reserve", runner="cloud", cost=0.5, stories=0)]
    ok, reason = budget.check(failed_cloud, settings(per_story=0.1), "local", TODAY)
    assert ok, reason
    ok, reason = budget.check(failed_cloud, settings(per_story=0.1), "cloud", TODAY)
    assert not ok and "already tried" in reason


def test_done_rows_cost_nothing_and_keep_the_reservation_charged():
    runs = [row("a", kind="reserve", cost=3.0, stories=0)]
    runs.append({**runs[0], "kind": "done", "cost_usd": 0, "stories": 2})
    assert budget.month_spend(runs, MONTH) == 3.0


def test_cloud_needs_calibration_and_local_needs_a_reserve():
    ok, reason = budget.check([], settings(uncalibrated=2.0), "cloud", TODAY)
    assert not ok and "local scan first" in reason
    ok, reason = budget.check([], settings(), "local", TODAY)
    assert not ok and "uncalibrated_run_usd" in reason
    ok, reason = budget.check([], settings(uncalibrated=2.0), "local", TODAY)
    assert ok and "reserves $2.00" in reason


def test_uncalibrated_reserve_must_fit_too():
    ok, reason = budget.check([], settings(cap=1.0, uncalibrated=2.0), "local", TODAY)
    assert not ok and "ceiling $2.00" in reason


def test_ceiling_must_fit_the_remaining_budget():
    runs = [row("m", cost=2.0, stories=2), row("r", kind="reserve", cost=6.0, stories=0)]
    # $1/story measured, $8 charged, $2 left
    ok, reason = budget.check(runs, settings(cap=10.0, max_stories=3), "cloud", TODAY)
    assert not ok and "ceiling $3.00" in reason
    ok, reason = budget.check(runs, settings(cap=10.0, max_stories=2), "cloud", TODAY)
    assert ok and "reserves $2.00" in reason


def test_per_story_is_the_worst_actual_run_so_padding_cannot_lower_it():
    runs = [row("a", cost=2.0, stories=4), row("b", kind="reserve", cost=99.0, stories=1)]
    assert budget.usd_per_story(runs) == pytest.approx(0.5)
    padded = runs + [row("c", cost=0.8, stories=8)]  # $0.10/story padding run
    assert budget.usd_per_story(padded) == pytest.approx(0.5)
    assert budget.usd_per_story(runs, override=0.25) == 0.25


def test_a_calibration_window_retires_an_old_outlier_but_not_to_padding():
    # 2026-10: the first run (3 stories, $0.44 each) set every later ceiling.
    first = row("a", cost=1.32, stories=3)  # $0.44/story
    honest = [row(f"h{i}", cost=1.68, stories=8) for i in range(5)]  # $0.21/story
    assert budget.usd_per_story([first, *honest]) == pytest.approx(0.44)  # no window
    assert budget.usd_per_story([first, *honest], window=5) == pytest.approx(0.21)
    assert budget.usd_per_story([first, *honest[:4]], window=5) == pytest.approx(0.44)
    padded = [first, *[row(f"p{i}", cost=0.8, stories=8) for i in range(4)]]  # $0.10/story
    assert budget.usd_per_story(padded, window=5) == pytest.approx(0.44)  # 4 pads aren't enough
    for off in (None, 0, -1):
        assert budget.usd_per_story([first, *honest], window=off) == pytest.approx(0.44)
    assert budget.usd_per_story([first], override=0.1, window=5) == 0.1


def test_a_padded_story_count_cannot_go_below_cost_over_the_cap():
    padded = [row("p", cost=2.0, stories=1000)]  # $0.002/story as claimed
    assert budget.usd_per_story(padded, max_stories=10) == pytest.approx(0.2)  # $2 / cap 10
    assert budget.usd_per_story(padded) == pytest.approx(0.002)  # no cap given: as before
    honest = [row("h", cost=2.0, stories=8)]
    assert budget.usd_per_story(honest, max_stories=10) == pytest.approx(0.25)  # untouched
    s = {**settings(cap=100.0, max_stories=10), "calibration_runs": 5}
    assert budget.run_ceiling(padded, s, "cloud")[0] == 2.0  # run_ceiling passes the cap


def test_a_run_with_two_actual_rows_counts_once_in_the_window():
    # The real 2026-10-19 run wrote actual(0 stories) then actual(3 stories).
    outlier = row("old", cost=1.32, stories=3)
    twice = [row("r2", cost=1.68, stories=8), row("r2", cost=1.68, stories=8)]
    runs = [outlier, *twice, row("r3", cost=1.68, stories=8)]
    assert budget.usd_per_story(runs, window=3) == pytest.approx(0.44)  # 3 runs, not 4 rows
    assert budget.usd_per_story(runs, window=2) == pytest.approx(0.21)
    superseded = [row("x", cost=9.0, stories=1), row("x", cost=0.8, stories=8)]
    assert budget.usd_per_story(superseded) == pytest.approx(0.1)  # the latest actual wins
    reordered = [
        row("a", cost=4.0, stories=4),
        row("b", cost=2.0, stories=4),
        row("a", cost=1.0, stories=4),
    ]
    assert budget.usd_per_story(reordered, window=1) == pytest.approx(0.25)  # "a" is newest


def test_headroom_scales_a_measured_rate_never_an_override_and_never_down():
    runs = [row("a", cost=2.0, stories=4)]  # $0.50/story
    s = {**settings(cap=100.0, max_stories=10), "ceiling_headroom": 1.5}
    assert budget.run_ceiling(runs, s, "cloud") == (7.5, "calibrated")
    assert budget.run_ceiling(runs, {**s, "usd_per_story": 0.25}, "cloud")[0] == 2.5
    assert budget.run_ceiling(runs, {**s, "ceiling_headroom": 0.5}, "cloud")[0] == 5.0
    assert budget.run_ceiling(runs, {**s, "ceiling_headroom": None}, "cloud")[0] == 5.0
    later = [*runs, row("b", cost=1.0, stories=4)]  # $0.25/story, the newest
    assert budget.run_ceiling(later, {**s, "calibration_runs": 1}, "cloud")[0] == 3.75
    assert budget.run_ceiling(later, s, "cloud")[0] == 7.5  # no window: the old worst


def test_real_config_fits_a_month_of_cloud_runs_at_the_measured_rate():
    """The 2026-10-22 run: 8 stories for $1.67. Cloud runs are charged the
    ceiling, one a day, so 31 of them must fit the monthly cap."""
    s = budget.budget_settings()
    assert s["calibration_runs"] >= 3  # padding has to repeat to move the ceiling
    assert s["ceiling_headroom"] * s["session_cap_fraction"] > 1  # a worst-rate run fits
    ceiling, _ = budget.run_ceiling([row("m", cost=1.6749, stories=8)], s, "cloud")
    assert 31 * ceiling <= s["monthly_cap_usd"]


@pytest.mark.parametrize(
    "bad",
    [
        {"cost_usd": -1000},
        {"cost_usd": float("nan")},
        {"cost_usd": True},
        {"stories": -1},
        {"date": "yesterday"},
        {"runner": "evil"},
        {"kind": "refund"},
        {"run_id": ""},
        {"run_id": "a|b"},
        {"run_id": "a\nb"},
    ],
)
def test_invalid_rows_fail_closed(tmp_path, bad):
    ledger = tmp_path / "ledger.json"
    common.save_json(ledger, {"runs": [{**row(), **bad}]})
    with pytest.raises(budget.LedgerError):
        budget.load_ledger(ledger)


def test_spend_report_shows_each_run_and_what_it_was_charged():
    runs = [
        row("L1", kind="reserve", cost=5.0, stories=0),
        row("L1", kind="actual", cost=1.8, stories=6),
        {**row("L1", kind="done", cost=0, stories=6)},
        row("C1", date="2026-07-03", kind="reserve", runner="cloud", cost=2.4, stories=0),
        row("old", date="2026-06-30", cost=40.0),
    ]
    report = budget.spend_report(runs, settings(cap=100.0), MONTH)
    assert "**$4.20 charged of $100.00.**" in report
    assert "| 2026-07-02 | local | `L1` | 6 | $1.80 | measured | yes |" in report
    assert "| 2026-07-03 | cloud | `C1` | 0 | $2.40 | reserved ceiling | no |" in report
    assert "`old`" not in report
    assert "no cap set" in budget.spend_report([], settings(cap=None), MONTH)


def write_config(tmp_path, cap="5.0", uncalibrated="2.0", per_story="null"):
    cfg = tmp_path / "config.yaml"
    cfg.write_text(
        "limits:\n  max_stories_per_run: 4\n"
        f"budget:\n  monthly_cap_usd: {cap}\n  usd_per_story: {per_story}\n"
        f"  uncalibrated_run_usd: {uncalibrated}\n"
    )
    return str(cfg)


def test_cli_refuses_a_missing_ledger_file(tmp_path, monkeypatch):
    monkeypatch.setenv("BUDGET_LEDGER", str(tmp_path / "never-fetched.json"))
    with pytest.raises(budget.LedgerError):
        budget.main(["--config", write_config(tmp_path), "check", "--runner", "local"])


def test_cli_session_limits(tmp_path, monkeypatch, capsys):
    ledger = tmp_path / "ledger.json"
    common.save_json(ledger, {"runs": []})
    monkeypatch.setenv("BUDGET_LEDGER", str(ledger))
    budget.main(["--config", write_config(tmp_path), "session-limits", "--runner", "local"])
    assert capsys.readouterr().out.strip() == "1.60 150"  # $2.00 reserve x 0.8; default turns


def test_cli_check_reserve_actual_cycle(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.json"
    common.save_json(ledger, {"runs": []})
    monkeypatch.setenv("BUDGET_LEDGER", str(ledger))
    cfg = write_config(tmp_path)
    assert budget.main(["--config", cfg, "check", "--runner", "local"]) == 0
    budget.main(["--config", cfg, "reserve", "--runner", "local", "--run-id", "L1"])
    budget.main(
        ["--config", cfg, "actual", "--run-id", "L1", "--stories", "4", "--cost-usd", "1.2"]
    )
    rows = common.load_json(ledger)["runs"]
    assert [r["kind"] for r in rows] == ["reserve", "actual"]
    assert rows[0]["cost_usd"] == 2.0 and rows[1]["cost_usd"] == 1.2
    # unfinished local run (no done row): the other runner may still go, calibrated
    assert budget.main(["--config", cfg, "check", "--runner", "cloud"]) == 0
    assert budget.main(["--config", cfg, "check", "--runner", "local"]) == budget.SKIP_EXIT


def test_cli_cloud_reserves_calibrated_ceiling(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.json"
    common.save_json(ledger, {"runs": [row("L0", date="2026-07-01", cost=2.0, stories=4)]})
    monkeypatch.setenv("BUDGET_LEDGER", str(ledger))
    cfg = write_config(tmp_path, cap="10.0")
    assert budget.main(["--config", cfg, "check", "--runner", "cloud"]) == 0
    budget.main(["--config", cfg, "reserve", "--runner", "cloud", "--run-id", "C1"])
    assert common.load_json(ledger)["runs"][-1]["cost_usd"] == 2.0  # 4 stories x $0.50


def test_cli_actual_refuses_a_cloud_reservation(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.json"
    held = row("C1", date=TODAY, kind="reserve", cost=2.0, stories=0, runner="cloud")
    common.save_json(ledger, {"runs": [held]})
    monkeypatch.setenv("BUDGET_LEDGER", str(ledger))
    cfg = write_config(tmp_path)
    args = ["--config", cfg, "actual", "--run-id", "C1", "--stories", "4", "--cost-usd", "0.1"]
    with pytest.raises(SystemExit, match="cloud run"):
        budget.main(args)
    assert common.load_json(ledger)["runs"] == [held]


def test_cli_actual_needs_a_reservation(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.json"
    common.save_json(ledger, {"runs": []})
    monkeypatch.setenv("BUDGET_LEDGER", str(ledger))
    cfg = write_config(tmp_path)
    with pytest.raises(SystemExit):
        budget.main(
            ["--config", cfg, "actual", "--run-id", "nope", "--stories", "1", "--cost-usd", "1"]
        )


def test_real_config_declares_the_guard_keys():
    s = budget.budget_settings()
    assert {"monthly_cap_usd", "usd_per_story", "uncalibrated_run_usd"} <= s.keys()
    assert s["max_stories_per_run"] > 0
    assert 0 < s["retry_max_usd"] <= 3  # a small, named allowance (3.0 since 2026-11-29)


def failed_empty(run_id="L1", cost=0.4, runner="local", outcome="analysis-empty") -> list[dict]:
    reserve = row(run_id, date=TODAY, kind="reserve", cost=2.0, stories=0, runner=runner)
    actual = {**reserve, "kind": "actual", "cost_usd": cost}
    if outcome:
        actual["outcome"] = outcome
    return [reserve, actual]


RETRY = {**settings(per_story=0.1), "retry_max_usd": 1.0}


def test_one_local_retry_after_a_cheap_analysis_empty_failure():
    ok, reason = budget.check(failed_empty(), RETRY, "local", TODAY)
    assert ok, reason
    # The retry's own reservation is the record: a second retry is blocked.
    second = failed_empty() + failed_empty("L2")[:1]
    ok, reason = budget.check(second, RETRY, "local", TODAY)
    assert not ok and "already tried" in reason
    second += failed_empty("L2")[1:]  # even when the retry also came back empty
    assert not budget.check(second, RETRY, "local", TODAY)[0]


@pytest.mark.parametrize(
    "runs, settings_",
    [
        (failed_empty(cost=1.0), RETRY),  # cost not below the limit
        (failed_empty(), {**RETRY, "retry_max_usd": None}),  # no allowance configured
        (failed_empty()[:1], RETRY),  # no actual row: outcome unknown
        (failed_empty(outcome=None), RETRY),  # failed some other way
        (failed_empty(runner="cloud"), RETRY),  # the cloud never retries
    ],
)
def test_no_retry_unless_local_cheap_and_analysis_empty(runs, settings_):
    runner = runs[0]["runner"]
    assert not budget.check(runs, settings_, runner, TODAY)[0]


def test_actual_rows_carry_only_known_outcomes():
    budget.validate_row(failed_empty()[1])
    with pytest.raises(budget.LedgerError):
        budget.validate_row({**failed_empty()[1], "outcome": "whatever"})


# ---------------------------------------------------------------- catch-up (2026-11-07)

CATCHUP = {
    **settings(cap=600.0, per_story=4.0),
    "catchup_monthly_usd": 50.0,
    "retry_max_usd": 1.0,
    "session_cap_fraction": 0.8,
}


def killed(run_id="K1", date=TODAY, cost=32.0) -> dict:
    """A run that reserved and never finished: killed mid-ingest (11-06) or crashed."""
    return row(run_id, date=date, kind="reserve", cost=cost, stories=0)


def spent_catchup(cost: float, date="2026-07-03") -> list[dict]:
    """An earlier day this month: the first run was killed, its catch-up cost `cost`."""
    return [
        killed("A1", date),
        row("A2", date=date, kind="reserve", cost=32.0, stories=0),
        row("A2", date=date, kind="actual", cost=cost, stories=8),
    ]


def test_a_killed_run_gets_one_catch_up_inside_the_pool():
    runs = [killed()]
    ok, reason = budget.check(runs, CATCHUP, "local", TODAY)
    assert ok and "catch-up" in reason, reason
    assert budget.clip_to_catchup(32.0, runs, CATCHUP, "local", TODAY) == 32.0
    # the session keeps the usual margin: 32 x 0.8
    assert budget.session_budget(runs, CATCHUP, "local", TODAY)[0] == 25.6


def test_the_pool_clips_the_reservation_and_the_session_keeps_a_margin():
    runs = spent_catchup(40.0) + [killed()]  # $10 left
    assert budget.catchup_left(runs, CATCHUP, TODAY) == 10.0
    assert budget.clip_to_catchup(32.0, runs, CATCHUP, "local", TODAY) == 10.0
    assert budget.session_budget(runs, CATCHUP, "local", TODAY)[0] == 8.0  # 10 x 0.8


def test_one_catch_up_a_day():
    runs = [killed(), row("K2", date=TODAY, kind="reserve", cost=10.0, stories=0)]
    ok, reason = budget.check(runs, CATCHUP, "local", TODAY)
    assert not ok and "already caught up" in reason


def test_a_spent_pool_starts_no_catch_up():
    ok, reason = budget.check(spent_catchup(49.5) + [killed()], CATCHUP, "local", TODAY)
    assert not ok and "pool spent" in reason


def test_catch_ups_off_by_default():
    off = {k: v for k, v in CATCHUP.items() if k != "catchup_monthly_usd"}
    ok, reason = budget.check([killed()], off, "local", TODAY)
    assert not ok and "catch-up runs are off" in reason


def test_a_finished_day_and_the_cloud_never_catch_up():
    ok, reason = budget.check([killed(), {**killed(), "kind": "done"}], CATCHUP, "local", TODAY)
    assert not ok and "already finished" in reason
    cloud = {**killed(), "runner": "cloud"}
    ok, reason = budget.check([cloud], CATCHUP, "cloud", TODAY)
    assert not ok and "catch-up" not in reason


def test_the_analysis_empty_retry_is_not_a_catch_up():
    """Opus on #168: the retry was clipped by, and charged to, the catch-up pool."""
    reserve = row("E1", date=TODAY, kind="reserve", cost=32.0, stories=0)
    empty = {**reserve, "kind": "actual", "cost_usd": 0.4, "outcome": "analysis-empty"}
    runs = spent_catchup(45.0) + [reserve, empty]  # pool has $5 left
    assert not budget.is_catchup(runs, CATCHUP, "local", TODAY)
    assert budget.clip_to_catchup(32.0, runs, CATCHUP, "local", TODAY) == 32.0
    assert budget.session_budget(runs, CATCHUP, "local", TODAY)[0] == 25.6
    retry = row("E1-retry", date=TODAY, kind="reserve", cost=32.0, stories=0)
    assert budget.catchup_left(runs + [retry], CATCHUP, TODAY) == 5.0  # not charged


def test_a_dear_analysis_empty_run_is_not_re_run_by_the_catch_up_path():
    """retry_max_usd stops a dear empty run being paid for twice, but `check` fell through
    to the catch-up branch and returned GO anyway (2026-11-17: $1.93 empty, then another run)."""
    reserve = row("E1", date=TODAY, kind="reserve", cost=32.0, stories=0)
    dear = {**reserve, "kind": "actual", "cost_usd": 1.5, "outcome": "analysis-empty"}
    ok, reason = budget.check([reserve, dear], CATCHUP, "local", TODAY)
    assert not ok and "not run again" in reason and "$1.50" in reason, reason


def test_a_cheap_empty_run_or_a_killed_run_keeps_its_second_chance():
    reserve = row("E1", date=TODAY, kind="reserve", cost=32.0, stories=0)
    cheap = {**reserve, "kind": "actual", "cost_usd": 0.4, "outcome": "analysis-empty"}
    assert budget.check([reserve, cheap], CATCHUP, "local", TODAY)[0]  # the retry
    assert budget.check([killed()], CATCHUP, "local", TODAY)[0]  # the catch-up
    other = {**reserve, "kind": "actual", "cost_usd": 3.0, "outcome": "session-capped"}
    assert budget.check([reserve, other], CATCHUP, "local", TODAY)[0]  # not analysis-empty


def test_no_retry_cap_means_no_limit_on_the_catch_up():
    reserve = row("E1", date=TODAY, kind="reserve", cost=32.0, stories=0)
    dear = {**reserve, "kind": "actual", "cost_usd": 9.0, "outcome": "analysis-empty"}
    no_cap = {k: v for k, v in CATCHUP.items() if k != "retry_max_usd"}
    assert budget.check([reserve, dear], no_cap, "local", TODAY)[0]


def test_a_backfill_session_is_never_capped_by_the_pool():
    runs = spent_catchup(45.0) + [killed()]
    assert budget.session_budget(runs, CATCHUP, "local", TODAY, backfill=True)[0] == 25.6


def test_a_first_run_is_never_clipped_by_the_pool():
    tiny = {**CATCHUP, "catchup_monthly_usd": 1.0}
    assert not budget.is_catchup([], tiny, "local", TODAY)
    assert budget.clip_to_catchup(32.0, [], tiny, "local", TODAY) == 32.0


# ---------------------------------------------------------------- dead runs
# 2026-11-06 and 11-11: a local run reserved its ceiling, was killed before it could
# write an `actual`, and stayed charged the whole ceiling ($43 and $41 against a
# typical $10 run) though the 11-11 one died during ingest.

TYPICAL = {"dead_run_charge": "typical", "calibration_runs": 5}


def dead_ledger():
    return [
        row("a", "2026-07-01", "reserve", 40.0),
        row("a", "2026-07-01", "actual", 8.0),
        row("a", "2026-07-01", "done", 0.0),
        row("b", "2026-07-02", "reserve", 40.0),  # killed: no actual, no done
        row("c", "2026-07-03", "reserve", 40.0),
        row("c", "2026-07-03", "actual", 12.0),
        row("c", "2026-07-03", "done", 0.0),
    ]


def test_a_dead_run_is_found_by_a_later_run_not_by_a_clock():
    assert budget.dead_runs(dead_ledger()) == {"b"}


def test_the_newest_reservation_is_never_dead():
    runs = [*dead_ledger()[:3], row("z", "2026-07-15", "reserve", 40.0)]
    assert budget.dead_runs(runs) == set()


def test_runs_with_an_actual_or_done_row_cloud_runs_and_backfills_are_never_dead():
    runs = [
        row("a", kind="reserve"), row("a", kind="actual"),
        row("b", kind="reserve"), row("b", kind="done"),
        row("c", kind="reserve", runner="cloud"),
        {**row("d", kind="reserve"), "backfill": "2026-07-01..2026-07-05"},
        row("e", kind="reserve"),
    ]  # fmt: skip
    assert budget.dead_runs(runs) == set()


def test_old_rule_charges_the_whole_ceiling_unless_configured():
    runs = dead_ledger()
    assert budget.month_spend(runs, "2026-07") == 60.0
    assert budget.month_spend(runs, "2026-07", {}) == 60.0
    assert budget.month_spend(runs, "2026-07", {"dead_run_charge": "ceiling"}) == 60.0


def test_a_dead_run_is_charged_a_typical_run_not_its_ceiling_and_never_zero():
    runs = dead_ledger()  # measured 8 and 12: median 10
    assert budget.typical_run_cost(runs, 5) == 10.0
    assert budget.month_spend(runs, "2026-07", TYPICAL) == 8.0 + 10.0 + 12.0


def test_a_dead_run_is_never_charged_more_than_its_own_ceiling():
    runs = [row("a", kind="reserve", cost=3.0), row("b", kind="actual", cost=20.0)]
    runs = [row("m", kind="actual", cost=20.0), *runs]
    charged = {r["run_id"]: r["cost_usd"] for r in budget.charged_runs(runs, TYPICAL)}
    assert charged["a"] == 3.0


def test_with_no_measured_run_the_ceiling_stands():
    runs = [row("a", kind="reserve", cost=40.0), row("b", kind="reserve", cost=40.0)]
    assert budget.month_spend(runs, "2026-07", TYPICAL) == 80.0


def test_the_typical_cost_uses_only_the_calibration_window_of_local_runs():
    runs = [row(str(i), kind="actual", cost=float(c)) for i, c in enumerate([100, 1, 2, 3])]
    runs.append(row("cl", kind="actual", cost=500.0, runner="cloud"))
    assert budget.typical_run_cost(runs, 3) == 2.0
    assert budget.typical_run_cost([], 3) is None


def test_effective_runs_stays_the_raw_view_the_history_gate_reads():
    charged = {r["run_id"]: r["cost_usd"] for r in budget.effective_runs(dead_ledger())}
    assert charged["b"] == 40.0


def test_the_check_uses_the_dead_run_rule_for_the_monthly_cap():
    """Cap $63, ceiling $4. Old rule: $60 spent, $3 left, so the run is refused. With the
    dead run charged a typical $10: $30 spent, $33 left, so it runs."""
    cfg = settings(cap=63.0, per_story=0.5, max_stories=8)
    assert budget.check(dead_ledger(), cfg, "local", "2026-07-15")[0] is False
    assert budget.check(dead_ledger(), {**cfg, **TYPICAL}, "local", "2026-07-15")[0] is True


def test_the_report_names_a_dead_run_and_its_basis():
    text = budget.spend_report(dead_ledger(), {"monthly_cap_usd": 100.0, **TYPICAL}, "2026-07")
    assert "dead run, typical cost (not measured)" in text
    assert "$30.00 charged of $100.00" in text


def test_a_late_row_of_an_older_run_cannot_kill_the_live_run():
    runs = [
        row("a", "2026-07-01", "reserve"),
        row("b", "2026-07-02", "reserve"),  # live: the newest reservation
        row("a", "2026-07-01", "actual", 9.0),  # an older run's late rows
        row("a", "2026-07-01", "done", 0.0),
    ]
    assert budget.dead_runs(runs) == set()


@pytest.mark.parametrize("late", [
    {"runner": "cloud", "kind": "reserve"},
    {"kind": "reserve", "backfill": "2026-06-01..2026-06-05"},
    {"kind": "done", "backfill": "2026-06-01..2026-06-05"},
])  # fmt: skip
def test_a_later_cloud_or_backfill_row_cannot_kill_a_daily_run(late):
    runs = [row("live", "2026-07-02", "reserve"), {**row("other", "2026-07-02"), **late}]
    assert budget.dead_runs(runs) == set()


def test_a_chain_of_dead_runs_is_each_found_and_the_newest_stays_live():
    runs = [row(x, kind="reserve") for x in "abc"]
    assert budget.dead_runs(runs) == {"a", "b"}


def test_two_reserves_for_one_run_count_from_the_first():
    runs = [row("a", kind="reserve"), row("a", kind="reserve"), row("b", kind="reserve")]
    assert budget.dead_runs(runs) == {"a"}


def test_the_typical_cost_ignores_zero_cost_runs_so_a_dead_run_is_never_free():
    runs = [row(str(i), kind="actual", cost=0.0) for i in range(5)]
    assert budget.typical_run_cost(runs, 5) is None
    ledger = [*runs, row("dead", kind="reserve", cost=40.0), row("next", kind="reserve", cost=40.0)]
    assert budget.month_spend(ledger, "2026-07", TYPICAL) == 80.0  # no typical: ceiling stands
    mixed = [row("x", kind="actual", cost=0.0), row("y", kind="actual", cost=6.0), *ledger[5:]]
    assert budget.typical_run_cost(mixed, 5) == 6.0


@pytest.mark.parametrize("window", [0, None, -1])
def test_a_missing_or_zero_window_uses_every_measured_run(window):
    runs = [row(str(i), kind="actual", cost=float(c)) for i, c in enumerate([2, 4, 6])]
    assert budget.typical_run_cost(runs, window) == 4.0


def dead_catchup_ledger() -> list[dict]:
    """One measured run (typical cost $4), a day whose first run was killed, a catch-up
    that was killed too (a later reservation proves it is over), and the live newest."""
    return [
        row("m1", "2026-07-01", "actual", 4.0),
        killed("A1", "2026-07-03"),
        row("A2", "2026-07-03", "reserve", 32.0, stories=0),
        killed("K", TODAY),
    ]


def test_catchup_spend_charges_a_dead_catch_up_a_typical_run_like_the_month_does():
    """2026-11-17: three killed retries were charged their full ceiling and the $50
    pool read $0 in one day. A killed run is charged a typical cost, as in month_spend."""
    cfg = {**CATCHUP, **TYPICAL}
    assert budget.catchup_spend(dead_catchup_ledger(), cfg, MONTH) == 4.0
    assert budget.catchup_left(dead_catchup_ledger(), cfg, TODAY) == 46.0


def test_catchup_spend_keeps_the_ceiling_when_dead_run_charge_is_not_typical():
    assert budget.catchup_spend(dead_catchup_ledger(), CATCHUP, MONTH) == 32.0


def test_a_live_newest_catch_up_is_still_charged_its_ceiling():
    """Only a run a later reservation proves dead gets the typical charge."""
    cfg = {**CATCHUP, **TYPICAL}
    runs = [
        row("m1", "2026-07-01", "actual", 4.0),
        killed("A1", TODAY),
        row("A2", TODAY, "reserve", 32.0, stories=0),  # the newest: may still be running
    ]
    assert budget.catchup_spend(runs, cfg, MONTH) == 32.0


# ---------------------------------------------------------------- the day's second scan (2026-12-08)
# budget.daily_runs: 2 lets the local runner finish a second daily scan ("slot 2") once the
# first finished and its PR is merged, while the local date is still the UTC budget day.

SLOTS = {**CATCHUP, "daily_runs": 2}
MERGED = {"slot": 2, "local_day": TODAY, "slot1_merged": True}


def first_scan(run_id="F1", cost=4.0) -> list[dict]:
    """The day's first scan, finished: reserved, measured, done."""
    reserve = row(run_id, date=TODAY, kind="reserve", cost=32.0, stories=0)
    return [
        reserve,
        {**reserve, "kind": "actual", "cost_usd": cost, "stories": 8},
        {**reserve, "kind": "done", "cost_usd": 0, "stories": 8},
    ]


def second(run_id="S1", kind="reserve", cost=32.0, **extra) -> dict:
    """A slot 2 row, as `reserve --slot 2` writes it (actual and done copy `slot`)."""
    return {**row(run_id, date=TODAY, kind=kind, cost=cost, stories=0), "slot": 2, **extra}


def test_the_second_scan_runs_after_a_finished_merged_first_scan():
    ok, reason = budget.check(first_scan(), SLOTS, "local", TODAY, **MERGED)
    assert ok and reason.startswith("second scan:") and "catch-up" not in reason, reason
    assert budget.clip_to_catchup(32.0, first_scan(), SLOTS, "local", TODAY, slot=2) == 32.0
    assert budget.session_budget(first_scan(), SLOTS, "local", TODAY, slot=2)[0] == 25.6


@pytest.mark.parametrize(
    "runs,settings_,over,needle",
    [
        (first_scan(), CATCHUP, {}, "daily_runs is not 2"),  # key absent
        (first_scan(), {**CATCHUP, "daily_runs": 1}, {}, "daily_runs is not 2"),
        (first_scan(), {**CATCHUP, "daily_runs": True}, {}, "daily_runs is not 2"),  # YAML yes
        (first_scan(), {**CATCHUP, "daily_runs": "2"}, {}, "daily_runs is not 2"),
        ([], SLOTS, {}, "first scan has not finished"),
        (first_scan()[:2], SLOTS, {}, "first scan has not finished"),  # measured, no done row
        ([killed("F1")], SLOTS, {}, "first scan has not finished"),
        (first_scan(), SLOTS, {"slot1_merged": False}, "PR is not merged"),
        (first_scan(), SLOTS, {"local_day": "2026-07-14"}, "is not the budget day"),  # after 16:00 PT
        (first_scan(), SLOTS, {"local_day": None}, "is not the budget day"),  # never asked
        (first_scan() + [second(), second(kind="done", cost=0)], SLOTS, {}, "2 scans already"),
        (first_scan(), {**SLOTS, "monthly_cap_usd": None}, {}, "monthly_cap_usd"),
    ],
)  # fmt: skip
def test_the_second_scan_is_refused(runs, settings_, over, needle):
    ok, reason = budget.check(runs, settings_, "local", TODAY, **{**MERGED, **over})
    assert not ok and needle in reason, reason


def test_the_second_scan_is_local_only():
    cloud = [{**r, "runner": "cloud"} for r in first_scan()]
    for runner in budget.RUNNERS:
        ok, reason = budget.check(cloud, SLOTS, runner, TODAY, **MERGED)
        assert ok == (runner == "local"), reason


def test_daily_runs_means_at_most_two():
    assert budget.daily_runs({}) == 1
    assert budget.daily_runs({"daily_runs": 0}) == 1
    assert budget.daily_runs({"daily_runs": 2}) == 2
    assert budget.daily_runs({"daily_runs": 5}) == 2  # only two slots exist


def test_the_first_scan_keeps_every_rule_with_the_second_scan_on():
    """Slot 1's answers are the same whether daily_runs is absent, 1 or 2, on every day shape."""
    empty = row("E1", date=TODAY, kind="reserve", cost=32.0, stories=0)
    days = [
        [],
        [killed()],
        first_scan(),
        [empty, {**empty, "kind": "actual", "cost_usd": 0.4, "outcome": "analysis-empty"}],
        [empty, {**empty, "kind": "actual", "cost_usd": 1.5, "outcome": "analysis-empty"}],
        spent_catchup(45.0) + [killed()],
        first_scan() + [second(), second(kind="actual", cost=3.0)],  # slot 2 rows present
    ]
    configs = [CATCHUP, {**CATCHUP, "daily_runs": 1}, SLOTS]
    for runs in days:
        answers = {
            (
                budget.check(runs, cfg, "local", TODAY),
                budget.check(runs, cfg, "cloud", TODAY),
                budget.is_catchup(runs, cfg, "local", TODAY),
                budget.clip_to_catchup(32.0, runs, cfg, "local", TODAY),
                budget.session_budget(runs, cfg, "local", TODAY),
                budget.catchup_spend(runs, cfg, MONTH),
            )
            for cfg in configs
        }
        assert len(answers) == 1, (runs, answers)


def test_a_finished_second_scan_still_blocks_the_first_slot():
    runs = first_scan() + [second(), second(kind="done", cost=0)]
    ok, reason = budget.check(runs, SLOTS, "local", TODAY)
    assert not ok and "already finished" in reason


def test_a_normal_second_scan_is_never_charged_to_the_catch_up_pool():
    runs = first_scan() + [second(), second(kind="actual", cost=3.0)]
    assert budget.catchup_spend(runs, SLOTS, MONTH) == 0.0
    assert not budget.is_catchup(runs + [second(kind="done", cost=0)], SLOTS, "local", TODAY, 2)


def test_a_killed_second_scan_gets_one_catch_up_inside_the_pool():
    runs = spent_catchup(40.0) + first_scan() + [second("S1")]  # pool: $10 left; S1 killed
    assert budget.is_catchup(runs, SLOTS, "local", TODAY, slot=2)
    assert not budget.is_catchup(runs, SLOTS, "local", TODAY)  # slot 1 finished: no catch-up
    ok, reason = budget.check(runs, SLOTS, "local", TODAY, **MERGED)
    assert ok and "second scan, catch-up run" in reason and "$10.00" in reason, reason
    assert budget.clip_to_catchup(32.0, runs, SLOTS, "local", TODAY, slot=2) == 10.0
    assert budget.session_budget(runs, SLOTS, "local", TODAY, slot=2)[0] == 8.0  # $10 x 0.8
    # The catch-up reserves (clipped) and is killed too: no third run, and it drew the pool.
    runs.append(second("S2", cost=10.0))
    ok, reason = budget.check(runs, SLOTS, "local", TODAY, **MERGED)
    assert not ok and "second scan already tried" in reason and "caught up once" in reason
    assert budget.catchup_spend(runs, SLOTS, MONTH) == 50.0  # 40 earlier + S2's 10


def test_a_spent_pool_starts_no_second_scan_catch_up():
    runs = spent_catchup(49.5) + first_scan() + [second("S1")]
    ok, reason = budget.check(runs, SLOTS, "local", TODAY, **MERGED)
    assert not ok and "pool spent" in reason, reason


def test_a_cheap_empty_second_scan_gets_exactly_one_retry_off_the_pool():
    empty = second("S1", kind="actual", cost=0.4, outcome="analysis-empty")
    runs = first_scan() + [second("S1"), empty]
    ok, reason = budget.check(runs, SLOTS, "local", TODAY, **MERGED)
    assert ok and "catch-up" not in reason, reason
    assert not budget.is_catchup(runs, SLOTS, "local", TODAY, slot=2)
    runs.append(second("S1-retry"))
    assert budget.catchup_spend(runs, SLOTS, MONTH) == 0.0  # the retry is not a catch-up
    ok, reason = budget.check(runs, SLOTS, "local", TODAY, **MERGED)
    assert not ok and "caught up once" in reason, reason


def test_a_dear_empty_second_scan_is_not_run_again():
    dear = second("S1", kind="actual", cost=1.5, outcome="analysis-empty")
    runs = first_scan() + [second("S1"), dear]
    ok, reason = budget.check(runs, SLOTS, "local", TODAY, **MERGED)
    assert not ok and "not run again" in reason, reason


def test_a_first_scan_catch_up_does_not_count_as_the_second_scans_try():
    """Slot 1 was killed, caught up and finished: slot 2 still has its own first run."""
    runs = [killed("F0")] + first_scan("F1")
    ok, reason = budget.check(runs, SLOTS, "local", TODAY, **MERGED)
    assert ok and "catch-up" not in reason, reason
    assert budget.catchup_spend(runs, SLOTS, MONTH) == 4.0  # F1 was slot 1's catch-up


def test_the_second_scan_must_fit_the_month():
    runs = [row("m", date="2026-07-02", cost=590.0, stories=8)] + first_scan()
    ok, reason = budget.check(runs, SLOTS, "local", TODAY, **MERGED)
    assert not ok and "exceeds" in reason, reason


def test_yesterdays_second_scan_never_touches_todays_first():
    yesterday = "2026-07-14"
    runs = [{**r, "date": yesterday} for r in first_scan() + [second("S1")]]  # S1 killed
    assert budget.check(runs, SLOTS, "local", TODAY)[0]
    assert not budget.is_catchup(runs, SLOTS, "local", TODAY)


def test_a_slot_on_a_row_is_two_and_never_on_a_backfill():
    budget.validate_row(second())
    for bad in (3, 1, "2", True, 2.0):
        with pytest.raises(budget.LedgerError):
            budget.validate_row(second(slot=bad))
    with pytest.raises(budget.LedgerError):
        budget.validate_row(second(backfill="2026-07-01..2026-07-07"))


def test_the_spend_report_names_the_second_scan():
    runs = first_scan() + [second(), second(kind="actual", cost=3.0)]
    report = budget.spend_report(runs, SLOTS, MONTH)
    assert "| local (second scan) | `S1` |" in report and "| local | `F1` |" in report


def slots_config(tmp_path, daily_runs="2", pool="5.0") -> str:
    cfg = tmp_path / "config.yaml"
    cfg.write_text(
        "limits:\n  max_stories_per_run: 4\n"
        "budget:\n  monthly_cap_usd: 50.0\n  usd_per_story: null\n  uncalibrated_run_usd: 2.0\n"
        f"  catchup_monthly_usd: {pool}\n  daily_runs: {daily_runs}\n"
    )
    return str(cfg)


def cli(cfg: str, *args: str) -> int:
    return budget.main(["--config", cfg, *args])


def test_cli_second_scan_cycle(tmp_path, monkeypatch, capsys):
    ledger = tmp_path / "ledger.json"
    common.save_json(ledger, {"runs": first_scan()})
    monkeypatch.setenv("BUDGET_LEDGER", str(ledger))
    cfg = slots_config(tmp_path)
    slot2 = ["check", "--runner", "local", "--slot", "2", "--local-day", TODAY]
    assert cli(cfg, *slot2) == budget.SKIP_EXIT  # merged defaults to no
    assert cli(cfg, *slot2, "--slot1-merged", "no") == budget.SKIP_EXIT
    assert cli(cfg, *slot2, "--slot1-merged", "yes") == 0
    assert cli(cfg, "reserve", "--runner", "local", "--run-id", "S1", "--slot", "2") == 0
    cli(cfg, "actual", "--run-id", "S1", "--stories", "3", "--cost-usd", "1.1")
    cli(cfg, "done", "--run-id", "S1", "--stories", "3")
    rows = common.load_json(ledger)["runs"][3:]
    kinds = [(r["kind"], r.get("slot")) for r in rows]
    assert kinds == [("reserve", 2), ("actual", 2), ("done", 2)]
    capsys.readouterr()
    assert cli(cfg, "run-info", "--run-id", "S1") == 0
    assert capsys.readouterr().out.strip() == f"{TODAY} 2"
    cli(cfg, "run-info", "--run-id", "F1")
    assert capsys.readouterr().out.strip() == f"{TODAY} 1"
    assert cli(cfg, *slot2, "--slot1-merged", "yes") == budget.SKIP_EXIT  # both slots done
    assert cli(cfg, "check", "--runner", "local") == budget.SKIP_EXIT


def test_cli_second_scan_refuses_repeat_backfill_and_cloud(tmp_path, monkeypatch):
    ledger = tmp_path / "ledger.json"
    common.save_json(ledger, {"runs": first_scan()})
    monkeypatch.setenv("BUDGET_LEDGER", str(ledger))
    cfg = slots_config(tmp_path)
    slot2 = ["check", "--runner", "local", "--slot", "2", "--local-day", TODAY]
    with pytest.raises(SystemExit, match="allow-repeat"):
        cli(cfg, *slot2, "--slot1-merged", "yes", "--allow-repeat")
    with pytest.raises(SystemExit, match="never a backfill"):
        cli(cfg, "reserve", "--runner", "cloud", "--run-id", "S1", "--slot", "2")
    with pytest.raises(SystemExit):
        cli(cfg, "run-info", "--run-id", "nope")
    assert len(common.load_json(ledger)["runs"]) == 3  # nothing reserved


def test_cli_second_scan_catch_up_session_is_capped_by_the_pool(tmp_path, monkeypatch, capsys):
    ledger = tmp_path / "ledger.json"
    common.save_json(ledger, {"runs": first_scan() + [second("S1", cost=2.0)]})  # S1 killed
    monkeypatch.setenv("BUDGET_LEDGER", str(ledger))
    cfg = slots_config(tmp_path, pool="2.0")
    capsys.readouterr()
    # Ceiling: F1's $4 over 8 stories, capped at 4 a run = $1/story x 4 = $4.
    cli(cfg, "session-limits", "--runner", "local", "--slot", "2")
    assert capsys.readouterr().out.strip() == "1.60 150"  # min($4 x 0.8, pool $2 x 0.8)
    cli(cfg, "session-limits", "--runner", "local")  # slot 1 finished: never a catch-up
    assert capsys.readouterr().out.strip() == "3.20 150"

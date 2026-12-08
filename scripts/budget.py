#!/usr/bin/env python3
"""
budget.py — The scan's spend guard and ledger (ISA ISC-8).

A cloud routine cannot read its remaining credit balance or its own token use
(routines.md § Usage and limits), so the pipeline keeps its own ledger on the
`budget-ledger` branch. run_scan.sh always appends to a fresh copy fetched from
that branch, never to a working-tree file the model could edit.

Reserve before spending. Once `check` passes, `pre` appends a `reserve` row for
the run's whole ceiling (max_stories_per_run × measured per-story cost, or
`uncalibrated_run_usd` before any calibration). A run that fails halfway is
therefore still charged. Local runs append an `actual` row with the
`total_cost_usd` that `claude -p --output-format json` reported, after the
session and before `post`, so the scan PR shows it; an actual row replaces its
run's reservation (the latest actual row wins). Cloud runs keep the reservation: their true
cost is unreadable, so they are charged the ceiling.

`check` refuses when no cap is set, the month's spend has reached it, the run
ceiling no longer fits, a cloud run has no calibration yet, or any run already
happened today (unless --allow-repeat). One exception: a local run whose
`actual` row says `outcome: analysis-empty` and cost less than
`budget.retry_max_usd` may be followed by exactly one more local run that day.
The retry's own reservation is the record: a second tried run id blocks the day. The settings come from the config file
passed with --config, which run_scan.sh takes from origin/main.

Two tiers (select_batch.py, 2026-10-23): a run analyzes up to
`max_stories_per_run` stories in depth and writes up to `max_news_per_run`
short news briefs. A brief costs a fraction of a story, `news_cost_ratio`
(config.yaml states the assumption), so a run's size is counted in story
units: deep + news_cost_ratio x news. The ceiling is the per-unit rate x
headroom x (max_stories_per_run + news_cost_ratio x max_news_per_run), and
calibration divides a run's measured cost by its own units, each count
clamped to its cap. An actual row carries `news` when the run wrote briefs;
rows without it are deep-only, as before. Still one row per run.

Backfill (issue #52, scripts/backfill.sh): `check --backfill FROM..TO` and
`reserve --backfill FROM..TO` label a local run as one backfill chunk. Its rows
carry `backfill: "FROM..TO"` (actual and done rows copy it from the
reservation), so they never count as the day's scan, and `check_backfill`
enforces the campaign config.yaml `backfill:` approves on main: chunks inside
its window, none overlapping a finished chunk, at most `max_runs` started and
`max_usd` charged (this run's ceiling included), and the monthly cap.

The day's second scan (2026-12-08): with `budget.daily_runs: 2` the local runner may
finish a second daily scan on the same UTC day ("slot 2"). `check --slot 2` admits it
only when the day's first scan has a `done` row, the second has none, the first scan's
PR is merged (`--slot1-merged yes`, which run_scan.sh asks GitHub for), and the local
date is still the UTC budget day (`--local-day`: after 16:00 Pacific the UTC day has
turned). A slot 2 reservation carries `slot: 2` (its actual and done rows copy it), so
the day rules (one cheap analysis-empty retry or one catch-up inside the pool) apply to
each slot on its own: slot 2's first run is never charged to the catch-up pool, and its
one extra run is clipped to the pool like any catch-up. Rows without `slot` are slot 1,
which keeps every rule it had; with the key absent or 1, nothing changes.

Usage:
    python scripts/budget.py --config CFG check --runner cloud     # exit 0 go, 3 skip
    python scripts/budget.py --config CFG check --runner local --slot 2 \
        --local-day 2026-12-08 --slot1-merged yes                  # the day's second scan
    python scripts/budget.py --config CFG run-info --run-id ID     # "<date> <slot>"
    python scripts/budget.py --config CFG reserve --runner cloud --run-id ID
    python scripts/budget.py --config CFG actual --run-id ID --stories 6 --cost-usd 1.84
    python scripts/budget.py --config CFG actual --run-id ID --stories 25 --news 30 --cost-usd 8.1
    python scripts/budget.py --config CFG actual --run-id ID --stories 0 --cost-usd 0.4 \
        --outcome analysis-empty
    python scripts/budget.py --config CFG status          # this month's spend report (markdown)
    python scripts/budget.py --config CFG done --run-id ID --stories 6
    python scripts/budget.py --config CFG session-limits --runner local  # "<usd> <turns>"
"""

from __future__ import annotations

import argparse
import math
import os
import re
import statistics
import sys
from collections.abc import Iterable
from datetime import date, timedelta
from pathlib import Path

import common as c

SKIP_EXIT = 3
RUNNERS = ("cloud", "local")
KINDS = ("reserve", "actual", "done")  # done: post finished; costs nothing
# optional on an actual row: why the run failed (analysis-empty allows one
# retry), or that its session hit --max-budget-usd / --max-turns and post
# shipped what it had merged (session-capped)
OUTCOMES = ("analysis-empty", "session-capped")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
WINDOW_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.\.(\d{4}-\d{2}-\d{2})$")  # a backfill row's window
RUN_ID_RE = re.compile(r"^[A-Za-z0-9._-]{1,80}$")  # also keeps SPEND.md's table intact
SLOT2 = 2  # the day's second scan; a row without `slot` is the first (budget.daily_runs)
DEFAULT_LEDGER = c.DATA_DIR / "_budget_ledger.json"


class LedgerError(ValueError):
    """A ledger row that doesn't match the schema: fail closed, never guess."""


def ledger_path() -> Path:
    return Path(os.environ.get("BUDGET_LEDGER", DEFAULT_LEDGER))


def validate_row(row: dict) -> dict:
    cost, stories = row.get("cost_usd"), row.get("stories")
    ok = (
        isinstance(row.get("run_id"), str)
        and RUN_ID_RE.match(row["run_id"]) is not None
        and DATE_RE.match(str(row.get("date", ""))) is not None
        and row.get("runner") in RUNNERS
        and row.get("kind") in KINDS
        and _count_ok(stories)
        and _count_ok(row.get("news", 0))
        and isinstance(cost, int | float)
        and not isinstance(cost, bool)
        and math.isfinite(cost)
        and cost >= 0
        and row.get("outcome", OUTCOMES[0]) in OUTCOMES
        and ("backfill" not in row or WINDOW_RE.fullmatch(str(row["backfill"])) is not None)
        and ("slot" not in row or (type(row["slot"]) is int and row["slot"] == SLOT2))
        and not ("slot" in row and "backfill" in row)
    )
    if not ok:
        raise LedgerError(f"invalid ledger row: {row}")
    return row


def _count_ok(n: object) -> bool:
    return isinstance(n, int) and not isinstance(n, bool) and n >= 0


def load_ledger(path: Path) -> list[dict]:
    data = c.load_json(path, default={"runs": []})
    return [validate_row(r) for r in data.get("runs", [])]


def budget_settings(config: Path | str = c.CONFIG_FILE) -> dict:
    raw = c.load_yaml(Path(config))
    settings = dict(raw.get("budget") or {})
    limits = raw.get("limits", {})
    settings["max_stories_per_run"] = int(limits.get("max_stories_per_run", 8))
    settings["max_news_per_run"] = max(0, int(limits.get("max_news_per_run", 0) or 0))
    settings["max_turns"] = int(limits.get("max_turns", 150))
    settings["backfill"] = dict(raw.get("backfill") or {})
    return settings


def is_backfill(row: dict) -> bool:
    return "backfill" in row


def row_slot(row: dict) -> int:
    """Which of the day's scans a row belongs to: 2 when it says so, else 1."""
    return SLOT2 if row.get("slot") == SLOT2 else 1


def daily_runs(settings: dict) -> int:
    """budget.daily_runs: how many daily scans may finish on one UTC day. Only two
    slots exist, so 2 or more means 2; a missing, malformed or smaller value means 1
    (one scan a day, as before). Never a bool: YAML `yes` is not a count."""
    raw = settings.get("daily_runs")
    if isinstance(raw, int) and not isinstance(raw, bool) and raw >= SLOT2:
        return SLOT2
    return 1


def slot_day_rows(runs: list[dict], today: str, slot: int = 1) -> list[dict]:
    """Today's daily (non-backfill) rows as one slot's day rules read them, in ledger
    order. Slot 1 reads every daily row of the day, as it always did (a slot 2 row
    exists only after slot 1's done row, so it changes no slot 1 answer); slot 2 reads
    its own rows only, so slot 1's runs are never counted as its tries."""
    rows = [r for r in runs if r["date"] == today and not is_backfill(r)]
    return rows if slot == 1 else [r for r in rows if row_slot(r) == slot]


def effective_runs(runs: Iterable[dict]) -> list[dict]:
    """One row per run: its `actual` row if it has one, else its reservation."""
    by_run: dict[str, dict] = {}
    for r in runs:
        if r["kind"] == "done":
            continue
        if r["kind"] == "actual" or r["run_id"] not in by_run:
            by_run[r["run_id"]] = r
    return list(by_run.values())


def dead_runs(runs: list[dict]) -> set[str]:
    """Local, non-backfill runs that reserved, never recorded an `actual` or a `done`
    row, and were followed by a later local run's reservation: the session was killed
    before it could report (2026-11-06 and 11-11, $83.88 of reservations). A clock is
    not needed: a later daily run starting proves the earlier one is over, so the
    newest reservation is never counted. Only reservations are compared, so a late
    `done` row of an older run, or a backfill or cloud row, can't kill a live run."""
    closed = {r["run_id"] for r in runs if r["kind"] in ("actual", "done")}
    starts: dict[str, int] = {}
    for i, r in enumerate(runs):
        if r["kind"] == "reserve" and r["runner"] == "local" and not is_backfill(r):
            starts.setdefault(r["run_id"], i)
    newest = max(starts.values(), default=-1)
    return {rid for rid, i in starts.items() if rid not in closed and i < newest}


def typical_run_cost(runs: list[dict], window: int | None) -> float | None:
    """The median measured cost of the last `window` local runs (all if none). A run
    that cost nothing is not typical, so zero-cost actuals are skipped: the dead-run
    charge is never zero."""
    latest: dict[str, float] = {}
    for r in runs:
        if r["kind"] == "actual" and r["runner"] == "local" and not is_backfill(r):
            latest.pop(r["run_id"], None)
            latest[r["run_id"]] = float(r["cost_usd"])
    costs = [x for x in latest.values() if x > 0]
    if window is not None and int(window) > 0:
        costs = costs[-int(window) :]
    return round(statistics.median(costs), 4) if costs else None


def charged_runs(runs: list[dict], settings: dict | None = None) -> list[dict]:
    """effective_runs with the dead-run rule applied when `budget.dead_run_charge` is
    `typical`: a dead run is charged a typical run's cost, never more than its own
    ceiling and never zero (a kill mid-session may have spent real tokens, which no
    row records). Anything else keeps the old rule: charged the whole ceiling."""
    rows = effective_runs(runs)
    cfg = settings or {}
    if cfg.get("dead_run_charge") != "typical":
        return rows
    dead = dead_runs(runs)
    typical = typical_run_cost(runs, cfg.get("calibration_runs")) if dead else None
    if typical is None:
        return rows
    return [
        (
            {**r, "cost_usd": min(float(r["cost_usd"]), typical), "dead": True}
            if r["run_id"] in dead and r["kind"] == "reserve"
            else r
        )
        for r in rows
    ]


def month_spend(runs: list[dict], month: str, settings: dict | None = None) -> float:
    rows = charged_runs(runs, settings)
    return round(sum(float(r["cost_usd"]) for r in rows if r["date"].startswith(month)), 4)


def news_ratio(settings: dict) -> float:
    """What one news brief costs, in stories (budget.news_cost_ratio). Missing
    means 1: until it is stated, a brief is priced like a story."""
    raw = settings.get("news_cost_ratio")
    return 1.0 if raw is None else max(0.0, float(raw))


def run_units(
    row: dict, ratio: float = 0.0, max_stories: int | None = None, max_news: int | None = None
) -> float:
    """A run's size in story units: deep stories + ratio x news briefs, each
    count clamped to its cap (post refuses more, so a bigger count is padding)."""
    stories, news = row["stories"], int(row.get("news", 0))
    if max_stories is not None:
        stories = min(stories, max_stories)
    if max_news is not None:
        news = min(news, max_news)
    return stories + ratio * news


def usd_per_story(
    runs: list[dict],
    override: float | None = None,
    window: int | None = None,
    max_stories: int | None = None,
    ratio: float = 0.0,
    max_news: int | None = None,
) -> float | None:
    """Worst measured cost per story across runs, or the config override.

    The worst run, not the mean: padding one run with cheap stories can't lower
    the ceiling every later cloud run is charged. With `window`, the worst of
    the last `window` measured runs only, so one early outlier doesn't price
    every later run forever (the first run, 3 stories at $0.44 each, set the
    ceiling while the 8-story run cost $0.21 each). Lowering it then takes
    `window` padded runs in a row, each still charged its measured cost.

    One row per run (its latest `actual`, as in effective_runs), so a run with
    two actual rows can't fill two window slots. With `max_stories`, a row's
    story count is capped at it: post refuses more, so a bigger count is padding.
    A row's news briefs count `ratio` of a story each (capped at `max_news`):
    see run_units.
    """
    if override is not None:
        return float(override)
    latest: dict[str, dict] = {}
    for r in runs:
        if r["kind"] == "actual":
            latest.pop(r["run_id"], None)  # re-insert: order by each run's latest row
            latest[r["run_id"]] = r
    sized = [(r, run_units(r, ratio, max_stories or None, max_news)) for r in latest.values()]
    measured = [r["cost_usd"] / units for r, units in sized if units > 0]
    if window is not None and int(window) > 0:  # 0 or less: every measured run
        measured = measured[-int(window) :]
    return max(measured) if measured else None


def run_ceiling(
    runs: list[dict], settings: dict, runner: str, units_ratio: float | None = None
) -> tuple[float | None, str]:
    """The most one run may cost, or (None, reason) when it can't be bounded.

    A measured rate is multiplied by `ceiling_headroom` (default 1): the local
    session's hard cap is `session_cap_fraction` of this ceiling, so a run as
    expensive as the worst one measured must still fit under it. `units_ratio`
    prices the news cap's briefs at a different ratio than calibration used
    (session_limits passes the pessimistic `session_news_ratio`).
    """
    override = settings.get("usd_per_story")
    ratio, max_news = news_ratio(settings), int(settings.get("max_news_per_run") or 0)
    per_story = usd_per_story(
        runs,
        override,
        settings.get("calibration_runs"),
        settings["max_stories_per_run"],
        ratio,
        max_news,
    )
    if per_story is not None:
        headroom = (
            1.0 if override is not None else max(1.0, float(settings.get("ceiling_headroom") or 1))
        )
        brief = ratio if units_ratio is None else units_ratio
        units = settings["max_stories_per_run"] + brief * max_news
        return round(per_story * headroom * units, 4), "calibrated"
    if runner == "cloud":
        return None, "no measured per-story cost yet: run one local scan first"
    reserve = settings.get("uncalibrated_run_usd")
    if reserve is None:
        return None, "no calibration and no budget.uncalibrated_run_usd for a first local run"
    return round(float(reserve), 4), "uncalibrated reserve"


def retry_allowed(today_rows: list[dict], tried: set[str], settings: dict, runner: str) -> bool:
    """One local retry a day: the only earlier attempt failed analysis-empty and
    its measured cost stayed under budget.retry_max_usd."""
    limit = settings.get("retry_max_usd")
    if runner != "local" or len(tried) != 1 or limit is None:
        return False
    (run_id,) = tried
    return any(
        r["run_id"] == run_id
        and r["kind"] == "actual"
        and r.get("outcome") == "analysis-empty"
        and r["cost_usd"] < float(limit)
        for r in today_rows
    )


def _local_starts(rows: list[dict]) -> list[str]:
    """Daily local run ids in start (ledger) order."""
    out: list[str] = []
    for r in rows:
        if r["kind"] == "reserve" and r["runner"] == "local" and not is_backfill(r):
            if r["run_id"] not in out:
                out.append(r["run_id"])
    return out


def is_catchup(runs: list[dict], settings: dict, runner: str, today: str, slot: int = 1) -> bool:
    """A local run on a day the local runner already started a scan that never
    finished (killed, crashed, or failed in post). The analysis-empty retry
    (retry_allowed) is not a catch-up: it keeps its own rule. Judged per slot: a
    killed second scan makes the next second-scan run a catch-up, never slot 1's."""
    rows = slot_day_rows(runs, today, slot)
    tried = set(_local_starts(rows))
    return (
        runner == "local"
        and bool(tried)
        and not any(r["kind"] == "done" for r in rows)
        and not retry_allowed(rows, tried, settings, runner)
    )


def catchup_spend(runs: list[dict], settings: dict, month: str) -> float:
    """What this month's catch-up runs cost: every daily local run after the first
    of its day, except the analysis-empty retry that day's first run allowed. Charged
    like the month (charged_runs): a killed run that never recorded an `actual` costs a
    typical run, not its whole reservation. At the full ceiling, the killed retries of
    2026-11-17 took the $50 pool to $0 though the measured runs that day cost a few dollars."""
    later: set[str] = set()
    for day in {r["date"] for r in runs if r["date"].startswith(month)}:
        daily = [r for r in runs if r["date"] == day and not is_backfill(r)]
        for slot in (1, SLOT2):  # each slot's first run (and its cheap retry) is no catch-up
            rows = [r for r in daily if row_slot(r) == slot]
            starts = _local_starts(rows)
            if not starts:
                continue
            skip = 2 if retry_allowed(rows, {starts[0]}, settings, "local") else 1
            later.update(starts[skip:])
    charged = charged_runs(runs, settings)
    return round(sum(float(r["cost_usd"]) for r in charged if r["run_id"] in later), 4)


def catchup_left(runs: list[dict], settings: dict, today: str) -> float | None:
    """What the month's catch-up pool (budget.catchup_monthly_usd) has left, or
    None when catch-up runs are off."""
    pool = settings.get("catchup_monthly_usd")
    if pool is None:
        return None
    return round(float(pool) - catchup_spend(runs, settings, today[:7]), 4)


def expensive_empty_run(runs: list[dict], tried: set[str], settings: dict, today: str):
    """The cost of today's run if it failed analysis-empty at or over budget.retry_max_usd,
    else None. That cap exists so a dear empty run is not paid for twice; the catch-up
    path (a day that never finished) used to run it again anyway."""
    limit = settings.get("retry_max_usd")
    if limit is None:
        return None
    for r in runs:
        if (
            r["date"] == today
            and r["run_id"] in tried
            and r["kind"] == "actual"
            and r.get("outcome") == "analysis-empty"
            and r["cost_usd"] >= float(limit)
        ):
            return r["cost_usd"]
    return None


def catchup_problem(tried: set[str], runs: list[dict], settings: dict, today: str) -> str | None:
    """Why a catch-up can't start (None: it may). One per day, inside the pool, and never
    after an analysis-empty run that cost retry_max_usd or more."""
    left = catchup_left(runs, settings, today)
    if left is None:
        return "catch-up runs are off (budget.catchup_monthly_usd)"
    dear = expensive_empty_run(runs, tried, settings, today)
    if dear is not None:
        limit = float(settings["retry_max_usd"])
        return (
            f"the earlier run failed analysis-empty at ${dear:.2f}, not under "
            f"retry_max_usd ${limit:.2f}: not run again"
        )
    if len(tried) != 1:
        return f"the local runner already caught up once on {today}"
    if left < float(settings.get("catchup_min_usd") or 1.0):
        pool = float(settings["catchup_monthly_usd"])
        return f"catch-up pool spent: ${left:.2f} of ${pool:.2f} left"
    return None


def clip_to_catchup(
    ceiling: float, runs: list[dict], settings: dict, runner: str, today: str, slot: int = 1
):
    """A catch-up run reserves no more than the pool left."""
    catchup = is_catchup(runs, settings, runner, today, slot)
    left = catchup_left(runs, settings, today) if catchup else None
    return ceiling if left is None else round(min(ceiling, max(left, 0.0)), 4)


def check(
    runs: list[dict],
    settings: dict,
    runner: str,
    today: str,
    allow_repeat: bool = False,
    slot: int = 1,
    local_day: str | None = None,
    slot1_merged: bool = False,
) -> tuple[bool, str]:
    """Decide whether a daily run may start LLM work. Returns (ok, reason).
    `slot` 2 is the day's second scan (check_slot2); `local_day` and `slot1_merged`
    are facts only the caller can see, and slot 1 ignores them."""
    if slot == SLOT2:
        return check_slot2(runs, settings, runner, today, local_day, slot1_merged)
    cap = settings.get("monthly_cap_usd")
    if cap is None:
        return False, "no budget configured: set budget.monthly_cap_usd in config.yaml"
    if not allow_repeat:
        # A day is done once any run finished it. A run that failed doesn't
        # block the other runner (the Mac falls back for a failed cloud run),
        # but a runner never retries its own failed day unattended. Backfill
        # runs are never the day's scan: they neither finish nor try a day.
        today_rows = [r for r in runs if r["date"] == today and not is_backfill(r)]
        if any(r["kind"] == "done" for r in today_rows):
            return False, f"a scan already finished on {today}"
        tried = {
            r["run_id"] for r in today_rows if r["kind"] == "reserve" and r["runner"] == runner
        }
        if tried and not retry_allowed(today_rows, tried, settings, runner):
            # A catch-up: the day's run never finished. One, inside its own pool.
            why = catchup_problem(tried, runs, settings, today)
            if runner != "local" or why:
                return False, f"the {runner} runner already tried on {today}" + (
                    f" ({why})" if runner == "local" else ""
                )
            ok, reason = fits_month(runs, settings, runner, today, catchup=True)
            return ok, f"catch-up run: {reason}" if ok else reason
    return fits_month(runs, settings, runner, today)


def slot2_problem(
    runs: list[dict],
    settings: dict,
    runner: str,
    today: str,
    local_day: str | None,
    slot1_merged: bool,
) -> str | None:
    """Why the day's second scan can't start (None: the slot is open; its day rules and
    the month still apply). Ledger facts before the merge fact, so the reason names the
    real blocker."""
    if daily_runs(settings) < SLOT2:
        return "a second daily scan is off (budget.daily_runs is not 2)"
    if runner != "local":
        return "the second daily scan runs only on the local runner (its cost is measured)"
    if local_day != today:
        return (
            f"the local date {local_day} is not the budget day {today} (the UTC day turns "
            "at 16:00 Pacific): no second scan"
        )
    first = [r for r in slot_day_rows(runs, today) if row_slot(r) == 1]
    if not any(r["kind"] == "done" for r in first):
        return f"the day's first scan has not finished on {today}"
    if any(r["kind"] == "done" for r in slot_day_rows(runs, today, SLOT2)):
        return f"{SLOT2} scans already finished on {today} (budget.daily_runs)"
    if not slot1_merged:
        return (
            "the day's first scan PR is not merged: the second scan waits for it, so it "
            "dedupes against main and does not pay to analyze the same candidates again"
        )
    return None


def check_slot2(
    runs: list[dict],
    settings: dict,
    runner: str,
    today: str,
    local_day: str | None,
    slot1_merged: bool,
) -> tuple[bool, str]:
    """The day's second scan: slot2_problem, then slot 1's own day rules applied to slot
    2's rows alone (one cheap analysis-empty retry, or one catch-up inside the shared
    catch-up pool, never both), then the monthly cap. There is no --allow-repeat here."""
    if settings.get("monthly_cap_usd") is None:
        return False, "no budget configured: set budget.monthly_cap_usd in config.yaml"
    why = slot2_problem(runs, settings, runner, today, local_day, slot1_merged)
    if why:
        return False, why
    rows = slot_day_rows(runs, today, SLOT2)
    tried = set(_local_starts(rows))
    if tried and not retry_allowed(rows, tried, settings, runner):
        why = catchup_problem(tried, runs, settings, today)
        if why:
            return False, f"the second scan already tried on {today} ({why})"
        ok, reason = fits_month(runs, settings, runner, today, catchup=True, slot=SLOT2)
        return ok, f"second scan, catch-up run: {reason}" if ok else reason
    ok, reason = fits_month(runs, settings, runner, today, slot=SLOT2)
    return ok, f"second scan: {reason}" if ok else reason


def fits_month(
    runs: list[dict],
    settings: dict,
    runner: str,
    today: str,
    catchup: bool = False,
    slot: int = 1,
) -> tuple[bool, str]:
    """The monthly cap: this run's ceiling must fit in what the month has left."""
    cap = settings.get("monthly_cap_usd")
    if cap is None:
        return False, "no budget configured: set budget.monthly_cap_usd in config.yaml"
    month = today[:7]
    spent = month_spend(runs, month, settings)
    remaining = round(float(cap) - spent, 4)
    if remaining <= 0:
        return False, f"budget exhausted: ${spent:.2f} of ${cap:.2f} spent in {month}"
    ceiling, why = run_ceiling(runs, settings, runner)
    if ceiling is None:
        return False, why
    if catchup:
        ceiling = clip_to_catchup(ceiling, runs, settings, runner, today, slot)
    if ceiling > remaining:
        return False, f"run ceiling ${ceiling:.2f} exceeds the ${remaining:.2f} left in {month}"
    return True, f"${remaining:.2f} left in {month}; this run reserves ${ceiling:.2f} ({why})"


def parse_window(text: str) -> tuple[str, str]:
    """`FROM..TO` as two ISO days, or ValueError."""
    m = WINDOW_RE.fullmatch(text or "")
    if not m:
        raise ValueError(f"backfill window must be YYYY-MM-DD..YYYY-MM-DD, got {text!r}")
    return m.group(1), m.group(2)


def overlaps(a: tuple[str, str], b: tuple[str, str]) -> bool:
    return a[0] <= b[1] and b[0] <= a[1]


def campaign_rows(runs: list[dict], approved: tuple[str, str]) -> list[dict]:
    """The backfill rows whose window lies inside the approved campaign window."""
    out = []
    for r in runs:
        if is_backfill(r):
            frm, to = parse_window(r["backfill"])
            if approved[0] <= frm and to <= approved[1]:
                out.append(r)
    return out


def campaign(settings: dict) -> tuple[str, str] | None:
    """The approved campaign window (config.yaml backfill.from/to), else None."""
    cfg = settings.get("backfill") or {}
    if cfg.get("from") is None or cfg.get("to") is None:
        return None
    return str(cfg["from"]), str(cfg["to"])


BACKFILL_KEYS = ("from", "to", "max_runs", "max_usd", "max_chunk_days")


def backfill_window_problem(cfg: dict, window: str, today: str) -> str | None:
    """Why this chunk's window can't run under the approved campaign, else None."""
    try:
        frm, to = parse_window(window)
        c.parse_backfill_window(frm, to, date.fromisoformat(today))
    except ValueError as exc:
        return str(exc)
    if any(cfg.get(k) is None for k in BACKFILL_KEYS):
        return "no backfill approved: set backfill." + "/".join(BACKFILL_KEYS) + " in config.yaml"
    if not (str(cfg["from"]) <= frm and to <= str(cfg["to"])):
        return f"{window} is outside the approved {cfg['from']}..{cfg['to']}"
    span = (date.fromisoformat(to) - date.fromisoformat(frm)).days + 1
    if span > int(cfg["max_chunk_days"]):
        return f"{window} spans {span} days, over backfill.max_chunk_days {cfg['max_chunk_days']}"
    return None


def chunk_windows(frm: str, to: str, days: int) -> list[tuple[str, str]]:
    """[FROM, TO] split into consecutive windows of `days` days (the last one
    shorter), oldest first. ValueError on a bad window or chunk size."""
    if not 1 <= days <= c.BACKFILL_MAX_SPAN_DAYS:
        raise ValueError(f"chunk days must be 1..{c.BACKFILL_MAX_SPAN_DAYS}, got {days}")
    start, end = (date.fromisoformat(d) for d in parse_window(f"{frm}..{to}"))
    if start > end:
        raise ValueError(f"{frm}..{to} ends before it starts")
    out = []
    while start <= end:
        stop = min(end, start + timedelta(days=days - 1))
        out.append((start.isoformat(), stop.isoformat()))
        start = stop + timedelta(days=1)
    return out


def check_backfill(
    runs: list[dict], settings: dict, runner: str, window: str, today: str
) -> tuple[bool, str]:
    """Decide whether one backfill chunk may start LLM work. Returns (ok, reason).

    A backfill is approved on main as config.yaml `backfill:`: a campaign
    window, a chunk size, and caps for the whole campaign. A chunk must lie
    inside the campaign, must not overlap a chunk that already finished, and
    must fit the campaign's caps (runs started; dollars charged plus this run's
    ceiling) and the month's. `check`'s day rules don't apply: a backfill is
    never the day's scan, so it neither blocks nor is blocked by one."""
    cfg = settings.get("backfill") or {}
    if runner != "local":
        return False, "backfill runs only on the local runner (its cost is measured)"
    problem = backfill_window_problem(cfg, window, today)
    if problem:
        return False, f"backfill: {problem}"
    chunk = parse_window(window)
    for r in runs:
        if is_backfill(r) and r["kind"] == "done" and overlaps(parse_window(r["backfill"]), chunk):
            return False, f"backfill {window} overlaps {r['backfill']}, which already finished"
    rows = campaign_rows(runs, (str(cfg["from"]), str(cfg["to"])))
    started = {r["run_id"] for r in rows if r["kind"] == "reserve"}
    if len(started) >= int(cfg["max_runs"]):
        return False, f"backfill cap reached: {len(started)} of {cfg['max_runs']} runs started"
    spent = round(sum(float(r["cost_usd"]) for r in effective_runs(rows)), 4)
    ceiling, why = run_ceiling(runs, settings, runner)
    if ceiling is None:
        return False, why
    if spent + ceiling > float(cfg["max_usd"]):
        return False, (
            f"backfill cap: ${spent:.2f} charged + this run's ${ceiling:.2f} ceiling "
            f"exceeds backfill.max_usd ${float(cfg['max_usd']):.2f}"
        )
    ok, reason = fits_month(runs, settings, runner, today)
    if not ok:
        return False, reason
    run_n = f"run {len(started) + 1} of {cfg['max_runs']}"
    return True, f"backfill {window}, {run_n}, ${spent:.2f} charged so far; {reason}"


def spend_report(runs: list[dict], settings: dict, month: str) -> str:
    """This month's spend as markdown: the total against the cap, then one row per run."""
    cap = settings.get("monthly_cap_usd")
    cap_txt = f"${float(cap):.2f}" if cap is not None else "no cap set (runs skip)"
    finished = {r["run_id"]: r["stories"] for r in runs if r["kind"] == "done"}
    rows = [r for r in charged_runs(runs, settings) if r["date"].startswith(month)]
    lines = [
        f"# Scan spend, {month}",
        "",
        f"**${month_spend(runs, month, settings):.2f} charged of {cap_txt}.** Local runs are "
        "charged their measured `total_cost_usd`; a local run that died with no result is "
        "charged a typical run's cost when `dead_run_charge` is `typical` (else its ceiling); "
        "cloud runs can't read their cost, so they are charged their reserved ceiling.",
        "",
        "| Date | Runner | Run | Stories | Charged | Basis | Finished |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in sorted(rows, key=lambda r: (r["date"], r["run_id"])):
        basis = "measured" if r["kind"] == "actual" else "reserved ceiling"
        if r.get("dead"):
            basis = "dead run, typical cost (not measured)"
        stories = finished.get(r["run_id"], r["stories"])
        if r.get("news"):
            stories = f"{stories} + {r['news']} news"
        done = "yes" if r["run_id"] in finished else "no"
        runner = f"{r['runner']} backfill {r['backfill']}" if is_backfill(r) else r["runner"]
        if row_slot(r) == SLOT2:
            runner = f"{runner} (second scan)"
        lines.append(
            f"| {r['date']} | {runner} | `{r['run_id']}` | {stories} "
            f"| ${float(r['cost_usd']):.2f} | {basis} | {done} |"
        )
    if not rows:
        lines.append("| | | no runs yet | | | | |")
    return "\n".join(lines + backfill_lines(runs, settings)) + "\n"


def backfill_lines(runs: list[dict], settings: dict) -> list[str]:
    """The approved backfill campaign against its caps (nothing when none is set)."""
    approved, cfg = campaign(settings), settings.get("backfill") or {}
    if approved is None:
        return []
    rows = campaign_rows(runs, approved)
    started = {r["run_id"] for r in rows if r["kind"] == "reserve"}
    done = sorted({r["backfill"] for r in rows if r["kind"] == "done"})
    spent = sum(float(r["cost_usd"]) for r in effective_runs(rows))
    return [
        "",
        f"**Backfill {approved[0]}..{approved[1]}:** ${spent:.2f} charged of "
        f"${float(cfg.get('max_usd') or 0):.2f}, {len(started)} of {cfg.get('max_runs')} "
        f"runs started. Finished windows: {', '.join(done) or 'none'}.",
    ]


def append_row(path: Path, runs: list[dict], row: dict) -> None:
    runs.append(validate_row(row))
    c.save_json(path, {"runs": runs})
    print(f"budget: recorded {row}")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--config", type=Path, default=c.CONFIG_FILE)
    sub = ap.add_subparsers(dest="cmd", required=True)
    chk = sub.add_parser("check")
    chk.add_argument("--runner", choices=RUNNERS, required=True)
    chk.add_argument("--allow-repeat", action="store_true")
    chk.add_argument("--backfill", metavar="FROM..TO", help="check one backfill chunk")
    chk.add_argument("--slot", type=int, choices=(1, SLOT2), default=1, help="2: second scan")
    chk.add_argument("--local-day", metavar="YYYY-MM-DD", help="slot 2: the local date")
    chk.add_argument("--slot1-merged", choices=("yes", "no"), default="no", help="slot 2")
    res = sub.add_parser("reserve")
    res.add_argument("--runner", choices=RUNNERS, required=True)
    res.add_argument("--run-id", required=True)
    res.add_argument("--backfill", metavar="FROM..TO", help="label the run a backfill")
    res.add_argument("--slot", type=int, choices=(1, SLOT2), default=1, help="2: second scan")
    act = sub.add_parser("actual")
    act.add_argument("--run-id", required=True)
    act.add_argument("--stories", type=int, required=True)
    act.add_argument("--cost-usd", type=float, required=True)
    act.add_argument("--news", type=int, default=0, help="news briefs the run wrote")
    act.add_argument("--outcome", choices=OUTCOMES)
    sub.add_parser("status")
    lim = sub.add_parser("session-limits")
    lim.add_argument("--runner", choices=RUNNERS, required=True)
    lim.add_argument("--backfill", metavar="FROM..TO", help="a backfill chunk: no catch-up cap")
    lim.add_argument("--slot", type=int, choices=(1, SLOT2), default=1, help="2: second scan")
    info = sub.add_parser("run-info", help="print '<date> <slot>' of a run's reservation")
    info.add_argument("--run-id", required=True)
    chunks = sub.add_parser("chunks", help="split FROM..TO into backfill chunks")
    chunks.add_argument("start", metavar="FROM")
    chunks.add_argument("end", metavar="TO")
    chunks.add_argument("days", type=int)
    done = sub.add_parser("done")
    done.add_argument("--run-id", required=True)
    done.add_argument("--stories", type=int, required=True)
    return ap.parse_args(argv)


def reserve(path: Path, runs: list[dict], settings: dict, args, today: str) -> int:
    ceiling, why = run_ceiling(runs, settings, args.runner)
    if ceiling is None:
        raise SystemExit(f"reserve: {why}")
    if args.slot == SLOT2 and (args.backfill or args.runner != "local"):
        raise SystemExit("reserve: the second daily scan is a local daily run, never a backfill")
    if not args.backfill:
        ceiling = clip_to_catchup(ceiling, runs, settings, args.runner, today, args.slot)
    row = {"run_id": args.run_id, "date": today, "runner": args.runner, "kind": "reserve"}
    if args.slot == SLOT2:
        row["slot"] = SLOT2
    if args.backfill:
        # Re-checked against the very ledger the row is appended to.
        ok, why = check_backfill(runs, settings, args.runner, args.backfill, today)
        if not ok:
            raise SystemExit(f"reserve: {why}")
        row["backfill"] = args.backfill
    append_row(path, runs, {**row, "stories": 0, "cost_usd": ceiling})
    return 0


def actual(path: Path, runs: list[dict], args) -> int:
    held = [r for r in runs if r["run_id"] == args.run_id and r["kind"] == "reserve"]
    if not held:
        raise SystemExit(f"actual: no reservation for run {args.run_id}")
    if held[0]["runner"] != "local":
        # A cloud run can't read its own cost: it stays charged its reservation.
        # An actual row would replace that charge and feed the calibration.
        raise SystemExit(f"actual: run {args.run_id} is a {held[0]['runner']} run")
    row = {**held[0], "kind": "actual", "stories": args.stories, "cost_usd": args.cost_usd}
    if args.news:
        row["news"] = args.news
    if args.outcome:
        row["outcome"] = args.outcome
    append_row(path, runs, row)
    return 0


def mark_done(path: Path, runs: list[dict], args) -> int:
    held = [r for r in runs if r["run_id"] == args.run_id and r["kind"] == "reserve"]
    if not held:
        raise SystemExit(f"done: no reservation for run {args.run_id}")
    row = {**held[0], "kind": "done", "stories": args.stories, "cost_usd": 0}
    append_row(path, runs, row)
    return 0


def session_ratio(settings: dict) -> float:
    """The brief cost ratio the session cap is sized with: the pessimistic
    `budget.session_news_ratio` (0.5), never below the calibration ratio. A
    session stopped by its cap loses work, so the cap assumes briefs cost more
    than the estimate the reservation uses."""
    raw = settings.get("session_news_ratio")
    return news_ratio(settings) if raw is None else max(news_ratio(settings), float(raw))


def session_budget(
    runs: list[dict],
    settings: dict,
    runner: str,
    today: str | None = None,
    backfill: bool = False,
    slot: int = 1,
) -> tuple[float | None, str]:
    """--max-budget-usd: the ceiling at the pessimistic brief ratio x the fraction.
    A catch-up session is held to the pool left x the same fraction: spend can
    overshoot the cap, so the margin keeps the pool whole. Never a backfill."""
    ceiling, why = run_ceiling(runs, settings, runner, units_ratio=session_ratio(settings))
    if ceiling is None:
        return None, why
    fraction = float(settings.get("session_cap_fraction", 0.8))
    cap = round(ceiling * fraction, 2)
    if today is not None and not backfill and is_catchup(runs, settings, runner, today, slot):
        # The wrapper asks before pre reserves, so the pool left is before this run.
        left = catchup_left(runs, settings, today)
        if left is not None:
            cap = round(min(cap, max(left, 0.0) * fraction), 2)
    return cap, why


def session_limits(
    runs: list[dict],
    settings: dict,
    runner: str,
    today: str | None = None,
    backfill: bool = False,
    slot: int = 1,
) -> int:
    """Print `<max_budget_usd> <max_turns>` for the model session."""
    cap, why = session_budget(runs, settings, runner, today, backfill, slot)
    if cap is None:
        raise SystemExit(f"session-limits: {why}")
    print(f"{cap:.2f} {settings['max_turns']}")
    return 0


def run_info(runs: list[dict], run_id: str) -> int:
    """Print `<date> <slot>` of a run's reservation. post names a second scan's branch
    by the day it reserved, so a run that crosses UTC midnight keeps its day."""
    held = [r for r in runs if r["run_id"] == run_id and r["kind"] == "reserve"]
    if not held:
        raise SystemExit(f"run-info: no reservation for run {run_id}")
    print(f"{held[0]['date']} {row_slot(held[0])}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.cmd == "chunks":  # pure: no ledger, no config
        for frm, to in chunk_windows(args.start, args.end, args.days):
            print(frm, to)
        return 0
    path, settings = ledger_path(), budget_settings(args.config)
    if args.cmd != "status" and not path.exists():
        # run_scan.sh always writes the fetched ledger first; a missing file
        # means the fetch failed, and an empty ledger would read as "GO".
        raise LedgerError(f"ledger file missing: {path}")
    runs = load_ledger(path)
    today = c.utcnow().strftime("%Y-%m-%d")
    if args.cmd == "check":
        if args.slot == SLOT2 and (args.backfill or args.allow_repeat):
            raise SystemExit("check: --slot 2 takes neither --backfill nor --allow-repeat")
        if args.backfill:
            ok, reason = check_backfill(runs, settings, args.runner, args.backfill, today)
        elif args.slot == SLOT2:
            merged = args.slot1_merged == "yes"
            ok, reason = check(
                runs, settings, args.runner, today, False, SLOT2, args.local_day, merged
            )
        else:
            ok, reason = check(runs, settings, args.runner, today, args.allow_repeat)
        print(f"budget: {'GO' if ok else 'SKIP'}: {reason}")
        return 0 if ok else SKIP_EXIT
    if args.cmd == "reserve":
        return reserve(path, runs, settings, args, today)
    if args.cmd == "actual":
        return actual(path, runs, args)
    if args.cmd == "done":
        return mark_done(path, runs, args)
    if args.cmd == "session-limits":
        return session_limits(runs, settings, args.runner, today, bool(args.backfill), args.slot)
    if args.cmd == "run-info":
        return run_info(runs, args.run_id)
    print(spend_report(runs, settings, today[:7]), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())

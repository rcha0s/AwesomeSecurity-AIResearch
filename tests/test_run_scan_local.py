"""End-to-end test of scripts/run_scan_local.sh with a fake `claude` (ISC-7/8).

The wrapper, not the model, must run check -> pre -> analysis -> post ->
actual, launch the session locked down, and record the measured cost even
when the session fails.
"""

from __future__ import annotations

import json
import os
import signal
import subprocess
import time
from datetime import datetime
from pathlib import Path

import content_checks
import pytest
from test_run_scan import (
    SECRET,
    commit_main,
    finished_first_scan,
    gh_calls,
    git,
    ledger_rows,
    open_budget,
    seed_ledger,
    utc_today,
)

FAKE_CLAUDE = """#!/bin/sh
printf '%s\\n' "$@" > "$CLAUDE_ARGS"
while [ $# -gt 0 ]; do [ "$1" = "--model" ] && echo "$2" >> "$CLAUDE_ARGS.models"; shift; done
# FAKE_CLAUDE_SLEEP: stay busy, so a test can kill the run mid-session.
if [ -n "$FAKE_CLAUDE_SLEEP" ]; then touch "$CLAUDE_ARGS.started"; sleep "$FAKE_CLAUDE_SLEEP"; fi
echo "SCAN_LOCKED=$SCAN_LOCKED" >> "$CLAUDE_ARGS.env"
echo "$CLAUDE_CODE_DISABLE_BACKGROUND_TASKS" >> "$CLAUDE_ARGS.bgtasks"
echo call >> "$CLAUDE_ARGS.calls"
# FAKE_ANALYSIS_ON_RETRY: analyze only on the second session of the day.
if [ -n "$FAKE_ANALYSIS_ON_RETRY" ] && [ "$(wc -l < "$CLAUDE_ARGS.calls")" -ge 2 ]; then
  FAKE_ANALYSIS=1
fi
if [ -n "$FAKE_ANALYSIS" ]; then
  echo '[{"id": "a"}, {"id": "b"}]' > data/analysis_out.json
  echo '{"merged": 2, "new": 2}' > data/_merge_outcomes.json  # as merge_analysis.py writes
fi
# FAKE_TOUCH: change a published file, so post has something to open a PR for.
if [ -n "$FAKE_TOUCH" ]; then echo changed >> README.md; fi
printf '{"total_cost_usd": 0.42, "subtype": "%s", "num_turns": 7, "result": "%s"}' \\
  "${FAKE_SUBTYPE:-success}" "${FAKE_RESULT:-Analyzed the batch.}"
exit "${FAKE_CLAUDE_RC:-0}"
"""


def run_local(work: Path, env: dict, tmp: Path, rc: int = 0, **more: str):
    fake = tmp / "fake-claude"
    fake.write_text(FAKE_CLAUDE)
    fake.chmod(0o755)
    extra = {
        "CLAUDE_BIN": str(fake),
        "CLAUDE_ARGS": str(tmp / "claude-args"),
        "FAKE_CLAUDE_RC": str(rc),
        "SCAN_WORKTREE": str(tmp / "scan-worktree"),
        "HOME": str(tmp / "home"),  # nothing a test runs may touch the real home
        **more,
    }
    res = subprocess.run(
        ["/bin/bash", "scripts/run_scan_local.sh"],
        cwd=work,
        env={**env, **extra},
        capture_output=True,
        text=True,
    )
    args_file = tmp / "claude-args"
    return res, (args_file.read_text().splitlines() if args_file.exists() else [])


@pytest.mark.parametrize("claude_rc", [0, 1])
def test_wrapper_owns_the_phases_and_records_cost_on_every_outcome(scan_repo, tmp_path, claude_rc):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    res, args = run_local(work, env, tmp_path, rc=claude_rc, FAKE_ANALYSIS="1")
    assert (res.returncode == 0) == (claude_rc == 0), res.stdout + res.stderr
    assert args[0] == "-p" and "wrapped mode" in args[1]
    assert (tmp_path / "claude-args.env").read_text().strip() == "SCAN_LOCKED=1"
    # the session can't background its agents: a headless run abandons them when its turn ends
    assert (tmp_path / "claude-args.bgtasks").read_text().strip() == "1"
    flag = dict(zip(args, args[1:], strict=False))
    assert flag["--permission-mode"] == "dontAsk"
    assert flag["--model"] == "claude-sonnet-5-5"  # Rohan's pick; never the account default
    assert flag["--effort"] == "high"
    assert '"Edit(data/_raw/**)"' in "\n".join(args)  # model can't forge source text
    assert '"Edit(data/evals/**)"' in "\n".join(args)  # nor its own eval results
    assert "Read(data/evals/**)" not in "\n".join(args)  # golden-only tightening
    assert '"Edit(data/_scan*)"' in "\n".join(args)  # the batch cut + backlog
    assert '"Read(data/_scan_backlog.json)"' in "\n".join(args)  # the batch is the job
    assert '"Edit(data/_curator_arxiv.json)"' in "\n".join(args)  # the paper gate's input
    # what post's --work reads, and the editorial record post puts in the PR body
    code_owned = ("_story_outcomes.md", "_merge_outcomes.json", "_editorial_outcomes.md")
    for denied in ("news_stories.json", "story_shortlist.json", *code_owned):
        assert f'"Edit(data/{denied})"' in "\n".join(args)  # the story guard's inputs
    assert flag["--append-system-prompt-file"] == ".claude/skills/daily-scan/SKILL.md"
    assert flag["--setting-sources"] == "local"
    assert "--strict-mcp-config" in args and flag["--disallowedTools"] == "mcp__*"
    assert flag["--max-budget-usd"] == "1.60"  # 80% of the $2.00 reservation
    assert not any("run_scan.sh" in a for a in args)  # phases stay out of the model's reach
    assert "acceptEdits" not in args and "--dangerously-skip-permissions" not in args
    rows = [(r["kind"], r["cost_usd"]) for r in ledger_rows(origin)]
    finished = [("done", 0)] if claude_rc == 0 else []  # post ran only on success
    assert rows == [("reserve", 2.0), ("actual", 0.42), *finished]  # measured before post
    # the scan ran in its own worktree; Rohan's checkout is untouched
    assert git(work, "status", "--porcelain", "--untracked-files=no") == ""
    assert git(work, "branch", "--show-current") == "main"


def test_the_local_pr_body_and_history_row_show_the_measured_charge(scan_repo, tmp_path):
    """The session cost $0.42 against a $2.00 reservation: the PR says $0.42."""
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    res, _ = run_local(work, env, tmp_path, FAKE_ANALYSIS="1", FAKE_TOUCH="1")
    assert res.returncode == 0, res.stdout + res.stderr
    calls = gh_calls(env)
    assert "charged $0.42 (measured; reserved ceiling $2.00" in calls
    assert "(reserved;" not in calls
    branch = next(b for b in git(origin, "branch", "--list", "claude/scan-*").split() if b != "*")
    row = json.loads(git(origin, "show", f"{branch}:data/evals/history.json"))["runs"][-1]
    assert (row["cost_usd"], row["cost_basis"], row["ceiling_usd"]) == (0.42, "measured", 2.0)
    # ...and the merge gate's anti-forgery check accepts it against the real ledger.
    ledger = ledger_rows(origin)
    assert content_checks.history_problems({}, {"runs": [row]}, ledger, {
        "integrity": row["integrity"]["passed"], "golden": row["golden"],
        "cap_usd": row["cap_usd"]}) == []  # fmt: skip


def test_a_run_that_fails_in_post_still_records_its_story_count(scan_repo, tmp_path):
    work, origin, env = scan_repo
    (work / "scripts/generate_review.py").write_text("raise SystemExit(1)\n")
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    res, _ = run_local(work, env, tmp_path, FAKE_ANALYSIS="1")
    assert res.returncode != 0
    actual = [r for r in ledger_rows(origin) if r["kind"] == "actual"]
    assert [(r["stories"], r["cost_usd"]) for r in actual] == [(2, 0.42)]  # calibrates


def test_wrapper_skips_without_launching_claude_when_budget_closed(scan_repo, tmp_path):
    work, _, env = scan_repo  # main ships monthly_cap_usd: null
    res, args = run_local(work, env, tmp_path)
    assert res.returncode == 0 and "skip" in res.stdout
    assert args == []


def sessions(tmp: Path) -> int:
    calls = tmp / "claude-args.calls"
    return len(calls.read_text().splitlines()) if calls.exists() else 0


def attempts(origin: Path) -> list[tuple]:
    return [(r["kind"], r["stories"], r.get("outcome")) for r in ledger_rows(origin)]


EMPTY = [("reserve", 0, None), ("actual", 0, "analysis-empty")]


def test_a_session_with_no_analysis_fails_without_a_pr_and_logs_why(scan_repo, tmp_path):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", retry_max_usd="0.1")
    res, _ = run_local(work, env, tmp_path, FAKE_RESULT="I stopped before analyzing anything")
    assert res.returncode != 0
    rows = [(r["kind"], r["stories"], r["cost_usd"]) for r in ledger_rows(origin)]
    assert rows == [("reserve", 0, 2.0), ("actual", 0, 0.42)]  # no done row, no fake count
    assert sessions(tmp_path) == 1  # $0.42 is not below retry_max_usd: no retry
    calls = gh_calls(env)
    assert "Daily scan failing (local, analysis-empty)" in calls and "pulls -f title=" not in calls
    assert "I stopped" not in calls  # the session's words stay out of public issues
    log = (work / "data/_scan.log").read_text()
    assert "session result (subtype=success, turns=7):" in log
    assert "I stopped before analyzing anything" in log


def test_the_logged_session_result_is_scrubbed(scan_repo, tmp_path):
    work, _, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    res, _ = run_local(work, env, tmp_path, FAKE_ANALYSIS="1", FAKE_RESULT=f"leak {SECRET}")
    assert res.returncode == 0, res.stdout + res.stderr
    log = (work / "data/_scan.log").read_text()
    assert "session result withheld" in log and SECRET not in log
    assert SECRET not in gh_calls(env)


def test_a_cheap_analysis_empty_day_gets_exactly_one_retry(scan_repo, tmp_path):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", retry_max_usd="1.0")
    res, _ = run_local(work, env, tmp_path)  # every session comes back empty
    assert res.returncode != 0
    assert sessions(tmp_path) == 2
    assert attempts(origin) == EMPTY + EMPTY
    run_ids = [r["run_id"] for r in ledger_rows(origin) if r["kind"] == "reserve"]
    assert run_ids[1] == run_ids[0] + "-retry"
    assert "pulls -f title=" not in gh_calls(env)
    # The same day again (launchd, or by hand): the ledger blocks a third session.
    res, _ = run_local(work, env, tmp_path)
    assert res.returncode == 0 and "skip" in res.stdout
    assert sessions(tmp_path) == 2 and attempts(origin) == EMPTY + EMPTY


def test_the_retry_runs_on_opus_after_a_sonnet_session_analyzed_nothing(scan_repo, tmp_path):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", retry_max_usd="1.0")
    run_local(work, env, tmp_path)  # both sessions come back empty; the models are what matters
    assert (tmp_path / "claude-args.models").read_text().split() == [
        "claude-sonnet-5-5",
        "claude-opus-5-5",
    ]


def test_the_retry_ships_when_its_session_analyzes(scan_repo, tmp_path):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", retry_max_usd="1.0")
    res, _ = run_local(work, env, tmp_path, FAKE_ANALYSIS_ON_RETRY="1")
    assert res.returncode == 0, res.stdout + res.stderr
    assert sessions(tmp_path) == 2
    assert attempts(origin) == [
        *EMPTY,
        ("reserve", 0, None),
        ("actual", 2, None),
        ("done", 2, None),
    ]
    log = (work / "data/_scan.log").read_text()
    assert log.count("FAILED in phase 'analysis-empty'") == 1  # only the first attempt
    assert "SCAN_RESULT" in log  # the retry's post ran to the end


# --- weekly focus digest (ISC-56): written before post, notified after -------

STUB_DIGEST = """import sys
if "--due" in sys.argv:
    raise SystemExit(0)
open("digest_ran", "w").write("x")
print("Weekly focus digest: 2 stories, 1 claim change. https://example.invalid/digest.md")
"""
FAKE_CURL = """#!/bin/sh
printf '%s\\n' "$@" > "$CURL_ARGS"
"""


def digest_repo(scan_repo, tmp_path):
    """The scan repo with a stub digest script and a fake curl that records its argv."""
    work, origin, env = scan_repo
    (work / "scripts" / "weekly_digest.py").write_text(STUB_DIGEST)
    commit_main(work, "stub the digest")
    bin_dir = Path(env["PATH"].split(":")[0])
    (bin_dir / "curl").write_text(FAKE_CURL)
    (bin_dir / "curl").chmod(0o755)
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    return work, origin, {**env, "CURL_ARGS": str(tmp_path / "curl-args")}


def test_digest_notify_is_skipped_when_the_url_env_is_unset(scan_repo, tmp_path):
    work, origin, env = digest_repo(scan_repo, tmp_path)
    env.pop("DIGEST_NOTIFY_URL", None)
    res, _ = run_local(work, env, tmp_path, FAKE_ANALYSIS="1", FAKE_TOUCH="1")
    assert res.returncode == 0, res.stdout + res.stderr
    assert (tmp_path / "scan-worktree" / "digest_ran").exists()  # the digest was built
    assert not (tmp_path / "curl-args").exists()  # and nothing was posted


def test_digest_notify_posts_a_json_message_with_a_short_timeout_when_set(scan_repo, tmp_path):
    work, origin, env = digest_repo(scan_repo, tmp_path)
    url = "https://hooks.invalid/notify?token=s3cret"
    res, _ = run_local(
        work, env, tmp_path, DIGEST_NOTIFY_URL=url, FAKE_ANALYSIS="1", FAKE_TOUCH="1"
    )
    assert res.returncode == 0, res.stdout + res.stderr
    args = (tmp_path / "curl-args").read_text().splitlines()
    assert args[args.index("--max-time") + 1] == "10"
    body = json.loads(args[args.index("--data") + 1])
    assert body == {
        "message": "Weekly focus digest: 2 stories, 1 claim change. https://example.invalid/digest.md"
    }
    assert args[args.index("--url") + 1] == url
    assert "s3cret" not in res.stdout + res.stderr  # the URL may carry a token: never logged


def test_a_failing_digest_notify_never_fails_the_scan(scan_repo, tmp_path):
    work, origin, env = digest_repo(scan_repo, tmp_path)
    (Path(env["PATH"].split(":")[0]) / "curl").write_text("#!/bin/sh\nexit 7\n")
    res, _ = run_local(
        work,
        env,
        tmp_path,
        DIGEST_NOTIFY_URL="https://hooks.invalid/x",
        FAKE_ANALYSIS="1",
        FAKE_TOUCH="1",
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert "digest notify failed" in res.stdout


def write_env_file(tmp_path, text):
    path = tmp_path / "home" / ".config" / "awesomesec" / "env"
    path.parent.mkdir(parents=True)
    path.write_text(text)


def curl_url(tmp_path):
    args = (tmp_path / "curl-args").read_text().splitlines()
    return args[args.index("--url") + 1]


def test_digest_url_comes_from_the_env_file_when_the_env_var_is_unset(scan_repo, tmp_path):
    """launchd passes no environment: only DIGEST_NOTIFY_URL is read, as text, never sourced."""
    work, origin, env = digest_repo(scan_repo, tmp_path)
    env.pop("DIGEST_NOTIFY_URL", None)
    write_env_file(
        tmp_path,
        "OTHER_KEY=https://not.invalid/used\n"
        "touch=$(touch pwned)\n"
        'DIGEST_NOTIFY_URL="https://hooks.invalid/n?t=$(touch${IFS}pwned)&u=`id`"\n'
        "DIGEST_NOTIFY_URL=https://second.invalid/ignored\n",
    )
    res, _ = run_local(work, env, tmp_path, FAKE_ANALYSIS="1", FAKE_TOUCH="1")
    assert res.returncode == 0, res.stdout + res.stderr
    assert curl_url(tmp_path) == "https://hooks.invalid/n?t=$(touch${IFS}pwned)&u=`id`"  # literal
    assert not list(tmp_path.rglob("pwned"))  # nothing in the file was executed
    assert "hooks.invalid" not in res.stdout + res.stderr  # never logged


def test_the_env_var_beats_the_env_file(scan_repo, tmp_path):
    work, origin, env = digest_repo(scan_repo, tmp_path)
    write_env_file(tmp_path, "DIGEST_NOTIFY_URL=https://file.invalid/x\n")
    res, _ = run_local(
        work,
        env,
        tmp_path,
        DIGEST_NOTIFY_URL="https://env.invalid/x",
        FAKE_ANALYSIS="1",
        FAKE_TOUCH="1",
    )
    assert res.returncode == 0, res.stdout + res.stderr
    assert curl_url(tmp_path) == "https://env.invalid/x"


def test_a_non_http_url_in_the_env_file_is_ignored(scan_repo, tmp_path):
    work, origin, env = digest_repo(scan_repo, tmp_path)
    env.pop("DIGEST_NOTIFY_URL", None)
    write_env_file(tmp_path, "DIGEST_NOTIFY_URL=file:///etc/passwd\n")
    res, _ = run_local(work, env, tmp_path, FAKE_ANALYSIS="1", FAKE_TOUCH="1")
    assert res.returncode == 0, res.stdout + res.stderr
    assert (tmp_path / "scan-worktree" / "digest_ran").exists()  # the scan ran and built a digest
    assert not (tmp_path / "curl-args").exists()


# ---------------------------------------------------------------- self-healing (2026-11-07)


def test_an_hourly_tick_before_the_scheduled_time_does_nothing(scan_repo, tmp_path):
    work, _, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    if datetime.now().hour == 23:
        pytest.skip("no later minute today to schedule after")
    res, args = run_local(work, env, tmp_path, SCAN_NOT_BEFORE="23:59")
    assert res.returncode == 0 and args == []
    log = work / "data/_scan.log"
    assert not log.exists() or "ledger:" not in log.read_text()  # nothing reserved


def test_a_scan_killed_mid_run_raises_the_alert(scan_repo, tmp_path):
    """11-06: launchd reloaded the job, the scan died in aggregate, and no alert went out."""
    work, _, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    fake = tmp_path / "fake-claude"
    fake.write_text(FAKE_CLAUDE)
    fake.chmod(0o755)
    extra = {
        "CLAUDE_BIN": str(fake),
        "CLAUDE_ARGS": str(tmp_path / "claude-args"),
        "FAKE_CLAUDE_SLEEP": "60",
        "SCAN_WORKTREE": str(tmp_path / "scan-worktree"),
        "HOME": str(tmp_path / "home"),
    }
    proc = subprocess.Popen(
        ["/bin/bash", "scripts/run_scan_local.sh"],
        cwd=work,
        env={**env, **extra},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        start_new_session=True,  # launchd signals the job's whole process group
    )
    started = tmp_path / "claude-args.started"
    for _ in range(600):
        if started.exists() or proc.poll() is not None:
            break
        time.sleep(0.1)
    assert started.exists(), proc.communicate()[0]
    os.killpg(proc.pid, signal.SIGTERM)
    out = proc.communicate(timeout=60)[0].decode()
    assert proc.returncode != 0
    assert "killed by SIGTERM" in (work / "data/_scan.log").read_text(), out
    assert "Daily scan failing (local, local-killed)" in gh_calls(env)


def test_a_tick_waits_while_the_utc_day_is_already_tomorrow(scan_repo, tmp_path):
    """Opus on #168: after 16:00 Pacific the budget day is tomorrow; a tick there
    would start tomorrow's first run hours early."""
    work, _, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    bin_dir = tmp_path / "fake-date-bin"
    bin_dir.mkdir()
    fake_date = bin_dir / "date"
    fake_date.write_text(
        '#!/bin/sh\nif [ "$1" = "-u" ] && [ "$2" = "+%F" ]; then echo 2099-01-01; '
        'else exec /bin/date "$@"; fi\n'
    )
    fake_date.chmod(0o755)
    path = {"PATH": f"{bin_dir}:{env['PATH']}"}
    res, args = run_local(work, {**env, **path}, tmp_path, SCAN_NOT_BEFORE="00:00")
    assert res.returncode == 0 and args == []


def test_a_tick_whose_guard_check_errors_logs_why_without_an_alert(scan_repo, tmp_path):
    """Opus on #168: the silent pre-check left no trace when the guard itself broke."""
    work, _, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    git(work, "remote", "set-url", "origin", f"file://{tmp_path}/gone.git")
    # Pin `date -u +%F` to the local date, so the test passes after 16:00 Pacific too.
    bin_dir = tmp_path / "same-day-bin"
    bin_dir.mkdir()
    (bin_dir / "date").write_text(
        '#!/bin/sh\nif [ "$1" = "-u" ] && [ "$2" = "+%F" ]; then exec /bin/date +%F; fi\n'
        'exec /bin/date "$@"\n'
    )
    (bin_dir / "date").chmod(0o755)
    env = {**env, "PATH": f"{bin_dir}:{env['PATH']}"}
    res, args = run_local(work, env, tmp_path, SCAN_NOT_BEFORE="00:00")
    assert res.returncode == 0 and args == []
    assert "tick: guard check failed" in (work / "data/_scan.log").read_text()
    assert "scan-failure" not in gh_calls(env)


# ---------------------------------------------------------------- the day's second scan (2026-12-08)

STUB_LEARN = """import sys
if "--due" in sys.argv:
    raise SystemExit(0)
open("learn_ran", "w").write("x")
print("Weekly learn list: 3 items.")
"""
# TZ=UTC: the local date must be the UTC budget day, whatever the clock says here.
TICK = {"TZ": "UTC", "SCAN_NOT_BEFORE": "00:00"}


def slot2_repo(scan_repo, tmp_path):
    """Slot 1 finished today; the weekly jobs are stubbed to be due and leave a marker."""
    work, origin, env = scan_repo
    (work / "scripts" / "weekly_digest.py").write_text(STUB_DIGEST)
    (work / "scripts" / "weekly_learn.py").write_text(STUB_LEARN)
    (work / "scripts" / "run_weekly_research.sh").write_text("touch research_ran\n")
    commit_main(work, "stub the weekly jobs")
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", daily_runs="2")
    day = utc_today()
    seed_ledger(work, tmp_path, finished_first_scan(day))
    return work, origin, env, day


def test_a_tick_past_slot2_runs_the_second_scan_without_the_weekly_jobs(scan_repo, tmp_path):
    work, origin, env, day = slot2_repo(scan_repo, tmp_path)
    res, args = run_local(
        work, env, tmp_path, **TICK, SCAN_SLOT2_NOT_BEFORE="00:00", GH_SLOT1_MERGED="1",
        FAKE_ANALYSIS="1", FAKE_TOUCH="1",
    )  # fmt: skip
    assert res.returncode == 0, res.stdout + res.stderr + (work / "data/_scan.log").read_text()
    assert args, "the second scan's session never ran"
    slot2 = [(r["kind"], r["date"]) for r in ledger_rows(origin) if r.get("slot") == 2]
    assert slot2 == [("reserve", day), ("actual", day), ("done", day)]
    assert git(origin, "branch", "--list", "claude/*").split() == [f"claude/scan-{day}-local-2"]
    wt = tmp_path / "scan-worktree"
    for marker in ("digest_ran", "learn_ran", "research_ran"):
        assert not (wt / marker).exists(), f"{marker}: a weekly job ran in the second scan"


def test_no_tick_runs_the_second_scan_early_or_before_the_first_pr_merged(scan_repo, tmp_path):
    work, origin, env, day = slot2_repo(scan_repo, tmp_path)
    res, args = run_local(work, env, tmp_path, **TICK)  # no slot 2 time: never asked
    assert res.returncode == 0 and args == []
    assert "pulls?state=closed" not in gh_calls(env)
    res, args = run_local(work, env, tmp_path, **TICK, SCAN_SLOT2_NOT_BEFORE="00:00")
    assert res.returncode == 0 and args == []  # slot 1's PR is not merged
    assert "pulls?state=closed" in gh_calls(env)
    log = (work / "data/_scan.log").read_text()
    assert "tick: second scan not started: the day's first scan PR is not merged" in log
    assert "scan-failure" not in gh_calls(env)  # routine: no alert
    res, args = run_local(work, env, tmp_path, **TICK, SCAN_SLOT2_NOT_BEFORE="0930")
    assert res.returncode == 0 and args == []  # a malformed time never comes
    assert ledger_rows(origin) == finished_first_scan(day)  # nothing reserved

"""End-to-end tests for scripts/run_scan.sh in a throwaway repo (ISC-8, ISC-9).

Each test copies scripts/ + config.yaml + .gitignore into a temp git repo
whose origin is a local bare repo, stubs out the ingestors and renderers, and
puts a fake `gh` first on PATH that logs every call. Runs under /bin/bash,
which is bash 3.2 on macOS, the shell launchd uses. No network, no LLM.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
STUBBED = (
    "ingest_curator_links ingest_reddit aggregate ingest_sitemap ingest_github ingest_ghsa ingest_hn "
    "ingest_conferences ingest_json_feeds ingest_youtube "
    "rerank generate_site generate_claims generate_html generate_og trends "
    "generate_newsletter generate_review generate_stream add_claim eval_recall"
).split()
FAKE_GH = """#!/bin/sh
echo "$*" >> "$GH_LOG"
case "$*" in
  *"issues?state=open"*) echo "${GH_OPEN_ISSUE:-0}" ;;
  *"pulls?state=all"*) echo "${GH_SCAN_PRS:-0}" ;;
  *"pulls?state=closed"*) echo "${GH_SLOT1_MERGED:-0}" ;;
  *"pulls?state=open"*) echo 0 ;;
  *"/labels"*) echo '{"errors":[{"code":"already_exists"}]}'; exit 1 ;;
  *"-X POST"*) echo https://github.com/o/r/pull/1 ;;
esac
"""
SECRET = "ghp_" + "A" * 36


def git(cwd: Path, *args: str) -> str:
    out = subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)
    return out.stdout.strip()


def set_budget(cfg: Path, **values: str) -> None:
    text = cfg.read_text()
    for key, val in values.items():
        text = re.sub(rf"(?m)^  {key}: \S+", f"  {key}: {val}", text, count=1)
    cfg.write_text(text)


# Every test starts from a closed budget, whatever the real config ships.
CLOSED = {
    "monthly_cap_usd": "null",
    "usd_per_story": "null",
    "uncalibrated_run_usd": "null",
    "catchup_monthly_usd": "null",  # catch-up tests open it themselves
}
# ...and from the per-run caps these tests count against (10 stories, the news
# tier off), whatever the real config ships; news-tier tests open it themselves.
PINNED = {"max_stories_per_run": "10", "max_news_per_run": "0", "daily_runs": "1"}


def commit_main(work: Path, msg: str) -> None:
    git(work, "add", "-A")
    git(work, "commit", "-qm", msg)
    git(work, "push", "-q", "origin", "main")


@pytest.fixture
def scan_repo(tmp_path: Path):
    origin, work, bin_dir = tmp_path / "origin.git", tmp_path / "work", tmp_path / "bin"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    work.mkdir()
    shutil.copytree(
        REPO / "scripts", work / "scripts", ignore=shutil.ignore_patterns("__pycache__")
    )
    for name in STUBBED:
        (work / "scripts" / f"{name}.py").write_text("print('stub')\n")
    shutil.copy(REPO / "config.yaml", work / "config.yaml")
    set_budget(work / "config.yaml", **CLOSED, **PINNED)
    shutil.copy(REPO / ".gitignore", work / ".gitignore")
    (work / "data").mkdir()
    (work / "data" / "pool.json").write_text("[]")
    # The vocabulary is load-bearing config like config.yaml: common imports it.
    shutil.copy(REPO / "data" / "taxonomy.yaml", work / "data" / "taxonomy.yaml")
    (work / "README.md").write_text("v1\n")
    env = {
        **os.environ,
        "PATH": f"{bin_dir}:{os.environ['PATH']}",
        "GH_LOG": str(tmp_path / "gh.log"),
        "PYTHON": sys.executable,
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@t",
    }
    for var in ("GITHUB_REPOSITORY", "GITHUB_ACTIONS", "SCAN_ALLOW_REPEAT", "SCAN_RUN_ID"):
        env.pop(var, None)
    os.environ.update({k: env[k] for k in env if k.startswith("GIT_")})
    git(work, "init", "-q", "-b", "main")
    git(work, "remote", "add", "origin", f"file://{origin}")
    commit_main(work, "init")
    bin_dir.mkdir()
    (bin_dir / "gh").write_text(FAKE_GH)
    (bin_dir / "gh").chmod(0o755)
    return work, origin, env


def run_scan(work: Path, env: dict, *args: str, runner: str = "cloud", **extra: str):
    return subprocess.run(
        ["/bin/bash", "scripts/run_scan.sh", *args],
        cwd=work,
        env={**env, "SCAN_RUNNER": runner, **extra},
        capture_output=True,
        text=True,
    )


def ledger_rows(origin: Path) -> list[dict]:
    return json.loads(git(origin, "show", "budget-ledger:budget.json"))["runs"]


def gh_calls(env: dict) -> str:
    log = Path(env["GH_LOG"])
    return log.read_text() if log.exists() else ""


def open_budget(work: Path, **values: str) -> None:
    set_budget(work / "config.yaml", **values)
    commit_main(work, "open budget")


def reserved_run(work: Path, env: dict, run_id: str = "C1") -> None:
    """Open the budget on main and run `pre`, so a reservation exists."""
    open_budget(work, monthly_cap_usd="10.0", usd_per_story="0.25")
    res = run_scan(work, env, "pre", SCAN_RUN_ID=run_id)
    assert res.returncode == 0, res.stdout + res.stderr


def merged(work: Path, n: int) -> None:
    """merge_analysis.py's code-owned record: it merged `n` entries."""
    rec = {"merged": n, "new": n, "updated": 0, "skipped_invalid": 0}
    (work / "data/_merge_outcomes.json").write_text(json.dumps(rec))


def analyzed(work: Path, n: int = 1) -> None:
    """The session analyzed and merged `n` stories (what post requires to ship a PR)."""
    (work / "data/analysis_out.json").write_text(json.dumps([{"id": f"a{i}"} for i in range(n)]))
    merged(work, n)


def test_pre_skips_before_any_ingest_when_no_cap(scan_repo):
    work, origin, env = scan_repo
    res = run_scan(work, env, "pre")
    assert res.returncode == 0, res.stderr
    assert "SCAN_SKIP" in res.stdout and "monthly_cap_usd" in res.stdout
    assert (work / "data/_scan_skip").exists()
    assert "ingest" not in (work / "data/_scan.log").read_text()
    assert "budget-ledger" not in git(origin, "branch")


def test_working_tree_config_cannot_open_the_budget(scan_repo):
    work, _, env = scan_repo
    set_budget(work / "config.yaml", monthly_cap_usd="100.0", uncalibrated_run_usd="1.0")
    res = run_scan(work, env, "pre", runner="local")  # main still has cap: null
    assert "SCAN_SKIP" in res.stdout and "monthly_cap_usd" in res.stdout


def test_pre_reserves_before_ingest_and_ignores_a_tampered_local_ledger(scan_repo):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    fake = {
        "runs": [
            {
                "run_id": "x",
                "date": "2026-01-01",
                "runner": "local",
                "kind": "actual",
                "stories": 0,
                "cost_usd": -1000,
            }
        ]
    }
    (work / "data/_budget_ledger.json").write_text(json.dumps(fake))
    res = run_scan(work, env, "pre", runner="local", SCAN_RUN_ID="L1")
    assert res.returncode == 0, res.stderr + res.stdout
    rows = ledger_rows(origin)
    assert rows == [{**rows[0], "run_id": "L1", "kind": "reserve", "cost_usd": 2.0}]
    log = (work / "data/_scan.log").read_text()
    assert log.index("ledger: reserve recorded") < log.index("ingest ok")


def test_a_runner_does_not_retry_its_own_day(scan_repo):
    work, _, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    assert run_scan(work, env, "pre", runner="local", SCAN_RUN_ID="L1").returncode == 0
    res = run_scan(work, env, "check", runner="local")
    assert res.returncode == 3 and "already tried" in res.stdout


def test_a_day_that_never_finished_gets_one_catch_up_inside_its_pool(scan_repo):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", catchup_monthly_usd="1.5")
    assert run_scan(work, env, "pre", runner="local", SCAN_RUN_ID="L1").returncode == 0
    res = run_scan(work, env, "check", runner="local")
    assert res.returncode == 0 and "catch-up" in res.stdout, res.stdout
    assert run_scan(work, env, "pre", runner="local", SCAN_RUN_ID="L2").returncode == 0
    assert [r["cost_usd"] for r in ledger_rows(origin)] == [2.0, 1.5]  # clipped to the pool
    res = run_scan(work, env, "check", runner="local")
    assert res.returncode == 3 and "already caught up" in res.stdout


def test_a_scan_pr_already_open_for_today_blocks_the_catch_up(scan_repo):
    """The `done` row is appended after the PR opens. When that append fails, the
    next tick used to run a paid catch-up that force-pushed over the open PR."""
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", catchup_monthly_usd="5.0")
    assert run_scan(work, env, "pre", runner="local", SCAN_RUN_ID="L1").returncode == 0
    res = run_scan(work, env, "check", runner="local", GH_SCAN_PRS="1")
    assert res.returncode == 3 and "scan PR already exists" in res.stdout, res.stdout
    res = run_scan(work, env, "pre", runner="local", SCAN_RUN_ID="L2", GH_SCAN_PRS="1")
    assert res.returncode == 0 and (work / "data/_scan_skip").exists()
    assert [r["run_id"] for r in ledger_rows(origin)] == ["L1"]  # nothing reserved
    # No PR (or none merged or open): the ledger's catch-up rule applies as before.
    assert run_scan(work, env, "check", runner="local").returncode == 0


@pytest.mark.parametrize("changed", [True, False])  # a PR opened / a finished no-change scan
def test_post_closes_the_open_scan_failure_issue(scan_repo, changed):
    """Nothing closed it: #116 collected 27 comments on a title frozen at the first failure."""
    work, _, env = scan_repo
    reserved_run(work, env)
    analyzed(work)
    if changed:
        (work / "README.md").write_text("v2\n")
    res = run_scan(work, env, "post", GH_OPEN_ISSUE="7")
    assert res.returncode == 0, res.stderr + (work / "data/_scan.log").read_text()
    calls = gh_calls(env)
    assert "issues/7/comments" in calls and "Recovered: runner `cloud`" in calls
    assert "-X PATCH repos/" in calls and "issues/7" in calls and "state=closed" in calls


def test_post_with_no_open_scan_failure_issue_closes_nothing(scan_repo):
    work, _, env = scan_repo
    reserved_run(work, env)
    analyzed(work)
    assert run_scan(work, env, "post").returncode == 0
    assert "-X PATCH" not in gh_calls(env)


def test_check_fails_closed_when_the_ledger_is_unreachable(scan_repo, tmp_path):
    work, _, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    git(work, "remote", "set-url", "origin", f"file://{tmp_path}/gone.git")
    res = run_scan(work, env, "check", runner="local")
    assert res.returncode not in (0, 3) and "GO" not in res.stdout


def test_actual_replaces_the_reservation_on_the_remote_ledger(scan_repo):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0")
    assert run_scan(work, env, "pre", runner="local", SCAN_RUN_ID="L1").returncode == 0
    res = run_scan(work, env, "actual", "L1", "3", "1.25", runner="local")
    assert res.returncode == 0, res.stderr
    kinds = [(r["kind"], r["cost_usd"]) for r in ledger_rows(origin)]
    assert kinds == [("reserve", 2.0), ("actual", 1.25)]
    assert git(origin, "rev-list", "--count", "budget-ledger") == "2"
    assert git(work, "branch", "--show-current") == "main"
    report = git(origin, "show", "budget-ledger:SPEND.md")
    assert "$1.25 charged of $10.00" in report and "| measured |" in report
    status = run_scan(work, env, "status", runner="local")
    assert status.returncode == 0 and "$1.25 charged of $10.00" in status.stdout


def test_actual_refuses_a_cloud_runs_reservation(scan_repo):
    """A cloud run can't read its cost, so it stays charged its ceiling: an
    `actual` row would cut that charge and feed the per-story calibration."""
    work, origin, env = scan_repo
    reserved_run(work, env, "C1")  # cloud reservation, $0.25/story x cap
    for runner in ("cloud", "local"):
        res = run_scan(work, env, "actual", "C1", "10", "0.01", runner=runner)
        assert res.returncode != 0
    assert [r["kind"] for r in ledger_rows(origin)] == ["reserve"]


def test_fail_alert_never_publishes_log_text(scan_repo):
    work, _, env = scan_repo
    (work / "data/_scan.log").write_text(f"leaked {SECRET}\n")
    res = run_scan(work, env, "fail", "analysis")
    assert res.returncode == 0, res.stderr
    calls = gh_calls(env)
    assert "/issues -f title=Daily scan failing (cloud, analysis)" in calls
    assert SECRET not in calls


def test_post_over_story_cap_fails_and_alerts(scan_repo):
    work, _, env = scan_repo
    reserved_run(work, env)
    (work / "data/analysis_out.json").write_text(json.dumps([{"t": i} for i in range(11)]))
    merged(work, 11)
    res = run_scan(work, env, "post")
    assert res.returncode != 0
    assert "over the per-run cap of 10" in (work / "data/_scan.log").read_text()
    assert "labels=scan-failure" in gh_calls(env)


def test_post_counts_entries_merged_past_the_last_analysis_out(scan_repo):
    work, _, env = scan_repo
    reserved_run(work, env)
    (work / "data/analysis_out.json").write_text("[]")
    merged(work, 11)
    pool = {"topic": "ai-security", "entries": [{"id": f"e{i}"} for i in range(11)]}
    (work / "data/ai-security.json").write_text(json.dumps(pool))
    res = run_scan(work, env, "post")
    assert res.returncode != 0
    assert (
        "analyzed 11 stories, over the per-run cap of 10" in (work / "data/_scan.log").read_text()
    )


def test_post_commits_with_ignored_files_present_and_scrubs_the_body(scan_repo):
    work, origin, env = scan_repo
    reserved_run(work, env)
    for ignored in ("candidates.json", "analysis_out.json", "_budget_ledger.json"):
        (work / "data" / ignored).write_text("[]")
    analyzed(work)
    (work / "data/_summary.md").write_text(f"Summary with {SECRET}")
    (work / "README.md").write_text("v2\n")
    res = run_scan(work, env, "post")
    assert res.returncode == 0, res.stderr + (work / "data/_scan.log").read_text()
    day = datetime.now(UTC).strftime("%Y-%m-%d")
    branch = f"claude/scan-{day}-cloud"
    assert git(origin, "show", f"{branch}:README.md") == "v2"
    files = git(origin, "ls-tree", "-r", "--name-only", branch)
    assert "data/candidates.json" not in files and "data/_summary.md" not in files
    calls = gh_calls(env)
    assert "-X POST repos/" in calls and "/pulls" in calls
    assert SECRET not in calls and "withheld" in calls
    assert "Spend this month:** $2.50 charged of $10.00" in calls  # 10 stories x $0.25 reserved
    assert "/blob/budget-ledger/SPEND.md" in calls and "https://github.com/" in calls
    assert [r["kind"] for r in ledger_rows(origin)] == ["reserve", "done"]


def test_post_puts_the_code_owned_story_record_in_the_pr_body(scan_repo):
    work, origin, env = scan_repo
    reserved_run(work, env)
    record = "### Story verdicts (applied by merge_analysis.py)\n\n1 same\n"
    settled = "- `same`: https://x.example/a -> story `s1`\n"  # verdicts alone are work
    (work / "data/_story_outcomes.md").write_text(record + f"- `same`: {SECRET}\n")
    (work / "data/_summary.md").write_text("Model summary.")
    (work / "README.md").write_text("v2\n")
    res = run_scan(work, env, "post")
    assert res.returncode == 0, res.stderr + (work / "data/_scan.log").read_text()
    calls = gh_calls(env)
    assert "Model summary." in calls and SECRET not in calls  # scrubbed like the summary
    files = git(
        origin, "ls-tree", "-r", "--name-only", f"claude/scan-{datetime.now(UTC):%Y-%m-%d}-cloud"
    )
    assert "data/_story_outcomes.md" not in files
    (work / "data/_story_outcomes.md").write_text(record + settled)
    (work / "README.md").write_text("v3\n")
    res = run_scan(work, env, "post")
    assert "Story verdicts (applied by merge_analysis.py)" in gh_calls(env)


def test_pre_clears_a_stale_story_record(scan_repo):
    work, origin, env = scan_repo
    (work / "data/_story_outcomes.md").write_text("stale")
    (work / "data/_editorial_outcomes.md").write_text("stale")
    reserved_run(work, env)
    assert not (work / "data/_story_outcomes.md").exists()
    assert not (work / "data/_editorial_outcomes.md").exists()


def test_post_puts_the_editorial_record_in_the_pr_body_and_not_the_commit(scan_repo):
    """Every promotion and removal reaches the reviewer (sticky promotions, #82)."""
    work, origin, env = scan_repo
    reserved_run(work, env)
    record = "### Editorial decisions (applied by promote_editorial.py)\n\n- DEMOTED: X: dup\n"
    (work / "data/_editorial_outcomes.md").write_text(record + f"- promoted: {SECRET}\n")
    (work / "README.md").write_text("v2\n")
    analyzed(work)
    res = run_scan(work, env, "post")
    assert res.returncode == 0, res.stderr + (work / "data/_scan.log").read_text()
    assert SECRET not in gh_calls(env)  # scrubbed like the summary
    files = git(
        origin, "ls-tree", "-r", "--name-only", f"claude/scan-{datetime.now(UTC):%Y-%m-%d}-cloud"
    )
    assert "data/_editorial_outcomes.md" not in files
    (work / "data/_editorial_outcomes.md").write_text(record)
    (work / "README.md").write_text("v3\n")
    res = run_scan(work, env, "post")
    calls = gh_calls(env)
    assert "Editorial decisions (applied by promote_editorial.py)" in calls
    assert "- DEMOTED: X: dup" in calls


def test_post_records_the_cost_eval_and_ships_only_its_own_eval_files(scan_repo):
    """ISC-25/26: the PR body carries the run's numbers and trend; data/evals is
    reset to main's before post appends, so files the session wrote never ship."""
    work, origin, env = scan_repo
    evals = work / "data" / "evals"
    evals.mkdir()
    (evals / "history.json").write_text(json.dumps({"runs": []}))
    commit_main(work, "evals dir")
    reserved_run(work, env)
    assert (work / "data/_scan_candidates").read_text().strip() == "0"
    (evals / "history.json").write_text(json.dumps({"runs": [{"run_id": "forged"}]}))
    (evals / "golden-2099-01-01.json").write_text('{"score": 1.0}')
    (work / "README.md").write_text("v2\n")
    analyzed(work)
    res = run_scan(work, env, "post")
    assert res.returncode == 0, res.stderr + (work / "data/_scan.log").read_text()
    branch = f"claude/scan-{datetime.now(UTC).strftime('%Y-%m-%d')}-cloud"
    files = git(origin, "ls-tree", "-r", "--name-only", branch)
    assert "data/evals/golden-2099-01-01.json" not in files
    rows = json.loads(git(origin, "show", f"{branch}:data/evals/history.json"))["runs"]
    assert [r["run_id"] for r in rows] == ["C1"]
    assert rows[0]["cost_usd"] == 2.5 and rows[0]["candidates"] == 0
    assert (rows[0]["cost_basis"], rows[0]["ceiling_usd"]) == ("reserved", 2.5)
    assert rows[0]["recall"] is None  # the stubbed fetch wrote nothing; no tree file stands in
    assert [f for f in files.split() if f.startswith("data/evals/")] == ["data/evals/history.json"]
    assert rows[0]["integrity"]["passed"] is False  # no rendered site in this repo
    calls = gh_calls(env)
    assert "**Run numbers:** 0 candidates staged" in calls and "LLM calls:" in calls
    assert (
        "| Date | Runner | Candidates | Stories | Kept | Recall (independent) | Charged | Gate |"
        in calls
    )
    assert "Spend this month:**" in calls
    # The cloud can't measure its cost: the body says reserved, honestly.
    assert "charged $2.50 (reserved; reserved ceiling $2.50" in calls


# An ingestor stub that stages 20 neutral candidates, best source rank last.
STAGE_20 = """import json, datetime
day = datetime.date.today().isoformat()
cands = [{"id": f"c{i:02d}", "title": f"Neutral finding {i} about topic{i}",
          "source_url": f"https://ex{i}.example/p", "article_url": f"https://ex{i}.example/p",
          "published": day, "source_rank": float(i * 3)} for i in range(20)]
if __name__ == "__main__":  # like the real one: hot_watch.py imports this module
    json.dump(cands, open("data/candidates.json", "w"))
"""


def test_pre_hands_the_session_only_this_runs_batch(scan_repo):
    work, _, env = scan_repo
    (work / "scripts/aggregate.py").write_text(STAGE_20)
    reserved_run(work, env)
    data = work / "data"
    ids = {c["id"] for c in json.loads((data / "candidates.json").read_text())}
    assert ids == {f"c{i:02d}" for i in range(6, 20)}  # 10 stories + margin 4, best rank
    backlog = json.loads((data / "_scan_backlog.json").read_text())
    assert {c["id"] for c in backlog} == {f"c{i:02d}" for i in range(6)}  # kept, not lost
    assert set(json.loads((data / "_scan_urls.json").read_text())) == ids  # fetchable
    assert set(json.loads((data / "story_shortlist.json").read_text())) == ids  # judged
    assert (data / "_scan_candidates").read_text().strip() == "20"  # ingested, for the eval
    assert (
        "SCAN_READY: 14 candidates in this run's batch (20 ingested)"
        in (data / "_scan.log").read_text()
    )


def test_post_without_analysis_fails_and_opens_no_pr(scan_repo):
    """2026-10-20: the session analyzed nothing and post shipped the rerank's
    prune as a "0 stories" scan PR anyway. An analysis_out.json that never
    merged is not work either: only merge_analysis.py's record counts."""
    work, origin, env = scan_repo
    reserved_run(work, env)
    (work / "data/analysis_out.json").write_text(json.dumps([{"id": "a"}, {"id": "b"}]))
    (work / "README.md").write_text("v2\n")  # a rerank's drift alone
    res = run_scan(work, env, "post")
    assert res.returncode == 4
    calls = gh_calls(env)
    assert "Daily scan failing (cloud, analysis-empty)" in calls
    assert "pulls -f title=" not in calls
    assert "claude/scan-" not in git(origin, "branch", "-a")
    assert [r["kind"] for r in ledger_rows(origin)] == ["reserve"]  # the day isn't done
    assert "SCAN_FAILED" in (work / "data/_scan.log").read_text()


# ---------------------------------------------------------------- the day's second scan (2026-12-08)


def utc_today() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d")


def seed_ledger(work: Path, tmp: Path, rows: list[dict]) -> None:
    """Put `rows` on origin's budget-ledger branch, as earlier runs would have."""
    seed = tmp / "seed-ledger.json"
    seed.write_text(json.dumps({"runs": rows}))
    blob = git(work, "hash-object", "-w", str(seed))
    tree = subprocess.run(
        ["git", "mktree"], cwd=work, input=f"100644 blob {blob}\tbudget.json\n",
        check=True, capture_output=True, text=True,
    ).stdout.strip()  # fmt: skip
    commit = git(work, "commit-tree", tree, "-m", "seed ledger")
    git(work, "push", "-q", "origin", f"+{commit}:refs/heads/budget-ledger")


def finished_first_scan(day: str, run_id: str = "F1") -> list[dict]:
    base = {"run_id": run_id, "date": day, "runner": "local", "stories": 0, "cost_usd": 2.0}
    return [{**base, "kind": "reserve"}, {**base, "kind": "done", "cost_usd": 0, "stories": 3}]


# The local date must be the UTC budget day for slot 2, whatever the clock says here.
SLOT2_ENV = {"SCAN_SLOT": "2", "TZ": "UTC"}


def test_the_second_scan_waits_for_the_first_scans_merged_pr(scan_repo, tmp_path):
    work, origin, env = scan_repo
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", daily_runs="2")
    day = utc_today()
    seed_ledger(work, tmp_path, finished_first_scan(day))
    res = run_scan(work, env, "check", runner="local", **SLOT2_ENV)
    assert res.returncode == 3 and "PR is not merged" in res.stdout, res.stdout + res.stderr
    assert "pulls?state=closed" in gh_calls(env)
    res = run_scan(work, env, "check", runner="local")  # slot 1 is finished
    assert res.returncode == 3 and "already finished" in res.stdout, res.stdout
    res = run_scan(work, env, "check", runner="local", GH_SLOT1_MERGED="1", **SLOT2_ENV)
    assert res.returncode == 0 and "second scan:" in res.stdout, res.stdout + res.stderr
    # A scan PR on slot 1's branch is not slot 2's: the open-PR lookup names -local-2 exactly.
    calls = gh_calls(env)
    assert f":claude/scan-{day}-local-2 --jq" in calls
    assert f":claude/scan-{day}-local --jq" not in calls
    res = run_scan(
        work, env, "pre", runner="local", GH_SLOT1_MERGED="1", SCAN_RUN_ID="S1", **SLOT2_ENV
    )
    assert res.returncode == 0 and not (work / "data/_scan_skip").exists(), res.stdout
    reserve = ledger_rows(origin)[-1]
    assert (reserve["run_id"], reserve["kind"], reserve.get("slot")) == ("S1", "reserve", 2)


def test_the_second_scan_is_only_a_local_daily_run(scan_repo):
    work, _, env = scan_repo
    assert run_scan(work, env, "check", runner="cloud", SCAN_SLOT="2").returncode == 2
    assert run_scan(work, env, "check", runner="local", SCAN_SLOT="3").returncode == 2
    backfill = {"SCAN_BACKFILL_FROM": "2026-07-01", "SCAN_BACKFILL_TO": "2026-07-07"}
    res = run_scan(work, env, "check", runner="local", SCAN_SLOT="2", **backfill)
    assert res.returncode == 2 and "never a backfill" in res.stderr


def test_the_second_scan_pushes_its_own_branch_named_by_its_reservation_day(scan_repo, tmp_path):
    """A second scan that reserved before the UTC day turned and posts after it keeps its
    day: a branch named by post's clock would make tomorrow's second scan skip."""
    work, origin, env = scan_repo
    (work / "scripts" / "cross_review.py").write_text("print('stub')\n")
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", daily_runs="2")
    reserved_on = "2026-01-01"
    slot2 = {"run_id": "S9", "date": reserved_on, "runner": "local", "kind": "reserve",
             "stories": 0, "cost_usd": 2.0, "slot": 2}  # fmt: skip
    seed_ledger(work, tmp_path, finished_first_scan(reserved_on) + [slot2])
    (work / "data/_scan_run_id").write_text("S9\n")
    analyzed(work)
    (work / "README.md").write_text("v2\n")
    res = run_scan(work, env, "post", runner="local", **SLOT2_ENV)
    assert res.returncode == 0, res.stderr + (work / "data/_scan.log").read_text()
    branches = git(origin, "branch", "--list", "claude/*").split()
    assert branches == [f"claude/scan-{reserved_on}-local-2"], branches
    assert f"title=chore: daily scan (local, {reserved_on}, second scan)" in gh_calls(env)
    done = ledger_rows(origin)[-1]
    assert (done["run_id"], done["kind"], done.get("slot")) == ("S9", "done", 2)


def test_a_second_scan_post_refuses_a_first_scan_reservation(scan_repo, tmp_path):
    work, origin, env = scan_repo
    (work / "scripts" / "cross_review.py").write_text("print('stub')\n")
    open_budget(work, monthly_cap_usd="10.0", uncalibrated_run_usd="2.0", daily_runs="2")
    seed_ledger(work, tmp_path, finished_first_scan(utc_today(), run_id="F1")[:1])
    (work / "data/_scan_run_id").write_text("F1\n")
    analyzed(work)
    (work / "README.md").write_text("v2\n")
    res = run_scan(work, env, "post", runner="local", **SLOT2_ENV)
    assert res.returncode != 0
    assert "not a second-scan reservation" in (work / "data/_scan.log").read_text()
    assert "claude/" not in git(origin, "branch", "-a")


def test_post_does_not_count_archived_entries_rerank_restored(scan_repo):
    work, origin, env = scan_repo
    (work / "data/archive.json").write_text(json.dumps([{"id": "old-news"}]))
    commit_main(work, "archive")
    reserved_run(work, env)
    pool = {"topic": "ai-security", "entries": [{"id": "old-news"}, {"id": "fresh"}]}
    (work / "data/ai-security.json").write_text(json.dumps(pool))
    analyzed(work)
    res = run_scan(work, env, "post")
    assert res.returncode == 0, res.stderr + (work / "data/_scan.log").read_text()
    rows = [(r["kind"], r["stories"]) for r in ledger_rows(origin)]
    assert rows == [("reserve", 0), ("done", 1)]


def test_every_renderer_list_recomputes_trends_before_the_page_that_draws_them():
    """The page carried the previous day's trends, so update.yml opened a refresh PR after
    every scan and #157 sat open for two months."""
    import rebuild_pr

    scan = re.search(r"^RENDERERS=\(([^)]*)\)", (REPO / "scripts/run_scan.sh").read_text(), re.M)
    flow = (REPO / ".github/workflows/update.yml").read_text()
    for names in (
        scan.group(1).split(),
        list(rebuild_pr.RENDERERS),
        re.findall(r"python scripts/(\w+)\.py", flow),
    ):
        assert (
            names.index("trends")
            < names.index("generate_html")
            < names.index("generate_newsletter")
        )


def test_the_scan_draws_the_share_image_and_the_refresh_job_does_not(monkeypatch, sandbox, capsys):
    """Only a PR nobody merged carried it, so the public card said October 23 for two months."""
    import generate_og as og

    flow = (REPO / ".github/workflows/update.yml").read_text()
    scan = (REPO / "scripts/run_scan.sh").read_text()
    renderers = re.search(r"^RENDERERS=\(([^)]*)\)", scan, re.M)
    assert "generate_og" not in flow and "generate_og" not in renderers.group(1)
    assert re.search(r'"\$PY" scripts/generate_og\.py >>"\$LOG" 2>&1 \|\|', scan)  # advisory
    canvas = og.ImageDraw.Draw(og.Image.new("RGB", (10, 10)))
    assert "\n" not in og.fit(canvas, "Two\nlines", og.ImageFont.load_default(), 9999)
    monkeypatch.setattr(og, "MONO", ())
    with pytest.raises(OSError):
        og.font((("/no/such/font.ttf", 0),), 12)
    monkeypatch.setattr(og, "font", lambda *a: (_ for _ in ()).throw(OSError("no usable font")))
    assert og.main() == 0 and "not redrawn" in capsys.readouterr().out  # never fails a scan


def test_pre_stages_open_watch_issues_around_the_batch_cut(scan_repo):
    work, origin, env = scan_repo
    for name in ("harness_watch", "hot_watch", "select_batch", "fetch_raw"):
        (work / "scripts" / f"{name}.py").write_text(
            f"import sys\nprint('CALL {name}', *sys.argv[1:])\nsys.exit({int(name == 'hot_watch')})\n"
        )
    open_budget(work, monthly_cap_usd="10.0", usd_per_story="0.25")
    res = run_scan(work, env, "pre", SCAN_RUN_ID="C1")
    assert res.returncode == 0, res.stderr  # a watch that fails never fails the scan
    calls = [ln.split()[1:] for ln in res.stdout.splitlines() if ln.startswith("CALL ")]
    assert [c[0] for c in calls] == ["harness_watch", "select_batch", "hot_watch", "fetch_raw"]
    assert calls[0][1:3] == ["--stage", "--repo"]


@pytest.mark.parametrize("numbers, patched", [("", 0), ("157", 1)])
def test_a_bot_pr_with_nothing_left_is_closed(scan_repo, tmp_path, numbers, patched):
    work, _, env = scan_repo
    (tmp_path / "bin" / "gh").write_text(
        '#!/bin/sh\necho "$*" >> "$GH_LOG"\ncase "$*" in *"pulls?state=open"*) echo "$NUMS";; esac\n'
    )
    res = subprocess.run(
        ["/bin/bash", "scripts/close_bot_pr.sh", "chore/render-refresh", "why"],
        cwd=work, env={**env, "NUMS": numbers, "GITHUB_REPOSITORY": "o/r"}, capture_output=True, text=True,
    )  # fmt: skip
    assert res.returncode == 0, res.stderr
    log = gh_calls(env)
    assert log.count("-X PATCH repos/o/r/pulls/157 -f state=closed") == patched
    assert '.user.login == "github-actions[bot]" and .head.ref == "chore/render-refresh"' in log

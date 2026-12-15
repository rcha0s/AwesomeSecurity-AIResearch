#!/usr/bin/env python3
"""
scan_keeper.py — the hands of the scan-keeper loop (.claude/skills/scan-keeper).

The loop looks at the open `claude/scan-*` PRs after the daily scan and does the one
safe thing for each. All the rules live here, in code with tests; the skill only
runs these commands and does the part that needs a model, a fix.

  plan        one line per scan PR: the action and why (wait, reopen, merge, fix, report)
  round       the loop's brake: exit 3 (STOP) after two rounds with nothing to do
  merge N S   merge PR N at head S, only if every rule still says merge
  reopen N S  close and reopen PR N at head S, only if the rules say reopen
  fix-attempt count a fix attempt; exit 1 once today's budget (3) is spent
  fix-opened S N   remember that PR N is the fix for head S (one fix per head)
  live-check SHA DATE   wait for the Pages build of the merge commit, fetch the site and
              require the page's `generated` stamp to equal the scan date
  log TEXT    append a line to STATE.md
  tick        one unattended pass, no model (the launchd job runs it every 10 minutes): reopen
              and merge exactly as above, and start automerge.yml when it is the next actor

Why `tick` exists (2026-12-08). GitHub throttles the `*/30` cron of automerge.yml to a run every
8 to 10 hours (14 runs from 12-03 to 12-08), so a scan PR waited 4 to 15 hours for a judge, a
rebuild or an unblock, and the second scan of the day almost never had a merged first scan to
follow. A `workflow_dispatch` of the same workflow, from main, is what a person would click:
the gate, the guard and the merge pin are all inside the workflow and unchanged. `tick` never
fixes (that needs a model, so it reports a failing PR) and never touches anything but scan PRs.

What the real stall is. Main's protection needs the `pytest` check, and a run started by
`workflow_dispatch` (which automerge uses to unblock a head) does NOT satisfy it, so GitHub
refuses the merge of a head the gate passed (`merge FAILED`). Closing and reopening the PR
as its owner fires a `pull_request` run, which does (#170, #229). So only a
`pull_request`-triggered test run counts here, and a head without one is reopened.

It never merges a PR the auto-merge gate refused: the gate holds the checks that exist to
force a human look (claim changes, editorial demotions, readability holds, history), and a
pytest-green PR has not passed them. The only PR it merges is one the gate passed and
GitHub then refused to merge on the current main, and only while automerge is in `merge`
mode and this checkout is origin/main. A fix goes to a branch and a PR for review; nothing
here pushes to main, and the keeper never merges its own fix.

State lives outside the repo (a daily write to main would itself need a PR):
$KEEPER_DIR, default ~/.local/share/awesomesec-runner/keeper/ (keeper.json, STATE.md).
GitHub calls are REST via `gh api` (automerge.gh).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

import automerge as am

REPO = "rcha0s/AwesomeSecurity-AIResearch"
SITE = "https://rcha0s.github.io/AwesomeSecurity-AIResearch"
PAGES = ("/", "/hot-incidents.md", "/feed.xml")
FIXES_PER_DAY = 3
QUIET_ROUNDS_TO_STOP = 2
STOP_EXIT = 3
STUCK_HOURS = 8  # the watchdog's own line
UNJUDGED_HOURS = 2  # automerge runs every 30 minutes; two hours of silence is a fault
KEEP_HEADS = 50  # per-head records kept in keeper.json
DISPATCH_GAP_MIN = 8  # no new automerge dispatch within this many minutes of the last run
DISPATCHES_PER_DAY = 60  # a stuck loop must not become a Actions-minutes loop
AUTOMERGE = "automerge.yml"
TICK_SECONDS = 540  # a hung gh or git ends the tick (the job's interval is 600), never the job
TICK_ERRORS = (subprocess.SubprocessError, OSError, ValueError, KeyError, TimeoutError)
HEAD_KINDS = ("reopened", "fixing", "merging", "reported")
GENERATED = re.compile(r'"generated"\s*:\s*"(\d{4}-\d{2}-\d{2})"')
RUN_NAME = "pages build and deployment"
EMPTY_INCIDENTS = "No hot incidents"  # hot_incidents.py renders `_No hot incidents yet._`


@dataclass(frozen=True)
class Facts:
    number: int
    sha: str
    age_h: float  # of the head commit, not the PR
    guard_ok: bool
    guard_reasons: tuple[str, ...]
    refused: tuple[str, ...]  # the gate's refusal lines for this exact head
    gate_stalled: bool  # the gate passed it and GitHub refused the merge on this main
    pytest: str  # success | failure | pending | missing (pull_request runs only)
    conflicts: bool
    behind: bool
    reopened: bool  # this head was already closed and reopened by the keeper
    merge_tried: bool  # a merge of this head was already attempted on this main
    fix_pr: int  # the PR that fixes this head, 0 if none
    fixes_left: int
    merge_enabled: bool  # automerge mode is `merge` and this checkout is origin/main


def decide(f: Facts) -> tuple[str, str]:
    """(action, reason). Fails closed: any doubt is a report to a human. A wait that has
    lasted as long as the watchdog's line is a report too."""
    action, why = _decide(f)
    if action == "wait" and f.age_h >= STUCK_HOURS:
        return "report", f"still waiting after {f.age_h:.0f}h: {why}"
    return action, why


def _decide(f: Facts) -> tuple[str, str]:
    if not f.guard_ok:
        return "report", "not a plain scan PR: " + "; ".join(f.guard_reasons[:3])
    if f.refused:
        return "report", f"the gate refused this head ({refusal_reason(f.refused)})"
    if f.conflicts:
        return "wait", "conflicts with main; automerge rebuilds it"
    if f.pytest == "failure":
        return _failing(f)
    if f.pytest == "missing":
        if f.reopened:
            return "report", "no pull_request test run, even after a close and reopen"
        return "reopen", "no pull_request test run on this head (a dispatched run does not count)"
    if f.pytest == "pending":
        return "wait", "pytest is running"
    return _after_green(f)


def _failing(f: Facts) -> tuple[str, str]:
    if f.fix_pr:
        return "report", f"pytest failed; fix PR #{f.fix_pr} is open for this head"
    if f.fixes_left > 0:
        return "fix", "pytest failed on this head"
    return "report", "pytest failed and today's fix attempts are spent"


def _after_green(f: Facts) -> tuple[str, str]:
    if f.gate_stalled and not f.behind:
        if not f.merge_enabled:
            return (
                "report",
                "merge is off (automerge mode is not `merge`, or this is not origin/main)",
            )
        if f.merge_tried:
            return "report", "a merge of this head was already tried on this main and did not land"
        return "merge", "the gate passed this head and GitHub refused the merge on this main"
    if f.behind:
        return "wait", "behind main; automerge updates the branch"
    if f.age_h >= UNJUDGED_HOURS:
        return "report", f"green for {f.age_h:.0f}h and the gate never judged this head"
    return "wait", "green; waiting for the next automerge run"


def reason_lines(lines: tuple[str, ...] | list[str]) -> list[str]:
    """The reason lines of a gate comment, without its marker, header or log link."""
    skip = ("<!--", "**Auto-merge gate**", "Evaluated head", "job log:", "```")
    return [x for x in lines if x and not x.startswith(skip)]


def refusal_reason(lines: tuple[str, ...]) -> str:
    return "; ".join(reason_lines(lines))[:200] or "see the PR comment"


# ---------------------------------------------------------------- state


def keeper_dir() -> Path:
    return Path(
        os.environ.get("KEEPER_DIR") or Path.home() / ".local/share/awesomesec-runner/keeper"
    )


def today(now: datetime | None = None) -> str:
    return (now or datetime.now().astimezone()).strftime("%Y-%m-%d")


def _int(value: object) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else 0


def _heads(value: object) -> dict:
    """A per-head record map, keeping only the newest KEEP_HEADS entries."""
    if not isinstance(value, dict):
        return {}
    return dict(list(value.items())[-KEEP_HEADS:])


def load_state(now: datetime | None = None) -> dict:
    """The day's counters, every field type-checked (a damaged file reads as empty). A new
    day starts the counters clean; the per-head records (reopened, fixing) are kept."""
    try:
        raw = json.loads((keeper_dir() / "keeper.json").read_text())
    except (OSError, ValueError):
        raw = {}
    raw = raw if isinstance(raw, dict) else {}
    state = {kind: _heads(raw.get(kind)) for kind in HEAD_KINDS}
    same_day = raw.get("day") == today(now)
    state["day"] = today(now)
    state["fix_attempts"] = _int(raw.get("fix_attempts")) if same_day else 0
    state["dispatches"] = _int(raw.get("dispatches")) if same_day else 0
    state["quiet"] = _int(raw.get("quiet")) if same_day else 0
    fingerprint = raw.get("fingerprint")
    state["fingerprint"] = fingerprint if same_day and isinstance(fingerprint, str) else ""
    return state


def save_state(state: dict) -> None:
    d = keeper_dir()
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / f"keeper.json.{os.getpid()}.tmp"
    tmp.write_text(json.dumps(state, indent=1, sort_keys=True))
    tmp.replace(d / "keeper.json")


def log(text: str, now: datetime | None = None) -> None:
    """One line in STATE.md: what the keeper did and why. This is what shows, after a
    week, which failure keeps sticking scans."""
    d = keeper_dir()
    d.mkdir(parents=True, exist_ok=True)
    stamp = (now or datetime.now().astimezone()).strftime("%Y-%m-%d %H:%M %Z")
    path = d / "STATE.md"
    if not path.exists():
        path.write_text("# scan-keeper state\n\nOne line per action, newest last.\n\n")
    with path.open("a") as fh:
        fh.write(f"- {stamp} · {' '.join(text.split())[:400]}\n")


def fingerprint(rows: list[tuple[int, str, str]]) -> str:
    return json.dumps(sorted(rows))


def note_round(rows: list[tuple[int, str, str]], now: datetime | None = None) -> bool:
    """Record this round; True (STOP) after two rounds in a row that changed nothing AND had
    nothing the keeper could still do: no open scan PR, or every one already a report.
    A PR that is waiting or being worked is progress, so the loop keeps going until it
    becomes a report. The count restarts after a STOP."""
    state = load_state(now)
    fp = fingerprint(rows)
    idle = all(action == "report" for _, _, action in rows)
    state["quiet"] = state["quiet"] + 1 if idle and fp == state["fingerprint"] else 0
    state["fingerprint"] = fp
    stop = state["quiet"] >= QUIET_ROUNDS_TO_STOP
    if stop:
        state["quiet"] = 0
    save_state(state)
    return stop


def take_fix_attempt(now: datetime | None = None) -> bool:
    state = load_state(now)
    if state["fix_attempts"] >= FIXES_PER_DAY:
        return False
    state["fix_attempts"] += 1
    save_state(state)
    return True


def record_head(kind: str, sha: str, value: object, now: datetime | None = None) -> None:
    state = load_state(now)
    state[kind].pop(sha, None)
    state[kind][sha] = value
    state[kind] = _heads(state[kind])
    save_state(state)


# ---------------------------------------------------------------- GitHub


def pytest_state(repo: str, sha: str) -> str:
    """The head's `pull_request`-triggered test run. A dispatched run (automerge starts
    one to unblock a head) is not counted: main's protection does not accept it."""
    path = f"repos/{repo}/actions/workflows/tests.yml/runs?head_sha={sha}&event=pull_request&per_page=20"
    runs = [r for r in (am.gh(path) or {}).get("workflow_runs", []) if r.get("head_sha") == sha]
    if any(r.get("conclusion") == "success" for r in runs):
        return "success"
    if any(r.get("status") != "completed" for r in runs):
        return "pending"
    # Only a run that started the pytest job is a test failure. The bot's run on a PR it
    # opened ends `failure` with no jobs at all (#170, #229): that is a missing run.
    failed = [r for r in runs if r.get("conclusion") in ("failure", "timed_out")]
    return "failure" if any(_ran_pytest(repo, r.get("id")) for r in failed) else "missing"


def _ran_pytest(repo: str, run_id: object) -> bool:
    jobs = (am.gh(f"repos/{repo}/actions/runs/{run_id}/jobs?per_page=30") or {}).get("jobs", [])
    return any(j.get("name") == "pytest" for j in jobs)


def gate_comments(repo: str, number: int, sha: str) -> list[list[str]]:
    """The lines of each of the gate's own recorded comments on this exact head (the same
    author, marker, head and verdict test as automerge.refusals, kept per comment)."""
    try:
        found = am.gh_pages(f"repos/{repo}/issues/{number}/comments")
    except (subprocess.CalledProcessError, RuntimeError, ValueError, json.JSONDecodeError):
        return []
    out = []
    for c in found:
        body = c.get("body") or ""
        gate = (c.get("user") or {}).get("login") == am.GATE_AUTHOR and body.startswith(am.MARKER)
        if gate and f"Evaluated head `{sha[:12]}`" in body and any(m in body for m in am.RECORDED):
            out.append([x.strip() for x in body.splitlines()])
    return out


def _blip(lines: list[str]) -> bool:
    """A refusal whose every reason is an API blip (`could not evaluate`) is not a verdict."""
    reasons = reason_lines(lines)
    return bool(reasons) and all(r.startswith("could not evaluate") for r in reasons)


def gate_lines(repo: str, number: int, sha: str, main: str) -> tuple[tuple[str, ...], bool]:
    """(refusal lines, stalled) from the gate's own comments on this exact head, each judged
    on its own: a blip comment never hides a real refusal on the same head. `stalled` needs
    the gate's `refused on main <current main>` line, so an old comment never counts."""
    refusal: set[str] = set()
    stalled = False
    for lines in gate_comments(repo, number, sha):
        if any("): refused" in x for x in lines) and not _blip(lines):
            refusal.update(lines)
        hit = any("): merge FAILED" in x or "unblock request FAILED" in x for x in lines)
        stalled = stalled or (hit and am.stalled_on(main) in lines)
    return (tuple(sorted(refusal)) if refusal else ()), stalled and not refusal


def head_age_hours(repo: str, sha: str, now: datetime | None = None) -> float:
    commit = am.gh(f"repos/{repo}/commits/{sha}") or {}
    stamp = ((commit.get("commit") or {}).get("committer") or {}).get("date") or ""
    made = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return ((now or datetime.now(UTC)) - made).total_seconds() / 3600


def merge_enabled(main: str) -> bool:
    """The kill switch: automerge's own mode must be `merge`, and the code and config this
    process reads must be origin/main's (a stale or feature-branch checkout is not)."""
    try:
        mode = am.settings(am.ROOT / "config.yaml")["mode"]
        clean = am.git("status", "--porcelain", "--", "scripts", "config.yaml").strip() == ""
        return mode == "merge" and clean and am.git("rev-parse", "HEAD").strip() == main
    except (subprocess.CalledProcessError, OSError):
        return False


def gather(repo: str, pr: dict, main: str, now: datetime | None = None) -> Facts:
    number, sha = pr["number"], pr["head"]["sha"]
    verdict = am.judge(repo, number, sha, main)
    refused, stalled = gate_lines(repo, number, sha, main)
    state = load_state(now)
    return Facts(
        number=number,
        sha=sha,
        age_h=head_age_hours(repo, sha, now),
        guard_ok=verdict.ok,
        guard_reasons=tuple(verdict.reasons),
        refused=refused,
        gate_stalled=stalled,
        pytest=pytest_state(repo, sha),
        conflicts=am.conflicts_with_main(repo, number),
        behind=am.behind_main(repo, sha),
        reopened=sha in state["reopened"],
        merge_tried=state["merging"].get(sha) == main,
        fix_pr=_int(state["fixing"].get(sha)),
        fixes_left=FIXES_PER_DAY - state["fix_attempts"],
        merge_enabled=merge_enabled(main),
    )


def main_sha() -> str:
    am.git("fetch", "--no-tags", "--quiet", "origin", "main")
    return am.git("rev-parse", "origin/main").strip()


def plan(repo: str) -> list[tuple[Facts, str, str]]:
    base = main_sha()
    out = []
    for pr in am.scan_prs(repo):
        facts = gather(repo, pr, base)
        out.append((facts, *decide(facts)))
    return out


# ---------------------------------------------------------------- actions


def _current(
    repo: str, number: int, sha: str, want: str, now: datetime | None, main: str
) -> str | None:
    """None when PR `number` is open at `sha` and every rule still says `want`; else why not."""
    pr = am.gh(f"repos/{repo}/pulls/{number}") or {}
    if (pr.get("head") or {}).get("sha") != sha or pr.get("state") != "open":
        return "head moved or PR closed"
    action, why = decide(gather(repo, pr, main, now))
    return None if action == want else f"{action} ({why})"


def do_merge(repo: str, number: int, sha: str, now: datetime | None = None) -> str:
    """Merge exactly `sha`, and only if every rule still says merge. The attempt is
    recorded first, against this main, so a merge GitHub refuses again is not retried
    every tick: the next plan reports it."""
    main = main_sha()
    problem = _current(repo, number, sha, "merge", now, main)
    if problem:
        return f"not merging: {problem}"
    retried = f"{main}:retried"
    first_try = load_state(now)["merging"].get(sha) != retried
    record_head("merging", sha, main, now)
    try:
        result = am.merge(repo, number, sha, am.settings(am.ROOT / "config.yaml")["merge_method"])
    except BaseException:  # the tick's wall alarm fires inside the PUT
        if first_try:
            record_head("merging", sha, retried, now)
        raise
    if result.startswith("merge error (transient") and first_try:
        # A blip, not GitHub's answer: try once more on this main. The marker no longer
        # equals main, so the next tick merges; a second blip keeps the real marker.
        record_head("merging", sha, retried, now)
    return result


def do_reopen(repo: str, number: int, sha: str, now: datetime | None = None) -> str:
    """Close and reopen as the signed-in user, which fires the `pull_request` run a
    dispatched or bot-opened PR lacks. Only when the rules say reopen, once per head.
    The reopen is retried (and the close, if GitHub applied it before the call errored),
    and a PR that stays closed is reported loudly."""
    problem = _current(repo, number, sha, "reopen", now, main_sha())
    if problem:
        return f"not reopening: {problem}"
    try:
        am.gh(f"repos/{repo}/pulls/{number}", "-X", "PATCH", "-f", "state=closed")
    except subprocess.CalledProcessError:
        if (am.gh(f"repos/{repo}/pulls/{number}") or {}).get("state") != "closed":
            raise  # the close never happened: nothing to undo
    for attempt in range(3):
        try:
            am.gh(f"repos/{repo}/pulls/{number}", "-X", "PATCH", "-f", "state=open")
            record_head("reopened", sha, today(now), now)
            return "reopened"
        except subprocess.CalledProcessError:
            time.sleep(2 * (attempt + 1))
    message = f"LEFT CLOSED: PR #{number} was closed and could not be reopened; reopen it by hand"
    log(message, now)
    return message


def http_get(url: str) -> tuple[int, str]:
    if not url.startswith(SITE + "/") and url != SITE:
        raise ValueError("live-check only fetches the project's own site")
    try:
        with urllib.request.urlopen(url, timeout=20) as r:  # noqa: S310  (fixed https base)
            return r.status, r.read(4_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except OSError:
        return 0, ""


def pages_build_ok(repo: str, sha: str, tries: int = 24, pause: float = 10.0) -> bool:
    """The Pages build of `sha`: True once one run succeeded, False when every run has
    finished without one (a cancelled duplicate does not end the wait while another runs)."""
    for _ in range(tries):
        runs = (am.gh(f"repos/{repo}/actions/runs?head_sha={sha}") or {}).get("workflow_runs", [])
        builds = [r for r in runs if r.get("name") == RUN_NAME]
        if any(r.get("conclusion") == "success" for r in builds):
            return True
        if builds and all(r.get("status") == "completed" for r in builds):
            return False
        time.sleep(pause)
    return False


def live_check(repo: str, sha: str, date: str, tries: int = 24, pause: float = 10.0) -> list[str]:
    """Problems with the live site after the merge commit `sha` (empty = all good).
    The page's `generated` stamp must be the scan's date or newer (a later scan may have
    merged first): a 200 from a page rendered before the scan is not a deploy."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError("live-check needs the scan date as YYYY-MM-DD")
    problems = [] if pages_build_ok(repo, sha, tries, pause) else ["pages build did not succeed"]
    for path in PAGES:
        status, body = http_get(SITE + path)
        stamp = GENERATED.search(body)
        if status != 200:
            problems.append(f"{path} -> {status}")
        elif path == "/" and (stamp.group(1) if stamp else "") < date:
            problems.append(f"/ generated stamp is older than {date}")
        elif path == "/hot-incidents.md" and not (
            re.search(r"^## ", body, re.M) or EMPTY_INCIDENTS in body
        ):
            problems.append("/hot-incidents.md has neither an incident nor the empty notice")
    return problems


# ---------------------------------------------------------------- tick (unattended)


def automerge_owes(f: Facts, action: str) -> bool:
    """A waiting PR whose next step is automerge.yml's (judge, rebuild, update-branch,
    unblock or merge), not a running test."""
    return action == "wait" and (f.conflicts or f.behind or f.pytest == "success")


def dispatch_automerge(repo: str, now: datetime | None = None) -> str:
    """Start automerge.yml on main, as a person would from the Actions tab. At most
    DISPATCHES_PER_DAY a day, never while a run is queued or going, and not within
    DISPATCH_GAP_MIN minutes of the last one."""
    state = load_state(now)
    if state["dispatches"] >= DISPATCHES_PER_DAY:
        return f"not dispatching: {DISPATCHES_PER_DAY} automerge dispatches already today"
    runs = (am.gh(f"repos/{repo}/actions/workflows/{AUTOMERGE}/runs?per_page=5") or {}).get(
        "workflow_runs", []
    )
    clock = now or datetime.now(UTC)
    for r in runs:
        if r.get("status") != "completed":
            return "not dispatching: an automerge run is queued or running"
    if runs:
        try:
            made = datetime.fromisoformat(str(runs[0].get("created_at")).replace("Z", "+00:00"))
        except ValueError:
            return "not dispatching: cannot read when automerge last ran"
        if (clock - made).total_seconds() < DISPATCH_GAP_MIN * 60:
            return f"not dispatching: automerge ran less than {DISPATCH_GAP_MIN} minutes ago"
    am.gh(f"repos/{repo}/actions/workflows/{AUTOMERGE}/dispatches", "-X", "POST", "-f", "ref=main")
    state["dispatches"] += 1
    save_state(state)
    return "dispatched automerge.yml"


def report_once(
    f: Facts, action: str, why: str, now: datetime | None = None, emit=None
) -> str | None:
    """A line for a PR the tick cannot move, once per head and reason (hours and counts
    in the reason do not make it a new one). The head is marked reported only after
    `emit` (which logs the line) returned, so a failure can never lose a report."""
    key = action + ":" + re.sub(r"\d+", "#", why)
    if load_state(now)["reported"].get(f.sha) == key:
        return None
    detail = (
        why if action == "report" else f"{why}; the tick has no model, so a session must fix it"
    )
    line = f"{action.upper()} #{f.number} {f.sha[:8]}: {detail}"
    if emit:
        emit(line)
    record_head("reported", f.sha, key, now)
    return line


def merged_checks(repo: str, number: int) -> str:
    """After a merge: the Pages build of the merge commit and the live page. The page's
    stamp may be newer than the scan's date (a later scan merged first), never older."""
    pr = am.gh(f"repos/{repo}/pulls/{number}") or {}
    day = re.match(
        r"claude/scan-(\d{4}-\d{2}-\d{2})(?![0-9])", (pr.get("head") or {}).get("ref") or ""
    )
    sha = pr.get("merge_commit_sha") or ""
    if not day or not sha:
        return "live check skipped: no merge commit or scan date"
    problems = live_check(repo, sha, day.group(1))
    return "LIVE OK" if not problems else "LIVE PROBLEMS: " + "; ".join(problems)


def tick(repo: str, now: datetime | None = None) -> list[str]:
    """One unattended pass: reopen and merge exactly as the loop would, start automerge when
    it is the next actor, report what a person must look at. Every outcome is logged."""
    lines: list[str] = []

    def emit(line: str) -> None:  # logged as it happens: a later failure cannot lose it
        lines.append(line)
        log("tick " + line, now)

    if not merge_mode():
        return lines  # shadow (or an unreadable config) switches the whole tick off
    try:
        rows = plan(repo)
    except TICK_ERRORS as e:
        emit(f"error: could not plan: {type(e).__name__}: {str(e)[:120]}")
        return lines
    owed = False
    for f, action, why in rows:
        try:
            owed = _tick_one(repo, f, action, why, now, emit) or owed
        except TICK_ERRORS as e:
            emit(f"error #{f.number} {f.sha[:8]}: {type(e).__name__}: {str(e)[:120]}")
    if owed:
        try:
            result = dispatch_automerge(repo, now)
        except TICK_ERRORS as e:
            result = f"error: dispatch failed: {type(e).__name__}: {str(e)[:120]}"
        if result.startswith(("dispatched", "error")):
            emit(result)
    return lines


def merge_mode() -> bool:
    try:
        return am.settings(am.ROOT / "config.yaml")["mode"] == "merge"
    except (OSError, KeyError, ValueError):
        return False


def _tick_one(repo: str, f: Facts, action: str, why: str, now, emit) -> bool:
    """Act on one PR; True when automerge owes its next step."""
    tag = f"#{f.number} {f.sha[:8]}"
    if action == "reopen":
        emit(f"reopen {tag}: {do_reopen(repo, f.number, f.sha, now)}")
    elif action == "merge":
        result = do_merge(repo, f.number, f.sha, now)
        emit(f"merge {tag}: {result}")
        if result.startswith("merged"):
            emit(f"live-check #{f.number}: {merged_checks(repo, f.number)}")
    elif action in ("report", "fix"):
        report_once(f, action, why, now, emit)
    return automerge_owes(f, action)


# ---------------------------------------------------------------- CLI


def cmd_plan(repo: str) -> int:
    rows = plan(repo)
    if not rows:
        print("no open scan PRs")
    for f, action, why in rows:
        print(f"#{f.number} {f.sha[:8]} {action.upper():6} {why}")
    print("ROUND " + fingerprint([(f.number, f.sha, a) for f, a, _ in rows]))
    return 0


def cmd_round(repo: str) -> int:
    rows = plan(repo)
    if note_round([(f.number, f.sha, a) for f, a, _ in rows]):
        print("STOP: two rounds in a row with nothing left for the keeper to do")
        for f, action, why in rows:  # whatever is still open goes to Rohan
            print(f"STILL OPEN #{f.number} {f.sha[:8]} {action.upper()} {why}")
        return STOP_EXIT
    print("CONTINUE")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=REPO)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("tick")
    sub.add_parser("round")
    sub.add_parser("fix-attempt")
    for name in ("merge", "reopen"):
        p = sub.add_parser(name)
        p.add_argument("number", type=int)
        p.add_argument("sha")
    fo = sub.add_parser("fix-opened")
    fo.add_argument("sha")
    fo.add_argument("number", type=int)
    lc = sub.add_parser("live-check")
    lc.add_argument("sha")
    lc.add_argument("date")
    lg = sub.add_parser("log")
    lg.add_argument("text", nargs="+")
    a = ap.parse_args(argv)
    try:
        return _run(a)
    except (subprocess.CalledProcessError, RuntimeError, ValueError) as e:
        print(f"error: {type(e).__name__}: {str(e)[:200]}", file=sys.stderr)
        return 2


def _run_tick(repo: str) -> int:
    """The unattended pass under a wall alarm: one hung call would otherwise stop every
    later tick (launchd skips an interval while the job runs). am.gh and am.git have their
    own per-call timeouts (GH_TIMEOUT, GIT_TIMEOUT); this bounds the whole pass. The alarm
    raises inside the blocked call; subprocess.run kills its child."""
    import signal

    def hung(signum, frame):
        signal.alarm(60)  # whatever hangs next is bounded too
        raise TimeoutError(f"tick still running after {TICK_SECONDS}s")

    signal.signal(signal.SIGALRM, hung)
    signal.alarm(TICK_SECONDS)
    try:
        lines = tick(repo)
    except TICK_ERRORS as e:
        lines = [f"error: {type(e).__name__}: {str(e)[:120]}"]
        log("tick " + lines[0])
    finally:
        signal.alarm(0)
    for line in lines:
        print(line)
    return 0


def _run(a: argparse.Namespace) -> int:
    if a.cmd == "plan":
        return cmd_plan(a.repo)
    if a.cmd == "round":
        return cmd_round(a.repo)
    if a.cmd == "tick":
        return _run_tick(a.repo)
    if a.cmd == "fix-attempt":
        ok = take_fix_attempt()
        print("ok" if ok else f"no fix attempts left today ({FIXES_PER_DAY} used)")
        return 0 if ok else 1
    if a.cmd == "fix-opened":
        record_head("fixing", a.sha, a.number)
        print("recorded")
        return 0
    if a.cmd in ("merge", "reopen"):
        result = (do_merge if a.cmd == "merge" else do_reopen)(a.repo, a.number, a.sha)
        print(result)
        return 0 if result.startswith(("merged", "reopened")) else 1
    if a.cmd == "live-check":
        problems = live_check(a.repo, a.sha, a.date)
        print("LIVE OK" if not problems else "LIVE PROBLEMS: " + "; ".join(problems))
        return 0 if not problems else 1
    log(" ".join(a.text))
    return 0


if __name__ == "__main__":
    sys.exit(main())

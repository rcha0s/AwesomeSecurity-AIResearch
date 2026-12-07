#!/usr/bin/env python3
"""
scan_keeper.py — the hands of the scan-keeper loop (.claude/skills/scan-keeper).

The loop looks at the open `claude/scan-*` PRs after the daily scan and does the one
safe thing for each. All the rules live here, in code with tests; the skill only
runs these commands and does the part that needs a model (fixing a failing PR).

  plan        one line per scan PR: the action and why (wait, reopen, merge, fix, report)
  round       the loop's brake: exit 3 (STOP) after two rounds with nothing new
  merge N S   merge PR N at head S, only if the rules still say merge
  reopen N S  close and reopen PR N so its `pull_request` run fires (the documented
              workaround for a PR whose pytest check never ran)
  fix-attempt count a fix attempt; exit 1 once today's budget (3) is spent
  live-check SHA DATE   wait for the Pages build of the merge commit, fetch the site and
              require the page's `generated` stamp to equal the scan date
  log TEXT    append a line to STATE.md

It never merges a PR the auto-merge gate refused: the gate holds the checks that exist
to force a human look (claim changes, editorial demotions, readability holds, history),
and a pytest-green PR is not one that passed them. The only PR it merges is one the gate
passed and GitHub then refused to merge (`merge FAILED`, `unblock request FAILED`).
A fix goes to a branch and a PR for review; nothing here pushes to main, and the keeper
never merges its own fix.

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
GENERATED = re.compile(r'"generated"\s*:\s*"(\d{4}-\d{2}-\d{2})"')
RUN_NAME = "pages build and deployment"


@dataclass(frozen=True)
class Facts:
    number: int
    sha: str
    age_h: float
    guard_ok: bool
    guard_reasons: tuple[str, ...]
    refused: tuple[str, ...]  # the gate's own refusal lines for this exact head
    gate_stalled: bool  # the gate passed it and GitHub refused the merge
    pytest: str  # success | failure | pending | missing
    conflicts: bool
    behind: bool
    reopened: bool  # this head was already closed and reopened by the keeper
    fixes_left: int


def decide(f: Facts) -> tuple[str, str]:
    """(action, reason). Fails closed: any doubt is a report to a human."""
    if not f.guard_ok:
        return "report", "not a plain scan PR: " + "; ".join(f.guard_reasons[:3])
    if f.refused:
        return "report", f"the gate refused this head ({refusal_reason(f.refused)})"
    if f.conflicts:
        if f.age_h >= STUCK_HOURS:
            return "report", "conflicts with main and automerge has not rebuilt it"
        return "wait", "conflicts with main; automerge rebuilds it"
    if f.pytest == "failure":
        if f.fixes_left > 0:
            return "fix", "pytest failed on this head"
        return "report", "pytest failed and today's fix attempts are spent"
    if f.pytest == "missing":
        if f.reopened:
            return "report", "pytest never ran, even after a close and reopen"
        return "reopen", "pytest never ran on this head"
    if f.pytest == "pending":
        return "wait", "pytest is running"
    return _after_green(f)


def refusal_reason(lines: tuple[str, ...]) -> str:
    """The reason lines of a gate refusal comment, without its marker, header or log link."""
    skip = ("<!--", "**Auto-merge gate**", "Evaluated head", "job log:", "```")
    keep = [x for x in lines if x and not x.startswith(skip)]
    return "; ".join(keep)[:200] or "see the PR comment"


def _after_green(f: Facts) -> tuple[str, str]:
    if f.gate_stalled and not f.behind:
        return "merge", "the gate passed this head and GitHub refused the merge"
    if f.behind:
        return "wait", "behind main; automerge updates the branch"
    if f.age_h >= UNJUDGED_HOURS:
        return "report", f"green for {f.age_h:.0f}h and the gate never judged this head"
    return "wait", "green; waiting for the next automerge run"


# ---------------------------------------------------------------- state


def keeper_dir() -> Path:
    return Path(
        os.environ.get("KEEPER_DIR") or Path.home() / ".local/share/awesomesec-runner/keeper"
    )


def today(now: datetime | None = None) -> str:
    return (now or datetime.now().astimezone()).strftime("%Y-%m-%d")


def load_state(now: datetime | None = None) -> dict:
    """The day's counters; a new day starts clean (reopened heads are kept, they are per head)."""
    try:
        state = json.loads((keeper_dir() / "keeper.json").read_text())
    except (OSError, ValueError):
        state = {}
    if not isinstance(state, dict):
        state = {}
    reopened = state.get("reopened") if isinstance(state.get("reopened"), dict) else {}
    if state.get("day") != today(now):
        state = {"day": today(now), "fix_attempts": 0, "fingerprint": "", "quiet": 0}
    state["reopened"] = reopened
    return state


def save_state(state: dict) -> None:
    d = keeper_dir()
    d.mkdir(parents=True, exist_ok=True)
    tmp = d / "keeper.json.tmp"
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
    """Record this round; True when two rounds in a row found nothing new (STOP)."""
    state = load_state(now)
    fp = fingerprint(rows)
    state["quiet"] = state.get("quiet", 0) + 1 if fp == state.get("fingerprint") else 0
    state["fingerprint"] = fp
    save_state(state)
    return state["quiet"] >= QUIET_ROUNDS_TO_STOP


def take_fix_attempt(now: datetime | None = None) -> bool:
    state = load_state(now)
    if state["fix_attempts"] >= FIXES_PER_DAY:
        return False
    state["fix_attempts"] += 1
    save_state(state)
    return True


# ---------------------------------------------------------------- GitHub


def pytest_state(repo: str, sha: str) -> str:
    runs = am.gh(f"repos/{repo}/commits/{sha}/check-runs?check_name=pytest&per_page=100") or {}
    mine = [
        r for r in runs.get("check_runs", []) if (r.get("app") or {}).get("id") == am.PYTEST_APP_ID
    ]
    if not mine:
        return "missing"
    if any(r.get("conclusion") == "success" for r in mine):
        return "success"
    if any(r.get("status") != "completed" for r in mine):
        return "pending"
    return "failure"


def gate_lines(repo: str, number: int, sha: str) -> tuple[tuple[str, ...], bool]:
    """(refusal lines, stalled) from the gate's own comments on this exact head."""
    lines = am.refusals(repo, number, sha)
    refused = any("): refused" in line for line in lines)
    stalled = any("): merge FAILED" in line or "unblock request FAILED" in line for line in lines)
    return (tuple(sorted(lines)) if refused else ()), stalled and not refused


def gather(repo: str, pr: dict, main_sha: str, now: datetime | None = None) -> Facts:
    number, sha = pr["number"], pr["head"]["sha"]
    verdict = am.judge(repo, number, sha, main_sha)
    refused, stalled = gate_lines(repo, number, sha)
    created = datetime.fromisoformat(pr["created_at"].replace("Z", "+00:00"))
    age = ((now or datetime.now(UTC)) - created).total_seconds() / 3600
    state = load_state(now)
    return Facts(
        number=number,
        sha=sha,
        age_h=age,
        guard_ok=verdict.ok,
        guard_reasons=tuple(verdict.reasons),
        refused=refused,
        gate_stalled=stalled,
        pytest=pytest_state(repo, sha),
        conflicts=am.conflicts_with_main(repo, number),
        behind=am.behind_main(repo, sha),
        reopened=sha in state["reopened"],
        fixes_left=FIXES_PER_DAY - state["fix_attempts"],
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


def do_merge(repo: str, number: int, sha: str, now: datetime | None = None) -> str:
    """Merge exactly `sha`, and only if every rule still says merge."""
    pr = am.gh(f"repos/{repo}/pulls/{number}") or {}
    if (pr.get("head") or {}).get("sha") != sha:
        return "head moved; not merging"
    action, why = decide(gather(repo, pr, main_sha(), now))
    if action != "merge":
        return f"not merging: {action} ({why})"
    return am.merge(repo, number, sha, am.settings(am.ROOT / "config.yaml")["merge_method"])


def do_reopen(repo: str, number: int, sha: str, now: datetime | None = None) -> str:
    """Close and reopen as the signed-in user: that fires the `pull_request` run a
    bot-opened PR never gets. Once per head."""
    state = load_state(now)
    if sha in state["reopened"]:
        return "already reopened for this head"
    pr = am.gh(f"repos/{repo}/pulls/{number}") or {}
    if (pr.get("head") or {}).get("sha") != sha or pr.get("state") != "open":
        return "head moved or PR closed; not reopening"
    state["reopened"][sha] = today(now)
    save_state(state)
    for new in ("closed", "open"):
        am.gh(f"repos/{repo}/pulls/{number}", "-X", "PATCH", "-f", f"state={new}")
    return "reopened"


def http_get(url: str) -> tuple[int, str]:
    if not url.startswith(SITE):
        raise ValueError("live-check only fetches the project's own site")
    try:
        with urllib.request.urlopen(url, timeout=20) as r:  # noqa: S310  (fixed https base)
            return r.status, r.read(4_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except OSError:
        return 0, ""


def pages_build_ok(repo: str, sha: str, tries: int = 24, pause: float = 10.0) -> bool:
    for _ in range(tries):
        runs = (am.gh(f"repos/{repo}/actions/runs?head_sha={sha}") or {}).get("workflow_runs", [])
        done = [r for r in runs if r.get("name") == RUN_NAME and r.get("status") == "completed"]
        if done:
            return any(r.get("conclusion") == "success" for r in done)
        time.sleep(pause)
    return False


def live_check(repo: str, sha: str, date: str, tries: int = 24, pause: float = 10.0) -> list[str]:
    """Problems with the live site after the merge commit `sha` (empty = all good).
    The page's `generated` stamp must be the scan's date: a 200 from a stale page
    is not a deploy."""
    problems = [] if pages_build_ok(repo, sha, tries, pause) else ["pages build did not succeed"]
    for path in PAGES:
        status, body = http_get(SITE + path)
        stamp = GENERATED.search(body)
        if status != 200:
            problems.append(f"{path} -> {status}")
        elif path == "/" and (stamp.group(1) if stamp else "") != date:
            problems.append(f"/ generated stamp is not {date}")
        elif path == "/hot-incidents.md" and not re.search(r"^## ", body, re.M):
            problems.append("/hot-incidents.md has no incidents")
    return problems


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
    rows = [(f.number, f.sha, a) for f, a, _ in plan(repo)]
    if note_round(rows):
        print("STOP: two rounds in a row found nothing new")
        return STOP_EXIT
    print("CONTINUE")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--repo", default=REPO)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    sub.add_parser("round")
    sub.add_parser("fix-attempt")
    for name in ("merge", "reopen"):
        p = sub.add_parser(name)
        p.add_argument("number", type=int)
        p.add_argument("sha")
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


def _run(a: argparse.Namespace) -> int:
    if a.cmd == "plan":
        return cmd_plan(a.repo)
    if a.cmd == "round":
        return cmd_round(a.repo)
    if a.cmd == "fix-attempt":
        ok = take_fix_attempt()
        print("ok" if ok else f"no fix attempts left today ({FIXES_PER_DAY} used)")
        return 0 if ok else 1
    if a.cmd in ("merge", "reopen"):
        fn = do_merge if a.cmd == "merge" else do_reopen
        result = fn(a.repo, a.number, a.sha)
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

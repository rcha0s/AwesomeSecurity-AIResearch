---
name: scan-keeper
description: One tick of the scan-keeper loop. After the daily scan opens its PR, look at every open claude/scan-* PR and do the one safe thing for each (wait, reopen so pytest runs, merge a head the gate passed, fix a failing one on a branch, or report). Run it under /loop. Use when the user says "run the scan keeper", or a scan PR is sitting open.
---

# scan-keeper

A scan PR can sit open for hours: pytest never ran, a test failed, or the auto-merge gate
refused it. This skill is one tick of the loop that unsticks it. **The rules are code**
(`scripts/scan_keeper.py`, tested in `tests/test_scan_keeper.py`); you run its commands and
do the one thing that needs a model, a fix. Read AGENTS.md "Scan keeper" first time.

Run it with the runner's Python (`~/.local/share/awesomesec-runner/.venv/bin/python`) from a
checkout of main (`~/Desktop/Projects/AwesomeSecurity-AIResearch`, `git pull --ff-only` first).
Below, `keeper` means `python scripts/scan_keeper.py`.

## A tick

1. `keeper round`. Exit **3 = STOP**: two rounds in a row found nothing new. End the loop
   (`ScheduleWakeup` with `stop: true`), write the closing summary, stop here.
2. `keeper plan`: one line per open scan PR, `#N sha ACTION reason`. Do each:
   - **WAIT**: nothing. CI is running, the branch is being updated, or automerge has not
     run yet (every 30 minutes).
   - **REOPEN**: `keeper reopen N SHA`. Pytest never ran on that head (a PR opened with
     `GITHUB_TOKEN` fires no `pull_request` run; closing and reopening it as Rohan does).
     Once per head.
   - **MERGE**: `keeper merge N SHA`. It re-checks every rule and pins the merge to SHA. It
     only ever says merge for a head the auto-merge gate *passed* and GitHub then refused to
     merge. After a merge, `keeper live-check MERGE_SHA SCAN_DATE` (the merge commit from
     `gh pr view N --json mergeCommit`; the scan's UTC date, the page's `generated` stamp
     must equal it). Anything it reports is fixed before the work is called done.
   - **FIX**: a failing pytest on the scan PR's head. `keeper fix-attempt` first (exit 1 =
     today's 3 attempts are spent: report instead). Then work in a **worktree** off
     `origin/main`: reproduce the failing test, find the cause, fix the cause (not the test),
     run the touched tests, follow AGENTS.md "PR requirements" (branch, ISA line, AI review;
     Opus for anything under `scripts/merge_*`, `automerge*`, `content_checks`, `.github/`).
     Open a PR. **Never merge your own fix and never push to main**; say in the report that
     the fix PR needs Rohan's merge.
   - **REPORT**: leave the PR alone and tell Rohan the reason in one line. This is every
     gate refusal (claim changes, editorial demotions, readability holds, history), any PR
     that is not a plain scan PR (a hold label, a non-content path), and anything the
     keeper could not decide. A gate refusal is information, not a fault to override: the
     checks behind it exist to force a human look.
3. `keeper log "<action> #N <what happened>"` for every non-WAIT action, so STATE.md says
   what the loop did. After a week STATE.md shows which failure keeps sticking scans:
   `~/.local/share/awesomesec-runner/keeper/STATE.md` (outside the repo on purpose: a daily
   write to main would itself need a PR).
4. Schedule the next tick (`ScheduleWakeup`, 1200 to 1800 s while anything is WAIT or open).

## Leave alone

Only scan PRs. Issues other than the watchdog's are not yours: `hot-incident` issues are
information, `enhancement` issues are design calls. The watchdog's `Daily scan failing`
issues are closed by `scripts/scan_recovered.sh` when the next scan opens its PR; do not
close them here. PRs #157, #160, #186 and any non-scan PR are not touched.

## Start and stop

Start the loop once the day's scan PR exists: weekdays about 10:00 PT, Sundays about 12:45
PT (the weekly research passes run before `post`). `/loop` runs only while this session and
the Mac are alive; it is not a scheduled job. A durable version would be a launchd job
running `keeper plan` and paging Rohan on REPORT, with the model only for FIX.

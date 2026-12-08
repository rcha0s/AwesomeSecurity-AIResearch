#!/usr/bin/env bash
# run_scan_local.sh - The Mac fallback runner for /daily-scan (launchd calls it).
#
# The wrapper, not the model, runs every phase that guards spend or publishes:
# check -> pre (reserve + ingest) -> a `claude -p` session running the
# daily-scan skill in wrapped mode (analysis only) -> actual (measured cost,
# recorded before post so the PR shows it) -> post (render + PR). The model can't skip,
# re-run or fake any of them, and the measured cost is recorded on every
# outcome because the wrapper itself made the reservation. A session that
# merged nothing (post's analysis-empty) gets one same-day retry in a fresh
# worktree, only when the ledger allows it (budget.py retry_allowed).
#
# Containment: this runs as Rohan on his Mac over attacker-controlled text.
#   - dontAsk mode: only allowlisted tools run, everything else is denied.
#     (acceptEdits would approve edits anywhere in the repo, e.g. .venv.)
#   - Edits only under data/, never data/_scan*, data/_raw/ (fetch_raw.py is its
#     only writer, so quotes ground against fetched text) or candidates.json; file reads
#     only inside the repo; Bash only the named analysis scripts; no curl, git,
#     gh, WebFetch or WebSearch. fetch_raw.py fetches URLs from pre's snapshot.
#   - data/claims.json only through add_claim.py (list/new/evidence/validate),
#     never Edit: the CLI appends evidence at the end, which is all the merge
#     gate lets a scan do to an existing claim. A hand edit put new evidence
#     first in five claims and the gate refused the PR (2026-10-24, #107).
#   - No outside settings or tools: --setting-sources local keeps the user's
#     and the repo's broad allow rules out, and every MCP server and connector
#     is off (--strict-mcp-config with none, plus a deny on mcp__*). Without the
#     project source the skill isn't auto-loaded, so its text goes in through
#     --append-system-prompt-file.
#   - SCAN_LOCKED=1 in the session's environment: every script may fetch only
#     a staged candidate's own URL (common.check_scan_lock), and model-written
#     raw_path values can't point outside data/_raw/ (common.raw_file). The
#     model can't clear it: a Bash command prefixed with an env assignment no
#     longer matches its allow rules.
#   - --max-budget-usd (the reservation x budget.session_cap_fraction, since
#     spend can overshoot the cap) and --max-turns (limits.max_turns), both
#     read from origin/main's config by `run_scan.sh session-limits`.
# Never --dangerously-skip-permissions. If a needed tool is denied, add it to
# ALLOWED_TOOLS deliberately.
#
# Subscription billing: ANTHROPIC_API_KEY / ANTHROPIC_AUTH_TOKEN are unset so
# `claude` never falls back to API-key billing.
set -Eeuo pipefail
cd "$(dirname "$0")/.."
REPO="$PWD"
# The X list collector job writes its 48h store in the clone; the scan worktree is
# fresh every run, so point ingest_x_list.py at the clone's copy.
export X_LIST_SEEN="$REPO/data/_x_list_seen.json"
export SCAN_RUNNER=local
export SCAN_RUN_ID="local-$(date -u +%Y%m%dT%H%M%SZ)-$$"
# A backfill chunk (scripts/backfill.sh sets SCAN_BACKFILL_FROM/TO; see
# run_scan.sh): its own run id prefix and its own worktree, so it can run
# beside the daily job, and no same-day retry (backfill.max_runs bounds tries).
BACKFILL=""
if [[ -n "${SCAN_BACKFILL_FROM:-}${SCAN_BACKFILL_TO:-}" ]]; then
  BACKFILL="${SCAN_BACKFILL_FROM:-}..${SCAN_BACKFILL_TO:-}"
  SCAN_RUN_ID="local-backfill-${SCAN_BACKFILL_FROM//-/}-${SCAN_BACKFILL_TO//-/}-${SCAN_RUN_ID#local-}"
  SCAN_WORKTREE="${SCAN_WORKTREE:-$HOME/.local/share/awesomesec-backfill-worktree}"
fi
# Appended, not prepended: launchd starts with a bare PATH, and a caller's own
# PATH (tests use fake gh/claude) must win.
export PATH="$REPO/.venv/bin:$PATH:/opt/homebrew/bin:/usr/local/bin:$HOME/.local/bin"
export PYTHON="${PYTHON:-$REPO/.venv/bin/python}"
CLAUDE="${CLAUDE_BIN:-claude}" # tests point this at a fake
# The scan runs in its own worktree, reset to origin/main every run: a failed
# run can't leave a dirty tree behind, and Rohan's checkout is never touched.
WT="${SCAN_WORKTREE:-$HOME/.local/share/awesomesec-worktree}"
SCAN_DIR="$REPO" # where `fail` finds run_scan.sh; the worktree once it's ready
OUT="$(mktemp)"
# Outside the worktree, which every run cleans: the log an alert points to
# survives, and the model session (confined to the worktree) can't read it.
export SCAN_LOG="$REPO/data/_scan.log"
# Gemini's shadow verdicts, one line each, kept across runs (cross_review.py).
export CROSS_REVIEW_LOG="$REPO/data/_cross_review.jsonl"
LOG="$SCAN_LOG"
trap 'rm -f "$OUT" "$OUT.result"' EXIT
# launchd ticks hourly (install_launchd.sh) so a missed or killed scan catches up
# on the next wake. Before the scheduled time a tick does nothing; after it, the
# budget guard decides (one catch-up a day, inside budget.catchup_monthly_usd).
# The budget day is the UTC date, so a tick also waits while the local date is
# behind it: after 16:00 Pacific the UTC day is already tomorrow, and a tick there
# would start tomorrow's first run hours early.
NOT_BEFORE="${SCAN_NOT_BEFORE:-}"
if [[ -z "$BACKFILL" && -n "$NOT_BEFORE" ]]; then
  [[ "$NOT_BEFORE" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]] || exit 0
  [[ "$(date +%H%M)" < "${NOT_BEFORE/:/}" ]] && exit 0
  [[ "$(date +%F)" == "$(date -u +%F)" ]] || exit 0
fi
# The day's second scan (config.yaml budget.daily_runs: 2). From SCAN_SLOT2_NOT_BEFORE
# (local HH:MM, set by install_launchd.sh SLOT2=HH:MM) a tick whose first-scan guard says
# skip asks the guard about slot 2, and the guard decides: slot 1 finished and its PR
# merged, slot 2 not finished, the local date still the UTC budget day. Without the
# variable, or with a malformed one, no tick ever asks. SCAN_SLOT=2 by hand runs slot 2
# directly (the guard still decides). The weekly digest, learn list and research pass
# belong to slot 1 only.
export SCAN_SLOT="${SCAN_SLOT:-1}"
[[ "$SCAN_SLOT" == 1 || "$SCAN_SLOT" == 2 ]] || {
  echo "run_scan_local: SCAN_SLOT must be 1 or 2" >&2
  exit 1
}
if [[ -n "$BACKFILL" && "$SCAN_SLOT" == 2 ]]; then
  echo "run_scan_local: a backfill chunk is never the second daily scan" >&2
  exit 1
fi
SLOT2_NOT_BEFORE="${SCAN_SLOT2_NOT_BEFORE:-}"

# True once the slot 2 time has come today (a malformed time never comes).
slot2_due() {
  [[ "$SLOT2_NOT_BEFORE" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]] || return 1
  ! [[ "$(date +%H%M)" < "${SLOT2_NOT_BEFORE/:/}" ]]
}
RUN_STARTED="" # set once the guard says go: only then is a kill worth an alert

# TOOLS, ALLOWED_TOOLS, SETTINGS and contained_claude: one lockdown, shared
# with the weekly golden-set run (run_golden_local.sh).
source scripts/scan_containment.sh

fail() {
  echo "[local] $1" | tee -a "$LOG"
  "$SCAN_DIR/scripts/run_scan.sh" fail "$1"
  exit 1
}

# A scan killed mid-run (a launchd reload, a logout) raises the alert too: the
# 11-06 scan died in aggregate with no alert and nobody knew for a day.
on_signal() {
  trap - TERM INT HUP
  [[ -n "$RUN_STARTED" ]] || exit 1 # a no-op tick, not a scan
  echo "[local] killed by SIG$1 mid-run" | tee -a "$LOG"
  "$SCAN_DIR/scripts/run_scan.sh" fail "local-killed" || true
  exit 1
}
trap 'on_signal TERM' TERM
trap 'on_signal INT' INT
trap 'on_signal HUP' HUP

# The session's final message (`result` in claude's JSON) goes to the scan
# log, scrubbed of secret-shaped text, so the next diagnosis is one grep for
# "session result". It never goes to a PR body or an alert.
log_session_result() {
  local text="$OUT.result"
  "$PYTHON" -c 'import json,sys
r = json.load(open(sys.argv[1]))
print("[local] session result (subtype=%s, turns=%s):" % (r.get("subtype"), r.get("num_turns")))
print(r.get("result") or "(no result text)")' "$OUT" >"$text" 2>/dev/null ||
    echo "[local] session result: unreadable claude output" >"$text"
  "$PYTHON" scripts/scrub.py "$text" "[local] session result withheld" >>"$LOG" 2>&1 || true
  rm -f "$text"
}

reset_worktree() {
  git -C "$REPO" fetch -q origin main || return 1
  if [[ ! -e "$WT/.git" ]]; then
    # A worktree deleted from disk stays registered and blocks `worktree add`.
    git -C "$REPO" worktree prune || return 1
    mkdir -p "$(dirname "$WT")" || return 1
    git -C "$REPO" worktree add -q --detach "$WT" origin/main || return 1
  fi
  git -C "$WT" checkout -q -f --detach origin/main || return 1
  git -C "$WT" clean -ffdxq || return 1
}

# A fresh worktree at origin/main; the scan's cwd from here on.
enter_worktree() {
  reset_worktree || fail "local-worktree"
  cd "$WT"
  SCAN_DIR="$WT"
  mkdir -p data
}

# The session's measured cost on the ledger (an `actual` row replaces the
# reservation). Returns 1 only when a readable cost could not be recorded.
record_actual() {
  local cost="$1" stories="$2" outcome="${3:-}" news="${NEWS_BRIEFS:-0}"
  if [[ -z "$cost" ]]; then
    echo "[local] no total_cost_usd in claude output; the reservation stands" | tee -a "$LOG"
    return 0
  fi
  scripts/run_scan.sh actual "$SCAN_RUN_ID" "$stories" "$cost" "$outcome" "$news"
}

# Once a week (config.yaml focus.digest_weekday), write docs/digest.md before post
# so the scan PR carries it, and keep the one-line message for digest_notify.
# Soft: a digest failure never fails the scan.
DIGEST_MSG=""
weekly_digest() {
  DIGEST_MSG=""
  [[ "${SCAN_SLOT:-1}" == 1 ]] || return 0 # slot 1's job; --due is weekday-based, fires twice
  "$PYTHON" scripts/weekly_digest.py --due >/dev/null 2>&1 || return 0
  DIGEST_MSG="$("$PYTHON" scripts/weekly_digest.py 2>>"$LOG" | tail -n 1)" ||
    echo "[local] weekly digest failed (ignored)" | tee -a "$LOG"
  return 0
}

# Once a week (config.yaml learning.weekly.weekday) write docs/learn-weekly.md and the
# state data/learning_weekly.json before post, so the scan PR carries them (ISA F13). On
# the list's day it first runs the weekly research pass (scripts/run_weekly_research.sh: one
# contained, capped Sonnet session whose findings code re-checks against their own pages),
# then builds the list, whose gap sweep (arXiv, Hacker News, Google News, two roundups) is
# hard-capped at 150 s of new requests; its one-line message joins the digest's. Never for a
# backfill chunk (its PR would collide with the day's scan on the same files), and never in
# the day's second scan (no second paid research pass; slot 1 owns the weekly files).
# Soft: a failure here never fails the scan.
weekly_learn() {
  [[ -z "$BACKFILL" && "${SCAN_SLOT:-1}" == 1 ]] || return 0
  local due_rc=0
  "$PYTHON" scripts/weekly_learn.py --due >/dev/null 2>>"$LOG" || due_rc=$?
  [[ "$due_rc" == 0 ]] || {
    # 1 = not the weekday. Anything else is a crash: say so instead of staying silent.
    [[ "$due_rc" == 1 ]] || echo "[local] weekly learn --due crashed (rc $due_rc; ignored)" | tee -a "$LOG"
    return 0
  }
  bash scripts/run_weekly_research.sh || echo "[local] weekly research failed (ignored)" | tee -a "$LOG"
  local msg
  msg="$("$PYTHON" scripts/weekly_learn.py 2>>"$LOG" | tail -n 1)" || {
    echo "[local] weekly learn list failed (ignored)" | tee -a "$LOG"
    return 0
  }
  DIGEST_MSG="${DIGEST_MSG:+$DIGEST_MSG }$msg"
  return 0
}

# launchd passes no environment, so when DIGEST_NOTIFY_URL is unset take it from
# ~/.config/awesomesec/env: the first `DIGEST_NOTIFY_URL=value` line (optional matching
# quotes), an http(s) URL only. The file is read as text, never sourced or evaluated,
# and no other key in it is used. The variable stays unexported (not in any child env).
read_notify_url() {
  [[ -z "${DIGEST_NOTIFY_URL:-}" ]] || return 0
  local file="$HOME/.config/awesomesec/env" line value
  [[ -f "$file" && -r "$file" ]] || return 0
  while IFS= read -r line || [[ -n "$line" ]]; do
    line="${line%$'\r'}"
    [[ "$line" == DIGEST_NOTIFY_URL=* ]] || continue
    value="${line#DIGEST_NOTIFY_URL=}"
    if [[ "$value" == \"*\" || "$value" == \'*\' ]]; then value="${value:1:${#value}-2}"; fi
    [[ "$value" =~ ^https?://[^[:space:]]+$ ]] && DIGEST_NOTIFY_URL="$value"
    return 0
  done <"$file"
  return 0
}

# After the PR is open: POST {"message": ...} to $DIGEST_NOTIFY_URL, only when
# that is set (no URL is stored in the repo; it may carry a token, so it is
# never logged). curl gets an argument array and a short timeout; failure is soft.
digest_notify() {
  [[ -n "$DIGEST_MSG" ]] || return 0
  read_notify_url
  [[ -n "${DIGEST_NOTIFY_URL:-}" ]] || return 0
  local body
  body="$("$PYTHON" -c 'import json,sys;print(json.dumps({"message": sys.argv[1]}))' "$DIGEST_MSG")" ||
    return 0
  local args=(-sS -o /dev/null --max-time 10 -X POST -H "Content-Type: application/json"
    --data "$body" --url "$DIGEST_NOTIFY_URL")
  curl "${args[@]}" >/dev/null 2>&1 || echo "[local] digest notify failed (ignored)" | tee -a "$LOG"
  return 0
}

# One attempt: check -> pre -> session -> actual -> post. Returns 0 when a PR
# was opened (or there was nothing to change), 3 when the budget guard skipped,
# and 4 when post failed the run as analysis-empty (it raised the alert). Any
# other failure exits here. Called from `||`, so errexit is off inside: every
# step checks its own status.
attempt() {
  local rc=0 limits cap_usd max_turns claude_rc=0 post_rc=0 cost stories outcome="" actual_ok=1 work_rc=0
  local subtype finished=0 capped=0
  scripts/run_scan.sh check >/dev/null || rc=$?
  if [[ "$rc" == 3 ]]; then
    if [[ -n "$BACKFILL" ]]; then
      echo "[local] budget guard says skip backfill $BACKFILL (its budget: line says why)" |
        tee -a "$LOG"
    else
      echo "[local] budget guard says skip (a scan finished today, no cap, or no budget left)" |
        tee -a "$LOG"
    fi
    return 3
  fi
  [[ "$rc" == 0 ]] || fail "local-budget-check"
  RUN_STARTED=1
  limits="$(scripts/run_scan.sh session-limits)" || fail "local-session-limits"
  cap_usd="${limits% *}"
  max_turns="${limits#* }"

  # Reddit API credentials (the optional ingest_reddit.py lane) come from the macOS
  # Keychain and reach `pre` alone: never exported wrapper-wide, never echoed. A missing
  # item or no `security` leaves them empty and the lane skips itself.
  reddit_id="" reddit_secret=""
  if command -v security >/dev/null 2>&1; then
    reddit_id="$(security find-generic-password -s awesomesec-reddit -a client_id -w 2>/dev/null)" || reddit_id=""
    reddit_secret="$(security find-generic-password -s awesomesec-reddit -a client_secret -w 2>/dev/null)" || reddit_secret=""
  fi
  [[ -n "$reddit_id" && -n "$reddit_secret" ]] || { reddit_id=""; reddit_secret=""; }
  REDDIT_CLIENT_ID="$reddit_id" REDDIT_CLIENT_SECRET="$reddit_secret" \
    scripts/run_scan.sh pre || exit 1   # pre raises its own alert
  unset reddit_id reddit_secret
  [[ -f data/_scan_skip ]] && return 3 # raced: the guard refused at pre time

  contained_claude \
    "Run the daily scan in wrapped mode, following the daily-scan instructions appended to your system prompt." \
    .claude/skills/daily-scan/SKILL.md "$cap_usd" "$max_turns" >"$OUT" || claude_rc=$?
  log_session_result

  # Record what the session really cost BEFORE post, so post's history row and
  # PR body show the measured charge (the gate checks it against this ledger
  # row). Without a readable cost, the reservation pre made stays the charge.
  cost="$("$PYTHON" -c 'import json,sys;print(json.load(open(sys.argv[1])).get("total_cost_usd",""))' "$OUT" 2>/dev/null || true)"
  # A session stopped by --max-budget-usd or --max-turns still merged what it
  # finished: post ships that partial run (and fails it analysis-empty if
  # nothing merged) instead of losing the whole day. Any other failure doesn't.
  subtype="$("$PYTHON" -c 'import json,sys;print(json.load(open(sys.argv[1])).get("subtype",""))' "$OUT" 2>/dev/null || true)"
  if [[ "$claude_rc" == 0 ]]; then
    finished=1
  elif [[ "$subtype" == error_max_budget_usd || "$subtype" == error_max_turns ]]; then
    finished=1 capped=1
    echo "[local] session stopped by its cap ($subtype); posting what it merged" | tee -a "$LOG"
  fi
  # Counted here, not read from post's result: a run that fails in post still
  # analyzed its stories, and calibration needs that count. Same tree post
  # counts, so the same number.
  stories="$("$PYTHON" scripts/scan_count.py 2>/dev/null || echo 0)"
  [[ "$stories" =~ ^[0-9]+$ ]] || stories=0
  # The news tier's briefs, priced apart from stories (budget.py run_units).
  NEWS_BRIEFS="$("$PYTHON" scripts/scan_count.py --news 2>/dev/null || echo 0)"
  [[ "$NEWS_BRIEFS" =~ ^[0-9]+$ ]] || NEWS_BRIEFS=0
  # post's own analysis-empty test (scan_count.py --work), run first so the
  # actual row carries the outcome that budget.retry_allowed reads.
  if [[ "$finished" == 1 ]]; then
    "$PYTHON" scripts/scan_count.py --work >/dev/null 2>&1 || work_rc=$?
    [[ "$work_rc" == 3 ]] && outcome="analysis-empty"
  fi
  [[ "$capped" == 1 && -z "$outcome" ]] && outcome="session-capped"
  record_actual "$cost" "$stories" "$outcome" || actual_ok=0

  weekly_digest
  weekly_learn

  # post fails a session that merged nothing and applied no story verdict
  # (analysis-empty, exit 4): it raises the alert and opens no PR.
  if [[ "$finished" == 1 ]]; then
    scripts/run_scan.sh post || post_rc=$?
  fi
  # post is the authority: if it failed the run as analysis-empty when the
  # check above didn't, correct the row so the retry rule sees it.
  if [[ "$post_rc" == 4 && "$outcome" != "analysis-empty" ]]; then
    record_actual "$cost" "$stories" analysis-empty || actual_ok=0
  fi
  [[ "$actual_ok" == 1 ]] || fail "local-ledger-actual"

  [[ "$finished" == 1 ]] || fail "local-claude"
  [[ "$post_rc" == 4 ]] && return 4
  [[ "$post_rc" == 0 ]] || exit 1 # post already raised its own alert
  return 0
}

mkdir -p "$REPO/data"
# An hourly tick asks the guard first, from the clone and without logging, so a
# finished day costs no worktree reset and no scan-log line, and a network blip
# on wake raises no alert (the GitHub watchdog still reports a day with no scan).
if [[ -z "$BACKFILL" && -n "$NOT_BEFORE" ]]; then
  tick_rc=0
  SCAN_LOG=/dev/null scripts/run_scan.sh check >/dev/null 2>&1 || tick_rc=$?
  # The first scan's guard said skip: past the slot 2 time, ask about the second scan.
  if [[ "$tick_rc" == 3 && "$SCAN_SLOT" == 1 ]] && slot2_due; then
    tick_rc=0
    slot2_says="$(SCAN_SLOT=2 SCAN_LOG=/dev/null scripts/run_scan.sh check 2>/dev/null)" || tick_rc=$?
    if [[ "$tick_rc" == 0 ]]; then
      SCAN_SLOT=2
    elif [[ "$tick_rc" == 3 ]]; then
      # No alert (waiting for slot 1's merge, or both done, is routine); the Mac keeps the why.
      why="$(printf '%s\n' "$slot2_says" | grep -m1 'budget: SKIP' || echo 'no reason printed')"
      echo "[$(date -u +%H:%M:%S)] tick: second scan not started: ${why#*budget: SKIP: }" >>"$LOG"
    fi
  fi
  if [[ "$tick_rc" != 0 && "$tick_rc" != 3 ]]; then
    # No alert (a wake-time network blip is common), but the Mac keeps the why.
    echo "[$(date -u +%H:%M:%S)] tick: guard check failed (rc $tick_rc); no alert, the watchdog covers the day" >>"$LOG"
  fi
  [[ "$tick_rc" == 0 ]] || exit 0
fi
enter_worktree
rc=0
attempt || rc=$?
if [[ -n "$BACKFILL" ]]; then
  # No retry for a backfill chunk; exit 3 tells scripts/backfill.sh "skipped".
  [[ "$rc" == 0 || "$rc" == 3 ]] || exit 1
  exit "$rc"
fi
if [[ "$rc" == 4 ]]; then
  # The ledger decides: one retry a day, only after a cheap analysis-empty
  # failure (budget.retry_max_usd). The retry's own reservation blocks a third.
  export SCAN_RUN_ID="$SCAN_RUN_ID-retry"
  # The first session analyzed nothing (on 2026-11-17 Sonnet ended its turn with nine
  # agents still running), so the day's one retry runs on SCAN_RETRY_MODEL: Opus, which
  # kept working through the whole analysis on Nov 13 and 14.
  SCAN_MODEL="${SCAN_RETRY_MODEL:-claude-opus-5-5}"
  echo "[local] analysis-empty; asking the budget guard for the one same-day retry (model $SCAN_MODEL)" | tee -a "$LOG"
  enter_worktree
  rc=0
  attempt || rc=$?
  [[ "$rc" == 0 ]] || exit 1 # the first attempt already raised analysis-empty
fi
[[ "$rc" == 0 || "$rc" == 3 ]] || exit 1
[[ "$rc" != 0 ]] || digest_notify

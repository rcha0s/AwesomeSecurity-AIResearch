#!/usr/bin/env bash
# run_weekly_research.sh - The weekly research pass (ISA F13; approved by Rohan, 2026-11-29).
#
# Called by run_scan_local.sh's weekly_learn() on the list's weekday, before the list is built,
# and runnable by hand from a checkout: `bash scripts/run_weekly_research.sh`.
#
#   1. One contained Sonnet session (the weekly-research skill; the lockdown in
#      scan_containment.sh: web read tools, one writable file, no shell) searches the web for
#      the week's items and stages them in data/_scan_research_out.json.
#   2. learn_research.py merge re-fetches every proposed page itself and keeps an item only if
#      the session's verbatim quote is on it (plus https and public-host, window, dedupe).
#      Survivors and the measured cost land in data/learning_research.json.
#   3. weekly_learn.py then renders them under "Found by the weekly research pass".
#
# Bounded four ways: --max-budget-usd and --max-turns on the session, a wall-clock alarm that
# kills claude itself (not a parent shell), an alarm on each code step after it (merge and
# summarize read model-written files and attacker-chosen pages), and a marker outside the
# worktree so a same-day retry or a catch-up day cannot run a second pass in one ISO week.
# Not on the scan's budget ledger (like the golden run): its cost is recorded beside its items.
# Soft: any failure is logged and exits 0, so the scan and the list never depend on it.
set -uo pipefail
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3}"
CLAUDE="${CLAUDE_BIN:-claude}"
LOG="${SCAN_LOG:-data/_scan.log}"
export CLAUDE
source scripts/scan_containment.sh

say() { echo "[research] $*" | tee -a "$LOG"; }

read -r enabled max_usd max_turns wall_s model < <("$PYTHON" scripts/weekly_learn.py --research-config 2>>"$LOG") || {
  say "cannot read the research config; skipped"
  exit 0
}
[[ "$enabled" == 1 ]] || { say "disabled (learning.weekly.research.enabled)"; exit 0; }
[[ "$max_usd" =~ ^[0-9]+(\.[0-9]+)?$ && "$max_turns" =~ ^[0-9]+$ && "$wall_s" =~ ^[0-9]+$ ]] ||
  { say "bad research limits; skipped"; exit 0; }
[[ "$model" =~ ^[A-Za-z0-9._-]+$ ]] || { say "bad research model name; skipped"; exit 0; }

# One pass per ISO week, kept outside the worktree (which is reset every run) so an
# analysis-empty retry or the Monday-Wednesday catch-up cannot start a second $3 session.
MARK="${RESEARCH_MARK:-$HOME/.local/share/awesomesec-runner/research-week}"
week="$(date -u +%G-W%V)"
if [[ "$(cat "$MARK" 2>/dev/null)" == "$week" ]]; then
  say "already ran for $week; skipped"
  exit 0
fi
mkdir -p "$(dirname "$MARK")" 2>/dev/null && echo "$week" >"$MARK" 2>/dev/null || say "cannot write the weekly marker $MARK (ignored)"
wall_s="${RESEARCH_WALL_S:-$wall_s}"
STEP_S=240
step() { perl -e 'alarm shift; exec @ARGV' "$STEP_S" "$@"; }

today="$(date -u +%F)"
since="$(date -u -v-7d +%F 2>/dev/null || date -u -d '7 days ago' +%F)"
OUT="$(mktemp)"
trap 'rm -f "$OUT"' EXIT
rm -f "$RESEARCH_STAGE"

PROMPT="Run the weekly research pass for items published from $since to $today (UTC). Follow the weekly-research instructions in your system prompt."
say "session starting: $model, cap \$$max_usd, $max_turns turns, ${wall_s}s wall"

# perl's alarm is the portable wall clock (macOS has no `timeout`).
rc=0
perl -e 'alarm shift; exec @ARGV' "$wall_s" bash -c \
  'source scripts/scan_containment.sh; RESEARCH_EXEC=1 contained_research_claude "$@"' _ \
  "$PROMPT" .claude/skills/weekly-research/SKILL.md "$max_usd" "$max_turns" "$model" \
  >"$OUT" 2>>"$LOG" || rc=$?
[[ "$rc" == 0 ]] || say "session ended with rc $rc (a partial stage is still checked)"
# Keep the session's JSON result (cost, turns, permission denials, its closing line) beside the
# log: without it an empty pass cannot be told from a blocked one. data/_scan* is gitignored.
cp "$OUT" data/_scan_research_result.json 2>/dev/null || true
step "$PYTHON" scripts/learn_research.py summarize "$OUT" 2>>"$LOG" | tee -a "$LOG" || true

cost="$(step "$PYTHON" scripts/learn_research.py cost-of "$OUT" 2>>"$LOG" || true)"
say "session cost: ${cost:-unknown}"
cost_args=()
[[ "$cost" =~ ^[0-9]+(\.[0-9]+)?$ ]] && cost_args=(--cost "$cost")

step "$PYTHON" scripts/learn_research.py merge ${cost_args[@]+"${cost_args[@]}"} --model "$model" 2>>"$LOG" |
  tee -a "$LOG" || say "merge failed; the list is built without research items"
exit 0

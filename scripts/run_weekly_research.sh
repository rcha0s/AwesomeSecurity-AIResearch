#!/usr/bin/env bash
# run_weekly_research.sh - The weekly research pass (ISA F13; approved by Rohan, 2026-11-29).
#
# Called by run_scan_local.sh's weekly_learn() on the list's weekday, before the list is built,
# and runnable by hand from a checkout: `bash scripts/run_weekly_research.sh`.
#
#   1. A contained Sonnet session (the weekly-research skill; the lockdown in
#      scan_containment.sh: web read tools, one writable file, no shell) searches the web for
#      the week's items and stages them in data/_scan_research_out.json.
#   2. learn_research.py merge re-fetches every proposed page itself and keeps an item only if
#      the session's verbatim quote is on it (plus https and public-host, window, dedupe).
#      Survivors and the measured cost land in data/learning_research.json; a later pass is
#      merged with --accumulate into the same cycle's record.
#   3. weekly_learn.py then renders them under "Found by the weekly research pass".
#
# One session per configured pass (learning.weekly.research.passes), each with its own brief
# and its own caps. Bounded four ways: --max-budget-usd and --max-turns per session, a
# wall-clock alarm that kills claude itself (not a parent shell), an alarm on each code step
# after it (merge and summarize read model-written files and attacker-chosen pages), and a
# marker outside the worktree so a same-day retry or a catch-up day cannot run the passes
# again in one list cycle.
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
STEP_S=240
step() { perl -e 'alarm shift; exec @ARGV' "$STEP_S" "$@"; }
step_py() { step "$PYTHON" scripts/learn_research.py "$@"; }

read -r enabled max_usd max_turns wall_s model < <("$PYTHON" scripts/weekly_learn.py --research-config 2>>"$LOG") || {
  say "cannot read the research config; skipped"
  exit 0
}
[[ "$enabled" == 1 ]] || { say "disabled (learning.weekly.research.enabled)"; exit 0; }
[[ "$max_usd" =~ ^[0-9]+(\.[0-9]+)?$ && "$max_turns" =~ ^[0-9]+$ && "$wall_s" =~ ^[0-9]+$ ]] ||
  { say "bad research limits; skipped"; exit 0; }
[[ "$model" =~ ^[A-Za-z0-9._-]+$ ]] || { say "bad research model name; skipped"; exit 0; }
PASSES=()
while IFS= read -r pass_line; do PASSES+=("$pass_line"); done < <("$PYTHON" scripts/weekly_learn.py --research-passes 2>>"$LOG")
(( ${#PASSES[@]} > 0 )) || { say "no research passes configured; skipped"; exit 0; }

# One pass per list cycle (Sunday through its Monday-Wednesday catch-up; learn_research.py
# `cycle`), tracked OUTSIDE the worktree because the worktree is reset every run.
#   * done marker: written only after a session that ran cleanly had its items merged and
#     saved. A retry the same day (analysis-empty) then restores those saved items instead of
#     starting a second $3 session or losing the first one's results.
#   * attempts: a pass that did not finish (an instant auth or network failure, a merge that
#     failed) may be retried, at most twice per cycle, so a failure cannot repeat all week.
cycle="$(step_py cycle 2>>"$LOG")" || cycle=""
[[ "$cycle" =~ ^[0-9]{4}-W[0-9]{2}$ ]] || { say "cannot compute the cycle; skipped"; exit 0; }
MARK="${RESEARCH_MARK:-$HOME/.local/share/awesomesec-runner/research-cycle}"
SAVED="$MARK.state.json"
TRIES="$MARK.tries"
if [[ "$(cat "$MARK" 2>/dev/null)" == "$cycle" ]]; then
  if [[ -s "$SAVED" ]] && cp "$SAVED" data/learning_research.json 2>/dev/null; then
    say "already ran for $cycle; restored its saved items"
  else
    say "already ran for $cycle; skipped"
  fi
  exit 0
fi
tc=""; tn=0
{ read -r tc tn <"$TRIES"; } 2>/dev/null || true
[[ "$tc" == "$cycle" && "$tn" =~ ^[0-9]+$ ]] || tn=0
if (( tn >= 2 )); then say "two attempts already made for $cycle; skipped"; exit 0; fi
mkdir -p "$(dirname "$MARK")" 2>/dev/null || true
echo "$cycle $((tn + 1))" >"$TRIES" 2>/dev/null || say "cannot write $TRIES (ignored)"
wall_s="${RESEARCH_WALL_S:-$wall_s}"

today="$(date -u +%F)"
since="$(date -u -v-7d +%F 2>/dev/null || date -u -d '7 days ago' +%F)"
OUT="$(mktemp)"
trap 'rm -f "$OUT"' EXIT

all_ok=1
idx=0
for line in "${PASSES[@]}"; do
  pname="${line%%$'\t'*}"
  pfocus="${line#*$'\t'}"
  if [[ ! "$pname" =~ ^[a-z0-9-]{1,30}$ || -z "$pfocus" || "$pfocus" == "$line" ]]; then
    say "bad pass definition; skipped"
    all_ok=0
    continue
  fi
  rm -f "$RESEARCH_STAGE"
  PROMPT="Run the weekly research pass for items published from $since to $today (UTC). This pass is \"$pname\". Its focus: $pfocus Follow the weekly-research instructions in your system prompt."
  say "pass $pname starting: $model, cap \$$max_usd, $max_turns turns, ${wall_s}s wall"

  # perl's alarm is the portable wall clock (macOS has no `timeout`).
  rc=0
  perl -e 'alarm shift; exec @ARGV' "$wall_s" bash -c \
    'source scripts/scan_containment.sh; RESEARCH_EXEC=1 contained_research_claude "$@"' _ \
    "$PROMPT" .claude/skills/weekly-research/SKILL.md "$max_usd" "$max_turns" "$model" \
    >"$OUT" 2>>"$LOG" </dev/null || rc=$?
  [[ "$rc" == 0 ]] || { say "pass $pname ended with rc $rc (a partial stage is still checked)"; all_ok=0; }
  # Keep the session's JSON result (cost, turns, permission denials, its closing line) beside
  # the log: without it an empty pass cannot be told from a blocked one. data/_scan* is ignored.
  cp "$OUT" "data/_scan_research_result.$pname.json" 2>/dev/null || true
  step_py summarize "$OUT" 2>>"$LOG" | tee -a "$LOG" || true

  cost="$(step_py cost-of "$OUT" 2>>"$LOG" || true)"
  say "pass $pname cost: ${cost:-unknown}"
  cost_args=()
  [[ "$cost" =~ ^[0-9]+(\.[0-9]+)?$ ]] && cost_args=(--cost "$cost")
  acc=()
  (( idx > 0 )) && acc=(--accumulate)  # the first pass starts the cycle's record, the rest add

  step_py merge ${cost_args[@]+"${cost_args[@]}"} ${acc[@]+"${acc[@]}"} --model "$model" 2>>"$LOG" | tee -a "$LOG"
  merge_rc="${PIPESTATUS[0]}"
  if [[ "$merge_rc" != 0 ]]; then
    say "pass $pname merge failed (rc $merge_rc)"
    all_ok=0
  fi
  idx=$((idx + 1))
done

if [[ "$all_ok" == 1 ]]; then
  # Every pass ran cleanly and was merged: the cycle is done. Keep its items outside the
  # worktree so a same-day retry restores them (see the top of this block).
  echo "$cycle" >"$MARK" 2>/dev/null && cp data/learning_research.json "$SAVED" 2>/dev/null ||
    say "cannot record the done marker $MARK (ignored)"
else
  say "a pass did not finish cleanly; this cycle may retry (attempt $((tn + 1)) of 2)"
fi
exit 0

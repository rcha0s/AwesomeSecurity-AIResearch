#!/usr/bin/env bash
# run_scan.sh - The one entrypoint for the daily scan (ISA F1).
#
# Both runners drive the same /daily-scan skill, which calls these phases
# around its LLM analysis, so a cloud run and a local run open a scan PR of
# the same shape:
#
#   check        budget guard only (the local wrapper runs it before it pays
#                for a `claude` session). Exit 0 = go, 3 = skip.
#   session-limits  print "<max_budget_usd> <max_turns>" for the local session.
#   pre          budget guard, then RESERVE the run's ceiling on the ledger
#                BEFORE any LLM work, then every ingestor, then cut the staged
#                candidates to this run's batch (select_batch.py). A refusal
#                prints SCAN_SKIP and writes data/_scan_skip; the skill stops there.
#   post         a session that produced no analysis fails (analysis-empty,
#                no PR); else the per-run story cap, render everything, push
#                claude/scan-<date>-<runner> and open its PR.
#   actual <run_id> <stories> <cost_usd> [outcome] [news]   record a local
#                run's measured cost (outcome: analysis-empty, which allows one
#                retry; news: the news briefs it wrote, priced by budget.py).
#                The Mac wrapper calls it before post, so post's history row and
#                PR body carry the measured charge.
#   fail <phase> open or comment on the scan-failure issue.
#   status       print this month's spend report (also kept as SPEND.md on the
#                budget-ledger branch, rewritten on every ledger write).
#
# Trust boundary: the model shares this working tree, so nothing that guards
# spend is read from it. The budget settings come from origin/main's
# config.yaml, and every ledger write appends one row to a fresh copy of the
# `budget-ledger` branch in a temp dir, never to a file under data/.
#
# Runner: SCAN_RUNNER=cloud (default) or local. Python: $PYTHON or python3.
#
# Backfill (issue #52): SCAN_BACKFILL_FROM and SCAN_BACKFILL_TO (YYYY-MM-DD)
# make this run one backfill chunk, the same pipeline with one difference:
# ingest pulls items published inside [FROM, TO] (common.ingest_window), and
# freshness is judged at TO. The guard checks the approved campaign instead of
# the day rules (budget.py check_backfill), the ledger rows carry the window,
# and post pushes claude/scan-<date>-backfill-<FROM>-<TO>. scripts/backfill.sh
# sets these for the local runner, whose locked-down session inherits them
# and can't change them (scan_containment.sh). The cloud routine has no such
# lockdown, so budget.py refuses every cloud backfill and merge_gate refuses a
# backfill-marked history row that isn't a local run's.
#
# The day's second scan (budget.daily_runs: 2, 2026-12-08): SCAN_SLOT=2 makes this run
# slot 2, local only. The guard asks GitHub whether slot 1's PR is merged and hands that
# fact and the local date to budget.py, which decides (slot 1 finished, slot 2 not, the
# local date is still the UTC budget day). The reservation carries `slot: 2`, and post
# pushes claude/scan-<the day it reserved>-local-2. Unset or 1 is the day's first scan,
# exactly as before.
set -Eeuo pipefail # -E: the ERR trap fires inside functions too
cd "$(dirname "$0")/.."
source scripts/lib.sh

RUNNER="${SCAN_RUNNER:-cloud}"
PY="${PYTHON:-python3}"
LOG="${SCAN_LOG:-data/_scan.log}" # the Mac wrapper keeps it outside its worktree
LEDGER_BRANCH="budget-ledger"
SKIP_MARKER="data/_scan_skip"
RESULT="data/_scan_result.json"
SUMMARY="data/_summary.md"
RUN_ID_FILE="data/_scan_run_id"
STAGED_FILE="data/_scan_candidates" # candidates ingested (before the batch cut), for the cost eval
ANALYSIS_EMPTY_EXIT=4                # post: the session did no work (alert raised)
EVALS_DIR="data/evals"              # post owns it: reset to main's, then appended
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

BACKFILL=""
BACKFILL_ARGS=()
if [[ -n "${SCAN_BACKFILL_FROM:-}${SCAN_BACKFILL_TO:-}" ]]; then
  BACKFILL="${SCAN_BACKFILL_FROM:-}..${SCAN_BACKFILL_TO:-}"
  BACKFILL_ARGS=(--backfill "$BACKFILL") # budget.py validates the window itself
fi

SLOT="${SCAN_SLOT:-1}"
SLOT_ARGS=() # slot 1 passes nothing, so its budget.py calls are unchanged
case "$SLOT" in
  1) ;;
  2) SLOT_ARGS=(--slot 2) ;;
  *)
    echo "run_scan: SCAN_SLOT must be 1 or 2" >&2
    exit 2
    ;;
esac
if [[ "$SLOT" == 2 && ( -n "$BACKFILL" || "$RUNNER" != local ) ]]; then
  echo "run_scan: the second daily scan (SCAN_SLOT=2) is a local daily run, never a backfill" >&2
  exit 2
fi

# ingest_curator_links goes first: it records the arXiv ids tl;dr sec's issues
# link to (data/_curator_arxiv.json), aggregate's paper-gate curator signal.
INGESTORS=(ingest_curator_links ingest_reddit aggregate ingest_sitemap ingest_github ingest_ghsa ingest_hn ingest_conferences ingest_json_feeds ingest_youtube)
# The X list lane reads a logged-in browser: local runner only, never the cloud.
[[ "$RUNNER" == local ]] && INGESTORS+=(ingest_x_list)
# generate_og (the share image) runs after these, as advisory: see phase_post.
# trends goes before generate_html, which draws data/trends.json: after it, every published
# page carried the previous day's trends and update.yml opened a refresh PR daily (#157).
RENDERERS=(rerank generate_site generate_claims trends generate_html
  generate_newsletter generate_review generate_stream)
# What a scan commits. data/ is staged with `-u` (tracked files only), so a
# file the model invents under data/ never ships; rendered paths take new
# files because the renderers create pages. Directories, not globs: a glob
# would name gitignored files, and `git add` exits 1 on those.
DATA_DIR="data"
RENDERED=(README.md NEWSLETTER.md TRENDS.md REVIEW.md
  ai-security product-security ai-research claims docs)

# The published paths that exist or are tracked; git rejects a pathspec that
# matches neither.
published() {
  local p
  for p in "${RENDERED[@]}"; do
    if [[ -e "$p" ]] || git ls-files --error-unmatch -- "$p" >/dev/null 2>&1; then echo "$p"; fi
  done
}

log() { echo "[$(date -u +%H:%M:%S)] $*" | tee -a "$LOG"; }

on_error() {
  log "FAILED in phase '$1' (line $2)"
  scripts/scan_alert.sh "$RUNNER" "$1" || log "alert itself failed"
}

# Every step in these helpers checks its own exit status: they are called
# from `||` and `if` contexts, where bash turns errexit off, and a git failure
# that slipped through would let the guard read a stale or empty ledger as GO.

# Budget settings from origin/main: a branch the model can't push to.
main_config() {
  git fetch -q origin main || return 1
  git show origin/main:config.yaml >"$WORK/config.yaml" || return 1
}

# A fresh copy of the remote ledger in $WORK/ledger.json. A missing branch
# means the first run; any other git error fails, because starting from an
# empty ledger would overspend.
ledger_fetch() {
  local rc=0
  rm -f "$WORK/ledger.json"
  git ls-remote --exit-code --heads origin "$LEDGER_BRANCH" >/dev/null || rc=$?
  if [[ "$rc" == 2 ]]; then
    echo '{"runs": []}' >"$WORK/ledger.json" || return 1
    LEDGER_PARENT=""
  elif [[ "$rc" == 0 ]]; then
    git fetch -q origin "$LEDGER_BRANCH" || return 1
    LEDGER_PARENT="$(git rev-parse FETCH_HEAD)" || return 1
    git show "$LEDGER_PARENT:budget.json" >"$WORK/ledger.json" || return 1
  else
    log "cannot reach origin to read the budget ledger (git exit $rc)"
    return 1
  fi
}

budget() {
  BUDGET_LEDGER="$WORK/ledger.json" "$PY" scripts/budget.py --config "$WORK/config.yaml" "$@"
}

# Commit the temp ledger onto its branch with plumbing: no worktree, and the
# scan's own checkout is never touched. Not a force push: a concurrent writer
# makes it fail, and the callers retry from a fresh fetch.
ledger_commit() {
  local blob report tree commit
  local parent=()
  [[ -n "$LEDGER_PARENT" ]] && parent=(-p "$LEDGER_PARENT")
  blob="$(git hash-object -w "$WORK/ledger.json")" || return 1
  # SPEND.md rides along so the month's spend is readable on GitHub.
  budget status >"$WORK/SPEND.md" || return 1
  report="$(git hash-object -w "$WORK/SPEND.md")" || return 1
  tree="$(printf '100644 blob %s\tSPEND.md\n100644 blob %s\tbudget.json\n' "$report" "$blob" |
    git mktree)" || return 1
  commit="$(git commit-tree "$tree" ${parent[@]+"${parent[@]}"} -m "budget: $1")" || return 1
  git push -q origin "$commit:refs/heads/$LEDGER_BRANCH"
}

# Append one row (budget.py actual|done ...) to the remote ledger.
ledger_append() {
  local run_id="$1" try
  shift
  for try in 1 2; do
    ledger_fetch || return 1
    budget "$@" | tee -a "$LOG" || return 1
    if ledger_commit "$run_id"; then
      log "ledger: $1 recorded for $run_id"
      return 0
    fi
    log "ledger push raced another writer; retrying ($try)"
  done
  return 1
}

# Close the open `scan-failure` issue once a daily scan has finished (never a backfill chunk).
scan_recovered() {
  [[ -z "$BACKFILL" ]] || return 0
  scripts/scan_recovered.sh "$RUNNER" | tee -a "$LOG" || log "recovery WARN: scan-failure issue not closed"
}

# A daily scan's branch: claude/scan-<day>-<runner>, and -2 for the day's second scan.
# Exact names: slot 1's lookups never match slot 2's branch, nor slot 2's slot 1's.
scan_branch() {
  if [[ "$SLOT" == 2 ]]; then echo "claude/scan-$1-$RUNNER-2"; else echo "claude/scan-$1-$RUNNER"; fi
}

# True when today's daily scan PR exists for this runner and slot, open or merged. The day was
# scanned even if its `done` ledger row never landed (the append runs after the PR opens):
# without this, the next hourly tick ran a paid catch-up that force-pushed over the open
# PR. A closed-unmerged PR does not count (the day still needs a scan). An unreadable
# answer is "no": a GitHub blip must not stop every scan, and the ledger rules still apply.
scan_pr_today() {
  local repo branch n
  repo="$(repo_slug)" || return 1
  branch="$(scan_branch "$(date -u +%Y-%m-%d)")"
  n="$(gh api "repos/$repo/pulls?state=all&head=${repo%%/*}:$branch" \
    --jq 'map(select(.state == "open" or .merged_at != null)) | length' 2>/dev/null)" || return 1
  [[ "$n" =~ ^[0-9]+$ && "$n" != 0 ]]
}

# "yes" when today's first scan PR is merged: claude/scan-<day>-<runner>, or the copy
# automerge rebuilt on main and merged in its place (...-rebuilt-<sha8>; the original is
# then closed unmerged). The pattern ends at <runner> or -rebuilt-<sha8>, so slot 2's own
# ...-<runner>-2 branch never counts. Anything else, an unreadable answer included, is
# "no": the opposite of scan_pr_today, because here "no" only delays the second scan.
first_scan_merged() {
  local repo lower day n
  repo="$(repo_slug)" || { echo no; return 0; }
  [[ "$repo" =~ ^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$ ]] || { echo no; return 0; }
  # GitHub names are case-insensitive; the slug comes from the remote URL as typed.
  lower="$(printf '%s' "$repo" | tr '[:upper:]' '[:lower:]')"
  day="$(date -u +%Y-%m-%d)"
  n="$(gh api "repos/$repo/pulls?state=closed&base=main&sort=updated&direction=desc&per_page=100" \
    --jq "map(select(.merged_at != null and ((.head.repo.full_name // \"\") | ascii_downcase) == \"$lower\" and (.head.ref | test(\"^claude/scan-$day-$RUNNER(-rebuilt-[0-9a-f]{8})?\$\")))) | length" \
    2>/dev/null)" || n=""
  if [[ "$n" =~ ^[0-9]+$ && "$n" != 0 ]]; then echo yes; else echo no; fi
}

# The spend check alone (exit 0 go, 3 skip, else error).
guard() {
  local repeat=() rc=0 slot=()
  [[ "${SCAN_ALLOW_REPEAT:-}" == 1 ]] && repeat=(--allow-repeat)
  main_config || return 1
  ledger_fetch || return 1
  if [[ "$SLOT" == 2 ]]; then
    # budget.py refuses --allow-repeat with --slot 2: the second scan keeps every rule.
    slot=(--slot 2 --local-day "$(date +%F)" --slot1-merged "$(first_scan_merged)")
  fi
  budget check --runner "$RUNNER" ${repeat[@]+"${repeat[@]}"} \
    ${BACKFILL_ARGS[@]+"${BACKFILL_ARGS[@]}"} ${slot[@]+"${slot[@]}"} | tee -a "$LOG" || rc=$?
  # Asked only when the ledger says GO, so a finished day costs no GitHub call.
  if [[ "$rc" == 0 && -z "$BACKFILL" && "${SCAN_ALLOW_REPEAT:-}" != 1 ]] && scan_pr_today; then
    if [[ "$SLOT" == 2 ]]; then
      log "budget: SKIP: today's second scan PR already exists for the $RUNNER runner (open or merged)"
    else
      log "budget: SKIP: today's scan PR already exists for the $RUNNER runner (open or merged)"
    fi
    return 3
  fi
  return "$rc"
}

# Check and reserve against the same fetched ledger. If the push loses a race,
# the retry re-runs the check on the newer ledger, so two runners can't both
# reserve the last of the budget or the same day.
check_and_reserve() {
  local run_id="$1" try rc
  for try in 1 2; do
    rc=0
    guard || rc=$?
    [[ "$rc" == 0 ]] || return "$rc"
    budget reserve --runner "$RUNNER" --run-id "$run_id" \
      ${BACKFILL_ARGS[@]+"${BACKFILL_ARGS[@]}"} ${SLOT_ARGS[@]+"${SLOT_ARGS[@]}"} | tee -a "$LOG" || return 1
    if ledger_commit "$run_id"; then
      log "ledger: reserve recorded for $run_id"
      return 0
    fi
    log "ledger push raced another writer; re-checking ($try)"
  done
  return 1
}

# Hand this scan the issues the watches opened (--stage), so each one is judged and then
# closed instead of piling up (Rohan, 2026-12-28). Never in a backfill: they are today's
# news. Advisory: a GitHub hiccup must not fail the scan; the next one asks again.
watch_issues() {
  [[ -z "$BACKFILL" ]] || return 0
  local repo
  repo="$(repo_slug)" || { log "$1 WARN: no repo name"; return 0; }
  "$PY" "scripts/$1.py" --stage --repo "$repo" 2>&1 | tee -a "$LOG" || log "$1 WARN: open issues not staged"
}

staged_count() {
  "$PY" -c 'import sys;sys.path.insert(0,"scripts");import common;print(len(common.load_candidates()))'
}

phase_pre() {
  rm -f "$SKIP_MARKER" "$RESULT" "$SUMMARY" "$RUN_ID_FILE" "$STAGED_FILE" \
    data/analysis_out.json data/editorial_out.json data/story_shortlist.json data/story_verdicts.json \
    data/_story_outcomes.md data/_merge_outcomes.json data/_scan_backlog.json \
    data/_editorial_outcomes.md data/_analysis_draft.json data/_readability_outcomes.md \
    data/_cross_review_outcomes.md data/_scan_lane_outcomes.md
  local rc=0 run_id
  run_id="${SCAN_RUN_ID:-$RUNNER-$(date -u +%Y%m%dT%H%M%SZ)-$$}"
  check_and_reserve "$run_id" || rc=$?
  if [[ "$rc" == 3 ]]; then
    touch "$SKIP_MARKER"
    log "SCAN_SKIP: budget guard refused; no LLM work this run"
    return 0
  fi
  [[ "$rc" == 0 ]] || return "$rc"
  echo "$run_id" >"$RUN_ID_FILE"
  local failed=0
  for ing in "${INGESTORS[@]}"; do
    if "$PY" "scripts/$ing.py" >>"$LOG" 2>&1; then log "ingest ok: $ing"; else
      log "ingest WARN: $ing failed"
      failed=$((failed + 1))
    fi
  done
  if [[ "$failed" == "${#INGESTORS[@]}" ]]; then
    log "every ingestor failed"
    return 1
  fi
  watch_issues harness_watch # the open radar issues' links join the candidates
  staged_count >"$STAGED_FILE"
  # Freeze the practitioner signal the session may cite (arguments.py) before it starts:
  # data/_scan* is Edit-denied to the session, the files it is built from are not.
  "$PY" scripts/arguments.py freeze | tee -a "$LOG" || log "arguments freeze WARN: failed"
  # The session's budget is sized for one batch, so it sees only that batch.
  # Before the URL snapshot and the shortlist: fetch_raw.py may fetch, and the
  # judge may match, only batch members.
  "$PY" scripts/select_batch.py --config "$WORK/config.yaml" | tee -a "$LOG"
  watch_issues hot_watch # open hot-incident issues the batch did not flag itself
  "$PY" scripts/fetch_raw.py --snapshot | tee -a "$LOG"
  # Story shortlist for the judge (story_ledger.py). Advisory: without it every
  # candidate is judged new, which costs more but loses nothing.
  "$PY" scripts/story_ledger.py shortlist | tee -a "$LOG" || log "story shortlist WARN: failed"
  log "SCAN_READY: $(staged_count) candidates in this run's batch ($(cat "$STAGED_FILE") ingested)"
}

phase_post() {
  local stories cap day branch body run_id work=0
  run_id="$(cat "$RUN_ID_FILE")"
  main_config
  # No analysis and no applied story verdict means the session did nothing:
  # fail the run rather than ship a rerank (prune) as if it were a scan.
  "$PY" scripts/scan_count.py --work | tee -a "$LOG" || work=$?
  if [[ "$work" == 3 ]]; then
    log "SCAN_FAILED: the session merged no entry and applied no story verdict; no PR"
    trap - ERR
    on_error analysis-empty "$LINENO"
    exit "$ANALYSIS_EMPTY_EXIT"
  fi
  [[ "$work" == 0 ]] || return 1
  # The larger of analysis_out.json and entries new since main: the model
  # could merge several capped batches before post sees only the last.
  stories="$("$PY" scripts/scan_count.py)"
  cap="$("$PY" -c 'import sys;sys.path.insert(0,"scripts");import budget;print(budget.budget_settings(sys.argv[1])["max_stories_per_run"])' "$WORK/config.yaml")"
  require_int "$stories" "story count"
  require_int "$cap" "story cap"
  if ((stories > cap)); then
    log "analyzed $stories stories, over the per-run cap of $cap"
    return 1
  fi
  # The news tier (select_batch.py) has its own cap: briefs are never stories.
  local briefs news_cap
  briefs="$("$PY" scripts/scan_count.py --news)"
  news_cap="$("$PY" -c 'import sys;sys.path.insert(0,"scripts");import budget;print(budget.budget_settings(sys.argv[1])["max_news_per_run"])' "$WORK/config.yaml")"
  require_int "$briefs" "news brief count"
  require_int "$news_cap" "news brief cap"
  if ((briefs > news_cap)); then
    log "wrote $briefs news briefs, over the per-run cap of $news_cap"
    return 1
  fi
  "$PY" scripts/add_claim.py validate >>"$LOG"
  for r in "${RENDERERS[@]}"; do "$PY" "scripts/$r.py" >>"$LOG"; done
  # A recurring verified new-domain proposal opens/comments a `taxonomy`
  # issue (ISC-18). Advisory: a GitHub hiccup must not fail the scan.
  "$PY" scripts/taxonomy_proposals.py notify >>"$LOG" 2>&1 || log "taxonomy notify WARN: failed"
  echo "{\"runner\": \"$RUNNER\", \"stories\": $stories}" >"$RESULT"
  local paths=()
  while IFS= read -r p; do paths+=("$p"); done < <(published)
  local changes
  changes="$(git status --porcelain --untracked-files=no -- "$DATA_DIR")"
  if [[ ${#paths[@]} -gt 0 ]]; then changes+="$(git status --porcelain -- "${paths[@]}")"; fi
  if [[ -z "$changes" ]]; then
    log "SCAN_RESULT: no changes; no PR"
    ledger_append "$run_id" done --run-id "$run_id" --stories "$stories"
    scan_recovered # a finished no-change scan is also the end of the outage
    return 0
  fi
  # The share image, after the no-change check so it can never open a PR by itself. It was
  # update.yml's, whose refresh PR nobody merged: the card said October 23 until December 28.
  # Advisory: a font, Pillow or title problem must not cost a paid run its PR.
  "$PY" scripts/generate_og.py >>"$LOG" 2>&1 || log "share image WARN: not redrawn"
  # A second vendor's shadow read on what this run would publish. Mac only
  # (the cloud can't sign in to agy); advisory, so it never fails the scan.
  # Removed first: the session could have written this file, and only this
  # script's verdicts may reach the PR body.
  rm -f data/_cross_review_outcomes.md
  if [[ "$RUNNER" == local ]]; then
    SCAN_RUN_ID="$run_id" "$PY" scripts/cross_review.py >>"$LOG" 2>&1 || log "cross-review WARN: failed"
  fi
  run_evals "$run_id" "$stories" || log "evals WARN: history not updated"
  day="$(date -u +%Y-%m-%d)"
  local kind="daily scan" what="$day" lead="Daily scan"
  if [[ "$SLOT" == 2 ]]; then
    day="$(slot2_day "$run_id")" || return 1
    what="$day, second scan" lead="Daily scan (the day's second)"
  fi
  branch="$(scan_branch "$day")"
  if [[ -n "$BACKFILL" ]]; then
    # Validated by the guard before pre reserved; checked again because it
    # becomes a ref name.
    [[ "$BACKFILL" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}\.\.[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || return 1
    branch="claude/scan-$day-backfill-${SCAN_BACKFILL_FROM}-${SCAN_BACKFILL_TO}"
    kind="backfill scan" what="$day, window $BACKFILL" lead="Backfill scan for $BACKFILL (issue #52)"
  fi
  git checkout -q -B "$branch"
  git add -u -- "$DATA_DIR"
  [[ ${#paths[@]} == 0 ]] || git add -A -- "${paths[@]}"
  if [[ -d "$EVALS_DIR" ]]; then git add -A -- "$EVALS_DIR"; fi
  if ! git diff --cached -U0 | "$PY" scripts/scrub.py --diff; then
    log "staged diff has secret-like content; not pushing"
    return 1
  fi
  git commit -qm "chore: $kind ($RUNNER, $what, $stories stories)"
  git push -q --force origin "HEAD:refs/heads/$branch"
  body="$("$PY" scripts/scrub.py "$SUMMARY" "$lead, runner \`$RUNNER\`, $stories stories analyzed, $briefs news briefs.")"
  if [[ -n "$BACKFILL" ]]; then
    body="**Backfill:** items published $BACKFILL, analyzed $day. Not the day's scan, and not counted in the eval gate."$'\n\n'"**Merger:** while auto-merge is in shadow mode this chunk PR needs a human merge; the backfill job waits for it before the next chunk."$'\n\n'"$body"
  fi
  # Code-owned records (merge_analysis.py's story verdicts, promote_editorial.py's
  # promotions and removals), never the model's word for them.
  local record
  for record in data/_story_outcomes.md data/_editorial_outcomes.md data/_readability_outcomes.md \
    data/_scan_lane_outcomes.md data/_cross_review_outcomes.md; do
    if [[ -f "$record" ]]; then body+=$'\n\n'"$("$PY" scripts/scrub.py "$record" "")"; fi
  done
  # The readability rewrite is fact-checked against the pre-rewrite draft.
  local draft_note
  if ! draft_note="$("$PY" scripts/rewrite_guard.py --check-draft)"; then
    log "readability $draft_note"
    body+=$'\n\n'"**$draft_note**"
  fi
  body+="$(eval_body "$run_id")"
  body+="$(spend_line)"
  scripts/ensure_pr.sh "$branch" "chore: $kind ($RUNNER, $what)" "$body" | tee -a "$LOG"
  ledger_append "$run_id" done --run-id "$run_id" --stories "$stories"
  # The day's scan reached its PR: the outage the `scan-failure` issue tracks is over.
  scan_recovered
}

# The day a second scan reserved, read from a fresh ledger copy (never a data/ file the
# session shares). Its branch is named by that day, not by post's clock: a run that starts
# before the UTC day turns and posts after it must not push tomorrow's -2 branch, which
# would make tomorrow's second scan skip as "already exists". Fails unless the run's
# reservation says slot 2.
slot2_day() {
  local info
  ledger_fetch || return 1
  info="$(budget run-info --run-id "$1")" || return 1
  if [[ ! "$info" =~ ^([0-9]{4}-[0-9]{2}-[0-9]{2})\ 2$ ]]; then
    log "run $1's reservation is not a second-scan reservation ($info)"
    return 1
  fi
  echo "${BASH_REMATCH[1]}"
}

# Phase 3 evals (ISC-22..26). data/evals/ is reset to main's copy first, so a
# file the session wrote there never ships; then recall is fetched fresh into
# $WORK (outside the tree: scan PRs may change only history.json there), and
# this run's history row is appended (integrity, recall, the newest golden
# result, its ledger charge). merge_gate re-checks that row before any merge.
# Advisory: the caller logs a failure and the scan still opens its PR.
run_evals() {
  local run_id="$1" stories="$2" staged
  rm -rf "$EVALS_DIR" "$WORK/recall.json"
  git checkout -q origin/main -- "$EVALS_DIR" 2>/dev/null || mkdir -p "$EVALS_DIR"
  "$PY" scripts/eval_recall.py --live --out "$WORK/recall.json" >>"$LOG" 2>&1 ||
    log "recall eval WARN: below the bar or could not run"
  ledger_fetch >/dev/null 2>&1 || log "evals: ledger unreadable; cost unknown"
  staged="$(cat "$STAGED_FILE" 2>/dev/null || echo 0)"
  [[ "$staged" =~ ^[0-9]+$ ]] || staged=0
  "$PY" scripts/eval_history.py --config "$WORK/config.yaml" append --run-id "$run_id" \
    --runner "$RUNNER" --stories "$stories" --candidates "$staged" \
    --ledger "$WORK/ledger.json" --recall "$WORK/recall.json" \
    ${BACKFILL_ARGS[@]+"${BACKFILL_ARGS[@]}"} | tee -a "$LOG"
}

# The run's numbers and the 7-run trend for the PR body. Never fails: like
# spend_line, its stdout is the body.
eval_body() {
  "$PY" scripts/eval_history.py --config "$WORK/config.yaml" body --run-id "$1" 2>/dev/null ||
    printf '\n\n**Run numbers:** unavailable (eval history could not be read).'
}

# One line for the PR body: the month so far, and where the full report lives.
spend_line() {
  # Never fails, and prints nothing but the line: its stdout is the PR body,
  # and a failure here must not raise a scan-failure alert.
  local month=""
  if ledger_fetch >/dev/null 2>&1; then
    month="$(budget status 2>/dev/null | sed -n 's/^\*\*\(.* charged of .*\)\.\*\* .*/\1/p')" || month=""
  fi
  printf '\n\n**Spend this month:** %s (cloud runs are charged their reserved ceiling, local runs their measured cost). Full report: [SPEND.md](https://github.com/%s/blob/%s/SPEND.md)' \
    "${month:-unavailable}" "$(repo_slug)" "$LEDGER_BRANCH"
}

# The local wrapper passes the run id it set, so the row can't be redirected
# by an edited data/_scan_run_id.
phase_actual() {
  local run_id="$1" stories="$2" cost="$3" news="${5:-0}" outcome=()
  [[ -n "${4:-}" ]] && outcome=(--outcome "$4")
  require_int "$stories" "actual: stories"
  require_int "$news" "actual: news briefs"
  main_config
  ledger_append "$run_id" actual --run-id "$run_id" --stories "$stories" --cost-usd "$cost" \
    --news "$news" ${outcome[@]+"${outcome[@]}"}
}

main() {
  local phase="${1:-}"
  mkdir -p data
  case "$phase" in
    check) guard ;;
    session-limits)
      main_config
      ledger_fetch
      budget session-limits --runner "$RUNNER" ${BACKFILL_ARGS[@]+"${BACKFILL_ARGS[@]}"} \
        ${SLOT_ARGS[@]+"${SLOT_ARGS[@]}"}
      ;;
    pre | post)
      trap "on_error $phase \$LINENO" ERR
      "phase_$phase"
      ;;
    actual) phase_actual "$2" "$3" "$4" "${5:-}" "${6:-}" ;;
    status)
      main_config
      ledger_fetch
      budget status
      ;;
    fail) on_error "${2:-unknown}" 0 ;;
    *)
      echo "usage: $0 check|session-limits|pre|post|status|actual <run_id> <stories> <cost>|fail <phase>" >&2
      exit 2
      ;;
  esac
}

main "$@"

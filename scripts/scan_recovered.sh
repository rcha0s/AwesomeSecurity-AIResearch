#!/usr/bin/env bash
# scan_recovered.sh - A scan that finished closes the open `scan-failure` issue.
#
# scan_alert.sh opens (or comments on) one issue per outage. Nothing closed it, so
# "open" meant "failed once since a human last closed it": a stuck PR gave one comment
# a day on a frozen title (issue #116 reached 27 comments). Now the first scan to open
# its PR says so on the issue and closes it; the next failure opens a fresh one. REST
# only (see lib.sh). The comment carries the runner and time, never log text, like the
# alert. A failure to close is the caller's warning, never a scan failure.
#
# Usage: scripts/scan_recovered.sh <runner>
set -euo pipefail
source "$(dirname "$0")/lib.sh"

runner="$1"
[[ "$runner" =~ ^(cloud|local)$ ]] || runner="unknown"
repo="$(repo_slug)"
label="scan-failure"
when="$(date -u +%Y-%m-%dT%H:%MZ)"

open_issue="$(gh api "repos/$repo/issues?state=open&labels=$label" --jq '.[0].number // 0')"
require_int "$open_issue" "scan_recovered: open issue number"
[[ "$open_issue" != "0" ]] || exit 0

gh api -X POST "repos/$repo/issues/$open_issue/comments" \
  -f body="Recovered: runner \`$runner\` opened its scan PR at $when. Closing; the next failure opens a new issue." \
  --jq .html_url
gh api -X PATCH "repos/$repo/issues/$open_issue" -f state=closed -f state_reason=completed --jq .html_url

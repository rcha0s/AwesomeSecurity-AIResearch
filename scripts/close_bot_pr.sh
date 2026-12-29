#!/usr/bin/env bash
# close_bot_pr.sh - Close a bot branch's open PR once there is nothing left in it.
#
# update.yml and source-scout.yml refresh one PR each. When a later run found nothing to
# propose, the old PR stayed open for good (#157 and #160, two months), so the run that
# finds nothing now closes it and says why. Only a PR the Actions bot opened, from this
# exact branch of this repo, is ever closed; the branch is kept. REST only (see lib.sh).
#
# Usage: scripts/close_bot_pr.sh <branch> <why>
set -euo pipefail
source "$(dirname "$0")/lib.sh"

branch="$1"
why="$2"
repo="$(repo_slug)"

# The branch is matched here too: rebuilt scan PRs are the bot's own as well.
numbers="$(gh api "repos/$repo/pulls?state=open&head=${repo%%/*}:$branch" \
  --jq ".[] | select(.user.login == \"github-actions[bot]\" and .head.ref == \"$branch\") | .number")"
if [[ -z "$numbers" ]]; then
  echo "close_bot_pr: no open bot PR for $branch"
  exit 0
fi
while IFS= read -r number; do
  require_int "$number" "close_bot_pr: PR number"
  gh api -X PATCH "repos/$repo/pulls/$number" -f state=closed --jq .html_url
  gh api -X POST "repos/$repo/issues/$number/comments" -f body="$why" --jq .html_url
done <<<"$numbers"

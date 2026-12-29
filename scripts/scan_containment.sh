# scan_containment.sh - The lockdown every local `claude -p` session runs under.
# Source, don't run. Shared by run_scan_local.sh (the daily scan) and
# run_golden_local.sh (the weekly golden-set analyzer run), so both sessions
# get exactly the same tools, allow rules and denies. Rationale per rule:
# the header of run_scan_local.sh.

TOOLS="Read,Edit,Write,Glob,Grep,Bash,Task"
ALLOWED_TOOLS=(
  "Read" "Glob" "Grep" "Task" "Edit(data/**)"
  "Bash(python scripts/fetch_raw.py *)"
  "Bash(python scripts/merge_analysis.py)" "Bash(python scripts/verify_citations.py)"
  "Bash(python scripts/importance.py *)" "Bash(python scripts/promote_editorial.py)"
  "Bash(python scripts/arguments.py signal)" "Bash(python scripts/arguments.py merge)"
  "Bash(python scripts/readability.py --analysis)"
  "Bash(python scripts/add_claim.py list)" "Bash(python scripts/add_claim.py list *)"
  "Bash(python scripts/add_claim.py evidence *)" "Bash(python scripts/add_claim.py new *)"
  "Bash(python scripts/add_claim.py validate)"
  "Bash(python scripts/hot_incidents.py add *)" "Bash(python scripts/hot_incidents.py validate)"
)
SETTINGS='{"permissions": {
  "blockReadsOutsideWorkingDirectories": true,
  "deny": [
    "Edit(scripts/**)", "Edit(.claude/**)", "Edit(.github/**)", "Edit(.git/**)",
    "Edit(.venv/**)", "Edit(tests/**)", "Edit(**/*.pth)", "Edit(*.toml)", "Edit(*.cfg)",
    "Edit(config.yaml)", "Edit(ISA.md)", "Edit(CLAUDE.md)", "Edit(AGENTS.md)",
    "Edit(data/_scan*)", "Edit(data/candidates.json)", "Edit(data/_raw/**)",
    "Edit(data/evals/**)", "Edit(data/_golden*)",
    "Edit(data/taxonomy.yaml)", "Edit(data/taxonomy_migration.json)",
    "Edit(data/taxonomy_proposals.json)",
    "Edit(data/news_stories.json)", "Edit(data/story_shortlist.json)",
    "Edit(data/_story_outcomes.md)", "Edit(data/_merge_outcomes.json)",
    "Edit(data/claims.json)", "Edit(data/arguments.json)", "Edit(data/hot_incidents.json)", "Edit(data/resources.json)", "Edit(data/x_roster.json)", "Edit(data/_practitioner_signal.json)",
    "Edit(data/_editorial_outcomes.md)", "Edit(data/_readability_outcomes.md)", "Edit(data/_curator_arxiv.json)",
    "Edit(data/_cross_review*)", "Edit(data/learning_*.json)",
    "Read(~/.ssh/**)", "Read(~/.claude/**)", "Read(~/.config/**)", "Read(~/.aws/**)",
    "Read(~/.gnupg/**)", "Read(.env)", "Read(.env.*)", "Read(data/_scan_backlog.json)",
    "Bash(curl *)", "Bash(wget *)", "Bash(git *)", "Bash(gh *)",
    "Bash(scripts/*)", "Bash(bash *)", "Bash(sh *)",
    "WebFetch", "WebSearch", "mcp__*"
  ]
}}'

# The model and effort every contained session runs on (Rohan, 2026-11-17: Sonnet 5.5
# at high for the scan, not Opus; routine execution is the Sonnet rung). `--setting-sources
# local` hides the user's own model pin, so an unpinned session takes the account default,
# and that changed on 2026-11-15 (Opus -> an unpinned Sonnet at the default effort): those
# sessions ran one compound Bash command, were denied, and stopped with nothing analyzed.
# SCAN_MODEL and SCAN_EFFORT override them for one run.
SCAN_MODEL="${SCAN_MODEL:-claude-sonnet-5-5}"
SCAN_EFFORT="${SCAN_EFFORT:-high}"

# contained_claude <prompt> <system-prompt-file> <max_usd> <max_turns>
# Runs $CLAUDE locked down, SCAN_LOCKED=1, subscription billing only; its JSON
# result goes to stdout. A caller may tighten (never loosen) the settings by
# setting CONTAINED_SETTINGS to $SETTINGS with more denies (the golden run does).
# CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 removes run_in_background from the Agent tool
# (checked on 2.1.311: the parameter is gone), so the session waits for its agents. Without
# it a headless session dispatched agents, ended its turn ("still running, I'll wait for its
# notification"), and `-p` abandoned the drafts: analysis-empty on 2026-11-17, Sonnet and Opus.
contained_claude() {
  env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u REDDIT_CLIENT_ID -u REDDIT_CLIENT_SECRET \
    SCAN_LOCKED=1 CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 "$CLAUDE" -p "$1" \
    --model "$SCAN_MODEL" --effort "$SCAN_EFFORT" \
    --append-system-prompt-file "$2" \
    --output-format json --permission-mode dontAsk \
    --setting-sources local --strict-mcp-config --mcp-config '{"mcpServers": {}}' \
    --tools "$TOOLS" --settings "${CONTAINED_SETTINGS:-$SETTINGS}" \
    --allowedTools "${ALLOWED_TOOLS[@]}" \
    --disallowedTools "mcp__*" \
    --max-budget-usd "$3" --max-turns "$4"
}

# --- The weekly research pass (scripts/run_weekly_research.sh) -----------------------------
# A different lockdown from the scan's, not a looser copy of it. The scan's session reads only
# staged text and denies the web; this one exists to read the web, so it gets the web READ
# tools and loses everything that could act on what it reads: no shell, no Edit, no agents, no
# MCP, and exactly one writable file. Whatever it writes is a claim: learn_research.py
# re-fetches every page itself and keeps an item only if the session's quote is on it.
# Do NOT add an `Edit(...)` deny or `--disallowedTools Edit` here: Claude Code applies Edit
# rules to Write as well, which is how the first real run (2026-11-29) was denied its own
# staging file and staged nothing. `--tools` already omits Edit, and `dontAsk` denies every
# call the allow list does not name, so Write works only for the one path below.
RESEARCH_STAGE="data/_scan_research_out.json"
RESEARCH_TOOLS="Read,Write,WebSearch,WebFetch"
# The one write is allowed as `Edit(<path>)`: Claude Code scopes every file write (Write too)
# under Edit rules, and a `Write(<path>)` allow alone did not match in dontAsk mode, so the
# first three real runs (2026-11-29) were all denied their staging file. Same form as the
# scan's `Edit(data/**)`. The denies below use it too.
research_allowed() {
  RESEARCH_ALLOWED=("Read" "WebSearch" "WebFetch"
    "Edit($RESEARCH_STAGE)" "Write($RESEARCH_STAGE)")
}
RESEARCH_SETTINGS='{"permissions": {
  "blockReadsOutsideWorkingDirectories": true,
  "deny": [
    "Edit(scripts/**)", "Edit(.claude/**)", "Edit(.github/**)", "Edit(.git/**)",
    "Edit(tests/**)", "Edit(config.yaml)", "Edit(AGENTS.md)", "Edit(ISA.md)",
    "Edit(docs/**)", "Edit(data/claims.json)", "Edit(data/ai-*.json)",
    "Edit(data/product-security.json)", "Edit(data/learning_*.json)", "Edit(data/resources.json)", "Edit(data/x_roster.json)",
    "Read(~/.ssh/**)", "Read(~/.claude/**)", "Read(~/.config/**)", "Read(~/.aws/**)",
    "Read(~/.gnupg/**)", "Read(**/.env*)", "Read(.claude/**)",
    "Read(data/_scan.log)", "Read(data/_scan_launchd.log)", "Read(data/_scan_backlog.json)",
    "Read(data/_scan_research_result.json)", "Read(data/_x_list_seen.json)",
    "Read(data/_practitioner_signal.json)", "Read(data/_scan_arguments_signal.json)",
    "Read(**/.git/**)", "Bash(*)", "Task", "mcp__*"
  ]
}}'

# contained_research_claude <prompt> <system-prompt-file> <max_usd> <max_turns> <model>
contained_research_claude() {
  research_allowed
  # RESEARCH_EXEC=1 (set by run_weekly_research.sh, which runs this in a throwaway `bash -c`)
  # replaces that shell with claude, so the wall-clock alarm kills claude itself. Without it
  # claude is a child of the alarmed shell and survives the alarm as an orphan.
  ${RESEARCH_EXEC:+exec} env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u REDDIT_CLIENT_ID -u REDDIT_CLIENT_SECRET \
    SCAN_LOCKED=1 CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1 "$CLAUDE" -p "$1" \
    --model "$5" --effort "${SCAN_EFFORT:-high}" \
    --append-system-prompt-file "$2" \
    --output-format json --permission-mode dontAsk \
    --setting-sources local --strict-mcp-config --mcp-config '{"mcpServers": {}}' \
    --tools "$RESEARCH_TOOLS" --settings "$RESEARCH_SETTINGS" \
    --allowedTools "${RESEARCH_ALLOWED[@]}" \
    --disallowedTools "mcp__*" "Bash" "Task" \
    --max-budget-usd "$3" --max-turns "$4"
}

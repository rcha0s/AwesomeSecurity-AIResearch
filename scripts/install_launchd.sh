#!/usr/bin/env bash
# install_launchd.sh - Install (or remove) the Mac fallback scan as a launchd job.
#
# Runs scripts/run_scan_local.sh daily at HOUR:MINUTE local time. Schedule it
# after the cloud routine: the wrapper is idle on days the cloud run succeeded.
#
# macOS privacy rules (TCC) stop a launchd job from reading ~/Desktop,
# ~/Documents or ~/Downloads, so the job runs from its own clone in
# ~/.local/share/awesomesec-runner (with its own .venv), fast-forwarded to
# origin/main before every run. Its log: <runner>/data/_scan.log.
#
#   scripts/install_launchd.sh              # install, daily 09:30
#   scripts/install_launchd.sh 10 15        # install, daily 10:15
#   SLOT2=13:30 scripts/install_launchd.sh  # also try the day's second scan from 13:30
#   scripts/install_launchd.sh --print-plist [HOUR MINUTE]  # print the plist, change nothing
#   scripts/install_launchd.sh --uninstall
#
# SLOT2=HH:MM (optional; config.yaml budget.daily_runs: 2 must also be set) adds a second
# start at that local time and passes it to the wrapper as SCAN_SLOT2_NOT_BEFORE; from then
# on the hourly tick also asks the guard about the day's second scan. It must be after the
# first scan's time and before the local time at which the UTC day turns (16:00 PST / 17:00
# PDT on a Pacific Mac): the budget day is the UTC date, and the wrapper does nothing while
# the local date is behind it.
#   launchctl kickstart -k "gui/$(id -u)/com.rcha0s.awesomesecurity.daily-scan"   # run now
set -euo pipefail
LABEL="com.rcha0s.awesomesecurity.daily-scan"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
SRC="$(cd "$(dirname "$0")/.." && pwd)"
RUNNER="${SCAN_RUNNER_HOME:-$HOME/.local/share/awesomesec-runner}"
DOMAIN="gui/$(id -u)"

# Optional, opt-in: the scan keeper (scripts/scan_keeper.py tick), every 10 minutes, no model.
# GitHub runs automerge.yml's */30 cron only every 8 to 10 hours, so a scan PR waited 4 to 15
# hours to merge and the second scan found no merged first scan. Each tick reopens a PR with no
# pull_request test run, merges a head the gate passed and GitHub then refused, starts
# automerge.yml when it is the next actor, and logs what needs a person ([keeper] lines in the
# runner's data/_scan.log and ~/.local/share/awesomesec-runner/keeper/STATE.md). It runs from
# its OWN clone, never the runner's: a reset under a running scan would change scripts the
# scan's shell is still reading. Needs the runner's .venv (install the daily job first).
#   scripts/install_launchd.sh --keeper             # install
#   scripts/install_launchd.sh --print-keeper-plist # print the plist, change nothing
#   scripts/install_launchd.sh --uninstall-keeper   # remove
KLABEL="com.rcha0s.awesomesecurity.keeper"
KPLIST="$HOME/Library/LaunchAgents/$KLABEL.plist"
KEEPER_CLONE="${KEEPER_CLONE_HOME:-$HOME/.local/share/awesomesec-keeper-clone}"
render_keeper_plist() {
  local run
  run="cd '$KEEPER_CLONE' || exit 1; export PATH=\"\$PATH:/opt/homebrew/bin:/usr/local/bin:\$HOME/.local/bin\"; git -c http.lowSpeedLimit=1000 -c http.lowSpeedTime=60 fetch -q origin main && git reset -q --hard origin/main || exit 1; '$RUNNER/.venv/bin/python' scripts/scan_keeper.py tick 2>&1 | sed 's/^/[keeper] /' >> '$RUNNER/data/_scan.log'"
  run="${run//&/&amp;}" # the command's 2>&1 is a bare & in XML; plutil -lint rejects it
  cat <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$KLABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>-c</string><string>$run</string></array>
  <key>WorkingDirectory</key><string>$RUNNER</string>
  <key>StartInterval</key><integer>600</integer>
  <key>ExitTimeOut</key><integer>600</integer>
  <key>StandardOutPath</key><string>$RUNNER/data/_scan_launchd.log</string>
  <key>StandardErrorPath</key><string>$RUNNER/data/_scan_launchd.log</string>
</dict>
</plist>
EOF
}
keeper_path_ok() {
  if [[ "$RUNNER$KEEPER_CLONE" == *[\'\&\<\>]* ]]; then
    echo "install_launchd: paths can't contain ' & < >" >&2
    exit 1
  fi
  if [[ "$KEEPER_CLONE" == "$RUNNER" ]]; then
    echo "install_launchd: the keeper needs its own clone, not the runner's" >&2
    exit 1
  fi
}
# Unloading while a tick runs could stop it between a PR's close and its reopen.
keeper_refuse_if_running() {
  local state
  state="$(launchctl print "$DOMAIN/$KLABEL" 2>/dev/null || true)"
  if [[ "${FORCE:-}" != 1 && "$state" == *"state = running"* ]]; then
    echo "install_launchd: a keeper tick is running now; re-run in a minute (FORCE=1 kills it)" >&2
    exit 1
  fi
}
if [[ "${1:-}" == "--uninstall-keeper" ]]; then
  keeper_refuse_if_running
  launchctl bootout "$DOMAIN/$KLABEL" 2>/dev/null || true
  rm -f "$KPLIST"
  echo "Removed $KLABEL"
  exit 0
fi
if [[ "${1:-}" == "--print-keeper-plist" ]]; then
  keeper_path_ok
  render_keeper_plist
  exit 0
fi
if [[ "${1:-}" == "--keeper" ]]; then
  keeper_path_ok
  if [[ ! -x "$RUNNER/.venv/bin/python" ]]; then
    echo "install_launchd: install the daily job first (the runner's .venv is missing)" >&2
    exit 1
  fi
  if [[ ! -d "$KEEPER_CLONE/.git" ]]; then
    mkdir -p "$(dirname "$KEEPER_CLONE")"
    git clone -q "$(git -C "$SRC" remote get-url origin)" "$KEEPER_CLONE"
  fi
  git -C "$KEEPER_CLONE" fetch -q origin main
  git -C "$KEEPER_CLONE" reset -q --hard origin/main
  mkdir -p "$HOME/Library/LaunchAgents" "$RUNNER/data"
  NEW="$KPLIST.new"
  render_keeper_plist >"$NEW"
  plutil -lint "$NEW" >/dev/null
  mv "$NEW" "$KPLIST"
  keeper_refuse_if_running
  launchctl bootout "$DOMAIN/$KLABEL" 2>/dev/null || true
  launchctl bootstrap "$DOMAIN" "$KPLIST"
  echo "Installed $KLABEL: every 10 minutes from $KEEPER_CLONE, [keeper] lines in $RUNNER/data/_scan.log"
  exit 0
fi

# Optional, opt-in: the X list collector (scripts/ingest_x_list.py --collect), every
# 3 hours, from the runner clone. A background tab loads only 5 to 10 posts per
# read, so one read per day would miss most of a 24h window; each run upserts into
# data/_x_list_seen.json (48h) and the daily scan merges it. Local Mac only, read-only,
# never activates the tab. Needs the runner clone (install the daily job first).
#   scripts/install_launchd.sh --xlist            # install
#   scripts/install_launchd.sh --uninstall-xlist  # remove
XLABEL="com.rcha0s.awesomesecurity.xlist"
XPLIST="$HOME/Library/LaunchAgents/$XLABEL.plist"
if [[ "${1:-}" == "--uninstall-xlist" ]]; then
  launchctl bootout "$DOMAIN/$XLABEL" 2>/dev/null || true
  rm -f "$XPLIST"
  echo "Removed $XLABEL"
  exit 0
fi
if [[ "${1:-}" == "--xlist" ]]; then
  if [[ "$RUNNER" == *[\'\&\<\>]* || ! -d "$RUNNER/.git" ]]; then
    echo "install_launchd: install the daily job first (runner clone missing or unsafe path)" >&2
    exit 1
  fi
  mkdir -p "$HOME/Library/LaunchAgents" "$RUNNER/data"
  XRUN="cd '$RUNNER' || exit 1; export PATH=\"\$PATH:/opt/homebrew/bin:/usr/local/bin:\$HOME/.local/bin\" SCAN_RUNNER=local; git fetch -q origin main; git reset -q --hard origin/main; .venv/bin/python scripts/ingest_x_list.py --collect 2>&1 | sed 's/^/[x-list] /' >> data/_scan.log"
  XRUN_XML="${XRUN//&/&amp;}" # the command's 2>&1 is a bare & in XML; plutil -lint rejects it
  NEW="$XPLIST.new"
  cat >"$NEW" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$XLABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>-c</string><string>$XRUN_XML</string></array>
  <key>WorkingDirectory</key><string>$RUNNER</string>
  <key>StartInterval</key><integer>10800</integer>
  <key>StandardOutPath</key><string>$RUNNER/data/_scan_launchd.log</string>
  <key>StandardErrorPath</key><string>$RUNNER/data/_scan_launchd.log</string>
</dict>
</plist>
EOF
  plutil -lint "$NEW" >/dev/null
  mv "$NEW" "$XPLIST"
  launchctl bootout "$DOMAIN/$XLABEL" 2>/dev/null || true
  launchctl bootstrap "$DOMAIN" "$XPLIST"
  echo "Installed $XLABEL: every 3 hours, logs [x-list] lines to $RUNNER/data/_scan.log"
  exit 0
fi

# Reloading the job kills a scan in progress (launchd sends it SIGTERM). The
# 11-06 scan died that way mid-ingest, so a running scan blocks a reinstall or
# an uninstall.
refuse_if_running() {
  local state
  state="$(launchctl print "$DOMAIN/$LABEL" 2>/dev/null || true)"
  if [[ "${FORCE:-}" != 1 && "$state" == *"state = running"* ]]; then
    echo "install_launchd: a scan is running now; re-run when it finishes (FORCE=1 kills it)" >&2
    exit 1
  fi
}

if [[ "${1:-}" == "--uninstall" ]]; then
  refuse_if_running
  launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
  rm -f "$PLIST"
  echo "Removed $LABEL"
  exit 0
fi

PRINT_ONLY=""
if [[ "${1:-}" == "--print-plist" ]]; then
  PRINT_ONLY=1
  shift
fi
HOUR="${1:-9}"
MINUTE="${2:-30}"
[[ "$HOUR" =~ ^[0-9]{1,2}$ && "$MINUTE" =~ ^[0-9]{1,2}$ ]] || {
  echo "install_launchd: HOUR and MINUTE must be numbers" >&2
  exit 1
}
HOUR=$((10#$HOUR)) MINUTE=$((10#$MINUTE)) # "09" is not octal
((HOUR <= 23 && MINUTE <= 59)) || {
  echo "install_launchd: HOUR must be 0-23 and MINUTE 0-59" >&2
  exit 1
}
FIRST="$(printf '%02d:%02d' "$HOUR" "$MINUTE")"
SLOT2="${SLOT2:-}"
if [[ -n "$SLOT2" ]]; then
  [[ "$SLOT2" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]] || {
    echo "install_launchd: SLOT2 must be HH:MM (24-hour, two digits each)" >&2
    exit 1
  }
  [[ "$FIRST" < "$SLOT2" ]] || {
    echo "install_launchd: SLOT2 $SLOT2 must be after the first scan's $FIRST" >&2
    exit 1
  }
  # The local clock time at the next UTC midnight: from then until local midnight the
  # local date is behind the UTC budget day, and the wrapper does nothing.
  midnight=$((($(date +%s) / 86400 + 1) * 86400))
  TURN="$(date -r "$midnight" +%H:%M 2>/dev/null || date -d "@$midnight" +%H:%M)" # BSD, GNU
  if [[ "$FIRST" < "$TURN" && ! "$SLOT2" < "$TURN" ]]; then
    echo "install_launchd: SLOT2 $SLOT2 must be before $TURN, when the UTC day turns here" >&2
    exit 1
  fi
fi

# The plist for $LABEL. $RUN and $RUNNER go in unescaped: the caller refuses ' & < >.
render_plist() {
  local slot2_env="" when
  when="<dict><key>Hour</key><integer>$HOUR</integer><key>Minute</key><integer>$MINUTE</integer></dict>"
  if [[ -n "$SLOT2" ]]; then
    slot2_env="<key>SCAN_SLOT2_NOT_BEFORE</key><string>$SLOT2</string>"
    when="<array>$when<dict><key>Hour</key><integer>$((10#${SLOT2%:*}))</integer><key>Minute</key><integer>$((10#${SLOT2#*:}))</integer></dict></array>"
  fi
  cat <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>-c</string><string>$RUN</string></array>
  <key>WorkingDirectory</key><string>$RUNNER</string>
  <key>StartCalendarInterval</key>
  $when
  <key>StartInterval</key><integer>3600</integer>
  <key>ExitTimeOut</key><integer>60</integer>
  <key>EnvironmentVariables</key>
  <dict><key>SCAN_NOT_BEFORE</key><string>$FIRST</string>$slot2_env</dict>
  <key>StandardOutPath</key><string>$RUNNER/data/_scan_launchd.log</string>
  <key>StandardErrorPath</key><string>$RUNNER/data/_scan_launchd.log</string>
</dict>
</plist>
EOF
}

# The path goes into XML and a single-quoted shell string unescaped.
if [[ "$RUNNER" == *[\'\&\<\>]* ]]; then
  echo "install_launchd: runner path can't contain ' & < >: $RUNNER" >&2
  exit 1
fi
# Match main first, so the wrapper itself is main's current version. If that
# fails (offline), the wrapper's own fetch fails too and raises the alert.
RUN="cd '$RUNNER' || exit 1; git fetch -q origin main; git reset -q --hard origin/main; exec /bin/bash scripts/run_scan_local.sh"
if [[ -n "$PRINT_ONLY" ]]; then
  render_plist
  exit 0
fi
refuse_if_running
if [[ ! -d "$RUNNER/.git" ]]; then
  mkdir -p "$(dirname "$RUNNER")"
  git clone -q "$(git -C "$SRC" remote get-url origin)" "$RUNNER"
fi
# Machine-owned clone: always match main, even if it diverged.
git -C "$RUNNER" fetch -q origin main
git -C "$RUNNER" reset -q --hard origin/main
# macOS's /usr/bin/python3 is too old for requirements.txt; uv brings 3.12.
# Built aside and swapped in only once it works, so a failed re-install
# leaves the scheduled job its old venv.
rm -rf "$RUNNER/.venv.new"
uv venv -q --python 3.12 "$RUNNER/.venv.new"
VIRTUAL_ENV="$RUNNER/.venv.new" uv pip install -q -r "$RUNNER/requirements.txt"
rm -rf "$RUNNER/.venv"
mv "$RUNNER/.venv.new" "$RUNNER/.venv"
mkdir -p "$HOME/Library/LaunchAgents" "$RUNNER/data"
NEW="$PLIST.new"
render_plist >"$NEW"
plutil -lint "$NEW" >/dev/null
mv "$NEW" "$PLIST"
refuse_if_running # again: the venv rebuild above takes a while, and a tick may have started
launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
launchctl bootstrap "$DOMAIN" "$PLIST"
echo "Installed $LABEL: daily at $FIRST${SLOT2:+ (second scan from $SLOT2)} plus an hourly catch-up tick, runs from $RUNNER (logs in its data/)"

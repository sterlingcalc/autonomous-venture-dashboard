#!/usr/bin/env bash
# Runs when a Claude session is about to finish. Three quick checks that read only (a few seconds).
# If one fails, Claude is told which and carries on to put it right. It asks once: if the session
# has already been sent back by this check, it is let through, so a fault that belongs to another
# run can never hold a session in a loop. To add a check, add a line to the list below.
input=$(cat)
case "$input" in *'"stop_hook_active":true'*|*'"stop_hook_active": true'*) exit 0 ;; esac
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
[ -f tools/money.mjs ] || exit 0

failed=""
run() { # name, then the command
  local name="$1"; shift
  local out
  if ! out=$("$@" 2>&1); then
    failed="${failed}
--- ${name} failed: $*
$(printf '%s' "$out" | tail -n 15)"
  fi
}
run "Money check"       node tools/money.mjs --check
run "Reinvestment card spend log" node tools/spend-log.mjs
run "Links between our own pages" node tools/check-links.mjs --inside-only
# Lab site check removed 7 Dec 2026: Tom manages autonomousventurelab.co.uk himself.
run "List of businesses in step" node tools/ventures.mjs --check

if [ -n "$failed" ]; then
  printf 'Checks before finishing did not pass. Put these right (or say plainly why not) before ending:%s\n' "$failed" >&2
  exit 2
fi
exit 0

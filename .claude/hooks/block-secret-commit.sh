#!/usr/bin/env bash
# Runs before every command line Claude uses. It only looks at "git commit" and "git push", and stops
# the command when a file being committed is a key file, or when the lines being added look like a key.
# It prints file names and the kind of key only, never the key itself.
input=$(cat)
cmd=$(printf '%s' "$input" | python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("tool_input",{}).get("command",""))
except Exception: pass' 2>/dev/null)
case "$cmd" in *"git commit"*|*"git push"*) ;; *) exit 0 ;; esac
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0

names='(^|/)\.env($|\.)|(^|/)\.dev\.vars|\.pem$|\.key$|\.p12$|(^|/)(upload-)?keys\.json$|credentials[^/]*\.json$|service-account[^/]*\.json$'
looks='sk-ant-[A-Za-z0-9_-]{20,}|sk_live_[A-Za-z0-9]{16,}|rk_live_[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{20,}'

# What is about to go: staged changes, changes "git commit -a" would pick up, and commits not yet pushed.
base=$(git rev-parse --verify -q '@{upstream}' 2>/dev/null || git rev-parse --verify -q origin/main 2>/dev/null || echo HEAD)
files=$( { git diff --cached --name-only --diff-filter=AM; git diff --name-only --diff-filter=AM; git diff --name-only --diff-filter=AM "$base" HEAD 2>/dev/null; } | sort -u | grep -v '^\.env\.example$')
bad_names=$(printf '%s\n' "$files" | grep -E "$names")
added=$( { git diff --cached -U0; git diff -U0; git diff -U0 "$base" HEAD 2>/dev/null; } | grep '^+' | grep -v '^+++' | grep -v 'block-secret-commit\|audit\.sh')
kinds=$(printf '%s\n' "$added" | grep -oE "$looks" | cut -c1-8 | sort -u | tr '\n' ' ')

if [ -n "$bad_names" ] || [ -n "$kinds" ]; then
  {
    echo "Stopped: this commit or push would put a key or a private file into a public repository."
    [ -n "$bad_names" ] && echo "Key files: $(printf '%s' "$bad_names" | tr '\n' ' ')"
    [ -n "$kinds" ] && echo "Lines that look like a key (first letters only): $kinds"
    echo "Take the file or the line out (git restore --staged <file>), and never print the key."
  } >&2
  exit 2
fi
exit 0

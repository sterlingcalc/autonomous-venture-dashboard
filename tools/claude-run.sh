#!/usr/bin/env bash
# Runs Claude once from a script, with no screen, and keeps a short record of the run for the app.
# Use:  bash tools/claude-run.sh "<a short name for the run>" "<the task>"
#
# - Claude is asked for JSON (--output-format json) and given 5 turns at most (--max-turns 5), with
#   tools that only read. So a run from here can look and report; it cannot change a file.
# - It needs CLAUDE_CODE_OAUTH_TOKEN in the environment (the owner's Claude subscription). Without
#   it, it says so and does nothing. The key is never printed.
# - It adds one line to claude-runs.json (the last 30 runs): when, the name, whether it worked, how
#   many turns, how long, and the first 600 letters of what Claude said. The full answer is printed
#   to the file named in CLAUDE_RUN_OUT, if set, for the step that called this.
set -uo pipefail
name="${1:?give the run a short name}"; task="${2:?give the task}"
cd "$(git rev-parse --show-toplevel)"
if [ -z "${CLAUDE_CODE_OAUTH_TOKEN:-}" ]; then echo "CLAUDE_CODE_OAUTH_TOKEN is not saved, so Claude was not run."; exit 0; fi
command -v claude >/dev/null 2>&1 || npm install -g @anthropic-ai/claude-code >/dev/null 2>&1 || { echo "Claude Code could not be installed."; exit 0; }

raw=$(mktemp)
# Foreground, with a time limit: nothing is left running when the job ends.
timeout 600 claude -p "$task" --output-format json --max-turns 5 --allowedTools "Read,Grep,Glob" > "$raw" 2>/dev/null
code=$?

RUN_NAME="$name" RUN_CODE="$code" RUN_RAW="$raw" node - <<'JS'
const fs = require("fs");
let r = {};
try { r = JSON.parse(fs.readFileSync(process.env.RUN_RAW, "utf8")); } catch (e) { /* no JSON came back */ }
const text = typeof r.result === "string" ? r.result : "";
const ok = process.env.RUN_CODE === "0" && r.is_error === false && !!text;
const line = {
  at: new Date().toISOString().replace(/\.\d+Z$/, "Z"),
  name: process.env.RUN_NAME.slice(0, 80),
  ok,
  status: ok ? "finished" : r.subtype === "error_max_turns" ? "ran out of turns" : process.env.RUN_CODE === "124" ? "ran out of time" : "failed",
  turns: Number(r.num_turns) || 0,
  seconds: Math.round((Number(r.duration_ms) || 0) / 1000),
  summary: text.replace(/\s+/g, " ").trim().slice(0, 600),
};
let file = { _note: "The last 30 times Claude was run from a script (tools/claude-run.sh), newest first. Written by that script: never edit by hand.", runs: [] };
try { const f = JSON.parse(fs.readFileSync("claude-runs.json", "utf8")); if (Array.isArray(f.runs)) file.runs = f.runs; } catch (e) { /* first run */ }
file.updated = line.at;
file.runs = [line].concat(file.runs).slice(0, 30);
fs.writeFileSync("claude-runs.json", JSON.stringify(file, null, 2) + "\n");
if (process.env.CLAUDE_RUN_OUT) fs.writeFileSync(process.env.CLAUDE_RUN_OUT, text || "Claude gave no answer (" + line.status + ").");
console.log("Claude run '" + line.name + "': " + line.status + ", " + line.turns + " turns, " + line.seconds + " seconds.");
JS
rm -f "$raw"
exit 0

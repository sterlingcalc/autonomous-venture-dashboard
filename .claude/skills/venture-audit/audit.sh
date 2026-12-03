#!/usr/bin/env bash
# The checks before a lab site change goes live. Reads only. Prints file names and kinds, never a key.
# Use: bash .claude/skills/venture-audit/audit.sh [site folder name] [--all]
cd "$(git rev-parse --show-toplevel)" || exit 2
here=".claude/skills/venture-audit"
site=""; all=""
for a in "$@"; do case "$a" in --all) all="--all" ;; *) site="$a" ;; esac; done
[ -z "$site" ] || [ -d "sites/$site" ] || { echo "No folder sites/$site"; exit 2; }
fail=0
scope="."; [ -z "$site" ] || scope="sites/$site"

echo "== 1. Links between our own pages"
if out=$(node tools/check-links.mjs --inside-only 2>&1); then echo "  ok"; else echo "$out" | tail -n 20; echo "  FAIL"; fail=1; fi

echo "== 2. Keys and private details in tracked files"
looks='sk-ant-[A-Za-z0-9_-]{20,}|sk_live_[A-Za-z0-9]{16,}|rk_live_[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|xox[baprs]-[A-Za-z0-9-]{20,}'
names='(^|/)\.env($|\.)|(^|/)\.dev\.vars|\.pem$|\.key$|\.p12$|(^|/)(upload-)?keys\.json$|credentials[^/]*\.json$|service-account[^/]*\.json$'
hits=$(git grep -IlE "$looks" -- . ':!.claude/hooks/block-secret-commit.sh' ":!$here/audit.sh" 2>/dev/null)
keyfiles=$(git ls-files | grep -E "$names" | grep -v '^\.env\.example$')
if [ -n "$hits$keyfiles" ]; then echo "  FAIL  looks like a key in: $(echo $hits $keyfiles)"; fail=1; else echo "  ok    nothing shaped like a key"; fi
mails=$(git grep -IohE '[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+' -- "$scope" ':!*.min.js' ':!fonts' 2>/dev/null \
  | grep -vE '\.(png|jpg|svg|js|css|woff2?)$' | grep -viE '^(support|hello)@|@(example|users\.noreply\.github|anthropic)\.|^noreply@|^git@|@v?[0-9]' | sort | uniq -c | sort -rn | head -n 15)
if [ -n "$mails" ]; then echo "  WARN  email addresses to read through (an official source's address can be right):"; echo "$mails" | sed 's/^/        /'; else echo "  ok    no email address apart from the lab's own"; fi

echo "== 3. Secrets the workflows expect (prove each by running its workflow and reading the log)"
grep -ohE 'secrets\.[A-Z0-9_]+' .github/workflows/*.yml | sort -u | sed 's/secrets\./  /' | grep -v GITHUB_TOKEN

echo "== 4. Settings each site needs"
for d in sites/${site:-*}/; do
  s=$(basename "$d"); line="  $s:"; bad=""
  [ -f "$d/index.html" ] || bad="$bad no-home-page"
  [ -f "$d/sitemap.xml" ] || bad="$bad no-sitemap.xml"
  grep -q "\"$s\"" tools/page-views.config.json || [ "$s" = autonomous-venture-lab ] || bad="$bad not-in-page-views.config.json"
  if grep -q "sites/$s" .github/workflows/connect-own-addresses.yml; then
    [ -f "$d/404.html" ] || bad="$bad no-404.html"; [ -f "$d/robots.txt" ] || bad="$bad no-robots.txt"
  fi
  if [ -n "$bad" ]; then echo "$line FAIL$bad"; fail=1; else echo "$line ok"; fi
done

echo "== 5. Phone width"
if NODE_PATH="${NODE_PATH:-$(npm root -g 2>/dev/null)}" node "$here/phone-check.cjs" $site $all; then :; else fail=1; fi

echo "== 6. Worker settings (only for a site with a wrangler.jsonc)"
found=0
for w in sites/${site:-*}/wrangler.jsonc; do
  [ -f "$w" ] || continue; found=1
  if (cd "$(dirname "$w")" && npx --yes wrangler@4 deploy --dry-run >/tmp/wrangler-dry.txt 2>&1); then echo "  ok    $w"; else tail -n 12 /tmp/wrangler-dry.txt; echo "  FAIL  $w"; fail=1; fi
done
[ "$found" -eq 1 ] || echo "  none  no site here is a Worker, so there is nothing to check"

[ "$fail" -eq 0 ] && echo "== All checks passed." || { echo "== Something failed: see FAIL above."; exit 1; }

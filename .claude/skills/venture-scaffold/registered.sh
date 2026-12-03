#!/usr/bin/env bash
# Says whether a site is in every place a lab site must be registered. Reads only.
# Use: bash .claude/skills/venture-scaffold/registered.sh <site folder name>
id="$1"; [ -n "$id" ] || { echo "Give the site's folder name, for example: fair-notice"; exit 2; }
cd "$(git rev-parse --show-toplevel)" || exit 2
miss=0
ok()  { echo "  ok       $1"; }
no()  { echo "  MISSING  $1"; miss=$((miss+1)); }
note(){ echo "  note     $1"; }
has() { [ -e "$1" ] && ok "$1" || no "$1"; }

echo "Site: $id"
has "sites/$id/index.html"; has "sites/$id/sitemap.xml"; has "sites/$id/share.png"
has "tools/build_$(echo "$id" | tr - _).py"
has ".claude/rules/$id.md"
python3 - "$id" <<'P' || miss=$((miss+1))
import json,sys
i=sys.argv[1]; bad=0
def say(good,what):
    global bad
    print(("  ok       " if good else "  MISSING  ")+what); bad+= (not good)
d=json.load(open('data.json')); h=json.load(open('hq-state.json'))
v=[x for x in d.get('ventures',[]) if x.get('id')==i]
say(bool(v),'data.json: a business with this id')
if v:
    p=v[0].get('playbook') or {}
    say(bool(p.get('site')),'data.json: playbook.site (the website check needs it)')
    for k in ('what_it_does','how_it_makes_money','what_was_built','how_it_runs','what_you_need_to_do'):
        say(bool(p.get(k)),'data.json: playbook.'+k)
hv=h.get('ventures',[]); hv=hv.values() if isinstance(hv,dict) else hv
say(i in json.dumps(h.get('ventures','')),'hq-state.json: the business under ventures')
say(i in json.load(open('tools/page-views.config.json')).get('sites',{}),'tools/page-views.config.json')
say(i in json.load(open('tools/ventures.config.json')).get('ventures',{}),'tools/ventures.config.json: launch day and main figure')
say(any(x.get('id')==i for x in json.load(open('VENTURES.json')).get('ventures',[])),'VENTURES.json (run: node tools/ventures.mjs)')
L=json.load(open('tools/lab-site.config.json'))
say(i in L.get('lines',{}) and i in L.get('colours',{}),'tools/lab-site.config.json: lines and colours')
sys.exit(1 if bad else 0)
P
grep -q "'$id'" tools/share-pictures.cjs && ok "tools/share-pictures.cjs" || no "tools/share-pictures.cjs"
grep -q "sites/$id/" 404.html && ok "404.html at the top" || no "404.html at the top (a line for this site)"
if grep -q "sites/$id" .github/workflows/connect-own-addresses.yml; then
  ok "connect-own-addresses.yml (has its own address)"
  has "sites/$id/404.html"; has "sites/$id/robots.txt"
else
  note "no address of its own yet (not in connect-own-addresses.yml)"
fi
[ "$miss" -eq 0 ] && echo "All in place." || { echo "$miss thing(s) missing."; exit 1; }

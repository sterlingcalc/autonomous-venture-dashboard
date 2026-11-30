#!/usr/bin/env python3
"""Builds the Fair Notice pages in sites/fair-notice/ from grounds.json.

Run from the top of the repository:  python3 tools/build_fair_notice.py
Change CHECKED whenever the facts are re-checked against GOV.UK.
"""
import html
import json
import os

BASE = "https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/fair-notice/"
OUT = os.path.join(os.path.dirname(__file__), "..", "sites", "fair-notice")
CHECKED = "30 November 2026"
CHECKED_ISO = "2026-11-30"

SRC_GROUNDS = "https://www.gov.uk/government/publications/grounds-for-possession-guidance-for-landlords-and-letting-agents/grounds-for-possession-guidance-for-landlords-and-letting-agents"
SRC_NOTICE = "https://www.gov.uk/evicting-tenants/giving-notice-to-evict-tenants"
SRC_RENT = "https://www.gov.uk/guidance/renting-out-your-property-guidance-for-landlords-and-letting-agents/rent-increases"
SRC_TENANTS = "https://www.gov.uk/guidance/renters-rights-act-overview-for-tenants"

grounds = json.load(open(os.path.join(OUT, "grounds.json"), encoding="utf-8"))
e = html.escape


def page(path, title, desc, body, depth, script=""):
    up = "../" * depth
    url = BASE + path
    doc = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="en_GB">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{up or './'}">Fair <span>Notice</span></a>
<nav><a href="{up}eviction-notice-checker/">Eviction notice</a><a href="{up}rent-increase-checker/">Rent increase</a></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<p><b>Fair Notice</b> is a free, independent guide to the renting rules in England. It is general information, not legal advice, and it is not run by the government. The rules are different in Wales, Scotland and Northern Ireland.</p>
<p>Facts last checked against GOV.UK on {CHECKED}. If you have been given a notice or are worried about losing your home, get free advice from <a href="https://england.shelter.org.uk/" rel="noopener">Shelter</a> or <a href="https://www.citizensadvice.org.uk/housing/" rel="noopener">Citizens Advice</a>.</p>
</div></footer>
{script}
</body>
</html>
"""
    full = os.path.join(OUT, path, "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(doc)


DATE_JS = """
function parseDay(v){if(!v)return null;var p=v.split('-');var d=new Date(Date.UTC(+p[0],+p[1]-1,+p[2]));return isNaN(d)?null:d;}
function addMonths(d,n){var y=d.getUTCFullYear(),m=d.getUTCMonth()+n,day=d.getUTCDate();var last=new Date(Date.UTC(y,m+1,0)).getUTCDate();return new Date(Date.UTC(y,m,Math.min(day,last)));}
function addDays(d,n){return new Date(d.getTime()+n*86400000);}
function nice(d){return d.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
function later(a,b){return a>b?a:b;}
function today(){var t=new Date();var m=('0'+(t.getMonth()+1)).slice(-2),d=('0'+t.getDate()).slice(-2);return t.getFullYear()+'-'+m+'-'+d;}
"""

# ---------- Home ----------
home = f"""
<h1>Check a renting notice in England, free</h1>
<p class="lead">The renting rules in England changed on 1 May 2026. These free checkers tell you, in plain English, whether the dates on an eviction notice or a rent increase follow the new rules.</p>
<div class="tools">
<a href="eviction-notice-checker/"><b>Eviction notice checker</b>Pick the reason on the notice and the date it was given. See how much notice the landlord must give and the earliest day they can go to court.</a>
<a href="rent-increase-checker/"><b>Rent increase checker</b>Enter a few dates to see the earliest day a new rent can start, and whether a proposed date is too soon.</a>
</div>

<h2>The new rules at a glance</h2>
<div class="card">
<ul>
<li><b>Evictions need a reason.</b> A landlord must give a written notice on Form 3A that says which legal reason they are using. Each reason has its own minimum notice period, from none at all up to 4 months.</li>
<li><b>You do not have to leave when the notice runs out.</b> The landlord has to ask a court for a possession order first.</li>
<li><b>"No-fault" section 21 notices are on the way out.</b> One given before 1 May 2026 usually cannot be used to start an eviction after 31 July 2026.</li>
<li><b>Rent can go up once a year at most</b>, and not in the first 12 months of a new tenancy. The landlord must use Form 4A and give at least 2 months' notice.</li>
<li><b>Tenants can challenge a rent increase</b> that is above the market rent by asking the First-tier Tribunal to decide.</li>
<li><b>Rent in advance is capped.</b> After you sign, a landlord can ask for no more than 1 month's rent in advance, and nothing before you sign.</li>
<li><b>No bidding wars.</b> The advert must show a price and the landlord cannot accept or encourage offers above it.</li>
<li><b>Tenants can leave with 2 months' notice</b>, given in writing. A shorter time can be agreed in writing.</li>
<li><b>You can ask to keep a pet.</b> The landlord must consider the request and should give a reason if they say no.</li>
</ul>
</div>
<p>Sources: GOV.UK guides for <a href="{SRC_TENANTS}" rel="noopener">tenants</a>, on <a href="{SRC_NOTICE}" rel="noopener">giving notice</a>, on <a href="{SRC_GROUNDS}" rel="noopener">reasons for eviction</a> and on <a href="{SRC_RENT}" rel="noopener">rent increases</a>.</p>

<h2>Who is this for?</h2>
<p>Private tenants who have had a notice and want to know where they stand, and landlords who want to get their dates right before sending one. It covers private renting in England only.</p>
"""
page("", "Fair Notice: free eviction notice and rent increase checkers for England",
     "Free plain-English checkers for the renting rules that began in England on 1 May 2026. Check eviction notice periods and rent increase dates in seconds.",
     home, 0)

# ---------- Eviction notice checker ----------
common = [g for g in grounds if g.get("common")]
other = [g for g in grounds if not g.get("common")]


def opt(g):
    return f'<option value="{e(g["g"])}">{e(g["name"])} (Ground {e(g["g"])})</option>'


rows = "\n".join(
    f'<tr id="ground-{e(g["g"].lower())}"><td class="n">{e(g["g"])}</td><td><b>{e(g["name"])}</b><br>{e(g["when"])}<br><span class="hint">Who can use it: {e(g["who"])}.</span></td>'
    f'<td class="n">{e(g["notice"])}</td><td><span class="pill{" c" if g["type"] != "Must-grant" else ""}">{e(g["type"])}</span></td></tr>'
    for g in grounds
)

evict = f"""
<h1>Eviction notice checker</h1>
<p class="lead">Pick the reason written on the notice and the date it was given. See how much notice the law asks for and the earliest day the landlord can go to court. For private renting in England, for notices given on or after 1 May 2026.</p>

<div class="card">
<label for="ground">Reason on the notice
<span class="hint">The notice (Form 3A) lists one or more numbered "grounds". If yours lists several, check each one in turn.</span></label>
<select id="ground">
<optgroup label="Most common reasons">
{chr(10).join(opt(g) for g in common)}
</optgroup>
<optgroup label="Less common and specialist reasons">
{chr(10).join(opt(g) for g in other)}
</optgroup>
</select>
<label for="given">Date the notice was given
<span class="hint">The day the tenant received it. If it came by post, allow a few extra days.</span></label>
<input type="date" id="given">
<div id="startbox" class="hidden">
<label for="start">Date the tenancy began (optional)
<span class="hint">This reason cannot be used in the first 12 months of a new tenancy.</span></label>
<input type="date" id="start">
</div>
<button id="go" type="button">Check the notice</button>
</div>
<div id="out" aria-live="polite"></div>

<div class="note"><b>Important:</b> this is a guide to the dates only. A notice can be wrong for other reasons, and a court makes the final decision. If you have been given a notice, get free advice from <a href="https://england.shelter.org.uk/" rel="noopener">Shelter</a> or <a href="https://www.citizensadvice.org.uk/housing/" rel="noopener">Citizens Advice</a> as soon as you can.</div>

<h2>How eviction works now</h2>
<ul>
<li>The landlord must fill in <b>Form 3A</b> and say which numbered reason, or "ground", they are relying on.</li>
<li>Each reason has a minimum notice period. It is usually <b>4 months</b> when the tenant has done nothing wrong, <b>2 months</b> in some specialist cases, and shorter when the tenant is at fault, for example when rent is owed.</li>
<li>The tenant <b>does not have to leave during the notice period</b>. When it ends, the landlord can apply to a court for a possession order.</li>
<li>A landlord usually has <b>up to 12 months</b> to apply to the court after giving the notice.</li>
<li>With a <b>"must-grant"</b> reason, the court must order the tenant to leave if the landlord proves the reason. With a <b>"court decides"</b> reason, the court only does so if it thinks it is reasonable.</li>
<li>A court will not order a tenant to leave if the landlord has not dealt with the <b>deposit</b> properly, for example by protecting it in a government-approved scheme. This does not apply to the two antisocial behaviour reasons (Grounds 7A and 14).</li>
<li>Old-style <b>section 21 "no-fault" notices</b> given before 1 May 2026 usually cannot be used to start an eviction after 31 July 2026.</li>
</ul>

<h2>Every reason and its notice period</h2>
<p>All {len(grounds)} reasons in the government's guide for landlords, in plain English.</p>
<div class="tablewrap"><table>
<thead><tr><th>Ground</th><th>Reason and when it applies</th><th>Minimum notice</th><th>Type</th></tr></thead>
<tbody>
{rows}
</tbody></table></div>
<p>Sources: GOV.UK, <a href="{SRC_GROUNDS}" rel="noopener">Grounds for possession: guidance for landlords and letting agents</a> and <a href="{SRC_NOTICE}" rel="noopener">Giving notice to evict tenants</a>. Checked on {CHECKED}.</p>
"""

evict_js = "<script>\nvar GROUNDS=" + json.dumps(
    {g["g"]: {k: g[k] for k in ("name", "type", "notice", "m", "d") + tuple(x for x in ("min12", "immediate") if g.get(x))} for g in grounds},
    separators=(",", ":")) + ";\n" + DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
$('given').value=today();
function toggle(){var g=GROUNDS[$('ground').value];$('startbox').classList.toggle('hidden',!g.min12);}
$('ground').addEventListener('change',toggle);toggle();
$('go').addEventListener('click',function(){
  var key=$('ground').value,g=GROUNDS[key],given=parseDay($('given').value),out=$('out');
  if(!given){out.innerHTML='<div class="result warn"><div class="big">Please enter the date the notice was given.</div></div>';return;}
  var h='',cls='result',items=[];
  if(given<parseDay('2026-05-01')){
    out.innerHTML='<div class="result warn"><div class="big">This notice was given before 1 May 2026</div>Different rules applied then. A notice given before 1 May 2026 can only be used to start a court case for a limited time, and no later than 31 July 2026. This checker covers notices given on or after 1 May 2026.</div>';return;
  }
  if(g.immediate){
    h='<div class="big">No waiting time for Ground '+key+'</div>The landlord can apply to court straight away. The court cannot make an order until at least 14 days after the notice date, which is <b>'+nice(addDays(given,14))+'</b>.';
  }else{
    var end=g.m?addMonths(given,g.m):addDays(given,g.d);
    var start=g.min12?parseDay($('start').value):null,pushed=false;
    if(start){var yr=addMonths(start,12);if(yr>end){end=yr;pushed=true;}}
    h='<div class="big">Earliest court date: '+nice(end)+'</div>Ground '+key+' ('+g.name+') needs at least <b>'+g.notice+"</b> of notice. Counting from "+nice(given)+', the landlord cannot apply to court before <b>'+nice(end)+'</b>.';
    if(pushed)items.push('The date is later than '+g.notice+' because this reason cannot be used in the first 12 months of the tenancy, so the notice must not run out before then.');
    else if(g.min12)items.push('This reason cannot be used in the first 12 months of a new tenancy. Add the tenancy start date above to check that too.');
    items.push('If the date written on the notice is earlier than this, the notice may be too short. Get advice before doing anything.');
  }
  items.push('The tenant does not have to leave when the notice period ends. The landlord must get a court order first.');
  items.push(g.type==='Must-grant'?'This is a "must-grant" reason: if the landlord proves it, the court must order the tenant to leave.':'This is a "court decides" reason: the court only orders the tenant to leave if it thinks that is reasonable.');
  items.push('The landlord usually has up to 12 months from giving the notice to apply to court.');
  out.innerHTML='<div class="'+cls+'">'+h+'<ul><li>'+items.join('</li><li>')+'</li></ul><p style="margin:10px 0 0"><a href="#ground-'+key.toLowerCase()+'">Read when Ground '+key+' applies</a></p></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
</script>"""

page("eviction-notice-checker/",
     "Eviction notice checker (England): section 8 notice periods for every ground",
     "Free checker for eviction notices in England after 1 May 2026. Pick the ground on the Form 3A notice, enter the date and see the notice period and earliest court date.",
     evict, 1, evict_js)

# ---------- Rent increase checker ----------
rent = f"""
<h1>Rent increase checker</h1>
<p class="lead">Enter a few dates to see the earliest day a private landlord in England can start charging a higher rent, and whether a proposed date is too soon under the rules that began on 1 May 2026.</p>

<div class="card">
<label for="tstart">Date the tenancy began</label>
<input type="date" id="tstart">
<label for="last">Date the rent last went up (optional)
<span class="hint">The day the last increase started, even if that was before 1 May 2026. Leave empty if it has never gone up.</span></label>
<input type="date" id="last">
<label for="notice">Date the rent increase notice is given
<span class="hint">The day the tenant receives Form 4A. Today's date is filled in for you.</span></label>
<input type="date" id="notice">
<label for="proposed">Date the new rent is meant to start (optional)
<span class="hint">Add this to check a date that is already on a notice.</span></label>
<input type="date" id="proposed">
<button id="go" type="button">Check the dates</button>
</div>
<div id="out" aria-live="polite"></div>

<div class="note"><b>Important:</b> this checks the timing rules only. It does not tell you whether the new rent is a fair amount. If you think an increase is above the market rent, you can ask the First-tier Tribunal to decide.</div>

<h2>The rent increase rules in England</h2>
<ul>
<li>A landlord can only put the rent up <b>once a year</b>.</li>
<li>The rent cannot go up in the <b>first year</b> of a tenancy.</li>
<li>The landlord must use <b>Form 4A</b> ("Landlord's notice proposing a new rent") and give it to the tenant <b>at least 2 months</b> before the new rent starts.</li>
<li>This process must be followed <b>every time</b>, even if the landlord and tenant have already agreed the increase between themselves.</li>
<li>The next increase cannot start until <b>at least a year after the last one took effect</b>. That includes increases made before 1 May 2026.</li>
<li>The form can be handed over in person, sent by post, or sent by email if the tenancy agreement allows email.</li>
<li>A tenant who thinks the new rent is higher than the open market rent can ask the <b>First-tier Tribunal</b> to decide what the rent should be.</li>
</ul>
<p>Sources: GOV.UK, <a href="{SRC_RENT}" rel="noopener">Rent increases: a guide for landlords</a> and <a href="{SRC_TENANTS}" rel="noopener">Renters' Rights Act: overview for tenants</a>. Checked on {CHECKED}.</p>
"""

rent_js = "<script>\n" + DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
$('notice').value=today();
$('go').addEventListener('click',function(){
  var ts=parseDay($('tstart').value),last=parseDay($('last').value),n=parseDay($('notice').value),p=parseDay($('proposed').value),out=$('out');
  if(!ts||!n){out.innerHTML='<div class="result warn"><div class="big">Please enter the tenancy start date and the notice date.</div></div>';return;}
  if(last&&last<ts){out.innerHTML='<div class="result warn"><div class="big">The last increase is before the tenancy began.</div>Please check the two dates.</div>';return;}
  var a=addMonths(n,2),b=addMonths(ts,12),c=last?addMonths(last,12):null;
  var earliest=later(a,b);if(c)earliest=later(earliest,c);
  var why=[];
  why.push('2 months after the notice is given: <b>'+nice(a)+'</b>');
  why.push('1 year after the tenancy began: <b>'+nice(b)+'</b>');
  if(c)why.push('1 year after the last increase started: <b>'+nice(c)+'</b>');
  var h,cls='result';
  if(p){
    if(p<earliest){cls='result bad';h='<div class="big">That date looks too soon</div>The new rent is meant to start on '+nice(p)+', but under the timing rules it cannot start before <b>'+nice(earliest)+'</b>.';}
    else h='<div class="big">That date fits the timing rules</div>'+nice(p)+' is on or after the earliest allowed day, <b>'+nice(earliest)+'</b>.';
  }else h='<div class="big">Earliest start: '+nice(earliest)+'</div>A higher rent cannot start before this day.';
  out.innerHTML='<div class="'+cls+'">'+h+'<p style="margin:10px 0 4px">The new rent cannot start until the latest of these:</p><ul><li>'+why.join('</li><li>')+'</li></ul><p style="margin:10px 0 0">The landlord must also use Form 4A. Other rules can apply, so check the official guide before relying on a date.</p></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
</script>"""

page("rent-increase-checker/",
     "Rent increase checker (England): when can my landlord put the rent up?",
     "Free checker for rent increases in England after 1 May 2026. Enter your dates to see the earliest day a new rent can start under the once-a-year and 2 months' notice rules.",
     rent, 1, rent_js)

# ---------- Sitemap ----------
urls = ["", "eviction-notice-checker/", "rent-increase-checker/"]
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{BASE}{u}</loc><lastmod>{CHECKED_ISO}</lastmod></url>\n")
    f.write("</urlset>\n")
print("built", len(urls), "pages,", len(grounds), "grounds")

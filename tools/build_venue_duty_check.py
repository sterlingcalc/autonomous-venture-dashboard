#!/usr/bin/env python3
"""Builds the Venue Duty Check pages in sites/venue-duty-check/ from facts.json.

Run from the top of the repository:  python3 tools/build_venue_duty_check.py
Venue Duty Check is a free site about Martyn's Law (the Terrorism (Protection of Premises) Act 2025) for people who
run halls, churches, clubs, pubs and other venues. Every figure and quote comes from sites/venue-duty-check/facts.json,
which holds what the government's own pages and the Act said on the day they were read. Wording under "quotes" there
is copied from the official page: never put anything there that was not read word for word.
The law is NOT in force yet. Keep every duty worded as "will" or "expected" until GOV.UK says it has started.
Change CHECKED whenever the facts are read again.
"""
import html
import json
import os
import re

# The site is on the shared free address until it has an address of its own (see CLAUDE.md, "Own website addresses").
HOST = "sterlingcalc.github.io"
SITE_PATH = "/autonomous-venture-dashboard/sites/venue-duty-check/"
BASE = "https://" + HOST + SITE_PATH
OUT = os.path.join(os.path.dirname(__file__), "..", "sites", "venue-duty-check")
SITE_ID = "venue-duty-check"

# Customer service address (since 2 Dec 2026): shown in the footer and under "Common questions" on every page.
# Cloudflare Email Routing passes it on to the owner's inbox, which is never written in this repository.
SUPPORT = "support@autonomousventurelab.co.uk"
SUPPORT_A = '<a href="mailto:' + SUPPORT + '">' + SUPPORT + '</a>'
SUPPORT_FOOT = "<p><b>Contact:</b> questions about this site, or about something you bought from us? Email " + SUPPORT_A + ". We cannot give legal or security advice on your own venue.</p>"
SUPPORT_FAQ = '<p class="small">Something not answered here? Email ' + SUPPORT_A + '.</p>'

def with_support(body):
    """Puts the contact line straight under every 'Common questions' heading."""
    return re.sub(r'(<h2(?: id="questions")?>Common questions</h2>)', lambda m: m.group(1) + "\n" + SUPPORT_FAQ, body)
CHECKED = "1 December 2026"
CHECKED_ISO = "2026-12-01"

facts = json.load(open(os.path.join(OUT, "facts.json"), encoding="utf-8"))
SOURCES = facts["sources"]
Q = facts["quotes"]
T = facts["tiers"]
e = html.escape

# ---------- Page view counting ----------
# The same free counter as the other lab sites (see CLAUDE.md, "Page view counts"). No cookies. Only counts on the live site.
# Keep COUNT_SPACE the same as in tools/page-views.config.json.
COUNT_SPACE = "venuedutycheck-uk"


def count_key(path):
    return path.strip("/") or "home"


def count_js(path):
    return ("(function(){try{var l=location;if(l.hostname!=='" + HOST + "'||l.pathname.indexOf('" + SITE_PATH + "')!==0||navigator.webdriver)return;"
            "fetch('https://abacus.jasoncameron.dev/hit/" + COUNT_SPACE + "/" + count_key(path) + "',"
            "{mode:'no-cors',credentials:'omit',keepalive:true}).catch(function(){});}catch(e){}})();")


def page(path, title, desc, body, depth, script="", head=""):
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
<meta property="og:image" content="{BASE}share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Venue Duty Check: does Martyn's Law cover my venue?">
<meta property="og:site_name" content="Venue Duty Check">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}style.css">
{head}</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{up or './'}">Venue Duty <span>Check</span></a>
<nav><a href="{up or './'}#checker">Checker</a><a href="{up}martyns-law-standard-tier-what-to-do/">What to do</a><a href="{up}martyns-law-how-to-count-people/">Counting people</a><a href="{up}martyns-law-start-date/">Start date</a></nav>
</div></header>
<main class="wrap">
{with_support(body)}
</main>
<footer><div class="wrap">
<p><b>Venue Duty Check</b> is a free, independent guide to Martyn's Law for people who run halls, places of worship, clubs, pubs and other venues in the UK. It is general information, not legal or security advice, and it is not run by the government, the police or the regulator.</p>
<p>Facts last read on GOV.UK, ProtectUK and legislation.gov.uk on {CHECKED}. The law is not in force yet and details can change. Check the official page, linked at the bottom of each guide, before you rely on anything here.</p>
{SUPPORT_FOOT}
<p>This site counts how many times each page is opened, using a free counting service. It uses no cookies and collects no names or other personal details. Nothing you type into the checker leaves your phone or computer.</p>
</div></footer>
{script}
<script>{count_js(path)}</script>
</body>
</html>
"""
    full = os.path.join(OUT, path, "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(doc)


def a(key, text):
    return f'<a href="{e(SOURCES[key]["url"])}" rel="noopener">{e(text)}</a>'


def says(who, key):
    """One quoted line from an official page, word for word, held under quotes in facts.json."""
    return f'<p class="q">{who}: "{e(Q[key])}"</p>'


def ul(items, raw=False):
    return "<ul>\n" + "\n".join(f"<li>{x if raw else e(x)}</li>" for x in items) + "\n</ul>"


def sources_html(keys):
    rows = []
    for k in keys:
        s = SOURCES[k]
        date = "" if s["page_date"].startswith("no date") else f' ({e(s["page_date"])})'
        rows.append(f'<li><a href="{e(s["url"])}" rel="noopener">{e(s["name"])}</a>{date}</li>')
    return f'<h2 id="sources">Official pages this guide is based on</h2>\n<p>All read on {CHECKED}.</p>\n<ul>\n' + "\n".join(rows) + "\n</ul>"


ALL_PAGES = [
    ("martyns-law-standard-tier-what-to-do/", "Martyn's Law standard tier: what a venue for 200 to 799 people will have to do"),
    ("martyns-law-enhanced-tier-what-to-do/", "Martyn's Law enhanced tier: what venues and events for 800 or more people will have to do"),
    ("martyns-law-penalties-inspections-and-notices/", "Martyn's Law penalties: inspections, notices, fines and offences"),
    ("martyns-law-how-to-count-people/", "Martyn's Law: how to work out how many people your venue holds"),
    ("martyns-law-start-date/", "When does Martyn's Law start? The date, and what to do before it"),
    ("martyns-law-village-halls-and-community-centres/", "Martyn's Law for village halls and community centres"),
    ("martyns-law-churches-and-places-of-worship/", "Martyn's Law for churches, mosques, synagogues, temples and gurdwaras"),
    ("martyns-law-events-fetes-fairs-concerts-and-festivals/", "Martyn's Law for events: fetes, fairs, concerts and festivals"),
]

NOTE = ('<div class="note"><b>Important:</b> this is general information, not legal or security advice. The law is not in force yet. '
        'The Act and the government\'s own guidance are what count. If your venue is near a limit or has an unusual set-up, read the official guidance or ask the regulator.</div>')


def guide(path, title, desc, body, faq, keys, script=""):
    faq_html = "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(ans)}</p>" for q, ans in faq)
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in faq]}
    head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    more = ('<h2>More from Venue Duty Check</h2>\n<ul>\n<li><a href="../">Does Martyn\'s Law cover my venue? The checker</a></li>\n' + "\n".join(
        f'<li><a href="../{p}">{e(t)}</a></li>' for p, t in ALL_PAGES if p != path) + "\n</ul>")
    page(path, title, desc, body + "\n<h2 id=\"questions\">Common questions</h2>\n" + faq_html + "\n" + more + "\n" + NOTE + "\n" + sources_html(keys),
         1, ("<script>\n" + script + "</script>") if script else "", head)


def facts_dl(rows):
    return '<dl class="facts">\n' + "\n".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in rows) + "\n</dl>"


LO, HI = T["scope_from"], T["enhanced_from"]
PEN = facts["penalties"]
LINKS = facts["links"]
EXPECTED = facts["dates"]["expected_in_force"]


def money(n):
    return "£" + format(n, ",d")


FREE_HELP = f"""<ul>
<li><a href="{e(LINKS["planning_tool"])}" rel="noopener">The regulator's standard tier planning tool</a>. The regulator is the Security Industry Authority (SIA). Its news page says the tool is for venues "{e(Q["sia_tool_what"])}".</li>
<li><a href="{e(LINKS["protectuk_resources"])}" rel="noopener">ProtectUK's resources page</a>, which the regulator says has flowcharts for checking whether premises or an event are covered.</li>
<li>{a("guidance", "The Home Office's statutory guidance")}, with worked examples, including a village hall.</li>
<li>{a("factsheet_standard", "The Home Office's standard duty requirements factsheet")}.</li>
<li>{a("sia_role", "The regulator's own page on Martyn's Law")}.</li>
</ul>"""

# ---------- The checker (home page) ----------
# The uses are the headings of Schedule 1 to the Act, in everyday words. "s" marks the four uses the Act keeps in the
# standard tier whatever the number (tiers.always_standard in facts.json).
USES = [
    ("hall", "Hall for hire: village hall, community centre, church hall let out for events, exhibition hall, conference centre", ""),
    ("worship", "Place of worship", "s"),
    ("food", "Pub, bar, café, restaurant or other food and drink", ""),
    ("fun", "Entertainment or leisure: theatre, cinema, music venue, nightclub and similar", ""),
    ("sport", "Sports ground", ""),
    ("shop", "Shop", ""),
    ("museum", "Library, museum or gallery", ""),
    ("attraction", "Visitor attraction", ""),
    ("hotel", "Hotel or similar", ""),
    ("childcare", "Childcare", "s"),
    ("school", "Primary or secondary school", "s"),
    ("fe", "Further education college", "s"),
    ("he", "University or other higher education", ""),
    ("health", "Health care", ""),
    ("station", "Bus station or railway station", ""),
    ("air", "Aerodrome (airport or airfield)", ""),
    ("public", "Public authority building that the public visit", ""),
    ("none", "None of these", ""),
]
CHECK_JS = """
(function(){
var LO=__LO__,HI=__HI__,S=__S__,WHEN='__WHEN__';
function g(i){return document.getElementById(i)}
function n(i){var t=g(i).value.trim();if(t==='')return null;var x=parseInt(t,10);return isNaN(x)||x<0?null:x}
function box(kind,big,html){return '<div class="result'+(kind?' '+kind:'')+'"><p class="big">'+big+'</p>'+html+'</div>'}
var EVENT='<p>One more thing: a single event can be covered by itself. An event that is open to the public, where people need a ticket, a pass, to have paid or to be club members or guests, and where '+HI+' or more people (staff included) are expected at the same time at some point, is a "qualifying event".</p>';
var CAVEAT='<p style="font-size:14.5px">This goes by the Act and the Home Office guidance as read on __CHECKED__. Each kind of use has its own small print in Schedule 1 to the Act. It is a guide, not a ruling: the regulator and the courts decide.</p>';
g('go').addEventListener('click',function(){
var u=g('use').value,b=g('bld').value,v=n('vis'),s=n('stf'),o=g('out');
if(!u||!b||v===null){o.innerHTML=box('warn','Answer the first three questions','<p>Pick what the venue is mainly used for, say whether there is a building, and type the largest number of visitors you can reasonably expect at one time.</p>');return}
var t=v+(s||0),sum='<p>You said '+v+' visitors'+(s?' and '+s+' people working':'')+' at the busiest time: <b>'+t+' people in all</b>.</p>';
if(u==='none'){o.innerHTML=box('','Probably not covered as premises','<p>The law only covers premises that are wholly or mainly used for one of the uses listed in Schedule 1 to the Act. If none of the choices fits, the premises are probably outside it. Read the list in the Act itself if you are not sure.</p>'+EVENT+CAVEAT);return}
if(b==='no'){o.innerHTML=box('','Not covered as premises: there is no building','<p>To be covered, premises must have at least one building, or a building with other land. Open-air land by itself is not "qualifying premises".</p>'+EVENT+CAVEAT);return}
if(t<LO){o.innerHTML=box('','Not covered: fewer than '+LO+' people',sum+'<p>Premises are only covered if it is reasonable to expect '+LO+' or more people there at the same time, from time to time. Staff and volunteers count. On your numbers the venue is outside the law.</p><p><b>Check the busy days.</b> "From time to time" means occasionally. A planned day that happens every year, such as a fair, a show or a Christmas service, counts if it brings '+LO+' or more. <a href="martyns-law-how-to-count-people/">How to count</a>.</p><p>You do not have to tell the regulator that you are outside the law. Keep a note of how you worked the number out.</p>'+CAVEAT);return}
var always=S.indexOf(u)>=0;
if(t<HI||always){
var why=(t>=HI&&always)?'<p>You have '+HI+' or more, but the Act keeps places of worship, childcare, schools and further education colleges in the standard tier whatever the number.</p>':'';
o.innerHTML=box('warn','Likely covered: standard tier',sum+why+'<p>Once the law starts ('+WHEN+' is expected), the person responsible for the venue will have to do two things:</p><ul><li>tell the regulator, the Security Industry Authority, about the premises</li><li>have simple procedures ready, so far as reasonably practicable, for four things: getting people out, moving people to a safer place inside, locking the venue down, and telling people what is happening</li></ul><p>The Home Office says the standard tier does not require physical alterations or buying specific equipment, and that venues do not need to spend money on consultants.</p><p><a href="martyns-law-standard-tier-what-to-do/"><b>What a standard tier venue will have to do, step by step</b></a></p>'+CAVEAT);return}
o.innerHTML=box('bad','Likely covered: enhanced tier',sum+'<p>Premises where '+HI+' or more people can be expected at the same time, from time to time, are in the enhanced tier. That brings everything the standard tier has to do, and more on top.</p><p>This site does not cover the enhanced tier in detail yet. Read the <a href="__GUIDE__" rel="noopener">Home Office\\'s statutory guidance</a> and the regulator\\'s pages.</p><p><b>Is '+HI+' really expected?</b> The number is the most you can reasonably expect, not the most the building could ever hold. <a href="martyns-law-how-to-count-people/">How to count</a>.</p>'+CAVEAT);
});
})();
""".replace("__LO__", str(LO)).replace("__HI__", str(HI)).replace("__S__", json.dumps([k for k, _, s in USES if s])) \
    .replace("__WHEN__", EXPECTED).replace("__CHECKED__", CHECKED).replace("__GUIDE__", SOURCES["guidance"]["url"])

use_options = '<option value="">Choose one</option>' + "".join(f'<option value="{k}">{e(t)}</option>' for k, t, _ in USES)
home_faq = [
    ("What is Martyn's Law?", f"Martyn's Law is the everyday name for the Terrorism (Protection of Premises) Act 2025. It will make the people who run venues where {LO} or more people gather plan what they would do if there were a terrorist attack. It became law on 3 April 2025 but its duties have not started yet."),
    ("When does Martyn's Law start?", f"The regulator, the Security Industry Authority, says it is expected to come into force in {EXPECTED} and that it will confirm the exact date. On {CHECKED} no exact day had been given."),
    ("Does Martyn's Law apply to village halls?", f"It can. A hall hired out for events is one of the uses the Act lists. It is covered if it is reasonable to expect {LO} or more people there at the same time, from time to time, counting staff and volunteers. A hall that never expects {LO} is outside the law."),
    ("Does Martyn's Law apply to churches?", f"A place of worship is covered if {LO} or more people can reasonably be expected at the same time, from time to time. The Act keeps places of worship in the standard tier whatever the number, even above {HI}."),
    ("Do I have to pay anyone to comply?", "The Home Office's factsheet says premises and events do not need to spend money on consultants to be compliant. The statutory guidance says it is not mandatory to use third-party products or services. The regulator has published a free planning tool for the standard tier. The official myth buster on ProtectUK says the regulator will not charge fees for inspections, post-inspection advice or notifications."),
]
home_ld = {"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in home_faq]}
home_body = f"""<h1>Does Martyn's Law cover my venue?</h1>
<p class="lead">A free checker for people who run a village hall, a church, a club, a pub or any other place where people gather. Three questions tell you whether the new law is likely to cover you, which tier you are in and what you will have to do. The law is expected to start in {e(EXPECTED)}.</p>
<div class="card" id="checker">
<h2 style="margin-top:0">The checker</h2>
<label for="use">1. What is the venue mainly used for?</label>
<select id="use">{use_options}</select>
<label for="bld">2. Is there at least one building?<span class="hint">A building with land around it, such as a pub with a beer garden, counts as yes. Open-air land with no building is no.</span></label>
<select id="bld"><option value="">Choose one</option><option value="yes">Yes</option><option value="no">No, it is open-air land only</option></select>
<label for="vis">3. The most visitors you can reasonably expect at the same time<span class="hint">Think of your busiest times, even if they only come round now and then: the Christmas fair, a wedding, a big match. Not the most the building could ever hold.</span></label>
<input type="number" id="vis" min="0" max="200000" inputmode="numeric">
<label for="stf">People working there at that time<span class="hint">Staff, volunteers and contractors all count. Leave empty if none.</span></label>
<input type="number" id="stf" min="0" max="50000" inputmode="numeric">
<button type="button" id="go">Check my venue</button>
<div id="out" aria-live="polite"></div>
</div>
<div class="note"><b>The law has not started.</b> Martyn's Law (the Terrorism (Protection of Premises) Act 2025) became law on 3 April 2025, but nobody has to comply yet. The regulator says: "{e(Q["sia_date"])}"</div>
<h2 id="rules">What the checker goes by</h2>
<p>The Home Office's factsheet gives four tests. Premises are covered only if all four are met:</p>
<ul>
<li>there is at least one building, or a building and other land</li>
<li>the premises are wholly or mainly used for one or more of the uses listed in {a("act_schedule_1", "Schedule 1 to the Act")}</li>
<li>at least {LO} people may be present at the same time, from time to time</li>
<li>the premises are not on the short list of exclusions in Schedule 2 (Parliament and the devolved governments, most parks and open-air places with no entry checks, and transport sites that already have their own security rules)</li>
</ul>
{says("The Act says premises count where", "act_200")}
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>People expected at the same time, staff included</th><th>What it means</th></tr></thead>
<tbody>
<tr><td class="n">{LO - 1} or fewer</td><td>Not covered</td></tr>
<tr><td class="n">{LO} to {HI - 1}</td><td><span class="pill c">Standard tier</span> Tell the regulator, and have simple procedures ready</td></tr>
<tr><td class="n">{HI} or more</td><td><span class="pill c">Enhanced tier</span> More to do. Places of worship, childcare, schools and further education colleges stay in the standard tier</td></tr>
</tbody></table></div>
<h2 id="guides">Guides</h2>
<div class="tools">
<a href="martyns-law-standard-tier-what-to-do/"><b>Standard tier: what to do</b>The two duties, the four procedures in plain words, who is responsible when a hall is hired out, and the largest penalties.</a>
<a href="martyns-law-enhanced-tier-what-to-do/"><b>Enhanced tier: what to do</b>For 800 or more: the four added duties, the compliance document, the senior individual and the largest penalties.</a>
<a href="martyns-law-penalties-inspections-and-notices/"><b>Penalties, inspections and notices</b>What the regulator can do: visits, the three notices, the largest fines and the offences.</a>
<a href="martyns-law-how-to-count-people/"><b>How to count people</b>Who counts, which days count, beer gardens and land outside, and what "from time to time" means.</a>
<a href="martyns-law-village-halls-and-community-centres/"><b>Village halls and community centres</b>The Home Office's two hall examples, how to count, and who is responsible when the hall is hired out.</a>
<a href="martyns-law-churches-and-places-of-worship/"><b>Churches and places of worship</b>Always the standard tier, however large. Hired concerts, and who is responsible.</a>
<a href="martyns-law-events-fetes-fairs-concerts-and-festivals/"><b>Fetes, fairs, concerts and festivals</b>The six tests for events: 800 at the same time, open to the public, and a check on entry.</a>
<a href="martyns-law-start-date/"><b>When it starts</b>What the regulator has said about the date, and what can be done before it.</a>
</div>
<h2 id="free">What is free from the government</h2>
<p>You do not have to buy anything to get ready. These are free, and they are the pages that count:</p>
{FREE_HELP}
{says("The Home Office's factsheet says", "ho_consultants")}
<h2 id="questions">Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(ans)}</p>" for q, ans in home_faq) + "\n" + NOTE + "\n" + sources_html(
    ["act", "act_schedule_1", "guidance", "factsheet_standard", "ho_factsheet", "sia_role", "sia_tools_news", "protectuk", "myth_buster"])
page("", "Does Martyn's Law cover my venue? Free checker for halls and churches",
     f"Free checker: is your village hall, church, club or pub covered by Martyn's Law, and in which tier? Three questions. The law is expected to start in {EXPECTED}.",
     home_body, 0, "<script>\n" + CHECK_JS + "</script>",
     '<script type="application/ld+json">' + json.dumps(home_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n")

# ---------- Standard tier: what to do ----------
st_body = f"""<h1>Martyn's Law standard tier: what a venue for {LO} to {HI - 1} people will have to do</h1>
<p class="lead">If {LO} to {HI - 1} people can be expected at your venue at the same time, staff and volunteers included, you are likely to be in the standard tier of Martyn's Law. This page sets out, from the government's own pages, what the person responsible will have to do once the law starts, and what they will not have to do. Read on {CHECKED}.</p>
{facts_dl([("Who it is for", f"Venues where {LO} to {HI - 1} people may be present"), ("Starts", f"Expected {EXPECTED}. No exact day yet"), ("The regulator", "Security Industry Authority (SIA)"), ("Largest penalty", money(PEN["standard_max_gbp"]) + " for standard tier premises")])}
<div class="note"><b>Not in force yet.</b> The Home Office's factsheet says: "{e(Q["factsheet_not_yet"])}" Nothing on this page has to be done today.</div>
<h2 id="two">The two duties</h2>
<p>The regulator's page says that if you are responsible for standard tier premises you must:</p>
<ol>
<li><b>Tell the regulator.</b> Notify the SIA who the responsible person for the premises is, once the law has come into effect. The SIA says: "{e(Q["sia_portal"])}"</li>
<li><b>Have procedures ready.</b> Have in place, so far as is reasonably practicable, appropriate public protection procedures to reduce the risk of physical harm if there were an attack.</li>
</ol>
{says("The regulator's news page says", "sia_no_documents")}
<p>The Home Office's notification guidance gives those who are already responsible three months from the day the requirement starts. The official myth buster on ProtectUK says: "{e(Q["myth_fee"])}" <a href="../martyns-law-start-date/#how-long">How long you will have and what you will be asked for</a>.</p>
<h2 id="four">The four procedures, in plain words</h2>
<p>The Act lists four kinds of procedure. They are things people do, not things you buy.</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>Name</th><th>What it is, in the official words</th><th>In everyday words</th></tr></thead>
<tbody>
<tr><td class="n">Evacuation</td><td>"{e(Q["act_evacuate"])}"</td><td>Getting everybody out, and knowing which ways out you would use</td></tr>
<tr><td class="n">Invacuation</td><td>"{e(Q["sia_invacuation"])}"</td><td>Moving people to a safer part of the building when going outside would be worse</td></tr>
<tr><td class="n">Lockdown</td><td>"{e(Q["act_lockdown"])}"</td><td>Shutting doors so that nobody comes in or goes out</td></tr>
<tr><td class="n">Communication</td><td>"{e(Q["act_inform"])}"</td><td>Telling the people in the venue what is happening and what to do</td></tr>
</tbody></table></div>
<p>The first, third and fourth lines are from section 5 of the Act. The second is the regulator's own description.</p>
<h2 id="not">What you will not have to do</h2>
<ul>
<li>The Home Office's standard duty factsheet says the Act does not require physical alterations or buying specific equipment for the standard tier.</li>
<li>The same factsheet says: "{e(Q["factsheet_training"])}"</li>
<li>The Home Office's Martyn's Law factsheet says: "{e(Q["ho_consultants"])}"</li>
<li>The statutory guidance says (paragraph 6.7): "{e(Q["guidance_third_party"])}"</li>
</ul>
<p>The Home Office's factsheet describes the standard tier as "{e(Q["ho_low_cost"])}" The duty is "so far as is reasonably practicable": what is sensible for a village hall run by volunteers is not what is sensible for a large hotel.</p>
<p>The regulator also says: "{e(Q["sia_endorse"])}". So be wary of anything sold as "approved" or "certified" for Martyn's Law.</p>
<h2 id="who">Who is the responsible person?</h2>
{says("The Act says", "act_responsible")}
<p>Our reading: for most small venues that will be the body that runs the place: the hall's management committee or trustees, the church's governing body, the club, the pub's tenant or the company that runs it. The guidance's correction slip of 6 August 2026 says that for a tenanted pub it is the tenant, not the brewery, because the tenant is in control.</p>
{says("The Home Office's factsheet says", "ho_delegate")}
<h3>When the hall is hired out</h3>
{says("The statutory guidance says (paragraph 6.13)", "guidance_hired")}
<p>On that wording, hiring the hall out for a party, a class or a market does not pass the duty to the hirer. The standard duty factsheet mentions telling employees, volunteers and contractors about the procedures, and those hiring the premises.</p>
<p>There is one exception. A very large ticketed event, with {T["event_from"]} or more people, can be a "qualifying event" with its own responsible person. In the guidance's village hall example, a private company running such an event is responsible for the event, and the management committee stays responsible for the hall outside it.</p>
<h2 id="penalties">The largest penalties the Act allows</h2>
<p>These are from sections 18 and 19 of the Act. They are the most the regulator could charge, not what anybody will be charged.</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th></th><th>Standard tier premises</th><th>Enhanced tier premises, or a qualifying event</th></tr></thead>
<tbody>
<tr><td class="n">Largest penalty</td><td>{money(PEN["standard_max_gbp"])}</td><td>£{PEN["enhanced_max_gbp"] // 1000000} million, or {PEN["enhanced_percent"]}% of worldwide revenue if that is more</td></tr>
<tr><td class="n">Largest daily penalty</td><td>{money(PEN["standard_daily_max_gbp"])} a day</td><td>{money(PEN["enhanced_daily_max_gbp"])} a day</td></tr>
</tbody></table></div>
<p>A daily penalty is for each day a failure carries on after the time to pay the first penalty has ended. The regulator's page says: "{e(Q["sia_inspection"])}"</p>
<h2 id="start">A simple way to start</h2>
<p>This list is ours, not the government's. It is one sensible order to do things in, using only the free official material.</p>
<ol>
<li>Work out your number and write down how you did it. <a href="../martyns-law-how-to-count-people/">How to count</a>.</li>
<li>Agree who the responsible person is, and minute it.</li>
<li>Open the regulator's free planning tool and work through the four procedures for your building.</li>
<li>Tell the people who work or volunteer there what the procedures are, and anyone who hires the place.</li>
<li>Watch for the start date and for the regulator's portal opening. <a href="../martyns-law-start-date/">What has been said about the date</a>.</li>
</ol>
<h2 id="free">Free official help</h2>
{FREE_HELP}"""
st_faq = [
    ("What is the standard tier of Martyn's Law?", f"It is the lighter of the Act's two tiers. It covers premises where {LO} to {HI - 1} people, staff included, may be present at the same time from time to time. Places of worship, childcare, schools and further education colleges are in it whatever their number."),
    ("What must standard tier premises do?", "Two things once the law starts: tell the Security Industry Authority who the responsible person is, and have appropriate procedures ready, so far as is reasonably practicable, for evacuation, invacuation, lockdown and communication."),
    ("Do standard tier venues need CCTV, barriers or security staff?", "The Home Office's standard duty factsheet says the Act does not require physical alterations or buying specific equipment for the standard tier. The duty is about procedures that people follow."),
    ("Is Martyn's Law training compulsory?", "The Home Office's factsheet says there is no statutory requirement in the Act for the responsible person or staff to carry out specific training. People who work at the venue do need to know the procedures."),
    ("What is the fine for not complying with Martyn's Law?", f"For standard tier premises the Act sets the largest penalty at {money(PEN['standard_max_gbp'])}, with a largest daily penalty of {money(PEN['standard_daily_max_gbp'])}. For enhanced tier premises and qualifying events it is £{PEN['enhanced_max_gbp'] // 1000000} million, or {PEN['enhanced_percent']}% of worldwide revenue if that is more."),
    ("Who is responsible when a village hall is hired out?", "The statutory guidance says that when premises are hired out the responsible person remains the same, so it stays with the body that runs the hall. Only a very large ticketed event that is a 'qualifying event' has its own responsible person."),
]
guide("martyns-law-standard-tier-what-to-do/", "Martyn's Law standard tier: what a 200 to 799 venue must do",
      f"What Martyn's Law will ask of a standard tier venue ({LO} to {HI - 1} people): the two duties, the four procedures, hired halls and the largest penalties.",
      st_body, st_faq, ["sia_role", "sia_tools_news", "factsheet_standard", "ho_factsheet", "guidance", "notification", "myth_buster", "act", "act_s18", "act_s19"])

# ---------- How to count people ----------
ADD_JS = """
(function(){var LO=__LO__,HI=__HI__;function n(i){var x=parseInt(document.getElementById(i).value,10);return isNaN(x)||x<0?0:x}
document.getElementById('cgo').addEventListener('click',function(){var t=n('c1')+n('c2')+n('c3'),o=document.getElementById('cout');
var w=t<LO?'That is under '+LO+', so on these numbers the venue is not covered.':(t<HI?'That is '+LO+' to '+(HI-1)+', which is the standard tier.':'That is '+HI+' or more, which is the enhanced tier unless the venue is a place of worship, childcare, a school or a further education college.');
o.innerHTML='<div class="result'+(t<LO?'':' warn')+'"><p class="big">'+t+' people at the same time</p><p>'+w+'</p><p style="font-size:14.5px">Write down the day you had in mind and where each number came from. The guidance says the method must be evidenced.</p></div>';});})();
""".replace("__LO__", str(LO)).replace("__HI__", str(HI))
ct_body = f"""<h1>Martyn's Law: how to work out how many people your venue holds</h1>
<p class="lead">Whether Martyn's Law covers a venue turns on one number: the most people you can reasonably expect there at the same time. {LO} brings a venue in. {HI} moves it to the enhanced tier. This page sets out how the Home Office's guidance says to work the number out. Read on {CHECKED}.</p>
{says("The Act's test is whether", "act_200")}
<h2 id="rule">The rule in one line</h2>
{says("The statutory guidance says (paragraph 4.23)", "guidance_method")}
<p>It is the greatest number you expect, at the busiest times. It is not an average, and it is not the most the building could ever hold if you never expect that many.</p>
<h2 id="who">Who counts</h2>
<p>Everybody there at the same time: visitors, customers, the congregation, an audience, and the people working.</p>
{says("The guidance says", "guidance_staff")}
<p>And it says staff means "{e(Q["guidance_staff_means"])}" So volunteers on the door and the caterers in the kitchen count.</p>
<div class="card">
<h2 style="margin-top:0">Add it up</h2>
<p>Think of the busiest day you can reasonably expect.</p>
<label for="c1">Visitors, customers or congregation at the busiest moment</label>
<input type="number" id="c1" min="0" inputmode="numeric">
<label for="c2">Paid staff working then</label>
<input type="number" id="c2" min="0" inputmode="numeric">
<label for="c3">Volunteers and contractors working then</label>
<input type="number" id="c3" min="0" inputmode="numeric">
<button type="button" id="cgo">Add it up</button>
<div id="cout" aria-live="polite"></div>
</div>
<h2 id="methods">Ways of working it out that the guidance names</h2>
<ul>
<li><b>Your own records.</b> The guidance points to "{e(Q["guidance_data"])}".</li>
<li><b>Your busiest times.</b> It says to look at "{e(Q["guidance_busiest"])}".</li>
<li><b>Tickets sold</b>, for an event.</li>
<li><b>Your fire safety number.</b> One of its examples is about a shop with a "{e(Q["guidance_fire"])}", and it also looks at the shop's records of how many people really come in.</li>
</ul>
<p>The Home Office's {a("guidance_doc_a", "supplementary document A")} lists six ways in all: the fire safety figure, past attendance records, fixed seats or standing places, tickets or registration, a limit set on a licence, and other means backed by evidence. It says: "{e(Q["doc_a_other"])}"</p>
<h2 id="time">"From time to time": do rare busy days count?</h2>
<p>Yes, if they are planned or expected. The guidance says "from time to time" is understood to mean occasionally.</p>
{says("The guidance says (paragraph 4.31)", "guidance_occasion")}
<p>On events it gives the example "{e(Q["guidance_once_a_year"])}".</p>
<ul>
<li>A nightclub that reaches {HI} on five or six special nights a year is in the enhanced tier, in the guidance's example.</li>
<li>A one-off that nobody could foresee does not bring a venue in. Planned and expected busy days do.</li>
<li>A one-off that is not expected to happen again does not move a venue up a tier.</li>
</ul>
<p>So a village hall that holds 80 most weeks but expects 250 at its fair every summer is likely to be in the standard tier. That reading is ours, from the passages above: the guidance does not give that exact example.</p>
<h2 id="outside">Gardens, yards and land outside</h2>
{says("The guidance says", "guidance_other_land")}
<p>Land that is part of the premises and used with them counts. The guidance says "{e(Q["guidance_outside"])}". So people in the beer garden or on the field are counted with the people indoors.</p>
<p>The pages we read do not mention churchyards or car parks by name.</p>
<h2 id="units">A shop or café inside a bigger building</h2>
<p>The guidance says a shopping centre and the units inside it are usually looked at separately, each with its own responsible person. The units' numbers are added together for the centre's total, but not when one unit is working out its own.</p>
<h2 id="under">If your number is {LO - 1} or fewer</h2>
<p>The guidance says premises with "{e(Q["guidance_199"])}" are out of scope. Keep a short note of the number and how you reached it, in case you are ever asked, and look at it again if the way the venue is used changes.</p>
<h2 id="events">Counting for a single event</h2>
<p>A single event has its own test: {T["event_from"]} or more people at the same time at some point during it, with checks on who comes in.</p>
{says("The guidance says (paragraph 5.19)", "guidance_not_average")}
<p>It also says that "{e(Q["guidance_donation"])}": an event where people may give what they like at the door is not one with entry checks.</p>"""
ct_faq = [
    ("Do staff count towards the 200 for Martyn's Law?", "Yes. The statutory guidance says the figure must include staff working at the premises, and that staff means all those working there, whether as employees, contractors, volunteers or otherwise."),
    ("Is the number the building's capacity?", "Not by itself. The test is the greatest number of people it is reasonable to expect at the same time, from time to time. A fire safety occupancy figure can help, but the guidance's own example sets it beside records of how many people really come."),
    ("Does one busy day a year count?", "It can. The guidance says 'from time to time' means occasionally, and gives once a year as an example. Planned and expected busy days count. A one-off that nobody could foresee does not."),
    ("Does a beer garden count?", "Yes. The guidance gives a pub with a beer garden as an example of a building and other land, and says it does not matter whether people are in the building or gathered on the land outside."),
    ("Do I need to keep a record of how I counted?", "The guidance says the method used must be evidenced and must satisfy the regulator if needed. A dated note saying which day you looked at and where each figure came from is a simple way to do that. That suggestion is ours."),
]
guide("martyns-law-how-to-count-people/", "Martyn's Law: how to count people for the 200 and 800 limits",
      "How to count people for Martyn's Law: staff and volunteers count, so can a busy day once a year, and so does a beer garden. With a simple adding tool.",
      ct_body, ct_faq, ["guidance", "guidance_doc_a", "act", "ho_factsheet", "factsheet_standard"], ADD_JS)

# ---------- Start date ----------
sd_body = f"""<h1>When does Martyn's Law start? The date, and what to do before it</h1>
<p class="lead">Martyn's Law is expected to come into force in {e(EXPECTED)}. No exact day had been given when the official pages were read on {CHECKED}. This page sets out what the government and the regulator have said about timing, and what a venue can usefully do in the meantime.</p>
{facts_dl([("Became law", "3 April 2025 (Royal Assent)"), ("Duties start", f"Expected {EXPECTED}"), ("Exact day", "Not given yet"), ("Regulator", "Security Industry Authority (SIA)")])}
<h2 id="said">What has been said</h2>
{says("The regulator, the SIA, says", "sia_date")}
{says("The Home Office's factsheet says", "ho_period")}
{says("The Home Office's standard duty factsheet says", "factsheet_not_yet")}
<p>Twenty-four months from 3 April 2025 is 3 April 2027. That sum is ours: the official pages say "at least 24 months" and "spring 2027", and neither names a day.</p>
<h2 id="notify">Telling the regulator</h2>
<p>When the law is in force, the people responsible for premises and events that are covered will have to notify the SIA.</p>
{says("The statutory guidance says (paragraph 7.64)", "notify_764")}
{says("It goes on", "notify_regs")}
<h3 id="how-long">How long you will have</h3>
<p>The Home Office has a separate guidance page on the notification requirement, published on 14 July 2026. It says: "{e(Q["notify_not_in_force"])}"</p>
{says("On premises it says (paragraph 6)", "notify_three_months")}
<p>From the same guidance, in our words:</p>
<ul>
<li><b>Already responsible on the day the requirement starts:</b> three months from that day.</li>
<li><b>Become responsible during those three months:</b> until the end of the three months, or 28 days, whichever is later.</li>
<li><b>After the three months:</b> 28 days from becoming responsible, or from stopping.</li>
<li><b>A qualifying event:</b> 14 days. Read paragraph 14 of the guidance for the day the 14 days run from.</li>
</ul>
{says("If something changes", "notify_28")}
<h3 id="asked">What you will be asked for</h3>
<p>The guidance lists what must be given. In our words, for premises:</p>
<ul>
<li>the name and contact details of each responsible person, with a company or charity number if there is one</li>
<li>anyone else who has some control of the premises</li>
<li>the postal address, and the address of each building if there is more than one</li>
<li>whether the responsible person is also responsible for other covered premises or events</li>
<li>the greatest number of people who can reasonably be expected at the same time</li>
<li>which of the uses in Schedule 1 the premises have</li>
<li>any website or social media page</li>
<li>any licence to sell alcohol or to put on entertainment: what it is, its dates and who issued it</li>
<li>whether there is seating in an area next to the premises</li>
</ul>
{says("Somebody else can send it in", "notify_behalf")}
<p>The legal responsibility stays with the responsible person all the same. The guidance also says that knowingly or recklessly giving false or misleading information is an offence.</p>
<h3 id="fee">No fee</h3>
{says("The official myth buster on ProtectUK says", "myth_fee")}
<p>We have read the Home Office's guidance, not the regulations themselves. Check {a("notification", "the notification guidance")} before you rely on a time limit.</p>
{says("The SIA says", "sia_portal")}
{says("It also says", "sia_testers")}
{says("And for the standard tier", "sia_no_documents")}
<p>None of the pages we read gives the day the portal opens. The notification guidance says: "{e(Q["notify_portal"])}".</p>
<h2 id="now">What has been published so far</h2>
<ul>
<li><b>April 2026:</b> the Home Office's statutory guidance (updated 25 August 2026).</li>
<li><b>17 July 2026:</b> the SIA's page on its role as regulator.</li>
<li><b>9 November 2026:</b> the SIA published "{e(Q["sia_tool"])}" and a template for the enhanced tier, and asked for views on them until {e(facts["dates"]["tools_feedback_until"])}.</li>
</ul>
<h2 id="before">What to do before it starts</h2>
<p>Nothing is required yet. This list is ours, for a venue that would rather not leave it to the last week:</p>
<ol>
<li><a href="../">Check whether you are covered</a>, and write down how you worked out your number.</li>
<li>If you are in the standard tier, <a href="../martyns-law-standard-tier-what-to-do/">read what you will have to do</a> and agree who the responsible person is.</li>
<li>Try the regulator's free planning tool on your own building.</li>
<li>Be wary of anything sold as an official "certificate" or an "approved" product: the regulator says neither it nor the Home Office is able to endorse or recommend specific companies or services.</li>
<li>Look at the regulator's page again in the new year for the date and the portal.</li>
</ol>
<h2 id="free">Free official help</h2>
{FREE_HELP}
<h2 id="notsaid">What the official pages do not say</h2>
{ul(facts["official_pages_do_not_say"])}"""
sd_faq = [
    ("How long will venues have to notify the SIA once Martyn's Law starts?", "The Home Office's notification guidance says those responsible for qualifying premises on the day the requirement starts must notify the SIA within three months of that day. After those three months it gives 28 days from becoming responsible."),
    ("Is there a fee to notify the SIA under Martyn's Law?", "The official myth buster on ProtectUK says the SIA will not charge fees for inspections, post-inspection advice or notifications."),
    ("Is Martyn's Law in force yet?", f"No. It became law on 3 April 2025, but on {CHECKED} its duties had not started. The regulator says it is expected to come into force in {EXPECTED}."),
    ("What is the exact start date of Martyn's Law?", f"No exact day had been given on {CHECKED}. The Security Industry Authority says it will confirm the exact date before it happens."),
    ("Can I register my venue with the SIA now?", "Not yet. The SIA says venues will be able to tell it through an online portal that it is building, and that from early 2027 it will invite volunteers to help test the portal."),
    ("Will standard tier venues have to send documents to the SIA?", "The SIA's news page says those in the standard tier will not need to send any compliance documents when they notify, unless asked to do so."),
]
guide("martyns-law-start-date/", "When does Martyn's Law start? Expected spring 2027",
      f"Martyn's Law is expected to come into force in {EXPECTED}, with no exact day yet. What the regulator has said about the date, and what a venue can do now.",
      sd_body, sd_faq, ["sia_role", "sia_tools_news", "ho_factsheet", "factsheet_standard", "guidance", "notification", "myth_buster", "act"])

# ---------- Village halls and community centres ----------
VH_FACTS = facts_dl([("The use in the Act", '"' + Q["act_halls"] + '"'), ("Covered from", f"{LO} people at the same time, from time to time"),
                     ("Enhanced tier from", f"{HI} people"), ("Who is responsible", "Whoever controls the hall, usually its committee or trustees (our reading)"),
                     ("Starts", f"Expected {EXPECTED}. No exact day yet")])
vh_body = f"""<h1>Martyn's Law for village halls and community centres</h1>
<p class="lead">A hall that is hired out for events and activities is one of the uses Martyn's Law lists. Whether yours is covered turns on how many people you can reasonably expect there at the same time, staff and volunteers included. This page sets out what the Home Office's guidance says about halls, its two worked examples, and what it says about hiring the hall out. Read on {CHECKED}.</p>
{VH_FACTS}
<div class="note"><b>Not in force yet.</b> Nothing on this page has to be done today. The law is expected to start in {e(EXPECTED)}.</div>
<h2 id="counts">Does a village hall count?</h2>
<p>Schedule 1 to the Act lists the uses that count. One of them is "{e(Q["act_halls"])}". The statutory guidance's table of uses says, for halls:</p>
{says("The statutory guidance says (Figure 3, 'Halls etc.')", "guidance_halls_figure")}
<p>So a village hall or community centre is the right kind of place. What decides whether it is covered is the number of people, and the Act's test is whether "{e(Q["act_200"])}".</p>
<h2 id="examples">The guidance's two examples</h2>
<h3>A village hall that is not covered (paragraph 4.34)</h3>
{says("The guidance says", "vh_activities")}
{says("It goes on", "vh_occupancy")}
<p>The fire safety figure is above {LO}. But the guidance says the "{e(Q["vh_150"])}"</p>
{says("The guidance concludes", "vh_out")}
<p>Then a band from the village hires the hall for one concert. "{e(Q["vh_concert"])}"</p>
{says("The guidance says", "vh_unforeseen")}
{says("But it adds", "vh_repeat")}
<h3>A community centre that is covered (paragraph 5.30)</h3>
{says("The guidance says", "cc_hall")}
<p>Those running it reasonably expect {LO} or more people at the same time, from time to time, staff included.</p>
{says("The guidance concludes", "cc_in_scope")}
<p>Our reading of the two together: the fire safety number alone does not decide it. What counts is what you can reasonably expect from the way the hall is really used, including busy events you plan or expect, such as a yearly fair or regular shows. A one-off that nobody could see coming does not bring a hall in.</p>
<h2 id="count">Working out your number</h2>
<p>The Home Office's supplementary document A lists six ways of working the number out. Three fit most halls:</p>
<ul>
<li><b>Your records.</b> "{e(Q["doc_a_history"])}"</li>
<li><b>Your fire safety figure.</b> "{e(Q["doc_a_fire"])}"</li>
<li><b>Tickets</b>, for a ticketed event. "{e(Q["doc_a_tickets"])}"</li>
</ul>
<p>It also says: "{e(Q["doc_a_other"])}" Staff count, and the guidance says staff means "{e(Q["guidance_staff_means"])}" So the volunteers running the tea bar and the hirer's helpers count too. Our page on <a href="../martyns-law-how-to-count-people/">how to count people</a> has a simple adding tool.</p>
<h2 id="hire">When the hall is hired out</h2>
{says("The statutory guidance says (paragraph 6.13)", "guidance_hired")}
<p>The official myth buster on ProtectUK lists "People who hire qualifying premises are the responsible person" as a myth. It answers: "{e(Q["myth_hirer"])}" It says a hire contract may ask things of the hirer, but "{e(Q["myth_hirer_2"])}"</p>
<p>So for a covered hall, the duty stays with the hall's own committee or trustees when it is let for a party, a class, a show or a market. The guidance then says what that means in practice (paragraphs 6.14 and 6.15):</p>
<ul>
<li>Depending on the hall and the hire terms, "{e(Q["hire_hiring_party"])}"</li>
<li>"{e(Q["hire_explain"])}"</li>
<li>"{e(Q["hire_oversight"])}"</li>
<li>"{e(Q["hire_contract"])}", in the same way as fire and health and safety rules usually are.</li>
<li>If the regulator asks, "{e(Q["hire_demonstrate"])}"</li>
</ul>
<h2 id="big">A very big ticketed event</h2>
<p>An event with {T["event_from"]} or more people at the same time, and checks on who comes in, can be a "qualifying event" with its own responsible person. The guidance's example (paragraph 6.5, example 2) is a private company hiring a standard tier village hall for a one-off ticketed fundraiser that meets all the criteria.</p>
{says("It says", "vh_event_company")}
{says("And", "vh_committee")}
{says("It adds that", "vh_coordinate")}
<p>That example is about {T["event_from"]} or more people. Most hall events are far smaller, and for those the hall's own responsible person stays in charge.</p>
<h2 id="club">A club that uses the hall as its home</h2>
<p>The Home Office's guidance on working out the principal use of premises (published 10 September 2026) has an example of this.</p>
{says("Example 8 begins", "pu_rugby")}
{says("It concludes", "pu_hall")}
<p>So the hall stays a hall. The guidance says of its examples: "{e(Q["pu_examples"])}"</p>
<p>Members-only use does not take a hall outside the law either. Schedule 1 to the Act says "{e(Q["act_access_limited"])}" to people who have paid, people with tickets or passes, or "{e(Q["act_club_members"])}".</p>
<h2 id="cost">Fees and things to buy</h2>
{says("The official myth buster on ProtectUK says", "myth_fee")}
<p>It also says venues "{e(Q["myth_services"])}" On first aid kits it says: "{e(Q["myth_kits"])}"</p>
<p>Once the law starts, the Home Office's notification guidance gives a hall that is already covered three months to tell the regulator. <a href="../martyns-law-start-date/#how-long">How long you will have and what you will be asked for</a>.</p>
<h2 id="start">A simple way to start</h2>
<p>Nothing is required yet. This list is ours, not the government's:</p>
<ol>
<li>Write down the busiest times the hall really has, from your bookings and any attendance records, and how many people (with helpers) each brings. Keep the note with the date.</li>
<li>If the busiest planned or regular events reach {LO}, read <a href="../martyns-law-standard-tier-what-to-do/">what the standard tier will ask</a>.</li>
<li>Agree who on the committee will look after it, and put it on a meeting agenda.</li>
<li>Look at your hire agreement. The guidance says a covered hall should explain to hirers what is expected of them, and must be able to show it set this out if the regulator asks.</li>
<li>Try the regulator's free planning tool. You do not need to pay anyone to get ready.</li>
</ol>
<h2 id="free">Free official help</h2>
{FREE_HELP}
{says("The Home Office's factsheet says", "ho_consultants")}
<h2 id="notsaid">What we have not found</h2>
<ul>
<li>The Home Office's supplementary document B, its scope examples, has no village hall or community centre example (read on {CHECKED}).</li>
<li>The pages we read do not mention church halls, scout huts or sports pavilions by name. Our reading is that whether a church hall counts as a place of worship or as a hall depends on what it is mainly used for. The nearest official examples we have found are in {a("principal_use", "the Home Office's principal use guidance")}: a village hall used as a rugby clubhouse (a hall) and a place of worship that also holds concerts (a place of worship).</li>
<li>We have not read the regulator's planning tool or ProtectUK's flowcharts themselves.</li>
</ul>"""
vh_faq = [
    ("Does Martyn's Law apply to village halls?", f"It can. A venue for hire for events or activities is one of the uses the Act lists, and the guidance names village halls and community centres. A hall is covered if it is reasonable to expect {LO} or more people there at the same time, from time to time, counting staff and volunteers."),
    ("Is my village hall covered if its fire safety capacity is over 200?", f"Not by that alone. In the guidance's own example a village hall with a safe occupancy figure of 250 is out of scope, because its records show no more than 150 people at any one time in five years."),
    ("Does one big concert bring a village hall into Martyn's Law?", f"Not if it was unforeseen and is not expected to be repeated, in the guidance's example. If the concerts carry on and {LO} or more people can reasonably be expected, the hall comes into the standard tier."),
    ("Who is responsible when a village hall is hired out?", "The guidance says the responsible person remains the same when premises are hired out. It may look to the hirer to carry out some procedures, should explain what is expected of them, and keeps overall responsibility."),
    ("Will a village hall have to pay a fee under Martyn's Law?", "The official myth buster on ProtectUK says the Security Industry Authority will not charge fees for inspections, post-inspection advice or notifications."),
    ("Can a hirer be the responsible person?", f"Only for a qualifying event: {T['event_from']} or more people at the same time with checks on entry. In the guidance's example the company running such an event is responsible for the event, and the hall's management committee stays responsible for the premises outside it."),
]
guide("martyns-law-village-halls-and-community-centres/", "Martyn's Law for village halls and community centres",
      f"Is your village hall or community centre covered by Martyn's Law? The Home Office's two hall examples, how to count, and who is responsible when the hall is hired out.",
      vh_body, vh_faq, ["guidance", "guidance_doc_a", "guidance_doc_b", "act_schedule_1", "principal_use", "notification", "myth_buster", "ho_factsheet", "sia_tools_news"])

# ---------- Churches and places of worship ----------
PW_FACTS = facts_dl([("The use in the Act", "Communal worship or other communal religious practice"), ("Covered from", f"{LO} people at the same time, from time to time"),
                     ("Tier", f"Always the standard tier, even at {HI} or more"), ("Who is responsible", "Whoever controls the building, usually its governing body (our reading)"),
                     ("Starts", f"Expected {EXPECTED}. No exact day yet")])
pw_body = f"""<h1>Martyn's Law for churches, mosques, synagogues, temples and gurdwaras</h1>
<p class="lead">Places of worship have a rule of their own in Martyn's Law. Like other venues, they are covered once {LO} or more people can be expected at the same time. Unlike other venues, they stay in the lighter standard tier however large they are. This page sets out what the Act and the Home Office's guidance say, including what happens when the building is hired for a concert. Read on {CHECKED}.</p>
{PW_FACTS}
<div class="note"><b>Not in force yet.</b> Nothing on this page has to be done today. The law is expected to start in {e(EXPECTED)}.</div>
<h2 id="counts">Which buildings count</h2>
<p>Schedule 1 to the Act lists use for "{e(Q["act_worship_a"])}" or "{e(Q["act_worship_b"])}", "{e(Q["act_worship_tenets"])}"</p>
{says("The statutory guidance's table of uses says", "w_fig")}
<h2 id="tier">Always the standard tier</h2>
{says("The guidance says (paragraph 4.37)", "w437")}
<p>The Act itself says that where the use is worship, "{e(Q["act_always_standard"])}" So a cathedral or a large mosque that can expect well over {HI} people is still in the standard tier. A place of worship that never expects {LO} people at the same time, staff and volunteers included, is not covered at all.</p>
<p>The guidance's paragraph 7.30 adds that, although there is no legal requirement for such premises to consider the enhanced tier requirements, "{e(Q["w730"])}"</p>
<h2 id="principal">Only where worship is the main use</h2>
{says("The guidance says (paragraph 5.30)", "w530")}
<p>It gives as an example of where the special rule does not apply a religious event held at other premises, "{e(Q["w530th"])}". Our reading of its community centre example is the same: a centre whose hall is also used as an overspill space for Friday prayers is in the standard tier because of its numbers, as a hall. See our <a href="../martyns-law-village-halls-and-community-centres/">village halls and community centres</a> page.</p>
<p>Our reading: a church hall that is mainly let out for events is likely to be looked at as a hall, and the church itself as a place of worship. We have not found an official example of a church hall.</p>
<h2 id="hire">Concerts and other hired events</h2>
<p>For other venues, a ticketed event with {T["event_from"]} or more people can be a "qualifying event" with its own responsible person. Not at a place of worship.</p>
{says("The guidance says (paragraph 5.29)", "w529e")}
{says("It goes on", "w529c")}
<p>Its worked example is a synagogue. "{e(Q["syn_gov"])}" "{e(Q["syn_ex"])}"</p>
{says("The guidance concludes", "syn_resp")}
{says("And it adds", "syn_cl")}
<p>For an event that is not open to the public, held at a place of worship that is already covered, paragraph 5.14 says: "{e(Q["w514"])}"</p>
<p>And when the building is hired out more generally, the guidance's rule for all premises applies:</p>
{says("The guidance says (paragraph 6.13)", "guidance_hired")}
<h2 id="todo">What the standard tier asks</h2>
<p>Once the law starts, a covered place of worship will have to tell the regulator who is responsible, and have simple procedures ready for evacuating people, moving them to a safer place inside, stopping people entering or leaving, and telling people what is happening. Our <a href="../martyns-law-standard-tier-what-to-do/">standard tier page</a> sets these out from the government's own pages.</p>
<p>On fire drills, the guidance's paragraph 7.34 says many premises already have fire evacuation plans, but "{e(Q["w734"])}" Its own example is a standard tier church. For what such procedures should contain, use the free official material below and ProtectUK, not this site.</p>
<h2 id="start">A simple way to start</h2>
<p>Nothing is required yet. This list is ours, not the government's:</p>
<ol>
<li>Think about your busiest services and festivals in a normal year, and write down how many people (with volunteers and staff) are there at the same time. Keep the note with the date.</li>
<li>If that reaches {LO} at the busiest times you can reasonably expect, you are likely to be in the standard tier. If it never does, keep the note and look at it again if things change.</li>
<li>Agree who in your governing body will look after it.</li>
<li>Look at the terms you use when the building is hired for concerts or other events, in the light of the synagogue example above.</li>
<li>Try the regulator's free planning tool. You do not need to pay anyone to get ready.</li>
</ol>
<h2 id="free">Free official help</h2>
{FREE_HELP}
{says("The Home Office's factsheet says", "ho_consultants")}
<h2 id="notsaid">What we have not found</h2>
<ul>
<li>An official example of a church hall, a churchyard or a building shared by two congregations.</li>
<li>Any special rule on numbers for worship beyond the ones above. Counting works the same way as for any venue: see <a href="../martyns-law-how-to-count-people/">how to count people</a>.</li>
<li>We have not read the regulator's planning tool or ProtectUK's flowcharts themselves.</li>
</ul>"""
pw_faq = [
    ("Does Martyn's Law apply to churches?", f"Yes, if {LO} or more people, staff and volunteers included, can reasonably be expected there at the same time, from time to time. A church that never expects {LO} is not covered."),
    ("Is a large cathedral or mosque in the enhanced tier?", f"No. The Act says premises used for worship are standard duty premises regardless of how they would otherwise be treated, and the guidance says places of worship are in the standard tier even if {HI} or more people are expected."),
    ("Is a big concert in a church a qualifying event?", f"No. The guidance says an event at a place of worship will not be a qualifying event, and gives the example of a concert for {HI} or more people at a church. The church stays in the standard tier and its responsible person stays the same."),
    ("Who is responsible when a church is hired for a concert?", "In the guidance's synagogue example, the governing body stays the responsible person for the event. The guidance says the hiring agreement may contain clauses binding the events organisation to carry out public protection duties, but responsibility cannot be delegated."),
    ("Does the special rule cover prayers held in a community hall?", "No. The guidance says the different threshold for places of worship applies only where the principal use of the premises is as a place of worship."),
]
guide("martyns-law-churches-and-places-of-worship/", "Martyn's Law for churches, mosques, synagogues, temples and gurdwaras",
      f"Places of worship are covered by Martyn's Law from {LO} people and always stay in the standard tier. What the guidance says about size, hired concerts and who is responsible.",
      pw_body, pw_faq, ["act_schedule_1", "guidance", "ho_factsheet", "sia_tools_news"])

# ---------- Events: fetes, fairs, concerts and festivals ----------
EV_FACTS = facts_dl([("Covered from", f"{T['event_from']} people at the same time, at some point during the event"), ("Also needs", "Open to the public, and a check on entry (ticket, payment, pass or membership)"),
                     ("Not enough", "A donation bucket, a suggested charge or a dress code"), ("Who is responsible", "Whoever controls the place for the event"),
                     ("Starts", f"Expected {EXPECTED}. No exact day yet")])
ev_body = f"""<h1>Martyn's Law for events: fetes, fairs, concerts and festivals</h1>
<p class="lead">Martyn's Law has a separate test for events, so a one-off event can be covered even where the place it is held is not. The bar is high: {T["event_from"]} or more people at the same time, open to the public, with a check on who comes in. Most village fetes, school fairs and charity concerts will not meet it. This page sets out the test from the Home Office's guidance. Read on {CHECKED}.</p>
{EV_FACTS}
<div class="note"><b>Not in force yet.</b> Nothing on this page has to be done today. The law is expected to start in {e(EXPECTED)}.</div>
<h2 id="six">The six tests</h2>
{says("The statutory guidance says (paragraph 5.2)", "e_six")}
<ol>
<li>"{e(Q["e_c1"])}"</li>
<li>"{e(Q["e_c2"])}"</li>
<li>"{e(Q["e_c3"])}"</li>
<li>"{e(Q["e_c4"])}"</li>
<li>"{e(Q["e_c5"])}"</li>
<li>"{e(Q["e_c6"])}"</li>
</ol>
<p>An event that fails any one of them is not a "qualifying event". The place it is held may still be covered on its own account: see the <a href="../">checker</a>.</p>
<h2 id="where">Fields and parks count too</h2>
{says("The guidance says (paragraph 5.8)", "e_field")}
<p>So unlike the test for buildings, an event on a village green or a farmer's field can be covered, if it meets the other five tests.</p>
<h2 id="number">{T["event_from"]} at the same time, not over the day</h2>
{says("The guidance says (paragraph 5.19)", "guidance_not_average")}
{says("And (paragraph 5.20)", "e_800same")}
<p>Our reading: a fete that sees 1,500 visitors over a whole afternoon, but never more than a few hundred on the field at once, does not meet this test. The number counts staff and volunteers as well as visitors. See <a href="../martyns-law-how-to-count-people/">how to count people</a>.</p>
<h2 id="entry">A check on who comes in</h2>
{says("The guidance says (paragraph 5.22)", "e_check")}
{says("It adds", "e_perimeter")}
<ul>
<li><b>Free events can count.</b> "{e(Q["e_free"])}"</li>
<li><b>A donation bucket does not.</b> The guidance says "{e(Q["guidance_donation"])}".</li>
<li><b>Nor does a dress code.</b> "{e(Q["e_dress"])}"</li>
<li><b>Paying to take part is not the same as paying to get in.</b> In the guidance's example of a run in a park, runners pay and have a code checked, but spectators gather freely. "{e(Q["e_run"])}"</li>
</ul>
<h2 id="public">Open to the public</h2>
<p>An event counts as public where anyone could in principle come, "{e(Q["e_soldout"])}" Private events do not.</p>
{says("The guidance says (paragraph 5.13)", "e_private")}
<h2 id="oneoff">A one-off big event at a hall or ground</h2>
{says("The guidance says (paragraph 5.34)", "e_oneoff")}
<p>Instead the event itself may be a qualifying event. The guidance's example is a football ground that usually expects 600 people and once has a testimonial game for 1,000. "{e(Q["e_testimonial"])}" It concludes that the testimonial is a qualifying event.</p>
<p>If big events of {T["event_from"]} or more are held from time to time, say every year, the guidance says the place itself moves into the enhanced tier instead. Its example of "from time to time" includes "{e(Q["guidance_once_a_year"])}".</p>
<h2 id="who">Who is responsible for a qualifying event</h2>
<p>The guidance's paragraph 5.35 says "{e(Q["e_rp"])}"</p>
<p>In its village hall example (paragraph 6.5), a private company hires the hall for a one-off ticketed fundraiser that meets all the tests. "{e(Q["e_enhanced_do"])}" The hall's management committee stays responsible for the hall outside the event. Places of worship are different: an event there is never a qualifying event. See our <a href="../martyns-law-churches-and-places-of-worship/">places of worship</a> page.</p>
<p>What the enhanced duties add is set out on our <a href="../martyns-law-enhanced-tier-what-to-do/">enhanced tier</a> page.</p>
<h2 id="start">A simple way to check your event</h2>
<p>This list is ours, not the government's:</p>
<ol>
<li>Estimate the most people (visitors, stallholders, staff and volunteers) on site at the same moment, not over the day. If it is under {T["event_from"]}, the event test is not met.</li>
<li>Ask whether anyone is checked on the way in: a ticket, a wristband, a paid gate, a members' list. If not, the test is not met.</li>
<li>If both are yes, and the event is open to the public, read the official guidance and the regulator's pages before going further.</li>
<li>Whatever the answer, check whether the hall, ground or building you use is covered on its own: see the <a href="../">checker</a>.</li>
</ol>
<h2 id="free">Free official help</h2>
{FREE_HELP}
{says("The Home Office's factsheet says", "ho_consultants")}"""
ev_faq = [
    ("Does Martyn's Law apply to a village fete?", f"Only if it meets all six tests for a qualifying event, including {T['event_from']} or more people present at the same time and a check on entry such as tickets or a paid gate. A free fete with open access does not meet the entry test."),
    ("Does a donation bucket at the gate count as an entry check?", "No. The statutory guidance says a suggested entry charge or donation does not satisfy the entry condition test."),
    ("Is the 800 counted over the whole day?", f"No. The guidance says the threshold is not an average throughout the event, and is only met if at least {T['event_from']} people are expected to be present at the same time."),
    ("Can a free event be a qualifying event?", "Yes, if there is a specific check on entry, such as tickets or wristbands. The guidance says the entry test applies to paid-for events and to free events with a specific check on entry."),
    ("Who is responsible for a big event in a hired hall?", "The person, company or organisation that controls the place for the duration of the event. In the guidance's village hall example, the company running a qualifying event is responsible for the event and the hall's committee stays responsible for the hall outside it."),
]
guide("martyns-law-events-fetes-fairs-concerts-and-festivals/", "Martyn's Law for events: fetes, fairs, concerts and festivals",
      f"Is your fete, fair, concert or festival covered by Martyn's Law? The six tests for events: {T['event_from']} at the same time, open to the public, and a check on entry.",
      ev_body, ev_faq, ["guidance", "ho_factsheet", "sia_tools_news"])

# ---------- Enhanced tier ----------
EN_FACTS = facts_dl([("Who it is for", f"Premises where {HI} or more people may be present, and qualifying events"), ("On top of", "Everything the standard tier asks"),
                     ("Largest penalty", f"£{PEN['enhanced_max_gbp'] // 1000000} million, or {PEN['enhanced_percent']}% of worldwide revenue if that is more"),
                     ("Starts", f"Expected {EXPECTED}. No exact day yet")])
en_body = f"""<h1>Martyn's Law enhanced tier: what venues and events for {HI} or more people will have to do</h1>
<p class="lead">Premises where {HI} or more people may be present, and big ticketed events, are in Martyn's Law's enhanced tier. They have everything the standard tier asks, and four more duties. This page sets those out in plain words from the Home Office's statutory guidance, chapter 8. Read on {CHECKED}.</p>
{EN_FACTS}
<div class="note"><b>Not in force yet.</b> Nothing on this page has to be done today. The law is expected to start in {e(EXPECTED)}. Places of worship, childcare, schools and further education colleges stay in the standard tier however large they are.</div>
<h2 id="who">Who is in the enhanced tier</h2>
<ul>
<li><b>Premises</b> where {HI} or more people may be present at the same time, if they have one of the uses listed in the Act and are not one of the four kinds that always stay standard. See <a href="../martyns-law-how-to-count-people/">how to count people</a> and the <a href="../">checker</a>.</li>
<li><b>Qualifying events</b>: events that meet the six tests, including {T["event_from"]} or more people at the same time and a check on entry. See our <a href="../martyns-law-events-fetes-fairs-concerts-and-festivals/">events</a> page.</li>
</ul>
<h2 id="first">The standard tier duties come first</h2>
{says("The statutory guidance says (paragraph 8.1)", "en_must_meet")}
<p>Chapter 7 is the standard tier: telling the regulator, and having procedures in place. See our <a href="../martyns-law-standard-tier-what-to-do/">standard tier</a> page.</p>
<h2 id="added">The four added duties</h2>
<p>The guidance (paragraph 8.1) says "{e(Q["en_additionally"])}"</p>
<ol>
<li>"{e(Q["en_list_measures"])}"</li>
<li>"{e(Q["en_list_document"])}"</li>
<li>"{e(Q["en_list_senior"])}"</li>
<li>"{e(Q["en_list_cooperate"])}"</li>
</ol>
<h2 id="measures">1. Public protection measures, in four areas</h2>
<p>The guidance's summary of chapter 8 says those responsible "{e(Q["en_rp"])}"</p>
{says("It goes on", "en_four")}
<ul>
<li><b>Monitoring.</b> "{e(Q["en_monitor"])}"</li>
<li><b>Movement.</b> "{e(Q["en_movement"])}"</li>
<li><b>Physical safety and security.</b> "{e(Q["en_physical"])}"</li>
<li><b>Security of information.</b> "{e(Q["en_info"])}"</li>
</ul>
<p>The guidance gives examples for each area. We do not repeat them here: read them in {a("guidance", "the statutory guidance itself")} (chapter 8), and use the free material on <a href="{e(LINKS["protectuk_resources"])}" rel="noopener">ProtectUK</a>.</p>
<h3>"Appropriate" and "reasonably practicable"</h3>
{says("The guidance says (paragraph 8.18)", "en_appropriate")}
{says("And (paragraph 8.19)", "en_proportionate")}
<p>Our reading: the law does not ask every large venue for the same list. It asks for what suits that place, as far as is proportionate to its circumstances and the resources it has.</p>
{says("The summary also says", "en_training")}
<h2 id="document">2. A compliance document, sent to the regulator</h2>
<p>The guidance (paragraph 8.57) says the responsible person "{e(Q["en_doc_record"])}"</p>
<ul>
<li>"{e(Q["en_doc_1"])}"</li>
<li>"{e(Q["en_doc_2"])}"</li>
<li>"{e(Q["en_doc_3"])}"</li>
</ul>
<p>The regulator is the Security Industry Authority (SIA). On the form this document takes, the guidance (paragraph 8.56) says: "{e(Q["en_doc_guidance"])}" We had not seen that guidance on {CHECKED}.</p>
{says("Paragraph 8.66 says", "en_review")}
<p>It lists points when a review could happen:</p>
<ul>
<li>"{e(Q["en_rev_1"])}"</li>
<li>"{e(Q["en_rev_2"])}"</li>
<li>"{e(Q["en_rev_3"])}"</li>
<li>"{e(Q["en_rev_4"])}"</li>
</ul>
<p>Paragraph 8.67 says "{e(Q["en_secure"])}", so that it does not help anyone planning harm.</p>
<h2 id="senior">3. A senior individual, where the responsible person is an organisation</h2>
<p>Where the responsible person is a company or organisation rather than one person, the guidance (paragraph 6.8) says "{e(Q["en_senior"])}"</p>
{says("Paragraph 6.9 says", "en_delegate")}
{says("It adds", "en_same")}
<p>On what that means for the senior individual, paragraph 8.74 says "{e(Q["en_liability"])}". But where a company or organisation commits an offence under the Act, it says "{e(Q["en_prosecute"])}"</p>
<h2 id="cooperate">4. Others who control part of the place must help</h2>
{says("The guidance says (paragraph 8.68)", "en_cooperate")}
<p>Our reading: a landlord, a caterer or a company that runs part of a site may have to play its part, even though it is not the responsible person.</p>
<h2 id="penalties">The largest penalties</h2>
<p>The Act sets the largest penalty for enhanced duty premises or a qualifying event at £{PEN["enhanced_max_gbp"] // 1000000} million, or {PEN["enhanced_percent"]}% of qualifying worldwide revenue if that is more (section 18). The largest daily penalty is {money(PEN["enhanced_daily_max_gbp"])} (section 19). For comparison, the standard tier's largest penalty is {money(PEN["standard_max_gbp"])}.</p>
<h2 id="start">What to do before it starts</h2>
<p>This list is ours, not the government's:</p>
<ol>
<li>Check that the place really is in the enhanced tier: count the most people who may be there at the same time, as the guidance asks, with the <a href="../">checker</a> and the <a href="../martyns-law-how-to-count-people/">counting guide</a>.</li>
<li>Work out who the responsible person is, and if that is an organisation, who would be its senior individual.</li>
<li>List anyone else who controls part of the place, such as a landlord or a company that runs part of the site.</li>
<li>Read chapter 8 of the statutory guidance in full, and watch for the regulator's guidance on the compliance document.</li>
<li>Get the standard tier steps right first: they apply to the enhanced tier too.</li>
</ol>
<h2 id="free">Free official help</h2>
{FREE_HELP}
{says("The Home Office's factsheet says", "ho_consultants")}"""
en_faq = [
    ("What is the enhanced tier of Martyn's Law?", f"The tier for premises where {HI} or more people may be present, and for qualifying events. On top of the standard tier duties, the responsible person must put appropriate public protection measures in place, so far as is reasonably practicable, keep a compliance document and send it to the regulator, and, if the responsible person is an organisation, name a senior individual."),
    ("Do churches with 800 or more people have to meet the enhanced tier?", "No. Places of worship, childcare, schools and further education colleges stay in the standard tier however many people they hold."),
    ("What are the four public protection measures?", "The statutory guidance says they are in relation to monitoring, movement, physical safety and security, and security of information."),
    ("What goes in the compliance document?", "A statement of the procedures in place, a statement of the measures in place or planned, and an assessment of how they are expected to reduce harm and vulnerability. The guidance says the SIA will publish specific guidance on it."),
    ("Is the senior individual personally fined?", "The statutory guidance says the senior individual is not personally liable for a penalty notice for the responsible person's failure. But where an organisation commits a criminal offence under the Act, senior people may also be prosecuted if it was committed with their consent or connivance, or because of their neglect."),
    ("What is the largest fine in the enhanced tier?", f"The Act sets it at £{PEN['enhanced_max_gbp'] // 1000000} million, or {PEN['enhanced_percent']}% of qualifying worldwide revenue if that is more, with a largest daily penalty of {money(PEN['enhanced_daily_max_gbp'])}."),
]
guide("martyns-law-enhanced-tier-what-to-do/", f"Martyn's Law enhanced tier: what venues and events for {HI} or more people will have to do",
      f"What Martyn's Law's enhanced tier adds for venues of {HI} or more and big events: the four added duties, the compliance document, the senior individual and the largest penalties.",
      en_body, en_faq, ["guidance", "act_s18", "act_s19", "sia_role", "ho_factsheet"])

# ---------- Penalties, inspections and notices ----------
NC_FACTS = facts_dl([("The regulator", "Security Industry Authority (SIA)"), ("Visits", "Usually at least 72 hours' notice, in writing"),
                     ("Largest penalty, standard tier", money(PEN["standard_max_gbp"])),
                     ("Largest penalty, enhanced tier and events", f"£{PEN['enhanced_max_gbp'] // 1000000} million, or {PEN['enhanced_percent']}% of worldwide revenue if that is more"),
                     ("Starts", f"Expected {EXPECTED}. No exact day yet")])
nc_body = f"""<h1>Martyn's Law penalties: inspections, notices, fines and offences</h1>
<p class="lead">What the regulator can do if a venue or event does not do what Martyn's Law asks: inspections, three kinds of notice, money penalties and, in the most serious cases, prosecution. This page sets it out from the Home Office's statutory guidance, chapter 9. Read on {CHECKED}.</p>
{NC_FACTS}
<div class="note"><b>Not in force yet.</b> No one can be fined under Martyn's Law today. The law is expected to start in {e(EXPECTED)}. The regulator says it will publish its own guidance on how it will use these powers.</div>
<h2 id="regulator">Who enforces it</h2>
{says("The statutory guidance says", "nc_regulator")}
{says("And", "nc_s12")}
<h2 id="inspections">Inspections</h2>
{says("The guidance says (paragraph 9.3)", "nc_powers")}
<p>On visits, paragraph 9.4 says "{e(Q["nc_72"])}" It adds: "{e(Q["nc_grounds"])}" The same paragraph sets out when an inspector may come in without that notice, for example with a warrant.</p>
<p>Among the things an inspector may do on a visit, paragraph 9.5 lists:</p>
<ul>
<li>"{e(Q["nc_may_1"])}"</li>
<li>"{e(Q["nc_may_2"])}"</li>
<li>"{e(Q["nc_may_3"])}"</li>
<li>"{e(Q["nc_may_4"])}"</li>
<li>"{e(Q["nc_may_5"])}"</li>
</ul>
{says("Paragraph 9.7 says", "nc_id")}
<h3>Asking for information</h3>
{says("Paragraph 9.8 says", "nc_info")}
<h2 id="notices">The three notices</h2>
<h3>Compliance notice</h3>
{says("Paragraph 9.10 says", "nc_compliance")}
<p>It is not only for the responsible person. "{e(Q["nc_compliance_who"])}"</p>
<h3>Restriction notice (enhanced tier and events only)</h3>
{says("Paragraph 9.11 says", "nc_restriction_who")}
{says("It goes on", "nc_restriction")}
<h3>Penalty notice</h3>
{says("Paragraph 9.12 says", "nc_penalty")}
<p>The requirements it lists are:</p>
<ul>
<li>"{e(Q["nc_req_1"])}"</li>
<li>"{e(Q["nc_req_2"])}"</li>
<li>"{e(Q["nc_req_3"])}"</li>
<li>"{e(Q["nc_req_4"])}"</li>
<li>"{e(Q["nc_req_5"])}"</li>
<li>"{e(Q["nc_req_6"])}"</li>
<li>"{e(Q["nc_req_7"])}"</li>
</ul>
<h2 id="amounts">The largest money penalties</h2>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>What</th><th>Standard tier premises</th><th>Enhanced tier premises and qualifying events</th></tr></thead>
<tbody>
<tr><td class="n">Largest penalty</td><td>{money(PEN["standard_max_gbp"])}</td><td>£{PEN["enhanced_max_gbp"] // 1000000} million, or {PEN["enhanced_percent"]}% of qualifying worldwide revenue if that is higher</td></tr>
<tr><td class="n">Largest daily penalty</td><td>{money(PEN["standard_daily_max_gbp"])} a day</td><td>{money(PEN["enhanced_daily_max_gbp"])} a day</td></tr>
<tr><td class="n">Not going to an interview the regulator asked for</td><td colspan="2">{money(PEN["notice_max_gbp"])}</td></tr>
</tbody></table></div>
{says("Paragraph 9.14 says", "nc_std_max")}
{says("Paragraph 9.15 says", "nc_enh_max")}
<p>Daily penalties only follow a notice that was not complied with. Paragraph 9.16 says "{e(Q["nc_daily"])}"</p>
<p>These are the largest amounts, not fixed fines. Paragraph 9.9 says "{e(Q["nc_calc"])}" We had not seen that guidance on {CHECKED}.</p>
<h2 id="offences">Criminal offences</h2>
{says("Paragraph 9.17 says", "nc_serious")}
<p>The offences the guidance lists (figure 16) are:</p>
<ul>
<li>"{e(Q["nc_off_1"])}" The guidance adds: "{e(Q["nc_std_not_crime"])}"</li>
<li>"{e(Q["nc_off_2"])}"</li>
<li>"{e(Q["nc_off_3"])}", where the person knows it is false or misleading or is reckless about it.</li>
<li>"{e(Q["nc_off_4"])}"</li>
<li>"{e(Q["nc_off_5"])}"</li>
<li>"{e(Q["nc_off_6"])}"</li>
</ul>
<p>For not complying with a compliance, restriction or information notice, the guidance's table says: "{e(Q["nc_defence"])}" On sentences, paragraph 9.18 says "{e(Q["nc_courts"])}" For failing to comply with a compliance notice, the table gives the largest sentences for England and Wales, Scotland and Northern Ireland: on the most serious route, an unlimited fine, up to two years in prison, or both.</p>
<p>Senior people in a company or organisation can be prosecuted too in some cases. See our <a href="../martyns-law-enhanced-tier-what-to-do/#senior">enhanced tier</a> page.</p>
<h2 id="claims">No new right to claim compensation</h2>
{says("Paragraph 9.21 says", "nc_no_claim")}
<p>The guidance adds that this does not affect rights people already have, such as negligence claims.</p>
<h2 id="start">How to stay clear</h2>
<p>This list is ours, not the government's:</p>
<ol>
<li>Find out whether you are covered, and in which tier: use the <a href="../">checker</a>.</li>
<li>Tell the regulator when you become responsible, once its notifying service opens. That is one of the requirements on the list above.</li>
<li>Have your procedures in place by the start date: see the <a href="../martyns-law-standard-tier-what-to-do/">standard tier</a> page, and the <a href="../martyns-law-enhanced-tier-what-to-do/">enhanced tier</a> page if you are in it.</li>
<li>Keep a short record of what you have done and when.</li>
<li>If a notice arrives, read it, do what it asks by the date it gives, and keep proof that you did.</li>
</ol>
<h2 id="free">Free official help</h2>
{FREE_HELP}
{says("The Home Office's factsheet says", "ho_consultants")}"""
nc_faq = [
    ("What is the fine for breaking Martyn's Law?", f"The largest penalty is {money(PEN['standard_max_gbp'])} for standard tier premises, and £{PEN['enhanced_max_gbp'] // 1000000} million or {PEN['enhanced_percent']}% of qualifying worldwide revenue, whichever is higher, for enhanced tier premises and qualifying events. These are the largest amounts, not fixed fines."),
    ("Will the regulator warn me before an inspection?", "The statutory guidance says an inspector will usually have to give at least 72 hours' notice in writing, and must have reasonable grounds to believe the premises or event is covered. It also sets out cases where notice is not needed, for example with a warrant."),
    ("Can a village hall committee be prosecuted under Martyn's Law?", "Not for failing to comply with a compliance notice: the guidance says that is not a criminal offence for standard tier premises. Offences such as giving false information to the regulator or obstructing an inspector apply to anyone."),
    ("Who enforces Martyn's Law?", "The Security Industry Authority (SIA), a Home Office arm's length body. It will publish its own guidance on how it will use its powers."),
    ("Can someone sue a venue under Martyn's Law?", "The guidance says the Act does not give a new right to claim compensation for not complying with it. Rights people already have, such as negligence claims, are not affected."),
]
guide("martyns-law-penalties-inspections-and-notices/", "Martyn's Law penalties: inspections, notices, fines and offences",
      f"What the regulator can do under Martyn's Law: inspections with 72 hours' notice, compliance and restriction notices, penalties up to {money(PEN['standard_max_gbp'])} or £{PEN['enhanced_max_gbp'] // 1000000} million, and the offences.",
      nc_body, nc_faq, ["guidance", "act_s18", "act_s19", "sia_role", "ho_factsheet"])

# ---------- Sitemap ----------
urls = [""] + [p for p, _ in ALL_PAGES]
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{BASE}{u}</loc><lastmod>{CHECKED_ISO}</lastmod></url>\n")
    f.write("</urlset>\n")
print("built", len(urls), "pages")

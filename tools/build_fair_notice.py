#!/usr/bin/env python3
"""Builds the Fair Notice pages in sites/fair-notice/ from grounds.json.

Run from the top of the repository:  python3 tools/build_fair_notice.py
Change CHECKED whenever the facts are re-checked against GOV.UK.
"""
import html
import json
import os
import re

import shop  # the paid pack: sales page, buy buttons and download page (tools/shop.py)
import books  # the lab's books on Amazon: one box on the pages named in tools/books.config.json (tools/books.py)

# The site has had its own address since 30 November 2026. It is still built into sites/fair-notice/ in this
# repository, and Cloudflare Pages shows that folder at the address below (see CLAUDE.md, "Own website addresses").
BASE = "https://fairnoticecheck.co.uk/"
# The site's name for search engines. Google reads this from WebSite data on the home page of a site that has an
# address of its own (its page "Site names in Google Search", read 1 Dec 2026). It goes on the home page only.
SITE_LD = ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite",
           "name": "Fair Notice", "alternateName": ["Fair Notice Check", "fairnoticecheck.co.uk"], "url": BASE}, ensure_ascii=False) + "</script>\n")
HOST = "fairnoticecheck.co.uk"
# Where the same pages still sit on the free shared address. A visitor who lands there is sent on to BASE.
OLD_HOST = "sterlingcalc.github.io"
OLD_PATH = "/autonomous-venture-dashboard/sites/fair-notice/"
MOVE_JS = ("(function(){try{var l=location;if(l.hostname==='" + OLD_HOST + "'&&l.pathname.indexOf('" + OLD_PATH + "')===0)"
           "l.replace('" + BASE + "'+l.pathname.slice(" + str(len(OLD_PATH)) + ")+l.search+l.hash);}catch(e){}})();")
OUT = os.path.join(os.path.dirname(__file__), "..", "sites", "fair-notice")
SITE_ID = "fair-notice"

# Customer service address (since 2 Dec 2026): shown in the footer and under "Common questions" on every page.
# Cloudflare Email Routing passes it on to the owner's inbox, which is never written in this repository.
SUPPORT = "support@fairnoticecheck.co.uk"
SUPPORT_A = '<a href="mailto:' + SUPPORT + '">' + SUPPORT + '</a>'
SUPPORT_FOOT = "<p><b>Contact:</b> questions about this site, or about something you bought from us? Email " + SUPPORT_A + ". We cannot give legal advice on your own case.</p>"
SUPPORT_FAQ = '<p class="small">Something not answered here? Email ' + SUPPORT_A + '.</p>'

def with_support(body):
    """Puts the contact line straight under every 'Common questions' heading."""
    return re.sub(r'(<h2(?: id="questions")?>Common questions</h2>)', lambda m: m.group(1) + "\n" + SUPPORT_FAQ, body)
CHECKED = "30 November 2026"
CHECKED_ISO = "2026-11-30"

SRC_GROUNDS = "https://www.gov.uk/government/publications/grounds-for-possession-guidance-for-landlords-and-letting-agents/grounds-for-possession-guidance-for-landlords-and-letting-agents"
SRC_NOTICE = "https://www.gov.uk/evicting-tenants/giving-notice-to-evict-tenants"
SRC_RENT = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/rent-increases"
SRC_TENANTS = "https://www.gov.uk/guidance/renters-rights-act-overview-for-tenants"

grounds = json.load(open(os.path.join(OUT, "grounds.json"), encoding="utf-8"))
e = html.escape


# ---------- Page view counting ----------
# Each page adds one to its own counter on Abacus (abacus.jasoncameron.dev), a free counting service that
# needs no account. No cookies are used. It only counts on the live site, so tests do not add to it.
# The counter name is the page's folder name ("home" for the front page). tools/page-views.mjs reads the
# totals once a day and writes them to data.json. Keep COUNT_SPACE the same as in tools/page-views.config.json.
COUNT_SPACE = "fairnotice-uk"


def count_key(path):
    return path.strip("/") or "home"


def count_js(path):
    return ("(function(){try{if(location.hostname!=='" + HOST + "'||navigator.webdriver)return;"
            "fetch('https://abacus.jasoncameron.dev/hit/" + COUNT_SPACE + "/" + count_key(path) + "',"
            "{mode:'no-cors',credentials:'omit',keepalive:true}).catch(function(){});}catch(e){}})();")


def page(path, title, desc, body, depth, script="", head="", checked=None, not_found=False):
    checked = checked or CHECKED
    up = BASE if not_found else "../" * depth
    url = BASE + path
    if path == "" and not not_found:
        head = SITE_LD + head   # the home page tells search engines the site's name
    doc = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<script>{MOVE_JS}</script>
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="en_GB">
<meta property="og:image" content="{BASE}share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Fair Notice: check a renting notice in England, free">
<meta property="og:site_name" content="Fair Notice">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}style.css">
{head}</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{up or './'}">Fair <span>Notice</span></a>
<nav><a href="{up}eviction-notice-checker/">Eviction notice</a><a href="{up}rent-increase-checker/">Rent increase</a><a href="{up or "./"}#guides">Guides</a>{shop.nav(SITE_ID, up)}</nav>
</div></header>
<main class="wrap">
{with_support(body)}{books.at(SITE_ID, path, not_found)}
{shop.cta(SITE_ID, up, path)}
</main>
<footer><div class="wrap">
<p><b>Fair Notice</b> is a free, independent guide to the renting rules in England. It is general information, not legal advice, and it is not run by the government. The rules are different in Wales, Scotland and Northern Ireland.</p>
{shop.footer(SITE_ID)}<p>Facts last checked against GOV.UK on {checked}. If you have been given a notice or are worried about losing your home, get free advice from <a href="https://england.shelter.org.uk/" rel="noopener">Shelter</a> or <a href="https://www.citizensadvice.org.uk/housing/" rel="noopener">Citizens Advice</a>.</p>
{SUPPORT_FOOT}
<p>This site counts how many times each page is opened, using a free counting service. It uses no cookies and collects no names or other personal details.</p>
</div></footer>
{script}
<script>{count_js(path)}</script>
</body>
</html>
"""
    full = os.path.join(OUT, path, "index.html")
    if not_found:
        # The "page not found" page. Cloudflare Pages shows 404.html for any address that does not exist, at that
        # address, so every link on it is a full address (up is BASE). Without this file Cloudflare shows the home
        # page for every wrong address, as if it were a real page. It is kept out of search engines and is not counted.
        doc = doc.replace(f'<link rel="canonical" href="{url}">\n', '<meta name="robots" content="noindex">\n')
        doc = doc.replace(f'<meta property="og:url" content="{url}">\n', "")
        doc = doc.replace(f"<script>{count_js(path)}</script>\n", "")
        assert 'rel="canonical"' not in doc and "abacus" not in doc and 'content="noindex"' in doc
        full = os.path.join(OUT, "404.html")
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


# ---------- Guides: one page for each of the most common eviction reasons ----------
# Every fact below was read on GOV.UK on the CHECKED date. Leave out anything that is not on an official page.
ADVICE = ('<a href="https://england.shelter.org.uk/" rel="noopener">Shelter</a> or '
          '<a href="https://www.citizensadvice.org.uk/housing/" rel="noopener">Citizens Advice</a>')
AFTER = f"""
<h2>What happens when the notice runs out</h2>
<ul>
<li><b>The tenant does not have to leave</b> during the notice period or on the day it ends.</li>
<li>If the tenant stays, the landlord has to <b>apply to a court for a possession order</b>. Only a court can order a tenant to leave.</li>
<li>A landlord usually has <b>up to 12 months</b> from giving the notice to apply to the court.</li>
<li>The notice must be on <b>Form 3A</b>, give the right notice period and say which numbered reason ("ground") is being used.</li>
</ul>
"""
DEPOSIT = """<li><b>The deposit must be in order.</b> If a deposit was taken, a court only makes a possession order if it has been returned, a dispute about it has been settled, or it is still protected in a government-approved scheme with the scheme's rules followed and the required information given to the tenant.</li>"""

GUIDES = [
    {
        "path": "rent-arrears-eviction/",
        "grounds": ["8", "10", "11"],
        "short": "Rent arrears",
        "card": "How much rent must be owed before a landlord can evict, the 4 weeks' notice rule, and a quick check of the 3 months' rent test.",
        "title": "Eviction for rent arrears in England: how much must be owed?",
        "desc": "Plain-English guide to eviction for rent arrears in England after 1 May 2026. The 3 months' rent test, 4 weeks' notice, Universal Credit delays, and a free date checker.",
        "h1": "Eviction for rent arrears in England",
        "lead": "Since 1 May 2026 a landlord in England can use three different reasons when rent is owed. Each needs at least 4 weeks' notice. Only one of them means the court must order the tenant to leave, and that one needs at least 3 months' rent to be owed.",
        "facts": [("Minimum notice", "4 weeks, for all three reasons"),
                  ("Form", "Form 3A"),
                  ("Ground 8", "At least 3 months' rent owed. The court must order the tenant to leave if the landlord proves it"),
                  ("Grounds 10 and 11", "Some rent owed, or rent often paid late. The court decides if it is reasonable")],
        "body": f"""
<h2>The three rent arrears reasons</h2>
<h3>Ground 8: serious rent arrears</h3>
<ul>
<li>The tenant must owe <b>at least 3 months' rent</b> if rent is paid monthly, or <b>at least 13 weeks' rent</b> if it is paid weekly or fortnightly.</li>
<li>That much must be owed on <b>two days</b>: the day the notice is given and the day of the court hearing.</li>
<li>If the tenant pays the arrears off, or brings them below that level, before the hearing, the landlord <b>cannot use this reason</b>.</li>
<li>Rent that is owed only because a <b>Universal Credit payment has not arrived</b> does not count. A landlord cannot evict under this reason for that.</li>
<li>It is a <b>"must-grant"</b> reason: if the landlord proves it, the court must order the tenant to leave.</li>
</ul>
<h3>Ground 10: some rent is owed</h3>
<ul>
<li>This covers rent that is owed but is <b>less than 3 months' worth</b>.</li>
<li>The court only orders the tenant to leave if it thinks that is <b>reasonable</b>.</li>
</ul>
<h3>Ground 11: rent is often paid late</h3>
<ul>
<li>This covers a tenant who has <b>repeatedly paid the rent late</b>, even if nothing is owed right now.</li>
<li>Again, the court only orders the tenant to leave if it thinks that is <b>reasonable</b>.</li>
</ul>

<h2>Check the 3 months' rent test</h2>
<div class="card">
<label for="freq">How often is the rent paid?</label>
<select id="freq"><option value="m">Every month</option><option value="w">Every week</option><option value="f">Every 2 weeks</option></select>
<label for="rentamt">Rent for each payment (£)</label>
<input type="number" id="rentamt" min="0" step="0.01" inputmode="decimal">
<label for="owed">Rent owed today (£)
<span class="hint">Leave out any rent that is owed only because a Universal Credit payment has not arrived.</span></label>
<input type="number" id="owed" min="0" step="0.01" inputmode="decimal">
<button id="testgo" type="button">Check the amount</button>
</div>
<div id="testout" aria-live="polite"></div>

{AFTER}

<h2>If you are a tenant</h2>
<ul>
<li><b>Paying some of it off can change things.</b> Ground 8 only works if at least 3 months' rent (or 13 weeks') is still owed on the day of the hearing.</li>
<li><b>Tell the landlord if Universal Credit is late.</b> Rent owed for that reason does not count towards Ground 8.</li>
<li><b>Ask about a repayment plan.</b> Citizens Advice can help you work one out.</li>
<li><b>Get free advice early</b> from {ADVICE}. The government's Housing Loss Prevention Advice Service also gives free advice to tenants who are at risk of losing their home.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>Try a managed payment first.</b> If the tenant gets Universal Credit you can ask the Department for Work and Pensions to pay the rent part straight to you: see <a href="../universal-credit-rent-arrears/">Universal Credit and rent arrears</a>. For Housing Benefit, ask the local council.</li>
<li><b><a href="../how-to-give-form-3a-notice/">Use Form 3A</a></b> and name every reason you are relying on. A notice can list more than one. Remember that Ground 8 falls away if the arrears drop below the level before the hearing.</li>
<li><b>Keep proof</b> of the rent owed, such as bank statements, and proof of how and when you gave the notice.</li>
{DEPOSIT}
</ul>
""",
        "faq": [("How much rent do you have to owe to be evicted in England?",
                 "For the strongest reason, Ground 8, the tenant must owe at least 3 months' rent if rent is paid monthly, or at least 13 weeks' rent if it is paid weekly or fortnightly. That much must be owed both when the notice is given and on the day of the court hearing. A landlord can also use Ground 10 for smaller arrears, but then the court decides whether eviction is reasonable."),
                ("How much notice does a landlord have to give for rent arrears?",
                 "At least 4 weeks, on Form 3A. After that the landlord can apply to a court. The tenant does not have to leave until a court orders it."),
                ("Can I be evicted if my Universal Credit is late?",
                 "Not under Ground 8. Rent that is owed only because a Universal Credit payment has not arrived does not count towards the 3 months' rent test."),
                ("What if I pay the arrears before the court hearing?",
                 "If what you owe is below 3 months' rent (or 13 weeks' rent) on the day of the hearing, the landlord cannot use Ground 8. The court could still look at Grounds 10 or 11 if they are on the notice, but only orders the tenant to leave under those if it thinks that is reasonable.")],
    },
    {
        "path": "landlord-selling-eviction/",
        "grounds": ["1A"],
        "short": "Landlord selling",
        "card": "The 4 months' notice a landlord must give to sell, and why it cannot be used in the first year of a tenancy.",
        "title": "Landlord selling the house: notice and tenant rights (England)",
        "desc": "Plain-English guide to eviction when a landlord wants to sell in England after 1 May 2026. 4 months' notice, the first 12 months rule, and a free date checker.",
        "h1": "Landlord selling the home: the notice rules in England",
        "lead": "Since 1 May 2026 a landlord in England who wants to sell must give at least 4 months' notice, and cannot use this reason in the first 12 months of a new tenancy. The tenant does not have to leave until a court orders it.",
        "facts": [("Minimum notice", "4 months"),
                  ("First year of the tenancy", "Cannot be used. A notice can be given in that time but must not run out before the 12 months are up"),
                  ("Form", "Form 3A, naming Ground 1A"),
                  ("Type", "Must-grant: the court must order the tenant to leave if the landlord proves it")],
        "body": f"""
<h2>When a landlord can use this reason</h2>
<ul>
<li>The landlord must <b>intend to sell</b> the home.</li>
<li>It <b>cannot be used in the first 12 months</b> of a new tenancy. The landlord can give the notice during those 12 months, but it must not run out before they end.</li>
<li>The notice must be for <b>at least 4 months</b>.</li>
<li><b>Most social landlords cannot use it.</b></li>
<li>It cannot be used for older "lifetime" tenancies: assured tenancies that began before 1 May 2026 and were not assured shorthold tenancies.</li>
<li>It is a <b>"must-grant"</b> reason. If the landlord proves it, the court must order the tenant to leave.</li>
</ul>

<h2>A worked example</h2>
<div class="card">
<p style="margin:0">A tenancy begins on <b>1 September 2026</b>. On <b>1 March 2027</b> the landlord gives a Form 3A notice to sell. Four months later is 1 July 2027, but that is still inside the first 12 months. So the notice cannot run out before <b>1 September 2027</b>, and the landlord cannot apply to court before then.</p>
</div>

{AFTER}

<h2>If you are a tenant</h2>
<ul>
<li><b>Check the dates</b> with the checker above. A notice that is too short, or that runs out inside the first 12 months, may not be valid.</li>
<li><b>You do not have to move out when the notice ends.</b> The landlord needs a court order.</li>
<li><b>Keep paying the rent</b> and keep the notice and any messages about the sale.</li>
<li><b>Get free advice</b> from {ADVICE} before you agree to leave or sign anything.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b><a href="../how-to-give-form-3a-notice/">Use Form 3A</a></b>, name Ground 1A, and give at least 4 months.</li>
<li><b>Count the first 12 months.</b> If the tenancy is less than a year old, the notice must end on or after its first anniversary.</li>
<li><b>Keep proof</b> of how and when you gave the notice.</li>
{DEPOSIT}
</ul>
""",
        "faq": [("How much notice does a landlord have to give if they are selling?",
                 "At least 4 months, on Form 3A, using Ground 1A. This applies to notices given in England on or after 1 May 2026."),
                ("Can my landlord sell in the first year of my tenancy?",
                 "A landlord cannot evict a tenant to sell in the first 12 months of a new tenancy. They can give the notice during that time, but it must not run out before the 12 months are up."),
                ("Do I have to leave when the notice ends?",
                 "No. If you stay, the landlord has to apply to a court for a possession order. Only a court can order you to leave."),
                ("Can a landlord still use a section 21 notice to sell?",
                 "No. Since 1 May 2026 a landlord in England cannot give a new 'no-fault' section 21 notice. A landlord who wants to sell has to use Ground 1A instead.")],
    },
    {
        "path": "landlord-moving-in-eviction/",
        "grounds": ["1"],
        "short": "Landlord or family moving in",
        "card": "The 4 months' notice a landlord must give to move in themselves or move close family in, and the first year rule.",
        "title": "Landlord moving back in: notice and tenant rights in England",
        "desc": "Plain-English guide to eviction when a landlord or their close family wants to move in, in England after 1 May 2026. 4 months' notice, the first 12 months rule, and a free date checker.",
        "h1": "Landlord or family moving in: the notice rules in England",
        "lead": "Since 1 May 2026 a landlord in England who needs the home for themselves or a close family member must give at least 4 months' notice, and cannot use this reason in the first 12 months of a new tenancy.",
        "facts": [("Minimum notice", "4 months"),
                  ("First year of the tenancy", "Cannot be used. A notice can be given in that time but must not run out before the 12 months are up"),
                  ("Form", "Form 3A, naming Ground 1"),
                  ("Type", "Must-grant: the court must order the tenant to leave if the landlord proves it")],
        "body": f"""
<h2>When a landlord can use this reason</h2>
<ul>
<li>The landlord, or a <b>close family member</b>, must <b>need to move into</b> the home.</li>
<li>It <b>cannot be used in the first 12 months</b> of a new tenancy. The landlord can give the notice during those 12 months, but it must not run out before they end.</li>
<li>The notice must be for <b>at least 4 months</b>.</li>
<li>The landlord or family member can only move in <b>after the tenant has left or been evicted</b>.</li>
<li>It is a <b>"must-grant"</b> reason. If the landlord proves it, the court must order the tenant to leave.</li>
</ul>
<div class="note"><b>Who counts as close family?</b> The government's guide for landlords says "close family member" but does not list which relatives count. If the notice names a relative and you are not sure, ask an adviser to check.</div>

<h2>A worked example</h2>
<div class="card">
<p style="margin:0">A tenancy begins on <b>1 September 2026</b>. On <b>1 March 2027</b> the landlord gives a Form 3A notice because a close family member needs to move in. Four months later is 1 July 2027, but that is still inside the first 12 months. So the notice cannot run out before <b>1 September 2027</b>, and the landlord cannot apply to court before then.</p>
</div>

{AFTER}

<h2>If you are a tenant</h2>
<ul>
<li><b>Check the dates</b> with the checker above. A notice that is too short, or that runs out inside the first 12 months, may not be valid.</li>
<li><b>You do not have to move out when the notice ends.</b> The landlord needs a court order.</li>
<li><b>Keep paying the rent</b> and keep the notice and any messages about it.</li>
<li><b>Get free advice</b> from {ADVICE} before you agree to leave or sign anything.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b><a href="../how-to-give-form-3a-notice/">Use Form 3A</a></b>, name Ground 1, and give at least 4 months.</li>
<li><b>Count the first 12 months.</b> If the tenancy is less than a year old, the notice must end on or after its first anniversary.</li>
<li><b>Keep proof</b> of how and when you gave the notice.</li>
{DEPOSIT}
</ul>
""",
        "faq": [("How much notice does a landlord have to give to move back in?",
                 "At least 4 months, on Form 3A, using Ground 1. This applies to notices given in England on or after 1 May 2026."),
                ("Can my landlord move back in during the first year?",
                 "A landlord cannot evict a tenant for this reason in the first 12 months of a new tenancy. They can give the notice during that time, but it must not run out before the 12 months are up."),
                ("Can a landlord evict me so a relative can move in?",
                 "Yes, if a close family member needs to live in the home. The same 4 months' notice and first 12 months rule apply."),
                ("Do I have to leave when the notice ends?",
                 "No. If you stay, the landlord has to apply to a court for a possession order. Only a court can order you to leave.")],
    },
    {
        "path": "antisocial-behaviour-eviction/",
        "grounds": ["7A", "14"],
        "short": "Antisocial behaviour",
        "card": "Why there is no waiting time for antisocial behaviour, the 14 day rule, and the difference between Grounds 7A and 14.",
        "title": "Eviction for antisocial behaviour in England: notice and court",
        "desc": "Plain-English guide to eviction for antisocial behaviour in England after 1 May 2026. No notice period, the 14 day court rule, and the difference between Grounds 7A and 14.",
        "h1": "Eviction for antisocial behaviour in England",
        "lead": "Antisocial behaviour is the one area where a landlord in England does not have to wait. After giving a notice the landlord can apply to court straight away, but the court cannot order the tenant to leave for at least 14 days.",
        "facts": [("Minimum notice", "None. The landlord can apply to court straight after giving the notice"),
                  ("Earliest court order", "14 days after the notice was given"),
                  ("Ground 7A", "Serious cases, such as a conviction. The court must order the tenant to leave if the landlord proves it"),
                  ("Ground 14", "Other antisocial behaviour. The court decides if it is reasonable")],
        "body": f"""
<h2>The two antisocial behaviour reasons</h2>
<h3>Ground 7A: serious antisocial or criminal behaviour</h3>
<ul>
<li>It applies when the tenant, someone living with them or a visitor has been <b>convicted of a serious offence</b> or has <b>broken a court order</b> made to stop antisocial behaviour.</li>
<li>It also applies when the council or police have applied for a <b>closure order</b> and the tenant has been kept out of the home for more than 48 hours.</li>
<li>It is a <b>"must-grant"</b> reason. If the landlord proves it, the court must order the tenant to leave.</li>
</ul>
<h3>Ground 14: antisocial behaviour</h3>
<ul>
<li>It applies when the tenant, someone living with them or a visitor <b>behaves antisocially</b>, or has committed a serious offence near the home.</li>
<li>The behaviour <b>does not have to happen inside the home</b>. It can be nearby.</li>
<li>The court only orders the tenant to leave if it thinks that is <b>reasonable</b>.</li>
</ul>

<h2>How the timing works</h2>
<ul>
<li>There is <b>no notice period</b>. The landlord can apply to court as soon as the notice has been given.</li>
<li>The court <b>cannot make a possession order for 14 days</b> from the day the notice was given.</li>
<li>The notice must still be on <b>Form 3A</b> and say which reason is being used.</li>
<li>The tenant <b>does not have to leave</b> unless a court orders it.</li>
<li>The usual <b>deposit rules do not apply</b> to these two reasons. For other reasons a court will not make an order if the deposit has not been dealt with properly.</li>
</ul>

<h2>If you are a tenant</h2>
<ul>
<li><b>Act quickly.</b> Because there is no waiting time, a court date can come sooner than with any other reason.</li>
<li><b>Check which reason is on the notice.</b> With Ground 14 the court has to think eviction is reasonable, so your side of the story matters.</li>
<li><b>You are answerable for visitors too.</b> Both reasons cover people who live with you or visit you.</li>
<li><b>Get free advice straight away</b> from {ADVICE}. The government's Housing Loss Prevention Advice Service also gives free advice to tenants who are at risk of losing their home.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b><a href="../how-to-give-form-3a-notice/">Use Form 3A</a></b> and name the reason. Ground 7A needs one of the set events, such as a conviction. Ground 14 covers wider antisocial behaviour but leaves the decision to the court.</li>
<li><b>Keep a clear record</b> of what happened and when, and proof of how and when you gave the notice.</li>
<li>You usually have <b>up to 12 months</b> from giving the notice to apply to court.</li>
</ul>
""",
        "faq": [("How much notice does a landlord have to give for antisocial behaviour?",
                 "None. For Grounds 7A and 14 the landlord can apply to court straight after giving the notice. The court cannot make a possession order until at least 14 days after the notice was given."),
                ("What is the difference between Ground 7A and Ground 14?",
                 "Ground 7A is for serious cases, such as a conviction for a serious offence, breaking a court order about antisocial behaviour, or a closure order. If the landlord proves it, the court must order the tenant to leave. Ground 14 covers other antisocial behaviour, and the court only orders the tenant to leave if it thinks that is reasonable."),
                ("Can I be evicted for something my visitor did?",
                 "Yes. Both reasons cover the tenant, anyone living with them and anyone visiting them."),
                ("Does the behaviour have to happen inside the home?",
                 "No. For Ground 14 the behaviour can happen in the home or nearby.")],
    },
    {
        "path": "breach-of-tenancy-eviction/",
        "grounds": ["12", "13", "15"],
        "short": "Broken tenancy rules or damage",
        "card": "The 2 weeks' notice rule when a tenant has broken the tenancy agreement or let the home or furniture get worse, and why the court decides.",
        "title": "Eviction for breaking the tenancy agreement or damage (England)",
        "desc": "Plain-English guide to eviction for breaking a tenancy agreement or damaging the home in England after 1 May 2026. 2 weeks' notice, why the court decides, and a free date checker.",
        "h1": "Eviction for breaking the tenancy agreement or damage in England",
        "lead": "A landlord in England can give 2 weeks' notice if a tenant has broken a rule in the tenancy agreement, or has let the home or its furniture get worse. None of these reasons is automatic: a court decides whether it is reasonable to order the tenant to leave.",
        "facts": [("Minimum notice", "2 weeks, for all three reasons"),
                  ("Form", "Form 3A"),
                  ("Ground 12", "A rule in the tenancy agreement, other than paying rent, has been broken"),
                  ("Grounds 13 and 15", "The condition of the home (13) or the furniture (15) has been allowed to get worse"),
                  ("Type", "Court decides: the tenant only has to leave if the court thinks that is reasonable")],
        "body": f"""
<h2>The three reasons</h2>
<h3>Ground 12: the tenancy agreement has been broken</h3>
<ul>
<li>The tenant must have broken <b>one or more rules in the tenancy agreement</b>.</li>
<li>It covers rules that are <b>not about paying rent</b>. Rent that is owed or paid late has its own reasons: see the <a href="../rent-arrears-eviction/">rent arrears guide</a>.</li>
<li>The landlord must give at least <b>2 weeks' notice</b> before applying to court.</li>
</ul>
<h3>Ground 13: the home has got worse</h3>
<ul>
<li>The tenant must have <b>allowed the condition of the home to get worse</b>.</li>
<li>The landlord must give at least <b>2 weeks' notice</b> before applying to court.</li>
</ul>
<h3>Ground 15: the furniture has got worse</h3>
<ul>
<li>The tenant must have <b>allowed the condition of the furniture to get worse</b>.</li>
<li>The landlord must give at least <b>2 weeks' notice</b> before applying to court.</li>
</ul>

<h2>The court decides</h2>
<ul>
<li>All three are <b>"court decides"</b> reasons. Proving the reason is not enough on its own.</li>
<li>The court can look at <b>whether eviction is reasonable</b>, even when there is evidence against the tenant.</li>
<li>So both sides should be ready to explain what happened and what has been done to put it right.</li>
</ul>

{AFTER}

<h2>If you are a tenant</h2>
<ul>
<li><b>Check which reason is on the notice</b> and what the landlord says you did. The notice must name the numbered reason.</li>
<li><b>Check the dates</b> with the checker above. A notice that is too short may not be valid.</li>
<li><b>Your side matters.</b> The court only orders a tenant to leave under these reasons if it thinks that is reasonable.</li>
<li><b>You do not have to move out when the notice ends.</b> The landlord needs a court order.</li>
<li><b>Get free advice quickly</b> from {ADVICE}. Two weeks is a short time.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b><a href="../how-to-give-form-3a-notice/">Use Form 3A</a></b>, name each reason you are relying on, and give at least 2 weeks.</li>
<li><b>Keep clear evidence</b>: the tenancy agreement, what was broken or damaged, dates, photos and any messages.</li>
<li><b>Expect the court to weigh it up.</b> These reasons are not automatic, even with good evidence.</li>
{DEPOSIT}
</ul>
""",
        "faq": [("How much notice does a landlord have to give for breaking the tenancy agreement?",
                 "At least 2 weeks, on Form 3A, using Ground 12. After that the landlord can apply to a court. The tenant does not have to leave unless a court orders it."),
                ("Will the court always evict a tenant who broke the tenancy agreement?",
                 "No. Ground 12 is a 'court decides' reason. The court can consider whether eviction is reasonable, even when there is evidence against the tenant."),
                ("Can a tenant be evicted for damaging the home or the furniture?",
                 "A landlord can use Ground 13 if the tenant has allowed the condition of the home to get worse, or Ground 15 if they have allowed the furniture to get worse. Both need at least 2 weeks' notice, and the court decides whether eviction is reasonable."),
                ("Do I have to leave when the 2 weeks are up?",
                 "No. If you stay, the landlord has to apply to a court for a possession order. Only a court can order you to leave.")],
    },
    {
        "path": "student-house-eviction/",
        "grounds": ["4A"],
        "short": "Student houses",
        "card": "The 4 months' notice a landlord must give to get a shared student house back for the next group of students, and when this reason cannot be used.",
        "title": "Student house eviction in England: the 4 months' notice rule",
        "desc": "Plain-English guide to Ground 4A for shared student houses in England after 1 May 2026. 4 months' notice, the advance warning rule, the 6 months rule, and a free date checker.",
        "h1": "Student houses: the notice rules in England",
        "lead": "Since 1 May 2026 a landlord of a shared student house in England can ask for the home back for the next group of students. They must give at least 4 months' notice, and must have warned the tenants in advance that they might do this.",
        "facts": [("Minimum notice", "4 months"),
                  ("Which homes", "Shared houses (HMOs) let to full-time students"),
                  ("Advance warning", "The landlord must have given advance notice that they intend to use this reason"),
                  ("Cannot be used", "If the tenancy was agreed more than 6 months before it started"),
                  ("Type", "Must-grant: the court must order the tenants to leave if the landlord proves it")],
        "body": f"""
<h2>When a landlord can use this reason</h2>
<ul>
<li>The home must be a shared house, known as an <b>HMO</b> (house in multiple occupation), that is <b>let to full-time students</b>.</li>
<li>The government's guide describes an HMO as a home where <b>at least 3 tenants</b> live, forming <b>more than 1 household</b>, who <b>share a toilet, bathroom or kitchen</b>.</li>
<li>The home must be <b>needed for a new group of students</b>, in line with the academic year, <b>between 1 June and 30 September</b>.</li>
<li>The landlord must have given <b>advance notice</b> that they intend to use this reason.</li>
<li>It <b>cannot be used if the tenancy was agreed more than 6 months before it started</b>.</li>
<li>The notice must be for <b>at least 4 months</b>.</li>
<li>It is a <b>"must-grant"</b> reason. If the landlord proves it, the court must order the tenants to leave.</li>
</ul>

<h2>A worked example</h2>
<div class="card">
<p style="margin:0">A landlord gives a Form 3A notice to a house of full-time students on <b>1 March 2027</b>. Four months later is <b>1 July 2027</b>, so the landlord cannot apply to court before that day. If the landlord waited until 1 June 2027 to give notice, the earliest day would be 1 October 2027.</p>
</div>

{AFTER}

<h2>If you are a student tenant</h2>
<ul>
<li><b>Check you were warned.</b> The landlord must have given advance notice that they intend to use this reason. If you were never told, get advice.</li>
<li><b>Check when you signed.</b> This reason cannot be used if the tenancy was agreed more than 6 months before it started.</li>
<li><b>Check the dates</b> with the checker above. The notice must be for at least 4 months.</li>
<li><b>You do not have to move out when the notice ends.</b> The landlord needs a court order.</li>
<li><b>Get free advice</b> from your students' union, {ADVICE}.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>Give the advance notice.</b> Without it you cannot rely on this reason.</li>
<li><b>Do not sign too early.</b> If the tenancy is agreed more than 6 months before it starts, this reason is not open to you.</li>
<li><b><a href="../how-to-give-form-3a-notice/">Use Form 3A</a></b>, name Ground 4A, and give at least 4 months.</li>
<li><b>Keep proof</b> that the tenants are full-time students, of the advance notice, and of how and when you gave the Form 3A notice.</li>
{DEPOSIT}
</ul>
<div class="note"><b>University halls are different.</b> Ground 4 is a separate reason that only universities and colleges can use for their own student accommodation, and it needs 2 weeks' notice. See the <a href="../eviction-notice-checker/#ground-4">full list of reasons</a>.</div>
""",
        "faq": [("How much notice does a student landlord have to give?",
                 "At least 4 months, on Form 3A, using Ground 4A. This applies to shared student houses in England for notices given on or after 1 May 2026."),
                ("Which student houses does Ground 4A cover?",
                 "Shared houses (HMOs) let to full-time students. The government's guide describes an HMO as a home where at least 3 tenants live, forming more than 1 household, and share a toilet, bathroom or kitchen."),
                ("Can a landlord use Ground 4A if we signed the tenancy a long time ahead?",
                 "Not if the tenancy was agreed more than 6 months before it started. In that case the landlord cannot use this reason to evict."),
                ("Does the landlord have to warn students in advance?",
                 "Yes. The landlord must have given advance notice that they intend to use this reason."),
                ("Do we have to leave when the notice ends?",
                 "No. If you stay, the landlord has to apply to a court for a possession order. Only a court can order you to leave.")],
    },
    {
        "path": "mortgage-lender-repossession/",
        "grounds": ["2"],
        "short": "Mortgage lender taking the home back",
        "card": "What happens to a tenant when the landlord misses mortgage payments and the lender wants to sell: 4 months' notice and a court order.",
        "title": "Landlord's home being repossessed: tenant rights in England",
        "desc": "Plain-English guide for tenants in England when a landlord's mortgage lender wants the home back to sell it. 4 months' notice under the rules from 1 May 2026, and a free date checker.",
        "h1": "Mortgage lender taking the home back: the notice rules in England",
        "lead": "If a landlord in England misses mortgage payments, the lender can ask for the home back so it can be sold. Under the rules that began on 1 May 2026 the tenant must be given at least 4 months' notice first, and only has to leave on the date set by a court.",
        "facts": [("Minimum notice", "4 months"),
                  ("Who uses it", "The landlord's mortgage lender, for example a bank"),
                  ("Why", "To sell the home after the landlord has missed mortgage payments"),
                  ("Type", "Must-grant: the court must order the tenant to leave if the reason is proved")],
        "body": f"""
<h2>When this reason can be used</h2>
<ul>
<li>A <b>lender, such as a bank</b>, can use it to get the home back <b>so it can be sold</b>.</li>
<li>It applies when the <b>landlord has missed mortgage payments</b>.</li>
<li>The tenant must be given <b>at least 4 months' notice</b> before the landlord or the lender can apply to court.</li>
<li>It is a <b>"must-grant"</b> reason. If it is proved, the court must make a possession order.</li>
<li>The tenant then has to leave <b>on the date written in the court order</b>, not before.</li>
</ul>

<h2>A worked example</h2>
<div class="card">
<p style="margin:0">A tenant is given a Form 3A notice naming Ground 2 on <b>10 January 2027</b>. Four months later is <b>10 May 2027</b>. Nobody can apply to court for a possession order before that day, and the tenant does not have to leave until the date a court sets.</p>
</div>

<h2>What happens when the notice runs out</h2>
<ul>
<li><b>The tenant does not have to leave</b> during the notice period or on the day it ends.</li>
<li>If the tenant stays, the lender or landlord has to <b>apply to a court for a possession order</b>. Only a court can order a tenant to leave.</li>
<li>The notice must be on <b>Form 3A</b>, give the right notice period and say which numbered reason ("ground") is being used.</li>
</ul>

<h2>If you are a tenant</h2>
<ul>
<li><b>This is not about anything you did.</b> The reason is the landlord's missed mortgage payments.</li>
<li><b>Check the dates</b> with the checker above. The notice must be for at least 4 months.</li>
<li><b>Open every letter that comes to the home</b>, including ones addressed to "the occupier". They may be about a court date.</li>
<li><b>You do not have to move out when the notice ends.</b> A court has to make an order first, and the order gives the date.</li>
<li><b>Get free advice straight away</b> from {ADVICE}, and ask before you change who you pay your rent to.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>This reason is for the lender.</b> If you want to sell the home yourself, the reason to use is Ground 1A: see the <a href="../landlord-selling-eviction/">landlord selling guide</a>.</li>
<li><b>Talk to your lender early</b> if you are struggling with payments, and tell your tenant what is happening.</li>
<li>The tenant must still get <b>at least 4 months' notice</b>, and can stay until a court orders otherwise.</li>
</ul>
""",
        "faq": [("What happens to tenants if the landlord's home is repossessed?",
                 "The lender can use Ground 2 to get the home back to sell it. The tenant must be given at least 4 months' notice, and then a court has to make a possession order. The tenant has to leave on the date written in the court order."),
                ("How much notice does a tenant get if the mortgage lender wants the home?",
                 "At least 4 months, under the rules that began in England on 1 May 2026. After that the lender or landlord can apply to a court."),
                ("Can the court refuse to evict the tenant?",
                 "Ground 2 is a 'must-grant' reason. If it is proved, the court must make a possession order. The tenant still does not have to leave until the date in that order."),
                ("Do I have to leave when the notice ends?",
                 "No. Only a court can order you to leave, and the order will give the date.")],
    },
    {
        "path": "redevelopment-eviction/",
        "grounds": ["6"],
        "short": "Major rebuilding work",
        "card": "The 4 months' notice a landlord must give to knock down or rebuild a home, and the first 6 months rule.",
        "title": "Eviction for redevelopment or demolition in England: notice",
        "desc": "Plain-English guide to eviction when a landlord needs to rebuild or knock down a home in England after 1 May 2026. 4 months' notice, the first 6 months rule, and a free date checker.",
        "h1": "Eviction for major rebuilding work in England",
        "lead": "A landlord in England who needs to rebuild or knock down a home can ask the tenant to leave, but only if the tenant cannot live there while the work is done. The landlord must give at least 4 months' notice, and usually cannot use this reason in the first 6 months of a tenancy.",
        "facts": [("Minimum notice", "4 months"),
                  ("The work", "The home needs to be redeveloped or demolished, and the tenant cannot live there while it happens"),
                  ("First 6 months", "Usually cannot be used, though the exact rules can vary"),
                  ("Type", "Must-grant: the court must order the tenant to leave if the landlord proves it")],
        "body": f"""
<h2>When a landlord can use this reason</h2>
<ul>
<li>The landlord must <b>need to redevelop or demolish</b> the home.</li>
<li>The tenant must be <b>unable to live there</b> while it is being demolished or redeveloped.</li>
<li>The notice must be for <b>at least 4 months</b>.</li>
<li><b>Usually it cannot be used in the first 6 months</b> of a tenancy. The government's guide says the exact requirements can vary.</li>
<li>It is a <b>"must-grant"</b> reason. If the landlord proves it, the court must order the tenant to leave.</li>
</ul>

<h2>Extra rule for social landlords</h2>
<ul>
<li>A <b>social landlord</b> may also need to <b>provide another home</b> for the tenant.</li>
<li>That home must be <b>affordable</b>, in an <b>appropriate location</b>, and big enough to house the tenant's household <b>without overcrowding</b>.</li>
<li>This does not apply if the landlord told the tenant <b>before the tenancy started</b> that they intended to use this reason.</li>
</ul>

<h2>A worked example</h2>
<div class="card">
<p style="margin:0">A landlord gives a Form 3A notice naming Ground 6 on <b>15 February 2027</b>. Four months later is <b>15 June 2027</b>, so the landlord cannot apply to court before that day.</p>
</div>

{AFTER}

<h2>If you are a tenant</h2>
<ul>
<li><b>Ask what the work is.</b> This reason is for rebuilding or knocking down a home that the tenant cannot live in while the work is done.</li>
<li><b>Check how long you have lived there.</b> Usually this reason cannot be used in the first 6 months of a tenancy.</li>
<li><b>Check the dates</b> with the checker above. The notice must be for at least 4 months.</li>
<li><b>You do not have to move out when the notice ends.</b> The landlord needs a court order.</li>
<li><b>Get free advice</b> from {ADVICE} before you agree to leave or sign anything.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b><a href="../how-to-give-form-3a-notice/">Use Form 3A</a></b>, name Ground 6, and give at least 4 months.</li>
<li><b>Be ready to show the work is needed</b> and that the tenant cannot stay while it is done. Keep plans, quotes and any permissions.</li>
<li><b>Check the first 6 months rule</b> for your kind of tenancy before giving notice.</li>
{DEPOSIT}
</ul>
""",
        "faq": [("Can my landlord evict me to rebuild or knock down the home?",
                 "Yes, using Ground 6, if the landlord needs to redevelop or demolish the home and the tenant cannot live there while the work is done. The landlord must give at least 4 months' notice and then get a court order."),
                ("How much notice does a landlord have to give for redevelopment?",
                 "At least 4 months, on Form 3A, using Ground 6. This applies to notices given in England on or after 1 May 2026."),
                ("Can a landlord use this reason at the start of a tenancy?",
                 "Usually not in the first 6 months of the tenancy, though the government's guide says the exact requirements can vary."),
                ("Does the landlord have to find me somewhere else to live?",
                 "A social landlord may need to provide another home that is affordable, in an appropriate location and not overcrowded. This does not apply if they told the tenant before the tenancy started that they intended to use this reason. The government's guide only mentions this for social landlords."),
                ("Do I have to leave when the notice ends?",
                 "No. If you stay, the landlord has to apply to a court for a possession order. Only a court can order you to leave.")],
    },
]

# ---------- Topic guides: renting questions that are not about one eviction reason ----------
# Same rule as above: every fact was read on GOV.UK on the CHECKED date. Leave out anything GOV.UK does not say.
SRC_OLD_T = "https://www.gov.uk/guidance/notices-of-possession-served-before-1-may-2026-a-guide-for-tenants-who-are-renting-from-a-private-landlord"
SRC_OLD_L = "https://www.gov.uk/guidance/giving-notice-of-possession-to-tenants-before-1-may-2026"
SRC_PETS = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/if-a-tenant-wants-a-pet-to-live-with-them"
SRC_ADVANCE = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/rent-in-advance-and-deposits"
SRC_BIDDING = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/rental-bidding"

SRC_REGISTER = "https://www.gov.uk/guidance/register-your-rental-property-service-guidance-for-landlords"
SRC_LEAVE = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/if-your-tenant-wants-to-leave"
SRC_BEFORE = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/if-the-tenancy-started-before-1-may-2026"
SRC_ENDING = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/ending-a-tenancy"
SRC_T_RENT = "https://www.gov.uk/assured-periodic-tenancies-tenants/rent-increases"
SRC_MR = "https://www.gov.uk/guidance/apply-for-an-open-market-rent-determination"
SRC_L_RENT = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/rent-increases"
SRC_FORMS = "https://www.gov.uk/guidance/assured-tenancy-forms#form-4a"
SRC_FORMS_PAGE = "https://www.gov.uk/guidance/assured-tenancy-forms"
SRC_REPOSSESS = "https://www.gov.uk/guidance/repossessing-your-privately-rented-property-after-1-may-2026"
SRC_HELP_FEES = "https://www.gov.uk/get-help-with-court-fees"
SRC_REGISTER_NEWS ="https://www.gov.uk/government/news/stronger-protections-and-greater-confidence-for-renters"
# Read on 1 December 2026 for the guide "Unpaid rent: steps for landlords".
SRC_UC_LANDLORDS = "https://www.gov.uk/government/publications/universal-credit-and-landlords/universal-credit-and-rented-housing-guide-for-landlords"  # shown as updated 10 June 2026
SRC_UC_APPLY = "https://directpayment.universal-credit.service.gov.uk/"  # the address GOV.UK gives for "Apply for a Direct Rent Payment"
SRC_BREATHING = "https://www.gov.uk/government/publications/debt-respite-scheme-breathing-space-guidance/debt-respite-scheme-breathing-space-guidance-for-creditors"  # shown as updated 9 June 2023
SRC_PR_ARREARS = "https://www.gov.uk/private-renting/rent-arrears"
SRC_N215 = "https://www.gov.uk/government/publications/form-n215-certificate-of-service"  # shown as last updated 24 July 2026
SRC_ORDERS = "https://www.gov.uk/evicting-tenants/possession-hearings-and-orders"  # changed 20 October 2026
SRC_ORDER_BROKEN = "https://www.gov.uk/evicting-tenants/if-tenants-do-not-follow-a-possession-order"  # changed 20 November 2026
SRC_TENANT_NOTICES = "https://www.gov.uk/guidance/notices-of-possession-served-from-1-may-2026-a-guide-for-tenants-who-are-renting-from-a-private-landlord"  # published 7 April 2026
SRC_WRITTEN_INFO = "https://www.gov.uk/guidance/tenancy-agreements-written-information-for-your-tenant"  # published 1 May 2026
SRC_WI_PDF = "https://assets.publishing.service.gov.uk/media/69f21946b0c3a4023e5d6e75/Written_information_that_must_be_given_to_tenants-_landlord_guidance.pdf"  # 10 pages, file dated 29 April 2026
SRC_INFO_SHEET = "https://www.gov.uk/government/publications/the-renters-rights-act-information-sheet-2026"  # last updated 8 June 2026
SRC_INFO_SHEET_FORMATS = "https://www.gov.uk/guidance/the-renters-rights-act-information-sheet-2026-alternative-formats"  # last updated 8 June 2026, read 4 Dec 2026
SRC_GUIDE_WRITTEN = "https://www.gov.uk/assured-tenancy-agreements-a-guide-for-landlords/written-information-you-need-to-give-to-your-tenant"  # read 4 Dec 2026
SRC_TFA_S2 = "https://www.legislation.gov.uk/ukpga/2019/4/schedule/2"  # no known outstanding effects, read 1 December 2026
SRC_TFA_TENANTS = "https://www.gov.uk/guidance/tenant-fees-act-2019-guidance-for-tenants"  # last updated 12 November 2026
SRC_REPAIRS = "https://www.gov.uk/private-renting/repairs"  # changed 20 October 2026
SRC_RIGHTS = "https://www.gov.uk/private-renting/your-rights-and-responsibilities"  # changed 20 October 2026
SRC_AWAAB_PRS = "https://www.gov.uk/government/consultations/extending-awaabs-law-to-private-rented-tenancies-and-to-licences/extending-awaabs-law-to-private-rented-tenancies-and-to-licences"  # published 9 October 2026, open to 18 December 2026
SRC_ELEC = "https://www.gov.uk/government/publications/electrical-safety-standards-in-the-private-and-social-rented-sectors-guidance/electrical-safety-standards-in-the-private-and-social-rented-sectors-guidance"  # updated 30 November 2026
SRC_SAFETY = "https://www.gov.uk/private-renting/your-landlords-safety-responsibilities"  # changed 20 October 2026
SRC_MEES = "https://www.gov.uk/guidance/domestic-private-rented-property-minimum-energy-efficiency-standard-landlord-guidance"  # last updated 5 May 2026
SRC_EPC = "https://www.gov.uk/selling-a-home/energy-performance-certificates"  # moved from /buy-sell-your-home/; read again at the new address 1 December 2026
SRC_EPC_FIND = "https://www.gov.uk/find-energy-certificate"
SRC_PRS_2030 = "https://www.gov.uk/government/consultations/improving-the-energy-performance-of-privately-rented-homes-2025-update"  # government response published 21 January 2026
SRC_PRS_2030_PDF = "https://assets.publishing.service.gov.uk/media/69722b193f2908a349040547/prs-homes-energy-performance-government-response.pdf"  # DESNZ, 2026
SRC_DEP_L = "https://www.gov.uk/deposit-protection-schemes-and-landlords"  # no date shown, read 1 December 2026
SRC_DEP_L_DISP = "https://www.gov.uk/deposit-protection-schemes-and-landlords/disputes"  # no date shown, read 1 December 2026
SRC_DEP_T_DISP = "https://www.gov.uk/tenancy-deposit-protection/disputes-and-problems"  # no date shown, read 1 December 2026
SRC_TFA_ENF = "https://www.gov.uk/government/publications/tenant-fees-act-amended-by-the-renters-rights-act-2025/tenant-fees-act-2019-statutory-guidance-for-enforcement-authorities"  # updated 12 November 2026
SRC_DAMP = "https://www.gov.uk/government/publications/damp-and-mould-understanding-and-addressing-the-health-risks-for-rented-housing-providers/understanding-and-addressing-the-health-risks-of-damp-and-mould-in-the-home--2"  # updated 1 April 2026
SRC_RTR_GUIDE = "https://www.gov.uk/government/publications/landlords-guide-to-right-to-rent-checks/landlords-guide-to-right-to-rent-checks-1-october-2026-accessible"  # applies to checks on or after 1 October 2026
SRC_RTR = "https://www.gov.uk/check-tenant-right-to-rent-documents"  # no date shown, read 1 December 2026
SRC_RTR_HOW = "https://www.gov.uk/check-tenant-right-to-rent-documents/how-to-check"
SRC_RTR_FURTHER = "https://www.gov.uk/check-tenant-right-to-rent-documents/further-checks"
SRC_UC_LL = "https://www.gov.uk/government/publications/universal-credit-and-landlords/universal-credit-and-rented-housing-guide-for-landlords"  # updated 10 June 2026, read 1 December 2026
SRC_UC_APA = "https://www.gov.uk/government/publications/universal-credit-alternative-payment-arrangements/alternative-payment-arrangements"  # updated 3 December 2025, read 1 December 2026
SRC_UC_DRP = "https://directpayment.universal-credit.service.gov.uk/"  # the Apply for a Direct Rent Payment service, as linked from the guide
SRC_DHS_POLICY = "https://www.gov.uk/government/consultations/consultation-on-a-reformed-decent-homes-standard-for-social-and-privately-rented-homes/outcome/the-new-decent-homes-standard-policy-statement"  # 28 January 2026, read 1 December 2026
SRC_DHS_RESPONSE = "https://www.gov.uk/government/consultations/consultation-on-a-reformed-decent-homes-standard-for-social-and-privately-rented-homes/outcome/consultation-on-a-reformed-decent-homes-standard-for-social-and-privately-rented-homes-government-response"  # 28 January 2026
SRC_ALARMS = "https://www.gov.uk/government/publications/smoke-and-carbon-monoxide-alarms-explanatory-booklet-for-landlords/the-smoke-and-carbon-monoxide-alarm-england-regulations-2015-qa-booklet-for-the-private-rented-sector-landlords-and-tenants"  # updated 29 July 2022, read 1 December 2026
SRC_HMO = "https://www.gov.uk/find-licences/house-in-multiple-occupation-licence"  # moved from /house-in-multiple-occupation-licence; read again at the new address 1 December 2026
SRC_HMO_GUIDE = "https://www.gov.uk/government/publications/houses-in-multiple-occupation-and-residential-property-licensing-reform-guidance-for-local-housing-authorities"  # last updated 9 October 2019
SRC_HMO_PDF = "https://assets.publishing.service.gov.uk/media/5f7f254ad3bf7f01936c0bb3/HMOs_and_residential_property_licensing_reforms_guidance.pdf"  # read in full through the read-official-pdf workflow, 1 December 2026
SRC_RRA_GUIDE = "https://www.gov.uk/government/publications/guide-to-the-renters-rights-act/guide-to-the-renters-rights-act"  # published 6 November 2025, read 1 December 2026
SRC_RRA_ROADMAP = "https://www.gov.uk/government/publications/renters-rights-act-2025-implementation-roadmap/implementing-the-renters-rights-act-2025-our-roadmap-for-reforming-the-private-rented-sector"  # published 13 November 2025
SRC_HHSRS_LL = "https://www.gov.uk/government/publications/housing-health-and-safety-rating-system-hhsrs-landlord-and-agent-guide/landlord-and-agent-guide-to-the-housing-health-and-safety-rating-system-hhsrs"  # published 23 June 2026, updated 16 September 2026, read 2 December 2026
SRC_HSE_LEG = "https://www.hse.gov.uk/legionnaires/legionella-landlords-responsibilities.htm"  # HSE, updated 30 September 2024, read 2 December 2026
SRC_HSE_LEG_FAQ = "https://www.hse.gov.uk/Legionnaires/faqs.htm"  # HSE FAQs, no date shown, read 2 December 2026
SRC_FIRE_LEAFLET = "https://www.gov.uk/government/publications/fire-safety-in-shared-or-rented-accommodation/fire-safety-in-shared-or-rented-accommodation-accessible"  # Home Office, updated 25 May 2022, read 2 December 2026
SRC_FSR_OVERVIEW = "https://www.gov.uk/government/publications/fire-safety-england-regulations-2022/fact-sheet-overview"  # updated 24 July 2023, read 2 December 2026
SRC_FSR_DOORS = "https://www.gov.uk/government/publications/fire-safety-england-regulations-2022/fact-sheet-fire-doors-regulation-10"  # updated 24 July 2023, read 2 December 2026
SRC_CT_WHO = "https://www.gov.uk/council-tax/who-has-to-pay"  # read 2 December 2026
SRC_CT_EMPTY = "https://www.gov.uk/council-tax/second-homes-and-empty-properties"  # read 2 December 2026
SRC_CT_STUDENTS = "https://www.gov.uk/council-tax/discounts-for-full-time-students"  # read 2 December 2026
SRC_LL_REPAIRS = "https://www.gov.uk/renting-out-a-property/making-repairs"  # read 2 December 2026
SRC_PR_RIGHTS = "https://www.gov.uk/private-renting/your-rights-and-responsibilities"  # read 2 December 2026
SRC_PR_REPAIRS = "https://www.gov.uk/private-renting/repairs"  # read 2 December 2026
SRC_LL_HARASS = "https://www.gov.uk/evicting-tenants/harassment-and-illegal-evictions"  # read 2 December 2026
SRC_TN_HARASS = "https://www.gov.uk/private-renting-evictions/harassment-and-illegal-evictions"  # read 2 December 2026
SRC_ROOM = "https://www.gov.uk/rent-room-in-your-home"  # read 2 December 2026
SRC_ROOM_SCHEME = "https://www.gov.uk/rent-room-in-your-home/the-rent-a-room-scheme"  # read 2 December 2026
SRC_ROOM_TYPE = "https://www.gov.uk/rent-room-in-your-home/your-lodgers-tenancy-type"  # read 2 December 2026
SRC_ROOM_TAX = "https://www.gov.uk/rent-room-in-your-home/rent-bills-and-tax"  # read 2 December 2026
SRC_ROOM_END = "https://www.gov.uk/rent-room-in-your-home/ending-a-letting"  # read 2 December 2026
SRC_FEES = "https://www.gov.uk/guidance/fees-you-can-charge-as-part-of-a-tenancy"  # read 2 December 2026 (last updated 12 November 2026)
SRC_SEL_LIC = "https://www.gov.uk/government/publications/selective-licensing-in-the-private-rented-sector-a-guide-for-local-authorities/selective-licensing-in-the-private-rented-sector-a-guide-for-local-authorities"  # read 2 December 2026 (updated 16 December 2024)
SRC_CIVPEN = "https://www.gov.uk/government/publications/civil-penalties-under-the-renters-rights-act-2025-and-other-housing-legislation/civil-penalties-under-the-renters-rights-act-2025-and-other-housing-legislation"  # read 2 December 2026 (published 13 November 2025)
SRC_BANNING = "https://www.gov.uk/government/publications/banning-order-offences-under-the-housing-and-planning-act-2016/banning-order-offences-under-the-housing-and-planning-act-2016"  # read 2 December 2026 (published 13 November 2025)
SRC_EV_STD = "https://www.gov.uk/evicting-tenants/standard-possession-orders"  # read 2 December 2026
SRC_EV_HEAR = "https://www.gov.uk/evicting-tenants/possession-hearings-and-orders"  # read 2 December 2026
SRC_EV_WARRANT = "https://www.gov.uk/evicting-tenants/if-tenants-do-not-follow-a-possession-order"  # read 2 December 2026
SRC_EV_NOTICE = "https://www.gov.uk/evicting-tenants/giving-notice-to-evict-tenants"  # read 2 December 2026
SRC_EV_ACCEL = "https://www.gov.uk/evicting-tenants/accelerated-possession-orders"  # read 2 December 2026
SRC_OVC_DEF = "https://www.legislation.gov.uk/ukpga/1985/68/part/X/crossheading/definition-of-overcrowding"  # read 2 December 2026
SRC_OVC_PART = "https://www.legislation.gov.uk/ukpga/1985/68/part/X"  # read 2 December 2026
SRC_AG_REDRESS = "https://www.gov.uk/government/publications/lettings-agents-and-property-managers-redress-schemes/lettings-agents-and-property-managers-which-government-approved-redress-scheme-do-you-belong-to"  # read 2 December 2026 (updated 2 August 2018)
SRC_AG_CMP = "https://www.gov.uk/government/publications/mandatory-client-money-protection/mandatory-client-money-protection-enforcement-guidance-for-local-authorities"  # read 2 December 2026 (published 9 May 2019)
SRC_AG_CMP_REGS = "https://www.legislation.gov.uk/uksi/2019/386"  # read 2 December 2026 (revised text, no outstanding effects)
SRC_LTA87_48 = "https://www.legislation.gov.uk/ukpga/1987/31/section/48"  # read 2 December 2026 (up to date to 27 November 2026)
SRC_LTA87_47 = "https://www.legislation.gov.uk/ukpga/1987/31/section/47"  # read 2 December 2026
SRC_LTA87_46 = "https://www.legislation.gov.uk/ukpga/1987/31/section/46"  # read 2 December 2026
SRC_LTA85_1 = "https://www.legislation.gov.uk/ukpga/1985/70/section/1"  # read 2 December 2026 (up to date to 1 December 2026)
SRC_LTA85_3 = "https://www.legislation.gov.uk/ukpga/1985/70/section/3"  # read 2 December 2026
SRC_LTA85_4 = "https://www.legislation.gov.uk/ukpga/1985/70/section/4"  # read 2 December 2026
SRC_CRA_P2 = "https://www.legislation.gov.uk/ukpga/2015/15/part/2"  # read 2 December 2026 (up to date to 27 November 2026)
SRC_CRA_S2 = "https://www.legislation.gov.uk/ukpga/2015/15/schedule/2"  # read 2 December 2026 (up to date to 26 November 2026)
SRC_CMA_HOUSING = "https://www.gov.uk/government/publications/update-on-cmas-work-in-the-housing-sector/update-on-work-in-the-housing-sector"  # read 2 December 2026 (published 25 August 2023)
SRC_CMA31 = "https://assets.publishing.service.gov.uk/media/5ed1201286650c76a4ca4399/Guidance_for_lettings_professionals_on_consumer_protection_law_0520_.pdf"  # read 2 December 2026 (dated 13 June 2014)
SRC_HA88_17 = "https://www.legislation.gov.uk/ukpga/1988/50/section/17"  # read 2 December 2026 (up to date to 30 November 2026)
SRC_HA88_15 = "https://www.legislation.gov.uk/ukpga/1988/50/section/15"  # read 2 December 2026 (up to date to 18 November 2026)
SRC_MCOL = "https://www.gov.uk/make-court-claim-for-money"  # read 2 December 2026 (all parts named below)
SRC_MCOL_FEES = "https://www.gov.uk/make-court-claim-for-money/fees"  # read 2 December 2026
SRC_MCOL_INT = "https://www.gov.uk/make-court-claim-for-money/interest"  # read 2 December 2026
SRC_MCOL_AFTER = "https://www.gov.uk/make-court-claim-for-money/after-you-make-your-claim"  # read 2 December 2026
SRC_MCOL_ENF = "https://www.gov.uk/make-court-claim-for-money/enforce-a-judgment"  # read 2 December 2026
SRC_LET_DISPUTES = "https://www.gov.uk/renting-out-a-property/settling-disputes"  # read 2 December 2026
SRC_ICO_RE = "https://ico.org.uk/for-organisations/data-protection-fee/paying-a-data-protection-fee-what-do-you-need-to-know/real-estate-sector/"  # read 2 December 2026
SRC_ICO_FEE = "https://ico.org.uk/for-organisations/data-protection-fee/"  # read 2 December 2026
SRC_ICO_SMALL = "https://ico.org.uk/for-organisations/advice-for-small-organisations/getting-started-with-gdpr/data-protection-fee-what-you-need-to-do/"  # read 2 December 2026
SRC_ICO_FAQ = "https://ico.org.uk/dpfee-faq"  # read 2 December 2026
SRC_EQA_S20 = "https://www.legislation.gov.uk/ukpga/2010/15/section/20"  # read 2 December 2026 (up to date to 27 November 2026)
SRC_EQA_SCH4 = "https://www.legislation.gov.uk/ukpga/2010/15/schedule/4"  # read 2 December 2026 (up to date to 27 November 2026)
SRC_EQA_S190 = "https://www.legislation.gov.uk/ukpga/2010/15/section/190"  # read 2 December 2026 (up to date to 10 November 2026)
SRC_FFHH = "https://www.gov.uk/government/publications/homes-fitness-for-human-habitation-act-2018/guide-for-landlords-homes-fitness-for-human-habitation-act-2018"  # read 2 December 2026 (published 6 March 2019, applies to England)
SRC_HSE_GAS_FAQ = "https://www.hse.gov.uk/gas/domestic/faqlandlord.htm"  # HSE, read 2 December 2026
SRC_HSE_GAS_TENANTS = "https://www.hse.gov.uk/gas/landlords/dealing.htm"  # HSE, read 2 December 2026
SRC_GAS_REG_36 = "https://www.legislation.gov.uk/uksi/1998/2451/regulation/36"  # as amended in 2018, read 2 December 2026
SRC_PEA_1 = "https://www.legislation.gov.uk/ukpga/1977/43/section/1"  # Protection from Eviction Act 1977, section 1, read 2 December 2026
SRC_HA88_5 = "https://www.legislation.gov.uk/ukpga/1988/50/section/5"  # Housing Act 1988, section 5, read 2 December 2026
SRC_HPA16_P3 = "https://www.legislation.gov.uk/ukpga/2016/22/part/3"  # Housing and Planning Act 2016, Part 3 (omitted), read 2 December 2026
SRC_HPA16_57 = "https://www.legislation.gov.uk/ukpga/2016/22/section/57/enacted"  # as first passed, read 2 December 2026
SRC_RRA_59 = "https://www.legislation.gov.uk/ukpga/2025/26/section/59"  # Renters' Rights Act 2025, section 59, read 2 December 2026
SRC_TIG_12 = "https://www.legislation.gov.uk/ukpga/1977/32/section/12"  # read 2 December 2026
SRC_TIG_SCH1 = "https://www.legislation.gov.uk/ukpga/1977/32/schedule/1"  # read 2 December 2026
SRC_TIG_13 = "https://www.legislation.gov.uk/ukpga/1977/32/section/13"  # read 2 December 2026
SRC_SAFE_HOME = "https://www.gov.uk/government/publications/how-to-rent-a-safe-home/how-to-rent-a-safe-home"  # read 2 December 2026 in the owner's browser (page says: Updated 10 December 2020, applies to England)
SRC_PESTS_ACT = "https://www.legislation.gov.uk/ukpga/Geo6/12-13-14/55/part/I"  # Prevention of Damage by Pests Act 1949, Part I (sections 2 to 5), read 2 December 2026 in the owner's browser
SRC_REPORT_PEST = "https://www.gov.uk/report-pest-problem"  # read 2 December 2026 in the owner's browser
SRC_BREATHING_CRED = "https://www.gov.uk/government/publications/debt-respite-scheme-breathing-space-guidance/debt-respite-scheme-breathing-space-guidance-for-creditors"  # read 2 December 2026 in the owner's browser (page says: Updated 9 June 2023)

# Landlord register: the 9 regions and their 3-month sign-up windows, read from the GOV.UK guidance
# (table "region registration periods") on the CHECKED date. Each row: region, first day, last day.
LR_REGIONS = [
    ("West Midlands", "2026-12-15", "2027-03-14"),
    ("East of England", "2027-01-15", "2027-04-14"),
    ("East Midlands", "2027-02-15", "2027-05-14"),
    ("South East", "2027-03-15", "2027-06-14"),
    ("Yorkshire and Humberside", "2027-04-15", "2027-07-14"),
    ("North West", "2027-05-15", "2027-08-14"),
    ("North East", "2027-06-15", "2027-09-14"),
    ("London", "2027-07-15", "2027-10-14"),
    ("South West", "2027-08-15", "2027-11-14"),
]
_MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def _long(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {_MONTHS[int(m) - 1]} {y}"


LR_ROWS = "\n".join(f"<tr><td>{e(n)}</td><td>{_long(a)}</td><td>{_long(b)}</td></tr>" for n, a, b in LR_REGIONS)
LR_JS = "var LR_REGIONS=" + json.dumps(LR_REGIONS, separators=(",", ":")) + ";\n"

TOPICS = [
    {
        "path": "challenge-rent-increase/",
        "short": "Challenging a rent increase",
        "card": "How a tenant can ask a tribunal to decide the rent, the deadline, the £47 fee, and a checker that shows your last day to apply.",
        "title": "How to challenge a rent increase in England: deadline and fee",
        "desc": "A private tenant in England can ask the First-tier Tribunal to decide a rent increase. The tribunal must get the application before the new rent starts. Check your last day, free.",
        "h1": "How to challenge a rent increase in England",
        "lead": "If you rent privately in England and think a rent increase is above the going rate, or that the notice is wrong, you can ask the First-tier Tribunal to decide. The tribunal must get your application before the day the new rent is due to start. This checker shows your last day.",
        "facts": [("Deadline", "Before the start date on the notice"),
                  ("Fee", "£47, with help if you are on a low income"),
                  ("How to apply", "Form MR1: online, by email or by post"),
                  ("The most you can be made to pay", "The rent the landlord first proposed")],
        "tool": """
<h2>Find your last day to apply</h2>
<div class="card">
<label for="crstart">Date the new rent is due to start
<span class="hint">On Form 4A this is the answer to question 4.6.</span></label>
<input type="date" id="crstart">
<label for="crgiven">Date you were given the notice (optional)
<span class="hint">Add this to check that the notice gave you enough time.</span></label>
<input type="date" id="crgiven">
<button id="crgo" type="button">Check my dates</button>
</div>
<div id="crout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function warn(t,x){$('crout').innerHTML='<div class="result warn"><div class="big">'+t+'</div>'+(x||'')+'</div>';}
$('crgo').addEventListener('click',function(){
  var out=$('crout'),start=parseDay($('crstart').value),given=parseDay($('crgiven').value),now=parseDay(today());
  if(!start){warn('Please enter the date the new rent is due to start.');return;}
  if(given&&given>=start){warn('The notice date is on or after the start date.','Please check the two dates.');return;}
  var old=given&&given<parseDay('2026-05-01');
  var last=addDays(start,-1),left=Math.round((last-now)/86400000),cls='result',h;
  if(left<0){
    cls='result bad';
    h='<div class="big">The time to apply looks to have passed</div>The tribunal had to get your application before <b>'+nice(start)+'</b>. Get free advice straight away if you still want to challenge the rent.';
  }else{
    h='<div class="big">Last day: '+nice(last)+'</div>The tribunal must <b>get</b> your application before '+nice(start)+', the day the new rent is due to start. '
      +(left===0?'<b>That means today.</b>':(left===1?'<b>That is tomorrow.</b>':'That is <b>'+left+' days</b> from today.'))
      +' Apply in time even if you are still collecting your evidence.';
    if(left<=7)cls='result warn';
  }
  var li=[];
  if(given){
    var need=old?addMonths(given,1):addMonths(given,2);
    if(old){
      li.push('Your notice was given before 1 May 2026, so the older rules apply to it: the notice had to give at least <b>1 month</b>, and there is <b>no fee</b> to apply.');
      if(start<need)li.push('<b>The notice looks too short.</b> One month from the day it was given is '+nice(need)+'. You can ask the tribunal to look at this as well.');
    }else{
      if(start<need){li.push('<b>The notice looks too short.</b> It must be given at least 2 months before the new rent starts, and 2 months from the day it was given is '+nice(need)+'. You can ask the tribunal to look at this as well as the amount.');if(cls==='result')cls='result warn';}
      else li.push('The notice gave at least 2 months: 2 months from the day it was given is '+nice(need)+'.');
      if(left>=0)li.push('The fee to apply is <b>£47</b>. You may get help with it if you are on a low income.');
    }
  }else if(left>=0)li.push('The fee to apply is <b>£47</b> for a notice given on or after 1 May 2026. You may get help with it if you are on a low income.');
  if(left>=0)li.push('Tell your landlord you have applied, or they may assume you agree to the new rent.');
  out.innerHTML='<div class="'+cls+'">'+h+(li.length?'<ul><li>'+li.join('</li><li>')+'</li></ul>':'')+'<p style="margin:10px 0 0">This checks dates only. If you send the form by post, allow extra days for it to arrive.</p></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>When you can challenge a rent increase</h2>
<p>A private landlord in England has to propose a new rent on <b>Form 4A</b> ("Landlord's notice proposing a new rent"). The form itself says a tenant can send the rent to the tribunal for two kinds of reason:</p>
<ul>
<li><b>The new rent is higher than the market rate.</b> GOV.UK calls this the "open market rent": the rent the landlord would expect to get if they let the home again on the open market.</li>
<li><b>There is another problem with the notice</b>, for example it was not given at least 2 months before the new rent starts.</li>
</ul>
<p>The notes on Form 4A list the timing rules a notice has to meet:</p>
<ul>
<li>it must be given <b>at least 2 months</b> before the new rent can start</li>
<li>the first increase cannot start until <b>52 weeks</b> after the tenancy began</li>
<li>in most cases, a later increase must be <b>at least 52 weeks</b> after the one before</li>
<li>the new rent must start at the <b>beginning of a rent period</b></li>
</ul>
<p>To check the timing of a notice, use the <a href="../rent-increase-checker/">rent increase checker</a>.</p>

<h2>Your choices before the new rent starts</h2>
<p>If you take no action, the new rent starts on the date in the notice. Form 4A says that if you do not accept it, you must act <b>before that date</b>. You can:</p>
<ul>
<li><b>Agree something different with your landlord, in writing.</b> The form says the two of you can agree to change the increase or to delay it.</li>
<li><b>Ask the First-tier Tribunal to decide.</b> This is an independent tribunal that deals with housing disputes.</li>
</ul>

<h2>The deadline</h2>
<ul>
<li>The tribunal must <b>receive</b> your application <b>before the start date</b> of the new rent given in the notice.</li>
<li>GOV.UK says to apply by then <b>even if you are still collecting your evidence</b>.</li>
</ul>

<h2>How to apply</h2>
<ul>
<li>Use <b>Form MR1</b>, "Apply for an open market rent determination". You can <a href="{SRC_MR}" rel="noopener">apply online, by email or by post on GOV.UK</a>.</li>
<li>It costs <b>£47</b>. There is no fee if your notice is dated before 1 May 2026, or if you live in a social rented home.</li>
<li>You may be able to <a href="{SRC_HELP_FEES}" rel="noopener">get help with the fee</a> if you have little or no savings and get certain benefits or are on a low income.</li>
<li>You will need a <b>copy of your tenancy agreement</b> (or a good reason why you do not have one), your <b>landlord's name, address and contact details</b>, and a <b>copy of the landlord's notice</b>.</li>
<li>If you <b>only</b> want to challenge whether the notice is legally valid, and not the amount, GOV.UK says you must use the paper MR1 form.</li>
<li>If you apply online, the tribunal sends your landlord a copy. If you apply by email or post, you should send a copy to your landlord or their agent yourself.</li>
<li><b>Tell your landlord you have applied.</b> Form 4A warns that they may otherwise assume you agree to the new rent.</li>
</ul>

<h2>Evidence that helps</h2>
<ul>
<li>A <b>recent photo of each room</b>, and any floor plans.</li>
<li><b>Rents for similar homes nearby.</b> GOV.UK says evidence from lettings that were actually agreed is stronger.</li>
<li><b>The condition of your home.</b> Form 4A says the tribunal can take this into account when deciding the rent.</li>
</ul>

<h2>What happens after you apply</h2>
<ul>
<li>Your landlord has <b>28 days</b> to reply if they want to, on a form called MR2. They must send you a copy.</li>
<li>You can answer their reply on a form called MR3. The MR1 form gives you <b>14 days</b> for this.</li>
<li>The tribunal decides whether it needs to inspect the home or hold a hearing. <b>The decision is often made on the documents alone.</b></li>
<li>A hearing, if there is one, can be in person or online.</li>
</ul>

<h2>What the tribunal can decide</h2>
<ul>
<li>Its job is to decide what the <b>open market rent</b> for your home should be.</li>
<li>Form 4A says the amount it decides <b>might be higher or lower</b> than the rent your landlord proposed, but you <b>will not have to pay more than the rent the landlord first proposed</b>.</li>
<li>If the tribunal decides the <b>notice is not valid</b>, it does not set a rent, and you do not need to pay the proposed new rent.</li>
</ul>

<h2>What you pay while you wait, and when a new rent starts</h2>
<ul>
<li>Form 4A says you <b>do not have to pay the new amount until the tribunal has made its decision</b>. Your current rent is still due as normal.</li>
<li>GOV.UK says the tribunal usually decides the new rent is payable <b>from the start date in the landlord's notice</b>, if that date is after the tribunal's decision.</li>
<li>If the decision comes <b>after</b> that date, GOV.UK says any new rent will usually start from the <b>next payment date after the decision</b>.</li>
<li><b>If paying from the proposed date would cause you hardship</b>, you can ask for the payment date to be put back. You must give full details of your money situation in the application and explain why.</li>
</ul>

<h2>Changing your mind, and appeals</h2>
<ul>
<li>You can <b>withdraw</b> your application before the rent is set, but the tribunal has to agree.</li>
<li>If you do not agree with the decision, you can <b>apply for permission to appeal</b>. You must give your reasons.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>Use Form 4A and give at least 2 months.</b> A notice that breaks the timing rules can be challenged for that alone. See <a href="../how-to-increase-rent-form-4a/">how to put the rent up with Form 4A, step by step</a>.</li>
<li><b>You have 28 days to reply</b> to a tenant's application, on form MR2. You must copy in the tenant and the tribunal. See <a href="../rent-tribunal-landlord-evidence/">the landlord's side of the tribunal</a>.</li>
<li><b>Bring evidence of rents for similar homes nearby.</b> Lettings that were actually agreed carry more weight.</li>
<li><b>The tenant will not be made to pay more than you first proposed</b>, even if the tribunal puts the market rent higher.</li>
<li><b>You and the tenant can still agree</b> in writing to change or delay the increase before the start date.</li>
</ul>

<h2>What the official pages do not say</h2>
<ul>
<li><b>How long a decision takes.</b></li>
<li><b>Exactly the same thing about the start date.</b> The MR1 form puts it more briefly than the GOV.UK guide: it says the tribunal usually decides the new rent is payable from the date in the notice, and that it can order a delay where paying from that date would cause undue hardship. If the date matters to you, fill in the hardship part of the form and get free advice from {ADVICE}.</li>
</ul>
""",
        "faq": [("How long do I have to challenge a rent increase?",
                 "The First-tier Tribunal must receive your application before the start date of the new rent given in the landlord's notice. On Form 4A that date is the answer to question 4.6. GOV.UK says to apply by then even if you are still collecting your evidence."),
                ("How much does it cost to challenge a rent increase?",
                 "The application costs £47. There is no fee if the notice is dated before 1 May 2026 or if you live in a social rented home. You may get help with the fee if you have little or no savings and get certain benefits or are on a low income."),
                ("Can the tribunal put my rent up by more than my landlord asked for?",
                 "Form 4A says the amount the tribunal decides might be higher or lower than the rent the landlord proposed, but you will not be required to pay more than the rent the landlord first proposed."),
                ("Do I have to pay the higher rent while the tribunal decides?",
                 "Form 4A says you do not have to pay the new rent amount until the tribunal has made its decision. Your current rent is still due as normal."),
                ("What form do I use to challenge a rent increase?",
                 "Form MR1, 'Apply for an open market rent determination'. You can apply online, by email or by post. If you only want to challenge whether the notice is legally valid, GOV.UK says you must use the paper MR1 form."),
                ("What happens if I do nothing about a rent increase notice?",
                 "The new rent starts on the date given in the notice. To stop that, you must either agree something different with your landlord in writing, or make sure the tribunal receives your application, before that date.")],
        "sources": [(SRC_MR, "Apply for an open market rent determination (with Form MR1)"),
                    (SRC_FORMS, "Form 4A: Landlord's notice proposing a new rent"),
                    (SRC_T_RENT, "Rent increases: a guide for tenants"),
                    (SRC_L_RENT, "Rent increases: a guide for landlords")],
    },
    {
        "path": "how-to-increase-rent-form-4a/",
        "short": "Putting the rent up (for landlords)",
        "card": "Step by step for landlords: the timing rules, how to fill in Form 4A question by question, how to give it, and a tool that finds the earliest start date.",
        "title": "How to increase rent in England with Form 4A: step by step",
        "desc": "A plain-English guide for private landlords in England to putting the rent up with Form 4A (section 13). Find the earliest start date, fill in each question and give the notice the right way.",
        "h1": "How to put the rent up with Form 4A: a step-by-step guide for landlords",
        "lead": "Since 1 May 2026 a private landlord in England has to follow one process every time the rent goes up: fill in Form 4A and give it to the tenant at least 2 months before the new rent starts. This guide goes through it step by step, and the tool finds the earliest date you can put on the form.",
        "facts": [("The form", "Form 4A, Landlord's notice proposing a new rent"),
                  ("Notice", "At least 2 months before the new rent starts"),
                  ("How often", "Once a year, and not in the first year"),
                  ("Start date", "The beginning of a rent period")],
        "tool": """
<h2>Find the earliest start date for the new rent</h2>
<div class="card">
<label for="hrstart">Date the tenancy began
<span class="hint">Question 4.2 on the form.</span></label>
<input type="date" id="hrstart">
<label for="hrlast">Date the rent last went up (optional)
<span class="hint">Question 4.3 on the form. The day the last increase started, even if that was before 1 May 2026. Leave empty if it has never gone up.</span></label>
<input type="date" id="hrlast">
<label for="hrnotice">Date the tenant will get the notice
<span class="hint">Today's date is filled in for you. If you post it, allow extra days for it to arrive.</span></label>
<input type="date" id="hrnotice">
<label for="hrfreq">How often rent is due</label>
<select id="hrfreq">
<option value="m">Every month</option>
<option value="7">Every week</option>
<option value="14">Every 2 weeks</option>
<option value="28">Every 4 weeks</option>
</select>
<label for="hrday">A day a rent period begins (optional)
<span class="hint">Usually a day rent is due, for example the last one. If you leave this empty, the tool counts rent periods from the day the tenancy began.</span></label>
<input type="date" id="hrday">
<button id="hrgo" type="button">Find the earliest date</button>
</div>
<div id="hrout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('hrnotice').value=today();
function warn(t,x){$('hrout').innerHTML='<div class="result warn"><div class="big">'+t+'</div>'+(x||'')+'</div>';}
function periodStart(anchor,freq,min){
  if(freq==='m'){
    var k=(min.getUTCFullYear()-anchor.getUTCFullYear())*12+(min.getUTCMonth()-anchor.getUTCMonth());
    var c=addMonths(anchor,k);if(c<min)c=addMonths(anchor,k+1);return c;
  }
  var n=+freq,diff=Math.round((min-anchor)/86400000);
  return addDays(anchor,Math.ceil(diff/n)*n);
}
$('hrgo').addEventListener('click',function(){
  var out=$('hrout'),ts=parseDay($('hrstart').value),last=parseDay($('hrlast').value),n=parseDay($('hrnotice').value),day=parseDay($('hrday').value),freq=$('hrfreq').value;
  if(!ts||!n){warn('Please enter the date the tenancy began and the date the tenant will get the notice.');return;}
  if(n<ts){warn('The notice date is before the tenancy began.','Please check the two dates.');return;}
  if(last&&last<ts){warn('The last increase is before the tenancy began.','Please check the two dates.');return;}
  if(n<parseDay('2026-05-01')){warn('That notice date is before 1 May 2026','Different rules applied then. GOV.UK says a notice given on the old Form 4 before 1 May 2026 still applies as it was written. This tool covers notices given on or after 1 May 2026.');return;}
  var a=addMonths(n,2),b=addMonths(ts,12),c=last?addMonths(last,12):null;
  var earliest=later(a,b);if(c)earliest=later(earliest,c);
  var start=periodStart(day||ts,freq,earliest);
  var why=[];
  why.push('2 months after the tenant gets the notice: <b>'+nice(a)+'</b>');
  why.push('1 year after the tenancy began: <b>'+nice(b)+'</b>');
  if(c)why.push('1 year after the last increase started: <b>'+nice(c)+'</b>');
  var h='<div class="big">Earliest start date: '+nice(start)+'</div>By our count, this is the earliest date to put in <b>question 4.6</b> of Form 4A if the tenant gets the notice on '+nice(n)+'.';
  var li=[];
  if(start>earliest)li.push('The latest of those three is '+nice(earliest)+'. The new rent must start at the beginning of a rent period, so the date moves on to the next one: <b>'+nice(start)+'</b>.');
  else li.push('That day is also the beginning of a rent period.');
  if(!day)li.push('Rent periods were counted from the day the tenancy began. If your rent periods begin on a different day, add one in the last box.');
  li.push('A later date is fine, as long as it is also the first day of a rent period.');
  li.push('The official pages do not say how the 2 months is counted to the day. Leave a few days spare, and more if you post the notice.');
  if(c)li.push('The rent has gone up before, so read the note on <b>question 4.4</b> of the form as well. This tool does not check that rule.');
  li.push('If the tenant wants to challenge the rent, the tribunal must get their application before '+nice(start)+'.');
  out.innerHTML='<div class="result">'+h+'<p style="margin:10px 0 4px">The new rent cannot start until the latest of these:</p><ul><li>'+why.join('</li><li>')+'</li></ul><ul><li>'+li.join('</li><li>')+'</li></ul><p style="margin:10px 0 0">This counts a full year where the notes on Form 4A say 52 weeks. A full year is never the shorter of the two, so it is the careful date. It checks dates only.</p></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The rules in short</h2>
<ul>
<li><b>Once a year at most.</b> GOV.UK says you can only increase the rent once a year.</li>
<li><b>Not in the first year.</b> The notes on Form 4A say the first increase cannot start until 52 weeks after the tenancy began.</li>
<li><b>Always on Form 4A.</b> GOV.UK says you need to follow this process (it is called the section 13 process) <b>every time</b> you increase the rent, even if you have already agreed the increase with your tenants.</li>
<li><b>At least 2 months' notice.</b> The tenant must have the completed form at least 2 months before the new rent starts.</li>
<li><b>From the beginning of a rent period.</b> The form's own examples: the 20th of the month for a monthly tenancy that began on the 20th, or a Monday for a weekly tenancy that began on a Monday.</li>
</ul>
<p>Form 4A is for <b>private renting in England</b> only. The form says that for tenancies in the social rented sector you use Form 4 instead.</p>

<h2>Step 1: talk to your tenant first</h2>
<p>GOV.UK says you should first discuss any rent increase with your tenant, to make sure it is suitable for both of you. You still have to send Form 4A afterwards, even if you both agree. What to put in a letter before and with the form: <a href="../rent-increase-letter-to-tenant/">rent increase letter to a tenant</a>.</p>

<h2>Step 2: choose a rent you can back up</h2>
<ul>
<li>A tenant who thinks the new rent is too high can ask the First-tier Tribunal to decide. The test it uses is the <b>open market rent</b>: GOV.UK describes this as the rent you would expect to get if you let the home again on the open market.</li>
<li>Keep a note of <b>rents for similar homes nearby</b>. The tribunal's guidance says evidence from lettings that were actually agreed is stronger.</li>
<li>Form 4A tells the tenant that the tribunal's figure might be higher or lower than yours, but that they <b>will not have to pay more than the rent you first proposed</b>.</li>
</ul>

<h2>Step 3: work out the start date</h2>
<p>Use the tool at the top of this page. The date you put on the form has to pass every one of these tests:</p>
<ul>
<li>at least <b>2 months</b> after the tenant gets the notice</li>
<li>at least <b>52 weeks</b> after the tenancy began</li>
<li>in most cases, at least <b>52 weeks</b> after the last increase. GOV.UK says this counts even if the last increase took effect before 1 May 2026</li>
<li>the <b>beginning of a rent period</b></li>
</ul>
<p>There is one more rule for landlords who have put the rent up before. The notes on the form say the new rent date cannot be more than 6 days before the anniversary of the date you give in question 4.4. If it would be, you must wait an extra week, which makes 53 weeks in all. The form says this is to stop the date of the increase moving earlier each year.</p>

<h2>Step 4: fill in Form 4A, question by question</h2>
<p>To see a made-up form filled in, with the dates worked out, read <a href="../section-13-notice-form-4a-example/">a worked example of a section 13 notice, box by box</a>.</p>
<p>Get the form from <a href="{SRC_FORMS}" rel="noopener">the assured tenancy forms page on GOV.UK</a>. The version we read is marked 05.26. <b>Do not change the wording:</b> GOV.UK says that if you do, the form may not be valid.</p>
<div class="tablewrap"><table>
<thead><tr><th>Question</th><th>What to put</th></tr></thead>
<tbody>
<tr><td class="n">1.1</td><td>The tenant's name. For a joint tenancy, the name of each tenant.</td></tr>
<tr><td class="n">1.2</td><td>The address of the rented home.</td></tr>
<tr><td class="n">2.1 to 2.3</td><td>Your name and an address where you can be contacted. A phone number or email is optional, but the form recommends one so the tenant can contact someone about the increase.</td></tr>
<tr><td class="n">3.1 to 3.3</td><td>Your agent's name, address and contact details, if you use one.</td></tr>
<tr><td class="n">4.1</td><td>The rent now and how often it is paid, for example each week or each month. The note says this must be a month or less.</td></tr>
<tr><td class="n">4.2</td><td>The date the tenancy started.</td></tr>
<tr><td class="n">4.3</td><td>The date of the most recent rent increase, if there has been one.</td></tr>
<tr><td class="n">4.4</td><td>The date of the first rent increase after 11 February 2003.</td></tr>
<tr><td class="n">4.5</td><td>The new rent you are proposing, and how often it is paid.</td></tr>
<tr><td class="n">4.6</td><td>The date the new rent will start.</td></tr>
<tr><td class="n">4.7</td><td>Charges that are part of the rent, as they are now and as proposed: council tax, water, electricity, gas or other fuel, phone or internet, and fixed service charges.</td></tr>
</tbody></table></div>
<p>Two notes on question 4.7:</p>
<ul>
<li>Only list charges that are <b>included in the rent</b>. Leave out anything the tenant pays straight to a supplier, or pays to you on top of the rent.</li>
<li>Do <b>not</b> include service charges that go up and down with costs. The form calls these variable service charges.</li>
</ul>

<h2>Step 5: sign it</h2>
<ul>
<li>The landlord or the landlord's agent signs.</li>
<li><b>Joint landlords</b> can each sign, or agree for one of them to sign for all.</li>
<li>The form says you can complete and sign it <b>electronically or by hand</b>.</li>
<li>If you need more room and carry on on a separate sheet, sign and date that as well.</li>
</ul>

<h2>Step 6: give it to the tenant</h2>
<ul>
<li>The form says: if your written tenancy agreement names agreed ways to serve a notice, <b>use one of those</b>.</li>
<li>If it does not, the form says you can <b>hand it to your tenant in person</b>, <b>leave it at the tenant's address</b> or send it by <b>registered post</b>.</li>
<li>The GOV.UK guide for landlords lists in person, by post, and <b>by email if that is allowed in the tenancy agreement</b>.</li>
<li><b>Keep proof.</b> The form says you need to be able to show that you served the notice on your tenant.</li>
</ul>

<h2>Step 7: what happens next</h2>
<ul>
<li><b>If the tenant does nothing</b>, the new rent starts on the date in question 4.6.</li>
<li><b>You can still agree something different.</b> The form tells the tenant they can agree with you, in writing, to change or delay the increase.</li>
<li><b>The tenant can ask the tribunal to decide</b>, if they think the rent is above the market rate or that there is another problem with the notice. The tribunal must get their application before the start date in question 4.6.</li>
<li>If they apply, the form says they <b>do not have to pay the new amount until the tribunal has decided</b>. The rent they pay now is still due.</li>
<li>You then have <b>28 days</b> to reply if you want to, on a form called MR2.</li>
<li>If the tribunal decides the notice is <b>not valid</b>, it does not set a rent.</li>
</ul>
<p>For the tenant's side of this, see <a href="../challenge-rent-increase/">how to challenge a rent increase</a>.</p>

<h2>Rent review clauses and increases agreed before 1 May 2026</h2>
<ul>
<li>GOV.UK says that if an increase under a rent review clause was agreed before 1 May 2026 but takes effect after 1 May 2026, <b>the increase will not apply</b>. Use Form 4A instead.</li>
<li>If you gave notice on the old <b>Form 4</b> before 1 May 2026, GOV.UK says the notice period and the increase stated in that form still apply.</li>
</ul>

<h2>Checks before you send it</h2>
<ul>
<li>It is <b>Form 4A</b>, with the wording unchanged.</li>
<li>Every tenant is named.</li>
<li>The start date in question 4.6 is at least 2 months after the tenant will get the form, is the first day of a rent period, and is at least a year after the tenancy began and after the last increase.</li>
<li>It is signed.</li>
<li>You have a way to prove when and how the tenant got it.</li>
</ul>

<h2>What the official pages do not say</h2>
<ul>
<li><b>How to work out the market rent.</b> They only say what it means.</li>
<li><b>How the 2 months is counted to the day</b>, or the day a posted notice counts as given. Leave spare days.</li>
<li><b>Whether email is enough when the tenancy agreement says nothing about it.</b> The GOV.UK guide allows email only if the agreement allows it, and the form does not list email at all.</li>
<li><b>Any fine for raising the rent another way.</b> What they do say is that the process must be followed every time, and that a tenant can take a problem with the notice to the tribunal.</li>
</ul>
""",
        "faq": [("How much notice does a landlord have to give for a rent increase?",
                 "At least 2 months. GOV.UK says the landlord must give the tenant the completed Form 4A at least 2 months before the rent increase is due to start. The new rent must also start at the beginning of a rent period."),
                ("How often can a landlord put the rent up in England?",
                 "Once a year, and not in the first year of the tenancy. GOV.UK says the rent cannot go up until at least a year after the last increase took effect, even if the last increase took effect before 1 May 2026."),
                ("Which form does a private landlord use to increase the rent?",
                 "Form 4A, 'Landlord's notice proposing a new rent'. It is for private renting in England. The form says that for tenancies in the social rented sector, Form 4 is used instead."),
                ("Can I put the rent up if my tenant and I have already agreed it?",
                 "You still need Form 4A. GOV.UK says a landlord needs to follow the section 13 process every time the rent goes up, even if the increase has already been agreed with the tenants."),
                ("Can I send Form 4A by email?",
                 "The GOV.UK guide for landlords lists email as a way to give notice only if that is allowed in the tenancy agreement. The form itself says to use a method the written tenancy agreement names, and otherwise to hand it over in person, leave it at the tenant's address or use registered post."),
                ("Does a rent review clause in the tenancy agreement still work?",
                 "GOV.UK says that if an increase under a rent review clause was agreed before 1 May 2026 but takes effect after 1 May 2026, the increase will not apply. A landlord has to use Form 4A.")],
        "sources": [(SRC_FORMS, "Form 4A: Landlord's notice proposing a new rent"),
                    (SRC_L_RENT, "Rent increases: a guide for landlords"),
                    (SRC_MR, "Apply for an open market rent determination")],
    },
    {
        "path": "section-8-notice-form-3a-example/",
        "short": "Section 8 notice: a worked example",
        "card": "For landlords: what a section 8 notice is now, and a made-up Form 3A for rent arrears filled in question by question, with the dates worked out and a second example for selling.",
        "title": "Section 8 notice (Form 3A): a worked example for landlords",
        "desc": "What a section 8 notice is in England since 1 May 2026, with a made-up Form 3A for rent arrears filled in question by question, the dates worked out, and the mistakes to check for. Free.",
        "h1": "Section 8 notice (Form 3A): a worked example, question by question",
        "lead": "A section 8 notice is how a private landlord in England starts to get a home back. Since 1 May 2026 it is given on Form 3A and has to name a legal reason. This page fills in a made-up one for rent arrears and shows how the dates are worked out. The people and the address are invented.",
        "checked": "3 December 2026",
        "checked_iso": "2026-12-03",
        "facts": [("The form", "Form 3A, free on GOV.UK"),
                  ("Notice for rent arrears", "At least 4 weeks"),
                  ("Earliest court date in the example", "4 January 2027"),
                  ("How long to apply to court", "Usually up to 12 months")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This page is written for landlords. If you are a tenant who has been given a notice, start with the <a href="../eviction-notice-checker/">eviction notice checker</a>.</p>

<h2>What a section 8 notice is</h2>
<ul>
<li>"Section 8" is section 8 of the Housing Act 1988. GOV.UK says: "You can evict tenants who have an assured periodic tenancy using a section 8 notice."</li>
<li>The form is <b>Form 3A</b>, "Notice seeking possession of a property let on an assured tenancy or an assured agricultural occupancy in the private rented sector". GOV.UK says of it: "This form is also known as a Section 8 notice."</li>
<li>It is free from <a href="{SRC_FORMS_PAGE}" rel="noopener">the assured tenancy forms page on GOV.UK</a>. You do not need to pay for the form or for a template of it.</li>
<li>The same page has three documents to read with it: guidance for private landlords on completing the notice, guidance for tenants on receiving it, and the <b>legal wording for possession grounds</b>, which GOV.UK says should be used in question 4.2.</li>
<li>A section 21 "no-fault" notice can no longer be given. Every notice now has to name at least one legal reason, called a <b>ground</b>.</li>
<li>GOV.UK says the notice period "will usually be 4 months if your tenant has not done anything wrong", and may be shorter if the tenant is at fault, for example because they owe rent.</li>
</ul>

<h2>The made-up example: rent arrears</h2>
<p>Everything in this example is invented, to show how the questions and dates work.</p>
<ul>
<li><b>Landlord:</b> Priya Shah. She has no agent.</li>
<li><b>Tenants:</b> Daniel Reed and Amy Reed, joint tenants.</li>
<li><b>Home:</b> 14 Example Road, Leeds.</li>
<li><b>Rent:</b> £950 a month, due on the 20th.</li>
<li><b>What is owed:</b> the payments due on 20 September, 20 October and 20 November 2026 were not made. That is £2,850, which is 3 months' rent.</li>
<li><b>Benefits:</b> the tenants do not get Universal Credit, so none of the debt is down to a late benefit payment.</li>
<li><b>Deposit:</b> protected in a government-approved scheme, with the required information given.</li>
<li><b>When she will give the notice:</b> by hand, on Monday 7 December 2026.</li>
</ul>

<h2>Choosing the reasons</h2>
<p>The government's guide to the grounds has three reasons for rent arrears. Priya names all three, because a notice can list more than one.</p>
<div class="tablewrap"><table>
<thead><tr><th>Ground</th><th>What the guide says</th><th>In this example</th></tr></thead>
<tbody>
<tr><td class="n">8</td><td>At least 3 months' rent owed if rent is paid monthly, or at least 13 weeks' rent if it is paid weekly or fortnightly. It must be owed on the day the notice is given and at the date of the hearing. It is in the guide's list of mandatory grounds: if the landlord proves it, the court gives a possession order.</td><td>£2,850 is owed on 7 December, which is exactly 3 months' rent. The test is met on the day of the notice.</td></tr>
<tr><td class="n">10</td><td>Some rent is owed. The landlord only gets a possession order "if the court believes it is reasonable".</td><td>Met. It is the fallback if the debt falls below 3 months' rent before the hearing.</td></tr>
<tr><td class="n">11</td><td>The tenant has "repeatedly delayed paying rent". It is in the guide's list of discretionary grounds.</td><td>Three payments in a row were missed.</td></tr>
</tbody></table></div>
<p>Why not Ground 8 alone? The guide says: "Your tenant cannot be evicted under this ground if they pay off what they owe or owe less than the amounts above by the time you get to court." If Daniel and Amy pay even £1 before the hearing and no more rent has fallen due, Ground 8 falls away, and only the other two are left.</p>
<p>The guide also says that if a tenant owes that much because they have not received their Universal Credit, the landlord will not be able to evict them under Ground 8. That is why the example says the tenants do not get it. To test your own figures, use the check on <a href="../rent-arrears-eviction/">eviction for rent arrears</a>.</p>

<h2>Working out the date for question 2.1</h2>
<p>Question 2.1 asks for the earliest date court proceedings can begin.</p>
<ul>
<li>For each of Grounds 8, 10 and 11 the guide says: "You must give 4 weeks' notice before you can apply to the court for a possession order".</li>
<li>All three reasons have the same notice period, so there is no longer one to wait for. When the periods differ, the landlord waits for the longest.</li>
<li>Counting 4 weeks from Monday 7 December 2026 gives <b>Monday 4 January 2027</b>, by our count.</li>
<li>Priya may choose to give more notice than the minimum, but not less. If she posted the notice, she would need to allow days for it to arrive.</li>
</ul>
<p>To work out your own date, with up to three reasons, use the tool on <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</p>

<h2>The form, question by question</h2>
<p>The questions below are as we read them on Form 3A and its guidance for landlords on 1 December 2026. Download the current form from GOV.UK on the day you use it.</p>
<div class="tablewrap"><table>
<thead><tr><th>Question</th><th>What Priya writes</th><th>Why</th></tr></thead>
<tbody>
<tr><td class="n">1.1</td><td>Daniel Reed and Amy Reed</td><td>For a joint tenancy you must list all of the tenants.</td></tr>
<tr><td class="n">1.2</td><td>14 Example Road, Leeds, and the postcode</td><td>The address of the home she wants back.</td></tr>
<tr><td class="n">2.1</td><td>4 January 2027</td><td>Worked out above.</td></tr>
<tr><td class="n">3</td><td>Nothing</td><td>There is nothing to fill in. It tells the tenant that the latest date the landlord can apply to court is 12 months from the date the notice is served.</td></tr>
<tr><td class="n">4.1</td><td>Ticks the rent arrears reasons she is using</td><td>A tick-box list of common reasons. It is optional.</td></tr>
<tr><td class="n">4.2</td><td>The full legal wording of Grounds 8, 10 and 11, copied from GOV.UK's "Legal wording for possession grounds"</td><td>This is mandatory. The form says not to rely on the name of the ground only.</td></tr>
<tr><td class="n">4.3</td><td>A heading for each ground. Under each: the rent, the day it is due, the three payments missed and the total of £2,850 owed on 7 December 2026</td><td>This is mandatory too. The form asks why you believe you can use each ground, with as much evidence as possible. GOV.UK gives bank statements showing unpaid rent as an example.</td></tr>
<tr><td class="n">5.1 to 5.7</td><td>Her signature, that she is the landlord, the date (7 December 2026), and her name, address and phone number</td><td>The landlord or someone authorised by the landlord signs. If she gives an email address in 5.7, she agrees that the tenant and the court may use it to serve documents on her.</td></tr>
</tbody></table></div>
<p>She does not change any of the form's own wording. GOV.UK says: "Do not change the wording of these forms unless the form says you can. If you change the wording, the form may not be valid."</p>

<h2>Giving it, and keeping proof</h2>
<ul>
<li>Priya first reads her tenancy agreement. The guidance with the form says that if the written agreement says how a notice is to be served, you follow that method.</li>
<li>Hers says nothing, so she hands a copy to each tenant, which the guidance calls the most reliable method. She keeps the original.</li>
<li>She writes "served by Priya Shah on 7 December 2026" on her copy, and keeps a note of the time and who took it. More on this: <a href="../proof-of-serving-a-notice/">proof of serving a notice</a>.</li>
</ul>

<h2>What happens after she gives it</h2>
<ul>
<li>GOV.UK says: "Your tenant does not have to leave during the notice period." If they are still there on 4 January 2027, she has to apply to a court. She cannot remove them herself.</li>
<li>GOV.UK says that for a section 8 notice given on or after 1 May 2026, "you'll usually have up to 12 months to apply to the court". Here that means by about <b>7 December 2027</b>.</li>
<li>Her claim is only about unpaid rent, so GOV.UK's guide says she can use the Possession Claim Online service. Other claims use paper forms N5 and N119. The guide gives the fee: "It costs £415 to apply."</li>
<li>On the day of the hearing the court looks at what is owed then. If at least £2,850 is still owed, Ground 8 is met. If less is owed, the court looks at Grounds 10 and 11 and decides whether an order is reasonable.</li>
<li>The deposit must be in order. GOV.UK says a court only gives a possession order if a deposit that was taken has been dealt with under the rules, for example protected in an approved scheme or returned.</li>
</ul>
<p>The steps after the notice are in <a href="../possession-order-court-and-bailiffs/">possession orders, court and bailiffs</a>.</p>

<h2>A second example: selling the home</h2>
<p>Also invented. A new tenancy began on 1 June 2026. The landlord decides to sell and gives Form 3A on Monday 7 December 2026, naming Ground 1A.</p>
<ul>
<li><b>The notice period:</b> the guide says "You must give 4 months' notice". Four months from 7 December 2026 is 7 April 2027.</li>
<li><b>The first 12 months:</b> the guide says: "You can give notice during the first 12 months of a new tenancy, but it cannot expire before the 12 month period has ended." Twelve months after 1 June 2026 is 1 June 2027.</li>
<li><b>Question 2.1:</b> the later of the two. By our count that is <b>1 June 2027</b>, not 7 April.</li>
<li><b>No fault is needed.</b> Ground 1A is in the guide's list of mandatory grounds, and the tenant has done nothing wrong. In question 4.3 the landlord explains the plan to sell.</li>
</ul>
<p>More on this reason: <a href="../landlord-selling-eviction/">eviction because the landlord is selling</a>.</p>

<h2>Mistakes to check for before you give it</h2>
<ul>
<li><b>An old form, or a letter with no form.</b> GOV.UK says: "You must fill in form 3A of the assured tenancy forms."</li>
<li><b>Only the number or name of a ground in question 4.2,</b> instead of its full legal wording.</li>
<li><b>Ground 8 alone,</b> when a part payment before the hearing would leave nothing to rely on.</li>
<li><b>Counting rent that is owed only because Universal Credit has not arrived</b> towards the 3 months.</li>
<li><b>A date in question 2.1 that is too early:</b> less than the notice period, or inside the first 12 months for the selling and moving in reasons.</li>
<li><b>A joint tenant left off</b> question 1.1, or a copy given to only one of them.</li>
<li><b>No record</b> of how and when the notice was given.</li>
<li><b>Waiting more than 12 months</b> before applying to court.</li>
</ul>

{shop.writing(SITE_ID, "../", "Form 3A is free and this page shows what goes in each question. What the form does not give you is a way to check your own reasons, dates and boxes before you sign, a running total of the rent owed set against the 3 months' test, a few plain lines to send with it, or a record of how and when you gave it.", ["Checklist before you give Form 3A", "Cover letter to send with Form 3A", "Arrears log in Excel that works out the 3 months' rent test for you", "A record of how and when you gave a notice"])}

<h2>What this page does not cover</h2>
<ul>
<li>The exact legal wording of each ground. Copy it from GOV.UK's "Legal wording for possession grounds" on the day.</li>
<li>Which day a posted notice counts as received. The pages we read do not say.</li>
<li>Social housing, which uses Form 3, and notices given before 1 May 2026.</li>
<li>Wales, Scotland and Northern Ireland, which have their own rules.</li>
<li>Your own tenancy. This is an example with invented facts, not legal advice. A possession claim can be expensive to get wrong: if a lot is at stake, speak to a solicitor or a landlord association first.</li>
</ul>
""",
        "faq": [("What is a section 8 notice?",
                 "It is the notice a private landlord in England gives to start getting a home back, under section 8 of the Housing Act 1988. Since 1 May 2026 it is given on Form 3A and has to name at least one legal reason, called a ground. GOV.UK says Form 3A is also known as a Section 8 notice."),
                ("Is Form 3A the same as a section 8 notice?",
                 "For private renting in England, yes. GOV.UK says a landlord must fill in Form 3A of the assured tenancy forms, and that the form is also known as a Section 8 notice."),
                ("How much notice does a section 8 notice give for rent arrears?",
                 "At least 4 weeks. The government's guide gives 4 weeks' notice for each of the three rent arrears reasons, Grounds 8, 10 and 11, before a landlord can apply to the court."),
                ("How much rent must be owed for a section 8 notice?",
                 "For Ground 8, at least 3 months' rent if rent is paid monthly, or at least 13 weeks' rent if it is paid weekly or fortnightly, owed both on the day the notice is given and at the date of the hearing. Grounds 10 and 11 can be used for smaller or repeated arrears, but the court then decides whether an order is reasonable."),
                ("How long does a landlord have to go to court after a section 8 notice?",
                 "GOV.UK says that if the notice was given on or after 1 May 2026, a landlord usually has up to 12 months to apply to the court."),
                ("Does the tenant have to leave when a section 8 notice ends?",
                 "No. GOV.UK says the tenant does not have to leave during the notice period. If the tenant stays, the landlord has to apply to a court for a possession order, and cannot remove the tenant by force.")],
        "sources": [(SRC_FORMS_PAGE, "Assured tenancy forms (Form 3A, its guidance and the legal wording for possession grounds; page last updated 1 May 2026)"),
                    (SRC_NOTICE, "Giving notice to evict tenants"),
                    (SRC_GROUNDS, "Grounds for possession: guidance for landlords and letting agents (updated 1 May 2026)"),
                    (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026 (last updated 13 July 2026)")],
    },
    {
        "path": "section-13-notice-form-4a-example/",
        "short": "Section 13 notice: a worked example",
        "card": "For landlords: a made-up Form 4A filled in box by box, with the start date worked out, a second example for a weekly tenancy, and the mistakes to check for before you send it.",
        "title": "Section 13 notice (Form 4A): a worked example, box by box",
        "desc": "A worked example of a section 13 rent increase notice in England on Form 4A. See what goes in every box, how the start date is worked out, and the mistakes to check for. Free.",
        "h1": "Section 13 notice (Form 4A): a worked example, box by box",
        "lead": "A section 13 notice is how a private landlord in England proposes a new rent. Since 1 May 2026 it has to be on Form 4A. This page fills in a made-up one, question by question, and shows how the start date is worked out. The people and the address are invented.",
        "checked": "3 December 2026",
        "checked_iso": "2026-12-03",
        "facts": [("The form", "Form 4A (version 05.26), free on GOV.UK"),
                  ("Notice", "At least 2 months before the new rent starts"),
                  ("Start date in the example", "20 February 2027"),
                  ("Price of the form", "Free on GOV.UK")],
        "tool": "",
        "js": "",
        "body": f"""
<h2>What a section 13 notice is</h2>
<ul>
<li>"Section 13" is section 13 of the Housing Act 1988. The top of Form 4A names it: "Housing Act 1988 section 13(2), as amended".</li>
<li>GOV.UK calls giving the form the <b>section 13 process</b>, and says a landlord needs to follow it <b>every time</b> the rent goes up, even if the increase has already been agreed with the tenants.</li>
<li>The form is <b>Form 4A</b>, "Landlord's notice proposing a new rent for assured tenancies in the private rented sector". It is a 9-page PDF, free from <a href="{SRC_FORMS}" rel="noopener">the assured tenancy forms page on GOV.UK</a>. You do not need to pay for the form or for a template of it.</li>
<li>Form 4A is for <b>private renting in England</b>. GOV.UK says not to use the older Form 4 for a privately rented home: Form 4 is for social housing.</li>
</ul>

<h2>The made-up example</h2>
<p>Everything in this example is invented, to show how the boxes and dates work.</p>
<ul>
<li><b>Landlord:</b> Priya Shah. She has no agent.</li>
<li><b>Tenants:</b> Daniel Reed and Amy Reed, joint tenants.</li>
<li><b>Home:</b> 14 Example Road, Leeds.</li>
<li><b>Tenancy began:</b> 20 March 2025. Rent is due on the 20th of each month.</li>
<li><b>Rent now:</b> £950 a month. It has never gone up.</li>
<li><b>New rent she wants:</b> £995 a month.</li>
<li><b>Bills:</b> the tenants pay council tax, water, energy and internet themselves. Nothing is included in the rent.</li>
<li><b>When she will give the form:</b> by hand, on Monday 7 December 2026.</li>
</ul>

<h2>Working out the start date (question 4.6)</h2>
<p>Note A at the end of Form 4A sets three tests. The date in question 4.6 has to pass all of them.</p>
<div class="tablewrap"><table>
<thead><tr><th>Test on the form</th><th>In this example</th></tr></thead>
<tbody>
<tr><td>The notice must be served at least two months before the new rent can start.</td><td>Given on 7 December 2026, so not before <b>7 February 2027</b>.</td></tr>
<tr><td>The first rent increase cannot start until 52 weeks have passed since the tenancy began.</td><td>52 weeks after 20 March 2025 is 19 March 2026. That has long passed.</td></tr>
<tr><td>The new rent must start at the beginning of a tenancy period.</td><td>Rent periods begin on the 20th. The first 20th on or after 7 February 2027 is <b>20 February 2027</b>.</td></tr>
</tbody></table></div>
<p>So the earliest date Priya can write in question 4.6 is <b>20 February 2027</b>. A later 20th would also pass. To work out your own date, use the tool on <a href="../how-to-increase-rent-form-4a/">how to put the rent up with Form 4A</a>.</p>
<p>The official pages do not say how the two months is counted to the day. Priya has 13 days to spare, which is a sensible margin.</p>

<h2>The form, box by box</h2>
<div class="tablewrap"><table>
<thead><tr><th>Question</th><th>What Priya writes</th><th>Why</th></tr></thead>
<tbody>
<tr><td class="n">1.1</td><td>Daniel Reed and Amy Reed</td><td>The note says that for a joint tenancy you give the names of each of the tenants.</td></tr>
<tr><td class="n">1.2</td><td>14 Example Road, Leeds, and the postcode</td><td>The address of the rented home.</td></tr>
<tr><td class="n">2.1</td><td>Priya Shah</td><td>The landlord's name.</td></tr>
<tr><td class="n">2.2</td><td>Her contact address</td><td>The form says it is important that the tenants can contact someone about the proposed increase.</td></tr>
<tr><td class="n">2.3</td><td>Her phone number and email</td><td>Recommended but optional. The form says that if you give an email address, you agree that the tenant and the tribunal may use it to serve documents on you.</td></tr>
<tr><td class="n">3.1 to 3.3</td><td>Left empty</td><td>These are for an agent, "if applicable". She has none.</td></tr>
<tr><td class="n">4.1</td><td>£950, per month</td><td>The rent now and how often it is paid. The note says the period must be a month or less.</td></tr>
<tr><td class="n">4.2</td><td>20 March 2025</td><td>The day the tenancy started.</td></tr>
<tr><td class="n">4.3</td><td>Left empty</td><td>The note says to leave it blank if there has not been a rent increase since the start of the tenancy.</td></tr>
<tr><td class="n">4.4</td><td>Left empty</td><td>It asks for the date of the first rent increase after 11 February 2003. The note says to leave it blank if there has not been one.</td></tr>
<tr><td class="n">4.5</td><td>£995, per month</td><td>The new rent, and how often it is paid.</td></tr>
<tr><td class="n">4.6</td><td>20 February 2027</td><td>Worked out above.</td></tr>
<tr><td class="n">4.7</td><td>"nil" in both columns, on every line</td><td>Note B says to write either "nil" or the amount. Nothing is included in the rent here, because the tenants pay their own bills.</td></tr>
<tr><td class="n">Signed</td><td>Her signature, her name in print and the date, 7 December 2026</td><td>The landlord or the landlord's agent signs. The form says it can be completed and signed electronically or by hand.</td></tr>
</tbody></table></div>
<p>She does not change any of the form's own wording. GOV.UK says that if you change the wording of a prescribed form, the form may not be valid.</p>

<h2>Giving it, and keeping proof</h2>
<ul>
<li>Priya first reads her tenancy agreement. The form says that if the written agreement names agreed ways to serve a notice, you use one of those.</li>
<li>Hers names none, so she uses one of the three ways the form lists: handing it to the tenant in person, leaving it at the tenant's address, or registered post. She hands it over.</li>
<li>The form says you need to be able to show that you served the notice. She keeps a copy of the signed form and a note of the day, the time and who took it. More on this: <a href="../proof-of-serving-a-notice/">proof of serving a notice</a>.</li>
</ul>

<h2>What happens after she gives it</h2>
<ul>
<li>If the tenants do nothing, the form says the new rent starts on the date in question 4.6: 20 February 2027. Until then the rent is still £950.</li>
<li>The form tells the tenants they can agree with the landlord, in writing, to change or delay the increase.</li>
<li>It also tells them they can refer the rent to the tribunal, if they believe it is higher than the market rate or that there is another problem with the notice. The tribunal must get the application before 20 February 2027.</li>
<li>The form says the tribunal's figure might be higher or lower than £995, but the tenants will not be required to pay more than the rent first proposed in question 4.5.</li>
</ul>
<p>The tenant's side is in <a href="../challenge-rent-increase/">how to challenge a rent increase</a>. What to bring if it goes that far: <a href="../rent-tribunal-landlord-evidence/">evidence for the rent tribunal</a>.</p>

<h2>A second example: a weekly tenancy where the rent has gone up before</h2>
<p>Also invented. A weekly tenancy began on Monday 6 January 2025. The rent went up once, from Monday 12 January 2026. The landlord gives Form 4A on Monday 7 December 2026.</p>
<ul>
<li><b>Question 4.3</b> (the most recent increase): 12 January 2026.</li>
<li><b>Question 4.4</b> (the first increase after 11 February 2003): also 12 January 2026, because it is the only one there has been.</li>
<li><b>Two months after the notice:</b> 7 February 2027, which is a Sunday.</li>
<li><b>52 weeks after the last increase:</b> Monday 11 January 2027. Note A says that in most cases a further increase must be at least 52 weeks after the previous one.</li>
<li><b>The beginning of a tenancy period:</b> the tenancy began on a Monday, so the new rent must begin on a Monday.</li>
<li><b>Question 4.6:</b> by our count, the earliest date is <b>Monday 8 February 2027</b>, the first Monday that is at least two months after the notice.</li>
</ul>
<p>Question 4.4 is there for one more rule. Note A says the new rent date cannot be more than 6 days before the anniversary of the date in question 4.4. If it would be, the landlord must wait an extra week, 53 weeks in all. The form explains that this stops the date moving earlier each year, because 52 weeks is slightly less than a calendar year. In this example 8 February is after the anniversary (12 January), so the rule changes nothing.</p>

<h2>Mistakes to check for before you send it</h2>
<p>The form tells tenants they can go to the tribunal if they believe there is a problem with the notice. Its own example is a notice not given at least two months before the increase. Each line below comes from a rule on the form or on GOV.UK.</p>
<ul>
<li><b>The wrong form.</b> Form 4 instead of Form 4A for a privately rented home, or a letter with no form at all.</li>
<li><b>Too little notice.</b> A start date less than two months after the tenant gets the form. If you post it, allow days for it to arrive.</li>
<li><b>A start date in the middle of a rent period.</b> In the first example, the 1st of the month would be wrong: rent periods begin on the 20th.</li>
<li><b>Too soon after the tenancy began or after the last increase.</b> GOV.UK says the rent can go up once a year, and not in the first year.</li>
<li><b>A joint tenant left off</b> question 1.1.</li>
<li><b>No signature.</b> Joint landlords each sign, or agree for one to sign for all.</li>
<li><b>Changed wording.</b> Put anything extra in a cover letter, not on the form.</li>
<li><b>Bills in question 4.7 that are not part of the rent.</b> The form says to leave out anything the tenant pays straight to a supplier or pays to you on top of the rent, and service charges that change with costs.</li>
<li><b>A way of giving it that the tenancy agreement does not allow,</b> or nothing to show when the tenant got it.</li>
</ul>

{shop.writing(SITE_ID, "../", "Form 4A is free and this page shows what goes in each box. What the form does not give you is a way to check your own dates and boxes before you sign, a few plain lines to send with it, or a record of the rents you compared in case the tenant goes to the tribunal.", ["Checklist for Form 4A, question by question", "Cover letter to send with Form 4A", "Market rent evidence sheet, in case the tenant goes to the tribunal"])}

<h2>What this page does not cover</h2>
<ul>
<li>How much to put the rent up by. The official pages say what "open market rent" means, not how to work it out.</li>
<li>Social housing, which uses Form 4, and assured agricultural occupancies, which use Form 5 or Form 5A.</li>
<li>Wales, Scotland and Northern Ireland, which have their own rules.</li>
<li>Your own tenancy. This is an example with invented facts, not legal advice.</li>
</ul>
""",
        "faq": [("What is a section 13 notice?",
                 "It is the notice a landlord in England gives to propose a new rent, under section 13 of the Housing Act 1988. For a privately rented home it is given on Form 4A, 'Landlord's notice proposing a new rent', at least 2 months before the new rent starts."),
                ("Is Form 4A the same as a section 13 notice?",
                 "For private renting in England, yes. Form 4A is the official form for the notice, and its heading names section 13(2) of the Housing Act 1988. Social housing uses Form 4 instead."),
                ("Where can I get Form 4A, and does it cost anything?",
                 "It is free on GOV.UK, on the assured tenancy forms page, as a 9-page PDF. The version we read is marked 05.26. The official pages name no fee for giving it."),
                ("What date goes in question 4.6 of Form 4A?",
                 "The day the new rent starts. The notes on the form say it must be at least two months after the notice is served, at least 52 weeks after the tenancy began, in most cases at least 52 weeks after the last increase, and the beginning of a tenancy period."),
                ("What do I put in question 4.4 if the rent has never gone up?",
                 "Leave it blank. The note on the form says that if there has not been an increase since 11 February 2003, you leave question 4.4 blank. Question 4.3 is also left blank if there has been no increase since the tenancy started."),
                ("What happens if a section 13 notice has a mistake in it?",
                 "Form 4A tells tenants they can refer the notice to the tribunal if they believe there is a problem with it, for example if it was not given at least two months before the increase. GOV.UK also says a prescribed form with changed wording may not be valid.")],
        "sources": [(SRC_FORMS, "Form 4A: Landlord's notice proposing a new rent (version 05.26, with its notes A and B)"),
                    (SRC_FORMS_PAGE, "Assured tenancy forms"),
                    (SRC_L_RENT, "Rent increases: a guide for landlords")],
    },
    {
        "path": "how-to-give-form-3a-notice/",
        "short": "Giving a Form 3A notice (for landlords)",
        "card": "Step by step for landlords: which form to use, how to fill in each question, how to give it and prove it, and a tool that finds the date for question 2.1.",
        "title": "How to give a Form 3A notice in England: step by step for landlords",
        "desc": "A plain-English guide for private landlords in England to the Form 3A possession notice (section 8). Find the earliest court date, fill in each question, give the notice the right way and see what happens next.",
        "h1": "How to give a Form 3A notice: a step-by-step guide for landlords",
        "lead": "Since 1 May 2026 a private landlord in England who wants a home back has to give the tenant a notice on Form 3A that names a legal reason. This guide goes through the form question by question, and the tool finds the date to write in question 2.1.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "needs_grounds": True,
        "facts": [("The form", "Form 3A, also known as a section 8 notice"),
                  ("Notice", "From none to 4 months, depending on the reason"),
                  ("More than one reason", "Wait for the longest notice period"),
                  ("How long it lasts", "Normally 12 months from the day it is given")],
        "tool": """
<h2>Find the date for question 2.1</h2>
<div class="card">
<label for="f3r1">Reason you are using
<span class="hint">Each reason ("ground") has its own notice period.</span></label>
<select id="f3r1"></select>
<label for="f3r2">A second reason (optional)</label>
<select id="f3r2"></select>
<label for="f3r3">A third reason (optional)</label>
<select id="f3r3"></select>
<label for="f3given">Date the tenant will get the notice
<span class="hint">Today's date is filled in for you. If you post it, allow extra days for it to arrive.</span></label>
<input type="date" id="f3given">
<div id="f3startbox" class="hidden">
<label for="f3start">Date the tenancy began
<span class="hint">The moving in and selling reasons cannot be used in the first 12 months of a tenancy.</span></label>
<input type="date" id="f3start">
</div>
<button id="f3go" type="button">Show the dates</button>
</div>
<div id="f3out" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var sels=[$('f3r1'),$('f3r2'),$('f3r3')];
sels.forEach(function(s,i){
  var h=i?'<option value="">None</option>':'';
  F3G.forEach(function(g){h+='<option value="'+g.g+'">Ground '+g.g+': '+g.name+' ('+g.notice.toLowerCase()+')</option>';});
  s.innerHTML=h;
});
$('f3r1').value='8';
$('f3given').value=today();
function chosen(){var out=[],seen={};sels.forEach(function(s){var v=s.value;if(v&&!seen[v]){seen[v]=1;F3G.forEach(function(g){if(g.g===v)out.push(g);});}});return out;}
function toggle(){$('f3startbox').classList.toggle('hidden',!chosen().some(function(g){return g.min12;}));}
sels.forEach(function(s){s.addEventListener('change',toggle);});toggle();
$('f3go').addEventListener('click',function(){
  var gs=chosen(),given=parseDay($('f3given').value),out=$('f3out');
  if(!given){out.innerHTML='<div class="result warn"><div class="big">Please enter the date the tenant will get the notice.</div></div>';return;}
  if(given<parseDay('2026-05-01')){out.innerHTML='<div class="result warn"><div class="big">That date is before 1 May 2026</div>Form 3A has been the form to use since 1 May 2026. Different rules applied before then.</div>';return;}
  var end=given,long=null,items=[];
  gs.forEach(function(g){var e=g.immediate?given:(g.m?addMonths(given,g.m):addDays(given,g.d));if(!long||e>end){end=e;long=g;}});
  var all0=gs.every(function(g){return g.immediate;}),pushed=false;
  if(gs.some(function(g){return g.min12;})){
    var start=parseDay($('f3start').value);
    if(start){var yr=addMonths(start,12);if(yr>end){end=yr;pushed=true;}}
    else items.push('Add the date the tenancy began to check the first 12 months rule for the moving in and selling reasons.');
  }
  var h;
  if(all0&&!pushed){
    h='<div class="big">Question 2.1: '+nice(given)+'</div>'+(gs.length>1?'These reasons have':'Ground '+gs[0].g+' has')+' no notice period. The form says you may enter the date you serve the notice and apply to the court immediately.';
  }else{
    h='<div class="big">Question 2.1: '+nice(end)+'</div>';
    if(pushed)h+='This is 12 months after the tenancy began. It is later than the notice period alone, because the moving in and selling reasons cannot be used in the first 12 months.';
    else h+=(gs.length>1?'The longest notice period among your reasons is <b>'+long.notice.toLowerCase()+'</b> (Ground '+long.g+').':'Ground '+long.g+' needs at least <b>'+long.notice.toLowerCase()+'</b> of notice.')+' Counting from '+nice(given)+', you cannot begin court proceedings before <b>'+nice(end)+'</b>.';
    items.push('You may choose to give more notice than the minimum, but not less.');
  }
  if(gs.length>1&&!all0)items.push('With more than one reason, the form says you must wait until the longest notice period has run out.');
  items.push('The notice normally stops being valid 12 months after the day it is given, which is <b>'+nice(addMonths(given,12))+'</b>. Apply to the court well before then if the tenant has not left.');
  items.push('The tenant does not have to leave when the notice period ends. Only a court can order that.');
  out.innerHTML='<div class="result">'+h+'<ul><li>'+items.join('</li><li>')+'</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who has been given a notice, start with the <a href="../eviction-notice-checker/">eviction notice checker</a>.</p>
<p>To see a made-up notice for rent arrears filled in, with the dates worked out, read <a href="../section-8-notice-form-3a-example/">a worked example of a section 8 notice</a>.</p>

<h2>Step 1: check that you have a reason the law allows</h2>
<ul>
<li>Since 1 May 2026 a landlord can only give a notice under <b>section 8</b>. A section 21 "no-fault" notice can no longer be given, even if the tenancy agreement says it can.</li>
<li>Every notice has to name at least one of the legal reasons, called <b>grounds</b>. The <a href="../eviction-notice-checker/">eviction notice checker</a> lists all {len(grounds)} with their notice periods.</li>
<li>The <b>moving in</b> and <b>selling</b> reasons (Grounds 1 and 1A) cannot be used until 12 months after the tenancy started. You can give the notice earlier, but the date in it must be after those 12 months. See the guides to <a href="../landlord-moving-in-eviction/">moving in</a> and <a href="../landlord-selling-eviction/">selling</a>.</li>
<li>Some reasons only work if the tenant was <b>told in advance</b> that the reason might be used. The government's guide names Grounds 2ZA, 2ZB, 4A and 5C.</li>
<li><b>Rent arrears and "breathing space".</b> If you have been told that your tenant is in a breathing space (a legal pause on debts), the form's guidance says not to use Form 3A for rent arrears unless a court has given you permission. See the <a href="../rent-arrears-eviction/">rent arrears guide</a>.</li>
</ul>

<h2>Step 2: get the official form</h2>
<ul>
<li>The form is <b>Form 3A: Notice seeking possession of a property let on an assured tenancy or an assured agricultural occupancy in the private rented sector</b>. The copy we read was marked (05.26).</li>
<li>Download it from the <a href="{SRC_FORMS_PAGE}" rel="noopener">assured tenancy forms page on GOV.UK</a>, so you have the current one. It is free.</li>
<li>The same page has two documents to read with it: <b>guidance for private landlords</b> on completing the form, and the <b>legal wording for possession grounds</b>, which you will need for question 4.2.</li>
<li><b>Do not change the form's wording</b> unless the form says you can. GOV.UK says that if you change the wording, the form may not be valid.</li>
<li>Form 3A is for <b>private renting in England only</b>. Social housing uses a different form, Form 3.</li>
</ul>

<h2>Step 3: work out the date for question 2.1</h2>
<p>Question 2.1 asks for the earliest date you can begin court proceedings. The tool at the top of this page works it out. The rules it uses, from the form and its guidance:</p>
<ul>
<li>The notice period <b>begins on the day the notice is served</b> on the tenant.</li>
<li>You must give <b>at least the minimum notice</b> for the reasons you are using. You may choose to give more.</li>
<li>If you use <b>more than one reason</b>, you must wait until the <b>longest</b> notice period has run out.</li>
<li><b>Grounds 7A and 14</b> (antisocial behaviour) have no notice period. The form says you may enter the date you serve the notice.</li>
</ul>
<div class="card" style="border-left:6px solid var(--brand)">
<p style="margin:0"><b>The example in the government's guidance.</b> A notice uses Ground 8 (four weeks) and Ground 7 (two months) and is served on <b>1 June 2026</b>. The landlord must wait until <b>1 August 2026</b>, the end of the longer period.</p>
</div>

<h2>Step 4: fill it in, question by question</h2>
<p>The guidance says you must complete the form <b>fully and accurately</b> before giving it to your tenant.</p>
<div class="tablewrap"><table>
<thead><tr><th>Question</th><th>What it asks for</th></tr></thead>
<tbody>
<tr><td class="n">1.1</td><td>The full name of the tenant. If it is a joint tenancy you must list all of the tenants.</td></tr>
<tr><td class="n">1.2</td><td>The address of the home you want back.</td></tr>
<tr><td class="n">2.1</td><td>The earliest date you can begin court proceedings (see step 3).</td></tr>
<tr><td class="n">3</td><td>Nothing to fill in. It tells the tenant that the latest date you can apply to court is 12 months from the date the notice is served.</td></tr>
<tr><td class="n">4.1</td><td>A tick-box list of common reasons. It is optional and does not include every ground.</td></tr>
<tr><td class="n">4.2</td><td>The <b>full legal wording</b> of each ground you are using, as set out in schedule 2 to the Housing Act 1988. This is mandatory.</td></tr>
<tr><td class="n">4.3</td><td>Your explanation of why each ground is being used. This is mandatory too.</td></tr>
<tr><td class="n">5.1 to 5.7</td><td>Signature, whether you are the landlord, agent or licensor, the date, and your name, address, phone number and email.</td></tr>
</tbody></table></div>
<p>Three notes on questions 4.2 and 4.3, where most of the care is needed:</p>
<ul>
<li><b>Copy the legal wording in full.</b> The form says: do not rely on the name of the ground only. The guidance says that if the wording is left out or is not accurate, your notice may be invalid. Take it from the "legal wording for possession grounds" document on GOV.UK.</li>
<li><b>Explain each ground in your own words.</b> For question 4.3 the form says to write a heading for each ground and explain why you believe you can use it, with as much evidence as possible. GOV.UK gives bank statements showing unpaid rent as an example of evidence.</li>
<li><b>An email address is a choice with a consequence.</b> The form says that if you give one in question 5.7, you agree that the tenant and the court may use it to serve documents on you.</li>
</ul>

<h2>Step 5: sign it</h2>
<ul>
<li>The notice must be signed and completed by the <b>landlord</b>, or by someone authorised to give notice for the landlord, such as an agent.</li>
<li><b>Joint landlords</b> can each sign in the extra signature boxes, or agree for one of them to sign for all.</li>
<li>The form says you can complete and sign it <b>electronically or by hand</b>.</li>
<li>If you carry on an answer on an extra sheet, write the number of the question it continues, and sign and date the sheet.</li>
</ul>

<h2>Step 6: give it to the tenant, and keep proof</h2>
<ul>
<li>If your written tenancy agreement says how a notice is to be served, the guidance says to <b>follow that method</b>.</li>
<li>If it does not, the guidance lists: <b>give it to the tenant in person</b>, which it calls the most reliable method; <b>deliver it to the property yourself</b>, posting it through the letterbox if the tenant is not there; or send it by <b>registered post</b> to the property.</li>
<li><b>Email</b> only if the written tenancy agreement is clear that email is an agreed way to serve a notice.</li>
<li>Give a copy to <b>each tenant</b> named in the tenancy agreement, and keep the original.</li>
<li><b>Record how and when you served it.</b> Either fill in the court's certificate of service, form N215, or write "served by [your name] on [the date]" on the notice. More on <a href="../proof-of-serving-a-notice/">proof you gave a notice</a>.</li>
<li>The documents we read do not say which day a posted notice counts as received. If you post it, leave extra days before the date in question 2.1.</li>
</ul>

<h2>Step 7: what happens next</h2>
<ul>
<li><b>The tenant does not have to leave</b> during the notice period, or when it ends. If they stay, you have to apply to a court for a possession order.</li>
<li><b>You cannot remove a tenant yourself.</b> The form tells the tenant that it is illegal for a landlord to try to force them out, for example by changing the locks or harassing them. GOV.UK says illegal eviction is a criminal offence that can lead to a prison sentence.</li>
<li><b>The notice normally lasts 12 months</b> from the day it was served. You must start the court claim before it runs out.</li>
<li><b>How to apply.</b> The government's guide says a claim that is only about rent arrears can be made with the Possession Claim Online service. Other claims use paper forms N5 and N119. When we read it, the guide gave the fee to apply as <b>£415</b>.</li>
<li><b>Bring your proof.</b> The court needs a copy of the notice, and you have to show that you gave it correctly.</li>
<li><b>The deposit must be in order.</b> For most reasons, a court only makes a possession order if a deposit you took has been protected in a government-approved scheme with the required information given to the tenant, or has been returned, or a dispute about it has been settled. This does not apply to Grounds 7A and 14.</li>
<li><b>What the court decides.</b> For a mandatory reason, the judge must make a possession order if you prove the reason. For a discretionary reason, the court decides whether an order is reasonable.</li>
<li><b>When the tenant has to leave.</b> For a mandatory reason the guide says this is usually within 14 days, and the judge may allow up to 6 weeks in a case of extreme hardship.</li>
<li><b>If the tenant still does not leave</b>, you can ask the court for a warrant, so that bailiffs carry out the eviction. The guide gives the fee for a warrant as <b>£148</b>, and says the tenant gets at least 14 days' notice of the eviction date.</li>
</ul>

<h2>Common mistakes to avoid</h2>
<ul>
<li><b>Using an old form or a letter.</b> Use the current Form 3A from GOV.UK.</li>
<li><b>Writing only the ground's number or name</b> in question 4.2 instead of its full legal wording.</li>
<li><b>A date in question 2.1 that is too early</b>, or that falls inside the first 12 months when using the moving in or selling reasons.</li>
<li><b>Leaving a joint tenant off</b> question 1.1, or giving a copy to only one of them.</li>
<li><b>No record of how the notice was served.</b></li>
<li><b>Letting the 12 months run out</b> before applying to court.</li>
</ul>
<p>A possession claim can be expensive to get wrong. This page is general information, not legal advice: if a lot is at stake, speak to a solicitor or a landlord association before you serve the notice.</p>
""",
        "faq": [("What is Form 3A?",
                 "Form 3A is the notice a private landlord in England must use to seek possession of a home let on an assured tenancy. Its full name is 'Notice seeking possession of a property let on an assured tenancy or an assured agricultural occupancy in the private rented sector', and it is also known as a section 8 notice."),
                ("How much notice does a Form 3A have to give?",
                 "It depends on the reason. The notice periods are 4 months, 2 months, 4 weeks or 2 weeks, and Grounds 7A and 14 for antisocial behaviour have no notice period. If a notice uses more than one reason, the landlord must wait until the longest notice period has run out."),
                ("Can I give a Form 3A notice by email?",
                 "The government's guidance for landlords says to serve the notice by email only if the written tenancy agreement is clear that email is an agreed method of service. Otherwise it lists giving it to the tenant in person, delivering it to the property yourself, or registered post."),
                ("How long does a Form 3A notice last?",
                 "Normally 12 months from the date it was served. A landlord who wants a possession order must start the court claim before the notice runs out."),
                ("Does the tenant have to leave when the notice ends?",
                 "No. The tenant does not have to leave during the notice period or when it ends. If the tenant stays, the landlord must apply to a court for a possession order. A landlord cannot remove a tenant by force."),
                ("Can a landlord still use a section 21 notice?",
                 "No. Since 1 May 2026 a private landlord in England cannot serve a section 21 notice, even if the tenancy agreement says they can. A landlord has to use Form 3A and name a legal reason.")],
        "sources": [(SRC_FORMS_PAGE, "Assured tenancy forms (Form 3A, its guidance for private landlords and the legal wording for possession grounds)"),
                    (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026"),
                    (SRC_NOTICE, "Giving notice to evict tenants"),
                    (SRC_ENDING, "Ending a tenancy")],
    },
    {
        "path": "tenant-notice-to-leave/",
        "short": "Tenant giving notice to leave",
        "card": "How much notice a tenant has to give, which day the notice must end on, and a checker that finds the earliest day your tenancy can end.",
        "title": "How much notice does a tenant have to give a landlord? (England)",
        "desc": "Since 1 May 2026 a private tenant in England can end a tenancy with 2 months' notice in writing. Check the earliest day your tenancy can end, free.",
        "h1": "How much notice does a tenant have to give a landlord?",
        "lead": "Since 1 May 2026 a private tenant in England can end their tenancy by giving 2 months' notice in writing. The notice must end on a day the rent is due, or the day before. This checker finds the earliest day that works for you.",
        "facts": [("Usual notice", "2 months"),
                  ("How to give it", "In writing: a letter, email or text"),
                  ("Day it must end", "A day rent is due, or the day before"),
                  ("Shorter notice", "Only if agreed in writing")],
        "tool": """
<h2>Find the earliest day your tenancy can end</h2>
<div class="card">
<label for="tngiven">Date you will give the notice
<span class="hint">The day your landlord or letting agent gets it. If you post it, allow a few extra days.</span></label>
<input type="date" id="tngiven">
<label for="tnfreq">How often is your rent due?</label>
<select id="tnfreq"><option value="m">Every month</option><option value="w">Every week</option><option value="f">Every 2 weeks</option><option value="q">Every 4 weeks</option></select>
<div id="tnmonthly">
<label for="tnday">Day of the month your rent is due
<span class="hint">For example 1 if rent is due on the 1st. If it is due on the last day of the month, enter 31.</span></label>
<input type="number" id="tnday" min="1" max="31" step="1" inputmode="numeric">
</div>
<div id="tnother">
<label for="tnref">A date your rent is due
<span class="hint">Any one will do, such as the last time it was due or the next time.</span></label>
<input type="date" id="tnref">
</div>
<label for="tnlen">How much notice do you have to give?
<span class="hint">Pick 2 months unless a shorter time is agreed in writing. See "Can I give less than 2 months?" below.</span></label>
<select id="tnlen"><option value="2m">2 months (the usual rule)</option><option value="1m">1 month (agreed in writing)</option><option value="4w">4 weeks (agreed in writing)</option></select>
<button id="tngo" type="button">Find my dates</button>
</div>
<div id="tnout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var f=$('tnfreq');
function show(){var m=f.value==='m';$('tnmonthly').style.display=m?'':'none';$('tnother').style.display=m?'none':'';}
f.addEventListener('change',show);show();
$('tngiven').value=today();
function dueIn(y,m,day){var last=new Date(Date.UTC(y,m+1,0)).getUTCDate();return new Date(Date.UTC(y,m,Math.min(day,last)));}
function warn(t){$('tnout').innerHTML='<div class="result warn"><div class="big">'+t+'</div></div>';}
$('tngo').addEventListener('click',function(){
  var out=$('tnout'),given=parseDay($('tngiven').value),n=$('tnlen').value,i;
  if(!given){warn('Please enter the date you will give the notice.');return;}
  if(given<parseDay('2026-05-01')){warn('This checker is for notices given on or after 1 May 2026. A notice given before then follows the older rules.');return;}
  var earliest=n==='2m'?addMonths(given,2):(n==='1m'?addMonths(given,1):addDays(given,28));
  var words=n==='2m'?'2 months':(n==='1m'?'1 month':'4 weeks');
  var dues=[];
  if(f.value==='m'){
    var day=parseInt($('tnday').value,10);
    if(!(day>=1&&day<=31)){warn('Please enter the day of the month your rent is due, from 1 to 31.');return;}
    for(i=0;i<5;i++)dues.push(dueIn(earliest.getUTCFullYear(),earliest.getUTCMonth()+i,day));
  }else{
    var step=f.value==='w'?7:(f.value==='f'?14:28),ref=parseDay($('tnref').value);
    if(!ref){warn('Please enter a date your rent is due.');return;}
    var k=Math.ceil(Math.round((earliest-ref)/86400000)/step);
    for(i=0;i<5;i++)dues.push(addDays(ref,(k+i)*step));
  }
  var c=[];
  dues.forEach(function(d){var b=addDays(d,-1);if(b>=earliest)c.push([b,'the day before your rent is due']);if(d>=earliest)c.push([d,'a day your rent is due']);});
  c.sort(function(a,b){return a[0]-b[0];});
  var h='<div class="result ok"><div class="big">Earliest day your tenancy can end: '+nice(c[0][0])+'</div>That is '+c[0][1]+'. Put this date, or one of the later ones below, in your notice.<ul>';
  h+='<li>Notice given on <b>'+nice(given)+'</b>. '+words.charAt(0).toUpperCase()+words.slice(1)+' from then is <b>'+nice(earliest)+'</b>.</li>';
  h+='<li>The notice has to end on a day rent is due or the day before, so the first day that works is <b>'+nice(c[0][0])+'</b>.</li>';
  h+='<li>Later dates that also work: <b>'+nice(c[1][0])+'</b> and <b>'+nice(c[2][0])+'</b>.</li>';
  h+='<li>You need to <b>keep paying rent</b> until the tenancy ends.</li>';
  if(n!=='2m')h+='<li><b>Only use '+words+'</b> if your landlord has agreed it in writing, or your tenancy began before 1 May 2026 and your tenancy agreement gives that shorter notice. Otherwise use 2 months.</li>';
  h+='<li>This checker counts carefully: '+(n==='4w'?'28 days':'to the same day of the month, '+words+' later')+'. The government guidance does not spell out the count to the day, so do not cut it finer than this.</li>';
  h+='</ul></div>';
  out.innerHTML=h;out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The rule in short</h2>
<ul>
<li>A tenant can end an assured periodic tenancy by giving <b>2 months' notice</b>.</li>
<li>The notice must be <b>in writing</b>, for example by letter, email or text.</li>
<li>It must end <b>on a day when the rent is due, or the day before</b>.</li>
<li>You can give it <b>at any point</b>. Tenancies no longer have an end date, so there is no fixed term to wait out.</li>
<li>You need to <b>keep paying rent</b> during the notice period.</li>
</ul>
<p>Landlords: see <a href="../reply-to-tenant-notice-to-leave/">when a tenant gives notice</a> for your side of it.</p>

<h2>Which day should the notice end on?</h2>
<ul>
<li>Count 2 months from the day you give the notice.</li>
<li>Then move forward to the next day your <b>rent is due</b>, or the <b>day before</b> it.</li>
<li><b>Example:</b> rent is due on the 1st of each month and you give notice on 10 January. Two months takes you to 10 March. The next day before rent is due is 31 March, so the tenancy can end on 31 March or on 1 April.</li>
<li>Giving notice just before a rent day keeps the wait as short as it can be.</li>
</ul>

<h2 id="shorter">Can I give less than 2 months?</h2>
<ul>
<li><b>Yes, if your landlord agrees in writing.</b> You and your landlord can agree a shorter notice period, or agree to end the tenancy earlier.</li>
<li><b>Your landlord cannot ask for more than 2 months.</b></li>
<li>If your tenancy agreement does not say how much notice to give, it is <b>2 months</b>.</li>
<li>You can move out early without paying rent for the rest of the notice period <b>only if your landlord agrees</b>.</li>
</ul>

<h2>If your tenancy started before 1 May 2026</h2>
<p>Older tenancies became assured periodic tenancies on 1 May 2026. The government's guide for landlords says the notice a tenant gives depends on what the old agreement says:</p>
<ul>
<li><b>A rolling tenancy from the start:</b> the notice period in the tenancy agreement still applies.</li>
<li><b>A fixed term with an end date on or after 1 May 2026:</b> the notice period in the tenancy agreement still applies.</li>
<li><b>A fixed term that ended before 1 May 2026:</b> if the agreement says what happens after the fixed term, its notice period usually still applies. If it says nothing, use the 2 months rule above.</li>
<li><b>It can only help you.</b> If the agreement says you need only give one month's notice, you do not need to give more. A landlord cannot ask for more than 2 months.</li>
<li>A valid notice you gave <b>before 1 May 2026</b> still applies.</li>
</ul>

<h2>Joint tenancies</h2>
<ul>
<li>One joint tenant can <b>usually end the joint tenancy</b> without the agreement of the other tenants.</li>
<li>A <b>shorter notice period</b> needs the landlord and all the other joint tenants to agree.</li>
<li>If the tenant who gave notice wants to <b>stay after all</b>, the landlord and the other joint tenants must agree. If they do not, the tenancy ends.</li>
<li>So talk to the people you live with before anyone gives notice. If a housemate has given notice and you want to stay, speak to the landlord early and get advice from {ADVICE}.</li>
</ul>

<h2>If you change your mind</h2>
<ul>
<li>After giving notice you can <b>only stay if your landlord agrees in writing</b>.</li>
<li>If the landlord does not agree, the tenancy <b>ends as planned</b>.</li>
</ul>

<h2>How to give the notice</h2>
<ul>
<li>A <b>letter, email or text</b> all count. The government's guide says a landlord cannot tell a tenant how they should give their notice.</li>
<li>The guidance does not mention a special form. A short message is enough, for example: <i>"I am giving notice to end my tenancy of [address]. The tenancy will end on [date]."</i></li>
<li>Our tips: put the date on it, send it to the landlord or agent you normally deal with, and keep a copy or a photo that shows when it was sent.</li>
</ul>

<h2>Who this covers</h2>
<ul>
<li><b>Private renting in England.</b></li>
<li>Different rules apply if you rent from a <b>housing association or local council</b>, live in <b>student halls of residence</b>, or are a <b>lodger</b>.</li>
</ul>

<h2>What the official pages do not say</h2>
<ul>
<li>Exactly how the 2 months is counted to the day, and when a notice sent by post counts as given. This is why the checker counts carefully and why it is worth allowing a few extra days.</li>
<li>What happens to rent you have already paid for days after the tenancy ends.</li>
<li>What happens if you are still living there after the date in your own notice.</li>
</ul>
<p>If any of these matter to you, get free advice from {ADVICE} before you give notice.</p>

<h2>If you are a landlord</h2>
<ul>
<li>The most notice you can ask a tenant for is <b>2 months</b>.</li>
<li>You <b>cannot tell the tenant how</b> to give notice. A letter, email or text is enough.</li>
<li>A shorter notice period, or an earlier end, has to be <b>agreed in writing</b>.</li>
<li>If the tenant changes their mind, they can stay <b>only if you agree in writing</b>.</li>
<li>Want the home back yourself? See the <a href="../eviction-notice-checker/">eviction notice checker</a> for the notice a landlord must give.</li>
</ul>
""",
        "faq": [("How much notice does a tenant have to give in England?",
                 "2 months, in writing. Since 1 May 2026 a private tenant can end an assured periodic tenancy by giving 2 months' notice that ends on a day when the rent is due or the day before. A shorter time can be agreed in writing with the landlord."),
                ("Can my landlord make me give more than 2 months' notice?",
                 "No. The government's guide for landlords says the maximum notice a landlord can ask a tenant for is 2 months."),
                ("Can I give notice to my landlord by text or email?",
                 "Yes. The notice must be in writing, and the government gives letter, email and text as examples. A landlord cannot tell a tenant how they should give their notice."),
                ("Can I give 1 month's notice?",
                 "Only if a shorter notice period is agreed in writing with your landlord, or your tenancy began before 1 May 2026 and your tenancy agreement's shorter notice period still applies. Otherwise it is 2 months."),
                ("Do I have to pay rent during my notice period?",
                 "Yes. You need to keep paying rent during the notice period. You can move out early without paying rent for the rest of it only if your landlord agrees."),
                ("Can I take back my notice if I change my mind?",
                 "Only if your landlord agrees in writing. If the landlord does not agree, the tenancy ends as planned."),
                ("Am I still tied in until the end of my fixed term?",
                 "Tenancies can no longer have an end date. The government's guide for landlords says tenants can give 2 months' notice to end the tenancy at any point, unless a shorter notice period has been agreed.")],
        "sources": [(SRC_TENANTS, "Renters' Rights Act: overview for tenants"),
                    (SRC_LEAVE, "If your tenant wants to leave"),
                    (SRC_BEFORE, "If the tenancy started before 1 May 2026"),
                    (SRC_ENDING, "Ending a tenancy")],
    },
    {
        "path": "landlord-register/",
        "short": "Landlord register",
        "card": "When your region opens, the 3-month window to sign up, the £65 a year fee for each home and what you need to hand.",
        "title": "Landlord register England: when to sign up, dates and £65 fee",
        "desc": "England's Register your rental property service opens on 15 December 2026. See the sign-up dates for all 9 regions, work out the first-year fee, and check what a landlord needs.",
        "h1": "Landlord register in England: when do I have to sign up?",
        "lead": "England's new \"Register your rental property\" service opens on 15 December 2026, starting in the West Midlands and then moving region by region. Each region gets a 3-month window, and every private landlord must be registered from 15 November 2027.",
        "facts": [("Opens", "15 December 2026, West Midlands first"),
                  ("Time to sign up", "A 3-month window for each region"),
                  ("Fee", "£65 a year for each property, less in the first year"),
                  ("Not registering", "A penalty of up to £7,000")],
        "tool": """
<h2>Find your sign-up dates and first fee</h2>
<div class="card">
<label for="lrregion">Which region is the rented home in?
<span class="hint">Not sure? GOV.UK lists the region for every council. The link is under "Which region am I in?" below.</span></label>
<select id="lrregion"></select>
<label for="lrdate">Date you plan to register <span class="hint">Leave it empty to use the first day your region opens. The service does not open until 15 December 2026.</span></label>
<input type="date" id="lrdate" min="2026-12-15">
<label for="lrhomes">How many rented homes will you register that day?</label>
<input type="number" id="lrhomes" min="1" step="1" value="1" inputmode="numeric">
<button id="lrgo" type="button">Show my dates and fee</button>
</div>
<div id="lrout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var R=LR_REGIONS,sel=$('lrregion');
R.forEach(function(r,i){var o=document.createElement('option');o.value=i;o.textContent=r[0];sel.appendChild(o);});
var OPEN=parseDay('2026-12-15'),ALL=parseDay('2027-11-15');
function days(a,b){return Math.round((b-a)/86400000);}
function money(n){return '£'+n.toFixed(2);}
function fee(d){var renew=addMonths(d,12),len=days(d,renew),free=Math.max(0,Math.min(len,days(d,ALL)));return Math.floor(6500*(len-free)/len+1e-9)/100;}
$('lrgo').addEventListener('click',function(){
  var r=R[+sel.value],start=parseDay(r[1]),end=parseDay(r[2]),out=$('lrout'),now=parseDay(today());
  var d=parseDay($('lrdate').value)||start,n=Math.max(1,Math.floor(+$('lrhomes').value||1));
  if(d<OPEN){out.innerHTML='<div class="result warn"><div class="big">The service does not open until Tuesday 15 December 2026</div>Pick that day or a later one.</div>';return;}
  var h='',cls='ok',head;
  if(now<start){head=r[0]+' opens on '+nice(start);h+='Your 3-month window has not started yet. It runs from <b>'+nice(start)+'</b> to the end of <b>'+nice(end)+'</b>.';}
  else if(now<=end){var left=days(now,end);cls=left<=14?'warn':'ok';head=r[0]+' is open now. Register by the end of '+nice(end);h+=(left===0?'<b>Today is the last day.</b>':'You have <b>'+left+' day'+(left===1?'':'s')+'</b> left, counting from today.');}
  else{cls='bad';head='The window for '+r[0]+' closed on '+nice(end);h+='A landlord with a rented home in this region should already be registered. Register as soon as you can. The local council may take action against a landlord who has not registered.';}
  var f=fee(d);
  h+='<ul>';
  if(d>end)h+='<li><b>The date you picked is after your region\\'s last day</b>, '+nice(end)+'.</li>';
  else if(d<start)h+='<li>You picked a date before your region opens. The government says you <b>can register early</b>, for example to register homes in several regions together.</li>';
  h+='<li>Rough fee if you register on '+nice(d)+': <b>'+money(f)+' for each home</b>'+(n>1?', so about <b>'+money(Math.floor(f*n*100+1e-6)/100)+'</b> for '+n+' homes':'')+'.</li>';
  if(f<65)h+='<li>That is less than £65 because days before 15 November 2027 are not charged for.</li>';
  h+='<li>Your first yearly renewal would be on <b>'+nice(addMonths(d,12))+'</b>, when the full <b>£65 for each home</b> is due.</li>';
  h+='<li>This is a rough figure from the sum the government has published. The service works out the real fee when you pay. A home you add on a later day is worked out differently.</li>';
  h+='</ul>';
  out.innerHTML='<div class="result '+cls+'"><div class="big">'+head+'</div>'+h+'</div>';
});
})();
""",
        "body": f"""
<h2>Sign-up dates for every region</h2>
<p>The service is opening one region at a time. A landlord must register every occupied rented home in a region <b>by that region's last day</b>.</p>
<div class="tablewrap"><table>
<thead><tr><th>Region</th><th>Opens</th><th>Last day to register</th></tr></thead>
<tbody>
{LR_ROWS}
</tbody>
</table></div>
<ul>
<li>You <b>can register before your region opens</b>, as long as the service itself is open. So a landlord with homes in several regions can register them all at once.</li>
<li>All landlords are required to be registered from <b>15 November 2027</b>.</li>
</ul>

<h3 id="which-region">Which region am I in?</h3>
<ul>
<li>The region depends on the <b>council area the rented home is in</b>, not where the landlord lives.</li>
<li>First <a href="https://www.gov.uk/find-local-council" rel="noopener">find the home's council with its postcode on GOV.UK</a>.</li>
<li>Then look that council up in the list "Regions of England and their local councils", which is linked from the <a href="{SRC_REGISTER}" rel="noopener">government's guidance for landlords</a>.</li>
</ul>

<h2>Who has to register</h2>
<ul>
<li><b>Private landlords</b> renting out a home in England that is lived in by tenants on an assured or regulated tenancy.</li>
<li><b>Organisations</b> that act as private landlords.</li>
<li><b>Every joint landlord.</b> One of them registers the home and invites the others to it.</li>
<li><b>Part-owners</b> who are entitled to possession of the home, even if they are not named as a landlord on the tenancy agreement.</li>
<li>If you use a <b>letting agent</b>, you must still start the registration yourself and you are responsible for it. The agent can add tenancy and safety information later.</li>
<li>The guidance gives one exception: tenancies that count as <b>supported exempt accommodation</b>.</li>
<li>During the roll-out, up to 14 November 2027, you only have to register homes that are <b>let now or become let</b> in that time. Later on, an empty home will have to be registered before it is advertised.</li>
</ul>

<h2>What it costs</h2>
<ul>
<li><b>£65 a year for each property.</b> There is no VAT on it.</li>
<li>You pay when you register each property, then <b>once a year</b> to keep it on the service.</li>
<li><b>Registering yourself as a landlord is free.</b> So is updating your details or a property's details.</li>
<li><b>The first payment is smaller during the roll-out.</b> Days before 15 November 2027 are not charged for. The government's own examples: about <b>£5.34</b> for a property registered on 15 December 2026, and about <b>£39.60</b> for one registered on 25 June 2027.</li>
<li>Your <b>renewal date</b> for all your properties is one year from the day you registered your first one.</li>
<li>The government says the fee is <b>tax-deductible</b>.</li>
</ul>

<h2>What you need to hand</h2>
<ul>
<li><b>Your own details</b> and contact information.</li>
<li><b>The property's details</b>, such as the address, the number of bedrooms and whether it is let at the moment.</li>
<li><b>A correspondence address</b> in England or Wales.</li>
<li><b>Contact details</b> for any managing agent, superior landlord and freeholder.</li>
<li>Evidence of the <b>gas safety certificate</b>, if the home has a gas supply.</li>
<li>Evidence of the <b>electrical safety certificate</b>.</li>
<li>Evidence of the <b>Energy Performance Certificate</b>. See <a href="../energy-performance-certificate-rented-home/">the EPC for a rented home</a>.</li>
<li><b>Information about the tenancy</b>, including the rent.</li>
<li>Any <b>licences</b>, such as a house in multiple occupation (HMO) licence.</li>
</ul>
<p>You can give the certificates and tenancy information when you register, or within <b>28 days</b> afterwards. If they are still missing after 28 days, the property's registration may be switched off.</p>

<h2>How to register</h2>
<ul>
<li>You sign in with <b>GOV.UK One Login</b>.</li>
<li>If you cannot get online, you can ask for a <b>paper application</b> once the service is live.</li>
<li>When you have paid, you are given a <b>rental property number</b>.</li>
<li>Putting landlord and property numbers on adverts is <b>not required yet</b>. The government says it will be in future and that it will update its guidance first.</li>
<li>When this page was checked, the guidance did not yet give the web address of the sign-up page. Start from the <a href="{SRC_REGISTER}" rel="noopener">guidance for landlords on GOV.UK</a> so you reach the real service.</li>
</ul>

<h2>If you do not register</h2>
<ul>
<li>A penalty of <b>up to £7,000</b> for failing to register yourself and your property.</li>
<li>A penalty of <b>up to £40,000</b> for knowingly or recklessly giving false or misleading information.</li>
<li>The <b>local council</b> may take enforcement action.</li>
<li>From 15 December 2026, and only once the window for their area has opened, <b>tenants can apply for a rent repayment order</b> if a landlord knowingly or recklessly gave the service false or misleading information, or kept breaking certain rules of the service. The First-tier Tribunal decides these.</li>
</ul>

<h2>If you are a tenant</h2>
<ul>
<li><b>You do not have to do anything.</b> Registering is the landlord's job.</li>
<li><b>You cannot look your landlord up yet.</b> The guidance says landlord and property information is not shared publicly for now, but some may be in future. The government has said tenants will be able to see whether their landlord has signed up. It has not given a date.</li>
<li><b>Had a notice?</b> Check the dates with the <a href="../eviction-notice-checker/">eviction notice checker</a>, and get free advice from {ADVICE}.</li>
</ul>
""",
        "faq": [("When does the landlord register open in England?",
                 "The Register your rental property service opens on 15 December 2026, starting in the West Midlands. It then opens one region at a time, finishing with the South West on 15 August 2027."),
                ("How long do landlords have to register?",
                 "Each region has a 3-month registration period. For example, the West Midlands runs from 15 December 2026 to 14 March 2027. All landlords are required to be registered from 15 November 2027."),
                ("How much does it cost to register a rental property?",
                 "£65 a year for each property, with no VAT. Registering yourself as a landlord is free. During the roll-out the first payment is reduced, because days before 15 November 2027 are not charged for."),
                ("What is the fine for not registering as a landlord?",
                 "The government's guidance says a landlord may face a penalty of up to £7,000 for failing to register themselves and their property, and up to £40,000 for knowingly or recklessly giving false or misleading information."),
                ("Do I have to register if I use a letting agent?",
                 "Yes. The landlord must start the registration and is responsible for meeting the requirements. A letting agent can supply tenancy and health and safety information afterwards."),
                ("Does the landlord register cover Wales, Scotland or Northern Ireland?",
                 "No. This service is for privately let properties in England. The other nations have their own rules.")],
        "sources": [(SRC_REGISTER, "Register your rental property service: guidance for landlords"),
                    (SRC_REGISTER_NEWS, "Stronger protections and greater confidence for renters")],
    },
    {
        "path": "section-21-notice-still-valid/",
        "short": "Old \"no-fault\" section 21 notices",
        "card": "Whether a section 21 notice given before 1 May 2026 can still be used, and the 31 July 2026 court deadline.",
        "title": "Is my section 21 notice still valid after 1 May 2026? (England)",
        "desc": "Plain-English guide to old section 21 no-fault notices in England. The 31 July 2026 court deadline, what happens if the landlord applied in time, and a free quick check.",
        "h1": "Is my section 21 notice still valid?",
        "lead": "\"No-fault\" section 21 evictions ended in England on 1 May 2026. A landlord who gave a section 21 notice before that day had until 31 July 2026 at the latest to apply to court. If they did not, it is too late to use that notice.",
        "facts": [("New section 21 notices", "Cannot be given on or after 1 May 2026"),
                  ("Last day to apply to court", "31 July 2026, or the day the notice ran out if that was earlier"),
                  ("Applied in time", "The court case carries on until it is finished"),
                  ("Did not apply in time", "Too late to use that notice. The landlord has to start again under the new rules")],
        "tool": """
<h2>Quick check for an old notice</h2>
<div class="card">
<label for="s21given">Date the section 21 notice was given
<span class="hint">The day the tenant received it.</span></label>
<input type="date" id="s21given">
<label for="s21court">Did the landlord apply to court on or before 31 July 2026?
<span class="hint">If they did, the court will have sent you papers about the claim.</span></label>
<select id="s21court"><option value="no">No</option><option value="yes">Yes</option><option value="unsure">I am not sure</option></select>
<button id="s21go" type="button">Check the notice</button>
</div>
<div id="s21out" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('s21go').addEventListener('click',function(){
  var given=parseDay($('s21given').value),c=$('s21court').value,out=$('s21out'),h;
  if(!given){out.innerHTML='<div class="result warn"><div class="big">Please enter the date the notice was given.</div></div>';return;}
  if(given>=parseDay('2026-05-01')){
    h='<div class="result bad"><div class="big">A section 21 notice could not be given on that date</div>Landlords have not been able to give section 21 notices since 1 May 2026. A landlord who wants the home back now has to give a notice on Form 3A that names a legal reason.<ul><li>Get free advice before you do anything.</li><li><a href="../eviction-notice-checker/">Check a Form 3A notice with the eviction notice checker</a>.</li></ul></div>';
  }else if(c==='yes'){
    h='<div class="result warn"><div class="big">The court case can carry on</div>The notice was given before 1 May 2026 and the landlord applied to court in time, so the case continues until it is finished.<ul><li>You can still check whether the notice was valid, and say so on the defence form if it was not.</li><li>The defence form has to go back within 14 days of the claim form being served.</li><li>Get free legal advice straight away. The Housing Loss Prevention Advice Service is free.</li></ul></div>';
  }else if(c==='no'){
    h='<div class="result"><div class="big">It is too late for the landlord to use this notice</div>The last day to apply to court with a section 21 notice was 31 July 2026, or the day the notice ran out if that was earlier.<ul><li>The landlord cannot use this notice to get a possession order now.</li><li>To ask you to leave, they would have to start again with a Form 3A notice that names a legal reason.</li><li>You do not have to leave because of the old notice.</li></ul></div>';
  }else{
    h='<div class="result warn"><div class="big">Find out whether a court claim was started</div>Everything turns on whether the landlord applied to court on or before 31 July 2026.<ul><li>If they did, the case carries on. You should have had court papers, with a defence form to send back.</li><li>If they did not, it is too late to use the notice.</li><li>If you are unsure, ask Shelter, Citizens Advice or your council\\'s housing team to help you check.</li></ul></div>';
  }
  out.innerHTML=h;out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The short answer</h2>
<ul>
<li><b>No new section 21 notices.</b> Since 1 May 2026 a landlord cannot give a section 21 notice, for old tenancies or new ones.</li>
<li><b>Old notices had a deadline.</b> A landlord who gave a section 21 notice before 1 May 2026 had to apply to court by <b>31 July 2026</b>, or by the day the notice ran out if that came first.</li>
<li><b>Missed the deadline?</b> It is too late to use the notice. The government's guide says landlords can no longer apply to court for a possession order using a section 21 notice.</li>
<li><b>Applied in time?</b> If the landlord asked the court to issue a claim on or before 31 July 2026, the case continues until it is finished.</li>
</ul>

<h2>If the landlord did apply to court in time</h2>
<ul>
<li><b>You can still check the notice was valid.</b> The government's guide for tenants lists things to check. They include: the notice was on <b>Form 6A</b>, it gave <b>at least 2 months</b>, and it was given <b>more than 4 months after you moved in</b>.</li>
<li>The guide also lists the <b>deposit</b> being protected, a <b>gas safety certificate</b>, an <b>energy performance certificate</b>, the <b>"How to rent" guide</b> and any <b>licence</b> the home needs.</li>
<li><b>Send back the defence form.</b> It has to be returned within <b>14 days</b> of the claim form being served. You can say on it if you think the notice was not valid.</li>
<li><b>You can ask for more time.</b> In a section 21 case the court can delay the date you have to leave by <b>up to 6 weeks</b> if leaving would cause exceptional hardship.</li>
<li><b>A possession order means you legally have to leave.</b> If you do not, the landlord can ask bailiffs to evict you. You usually get at least 14 days' warning of the date.</li>
</ul>

<h2>If the landlord did not apply in time</h2>
<ul>
<li>The old notice <b>cannot be used</b> to get a possession order.</li>
<li>A landlord who still wants the home back has to <b>start again under the new rules</b>. That means a notice on <b>Form 3A</b> that names one of the legal reasons, each with its own notice period.</li>
<li>It is <b>against the law</b> for a landlord to harass a tenant or force them out without following the legal process.</li>
</ul>

<h2>What about an old section 8 notice?</h2>
<ul>
<li>A section 8 notice given before 1 May 2026 also had a cut-off. The landlord had to apply to court within <b>12 months of giving the notice, or by 31 July 2026</b>, whichever came first.</li>
<li>Different timing can apply if the tenant is in a debt "breathing space". Get advice if that is you.</li>
</ul>

<h2>If you are a tenant</h2>
<ul>
<li><b>Do not leave just because an old notice says so.</b> Check first whether a court claim was started in time.</li>
<li><b>Open any court papers straight away</b> and note the date they arrived.</li>
<li><b>Get free advice.</b> The government's guide names the Housing Loss Prevention Advice Service, {ADVICE}.</li>
<li><b>Worried about becoming homeless?</b> Contact your local council's housing team before you agree to leave.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>A section 21 notice can no longer start a court claim.</b> The last day to apply was 31 July 2026.</li>
<li><b>To get the home back now</b>, use Form 3A and one of the legal reasons. The <a href="../eviction-notice-checker/">eviction notice checker</a> shows the notice period for each one.</li>
<li><b>If your claim went in on time</b>, it carries on under the old process until it is finished.</li>
</ul>
""",
        "faq": [("Is a section 21 notice still valid in England?",
                 "Only if the landlord applied to court in time. A section 21 notice given before 1 May 2026 could be used to apply to court up to 31 July 2026, or until the notice ran out if that was earlier. After that it is too late to use it. No new section 21 notices can be given from 1 May 2026."),
                ("Can my landlord still give me a section 21 notice?",
                 "No. Since 1 May 2026 landlords in England cannot give section 21 notices, for existing tenancies or new ones. They have to use a notice that names a legal reason for eviction."),
                ("My landlord gave me a section 21 notice in April 2026 and never went to court. Do I have to leave?",
                 "The landlord had until 31 July 2026 at the latest to apply to court. If they did not, it is too late to use that notice. To ask you to leave they would have to start again with a new notice that names a legal reason."),
                ("What if my landlord applied to court before the deadline?",
                 "The case continues until it is finished. You can still check whether the notice was valid and say so on the defence form, which has to be returned within 14 days of the claim form being served. Get free legal advice as soon as you can."),
                ("What replaced section 21?",
                 "A landlord now has to give a notice on Form 3A that names one of the legal reasons for eviction, such as selling the home or rent arrears. Each reason has its own minimum notice period, and the tenant only has to leave if a court orders it.")],
        "sources": [(SRC_OLD_T, "Notices of possession served before 1 May 2026: a guide for tenants"),
                    (SRC_OLD_L, "Giving notice of possession to tenants before 1 May 2026"),
                    (SRC_TENANTS, "Renters' Rights Act: overview for tenants")],
    },
    {
        "path": "can-landlord-refuse-pet/",
        "short": "Asking to keep a pet",
        "card": "How to ask, the 28 days a landlord has to answer, and the reasons a landlord can and cannot give for saying no.",
        "title": "Can my landlord refuse a pet? The 28-day rule in England",
        "desc": "Plain-English guide to keeping a pet in a rented home in England after 1 May 2026. How to ask in writing, the landlord's 28 days to reply, fair and unfair reasons to refuse, and a free date check.",
        "h1": "Can my landlord refuse a pet?",
        "lead": "Since 1 May 2026 a tenant in England can ask to keep a pet, and the landlord cannot say no without a fair reason. The tenant has to ask in writing, and the landlord has 28 days to answer in writing.",
        "facts": [("How to ask", "In writing, with a description of the pet"),
                  ("Landlord's time to answer", "28 days, in writing"),
                  ("If the landlord asks for more details", "The rest of the 28 days, or 7 more days, whichever is later"),
                  ("If the answer is no", "The landlord should explain why, and the tenant can challenge it")],
        "tool": """
<h2>When should the landlord answer?</h2>
<div class="card">
<label for="petasked">Date you asked in writing</label>
<input type="date" id="petasked">
<label for="petinfo">Date you answered the landlord's questions (optional)
<span class="hint">Only fill this in if the landlord asked for more details about the pet.</span></label>
<input type="date" id="petinfo">
<button id="petgo" type="button">Work out the date</button>
</div>
<div id="petout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('petasked').value=today();
$('petgo').addEventListener('click',function(){
  var a=parseDay($('petasked').value),i=parseDay($('petinfo').value),out=$('petout');
  if(!a){out.innerHTML='<div class="result warn"><div class="big">Please enter the date you asked.</div></div>';return;}
  if(i&&i<a){out.innerHTML='<div class="result warn"><div class="big">The second date is before the first.</div>Please check the two dates.</div>';return;}
  var d28=addDays(a,28),due=d28,items=['28 days after you asked: <b>'+nice(d28)+'</b>'];
  if(i){var d7=addDays(i,7);items.push('7 days after you sent the extra details: <b>'+nice(d7)+'</b>');due=later(d28,d7);}
  var h='<div class="result"><div class="big">Answer due by about '+nice(due)+'</div>'+(i?'The landlord has the rest of the 28 days or 7 more days, whichever is later.':'The landlord has 28 days to answer in writing.')+'<ul><li>'+items.join('</li><li>')+'</li><li>This is a rough date. The government\\'s guide does not say exactly how the days are counted.</li><li>If the landlord asks for more details and you do not reply, they do not have to consider the request.</li></ul></div>';
  out.innerHTML=h;out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>How to ask</h2>
<ul>
<li><b>Ask in writing.</b></li>
<li><b>Describe the pet.</b> The government's guide gives examples: what type of animal it is, how big it is, and how much room it will need, for example if it lives in an enclosure.</li>
<li><b>Ask before the pet moves in.</b> A tenant who keeps a pet without permission may be breaking the tenancy agreement.</li>
<li><b>One request for each pet.</b> If you want another pet later, you have to ask again.</li>
</ul>

<h2>What the landlord has to do</h2>
<ul>
<li><b>Answer in writing within 28 days.</b></li>
<li><b>They can ask for more details</b> about the pet, as long as they ask within the 28 days.</li>
<li>Once the tenant has sent those details, the landlord has <b>the rest of the 28 days or an extra 7 days</b> to give a final answer, whichever is later.</li>
<li>If the tenant <b>does not reply</b> to a request for more details, the landlord does not have to consider the request.</li>
<li><b>If the answer is no, the landlord should explain why.</b></li>
<li><b>A yes cannot be taken back.</b> Once the landlord has agreed, they cannot change their mind or change the tenancy agreement.</li>
</ul>

<h2>Reasons that may be fair</h2>
<p>The government's guide says it may be reasonable to refuse when:</p>
<ul>
<li>another tenant has an <b>allergy</b></li>
<li>the home is <b>too small</b> for a large pet or for several pets</li>
<li>the pet is <b>illegal to own</b></li>
<li>the landlord is a leaseholder and <b>the freeholder does not allow pets</b></li>
</ul>

<h2>Reasons that are usually not fair</h2>
<p>The guide says it would usually be unreasonable for a landlord to refuse because they:</p>
<ul>
<li>do not like pets</li>
<li>have had problems with tenants' pets before, or had a past tenant whose pet damaged the home</li>
<li>have general worries about damage in the future</li>
<li>think a pet might put off future tenants</li>
<li>know the tenant needs an <b>assistance animal</b>, such as a guide dog</li>
</ul>

<h2>If the landlord says no</h2>
<ul>
<li>A tenant who thinks the refusal is unreasonable can <b>complain to the landlord</b>.</li>
<li>They can also <b>apply to a court</b>.</li>
<li>Get free advice first from {ADVICE}.</li>
</ul>

<h2>Damage, deposits and insurance</h2>
<ul>
<li>If a pet causes damage, the tenant should <b>talk to the landlord about how it will be repaired</b>.</li>
<li>The landlord can <b>keep money from the deposit</b> to cover repairs for pet damage.</li>
<li>The landlord may be able to <b>claim on insurance</b> if they or the tenant have a policy that covers it.</li>
<li>The landlord <b>cannot claim twice</b> for the same damage, for example from insurance and from the deposit.</li>
<li>The government's guide does not mention any extra deposit for a pet. See the <a href="../rent-in-advance-rules/">deposit limits</a>.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>Reply in writing within 28 days</b>, even if the answer is no.</li>
<li><b>Check your lease.</b> If you are a leaseholder you may need the freeholder's permission.</li>
<li><b>Give your reason</b> if you refuse, and make sure it is about this pet and this home.</li>
<li>What to put in each kind of reply: <a href="../reply-to-tenant-pet-request/">replying to a pet request</a>.</li>
<li><b>Problems later?</b> The guide says to speak to the tenant first to try to sort out any issue with the pet.</li>
</ul>
""",
        "faq": [("Can a landlord refuse a pet in England?",
                 "Only with a fair reason. Since 1 May 2026 a tenant can ask in writing to keep a pet and the landlord cannot refuse without a fair reason. Examples of reasons that may be fair are another tenant's allergy, a home that is too small for the pet, a pet that is illegal to own, or a freeholder who does not allow pets."),
                ("How long does a landlord have to reply to a pet request?",
                 "28 days, in writing. If the landlord asks for more details within that time, they then have the rest of the 28 days or an extra 7 days after getting the details, whichever is later."),
                ("What can I do if my landlord says no to a pet?",
                 "The landlord should explain why. If you think the refusal is unreasonable you can complain to the landlord or apply to a court. Get free advice from Shelter or Citizens Advice first."),
                ("Can my landlord change their mind after agreeing to a pet?",
                 "No. The government's guide says that once a landlord has agreed, they cannot change their mind or change the tenancy agreement, and the tenant can keep the pet."),
                ("Do I need to ask again for a second pet?",
                 "Yes. Each new pet needs its own written request.")],
        "sources": [(SRC_PETS, "If a tenant wants a pet to live with them"),
                    (SRC_TENANTS, "Renters' Rights Act: overview for tenants")],
    },
    {
        "path": "rent-in-advance-rules/",
        "short": "Rent in advance and deposits",
        "card": "The most a landlord can ask for before a tenancy starts: rent in advance, the holding deposit and the tenancy deposit, with a calculator.",
        "title": "How much rent in advance can a landlord ask for in England?",
        "desc": "Plain-English guide to rent in advance in England after 1 May 2026. No rent before signing, 1 month's rent at most after, deposit limits, and a free calculator.",
        "h1": "How much rent in advance can a landlord ask for?",
        "lead": "Since 1 May 2026 a landlord or letting agent in England cannot take any rent before the tenancy agreement is signed. After it is signed, the most they can usually ask for before the tenancy starts is one month's rent.",
        "facts": [("Before signing", "No rent at all"),
                  ("After signing, before the start date", "Usually 1 month's rent, or 28 days' rent if rent is not paid monthly"),
                  ("Holding deposit", "Up to 1 week's rent"),
                  ("Tenancy deposit", "Up to 5 weeks' rent, or 6 weeks' if the yearly rent is £50,000 or more")],
        "tool": """
<h2>Work out the limits for your rent</h2>
<div class="card">
<label for="advfreq">How often will the rent be paid?</label>
<select id="advfreq"><option value="m">Every month</option><option value="w">Every week</option><option value="f">Every 2 weeks</option><option value="q">Every 4 weeks</option></select>
<label for="advrent">Rent for each payment (£)</label>
<input type="number" id="advrent" min="0" step="0.01" inputmode="decimal">
<button id="advgo" type="button">Show the limits</button>
</div>
<div id="advout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function money(n){return '£'+n.toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
$('advgo').addEventListener('click',function(){
  var f=$('advfreq').value,r=parseFloat($('advrent').value),out=$('advout');
  if(!(r>0)){out.innerHTML='<div class="result warn"><div class="big">Please enter the rent.</div></div>';return;}
  var week=f==='m'?r*12/52:(f==='w'?r:(f==='f'?r/2:r/4));
  var year=week*52,adv=f==='m'?r:week*4,weeks=year>=50000?6:5;
  var h='<div class="result"><div class="big">Most rent in advance: '+money(adv)+'</div>That is '+(f==='m'?"one month's rent":"28 days' rent")+', and it can only be asked for after the tenancy agreement is signed.<ul>'
    +'<li>Rent before signing: <b>£0.00</b>. None can be asked for or taken.</li>'
    +'<li>Holding deposit: up to about <b>'+money(week)+'</b> (1 week\\'s rent).</li>'
    +'<li>Tenancy deposit: up to about <b>'+money(week*weeks)+'</b> ('+weeks+' weeks\\' rent, because the yearly rent is '+(weeks===6?'£50,000 or more':'under £50,000')+').</li>'
    +'<li>The weekly figures are rounded. There are exceptions for some council-arranged, social and supported housing.</li></ul></div>';
  out.innerHTML=h;out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Before the tenancy agreement is signed</h2>
<ul>
<li>A landlord or letting agent <b>must not ask for, encourage or accept any rent</b> before both sides have signed the tenancy agreement.</li>
<li>They <b>can</b> ask for a <b>holding deposit</b> of up to one week's rent, to reserve the home while checks are done. See <a href="../holding-deposit-rules/">the holding deposit rules</a>.</li>
<li>They <b>can</b> ask for a <b>tenancy deposit</b>: up to 5 weeks' rent if the rent for the year is under £50,000, or up to 6 weeks' rent if it is £50,000 or more.</li>
</ul>

<h2>After signing, before the tenancy starts</h2>
<ul>
<li>If rent will be paid <b>monthly</b>, the most a landlord can usually ask for is <b>one month's rent</b>.</li>
<li>If rent will <b>not</b> be paid monthly, the most is usually <b>28 days' rent</b>.</li>
</ul>

<h2>When a landlord can ask for more</h2>
<p>The government's guide gives two cases where more than one month's or 28 days' rent can be asked for:</p>
<ul>
<li>the tenancy was <b>arranged by the local council</b> because the tenant was legally homeless</li>
<li>the home will be let as <b>social or supported housing</b></li>
</ul>

<h2>If a landlord or agent breaks the rule</h2>
<ul>
<li>They can be <b>reported to the local council</b>, which can investigate.</li>
<li>The council <b>can ask them to pay the money back</b>.</li>
</ul>

<h2>The deposit must be protected</h2>
<ul>
<li>A landlord must keep a tenant's deposit safe in a <b>government-approved tenancy deposit protection scheme</b>.</li>
<li>It must be protected <b>within 30 days</b> of being received. See <a href="../tenancy-deposit-protection-rules/">protecting a tenancy deposit</a> for the steps and a date tool.</li>
<li>This matters later too. A court only makes a possession order if the deposit has been dealt with properly. See the <a href="../eviction-notice-checker/">eviction notice checker</a>.</li>
</ul>

<h2>If you are a tenant</h2>
<ul>
<li><b>Do not pay rent before you sign.</b> A landlord or agent is not allowed to ask.</li>
<li><b>Asked for 6 or 12 months up front?</b> After signing, the usual limit is one month's rent.</li>
<li><b>Keep the advert, messages and receipts.</b> They help if you report it to the council.</li>
<li><b>Get free advice</b> from {ADVICE}.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>Take no rent until the agreement is signed</b> by you and the tenant. This covers your letting agent too.</li>
<li><b>Ask for no more than one month's rent</b> (or 28 days' rent) before the start date.</li>
<li><b>Keep deposits within the limits</b> and protect the tenancy deposit in an approved scheme.</li>
</ul>
""",
        "faq": [("How much rent in advance can a landlord ask for in England?",
                 "Nothing before the tenancy agreement is signed. After it is signed and before the tenancy starts, the most a landlord can usually ask for is one month's rent if rent is paid monthly, or 28 days' rent if it is not."),
                ("Can a landlord ask for 6 months' rent up front?",
                 "Usually not. Since 1 May 2026 the usual limit is one month's rent (or 28 days' rent), and only after the agreement is signed. The government's guide gives exceptions for tenancies arranged by a council for someone who was legally homeless, and for social or supported housing."),
                ("Can a letting agent take rent before I sign?",
                 "No. A landlord or letting agent must not ask for, encourage or accept rent before both sides have signed the tenancy agreement. They can ask for a holding deposit of up to one week's rent and a tenancy deposit."),
                ("How much deposit can a landlord take?",
                 "Up to 5 weeks' rent if the rent for the year is under £50,000, or up to 6 weeks' rent if it is £50,000 or more. A holding deposit can be up to one week's rent. The tenancy deposit must be protected in a government-approved scheme."),
                ("What can I do if I was asked for rent before signing?",
                 "You can report the landlord or agent to your local council. The council can investigate and can ask them to pay the money back.")],
        "sources": [(SRC_ADVANCE, "Rent in advance and deposits"),
                    (SRC_TENANTS, "Renters' Rights Act: overview for tenants")],
    },
    {
        "path": "tenancy-deposit-protection-rules/",
        "short": "Protecting a tenancy deposit",
        "card": "The 30 days a landlord has to protect a deposit and tell the tenant, what a court can order if they do not, and a tool that finds the last day.",
        "title": "Tenancy deposit protection in England: the 30-day rule",
        "desc": "Plain-English guide to tenancy deposit protection in England. Protect the deposit within 30 days, the 10 things to tell the tenant, up to 3 times the deposit if you do not, and a free date tool.",
        "h1": "Tenancy deposit protection: the 30-day rule",
        "lead": "A private landlord in England who takes a deposit must put it in a government-approved scheme within 30 days of getting it, and has the same 30 days to give the tenant a set list of details. A landlord who does not can be ordered to pay the tenant up to 3 times the deposit, and for most reasons a court will not order the tenant to leave.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Protect the deposit", "Within 30 days of getting it"),
                  ("Tell the tenant the details", "Within 30 days of getting the deposit"),
                  ("Give it back", "Within 10 days of both sides agreeing the amount"),
                  ("If it was not protected", "A court can order up to 3 times the deposit")],
        "tool": """
<h2>Find the last day to protect a deposit</h2>
<div class="card">
<label for="depgot">Date the deposit was received
<span class="hint">The day the landlord or letting agent got the money.</span></label>
<input type="date" id="depgot">
<label for="depagreed">Date you both agreed how much will be returned
<span class="hint">Only at the end of a tenancy. Leave empty if it has not ended.</span></label>
<input type="date" id="depagreed">
<button id="depgo" type="button">Show the dates</button>
</div>
<div id="depout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('depgo').addEventListener('click',function(){
  var got=parseDay($('depgot').value),agreed=parseDay($('depagreed').value),out=$('depout'),now=parseDay(today()),h='';
  if(!got&&!agreed){out.innerHTML='<div class="result warn"><div class="big">Please enter a date.</div></div>';return;}
  if(got&&got>now){out.innerHTML='<div class="result warn"><div class="big">That date is in the future.</div>Enter the day the deposit was received.</div>';return;}
  if(got&&agreed&&agreed<got){out.innerHTML='<div class="result warn"><div class="big">Please check the dates.</div>The date you agreed the amount is before the date the deposit was received.</div>';return;}
  if(got){
    var last=addDays(got,30),left=Math.round((last-now)/86400000);
    if(left>=0){
      h+='<div class="result"><div class="big">Last day: '+nice(last)+'</div>That is 30 days after the deposit was received. By then the deposit must be in an approved scheme <b>and</b> the tenant must have been given the details listed below. '
        +(left===0?'<b>That is today.</b>':'There '+(left===1?'is <b>1 day</b>':'are <b>'+left+' days</b>')+' left.')
        +'<ul><li>Do not leave it to the last day.</li>'
        +'<li>The 30 days are our own count from the day the deposit was received. GOV.UK says "within 30 days of getting it" and does not say how to count the days.</li></ul></div>';
    }else{
      h+='<div class="result warn"><div class="big">The 30 days ended on '+nice(last)+'</div>That was '+(-left)+' day'+(left===-1?'':'s')+' ago. If the deposit is not in an approved scheme, or the tenant has not been given the details, the tenant can apply to the county court.'
        +'<ul><li>The court can order the deposit to be repaid, or paid into a scheme within 14 days.</li>'
        +'<li>The court may also order the landlord to pay the tenant <b>up to 3 times the deposit</b>.</li>'
        +'<li>For most reasons, a court only makes a possession order once the deposit has been dealt with properly. See "If you want the home back" below.</li>'
        +'<li>GOV.UK does not say what happens when a deposit is protected late. Get legal advice.</li></ul></div>';
    }
  }
  if(agreed){
    if(agreed>now){h+='<div class="result warn"><div class="big">The agreed date is in the future.</div>Enter the day you both agreed the amount.</div>';}
    else{var back=addDays(agreed,10);
    h+='<div class="result"><div class="big">Deposit back by: '+nice(back)+'</div>That is 10 days after you both agreed how much will be returned. GOV.UK says the landlord must return the deposit "within 10 days of you both agreeing how much you\\'ll get back". The 10 days are our own count from the day of the agreement.</div>';}
  }
  out.innerHTML=h;out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Who must protect a deposit</h2>
<ul>
<li>GOV.UK says a landlord <b>must put the deposit in a government-approved tenancy deposit scheme</b> if the home is rented on an <b>assured periodic tenancy</b>. That is the usual kind of private tenancy in England: it replaced the assured shorthold tenancy on 1 May 2026.</li>
<li>GOV.UK says the <b>landlord or letting agent</b> must do this.</li>
<li>It still applies when <b>someone else paid the deposit</b>, such as the tenant's parents or a rent deposit scheme.</li>
<li>A deposit must be <b>money</b>. The government's guide for landlords says it is illegal to take a deposit in any other form, and that anything taken must be given back before a court will order possession.</li>
</ul>

<h2>The three approved schemes</h2>
<p>GOV.UK lists three schemes for England and Wales:</p>
<ul>
<li><a href="https://www.depositprotection.com/" rel="noopener">Deposit Protection Service</a></li>
<li><a href="https://www.mydeposits.co.uk/" rel="noopener">MyDeposits</a></li>
<li><a href="https://www.tenancydepositscheme.com/" rel="noopener">Tenancy Deposit Scheme</a></li>
</ul>
<p>Scotland and Northern Ireland have their own schemes and rules. This page covers England.</p>

<h2>The 30 days</h2>
<ul>
<li>The deposit must be put in a scheme <b>within 30 days of getting it</b>.</li>
<li>The clock starts when the deposit is <b>received</b>, not when the tenant moves in.</li>
<li>A <b>holding deposit</b> does not have to be protected. Once the person becomes a tenant, GOV.UK says the holding deposit <b>becomes a deposit, which must be protected</b>.</li>
</ul>

<h2>The 10 things to tell the tenant</h2>
<p>Once the landlord has the deposit, they have 30 days to tell the tenant:</p>
<ol>
<li>the address of the rented home</li>
<li>how much deposit was paid</li>
<li>how the deposit is protected</li>
<li>the name and contact details of the scheme and of its dispute resolution service</li>
<li>the landlord's or letting agency's name and contact details</li>
<li>the name and contact details of anyone else who paid the deposit</li>
<li>why the landlord would keep some or all of the deposit</li>
<li>how to apply to get the deposit back</li>
<li>what to do if the tenant cannot get hold of the landlord at the end of the tenancy</li>
<li>what to do if there is a dispute over the deposit</li>
</ol>
<p>Protecting the deposit is only half the job. Give the tenant this list in writing and keep proof of the day you gave it.</p>

<h2>How much deposit you can take</h2>
<ul>
<li><b>Up to 5 weeks' rent</b> if the rent for the year is less than £50,000.</li>
<li><b>Up to 6 weeks' rent</b> if the rent for the year is £50,000 or more.</li>
<li>A holding deposit can be up to one week's rent.</li>
</ul>
<p>Work out the limits for your rent with the tool on <a href="../rent-in-advance-rules/">rent in advance and deposits</a>.</p>

<h2>If the deposit is not protected</h2>
<ul>
<li>The tenant can <b>apply to the local county court</b>. GOV.UK names Form N208 and gives the court fee as <b>£387</b>, which the tenant can claim back from the landlord if they win.</li>
<li>If the court finds the deposit was not protected, it can order the landlord to <b>repay it</b>, or to <b>pay it into a scheme within 14 days</b>.</li>
<li>The court may also order the landlord to pay the tenant <b>up to 3 times the deposit</b>, within 14 days of the order.</li>
<li>GOV.UK also says the court may decide the tenant <b>will not have to leave</b> when the tenancy ends.</li>
<li>GOV.UK tells tenants it can be quicker and cheaper to <b>write to the landlord first</b>, and that a landlord may offer to pay the deposit back to avoid legal costs.</li>
</ul>

<h2 id="possession">If you want the home back</h2>
<p>The government's guide for landlords says a court will only give a possession order if one or more of these has happened:</p>
<ul>
<li>the deposit was put into a government-approved scheme, the scheme's requirements were met and the tenant was given the correct information</li>
<li>the deposit has been returned to the tenant, in full or with deductions the tenant agreed to</li>
<li>the tenant challenged the landlord in court over the deposit rules, and the case has been decided, settled or withdrawn</li>
</ul>
<p>These rules <b>do not apply to grounds 7A or 14</b>, the two reasons for antisocial behaviour. For every other reason, check the deposit is in order before you start. See <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a> and the <a href="../eviction-notice-checker/">eviction notice checker</a>.</p>

<h2>At the end of the tenancy</h2>
<ul>
<li>The landlord must return the deposit <b>within 10 days of both sides agreeing</b> how much the tenant gets back.</li>
<li>If there is a dispute, the deposit <b>stays protected in the scheme</b> until it is sorted out.</li>
<li>Each scheme has a <b>free dispute resolution service</b>. Nobody has to use it, and it only goes ahead if both sides agree. Both are asked for evidence, and the decision is <b>final</b>.</li>
<li>Landlords: see <a href="../deposit-deductions-and-disputes/">deposit deductions and disputes</a> for what can come off and the evidence you need.</li>
<li>A tenant who cannot contact the landlord can <b>raise a dispute with the scheme</b> to get the deposit back. GOV.UK warns there may be a time limit, so contact the scheme quickly.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>Protect the deposit in the first week</b>, not on day 30.</li>
<li><b>Give the tenant the 10 details</b> in the same week and keep proof.</li>
<li><b>Keep proof</b> that the deposit is protected and that the tenant was given the details. The government's guide says a landlord has to show both to use most reasons for getting a home back.</li>
<li><b>Agree the amount at the end, then pay within 10 days.</b></li>
</ul>
<p>There is a "money before move-in" checklist with these steps in the <a href="../landlord-pack/">Landlord Paperwork Pack</a>, and the full list of duties is on the <a href="../landlord-checklist-renters-rights-act/">landlord checklist</a>.</p>

<h2>If you are a tenant</h2>
<ul>
<li><b>Not sure your deposit is protected?</b> GOV.UK says to contact the schemes and ask.</li>
<li><b>Write to the landlord and the letting agent first</b> if it is not protected.</li>
<li><b>Get legal advice before applying to court.</b> GOV.UK says you do not need a solicitor to apply.</li>
<li><b>Get free advice</b> from {ADVICE}.</li>
</ul>

<h2>What the official pages do not say</h2>
<ul>
<li>GOV.UK does not say <b>how to count the 30 days</b> or the 10 days. The tool above counts from the day after the deposit was received.</li>
<li>GOV.UK gives "up to 3 times the deposit" and <b>no lowest amount</b>. This page gives none either.</li>
<li>GOV.UK does not say what happens when a deposit is <b>protected late</b>, or by when the deposit must be in order before a possession order. Get legal advice if that is your case.</li>
</ul>
""",
        "faq": [("How long does a landlord have to protect a deposit in England?",
                 "30 days. GOV.UK says the landlord or letting agent must put the deposit in a government-approved tenancy deposit scheme within 30 days of getting it."),
                ("What must a landlord tell the tenant about the deposit?",
                 "Within 30 days of getting the deposit the landlord must tell the tenant ten things, including the address of the home, how much was paid, how it is protected, the scheme's name and contact details, why any of it might be kept, how to get it back and what to do in a dispute."),
                ("What happens if a landlord does not protect the deposit?",
                 "The tenant can apply to the county court. The court can order the landlord to repay the deposit or pay it into a scheme within 14 days, and may also order the landlord to pay the tenant up to 3 times the deposit."),
                ("Can a landlord evict a tenant if the deposit was not protected?",
                 "For most reasons, no. The government's guide for landlords says a court only gives a possession order if the deposit was protected with the right information given, or has been returned, or a court case about it has finished. This does not apply to grounds 7A and 14 for antisocial behaviour."),
                ("How long does a landlord have to return a deposit?",
                 "10 days from the day the landlord and tenant agree how much will be returned. If they cannot agree, the deposit stays protected in the scheme until the dispute is sorted out."),
                ("Does a holding deposit have to be protected?",
                 "No. But once the person becomes a tenant, GOV.UK says the holding deposit becomes a deposit, which must be protected.")],
        "sources": [("https://www.gov.uk/tenancy-deposit-protection", "Tenancy deposit protection: overview"),
                    ("https://www.gov.uk/tenancy-deposit-protection/information-landlords-must-give-tenants", "Information landlords must give tenants"),
                    ("https://www.gov.uk/tenancy-deposit-protection/if-your-landlord-doesnt-protect-your-deposit", "If your landlord does not protect your deposit"),
                    ("https://www.gov.uk/tenancy-deposit-protection/disputes-and-problems", "Disputes and problems"),
                    (SRC_ADVANCE, "Rent in advance and deposits"),
                    (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026")],
    },
    {
        "path": "rental-bidding-ban/",
        "short": "Bidding wars",
        "card": "Why a rental advert must show one price, what landlords and agents can no longer do, and the fine of up to £7,000.",
        "title": "Rental bidding wars are banned in England: rules and £7,000 fine",
        "desc": "Plain-English guide to the ban on rental bidding in England. Adverts must show one price, landlords and agents cannot ask for or accept more, and councils can fine up to £7,000.",
        "h1": "Rental bidding wars are banned in England",
        "lead": "A landlord or letting agent in England must put one price on a rental advert and cannot ask for, encourage or accept an offer above it. A local council can fine a landlord up to £7,000 for a first offence.",
        "facts": [("The advert", "Must show one exact rent. A price range is not allowed"),
                  ("Offers above the price", "Cannot be asked for, encouraged or accepted"),
                  ("Who enforces it", "The local council"),
                  ("Fine", "Up to £7,000 for a first offence")],
        "tool": "",
        "js": "",
        "body": f"""
<h2>What the advert must show</h2>
<ul>
<li>When a home is advertised or offered <b>in writing</b>, it must say <b>how much the rent is</b>.</li>
<li>It must be <b>a specific amount</b>. A price range is not allowed.</li>
<li>A written advert includes an <b>online listing</b>, a <b>printed advert</b>, a <b>social media post</b> and any other digital message.</li>
<li>A <b>"to let" sign</b> outside a home does not count as a written advert.</li>
</ul>

<h2>What landlords and agents cannot do</h2>
<p>Once a home has been advertised, a landlord or letting agent cannot:</p>
<ul>
<li><b>ask for or accept</b> an offer above the advertised rent</li>
<li>publish a <b>price range</b> and ask people to bid within it, or higher</li>
<li><b>encourage</b> someone to offer more, for example by telling them other offers have come in</li>
<li>act in any way that makes a person <b>believe they need to offer more</b> than the advertised rent</li>
</ul>

<h2>What happens if they do</h2>
<ul>
<li>They can be <b>reported to the local council</b>, even after the tenancy agreement has been signed.</li>
<li>The council may ask for evidence, such as the advertised rent and the tenancy agreement.</li>
<li>If the council agrees that bidding happened, it may fine the landlord <b>up to £7,000 for a first offence</b>.</li>
<li>Doing the same thing again <b>within 5 years</b> counts as a repeated breach and can bring a further fine.</li>
</ul>

<h2>If you are a tenant</h2>
<ul>
<li><b>Save the advert.</b> A screenshot with the date and the price is useful evidence.</li>
<li><b>You do not need to offer more than the advertised rent</b>, and a landlord is not allowed to accept it if you do.</li>
<li><b>Told there are "higher offers"?</b> That is one of the things landlords and agents are not allowed to do.</li>
<li><b>Report it to your local council</b> if you think it has happened. You can do this even after you have signed.</li>
<li><b>Other limits apply too.</b> See how much <a href="../rent-in-advance-rules/">rent in advance and deposit</a> you can be asked for.</li>
</ul>

<h2>If you are a landlord</h2>
<ul>
<li><b>Put one exact rent on every written advert</b>, including social media posts.</li>
<li><b>Turn down any offer above it</b>, even if the person offers without being asked.</li>
<li><b>Make sure your letting agent follows the rule.</b> It covers them too.</li>
<li><b>Keep a copy of the advert</b> and the signed tenancy agreement, in case the council asks.</li>
</ul>
""",
        "faq": [("Are rental bidding wars illegal in England?",
                 "Yes. A landlord or letting agent must show one exact rent on any written advert and cannot ask for, encourage or accept an offer above it."),
                ("Can I offer more than the asking rent to get a flat?",
                 "A landlord or agent is not allowed to accept an offer that is higher than the advertised rent, even if they did not ask for it."),
                ("What is the fine for rental bidding?",
                 "A local council may fine a landlord up to £7,000 for a first offence. Doing the same thing again within 5 years counts as a repeated breach and can bring a further fine."),
                ("Can a rental advert show a price range?",
                 "No. The advert must give a specific amount of rent. A price range is not allowed."),
                ("How do I report rental bidding?",
                 "Report it to your local council. You can do this even after the tenancy agreement has been signed. The council may ask for evidence such as the advert and the tenancy agreement.")],
        "sources": [(SRC_BIDDING, "Rental bidding"),
                    (SRC_TENANTS, "Renters' Rights Act: overview for tenants")],
    },
    {
        "path": "landlord-checklist-renters-rights-act/",
        "short": "Checklist for private landlords",
        "card": "Everything the new renting rules ask of a private landlord, in the order you meet it, from the advert to getting the home back. Each part links to its full guide.",
        "title": "Renters' Rights Act checklist for private landlords in England",
        "desc": "A plain-English checklist of what the renting rules that began on 1 May 2026 ask of a private landlord in England: adverts, money up front, the register, pets, rent increases, arrears and getting a home back.",
        "h1": "Renters' Rights Act: a checklist for private landlords",
        "lead": "The renting rules in England changed on 1 May 2026. This page puts what they ask of a private landlord into one list, in the order you meet it, from advertising the home to getting it back. Each part links to the full guide.",
        "checked": "30 November and 1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Adverts", "One exact rent, and no offers above it"),
                  ("Rent increases", "Form 4A, once a year at most, 2 months' notice"),
                  ("Getting a home back", "Form 3A with a legal reason, then a court"),
                  ("Landlord register", "Opens 15 December 2026, one region at a time")],
        "tool": "",
        "js": "",
        "body": f"""
<p>Nothing on this page is new. Every line comes from one of the guides on this site, and each guide links to the GOV.UK page it was checked against. Use this page as a list to work down, and open the guide when a line applies to you.</p>

<h2>1. When you advertise the home</h2>
<ul>
<li><b>Put one exact rent on every written advert.</b> That includes online listings and social media posts. A price range is not allowed.</li>
<li><b>Turn down any offer above the advertised rent</b>, even if the person offers without being asked. Do not ask for more, and do not tell people that other offers have come in.</li>
<li><b>Make sure your letting agent does the same.</b> The rule covers them too.</li>
<li><b>Keep a copy of the advert</b> and of the signed tenancy agreement, in case the council asks.</li>
<li>The local council can fine a landlord up to £7,000 for a first offence.</li>
</ul>
<p>Full guide: <a href="../rental-bidding-ban/">the ban on rental bidding</a>.</p>

<h2>2. Money before the tenant moves in</h2>
<ul>
<li><b>Take no rent before the tenancy agreement is signed</b> by you and the tenant. This covers your letting agent too.</li>
<li><b>After signing, ask for no more than one month's rent</b> before the tenancy starts, or 28 days' rent if rent is not paid monthly. The government's guide gives two exceptions, both for council-arranged, social or supported housing.</li>
<li><b>A holding deposit</b> can be up to one week's rent.</li>
<li><b>A tenancy deposit</b> can be up to 5 weeks' rent, or up to 6 weeks' rent if the rent for the year is £50,000 or more.</li>
<li><b>Protect the tenancy deposit</b> in a government-approved scheme. This matters later too: for most reasons, a court only makes a possession order if the deposit has been dealt with properly.</li>
</ul>
<p>Full guide, with a tool that works out the limits for your rent: <a href="../rent-in-advance-rules/">rent in advance and deposits</a>.</p>
<p>The 30 days to protect a deposit, and what to tell the tenant: <a href="../tenancy-deposit-protection-rules/">protecting a tenancy deposit</a>.</p>

<h2>3. The tenancy itself</h2>
<ul>
<li><b>Give the key terms in writing before the tenancy is agreed.</b> The fine for not doing so is up to £7,000. See <a href="../written-information-for-new-tenants/">the written information for a new tenant</a>.</li>
<li><b>Tenancies no longer have an end date.</b> There is no fixed term. Older tenancies became assured periodic tenancies on 1 May 2026.</li>
<li><b>A tenant can leave by giving 2 months' notice in writing.</b> The most notice you can ask a tenant for is 2 months.</li>
<li><b>You cannot tell the tenant how to give notice.</b> A letter, email or text is enough.</li>
<li><b>A shorter notice period, or an earlier end, has to be agreed in writing.</b></li>
<li><b>If the tenant changes their mind</b> after giving notice, they can stay only if you agree in writing.</li>
<li>For a tenancy that began before 1 May 2026, the notice a tenant gives can depend on what the old agreement says. The guide below sets out each case.</li>
</ul>
<p>Full guide: <a href="../tenant-notice-to-leave/">a tenant giving notice to leave</a>.</p>

<h2>4. The landlord register</h2>
<ul>
<li><b>Find your region's dates.</b> The "Register your rental property" service opens on 15 December 2026 in the West Midlands, then one region at a time. Each region has a 3-month window. The region depends on the council area the rented home is in, not where you live.</li>
<li><b>Every private landlord must be registered from 15 November 2027.</b></li>
<li><b>Budget for the fee.</b> £65 a year for each property, with a smaller first payment during the roll-out. Registering yourself as a landlord is free.</li>
<li><b>Get the paperwork together:</b> evidence of the gas safety certificate if the home has gas, of the electrical safety certificate and of the Energy Performance Certificate, information about the tenancy including the rent, and any licences. You can give these when you register or within 28 days afterwards.</li>
<li><b>Start the registration yourself</b>, even if you use a letting agent. You are responsible for it.</li>
<li>The penalty for not registering is up to £7,000. For knowingly or recklessly giving false or misleading information it is up to £40,000.</li>
</ul>
<p>Full guide, with a tool that finds your sign-up dates and first fee: <a href="../landlord-register/">the landlord register</a>.</p>

<h2>5. If a tenant asks to keep a pet</h2>
<ul>
<li><b>Answer in writing within 28 days</b>, even if the answer is no.</li>
<li><b>Need to know more about the pet?</b> Ask within the 28 days. Once the tenant has sent the details, you have the rest of the 28 days or 7 more days, whichever is later.</li>
<li><b>You cannot say no without a fair reason.</b> If you refuse, give your reason, and make sure it is about this pet and this home. The guide lists reasons that may be fair and reasons that usually are not.</li>
<li><b>Check your own lease.</b> If you are a leaseholder you may need the freeholder's permission.</li>
<li><b>A yes cannot be taken back.</b></li>
<li>The government's guide does not mention any extra deposit for a pet. You can keep money from the deposit to cover repairs for pet damage, but you cannot claim twice for the same damage.</li>
</ul>
<p>Full guide: <a href="../can-landlord-refuse-pet/">pet requests</a>.</p>

<h2>6. If you want to put the rent up</h2>
<ul>
<li><b>Talk to your tenant first.</b> GOV.UK says you should discuss any increase with them.</li>
<li><b>Always use Form 4A</b>, even if you and the tenant have already agreed the new rent.</li>
<li><b>Once a year at most</b>, and not in the first 52 weeks of the tenancy.</li>
<li><b>Give at least 2 months' notice.</b> The new rent has to start at the beginning of a rent period.</li>
<li><b>Choose a rent you can back up.</b> A tenant who thinks it is above the market rent can ask the First-tier Tribunal to decide. Keep a note of rents for similar homes nearby.</li>
<li><b>Keep proof</b> of how and when the tenant got the form.</li>
<li><b>Agreed an increase under a rent review clause before 1 May 2026?</b> GOV.UK says that if it takes effect after 1 May 2026 it will not apply. Use Form 4A instead.</li>
</ul>
<p>Full guide, with a tool that finds the earliest start date: <a href="../how-to-increase-rent-form-4a/">how to put the rent up with Form 4A</a>. For the tenant's side, see <a href="../challenge-rent-increase/">challenging a rent increase</a>.</p>

<h2>7. If the rent is not paid</h2>
<ul>
<li><b>Try a managed payment first.</b> If the tenant gets Universal Credit you can ask the Department for Work and Pensions to pay the rent part straight to you: see <a href="../universal-credit-rent-arrears/">Universal Credit and rent arrears</a>. For Housing Benefit, ask the local council.</li>
<li><b>Know the three reasons.</b> Ground 8 needs at least 3 months' rent to be owed (13 weeks' if rent is paid weekly or fortnightly), both on the day the notice is given and on the day of the court hearing. Ground 10 covers any rent that is owed and Ground 11 covers rent that is often paid late: for these two the court decides whether an order is reasonable. Each of the three needs at least 4 weeks' notice.</li>
<li><b>Universal Credit delays do not count.</b> Rent owed only because a Universal Credit payment has not arrived does not count towards Ground 8.</li>
<li><b>Keep proof of the rent owed</b>, such as bank statements.</li>
<li><b>Breathing space.</b> If you have been told that your tenant is in a breathing space (a legal pause on debts), the form's guidance says not to use Form 3A for rent arrears unless a court has given you permission.</li>
</ul>
<p>Full guide, with a check of the 3 months' rent test: <a href="../rent-arrears-eviction/">eviction for rent arrears</a>. What to do before any notice: <a href="../rent-arrears-steps-for-landlords/">unpaid rent, step by step</a>.</p>

<h2>8. If you want the home back</h2>
<ul>
<li><b>A section 21 "no-fault" notice can no longer be given</b>, even if the tenancy agreement says it can.</li>
<li><b>Use Form 3A and name a legal reason.</b> There are {len(grounds)} reasons, called grounds, each with its own notice period, from none to 4 months.</li>
<li><b>Selling or moving in</b> (Grounds 1A and 1) needs at least 4 months' notice and cannot be used until 12 months after the tenancy started.</li>
<li><b>Some reasons only work if the tenant was told in advance</b> that the reason might be used. The government's guide names Grounds 2ZA, 2ZB, 4A and 5C.</li>
<li><b>Copy the full legal wording of each ground</b> into question 4.2, and explain in question 4.3 why you can use it.</li>
<li><b>Using more than one reason?</b> Wait until the longest notice period has run out.</li>
<li><b>Give a copy to each tenant</b> named in the tenancy agreement, and record how and when you served it.</li>
</ul>
<p>Full guides: <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>, with a tool that finds the date for question 2.1, and the <a href="../eviction-notice-checker/">notice period for every reason</a>. See also <a href="../landlord-selling-eviction/">selling</a>, <a href="../landlord-moving-in-eviction/">moving in</a> and <a href="../section-21-notice-still-valid/">old section 21 notices</a>.</p>

<h2>9. After the notice</h2>
<ul>
<li><b>The tenant does not have to leave</b> during the notice period, or when it ends. If they stay, you have to apply to a court for a possession order.</li>
<li><b>Never remove a tenant yourself.</b> GOV.UK says illegal eviction is a criminal offence that can lead to a prison sentence.</li>
<li><b>Apply to court in time.</b> The notice normally lasts 12 months from the day it was served.</li>
<li><b>Bring your proof.</b> The court needs a copy of the notice, and you have to show that you gave it correctly.</li>
<li><b>Have the deposit in order.</b> For most reasons, a court only makes a possession order if a deposit you took has been protected with the required information given to the tenant, or has been returned, or a dispute about it has been settled. This does not apply to Grounds 7A and 14.</li>
</ul>
<p>Full guide: <a href="../how-to-give-form-3a-notice/">step 7 of the Form 3A guide</a>, which also gives the court fees we read on GOV.UK.</p>

<h2>Papers worth keeping from day one</h2>
<p>Our tip, not a rule: the guides above keep coming back to the same few papers. Keeping them in one place saves time later.</p>
<ul>
<li>the advert, and the signed tenancy agreement</li>
<li>the tenancy deposit's protection details</li>
<li>a pet request and your written answer</li>
<li>a note of rents for similar homes, each time you propose a new rent</li>
<li>a record of how and when you gave each form or notice</li>
<li>bank statements or other proof, if rent is owed</li>
<li>the certificates the register asks for evidence of: gas safety if the home has gas, electrical safety and the Energy Performance Certificate</li>
</ul>

<h2>What this checklist does not cover</h2>
<ul>
<li>It only covers the subjects this site has guides on. A landlord has other legal duties that are not on this page.</li>
<li>It is for private renting in England. The rules are different in Wales, Scotland and Northern Ireland, and for social housing.</li>
<li>It is general information, not legal advice. If a lot is at stake, speak to a solicitor or a landlord association.</li>
</ul>
""",
        "faq": [("Can a landlord still give a section 21 notice?",
                 "No. Since 1 May 2026 a private landlord in England cannot give a section 21 notice, even if the tenancy agreement says they can. A landlord who wants a home back has to use Form 3A and name a legal reason."),
                ("How often can a landlord put the rent up?",
                 "Once a year at most, and not in the first 52 weeks of a tenancy. The landlord has to use Form 4A and the tenant must have it at least 2 months before the new rent starts."),
                ("How much rent in advance can a landlord ask for?",
                 "None before the tenancy agreement is signed. After it is signed, usually no more than one month's rent before the tenancy starts, or 28 days' rent if rent is not paid monthly."),
                ("When does a landlord have to join the register?",
                 "The Register your rental property service opens on 15 December 2026 in the West Midlands and then one region at a time, with a 3-month window for each region. Every private landlord must be registered from 15 November 2027."),
                ("Can a landlord refuse a pet?",
                 "Not without a fair reason. The tenant has to ask in writing, and the landlord has 28 days to answer in writing. If the answer is no, the landlord should explain why.")],
        "sources": [(SRC_BIDDING, "Rental bidding"),
                    (SRC_ADVANCE, "Rent in advance and deposits"),
                    (SRC_LEAVE, "If your tenant wants to leave"),
                    (SRC_REGISTER, "Register your rental property service: guidance for landlords"),
                    (SRC_PETS, "If a tenant wants a pet to live with them"),
                    (SRC_L_RENT, "Rent increases: a guide for landlords"),
                    (SRC_FORMS_PAGE, "Assured tenancy forms"),
                    (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026"),
                    (SRC_GROUNDS, "Grounds for possession: guidance for landlords and letting agents"),
                    (SRC_NOTICE, "Giving notice to evict tenants")],
    },
    {
        "path": "rent-arrears-steps-for-landlords/",
        "short": "Unpaid rent: steps for landlords",
        "card": "What a private landlord can do when rent is not paid, in order: the first letter, Universal Credit paid straight to you, breathing space, a repayment plan, the notice and the court.",
        "title": "Rent arrears: what a landlord in England can do, step by step",
        "desc": "A plain-English guide for private landlords in England when a tenant falls behind with rent: getting Universal Credit paid direct, what a breathing space stops, repayment plans, Form 3A and the court.",
        "h1": "Rent arrears: what a landlord can do, step by step",
        "lead": "When a tenant falls behind with the rent, a notice is the last step, not the first. This guide puts what a private landlord in England can do in order, from the first letter to the court, and says which parts are rules and which are only our suggestions.",
        "checked": "30 November and 1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Universal Credit", "Ask for it to be paid to you once 2 months' rent is owed"),
                  ("Breathing space", "No chasing and no arrears notice while it lasts"),
                  ("Notice", "Form 3A, at least 4 weeks"),
                  ("Leaving", "Only a court can order a tenant to leave")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who owes rent, start with <a href="../rent-arrears-eviction/">eviction for rent arrears</a>, and get free advice from Shelter or Citizens Advice as soon as you can.</p>

<h2>Step 1: get the figures straight and get in touch early</h2>
<ul>
<li><b>Keep a rent statement from day one:</b> each amount due, each amount received and the balance. If a case ever reaches court, GOV.UK says the court needs a statement showing the rent owed, and the online claim service asks for proof of payments due and received for up to two years.</li>
<li><b>Write to the tenant as soon as a payment is missed.</b> The government's guides for landlords do not set out steps to take before a notice, so this is our suggestion, not a rule. Say what was due, what arrived and what is owed, and ask the tenant to get in touch. See <a href="../rent-arrears-letter-to-tenant/">what to put in a first rent arrears letter</a>.</li>
<li><b>Point the tenant to help.</b> GOV.UK tells tenants in arrears that they can speak to a debt adviser, MoneyHelper, Shelter or Citizens Advice, and that they can apply to the council for a Discretionary Housing Payment to help with rent.</li>
<li><b>Keep every letter calm and factual.</b> A letter cannot tell a tenant to be out by a date: only a court can order a tenant to leave. Form 3A itself tells tenants that it is illegal for a landlord to try to force them out, for example by changing the locks or harassing them.</li>
</ul>

<h2>Step 2: if the tenant gets Universal Credit</h2>
<p>The Department for Work and Pensions (DWP) can pay the housing part of a tenant's Universal Credit straight to the landlord. Its guide for landlords, updated on 10 June 2026, says:</p>
<ul>
<li><b>Who can ask:</b> the tenant, the landlord or the tenant's work coach.</li>
<li><b>2 months' rent or more owed:</b> you can ask for a "managed payment to landlord" or a "rent arrears deduction".</li>
<li><b>1 month's rent owed, built up by underpaying over time:</b> you can ask for a managed payment only.</li>
<li><b>A rent arrears deduction</b> takes money from the tenant's Universal Credit to pay off what is owed. The most that can be taken is 15% of the tenant's standard allowance. It only covers a debt at the tenant's current address, and it ends if the tenant moves.</li>
<li><b>How to ask:</b> online, with the <a href="{SRC_UC_APPLY}" rel="noopener">Apply for a Direct Rent Payment</a> service. Give your DWP Creditor Reference Number if you have one: the guide says that leaving it out can mean significant payment delays.</li>
<li><b>When to ask:</b> the guide says to make the request within 7 days of the tenant's Universal Credit payment, to avoid delays.</li>
<li><b>The tenant does not have to agree,</b> but has up to 14 days to object and give evidence. DWP says it may still start deductions if the tenant objects.</li>
<li><b>DWP will not discuss the claim with you unless the tenant consents.</b> The guide says the tenant must give explicit consent each time. DWP cannot tell a private landlord that a tenant has made a claim, and if it turns your request down it cannot tell you why.</li>
<li><b>Never ask for the tenant's online account log-in.</b> The guide says landlords must not.</li>
<li><b>How you are paid:</b> a managed payment goes to your bank account each month, 7 days after the end of the tenant's assessment period. The amount can change from month to month, and any shortfall is still the tenant's to pay.</li>
</ul>
<p>If the tenant gets Housing Benefit instead, ask the local council.</p>

<h2>Step 3: check whether the tenant is in a "breathing space"</h2>
<p>A breathing space is a legal pause on debts in England and Wales. A debt adviser sets it up for a person with problem debt. The government's guidance for creditors says:</p>
<ul>
<li><b>There are two kinds.</b> A standard breathing space lasts up to 60 days. A mental health crisis breathing space lasts as long as the person's crisis treatment, plus 30 days.</li>
<li><b>How you find out:</b> the Insolvency Service's electronic service sends you a notification for each debt: electronically if you have opted in, otherwise by post.</li>
<li><b>While it lasts, for rent that was owed up to the day it started, you must not:</b> contact the tenant to ask for that rent, add interest, fees or charges to it, serve a notice to take possession because of those arrears, take possession on such a notice served before it started, or start legal action over the debt. The exception is when a court gives permission.</li>
<li><b>If you carry on anyway,</b> the guidance says the action is "null and void", and that you might be liable for the tenant's costs.</li>
<li><b>Rent that falls due during the breathing space is different.</b> The guidance calls it an "ongoing liability" and says the tenant needs to keep paying it if they can. You can contact the tenant about it.</li>
<li><b>If the tenant does not pay the ongoing rent,</b> the debt adviser might cancel a standard breathing space. That does not apply to a mental health crisis breathing space.</li>
<li><b>You can still</b> answer a question or complaint from the tenant, talk about the debt if the tenant asks you to, and accept payments. The guidance says a breathing space is not a payment holiday.</li>
<li><b>Form 3A:</b> the form's guidance for landlords says not to use Form 3A for rent arrears while a tenant is in a breathing space, unless a court has given permission.</li>
</ul>

<h2>Step 4: offer a repayment plan</h2>
<ul>
<li>The official guides do not say a private landlord has to offer one. It is our suggestion, because of what they say can happen in court.</li>
<li><b>Paying the arrears changes the case.</b> GOV.UK says a judge may dismiss a claim if the tenant has paid the rent that was owed, and that a landlord whose case is dismissed may be ordered to pay the tenant's legal costs.</li>
<li><b>A court can set a plan itself.</b> GOV.UK tells tenants that where less than 3 months' rent is owed, the court looks at whether eviction is reasonable, and can refuse it on conditions, for example that the tenant pays a regular amount to clear the arrears.</li>
<li><b>Put the plan in writing:</b> the amount owed, the extra amount to be paid, the dates, and that the normal rent is still due. Both of you sign it and keep a copy. This is our tip, not a rule. See <a href="../rent-arrears-repayment-plan/">a rent arrears repayment plan</a>.</li>
<li><b>During a breathing space,</b> talk about a plan for the old arrears only if the tenant asks you to.</li>
</ul>

<h2>Step 5: know which reason fits before you give a notice</h2>
<ul>
<li><b>Ground 8, serious rent arrears:</b> at least 3 months' rent is owed if rent is paid monthly, or at least 13 weeks' rent if it is paid weekly or fortnightly. That much must be owed on the day you give the notice and on the day of the hearing. If you prove it, the court must make a possession order.</li>
<li><b>Ground 10, some rent is owed:</b> any amount. The court only makes an order if it thinks that is reasonable.</li>
<li><b>Ground 11, rent is often paid late:</b> the tenant has repeatedly delayed paying. Again, the court decides.</li>
<li><b>All three need at least 4 weeks' notice,</b> and one notice can name more than one of them.</li>
<li><b>Universal Credit:</b> GOV.UK's guide for landlords says that if the tenant owes 3 months' or 13 weeks' rent because they have not received their Universal Credit, you will not be able to evict them under Ground 8.</li>
<li><b>Ground 8 falls away</b> if the tenant brings the arrears below that level before the hearing.</li>
</ul>
<p>More on the three reasons, with a check of the 3 months' rent test: <a href="../rent-arrears-eviction/">eviction for rent arrears</a>.</p>

<h2>Step 6: give the notice on Form 3A</h2>
<ul>
<li><b>Use the current Form 3A from GOV.UK</b> and name every reason you are relying on, with its full legal wording.</li>
<li><b>Give at least 4 weeks' notice</b> for the rent arrears reasons.</li>
<li><b>Keep proof</b> of how and when you gave it.</li>
<li><b>The tenant does not have to leave</b> during the notice period, or when it ends.</li>
<li><b>The notice normally lasts 12 months</b> from the day it was given.</li>
</ul>
<p>Step-by-step guide to the form, with a tool for the date in question 2.1: <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</p>

<h2>Step 7: if the tenant stays and the rent is still owed</h2>
<ul>
<li><b>You have to apply to a court.</b> You cannot remove a tenant yourself. GOV.UK says illegal eviction is a criminal offence.</li>
<li><b>Online or on paper:</b> GOV.UK says you can use the Possession Claim Online service if you are only evicting your tenant for owing you rent. Otherwise the claim is on paper forms N5 and N119.</li>
<li><b>The fee:</b> when we read it, the government's guide gave the fee to apply as £415.</li>
<li><b>What the court needs:</b> a copy of the notice, proof that you gave it correctly and with the right amount of notice, and a statement showing the rent owed. GOV.UK says documents must reach the court at least 14 days before the hearing.</li>
<li><b>The deposit must be in order.</b> For most reasons a court only makes a possession order if a deposit you took is protected in a government-approved scheme with the required information given to the tenant, or has been returned, or a dispute about it has been settled.</li>
<li><b>If the tenant still does not leave after a court order,</b> you can ask the court for a warrant, so that bailiffs carry out the eviction.</li>
</ul>
<p>Each court step, the forms and the warrant fee: <a href="../possession-order-court-and-bailiffs/">possession orders, court and bailiffs</a>.</p>

<h2>Where the official pages differ</h2>
<ul>
<li><b>When Universal Credit can be paid to a landlord.</b> GOV.UK's page for tenants says the tenant or the landlord can ask once the tenant is at least 2 months late with the rent. DWP's guide for landlords says the same, and adds that a landlord can ask for a managed payment at 1 month's rent owed if it built up by underpaying over time.</li>
<li><b>Universal Credit and Ground 8.</b> The government's guide for landlords says you will not be able to evict a tenant who owes 3 months' rent because they have not received their Universal Credit. GOV.UK's page for tenants puts it more narrowly: the court may leave the arrears out only if the tenant was assessed as entitled to the housing part of Universal Credit and has not received what they were supposed to get.</li>
</ul>

<h2>What the official pages do not say</h2>
<ul>
<li>Any steps a private landlord must take before giving a notice for rent arrears.</li>
<li>What a letter about unpaid rent has to say.</li>
<li>Whether a notice for a reason that is not about rent can be given during a breathing space. The guidance for creditors only deals with the debt.</li>
<li>How long DWP takes to decide a request from a private landlord.</li>
<li>How many late payments count as "repeatedly" for Ground 11.</li>
</ul>
<div class="note">A possession claim can be expensive to get wrong. This page is general information, not legal advice: if a lot is at stake, speak to a solicitor or a landlord association.</div>
""",
        "faq": [("Can a landlord get Universal Credit paid directly to them?",
                 "Yes, in some cases. DWP's guide for landlords says the tenant, the landlord or the tenant's work coach can apply for a managed payment to landlord. A landlord can ask once 2 months' rent or more is owed, or at 1 month's rent owed if it built up by underpaying over time. The request is made online with the Apply for a Direct Rent Payment service."),
                ("How much can be taken from Universal Credit for rent arrears?",
                 "DWP's guide for landlords says the most that can be taken for rent arrears is 15% of the tenant's Universal Credit standard allowance. A landlord can ask for a rent arrears deduction once 2 months' rent or more is owed. It only covers a debt at the tenant's current address."),
                ("Can a landlord chase rent while a tenant is in a breathing space?",
                 "Not the rent that was owed when the breathing space started. The government's guidance for creditors says a creditor must not contact the person to ask for repayment of that debt unless a court gives permission. A landlord can still contact the tenant about rent that falls due during the breathing space."),
                ("Can a landlord give an eviction notice for rent arrears during a breathing space?",
                 "No, not without a court's permission. The government's guidance for creditors says a creditor must not serve a notice to take possession of a property on the grounds of rent arrears due up to the start of the breathing space. It says action taken against the rules is null and void."),
                ("Does a landlord have to offer a repayment plan?",
                 "The official guides do not say a private landlord must. GOV.UK does say that a judge may dismiss a claim if the tenant has paid the rent that was owed, and that for smaller arrears a court can refuse eviction on conditions, such as regular payments to clear the arrears."),
                ("How much rent must be owed before a landlord can give notice?",
                 "Any amount for Ground 10, where the court decides whether an order is reasonable. For Ground 8, where the court must make an order, at least 3 months' rent must be owed if rent is paid monthly, or 13 weeks' rent if it is paid weekly or fortnightly, both when the notice is given and at the hearing.")],
        "sources": [(SRC_UC_LANDLORDS, "Universal Credit and rented housing: guide for landlords"),
                    (SRC_BREATHING, "Debt Respite Scheme (Breathing Space) guidance for creditors"),
                    (SRC_PR_ARREARS, "Private renting: rent arrears"),
                    (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026"),
                    (SRC_GROUNDS, "Grounds for possession: guidance for landlords and letting agents"),
                    (SRC_FORMS_PAGE, "Assured tenancy forms"),
                    (SRC_NOTICE, "Giving notice to evict tenants")],
    },
    {
        "path": "rent-arrears-letter-to-tenant/",
        "short": "First rent arrears letter",
        "card": "What to put in the first letter when rent is missed, what a letter must never say, and the one check to make before you write. With a free letter to edit.",
        "title": "Rent arrears letter to a tenant: what to say first (England)",
        "desc": "For private landlords in England: what to put in a first letter about unpaid rent, what it must not say, the breathing space check before you write, and what comes next. With a free Word letter.",
        "h1": "Rent arrears letter to a tenant: what to say first",
        "lead": "When a rent payment is missed, a calm letter is a sensible first step, long before any notice. No official page says what it has to contain, so this guide gives our suggestions, the rules that do apply to what a landlord may say, and a free letter you can edit.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Required wording", "None: no official page sets it"),
                  ("Check first", "Is the tenant in a breathing space?"),
                  ("Never say", "That they must leave by a date"),
                  ("Keep", "A rent statement and a copy of each letter")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who owes rent, start with <a href="../rent-arrears-eviction/">eviction for rent arrears</a>, and get free advice from Shelter or Citizens Advice as soon as you can.</p>

<h2>Before you write: the breathing space check</h2>
<p>A breathing space is a legal pause on debts in England and Wales, set up by a debt adviser. If you have been told your tenant is in one, the government's guidance for creditors says that, for rent owed up to the day it started, you must not contact the tenant to ask for that rent, or add interest, fees or charges to it, unless a court gives permission. It says action taken against the rules is "null and void".</p>
<ul>
<li><b>Rent that falls due during the breathing space is different.</b> The guidance says the tenant needs to keep paying it if they can, and you can contact them about it.</li>
<li><b>You can still</b> answer a question from the tenant, talk about the debt if they ask you to, and accept payments.</li>
<li>More on what it stops: <a href="../rent-arrears-steps-for-landlords/">unpaid rent, step by step</a>.</li>
</ul>

<h2>What to put in a first letter</h2>
<p>The government's guides for landlords do not say what a letter about unpaid rent has to say, or that you must send one. This is our own list. It is not a legal requirement.</p>
<ol>
<li><b>The figures:</b> the rent that was due and the date, what you received, and the amount now owed.</li>
<li><b>A friendly opening.</b> A missed payment may be a bank or benefits delay, so ask before you assume.</li>
<li><b>How to pay,</b> and by when you would like to hear from them.</li>
<li><b>An offer to talk,</b> including about a plan to pay off what is owed over time.</li>
<li><b>Where to get help.</b> GOV.UK tells tenants in arrears that they can speak to a debt adviser, MoneyHelper, Shelter or Citizens Advice, and that they can apply to the council for a Discretionary Housing Payment to help with rent.</li>
<li><b>Universal Credit.</b> If they get it, say you can ask for the housing part to be paid to you. DWP's guide for landlords says a landlord can ask for a managed payment once 2 months' rent or more is owed, or at 1 month's rent owed if it built up by underpaying over time.</li>
<li><b>Your contact details,</b> and keep a copy of the letter with the date you sent it.</li>
</ol>

<h2>What a letter must not do</h2>
<ul>
<li><b>Tell the tenant to be out by a date.</b> Only a court can order a tenant to leave. A notice for rent arrears is given on Form 3A, with at least 4 weeks' notice, and the tenant does not have to leave when it ends.</li>
<li><b>Threaten to change the locks or remove the tenant.</b> GOV.UK says illegal eviction is a criminal offence, and Form 3A itself tells tenants that it is illegal for a landlord to try to force them out, for example by changing the locks or harassing them.</li>
<li><b>Chase old arrears during a breathing space,</b> as above.</li>
</ul>

<h2>Keep the paperwork from day one</h2>
<ul>
<li><b>A rent statement:</b> each amount due, each amount received and the balance. If a case ever reaches court, GOV.UK says the court needs a statement showing the rent owed, and the online claim service asks for proof of payments due and received for up to two years.</li>
<li><b>A copy of every letter,</b> with how and when you sent it.</li>
</ul>

<h2>If the rent is still not paid</h2>
<ul>
<li><b>A repayment plan in writing:</b> the amount owed, the extra amount to be paid, the dates, and that the normal rent is still due. This is our suggestion: GOV.UK says that, where less than 3 months' rent is owed, a court can refuse eviction on conditions such as regular payments to clear the arrears.</li>
<li><b>The three reasons for a notice:</b> Ground 8 (at least 3 months' rent owed if paid monthly, or 13 weeks' rent if paid weekly or fortnightly, both when the notice is given and at the hearing), Ground 10 (some rent owed) and Ground 11 (rent often paid late). All need at least 4 weeks' notice on Form 3A. See <a href="../rent-arrears-eviction/">eviction for rent arrears</a>.</li>
<li>Agreeing a plan: <a href="../rent-arrears-repayment-plan/">rent arrears repayment plan</a>.</li>
<li>The last letter before a notice: <a href="../final-rent-arrears-letter/">final rent arrears letter</a>.</li>
<li>Every step in order, from the first letter to the court: <a href="../rent-arrears-steps-for-landlords/">unpaid rent, step by step</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "No official page says what a letter about unpaid rent must contain, but GOV.UK does say a court needs a statement showing the rent owed. So the writing that matters is plain: each letter with its date and figures, a written plan if you agree one, and a running record of what was due and what was paid.", ["Three letters, from a friendly reminder to the last one before a notice", "Repayment plan agreement", "Arrears log in Excel that works out the 3 months' rent test for you"])}

<h2>What the official pages do not say</h2>
<ul>
<li>What a letter about unpaid rent has to say, or that a landlord must send one.</li>
<li>How long to wait after a missed payment before writing.</li>
<li>Any steps a private landlord must take before giving a notice for rent arrears.</li>
</ul>
""",
        "faq": [("Does a landlord have to send a letter before giving notice for rent arrears?",
                 "The government's guides for private landlords do not say so, and no official page sets out what such a letter must say. A calm first letter is our suggestion. A notice for rent arrears is given on Form 3A, with at least 4 weeks' notice."),
                ("What should a first rent arrears letter say?",
                 "Our suggestion: the rent that was due, what was received and what is owed, how to pay, an offer to talk about a plan, and where the tenant can get help. GOV.UK tells tenants in arrears they can speak to a debt adviser, MoneyHelper, Shelter or Citizens Advice, and apply to the council for a Discretionary Housing Payment."),
                ("Can a letter tell the tenant to leave?",
                 "A letter cannot make a tenant leave. Only a court can order a tenant to leave, and GOV.UK says illegal eviction is a criminal offence. A notice for rent arrears must be given on Form 3A."),
                ("Can I write to a tenant about arrears during a breathing space?",
                 "Not to ask for rent owed up to the day the breathing space started, unless a court gives permission. The government's guidance for creditors says you can still contact the tenant about rent that falls due during the breathing space, and accept payments."),
                ("Can I get Universal Credit paid straight to me?",
                 "DWP's guide for landlords says a landlord can ask for a managed payment to landlord once 2 months' rent or more is owed, or at 1 month's rent owed if it built up by underpaying over time. The request is made online.")],
        "sources": [(SRC_PR_ARREARS, "Private renting: rent arrears"),
                    (SRC_BREATHING, "Debt Respite Scheme (Breathing Space) guidance for creditors"),
                    (SRC_UC_LANDLORDS, "Universal Credit and rented housing: guide for landlords"),
                    (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026"),
                    (SRC_GROUNDS, "Grounds for possession: guidance for landlords and letting agents"),
                    (SRC_FORMS_PAGE, "Assured tenancy forms")],
    },
    {
        "path": "rent-increase-letter-to-tenant/",
        "short": "Rent increase letter to a tenant",
        "card": "What to say before you send Form 4A, what to put in the letter that goes with it, and what a letter can never do on its own. For landlords in England.",
        "title": "Rent increase letter to a tenant: what to send with Form 4A",
        "desc": "For private landlords in England: a letter cannot put the rent up by itself. What to say when you first talk about the rent, what to put in the cover letter with Form 4A, and the rules that apply.",
        "h1": "Rent increase letter to a tenant: what to send with Form 4A",
        "lead": "In England a letter on its own cannot put the rent up: since 1 May 2026 every increase needs Form 4A. A short letter still helps, first to talk the rent over and then to go with the form. This guide gives the official rules, and our own suggestions for each letter.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("A letter alone", "Cannot put the rent up"),
                  ("The form", "Form 4A, every time"),
                  ("Notice", "At least 2 months"),
                  ("How often", "Once a year, not in the first year")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who has been sent a rent increase, see <a href="../challenge-rent-increase/">how to challenge a rent increase</a> or try the <a href="../rent-increase-checker/">rent increase checker</a>.</p>

<h2>A letter is not the notice</h2>
<ul>
<li><b>Form 4A, every time.</b> GOV.UK says you need to follow the section 13 process every time you increase the rent, even if you have already agreed the increase with your tenants. That process is Form 4A.</li>
<li><b>At least 2 months.</b> GOV.UK says you must give the tenant the completed form at least 2 months before you want the increase to start.</li>
<li><b>Once a year.</b> GOV.UK says you can only increase the rent once a year, and not in the first year of the tenancy.</li>
<li><b>A rent review clause will not do it.</b> GOV.UK says that if an increase under a rent review clause was agreed before 1 May 2026 but takes effect after 1 May 2026, the increase will not apply.</li>
</ul>
<p>So the letters below go with the form. They never replace it. The full steps, and a tool for the start date, are in <a href="../how-to-increase-rent-form-4a/">how to put the rent up with Form 4A</a>.</p>

<h2>Letter 1: talk about the rent first</h2>
<p>GOV.UK says you should first discuss any rent increase with your tenant to make sure it is suitable for both of you. It does not say how. A short letter or message is one way to start. This is our own list, not a legal requirement:</p>
<ol>
<li><b>The rent now,</b> and the new figure you have in mind.</li>
<li><b>Roughly when</b> you would like it to start, allowing for the 2 months' notice and the once-a-year rule.</li>
<li><b>Why,</b> in a sentence or two. For example, the rents you have seen for similar homes nearby.</li>
<li><b>An offer to talk,</b> and a date by when you would like to hear from them.</li>
<li><b>That the formal notice will follow on Form 4A,</b> so the tenant is not surprised by it.</li>
</ol>

<h2>Letter 2: the cover letter with Form 4A</h2>
<p>The official pages do not ask for a cover letter. We suggest one because the form is long and formal, and a few plain lines help the tenant read it. Our own list:</p>
<ol>
<li><b>That Form 4A is enclosed,</b> and that it is the official notice of a new rent.</li>
<li><b>The new rent and the start date,</b> exactly as in questions 4.5 and 4.6 of the form. If the letter and the form ever differ, the form is the notice.</li>
<li><b>That the present rent is still due</b> until the start date.</li>
<li><b>How to pay the new amount,</b> if anything changes, such as a standing order.</li>
<li><b>What the tenant can do.</b> The form itself tells them they can agree with you, in writing, to change or delay the increase, or ask the First-tier Tribunal to decide, as long as the tribunal gets their application before the start date.</li>
<li><b>Your contact details.</b></li>
</ol>
<p>Keep a copy of both letters and of the form, and a note of how and when you gave them. The form says you need to be able to show that you served the notice on your tenant.</p>

<h2>What a letter must not do</h2>
<ul>
<li><b>Say the rent has gone up</b> without Form 4A. GOV.UK says the process is needed every time.</li>
<li><b>Give a different start date or amount</b> from the form.</li>
<li><b>Tell the tenant they cannot challenge it.</b> If the tenant thinks the new rent is higher than the open market rent, GOV.UK says they can ask the First-tier Tribunal to decide what it should be.</li>
<li><b>Change the form itself.</b> GOV.UK says that if you change the wording of the form, it may not be valid. Put anything extra in your letter instead.</li>
</ul>

<h2>Back the figure with evidence</h2>
<ul>
<li>GOV.UK describes the open market rent as the rent you would expect to get if you let the home again on the open market.</li>
<li>Form 4A tells the tenant that the tribunal's figure might be higher or lower than yours, but that they will not have to pay more than the rent you first proposed.</li>
<li>The tribunal's guidance says evidence from lettings that were actually agreed is stronger.</li>
<li>Our suggestion: before you write, note three to five similar homes nearby, with the rent, the size and where you saw it. You do not have to send it, but you will have it if the tenant goes to the tribunal.</li>
</ul>

{shop.writing(SITE_ID, "../", "No official page says a rent increase has to come with a letter, or what one should say. But GOV.UK does say to talk the increase over first, the dates on the form have to be right, and a tenant can take the figure to a tribunal. So the writing that helps is the friendly letter before, the checklist for the form, the cover letter with it, and a note of the rents you compared.", ["Letter: let's talk about the rent", "Checklist for Form 4A, question by question", "Cover letter to send with Form 4A", "Market rent evidence sheet, in case the tenant goes to the tribunal"])}

<h2>What the official pages do not say</h2>
<ul>
<li>That a landlord must send a letter as well as Form 4A, or what one should say.</li>
<li>That a landlord must give reasons for the increase.</li>
<li>How to work out the market rent. They only say what it means.</li>
</ul>
""",
        "faq": [("Can a landlord put the rent up with a letter?",
                 "Not on its own, for a private tenancy in England. GOV.UK says a landlord needs to follow the section 13 process, which uses Form 4A, every time the rent goes up, even if the increase has already been agreed with the tenants."),
                ("What should a rent increase letter say?",
                 "Our suggestion: the rent now, the new rent and start date exactly as on Form 4A, that the present rent is due until then, how to pay, and that the tenant can agree a change in writing or ask the First-tier Tribunal to decide before the start date."),
                ("Do I have to give a reason for a rent increase?",
                 "The official pages we read do not say a landlord must. GOV.UK does say to discuss any increase with the tenant first, and a tenant who thinks the new rent is above the open market rent can ask the First-tier Tribunal to decide."),
                ("How much notice does a landlord need to give for a rent increase?",
                 "At least 2 months. GOV.UK says the completed Form 4A must reach the tenant at least 2 months before the increase starts, and the rent can only go up once a year, and not in the first year of the tenancy."),
                ("Can I send the letter and Form 4A by email?",
                 "The GOV.UK guide for landlords lists email only if that is allowed in the tenancy agreement. Otherwise it lists in person or by post. See how to put the rent up with Form 4A for the ways the form itself gives.")],
        "sources": [(SRC_L_RENT, "Rent increases: a guide for landlords"),
                    (SRC_FORMS, "Form 4A: Landlord's notice proposing a new rent"),
                    (SRC_MR, "Apply for an open market rent determination")],
    },
    {
        "path": "reply-to-tenant-pet-request/",
        "short": "Replying to a pet request",
        "card": "For landlords: the 28 days to reply in writing, asking for more details, the reasons that may be fair and the ones that usually are not, and what to put in your reply.",
        "title": "Replying to a tenant's pet request: 28 days and fair reasons",
        "desc": "For private landlords in England: how to reply to a tenant's request to keep a pet. The 28 days, asking for more details, fair and unfair reasons to refuse, and what to put in the letter.",
        "h1": "Replying to a tenant's pet request: a guide for landlords",
        "lead": "Since 1 May 2026 a tenant in England can ask in writing to keep a pet, and the landlord has 28 days to reply in writing. A refusal needs a reason that stands up. This guide sets out what GOV.UK says, and what we suggest each kind of reply says.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Time to reply", "28 days, in writing"),
                  ("Need more details?", "Ask within the 28 days"),
                  ("Saying no", "Explain why"),
                  ("Saying yes", "Cannot be taken back")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who wants to keep a pet, see <a href="../can-landlord-refuse-pet/">can my landlord refuse a pet?</a>, which has a tool that works out the date an answer is due.</p>

<h2>The time limit</h2>
<ul>
<li><b>28 days, in writing.</b> GOV.UK tells landlords: you have 28 days to respond in writing.</li>
<li><b>More details.</b> GOV.UK says you can ask the tenant for more information about the pet if needed. Its example has the landlord asking within the 28 days.</li>
<li><b>Then the rest of the 28 days, or 7 more days.</b> Once the tenant has sent the details, GOV.UK says you have either the remainder of the original 28 days or an extra 7 days to give your final decision, whichever is later.</li>
<li><b>No reply from the tenant.</b> GOV.UK says that if the tenant does not respond when you ask for more information, you do not have to consider the request.</li>
<li>GOV.UK does not say exactly how the days are counted. Reply early rather than on the last day.</li>
</ul>

<h2>Reasons that may be fair</h2>
<p>GOV.UK says it may be reasonable to refuse when:</p>
<ul>
<li>another tenant has an allergy</li>
<li>the property is too small for a large pet or several pets</li>
<li>the pet is illegal to own</li>
<li>you are a leaseholder and the freeholder does not allow pets</li>
</ul>
<p><b>Leaseholders:</b> GOV.UK says you may need to ask your freeholder for permission, and to check the terms of your lease.</p>

<h2>Reasons that are usually not fair</h2>
<p>GOV.UK says it would usually be unreasonable to refuse if you:</p>
<ul>
<li>do not like pets</li>
<li>have had issues with tenants who had pets in the past</li>
<li>have had previous tenants with pets who damaged the property</li>
<li>have general concerns about potential damage in the future</li>
<li>think a pet might affect future rentals</li>
<li>know the tenant needs an assistance animal, such as a guide dog</li>
</ul>

<h2>What to put in your reply: our own lists</h2>
<p>GOV.UK does not give wording for a reply. These lists are our own suggestions, not legal requirements.</p>
<h3>If you need more details</h3>
<ol>
<li>The date you got the request, and the pet it is about.</li>
<li>Exactly what you need to know, for example the size of the animal or how much room it needs.</li>
<li>That you will give your decision once you have the details, and by when.</li>
</ol>
<h3>If the answer is yes</h3>
<ol>
<li>The pet you are agreeing to, described as in the request.</li>
<li>That a request for another pet would need asking again. GOV.UK says so.</li>
<li>A friendly line on reporting any damage early, so it can be put right.</li>
</ol>
<p>GOV.UK says that once you agree, you cannot change your mind or change the tenancy agreement, and that the tenant can still keep the pet if you try. So be sure before you say yes.</p>
<h3>If the answer is no</h3>
<ol>
<li>The pet the request was about, and the date you got it.</li>
<li><b>The reason,</b> about this pet and this home. GOV.UK says that if you refuse, you should explain why.</li>
<li>Any evidence behind it, such as the lease term that bans pets.</li>
<li>Whether a different pet, or the same pet later, might be possible.</li>
</ol>
<p>GOV.UK says a tenant who believes a refusal is unreasonable can challenge it: they can make a complaint to you, or apply to the court to start proceedings against you.</p>

<h2>Damage and deposits</h2>
<ul>
<li>GOV.UK says you can keep money from the deposit to cover repair costs caused by pet damage.</li>
<li>It says you may also be able to claim through insurance if you or the tenant have a relevant policy, but you cannot claim for the same damage twice.</li>
<li>The page we read does not say a landlord can require pet insurance or charge more for a pet. See the <a href="../rent-in-advance-rules/">limits on deposits and rent in advance</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "GOV.UK says a landlord has 28 days to respond to a pet request in writing, and should explain why if the answer is no. So every pet request needs a letter: one asking for more details if you need them, then a yes, or a no that gives a reason that stands up.", ["Letter asking for more details", "Letter saying yes", "Letter saying no, with the reasons that may be fair and the ones that usually are not"])}

<h2>What the official pages do not say</h2>
<ul>
<li>Any set wording for a reply.</li>
<li>How the 28 days and the 7 days are counted to the day.</li>
<li>Whether a landlord can attach conditions to a yes.</li>
</ul>
""",
        "faq": [("How long does a landlord have to reply to a pet request?",
                 "28 days, in writing. If you ask for more information, GOV.UK says you then have the remainder of the original 28 days or an extra 7 days to give a final decision, whichever is later."),
                ("What are fair reasons for a landlord to refuse a pet?",
                 "GOV.UK gives examples where refusing may be reasonable: another tenant has an allergy, the property is too small for a large pet or several pets, the pet is illegal to own, or you are a leaseholder and the freeholder does not allow pets."),
                ("Can I refuse a pet because a past tenant's pet caused damage?",
                 "GOV.UK says it would usually be unreasonable to refuse because previous tenants with pets damaged the property, or because of general concerns about damage in the future."),
                ("Do I have to give a reason for refusing a pet?",
                 "GOV.UK says that if you refuse a request for a pet, you should explain why. A tenant who thinks the refusal is unreasonable can complain to you or apply to the court."),
                ("Can I change my mind after agreeing to a pet?",
                 "No. GOV.UK says once you agree to your tenant having a pet, you cannot change your mind or change the tenancy agreement.")],
        "sources": [(SRC_PETS, "If a tenant wants a pet to live with them: a guide for landlords")],
    },
    {
        "path": "proof-of-serving-a-notice/",
        "short": "Proof you gave a notice",
        "card": "For landlords: how to give Form 3A or Form 4A, and how to keep a record that shows when and how the tenant got it, including the court's form N215.",
        "title": "Proof of serving a notice on a tenant: Form 3A, Form 4A and N215",
        "desc": "For private landlords in England: how to serve a Form 3A or Form 4A notice and keep proof. The ways the guidance lists, the N215 certificate of service, joint tenants and what the court needs.",
        "h1": "Proof you gave a notice: a guide for landlords",
        "lead": "A Form 3A or Form 4A notice is only as good as your proof that the tenant got it. Form 4A says you need to be able to show that you served it, and the government's guidance on Form 3A says it is important that you can evidence that you served it correctly. This guide sets out how to give each notice, and what record to keep.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Best way", "In person, the guidance says"),
                  ("Email", "Only if the tenancy agreement is clear it is agreed"),
                  ("Record", "Form N215, or 'served by' on the notice"),
                  ("Copies", "One for each tenant; keep the original")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who has been given a notice, start with the <a href="../eviction-notice-checker/">eviction notice checker</a> or the <a href="../rent-increase-checker/">rent increase checker</a>.</p>

<h2>Ways to give Form 3A</h2>
<p>The government's guidance for private landlords on Form 3A says:</p>
<ul>
<li><b>Follow your tenancy agreement first.</b> If it includes an agreement on how to serve the notice, follow that method.</li>
<li><b>In person,</b> which the guidance calls the most reliable method.</li>
<li><b>Deliver it to the property yourself.</b> If the tenant is not there, you can post it through the letterbox.</li>
<li><b>Registered post</b> to the property.</li>
<li><b>Email only</b> if the written tenancy agreement is clear that email is an agreed method of service.</li>
</ul>
<p>The notice period begins on the day the notice is served on the tenant or tenants. The guidance does not say which day a posted notice counts as served, so leave extra days if you post it. The full steps are in <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</p>

<h2>Ways to give Form 4A</h2>
<ul>
<li>Form 4A says: if your written tenancy agreement names agreed ways to serve a notice, use one of those. If it does not, you can hand it to the tenant in person, leave it at the tenant's address or send it by registered post.</li>
<li>The GOV.UK guide for landlords on rent increases lists in person, by post, and by email if that is allowed in the tenancy agreement.</li>
<li>Form 4A says you need to be able to show that you served the notice on your tenant. See <a href="../how-to-increase-rent-form-4a/">how to put the rent up with Form 4A</a>.</li>
</ul>

<h2>The record to keep</h2>
<ul>
<li><b>How and when.</b> The Form 3A guidance says you should keep a record of how and when the notice was served.</li>
<li><b>Two ways to record it.</b> It says to fill in the certificate of service, form N215, or write "served by [your name] on [the date]" on the notice.</li>
<li><b>Copies.</b> It says to keep the original form for your records and give a copy to each tenant named in the tenancy agreement.</li>
<li><b>What N215 is.</b> GOV.UK describes form N215 as the form to tell the civil court which documents you served and who you served them on.</li>
</ul>

<h2>Our own suggestions for the record</h2>
<p>The official pages ask for a record of how and when. These extra details are our own suggestions, not requirements:</p>
<ol>
<li>Which notice it was (Form 3A or Form 4A), and the dates written on it.</li>
<li>The name of each tenant it was given to.</li>
<li>The method, and the address or email address it went to.</li>
<li>The date and time, and who delivered it.</li>
<li>For registered post, keep the receipt and the tracking record.</li>
<li>A dated copy of exactly what was sent, including any cover letter.</li>
</ol>

<h2>What the court needs</h2>
<ul>
<li>The government's guide on repossessing a privately rented home says you need to provide a copy of the notice you gave your tenant to the court as part of your application.</li>
<li>It says you need to show the court that you gave the notice correctly and gave the right amount of notice.</li>
<li>It says you can also include a certificate of service (N215) giving details of who you served notice on and how and when. If the tenancy is in joint names, you need to provide an extra copy for each person.</li>
</ul>

{shop.writing(SITE_ID, "../", "The guidance on Form 3A asks you to keep a record of how and when the notice was served, and Form 4A says you need to be able to show you served it. If a case reaches court, you have to show you gave the notice correctly. So the writing that matters is a record made on the day, and a copy of everything you sent.", ["A record of how and when you gave a notice", "Checklist before you give Form 3A", "Cover letter to send with Form 3A", "Cover letter to send with Form 4A"])}

<h2>What the official pages do not say</h2>
<ul>
<li>Which day a posted notice counts as served.</li>
<li>Whether photos or a witness are needed. They ask only for a record of how and when.</li>
<li>Whether ordinary first or second class post is enough for Form 3A. The guidance lists registered post.</li>
</ul>
""",
        "faq": [("How do I prove I served a Form 3A notice?",
                 "The government's guidance on Form 3A says to keep a record of how and when the notice was served, either by filling in the certificate of service, form N215, or by writing 'served by [your name] on [the date]' on the notice. Keep the original and give a copy to each tenant."),
                ("What is the best way to serve a notice on a tenant?",
                 "The Form 3A guidance says to follow any method agreed in the written tenancy agreement. Otherwise it lists in person, which it calls the most reliable method, delivering it to the property yourself, or registered post."),
                ("Can I serve a notice by email?",
                 "For Form 3A, the guidance says only if the written tenancy agreement is clear that email is an agreed method of service. For a rent increase, the GOV.UK guide lists email only if that is allowed in the tenancy agreement."),
                ("What is form N215?",
                 "GOV.UK describes form N215, the certificate of service, as the form to tell the civil court which documents you served and who you served them on."),
                ("Do I need to serve each joint tenant?",
                 "The Form 3A guidance says to give a copy to each tenant named in the tenancy agreement. If a court claim follows, the government's guide says to provide an extra copy for each person on a joint tenancy.")],
        "sources": [(SRC_FORMS_PAGE, "Assured tenancy forms (Form 3A, Form 4A and the Form 3A guidance for private landlords)"),
                    (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026"),
                    (SRC_N215, "Certificate of service in civil cases: Form N215"),
                    (SRC_L_RENT, "Rent increases: a guide for landlords")],
    },
    {
        "path": "reply-to-tenant-notice-to-leave/",
        "short": "When a tenant gives notice",
        "card": "For landlords: the notice a tenant must give, the day it must end, ending early by agreement, joint tenants, a tenant who changes their mind, and what to put in your reply.",
        "title": "Tenant's notice to leave: how a landlord replies, and ending early",
        "desc": "For private landlords in England: what GOV.UK says when a tenant gives notice. 2 months at most, the end day, agreeing an earlier end in writing, joint tenants, and what to put in your reply.",
        "h1": "When a tenant gives notice to leave: a guide for landlords",
        "lead": "Since 1 May 2026 a private tenant in England can end their tenancy with notice in writing. GOV.UK sets out what notice you can ask for, when it must end, and when an earlier end or a change of mind needs your agreement in writing. This guide sets that out, with our own list for your reply.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Most notice you can ask for", "2 months"),
                  ("How they give it", "In writing: letter, email or text"),
                  ("Ending earlier", "Only if you agree, in writing"),
                  ("Change of mind", "Only if you agree, in writing")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who wants to leave, use the <a href="../tenant-notice-to-leave/">tenant's notice checker</a> to find the earliest day your tenancy can end.</p>

<h2>What the tenant must give</h2>
<ul>
<li><b>2 months at most.</b> GOV.UK tells landlords that the maximum notice you can ask your tenant for is 2 months. If the tenancy agreement does not say how much notice the tenant must give, they need to give at least 2 months.</li>
<li><b>In writing, their choice how.</b> GOV.UK says the notice must be in writing, for example by letter, email or text, and that you cannot tell your tenant how they should give their notice.</li>
<li><b>The end day.</b> GOV.UK says the notice must be given so that the tenancy ends on a day when the rent is due or the day before the rent is due.</li>
<li><b>Rent until then.</b> GOV.UK says the tenant will need to continue to pay rent during the notice period before the tenancy ends.</li>
</ul>

<h2>Ending earlier by agreement</h2>
<ul>
<li>GOV.UK says you can agree with your tenant to end the tenancy earlier or have a shorter notice period, and that this will need to be in writing.</li>
<li>It says the tenant can move out early without paying rent for the rest of the tenancy if you agree to this.</li>
<li><b>Joint tenants.</b> For a shorter notice period, GOV.UK says you and all the other joint tenants will need to agree.</li>
</ul>

<h2>Joint tenants</h2>
<ul>
<li>GOV.UK says that if a joint tenant wants to leave, one tenant will usually be able to end the joint tenancy without the agreement of the other tenants.</li>
<li>If the others want to stay on after the notice, GOV.UK says you and the other joint tenants must also agree. If you or they do not agree, the tenancy will need to end.</li>
</ul>

<h2>If the tenant changes their mind</h2>
<ul>
<li>GOV.UK says that if your tenant has given notice but changes their mind, they can only stay if you agree in writing. If you do not agree, the tenancy ends as planned.</li>
</ul>

<h2>What to put in your reply: our own list</h2>
<p>GOV.UK does not say a landlord must reply to a tenant's notice. A short reply in writing avoids doubt about the end date. This list is our own suggestion, not a legal requirement.</p>
<ol>
<li><b>That you have received the notice,</b> the date you got it, and how.</li>
<li><b>The end date</b> as you understand it, checked against the rent day.</li>
<li><b>Rent still due</b> until that date.</li>
<li><b>Any earlier date you agree to,</b> if you do, in writing, and signed by every joint tenant if there are several.</li>
<li><b>Arrangements for the end:</b> a time to check the home and hand back keys, and an address for any post.</li>
<li><b>The deposit:</b> how it will be dealt with. See <a href="../tenancy-deposit-protection-rules/">protecting a tenancy deposit</a>.</li>
</ol>

{shop.writing(SITE_ID, "../", "GOV.UK says a tenant's notice must be in writing, and that an earlier end, a shorter notice period, or a tenant staying on after changing their mind each needs your agreement in writing. So the writing that helps is a reply that sets out the end date, and a short agreement if you both choose an earlier one.", ["Reply to a tenant's notice to leave", "Agreement to end the tenancy early"])}

<h2>What the official pages do not say</h2>
<ul>
<li>That a landlord must reply to a tenant's notice.</li>
<li>Exactly how the 2 months is counted to the day.</li>
<li>What wording an agreement to end early must use.</li>
</ul>
""",
        "faq": [("How much notice does a tenant have to give a landlord in England?",
                 "GOV.UK tells landlords that the most notice you can ask a tenant for is 2 months, and that if the tenancy agreement does not say, the tenant needs to give at least 2 months. It must be in writing, and end on a day the rent is due or the day before."),
                ("Can I agree to let a tenant leave early?",
                 "Yes. GOV.UK says you can agree with your tenant to end the tenancy earlier or have a shorter notice period, and that this will need to be in writing."),
                ("Can one joint tenant end the tenancy?",
                 "GOV.UK says one tenant will usually be able to end the joint tenancy without the agreement of the other tenants. If the others want to stay, you and they must agree."),
                ("Can a tenant withdraw their notice?",
                 "Only if you agree in writing. GOV.UK says that if you do not agree, the tenancy will end as planned."),
                ("Can I tell a tenant how to give notice?",
                 "No. GOV.UK says you cannot tell your tenant how they should give their notice. It must be in writing, for example by letter, email or text.")],
        "sources": [(SRC_LEAVE, "If your tenant wants to leave: a guide for landlords")],
    },
    {
        "path": "final-rent-arrears-letter/",
        "short": "Final rent arrears letter",
        "card": "For landlords: the last letter before a notice for unpaid rent. What GOV.UK says about eviction for arrears, Universal Credit, the court, and what to put in the letter.",
        "title": "Final rent arrears letter before a Form 3A notice (England)",
        "desc": "For private landlords in England: what to put in the last letter about unpaid rent before a notice, the 3 months' rent test, Universal Credit, what a court can do, and what a letter must not say.",
        "h1": "Final rent arrears letter: before you give notice",
        "lead": "If friendly reminders have not worked, a last letter before a notice gives the tenant a clear picture and one more chance to pay or agree a plan. No official page says you must send one, so this guide sets out what GOV.UK says about eviction for arrears, and our own suggestions for the letter.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Letter required?", "No official page says so"),
                  ("Notice for arrears", "Form 3A, at least 4 weeks"),
                  ("Court approves eviction", "Rent 3 months late (13 weeks if weekly)"),
                  ("Universal Credit", "Payment to you possible at 2 months owed")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who owes rent, start with <a href="../rent-arrears-eviction/">eviction for rent arrears</a>, and get free advice from Shelter or Citizens Advice as soon as you can.</p>

<h2>Before you write: the breathing space check</h2>
<p>If you have been told the tenant is in a breathing space, the government's guidance for creditors limits contact about rent owed up to the day it started. See <a href="../rent-arrears-letter-to-tenant/">the first rent arrears letter</a> for what it stops, and what it does not.</p>

<h2>What GOV.UK says about eviction for rent arrears</h2>
<ul>
<li><b>A section 8 notice.</b> GOV.UK's page on rent arrears tells tenants that a landlord needs to use a section 8 notice, which since 1 May 2026 is Form 3A, and must give 4 weeks' notice to move out if the tenant is in rent arrears or frequently in rent arrears.</li>
<li><b>When a court approves it.</b> GOV.UK says a court will approve eviction if rent is 3 months late for rent paid monthly, or 13 weeks late for rent paid weekly or fortnightly.</li>
<li><b>Less than that.</b> GOV.UK says that if the rent is not that late, the court will consider whether eviction would be "reasonable and proportionate". It says a court can decide not to approve the eviction but set conditions, such as paying an amount regularly to clear the arrears.</li>
<li><b>Only a court can end it.</b> A notice does not make a tenant leave. If they stay, you have to apply to a court. See <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</li>
</ul>

<h2>Universal Credit</h2>
<ul>
<li><b>Paid straight to you.</b> GOV.UK says that if the tenant gets Universal Credit and is at least 2 months late on rent, the tenant or the landlord can ask for the rent to be paid straight to the landlord. It calls this an Alternative Payment Arrangement.</li>
<li><b>Arrears the court may ignore.</b> GOV.UK tells tenants who owe at least 3 months' rent that the court may ignore arrears where they have been assessed as entitled to a Universal Credit element for housing and have not received what they were supposed to get.</li>
<li>So check with the tenant whether a benefit payment is late before you count the arrears. More on asking for payment to you: <a href="../rent-arrears-steps-for-landlords/">unpaid rent, step by step</a>.</li>
</ul>

<h2>What to put in a final letter: our own list</h2>
<p>No official page says what this letter must contain, or that you must send it. This list is our own suggestion.</p>
<ol>
<li><b>The figures:</b> each missed payment with its date, anything received, and the total owed today. Enclose a rent statement.</li>
<li><b>The earlier letters</b> and their dates.</li>
<li><b>A last offer:</b> a date to pay in full, or to agree a written plan to clear what is owed alongside the normal rent.</li>
<li><b>What you may do next, stated plainly:</b> that you may give notice on Form 3A naming the rent arrears reasons, with at least 4 weeks' notice, and that only a court can decide whether the tenancy ends.</li>
<li><b>Universal Credit:</b> if they get it, that you can ask for the rent to be paid to you.</li>
<li><b>Where to get help.</b> GOV.UK tells tenants in arrears they can speak to a debt adviser, get advice from MoneyHelper, Shelter or Citizens Advice, and apply for a discretionary housing payment.</li>
<li><b>Your contact details,</b> and a copy kept with the date it was sent.</li>
</ol>

<h2>What a letter must not do</h2>
<ul>
<li><b>Say they must be out by a date.</b> Only a court can order a tenant to leave.</li>
<li><b>Threaten to change the locks or remove them.</b> GOV.UK says illegal eviction is a criminal offence.</li>
<li><b>Stand in for the notice.</b> A letter is not Form 3A.</li>
</ul>

<h2>The evidence a court asks for</h2>
<ul>
<li>The government's guide on repossessing a privately rented home lists a statement showing rent owed by the tenant as evidence.</li>
<li>For a claim only about rent, it points to the Possession Claim Online service, and says you need to give proof of payments due and received for up to two years.</li>
</ul>

{shop.writing(SITE_ID, "../", "No official page says a landlord must write before giving notice for arrears. But the court asks for a statement of rent owed and proof of payments due and received, and GOV.UK says a court can set conditions such as regular payments. So the writing that helps is a clear last letter, a plan in writing if you agree one, and a log of every payment.", ["Three letters, from a friendly reminder to the last one before a notice", "Repayment plan agreement", "Arrears log in Excel that works out the 3 months' rent test for you", "Checklist before you give Form 3A"])}

<h2>What the official pages do not say</h2>
<ul>
<li>That a private landlord must send a letter before giving notice for arrears.</li>
<li>How long to wait after the last letter.</li>
<li>Set wording for the letter.</li>
</ul>
""",
        "faq": [("Do I have to send a final letter before giving notice for rent arrears?",
                 "The official pages we read do not say a private landlord must. A last letter is our suggestion. A notice for rent arrears is given on Form 3A, and GOV.UK says the landlord must give 4 weeks' notice."),
                ("How much rent must be owed for a court to approve eviction?",
                 "GOV.UK says a court will approve eviction if rent is 3 months late for rent paid monthly, or 13 weeks late for rent paid weekly or fortnightly. If it is not that late, the court considers whether eviction would be reasonable and proportionate."),
                ("Can I get the tenant's Universal Credit paid to me?",
                 "GOV.UK says that if the tenant gets Universal Credit and is at least 2 months late on rent, the tenant or the landlord can ask for the rent to be paid straight to the landlord, called an Alternative Payment Arrangement."),
                ("What should a final rent arrears letter say?",
                 "Our suggestion: the figures with a rent statement, the earlier letters, a last date to pay or agree a plan, that you may give notice on Form 3A and only a court can end the tenancy, and where the tenant can get help."),
                ("Can the letter tell the tenant to leave?",
                 "No. Only a court can order a tenant to leave, and GOV.UK says illegal eviction is a criminal offence.")],
        "sources": [(SRC_PR_ARREARS, "Private renting: rent arrears"),
                    (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026"),
                    (SRC_BREATHING, "Debt Respite Scheme (Breathing Space) guidance for creditors")],
    },
    {
        "path": "rent-arrears-repayment-plan/",
        "short": "Rent arrears repayment plan",
        "card": "For landlords: agreeing a plan to clear unpaid rent. What GOV.UK says about plans, the court and suspended orders, and what to put in a written plan.",
        "title": "Rent arrears repayment plan: agreeing one in writing (England)",
        "desc": "For private landlords in England: what GOV.UK says about repayment plans for unpaid rent, what a court can do, suspended possession orders, and what to put in a written plan.",
        "h1": "Rent arrears repayment plan: agreeing one in writing",
        "lead": "When a tenant falls behind but can pay something, a written plan to clear the arrears alongside the normal rent is often the quickest way to get paid. No official page says a private landlord must offer one, so this guide sets out what GOV.UK says about plans and the court, and our own suggestions for the plan.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Plan required?", "No official page says so"),
                  ("Court approves eviction", "Rent 3 months late (13 weeks if weekly)"),
                  ("Less than that", "Court can set conditions, like regular payments"),
                  ("Suspended order broken", "Ask the court for a warrant (N325A)")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant who owes rent, start with <a href="../rent-arrears-eviction/">eviction for rent arrears</a>, and get free advice from Shelter or Citizens Advice as soon as you can.</p>

<h2>What GOV.UK tells tenants about a plan</h2>
<ul>
<li><b>Talk to the landlord.</b> GOV.UK's guide for tenants facing a notice tells them to speak to their landlord or agent, who may agree to reduce the rent or set up a repayment plan.</li>
<li><b>Stick to it.</b> It says that if a tenant agrees a plan to pay off the rent they owe, it is important they stick to it, and that they should talk to the landlord if they cannot keep to it.</li>
<li><b>Paying regularly helps.</b> It tells tenants that paying an amount regularly may help them keep their home if the case goes to court.</li>
<li><b>Before a hearing.</b> It says the tenant and landlord should try to reach a settlement before the hearing, and that the landlord may agree to let the tenant stay if they repay any rent owed through a monthly plan. It also says a mediator may help them agree a repayment plan together.</li>
</ul>

<h2>Why a plan matters if it reaches court</h2>
<ul>
<li><b>When a court approves eviction.</b> GOV.UK says a court will approve eviction if rent is 3 months late for rent paid monthly, or 13 weeks late for rent paid weekly or fortnightly.</li>
<li><b>Less than that.</b> GOV.UK says that if the rent is not that late, the court will consider whether eviction would be "reasonable and proportionate". It says a court can decide not to approve the eviction but set conditions, for example paying an amount regularly to clear the arrears.</li>
<li><b>Paid in full.</b> GOV.UK says a judge may dismiss the case if the tenant has paid any rent that was owed. Then no possession order is made. See <a href="../rent-arrears-eviction/">eviction for rent arrears</a> for the three reasons and the 3 months' rent test.</li>
</ul>

<h2>Suspended possession orders</h2>
<ul>
<li><b>What one is.</b> GOV.UK's guide for landlords says a suspended order means the tenant can stay if they make the payments stated in the order and obey any other conditions in it.</li>
<li><b>If the tenant breaks it.</b> GOV.UK says you can ask the court for a warrant for possession if the tenant breaks the terms of a suspended order. Where the terms were about rent arrears or other money, the form is N325A. The fee it gives is £148.</li>
<li><b>The tenant can ask too.</b> GOV.UK says the tenant can apply to suspend the warrant, and the judge could delay the eviction or let the tenant stay if they show their circumstances have changed.</li>
</ul>

<h2>Universal Credit and a breathing space</h2>
<ul>
<li><b>Paid straight to you.</b> GOV.UK says that if the tenant gets Universal Credit and is at least 2 months late on rent, the tenant or the landlord can ask for the rent to be paid straight to the landlord. DWP can also take a set amount for arrears: see <a href="../rent-arrears-steps-for-landlords/">unpaid rent, step by step</a>.</li>
<li><b>During a breathing space,</b> the government's guidance for creditors limits contact about rent owed up to the day it started. Talk about a plan for those arrears only if the tenant asks you to.</li>
</ul>

<h2>What to put in a written plan: our own list</h2>
<p>No official page says what a private landlord's repayment plan must contain. This list is our own suggestion.</p>
<ol>
<li><b>Both names, the address, and the date</b> the plan is agreed.</li>
<li><b>The total owed today,</b> with a rent statement attached.</li>
<li><b>The normal rent,</b> and that it is still due in full on the usual day.</li>
<li><b>The extra amount</b> towards the arrears, how often, and the first and last payment dates.</li>
<li><b>What happens if a payment is missed:</b> that the tenant should tell you at once, and that you may then take the next step. Keep it calm and factual.</li>
<li><b>That the plan does not change the tenancy</b> or the rent.</li>
<li><b>Where to get help.</b> GOV.UK tells tenants in arrears they can speak to a debt adviser, get advice from MoneyHelper, Shelter or Citizens Advice, and apply for a discretionary housing payment.</li>
<li><b>Both signatures,</b> a copy for each of you, and each payment written in your arrears log.</li>
</ol>

<h2>Keep it realistic</h2>
<ul>
<li>A plan the tenant cannot afford is broken in the first month. Ask what they can pay after the normal rent. This is our tip, not a rule.</li>
<li>Do not let a plan stand in for a notice if one is needed later. A notice for arrears is given on Form 3A with at least 4 weeks' notice: see <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</li>
<li>If the plan is not working, see the <a href="../final-rent-arrears-letter/">final rent arrears letter</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "No official page says what a repayment plan must contain. But GOV.UK tells tenants to stick to a plan they agree, and a court asks for a statement of rent owed. So the writing that helps is a short signed plan with the figures and dates, and a log of every payment against it.", ["Repayment plan agreement", "Arrears log in Excel that works out the 3 months' rent test for you", "Three letters, from a friendly reminder to the last one before a notice"])}

<h2>What the official pages do not say</h2>
<ul>
<li>That a private landlord must offer a repayment plan.</li>
<li>How much a tenant should pay each month towards arrears.</li>
<li>Set wording for a plan.</li>
</ul>
""",
        "faq": [("Does a landlord have to agree a repayment plan for rent arrears?",
                 "The official pages we read do not say a private landlord must. GOV.UK tells tenants to speak to their landlord, who may agree to set up a repayment plan, and says that paying an amount regularly may help them keep their home if the case goes to court."),
                ("Can a court stop an eviction if the tenant is paying off the arrears?",
                 "GOV.UK says that if rent is less than 3 months late (13 weeks if paid weekly or fortnightly), the court considers whether eviction would be reasonable and proportionate, and can set conditions such as paying an amount regularly to clear the arrears."),
                ("What is a suspended possession order?",
                 "GOV.UK says it means the tenant can stay if they make the payments stated in the order and obey any other conditions in it. If the tenant breaks the terms, the landlord can ask the court for a warrant for possession, on form N325A where the terms were about rent arrears."),
                ("What should a rent arrears repayment plan include?",
                 "Our suggestion: the total owed with a rent statement, that the normal rent is still due, the extra amount and dates, what happens if a payment is missed, where to get help, and both signatures.")],
        "sources": [(SRC_TENANT_NOTICES, "Notices of possession served from 1 May 2026: a guide for tenants"),
                    (SRC_PR_ARREARS, "Private renting: rent arrears"),
                    (SRC_ORDERS, "Evicting tenants: possession hearings and orders"),
                    (SRC_ORDER_BROKEN, "Evicting tenants: if tenants do not follow a possession order"),
                    (SRC_BREATHING, "Debt Respite Scheme (Breathing Space) guidance for creditors")],
    },
    {
        "path": "renters-rights-act-information-sheet/",
        "short": "The Information Sheet",
        "card": "For landlords: who had to give the Renters' Rights Act Information Sheet, the exact PDF and never a link, one copy for each named tenant, the £7,000 fine, and a cover note to copy.",
        "title": "Renters' Rights Act Information Sheet 2026: who must give it and how",
        "desc": "For private landlords in England: who had to give tenants the Renters' Rights Act Information Sheet 2026 by 31 May 2026, why it must be the exact PDF and never a link, the fine of up to £7,000, the one-month rule after an old notice, and a cover note to copy.",
        "h1": "The Renters' Rights Act Information Sheet: who must give it, and how",
        "lead": "The Renters' Rights Act Information Sheet 2026 is a four-page government PDF that tells tenants how their tenancy changed on 1 May 2026. Most landlords and letting agents in England had to give it to tenants who were already renting, by 31 May 2026. This page sets out what GOV.UK says about who, how and the fine, with a short cover note you can copy.",
        "checked": "4 December 2026",
        "checked_iso": "2026-12-04",
        "facts": [("Deadline", "31 May 2026"),
                  ("Who gets one", "Every tenant named on the agreement"),
                  ("How", "The exact PDF: printed, or attached. Never a link"),
                  ("Fine", "Up to £7,000")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant, it tells you what you should have been given.</p>

<h2>Where to get it</h2>
<p>The Information Sheet is free. GOV.UK says it is only valid when downloaded from its own page, and that you must give the exact PDF found there: <a href="{SRC_INFO_SHEET}" rel="noopener">The Renters' Rights Act Information Sheet 2026 on GOV.UK</a>. The file is 4 pages long. Do not retype it, shorten it or put it into your own document.</p>

<h2>Who had to give it</h2>
<ul>
<li><b>Most landlords and letting agents.</b> GOV.UK says most landlords and letting agents must have given the Information Sheet to their tenants by 31 May 2026.</li>
<li><b>Which tenancies.</b> GOV.UK says it must be given if the tenancy is an assured or assured shorthold tenancy and has a wholly or partly written record of its terms, which includes a written tenancy agreement. In GOV.UK's guide for landlords this is for tenancies that started before 1 May 2026.</li>
<li><b>If an agent manages the home.</b> GOV.UK says that if a letting agent manages the property for you, the agent must have given the Information Sheet to the tenant, even if you have also given it.</li>
<li><b>Lodgers.</b> GOV.UK says you do not need to give it to lodgers. See <a href="../renting-a-room-to-a-lodger/">renting a room to a lodger</a>.</li>
<li><b>Some social landlords.</b> GOV.UK says a social landlord letting a non-social tenancy may have needed to give it.</li>
<li><b>Your old agreement stays.</b> GOV.UK says the law does not require you to change or re-issue any existing written tenancy agreement.</li>
</ul>

<h2>Who gets a copy</h2>
<p>GOV.UK says a copy must be given to <b>every tenant named on the tenancy agreement</b>. With three joint tenants, that is three copies, or one message sent to all three with the PDF attached.</p>

<h2>How to give it</h2>
<ul>
<li><b>On paper:</b> GOV.UK says you can print a hard copy and post it or give it to the tenants by hand.</li>
<li><b>As a file:</b> GOV.UK says you can send the PDF electronically as an attachment, for example to an email or a text message.</li>
<li><b>Never as a link.</b> GOV.UK says you must not email or text a link to the PDF to the tenant, as this will not be valid.</li>
<li><b>Large print, easy read or braille.</b> GOV.UK has a large print copy and an easy read copy, and braille on request. It says that if you give a tenant one of these, you must also give them the official Information Sheet PDF. It says it does not provide copies in other languages, or a copy that can be edited.</li>
</ul>

<h2>The fine</h2>
<p>GOV.UK says: give the Information Sheet by 31 May 2026, or you could be fined up to £7,000. For the other fines under the new rules, see <a href="../landlord-fines-and-banning-orders/">landlord fines and banning orders</a>.</p>

<h2>If you gave a section 21 or section 8 notice before 1 May 2026</h2>
<p>GOV.UK has a separate rule for landlords who gave a valid section 21 or section 8 notice to their tenant before 1 May 2026. Where the tenancy becomes an assured periodic tenancy after 1 May 2026, because the notice is no longer valid or the court case ended without possession being granted, GOV.UK says the landlord then has <b>one month</b> to give the tenants the Information Sheet. The month runs from the date the notice is no longer valid, or from when the court process has finished. See <a href="../section-21-notice-still-valid/">is my section 21 notice still valid?</a></p>

<h2>Tenancies with nothing in writing, and new tenancies</h2>
<ul>
<li><b>A spoken agreement only, started before 1 May 2026.</b> GOV.UK's guide for landlords says these tenants had to be given written information about the key terms of the tenancy instead, also by 31 May 2026.</li>
<li><b>A tenancy made after 1 May 2026.</b> GOV.UK says you must give certain written information about the key terms, and could be fined up to £7,000 if you do not. See <a href="../written-information-for-new-tenants/">written information for a new tenant</a>, which lists every item.</li>
</ul>

<h2>If you missed 31 May</h2>
<p>GOV.UK's pages give the deadline and the fine. They do not say what a landlord who missed the deadline should do, or whether giving it late changes the fine. So we cannot tell you that giving it now puts things right. Our own view is that a tenant who has the sheet is better informed than one who has not, and that a dated record of what you sent is worth keeping. If you are worried about a fine, speak to a solicitor or a landlord association about your own case.</p>

<h2>A cover note you can copy</h2>
<p>This wording is ours, not the government's. No official page says a cover note is needed. It simply makes clear what you sent and when. Change the parts in square brackets, attach the PDF itself, and keep a copy.</p>
<div class="note">
<p>Dear [tenant's name],</p>
<p>I attach the government's Renters' Rights Act Information Sheet 2026. It explains how tenancies like yours changed on 1 May 2026 under the Renters' Rights Act 2025.</p>
<p>It is the official document from GOV.UK, sent as it was published. Your tenancy agreement has not been replaced, and you do not need to sign or return anything.</p>
<p>[If there is more than one tenant: I have sent a copy to each tenant named on the agreement.]</p>
<p>Yours sincerely,<br>[your name]<br>[date]</p>
</div>

<h2>Our own tips</h2>
<ul>
<li>Check your sent emails for the attachment. If you only sent a link, GOV.UK says that was not valid.</li>
<li>Keep a note of the date, how you sent it and to whom, for each named tenant. See <a href="../proof-of-serving-a-notice/">proof you gave a notice</a>.</li>
<li>If an agent manages the home, ask them in writing for the date they gave it to each tenant.</li>
<li>For the rest of what changed, see the <a href="../landlord-checklist-renters-rights-act/">landlord checklist</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "The Information Sheet is free from GOV.UK and must be given as the exact PDF, so nobody can sell it to you and the Landlord Paperwork Pack does not contain it. What the pack has is the paperwork that comes after it: every key rule and date in short, a record of how and when you gave something to a tenant, and a tracker for the dates of all your tenancies.", ["The new rules at a glance: every key number and date on two pages", "A record of how and when you gave a notice", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li>What to do if you missed 31 May 2026, or whether giving the sheet late affects a fine.</li>
<li>Whether a cover note is needed. None is asked for.</li>
<li>How a council decides the amount of a fine.</li>
</ul>
""",
        "faq": [("Who must give the Renters' Rights Act Information Sheet?",
                 "GOV.UK says most landlords and letting agents in England must have given it to their tenants by 31 May 2026, where the tenancy is an assured or assured shorthold tenancy with a wholly or partly written record of its terms. If an agent manages the property, the agent must have given it, even if the landlord also did."),
                ("Can I send a link to the Information Sheet?",
                 "No. GOV.UK says you must not email or text a link to the PDF, as this will not be valid. Give a printed copy by post or by hand, or send the exact PDF as an attachment to an email or text message."),
                ("Does every tenant need their own copy?",
                 "GOV.UK says a copy must be given to every tenant named on the tenancy agreement. You do not need to give it to lodgers."),
                ("What is the fine for not giving the Information Sheet?",
                 "GOV.UK says you must give it by 31 May 2026 or you could be fined up to £7,000."),
                ("What if I gave a section 21 or section 8 notice before 1 May 2026?",
                 "GOV.UK says that where the tenancy becomes an assured periodic tenancy because the notice is no longer valid or the court case ended without possession, the landlord has one month to give the Information Sheet, from the date the notice stopped being valid or the court process finished."),
                ("I missed 31 May 2026. What should I do?",
                 "GOV.UK's pages give the deadline and the fine but do not say what to do if you missed it. Get advice on your own case from a solicitor or a landlord association.")],
        "sources": [(SRC_INFO_SHEET, "The Renters' Rights Act Information Sheet 2026"),
                    (SRC_INFO_SHEET_FORMATS, "The Renters' Rights Act Information Sheet 2026: alternative formats"),
                    (SRC_GUIDE_WRITTEN, "Assured periodic tenancies, a guide for landlords: written information you need to give to your tenant")],
    },
    {
        "path": "written-information-for-new-tenants/",
        "short": "Written information for a new tenant",
        "card": "For landlords: the key terms you must give a new tenant in writing before the tenancy is agreed, item by item, the £7,000 fine, and the Information Sheet for older tenancies.",
        "title": "Written information landlords must give a new tenant (England, 2026)",
        "desc": "For private landlords in England: the written information about key terms you must give a new tenant before agreeing a tenancy since 1 May 2026, item by item from the government's guidance, the fine, and the Information Sheet.",
        "h1": "Written information for a new tenant: what to give, and when",
        "lead": "Since 1 May 2026, a private landlord in England must give every new tenant written information about the key terms of the tenancy, before the tenancy is signed or agreed. This page lists what the government's guidance says it must cover, in plain English, and what applied to tenancies that began before then.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("When", "Before you sign or agree the tenancy"),
                  ("Where", "In the tenancy agreement, or separately"),
                  ("Fine if you do not", "Up to £7,000"),
                  ("Older tenancies", "Information Sheet, by 31 May 2026")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords. If you are a tenant, the same list tells you what your landlord should have given you.</p>

<h2>When you must give it</h2>
<ul>
<li><b>Every new tenancy since 1 May 2026.</b> GOV.UK says you need to give this information when you create a new tenancy on or after 1 May 2026, before you sign a tenancy agreement or otherwise agree the tenancy, for example before you agree it verbally.</li>
<li><b>In the agreement or on its own.</b> GOV.UK says you may include it in a written tenancy agreement, but you can give it separately. The guidance says you do not need to use the exact wording in the law, but the information must be covered.</li>
<li><b>It is the minimum.</b> The guidance says the list is the minimum you must give. You can add other terms, as long as they comply with the law.</li>
<li><b>The fine.</b> GOV.UK says that if you do not, your tenant could complain to the local council, and you could receive a fine of up to £7,000.</li>
</ul>

<h2>What it must cover</h2>
<p>From the government's guidance for landlords and agents, in our words. Some items only apply in certain cases, and the guidance says when.</p>
<ol>
<li><b>Your name,</b> and any joint landlords.</li>
<li><b>A postal address in England or Wales</b> where the tenant can send legal notices. It need not be your home, but you must be able to receive post there. A phone number and email address are optional.</li>
<li><b>The names of all tenants,</b> including joint tenants.</li>
<li><b>The address</b> of the home.</li>
<li><b>The start date:</b> the first day the tenant is allowed to move in.</li>
<li><b>The rent and when it is due.</b></li>
<li><b>Rent increases:</b> a statement that you will serve a notice under section 13 of the Housing Act 1988 to propose a new rent. See <a href="../how-to-increase-rent-form-4a/">putting the rent up with Form 4A</a>.</li>
<li><b>Bills:</b> which bills the rent covers, and for any bills paid to you separately, what they cover, how much and when.</li>
<li><b>The deposit amount,</b> if you take one. The deposit scheme information has its own 30-day rule. See <a href="../tenancy-deposit-protection-rules/">protecting a tenancy deposit</a>.</li>
<li><b>The notice the tenant must give to leave,</b> which cannot be more than two months. If you leave it out, it is two months. See <a href="../tenant-notice-to-leave/">a tenant's notice to leave</a>.</li>
<li><b>How you can end the tenancy:</b> that in most cases only with a court's possession order, usually after a possession notice on the correct form naming the ground or grounds, with notice that depends on the ground. See <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</li>
<li><b>Prior notice of certain grounds,</b> if you may use them: grounds 2ZA to 2ZD, 4, 4A, 5 to 5H or 18. The guidance says that without it you may be fined up to £7,000, and that ground 4A (student lets) cannot be used at all.</li>
<li><b>Fitness for human habitation:</b> that section 9A of the Landlord and Tenant Act 1985 requires you to keep the home fit for human habitation.</li>
<li><b>Repairs:</b> that section 11 of the same Act requires you to keep the structure and outside in repair, and the water, gas, electricity, sanitation and heating installations in repair and working. See <a href="../tenant-repair-request/">when a tenant asks for a repair</a>.</li>
<li><b>Electrical safety:</b> that the 2020 regulations require you to meet the standards, have the electrics inspected and tested by a qualified person at least every five years, and give the tenant a copy of the report. See <a href="../landlord-gas-and-electrical-safety/">gas and electrical safety</a>.</li>
<li><b>Gas safety,</b> if there is a gas fitting: that the 1998 regulations require you to keep gas fittings and flues safe, have them checked, and give each tenant a copy of the report.</li>
<li><b>Disability adaptations:</b> that section 190 of the Equality Act 2010 stops you unreasonably refusing a disabled tenant's request to make an improvement, where it applies, and where the definitions are.</li>
<li><b>Pets:</b> that the tenant can keep a pet if they ask under section 16A of the Housing Act 1988 and you consent, and that you cannot unreasonably refuse. See <a href="../reply-to-tenant-pet-request/">replying to a pet request</a>.</li>
<li><b>Supported accommodation,</b> only if the tenancy is for that purpose.</li>
</ol>

<h2>Tenancies that began before 1 May 2026</h2>
<ul>
<li><b>With a written agreement or record:</b> GOV.UK says you did not need to give this information. Instead you had to give every tenant named on the agreement the Renters' Rights Act Information Sheet 2026 by 31 May 2026.</li>
<li><b>The exact PDF.</b> GOV.UK says you must give the exact PDF from its page, on paper or attached to an email or text, and must not email or text a link to it, as that will not be valid. It says you do not need to give it to lodgers.</li>
<li><b>A verbal tenancy with nothing in writing:</b> GOV.UK says you cannot give the Information Sheet, and had to give the written information about key terms instead, by 31 May 2026.</li>
<li><b>The fine</b> for not giving the Information Sheet is also up to £7,000, GOV.UK says.</li>
<li><b>If you missed it,</b> GOV.UK's pages give the deadline but say nothing about giving it late. Get advice on your own case.</li>
<li>More on this, with a cover note to copy: <a href="../renters-rights-act-information-sheet/">the Information Sheet, who must give it and how</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Check your tenancy agreement against the list above before the next tenancy, item by item. Many agreements already cover most of it.</li>
<li>Keep a record of when and how you gave it to each tenant, as you would for a notice. See <a href="../proof-of-serving-a-notice/">proof you gave a notice</a>.</li>
<li>Give each joint tenant their own copy.</li>
</ul>

{shop.writing(SITE_ID, "../", "The written information has to be given before the tenancy is agreed, and there is a fine of up to £7,000 if it is not. The Landlord Paperwork Pack does not include a tenancy agreement or a written statement. It has the paperwork around the start of a tenancy: what you can take before move-in, every key rule and date in short, and a tracker for your tenancies' dates.", ["Money before move-in: what you can and cannot take", "The new rules at a glance: every key number and date on two pages", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li>A government template or model wording for the written information.</li>
<li>Whether email is enough for a new tenant's written information. (For the Information Sheet, GOV.UK allows the PDF attached to an email.)</li>
</ul>
""",
        "faq": [("What written information must a landlord give a new tenant?",
                 "Since 1 May 2026, the key terms of the tenancy: who the landlord is and an address for notices, the tenants, the address, the start date, the rent and when it is due, rent increases, bills, the deposit, notice to leave, how the landlord can end the tenancy, and the landlord's duties on fitness, repairs, electrical and gas safety, disability adaptations and pets. The government's guidance gives the full list."),
                ("When must the written information be given?",
                 "GOV.UK says before you sign a tenancy agreement or otherwise agree the tenancy, for every new tenancy created on or after 1 May 2026. It can be in the tenancy agreement or given separately."),
                ("What is the fine for not giving it?",
                 "GOV.UK says the tenant could complain to the local council, and the landlord could receive a fine of up to £7,000."),
                ("Do existing tenants need the written information?",
                 "Not if there was a written agreement or record. Those tenants had to be given the Renters' Rights Act Information Sheet 2026 by 31 May 2026. Tenants with only a verbal agreement had to be given the written information instead, by the same date."),
                ("Can I email the Information Sheet?",
                 "GOV.UK says you can attach the exact PDF to an email or text, or give a printed copy, but must not email or text a link to it, as that will not be valid.")],
        "sources": [(SRC_WRITTEN_INFO, "Tenancy agreements: written information for your tenant"),
                    (SRC_WI_PDF, "Written information that must be given to tenants: guidance for landlords and agents (PDF)"),
                    (SRC_INFO_SHEET, "The Renters' Rights Act Information Sheet 2026")],
    },
    {
        "path": "holding-deposit-rules/",
        "short": "Holding deposit rules",
        "card": "For landlords and tenants: the one week's rent cap, the 15-day deadline, when it must be paid back within 7 days, and when it can be kept. With a date tool.",
        "title": "Holding deposit rules: 15 days, 7 days and when it can be kept (England)",
        "desc": "The holding deposit rules for private renting in England: up to one week's rent, the 15-day deadline for agreement, repayment within 7 days, when a landlord can keep it and the written reasons. With a date tool.",
        "h1": "Holding deposit rules: the 15 days, the 7 days, and when it can be kept",
        "lead": "A holding deposit reserves a home while the landlord does checks. The law caps it, sets a deadline for the tenancy to be agreed, and says when it must be paid back and when it can be kept. This page sets out the rules from the Tenant Fees Act 2019 and GOV.UK, with a tool that works out the dates.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Most it can be", "1 week's rent"),
                  ("Deadline for agreement", "15th day from receipt, unless agreed in writing"),
                  ("Paying it back", "Within 7 days"),
                  ("Keeping it", "Reasons in writing within 7 days")],
        "tool": """
<h2>Work out the dates</h2>
<div class="card">
<label for="hdrec">Day the holding deposit was received</label>
<input type="date" id="hdrec">
<button id="hdgo" type="button">Show the dates</button>
</div>
<div id="hdout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function add(d,n){var x=new Date(d.getTime());x.setUTCDate(x.getUTCDate()+n);return x;}
function nice(d){return d.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
$('hdgo').addEventListener('click',function(){
  var v=$('hdrec').value,out=$('hdout');
  if(!v){out.innerHTML='<div class="result warn"><div class="big">Please pick the date.</div></div>';return;}
  var r=new Date(v+'T00:00:00Z'),dl=add(r,14),pay=add(dl,6);
  out.innerHTML='<div class="result"><div class="big">Deadline for agreement: '+nice(dl)+'</div><ul>'
    +'<li>That is the 15th day, counting '+nice(r)+' as day 1, unless a different day was agreed in writing.</li>'
    +'<li>If no tenancy is agreed by then, the deposit must be paid back by <b>'+nice(pay)+'</b> (7 days, counting the deadline as day 1), unless the landlord is keeping it for one of the reasons below and has said why in writing by that day.</li>'
    +'<li>If the tenancy is agreed, or the landlord decides not to go ahead, the 7 days start on that day instead.</li>'
    +'<li>Our own count of the days in the law. Check the dates yourself before relying on them.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The cap</h2>
<ul>
<li><b>One week's rent at most.</b> GOV.UK's guidance for tenants says the maximum holding deposit is equal to 1 week's rent. The landlords' guide says it is to reserve the property while the landlord carries out checks. To work out a week's rent, see the calculator on <a href="../rent-in-advance-rules/">rent in advance and deposits</a>.</li>
<li><b>No rent before signing.</b> Since 1 May 2026 a landlord cannot ask for or take rent before the tenancy agreement is signed. A holding deposit is allowed. See <a href="../rent-in-advance-rules/">rent in advance and deposits</a>.</li>
</ul>

<h2>The deadline for agreement: 15 days</h2>
<ul>
<li><b>The law.</b> Schedule 2 to the Tenant Fees Act 2019 sets the deadline as the fifteenth day of the period beginning with the day the landlord or agent receives the holding deposit.</li>
<li><b>A different day.</b> It says the landlord or agent may agree with the tenant in writing that a different day is to be the deadline.</li>
</ul>

<h2>When it must be paid back: 7 days</h2>
<ul>
<li><b>Three cases.</b> The schedule says the deposit must be repaid if the tenancy agreement is entered into, if the landlord decides before the deadline not to go ahead, or if no agreement is made by the deadline.</li>
<li><b>Within 7 days</b> beginning with the date of the tenancy agreement, the date the landlord decides not to go ahead, or the deadline, as the case may be.</li>
<li><b>Towards the rent or deposit instead.</b> With the tenant's consent, it can be put towards the first rent payment or the tenancy deposit. GOV.UK says the same. Once the person becomes a tenant, GOV.UK says a holding deposit used this way becomes a deposit that must be protected: see <a href="../tenancy-deposit-protection-rules/">protecting a tenancy deposit</a>.</li>
</ul>

<h2>When a landlord can keep it</h2>
<p>The schedule lists these cases (in our words):</p>
<ul>
<li><b>False or misleading information</b> from the tenant, where the landlord is reasonably entitled to take it into account.</li>
<li><b>The tenant pulls out</b> before the deadline.</li>
<li><b>The tenant fails to take all reasonable steps</b> to enter into the agreement by the deadline, where the landlord (and any agent) took all reasonable steps.</li>
<li><b>A Right to Rent problem:</b> the landlord is barred by section 22 of the Immigration Act 2014 from letting to the person, and neither the landlord nor an agent knew or could reasonably have known before taking the deposit. See <a href="../right-to-rent-checks/">right to rent checks</a>.</li>
<li><b>Not if the landlord is at fault.</b> The schedule says the "pulled out" and "reasonable steps" cases do not apply if, before the deadline, the landlord or agent asked for a banned payment or behaved so that it would be unreasonable to expect the tenant to go ahead.</li>
</ul>
<ul>
<li><b>Written reasons within 7 days.</b> The schedule says that if the landlord intends not to repay, it must give a notice in writing explaining why within the 7 days, or else repay it. GOV.UK's guidance for tenants says: "If your landlord keeps the holding deposit they must tell you why in writing within 7 days."</li>
</ul>

<h2>Our own tips for landlords</h2>
<ul>
<li>Write down the day you received the deposit and the deadline, and send the tenant a note of both.</li>
<li>If you need longer for checks, agree a new deadline in writing before the 15th day.</li>
<li>If you are keeping it, put the reason and the facts in writing in the 7 days, and keep a copy.</li>
</ul>

{shop.writing(SITE_ID, "../", "The holding deposit runs to dates set in law: the 15th day for agreement and 7 days to repay or to give reasons in writing. So the writing that helps is a note of the day you received it and the deadline, and a clear list of what you can and cannot take before move-in.", ["Money before move-in: what you can and cannot take", "Advert and offers checklist for the ban on bidding wars", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li>A set form for the written reasons.</li>
<li>Whether a deadline can be moved after it has passed.</li>
</ul>
""",
        "faq": [("How much can a holding deposit be?",
                 "GOV.UK says the maximum holding deposit is equal to 1 week's rent."),
                ("How long can a landlord keep a holding deposit before the tenancy is agreed?",
                 "The Tenant Fees Act 2019 sets a deadline for agreement of the fifteenth day beginning with the day the deposit is received, unless a different day is agreed in writing. GOV.UK tells tenants the landlord can hold it for 15 days unless a longer or shorter period is agreed in writing."),
                ("When must a holding deposit be paid back?",
                 "Within 7 days of the tenancy agreement being made, of the landlord deciding not to go ahead, or of the deadline passing with no agreement. With the tenant's consent it can go towards the first rent or the tenancy deposit instead."),
                ("When can a landlord keep a holding deposit?",
                 "The Act lists false or misleading information, the tenant pulling out, the tenant failing to take all reasonable steps to agree the tenancy, and a Right to Rent bar the landlord could not have known about. The landlord must explain why in writing within 7 days, or repay it."),
                ("Does a holding deposit have to be protected?",
                 "Not while it is a holding deposit. GOV.UK says that once the person becomes a tenant, a holding deposit used towards the deposit must be protected.")],
        "sources": [(SRC_TFA_S2, "Tenant Fees Act 2019, Schedule 2: treatment of holding deposit"),
                    (SRC_TFA_TENANTS, "Tenant Fees Act 2019: guidance for tenants"),
                    (SRC_ADVANCE, "Rent in advance and deposits: a guide for landlords")],
    },
    {
        "path": "tenant-repair-request/",
        "short": "When a tenant asks for a repair",
        "card": "For landlords: which repairs are yours by law, what to tell the tenant, visiting with 24 hours' notice, what the council can do, and Awaab's Law for private renting.",
        "title": "Tenant repair request: a landlord's duties and reply (England)",
        "desc": "For private landlords in England: which repairs the landlord is responsible for, what GOV.UK says to tell the tenant, 24 hours' notice to visit, the council's powers, and where Awaab's Law stands for private renting.",
        "h1": "When a tenant asks for a repair: your duties and your reply",
        "lead": "When a tenant reports a fault, GOV.UK says the landlord should tell them when to expect the repair. This page sets out which repairs are a landlord's by law, what GOV.UK tells tenants to expect, and our own suggestions for a reply that keeps a clear record.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Structure, heating, water, gas, wiring", "Always the landlord's"),
                  ("Visiting", "At least 24 hours' notice, unless an emergency"),
                  ("Rent while waiting", "The tenant should keep paying"),
                  ("Awaab's Law, private renting", "Not in force: consultation to 18 December 2026")],
        "tool": "",
        "js": "",
        "body": f"""
<h2>Which repairs are yours</h2>
<p>GOV.UK tells tenants their landlord is always responsible for repairs to:</p>
<ul>
<li>the property's structure and exterior</li>
<li>fire safety issues</li>
<li>basins, sinks, baths and other sanitary fittings including pipes and drains</li>
<li>heating and hot water</li>
<li>gas appliances, pipes, flues and ventilation</li>
<li>electrical wiring</li>
<li>any damage they cause by attempting repairs</li>
</ul>
<ul>
<li><b>Common areas.</b> GOV.UK says the landlord is usually responsible for repairing common areas, for example staircases in blocks of flats.</li>
<li><b>In the written information.</b> Since 1 May 2026 the key terms you give a new tenant must explain your duties on fitness for human habitation, repairs under section 11 of the Landlord and Tenant Act 1985, electrical safety and gas safety. See <a href="../written-information-for-new-tenants/">written information for a new tenant</a>.</li>
<li><b>No contracting out.</b> The government's guidance on that written information says you cannot include clauses that contract out of the section 11 duties unless a county court allows it, and that such clauses will be void.</li>
</ul>

<h2>What GOV.UK tells tenants</h2>
<ul>
<li><b>Report repairs and mould.</b> GOV.UK tells tenants to contact the landlord if the home needs repairs or has mould, and to do it straight away for faults that could damage health, for example faulty electrical wiring.</li>
<li><b>When it will be done.</b> GOV.UK says the landlord should tell the tenant when they can expect the repairs to be done, and that the tenant should carry on paying rent while waiting.</li>
<li><b>Access.</b> GOV.UK says the tenant should give the landlord access to inspect or carry out repairs, and that the landlord has to give at least 24 hours' notice and visit at a reasonable time of day, unless it is an emergency and they need immediate access.</li>
<li><b>The tenant's side.</b> GOV.UK says tenants should only carry out repairs if the tenancy agreement says they can, cannot be forced to do repairs that are the landlord's responsibility, and are responsible for damage caused by them, their family and friends.</li>
</ul>

<h2>If repairs are not done</h2>
<ul>
<li><b>The council.</b> GOV.UK tells tenants to contact the environmental health department at their local council, which must take action if it thinks the problems could harm them or cause a nuisance to others.</li>
<li><b>Hazards.</b> It says the council can carry out a Housing Health and Safety Rating System (HHSRS) assessment and must take action if it thinks the home has serious health and safety hazards.</li>
<li><b>No "no-fault" eviction.</b> The government says section 21 "no fault" evictions were abolished from 1 May 2026, giving tenants greater confidence in challenging poor housing conditions by removing the threat of retaliatory evictions. A landlord now needs a reason on Form 3A: see <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</li>
</ul>

<h2>Awaab's Law and private renting</h2>
<ul>
<li><b>Not in force yet for private landlords.</b> The government says the Renters' Rights Act 2025 will extend Awaab's Law to private rented tenancies, and that regulations will need to be made setting the detail of what private landlords must do.</li>
<li><b>A consultation is open</b> from 9 October 2026 to 18 December 2026. No start date for private tenancies was read on the page. We will update this page when the government says more.</li>
<li>For damp and mould, see <a href="../damp-and-mould-landlord-duties/">what a landlord should do</a>.</li>
</ul>

<h2>A reply to a repair request: our own list</h2>
<p>No official page gives wording. This order is our own suggestion.</p>
<ol>
<li><b>Thank them for reporting it,</b> with the date they reported it.</li>
<li><b>What will happen:</b> who will inspect or repair it, and when you expect it to be done.</li>
<li><b>The visit:</b> a proposed date and time, with at least 24 hours' notice, and how they can suggest another time.</li>
<li><b>Anything they can do meanwhile</b> to keep safe, such as switching off an appliance, if that fits.</li>
<li><b>How to reach you</b> if things get worse.</li>
<li><b>A note that it is done,</b> sent when the repair is finished, with the date.</li>
</ol>

<h2>Our own tips</h2>
<ul>
<li>Keep a simple log: date reported, date you replied, visit dates, date fixed.</li>
<li>Deal first with anything that could damage health or safety.</li>
<li>Keep copies of gas and electrical safety reports with the log.</li>
</ul>

{shop.writing(SITE_ID, "../", "GOV.UK says the landlord should tell the tenant when repairs will be done and give at least 24 hours' notice of a visit. The Landlord Paperwork Pack does not include repair letters. It has every key rule and date in short, and a tracker where you can keep each tenancy's dates.", ["The new rules at a glance: every key number and date on two pages", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li>A set number of days for an ordinary repair. GOV.UK says the landlord should tell the tenant when to expect it.</li>
<li>When Awaab's Law will start for private renting.</li>
</ul>
""",
        "faq": [("What repairs is a landlord responsible for?",
                 "GOV.UK says the landlord is always responsible for repairs to the structure and exterior, fire safety issues, basins, sinks, baths and other sanitary fittings including pipes and drains, heating and hot water, gas appliances, pipes, flues and ventilation, electrical wiring, and any damage caused by attempting repairs."),
                ("How much notice must a landlord give to visit for a repair?",
                 "GOV.UK says at least 24 hours' notice, at a reasonable time of day, unless it is an emergency and immediate access is needed."),
                ("Can a tenant stop paying rent until a repair is done?",
                 "GOV.UK tells tenants to carry on paying rent while they wait for repairs."),
                ("Does Awaab's Law apply to private landlords?",
                 "Not yet. The government says the Renters' Rights Act 2025 will extend it to private rented tenancies once regulations are made. A consultation is open until 18 December 2026."),
                ("What can the council do about repairs?",
                 "GOV.UK says the council's environmental health department must take action if it thinks the problems could harm the tenant or cause a nuisance to others, and can carry out a Housing Health and Safety Rating System assessment.")],
        "sources": [(SRC_REPAIRS, "Private renting: repairs"),
                    (SRC_RIGHTS, "Private renting: your rights and responsibilities"),
                    (SRC_WI_PDF, "Written information that must be given to tenants: guidance for landlords and agents (PDF)"),
                    (SRC_AWAAB_PRS, "Extending Awaab's Law to private rented tenancies and to licences (consultation)")],
    },
    {
        "path": "landlord-gas-and-electrical-safety/",
        "short": "Gas and electrical safety",
        "card": "For landlords: the yearly gas safety check, the 5-yearly electrical report, the 28-day and 7-day deadlines for copies, repairs the report asks for, alarms, and fines. With a date tool.",
        "title": "Landlord gas and electrical safety: checks, copies and deadlines (England)",
        "desc": "For private landlords in England: the annual gas safety check, the electrical inspection at least every 5 years, when tenants and the council must get copies, remedial work within 28 days, alarms and the £40,000 penalty. With a date tool.",
        "h1": "Gas and electrical safety: the checks, the copies and the deadlines",
        "lead": "Two safety checks run on a timetable set in law: a gas safety check every year, and an electrical inspection at least every 5 years. Each comes with deadlines for giving copies to tenants. This page sets out what GOV.UK says, with a tool that works out the next dates.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Gas safety check", "Every year, by a Gas Safe registered engineer"),
                  ("Electrical inspection", "At least every 5 years, by a qualified person"),
                  ("Copies to tenants", "Within 28 days of the check, or before they move in"),
                  ("Electrical penalty", "Up to £40,000")],
        "tool": """
<h2>Work out the next dates</h2>
<div class="card">
<label for="gsgas">Date of the last gas safety check (leave empty if there is no gas)</label>
<input type="date" id="gsgas">
<label for="gselec">Date of the last electrical inspection and test</label>
<input type="date" id="gselec">
<button id="gsgo" type="button">Show the dates</button>
</div>
<div id="gsout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function d(v){return new Date(v+'T00:00:00Z');}
function addD(x,n){var y=new Date(x.getTime());y.setUTCDate(y.getUTCDate()+n);return y;}
function addM(x,m){var y=new Date(x.getTime());var day=y.getUTCDate();y.setUTCDate(1);y.setUTCMonth(y.getUTCMonth()+m);var last=new Date(Date.UTC(y.getUTCFullYear(),y.getUTCMonth()+1,0)).getUTCDate();y.setUTCDate(Math.min(day,last));return y;}
function nice(x){return x.toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
$('gsgo').addEventListener('click',function(){
  var g=$('gsgas').value,e=$('gselec').value,out=$('gsout'),h='';
  if(!g&&!e){out.innerHTML='<div class="result warn"><div class="big">Please pick at least one date.</div></div>';return;}
  if(g){var gd=d(g);h+='<li><b>Gas:</b> next check due by about <b>'+nice(addM(gd,12))+'</b>. A check done from about '+nice(addM(gd,10))+' keeps that date. Copy to the tenant within 28 days of each check: by '+nice(addD(gd,28))+' for the last one, if they had not had it.</li>';}
  if(e){var ed=d(e);h+='<li><b>Electrics:</b> next inspection due by <b>'+nice(addM(ed,60))+'</b> at the latest, or sooner if the last report says so. Copy to the existing tenant within 28 days of the inspection: by '+nice(addD(ed,28))+'.</li>';}
  out.innerHTML='<div class="result"><div class="big">Your next dates</div><ul>'+h+'<li>Our own count from the rules below. Check each report for an earlier date.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Gas safety</h2>
<ul>
<li><b>Installed and maintained safely.</b> GOV.UK says the landlord must make sure gas equipment they supply is safely installed and maintained by a Gas Safe registered engineer.</li>
<li><b>Every year.</b> It says the landlord must have a registered engineer do an annual gas safety check on each appliance and flue.</li>
<li><b>A copy for the tenant.</b> It says the landlord must give the tenant a copy of the gas safety check record before they move in, or within 28 days of the check.</li>
<li><b>Checking early.</b> The government's guidance on the written information for tenants says a check can be carried out at any time from 10 to 12 months after the last one without affecting the original expected expiry date.</li>
</ul>

<h2>Electrical safety</h2>
<ul>
<li><b>At least every 5 years.</b> The government's guidance says the electrical installations must be inspected and tested by a qualified person at least every 5 years.</li>
<li><b>Copies of the report.</b> It says the landlord must give a copy:
<ul>
<li>to the existing tenant within 28 days of the inspection and test</li>
<li>to a new tenant before they occupy the premises</li>
<li>to any prospective tenant within 28 days of receiving a request for it</li>
<li>to the local council within 7 days of receiving a request for it</li>
<li>to the person who will do the next inspection and test</li>
</ul></li>
<li><b>Keep a copy</b> until the next inspection and test is required, it says.</li>
<li><b>Work the report asks for.</b> It says that where remedial work or further investigation is needed, the landlord must complete it within 28 days, or any shorter period the report specifies, and within 28 days of finishing give the tenant and the council written confirmation from the qualified person who did the work.</li>
<li><b>The penalty.</b> It says local councils may impose a financial penalty of up to £40,000.</li>
<li><b>If a tenant will not allow access,</b> it says the landlord will not be in breach just because they have not taken legal action to get in, and advises keeping copies of all communications about arranging access.</li>
</ul>

<h2>Alarms and fire safety</h2>
<ul>
<li>The government's guidance on the alarm rules says landlords must have at least one smoke alarm on each storey with a room used as living accommodation, and a carbon monoxide alarm in any such room with a fixed combustion appliance, not counting gas cookers (since 1 October 2022). GOV.UK's private renting page still mentions only solid fuel appliances. See <a href="../smoke-and-carbon-monoxide-alarms/">smoke and carbon monoxide alarms</a>.</li>
<li>It also says the landlord must make sure furniture and furnishings they supply are fire safe, and provide fire alarms and extinguishers if the property is a large house in multiple occupation.</li>
</ul>

<h2>In the written information and on the register</h2>
<ul>
<li>Since 1 May 2026 the key terms you give a new tenant must explain your gas and electrical safety duties. See <a href="../written-information-for-new-tenants/">written information for a new tenant</a>.</li>
<li>The new landlord register asks for evidence of the gas safety certificate (if the home has gas) and of the electrical safety certificate. See <a href="../landlord-register/">the landlord register</a>.</li>
<li>The register also asks for evidence of the Energy Performance Certificate. See <a href="../energy-performance-certificate-rented-home/">the EPC for a rented home</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Book the gas check from the 10-month point so the date does not slip.</li>
<li>Keep the date each copy went to each tenant, and how you sent it.</li>
<li>Read the electrical report the day it arrives for any work it asks for, and its date for the next test.</li>
</ul>

{shop.writing(SITE_ID, "../", "Gas and electrical safety run to dates: a yearly gas check, an electrical test at least every 5 years, and 28 days to give tenants their copies. So the writing that helps is a tracker of every check and every copy, and the register checklist that asks for the same evidence.", ["Key dates tracker for all your tenancies, in Excel", "Checklist with every region's opening and closing dates"])}

<h2>What the official pages do not say</h2>
<ul>
<li>A set way to send the copies. Keep a record of how you did.</li>
</ul>
""",
        "faq": [("How often does a landlord need a gas safety check?",
                 "GOV.UK says every year: the landlord must have a Gas Safe registered engineer do an annual gas safety check on each appliance and flue, and give the tenant a copy of the record before they move in, or within 28 days of the check."),
                ("How often is an electrical safety check needed for a rented home?",
                 "The government's guidance says at least every 5 years, by a qualified person, and sooner if the last report says so."),
                ("When must tenants get the electrical report?",
                 "Existing tenants within 28 days of the inspection and test, new tenants before they occupy the home, and a prospective tenant within 28 days of asking. The council gets a copy within 7 days of asking."),
                ("What is the fine for breaking the electrical safety rules?",
                 "The government's guidance says local councils may impose a financial penalty of up to £40,000."),
                ("Which alarms must a landlord provide?",
                 "The government's guidance says at least one smoke alarm on each storey with a room used as living accommodation, and a carbon monoxide alarm in any such room with a fixed combustion appliance, not counting gas cookers.")],
        "sources": [(SRC_SAFETY, "Private renting: your landlord's safety responsibilities"),
                    (SRC_ALARMS, "Smoke and carbon monoxide alarm regulations: guidance for landlords and tenants (updated 29 July 2022)"),
                    (SRC_ELEC, "Electrical safety standards in the private and social rented sectors: guidance"),
                    (SRC_WI_PDF, "Written information that must be given to tenants: guidance for landlords and agents (PDF)")],
    },
    {
        "path": "energy-performance-certificate-rented-home/",
        "short": "Energy certificate (EPC)",
        "card": "For landlords: the EPC a rented home needs, today's minimum rating of E, the £3,500 cap and exemptions, fines, and the plan for a higher standard by 1 October 2030. With a quick check.",
        "title": "EPC for a rented home: the minimum rating and the 2030 plan (England)",
        "desc": "For private landlords in England and Wales: when you need an Energy Performance Certificate, the minimum E rating, exemptions and the £3,500 cap, fines of up to £5,000, and the government's plan for a higher standard by 1 October 2030. With a quick check.",
        "h1": "The energy certificate (EPC) for a rented home",
        "lead": "A rented home needs an Energy Performance Certificate, and today it must be rated E or above unless an exemption is registered. The government has also decided to raise the standard by 1 October 2030. This page sets out what GOV.UK says, with a quick check of your certificate.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Lowest rating to let", "E, unless an exemption is registered"),
                  ("A certificate lasts", "10 years"),
                  ("Fine today", "Up to £5,000 per property"),
                  ("Higher standard planned", "By 1 October 2030, for all tenancies")],
        "tool": """
<h2>Check your certificate</h2>
<div class="card">
<label for="epcband">The rating on the certificate</label>
<select id="epcband"><option value="">Choose</option><option>A</option><option>B</option><option>C</option><option>D</option><option>E</option><option>F</option><option>G</option></select>
<label for="epcdate">The date on the certificate</label>
<input type="date" id="epcdate">
<button id="epcgo" type="button">Check it</button>
</div>
<div id="epcout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function d(v){return new Date(v+'T00:00:00Z');}
function addY(x,n){var y=new Date(x.getTime());y.setUTCFullYear(y.getUTCFullYear()+n);if(y.getUTCDate()!==x.getUTCDate())y.setUTCDate(0);return y;}
function nice(x){return x.toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
var ORDER='ABCDEFG',CUT=d('2029-10-01');
$('epcgo').addEventListener('click',function(){
  var b=$('epcband').value,v=$('epcdate').value,out=$('epcout');
  if(!b||!v){out.innerHTML='<div class="result warn"><div class="big">Please choose the rating and the date.</div></div>';return;}
  var r=ORDER.indexOf(b),dt=d(v),ends=addY(dt,10),t=new Date(),today=new Date(Date.UTC(t.getFullYear(),t.getMonth(),t.getDate())),h='',big,cls='result';
  if(r<=4){big='Rated '+b+': meets today\\'s minimum of E';}
  else{big='Rated '+b+': below today\\'s minimum of E';cls='result warn';h+='<li>GOV.UK says you cannot let the home, or go on letting it, unless a valid exemption is registered on the PRS Exemptions Register.</li>';}
  h+='<li>A certificate is valid for 10 years, so this one runs to about <b>'+nice(ends)+'</b>'+(ends<today?'. <b>It has run out.</b> GOV.UK says you must have an EPC before you market a home to rent.':'.')+'</li>';
  if(r<=2&&dt<CUT){h+='<li><b>The 2030 plan:</b> the government response says a home graded C or above on a certificate from before 1 October 2029 will count as meeting the higher standard until that certificate expires.'+(ends<d('2030-10-01')?' <b>This one expires before 1 October 2030</b>, so it will not carry the home past that date.':'')+'</li>';}
  else if(r<=2){h+='<li><b>The 2030 plan:</b> the C rule in the government response is for certificates from before 1 October 2029. Later certificates are judged on the new measures it describes.</li>';}
  else{h+='<li><b>The 2030 plan:</b> the government response says all tenancies must meet a higher standard by 1 October 2030, with work of up to £10,000 per property, or 10% of the home\\'s value if that is lower. Plan ahead.</li>';}
  h+='<li>The 2030 rules are a plan, not yet law. Our own check from the rules below.</li>';
  out.innerHTML='<div class="'+cls+'"><div class="big">'+big+'</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>When you need a certificate</h2>
<ul>
<li><b>Before you advertise.</b> GOV.UK says: "You must order an EPC (Energy Performance Certificate) for potential buyers and tenants before you market your property to sell or rent."</li>
<li><b>Show it to tenants.</b> It says the landlord or the letting agent must show the EPC to someone renting the home. GOV.UK's renting guide lists, among a tenant's rights, to "see an Energy Performance Certificate for the property."</li>
<li><b>How long it lasts.</b> It says an EPC rates a home from A (best) to G (worst) and is valid for 10 years.</li>
<li><b>A fine.</b> It says you can be fined if you do not get an EPC when you need one. The page gives no amount.</li>
<li><b>Finding one.</b> You can check whether a home already has a valid EPC, and download it for free, on GOV.UK's <a href="{SRC_EPC_FIND}" rel="noopener">find an energy certificate</a> service. A new one must be paid for, from an accredited assessor.</li>
</ul>

<h2>The minimum rating today: E</h2>
<ul>
<li><b>Applies to England and Wales.</b> The government's guidance says that since 1 April 2020 landlords cannot let, or continue to let, a home covered by the rules with a rating below E, unless they have a valid exemption in place.</li>
<li><b>Which homes.</b> It says the rules apply to private rented homes let on an assured tenancy, a regulated tenancy or a domestic agricultural tenancy.</li>
<li><b>The cost cap.</b> It says landlords are not currently required to spend more than £3,500 (including VAT) on energy efficiency improvements.</li>
<li><b>Exemptions.</b> It says that once an exemption is registered on the PRS Exemptions Register, the home can be let.</li>
<li><b>Fines.</b> It says: "The maximum amount you can be fined per property is £5,000 in total." Its examples include up to £4,000 for renting out a home that does not meet the rules for 3 months or more.</li>
</ul>

<h2>The plan for 2030</h2>
<p>The government published its response to the consultation on 21 January 2026. It plans to bring in the rules by a statutory instrument, aiming for it to come into force in 2027, so none of this is law yet.</p>
<ul>
<li><b>One date for everyone.</b> The response says: "Private landlords of all tenancies will be required to comply with the higher standard by 1 October 2030." Until then the E minimum stays.</li>
<li><b>A higher cost cap.</b> It says landlords will be required to invest up to £10,000 per property, over a 10-year period, including VAT. For cheaper homes, an affordability exemption sets the cap at £10,000 or 10% of the value of the house, whichever is lower.</li>
<li><b>New measures.</b> It describes a main standard set on the fabric of the home, then a second standard on either smart readiness or the heating system, chosen by the landlord, all measured on new EPCs.</li>
<li><b>Homes already at C.</b> It says homes graded C or above on certificates from before 1 October 2029 will count as meeting the higher standard until the certificate expires.</li>
<li><b>Exemptions and fines.</b> It says the new exemptions will last 10 years, and it gives a maximum fine of £30,000 per property per breach under the new rules.</li>
<li><b>Short-term lets</b> are not included, it says.</li>
</ul>

<h2>On the register and in the paperwork</h2>
<ul>
<li>The new landlord register asks for evidence of the Energy Performance Certificate. See <a href="../landlord-register/">the landlord register</a>.</li>
<li>For the other certificates on a timetable, see <a href="../landlord-gas-and-electrical-safety/">gas and electrical safety</a>, and for what a new tenant must be given in writing, see <a href="../written-information-for-new-tenants/">written information for a new tenant</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Look up each home on the official register and note the rating and the date it runs out.</li>
<li>If a home is rated C or above, keep the certificate safe: under the plan, one from before 1 October 2029 can carry you past 2030 until it expires.</li>
<li>If a home is D or lower, ask the assessor which improvements the certificate recommends, and start planning the cost now rather than in 2030.</li>
</ul>

{shop.writing(SITE_ID, "../", "An EPC lasts 10 years, the landlord register asks for evidence of it, and the plan sets 1 October 2030 as the date for a higher standard. So the writing that helps is a record of each home's certificate date and rating, kept with your other key dates.", ["Key dates tracker for all your tenancies, in Excel", "Checklist with every region's opening and closing dates"])}

<h2>What the official pages do not say</h2>
<ul>
<li>A fixed amount for the fine for not having an EPC when you need one.</li>
<li>When a tenant must be given a copy, beyond being shown it.</li>
<li>The final wording of the 2030 rules, which are not yet law.</li>
</ul>
""",
        "faq": [("What is the minimum EPC rating to rent out a home?",
                 "The government's guidance says that since 1 April 2020 landlords in England and Wales cannot let, or continue to let, a home covered by the rules with a rating below E, unless they have a valid exemption registered."),
                ("Will rented homes need an EPC C rating by 2030?",
                 "The government's response of 21 January 2026 says all private tenancies will have to meet a higher standard by 1 October 2030, judged on new measures. Homes graded C or above on certificates from before 1 October 2029 will count as meeting it until the certificate expires. It is a plan, not yet law."),
                ("How much will landlords have to spend?",
                 "Today the cap is £3,500 including VAT. Under the 2030 plan it rises to £10,000 per property, or 10% of the value of the house if that is lower."),
                ("How long does an EPC last?",
                 "GOV.UK says an EPC is valid for 10 years. You can find and download an existing one for free on GOV.UK's find an energy certificate service."),
                ("What is the fine for letting a home below E?",
                 "The government's guidance says the maximum fine is £5,000 in total per property. The 2030 plan gives a maximum of £30,000 per property per breach under the new rules.")],
        "sources": [(SRC_MEES, "Domestic private rented property: minimum energy efficiency standard, landlord guidance"),
                    (SRC_EPC, "GOV.UK: energy performance certificates"),
                    (SRC_RIGHTS, "Private renting: your rights and responsibilities"),
                    (SRC_PRS_2030, "Improving the energy performance of privately rented homes: 2025 update (government response, 21 January 2026)"),
                    (SRC_PRS_2030_PDF, "Government response (PDF)")],
    },
    {
        "path": "rent-tribunal-landlord-evidence/",
        "short": "Rent tribunal: the landlord's side",
        "card": "For landlords: when a tenant takes your Form 4A rent to the tribunal, the 28 days to reply on form MR2, the evidence that counts, when the new rent starts, and an appeal. With a date tool.",
        "title": "Tenant challenged your rent increase? The landlord's side of the tribunal (England)",
        "desc": "For private landlords in England whose tenant has applied to the First-tier Tribunal about a Form 4A rent increase: the 28 days to reply on form MR2, market rent evidence, inspections and hearings, when the new rent starts, and appeals. With a date tool.",
        "h1": "When a tenant takes your rent increase to the tribunal",
        "lead": "Under the new rules a tenant can ask the First-tier Tribunal to set the market rent after a Form 4A notice. You can reply, with evidence, within 28 days. This page sets out what GOV.UK and Form 4A say, with a tool for your reply date and our own list of the evidence to gather.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Your reply", "Form MR2, within 28 days, copied to the tenant"),
                  ("Best evidence", "Rents actually agreed for similar homes"),
                  ("The most the tenant pays", "The rent you first proposed"),
                  ("Disagree with the decision", "Ask for permission to appeal")],
        "tool": """
<h2>Work out your reply date</h2>
<div class="card">
<label for="rtgot">The day you received the tenant's application</label>
<input type="date" id="rtgot">
<label for="rtstart">The start date in your Form 4A (optional)</label>
<input type="date" id="rtstart">
<button id="rtgo" type="button">Show my dates</button>
</div>
<div id="rtout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function d(v){return new Date(v+'T00:00:00Z');}
function addD(x,n){var y=new Date(x.getTime());y.setUTCDate(y.getUTCDate()+n);return y;}
function nice(x){return x.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
$('rtgo').addEventListener('click',function(){
  var g=$('rtgot').value,st=$('rtstart').value,out=$('rtout');
  if(!g){out.innerHTML='<div class="result warn"><div class="big">Please enter the day you received the application.</div></div>';return;}
  var by=addD(d(g),28),h='<li>Send form MR2 to the tribunal and a copy to the tenant by then. Replying is your choice.</li><li>Our own count: 28 days from the day you received it. If unsure, reply sooner.</li>';
  if(st){h+='<li>GOV.UK says the tribunal usually makes the new rent payable from your start date of <b>'+nice(d(st))+'</b> if it decides before then. If it decides later, the new rent will usually start from the next payment date after the decision.</li>';}
  out.innerHTML='<div class="result"><div class="big">Reply by '+nice(by)+'</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What happens when a tenant applies</h2>
<ul>
<li><b>The application reaches you.</b> GOV.UK says that if the tenant applied online, the tribunal sends you the application. If they applied by post or email, the tenant sends it, or the tribunal forwards it.</li>
<li><b>Your reply.</b> GOV.UK tells tenants: "Your landlord can respond to your application by completing the MR2 form." It adds: "They have 28 days if they want to respond." You must send a copy to the tenant and the tribunal.</li>
<li><b>The tribunal's job.</b> GOV.UK says it decides the open market rent based on the details from both of you, using its own expertise.</li>
<li><b>What open market rent means.</b> The landlords' guide says: "The open market rent is the rent that you would expect to receive if you were to relet the property on the open market."</li>
</ul>

<h2>The evidence that counts</h2>
<ul>
<li><b>Real lettings.</b> GOV.UK says evidence from lettings agreed on the open market is stronger than housing association rents, fair rent decisions or local housing allowance rates.</li>
<li><b>Repairs and improvements.</b> It asks for details of repairs and improvements, who did the work and who paid, and the home's features and who provided them. Be ready with your side of these.</li>
<li><b>Paper, an inspection or a hearing.</b> GOV.UK says the tribunal will decide if an inspection or a hearing is needed. The decision is often made just on the documents, and it may use online resources to look at the property. A hearing could be in person or online.</li>
</ul>

<h2>The decision</h2>
<ul>
<li><b>The ceiling.</b> Form 4A says the tribunal's figure might be higher or lower than the rent you proposed, but the tenant will not be required to pay more than the rent you first proposed.</li>
<li><b>A notice that is not valid.</b> GOV.UK tells tenants that if the notice is not valid, they do not need to pay the proposed new rent. Check your dates with the <a href="../how-to-increase-rent-form-4a/">Form 4A guide</a> before you reply.</li>
<li><b>When the new rent starts.</b> GOV.UK says: "The tribunal usually decides that the new rent is payable from the proposed new rent start date in the landlord's notice if this is after the date of the tribunal's decision." If the decision comes after that date, it will usually start from the next payment date after the decision.</li>
<li><b>Hardship.</b> GOV.UK says a tenant can ask for the payment date to be put back if paying would cause hardship, giving full details of their finances.</li>
<li><b>Appeals.</b> GOV.UK says that anyone who does not agree with the decision can apply for permission to appeal, giving reasons. The form it links to is for the Upper Tribunal (Lands Chamber).</li>
</ul>

<h2>Our own list of evidence to gather</h2>
<p>No official page gives this list. It is our own suggestion, built on what GOV.UK says counts.</p>
<ol>
<li><b>Three to six similar homes</b> let nearby in recent months: address or street, size, rent agreed and the date, with the advert or agent's note.</li>
<li><b>How each compares</b> with yours: bedrooms, condition, parking, garden, furnishing.</li>
<li><b>Work you paid for</b> since the tenancy began, with invoices, and any work the tenant did or paid for.</li>
<li><b>Recent photos</b> of the home, and your <a href="../energy-performance-certificate-rented-home/">EPC</a> and safety certificates.</li>
<li><b>A copy of your Form 4A</b> and proof of how and when you gave it. See <a href="../proof-of-serving-a-notice/">proof of serving a notice</a>.</li>
</ol>

{shop.writing(SITE_ID, "../", "GOV.UK says the tribunal decides on the details from both sides, often on the documents alone, and that rents actually agreed on the open market count for more. So the writing that helps is a clear sheet of similar lettings, set out the same way for each, sent with your MR2.", ["Market rent evidence sheet, in case the tenant goes to the tribunal", "Checklist for Form 4A, question by question", "Cover letter to send with Form 4A"])}

<h2>What the official pages do not say</h2>
<ul>
<li>Which rent to collect while the tribunal decides, when the notice is valid.</li>
<li>Whether a landlord can withdraw the notice, or settle on a different figure with the tenant, once an application is in.</li>
<li>Whether the landlord can ask for a hearing or an inspection.</li>
<li>Whether the landlord can be made to pay the tenant's £47 fee.</li>
</ul>
<p>Are you the tenant? See <a href="../challenge-rent-increase/">how to challenge a rent increase</a>.</p>
""",
        "faq": [("How long does a landlord have to reply to a rent tribunal application?",
                 "GOV.UK says the landlord can respond on form MR2 and has 28 days if they want to respond, sending a copy to the tenant and the tribunal."),
                ("Can the tribunal set a higher rent than I proposed?",
                 "Form 4A says the tribunal's figure might be higher or lower than the rent the landlord proposed, but the tenant will not be required to pay more than the rent the landlord first proposed."),
                ("What evidence should a landlord send?",
                 "GOV.UK says evidence from lettings agreed on the open market is stronger than housing association rents, fair rent decisions or local housing allowance rates. It also asks about repairs, improvements and who paid for them."),
                ("When does the new rent start after the tribunal decides?",
                 "GOV.UK says the tribunal usually makes it payable from the start date in the landlord's notice if that is after the decision, and otherwise usually from the next payment date after the decision."),
                ("Is there a hearing?",
                 "GOV.UK says the tribunal decides whether an inspection or a hearing is needed, and that the decision is often made just on the documents. A hearing could be in person or online.")],
        "sources": [(SRC_MR, "Apply for an open market rent determination (last updated 10 August 2026)"),
                    (SRC_L_RENT, "Assured periodic tenancies: a guide for landlords, rent increases"),
                    (SRC_FORMS, "Form 4A: Landlord's notice proposing a new rent")],
    },
    {
        "path": "deposit-deductions-and-disputes/",
        "short": "Deposit deductions and disputes",
        "card": "For landlords: what you can take from a deposit at the end, the evidence you need, cleaning, the 10 days to repay, and the scheme's free dispute service. With a tool for the sum and the date.",
        "title": "Deposit deductions and disputes at the end of a tenancy: the landlord's side (England)",
        "desc": "For private landlords in England: what can come off a tenancy deposit, fair wear and tear, cleaning under the Tenant Fees Act, the evidence you need, the 10 days to repay once agreed, and the scheme's free dispute service. With a tool.",
        "h1": "Deposit deductions and disputes: the landlord's side",
        "lead": "At the end of a tenancy you can only keep part of a deposit for a real loss you can show, and the rest must go back within 10 days of agreeing the amount. If you cannot agree, the deposit stays in the scheme. This page sets out what GOV.UK says, with a tool for the sum and the date.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Repay", "Within 10 days of agreeing the amount"),
                  ("Deductions", "Real losses, backed by evidence"),
                  ("Wear and tear", "Normal wear and tear is allowed for"),
                  ("If you disagree", "Free dispute service, if both agree to use it")],
        "tool": """
<h2>Work out what to return, and when</h2>
<div class="card">
<label for="ddep">Deposit held (£)</label>
<input type="number" id="ddep" min="0" step="0.01" inputmode="decimal">
<label for="dclaim">Total you are claiming, with evidence for each part (£)</label>
<input type="number" id="dclaim" min="0" step="0.01" inputmode="decimal">
<label for="dagreed">Day you and the tenant agreed the amount (leave empty if you have not agreed)</label>
<input type="date" id="dagreed">
<button id="dgo" type="button">Work it out</button>
</div>
<div id="dout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function nice(x){return x.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
function gbp(n){return '£'+n.toFixed(2).replace(/\\B(?=(\\d{3})+(?!\\d))/g,',');}
$('dgo').addEventListener('click',function(){
  var dep=parseFloat($('ddep').value),cl=parseFloat($('dclaim').value)||0,ag=$('dagreed').value,out=$('dout'),h='';
  if(!(dep>0)){out.innerHTML='<div class="result warn"><div class="big">Please enter the deposit held.</div></div>';return;}
  if(cl<0)cl=0;
  var back=Math.max(dep-cl,0),cls='result';
  if(cl>dep){h+='<li>Your claim is more than the deposit. The deposit can only cover its own amount: anything above it would have to be claimed from the tenant separately.</li>';cls='result warn';}
  if(ag){var d=new Date(ag+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+10);h+='<li>GOV.UK says the deposit must be returned within 10 days of you both agreeing how much the tenant gets back: by about <b>'+nice(d)+'</b>.</li>';}
  else{h+='<li>No agreement yet: if you cannot agree, the deposit stays protected in the scheme until it is settled, and you can both use its free dispute service.</li>';}
  h+='<li>Keep the evidence for each part of the claim: a deduction needs a real loss you can show.</li><li>Our own sum. It is not advice on whether a deduction is fair.</li>';
  out.innerHTML='<div class="'+cls+'"><div class="big">Return '+gbp(back)+' of '+gbp(dep)+'</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What a deposit is for</h2>
<ul>
<li>GOV.UK says tenants should get their deposit back if they meet the terms of the tenancy agreement, do not damage the property, and pay the rent and bills.</li>
<li><b>Damages for a breach.</b> The government's Tenant Fees Act guidance says the Act does not affect a landlord's right to recover damages for a breach of the tenancy agreement by way of a deduction from the deposit.</li>
<li><b>Real losses only.</b> Its guidance for tenants says a landlord "can only require a payment of damages to recover losses or costs they have actually incurred".</li>
<li><b>Evidence.</b> It says a landlord "will need to provide evidence to support any deductions from the deposit at the end of the tenancy", and that a claim for damages should be backed by evidence of the loss or costs, given to the tenant.</li>
</ul>

<h2>Cleaning and wear and tear</h2>
<ul>
<li>The guidance for tenants says: "Your landlord cannot require you to pay a regular cleaning fee or to pay for a professional clean when you move out."</li>
<li>It says the tenant is responsible for returning the home in the same condition as when they moved in, allowing for normal wear and tear.</li>
<li>It says the landlord may be able to recover the cost of cleaning by claiming against the deposit, or by claiming for damages.</li>
<li><b>Keys.</b> It says a landlord must give written evidence that the cost of replacement keys is reasonable.</li>
</ul>

<h2>Returning the deposit</h2>
<ul>
<li>GOV.UK says: "The deposit must be returned to your tenants within 10 days of you both agreeing how much they'll get back."</li>
<li>If you cannot agree, it says: "The deposit is protected in the scheme until the issue is settled."</li>
<li>For your timetable for protecting a deposit at the start, see <a href="../tenancy-deposit-protection-rules/">tenancy deposit protection</a>.</li>
</ul>

<h2>If you cannot agree</h2>
<ul>
<li><b>The free service.</b> GOV.UK tells landlords to use the scheme's free dispute resolution service if they disagree with the tenant about how much should be returned.</li>
<li><b>Both must agree to use it.</b> GOV.UK tells tenants: "You do not have to use the service but if you do, both you and the landlord have to agree to it."</li>
<li><b>Evidence, and a final decision.</b> It says both sides will be asked to provide evidence, and the decision will be final.</li>
<li><b>If the tenant cannot reach you,</b> GOV.UK says they can raise a dispute with the scheme to get the deposit back, and the scheme will refund it if the dispute service agrees. Keep your contact details up to date with the scheme.</li>
</ul>

<h2>If the tenant asks to leave early</h2>
<ul>
<li>Where a tenant asks to end the tenancy early, the enforcement guidance lists a payment the landlord may charge, and says it can be up to the rent they would have received if the tenant had given the correct amount of notice. See <a href="../reply-to-tenant-notice-to-leave/">replying to a tenant's notice to leave</a>.</li>
</ul>

<h2>Our own list of evidence to keep</h2>
<p>No official page gives this list. It is our own suggestion.</p>
<ol>
<li><b>A check-in record</b> signed by the tenant: the condition of each room, with dated photos.</li>
<li><b>A check-out record</b> on the day they leave, set out the same way, with photos.</li>
<li><b>Quotes, invoices and receipts</b> for any repair or cleaning you claim for.</li>
<li><b>The rent account</b>, if rent is owed.</li>
<li><b>Your letters or emails</b> with the tenant about the deposit, and the day you agreed the amount.</li>
</ol>

{shop.writing(SITE_ID, "../", "GOV.UK says a deduction needs evidence of a real loss, and that the deposit goes back within 10 days of agreeing the amount. The pack has no deposit letter. Its files on the money you may take at the start, and on a tenant leaving, help you keep the records the scheme will ask for.", ["Money before move-in: what you can and cannot take", "Reply to a tenant's notice to leave", "Agreement to end the tenancy early", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li>A time limit for a landlord to raise a dispute. Each scheme sets its own rules: check yours.</li>
<li>A list of what counts as normal wear and tear.</li>
<li>Whether unpaid rent can be taken from the deposit. Check your tenancy agreement and your scheme's rules.</li>
</ul>
""",
        "faq": [("How long does a landlord have to return a deposit?",
                 "GOV.UK says the deposit must be returned within 10 days of you both agreeing how much the tenant will get back. If you cannot agree, it stays protected in the scheme until the issue is settled."),
                ("Can a landlord charge for professional cleaning?",
                 "The government's Tenant Fees Act guidance for tenants says a landlord cannot require a regular cleaning fee or a professional clean when the tenant moves out, but may be able to recover the cost of cleaning by claiming against the deposit, allowing for normal wear and tear."),
                ("What can a landlord deduct from a deposit?",
                 "The guidance says a landlord can recover damages for a breach of the tenancy agreement from the deposit, but only for losses or costs actually incurred, and must provide evidence to support any deductions."),
                ("What if the landlord and tenant cannot agree?",
                 "GOV.UK says each scheme has a free dispute resolution service. Both sides have to agree to use it, both are asked for evidence, and the decision is final.")],
        "sources": [(SRC_DEP_L, "Deposit protection schemes and landlords"),
                    (SRC_DEP_L_DISP, "Deposit protection schemes and landlords: disputes"),
                    (SRC_DEP_T_DISP, "Tenancy deposit protection: disputes and problems"),
                    (SRC_TFA_ENF, "Tenant Fees Act 2019: statutory guidance for enforcement authorities (updated 12 November 2026)"),
                    (SRC_TFA_TENANTS, "Tenant Fees Act 2019: guidance for tenants (last updated 12 November 2026)")],
    },
    {
        "path": "damp-and-mould-landlord-duties/",
        "short": "Damp and mould: the landlord's side",
        "card": "For landlords: what the government's damp and mould guidance says to do when a tenant reports it, the legal duties that already apply, and where Awaab's Law stands for private renting. With a date tool.",
        "title": "Damp and mould in a rented home: what landlords must do (England)",
        "desc": "For private landlords in England: the government's damp and mould guidance, responding with urgency, tackling the cause, checking again 6 weeks after the work, fitness for human habitation, category 1 hazards and fines, and Awaab's Law for private renting.",
        "h1": "Damp and mould: what a landlord should do",
        "lead": "The government's guidance on damp and mould is written for private landlords as well as social housing. It says to respond with urgency, fix the cause and not blame the tenant's lifestyle. This page sets out what it says, the legal duties that already apply, and where Awaab's Law stands for private renting.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Respond", "With urgency, and tackle the cause"),
                  ("Check again", "At least 6 weeks after the work"),
                  ("The law now", "Fit to live in, free of category 1 hazards"),
                  ("Awaab's Law, private renting", "Not in force: consultation to 18 December 2026")],
        "tool": """
<h2>When to check again</h2>
<div class="card">
<label for="dmrep">Day the tenant reported damp or mould</label>
<input type="date" id="dmrep">
<label for="dmdone">Day the work to fix the cause was finished (optional)</label>
<input type="date" id="dmdone">
<button id="dmgo" type="button">Show the dates</button>
</div>
<div id="dmout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function d(v){return new Date(v+'T00:00:00Z');}
function addD(x,n){var y=new Date(x.getTime());y.setUTCDate(y.getUTCDate()+n);return y;}
function nice(x){return x.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
$('dmgo').addEventListener('click',function(){
  var r=$('dmrep').value,w=$('dmdone').value,out=$('dmout'),h='';
  if(!r){out.innerHTML='<div class="result warn"><div class="big">Please enter the day it was reported.</div></div>';return;}
  var t=new Date(),today=new Date(Date.UTC(t.getFullYear(),t.getMonth(),t.getDate())),days=Math.round((today-d(r))/86400000);
  h+='<li>Reported on '+nice(d(r))+(days>0?', '+days+' day'+(days>1?'s':'')+' ago':'')+'. The guidance says to respond sensitively and assess the issue with urgency.</li>';
  if(w){h+='<li>The guidance says to inspect the home at least 6 weeks after remedial work: from <b>'+nice(addD(d(w),42))+'</b>.</li>';}
  else{h+='<li>Once the work is done, the guidance says to inspect again at least 6 weeks later. Add the day the work finished to see the date.</li>';}
  h+='<li>Keep a note of each date, what you found and what you did. Our own dates from the guidance.</li>';
  out.innerHTML='<div class="result"><div class="big">'+(w?'Check again from '+nice(addD(d(w),42)):'Act on it now')+'</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Who the guidance is for</h2>
<ul>
<li>The government's guidance says it is "primarily aimed at social and private rented housing providers in England", and lists private landlords and managing agents.</li>
<li><b>Not the tenant's lifestyle.</b> It says: "it is totally unreasonable to blame damp and mould in the home on 'lifestyle choices'".</li>
<li><b>Who is most at risk.</b> It says people with certain health conditions, children and older adults are at greater risk of more severe health impacts.</li>
</ul>

<h2>When a tenant reports damp or mould</h2>
<ul>
<li><b>Act quickly.</b> The guidance says to "respond sensitively and assess the issue with urgency".</li>
<li><b>Fix the cause.</b> It says to identify and tackle the underlying causes, and that simply removing surface mould will not stop it coming back.</li>
<li><b>Do not wait for a doctor.</b> It says: "Landlords should not delay action to await medical evidence or opinion".</li>
<li><b>Check it worked.</b> It says to inspect the home at least 6 weeks after remedial work has been carried out.</li>
<li>To reply to the report in writing, see <a href="../tenant-repair-request/">replying to a tenant's repair request</a>.</li>
</ul>

<h2>Steps the guidance names</h2>
<ul>
<li><b>Insulation.</b> It says improving loft insulation to at least 270mm is a particularly effective way of keeping homes warmer.</li>
<li><b>Ventilation.</b> It says extractor fans and other ventilation systems should be regularly inspected and maintained by qualified professionals, and that trickle vents should be controllable by the tenant.</li>
<li><b>Heating control.</b> It says landlords may want to install thermostatic radiator valves so tenants can control the heating.</li>
<li><b>Cleaning off mould.</b> It says mould and mildew products should be used in preference to bleach.</li>
<li>Better insulation and heating may also help your energy rating: see <a href="../energy-performance-certificate-rented-home/">the EPC for a rented home</a>.</li>
</ul>

<h2>The law that already applies</h2>
<ul>
<li><b>Fit to live in.</b> The guidance says: "Homes must be fit for human habitation", under the Landlord and Tenant Act 1985 as changed by the Homes (Fitness for Human Habitation) Act 2018.</li>
<li><b>Category 1 hazards.</b> It says that where a council finds a hazard at the most dangerous "category 1" level, it has a duty to take enforcement action under the Housing Act 2004, for example an improvement notice requiring works within a set time.</li>
<li><b>Fines.</b> The Awaab's Law consultation notes that, under the Renters' Rights Act 2025, councils can give financial penalties of up to £7,000 to landlords who fail to keep homes free of category 1 hazards.</li>
<li><b>No set deadline yet.</b> The guidance says there is currently no legal requirement to do remedial work within a specific period of time.</li>
</ul>

<h2>Awaab's Law and private renting</h2>
<ul>
<li><b>A consultation, not the law.</b> The government published a consultation on 9 October 2026 on extending Awaab's Law to private rented tenancies. It is open until 11.59pm on 18 December 2026.</li>
<li><b>What it starts from.</b> It uses the timescales set for social housing, including investigating within 10 working days and dealing with emergency hazards within 24 hours, and says there is a case for taking the same approach for private tenancies. These are proposals for private landlords.</li>
<li><b>No start date yet.</b> It says implementation timescales will be informed by the consultation.</li>
<li><b>If it comes in,</b> it says a tenant will be able to take the landlord to court for a breach of contract, and the court can order the repairs and compensation.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Log every report the day it arrives, with photos, and reply in writing.</li>
<li>Get the cause found, not just the mould cleaned: leaks, ventilation, heating and insulation.</li>
<li>Diary the check 6 weeks after the work, and keep the notes.</li>
<li>Start working to the proposed timescales now: they may become the rule.</li>
</ul>

{shop.writing(SITE_ID, "../", "The guidance says to act with urgency, fix the cause and inspect again at least 6 weeks after the work. The pack has no damp and mould letter. Its key dates tracker can hold each report, the work done and the date to check again.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li>A set number of days for a private landlord to act, until Awaab's Law is applied to private renting.</li>
<li>When Awaab's Law will start for private tenancies.</li>
</ul>
""",
        "faq": [("Does a private landlord have to fix damp and mould?",
                 "The government's guidance says homes must be fit for human habitation, that landlords should respond with urgency and tackle the underlying cause, and that councils have a duty to take enforcement action where they find category 1 hazards."),
                ("Can a landlord blame the tenant for mould?",
                 "The guidance says it is totally unreasonable to blame damp and mould in the home on lifestyle choices."),
                ("Does Awaab's Law apply to private landlords?",
                 "Not yet. A consultation published on 9 October 2026, open until 18 December 2026, proposes extending it to private rented tenancies. It says implementation timescales will be informed by the consultation."),
                ("When should a landlord check again after fixing mould?",
                 "The guidance says to inspect the home at least 6 weeks after remedial work has been carried out.")],
        "sources": [(SRC_DAMP, "Understanding and addressing the health risks of damp and mould in the home (updated 1 April 2026)"),
                    (SRC_AWAAB_PRS, "Extending Awaab's Law to private rented tenancies and to licences (consultation, published 9 October 2026)"),
                    (SRC_REPAIRS, "Private renting: repairs")],
    },
    {
        "path": "right-to-rent-checks/",
        "short": "Right to rent checks",
        "card": "For landlords: checking every adult before a tenancy, the three ways to check, the 28-day window, follow-up checks, keeping copies, agents and fines of up to £20,000. With a date tool.",
        "title": "Right to rent checks for landlords: the rules from 1 October 2026 (England)",
        "desc": "For private landlords in England: who to check, the three ways to do it, the 28-day window for time-limited permission, follow-up checks, keeping copies, agents, not discriminating, and fines. From the Home Office guide for checks from 1 October 2026. With a date tool.",
        "h1": "Right to rent checks: what a landlord must do",
        "lead": "Before a tenancy starts, a landlord in England must check that every adult who will live in the home has the right to rent. The Home Office's guide for checks from 1 October 2026 sets out how. This page sets out what it and GOV.UK say, with a tool for the dates.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Who", "Every adult, 18 or over, named or not"),
                  ("When", "Within 28 days before the tenancy, for time-limited permission"),
                  ("Keep copies", "For the tenancy and 1 year after"),
                  ("The fine", "Up to £20,000 for each tenant, says GOV.UK")],
        "tool": """
<h2>Work out the dates</h2>
<div class="card">
<label for="rtstart">The day the tenancy agreement will be entered into</label>
<input type="date" id="rtstart">
<label for="rtperm">If their permission to stay is time-limited, the day it ends (optional)</label>
<input type="date" id="rtperm">
<label for="rtdone">The day you did the check (optional)</label>
<input type="date" id="rtdone">
<button id="rtgo2" type="button">Show the dates</button>
</div>
<div id="rtout2" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function d(v){return new Date(v+'T00:00:00Z');}
function addD(x,n){var y=new Date(x.getTime());y.setUTCDate(y.getUTCDate()+n);return y;}
function addY(x,n){var y=new Date(x.getTime());y.setUTCFullYear(y.getUTCFullYear()+n);if(y.getUTCDate()!==x.getUTCDate())y.setUTCDate(0);return y;}
function nice(x){return x.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
$('rtgo2').addEventListener('click',function(){
  var st=$('rtstart').value,pm=$('rtperm').value,dn=$('rtdone').value,out=$('rtout2'),h='',big;
  if(!st){out.innerHTML='<div class="result warn"><div class="big">Please enter the tenancy date.</div></div>';return;}
  var S=d(st);
  if(pm){big='Check between '+nice(addD(S,-28))+' and '+nice(S);h+='<li>With time-limited permission, the guide says the check must be done no earlier than 28 calendar days before the tenancy agreement is entered into.</li>';
    var base=dn?d(dn):S,fu=d(pm)>addY(base,1)?d(pm):addY(base,1);
    h+='<li><b>Follow-up check:</b> GOV.UK says to do it just before the later of the end of their permission and 12 months after your previous check: about <b>'+nice(fu)+'</b>'+(dn?'':' (counted from the tenancy date, as no check date was entered)')+'.</li>';}
  else{big='Check before '+nice(S);h+='<li>Where the right to rent is not time-limited, the guide says a check may be done at any time before the agreement is entered into.</li>';}
  h+='<li>Check every adult who will live there, and keep copies for the tenancy and 1 year after it ends.</li><li>Our own dates from the rules below.</li>';
  out.innerHTML='<div class="result"><div class="big">'+big+'</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Who must be checked</h2>
<ul>
<li><b>England.</b> The Home Office's guide says the law "requires landlords and their agents in England to check that all adult occupiers have the right to rent".</li>
<li><b>Every adult.</b> GOV.UK says: "Before the start of a new tenancy, you must check all tenants aged 18 and over", even if they are not named on the tenancy agreement. The guide covers every adult who will live in the home as their only or main home.</li>
<li><b>Lodgers too.</b> GOV.UK says you must check that a tenant or lodger can legally rent your property in England.</li>
<li><b>Everyone, the same way.</b> GOV.UK says: "Check all new tenants. It's against the law to only check people you think are not British citizens." The guide says landlords must not discriminate when carrying out checks.</li>
</ul>

<h2>When to check</h2>
<ul>
<li><b>Time-limited permission.</b> GOV.UK says: "If the tenant is only allowed to stay in the UK for a limited time, you need to do the check in the 28 days before the start of the tenancy."</li>
<li><b>No time limit.</b> The guide says a check may be done at any time before the agreement is entered into.</li>
</ul>

<h2>Three ways to check</h2>
<ul>
<li><b>Original documents.</b> The guide says to get original documents from its lists, check them in the person's presence, in person or by video call, and make a clear copy of each that cannot be altered.</li>
<li><b>Online, with a share code.</b> It says to enter the right to rent share code and date of birth on the Home Office service yourself. A share code starts with "R" and is valid for 90 days. It says it is not enough to rely on what the person shows you on their own screen.</li>
<li><b>A registered digital provider.</b> For valid British or Irish passports, it says checks can be done digitally by a provider registered with the Office for Digital Identities and Attributes. From 1 October 2026, it says, digital checks must use a registered provider.</li>
<li><b>Not accepted.</b> GOV.UK says: "You cannot accept biometric residence cards or permits." Ask for a share code instead.</li>
</ul>

<h2>Follow-up checks</h2>
<ul>
<li>GOV.UK says to do a follow-up check just before the later of the end of the tenant's permission to stay and 12 months after your previous check.</li>
<li><b>Report it.</b> It says: "You must tell the Home Office if you find out that your tenant can no longer legally rent property in England after doing a follow-up check."</li>
</ul>

<h2>Keeping copies</h2>
<ul>
<li>The guide says to keep the copies securely for at least one year after the tenancy agreement ends, and then destroy them securely.</li>
</ul>

<h2>If an agent does it</h2>
<ul>
<li>The guide says that where an agent takes on the checks, this should be recorded in a written agreement, and that then the agent is liable for any civil penalty. If checks were not done as set out, the landlord can remain liable.</li>
</ul>

<h2>The penalties</h2>
<ul>
<li>GOV.UK says that if you do not check, you can get a fine of up to £20,000 for each tenant or be sent to prison.</li>
<li>It says you could be fined or sent to prison for up to 5 years if a tenant fails a follow-up check and you do not report it to the Home Office.</li>
</ul>

<h2>What changed on 1 October 2026</h2>
<ul>
<li>The guide applies to checks done on or after 1 October 2026. Its summary of changes includes making registered providers compulsory for digital checks, the move away from visa vignettes from 1 July 2026, more use of eVisas, and checks applying the same way across nationalities.</li>
<li>A refusal because of a right to rent bar also affects a holding deposit: see <a href="../holding-deposit-rules/">holding deposit rules</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Check every adult in the same way, and write down the date, the method and who did it.</li>
<li>Put the follow-up date in your diary the day you do a check for someone with time-limited permission.</li>
<li>Diary the day to destroy the copies, 1 year after each tenancy ends.</li>
</ul>

{shop.writing(SITE_ID, "../", "GOV.UK says to check every adult, keep copies for the tenancy and 1 year after, and do follow-up checks on time. The pack has no right to rent form: the checks are done on the Home Office's own service or with original documents. Its key dates tracker and letting checklists help you keep the dates and the order of steps.", ["Key dates tracker for all your tenancies, in Excel", "Money before move-in: what you can and cannot take", "Advert and offers checklist for the ban on bidding wars"])}

<h2>What the official pages do not say</h2>
<ul>
<li>A set form for recording a check. Keep your own dated record with the copies.</li>
</ul>
""",
        "faq": [("Who needs a right to rent check?",
                 "GOV.UK says that before a new tenancy you must check all tenants aged 18 and over, even if they are not named on the tenancy agreement, and that this covers lodgers too, in England."),
                ("When should a right to rent check be done?",
                 "For someone allowed to stay in the UK for a limited time, GOV.UK says in the 28 days before the start of the tenancy. Otherwise the guide says at any time before the agreement is entered into."),
                ("How long must a landlord keep right to rent copies?",
                 "The Home Office guide says to keep them securely for at least one year after the tenancy agreement ends, then destroy them securely."),
                ("What is the fine for not doing a right to rent check?",
                 "GOV.UK says you can get a fine of up to £20,000 for each tenant or be sent to prison."),
                ("Can I still accept a biometric residence permit?",
                 "No. GOV.UK says you cannot accept biometric residence cards or permits, and to ask the tenant for a share code instead.")],
        "sources": [(SRC_RTR_GUIDE, "Landlord's guide to right to rent checks: 1 October 2026"),
                    (SRC_RTR, "Check your tenant's right to rent"),
                    (SRC_RTR_HOW, "Check your tenant's right to rent: how to do a check"),
                    (SRC_RTR_FURTHER, "Check your tenant's right to rent: further checks")],
    },
    {
        "path": "universal-credit-rent-arrears/",
        "short": "Universal Credit and rent arrears",
        "card": "For landlords: when you can ask for the rent to be paid to you direct, the 2-month and 1-month arrears rules, deductions of up to 15%, consent, and timing. With an arrears tool.",
        "title": "Rent arrears and Universal Credit: getting the rent paid to you direct",
        "desc": "For private landlords: what the DWP's guide for landlords says about Universal Credit, managed payments to the landlord, rent arrears deductions of up to 15%, the 2-month and 1-month arrears rules, consent and timing. With an arrears tool.",
        "h1": "Rent arrears and Universal Credit: what a landlord can ask for",
        "lead": "Universal Credit pays housing costs to the tenant, not the landlord. If rent is not being paid, the DWP's guide for landlords says you can ask for a managed payment straight to you, or a deduction for the arrears. This page sets out what it says, with a tool for the arrears rules.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Paid to", "The tenant, monthly, in arrears"),
                  ("2 months behind", "Ask for a managed payment or an arrears deduction"),
                  ("Deductions", "Up to 15% of the standard allowance"),
                  ("Timing", "Ask within 7 days of the tenant's payment")],
        "tool": """
<h2>Check the arrears rules</h2>
<div class="card">
<label for="ucrent">Monthly rent (£)</label>
<input type="number" id="ucrent" min="0" step="0.01" inputmode="decimal">
<label for="ucowed">Rent owed now (£)</label>
<input type="number" id="ucowed" min="0" step="0.01" inputmode="decimal">
<label for="ucpay">The tenant's last Universal Credit payment day, if you know it (optional)</label>
<input type="date" id="ucpay">
<button id="ucgo" type="button">Show what you can ask for</button>
</div>
<div id="ucout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function nice(x){return x.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
$('ucgo').addEventListener('click',function(){
  var r=parseFloat($('ucrent').value),o=parseFloat($('ucowed').value),p=$('ucpay').value,out=$('ucout'),h='',big;
  if(!(r>0)||!(o>=0)){out.innerHTML='<div class="result warn"><div class="big">Please enter the rent and the amount owed.</div></div>';return;}
  var m=o/r;
  if(m>=2){big='About '+m.toFixed(1)+' months owed: you can ask';h+='<li>The guide says that with arrears of 2 months or more you can request a managed payment or a rent arrears deduction.</li>';}
  else if(m>=1){big='About '+m.toFixed(1)+' months owed';h+='<li>The guide says that with arrears of 1 month built up by underpaying over a period of time, you can request a managed payment. Below 2 months it does not list a deduction.</li>';}
  else{big='Under 1 month owed';h+='<li>The guide links these requests to arrears of 1 month (by underpaying over time) or 2 months. The DWP can also set up a managed payment for other reasons, such as the tenant needing support.</li>';}
  if(p){var d=new Date(p+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+7);h+='<li>The guide says to make your request within 7 days of the tenant\\'s payment to avoid delays: by about <b>'+nice(d)+'</b>.</li>';}
  h+='<li>Our own sums from the rules below. The DWP decides.</li>';
  out.innerHTML='<div class="result"><div class="big">'+big+'</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>How Universal Credit pays the rent</h2>
<ul>
<li>The DWP's guide for landlords says: "Universal Credit is a single, monthly payment which is paid in arrears directly into the claimant's bank account."</li>
<li>Housing costs are part of that one payment, so the rent reaches you only if the tenant pays it, unless a managed payment is set up.</li>
</ul>

<h2>Managed payment to you (rent paid direct)</h2>
<ul>
<li><b>Who can ask.</b> The guide says the tenant, their landlord or their work coach can apply for a managed payment to landlord.</li>
<li><b>When.</b> It says that if the arrears are 2 months or more you can request a managed payment or a rent arrears deduction, and that with arrears of 1 month built up by underpaying over a period of time you can request a managed payment.</li>
<li><b>Other reasons.</b> The DWP's guidance on alternative payment arrangements says a managed payment can also be set up where the tenant needs support, for example because of addiction, mental health problems or past homelessness.</li>
<li><b>How.</b> The guide says you can apply at any time using the <a href="{SRC_UC_DRP}" rel="noopener">Apply for a Direct Rent Payment service</a>.</li>
<li><b>When to send it.</b> It says: "To avoid payment delays, make your request within 7 days of the tenant's Universal Credit payment."</li>
</ul>

<h2>Deductions for arrears</h2>
<ul>
<li>The guide says: "The maximum rate at which deductions for rent arrears can be made is 15% of their Universal Credit standard allowance."</li>
<li>It says only the tenant can ask for that rate to be changed, by contacting Universal Credit.</li>
</ul>

<h2>What happens after you ask</h2>
<ul>
<li><b>The tenant can object.</b> The guide says the tenant will usually be given 14 days to respond with evidence if they want to object. The DWP's guidance on alternative payment arrangements gives 7 days to object and a further 7 days to send evidence. The two pages put it differently.</li>
<li><b>Payments pause.</b> The guide says the tenant's Universal Credit payments will stop until a decision is made on the deduction.</li>
<li><b>The decision.</b> It says the decision is made by Universal Credit, and "We will tell you the decision as soon as it is made." The guidance on alternative payment arrangements says the DWP will not tell you why a request was turned down.</li>
</ul>

<h2>Consent and what you will be told</h2>
<ul>
<li>The guide says the DWP does not have legislation to allow it to tell private landlords that a tenant is claiming Universal Credit.</li>
<li>It says the tenant must give explicit consent for their information to be shared with their landlord, and that a landlord must not ask the tenant for their log-in details.</li>
</ul>

<h2>Your part once it is in place</h2>
<ul>
<li>The guide says landlords are equally responsible for telling the DWP of any changes they could reasonably know might affect the tenant's payment.</li>
<li>It says that if the tenant moves home and you need to end a managed payment, contact the service centre straight away. The number is on the guide.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Keep a running record of rent due and paid, so the months owed are easy to show.</li>
<li>Talk to the tenant first: they can ask for a managed payment themselves.</li>
<li>A managed payment does not stop you using the usual steps for arrears: see <a href="../rent-arrears-steps-for-landlords/">rent arrears: the steps for landlords</a> and <a href="../rent-arrears-repayment-plan/">a repayment plan</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "The DWP's guide links a request to the months of rent owed, so the writing that helps is a clear record of what was due and paid, letters with dates and figures, and a plan in writing if you agree one. The pack has no Universal Credit form: requests go through the DWP's own service.", ["Arrears log in Excel that works out the 3 months' rent test for you", "Three letters, from a friendly reminder to the last one before a notice", "Repayment plan agreement"])}

<h2>What the official pages do not say</h2>
<ul>
<li>Whether a landlord must tell the DWP when arrears are cleared.</li>
<li>Which of the two objection periods applies: the guide and the guidance on alternative payment arrangements differ.</li>
</ul>
""",
        "faq": [("Can a landlord get Universal Credit paid direct?",
                 "The DWP's guide says the tenant, the landlord or the work coach can apply for a managed payment to landlord, and that a landlord can request one with arrears of 2 months or more, or 1 month built up by underpaying over time."),
                ("How much can be taken for rent arrears from Universal Credit?",
                 "The guide says the most is 15% of the tenant's Universal Credit standard allowance, and only the tenant can ask to change the rate."),
                ("How does a landlord apply for a managed payment?",
                 "The guide says you can apply at any time using the Apply for a Direct Rent Payment service, ideally within 7 days of the tenant's Universal Credit payment."),
                ("Will the DWP tell me if my tenant is on Universal Credit?",
                 "The guide says the DWP does not have legislation to allow it to tell private landlords, and the tenant must give explicit consent for their information to be shared."),
                ("Can the tenant object?",
                 "Yes. The guide says the tenant will usually be given 14 days to object with evidence. The guidance on alternative payment arrangements gives 7 days to object and a further 7 for evidence.")],
        "sources": [(SRC_UC_LL, "Universal Credit and rented housing: guide for landlords (updated 10 June 2026)"),
                    (SRC_UC_APA, "Alternative Payment Arrangements (updated 3 December 2025)")],
    },
    {
        "path": "decent-homes-standard-private-rented/",
        "short": "Decent Homes Standard",
        "card": "For landlords: the new standard for private rented homes from 2035, its five parts, what changed on kitchens and bathrooms, heating, window restrictors and the planned fines. With a tick list.",
        "title": "The Decent Homes Standard for private landlords: what is planned for 2035",
        "desc": "For private landlords in England: what the government's policy statement of 28 January 2026 says about the new Decent Homes Standard, its five parts, when it applies, what changes, and how councils will enforce it. With a tick list.",
        "h1": "The Decent Homes Standard: what private landlords need to know",
        "lead": "The government plans a new Decent Homes Standard for private rented homes in England, applying from 2035. Its policy statement of 28 January 2026 sets out five parts and says landlords should not leave everything until the end. This page sets out what it says, with a tick list. The new standard is not law yet.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Applies", "From 2035, says the policy statement"),
                  ("Five parts", "Hazards, repair, facilities, warmth, damp and mould"),
                  ("Earlier", "EPC C by 1 October 2030, under separate rules"),
                  ("Law yet?", "No: regulations still to come")],
        "tool": """
<h2>Tick what is true of your home today</h2>
<div class="card" id="dhs-tool">
<label><input type="checkbox" class="dhs" value="A"> No serious hazards (no Category 1 hazards)</label>
<label><input type="checkbox" class="dhs" value="B"> Key parts, such as the roof, walls, windows, kitchen and bathroom, are in good repair</label>
<label><input type="checkbox" class="dhs" value="C"> A kitchen with adequate space and layout, and a well-placed bathroom and WC</label>
<label><input type="checkbox" class="dhs" value="D"> Heating that heats the whole home and that the tenant can programme, and an EPC of C or better</label>
<label><input type="checkbox" class="dhs" value="E"> Any damp and mould has been put right</label>
<button id="dhsgo" type="button">Show what to look at</button>
</div>
<div id="dhsout" aria-live="polite"></div>
""",
        "js": """
(function(){
var N={A:'Part A: free of Category 1 hazards. The policy statement says the law already requires private rented homes to meet this part.',
B:'Part B: reasonable state of repair. Kitchens and bathrooms must be kept in good repair.',
C:'Part C: reasonably modern facilities. Houses need at least 2, and flats at least 3, from the list.',
D:'Part D: thermal comfort. EPC C by 1 October 2030 comes earlier, under separate rules.',
E:'Part E: damp and mould. A home will be non-decent if damp and mould have not been put right.'};
document.getElementById('dhsgo').addEventListener('click',function(){
  var left=[];document.querySelectorAll('.dhs').forEach(function(c){if(!c.checked)left.push(N[c.value]);});
  var out=document.getElementById('dhsout');
  out.innerHTML=left.length?'<div class="result warn"><div class="big">'+left.length+' part'+(left.length>1?'s':'')+' to look at</div><ul><li>'+left.join('</li><li>')+'</li><li>Our own short list from the policy statement. Only the regulations, when made, will set the test.</li></ul></div>'
   :'<div class="result"><div class="big">Nothing ticked as missing</div><ul><li>Keep records of repairs and checks. Our own short list from the policy statement: only the regulations, when made, will set the test.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>When it applies</h2>
<ul>
<li>The policy statement says: "The new DHS will apply from 2035". It also says landlords "should not delay all action until the end of the implementation period".</li>
<li><b>Earlier for energy.</b> It says private rented homes must be at "an EPC C or equivalent by 1 October 2030", under separate rules. See <a href="../energy-performance-certificate-rented-home/">EPC rules</a>.</li>
<li><b>Not law yet.</b> It says the Renters' Rights Act 2025 places a legal duty on private landlords to meet standards set in regulations. Those regulations have not been made.</li>
</ul>

<h2>The five parts</h2>
<ul>
<li><b>A. No serious hazards.</b> Homes "must be free of 'category 1' hazards", judged under the Housing Health and Safety Rating System. The policy statement says the law already requires private rented homes to meet this part, and that the review of that system "will not change how a category 1 hazard is defined".</li>
<li><b>B. Good repair.</b> A home fails if a key building part, or two or more other parts, is not in a reasonable state of repair. It says: "Kitchens and bathrooms must also be kept in good repair."</li>
<li><b>C. Reasonably modern facilities.</b> Houses must have at least 2, and flats at least 3, from a list that includes a kitchen with adequate space and layout, a well-placed bathroom and WC, and adequate noise insulation.</li>
<li><b>D. Warmth.</b> Homes "must provide a reasonable degree of thermal comfort". It says the main heating must heat the whole home and be programmable by tenants.</li>
<li><b>E. Damp and mould.</b> It says: "Homes will be non-decent if a landlord has not remedied damp and mould." See <a href="../damp-and-mould-landlord-duties/">damp and mould duties</a>.</li>
</ul>

<h2>What changes from the old standard</h2>
<ul>
<li><b>Age.</b> The government response says: "Bathroom and kitchen age is no longer a reason for failure." Repair is what counts.</li>
<li><b>Window restrictors.</b> The policy statement covers child-resistant window restrictors that an adult can override, for windows that meet set conditions.</li>
<li><b>Floor coverings.</b> The government response says it will not bring in a set rule on floor coverings.</li>
</ul>

<h2>How councils will enforce it</h2>
<ul>
<li>The policy statement says the standard "will be enforced by local authorities", with a duty to act on Category 1 hazards.</li>
<li>It plans a new power for councils to issue immediate civil penalties of up to £7,000, subject to secondary legislation, and to raise the most for not following enforcement action from £30,000 to £40,000.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Fix hazards and damp now: those duties already apply.</li>
<li>Plan bigger jobs, such as heating and insulation, around the 2030 EPC date.</li>
<li>Keep dated records of repairs, checks and what tenants reported.</li>
</ul>

{shop.writing(SITE_ID, "../", "The standard is not law yet, and no official page sets out a form for it. What helps now is a clear record of dates: when each check was done, when a repair was reported and fixed, and when the next certificate is due. The pack's key dates tracker keeps those dates for all your tenancies.", ["Key dates tracker for all your tenancies, in Excel", "The new rules at a glance: every key number and date on two pages"])}

<h2>What the official pages do not say</h2>
<ul>
<li>The exact regulations. The policy statement sets out plans, and the wording may change before they are made.</li>
<li>The detailed guidance it promised. We have not seen it published.</li>
</ul>
""",
        "faq": [("When does the Decent Homes Standard apply to private landlords?",
                 "The government's policy statement of 28 January 2026 says the new Decent Homes Standard will apply from 2035. It is not law yet: regulations are still to be made."),
                ("What are the five parts of the new Decent Homes Standard?",
                 "Free of Category 1 hazards, a reasonable state of repair, reasonably modern facilities, a reasonable degree of thermal comfort, and damp and mould put right."),
                ("Will an old kitchen fail the Decent Homes Standard?",
                 "The government response says bathroom and kitchen age is no longer a reason for failure. Kitchens and bathrooms must be kept in good repair."),
                ("What fines will councils be able to give?",
                 "The policy statement plans immediate civil penalties of up to £7,000, subject to secondary legislation, and a higher maximum of £40,000 for not following enforcement action."),
                ("Do I need to do anything before 2035?",
                 "The policy statement says landlords should not delay all action until the end of the implementation period. Category 1 hazards already apply, and EPC C is planned by 1 October 2030.")],
        "sources": [(SRC_DHS_POLICY, "The New Decent Homes Standard: policy statement (28 January 2026)"),
                    (SRC_DHS_RESPONSE, "Consultation on a reformed Decent Homes Standard: government response (28 January 2026)")],
    },
    {
        "path": "smoke-and-carbon-monoxide-alarms/",
        "short": "Smoke and CO alarms",
        "card": "For landlords: a smoke alarm on each storey, carbon monoxide alarms by fixed combustion appliances, the check on day one, repairs, records and the £5,000 fine. With a room checker.",
        "title": "Smoke and carbon monoxide alarms: a landlord's duties (England)",
        "desc": "For landlords in England: where smoke and carbon monoxide alarms must go, the check on the first day of a tenancy, repairing faulty alarms, keeping records and the fine of up to £5,000, from the government's guidance on the 2022 rules. With a room checker.",
        "h1": "Smoke and carbon monoxide alarms: what a landlord must do",
        "lead": "Landlords in England must fit smoke alarms and, since 1 October 2022, carbon monoxide alarms by most fixed heating appliances. The government's guidance on the alarm rules sets out where they go, the check on day one and repairs. This page sets out what it says, with a room checker.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Smoke alarms", "At least one on each storey with living accommodation"),
                  ("CO alarms", "In living rooms with a fixed combustion appliance, not gas cookers"),
                  ("Day one", "Check every alarm works on the day a new tenancy begins"),
                  ("The fine", "Up to £5,000 if a remedial notice is not followed")],
        "tool": """
<h2>Check a room</h2>
<div class="card">
<label for="alroom">Is the room used as living accommodation, such as a bedroom, living room or kitchen?</label>
<select id="alroom"><option value="y">Yes</option><option value="n">No, for example a bathroom or store</option></select>
<label for="alapp">What fixed appliance burns fuel in it?</label>
<select id="alapp"><option value="none">None</option><option value="boiler">A gas or oil boiler</option><option value="fire">A gas fire, wood burner or open fire</option><option value="cooker">A gas cooker only</option></select>
<button id="algo" type="button">Show what is needed</button>
</div>
<div id="alout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('algo').addEventListener('click',function(){
  var r=$('alroom').value,a=$('alapp').value,out=$('alout'),big,h='';
  if(r==='n'){big='No carbon monoxide alarm needed in this room';h+='<li>The guidance links CO alarms to rooms used as living accommodation. If you are not sure whether a room counts, read the definitions in the guidance.</li>';}
  else if(a==='boiler'||a==='fire'){big='A carbon monoxide alarm is needed in this room';h+='<li>The guidance says a CO alarm is needed in any room used as living accommodation that contains a fixed combustion appliance, not counting gas cookers.</li>';}
  else if(a==='cooker'){big='No carbon monoxide alarm required for a gas cooker';h+='<li>The guidance excludes gas cookers. You may still choose to fit one.</li>';}
  else{big='No carbon monoxide alarm required in this room';}
  h+='<li>Separately, every storey with a room used as living accommodation needs at least one smoke alarm.</li><li>Our own short checker. The guidance and the regulations set the test.</li>';
  out.innerHTML='<div class="result"><div class="big">'+big+'</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Where alarms must go</h2>
<ul>
<li><b>Smoke alarms.</b> The guidance says landlords must "Ensure at least one smoke alarm is equipped on each storey of their homes where there is a room used as living accommodation."</li>
<li><b>Carbon monoxide alarms.</b> It says landlords must "Ensure a carbon monoxide alarm is equipped in any room used as living accommodation which contains a fixed combustion appliance (excluding gas cookers)." This came into force on 1 October 2022.</li>
<li><b>An older page.</b> GOV.UK's private renting page still says carbon monoxide alarms are for rooms with a solid fuel appliance. The 2022 guidance is the newer and wider rule.</li>
</ul>

<h2>The check on day one</h2>
<ul>
<li>The guidance says landlords must check that each alarm is in proper working order "on the day the tenancy begins if it is a new tenancy."</li>
<li><b>Records.</b> It says: "It is the responsibility of landlords to keep a record of when alarms are tested." It gives the example of going through the inventory on day one and having the tenant sign that the alarms were tested and work.</li>
</ul>

<h2>Faulty alarms</h2>
<ul>
<li>The guidance says landlords must ensure alarms "are repaired or replaced once informed and found that they are faulty."</li>
<li>It says tenants are advised to try replacing the batteries first, then tell the landlord if the alarm still does not work.</li>
</ul>

<h2>Which alarms</h2>
<ul>
<li>It says: "The regulations do not stipulate the type of alarms (such as mains powered ('hard-wired') or battery powered) that should be installed."</li>
<li>It says alarms with "sealed for life" batteries are the better option than replaceable batteries, and recommends following the manufacturer's instructions on where to fit them.</li>
</ul>

<h2>Who is covered</h2>
<ul>
<li>The guidance says the rules cover private and social rented homes, with exceptions. These include where a tenant shares a kitchen or living room with the landlord or the landlord's family, long leases, and student halls.</li>
<li>It says the rules apply to unlicensed houses in multiple occupation. Licensed ones are covered by the licence conditions instead.</li>
</ul>

<h2>The fine</h2>
<ul>
<li>The guidance says: "The requirements are enforced by local authorities who can impose a fine of up to £5,000 where a landlord fails to comply with a remedial notice."</li>
<li>Gas safety and electrical checks are separate duties: see <a href="../landlord-gas-and-electrical-safety/">gas and electrical safety</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Test every alarm on the first day, with the tenant there, and both sign the inventory.</li>
<li>Write down each alarm's place and the expiry date on its label.</li>
<li>Reply to a report of a faulty alarm in writing, with the day it was fixed.</li>
</ul>

{shop.writing(SITE_ID, "../", "The guidance says it is the landlord's job to keep a record of when alarms are tested, for example a signed inventory on day one. The pack has no alarm form, but its key dates tracker keeps each tenancy's check dates, and its checklist covers what to give before move-in.", ["Key dates tracker for all your tenancies, in Excel", "Money before move-in: what you can and cannot take"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A set time</b> to repair a faulty alarm. The guidance says once informed and found faulty.</li>
<li><b>How long</b> a landlord has to act on a council's remedial notice. We have not read the council guidance that gives it.</li>
</ul>
""",
        "faq": [("Where must a landlord fit smoke alarms?",
                 "The government's guidance says at least one smoke alarm on each storey of the home where there is a room used as living accommodation."),
                ("Does a landlord need a carbon monoxide alarm for a gas boiler?",
                 "Yes, if it is in a room used as living accommodation. Since 1 October 2022 the guidance says a carbon monoxide alarm is needed in any such room with a fixed combustion appliance, not counting gas cookers."),
                ("Must alarms be hard-wired?",
                 "No. The guidance says the regulations do not set the type of alarm, mains or battery, though it says sealed for life batteries are the better option."),
                ("When must alarms be tested?",
                 "The guidance says on the day the tenancy begins, if it is a new tenancy, and that landlords must keep a record of when alarms are tested."),
                ("What is the fine for not fitting alarms?",
                 "The guidance says councils can impose a fine of up to £5,000 where a landlord fails to comply with a remedial notice.")],
        "sources": [(SRC_ALARMS, "Smoke and carbon monoxide alarm regulations: guidance for landlords and tenants (updated 29 July 2022)"),
                    (SRC_SAFETY, "Private renting: your landlord's safety responsibilities")],
    },
    {
        "path": "hmo-licence-landlords/",
        "short": "HMO licences",
        "card": "For landlords: what counts as an HMO, when a licence is needed, how long it lasts, the conditions including minimum bedroom sizes, and the fines. With a bedroom size checker.",
        "title": "HMO licence: when landlords need one, and the minimum bedroom sizes (England)",
        "desc": "For landlords in England: what an HMO is, when a large HMO needs a licence, council licensing schemes, how long a licence lasts, the conditions, the minimum bedroom sizes of 6.51, 10.22 and 4.64 square metres, and the fines. With a bedroom size checker.",
        "h1": "HMO licences: what a landlord needs to know",
        "lead": "A house share let to 5 or more people from more than one household needs a licence from the council, and some councils license smaller ones too. This page sets out what GOV.UK and the government's licensing guidance say, with a checker for the minimum bedroom sizes.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("An HMO", "At least 3 people, not from 1 household"),
                  ("Licence needed", "5 or more people, more than 1 household, sharing facilities"),
                  ("Lasts", "Up to 5 years, fee set by the council"),
                  ("Bedrooms", "At least 6.51 m² for one person over 10")],
        "tool": """
<h2>Check a bedroom</h2>
<div class="card">
<label for="hmarea">Floor area of the room, in square metres (leave out parts where the ceiling is under 1.5 metres)</label>
<input type="number" id="hmarea" min="0" step="0.01" inputmode="decimal">
<label for="hmwho">Who will sleep in it?</label>
<select id="hmwho"><option value="1">One person aged over 10</option><option value="2">Two people aged over 10</option><option value="c">One child under 10</option></select>
<button id="hmgo" type="button">Check the size</button>
</div>
<div id="hmout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var MIN={'1':6.51,'2':10.22,'c':4.64};
$('hmgo').addEventListener('click',function(){
  var a=parseFloat($('hmarea').value),w=$('hmwho').value,m=MIN[w],out=$('hmout');
  if(!(a>0)){out.innerHTML='<div class="result warn"><div class="big">Please enter the floor area.</div></div>';return;}
  var ok=a>=m,h='<li>The guidance gives a minimum of '+m+' m² for this use in a licensed HMO.</li>';
  if(a<4.64)h+='<li>It says a room of less than 4.64 m² may not be used as sleeping accommodation at all, and the council must be told about it.</li>';
  h+='<li>Our own check against the national minimums. The council can set other conditions in the licence.</li>';
  out.innerHTML='<div class="result'+(ok?'':' warn')+'"><div class="big">'+(ok?'Meets the minimum size':'Too small for this use')+'</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What an HMO is</h2>
<ul>
<li>GOV.UK says a house in multiple occupation "is a property rented out by at least 3 people who are not from 1 'household' (for example a family)", who share facilities such as the bathroom and kitchen.</li>
</ul>

<h2>When you need a licence</h2>
<ul>
<li><b>Large HMOs.</b> GOV.UK says you need a licence if the property is rented to 5 or more people who form more than 1 household, some or all tenants share toilet, bathroom or kitchen facilities, and at least 1 tenant pays rent.</li>
<li><b>Smaller ones.</b> It says: "Even if your property is smaller and rented to fewer people, you may still need a licence depending on the area." Check with your council.</li>
<li><b>Each property.</b> It says you need a separate licence for each HMO, and a managing agent can apply for you.</li>
</ul>

<h2>How long it lasts and the fee</h2>
<ul>
<li>GOV.UK says: "A licence is valid for a maximum of 5 years." It says you must renew before it runs out.</li>
<li>It says the fee is set by the council.</li>
</ul>

<h2>What the council checks</h2>
<ul>
<li>GOV.UK says the council checks that the house is suitable for the number of occupants, and that the manager, you or an agent, is "fit and proper", for example with no criminal record or breach of landlord laws.</li>
<li><b>Conditions.</b> It says licence conditions include sending the council an updated gas safety certificate every year, installing and maintaining smoke alarms, and providing safety certificates for electrical appliances when asked. The council can add others. See <a href="../smoke-and-carbon-monoxide-alarms/">smoke and carbon monoxide alarms</a> and <a href="../landlord-gas-and-electrical-safety/">gas and electrical safety</a>.</li>
<li><b>Rubbish.</b> The government's licensing guidance says licensed HMOs must follow the council's scheme for storing and disposing of rubbish, if it has one.</li>
</ul>

<h2>Minimum bedroom sizes</h2>
<ul>
<li>The government's licensing guidance says licences must set these minimum floor areas for rooms used for sleeping:
<ul><li>6.51 m² for one person over 10 years of age;</li><li>10.22 m² for two persons over 10 years;</li><li>4.64 m² for one child under the age of 10 years.</li></ul></li>
<li>It says a room of less than 4.64 m² may not be used as sleeping accommodation, and the landlord must tell the council about any such room.</li>
<li>It says the area is measured wall to wall, leaving out any part where the ceiling is less than 1.5m high, and that shared space elsewhere cannot make up for a small bedroom.</li>
</ul>

<h2>Fines</h2>
<ul>
<li>GOV.UK says: "You could get an unlimited fine for renting out an unlicensed HMO".</li>
<li>For breaking a licence condition, such as letting a room that is too small for sleeping, the 2018 licensing guidance says the licence holder could get an unlimited fine, or a financial penalty of up to £30,000 instead of prosecution. That guidance is from before the Renters' Rights Act 2025, and we have not checked whether that figure has changed.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Measure every bedroom and keep the figures with the licence.</li>
<li>Diary the licence end date and the yearly gas certificate for the council.</li>
<li>Ask your council whether it runs a licensing scheme for smaller HMOs or all rented homes.</li>
</ul>

{shop.writing(SITE_ID, "../", "GOV.UK says a licence lasts up to 5 years and the council wants an updated gas certificate every year. The pack has no licence form, because each council has its own. Its key dates tracker keeps the licence end date and the certificate dates for every property.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>The fee.</b> Each council sets its own.</li>
<li><b>Which areas</b> license smaller HMOs or all rented homes. Ask the council.</li>
</ul>
""",
        "faq": [("When does a landlord need an HMO licence?",
                 "GOV.UK says when the property is rented to 5 or more people forming more than 1 household, some or all share a toilet, bathroom or kitchen, and at least 1 pays rent. Some councils also license smaller HMOs."),
                ("How long does an HMO licence last?",
                 "GOV.UK says a maximum of 5 years, with a fee set by the council."),
                ("What are the minimum bedroom sizes in an HMO?",
                 "The government's licensing guidance says 6.51 m² for one person over 10, 10.22 m² for two people over 10 and 4.64 m² for a child under 10. A room under 4.64 m² may not be used for sleeping."),
                ("What is the fine for an unlicensed HMO?",
                 "GOV.UK says you could get an unlimited fine for renting out an unlicensed HMO."),
                ("Do I need to send the council a gas safety certificate?",
                 "GOV.UK says licence conditions include sending the council an updated gas safety certificate every year.")],
        "sources": [(SRC_HMO, "House in multiple occupation licence"),
                    (SRC_HMO_GUIDE, "Houses in multiple occupation and residential property licensing reform: guidance for local housing authorities (last updated 9 October 2019)"),
                    (SRC_HMO_PDF, "The same guidance as a PDF")],
    },
    {
        "path": "rent-repayment-orders/",
        "short": "Rent repayment orders",
        "card": "For landlords: what a rent repayment order is, the offences that can lead to one, up to 24 months' rent, superior landlords, repeat offenders and the time to apply. With a sum tool.",
        "title": "Rent repayment orders: what landlords risk under the Renters' Rights Act (England)",
        "desc": "For landlords in England: what the government's guide to the Renters' Rights Act says about rent repayment orders, the offences that can lead to one, the maximum doubling to 24 months' rent, superior landlords and company directors, repeat offenders and the time to apply. With a sum tool.",
        "h1": "Rent repayment orders: what a landlord can be made to pay back",
        "lead": "If a landlord commits certain offences, a tenant or council can ask a tribunal to order rent to be paid back. The Renters' Rights Act made these orders wider and bigger. This page sets out what the government's guide and roadmap say, with a tool to see what is at stake.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Who decides", "The First-tier Tribunal"),
                  ("The most", "Up to 24 months' rent, doubled from 12"),
                  ("Time to apply", "Up to 24 months after the offence, from 12"),
                  ("Started", "1 May 2026, says the roadmap")],
        "tool": """
<h2>See what is at stake</h2>
<div class="card">
<label for="rrrent">Monthly rent (£)</label>
<input type="number" id="rrrent" min="0" step="0.01" inputmode="decimal">
<label for="rrday">The day of the offence, if there was one (optional)</label>
<input type="date" id="rrday">
<button id="rrgo" type="button">Show the figures</button>
</div>
<div id="rrout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function nice(x){return x.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
$('rrgo').addEventListener('click',function(){
  var r=parseFloat($('rrrent').value),d=$('rrday').value,out=$('rrout'),h='';
  if(!(r>0)){out.innerHTML='<div class="result warn"><div class="big">Please enter the monthly rent.</div></div>';return;}
  h+='<li>The guide says the most a landlord can be ordered to pay will double from 12 to 24 months of rent: up to <b>£'+(r*24).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2})+'</b> here, against £'+(r*12).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2})+' before.</li>';
  h+='<li>It says landlords who have had enforcement action for an offence before must pay the maximum if they commit that offence again.</li>';
  if(d){var x=new Date(d+'T00:00:00Z');x.setUTCMonth(x.getUTCMonth()+24);h+='<li>The guide says a tenant or council will have 24 months after the offence to apply: until about <b>'+nice(x)+'</b>.</li>';}
  h+='<li>Our own sums. The tribunal decides the amount, and the pages we read do not say how offences before 1 May 2026 are treated.</li>';
  out.innerHTML='<div class="result warn"><div class="big">Up to 24 months of rent</div><ul>'+h+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What a rent repayment order is</h2>
<ul>
<li>The government's guide to the Renters' Rights Act says tenants of a landlord who has committed one of the listed offences "can apply to the First-tier Tribunal for a rent repayment order."</li>
<li>It says: "If the Tribunal is satisfied beyond reasonable doubt that the landlord has committed one of the listed offences", it can order the landlord to repay an amount of rent.</li>
<li><b>Councils too.</b> It says: "Local authorities can also pursue rent repayment orders where the rent has been paid by Housing Benefit or Universal Credit."</li>
</ul>

<h2>The offences</h2>
<ul>
<li><b>Already covered,</b> the guide lists: violence for securing entry, eviction and harassment of occupiers; failure to comply with an improvement notice; control or management of an unlicensed house or HMO; and breach of a banning order. See <a href="../hmo-licence-landlords/">HMO licences</a>.</li>
<li><b>Added by the Act,</b> it lists knowingly or recklessly misusing a possession ground, breaching a restriction on letting or marketing a home, giving false information to the private rented sector database, and continuing breaches after a fine under the tenancy rules, the landlord redress scheme or the database.</li>
<li>It also says tenants will be able to seek an order if a landlord persistently fails to join the new ombudsman, and that under the planned Decent Homes Standard a tenant or council can apply too.</li>
</ul>

<h2>What changed</h2>
<ul>
<li><b>Bigger.</b> The guide says: "The maximum amount of rent a landlord can be ordered to pay will double from 12 to 24 months".</li>
<li><b>Longer to apply.</b> It says the time a tenant or council has to apply after the offence goes from 12 to 24 months.</li>
<li><b>Wider.</b> It says: "We are extending rent repayment orders to superior landlords and company directors".</li>
<li><b>Repeat offenders.</b> It says landlords who have had enforcement action for an offence will have to pay the maximum if they commit that offence again.</li>
<li><b>When.</b> The government's roadmap puts these changes in its first phase and says: "These measures will all take effect on 1 May 2026."</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Never use a possession ground you cannot show is true: see <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</li>
<li>Check whether your property needs a licence, and keep proof of every safety check.</li>
<li>Never change the locks or remove belongings to make a tenant leave.</li>
</ul>

{shop.writing(SITE_ID, "../", "Misusing a possession ground is one of the new offences that can lead to an order. The writing that helps is clear evidence for the reason you give, and a record of how and when the notice was given. The pack's checklists and records are built for that.", ["Checklist before you give Form 3A", "A record of how and when you gave a notice", "The new rules at a glance: every key number and date on two pages"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How offences before 1 May 2026</b> are treated under the new limits.</li>
<li><b>How the tribunal sets the amount</b> below the maximum. We have not read the tribunal's own guidance.</li>
</ul>
""",
        "faq": [("What is a rent repayment order?",
                 "An order by the First-tier Tribunal that a landlord repay rent, where the tribunal is satisfied beyond reasonable doubt that the landlord committed one of the listed offences. Tenants can apply, and councils where rent was paid by Housing Benefit or Universal Credit."),
                ("How much can a rent repayment order be for?",
                 "The government's guide says the maximum doubles from 12 to 24 months of rent, and repeat offenders must pay the maximum."),
                ("Which offences can lead to a rent repayment order?",
                 "The guide lists illegal eviction and harassment, failing to comply with an improvement notice, an unlicensed HMO or house, breach of a banning order, and new offences such as misusing a possession ground."),
                ("How long does a tenant have to apply?",
                 "The guide says the time to apply after the offence goes from 12 to 24 months."),
                ("When did the changes start?",
                 "The government's roadmap says its first phase of measures, including the stronger rent repayment orders, takes effect on 1 May 2026.")],
        "sources": [(SRC_RRA_GUIDE, "Guide to the Renters' Rights Act (published 6 November 2025)"),
                    (SRC_RRA_ROADMAP, "Implementing the Renters' Rights Act 2025: our roadmap (published 13 November 2025)")],
    },
    {
        "path": "prs-landlord-ombudsman/",
        "short": "PRS Landlord Ombudsman",
        "card": "For landlords: the new mandatory private rented sector ombudsman scheme to come in 2028, what it does, the fee for landlords, dispute resolution and landlord support resources.",
        "title": "PRS Landlord Ombudsman: mandatory membership from 2028 (England)",
        "desc": "For private landlords in England: the government's plans for the mandatory Private Rented Sector Landlord Ombudsman from 2028, what it does, the charging model for landlords, dispute resolution outside courts, and support resources for landlords.",
        "h1": "The Private Rented Sector Landlord Ombudsman: what landlords need to know",
        "lead": "The Renters' Rights Act 2025 will establish a new mandatory Landlord Ombudsman for the private rented sector in England. The government's implementation roadmap, published November 2025, says membership will be required from 2028. This page sets out what the government says about the scheme, when it starts, and what it does.",
        "checked": "6 December 2026",
        "checked_iso": "2026-12-06",
        "facts": [("When membership is required", "2028"),
                  ("Who must join", "All private rented sector landlords"),
                  ("What it does", "Provides dispute resolution between landlords and tenants"),
                  ("The fee", "Fair and proportionate model (confirmed closer to launch)")],
        "tool": "",
        "js": "",
        "body": f"""
<p>This guide is written for landlords.</p>

<h2>What is the PRS Landlord Ombudsman?</h2>
<ul>
<li>The government's implementation roadmap for the Renters' Rights Act 2025 says: "We will establish the PRS Landlord Ombudsman during Phase 2. The Ombudsman will provide a redress service for private rented sector tenants when things go wrong."</li>
<li>It says the scheme "will also support landlords with tools, guidance and training on handling complaints from tenants early."</li>
<li>It applies in England.</li>
</ul>

<h2>When you must join</h2>
<ul>
<li>The government's roadmap says membership will be <b>mandatory for all PRS landlords.</b></li>
<li>It sets out the implementation in stages: "Stage 1 will happen at least 12 to 18 months before implementation. The Secretary of State will choose a scheme administrator to run the new service, which will then need time to scale up."</li>
<li>It says: "Stage 2 will require landlords to be members of the new service – we expect this to be in 2028, when the Secretary of State is confident the service is ready for delivery. We will make sure landlords are given sufficient notice in advance of requiring them to be members of the scheme."</li>
<li><b>Not before the database.</b> The roadmap says ombudsman implementation happens after the introduction of the PRS Database (which is expected from late 2026).</li>
</ul>

<h2>What the ombudsman does</h2>
<ul>
<li>The roadmap says it provides "a redress service for private rented sector tenants when things go wrong."</li>
<li>It is an alternative to court for disputes between landlords and tenants, so tenants can resolve issues "without costly court proceedings," according to the roadmap.</li>
<li>It is part of the government's plan to improve dispute resolution, alongside expanding the role of local councils and courts.</li>
</ul>

<h2>What support you will get</h2>
<ul>
<li>The roadmap says the ombudsman scheme "will also support landlords with tools, guidance and training on handling complaints from tenants early."</li>
<li>This means landlords will have resources to help avoid disputes or resolve them quickly before they reach the ombudsman.</li>
</ul>

<h2>The fee for landlords</h2>
<ul>
<li>The government's roadmap says: "Landlords will be required to fund the service through a fair and proportionate charging model, confirmed closer to launch."</li>
<li>The fee has not been announced yet. The government says it will confirm the amount before landlords are required to join.</li>
<li>This is a mandatory cost for all landlords once membership is required in 2028.</li>
</ul>

<h2>What happens if a landlord does not join</h2>
<ul>
<li>The roadmap confirms the scheme is mandatory: "Landlords will be required to sign up to a scheme, after it has scaled up and is ready to accept members."</li>
<li>The government's guide to the Renters' Rights Act says tenants can seek rent repayment orders if a landlord "persistently fails to join the new ombudsman."</li>
<li>Non-membership can be a breach that leads to fines and other enforcement action.</li>
</ul>

<h2>How it fits with other changes</h2>
<ul>
<li>The ombudsman is part of Phase 2 of the Renters' Rights Act, alongside the PRS Database and other measures. Phase 1 (which came into force on 1 May 2026) focused on tenancy rights and landlord duties.</li>
<li>The roadmap says the government will continue to explore ways to share information between the Database and the Ombudsman to minimize the burden on landlords.</li>
<li>Unlike rent repayment orders, which go to a tribunal, the ombudsman is a faster, less formal way to resolve disputes between landlords and tenants.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Keep an eye on government announcements about the ombudsman once a scheme administrator is chosen, expected sometime in 2027.</li>
<li>Treat tenant complaints seriously and try to resolve them early. The ombudsman's support resources will help with this.</li>
<li>Budget for the ombudsman fee once the charging model is announced, in advance of 2028 membership.</li>
<li>Make sure your records show how and when you responded to tenant concerns: this will be important if a complaint reaches the ombudsman.</li>
</ul>

{shop.writing(SITE_ID, "../", "The government says the ombudsman will support landlords with guidance and training on handling complaints early. The Landlord Paperwork Pack includes templates for handling tenants' requests and a full record system to track all your landlord actions and dates.", ["Reply to a tenant's notice to leave", "The new rules at a glance: every key number and date on two pages", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>The fee amount</b> for joining the ombudsman.</li>
<li><b>Exact details of the scheme's scope</b> – what types of disputes it will handle, and what it will not.</li>
<li><b>The name of the scheme administrator</b> – the government will announce this once chosen.</li>
<li><b>How it will interact with letting agent redress schemes</b> that already exist.</li>
</ul>
""",
        "faq": [("When do landlords have to join the PRS Landlord Ombudsman?",
                 "The government's roadmap says membership will be required in 2028, once the scheme administrator has had time to scale up the service. Landlords will be given sufficient notice before membership becomes mandatory."),
                ("What does the ombudsman do?",
                 "It provides a redress service for private rented sector tenants when disputes arise with landlords, offering an alternative to costly court proceedings. It also provides landlords with tools, guidance and training for handling complaints early."),
                ("Who must join?",
                 "All private rented sector landlords in England will be required to be members once the scheme comes into force in 2028."),
                ("How much does it cost?",
                 "The government says landlords will fund the service through a 'fair and proportionate charging model' that will be confirmed closer to launch. The fee amount has not been announced yet."),
                ("What if I do not join?",
                 "The roadmap confirms membership is mandatory. The government's guide says tenants can seek rent repayment orders if a landlord persistently fails to join, and non-membership could lead to fines and other enforcement action."),
                ("How does it fit with the other Renters' Rights Act changes?",
                 "The ombudsman is part of Phase 2 of the reforms, alongside the PRS Database, and comes after Phase 1 changes (which took effect 1 May 2026) on tenancy rights and possession grounds.")],
        "sources": [(SRC_RRA_ROADMAP, "Implementing the Renters' Rights Act 2025: our roadmap (published 13 November 2025)"),
                    (SRC_RRA_GUIDE, "Guide to the Renters' Rights Act (published 6 November 2025)")],
    },
    {
        "path": "renting-to-tenants-with-children-or-on-benefits/",
        "short": "Children and benefits",
        "card": "For landlords and agents: the ban on refusing renters with children or on benefits, 'No DSS' adverts, what you can still check, mortgage and insurance terms, and fines of up to £7,000. With an advert checker.",
        "title": "Renting to tenants with children or on benefits: the ban on discrimination (England)",
        "desc": "For landlords and letting agents in England: what the government's guide to the Renters' Rights Act says about the ban on discriminating against renters with children or on benefits, 'No DSS' adverts, affordability checks, mortgage and insurance terms, and civil penalties of up to £7,000. With an advert wording checker.",
        "h1": "Tenants with children or on benefits: what landlords and agents must not do",
        "lead": "The Renters' Rights Act makes it illegal for landlords and agents in England to discriminate against people with children or who receive benefits. The government's roadmap puts this in the changes taking effect on 1 May 2026. This page sets out what the government's guide says, with a checker for advert wording.",
        "checked": "1 December 2026",
        "checked_iso": "2026-12-01",
        "facts": [("Banned", "Refusing renters because they have children or get benefits"),
                  ("Adverts", "'No DSS' is named as an example"),
                  ("Still allowed", "Affordability and referencing checks"),
                  ("The fine", "Up to £7,000, from the council")],
        "tool": """
<h2>Check your advert wording</h2>
<div class="card">
<label for="dwtext">Paste the text of your advert or listing</label>
<textarea id="dwtext" rows="6" style="width:100%"></textarea>
<button id="dwgo" type="button">Check the wording</button>
</div>
<div id="dwout" aria-live="polite"></div>
""",
        "js": """
(function(){
var R=[[/no\\s*dss/i,'"No DSS"'],[/dss/i,'"DSS"'],[/no\\s+(housing\\s+)?benefit/i,'"no benefits" or "no housing benefit"'],[/no\\s+universal\\s+credit/i,'"no Universal Credit"'],[/no\\s+(children|kids|families)/i,'"no children" or "no families"'],[/(adults?|couples?)\\s+only/i,'"adults only" or "couples only"'],[/professionals?\\s+only/i,'"professionals only"'],[/working\\s+(people|tenants|professionals)\\s+only/i,'"working tenants only"'],[/must\\s+be\\s+(in\\s+)?(full[- ]time\\s+)?employ/i,'"must be employed"']];
document.getElementById('dwgo').addEventListener('click',function(){
  var t=document.getElementById('dwtext').value,out=document.getElementById('dwout'),hits=[];
  if(!t.trim()){out.innerHTML='<div class="result warn"><div class="big">Please paste some text.</div></div>';return;}
  R.forEach(function(r){if(r[0].test(t)&&hits.indexOf(r[1])<0)hits.push(r[1]);});
  if(hits.indexOf('"No DSS"')>=0){hits=hits.filter(function(h){return h!=='"DSS"';});}
  out.innerHTML=hits.length?'<div class="result warn"><div class="big">'+hits.length+' phrase'+(hits.length>1?'s':'')+' to look at</div><ul><li>Found: '+hits.join(', ')+'.</li><li>The guide names "No DSS" adverts as an example of what the ban covers, and says landlords can decide on affordability but not on the basis that someone has children or receives benefits.</li><li>Our own word list. It cannot catch everything, and a phrase it finds is not always a breach.</li></ul></div>'
   :'<div class="result"><div class="big">No phrases from our list found</div><ul><li>Our own short word list. It cannot catch everything: the guide also covers indirect practices.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What is banned</h2>
<ul>
<li>The government's guide to the Renters' Rights Act says the Act will "Make it illegal for landlords and agents to discriminate against prospective tenants in receipt of benefits or with children".</li>
<li>It says this covers overt practices, "such as 'No DSS' adverts", and "indirect practices intentionally designed to prevent families with children or people who receive benefits from entering into a tenancy."</li>
<li>It applies in England.</li>
</ul>

<h2>When it started</h2>
<ul>
<li>The government's roadmap lists in its first phase: "make it illegal to discriminate against renters who have children or receive benefits", and says: "These measures will all take effect on 1 May 2026."</li>
<li>The guide, published in November 2025, said more information on putting these rules in place would follow.</li>
</ul>

<h2>What you can still do</h2>
<ul>
<li>The guide says landlords and agents "will continue to have the final say on who they let their property to", and can carry out referencing checks to make sure tenancies are sustainable.</li>
<li>It says: "They will be able to do this based on affordability, but not on the basis the prospective tenant has children or is in receipt of benefits."</li>
<li>It says: "Landlords and agents should consider applicants on their individual circumstances."</li>
<li><b>Suitability.</b> It says it will be for those letting to consider whether excluding tenants with children "represents a proportionate means of achieving a legitimate aim".</li>
<li>Rent in advance is limited separately: see <a href="../rent-in-advance-rules/">rent in advance rules</a>.</li>
</ul>

<h2>Mortgage, lease and insurance terms</h2>
<ul>
<li>The guide says terms in mortgages and superior agreements that restrict letting to renters without children or who do not receive benefits "are of no effect". A superior landlord may only restrict letting to families with children if it is a proportionate means of achieving a legitimate aim.</li>
<li>It says insurance contracts that began before the rules came in are exempt until they end or are renewed, and that such terms in a new insurance contract have no effect.</li>
</ul>

<h2>The penalties</h2>
<ul>
<li>The guide says councils can impose civil penalties "up to £7,000 for breaches" on landlords and anyone acting for them, and that there can be multiple penalties for continued and repeat breaches. A penalty can be appealed to the First-tier Tribunal.</li>
<li>It says prospective tenants can pursue a breach through their council or the courts, and seek redress through the new ombudsman and letting agent redress schemes.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Use the same affordability test for every applicant, whatever their income comes from, and write it down.</li>
<li>Take "No DSS", "no children" and "professionals only" out of adverts and listings, including old ones.</li>
<li>Check your mortgage and insurance papers, and tell your agent the rules.</li>
</ul>

{shop.writing(SITE_ID, "../", "The guide says landlords keep the final say and can check affordability, but must consider applicants on their individual circumstances. The pack's advert and offers checklist and its money before move-in checklist help you run the same steps for every applicant.", ["Advert and offers checklist for the ban on bidding wars", "Money before move-in: what you can and cannot take"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A list of words</b> that are banned in adverts. "No DSS" is the only example the guide gives.</li>
<li><b>How affordability</b> should be judged. That is for each landlord, applied fairly.</li>
</ul>
""",
        "faq": [("Is 'No DSS' illegal?",
                 "The government's guide names 'No DSS' adverts as an example of the discrimination the Renters' Rights Act bans in England, and the roadmap says the ban takes effect on 1 May 2026."),
                ("Can a landlord still refuse a tenant on benefits?",
                 "The guide says landlords keep the final say and can decide on affordability, but not on the basis that someone receives benefits or has children."),
                ("What is the fine for refusing tenants with children or on benefits?",
                 "The guide says councils can impose civil penalties of up to £7,000 for breaches, with multiple penalties for continued and repeat breaches."),
                ("What if my mortgage says no tenants on benefits?",
                 "The guide says such terms in mortgages and superior agreements are of no effect. Insurance contracts that began before the rules are exempt until they end or are renewed."),
                ("Does the ban apply in Wales and Scotland?",
                 "The guide says these protections are being introduced in England. We have not checked the position in Wales or Scotland.")],
        "sources": [(SRC_RRA_GUIDE, "Guide to the Renters' Rights Act (published 6 November 2025)"),
                    (SRC_RRA_ROADMAP, "Implementing the Renters' Rights Act 2025: our roadmap (published 13 November 2025)")],
    },
    {
        "path": "improvement-notice-landlord/",
        "short": "Improvement notices",
        "card": "For landlords: how councils rate hazards, Category 1 and 2, improvement notices, the 21 days to appeal, the 28 days before work, fines of up to £40,000 and council charges. With a date tool.",
        "title": "Improvement notice from the council: what a landlord must do (England)",
        "desc": "For landlords in England: what the government's landlord guide to the Housing Health and Safety Rating System says about hazards, Category 1 and 2, improvement notices, appeals within 21 days, offences, civil penalties of up to £40,000 and council charges. With a date tool.",
        "h1": "Improvement notices: what a landlord needs to know",
        "lead": "Councils in England inspect homes for hazards and can order a landlord to do work by serving an improvement notice. The government's landlord guide to the rating system, updated 16 September 2026, sets out how it works. This page sets out what it says, with a tool for the dates.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Hazards", "21, rated Category 1 (high) or Category 2"),
                  ("Category 1", "The council must take action"),
                  ("Appeal", "Within 21 days of an improvement notice"),
                  ("Civil penalty", "Up to £40,000 for offences from 1 May 2026")],
        "tool": """
<h2>Work out the dates</h2>
<div class="card">
<label for="inserved">The day the improvement notice was served</label>
<input type="date" id="inserved">
<button id="ingo" type="button">Show the dates</button>
</div>
<div id="inout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
function d(v){return new Date(v+'T00:00:00Z');}
function addD(x,n){var y=new Date(x.getTime());y.setUTCDate(y.getUTCDate()+n);return y;}
function nice(x){return x.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
$('ingo').addEventListener('click',function(){
  var v=$('inserved').value,out=$('inout');
  if(!v){out.innerHTML='<div class="result warn"><div class="big">Please enter the date.</div></div>';return;}
  var S=d(v);
  out.innerHTML='<div class="result"><div class="big">Appeal by about '+nice(addD(S,21))+'</div><ul>'+
   '<li>The guide says an appeal must be lodged within 21 days of an improvement notice being served, with the First-tier Tribunal.</li>'+
   '<li>It says the work must be required to start no sooner than 28 days after the notice is served: not before about <b>'+nice(addD(S,28))+'</b>. The notice itself gives the start and finish dates.</li>'+
   '<li>Our own count. Check the dates on the notice and the tribunal\\'s own rules.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>How councils rate hazards</h2>
<ul>
<li>The government's landlord guide says the Housing Health and Safety Rating System is the tool used to assess risks to health in a home. It says: "The number of hazards has been reduced from 29 to 21".</li>
<li>It says: "Scores of 1,000 or more will fall into the High Band which will apply to Category 1 hazards." Lower scores are Category 2.</li>
<li>It says: "landlords need to keep their homes free of Category 1 hazards".</li>
</ul>

<h2>What the council can do</h2>
<ul>
<li>The guide says: "For Category 1 hazards (high risk), the local council must take action." For Category 2 hazards it has a choice.</li>
<li>Its options include a hazard awareness notice (advice only), an improvement notice, a prohibition order, emergency action where there is an imminent risk of serious harm, and in some cases a demolition order.</li>
<li><b>Entry.</b> It says the Renters' Rights Act 2025 lets an occupier waive the usual 24 hours' notice of entry, and the council must then tell the owner that the property was entered, when and why.</li>
</ul>

<h2>Improvement notices</h2>
<ul>
<li><b>Dates.</b> The guide says: "Remedial action must be taken no sooner than 28 days after the notice has been served". The notice states when work must start and finish.</li>
<li><b>Appeals.</b> It says "an appeal must be lodged within 21 days of an improvement notice being served", to the First-tier Tribunal, and that an appeal suspends the notice until it is decided or withdrawn.</li>
<li><b>Not complying.</b> It says: "It is an offence not to comply with an improvement notice without reasonable excuse."</li>
<li><b>Fines.</b> It says prosecution can mean an unlimited fine, or a civil penalty "up to £40,000 for failure to comply with an improvement notice" for offences on or after 1 May 2026, and £30,000 for offences before then. It says the council first serves a notice of intent and allows 28 days for written representations.</li>
<li><b>Charges.</b> It says "the local council can charge a fee to recover costs reasonably incurred in taking enforcement action".</li>
<li>Failing to comply with an improvement notice is also one of the offences that can lead to a <a href="../rent-repayment-orders/">rent repayment order</a>.</li>
</ul>

<h2>Keeping clear of it</h2>
<ul>
<li>The guide says: "It is important that rented homes are well managed and that any repair and maintenance work is promptly addressed."</li>
<li>It reminds landlords of the yearly gas safety check, the electrical check at least every 5 years, smoke and carbon monoxide alarms, and the EPC rules. See <a href="../landlord-gas-and-electrical-safety/">gas and electrical safety</a>, <a href="../smoke-and-carbon-monoxide-alarms/">alarms</a> and <a href="../damp-and-mould-landlord-duties/">damp and mould</a>.</li>
<li>It says the council can ask for documents such as the tenancy agreement and safety certificates, and not producing them without reasonable excuse is an offence.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Reply to the council in writing straight away, and diary the appeal and start dates.</li>
<li>Keep dated photos, invoices and certificates for every job.</li>
<li>Tell the tenant in writing when you need access to do the work.</li>
</ul>

{shop.writing(SITE_ID, "../", "The guide says the council can ask for your tenancy agreement and safety certificates, and the notice sets dates you must meet. The pack's key dates tracker keeps those dates and certificate renewals for every tenancy.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How the 21 days are counted</b> to the day. Check the tribunal's own rules.</li>
<li><b>How much a council charges.</b> Each council sets its own fee.</li>
</ul>
""",
        "faq": [("How long does a landlord have to appeal an improvement notice?",
                 "The government's landlord guide says an appeal must be lodged within 21 days of the notice being served, with the First-tier Tribunal. An appeal suspends the notice until it is decided or withdrawn."),
                ("What is a Category 1 hazard?",
                 "The guide says a hazard scoring 1,000 or more is in the High Band, which applies to Category 1 hazards, and that the council must take action on them."),
                ("What is the fine for not complying with an improvement notice?",
                 "The guide says an unlimited fine on prosecution, or a civil penalty of up to £40,000 for offences on or after 1 May 2026 (£30,000 before)."),
                ("Can the council charge for an improvement notice?",
                 "Yes. The guide says the council can charge a fee to recover costs reasonably incurred in taking enforcement action."),
                ("How many hazards are in the rating system?",
                 "The guide says the number of hazards has been reduced from 29 to 21.")],
        "sources": [(SRC_HHSRS_LL, "Landlord and agent guide to the Housing Health and Safety Rating System (updated 16 September 2026)")],
    },
    {
        "path": "legionella-risk-assessment-landlord/",
        "short": "Legionella",
        "card": "For landlords: what HSE says about legionella: the duty to assess the risk, doing it yourself, no test certificate needed, simple controls, empty properties and what to tell tenants. With a quick check.",
        "title": "Legionella risk assessment for landlords: what HSE says",
        "desc": "For landlords: what the Health and Safety Executive says about legionella in rented homes: the legal duty, doing the risk assessment yourself, why no test certificate is needed, simple controls, empty properties, what to tell tenants and keeping a record. With a quick check.",
        "h1": "Legionella and landlords: what HSE says",
        "lead": "Landlords have to think about the risk of legionella in a rented home's water, but the job is usually simple. The Health and Safety Executive (HSE) sets out what it expects on its page for landlords. This page sets out what it says, with a quick check.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("The duty", "Assess and control the risk"),
                  ("Who", "Most landlords can do it themselves"),
                  ("Certificate", "Not required by health and safety law"),
                  ("Empty homes", "Run the taps at least once a week")],
        "tool": """
<h2>A quick check</h2>
<div class="card">
<p>Tick what is true of the home. Our own short list, drawn from HSE's page.</p>
<label><input type="checkbox" id="lg1"> Any cold water tank has a tight-fitting lid, or there is no tank</label>
<label><input type="checkbox" id="lg2"> There is no pipework that is no longer used</label>
<label><input type="checkbox" id="lg3"> Hot water is stored at 60°C, or there is no hot water cylinder</label>
<label><input type="checkbox" id="lg4"> The home has not stood empty, or the taps were run at least once a week</label>
<label><input type="checkbox" id="lg5"> The tenant has been told to clean showerheads and to report hot water that is not heating</label>
<button id="lggo" type="button">Show what to look at</button>
</div>
<div id="lgout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var tips={lg1:'HSE says to ensure cold water tanks, where fitted, have a tight-fitting lid.',
lg2:'HSE says to make sure any redundant pipework identified is removed.',
lg3:'HSE says to ensure water is stored at 60\\u00b0C in a hot water cylinder.',
lg4:'HSE says outlets should be used at least once a week while a home is empty, or a flushing regime or draining used. Flush the system before letting.',
lg5:'HSE says tenants should be advised to regularly clean and disinfect showerheads, not to adjust the cylinder temperature, and to tell the landlord if the hot water is not heating properly.'};
$('lggo').addEventListener('click',function(){
  var h=[];for(var k in tips){if(!$(k).checked)h.push(tips[k]);}
  $('lgout').innerHTML=h.length?'<div class="result warn"><div class="big">'+h.length+' thing'+(h.length>1?'s':'')+' to look at</div><ul><li>'+h.join('</li><li>')+'</li></ul><p>Our own list. It is not a full risk assessment.</p></div>':
   '<div class="result"><div class="big">Nothing on this list to look at</div><p>Our own list, not a full risk assessment. Review your assessment when anything changes.</p></div>';
  $('lgout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The duty</h2>
<ul>
<li>HSE's FAQs describe "The legal duty for landlords who provide residential accommodation to consider, assess and control the risks" of legionella. They say: "This requirement stems from the Control of Substances Hazardous to Health Regulations 1989".</li>
<li>HSE's FAQs say: "All water systems require an assessment of the risk". Its page for landlords says: "this does not require an in-depth, detailed assessment."</li>
<li>HSE's FAQs say: "Legionella can grow in water systems between 20°C and 45°C".</li>
</ul>

<h2>Doing it yourself</h2>
<ul>
<li>HSE says: "Most landlords can assess the risk themselves and do not need to be professionally trained or accredited."</li>
<li><b>No certificate.</b> HSE says: "Health and safety law does not require landlords to obtain or produce a 'legionella test certificate'." It says testing (sampling) is not usually required for domestic hot and cold water systems.</li>
<li><b>Reviewing it.</b> HSE says: "The law does not prescribe that the risk assessment be reviewed on an annual or biennial basis." It says: "It is important to review the assessment periodically in case anything changes."</li>
<li><b>Records.</b> HSE says: "Landlords are not necessarily required to record the findings of the assessment". It adds that "you may find it wise to keep a record of what has been done for your own purposes."</li>
</ul>

<h2>Simple controls</h2>
<ul>
<li>HSE's summary: "keep the hot water hot, cold water cold and keep it moving."</li>
<li>Its examples include flushing the system before letting the property, a tight-fitting lid on any cold water tank, storing water at 60°C in a hot water cylinder, and removing any redundant pipework.</li>
<li><b>Empty homes.</b> HSE says "outlets on hot and cold water systems should be used at least once a week" while a home is empty, or a flushing regime or draining should be used.</li>
</ul>

<h2>What to tell tenants</h2>
<ul>
<li>HSE says tenants should be told not to adjust the temperature setting of the hot water cylinder, and to tell the landlord if the hot water is not heating properly.</li>
<li>It says: "tenants should be advised to regularly clean and disinfect showerheads."</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Write down what you checked and when, even a few lines, and keep it with the gas and electrical certificates.</li>
<li>Look again after any change to the plumbing, a new boiler or a long empty spell.</li>
<li>Put the showerhead and hot water points in the tenant's welcome information.</li>
</ul>

{shop.writing(SITE_ID, "../", "HSE says to review the assessment when anything changes, and to flush the system before a new letting. The pack's key dates tracker keeps your safety check dates for every tenancy in one place.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A set form for the assessment.</b> HSE lists what it should cover but gives no form to fill in.</li>
<li><b>A fixed review date.</b> HSE says the law sets none.</li>
</ul>
""",
        "faq": [("Do landlords need a legionella risk assessment?",
                 "HSE says landlords who provide residential accommodation have a legal duty to consider, assess and control the risks of legionella, and that all water systems require an assessment of the risk."),
                ("Can a landlord do the legionella risk assessment themselves?",
                 "Yes. HSE says most landlords can assess the risk themselves and do not need to be professionally trained or accredited."),
                ("Is a legionella test certificate required?",
                 "No. HSE says health and safety law does not require landlords to obtain or produce a 'legionella test certificate', and testing is not usually required for domestic hot and cold water systems."),
                ("How often should a legionella risk assessment be reviewed?",
                 "HSE says the law does not set a yearly or two-yearly review, but it is important to review the assessment periodically in case anything changes."),
                ("What should I do if the property is empty?",
                 "HSE says outlets on hot and cold water systems should be used at least once a week, or a flushing regime or draining should be used.")],
        "sources": [(SRC_HSE_LEG, "HSE: Legionella and landlords' responsibilities (updated 30 September 2024)"),
                    (SRC_HSE_LEG_FAQ, "HSE: Legionnaires' disease, frequently asked questions")],
    },
    {
        "path": "fire-safety-rented-home-landlord/",
        "short": "Fire safety",
        "card": "For landlords: fire safety in a let home or a block of flats: smoke alarms, furniture, the Fire Safety Order for common parts, and the 2022 rules on fire doors and information for residents. With a building checker.",
        "title": "Fire safety for landlords: houses, flats and fire doors (England)",
        "desc": "For landlords in England: what GOV.UK says about fire safety in rented homes: smoke alarms, fire-safe furnishings, the Fire Safety Order for the common parts of flats, and the Fire Safety (England) Regulations 2022 on fire door checks and information for residents. With a building checker.",
        "h1": "Fire safety for landlords: what GOV.UK says",
        "lead": "The fire safety rules for a landlord depend on the building. A whole house let to one household is different from a flat in a block with shared stairs. This page sets out what the Home Office's leaflet and the government's fact sheets on the Fire Safety (England) Regulations 2022 say, with a checker for your building.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Smoke alarms", "At least one on every level used as living accommodation"),
                  ("Furnishings", "Must be fire resistant and meet safety regulations"),
                  ("Blocks of flats", "The Fire Safety Order covers the common parts"),
                  ("Over 11 metres", "Fire door checks: quarterly in common parts, yearly for flat doors")],
        "tool": """
<h2>Which rules fit your building?</h2>
<div class="card">
<label for="fsb">The building</label>
<select id="fsb">
<option value="house">A whole house or bungalow let to one household</option>
<option value="conv">A house split into flats with no shared hall or stairs</option>
<option value="low">A block or converted building with 2 or more flats and shared parts, 11 metres high or less</option>
<option value="mid">A block with flats and shared parts, with storeys over 11 metres</option>
<option value="high">A block at least 18 metres high or at least 7 storeys</option>
</select>
<button id="fsgo" type="button">Show the rules</button>
</div>
<div id="fsout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var all='Smoke alarms on every level used as living accommodation, and fire-safe furnishings, says the Home Office leaflet. See also the carbon monoxide alarm rules.';
var shared=['The fact sheet says the Fire Safety Order applies to the common parts of all multi-occupied residential buildings, and to flat entrance doors in buildings with two or more sets of domestic premises.','The responsible person must give residents fire safety instructions and information on the importance of fire doors.'];
var R={house:[all,'The 2022 Regulations are about buildings with two or more sets of domestic premises, so they do not cover a single house. If it is an HMO, see our HMO page.'],
conv:[all,'The fact sheet says the Regulations are not intended to capture maisonettes where two flats exist within a converted house and there are no common parts.'],
low:[all].concat(shared,['No set timetable for door checks below 11 metres, but the fact sheet says fire doors, including flat entrance doors, must be capable of providing adequate protection.']),
mid:[all].concat(shared,['Fire door checks: quarterly for all fire doors in the common parts, and yearly, on a best endeavour basis, for flat entrance doors, says the fact sheet.']),
high:[all].concat(shared,['The fire door checks for buildings over 11 metres apply.','The overview lists more duties for high-rise buildings, such as building plans, external wall information, monthly lift checks, an information box and wayfinding signs.'])};
$('fsgo').addEventListener('click',function(){
  var v=$('fsb').value,h=R[v];
  $('fsout').innerHTML='<div class="result"><ul><li>'+h.join('</li><li>')+'</li></ul><p>Our own short summary of the official pages. Who is the responsible person for the shared parts depends on who owns or controls the building.</p></div>';
  $('fsout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Every rented home</h2>
<ul>
<li>The Home Office's leaflet for people in shared or rented homes says: "Your landlord must ensure that the property has at least one smoke alarm on every level of your home used as living accommodation."</li>
<li>It says: "Your landlord must also ensure furnishings are fire resistant and meet safety regulations."</li>
<li>It says: "Gas appliances must be checked by a Gas Safe registered gas fitter every year." See <a href="../landlord-gas-and-electrical-safety/">gas and electrical safety</a> and <a href="../smoke-and-carbon-monoxide-alarms/">smoke and carbon monoxide alarms</a>, which has the carbon monoxide rules as they now stand.</li>
<li>It tells residents to keep all exits clear, even communal areas.</li>
</ul>

<h2>Flats and shared buildings</h2>
<ul>
<li>The government's fact sheet says: "The Fire Safety Order applies to all premises including workplaces and the common parts of all multi-occupied residential buildings."</li>
<li>It says the Fire Safety Act 2021 makes clear the Order covers the structure, external walls and common parts, including all flat entrance doors, in buildings with two or more sets of domestic premises.</li>
<li>The duties fall on the responsible person: "This is normally a building owner, or in residential properties, any other person in control of the premises."</li>
</ul>

<h2>The Fire Safety (England) Regulations 2022</h2>
<ul>
<li>The fact sheet says: "The regulations came into force on 23 January 2023."</li>
<li><b>Two or more flats.</b> In these buildings the responsible person must give residents fire safety instructions and information on the importance of fire doors. The fire doors fact sheet says residents get this when they move in "and then on an annual basis."</li>
<li><b>Over 11 metres.</b> The fire doors fact sheet says the responsible person must "undertake quarterly checks of all fire doors (including self-closing devices) in the common parts", and yearly checks of flat entrance doors on a best endeavour basis.</li>
<li><b>18 metres or 7 storeys.</b> The overview lists more duties for high-rise buildings, such as building plans, external wall information and monthly lift checks.</li>
<li><b>Converted houses.</b> The overview says the Regulations are not intended to capture maisonettes where two flats exist within a converted house and there are no common parts.</li>
<li>The fact sheets say they are not guidance. The government's own guidance on the Regulations has more detail.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Test the smoke alarms on the first day of every tenancy and write it down.</li>
<li>If you let a flat in a block, ask the freeholder or managing agent who the responsible person is and for the fire safety instructions.</li>
<li>Keep the furniture labels, and replace an item with none.</li>
</ul>

{shop.writing(SITE_ID, "../", "Fire safety sits with the gas, electrical and alarm checks you have to keep up with. The pack's key dates tracker keeps those dates for every tenancy in one place.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>The furniture rules in detail.</b> The leaflet does not list which items need a fire label, and the government's guidance on the furniture regulations, read on 2 December 2026, does not mention letting. Ask your council's trading standards team.</li>
<li><b>Fines.</b> None of the pages we read gives a penalty amount.</li>
<li><b>HMOs.</b> Larger shared houses have their own standards. See our <a href="../hmo-licence-landlords/">HMO licence</a> page.</li>
</ul>
""",
        "faq": [("How many smoke alarms must a landlord fit?",
                 "The Home Office leaflet says at least one smoke alarm on every level of the home used as living accommodation."),
                ("Does the Fire Safety Order apply to a block of flats?",
                 "Yes, to the common parts. The government's fact sheet says the Fire Safety Order applies to the common parts of all multi-occupied residential buildings, including flat entrance doors in buildings with two or more sets of domestic premises."),
                ("How often must fire doors be checked in a block of flats?",
                 "In buildings with storeys over 11 metres, the fact sheet says quarterly checks of fire doors in the common parts and yearly checks of flat entrance doors, on a best endeavour basis."),
                ("When did the Fire Safety (England) Regulations 2022 start?",
                 "The fact sheet says they came into force on 23 January 2023."),
                ("Must furniture in a rented home be fire safe?",
                 "Yes. The Home Office leaflet says a landlord must ensure furnishings are fire resistant and meet safety regulations.")],
        "sources": [(SRC_FIRE_LEAFLET, "Home Office: Fire safety in shared or rented accommodation (updated 25 May 2022)"),
                    (SRC_FSR_OVERVIEW, "Fire Safety (England) Regulations 2022: fact sheet overview (updated 24 July 2023)"),
                    (SRC_FSR_DOORS, "Fire Safety (England) Regulations 2022: fact sheet on fire doors (updated 24 July 2023)")],
    },
    {
        "path": "council-tax-rented-property/",
        "short": "Council tax",
        "card": "For landlords: council tax on a rented home: tenants who live there, empty homes between tenancies, the empty homes premium, furnished homes with no one living there, and student lets. With a checker.",
        "title": "Council tax on a rented home: empty periods, premiums and student lets",
        "desc": "For landlords in England: what GOV.UK says about council tax on a rented home: who usually pays, empty homes, the premium after a year (up to 4 times the bill after 10 years), furnished homes with no one living there (up to 2 times), student households and the 25% discount. With a checker.",
        "h1": "Council tax on a rented home: what GOV.UK says",
        "lead": "While tenants live in a home they usually pay the council tax. Between tenancies, or when a home stands empty, the bill can come to the landlord, and a long empty spell can cost extra. This page sets out what GOV.UK's council tax guide says, with a checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Who pays", "Usually the adults who live there"),
                  ("Empty a year", "Extra council tax can be charged"),
                  ("Empty 10 years", "Up to 4 times the normal bill"),
                  ("All students", "Do not have to pay")],
        "tool": """
<h2>Check an empty or furnished home</h2>
<div class="card">
<label for="ctkind">The home is</label>
<select id="ctkind"><option value="empty">Empty and unfurnished</option><option value="furn">Furnished, but no one lives there as their main home</option></select>
<label for="ctm">How many months has it been like this?</label>
<input type="number" id="ctm" min="0" max="600" inputmode="numeric">
<label><input type="checkbox" id="ctmkt"> It is being marketed for sale or to rent</label>
<button id="ctgo" type="button">Check</button>
</div>
<div id="ctout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('ctgo').addEventListener('click',function(){
  var k=$('ctkind').value,m=parseInt($('ctm').value,10),mk=$('ctmkt').checked,out=$('ctout'),h=[],big;
  if(!(m>=0)){out.innerHTML='<div class="result warn"><div class="big">Please enter the number of months.</div></div>';return;}
  if(k==='empty'){
    if(m<12){big='Normal council tax, unless a discount applies';h.push('GOV.UK says an empty home is usually charged, and your council can decide to give a discount: the amount is up to them.');}
    else{big=m>=120?'Up to 4 times the normal bill':'Extra council tax can be charged';h.push('GOV.UK says extra council tax can be charged once a home has been empty for at least one year, and up to 4 times the normal bill after at least 10 years.');
      if(mk)h.push('GOV.UK says a home being marketed for sale or to rent may not pay the premium for up to 12 months. Ask your council how it applies.');}
  }else{big='Up to 2 times the normal bill, if your council charges the premium';h.push('GOV.UK says your council decides whether the property is a second home and how much to charge, and you can be charged up to 2 times your normal council tax.');
    if(mk)h.push('GOV.UK says a second home being marketed for sale or to rent may not pay the premium for up to 12 months.');}
  h.push('Our own short reading of GOV.UK. Your council\\'s own rules and bill decide the amount.');
  out.innerHTML='<div class="result"><div class="big">'+big+'</div><ul><li>'+h.join('</li><li>')+'</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>While tenants live there</h2>
<ul>
<li>GOV.UK says: "You'll usually have to pay Council Tax if you're 18 or over." It says: "A full Council Tax bill is based on at least 2 adults living in a home."</li>
<li>It says there is 25% off if the person paying lives on their own, or everyone else in the home is disregarded, and 50% off if everyone in the household is disregarded.</li>
<li><b>Student lets.</b> It says: "Households where everyone's a full-time student do not have to pay Council Tax." The exemption has to be applied for.</li>
<li><b>Shared houses.</b> The GOV.UK pages we read do not say who pays in a house in multiple occupation. Ask your council.</li>
</ul>

<h2>When the home is empty</h2>
<ul>
<li>GOV.UK says an empty home is usually charged, and that "your council can decide to give you a discount - the amount is up to them."</li>
<li>It says: "You can be charged additional Council Tax if your home has been empty for at least one year."</li>
<li>It says: "You can be charged up to 4 times your normal Council Tax bill if your home has been empty for at least 10 years."</li>
<li><b>Up to 12 months without the extra charge</b>, it says, when the home is being marketed for sale or to rent, after a recent grant of probate, or while it is having major repairs or structural changes.</li>
<li><b>Repairs.</b> It says a home with major repair work or structural changes may get a discount, and a home that cannot be lived in may not be charged at all.</li>
</ul>

<h2>Furnished, but no one lives there</h2>
<ul>
<li>GOV.UK treats a furnished home where no one lives as their main home as a second home. It says: "You can also be charged up to 2 times your normal Council Tax."</li>
<li>It says: "Your local council will decide whether the property is a second home and how much Council Tax to charge you."</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Tell the council the day a tenancy ends and the day the next one starts, in writing.</li>
<li>Keep the adverts and agent emails that show the home is on the market.</li>
<li>Read your council's own page on premiums: it sets its own rules within the law.</li>
</ul>

{shop.writing(SITE_ID, "../", "Council tax turns on the days a tenancy starts and ends. The pack's key dates tracker keeps those dates for every tenancy in one place.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Houses in multiple occupation.</b> The pages we read do not say who pays.</li>
<li><b>Your council's own premium.</b> GOV.UK gives the most that can be charged, not what each council charges.</li>
</ul>
""",
        "faq": [("Does a landlord pay council tax when a rented home is empty?",
                 "GOV.UK says an empty home is usually charged, and the council can decide to give a discount. The pages do not say who is billed. Our own reading is that, with no one living there, the bill goes to the owner: ask your council."),
                ("When does the empty homes premium start?",
                 "GOV.UK says extra council tax can be charged once a home has been empty for at least one year, and up to 4 times the normal bill once it has been empty for at least 10 years."),
                ("Do students pay council tax in a rented house?",
                 "GOV.UK says households where everyone is a full-time student do not have to pay council tax. The exemption must be applied for."),
                ("Is there a premium on a furnished home with no one living there?",
                 "GOV.UK says you can be charged up to 2 times your normal council tax, and your council decides whether it is a second home and how much to charge."),
                ("Who pays council tax in a house in multiple occupation?",
                 "The GOV.UK pages we read do not say. Ask the council for the area.")],
        "sources": [(SRC_CT_WHO, "GOV.UK: How Council Tax works, who has to pay"),
                    (SRC_CT_EMPTY, "GOV.UK: How Council Tax works, second homes and empty properties"),
                    (SRC_CT_STUDENTS, "GOV.UK: How Council Tax works, discounts for full-time students")],
    },
    {
        "path": "landlord-access-to-property/",
        "short": "Entering the home",
        "card": "For landlords: entering the rented home to inspect or repair: at least 24 hours' notice, a reasonable time of day, emergencies, the tenant's right to live there undisturbed, and the repairs that are yours. With a notice time tool.",
        "title": "Entering a rented home: the 24 hours' notice a landlord must give",
        "desc": "For landlords in England: what GOV.UK says about entering the home you let to inspect it or do repairs: at least 24 hours' notice, a reasonable time of day, emergencies, the tenant's right to live there undisturbed, and the repairs a landlord is responsible for. With a notice time tool.",
        "h1": "Entering the home you let: what GOV.UK says",
        "lead": "A landlord has a right to go into the home to inspect it or do repairs, but only after giving notice. GOV.UK's guides for landlords and for tenants set out the rule. This page sets out what they say, with a tool for the earliest visiting time.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Notice", "At least 24 hours"),
                  ("When", "A reasonable time of day"),
                  ("Emergencies", "Immediate access may be possible"),
                  ("Tenant", "Has the right to live there undisturbed")],
        "tool": """
<h2>Earliest time to visit</h2>
<div class="card">
<label for="acd">The day the tenant gets your notice</label>
<input type="date" id="acd">
<label for="act">The time they get it</label>
<input type="time" id="act" value="10:00">
<button id="acgo" type="button">Show the earliest time</button>
</div>
<div id="acout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('acgo').addEventListener('click',function(){
  var d=$('acd').value,t=$('act').value||'10:00',out=$('acout');
  if(!d){out.innerHTML='<div class="result warn"><div class="big">Please enter the date.</div></div>';return;}
  var x=new Date(d+'T'+t+':00Z');x.setUTCDate(x.getUTCDate()+1);
  var s=x.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'})+' at '+x.toISOString().slice(11,16);
  out.innerHTML='<div class="result"><div class="big">Not before '+s+'</div><ul><li>GOV.UK says you must give your tenant at least 24 hours\\' notice, and visit at a reasonable time of day.</li><li>If 24 hours later falls late at night or early in the morning, pick a later, reasonable time.</li><li>Our own count. Count from when the tenant actually gets the notice.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The rule</h2>
<ul>
<li>GOV.UK's guide for landlords says: "You have a legal right to enter your property to inspect it or carry out repairs."</li>
<li>It says: "You must give your tenant at least 24 hours' notice, although immediate access may be possible in emergencies."</li>
<li>GOV.UK's guide for tenants says: "Your landlord has to give you at least 24 hours' notice and visit at a reasonable time of day, unless it's an emergency and they need immediate access."</li>
<li>Among a tenant's rights, it lists the right to "live in the property undisturbed".</li>
<li>It tells tenants: "You should give your landlord access to the property to inspect it or carry out repairs."</li>
</ul>

<h2>During repairs</h2>
<ul>
<li>GOV.UK says: "Your tenant has the right to stay in the property during the repairs."</li>
<li>Its guide for tenants says the landlord is always responsible for repairs to the structure and exterior, fire safety issues, basins, sinks, baths and other sanitary fittings including pipes and drains, heating and hot water, gas appliances, pipes, flues and ventilation, electrical wiring, and any damage caused by attempting repairs.</li>
<li>It says: "You should only carry out repairs if the tenancy agreement says you can." Tenants pay for damage they, their family or friends cause.</li>
<li>See our pages on <a href="../tenant-repair-request/">a tenant's repair request</a>, <a href="../damp-and-mould-landlord-duties/">damp and mould</a> and <a href="../improvement-notice-landlord/">improvement notices</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Give notice in writing, with the date, the time and the reason for the visit.</li>
<li>Offer another time if the one you chose does not suit the tenant.</li>
<li>Keep a note of each visit and what was done.</li>
</ul>

{shop.writing(SITE_ID, "../", "A written note of each visit and each repair helps if there is a dispute later. The pack's key dates tracker keeps safety check dates for every tenancy in one place.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>What counts as an emergency.</b> The pages give no list.</li>
<li><b>What to do if a tenant refuses access.</b> The pages we read do not say.</li>
<li><b>Changes under the Renters' Rights Act.</b> The pages we read do not mention any change to these rules.</li>
</ul>
""",
        "faq": [("How much notice must a landlord give before visiting?",
                 "GOV.UK says at least 24 hours' notice, at a reasonable time of day, unless it is an emergency and immediate access is needed."),
                ("Can a landlord enter without notice in an emergency?",
                 "GOV.UK says immediate access may be possible in emergencies. It does not list what counts as an emergency."),
                ("Does a tenant have to let the landlord in for repairs?",
                 "GOV.UK tells tenants they should give the landlord access to the property to inspect it or carry out repairs."),
                ("Can the tenant stay in the home during repairs?",
                 "Yes. GOV.UK says the tenant has the right to stay in the property during the repairs."),
                ("Which repairs are the landlord's?",
                 "GOV.UK lists the structure and exterior, fire safety issues, sanitary fittings, pipes and drains, heating and hot water, gas appliances, pipes, flues and ventilation, and electrical wiring.")],
        "sources": [(SRC_LL_REPAIRS, "GOV.UK: Renting out your property, making repairs"),
                    (SRC_PR_RIGHTS, "GOV.UK: Private renting, your rights and responsibilities"),
                    (SRC_PR_REPAIRS, "GOV.UK: Private renting, repairs")],
    },
    {
        "path": "illegal-eviction-and-harassment-landlord/",
        "short": "Harassment and illegal eviction",
        "card": "For landlords: what GOV.UK says counts as harassment and illegal eviction, the fine of up to £40,000, and the lawful way to end a tenancy. With a check before you act.",
        "title": "Harassment and illegal eviction: what a landlord must not do (England)",
        "desc": "For landlords in England: what GOV.UK says counts as harassment and illegal eviction (changing the locks, withholding keys, cutting off services, refusing repairs, evicting without a court order), the fine of up to £40,000, prison, and what tenants can do. With a check before you act.",
        "h1": "Harassment and illegal eviction: what GOV.UK says",
        "lead": "When a tenancy goes wrong, there is only one lawful way to get the home back: the right notice, then a court. GOV.UK lists what counts as harassment and illegal eviction, and both are crimes. This page sets out what it says, with a check before you act.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Illegal eviction", "A criminal offence that can lead to prison"),
                  ("Fine", "Up to £40,000"),
                  ("Locks", "Changing them is on GOV.UK's list"),
                  ("Only lawful way", "Notice, a court order and a court bailiff")],
        "tool": """
<h2>A check before you act</h2>
<div class="card">
<p>Are you thinking of doing any of these? Our own list, taken from GOV.UK's examples.</p>
<label><input type="checkbox" class="hx"> Changing the locks, or threatening to</label>
<label><input type="checkbox" class="hx"> Holding back keys</label>
<label><input type="checkbox" class="hx"> Stopping a service, such as the electricity</label>
<label><input type="checkbox" class="hx"> Putting off repairs that are yours to do</label>
<label><input type="checkbox" class="hx"> Removing the tenant or their things without a court order and a court bailiff</label>
<label><input type="checkbox" class="hx"> Opening or taking the tenant's post</label>
<button id="hxgo" type="button">Check</button>
</div>
<div id="hxout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('hxgo').addEventListener('click',function(){
  var n=document.querySelectorAll('.hx:checked').length,out=$('hxout');
  out.innerHTML=n?'<div class="result warn"><div class="big">Stop: '+(n>1?'these are':'this is')+' on GOV.UK\\'s list</div><ul><li>GOV.UK lists '+(n>1?'each of these':'this')+' as harassment or illegal eviction. It says you may be prosecuted or given a fine of up to \\u00a340,000.</li><li>The lawful way is the right notice, then a court order, then a court-appointed bailiff. See our <a href="../eviction-notice-checker/">notice checker</a>.</li></ul></div>':
   '<div class="result"><div class="big">None of these</div><ul><li>Keep to the right notice and the court process. GOV.UK says harassment can be anything you do or fail to do that makes your tenant feel unsafe or forces them to leave.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Harassment</h2>
<ul>
<li>GOV.UK's page for landlords says: "Harassment can be anything you do or fail to do that makes your tenant feel unsafe in the property or forces them to leave".</li>
<li>Its examples include stopping services, like electricity, withholding keys, refusing to carry out repairs that are the landlord's responsibility, antisocial behaviour by someone on the landlord's behalf, threats and physical violence, threatening to change the locks, opening or taking post, and stopping access to temperature control.</li>
</ul>

<h2>Illegal eviction</h2>
<p>GOV.UK's page for landlords lists these as illegal eviction:</p>
<ul>
<li>not giving your tenant the right legal notice to leave</li>
<li>evicting your tenant without a "warrant" or "writ for possession" from the court</li>
<li>using someone other than a court appointed bailiff to evict your tenant</li>
<li>changing the locks</li>
</ul>

<h2>The penalties</h2>
<ul>
<li>GOV.UK says: "Illegal eviction is a criminal offence that can lead to a prison sentence."</li>
<li>It says: "You may be prosecuted or given a fine of up to £40,000 if you harass or illegally evict your tenant."</li>
<li>It says the tenant might have the right to claim damages or seek a <a href="../rent-repayment-orders/">rent repayment order</a>.</li>
</ul>

<h2>What a tenant can do</h2>
<ul>
<li>GOV.UK's page for tenants tells them to contact the police if physical violence or threats are involved, and to talk to the local council, which can take legal action if there is enough evidence.</li>
<li>It says: "You may have the right to be let back into your home, claim compensation, or apply for a rent repayment order."</li>
</ul>

<h2>The lawful way</h2>
<ul>
<li>Give the right notice on the right form, for a reason the law allows. See our <a href="../eviction-notice-checker/">eviction notice checker</a> and <a href="../how-to-give-form-3a-notice/">how to give Form 3A</a>.</li>
<li>If the tenant does not leave, apply to court. Only a court-appointed bailiff can carry out the eviction.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Keep every message to the tenant in writing and polite, even when rent is owed.</li>
<li>Do repairs on time, whatever else is going on: refusing repairs is on GOV.UK's list.</li>
<li>Never ask a friend or relative to "have a word" with the tenant.</li>
</ul>

{shop.writing(SITE_ID, "../", "The lawful route starts with the right notice, given the right way and recorded. The pack has a checklist for before you give Form 3A and a record of how and when you gave it.", ["Checklist before you give Form 3A", "A record of how and when you gave a notice"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How long a prison sentence can be.</b> The pages we read do not say.</li>
<li><b>When the Renters' Rights Act changes to enforcement start.</b> The government's guide to the Act does not give the dates in the parts we read.</li>
</ul>
""",
        "faq": [("Can a landlord change the locks to evict a tenant?",
                 "No. GOV.UK lists changing the locks as illegal eviction. Only a court-appointed bailiff can evict, after a court order."),
                ("What is the fine for illegal eviction?",
                 "GOV.UK says you may be prosecuted or given a fine of up to £40,000 if you harass or illegally evict your tenant, and that illegal eviction can lead to a prison sentence."),
                ("Is refusing repairs harassment?",
                 "GOV.UK lists refusing to carry out repairs that are the landlord's responsibility as an example of harassment."),
                ("Can a landlord cut off the electricity?",
                 "No. GOV.UK lists stopping services, like electricity, as an example of harassment."),
                ("What can a tenant do about illegal eviction?",
                 "GOV.UK says to contact the police if there are threats or violence, and the council. The tenant may be able to be let back in, claim compensation or apply for a rent repayment order.")],
        "sources": [(SRC_LL_HARASS, "GOV.UK: Evicting tenants in England, harassment and illegal evictions"),
                    (SRC_TN_HARASS, "GOV.UK: Private renting for tenants, harassment and illegal evictions")],
    },
    {
        "path": "renting-a-room-to-a-lodger/",
        "short": "Lodgers",
        "card": "For people who let a room in their own home: lodger or tenant, the £7,500 Rent a Room Scheme, deposits, council tax, and how much notice to give a lodger. With a checker.",
        "title": "Notice to quit a lodger: how much notice, and the Rent a Room Scheme",
        "desc": "For people in England who let a room in their own home: what GOV.UK says about lodgers: excluded occupiers, 'reasonable notice', no court order, the Rent a Room Scheme (£7,500 tax-free, £3,750 if shared), deposits, council tax and right to rent checks. With a checker.",
        "h1": "Renting a room to a lodger: notice to quit and what GOV.UK says",
        "lead": "Letting a room in the home you live in works under different rules from letting a whole home. GOV.UK's guide for resident landlords sets them out: what kind of letting it is, how much notice to give, the tax-free Rent a Room Scheme and deposits. This page sets out what it says, with a checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Tax-free", "Up to £7,500 a year (£3,750 if shared)"),
                  ("Sharing a kitchen or bathroom", "Usually an excluded occupier"),
                  ("Notice", "Usually one rent period"),
                  ("Deposit", "No legal duty to protect it")],
        "tool": """
<h2>Check your letting</h2>
<div class="card">
<label for="lgshare">Does the lodger share a kitchen, bathroom or living room with you or your family?</label>
<select id="lgshare"><option value="yes">Yes</option><option value="no">No, they have their own</option></select>
<label for="lgper">How often they pay rent</label>
<select id="lgper"><option value="week">Every week</option><option value="month">Every month</option></select>
<label for="lgrent">Rent from the room for a year, before costs (£)</label>
<input type="number" id="lgrent" min="0" step="1" inputmode="numeric">
<label for="lgsh">Is the income shared with someone else (for example a partner who also lets)?</label>
<select id="lgsh"><option value="no">No</option><option value="yes">Yes</option></select>
<button id="lggo2" type="button">Check</button>
</div>
<div id="lgout2" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('lggo2').addEventListener('click',function(){
  var sh=$('lgshare').value,per=$('lgper').value,r=parseFloat($('lgrent').value),cap=$('lgsh').value==='yes'?3750:7500,h=[];
  if(sh==='yes'){h.push('<b>Likely an excluded occupier.</b> GOV.UK says you only need to give \\'reasonable notice\\', usually the length of the rent period: <b>one '+(per==='week'?'week':'month')+'</b> here. It need not be in writing, and you will not have to go to court.');}
  else{h.push('<b>Likely an occupier with basic protection.</b> GOV.UK says you must serve a written notice to quit, often at least 4 weeks, and need a court order to evict them.');}
  if(r>=0){h.push(r<=cap?'<b>Within the Rent a Room threshold of \\u00a3'+cap.toLocaleString('en-GB')+'.</b> GOV.UK says the tax exemption is automatic if you earn less than your threshold.':'<b>Above the Rent a Room threshold of \\u00a3'+cap.toLocaleString('en-GB')+'.</b> GOV.UK says you must complete a tax return, and can then opt into the scheme or record income and expenses instead.');}
  h.push('Our own short reading of GOV.UK\\'s guide. It is not tax advice.');
  $('lgout2').innerHTML='<div class="result"><ul><li>'+h.join('</li><li>')+'</li></ul></div>';
  $('lgout2').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Lodger or tenant?</h2>
<ul>
<li>GOV.UK says: "You're a resident landlord if you let out part of a property which is your only or main home."</li>
<li>It says your lodger is likely to be an excluded occupier if they live in your home and you or a member of your family share a kitchen, bathroom or living room with them.</li>
<li>If they do not share any living space with you or your family, it says they are likely to be an occupier with basic protection.</li>
<li>It says: "If you do not agree the length of a let, it will automatically become a periodic let."</li>
</ul>

<h2>The Rent a Room Scheme</h2>
<ul>
<li>GOV.UK says the scheme "lets you earn up to a threshold of £7,500 per year tax-free from letting out furnished accommodation in your home."</li>
<li>It says: "The threshold is halved to £3,750 if you share the income with someone else."</li>
<li>It says: "The tax exemption is automatic if you earn less than your threshold." Above it, "You must complete a tax return", and you can then opt in or record your income and expenses instead.</li>
<li>It says: "You cannot use the scheme for homes converted into separate flats."</li>
</ul>

<h2>Deposits, council tax and checks</h2>
<ul>
<li>GOV.UK says: "Resident landlords are not legally required to protect tenants' deposit with one of the government-approved schemes."</li>
<li>It says: "You will be responsible for Council Tax and can include part of the cost in the rent you charge." It says you must tell your council if having a lodger means you are no longer entitled to a single person discount.</li>
<li><b>Right to rent.</b> GOV.UK's page on right to rent checks says you must check that a tenant or lodger can legally rent. See our <a href="../right-to-rent-checks/">right to rent checks</a> page.</li>
</ul>

<h2>Ending the letting</h2>
<ul>
<li><b>Excluded occupiers.</b> GOV.UK says you only need to give them 'reasonable notice' to quit: "Usually this means the length of the rental payment period". It says: "The notice does not have to be in writing."</li>
<li>It says you can then change the locks on your lodger's rooms, even if they have left their belongings there, and: "You must give their belongings back to them."</li>
<li><b>Basic protection.</b> It says you must serve a written 'notice to quit', often at least 4 weeks, and "you'll need to get a court order to evict them."</li>
<li><b>If the lodger wants to go,</b> it says they can end the letting by giving you notice, usually at least 4 weeks for weekly rent or one month for monthly rent.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Agree the rent, the notice and the house rules in writing before the lodger moves in, even though it is not required.</li>
<li>Give notice in writing anyway, with the date, so there is no doubt.</li>
<li>Keep a simple record of rent paid.</li>
</ul>

{shop.writing(SITE_ID, "../", "A lodger is a small letting, but the dates still matter: when rent is due, when notice was given. The pack's key dates tracker keeps them in one place.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Mortgage lenders and insurers.</b> GOV.UK's lodger guide does not mention them. Check your own mortgage and insurance terms.</li>
<li><b>The Renters' Rights Act.</b> The guide does not mention it. Lodgers who share your home were not covered by the old assured tenancy rules either.</li>
</ul>
""",
        "faq": [("How much notice do I give a lodger?",
                 "GOV.UK says a lodger who shares your kitchen, bathroom or living room is likely an excluded occupier, and you only need to give reasonable notice: usually the length of the rent period, such as one week for weekly rent."),
                ("Do I need a court order to evict a lodger?",
                 "Not usually. GOV.UK says you will not have to go to court to evict an excluded occupier. You do need one for an occupier with basic protection."),
                ("How much can I earn tax-free from a lodger?",
                 "GOV.UK says the Rent a Room Scheme lets you earn up to £7,500 a year tax-free from letting furnished accommodation in your home, or £3,750 if you share the income."),
                ("Do I have to protect a lodger's deposit?",
                 "No. GOV.UK says resident landlords are not legally required to protect a deposit with a government-approved scheme."),
                ("Do I need to do a right to rent check on a lodger?",
                 "Yes. GOV.UK says you must check that a tenant or lodger can legally rent your property in England.")],
        "sources": [(SRC_ROOM, "GOV.UK: Rent a room in your home, becoming a resident landlord"),
                    (SRC_ROOM_SCHEME, "GOV.UK: The Rent a Room Scheme"),
                    (SRC_ROOM_TYPE, "GOV.UK: Your lodger's tenancy type"),
                    (SRC_ROOM_TAX, "GOV.UK: Rent, bills and tax"),
                    (SRC_ROOM_END, "GOV.UK: Ending a letting")],
    },
    {
        "path": "guarantors-for-tenants/",
        "short": "Guarantors",
        "card": "Can you ask a tenant for a guarantor? What you cannot make them pay for, and what to do about a guarantee signed before 1 May 2026. With a check.",
        "title": "Guarantors for tenants: what landlords can ask for after 1 May 2026",
        "desc": "For private landlords in England: what GOV.UK's guidance on tenancy fees says about guarantors: you can ask for a suitable rent guarantor, you cannot require a loan, insurance or a paid guarantor service, and guarantee agreements made before 1 May 2026 may need reviewing. With a check.",
        "h1": "Guarantors: what a landlord can ask for",
        "lead": "Many landlords ask for a guarantor, someone who agrees to pay the rent if the tenant does not. The government's guidance on the fees you can charge sets out what is allowed since the Renters' Rights Act reforms began on 1 May 2026, and warns that older guarantee agreements may be affected. This page sets out what it says, with a check.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Asking for a guarantor", "Allowed, as a condition of the tenancy"),
                  ("Requiring a paid guarantor service", "Not allowed: the tenant's choice"),
                  ("Agreements before 1 May 2026", "May be affected: review them"),
                  ("Changes", "Get the guarantor's consent")],
        "tool": """
<h2>Check your guarantor arrangement</h2>
<div class="card">
<label for="grdate">When was the guarantee agreement signed?</label>
<select id="grdate"><option value="new">On or after 1 May 2026</option><option value="old">Before 1 May 2026</option><option value="none">Not signed yet</option></select>
<label for="grreq">Are you requiring the tenant to pay for something to get a guarantor (a guarantor company, a loan or insurance)?</label>
<select id="grreq"><option value="no">No</option><option value="yes">Yes</option></select>
<button id="grgo" type="button">Check</button>
</div>
<div id="grout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('grgo').addEventListener('click',function(){
  var d=$('grdate').value,r=$('grreq').value,h=[];
  h.push('<b>Asking for a guarantor is allowed.</b> GOV.UK says you can ask a tenant to provide a suitable rent guarantor as a condition of granting the tenancy.');
  if(r==='yes'){h.push('<b>Requiring them to pay for one is not.</b> GOV.UK says it is a prohibited payment if you require your tenant to take out a loan, pay for insurance or start a contract for a service. A tenant can choose a professional guarantor service themselves.');}
  if(d==='old'){h.push('<b>Signed before 1 May 2026.</b> GOV.UK says the terms could be affected by the reforms. It says landlords should review the agreement and get the guarantor\\'s consent to any changes, and seek independent legal advice if unclear.');}
  h.push('Our own short reading of GOV.UK\\'s guidance. It is not legal advice.');
  $('grout').innerHTML='<div class="result"><ul><li>'+h.join('</li><li>')+'</li></ul></div>';
  $('grout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Can you ask for a guarantor?</h2>
<ul>
<li>GOV.UK says: "You can ask a tenant to provide a suitable rent guarantor as a condition of granting the tenancy," and "in these circumstances, a tenant could choose to contract a professional guarantor service."</li>
</ul>

<h2>What you cannot require</h2>
<ul>
<li>GOV.UK says: "It is also a prohibited payment if you require your tenant to take out a loan," or to "pay for insurance or start a contract for a service."</li>
<li>It says: "A tenant can use a loan, insurance or contract if they choose to."</li>
<li>So a paid guarantor service can be the tenant's choice, but not your condition. Other limits apply too: see <a href="../rent-in-advance-rules/">rent in advance and deposits</a> and <a href="../holding-deposit-rules/">holding deposits</a>.</li>
</ul>

<h2>Guarantee agreements signed before 1 May 2026</h2>
<ul>
<li>GOV.UK says: "If you have a guarantor agreement in place that was entered into before 1 May 2026," then "the terms of that agreement could be affected by the tenancy reforms included in the Renters Rights Act."</li>
<li>It says: "Landlords should therefore review any existing guarantor agreements in place and obtain the consent" of the guarantor "to any variations to the agreement that may be required."</li>
<li>It says: "Landlords and letting agents should seek independent legal advice if they are unclear" whether a guarantor agreement is affected.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Keep a copy of each guarantee with the tenancy papers, with the date it was signed.</li>
<li>If you change a guarantee, put the change in writing and keep the guarantor's signed consent.</li>
<li>Tell the guarantor early if rent starts to fall behind.</li>
</ul>

{shop.writing(SITE_ID, "../", "Before move-in, the money you can and cannot take is set out in one place in the pack, and the key dates tracker keeps each tenancy's dates together.", ["Money before move-in: what you can and cannot take", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How much a guarantor can be asked to cover.</b> The guidance we read sets no limit.</li>
<li><b>Guarantors and rolling tenancies.</b> It does not say how a guarantee works now that tenancies roll on with no fixed end.</li>
<li><b>Which older terms are affected.</b> It does not list them. It points to independent legal advice.</li>
</ul>
""",
        "faq": [("Can a landlord ask for a guarantor?",
                 "Yes. GOV.UK says you can ask a tenant to provide a suitable rent guarantor as a condition of granting the tenancy."),
                ("Can a landlord make a tenant use a guarantor company?",
                 "No. GOV.UK says it is a prohibited payment if you require your tenant to take out a loan, pay for insurance or start a contract for a service. A tenant can choose a professional guarantor service themselves."),
                ("Is a guarantee signed before 1 May 2026 still valid?",
                 "GOV.UK says its terms could be affected by the Renters' Rights Act reforms. It says landlords should review existing guarantor agreements, get the guarantor's consent to any changes, and seek independent legal advice if unclear."),
                ("Is there a limit on what a guarantor can be asked to pay?",
                 "The government guidance we read on tenancy fees sets no limit on what a guarantor can be asked to cover.")],
        "sources": [(SRC_FEES, "GOV.UK: Fees you can charge as part of a tenancy")],
    },
    {
        "path": "fees-landlords-can-charge/",
        "short": "Fees",
        "card": "The payments a landlord may ask for, the late rent fee (2 weeks overdue, 3% above base rate), lost keys, the £50 change fee, and the penalties for a banned fee. With a late fee calculator.",
        "title": "Fees landlords can charge: permitted payments and the late rent fee",
        "desc": "For landlords in England: what GOV.UK's guidance on tenancy fees allows: rent, deposits, a holding deposit, £50 for a change the tenant asks for, utilities, default fees for late rent (overdue at least 2 weeks, up to 3% above the Bank of England base rate) and lost keys, and the £5,000 and £30,000 penalties. With a calculator.",
        "h1": "Fees landlords can charge: what GOV.UK allows",
        "lead": "A landlord can only ask a tenant for the payments on a short list. Anything else is a prohibited payment, with fines of up to £5,000 for a first breach. GOV.UK's guidance on the fees you can charge sets out the list, the late rent fee and the rules on lost keys. This page sets out what it says, with a late fee calculator.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Late rent fee", "Only after 2 weeks overdue, up to 3% above base rate"),
                  ("Change to the tenancy", "Up to £50, when the tenant asks"),
                  ("Lost keys", "Reasonable costs, with written evidence"),
                  ("Penalty", "Up to £5,000, then up to £30,000")],
        "tool": """
<h2>Late rent fee: the most you can charge</h2>
<div class="card">
<label for="lfamt">Rent overdue (£)</label>
<input type="number" id="lfamt" min="0" step="0.01" inputmode="decimal">
<label for="lfdays">Days overdue</label>
<input type="number" id="lfdays" min="0" step="1" inputmode="numeric">
<label for="lfbase">Bank of England base rate on the day (%)</label>
<input type="number" id="lfbase" min="0" step="0.01" inputmode="decimal">
<button id="lfgo" type="button">Work it out</button>
</div>
<div id="lfout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('lfgo').addEventListener('click',function(){
  var a=parseFloat($('lfamt').value),d=parseInt($('lfdays').value,10),b=parseFloat($('lfbase').value),o=$('lfout');
  if(!(a>0)||!(d>=0)||!(b>=0)){o.innerHTML='<div class="result warn"><div class="big">Please fill in all three boxes.</div></div>';return;}
  if(d<14){o.innerHTML='<div class="result warn"><div class="big">No fee yet</div><p>GOV.UK says rent must be overdue by at least 2 weeks before you can charge a fee.</p></div>';return;}
  var r=b+3,f=a*r/100*d/365;
  o.innerHTML='<div class="result"><div class="big">About \\u00a3'+f.toFixed(2)+' at most</div><p>'+r.toFixed(2)+'% a year on \\u00a3'+a.toFixed(2)+' for '+d+' days. GOV.UK says the maximum fee rate is 3 per cent above the base rate, charged only on the amount overdue, and only if the fee is in the tenancy agreement.</p><p>Our own sum, worked out as a yearly rate by the day. It is not legal advice.</p></div>';
  o.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Which tenancies</h2>
<ul>
<li>GOV.UK says: "It applies in England only." It covers assured periodic tenancies, student accommodation and licences to occupy, such as a lodger in your home.</li>
<li>It does not cover social housing assured tenancies, shared ownership leases, short-term holiday lets, excluded licences or homes with an annual rent of more than £100,000.</li>
</ul>

<h2>The payments you can ask for</h2>
<ul>
<li>GOV.UK lists: "the rent if you and the tenant have signed the tenancy agreement"; "a refundable tenancy deposit"; "a refundable holding deposit to reserve a property"; "a payment to change the tenancy when requested by the tenant"; "a payment when the tenant does not give the correct amount of notice"; "a payment towards utility bills, communication services and council tax"; "a fee for late payment of rent"; "a fee for replacing a key or security device"; and "a payment of damages for breach of contract".</li>
<li>It says: "You cannot charge your tenant any payment that is not on this list."</li>
<li><b>Changing the tenancy.</b> GOV.UK says "you can charge up to £50 for the work involved in updating the agreement."</li>
<li><b>Deposits and rent in advance.</b> See <a href="../rent-in-advance-rules/">rent in advance and deposits</a> and <a href="../holding-deposit-rules/">holding deposits</a>.</li>
<li><b>Council tax.</b> It says: "You cannot require a tenant to pay a separate, additional payment for council tax to you directly." See <a href="../council-tax-rented-property/">council tax on a rented home</a>.</li>
</ul>

<h2>Default fees: late rent and lost keys</h2>
<ul>
<li>GOV.UK says: "You can charge the tenant a default fee if this is included in the tenancy agreement." It says you should make the tenant aware of these fees before they sign.</li>
<li><b>Late rent.</b> It says: "Rent must be overdue by at least 2 weeks before you can charge a fee." It says: "The maximum fee rate is 3 per cent above the Bank of England's base rate." and "You can only charge a fee on the amount that is overdue."</li>
<li><b>Lost keys.</b> It says: "You must provide evidence in writing to the tenant to show the costs you have incurred are reasonable."</li>
<li>It says: "You should apply default fees on a case by case basis."</li>
</ul>

<h2>What you cannot charge</h2>
<ul>
<li>GOV.UK says it is a prohibited payment if you require your tenant to take out a loan, pay for insurance or start a contract for a service. Its examples include a professional guarantor service, a deposit replacement product and an inventory service. See <a href="../guarantors-for-tenants/">guarantors</a>.</li>
<li>It says: "You cannot routinely require a tenant to pay a fee for cleaning." Cleaning costs can only be claimed from the deposit or as damages, supported by evidence.</li>
<li>It gives examples of fixed charges likely to be unfair, such as a "£25 fixed penalty charge for any letters, emails or phone calls used to chase rent arrears that are 7 days or more overdue" and "a fixed £50 charge for a missed appointment with a contractor."</li>
</ul>

<h2>If a banned fee is taken</h2>
<ul>
<li>GOV.UK says the tenant can report you if you do not return the fee, and: "Your tenant can also apply to the First-tier Tribunal who can order you to return the fee."</li>
<li>It says: "For the first occasion the maximum penalty is up to £5,000." For a further breach within 5 years it says a penalty of up to £30,000 or prosecution.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Put any default fees in the tenancy agreement and point them out before signing.</li>
<li>Keep the receipt for any key you replace.</li>
<li>Write down the date rent fell due and the date it was paid, so the 2 weeks can be shown.</li>
</ul>

{shop.writing(SITE_ID, "../", "Charging a late fee means knowing exactly what is overdue and since when. The pack's arrears log keeps that record, and the money before move-in sheet lists what you can and cannot take.", ["Arrears log in Excel that works out the 3 months' rent test for you", "Money before move-in: what you can and cannot take"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Today's base rate.</b> The guidance does not give it. Use the Bank of England's rate on the day.</li>
<li><b>How the fee is worked out by the day.</b> It gives the yearly rate only. Our calculator spreads it by the day: that is our own reading.</li>
<li><b>A time limit for returning a banned fee.</b> The guidance we read does not give one.</li>
</ul>
""",
        "faq": [("Can a landlord charge a late rent fee?",
                 "Yes, if it is in the tenancy agreement. GOV.UK says rent must be overdue by at least 2 weeks, and the maximum fee rate is 3 per cent above the Bank of England's base rate, charged only on the amount overdue."),
                ("Can a landlord charge for a lost key?",
                 "Yes, if the fee is in the tenancy agreement. GOV.UK says you must give the tenant evidence in writing that the costs you incurred are reasonable."),
                ("How much can a landlord charge to change a tenancy?",
                 "GOV.UK says up to £50 for the work involved in updating the agreement, when the tenant asks for the change."),
                ("Can a landlord charge for cleaning?",
                 "GOV.UK says you cannot routinely require a tenant to pay a fee for cleaning. Costs can be claimed from the deposit or as damages, with evidence."),
                ("What is the fine for charging a banned fee?",
                 "GOV.UK says up to £5,000 for a first breach, and up to £30,000 or prosecution for a further breach within 5 years.")],
        "sources": [(SRC_FEES, "GOV.UK: Fees you can charge as part of a tenancy")],
    },
    {
        "path": "selective-licensing-landlords/",
        "short": "Selective licensing",
        "card": "Some councils make every privately rented home in an area need a licence, not just HMOs. What selective licensing is, the grounds, the 5-year limit and what to check. With a checker.",
        "title": "Selective licensing: when a council says your rented home needs a licence",
        "desc": "For landlords in England: what the government's guide on selective licensing says: councils can require all privately rented homes in an area to be licensed, the six grounds, schemes of up to 5 years, at least 10 weeks' consultation, and no need for government sign-off since 23 December 2024. With a checker.",
        "h1": "Selective licensing: does your rented home need a licence?",
        "lead": "Even a home that is not an HMO can need a licence. Under selective licensing a council can require every privately rented home in part or all of its area to be licensed. Since 23 December 2024 councils no longer need the government's approval for a scheme of any size. This page sets out what the government's guide says, with a checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Covers", "Privately rented homes in the council's chosen area"),
                  ("Scheme length", "Up to 5 years"),
                  ("Consultation", "At least 10 weeks"),
                  ("Government sign-off", "Not needed since 23 December 2024")],
        "tool": """
<h2>Check what licence you might need</h2>
<div class="card">
<label for="slhmo">Do 3 or more people from more than one household share the home's kitchen or bathroom?</label>
<select id="slhmo"><option value="no">No</option><option value="yes">Yes</option></select>
<label for="slarea">Does your council run a selective licensing scheme where the home is?</label>
<select id="slarea"><option value="dk">I don't know</option><option value="yes">Yes</option><option value="no">No, I have checked</option></select>
<button id="slgo" type="button">Check</button>
</div>
<div id="slout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('slgo').addEventListener('click',function(){
  var hmo=$('slhmo').value,a=$('slarea').value,h=[];
  if(hmo==='yes')h.push('<b>It may be an HMO.</b> The guide says selective licensing does not apply where the home is an HMO that must be licensed under Part 2 of the Act. See our <a href="../hmo-licence-landlords/">HMO licence</a> page.');
  if(a==='yes')h.push('<b>The home is likely to need a licence</b> from the council, unless an exemption applies. Apply before you let it, and keep to the licence conditions.');
  else if(a==='dk')h.push('<b>Check with your council first.</b> Look on its website for \\u2018selective licensing\\u2019 or \\u2018property licensing\\u2019, and the map of the area it covers.');
  else h.push('<b>No scheme now.</b> Check again from time to time: a council must consult for at least 10 weeks before a scheme, so watch for consultations.');
  h.push('Our own short reading of the government\\'s guide. It is not legal advice.');
  $('slout').innerHTML='<div class="result"><ul><li>'+h.join('</li><li>')+'</li></ul></div>';
  $('slout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What selective licensing is</h2>
<ul>
<li>The government's guide says: "Under section 80 of the Act a local housing authority can designate the whole or any part or parts of its area as subject to selective licensing."</li>
<li>It says: "Where a selective licensing designation is made, it applies to privately rented housing in the area." This is subject to exemptions in a 2006 order, and does not apply where the home is an HMO that must be licensed under Part 2 of the Act.</li>
<li>It says: "A designation may be made for up to 5 years."</li>
</ul>

<h2>Why a council can bring in a scheme</h2>
<ul>
<li>The guide lists six grounds: low housing demand, "a significant and persistent problem caused by anti-social behaviour", "poor housing conditions", "high levels of migration", "high level of deprivation" and "high levels of crime".</li>
<li>For the last four, it says the area must have a high proportion of private rented homes: "if it is more than 19%, the area can be considered as having a high proportion of privately rented properties."</li>
</ul>

<h2>How a scheme starts</h2>
<ul>
<li>The guide says: "the local housing authority must consult on the proposed scheme for a period of at least 10 weeks."</li>
<li>It says that, with effect from 23 December 2024, councils "are no longer required to obtain confirmation from the Secretary of State" "before implementing a selective licensing scheme of any size."</li>
<li>It says a scheme cannot come into force until 3 months after it is made.</li>
<li>It says the consultation should "set out the proposed fee structure and level of fees the authority is minded to charge (if any)."</li>
</ul>

<h2>Licence conditions</h2>
<ul>
<li>The guide speaks of "imposing conditions relating to the management of properties". Each council sets its own conditions, so read the ones on your licence.</li>
<li><b>If you let without one.</b> Managing an unlicensed house is one of the offences for which a tenant can apply for a <a href="../rent-repayment-orders/">rent repayment order</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Search your council's website for "selective licensing" before you let a home, and again each year.</li>
<li>Answer council consultations: they last at least 10 weeks.</li>
<li>Keep the licence, its end date and its conditions with your safety certificates.</li>
</ul>

{shop.writing(SITE_ID, "../", "A licence has an end date and conditions to keep up. The pack's key dates tracker holds the licence date beside every certificate date.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Which areas have schemes.</b> The guide is for councils. Each council publishes its own scheme and map.</li>
<li><b>The exemptions in full.</b> The guide points to the 2006 order and does not list them.</li>
<li><b>How long a licence lasts, or the penalties.</b> The guide we read does not set them out.</li>
</ul>
""",
        "faq": [("What is selective licensing?",
                 "The government's guide says a council can designate all or part of its area for selective licensing, and the designation then applies to privately rented housing in that area, subject to exemptions."),
                ("How long does a selective licensing scheme last?",
                 "The guide says a designation may be made for up to 5 years."),
                ("Does a council need government approval for a scheme?",
                 "Not since 23 December 2024. The guide says councils in England no longer need confirmation from the Secretary of State before implementing a scheme of any size."),
                ("Do HMOs need a selective licence too?",
                 "The guide says selective licensing does not apply where the property is an HMO required to be licensed under Part 2 of the Act. That HMO needs an HMO licence instead."),
                ("How do I find out if my area has a scheme?",
                 "Check your council's website. The government's guide is written for councils, and each council publishes its own scheme.")],
        "sources": [(SRC_SEL_LIC, "GOV.UK: Selective licensing in the private rented sector, a guide for local authorities")],
    },
    {
        "path": "landlord-fines-and-banning-orders/",
        "short": "Fines and bans",
        "card": "What councils can fine a landlord since 1 May 2026: up to £7,000 for breaches, up to £40,000 for offences, the starting points for each, banning orders and the rogue landlord database. With a lookup.",
        "title": "Landlord fines and banning orders: the civil penalty amounts since 1 May 2026",
        "desc": "For landlords in England: what the government's guidance says about civil penalties under the Renters' Rights Act 2025 (up to £7,000 for breaches, up to £40,000 for offences, with a starting point for each), appeals within 28 days, banning orders of at least 12 months and the rogue landlord database. With a lookup.",
        "h1": "Landlord fines and banning orders: what the guidance says",
        "lead": "Since 1 May 2026 councils in England can fine a landlord up to £7,000 for a breach of the new rules and up to £40,000 for an offence, as an alternative to prosecution. The government's guidance gives councils a starting amount for each. The worst landlords can be banned from letting altogether. This page sets out what the guidance says, with a lookup.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Breaches", "Up to £7,000"),
                  ("Offences", "Up to £40,000, or prosecution"),
                  ("Appeal", "To the tribunal within 28 days"),
                  ("Banning order", "At least 12 months")],
        "tool": """
<h2>Look up a starting amount</h2>
<div class="card">
<label for="cpsel">What the council says happened</label>
<select id="cpsel">
<option value="35000|o">Illegal eviction or harassment</option>
<option value="30000|o">Using a possession ground knowing you could not get possession</option>
<option value="25000|o">Reletting or remarketing within the 12-month no-let period</option>
<option value="25000|o">Not complying with an improvement notice</option>
<option value="17000|o">An HMO that needs a licence but has none</option>
<option value="6000|b">Using a possession ground without reasonably believing you could get possession</option>
<option value="6000|b">Turning away people with children or on benefits</option>
<option value="4000|b">Not giving the written statement of terms within 28 days</option>
<option value="4000|b">Trying to let for a fixed term</option>
<option value="4000|b">Inviting or accepting more than the advertised rent</option>
<option value="3000|b">No rent stated in a written advert</option>
</select>
<button id="cpgo" type="button">Look up</button>
</div>
<div id="cpout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('cpgo').addEventListener('click',function(){
  var v=$('cpsel').value.split('|'),n=+v[0],off=v[1]==='o';
  $('cpout').innerHTML='<div class="result"><div class="big">Starting point \\u00a3'+n.toLocaleString('en-GB')+'</div><p>'+(off?'An offence: the council can prosecute or impose a civil penalty of up to \\u00a340,000.':'A breach: the council can impose a civil penalty of up to \\u00a37,000.')+' The guidance says councils then adjust the amount for aggravating and mitigating factors, the landlord\\'s means and the total.</p><p>From the starting points in the government\\'s guidance for councils. Our own short summary, not legal advice.</p></div>';
  $('cpout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The two bands</h2>
<ul>
<li>The government's guidance says: "The maximum civil penalty is £7,000 for breaches and £40,000 for offences."</li>
<li>It says: "Civil penalties are available as an alternative to criminal prosecution for offences." and "The legislation does not permit local authorities to impose a civil penalty and prosecute for the same offence."</li>
<li>It says the Renters' Rights Act provisions it covers came into force on 1 May 2026, and: "This guidance applies to breaches and offences committed on or after this date."</li>
</ul>

<h2>Starting points</h2>
<div class="tablewrap"><table>
<tr><th>What happened</th><th>Starting point</th></tr>
<tr><td>Illegal eviction or harassment</td><td>£35,000</td></tr>
<tr><td>Breach of a banning order</td><td>£35,000</td></tr>
<tr><td>Using a possession ground knowing you could not get possession</td><td>£30,000</td></tr>
<tr><td>Reletting or remarketing within the 12-month no-let period</td><td>£25,000</td></tr>
<tr><td>Not complying with an improvement notice</td><td>£25,000</td></tr>
<tr><td>Not complying with an overcrowding notice</td><td>£20,000</td></tr>
<tr><td>An HMO that needs a licence but has none</td><td>£17,000</td></tr>
<tr><td>Using a possession ground without reasonably believing you could get possession</td><td>£6,000</td></tr>
<tr><td>Turning away people with children or on benefits</td><td>£6,000</td></tr>
<tr><td>Trying to let for a fixed term</td><td>£4,000</td></tr>
<tr><td>No written statement of terms within 28 days</td><td>£4,000</td></tr>
<tr><td>Inviting or accepting more than the advertised rent</td><td>£4,000</td></tr>
<tr><td>No rent stated in a written advert</td><td>£3,000</td></tr>
</table></div>
<p>The table is in our words, from the guidance's table of starting points. The guidance says councils then look at aggravating and mitigating factors, the landlord's finances and the total. Among the factors it lists "the number of properties an offender owns or manages" and "whether and how quickly the offender has remedied the non-compliance".</p>

<h2>Notices and appeals</h2>
<ul>
<li>The guidance says: "Representations must be made within 28 days from the date the notice was given."</li>
<li>It says the final notice gives 28 days to pay, and a landlord "can appeal to the First-tier Tribunal (Property Chamber) within 28 days" "from the date the final notice was issued".</li>
<li>It says: "Any discount offered for prompt payment should not exceed one-third of the amount in the Final Notice."</li>
<li>For most breaches and offences it says the council must prove them "beyond reasonable doubt". For discrimination in lettings and rental bidding it says the standard is "on the balance of probabilities".</li>
</ul>

<h2>Banning orders</h2>
<ul>
<li>The government's banning order guidance says: "A banning order is an order by the First-tier Tribunal that bans a landlord from:" letting housing in England, letting agency work and property management work.</li>
<li>It says: "A local housing authority has the power to apply for a banning order." and "A banning order must be for a minimum period of 12 months."</li>
<li>Banning order offences include unlawful eviction and harassment, failing to comply with an improvement notice, fire safety and gas safety offences, and letting to someone disqualified from renting because of their immigration status.</li>
<li>It says: "Breach of a banning order is a criminal offence."</li>
</ul>

<h2>The rogue landlord database</h2>
<ul>
<li>The civil penalties guidance says that where a landlord receives two or more civil penalties over a 12-month period, the council can include that person's details in the database of rogue landlords and property agents.</li>
<li>It says it will be updated to cover the Private Rented Sector Database and landlord redress schemes under the Renters' Rights Act. See our <a href="../landlord-register/">landlord register</a> page.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>If a notice of intent arrives, diary the 28 days for representations straight away.</li>
<li>Put right whatever is wrong as quickly as you can: the guidance says councils look at how quickly it was remedied.</li>
<li>Keep copies of every certificate, notice and written statement you give.</li>
</ul>

{shop.writing(SITE_ID, "../", "Most of these fines start with paperwork: a notice served wrongly, a written statement not given, a ground used without the facts. The pack's checklists and records help get those right first time.", ["Checklist before you give Form 3A", "A record of how and when you gave a notice"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Fines for the landlord database and ombudsman.</b> The guidance says these will be added later.</li>
<li><b>Whether the rogue landlord database is public.</b> The guidance we read does not say.</li>
</ul>
""",
        "faq": [("What is the maximum fine for a landlord in England?",
                 "The government's guidance says the maximum civil penalty is £7,000 for breaches and £40,000 for offences, under the Renters' Rights Act 2025 and other housing law, for breaches and offences from 1 May 2026."),
                ("What is the fine for illegal eviction?",
                 "The guidance gives councils a starting point of £35,000 for illegal eviction and harassment, within the £40,000 maximum for offences."),
                ("Can a landlord appeal a civil penalty?",
                 "Yes. The guidance says a landlord can appeal to the First-tier Tribunal (Property Chamber) within 28 days from the date the final notice was issued."),
                ("How long does a banning order last?",
                 "The banning order guidance says a banning order must be for a minimum period of 12 months. There is no statutory maximum."),
                ("Can a council fine and prosecute for the same thing?",
                 "No. The guidance says the legislation does not permit councils to impose a civil penalty and prosecute for the same offence.")],
        "sources": [(SRC_CIVPEN, "GOV.UK: Civil penalties under the Renters' Rights Act 2025 and other housing legislation"),
                    (SRC_BANNING, "GOV.UK: Banning order offences under the Housing and Planning Act 2016")],
    },
    {
        "path": "possession-order-court-and-bailiffs/",
        "short": "Court and bailiffs",
        "card": "After the notice runs out: applying for a possession order (N5 and N119), the hearing, outright and suspended orders, a warrant of possession (£148) and bailiffs. With a form finder.",
        "title": "Possession order, court and bailiffs: what a landlord does after the notice",
        "desc": "For landlords in England: what GOV.UK says happens after a section 8 notice: applying for a possession order with forms N5 and N119 or Possession Claim Online, the hearing, outright and suspended orders, appeals, a warrant of possession (£148), bailiffs and High Court enforcement. With a form finder.",
        "h1": "After the notice: the court, the order and the bailiffs",
        "lead": "A notice does not end a tenancy by itself. If the tenant has not left when it runs out, the landlord applies to the court for a possession order, and if the tenant still does not leave, for a warrant so that bailiffs can evict. GOV.UK's guide sets out each step and the forms. This page sets out what it says, with a form finder.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Apply for an order", "Forms N5 and N119, or online for rent arrears"),
                  ("After a section 8 notice", "Usually up to 12 months to apply"),
                  ("Warrant of possession", "£148"),
                  ("Appeal", "Within 21 days")],
        "tool": """
<h2>Which form do I need?</h2>
<div class="card">
<label for="pcsel">Where you are</label>
<select id="pcsel">
<option value="a">The notice has run out and the tenant is still there, for rent arrears only</option>
<option value="b">The notice has run out and the tenant is still there, for another reason</option>
<option value="c">The tenant did not leave by the date in an outright order</option>
<option value="d">The tenant broke a suspended order (rent arrears or money)</option>
<option value="e">The tenant broke a suspended order (something else)</option>
</select>
<button id="pcgo" type="button">Show me</button>
</div>
<div id="pcout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var A={a:'<b>Possession Claim Online,</b> or forms N5 and N119 sent to your local court. GOV.UK says you can use the online service if you want your property back because your tenant owes you rent.',
b:'<b>Forms N5 and N119,</b> posted or emailed to your local court that deals with housing possession. GOV.UK says you cannot use the online service for other kinds of standard possession claims.',
c:'<b>Form N325</b> for a warrant of possession. GOV.UK says it will cost \\u00a3148.',
d:'<b>Form N325A</b> for a warrant of possession (or Possession Claim Online, if the order came from there).',
e:'<b>Form N244</b> to ask for a warrant of possession.'};
$('pcgo').addEventListener('click',function(){
  $('pcout').innerHTML='<div class="result"><p>'+A[$('pcsel').value]+'</p><p>Our own short summary of GOV.UK\\'s guide. Check the form on GOV.UK before you send it. Not legal advice.</p></div>';
  $('pcout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Applying for a possession order</h2>
<ul>
<li>GOV.UK says: "If you gave your tenant a section 8 notice on or after 1 May 2026, you'll usually have up to 12 months to apply to the court to evict them."</li>
<li>For a standard possession order it says: "Complete an N5 form and an N119 form." and "Post or email it to your local court that deals with housing possession."</li>
<li>It says: "You can use the possession claim online service if you want to get your property back because your tenant owes you rent." It says you cannot use the online service for other kinds of standard possession claims, such as selling or a broken tenancy term.</li>
<li>It says: "You cannot usually apply to the court for an accelerated possession order, even if you gave your tenant a valid section 21 notice before 1 May 2026." See <a href="../section-21-notice-still-valid/">old section 21 notices</a>.</li>
</ul>

<h2>The hearing and the order</h2>
<ul>
<li>GOV.UK says: "When you apply to the court for a possession order, there will usually be a possession hearing." The judge may make a possession order, make a money order, adjourn the hearing or dismiss the case.</li>
<li><b>Outright order.</b> It says: "This means your tenant must leave your property before the date given in the order." It says the judge will choose the date.</li>
<li><b>Suspended order.</b> It says the tenant can stay if they "make the payments stated in the order" and "obey any other conditions stated in the order".</li>
<li><b>Appeal.</b> It says: "You have 21 days from the date the judge made their decision to file an appeal document at court". It gives the fee as £215.</li>
</ul>

<h2>If the tenant does not leave</h2>
<ul>
<li>GOV.UK says you can ask the court for a 'warrant for possession' if your tenant "does not leave the property by the date given in an outright order for possession" or "breaks the terms of a suspended order for possession".</li>
<li>It says: "It will cost £148." and: "You will be able to apply for a warrant of possession up to 6 years after a possession order is made."</li>
<li>It says: "the court will send your tenant an eviction notice with the date they must leave" and "A bailiff will evict your tenant on this date if they have not left."</li>
<li>It says you can ask to transfer the case so that "a High Court enforcement officer can evict your tenant", and the transfer costs £123.</li>
<li>It says: "A warrant can usually only be suspended if you gave notice using a 'discretionary' ground for possession."</li>
</ul>

<h2>Never do it yourself</h2>
<ul>
<li>GOV.UK's list of illegal eviction includes evicting a tenant without a warrant or writ for possession from the court, using someone other than a court appointed bailiff, and changing the locks. See <a href="../illegal-eviction-and-harassment-landlord/">harassment and illegal eviction</a> and <a href="../landlord-fines-and-banning-orders/">landlord fines</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Keep the notice, your proof of serving it and the rent records together before you apply.</li>
<li>Diary 12 months from the notice, so the chance to apply is not lost.</li>
<li>Diary 21 days from the hearing, in case either side wants to appeal.</li>
</ul>

{shop.writing(SITE_ID, "../", "The court will want to see the notice and how you gave it. The pack's notice record and Form 3A checklist keep that evidence in order from the start.", ["A record of how and when you gave a notice", "Checklist before you give Form 3A"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>The fee for a standard possession claim.</b> The part of the guide we read gives no figure. The accelerated route's fee (£415) is for the rare cases where it is still allowed.</li>
<li><b>How long a tenant gets under a standard order.</b> The guide says the judge chooses the date. Its 14 days, or up to 42 days for exceptional hardship, are given for accelerated orders only.</li>
</ul>
""",
        "faq": [("What forms do I need for a possession order?",
                 "GOV.UK says to complete an N5 form and an N119 form and send them to your local court that deals with housing possession. For rent arrears you can use the possession claim online service."),
                ("How long do I have to go to court after a section 8 notice?",
                 "GOV.UK says that if you gave the notice on or after 1 May 2026, you'll usually have up to 12 months to apply to the court."),
                ("How much is a warrant of possession?",
                 "GOV.UK says it will cost £148. You can apply up to 6 years after the possession order is made."),
                ("What is a suspended possession order?",
                 "GOV.UK says the tenant can stay if they make the payments stated in the order and obey any other conditions in it."),
                ("Can I change the locks once I have a possession order?",
                 "No. GOV.UK lists changing the locks, and evicting without a warrant or writ or with anyone other than a court appointed bailiff, as illegal eviction.")],
        "sources": [(SRC_EV_NOTICE, "GOV.UK: Evicting tenants, giving notice"),
                    (SRC_EV_STD, "GOV.UK: Evicting tenants, standard possession orders"),
                    (SRC_EV_ACCEL, "GOV.UK: Evicting tenants, accelerated possession orders"),
                    (SRC_EV_HEAR, "GOV.UK: Evicting tenants, possession hearings and orders"),
                    (SRC_EV_WARRANT, "GOV.UK: Evicting tenants, if tenants do not follow a possession order")],
    },
    {
        "path": "overcrowding-rented-home/",
        "short": "Overcrowding",
        "card": "How many people can live in a rented home: the room standard and the space standard in the Housing Act 1985, the landlord's offence and the rent book statement. With a calculator.",
        "title": "Overcrowding: how many people can live in a rented home (landlords)",
        "desc": "For landlords in England: the legal test for overcrowding in Part X of the Housing Act 1985, read on legislation.gov.uk. The room standard, the space standard (rooms and floor areas), how children count, the landlord's offence and the permitted number in the rent book. With a calculator.",
        "h1": "Overcrowding: how many people can live in your rented home",
        "lead": "The law has its own test for when a home is overcrowded, in Part X of the Housing Act 1985. It has two parts: who has to share a bedroom, and how many people the rooms are big enough for. A landlord can commit an offence if they cause or permit overcrowding. This page sets out what the Act says, with a calculator for the space standard.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Overcrowded if", "Either the room standard or the space standard is broken"),
                  ("Children", "Under 1 not counted, 1 to 9 count as half"),
                  ("Rooms that count", "Bedrooms and living rooms of 50 square feet or more"),
                  ("Rent book", "Must state the permitted number")],
        "tool": """
<h2>Space standard calculator</h2>
<div class="card">
<p>Count each room that is used as a bedroom or a living room, by its floor area. 1 square metre is about 10.8 square feet.</p>
<label for="ov110">Rooms of 110 sq ft or more (about 10.2 m² or more)</label>
<input id="ov110" type="number" min="0" max="20" value="0" inputmode="numeric">
<label for="ov90">Rooms of 90 to under 110 sq ft (about 8.4 to 10.2 m²)</label>
<input id="ov90" type="number" min="0" max="20" value="0" inputmode="numeric">
<label for="ov70">Rooms of 70 to under 90 sq ft (about 6.5 to 8.4 m²)</label>
<input id="ov70" type="number" min="0" max="20" value="0" inputmode="numeric">
<label for="ov50">Rooms of 50 to under 70 sq ft (about 4.6 to 6.5 m²)</label>
<input id="ov50" type="number" min="0" max="20" value="0" inputmode="numeric">
<label for="ova">People aged 10 or over</label>
<input id="ova" type="number" min="0" max="30" value="0" inputmode="numeric">
<label for="ovc">Children aged 1 to 9</label>
<input id="ovc" type="number" min="0" max="30" value="0" inputmode="numeric">
<label for="ovb">Babies under 1</label>
<input id="ovb" type="number" min="0" max="30" value="0" inputmode="numeric">
<button id="ovgo" type="button">Work it out</button>
</div>
<div id="ovout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var n=function(i){var v=parseInt($(i).value,10);return isFinite(v)&&v>0?v:0;};
var f=function(x){var w=Math.floor(x);return (w?String(w):'')+(x%1?'\\u00bd':'')||'0';};
$('ovgo').addEventListener('click',function(){
  var r=n('ov110')+n('ov90')+n('ov70')+n('ov50');
  var t1=r===0?0:r===1?2:r===2?3:r===3?5:r===4?7.5:2*r;
  var t2=2*n('ov110')+1.5*n('ov90')+n('ov70')+0.5*n('ov50');
  var pm=Math.min(t1,t2), u=n('ova')+0.5*n('ovc');
  var h='<p>Rooms counted: '+r+'. Table I allows '+f(t1)+' and Table II allows '+f(t2)+', so the permitted number is <b>'+f(pm)+'</b> (the lower of the two).</p>';
  h+='<p>The people sleeping there count as '+f(u)+' (babies under 1 are not counted, children aged 1 to 9 count as half).</p>';
  h+= r===0 ? '<p><b>No rooms counted.</b> Rooms under 50 square feet are left out of both tables.</p>'
    : u>pm ? '<p><b>Over the space standard.</b> On these figures more people sleep there than the permitted number.</p>'
    : '<p><b>Within the space standard</b> on these figures. Check the room standard as well: see below.</p>';
  h+='<p>Our own sum from the two tables in section 326. It does not test the room standard or how floor area is measured. Not legal advice.</p>';
  $('ovout').innerHTML='<div class="result">'+h+'</div>';
  $('ovout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>When a home is overcrowded</h2>
<ul>
<li>Section 324 of the Housing Act 1985 says a dwelling is overcrowded when the number of people sleeping there breaks either "the standard specified in section 325 (the room standard)" or "the standard specified in section 326 (the space standard)."</li>
</ul>

<h2>The room standard (section 325)</h2>
<ul>
<li>It is broken when, given the rooms available to sleep in, "two persons of opposite sexes" "who are not living together as a married couple or civil partners must sleep in the same room."</li>
<li>For this test "children under the age of ten shall be left out of account".</li>
<li>A room counts if "it is of a type normally used in the locality" "either as a bedroom or as a living room."</li>
</ul>

<h2>The space standard (section 326)</h2>
<p>It is broken when more people sleep in the home than "the permitted number". The permitted number is the lower of two figures: one from the number of rooms (Table I) and one from each room's floor area (Table II). "no account shall be taken of a child under the age of one", and a child aged one or over but under ten counts as half.</p>
<div class="tablewrap">
<table>
<tr><th>Table I: rooms</th><th>People</th></tr>
<tr><td>1</td><td>2</td></tr>
<tr><td>2</td><td>3</td></tr>
<tr><td>3</td><td>5</td></tr>
<tr><td>4</td><td>7½</td></tr>
<tr><td>5 or more</td><td>2 for each room</td></tr>
</table>
</div>
<div class="tablewrap">
<table>
<tr><th>Table II: floor area of a room</th><th>People</th></tr>
<tr><td>110 sq ft or more</td><td>2</td></tr>
<tr><td>90 to under 110 sq ft</td><td>1½</td></tr>
<tr><td>70 to under 90 sq ft</td><td>1</td></tr>
<tr><td>50 to under 70 sq ft</td><td>½</td></tr>
</table>
</div>
<ul>
<li>The Act says: "No account shall be taken for the purposes of either Table of a room having a floor area of less than 50 square feet."</li>
<li>Only rooms normally used in the area as a living room or a bedroom count. The square metre figures in the calculator are our own conversion: the Act uses square feet.</li>
</ul>

<h2>The landlord's offence (section 331)</h2>
<ul>
<li>The Act says: "The landlord of a dwelling commits a summary offence if he causes or permits it to be overcrowded."</li>
<li>A landlord is treated as doing so in three cases only: if they or their letting agent had reasonable cause to believe the home would become overcrowded; if they "failed to make inquiries of the proposed occupier" "as to the number, age and sex of the persons who would be allowed to sleep in the dwelling"; or if the council serves notice that the home is overcrowded and they do not take the steps reasonably open to them to end it, "including if necessary legal proceedings for possession of the dwelling."</li>
<li>The fine is up to level 2 on the standard scale, with a further fine for each day the offence goes on after conviction. Only the council can bring the case.</li>
</ul>

<h2>The rent book (section 332)</h2>
<ul>
<li>Every rent book or similar document the landlord uses must contain a summary of these rules in the prescribed form and "a statement of the permitted number of persons in relation to the dwelling."</li>
<li>Using one without them is an offence with a fine up to level 1. The council must tell a landlord or occupier the permitted number in writing if asked, and a statement that matches what the council gave is treated as correct.</li>
<li>Section 333 says a landlord or agent who knows a home is overcrowded must tell the council "within seven days after that fact first comes to his knowledge."</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Before you let, ask how many people will sleep there, with their ages and sex, and keep the answer with the tenancy papers.</li>
<li>Ask the council for the permitted number in writing, and put that figure in the rent book or any similar document you use.</li>
<li>A home let to several households may also need an HMO licence, which has its own rules: see <a href="../hmo-licence-landlords/">HMO licences</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "Ask how many people will sleep in the home, with their ages and sex, before you let, and keep the answer: failing to make that inquiry is one of the ways the Act treats a landlord as permitting overcrowding. The pack's letting checklists keep the rest of the letting paperwork in order.", ["Advert and offers checklist for the ban on bidding wars", "Money before move-in: what you can and cannot take"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>The fine in pounds.</b> The Act gives levels on the standard scale, not amounts, and we have not read the amounts on an official page today.</li>
<li><b>How floor area is measured.</b> Section 326 lets the Secretary of State set the rules for measuring, and we have not read them.</li>
<li><b>Changes still to be made.</b> legislation.gov.uk says the text is up to date with changes in force on or before 30 November 2026, and lists none waiting for these sections.</li>
</ul>
""",
        "faq": [("When is a rented home legally overcrowded?",
                 "Under section 324 of the Housing Act 1985, when the number of people sleeping there breaks either the room standard or the space standard."),
                ("Do children count for overcrowding?",
                 "For the space standard a child under 1 is not counted and a child aged 1 to 9 counts as half. For the room standard children under 10 are left out."),
                ("How many people can live in a 2 bedroom house?",
                 "It depends on the rooms. Table I in section 326 allows 5 people for 3 rooms (for example 2 bedrooms and a living room), but each room's floor area can lower that. Use the calculator on this page."),
                ("Can a landlord be fined for overcrowding?",
                 "Yes. Section 331 says the landlord commits a summary offence if they cause or permit overcrowding, with a fine up to level 2 on the standard scale and a daily fine after conviction."),
                ("Does the rent book have to say how many people can live there?",
                 "Yes. Section 332 says every rent book or similar document must contain a statement of the permitted number of persons.")],
        "sources": [(SRC_OVC_DEF, "legislation.gov.uk: Housing Act 1985, Part X, definition of overcrowding (sections 324 to 326)"),
                    (SRC_OVC_PART, "legislation.gov.uk: Housing Act 1985, Part X, Overcrowding")],
    },
    {
        "path": "choosing-a-letting-agent/",
        "short": "Choosing a letting agent",
        "card": "What the law asks of a letting agent in England: a government approved redress scheme, client money protection if it holds your rent or deposits, and the certificate it must show you. With a checklist.",
        "title": "Choosing a letting agent: the redress scheme and client money protection",
        "desc": "For landlords in England who use or are choosing a letting agent: the legal duty to belong to a government approved redress scheme, client money protection for agents that hold rent or deposits, the certificate they must display and give you free, the 14-day notice and the fines. With a checklist.",
        "h1": "Choosing a letting agent: what the law asks of them",
        "lead": "Two rules protect a landlord who uses a letting agent. Every agent must belong to a government approved redress scheme, so you can complain to someone independent. And an agent that holds your rent or deposits must belong to a client money protection scheme. This page sets out what the official pages say, with a checklist to use before you sign.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Redress scheme", "Required since 1 October 2014"),
                  ("Client money protection", "Required since 1 April 2019"),
                  ("Certificate", "Displayed, on the website, a copy free"),
                  ("Change of scheme", "Clients told in writing within 14 days")],
        "tool": """
<h2>Checklist before you sign with an agent</h2>
<div class="card">
<p>Tick what you have seen for yourself.</p>
<label><input type="checkbox" id="ag1"> The agent told me which government approved redress scheme it belongs to, and I found it on that scheme's list of members</label>
<label><input type="checkbox" id="ag2"> The agent will not hold any rent, deposit or other money of mine or my tenants'</label>
<label><input type="checkbox" id="ag3"> If it will hold money: I have seen its client money protection certificate (in the office, on its website, or a copy it gave me)</label>
<label><input type="checkbox" id="ag4"> I have its full list of fees in writing</label>
<button id="aggo" type="button">Check my answers</button>
</div>
<div id="agout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('aggo').addEventListener('click',function(){
  var t=[];
  if(!$('ag1').checked) t.push('Ask which redress scheme the agent belongs to, then look for it on that scheme\\'s own list of members.');
  if(!$('ag2').checked&&!$('ag3').checked) t.push('If the agent will hold your rent or deposits, ask to see its client money protection certificate. The law says it must give a copy free of charge.');
  if(!$('ag4').checked) t.push('Ask for every fee in writing before you sign.');
  var h=t.length?'<p><b>Still to do:</b></p><ul><li>'+t.join('</li><li>')+'</li></ul>':'<p><b>All ticked.</b> Keep a copy of what you were shown with your letting papers.</p>';
  h+='<p>Our own checklist, built from the official pages on this page. Not legal advice.</p>';
  $('agout').innerHTML='<div class="result">'+h+'</div>';
  $('agout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The redress scheme</h2>
<ul>
<li>GOV.UK says: "It is a legal requirement for all lettings agents and property managers in England" "to belong to a government approved redress scheme from 1 October 2014."</li>
<li>It says: "Each scheme will publish a list of members on their respective websites". So you can check an agent yourself.</li>
<li>It says: "Local authorities can impose a fine of up to £5,000 where a lettings agent or property manager who should have joined a scheme has not done so."</li>
<li>The page names "The Property Ombudsman" and "The Property Redress Scheme" as the remaining approved schemes. It is dated 2 August 2018, so check the scheme the agent names on its own website.</li>
</ul>

<h2>Client money protection</h2>
<ul>
<li>The regulations say: "A property agent who holds client money must be a member of an approved or designated client money protection scheme." GOV.UK's guidance says this "came into force on 1 April 2019".</li>
<li>Once the scheme gives the agent a certificate, the agent must "display the certificate" in each office where it meets people, "publish a copy of the certificate on the agent's website (if any)", and "produce a copy of the certificate to any person who may reasonably require it, free of charge."</li>
<li>If the agent's membership is revoked, or it moves to another scheme, it must tell each client in writing "within 14 days of the event", and give the new scheme's name and address if it has moved.</li>
<li>The fine for not belonging "must not exceed £30,000". The fine for the certificate and notice duties "must not exceed £5000". Local councils in England enforce both.</li>
</ul>

<h2>Fees and fines that still fall on you</h2>
<ul>
<li>The rules on what a tenant can be charged apply to agents too: see <a href="../fees-landlords-can-charge/">fees landlords can charge</a>.</li>
<li>The landlord redress scheme in the Renters' Rights Act 2025 is a different thing, for landlords themselves. GOV.UK's civil penalties guidance says it will be updated to cover it when it is brought into force. See <a href="../landlord-fines-and-banning-orders/">landlord fines</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Ask the agent, in writing, which redress scheme and which client money protection scheme it belongs to, and check both on the schemes' own websites.</li>
<li>Keep a copy of the certificate with your letting papers, and diary a check once a year.</li>
<li>Read the agent's terms for what happens to your money if the agreement ends.</li>
</ul>

{shop.writing(SITE_ID, "../", "Before an agent advertises your home, agree in writing what the advert will say and what money may be taken before move-in. The pack's two letting checklists cover both.", ["Advert and offers checklist for the ban on bidding wars", "Money before move-in: what you can and cannot take"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Which schemes are approved today.</b> The GOV.UK page on redress schemes is dated 2 August 2018. We have not read a newer list.</li>
<li><b>Which client money protection schemes are approved.</b> The pages we read do not list them.</li>
<li><b>Whether the £5,000 redress fine has changed.</b> GOV.UK's 2025 civil penalties guidance does not mention it.</li>
</ul>
""",
        "faq": [("Does a letting agent have to belong to a redress scheme?",
                 "Yes. GOV.UK says it is a legal requirement for all lettings agents and property managers in England to belong to a government approved redress scheme from 1 October 2014."),
                ("What is client money protection?",
                 "A scheme that protects rent, deposits and other money an agent holds for clients. The regulations say a property agent who holds client money must be a member of an approved or designated client money protection scheme."),
                ("How do I check a letting agent's client money protection?",
                 "The regulations say the agent must display its certificate in its offices, publish a copy on its website if it has one, and give a copy free of charge to anyone who may reasonably need it."),
                ("What is the fine for an agent with no client money protection?",
                 "The regulations say the penalty must not exceed £30,000. Local councils in England enforce it."),
                ("What is the fine for an agent not in a redress scheme?",
                 "GOV.UK's page, dated 2 August 2018, says local authorities can impose a fine of up to £5,000.")],
        "sources": [(SRC_AG_REDRESS, "GOV.UK: Lettings agents and property managers: which government approved redress scheme do you belong to?"),
                    (SRC_AG_CMP, "GOV.UK: Mandatory client money protection: enforcement guidance for local authorities"),
                    (SRC_AG_CMP_REGS, "legislation.gov.uk: The Client Money Protection Schemes for Property Agents (Requirement to Belong to a Scheme etc.) Regulations 2019"),
                    (SRC_CIVPEN, "GOV.UK: Civil penalties under the Renters' Rights Act 2025 and other housing legislation")],
    },
    {
        "path": "landlord-name-and-address-for-tenants/",
        "short": "Your name and address",
        "card": "The address in England and Wales a landlord must give a tenant, why rent can be treated as not due without it, the 21 days to answer a request for the landlord's name, telling tenants after you buy a let home, and rent books for weekly rent. With a date finder.",
        "title": "Landlord's name and address: what you must give a tenant (England)",
        "desc": "For landlords in England: what the Landlord and Tenant Acts 1985 and 1987 say about giving a tenant your name and an address for notices: rent treated as not due until the address is given (section 48), 21 days to answer a written request (section 1), telling tenants when you buy a let home (section 3) and rent books for weekly rent (section 4). With a date finder.",
        "h1": "Your name and address: what the law says a tenant must be given",
        "lead": "Old laws that still apply to every private tenancy say a tenant must be able to find out who their landlord is and where to send notices. One of them matters for rent arrears: until a landlord gives an address in England and Wales for notices, rent is treated as not due. This page sets out what the Acts say, with a date finder for a new landlord.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Address for notices", "In England and Wales, by notice"),
                  ("Without it", "Rent treated as not due until it is given"),
                  ("Request for your name", "Answer within 21 days"),
                  ("Weekly rent", "A rent book is needed")],
        "tool": """
<h2>New landlord? When must you tell the tenants?</h2>
<div class="card">
<label for="nadate">The day you became the landlord</label>
<input id="nadate" type="date">
<label for="narent">The next day rent is due after that</label>
<input id="narent" type="date">
<button id="nago" type="button">Work it out</button>
</div>
<div id="naout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var P=function(v){var p=v.split('-');return new Date(Date.UTC(+p[0],+p[1]-1,+p[2]));};
var F=function(d){return d.toLocaleDateString('en-GB',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});};
$('nago').addEventListener('click',function(){
  var a=$('nadate').value, r=$('narent').value, h;
  if(!a||!r){h='<p>Enter both dates.</p>';}
  else{
    var A=P(a), R=P(r), M=new Date(A.getTime());
    M.setUTCMonth(M.getUTCMonth()+2);
    if(M.getUTCDate()!==A.getUTCDate()) M.setUTCDate(0);
    if(R<A){h='<p>The rent day must be on or after the day you became the landlord.</p>';}
    else{
      var D=R>M?R:M;
      h='<p>Give each tenant written notice of the change and your name and address <b>by '+F(D)+'</b>.</p>';
      h+='<p>Section 3 says by the next rent day or, if that is within two months, by the end of those two months. Our own reading of the end of two months is the same date two months later.</p>';
    }
  }
  h+='<p>Our own sum from section 3 of the Landlord and Tenant Act 1985. Not legal advice.</p>';
  $('naout').innerHTML='<div class="result">'+h+'</div>';
  $('naout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>An address for notices (section 48, 1987 Act)</h2>
<ul>
<li>The Act says a landlord "shall by notice furnish the tenant with an address in England and Wales" "at which notices (including notices in proceedings) may be served on him by the tenant."</li>
<li>If not, "any rent, service charge or administration charge otherwise due from the tenant to the landlord" "shall (subject to subsection (3)) be treated for all purposes as not being due from the tenant to the landlord" "at any time before the landlord does comply with that subsection."</li>
<li>It applies to premises "which consist of or include a dwelling", other than business tenancies under Part II of the Landlord and Tenant Act 1954.</li>
</ul>

<h2>Name and address on written demands (section 47, 1987 Act)</h2>
<ul>
<li>Any written demand to a tenant "must contain the following information, namely" "(a) the name and address of the landlord, and" an address in England and Wales for notices if that address is not in England and Wales.</li>
<li>A "demand" means "a demand for rent or other sums payable to the landlord under the terms of the tenancy."</li>
<li>If the information is missing, the Act treats any service charge or administration charge in the demand as not due until it is given. For rent itself, the rule that bites is section 48 above.</li>
</ul>

<h2>When a tenant asks who the landlord is (section 1, 1985 Act)</h2>
<ul>
<li>If a tenant makes "a written request for the landlord’s name and address" to whoever demands or last received the rent, or to the landlord's agent, "that person shall supply the tenant with a written statement of the landlord’s name and address" "within the period of 21 days beginning with the day on which he receives the request."</li>
<li>Failing to, "without reasonable excuse", is an offence with a fine "not exceeding level 4 on the standard scale".</li>
</ul>

<h2>When you buy a home with tenants in it (section 3, 1985 Act)</h2>
<ul>
<li>The new landlord "shall give notice in writing of the assignment, and of his name and address, to the tenant" "not later than the next day on which rent is payable under the tenancy" "or, if that is within two months of the assignment, the end of that period of two months."</li>
<li>Failing to, without reasonable excuse, is also an offence with a fine up to level 4 on the standard scale.</li>
</ul>

<h2>Weekly rent needs a rent book (section 4, 1985 Act)</h2>
<ul>
<li>"Where a tenant has a right to occupy premises as a residence in consideration of a rent payable weekly," "the landlord shall provide a rent book or other similar document for use in respect of the premises."</li>
<li>This does not apply where the rent includes board that is a substantial part of the rent. See also <a href="../overcrowding-rented-home/">overcrowding</a>, because a rent book must state the permitted number.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Give every tenant a short signed letter with your name and an address in England and Wales for notices, and keep a copy with proof of how you gave it.</li>
<li>Put the same name and address on every rent reminder and arrears letter.</li>
<li>Check this before you go to court for arrears: see <a href="../rent-arrears-steps-for-landlords/">rent arrears steps</a> and <a href="../proof-of-serving-a-notice/">proof of serving a notice</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "Every letter you send about rent should carry your name and an address for notices. The pack's rent and arrears letters start with a place for both, and its notice record keeps the proof.", ["Three letters, from a friendly reminder to the last one before a notice", "A record of how and when you gave a notice"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>The fines in pounds.</b> The Acts give levels on the standard scale, and we have not read the amounts on an official page today.</li>
<li><b>A set form for the section 48 notice.</b> The section says "by notice" and gives no form.</li>
<li><b>Changes still waiting.</b> legislation.gov.uk lists changes not yet applied to these Acts, including some from the Renters' Rights Act 2025, but none it shows as changing these sections. Its text is up to date to between 20 October and 1 December 2026, section by section.</li>
</ul>
""",
        "faq": [("Does a landlord have to give the tenant an address?",
                 "Yes. Section 48 of the Landlord and Tenant Act 1987 says the landlord shall by notice give the tenant an address in England and Wales at which notices may be served."),
                ("Is rent due if the landlord has not given an address?",
                 "Section 48 says rent, service charge or administration charge is treated as not due until the landlord gives that address. It becomes due once the address is given."),
                ("How long does a landlord have to give their name and address when asked?",
                 "Section 1 of the Landlord and Tenant Act 1985 says 21 days from the day the written request is received."),
                ("What must I do after buying a rented home with tenants?",
                 "Section 3 of the 1985 Act says give each tenant written notice of the change and your name and address by the next rent day, or by the end of two months if the next rent day is sooner."),
                ("Do I need a rent book?",
                 "Yes, if the rent is payable weekly. Section 4 of the 1985 Act says the landlord shall provide a rent book or similar document.")],
        "sources": [(SRC_LTA87_48, "legislation.gov.uk: Landlord and Tenant Act 1987, section 48"),
                    (SRC_LTA87_47, "legislation.gov.uk: Landlord and Tenant Act 1987, section 47"),
                    (SRC_LTA87_46, "legislation.gov.uk: Landlord and Tenant Act 1987, section 46"),
                    (SRC_LTA85_1, "legislation.gov.uk: Landlord and Tenant Act 1985, section 1"),
                    (SRC_LTA85_3, "legislation.gov.uk: Landlord and Tenant Act 1985, section 3"),
                    (SRC_LTA85_4, "legislation.gov.uk: Landlord and Tenant Act 1985, section 4")],
    },
    {
        "path": "unfair-terms-tenancy-agreement/",
        "short": "Unfair terms",
        "card": "When a term in a tenancy agreement can be unfair under the Consumer Rights Act 2015: the fairness test, plain words, the list of terms that may be unfair, and what happens to an unfair term. With a term checker.",
        "title": "Unfair terms in a tenancy agreement: what landlords need to know",
        "desc": "For landlords in England: what the Consumer Rights Act 2015 says about unfair terms, read on legislation.gov.uk: an unfair term does not bind the tenant, the fairness test, plain and intelligible wording, the meaning most favourable to the tenant, and the Schedule 2 list. Plus the CMA on repair terms. With a term checker.",
        "h1": "Unfair terms in a tenancy agreement",
        "lead": "A term in a tenancy agreement that is unfair does not bind the tenant, under the Consumer Rights Act 2015, and the rest of the agreement carries on without it. The Act sets a fairness test and gives a list of terms that may be unfair. This page sets out what the Act and the Competition and Markets Authority (CMA) say, with a term checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("An unfair term", "Not binding on the tenant"),
                  ("The rest of the agreement", "Continues without it"),
                  ("Unclear wording", "The meaning best for the tenant wins"),
                  ("Written terms", "Must be plain, intelligible and legible")],
        "tool": """
<h2>Term checker</h2>
<div class="card">
<label for="utsel">A term in your agreement says</label>
<select id="utsel">
<option value="rep">The tenant must pay for all repairs, including the structure, heating or wiring</option>
<option value="alt">The landlord can change the terms at any time</option>
<option value="pen">The tenant pays a large fixed sum for any breach</option>
<option value="inj">The landlord is not liable for any injury to the tenant</option>
<option value="dec">The landlord alone decides whether the home was left in good order</option>
<option value="arb">Any dispute must go to an arbitrator the landlord chooses</option>
</select>
<button id="utgo" type="button">Show me</button>
</div>
<div id="utout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var A={rep:'<b>May be unfair.</b> The CMA says terms may be unfair if they purport to make the tenant liable for repairs that it is the landlord\\'s legal responsibility to carry out. See also the section 11 repairs duties on our written information page.',
alt:'<b>On the list.</b> Schedule 2, paragraph 11: enabling the trader to alter the terms of the contract unilaterally without a valid reason which is specified in the contract.',
pen:'<b>On the list.</b> Schedule 2, paragraph 6: requiring a consumer who fails to fulfil his obligations to pay a disproportionately high sum in compensation. Fees a tenant can be charged are also limited: see our fees page.',
inj:'<b>On the list.</b> Schedule 2, paragraph 1: excluding or limiting the trader\\'s liability in the event of the death of or personal injury to the consumer resulting from an act or omission of the trader.',
dec:'<b>On the list.</b> Schedule 2, paragraph 16 covers giving the trader the right to decide whether what was supplied conforms with the contract, or the exclusive right to interpret any term.',
arb:'<b>On the list.</b> Schedule 2, paragraph 20 covers excluding or hindering the consumer\\'s right to take legal action, for example by requiring disputes to go only to arbitration not covered by legal provisions.'};
$('utgo').addEventListener('click',function(){
  $('utout').innerHTML='<div class="result"><p>'+A[$('utsel').value]+'</p><p>Our own matching of common tenancy terms to the Act and the CMA. A term on the list may be unfair: it is not automatically unfair, and a court decides. Not legal advice.</p></div>';
  $('utout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Does the Act apply to a landlord?</h2>
<ul>
<li>Section 61 says: "This Part applies to a contract between a trader and a consumer."</li>
<li>The CMA's 2014 guidance for lettings professionals says "tenants of residential property are normally consumers and should generally be treated as such by both letting agents and landlords". It also says "the CMA considers it advisable for all landlords to comply with the requirements of consumer protection law" "whenever dealing with tenants of residential property". That guidance predates the 2015 Act, and the CMA said in 2023 it would revise it.</li>
</ul>

<h2>The fairness test</h2>
<ul>
<li>Section 62 says: "An unfair term of a consumer contract is not binding on the consumer." The tenant can still rely on it if they choose to.</li>
<li>"A term is unfair if, contrary to the requirement of good faith," "it causes a significant imbalance in the parties' rights and obligations under the contract" "to the detriment of the consumer."</li>
<li>Fairness is judged taking into account the subject matter of the contract, "all the circumstances existing when the term was agreed" and all the other terms.</li>
<li>Section 67 says that where a term is not binding, "the contract continues, so far as practicable, to have effect in every other respect."</li>
<li>Section 71 says a court "must consider whether the term is fair even if none of the parties to the proceedings" "has raised that issue", if it has enough material to do so.</li>
</ul>

<h2>Plain words</h2>
<ul>
<li>Section 68 says: "A trader must ensure that a written term of a consumer contract, or a consumer notice in writing, is transparent."</li>
<li>A term is transparent "if it is expressed in plain and intelligible language" "and (in the case of a written term) is legible."</li>
<li>Section 69 says: if a term "could have different meanings," "the meaning that is most favourable to the consumer is to prevail."</li>
<li>Terms setting out the main subject matter or the price are not assessed for fairness only if they are transparent and prominent: brought to the tenant's attention "in such a way that an average consumer would be aware of the term."</li>
</ul>

<h2>Terms that may be unfair (Schedule 2)</h2>
<p>Section 63 says Schedule 2 is "an indicative and non-exhaustive list of terms of consumer contracts" "that may be regarded as unfair". Those most likely to come up in a tenancy, in our choice:</p>
<ul>
<li>Paragraph 1: excluding or limiting liability for death or personal injury caused by the trader.</li>
<li>Paragraph 6: "requiring a consumer who fails to fulfil his obligations under the contract to pay a disproportionately high sum in compensation."</li>
<li>Paragraph 10: binding the consumer to terms they had "no real opportunity" "of becoming acquainted" with before signing.</li>
<li>Paragraph 11: "enabling the trader to alter the terms of the contract unilaterally without a valid reason which is specified in the contract."</li>
<li>Paragraph 16: giving the trader "the exclusive right to interpret any term of the contract."</li>
<li>Paragraph 20: excluding or hindering the consumer's right to take legal action.</li>
</ul>

<h2>Repairs</h2>
<ul>
<li>The CMA said in 2023 that "terms in tenancy agreements may be unfair if they purport to make the tenant liable for repairs" "that it is the landlord's legal responsibility to carry out."</li>
<li>Your repair duties under section 11 of the Landlord and Tenant Act 1985: see <a href="../written-information-for-new-tenants/">written information for a new tenant</a> and <a href="../tenant-repair-request/">tenant repair requests</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Read your agreement as a tenant would. If a term could be read two ways, rewrite it.</li>
<li>Take out any clause that says the tenant pays for repairs that are yours by law.</li>
<li>Check every charge against <a href="../fees-landlords-can-charge/">the fees you can charge</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "Clear letters help as much as clear terms: a reader who understands what you are asking is less likely to dispute it. The pack's letters use plain words throughout.", ["Three letters, from a friendly reminder to the last one before a notice", "Cover letter to send with Form 4A"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Up to date CMA guidance on tenancy terms.</b> The CMA's lettings guidance we read is dated 13 June 2014, before the 2015 Act and the Renters' Rights Act 2025. In 2023 the CMA said it would revise it. We have not found a newer version.</li>
<li><b>Whether a particular term is unfair.</b> Only a court decides that, looking at the whole agreement.</li>
</ul>
""",
        "faq": [("Is an unfair term in a tenancy agreement binding?",
                 "No. Section 62 of the Consumer Rights Act 2015 says an unfair term of a consumer contract is not binding on the consumer. The rest of the agreement continues."),
                ("What makes a term unfair?",
                 "Section 62 says a term is unfair if, contrary to the requirement of good faith, it causes a significant imbalance in the parties' rights and obligations to the detriment of the consumer."),
                ("Can a tenancy agreement make the tenant pay for all repairs?",
                 "The CMA said in 2023 that terms may be unfair if they purport to make the tenant liable for repairs that it is the landlord's legal responsibility to carry out."),
                ("What if a term in my tenancy agreement is unclear?",
                 "Section 69 says that if a term could have different meanings, the meaning that is most favourable to the consumer is to prevail."),
                ("Does consumer law apply to private landlords?",
                 "The Act applies to a contract between a trader and a consumer. The CMA's 2014 guidance advised all landlords to comply with consumer protection law when dealing with residential tenants.")],
        "sources": [(SRC_CRA_P2, "legislation.gov.uk: Consumer Rights Act 2015, Part 2 (unfair terms)"),
                    (SRC_CRA_S2, "legislation.gov.uk: Consumer Rights Act 2015, Schedule 2"),
                    (SRC_CMA_HOUSING, "GOV.UK: CMA, update on work in the housing sector (25 August 2023)"),
                    (SRC_CMA31, "CMA: Guidance for lettings professionals on consumer protection law (dated 13 June 2014)")],
    },
    {
        "path": "when-a-tenant-dies-landlord/",
        "short": "When a tenant dies",
        "card": "Who takes over the tenancy when a tenant dies: succession by a spouse, civil partner or cohabitee, joint tenants, a tenancy that is inherited, and Ground 7 (2 months' notice, usually within 12 months). With a step-by-step finder.",
        "title": "When a tenant dies: succession and Ground 7 (landlords, England)",
        "desc": "For landlords in England: what happens to an assured tenancy when the tenant dies, from section 17 of the Housing Act 1988 and GOV.UK's grounds for possession guidance: succession by a spouse, civil partner or cohabitee, a tenant who was already a successor, inherited tenancies and Ground 7 (mandatory, 2 months' notice, usually within 12 months). With a finder.",
        "h1": "When a tenant dies: who takes over the tenancy",
        "lead": "When a tenant dies, the tenancy does not simply end. It may pass to a spouse, civil partner or cohabitee who lived there, or it may be inherited under the tenant's will or the rules on intestacy. If it is inherited, you may be able to use Ground 7 to get the home back. This page sets out what the law and GOV.UK say, with a finder.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Spouse or partner who lived there", "Takes over the tenancy (succession)"),
                  ("Inherited tenancy", "Ground 7 may be used"),
                  ("Ground 7 notice", "2 months"),
                  ("Time limit", "Usually within 12 months of the death")],
        "tool": """
<h2>Who takes over, and can I use Ground 7?</h2>
<div class="card">
<label for="tdjoint">Was the tenant who died the only tenant?</label>
<select id="tdjoint"><option value="sole">Yes, the only tenant</option><option value="joint">No, it was a joint tenancy</option></select>
<label for="tdspouse">Did their spouse, civil partner or cohabitee live there as their only or main home?</label>
<select id="tdspouse"><option value="no">No</option><option value="yes">Yes</option></select>
<label for="tdsucc">Had the tenant who died taken over or inherited the tenancy from someone else?</label>
<select id="tdsucc"><option value="no">No</option><option value="yes">Yes</option></select>
<label for="tdlive">Was the person who inherits the tenancy living there before the death?</label>
<select id="tdlive"><option value="no">No</option><option value="yes">Yes</option></select>
<button id="tdgo" type="button">Show me</button>
</div>
<div id="tdout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var G7=' GOV.UK says it is a mandatory ground, you must give 2 months\\u2019 notice, and you cannot usually start the process if 12 months has passed after the death.';
$('tdgo').addEventListener('click',function(){
  var h;
  if($('tdjoint').value==='joint'){h='<b>Joint tenancy.</b> The Act describes a joint tenant becoming the sole tenant \\u201cby survivorship\\u201d. Ground 7 is for a tenancy that is inherited, so check with the remaining tenant who now holds it.';}
  else if($('tdspouse').value==='yes'&&$('tdsucc').value==='no'){h='<b>Succession.</b> Section 17 says the tenancy vests in the spouse or civil partner (a cohabitee is treated the same). GOV.UK says you cannot use Ground 7 to evict a tenant who has succeeded in this way.';}
  else if($('tdlive').value==='no'){h='<b>Ground 7 can be used.</b> GOV.UK says that where a person inherits a tenancy and was not living there immediately before the death, you can use this ground.'+G7;}
  else if($('tdsucc').value==='yes'){h='<b>Ground 7 can be used.</b> GOV.UK says that if the person who inherited was living there, you can use it if the tenant who passed away had inherited the tenancy from someone else.'+G7;}
  else{h='<b>Ground 7 is not open on these answers</b> for a private tenancy. GOV.UK says that if the person who inherited was living there, you can use it only if the tenant who died had inherited the tenancy themselves, or for a \\u2018special tenancy\\u2019 such as social housing.';}
  $('tdout').innerHTML='<div class="result"><p>'+h+'</p><p>Our own step-by-step summary of section 17 and GOV.UK\\'s guidance. Not legal advice: a death in the home is a case where a solicitor is worth asking.</p></div>';
  $('tdout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>Succession by a spouse, civil partner or cohabitee</h2>
<ul>
<li>Section 17 of the Housing Act 1988 applies where "the sole tenant under an assured tenancy dies" and, "immediately before the death, the tenant's spouse or civil partner was occupying the dwelling-house" "as his or her only or principal home".</li>
<li>Then "the tenancy vests by virtue of this section in the spouse or civil partner" "(and, accordingly, does not devolve under the tenant's will or intestacy)".</li>
<li>"a person who was living with the tenant as if they were a married couple or civil partners" "is to be treated as the tenant's spouse or civil partner."</li>
<li>If more than one person qualifies, it goes to the one decided "by agreement or, in default of agreement, by the county court".</li>
<li>GOV.UK's guidance says: "You cannot use this ground to evict a tenant who has succeeded to a tenancy in this way."</li>
</ul>

<h2>Only one succession</h2>
<ul>
<li>Section 17 does not apply "if the tenant was himself a successor". A successor includes someone in whom "the tenancy became vested in him either by virtue of this section or under the will or intestacy of a previous tenant", and a joint tenant who "became the sole tenant by survivorship".</li>
</ul>

<h2>An inherited tenancy and Ground 7</h2>
<ul>
<li>Without a succession, the tenancy passes under the tenant's will or the rules on intestacy.</li>
<li>GOV.UK says: "In cases where a person inherits a tenancy and they were not living at the property" "immediately before the former tenant’s death, you can use this ground to try to evict them."</li>
<li>If they were living there, it says you can use it if "the tenant who passed away had inherited the tenancy from someone else", or for a 'special tenancy' such as social housing.</li>
<li>It says: "You must give 2 months’ notice before you can apply to the court for a possession order to evict the person." Ground 7 is one of the mandatory grounds.</li>
<li>It says: "You cannot usually start the process to evict the person if 12 months has passed after the death of your tenant."</li>
<li>Work out the dates with the <a href="../eviction-notice-checker/">eviction notice checker</a>, and see <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Be patient and kind in the first weeks: a family is grieving. Ask who is dealing with the estate before anything else.</li>
<li>Write down the date of death and diary 12 months from it.</li>
<li>Find out in writing who lived in the home as their main home, and whether the tenant had taken over the tenancy from someone else.</li>
</ul>

{shop.writing(SITE_ID, "../", "If you do give notice on Ground 7, write down the date of death, who you gave the notice to and how. The pack's Form 3A checklist and notice record cover that.", ["Checklist before you give Form 3A", "A record of how and when you gave a notice"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Rent, the deposit and belongings after a death.</b> The pages we read do not cover them. Ask whoever is dealing with the estate.</li>
<li><b>Ground 7 word for word.</b> We read GOV.UK's guidance on it, not the wording in Schedule 2 of the Act.</li>
<li><b>Whether the 12 months can run from a later date.</b> GOV.UK counts it from the death and says "usually".</li>
</ul>
""",
        "faq": [("What happens to a tenancy when the tenant dies?",
                 "If a spouse, civil partner or cohabitee lived there as their only or main home, section 17 of the Housing Act 1988 says the tenancy vests in them. Otherwise it passes under the tenant's will or intestacy."),
                ("Can a landlord evict someone who inherited a tenancy?",
                 "GOV.UK says you can use Ground 7 where a person inherits a tenancy and was not living there immediately before the former tenant's death, or in some other cases, with 2 months' notice."),
                ("How long does a landlord have to use Ground 7?",
                 "GOV.UK says you cannot usually start the process to evict the person if 12 months has passed after the death of your tenant."),
                ("Can a tenancy be passed on more than once?",
                 "Section 17 does not apply if the tenant who died was themselves a successor, for example if they had taken it over from a spouse or inherited it."),
                ("Can I use Ground 7 against a widow or widower who lived there?",
                 "GOV.UK says you cannot use this ground to evict a tenant who has succeeded to the tenancy as a spouse, civil partner or cohabitee who lived there.")],
        "sources": [(SRC_HA88_17, "legislation.gov.uk: Housing Act 1988, section 17"),
                    (SRC_GROUNDS, "GOV.UK: Grounds for possession, guidance for landlords and letting agents (updated 1 May 2026)")],
    },
    {
        "path": "subletting-and-assignment-landlord/",
        "short": "Subletting and swapping tenants",
        "card": "When a tenant wants to sublet, hand the tenancy to someone else or let part of the home: the term the law puts into every assured periodic tenancy, your consent, and when your own agreement takes over. With a checker.",
        "title": "Subletting and assigning a tenancy: does the tenant need your consent?",
        "desc": "For landlords in England: what section 15 of the Housing Act 1988 says about a tenant assigning the tenancy, subletting or parting with possession: the term implied into every assured periodic tenancy, the landlord's consent, why section 19 of the 1927 Act does not apply, and when the agreement's own term or a premium takes over. With a checker.",
        "h1": "Subletting and assigning: does the tenant need your consent?",
        "lead": "A tenant may want to sublet a room, let the whole home to someone else, or hand the tenancy over. The law puts a term into every assured periodic tenancy that says they cannot do any of these without your consent, unless your agreement deals with it in its own way. This page sets out what section 15 of the Housing Act 1988 says, with a checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Assign, sublet or part with possession", "Only with the landlord's consent"),
                  ("Section 19 of the 1927 Act", "Does not apply to this term"),
                  ("Your agreement has its own term", "That term applies instead"),
                  ("A premium was paid", "The implied term does not apply")],
        "tool": """
<h2>Which rule applies to my tenancy?</h2>
<div class="card">
<label for="slterm">Does your tenancy agreement (or another document) say whether the tenant may assign, sublet or part with possession?</label>
<select id="slterm"><option value="no">No, it says nothing about it</option><option value="yes">Yes, it bans it, or allows it, or allows it on conditions</option></select>
<label for="slprem">Was the tenant asked to pay a premium for the tenancy (a sum on top of rent, such as a fee or a deposit over one-sixth of a year's rent)?</label>
<select id="slprem"><option value="no">No</option><option value="yes">Yes</option></select>
<button id="slgo" type="button">Show me</button>
</div>
<div id="slout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('slgo').addEventListener('click',function(){
  var h;
  if($('slterm').value==='yes'){h='<b>Your agreement\\'s own term applies.</b> Section 15(3) says the implied term does not apply where there is a provision, whether in the tenancy or not, that bans or permits assigning, subletting or parting with possession.';}
  else if($('slprem').value==='yes'){h='<b>The implied term does not apply.</b> Section 15(3) says it does not apply if a premium is required on the grant or renewal of the tenancy. Get advice on what rules apply instead.';}
  else{h='<b>The tenant needs your consent.</b> Section 15(1) implies a term that, except with your consent, the tenant shall not assign the tenancy, or sublet or part with possession of all or part of the home. Section 19 of the Landlord and Tenant Act 1927 does not apply to that term.';}
  $('slout').innerHTML='<div class="result"><p>'+h+'</p><p>Our own summary of section 15 of the Housing Act 1988. Not legal advice.</p></div>';
  $('slout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The term the law puts in</h2>
<ul>
<li>Section 15(1) says "it shall be an implied term of every assured tenancy which is a periodic tenancy" that "except with the consent of the landlord, the tenant shall not" "assign the tenancy (in whole or in part)" or "sub-let or part with possession of the whole or any part of the dwelling-house let on the tenancy."</li>
<li>Since 1 May 2026 private tenancies in England are periodic, so this covers them unless one of the exceptions below applies.</li>
</ul>

<h2>Your consent</h2>
<ul>
<li>Section 15(2) says section 19 of the Landlord and Tenant Act 1927, on "consents to assign not to be unreasonably withheld", "shall not apply to a term which is implied into an assured tenancy by subsection (1) above."</li>
<li>The section itself sets no test for when you may refuse.</li>
</ul>

<h2>When your agreement takes over</h2>
<ul>
<li>Section 15(3) says the implied term does not apply if "there is a provision (whether contained in the tenancy or not) under which the tenant is prohibited" "(whether absolutely or conditionally) from assigning or sub-letting or parting with possession" "or is permitted (whether absolutely or conditionally) to assign, sub-let or part with possession."</li>
<li>It also does not apply if "a premium is required to be paid on the grant or renewal of the tenancy." A premium includes "any fine or other like sum", and a deposit "other than one which does not exceed one-sixth of the annual rent".</li>
<li>legislation.gov.uk shows some words of section 15(3) as removed from 1 May 2026 by the Renters' Rights Act 2025, "for specified purposes".</li>
</ul>

<h2>If you do say yes</h2>
<ul>
<li>A tenant who sublets becomes a landlord to the subtenant. The checks on <a href="../right-to-rent-checks/">right to rent</a> and the rules on <a href="../hmo-licence-landlords/">HMO licences</a> may then matter, depending on who lives there.</li>
<li>For a lodger in your own home, see <a href="../renting-a-room-to-a-lodger/">renting a room to a lodger</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Read your agreement first: if it has its own clause on subletting, that clause is what counts.</li>
<li>Give any consent, or refusal, in writing, naming the person and the part of the home.</li>
<li>A deposit is capped at 5 weeks' rent for most homes (see <a href="../tenancy-deposit-protection-rules/">deposit rules</a>), which is less than one-sixth of a year's rent, so a normal deposit is not a premium. That is our own reading.</li>
</ul>

{shop.writing(SITE_ID, "../", "Put any consent to subletting in writing and keep it with your letting papers. The pack's letting checklists help you keep those papers in order.", ["Advert and offers checklist for the ban on bidding wars", "Money before move-in: what you can and cannot take"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Whether a lodger counts.</b> Section 15 speaks of subletting and parting with possession. It does not mention lodgers, and we have not read a court case on it.</li>
<li><b>What to do about subletting without consent.</b> Section 15 does not say. Breaking a term of the tenancy is a ground for possession: see <a href="../breach-of-tenancy-eviction/">breach of tenancy</a>.</li>
</ul>
""",
        "faq": [("Can my tenant sublet without my permission?",
                 "Not under the term section 15 of the Housing Act 1988 puts into every assured periodic tenancy: except with the landlord's consent, the tenant shall not sublet or part with possession of all or part of the home."),
                ("Do I have to be reasonable about consent to sublet?",
                 "Section 15(2) says section 19 of the Landlord and Tenant Act 1927, which stops consent being unreasonably withheld, does not apply to the implied term."),
                ("What if my tenancy agreement has its own subletting clause?",
                 "Section 15(3) says the implied term does not apply where there is a provision that bans or permits assigning, subletting or parting with possession."),
                ("Can a tenant hand their tenancy to someone else?",
                 "That is assigning the tenancy. Under the implied term in section 15 they cannot do it without the landlord's consent."),
                ("Is a deposit a premium?",
                 "Section 15(4) says a deposit counts as a premium unless it does not exceed one-sixth of the annual rent.")],
        "sources": [(SRC_HA88_15, "legislation.gov.uk: Housing Act 1988, section 15")],
    },
    {
        "path": "recover-unpaid-rent-money-claim/",
        "short": "Getting unpaid rent back through the court",
        "card": "When a tenant (or a former tenant) owes you rent: what GOV.UK says about a court claim for money, the court fee for each amount, interest, mediation, and what you can do if they still do not pay. With a fee finder.",
        "title": "Recovering unpaid rent: a court claim for money",
        "desc": "For landlords in England: what GOV.UK says about making a court claim for rent a tenant owes you: try a letter and mediation first, the court fee table, interest usually at 8%, what happens if the tenant does not respond, and the ways the court can collect payment. With a fee finder.",
        "h1": "Recovering unpaid rent: a court claim for money",
        "lead": "If a tenant owes you rent, you can ask a county court to order them to pay, including after they have moved out. This is separate from asking the court for the home back. This page sets out what GOV.UK says about the claim, the fee and what happens next, with a fee finder.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Who can claim", "Anyone owed money by a person or business"),
                  ("Fee for up to £300", "£35"),
                  ("Fee for £5,000.01 to £10,000", "£455"),
                  ("Interest", "Usually 8%, if you include it in the claim")],
        "tool": """
<h2>What would the court fee be?</h2>
<div class="card">
<label for="mcamt">How much rent is owed, in pounds?</label>
<input id="mcamt" type="number" min="1" step="0.01" inputmode="decimal" value="1200">
<button id="mcgo" type="button">Find the fee</button>
</div>
<div id="mcout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var B=[[300,'\\u00a335'],[500,'\\u00a350'],[1000,'\\u00a370'],[1500,'\\u00a380'],[3000,'\\u00a3115'],[5000,'\\u00a3205'],[10000,'\\u00a3455']];
$('mcgo').addEventListener('click',function(){
  var a=parseFloat($('mcamt').value), h;
  if(!isFinite(a)||a<=0){h='<p>Enter the amount owed.</p>';}
  else{
    var f=null;for(var i=0;i<B.length;i++){if(a<=B[i][0]){f=B[i][1];break;}}
    if(!f){f=a<=200000?'5% of the claim (\\u00a3'+(Math.round(a*5)/100).toLocaleString('en-GB',{minimumFractionDigits:2})+')':'\\u00a310,000';}
    h='<p><b>Court fee: '+f+'</b> on GOV.UK\\'s table for a claim of \\u00a3'+a.toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2})+'.</p>';
    h+='<p>'+(a<10000?'GOV.UK\\'s page for landlords says a claim for less than \\u00a310,000 means you\\'ll need to attend mediation.':(a>10000?'GOV.UK\\'s page for landlords says that for more than \\u00a310,000 the court may offer you mediation.':'GOV.UK\\'s page for landlords covers less than and more than \\u00a310,000, and does not say which applies to exactly \\u00a310,000.'))+'</p>';
    h+='<p>If you claim interest, it goes into the amount claimed, which can change the fee. GOV.UK says the fee is calculated for you if you claim online.</p>';
  }
  h+='<p>Our own reading of GOV.UK\\'s fee table, read on 2 December 2026. Check the fee when you claim. Not legal advice.</p>';
  $('mcout').innerHTML='<div class="result">'+h+'</div>';
  $('mcout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What a court claim is</h2>
<ul>
<li>GOV.UK says: "You can apply to a county court to claim money you're owed by a person or business." It "often used to be known as taking someone to a 'small claims court'."</li>
<li>Its page for landlords says: "You can make a court claim if your tenant owes you money. For example: your tenant has not paid you rent".</li>
<li>A money claim gets you a court order to pay. It does not end the tenancy: for that, see <a href="../rent-arrears-eviction/">eviction for rent arrears</a>.</li>
</ul>

<h2>Before you claim</h2>
<ul>
<li>GOV.UK's page for landlords says: "You can often sort out disputes with your tenant without going to court:" speak to the tenant, write a formal letter, and "Use a mediation service, which is usually cheaper and quicker than going to court."</li>
<li>It says that if the claim is for "less than £10,000, you'll need to attend mediation", and for "more than £10,000, the court may offer you mediation".</li>
</ul>

<h2>The court fee</h2>
<div class="tablewrap"><table>
<tr><th>Amount claimed</th><th>Fee</th></tr>
<tr><td>Up to £300</td><td>£35</td></tr>
<tr><td>£300.01 to £500</td><td>£50</td></tr>
<tr><td>£500.01 to £1,000</td><td>£70</td></tr>
<tr><td>£1,000.01 to £1,500</td><td>£80</td></tr>
<tr><td>£1,500.01 to £3,000</td><td>£115</td></tr>
<tr><td>£3,000.01 to £5,000</td><td>£205</td></tr>
<tr><td>£5,000.01 to £10,000</td><td>£455</td></tr>
<tr><td>£10,000.01 to £200,000</td><td>5% of the claim</td></tr>
<tr><td>More than £200,000</td><td>£10,000</td></tr>
</table></div>
<ul>
<li>From GOV.UK's fees page, read on 2 December 2026. It says: "The fee will be calculated for you if you make your claim online."</li>
</ul>

<h2>Interest</h2>
<ul>
<li>GOV.UK says: "You may be able to claim interest on the money you're owed." "If you want to claim interest, you must include it in your claim." "The rate is usually 8%."</li>
<li>"If you're making a claim online, interest will be calculated for you."</li>
</ul>

<h2>After you claim</h2>
<ul>
<li>GOV.UK says the tenant "must respond to your claim", and you will be told the date they need to respond by.</li>
<li>If they do not respond, "You can ask the court to order the defendant to pay."</li>
<li>"You might have to go to a court hearing if: the defendant says they do not owe you any money".</li>
</ul>

<h2>If they still do not pay</h2>
<ul>
<li>GOV.UK says: "You can ask the court to collect payment from the person or business who owes you money (the 'debtor') if they do not pay you after receiving the court order."</li>
<li>The ways it lists include bailiffs, taking money from wages, taking money from a bank account and a charge on property they own. "You must pay a court fee when you ask the court to collect the payment."</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Keep a running log of rent due, rent paid and every letter you send. A clear record makes the amount easy to prove.</li>
<li>Take any deposit deduction through the deposit scheme first (see <a href="../deposit-deductions-and-disputes/">deposit deductions</a>), and claim only what is still owed.</li>
<li>Send a final letter with a date before you claim. It is fair to the tenant and may get you paid without a fee.</li>
</ul>
<p>These tips are our own, not from GOV.UK.</p>

{shop.writing(SITE_ID, "../", "A court claim goes better with a clear record of what was owed and when you asked for it. The pack's arrears letters and log are made for that.", ["Three letters, from a friendly reminder to the last one before a notice", "Arrears log in Excel that works out the 3 months' rent test for you"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A time limit.</b> The GOV.UK pages we read do not say how long you have to claim.</li>
<li><b>How many days the tenant has to respond.</b> GOV.UK says you will be told the date.</li>
<li><b>Whether you get the fee back.</b> The pages we read do not say.</li>
</ul>
""",
        "faq": [("Can I take a former tenant to court for unpaid rent?",
                 "GOV.UK says you can apply to a county court to claim money you are owed by a person, and its page for landlords gives unpaid rent as an example."),
                ("How much does a court claim for unpaid rent cost?",
                 "It depends on the amount: for example £70 for £500.01 to £1,000, £205 for £3,000.01 to £5,000 and £455 for £5,000.01 to £10,000, on GOV.UK's fee table read on 2 December 2026."),
                ("Can I claim interest on rent arrears?",
                 "GOV.UK says you may be able to claim interest, you must include it in your claim, and the rate is usually 8%."),
                ("Do I have to try mediation?",
                 "GOV.UK's page for landlords says a claim for less than £10,000 means you will need to attend mediation."),
                ("What if the tenant does not pay after the court order?",
                 "GOV.UK says you can ask the court to collect payment, for example through bailiffs or by taking money from wages, and you must pay a court fee to do so.")],
        "sources": [(SRC_MCOL, "GOV.UK: Make a court claim for money"),
                    (SRC_MCOL_FEES, "GOV.UK: Make a court claim for money, fees"),
                    (SRC_MCOL_INT, "GOV.UK: Make a court claim for money, interest"),
                    (SRC_MCOL_AFTER, "GOV.UK: Make a court claim for money, after you make your claim"),
                    (SRC_MCOL_ENF, "GOV.UK: Make a court claim for money, enforce a judgment"),
                    (SRC_LET_DISPUTES, "GOV.UK: Renting out your property, settling disputes")],
    },
    {
        "path": "data-protection-fee-for-landlords/",
        "short": "The data protection fee for landlords",
        "card": "Most landlords who choose tenants, take references or keep tenancy agreements on a computer must pay the ICO a yearly fee: who has to pay, how much, the fine for not paying, and when a fully managed let may be exempt. With a checker.",
        "title": "Do landlords need to pay the ICO data protection fee?",
        "desc": "For landlords in England: what the Information Commissioner's Office (ICO) says about landlords and the data protection fee: when a landlord must pay, the £52 and £78 tiers, £5 off by Direct Debit, paying every year, fines of up to £4,000, and when a fully managed let falls under the accounts and records exemption. With a checker.",
        "h1": "Do landlords need to pay the data protection fee?",
        "lead": "When you choose a tenant, take references or keep a tenancy agreement on a computer, you are handling people's personal information. The Information Commissioner's Office (ICO) says this usually means paying it a small yearly fee. This page sets out what the ICO says, with a checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Smallest fee (tier 1)", "£52 a year"),
                  ("Tier 2", "£78 a year"),
                  ("Paying by Direct Debit", "£5 off"),
                  ("Not paying when you should", "Fine of up to £4,000")],
        "tool": """
<h2>Do I need to pay?</h2>
<div class="card">
<label for="icoagent">Who deals with your tenants?</label>
<select id="icoagent">
<option value="me">I do some of it myself (choosing tenants, references, credit checks or tenancy agreements)</option>
<option value="agent">A letting agent does all of it, and I only get a monthly statement and the rent</option>
</select>
<label for="icocopies">Do you keep a list of possible tenants, decide who rents, or receive tenancy agreements by email or as files?</label>
<select id="icocopies"><option value="no">No</option><option value="yes">Yes</option></select>
<button id="icogo" type="button">Check</button>
</div>
<div id="icoout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('icogo').addEventListener('click',function(){
  var h;
  if($('icoagent').value==='me'||$('icocopies').value==='yes'){
    h='<p><b>You probably need to pay.</b> The ICO says producing tenancy agreements, credit checks on possible tenants and taking references would require you to pay, and so would choosing tenants or receiving electronic copies of tenancy agreements.</p><p>For most landlords that is tier 1: \\u00a352 a year, or \\u00a347 by Direct Debit (our own sum from the ICO\\'s \\u00a35 off).</p>';
  } else {
    h='<p><b>You may be exempt.</b> The ICO says that where you only receive a monthly statement and rent, this would fall under the accounts and records exemption.</p>';
  }
  h+='<p>Check with the ICO\\'s own self-assessment before you pay. Our own reading of the ICO\\'s pages, not legal advice.</p>';
  $('icoout').innerHTML='<div class="result">'+h+'</div>';
  $('icoout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What the ICO says about landlords</h2>
<ul>
<li>The ICO's questions for the property sector ask: "I'm a landlord – do I need to pay?"</li>
<li>Its answer: "If you are processing personal data for the purpose of producing tenancy agreements/contracts, performing credit checks via a credit reference agency on prospective tenants and obtaining references." "This would require you to pay a data protection fee."</li>
<li>It adds: "renting out a property is like running a small business".</li>
</ul>

<h2>When an agent manages the let</h2>
<ul>
<li>The ICO says that where a letting agent manages the let and "you only receive a monthly statement and rent, this would fall under the accounts and records exemption".</li>
<li>But "if as a landlord you create a database of potential tenants, make any decision to which tenant can rent your property and/or you receive electronic copies of tenancy agreements then payment of fee is required."</li>
</ul>

<h2>How much it costs</h2>
<div class="tablewrap"><table>
<tr><th>Tier</th><th>Who</th><th>Fee</th></tr>
<tr><td>Tier 1</td><td>A turnover of up to £632,000, or no more than 10 staff</td><td>£52</td></tr>
<tr><td>Tier 2</td><td>A turnover of up to £36 million, or no more than 250 staff</td><td>£78</td></tr>
<tr><td>Tier 3</td><td>Everyone else</td><td>£3,763</td></tr>
</table></div>
<ul>
<li>From the ICO's questions on paying the fee, read on 2 December 2026. It says: "The cost is reduced by £5 if you pay by direct debit."</li>
<li>It is paid every year: "You need to renew your data protection fee each year, or tell the ICO if your registration is no longer required."</li>
<li>"Separate fees must be paid for each company individually if it is a data controller."</li>
</ul>

<h2>If you should pay and do not</h2>
<ul>
<li>The ICO says: "If you need to pay and do not pay, you could be fined up to £4,000."</li>
<li>"Fines range from £400 to £4,000."</li>
</ul>

<h2>Checking and paying</h2>
<ul>
<li>The ICO has a free self-assessment to see whether you need to pay. It says: "If you need to pay, please visit ico.org.uk/fee."</li>
<li>For a first payment it says to complete the online application first, and that "It takes about 15 minutes."</li>
<li>Pay only on the ICO's own website.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Keep tenant information only as long as you need it, and lock away paper copies of references and ID checks.</li>
<li>Put your yearly renewal date in the same diary as your gas safety and deposit dates.</li>
</ul>
<p>These tips are our own, not from the ICO.</p>

{shop.writing(SITE_ID, "../", "The fee is one of the jobs to sort before a new let. The pack's letting checklists help you keep the rest of the move-in paperwork in order.", ["Money before move-in: what you can and cannot take", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>The charity fee.</b> One ICO page says a registered charity pays the lowest tier of £40, while the ICO's questions on paying give £52 for tier 1. We have not shown the £40.</li>
<li><b>Changes ahead.</b> The ICO's small business page says its guidance is under review because of the Data (Use and Access) Act.</li>
</ul>
""",
        "faq": [("Do landlords have to pay the ICO data protection fee?",
                 "The ICO says processing personal data to produce tenancy agreements, run credit checks on prospective tenants and take references would require you to pay a data protection fee."),
                ("How much is the data protection fee for a landlord?",
                 "On the ICO's pages read on 2 December 2026, tier 1 is £52 a year and tier 2 is £78, with £5 off if you pay by Direct Debit."),
                ("What is the fine for not paying the data protection fee?",
                 "The ICO says you could be fined up to £4,000, and that fines range from £400 to £4,000."),
                ("Do I need to pay if a letting agent manages everything?",
                 "The ICO says that if you only receive a monthly statement and rent, this would fall under the accounts and records exemption. Choosing tenants or receiving electronic copies of tenancy agreements means the fee is required."),
                ("Is the data protection fee paid every year?",
                 "Yes. The ICO says you need to renew it each year, or tell the ICO if your registration is no longer required.")],
        "sources": [(SRC_ICO_RE, "ICO: Paying a data protection fee, real estate sector"),
                    (SRC_ICO_FAQ, "ICO: Data protection fee, payment and online registration questions"),
                    (SRC_ICO_SMALL, "ICO: Data protection fee, what you need to do"),
                    (SRC_ICO_FEE, "ICO: Data protection fee")],
    },
    {
        "path": "disabled-tenants-reasonable-adjustments/",
        "short": "Disabled tenants: reasonable adjustments",
        "card": "When a disabled tenant asks for a change: what the Equality Act 2010 says a landlord must consider, the small changes that do not count as altering a physical feature, who pays, and a tenant's request to make an improvement. With a checker.",
        "title": "Disabled tenants: a landlord's duty to make reasonable adjustments",
        "desc": "For landlords in England: what the Equality Act 2010 says when a disabled tenant asks for a change: the duty on request under Schedule 4, changing a term of the letting, auxiliary aids, why removing or altering a physical feature is never required (and what does not count as one), not charging the tenant, and section 190 on a tenant's request to make an improvement. With a checker.",
        "h1": "Disabled tenants: reasonable adjustments",
        "lead": "If a disabled tenant asks you for a change, such as a different way of paying, a term of the agreement relaxed, or a new door entry system, the Equality Act 2010 may require you to take reasonable steps. This page sets out what the Act says, with a checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("When the duty starts", "When the tenant (or someone for them) asks"),
                  ("Removing or altering a physical feature", "Never required"),
                  ("A tap, door handle, door bell or sign", "Not a physical feature for this rule"),
                  ("Charging the tenant for it", "Not allowed, unless the law says otherwise")],
        "tool": """
<h2>What does the Act say about my tenant's request?</h2>
<div class="card">
<label for="eqreq">What has the disabled tenant asked for?</label>
<select id="eqreq">
<option value="term">A change to a term of the tenancy, or to the way I do things</option>
<option value="aid">Something extra, such as an aid or a service</option>
<option value="small">A new tap, door handle, door bell, entry system, sign or a change of colour</option>
<option value="building">Building work that removes or alters a physical feature (for example a ramp or wider door)</option>
<option value="improve">They want to make an improvement themselves</option>
</select>
<button id="eqgo" type="button">Show me</button>
</div>
<div id="eqout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var A={
 term:'<b>You must consider it.</b> Under Schedule 4, once you receive a request, you must take such steps as it is reasonable to have to take to avoid the disadvantage. A term of the letting counts as one of your practices.',
 aid:'<b>You must consider it.</b> Once you receive a request, you must take reasonable steps to provide the auxiliary aid.',
 small:'<b>This can be a reasonable step.</b> Schedule 4 says replacing a tap or door handle, a door bell or door entry system, a sign or notice, or changing the colour of a surface does not count as altering a physical feature.',
 building:'<b>You do not have to do this yourself.</b> Schedule 4 says it is never reasonable for you to have to take a step which would involve the removal or alteration of a physical feature. If the tenant wants to do the work, see the last choice.',
 improve:'<b>Do not refuse without a good reason.</b> Under section 190, if consent is unreasonably withheld it is taken to have been given. If the tenant asked in writing and you refuse, you must give a written statement of the reason. A reasonable condition is allowed.'
};
$('eqgo').addEventListener('click',function(){
  $('eqout').innerHTML='<div class="result"><p>'+A[$('eqreq').value]+'</p><p>You cannot make the tenant pay your costs of complying with the duty (section 20(7)). Our own summary of the Equality Act 2010. Not legal advice.</p></div>';
  $('eqout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>When the duty applies</h2>
<ul>
<li>Schedule 4 to the Equality Act 2010 gives the duty to a "controller of let premises", which includes a landlord.</li>
<li>It applies only once you receive a request: the Act says the duty applies if "A receives a request from or on behalf of the tenant or a person entitled to occupy the premises".</li>
<li>You must then meet two of the requirements in section 20. The first is about where "a provision, criterion or practice of A's puts a disabled person at a substantial disadvantage". The third is about providing an auxiliary aid. In each case you must take the steps it is reasonable to have to take.</li>
<li>Schedule 4 says a provision, criterion or practice "includes a reference to a term of the letting."</li>
</ul>

<h2>Physical features</h2>
<ul>
<li>Schedule 4 says: "It is never reasonable for A to have to take a step which would involve the removal or alteration of a physical feature."</li>
<li>But some things do not count as altering a physical feature, including the "replacement of a tap or door handle", the "replacement, provision or adaptation of a door bell or door entry system", the "replacement or provision of a sign or notice" and "changes to the colour of a wall, door or any other surface."</li>
<li>If a term bans alterations and that puts the tenant at a disadvantage, you are "required to change the term only so far as is necessary to enable the tenant to make alterations".</li>
</ul>

<h2>Who pays</h2>
<ul>
<li>Section 20(7) says a person under the duty "is not (subject to express provision to the contrary) entitled to require a disabled person" to pay any of the costs of complying with it.</li>
</ul>

<h2>When the tenant wants to make an improvement</h2>
<ul>
<li>Section 190 applies where a disabled person lives in the home as their only or main home, the tenancy lets the tenant make improvements with your consent, and the tenant asks for consent to make a relevant improvement.</li>
<li>If the tenant asks in writing and you refuse, "the landlord must give the tenant a written statement of the reason why the consent was withheld".</li>
<li>"If the landlord's consent is unreasonably withheld, it must be taken to have been given."</li>
<li>A condition is allowed, but "If the landlord gives consent subject to a condition which is unreasonable, the consent must be taken to have been unreasonably withheld."</li>
<li>Section 190(8) says these rules apply only so far as the lease does not make similar provision.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Reply to every request in writing, with a date, and say what you will do and when.</li>
<li>If you cannot agree to something, say why, and offer what you can do instead.</li>
<li>Keep a copy of each request and your reply with your tenancy papers.</li>
</ul>
<p>These tips are our own, not from the Act.</p>

{shop.writing(SITE_ID, "../", "Requests from tenants come with dates to keep. The pack's key dates tracker keeps every tenancy's deadlines in one place.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Common parts.</b> The paragraphs of Schedule 4 on the common parts of a building (paragraphs 5 to 8) are shown on legislation.gov.uk as not yet in force.</li>
<li><b>What is reasonable.</b> The Act does not list what is reasonable for each request. The Equality and Human Rights Commission's guidance for letting agents did not open for our page reader, so it is not used here.</li>
<li><b>Changes waiting.</b> legislation.gov.uk lists changes from a 2025 Act still to be applied to these sections. None is in the paragraphs used here.</li>
</ul>
""",
        "faq": [("Do landlords have to make reasonable adjustments for disabled tenants?",
                 "Schedule 4 to the Equality Act 2010 puts a duty on a controller of let premises, once they receive a request from or for the tenant, to take reasonable steps, including changing a term of the letting or providing an auxiliary aid."),
                ("Do I have to put in a ramp or widen a door?",
                 "Schedule 4 says it is never reasonable for a landlord to have to take a step that involves removing or altering a physical feature. The tenant may ask to make an improvement themselves under section 190."),
                ("Is changing a door handle or door entry system a physical feature?",
                 "No. Schedule 4 says replacing a tap or door handle, or replacing, providing or adapting a door bell or door entry system, does not count as altering a physical feature."),
                ("Can I charge a disabled tenant for an adjustment?",
                 "Section 20(7) says you are not entitled to require the disabled person to pay any of your costs of complying with the duty, unless the law expressly says otherwise."),
                ("Can I refuse a disabled tenant's request to make an improvement?",
                 "Section 190 says unreasonably withheld consent is taken to have been given, and if the tenant asked in writing you must give a written statement of the reason for a refusal.")],
        "sources": [(SRC_EQA_SCH4, "legislation.gov.uk: Equality Act 2010, Schedule 4"),
                    (SRC_EQA_S20, "legislation.gov.uk: Equality Act 2010, section 20"),
                    (SRC_EQA_S190, "legislation.gov.uk: Equality Act 2010, section 190")],
    },
    {
        "path": "fit-for-human-habitation-landlord/",
        "short": "Homes fit to live in: a landlord's duty",
        "card": "For landlords: what the Homes (Fitness for Human Habitation) Act 2018 asks of you, the ten things a court looks at, when you are not responsible, how long you have to put a problem right, and what a court can order. With a checker.",
        "title": "Fit for human habitation: what a landlord in England must do",
        "desc": "For landlords in England: GOV.UK's guide to the Homes (Fitness for Human Habitation) Act 2018. Which tenancies it covers, what makes a home unfit, the exceptions, a reasonable time to fix a hazard, 24 hours' written notice of a visit, and compensation. With a checker.",
        "h1": "Homes fit to live in: a landlord's duty",
        "lead": "Your rented home must be fit to live in on the day the tenancy starts and for as long as it lasts. If it is not, the tenant can take you to court. This page sets out what GOV.UK's guide for landlords says, with a checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("When the home must be fit", "At the start of the tenancy and throughout"),
                  ("When you become responsible", "When the tenant makes you aware of the hazard"),
                  ("Time to put it right", "A reasonable time: no number of days is given"),
                  ("Notice before you visit", "At least 24 hours, in writing")],
        "tool": """
<h2>Am I responsible for this problem?</h2>
<div class="card">
<label for="ffwhat">What best describes the problem?</label>
<select id="ffwhat">
<option value="home">A problem in the home that the tenant has told me about</option>
<option value="common">A hazard in the shared parts of a block of flats or a shared house (HMO)</option>
<option value="tenant">The tenant's own behaviour caused it</option>
<option value="goods">The tenant's own belongings caused it</option>
<option value="storm">A fire, storm or flood completely beyond my control caused it</option>
<option value="consent">I need someone else's permission to fix it (a freeholder, or planning permission)</option>
<option value="lodger">The person is a lodger or has a licence, not a tenancy</option>
</select>
<button id="ffgo" type="button">Show me</button>
</div>
<div id="ffout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var A={
 home:'<b>Likely yours to put right.</b> The guide says the landlord is responsible from when the tenant makes them aware of the hazard, and then has a reasonable amount of time to deal with it. It gives no number of days. A court decides what was reasonable.',
 common:'<b>Likely yours, and at once.</b> The guide says a hazard in the common parts of a block of flats or an HMO would make the landlord immediately liable. If a freeholder looks after those parts, the guide strongly advises telling the freeholder as soon as possible.',
 tenant:'<b>The guide lists this as an exception.</b> A landlord is not required to remedy unfitness when the problem is caused by tenant behaviour. Keep a record of what you found and why you think so.',
 goods:'<b>The guide lists this as an exception.</b> A landlord is not required to remedy unfitness when the problem is caused by the tenant\\'s own possessions.',
 storm:'<b>The guide lists this as an exception.</b> It covers events like fires, storms and floods which are completely beyond the landlord\\'s control.',
 consent:'<b>An exception only if you have really tried.</b> The guide lists not being able to get consent, such as planning permission or a freeholder\\'s permission, and says there must be evidence of reasonable efforts to gain permission. Keep copies of every request you make.',
 lodger:'<b>The Act does not cover this.</b> The guide says the Act does not cover people who have licences to occupy instead of tenancy agreements, which may include lodgers.'
};
$('ffgo').addEventListener('click',function(){
  $('ffout').innerHTML='<div class="result"><p>'+A[$('ffwhat').value]+'</p><p>Our own summary of GOV.UK\\'s guide for landlords. A court decides whether a home is fit. Not legal advice.</p></div>';
  $('ffout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What the law asks</h2>
<ul>
<li>GOV.UK's guide says "landlords must ensure that their property, including any common parts of the building, is fit for human habitation" at the beginning of the tenancy and throughout.</li>
<li>It says: "There are no new obligations for landlords under this Act". The Act lets a tenant go to court when a landlord does not meet duties that were already there.</li>
<li>The Act came into force on 20 March 2019. The guide says "from the 20 March 2020 the Act will apply to all periodic tenancies." Since 1 May 2026 private tenancies in England are periodic.</li>
<li>It does not cover everyone: "The Act does not cover people who have 'licences to occupy', instead of tenancy agreements." The guide says that may include lodgers.</li>
</ul>

<h2>What makes a home unfit</h2>
<p>The guide says the things a court looks at come from section 10 of the Landlord and Tenant Act 1985. They are whether:</p>
<ul>
<li>"the building has been neglected and is in a bad condition"</li>
<li>"the building is unstable"</li>
<li>"there's a serious problem with damp"</li>
<li>"it has an unsafe layout"</li>
<li>"there's not enough natural light"</li>
<li>"there's not enough ventilation"</li>
<li>"there is a problem with the supply of hot and cold water"</li>
<li>"there are problems with the drainage or the lavatories"</li>
<li>"it's difficult to prepare and cook food or wash up"</li>
<li>"or any of the 29 hazards set out in the Housing Health and Safety (England) Regulations 2005"</li>
</ul>
<p>The guide says: "It is for the courts to decide whether the dwelling is fit for human habitation." It also says a Housing Health and Safety Rating System (HHSRS) assessment is not necessary. For damp, see our page on <a href="../damp-and-mould-landlord-duties/">damp and mould</a>.</p>

<h2>When you are not responsible</h2>
<p>The guide says the landlord will not be required to put the problem right when:</p>
<ul>
<li>"the problem is caused by tenant behaviour"</li>
<li>it is caused by events like fires, storms and floods "which are completely beyond the landlord's control"</li>
<li>"the problem is caused by the tenants' own possessions"</li>
<li>the landlord has not been able to get consent, such as planning permission or a freeholder's permission. The guide adds: "There must be evidence of reasonable efforts to gain permission"</li>
<li>the tenant is not an individual, for example a council or a housing association</li>
</ul>

<h2>How long you have</h2>
<ul>
<li>"The landlord is considered responsible from when he or she is made aware of the hazard by the tenant."</li>
<li>"The landlord will then have a reasonable amount of time to deal with this hazard, which will depend on the circumstances."</li>
<li>Shared parts are different: the guide says a hazard in the common parts of a block of flats or an HMO "would make the landlord immediately liable."</li>
<li>"It is for the court to decide whether the landlord dealt with the hazard in a reasonable time."</li>
</ul>

<h2>Visiting the home</h2>
<ul>
<li>The guide says "the landlord should give at least 24 hours' written notice to the tenants" and the visit should be at a reasonable time of day.</li>
<li>"In an emergency the landlord may be entitled to enter the property on shorter notice."</li>
<li>If the tenant will not let you in, the guide says "landlords should seek legal advice and keep a record of all attempts they have made to contact the tenant." See our page on <a href="../landlord-access-to-property/">a landlord's access to the home</a>.</li>
</ul>

<h2>What a court can order</h2>
<ul>
<li>The court can make the landlord do the work needed, and can "make the landlord pay compensation to their tenant".</li>
<li>"Currently there are no specified limits on the level of compensation that can be awarded". The guide says you may also be ordered to pay the tenant's legal costs.</li>
<li>The council can still use its own powers as well. See our page on <a href="../improvement-notice-landlord/">improvement notices</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Write down the date and time of every report from a tenant, and reply in writing the same day if you can.</li>
<li>Tell the tenant what you will do and by when, then write down the day the work was done.</li>
<li>Keep photos from before and after the work, and copies of any request you made to a freeholder.</li>
</ul>
<p>These tips are our own, not from GOV.UK's guide.</p>

{shop.writing(SITE_ID, "../", "The guide gives no number of days, so a court looks at what you did and when. The pack has no repair letter. Its key dates tracker can hold the day each problem was reported, the day you visited and the day the work was done, for every tenancy.", ["Key dates tracker for all your tenancies, in Excel"])}

<h2>What the official page does not say</h2>
<ul>
<li><b>A number of days.</b> The guide gives no fixed time to fix a problem, only "a reasonable amount of time".</li>
<li><b>The 29 hazards.</b> They are not listed in the guide. They are in the Housing Health and Safety (England) Regulations 2005.</li>
<li><b>Section 21.</b> The guide was published on 6 March 2019 and still talks about section 21 "no fault" notices. Those ended for private tenancies on 1 May 2026, so that part of the guide is out of date.</li>
<li><b>Awaab's Law.</b> The guide does not mention it. Our page on <a href="../tenant-repair-request/">repair requests</a> says where that stands for private renting.</li>
</ul>
""",
        "faq": [("What does fit for human habitation mean for a landlord?",
                 "GOV.UK's guide says landlords must ensure the property, including any common parts of the building, is fit for human habitation at the beginning of the tenancy and throughout. A court looks at things such as serious damp, ventilation, natural light, water supply, drainage and the 29 hazards in the 2005 regulations."),
                ("How long does a landlord have to fix a problem?",
                 "The guide gives no number of days. It says the landlord is responsible from when the tenant makes them aware of the hazard, and then has a reasonable amount of time, which depends on the circumstances. A court decides whether the time taken was reasonable."),
                ("When is a landlord not responsible?",
                 "The guide lists problems caused by tenant behaviour, by the tenant's own possessions, or by events such as fires, storms and floods completely beyond the landlord's control, and cases where the landlord could not get a needed consent despite reasonable efforts."),
                ("What can a court order if a home is unfit?",
                 "The guide says a court can make the landlord do the necessary works and pay compensation to the tenant, that there are currently no specified limits on the compensation, and that the landlord may be ordered to pay the tenant's legal costs."),
                ("Does the Act cover lodgers?",
                 "The guide says the Act does not cover people who have licences to occupy instead of tenancy agreements, and that this may include lodgers.")],
        "sources": [(SRC_FFHH, "GOV.UK: Guide for landlords: Homes (Fitness for Human Habitation) Act 2018 (published 6 March 2019, applies to England)")],
    },
    {
        "path": "belongings-left-by-tenant/",
        "short": "Belongings a tenant leaves behind",
        "card": "What the Torts (Interference with Goods) Act 1977 says about selling goods nobody collects: the written notice, the three months rule, the sale money and the court route. With a quick checker.",
        "title": "Belongings left behind by a tenant: what a landlord can do",
        "desc": "For landlords in England: what the Torts (Interference with Goods) Act 1977 says about goods nobody collects. The notice by recorded delivery, three months where money is owed, who gets the sale money, and what the Act does not say.",
        "h1": "Belongings a tenant leaves behind: what the law lets a landlord do",
        "lead": "A tenant has gone and left furniture, clothes or a car behind. They still belong to the tenant, so keeping them or selling them without following the law is a risk. One Act of Parliament sets out a way to sell goods that nobody collects: the Torts (Interference with Goods) Act 1977. This page sets out what it says, in its own words, and what it leaves out.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("The law", "Torts (Interference with Goods) Act 1977, section 12 and Schedule 1"),
                  ("Notice", "In writing, by registered letter or recorded delivery"),
                  ("How long", "A reasonable chance to collect; three months or more if money is owed for the goods"),
                  ("Sale money", "Belongs to the owner, less the costs of sale")],
        "tool": """
<h2>What does the Act say about my case?</h2>
<div class="card">
<label for="blwhat">What best describes it?</label>
<select id="blwhat">
<option value="known">The tenancy has ended and I have an address for the tenant</option>
<option value="lost">The tenancy has ended and I cannot find the tenant</option>
<option value="owed">The tenant owes me money for the goods (such as storage costs)</option>
<option value="dispute">The tenant disputes what I say they owe for the goods</option>
<option value="other">Some items may belong to someone else</option>
<option value="bin">I want to throw the items away, not sell them</option>
<option value="live">I am not sure the tenancy has ended</option>
</select>
<label for="bldate">Day the notice is given (optional)</label>
<input id="bldate" type="date">
<button id="blgo" type="button">Show me</button>
</div>
<div id="blout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var M=['January','February','March','April','May','June','July','August','September','October','November','December'];
var A={
known:'<p><b>The Act lets you give a written notice that you intend to sell.</b> It must give your name and address, describe the goods, say where they are held, give the day on or after which you propose to sell, and state any money owed for the goods. It must go by registered letter or recorded delivery. The time you give must be a reasonable chance for the tenant to collect.</p>',
lost:'<p><b>The Act covers this.</b> If you have taken reasonable steps to trace or contact the tenant and failed, and you are reasonably satisfied the goods are theirs, the Act says you are entitled to sell. It does not say what steps are reasonable, so keep a record of every one you take.</p>',
owed:'<p><b>The time is at least three months.</b> Where money is owed for the goods and became due before the notice, the Act says the time between the notice and the sale day must be three months or more. The Act talks about money owed for the goods. It does not mention unpaid rent.</p>',
dispute:'<p><b>The Act stops you here.</b> You must not give the notice, or sell under it, while you know the tenant is questioning or refusing to pay what you claim for the goods because of a dispute about the goods. The Act also lets a court authorise a sale.</p>',
other:'<p><b>Take care.</b> The Act says a sale does not give the buyer good title against the real owner if the tenant did not in fact own the goods. Things on hire, or a housemate\\'s things, are not the tenant\\'s to lose.</p>',
bin:'<p><b>The Act does not say.</b> Section 12 gives a power to sell. It says nothing about throwing things away or giving them away. For anything that might have value, get advice first.</p>',
live:'<p><b>Sort that out first.</b> This Act is about goods, not about ending a tenancy. While a tenancy is still running, the tenant still has the right to live there and their things stay where they are. See our pages on a tenant\\'s notice to leave and on illegal eviction below.</p>'};
$('blgo').addEventListener('click',function(){
  var k=$('blwhat').value, h=A[k], v=$('bldate').value;
  if(v&&(k==='known'||k==='owed')){
    var p=v.split('-'), y=+p[0], m=+p[1]-1+3, d=+p[2];
    y+=Math.floor(m/12); m=m%12;
    var last=new Date(y,m+1,0).getDate(); if(d>last){d=last;}
    h+='<p>Three months from that day is <b>'+d+' '+M[m]+' '+y+'</b>. '+(k==='owed'?'The sale day in the notice should be no earlier than that.':'That only matters if money is owed for the goods. If none is, the Act asks for a reasonable chance to collect and gives no number of days.')+' Allow extra days for the post.</p>';
  }
  h+='<p>Our own summary of section 12 and Schedule 1. The Act does not mention landlords or tenants by name. Not legal advice.</p>';
  $('blout').innerHTML='<div class="result">'+h+'</div>';
  $('blout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>First: whose things are they?</h2>
<ul>
<li>Things a tenant leaves behind still belong to the tenant. The Act calls the person holding someone else's goods the "bailee" and the owner the "bailor".</li>
<li>The Act never uses the words landlord or tenant. Landlords commonly use it for belongings left behind, but that is how it is used in practice, not something the Act itself says.</li>
<li>Make sure the tenancy really has ended before touching anything. See <a href="../reply-to-tenant-notice-to-leave/">a tenant's notice to leave</a>, <a href="../possession-order-court-and-bailiffs/">possession orders and bailiffs</a> and <a href="../illegal-eviction-and-harassment-landlord/">illegal eviction and harassment</a>. That is our own caution, not from the Act.</li>
</ul>

<h2>When the power to sell applies (section 12)</h2>
<p>Section 12 applies to goods held by someone in three cases. In the Act's words:</p>
<ul>
<li>"the bailor is in breach of an obligation to take delivery of the goods"; or</li>
<li>the holder could impose such an obligation by giving notice, "but is unable to trace or communicate with the bailor"; or</li>
<li>the holder "can reasonably expect to be relieved of any duty to safeguard the goods on giving notice to the bailor, but is unable to trace or communicate with the bailor."</li>
</ul>
<p>The holder is then "entitled, as against the bailor, to sell the goods" if they are "reasonably satisfied that the bailor owns the goods" and one of two things is true:</p>
<ul>
<li>they have given the owner notice of their "intention to sell the goods", in the way Part II of Schedule 1 sets out; or</li>
<li>they have "failed to trace or communicate with the bailor with a view to giving him such a notice, after having taken reasonable steps for the purpose".</li>
</ul>

<h2>The notice of intention to sell (Schedule 1, Part II)</h2>
<p>The Act says the notice must:</p>
<ul>
<li>"specify the name and address of the bailee, and give sufficient particulars of the goods and the address or place where they are held";</li>
<li>"specify the date on or after which the bailee proposes to sell the goods"; and</li>
<li>"specify the amount, if any, which is payable by the bailor to the bailee in respect of the goods, and which became due before the giving of the notice."</li>
</ul>
<ul>
<li><b>How it is sent.</b> "The notice shall be in writing and shall be sent by post in a registered letter, or by the recorded delivery service."</li>
<li><b>Where it is sent.</b> For a person, the proper address is "the last known address of the person."</li>
<li><b>How long to give.</b> The time between the notice and the sale day must "afford the bailor a reasonable opportunity of taking delivery of the goods." The Act gives no number of days.</li>
<li><b>If money is owed for the goods.</b> Where an amount is owed for the goods and became due before the notice, "the said period shall be not less than three months."</li>
<li><b>If there is a dispute.</b> The holder must not give the notice, or sell, while they know that "because of a dispute concerning the goods, the bailor is questioning or refusing to pay all or any part of what the bailee claims to be due to him in respect of the goods."</li>
</ul>

<h2>The sale and the money</h2>
<ul>
<li>The seller is "liable to account to the bailor for the proceeds of sale, less any costs of sale". So the money, after the costs of selling, is the tenant's.</li>
<li>The account is worked out as if the seller "should have adopted the best method of sale reasonably available in the circumstances".</li>
<li>Where the notice was given, money owed for the goods that fell due before the notice "shall be deductible from the proceeds of sale."</li>
<li>"A sale duly made under this section gives a good title to the purchaser as against the bailor."</li>
<li>If the tenant did not in fact own the goods, a sale "shall not give a good title as against the owner".</li>
</ul>

<h2>Asking a court instead (section 13)</h2>
<ul>
<li>A holder who satisfies the court that they are entitled to sell under section 12, or would be if they had given the notice, can ask it to "authorise the sale of the goods subject to such terms and conditions, if any, as may be specified in the order".</li>
<li>The court may let the holder "deduct from the proceeds of sale any costs of sale and any amount due from the bailor to the bailee in respect of the goods", and may direct that what is left is paid into court for the owner.</li>
<li>In England and Wales "the court" means "the High Court or the county court".</li>
<li>The court's decision is "conclusive, as against the bailor, of the bailee's entitlement to sell the goods".</li>
</ul>

<h2>What the tenancy agreement says matters</h2>
<ul>
<li>The Act says: "This section, and Schedule 1 to this Act, have effect subject to the terms of the bailment."</li>
<li>It does not mention tenancy agreements. Our own reading is that a clause in the agreement about belongings left behind may change what applies, so read yours first. A clause that is unfair to the tenant may not stand: see <a href="../unfair-terms-tenancy-agreement/">unfair terms in a tenancy agreement</a>.</li>
</ul>

<h2>A simple way to do it</h2>
<ul>
<li>Take dated photos of every room and make a list of what was left.</li>
<li>Keep the items somewhere safe and dry while you try to reach the tenant.</li>
<li>Try every way you have to reach them: phone, email, a forwarding address, the guarantor, the letting agent. Write down each try and the date.</li>
<li>Send the written notice by recorded delivery and keep the proof of posting and a copy.</li>
<li>Give a clear day for collection and offer times to collect.</li>
<li>If you sell, keep the receipts and a note of the costs, and keep what is left for the tenant.</li>
</ul>
<p>These steps are our own, not from the Act.</p>

{shop.writing(SITE_ID, "../", "The Act asks for the notice in writing, sent by registered letter or recorded delivery, and a holder who cannot find the owner must have taken reasonable steps. The pack has no letter about belongings. Its reply to a tenant's notice to leave and its agreement to end the tenancy early put the leaving day in writing, and the key dates tracker can hold the day you sent the notice and the sale day.", ["Reply to a tenant's notice to leave", "Agreement to end the tenancy early", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the Act does not say</h2>
<ul>
<li><b>Landlords and tenants.</b> It does not name them. It does not say when a landlord becomes the holder of a former tenant's goods.</li>
<li><b>A number of days.</b> Unless money is owed for the goods, it gives no fixed time, only a reasonable opportunity to collect.</li>
<li><b>Unpaid rent.</b> It lets sums owed "in respect of the goods" come off the sale money. It does not say rent arrears can. To get unpaid rent back, see <a href="../recover-unpaid-rent-money-claim/">claiming unpaid rent through the court</a> and <a href="../deposit-deductions-and-disputes/">deposit deductions</a>.</li>
<li><b>Throwing things away.</b> It gives a power to sell. It says nothing about binning or giving away items.</li>
<li><b>Storage.</b> It does not say how or where goods must be kept.</li>
<li><b>What steps are reasonable</b> to trace someone. It does not list them.</li>
<li><b>A tenant who has died.</b> See <a href="../when-a-tenant-dies-landlord/">when a tenant dies</a>.</li>
<li>We found no GOV.UK guide for landlords on this. legislation.gov.uk shows section 12 and Schedule 1 as applying in England, Wales and Northern Ireland.</li>
</ul>
""",
        "faq": [("Can a landlord keep or sell belongings a tenant leaves behind?",
                 "The belongings still belong to the tenant. The Torts (Interference with Goods) Act 1977 gives a person holding someone else's uncollected goods a power to sell them after a written notice of intention to sell, or after reasonable steps to trace the owner have failed. The sale money, less the costs of sale, must be accounted for to the owner."),
                ("How long must a landlord keep a tenant's belongings?",
                 "The Act gives no fixed number of days. The time between the notice and the sale must give the owner a reasonable opportunity to collect the goods. If money is owed for the goods and became due before the notice, the time must be not less than three months."),
                ("How must the notice be sent?",
                 "Schedule 1 says the notice must be in writing and sent by post in a registered letter or by the recorded delivery service. For a person, the proper address is their last known address."),
                ("What must the notice say?",
                 "The name and address of the person holding the goods, enough detail of the goods and where they are held, the date on or after which they propose to sell, and any amount owed for the goods that became due before the notice."),
                ("Can a landlord take unpaid rent out of the sale money?",
                 "The Act lets the costs of sale come off, and sums owed in respect of the goods that fell due before the notice. It does not mention rent arrears."),
                ("What if the landlord cannot find the tenant?",
                 "The Act lets the holder sell if they have failed to trace or communicate with the owner after taking reasonable steps, and are reasonably satisfied the owner owns the goods. It does not list what steps are reasonable.")],
        "sources": [(SRC_TIG_12, "legislation.gov.uk: Torts (Interference with Goods) Act 1977, section 12"),
                    (SRC_TIG_SCH1, "legislation.gov.uk: Torts (Interference with Goods) Act 1977, Schedule 1"),
                    (SRC_TIG_13, "legislation.gov.uk: Torts (Interference with Goods) Act 1977, section 13")],
    },
    {
        "path": "tenant-refusing-access-gas-safety-check/",
        "short": "Tenant will not let the gas engineer in",
        "card": "For landlords: what HSE says to do when a tenant refuses access for the yearly gas safety check. No force, a notice, a letter, at least three attempts and a record of each. With a dates tool.",
        "title": "Tenant refusing access for the gas safety check: what a landlord must do",
        "desc": "For landlords in England: what the Health and Safety Executive says when a tenant will not let the gas engineer in. No forced entry, a notice left at the home, a letter, at least three attempts, and a record of every one. With a dates tool.",
        "h1": "When a tenant will not let the gas engineer in",
        "lead": "The yearly gas safety check is your duty, but you cannot do it if the tenant will not open the door. The Health and Safety Executive (HSE), which enforces the gas rules, says what it expects a landlord to do and what a landlord must never do. This page sets that out in HSE's own words, with a tool for the dates.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Force", "Never. HSE: you must not use force to enter"),
                  ("What you must show", "That you took all reasonable steps"),
                  ("Attempts", "HSE inspectors look for at least three"),
                  ("Records", "HSE strongly advises keeping all correspondence")],
        "tool": """
<h2>Work out your dates</h2>
<div class="card">
<label for="gadate">Day of the last gas safety check</label>
<input id="gadate" type="date">
<label for="gatries">Attempts made so far to get in for this check</label>
<select id="gatries">
<option value="0">None yet</option>
<option value="1">One</option>
<option value="2">Two</option>
<option value="3">Three or more</option>
</select>
<button id="gago" type="button">Show me</button>
</div>
<div id="gaout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
var M=['January','February','March','April','May','June','July','August','September','October','November','December'];
function add(y,m,d,n){m+=n;y+=Math.floor(m/12);m=((m%12)+12)%12;var last=new Date(y,m+1,0).getDate();if(d>last){d=last;}return [y,m,d];}
function say(a){return a[2]+' '+M[a[1]]+' '+a[0];}
$('gago').addEventListener('click',function(){
  var v=$('gadate').value, n=+$('gatries').value, h='';
  if(v){
    var p=v.split('-'), due=add(+p[0],+p[1]-1,+p[2],12), open=add(due[0],due[1],due[2],-2);
    var today=new Date(); today.setHours(0,0,0,0);
    var dd=new Date(due[0],due[1],due[2]);
    h+='<p>Twelve months from the last check is <b>'+say(due)+'</b>. The next check is due by then.</p>';
    h+='<p>HSE says a check done up to 2 months before that day keeps the same deadline date. Two months before is <b>'+say(open)+'</b>, so starting to book visits from then leaves time for more than one try.</p>';
    if(dd<today){h+='<p><b>That day has passed.</b> Keep trying, and keep the record of every attempt: it is what shows you took all reasonable steps.</p>';}
  } else {
    h+='<p>Add the day of the last check to see the dates.</p>';
  }
  if(n===0){h+='<p><b>Attempts: none yet.</b> Give notice of a visit in writing and keep a copy.</p>';}
  else if(n===1){h+='<p><b>Attempts: one.</b> HSE recommends leaving a notice at the home saying an attempt was made, with your contact details, and writing to the tenant to explain that the check is a legal requirement and is for their own safety.</p>';}
  else if(n===2){h+='<p><b>Attempts: two.</b> HSE says its inspectors will look for at least three attempts, including the notice and the letter. Offer the tenant the chance to arrange their own appointment.</p>';}
  else {h+='<p><b>Attempts: three or more.</b> That is the number HSE says its inspectors will look for, as long as they include the notice and the letter. HSE says it would in the end be for a court to decide whether what you did was reasonable. Do not use force. Keep every record, and get legal advice on what to do next.</p>';}
  h+='<p>The dates are our own sum from the 12 months and 2 months HSE gives. Not legal advice.</p>';
  $('gaout').innerHTML='<div class="result">'+h+'</div>';
  $('gaout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The duty stays yours</h2>
<ul>
<li>The Gas Safety (Installation and Use) Regulations 1998 say a landlord must have each gas appliance and flue checked for safety "at intervals of not more than 12 months since it was last checked for safety".</li>
<li>HSE says the check must be done by a Gas Safe registered engineer.</li>
<li>Regulation 36 says that nothing a tenant does or agrees to do counts when deciding whether the landlord has met the duty, "(except in so far as it relates to access to that gas fitting or flue for the purposes of such maintenance or checking)". So access is the one place where what the tenant does matters.</li>
<li>For the full timetable of gas and electrical checks, see <a href="../landlord-gas-and-electrical-safety/">gas and electrical safety</a>.</li>
</ul>

<h2>What you must never do</h2>
<ul>
<li>HSE says: "You must not use force to enter the property."</li>
<li>We read that as: no letting yourself in against the tenant's wishes and no changing locks to get the engineer in. See <a href="../landlord-access-to-property/">entering the home you let</a> and <a href="../illegal-eviction-and-harassment-landlord/">illegal eviction and harassment</a>.</li>
</ul>

<h2>What HSE expects you to do</h2>
<p>HSE says: "A landlord has to show that they took all reasonable steps to comply with the law." It recommends these actions:</p>
<ul>
<li>"leave the tenant a notice stating that an attempt was made to complete the gas safety check" and give your contact details;</li>
<li>"write to the tenant explaining that a safety check is a legal requirement" and that it is for the tenant's own safety;</li>
<li>"Give the tenant the opportunity to arrange their own appointment".</li>
</ul>
<ul>
<li><b>How many tries.</b> HSE's questions and answers for landlords say: "HSE inspectors will look for at least three attempts to complete the gas safety check, including the above suggestions". Its page on dealing with tenants says "repeated attempts" and gives no number.</li>
<li><b>Keep a record.</b> HSE "strongly advises that a record be kept of all correspondence with the tenants".</li>
<li><b>Who decides.</b> HSE says: "It would ultimately be for a court to decide if the action taken was reasonable depending upon the individual circumstances".</li>
</ul>

<h2>The tenancy agreement</h2>
<ul>
<li>HSE says: "The contract you make with your tenant should allow you access for any maintenance or safety check work that needs to be done."</li>
<li>It also says: "It is a good idea to include arrangements for access in the tenancy agreement."</li>
<li>A clause does not let you force your way in. HSE's line on force has no exception for what the agreement says.</li>
</ul>

<h2>Start early: the 2 months rule</h2>
<ul>
<li>HSE says that since 2018 a landlord can have the check carried out "up to 2 months before the date the check needs to be carried out but still retain the original deadline date".</li>
<li>So booking the first visit about two months before the deadline costs nothing, and leaves room for a second and third try before the date passes. That is our own suggestion, not HSE's.</li>
</ul>

<h2>Once the check is done</h2>
<ul>
<li>HSE says you must "issue a copy to each existing tenant within 28 days of the check being completed" and "issue a copy to any new tenants before they move in".</li>
<li>HSE says: "You must keep a record of the safety check for 2 years". The regulations put it another way: the record is kept "until there have been two further checks of the appliance or flue under this paragraph".</li>
</ul>

<h2>A simple way to do it</h2>
<ul>
<li>About two months before the deadline, write to the tenant with a day and a time, and offer to change it.</li>
<li>If nobody is in, leave a dated note at the home with your phone number and take a photo of it.</li>
<li>Write again. Say the check is a legal requirement and is for their safety, and ask them to ring the engineer to pick their own time.</li>
<li>Try at least three times, on different days and at different times of day.</li>
<li>Keep one list: the date of each letter, text, call and visit, what happened, and the engineer's own note of a missed visit.</li>
<li>If you still cannot get in, do not force entry. Take legal advice.</li>
</ul>
<p>These steps are our own, built on what HSE recommends.</p>

{shop.writing(SITE_ID, "../", "HSE recommends a notice left at the home, a letter to the tenant and a record of all correspondence, and its inspectors look for at least three attempts. The pack has no letter about gas access. Its record of how and when you gave a notice shows the kind of detail worth keeping for any notice or letter, and the key dates tracker holds the day each gas safety check is due for all your tenancies.", ["A record of how and when you gave a notice", "Key dates tracker for all your tenancies, in Excel"])}

<h2>What the HSE pages do not say</h2>
<ul>
<li><b>What to do when every attempt fails.</b> They do not mention going to court for access, an injunction or cutting off the gas. They say only that a court would decide whether the landlord's actions were reasonable.</li>
<li><b>A number of letters.</b> They give a number of attempts on one page (at least three) and none for letters or notices.</li>
<li><b>How much notice to give for a visit.</b> For that, see <a href="../landlord-access-to-property/">entering the home you let</a>.</li>
<li><b>A fixed penalty.</b> HSE's page says it gives gas safety a high priority and warns of "a substantial fine and/or a custodial sentence". It gives no figure.</li>
<li><b>Ending the tenancy.</b> They say nothing about a tenant's refusal as a reason to ask for the home back. See <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a> for the reasons the law allows.</li>
</ul>
""",
        "faq": [("Can a landlord force entry for a gas safety check?",
                 "No. The Health and Safety Executive says a landlord must not use force to enter the property. It says the landlord has to show that they took all reasonable steps to comply with the law."),
                ("How many times must a landlord try to get access for a gas safety check?",
                 "HSE's questions and answers for landlords say its inspectors will look for at least three attempts to complete the gas safety check, including leaving a notice and writing to the tenant. It says it would ultimately be for a court to decide if the action taken was reasonable."),
                ("What should a landlord do if a tenant refuses a gas safety check?",
                 "HSE recommends leaving the tenant a notice that an attempt was made, with contact details, writing to explain that the check is a legal requirement and is for the tenant's own safety, and giving the tenant the opportunity to arrange their own appointment. It strongly advises keeping a record of all correspondence."),
                ("Is the landlord still responsible if the tenant will not allow access?",
                 "The duty to have the check done stays with the landlord. Regulation 36 of the Gas Safety (Installation and Use) Regulations 1998 says nothing done by a tenant counts in deciding whether the landlord has met the duty, except in so far as it relates to access for maintenance or checking."),
                ("How early can a gas safety check be done?",
                 "HSE says a landlord can have the yearly check carried out up to 2 months before the date it is due and still keep the original deadline date."),
                ("Should the tenancy agreement mention access for gas checks?",
                 "HSE says the contract with the tenant should allow access for any maintenance or safety check work, and that it is a good idea to include arrangements for access in the tenancy agreement.")],
        "sources": [(SRC_HSE_GAS_FAQ, "HSE: Gas safety, landlords and letting agents (questions and answers)"),
                    (SRC_HSE_GAS_TENANTS, "HSE: Dealing with tenants"),
                    (SRC_GAS_REG_36, "legislation.gov.uk: Gas Safety (Installation and Use) Regulations 1998, regulation 36")],
    },
    {
        "path": "tenant-abandoned-property-landlord/",
        "short": "Tenant seems to have left without telling you",
        "card": "For landlords: is the tenancy over when a tenant disappears? What the law says about changing the locks, the 'abandonment notice' that never came into force, and the safe way to get the home back. With a checker.",
        "title": "Tenant abandoned the property? What a landlord can do (England)",
        "desc": "For landlords in England: a tenant has gone quiet and the home looks empty. Why the tenancy has not ended by itself, why changing the locks is a risk, and the lawful ways to get the home back. With a free checker.",
        "h1": "When a tenant seems to have left without telling you",
        "lead": "The rent has stopped, nobody answers and the home looks empty. It is tempting to change the locks and let it again. The law does not give a landlord that short cut: there is no abandonment notice in England, and taking a home back from someone who still lives there is a crime. This page sets out what the Acts say, with a checker for where you stand.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("Does the tenancy end by itself?", "No. The Housing Act 1988 lists how a landlord can end it"),
                  ("Abandonment notices", "Never came into force, and taken out of the law on 27 December 2025"),
                  ("Changing the locks", "A crime if the tenant still lives there"),
                  ("Safe routes", "The tenant agrees in writing, or a court order")],
        "tool": """
<h2>Check where you stand</h2>
<div class="card">
<label for="abword">What has the tenant told you?</label>
<select id="abword">
<option value="none">Nothing. I cannot reach them</option>
<option value="said">They said they have left, by phone, text or through someone else</option>
<option value="written">They have said in writing that they have left</option>
</select>
<label for="abkeys">Have you got the keys back?</label>
<select id="abkeys">
<option value="no">No</option>
<option value="yes">Yes, all of them</option>
</select>
<label for="abrent">Is the rent being paid?</label>
<select id="abrent">
<option value="yes">Yes</option>
<option value="no">No</option>
</select>
<button id="abgo" type="button">Show me</button>
</div>
<div id="about" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('abgo').addEventListener('click',function(){
  var w=$('abword').value,k=$('abkeys').value,r=$('abrent').value,big='',h='',warn=false;
  if(w==='written'&&k==='yes'){
    big='The tenant has told you in writing and given the keys back';
    h+='<li>This is the strongest position short of a court order: the tenant has acted to give the home up, and you can show it.</li>';
    h+='<li>Keep the message or letter, note the day the keys came back and who handed them over, and take dated photos of the home.</li>';
    h+='<li>If there is more than one tenant, check that every one of them has said so. Our reading: a home one joint tenant still lives in has not been given up.</li>';
    h+='<li>A short agreement to end the tenancy, signed by you and every tenant, puts the end date beyond doubt.</li>';
    h+='<li>Anything left behind is still theirs. See <a href="../belongings-left-by-tenant/">belongings a tenant leaves behind</a>.</li>';
  } else if(w==='none'){
    warn=true;
    big='Do not change the locks';
    h+='<li>The tenancy has not ended. The Housing Act 1988 says an assured tenancy cannot be brought to an end by the landlord except in the ways it lists, and an empty-looking home is not one of them.</li>';
    h+='<li>If the tenant turns out to be away (in hospital, working away, in prison, with family), taking the home back is a crime under the Protection from Eviction Act 1977 unless you can prove you believed, and had reasonable cause to believe, they had stopped living there.</li>';
    h+='<li>Try every way you have to reach them, and write down each try with its date.</li>';
    if(r==='no'){h+='<li>The rent has stopped, so the rent arrears route is open: letters, then a Form 3A notice, then the court. See <a href="../rent-arrears-steps-for-landlords/">unpaid rent: steps for landlords</a>.</li>';}
    else{h+='<li>The rent is still being paid. That points to a tenant who is away, not one who has gone. Our reading: there is nothing to do but keep trying to reach them.</li>';}
    h+='<li>If you are worried about the home itself (a leak, gas, an open door), see <a href="../landlord-access-to-property/">entering the home you let</a>.</li>';
  } else {
    warn=true;
    big=(w==='written')?'Get every key back before you take the home back':'Get it in writing before you take the home back';
    if(w==='said'){h+='<li>A phone call or a message passed on by someone else is hard to prove later. Ask the tenant to confirm in writing that they have left for good and are giving the home up, and the date.</li>';}
    else{h+='<li>You have it in writing, which helps. Now ask for every key back, and note the day they arrive.</li>';}
    if(k==='yes'){h+='<li>You have the keys, which helps. Note the day they came back and who handed them over.</li>';}
    else if(w==='said'){h+='<li>Ask for every key back as well.</li>';}
    h+='<li>Until you have both, treat the tenancy as still running. Do not change the locks or let the home again.</li>';
    h+='<li>A short agreement to end the tenancy, signed by you and every tenant, puts the end date beyond doubt.</li>';
    if(r==='no'){h+='<li>If the tenant will not confirm and the rent stays unpaid, the rent arrears route is open. See <a href="../rent-arrears-steps-for-landlords/">unpaid rent: steps for landlords</a>.</li>';}
  }
  h+='<li>This is our own reading of the two Acts below, as a general guide. A court decides each case on its facts. Not legal advice.</li>';
  $('about').innerHTML='<div class="result'+(warn?' warn':'')+'"><div class="big">'+big+'</div><ul>'+h+'</ul></div>';
  $('about').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>The tenancy does not end by itself</h2>
<ul>
<li>Section 5 of the Housing Act 1988 says: "An assured tenancy cannot be brought to an end by the landlord except by" the ways it then lists. The main one is an order of the court for possession, carried out.</li>
<li>It adds: "Where an order of the court for possession of the dwelling-house is obtained, the tenancy ends when the order is executed."</li>
<li>A tenant going quiet, or the home looking empty, is not on that list. So the tenancy carries on. Our reading: the rent due under it carries on too.</li>
<li>The same section says a landlord's notice to quit "is of no effect" for an assured tenancy. A letter from you saying the tenancy is over does not end it.</li>
</ul>

<h2>There is no abandonment notice</h2>
<ul>
<li>Part 3 of the Housing and Planning Act 2016, headed "Recovering abandoned premises in England", was passed in 2016. As first passed, its section 57 would have let a private landlord give a notice ending an assured shorthold tenancy, with no court order, where rent was unpaid, warning notices had been given and no tenant had answered them in writing.</li>
<li>It was never brought into force. legislation.gov.uk still marks it "Prospective", which is its label for law that has not started.</li>
<li>Section 59 of the Renters' Rights Act 2025 then removed it: "In the Housing and Planning Act 2016, omit Part 3 (recovering abandoned premises under assured shorthold tenancies)." legislation.gov.uk shows that section in force from 27 December 2025.</li>
<li>So a notice stuck on the door saying the home will be taken back in so many days has no law behind it. At most it is a way of trying to reach the tenant and a record that you tried. That last line is our own reading.</li>
</ul>

<h2>Why changing the locks is a risk</h2>
<ul>
<li>Section 1 of the Protection from Eviction Act 1977 says: "If any person unlawfully deprives the residential occupier of any premises of his occupation of the premises or any part thereof, or attempts to do so, he shall be guilty of an offence unless he proves that he believed, and had reasonable cause to believe, that the residential occupier had ceased to reside in the premises."</li>
<li><b>Read the last part with care.</b> It is the landlord who has to prove two things: that they believed the tenant had stopped living there, and that they had reasonable cause to believe it. A hunch is not enough, and a court decides.</li>
<li><b>The penalties.</b> The section allows a fine or "imprisonment for a term not exceeding 6 months" or both in a magistrates' court, and a fine or "imprisonment for a term not exceeding 2 years" or both in the Crown Court.</li>
<li><b>The tenant can also sue.</b> The section says: "Nothing in this section shall be taken to prejudice any liability or remedy to which a person guilty of an offence thereunder may be subject in civil proceedings."</li>
<li>GOV.UK's page for landlords lists "changing the locks" as illegal eviction and says: "You may be prosecuted or given a fine of up to £40,000 if you harass or illegally evict your tenant." See <a href="../illegal-eviction-and-harassment-landlord/">harassment and illegal eviction</a>.</li>
</ul>

<h2>The lawful ways to get the home back</h2>
<ul>
<li><b>The tenant gives it up.</b> Section 5 mentions "a surrender or other action on the part of the tenant" as one way a tenancy comes to an end. The Act does not say what counts as a surrender. Our reading: the safe version is the tenant saying so in writing and handing every key back.</li>
<li><b>The tenant gives notice.</b> See <a href="../reply-to-tenant-notice-to-leave/">replying to a tenant's notice to leave</a>, which also covers agreeing to end a tenancy early.</li>
<li><b>A court order.</b> If the rent has stopped, the usual reason is rent arrears. See <a href="../rent-arrears-eviction/">eviction for rent arrears</a>, <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a> and <a href="../possession-order-court-and-bailiffs/">the possession order, court and bailiffs</a>.</li>
</ul>

<h2>A simple way to handle it</h2>
<ul>
<li>Ring, text, email and write to the tenant, at the home and at any other address you hold. Try the emergency contact, the guarantor and the employer named on the application, if you have them. Say only that you are trying to reach the tenant.</li>
<li>Write down every try: the date, how, and what came back.</li>
<li>Note what you can see from outside without going in: post piling up, bins not put out, what the neighbours say. Take dated photos.</li>
<li>If you need to go in to check the home is safe, follow the rules on <a href="../landlord-access-to-property/">entering the home you let</a>. Do not remove anything, and lock up again with the same locks.</li>
<li>If the tenant answers and has gone for good, get that in writing, signed by every tenant, and get the keys back.</li>
<li>If nobody answers and the rent is unpaid, start the rent arrears letters and keep the arrears log up to date, then give notice and go to court.</li>
<li>Keep the gas safety check and your other duties going while the tenancy runs. See <a href="../tenant-refusing-access-gas-safety-check/">when you cannot get in for the gas check</a>.</li>
</ul>
<p>These steps are our own, built on the two Acts above. They are not legal advice.</p>

{shop.writing(SITE_ID, "../", "When a tenant has gone for good, the safe record is their own words in writing and every key back, and a short signed agreement puts the end date beyond doubt. When nobody answers and the rent is unpaid, the route is rent arrears letters, a notice and the court, with a record of every try to reach the tenant. The pack has no letter about a tenant who has disappeared. It has the agreement to end a tenancy early, the three arrears letters and the arrears log, and a record sheet that shows the kind of detail worth keeping.", ["Agreement to end the tenancy early", "Three letters, from a friendly reminder to the last one before a notice", "Arrears log in Excel that works out the 3 months' rent test for you", "A record of how and when you gave a notice"])}

<h2>What the Acts do not say</h2>
<ul>
<li><b>What counts as reasonable cause to believe.</b> The 1977 Act gives no list of signs, no number of weeks and no number of letters. A court decides on the facts.</li>
<li><b>The word "abandonment".</b> Neither section read for this page uses it.</li>
<li><b>What counts as a surrender.</b> The 1988 Act names it and does not define it.</li>
<li><b>How long to wait.</b> No Act read for this page gives a time after which an empty home may be taken back.</li>
<li><b>The tenant's belongings.</b> A different Act covers them. See <a href="../belongings-left-by-tenant/">belongings a tenant leaves behind</a>.</li>
<li><b>GOV.UK.</b> We found no GOV.UK guide for landlords on a tenant who disappears, so this page is built on the Acts themselves.</li>
</ul>
""",
        "faq": [("Can a landlord change the locks if the tenant has abandoned the property?",
                 "Not safely. Under section 1 of the Protection from Eviction Act 1977 it is an offence to unlawfully deprive a residential occupier of their home, unless the person proves they believed, and had reasonable cause to believe, that the occupier had ceased to reside there. The landlord has to prove that, and a court decides."),
                ("Does a tenancy end when the tenant abandons the property?",
                 "Not by itself. Section 5 of the Housing Act 1988 says an assured tenancy cannot be brought to an end by the landlord except in the ways it lists, the main one being a court order for possession that is carried out. The section also mentions a surrender or other action on the part of the tenant."),
                ("Is there an abandonment notice for landlords in England?",
                 "No. Part 3 of the Housing and Planning Act 2016, on recovering abandoned premises, was never brought into force, and section 59 of the Renters' Rights Act 2025 removed it from the law. legislation.gov.uk shows section 59 in force from 27 December 2025."),
                ("What is the penalty for unlawfully evicting a tenant?",
                 "Section 1 of the Protection from Eviction Act 1977 allows a fine or up to 6 months in prison or both in a magistrates' court, and a fine or up to 2 years in prison or both in the Crown Court. GOV.UK says a landlord may be prosecuted or given a fine of up to £40,000 for harassment or illegal eviction."),
                ("What should a landlord do if a tenant has disappeared?",
                 "Try every way of reaching the tenant and keep a dated record of each try. If the tenant confirms they have gone, get that in writing and get the keys back. If nobody answers and the rent is unpaid, use the rent arrears route: letters, a Form 3A notice and then the court. That is this site's own suggestion, not legal advice."),
                ("Does the tenant still owe rent after leaving without notice?",
                 "The tenancy carries on until it is ended in one of the ways the law allows. This site's reading is that rent keeps falling due under it until then. Whether and how to claim it is a separate question: see this site's page on recovering unpaid rent through a money claim.")],
        "sources": [(SRC_PEA_1, "legislation.gov.uk: Protection from Eviction Act 1977, section 1"),
                    (SRC_HA88_5, "legislation.gov.uk: Housing Act 1988, section 5"),
                    (SRC_HPA16_P3, "legislation.gov.uk: Housing and Planning Act 2016, Part 3 (omitted)"),
                    (SRC_HPA16_57, "legislation.gov.uk: Housing and Planning Act 2016, section 57 as first passed"),
                    (SRC_RRA_59, "legislation.gov.uk: Renters' Rights Act 2025, section 59"),
                    (SRC_LL_HARASS, "GOV.UK: Evicting tenants in England, harassment and illegal evictions")],
    },
    {
        "path": "tenant-in-breathing-space-landlord/",
        "short": "Tenant in a debt 'Breathing Space'",
        "card": "For landlords: what you must stop doing about rent arrears while a tenant's Breathing Space lasts, what can carry on, and what happens to the rent that falls due meanwhile. With a checker.",
        "title": "Tenant in Breathing Space: what a landlord can and cannot do",
        "desc": "For landlords in England: a notification says your tenant's rent arrears are in a Breathing Space. What you must stop (chasing, charges, notices for those arrears), what can carry on, how long it lasts and what happens after. With a free checker.",
        "h1": "When a tenant's rent arrears go into a Breathing Space",
        "lead": "A notification has arrived saying the rent your tenant owes is in a Breathing Space. For up to 60 days, and longer for a mental health crisis, you must stop chasing those arrears, stop adding charges to them and hold back any notice for them. The rent that falls due meanwhile is a different matter. This page sets out what the government's guidance for creditors says, with a checker for the step you have in mind.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("How long", "Up to 60 days. A mental health crisis one lasts as long as the treatment, plus 30 days"),
                  ("Arrears from before it started", "No chasing, no interest or charges, no notice or court step for them"),
                  ("Rent due while it lasts", "The tenant should keep paying it. It is not part of the Breathing Space"),
                  ("If you carry on anyway", "The guidance says the action is null and void, and you may have to pay the tenant's costs")],
        "tool": """
<h2>Check the step you have in mind</h2>
<div class="card">
<label for="bswhat">What do you want to do?</label>
<select id="bswhat">
<option value="chase">Write to or ring the tenant about the arrears from before it started</option>
<option value="charge">Add interest or a charge to those arrears</option>
<option value="notice">Give a Form 3A notice for those arrears</option>
<option value="court">Carry on with a court case I had already started</option>
<option value="enforce">Use a court order or bailiffs I already have</option>
<option value="newrent">Ask for the rent that has fallen due since it started</option>
<option value="other">Contact the tenant about something else (a repair, an inspection, the gas check)</option>
<option value="pay">Accept a payment from the tenant</option>
</select>
<label for="bskind">Which kind of Breathing Space does the notification say it is?</label>
<select id="bskind">
<option value="std">Standard</option>
<option value="mh">Mental health crisis</option>
</select>
<button id="bsgo" type="button">Show me</button>
</div>
<div id="bsout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('bsgo').addEventListener('click',function(){
  var w=$('bswhat').value,k=$('bskind').value,big='',h='',warn=true;
  if(w==='chase'){
    big='Stop until it ends';
    h+='<li>The guidance says you must stop contacting the tenant to ask for repayment of a debt in the Breathing Space, unless a court has given permission.</li>';
    h+='<li>That covers letters, texts, calls and anyone acting for you, such as a letting agent or a debt collector. You must tell them to stop.</li>';
    h+='<li>You can talk to the tenant\\'s debt adviser about the arrears or about a way to clear them. Their details are in the notification.</li>';
    h+='<li>If the tenant asks you to talk about the arrears, or sends you a question or a complaint, you can answer.</li>';
  } else if(w==='charge'){
    big='Not while it lasts, and not backdated afterwards';
    h+='<li>The guidance says the tenant must not have to pay interest, fees, penalties or charges on that debt during the Breathing Space.</li>';
    h+='<li>When it ends you can start again from the end date, but you cannot backdate what would have built up meanwhile unless a court allows it.</li>';
    h+='<li>Separately, the rules on renting limit what a landlord can charge for late rent at all. See <a href="../fees-landlords-can-charge/">fees a landlord can charge</a>.</li>';
  } else if(w==='notice'){
    big='Do not give it until the Breathing Space ends';
    h+='<li>The guidance lists this as enforcement action you must not take: serving a notice to take possession of a home let to the debtor "on the grounds of rent arrears due up to the start of the breathing space".</li>';
    h+='<li>It also lists taking possession where such a notice was served before the Breathing Space started.</li>';
    h+='<li>The guidance says action taken without applying the protections is null and void.</li>';
    h+='<li>The guidance names notices for rent arrears. It does not speak about a notice for a different reason, such as selling. See "What the guidance does not say" below.</li>';
  } else if(w==='court'){
    big='Tell the court in writing straight away';
    h+='<li>The guidance says that if you had already started action in a court or tribunal about a debt now in a Breathing Space, you must tell the court or tribunal in writing as soon as you get the notification.</li>';
    h+='<li>It says court proceedings about the debt, other than enforcing a judgment or order, can continue until the court makes an order or judgment.</li>';
    h+='<li>An order or judgment cannot then be enforced until the Breathing Space ends, unless the court gives permission.</li>';
  } else if(w==='enforce'){
    big='Not without the court\\'s permission';
    h+='<li>The guidance says court orders and judgments for a Breathing Space debt made before it began cannot be enforced until it ends, unless the court or tribunal gives permission.</li>';
    h+='<li>It lists obtaining a warrant or writ, and taking possession after an arrears notice, as enforcement action you must not take.</li>';
    h+='<li>If a time limit for enforcing ran out during the Breathing Space, the guidance says it is extended to 8 weeks after it ends.</li>';
  } else if(w==='newrent'){
    warn=false;
    big='The tenant should keep paying this rent';
    h+='<li>The guidance calls rent for the tenant\\'s main home that falls due during a standard Breathing Space an "ongoing liability". Arrears from before the start are not part of that.</li>';
    h+='<li>It says a creditor can contact the debtor about anything not related to the Breathing Space debt, "like ongoing liabilities".</li>';
    h+='<li>Keep any message about this rent clearly apart from the older arrears. The guidance says contact should be minimal and must not read as asking for the protected debt.</li>';
    if(k==='std'){h+='<li>If the tenant does not pay it, you can tell the debt adviser. The adviser might cancel the Breathing Space, but that is the adviser\\'s decision, and missed rent is not a ground for you to ask for a review.</li>';}
    else{h+='<li>The guidance sets out the rule on paying ongoing liabilities for a standard Breathing Space, and says that obligation and review do not apply during a mental health crisis one.</li>';}
    h+='<li>Our reading: before giving a notice that leans on rent missed since the start, get advice, because the guidance does not spell out how that works beside the protected arrears.</li>';
  } else if(w==='other'){
    warn=false;
    big='You can';
    h+='<li>The guidance says a creditor can contact the debtor about anything not related to the Breathing Space debt.</li>';
    h+='<li>Repairs, inspections and safety checks are part of running the tenancy, not of collecting the arrears. That last line is our own reading.</li>';
    h+='<li>Leave the arrears out of the message altogether.</li>';
  } else {
    warn=false;
    big='Yes, you can accept it';
    h+='<li>The guidance says: "A breathing space is not a payment holiday." The tenant is still legally required to pay, and you can keep accepting payments, including by an existing direct debit.</li>';
    h+='<li>Write each payment into your rent record with its date, so you can show later what was owed before the start and what has been paid since.</li>';
  }
  if(k==='mh'&&w!=='newrent'){h+='<li>A mental health crisis Breathing Space lasts as long as the person\\'s crisis treatment, plus 30 days, however long the treatment lasts.</li>';}
  if(k==='std'&&warn){h+='<li>A standard Breathing Space ends 60 days from the day it started, or earlier if the debt adviser or a court cancels it. You will be sent a notification when it ends.</li>';}
  h+='<li>This is a general guide to the government\\'s guidance for creditors. It is not legal advice.</li>';
  $('bsout').innerHTML='<div class="result'+(warn?' warn':'')+'"><div class="big">'+big+'</div><ul>'+h+'</ul></div>';
  $('bsout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What a Breathing Space is</h2>
<ul>
<li>It is the everyday name for the Debt Respite Scheme. The guidance for creditors, published on GOV.UK by the Insolvency Service, says it gives "someone in problem debt the right to legal protections from their creditors". The guidance applies to England and Wales.</li>
<li><b>A landlord who is owed rent is a creditor.</b> The guidance lists "mortgage or rent arrears" among the debts that usually qualify.</li>
<li><b>Standard.</b> "It gives them legal protections from creditor action for up to 60 days."</li>
<li><b>Mental health crisis.</b> For someone receiving mental health crisis treatment. "It lasts as long as the person's mental health crisis treatment, plus 30 days (no matter how long the crisis treatment lasts)."</li>
<li><b>Only a debt adviser can start one.</b> The tenant cannot start it alone, and the adviser's details are in your notification.</li>
</ul>

<h2>How you find out, and from what day</h2>
<ul>
<li>You are sent a notification for each debt, by electronic message, by post or left at your address. It gives the start date.</li>
<li>The guidance says: "A breathing space will start the day after the debtor's details are put onto the breathing space register."</li>
<li>A posted notification is likely to arrive after the start. The guidance says you must apply the protections from the date set out in the notification.</li>
<li>If your debt is added later, you apply them from the day you get that notification, or the day the regulations treat you as having got it: the day an electronic one was sent, or 4 business days after a posted one was posted.</li>
<li>When you get the notification you must search your records for the debt, and for any other debt the tenant owes you, and tell the debt adviser about any other debt you find.</li>
</ul>

<h2>What you must stop</h2>
<p>The guidance says: "As a creditor, if you're told that a debt owed to you is in a breathing space, you must stop all action related to that debt and apply the protections." For the arrears in the Breathing Space that means:</p>
<ul>
<li><b>No asking for payment.</b> You must stop "contacting the debtor to request repayment of that debt, unless you've got permission from the court".</li>
<li><b>No interest, fees, penalties or charges</b> on that debt for the tenant to pay while it lasts.</li>
<li><b>No notice for those arrears.</b> The list of enforcement action you must not take includes to "serve a notice to take possession of a property let to the debtor on the grounds of rent arrears due up to the start of the breathing space; or take possession of a property let to the debtor having served such a notice prior to the start of the breathing space".</li>
<li><b>No new court claim.</b> The same list includes to "start any action or legal proceedings (including bankruptcy petitions) against the debtor" and to "make an application for a default judgment for a claim for money against the debtor".</li>
<li><b>No enforcing an order you already have</b> without the court's permission, and no warrant or writ.</li>
<li><b>No new request for deductions from benefits.</b> The list includes applying to the DWP "for a new third party deduction". The guidance says existing deductions from Universal Credit are not included in a Breathing Space, and that you should not tell the DWP about it where the deductions are from Universal Credit.</li>
<li><b>Your agents must stop too.</b> You must tell any agent you have appointed to recover the debt. The guidance says that if you do not do so as soon as possible, you may be liable for losses the tenant or the agent have as a result.</li>
<li><b>Joint tenants.</b> The guidance says a joint debt can be included even if only one person applies, and that you must then apply the enforcement protections to the other people who owe it.</li>
</ul>

<h2>What can carry on</h2>
<ul>
<li><b>The rent that falls due meanwhile.</b> During a standard Breathing Space the guidance counts as an ongoing liability any payment the debtor has to make for "a lease or rental agreement for the debtor's primary residence (this does not include arrears of rent for the property accrued up to the start of the breathing space)". It says the debtor "needs to keep paying these if they can".</li>
<li><b>Taking payments.</b> "A breathing space is not a payment holiday." The guidance says the debtor "is still legally required to pay their debts and liabilities" and that you can keep accepting payments, including from existing direct debits.</li>
<li><b>Contact about other things.</b> You can contact the tenant "about anything not related to the breathing space debt, like ongoing liabilities or an excluded debt", if the tenant asks you to talk about the debt, to answer a question or complaint from them, and about any action a court has allowed.</li>
<li><b>Talking to the debt adviser.</b> You and the adviser may contact each other about the debt, a way to clear it, another debt you have found, a review, or "telling them the debtor is not meeting their obligations".</li>
<li><b>A court case already running.</b> You must tell the court in writing. The guidance says proceedings other than enforcement "can continue until the court or tribunal makes an order or judgment".</li>
<li><b>A short, careful note to the tenant.</b> The guidance says you can contact the debtor with information about how you will deal with their Breathing Space, and that anything you send "should be minimal and must be carefully drafted" so it cannot be read as asking them to pay what they owe.</li>
</ul>

<h2>If the tenant stops paying the rent during it</h2>
<ul>
<li>For a standard Breathing Space the guidance says: "Where a debtor does not pay an ongoing liability, the debt adviser might decide to cancel the standard breathing space."</li>
<li>The adviser carries out a midway review between day 25 and day 35, and weighs whether cancelling would be unfair or unreasonable to the debtor.</li>
<li>You can tell the adviser the rent is not being paid. But the guidance is clear on one point: "Non-payment of ongoing liabilities is not a ground for requesting a review."</li>
<li>This duty to keep paying, and the midway review, do not apply during a mental health crisis Breathing Space.</li>
<li>The guidance also says: "New debts incurred during a breathing space are not generally qualifying debts." And: "You can still start or continue any legal action relating to any debt that is not a breathing space debt, during a breathing space."</li>
<li>Our reading: rent missed after the start is not protected in the way the older arrears are. But a notice that mixes the two is a risk, so keep the two sets of figures apart and get advice before you act on the newer rent alone.</li>
</ul>

<h2>If you think it should not apply</h2>
<ul>
<li>You can ask the debt adviser for a review only on four grounds: it unfairly prejudices your interests, the tenant does not meet the eligibility rules, a debt in it does not qualify, or the tenant has enough funds to repay their debts.</li>
<li>You must ask within 20 days of the start date in your notification, in writing, with your reasons and any evidence.</li>
<li>If the adviser says no, you can apply to a court, within 50 days of the Breathing Space starting.</li>
</ul>

<h2>When it ends</h2>
<ul>
<li>A standard Breathing Space ends 60 days from the date it started, the day after an adviser or a court cancels it, or the day after the debtor dies. You are sent a notification with the end date.</li>
<li>After that the guidance says you can take action to enforce your debt, including contacting the debtor, and "start or continue any legal proceedings about your debt".</li>
<li>You can charge interest and fees again from the end date, but "You cannot backdate" what built up or would have built up during it, unless a court allows it.</li>
<li>You cannot take these steps if the tenant has gone into a debt solution, such as a debt relief order, bankruptcy or an individual voluntary arrangement. The guidance points to the Individual Insolvency Register to check.</li>
<li>For the steps that follow, see <a href="../rent-arrears-steps-for-landlords/">unpaid rent: steps for landlords</a> and <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</li>
</ul>

<h2>A simple way to handle it</h2>
<ul>
<li>Write down the day the notification came and the start date it gives.</li>
<li>Rule a line in your rent record at the start date: what was owed before it, and what falls due after it.</li>
<li>Tell your letting agent and anyone else chasing the rent for you to stop, the same day, in writing.</li>
<li>Stop any reminder that goes out by itself, such as an automatic text or email about the balance.</li>
<li>If a court case is running, write to the court.</li>
<li>Put the end date in your diary (60 days from the start for a standard one) and wait for the end notification before you chase the older arrears again.</li>
<li>Use the time: speak to the debt adviser about a plan to clear the arrears. A <a href="../rent-arrears-repayment-plan/">repayment plan</a> agreed through the adviser may get you paid sooner than a court would.</li>
</ul>
<p>These steps are our own, built on the guidance. They are not legal advice.</p>

{shop.writing(SITE_ID, "../", "While a Breathing Space lasts, the writing that matters is a record: the start date, what was owed before it, and each payment since. Letters asking for the older arrears must wait until it ends. After that the usual route opens again: letters with dates and figures, a plan in writing if you agree one, and a log of every payment. The pack has no letter about Breathing Space. It has the arrears log, the repayment plan and the three arrears letters for when the Breathing Space has ended.", ["Arrears log in Excel that works out the 3 months' rent test for you", "Repayment plan agreement", "Three letters, from a friendly reminder to the last one before a notice"])}

<h2>What the guidance does not say</h2>
<ul>
<li><b>A notice for a different reason.</b> The guidance names a notice "on the grounds of rent arrears". It does not speak about a notice for another reason, such as selling the home or moving in. We do not read anything into that either way.</li>
<li><b>Form 3A and the Renters' Rights Act.</b> The guidance was last updated on 9 June 2023, before the renting rules changed on 1 May 2026. It does not mention Form 3A or the new notice periods.</li>
<li><b>How the 3 months' rent test counts protected arrears.</b> The guidance does not say how arrears in a Breathing Space are counted for the rent arrears reason once it has ended.</li>
<li><b>A person who guaranteed the rent.</b> The guidance says that where a guarantor loan is included, "the protections do not extend to the guarantor". It does not speak about a rent guarantor by name. See <a href="../guarantors-for-tenants/">guarantors for tenants</a>.</li>
<li><b>The regulations themselves.</b> This page is built on the guidance, which says it is there to help creditors understand the Debt Respite Scheme regulations of 2020. We have not read the regulations for this page.</li>
</ul>
""",
        "faq": [("Can a landlord evict a tenant who is in Breathing Space?",
                 "Not for the rent arrears that are in it, while it lasts. The government's guidance for creditors lists serving a notice to take possession on the grounds of rent arrears due up to the start of the Breathing Space, and taking possession after such a notice, as enforcement action a creditor must not take. The guidance does not speak about a notice given for a different reason."),
                ("Does a tenant still have to pay rent during Breathing Space?",
                 "Yes. The guidance says a Breathing Space is not a payment holiday. Rent for the tenant's main home that falls due during a standard Breathing Space is an ongoing liability, which the tenant needs to keep paying if they can. If they do not, the debt adviser might cancel the Breathing Space."),
                ("How long does a Breathing Space last?",
                 "A standard Breathing Space lasts up to 60 days. A mental health crisis Breathing Space lasts as long as the person's mental health crisis treatment, plus 30 days."),
                ("Can a landlord contact a tenant who is in Breathing Space?",
                 "Not to ask for the arrears that are in it, unless a court has given permission. The guidance says a creditor can contact the debtor about anything not related to the Breathing Space debt, if the debtor asks to talk about the debt, or to answer a question or complaint from them. A creditor can also contact the tenant's debt adviser."),
                ("What happens if a landlord ignores a Breathing Space?",
                 "The guidance says that if a creditor does not apply the protections, any action they take is null and void and they may be liable for the debtor's costs. The debtor can complain to their debt adviser or to the creditor."),
                ("Can a landlord challenge a tenant's Breathing Space?",
                 "A creditor can ask the debt adviser for a review within 20 days of the start, on four grounds: unfair prejudice to the creditor, the debtor not being eligible, a debt not qualifying, or the debtor having enough funds to repay. A tenant not paying rent that falls due during it is not a ground for a review. After a review, a creditor can apply to a court within 50 days of the start.")],
        "sources": [(SRC_BREATHING_CRED, "Debt Respite Scheme (Breathing Space) guidance for creditors, the Insolvency Service (updated 9 June 2023)")],
    },
    {
        "path": "pests-in-rented-home-landlord/",
        "short": "Mice, rats and bed bugs in a rented home",
        "card": "For landlords: who has to deal with pests in a rented home, what GOV.UK says a landlord must do, when it is down to the tenant, and what the council can order. With a checker.",
        "title": "Pests in a rented home: is the landlord or the tenant responsible?",
        "desc": "For landlords in England: mice, rats, bed bugs and other pests in a rented home. What GOV.UK says the landlord must do, the tenant's part, how long you have, and what a council can order under the 1949 pests law. With a free checker.",
        "h1": "Mice, rats or bed bugs in a rented home: who has to deal with it?",
        "lead": "Your tenant has told you there are mice, rats, bed bugs or other pests in the home. GOV.UK says a landlord should make sure the home is free of pests, unless the tenant's way of living caused them, and should keep the building in a state that keeps them out. This page sets out what the official pages say, with a checker.",
        "checked": "2 December 2026",
        "checked_iso": "2026-12-02",
        "facts": [("The landlord's part", "Keep the home free of pests, unless the tenant's way of living caused them"),
                  ("The building", "Keep the structure and outside in repair, which helps keep pests out"),
                  ("How long you have", "A reasonable time after you are told: no number of days is given"),
                  ("Rats and mice", "The council can order the owner or the occupier to deal with them")],
        "tool": """
<h2>Who is likely to have to deal with it?</h2>
<div class="card">
<label for="pswhen">When did the pests show up?</label>
<select id="pswhen">
<option value="start">They were there when the tenant moved in, or within days</option>
<option value="later">Some time into the tenancy</option>
</select>
<label for="pswhy">What looks like the cause?</label>
<select id="pswhy">
<option value="building">A way in through the building: a hole, a gap round a pipe, a broken air brick, a drain</option>
<option value="bins">Nowhere secure to put rubbish, or shared bins that overflow</option>
<option value="tenant">The way the tenant lives: food left out, rubbish kept indoors, a very dirty home</option>
<option value="brought">Something the tenant brought in, such as second-hand furniture</option>
<option value="unknown">I do not know yet</option>
</select>
<label for="pswhat">Which pest?</label>
<select id="pswhat">
<option value="rm">Rats or mice</option>
<option value="other">Bed bugs, fleas, cockroaches, wasps or another pest</option>
</select>
<button id="psgo" type="button">Show me</button>
</div>
<div id="psout" aria-live="polite"></div>
""",
        "js": """
(function(){
var $=function(i){return document.getElementById(i);};
$('psgo').addEventListener('click',function(){
  var n=$('pswhen').value,y=$('pswhy').value,t=$('pswhat').value,big='',h='',warn=true;
  if(y==='building'){
    big='Likely yours to put right';
    h+='<li>GOV.UK tells landlords to "maintain the structure and exterior of the property", and says that helps to prevent pests getting in.</li>';
    h+='<li>GOV.UK also says a landlord is always responsible for repairs to the structure and exterior of the home, including drains, gutters and external pipes.</li>';
    h+='<li>Block the way in as well as treating the pests, or they are likely to come back. That last line is our own.</li>';
  } else if(y==='bins'){
    big='Likely yours to put right';
    h+='<li>GOV.UK tells landlords to "provide secure waste disposal facilities".</li>';
    h+='<li>For large shared houses it says landlords must provide enough bins and adequate means of disposing of rubbish.</li>';
  } else if(y==='tenant'||y==='brought'){
    warn=false;
    big='May be the tenant\\'s to deal with, if you can show the cause';
    h+='<li>GOV.UK says landlords should make sure the home is free of pests "in cases where these have not been caused by the lifestyle of the tenant".</li>';
    h+='<li>GOV.UK\\'s guide for landlords on homes fit to live in lists a problem "caused by tenant behaviour" as one a landlord is not required to put right.</li>';
    if(y==='brought'){h+='<li>No official page read for this guide speaks about pests carried in on furniture or belongings. Treating that as the tenant\\'s way of living is our own reading.</li>';}
    h+='<li>Be sure of the cause before you say so. A pest controller\\'s written report on where the pests came from is far stronger than a guess. That is our own suggestion.</li>';
    h+='<li>If the building also lets pests in, that part is still yours.</li>';
  } else {
    big='Find the cause first';
    h+='<li>The answer turns on the cause. GOV.UK puts pests on the landlord unless the tenant\\'s way of living caused them.</li>';
    h+='<li>Our suggestion: have a pest controller inspect and say in writing where the pests are getting in and what is drawing them.</li>';
    h+='<li>Do not leave it while you argue about who pays. GOV.UK says a landlord is generally allowed a reasonable time to put a problem right after being told.</li>';
  }
  if(n==='start'){h+='<li><b>There from the start.</b> GOV.UK tells tenants to check for pests before they rent, and says a home must be fit to live in when the tenancy starts. Pests that were there on day one are hard to put down to the tenant. That last line is our own reading.</li>';}
  if(t==='rm'){h+='<li><b>Rats and mice.</b> Under the Prevention of Damage by Pests Act 1949 the council can serve a notice on the owner or the occupier, or both, to take steps within a reasonable time. If the steps are not taken, the council can do the work and claim the cost back.</li>';}
  else{h+='<li><b>Other pests.</b> The 1949 Act\\'s notices are about rats and mice. For other pests the council can still inspect a home for health and safety hazards, and GOV.UK lists pests among them.</li>';}
  h+='<li>This is a general guide to what the official pages say. It is not legal advice.</li>';
  $('psout').innerHTML='<div class="result'+(warn?' warn':'')+'"><div class="big">'+big+'</div><ul>'+h+'</ul></div>';
  $('psout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""",
        "body": f"""
<h2>What GOV.UK says a landlord must do</h2>
<p>The government's guide "How to rent a safe home" is written for tenants, and sets out each side's part. Under "Pests and vermin" it says:</p>
<ul>
<li>"Infestations from insects, rats and mice can cause illness including vomiting and diarrhoea. Pests and vermin can also cause asthma, other allergic reactions and stress."</li>
<li><b>Landlords:</b> "Ensure the property is free of pests and vermin (in cases where these have not been caused by the lifestyle of the tenant)".</li>
<li><b>Landlords:</b> "Maintain the structure and exterior of the property". The guide says this helps to prevent pests or vermin getting in.</li>
<li><b>Landlords:</b> "Provide secure waste disposal facilities".</li>
</ul>
<p>The same guide says: "Landlords have a legal obligation to keep your home in repair, fit for human habitation and free from serious hazards." It lists pests and vermin among the hazards a council can assess a home for.</p>

<h2>When it is down to the tenant</h2>
<ul>
<li>The guide's own words draw the line: the landlord's part covers pests "in cases where these have not been caused by the lifestyle of the tenant".</li>
<li>GOV.UK's guide for landlords on the Homes (Fitness for Human Habitation) Act 2018 says a landlord is not required to put a problem right when "the problem is caused by tenant behaviour". See <a href="../fit-for-human-habitation-landlord/">homes fit to live in</a>.</li>
<li>"How to rent a safe home" also says: "A tenant may have to pay the cost to repair damage that they have caused".</li>
<li>Neither guide says what counts as the tenant's "lifestyle", and neither says who has to prove the cause. Our reading: if you say the tenant caused it, expect to have to show it.</li>
</ul>

<h2>How long you have</h2>
<ul>
<li>The guide says: "Generally, landlords are allowed a reasonable period of time, after being made aware of an issue, to put that issue right."</li>
<li>It gives no number of days for pests. It says what is reasonable "will depend on the circumstances".</li>
<li>It tells tenants to report problems to the landlord in writing, including by text or email, and to keep a copy. So keep yours too.</li>
<li>To get in, the guide says tenants must give reasonable access for the work, and that landlords "should give at least 24 hours' notice requesting access". See <a href="../landlord-access-to-property/">a landlord's right to enter</a>.</li>
</ul>

<h2>What the council can do</h2>
<ul>
<li><b>Inspect the home.</b> The guide tells tenants they can go to the council if the landlord does not deal with a problem. A council that finds a serious hazard can serve an <a href="../improvement-notice-landlord/">improvement notice</a>.</li>
<li><b>Rats and mice: a notice under the 1949 Act.</b> Section 4 of the Prevention of Damage by Pests Act 1949 lets the council "serve on the owner or occupier of the land a notice" to take steps to destroy rats or mice, or to keep the land free of them, within a reasonable period set out in the notice.</li>
<li><b>It can go to both of you.</b> The same section says that where the owner is not also the occupier, "separate notices may be served under this section on the owner and on the occupier".</li>
<li><b>What a notice can ask for.</b> Treatment, and "the carrying out on the land of any structural repairs or other works".</li>
<li><b>If the steps are not taken.</b> Section 5 says the council "may themselves take those steps and recover from him any expenses reasonably incurred by them in doing so". Not taking the steps is also an offence, with a fine.</li>
<li><b>If a tenant will not let the work happen.</b> Section 4 says that if an occupier prevents the owner from carrying out work a notice requires, a magistrates' court "may order the occupier to permit the carrying out of the work".</li>
<li><b>Telling the council.</b> Section 3 puts a duty on the occupier of land, not the owner, to tell the council in writing if they learn that rats or mice are there "in substantial numbers". In a let home the occupier is usually the tenant. That last line is our own reading.</li>
<li><b>Council pest control.</b> GOV.UK's page "Report a pest problem" says: "Contact your council to find out if they provide pest control services to remove pests like wasps, rats, mice and bedbugs." The page gives no prices and does not say whether a council charges.</li>
</ul>

<h2>Shared houses and flats</h2>
<ul>
<li>"How to rent a safe home" says that for some shared homes, such as houses in multiple occupation, the landlord must maintain shared areas and facilities "and keep them clean and in good working condition".</li>
<li>It says: "In large HMOs, landlords must provide enough bins and adequate means of disposing of rubbish". See <a href="../hmo-licence-landlords/">HMO licences</a>.</li>
<li>Where rats or mice are across several homes, section 6 of the 1949 Act lets the council treat the land as one unit, do the work itself after at least seven days' notice to the occupiers, and share the cost between them.</li>
</ul>

<h2>A simple way to handle it</h2>
<ul>
<li>Answer the tenant the same day, in writing, and say when someone will come.</li>
<li>Give at least 24 hours' notice of the visit.</li>
<li>Have a pest controller inspect, and ask for a written note of which pest it is, how it is getting in and what is drawing it.</li>
<li>Fix the building's part straight away: holes, gaps round pipes, broken air bricks, drains, bins.</li>
<li>If the report points to the way the tenant lives, tell the tenant in writing what it found and what needs to change. Keep it calm and factual.</li>
<li>Keep the report, the invoice and your messages. If you later ask for the cost from the deposit, the deposit scheme will ask for evidence. See <a href="../deposit-deductions-and-disputes/">deposit deductions and disputes</a>.</li>
<li>Go back after the treatment and check it has worked.</li>
</ul>
<p>These steps are our own, built on the official pages. They are not legal advice.</p>

{shop.writing(SITE_ID, "../", "GOV.UK tells tenants to report a problem in writing and keep a copy, and gives landlords a reasonable time from the day they are told. So the writing that helps is a dated record: when you were told, when you visited, what the pest controller found and when the work was done. The Landlord Paperwork Pack has no pest letter. Its key dates tracker can hold each report and visit, and its two-page summary keeps the main rules to hand.", ["Key dates tracker for all your tenancies, in Excel", "The new rules at a glance: every key number and date on two pages"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Bed bugs by name.</b> "How to rent a safe home" mentions them once, telling tenants to "check for pests like bed bugs or carpet mites if the property is furnished". No page read for this guide says who pays to treat bed bugs that turn up part-way through a tenancy.</li>
<li><b>A number of days.</b> No page gives a deadline for dealing with pests.</li>
<li><b>Who pays the pest controller.</b> The pages set out who is responsible, not how a bill is split when the cause is mixed or unknown.</li>
<li><b>The age of the guide.</b> "How to rent a safe home" was last updated on 10 December 2020, before the renting rules changed on 1 May 2026. Its lines on pests are about the condition of the home, not about notices, but it has not been updated since.</li>
<li><b>The 29 hazards in full.</b> The regulations that list them were not read for this page.</li>
</ul>
""",
        "faq": [("Is the landlord responsible for pest control in a rented home?",
                 "GOV.UK's guide How to rent a safe home says landlords should ensure the property is free of pests and vermin, in cases where these have not been caused by the lifestyle of the tenant. It also tells landlords to maintain the structure and exterior of the property and to provide secure waste disposal facilities."),
                ("Who is responsible for mice in a rented house, the landlord or the tenant?",
                 "It turns on the cause. GOV.UK puts pests on the landlord unless the tenant's way of living caused them, and a landlord is always responsible for repairs to the structure and exterior. GOV.UK says keeping those in repair helps to keep pests out. Under the Prevention of Damage by Pests Act 1949 a council can serve a notice about rats or mice on the owner, the occupier, or both."),
                ("How long does a landlord have to deal with rats or mice?",
                 "No official page gives a number of days. GOV.UK says landlords are generally allowed a reasonable period of time, after being made aware of an issue, to put it right, and that what is reasonable depends on the circumstances."),
                ("Can the council make a landlord deal with rats?",
                 "Yes. Section 4 of the Prevention of Damage by Pests Act 1949 lets a council serve a notice on the owner or occupier requiring reasonable steps, which can include treatment and structural repairs. Under section 5, if the steps are not taken the council can do the work and recover its reasonable costs, and not taking them is an offence."),
                ("Are bed bugs the landlord's responsibility?",
                 "GOV.UK does not answer this by name. Its general line is that landlords should ensure the home is free of pests unless the tenant's lifestyle caused them, and it tells tenants to check a furnished home for bed bugs before renting. No official page read for this guide says who pays when bed bugs appear part-way through a tenancy."),
                ("Can a landlord charge the tenant for pest control?",
                 "GOV.UK says a tenant may have to pay the cost to repair damage that they have caused, and that a landlord's duty on pests does not cover those caused by the tenant's lifestyle. It does not set out how a pest control bill is claimed. This site's suggestion is to get the cause in writing from a pest controller before asking the tenant to pay.")],
        "sources": [(SRC_SAFE_HOME, "GOV.UK: How to rent a safe home (updated 10 December 2020, applies to England)"),
                    (SRC_FFHH, "GOV.UK: Guide for landlords: Homes (Fitness for Human Habitation) Act 2018 (published 6 March 2019)"),
                    (SRC_PESTS_ACT, "legislation.gov.uk: Prevention of Damage by Pests Act 1949, Part I (sections 2 to 6)"),
                    (SRC_REPORT_PEST, "GOV.UK: Report a pest problem")],
    },
    {
        "path": "renters-rights-act-summary-for-landlords/",
        "short": "The Renters' Rights Act in plain English",
        "card": "For landlords: what the Renters' Rights Act changed, what is still to come and the date for each part, on one page. Each part links to its full guide.",
        "title": "Renters' Rights Act: a plain-English summary for landlords, with dates",
        "desc": "The Renters' Rights Act 2025 for private landlords in England, in plain English: what began on 1 May 2026, the landlord register from 15 December 2026, the ombudsman expected in 2028, and what is still to come. With a date-by-date table.",
        "h1": "The Renters' Rights Act: what it means for landlords, date by date",
        "lead": "The Renters' Rights Act 2025 is the law that ended section 21 'no fault' evictions in England and changed how rent is raised, how a home is advertised and how a landlord gets a home back. It did not all start at once. This page sets out what has begun, what begins this month and what is still to come, with the date for each part.",
        "checked": "3 December 2026",
        "checked_iso": "2026-12-03",
        "facts": [("Became law", "27 October 2025"),
                  ("Main rules began", "1 May 2026"),
                  ("Landlord register", "From 15 December 2026, region by region"),
                  ("Landlord ombudsman", "Joining expected to be required in 2028")],
        "tool": "",
        "js": "",
        "body": f"""
<h2>The short answer</h2>
<p>The Renters' Rights Act became law on 27 October 2025 and applies to private renting in England. The government switched it on in stages. The biggest stage began on <b>1 May 2026</b>: section 21 notices ended, almost every private tenancy became a rolling one with no fixed end date, and a landlord now needs a legal reason and the right form to ask for a home back or to raise the rent. The next stage is the landlord register, which opens on <b>15 December 2026</b>. A landlord ombudsman and new standards for the state of the home come later.</p>

<h2>Date by date</h2>
<div class="tablewrap">
<table>
<thead><tr><th>Date</th><th>What happens</th><th>What a landlord does</th></tr></thead>
<tbody>
<tr><td>27 October 2025</td><td>The Act became law (Royal Assent).</td><td>Nothing changed on this day.</td></tr>
<tr><td>27 December 2025</td><td>Councils got stronger powers to inspect homes, ask for documents and get information from other bodies.</td><td>Answer a council's request when one comes.</td></tr>
<tr><td>1 May 2026</td><td>The main rules began, for new tenancies and for tenancies that were already running.</td><td>Follow the eight changes listed below.</td></tr>
<tr><td>31 May 2026</td><td>The last day, under the government's plan, to give tenants who were already renting the official information sheet about the changes.</td><td>If you have not given it, read <a href="../renters-rights-act-information-sheet/">the Information Sheet: who must give it and how</a>.</td></tr>
<tr><td>15 December 2026</td><td>The landlord register ("Register your rental property") opens, in the West Midlands first, then one region a month.</td><td>Find your region's 3 months on the <a href="../landlord-register/">landlord register page</a> and sign up inside them. £65 a year for each property.</td></tr>
<tr><td>14 November 2027</td><td>The last region's 3 months end. GOV.UK names 15 November 2027 as the date from which all landlords must be registered.</td><td>Be registered, with every let property on the register.</td></tr>
<tr><td>2027</td><td>The government's plan says the tenancy changes reach social housing.</td><td>Nothing for a private landlord.</td></tr>
<tr><td>2028 (expected)</td><td>Private landlords must join the new Private Rented Sector Landlord Ombudsman. The plan says landlords will be given notice of the date.</td><td>Nothing yet: there is no scheme to join and no fee has been set.</td></tr>
<tr><td>1 October 2030</td><td>Under separate energy rules, the government's stated aim is an energy rating of C for rented homes.</td><td>See <a href="../energy-performance-certificate-rented-home/">energy performance certificates</a> and the <a href="../decent-homes-standard-private-rented/">Decent Homes Standard page</a>.</td></tr>
<tr><td>2035 (planned)</td><td>A Decent Homes Standard for private rented homes. Not law yet.</td><td>See the <a href="../decent-homes-standard-private-rented/">Decent Homes Standard page</a>.</td></tr>
<tr><td>No date yet</td><td>Awaab's Law (set times to deal with serious hazards such as damp and mould) for private renting. The government is consulting.</td><td>See <a href="../damp-and-mould-landlord-duties/">damp and mould: a landlord's duties</a>.</td></tr>
</tbody>
</table>
</div>
<p class="small">The rows for 27 October 2025 to 1 May 2026, 2027 and 2028 come from the government's roadmap. The register rows come from GOV.UK's guidance on the register. The last three rows come from this site's own guides, which were checked against GOV.UK on 1 December 2026.</p>

<h2>The eight changes that began on 1 May 2026</h2>
<p>These are the eight things the government's roadmap lists for the first stage. Each one has its own guide on this site.</p>
<ol>
<li><b>Section 21 has gone.</b> A landlord can no longer ask a tenant to leave without giving a reason. If you gave a section 21 notice before 1 May 2026, read <a href="../section-21-notice-still-valid/">is a section 21 notice still valid?</a></li>
<li><b>Tenancies are rolling ones.</b> The roadmap says the vast majority of private tenancies, new and existing, became rolling tenancies with no fixed term. The tenant can stay until they choose to leave or until you give a valid notice with a legal reason. A tenant ends the tenancy by giving 2 months' notice: see <a href="../tenant-notice-to-leave/">a tenant's notice to leave</a>.</li>
<li><b>To get a home back you need a legal reason.</b> The reasons (called grounds) were rewritten. For selling or moving in yourself, the guide to the Act says you must give 4 months' notice and cannot use the reason in the first 12 months of a new tenancy. For rent arrears, the tenant must owe at least 3 months' rent and you give 4 weeks' notice. The notice goes on <a href="../how-to-give-form-3a-notice/">Form 3A</a>, and the <a href="../eviction-notice-checker/">eviction notice checker</a> works out the dates for every reason.</li>
<li><b>Rent can go up once a year, by one route.</b> You fill in a set form and give the tenant at least 2 months' notice. A clause in the tenancy agreement that raises the rent no longer counts. The tenant can ask a tribunal to look at the figure, and the tribunal cannot set the rent higher than you asked. See <a href="../how-to-increase-rent-form-4a/">how to increase the rent with Form 4A</a> and the <a href="../rent-increase-checker/">rent increase checker</a>.</li>
<li><b>No bidding, and no more than 1 month's rent in advance.</b> You must advertise one rent and cannot ask for, encourage or accept an offer above it. See <a href="../rental-bidding-ban/">the rental bidding ban</a> and <a href="../rent-in-advance-rules/">rent in advance</a>.</li>
<li><b>No turning people away for having children or receiving benefits.</b> You still choose your tenant and can still check that they can afford the rent. See <a href="../renting-to-tenants-with-children-or-on-benefits/">renting to tenants with children or on benefits</a>.</li>
<li><b>A tenant can ask to keep a pet.</b> You have 28 days to consider the request and must give a valid reason if you say no. See <a href="../can-landlord-refuse-pet/">can a landlord refuse a pet?</a></li>
<li><b>Bigger penalties.</b> Councils can give a penalty of up to £7,000 for a breach and up to £40,000 for a serious or repeated one, and the most a tribunal can order a landlord to pay back in rent doubled from 12 months' rent to 24. See <a href="../landlord-fines-and-banning-orders/">landlord fines</a> and <a href="../rent-repayment-orders/">rent repayment orders</a>.</li>
</ol>

<h2>What begins this month: the landlord register</h2>
<p>GOV.UK's guidance says registration "on a regional basis will begin from 15 December 2026". Every private landlord with a home in England let on an assured or regulated tenancy must register themselves and each property. The fee is £65 a year for each property, and it is less in the first year because days before 15 November 2027 are not charged. Not registering can bring a penalty of up to £7,000.</p>
<p>Each region has 3 months to sign up. The West Midlands goes first (15 December 2026 to 14 March 2027) and the South West last (15 August to 14 November 2027). The <a href="../landlord-register/">landlord register page</a> has all nine regions, what you will be asked for, and a tool that finds your dates.</p>

<h2>What is still to come</h2>
<ul>
<li><b>The landlord ombudsman.</b> Every private landlord will have to join, including those who use an agent. Tenants will be able to complain to it free of charge, and it will be able to order an apology, information, work to put things right or compensation. The roadmap expects joining to be required in 2028. No fee has been set: the guide to the Act says only that the government expects "a small annual fee" for each property.</li>
<li><b>A Decent Homes Standard</b> for private rented homes, planned for 2035 and not law yet.</li>
<li><b>Awaab's Law</b> for private renting, with no start date yet.</li>
</ul>

<h2>What this page cannot tell you</h2>
<ul>
<li><b>The ombudsman's start date and fee.</b> Neither has been published. This page will change when they are.</li>
<li><b>Whether a later date will move.</b> The roadmap was published on 13 November 2025 and is a plan. The dates for 2027 and later are the government's stated plans, not dates fixed in law.</li>
<li><b>Wales, Scotland and Northern Ireland.</b> This page is about private renting in England. The guide to the Act says the ban on turning away families and people on benefits was also extended to Wales and Scotland. Everything else here is for England.</li>
</ul>

{shop.writing(SITE_ID, "../", "Almost every change on this page ends in a piece of paper: a set form for a rent increase, a set form to ask for a home back, a written answer to a pet request within 28 days, a letter when rent is late. The forms themselves are free on GOV.UK. What they do not give you is a way to check your dates and boxes before you sign, or the plain letters that go around them.", ["Checklist for Form 4A, question by question", "Checklist before you give Form 3A", "Three letters, from a friendly reminder to the last one before a notice", "A record of how and when you gave a notice"])}

<p>For the full list of what the rules ask of you, in the order you meet it, use the <a href="../landlord-checklist-renters-rights-act/">checklist for private landlords</a>.</p>
""",
        "faq": [("When did the Renters' Rights Act come into force?",
                 "The Act became law on 27 October 2025. The government's roadmap brought it in by stages. The main rules, including the end of section 21 and the move to rolling tenancies, began on 1 May 2026. The landlord register opens from 15 December 2026, one region at a time."),
                ("Has section 21 been abolished?",
                 "Yes. The government's roadmap lists the abolition of section 21 'no fault' evictions as the first change of the stage that began on 1 May 2026. A private landlord in England now needs one of the legal reasons, and gives notice on Form 3A."),
                ("Does the Renters' Rights Act apply to tenancies that started before 1 May 2026?",
                 "Yes. The roadmap says the new tenancy rules apply to both new and existing tenancies. A landlord with an existing written agreement did not need to issue a new one, but under the government's plan had to give the tenant the official information sheet on or before 31 May 2026."),
                ("How much notice does a landlord have to give under the Renters' Rights Act?",
                 "It depends on the reason. The government's guide to the Act gives 4 months for selling or for the landlord or close family moving in, and neither can be used in the first 12 months of a new tenancy. For rent arrears of at least 3 months' rent it is 4 weeks. Other reasons have other periods."),
                ("How often can a landlord put the rent up now?",
                 "Once a year. The roadmap says landlords must follow the revised section 13 procedure and give the tenant a notice of the proposed increase at least 2 months before it takes effect. The guide to the Act says increases by any other means, such as a rent review clause, are not permitted."),
                ("When do landlords have to join the landlord register?",
                 "GOV.UK's guidance says registration begins on a regional basis from 15 December 2026. Each region has a 3-month registration period, from the West Midlands (15 December 2026 to 14 March 2027) to the South West (15 August to 14 November 2027). The annual fee is £65 for each property."),
                ("When does the landlord ombudsman start?",
                 "The roadmap says the government expects landlords to be required to be members in 2028, once the Secretary of State is confident the service is ready, and that landlords will be given sufficient notice. No start date and no fee had been published when this page was checked."),
                ("Does the Renters' Rights Act apply in Wales or Scotland?",
                 "The tenancy changes on this page are for England. The government's guide to the Act says the ban on rental discrimination against people with children or on benefits was extended to Wales and Scotland by agreement with their governments.")],
        "sources": [(SRC_RRA_ROADMAP, "Implementing the Renters' Rights Act 2025: our roadmap (published 13 November 2025)"),
                    (SRC_RRA_GUIDE, "Guide to the Renters' Rights Act (last updated 6 November 2025)"),
                    (SRC_REGISTER, "Register your rental property service: guidance for landlords (published 29 October 2026)")],
    },
    {
        "path": "breathing-space-rent-arrears/",
        "short": "Breathing space and eviction for rent arrears",
        "card": "If you owe rent and get free debt advice, you can apply for a breathing space: a free 60-day pause on enforcement action and creditor contact. How it protects you, the timeline, and where to get help.",
        "title": "Breathing space if you owe rent in England: protection from eviction",
        "desc": "Breathing space is a free 60-day protection from enforcement action and creditor contact when you are in debt and get free debt advice. What it means for rent arrears and eviction, and where to get help.",
        "h1": "Breathing space: how it protects tenants in rent arrears",
        "lead": "If you owe your landlord rent in England or Wales and you get free debt advice, you can apply for a breathing space. It is a free, temporary protection that stops your landlord from taking enforcement action on the debt while you sort out your finances. Breathing space is part of the Debt Respite Scheme. This page explains how it works, what happens when it ends, and where to get help.",
        "checked": "6 December 2026",
        "checked_iso": "2026-12-06",
        "facts": [("What breathing space is", "A free 60-day pause on enforcement and creditor contact; longer (60+ days) if in mental health crisis treatment"),
                  ("Where to apply", "Through a free debt adviser, not directly to your landlord"),
                  ("Rent still due", "Breathing space pauses old debt but rent coming due must still be paid if you can"),
                  ("After it ends", "If the landlord starts eviction after breathing space, the earliest court date is usually 8 weeks from the end")],
        "tool": "",
        "js": "",
        "body": f"""
<h2>What breathing space is</h2>
<p>Breathing space is a legal protection under the Debt Respite Scheme, run by the government. GOV.UK says:</p>
<ul>
<li><b>It is free.</b> You do not pay to set it up or use it.</li>
<li><b>It lasts 60 days.</b> A standard breathing space runs for 60 days from the day a debt adviser sets it up.</li>
<li><b>It can last longer in a mental health crisis.</b> If you are in mental health crisis treatment, the breathing space runs as long as your treatment lasts, plus 30 extra days.</li>
<li><b>It stops enforcement action.</b> Your landlord must not serve an eviction notice, take court action, or use other enforcement while your breathing space is running.</li>
<li><b>It stops creditor contact on old debt.</b> Your landlord cannot contact you about rent you owed when the breathing space started.</li>
</ul>

<h2>How to get breathing space</h2>
<p>You apply through a free debt adviser, not to your landlord or the court. GOV.UK lists:</p>
<ul>
<li><b>MoneyHelper debt advisers:</b> <a href="https://www.moneyhelper.org.uk/en/about-us/contact-us" rel="noopener">moneyhelper.org.uk</a>. They handle most breathing space applications.</li>
<li><b>Shelter:</b> <a href="https://www.shelter.org.uk/get_help" rel="noopener">shelter.org.uk</a>. Free housing advice and support.</li>
<li><b>Citizens Advice:</b> <a href="https://www.citizensadvice.org.uk/" rel="noopener">citizensadvice.org.uk</a>. Free local advice services.</li>
<li><b>StepChange Debt Charity:</b> <a href="https://www.stepchange.org/" rel="noopener">stepchange.org</a>. Phone and online debt advice.</li>
</ul>
<p>Tell the adviser you want to apply for a breathing space. They will check that you:</p>
<ul>
<li>Are not an undischarged bankrupt or in a formal insolvency arrangement.</li>
<li>Are in financial difficulty and need breathing space to sort it out.</li>
<li>Have not had a breathing space in the last 12 months.</li>
</ul>

<h2>Rent that falls due during breathing space</h2>
<p>Breathing space stops your landlord chasing rent you owed before it starts. But it does not pause rent coming due during those 60 days.</p>
<ul>
<li><b>Rent coming due is still due.</b> GOV.UK calls this "ongoing liability". You must pay it if you can.</li>
<li><b>Your landlord can contact you about it.</b> While your breathing space is running, your landlord can contact you about rent coming due, but not about old arrears.</li>
<li><b>If you do not pay new rent,</b> a standard (60-day) breathing space may end early. The government's guidance says the adviser might cancel it. This does not apply to mental health crisis breathing space.</li>
</ul>

<h2>What happens when breathing space ends</h2>
<p>Breathing space runs for 60 days (or longer in a mental health crisis). After it ends, the protection stops and your landlord can act again.</p>
<ul>
<li><b>If a notice was given before breathing space started:</b> Any eviction notice given before your breathing space begins stays stopped during those 60 days. After breathing space ends, your landlord has 8 weeks from the end date to give you possession by any means — court order, bailiffs or any other way. If they do not act in that 8 weeks, they must start the whole process again, giving a new notice.</li>
<li><b>If no notice was given yet:</b> After breathing space ends, your landlord can serve a new notice. The usual notice periods apply (see the <a href="../rent-arrears-eviction/">guide to eviction for rent arrears</a>).</li>
</ul>

<h2>What happens during breathing space</h2>
<p>GOV.UK says your landlord <b>must not</b>:</p>
<ul>
<li>Serve an eviction notice for rent owed before the breathing space started, unless a court has given permission.</li>
<li>Take court proceedings, or any other action to recover the property or the money, unless a court has given permission.</li>
<li>Contact you to ask for payment of that debt, unless a court has given permission.</li>
<li>Charge interest or other charges on the debt.</li>
</ul>
<p>Your landlord can still:</p>
<ul>
<li>Contact you about rent due during the breathing space (ongoing rent).</li>
<li>Contact you if you ask them to, or to answer your questions.</li>
<li>Accept payments if you offer them (breathing space is not a payment holiday).</li>
<li>Serve a notice for a reason that is not about rent (for example, breach of tenancy or antisocial behaviour), if a court has given permission.</li>
</ul>

<h2>After breathing space ends: sorting out your debt</h2>
<p>Breathing space gives you time to sort out your finances, but it ends. At the end of those 60 days (or longer), you will need a plan.</p>
<ul>
<li><b>Talk to your adviser before it ends.</b> They can help you work out a repayment plan with your landlord, or look at other options.</li>
<li><b>Keep making payments if you can.</b> Even during breathing space, any rent you can pay will reduce what you owe.</li>
<li><b>Ask about an arrangement with your landlord.</b> Some landlords will agree to a repayment plan instead of going to court. Your adviser can help negotiate.</li>
<li><b>Get advice in time.</b> As breathing space is about to end, do not wait — contact your adviser to discuss next steps.</li>
</ul>

<h2>Important things to know</h2>
<ul>
<li><b>Breathing space is for England and Wales.</b> The scheme runs in both countries under the same rules.</li>
<li><b>It is not about being in arrears.</b> You can apply for breathing space even if you have never missed a payment, as long as a debt adviser thinks you are in financial difficulty.</li>
<li><b>Your landlord finds out when you tell them or when the adviser does.</b> You should tell your landlord in writing that you are in a breathing space, so they know the protection has started.</li>
<li><b>It stays confidential.</b> Your landlord cannot tell other creditors or tenants about it.</li>
</ul>

<h2 id="questions">Common questions</h2>
<dl>
<dt>What is the difference between breathing space and an arrangement with my landlord?</dt>
<dd>An arrangement is a plan agreed between you and your landlord to repay arrears over time. Breathing space is a legal protection that stops your landlord acting. You can use breathing space to get advice and work toward an arrangement.</dd>
<dt>What happens if I cannot pay the rent coming due during breathing space?</dt>
<dd>You should tell your landlord and your adviser straight away. For a standard (60-day) breathing space, the adviser might cancel it if you do not pay. For a mental health crisis breathing space, it stays in place.</dd>
<dt>Can my landlord go to court during breathing space?</dt>
<dd>Not for rent arrears or money owed before the breathing space started, unless a court has given permission. For other reasons (breach of tenancy, for example), a court can give permission.</dd>
<dt>What is "ongoing liability"?</dt>
<dd>It is rent that comes due during the breathing space. It is not part of the protected debt, so your landlord can contact you about it and you must try to pay it if you can.</dd>
<dt>How long does the 8-week period after breathing space last?</dt>
<dd>8 weeks from the last day of your breathing space. If your landlord served a notice before breathing space started, they have those 8 weeks to enforce it. After 8 weeks, the notice is out of date and they would need to start again.</dd>
</dl>
{SUPPORT_FAQ}
""",
        "faq": [("What is the Debt Respite Scheme?",
                 "The government scheme that runs breathing space. GOV.UK says it gives people in debt a temporary breathing space while they seek debt advice and work out a plan."),
                ("Can I get breathing space if I owe other debts as well as rent?",
                 "Yes. Breathing space is for all your debts, not just rent. The adviser will help you understand all of them and sort out a plan."),
                ("Can my landlord refuse to accept breathing space?",
                 "No. Breathing space is a legal right. Your landlord must follow the rules once you apply through an adviser, even if they disagree."),
                ("What if my landlord does not know about breathing space?",
                 "You should tell them in writing. Send a letter or email saying you have a breathing space, the start and end dates, and that it means they cannot take enforcement action on the old debt. Keep a copy."),
                ("Can I cancel my breathing space early?",
                 "Yes, you can ask the adviser to end it early if you want to. But once it is ended, you cannot start another one for 12 months.")],
        "sources": [(SRC_BREATHING, "Debt Respite Scheme (Breathing Space) guidance for creditors (the Insolvency Service, updated 9 June 2023)"),
                    ("https://www.gov.uk/government/publications/breathing-space-a-debt-respite-scheme", "Breathing Space: A Debt Respite Scheme (Insolvency Service)"),
                    ("https://www.moneyhelper.org.uk/en", "MoneyHelper: free debt and money advice"),
                    ("https://www.shelter.org.uk/get_help", "Shelter: free housing advice")],
    },
]

# ---------- How much notice to give a tenant (added 6 Dec 2026) ----------
# One page for landlords with every notice period in one place: each reason to end a tenancy (read from grounds.json,
# so it stays in step with the checker), a rent increase, entering the home, a lodger and the tenant's own notice.
# It reuses the date tool from the Form 3A guide, with the answer worded for this page and the pack box under it.
_F3 = next(t for t in TOPICS if t["path"] == "how-to-give-form-3a-notice/")
_NT_TOOL, _NT_JS = _F3["tool"], _F3["js"]
for _old, _new in [("<h2>Find the date for question 2.1</h2>", "<h2>Work out the dates for your notice</h2>"),
                   ('<div id="f3out" aria-live="polite"></div>\n', '<div id="f3out" aria-live="polite"></div>\n' + shop.fit(SITE_ID, "../"))]:
    assert _NT_TOOL.count(_old) == 1, _old
    _NT_TOOL = _NT_TOOL.replace(_old, _new)
for _old, _new in [("'<div class=\"big\">Question 2.1: '+nice(given)+'</div>'", "'<div class=\"big\">Earliest court date: '+nice(given)+'</div>'"),
                   ("'<div class=\"big\">Question 2.1: '+nice(end)+'</div>'", "'<div class=\"big\">Earliest court date: '+nice(end)+'</div>'"),
                   ("  out.innerHTML='<div class=\"result\">'+h+", "  items.push('This is also the date to write in question 2.1 of Form 3A.');\n  out.innerHTML='<div class=\"result\">'+h+"),
                   ("  out.scrollIntoView(", "  if(window.showFit)showFit(gs.some(function(g){return ['8','10','11'].indexOf(g.g)>=0;})?'arrears':'notice');\n  out.scrollIntoView(")]:
    assert _NT_JS.count(_old) == 1, _old
    _NT_JS = _NT_JS.replace(_old, _new)
_NT_BY = {g["g"]: g for g in grounds}
_NT_KEYS = ["1", "1A", "4A", "6", "7", "9", "8", "10", "11", "7B", "12", "13", "14ZA", "15", "17", "7A", "14"]
_NT_ROWS = []
for _label, _shown in [("4 months", "4 months"), ("2 months", "2 months"), ("4 weeks", "4 weeks"), ("2 weeks", "2 weeks"), ("No waiting time", "No notice period")]:
    _gs = [_NT_BY[k] for k in _NT_KEYS if _NT_BY[k]["notice"] == _label]
    assert _gs, _label
    _NT_ROWS.append(f'<tr><td class="n">{e(_shown)}</td><td>' + "<br>".join(f'Ground {e(g["g"])}: {e(g["name"])}' for g in _gs) + "</td></tr>")
assert sum(r.count("Ground ") for r in _NT_ROWS) == len(_NT_KEYS)
_NT_PAGE = {
    "path": "how-much-notice-to-give-a-tenant/",
    "short": "How much notice to give a tenant",
    "card": "For landlords: the notice you must give for each reason to end a tenancy, to put the rent up and to enter the home, all on one page. With a tool for your dates.",
    "title": "How much notice does a landlord have to give a tenant? (England)",
    "desc": "Landlord notice periods in England under the Renters' Rights Act: ending a tenancy (none to 4 months), a rent increase (2 months), entering the home (24 hours).",
    "h1": "How much notice does a landlord have to give a tenant?",
    "lead": "It depends on what the notice is for. Since 1 May 2026, when the Renters' Rights Act changes began, a private landlord in England who wants the home back gives notice on Form 3A, and the least notice allowed depends on the legal reason: from none at all to 4 months. Putting the rent up needs 2 months' notice on Form 4A, and entering the home needs at least 24 hours. This page puts them in one place, with a tool for your dates.",
    "checked": "6 December 2026",
    "checked_iso": "2026-12-06",
    "needs_grounds": True,
    "facts": [("Ending the tenancy", "None to 4 months, by reason"),
              ("Moving in or selling", "4 months, cannot end in the first year"),
              ("Rent increase", "At least 2 months, on Form 4A"),
              ("Entering the home", "At least 24 hours")],
    "tool": _NT_TOOL,
    "js": _NT_JS,
    "body": f"""
<p>This guide is written for landlords. If you are a tenant who has been given a notice, use the <a href="../eviction-notice-checker/">eviction notice checker</a>. If you want to leave, see <a href="../tenant-notice-to-leave/">how much notice a tenant has to give</a>.</p>

<h2>The short answer</h2>
<div class="tablewrap"><table>
<thead><tr><th>What the notice is for</th><th>Least notice</th><th>How</th></tr></thead>
<tbody>
<tr><td>You or close family will move in, or you are selling (Grounds 1 and 1A)</td><td>4 months, and it cannot end in the first 12 months of the tenancy</td><td>Form 3A</td></tr>
<tr><td>Rent arrears (Grounds 8, 10 and 11)</td><td>4 weeks</td><td>Form 3A</td></tr>
<tr><td>The tenancy agreement is broken, the home or furniture is damaged, or the tenant gave false information (Grounds 12, 13, 15 and 17)</td><td>2 weeks</td><td>Form 3A</td></tr>
<tr><td>Antisocial behaviour or crime (Grounds 7A and 14)</td><td>None: you can apply to court straight away, but the court cannot make an order until 14 days after the notice</td><td>Form 3A</td></tr>
<tr><td>Putting the rent up</td><td>2 months</td><td>Form 4A</td></tr>
<tr><td>Entering the home to inspect it or do repairs</td><td>24 hours</td><td>Notice to the tenant</td></tr>
</tbody>
</table></div>
<p>A section 21 "no-fault" notice can no longer be given. Since 1 May 2026 every notice to get the home back is given on Form 3A and names at least one legal reason, called a ground.</p>

<h2>Ending a tenancy: the notice for each reason</h2>
<p>These are the reasons a private landlord is most likely to use, grouped by the least notice the law allows. The other {len(grounds) - len(_NT_KEYS)} reasons are for particular landlords or situations, such as social and supported housing, farms, universities, a mortgage lender selling the home or the landlord's own lease coming to an end. The <a href="../eviction-notice-checker/">eviction notice checker</a> lists all {len(grounds)}.</p>
<div class="tablewrap"><table>
<thead><tr><th>Least notice</th><th>Reasons (grounds)</th></tr></thead>
<tbody>
{chr(10).join(_NT_ROWS)}
</tbody>
</table></div>
<p>For Grounds 7A and 14 you can apply to the court as soon as you have given the notice, but GOV.UK's grounds guidance says the court cannot make a possession order until 14 days after the date you gave it.</p>

<h2>Rules that change the date</h2>
<ul>
<li><b>Count from the day the notice is served.</b> The Form 3A guidance says the notice period begins on the day the notice is served on the tenant or tenants. It calls handing it over in person the most reliable method, and it does not say which day a posted notice counts as served, so leave extra days if you post it. See <a href="../proof-of-serving-a-notice/">how to prove you gave it</a>.</li>
<li><b>More than one reason:</b> wait until the longest notice period has run out. The government's example is a notice using Ground 8 (4 weeks) and Ground 7 (2 months) served on 1 June 2026: the landlord must wait until 1 August 2026. The one exception is antisocial behaviour: with Ground 7A or 14 on the notice you can apply to the court on the day you serve it, even if other reasons on it need longer.</li>
<li><b>Moving in and selling (Grounds 1 and 1A)</b> cannot be used in the first 12 months of a tenancy. You can give the notice during that time, but it cannot end before the 12 months are over.</li>
<li><b>More notice is allowed, less is not.</b> Form 3A's own notes say you must give at least the least notice for your reasons, though you may choose to give more.</li>
<li><b>Ground 8 also needs a level of arrears:</b> at least 3 months' rent owed if rent is paid monthly, or 13 weeks' rent if it is paid weekly or fortnightly, both when you give the notice and at the court hearing. See <a href="../rent-arrears-eviction/">eviction for rent arrears</a>.</li>
</ul>

<h2>When the notice runs out</h2>
<ul>
<li><b>The tenant does not have to leave straight away.</b> Form 3A's notes tell the tenant that if they stay, the landlord must apply to the court, and the court decides whether they must leave. So if the tenant has not left by the date in the notice, you apply to the court for a possession order. See <a href="../possession-order-court-and-bailiffs/">possession orders, the court and bailiffs</a>.</li>
<li><b>Do not leave it too long.</b> For a notice given on or after 1 May 2026 you usually have up to 12 months to apply to the court.</li>
<li>Step by step, from choosing the reason to filling in the form: <a href="../how-to-give-form-3a-notice/">how to give a Form 3A notice</a>, and <a href="../proof-of-serving-a-notice/">how to prove you gave it</a>.</li>
</ul>

<h2>Putting the rent up: 2 months on Form 4A</h2>
<ul>
<li><b>Form 4A, every time,</b> even if the tenant has already agreed to the new rent.</li>
<li><b>At least 2 months</b> before the new rent starts, and Form 4A says the new rent must start at the beginning of a rent period: if a monthly tenancy began on the 20th, on the 20th.</li>
<li><b>Once a year</b> at most: at least a year after the last increase took effect, and not in the first year of the tenancy.</li>
<li>The tenant can ask the First-tier Tribunal to decide the rent. Form 4A says the tribunal must receive their application before the new rent starts.</li>
</ul>
<p>Find the earliest start date with the <a href="../rent-increase-checker/">rent increase checker</a>, and see <a href="../how-to-increase-rent-form-4a/">how to put the rent up with Form 4A</a>.</p>

<h2>Entering the home: at least 24 hours</h2>
<p>GOV.UK's guide for landlords says you must give the tenant at least 24 hours' notice to inspect the home or do repairs, "although immediate access may be possible in emergencies". Its page for tenants adds that the visit should be at a reasonable time of day. More on <a href="../landlord-access-to-property/">entering the home you let</a>.</p>

<h2>A lodger in your own home</h2>
<p>A lodger who lives in your own home is given notice in a different way from a tenant, not on Form 3A. GOV.UK's guide to renting a room says:</p>
<ul>
<li><b>If they share your kitchen, bathroom or living room</b> (or your family's), they are likely to be an "excluded occupier". You only need to give "reasonable notice", usually the length of the rental payment period, such as one week if they pay weekly. It does not have to be in writing, and you will not have to go to court.</li>
<li><b>If they share none of those rooms with you,</b> they are likely to have "basic protection": you must give a written notice to quit, often at least 4 weeks, and you need a court order if they do not leave.</li>
</ul>
<p>See <a href="../renting-a-room-to-a-lodger/">renting a room to a lodger</a>.</p>

<h2>When the tenant gives you notice</h2>
<p>GOV.UK tells landlords that the most notice you can ask a tenant for is 2 months, and that if the tenancy agreement does not say, the tenant needs to give at least 2 months. The notice must be in writing (a letter, email or text all count) and end the tenancy on a day the rent is due or the day before. You can agree a shorter time in writing. If the tenancy began before 1 May 2026, GOV.UK says the notice depends on what type of tenancy it is. What to check and how to answer: <a href="../reply-to-tenant-notice-to-leave/">replying to a tenant's notice to leave</a>.</p>

{shop.writing(SITE_ID, "../", "Whatever the notice is for, the date is what gets checked. The notice period counts from the day the notice is served, so keep a copy of every notice you give, with a note of the day you gave it and how.", ["Checklist before you give Form 3A", "Cover letter to send with Form 3A", "A record of how and when you gave a notice", "Checklist for Form 4A, question by question"])}
""",
    "faq": [("How much notice does a landlord have to give a tenant in England?",
             "It depends on the reason. Since 1 May 2026 a private landlord who wants the home back must give notice on Form 3A, naming a legal reason, and give at least the notice set for that reason: 4 months to move in or sell, 4 weeks for rent arrears, 2 weeks for a broken tenancy agreement or damage, and none for antisocial behaviour or crime. Putting the rent up needs 2 months' notice on Form 4A."),
            ("Can a landlord still give a section 21 notice?",
             "No. Since 1 May 2026 a private landlord in England cannot give a section 21 'no-fault' notice. A notice to get the home back is given on Form 3A and names at least one legal reason."),
            ("Can I give notice in the first year of the tenancy?",
             "For most reasons, yes. The moving in and selling reasons (Grounds 1 and 1A) cannot be used in the first 12 months of a tenancy: you can give the notice during that time, but it cannot end before the 12 months are over."),
            ("Does the tenant have to leave when the notice ends?",
             "Not straight away. Form 3A's notes tell the tenant that if they stay, the landlord must apply to the court, and the court decides whether they must leave. For a notice given on or after 1 May 2026 the landlord usually has up to 12 months to apply."),
            ("How much notice does a landlord need to give to enter the property?",
             "At least 24 hours, to inspect the home or do repairs, and GOV.UK's page for tenants says at a reasonable time of day. GOV.UK's guide for landlords says immediate access may be possible in emergencies."),
            ("How much notice does a tenant have to give?",
             "GOV.UK says the most notice a landlord can ask for is 2 months, and that if the tenancy agreement does not say, the tenant needs to give at least 2 months. It must be in writing and end on a day the rent is due or the day before. A shorter time can be agreed in writing.")],
    "sources": [(SRC_GROUNDS, "Grounds for possession: guidance for landlords and letting agents"),
                (SRC_NOTICE, "Evicting tenants: giving notice"),
                (SRC_REPOSSESS, "Repossessing your privately rented property after 1 May 2026"),
                (SRC_FORMS_PAGE, "Assured tenancy forms (Form 3A and its guidance for private landlords, and Form 4A)"),
                (SRC_L_RENT, "Rent increases: a guide for landlords"),
                (SRC_MR, "Apply for an open market rent determination"),
                (SRC_LL_REPAIRS, "Renting out a property: making repairs"),
                (SRC_PR_RIGHTS, "Private renting: your rights and responsibilities"),
                (SRC_LEAVE, "If your tenant wants to leave: a guide for landlords"),
                (SRC_BEFORE, "If the tenancy started before 1 May 2026"),
                (SRC_ROOM_TYPE, "Rent a room in your home: your lodger's tenancy type"),
                (SRC_ROOM_END, "Rent a room in your home: ending a letting")],
}
TOPICS.insert(TOPICS.index(_F3) + 1, _NT_PAGE)

TOPIC_CARDS = "\n".join(f'<a href="{t["path"]}"><b>{e(t["short"])}</b>{e(t["card"])}</a>' for t in TOPICS)

GUIDE_CARDS = "\n".join(f'<a href="{g["path"]}"><b>{e(g["short"])}</b>{e(g["card"])}</a>' for g in GUIDES)
GUIDE_LINKS ="\n".join(f'<li><a href="../{g["path"]}">{e(g["short"])}</a>: {e(g["card"])}</li>' for g in GUIDES)

# ---------- Home ----------
home = f"""
<h1>Check a renting notice in England, free</h1>
<p class="lead">The renting rules in England changed on 1 May 2026. These free checkers tell you, in plain English, whether the dates on an eviction notice or a rent increase follow the new rules.</p>
{shop.start_here(SITE_ID)}
<div class="tools">
<a href="eviction-notice-checker/"><b>Eviction notice checker</b>Pick the reason on the notice and the date it was given. See how much notice the landlord must give and the earliest day they can go to court.</a>
<a href="rent-increase-checker/"><b>Rent increase checker</b>Enter a few dates to see the earliest day a new rent can start, and whether a proposed date is too soon.</a>
</div>

<h2>The new rules at a glance</h2>
<div class="card">
<ul>
<li><b>Evictions need a reason.</b> A landlord must give a written notice on Form 3A that says which legal reason they are using. Each reason has its own minimum notice period, from none at all up to 4 months. Landlords: see <a href="how-to-give-form-3a-notice/">how to give a Form 3A notice</a>.</li>
<li><b>You do not have to leave when the notice runs out.</b> The landlord has to ask a court for a possession order first.</li>
<li><b>"No-fault" section 21 notices are on the way out.</b> One given before 1 May 2026 usually cannot be used to start an eviction after 31 July 2026.</li>
<li><b>Rent can go up once a year at most</b>, and not in the first 12 months of a new tenancy. The landlord must use Form 4A and give at least 2 months' notice. Landlords: see <a href="how-to-increase-rent-form-4a/">how to put the rent up with Form 4A</a>.</li>
<li><b>Tenants can <a href="challenge-rent-increase/">challenge a rent increase</a></b> that is above the market rent by asking the First-tier Tribunal to decide.</li>
<li><b>Rent in advance is capped.</b> After you sign, a landlord can ask for no more than 1 month's rent in advance, and nothing before you sign.</li>
<li><b>No bidding wars.</b> The advert must show a price and the landlord cannot accept or encourage offers above it.</li>
<li><b>Tenants can leave with 2 months' notice</b>, given in writing. A shorter time can be agreed in writing. Find <a href="tenant-notice-to-leave/">the earliest day your tenancy can end</a>.</li>
<li><b>You can ask to keep a pet.</b> The landlord must consider the request and should give a reason if they say no.</li>
<li><b>Landlords must join a new register.</b> It opens on 15 December 2026 in the West Midlands, then one region at a time. See <a href="landlord-register/">when each region opens and what it costs</a>.</li>
</ul>
</div>
<p>Sources: GOV.UK guides for <a href="{SRC_TENANTS}" rel="noopener">tenants</a>, on <a href="{SRC_NOTICE}" rel="noopener">giving notice</a>, on <a href="{SRC_GROUNDS}" rel="noopener">reasons for eviction</a> and on <a href="{SRC_RENT}" rel="noopener">rent increases</a>.</p>

<h2 id="guides">Guides to the most common eviction reasons</h2>
<div class="tools">
{GUIDE_CARDS}
</div>

<h2 id="renting-questions">Guides to other renting questions</h2>
<div class="tools">
{TOPIC_CARDS}
</div>

{('<h2 id="landlords">For landlords</h2>' + chr(10) + '<div class="tools">' + chr(10) + shop.home_card(SITE_ID) + chr(10) + '</div>' + chr(10)) if shop.on_sale(SITE_ID) else ""}
<h2>Who is this for?</h2>
<p>Private tenants who have had a notice and want to know where they stand, and landlords who want to get their dates right before sending one. It covers private renting in England only.</p>
<p>Landlords: start with the <a href="landlord-checklist-renters-rights-act/">checklist for private landlords</a>, which puts every rule on this site in one list.</p>
<p>Worried about your job? Our sister site <a href="https://jobrightscheck.co.uk/">Job Rights Check</a> has a free checker for the unfair dismissal rule that changes on 1 January 2027.</p>
<p>Let a holiday home or a room to visitors? Our sister site <a href="https://hostrulescheck.co.uk/">Host Rules Check</a> shows which places in the UK charge a visitor levy and what a host must do.</p>
"""
page("", "Fair Notice: free renting notice checkers for England",
     "Free checkers for England's renting rules since 1 May 2026: the notice period for every eviction ground and the earliest day a rent increase can start.",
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
{shop.fit(SITE_ID, "../")}
<div class="note"><b>Important:</b> this is a guide to the dates only. A notice can be wrong for other reasons, and a court makes the final decision. If you have been given a notice, get free advice from <a href="https://england.shelter.org.uk/" rel="noopener">Shelter</a> or <a href="https://www.citizensadvice.org.uk/housing/" rel="noopener">Citizens Advice</a> as soon as you can.</div>

<h2>Guides to the most common reasons</h2>
<ul>
{GUIDE_LINKS}
</ul>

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
  var fb=$('fit');if(fb)fb.classList.add('hidden');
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
  if(window.showFit)showFit(['8','10','11'].indexOf(key)>=0?'arrears':'notice');
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
</script>"""

page("eviction-notice-checker/",
     "Eviction notice checker: notice period for every ground (England)",
     "Pick the ground on the Form 3A notice and the date it was given to see the notice period and the earliest court date. Free, for England after 1 May 2026.",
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
{shop.fit(SITE_ID, "../")}
<div class="note"><b>Important:</b> this checks the timing rules only. It does not tell you whether the new rent is a fair amount. If you think an increase is above the market rent, you can ask the First-tier Tribunal to decide. See <a href="../challenge-rent-increase/">how to challenge a rent increase</a>.</div>

<h2>The rent increase rules in England</h2>
<ul>
<li>A landlord can only put the rent up <b>once a year</b>.</li>
<li>The rent cannot go up in the <b>first year</b> of a tenancy.</li>
<li>The landlord must use <b>Form 4A</b> ("Landlord's notice proposing a new rent") and give it to the tenant <b>at least 2 months</b> before the new rent starts.</li>
<li>This process must be followed <b>every time</b>, even if the landlord and tenant have already agreed the increase between themselves.</li>
<li>The next increase cannot start until <b>at least a year after the last one took effect</b>. That includes increases made before 1 May 2026.</li>
<li>The form can be handed over in person, sent by post, or sent by email if the tenancy agreement allows email.</li>
<li>Landlords: see <a href="../how-to-increase-rent-form-4a/">how to fill in and give Form 4A, step by step</a>.</li>
<li>A tenant who thinks the new rent is higher than the open market rent can ask the <b>First-tier Tribunal</b> to decide what the rent should be. The tribunal must get the application before the new rent starts: see <a href="../challenge-rent-increase/">how to challenge a rent increase</a>.</li>
</ul>
<p>Sources: GOV.UK, <a href="{SRC_RENT}" rel="noopener">Rent increases: a guide for landlords</a> and <a href="{SRC_TENANTS}" rel="noopener">Renters' Rights Act: overview for tenants</a>. Checked on {CHECKED}.</p>
"""

rent_js = "<script>\n" + DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
$('notice').value=today();
$('go').addEventListener('click',function(){
  var ts=parseDay($('tstart').value),last=parseDay($('last').value),n=parseDay($('notice').value),p=parseDay($('proposed').value),out=$('out');
  var fb=$('fit');if(fb)fb.classList.add('hidden');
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
  if(window.showFit)showFit('rent');
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
</script>"""

page("rent-increase-checker/",
     "Rent increase checker: when can the rent go up? (England)",
     "Enter a few dates to see the earliest day a new rent can start under the once-a-year and 2 months' notice rules in England. Free, with no sign-up.",
     rent, 1, rent_js)


# ---------- Guide pages ----------
BYKEY = {g["g"]: g for g in grounds}
GUIDE_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
$('given').value=today();
function cur(){return $('ground')?$('ground').value:KEYS[0];}
function toggle(){var b=$('startbox');if(b)b.classList.toggle('hidden',!G[cur()].min12);}
if($('ground'))$('ground').addEventListener('change',toggle);toggle();
$('go').addEventListener('click',function(){
  var key=cur(),g=G[key],given=parseDay($('given').value),out=$('out');
  if(!given){out.innerHTML='<div class="result warn"><div class="big">Please enter the date the notice was given.</div></div>';return;}
  if(given<parseDay('2026-05-01')){out.innerHTML='<div class="result warn"><div class="big">This notice was given before 1 May 2026</div>Different rules applied then. This checker covers notices given on or after 1 May 2026.</div>';return;}
  var h,items=[];
  if(g.immediate){
    h='<div class="big">No waiting time for Ground '+key+'</div>The landlord can apply to court straight away. The court cannot make an order until at least 14 days after the notice date, which is <b>'+nice(addDays(given,14))+'</b>.';
  }else{
    var end=g.m?addMonths(given,g.m):addDays(given,g.d);
    var start=g.min12&&$('start')?parseDay($('start').value):null,pushed=false;
    if(start){var yr=addMonths(start,12);if(yr>end){end=yr;pushed=true;}}
    h='<div class="big">Earliest court date: '+nice(end)+'</div>Ground '+key+' needs at least <b>'+g.notice+'</b> of notice. Counting from '+nice(given)+', the landlord cannot apply to court before <b>'+nice(end)+'</b>.';
    if(pushed)items.push('The date is later than '+g.notice+' because this reason cannot be used in the first 12 months of the tenancy.');
    else if(g.min12)items.push('Add the tenancy start date to check the first 12 months rule too.');
    items.push('If the date written on the notice is earlier than this, the notice may be too short. Get advice before doing anything.');
  }
  items.push(g.immediate?'The tenant does not have to leave unless a court orders it.':'The tenant does not have to leave when the notice period ends. The landlord must get a court order first.');
  out.innerHTML='<div class="result">'+h+'<ul><li>'+items.join('</li><li>')+'</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
if($('testgo'))$('testgo').addEventListener('click',function(){
  var f=$('freq').value,r=parseFloat($('rentamt').value),o=parseFloat($('owed').value),out=$('testout');
  if(!(r>0)||!(o>=0)){out.innerHTML='<div class="result warn"><div class="big">Please enter the rent and the amount owed.</div></div>';return;}
  var need=f==='m'?r*3:(f==='w'?r*13:r*6.5);
  var rule=f==='m'?"3 months' rent":"13 weeks' rent";
  function money(n){return '£'+n.toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
  var h;
  if(o>=need)h='<div class="result bad"><div class="big">This meets the Ground 8 level</div>'+rule+' is <b>'+money(need)+'</b> and <b>'+money(o)+'</b> is owed. Ground 8 can be used if this much is still owed on the day of the court hearing. Paying <b>more than '+money(o-need)+'</b> before the hearing would bring it below the level.</div>';
  else h='<div class="result"><div class="big">This is below the Ground 8 level</div>'+rule+' is <b>'+money(need)+'</b> and <b>'+money(o)+'</b> is owed, which is '+money(need-o)+' short. Ground 8 cannot be used at this level. A landlord could still use Ground 10 or 11, where the court decides if eviction is reasonable.</div>';
  out.innerHTML=h;out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
"""

for gd in GUIDES:
    gs = [BYKEY[k] for k in gd["grounds"]]
    facts = "\n".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in gd["facts"])
    if len(gs) > 1:
        pick = ('<label for="ground">Reason on the notice</label>\n<select id="ground">\n'
                + "\n".join(opt(g) for g in gs) + "\n</select>")
    else:
        pick = ""
    startbox = ""
    if any(g.get("min12") for g in gs):
        startbox = ('<div id="startbox">\n<label for="start">Date the tenancy began\n'
                    '<span class="hint">This reason cannot be used in the first 12 months of a new tenancy.</span></label>\n'
                    '<input type="date" id="start">\n</div>')
    faq_html = "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in gd["faq"])
    others = "\n".join(f'<li><a href="../{o["path"]}">{e(o["short"])}</a></li>' for o in GUIDES if o is not gd)
    topic_links = "\n".join(f'<li><a href="../{t["path"]}">{e(t["short"])}</a></li>' for t in TOPICS)
    body = f"""
<h1>{e(gd["h1"])}</h1>
<p class="lead">{e(gd["lead"])}</p>
<dl class="facts">
{facts}
</dl>

<h2>Check the dates on a notice</h2>
<div class="card">
{pick}
<label for="given">Date the notice was given
<span class="hint">The day the tenant received it. If it came by post, allow a few extra days.</span></label>
<input type="date" id="given">
{startbox}
<button id="go" type="button">Check the notice</button>
</div>
<div id="out" aria-live="polite"></div>
<div class="note"><b>Important:</b> this is general information, not legal advice. A notice can be wrong for other reasons, and a court makes the final decision. If you have been given a notice, get free advice from {ADVICE} as soon as you can.</div>
{gd["body"]}
<h2>Common questions</h2>
{faq_html}

<h2>More guides</h2>
<ul>
{others}
{topic_links}
<li><a href="../eviction-notice-checker/">Eviction notice checker for all {len(grounds)} reasons</a></li>
<li><a href="../rent-increase-checker/">Rent increase checker</a></li>
</ul>
<p>Sources: GOV.UK, <a href="{SRC_GROUNDS}" rel="noopener">Grounds for possession: guidance for landlords and letting agents</a>, <a href="{SRC_NOTICE}" rel="noopener">Giving notice to evict tenants</a> and <a href="{SRC_TENANTS}" rel="noopener">Renters' Rights Act: overview for tenants</a>. Checked on {CHECKED}.</p>
"""
    sub = {g["g"]: {k: g[k] for k in ("name", "notice", "m", "d") + tuple(x for x in ("min12", "immediate") if g.get(x))} for g in gs}
    js = ("<script>\nvar G=" + json.dumps(sub, separators=(",", ":")) + ",KEYS=" + json.dumps(gd["grounds"]) + ";\n" + GUIDE_JS + "</script>")
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in gd["faq"]]}
    head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    page(gd["path"], gd["title"], gd["desc"], body, 1, js, head)

# ---------- Topic pages ----------
# The four guides written for landlords get one short box near the top that points at the free sample letter from the
# paid pack (tools/shop.py, try_line). Never add it to a page written for tenants.
TRY_LINE_PAGES = {"how-much-notice-to-give-a-tenant/", "renters-rights-act-summary-for-landlords/", "section-8-notice-form-3a-example/", "section-13-notice-form-4a-example/", "pests-in-rented-home-landlord/", "tenant-in-breathing-space-landlord/", "tenant-abandoned-property-landlord/", "tenant-refusing-access-gas-safety-check/", "belongings-left-by-tenant/", "fit-for-human-habitation-landlord/", "disabled-tenants-reasonable-adjustments/", "data-protection-fee-for-landlords/", "recover-unpaid-rent-money-claim/", "subletting-and-assignment-landlord/", "when-a-tenant-dies-landlord/", "unfair-terms-tenancy-agreement/", "landlord-name-and-address-for-tenants/", "choosing-a-letting-agent/", "overcrowding-rented-home/", "possession-order-court-and-bailiffs/", "landlord-fines-and-banning-orders/", "selective-licensing-landlords/", "fees-landlords-can-charge/", "guarantors-for-tenants/", "renting-a-room-to-a-lodger/", "illegal-eviction-and-harassment-landlord/", "landlord-access-to-property/", "council-tax-rented-property/", "fire-safety-rented-home-landlord/", "legionella-risk-assessment-landlord/", "improvement-notice-landlord/", "renting-to-tenants-with-children-or-on-benefits/", "rent-repayment-orders/", "hmo-licence-landlords/", "smoke-and-carbon-monoxide-alarms/", "decent-homes-standard-private-rented/", "universal-credit-rent-arrears/", "right-to-rent-checks/", "damp-and-mould-landlord-duties/", "deposit-deductions-and-disputes/", "rent-tribunal-landlord-evidence/", "energy-performance-certificate-rented-home/", "landlord-gas-and-electrical-safety/", "holding-deposit-rules/", "written-information-for-new-tenants/", "renters-rights-act-information-sheet/", "rent-arrears-repayment-plan/", "landlord-checklist-renters-rights-act/", "final-rent-arrears-letter/", "reply-to-tenant-notice-to-leave/", "proof-of-serving-a-notice/", "reply-to-tenant-pet-request/", "rent-increase-letter-to-tenant/", "rent-arrears-steps-for-landlords/", "rent-arrears-letter-to-tenant/", "how-to-give-form-3a-notice/", "how-to-increase-rent-form-4a/"}
for tp in TOPICS:
    facts = "\n".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in tp["facts"])
    faq_html = "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in tp["faq"])
    more = "\n".join(f'<li><a href="../{o["path"]}">{e(o["short"])}</a></li>' for o in TOPICS if o is not tp)
    srcs = ", ".join(f'<a href="{u}" rel="noopener">{e(n)}</a>' for u, n in tp["sources"])
    body = f"""
<h1>{e(tp["h1"])}</h1>
<p class="lead">{e(tp["lead"])}</p>
<dl class="facts">
{facts}
</dl>
{shop.try_line(SITE_ID, "../") if tp["path"] in TRY_LINE_PAGES else ""}
{tp["tool"]}
<div class="note"><b>Important:</b> this is general information for private renting in England, not legal advice. If you are worried about losing your home, get free advice from {ADVICE} as soon as you can.</div>
{tp["body"]}
<h2>Common questions</h2>
{faq_html}

<h2>More guides</h2>
<ul>
{more}
<li><a href="../eviction-notice-checker/">Eviction notice checker for all {len(grounds)} reasons</a></li>
<li><a href="../rent-increase-checker/">Rent increase checker</a></li>
<li><a href="../#guides">Guides to the most common eviction reasons</a></li>
</ul>
<p>Sources: GOV.UK, {srcs}. Checked on {tp.get("checked", CHECKED)}.</p>
"""
    f3g = ("var F3G=" + json.dumps([{k: g[k] for k in ("g", "name", "notice", "m", "d") + tuple(x for x in ("min12", "immediate") if g.get(x))} for g in grounds], separators=(",", ":"), ensure_ascii=False) + ";\n") if tp.get("needs_grounds") else ""
    js = ("<script>\n" + DATE_JS + (LR_JS if tp["path"] == "landlord-register/" else "") + f3g + tp["js"] + "</script>") if tp["js"] else ""
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in tp["faq"]]}
    head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    page(tp["path"], tp["title"], tp["desc"], body, 1, js, head, tp.get("checked"))

# ---------- The paid pack: sales page and download page (see tools/shop.py) ----------
SHOP_PATH = shop.build(SITE_ID, page, BASE, CHECKED)

# ---------- Sitemap ----------
urls = ["", "eviction-notice-checker/", "rent-increase-checker/"] + [g["path"] for g in GUIDES] + [t["path"] for t in TOPICS] + [SHOP_PATH]
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    own_date = {t["path"]: t["checked_iso"] for t in TOPICS if t.get("checked_iso")}
    for u in urls:
        f.write(f"  <url><loc>{BASE}{u}</loc><lastmod>{own_date.get(u, CHECKED_ISO)}</lastmod></url>\n")
    f.write("</urlset>\n")
# ---------- The "page not found" page (404.html) ----------
page("", "Page not found | Fair Notice",
     "That page is not on Fair Notice. Here are the free checkers and guides for the renting rules in England.",
     f"""<h1>We could not find that page</h1>
<p class="lead">The address may have been typed wrongly, or the page may have moved. Everything on Fair Notice is one press away from here.</p>
<h2>Free checkers</h2>
<div class="tools">
<a href="{BASE}eviction-notice-checker/"><b>Eviction notice checker</b>Pick the reason on the notice and the date it was given. See how much notice the landlord must give and the earliest day they can go to court.</a>
<a href="{BASE}rent-increase-checker/"><b>Rent increase checker</b>Enter a few dates to see the earliest day a new rent can start, and whether a proposed date is too soon.</a>
</div>
<h2>Guides</h2>
<p>Every guide is listed on the <a href="{BASE}#guides">home page</a>, for tenants and for landlords.</p>
""", 0, not_found=True)

# ---------- robots.txt: tells search engines that every page may be read, and where the page list is ----------
with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
print("built", len(urls), "pages,", len(grounds), "grounds")

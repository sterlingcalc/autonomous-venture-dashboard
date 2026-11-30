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
<link rel="stylesheet" href="{up}style.css">
{head}</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{up or './'}">Fair <span>Notice</span></a>
<nav><a href="{up}eviction-notice-checker/">Eviction notice</a><a href="{up}rent-increase-checker/">Rent increase</a><a href="{up or "./"}#guides">Guides</a></nav>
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
        "title": "Eviction for rent arrears in England: how much rent must be owed? (Grounds 8, 10 and 11)",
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
<li><b>Try a managed payment first.</b> If the tenant gets Universal Credit you can ask the Department for Work and Pensions to pay the rent part straight to you. For Housing Benefit, ask the local council.</li>
<li><b>Use Form 3A</b> and name every reason you are relying on. A notice can list more than one. Remember that Ground 8 falls away if the arrears drop below the level before the hearing.</li>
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
        "title": "Landlord selling the house: notice period and tenant rights in England (Ground 1A)",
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
<li><b>Use Form 3A</b>, name Ground 1A, and give at least 4 months.</li>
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
        "title": "Landlord moving back in: notice period and tenant rights in England (Ground 1)",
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
<li><b>Use Form 3A</b>, name Ground 1, and give at least 4 months.</li>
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
        "title": "Eviction for antisocial behaviour in England: notice and court rules (Grounds 7A and 14)",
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
<li><b>Use Form 3A</b> and name the reason. Ground 7A needs one of the set events, such as a conviction. Ground 14 covers wider antisocial behaviour but leaves the decision to the court.</li>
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
        "title": "Eviction for breaking the tenancy agreement or damage in England (Grounds 12, 13 and 15)",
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
<li><b>Use Form 3A</b>, name each reason you are relying on, and give at least 2 weeks.</li>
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
        "title": "Student house eviction in England: the 4 months' notice rule for student lets (Ground 4A)",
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
<li><b>Use Form 3A</b>, name Ground 4A, and give at least 4 months.</li>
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
        "title": "Landlord's home being repossessed: notice and tenant rights in England (Ground 2)",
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
        "title": "Eviction for redevelopment or demolition in England: notice and tenant rights (Ground 6)",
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
<li><b>Use Form 3A</b>, name Ground 6, and give at least 4 months.</li>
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

GUIDE_CARDS = "\n".join(f'<a href="{g["path"]}"><b>{e(g["short"])}</b>{e(g["card"])}</a>' for g in GUIDES)
GUIDE_LINKS = "\n".join(f'<li><a href="../{g["path"]}">{e(g["short"])}</a>: {e(g["card"])}</li>' for g in GUIDES)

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

<h2 id="guides">Guides to the most common eviction reasons</h2>
<div class="tools">
{GUIDE_CARDS}
</div>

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

# ---------- Sitemap ----------
urls = ["", "eviction-notice-checker/", "rent-increase-checker/"] + [g["path"] for g in GUIDES]
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{BASE}{u}</loc><lastmod>{CHECKED_ISO}</lastmod></url>\n")
    f.write("</urlset>\n")
print("built", len(urls), "pages,", len(grounds), "grounds")

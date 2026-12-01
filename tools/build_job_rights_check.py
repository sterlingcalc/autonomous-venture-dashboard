#!/usr/bin/env python3
"""Builds the Job Rights Check pages in sites/job-rights-check/ from facts.json.

Run from the top of the repository:  python3 tools/build_job_rights_check.py
Change CHECKED whenever the facts are re-checked against the official pages listed in facts.json.
Leave out anything that is not on an official page. Things the official pages do not say are listed
on the site under "What the official pages do not say" instead of guessed.
"""
import html
import json
import os

import shop  # the paid kit: sales page, buy buttons and download page (tools/shop.py)
import books  # the lab's books on Amazon: one box on the pages named in tools/books.config.json (tools/books.py)

# The site has had its own address since 30 November 2026. It is still built into sites/job-rights-check/ in this
# repository, and Cloudflare Pages shows that folder at the address below (see CLAUDE.md, "Own website addresses").
BASE = "https://jobrightscheck.co.uk/"
# The site's name for search engines. Google reads this from WebSite data on the home page of a site that has an
# address of its own (its page "Site names in Google Search", read 1 Dec 2026). It goes on the home page only.
SITE_LD = ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite",
           "name": "Job Rights Check", "alternateName": ["jobrightscheck.co.uk"], "url": BASE}, ensure_ascii=False) + "</script>\n")
HOST = "jobrightscheck.co.uk"
# Where the same pages still sit on the free shared address. A visitor who lands there is sent on to BASE.
OLD_HOST = "sterlingcalc.github.io"
OLD_PATH = "/autonomous-venture-dashboard/sites/job-rights-check/"
MOVE_JS = ("(function(){try{var l=location;if(l.hostname==='" + OLD_HOST + "'&&l.pathname.indexOf('" + OLD_PATH + "')===0)"
           "l.replace('" + BASE + "'+l.pathname.slice(" + str(len(OLD_PATH)) + ")+l.search+l.hash);}catch(e){}})();")
OUT = os.path.join(os.path.dirname(__file__), "..", "sites", "job-rights-check")
SITE_ID = "job-rights-check"
CHECKED = "30 November 2026"
CHECKED_ISO = "2026-11-30"

facts = json.load(open(os.path.join(OUT, "facts.json"), encoding="utf-8"))
SRC = {k: v["url"] for k, v in facts["sources"].items()}
UD = facts["unfair_dismissal"]
RP = facts["redundancy_pay"]
e = html.escape

# ---------- Page view counting ----------
# The same free counter as Fair Notice (see CLAUDE.md, "Page view counts"). No cookies. Only counts on the live site, at its own address.
# Keep COUNT_SPACE the same as in tools/page-views.config.json.
COUNT_SPACE = "jobrightscheck-uk"


def count_key(path):
    return path.strip("/") or "home"


def count_js(path):
    return ("(function(){try{if(location.hostname!=='" + HOST + "'||navigator.webdriver)return;"
            "fetch('https://abacus.jasoncameron.dev/hit/" + COUNT_SPACE + "/" + count_key(path) + "',"
            "{mode:'no-cors',credentials:'omit',keepalive:true}).catch(function(){});}catch(e){}})();")


ADVICE = (f'<a href="{SRC["acas"]}" rel="noopener">Acas</a> or '
          '<a href="https://www.citizensadvice.org.uk/work/" rel="noopener">Citizens Advice</a>')


def page(path, title, desc, body, depth, script="", head="", checked=None, not_found=False):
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
<meta property="og:image:alt" content="Job Rights Check: check your job rights, free">
<meta property="og:site_name" content="Job Rights Check">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}style.css">
{head}</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{up or './'}">Job Rights <span>Check</span></a>
<nav><a href="{up}unfair-dismissal-checker/">Checker</a><a href="{up or "./"}#guides">Guides</a><a href="{up or "./"}#changes">What is changing</a>{shop.nav(SITE_ID, up)}</nav>
</div></header>
<main class="wrap">
{body}{books.at(SITE_ID, path, not_found)}
{shop.cta(SITE_ID, up, path)}
</main>
<footer><div class="wrap">
<p><b>Job Rights Check</b> is a free, independent guide to job rights in England, Scotland and Wales. It is general information, not legal advice, and it is not run by the government or by Acas. The rules are different in Northern Ireland.</p>
{shop.footer(SITE_ID)}<p>Facts last checked against GOV.UK, business.gov.uk and Acas on {checked or CHECKED}. If you have lost your job or think you are about to, get free advice from {ADVICE}.</p>
<p>This site counts how many times each page is opened, using a free counting service. It uses no cookies and collects no names or other personal details. Nothing you type into a checker leaves your phone or computer.</p>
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
function todayDay(){var t=new Date();return new Date(Date.UTC(t.getFullYear(),t.getMonth(),t.getDate()));}
"""

# ---------- The unfair dismissal checker ----------
# How the checker decides (every rule is on an official page, see facts.json):
#  - A job that ends before 1 January 2027 is under the 2-year rule. One that ends on or after it is under the 6-month rule.
#  - "Ends" means the last day of the notice period, or the day of dismissal if no notice was given (Acas wording).
#  - The official pages do not say how the 6 months or 2 years is counted to the day, and the legal minimum notice
#    (1 week) can count as time worked. So anything within 8 days short of the line is shown as "too close to call",
#    and a full answer of "long enough" is only given when the whole period has passed to the same day of the month.
CHECK_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var CHANGE=parseDay('__CHANGE__');
var NEAR=8;
function show(){ $('jendrow').className=$('jstate').value==='end'?'':'hidden'; }
$('jstate').addEventListener('change',show);show();
function box(kind,big,items){
  var h='<div class="result '+kind+'"><div class="big">'+big+'</div>';
  if(items&&items.length){h+='<ul>';items.forEach(function(t){h+='<li>'+t+'</li>';});h+='</ul>';}
  $('jout').innerHTML=h+'</div>';$('jout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
var DAYONE='Some rights need <b>no minimum time</b> in the job, such as protection from discrimination and from being dismissed for an <a href="#day-one">"automatically unfair" reason</a>.';
var ACT='If you think a dismissal was unfair, <a href="#what-to-do">act quickly</a>. There are strict time limits.';
var COUNT='This checker counts to the same day of the month. The official pages do not spell out the count to the day, so if you are within a week or so of a date, get advice.';
$('jgo').addEventListener('click',function(){
  var start=parseDay($('jstart').value),state=$('jstate').value,where=$('jwhere').value;
  if(where==='ni'){box('warn','This change does not apply in Northern Ireland',['Unfair dismissal law is decided separately in Northern Ireland. GOV.UK says the qualifying period there is still usually <b>1 year</b>.','For advice in Northern Ireland, contact the Labour Relations Agency.']);return;}
  if(!start){box('warn','Please enter the date you started the job.');return;}
  var sixM=addMonths(start,6),twoY=addMonths(start,24),now=todayDay();
  if(state==='still'){
    if(start>now){
      var pf=sixM>CHANGE?sixM:CHANGE;
      box('ok','If you are still in the job then, you should be protected from '+nice(pf),['You have not started yet. You reach 6 months in the job on <b>'+nice(sixM)+'</b>.',DAYONE,COUNT]);return;
    }
    if(twoY<=now){box('ok','You already look to be protected',['You have worked there for 2 years or more (you reached 2 years on <b>'+nice(twoY)+'</b>). That is enough under the rule in force today.','Being protected means your employer needs a <b>fair reason</b> and a <b>fair process</b> to dismiss you. It does not mean you can never be dismissed.',DAYONE]);return;}
    if(now>=CHANGE){
      if(sixM<=now){box('ok','You look to be protected now',['You reached 6 months in the job on <b>'+nice(sixM)+'</b>, and the 6-month rule is due to apply from 1 January 2027.','Being protected means your employer needs a <b>fair reason</b> and a <b>fair process</b> to dismiss you.',DAYONE,COUNT]);return;}
      box('warn','Not yet. You should be protected from '+nice(sixM),['That is the day you reach 6 months in the job.',DAYONE,COUNT]);return;
    }
    if(twoY<CHANGE){
      box('warn','Not yet. You should be protected from '+nice(twoY),['That is the day you reach 2 years in the job. Until 1 January 2027 the 2-year rule is still in force, and you get there before the rule changes.',DAYONE,COUNT]);return;
    }
    if(sixM<=CHANGE){
      box('warn','Not yet. You should be protected from '+nice(CHANGE),['You will have 6 months in the job by then (6 months from your start date is <b>'+nice(sixM)+'</b>). Acas says someone will be protected if they already have at least 6 months\\' service on 1 January 2027.','<b>Until then the 2-year rule still applies.</b> If your job ends before 1 January 2027, you would need 2 years in the job, which you do not have.',DAYONE,COUNT]);return;
    }
    box('warn','Not yet. You should be protected from '+nice(sixM),['That is the day you reach 6 months in the job. It is after 1 January 2027, when the 6-month rule is due to start.',DAYONE,COUNT]);return;
  }
  var end=parseDay($('jend').value);
  if(!end){box('warn','Please enter the last day of the job.');return;}
  if(end<start){box('warn','The last day of the job is before the start date. Please check the two dates.');return;}
  var old=end<CHANGE,need=old?twoY:sixM,rule=old?'2 years':'6 months';
  var which=old?'Your job ends <b>before 1 January 2027</b>, so the <b>2-year rule</b> applies.':'Your job ends <b>on or after 1 January 2027</b>, so the <b>6-month rule</b> is due to apply.';
  var line='You reach '+rule+' in the job on <b>'+nice(need)+'</b>. Your last day is <b>'+nice(end)+'</b>.';
  if(end>=need){
    box('ok','You look to have worked there long enough to be protected',[which,line,'This means your employer needs a <b>fair reason</b> and a <b>fair process</b>. It does not decide whether your dismissal was unfair. Only an employment tribunal can do that.',ACT]);return;
  }
  if(end>=addDays(need,-NEAR)){
    box('warn','Too close to call. Get advice now',[which,line,'You are within a few days of the '+rule+' point. The government says the legal minimum notice (1 week if you have worked there between 1 month and 2 years) counts as time worked, even if your employer did not give it. That could take you past the line.','Speak to Acas or Citizens Advice straight away.',ACT]);return;
  }
  if(old&&end>=addDays(CHANGE,-NEAR)&&end>=addDays(sixM,-NEAR)){
    box('warn','Too close to call. Get advice now',[which,'Your job ends in the last few days before the rule changes, and you have about 6 months or more in the job.','The official pages do not say whether unpaid legal minimum notice could move your end date to 1 January 2027 or later, which would put you under the 6-month rule. Speak to Acas or Citizens Advice straight away.',DAYONE,ACT]);return;
  }
  box('bad','You do not look to have the '+rule+' needed for an ordinary unfair dismissal claim',[which,line,DAYONE,'You may have other rights, such as notice pay and holiday pay. '+(old?'If your last day could still move to 1 January 2027 or later, run the check again with the new date.':''),ACT]);
});
})();
""".replace("__CHANGE__", UD["starts"])

AUTO = "\n".join(f"<li>{e(x)}</li>" for x in UD["automatically_unfair_examples"])
CANNOT = "\n".join(f"<li>{e(x)}</li>" for x in UD["cannot_claim"])
NOT_SAID = "\n".join(f"<li>{e(x)}</li>" for x in UD["official_pages_do_not_say"])

FAQ = [
    ("When does the 6-month unfair dismissal rule start?",
     "The government says the change starts on 1 January 2027. From then, most employees in England, Scotland and Wales can claim ordinary unfair dismissal after 6 months in the job, instead of 2 years."),
    ("I already have more than 6 months in my job. Am I protected on 1 January 2027?",
     "Acas says someone will be protected if they already have at least 6 months' service on 1 January 2027. The government's factsheet says the same: protection is extended immediately to employees who already have six months' service or more."),
    ("What if I am dismissed in December 2026?",
     "The government says that for a dismissal with an effective date of termination before 1 January 2027, the 2-year rule is still in force. In almost all cases the date employment ends is the last day of the notice period, or the day of dismissal if no notice was given. If your job ends close to 1 January 2027, get advice."),
    ("Does my notice period count towards the 6 months?",
     "Your job ends on the last day of your notice period, so time worked under notice counts. The government also says statutory notice periods are regarded as service, whether or not the employer gave them. For someone who has worked for 1 month to 2 years, the statutory notice period is 1 week."),
    ("Can my employer still dismiss me after 6 months?",
     "Yes. The government says employers will still be able to dismiss employees for legitimate reasons, such as poor performance, if the decision is fair, which includes following a suitable fair process."),
    ("Does a probation period change this?",
     "No. Acas says the Act does not affect probation periods: there is still no legal requirement to have one, and they can be any length. The right not to be unfairly dismissed depends on time in the job, not on what the probation period says."),
    ("Does this apply in Northern Ireland?",
     "No. The government says the changes apply across England, Scotland and Wales and do not apply in Northern Ireland. GOV.UK says the qualifying period in Northern Ireland is still usually 1 year."),
    ("Is there still a limit on unfair dismissal compensation?",
     "The government says the cap on the compensatory award will be removed from 1 January 2027. Its factsheet says that as of 6 April 2026 the cap is the lower of £123,543 or 52 weeks' gross pay. It also says the vast majority of awards are well below the cap."),
]
FAQ_HTML = "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in FAQ)

checker = f"""
<h1>Am I protected from unfair dismissal?</h1>
<p class="lead">From 1 January 2027 most employees in England, Scotland and Wales can claim unfair dismissal after 6 months in a job, down from 2 years. Enter your dates to see which rule applies to you and the day your protection is due to begin.</p>
<dl class="facts">
<div><dt>The rule today</dt><dd>Usually 2 years in the job</dd></div>
<div><dt>From 1 January 2027</dt><dd>6 months in the job</dd></div>
<div><dt>Which rule applies</dt><dd>It depends on the day the job ends</dd></div>
<div><dt>Where</dt><dd>England, Scotland and Wales. Not Northern Ireland</dd></div>
</dl>

<div class="card">
<h2 style="margin-top:0">Check your dates</h2>
<label for="jwhere">Where do you work?</label>
<select id="jwhere"><option value="gb">England, Scotland or Wales</option><option value="ni">Northern Ireland</option></select>
<label for="jstart">The day you started work for this employer</label>
<input type="date" id="jstart">
<label for="jstate">What is happening with the job?</label>
<select id="jstate"><option value="still">I am still in the job and have not been given notice</option><option value="end">I have been dismissed or given notice, or I am planning a dismissal</option></select>
<div id="jendrow" class="hidden">
<label for="jend">The last day of the job<span class="hint">The last day of the notice period. If no notice was given, the day of the dismissal.</span></label>
<input type="date" id="jend">
</div>
<button id="jgo" type="button">Check</button>
<div id="jout" aria-live="polite"></div>
</div>
{shop.try_line(SITE_ID, "../")}
<div class="note"><b>Important:</b> this is general information, not legal advice. It checks one thing only: whether you have been in the job long enough. It cannot tell you whether a dismissal was fair. If you have lost your job, get free advice from {ADVICE} as soon as you can.</div>

<h2>The change in short</h2>
<ul>
<li><b>Today:</b> an employee can usually only claim unfair dismissal after <b>2 years</b> in the job.</li>
<li><b>From 1 January 2027:</b> that falls to <b>6 months</b>. This is part of the Employment Rights Act 2025.</li>
<li><b>If you already have 6 months or more on 1 January 2027,</b> you are protected from that day. Everyone else gets the protection when they reach 6 months.</li>
<li>The government says around <b>6.3 million employees</b> have been with their employer for between 6 months and 2 years.</li>
<li>It covers <b>England, Scotland and Wales</b>. It does not apply in Northern Ireland.</li>
</ul>

<h2>Which rule applies to me?</h2>
<ul>
<li>It depends on the day your job ends. The law calls this the "effective date of termination".</li>
<li><b>Job ends before 1 January 2027:</b> the 2-year rule is still in force.</li>
<li><b>Job ends on or after 1 January 2027:</b> the 6-month rule applies.</li>
<li>Acas says that in almost all cases the date employment ends is <b>the last day of the notice period</b>, or <b>the day of the dismissal</b> if the employer gave no notice.</li>
<li><b>Notice can count as time worked.</b> The government says statutory notice periods are regarded as service, whether or not the employer gave them. For someone who has worked there between 1 month and 2 years, the statutory notice period is 1 week.</li>
</ul>

<h2>Protected does not mean you cannot be dismissed</h2>
<ul>
<li>Being protected means the employer needs a <b>fair reason</b> and must follow a <b>fair process</b>.</li>
<li>The government says employers can still dismiss for legitimate reasons, such as poor performance, if the decision is fair.</li>
<li>Acas says a dismissal might be unfair if there was no fair reason, the reason was not enough to justify dismissal, or the employer did not follow a fair procedure.</li>
<li><b>A fixed-term contract that is not renewed counts as a dismissal.</b> For someone with 6 months or more, the employer will need to make sure that not renewing it is fair.</li>
</ul>

<h2 id="day-one">Rights that need no minimum time in the job</h2>
<p>The new law does not change these. You do not need 6 months or 2 years to be protected from <b>discrimination</b>, or from being dismissed for an <b>"automatically unfair" reason</b>. Acas says these include:</p>
<ul>
{AUTO}
</ul>
<p>From 1 January 2027 there is also no minimum time for protection from being dismissed because of a <b>spent conviction</b>.</p>

<h2>Who cannot claim unfair dismissal</h2>
<p>The right is for <b>employees</b>. GOV.UK says these people cannot claim:</p>
<ul>
{CANNOT}
</ul>

<h2>Two more changes on the same day</h2>
<ul>
<li><b>The limit on compensation goes.</b> The cap on the "compensatory award" a tribunal can make will be removed from 1 January 2027. The government's factsheet says that as of 6 April 2026 the cap is the lower of £123,543 or 52 weeks' gross pay. It also says most awards are well below the cap, and that the middle award in 2023 to 2024 was £6,746.</li>
<li><b>Written reasons after 6 months.</b> The right to ask your employer for written reasons for a dismissal will also need 6 months in the job, down from 2 years.</li>
</ul>

<h2 id="what-to-do">If you think you were unfairly dismissed</h2>
<ul>
<li><b>Appeal first.</b> Acas says you can appeal through your employer's appeal process, and the employer should tell you how.</li>
<li><b>Tell Acas before you claim.</b> You must tell Acas that you plan to make a claim to an employment tribunal. Acas will offer its free "early conciliation" service to try to settle it without a tribunal.</li>
<li><b>Act quickly: there are strict time limits.</b> Acas says the law on time limits changed on 1 October 2026. For a job that ended on or after that day you have <b>6 months minus 1 day</b> to tell Acas. For a job that ended before it, the limit was 3 months minus 1 day.</li>
<li><b>When the clock starts.</b> Acas says that in most cases it starts from the last day of your notice period, or the day you were dismissed if you were given no notice.</li>
<li><b>Telling Acas pauses the clock</b> until early conciliation ends, but only if you tell Acas inside your time limit.</li>
<li>One Acas page, on unfair dismissal, still said "3 months minus 1 day" when we read it on {CHECKED}. Its newer page on time limits and the government pages all say 6 months. If in doubt, ask Acas. <a href="../unfair-dismissal-changes-2027/#rules-tool">Work out your own date</a>.</li>
<li>Once you get your certificate from Acas, you have at least 1 month left to make the claim.</li>
<li><b>Did you resign because of how you were treated?</b> See our page on <a href="../constructive-dismissal/">constructive dismissal</a>.</li>
</ul>

<h2 id="employers">If you employ people</h2>
<ul>
<li><b>From 1 January 2027, staff with 6 months or more can claim unfair dismissal.</b> That includes people already working for you who pass 6 months before then.</li>
<li><b>A dismissal that takes effect before 1 January 2027</b> is still under the 2-year rule.</li>
<li><b>Probation periods:</b> Acas says the Act does not affect them. There is still no legal requirement to have one, and they can be any length. The government says that if you use one, consider how it will work with a 6-month qualifying period.</li>
<li><b>Fair reason and fair process:</b> you can still dismiss for legitimate reasons, such as poor performance, if the decision is fair. Acas says the procedure should follow its Code of Practice on disciplinary and grievance procedures for conduct and capability cases.</li>
<li><b>Notice periods do not change.</b></li>
<li>The government says you may want to get independent advice when updating your employment policies.</li>
</ul>

<h2>What the official pages do not say</h2>
<p>We leave out anything we could not find on an official page. On {CHECKED} the government and Acas pages did not say:</p>
<ul>
{NOT_SAID}
</ul>
<p>If one of these matters to you, ask Acas.</p>

<h2>Common questions</h2>
{FAQ_HTML}

<p>Sources: business.gov.uk guides for <a href="{SRC["employee"]}" rel="noopener">employees</a> and <a href="{SRC["employer"]}" rel="noopener">employers</a>, the government's <a href="{SRC["factsheet"]}" rel="noopener">unfair dismissal factsheet</a>, GOV.UK on <a href="{SRC["govuk_eligibility"]}" rel="noopener">who can claim</a> and <a href="{SRC["govuk_what_to_do"]}" rel="noopener">what to do if you are dismissed</a>, and Acas on <a href="{SRC["acas"]}" rel="noopener">unfair dismissal</a>, <a href="{SRC["acas_probation"]}" rel="noopener">probation periods</a> and <a href="{SRC["acas_time_limits"]}" rel="noopener">tribunal time limits</a>. Checked on {CHECKED}.</p>
"""
ld = {"@context": "https://schema.org", "@type": "FAQPage",
      "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
page("unfair-dismissal-checker/",
     "Unfair dismissal checker: the 6-month rule from 1 January 2027",
     "Enter your start date to see whether the 2-year or 6-month rule applies and the day you are protected from unfair dismissal. Free, for England, Scotland and Wales.",
     checker, 1, "<script>\n" + CHECK_JS + "</script>", head)

# ---------- Guides ----------
# Each guide has its own small tool. Every line is on an official page listed in facts.json (read on CHECKED).
# Where we work a date out ourselves, the page says "by our count" and tells people to check with Acas.
NOT_YET = ("The government says it intends to start these changes on 1 January 2027. They are part of the "
           "Employment Rights Act 2025 and are not in force yet.")

# Used on the two guides that ask for a start date.
START_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var CHANGE=parseDay('__CHANGE__');
function box(kind,big,items){
  var h='<div class="result '+kind+'"><div class="big">'+big+'</div><ul>';
  items.forEach(function(t){h+='<li>'+t+'</li>';});
  $('gout').innerHTML=h+'</ul></div>';$('gout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
var COUNT='This counts to the same day of the month. The official pages do not spell out the count to the day, so within a week or so of a date, get advice.';
var FULL='For a job that is ending, use the <a href="../unfair-dismissal-checker/">full checker</a>, which looks at the last day of the job too.';
$('ggo').addEventListener('click',function(){
  var s=parseDay($('gstart').value);
  if(!s){$('gout').innerHTML='<div class="result warn"><div class="big">Please enter the start date.</div></div>';return;}
  var six=addMonths(s,6),two=addMonths(s,24),now=todayDay(),from,why;
  if(two<CHANGE){from=two;why='2 years in the job is reached on <b>'+nice(two)+'</b>. That is before the rule changes, so the 2-year rule decides it.';}
  else if(six<=CHANGE){from=CHANGE;why='6 months in the job is reached on <b>'+nice(six)+'</b>, before the rule changes. Acas says someone will be protected if they already have at least 6 months\\' service on 1 January 2027. <b>If the job ends before that day, the 2-year rule still applies.</b>';}
  else{from=six;why='That is the day 6 months in the job is reached. It is after 1 January 2027, when the 6-month rule is due to start.';}
  if(from<=now){box('ok','Protection from unfair dismissal is already in place',['It began on <b>'+nice(from)+'</b>.',why,'It means the employer needs a <b>fair reason</b> and a <b>fair process</b> to dismiss. It does not mean the person can never be dismissed.']);return;}
  box('warn','Protection from unfair dismissal is due to begin on '+nice(from),[why,'Until then, the rights that need no minimum time in the job still apply, such as protection from discrimination and from dismissal for an "automatically unfair" reason.',COUNT,FULL]);
});
})();
""".replace("__CHANGE__", UD["starts"])

START_TOOL = """<div class="card" id="date-tool">
<h2 style="margin-top:0">__HEAD__</h2>
<label for="gstart">__LABEL__</label>
<input type="date" id="gstart">
<button id="ggo" type="button">Show the date</button>
<div id="gout" aria-live="polite"></div>
</div>"""

# Used on the guide to the other changes: which rules apply to a job that ends on a given day.
RULES_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var CHANGE=parseDay('__CHANGE__'),OCT=parseDay('2026-10-01');
$('rgo').addEventListener('click',function(){
  var end=parseDay($('rend').value);
  if(!end){$('rout').innerHTML='<div class="result warn"><div class="big">Please enter the last day of the job.</div></div>';return;}
  var old=end<CHANGE,months=end<OCT?3:6,last=addDays(addMonths(end,months),-1),now=todayDay();
  var items=[];
  items.push(old?'<b>Time in the job needed:</b> 2 years. The job ends before 1 January 2027, so the 2-year rule is still in force.':'<b>Time in the job needed:</b> 6 months. The job ends on or after 1 January 2027, when the 6-month rule is due to apply.');
  items.push('<b>Time limit to tell Acas:</b> '+months+' months minus 1 day. '+(months===3?'The job ended before 1 October 2026, when the limit became longer.':'This has been the limit for most claims since 1 October 2026.'));
  items.push('By our count, the last day to tell Acas is <b>'+nice(last)+'</b>. '+(last<now?'<b>That day has passed.</b> Contact Acas straight away and ask where you stand.':'Do not leave it to the last day.'));
  items.push('Telling Acas pauses the clock until early conciliation ends, but only if you tell Acas inside the time limit.');
  items.push(old?'<b>Limit on compensation:</b> the cap is due to be removed from 1 January 2027. The official pages do not say exactly which cases that covers, so ask Acas.':'<b>Limit on compensation:</b> the government says the cap is removed from 1 January 2027.');
  items.push('We count from the last day of the job to the same day of the month, then take off 1 day. Check your own date with Acas, because it is too important to rest on a website.');
  $('rout').innerHTML='<div class="result '+(last<now?'bad':'warn')+'"><div class="big">'+(last<now?'The time limit looks to have passed':'Tell Acas by '+nice(last))+'</div><ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul></div>';
  $('rout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""".replace("__CHANGE__", UD["starts"])


def src_line(keys):
    names = {
        "employee": "business.gov.uk for employees", "employer": "business.gov.uk for employers",
        "factsheet": "the government's unfair dismissal factsheet", "govuk_eligibility": "GOV.UK on who can claim",
        "govuk_what_to_do": "GOV.UK on what to do if you are dismissed", "govuk_dismissal": "GOV.UK on dismissal",
        "govuk_fair": "GOV.UK on fair dismissals", "acas": "Acas on unfair dismissal",
        "acas_probation": "Acas on probation periods", "acas_probation_dismissal": "Acas on dismissal during probation",
        "acas_probation_process": "Acas on a fair process for probation", "acas_probation_reviews": "Acas on probation reviews",
        "acas_probation_extension": "Acas on extending probation",
        "acas_time_limits": "Acas on tribunal time limits", "acas_era": "Acas on the Employment Rights Act 2025",
        "acas_notice": "Acas on dismissal with and without notice",
        "acas_notify": "Acas on notifying it of a claim", "acas_early_conciliation": "Acas on early conciliation",
        "acas_interim": "Acas on interim relief", "acas_redundancy_pay": "Acas on redundancy pay",
        "bizgov_time_employee": "business.gov.uk on tribunal time limits for employees",
        "bizgov_time_employer": "business.gov.uk on tribunal time limits for employers",
        "govuk_tribunal": "GOV.UK on making a claim to an employment tribunal",
        "acas_notice_dismissal": "Acas on notice when dismissed or made redundant",
        "acas_notice_resign": "Acas on notice when resigning", "acas_notice_starts": "Acas on when the notice period starts",
        "acas_notice_not_work": "Acas on when an employee does not have to work notice",
        "acas_notice_pay": "Acas on pay during the notice period",
        "govuk_redundancy_notice": "GOV.UK on redundancy notice periods",
        "govuk_staff_notice": "GOV.UK on giving staff notice", "govuk_resign_notice": "GOV.UK on handing in your notice",
        "govuk_redundancy_pay": "GOV.UK on statutory redundancy pay",
        "govuk_staff_redundancy_pay": "GOV.UK on redundancy pay, for employers",
        "acas_work_out_redundancy_pay": "Acas on working out redundancy pay, for employers",
        "govuk_ssp": "GOV.UK on Statutory Sick Pay", "govuk_ssp_get": "GOV.UK on what you get",
        "govuk_ssp_eligibility": "GOV.UK on who is eligible", "govuk_employers_ssp": "the GOV.UK sick pay guide for employers",
        "govuk_employers_ssp_entitlement": "its page on entitlement",
        "govuk_employers_ssp_eligibility": "its page on eligibility and form SSP1",
        "govuk_ssp_manual": "GOV.UK on working out sick pay by hand",
        "govuk_ssp_transition": "GOV.UK on time off that started before 6 April 2026",
        "acas_ssp": "Acas on statutory sick pay", "bizgov_ssp": "business.gov.uk on the sick pay changes",
        "govuk_holiday": "GOV.UK on holiday entitlement", "govuk_holiday_calc": "GOV.UK on working out leave",
        "govuk_holiday_pay": "GOV.UK on holiday pay", "govuk_holiday_booking": "GOV.UK on booking time off",
        "govuk_holiday_leaving": "GOV.UK on taking holiday before leaving a job",
        "govuk_holiday_reforms": "the GOV.UK guidance on the holiday changes of 2024",
        "govuk_holiday_sums": "the GOV.UK guide to the holiday sums",
        "acas_holiday": "Acas on how much holiday someone gets",
        "acas_irregular": "Acas on irregular hours and part-year workers",
        "acas_bank_holidays": "Acas on bank holidays and Christmas",
        "nidirect_holiday": "nidirect on holiday entitlements in Northern Ireland",
        "govuk_nmw_rates": "GOV.UK on the minimum wage rates", "govuk_nmw": "GOV.UK on the minimum wage",
        "govuk_nmw_who": "GOV.UK on who gets the minimum wage", "govuk_nmw_employers": "GOV.UK on employers and the minimum wage",
        "govuk_nmw_disputes": "GOV.UK on disputes over the minimum wage",
        "govuk_nmw_calculating": "the GOV.UK guidance on calculating the minimum wage",
        "govuk_nmw_eligibility": "its page on eligibility", "govuk_nmw_accommodation": "GOV.UK on accommodation rates",
        "govuk_nmw_accommodation_effect": "its page on how accommodation affects the minimum wage",
        "lpc_rates_2027": "the Low Pay Commission's minimum wage rates for 2027",
        "acas_nmw": "Acas on the minimum wage", "acas_nmw_check": "Acas on checking pay",
        "acas_nmw_increase": "Acas on when increases are paid", "acas_nmw_less": "Acas on what to do if an employer pays less",
        "acas_apprentice_pay": "Acas on pay for apprentices",
        "nidirect_nmw": "nidirect on the minimum wage in Northern Ireland",
        "govuk_smp_pay": "GOV.UK on maternity pay", "govuk_smp_eligibility": "GOV.UK on who is eligible",
        "govuk_smp_leave": "GOV.UK on maternity leave", "govuk_smp_claim": "GOV.UK on how to claim",
        "govuk_employers_smp": "the GOV.UK maternity pay guide for employers",
        "govuk_employers_smp_eligibility": "its page on eligibility and proof of pregnancy",
        "govuk_smp_manual": "HMRC on working out maternity pay by hand",
        "govuk_smp_tables": "HMRC's table of dates for 2026",
        "govuk_employer_rates": "HMRC's rates and thresholds for employers 2026 to 2027",
        "dwp_rates_2027": "the government's proposed rates for 2027 to 2028",
        "govuk_ma_get": "GOV.UK on Maternity Allowance", "govuk_ma_eligibility": "GOV.UK on who can get Maternity Allowance",
        "acas_maternity_pay": "Acas on maternity pay", "acas_maternity_leave": "Acas on maternity leave",
        "nidirect_smp": "nidirect on maternity pay in Northern Ireland",
        "govuk_spp": "GOV.UK on paternity pay and leave", "govuk_spp_leave": "GOV.UK on paternity leave",
        "govuk_spp_pay": "GOV.UK on paternity pay", "govuk_spp_eligibility": "GOV.UK on who is eligible",
        "govuk_spp_claim": "GOV.UK on how to claim", "govuk_employers_spp": "the GOV.UK paternity pay guide for employers",
        "govuk_employers_spp_eligibility": "its page on eligibility", "govuk_employers_spp_notice": "its page on notice",
        "govuk_employers_spp_refuse": "its page on form SPP1", "govuk_employers_spp_records": "its page on records",
        "govuk_employers_spp_help": "its page on help with statutory pay",
        "govuk_spp_tables": "HMRC's paternity pay table of dates for 2026",
        "govuk_paternity_factsheet": "the government's factsheet on paternity leave",
        "acas_paternity": "Acas on paternity leave rights", "acas_paternity_taking": "Acas on taking paternity leave",
        "acas_paternity_pay": "Acas on statutory paternity pay", "acas_paternity_appointments": "Acas on attending appointments",
        "acas_paternity_return": "Acas on returning from paternity leave",
        "acas_paternity_news": "Acas's news item on the changes to paternity leave",
        "nidirect_spp": "nidirect on paternity pay in Northern Ireland",
        "nidirect_paternity_leave": "nidirect on paternity leave in Northern Ireland",
        "govuk_holiday_pay_no_fixed": "the GOV.UK guidance on holiday pay for workers without fixed hours or pay",
        "govuk_holiday_pay_varied": "GOV.UK on working out average weekly pay",
        "acas_holiday_pay": "Acas on calculating holiday pay",
        "acas_irregular_pay": "Acas on holiday pay for irregular hours and part-year workers",
        "acas_rolled_up": "Acas on rolled-up holiday pay",
        "nidirect_taking_holidays": "nidirect on taking your holidays in Northern Ireland",
        "govuk_spl": "GOV.UK on how Shared Parental Leave and Pay works", "govuk_spl_get": "GOV.UK on what you will get",
        "govuk_spl_birth": "GOV.UK on eligibility for birth parents", "govuk_spl_start": "GOV.UK on when you can start",
        "govuk_spl_blocks": "GOV.UK on booking blocks of leave", "govuk_spl_apply": "GOV.UK on applying for leave and pay",
        "govuk_employers_spl": "the GOV.UK Shared Parental Leave and Pay guide for employers",
        "govuk_employers_spl_eligibility": "its page on eligibility", "govuk_employers_spl_entitlement": "its page on entitlement",
        "govuk_employers_spl_starting": "its page on starting Shared Parental Leave",
        "govuk_employers_spl_blocks": "its page on blocks of leave", "govuk_employers_spl_records": "its page on records",
        "govuk_employers_spl_help": "its page on help with statutory pay",
        "acas_spl": "Acas on how shared parental leave works", "acas_spl_eligibility": "Acas on checking eligibility",
        "acas_spl_pay": "Acas on shared parental pay", "acas_spl_planning": "Acas on planning leave",
        "govuk_adoption": "GOV.UK on adoption pay and leave", "govuk_adoption_leave": "GOV.UK on adoption leave",
        "govuk_adoption_pay": "GOV.UK on adoption pay", "govuk_adoption_eligibility": "GOV.UK on who can get it",
        "govuk_adoption_claim": "GOV.UK on how to claim",
        "govuk_employers_adoption": "the GOV.UK Statutory Adoption Pay and Leave guide for employers",
        "govuk_employers_adoption_eligibility": "its page on eligibility", "govuk_employers_adoption_notice": "its page on notice",
        "govuk_employers_adoption_proof": "its page on proof of adoption",
        "govuk_employers_adoption_refusing": "its page on refusing pay or leave",
        "govuk_employers_adoption_records": "its page on records", "govuk_employers_adoption_help": "its page on help with statutory pay",
        "acas_adoption": "Acas on adoption leave and pay", "acas_adoption_telling": "Acas on telling your employer",
        "acas_adoption_proof": "Acas on giving proof", "acas_adoption_planning": "Acas on planning your adoption leave",
        "acas_adoption_returning": "Acas on returning to work", "acas_surrogacy_adoption": "Acas on adoption leave and pay in surrogacy",
    }
    links = [f'<a href="{SRC[k]}" rel="noopener">{names[k]}</a>' for k in keys]
    return "<p>Sources: " + ", ".join(links[:-1]) + " and " + links[-1] + f". Checked on {CHECKED}.</p>"


def guide(path, title, desc, body, faq, keys, script, checked=None, sources_html=None):
    faq_html = "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in faq)
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    note = (f'<div class="note"><b>Important:</b> this is general information, not legal advice. If you have lost your job, '
            f'or you are about to dismiss someone, get advice from {ADVICE}.</div>')
    more = ('<h2>More from Job Rights Check</h2>\n<ul>\n' + "\n".join(
        f'<li><a href="../{p}">{e(t)}</a></li>' for p, t in ALL_PAGES if p != path) + "\n</ul>")
    page(path, title, desc, body + "\n<h2>Common questions</h2>\n" + faq_html + "\n" + more + "\n" + note + "\n" + (sources_html or src_line(keys)),
         1, "<script>\n" + script + "</script>", head, checked)


ALL_PAGES = [
    ("unfair-dismissal-checker/", "Unfair dismissal checker: do I have long enough in the job?"),
    ("first-six-months-in-a-job/", "Your rights in the first 6 months of a job"),
    ("employers-unfair-dismissal-2027/", "Small employers: what to do before 1 January 2027"),
    ("probation-period-rules/", "Probation periods: the rules, and how they fit the 6-month rule"),
    ("probation-review-meeting-letter/", "Probation review meeting letter: what to say, and what Acas expects"),
    ("extend-probation-period/", "Extending a probation period: the rules, the timing and the letter"),
    ("probation-passed-letter/", "Probation passed letter: confirming it, and the new terms"),
    ("probation-plan-for-new-starter/", "Probation plan for a new starter: what to set out on day one"),
    ("continuous-employment-six-months/", "When the 6 months starts: continuous employment explained"),
    ("written-reasons-for-dismissal-letter/", "Written reasons for dismissal: the employer's letter and the 14 days"),
    ("informal-warning-letter-of-concern/", "Letter of concern: raising a problem informally before a warning"),
    ("dismissal-letter-with-notice/", "Dismissal letter with notice: what Acas says it should include"),
    ("responding-to-a-grievance/", "Responding to an employee's grievance: the steps for employers"),
    ("disciplinary-investigation/", "Investigating before a disciplinary: the steps for employers"),
    ("gross-misconduct/", "Gross misconduct: what it is and how to deal with it fairly"),
    ("how-long-does-a-warning-last/", "How long does a written warning last? What Acas says, with a date tool"),
    ("disciplinary-meeting-invitation-letter/", "Disciplinary meeting invitation letter: what to put in it"),
    ("probation-dismissal-letter/", "Probation dismissal letter: what to put in it, and the 6-month rule"),
    ("performance-improvement-plan/", "Performance improvement plan: what Acas says it should set out"),
    ("written-warning-letter/", "Written warning letter: what the Acas Code says it must set out"),
    ("disciplinary-appeal/", "Disciplinary or dismissal appeal: how to hold it, and the outcome letter"),
    ("fixed-term-contract-ending/", "Fixed-term contract ending: notice, dismissal and the 4-year rule"),
    ("how-to-dismiss-an-employee-fairly/", "How to dismiss an employee fairly: the steps in the Acas Code"),
    ("unfair-dismissal-changes-2027/", "Compensation limit, written reasons and time limits: the other changes"),
    ("employment-tribunal-time-limit-calculator/", "Employment tribunal time limit calculator"),
    ("notice-period-calculator/", "Notice period calculator: how much notice must an employer give?"),
    ("redundancy-pay-calculator/", "Redundancy pay calculator: how much statutory redundancy pay?"),
    ("statutory-sick-pay-calculator/", "Statutory sick pay calculator: how much SSP will I get?"),
    ("holiday-entitlement-calculator/", "Holiday entitlement calculator: how much paid holiday do I get?"),
    ("holiday-pay-calculator/", "Holiday pay calculator: how much holiday pay should I get?"),
    ("minimum-wage-checker/", "Minimum wage checker: am I being paid the minimum wage?"),
    ("maternity-pay-calculator/", "Maternity pay calculator: how much statutory maternity pay will I get?"),
    ("paternity-pay-calculator/", "Paternity pay calculator: how much statutory paternity pay will I get?"),
    ("shared-parental-leave-pay-calculator/", "Shared parental leave and pay calculator: how many weeks can we share?"),
    ("adoption-pay-leave-calculator/", "Adoption pay and leave calculator: how much statutory adoption pay will I get?"),
    ("neonatal-care-leave-pay-calculator/", "Neonatal care leave and pay calculator: how many weeks can I take?"),
    ("bereaved-partners-paternity-leave/", "Bereaved partner's paternity leave: time off if your child's other parent dies"),
    ("unpaid-parental-leave/", "Unpaid parental leave: 18 weeks for each child, and how to ask for it"),
    ("carers-leave/", "Carer's leave: a week off a year to care for someone, and how to ask for it"),
    ("time-off-for-dependants/", "Time off for dependants: emergency time off for family, and what counts"),
    ("flexible-working-request/", "Flexible working requests: your right to ask, and what an employer must do"),
    ("time-off-for-bereavement/", "Time off work when someone dies: what the law gives you, and what is changing"),
    ("zero-hours-contracts/", "Zero-hours contracts: your rights now, and the guaranteed hours that are planned"),
    ("written-statement-of-employment/", "Written statement of employment particulars: what you must get in writing on day one"),
    ("right-to-be-accompanied/", "Right to be accompanied: bringing someone to a disciplinary or grievance meeting"),
    ("payslips-and-deductions-from-pay/", "Payslips and deductions from pay: what must be shown, and what an employer can take"),
    ("raise-a-grievance-at-work/", "Raising a grievance at work: the steps, and a letter you can use"),
    ("working-hours-and-rest-breaks/", "Working hours and rest breaks: the 48-hour week, breaks, rest and night work"),
    ("suspended-from-work/", "Suspended from work: pay, how long it can last and your rights"),
    ("redundancy-rights/", "Redundancy rights: consultation, fair selection, another job and time off"),
    ("changes-to-employment-contract/", "Changes to your employment contract: can my employer change my pay or hours?"),
    ("sick-leave-and-fit-notes/", "Sick leave and fit notes: when you need one and going back to work"),
    ("pregnancy-at-work/", "Pregnancy at work: your rights, antenatal appointments and telling your employer"),
    ("constructive-dismissal/", "Constructive dismissal: what counts, what to do first and the time limit"),
    ("discrimination-at-work/", "Discrimination at work: protected characteristics, the four kinds and what to do"),
    ("bullying-and-harassment-at-work/", "Bullying and harassment at work: what counts, the law and what to do"),
]

# A short pointer to the neonatal care page, shown on the maternity, paternity, shared parental and adoption pages.
NEO_LINK = ('<h2>If your baby needs neonatal care</h2>\n<ul>\n'
            '<li>If a baby born on or after 6 April 2025 spends 7 full days or more in neonatal care, each parent can get extra leave: '
            '1 week for every 7 full days in care, up to 12 weeks, on top of other leave. '
            'Our <a href="../neonatal-care-leave-pay-calculator/">neonatal care leave and pay calculator</a> shows how many weeks have built up and what the pay is. '
            'Checked on 1 December 2026.</li>\n</ul>\n')

DAY_ONE = "\n".join(f"<li>{e(x)}</li>" for x in facts["first_months"]["day_one_rights"])

# ----- Guide 1: workers in their first months -----
g1 = f"""
<h1>Your rights in the first 6 months of a job</h1>
<p class="lead">From 1 January 2027 most employees in England, Scotland and Wales are due to be protected from unfair dismissal after 6 months in a job, not 2 years. Here is what you can and cannot rely on before you get there, in plain English.</p>
<dl class="facts">
<div><dt>Protection from unfair dismissal</dt><dd>After 6 months, from 1 January 2027</dd></div>
<div><dt>Until then</dt><dd>Usually 2 years</dd></div>
<div><dt>Rights from day one</dt><dd>Pay, holiday, no discrimination and more</dd></div>
<div><dt>Legal minimum notice</dt><dd>1 week, once you have worked 1 month</dd></div>
</dl>
{START_TOOL.replace("__HEAD__", "When will I be protected?").replace("__LABEL__", "The day you started work for this employer")}
<p>{NOT_YET}</p>

<h2>Rights you have from your first day</h2>
<p>Acas says "day one" employment rights apply during a probation period. They include:</p>
<ul>
{DAY_ONE}
</ul>
<ul>
<li><b>Sick leave and sick pay.</b> Acas says employees can take time off sick during probation and are entitled to sick pay. Our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a> shows the legal minimum.</li>
<li><b>Pension.</b> Acas says an employer can delay putting you into the workplace pension for up to 3 months, but must enrol you if you ask.</li>
</ul>

<h2>Can I be dismissed in my first 6 months?</h2>
<ul>
<li><b>Yes, more easily than later on.</b> Until you have been there long enough, you usually cannot bring an "ordinary" unfair dismissal claim.</li>
<li><b>But not for any reason.</b> No minimum time in the job is needed to be protected from <b>discrimination</b>, or from dismissal for an <b>"automatically unfair" reason</b>. The new law does not change that.</li>
<li><b>You must still get notice.</b> GOV.UK says you must be given at least the notice in your contract or the legal minimum, whichever is longer. The government says the legal minimum is 1 week for someone who has worked there for 1 month to 2 years.</li>
<li><b>Wrongful dismissal.</b> Acas says that for a wrongful dismissal claim, for example being dismissed without the notice you were owed, it does not matter how long you have worked there.</li>
<li><b>Gross misconduct is different.</b> Acas says an employer can dismiss without notice for gross misconduct, but should still follow a fair procedure. You must still be paid for work done, holiday you have built up and any expenses owed.</li>
</ul>

<h2>"Automatically unfair" reasons</h2>
<p>Acas says a dismissal is automatically unfair if the main reason is one of these. You do not need 6 months or 2 years:</p>
<ul>
{AUTO}
</ul>
<p>GOV.UK says there is also no minimum time if you were dismissed because of your political opinions or affiliation.</p>

<h2>Does my probation period change anything?</h2>
<ul>
<li><b>No.</b> Acas says the Employment Rights Act 2025 does not affect probation periods. There is no legal requirement to have one, and they can be any length.</li>
<li><b>Time in the job is what counts</b> for unfair dismissal, whatever your contract says about probation.</li>
<li>Acas says employers might want probation to end before someone gets protection from unfair dismissal, but that this "does not avoid legal risks". Protection from discrimination, whistleblowing rights and your contract all apply during probation.</li>
<li><b>If you are dismissed during probation,</b> Acas says the employer must give the correct notice, and should follow a fair procedure and give the reasons in writing.</li>
<li>Acas says employees have a right to ask to be accompanied to meetings that could end in dismissal. It adds that this might not apply to some probation review meetings.</li>
<li>Our <a href="../probation-period-rules/">guide to probation periods</a> covers reviews, extensions and passing, with a tool for your own dates.</li>
</ul>

<h2>What changes once you reach 6 months</h2>
<ul>
<li><b>Your employer needs a fair reason and a fair process</b> to dismiss you. Acas says employers can still dismiss employees fairly after 6 months.</li>
<li><b>You can ask for written reasons</b> for a dismissal. The time needed for this right is also due to fall from 2 years to 6 months.</li>
<li><b>A fixed-term contract that is not renewed counts as a dismissal.</b> The government says that for someone with 6 months or more, the employer will need to make sure that not renewing it is fair.</li>
<li><b>If you already have 6 months on 1 January 2027,</b> you are due to be protected from that day.</li>
<li><b>If your job ends before 1 January 2027,</b> the 2-year rule still applies. The <a href="../unfair-dismissal-checker/">full checker</a> looks at your last day too.</li>
</ul>

<h2>If you are dismissed</h2>
<ul>
<li><b>Ask your employer to put the reason in writing,</b> and keep copies of your contract, payslips and any messages about the dismissal.</li>
<li><b>Appeal.</b> Acas says the employer should tell you how to appeal.</li>
<li><b>Tell Acas before any tribunal claim.</b> Acas says you have 6 months minus 1 day for most claims where the problem happened on or after 1 October 2026. For unfair dismissal the clock usually starts on the last day of your notice, or the day you were dismissed if you got no notice. <a href="../unfair-dismissal-changes-2027/#rules-tool">Work out your date</a>.</li>
</ul>
"""
faq1 = [
    ("Can I be sacked in my first 6 months?",
     "Yes, but not for any reason. Until you have been in the job long enough you usually cannot claim ordinary unfair dismissal. You are still protected from discrimination and from dismissal for an automatically unfair reason, such as being pregnant or whistleblowing, and you must still be given notice."),
    ("When do I get protection from unfair dismissal?",
     "Today it usually takes 2 years in the job. The government says that from 1 January 2027 it will take 6 months in England, Scotland and Wales. Acas says someone will be protected if they already have at least 6 months' service on 1 January 2027."),
    ("How much notice must I get in my first 6 months?",
     "GOV.UK says you must be given at least the notice in your contract or the statutory minimum, whichever is longer. The government says the statutory notice period is 1 week for someone who has worked for their employer for 1 month to 2 years."),
    ("Do I get holiday and sick pay during probation?",
     "Acas says day one rights apply during probation, including minimum wage and paid holiday. It also says employees can take time off sick during probation and are entitled to sick pay."),
    ("Can my employer extend my probation to avoid the 6-month rule?",
     "Probation does not decide your unfair dismissal rights. Acas says the Act does not affect probation periods and they can be any length. Protection depends on how long you have been in the job."),
]
guide("first-six-months-in-a-job/",
      "Your rights in the first 6 months of a job (2027 rules)",
      "What you can rely on in the first 6 months of a job in England, Scotland and Wales: day one rights, notice, probation and when unfair dismissal protection begins from 1 January 2027.",
      g1, faq1,
      ["employee", "employer", "govuk_dismissal", "govuk_what_to_do", "acas", "acas_probation", "acas_probation_dismissal", "acas_notice", "acas_time_limits"],
      START_JS)

# ----- Guide 2: small employers -----
FAIR = "\n".join(f"<li>{e(x)}</li>" for x in facts["employers"]["fair_reasons"])
REASONABLE = "\n".join(f"<li>{e(x)}</li>" for x in facts["employers"]["acting_reasonably"])
g2 = f"""
<h1>Small employers: what to do before 1 January 2027</h1>
<p class="lead">From 1 January 2027 staff in England, Scotland and Wales are due to be able to claim unfair dismissal after 6 months, not 2 years, and the limit on compensation goes. This is what the government and Acas say, and a short list to work through.</p>
<dl class="facts">
<div><dt>Who is covered on the day</dt><dd>Staff with 6 months or more on 1 January 2027</dd></div>
<div><dt>Dismissals before then</dt><dd>Still under the 2-year rule</dd></div>
<div><dt>Limit on compensation</dt><dd>Removed from 1 January 2027</dd></div>
<div><dt>Notice periods</dt><dd>No change</dd></div>
</dl>
{START_TOOL.replace("__HEAD__", "When does a member of staff become protected?").replace("__LABEL__", "The day they started work for you")}
<p>{NOT_YET}</p>

<h2>What is changing</h2>
<ul>
<li><b>6 months, not 2 years.</b> The time an employee needs to claim "ordinary" unfair dismissal falls from 2 years to 6 months.</li>
<li><b>It covers people you already employ.</b> The government says protection is extended immediately to employees who already have 6 months' service or more. Others get it when they reach 6 months.</li>
<li><b>By our count, that is anyone who started on or before 1 July 2026</b> and is still with you on 1 January 2027. The official pages do not spell out the count to the day.</li>
<li><b>No limit on the compensatory award.</b> Today it is the lower of £123,543 or 52 weeks' gross pay. The government says how awards are worked out does not change: they are based on the losses the person can show.</li>
<li><b>Written reasons after 6 months.</b> The right to ask for written reasons for a dismissal also falls from 2 years to 6 months.</li>
<li><b>Spent convictions.</b> There will be no minimum time in the job for protection from dismissal because of a spent conviction.</li>
</ul>

{shop.try_line(SITE_ID, "../")}

<h2>Dismissals between now and 1 January 2027</h2>
<ul>
<li>The government says that for a dismissal with an "effective date of termination" before 1 January 2027, the 2-year rule is still in force.</li>
<li>Acas says that in almost all cases the job ends on the last day of the notice period, or the day of dismissal if no notice was given.</li>
<li><b>Notice counts as time worked.</b> The government says statutory notice periods are regarded as service when working out whether a dismissal falls within the qualifying period, whether or not they are complied with. For someone with 1 month to 2 years, that is 1 week.</li>
<li><b>Late December is the risky part.</b> The official pages do not say whether unpaid legal minimum notice can move an end date past 1 January 2027. If a dismissal would take effect in the last week or two of December 2026, get advice first.</li>
<li>Rights that need no minimum time, such as protection from discrimination and "automatically unfair" dismissal, apply the whole way through.</li>
</ul>

<h2>You can still dismiss fairly</h2>
<p>The government says employers will still be able to dismiss for legitimate reasons, such as poor performance, if the decision is fair, which includes following a suitable fair process. GOV.UK says valid reasons include:</p>
<ul>
{FAIR}
</ul>
<p>GOV.UK says that even with a fair reason, a dismissal is only fair if you also act reasonably. A tribunal would look at whether you:</p>
<ul>
{REASONABLE}
</ul>
<p>GOV.UK also says you must set out your dismissal and disciplinary rules and procedures in writing. Acas says a fair procedure should follow its <a href="https://www.acas.org.uk/acas-code-of-practice-on-disciplinary-and-grievance-procedures" rel="noopener">Code of Practice on disciplinary and grievance procedures</a> for conduct and capability cases. Our guide to <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a> takes you through the steps in that Code, with a list to tick through.</p>

<h2>Probation periods</h2>
<ul>
<li>Acas says the Act does not affect probation periods. There is no legal requirement to have one, and they can be any length.</li>
<li>The government says: if you use a contractual probation period, consider how it will work with a 6-month qualifying period.</li>
<li>Acas says employers might want probation to end before someone gets protection from unfair dismissal, but that this "does not avoid legal risks", because other protections apply during probation: discrimination, whistleblowing and breach of contract.</li>
<li>Acas also says probations of 6 months or less might not suit every role, for example technical or specialist ones.</li>
<li><b>Dismissing during probation:</b> Acas says it should be a last resort. Give the correct notice, follow a fair procedure, give the reasons in writing, and make reasonable adjustments for disabled employees.</li>
<li>Our <a href="../probation-period-rules/">guide to probation periods</a> has what Acas says on reviews, extensions and passing, and a tool that shows whether a probation ends before protection begins.</li>
</ul>

<h2>Fixed-term contracts and notice</h2>
<ul>
<li><b>Not renewing a fixed-term contract counts as a dismissal.</b> For an employee with at least 6 months, the government says you will need to make sure that not renewing it is a fair dismissal.</li>
<li><b>Notice periods do not change.</b> Keep looking at both the legal minimum and what the contract says.</li>
</ul>

{shop.writing(SITE_ID, "../", "Three things are worth having on paper before 1 January 2027. First, a list of every start date and the day each person reaches 6 months. Second, your dismissal and disciplinary rules: GOV.UK says you must set them out in writing. Third, a note of each probation review, warning and meeting, made at the time, so you can show the reason and the process if you are asked. If you do dismiss someone during probation, Acas says to give the reasons in writing.", ["Staff start dates tracker in Excel: who is protected, and from when", "Probation review record", "Fair dismissal checklist to tick through before any decision", "Letter: dismissal with notice"])}
<h2>A short list to work through</h2>
<p>This is our own plain checklist, built from the official points above. It is not a legal requirement.</p>
<ol>
<li><b>List every start date.</b> Mark who will have 6 months on 1 January 2027 and when everyone else gets there. The date tool at the top does one person at a time.</li>
<li><b>Look at your probation wording.</b> Check how its length, reviews and any extension fit with the 6-month point.</li>
<li><b>Check your written rules.</b> Make sure your disciplinary and dismissal procedure is written down and follows the Acas Code.</li>
<li><b>Keep notes.</b> Record performance reviews, warnings and meetings, so you can show the reason and the process if you are asked.</li>
<li><b>Find fixed-term contracts that end after 1 January 2027</b> where the person will have 6 months or more.</li>
<li><b>Get advice if unsure.</b> The government says you may want independent advice when updating your employment policies.</li>
</ol>

<h2>Other changes Acas lists for January 2027</h2>
<ul>
<li>Employers will have a duty to tell workers about their right to join a trade union.</li>
<li>Employers will need to consult before creating, updating or reviewing a tipping policy.</li>
<li>Acas says that in most cases how these changes will be brought in is subject to government consultations, so check its <a href="{SRC["acas_era"]}" rel="noopener">Employment Rights Act 2025 page</a> for the latest.</li>
</ul>
"""
faq2 = [
    ("Do existing staff get the 6-month right on 1 January 2027?",
     "Yes. The government's factsheet says protection is extended immediately to employees who already have six months' service or more. Other employees gain it once they reach six months' service."),
    ("Can I still dismiss someone after 6 months?",
     "Yes. The government says employers will still be able to dismiss employees for legitimate reasons, such as poor performance, if the decision to dismiss is fair, which includes following a suitable fair process."),
    ("Should I shorten my probation period to under 6 months?",
     "That is your choice. The government says to consider how a contractual probation period will operate with a 6-month qualifying period. Acas says ending probation before protection begins does not avoid legal risks, and that 6 months or less might not suit all roles."),
    ("What if I dismiss someone in December 2026?",
     "The government says that for dismissals with an effective date of termination before 1 January 2027, the 2-year qualifying period is still in force. Statutory notice counts as service whether or not it is given, so get advice on any dismissal that takes effect close to 1 January 2027."),
    ("Is there still a cap on unfair dismissal compensation?",
     "The government says the cap on the compensatory award will be removed from 1 January 2027. As of 6 April 2026 it is the lower of £123,543 or 52 weeks' gross pay. The government says the vast majority of awards are well below the cap."),
]
guide("employers-unfair-dismissal-2027/",
      "Small employers: the 6-month unfair dismissal rule in 2027",
      "What small employers in Great Britain need to know before 1 January 2027: who is covered, December dismissals, probation, fair reasons and a checklist.",
      g2, faq2,
      ["employer", "factsheet", "govuk_fair", "govuk_eligibility", "acas", "acas_probation", "acas_probation_dismissal", "acas_era"],
      START_JS)

# ----- Guide 3: the other changes -----
g3 = f"""
<h1>Compensation limit, written reasons and time limits: the other unfair dismissal changes</h1>
<p class="lead">The 6-month rule gets the headlines, but more is changing for unfair dismissal in England, Scotland and Wales. The limit on compensation goes, written reasons need less time in the job, and the time limit to claim has already doubled.</p>
<dl class="facts">
<div><dt>Limit on compensation</dt><dd>Removed from 1 January 2027</dd></div>
<div><dt>Written reasons</dt><dd>After 6 months, down from 2 years</dd></div>
<div><dt>Spent convictions</dt><dd>No minimum time in the job</dd></div>
<div><dt>Time limit to tell Acas</dt><dd>6 months minus 1 day, since 1 October 2026</dd></div>
</dl>

<div class="card" id="rules-tool">
<h2 style="margin-top:0">Which rules apply to my dates?</h2>
<label for="rend">The last day of the job<span class="hint">The last day of the notice period. If no notice was given, the day of the dismissal.</span></label>
<input type="date" id="rend">
<button id="rgo" type="button">Show the rules</button>
<div id="rout" aria-live="polite"></div>
</div>
<p>{NOT_YET} The longer time limit is already law.</p>

<h2>The limit on compensation is removed</h2>
<ul>
<li><b>Today there is a cap</b> on the "compensatory award" a tribunal can make for unfair dismissal. The government's factsheet says that as of 6 April 2026 it is the lower of <b>£123,543 or 52 weeks' gross pay</b>.</li>
<li><b>From 1 January 2027 the cap is removed.</b></li>
<li><b>How awards are worked out does not change.</b> The government says claims will still be worked out from the actual and expected losses the person can show.</li>
<li><b>Most awards are far below the cap.</b> The factsheet says there were 646 reported unfair dismissal awards in 2023 to 2024 and the middle award was <b>£6,746</b>.</li>
<li><b>Why remove it?</b> The government says it will stop employers treating the cost of an unfair dismissal as part of business as usual, and that the cap gave people a reason to build more complex cases that allege discrimination as well.</li>
<li>The official pages do not say whether the separate "basic award" changes, or exactly which dismissals the removal covers by date.</li>
</ul>

<h2>Written reasons for dismissal after 6 months</h2>
<ul>
<li><b>Today:</b> GOV.UK says you have the right to ask for a written statement of the reasons if you are an employee and have completed 2 years' service.</li>
<li><b>From 1 January 2027:</b> the time needed falls to <b>6 months</b>.</li>
<li><b>14 days.</b> GOV.UK says the employer must supply the statement within 14 days of you asking.</li>
<li><b>Maternity leave.</b> GOV.UK says that if you are dismissed while on Statutory Maternity Leave, your employer must give you a written statement even if you have not asked, however long you have worked there. The government's factsheet says the time rule also does not apply where the dismissal takes place during pregnancy or adoption leave.</li>
<li>The official pages do not say that the 14 days or the maternity rule change.</li>
</ul>

<h2>Spent convictions</h2>
<ul>
<li>The government says the qualifying period for protection against unfair dismissal "for reason of spent convictions" will be removed from 1 January 2027.</li>
<li>In plain words: no minimum time in the job will be needed for that protection.</li>
<li>The official pages we read give no more detail than this. If it affects you, ask Acas.</li>
</ul>

<h2>The time limit to claim has already changed</h2>
<ul>
<li>Acas says the law on time limits changed on <b>1 October 2026</b>.</li>
<li><b>Problem on or after 1 October 2026:</b> you have 6 months minus 1 day for most claims.</li>
<li><b>Problem before 1 October 2026:</b> 3 months minus 1 day for most claims.</li>
<li><b>When the clock starts for unfair dismissal:</b> in most cases, the last day of your notice period, or the day you were dismissed if you got no notice.</li>
<li><b>You must tell Acas first.</b> Acas will offer free "early conciliation". Telling Acas pauses the clock until early conciliation ends, but only if you tell Acas inside the time limit.</li>
<li>The government says that once you get your certificate from Acas, you have at least 1 month left to make the claim.</li>
<li>The Acas page on unfair dismissal still said "3 months minus 1 day" when we read it on {CHECKED}. Its newer time limits page and the government pages say 6 months.</li>
<li>For other kinds of claim, such as pay, discrimination or redundancy pay, use the <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2>What stays the same</h2>
<ul>
<li><b>Day one protections.</b> The government says the Act does not change the existing protections against discrimination and "automatically unfair" dismissal.</li>
<li><b>Fixed-term contracts.</b> Not renewing one when it ends still counts as a dismissal.</li>
<li><b>Notice periods.</b></li>
<li><b>Northern Ireland.</b> The changes do not apply there. GOV.UK says the qualifying period in Northern Ireland is still usually 1 year.</li>
</ul>

<h2>What else Acas lists for 2027</h2>
<ul>
<li><b>January 2027:</b> a duty on employers to tell workers about their right to join a trade union, and a duty to consult before creating, updating or reviewing a tipping policy.</li>
<li><b>January 2027:</b> clauses in agreements that stop workers speaking about work-related harassment or discrimination will no longer hold.</li>
<li><b>March 2027:</b> "fire and rehire" will become an automatically unfair dismissal in most cases. Acas says the government has not given an exact date yet.</li>
<li>Acas says that in most cases how these changes will be brought in is subject to government consultations. Its <a href="{SRC["acas_era"]}" rel="noopener">Employment Rights Act 2025 page</a> has the latest.</li>
</ul>
"""
faq3 = [
    ("Is the cap on unfair dismissal compensation being removed?",
     "Yes. The government says the current cap on compensatory awards for unfair dismissal will be removed from 1 January 2027. As of 6 April 2026 the cap is the lower of £123,543 or 52 weeks' gross pay."),
    ("Will unfair dismissal payouts get bigger?",
     "The government says there is no change to how compensatory awards are calculated: they are based on actual and projected losses evidenced by the claimant. It says the vast majority of awards are well below the current cap. The median award in 2023/24 was £6,746."),
    ("How long do I have to claim unfair dismissal?",
     "Acas says the law changed on 1 October 2026. If the problem happened on or after that date you have 6 months minus 1 day for most claims. For unfair dismissal the time limit usually starts from the last day of your notice period, or the date you were dismissed if you got no notice."),
    ("When can I ask for written reasons for my dismissal?",
     "GOV.UK says you can ask if you are an employee and have completed 2 years' service, and the employer must supply the statement within 14 days. The government says the time needed will fall from 2 years to 6 months from 1 January 2027."),
    ("What is changing for spent convictions?",
     "The government says the qualifying period for protection against unfair dismissal for reason of spent convictions will be removed from 1 January 2027. The official pages give no more detail."),
]
guide("unfair-dismissal-changes-2027/",
      "Unfair dismissal 2027: compensation cap removed, time limits",
      "The other unfair dismissal changes in England, Scotland and Wales: the compensation cap is removed from 1 January 2027, written reasons after 6 months, and 6 months to claim. With a date tool.",
      g3, faq3,
      ["employee", "employer", "factsheet", "govuk_dismissal", "govuk_what_to_do", "govuk_eligibility", "acas", "acas_time_limits", "acas_era"],
      RULES_JS)

# ----- Guide 4: the tribunal time limit calculator -----
# Every rule is on an official page listed in facts.json under "time_limits" (read on CHECKED).
#  - Most claims: 6 months minus 1 day if the problem happened on or after 1 October 2026, 3 months minus 1 day before it.
#  - The count is Acas's own: add the calendar months, then take off 1 day. Acas's two examples are checked in the tool.
#  - Statutory redundancy pay was 6 months minus 1 day before and after, counted from the day the job ends.
#  - Equal pay: the official pages give the length but not the day the count starts, so no date is shown.
#  - Breach of contract: the day the contract ended decides (1 October 2026 in England and Wales, 9 November 2026 in Scotland).
#  - A job that ended from 1 October to 31 December 2026 may have been ended by a notice given before 1 October. The official
#    pages do not say which limit that falls under, so the tool also shows the earlier, safer date.
TIME_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var OCT=parseDay('2026-10-01'),NOV=parseDay('2026-11-09'),YEAR_END=parseDay('2026-12-31');
var LABEL={
 dismissal:['The last day of the job','The last day of your notice period. If you got no notice, the day you were dismissed.'],
 discrimination:['The most recent date of discrimination in your claim','If it happened more than once, the latest date you want to include.'],
 pay:['The date you were not paid correctly','For example the pay day when the money was short or missing.'],
 redundancy:['The date your job ended',''],
 equalpay:['',''],
 contract:['The date the contract ended','For example the last day of the job.'],
 other:['The date the problem at work happened','']
};
function limitDay(d,months){return addDays(addMonths(d,months),-1);}
function show(){
  var k=$('tkind').value;
  $('twhererow').className=k==='contract'?'':'hidden';
  $('tdaterow').className=k==='equalpay'?'hidden':'';
  $('tdatelabel').firstChild.nodeValue=LABEL[k][0];
  $('tdatehint').textContent=LABEL[k][1];
}
$('tkind').addEventListener('change',show);show();
$('tgo').addEventListener('click',function(){
  var k=$('tkind').value,out=$('tout');
  if(k==='equalpay'){
    out.innerHTML='<div class="result warn"><div class="big">6 months minus 1 day</div><ul><li>Acas lists equal pay claims among the few that already had 6 months minus 1 day before 1 October 2026.</li><li>The official pages we read do not say which day the count starts from for an equal pay claim, so we do not show a date. <b>Ask Acas for your own date.</b></li><li>You must tell Acas before you can make a claim, and inside the time limit.</li></ul></div>';
    out.scrollIntoView({behavior:'smooth',block:'nearest'});return;
  }
  var d=parseDay($('tdate').value);
  if(!d){out.innerHTML='<div class="result warn"><div class="big">Please enter the date.</div></div>';return;}
  var change=(k==='contract'&&$('twhere').value==='scot')?NOV:OCT;
  var months=(k==='redundancy'||d>=change)?6:3;
  var last=limitDay(d,months),now=todayDay(),left=Math.round((last-now)/86400000);
  var items=[];
  if(k==='redundancy')items.push('<b>Time limit:</b> 6 months minus 1 day. Acas says this is the limit for a statutory redundancy pay claim, counted from the date your job ends. It was already 6 months before 1 October 2026.');
  else if(k==='contract')items.push('<b>Time limit:</b> '+months+' months minus 1 day. For breach of contract the government says the day the contract ended decides: 6 months if it ended on or after '+(change===NOV?'9 November 2026 in Scotland':'1 October 2026 in England and Wales')+', 3 months if before.');
  else items.push('<b>Time limit:</b> '+months+' months minus 1 day. '+(months===6?'The date is on or after 1 October 2026, when the limit for most claims became longer.':'The date is before 1 October 2026, so the older, shorter limit applies.'));
  items.push('<b>How we counted:</b> the way Acas shows it. Start from '+nice(d)+', add '+months+' calendar months, then take off 1 day. The limit ends at 11:59pm on that day.');
  if(addMonths(d,months).getUTCDate()!==d.getUTCDate())items.push('<b>Take extra care:</b> the month the count lands in is shorter than the one it starts in, so the last day is less certain. Tell Acas well before it.');
  if(k==='dismissal'&&d>=OCT&&d<=YEAR_END)items.push('<b>Were you given notice before 1 October 2026?</b> The official pages do not say which limit applies when notice was given before that day and the job ended after it. To be safe, treat <b>'+nice(limitDay(d,3))+'</b> as your last day unless Acas tells you otherwise.');
  if(k==='contract')items.push('The official pages we read do not say which day the count starts from for a breach of contract claim. We counted from the day the contract ended. Check with Acas.');
  if(k==='discrimination')items.push('If it happened more than once or is still happening, Acas says working out the limit can be complex. Ask Acas.');
  if(k==='other')items.push('A few claims have their own limit. One example: asking a tribunal for "interim relief" has a limit of 7 days.');
  if(last<now){
    items.push('<b>You can still try.</b> Acas says you can still make a claim after the limit has passed and it is up to the judge whether to accept it, but in most cases time limits are strictly enforced. Contact Acas today.');
  }else{
    items.push('<b>Telling Acas pauses the clock</b> until early conciliation ends, but only if you tell Acas inside the time limit.');
    items.push('Raising a grievance or appealing with your employer does <b>not</b> change the time limit.');
  }
  items.push('This date is our count from the official rules. It is too important to rest on a website, so check your own date with Acas.');
  var big=last<now?'The time limit looks to have passed on '+nice(last):'Tell Acas by '+nice(last);
  var sub=last<now?'':'<p style="margin:.3em 0 0"><b>'+(left===0?'That is today.':left===1?'That is tomorrow.':'That is '+left+' days from today.')+'</b> Do not leave it to the last day.</p>';
  out.innerHTML='<div class="result '+(last<now?'bad':'warn')+'"><div class="big">'+big+'</div>'+sub+'<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
"""

g4 = f"""
<h1>Employment tribunal time limit calculator</h1>
<p class="lead">The time limit for most employment tribunal claims went up from 3 months to 6 months on 1 October 2026. Choose what your claim is about, enter the date, and see the last day to tell Acas. Free, in plain English, for England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Problem on or after 1 October 2026</dt><dd>6 months minus 1 day, for most claims</dd></div>
<div><dt>Problem before 1 October 2026</dt><dd>3 months minus 1 day, for most claims</dd></div>
<div><dt>First step</dt><dd>Tell Acas, inside the time limit</dd></div>
<div><dt>If you miss it</dt><dd>A judge decides, and limits are strictly enforced</dd></div>
</dl>

<div class="card" id="time-tool">
<h2 style="margin-top:0">Work out your last day</h2>
<label for="tkind">What is the claim about?</label>
<select id="tkind">
<option value="dismissal">Losing my job unfairly (unfair dismissal)</option>
<option value="discrimination">Discrimination</option>
<option value="pay">Not being paid correctly (pay and wages)</option>
<option value="redundancy">Statutory redundancy pay not paid</option>
<option value="equalpay">Equal pay</option>
<option value="contract">Breach of contract</option>
<option value="other">Something else</option>
</select>
<div id="twhererow" class="hidden">
<label for="twhere">Where was the job?</label>
<select id="twhere"><option value="ew">England or Wales</option><option value="scot">Scotland</option></select>
</div>
<div id="tdaterow">
<label for="tdate" id="tdatelabel">The last day of the job<span class="hint" id="tdatehint"></span></label>
<input type="date" id="tdate">
</div>
<button id="tgo" type="button">Show my last day</button>
<div id="tout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>The time limits now</h2>
<ul>
<li>Acas says the law on time limits changed on <b>1 October 2026</b>, and that how long you have depends on when the problem happened.</li>
<li><b>Problem on or after 1 October 2026:</b> 6 months minus 1 day for most claims.</li>
<li><b>Problem before 1 October 2026:</b> 3 months minus 1 day for most claims.</li>
<li>GOV.UK says the same: you usually have 6 months if the problem happened on or after 1 October 2026, and 3 months if it happened before.</li>
<li>The government says the change brings most claims into line with statutory redundancy pay and equal pay claims, which already had 6 months.</li>
</ul>

<h2>How to count the days</h2>
<ul>
<li>Acas's method: <b>add the calendar months, then take off 1 day</b>. The limit ends at 11:59pm on that day.</li>
<li><b>Acas's example, old limit:</b> paid the wrong amount on 30 September 2026. Add 3 calendar months and take off 1 day. The limit ends at 11:59pm on 29 December 2026.</li>
<li><b>Acas's example, new limit:</b> paid the wrong amount on 1 October 2026. Add 6 calendar months and take off 1 day. The limit ends at 11:59pm on 31 March 2027.</li>
<li>One day's difference in the problem, three months' difference in the limit. The calculator above counts the same way.</li>
</ul>

<h2>Which day does the clock start?</h2>
<ul>
<li>Acas says that in most cases the time limit starts from the date the problem at work happened.</li>
<li><b>Unfair dismissal:</b> in most cases, the last day of your notice period, or the date you were dismissed if your employer gave no notice.</li>
<li><b>Discrimination:</b> the most recent date of discrimination you are including in your claim.</li>
<li><b>Pay and wages:</b> the date you were not paid correctly.</li>
<li><b>Statutory redundancy pay:</b> the date your job ends.</li>
<li>Acas says working it out can be complex, most of all when there have been several incidents or the problem is still happening. If that is you, ask Acas.</li>
</ul>

<h2>Claims with their own limits</h2>
<ul>
<li><b>Statutory redundancy pay:</b> 6 months minus 1 day, both before and after the change.</li>
<li><b>Contractual redundancy pay</b> (extra redundancy pay promised in your contract): Acas says you might only have 3 months minus 1 day.</li>
<li><b>Equal pay:</b> 6 months minus 1 day, both before and after the change.</li>
<li><b>Certain claims against a trade union, and certain claims by members of the armed forces:</b> Acas lists these as 6 months minus 1 day before the change too.</li>
<li><b>Breach of contract in England and Wales:</b> the government says the 6 months applies where the contract ended on or after 1 October 2026.</li>
<li><b>Breach of contract in Scotland:</b> the change came later, on <b>9 November 2026</b>. Before that day it is 3 months minus 1 day.</li>
<li><b>Interim relief</b> (an urgent application that can go with some unfair dismissal claims): Acas says it must be made within <b>7 days</b> of the day the job ended. Acas has <a href="{SRC["acas_interim"]}" rel="noopener">a page on it</a>.</li>
</ul>

<h2>You must tell Acas first</h2>
<ul>
<li><b>The first step is to tell Acas</b> that you are thinking about a claim. It is free. Acas calls this "notifying" them.</li>
<li><b>Do it inside your time limit.</b></li>
<li><b>Telling Acas pauses the clock</b> until early conciliation ends. Acas says this only applies if you tell them inside the time limit.</li>
<li><b>Early conciliation</b> is when an Acas conciliator speaks to you and your employer separately to help you reach an agreement. It is voluntary for both sides.</li>
<li>Acas says early conciliation can last <b>up to 12 weeks</b>. When we read its page on {CHECKED}, Acas said its service was very busy and it could take around 9 weeks to start.</li>
<li>The government's guide to unfair dismissal says that once you get your certificate from Acas, you have at least 1 month left to make the claim.</li>
<li>You can tell Acas with its <a href="{SRC["acas_notify"]}" rel="noopener">online form</a>.</li>
</ul>

<h2>What does not stop the clock</h2>
<ul>
<li><b>A grievance, a disciplinary or an appeal.</b> Acas says going through these does not change your time limit. If they take a long time, you still need to tell Acas before the limit runs out. See our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a>.</li>
<li><b>Raising the problem with your employer first.</b> Still worth doing, but the limit stays the same.</li>
<li>GOV.UK warns that you may not be able to claim if you miss the deadline, even if that is because you were trying to sort it out directly.</li>
</ul>

<h2>If the time limit has passed</h2>
<ul>
<li>Acas says you can still make a claim, and it is up to the judge to decide whether to accept it.</li>
<li>The government says judges can consider late claims case by case.</li>
<li><b>Do not count on it.</b> Acas says that in most cases time limits are strictly enforced. Contact Acas straight away.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>The government's guide for employers says to change "three months" to "six months" wherever your policies and letters mention the time limit for a tribunal claim.</li>
<li>Our suggestion, not an official rule: a claim can now arrive 6 months after the event, and later once early conciliation is added, so keep notes, letters and records of decisions for longer than you used to.</li>
<li>The steps for a claim have not changed. The person still has to tell Acas first.</li>
</ul>

<h2>Where this applies</h2>
<ul>
<li>The government says the change applies in <b>England, Wales and Scotland</b>.</li>
<li><b>Northern Ireland</b> has its own tribunals and its own way to claim. The government says the change reaches only certain kinds of case there. If you work in Northern Ireland, do not rely on this page.</li>
</ul>

<h2>What the official pages do not say</h2>
<ul>
<li>Which limit applies when you were given notice before 1 October 2026 and the job ended on or after it. The calculator shows the earlier date as well, to be safe.</li>
<li>Exactly how the pause for early conciliation is counted. Acas will tell you your own date.</li>
<li>Which day the count starts from for equal pay and breach of contract claims.</li>
<li>Some older Acas pages still said "3 months minus 1 day" when we read them on {CHECKED}. Its time limits page, updated on 16 November 2026, and the government pages give the 6 months.</li>
</ul>
"""
faq4 = [
    ("How long do I have to make an employment tribunal claim?",
     "Acas says the law changed on 1 October 2026. If the problem happened on or after that date you have 6 months minus 1 day for most claims. If it happened before, you have 3 months minus 1 day for most claims. You must tell Acas first, inside that time limit."),
    ("When did the tribunal time limit change from 3 months to 6 months?",
     "On 1 October 2026, for problems at work that happened on or after that date. For breach of contract claims in Scotland the change came on 9 November 2026."),
    ("How do I work out 6 months minus 1 day?",
     "Acas says to add 6 calendar months to the date of the problem, then take off 1 day. Its example: paid the wrong amount on 1 October 2026, the time limit ends at 11:59pm on 31 March 2027."),
    ("Does telling Acas stop the clock?",
     "Acas says that when you notify it, your time limit is paused until early conciliation ends. This only applies if you notify Acas within your time limit. Early conciliation can last up to 12 weeks."),
    ("Does a grievance or an appeal extend the time limit?",
     "No. Acas says going through grievance, disciplinary or appeal procedures does not change your time limit. You still need to notify Acas before the limit runs out."),
    ("Can I still claim if I missed the time limit?",
     "Acas says you can still make a claim and it is up to the judge to decide whether to accept it. However, in most cases time limits are strictly enforced."),
    ("What is the time limit to claim redundancy pay?",
     "Acas says that for a statutory redundancy pay claim you have 6 months minus 1 day, starting from the date your job ends. For a contractual redundancy pay claim you might only have 3 months minus 1 day."),
]
guide("employment-tribunal-time-limit-calculator/",
      "Employment tribunal time limit calculator: 6 months from October 2026",
      "Free calculator for the employment tribunal time limit in England, Scotland and Wales. It rose from 3 months to 6 months on 1 October 2026. Enter your date to see the last day to tell Acas.",
      g4, faq4,
      ["acas_time_limits", "acas_notify", "acas_early_conciliation", "acas_interim", "acas_redundancy_pay", "bizgov_time_employee", "bizgov_time_employer", "govuk_tribunal", "employee"],
      TIME_JS)

# ----- Guide 5: the notice period calculator -----
# Every rule is on an official page listed in facts.json under "notice_periods" (read on CHECKED).
#  - From the employer: nothing set by law in the first month, 1 week from 1 month to 2 years, then 1 week for each
#    full year, up to 12 weeks from 12 years. Acas's example (4 years and 9 months gives 4 weeks) is checked in the tool.
#  - From the employee: 1 week after at least 1 month in the job.
#  - The contract can ask for more, never less. The tool shows whichever is longer.
#  - The official pages do not say which day the time in the job is counted to, or how a week is counted to the day.
#    The tool counts to the day notice is given, and treats the notice as starting the next day (Acas's rule where the
#    contract is silent and notice is given in person or by resigning). The last day is always shown as "by our count".
NOTICE_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
function iso(d){return d.toISOString().slice(0,10);}
$('ngiven').value=iso(todayDay());
function fullYears(s,g){var y=0;while(y<80&&addMonths(s,12*(y+1))<=g)y++;return y;}
function wk(n){return n===1?'1 week':n+' weeks';}
function legalWeeks(who,s,g){
  if(addMonths(s,1)>g)return 0;
  if(who==='me')return 1;
  var y=fullYears(s,g);
  return y<2?1:Math.min(y,12);
}
function who(){return $('nwho').value;}
function label(){
  $('ngivenlabel').firstChild.nodeValue=who()==='me'?'The day you hand in your notice':'The day notice is given';
  $('ngivenhint').textContent=who()==='me'?'':'The day the employer tells the employee, or plans to.';
}
$('nwho').addEventListener('change',label);label();
$('ngo').addEventListener('click',function(){
  var out=$('nout'),w=who(),s=parseDay($('nstart').value),g=parseDay($('ngiven').value);
  function say(t){out.innerHTML='<div class="result warn"><div class="big">'+t+'</div></div>';}
  if(!s){say('Please enter the day the job started.');return;}
  if(!g){say('Please enter the day notice is given.');return;}
  if(g<s){say('The day notice is given is before the day the job started. Please check the two dates.');return;}
  var legal=legalWeeks(w,s,g),years=fullYears(s,g),items=[];
  var legalEnd=addDays(g,7*legal);
  var cn=parseFloat($('ncontract').value),unit=$('nunit').value,hasC=!isNaN(cn)&&cn>0,cEnd=null,cText='';
  if(hasC){
    cn=Math.round(cn);if(cn<1)cn=1;
    cEnd=unit==='months'?addMonths(g,cn):addDays(g,unit==='weeks'?7*cn:cn);
    cText=cn+' '+(cn===1?unit.slice(0,-1):unit);
  }
  var useC=hasC&&cEnd>legalEnd,last=useC?cEnd:legalEnd,big,cls='warn';
  var timeIn=years>=1?(years===1?'1 full year':years+' full years'):(legal?'at least 1 month but less than 1 year':'less than 1 month');
  items.push('<b>Time in the job</b> on the day notice is given: '+timeIn+'.');
  if(w==='employer'){
    if(legal===0)items.push('<b>Legal minimum:</b> the official pages only set a legal minimum once an employee has worked for at least a month. Before that, the notice is whatever the contract says.');
    else if(years<2)items.push('<b>Legal minimum: 1 week.</b> Acas says the legal minimum is 1 week for an employee who has worked there for 1 month to 2 years.');
    else if(years<12)items.push('<b>Legal minimum: '+wk(legal)+'.</b> Acas says it is 1 week for each full year worked, for an employee with 2 to 12 years.');
    else items.push('<b>Legal minimum: 12 weeks.</b> Acas says 12 weeks is the legal minimum for an employee who has worked there for 12 years or more. It does not go higher.');
  }else{
    if(legal===0)items.push('<b>Legal minimum:</b> Acas says that if you have worked there for less than 1 month and your written statement does not say a notice period, you do not have to give any notice.');
    else items.push('<b>Legal minimum: 1 week.</b> Acas says an employee who has worked there for at least 1 month must give a minimum of 1 week. The official pages give no higher legal minimum for longer service.');
  }
  if(hasC){
    if(useC)items.push('<b>Your contract says '+cText+'.</b> That is longer than the legal minimum, so the contract is what counts.');
    else if(legal>0&&cEnd<legalEnd)items.push('<b>Your contract says '+cText+'.</b> That is less than the legal minimum. '+(w==='employer'?'Acas says an employer can give more than the legal minimum but cannot give less, so the legal minimum applies.':'Acas says the minimum is 1 week once you have worked there for a month, so we have used that.'));
    else items.push('<b>Your contract says '+cText+'.</b> That is the same as the legal minimum.');
  }else{
    items.push('<b>Check the contract.</b> You left the contract box empty. The contract, the written statement or a staff policy may ask for more notice than the legal minimum, and then the longer one applies.');
  }
  var length=useC?cText:(legal?wk(legal):'');
  if(!length){
    big=w==='employer'?'No legal minimum notice yet: check the contract':'No notice set by law yet: check your written statement';
  }else{
    big=(w==='employer'?'The employer must give at least '+length+' of notice':'You must give at least '+length+' of notice');
    items.push('<b>Last day, by our count: '+nice(last)+'.</b> We treated the notice as starting the day after it is given, which is the rule Acas gives when the contract does not say and notice is given '+(w==='employer'?'in person':'by resigning')+'. The official pages do not say how a week is counted to the day, so check this date with Acas if it matters.');
    if(w==='employer')items.push('<b>Notice in a letter can start later.</b> Acas says written notice starts when the employee has had a reasonable amount of time to read it. Sent by registered post, that might be the day after it arrives.');
  }
  if(w==='employer'){
    var next=null,nextW=0;
    if(legal===0){next=addMonths(s,1);nextW=1;}
    else if(years<2){next=addMonths(s,24);nextW=2;}
    else if(years<12){next=addMonths(s,12*(years+1));nextW=years+1;}
    if(next&&Math.round((next-g)/86400000)<=31)items.push('<b>Close to the next step.</b> From '+nice(next)+' the legal minimum becomes '+wk(nextW)+'. The official pages do not say which day the time in the job is counted to. We counted to the day notice is given. Our suggestion, not an official rule: if you are within a few days of the step, treat the longer notice as the safe answer.');
    if(length&&g<parseDay('2027-01-01')&&last>=parseDay('2026-12-01'))items.push('<b>Unfair dismissal rules are due to change on 1 January 2027,</b> and the day the job ends decides which rule applies. Try this last day in our <a href="../unfair-dismissal-checker/">unfair dismissal checker</a>.');
    items.push('<b>Gross misconduct is different.</b> Acas says an employee dismissed for gross misconduct is not entitled to the legal minimum notice or pay for it.');
  }else if(length){
    items.push('<b>Giving less</b> than the notice you owe is likely to be a breach of contract, Acas says, unless you and your employer agree something else.');
  }
  items.push('These rules are for employees. Acas says agency workers, casual workers and people on zero-hours contracts are not likely to be employees.');
  if(length)cls='';
  out.innerHTML='<div class="result '+cls+'"><div class="big">'+big+'</div><ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
"""

g5 = f"""
<h1>Notice period calculator: how much notice must an employer give?</h1>
<p class="lead">Enter the day the job started and the day notice is given. See the legal minimum notice, whether the contract asks for more, and the last day of the job by our count. It works for being dismissed, being made redundant and resigning. Free, in plain English, for employees and small employers.</p>
<dl class="facts">
<div><dt>1 month to 2 years in the job</dt><dd>At least 1 week from the employer</dd></div>
<div><dt>2 to 12 years</dt><dd>1 week for each full year</dd></div>
<div><dt>12 years or more</dt><dd>12 weeks</dd></div>
<div><dt>If you resign</dt><dd>At least 1 week, after 1 month in the job</dd></div>
</dl>

<div class="card" id="notice-tool">
<h2 style="margin-top:0">Work out the notice</h2>
<label for="nwho">Who is ending the job?<span class="hint">Choose the employer for a dismissal or a redundancy.</span></label>
<select id="nwho">
<option value="employer">The employer is ending it</option>
<option value="me">The employee is resigning</option>
</select>
<label for="nstart">The day the job started</label>
<input type="date" id="nstart">
<label for="ngiven" id="ngivenlabel">The day notice is given<span class="hint" id="ngivenhint"></span></label>
<input type="date" id="ngiven">
<label for="ncontract">Notice in the contract, if you know it<span class="hint">Leave empty if you do not know. Look in the contract, the written statement or the staff handbook.</span></label>
<div style="display:flex;gap:8px"><input type="number" id="ncontract" min="1" max="52" step="1" inputmode="numeric" placeholder="e.g. 4" style="flex:1;min-width:0"><select id="nunit" aria-label="Weeks, months or days" style="flex:1;min-width:0"><option value="weeks">weeks</option><option value="months">months</option><option value="days">days</option></select></div>
<button id="ngo" type="button">Show the notice</button>
<div id="nout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>The legal minimum notice from an employer</h2>
<ul>
<li>Acas says the "statutory" notice period is the legal minimum once an employee has worked for an employer for <b>at least a month</b>.</li>
<li><b>1 month to 2 years in the job:</b> 1 week.</li>
<li><b>2 to 12 years:</b> 1 week for each full year worked.</li>
<li><b>12 years or more:</b> 12 weeks. That is the most the law asks for.</li>
<li><b>Acas's example:</b> someone who has worked for their employer for 4 years and 9 months is entitled to 4 weeks. Part years do not count.</li>
<li>GOV.UK gives the same three steps on its pages about redundancy, for staff and for employers.</li>
<li>The same legal minimum applies whether someone is dismissed or made redundant.</li>
</ul>

<h2>The contract can ask for more, never less</h2>
<ul>
<li>Acas says an employer may give more notice than the legal minimum, but <b>cannot give less</b>. Notice set by the employer is called "contractual" notice.</li>
<li>It may be written in the contract, in the written statement of employment particulars, or in a staff policy.</li>
<li>GOV.UK puts it this way: your employer may give you more than the statutory minimum, but they cannot give you less.</li>
<li>So the notice you are owed is the longer of the two. The calculator above compares them for you.</li>
<li>Acas says an employee who is not sure how much notice they will get should ask their employer.</li>
</ul>

<h2>When the notice starts</h2>
<ul>
<li>Acas says the contract might say when the notice period starts.</li>
<li><b>If the contract does not say,</b> it starts <b>the day after</b> the employer tells the employee in person, or the day after the employee tells the employer they are resigning.</li>
<li><b>Notice in writing</b> starts when the employee has had a reasonable amount of time to read it.</li>
<li>Acas's examples: told only in a letter sent by registered post, the notice might start the day after the letter arrives. Told only by letter while on holiday, it might start after the employee is home and has had time to read it.</li>
<li>GOV.UK says that when you resign, your notice usually runs from the start of the day after you handed it in.</li>
</ul>

<h2>If you are resigning</h2>
<ul>
<li><b>Less than 1 month in the job:</b> Acas says that if your written statement does not say a notice period, you do not have to give any notice.</li>
<li><b>At least 1 month:</b> you must give a minimum of 1 week. The official pages give no higher legal minimum for longer service.</li>
<li><b>Your contract may ask for more.</b> Acas says the contract, the written statement or a staff policy might say you need to give more than the legal minimum.</li>
<li><b>Two exceptions Acas gives:</b> your employer has seriously breached your contract, or you and your employer agree something else.</li>
<li><b>Giving too little notice</b> is likely to be a breach of contract. GOV.UK says your employer could take you to court.</li>
<li><b>In writing or not?</b> GOV.UK says your contract will tell you whether notice has to be in writing, and otherwise you can give it verbally. It suggests written notice if you think you will need to refer to it later.</li>
</ul>

<h2>Pay during notice</h2>
<ul>
<li>Acas says an employee must be paid as normal for any time they work during their notice.</li>
<li>With fixed hours and a steady rate of pay, that is full normal pay.</li>
<li><b>If you are off work during notice</b> (off sick, on holiday, on maternity, paternity or adoption leave, or ready to work but told not to), Acas says the pay depends on the type of notice.</li>
<li><b>The one-week rule:</b> Acas says an employee will not be entitled to full normal pay while off if their contractual notice is longer than the legal minimum by one week or more. They then get only the pay for the reason they are off, for example statutory sick pay.</li>
<li><b>In a redundancy,</b> GOV.UK says notice pay is based on the average you earned per week over the 12 weeks before the notice period starts.</li>
<li>Acas has <a href="{SRC["acas_notice_pay"]}" rel="noopener">a page on pay during the notice period</a> with each case set out.</li>
</ul>

<h2>Pay in place of notice, and garden leave</h2>
<ul>
<li><b>Payment in lieu of notice</b> (often called PILON) means the employee stops work straight away and is paid for the notice period.</li>
<li>Acas says the employer must give full pay for the notice period, and the contract ends straight away.</li>
<li><b>If it is not in the contract,</b> the employer can ask, but Acas says an employer cannot force an employee to agree to it.</li>
<li>GOV.UK tells employers that these payments must have tax and National Insurance taken off.</li>
<li><b>Garden leave</b> is when an employer tells an employee not to work part or all of their notice. Acas says the employee must be paid as usual, including benefits in their contract, and is still employed during garden leave, even though they are not working.</li>
</ul>

<h2>When the notice can be shorter or missing</h2>
<ul>
<li><b>Gross misconduct.</b> Acas says that if the employer believes the employee has done something serious enough to justify dismissal for gross misconduct, the employee is not entitled to the legal minimum notice or any payment for it.</li>
<li><b>By agreement.</b> Acas says an employer and employee can agree to reduce the notice if it works for both of them, for example so the employee can start a new job sooner. It should be put in writing, such as in an email.</li>
<li><b>Leaving early.</b> An employee can ask to leave before their notice ends. Acas says the employer then only has to pay for the time worked.</li>
<li><b>Being made redundant?</b> Leaving early works differently. See our page on <a href="../redundancy-rights/#notice">redundancy rights</a>.</li>
<li><b>Dismissed sooner than the notice you were owed?</b> Acas says an employee could make a breach of contract claim to an employment tribunal. There is a time limit, which our <a href="../employment-tribunal-time-limit-calculator/">time limit calculator</a> works out.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>Work out the legal minimum, then read the contract. Give whichever is longer.</li>
<li>Check for a step coming up. A person a few days short of a full year in the job is a few days short of an extra week.</li>
<li>If you give notice by letter, remember it starts once the employee has had a reasonable time to read it.</li>
<li>GOV.UK says that in a redundancy you must give notice and agree a leaving date once the consultations are finished.</li>
<li><b>The last day matters more than usual this winter.</b> The day the job ends decides whether the 2-year or the 6-month rule on unfair dismissal applies. See <a href="../employers-unfair-dismissal-2027/">what to do before 1 January 2027</a>.</li>
</ul>

<h2>Who this covers</h2>
<ul>
<li>Acas says these rules are for people with the legal status of <b>employee</b>.</li>
<li>Someone is not likely to be an employee if they are an agency worker, a casual worker or on a zero-hours contract.</li>
<li>If you are not sure which you are, ask Acas.</li>
</ul>

<h2>What the official pages do not say</h2>
<ul>
<li><b>Notice from an employer in the first month of a job.</b> The pages only say the legal minimum applies after at least a month. Check the contract.</li>
<li><b>Which day the time in the job is counted to.</b> The calculator counts to the day notice is given.</li>
<li><b>How a week of notice is counted to the day.</b> The calculator's last day is our own count, and it says so.</li>
<li><b>Which countries the pages cover.</b> They mention courts in England, Wales and Scotland, and do not mention Northern Ireland. If you work in Northern Ireland, do not rely on this page.</li>
<li><b>Any change to notice periods in 2026 or 2027.</b> None of the 8 official pages we read on {CHECKED} mentions one.</li>
</ul>
"""
faq5 = [
    ("How much notice does my employer have to give me?",
     "Acas says the legal minimum is 1 week if you have worked there for 1 month to 2 years, 1 week for each full year if you have worked there for 2 to 12 years, and 12 weeks if you have worked there for 12 years or more. Your contract may give you more, and your employer cannot give you less than the legal minimum."),
    ("What is the statutory notice period after 5 years?",
     "5 weeks. Acas says statutory notice is 1 week for each full year worked, for an employee with 2 to 12 years in the job. Part years do not count: its own example is 4 years and 9 months, which gives 4 weeks."),
    ("What is the most notice the law requires?",
     "12 weeks. Acas says statutory notice is 12 weeks for an employee who has worked for their employer for 12 years or more. A contract can ask for more."),
    ("How much notice do I have to give when I resign?",
     "Acas says an employee who has worked for at least 1 month must give a minimum of 1 week. If you have worked for less than 1 month and your written statement does not say a notice period, you do not have to give any. Your contract may ask for more than the legal minimum."),
    ("When does a notice period start?",
     "Acas says that if the contract does not say, it starts the day after the employee says they are resigning, or the day after the employer tells the employee in person. Notice given in writing starts when the employee has had a reasonable amount of time to read it."),
    ("Do I get full pay during my notice period?",
     "Acas says an employee must be paid as normal for any time they work during their notice. If they are off work, for example off sick, it depends on the type of notice: they will not be entitled to full normal pay if their contractual notice is longer than the statutory notice by one week or more."),
    ("Can I be dismissed without notice?",
     "Acas says that if an employer believes an employee has done something serious enough to justify dismissal for gross misconduct, the employee is not entitled to the statutory notice period or any payment for it. An employer and employee can also agree to reduce the notice, which should be put in writing."),
]
guide("notice-period-calculator/",
      "Notice period calculator UK: statutory notice by years worked",
      "Free UK notice period calculator. Enter your start date to see the legal minimum notice an employer must give (1 to 12 weeks), the notice when you resign, and the last day of the job.",
      g5, faq5,
      ["acas_notice_dismissal", "acas_notice_resign", "acas_notice_starts", "acas_notice_not_work", "acas_notice_pay", "govuk_redundancy_notice", "govuk_staff_notice", "govuk_resign_notice"],
      NOTICE_JS)

# ---------- Redundancy pay calculator ----------
REDUNDANCY_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var CAP=__CAP__,MAXY=__MAXY__,MAXPAY=__MAXPAY__;
function gbp(n){var r=Math.round(n*100)/100;return '£'+r.toLocaleString('en-GB',{minimumFractionDigits:(r%1?2:0),maximumFractionDigits:2});}
function yrs(n){return n===1?'1 full year':n+' full years';}
function wks(n){return n===1?'1 week':n+' weeks';}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('rout').innerHTML=h+'</div>';$('rout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
var GOVCALC='<a href="https://www.gov.uk/calculate-your-redundancy-pay" rel="noopener">GOV.UK calculator</a>';
$('rgo').addEventListener('click',function(){
  var when=$('rwhen').value,age=parseFloat($('rage').value),years=parseFloat($('ryears').value),pay=parseFloat($('rpay').value);
  if(when==='ni'){box('warn','The amounts may be different in Northern Ireland',['GOV.UK says statutory redundancy pay rates may be different in Northern Ireland, and points to <a href="https://www.nidirect.gov.uk/articles/redundancy-pay" rel="noopener">nidirect</a> for the rules there.']);return;}
  if(when==='before'){box('warn','The amounts were lower before 6 April 2026',['GOV.UK says that if you were made redundant before 6 April 2026, the weekly pay limit and the most you can get will be lower.','The official pages we read do not give the older figures, so this calculator does not guess them. Use the '+GOVCALC+', which asks for the date.','You have 6 months from the date your job ends to apply for statutory redundancy pay, GOV.UK says. Check the date in our <a href="../employment-tribunal-time-limit-calculator/">time limit calculator</a>.']);return;}
  if(isNaN(age)||age<15||age>100){box('warn','Please enter your age on the day the job ends, in whole years.');return;}
  if(isNaN(years)||years<0){box('warn','Please enter how many full years you have worked for this employer.');return;}
  age=Math.floor(age);years=Math.floor(years);
  if(age-years<13){box('warn','Please check the age and the years worked. Together they say the job began before the age of 13.');return;}
  if(years<2){box('warn','No statutory redundancy pay yet: it needs 2 full years',['GOV.UK says you are normally entitled to statutory redundancy pay if you are an employee and have been working for your current employer for <b>2 years or more</b>.','<b>Close to 2 years?</b> Acas says the years are usually counted to the day the notice period ends, and when you are paid in place of notice the legal minimum notice is added on. Our <a href="../notice-period-calculator/">notice period calculator</a> shows that notice.','<b>Check your contract.</b> GOV.UK tells employers they can give extra redundancy pay, or ask for less than 2 years in the job. Your contract or staff handbook will say.','You may still be owed notice. Our <a href="../notice-period-calculator/">notice period calculator</a> shows the legal minimum.']);return;}
  if(isNaN(pay)||pay<=0){box('warn','Please enter your weekly pay before tax.');return;}
  var n=Math.min(years,MAXY),a=0,b=0,c=0,i;
  for(i=1;i<=n;i++){var at=age-i;if(at>=41)a++;else if(at>=22)b++;else c++;}
  var used=Math.min(pay,CAP),weeks=1.5*a+b+0.5*c,total=Math.min(weeks*used,MAXPAY),items=[];
  if(a)items.push('<b>'+gbp(1.5*used)+' × '+a+' = '+gbp(1.5*used*a)+'</b> (1 and a half weeks of pay for the '+yrs(a)+' you were 41 or older).');
  if(b)items.push('<b>'+gbp(used)+' × '+b+' = '+gbp(used*b)+'</b> (1 week of pay for the '+yrs(b)+' you were 22 or older, but under 41).');
  if(c)items.push('<b>'+gbp(0.5*used)+' × '+c+' = '+gbp(0.5*used*c)+'</b> (half a week of pay for the '+yrs(c)+' you were under 22).');
  items.push('That is <b>'+wks(weeks)+' of pay</b> in all, at '+gbp(used)+' a week.');
  if(pay>CAP)items.push('<b>Your weekly pay is over the limit.</b> The law only counts the first '+gbp(CAP)+' of a week of pay, so we used that and not '+gbp(pay)+'.');
  if(years>MAXY)items.push('<b>Only the last '+MAXY+' years count.</b> You have worked there for '+years+' years. Acas says statutory redundancy pay is capped at the last '+MAXY+' years.');
  items.push('<b>How we counted:</b> back from your age on the day the job ends, one full year at a time, the way the Acas worked example does. A year counts at a higher rate only if you were that age for the whole of it.');
  items.push('<b>Part years do not count,</b> but notice can tip you into another full year. Acas says the years are usually counted to the day the notice period ends. See <a href="#which-day">which day the years are counted to</a>.');
  items.push('<b>Tax:</b> Acas says up to £30,000 of redundancy pay is tax free.');
  items.push('<b>This is the legal minimum.</b> Your contract may give more. Your employer must tell you in writing how your redundancy pay was worked out.');
  items.push('Check the figure with the '+GOVCALC+' before you rely on it.');
  box('', 'Statutory redundancy pay: '+gbp(total), items);
});
})();
"""
REDUNDANCY_JS = (REDUNDANCY_JS.replace("__CAP__", str(RP["weekly_pay_limit_gbp"]))
                 .replace("__MAXY__", str(RP["most_years_counted"]))
                 .replace("__MAXPAY__", str(RP["most_you_can_get_gbp"])))
RP_CAP = f'£{RP["weekly_pay_limit_gbp"]:,}'
RP_MAX = f'£{RP["most_you_can_get_gbp"]:,}'
RP_NOT = "\n".join(f"<li>{x}</li>" for x in RP["official_pages_do_not_say"])

g6 = f"""
<h1>Redundancy pay calculator: how much statutory redundancy pay?</h1>
<p class="lead">Enter your age, the full years you have worked for your employer and your weekly pay before tax. See the legal minimum redundancy pay and how it is worked out, line by line. Free, in plain English, for employees and small employers. Figures for people made redundant on or after 6 April 2026.</p>
<dl class="facts">
<div><dt>Each full year aged under 22</dt><dd>Half a week of pay</dd></div>
<div><dt>Each full year aged 22 to 40</dt><dd>1 week of pay</dd></div>
<div><dt>Each full year aged 41 or older</dt><dd>1 and a half weeks of pay</dd></div>
<div><dt>The most the law counts</dt><dd>20 years and {RP_CAP} a week, so {RP_MAX}</dd></div>
</dl>

<div class="card" id="redundancy-tool">
<h2 style="margin-top:0">Work out the redundancy pay</h2>
<label for="rwhen">When were you made redundant, and where?</label>
<select id="rwhen">
<option value="now">On or after 6 April 2026, in England, Scotland or Wales</option>
<option value="before">Before 6 April 2026</option>
<option value="ni">The job is in Northern Ireland</option>
</select>
<label for="rage">Age on the day the job ends<span class="hint">In whole years. The job usually ends on the last day of the notice period.</span></label>
<input type="number" id="rage" min="15" max="100" step="1" inputmode="numeric" placeholder="e.g. 45">
<label for="ryears">Full years worked for this employer<span class="hint">Part years do not count. 4 years and 9 months is 4.</span></label>
<input type="number" id="ryears" min="0" max="60" step="1" inputmode="numeric" placeholder="e.g. 6">
<label for="rpay">Weekly pay before tax, in pounds<span class="hint">If your pay changes from week to week, use the average over the 12 weeks before you got your redundancy notice.</span></label>
<input type="number" id="rpay" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 480">
<button id="rgo" type="button">Show the redundancy pay</button>
<div id="rout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>Who gets statutory redundancy pay</h2>
<ul>
<li>GOV.UK says you will normally be entitled to statutory redundancy pay if you are an <b>employee</b> and have been working for your current employer for <b>2 years or more</b>.</li>
<li>Acas lists three things that must all apply: you are selected for redundancy, you have continuously worked for your employer for 2 years or more, and you have the legal status of employee.</li>
<li>Acas says someone is not likely to be an employee if they are an agency worker, a casual worker or on a zero-hours contract.</li>
<li>"Statutory" means the legal minimum. Your contract can give more, never less.</li>
</ul>

<h2>How it is worked out</h2>
<ul>
<li><b>Half a week of pay</b> for each full year you were under 22.</li>
<li><b>1 week of pay</b> for each full year you were 22 or older, but under 41.</li>
<li><b>1 and a half weeks of pay</b> for each full year you were 41 or older.</li>
<li><b>At most 20 years count.</b> GOV.UK says length of service is capped at 20 years. Acas says it is the last 20 years that are used.</li>
<li><b>At most {RP_CAP} a week counts.</b> For someone made redundant on or after 6 April 2026, GOV.UK says weekly pay is capped at {RP_CAP}, even if you earn more.</li>
<li><b>The most anyone can get is {RP_MAX}.</b> That is 20 years at 1 and a half weeks of {RP_CAP}.</li>
<li>GOV.UK says the amounts are lower for someone made redundant before 6 April 2026. Acas says the weekly limit can change each year.</li>
<li><b>Acas's example:</b> a 45-year-old with 22 years in the job and £300 a week before tax. 1 and a half weeks of pay for the 4 full years aged 41 or over is £1,800. 1 week of pay for 16 years aged 22 to 41 is £4,800. Nothing for the first 2 years, because only the last 20 count. The total is £6,600. The calculator above gives the same answer.</li>
</ul>

<h2>What counts as a week of pay</h2>
<ul>
<li>Acas says redundancy pay is based on your <b>normal weekly pay before tax</b>.</li>
<li><b>If your pay varies,</b> GOV.UK says your weekly pay is the average you earned per week over the 12 weeks before the day you got your redundancy notice.</li>
<li>Acas tells employers that a week not fully worked, for example because of holiday or sickness, is swapped for an earlier week.</li>
<li>Weekly pay should include "guaranteed overtime" agreed in your contract, and any contractual bonuses or commission you are entitled to, Acas says.</li>
<li><b>On maternity or other family leave?</b> Acas tells employers to use the employee's normal contractual weekly pay before tax.</li>
</ul>

<h2 id="which-day">Which day the years are counted to</h2>
<ul>
<li>GOV.UK tells employers that the years are counted back from the date of dismissal.</li>
<li>Acas calls this the "relevant date" and says it is usually the day the employee's notice period ends.</li>
<li><b>Paid in place of notice?</b> Acas says the relevant date is then the day the job would have ended if the employee had worked the whole of the legal minimum notice.</li>
<li><b>Acas's example:</b> an employee with 8 years and 11 months in the job is owed 8 weeks of legal minimum notice. Adding those 8 weeks gives 9 years and 1 month, so they must get redundancy pay for 9 years, not 8.</li>
<li>So if you are a few weeks short of another full year, or of the 2 years you need, work out your notice first. Our <a href="../notice-period-calculator/">notice period calculator</a> shows the legal minimum.</li>
</ul>

<h2>When you might not get it</h2>
<ul>
<li><b>Your employer offers to keep you on.</b></li>
<li><b>You turn down suitable other work.</b> GOV.UK says you are not entitled if your employer offers you suitable alternative work which you refuse without good reason.</li>
<li><b>Misconduct.</b> GOV.UK says being dismissed for misconduct does not count as redundancy, so you would not get statutory redundancy pay.</li>
<li><b>Early retirement.</b> GOV.UK tells employers that those who opted for early retirement do not qualify.</li>
<li><b>Some jobs are left out.</b> GOV.UK lists former registered dock workers and share fishermen, crown servants, members of the armed forces or police services, apprentices who are not employees at the end of their training, and a domestic servant who is a member of the employer's immediate family.</li>
</ul>

<h2>When it is paid, and what you get in writing</h2>
<ul>
<li>Acas says your employer should tell you the date you will get your redundancy pay. It should be paid when your employment ends or on your final pay date.</li>
<li>You and your employer can agree a different date, which should be put in writing.</li>
<li><b>Your employer must tell you in writing how your redundancy pay has been worked out.</b></li>
<li><b>Tax:</b> Acas says up to £30,000 of redundancy pay is tax free.</li>
<li><b>Your contract may give more.</b> Acas says an employer might top up the legal minimum. This is called enhanced or contractual redundancy pay.</li>
</ul>

<h2>If your employer does not pay</h2>
<ul>
<li>Acas says to write to your employer as soon as you can, ask them to pay and give a date.</li>
<li>If that does not work, you can make a claim to an employment tribunal.</li>
<li><b>There is a time limit.</b> GOV.UK says you have 6 months from the date your job ends to apply for statutory redundancy pay. Acas puts it as 6 months minus 1 day.</li>
<li>For redundancy pay that comes from your contract and not from the law, Acas says you might only have 3 months minus 1 day.</li>
<li>Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> works out the last day.</li>
<li><b>If your employer is insolvent,</b> Acas says you can apply for redundancy pay from the government's Redundancy Payments Service.</li>
</ul>

<h2>Laid off or on short hours</h2>
<ul>
<li>GOV.UK says you can claim statutory redundancy pay if you are eligible and have been temporarily laid off, without pay or on less than half a week of pay, for more than 4 weeks in a row, or for more than 6 weeks that are not in a row in a 13 week period.</li>
<li>There is a deadline of 4 weeks from your last non-working day in that 4 or 6 week period. <a href="{SRC["govuk_redundancy_pay"]}" rel="noopener">GOV.UK sets out the steps</a>.</li>
</ul>

<p>Redundancy pay is one right among several. See our page on <a href="../redundancy-rights/">consultation, fair selection, another job and time off to look for work</a>.</p>

<h2>For employers</h2>
<ul>
<li>Acas says you must pay at least the legal minimum to employees who have continuously worked for you for 2 years or more.</li>
<li>GOV.UK says you must make the payment when you dismiss the employee, or soon after.</li>
<li>You must share in writing with employees how you worked out their redundancy pay.</li>
<li>You can give extra redundancy pay if you want to, or ask for less than 2 years in the job, GOV.UK says.</li>
<li><b>If the business cannot afford the payments,</b> Acas says you can ask the Redundancy Payments Service for financial help. GOV.UK says any debt would have to be repaid as soon as possible.</li>
<li>If you do not pay, or the employee disagrees with the amount, GOV.UK says they have 6 months from the date their employment ended to claim at an employment tribunal.</li>
<li>GOV.UK has <a href="https://www.gov.uk/calculate-employee-redundancy-pay" rel="noopener">its own calculator for employers</a>.</li>
</ul>

<h2>Northern Ireland</h2>
<p>GOV.UK says statutory redundancy pay rates may be different in Northern Ireland, and points to <a href="https://www.nidirect.gov.uk/articles/redundancy-pay" rel="noopener">nidirect</a>. If you work in Northern Ireland, do not rely on the figures on this page.</p>

<h2>What the official pages do not say</h2>
<ul>
{RP_NOT}
</ul>
"""
faq6 = [
    ("How much is statutory redundancy pay?",
     f"GOV.UK says it is half a week's pay for each full year you were under 22, one week's pay for each full year you were 22 or older but under 41, and one and a half weeks' pay for each full year you were 41 or older. Length of service is capped at 20 years. For someone made redundant on or after 6 April 2026, weekly pay is capped at {RP_CAP} and the most you can get is {RP_MAX}."),
    ("How long do I have to work somewhere to get redundancy pay?",
     "GOV.UK says you will normally be entitled to statutory redundancy pay if you are an employee and have been working for your current employer for 2 years or more. An employer can choose to ask for less than 2 years."),
    ("What is the maximum statutory redundancy pay in 2026?",
     f"{RP_MAX}, for someone made redundant on or after 6 April 2026. GOV.UK says weekly pay is capped at {RP_CAP} and length of service is capped at 20 years. Acas says the weekly limit can change each year."),
    ("Is redundancy pay taxed?",
     "Acas says up to £30,000 of redundancy pay is tax free."),
    ("Is redundancy pay based on pay before tax or after tax?",
     "Before tax. Acas says redundancy pay is based on normal weekly pay before tax, which is called gross weekly pay. If pay varies, GOV.UK says it is the average earned per week over the 12 weeks before the day the redundancy notice was given."),
    ("Can I lose my redundancy pay if I turn down another job?",
     "GOV.UK says you are not entitled to statutory redundancy pay if your employer offers you suitable alternative work which you refuse without good reason."),
    ("How long do I have to claim redundancy pay my employer has not paid?",
     "GOV.UK says you have 6 months from the date your job ends to apply for statutory redundancy pay. Acas puts the time limit for a tribunal claim at 6 months minus 1 day, starting from the date the job ends."),
]
guide("redundancy-pay-calculator/",
      "Redundancy pay calculator UK 2026: statutory redundancy pay",
      f"Free UK redundancy pay calculator. Enter your age, years worked and weekly pay to see your statutory redundancy pay, with the {RP_CAP} weekly limit and {RP_MAX} maximum from 6 April 2026.",
      g6, faq6,
      ["govuk_redundancy_pay", "govuk_staff_redundancy_pay", "acas_redundancy_pay", "acas_work_out_redundancy_pay"],
      REDUNDANCY_JS)

# ---------- Statutory sick pay calculator ----------
# Every rule is on an official page listed in facts.json under "sick_pay" (read on CHECKED).
#  - The weekly rate is the flat rate or 80% of average weekly earnings, whichever is lower (GOV.UK and Acas).
#  - Monthly pay is turned into a weekly figure the way GOV.UK tells employers to: times 12, divided by 52.
#  - The daily rate is the weekly rate divided by the days normally worked in the week, rounded to the nearest
#    penny as in GOV.UK's four worked examples, which the tool matches. Whole weeks are paid at the weekly rate.
#  - Nothing is counted beyond 28 weeks. For time off that started before 6 April 2026 the tool gives no figure.
SICK_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var RATE=__RATE__,PCT=__PCT__,MAXW=__MAXW__;
function r2(n){return Math.round((n+1e-9)*100)/100;}
function gbp(n){return '£'+r2(n).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function days(n){return n===1?'1 day':n+' days';}
function wks(n){return n===1?'1 full week':n+' full weeks';}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('sout').innerHTML=h+'</div>';$('sout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function hint(){
  var m=$('sfreq').value==='month';
  $('spayhint').textContent=m?'Add up your last 2 monthly payslips before you went off sick and divide by 2.':'Add up your last 8 weekly payslips before you went off sick and divide by 8.';
  $('spay').placeholder=m?'e.g. 1300':'e.g. 300';
}
$('sfreq').addEventListener('change',hint);hint();
var OLD='<a href="__OLDURL__" rel="noopener">GOV.UK page on time off that started before 6 April 2026</a>';
$('sgo').addEventListener('click',function(){
  var when=$('swhen').value,month=$('sfreq').value==='month',pay=parseFloat($('spay').value),qd=parseFloat($('sdays').value),sick=parseFloat($('ssick').value);
  if(when==='before'){box('warn','The rules were different before 6 April 2026',['Sick pay from the first full day, with no lowest amount of pay needed, began on 6 April 2026. Before that there was a 3-day waiting period and a Lower Earnings Limit, business.gov.uk says.','<b>Still off sick on 6 April 2026?</b> GOV.UK says someone already getting statutory sick pay before that day should be paid the new rate from 6 April 2026. There are extra rules that depend on the day the time off began.','This calculator gives no figure for time off that began before 6 April 2026. Read the '+OLD+', or ask your employer how they worked it out.']);return;}
  if(isNaN(pay)||pay<=0){box('warn','Please enter your average pay before tax.');return;}
  if(isNaN(qd)||qd<1||qd>7||qd%1){box('warn','Please enter how many days you normally work each week, from 1 to 7.');return;}
  if(isNaN(sick)||sick<1||sick%1){box('warn','Please enter how many full working days you were off sick, as a whole number.');return;}
  var awe=month?pay*12/52:pay,eighty=awe*PCT/100,flat=r2(eighty)>=RATE,weekly=flat?RATE:eighty;
  var daily=r2(weekly/qd),most=MAXW*qd,used=Math.min(sick,most),full=Math.floor(used/qd),rest=used%qd;
  var total=r2(weekly*full+daily*rest),items=[];
  if(month)items.push('<b>Your pay as a weekly figure: '+gbp(awe)+'.</b> That is '+gbp(pay)+' a month × 12 ÷ 52, the way GOV.UK tells employers to do it.');
  if(flat)items.push('<b>Your weekly rate is '+gbp(RATE)+'.</b> 80% of your average weekly pay is '+gbp(eighty)+', which is more than the flat rate of '+gbp(RATE)+', and the law pays whichever is lower.');
  else items.push('<b>Your weekly rate is '+gbp(eighty)+'.</b> That is 80% of your average weekly pay of '+gbp(awe)+'. It is lower than the flat rate of '+gbp(RATE)+', and the law pays whichever is lower.');
  items.push('<b>Your daily rate is '+gbp(daily)+'.</b> That is '+gbp(weekly)+' ÷ the '+days(qd)+' you normally work each week.');
  if(full&&rest)items.push('<b>'+wks(full)+' at '+gbp(weekly)+' is '+gbp(weekly*full)+', plus '+days(rest)+' at '+gbp(daily)+' is '+gbp(daily*rest)+'.</b>');
  else if(full)items.push('<b>'+wks(full)+' at '+gbp(weekly)+' a week is '+gbp(total)+'.</b>');
  else items.push('<b>'+gbp(daily)+' × '+days(rest)+' off sick = '+gbp(total)+'.</b>');
  if(sick>most)items.push('<b>Only '+MAXW+' weeks are paid.</b> You entered '+days(sick)+', which is more than '+MAXW+' weeks of your working days. GOV.UK says statutory sick pay is paid for up to '+MAXW+' weeks.');
  if(!flat)items.push('<b>There is no lowest amount you need to earn.</b> business.gov.uk says the Lower Earnings Limit was removed on 6 April 2026.');
  items.push('<b>Paid from the first full day.</b> Only full days you would normally have worked count. GOV.UK tells employers a day does not count if you worked for a minute or more before going home sick.');
  items.push('<b>Off for more than 7 days in a row,</b> counting days you do not work? GOV.UK says you must give your employer a fit note.');
  items.push('<b>Tax and National Insurance</b> will be deducted, GOV.UK says. It is paid the same way as your normal wages.');
  items.push('<b>This is the legal minimum.</b> Your contract may give more. Check it for a company sick pay scheme.');
  items.push('<b>Your payslip may differ by a few pence,</b> because of how the pennies are rounded. If it is very different, ask your employer how they worked it out.');
  box('','Statutory sick pay: '+gbp(total)+'<br><span style="font-size:17px;font-weight:600">for '+days(used)+' off sick</span>',items);
});
})();
"""
SP = facts["sick_pay"]
SP_RATE = f'£{SP["weekly_flat_rate_gbp"]:,.2f}'
SP_WEEKS = SP["most_weeks"]
SICK_JS = (SICK_JS.replace("__RATE__", str(SP["weekly_flat_rate_gbp"]))
           .replace("__PCT__", str(SP["percent_of_average_weekly_earnings"]))
           .replace("__MAXW__", str(SP_WEEKS))
           .replace("__OLDURL__", SRC["govuk_ssp_transition"]))
SP_NOT = "\n".join(f"<li>{x}</li>" for x in SP["official_pages_do_not_say"])

g7 = f"""
<h1>Statutory sick pay calculator: how much SSP will I get?</h1>
<p class="lead">Enter your pay, the days you normally work and the days you were off sick. See the legal minimum sick pay and how it is worked out, line by line. Free, in plain English, for employees and small employers. Uses the rules that began on 6 April 2026.</p>
<dl class="facts">
<div><dt>How much a week</dt><dd>{SP_RATE}, or 80% of your average weekly pay if that is lower</dd></div>
<div><dt>Paid from</dt><dd>The first full day off sick</dd></div>
<div><dt>Paid for</dt><dd>Up to {SP_WEEKS} weeks</dd></div>
<div><dt>Lowest pay you need to earn</dt><dd>None since 6 April 2026</dd></div>
</dl>

<div class="card" id="sick-pay-tool">
<h2 style="margin-top:0">Work out the sick pay</h2>
<label for="swhen">When did the time off sick begin?</label>
<select id="swhen">
<option value="now">On or after 6 April 2026</option>
<option value="before">Before 6 April 2026</option>
</select>
<label for="sfreq">How are you paid?</label>
<select id="sfreq">
<option value="week">Every week</option>
<option value="month">Every month</option>
</select>
<label for="spay">Average pay before tax, in pounds<span class="hint" id="spayhint">Add up your last 8 weekly payslips before you went off sick and divide by 8.</span></label>
<input type="number" id="spay" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 300">
<label for="sdays">Days you normally work each week<span class="hint">From 1 to 7. These are the days sick pay can be paid for.</span></label>
<input type="number" id="sdays" min="1" max="7" step="1" inputmode="numeric" placeholder="e.g. 5">
<label for="ssick">Full working days off sick<span class="hint">Count only days you would normally have worked. Leave out weekends and other days off.</span></label>
<input type="number" id="ssick" min="1" step="1" inputmode="numeric" placeholder="e.g. 3">
<button id="sgo" type="button">Show the sick pay</button>
<div id="sout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>What changed on 6 April 2026</h2>
<ul>
<li><b>Paid from the first day.</b> business.gov.uk says statutory sick pay is payable from the first full day of sickness absence, and that the 3-day waiting period has been removed.</li>
<li><b>No lowest amount of pay.</b> It says the Lower Earnings Limit has been removed. Acas says workers no longer need to earn a minimum amount to be eligible.</li>
<li><b>A new way to work it out.</b> It is now 80% of average weekly earnings or the flat weekly rate, whichever is lower.</li>
<li>Many older web pages still describe the old rules. If a page talks about "waiting days" or a lowest amount of weekly pay, it may be out of date.</li>
</ul>

<h2>How much it is</h2>
<ul>
<li>GOV.UK says that if you are eligible you can get <b>{SP_RATE} a week</b>, or <b>80% of your normal weekly earnings</b>, whichever is lower.</li>
<li>GOV.UK gives {SP_RATE} as the rate from 6 April 2026 to 5 April 2027.</li>
<li>So if 80% of your average weekly pay is more than {SP_RATE}, you get {SP_RATE} a week. If it is less, you get the 80%.</li>
<li>It is paid for up to <b>{SP_WEEKS} weeks</b>.</li>
<li>It is the legal minimum. GOV.UK says you cannot get less than the statutory amount, and you can get more if your company has a sick pay scheme.</li>
</ul>

<h2>How a part week is worked out</h2>
<ul>
<li>GOV.UK tells employers: divide the weekly rate by the number of "qualifying days" in that week, then multiply by the number of qualifying days the employee is sick.</li>
<li><b>Qualifying days</b> are the days you normally work. Acas says that if you do not have a regular pattern of work, your employer should agree with you which days count.</li>
<li><b>GOV.UK's first example:</b> average weekly earnings of £185, so the rate is {SP_RATE}. With 5 working days a week the daily rate is £24.65. Off sick for 3 of them: £73.95.</li>
<li><b>The same person with 6 working days a week:</b> the daily rate is £20.54. Off sick for 4 of them: £82.16.</li>
<li><b>GOV.UK's lower pay example:</b> average weekly earnings of £145. 80% is £116, which is lower than {SP_RATE}, so £116 is the weekly rate. With 4 working days a week the daily rate is £29. Off sick for 2 of them: £58.</li>
<li><b>The same person with 5 working days a week:</b> the daily rate is £23.20. Off sick for 3 of them: £69.60.</li>
<li>The calculator above gives the same four answers.</li>
</ul>

<h2>How average weekly pay is worked out</h2>
<ul>
<li>GOV.UK says your employer will use your average weekly earnings over an 8-week period.</li>
<li>That period ends on the last normal payday before your first complete day off sick, GOV.UK tells employers.</li>
<li><b>Paid weekly:</b> add up the 8 weeks of pay and divide by 8.</li>
<li><b>Paid monthly:</b> add up the 2 months of pay and divide by 2, multiply by 12, then divide by 52.</li>
<li>It must include all earnings on which Class 1 National Insurance is due, or would be due if the earnings were high enough.</li>
<li><b>New in the job?</b> GOV.UK says you still qualify if you started recently and have not yet had 8 weeks of pay. Your employer uses the pay you have had so far, or your contract pay if you have not been paid yet.</li>
</ul>

<h2>Who gets it</h2>
<ul>
<li>GOV.UK says that to qualify you must be classed as an <b>employee</b>, have <b>done some work</b> for your employer, and have been ill for <b>at least one full working day</b>.</li>
<li>Acas says you must be classed as employed for tax purposes. That includes anyone who has their tax paid automatically through PAYE, for example employees and agency workers.</li>
<li>Acas says workers who pay their own tax through self assessment are not eligible.</li>
<li><b>Agency workers:</b> GOV.UK says they may be entitled.</li>
<li><b>More than one job?</b> GOV.UK says you may get statutory sick pay from each employer.</li>
<li><b>In your first weeks or on probation?</b> There is no minimum time in the job on the pages we read, only that you have done some work for your employer.</li>
</ul>

<h2>Which days are paid</h2>
<ul>
<li>GOV.UK says you will be paid for all the full days you are off sick that you normally would have worked.</li>
<li>It is paid from the first full working day you are off.</li>
<li><b>Went home sick part-way through a day?</b> GOV.UK tells employers a day cannot count as a sick day if the employee worked for a minute or more before going home.</li>
<li>Days you would not have worked anyway, such as a weekend for someone who works Monday to Friday, are not paid.</li>
<li><b>Acas's example:</b> someone who works Monday to Friday is sick before work on Thursday and returns on Tuesday. The employer must pay statutory sick pay for Thursday, Friday and Monday.</li>
</ul>

<h2>Telling your employer and fit notes</h2>
<ul>
<li>GOV.UK says you must usually tell your employer you are unable to work before the deadline they set, or within 7 days if they have not set one.</li>
<li>You could lose some of your sick pay if you do not tell them in time.</li>
<li><b>Fit note:</b> GOV.UK says you must give your employer a fit note if you are off work for more than 7 days in a row, including non-working days. It can be printed or digital.</li>
<li>If your employer agrees, you can give another appropriate form of evidence instead.</li>
<li>Acas says an employer should be understanding if there is a delay getting a fit note.</li>
<li>For more on fit notes, going back to work and holiday while off sick, see our page on <a href="../sick-leave-and-fit-notes/">sick leave and fit notes</a>.</li>
</ul>

<h2>How long it lasts, and being off more than once</h2>
<ul>
<li>It is paid for up to {SP_WEEKS} weeks.</li>
<li><b>Linked periods:</b> GOV.UK says periods off sick may count as "linked" if each lasts at least one full working day and they are 8 weeks or less apart.</li>
<li>GOV.UK tells employers to link them and treat them as one period of sickness, and says the rate stays the same during a linked period, even if earnings change.</li>
<li>You are no longer eligible if you have a continuous series of linked periods that lasts more than 3 years.</li>
</ul>

<h2>Who does not get it</h2>
<p>GOV.UK tells employers that an employee does not qualify if they:</p>
<ul>
<li>have received the maximum amount of statutory sick pay ({SP_WEEKS} weeks in total)</li>
<li>are getting Statutory Maternity Pay or Maternity Allowance (our <a href="../maternity-pay-calculator/">maternity pay calculator</a> shows how much that is)</li>
<li>are off work for a pregnancy-related illness in the 4 weeks before the week their baby is due</li>
<li>were in custody or on strike on the first day of sickness, including any linked periods</li>
<li>are working outside the EU and the employer is not liable for their National Insurance contributions</li>
<li>received Employment and Support Allowance within 12 weeks of starting or returning to work for the employer</li>
</ul>

<h2>If your employer says no, or the sick pay ends</h2>
<ul>
<li>GOV.UK says that if you do not qualify, your employer must send you <b>form SSP1</b> within 7 days of your first day off sick.</li>
<li>You may be able to apply for Universal Credit or Employment and Support Allowance, and can use form SSP1 to support your application.</li>
<li>If your sick pay is due to end before you are well, your employer must send the form on or before the beginning of the 23rd week.</li>
<li><b>Think the amount is wrong?</b> GOV.UK says to talk to your employer and, if you are still not happy, to contact the HMRC enquiry line, which <a href="{SRC["govuk_ssp_get"]}" rel="noopener">GOV.UK links to</a>. Acas says to contact HMRC's statutory payment dispute team.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>GOV.UK says you can offer more if you have a company sick pay scheme, but you cannot offer less. A company scheme must be included in the employment contract.</li>
<li>business.gov.uk says to review your sickness absence policies for any mention of waiting periods or earnings thresholds, check with your payroll provider, and tell managers and staff about the changes.</li>
<li>If an employee does not qualify, you must send them form SSP1 within 7 days of their first day off sick. If they think that is unfair, they can appeal to HMRC.</li>
<li>You can choose how you keep records of sickness absence. GOV.UK says HMRC may need to see them if there is a dispute over payment.</li>
<li>An employee's time off sick is not interrupted if they take annual leave during it, GOV.UK says. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows the legal minimum holiday.</li>
<li>GOV.UK has <a href="https://www.gov.uk/calculate-statutory-sick-pay" rel="noopener">its own calculator for employers</a>, and a <a href="{SRC["govuk_ssp_transition"]}" rel="noopener">page on time off that started before 6 April 2026</a>.</li>
</ul>

<h2>Where it applies</h2>
<p>business.gov.uk says the changes to statutory sick pay apply across the whole of the United Kingdom. GOV.UK says there are different sick pay rules for agricultural workers.</p>

<h2>What the official pages do not say</h2>
<ul>
{SP_NOT}
</ul>
"""
faq7 = [
    ("How much is statutory sick pay in 2026?",
     f"GOV.UK says that if you are eligible you can get {SP_RATE} a week or 80% of your normal weekly earnings, whichever is lower. It gives {SP_RATE} as the rate from 6 April 2026 to 5 April 2027. It is paid for up to {SP_WEEKS} weeks."),
    ("Is statutory sick pay paid from the first day off sick?",
     "Yes, since 6 April 2026. business.gov.uk says statutory sick pay is payable from the first full day of sickness absence and that the 3-day waiting period has been removed. GOV.UK tells employers a day does not count if the employee worked for a minute or more before going home sick."),
    ("Do I have to earn a minimum amount to get statutory sick pay?",
     "No. business.gov.uk says the Lower Earnings Limit was removed on 6 April 2026. If 80% of your average weekly earnings is lower than the flat weekly rate, you get the 80%."),
    ("How long is statutory sick pay paid for?",
     f"Up to {SP_WEEKS} weeks. GOV.UK says periods off sick that are 8 weeks or less apart may count as linked, and you are no longer eligible after a continuous series of linked periods that lasts more than 3 years."),
    ("How is statutory sick pay worked out for part of a week?",
     f"GOV.UK tells employers to divide the weekly rate by the number of qualifying days in that week, then multiply by the number of qualifying days the employee is sick. Qualifying days are the days the employee normally works. For example, {SP_RATE} divided by 5 working days is £24.65 a day, so 3 days off sick is £73.95."),
    ("Do I need a fit note to get statutory sick pay?",
     "GOV.UK says you must give your employer a fit note if you are off work for more than 7 days in a row, including non-working days. You must also usually tell your employer you are unable to work before the deadline they set, or within 7 days if they have not set one."),
    ("Is tax taken off statutory sick pay?",
     "GOV.UK says statutory sick pay is paid by your employer in the same way as your normal wages, and that tax and National Insurance will be deducted."),
    ("Can my employer pay less than statutory sick pay?",
     "No. GOV.UK says you cannot get less than the statutory amount. You can get more if your employer has a company sick pay scheme, so check your employment contract."),
]
guide("statutory-sick-pay-calculator/",
      "Statutory sick pay calculator UK 2026: how much SSP will I get?",
      f"Free UK statutory sick pay (SSP) calculator. Enter your pay and days off sick to see your SSP under the rules from 6 April 2026: {SP_RATE} a week or 80% of average weekly pay, from the first full day.",
      g7, faq7,
      ["govuk_ssp", "govuk_ssp_get", "govuk_ssp_eligibility", "govuk_employers_ssp", "govuk_employers_ssp_entitlement",
       "govuk_employers_ssp_eligibility", "govuk_ssp_manual", "govuk_ssp_transition", "acas_ssp", "bizgov_ssp"],
      SICK_JS)

# ---------- Guide 8: holiday entitlement calculator ----------
# How the calculator counts (every rule is on an official page, see "holiday" in facts.json):
#  - A full leave year: days worked each week x 5.6, limited to 28 days (GOV.UK and Acas). Not rounded.
#  - In hours: the answer in days x the average working day (hours a week / days a week), as in GOV.UK's 2019 guide.
#  - Started part-way through the leave year: a full year's leave x (months started / 12), rounded up to the next
#    half day. A month is counted from the day the job started, the reading GOV.UK's guide says is more likely right.
#  - Left part-way: a full year's leave x (calendar days in the job in that leave year / days in the leave year),
#    shown rounded up to one decimal place, as GOV.UK's worked examples are.
#  - Hours that change, or part-year work: 12.07% of the hours worked in the pay period, rounded to the nearest
#    hour (half an hour or more goes up), for leave years that began on or after 1 April 2024.
#  - The tool matches GOV.UK's examples (Andrew, Beckie, Irene, Pat, Charlie, Denise, Kirsty, Edward, Mary, Jill and
#    the 30-hour week) and Acas's (Jo and Jamie). It does not do shift patterns.
HOLIDAY_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var WEEKS=__WEEKS__,CAP=__CAP__,PCT=__PCT__;
function fx(n,d){return (Math.round((n+1e-9)*Math.pow(10,d))/Math.pow(10,d)).toLocaleString('en-GB',{maximumFractionDigits:d});}
function dy(n){return fx(n,2)+(Math.abs(n-1)<1e-9?' day':' days');}
function hr(n){return fx(n,1)+(Math.abs(n-1)<1e-9?' hour':' hours');}
function up(n,per){return Math.ceil(n*per-1e-7)/per;}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('hout').innerHTML=h+'</div>';$('hout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function show(){
  var k=$('hkind').value,p=$('hpart').value,reg=k==='week';
  $('hreg').style.display=reg?'':'none';
  $('hirr').style.display=reg?'none':'';
  $('hlybox').style.display=reg&&p!=='full'?'':'none';
  $('hstartbox').style.display=reg&&p!=='full'?'':'none';
  $('hendbox').style.display=reg&&p==='leave'?'':'none';
  $('hstarthint').textContent=p==='leave'?'Only if you started after the leave year began. Leave empty if not.':'';
}
$('hkind').addEventListener('change',show);$('hpart').addEventListener('change',show);show();
var MIN='<b>This is the legal minimum.</b> Your contract may give more. GOV.UK says an employer can choose to offer more leave than the legal minimum.';
var BANK='<b>Bank holidays can be part of it.</b> GOV.UK says bank or public holidays do not have to be given as paid leave, and an employer can choose to include them in your statutory leave. Check your contract.';
$('hgo').addEventListener('click',function(){
  if($('hkind').value!=='week'){
    var w=parseFloat($('hworked').value);
    if(isNaN(w)||w<=0||w>744){box('warn','Please enter the hours you worked in the pay period.');return;}
    var raw=w*PCT/100,got=Math.floor(raw+0.5+1e-9),it=[];
    it.push('<b>'+fx(w,2)+' hours × '+PCT+' ÷ 100 = '+fx(raw,3)+' hours.</b> GOV.UK says the holiday is '+PCT+'% of the hours worked in a pay period.');
    it.push('<b>Rounded to '+hr(got)+'.</b> GOV.UK says it must be rounded up to the nearest hour if it is 0.5 of an hour or more. Its guidance says less than 30 minutes can be rounded down.');
    if(got===0)it.push('<b>Rounded down to nothing?</b> GOV.UK\\'s guidance says that for someone paid weekly who works 4 hours a week or less, it may be appropriate for the employer to round up to the next half hour or hour instead.');
    it.push('<b>Do this for each pay period and add them up.</b> Acas says the holiday is built up on the last day of each pay period.');
    it.push('<b>The most you can build up in a year</b> on the legal minimum is 28 days, Acas says.');
    it.push('<b>This way of counting is for leave years that began on or after 1 April 2024,</b> and only for people whose hours change from one pay period to the next or who work only part of the year. A fixed pattern that repeats, such as 15 hours one week and 20 the next, does not count as hours that change, Acas and GOV.UK say.');
    it.push(MIN);
    box('','Holiday built up in this pay period: '+hr(got),it);return;
  }
  var d=parseFloat($('hdays').value),hw=parseFloat($('hhours').value),part=$('hpart').value;
  if(isNaN(d)||d<0.5||d>7||(d*2)%1){box('warn','Please enter the days you work each week, from half a day to 7. Half days are fine, for example 4.5.');return;}
  var hasH=$('hhours').value!=='';
  if(hasH&&(isNaN(hw)||hw<=0||hw>168)){box('warn','Please check the hours you work each week, or leave that box empty.');return;}
  var full=Math.min(CAP,d*WEEKS),capped=d*WEEKS>CAP+1e-9,avg=hasH?hw/d:0,items=[];
  var sum=capped?'<b>'+fx(d,1)+' days a week × '+WEEKS+' weeks is '+fx(d*WEEKS,1)+', but the law stops at '+CAP+' days.</b> GOV.UK says statutory paid holiday is limited to 28 days, so staff working 6 days a week are only entitled to 28 days.'
    :'<b>'+fx(d,1)+(d===1?' day':' days')+' a week × '+WEEKS+' weeks = '+dy(full)+' for a full leave year.</b>';
  function inHours(days){return '<b>In hours: '+hr(up(days*avg,10))+'.</b> That is '+dy(days)+' × your average working day of '+fx(avg,2)+' hours ('+fx(hw,2)+' ÷ '+fx(d,1)+'), the sum GOV.UK\\'s guide uses when the hours are not the same every day.';}
  if(part==='full'){
    items.push(sum);
    if(hasH)items.push(inHours(full));
    if(full%1)items.push('<b>Part days cannot be rounded down.</b> Acas says employers cannot round down part days. After the first year in a job they can choose to round them up, but they do not have to.');
    items.push(BANK);items.push(MIN);
    box('','Paid holiday for a full year: '+dy(full),items);return;
  }
  var L=parseDay($('hly').value),S=parseDay($('hstart').value),E=parseDay($('hend').value);
  if(!L){box('warn','Please enter the first day of your leave year. Your contract or staff handbook should say when it starts.');return;}
  var lyEnd=addDays(addMonths(L,12),-1),lyDays=Math.round((lyEnd-L)/86400000)+1;
  if(part==='start'){
    if(!S){box('warn','Please enter the day the job started.');return;}
    if(S<L||S>lyEnd){box('warn','The day the job started is not inside that leave year, which runs from '+nice(L)+' to '+nice(lyEnd)+'. Please check the two dates.');return;}
    var m=0;while(m<12&&addMonths(S,m)<=lyEnd)m++;
    var raw2=full*m/12,got2=up(raw2,2);
    items.push('<b>Your leave year ends on '+nice(lyEnd)+'.</b>');
    items.push(sum);
    items.push('<b>Months counted: '+m+' of 12.</b> We counted each month from the day you started, and a month that has begun counts as a whole one. That is how GOV.UK\\'s guide counts its examples.');
    items.push('<b>'+dy(full)+' × '+m+' ÷ 12 = '+fx(raw2,2)+', rounded up to '+dy(got2)+'.</b> GOV.UK\\'s guide rounds up to the next half day. Acas says that in the first year of a job employers must round part days up to the nearest half day.');
    if(hasH)items.push(inHours(got2));
    items.push('<b>You build it up month by month.</b> GOV.UK says that in the first year of a job a worker gets one-twelfth of their leave in each month. So you may not be able to take it all straight away.');
    items.push(BANK);items.push(MIN);
    box('','Paid holiday from your start date to the end of the leave year: '+dy(got2),items);return;
  }
  if(!E){box('warn','Please enter the last day of the job.');return;}
  var from=L;
  if(S){if(S>lyEnd){box('warn','The day the job started is after that leave year ends. Please check the dates.');return;}if(S>L)from=S;}
  if(E<from||E>lyEnd){box('warn','The last day of the job is not inside that leave year, which runs from '+nice(L)+' to '+nice(lyEnd)+'. Please check the dates.');return;}
  var n=Math.round((E-from)/86400000)+1,raw3=full*n/lyDays,got3=up(raw3,10);
  items.push(sum);
  items.push('<b>Days in the job in this leave year: '+n+' of '+lyDays+'.</b> From '+nice(from)+' to '+nice(E)+'. GOV.UK\\'s guide says this is counted in calendar days in the job, not days spent working.');
  items.push('<b>'+dy(full)+' × '+n+' ÷ '+lyDays+' = '+fx(raw3,2)+', shown as '+dy(got3)+'.</b> We round up to one decimal place, as GOV.UK\\'s worked examples do. Acas says employers cannot round down part days.');
  if(hasH)items.push(inHours(got3));
  items.push('<b>Take off the holiday you have already taken</b> in this leave year. GOV.UK says employers must pay for statutory leave that has not been taken when someone leaves, even if they are dismissed for gross misconduct.');
  items.push('<b>Taken more than this?</b> GOV.UK says the employer must not take money from your final pay unless that was agreed beforehand in writing.');
  items.push(BANK);items.push(MIN);
  box('','Paid holiday built up by your last day: '+dy(got3),items);
});
})();
"""
HO = facts["holiday"]
HO_WEEKS = HO["weeks_a_year"]
HO_CAP = HO["most_days"]
HO_PCT = HO["percent_of_hours_worked"]
HOLIDAY_JS = (HOLIDAY_JS.replace("__WEEKS__", str(HO_WEEKS)).replace("__CAP__", str(HO_CAP))
              .replace("__PCT__", str(HO_PCT)))
HO_NOT = "\n".join(f"<li>{x}</li>" for x in HO["official_pages_do_not_say"])

g8 = f"""
<h1>Holiday entitlement calculator: how much paid holiday do I get?</h1>
<p class="lead">Enter the days you work each week and see the legal minimum paid holiday, with the sum shown line by line. It also works if you started or left part-way through the year, and if your hours change from week to week. Free, in plain English, for workers and small employers.</p>
<dl class="facts">
<div><dt>Legal minimum</dt><dd>{HO_WEEKS} weeks of paid holiday a year</dd></div>
<div><dt>5 days a week</dt><dd>{HO_CAP} days a year</dd></div>
<div><dt>Part time</dt><dd>Days you work each week × {HO_WEEKS}</dd></div>
<div><dt>Hours that change</dt><dd>{HO_PCT}% of the hours you work</dd></div>
</dl>

<div class="card" id="holiday-tool">
<h2 style="margin-top:0">Work out the holiday</h2>
<label for="hkind">How do you work?</label>
<select id="hkind">
<option value="week">The same number of days each week</option>
<option value="irregular">My hours change, or I only work part of the year</option>
</select>
<div id="hreg">
<label for="hdays">Days you work each week<span class="hint">From half a day to 7. Half days are fine, for example 4.5.</span></label>
<input type="number" id="hdays" min="0.5" max="7" step="0.5" inputmode="decimal" placeholder="e.g. 3">
<label for="hhours">Hours you work each week, if you want the answer in hours too<span class="hint">Useful if your days are not all the same length. Leave empty if you do not need it.</span></label>
<input type="number" id="hhours" min="0" step="0.25" inputmode="decimal" placeholder="e.g. 30">
<label for="hpart">Which part of the leave year?</label>
<select id="hpart">
<option value="full">A full leave year</option>
<option value="start">I started the job part-way through the leave year</option>
<option value="leave">I am leaving, or have left, part-way through the leave year</option>
</select>
<div id="hlybox"><label for="hly">The first day of your leave year<span class="hint">Your contract or staff handbook should say. GOV.UK's example is 1 January.</span></label>
<input type="date" id="hly"></div>
<div id="hstartbox"><label for="hstart">The day the job started<span class="hint" id="hstarthint"></span></label>
<input type="date" id="hstart"></div>
<div id="hendbox"><label for="hend">The last day of the job</label>
<input type="date" id="hend"></div>
</div>
<div id="hirr">
<label for="hworked">Hours you worked in the pay period<span class="hint">The week or the month you were paid for. Look at your payslip or timesheet.</span></label>
<input type="number" id="hworked" min="0" step="0.25" inputmode="decimal" placeholder="e.g. 70">
</div>
<button id="hgo" type="button">Show the holiday</button>
<div id="hout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>How much paid holiday the law gives</h2>
<ul>
<li>GOV.UK says workers are legally entitled to <b>{HO_WEEKS} weeks' paid holiday a year</b>. It is known as statutory leave entitlement or annual leave. Its guidance says this covers all workers except those who are genuinely self-employed.</li>
<li>That includes agency workers, workers with irregular hours and part-year workers, GOV.UK says.</li>
<li>Acas says it applies whether someone works full time, part time or under a zero-hours contract.</li>
<li><b>5 days a week:</b> at least {HO_CAP} days a year. Acas shows the sum as 5 × {HO_WEEKS}.</li>
<li>Acas says workers build up holiday from the day they start working.</li>
<li>It is the legal minimum. GOV.UK says an employer can choose to offer more, and does not have to apply all the rules for statutory leave to the extra leave.</li>
</ul>

<h2>Part-time workers</h2>
<ul>
<li>GOV.UK says part-time workers are entitled to at least {HO_WEEKS} weeks' paid holiday, but this will amount to fewer than {HO_CAP} days.</li>
<li><b>GOV.UK's example:</b> someone who works 3 days a week must get at least 16.8 days' leave a year (3 × {HO_WEEKS}).</li>
<li><b>From GOV.UK's guide to the sums:</b> 4 days a week gives 22.4 days.</li>
<li>Acas says employers cannot round down part days. After the first year of a job they can choose to round them up, but they do not have to.</li>
</ul>

<h2>The {HO_CAP}-day limit</h2>
<ul>
<li>GOV.UK says statutory paid holiday entitlement is limited to {HO_CAP} days.</li>
<li><b>Its example:</b> staff working 6 days a week are only entitled to {HO_CAP} days' paid holiday. ({HO_WEEKS} × 6 would be 33.6.)</li>
<li>Acas says this rule applies regardless of how many days a week someone works.</li>
<li>GOV.UK's guide to the sums says that in practice the limit only affects someone who works more than 5 days a week.</li>
</ul>

<h2>Bank holidays</h2>
<ul>
<li>GOV.UK says bank or public holidays <b>do not have to be given as paid leave</b>.</li>
<li>An employer can choose to include bank holidays as part of a worker's statutory annual leave.</li>
<li>Acas says bank holidays might be included in the paid holiday, and to check your contract if you are not sure.</li>
<li>So your {HO_CAP} days may already include bank holidays, or bank holidays may come on top. Acas says some employers give bank holidays in addition to the legal minimum. It depends on the contract.</li>
<li>Acas says whether a worker has to work on bank holidays is up to their employer. Someone who works on a bank holiday must still get their full {HO_WEEKS} weeks of statutory holiday as paid time off.</li>
<li><b>Part time:</b> Acas says that if a bank holiday falls on a day a part-time worker does not usually work, the employer cannot make them use that day as part of their holiday entitlement.</li>
</ul>

<h2>If your days are not all the same length</h2>
<ul>
<li>GOV.UK's guide to the sums works the holiday out in hours: the yearly holiday in days, times the average working day.</li>
<li>The average working day is the hours worked each week divided by the days worked each week.</li>
<li><b>Its example:</b> 30 hours a week over 4 days (9, 6, 9 and 6 hours). 22.4 days × 7.5 hours = 168 hours of holiday a year.</li>
<li>Fill in the hours box in the calculator above to see your own answer in hours.</li>
<li><b>Shift patterns:</b> the same guide works shifts out as the shifts in the pattern, divided by the calendar days in the pattern, times 7. That gives the average shifts a week, which is then multiplied by {HO_WEEKS}. Its example is 4 shifts every 9 days, which gives 17.5 shifts a year. The calculator above does not do shift patterns. <a href="https://www.gov.uk/calculate-your-holiday-entitlement" rel="noopener">GOV.UK's own calculator</a> does.</li>
</ul>

<h2>If your hours change, or you work only part of the year</h2>
<ul>
<li><b>Irregular hours:</b> GOV.UK says this is where the number of hours worked in a pay period often or always changes. Acas says it usually includes people on zero-hours contracts, casual contracts or bank contracts.</li>
<li><b>Part-year:</b> GOV.UK says this is where there are periods of at least a week in a leave year where the worker does not need to work and is not paid.</li>
<li><b>The sum:</b> GOV.UK says the holiday is {HO_PCT}% of the hours worked in a pay period, rounded up to the nearest hour if it is 0.5 of an hour or more.</li>
<li><b>GOV.UK's example:</b> 30 hours worked, paid weekly. 30 × {HO_PCT} ÷ 100 = 3.621, so 4 hours of leave.</li>
<li><b>Acas's example:</b> 70 hours worked in June gives 8 hours, after rounding down the part hour that is less than 30 minutes.</li>
<li>Acas says the holiday is built up on the last day of the pay period.</li>
<li><b>Where {HO_PCT}% comes from:</b> GOV.UK's guidance says {HO_WEEKS} weeks of leave divided by the 46.4 working weeks left in the year.</li>
<li><b>When it began:</b> the guidance says this applies to leave years beginning on or after 1 April 2024.</li>
<li><b>A fixed pattern is not irregular.</b> Both GOV.UK and Acas give the example of someone who works 15 hours one week and 20 hours the next on a fixed rota. That person is not an irregular hours worker.</li>
<li>Acas says an agency worker could be an irregular hours or part-year worker if their working pattern fits either definition.</li>
<li>Acas says the most holiday such a worker can build up in a year on the legal minimum is {HO_CAP} days.</li>
</ul>

<h2>Starting a job part-way through the leave year</h2>
<ul>
<li><b>The leave year:</b> GOV.UK says an employer should tell staff the dates of their leave year as soon as they start working, for example 1 January to 31 December. If the contract does not set one, it starts on the first day of a new job, for a job started after 1 October 1998.</li>
<li>GOV.UK says a worker who starts part-way through a leave year is only entitled to part of the year's leave. What they get depends on how much of the year is left.</li>
<li>GOV.UK's guide to the sums: a full year's leave × the months started ÷ 12, rounded up to the next half day.</li>
<li><b>Its examples:</b> starts on 2 September, 5 days a week, leave year ends 31 March. That is 7 months. 28 × 7 ÷ 12 = 16.33, rounded up to 16.5 days.</li>
<li>Starts on 18 February, 4 days a week, leave year ends 31 December. That is 11 months. 22.4 × 11 ÷ 12 = 20.53, rounded up to 21 days.</li>
<li><b>In the first year you build it up month by month.</b> GOV.UK says a worker gets one-twelfth of their leave in each month. Its example: someone with 28 days a year would have 7 days after their third month.</li>
<li>GOV.UK says that if a worker starts part-way through a month, they can build up one-twelfth of their leave from their first day, or the employer can choose to work out the first month in proportion.</li>
<li>Acas says that during the first year of employment, employers must round up part days to the nearest half day.</li>
</ul>

<h2>Leaving a job part-way through the leave year</h2>
<ul>
<li>Acas says a worker is entitled to a proportion of a full year's holiday if their contract lasts for less than a year or ends part-way through a holiday year.</li>
<li>GOV.UK's guide to the sums: a full year's leave × the proportion of the leave year in the job, counted in <b>calendar days in the job</b>, not days spent working.</li>
<li><b>Its example:</b> 6 days a week, leave year from 1 July, leaves on 16 November. 139 days of the leave year, which gives 10.7 days.</li>
<li><b>Acas's example:</b> starts on 1 January, 5 days a week, job ends after 26 weeks. 14 days of holiday built up.</li>
<li><b>Pay for holiday not taken:</b> GOV.UK says employers must pay for untaken statutory leave when someone leaves, even if the worker is dismissed for gross misconduct. Leaving a job is the only time someone can be paid in place of taking statutory leave. Our <a href="../holiday-pay-calculator/">holiday pay calculator</a> works out the pay.</li>
<li><b>During notice:</b> GOV.UK says the worker may be able to take whatever is left of their statutory leave during the notice period.</li>
<li><b>Taken too much?</b> GOV.UK says the employer must not take money from the final pay unless that was agreed beforehand in writing.</li>
<li>Working out the notice? Try our <a href="../notice-period-calculator/">notice period calculator</a>.</li>
</ul>

<h2>Booking time off</h2>
<ul>
<li><b>Notice from the worker:</b> GOV.UK says the general notice period for taking leave is at least twice as long as the leave, plus 1 day. Its example: 3 days' notice for 1 day's leave.</li>
<li><b>Saying no:</b> an employer can refuse a leave request or cancel leave, but must give as much notice as the leave asked for, plus 1 day. GOV.UK's example: 11 days' notice if the worker asked for 10 days.</li>
<li>GOV.UK says employers can refuse to give leave at a certain time, but cannot refuse to let workers take the leave at all.</li>
<li><b>Being told when to take it:</b> employers can tell staff to take leave, for example on bank holidays or at Christmas. GOV.UK says the notice for this is at least twice as long as the leave. Acas says this is counted in calendar days, not working days.</li>
<li>If the contract says something different about notice, GOV.UK says what is in the contract applies.</li>
</ul>

<h2>Carrying holiday over to the next year</h2>
<ul>
<li>GOV.UK says the worker's contract says how many days' leave they can carry over into the next year.</li>
<li>If a worker gets 28 days' leave, they can carry over a maximum of 8 days. With more than 28 days, the employer may allow the extra to be carried over.</li>
<li><b>Off sick and could not take it:</b> GOV.UK says a worker can carry over up to 20 of their 28 days if they work regular hours for the whole year, and up to 28 days if they work irregular hours or for part of the year. The guidance says it must then be taken within 18 months of the end of the leave year it was built up in.</li>
<li><b>Maternity or other family leave:</b> GOV.UK's guidance says an employer must allow a worker to carry over the holiday they could not take because of it.</li>
<li>The guidance also says holiday can be carried over if the employer refused to let the worker take it, or did not give them a reasonable chance to.</li>
</ul>

<h2>Time off sick and family leave</h2>
<ul>
<li>GOV.UK says workers build up holiday while off work sick, and can ask for holiday at the same time as sick leave.</li>
<li>Workers also build up holiday during maternity, paternity or adoption leave. GOV.UK says the leave year and holiday entitlement are not affected by them.</li>
<li>Off sick? Our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a> shows the legal minimum sick pay.</li>
</ul>

<h2>Holiday pay in brief</h2>
<ul>
<li>GOV.UK says workers are entitled to a week's pay for each week of statutory leave they take.</li>
<li><b>Regular hours and fixed pay:</b> a worker's pay for a week.</li>
<li><b>Irregular hours and part-year work:</b> the worker's average pay from the previous 52 weeks, only counting weeks in which they were paid.</li>
<li><b>Rolled-up holiday pay:</b> GOV.UK says employers can add holiday pay to the hourly rate only for irregular-hours and part-year workers. Its guidance says the extra is {HO_PCT}% of total pay in the pay period and must be shown as a separate item on each payslip.</li>
<li>Want the sum for your own pay? Try our <a href="../holiday-pay-calculator/">holiday pay calculator</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>You cannot round part days down, Acas says. In a worker's first year you must round up to the nearest half day.</li>
<li>For irregular-hours and part-year workers, GOV.UK says employers must use the {HO_PCT}% way of building up holiday, unless the leave year began on or before 31 March 2024.</li>
<li>GOV.UK says that from 6 April 2026 employers must keep detailed records of annual leave and holiday pay for a minimum of 6 years.</li>
<li>If you give more than {HO_WEEKS} weeks, GOV.UK says you can agree separate arrangements for the extra leave.</li>
<li>GOV.UK has <a href="https://www.gov.uk/calculate-your-holiday-entitlement" rel="noopener">its own holiday entitlement calculator</a>, which also does shift patterns.</li>
</ul>

<h2>Where it applies</h2>
<p>The GOV.UK and Acas pages we read do not say which countries they cover. Northern Ireland has its own page, <a href="{SRC["nidirect_holiday"]}" rel="noopener">on nidirect</a>, which also gives a minimum of {HO_WEEKS} weeks (28 days for someone working five days a week). That page does not mention the {HO_PCT}% sum, so if you work in Northern Ireland and your hours change, check there first.</p>

<h2>What the official pages do not say</h2>
<ul>
{HO_NOT}
</ul>
"""
faq8 = [
    ("How much holiday am I entitled to in the UK?",
     f"GOV.UK says workers are legally entitled to {HO_WEEKS} weeks' paid holiday a year. Someone who works 5 days a week must get at least {HO_CAP} days. An employer can choose to give more."),
    ("How much holiday do part-time workers get?",
     f"Part-time workers get the same {HO_WEEKS} weeks, which comes to fewer days. Multiply the days worked each week by {HO_WEEKS}. GOV.UK's example is 3 days a week, which gives at least 16.8 days a year."),
    ("Are bank holidays included in the 28 days?",
     "They can be. GOV.UK says bank or public holidays do not have to be given as paid leave, and an employer can choose to include bank holidays as part of a worker's statutory annual leave. Check your contract."),
    ("How is holiday worked out on a zero-hours contract?",
     f"For workers whose hours change from one pay period to the next, GOV.UK says the holiday is {HO_PCT}% of the hours worked in a pay period, rounded up to the nearest hour if it is 0.5 of an hour or more. For example, 30 hours worked gives 4 hours of leave. This applies to leave years that began on or after 1 April 2024."),
    ("Can I get more than 28 days of statutory holiday if I work 6 days a week?",
     f"No. GOV.UK says statutory paid holiday entitlement is limited to {HO_CAP} days, and that staff working 6 days a week are only entitled to {HO_CAP} days' paid holiday. Your contract may give more."),
    ("How much holiday do I get if I start a job part-way through the year?",
     "GOV.UK's guide works it out as a full year's leave, times the months started, divided by 12, rounded up to the next half day. For example, 28 days with 7 months left in the leave year gives 16.5 days. In the first year of a job the leave builds up at one-twelfth each month."),
    ("Do I get paid for holiday I have not taken when I leave a job?",
     "Yes. GOV.UK says employers must pay for untaken statutory leave when someone leaves, even if the worker is dismissed for gross misconduct. How much depends on how much of the leave year has passed."),
    ("Can my employer round my holiday down?",
     "Acas says employers cannot round down part days. During the first year of employment they must round part days up to the nearest half day. After that they can choose to round up, but they do not have to."),
]
guide("holiday-entitlement-calculator/",
      "Holiday entitlement calculator UK: how much paid holiday do I get?",
      f"Free UK holiday entitlement calculator. See your legal minimum paid holiday: {HO_WEEKS} weeks a year, {HO_CAP} days for a 5-day week, less for part-time, and {HO_PCT}% of hours worked if your hours change.",
      g8, faq8,
      ["govuk_holiday", "govuk_holiday_calc", "govuk_holiday_pay", "govuk_holiday_booking", "govuk_holiday_leaving",
       "govuk_holiday_reforms", "govuk_holiday_sums", "acas_holiday", "acas_irregular", "acas_bank_holidays", "nidirect_holiday"],
      HOLIDAY_JS)

# ---------- Guide 9: minimum wage checker ----------
# How the checker decides (every rule is on an official page, see "minimum_wage" in facts.json):
#  - The rate is the one in force on the first day of the pay period: GOV.UK's guidance says a rise "applies to the
#    first pay reference period starting on or after the date of any change", and the same for a birthday.
#  - Apprentice rate if under 19, or 19 or over and in the first year. Otherwise the rate for the age (GOV.UK, Acas).
#  - Pay that counts: pay before tax, less tips, the extra part of overtime or shift pay, allowances and expenses,
#    less what the worker paid for uniform, tools and the like (GOV.UK guidance and Acas).
#  - Accommodation from the employer: free adds the daily offset for each day; a charge above the offset takes the
#    difference off; a charge at or below it changes nothing (GOV.UK accommodation pages).
#  - Pay that counts divided by hours worked is compared, unrounded, with the rate. Shown cut to the penny.
#  - No figure for pay periods that began before 1 April 2026, or from 1 April 2028 (rates not announced).
#  - The tool matches the 8 official examples listed under examples_the_tool_matches in facts.json.
MW = facts["minimum_wage"]
MW_NOW, MW_NEXT = MW["rates"][0], MW["rates"][1]


def gbp(n):
    return "£" + (f"{n:,.2f}" if round(n * 100) % 100 else f"{n:,.0f}")


WAGE_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var RATES=__RATES__,NOFROM=parseDay('__NOFROM__');
function p(n){return Math.round(n*100);}
function m(pence){return '£'+(pence/100).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function num(id){var v=$(id).value;return v===''?0:parseFloat(v);}
function hrs(n){return (Math.round(n*100)/100).toLocaleString('en-GB',{maximumFractionDigits:2})+(n===1?' hour':' hours');}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('wout').innerHTML=h+'</div>';$('wout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function show(){
  var a=$('wacc').value;
  $('waccdaysbox').style.display=a==='none'?'none':'';
  $('waccchargebox').style.display=a==='charged'?'':'none';
}
$('wacc').addEventListener('change',show);show();
$('wgo').addEventListener('click',function(){
  var S=parseDay($('wstart').value);
  if(!S){box('warn','Please enter the first day of the pay period. That is the week or month the pay was for.');return;}
  if(S<parseDay(RATES[0].from)){box('warn','This checker only has the rates from 1 April 2026.',['For an earlier pay period, use the <a href="https://www.gov.uk/am-i-getting-minimum-wage" rel="noopener">minimum wage calculator on GOV.UK</a>. GOV.UK says it can check if an employer owes you payment from the previous year.']);return;}
  if(S>=NOFROM){box('warn','The rates from April 2028 have not been announced.',['GOV.UK says the rates change on 1 April every year. Please check the <a href="__RATESURL__" rel="noopener">GOV.UK rates page</a> for that pay period.']);return;}
  var R=RATES[0],N=null,i;
  for(i=0;i<RATES.length;i++){if(parseDay(RATES[i].from)<=S)R=RATES[i];else if(!N)N=RATES[i];}
  var age=parseFloat($('wage').value);
  if(isNaN(age)||age<10||age>110||age%1){box('warn','Please enter your age on the first day of the pay period, in whole years.');return;}
  if(age<16){box('warn','The minimum wage does not apply below school leaving age.',['GOV.UK says workers younger than school leaving age (usually 16) are not entitled to the National Minimum Wage.']);return;}
  var app=$('wapp').value,rate,why;
  if(app!=='no'&&(age<19||app==='first')){rate=R.app;why='the apprentice rate, for apprentices who are under 19, or 19 or over and in the first year of their apprenticeship';}
  else if(age>=21){rate=R.a21;why='the rate for age 21 and over, called the National Living Wage';}
  else if(age>=18){rate=R.a18;why='the rate for ages 18 to 20';}
  else{rate=R.u18;why='the rate for under 18s';}
  if(app==='later'&&age>=19)why+='. GOV.UK says an apprentice aged 19 or over who has completed the first year gets the minimum wage for their age';
  var pay=num('wpay'),out=num('wnot'),cost=num('wcost'),h=parseFloat($('whours').value);
  if(isNaN(pay)||pay<=0){box('warn','Please enter the pay for the period before tax, in pounds.');return;}
  if(isNaN(out)||out<0||isNaN(cost)||cost<0){box('warn','Please check the two boxes for money that does not count. Leave them empty if there is none.');return;}
  if(isNaN(h)||h<=0||h>744){box('warn','Please enter the hours worked in the pay period. A pay period cannot be longer than a month.');return;}
  if(out+cost>pay){box('warn','The money that does not count is more than the pay. Please check the figures.');return;}
  var counted=p(pay)-p(out)-p(cost),items=[],acc=$('wacc').value;
  items.push('<b>Your rate: '+m(p(rate))+' an hour.</b> That is '+why+', for pay periods that start on or after '+R.label+'.');
  if(N&&addMonths(S,1)>parseDay(N.from)){
    var nr=(app!=='no'&&(age<19||app==='first'))?N.app:(age>=21?N.a21:(age>=18?N.a18:N.u18));
    items.push('<b>The rates go up on '+N.label+'</b>, to '+m(p(nr))+' an hour for you. GOV.UK\\'s guidance says a rise applies to the first pay period starting on or after the date of the change, so this pay period is still on the older rate.');
  }
  var line='<b>Pay that counts: '+m(p(pay));
  if(out>0)line+=' − '+m(p(out))+' that does not count';
  if(cost>0)line+=' − '+m(p(cost))+' for uniform, tools or the like';
  if(out>0||cost>0)line+=' = '+m(counted);
  items.push(line+'.</b> This is pay before tax and National Insurance.'+(out>0?' GOV.UK\\'s guidance says tips, the extra part of overtime or shift pay, allowances and expenses do not count.':'')+(cost>0?' It also says money a worker spends on something connected with the job, and is not paid back, reduces their pay for this check.':''));
  if(acc!=='none'){
    var d=parseFloat($('waccdays').value);
    if(isNaN(d)||d<1||d>31||d%1){box('warn','Please enter the number of days in the pay period that the accommodation was provided, from 1 to 31.');return;}
    var src=R.acc_note?' '+R.acc_note:'';
    if(acc==='free'){
      counted+=p(R.acc)*d;
      items.push('<b>Free accommodation adds '+m(p(R.acc))+' × '+d+(d===1?' day':' days')+' = '+m(p(R.acc)*d)+'.</b> GOV.UK says that if the accommodation is free, the offset rate is added to the worker\\'s pay. Pay that counts is now '+m(counted)+'.'+src);
    }else{
      var ch=parseFloat($('wacccharge').value);
      if(isNaN(ch)||ch<=0){box('warn','Please enter what the employer charges for the accommodation for each day, in pounds.');return;}
      if(p(ch)>p(R.acc)){
        var off=(p(ch)-p(R.acc))*d;counted-=off;
        items.push('<b>The accommodation charge is above the offset rate of '+m(p(R.acc))+' a day, so '+m(off)+' comes off.</b> That is ('+m(p(ch))+' − '+m(p(R.acc))+') × '+d+(d===1?' day':' days')+'. GOV.UK says the difference is taken off the pay which counts for the minimum wage. Pay that counts is now '+m(counted)+'.'+src);
      }else{
        items.push('<b>The accommodation charge makes no difference.</b> It is at or below the offset rate of '+m(p(R.acc))+' a day, and GOV.UK says a charge at or below the offset rate does not have an effect on the worker\\'s pay.'+src);
      }
    }
    if(counted<0)counted=0;
  }
  var need=Math.round(p(rate)*h),avg=Math.floor(counted/h+1e-6);
  items.push('<b>'+m(counted)+' ÷ '+hrs(h)+' = '+m(avg)+' an hour.</b> GOV.UK\\'s guidance says to divide the pay for the period by the hours worked in the period, to give an average hourly rate.');
  if(age===16)items.push('<b>Aged 16?</b> GOV.UK says you must be at least school leaving age to get the minimum wage, which is usually 16. If you were still of school age in this pay period, check with Acas.');
  if(app==='first'&&age>=19)items.push('<b>The first year can start again.</b> Acas says it means the first year of the current apprenticeship agreement, so a new employer or a new apprenticeship with the same employer starts a new first year.');
  var short=need-counted;
  if(short>0.5){
    short=Math.ceil(short-1e-6);
    items.push('<b>For '+hrs(h)+' at '+m(p(rate))+' the pay that counts should be at least '+m(need)+'.</b> By this check it is '+m(short)+' short for this pay period.');
    items.push('<b>Check the figures first.</b> Look at your payslip for the pay before tax, and count every hour you worked. Then see <a href="#paid-less">what to do if you are paid less</a>. GOV.UK says to talk to your employer first.');
    items.push('<b>You cannot sign the right away.</b> GOV.UK says contracts for payments below the minimum wage are not legally binding.');
    box('bad','Below the minimum wage: '+m(avg)+' an hour, and your rate is '+m(p(rate)),items);
  }else{
    items.push('<b>This is only as good as the figures.</b> The hours must be all the time that counts as working time, and the pay must leave out anything that does not count. If either is wrong, the answer will be too.');
    items.push('<b>The minimum wage is the least the law allows.</b> Acas says employers can choose to pay more, and your contract may say more.');
    box('','At or above the minimum wage: '+m(avg)+' an hour, and your rate is '+m(p(rate)),items);
  }
});
})();
"""
WAGE_JS = (WAGE_JS.replace("__RATES__", json.dumps([
    {"from": r["from"], "label": r["label"], "a21": r["age_21_and_over"], "a18": r["age_18_to_20"], "u18": r["under_18"],
     "app": r["apprentice"], "acc": r["accommodation_daily"],
     "acc_note": "" if r["accommodation_weekly"] else
     "The offset rate for this period comes from the Low Pay Commission's page of rates for 2027. GOV.UK's own accommodation page did not show it yet when we read it."}
    for r in MW["rates"]])).replace("__NOFROM__", MW["no_figures_from"]).replace("__RATESURL__", SRC["govuk_nmw_rates"]))
MW_NOT = "\n".join(f"<li>{x}</li>" for x in MW["official_pages_do_not_say"])
MW_YES = "\n".join(f"<li>{e(x)}</li>" for x in MW["entitled"])
MW_NO = "\n".join(f"<li>{e(x)}</li>" for x in MW["not_entitled"])
MW_ROWS = "\n".join(
    f'<tr><th scope="row">{lab}</th><td>{gbp(MW_NOW[k])}</td><td>{gbp(MW_NEXT[k])}</td></tr>'
    for lab, k in [("Age 21 and over (the National Living Wage)", "age_21_and_over"), ("Age 18 to 20", "age_18_to_20"),
                   ("Under 18", "under_18"), ("Apprentice", "apprentice")])
A21, A18, U18, APP = (gbp(MW_NOW[k]) for k in ("age_21_and_over", "age_18_to_20", "under_18", "apprentice"))
N21, N18, NU18, NAPP = (gbp(MW_NEXT[k]) for k in ("age_21_and_over", "age_18_to_20", "under_18", "apprentice"))
ACC_D, ACC_W, ACC_NEXT = gbp(MW_NOW["accommodation_daily"]), gbp(MW_NOW["accommodation_weekly"]), gbp(MW_NEXT["accommodation_daily"])

g9 = f"""
<h1>Minimum wage checker: am I being paid the minimum wage?</h1>
<p class="lead">Enter your age, your pay and the hours you worked, and see whether your pay is at least the legal minimum. The sum is shown line by line. It has the rates from {MW_NOW["label"]} and the higher rates from {MW_NEXT["label"]}. Free, in plain English, for workers and small employers.</p>
<dl class="facts">
<div><dt>Age 21 and over</dt><dd>{A21} an hour now, {N21} from {MW_NEXT["label"]}</dd></div>
<div><dt>Age 18 to 20</dt><dd>{A18} now, {N18} from {MW_NEXT["label"]}</dd></div>
<div><dt>Under 18 and apprentices</dt><dd>{U18} now, {NU18} from {MW_NEXT["label"]}</dd></div>
<div><dt>The check</dt><dd>Pay before tax ÷ hours worked</dd></div>
</dl>

<div class="card" id="wage-tool">
<h2 style="margin-top:0">Check the pay</h2>
<label for="wstart">The first day of the pay period<span class="hint">The week or month the pay was for, not the day it reached your bank. Your payslip should show it.</span></label>
<input type="date" id="wstart">
<label for="wage">Your age on that day</label>
<input type="number" id="wage" min="10" max="110" step="1" inputmode="numeric" placeholder="e.g. 24">
<label for="wapp">Are you an apprentice?</label>
<select id="wapp">
<option value="no">No</option>
<option value="first">Yes, in the first year of my apprenticeship</option>
<option value="later">Yes, and I have completed the first year</option>
</select>
<label for="wpay">Pay for the period before tax, in pounds<span class="hint">The total before tax and National Insurance come off. Bonuses and commission count.</span></label>
<input type="number" id="wpay" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 510">
<label for="wnot">How much of that was tips, the extra part of overtime or shift pay, allowances or expenses?<span class="hint">These do not count. For overtime, only the extra on top of your normal rate. Leave empty if none.</span></label>
<input type="number" id="wnot" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 0">
<label for="wcost">Money you paid, or had taken off, for uniform, tools or other things for the job<span class="hint">Only if it was not paid back to you. Leave empty if none.</span></label>
<input type="number" id="wcost" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 0">
<label for="whours">Hours worked in the period<span class="hint">All the time that counts as working time. Not holidays, or travel between home and your usual workplace.</span></label>
<input type="number" id="whours" min="0" step="0.25" inputmode="decimal" placeholder="e.g. 40">
<label for="wacc">Does your employer give you somewhere to live?</label>
<select id="wacc">
<option value="none">No</option>
<option value="free">Yes, free</option>
<option value="charged">Yes, and charges me for it</option>
</select>
<div id="waccdaysbox"><label for="waccdays">Days in the pay period you had the accommodation</label>
<input type="number" id="waccdays" min="1" max="31" step="1" inputmode="numeric" placeholder="e.g. 7"></div>
<div id="waccchargebox"><label for="wacccharge">What the employer charges for each day, in pounds<span class="hint">If you are charged by the week, divide by 7. Enter your pay above before this charge is taken off.</span></label>
<input type="number" id="wacccharge" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 12.50"></div>
<button id="wgo" type="button">Check the pay</button>
<div id="wout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>The rates</h2>
<div class="tablewrap"><table>
<thead><tr><th scope="col">Who</th><th scope="col">From {MW_NOW["label"]}</th><th scope="col">From {MW_NEXT["label"]}</th></tr></thead>
<tbody>
{MW_ROWS}
</tbody>
</table></div>
<ul>
<li>These are hourly rates, read on the <a href="{SRC["govuk_nmw_rates"]}" rel="noopener">GOV.UK rates page</a> and on Acas, which show the same figures.</li>
<li>GOV.UK says the rates change on 1 April every year.</li>
<li><b>The April 2027 rates are settled.</b> The Low Pay Commission's page of 28 October 2026 says the government accepted its recommendations in full and has announced the 2027 increases. Each rate goes up by 3.9%.</li>
<li>GOV.UK says the National Minimum Wage is the minimum pay per hour almost all workers are entitled to, and that it does not matter how small an employer is.</li>
</ul>

<h2>Which rate is yours</h2>
<ul>
<li><b>Age 21 and over:</b> the National Living Wage. GOV.UK says you must be aged 21 to get it.</li>
<li><b>Under 21:</b> the National Minimum Wage for your age. GOV.UK says you must be at least school leaving age to get it. Workers younger than school leaving age, usually 16, are not entitled.</li>
<li><b>Apprentices</b> get the apprentice rate if they are aged under 19, or aged 19 or over and in the first year of their apprenticeship.</li>
<li><b>GOV.UK's example:</b> an apprentice aged 21 in the first year of their apprenticeship is entitled to at least {APP} an hour.</li>
<li><b>After the first year,</b> an apprentice aged 19 or over gets the minimum wage for their age. GOV.UK's example: an apprentice aged 21 who has completed the first year is entitled to at least {A21} an hour.</li>
<li><b>The first year can start again.</b> Acas says it is the first year of the current apprenticeship agreement. In its examples, an apprentice who moves to a new employer, or starts a new apprenticeship with the same employer, can be paid the apprentice rate for the first 12 months again.</li>
<li><b>Training time is paid.</b> Acas says employers must pay apprentices for any time they spend doing work-related learning or training, including outside normal working hours or away from the usual workplace.</li>
</ul>

<h2>When a rise reaches your pay</h2>
<ul>
<li>GOV.UK's guidance says an increase applies to the <b>first pay period starting on or after the date of the change</b>.</li>
<li>Acas says this means someone's pay might not go up straight away.</li>
<li><b>Acas's example:</b> pay periods run from the 16th of one month to the 15th of the next. The old rate applies for 1 April to 15 April, and the new rate for 16 April to 15 May.</li>
<li><b>Birthdays work the same way.</b> GOV.UK's guidance says the same approach applies when a worker reaches a birthday that moves them to a higher rate. Acas lists turning 18 or 21, and an apprentice turning 19 after finishing the first year.</li>
<li>That is why the checker asks for the first day of the pay period and your age on that day.</li>
</ul>

<h2>How the check is done</h2>
<ul>
<li>GOV.UK's guidance: divide the pay for the period by the number of hours worked in the period. That gives an average hourly rate. It must not be less than the minimum wage rate.</li>
<li><b>Pay before tax.</b> The guidance says the starting point is the worker's gross pay before any deductions are made. Acas says that is the total pay before tax and National Insurance are taken out.</li>
<li><b>The pay period</b> is the time the pay covers, for example a week or a month. GOV.UK's guidance says it can be any period up to 1 calendar month, but never more. The day the money is paid does not change it.</li>
<li>Acas says a worker must get the minimum wage on average for each pay period. So the check is done one pay period at a time.</li>
<li><b>Acas's example:</b> Sam is 24, works 40 hours a week and is paid £510 before tax. £510 ÷ 40 = £12.75 an hour, which is above {A21}.</li>
</ul>

<h2>What counts as pay, and what does not</h2>
<ul>
<li><b>Counts:</b> Acas lists basic pay, bonuses, commission and incentive pay that is linked to performance.</li>
<li><b>Acas's example:</b> Pat's weekly pay of £560 before tax includes a £100 bonus. £560 ÷ 40 = £14 an hour.</li>
<li><b>Does not count:</b> GOV.UK's guidance lists tips, gratuities, service charges and cover charges; the extra part of overtime and shift pay; allowances; expenses paid back to the worker; benefits in kind; loans and advances of wages; pension payments; and redundancy payments.</li>
<li><b>Overtime:</b> only the extra on top of the normal rate is left out. The guidance calls it the premium element of pay.</li>
<li><b>Acas's example:</b> Alex is 22 and is paid £540 for 40 hours, including £100 in tips. The starting point is £440, which is £11 an hour. That is below the minimum wage, and Acas says the employer needs to pay at least {A21} an hour not including tips.</li>
<li><b>Perks do not count.</b> GOV.UK says no kind of company benefit, such as food, a car or childcare vouchers, counts towards the minimum wage. The one exception is accommodation, below.</li>
<li>Acas says pay given up under a salary sacrifice arrangement does not count either.</li>
</ul>

<h2>Money taken off your pay</h2>
<ul>
<li><b>Tax and National Insurance do not matter for this check.</b> Acas says an employer is allowed to make some deductions that could leave someone with less than the minimum wage in their take-home pay. Its list: tax and National Insurance, paying back an advance or an overpayment, pension contributions, trade union fees, and a charge for accommodation.</li>
<li><b>Uniform, tools and the like do matter.</b> Acas says some deductions and work-related expenses must not reduce pay below the minimum wage. Its list: tools, uniforms, travel costs (except getting to and from work), and the cost of training courses you have to do.</li>
<li>GOV.UK's guidance says that if a worker spends money on something connected with the job, such as tools or equipment, and is not repaid, that amount reduces their pay for the check.</li>
<li><b>GOV.UK's example:</b> John is 27, works 40 hours and is paid £520 a week. He pays £15 a week to rent a uniform. That leaves £505, which GOV.UK says is below the minimum wage rate of {A21} an hour, so the employer will need to pay the arrears back to him.</li>
</ul>

<h2>Which hours count</h2>
<ul>
<li>Acas says you can only include time spent on tasks that count as working time.</li>
<li>It says this includes tasks like travelling to training and being on standby.</li>
<li>It does not include things like holidays and travelling between home and your usual place of work.</li>
<li>The pages we read do not go into sleep-in shifts or on-call time. If that is you, ask Acas.</li>
</ul>

<h2>If your employer gives you somewhere to live</h2>
<ul>
<li>Accommodation is the only benefit that affects the check. GOV.UK sets an "offset rate", which from April 2026 is <b>{ACC_D} a day</b> or {ACC_W} a week.</li>
<li><b>Free accommodation:</b> the offset rate is added to the worker's pay for the check.</li>
<li><b>Charged at or below the offset rate:</b> it has no effect.</li>
<li><b>Charged more than the offset rate:</b> the difference is taken off the pay that counts.</li>
<li>GOV.UK says it does not matter whether the charge is taken from wages or paid by the worker afterwards.</li>
<li><b>GOV.UK's example, free:</b> John earns £10.60 an hour for 30 hours a week and lives in for 7 days free. {ACC_W} + £318 = £395.70. ÷ 30 hours = £13.19 an hour, which is above {A21}.</li>
<li><b>GOV.UK's example, charged more:</b> Sam earns £12.90 an hour for 120 hours over 3 weeks, which is £1,548. The charge is £12.50 a day for 21 days, £262.50. The offset is £233.10. Pay that counts is £1,518.60. ÷ 120 hours = £12.65 an hour, which is below {A21}.</li>
<li><b>From April 2027</b> the Low Pay Commission's page gives an offset of {ACC_NEXT} a day. GOV.UK's own accommodation page did not show the new rate when we read it.</li>
</ul>

<h2>Who gets the minimum wage</h2>
<p>GOV.UK says workers are also entitled to the correct minimum wage if they are:</p>
<ul>
{MW_YES}
</ul>
<p>GOV.UK says these are <b>not</b> entitled:</p>
<ul>
{MW_NO}
</ul>
<ul>
<li><b>Internships and work experience:</b> GOV.UK says employers who offer them should check if the person is entitled to the minimum wage.</li>
<li><b>You cannot agree to less.</b> GOV.UK says contracts for payments below the minimum wage are not legally binding, and the worker is still entitled to it.</li>
</ul>

<h2 id="paid-less">If you are paid less than the minimum wage</h2>
<ul>
<li><b>Talk to your employer first.</b> GOV.UK says this is the first step. Acas says it is usually best to raise the problem informally first.</li>
<li><b>Ask to see the records.</b> GOV.UK says a worker can ask the employer in writing to see their payment records, take someone with them and make copies.</li>
<li><b>Make a formal complaint.</b> Acas says that if talking does not work you can raise a grievance, which is a formal complaint to your employer.</li>
<li><b>Call Acas.</b> GOV.UK says workers can call the confidential Acas helpline to help solve a payment dispute.</li>
<li><b>Complain to HMRC.</b> You can use the <a href="https://www.gov.uk/government/publications/pay-and-work-rights-complaints" rel="noopener">pay and work rights complaints form on GOV.UK</a>. Acas says complaints to HMRC can be anonymous, and that someone else can complain for you.</li>
<li>GOV.UK says that if the employer owes arrears they have to pay them back, and HMRC can take the employer to court on the worker's behalf. It says HMRC enforces the minimum wage on behalf of the Fair Work Agency.</li>
<li><b>Or go to an employment tribunal.</b> Acas says you must choose either this or a complaint to HMRC: you cannot take the same issue through 2 legal processes.</li>
<li><b>How far back:</b> Acas says a tribunal claim for non-payment of the minimum wage can go back 2 years, and that HMRC can order money owed going back a maximum of 6 years.</li>
<li><b>Time limits are strict.</b> The Acas minimum wage page says you might only have 3 months minus 1 day from the date you should have been paid. The Acas page on time limits says 6 months minus 1 day for things that happened on or after 1 October 2026. The two differ, so treat the earlier date as the safe one. Our <a href="../employment-tribunal-time-limit-calculator/">time limit calculator</a> shows both.</li>
<li><b>You are protected for asking.</b> Acas says an employer must not cause you "detriment" if you assert your right to the minimum wage. For an employee, being dismissed for it could be automatically unfair.</li>
<li>GOV.UK has <a href="https://www.gov.uk/am-i-getting-minimum-wage" rel="noopener">its own minimum wage calculator</a>, which can also check pay from the previous year.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>GOV.UK says it is a criminal offence not to pay someone the National Minimum Wage or National Living Wage, or to fake payment records.</li>
<li>If you find you have paid a worker below the correct rate, GOV.UK says you must pay any arrears immediately.</li>
<li>HMRC officers have the right to carry out checks at any time and ask to see payment records. They can also investigate if a worker complains.</li>
<li>If HMRC finds underpayment, GOV.UK says arrears have to be paid back immediately, there will be a fine, and offenders might be named by the government.</li>
<li>Acas says HMRC can issue a fine of up to £20,000 and a minimum of £100 for each worker affected, even if the underpayment is worth less.</li>
<li><b>Records:</b> GOV.UK says payment records created on or after 1 April 2021 must be kept for at least 6 years.</li>
<li><b>Check each April and each birthday.</b> A rise applies from the first pay period starting on or after the change. Put {MW_NEXT["label"]} in the diary: {N21}, {N18} and {NU18} an hour.</li>
<li><b>Watch uniform and tool costs.</b> A deduction for them can take someone on the minimum wage below it, as in GOV.UK's uniform example above.</li>
</ul>

<h2>Where it applies</h2>
<p>The GOV.UK and Acas pages we read do not say which countries they cover. The Northern Ireland government's page, <a href="{SRC["nidirect_nmw"]}" rel="noopener">on nidirect</a>, says the rates apply to most workers in the UK and gives the same four rates from April 2026. It says to report underpayment to HMRC, and that the Labour Relations Agency gives free advice there. One line of that page gives an apprentice rate of £7.55, which is last year's figure and does not match its own table. It did not show the April 2027 rates when we read it. GOV.UK's guidance says agricultural workers in Northern Ireland, Scotland and Wales have their own minimum rates of pay.</p>

<h2>What the official pages do not say</h2>
<ul>
{MW_NOT}
</ul>
"""
faq9 = [
    ("What is the minimum wage in the UK now?",
     f"From {MW_NOW['label']} it is {A21} an hour for people aged 21 and over (the National Living Wage), {A18} for ages 18 to 20, and {U18} for under 18s and apprentices. These are the figures on the GOV.UK rates page."),
    ("What will the minimum wage be from April 2027?",
     f"From {MW_NEXT['label']} it is {N21} an hour for people aged 21 and over, {N18} for ages 18 to 20, and {NU18} for under 18s and apprentices. The Low Pay Commission's page says the government accepted these rates in full."),
    ("How do I work out if I am paid the minimum wage?",
     "GOV.UK's guidance says to divide the pay for the pay period, before tax, by the hours worked in that period. Leave out tips and the extra part of overtime pay. The answer must not be less than the minimum wage rate for your age."),
    ("Do tips count towards the minimum wage?",
     "No. GOV.UK's guidance lists tips, gratuities, service charges and cover charges among the payments that do not count towards minimum wage pay. Acas's example takes £100 of tips off before doing the sum."),
    ("Can my employer take money for a uniform if I am on the minimum wage?",
     "Acas says deductions for uniforms, tools, work travel costs and mandatory training must not reduce pay below the minimum wage. In GOV.UK's example a £15 a week charge for a uniform takes a worker below the rate, and the employer has to pay the arrears back."),
    ("When does my pay go up after the April rise or a birthday?",
     "GOV.UK's guidance says an increase applies to the first pay period starting on or after the date of the change, and the same for a birthday that moves you to a higher rate. So pay might not go up straight away."),
    ("What is the apprentice minimum wage?",
     f"{APP} an hour from {MW_NOW['label']}, and {NAPP} from {MW_NEXT['label']}. It applies to apprentices aged under 19, and those aged 19 or over in the first year of their apprenticeship. After that they get the rate for their age."),
    ("What can I do if I am paid less than the minimum wage?",
     "GOV.UK says to talk to your employer first. You can ask in writing to see your payment records, call the Acas helpline, complain to HMRC, or go to an employment tribunal. Acas says complaints to HMRC can be anonymous."),
]
guide("minimum-wage-checker/",
      "Minimum wage checker UK: am I being paid the minimum wage?",
      f"Free UK minimum wage checker. Enter your age, pay and hours to see if you get the legal minimum: {A21} an hour for 21 and over now, {N21} from {MW_NEXT['label']}. Tips do not count.",
      g9, faq9,
      ["govuk_nmw_rates", "govuk_nmw", "govuk_nmw_who", "govuk_nmw_employers", "govuk_nmw_disputes", "govuk_nmw_calculating",
       "govuk_nmw_eligibility", "govuk_nmw_accommodation", "govuk_nmw_accommodation_effect", "lpc_rates_2027", "acas_nmw",
       "acas_nmw_check", "acas_nmw_increase", "acas_nmw_less", "acas_apprentice_pay", "nidirect_nmw"],
      WAGE_JS)

# ---------- Guide 10: maternity pay calculator ----------
# How the calculator counts (every rule is on an official page, see "maternity_pay" in facts.json):
#  - The week the baby is due runs Sunday to Saturday. The qualifying week starts 15 weeks before that Sunday.
#  - The latest day the job could have started is 25 weeks before the Saturday of the qualifying week, and the earliest
#    day leave can start is the Sunday 11 weeks before the week the baby is due. These match every row read from HMRC's
#    table of dates for 2026 (table_rows_the_tool_matches in facts.json).
#  - Average weekly pay: a weekly figure as entered, a monthly figure times 12 divided by 52 (HMRC). Not rounded.
#  - First 6 weeks at 90% of it. Next 33 weeks at the standard weekly rate or 90%, whichever is lower.
#  - The lowest average pay is the one in force on the Saturday of the qualifying week (nidirect and HMRC). For a
#    qualifying week that ends after 5 April 2027 only the government's proposed figure exists, and the tool says so.
#  - The standard rate for 2026 to 2027 is used for all 33 weeks. The tool says that weeks from April 2027 may differ.
#  - No figure for babies due before 1 July 2026 (some weeks would be at an older rate) or after 31 December 2027.
MP = facts["maternity_pay"]
MP_RATE = f'£{MP["standard_weekly_rate_gbp"]:,.2f}'
MP_LELS = MP["lowest_average_weekly_pay"]
MP_LEL = f'£{MP_LELS[-1]["gbp"]}'
MP_LEL_OLD = f'£{MP_LELS[0]["gbp"]}'
MP_NEXT = MP.get("proposed_next_rate_gbp")
MP_NEXT_LEL = MP.get("proposed_next_lowest_pay_gbp")
MP_NEXT_TXT = f"£{MP_NEXT:,.2f}" if MP_NEXT else ""
MP_NOT = "\n".join(f"<li>{x}</li>" for x in MP["official_pages_do_not_say"])
MP_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in MP["where_the_pages_differ"])

MATERNITY_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var RATE=__RATE__,PCT=__PCT__,W1=__W1__,W2=__W2__,LELS=__LELS__,NEXT=__NEXT__,NEXTLEL=__NEXTLEL__;
var MINDUE=parseDay('__MINDUE__'),MAXDUE=parseDay('__MAXDUE__'),APRIL=parseDay('2027-04-01');
var PLANNER='<a href="__PLANNER__" rel="noopener">GOV.UK maternity planner</a>',MA='<a href="__MAURL__" rel="noopener">Maternity Allowance</a>';
function r2(n){return Math.round((n+1e-9)*100)/100;}
function gbp(n){return '£'+r2(n).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('mout').innerHTML=h+'</div>';$('mout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function hint(){
  var m=$('mfreq').value==='month';
  $('mpayhint').textContent=m?'Add up the 2 monthly payslips before your qualifying week ends and divide by 2. Not sure of the dates? Enter the due date and your usual pay first.':'Add up the 8 weekly payslips before your qualifying week ends and divide by 8. Not sure of the dates? Enter the due date and your usual pay first.';
  $('mpay').placeholder=m?'e.g. 2000':'e.g. 450';
}
$('mfreq').addEventListener('change',hint);hint();
$('mgo').addEventListener('click',function(){
  var due=parseDay($('mdue').value),month=$('mfreq').value==='month',pay=parseFloat($('mpay').value),start=parseDay($('mstart').value);
  if(!due){box('warn','Please enter the date your baby is due.');return;}
  if(due<MINDUE){box('warn','This calculator is for babies due from 1 July 2026',['For a baby due earlier, some weeks were paid at an older weekly figure. Use the '+PLANNER+', or ask your employer how they worked it out.']);return;}
  if(due>MAXDUE){box('warn','That date is too far ahead',['This calculator gives figures for babies due up to 31 December 2027. Please check the date.']);return;}
  if(isNaN(pay)||pay<=0){box('warn','Please enter your average pay before tax.');return;}
  if($('mstart').value&&!start){box('warn','Please check the day you started the job, or leave it empty.');return;}
  var ewc=addDays(due,-due.getUTCDay()),ewcEnd=addDays(ewc,6),qw=addDays(ewc,-105),qwEnd=addDays(qw,6);
  var latest=addDays(qwEnd,-175),early=addDays(ewc,-77),four=addDays(ewc,-28),tell=addDays(due,-105);
  var awe=month?pay*12/52:pay,lel=null,proposed=false;
  LELS.forEach(function(l){if(qwEnd>=parseDay(l.qualifying_week_ends_from)&&qwEnd<=parseDay(l.qualifying_week_ends_to))lel=l;});
  if(!lel){lel=LELS[LELS.length-1];if(NEXTLEL){lel={gbp:NEXTLEL,year:'2027 to 2028'};proposed=true;}}
  var dates=[];
  dates.push('<b>The week your baby is due:</b> '+nice(ewc)+' to '+nice(ewcEnd)+'. The law counts in weeks that run Sunday to Saturday.');
  dates.push('<b>Your "qualifying week":</b> '+nice(qw)+' to '+nice(qwEnd)+'. It is the 15th week before the week the baby is due.');
  var jobLine;
  if(!start)jobLine='<b>Time in the job:</b> you must have worked for your employer continuously for at least 26 weeks continuing into the qualifying week. Counted the way HMRC\\'s table of dates counts, the job must have started on or before <b>'+nice(latest)+'</b>.';
  else if(start<=latest)jobLine='<b>Time in the job: long enough, by our count.</b> You started on '+nice(start)+'. Counted the way HMRC\\'s table of dates counts, the job had to start on or before '+nice(latest)+'. You must also still be employed in the qualifying week.';
  else jobLine='<b>Time in the job: not long enough, by our count.</b> You started on '+nice(start)+'. Counted the way HMRC\\'s table of dates counts, the job had to start on or before '+nice(latest)+'.';
  var tooNew=start&&start>latest;
  var lelTxt=proposed?'£'+lel.gbp+' a week, the government\\'s proposed figure for the tax year '+lel.year+'. Your qualifying week ends after 5 April 2027, and the figure for that year is not final yet':'£'+lel.gbp+' a week, the figure for the tax year '+lel.year+', which is the year your qualifying week ends in';
  var aweLine=month?'<b>Your pay as a weekly figure: '+gbp(awe)+'.</b> That is '+gbp(pay)+' a month × 12 ÷ 52, the way HMRC tells employers to do it.':'';
  if(awe<lel.gbp||tooNew){
    var why=[];
    if(aweLine)why.push(aweLine);
    if(awe<lel.gbp)why.push('<b>Average pay: too low, by our count.</b> You need to earn on average at least '+lelTxt+'. Yours is '+gbp(awe)+'.');
    why=why.concat(dates);why.push(jobLine);
    why.push('<b>Your employer decides, not this page.</b> If they say no, GOV.UK says they must give you form SMP1, explaining why, within 7 days of making their decision.');
    why.push('<b>You may be able to get '+MA+' instead.</b> GOV.UK gives it as £'+RATE.toFixed(2)+' a week or 90% of your average weekly earnings, whichever is less, for up to 39 weeks. You need to have been employed or self-employed for at least 26 of the 66 weeks before the baby is due, earning £30 a week or more in at least 13 of them. You can apply once you have been pregnant for 26 weeks.');
    why.push('<b>You can still take maternity leave.</b> GOV.UK says it does not matter how long you have been with your employer, how many hours you work or how much you get paid.');
    box('warn','It looks like you may not get statutory maternity pay from this employer',why);return;
  }
  var ninety=awe*PCT/100,flat=r2(ninety)>=RATE,lower=flat?RATE:ninety,first=ninety*W1,rest=lower*W2,total=first+rest,items=[];
  if(aweLine)items.push(aweLine);
  items.push('<b>First '+W1+' weeks: '+gbp(ninety)+' a week.</b> That is 90% of your average weekly pay of '+gbp(awe)+'. '+W1+' weeks is '+gbp(first)+'.');
  if(flat)items.push('<b>Next '+W2+' weeks: '+gbp(RATE)+' a week.</b> 90% of your average weekly pay is '+gbp(ninety)+', which is more than '+gbp(RATE)+', and the law pays whichever is lower. '+W2+' weeks is '+gbp(rest)+'.');
  else items.push('<b>Next '+W2+' weeks: '+gbp(ninety)+' a week.</b> 90% of your average weekly pay is lower than '+gbp(RATE)+', and the law pays whichever is lower. '+W2+' weeks is '+gbp(rest)+'.');
  items.push('<b>Average pay: high enough.</b> You need to earn on average at least '+lelTxt+'.');
  items=items.concat(dates);items.push(jobLine);
  items.push('<b>Tell your employer by '+nice(tell)+'.</b> GOV.UK says to tell them at least 15 weeks before your due date when the baby is due and when you want your leave to start. For the pay you must give at least 28 days\\' notice.');
  items.push('<b>The earliest your leave can usually start is '+nice(early)+',</b> 11 weeks before the week the baby is due. The pay usually starts when the leave does.');
  items.push('<b>Off work with a pregnancy-related illness on or after '+nice(four)+'?</b> GOV.UK says the pay then starts automatically. That is 4 weeks before the week the baby is due.');
  if(addDays(due,(W1+W2)*7)>=APRIL)items.push('<b>Weeks paid from April 2027 may be a little different.</b> '+gbp(RATE)+' is the figure for the year 2026 to 2027.'+(NEXT?' The government\\'s proposed figure for 2027 to 2028 is '+gbp(NEXT)+' a week. It is not final and the paper gives no start day, so this sum uses '+gbp(RATE)+' throughout.':' The pages we read give no figure for after that.'));
  items.push('<b>Tax and National Insurance</b> will be deducted, GOV.UK says. These figures are before tax.');
  items.push('<b>This is the legal minimum.</b> Your contract may give more. Check it for "enhanced" or "contractual" maternity pay.');
  items.push('<b>Your employer works out the real figure</b> from your actual payslips, and must confirm it within 28 days of your notice. If it is very different, ask how they worked it out.');
  box('','Statutory maternity pay: '+gbp(total)+'<br><span style="font-size:17px;font-weight:600">over '+(W1+W2)+' weeks, before tax</span>',items);
});
})();
"""
MATERNITY_JS = (MATERNITY_JS.replace("__RATE__", str(MP["standard_weekly_rate_gbp"]))
                .replace("__PCT__", str(MP["percent_of_average_weekly_earnings"]))
                .replace("__W1__", str(MP["weeks_at_90_percent"])).replace("__W2__", str(MP["weeks_at_lower_rate"]))
                .replace("__LELS__", json.dumps(MP_LELS))
                .replace("__NEXTLEL__", json.dumps(MP_NEXT_LEL)).replace("__NEXT__", json.dumps(MP_NEXT))
                .replace("__MINDUE__", MP["no_figures_for_babies_due_before"])
                .replace("__MAXDUE__", MP["no_figures_for_babies_due_after"])
                .replace("__PLANNER__", SRC["govuk_planner"]).replace("__MAURL__", SRC["govuk_ma_eligibility"]))

MP_NEXT_RATE_LI = (f'<li><b>From April 2027:</b> the government\'s <a href="{SRC["dwp_rates_2027"]}" rel="noopener">proposed rates for 2027 to 2028</a> '
                   f'give {MP_NEXT_TXT} a week. It is a proposal, and the paper does not give the day it starts.</li>') if MP_NEXT else ""
MP_NEXT_LEL_LI = (f'<li><b>From April 2027:</b> the government\'s proposed figure for 2027 to 2028 is £{MP_NEXT_LEL} a week. '
                  f'It would apply to a qualifying week that ends after 5 April 2027, which means babies due from about the middle of July 2027.</li>') if MP_NEXT_LEL else ""

g10 = f"""
<h1>Maternity pay calculator: how much statutory maternity pay will I get?</h1>
<p class="lead">Enter the date your baby is due and your average pay. See the legal minimum maternity pay week by week, your qualifying week, and the dates that matter. Free, in plain English, for employees and small employers. Uses the figures for 2026 to 2027.</p>
<dl class="facts">
<div><dt>First 6 weeks</dt><dd>90% of your average weekly pay</dd></div>
<div><dt>Next 33 weeks</dt><dd>{MP_RATE} a week, or 90% of your average weekly pay if that is lower</dd></div>
<div><dt>Paid for</dt><dd>Up to 39 weeks</dd></div>
<div><dt>Lowest average pay you need</dt><dd>{MP_LEL} a week</dd></div>
</dl>

<div class="card" id="maternity-pay-tool">
<h2 style="margin-top:0">Work out the maternity pay</h2>
<label for="mdue">The date your baby is due<span class="hint">The date on your MATB1 certificate, or the date your midwife or doctor gave you.</span></label>
<input type="date" id="mdue">
<label for="mfreq">How are you paid?</label>
<select id="mfreq">
<option value="week">Every week</option>
<option value="month">Every month</option>
</select>
<label for="mpay">Average pay before tax, in pounds<span class="hint" id="mpayhint">Add up the 8 weekly payslips before your qualifying week ends and divide by 8.</span></label>
<input type="number" id="mpay" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 450">
<label for="mstart">The day you started this job (you can leave this empty)<span class="hint">Used to check you have been with your employer long enough.</span></label>
<input type="date" id="mstart">
<button id="mgo" type="button">Show the maternity pay</button>
<div id="mout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>How much it is</h2>
<ul>
<li>GOV.UK says Statutory Maternity Pay is paid for <b>up to 39 weeks</b>.</li>
<li><b>The first 6 weeks:</b> 90% of your average weekly earnings, before tax. There is no upper limit on this part.</li>
<li><b>The next 33 weeks:</b> {MP_RATE} a week, or 90% of your average weekly earnings, whichever is lower.</li>
<li>The Northern Ireland government's page gives {MP_RATE} as the standard rate for the year 2026 to 2027. HMRC says that rate applies from 5 April 2026.</li>
{MP_NEXT_RATE_LI}
<li>Maternity leave can last 52 weeks. Acas says an organisation does not have to provide maternity pay for the last 13 weeks.</li>
<li>GOV.UK says it is paid in the same way as your wages, for example monthly or weekly, and that tax and National Insurance will be deducted.</li>
<li><b>An example:</b> average weekly pay of £400. The first 6 weeks are £360 a week, which is £2,160. The next 33 weeks are {MP_RATE} a week, because that is lower than £360, which is £6,412.56. In all: £8,572.56 before tax.</li>
<li><b>An example on lower pay:</b> average weekly pay of £200. 90% is £180, which is lower than {MP_RATE}, so all 39 weeks are £180 a week. In all: £7,020 before tax.</li>
</ul>

<h2>Who gets it</h2>
<p>GOV.UK says that to qualify for Statutory Maternity Pay you must:</p>
<ul>
<li>earn on average at least <b>{MP_LEL} a week</b></li>
<li>give the correct notice and proof you are pregnant</li>
<li>have worked for your employer continuously for <b>at least 26 weeks</b> continuing into the "qualifying week", which is the 15th week before the week your baby is due</li>
</ul>
<ul>
<li>GOV.UK tells employers the employee must be on the payroll in the qualifying week.</li>
<li>Acas says you must be classed as employed for tax purposes. That includes anyone who has their tax paid automatically through PAYE, for example employees and agency workers.</li>
<li>Acas says workers who pay tax through self-assessment are not eligible. They may be able to get Maternity Allowance (see below).</li>
<li><b>More than one job?</b> Acas says you might be able to get statutory maternity pay from each employer, if you meet the conditions in each job.</li>
<li><b>Leaving the job after you qualify?</b> The Northern Ireland government's page says that once you have qualified, your employer must pay it even if you leave your job with them.</li>
</ul>

<h2>The qualifying week, and how long you need in the job</h2>
<ul>
<li>HMRC says the qualifying week is the 15th week, Sunday to Saturday, before the week the baby is due.</li>
<li>HMRC publishes a <a href="{SRC["govuk_smp_tables"]}" rel="noopener">table of dates</a>. For each week a baby is due it gives the qualifying week and the "latest start date for employment".</li>
<li><b>From HMRC's table:</b> a baby due in the week of Sunday 3 January 2027 has a qualifying week of 20 to 26 September 2026, and the job must have started by 4 April 2026.</li>
<li><b>Another row:</b> a baby due in the week of Sunday 4 April 2027 has a qualifying week of 20 to 26 December 2026, and the job must have started by 4 July 2026.</li>
<li>The calculator above gives the same dates as the 7 rows of the table we checked it against, for babies due from July 2026 to June 2027. It counts the same way for weeks the table does not reach yet.</li>
</ul>

<h2>The lowest average pay you need</h2>
<ul>
<li>GOV.UK's guide for employees says you must earn on average at least <b>{MP_LEL} a week</b>.</li>
<li>The Northern Ireland government's page says the figure was {MP_LEL_OLD} in the tax year 2025 to 2026 and is {MP_LEL} in 2026 to 2027.</li>
<li>It says the figure that applies to you is the one in force on the <b>Saturday at the end of your qualifying week</b>. HMRC says the same.</li>
<li>So {MP_LEL} applies when the qualifying week ends from 6 April 2026 to 5 April 2027. By our count that is babies due from 19 July 2026 to 17 July 2027.</li>
{MP_NEXT_LEL_LI}
<li>If your average pay is below the figure, you do not get Statutory Maternity Pay. You may get Maternity Allowance instead.</li>
</ul>

<h2>How average weekly pay is worked out</h2>
<ul>
<li>HMRC says your employer uses your earnings in a "relevant period", which is usually the 8 weeks before the qualifying week.</li>
<li>The period ends on the last normal payday on or before the Saturday of the qualifying week.</li>
<li>It starts the day after the last normal payday that falls at least 8 weeks before that.</li>
<li><b>Paid weekly:</b> add up the earnings paid in the period and divide by 8.</li>
<li><b>Paid monthly:</b> add up the earnings, divide by 2, multiply by 12, then divide by 52.</li>
<li>HMRC says not to round the answer up or down to whole pence.</li>
<li>It must include all earnings on which Class 1 National Insurance is due, or would be due if they were high enough.</li>
<li><b>Off sick in those weeks?</b> Acas warns that someone who is off sick may only receive statutory sick pay in the 8 weeks before the qualifying week. That lowers the average. Our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a> shows how much sick pay is.</li>
<li><b>A pay rise?</b> Acas says a pay rise could change how much someone gets once they are already on maternity leave. The Northern Ireland government's page says the employer must work the pay out again and pay any balance due.</li>
</ul>

<h2>When to tell your employer</h2>
<ul>
<li><b>At least 15 weeks before your due date,</b> GOV.UK says to tell your employer when the baby is due and when you want to start your maternity leave. They can ask for this in writing.</li>
<li>For your rights before the leave starts, such as paid time off for antenatal appointments, see our page on <a href="../pregnancy-at-work/">pregnancy at work</a>.</li>
<li>Your employer must write to you within 28 days confirming your start and end dates.</li>
<li><b>For the pay,</b> you must give at least 28 days' notice of the day you want it to start, in writing if they ask, and proof that you are pregnant.</li>
<li>Your employer must confirm within 28 days how much you will get and when it will start and stop.</li>
<li><b>Proof:</b> a letter from your doctor or midwife, or your MATB1 certificate. GOV.UK says doctors and midwives give this no more than 20 weeks before the due date.</li>
<li>Give the proof within 21 days of the day the pay starts, or as soon as possible if the baby is born early. GOV.UK says you will not get the pay if you do not give proof that the baby is due.</li>
<li>You do not need the proof for maternity leave itself.</li>
</ul>

<h2>When the pay starts</h2>
<ul>
<li>GOV.UK says it usually starts when you take your maternity leave.</li>
<li>Usually, the earliest you can start your leave is 11 weeks before the week the baby is due.</li>
<li>It starts automatically if you are off work for a pregnancy-related illness in the 4 weeks before the week, Sunday to Saturday, that your baby is due.</li>
<li>Leave starts the day after the birth if the baby is early.</li>
<li><b>Part weeks:</b> HMRC tells employers to divide the weekly rate by 7 and multiply by the number of days the pay is due in that week or month.</li>
</ul>

<h2>Maternity leave</h2>
<ul>
<li>GOV.UK says Statutory Maternity Leave is 52 weeks: 26 weeks of Ordinary Maternity Leave, then 26 weeks of Additional Maternity Leave.</li>
<li>Acas says employees who have had a baby can take up to 52 weeks. GOV.UK says you must take 2 weeks' leave after your baby is born, or 4 weeks if you work in a factory.</li>
<li>GOV.UK says that for leave it does not matter how long you have been with your employer, how many hours you work or how much you get paid. Acas says the right applies from the first day of work.</li>
<li>Leave is for employees. Acas says someone who does not have the legal status of employee can still stop working to care for their child.</li>
<li>To change the day you go back, you must give your employer at least 8 weeks' notice.</li>
<li>GOV.UK tells employers that employment rights, like the right to pay, holidays and returning to a job, are protected during maternity leave. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows the legal minimum holiday.</li>
</ul>

<h2>If the baby is born early, or dies</h2>
<p>GOV.UK says you can still get Statutory Maternity Leave and Statutory Maternity Pay if your baby:</p>
<ul>
<li>is born early</li>
<li>is stillborn after the start of your 24th week of pregnancy</li>
<li>dies after being born</li>
</ul>

<h2>If you do not qualify: Maternity Allowance</h2>
<ul>
<li>GOV.UK says your employer must give you <b>form SMP1</b>, explaining why you cannot get the pay, within 7 days of making their decision.</li>
<li>You may be eligible for <a href="{SRC["govuk_ma_eligibility"]}" rel="noopener">Maternity Allowance</a> instead. Acas says it is paid by the government.</li>
<li><b>How much:</b> GOV.UK gives {MP_RATE} a week or 90% of your average weekly earnings, whichever is less, for up to 39 weeks, if you are employed or have recently stopped working. For the self-employed it is between £27 and {MP_RATE} a week.</li>
<li><b>Who:</b> you must have been employed, or registered as self-employed, for at least 26 weeks in the 66 weeks before your baby is due, earning £30 a week or more in at least 13 of those weeks. The weeks do not have to be together.</li>
<li><b>When:</b> you can apply once you have been pregnant for 26 weeks. Payments can start any time between the 11th week before your baby is due and the day after the baby is born.</li>
<li><b>How:</b> with a Maternity Allowance (MA1) claim form. GOV.UK says to claim within 3 months of the start date.</li>
<li>GOV.UK also says you could get a £500 Sure Start Maternity Grant, usually if it is your first child.</li>
<li><b>Your partner</b> may be able to get paternity pay and leave. Our <a href="../paternity-pay-calculator/">paternity pay calculator</a> shows how much and who qualifies.</li>
<li><b>Sharing the leave:</b> if you end your maternity leave or pay early, the weeks left over may be shared with your partner. Our <a href="../shared-parental-leave-pay-calculator/">shared parental leave and pay calculator</a> shows how many weeks.</li>
<li><b>Adopting a child?</b> The weekly figures are the same, but the dates and the tests are different. See our <a href="../adoption-pay-leave-calculator/">adoption pay and leave calculator</a>.</li>
</ul>

{NEO_LINK}
<h2>Extra pay from your employer</h2>
<ul>
<li>Acas says some employers offer more than statutory maternity pay. This can be called "enhanced" or "contractual" maternity pay. For example, 26 weeks of full pay followed by 13 weeks of statutory maternity pay.</li>
<li><b>You never have to repay statutory maternity pay,</b> Acas says.</li>
<li>You might have to repay the enhanced part, the amount on top, if you do not return to work or leave shortly after. Acas says the contract must clearly explain when repayment is needed.</li>
</ul>

<h2>If you disagree, or your employer cannot pay</h2>
<ul>
<li>GOV.UK says that if you disagree about the amount, or your employer cannot pay, for example because they are insolvent, you should contact HMRC's Statutory Payment Disputes Team. The <a href="{SRC["govuk_smp_pay"]}" rel="noopener">GOV.UK pay page</a> links to it.</li>
<li>GOV.UK says you cannot get the pay if you go into police custody during your maternity pay period, and it will not restart when you are discharged.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>GOV.UK says you must get proof of the pregnancy before you pay. You do not have to pay if you have not received proof of the due date 13 weeks after the start date.</li>
<li>You can refuse to pay if the employee does not give the 28 days' notice and has no reasonable excuse.</li>
<li><b>Refusing pay:</b> give the employee form SMP1 within 7 days of your decision. They must get it within 28 days of their request for the pay or of the birth, whichever is earlier.</li>
<li><b>Getting the money back:</b> GOV.UK says you can usually reclaim 92% of the statutory amount, and may be able to reclaim 109% if you qualify for Small Employers' Relief. HMRC's rates for 2026 to 2027 put the line at £45,000 of Class 1 National Insurance in the previous tax year: above it 92%, at or below it 109%.</li>
<li>GOV.UK says you can apply for an advance if you cannot afford the payments.</li>
<li><b>Records:</b> keep proof of the pregnancy, the date the pay began, the payments and their dates, what you reclaimed, and any weeks you did not pay and why. Keep them for 3 years from the end of the tax year they relate to.</li>
<li>GOV.UK has <a href="https://www.gov.uk/maternity-paternity-calculator" rel="noopener">its own calculator for employers</a>. It says agency workers, directors and people who work in education have different rules, which this page does not cover.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{MP_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{MP_NOT}
</ul>
"""
faq10 = [
    ("How much is statutory maternity pay in 2026 and 2027?",
     f"GOV.UK says it is 90% of your average weekly earnings, before tax, for the first 6 weeks, then {MP_RATE} a week or 90% of your average weekly earnings, whichever is lower, for the next 33 weeks. {MP_RATE} is the figure for the year 2026 to 2027."
     + (f" The government's proposed figure for 2027 to 2028 is {MP_NEXT_TXT} a week." if MP_NEXT else "")),
    ("How long is statutory maternity pay paid for?",
     "Up to 39 weeks, GOV.UK says. Statutory Maternity Leave can last 52 weeks, so if you take all of it the last 13 weeks are unpaid unless your employer offers more."),
    ("How long do I need to have worked to get maternity pay?",
     "GOV.UK says you must have worked for your employer continuously for at least 26 weeks continuing into the qualifying week, which is the 15th week before the week your baby is due. HMRC's table of dates gives the latest start date for each week. For example, for a baby due in the week of 3 January 2027 the job must have started by 4 April 2026."),
    ("How much do I need to earn to get statutory maternity pay?",
     f"On average at least {MP_LEL} a week, GOV.UK says. That is the figure for the tax year 2026 to 2027. The Northern Ireland government's page says the figure that applies is the one in force on the Saturday at the end of your qualifying week."),
    ("What is the qualifying week for maternity pay?",
     "HMRC says it is the 15th week, Sunday to Saturday, before the week the baby is due. For a baby due in the week of Sunday 4 April 2027, HMRC's table gives a qualifying week of 20 to 26 December 2026."),
    ("Is tax taken off maternity pay?",
     "Yes. GOV.UK says Statutory Maternity Pay is paid in the same way as your wages, and that tax and National Insurance will be deducted."),
    ("What if I do not qualify for statutory maternity pay?",
     f"GOV.UK says your employer must give you form SMP1 within 7 days of their decision, explaining why. You may be able to get Maternity Allowance instead: {MP_RATE} a week or 90% of your average weekly earnings, whichever is less, for up to 39 weeks, if you were employed for at least 26 of the 66 weeks before the baby is due and earned £30 a week or more in at least 13 of them."),
    ("Do I have to pay maternity pay back if I do not go back to work?",
     "Acas says you never have to repay statutory maternity pay. You might have to repay enhanced maternity pay, the amount your employer paid on top, and the contract must clearly explain when repayment is needed."),
]
guide("maternity-pay-calculator/",
      "Maternity pay calculator UK 2026 to 2027: how much SMP will I get?",
      f"Free UK statutory maternity pay (SMP) calculator. Enter your due date and pay to see your SMP: 90% of average pay for 6 weeks, then {MP_RATE} a week for 33 weeks. With your qualifying week and key dates.",
      g10, faq10,
      ["govuk_smp_pay", "govuk_smp_eligibility", "govuk_smp_leave", "govuk_smp_claim", "govuk_employers_smp",
       "govuk_employers_smp_eligibility", "govuk_smp_manual", "govuk_smp_tables", "govuk_employer_rates"]
      + (["dwp_rates_2027"] if MP_NEXT else []) +
      ["govuk_ma_get", "govuk_ma_eligibility", "acas_maternity_pay", "acas_maternity_leave", "nidirect_smp"],
      MATERNITY_JS)

# ---------- Guide 11: paternity pay calculator ----------
# How the calculator counts (every rule is on an official page, see "paternity_pay" in facts.json):
#  - The week the baby is due runs Sunday to Saturday. The qualifying week starts 15 weeks before that Sunday.
#  - The latest day the job could have started, for the pay, is 25 weeks before the Saturday of the qualifying week.
#    Both match every row read from HMRC's paternity pay table of dates for 2026 (table_rows_the_tool_matches).
#  - Average weekly pay: a weekly figure as entered, a monthly figure times 12 divided by 52. That is HMRC's method
#    for maternity pay; the paternity pages read do not give one, and the page says so.
#  - Each week is the standard weekly rate or 90% of the average, whichever is lower. Up to 2 weeks.
#  - The leave needs no time in the job (from 6 April 2026), so a "no" on the pay still shows the leave.
#  - Figures only for babies due from 19 July 2026 to 17 July 2027, where the qualifying week ends in the tax year
#    2026 to 2027 and the lowest average pay is the one read. The paternity pages do not say which date decides it.
#  - The day to tell the employer by is 15 weeks before the due date (GOV.UK), which is never later than Acas's
#    "before the end of the qualifying week". The "52 weeks after" day is a guide: the pages do not count it to the day.
PP = facts["paternity_pay"]
PP_RATE = f'£{PP["standard_weekly_rate_gbp"]:,.2f}'
PP_LEL = f'£{PP["lowest_average_weekly_pay_gbp"]}'
PP_TWO = f'£{PP["standard_weekly_rate_gbp"] * 2:,.2f}'
PP_NEXT_SMP = PP.get("proposed_next_rate_for_maternity_pay_gbp")
PP_NOT = "\n".join(f"<li>{x}</li>" for x in PP["official_pages_do_not_say"])
PP_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in PP["where_the_pages_differ"])

PATERNITY_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var RATE=__RATE__,PCT=__PCT__,LEL=__LEL__;
var MINDUE=parseDay('__MINDUE__'),MAXDUE=parseDay('__MAXDUE__'),RATEEND=parseDay('__RATEEND__');
var GOVUK='<a href="__GOVUK__" rel="noopener">GOV.UK</a>';
function r2(n){return Math.round((n+1e-9)*100)/100;}
function gbp(n){return '£'+r2(n).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('pout').innerHTML=h+'</div>';$('pout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function hint(){
  var m=$('pfreq').value==='month';
  $('ppayhint').textContent=m?'Your usual monthly pay before tax. Your employer uses the pay in about the 8 weeks up to the qualifying week.':'Your usual weekly pay before tax. Your employer uses the pay in about the 8 weeks up to the qualifying week.';
  $('ppay').placeholder=m?'e.g. 2000':'e.g. 450';
}
$('pfreq').addEventListener('change',hint);hint();
$('pgo').addEventListener('click',function(){
  var due=parseDay($('pdue').value),month=$('pfreq').value==='month',pay=parseFloat($('ppay').value),start=parseDay($('pstart').value);
  var leave='<b>The leave is a separate right.</b> GOV.UK says an employee is eligible for Paternity Leave from the first day of employment: 1 or 2 weeks, after the birth. See "Who gets the leave" below.';
  if(!due){box('warn','Please enter the date the baby is due.');return;}
  if(due<MINDUE){box('warn','This calculator gives figures for babies due from 19 July 2026',['For a baby due earlier, the lowest average pay you need may be an older figure. Ask your employer how they worked your pay out, or see '+GOVUK+'.',leave]);return;}
  if(due>MAXDUE){box('warn','This calculator gives figures for babies due up to 17 July 2027',['For a baby due later, the lowest average pay you need is not final yet. The figures change each April. Please also check the date.',leave]);return;}
  if(isNaN(pay)||pay<=0){box('warn','Please enter your average pay before tax.');return;}
  if($('pstart').value&&!start){box('warn','Please check the day you started the job, or leave it empty.');return;}
  var ewc=addDays(due,-due.getUTCDay()),ewcEnd=addDays(ewc,6),qw=addDays(ewc,-105),qwEnd=addDays(qw,6);
  var latest=addDays(qwEnd,-175),tell=addDays(due,-105),last=addDays(due,364);
  var awe=month?pay*12/52:pay;
  var dates=[];
  dates.push('<b>The week the baby is due:</b> '+nice(ewc)+' to '+nice(ewcEnd)+'. HMRC counts in weeks that run Sunday to Saturday.');
  dates.push('<b>The "qualifying week":</b> '+nice(qw)+' to '+nice(qwEnd)+'. It is the 15th week before the week the baby is due.');
  var jobLine;
  if(!start)jobLine='<b>Time in the job, for the pay:</b> you must have been employed continuously for at least 26 weeks up to the end of any day in the qualifying week. Counted the way HMRC\\'s table of dates counts, the job must have started on or before <b>'+nice(latest)+'</b>.';
  else if(start<=latest)jobLine='<b>Time in the job, for the pay: long enough, by our count.</b> You started on '+nice(start)+'. Counted the way HMRC\\'s table of dates counts, the job had to start on or before '+nice(latest)+'.';
  else jobLine='<b>Time in the job, for the pay: not long enough, by our count.</b> You started on '+nice(start)+'. Counted the way HMRC\\'s table of dates counts, the job had to start on or before '+nice(latest)+'.';
  var tooNew=start&&start>latest;
  var aweLine=month?'<b>Your pay as a weekly figure: '+gbp(awe)+'.</b> That is '+gbp(pay)+' a month × 12 ÷ 52, the way HMRC tells employers to do it for maternity pay. The paternity pages we read do not give the sum, so treat it as a guide.':'';
  var tellLine='<b>Tell your employer the due date by '+nice(tell)+'.</b> GOV.UK says at least 15 weeks before the baby is expected. Acas says before the end of the qualifying week.';
  var noticeLine='<b>Give at least 28 days\\' notice</b> of when you want each week of leave to start and whether you want 1 or 2 weeks. You can give a general time, such as the day of the birth or one week after.';
  var lastLine='<b>Take the leave within 52 weeks of the birth.</b> If the baby is born on the due date, that is up to about '+nice(last)+'. The official pages do not count it to the day, so do not leave it to the last week. The leave cannot start before the birth.';
  if(awe<LEL||tooNew){
    var why=[];
    if(aweLine)why.push(aweLine);
    if(awe<LEL)why.push('<b>Average pay: too low, by our count.</b> GOV.UK says you must earn an average of at least '+gbp(LEL)+' a week before tax. Yours is '+gbp(awe)+'.');
    why=why.concat(dates);why.push(jobLine);
    why.push('<b>You can still take paternity leave, if you are an employee.</b> GOV.UK says you are eligible for Paternity Leave from the first day of employment. Since 6 April 2026 there is no minimum time in the job for the leave. It is unpaid by law if you do not qualify for the pay, so check your contract for "enhanced" or "contractual" paternity pay.');
    why.push('<b>Your employer decides, not this page.</b> GOV.UK says your employer must tell you within 28 days if you do not qualify and why, using form SPP1.');
    why.push(tellLine);why.push(noticeLine);why.push(lastLine);
    box('warn','It looks like you may not get statutory paternity pay from this employer',why);return;
  }
  var ninety=awe*PCT/100,flat=r2(ninety)>=RATE,week=flat?RATE:ninety,items=[];
  if(aweLine)items.push(aweLine);
  if(flat)items.push('<b>Each week: '+gbp(RATE)+'.</b> 90% of your average weekly pay is '+gbp(ninety)+', which is more than '+gbp(RATE)+', and the law pays whichever is lower.');
  else items.push('<b>Each week: '+gbp(ninety)+'.</b> That is 90% of your average weekly pay of '+gbp(awe)+'. It is lower than '+gbp(RATE)+', and the law pays whichever is lower.');
  items.push('<b>1 week is '+gbp(week)+'. 2 weeks is '+gbp(week*2)+'.</b> You can take 1 or 2 weeks, together or as 2 separate weeks.');
  items.push('<b>Average pay: high enough.</b> GOV.UK says you must earn an average of at least '+gbp(LEL)+' a week before tax.');
  items=items.concat(dates);items.push(jobLine);
  items.push('<b>You must still be employed by this employer on the day the baby is born</b> to get the pay, GOV.UK says.');
  items.push(tellLine);items.push(noticeLine);items.push(lastLine);
  if(due>RATEEND)items.push('<b>Your weeks will fall after 5 April 2027, so the weekly figure may be a little different.</b> '+gbp(RATE)+' is the figure for 6 April 2026 to 5 April 2027. The figure for the next year is not final, so this sum uses '+gbp(RATE)+'.');
  else items.push('<b>Weeks taken after 5 April 2027 may be paid at a slightly different figure.</b> '+gbp(RATE)+' is the figure for 6 April 2026 to 5 April 2027, and the figure for the next year is not final.');
  items.push('<b>Tax and National Insurance</b> will be deducted, GOV.UK says. These figures are before tax.');
  items.push('<b>This is the legal minimum.</b> Your contract may give more. Check it for "enhanced" or "contractual" paternity pay.');
  items.push('<b>Your employer works out the real figure</b> from your actual payslips, and must confirm the start and end dates of the pay when you claim it. If it is very different, ask how they worked it out.');
  box('','Statutory paternity pay: '+gbp(week)+' a week<br><span style="font-size:17px;font-weight:600">'+gbp(week*2)+' for 2 weeks, before tax</span>',items);
});
})();
"""
PATERNITY_JS = (PATERNITY_JS.replace("__RATE__", str(PP["standard_weekly_rate_gbp"]))
                .replace("__PCT__", str(PP["percent_of_average_weekly_earnings"]))
                .replace("__LEL__", str(PP["lowest_average_weekly_pay_gbp"]))
                .replace("__MINDUE__", PP["no_figures_for_babies_due_before"])
                .replace("__MAXDUE__", PP["no_figures_for_babies_due_after"])
                .replace("__RATEEND__", PP["rate_applies_to"])
                .replace("__GOVUK__", SRC["govuk_spp_eligibility"]))

PP_NEXT_LI = (f'<li><b>From April 2027:</b> the figure changes each April. The government\'s <a href="{SRC["dwp_rates_2027"]}" rel="noopener">proposed rates for 2027 to 2028</a> '
              f'give £{PP_NEXT_SMP:,.2f} a week for maternity pay. We could not read the paternity pay line of that paper word for word today, so we give no proposed figure for paternity pay.</li>') if PP_NEXT_SMP else ""

g11 = f"""
<h1>Paternity pay calculator: how much statutory paternity pay will I get?</h1>
<p class="lead">Enter the date the baby is due and your average pay. See the legal minimum paternity pay for 1 or 2 weeks, whether you have been in the job long enough, and the dates that matter. Free, in plain English, for fathers, partners and small employers. Uses the figures for 2026 to 2027. The calculator is for births: the rules for <a href="#adoption">adoption and surrogacy</a> are further down.</p>
<dl class="facts">
<div><dt>Each week</dt><dd>{PP_RATE}, or 90% of your average weekly pay if that is lower</dd></div>
<div><dt>Paid for</dt><dd>Up to 2 weeks</dd></div>
<div><dt>Lowest average pay you need</dt><dd>{PP_LEL} a week</dd></div>
<div><dt>Time in the job</dt><dd>26 weeks for the pay. None for the leave, since 6 April 2026</dd></div>
</dl>

<div class="card" id="paternity-pay-tool">
<h2 style="margin-top:0">Work out the paternity pay</h2>
<label for="pdue">The date the baby is due<span class="hint">The date the midwife or doctor gave. Use the due date even if the baby has already been born.</span></label>
<input type="date" id="pdue">
<label for="pfreq">How are you paid?</label>
<select id="pfreq">
<option value="week">Every week</option>
<option value="month">Every month</option>
</select>
<label for="ppay">Average pay before tax, in pounds<span class="hint" id="ppayhint">Your usual weekly pay before tax.</span></label>
<input type="number" id="ppay" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 450">
<label for="pstart">The day you started this job (you can leave this empty)<span class="hint">Used to check you have been with your employer long enough for the pay.</span></label>
<input type="date" id="pstart">
<button id="pgo" type="button">Show the paternity pay</button>
<div id="pout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>How much it is</h2>
<ul>
<li>GOV.UK says the statutory weekly rate of Paternity Pay is <b>{PP_RATE}, or 90% of your average weekly earnings, whichever is lower</b>.</li>
<li>Acas says statutory paternity pay is for <b>up to 2 weeks</b>.</li>
<li>HMRC's rates for employers give {PP_RATE} for the year 6 April 2026 to 5 April 2027.</li>
{PP_NEXT_LI}
<li>GOV.UK says the money is paid in the same way as your wages, for example monthly or weekly, usually while you are on leave. Tax and National Insurance will be deducted.</li>
<li><b>An example:</b> average weekly pay of £400. 90% is £360, which is more than {PP_RATE}, so each week is {PP_RATE}. Two weeks is {PP_TWO} before tax.</li>
<li><b>An example on lower pay:</b> average weekly pay of £200. 90% is £180, which is lower than {PP_RATE}, so each week is £180. Two weeks is £360 before tax.</li>
</ul>

<h2>Who gets the pay</h2>
<p>GOV.UK says that to get Paternity Pay you must:</p>
<ul>
<li>be employed by your employer up to the date of birth</li>
<li>earn an average of at least <b>{PP_LEL} a week</b> before tax</li>
<li>give the correct notice</li>
<li>have been continuously employed by your employer for <b>at least 26 weeks</b> up to the end of any day in the "qualifying week", which is the 15th week before the baby is due</li>
</ul>
<p>You must also be taking the time off to look after the child, and be one of these:</p>
<ul>
<li>the father</li>
<li>the husband or partner of the mother, which includes same-sex partners</li>
<li>the intended parent, if you are having a baby through a surrogacy arrangement</li>
</ul>
<ul>
<li>GOV.UK tells employers the person must be on the payroll, and earn at least {PP_LEL} a week before tax in an 8-week "relevant period".</li>
<li>Acas puts it as earning on average at least {PP_LEL} a week over the 8-week period ending with any day in the qualifying week.</li>
<li><b>Born early?</b> GOV.UK tells employers the employee is still eligible for the pay if they would have worked continuously for at least 26 weeks by the qualifying week.</li>
<li>GOV.UK says "you may not get both leave and pay". The two have different conditions.</li>
</ul>

<h2>Who gets the leave: a right from your first day</h2>
<ul>
<li>GOV.UK says: "You're eligible for Paternity Leave from the first day of employment."</li>
<li><b>This changed on 6 April 2026.</b> Acas says that before then, employees had to work for their employer for 26 weeks before they were eligible.</li>
<li><b>The pay did not change.</b> The government's factsheet says the 26-week qualifying period for Paternity Pay is unchanged.</li>
<li>So someone who is new in a job can take the leave, but it is unpaid by law unless they meet the conditions for the pay or their contract gives more.</li>
<li>You must be an employee and give the correct notice. Acas says anyone with the legal status of "worker" is not entitled to statutory paternity leave.</li>
<li>Acas says someone who works through an agency might have the legal status of either an employee or a worker.</li>
<li>Just started a job? Our guide to <a href="../first-six-months-in-a-job/">your rights in the first 6 months of a job</a> covers what else you have from day one.</li>
</ul>

<h2>The qualifying week, and how long you need in the job for the pay</h2>
<ul>
<li>GOV.UK says the qualifying week is the 15th week before the baby is due.</li>
<li>HMRC publishes a <a href="{SRC["govuk_spp_tables"]}" rel="noopener">table of dates</a>. For each week a baby is due, Sunday to Saturday, it gives the qualifying week and the "latest start date for employment".</li>
<li><b>From HMRC's table:</b> a baby due in the week of Sunday 3 January 2027 has a qualifying week of 20 to 26 September 2026, and the job must have started by 4 April 2026.</li>
<li><b>Another row:</b> a baby due in the week of Sunday 4 April 2027 has a qualifying week of 20 to 26 December 2026, and the job must have started by 4 July 2026.</li>
<li>The calculator above gives the same dates as the 6 rows of the table we checked it against, for babies due from July 2026 to June 2027. Its way of counting also matches the 3 earlier rows we read. It counts the same way for the few weeks after the table ends.</li>
</ul>

<h2>How much leave, and when you can take it</h2>
<ul>
<li>GOV.UK says you can take <b>up to 2 weeks'</b> leave. You can take both weeks together, or take them separately in one-week blocks.</li>
<li>A week of Paternity Leave is the same number of days that you normally work in a week.</li>
<li>You get the same amount of leave even if you have more than one child, for example twins.</li>
<li><b>The leave cannot start before the birth.</b></li>
<li><b>It must end within 52 weeks of the baby's birth,</b> or of the due date if the baby is early.</li>
<li>GOV.UK tells employers the start must be the actual date of birth, a set number of days after the birth, or a set date which is after the date of birth.</li>
<li>GOV.UK says you can take Paternity Leave and Shared Parental Leave in any order. Acas says the rule against taking paternity leave after shared parental leave was removed from 6 April 2026. Our <a href="../shared-parental-leave-pay-calculator/">shared parental leave and pay calculator</a> shows how many weeks can be shared.</li>
<li>Unpaid parental leave is a separate right: up to 18 weeks for each child before the child turns 18. See our <a href="../unpaid-parental-leave/">guide to unpaid parental leave</a>.</li>
</ul>

<h2>When to tell your employer</h2>
<ul>
<li><b>The due date:</b> GOV.UK says you must tell your employer the baby's due date at least 15 weeks before the baby is expected.</li>
<li>You can do this with the online form on GOV.UK, which used to be called form SC3. You fill it in, then download or print it and send it to your employer. If your employer has their own form, use that instead.</li>
<li><b>The dates of your leave:</b> at least 28 days before you want to take the leave, you must tell your employer when you want it to start and whether you want 1 or 2 weeks.</li>
<li>You do not have to give a precise date. GOV.UK says you can give a general time, such as the day of the birth or one week after.</li>
<li>Acas says the 28 days' notice is needed before each period of leave.</li>
<li><b>To change the date,</b> you must give your employer 28 days' notice.</li>
<li>Acas says that if the baby is born late, you must tell your employer the new start date as soon as you can.</li>
<li>GOV.UK tells employers that notice does not have to be in writing unless they ask for it.</li>
<li>Acas says you must also confirm in writing that you are the father or the partner, and that you will use the leave to care for the child or the child's mother.</li>
<li><b>Told them late?</b> GOV.UK tells employers they can delay the start of the leave or pay if the employee has no reasonable excuse for giving the wrong amount of notice. To do that they must write within 28 days of the leave request.</li>
</ul>

<h2>If you do not qualify for the pay</h2>
<ul>
<li>GOV.UK says your employer must tell you within 28 days if you do not qualify and why, using <b>form SPP1</b>.</li>
<li>You can ask for a written statement explaining the decision. GOV.UK tells employers to give it within a reasonable time, for example 7 working days.</li>
<li>If you are an employee you can still take the leave. It is unpaid by law unless your contract gives more.</li>
<li>The pages we read do not name another payment for partners who do not qualify. For the mother's side, see our <a href="../maternity-pay-calculator/">maternity pay calculator</a>, which covers Maternity Allowance.</li>
</ul>

<h2>Time off for antenatal appointments</h2>
<ul>
<li>GOV.UK says you can take unpaid leave to go with a pregnant woman to <b>2 antenatal appointments</b>. It lists who can. Acas says it is for an employee who will be taking statutory paternity leave, and its list includes the partner of someone who is pregnant.</li>
<li>You can take up to 6 and a half hours for each appointment. Your employer can choose to give you longer.</li>
<li>Acas says this time includes travel to and from the appointment, and that there is no legal right to be paid for it.</li>
<li>GOV.UK says a permanent employee can apply straight away. An agency worker needs to have been doing a job for 12 weeks first.</li>
</ul>

<h2>Your rights while you are on leave</h2>
<ul>
<li>GOV.UK says your employment rights are protected while on paternity leave. That includes your right to pay rises, to build up holiday and to return to work.</li>
<li>Acas says employees still build up their usual holiday during statutory paternity leave. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows the legal minimum.</li>
<li>Acas says that when an employee returns, by law their job and its terms must remain the same.</li>
<li>Acas says anyone taking paternity leave is protected by law against "detriment" and unfair dismissal.</li>
<li>If an employee is dismissed because they are on paternity leave, Acas says it is "automatically unfair", and they can claim regardless of how long they have worked for their employer.</li>
<li>If that has happened to you, time limits apply. See our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2>If the baby is stillborn or dies</h2>
<p>GOV.UK says you can still get Paternity Pay and Leave if your baby is:</p>
<ul>
<li>stillborn from 24 weeks of pregnancy</li>
<li>born alive at any point during the pregnancy</li>
</ul>
<ul>
<li>You can take any leave you booked before losing the baby. If you still have leave left to book, you must do this within 8 weeks of the death.</li>
<li>GOV.UK says you may also be eligible for Statutory Parental Bereavement Pay and Leave.</li>
<li>Acas says employees are not entitled to statutory paternity leave after a miscarriage.</li>
<li><b>If the mother dies:</b> "bereaved partner's paternity leave" gives eligible fathers and partners up to 52 weeks' unpaid leave in the child's first year. See our <a href="../bereaved-partners-paternity-leave/">guide to bereaved partner's paternity leave</a>.</li>
</ul>

<h2 id="adoption">If you are adopting, or having a baby through a surrogate</h2>
<p>We read these rules on GOV.UK on 1 December 2026: the <a href="{SRC["govuk_spp_adoption"]}" rel="noopener">adoption and surrogacy part</a> of the guide for employees, and the <a href="{SRC["govuk_employers_spp_adoption"]}" rel="noopener">adoption part</a> of the guide for employers. The weekly pay is the same as for a birth: {PP_RATE} or 90% of your average weekly earnings, whichever is lower, for 1 or 2 weeks.</p>
<h3>Adoption</h3>
<ul>
<li><b>Who:</b> GOV.UK describes the person as the "co-adopter or partner" of the person matched with the child.</li>
<li><b>The leave</b> is a right from your first day in the job, as it is for a birth.</li>
<li><b>The pay</b> needs at least 26 weeks with your employer by the end of the qualifying week. For an adoption in the UK that is the week you are matched with the child. For an adoption from overseas it is the week the child enters the UK, or the week you want your pay or leave to start.</li>
<li>For the pay, the employer guide says you must also confirm in writing that you intend to claim Statutory Paternity Pay and are not already claiming Statutory Adoption Pay.</li>
<li><b>When the leave can start:</b> on the date of placement, or an agreed number of days after it. For an adoption from overseas, on the date the child arrives in England, Scotland or Wales, or an agreed number of days after that.</li>
<li><b>When it must be finished:</b> within 52 weeks of the placement, or of the child's arrival for an adoption from overseas.</li>
<li><b>Claiming:</b> GOV.UK says to claim within 7 days of your co-adopter or partner being matched with a child. If you take your 2 weeks separately, it says at least 28 days before the second week. You use GOV.UK's online form, or your employer's own version, and give your employer a copy.</li>
<li><b>Adopting from overseas:</b> GOV.UK says the notice period is different and is explained in the online form. The page does not give it.</li>
<li><b>Proof:</b> the employer guide says you must give proof of adoption to qualify for the pay, such as a letter from the adoption agency or the matching certificate. Proof is not needed for the leave unless your employer asks for it.</li>
<li><b>Changing the start date:</b> 28 days' notice.</li>
</ul>
<h3>Surrogacy</h3>
<ul>
<li><b>Who:</b> GOV.UK says you must be in a couple and be responsible for the child with your partner.</li>
<li><b>The pay</b> needs 26 weeks with your employer by the qualifying week, which is the 15th week before the baby is due. That is the same week as for a birth, so the qualifying week the calculator shows applies.</li>
<li><b>Telling your employer:</b> at least 15 weeks before the baby is due. To get the pay you must do this in writing.</li>
<li><b>Claiming:</b> GOV.UK says to claim within 28 days, or as soon as you are reasonably able, before you want your leave or pay to start.</li>
<li>You must also confirm in writing that you intend to apply for a parental order in the 6 months after the child's birth, and that you expect the court to give you that order.</li>
<li><b>When the leave can start:</b> the date the child is born (or the day after if you are working that day), or a date you choose after the birth. It must end within 52 weeks of the child's birth.</li>
<li>The employer guide says an intended parent can take unpaid time off to go to 2 antenatal appointments, of up to 6 and a half hours each.</li>
</ul>
<h3>What those pages do not say</h3>
<ul>
<li>Whether someone who has taken adoption leave or shared parental leave can still take paternity leave.</li>
<li>The period your average pay is worked out over in an adoption.</li>
<li><b>The calculator on this page counts from a due date.</b> For an adoption the test is tied to the week you were matched, so use the weekly pay it shows but not its dates. See also our <a href="../adoption-pay-leave-calculator/">adoption pay and leave calculator</a>.</li>
</ul>

{NEO_LINK}
<h2>Extra pay from your employer</h2>
<ul>
<li>GOV.UK says you could get more pay if your employer has a company paternity scheme. They cannot offer you less than the statutory amounts.</li>
<li>Acas says this can be called "enhanced" or "contractual" paternity pay.</li>
<li>Acas says that if you received enhanced or contractual paternity pay, your contract might say you must pay it back.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>GOV.UK says employees are eligible for Paternity Leave from their first day of employment. The 26 weeks and the {PP_LEL} a week apply to Paternity Pay only.</li>
<li><b>Refusing pay:</b> send the employee form SPP1 within 28 days of their pay request, and keep a copy.</li>
<li><b>Getting the money back:</b> GOV.UK says you can usually reclaim 92% of the statutory amount, and may be able to reclaim 109% if you qualify for Small Employers' Relief. HMRC's rates for 2026 to 2027 put the line at £45,000 of Class 1 National Insurance in the previous tax year: above it 92%, at or below it 109%.</li>
<li>GOV.UK says you can apply for an advance if you cannot afford the payments, and that you still have to pay Statutory Paternity Pay even if you stop trading.</li>
<li><b>Records:</b> keep the date the pay started, the payments and their dates, what you reclaimed, and any weeks you did not pay and why. Keep them for 3 years from the end of the tax year they relate to.</li>
<li>GOV.UK has <a href="https://www.gov.uk/maternity-paternity-calculator" rel="noopener">its own calculator for employers</a>.</li>
</ul>

<h2>Northern Ireland is different</h2>
<ul>
<li>GOV.UK says there are different rules if you live in Northern Ireland.</li>
<li>The Northern Ireland government's page gives the same pay figures: {PP_RATE} or 90% of average weekly earnings if that is less, and average pay of at least {PP_LEL} a week.</li>
<li>But it says that to qualify for paternity <b>leave</b> there you must have been working with your employer for at least 26 weeks by the end of the 15th week before the week the baby is due.</li>
<li>It says that if you take two weeks, you must take consecutive weeks, and the leave has to finish within 56 days of the baby's birth.</li>
<li>If you work in Northern Ireland, use <a href="{SRC["nidirect_paternity_leave"]}" rel="noopener">its page</a>, not this one.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{PP_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{PP_NOT}
</ul>
"""
faq11 = [
    ("How much is statutory paternity pay in 2026 and 2027?",
     f"GOV.UK says the statutory weekly rate of Paternity Pay is {PP_RATE}, or 90% of your average weekly earnings, whichever is lower. It is paid for up to 2 weeks. HMRC gives {PP_RATE} as the figure for 6 April 2026 to 5 April 2027."),
    ("How long is paternity leave?",
     "GOV.UK says you can take up to 2 weeks' leave. You can take both weeks together or take them separately in one-week blocks. The amount is the same even if you have more than one child, for example twins."),
    ("Do I need to have worked for 26 weeks to take paternity leave?",
     "Not for the leave. GOV.UK says you are eligible for Paternity Leave from the first day of employment. Acas says this started on 6 April 2026, and that before then employees had to work for their employer for 26 weeks. The 26 weeks still applies to Paternity Pay."),
    ("How long do I need to have worked to get paternity pay?",
     "GOV.UK says you must have been continuously employed by your employer for at least 26 weeks up to the end of any day in the qualifying week, which is the 15th week before the baby is due. HMRC's table of dates gives the latest start date for each week. For example, for a baby due in the week of 3 January 2027 the job must have started by 4 April 2026."),
    ("How much do I need to earn to get statutory paternity pay?",
     f"An average of at least {PP_LEL} a week before tax, GOV.UK says. Acas says this is counted over the 8-week period ending with any day in the qualifying week."),
    ("When can I take paternity leave?",
     "GOV.UK says the leave cannot start before the birth, and must end within 52 weeks of the baby's birth, or of the due date if the baby is early."),
    ("When do I have to tell my employer about paternity leave?",
     "GOV.UK says you must tell your employer the baby's due date at least 15 weeks before the baby is expected. At least 28 days before you want to take the leave, you must tell them when you want it to start and whether you want 1 or 2 weeks."),
    ("Is tax taken off paternity pay?",
     "Yes. GOV.UK says the money is paid in the same way as your wages, and that tax and National Insurance will be deducted."),
]
guide("paternity-pay-calculator/",
      "Paternity pay calculator UK 2026 to 2027: how much SPP will I get?",
      f"Free UK statutory paternity pay (SPP) calculator. Enter the due date and your pay to see your paternity pay: {PP_RATE} a week or 90% of average pay, for up to 2 weeks. With the 26-week test and key dates.",
      g11, faq11,
      ["govuk_spp", "govuk_spp_leave", "govuk_spp_pay", "govuk_spp_eligibility", "govuk_spp_claim", "govuk_employers_spp",
       "govuk_employers_spp_eligibility", "govuk_employers_spp_notice", "govuk_employers_spp_refuse",
       "govuk_employers_spp_records", "govuk_employers_spp_help", "govuk_spp_tables", "govuk_employer_rates",
       "govuk_paternity_factsheet"]
      + (["dwp_rates_2027"] if PP_NEXT_SMP else []) +
      ["acas_paternity", "acas_paternity_taking", "acas_paternity_pay", "acas_paternity_appointments",
       "acas_paternity_return", "acas_paternity_news", "acas_era", "nidirect_spp", "nidirect_paternity_leave"],
      PATERNITY_JS)

# ---------- Guide 12: holiday pay calculator ----------
# How the calculator counts (every rule is on an official page, see "holiday_pay" in facts.json):
#  - Same hours and pay each week: a week of holiday is a week's pay (GOV.UK table, Acas £500 example).
#  - Pay or hours that change: total pay in the paid weeks counted, divided by the number of those weeks
#    (52, or the full weeks worked if fewer). GOV.UK and Acas give the rules on which weeks to count.
#  - Holiday pay = the week's pay x the weeks of holiday. Exact figures, rounded to the penny at the end only,
#    as GOV.UK's 2020 guidance says. This matches its leaving example (£652.09).
#  - Holiday in days is turned into weeks by dividing by the days worked each week. That is our own sum:
#    the official pages give none for a single day, and the page says so.
#  - Rolled-up holiday pay: 12.07% of the pay in the pay period (GOV.UK and Acas). Matches Acas's Jian and
#    GOV.UK's Mark. GOV.UK's Hana example rounds part-way through and is 4p higher; the page says so.
#  - It does not do GOV.UK's hour-by-hour method for shift workers or people paid monthly.
HP = facts["holiday_pay"]
HP_PCT = HP["rolled_up_percent"]
HP_NOT = "\n".join(f"<li>{x}</li>" for x in HP["official_pages_do_not_say"])
HP_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in HP["where_the_pages_differ"])
HOLPAY_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var PCT=__PCT__,WEEKS=__WEEKS__,CAP=__CAP__;
function gbp(n){return '£'+(Math.round((n+1e-9)*100)/100).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function fx(n,d){return (Math.round((n+1e-9)*Math.pow(10,d))/Math.pow(10,d)).toLocaleString('en-GB',{maximumFractionDigits:d});}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('pout').innerHTML=h+'</div>';$('pout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function show(){
  var k=$('pkind').value,roll=k==='rolled';
  $('pfix').style.display=k==='fixed'?'':'none';
  $('pvar').style.display=k==='varies'?'':'none';
  $('proll').style.display=roll?'':'none';
  $('pamount').style.display=roll?'none':'';
  $('pdaysbox').style.display=$('punit').value==='days'?'':'none';
  $('pqtylabel').firstChild.nodeValue=$('pwhat').value==='leaving'?'Holiday built up but not taken':'Holiday you are taking';
}
['pkind','punit','pwhat'].forEach(function(i){$(i).addEventListener('change',show);});show();
var MIN='<b>This is the legal minimum.</b> Your contract may give more, and pay for holiday above the legal minimum depends on the contract.';
var TAX='<b>Before tax.</b> The answer is before any tax or other deductions, like the pay you entered.';
var NI='<b>Northern Ireland is different.</b> nidirect says pay that varies is averaged over the previous 12 weeks there.';
$('pgo').addEventListener('click',function(){
  var k=$('pkind').value,it=[];
  if(k==='rolled'){
    var p=parseFloat($('ppay').value);
    if(isNaN(p)||p<=0||p>1000000){box('warn','Please enter your pay for the pay period, before tax.');return;}
    var r=p*PCT/100;
    it.push('<b>'+gbp(p)+' × '+PCT+' ÷ 100 = '+gbp(r)+'.</b> GOV.UK\\'s guidance says rolled-up holiday pay is '+PCT+'% of a worker\\'s total pay in a pay period. Acas says at least '+PCT+'%.');
    it.push('<b>It is paid on top of your pay,</b> at the same time as the pay for that period, Acas says, and must be shown as a separate payment on your payslip.');
    it.push('<b>No pay when you take the holiday.</b> With rolled-up holiday pay the holiday has been paid for already. In Acas\\'s example the worker gets no pay for the 2 weeks of holiday itself.');
    it.push('<b>Only for some workers.</b> GOV.UK says employers can use rolled-up holiday pay for irregular-hours and part-year workers, unless their leave year began on or before 31 March 2024. It cannot be used for regular-hours workers.');
    it.push('<b>A few pennies of difference.</b> We round at the end only. One GOV.UK example rounds part-way through and comes out 4p higher on £364.70.');
    it.push('<b>Northern Ireland is different.</b> nidirect says an employer there cannot include holiday pay in the hourly rate.');
    box('','Rolled-up holiday pay for this pay period: at least '+gbp(r),it);return;
  }
  var W;
  if(k==='fixed'){
    W=parseFloat($('pweek').value);
    if(isNaN(W)||W<=0||W>100000){box('warn','Please enter your pay for a week, before tax.');return;}
    it.push('<b>A week of holiday is a week\\'s pay: '+gbp(W)+'.</b> GOV.UK says that for regular hours and fixed pay it is the worker\\'s pay for a week. Acas says the usual pay rate is used, full time or part time.');
  }else{
    var T=parseFloat($('ptotal').value),n=parseFloat($('pweeks').value);
    if(isNaN(T)||T<=0||T>5000000){box('warn','Please enter your total pay, before tax, for the weeks you are counting.');return;}
    if(isNaN(n)||n<1||n>52||n%1){box('warn','Please enter how many paid weeks that pay covers, from 1 to 52. Use 52 if you have them.');return;}
    W=T/n;
    it.push('<b>'+gbp(T)+' ÷ '+n+(n===1?' week':' weeks')+' = '+gbp(W)+' for an average week.</b> GOV.UK says it is the average pay from the previous 52 weeks, only counting weeks in which you were paid.');
    if(n<52)it.push('<b>Fewer than 52 weeks.</b> GOV.UK says that if a worker has less than 52 weeks of pay, the average for the full weeks they have worked is used. If you have 52 paid weeks in the last 104 weeks, use all 52.');
    it.push('<b>Check the weeks you counted.</b> Leave out any week with no pay and count an earlier one in its place, going back no more than 104 weeks. A week usually runs from Sunday to Saturday.');
  }
  var q=parseFloat($('pqty').value),unit=$('punit').value,wk,leaving=$('pwhat').value==='leaving';
  if(isNaN(q)||q<=0){box('warn','Please enter how much holiday, in weeks or in days.');return;}
  if(unit==='days'){
    var d=parseFloat($('pdays').value);
    if(isNaN(d)||d<0.5||d>7||(d*2)%1){box('warn','Please enter the days you work each week, from half a day to 7. Half days are fine, for example 4.5.');return;}
    if(q>366){box('warn','Please check the number of days of holiday.');return;}
    wk=q/d;
    it.push('<b>'+fx(q,2)+(q===1?' day':' days')+' ÷ '+fx(d,1)+(d===1?' day':' days')+' a week = '+fx(wk,4)+(Math.abs(wk-1)<1e-9?' week':' weeks')+' of holiday.</b> The official pages give no sum for a single day, so this step is our own. Treat it as a guide.');
  }else{
    if(q>52){box('warn','Please check the number of weeks of holiday.');return;}
    wk=q;
  }
  var pay=W*wk;
  it.push('<b>'+gbp(W)+' × '+fx(wk,4)+(Math.abs(wk-1)<1e-9?' week':' weeks')+' = '+gbp(pay)+'.</b> GOV.UK says workers are entitled to a week\\'s pay for each week of statutory leave they take.');
  if(wk>WEEKS+1e-9)it.push('<b>More than '+WEEKS+' weeks.</b> The law gives '+WEEKS+' weeks of paid holiday a year, '+CAP+' days at most. Pay for holiday above that depends on your contract.');
  if(leaving){
    it.push('<b>It must be paid.</b> GOV.UK says employers must pay for untaken statutory leave when someone leaves, even if they are dismissed for gross misconduct.');
    it.push('<b>Check the holiday figure.</b> It is the holiday built up by your last day, less the holiday already taken in this leave year. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> works out how much you have built up.');
  }
  if(k==='fixed'){
    it.push('<b>Regular overtime or commission?</b> GOV.UK says at least 4 weeks of the holiday must be paid at the \\'normal\\' rate, which includes commission and regular overtime. If you get these, choose "My pay or hours change" above and use your average.');
  }else{
    it.push('<b>What to count as pay.</b> GOV.UK says the \\'normal\\' rate includes commission, regular overtime payments and payments for length of service or professional qualifications. It says it does not usually include bonus payments.');
    it.push('<b>Regular hours but pay that changes?</b> GOV.UK says employers must pay at least 4 weeks at this \\'normal\\' rate and can pay the remaining 1.6 weeks at a \\'basic\\' rate. For irregular-hours and part-year workers all the leave must be at the \\'normal\\' rate.');
    it.push(NI);
  }
  it.push(TAX);it.push(MIN);
  box('',(leaving?'Pay for holiday not taken: ':'Holiday pay: ')+gbp(pay),it);
});
})();
"""
HOLPAY_JS = (HOLPAY_JS.replace("__PCT__", str(HP_PCT)).replace("__WEEKS__", str(HO_WEEKS))
             .replace("__CAP__", str(HO_CAP)))

g12 = f"""
<h1>Holiday pay calculator: how much holiday pay should I get?</h1>
<p class="lead">Enter your pay and the holiday you are taking and see the legal minimum holiday pay, with the sum shown line by line. It works if your pay is the same every week, if your pay or hours change, for rolled-up holiday pay, and for holiday not taken when a job ends. Free, in plain English, for workers and small employers.</p>
<dl class="facts">
<div><dt>The basic rule</dt><dd>A week's pay for each week of holiday</dd></div>
<div><dt>Pay or hours that change</dt><dd>Average of the last {HP["weeks_averaged"]} paid weeks</dd></div>
<div><dt>Rolled-up holiday pay</dt><dd>At least {HP_PCT}% on top of pay</dd></div>
<div><dt>When a job ends</dt><dd>Holiday not taken must be paid</dd></div>
</dl>

<div class="card" id="holiday-pay-tool">
<h2 style="margin-top:0">Work out the holiday pay</h2>
<label for="pkind">How are you paid?</label>
<select id="pkind">
<option value="fixed">The same hours and the same pay every week</option>
<option value="varies">My pay or hours change</option>
<option value="rolled">Holiday pay is added to each pay packet (rolled-up)</option>
</select>
<div id="pfix">
<label for="pweek">Your pay for a week, before tax<span class="hint">On a fixed monthly salary? You are simply paid as usual while on holiday. To use this calculator, enter what you are paid for one week.</span></label>
<input type="number" id="pweek" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 500">
</div>
<div id="pvar">
<label for="ptotal">Your total pay, before tax, in the last {HP["weeks_averaged"]} weeks you were paid<span class="hint">Add up your payslips. Leave out any week with no pay and count an earlier week in its place, going back no more than {HP["furthest_back_weeks"]} weeks. Include commission and regular overtime.</span></label>
<input type="number" id="ptotal" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 13000">
<label for="pweeks">How many paid weeks that covers<span class="hint">{HP["weeks_averaged"]} if you have them. If you have been paid for fewer weeks, enter the full weeks you have.</span></label>
<input type="number" id="pweeks" min="1" max="52" step="1" inputmode="numeric" value="52">
</div>
<div id="proll">
<label for="ppay">Your pay for the pay period, before tax<span class="hint">The week or the month you were paid for, not counting the holiday pay itself.</span></label>
<input type="number" id="ppay" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 1000">
</div>
<div id="pamount">
<label for="pwhat">What do you want to work out?</label>
<select id="pwhat">
<option value="taking">Pay for holiday I am taking</option>
<option value="leaving">Pay for holiday not taken when a job ends</option>
</select>
<label for="pqty" id="pqtylabel">Holiday you are taking<span class="hint">A number of weeks or days. Part weeks and half days are fine, for example 1.5.</span></label>
<input type="number" id="pqty" min="0" step="any" inputmode="decimal" placeholder="e.g. 1">
<label for="punit">Is that in weeks or days?</label>
<select id="punit">
<option value="weeks">Weeks</option>
<option value="days">Days</option>
</select>
<div id="pdaysbox"><label for="pdays">Days you work each week<span class="hint">From half a day to 7. Half days are fine, for example 4.5.</span></label>
<input type="number" id="pdays" min="0.5" max="7" step="0.5" inputmode="decimal" placeholder="e.g. 5"></div>
</div>
<button id="pgo" type="button">Show the holiday pay</button>
<div id="pout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>The basic rule</h2>
<ul>
<li>GOV.UK says workers are entitled to <b>a week's pay for each week of statutory leave</b> that they take.</li>
<li>It says a week's pay is worked out according to the kind of hours someone works and how they are paid for them. This includes full-time, part-time, term-time and casual workers.</li>
<li>Most workers are entitled to {HO_WEEKS} weeks' paid holiday a year. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows how many days that is for you.</li>
</ul>

<h2>If your hours and pay are the same every week</h2>
<ul>
<li>GOV.UK says that for regular hours and fixed pay, full time or part time, a week's holiday pay is the worker's pay for a week.</li>
<li>Acas says that if a worker's hours and pay do not vary, their holiday pay is worked out using their usual pay rate.</li>
<li><b>Acas's example:</b> a worker works 37 hours every week and is paid £500 a week. When they take a week's holiday, they must get £500.</li>
<li><b>Fixed monthly salary:</b> GOV.UK's guidance says that where a worker is paid a regular monthly salary, with fixed hours and fixed pay, there is no need to make a separate holiday pay calculation. You are paid as usual.</li>
</ul>

<h2>If your pay or hours change</h2>
<ul>
<li>GOV.UK says that for irregular-hours and part-year work, a week's pay is the worker's <b>average pay from the previous {HP["weeks_averaged"]} weeks</b>, only counting weeks in which they were paid.</li>
<li><b>A week with no pay is left out.</b> GOV.UK says to count back another week, so the average is based on {HP["weeks_averaged"]} weeks in which pay was paid.</li>
<li><b>No further back than {HP["furthest_back_weeks"]} weeks.</b> GOV.UK says you can count back a maximum of {HP["furthest_back_weeks"]} weeks to find them.</li>
<li><b>Fewer than {HP["weeks_averaged"]} weeks of pay:</b> GOV.UK says to use the average for the full weeks the worker has worked. Acas says the same for someone not yet employed for {HP["weeks_averaged"]} weeks.</li>
<li><b>What a week is:</b> GOV.UK says a week usually runs from Sunday to Saturday. Another 7-day period, such as Thursday to Wednesday, is used only if that is how the worker's pay is calculated.</li>
<li><b>Weeks off sick or on family leave:</b> for irregular-hours and part-year workers, GOV.UK's guidance says weeks with time off sick or on maternity or other family leave are left out too, and earlier paid weeks are counted in their place.</li>
<li><b>Acas's example:</b> Mo's average weekly pay from the previous {HP["weeks_averaged"]} weeks is £250. Mo gets £250 for a week's holiday.</li>
<li><b>GOV.UK's example:</b> a worker had 7 weeks with no pay, so 7 earlier weeks are counted. The pay in the {HP["weeks_averaged"]} paid weeks adds up to £12,040. £12,040 ÷ {HP["weeks_averaged"]} = £231.54 for a week of holiday.</li>
<li><b>Holiday pay you got in those weeks:</b> Acas says that for irregular-hours and part-year workers it is included in the sum. For someone with fixed hours but pay that varies, Acas says it is not included.</li>
</ul>

<h2>Shift work with regular hours</h2>
<ul>
<li>GOV.UK says a week's pay is the average number of weekly fixed hours the worker has worked in the previous {HP["weeks_averaged"]} weeks, at their average hourly rate.</li>
<li>To work out the average hourly rate, GOV.UK says only the hours worked and how much was paid for them are counted, averaged over the last {HP["weeks_averaged"]} weeks.</li>
<li>The calculator above does not do this hour by hour. If your shifts are the same each week, use your pay for a week. If your pay changes, use your average.</li>
</ul>

<h2>If you are paid monthly and your pay changes</h2>
<ul>
<li>GOV.UK says to work out the average hourly pay for the month: the month's pay divided by the hours worked in the month.</li>
<li>Then the weekly pay: the average hourly pay times the hours worked in a week.</li>
<li>That is done for each of the last {HP["weeks_averaged"]} weeks to get an average week's pay.</li>
<li>GOV.UK's guidance says that in most cases it will not be possible to simply use 12 months of pay figures. The calculator above does not do this method. <a href="{SRC["govuk_holiday_pay_no_fixed"]}" rel="noopener">GOV.UK's guidance</a> has worked examples.</li>
</ul>

<h2>What counts as pay</h2>
<ul>
<li>GOV.UK says the 'normal' rate of pay includes <b>commission, regular overtime payments</b>, and any payments related to length of service or professional qualifications.</li>
<li>Acas says that by law holiday pay must include payments linked to doing tasks required in the contract, such as commission, payments related to professional or personal status, and other payments, such as overtime, if the worker has regularly been paid these during the last year.</li>
<li><b>Bonuses:</b> GOV.UK's holiday pay page says the 'normal' rate does not usually include bonus payments. Its guidance on the 2024 changes says it depends on the nature of the bonus.</li>
<li><b>Expenses:</b> GOV.UK's guidance says it does not include payments for expenses the worker normally has when working but does not have when on leave.</li>
<li><b>Regular-hours workers, 4 weeks and 1.6 weeks:</b> GOV.UK says employers must pay at least 4 weeks of the statutory holiday at the 'normal' rate, and can pay the remaining 1.6 weeks at a 'basic' rate. Its guidance says many employers choose to pay all {HO_WEEKS} weeks at the 'normal' rate.</li>
<li><b>Irregular-hours and part-year workers:</b> GOV.UK says all leave must be paid at their 'normal' rate.</li>
</ul>

<h2>Rolled-up holiday pay</h2>
<ul>
<li>Acas says rolled-up holiday pay is when an employer spreads holiday pay over the year, by adding an amount on top of someone's normal pay, instead of paying for the holiday when it is taken.</li>
<li><b>Who it is for:</b> GOV.UK says employers can use it for irregular-hours and part-year workers, unless their leave year began on or before 31 March 2024. For regular-hours workers, full time or part time, an employer cannot include holiday pay in the hourly rate.</li>
<li>Acas says employers can choose whether to use it.</li>
<li><b>How much:</b> GOV.UK's guidance says {HP_PCT}% of the worker's total pay in a pay period. Acas says at least {HP_PCT}%. A pay period is how often someone is paid, for example weekly or monthly.</li>
<li><b>On the payslip:</b> it must be paid at the same time as the pay for the work, and shown as a separate payment on the payslip.</li>
<li><b>Acas's example:</b> Jian earns £1,000 in June and gets £120.70 of rolled-up holiday pay on top. In July Jian works 2 weeks, takes 2 weeks' holiday and earns £500, so gets £60.35 on top. Jian gets no pay for the 2 weeks of holiday itself.</li>
<li><b>GOV.UK's example:</b> Mark is paid £460 for a fortnight. £460 × {HP_PCT} ÷ 100 = £55.52.</li>
<li><b>One example that differs by pennies:</b> GOV.UK's guidance gives £44.06 on pay of £364.70, because it rounds part-way through the sum. Rounding only at the end gives £44.02, which is what the calculator shows.</li>
</ul>

<h2>Holiday pay when a job ends</h2>
<ul>
<li>GOV.UK says employers <b>must pay for untaken statutory leave</b> when someone leaves, even if the worker is dismissed for gross misconduct.</li>
<li>Leaving a job is the only time someone can be paid in place of taking statutory leave.</li>
<li>GOV.UK says how much they get depends on how much of the leave year has passed or how much leave they have built up.</li>
<li><b>The method:</b> GOV.UK's guidance says to work out the holiday that is left, taking off any holiday already taken, and then the holiday pay for it.</li>
<li><b>GOV.UK's example:</b> a leave year starts on 1 January 2020 and the worker leaves on 17 April 2020. That is 108 of the 366 days. 5.6 weeks × 108 ÷ 366 is about 1.6525 weeks of holiday, which the page shows as 1.66. Their pay over the last {HP["weeks_averaged"]} weeks adds up to £20,520, an average of £394.62 a week. They are owed £652.09. The calculator gives the same answer when the weeks are entered as 1.65246. Entered as 1.65 it gives £651.12, so use as many decimal places as you have.</li>
<li><b>Taken too much?</b> GOV.UK says the employer must not take money from the final pay unless that was agreed beforehand in writing.</li>
<li><b>During notice:</b> GOV.UK says the worker may be able to take whatever is left of their statutory leave during the notice period. Our <a href="../notice-period-calculator/">notice period calculator</a> shows the legal minimum notice.</li>
<li>Made redundant? See our <a href="../redundancy-pay-calculator/">redundancy pay calculator</a> too.</li>
</ul>

<h2>If your holiday pay looks wrong</h2>
<ul>
<li>Acas says workers should talk with their employer if they think they are not getting as much paid holiday as they are entitled to.</li>
<li>If an employer does not correct a problem with holiday pay, Acas says a worker could make a claim to an employment tribunal.</li>
<li><b>There are strict time limits.</b> Acas's holiday pay page says a worker might only have 3 months minus 1 day from the date of the most recent wrong holiday payment. Acas's page on time limits says that for most claims the limit is 6 months minus 1 day when the problem happened on or after 1 October 2026. The two pages do not match, so act early and check with Acas.</li>
<li>Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> shows the last day by our count.</li>
<li>Paid by the hour? Our <a href="../minimum-wage-checker/">minimum wage checker</a> shows whether your pay is at least the legal minimum.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>Use the last {HP["weeks_averaged"]} weeks in which the worker was paid, going back no more than {HP["furthest_back_weeks"]} weeks, GOV.UK says.</li>
<li>Rolled-up holiday pay is only for irregular-hours and part-year workers. Acas says to work it out at a rate of at least {HP_PCT}% of total pay in the pay period, pay it with that period's pay, and show it as a separate payment on the payslip.</li>
<li>For regular-hours workers, at least 4 weeks must be paid at the 'normal' rate, which includes commission and regular overtime.</li>
<li>GOV.UK says that from 6 April 2026 employers must keep detailed records of annual leave and holiday pay for a minimum of 6 years.</li>
<li>Pay for holiday not taken must be in the final pay, even after a dismissal for gross misconduct.</li>
</ul>

<h2>Northern Ireland</h2>
<ul>
<li>Northern Ireland has its own page, <a href="{SRC["nidirect_taking_holidays"]}" rel="noopener">on nidirect</a>, and the rules there differ.</li>
<li>It says holiday pay is based on your normal weekly wage, taking into account guaranteed and non-guaranteed overtime, commission and work-related travel payments.</li>
<li><b>12 weeks, not 52:</b> it says that if your pay varies from week to week, your holiday pay should be your average weekly wage over the previous 12 weeks.</li>
<li><b>No rolled-up holiday pay:</b> it says your employer cannot include an amount for holiday pay in your hourly rate.</li>
<li>It also says you have the right to be paid for untaken statutory holiday you have built up when you leave.</li>
<li>The calculator above uses the rules read on GOV.UK and Acas. GOV.UK's 2020 guidance says it covers England, Scotland and Wales only.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{HP_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{HP_NOT}
</ul>
"""
faq12 = [
    ("How is holiday pay calculated in the UK?",
     "GOV.UK says workers are entitled to a week's pay for each week of statutory leave they take. With regular hours and fixed pay, that is the worker's pay for a week. With irregular hours or part-year work, it is the average pay from the previous 52 weeks, only counting weeks in which they were paid."),
    ("How is holiday pay worked out on a zero-hours contract?",
     "For irregular-hours workers, GOV.UK says a week's holiday pay is the average pay from the previous 52 weeks, only counting weeks in which the worker was paid. Weeks with no pay are left out and earlier weeks counted in their place, going back no more than 104 weeks. An employer can choose rolled-up holiday pay instead."),
    ("Is overtime included in holiday pay?",
     "GOV.UK says the 'normal' rate of pay includes commission, regular overtime payments and payments related to length of service or professional qualifications. For regular-hours workers at least 4 weeks of the statutory holiday must be paid at that rate. For irregular-hours and part-year workers all of it must be."),
    ("What is rolled-up holiday pay?",
     f"Acas says it is when an employer spreads holiday pay over the year by adding an amount on top of normal pay, instead of paying for the holiday when it is taken. It is at least {HP_PCT}% of total pay in the pay period and must be shown separately on the payslip. GOV.UK says it can only be used for irregular-hours and part-year workers."),
    ("Do I get paid for holiday I have not taken when I leave my job?",
     "Yes. GOV.UK says employers must pay for untaken statutory leave when someone leaves, even if the worker is dismissed for gross misconduct. GOV.UK's guidance says to work out the holiday that is left, taking off any already taken, and then the holiday pay for it."),
    ("What if I have worked for less than 52 weeks?",
     "GOV.UK says that if a worker has less than 52 weeks of pay, the average pay for the full weeks they have worked is used."),
    ("Are bonuses included in holiday pay?",
     "The official pages differ. GOV.UK's holiday pay page says the 'normal' rate of pay does not usually include bonus payments. Its guidance on the 2024 changes says whether bonuses are included depends on the nature of the bonus."),
    ("Is holiday pay different in Northern Ireland?",
     "Yes. nidirect says that in Northern Ireland, if your pay varies from week to week, holiday pay should be your average weekly wage over the previous 12 weeks, and that an employer cannot include holiday pay in the hourly rate."),
]
guide("holiday-pay-calculator/",
      "Holiday pay calculator UK: how much holiday pay should I get?",
      f"Free UK holiday pay calculator. A week's pay for each week of holiday, the 52-week average if your pay or hours change, {HP_PCT}% rolled-up holiday pay, and pay for holiday not taken when a job ends.",
      g12, faq12,
      ["govuk_holiday_pay", "govuk_holiday_leaving", "govuk_holiday_reforms", "govuk_holiday_pay_no_fixed",
       "govuk_holiday_pay_varied", "acas_holiday_pay", "acas_irregular_pay", "acas_rolled_up", "acas_holiday",
       "acas_time_limits", "nidirect_holiday", "nidirect_taking_holidays"],
      HOLPAY_JS)

# ---------- Guide 13: shared parental leave and pay calculator ----------
# Facts: facts.json "shared_parental". Read on GOV.UK (employee and employer guides) and Acas on the CHECKED date.
# The sum (52 weeks minus maternity leave taken, 39 weeks minus maternity pay taken) matches four worked
# examples on those pages. To change a figure, change facts.json and run this script.
SH = facts["shared_parental"]
SH_RATE = f'£{SH["standard_weekly_rate_gbp"]:,.2f}'
SH_LEL = f'£{SH["lowest_average_weekly_pay_gbp"]}'
SH_NOT = "\n".join(f"<li>{x}</li>" for x in SH["official_pages_do_not_say"])
SH_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in SH["where_the_pages_differ"])
SH_CHECKER = SH["official_tools"]["checker"]
SH_PLANNER = SH["official_tools"]["planner"]

SHARED_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var RATE=__RATE__,PCT=__PCT__,LEL=__LEL__,LEAVE=__LEAVE__,PAYW=__PAYW__,MIN=__MIN__;
var PLANNER='<a href="__PLANNER__" rel="noopener">the government\\'s planning tool</a>';
function r2(n){return Math.round((n+1e-9)*100)/100;}
function gbp(n){return '£'+r2(n).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function wk(n){return n+(n===1?' week':' weeks');}
function whole(v){return /^\\d+$/.test(v)?parseInt(v,10):NaN;}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('sout').innerHTML=h+'</div>';$('sout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function hint(){
  var m=$('sfreq').value==='month';
  $('sawehint').textContent=m?'The usual monthly pay before tax of the parent who will take the shared pay.':'The usual weekly pay before tax of the parent who will take the shared pay.';
  $('sawe').placeholder=m?'e.g. 2000':'e.g. 450';
}
$('sfreq').addEventListener('change',hint);hint();
$('sgo').addEventListener('click',function(){
  var lv=$('sleave').value.trim(),pv=$('smpay').value.trim(),av=$('sawe').value.trim(),wv=$('sweeks').value.trim();
  var ml=whole(lv),start=parseDay($('sstart').value);
  if(lv===''||isNaN(ml)){box('warn','Please enter the weeks of maternity leave as a whole number',['Acas says leave must be in blocks of whole weeks. For example 20.']);return;}
  if(ml>LEAVE){box('warn','Maternity leave is 52 weeks at most',['Please check the number of weeks.']);return;}
  if(ml<MIN){box('warn','The birth parent must take at least 2 weeks of maternity leave',['GOV.UK says there are 2 compulsory weeks of maternity leave following the birth, or 4 weeks for someone who works in a factory. Please enter 2 or more.']);return;}
  var assumed=pv==='',mp=assumed?Math.min(ml,PAYW):whole(pv);
  if(isNaN(mp)){box('warn','Please enter the weeks of maternity pay as a whole number, or leave the box empty');return;}
  if(mp>PAYW){box('warn','Maternity pay and Maternity Allowance are paid for 39 weeks at most',['Please check the number of weeks.']);return;}
  if(mp<MIN){box('warn','At least 2 weeks of maternity pay must be taken first',['Acas says the birth parent must take a minimum of 2 weeks\\' pay after the birth. Please enter 2 or more, or leave the box empty.']);return;}
  if(mp>ml){box('warn','The weeks of maternity pay are more than the weeks of maternity leave',['Please check the two numbers. If the pay stops when the leave stops, leave the pay box empty.']);return;}
  if($('sstart').value&&!start){box('warn','Please check the day the shared leave would start, or leave it empty.');return;}
  var spl=LEAVE-ml,shpp=PAYW-mp,items=[];
  items.push('<b>Leave to share: '+wk(spl)+'.</b> That is 52 weeks minus the '+wk(ml)+' of maternity leave.');
  items.push('<b>Pay to share: '+wk(shpp)+'.</b> That is 39 weeks minus the '+wk(mp)+' of maternity pay or Maternity Allowance.'+(assumed?' We took the pay to stop when the leave stops, or at 39 weeks if the leave is longer.':''));
  if(spl===0){box('warn','There is no leave left to share',['All 52 weeks are used as maternity leave. To share leave, the birth parent ends maternity leave early, by returning to work or by giving binding notice of the day it will end.']);return;}
  if(spl>shpp&&shpp>0)items.push('<b>'+wk(spl-shpp)+' of the shared leave would be unpaid by law.</b> There are more weeks of leave than weeks of pay. Check your contract in case your employer pays more.');
  if(shpp===0)items.push('<b>The shared leave would be unpaid by law.</b> All 39 weeks of pay are used as maternity pay or Maternity Allowance. Check your contract in case your employer pays more.');
  if(shpp>spl)items.push('<b>There are more weeks of pay than weeks of leave here.</b> The official pages we read do not say what happens to the extra weeks of pay. Ask your employer, or try '+PLANNER+'.');
  var payHead='';
  if(av!==''&&shpp>0){
    var pay=parseFloat(av),month=$('sfreq').value==='month';
    if(isNaN(pay)||pay<=0){box('warn','Please check the average pay, or leave it empty.');return;}
    var pw=wv===''?shpp:whole(wv);
    if(isNaN(pw)||pw<1){box('warn','Please enter the weeks of shared pay as a whole number, or leave the box empty');return;}
    if(pw>shpp){box('warn','That is more weeks of shared pay than there are to share',['With these numbers there are '+wk(shpp)+' of pay to share between both parents. Please enter '+shpp+' or fewer, or leave the box empty.']);return;}
    var awe=month?pay*12/52:pay;
    if(month)items.push('<b>Pay as a weekly figure: '+gbp(awe)+'.</b> That is '+gbp(pay)+' a month × 12 ÷ 52, the way HMRC tells employers to do it for maternity pay. The shared parental pages we read do not give the sum, so treat it as a guide.');
    if(awe<LEL){
      items.push('<b>Average pay: too low for shared parental pay, by our count.</b> GOV.UK says you must earn on average at least '+gbp(LEL)+' a week. This is '+gbp(awe)+'. The leave can still be taken if you qualify for it, but it would be unpaid by law.');
    }else{
      var ninety=awe*PCT/100,flat=r2(ninety)>=RATE,week=flat?RATE:ninety;
      if(flat)items.push('<b>Each week of shared pay: '+gbp(RATE)+'.</b> 90% of the average weekly pay is '+gbp(ninety)+', which is more than '+gbp(RATE)+', and the law pays whichever is lower.');
      else items.push('<b>Each week of shared pay: '+gbp(ninety)+'.</b> That is 90% of the average weekly pay of '+gbp(awe)+'. It is lower than '+gbp(RATE)+', and the law pays whichever is lower.');
      items.push('<b>'+wk(pw)+' of shared pay: '+gbp(r2(week)*pw)+'</b>, before any deductions. That is '+gbp(week)+' × '+pw+'.');
      payHead='<br><span style="font-size:17px;font-weight:600">'+gbp(week)+' a week of shared pay, '+gbp(r2(week)*pw)+' for '+wk(pw)+'</span>';
    }
  }
  if(start){
    var by=addDays(start,-56);
    items.push('<b>Give your employer written notice by '+nice(by)+'.</b> GOV.UK says at least 8 weeks\\' written notice of your leave dates. That is 8 weeks before '+nice(start)+', by our count.');
  }else items.push('<b>Give at least 8 weeks\\' written notice</b> of your leave dates, GOV.UK says. Acas says a letter or an email will do.');
  if(mp<6)items.push('<b>Ending maternity pay in the first 6 weeks can cost money.</b> GOV.UK says maternity pay in the first 6 weeks is 90% of what you earn with no maximum. Shared parental pay is never more than '+gbp(RATE)+' a week.');
  items.push('<b>The weeks are shared between both parents.</b> '+wk(spl)+' of leave'+(shpp>0?' and '+wk(shpp)+' of pay':'')+' is the total for the two of you, not for each of you.');
  items.push('<b>Take it in the first year</b> after the child is born, GOV.UK says.');
  items.push('<b>Both parents have to pass a test.</b> See "Who can get it" below, or use the government\\'s own checker.');
  items.push('<b>This is the legal minimum.</b> Your contract may give more. Check it for "enhanced" or "contractual" shared parental pay.');
  box('','You could share up to '+wk(spl)+' of leave and '+wk(shpp)+' of pay'+payHead,items);
});
})();
"""
SHARED_JS = (SHARED_JS.replace("__RATE__", str(SH["standard_weekly_rate_gbp"]))
             .replace("__PCT__", str(SH["percent_of_average_weekly_earnings"]))
             .replace("__LEL__", str(SH["lowest_average_weekly_pay_gbp"]))
             .replace("__LEAVE__", str(SH["maternity_leave_weeks"]))
             .replace("__PAYW__", str(SH["maternity_pay_weeks"]))
             .replace("__MIN__", str(SH["compulsory_maternity_weeks"]))
             .replace("__PLANNER__", SH_PLANNER))

g13 = f"""
<h1>Shared parental leave and pay calculator: how many weeks can we share?</h1>
<p class="lead">Enter how many weeks of maternity leave and pay the birth parent takes. See how many weeks of leave and pay are left to share, how much the shared pay is, and when to tell your employer. Free, in plain English, for parents and small employers in England, Scotland and Wales. The calculator is for births: the rules for <a href="#adoption">adoption and surrogacy</a> are further down.</p>
<dl class="facts">
<div><dt>Leave to share</dt><dd>Up to {SH["most_leave_weeks_to_share"]} weeks between both parents</dd></div>
<div><dt>Pay to share</dt><dd>Up to {SH["most_pay_weeks_to_share"]} weeks between both parents</dd></div>
<div><dt>Each week of pay</dt><dd>{SH_RATE}, or 90% of your average weekly pay if that is lower</dd></div>
<div><dt>Notice</dt><dd>At least {SH["notice_weeks"]} weeks, in writing</dd></div>
</dl>

<div class="card" id="shared-parental-tool">
<h2 style="margin-top:0">Work out the weeks you can share</h2>
<label for="sleave">Weeks of maternity leave the birth parent takes in all<span class="hint">Count from the day the maternity leave starts to the day it ends. At least 2 weeks.</span></label>
<input type="number" id="sleave" min="2" max="52" step="1" inputmode="numeric" placeholder="e.g. 20">
<label for="smpay">Weeks of maternity pay or Maternity Allowance taken (you can leave this empty)<span class="hint">Leave it empty if the pay stops when the leave stops.</span></label>
<input type="number" id="smpay" min="2" max="39" step="1" inputmode="numeric" placeholder="e.g. 20">
<label for="sfreq">How is the parent taking the shared pay paid?</label>
<select id="sfreq">
<option value="week">Every week</option>
<option value="month">Every month</option>
</select>
<label for="sawe">Their average pay before tax, in pounds (you can leave this empty)<span class="hint" id="sawehint">The usual weekly pay before tax of the parent who will take the shared pay.</span></label>
<input type="number" id="sawe" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 450">
<label for="sweeks">Weeks of shared pay that parent will take (you can leave this empty)<span class="hint">Leave it empty to see the figure for all the weeks of pay there are to share.</span></label>
<input type="number" id="sweeks" min="1" max="37" step="1" inputmode="numeric" placeholder="e.g. 10">
<label for="sstart">The day the shared leave would start (you can leave this empty)<span class="hint">Used to show the last day to give your employer notice.</span></label>
<input type="date" id="sstart">
<button id="sgo" type="button">Show what we can share</button>
<div id="sout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>How it works</h2>
<ul>
<li>GOV.UK says you can share <b>up to {SH["most_leave_weeks_to_share"]} weeks of leave and up to {SH["most_pay_weeks_to_share"]} weeks of pay</b> between you.</li>
<li>The birth parent can take up to 52 weeks of maternity leave and up to 39 weeks of maternity pay or Maternity Allowance. If they take less, the rest can be used as shared parental leave and shared parental pay.</li>
<li>The birth parent must take at least <b>{SH["compulsory_maternity_weeks"]} weeks</b> of maternity leave after the birth, or {SH["compulsory_maternity_weeks_factory"]} weeks if they work in a factory. That is why the most that can be shared is 50 weeks of leave and 37 weeks of pay.</li>
<li>To start it, the birth parent either goes back to work or gives "binding notice" of the day the maternity leave or pay will end, GOV.UK says.</li>
<li>The partner can start shared parental leave while the birth parent is still on maternity leave, as long as that binding notice has been given.</li>
<li>GOV.UK says the leave and pay are taken <b>in the first year</b> after your child is born.</li>
<li>You can take leave at different times, or both be off at the same time.</li>
</ul>

<h2>The sum, with the official examples</h2>
<ul>
<li><b>Leave to share</b> = 52 weeks minus the weeks of maternity leave taken.</li>
<li><b>Pay to share</b> = 39 weeks minus the weeks of maternity pay or Maternity Allowance taken.</li>
<li><b>GOV.UK's example for parents:</b> 22 weeks of maternity leave and pay taken leaves 30 weeks of leave and 17 weeks of pay to share.</li>
<li><b>GOV.UK's example for employers:</b> a mother ends her maternity leave and pay after 12 weeks. That leaves 40 weeks of leave and 27 weeks of pay.</li>
<li><b>Acas's examples:</b> maternity leave stopped after 30 weeks leaves 22 weeks of leave to share. Maternity pay stopped after 30 weeks leaves 9 weeks of pay.</li>
<li>The calculator above gives the same answers as all four. The official pages give the rule in words, not as a sum.</li>
</ul>

<h2>How much the pay is</h2>
<ul>
<li>GOV.UK says shared parental pay is <b>{SH_RATE} a week or 90% of your average weekly earnings, whichever is lower</b>. Acas gives the same two figures.</li>
<li><b>An example:</b> average weekly pay of £400. 90% is £360, which is more than {SH_RATE}, so each week is {SH_RATE}. Ten weeks is £{SH["standard_weekly_rate_gbp"] * 10:,.2f}.</li>
<li><b>An example on lower pay:</b> average weekly pay of £200. 90% is £180, which is lower than {SH_RATE}, so each week is £180. Ten weeks is £1,800.00.</li>
<li><b>It is not the same as maternity pay in the first 6 weeks.</b> GOV.UK says maternity pay in the first 6 weeks is 90% of whatever you earn, with no maximum. Shared parental pay is never more than {SH_RATE} a week. For someone on higher pay, ending maternity pay inside the first 6 weeks can mean less money. Our <a href="../maternity-pay-calculator/">maternity pay calculator</a> shows those first 6 weeks.</li>
<li>Acas says the rate is usually reviewed every year.</li>
</ul>

<h2>Who can get it</h2>
<p>These are the rules for birth parents on GOV.UK. Each parent who wants to take the leave or pay has to pass one test, and the other parent has to pass a different one.</p>
<ul>
<li><b>Both parents</b> must share responsibility for the child at birth. GOV.UK says you are not eligible if you started sharing responsibility for the child after it was born.</li>
<li><b>The parent taking the leave</b> must have been employed continuously by the same employer for at least 26 weeks by the end of the 15th week before the due date.</li>
<li>They must stay with the same employer until at least the week before the shared parental leave starts.</li>
<li>For the leave they must be an "employee", not a "worker".</li>
<li>For the pay they must earn on average at least <b>{SH_LEL} a week</b>.</li>
<li><b>The other parent</b> must have been working for at least {SH["partner_weeks_worked"]} weeks out of the {SH["partner_weeks_window"]} weeks before the week the baby is due. The weeks do not need to be in a row. Acas says it does not have to be for the same employer.</li>
<li>The other parent must also have earned at least <b>£{SH["partner_earnings_total_gbp"]} in total</b> in {SH["partner_earnings_weeks"]} of those {SH["partner_weeks_window"]} weeks. Add up the highest paying weeks. They do not need to be in a row.</li>
<li><b>If both of you want to take shared leave and pay,</b> you must both pass the first test.</li>
<li>GOV.UK has <a href="{SH_CHECKER}" rel="noopener">its own checker</a> for whether you can get shared parental leave and pay. Use it before you make plans.</li>
</ul>

<h2 id="adoption">If you are adopting, or using a surrogate</h2>
<p>We read these rules on GOV.UK's page <a href="{SRC["govuk_spl_adopters"]}" rel="noopener">Eligibility for adopters or parents using a surrogate</a> on 1 December 2026. The tests are the same shape as for a birth, with different dates.</p>
<ul>
<li><b>Both of you</b> must share responsibility for the child from the date the child is placed with you (adoption, or fostering to adopt), or from the due date or birth date (surrogacy).</li>
<li><b>The parent taking the leave</b> must have been employed continuously by the same employer for at least 26 weeks by the end of the week you or your partner are matched with a child. For a surrogacy it is by the end of the 15th week before the due date.</li>
<li>They must stay with the same employer until the shared parental leave starts, and for the leave they must be an "employee", not a "worker".</li>
<li>For the pay they must earn on average at least <b>{SH_LEL} a week</b>.</li>
<li><b>The other parent</b> must have been working for at least 26 weeks out of the 66 weeks before the week the child was placed with you, and have earned at least <b>£390 in total</b> in 13 of those 66 weeks. Neither set of weeks needs to be in a row.</li>
<li><b>If both of you want to take shared leave and pay,</b> GOV.UK says both parents must meet the same eligibility criteria.</li>
<li>If either of you is a "worker", GOV.UK says you might be able to share the pay but not the leave.</li>
<li>GOV.UK's <a href="{SH_CHECKER}" rel="noopener">own checker</a> covers adoption and surrogacy. It asks for the match date, your employment status and earnings, and whether you can get Statutory Adoption Pay or Statutory Paternity Pay.</li>
</ul>
<h3>Where the official pages differ, and what that page does not say</h3>
<ul>
<li>GOV.UK counts the other parent's 66 weeks back from the week the child was placed. Acas counts them back from the adoption match date. If your weeks only fit one way, ask Acas or use GOV.UK's checker.</li>
<li>For a surrogacy, the page words the other parent's test by the week the child was placed and gives no separate wording.</li>
<li>It does not cover adoption from overseas or parental orders.</li>
<li><b>The calculator on this page counts from maternity leave.</b> We have not read how the weeks left to share are worked out when it is adoption leave that is ended early, so use GOV.UK's <a href="{SH_PLANNER}" rel="noopener">own planner</a> for that sum. See also our <a href="../adoption-pay-leave-calculator/">adoption pay and leave calculator</a>.</li>
</ul>

<h2>Workers and the self-employed</h2>
<ul>
<li>GOV.UK says that if either of you is a "worker", you might be able to share the pay but not the leave.</li>
<li>Acas says someone who does not have the legal status of employee is not eligible for shared parental leave, but might still be eligible for shared parental pay. It says zero-hours or casual workers can be eligible for the pay if they meet the tests.</li>
<li>Acas says someone who is self-employed is not eligible for shared parental leave or pay. But if they pass the test for "the other parent" above, their partner could get it, as long as the partner is not also self-employed.</li>
</ul>

<h2>Telling your employer</h2>
<ul>
<li>GOV.UK says you must give at least <b>{SH["notice_weeks"]} weeks' written notice</b> of your leave dates.</li>
<li>Acas says parents must first send a "notice of entitlement", at least 8 weeks before the leave starts, and give 8 weeks of notice when booking leave. A letter or an email will do.</li>
<li>GOV.UK says you need to give 8 weeks' notice to change your dates too.</li>
<li>The birth parent's notice of the day maternity leave or pay will end is "binding", in GOV.UK's word. Get advice before you send it if you are not sure of your dates.</li>
</ul>

<h2>Blocks of leave</h2>
<ul>
<li>GOV.UK says each parent can book up to <b>{SH["blocks"]} separate blocks</b> of leave, and more if the employer agrees.</li>
<li>Acas says leave must be in blocks of whole weeks, but can start on any day.</li>
<li><b>One block in one go:</b> Acas says employers cannot refuse this. GOV.UK tells employers they cannot turn down a request for a block of leave if the employee is eligible and gives the right notice.</li>
<li><b>Leave with work in between:</b> Acas says employers can refuse this if it does not suit the organisation, and should discuss another pattern.</li>
<li>Acas says that if the employer does not agree a pattern within 14 days, the employee can withdraw the request or take the leave as one block. A notice withdrawn within 15 days does not count towards the 3.</li>
<li><b>Working during the leave:</b> GOV.UK says each parent can work up to {SH["split_days"]} "shared parental leave in touch" (SPLIT) days. They are optional and both you and your employer must agree. They are on top of the 10 "keeping in touch" days of maternity leave.</li>
<li>Acas says that from 6 April 2026, paternity leave can be taken after shared parental leave. Our <a href="../paternity-pay-calculator/">paternity pay calculator</a> covers that leave and pay.</li>
<li>GOV.UK has <a href="{SH_PLANNER}" rel="noopener">a planning tool</a> for trying out different patterns of leave and pay.</li>
</ul>

{NEO_LINK}
<h2>For employers</h2>
<ul>
<li>GOV.UK says the employee must give you at least 8 weeks' notice before a block of leave begins.</li>
<li>You cannot turn down a request for a block of leave if the employee is eligible and gives the right notice. You do not have to agree to the block being broken into shorter periods.</li>
<li>An employee has a right to up to 3 separate blocks. You can allow more if you wish.</li>
<li>The employee gives you a declaration that their partner meets the employment and income requirements.</li>
<li><b>Getting the money back:</b> GOV.UK says you can usually reclaim 92% of the shared parental pay, and may be able to reclaim 109% if you qualify for Small Employers' Relief.</li>
<li><b>Records:</b> keep them for at least 3 years from the end of the tax year they relate to.</li>
<li>GOV.UK's guide for employers says shared parental leave and pay are only available in England, Scotland and Wales.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{SH_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{SH_NOT}
</ul>
"""
faq13 = [
    ("How many weeks of shared parental leave can we take?",
     f"GOV.UK says you can share up to {SH['most_leave_weeks_to_share']} weeks of leave and up to {SH['most_pay_weeks_to_share']} weeks of pay between you. The number left to share is what remains of the 52 weeks of maternity leave and the 39 weeks of maternity pay after the birth parent has taken theirs."),
    ("How much is shared parental pay?",
     f"GOV.UK says it is {SH_RATE} a week or 90% of your average weekly earnings, whichever is lower. Acas says the rate is usually reviewed every year."),
    ("Who can get shared parental leave?",
     "GOV.UK says both parents must share responsibility for the child at birth. The parent taking the leave must be an employee who has been with the same employer for at least 26 weeks by the end of the 15th week before the due date. The other parent must have worked for at least 26 of the 66 weeks before the week the baby is due and earned at least £390 in total in 13 of those weeks."),
    ("How much do I need to earn to get shared parental pay?",
     f"GOV.UK says you must earn on average at least {SH_LEL} a week."),
    ("How much notice do I have to give for shared parental leave?",
     "GOV.UK says at least 8 weeks' written notice of your leave dates. Acas says a letter or an email will do."),
    ("Can my employer refuse shared parental leave?",
     "Acas says employers cannot refuse one continuous block of leave. They can refuse separate blocks with work in between if it does not suit the organisation. GOV.UK tells employers they cannot turn down a request for a block of leave if the employee is eligible and gives the right notice."),
    ("Can both parents be off work at the same time?",
     "Yes. GOV.UK says you can take leave at different times or both at the same time."),
    ("Can a self-employed parent get shared parental leave or pay?",
     "Acas says someone who is self-employed is not eligible for shared parental leave or pay. But if they pass the employment and earnings test, their partner could get it, as long as the partner is not also self-employed."),
]
guide("shared-parental-leave-pay-calculator/",
      "Shared parental leave and pay calculator UK: weeks to share",
      f"Free UK shared parental leave and pay calculator. Enter the weeks of maternity leave and pay taken to see the weeks left to share, and the pay: {SH_RATE} a week or 90% of average pay. With who qualifies and the notice to give.",
      g13, faq13,
      ["govuk_spl", "govuk_spl_get", "govuk_spl_birth", "govuk_spl_start", "govuk_spl_blocks", "govuk_spl_apply",
       "govuk_employers_spl", "govuk_employers_spl_eligibility", "govuk_employers_spl_entitlement",
       "govuk_employers_spl_starting", "govuk_employers_spl_blocks", "govuk_employers_spl_records",
       "govuk_employers_spl_help", "acas_spl", "acas_spl_eligibility", "acas_spl_pay", "acas_spl_planning"],
      SHARED_JS)

# ---------- Guide 14: adoption pay and leave calculator ----------
# Facts: facts.json "adoption". Read on GOV.UK (employee and employer guides) and Acas on the CHECKED date.
# How the calculator counts (see "how_the_calculator_counts" there). It is for UK adoptions only.
#  - Tell the employer by: the day matched plus 7 days. Earliest leave start: 14 days before the placement day.
#  - Leave: 52 weeks from its first day. Pay: 39 weeks from the same day. Notice for pay: 28 days before.
#  - Time in the job: the official pages do not say how "the week you were matched" is counted. So "long enough"
#    is only given when 26 full weeks had passed by the day of the match, "not long enough" only when 26 weeks
#    would not be reached even 6 days after it, and "too close to call" in between.
#  - Pay: 90% of the average weekly figure for 6 weeks, then the lower of that and the weekly rate for 33 weeks.
#    Each weekly figure is rounded to the penny before it is multiplied, so the sum shown adds up.
# To change a figure, change facts.json and run this script.
AD = facts["adoption"]
AD_RATE = f'£{AD["standard_weekly_rate_gbp"]:,.2f}'
AD_LEL = f'£{AD["lowest_weekly_pay_gbp"]}'
AD_W1 = AD["weeks_at_90_percent"]
AD_W2 = AD["weeks_at_lower_rate"]
AD_NOT = "\n".join(f"<li>{x}</li>" for x in AD["official_pages_do_not_say"])
AD_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in AD["where_the_pages_differ"])
AD_PLANNER = AD["official_planner"]
AD_EMP_CALC = AD["official_employer_calculator"]
AD_NEXT_SMP = AD.get("proposed_next_rate_for_maternity_pay_gbp")
AD_EX_HI = 400
AD_EX_HI_90 = AD_EX_HI * AD["percent_of_average_weekly_earnings"] / 100
AD_EX_HI_FIRST = AD_EX_HI_90 * AD_W1
AD_EX_HI_REST = AD["standard_weekly_rate_gbp"] * AD_W2
AD_EX_LO = 200
AD_EX_LO_90 = AD_EX_LO * AD["percent_of_average_weekly_earnings"] / 100
assert AD_EX_HI_90 > AD["standard_weekly_rate_gbp"] > AD_EX_LO_90, "the worked examples no longer sit either side of the weekly rate"
AD_NEXT_LI = (f'<li><b>From April 2027:</b> the figure usually changes each April. The government\'s <a href="{SRC["dwp_rates_2027"]}" rel="noopener">proposed rates for 2027 to 2028</a> '
              f'give £{AD_NEXT_SMP:,.2f} a week for maternity pay. We did not read the adoption pay line of that paper, so we give no proposed figure for adoption pay and the calculator uses {AD_RATE} for every week.</li>') if AD_NEXT_SMP else ""

ADOPT_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var RATE=__RATE__,PCT=__PCT__,LEL=__LEL__,W1=__W1__,W2=__W2__,LEAVE=__LEAVE__,EARLY=__EARLY__,TELL=__TELL__,PAYN=__PAYN__,JOBW=__JOBW__;
var APRIL=parseDay('2027-04-01');
var PLANNER='<a href="__PLANNER__" rel="noopener">GOV.UK\\'s adoption leave planner</a>';
function r2(n){return Math.round((n+1e-9)*100)/100;}
function gbp(n){return '£'+r2(n).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('aout').innerHTML=h+'</div>';$('aout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function hint(){
  var m=$('afreq').value==='month';
  $('apayhint').textContent=m?'Your usual monthly pay before tax. Your employer works out the real average from your payslips.':'Your usual weekly pay before tax. Your employer works out the real average from your payslips.';
  $('apay').placeholder=m?'e.g. 2000':'e.g. 450';
}
$('afreq').addEventListener('change',hint);hint();
var OTHER='<b>This is for UK adoptions through an adoption agency.</b> Adopting from overseas, using a surrogate or fostering for adoption? The dates are different. See those parts of this page.';
$('ago').addEventListener('click',function(){
  var match=parseDay($('amatch').value),place=parseDay($('aplace').value),leave=parseDay($('aleave').value),start=parseDay($('astart').value);
  var av=$('apay').value.trim(),month=$('afreq').value==='month',pay=av===''?null:parseFloat(av);
  if(!match&&!place&&!leave&&pay===null){box('warn','Please enter at least one date, or your pay',['Every box can be left empty, but the calculator needs something to work with.']);return;}
  if(pay!==null&&(isNaN(pay)||pay<=0)){box('warn','Please check your average pay, or leave it empty.');return;}
  if(match&&place&&place<match){box('warn','The day the child comes to live with you is before the day you were matched',['Please check the two dates.']);return;}
  var first=place?addDays(place,-EARLY):null;
  if(leave&&place&&leave<first){box('warn','That is too early for the leave to start',['GOV.UK says adoption leave can start up to 14 days before the date the child starts living with you. For '+nice(place)+' that is '+nice(first)+' at the earliest, by our count.',OTHER]);return;}
  if(leave&&place&&leave>place){box('warn','That is after the day the child comes to live with you',['GOV.UK tells employers that adoption leave starts on the date the child starts living with the employee, or up to 14 days before. Please pick a day from '+nice(first)+' to '+nice(place)+'.',OTHER]);return;}
  var job=null,jobLine='';
  if(start&&match){
    var done=addDays(start,JOBW*7-1);
    if(addDays(start,JOBW*7)<=match){job='long';jobLine='<b>Time in the job: long enough for the pay, by our count.</b> You started on '+nice(start)+' and had done 26 full weeks before you were matched on '+nice(match)+'. GOV.UK says you must have been continuously employed for at least 26 weeks by the week you were matched.';}
    else if(done<=addDays(match,6)){job='close';jobLine='<b>Time in the job: too close to call.</b> You started on '+nice(start)+' and finish 26 weeks in the job on '+nice(done)+', within a few days of the match on '+nice(match)+'. GOV.UK says you need 26 weeks "by the week you were matched", and the official pages do not say how that week is counted. Ask your employer, who can use GOV.UK\\'s calculator for employers.';}
    else{job='short';jobLine='<b>Time in the job: not long enough for the pay, by our count.</b> You started on '+nice(start)+' and would finish 26 weeks in the job on '+nice(done)+'. That is more than 6 days after the match on '+nice(match)+'. GOV.UK says you must have been continuously employed for at least 26 weeks by the week you were matched.';}
  }else if(start){jobLine='<b>Time in the job:</b> enter the day you were matched as well, to check the 26 weeks needed for the pay.';}
  else{jobLine='<b>Time in the job:</b> for the pay, GOV.UK says you must have been continuously employed by your employer for at least 26 weeks by the week you were matched with a child. The leave needs no time in the job.';}
  var payLines=[],payOk=null,total=0,awe=0;
  if(pay!==null){
    awe=month?pay*12/52:pay;
    if(month)payLines.push('<b>Your pay as a weekly figure: '+gbp(awe)+'.</b> That is '+gbp(pay)+' a month × 12 ÷ 52, the way HMRC tells employers to do it for maternity pay. The adoption pages we read do not give the sum, so treat it as a guide.');
    if(r2(awe)<LEL){
      payOk=false;
      payLines.push('<b>Average pay: too low for the pay, by our count.</b> GOV.UK says you must earn on average at least '+gbp(LEL)+' a week before tax. Yours is '+gbp(awe)+'.');
    }else{
      payOk=true;
      var ninety=r2(awe*PCT/100),flat=ninety>=RATE,lower=flat?RATE:ninety,firstSix=r2(ninety*W1),rest=r2(lower*W2);
      total=firstSix+rest;
      payLines.push('<b>First '+W1+' weeks: '+gbp(ninety)+' a week.</b> That is 90% of your average weekly pay of '+gbp(awe)+'. '+W1+' weeks is '+gbp(firstSix)+'.');
      if(flat)payLines.push('<b>Next '+W2+' weeks: '+gbp(RATE)+' a week.</b> 90% of your average weekly pay is '+gbp(ninety)+', which is not lower than '+gbp(RATE)+', and the law pays whichever is lower. '+W2+' weeks is '+gbp(rest)+'.');
      else payLines.push('<b>Next '+W2+' weeks: '+gbp(ninety)+' a week.</b> 90% of your average weekly pay is lower than '+gbp(RATE)+', and the law pays whichever is lower. '+W2+' weeks is '+gbp(rest)+'.');
      payLines.push('<b>Average pay: high enough.</b> GOV.UK says you must earn on average at least '+gbp(LEL)+' a week before tax.');
    }
  }
  var dates=[];
  if(match)dates.push('<b>Tell your employer by '+nice(addDays(match,TELL))+'.</b> GOV.UK says that within 7 days of being matched you must tell them how much leave you want, your leave start date and the date of placement. Acas says that if that is not possible, you must tell them as soon as you can.');
  if(place&&!leave)dates.push('<b>Your leave can start on any day from '+nice(first)+' to '+nice(place)+'.</b> GOV.UK says up to 14 days before the date the child starts living with you.');
  if(leave){
    var leaveEnd=addDays(leave,LEAVE*7-1),payEnd=addDays(leave,(W1+W2)*7-1),notice=addDays(leave,-PAYN);
    dates.push('<b>A full 52 weeks of leave would run to '+nice(leaveEnd)+'.</b> Counted from '+nice(leave)+'. You tell your employer how much leave you want. Acas says that if you give no return date, they will assume you return after 52 weeks.');
    dates.push('<b>39 weeks of pay would run to '+nice(payEnd)+'.</b> GOV.UK says the pay starts when you take your adoption leave. The leave is up to 52 weeks and the pay is for up to 39, so the last 13 weeks of a full year off have no statutory pay.');
    if(match&&notice<match)dates.push('<b>Notice for the pay: as soon as you can.</b> GOV.UK asks for at least 28 days\\' notice of when you want the pay to start. It tells employers this does not apply when the time between the match and the placement is less than that, which is the case here.');
    else dates.push('<b>Give notice for the pay by '+nice(notice)+'.</b> GOV.UK says you must give at least 28 days\\' notice of when you want the pay to start. It tells employers this does not apply when the time between the match and the placement is less than that.');
    if(payOk&&job!=='short'&&addDays(leave,(W1+W2)*7)>=APRIL)dates.push('<b>Weeks paid from April 2027 may be a little different.</b> The weekly figure usually changes each April. We did not read a proposed figure for adoption pay, so this sum uses '+gbp(RATE)+' for every week.');
  }else if(payOk&&job!=='short'){
    dates.push('<b>Weeks paid from April 2027 may be a little different.</b> The weekly figure usually changes each April. We did not read a proposed figure for adoption pay, so this sum uses '+gbp(RATE)+' for every week.');
  }
  var couple='<b>Only one of you can take it.</b> GOV.UK says only 1 person in a couple can take adoption leave. The other partner could get paternity leave instead.';
  var items=[];
  if(payOk===false||job==='short'){
    items=payLines.filter(function(t){return t.indexOf('First ')<0&&t.indexOf('Next ')<0&&t.indexOf('high enough')<0;});
    items.push(jobLine);
    items.push('<b>Your employer decides, not this page.</b> If they say no, GOV.UK says they must give you form SAP1 within 7 days of making their decision and explain why.');
    items.push('<b>You can still take adoption leave</b> if you are an employee and give the right notice. Acas says it is a right from the first day of your employment.');
    items.push('GOV.UK says you may get support from your local council instead, if you are adopting a child.');
    items=items.concat(dates);items.push(couple);items.push(OTHER);
    box('warn','It looks like you may not get statutory adoption pay from this employer',items);return;
  }
  if(payOk){
    items=payLines.concat([jobLine]).concat(dates);
    items.push('<b>Tax and National Insurance</b> will be deducted, GOV.UK says. These figures are before tax.');
    items.push('<b>This is the legal minimum.</b> Acas says your employer might offer a better adoption leave and pay scheme. Check your contract.');
    items.push('<b>Your employer works out the real figure</b> from your actual payslips. GOV.UK says they must confirm within 28 days how much you will get and when it will start and stop.');
    items.push(couple);items.push(OTHER);
    box(job==='close'?'warn':'','Statutory adoption pay: '+gbp(total)+'<br><span style="font-size:17px;font-weight:600">over '+(W1+W2)+' weeks, before tax'+(job==='close'?', if you have been in the job long enough':'')+'</span>',items);return;
  }
  items=dates.concat([jobLine]);
  items.push('<b>Add your pay</b> above to see how much statutory adoption pay the law sets.');
  items.push(couple);items.push(OTHER);
  box('','Your adoption leave dates',items);
});
})();
"""
ADOPT_JS = (ADOPT_JS.replace("__RATE__", str(AD["standard_weekly_rate_gbp"]))
            .replace("__PCT__", str(AD["percent_of_average_weekly_earnings"]))
            .replace("__LEL__", str(AD["lowest_weekly_pay_gbp"]))
            .replace("__W1__", str(AD_W1)).replace("__W2__", str(AD_W2))
            .replace("__LEAVE__", str(AD["leave_weeks"]))
            .replace("__EARLY__", str(AD["earliest_start_days_before_placement"]))
            .replace("__TELL__", str(AD["tell_employer_within_days"]))
            .replace("__PAYN__", str(AD["pay_notice_days"]))
            .replace("__JOBW__", str(AD["weeks_in_job_for_pay"]))
            .replace("__PLANNER__", AD_PLANNER))

g14 = f"""
<h1>Adoption pay and leave calculator: how much statutory adoption pay will I get?</h1>
<p class="lead">Enter your pay and your dates. See the legal minimum adoption pay, when your leave can start and end, and the days to tell your employer by. Free, in plain English, for people adopting a child through a UK adoption agency, and for small employers.</p>
<dl class="facts">
<div><dt>Leave</dt><dd>Up to {AD["leave_weeks"]} weeks, from your first day in a job</dd></div>
<div><dt>Pay</dt><dd>Up to {AD["most_pay_weeks"]} weeks</dd></div>
<div><dt>First {AD_W1} weeks</dt><dd>90% of your average weekly pay</dd></div>
<div><dt>Next {AD_W2} weeks</dt><dd>{AD_RATE} a week, or 90% of your average weekly pay if that is lower</dd></div>
</dl>

<div class="card" id="adoption-tool">
<h2 style="margin-top:0">Work out your adoption pay and dates</h2>
<label for="afreq">How are you paid?</label>
<select id="afreq">
<option value="week">Every week</option>
<option value="month">Every month</option>
</select>
<label for="apay">Your average pay before tax, in pounds (you can leave this empty)<span class="hint" id="apayhint">Your usual weekly pay before tax. Your employer works out the real average from your payslips.</span></label>
<input type="number" id="apay" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 450">
<label for="amatch">The day you were matched with a child (you can leave this empty)<span class="hint">The day the adoption agency told you that you had been matched.</span></label>
<input type="date" id="amatch">
<label for="aplace">The day the child is expected to start living with you (you can leave this empty)<span class="hint">The agency calls this the date of placement.</span></label>
<input type="date" id="aplace">
<label for="aleave">The day you want your leave to start (you can leave this empty)<span class="hint">Up to 14 days before the child starts living with you.</span></label>
<input type="date" id="aleave">
<label for="astart">The day you started this job (you can leave this empty)<span class="hint">Used to check the 26 weeks in the job that the pay needs.</span></label>
<input type="date" id="astart">
<button id="ago" type="button">Show my adoption pay and dates</button>
<div id="aout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>How much the pay is</h2>
<ul>
<li>GOV.UK says Statutory Adoption Pay is paid for <b>up to {AD["most_pay_weeks"]} weeks</b>.</li>
<li><b>First {AD_W1} weeks:</b> 90% of your average weekly earnings.</li>
<li><b>Next {AD_W2} weeks:</b> {AD_RATE} or 90% of your average weekly earnings, whichever is lower.</li>
<li><b>An example:</b> average weekly pay of £{AD_EX_HI}. 90% is {gbp(AD_EX_HI_90)}, so the first {AD_W1} weeks come to £{AD_EX_HI_FIRST:,.2f}. {gbp(AD_EX_HI_90)} is more than {AD_RATE}, so the next {AD_W2} weeks are {AD_RATE} each, which is £{AD_EX_HI_REST:,.2f}. In all £{AD_EX_HI_FIRST + AD_EX_HI_REST:,.2f} before tax.</li>
<li><b>An example on lower pay:</b> average weekly pay of £{AD_EX_LO}. 90% is {gbp(AD_EX_LO_90)}, which is lower than {AD_RATE}, so all {AD["most_pay_weeks"]} weeks are {gbp(AD_EX_LO_90)} each. In all £{AD_EX_LO_90 * AD["most_pay_weeks"]:,.2f} before tax.</li>
<li>These two examples are our own sums. The official pages we read give the rule but no worked example.</li>
<li>GOV.UK says the pay is paid in the same way as your wages, for example monthly or weekly, and that tax and National Insurance will be deducted.</li>
<li>The pay starts when you take your adoption leave.</li>
{AD_NEXT_LI}
</ul>

<h2>How much leave you get</h2>
<ul>
<li>GOV.UK says Statutory Adoption Leave is <b>{AD["leave_weeks"]} weeks</b>: 26 weeks of "Ordinary Adoption Leave" and 26 weeks of "Additional Adoption Leave".</li>
<li>Acas says you have the right to adoption leave <b>from the first day of your employment</b>.</li>
<li>The leave is up to 52 weeks and the pay is for up to 39. So the last 13 weeks of a full year off have no statutory pay.</li>
<li><b>Only one of you can take it.</b> GOV.UK says only 1 person in a couple can take adoption leave. Acas says you should decide between yourselves who will get it.</li>
</ul>

<h2>When the leave can start</h2>
<ul>
<li><b>UK adoptions:</b> GOV.UK says up to {AD["earliest_start_days_before_placement"]} days before the date the child starts living with you. It tells employers the leave starts on the date the child starts living with the employee, or up to 14 days before the expected placement date.</li>
<li><b>Overseas adoptions:</b> when the child arrives in the UK, or within {AD["overseas_start_within_days"]} days of that date.</li>
<li><b>If you have used a surrogate:</b> the day the child is born, or the day after.</li>
<li>GOV.UK has <a href="{AD_PLANNER}" rel="noopener">its own planner</a> for working out the dates of your adoption leave.</li>
</ul>

<h2>Who can get the leave</h2>
<ul>
<li>GOV.UK says you must be an employee, give the correct notice, and give proof of the adoption or surrogacy if your employer asks for it.</li>
<li>Acas says you must also have been matched with a child through an adoption agency.</li>
<li>No length of time in the job is needed for the leave.</li>
</ul>

<h2>Who can get the pay</h2>
<ul>
<li>GOV.UK says you must have been <b>continuously employed by your employer for at least {AD["weeks_in_job_for_pay"]} weeks</b> by the week you were matched with a child.</li>
<li>You must <b>earn on average at least {AD_LEL} a week</b> before tax.</li>
<li>You must give the correct notice, and give proof of the adoption or surrogacy.</li>
<li>Acas says you must be classed as employed for tax purposes. It says that includes anyone who has their tax paid automatically through PAYE, for example employees and agency workers.</li>
<li>Acas says workers who pay tax through self-assessment are not eligible for statutory adoption pay.</li>
<li>If your employer decides you are not eligible, GOV.UK says they must give you form SAP1 within {AD["refusal_form_days"]} days of making their decision and explain why.</li>
<li>If you disagree with the amount, or your employer cannot pay it, GOV.UK says to contact the Statutory Payment Disputes Team.</li>
</ul>

<h2>Who cannot get it</h2>
<p>GOV.UK says you do not qualify for Statutory Adoption Leave or Pay if you:</p>
<ul>
<li>arrange a private adoption</li>
<li>become a special guardian or kinship carer</li>
<li>adopt a stepchild</li>
<li>adopt a family member</li>
</ul>
<p>GOV.UK says you may get support from your local council instead, if you are adopting a child.</p>

<h2>Telling your employer</h2>
<ul>
<li><b>Within {AD["tell_employer_within_days"]} days of being matched</b> with a child, GOV.UK says you must tell your employer how much leave you want, your leave start date and the "date of placement", which is the date the child is placed with you.</li>
<li>Acas says that if that is not possible, you must tell them as soon as you can.</li>
<li>Your employer can ask for this in writing, and for proof of the adoption.</li>
<li>Your employer must confirm your leave start and end dates <b>within {AD["employer_confirms_within_days"]} days</b>.</li>
<li><b>For the pay,</b> GOV.UK says you must give at least {AD["pay_notice_days"]} days' notice of when you want it to start. It tells employers this does not apply if the time between the child being matched and placed is less than that.</li>
<li>Your employer must confirm within 28 days how much Statutory Adoption Pay you will get and when it will start and stop.</li>
<li><b>If the date of placement changes,</b> GOV.UK says you must tell your employer within 28 days.</li>
<li><b>Proof:</b> GOV.UK says you must give proof of adoption to get the pay. For the leave, proof is only needed if your employer asks. The proof must show your name and address and that of the agency, the match date (for example the matching certificate) and the date of placement (for example a letter from the agency).</li>
</ul>

<h2>Time off for adoption appointments</h2>
<ul>
<li>GOV.UK says that if you get adoption leave, you can also get <b>paid time off work to attend {AD["paid_appointments"]} adoption appointments</b> after you have been matched with a child.</li>
<li>Acas says each appointment can be up to {AD["appointment_hours_each"]} hours, including travel, and that this is for appointments the adoption agency has arranged or asked for.</li>
<li>Acas says a partner can take unpaid time off work for {AD["partner_unpaid_appointments"]} adoption appointments.</li>
</ul>

<h2>During the leave, and going back to work</h2>
<ul>
<li><b>Keeping in touch days:</b> Acas says you can choose to work for up to {AD["keeping_in_touch_days"]} days during your adoption leave without it affecting your leave or pay. It says that if you work more than 10, your adoption leave and pay automatically end by law.</li>
<li><b>Holiday:</b> Acas says you still build up your holiday entitlement as normal during adoption leave. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows the legal minimum.</li>
<li><b>Your job:</b> Acas says that after up to 26 weeks of leave you have the right to return to the same job. After more than 26 weeks you return to the same job unless your employer has a good reason to offer you another one.</li>
<li><b>Changing your return date:</b> GOV.UK says you must give your employer at least {AD["return_date_notice_weeks"]} weeks' notice. Acas says shorter notice is possible only if your employer agrees.</li>
<li>Acas says there is extra redundancy protection for employees who take adoption leave, and that your employer should not dismiss you or treat you unfairly just because you are taking it.</li>
</ul>

<h2>Your partner</h2>
<ul>
<li>GOV.UK says the other partner could get paternity leave instead. Acas says they might be able to get paternity leave and pay.</li>
<li>Our <a href="../paternity-pay-calculator/#adoption">paternity pay page</a> has the rules for paternity leave and pay in an adoption or a surrogacy, read on GOV.UK on 1 December 2026: who can get it, the 26 weeks for the pay, when the leave can start and the 7 days to claim. Its calculator is written for births.</li>
<li>GOV.UK says you may also be eligible to take Shared Parental Leave and Pay. Our <a href="../shared-parental-leave-pay-calculator/#adoption">shared parental leave page</a> has the tests for adopters and parents using a surrogate, read on GOV.UK on 1 December 2026. Its calculator is written for births too.</li>
<li>Having a baby instead? See our <a href="../maternity-pay-calculator/">maternity pay calculator</a>. The weekly figures are the same.</li>
</ul>

<h2>Adopting from overseas</h2>
<ul>
<li>GOV.UK says the requirements for the pay are the same, except that you must have been continuously employed by your employer for at least 26 weeks when you start getting adoption pay.</li>
<li>If you are adopting from overseas with a partner you must also sign form SC6. GOV.UK says this confirms you are not taking paternity leave or pay.</li>
<li>Tell your employer the date of your "official notification" and when you expect the child to arrive in the UK. GOV.UK says you must usually do this within 28 days of getting the notification.</li>
<li>Tell them the actual date the child arrives in the UK within 28 days of that date.</li>
<li>Tell them how much leave you want and your start date, giving 28 days' notice.</li>
<li>The calculator above is not for overseas adoptions.</li>
</ul>

<h2>Surrogacy</h2>
<ul>
<li>GOV.UK says the requirements for the pay are the same if you are in a surrogacy arrangement, except that you must have been continuously employed by your employer for at least 26 weeks by the 15th week before the baby is due.</li>
<li>You must also intend to apply for a parental order, and expect the order to be granted.</li>
<li>Tell your employer the due date and when you want to start your leave at least {AD["surrogacy_tell_weeks_before_due"]} weeks before the expected week of birth.</li>
<li>Acas says you must apply to become the legal parent within 6 months of the child's birth.</li>
<li>GOV.UK says that if you are genetically related to the child (the egg or sperm donor), you can choose to get paternity leave and pay instead. You cannot get both.</li>
<li>The calculator above is not for surrogacy.</li>
</ul>

<h2>Fostering for adoption</h2>
<ul>
<li>GOV.UK says that if you are eligible for adoption pay and leave, you will receive them from when the child comes to live with you.</li>
<li>Acas says to tell your employer within 7 days of the placement being confirmed, and that the proof can be a letter from the adoption agency.</li>
</ul>

<h2>If the placement ends</h2>
<ul>
<li>Acas says your adoption leave will end {AD["placement_ends_leave_weeks"]} weeks after the placement ended if the agency says the placement cannot happen, if the child dies during adoption leave, or if the child is returned to the adoption agency.</li>
<li>The pages we read do not say what happens to the pay.</li>
</ul>

{NEO_LINK}
<h2>For employers</h2>
<ul>
<li>GOV.UK says you cannot refuse adoption leave or change the amount of leave employees want to take off.</li>
<li>You can refuse Statutory Adoption Pay if the employee does not qualify. Give them form SAP1 within 7 days of your decision. They must get it within 28 days of their request for the pay or the date they were matched with the child, whichever is earlier.</li>
<li>GOV.UK says you can delay the start of the leave if the employee has no reasonable excuse for giving the wrong amount of notice. To delay it, write to them within 28 days of their leave request.</li>
<li>You have 28 days to write to the employee confirming their leave start and end date.</li>
<li>Notice does not have to be in writing unless you ask for it.</li>
<li><b>Getting the money back:</b> GOV.UK says you can usually reclaim 92% of the pay, and may be able to reclaim 109% if you qualify for Small Employers' Relief.</li>
<li><b>Records:</b> keep them for {AD["records_years"]} years from the end of the tax year they relate to. They include the proof of adoption, the date the pay started, the payments you made and reclaimed, and any weeks you did not pay and why.</li>
<li>GOV.UK has <a href="{AD_EMP_CALC}" rel="noopener">its own calculator for employers</a>, which it says works out the matching week, the relevant period, the notice period and the adoption pay.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{AD_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{AD_NOT}
</ul>
"""
faq14 = [
    ("How much is statutory adoption pay?",
     f"GOV.UK says it is 90% of your average weekly earnings for the first {AD_W1} weeks, then {AD_RATE} or 90% of your average weekly earnings, whichever is lower, for the next {AD_W2} weeks."),
    ("How long is adoption leave?",
     "GOV.UK says Statutory Adoption Leave is 52 weeks: 26 weeks of Ordinary Adoption Leave and 26 weeks of Additional Adoption Leave. Statutory Adoption Pay is paid for up to 39 weeks."),
    ("How long do I need to be in my job to get adoption pay?",
     "GOV.UK says you must have been continuously employed by your employer for at least 26 weeks by the week you were matched with a child. Acas says the leave is a right from the first day of your employment."),
    ("How much do I need to earn to get adoption pay?",
     f"GOV.UK says you must earn on average at least {AD_LEL} a week before tax."),
    ("When can adoption leave start?",
     "For UK adoptions, GOV.UK says up to 14 days before the date the child starts living with you. For overseas adoptions, when the child arrives in the UK or within 28 days of that date. If you have used a surrogate, the day the child is born or the day after."),
    ("When do I have to tell my employer I am adopting?",
     "GOV.UK says that within 7 days of being matched with a child you must tell your employer how much leave you want, your leave start date and the date of placement. For the pay you must give at least 28 days' notice."),
    ("Can both adoptive parents take adoption leave?",
     "No. GOV.UK says only 1 person in a couple can take adoption leave. The other partner could get paternity leave instead, and you may also be eligible for Shared Parental Leave and Pay."),
    ("Can I get adoption leave if I adopt my stepchild?",
     "GOV.UK says you do not qualify for Statutory Adoption Leave or Pay if you adopt a stepchild, adopt a family member, arrange a private adoption, or become a special guardian or kinship carer."),
    ("Do I get paid time off for adoption appointments?",
     "GOV.UK says that if you get adoption leave, you can also get paid time off work to attend 5 adoption appointments after you have been matched with a child. Acas says a partner can take unpaid time off for 2."),
]
guide("adoption-pay-leave-calculator/",
      "Adoption pay and leave calculator UK: how much will I get?",
      f"Free UK statutory adoption pay (SAP) calculator. Enter your pay and dates to see your adoption pay: 90% of average pay for 6 weeks, then {AD_RATE} a week for 33 weeks. With leave dates and the notice to give.",
      g14, faq14,
      ["govuk_adoption", "govuk_adoption_leave", "govuk_adoption_pay", "govuk_adoption_eligibility", "govuk_adoption_claim",
       "govuk_employers_adoption", "govuk_employers_adoption_eligibility", "govuk_employers_adoption_notice",
       "govuk_employers_adoption_proof", "govuk_employers_adoption_refusing", "govuk_employers_adoption_records",
       "govuk_employers_adoption_help"]
      + (["dwp_rates_2027"] if AD_NEXT_SMP else []) +
      ["acas_adoption", "acas_adoption_telling", "acas_adoption_proof", "acas_adoption_planning",
       "acas_adoption_returning", "acas_surrogacy_adoption"],
      ADOPT_JS)

# ---------- Guide: probation periods ----------
# Every rule here is on one of the five Acas probation pages (see "probation" in facts.json). The tool only compares two
# dates: the start date plus the probation length (and any extension), and the day protection from unfair dismissal is
# due to begin, worked out the same way as the date tool on the other guides. The comparison is the site's own.
PB = facts["probation"]
PB_EXPECT = "\n".join(f"<li>{e(x)}</li>" for x in PB["expectations"])
PB_COVERS = "\n".join(f"<li>{e(x)}</li>" for x in PB["review_covers"])
PB_PLAN = "\n".join(f"<li>{e(x)}</li>" for x in PB["extension_plan"])
PB_NOT = "\n".join(f"<li>{x}</li>" for x in PB["official_pages_do_not_say"])
PROBATION_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var CHANGE=parseDay('__CHANGE__');
function months(n){return n+(n===1?' month':' months');}
$('pgo').addEventListener('click',function(){
  var s=parseDay($('pstart').value);
  if(!s){$('pout').innerHTML='<div class="result warn"><div class="big">Please enter the start date.</div></div>';return;}
  var len=+$('plen').value,ext=+$('pext').value,total=len+ext;
  var pEnd=addMonths(s,total),six=addMonths(s,6),two=addMonths(s,24),now=todayDay(),from,why;
  if(two<CHANGE){from=two;why='2 years in the job is reached on <b>'+nice(two)+'</b>. That is before the rule changes on 1 January 2027, so the 2-year rule decides it.';}
  else if(six<=CHANGE){from=CHANGE;why='6 months in the job is reached on <b>'+nice(six)+'</b>, '+(six<CHANGE?'before the rule changes':'the day the rule is due to change')+'. Acas says someone will be protected if they already have at least 6 months\\' service on 1 January 2027. If the job ends before that day, the 2-year rule still applies.';}
  else{from=six;why='That is the day 6 months in the job is reached. It is after 1 January 2027, when the 6-month rule is due to start.';}
  var gap=Math.round((from-pEnd)/86400000),items=[];
  items.push('<b>The probation:</b> '+months(len)+(ext?' plus an extension of '+months(ext)+', which is '+months(total)+' in all':'')+'. '+months(total)+' after the start date is <b>'+nice(pEnd)+'</b>.');
  items.push('<b>Protection from unfair dismissal</b> '+(from<=now?'began':'is due to begin')+' on <b>'+nice(from)+'</b>. '+why);
  var kind,big;
  if(gap>0){
    kind='ok';big='By our count, this probation is over before protection from unfair dismissal begins';
    items.push('That leaves <b>'+gap+(gap===1?' day':' days')+'</b> between the two dates.');
    if(gap<=14)items.push('<b>That is a small gap.</b> The government says the legal minimum notice (1 week, once someone has worked for a month) counts as time in the job, whether or not it is given. A dismissal in the last week or two before the date can fall on the other side of it. Get advice first.');
    items.push('Acas says employers might want probation to end before protection begins, but that this "does not avoid legal risks". Protection from discrimination, whistleblowing rights and the contract all apply during probation.');
  }else{
    kind='warn';big=gap===0?'This probation runs right up to the day protection from unfair dismissal begins':'This probation runs past the day protection from unfair dismissal begins';
    if(gap<0)items.push('The probation would still be running for <b>'+(-gap)+(gap===-1?' day':' days')+'</b> after protection begins.');
    items.push('From <b>'+nice(from)+'</b> the employer needs a <b>fair reason</b> and a <b>fair process</b> to dismiss'+(gap<0?', even if the probation has not finished':'')+'. Protection depends on time in the job, not on what the probation wording says.');
    items.push('Acas says having protection does not mean an employee cannot be dismissed. Employers can still dismiss fairly after 6 months.');
    if(ext)items.push('Extending a probation does not move the day protection begins.');
  }
  items.push('We count to the same day of the month. A contract may count the last day of probation differently, and the official pages do not spell out how the 6 months is counted to the day. Within a week or so of a date, get advice.');
  items.push('For a job that is ending, use the <a href="../unfair-dismissal-checker/">full checker</a>, which looks at the last day of the job too.');
  $('pout').innerHTML='<div class="result '+kind+'"><div class="big">'+big+'</div><ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul></div>';
  $('pout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""".replace("__CHANGE__", UD["starts"])
PB_LEN = "".join(f'<option value="{n}"{" selected" if n == 6 else ""}>{n} month{"" if n == 1 else "s"}</option>' for n in range(1, 13))
PB_EXT = '<option value="0">No extension</option>' + "".join(f'<option value="{n}">{n} month{"" if n == 1 else "s"}</option>' for n in (1, 2, 3, 4, 5, 6))
g_pb = f"""
<h1>Probation periods: the rules, and how they fit the 6-month rule</h1>
<p class="lead">No law says a job must have a probation period, or how long one can be. But from 1 January 2027 protection from unfair dismissal is due to begin after 6 months in a job in England, Scotland and Wales, so the length of a probation matters more than it did. This is what Acas says, for staff and for small employers, with a tool for your own dates.</p>
<dl class="facts">
<div><dt>Does the law require one?</dt><dd>No</dd></div>
<div><dt>How long can it be?</dt><dd>Any length</dd></div>
<div><dt>Unfair dismissal protection</dt><dd>After 6 months, from 1 January 2027</dd></div>
<div><dt>Extending a probation</dt><dd>Confirm it before the first period ends</dd></div>
</dl>
<div class="card" id="probation-tool">
<h2 style="margin-top:0">Does the probation end before protection begins?</h2>
<label for="pstart">The first day in the job</label>
<input type="date" id="pstart">
<label for="plen">Length of the probation period <span class="hint">As written in the contract or written statement.</span></label>
<select id="plen">{PB_LEN}</select>
<label for="pext">Any extension <span class="hint">Leave as "No extension" if there is none.</span></label>
<select id="pext">{PB_EXT}</select>
<button id="pgo" type="button">Compare the dates</button>
<div id="pout" aria-live="polite"></div>
</div>
<p>{NOT_YET}</p>

<h2>The basics</h2>
<ul>
<li><b>No legal requirement.</b> Acas says there is no legal requirement to have a probation period, and they can be any length of time.</li>
<li><b>What it is for.</b> Acas says probation can help to identify an employee's training needs and give them the support they need to do the job well.</li>
<li><b>The terms must be written down.</b> Acas says employers must set out the terms and conditions of probation in the employee's written statement of employment particulars, or in the contract if there is one. They should also be in any relevant policy. Our page on the <a href="../written-statement-of-employment/">written statement</a> sets out what else must be in it.</li>
<li><b>Say what passing looks like.</b> Acas says employers should set out expectations for successfully completing probation. Its examples:
<ul>
{PB_EXPECT}
</ul></li>
<li><b>Managers.</b> Acas says employers should make sure managers are trained in handling probation periods.</li>
</ul>

<h2>Your rights during probation</h2>
<p>Acas says "day one" employment rights apply during a probation period. They include:</p>
<ul>
{DAY_ONE}
</ul>
<ul>
<li><b>Sick leave and sick pay.</b> Acas says employees can take time off sick during probation, following the employer's usual process, and are entitled to sick pay. Our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a> shows the legal minimum.</li>
<li><b>Pension.</b> Acas says an employer can delay enrolment for up to 3 months, and must enrol an employee who asks.</li>
<li><b>Notice from the employer.</b> Acas says the employer must give the correct notice to end someone's employment. Our <a href="../notice-period-calculator/">notice period calculator</a> shows the legal minimum, which is 1 week once someone has worked for a month.</li>
<li><b>Leaving during probation.</b> Acas says an employee must give the correct notice too: the legal minimum, or the notice set out in the contract or written statement.</li>
</ul>

<h2>Review meetings</h2>
<ul>
<li>Acas says probation reviews should always involve meeting the employee to discuss their progress, and the meeting should be one-to-one.</li>
<li><b>How many is up to the employer.</b> Acas says employers should decide how many reviews to have and when. It describes regular formal reviews during the probation and a final review to discuss the outcome.</li>
<li>Acas says employees should also have regular informal check-ins throughout probation.</li>
<li><b>Keep a record.</b> Acas says managers should keep records of probation reviews and share them with the employee after each meeting.</li>
<li><b>Off sick on the day?</b> Acas says the employer should rearrange the review.</li>
<li><b>Inviting someone to a review?</b> See <a href="../probation-review-meeting-letter/">what to put in a probation review meeting letter</a>.</li>
<li><b>Starting someone new?</b> See <a href="../probation-plan-for-new-starter/">what to set out in a probation plan</a>.</li>
<li><b>Counting the 6 months?</b> See <a href="../continuous-employment-six-months/">when continuous employment starts and which weeks count</a>.</li>
</ul>
<p>Acas says a review is a chance to:</p>
<ul>
{PB_COVERS}
</ul>

<h2>Passing probation</h2>
<ul>
<li>Acas says that when an employee successfully completes probation, the employer should confirm it in writing, for example in a letter or email.</li>
<li><b>Terms can change.</b> Acas says employees should check which terms change when they complete probation. They might get more benefits, or a longer notice period. It says the employer must give the employee their new terms of employment.</li>
<li><b>If you do not understand what is expected,</b> Acas says to raise it early with your employer.</li>
</ul>

<h2>Extending a probation period</h2>
<ul>
<li><b>When.</b> Acas says an employer might extend probation when the employee's performance is not satisfactory at the end of it and they are likely to improve with more support or training.</li>
<li><b>Clear conditions.</b> Acas says an employer should have clear conditions for when it can extend probation, explained in the probation policy if there is one.</li>
<li><b>In writing.</b> Acas says the employer should tell the employee in writing about an extension, and must do so if the terms of probation are part of the employee's contract.</li>
<li><b>Before the first period ends.</b> Acas says to confirm an extension before the original probation period ends, and that "failing to do this could be a breach of contract".</li>
<li><b>Update the written statement.</b> Acas says to update the employee's written statement of employment particulars within one month.</li>
<li><b>Time off work.</b> Acas says an employee who has been off work can still pass without an extension, and the employer can use reasonable evidence of performance to decide. If absence means performance cannot be properly assessed, it might be appropriate to extend. Acas says employers must not discriminate in the way they handle extensions due to absence.</li>
<li><b>The full rules, and what to agree:</b> see <a href="../extend-probation-period/">extending a probation period</a>.</li>
<li><b>An extension does not move the 6-month point.</b> Protection from unfair dismissal depends on time in the job, not on the probation wording. The tool at the top shows both dates.</li>
</ul>
<p>Acas says the plan for an extension should cover:</p>
<ul>
{PB_PLAN}
</ul>

<h2>Dismissal during probation</h2>
<ul>
<li><b>A last resort.</b> Acas says dismissing an employee during probation should be a last resort. It also says that if an employee still fails their probation, they are likely to be dismissed.</li>
<li><b>Notice.</b> Acas says the employer must give the correct notice.</li>
<li><b>Process and reasons.</b> Acas says the employer should follow a fair procedure and give the reasons in writing, for example in a letter or email.</li>
<li><b>Someone with you.</b> Acas says employees have a right to ask to be accompanied to meetings that could result in dismissal. It says this right might not apply to some or all probation review meetings, but employers can offer it if they want to. See our page on the <a href="../right-to-be-accompanied/">right to be accompanied</a>.</li>
<li><b>Disabled employees.</b> Acas says employers must make reasonable adjustments, which might include allowing an employee to be accompanied to review meetings.</li>
<li><b>Appeals.</b> Acas says a probation policy should include how to appeal decisions, including probation reviews and the final outcome.</li>
<li><b>The steps of a fair process.</b> Our guide to <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a> sets out what the Acas Code of Practice says, with a list to tick through.</li>
<li><b>Some rights need no time in the job.</b> Protection from discrimination and from dismissal for an "automatically unfair" reason applies from the first day. Our <a href="../first-six-months-in-a-job/">guide to the first 6 months</a> lists them.</li>
</ul>

<h2>Probation and the 6-month rule</h2>
<ul>
<li>Acas says the Employment Rights Act 2025 does not affect probation periods. There is still no legal requirement to have one, and they can be any length.</li>
<li>Acas says that from 1 January 2027 protection from unfair dismissal will become a right after 6 months in a job, and someone will be protected if they already have at least 6 months' service on that day.</li>
<li>Acas says employers might want probation periods to end before someone gets that protection, but that this "does not avoid legal risks".</li>
<li>Acas also says probations of 6 months or less might not be appropriate for all roles.</li>
<li>Acas says having protection does not mean an employee cannot be dismissed. Employers can still dismiss employees fairly after 6 months.</li>
<li>The government says: if you use a contractual probation period, consider how it will work with a 6-month qualifying period. Our <a href="../employers-unfair-dismissal-2027/">guide for small employers</a> has the rest.</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says four parts of probation belong in writing: the terms of the probation, in the written statement or the contract if there is one; a record of each review, shared with the employee after the meeting; a pass, confirmed in a letter or email; and any extension, which the employer should tell the employee about in writing before the original probation period ends. A dismissal during probation should come with the reasons in writing too.", ["Probation plan for a new starter", "Probation review record", "Letter: probation passed", "Letter: probation extended"])}
<h2>A short list for employers</h2>
<p>This is our own plain checklist, built from the official points above. It is not a legal requirement.</p>
<ol>
<li><b>Work out both dates for each new starter</b> with the tool at the top: the end of probation, and the day protection begins.</li>
<li><b>Choose a length that suits the role.</b> A short probation is not right for every job, as Acas points out.</li>
<li><b>Put the reviews in the diary on day one,</b> with the final review well before the end date, so there is time to confirm an extension before the first period runs out.</li>
<li><b>Write up each review</b> and give the employee a copy.</li>
<li><b>Check the written terms</b> say what passing looks like and when the probation can be extended.</li>
<li><b>Confirm the result in writing,</b> whether it is a pass, an extension or a dismissal.</li>
</ol>

<h2>What the official pages do not say</h2>
<ul>
{PB_NOT}
</ul>
"""
faq_pb = [
    ("Is a probation period a legal requirement?",
     "No. Acas says there is no legal requirement to have a probation period, and they can be any length of time. Acas says employers must set out the terms of probation in the written statement of employment particulars, or the contract if there is one."),
    ("How long can a probation period be?",
     "Any length. Acas does not give a usual length. It says probations of 6 months or less might not be appropriate for all roles. From 1 January 2027, protection from unfair dismissal is due to begin after 6 months in a job, whatever the probation wording says."),
    ("Can my employer extend my probation?",
     "Acas says an employer might extend probation when performance is not satisfactory at the end of it and the employee is likely to improve with more support or training. It says to confirm an extension before the original probation period ends, and that failing to do this could be a breach of contract."),
    ("Does a probation of under 6 months avoid the new unfair dismissal rule?",
     "It can mean the probation ends before protection begins, but Acas says this does not avoid legal risks. Protection from discrimination, whistleblowing rights and the contract apply during probation. Protection from unfair dismissal depends on time in the job, and the government says legal minimum notice counts as time in the job."),
    ("Can I be dismissed during my probation period?",
     "Yes, but Acas says it should be a last resort. The employer must give the correct notice, and should follow a fair procedure and give the reasons in writing. Protection from discrimination and from dismissal for an automatically unfair reason needs no minimum time in the job."),
    ("Do I get sick pay and holiday during probation?",
     "Acas says day one rights apply during probation, including the minimum wage and paid holiday. It also says employees can take time off sick during probation and are entitled to sick pay."),
]
guide("probation-period-rules/",
      "Probation period rules: reviews, extensions and the 2027 change",
      "What Acas says on probation periods: length, reviews, extending, passing and dismissal, with a tool that shows if a probation ends before protection begins.",
      g_pb, faq_pb,
      ["acas_probation", "acas_probation_process", "acas_probation_reviews", "acas_probation_extension", "acas_probation_dismissal",
       "acas", "employer", "factsheet", "acas_notice_dismissal"],
      PROBATION_JS)

# ----- Guide: probation review meeting letter (what to say), for small employers -----
# Facts: facts.json "probation" (Acas reviews and dismissal pages read again on 1 December 2026, see reviews_reread).
# The list of what to put in the invitation is the site's own and the page says so. Leads to the free sample letter
# and to the kit (shop.try_line and shop.writing).
PRM_CHECKED = "1 December 2026"
g_prm = f"""
<h1>Probation review meeting letter: what to say, and what Acas expects</h1>
<p class="lead">If you have a new starter on probation, Acas says each review should be a one-to-one meeting, and that the employee should get the facts beforehand so they can prepare. A short letter or email inviting them is an easy way to do both. This page sets out what Acas says about probation reviews, what we suggest putting in the invitation, and what to do after the meeting. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>A meeting?</dt><dd>Always, one-to-one</dd></div>
<div><dt>How many reviews?</dt><dd>The employer decides</dd></div>
<div><dt>Notes of the meeting</dt><dd>Keep them and share them after</dd></div>
<div><dt>Bringing someone</dt><dd>May not apply, but you can offer it</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>What Acas says about review meetings</h2>
<ul>
<li><b>Always a meeting.</b> Acas says probation reviews "should always involve meeting with an employee to discuss their progress", and that the meeting should be one-to-one.</li>
<li><b>How many, and when, is up to you.</b> Acas says employers should decide how many reviews to have and when to have them. It describes regular formal reviews during the probation and a final review to discuss the outcome.</li>
<li><b>Informal check-ins too.</b> Acas says employees should also have regular informal check-ins throughout their probation.</li>
<li><b>Share the facts before the meeting.</b> Acas says: "Managers should share this information with the employee before the review meeting." It means the probation expectations, the work done so far, feedback received and performance information, so the employee can prepare what they want to discuss.</li>
<li><b>Off sick on the day?</b> Acas says the employer should rearrange the review. After a long absence, it says to consider whether it is linked to a disability, whether reasonable adjustments might help, and whether extending the probation is right.</li>
</ul>
<p>Acas says a review is a chance to:</p>
<ul>
{PB_COVERS}
</ul>

<h2>Can the employee bring someone?</h2>
<ul>
<li>Acas says employees have a right to ask to be accompanied to meetings that could result in dismissal.</li>
<li>It says that right "might not apply for some or all" probation review meetings, but employers can offer it if they want to.</li>
<li><b>Disabled employees.</b> Acas says employers must make reasonable adjustments for disabled employees, and that this might include allowing them to be accompanied to review meetings. Someone does not have to tell you they are disabled, so it helps to say in the letter that you can make adjustments.</li>
<li>If the meeting could lead to dismissal, see our page on the <a href="../right-to-be-accompanied/">right to be accompanied</a>.</li>
</ul>

<h2>What to put in the invitation</h2>
<p>Acas does not say the invitation must be in writing, or how much notice to give. This is our own list, built from what Acas asks for above. It is not a legal requirement.</p>
<ol>
<li><b>The day, time and place,</b> and that it is a one-to-one meeting.</li>
<li><b>Which review it is,</b> for example the 3-month review of a 6-month probation, or the final review.</li>
<li><b>What you will talk about:</b> progress against the expectations set for the probation, feedback, wellbeing, and what they need to do the job well.</li>
<li><b>The information you are sharing in advance,</b> such as their targets and any performance figures, so they can prepare.</li>
<li><b>That they can ask questions or raise concerns</b> at the meeting.</li>
<li><b>Whether they may bring someone,</b> if you choose to offer it, and that they can ask for any adjustments they need.</li>
<li><b>What happens after:</b> you will write up the meeting and give them a copy.</li>
<li><b>Enough time.</b> Send it far enough ahead for them to prepare. Acas gives no set number of days.</li>
</ol>

<h2>After the meeting</h2>
<ul>
<li><b>Write it up and share it.</b> Acas says managers should keep records of probation reviews and share them with the employee after each review meeting. It says employers must keep records in line with UK GDPR, and that records can help prevent disputes.</li>
<li><b>A pass.</b> Acas says to confirm it in writing, for example in a letter or email, and to give the employee their new terms of employment. See the <a href="../probation-passed-letter/">probation passed letter</a>.</li>
<li><b>An extension.</b> Acas says to tell the employee in writing, and to confirm it before the original probation period ends: failing to do this "could be a breach of contract". Our <a href="../probation-period-rules/">guide to probation periods</a> has the rest.</li>
<li><b>If it is not working out.</b> Acas says dismissing during probation should be a last resort, with the correct notice, a fair procedure and the reasons in writing. See the <a href="../probation-dismissal-letter/">probation dismissal letter</a> and <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a>.</li>
<li><b>The 6-month point.</b> From 1 January 2027 protection from unfair dismissal is due to begin after 6 months in a job, whatever the probation wording says. The tool on our <a href="../probation-period-rules/">probation page</a> shows both dates for one person.</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says a review should always be a one-to-one meeting, that managers should share the expectations, the work done so far and any feedback with the employee before it, and that the record of each review should be shared with the employee afterwards. So each review has two pieces of writing: the invitation that lets the employee prepare, and the record you give them after.", ["Letter: probation review meeting", "Probation review record", "Probation plan for a new starter", "Letter: probation passed"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How much notice of a review to give,</b> or that the invitation must be in writing. The Acas reviews page does not say.</li>
<li><b>How many reviews to hold.</b> Acas leaves it to the employer.</li>
<li><b>A usual length for a probation.</b> Acas says only that it can be any length.</li>
</ul>
"""
faq_prm = [
    ("Does a probation review have to be a meeting?",
     "Acas says probation reviews should always involve meeting with the employee to discuss their progress, and that the meeting should be one-to-one."),
    ("Do I have to invite the employee in writing?",
     "The Acas reviews page does not say so. It does say managers should share information such as the probation expectations, the work done so far and feedback with the employee before the review meeting, so they can prepare. A short letter or email is an easy way to do both."),
    ("Can the employee bring someone to a probation review?",
     "Acas says the right to be accompanied might not apply for some or all probation review meetings, but employers can offer it. It says employers must make reasonable adjustments for disabled employees, which might include allowing them to be accompanied to review meetings."),
    ("What should I do after a probation review?",
     "Acas says managers should keep records of probation reviews and share the records with the employee after each review meeting. A pass should be confirmed in writing, and an extension confirmed in writing before the original probation period ends."),
    ("What if the employee is off sick on the day?",
     "Acas says the employer should rearrange the review."),
]
guide("probation-review-meeting-letter/",
      "Probation review meeting letter: what to put in it",
      "What Acas says about probation review meetings, what to put in the invitation, bringing someone and what to do after. For employers, with a free letter to edit.",
      g_prm, faq_prm,
      ["acas_probation_reviews", "acas_probation_dismissal", "acas_probation_process", "acas_probation_extension", "employer"],
      "", checked=PRM_CHECKED)

# ----- Guide: extending a probation period, for small employers -----
# Facts: facts.json "probation" (Acas extension page read again on 1 December 2026, see extension_reread).
EXT_CHECKED = "1 December 2026"
g_ext = f"""
<h1>Extending a probation period: the rules, the timing and the letter</h1>
<p class="lead">If a new starter is not quite there at the end of their probation, Acas says an employer can extend it, but the timing matters: the extension must be confirmed before the original probation ends. This page sets out what Acas says, for small employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Confirm it</dt><dd>Before the first period ends</dd></div>
<div><dt>In writing</dt><dd>Should be; must be if probation is in the contract</dd></div>
<div><dt>Written statement</dt><dd>Update it within one month</dd></div>
<div><dt>Longest extension</dt><dd>No limit set: you decide</dd></div>
</dl>

<h2>When an extension makes sense</h2>
<p>Acas says an employer might extend probation when the employee's performance is not satisfactory at the end of probation, and they are likely to improve with more support or training. It says an employer should have clear conditions for when they can extend, explained in the probation policy if there is one.</p>

<h2>The timing: before the first period ends</h2>
<ul>
<li><b>Confirm it in time.</b> Acas says the employer must confirm an extension before the original probation period ends: "failing to do this could be a breach of contract".</li>
<li><b>In writing.</b> Acas says the employer should tell the employee in writing, which could be a letter or email, and must do so if the terms of probation are part of the employee's contract.</li>
<li><b>The written statement.</b> Acas says to update the employee's written statement of employment particulars within one month. See our page on the <a href="../written-statement-of-employment/">written statement</a>.</li>
<li><b>Plan the final review early.</b> Holding the last review a week or two before the end date leaves time to write to the employee before it runs out. This is our suggestion, not a rule.</li>
</ul>

<h2>What to agree with the employee</h2>
<p>Acas says employers should discuss and agree with the employee:</p>
<ul>
{PB_PLAN}
</ul>

<h2>How long the extension should be</h2>
<p>Acas says employers can decide how long to extend a probation period for, depending on the circumstances. It gives no maximum, and no limit on how many times. It lists things to consider:</p>
<ul>
<li>how long it might take to do more training that's needed</li>
<li>how much time is realistic for seeing improvement</li>
<li>if someone needs time to recover and return to work after being off sick</li>
</ul>

<h2>Absence, family leave and disability</h2>
<ul>
<li><b>Time off does not mean an extension.</b> Acas says an employee who has been off work can still pass without an extension, and the employer can use reasonable evidence of performance to decide. Its example: a 6-month probation with 4 months of good performance and then 2 months off sick, where the employer can use the 4 good months to confirm a pass.</li>
<li><b>When absence means you cannot judge,</b> Acas says it might be appropriate to extend, and that the conditions for extending because of absence should be clearly set out, for example in the written statement, the contract or a policy. It says employers must not discriminate in the way they handle extensions due to absence.</li>
<li><b>Maternity, adoption or shared parental leave.</b> Acas says to consider first whether there is enough evidence of good performance before the leave, which might mean the employee can still pass. If not, discuss and agree an extension with them as early as possible, when they are planning their leave.</li>
<li><b>Disabled employees.</b> Acas says employers must make reasonable adjustments.</li>
</ul>

<h2>The 6-month point does not move</h2>
<ul>
<li>From 1 January 2027 protection from unfair dismissal is due to begin after 6 months in a job. It depends on time in the job, not on the probation wording, so <b>an extension does not move that date</b>.</li>
<li>So if a probation is extended past 6 months, and the rule starts on 1 January 2027 as planned, a dismissal at the end of it will need a fair reason and a fair process. See <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a>.</li>
<li>The tool on our <a href="../probation-period-rules/">probation page</a> shows the end of a probation, with any extension, beside the day protection begins.</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says to tell the employee about an extension in writing, before the original probation ends, and to update their written statement within one month. It also says to agree the length, the review points, what needs to improve, the date of the final review and the possible outcomes. That is one letter and a plan, and a record of each review after it.", ["Letter: probation extended", "Probation review record", "Letter: concerns, with an improvement plan", "Letter: probation passed"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A longest extension, or how many times</b> a probation can be extended.</li>
<li><b>Whether the employee has to agree.</b> Acas says to "discuss and agree" the plan, but does not say an extension needs the employee's consent. Look at what the contract says.</li>
<li><b>What happens if the end date passes and nothing is said.</b> Look at the contract, and ask Acas if it matters.</li>
</ul>
"""
faq_ext = [
    ("Can an employer extend a probation period?",
     "Acas says an employer might extend probation when the employee's performance is not satisfactory at the end of it and they are likely to improve with more support or training. It says an employer should have clear conditions for when they can extend."),
    ("When must a probation extension be confirmed?",
     "Before the original probation period ends. Acas says failing to do this could be a breach of contract. It says to tell the employee in writing, and to update their written statement of employment particulars within one month."),
    ("How long can a probation be extended for?",
     "Acas says employers can decide, depending on the circumstances, such as how long more training will take, how much time is realistic for improvement, or time to recover after being off sick. It gives no maximum."),
    ("Can probation be extended because someone was off sick?",
     "Acas says an employee who has been off work can still pass without an extension, using reasonable evidence of their performance. If absence means performance cannot be properly assessed, it might be appropriate to extend. Employers must not discriminate in the way they handle extensions due to absence."),
    ("Does extending probation delay unfair dismissal protection?",
     "No. From 1 January 2027 protection is due to begin after 6 months in the job, whatever the probation wording says. An extension does not move that date."),
]
guide("extend-probation-period/",
      "Extending a probation period: rules, timing and the letter",
      "What Acas says about extending probation: when it makes sense, confirming it before the first period ends, what to agree, how long, absence and the 2027 change.",
      g_ext, faq_ext,
      ["acas_probation_extension", "acas_probation_process", "acas_probation_reviews", "employer", "factsheet"],
      "", checked=EXT_CHECKED)

# ----- Guide: probation passed letter (confirming it, and the new terms), for small employers -----
# Facts: the Acas pages "Probation periods" and "Following a fair process" (both "Last updated 7 October 2026"),
# read again at about 22:25 UTC on 1 December 2026, and facts.json "probation" (reviews and extension pages read
# the same day). The order of the letter is the site's own.
PPL_CHECKED = "1 December 2026"
g_ppl = f"""
<h1>Probation passed letter: confirming it, and the new terms</h1>
<p class="lead">When a new starter passes probation, Acas says the employer should confirm it in writing, and must give the employee their new terms of employment. This page sets out what Acas says, our own suggestions for the letter, and why the end of probation is not the date that matters for unfair dismissal from 1 January 2027. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Confirm it</dt><dd>In writing, a letter or email</dd></div>
<div><dt>New terms</dt><dd>The employer must give them</dd></div>
<div><dt>Probation by law?</dt><dd>Not required, any length</dd></div>
<div><dt>Protection from 2027</dt><dd>After 6 months, whatever the probation</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>What Acas says</h2>
<ul>
<li><b>Confirm it in writing.</b> Acas says that when an employee successfully completes probation, the employer should confirm it in writing, for example in a letter or email.</li>
<li><b>Give the new terms.</b> Acas says the employer must give the employee their new terms of employment: either an updated written statement of employment particulars, or a separate document setting out the new terms. See our page on the <a href="../written-statement-of-employment/">written statement of employment</a>.</li>
<li><b>What might change.</b> Acas says employees should check which terms change when they complete probation. For example, they might get access to more employee benefits, or have a longer notice period.</li>
<li><b>The final review first.</b> Acas describes regular reviews during probation and a final review to discuss the outcome. See the <a href="../probation-review-meeting-letter/">probation review meeting letter</a>.</li>
</ul>

<h2>Your probation policy</h2>
<p>Acas says employers should consider having a probation policy, and lists what it should include. Among them:</p>
<ul>
<li>conditions for passing probation</li>
<li>what happens at the final review, including what the different outcomes might be</li>
<li>how to appeal decisions, including probation reviews and the final probation outcome</li>
<li>how records are kept in line with the General Data Protection Regulation (UK GDPR)</li>
</ul>

<h2>What to put in the letter: our own list</h2>
<p>This is our suggested order. It is not official wording.</p>
<ol>
<li><b>That they have passed,</b> and the date it takes effect.</li>
<li><b>A line on how it went,</b> drawn from the final review.</li>
<li><b>What changes now,</b> for example the notice period on each side, any benefits that start, and pay if it changes.</li>
<li><b>Where the new terms are:</b> an updated written statement, or a separate document, enclosed or to follow.</li>
<li><b>What stays the same,</b> so there is no doubt.</li>
<li><b>Who to talk to</b> with any questions.</li>
</ol>

<h2>Passing probation and the 6-month rule</h2>
<ul>
<li><b>Different dates.</b> Acas says that from 1 January 2027 protection from unfair dismissal will become a right after 6 months of being in a job, and that someone will be protected if they already have at least 6 months' service on 1 January 2027. {NOT_YET}</li>
<li><b>Probation does not change it.</b> Acas says the Employment Rights Act 2025 does not affect probation periods: there is still no legal requirement to have one, and they can be any length. Time in the job is what counts for unfair dismissal.</li>
<li><b>No shortcut.</b> Acas says employers might want probation periods to end before someone gets protection from unfair dismissal, but that this does not avoid legal risks. It also says having protection from unfair dismissal does not mean an employee cannot be dismissed.</li>
<li>The tool on our <a href="../probation-period-rules/">probation page</a> shows both dates for one person.</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says passing probation should be confirmed in writing and that the employer must give the employee their new terms. It also asks for a record of each review. So the end of probation is a short letter, the record of the final review, and a note of each person's start date so you can see when the 6 months falls.", ["Letter: probation passed", "Probation review record", "Staff start dates tracker in Excel: who is protected, and from when"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How long a probation should be.</b> Acas says it can be any length.</li>
<li><b>Set wording for the letter.</b> Acas says only to confirm it in writing.</li>
<li><b>A deadline for the letter.</b> No number of days is given.</li>
</ul>
"""
faq_ppl = [
    ("Do I have to confirm in writing that someone has passed probation?",
     "Acas says that when an employee successfully completes probation, the employer should confirm it in writing, for example in a letter or email, and must give the employee their new terms of employment."),
    ("What changes when an employee passes probation?",
     "Acas says employees should check which terms change. For example, they might get access to more employee benefits, or have a longer notice period."),
    ("Does passing probation give protection from unfair dismissal?",
     "No. Time in the job is what counts. Acas says that from 1 January 2027 protection from unfair dismissal will become a right after 6 months of being in a job, and that the Employment Rights Act 2025 does not affect probation periods."),
    ("Is a probation period a legal requirement?",
     "No. Acas says there is no legal requirement to have a probation period, and they can be any length of time."),
]
guide("probation-passed-letter/",
      "Probation passed letter: confirming it, and the new terms",
      "What Acas says when a new starter passes probation: confirm it in writing, give the new terms, what might change, and why the 6-month rule from 2027 is a separate date.",
      g_ppl, faq_ppl, [], "", checked=PPL_CHECKED,
      sources_html=(f'<p>Sources: Acas on <a href="{SRC["acas_probation"]}" rel="noopener">probation periods</a> and '
                    f'<a href="{SRC["acas_probation_process"]}" rel="noopener">following a fair process</a> (both read again on {PPL_CHECKED}), and on '
                    f'<a href="{SRC["acas_probation_reviews"]}" rel="noopener">probation reviews</a>. Checked on {PPL_CHECKED}. '
                    f'The change on 1 January 2027 is also on <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>'))

# ----- Guide: a probation plan for a new starter -----
# Facts: the Acas pages "Probation periods" and "Following a fair process" (both "Last updated 7 October 2026") and
# "What the written statement must include" (24 July 2025), read again at about 22:36 UTC on 1 December 2026.
# The plan's order and the lists marked as ours are the site's own.
PNP_CHECKED = "1 December 2026"
g_pnp = f"""
<h1>Probation plan for a new starter: what to set out on day one</h1>
<p class="lead">A probation plan is the note you give a new starter at the start: what they need to show to pass, when you will review it, what training they get and who to go to. This page sets out what Acas says, what the written statement must already say about probation, and our own suggested plan. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Probation by law?</dt><dd>Not required, any length</dd></div>
<div><dt>In the written statement</dt><dd>Its length and conditions, by day one</dd></div>
<div><dt>Reviews</dt><dd>Regular and structured, says Acas</dd></div>
<div><dt>Protection from 2027</dt><dd>After 6 months, whatever the probation</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>What Acas says about the start</h2>
<ul>
<li><b>What probation is for.</b> Acas says a probation period is a time at the start of employment to check if someone is suitable for a job. It lets the employer assess the employee's performance, skills and fit, and lets the employee check the role is right for them.</li>
<li><b>Clear expectations from the start.</b> Acas says employers should set out expectations for successfully completing probation, for example meeting targets and objectives, satisfactory attendance, and doing mandatory training.</li>
<li><b>Regular reviews.</b> Acas says employers should make sure employees have regular structured probation reviews. See the <a href="../probation-review-meeting-letter/">probation review meeting letter</a>.</li>
<li><b>Objectives and support.</b> Acas says managers might need to use the performance management process to set objectives with a new employee, and to help a new employee improve their performance.</li>
<li><b>Any length.</b> Acas says there is no legal requirement to have a probation period, and that they can be any length. It says probations of 6 months or less might not be appropriate for all roles, and that technical or specialist roles might need longer.</li>
</ul>

<h2>What must already be in writing</h2>
<ul>
<li><b>The written statement.</b> Acas says the principal statement must be given on or before the first day of work, and must include any probation period, including its conditions and how long it is. See our page on the <a href="../written-statement-of-employment/">written statement of employment</a>.</li>
<li><b>A policy counts only if you say so.</b> Acas says the terms and conditions of probation must be set out in the written statement or the contract, and that if they are in a policy, the employer must make this clear in the written statement or the contract.</li>
<li><b>Rights from day one still apply.</b> Acas says day one employment rights apply during probation, for example the minimum wage, paid holiday and protection against discrimination, and that employees are entitled to sick pay during probation.</li>
</ul>

<h2>Your probation policy</h2>
<p>Acas says a probation policy should include, among other things:</p>
<ul>
<li>conditions for passing probation</li>
<li>when reviews happen</li>
<li>expectations for performance and conduct</li>
<li>details of any training the employer provides</li>
<li>who to talk to if there are any problems</li>
</ul>

<h2>What to put in the plan: our own list</h2>
<p>This is our suggested order. It is not official wording.</p>
<ol>
<li><b>The start date, the length of probation and the end date,</b> matching the written statement.</li>
<li><b>Three to five objectives</b> for the role, each one you can see or measure.</li>
<li><b>Attendance and conduct</b> you expect, in plain words.</li>
<li><b>Training,</b> including anything mandatory, with dates.</li>
<li><b>Review dates</b> written in now, for example at the end of month 1, month 3 and before the end date.</li>
<li><b>Who their manager is,</b> and who else to talk to if there is a problem.</li>
<li><b>What happens at the end:</b> a pass, an extension, or not passing, and how to appeal if your policy allows it.</li>
<li><b>Both names and the date,</b> with a copy for each of you.</li>
</ol>

<h2>The plan and the 6-month rule</h2>
<ul>
<li><b>Different dates.</b> Acas says that from 1 January 2027 protection from unfair dismissal will become a right after 6 months of being in a job, and that someone will be protected if they already have at least 6 months' service on 1 January 2027. {NOT_YET}</li>
<li><b>Probation does not change it.</b> Acas says the Employment Rights Act 2025 does not affect probation periods. Time in the job is what counts.</li>
<li><b>No shortcut.</b> Acas says employers might want probation to end before someone gets protection from unfair dismissal, but that this does not avoid legal risks.</li>
<li>The tool on our <a href="../probation-period-rules/">probation page</a> shows both dates for one person. When they pass, see the <a href="../probation-passed-letter/">probation passed letter</a>; if more time is needed, see <a href="../extend-probation-period/">extending a probation period</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says employers should set out clear expectations for passing probation from the start and hold regular structured reviews. So the plan is a short document you both keep, a record of each review against it, and a note of each person's start date so you can see when the 6 months falls.", ["Probation plan for a new starter", "Probation review record", "Your probation wording: points to check", "Staff start dates tracker in Excel: who is protected, and from when"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A set form for the plan.</b> Acas lists what to set out, not a template.</li>
<li><b>How often to review.</b> Acas says regular and structured, and gives no number.</li>
<li><b>How long probation should be.</b> Acas says it can be any length.</li>
</ul>
"""
faq_pnp = [
    ("What should a probation plan include?",
     "Acas says employers should set out expectations for successfully completing probation, for example meeting targets and objectives, satisfactory attendance and doing mandatory training, and that a probation policy should cover when reviews happen, any training given and who to talk to if there are problems."),
    ("Does probation have to be in the written statement?",
     "Yes, if there is one. Acas says the principal statement, given on or before the first day of work, must include any probation period, including its conditions and how long it is."),
    ("How long should a probation period be?",
     "Acas says there is no legal requirement to have one and they can be any length. It says 6 months or less might not suit every role, and that technical or specialist roles might need longer."),
    ("Does a probation period affect the 6-month unfair dismissal rule?",
     "No. Acas says the Employment Rights Act 2025 does not affect probation periods, and that from 1 January 2027 protection from unfair dismissal will become a right after 6 months of being in a job."),
]
guide("probation-plan-for-new-starter/",
      "Probation plan for a new starter: what to set out on day one",
      "What Acas says to set out when a new starter begins probation: expectations, reviews, training and who to talk to, what the written statement must say, and our own suggested plan.",
      g_pnp, faq_pnp, [], "", checked=PNP_CHECKED,
      sources_html=(f'<p>Sources: Acas on <a href="{SRC["acas_probation"]}" rel="noopener">probation periods</a> and '
                    f'<a href="{SRC["acas_probation_process"]}" rel="noopener">following a fair process</a>, and on '
                    f'<a href="{SRC["acas_ws_include"]}" rel="noopener">what the written statement must include</a>. Checked on {PNP_CHECKED}. '
                    f'The change on 1 January 2027 is also on <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>'))

# ----- Guide: when the 6 months starts, and what counts as continuous employment -----
# Facts: Employment Rights Act 1996 sections 211, 212 and 97 on legislation.gov.uk, Acas "What the written statement
# must include" (24 July 2025) and "Employment Rights Act 2025" (25 November 2026), read at about 22:42 UTC on
# 1 December 2026, and the government's unfair dismissal factsheet (read the same day). The plain-English readings of
# the Act and the tracker list are the site's own, and the page says so.
CE_CHECKED = "1 December 2026"
g_ce = f"""
<h1>When the 6 months starts: counting time in the job</h1>
<p class="lead">From 1 January 2027, protection from unfair dismissal is due to start after 6 months in a job. So the date that matters is when someone's continuous employment began, not when their probation ends. This page sets out what the law and Acas say about the start date, which weeks count, and how notice can move the end date. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>It starts</dt><dd>The day the employee starts work</dd></div>
<div><dt>In writing</dt><dd>Start date and continuous employment date, by day one</dd></div>
<div><dt>Protection from 2027</dt><dd>After 6 months in the job</dd></div>
<div><dt>Notice</dt><dd>Statutory notice counts as time in the job</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>The start date</h2>
<ul>
<li><b>The law.</b> Section 211 of the Employment Rights Act 1996 says a period of continuous employment begins with the day on which the employee starts work. (The section also says that some weeks which do not count push the start date back. The Act sets out which.)</li>
<li><b>Write it down on day one.</b> Acas says the written statement, given on or before the first day of work, must include the start date and the date that continuous employment started. Acas describes continuous employment as working for the same employer without a significant break. See our page on the <a href="../written-statement-of-employment/">written statement of employment</a>.</li>
<li><b>They can be different dates.</b> That is why the statement asks for both. If someone worked for you before, check with an adviser whether the earlier time counts. This is our own note.</li>
</ul>

<h2>Which weeks count</h2>
<ul>
<li><b>Every week of the contract.</b> Section 212 says any week during the whole or part of which an employee's relations with the employer are governed by a contract of employment counts.</li>
<li><b>Some weeks with no contract still count.</b> The same section counts a week, with no contract in place, when the employee is incapable of work because of sickness or injury, absent because of a temporary cessation of work, or absent where, by arrangement or custom, they are regarded as continuing in the employment.</li>
<li><b>A limit for sickness.</b> It says not more than 26 weeks count under the sickness rule.</li>
<li>These rules are detailed and depend on the facts. If there was a gap, take advice before relying on a date. This is our own note, not official wording.</li>
</ul>

<h2>The end date, and why notice matters</h2>
<ul>
<li><b>Notice can count as time worked.</b> The government says statutory notice periods are regarded as service, whether or not the employer gave them. For someone who has worked there between 1 month and 2 years, the statutory notice period is 1 week. See the <a href="../notice-period-calculator/">notice period calculator</a>.</li>
<li><b>In the Act.</b> Section 97 says that where the employer ends the contract and the notice it had to give under section 86 would end later than the actual end date, that later date is the effective date of termination for the qualifying period.</li>
<li><b>So a dismissal just before 6 months</b> can fall after it once statutory notice is added. Count it before you act. This is our own reading of the two sources above.</li>
</ul>

<h2>The 6-month rule from 2027</h2>
<ul>
<li><b>What changes.</b> Acas says that from 1 January 2027 employees will have the right to claim unfair dismissal after 6 months of being in a job, instead of 2 years, and that the limit on compensation for unfair dismissal will be removed. {NOT_YET}</li>
<li><b>Probation is a separate date.</b> Acas says the Employment Rights Act 2025 does not affect probation periods. See the <a href="../probation-plan-for-new-starter/">probation plan for a new starter</a>.</li>
<li><b>No shortcut.</b> Acas says employers might want probation to end before someone gets protection from unfair dismissal, but that this does not avoid legal risks. Being protected does not mean someone cannot be dismissed: it means a fair reason and a fair process. See <a href="../how-to-dismiss-an-employee-fairly/">how to dismiss an employee fairly</a>.</li>
<li>The tool on our <a href="../probation-period-rules/">probation page</a> shows the 6-month date for one person.</li>
</ul>

<h2>What to keep for each person: our own list</h2>
<ol>
<li>The start date, and the continuous employment date if it is different, as in the written statement.</li>
<li>The date 6 months is reached.</li>
<li>The probation end date, and any extension.</li>
<li>Any gap or long absence, with dates, and what was agreed about it.</li>
<li>Notice given or received, with the date it ends.</li>
</ol>

{shop.writing(SITE_ID, "../", "Acas says the written statement must give the start date and the date continuous employment started, and the government says statutory notice counts as time in the job. So the writing that helps is one list of everyone's dates, kept up to date, and a check before any dismissal.", ["Staff start dates tracker in Excel: who is protected, and from when", "What changes on 1 January 2027, in plain English", "Fair dismissal checklist to tick through before any decision"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A plain-English list of every case.</b> The Act has more rules than this page covers, for example on strikes and on changes of employer.</li>
<li><b>How many days to allow for in your own planning.</b> The pages give the rules, not a margin.</li>
</ul>
"""
faq_ce = [
    ("When does continuous employment start?",
     "Section 211 of the Employment Rights Act 1996 says it begins with the day on which the employee starts work. Acas says the written statement must give the start date and the date continuous employment started."),
    ("Does time off sick break continuous employment?",
     "Not while the contract continues: section 212 counts every week the contract governs the relationship. With no contract in place, it still counts up to 26 weeks when the employee is incapable of work because of sickness or injury. Take advice if there was a gap."),
    ("Does notice count towards the 6 months?",
     "The government says statutory notice periods are regarded as service, whether or not the employer gave them, and section 97 of the Act treats the date statutory notice would have ended as the effective date of termination for the qualifying period."),
    ("When does the 6-month unfair dismissal rule start?",
     "Acas says from 1 January 2027 employees will have the right to claim unfair dismissal after 6 months of being in a job, instead of 2 years. It is not in force yet."),
]
guide("continuous-employment-six-months/",
      "When the 6 months starts: continuous employment explained",
      "For employers: when continuous employment starts, which weeks count, how statutory notice can move the end date, and the 6-month unfair dismissal rule due from 1 January 2027.",
      g_ce, faq_ce, [], "", checked=CE_CHECKED,
      sources_html=(f'<p>Sources: the Employment Rights Act 1996 on legislation.gov.uk, <a href="{SRC["leg_era1996_s211"]}" rel="noopener">section 211</a>, '
                    f'<a href="{SRC["leg_era1996_s212"]}" rel="noopener">section 212</a> and <a href="{SRC["leg_era1996_s97"]}" rel="noopener">section 97</a>; '
                    f'Acas on <a href="{SRC["acas_ws_include"]}" rel="noopener">what the written statement must include</a>, '
                    f'the <a href="{SRC["acas_era"]}" rel="noopener">Employment Rights Act 2025</a> and <a href="{SRC["acas_probation"]}" rel="noopener">probation periods</a>; '
                    f'and the government\'s <a href="{SRC["factsheet"]}" rel="noopener">unfair dismissal factsheet</a>. Checked on {CE_CHECKED}.</p>'))

# ----- Guide: an employer's letter of written reasons for a dismissal -----
# Facts: Employment Rights Act 1996 sections 92 and 93 on legislation.gov.uk and GOV.UK "Dismissal: your rights",
# read at about 22:50 UTC on 1 December 2026, with the fall to 6 months from business.gov.uk (read 30 November 2026).
# The letter's order and the tips are the site's own.
WR_CHECKED = "1 December 2026"
g_wr = f"""
<h1>Written reasons for dismissal: the employer's letter</h1>
<p class="lead">An employee you dismiss can ask you for a written statement of the reasons, and you then have 14 days to give it. From 1 January 2027 the time in the job needed to ask is due to fall from 2 years to 6 months. This page sets out what the law and GOV.UK say, and our own suggestions for the letter. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Deadline</dt><dd>14 days from the request</dd></div>
<div><dt>Who can ask</dt><dd>2 years in the job, 6 months from 2027</dd></div>
<div><dt>Pregnant or on maternity leave</dt><dd>Must be given, even if not asked</dd></div>
<div><dt>If you fail</dt><dd>A tribunal awards 2 weeks' pay</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>What the law says</h2>
<ul>
<li><b>When it applies.</b> Section 92 of the Employment Rights Act 1996 gives an employee the right to a written statement of the reasons for their dismissal when the employer gives notice, ends the contract without notice, or lets a fixed-term contract end without renewing it.</li>
<li><b>On request, within 14 days.</b> It says the employee is entitled to the statement only if they ask for one, and that it must be provided within fourteen days of the request. GOV.UK says the same.</li>
<li><b>Time in the job.</b> Today the Act says the employee must have been continuously employed for at least two years by the effective date of termination. The government says this falls to 6 months from 1 January 2027, and legislation.gov.uk lists that change as not yet made. {NOT_YET} See <a href="../continuous-employment-six-months/">when the 6 months starts</a>.</li>
<li><b>Without being asked.</b> The Act says an employee dismissed while pregnant, or after childbirth where the dismissal ends her maternity leave period, is entitled to the statement without asking and whatever her length of service. It says the same for an employee dismissed during an adoption leave period that ends because of the dismissal.</li>
<li><b>It can be used as evidence.</b> The Act says the written statement is admissible in evidence in any proceedings.</li>
</ul>

<h2>If the statement is not given, or is wrong</h2>
<ul>
<li><b>A tribunal claim.</b> Section 93 says an employee can complain to an employment tribunal that the employer unreasonably failed to provide the statement, or that the reasons given are inadequate or untrue.</li>
<li><b>What the tribunal does.</b> If the complaint is well-founded, it may declare what it finds the employer's reasons were, and must award the employee two weeks' pay.</li>
<li><b>The time limit</b> is the same as for an unfair dismissal claim about that dismissal. See the <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2>What to put in the letter: our own list</h2>
<p>No official page gives set wording. This order is our own suggestion.</p>
<ol>
<li><b>That it is the written statement of reasons</b> they asked for, and the date they asked.</li>
<li><b>The date employment ended,</b> or will end.</li>
<li><b>The reason, stated plainly</b> and the same as the one you gave at the time, for example in the dismissal letter. Section 93 lets a tribunal act where the reasons given are inadequate or untrue.</li>
<li><b>The main facts behind it,</b> briefly: the meetings, warnings or reviews, with their dates.</li>
<li><b>Any appeal,</b> and its outcome if it has happened.</li>
<li><b>Your name, role and the date,</b> with a copy kept on file and a note of when and how it was sent.</li>
</ol>

<h2>Our own tips</h2>
<ul>
<li>Put the date of the request in your diary with the 14-day deadline the day it arrives.</li>
<li>Give reasons even when the employee does not qualify yet, if you are unsure of their dates. It costs little, and the Acas Code already says the reasons should be given as soon as possible: see <a href="../how-to-dismiss-an-employee-fairly/">how to dismiss an employee fairly</a>.</li>
<li>Keep it factual and calm. It may be read by a tribunal.</li>
</ul>

{shop.writing(SITE_ID, "../", "The law gives 14 days to answer a request, says the statement can be used as evidence, and a tribunal awards two weeks' pay if it is unreasonably refused or untrue. So the reasons you give must match your records: the dismissal letter, the meeting notes and the statement itself.", ["Letter: written reasons for dismissal", "Letter: dismissal with notice", "Formal meeting notes", "Fair dismissal checklist to tick through before any decision"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Set wording or a length</b> for the statement.</li>
<li><b>Whether email is enough.</b> The Act says "written".</li>
<li><b>That the 14 days change</b> in 2027. Only the time in the job is due to change.</li>
</ul>
"""
faq_wr = [
    ("How long does an employer have to give written reasons for dismissal?",
     "Section 92 of the Employment Rights Act 1996 says the statement must be provided within fourteen days of the employee's request. GOV.UK says the same."),
    ("Who can ask for written reasons for a dismissal?",
     "Today, an employee with at least two years' continuous employment. The government says this falls to 6 months from 1 January 2027. An employee dismissed while pregnant, or where the dismissal ends maternity or adoption leave, must be given one without asking, whatever their length of service."),
    ("What happens if an employer does not give written reasons?",
     "Section 93 says the employee can complain to an employment tribunal. If the employer unreasonably failed to provide it, or the reasons were inadequate or untrue, the tribunal may declare the real reasons and must award two weeks' pay."),
    ("Can the written reasons be used in a tribunal?",
     "Yes. The Act says a written statement of reasons is admissible in evidence in any proceedings."),
]
guide("written-reasons-for-dismissal-letter/",
      "Written reasons for dismissal: the employer's letter and the 14 days",
      "For employers: when an employee can ask for written reasons for a dismissal, the 14-day deadline, the pregnancy and maternity rule, two weeks' pay if you fail, and what to put in the letter.",
      g_wr, faq_wr, [], "", checked=WR_CHECKED,
      sources_html=(f'<p>Sources: the Employment Rights Act 1996 on legislation.gov.uk, <a href="{SRC["leg_era1996_s92"]}" rel="noopener">section 92</a> and '
                    f'<a href="{SRC["leg_era1996_s93"]}" rel="noopener">section 93</a>, and GOV.UK <a href="{SRC["govuk_dismissal"]}" rel="noopener">Dismissal: your rights</a>. Checked on {WR_CHECKED}. '
                    f'The fall to 6 months is on <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>'))

# ----- Guide: a letter of concern (an informal warning) before any formal step -----
# Facts: the Acas Code of Practice on disciplinary and grievance procedures (published 11 March 2015, its foreword and
# paragraphs 7, 13, 19 and 21) and Acas "Problems with an employee's performance" (23 June 2026), read at about
# 22:55 UTC on 1 December 2026. The letter's order and the tips are the site's own.
LC_CHECKED = "1 December 2026"
g_lc = f"""
<h1>Letter of concern: raising a problem informally first</h1>
<p class="lead">Before a formal warning, many problems with conduct or performance can be sorted out with a private conversation, confirmed in a short letter. Acas says employers should talk informally first. This page sets out what Acas says, how informal action differs from a formal warning, and our own suggestions for the letter. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Informal first</dt><dd>Acas says talk informally first</dd></div>
<div><dt>A formal warning?</dt><dd>No. It comes only after the formal steps</dd></div>
<div><dt>Right to a companion</dt><dd>Where a meeting could lead to a formal warning</dd></div>
<div><dt>Keep a record</dt><dd>Of every conversation about performance</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>What Acas says</h2>
<ul>
<li><b>Informal first.</b> Acas says employers should talk to employees informally first if there are problems with their conduct, as this can help to resolve the problem more quickly and avoid formal procedures.</li>
<li><b>A quiet word.</b> The foreword to the Acas Code says many potential disciplinary or grievance issues can be resolved informally, and that a quiet word is often all that is required. Where an issue cannot be resolved informally, it may be pursued formally.</li>
<li><b>Help them improve.</b> For performance, Acas says employers should take steps to try to help someone improve before starting a formal disciplinary procedure, for example support such as coaching or mentoring, and training.</li>
<li><b>Keep a record.</b> Acas says it is important for employers to keep a record of any conversations they have with employees about performance. The Code's foreword says employers would be well advised to keep a written record of any disciplinary cases they deal with.</li>
</ul>

<h2>Informal is not a formal warning</h2>
<ul>
<li><b>A formal warning comes later.</b> The Code says that where misconduct is confirmed or performance is found unsatisfactory, it is usual to give a written warning, and that a warning should set out the problem, the change needed and the timescale. That follows the formal steps: an investigation, a letter, a meeting. See the <a href="../written-warning-letter/">written warning letter</a>.</li>
<li><b>A companion.</b> The Code says workers have a statutory right to be accompanied where a disciplinary meeting could result in a formal warning or other disciplinary action. So if your meeting could end in a formal warning, treat it as a formal meeting. See the <a href="../right-to-be-accompanied/">right to be accompanied</a>. That last step is our own reading.</li>
<li><b>If it does not work.</b> Acas says that if informal steps do not work, employers could consider a performance improvement plan. See the <a href="../performance-improvement-plan/">performance improvement plan</a>, and for misconduct the <a href="../disciplinary-meeting-invitation-letter/">disciplinary meeting invitation letter</a>.</li>
</ul>

<h2>What to put in the letter: our own list</h2>
<p>No official page gives wording for an informal letter. This order is our own suggestion.</p>
<ol>
<li><b>That it follows your conversation,</b> with its date, and that it is <b>informal and not a disciplinary warning.</b></li>
<li><b>The concern,</b> in plain facts: what happened, or which standard is not being met, with examples and dates.</li>
<li><b>What good looks like:</b> the standard expected, in terms they can check for themselves.</li>
<li><b>The support you will give,</b> such as training, coaching or a change to how work is set.</li>
<li><b>A date to talk again,</b> to see how things are going.</li>
<li><b>What may happen if things do not improve:</b> that you may then use the formal procedure. Keep it calm and factual.</li>
<li><b>An invitation to reply,</b> and to raise anything that is affecting their work.</li>
</ol>

<h2>Our own tips</h2>
<ul>
<li>Talk first, in private, and write afterwards. The letter confirms the conversation; it does not replace it.</li>
<li>Ask whether anything is behind the problem, such as health, caring or something at work. It may change what support fits.</li>
<li>Keep a copy with your notes, and put the follow-up date in your diary.</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says to talk informally first and to keep a record of every conversation about performance, and the Code says a formal warning comes only after the formal steps. So the writing that helps is a short letter confirming the conversation, the support and a date to review, and notes of each meeting after it.", ["Letter: concerns, with an improvement plan", "Formal meeting notes", "Letter: invitation to a formal meeting, with the right to be accompanied", "Fair dismissal checklist to tick through before any decision"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Set wording</b> for an informal letter, or the words "letter of concern".</li>
<li><b>How long to give</b> before moving to formal steps. Acas speaks of a reasonable timeline in an improvement plan.</li>
<li><b>Whether informal notes count</b> in a later warning. Keep them factual either way.</li>
</ul>
"""
faq_lc = [
    ("Should an employer deal with a problem informally first?",
     "Acas says employers should talk to employees informally first if there are problems with their conduct, as this can help to resolve the problem more quickly and avoid formal procedures. The foreword to the Acas Code says a quiet word is often all that is required."),
    ("Is a letter of concern a disciplinary warning?",
     "Not if it is informal. The Acas Code says a written warning is usual where misconduct is confirmed or performance is found unsatisfactory after the formal steps. An informal letter should say clearly that it is not a disciplinary warning."),
    ("Does an employee have a right to be accompanied at an informal meeting?",
     "The Acas Code says the statutory right applies where a disciplinary meeting could result in a formal warning or other disciplinary action. If a meeting could end in a formal warning, treat it as a formal meeting."),
    ("What if informal action does not work?",
     "Acas says that if informal steps do not work, employers could consider a performance improvement plan, and the formal disciplinary procedure can follow. The Code's foreword says an issue that cannot be resolved informally may be pursued formally."),
]
guide("informal-warning-letter-of-concern/",
      "Letter of concern: raising a problem informally before a warning",
      "For employers: what Acas says about dealing with conduct or performance informally first, how it differs from a formal warning, the right to a companion, and what to put in a letter of concern.",
      g_lc, faq_lc, [], "", checked=LC_CHECKED,
      sources_html=(f'<p>Sources: the <a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a> (its foreword and paragraphs 13, 19 and 21), '
                    f'and Acas on <a href="{SRC["acas_perf_problems"]}" rel="noopener">problems with an employee\'s performance</a>. Checked on {LC_CHECKED}.</p>'))

# ----- Guide: a dismissal letter with notice -----
# Facts: Acas "Step 5: deciding on the disciplinary outcome" (4 December 2025), "Notice when being dismissed or made
# redundant" and "When the notice period starts" (both 24 November 2025), "Pay during the notice period" (19 May 2026)
# and the Acas Code (paragraphs 22, 23, 26, 27 and 29), read at about 22:55 UTC on 1 December 2026. The letter's order
# and the tips are the site's own.
DL_CHECKED = "1 December 2026"
g_dl = f"""
<h1>Dismissal letter with notice: what to put in it</h1>
<p class="lead">When a fair process ends in dismissal, Acas says the employer should tell the employee the outcome as soon as possible and in writing. This page sets out what Acas and the Acas Code say the letter should cover, the notice to give, and our own suggestions for the letter. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>In writing</dt><dd>As soon as possible, says Acas</dd></div>
<div><dt>Must cover</dt><dd>Reasons, end date, notice, right of appeal</dd></div>
<div><dt>Legal minimum notice</dt><dd>1 week from 1 month to 2 years in the job</dd></div>
<div><dt>Contract notice</dt><dd>Give it if it is longer</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>What Acas and the Code say</h2>
<ul>
<li><b>Who decides.</b> The Acas Code says a decision to dismiss should only be taken by a manager who has the authority to do so.</li>
<li><b>Four things to tell them.</b> Acas says that as soon as possible the employer should tell the employee:
<ul>
<li>the reasons for the dismissal</li>
<li>the date the employment contract will end</li>
<li>the notice period</li>
<li>their right of appeal</li>
</ul></li>
<li><b>In writing.</b> Acas says the employer should tell the employee of the outcome as soon as possible and in writing, for example in a letter or email.</li>
<li><b>After a fair process.</b> The letter comes at the end of the steps: investigation, a letter inviting them to a meeting, the meeting, then the decision. See <a href="../how-to-dismiss-an-employee-fairly/">how to dismiss an employee fairly</a>.</li>
</ul>

<h2>The notice to give</h2>
<ul>
<li><b>The legal minimum.</b> Acas says the statutory notice period is the legal minimum if the employee has worked for at least a month: 1 week from 1 month to 2 years, 1 week for each full year from 2 to 12 years, and 12 weeks for 12 years or more. See the <a href="../notice-period-calculator/">notice period calculator</a>.</li>
<li><b>The contract.</b> Acas says the employer may give more notice than the statutory minimum, but cannot give less. Give the contract's notice if it is longer.</li>
<li><b>When it starts.</b> Acas says that if the contract does not say, notice starts the day after the employer tells the employee in person, and that notice given in writing starts when the employee has had a reasonable amount of time to read it.</li>
<li><b>Pay.</b> Acas says an employee must be paid as normal for any time they work during notice. It says an employee could be entitled to payment in lieu of notice, meaning they stop work straight away but are still paid for the notice period, where the employer has written this into the contract or agreed it.</li>
<li><b>Gross misconduct.</b> The Code says some acts, termed gross misconduct, may call for dismissal without notice for a first offence, but that a fair disciplinary process should always be followed first. See <a href="../gross-misconduct/">gross misconduct</a>.</li>
</ul>

<h2>The appeal</h2>
<ul>
<li>The Code says employees should let employers know the grounds for their appeal in writing, that appeals should be heard without unreasonable delay, and that an appeal should be dealt with impartially and, wherever possible, by a manager not previously involved. See <a href="../disciplinary-appeal/">disciplinary and dismissal appeals</a>.</li>
<li>It says the employee should be told the result of the appeal in writing as soon as possible.</li>
</ul>

<h2>What to put in the letter: our own list</h2>
<p>No official page gives set wording. This order is our own suggestion.</p>
<ol>
<li><b>The meeting,</b> its date, who was there, and that this letter confirms the outcome.</li>
<li><b>The decision to dismiss,</b> and the reasons, matching what was discussed at the meeting.</li>
<li><b>The notice:</b> how long, when it starts, the last day of employment, and whether they will work it or be paid in lieu.</li>
<li><b>Final pay:</b> what they will receive and when, including any holiday pay owed.</li>
<li><b>The right of appeal:</b> who to write to, by when, and that they should give their grounds.</li>
<li><b>Practical points:</b> returning property, and any reference policy.</li>
<li><b>Your name and role,</b> as the manager with authority to dismiss, and the date.</li>
</ol>

<h2>Our own tips</h2>
<ul>
<li>Count the notice with the <a href="../notice-period-calculator/">notice period calculator</a> and check the contract before you write.</li>
<li>From 1 January 2027 the time in the job for unfair dismissal is due to fall to 6 months, and statutory notice counts as time in the job: see <a href="../continuous-employment-six-months/">when the 6 months starts</a>.</li>
<li>If they ask for written reasons later, they must match this letter: see <a href="../written-reasons-for-dismissal-letter/">written reasons for dismissal</a>.</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says the outcome should be given as soon as possible and in writing, with the reasons, the end date, the notice period and the right of appeal. So the letter has four fixed parts, and it should match your notes of the meeting and anything you write later.", ["Letter: dismissal with notice", "Formal meeting notes", "Letter: appeal meeting", "Fair dismissal checklist to tick through before any decision"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Set wording</b> for the letter.</li>
<li><b>A fixed number of days</b> for the employee to appeal. Set one in your procedure and say it in the letter.</li>
</ul>
"""
faq_dl = [
    ("What should a dismissal letter include?",
     "Acas says that as soon as possible the employer should tell the employee the reasons for the dismissal, the date the employment contract will end, the notice period and their right of appeal, and that the outcome should be given in writing."),
    ("How much notice must I give when dismissing someone?",
     "At least the legal minimum: Acas says 1 week if they have worked for you from 1 month to 2 years, 1 week for each full year from 2 to 12 years, and 12 weeks for 12 years or more. If the contract gives more, give that."),
    ("Can I pay notice instead of letting them work it?",
     "Acas says an employee could be entitled to payment in lieu of notice, meaning they stop work straight away but are still paid for the notice period, where the employer has written this into the contract or agreed it."),
    ("Can I dismiss without notice?",
     "The Acas Code says some acts, termed gross misconduct, may call for dismissal without notice for a first offence, but that a fair disciplinary process should always be followed first."),
]
guide("dismissal-letter-with-notice/",
      "Dismissal letter with notice: what Acas says it should include",
      "For employers: what a dismissal letter should cover according to Acas and the Acas Code, the reasons, end date, notice and right of appeal, the legal minimum notice, pay in lieu, and our own list.",
      g_dl, faq_dl, [], "", checked=DL_CHECKED,
      sources_html=(f'<p>Sources: Acas on <a href="{SRC["acas_disc_outcome"]}" rel="noopener">deciding on the disciplinary outcome</a>, '
                    f'<a href="{SRC["acas_notice_dismissal"]}" rel="noopener">notice when being dismissed</a>, <a href="{SRC["acas_notice_starts"]}" rel="noopener">when the notice period starts</a> and '
                    f'<a href="{SRC["acas_notice_pay"]}" rel="noopener">pay during the notice period</a>, and the <a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a> (paragraphs 22, 23, 26, 27 and 29). Checked on {DL_CHECKED}.</p>'))


# ----- Guide: responding to an employee's grievance (the employer's side) -----
# Facts: Acas "Step 3: responding to a formal grievance", "Step 4: the grievance meeting" and "Step 5: deciding the
# outcome" (each last updated 21 May 2024), and the Acas Code (published 11 March 2015), paragraphs 33, 34, 35, 36, 40,
# 42, 43, 44, 45 and 46, read at about 23:05 UTC on 1 December 2026. The date tool counts 5 working days (Monday to
# Friday) from the day the grievance arrives: that starting day is the site's own reading of "after a grievance is
# received" (Code paragraph 33), and the tool does not skip bank holidays. The lists marked as ours are the site's own.
RG_CHECKED = "1 December 2026"
RG_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
function addWorkDays(d,n){var x=d;while(n>0){x=addDays(x,1);var w=x.getUTCDay();if(w!==0&&w!==6)n--;}return x;}
$('rggo').addEventListener('click',function(){
  var d=parseDay($('rgdate').value),out=$('rgout');
  if(!d){out.innerHTML='<div class="result warn"><div class="big">Please enter the date.</div></div>';return;}
  var meet=addWorkDays(d,5),left=Math.round((meet-todayDay())/86400000);
  var when=left>0?'That is '+left+' day'+(left===1?'':'s')+' from today.':(left===0?'That is today.':'That day has passed. Acas says to explain any delay and why.');
  out.innerHTML='<div class="result"><div class="big">Aim to meet by '+nice(meet)+'</div><ul>'+
   '<li>That is 5 working days, Monday to Friday, after the day the grievance arrived. '+when+'</li>'+
   '<li>This tool does not skip bank holidays. If one falls in between, add a day.</li>'+
   '<li>Acas says to give the employee enough time to prepare, so send the invitation in good time.</li>'+
   '<li>Tell them they can bring a companion. See the <a href="../right-to-be-accompanied/">right to be accompanied</a>.</li>'+
   '<li>If you need longer, Acas says to explain how long the delay will be and why.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
"""
g_rg = f"""
<h1>Responding to an employee's grievance: the steps for employers</h1>
<p class="lead">When an employee puts a complaint in writing, the Acas Code expects a meeting without unreasonable delay, a fair look into it, a decision in writing and a chance to appeal. This page sets out what Acas and the Code say, with a date tool for the meeting and our own checklist. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>The meeting</dt><dd>Without unreasonable delay, ideally within 5 working days</dd></div>
<div><dt>A companion</dt><dd>A legal right at the meeting and any appeal</dd></div>
<div><dt>The decision</dt><dd>In writing, with the right to appeal</dd></div>
<div><dt>The appeal</dt><dd>A manager not involved before, where possible</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<div class="card" id="rg-tool">
<h2 style="margin-top:0">When to hold the meeting</h2>
<label for="rgdate">The day the grievance arrived</label>
<input type="date" id="rgdate">
<button id="rggo" type="button">Show the date</button>
<div id="rgout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>When the grievance arrives</h2>
<ul>
<li><b>Look into it.</b> Acas says: "The employer should investigate the grievance so that they can make a fair decision about the grievance."</li>
<li><b>Keep it private.</b> Acas says: "The employer should keep all personal information confidential."</li>
<li><b>Keep notes.</b> Acas says the employer should keep written records of what takes place during the grievance procedure.</li>
<li><b>Who handles it.</b> Acas says: "Where possible, the person who handles the grievance procedure should have had training." If the complaint is about a manager, the Code says the employee should raise it with a manager who is not the subject of it, so pick someone outside it.</li>
<li><b>No action against anyone yet.</b> Acas says an employer should not discipline anyone involved in a grievance before getting all the information and evidence they can.</li>
<li><b>Mediation.</b> Acas says: "You can use mediation at any stage."</li>
</ul>

<h2>The meeting</h2>
<ul>
<li><b>Soon.</b> The Acas Code says: "Employers should arrange for a formal meeting to be held without unreasonable delay after a grievance is received." Acas says ideally within 5 working days, and that employees should have enough time to prepare.</li>
<li><b>A companion.</b> Acas says: "By law, any employee or worker can bring a 'companion' (relevant person) to a grievance meeting." The companion can be a colleague, a certified trade union representative or a trade union official. If you are unsure whether the right applies, Acas says it is good practice to allow it. See the <a href="../right-to-be-accompanied/">right to be accompanied</a>.</li>
<li><b>Stay neutral.</b> Acas says the employer should remain impartial, and that usually the employer will not need to make an immediate decision.</li>
<li><b>Stop to find out more.</b> The Code says to consider adjourning the meeting for any investigation that may be necessary. Acas says another meeting can be set up once more is known.</li>
<li><b>At the end.</b> Acas says to give the employee copies of the meeting record and notes, ask them to confirm the notes are accurate, and tell them when they will get a decision. If there will be delays, it says to explain how long and why.</li>
</ul>

<h2>The decision</h2>
<ul>
<li><b>In writing.</b> Acas says: "The employer should tell the employee of the outcome as soon as possible and in writing, for example in a letter or email."</li>
<li><b>What action.</b> The Code says to decide what action, if any, to take, and to tell the employee in writing without unreasonable delay. It says the decision should set out, where appropriate, what action the employer intends to take to resolve the grievance.</li>
<li><b>The right to appeal.</b> The Code says the employee should be told that they can appeal if they are not content with the action taken.</li>
<li><b>If no action is needed,</b> Acas says the employer should talk privately with the employee, to make sure there is no bad feeling.</li>
<li><b>If it is upheld</b> and other people were involved, Acas says the employer might need to start a disciplinary procedure. See <a href="../how-to-dismiss-an-employee-fairly/">a fair disciplinary process</a>.</li>
</ul>

<h2>The appeal</h2>
<ul>
<li>The Code says appeals should be heard without unreasonable delay, and dealt with impartially and, wherever possible, by a manager who has not previously been involved in the case.</li>
<li>Workers have the legal right to be accompanied at an appeal hearing too.</li>
<li>The Code says: "The outcome of the appeal should be communicated to the employee in writing without unreasonable delay."</li>
<li>Acas gives two reasons an employee might appeal: the outcome does not resolve the problem, or any stage of the grievance procedure was wrong or unfair.</li>
</ul>

<h2>A grievance during a disciplinary case</h2>
<ul>
<li>The Code says the disciplinary process may be temporarily suspended in order to deal with the grievance, and that where the two are related it may be appropriate to deal with both together.</li>
<li>Acas says: "The employer can pause the disciplinary procedure and deal with the grievance first."</li>
</ul>

<h2>Why it matters</h2>
<ul>
<li>The Code's foreword says a tribunal will take the Code into account, and can adjust an award by up to 25 per cent for an unreasonable failure to follow it.</li>
<li>A grievance can also be the first step before an employee resigns and claims <a href="../constructive-dismissal/">constructive dismissal</a>, so take it seriously.</li>
</ul>

<h2>Our own checklist</h2>
<p>No official page gives these steps in this order. They are our own suggestions.</p>
<ol>
<li><b>Write back to say you have it,</b> and who will handle it.</li>
<li><b>Invite them to a meeting in writing,</b> with the date, time and place, and their right to bring a companion.</li>
<li><b>Gather what you need:</b> documents, and short statements from anyone who saw what happened.</li>
<li><b>Hold the meeting,</b> take notes, and adjourn if you need to look into something.</li>
<li><b>Write the decision:</b> what you found, what you will do, and how to appeal and by when.</li>
<li><b>Hear any appeal</b> with a manager who was not involved, and write the final answer.</li>
</ol>

{shop.writing(SITE_ID, "../", "Acas says the employer should keep written records of the grievance procedure, and that the outcome and any appeal result should be given in writing. The kit is written for probation and dismissal, not for grievances, but its meeting notes and appeal letters follow the same Acas steps and can be adapted.", ["Formal meeting notes", "Letter: appeal meeting", "Letter: appeal outcome"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Set wording</b> for an invitation or an outcome letter.</li>
<li><b>A deadline for the decision.</b> Acas says as soon as possible, and the Code says without unreasonable delay.</li>
<li><b>A fixed number of days to appeal.</b> Set one in your procedure and say it in the decision letter.</li>
</ul>
<p>Are you the employee? See <a href="../raise-a-grievance-at-work/">raising a grievance at work</a>.</p>
"""
faq_rg = [
    ("How quickly should an employer respond to a grievance?",
     "The Acas Code says employers should arrange a formal meeting without unreasonable delay after a grievance is received. Acas says ideally within 5 working days, and that the employee should have enough time to prepare."),
    ("Can the employee bring someone to a grievance meeting?",
     "Yes. Acas says that by law any employee or worker can bring a companion to a grievance meeting: a colleague, a certified trade union representative or a trade union official. The right covers an appeal hearing too."),
    ("Does the grievance outcome have to be in writing?",
     "Acas says the employer should tell the employee the outcome as soon as possible and in writing, for example in a letter or email, and offer the right of appeal."),
    ("What if an employee raises a grievance during a disciplinary?",
     "The Acas Code says the disciplinary process may be temporarily suspended to deal with the grievance, and that where the two are related it may be appropriate to deal with both together."),
]
guide("responding-to-a-grievance/",
      "Responding to an employee's grievance: the steps for employers",
      "For employers: what Acas and the Acas Code say to do when an employee raises a grievance, the meeting within 5 working days, the right to a companion, the written decision and the appeal. With a date tool.",
      g_rg, faq_rg, [], RG_JS, checked=RG_CHECKED,
      sources_html=(f'<p>Sources: the Acas guide to the formal grievance procedure: <a href="{SRC["acas_grievance_step3"]}" rel="noopener">step 3, responding</a>, '
                    f'<a href="{SRC["acas_grievance_meeting"]}" rel="noopener">step 4, the meeting</a> and <a href="{SRC["acas_grievance_step5"]}" rel="noopener">step 5, deciding the outcome</a> (each last updated 21 May 2024), '
                    f'and the <a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a> (published 11 March 2015; its foreword and paragraphs 33 to 36, 40, 42 to 46). Checked on {RG_CHECKED}.</p>'))


# ----- Guide: investigating before a disciplinary (the employer's side) -----
# Facts: the Acas guide "Investigations at work", steps 1 to 6 (each last updated 24 June 2026), and the Acas Code
# (published 11 March 2015), paragraphs 5 to 9, read at about 23:15 UTC on 1 December 2026. The checklist and tips
# are the site's own.
INV_CHECKED = "1 December 2026"
g_inv = f"""
<h1>Investigating before a disciplinary: the steps for employers</h1>
<p class="lead">Before any disciplinary hearing, the Acas Code expects the employer to find out the facts. Acas says that without a reasonable investigation, any decision is likely to be unfair. This page sets out what Acas and the Code say about who investigates, the meetings, witnesses, the report and what comes next. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Who investigates</dt><dd>Someone not involved, and not the person at the hearing where possible</dd></div>
<div><dt>A companion</dt><dd>No legal right at an investigation meeting, but good practice</dd></div>
<div><dt>How long</dt><dd>As quickly as possible, but thorough and fair</dd></div>
<div><dt>The result</dt><dd>No action, informal action or a hearing</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>Why it matters</h2>
<ul>
<li>Acas says: "When there is a possible disciplinary or grievance issue at work, the employer should carry out an 'investigation'."</li>
<li>It says that if the employer does not carry out a reasonable investigation, any decisions they make are likely to be unfair.</li>
<li>The Acas Code says to carry out necessary investigations without unreasonable delay to establish the facts of the case. In some cases, it says, this will mean an investigatory meeting with the employee.</li>
<li>From 1 January 2027 the time in a job for unfair dismissal protection is due to fall to 6 months, so more staff will be covered. See <a href="../employers-unfair-dismissal-2027/">what the change means for employers</a>.</li>
</ul>

<h2>Before you start</h2>
<ul>
<li><b>Pick someone not involved.</b> Acas says: "The employer should get somebody who's not involved in the case to carry out the investigation". Its examples are another manager or HR.</li>
<li><b>A different person for each step.</b> Acas says that, where possible, a different person should handle the investigation, the hearing and outcome, and the appeal. The Code says the same for the investigation and the hearing in misconduct cases, where practicable.</li>
<li><b>Serious cases.</b> For things like possible gross misconduct, discrimination or bullying, Acas says it might be best to appoint someone more senior or experienced.</li>
<li><b>Write down the job.</b> Acas says the investigator's role should be set out in "terms of reference": what to look into, whether recommendations are expected, how to set out the findings and who they go to.</li>
<li><b>Keep it private.</b> Acas says: "An investigation should usually be kept confidential."</li>
<li><b>Tell the employee.</b> Acas says the employer should tell them as soon as it decides to start an investigation, unless there is a risk they might tamper with evidence or influence witnesses. It says to explain that the meeting is only to establish the facts and is not a disciplinary meeting.</li>
<li><b>Suspension only if needed.</b> Acas says suspension will only be needed in some situations. The Code says a suspension with pay should be as brief as possible, kept under review, and made clear it is not a disciplinary action. See <a href="../suspended-from-work/">suspension from work</a>.</li>
</ul>

<h2>Gathering the facts</h2>
<ul>
<li><b>Evidence.</b> Acas lists things like emails, paperwork, receipts, computer and phone records, CCTV, attendance records and vehicle trackers.</li>
<li><b>Keep a note of how.</b> Acas says the investigator should keep a written record of how and why they got any evidence.</li>
<li><b>Both sides.</b> Acas says the investigator should not try to prove guilt, but get evidence from both sides.</li>
<li><b>How long.</b> Acas says: "While an investigation should be completed as quickly as possible, it always needs to be thorough and fair." Its examples are a day for a simple case and several weeks for a more complicated one.</li>
</ul>

<h2>Investigation meetings</h2>
<ul>
<li><b>In writing, with notice.</b> Acas says to let the person know in writing, give reasonable notice and book a private room.</li>
<li><b>A companion.</b> Acas says: "In a disciplinary investigation meeting, there is no legal right to be accompanied." It says it is good practice to allow it, and the Code says an employer's own procedure may allow it. See the <a href="../right-to-be-accompanied/">right to be accompanied</a>.</li>
<li><b>Not a hearing.</b> The Code says an investigatory meeting should not by itself result in any disciplinary action.</li>
<li><b>Questions.</b> Acas says to ask questions in a neutral, non-confrontational way, and to record replies and any refusals to reply.</li>
<li><b>At the end,</b> Acas says to ask if there are other witnesses to speak to, and to give the person a copy of their statement to check.</li>
<li><b>Recording.</b> Acas says recording a meeting needs everyone's agreement, and a secret recording might be treated as misconduct.</li>
</ul>

<h2>Witnesses</h2>
<ul>
<li>Acas says: "A witness statement is usually a signed copy of the notes from an investigation meeting."</li>
<li>It says a statement should give the witness's name and job title, what they saw, heard or know, how they came to know it, and the date, and be signed.</li>
</ul>

<h2>The report</h2>
<ul>
<li>Acas says the report should include which facts were established, which were not, and whether there were any mitigating circumstances.</li>
<li>It says: "If any information is left out, it could make the investigation unfair."</li>
<li>If the terms of reference ask for recommendations, Acas says the investigator may recommend formal action, informal action or no further action. It says the investigator should not discuss what the sanctions might be.</li>
<li>At any hearing, Acas says the investigator is there to give facts, not to give an opinion or present the case against the worker.</li>
</ul>

<h2>What happens next</h2>
<ul>
<li><b>No case.</b> Acas says that if there is no evidence, the employer should end the procedure and tell the worker there will be no further action.</li>
<li><b>Informal.</b> Acas says to check again whether it can be resolved informally, for example with training, coaching or mediation. See <a href="../informal-warning-letter-of-concern/">a letter of concern</a>.</li>
<li><b>A hearing.</b> Otherwise, Acas says to follow the next steps in the procedure. The Code says it would normally be appropriate to send copies of any written evidence with the letter calling the employee to the hearing. See the <a href="../disciplinary-meeting-invitation-letter/">disciplinary meeting invitation letter</a> and <a href="../how-to-dismiss-an-employee-fairly/">a fair disciplinary process</a>.</li>
</ul>

<h2>Our own checklist</h2>
<p>No official page gives these steps in this order. They are our own suggestions.</p>
<ol>
<li><b>Name the investigator</b> and write a one-page terms of reference.</li>
<li><b>Tell the employee</b> what is being looked into, unless there is a real risk to the evidence.</li>
<li><b>Gather documents first,</b> then hold the meetings, starting with witnesses.</li>
<li><b>Meet the employee,</b> with notes they can check and sign.</li>
<li><b>Write the report</b>: facts found, facts not found, anything in their favour.</li>
<li><b>Decide the next step</b> with someone other than the investigator, where you can.</li>
</ol>

{shop.writing(SITE_ID, "../", "Acas says the investigator should keep a written record of how and why they got any evidence, and that a witness statement is usually a signed copy of the notes from a meeting. If the facts point to a hearing, the Code says it would normally be appropriate to send copies of any written evidence with the invitation.", ["Formal meeting notes", "Letter: invitation to a formal meeting, with the right to be accompanied", "Fair dismissal checklist to tick through before any decision"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A fixed number of days</b> for an investigation.</li>
<li><b>Set wording</b> for the terms of reference or the report.</li>
</ul>
"""
faq_inv = [
    ("Do I have to investigate before a disciplinary?",
     "The Acas Code says to carry out necessary investigations without unreasonable delay to establish the facts. Acas says that if the employer does not carry out a reasonable investigation, any decisions are likely to be unfair."),
    ("Who should carry out the investigation?",
     "Acas says someone not involved in the case, such as another manager or HR, and that where possible a different person should handle the investigation, the hearing and the appeal."),
    ("Can the employee bring someone to an investigation meeting?",
     "Acas says there is no legal right to be accompanied in a disciplinary investigation meeting, but that it is good practice to allow it. The Code says an employer's own procedure may allow it."),
    ("How long should an investigation take?",
     "Acas says as quickly as possible, but it must be thorough and fair. Its examples are a day for a simple case and several weeks for a more complicated one."),
    ("What goes in an investigation report?",
     "Acas says which facts were established, which were not, and whether there were any mitigating circumstances. It says leaving information out could make the investigation unfair."),
]
guide("disciplinary-investigation/",
      "Investigating before a disciplinary: the steps for employers",
      "For employers: what Acas and the Acas Code say about investigating before a disciplinary hearing, who investigates, meetings, witnesses, the report and what comes next, with our own checklist.",
      g_inv, faq_inv, [], "", checked=INV_CHECKED,
      sources_html=(f'<p>Sources: the Acas guide "Investigations at work": <a href="{SRC["acas_invest_1"]}" rel="noopener">step 1</a>, '
                    f'<a href="{SRC["acas_invest_2"]}" rel="noopener">step 2</a>, <a href="{SRC["acas_invest_3"]}" rel="noopener">step 3</a>, '
                    f'<a href="{SRC["acas_investigation_meetings"]}" rel="noopener">step 4</a>, <a href="{SRC["acas_invest_5"]}" rel="noopener">step 5</a> and '
                    f'<a href="{SRC["acas_invest_6"]}" rel="noopener">step 6</a> (each last updated 24 June 2026), and the '
                    f'<a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a> (published 11 March 2015; paragraphs 5 to 9). Checked on {INV_CHECKED}.</p>'))


# ----- Guide: gross misconduct (the employer's side) -----
# Facts: Acas "Types of dismissal" (27 October 2026), "Step 1: understanding the options" and "Step 5: deciding on the
# disciplinary outcome" (both 4 December 2025), the Acas Code (published 11 March 2015) paragraphs 3, 8, 22, 23 and 24,
# read at about 23:15 UTC on 1 December 2026; Acas "Dismissals with and without notice" (27 October 2026) and GOV.UK
# on holiday before leaving a job, read earlier the same day. The tick list and the tips are the site's own.
GM_CHECKED = "1 December 2026"
GM_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var L=['You have investigated and have the facts','You told the employee the allegations and evidence in writing','You held a meeting and let them bring a companion','A manager with authority decided, after the meeting','You looked at what was done in similar cases before','You will tell them the reasons, and their right of appeal, in writing'];
$('gmgo').addEventListener('click',function(){
  var miss=[];for(var i=0;i<L.length;i++){if(!$('gm'+i).checked)miss.push(L[i]);}
  var out=$('gmout');
  if(!miss.length){out.innerHTML='<div class="result"><div class="big">All six steps ticked</div><ul><li>Those are the steps the Acas Code and Acas describe. Put the outcome in writing: see the <a href="../dismissal-letter-with-notice/">dismissal letter</a> page.</li><li>Pay what is still owed: wages for work done, holiday not taken and expenses.</li></ul></div>';}
  else{out.innerHTML='<div class="result warn"><div class="big">'+miss.length+' step'+(miss.length>1?'s':'')+' not done yet</div><ul><li>'+miss.join('</li><li>')+'</li><li>Acas says the employer must still carry out an investigation and a fair disciplinary procedure, even for gross misconduct.</li></ul></div>';}
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
"""
g_gm = f"""
<h1>Gross misconduct: what it is and how to deal with it fairly</h1>
<p class="lead">Gross misconduct can justify dismissal without notice, even for a first offence. But Acas and the Acas Code are clear that a fair process still comes first. This page sets out what they say, with a tick list to check your steps. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>What it is</dt><dd>Something very serious, or with very serious effects</dd></div>
<div><dt>First offence</dt><dd>Can lead to dismissal without notice</dd></div>
<div><dt>The process</dt><dd>Investigation and a fair procedure, always</dd></div>
<div><dt>Still owed</dt><dd>Pay for work done, holiday and expenses</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<div class="card" id="gm-tool">
<h2 style="margin-top:0">Check your steps</h2>
<p>Tick what you have done.</p>
<label><input type="checkbox" id="gm0"> You have investigated and have the facts</label>
<label><input type="checkbox" id="gm1"> You told the employee the allegations and evidence in writing</label>
<label><input type="checkbox" id="gm2"> You held a meeting and let them bring a companion</label>
<label><input type="checkbox" id="gm3"> A manager with authority decided, after the meeting</label>
<label><input type="checkbox" id="gm4"> You looked at what was done in similar cases before</label>
<label><input type="checkbox" id="gm5"> You will tell them the reasons, and their right of appeal, in writing</label>
<button id="gmgo" type="button">Check</button>
<div id="gmout" aria-live="polite"></div>
</div>
<p>Nothing you tick leaves your phone or computer. The six steps are our own summary of the Acas pages below.</p>

<h2>What gross misconduct is</h2>
<ul>
<li>Acas says: "Gross misconduct is when an employee has done something that's very serious or has very serious effects."</li>
<li><b>Acas's examples:</b> fraud, physical violence, "gross negligence" (a serious lack of care to their duties or other people) and serious insubordination, for example refusing to take reasonable orders from a supervisor.</li>
<li><b>It depends on the workplace.</b> Acas says what is seen as gross misconduct can depend on the organisation, and that an organisation might have its own policy or rules with other examples.</li>
<li><b>Put examples in your rules.</b> The Code says: "Disciplinary rules should give examples of acts which the employer regards as acts of gross misconduct." Its examples include theft or fraud, physical violence, gross negligence or serious insubordination.</li>
</ul>

<h2>Dismissal without notice, after a fair process</h2>
<ul>
<li><b>A first offence.</b> The Code says some acts, termed gross misconduct, "may call for dismissal without notice for a first offence".</li>
<li><b>But follow the process.</b> It also says "a fair disciplinary process should always be followed, before dismissing for gross misconduct". Acas says that even where there has been gross misconduct, the employer must still carry out an investigation and a fair disciplinary procedure.</li>
<li><b>Then the decision.</b> Acas says the employer might then decide on dismissal without notice or pay in lieu of notice. The Code says only a manager with the authority to dismiss should take the decision.</li>
<li><b>Fair and consistent.</b> Acas says the outcome should be based on the findings from the investigation and meetings, what is fair and reasonable, and what the organisation has done in similar cases before. The Code says what is reasonable depends on all the circumstances of the case.</li>
<li><b>The steps.</b> See <a href="../disciplinary-investigation/">investigating before a disciplinary</a>, the <a href="../disciplinary-meeting-invitation-letter/">meeting invitation letter</a> and <a href="../how-to-dismiss-an-employee-fairly/">how to dismiss an employee fairly</a>.</li>
</ul>

<h2>Suspension while you investigate</h2>
<ul>
<li>The Code says a suspension with pay should be as brief as possible, kept under review, and made clear that it is not a disciplinary action. See <a href="../suspended-from-work/">suspension from work</a>.</li>
</ul>

<h2>Pay when someone is dismissed</h2>
<ul>
<li><b>Notice.</b> Acas says that if the employee has done something serious enough to justify dismissal for gross misconduct, they would not be entitled to the statutory notice period or any payment for it.</li>
<li><b>What is still owed.</b> Acas says the employer must still pay for work not yet paid for, holiday built up and expenses owed.</li>
<li><b>Holiday.</b> GOV.UK says: "Employers must pay for untaken statutory leave, even if the worker is dismissed for gross misconduct." Work it out with the <a href="../holiday-pay-calculator/">holiday pay calculator</a>.</li>
</ul>

<h2>Why it matters</h2>
<ul>
<li>The Code's foreword says a tribunal can adjust an award by up to 25 per cent for an unreasonable failure to follow it.</li>
<li>From 1 January 2027 the time in a job for unfair dismissal protection is due to fall to 6 months. See <a href="../employers-unfair-dismissal-2027/">what the change means for employers</a>.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>List your examples of gross misconduct in your rules now, before you need them, and make sure staff have seen them.</li>
<li>Keep the investigation and the decision with different people where you can.</li>
<li>Write down why the act was serious enough, and what you considered in the employee's favour.</li>
</ul>

{shop.writing(SITE_ID, "../", "The Code says a fair disciplinary process should always come before a dismissal for gross misconduct, and that the employee should be told the reasons and their right of appeal. So the writing is the same as any fair dismissal: the invitation, notes of the meeting, the outcome letter and the appeal.", ["Letter: invitation to a formal meeting, with the right to be accompanied", "Formal meeting notes", "Fair dismissal checklist to tick through before any decision", "Letter: appeal meeting"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A full list</b> of what counts as gross misconduct. Acas says it can depend on the organisation.</li>
<li><b>Set wording</b> for the rules or for a dismissal letter without notice.</li>
</ul>
"""
faq_gm = [
    ("What counts as gross misconduct?",
     "Acas says gross misconduct is when an employee has done something that's very serious or has very serious effects. Its examples are fraud, physical violence, gross negligence and serious insubordination. The Acas Code adds theft, and says disciplinary rules should give examples."),
    ("Can I dismiss someone on the spot for gross misconduct?",
     "Not without a fair process. The Acas Code says gross misconduct may call for dismissal without notice for a first offence, but that a fair disciplinary process should always be followed first. Acas says the employer must still investigate."),
    ("Do I have to pay notice for gross misconduct?",
     "Acas says an employee dismissed for gross misconduct would not be entitled to the statutory notice period or any payment for it, but the employer must still pay for work not yet paid for, holiday built up and expenses owed."),
    ("Do I pay holiday to someone dismissed for gross misconduct?",
     "Yes. GOV.UK says employers must pay for untaken statutory leave, even if the worker is dismissed for gross misconduct."),
]
guide("gross-misconduct/",
      "Gross misconduct: what it is and how to deal with it fairly",
      "For employers: what Acas and the Acas Code say gross misconduct is, the examples, dismissal without notice after a fair process, suspension, and the pay still owed. With a tick list of the steps.",
      g_gm, faq_gm, [], GM_JS, checked=GM_CHECKED,
      sources_html=(f'<p>Sources: Acas on <a href="{SRC["acas_types_dismissal"]}" rel="noopener">types of dismissal</a> (27 October 2026), '
                    f'<a href="{SRC["acas_notice"]}" rel="noopener">dismissals with and without notice</a> (27 October 2026), '
                    f'<a href="{SRC["acas_disc_options"]}" rel="noopener">understanding the options</a> and <a href="{SRC["acas_disc_outcome"]}" rel="noopener">deciding on the disciplinary outcome</a> (both 4 December 2025); '
                    f'GOV.UK on <a href="{SRC["govuk_holiday_leaving"]}" rel="noopener">holiday before leaving a job</a>; and the '
                    f'<a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a> (published 11 March 2015; its foreword and paragraphs 3, 8, 22, 23 and 24). Checked on {GM_CHECKED}.</p>'))


# ----- Guide: how long a warning lasts -----
# Facts: the Acas guide "Discipline and grievances at work" (dated July 2020), pages 28, 29 and 32, read in full as text
# through the read-official-pdf workflow at about 23:20 UTC on 1 December 2026; Acas "Step 5: deciding on the
# disciplinary outcome" (4 December 2025); the Acas Code paragraphs 19 and 20 as already quoted on the written warning
# page. The tool's months are the guide's examples or the employer's own; it adds calendar months.
WL_CHECKED = "1 December 2026"
WL_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
function sync(){var k=$('wltype').value;$('wlmonths').value=k==='first'?6:(k==='final'?12:$('wlmonths').value);}
$('wltype').addEventListener('change',sync);sync();
$('wlgo').addEventListener('click',function(){
  var d=parseDay($('wldate').value),m=parseInt($('wlmonths').value,10),out=$('wlout');
  if(!d||!(m>0)){out.innerHTML='<div class="result warn"><div class="big">Please enter the date and the number of months.</div></div>';return;}
  var end=addMonths(d,m),live=end>todayDay();
  out.innerHTML='<div class="result'+(live?'':' warn')+'"><div class="big">'+(live?'Current until about ':'Ended about ')+nice(end)+'</div><ul>'+
   '<li>'+m+' calendar month'+(m>1?'s':'')+' from the day of the warning. Use the end date or period written in the warning letter if it says something different.</li>'+
   (live?'<li>Acas\\'s guide says further misconduct or poor performance while a warning is current may warrant the next stage.</li>':'<li>Acas\\'s guide says a decision to dismiss should not be based on an expired warning.</li>')+
   '<li>Our own count. The six and 12 months are examples from Acas\\'s guide, not legal limits.</li></ul></div>';
  out.scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
"""
g_wl = f"""
<h1>How long does a written warning last?</h1>
<p class="lead">No law sets a number of months. The Acas Code says each warning should say how long it will stay current, and Acas's guide gives examples: up to six months for a first written warning and 12 months for a final one. This page sets out what Acas says, with a tool that works out the end date. For employers and staff in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>First written warning</dt><dd>Up to 6 months, in Acas's example</dd></div>
<div><dt>Final written warning</dt><dd>12 months, or more in exceptional cases, in Acas's example</dd></div>
<div><dt>Who sets it</dt><dd>Your disciplinary procedure, and the letter</dd></div>
<div><dt>After it ends</dt><dd>Disregarded for disciplinary purposes</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<div class="card" id="wl-tool">
<h2 style="margin-top:0">Work out the end date</h2>
<label for="wltype">Which warning?</label>
<select id="wltype"><option value="first">First written warning (Acas example: 6 months)</option><option value="final">Final written warning (Acas example: 12 months)</option><option value="own">Another period, set by our procedure</option></select>
<label for="wlmonths">How many months?</label>
<input type="number" id="wlmonths" min="1" max="60" step="1" inputmode="numeric">
<label for="wldate">The date of the warning</label>
<input type="date" id="wldate">
<button id="wlgo" type="button">Show the end date</button>
<div id="wlout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>What Acas says</h2>
<ul>
<li><b>Say it in the warning.</b> Acas says a first or final written warning should include how long the warning will stay in place.</li>
<li><b>Set the periods in advance.</b> Acas's guide says disciplinary action should be disregarded for disciplinary purposes after a specified period of satisfactory conduct or performance, and that this period should be set clearly when the disciplinary procedure is drawn up.</li>
<li><b>The examples.</b> It says: "Normal practice is for different types of warnings to remain in force for different periods." Its example is a first written warning valid for up to six months, and a final written warning in force for 12 months, or more in exceptional circumstances.</li>
<li><b>Final warnings.</b> It says a final written warning should normally remain current for a specified period, for example 12 months, and say that further misconduct or poor performance may lead to dismissal.</li>
<li><b>Going straight to a final warning.</b> Acas says that in cases of serious misconduct or poor performance the employer can go straight to a final written warning.</li>
</ul>

<h2>When a warning has ended</h2>
<ul>
<li><b>Kept, but disregarded.</b> For misconduct, Acas's guide says a record of the warning should be kept, but it should be disregarded for disciplinary purposes after the set period.</li>
<li><b>Not a reason to dismiss.</b> It says a decision to dismiss should not be based on an expired warning, but that an expired warning may explain why the employer does not choose a lesser sanction.</li>
<li><b>A pattern.</b> It says that where someone's conduct is fine while a warning is current, only to lapse soon after, and a pattern emerges, the disciplinary record should be borne in mind in deciding how long any warning should last.</li>
<li><b>Records.</b> It says records should be confidential and kept no longer than necessary.</li>
</ul>

<h2>Our own tips</h2>
<ul>
<li>Write the periods for each kind of warning into your disciplinary procedure, and stick to them.</li>
<li>Put the end date, not just "6 months", in each warning letter.</li>
<li>Keep a list of current warnings and their end dates, and check it before any new disciplinary step.</li>
</ul>
<p>Writing a warning? See the <a href="../written-warning-letter/">written warning letter</a> page. Received one? Acas says you should be offered the right to appeal: see <a href="../disciplinary-appeal/">disciplinary appeals</a>.</p>

{shop.writing(SITE_ID, "../", "Acas says each written warning should include how long it will stay in place, and its guide says the period should be set in your procedure. So the writing is the warning letter itself, with its end date, and a record of the meeting it came from.", ["Letter: written warning", "Formal meeting notes", "Letter: appeal meeting"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A legal maximum</b> or minimum number of months.</li>
<li><b>How to count</b> the end date to the day. Our tool adds calendar months.</li>
</ul>
"""
faq_wl = [
    ("How long does a first written warning last?",
     "No law sets it. Acas's guide gives an example of a first written warning valid for up to six months, and says the period should be set in the disciplinary procedure and stated in the warning."),
    ("How long does a final written warning last?",
     "Acas's guide says a final written warning should normally remain current for a specified period, for example 12 months, or more in exceptional circumstances."),
    ("What happens when a warning expires?",
     "Acas's guide says a record may be kept, but the warning should be disregarded for disciplinary purposes after the set period, and a decision to dismiss should not be based on an expired warning."),
    ("Can an expired warning ever be taken into account?",
     "Acas's guide says an expired warning may explain why an employer does not choose a lesser sanction, and that where a pattern emerges the record should be borne in mind in deciding how long a new warning should last."),
]
guide("how-long-does-a-warning-last/",
      "How long does a written warning last? What Acas says, with a date tool",
      "How long a first or final written warning stays current, according to Acas: examples of six and 12 months, setting periods in your procedure, and what happens once a warning expires. With a tool for the end date.",
      g_wl, faq_wl, [], WL_JS, checked=WL_CHECKED,
      sources_html=(f'<p>Sources: Acas, <a href="{SRC["acas_guide_discipline"]}" rel="noopener">Discipline and grievances at work: the Acas guide</a> (dated July 2020, pages 28, 29 and 32), '
                    f'Acas on <a href="{SRC["acas_disc_outcome"]}" rel="noopener">deciding on the disciplinary outcome</a> (4 December 2025) and the '
                    f'<a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a> (published 11 March 2015). Checked on {WL_CHECKED}.</p>'))

# ----- Guide 17: how to dismiss an employee fairly (the steps in the Acas Code) -----
# Facts: facts.json "fair_dismissal". Read on 1 December 2026: the Acas Code of Practice on disciplinary and grievance
# procedures, three parts of the Acas step-by-step guide, the Acas pages about the updated Code, and four GOV.UK pages.
# The tick list and the six-step summary are the site's own short version of the Code, and the page says so.
FD = facts["fair_dismissal"]
FD_CHECKED = "1 December 2026"
FD_PCT = FD["adjust_percent"]
FD_DAYS = FD["written_reasons_days"]
FD_COMP_DAYS = FD["companion_days"]
FD_LETTER = "\n".join(f"<li>{e(x)}</li>" for x in FD["letter_covers"])
FD_TELL = "\n".join(f"<li>{e(x)}</li>" for x in FD["dismissal_tell"])
FD_GROSS = ", ".join(FD["gross_examples"][:-1]) + " or " + FD["gross_examples"][-1]
FD_DRAFT = "\n".join(f"<li>{e(x)}</li>" for x in FD["new_code"]["draft_changes"])
FD_NOT = "\n".join(f"<li>{x}</li>" for x in FD["official_pages_do_not_say"])
FD_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in FD["where_the_pages_differ"])
FD_STEPS = [
    ("Looked into the facts",
     "I have looked into what happened, without unreasonable delay.",
     "The Code says to carry out any necessary investigations, without unreasonable delay, to establish the facts of the case."),
    ("A different person for the meeting",
     "In a misconduct case, someone else will hold the meeting, if that is practicable.",
     "The Code says that in misconduct cases, where practicable, different people should carry out the investigation and the disciplinary hearing. It also says tribunals take the size and resources of an employer into account."),
    ("Told the employee in writing",
     "I have told the employee in writing what the problem is and what could happen, with copies of any written evidence.",
     "The Code says the written notice should have enough about the alleged misconduct or poor performance, and its possible consequences, for the employee to prepare. It says it would normally be appropriate to give copies of any written evidence."),
    ("Time, place and the right to bring someone",
     "The letter gives the time and place of the meeting and says they can bring a companion.",
     "The Code says the notice should give the time and venue for the meeting and tell the employee of their right to be accompanied."),
    ("Time to prepare",
     "The employee has had reasonable time to prepare.",
     "The Code says to hold the meeting without unreasonable delay, while allowing the employee reasonable time to prepare their case."),
    ("A meeting where they can answer",
     "At the meeting I went through the evidence and the employee could answer, ask questions and bring evidence.",
     "The Code says the employer should explain the complaint and go through the evidence, and the employee should be allowed to set out their case, ask questions, present evidence and call relevant witnesses."),
    ("The decision in writing",
     "I decided after the meeting and told the employee the decision in writing.",
     "The Code says to decide after the meeting whether action is justified, and to inform the employee in writing."),
    ("What a dismissal letter says",
     "For a dismissal: they have been told the reasons, the date the contract ends, the notice and how to appeal.",
     "The Code says the employee should be told as soon as possible the reasons for the dismissal, the date the contract will end, the notice period and their right of appeal. It says only a manager with the authority to dismiss should take the decision."),
    ("An appeal",
     "They can appeal, to someone not involved before if possible, and will get the result in writing.",
     "The Code says appeals should be heard without unreasonable delay, impartially and, wherever possible, by a manager who has not previously been involved, and the result should be given in writing as soon as possible."),
]
FD_TICKS = "\n".join(
    f'<label class="tick"><input type="checkbox" id="fd{i}"> <span>{e(label)}</span></label>'
    for i, (_, label, _) in enumerate(FD_STEPS))
FAIRDIS_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var STEPS=__STEPS__;
$('fdgo').addEventListener('click',function(){
  var missing=[],i;
  for(i=0;i<STEPS.length;i++){if(!$('fd'+i).checked)missing.push(STEPS[i]);}
  var done=STEPS.length-missing.length,kind,big,items=[];
  if(!missing.length){
    kind='ok';big='You have ticked all '+STEPS.length+' steps on this list';
    items.push('These are the main steps in the Acas Code of Practice for a conduct or performance case.');
    items.push('<b>A fair process is only half of it.</b> GOV.UK says a dismissal also needs a valid reason, and the employer must act reasonably. Both are set out below.');
    items.push('<b>Keep the paperwork.</b> The Code says employers would be well advised to keep a written record of any disciplinary case.');
  }else{
    kind='warn';big=missing.length+(missing.length===1?' step is':' steps are')+' not ticked yet';
    items.push('You have ticked '+done+' of '+STEPS.length+'. This is what the Acas Code says about the rest:');
    for(i=0;i<missing.length;i++)items.push('<b>'+missing[i][0]+'.</b> '+missing[i][1]);
    items.push('A tribunal can raise an award by up to __PCT__% where an employer has unreasonably failed to follow the Code.');
  }
  items.push('This list is our own short version of the Code. It is not legal advice, and it does not cover redundancy, the end of a fixed-term contract or long-term illness. Before you dismiss someone, get advice from Acas.');
  $('fdout').innerHTML='<div class="result '+kind+'"><div class="big">'+big+'</div><ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul></div>';
  $('fdout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""".replace("__STEPS__", json.dumps([[a, c] for a, _, c in FD_STEPS], ensure_ascii=False).replace("</", "<\\/")).replace("__PCT__", str(FD_PCT))
g_fd = f"""
<h1>How to dismiss an employee fairly: the steps in the Acas Code</h1>
<p class="lead">From 1 January 2027 staff in England, Scotland and Wales are due to be protected from unfair dismissal after 6 months in a job, not 2 years. So many more dismissals will need a fair reason and a fair process. This is what the Acas Code of Practice and GOV.UK say an employer should do, step by step, with a list to tick through.</p>
<dl class="facts">
<div><dt>A fair dismissal needs</dt><dd>A valid reason, and acting reasonably</dd></div>
<div><dt>The steps to follow</dt><dd>The Acas Code of Practice</dd></div>
<div><dt>If the Code is not followed</dt><dd>An award can go up by up to {FD_PCT}%</dd></div>
<div><dt>Written reasons, if asked</dt><dd>Within {FD_DAYS} days</dd></div>
</dl>
<div class="card" id="fair-process-tool">
<h2 style="margin-top:0">Have you covered the steps in the Acas Code?</h2>
<p>For a conduct or performance case. Tick each step you have done, or will do. Nothing you tick leaves your phone or computer.</p>
{FD_TICKS}
<button id="fdgo" type="button">Show what is missing</button>
<div id="fdout" aria-live="polite"></div>
</div>
<p>{NOT_YET}</p>

<h2>First, a fair reason</h2>
<p>GOV.UK says a dismissal is fair only if the employer has a valid reason and acts reasonably. It says valid reasons include:</p>
<ul>
{FAIR}
</ul>
<p>GOV.UK says a tribunal would look at whether the employer:</p>
<ul>
{REASONABLE}
</ul>
<p>Our <a href="../unfair-dismissal-checker/">unfair dismissal checker</a> shows whether a member of staff has been in the job long enough to be protected. Protection from discrimination and from dismissal for an "automatically unfair" reason needs no minimum time in the job.</p>

<h2>What the Acas Code is</h2>
<ul>
<li><b>The minimum to follow.</b> Acas says its Code of Practice on disciplinary and grievance procedures "is the minimum an organisation should follow".</li>
<li><b>It is not the law itself.</b> The Code says a failure to follow it does not, in itself, make an employer liable to proceedings. But tribunals take it into account.</li>
<li><b>Up to {FD_PCT}%.</b> The Code says a tribunal can adjust an award by up to {FD_PCT} per cent for an unreasonable failure to follow it. An award can go up if the employer did not follow it, and down if the employee did not.</li>
<li><b>What it covers.</b> The Code says disciplinary situations include misconduct and poor performance.</li>
<li><b>What it does not cover.</b> The Code says it does not apply to redundancy dismissals, or to a fixed-term contract that is not renewed when it ends. Those dismissals still have to be fair.</li>
<li><b>Small employers.</b> The Code says tribunals will take the size and resources of an employer into account, and that it may sometimes not be practicable for all employers to take every step in it.</li>
<li><b>Rules in writing.</b> The Code says rules and procedures should be set down in writing and be specific and clear. GOV.UK says you must set out your dismissal and disciplinary rules in writing, and that a tribunal can order you to pay compensation if you do not.</li>
<li><b>Which version.</b> The Code in force today was published on 11 March 2015. An updated one is on its way: see <a href="#new-code">further down</a>.</li>
</ul>

<h2>Try a quiet word first</h2>
<ul>
<li>The Code says many issues can be resolved informally, and that "a quiet word is often all that is required".</li>
<li>GOV.UK says an informal discussion may be enough if the misconduct or poor performance was a one-off and the employee has a good disciplinary record.</li>
<li>If that does not work, the Code says the matter may be pursued formally. The steps below are the formal route.</li>
</ul>

<h2>The six steps</h2>
<p>This is our own short version of the disciplinary part of the Code. The words after "The Code says" are what it says.</p>
<h3>1. Establish the facts</h3>
<ul>
<li>The Code says to carry out any necessary investigations, without unreasonable delay, to establish the facts of the case. See <a href="../disciplinary-investigation/">investigating before a disciplinary</a>.</li>
<li><b>Two people if you can.</b> The Code says that in misconduct cases, where practicable, different people should carry out the investigation and the disciplinary hearing.</li>
<li>The Code says a meeting held only to investigate should not by itself result in any disciplinary action.</li>
<li><b>Suspension.</b> The Code says a period of suspension with pay should be as brief as possible and kept under review, and it should be made clear that it is not a disciplinary action. GOV.UK says you can suspend without pay only if the contract says so. See our page on <a href="../suspended-from-work/">suspension from work</a>.</li>
</ul>
<h3>2. Tell the employee in writing</h3>
<ul>
<li>The Code says the written notice should have enough about the alleged misconduct or poor performance, and its possible consequences, for the employee to prepare.</li>
<li>The Code says it would normally be appropriate to give copies of any written evidence, which may include witness statements.</li>
<li>The Code says the notice should give the time and venue of the meeting and tell the employee of their right to be accompanied.</li>
</ul>
<p>Acas says that, in good time before the hearing, the employer should put in writing:</p>
<ul>
{FD_LETTER}
</ul>
<p>What to put in that letter, line by line: <a href="../disciplinary-meeting-invitation-letter/">disciplinary meeting invitation letter</a>.</p>
<h3>3. Hold a meeting</h3>
<ul>
<li>The Code says to hold the meeting without unreasonable delay, while allowing the employee reasonable time to prepare their case.</li>
<li>The Code says the employer should explain the complaint and go through the evidence that has been gathered.</li>
<li>The Code says the employee should be allowed to set out their case and answer any allegations, and have a reasonable opportunity to ask questions, present evidence and call relevant witnesses.</li>
<li>Acas says to make sure someone takes notes.</li>
</ul>
<h3>4. Let them bring a companion</h3>
<ul>
<li><b>It is a legal right.</b> The Code says workers have a statutory right to be accompanied at a meeting that could result in a formal warning or some other disciplinary action.</li>
<li><b>Who.</b> The Code says the companion may be a fellow worker, a trade union representative, or an official employed by a trade union. Acas says an employer might allow someone else, for example a partner.</li>
<li>The Code says employers must agree to a worker's reasonable request to be accompanied.</li>
<li><b>What the companion can do.</b> The Code says the companion can put and sum up the worker's case, respond for the worker, and confer with them during the hearing.</li>
<li><b>If the companion cannot come.</b> The Code says the employer must postpone the hearing to a reasonable time, not more than {FD_COMP_DAYS} working days after the date first proposed.</li>
<li>Our page on the <a href="../right-to-be-accompanied/">right to be accompanied</a> has the detail, with a tool that works out the last day.</li>
</ul>
<h3>5. Decide, and put it in writing</h3>
<ul>
<li>The Code says to decide after the meeting whether disciplinary or any other action is justified, and to inform the employee in writing.</li>
<li>Acas says the employer should tell the employee of the outcome as soon as possible.</li>
<li><b>Who decides.</b> The Code says a decision to dismiss should only be taken by a manager who has the authority to do so.</li>
</ul>
<h3>6. Offer an appeal</h3>
<ul>
<li>The Code says appeals should be heard without unreasonable delay, ideally at an agreed time and place.</li>
<li>The Code says employees should let the employer know the grounds for their appeal in writing.</li>
<li><b>Someone new if you can.</b> The Code says the appeal should be dealt with impartially and, wherever possible, by a manager who has not previously been involved in the case.</li>
<li>The Code says workers have a statutory right to be accompanied at appeal hearings.</li>
<li>The Code says employees should be told the result of the appeal in writing as soon as possible.</li>
</ul>

<h2>Warnings before a dismissal</h2>
<ul>
<li><b>A first written warning.</b> The Code says that where misconduct is confirmed, or performance is unsatisfactory, it is usual to give the employee a written warning.</li>
<li><b>A final written warning.</b> The Code says a further act of misconduct, or a failure to improve within a set period, would normally result in a final written warning. If the first problem is serious enough, it may be appropriate to go straight to one. What a warning letter should say: <a href="../written-warning-letter/">written warning letter</a>.</li>
<li><b>What a warning says.</b> The Code says it should set out the misconduct or poor performance, the change needed and by when, how long the warning will remain current, and what could happen if things do not improve.</li>
<li><b>Three meetings on GOV.UK.</b> GOV.UK describes a first meeting and a first written warning, then a second meeting and a final written warning with a new plan and timescales, then a third meeting where dismissal is possible. It says you must tell the employee of your final decision, whatever it is.</li>
<li><b>When Acas says dismissal can follow.</b> Acas gives two cases: gross misconduct, or the procedure has had to be repeated and the employee already had a final written warning.</li>
</ul>

<h2>Gross misconduct</h2>
<ul>
<li>The Code's examples of gross misconduct are {FD_GROSS}. GOV.UK says to include examples of what you count as misconduct in your disciplinary rules.</li>
<li><b>A fair process is still needed.</b> The Code says "a fair disciplinary process should always be followed" before dismissing for gross misconduct.</li>
<li>GOV.UK says that with gross misconduct you can dismiss the employee immediately, as long as you follow a fair procedure: investigate, and give the employee a chance to respond first.</li>
</ul>

<h2>If the employee does not come to the meeting</h2>
<ul>
<li>Acas says that if the employee is absent or off sick, the employer should contact them and rearrange the hearing.</li>
<li>The Code says that where an employee is persistently unable or unwilling to attend without good cause, the employer should make a decision on the evidence available.</li>
<li>Acas says an employer that goes ahead without the employee should tell them, and give them the chance to send a written statement.</li>
</ul>

{shop.writing(SITE_ID, "../", "The Acas Code and Acas's own guide ask for writing at almost every step: rules and procedures set down in writing; a letter telling the employee what the problem is and what could happen, with copies of any written evidence; notes taken at the meeting; the decision in writing; and the result of any appeal in writing. The Code also says employers would be well advised to keep a written record of any disciplinary case.", ["Letter: invitation to a formal meeting, with the right to be accompanied", "Formal meeting notes", "Letter: written warning", "Letter: dismissal with notice"])}
<h2>When you dismiss</h2>
<p>What to put in writing: the <a href="../dismissal-letter-with-notice/">dismissal letter with notice</a>. For a new starter, see also the <a href="../probation-dismissal-letter/">probation dismissal letter</a>. The Code says the employee should be told as soon as possible:</p>
<ul>
{FD_TELL}
</ul>
<ul>
<li><b>Notice.</b> GOV.UK says an employee must be given at least the notice in their contract or the legal minimum, whichever is longer. Our <a href="../notice-period-calculator/">notice period calculator</a> shows the legal minimum.</li>
<li><b>Written reasons.</b> GOV.UK says an employee with 2 years' service has the right to ask for a written statement of reasons, and the employer must supply it within {FD_DAYS} days of being asked. The government says the 2 years is due to fall to 6 months on 1 January 2027. See <a href="../written-reasons-for-dismissal-letter/">written reasons for dismissal</a>.</li>
<li><b>Maternity leave.</b> GOV.UK says an employee dismissed while on Statutory Maternity Leave must be given written reasons even if they have not asked, however long they have worked for the employer.</li>
<li><b>Keep a record.</b> The Code says employers would be well advised to keep a written record of any disciplinary case they deal with.</li>
</ul>

<h2 id="new-code">A new Acas Code is on its way</h2>
<ul>
<li>Acas ran a public consultation on a draft updated Code from 30 July to 23 September 2026.</li>
<li>When we read its consultation page on {FD_CHECKED}, Acas said it was "in the process of reviewing responses".</li>
<li><b>When.</b> Acas said in August 2026: "We expect the updated Code to come into effect in 2027." It has given no day or month.</li>
<li><b>What still has to happen.</b> Acas says it will redraft the Code, send it to the Secretary of State for approval, and then it is laid before Parliament.</li>
<li><b>Until then, the 2015 Code on this page is the one to follow.</b> None of the Acas pages we read says anything else.</li>
</ul>
<p>Acas says the draft's main changes include these. They are from a draft, so they could change:</p>
<ul>
{FD_DRAFT}
</ul>
<p>We will read the Acas pages again and update this page when the final Code is published.</p>

<h2>More for employers</h2>
<ul>
<li><a href="../employers-unfair-dismissal-2027/">Small employers: what to do before 1 January 2027</a></li>
<li><a href="../probation-period-rules/">Probation periods: the rules, and how they fit the 6-month rule</a></li>
<li><a href="../redundancy-pay-calculator/">Redundancy pay calculator</a>, for redundancy, which the Code does not cover</li>
</ul>

<h2>What the official pages do not say</h2>
<ul>
{FD_NOT}
</ul>
<h2>Where the official pages differ</h2>
<ul>
{FD_DIFFER}
</ul>
"""
faq_fd = [
    ("What is a fair reason to dismiss an employee?",
     "GOV.UK says valid reasons include the employee's capability or conduct, redundancy, something that prevents them from legally being able to do their job, and other substantial reasons. Even with a valid reason, the employer must also act reasonably, which includes following a fair procedure."),
    ("Do I have to follow the Acas Code of Practice?",
     f"Acas says the Code is the minimum an organisation should follow. The Code says a failure to follow it does not, in itself, make an employer liable to proceedings, but tribunals take it into account and can raise an award by up to {FD_PCT} per cent for an unreasonable failure to follow it."),
    ("Can I dismiss someone on the spot for gross misconduct?",
     "The Acas Code says a fair disciplinary process should always be followed before dismissing for gross misconduct. GOV.UK says you can dismiss immediately for gross misconduct as long as you follow a fair procedure, which means investigating and giving the employee a chance to respond first."),
    ("Does the employee have a right to bring someone to the meeting?",
     f"Yes. The Acas Code says workers have a statutory right to be accompanied at a meeting that could result in a formal warning or other disciplinary action, and at an appeal. The companion can be a fellow worker, a trade union representative or an official employed by a trade union. If the companion cannot come, the hearing must be postponed to a reasonable time, not more than {FD_COMP_DAYS} working days after the date first proposed."),
    ("Do I have to give reasons for a dismissal in writing?",
     f"The Acas Code says the employee should be told the reasons for the dismissal as soon as possible. GOV.UK says an employee with 2 years' service can ask for a written statement of reasons, which must be supplied within {FD_DAYS} days. The government says the 2 years is due to fall to 6 months on 1 January 2027."),
    ("Is the Acas Code changing?",
     "Acas consulted on a draft updated Code from 30 July to 23 September 2026 and said it expects the updated Code to come into effect in 2027. It has given no exact date. Until then the Code published on 11 March 2015 applies."),
]
FD_SOURCES = (
    f'<p>Sources: the <a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a>, '
    f'the Acas step-by-step guide on <a href="{SRC["acas_disc_fair"]}" rel="noopener">a fair procedure</a>, '
    f'<a href="{SRC["acas_disc_hearing"]}" rel="noopener">the hearing</a> and <a href="{SRC["acas_disc_outcome"]}" rel="noopener">the outcome</a>, '
    f'Acas on the updated Code (<a href="{SRC["acas_code_consultation"]}" rel="noopener">consultation</a>, '
    f'<a href="{SRC["acas_code_blog"]}" rel="noopener">what happens next</a>), and GOV.UK on '
    f'<a href="{SRC["govuk_conduct"]}" rel="noopener">dismissals for conduct or performance</a>, '
    f'<a href="{SRC["govuk_fair"]}" rel="noopener">fair dismissals</a> and <a href="{SRC["govuk_dismissal"]}" rel="noopener">dismissal rights</a>. '
    f'Checked on {FD_CHECKED}. The change on 1 January 2027 is from <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>')
guide("how-to-dismiss-an-employee-fairly/",
      "How to dismiss an employee fairly: the Acas Code steps",
      "The steps in the Acas Code for a fair dismissal in England, Scotland and Wales: the reason, investigation, meeting, companion, warnings and appeal. With a tick list.",
      g_fd, faq_fd, [], FAIRDIS_JS, checked=FD_CHECKED, sources_html=FD_SOURCES)

# ----- Guide: invitation to a disciplinary meeting (what to put in the letter), for small employers -----
# Facts: facts.json "fair_dismissal" and "accompanied" (read on 1 December 2026), and the Acas step 4 page read again
# at about 22:20 UTC on 1 December 2026 ("Last updated 4 December 2025"): the six points to put in writing, "in good time",
# asking for a companion, absence. The order of the letter and the notes under "Our own list" are the site's own.
DMI_CHECKED = "1 December 2026"
DMI_COVERS = "\n".join(f"<li>{e(x)}</li>" for x in FD["letter_covers"])
g_dmi = f"""
<h1>Disciplinary meeting invitation letter: what to put in it</h1>
<p class="lead">Before a formal disciplinary meeting, the Acas Code says the employee should be told in writing what the problem is, what could happen, and when and where the meeting is, and that they can bring someone. This page sets out what Acas asks for, our own suggestions for the letter, and the five working days rule if their companion cannot come. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>In writing?</dt><dd>Yes, the Acas Code says so</dd></div>
<div><dt>How much notice?</dt><dd>No set number: reasonable time to prepare</dd></div>
<div><dt>Bringing someone</dt><dd>A legal right at a disciplinary hearing</dd></div>
<div><dt>Companion not free?</dt><dd>Move it, up to {FD_COMP_DAYS} working days</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>What the Acas Code says the letter should do</h2>
<ul>
<li><b>Enough to prepare.</b> The Code says the written notice should have enough about the alleged misconduct or poor performance, and its possible consequences, for the employee to prepare their case.</li>
<li><b>The evidence.</b> The Code says it would normally be appropriate to give copies of any written evidence, which may include witness statements.</li>
<li><b>When, where and a companion.</b> The Code says the notice should give the time and venue of the meeting and tell the employee of their right to be accompanied.</li>
<li><b>Time to prepare.</b> The Code says to hold the meeting without unreasonable delay, while allowing the employee reasonable time to prepare their case.</li>
<li><b>Why it matters.</b> The Code says a tribunal can adjust an award by up to {FD_PCT} per cent for an unreasonable failure to follow it.</li>
</ul>
<p>Acas's step-by-step guide says that, in good time before the hearing, the employer should put in writing:</p>
<ul>
{DMI_COVERS}
</ul>

<h2>The right to bring someone</h2>
<ul>
<li>Acas says that, by law, an employee or worker has the right to be accompanied at a disciplinary hearing.</li>
<li><b>Who they can bring:</b> someone they work with, a trade union representative certified by their union to act as a companion, or an official employed by a trade union. Acas says an employer might allow others, for example a partner or legal representative.</li>
<li><b>How they ask.</b> Acas says the employee must make a reasonable request, tell the employer the companion's name and whether they are a colleague or a union representative, and give enough notice for the employer to make arrangements.</li>
<li><b>If the companion cannot come.</b> The Code says the employer must postpone the hearing to a time the employee proposes, as long as it is reasonable and not more than {FD_COMP_DAYS} working days after the date first proposed. Our <a href="../right-to-be-accompanied/">right to be accompanied</a> page has a tool that works out the last day.</li>
<li><b>Disabled employees.</b> Acas says employers must make reasonable adjustments for disabled employees, which might mean allowing someone else to be their companion.</li>
</ul>

<h2>What to put in the letter: our own list</h2>
<p>This is our suggested order for the letter, built from what the Code and Acas ask for above. It is not official wording.</p>
<ol>
<li><b>That it is a formal disciplinary meeting,</b> under your disciplinary procedure if you have one.</li>
<li><b>What the concern is,</b> in plain words: what happened or what has not improved, with dates.</li>
<li><b>The evidence,</b> with copies enclosed, and anything else you plan to talk about.</li>
<li><b>The day, time and place,</b> and who will hold the meeting. The Code says that in misconduct cases, where practicable, the person who looked into it should not be the one who holds the hearing.</li>
<li><b>The possible outcomes,</b> for example no action, a written warning, or, where it could come to that, dismissal. Only list dismissal if it is a real possibility.</li>
<li><b>The right to be accompanied,</b> who they can bring, and that they should tell you the name before the meeting.</li>
<li><b>That they can answer at the meeting,</b> bring evidence and ask for relevant witnesses.</li>
<li><b>Adjustments:</b> ask them to say if they need any.</li>
<li><b>What to do if they cannot come,</b> and a name to contact.</li>
</ol>

<h2>If they do not come</h2>
<ul>
<li>Acas says that if the employee is absent or off sick, the employer should contact them and rearrange the hearing.</li>
<li>Acas says an employer that decides to carry on without them should tell them and give them the chance to send a written statement, then tell them the decision in writing and of their right of appeal.</li>
<li>The Code says that where an employee is persistently unable or unwilling to attend without good cause, the employer should make a decision on the evidence available.</li>
</ul>

<h2>Is it a disciplinary meeting at all?</h2>
<ul>
<li><b>An investigation meeting is different.</b> The Code says a meeting held only to investigate should not by itself lead to disciplinary action, and there is no legal right to be accompanied at one, though an employer can allow it.</li>
<li><b>A quiet word may be enough.</b> The Code says many issues can be resolved informally. The formal letter is for when that has not worked, or the matter is serious.</li>
<li><b>Newer staff.</b> Staff are due to be protected from unfair dismissal after 6 months in a job, not 2 years. {NOT_YET} Our page on <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a> goes through every step of the Code.</li>
</ul>

{shop.writing(SITE_ID, "../", "The Acas Code asks for the concern, the possible consequences, the time and place and the right to be accompanied to be put in writing before a formal meeting, and for the decision to be put in writing after it. So a disciplinary case is a trail of paper: the invitation, the notes of the meeting, the outcome letter, and a check that each step was done.", ["Letter: invitation to a formal meeting, with the right to be accompanied", "Formal meeting notes", "Letter: written warning", "Fair dismissal checklist to tick through before any decision"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How many days' notice of the meeting to give.</b> The Code says reasonable time to prepare, and Acas says in good time.</li>
<li><b>Wording that must be used.</b> The Code and the Acas page say what to cover, not the words to use.</li>
<li><b>The exact day an updated Acas Code starts.</b> Acas has consulted on one and expects it to come into effect in 2027. This page uses the Code in force today.</li>
</ul>
"""
faq_dmi = [
    ("Does an invitation to a disciplinary meeting have to be in writing?",
     "The Acas Code says that if there is a disciplinary case to answer, the employee should be notified of this in writing, with enough information about the problem and its possible consequences to prepare, the time and venue of the meeting and their right to be accompanied."),
    ("How much notice should I give of a disciplinary meeting?",
     "No set number of days. The Acas Code says to hold the meeting without unreasonable delay while allowing the employee reasonable time to prepare, and Acas says the letter should go in good time before the hearing."),
    ("What should a disciplinary invitation letter include?",
     "Acas lists the alleged misconduct or performance issue, any evidence from the investigation, any other information the employer plans to talk about, the date, time and location, the right to be accompanied, and the possible outcomes."),
    ("What if the employee's companion cannot make the date?",
     "The Acas Code says the employer must postpone to a time the employee proposes, if it is reasonable and not more than five working days after the date first proposed."),
    ("What if the employee does not turn up?",
     "Acas says to contact them and rearrange if they are absent or off sick. The Code says that if they are persistently unable or unwilling to attend without good cause, the employer should decide on the evidence available."),
]
guide("disciplinary-meeting-invitation-letter/",
      "Disciplinary meeting invitation letter: what to put in it",
      "What the Acas Code says a letter inviting an employee to a disciplinary meeting must cover: the concern, evidence, possible outcomes, the right to be accompanied and notice. For employers.",
      g_dmi, faq_dmi, [], "", checked=DMI_CHECKED,
      sources_html=(f'<p>Sources: the <a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a>, '
                    f'the Acas step-by-step guide on <a href="{SRC["acas_disc_hearing"]}" rel="noopener">the hearing</a> (read again on {DMI_CHECKED}) '
                    f'and <a href="{SRC["acas_disc_fair"]}" rel="noopener">a fair procedure</a>, and Acas on <a href="{SRC["acas_code_blog"]}" rel="noopener">the updated Code</a>. '
                    f'Checked on {DMI_CHECKED}. The change on 1 January 2027 is from <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>'))

# ----- Guide: dismissal letter during probation or the first months of a job, for small employers -----
# Facts: the Acas probation dismissal page and the Acas notice page, read again at about 22:20 UTC on 1 December 2026
# ("Last updated 7 October 2026" and "Last updated 24 November 2025"); facts.json "fair_dismissal" (the Code, GOV.UK,
# read on 1 December 2026) and "unfair_dismissal" (automatically unfair reasons). The order of the letter is the site's own.
PDL_CHECKED = "1 December 2026"
g_pdl = f"""
<h1>Probation dismissal letter: what to put in it, and the 6-month rule</h1>
<p class="lead">If a new starter is not working out, Acas says dismissing during probation should be a last resort, with the correct notice, a fair procedure and the reasons in writing. This page sets out what the official pages say, what we suggest a dismissal letter covers, and why the first 6 months of a job matter more from 1 January 2027. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Reasons in writing?</dt><dd>Yes, Acas says so</dd></div>
<div><dt>Legal minimum notice</dt><dd>1 week, after 1 month in the job</dd></div>
<div><dt>Unfair dismissal protection</dt><dd>Due after 6 months from 1 January 2027</dd></div>
<div><dt>No minimum time</dt><dd>Discrimination and "automatically unfair" reasons</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>Before you write it</h2>
<ul>
<li><b>A last resort.</b> Acas says dismissing an employee during probation should be a last resort. It says employers should first take steps to avoid it, such as managing performance to help the employee improve, or extending the probation. See <a href="../extend-probation-period/">extending a probation period</a>.</li>
<li><b>A fair procedure.</b> Acas says an employer who dismisses someone should follow a fair procedure and give the reasons in writing, for example in a letter or email.</li>
<li><b>A meeting first.</b> Acas says employees have a right to request to be accompanied to meetings that could result in dismissal. Our page on the <a href="../disciplinary-meeting-invitation-letter/">invitation to a formal meeting</a> covers that letter.</li>
<li><b>Disabled employees.</b> Acas says employers must make reasonable adjustments for disabled employees.</li>
</ul>

<h2>Why the first 6 months matter from 2027</h2>
<ul>
<li><b>6 months, not 2 years.</b> Staff are due to be protected from unfair dismissal after 6 months in a job, not 2 years. {NOT_YET}</li>
<li><b>Probation wording does not change it.</b> Time in the job is what counts. Acas says employers might want probation to end before someone gets protection from unfair dismissal, but that this "does not avoid legal risks".</li>
<li><b>Some protection from day one.</b> No minimum time in the job is needed for protection from discrimination, or from dismissal for an "automatically unfair" reason. Acas says these include:</li>
</ul>
<ul>
{AUTO}
</ul>
<p>Our <a href="../probation-period-rules/">probation page</a> has a tool that shows, for one person, when their probation ends and when protection from unfair dismissal is due to start.</p>

<h2>Notice</h2>
<ul>
<li><b>The correct notice.</b> Acas says the employer must give the correct notice: the legal minimum or the notice in the contract. It says an employer can give more notice than the legal minimum, but not less.</li>
<li><b>The legal minimum.</b> Acas says it applies once someone has worked for the employer for at least a month, and is 1 week for 1 month to 2 years in the job.</li>
<li><b>Probation notice in the contract.</b> Acas says contractual notice can be in the contract, the written statement of employment particulars or a staff policy. Check what yours says for probation.</li>
<li>Our <a href="../notice-period-calculator/">notice period calculator</a> shows the legal minimum for any length of service.</li>
</ul>

<h2>What to put in the letter</h2>
<p>For a dismissal for conduct or performance, the Acas Code says the employee should be told as soon as possible:</p>
<ul>
{FD_TELL}
</ul>
<p>The Code also says a decision to dismiss should only be taken by a manager who has the authority to do so. Building on that, this is our own list for the letter. It is not official wording.</p>
<ol>
<li><b>The decision,</b> plainly, and the date of the meeting where it was discussed.</li>
<li><b>The reasons,</b> in plain words: what was expected, what happened, and what support or chances to improve were given.</li>
<li><b>The notice:</b> how long it is, the last day of work, and whether they are asked to work it.</li>
<li><b>Final pay:</b> pay for work done and any holiday they have built up and not taken.</li>
<li><b>The right to appeal:</b> who to write to, and by when.</li>
<li><b>Returning property,</b> and a name to contact.</li>
</ol>

<h2>Appeals and written reasons</h2>
<ul>
<li><b>Appeals.</b> The Code says appeals should be heard without unreasonable delay and, wherever possible, by a manager who has not previously been involved, with the result given in writing as soon as possible. Acas says a probation policy should include how to appeal the final probation outcome.</li>
<li><b>Written reasons, if asked.</b> GOV.UK says an employee with 2 years' service has the right to ask for a written statement of reasons, and the employer must supply it within {FD_DAYS} days of being asked. The government says the 2 years is due to fall to 6 months on 1 January 2027. See <a href="../written-reasons-for-dismissal-letter/">written reasons for dismissal</a>.</li>
<li><b>Maternity leave.</b> GOV.UK says an employee dismissed while on Statutory Maternity Leave must be given written reasons even if they have not asked, however long they have worked for the employer.</li>
<li><b>Keep a record.</b> The Code says employers would be well advised to keep a written record of any disciplinary case they deal with.</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says that when an employer dismisses someone during probation, they should give the reasons in writing. The Acas Code adds the date the contract ends, the notice period and the right of appeal, and says the appeal result should be in writing too. So a dismissal is a few short letters, each sent at the right time, and a check that every step came before them.", ["Letter: dismissal with notice", "Letter: appeal meeting", "Letter: written reasons for dismissal", "Fair dismissal checklist to tick through before any decision"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>Wording that must be used</b> in a dismissal letter. The Acas probation page asks for the reasons in writing, and the Code says what the employee should be told.</li>
<li><b>A shorter notice period just because it is probation.</b> The Acas pages we read give the legal minimum and the contract; they say nothing special for probation.</li>
<li><b>How long to give for an appeal.</b> No number of days is given.</li>
</ul>
"""
faq_pdl = [
    ("Do I have to give reasons when dismissing someone during probation?",
     "Acas says that when an employer dismisses someone they should follow a fair procedure and give the reasons in writing, for example in a letter or email."),
    ("How much notice do I give someone on probation?",
     "Acas says the employer must give the correct notice: the legal minimum or the notice in the contract, and never less than the legal minimum. The legal minimum is 1 week for someone who has worked there for 1 month to 2 years."),
    ("Can someone on probation claim unfair dismissal?",
     "Not usually until they have enough time in the job. That is 2 years now, and is due to fall to 6 months on 1 January 2027. No minimum time is needed for a claim of discrimination or for dismissal for an automatically unfair reason."),
    ("Does ending probation before 6 months avoid the new rule?",
     "Acas says employers might want probation to end before someone gets protection from unfair dismissal, but that this does not avoid legal risks. Time in the job is what counts, whatever the probation wording says."),
    ("What should a dismissal letter say?",
     "The Acas Code says the employee should be told the reasons for the dismissal, the date the employment contract will end, the notice period and their right of appeal."),
]
guide("probation-dismissal-letter/",
      "Probation dismissal letter: what to put in it, and the 6-month rule",
      "What Acas says about dismissing during probation: last resort, a fair procedure, reasons in writing, notice and appeal, and why the first 6 months matter from 1 January 2027.",
      g_pdl, faq_pdl, [], "", checked=PDL_CHECKED,
      sources_html=(f'<p>Sources: Acas on <a href="{SRC["acas_probation_dismissal"]}" rel="noopener">dismissal during probation</a> and '
                    f'<a href="{SRC["acas_notice_dismissal"]}" rel="noopener">notice when being dismissed</a> (both read again on {PDL_CHECKED}), '
                    f'the <a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a>, '
                    f'Acas on <a href="{SRC["acas_probation_process"]}" rel="noopener">a fair probation process</a>, and GOV.UK on '
                    f'<a href="{SRC["govuk_dismissal"]}" rel="noopener">dismissal rights</a>. Checked on {PDL_CHECKED}. '
                    f'The change on 1 January 2027 is from <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>'))

# ----- Guide: written warning letter (what the Acas Code says it must set out), for small employers -----
# Facts: the Acas step 5 page ("Last updated 4 December 2025") read again at about 22:18 UTC on 1 December 2026: the
# six points a first or final written warning should say, the outcome in writing, the appeal; facts.json "fair_dismissal"
# (the Code, paragraphs 19 to 21 and 26 to 29, read on 1 December 2026). The order of the letter is the site's own.
WWL_CHECKED = "1 December 2026"
WWL_SAYS = ["what the misconduct or performance issue is", "the changes needed, with a timescale",
            "what could happen if the changes are not made",
            "what could happen if there is further misconduct or no improvement to performance",
            "how long the warning will stay in place",
            "any support or training the employer will provide, if related to a performance issue"]
WWL_LIST = "\n".join(f"<li>{e(x)}</li>" for x in WWL_SAYS)
g_wwl = f"""
<h1>Written warning letter: what the Acas Code says it must set out</h1>
<p class="lead">After a formal disciplinary meeting, a written warning is the usual outcome where misconduct is confirmed or performance has not been good enough. Acas lists six things a first or final written warning should say. This page sets them out, adds our own suggestions for the letter, and covers final warnings, appeals and what happens if nothing improves. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Outcome in writing?</dt><dd>Yes, as soon as possible</dd></div>
<div><dt>How long it lasts</dt><dd>You decide, and the letter must say</dd></div>
<div><dt>Right of appeal</dt><dd>Offer it</dd></div>
<div><dt>Final warning first?</dt><dd>Only if it is serious enough</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>When a written warning fits</h2>
<ul>
<li><b>After the meeting, not before.</b> The Acas Code says to decide after the meeting whether disciplinary or other action is justified, and to tell the employee in writing.</li>
<li><b>The usual first step.</b> The Code says that where misconduct is confirmed or performance is unsatisfactory, it is usual to give a written warning.</li>
<li><b>Then a final written warning.</b> The Code says a further act or failure to improve within a set period would normally result in a final written warning. If the first misconduct or performance is serious enough, it may be appropriate to go straight to a final written warning.</li>
<li><b>Be consistent.</b> Acas says the employer should decide based on the findings from the investigation and meetings, what is fair and reasonable, and what their organisation has done in any similar cases before.</li>
<li><b>Other outcomes.</b> Acas also describes no action, an informal warning (which some organisations call a verbal warning), other action such as demotion instead of dismissal, and dismissal.</li>
</ul>

<h2>The six things the warning should say</h2>
<p>Acas says a first or final written warning should say:</p>
<ul>
{WWL_LIST}
</ul>
<p>The Code says the same in its own words: the nature of the problem, the change or improvement needed with a timescale, how long the warning will remain current, and the consequences of further misconduct or failure to improve.</p>

<h2>What to put in the letter: our own list</h2>
<p>This is our suggested order, built around the six points above. It is not official wording.</p>
<ol>
<li><b>Which warning it is:</b> a first written warning or a final written warning.</li>
<li><b>The meeting:</b> the date, who was there, and that you considered what the employee said.</li>
<li><b>The finding,</b> in plain words, with dates.</li>
<li><b>The six points</b> Acas lists, each one stated clearly.</li>
<li><b>Dates you can check:</b> the date the warning starts, the date it ends, and the date by which the change is needed.</li>
<li><b>The right of appeal:</b> who to write to, and by when. See <a href="../disciplinary-appeal/">holding an appeal</a>.</li>
<li><b>A copy kept</b> on the employee's file, and a copy given to them.</li>
</ol>

<h2>How long a warning lasts</h2>
<ul>
<li>Acas and the Code say the warning should state how long it will stay in place. Acas's longer guide, "Discipline and grievances at work", gives examples: a first written warning valid for up to six months, and a final written warning for 12 months. Your own policy sets the period. See <a href="../how-long-does-a-warning-last/">how long a warning lasts</a>, with a date tool.</li>
<li>Write the end date in the letter, so there is no doubt later about whether it was still current.</li>
</ul>

<h2>Appeals</h2>
<ul>
<li><b>Offer it.</b> Acas says the employer should offer the employee the right of appeal, for example if they feel the outcome is too severe or that any stage of the procedure was wrong or unfair.</li>
<li><b>Grounds in writing.</b> The Code says employees should let employers know the grounds for their appeal in writing.</li>
<li><b>Someone new if possible.</b> The Code says appeals should be dealt with impartially and, wherever possible, by a manager who has not previously been involved.</li>
<li><b>A companion.</b> The Code says workers have a statutory right to be accompanied at appeal hearings. See the <a href="../right-to-be-accompanied/">right to be accompanied</a>.</li>
<li><b>The result in writing.</b> The Code says the employee should be told the result in writing as soon as possible.</li>
</ul>

<h2>If nothing improves</h2>
<ul>
<li>Acas says that if conduct or performance has not improved in the time set, the employer should repeat the disciplinary procedure.</li>
<li>Acas says that not meeting the requirements of a final written warning in the time set could lead to dismissal. It gives two cases for dismissal: gross misconduct, or the procedure has had to be repeated and the employee already had a final written warning.</li>
<li>Every step of a dismissal is on our page on <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a>. Staff are due to be protected from unfair dismissal after 6 months in a job, not 2 years. {NOT_YET}</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says the outcome should be given in writing as soon as possible, and lists six things a written warning should say. The Code adds that the appeal result goes in writing too. So a warning is the note of the meeting, the warning letter itself, and, for a performance problem, a plan of what has to change and by when.", ["Letter: written warning", "Formal meeting notes", "Letter: concerns, with an improvement plan", "Letter: appeal meeting"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How long a warning should last.</b> Only that the warning must say.</li>
<li><b>How many days the employee has to appeal.</b> No number is given.</li>
</ul>
"""
faq_wwl = [
    ("What should a written warning letter include?",
     "Acas says a first or final written warning should say what the misconduct or performance issue is, the changes needed with a timescale, what could happen if the changes are not made or there is further misconduct, how long the warning will stay in place, and any support or training for a performance issue."),
    ("How long does a written warning last?",
     "The Acas Code gives no number of months and says the warning should state how long it will remain current. Acas's longer guide gives examples: a first written warning valid for up to six months, and a final written warning for 12 months, or more in exceptional circumstances."),
    ("Can I give a final written warning straight away?",
     "The Acas Code says that if the first misconduct or performance is sufficiently serious, it may be appropriate to move directly to a final written warning."),
    ("Does an employee have the right to appeal a written warning?",
     "Acas says the employer should offer the employee the right of appeal. The Code says appeals should be heard without unreasonable delay, by a manager not previously involved wherever possible, and the result given in writing."),
    ("Is a verbal warning the same as a written warning?",
     "No. Acas describes an informal warning, which some organisations call a verbal warning, as a separate outcome from a first or final written warning."),
]
guide("written-warning-letter/",
      "Written warning letter: what the Acas Code says it must set out",
      "The six things Acas says a first or final written warning should say, how long it lasts, appeals, and what happens if nothing improves. For employers in Great Britain.",
      g_wwl, faq_wwl, [], "", checked=WWL_CHECKED,
      sources_html=(f'<p>Sources: the Acas step-by-step guide on <a href="{SRC["acas_disc_outcome"]}" rel="noopener">deciding the outcome</a> (read again on {WWL_CHECKED}), '
                    f'the <a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a> and '
                    f'<a href="{SRC["acas_disc_fair"]}" rel="noopener">a fair procedure</a>. Checked on {WWL_CHECKED}. '
                    f'The change on 1 January 2027 is from <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>'))

# ----- Guide: performance improvement plan (raising concerns in writing), for small employers -----
# Facts: the Acas performance management pages "Problems with an employee's performance" and "Dismissals for capability
# or conduct" (both "Last updated 23 June 2026"), read at about 22:28 UTC on 1 December 2026. The order of the letter
# is the site's own.
PIP_CHECKED = "1 December 2026"
g_pip = f"""
<h1>Performance improvement plan: what Acas says it should set out</h1>
<p class="lead">When someone's work is not good enough, Acas says employers should first try to understand why, and help them improve before any formal procedure. If informal steps do not work, a performance improvement plan is the next step. This page sets out what Acas says the plan should include, our own suggestions for the letter that goes with it, and how it fits with warnings and the 6-month rule. For employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>First step</dt><dd>Understand why, then support</dd></div>
<div><dt>The plan sets out</dt><dd>Objectives, a timeline, support</dd></div>
<div><dt>In writing?</dt><dd>Acas says it is a good idea</dd></div>
<div><dt>Disability</dt><dd>Reasonable adjustments first</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>Before a plan</h2>
<ul>
<li><b>Find the cause.</b> Acas says that if there are problems with someone's performance at work, employers should try to understand why.</li>
<li><b>Support first.</b> For a problem with ability, Acas says the employer could help the employee improve by offering support, for example through coaching or mentoring, and training.</li>
<li><b>Before anything formal.</b> Acas says employers should take steps to try to help someone improve before starting a formal disciplinary procedure. A first step is often a private talk, confirmed in a <a href="../informal-warning-letter-of-concern/">letter of concern</a>.</li>
<li><b>Disability.</b> Acas says that if an employee has a disability, employers must make reasonable adjustments, for example giving more time for written tasks, adjusting shift patterns or providing specialist equipment.</li>
<li><b>Illness.</b> Acas says that if sickness prevents an employee doing their job, the employer should take steps to support them back to work, and that dismissing someone because illness prevents them doing their job should be a last resort.</li>
</ul>

<h2>What the plan should set out</h2>
<p>Acas says that if informal steps do not work, employers could consider a performance improvement plan, sometimes called a training or development plan. It says the plan should set out:</p>
<ul>
<li>specific objectives for the employee</li>
<li>a reasonable timeline to meet them</li>
<li>any further support or training they need</li>
</ul>
<ul>
<li><b>Talk it through.</b> Acas says employers should talk to the employee about the plan to make sure they understand it, and that it is a good idea to share a written record with them.</li>
<li><b>Say what happens next.</b> Acas says the employer should make clear what will happen if the employee does not make the required improvements. It gives an extension to the timeline, or a final written warning followed by dismissal if the issue continues, as options.</li>
<li><b>Keep records.</b> Acas says it is important to keep a record of any conversations with employees about performance.</li>
</ul>

<h2>What to put in the letter: our own list</h2>
<p>This is our suggested order for the letter that goes with the plan. It is not official wording.</p>
<ol>
<li><b>The concern,</b> with examples and dates, and what good work looks like in the role.</li>
<li><b>What you have talked about,</b> including anything the employee said about the cause.</li>
<li><b>The objectives,</b> each one specific, with how it will be measured.</li>
<li><b>The timeline,</b> and the dates you will meet to review progress.</li>
<li><b>The support:</b> training, coaching, or any adjustments agreed.</li>
<li><b>What happens if it works,</b> and what could happen if it does not, said plainly.</li>
<li><b>An invitation</b> to raise anything that is getting in the way, including health.</li>
</ol>

<h2>If it does not work</h2>
<ul>
<li><b>A fair procedure.</b> Acas says that to dismiss someone because of a conduct or capability issue, employers must follow a fair procedure, in line with the Acas Code of Practice, which a tribunal takes into account. It says this is likely to be a disciplinary procedure, and that a separate capability procedure must be followed if the employer has one.</li>
<li><b>Other roles first.</b> Before dismissing for capability, Acas says to try changing the employee's duties if possible, or finding a different role if there is one.</li>
<li><b>Evidence.</b> Acas says the employer must have evidence of the poor performance and of the steps taken to support the employee, such as records of regular, fair performance reviews and performance improvement plans showing a failure to improve.</li>
<li>The steps are on our pages on the <a href="../disciplinary-meeting-invitation-letter/">disciplinary meeting invitation</a>, the <a href="../written-warning-letter/">written warning letter</a> and <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a>.</li>
<li><b>Newer staff.</b> Staff are due to be protected from unfair dismissal after 6 months in a job, not 2 years. {NOT_YET}</li>
</ul>

{shop.writing(SITE_ID, "../", "Acas says it is a good idea to share a written record of a performance improvement plan, that employers should keep a record of conversations about performance, and that a capability dismissal needs evidence of the problem and of the support given. So the writing that matters is the letter setting out the concern and the plan, and the notes of each meeting after it.", ["Letter: concerns, with an improvement plan", "Formal meeting notes", "Letter: invitation to a formal meeting, with the right to be accompanied"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How long a plan should run.</b> Acas says only a reasonable timeline.</li>
<li><b>How often to review it.</b> No number is given.</li>
<li><b>Set wording for the plan or the letter.</b></li>
</ul>
"""
faq_pip = [
    ("What should a performance improvement plan include?",
     "Acas says a performance improvement plan should set out specific objectives for the employee, a reasonable timeline to meet them, and any further support or training they need."),
    ("Do I have to put a performance improvement plan in writing?",
     "Acas says it is a good idea to share a written record with the employee, that employers should talk the plan through so the employee understands it, and that it is important to keep a record of conversations about performance."),
    ("Should I try informal steps before a formal procedure?",
     "Yes. Acas says employers should try to understand why there is a problem and take steps to help someone improve before starting a formal disciplinary procedure."),
    ("What if the employee does not improve?",
     "Acas says the employer should make clear what will happen, for example an extension to the timeline, or a final written warning followed by dismissal if the issue continues. Any dismissal needs a fair procedure in line with the Acas Code."),
    ("What if the poor performance is linked to a disability?",
     "Acas says that if an employee has a disability, employers must make reasonable adjustments, and must do all they reasonably can to support the person before any dismissal."),
]
guide("performance-improvement-plan/",
      "Performance improvement plan: what Acas says it should set out",
      "What Acas says about a performance improvement plan: understanding the cause, support first, what the plan sets out, putting it in writing, and what happens if it does not work.",
      g_pip, faq_pip, [], "", checked=PIP_CHECKED,
      sources_html=(f'<p>Sources: Acas on <a href="{SRC["acas_perf_problems"]}" rel="noopener">problems with an employee\'s performance</a> and '
                    f'<a href="{SRC["acas_perf_dismissal"]}" rel="noopener">dismissals for capability or conduct</a>, both read on {PIP_CHECKED}. '
                    f'The change on 1 January 2027 is from <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>'))

# ----- Guide: disciplinary or dismissal appeal (holding it and the outcome letter), for small employers -----
# Facts: five pages of the Acas guide "Appealing a disciplinary or grievance outcome" (each "Last updated 14 August 2024"),
# read at about 22:22 UTC on 1 December 2026, and facts.json "fair_dismissal" (the Code, paragraphs 26 to 29, read the
# same day). The lists headed as ours are the site's own.
APL_CHECKED = "1 December 2026"
g_apl = f"""
<h1>Disciplinary or dismissal appeal: how to hold it, and the outcome letter</h1>
<p class="lead">After a warning or a dismissal, the Acas Code says the employee should be able to appeal, and that the result should be given in writing. Acas's guide on appeals adds who should hear it, what the invitation should say, and what the outcome letter should include. This page sets it out for employers in England, Scotland and Wales, with our own lists for the two letters.</p>
<dl class="facts">
<div><dt>Time to appeal</dt><dd>Acas recommends 5 working days</dd></div>
<div><dt>Who hears it</dt><dd>A manager not involved before</dd></div>
<div><dt>Bringing someone</dt><dd>A legal right at an appeal hearing</dd></div>
<div><dt>The outcome</dt><dd>In writing, with the reason</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>How the employee appeals</h2>
<ul>
<li><b>In writing, with the grounds.</b> The Code says employees should let employers know the grounds for their appeal in writing. Acas says that if the organisation's policy does not say how to appeal, the employee should raise it in writing, saying why they think the outcome was wrong or unfair and what they would like to happen next.</li>
<li><b>How long they have.</b> Acas says to appeal as soon as possible or within the time the organisation's policy sets, and recommends 5 working days from receiving the outcome as an appropriate amount of time. That is a recommendation, not a legal deadline.</li>
<li><b>Say it in your outcome letter.</b> Acas says the employer should offer the employee the right of appeal, so put who to write to, and by when, in every warning or dismissal letter.</li>
</ul>

<h2>Who should hear it</h2>
<ul>
<li>Acas says the person hearing the appeal should be a manager who was not previously involved in deciding the outcome, and should have the authority to make the final decision.</li>
<li><b>Small business?</b> Acas says that if that is not possible, the employer could bring in an external person to carry out the appeal, and should try to make the process as impartial as it can. The Code says appeals should be dealt with impartially and, wherever possible, by a manager who has not previously been involved.</li>
</ul>

<h2>Arranging the hearing</h2>
<ul>
<li><b>As soon as possible, in writing.</b> Acas says the employer should arrange the hearing as soon as possible and tell the employee in writing the date, time and place of the hearing and about their right to be accompanied. The Code says appeals should be heard without unreasonable delay and ideally at an agreed time and place.</li>
<li><b>A companion.</b> Acas says that, by law, an employee or worker can bring a companion to both disciplinary and grievance appeal hearings: someone they work with, a certified trade union representative or a trade union official. Employers can allow others but do not have to. See the <a href="../right-to-be-accompanied/">right to be accompanied</a>, including the 5 working days rule if the companion cannot come.</li>
<li><b>Disabled employees.</b> Acas says employers must make reasonable adjustments, which might mean allowing someone else to attend.</li>
<li><b>New information.</b> Acas says that if more investigation finds new or more serious information, the employer should not increase the original disciplinary outcome, unless the disciplinary policy allows it, and that the employee should be shown the report.</li>
</ul>

<h2>Deciding the appeal</h2>
<ul>
<li>Acas says an appeal is used to review whether a decision should be overturned or changed. The person hearing it looks at whether the original outcome was fair, and changes it if it is clear it was not right.</li>
<li><b>A dismissal appeal.</b> Acas says that if an appeal against dismissal is not successful, the dismissal stays in place and takes effect from the original date. If it is successful, the employee will usually be reinstated automatically.</li>
</ul>

<h2>The outcome letter</h2>
<p>Acas says the employer should tell the employee the appeal outcome as soon as possible in writing, including the reason for the decision and whether it is the final decision. The Code also says the employee should be told the result in writing as soon as possible.</p>
<p>Building on that, this is our own list for the letter. It is not official wording.</p>
<ol>
<li><b>The appeal:</b> what was appealed, the grounds given, and the date of the hearing.</li>
<li><b>Who decided,</b> and that they were not involved before.</li>
<li><b>The decision:</b> the original outcome stands, is changed, or is overturned.</li>
<li><b>The reason,</b> taking each ground in turn.</li>
<li><b>What happens now,</b> for example the new outcome, or the warning or dismissal date staying as it was.</li>
<li><b>Whether this is the final decision</b> under your procedure.</li>
</ol>

<h2>Our own list for the invitation</h2>
<ol>
<li>That you have received their appeal, and the grounds as you understand them.</li>
<li>The date, time and place, and who will hear it.</li>
<li>Their right to bring a companion, and to tell you the name as soon as possible.</li>
<li>Any new information you will rely on, with a copy.</li>
<li>Adjustments: ask them to say if they need any.</li>
</ol>

{shop.writing(SITE_ID, "../", "The Acas Code asks for the grounds of an appeal to be put in writing and for the result to be given in writing. Acas adds that the hearing date, time, place and the right to be accompanied should be in writing too. So an appeal is two letters from you, the invitation and the outcome, with a note of the hearing between them.", ["Letter: appeal meeting", "Letter: appeal outcome", "Formal meeting notes"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>A legal time limit for appealing.</b> Acas only recommends 5 working days.</li>
<li><b>How soon the hearing or the outcome must come.</b> Only "as soon as possible" and "without unreasonable delay".</li>
<li><b>A set list of appeal outcomes.</b> Acas speaks of a decision being overturned or changed.</li>
</ul>
"""
faq_apl = [
    ("How long does an employee have to appeal a disciplinary decision?",
     "There is no set legal time limit in the pages we read. Acas says to appeal as soon as possible or within the time the organisation's policy sets, and recommends 5 working days from receiving the outcome."),
    ("Who should hear a disciplinary appeal?",
     "Acas says a manager who was not previously involved in deciding the outcome and who has the authority to make the final decision. If that is not possible, it says an external person could carry out the appeal."),
    ("Can the employee bring someone to an appeal hearing?",
     "Yes. Acas says that, by law, an employee or worker can bring a companion to both disciplinary and grievance appeal hearings: a colleague, a certified trade union representative or a trade union official."),
    ("What should an appeal outcome letter include?",
     "Acas says the employer should tell the employee the appeal outcome as soon as possible in writing, including the reason for the decision and whether it is the final decision."),
    ("Can an appeal make the outcome worse?",
     "Acas says that if more investigation finds new or more serious information, the employer should not increase the original disciplinary outcome, unless the disciplinary policy allows it."),
]
guide("disciplinary-appeal/",
      "Disciplinary or dismissal appeal: the hearing and the outcome letter",
      "What Acas says about disciplinary and dismissal appeals: time to appeal, who hears it, the invitation, the companion, and what the outcome letter should include. For employers.",
      g_apl, faq_apl, [], "", checked=APL_CHECKED,
      sources_html=(f'<p>Sources: the Acas guide on appeals (<a href="{SRC["acas_appeal_what"]}" rel="noopener">what an appeal is</a>, '
                    f'<a href="{SRC["acas_appeal_how"]}" rel="noopener">how to appeal</a>, <a href="{SRC["acas_appeal_hearing"]}" rel="noopener">preparing for a hearing</a>, '
                    f'<a href="{SRC["acas_appeal_outcome"]}" rel="noopener">getting the outcome</a> and <a href="{SRC["acas_appeal_dismissal"]}" rel="noopener">appealing a dismissal</a>), '
                    f'all read again on {APL_CHECKED}, the Acas step-by-step guide on <a href="{SRC["acas_disc_outcome"]}" rel="noopener">deciding the outcome</a> and the '
                    f'<a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice on disciplinary and grievance procedures</a>. Checked on {APL_CHECKED}.</p>'))

# ----- Guide: a fixed-term contract coming to an end, for small employers -----
# Facts: GOV.UK "Fixed-term employment contracts" (renewing or ending, and employees' rights; changed 18 November 2026),
# read at about 22:31 UTC on 1 December 2026, and facts.json "fair_dismissal" (the Code does not cover non-renewal).
# The checklist headed as ours is the site's own.
FTC_CHECKED = "1 December 2026"
g_ftc = f"""
<h1>Fixed-term contract ending: notice, dismissal and the 4-year rule</h1>
<p class="lead">A fixed-term contract normally ends by itself on its end date, but GOV.UK says the end of one counts as a dismissal, and the usual rights on unfair dismissal, redundancy and written reasons can apply. This page sets out what GOV.UK says, for employers in England, Scotland and Wales, with our own checklist for the weeks before the end date.</p>
<dl class="facts">
<div><dt>Notice at the end date</dt><dd>None needed, GOV.UK says</dd></div>
<div><dt>Is it a dismissal?</dt><dd>Yes, GOV.UK says so</dd></div>
<div><dt>Ending it early</dt><dd>Only if the contract allows, with notice</dd></div>
<div><dt>4 years or more</dt><dd>Usually becomes permanent</dd></div>
</dl>
{shop.try_line(SITE_ID, "../")}

<h2>At the end date</h2>
<ul>
<li><b>It ends by itself.</b> GOV.UK says fixed-term contracts will normally end automatically when they reach the agreed end date, and the employer does not have to give any notice.</li>
<li><b>But it is a dismissal.</b> GOV.UK says not renewing a fixed-term contract is considered to be a dismissal, and the employer needs to show there is a fair reason for not renewing it, for example if they were planning to stop doing the work the contract was for.</li>
<li><b>Unfair dismissal.</b> GOV.UK's fixed-term page gives the right not to be unfairly dismissed after 2 years' service, the rule until 1 January 2027. The government says that qualifying period is due to fall to 6 months. {NOT_YET}</li>
<li><b>Redundancy pay.</b> GOV.UK says the employee may be entitled to statutory redundancy pay after 2 years' service if the reason for not renewing is redundancy. See the <a href="../redundancy-pay-calculator/">redundancy pay calculator</a>.</li>
<li><b>Written reasons.</b> GOV.UK's fixed-term page says the employee is entitled to a written statement of reasons for not renewing the contract after one year's service. Its general page on dismissal gives 2 years for written reasons, so the two GOV.UK pages differ: if asked, giving reasons is the careful choice.</li>
<li><b>The Acas Code.</b> The Code says it does not apply to the non-renewal of fixed-term contracts on their expiry. The dismissal still has to be fair.</li>
</ul>

<h2>Renewing on worse terms</h2>
<ul>
<li>GOV.UK says that if an employer offers to renew on less favourable terms and no agreement is reached, the employee may be able to claim unfair dismissal.</li>
</ul>

<h2>The 4-year rule</h2>
<ul>
<li>GOV.UK says any employee on fixed-term contracts for 4 or more years will automatically become a permanent employee, unless the employer can show there is a good business reason not to.</li>
<li>It says an employer and unions, or a staff association, may make a collective agreement that removes that automatic right.</li>
</ul>

<h2>Ending it early</h2>
<ul>
<li><b>Check the contract.</b> GOV.UK says that if the contract says nothing about being ended early, the employer may be in breach of contract.</li>
<li><b>The minimum notice.</b> GOV.UK gives one week after one month's continuous work, and one week for each year after 2 years or more. It says the contract may specify a longer notice period.</li>
<li>GOV.UK says that if an employer ends a contract without the proper notice, the employee may be able to claim breach of contract. Our <a href="../notice-period-calculator/">notice period calculator</a> shows the legal minimum.</li>
</ul>

<h2>Fair treatment while it lasts</h2>
<ul>
<li>GOV.UK says employers must not treat workers on fixed-term contracts less favourably than permanent employees doing the same or largely the same job, unless there is a good business reason.</li>
<li>It says fixed-term employees should get the same pay and conditions as permanent staff, the same or an equivalent benefits package, and information about permanent vacancies in the organisation.</li>
</ul>

<h2>Before the end date: our own checklist</h2>
<p>This is our own list, not an official one.</p>
<ol>
<li>Note every fixed-term end date, and each person's start date with any earlier contracts, so you can see the 4-year point and the length of service.</li>
<li>Decide well ahead whether you will renew, and write down the reason if you will not.</li>
<li>Tell the employee in writing what will happen, and when.</li>
<li>If the reason is redundancy, check their length of service for redundancy pay.</li>
<li>Be ready to give written reasons if asked.</li>
</ol>

{shop.writing(SITE_ID, "../", "GOV.UK says the end of a fixed-term contract is a dismissal that needs a fair reason, that written reasons can be asked for after one year's service, and that 4 years of fixed-term contracts usually makes someone permanent. So the writing that matters is a record of each contract's dates and the reason for each decision.", ["Fixed-term contracts checklist", "Staff start dates tracker in Excel: who is protected, and from when", "Letter: written reasons for dismissal"])}

<h2>What the official pages do not say</h2>
<ul>
<li><b>How the 2027 change applies to fixed-term staff.</b> The GOV.UK fixed-term pages we read do not mention it yet.</li>
<li><b>How long before the end date to tell the employee.</b> No notice is needed at the end date itself.</li>
</ul>
"""
faq_ftc = [
    ("Does a fixed-term contract need notice to end?",
     "Not at the end date. GOV.UK says fixed-term contracts normally end automatically when they reach the agreed end date, and the employer does not have to give any notice."),
    ("Is not renewing a fixed-term contract a dismissal?",
     "Yes. GOV.UK says it is considered to be a dismissal, and the employer needs to show there is a fair reason for not renewing the contract."),
    ("Does an employee on fixed-term contracts become permanent?",
     "GOV.UK says anyone on fixed-term contracts for 4 or more years will automatically become a permanent employee, unless the employer can show a good business reason, or a collective agreement removes that right."),
    ("Can I end a fixed-term contract early?",
     "GOV.UK says that if the contract says nothing about being ended early, the employer may be in breach of contract. The minimum notice is one week after one month's work, and one week per year after 2 years."),
    ("Do fixed-term staff get redundancy pay?",
     "GOV.UK says they may be entitled to statutory redundancy pay after 2 years' service if the reason for not renewing is redundancy."),
]
guide("fixed-term-contract-ending/",
      "Fixed-term contract ending: notice, dismissal and the 4-year rule",
      "What GOV.UK says when a fixed-term contract ends: no notice at the end date, but it is a dismissal; fair reasons, redundancy pay, written reasons, ending early and the 4-year rule.",
      g_ftc, faq_ftc, [], "", checked=FTC_CHECKED,
      sources_html=(f'<p>Sources: GOV.UK on fixed-term contracts (<a href="{SRC["govuk_fixed_term_ending"]}" rel="noopener">renewing or ending</a> and '
                    f'<a href="{SRC["govuk_fixed_term_rights"]}" rel="noopener">employees\' rights</a>), read on {FTC_CHECKED}, and the '
                    f'<a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice</a>. '
                    f'The change on 1 January 2027 is from <a href="{SRC["employer"]}" rel="noopener">business.gov.uk</a>, checked on {CHECKED}.</p>'))

# ---------- Guide: neonatal care leave and pay ----------
# How the calculator counts (see "neonatal" in facts.json):
#  - Full days in care are the days after the day care started and before the day it ended. The government's
#    technical guide says the first of the 7 days is the first full day after admission, and that a baby discharged
#    before midnight at the end of the 7th day builds up nothing. Its example: admitted Sunday 20 April 2025,
#    the 7 full days are completed at midnight on Sunday 27 April, first day of leave Monday 28 April.
#  - One week for every 7 full days in a row, 12 at most. Parts of a week do not count (10 days is 1 week).
#  - Care must start within 28 days, counting the day after the birth as day 1.
#  - The 68 weeks begin with the date of birth (regulation 10), so the last day is 475 days after the birth.
#  - Tier 1 ends with the 7th day after the day care stops (regulation 3).
#  - It handles one stretch of care, and gives the 26-week rule in words only.
NC = facts["neonatal"]
NC_CHECKED = "1 December 2026"
NC_RATE = f'£{NC["standard_weekly_rate_gbp"]:,.2f}'
NC_LEL = f'£{NC["lowest_average_weekly_pay_gbp"]}'
NC_MAX = NC["most_weeks"]
NC_TOP = f'£{NC["standard_weekly_rate_gbp"] * NC_MAX:,.2f}'
NC_NOT = "\n".join(f"<li>{e(x)}</li>" for x in NC["official_pages_do_not_say"])
NC_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in NC["where_the_pages_differ"])

NEONATAL_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var RATE=__RATE__,PCT=__PCT__,LEL=__LEL__,MAXW=__MAXW__,FROM=parseDay('__FROM__');
function r2(n){return Math.round((n+1e-9)*100)/100;}
function gbp(n){return '£'+r2(n).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function wk(n){return n+(n===1?' week':' weeks');}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('nout').innerHTML=h+'</div>';$('nout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function hint(){
  var m=$('nfreq').value==='month';
  $('npayhint').textContent=m?'Your usual monthly pay before tax. Leave it empty to see the leave only.':'Your usual weekly pay before tax. Leave it empty to see the leave only.';
  $('npay').placeholder=m?'e.g. 2000':'e.g. 450';
}
$('nfreq').addEventListener('change',hint);hint();
$('ngo').addEventListener('click',function(){
  var born=parseDay($('nborn').value),inn=parseDay($('nin').value),out=parseDay($('nend').value);
  var month=$('nfreq').value==='month',payTxt=$('npay').value,pay=parseFloat(payTxt),today=todayDay();
  if(!born){box('warn','Please enter the day the baby was born.');return;}
  if(!inn){box('warn','Please enter the day the neonatal care started.');return;}
  if($('nend').value&&!out){box('warn','Please check the day the care ended, or leave it empty if the baby is still in care.');return;}
  if(payTxt!==''&&(isNaN(pay)||pay<0)){box('warn','Please check the pay, or leave it empty to see the leave only.');return;}
  if(born>today||inn>today||(out&&out>today)){box('warn','One of the dates is in the future',['This page works from what has already happened. Weeks build up only after each 7 full days in care has passed.']);return;}
  if(inn<born){box('warn','The care cannot start before the baby was born. Please check the dates.');return;}
  if(out&&out<inn){box('warn','The care cannot end before it started. Please check the dates.');return;}
  if(born<FROM){box('warn','Neonatal Care Leave and Pay is for babies born on or after 6 April 2025',['GOV.UK says the baby must be born on or after 6 April 2025.','Other kinds of leave may still apply, such as maternity, paternity or shared parental leave. '+ADV]);return;}
  var gap=Math.round((inn-born)/86400000);
  if(gap>28){box('warn','It looks like the care started more than 28 days after the birth',['The baby went into care '+gap+' days after the day of the birth, by our count.','The official pages say the baby must go into neonatal care within 28 days of birth. The government\\'s technical guide for employers counts the day after the birth as day 1.','If the baby was also in care earlier, enter the day that earlier care started.',ADV]);return;}
  var stillIn=!out,end=out||today;
  var full=Math.max(0,Math.round((end-inn)/86400000)-1);
  var weeks=Math.min(MAXW,Math.floor(full/7));
  var firstLeave=addDays(inn,8),lastDay=addDays(born,475),tierEnd=out?addDays(out,7):null;
  var items=[];
  items.push('<b>Full days in care, by our count: '+full+'.</b> The day the care started is not counted, and '+(stillIn?'today is not counted because it is not over yet.':'the day it ended is not counted.')+' That is how the government\\'s technical guide for employers counts.');
  if(weeks===0){
    var need=7-full;
    if(stillIn){
      items.push('<b>No week has built up yet.</b> One week builds up after 7 full days in care in a row. If the baby stays in care, the 7 full days are completed at the end of '+nice(addDays(inn,7))+', and leave could start on '+nice(firstLeave)+'.');
      items.push('<b>For the first 7 days</b> this leave cannot be used. Acas says parents may be able to take time off for dependants, which is unpaid by law, and that some employers pay it as special leave. Maternity, paternity or adoption leave may also apply.');
      box('warn','Not 7 full days in care yet: '+need+' more to go',items);return;
    }
    items.push('<b>No week built up.</b> The official pages say the baby must spend 7 full days in a row in neonatal care. The government\\'s technical guide for employers says that if the baby is discharged before midnight at the end of the 7th day, no leave builds up.');
    items.push('<b>If the care carried on after leaving hospital,</b> it can still count. GOV.UK says neonatal care includes medical care after leaving hospital under a consultant, with ongoing visits or checks arranged by the hospital. If that applies, enter the day that care ended.');
    items.push('<b>If the baby went back into care,</b> that stretch is counted by itself, and must have started within 28 days of the birth.');
    box('warn','It looks like no Neonatal Care Leave has built up',items);return;
  }
  items.push('<b>Leave built up: '+wk(weeks)+'.</b> One week for every 7 full days in a row, and parts of a week do not count.'+(weeks===MAXW?' 12 weeks is the most anyone can get.':''));
  if(stillIn&&weeks<MAXW)items.push('<b>The baby is still in care, so more can build up:</b> one more week after each further 7 full days, up to 12 weeks. The next week builds up at the end of '+nice(addDays(inn,(Math.floor(full/7)+1)*7))+'.');
  var awe=null,week=null;
  if(payTxt!==''&&pay>0){
    awe=month?pay*12/52:pay;
    if(month)items.push('<b>Your pay as a weekly figure: '+gbp(awe)+'.</b> That is '+gbp(pay)+' a month × 12 ÷ 52, the way HMRC tells employers to do it for maternity pay. The neonatal pages we read do not give the sum, so treat it as a guide.');
    if(awe<LEL){
      items.push('<b>Pay: it looks like you may not get Statutory Neonatal Care Pay.</b> GOV.UK says you must earn on average '+gbp(LEL)+' a week or more before tax. Yours is '+gbp(awe)+'. You can still take the leave if you are an employee. It is unpaid by law, so check your contract.');
    }else{
      var ninety=awe*PCT/100,flat=r2(ninety)>=RATE;week=flat?RATE:ninety;
      if(flat)items.push('<b>Pay each week: '+gbp(RATE)+'.</b> 90% of your average weekly pay is '+gbp(ninety)+', which is more than '+gbp(RATE)+', and the law pays whichever is lower.');
      else items.push('<b>Pay each week: '+gbp(ninety)+'.</b> That is 90% of your average weekly pay of '+gbp(awe)+'. It is lower than '+gbp(RATE)+', and the law pays whichever is lower.');
      items.push('<b>'+wk(weeks)+' of pay is '+gbp(week*weeks)+' before tax,</b> if you meet the conditions for the pay below. Tax and National Insurance are taken off.');
      items.push('<b>'+gbp(RATE)+' is the figure for 6 April 2026 to 5 April 2027.</b> Weeks paid before or after those dates use that year\\'s figure, which is a little different.');
    }
    items.push('<b>For the pay you also need 26 weeks in the job,</b> counted up to the end of the "qualifying week". If you get maternity or paternity pay for this baby, that is the 15th week before the baby was due. If you get adoption pay, it is the week you were told you had been matched. Otherwise it is the week before the baby went into neonatal care. The leave needs no time in the job at all.');
  }else{
    items.push('<b>Pay:</b> enter your pay above to see the weekly figure. It is '+gbp(RATE)+' a week, or 90% of your average weekly pay if that is lower, for those who qualify.');
  }
  items.push('<b>The earliest the leave could start was '+nice(firstLeave)+',</b> the day after the first 7 full days.');
  if(tierEnd){
    if(today<=tierEnd)items.push('<b>Until '+nice(tierEnd)+' you are in "tier 1":</b> you can take the leave in separate blocks of at least a week, and tell your employer on the day. After that it must be one single block, with 15 days\\' notice for 1 week or 28 days\\' notice for 2 or more weeks, in writing.');
    else items.push('<b>"Tier 1" ended on '+nice(tierEnd)+',</b> 7 days after the care ended. Any leave not yet taken must now be one single block. Tell your employer in writing: 15 days before for 1 week, 28 days before for 2 or more weeks.');
  }else{
    items.push('<b>While the baby is in care, and for 7 days after, you are in "tier 1":</b> you can take the leave in separate blocks of at least a week, and tell your employer on the day, by phone or text if need be.');
  }
  if(today>lastDay)items.push('<b>The 68 weeks ended on '+nice(lastDay)+', by our count.</b> GOV.UK says you must take the leave within 68 weeks of the baby\\'s birth date. '+ADV);
  else items.push('<b>Take all of it by '+nice(lastDay)+', by our count.</b> GOV.UK says you must take the leave within 68 weeks of the baby\\'s birth date. Do not leave it to the last week.');
  items.push('<b>On maternity or adoption leave?</b> GOV.UK says the Neonatal Care Leave is then taken after that leave ends, so it is added on and not lost.');
  items.push('<b>This is for one stretch of care.</b> If the baby was in care more than once, each stretch needs 7 full days in a row by itself, and the most is 12 weeks in total.');
  items.push('<b>Your employer decides, not this page.</b> If you disagree about the pay, GOV.UK says to talk to your employer first, then contact HMRC\\'s Statutory Payments Dispute Team within 6 months of the decision.');
  var big='Neonatal Care Leave built up: '+wk(weeks)+(stillIn&&weeks<MAXW?' so far':'');
  if(week!==null)big+='<br><span style="font-size:17px;font-weight:600">'+gbp(week)+' a week, '+gbp(week*weeks)+' in all, before tax</span>';
  box('',big,items);
});
var ADV='For advice, see <a href="__ACAS__" rel="noopener">Acas</a>.';
})();
"""
NEONATAL_JS = (NEONATAL_JS.replace("__RATE__", str(NC["standard_weekly_rate_gbp"]))
               .replace("__PCT__", str(NC["percent_of_average_weekly_earnings"]))
               .replace("__LEL__", str(NC["lowest_average_weekly_pay_gbp"]))
               .replace("__MAXW__", str(NC_MAX))
               .replace("__FROM__", NC["babies_born_on_or_after"])
               .replace("__ACAS__", SRC["acas_ncl"]))

g_nc = f"""
<h1>Neonatal care leave and pay calculator: how many weeks can I take?</h1>
<p class="lead">If your baby spends 7 full days or more in neonatal care, you can get extra leave from work: up to 12 weeks, on top of maternity or paternity leave. Enter the dates to see how many weeks have built up, how much the pay is and the last day to take it. Free, in plain English, for parents and small employers in England, Scotland and Wales.</p>
<dl class="facts">
<div><dt>Leave</dt><dd>1 week for every 7 full days in care, up to {NC_MAX} weeks</dd></div>
<div><dt>Pay each week</dt><dd>{NC_RATE}, or 90% of your average weekly pay if that is lower</dd></div>
<div><dt>Time in the job</dt><dd>None for the leave. 26 weeks for the pay</dd></div>
<div><dt>Take it within</dt><dd>68 weeks of the birth</dd></div>
</dl>

<div class="card" id="neonatal-tool">
<h2 style="margin-top:0">Work out the leave and pay</h2>
<label for="nborn">The day the baby was born</label>
<input type="date" id="nborn">
<label for="nin">The day the neonatal care started<span class="hint">The day the baby was admitted.</span></label>
<input type="date" id="nin">
<label for="nend">The day the care ended (leave empty if the baby is still in care)<span class="hint">If care carried on at home under a consultant, with visits or checks arranged by the hospital, use the day that ended.</span></label>
<input type="date" id="nend">
<label for="nfreq">How are you paid?</label>
<select id="nfreq">
<option value="week">Every week</option>
<option value="month">Every month</option>
</select>
<label for="npay">Average pay before tax, in pounds (you can leave this empty)<span class="hint" id="npayhint">Your usual weekly pay before tax. Leave it empty to see the leave only.</span></label>
<input type="number" id="npay" min="0" step="0.01" inputmode="decimal" placeholder="e.g. 450">
<button id="ngo" type="button">Show the leave and pay</button>
<div id="nout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>What it is</h2>
<ul>
<li>Neonatal Care Leave and Pay began for babies <b>born on or after 6 April 2025</b>.</li>
<li>GOV.UK says: "You can get one week's leave for every 7 full and continuous days your baby is in neonatal care, for up to 12 weeks."</li>
<li>It is <b>on top of</b> other leave. Acas says it is in addition to maternity, paternity, adoption and shared parental leave.</li>
<li>Acas says each eligible parent gets a separate amount of leave, including parents who work for the same employer.</li>
<li>The leave is a right <b>from the first day in a job</b>. The pay has extra conditions.</li>
</ul>

<h2>What counts as neonatal care</h2>
<p>GOV.UK says neonatal care starts in the first 28 days after birth and covers:</p>
<ul>
<li>care in hospital</li>
<li>medical care after leaving hospital, under a consultant, with ongoing visits or checks arranged by the hospital</li>
<li>palliative or end of life care</li>
</ul>
<ul>
<li>Acas says it does not have to take place in a neonatal unit.</li>
<li>The government's technical guide for employers says the care must take place in Great Britain.</li>
</ul>

<h2>How the days and weeks are counted</h2>
<ul>
<li>The baby must go into neonatal care <b>within 28 days of birth</b>. The government's technical guide for employers says day 1 of the 28 is the first full day after the baby was born.</li>
<li>The baby must then spend <b>7 full days in a row</b> in care. The same guide says the first of the 7 days is "the first full day after the baby is admitted", counted from midnight following the admission.</li>
<li><b>Its example:</b> a baby admitted on Sunday 20 April 2025 completes 7 full days at midnight on Sunday 27 April. The first day of leave is Monday 28 April.</li>
<li>If the baby is discharged before midnight at the end of the 7th day, no leave builds up.</li>
<li><b>Parts of a week do not count.</b> The technical guide says 10 days in care is still one week of leave and pay. Acas says 17 days gives 2 weeks.</li>
<li>Weeks build up after they have happened. The technical guide says employers "can only pay for an entitlement already accrued and not in anticipation".</li>
<li><b>The first 7 days are not covered.</b> Acas says parents may be able to take time off for dependants for those days, which is unpaid by law, and that an employer may choose to pay it as special leave.</li>
<li><b>Back in care a second time?</b> In the technical guide's examples a second stay of 4 days added nothing, because it was less than 7 full days in a row, and a second stay that began more than 28 days after the birth added nothing either.</li>
</ul>

<h2>Who can get the leave</h2>
<p>GOV.UK says you can get it if the baby was born on or after 6 April 2025, spends 7 days or more in a row in neonatal care, and you:</p>
<ul>
<li>are the baby's parent, or the partner of the baby's mother, with caring responsibility</li>
<li>are taking the leave to care for the baby</li>
<li>are classed as an employee. There is <b>no minimum length of service</b></li>
<li>are employed in England, Scotland or Wales</li>
<li>give notice</li>
</ul>
<ul>
<li><b>Adoption:</b> GOV.UK says you are eligible if the baby has been placed with you, or for an overseas adoption you have the "official notification" that you are allowed to adopt.</li>
<li><b>Surrogacy:</b> you are eligible if you are the intended parent responsible for the baby's care and will have a parental order within 6 months of the birth.</li>
<li>Acas says the leave is for employees. Anyone with the legal status of "worker" is not eligible for the leave, though Acas says some workers may be eligible for the pay.</li>
<li>Just started a job? Our guide to <a href="../first-six-months-in-a-job/">your rights in the first 6 months of a job</a> covers what else you have from day one.</li>
</ul>

<h2>How much the pay is, and who gets it</h2>
<ul>
<li>GOV.UK says: "You'll get either {NC_RATE} a week or 90% of your average weekly earnings (whichever is lower)."</li>
<li>It is paid like your wages, with tax and National Insurance taken off.</li>
<li>Acas says the pay is for up to 12 weeks and cannot be for less than a full week. At {NC_RATE} a week, 12 weeks is {NC_TOP} before tax.</li>
<li><b>An example:</b> average weekly pay of £400. 90% is £360, which is more than {NC_RATE}, so each week is {NC_RATE}.</li>
<li><b>An example on lower pay:</b> average weekly pay of £200. 90% is £180, which is lower than {NC_RATE}, so each week is £180.</li>
</ul>
<p>To get the pay, GOV.UK says you must also:</p>
<ul>
<li>earn on average <b>{NC_LEL} a week or more</b> before tax, over an 8-week period</li>
<li>have at least <b>26 weeks</b> of continuous employment up to the end of the "qualifying week"</li>
<li>still be employed up to the week before you want the pay to start</li>
</ul>
<p>The qualifying week depends on your other pay for this baby:</p>
<ul>
<li>if you get Maternity Pay or Paternity Pay, it is the 15th week before the baby is due. Our <a href="../maternity-pay-calculator/">maternity pay calculator</a> and <a href="../paternity-pay-calculator/">paternity pay calculator</a> show that week for your due date</li>
<li>if you get Statutory Adoption Pay, it is the week you were told you had been matched with the baby</li>
<li>otherwise, it is the week immediately before the baby enters neonatal care</li>
</ul>
<ul>
<li>{NC_RATE} and {NC_LEL} are the figures for 2026 to 2027. They usually change each April.</li>
<li>Acas says an employer can choose to pay more, which is called "enhanced" or "contractual" pay.</li>
</ul>

<h2>When you can take it: tier 1 and tier 2</h2>
<ul>
<li>GOV.UK says: "You must take the leave within 68 weeks (just under 16 months) of your baby's birth date."</li>
<li><b>Tier 1</b> is while the baby is in neonatal care, and up to a week after. You can take the leave in separate blocks of at least one week at a time.</li>
<li><b>Tier 2</b> is more than a week after the baby leaves neonatal care. The leave must be taken as one single continuous block.</li>
<li><b>On maternity or adoption leave?</b> GOV.UK says the Neonatal Care Leave is taken after that leave ends. Its example: a 56-day stay, which is 8 weeks, is added to the end of 39 weeks of maternity leave rather than being lost.</li>
<li>GOV.UK says you can take it before Paternity Leave or Shared Parental Leave, or between blocks of Shared Parental Leave booked before the baby went into care.</li>
<li>Acas says two kinds of leave cannot be taken at the same time.</li>
</ul>

<h2>Telling your employer</h2>
<ul>
<li><b>In tier 1:</b> GOV.UK says to tell your employer on the day you want the leave to start, ideally before your usual start time, or as soon as you can after. A phone call, voicemail or text is allowed. For more weeks, tell them again by the end of the week before.</li>
<li>Tell them the day the baby leaves neonatal care as soon as possible.</li>
<li><b>In tier 2:</b> for one week of leave and pay, tell your employer 15 days before you want it to start. For 2 or more weeks, 28 days before. It must be in writing.</li>
<li><b>For the pay in tier 1,</b> GOV.UK says you can give notice up to 28 days after your leave starts. It must be in writing.</li>
<li><b>What to say:</b> your full name, the baby's date of birth (and the date placed with you if adopted), the dates the neonatal care started and ended, when you want the leave to begin and how many weeks you want.</li>
<li>You also confirm that you will care for the baby during that time, and, the first time you claim, that you are the baby's parent or the mother's partner with caring responsibilities.</li>
<li>GOV.UK has a declaration form, <b>NEO3</b>, that you can fill in online. An email, a letter or your employer's own form will also do.</li>
<li><b>Cancelling:</b> leave or pay due to start during the care or the first week after cannot be cancelled. Later leave can be cancelled in writing: at least 15 days before for one week, at least 28 days before for 2 or more weeks.</li>
</ul>

<h2>Twins and more than one baby</h2>
<ul>
<li>GOV.UK says that if your babies are in neonatal care at the same time, you can claim for only one of them, up to 12 weeks.</li>
<li>If they are in care at separate times, you can claim for each, up to 12 weeks in total.</li>
</ul>

<h2>Your rights while you are on leave</h2>
<ul>
<li>GOV.UK says your employment rights are protected during Neonatal Care Leave. That includes your right to pay rises, to build up holiday and to return to work. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows the legal minimum holiday.</li>
<li>Acas says employees cannot be dismissed because they planned to take, or are taking, neonatal care leave, and must not be caused "detriment" for it.</li>
<li>Acas says a job cannot be chosen for redundancy because the person took or plans to take the leave. After 6 weeks of the leave in a row, extra protection in a redundancy lasts for 18 months from the birth.</li>
<li>If you have been dismissed, time limits apply. See our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li>GOV.UK says an employee can take up to 12 weeks' Neonatal Care Leave from the first day of their employment. The 26 weeks and the {NC_LEL} a week apply to the pay only.</li>
<li>The employee should give notice for pay and leave at the same time. You can agree to waive the notice for leave.</li>
<li><b>Refusing pay:</b> if you think an employee is not eligible, you must tell them within 28 days of getting their notice for pay. You can write to them or use HMRC's <b>form NEO1</b>.</li>
<li><b>Records:</b> keep them for 3 years from the end of the tax year they relate to: the weeks paid, the payments and their dates, any weeks claimed but not paid and why, the employee's written declaration, and the dates the care began and ended. HMRC's form NEO2 can be used.</li>
<li><b>Getting the money back:</b> GOV.UK says you can reclaim payments and can apply for an advance if you cannot afford them. The government's technical guide of August 2025 says larger employers can recover 92% and small businesses 108.5%. See "Where the official pages differ" below.</li>
<li>You pay for weeks that have already built up, not ahead of time.</li>
<li>Thinking about the changes to dismissal rules? See <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Northern Ireland</h2>
<ul>
<li>GOV.UK says you must be employed in England, Scotland or Wales. The government's technical guide for employers says the entitlement is only available to employees there.</li>
<li>We have not read a Northern Ireland page on this, so this page does not cover it.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{NC_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{NC_NOT}
</ul>
"""
faq_nc = [
    ("How much neonatal care leave can I take?",
     "GOV.UK says you can get one week's leave for every 7 full and continuous days your baby is in neonatal care, for up to 12 weeks. It is on top of maternity, paternity, adoption and shared parental leave."),
    ("How much is statutory neonatal care pay in 2026 and 2027?",
     f"GOV.UK says you get either {NC_RATE} a week or 90% of your average weekly earnings, whichever is lower. Acas says it is paid for up to 12 weeks. The figure usually changes each April."),
    ("Do I need to have worked for 26 weeks to take neonatal care leave?",
     f"Not for the leave. GOV.UK says there is no minimum length of service for Neonatal Care Leave. For the pay you need at least 26 weeks' continuous employment up to the end of the qualifying week, and average earnings of {NC_LEL} a week or more before tax."),
    ("How are the 7 days in neonatal care counted?",
     "The government's technical guide for employers says the first of the 7 days is the first full day after the baby is admitted, counted from midnight following the admission. In its example a baby admitted on Sunday 20 April 2025 completes 7 full days at midnight on Sunday 27 April."),
    ("When do I have to take neonatal care leave by?",
     "GOV.UK says you must take the leave within 68 weeks, which is just under 16 months, of your baby's birth date."),
    ("Can I take neonatal care leave while on maternity leave?",
     "GOV.UK says that if you are on Statutory Maternity Leave or Statutory Adoption Leave when the baby goes into neonatal care, the Neonatal Care Leave is taken after that leave ends. Acas says two kinds of leave cannot be taken at the same time."),
    ("How much notice do I need to give for neonatal care leave?",
     "While the baby is in care or in the first week after, GOV.UK says to tell your employer on the day you want the leave to start, and a phone call or text is allowed. Later than that, give 15 days' notice in writing for one week, or 28 days' notice for 2 or more weeks."),
    ("Does it apply to babies born before April 2025?",
     "No. GOV.UK says the baby must be born on or after 6 April 2025."),
]
NC_SOURCES = (
    f'<p>Sources: the GOV.UK guide for parents (<a href="{SRC["govuk_ncl"]}" rel="noopener">overview</a>, '
    f'<a href="{SRC["govuk_ncl_get"]}" rel="noopener">what you can get</a>, <a href="{SRC["govuk_ncl_eligible"]}" rel="noopener">who is eligible</a>, '
    f'<a href="{SRC["govuk_ncl_claim"]}" rel="noopener">how to claim</a>, <a href="{SRC["govuk_ncl_cancel"]}" rel="noopener">cancelling</a>), '
    f'the GOV.UK guide for employers (<a href="{SRC["govuk_employers_ncl"]}" rel="noopener">overview</a>, '
    f'<a href="{SRC["govuk_employers_ncl_eligibility"]}" rel="noopener">eligibility</a>, <a href="{SRC["govuk_employers_ncl_notice"]}" rel="noopener">notice</a>, '
    f'<a href="{SRC["govuk_employers_ncl_records"]}" rel="noopener">records</a>, <a href="{SRC["govuk_employers_ncl_help"]}" rel="noopener">help with statutory pay</a>), '
    f'the government\'s <a href="{SRC["govuk_ncl_technical"]}" rel="noopener">technical guide for employers</a> (August 2025, its first half), '
    f'the <a href="{SRC["sncp_regs"]}" rel="noopener">Statutory Neonatal Care Pay (General) Regulations 2025</a> (its first part), and Acas '
    f'(<a href="{SRC["acas_ncl"]}" rel="noopener">what the law says</a>, <a href="{SRC["acas_ncl_eligibility"]}" rel="noopener">eligibility</a>, '
    f'<a href="{SRC["acas_ncl_telling"]}" rel="noopener">telling an employer</a>, <a href="{SRC["acas_ncl_managing"]}" rel="noopener">managing leave</a>, '
    f'<a href="{SRC["acas_ncl_pay"]}" rel="noopener">pay</a>, <a href="{SRC["acas_ncl_rights"]}" rel="noopener">rights during and after leave</a>). '
    f'Checked on {NC_CHECKED}.</p>')
guide("neonatal-care-leave-pay-calculator/",
      "Neonatal care leave and pay calculator UK: weeks and pay",
      f"Free UK neonatal care leave and pay calculator. Enter the dates your baby was in neonatal care to see the weeks of leave built up (up to 12), the pay ({NC_RATE} a week or 90% of pay) and the last day to take it.",
      g_nc, faq_nc, [], NEONATAL_JS, checked=NC_CHECKED, sources_html=NC_SOURCES)

# ---------- Guide: bereaved partner's paternity leave ----------
# How the tool counts (see "bereaved_partner" in facts.json):
#  - The death must be on or after 6 April 2026, and before the child's first birthday (or the first
#    anniversary of the placement).
#  - The leave can start the day after the death.
#  - The most shown is 52 weeks (364 days) from the first day of leave.
#  - The last day shown is the first birthday or anniversary (GOV.UK's guide for employees). The employer guide
#    and Acas say "within 52 weeks", which can be a day or two earlier: the result says so every time.
#  - If the death was less than 14 days before that day, the leave is up to 2 weeks and ends within 14 days of
#    the death: the tool shows the 14th day after the death.
#  - "The first 8 weeks after the death" is counted as 56 days from the day after the death. The official pages
#    do not say how it is counted to the day, and the result says "by our count".
BP = facts["bereaved_partner"]
BP_CHECKED = "1 December 2026"
BP_NOT = "\n".join(f"<li>{e(x)}</li>" for x in BP["official_pages_do_not_say"])
BP_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in BP["where_the_pages_differ"])
BEREAVED_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var FROM=parseDay('__FROM__'),SHORT=__SHORT__,INF=__INF__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('bout').innerHTML=h+'</div>';$('bout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
$('bgo').addEventListener('click',function(){
  var born=parseDay($('bborn').value),died=parseDay($('bdied').value),adopt=$('bkind').value==='adopt';
  var day1=adopt?'the first anniversary of the placement':'the child\\'s first birthday';
  if(!born||!died){box('warn','Enter both dates',['The tool needs the day '+(adopt?'the child was placed with you':'the child was born')+' and the day your partner died.']);return;}
  if(died<born){box('warn','Check the dates',['The day of the death is before the day '+(adopt?'of the placement':'of the birth')+'. If that is right, this tool cannot work it out. '+ADV]);return;}
  if(died<FROM){box('bad','This leave does not cover deaths before 6 April 2026',['GOV.UK says the mother, main adopter or main intended parent must have died on or after 6 April 2026.','Other leave may apply. See the guides linked further down this page. '+ADV]);return;}
  var first=addMonths(born,12);
  if(died>=first){box('bad','This leave is for the child\\'s first year',['GOV.UK says the child must be less than a year old, or have been in your care for less than a year. By our count '+day1+' was '+nice(first)+', which is on or before the day of the death.','Other leave may apply. '+ADV]);return;}
  var start=addDays(died,1),gap=Math.round((first-died)/86400000),items=[],last,big;
  if(gap<SHORT){
    last=addDays(died,SHORT);
    big='Up to 2 weeks of leave';
    items.push('<b>The death was less than 14 days before '+day1+'.</b> GOV.UK says you can then take up to 2 weeks of leave, and the leave must end within 14 days of the death.');
    items.push('<b>Earliest start: '+nice(start)+',</b> the day after the death.');
    items.push('<b>Last day, by our count: '+nice(last)+',</b> the 14th day after the death.');
  }else{
    last=first;
    var days=Math.round((last-start)/86400000)+1,w=Math.floor(days/7),r=days%7,capped=days>364;
    if(capped){last=addDays(start,363);w=52;r=0;}
    big='Up to '+w+(w===1?' week':' weeks')+(r?' and '+r+(r===1?' day':' days'):'')+' of leave, by our count';
    items.push('<b>Earliest start: '+nice(start)+',</b> the day after the death.');
    if(capped)items.push('<b>Last day: '+nice(last)+',</b> the end of 52 weeks from the first day. 52 weeks is the most the law gives.');
    else items.push('<b>Last day: '+nice(last)+',</b> '+day1+'. GOV.UK\\'s guide for employees says the leave must finish by the end of that day.');
    items.push('<b>Plan for a day or two less if you need every day.</b> GOV.UK\\'s guide for employers and Acas say "within 52 weeks" of the '+(adopt?'placement':'birth')+', and 52 weeks is 364 days. Agree the last day with your employer in writing.');
    items.push('<b>You choose how much to take,</b> up to that day. It has to be one single block.');
  }
  var inf=addDays(died,INF*7),today=parseDay(todayStr());
  if(today<=inf)items.push('<b>Until '+nice(inf)+', by our count, you are in the first 8 weeks after the death.</b> To start leave in that time you only have to tell your employer before you are due to start work on the first day of leave. A phone call, a text or telling them in person is enough.');
  else items.push('<b>The first 8 weeks after the death ended on '+nice(inf)+', by our count.</b> To start leave now, tell your employer in writing at least a week before the first day.');
  items.push('<b>The leave is unpaid by law.</b> Your employer can choose to pay. Check your contract and any staff handbook.');
  items.push('<b>You must be an employee</b> in England, Scotland or Wales, with the main caring responsibility for the child. It does not matter how long you have been in the job.');
  box('',big,items);
});
function todayStr(){var t=new Date();return t.getFullYear()+'-'+('0'+(t.getMonth()+1)).slice(-2)+'-'+('0'+t.getDate()).slice(-2);}
var ADV='For advice, call the <a href="__ACAS__" rel="noopener">Acas</a> helpline.';
$('bkind').addEventListener('change',function(){$('bbornlabel').textContent=$('bkind').value==='adopt'?'The day the child was placed with you':'The day the child was born';});
})();
"""
BEREAVED_JS = (BEREAVED_JS.replace("__FROM__", BP["deaths_on_or_after"]).replace("__SHORT__", str(BP["short_window_days"]))
               .replace("__INF__", str(BP["informal_notice_weeks"])).replace("__ACAS__", SRC["acas_bppl"]))
g_bp = f"""
<h1>Bereaved partner's paternity leave: time off if your child's other parent dies</h1>
<p class="lead">If your child's mother, or the main adopter, dies in the child's first year, the law in England, Scotland and Wales gives the father or partner up to 52 weeks of leave from work to care for the child. It began for deaths on or after 6 April 2026. This page sets out who can take it, how to tell an employer and what an employer has to do, in plain English.</p>
<dl class="facts">
<div><dt>How long</dt><dd>Up to {BP["most_weeks"]} weeks, in one block</dd></div>
<div><dt>Pay</dt><dd>Unpaid by law. An employer can choose to pay</dd></div>
<div><dt>Time in the job</dt><dd>None needed. It is a right from day one</dd></div>
<div><dt>Take it by</dt><dd>The child's first birthday</dd></div>
</dl>

<div class="card" id="bereaved-tool">
<h2 style="margin-top:0">Work out the dates</h2>
<label for="bkind">Is this a birth or an adoption?</label>
<select id="bkind">
<option value="birth">A birth (including a baby born through a surrogate)</option>
<option value="adopt">An adoption</option>
</select>
<label for="bborn" id="bbornlabel">The day the child was born</label>
<input type="date" id="bborn">
<label for="bdied">The day your partner died</label>
<input type="date" id="bdied">
<button id="bgo" type="button">Show the dates</button>
<div id="bout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>What it is</h2>
<ul>
<li>GOV.UK says: "You may be able to get unpaid time off work to look after your child if the mother, main adopter or main intended parent of your child dies."</li>
<li>It applies when the death was <b>on or after 6 April 2026</b>.</li>
<li>Acas says the law is the Bereaved Partner's Paternity Leave Regulations 2026.</li>
<li>It is separate from the 1 or 2 weeks of ordinary paternity leave. See our <a href="../paternity-pay-calculator/">paternity pay calculator</a> for that.</li>
</ul>

<h2>Who can take it</h2>
<p>GOV.UK says you must be one of these:</p>
<ul>
<li>the child's father</li>
<li>the husband, wife, civil partner or partner of the mother</li>
<li>the husband, wife, civil partner or partner of the main adopter or intended parent</li>
</ul>
<p>And all of these must be true:</p>
<ul>
<li>the child is <b>less than a year old</b>, or was placed with you for adoption less than a year ago</li>
<li>you have the <b>main caring responsibility</b> for the child</li>
<li>you are taking the time off <b>to care for the child</b></li>
<li>you are an <b>employee</b>, employed in England, Scotland or Wales</li>
</ul>
<ul>
<li><b>No minimum time in the job.</b> GOV.UK says it does not matter how long you have been with your employer, how many hours you work or how much you are paid. Acas calls it a "day one right".</li>
<li><b>Same-sex partners are included.</b></li>
<li><b>Separated?</b> Acas says someone who separated from their partner can still take this leave.</li>
<li><b>Not everyone who works is an employee.</b> Acas says agency workers, casual workers and people on zero-hours contracts are not likely to be employees.</li>
<li><b>Surrogacy:</b> GOV.UK says you must apply, or intend to apply, for a parental order within 6 months of the child's birth.</li>
</ul>

<h2>How much leave, and when</h2>
<ul>
<li><b>It can start the day after the death.</b></li>
<li><b>Up to 52 weeks.</b> GOV.UK says it must finish by the end of the child's first birthday, or the first anniversary of the adoption placement. For a child adopted from overseas, it is the anniversary of the child's arrival in England, Scotland or Wales.</li>
<li>So how much you can take depends on how old the child was when the death happened. GOV.UK's own example is a father who can take 49 weeks, finishing on the child's first birthday.</li>
<li><b>You choose how much to take,</b> but it must be <b>one continuous block</b>.</li>
<li><b>If the death was less than 14 days before the first birthday</b> or anniversary, you can take up to 2 weeks. That leave must end within 14 days of the death.</li>
</ul>

<h2>Pay</h2>
<ul>
<li><b>There is no statutory pay for this leave.</b> GOV.UK's guide for employers says it "does not include statutory pay".</li>
<li>An employer can choose to pay for some or all of it. GOV.UK tells employers that such pay cannot be reclaimed from the government.</li>
<li>Acas says an employee might need to pay some money back if they do not return to work, depending on their contract. Read yours before you agree to anything.</li>
<li>GOV.UK points to other help: a benefits calculator for Universal Credit and Child Benefit, and it says you might be eligible for Bereavement Support Payment.</li>
</ul>

<h2>Telling your employer</h2>
<p>The rules are lighter in the first 8 weeks after the death.</p>
<h3>Leave that starts in the first 8 weeks</h3>
<ul>
<li>Tell your employer <b>before you are due to start work on the first day of leave</b>.</li>
<li>You can do it by phone, in person or in writing, such as an email or a text.</li>
<li>Say the date of the death, the day your leave starts, and the child's date of birth (or the date of the placement or arrival).</li>
<li>You do not have to give a return date until the end of the first 8 weeks.</li>
<li>To come back within those 8 weeks, give a week's notice in writing.</li>
<li>To stay off for longer than 8 weeks, tell your employer in writing by the end of the 8 weeks how much leave you are taking, and confirm that it is to care for your child and that you meet the conditions.</li>
<li>Acas says the notice has to come from the employee, though an employer could let someone else tell them about the death. It says that if you tell them out loud, the employer should confirm it in writing.</li>
</ul>
<h3>Leave that starts more than 8 weeks after the death</h3>
<ul>
<li>Tell your employer <b>in writing, at least a week before</b> the leave starts.</li>
<li>Say the date of the death, the child's date of birth (or placement or arrival), the day the leave starts and the day you plan to return.</li>
<li>Confirm that the leave is to care for your child and that you meet the conditions. Acas also lists your relationship with the child.</li>
</ul>
<h3>You do not need proof</h3>
<ul>
<li>GOV.UK says: "You do not need to give proof of death."</li>
<li>It tells employers they cannot ask for evidence such as a death certificate.</li>
</ul>

<h2>Changing or cancelling</h2>
<ul>
<li><b>Cancelling</b> is done in writing. If the leave was due to start in the first 8 weeks, tell your employer before the first day. If later, at least a week before.</li>
<li><b>Changing your return date</b> is done in writing. If you are due back within the first 8 weeks, give at least a week's notice. If you are due back later than that, give at least <b>8 weeks' notice</b>.</li>
<li>Acas says the notice has to be given before both the old return date and the new one.</li>
<li>GOV.UK says the notice applies "unless your employer agrees otherwise", and tells employers they can agree a different amount of notice or waive it.</li>
<li>Acas says an employer who does not get the right notice can postpone the return, but not beyond the time the employee is eligible for the leave.</li>
</ul>

<h2>Taking it with other leave</h2>
<ul>
<li>GOV.UK says you can take it before or after any other parental leave and pay you are eligible for. It names paternity leave, shared parental leave, neonatal care leave and unpaid parental leave.</li>
<li>You can also take it between 2 blocks of another leave, for example between 2 blocks of shared parental leave.</li>
<li>Each kind of leave has its own time limit. See our <a href="../shared-parental-leave-pay-calculator/">shared parental leave</a>, <a href="../neonatal-care-leave-pay-calculator/">neonatal care leave</a> and <a href="../unpaid-parental-leave/">unpaid parental leave</a> pages.</li>
</ul>

<h2>If the child also dies, or an adoption ends</h2>
<ul>
<li>GOV.UK says that if your child dies while you are on this leave, the leave must end within 8 weeks, starting from the Sunday after the child's death, unless your employer agrees otherwise.</li>
<li>The same applies from the Sunday after an adopted child stops being in your care.</li>
<li>Acas says someone who would have been entitled to this leave, and has not yet taken it for that child, can still take up to 8 weeks.</li>
<li>GOV.UK says you may then be eligible for Statutory Parental Bereavement Pay and Leave.</li>
</ul>

<h2>Your rights while you are on leave</h2>
<ul>
<li>GOV.UK says your employment rights are protected, including your right to pay rises, to build up holiday and to return to work.</li>
<li><b>Holiday:</b> Acas says you still build up your usual holiday, bank holidays included. You cannot take holiday or get holiday pay during the leave, but you can arrange to take it before or after, and your employer must let you carry over holiday you could not use. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows the legal minimum.</li>
<li><b>Dismissal:</b> Acas says an employee cannot be dismissed because they are taking, have taken or plan to take this leave, and must not be caused "detriment" for it.</li>
<li><b>Redundancy:</b> Acas says a job cannot be chosen for redundancy only because of the leave. If the job does become redundant, the employer must offer a suitable alternative vacancy if there is one.</li>
<li><b>Keeping in touch:</b> Acas says you can work for up to {BP["keeping_in_touch_days"]} days during the leave if you and your employer agree. Those days are paid, at no less than the minimum wage. Part of a day counts as a whole day.</li>
<li><b>Going back:</b> Acas says that if you took only this leave, you have the right to return to the same job. If it was joined to other leave, you usually return to the same job after 26 weeks or less in all. After more than 26 weeks you return on the same terms, and the employer can offer a similar job, no worse than the old one, only if the organisation has changed significantly.</li>
<li>If you have been dismissed, time limits apply. See our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>It is a right from the first day of employment.</b> Length of service, hours and pay do not matter.</li>
<li><b>Do not ask for a death certificate</b> or other evidence. GOV.UK says you cannot.</li>
<li><b>In the first 8 weeks, accept a phone call or a text.</b> GOV.UK says you cannot ask for notice in writing for leave that starts in that time. Acas says you should confirm it in writing yourself.</li>
<li><b>There is no statutory pay to run through payroll.</b> If you choose to pay, you cannot reclaim it.</li>
<li><b>You can be flexible.</b> GOV.UK says you can agree a different amount of notice or waive it.</li>
<li><b>Keep in touch with care.</b> Acas says you must tell someone on leave about important changes that might affect them, such as redundancies or a reorganisation, and must keep information about their situation confidential.</li>
<li>Acas says an employer should offer support, for example through an employee assistance programme or workplace counselling.</li>
<li>Thinking about the changes to dismissal rules? See <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{BP_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{BP_NOT}
</ul>

<h2>Help after a death</h2>
<ul>
<li>GOV.UK says you can call the Acas helpline for advice about this leave and your rights.</li>
<li>Acas links to Cruse Bereavement Support and to Mind.</li>
<li>GOV.UK has a guide to help and support after someone dies, and says local councils have bereavement services.</li>
</ul>
"""
faq_bp = [
    ("What is bereaved partner's paternity leave?",
     "It is unpaid time off work to look after your child if the child's mother, main adopter or main intended parent dies in the child's first year. GOV.UK says it applies when the death was on or after 6 April 2026."),
    ("How long is bereaved partner's paternity leave?",
     "Up to 52 weeks, taken as one continuous block. GOV.UK says it can start the day after the death and must finish by the end of the child's first birthday, or the first anniversary of an adoption placement."),
    ("Is bereaved partner's paternity leave paid?",
     "Not by law. GOV.UK's guide for employers says it does not include statutory pay. An employer can choose to pay for some or all of it."),
    ("Do I need to have worked for my employer for a set time?",
     "No. GOV.UK says it does not matter how long you have been with your employer, how many hours you work or how much you are paid. You must be an employee in England, Scotland or Wales."),
    ("How much notice do I have to give?",
     "For leave that starts in the first 8 weeks after the death, GOV.UK says you must tell your employer before you are due to start work on the first day of leave, and a phone call or text is enough. For leave that starts later, give at least a week's notice in writing."),
    ("Can my employer ask for a death certificate?",
     "No. GOV.UK says you do not need to give proof of death, and tells employers they cannot ask for evidence of entitlement such as a death certificate."),
    ("Does it apply to adoption and surrogacy?",
     "Yes. GOV.UK says it covers the death of the main adopter or the main intended parent. In a surrogacy you must apply, or intend to apply, for a parental order within 6 months of the child's birth."),
]
BP_SOURCES = (
    f'<p>Sources: the GOV.UK guide for employees (<a href="{SRC["govuk_bppl"]}" rel="noopener">overview</a>, '
    f'<a href="{SRC["govuk_bppl_entitled"]}" rel="noopener">what you\'re entitled to</a>, <a href="{SRC["govuk_bppl_eligibility"]}" rel="noopener">eligibility</a>, '
    f'<a href="{SRC["govuk_bppl_other_leave"]}" rel="noopener">other parental leave</a>, <a href="{SRC["govuk_bppl_notice"]}" rel="noopener">notice</a>, '
    f'<a href="{SRC["govuk_bppl_change"]}" rel="noopener">cancelling or changing</a>, <a href="{SRC["govuk_bppl_help"]}" rel="noopener">other help</a>), '
    f'the GOV.UK guide for employers (<a href="{SRC["govuk_employers_bppl"]}" rel="noopener">entitlement</a>, '
    f'<a href="{SRC["govuk_employers_bppl_eligibility"]}" rel="noopener">eligibility</a>, <a href="{SRC["govuk_employers_bppl_notice"]}" rel="noopener">notice</a>, '
    f'<a href="{SRC["govuk_employers_bppl_change"]}" rel="noopener">cancelling or changing</a>), and Acas '
    f'(<a href="{SRC["acas_bppl"]}" rel="noopener">what the law says</a>, <a href="{SRC["acas_bppl_rights"]}" rel="noopener">rights during the leave</a>, '
    f'<a href="{SRC["acas_bppl_kit"]}" rel="noopener">keeping in touch</a>, <a href="{SRC["acas_bppl_return"]}" rel="noopener">returning to work</a>). '
    f'Checked on {BP_CHECKED}.</p>')
guide("bereaved-partners-paternity-leave/",
      "Bereaved partner's paternity leave UK: up to 52 weeks off",
      "Plain-English guide to bereaved partner's paternity leave in England, Scotland and Wales: who can take it, up to 52 weeks' unpaid leave from day one, how to tell your employer, and a tool for the dates.",
      g_bp, faq_bp, [], BEREAVED_JS, checked=BP_CHECKED, sources_html=BP_SOURCES)

# ---------- Unpaid parental leave (ordinary parental leave) ----------
# Read on 1 December 2026: all 5 parts of the GOV.UK guide, the Acas page and the government's factsheet.
# How the tool decides (every rule is quoted in facts.json under "parental_leave"):
#  - 18 weeks for each child, less the weeks already taken for that child in any job.
#  - The 18th birthday is the same day of the month 18 years after the date of birth.
#  - More than 4 weeks in one go is flagged: it needs the employer to agree.
#  - Notice: the day 21 days before the first day of leave. If that has passed, the earliest first day is today plus 21 days.
#  - A week is counted as 7 days in a row, so the last day is the first day plus (weeks x 7) less 1.
#  - If the employer postpones, the new first day is shown as no later than 6 months after the first day asked for.
#  - The official pages do not say how "a year" is counted for the 4 weeks, and the result says so.
PL = facts["parental_leave"]
PL_CHECKED = "1 December 2026"
PL_NOT = "\n".join(f"<li>{e(x)}</li>" for x in PL["official_pages_do_not_say"])
PL_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in PL["where_the_pages_differ"])
PARENTAL_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var ALL=__ALL__,YEAR=__YEAR__,AGE=__AGE__,NOTICE=__NOTICE__,DELAY=__DELAY__,REPLY=__REPLY__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('pout').innerHTML=h+'</div>';$('pout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function wk(n){n=Math.round(n*10)/10;return n+(n===1?' week':' weeks');}
$('pgo').addEventListener('click',function(){
  var born=parseDay($('pborn').value),start=parseDay($('pstart').value);
  var used=parseFloat($('pused').value===''?'0':$('pused').value),want=parseFloat($('pwant').value===''?'1':$('pwant').value);
  if(!born){box('warn','Enter the child\\'s date of birth',['The leave can be taken up to the child\\'s 18th birthday, so the tool needs the date of birth. Use the date of birth for an adopted child too.']);return;}
  if(isNaN(used)||used<0||isNaN(want)||want<=0){box('warn','Check the number of weeks',['Weeks already taken must be 0 or more. Weeks you want to take must be more than 0.']);return;}
  var today=todayDay(),eighteen=addMonths(born,AGE*12);
  if(born>today){box('warn','That date of birth is in the future',['GOV.UK says that if you or your partner are having a baby or adopting, the notice is 21 days before the week the baby or child is expected. This tool cannot work that out. Ask your employer, or call the <a href="__ACAS__" rel="noopener">Acas</a> helpline.']);return;}
  var ref=start||today;
  if(ref>=eighteen){box('bad','This leave stops at the child\\'s 18th birthday',['GOV.UK says the leave can be taken up to the child\\'s 18th birthday. By our count that '+(eighteen<=today?'was ':'is ')+nice(eighteen)+', which is on or before '+(start?'the first day you entered':'today')+'.']);return;}
  var left=ALL-used;
  if(left<=0){box('bad','All '+ALL+' weeks have been used for this child',['GOV.UK says each parent gets '+ALL+' weeks for each child, and that the leave applies to the child, not to the job. Weeks taken in an earlier job count.','If you have another child, that child has '+ALL+' weeks of their own.']);return;}
  var take=Math.min(want,left),items=[],cls='';
  if(want>left)items.push('<b>You asked about '+wk(want)+', but only '+wk(left)+' are left.</b> The rest of this answer uses '+wk(take)+'.');
  if(take>YEAR){cls='warn';items.push('<b>'+wk(take)+' is more than the '+YEAR+' weeks a year the law gives for one child.</b> GOV.UK says the limit is '+YEAR+' weeks for each child in a year, unless the employer agrees otherwise. You would need your employer to agree.');}
  else items.push('<b>'+wk(take)+' is inside the '+YEAR+' weeks a year for one child,</b> as long as you have not already used some of this year\\'s '+YEAR+' weeks for this child. The official pages do not say how the year is counted. Ask your employer.');
  if(take%1!==0)items.push('<b>Part of a week needs your employer to agree,</b> unless your child is disabled. Otherwise GOV.UK says the leave must be taken as whole weeks.');
  if(start){
    var by=addDays(start,-NOTICE);
    if(by<today){cls=cls||'warn';items.push('<b>The day to give notice for that first day has passed.</b> GOV.UK says you must give '+NOTICE+' days\\' notice before the day you want to start. By our count that was '+nice(by)+'. If you tell your employer today, the earliest first day by our count is '+nice(addDays(today,NOTICE))+'.');}
    else items.push('<b>Tell your employer by '+nice(by)+', by our count.</b> That is '+NOTICE+' days before the first day. Give the first day and the last day of the leave.');
    var last=addDays(start,Math.round(take*7)-1);
    items.push('<b>Last day of the leave, by our count: '+nice(last)+',</b> counting each week as 7 days in a row from '+nice(start)+'.');
    if(last>=eighteen){cls=cls||'warn';items.push('<b>The child turns 18 on '+nice(eighteen)+', by our count.</b> GOV.UK says the leave can be taken up to the 18th birthday. Plan for the leave to end before that day.');}
    items.push('<b>If your employer postpones the leave,</b> GOV.UK says it must write to you within '+REPLY+' days of your request to say why, and suggest a new first day within '+DELAY+' months of the one you asked for. By our count that is no later than '+nice(addMonths(start,DELAY))+'. It cannot change how many weeks you asked for.');
  }else{
    items.push('<b>You must give '+NOTICE+' days\\' notice.</b> Add the first day you want to take off, and the tool shows the day to tell your employer by.');
  }
  if(left-take>0)items.push('<b>After this leave you would have '+wk(left-take)+' left for this child,</b> to use before '+nice(eighteen)+', the 18th birthday by our count.');
  else items.push('<b>After this leave you would have used all '+ALL+' weeks for this child.</b>');
  items.push('<b>The leave is unpaid by law.</b> Acas says some employers offer pay, and that this should be written in the employment contract.');
  items.push('<b>You must be an employee.</b> Acas says that since 6 April 2026 it does not matter how long you have been in the job.');
  box(cls,wk(left)+' left for this child, out of '+ALL,items);
});
})();
"""
PARENTAL_JS = (PARENTAL_JS.replace("__ALL__", str(PL["weeks_per_child"])).replace("__YEAR__", str(PL["weeks_a_year"]))
               .replace("__AGE__", str(PL["until_age"])).replace("__NOTICE__", str(PL["notice_days"]))
               .replace("__DELAY__", str(PL["delay_months"])).replace("__REPLY__", str(PL["employer_reply_days"]))
               .replace("__ACAS__", SRC["acas_parental_leave"]))
g_pl = f"""
<h1>Unpaid parental leave: 18 weeks for each child, and how to ask for it</h1>
<p class="lead">Parents who are employees can take up to {PL["weeks_per_child"]} weeks off work for each child before the child turns {PL["until_age"]}. It is unpaid, it is taken in whole weeks, and since 6 April 2026 it has been a right from the first day in a job. This page sets out who can take it, how much, how to ask and what an employer can and cannot do, in plain English.</p>
<dl class="facts">
<div><dt>How much</dt><dd>{PL["weeks_per_child"]} weeks for each child</dd></div>
<div><dt>In one year</dt><dd>{PL["weeks_a_year"]} weeks for each child, unless the employer agrees to more</dd></div>
<div><dt>Pay</dt><dd>Unpaid by law. An employer can choose to pay</dd></div>
<div><dt>Notice</dt><dd>{PL["notice_days"]} days before the first day</dd></div>
</dl>

<div class="card" id="parental-tool">
<h2 style="margin-top:0">Work out the weeks left and the dates</h2>
<label for="pborn">The child's date of birth</label>
<input type="date" id="pborn">
<label for="pused">Weeks of this leave already taken for this child<span class="hint">Count weeks taken in any job, not only this one. Do not count maternity, paternity, adoption or shared parental leave.</span></label>
<input type="number" id="pused" min="0" max="18" step="0.5" value="0" inputmode="decimal">
<label for="pwant">Weeks you want to take this time</label>
<input type="number" id="pwant" min="0.5" max="18" step="0.5" value="1" inputmode="decimal">
<label for="pstart">The first day you want to take off<span class="hint">Optional. Add it to see the day to tell your employer by.</span></label>
<input type="date" id="pstart">
<button id="pgo" type="button">Show the weeks and dates</button>
<div id="pout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>What it is</h2>
<ul>
<li>Acas says: "Eligible parents have the right to unpaid time off work when they need to look after their children." It calls this "ordinary parental leave or unpaid parental leave".</li>
<li>GOV.UK gives examples of what it can be used for: to spend more time with your children, to look at new schools, to settle children into new childcare, or to spend more time with family, such as visiting grandparents.</li>
<li><b>It is unpaid.</b> GOV.UK says: "Parental leave is unpaid." Acas says some employers might offer pay, and that this should be written in the employment contract.</li>
<li>It is separate from maternity, paternity, adoption and shared parental leave. See our <a href="../maternity-pay-calculator/">maternity</a>, <a href="../paternity-pay-calculator/">paternity</a>, <a href="../adoption-pay-leave-calculator/">adoption</a> and <a href="../shared-parental-leave-pay-calculator/">shared parental leave</a> pages for those.</li>
<li>Caring for someone with a long-term illness, a disability or needs that come with old age? There is a separate week of leave each year. See our <a href="../carers-leave/">guide to carer's leave</a>.</li>
<li>A sudden emergency, such as a child falling ill? See our <a href="../time-off-for-dependants/">guide to time off for dependants</a>.</li>
</ul>

<h2>Who can take it</h2>
<p>GOV.UK says an employee qualifies if all of these are true:</p>
<ul>
<li>they are named on the child's birth or adoption certificate, or they have or expect to have <b>parental responsibility</b></li>
<li>they are <b>an employee</b>, not self-employed and not a "worker", for example an agency worker or contractor</li>
<li>they are not a foster parent, unless they have secured parental responsibility through the courts</li>
<li>the child is <b>under {PL["until_age"]}</b></li>
</ul>
<ul>
<li><b>No minimum time in the job.</b> Acas says: "From 6 April 2026, employees are eligible for parental leave from the first day of employment." Before that date, an employee needed 1 year with their employer.</li>
<li><b>Step-parents:</b> Acas says step-parents can also have parental responsibility where it is agreed between all parents.</li>
<li><b>Separated?</b> Acas says someone who separated from their partner can still take this leave.</li>
<li><b>Proof:</b> GOV.UK says an employer can ask for proof, like a birth certificate, as long as it is reasonable to do so. It cannot ask for proof each time an employee asks for leave.</li>
</ul>

<h2>How much leave</h2>
<ul>
<li><b>{PL["weeks_per_child"]} weeks for each child.</b> GOV.UK says: "You're entitled to 18 weeks' leave for each child and adopted child, up to their 18th birthday."</li>
<li><b>{PL["weeks_a_year"]} weeks a year for each child.</b> GOV.UK says each parent can take no more than 4 weeks for each child in a year, unless the employer agrees otherwise.</li>
<li><b>The limits are for each parent.</b> GOV.UK describes the {PL["weeks_a_year"]} weeks a year as the limit on how much "each parent" can take.</li>
<li><b>Two children?</b> GOV.UK says the {PL["weeks_per_child"]} weeks, and the {PL["weeks_a_year"]} weeks a year, are for each child.</li>
<li><b>You do not have to take it all at once.</b></li>
</ul>

<h2>Whole weeks, and what "a week" means</h2>
<ul>
<li><b>Whole weeks, not single days.</b> GOV.UK says you must take the leave as whole weeks, for example 1 week or 2 weeks, unless your employer agrees otherwise or your child is disabled.</li>
<li><b>If your child is disabled:</b> Acas says you can take the leave in blocks of days or hours if you are entitled to Disability Living Allowance or Personal Independence Payment for the child.</li>
<li><b>A week is your own working week.</b> GOV.UK says: "A week equals the length of time an employee normally works over 7 days." So for someone who works 3 days a week, one week of this leave is those 3 days.</li>
<li><b>If your weeks change:</b> GOV.UK says that for someone who works irregular weeks, the number of days in a week is the total number of days they work a year divided by 52.</li>
</ul>

<h2>If you change jobs</h2>
<ul>
<li>GOV.UK says: "Parental leave applies to each child, not to an individual's job."</li>
<li><b>Weeks you have used stay used.</b> GOV.UK's example: an employee is entitled to 18 weeks and used 10 with a previous employer. They can use up to 8 weeks with their new employer, if they are eligible.</li>
<li><b>No year to wait in the new job.</b> Acas says the leave has been a right from the first day of employment since 6 April 2026.</li>
</ul>

<h2>Telling your employer</h2>
<ul>
<li><b>Give {PL["notice_days"]} days' notice</b> before the day you want the leave to start.</li>
<li><b>Give the first day and the last day.</b> GOV.UK says employees must confirm the start and end dates in their notice.</li>
<li><b>It does not have to be in writing</b> unless your employer asks for that. We think it is worth putting in writing anyway and keeping a copy: that is our tip, not a rule.</li>
<li><b>Having a baby or adopting?</b> GOV.UK says that if you or your partner are having a baby or adopting, the notice is 21 days before the week the baby or child is expected.</li>
</ul>

<h2>When an employer can postpone it</h2>
<ul>
<li><b>An employer cannot say no.</b> Acas says: "Employers cannot refuse or completely cancel parental leave."</li>
<li><b>It can postpone the leave,</b> but only with what GOV.UK calls a "significant reason", for example that it would cause serious disruption to the business.</li>
<li>To postpone, GOV.UK says the employer <b>must write to explain why within {PL["employer_reply_days"]} days</b> of the original request, <b>must suggest a new start date within {PL["delay_months"]} months</b> of the one asked for, and <b>cannot change the amount of leave</b> asked for.</li>
<li><b>It cannot postpone the leave</b> when it is taken by the father or partner straight after the birth or adoption of a child, or when the delay would mean the employee no longer qualifies.</li>
</ul>

<h2>Your rights while you are on leave</h2>
<ul>
<li>GOV.UK says your employment rights, like holidays and returning to a job, are protected during unpaid parental leave.</li>
<li><b>Holiday:</b> Acas says you still build up your holiday as usual. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows the legal minimum.</li>
<li><b>Going back:</b> Acas says that after up to 4 weeks of parental leave you usually have the right to return to the same job. After more than 4 weeks you have the right to return on the same terms as before. If the employer offers a similar job, it cannot be on worse terms.</li>
<li><b>Dismissal:</b> Acas says it is against the law for an employer to dismiss someone, or cause them "detriment", because they take parental leave.</li>
<li>If you have been dismissed, time limits apply. See our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>It is a right from the first day of employment</b> since 6 April 2026. A rule in a handbook that says "after 1 year" is out of date.</li>
<li><b>You cannot refuse it.</b> You can postpone it only for a significant reason, in writing, within {PL["employer_reply_days"]} days, with a new start date no more than {PL["delay_months"]} months later and the same number of weeks.</li>
<li><b>Ask for proof once, if at all.</b> GOV.UK says you can ask for proof such as a birth certificate when it is reasonable, but not each time leave is asked for.</li>
<li><b>Weeks follow the child.</b> A new starter may have used some of the {PL["weeks_per_child"]} weeks in an earlier job. The official pages do not say how you are meant to check.</li>
<li><b>You can be more generous.</b> GOV.UK says the whole-weeks rule and the {PL["weeks_a_year"]} weeks a year apply unless the employer agrees otherwise, and Acas says some employers choose to pay.</li>
<li>Thinking about the changes to dismissal rules? See <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>If the child's other parent has died</h2>
<ul>
<li>A different right, bereaved partner's paternity leave, gives up to 52 weeks of leave in the child's first year. See our <a href="../bereaved-partners-paternity-leave/">guide to bereaved partner's paternity leave</a>.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{PL_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{PL_NOT}
</ul>
"""
faq_pl = [
    ("What is unpaid parental leave?",
     "It is unpaid time off work for parents who are employees, to look after their child. Acas calls it ordinary parental leave or unpaid parental leave. GOV.UK says it can be used, for example, to spend more time with your children, look at new schools or settle children into new childcare."),
    ("How much unpaid parental leave can I take?",
     "GOV.UK says 18 weeks for each child and adopted child, up to their 18th birthday. Each parent can take no more than 4 weeks for each child in a year, unless the employer agrees otherwise."),
    ("Is parental leave paid?",
     "Not by law. GOV.UK says parental leave is unpaid. Acas says some employers might offer pay, and that this should be written in the employment contract."),
    ("Do I need to have worked for my employer for a year?",
     "Not any more. Acas says that from 6 April 2026 employees are eligible for parental leave from the first day of employment. Before that they needed 1 year with their employer."),
    ("How much notice do I have to give for parental leave?",
     "GOV.UK says employees must give 21 days' notice before the day they want the leave to start, and must confirm the start and end dates. It does not have to be in writing unless the employer asks."),
    ("Can my employer refuse parental leave?",
     "Acas says employers cannot refuse or completely cancel parental leave. GOV.UK says an employer can postpone it for a significant reason, such as serious disruption to the business. It must write to explain why within 7 days, suggest a new start date within 6 months and keep the amount of leave the same."),
    ("Can I take parental leave as single days?",
     "GOV.UK says the leave must be taken as whole weeks, unless your employer agrees otherwise or your child is disabled. Acas says a parent entitled to Disability Living Allowance or Personal Independence Payment for the child can take it in blocks of days or hours."),
    ("Does parental leave I took in an old job count?",
     "Yes. GOV.UK says parental leave applies to each child, not to an individual's job. Its example is an employee who used 10 of their 18 weeks with a previous employer and can use up to 8 weeks with the new one."),
]
PL_SOURCES = (
    f'<p>Sources: the GOV.UK guide to unpaid parental leave (<a href="{SRC["govuk_upl"]}" rel="noopener">overview</a>, '
    f'<a href="{SRC["govuk_upl_entitlement"]}" rel="noopener">entitlement</a>, <a href="{SRC["govuk_upl_eligibility"]}" rel="noopener">eligibility</a>, '
    f'<a href="{SRC["govuk_upl_notice"]}" rel="noopener">notice period</a>, <a href="{SRC["govuk_upl_delay"]}" rel="noopener">delaying leave</a>), '
    f'Acas on <a href="{SRC["acas_parental_leave"]}" rel="noopener">ordinary parental leave</a>, and the government\'s '
    f'<a href="{SRC["govuk_paternity_factsheet"]}" rel="noopener">factsheet on bereavement, paternity and unpaid parental leave</a>. '
    f'Checked on {PL_CHECKED}.</p>')
guide("unpaid-parental-leave/",
      "Unpaid parental leave: 18 weeks for each child, 4 weeks a year",
      "Plain-English guide to unpaid parental leave: who can take it, 18 weeks for each child up to age 18, the 4 weeks a year limit, the 21 days' notice, when an employer can postpone it, and a tool for the weeks left and the dates.",
      g_pl, faq_pl, [], PARENTAL_JS, checked=PL_CHECKED, sources_html=PL_SOURCES)

# ---------- Carer's leave ----------
# How the tool counts (every rule is on GOV.UK's or Acas's carer's leave page, see carers_leave in facts.json):
#  - A week of carer's leave is the days the person usually works in a week. Days already taken in the last 12 months come off it.
#  - Notice: 3 days for half a day or one day. For more, the leave is rounded up to whole days and doubled (the Acas table),
#    which is never shorter than GOV.UK's "twice as long, in full days".
#  - The day to tell the employer by is the first day of leave less the notice, counting every day of the week.
#    The official pages do not say whether weekends count, and the result says so.
#  - If the employer delays the leave, the new date is shown as no later than 1 month after the first day asked for.
CL = facts["carers_leave"]
CL_CHECKED = "1 December 2026"
CL_NOT = "\n".join(f"<li>{e(x)}</li>" for x in CL["official_pages_do_not_say"])
CL_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in CL["where_the_pages_differ"])
CARERS_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var SHORT=__SHORT__,TIMES=__TIMES__,DELAY=__DELAY__,REPLY=__REPLY__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('cout').innerHTML=h+'</div>';$('cout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function dy(n){n=Math.round(n*2)/2;if(n===0.5)return 'half a day';return n+(n===1?' day':' days');}
$('cgo').addEventListener('click',function(){
  var want=parseFloat($('cdays').value),week=parseFloat($('cweek').value),used=parseFloat($('cused').value===''?'0':$('cused').value);
  var start=parseDay($('cstart').value),today=todayDay();
  if(isNaN(want)||want<=0||isNaN(week)||week<=0||week>7||isNaN(used)||used<0){box('warn','Check the numbers',['Days you want to take off must be more than 0. Days you usually work in a week must be between half a day and 7. Days already taken must be 0 or more.']);return;}
  if((want*2)%1!==0||(used*2)%1!==0||(week*2)%1!==0){box('warn','Use whole days or half days',['Acas says half a day is the smallest amount of carer\\'s leave that can be taken. Enter days in steps of half a day, such as 0.5, 1 or 1.5.']);return;}
  var left=week-used;
  if(left<=0){box('bad','You have used your week of carer\\'s leave',['GOV.UK says employees can take up to one week of this leave every 12 months, and a week is the time you usually work over 7 days. You said you usually work '+dy(week)+' a week and have taken '+dy(used)+' in the last 12 months.','The official pages do not say how the 12 months is counted. Ask your employer when your next week begins.','In an emergency, there is a separate right to time off for dependants, with no set notice. See <a href="../time-off-for-dependants/">our guide to time off for dependants</a>.']);return;}
  var take=Math.min(want,left),items=[],cls='';
  if(want>left){cls='warn';items.push('<b>You asked about '+dy(want)+', but only '+dy(left)+' of your week is left.</b> The rest of this answer uses '+dy(take)+'.');}
  var notice=take<=1?SHORT:Math.ceil(take)*TIMES;
  items.push('<b>Notice to give: at least '+notice+' days.</b> '+(take<=1?'GOV.UK says the notice for half a day or a day must be at least '+SHORT+' days.':'GOV.UK says the notice for more than one day must be at least twice as long as the leave, in full days. Acas\\'s table gives '+notice+' days for '+dy(take)+'.'));
  if(start){
    var by=addDays(start,-notice);
    if(by<today){cls=cls||'warn';items.push('<b>The day to give notice for that first day has passed.</b> By our count it was '+nice(by)+'. If you tell your employer today, the earliest first day by our count is '+nice(addDays(today,notice))+'. Acas says someone who cannot give the minimum notice could take time off for dependants, which is for emergencies.');}
    else items.push('<b>Tell your employer by '+nice(by)+', by our count.</b> That counts every day of the week. The official pages do not say whether weekends count, so give more notice if you can.');
    items.push('<b>If your employer asks you to move the leave,</b> it must agree another date with you within '+DELAY+' month of the one you asked for. By our count that is no later than '+nice(addMonths(start,DELAY))+'. It must also put the reason and the new date in writing within '+REPLY+' days of your request, and before the leave was due to start.');
  }else{
    items.push('<b>Add the first day you want to take off,</b> and the tool shows the day to tell your employer by.');
  }
  if(left-take>0)items.push('<b>After this leave you would have '+dy(left-take)+' of your week left.</b> The official pages do not say how the 12 months is counted, so ask your employer when a new week begins.');
  else items.push('<b>After this leave you would have used your whole week.</b> The official pages do not say how the 12 months is counted, so ask your employer when a new week begins.');
  items.push('<b>You do not have to ask in writing, or show evidence</b> of the care the person needs. Both GOV.UK and Acas say so.');
  items.push('<b>The leave is unpaid by law.</b> Acas says an employer might choose to pay but does not have to.');
  box(cls,dy(left)+' of your week left, out of '+dy(week),items);
});
})();
"""
CARERS_JS = (CARERS_JS.replace("__SHORT__", str(CL["short_notice_days"])).replace("__TIMES__", str(CL["notice_times"]))
             .replace("__DELAY__", str(CL["delay_months"])).replace("__REPLY__", str(CL["employer_reply_days"])))
g_cl = f"""
<h1>Carer's leave: a week off a year to care for someone, and how to ask for it</h1>
<p class="lead">Employees who look after someone with a long-term care need can take up to one week of leave every {CL["every_months"]} months to give or arrange that care. It is unpaid by law, it can be taken as half days, days or a whole week, and it is a right from the first day in a job. This page sets out who can take it, how much notice to give and what an employer can and cannot do, in plain English.</p>
<dl class="facts">
<div><dt>How much</dt><dd>Up to 1 week every {CL["every_months"]} months</dd></div>
<div><dt>Pay</dt><dd>Unpaid by law. An employer can choose to pay</dd></div>
<div><dt>Notice</dt><dd>{CL["short_notice_days"]} days for a day or half a day. Twice the length of the leave for more</dd></div>
<div><dt>From</dt><dd>The first day in a job</dd></div>
</dl>

<div class="card" id="carers-tool">
<h2 style="margin-top:0">Work out the notice and the days left</h2>
<label for="cdays">Days you want to take off this time<span class="hint">Half a day is the smallest amount. Enter 0.5 for half a day.</span></label>
<input type="number" id="cdays" min="0.5" max="7" step="0.5" value="1" inputmode="decimal">
<label for="cweek">Days you usually work in a week<span class="hint">Your week of carer's leave is the time you usually work over 7 days.</span></label>
<input type="number" id="cweek" min="0.5" max="7" step="0.5" value="5" inputmode="decimal">
<label for="cused">Days of carer's leave taken in the last 12 months</label>
<input type="number" id="cused" min="0" max="7" step="0.5" value="0" inputmode="decimal">
<label for="cstart">The first day you want to take off<span class="hint">Optional. Add it to see the day to tell your employer by.</span></label>
<input type="date" id="cstart">
<button id="cgo" type="button">Show the notice and the days left</button>
<div id="cout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>What it is</h2>
<ul>
<li>GOV.UK says employees are entitled to unpaid leave "to give or arrange care" for a dependant with a long-term care need.</li>
<li>Acas gives examples: taking a disabled child to a hospital appointment, moving a parent with dementia into a care home, going with a housebound dependant on a day trip, or giving meals and company to an elderly neighbour while their main carer is away with work for the day.</li>
<li><b>It is unpaid by law.</b> Acas says: "An employer might choose to pay their employees for this type of leave but they do not have to." Check your contract or staff handbook.</li>
<li>Acas says the law that created this right, the Carer's Leave Act 2023, came into effect on 6 April 2024.</li>
</ul>

<h2>Who can take it</h2>
<ul>
<li><b>Employees, from day one.</b> GOV.UK says: "Employees are entitled to carer's leave from their first day of work for their employer."</li>
<li>Acas says anyone who is legally classed as an employee can take it. Neither page says that workers who are not employees, such as some agency workers, have this right.</li>
<li><b>No evidence needed.</b> GOV.UK says: "Employees do not need to give evidence of their dependant's care needs."</li>
</ul>

<h2>Who counts as a dependant</h2>
<p>GOV.UK says: "The dependant does not have to be a family member. It can be anyone who relies on them for care." Acas lists who a dependant can be:</p>
<ul>
<li>your husband, wife, civil partner or partner</li>
<li>your child</li>
<li>your parent</li>
<li>a person who lives in your household, but not a tenant, lodger or employee</li>
<li>a person who relies on you for care, such as an elderly neighbour</li>
</ul>

<h2>What counts as a long-term care need</h2>
<p>The person must have one of these:</p>
<ul>
<li><b>an illness or injury</b>, physical or mental, that means they are expected to need care for more than {CL["care_months"]} months (GOV.UK's wording. Acas says "at least 3 months")</li>
<li><b>a disability</b> as defined in the Equality Act 2010</li>
<li><b>care needs because of old age</b></li>
</ul>

<h2>How much leave, and what "a week" means</h2>
<ul>
<li><b>One week every {CL["every_months"]} months.</b> GOV.UK says: "Employees can take up to one week of leave every 12 months."</li>
<li><b>A week is your own working week.</b> GOV.UK says a week "means the length of time they usually work over 7 days. For example, if someone usually works 3 days a week, they can take 3 days of carer's leave."</li>
<li><b>If your hours change each week:</b> GOV.UK says to add up the hours worked in the last 12 months and divide by 52, or by the number of weeks since you started if that is less than a year. Acas says to count holiday and family leave in those hours, and gives the example of 780 hours in a year, which makes 15 hours of carer's leave.</li>
<li><b>In your first week in a job,</b> GOV.UK says to use the amount you are expected to work in a week.</li>
<li><b>More than one person to care for?</b> It is still one week. GOV.UK says: "They can use the week of leave on more than one dependant."</li>
</ul>

<h2>How it can be taken</h2>
<ul>
<li>GOV.UK says: "They can either take a whole week off or take individual days or half days throughout the year."</li>
<li><b>Half a day is the smallest amount.</b> Acas says half a day is the minimum that can be taken.</li>
</ul>

<h2>How much notice to give</h2>
<ul>
<li><b>Half a day or a day: at least {CL["short_notice_days"]} days' notice.</b></li>
<li><b>More than a day: at least twice the length of the leave.</b> GOV.UK's example: "if the request is for 2 days, the notice period must be at least 4 days."</li>
<li><b>Count in full days.</b> GOV.UK says the notice "needs to be in full days, even if the request includes half day amounts".</li>
</ul>
<p>Acas sets it out as a table:</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th scope="col">Leave asked for</th><th scope="col">Notice to give</th></tr></thead>
<tbody>
<tr><td>Half a day to 1 day</td><td>3 days</td></tr>
<tr><td>1.5 to 2 days</td><td>4 days</td></tr>
<tr><td>2.5 to 3 days</td><td>6 days</td></tr>
<tr><td>3.5 to 4 days</td><td>8 days</td></tr>
<tr><td>4.5 to 5 days</td><td>10 days</td></tr>
<tr><td>6 days, for someone who works 6 days a week</td><td>12 days</td></tr>
</tbody>
</table></div>
<ul>
<li><b>It does not have to be in writing.</b> GOV.UK says: "The request does not have to be in writing." We think a short message is worth sending anyway, so there is a record of the day you asked: that is our tip, not a rule.</li>
<li><b>Cannot give that much notice?</b> Acas says you could take time off for dependants instead. That is a separate right for emergencies, with no set notice. See <a href="../time-off-for-dependants/">our guide to time off for dependants</a>.</li>
<li><b>Plans changed?</b> Acas says to tell your employer as soon as possible if you no longer need the leave. The employer does not have to agree to cancel it, though Acas says it is good practice to consider it.</li>
</ul>

<h2>When an employer can ask you to move it</h2>
<ul>
<li><b>An employer cannot say no.</b> GOV.UK says: "Employers cannot refuse a carer's leave request but can ask the employee to take it at a different time."</li>
<li><b>Only for serious disruption.</b> GOV.UK says an employer can only do this if the employee's absence "would cause serious disruption to the organisation".</li>
<li><b>A new date within {CL["delay_months"]} month.</b> The employer must agree another date with you within one month of the date you asked for.</li>
<li><b>The reason in writing within {CL["employer_reply_days"]} days.</b> The employer must put the reason for the delay and the new date in writing within {CL["employer_reply_days"]} days of your request, and before the leave was due to start. Acas puts it as within 7 days or before the leave starts, "whichever is the earlier".</li>
</ul>

<h2>Your rights while you are on leave</h2>
<ul>
<li>GOV.UK says: "Their employment rights (like holidays and returning to their job) are protected during carer's leave."</li>
<li><b>Holiday and benefits:</b> Acas says you keep all the same terms and conditions, so you still build up holiday and get benefits such as staff discounts. Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> shows the legal minimum.</li>
<li><b>Going back:</b> Acas says you have the right to return to the same job.</li>
<li><b>Dismissal:</b> Acas says: "It's against the law for an employer to dismiss someone or cause them detriment because of something related to carer's leave." It says such a dismissal could be automatically unfair. Its examples of detriment include being passed over for promotion, or having hours cut without good reason.</li>
<li>If you have been dismissed, time limits apply. See our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2>Other kinds of time off</h2>
<ul>
<li><b>An emergency:</b> GOV.UK says that if you need to look after someone in an emergency, you can take time off for this without giving a notice period. See <a href="../time-off-for-dependants/">our guide to time off for dependants</a>.</li>
<li><b>Parents:</b> GOV.UK says a parent can take up to 18 weeks' leave to look after their child, and that this is separate from carer's leave. See our <a href="../unpaid-parental-leave/">guide to unpaid parental leave</a>.</li>
<li><b>Holiday or special leave:</b> Acas says other choices are paid holiday, but only if the employee wants to use it, and any special or compassionate leave the employer offers.</li>
<li><b>A lasting change to your hours:</b> see our <a href="../flexible-working-request/">guide to flexible working requests</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>It is a right from the first day of work.</b> There is no qualifying period.</li>
<li><b>You cannot refuse it.</b> GOV.UK says employees do not need to give evidence of the care the person needs.</li>
<li><b>You can ask the employee to move it</b> only if the absence would cause serious disruption. Agree a new date within {CL["delay_months"]} month of the one asked for, and put the reason and the new date in writing within {CL["employer_reply_days"]} days of the request and before the leave was due to start.</li>
<li><b>A request does not have to be in writing,</b> so make sure managers know that a spoken request counts and note the day it was made.</li>
<li><b>Keep a count for each employee.</b> The week is the employee's own working week, and it can be used a half day at a time.</li>
<li><b>You can be more generous.</b> Acas says an employer might choose to pay for this leave, and that employers should be flexible about time off where they can be.</li>
<li>Thinking about the changes to dismissal rules? See <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{CL_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{CL_NOT}
</ul>
"""
faq_cl = [
    ("What is carer's leave?",
     "It is unpaid time off work for employees to give or arrange care for a dependant with a long-term care need. GOV.UK says employees can take up to one week of leave every 12 months."),
    ("Is carer's leave paid?",
     "Not by law. GOV.UK calls it unpaid carer's leave. Acas says an employer might choose to pay for it but does not have to, so check your contract or staff handbook."),
    ("How much notice do I have to give for carer's leave?",
     "GOV.UK says at least 3 days for half a day or a day. For more than one day, the notice must be at least twice as long as the leave, so at least 4 days for 2 days of leave. The request does not have to be in writing."),
    ("Who counts as a dependant for carer's leave?",
     "GOV.UK says the dependant does not have to be a family member and can be anyone who relies on you for care. Acas lists a husband, wife, civil partner or partner, a child, a parent, a person who lives in your household (not a tenant, lodger or employee), or a person who relies on you for care, such as an elderly neighbour."),
    ("What is a long-term care need?",
     "GOV.UK lists a physical or mental illness or injury that means the person is expected to need care for more than 3 months, a disability as defined in the Equality Act 2010, or care needs because of old age."),
    ("Can my employer refuse carer's leave?",
     "No. GOV.UK says employers cannot refuse a carer's leave request, but can ask the employee to take it at a different time if the absence would cause serious disruption. The employer must agree another date within one month and put the reason and new date in writing within 7 days of the request, and before the leave was due to start."),
    ("Do I have to prove that someone needs my care?",
     "No. GOV.UK says employees do not need to give evidence of their dependant's care needs."),
    ("Can I take carer's leave as single days or half days?",
     "Yes. GOV.UK says you can take a whole week off or take individual days or half days throughout the year. Acas says half a day is the smallest amount."),
]
CL_SOURCES = (
    f'<p>Sources: GOV.UK on <a href="{SRC["govuk_carers_leave"]}" rel="noopener">unpaid carer\'s leave</a> and '
    f'Acas on <a href="{SRC["acas_carers_leave"]}" rel="noopener">carer\'s leave</a> (last updated 5 April 2024). '
    f'Checked on {CL_CHECKED}.</p>')
guide("carers-leave/",
      "Carer's leave: a week of unpaid leave a year and your rights",
      "Plain-English guide to carer's leave: who can take it, who counts as a dependant, one week every 12 months, 3 days' notice for a day, when an employer can ask you to move it, and a tool for the notice and the days left.",
      g_cl, faq_cl, [], CARERS_JS, checked=CL_CHECKED, sources_html=CL_SOURCES)

# ---------- Time off for dependants ----------
# The picker on this page only repeats what GOV.UK's guide and the Acas page say about each situation
# (see dependants_leave in facts.json). It works out no dates and no amounts.
TD = facts["dependants_leave"]
TD_CHECKED = "1 December 2026"
TD_NOT = "\n".join(f"<li>{e(x)}</li>" for x in TD["official_pages_do_not_say"])
TD_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in TD["where_the_pages_differ"])
DEPENDANTS_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var TELL='<b>Tell your employer as soon as you can,</b> and say how long you expect to be away. GOV.UK says you do not have to do this in writing or give written proof.';
var PAY='<b>Pay:</b> your employer may pay you for this time off but does not have to. Check your contract or staff handbook.';
var A={
 ill:['','This is the kind of emergency the right covers',['GOV.UK lists illness, injury or assault. It says the illness can be mental or physical and does not have to be life-threatening or need full-time care, and that an existing condition that has got worse counts too.','GOV.UK\\'s example: if a dependant is mugged without being physically hurt, you could take time off to comfort or help them.','<b>How long:</b> a reasonable amount of time to deal with the emergency. GOV.UK\\'s example is time to go to the doctor and make care arrangements.',TELL,PAY]],
 care:['','This is the kind of emergency the right covers',['GOV.UK lists "disruption of care arrangements": a child minder or carer does not turn up, or a nursing home or nursery closes unexpectedly.','<b>How long:</b> a reasonable amount of time to deal with the emergency, for example to sort out other care.',TELL,PAY]],
 school:['','This is the kind of emergency the right covers',['GOV.UK lists a child being involved in an incident during school time: in a fight, injured on a school trip, or suspended from school.','Acas also gives the example of a child\\'s school closing unexpectedly.',TELL,PAY]],
 labour:['','Covered, if the labour is unexpected and they rely on you',['GOV.UK says you could take time off if a dependant goes into labour unexpectedly and they rely on you to take them to the hospital.','<b>After the birth:</b> GOV.UK says you cannot use this time off to care for the child after the birth, unless it is an emergency, and that you could be entitled to paternity or parental leave. See our <a href="../paternity-pay-calculator/">paternity</a> and <a href="../unpaid-parental-leave/">unpaid parental leave</a> pages.',TELL,PAY]],
 died:['warn','The two official pages differ on this',['Acas gives "a dependant dies" as an example of when time off for dependants can be used.','GOV.UK\\'s list of emergencies does not mention a death. It says an employer may allow compassionate leave, which can be paid or unpaid.','See our <a href="../time-off-for-bereavement/">guide to time off work when someone dies</a>. Check your contract or staff handbook too.','If your child\\'s other parent has died in the child\\'s first year, see our <a href="../bereaved-partners-paternity-leave/">guide to bereaved partner\\'s paternity leave</a>.',TELL]],
 planned:['bad','Not covered: you knew about it beforehand',['GOV.UK says: "You cannot have time off if you knew about a situation beforehand." Its example is taking your child to hospital for an appointment.','<b>If the person has a long-term care need,</b> carer\\'s leave may fit: up to a week a year, with notice. See our <a href="../carers-leave/">guide to carer\\'s leave</a>.','<b>If it is your child,</b> see our <a href="../unpaid-parental-leave/">guide to unpaid parental leave</a>.','Acas says other choices are paid holiday, if you want to use it, or any compassionate or special leave your employer offers.']],
 arrange:['','GOV.UK says this is covered',['GOV.UK says: "You can also take time off to arrange longer term care for a dependant."','The time off is to make the arrangements, not to give the care yourself over a long time. For that, see our <a href="../carers-leave/">guide to carer\\'s leave</a>.',TELL,PAY]],
 longer:['warn','The right covers dealing with the emergency, not a long stay at home',['GOV.UK\\'s example: if your child falls ill you could take time off to go to the doctor and make care arrangements. It says your employer may then ask you to take annual leave or parental leave if you want to look after your child for longer.','Neither page gives a number of days. Acas says the employer should be as flexible as it can be, depending on your circumstances.','See our <a href="../unpaid-parental-leave/">unpaid parental leave</a> and <a href="../carers-leave/">carer\\'s leave</a> guides.']],
 other:['bad','The right is only for a dependant',['A dependant could be a spouse, partner, child, grandchild, parent, or someone who depends on you for care (GOV.UK). Acas adds a person who lives in your household, but not a tenant, lodger or employee.','Acas says an employer may offer compassionate leave or unpaid special leave when the person is not a dependant. Check your contract or staff handbook, or ask.']]
};
$('dgo').addEventListener('click',function(){
  var a=A[$('dwhat').value];
  if(!a){$('dout').innerHTML='<div class="result warn"><div class="big">Pick what has happened</div></div>';return;}
  $('dout').innerHTML='<div class="result '+a[0]+'"><div class="big">'+a[1]+'</div><ul>'+a[2].map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul></div>';
  $('dout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
})();
""".replace("__BER__", SRC["acas_bereavement"])
g_td = f"""
<h1>Time off for dependants: emergency time off for family, and what counts</h1>
<p class="lead">Employees are allowed time off work to deal with an emergency involving someone who depends on them: a child who falls ill, a carer who does not turn up, a partner who is hurt. There is no set number of days, there is no limit on how many times, and an employer does not have to pay for it. This page sets out what counts, what does not, and what to tell your employer, in plain English.</p>
<dl class="facts">
<div><dt>For</dt><dd>An emergency involving a dependant</dd></div>
<div><dt>How long</dt><dd>A "reasonable" amount of time. No set number of days</dd></div>
<div><dt>Pay</dt><dd>An employer may pay but does not have to</dd></div>
<div><dt>Notice</dt><dd>None set. Tell your employer as soon as possible</dd></div>
</dl>

<div class="card" id="dependants-tool">
<h2 style="margin-top:0">Does this count?</h2>
<label for="dwhat">What has happened?</label>
<select id="dwhat">
<option value="">Choose one</option>
<option value="ill">A dependant is ill, injured or has been assaulted</option>
<option value="care">A child minder, carer, nursery or care home has let us down without warning</option>
<option value="school">Something has happened at my child's school</option>
<option value="labour">A dependant has gone into labour unexpectedly</option>
<option value="died">A dependant has died</option>
<option value="planned">An appointment or something else I knew about in advance</option>
<option value="arrange">I need to arrange longer-term care for a dependant</option>
<option value="longer">I want to stay off to look after them for a while</option>
<option value="other">The person is not one of my dependants</option>
</select>
<button id="dgo" type="button">Show what the official pages say</button>
<div id="dout" aria-live="polite"></div>
</div>
<p>Nothing you choose leaves your phone or computer.</p>

<h2>What it is</h2>
<ul>
<li>GOV.UK says: "As an employee you're allowed time off to deal with an emergency involving a dependant."</li>
<li>Acas says anyone legally classed as an employee can take time off to help a dependant with an emergency, and that the law is the Employment Rights Act 1996.</li>
<li>It is for the unexpected. For care you can plan ahead, see <a href="../carers-leave/">carer's leave</a> and <a href="../unpaid-parental-leave/">unpaid parental leave</a>.</li>
</ul>

<h2>Who counts as a dependant</h2>
<ul>
<li>GOV.UK says: "A dependant could be a spouse, partner, child, grandchild, parent, or someone who depends on you for care."</li>
<li>Acas's list: your husband, wife, civil partner or partner, your child, your parent, a person who lives in your household (not a tenant, lodger or employee), or a person who relies on you, such as an elderly neighbour.</li>
</ul>

<h2>What counts as an emergency</h2>
<p>GOV.UK gives four kinds:</p>
<ul>
<li><b>Illness, injury or assault.</b> This includes mental or physical illnesses "that do not have to be life-threatening or need full-time care", and an existing condition that has got worse. GOV.UK's example: if a dependant is mugged without being physically hurt, you could take time off to comfort or help them.</li>
<li><b>Having a baby.</b> You could take time off if a dependant goes into labour unexpectedly and relies on you to take them to hospital. You cannot use it after the birth to care for the child, unless it is an emergency.</li>
<li><b>Care that falls through.</b> A child minder or carer does not turn up, or a nursing home or nursery closes unexpectedly.</li>
<li><b>An incident at school.</b> Your child is involved in a fight, injured on a school trip or suspended from school.</li>
</ul>
<ul>
<li>GOV.UK adds: "You can also take time off to arrange longer term care for a dependant."</li>
<li>Acas also gives the examples of a child's school closing unexpectedly, and a dependant dying. See our <a href="../time-off-for-bereavement/">guide to time off work when someone dies</a>.</li>
</ul>

<h2>What does not count</h2>
<ul>
<li><b>Anything you knew about beforehand.</b> GOV.UK says: "You cannot have time off if you knew about a situation beforehand." Its example: you would not be covered if you wanted to take your child to hospital for an appointment.</li>
<li><b>Caring for a new baby after the birth,</b> unless it is an emergency. GOV.UK says you could be entitled to paternity or parental leave instead. See our <a href="../paternity-pay-calculator/">paternity</a> and <a href="../unpaid-parental-leave/">unpaid parental leave</a> pages.</li>
<li><b>Someone who is not a dependant.</b> Acas says an employer may offer compassionate leave or unpaid special leave in that case.</li>
</ul>

<h2>How much time off</h2>
<ul>
<li><b>A reasonable amount.</b> GOV.UK says: "You're allowed a reasonable amount of time off to deal with the emergency, but there's no set amount of time as it depends on the situation."</li>
<li>GOV.UK's example: "If your child falls ill you could take time off to go to the doctor and make care arrangements." It says your employer may then ask you to take annual leave or parental leave if you want to look after your child for longer.</li>
<li><b>No limit on how many times.</b> GOV.UK says: "There are no limits on how many times you can take time off for dependants."</li>
<li>Acas says the employer should be as flexible as it can be, depending on the employee's circumstances.</li>
</ul>

<h2>Is it paid?</h2>
<ul>
<li>GOV.UK says: "Your employer may pay you for time off to look after dependants but they do not have to."</li>
<li>Acas says to check your organisation's policy if there is one, check your contract, and talk to your employer.</li>
</ul>

<h2>Telling your employer</h2>
<ul>
<li><b>As soon as possible.</b> GOV.UK says that in an emergency you may not be able to tell your employer before you leave work, but you should let them know as soon as possible.</li>
<li><b>Before your start time if you can.</b> Acas says: "Where possible, the employee should tell their employer before they are due to start work."</li>
<li><b>Say why, and for how long.</b> Acas says to give the reason and how long you expect to be away. GOV.UK says to tell your employer how much time you will need "so it can be agreed".</li>
<li><b>Not in writing, and no written proof.</b> GOV.UK says: "You do not have to do this in writing or give written proof."</li>
<li>Acas suggests saying that the absence is covered by your statutory right to time off for dependants.</li>
</ul>

<h2>What an employer must not do</h2>
<p>GOV.UK says your employer must not:</p>
<ul>
<li>treat you unfairly for taking time off, for example refusing you training or promotion</li>
<li>dismiss you or choose you for redundancy because you asked for time off for a dependant</li>
<li>refuse you reasonable time off</li>
</ul>
<ul>
<li>Acas says: "It is automatically unfair to be dismissed or selected for redundancy for taking or asking to take time off for dependants." It says you do not need a minimum length of service to make that claim.</li>
<li><b>If it happens:</b> GOV.UK says to get advice from your staff or trade union representative or Acas, and that you may be able to take a case to an employment tribunal. Acas says to raise it informally first, then as a formal grievance.</li>
<li>Time limits apply to tribunal claims. See our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2>Other kinds of time off</h2>
<ul>
<li><b>Carer's leave:</b> up to a week a year to care for someone with a long-term need, with notice. Acas lists it as a choice "if they can give their employer notice". See our <a href="../carers-leave/">guide to carer's leave</a>.</li>
<li><b>Unpaid parental leave:</b> up to 18 weeks for each child. See our <a href="../unpaid-parental-leave/">guide to unpaid parental leave</a>.</li>
<li><b>Compassionate leave:</b> GOV.UK says an employer may allow it, and that it can be paid or unpaid. It is up to the employer.</li>
<li><b>Holiday or sick leave:</b> Acas says an employee could use holiday, if they want to, or take sick leave if they are not well enough to work themselves.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>You cannot refuse reasonable time off</b> for an emergency involving a dependant. GOV.UK says the employee does not have to tell you in writing or give written proof.</li>
<li><b>There is no fixed number of days and no limit on how many times.</b> Decide each case on what is reasonable for that emergency.</li>
<li><b>You do not have to pay for it.</b> If you do, say so in your handbook so everyone is treated the same.</li>
<li><b>Dismissing someone, or choosing them for redundancy, over this time off is automatically unfair,</b> Acas says, however short a time they have been in the job.</li>
<li><b>If the need goes on,</b> talk about carer's leave, parental leave, holiday or any special leave you offer.</li>
<li>Thinking about the changes to dismissal rules? See <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{TD_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{TD_NOT}
</ul>
"""
faq_td = [
    ("What is time off for dependants?",
     "GOV.UK says that as an employee you are allowed time off to deal with an emergency involving a dependant. Acas says the law is the Employment Rights Act 1996."),
    ("How many days can I take off for a family emergency?",
     "There is no set number. GOV.UK says you are allowed a reasonable amount of time off to deal with the emergency, and that there is no set amount of time as it depends on the situation. It also says there are no limits on how many times you can take it."),
    ("Is time off for dependants paid?",
     "Not by law. GOV.UK says your employer may pay you for time off to look after dependants but does not have to. Check your contract or staff handbook."),
    ("Who counts as a dependant?",
     "GOV.UK says a dependant could be a spouse, partner, child, grandchild, parent, or someone who depends on you for care. Acas adds a person who lives in your household, but not a tenant, lodger or employee."),
    ("Can I take time off for dependants for a hospital appointment?",
     "No. GOV.UK says you cannot have time off if you knew about a situation beforehand, and gives the example of taking your child to hospital for an appointment. Carer's leave, parental leave or holiday may fit instead."),
    ("Do I have to give proof to my employer?",
     "GOV.UK says you should tell your employer as soon as possible, and that you do not have to do this in writing or give written proof."),
    ("Can I be sacked for taking time off for a dependant?",
     "GOV.UK says your employer must not dismiss you or choose you for redundancy because you asked for time off for a dependant. Acas says such a dismissal is automatically unfair, and that you do not need a minimum length of service to make a claim."),
    ("My child is ill. Can I stay off until they are better?",
     "GOV.UK's example is that you could take time off to go to the doctor and make care arrangements. It says your employer may then ask you to take annual leave or parental leave if you want to look after your child for longer."),
]
TD_SOURCES = (
    f'<p>Sources: the GOV.UK guide to time off for family and dependants (<a href="{SRC["govuk_tofd"]}" rel="noopener">your rights</a>, '
    f'<a href="{SRC["govuk_tofd_emergency"]}" rel="noopener">what\'s an emergency?</a>, <a href="{SRC["govuk_tofd_taking"]}" rel="noopener">taking time off</a>, '
    f'<a href="{SRC["govuk_tofd_problems"]}" rel="noopener">problems when you take time off</a>) and Acas on '
    f'<a href="{SRC["acas_tofd"]}" rel="noopener">time off for dependants</a> (last updated 13 March 2025). Checked on {TD_CHECKED}.</p>')
guide("time-off-for-dependants/",
      "Time off for dependants: what counts and whether it is paid",
      "Plain-English guide to time off for dependants: who counts as a dependant, what counts as an emergency, how much time is reasonable, whether it is paid, what to tell your employer, and a picker that shows what the official pages say.",
      g_td, faq_td, [], DEPENDANTS_JS, checked=TD_CHECKED, sources_html=TD_SOURCES)

# ---------- Flexible working requests ----------
# How the tool counts (rules from GOV.UK's guide and the Acas pages, see flexible_working in facts.json):
#  - 2 statutory requests in any 12 months: an earlier request counts if it was made in the 12 months up to the new request's date.
#    If both slots are used, the earliest day for a new request is shown as the day after the older one is 12 months old.
#  - One live request at a time: an earlier request is treated as possibly still live for 2 months from its date.
#  - The employer's decision is due 2 months after the request, counted to the same day of the month.
#  - The official pages do not say how these periods are counted to the day, and the result says so.
FW = facts["flexible_working"]
FW_CHECKED = "1 December 2026"
FW_NOT = "\n".join(f"<li>{e(x)}</li>" for x in FW["official_pages_do_not_say"])
FW_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in FW["where_the_pages_differ"])
FLEX_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var MAX=__MAX__,MONTHS=__MONTHS__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('fout').innerHTML=h+'</div>';$('fout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
var COUNT='These dates are by our count, to the same day of the month. The official pages do not say how the periods are counted to the day, so leave a few days to spare.';
$('fgo').addEventListener('click',function(){
  var req=parseDay($('fdate').value),p=[parseDay($('fprev1').value),parseDay($('fprev2').value)].filter(function(x){return x;});
  if(!req){box('warn','Enter the date of the request',['Use the date on the request, or the day you plan to send it.']);return;}
  if(p.some(function(x){return x>=req;})){box('warn','Check the earlier dates',['An earlier request must have a date before the one you are checking.']);return;}
  var from=addMonths(req,-12),inYear=p.filter(function(x){return x>=from;}).sort(function(a,b){return a-b;});
  if(inYear.length>=MAX){
    var next=addDays(addMonths(inYear[inYear.length-MAX],12),1);
    box('bad','You have already made '+MAX+' requests in the 12 months before that date',['GOV.UK says employees can make '+MAX+' applications for flexible working in any 12-month period.','<b>Earliest day for a new statutory request, by our count: '+nice(next)+'.</b> That is the day after your older request is 12 months old.','You can still ask informally. Acas says an informal request does not have the legal protection from dismissal and detriment that a statutory request has.',COUNT]);return;
  }
  var live=inYear.filter(function(x){return addMonths(x,MONTHS)>req;});
  if(live.length){
    var l=live[live.length-1];
    box('warn','Your earlier request may still be live',['Acas says you can only have one live request with the same employer at a time.','A request stays live until a decision is made, you withdraw it, an outcome is agreed, or 2 months have passed since its date. It also stays live during any appeal and any extra time you have agreed.','<b>Your request of '+nice(l)+' is 2 months old on '+nice(addMonths(l,MONTHS))+', by our count.</b> If it has already been decided, agreed or withdrawn, you can make the new request now.',COUNT]);return;
  }
  var due=addMonths(req,MONTHS),items=[];
  items.push('<b>Your employer must decide by '+nice(due)+', by our count.</b> That is 2 months from '+nice(req)+'. Acas says the 2 months includes any appeal. It can be longer only if you both agree.');
  items.push('<b>Before saying no, your employer must talk to you.</b> GOV.UK says the employer must discuss the request with the employee before refusing it.');
  items.push('<b>Your request must be in writing and include:</b> the date, a statement that it is a statutory request for flexible working, the change you want and when you want it to start, and whether you have made an earlier request and when.');
  items.push('<b>This would be request '+(inYear.length+1)+' of '+MAX+'</b> in the 12 months up to that date.');
  items.push('<b>If it is refused,</b> the employer must tell you the business reasons. You cannot go to a tribunal just because the answer was no, but you can if it was not handled in a reasonable manner. GOV.UK says the usual time limit is 6 months. See our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.');
  if(req>=parseDay('2027-09-01'))items.push('<b>The rules are planned to change in autumn 2027.</b> See "What is planned to change" below, and check this page again nearer the time.');
  items.push(COUNT);
  box('','Decision due by '+nice(due),items);
});
})();
"""
FLEX_JS = FLEX_JS.replace("__MAX__", str(FW["requests_a_year"])).replace("__MONTHS__", str(FW["decision_months"]))
g_fw = f"""
<h1>Flexible working requests: your right to ask, and what an employer must do</h1>
<p class="lead">Every employee has a legal right to ask to change their hours, their days or where they work, from the first day in a job. It is a right to ask, not a right to get: an employer can say no, but only for one of 8 business reasons, only after talking to you, and within {FW["decision_months"]} months. This page sets out how to ask, what the employer must do and what is planned to change in autumn 2027, in plain English.</p>
<dl class="facts">
<div><dt>Who</dt><dd>All employees, from the first day in a job</dd></div>
<div><dt>How often</dt><dd>{FW["requests_a_year"]} requests in any 12 months, one at a time</dd></div>
<div><dt>Decision</dt><dd>Within {FW["decision_months"]} months, unless you both agree to longer</dd></div>
<div><dt>Refusal</dt><dd>Only for one of 8 business reasons, after talking to you</dd></div>
</dl>

<div class="card" id="flex-tool">
<h2 style="margin-top:0">Work out the dates for a request</h2>
<label for="fdate">Date of the request<span class="hint">The date on it, or the day you plan to send it.</span></label>
<input type="date" id="fdate">
<label for="fprev1">Date of an earlier statutory request to this employer<span class="hint">Optional. Leave empty if this is your first.</span></label>
<input type="date" id="fprev1">
<label for="fprev2">Date of another earlier request<span class="hint">Optional.</span></label>
<input type="date" id="fprev2">
<button id="fgo" type="button">Show the dates</button>
<div id="fout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>What you can ask for</h2>
<ul>
<li>GOV.UK says: "All employees have the legal right to request flexible working." Employees can ask to change the number of hours they work, when they start or finish, the days they work, and where they work.</li>
<li><b>From day one.</b> GOV.UK says: "Employees can make a request for flexible working from their first day in a job."</li>
<li><b>Employees only.</b> Acas says someone is "not likely to be an employee" if they are an agency worker, a casual worker or on a zero-hours contract.</li>
<li>GOV.UK lists these kinds of flexible working: job sharing, remote working and working from home, hybrid working, part time, compressed hours (full-time hours over fewer days, for example a 9-day fortnight), flexitime, annualised hours, staggered hours and phased retirement.</li>
</ul>

<h2>How to ask</h2>
<p>Acas says: "To make a statutory request, you must put it in writing." A letter or an email will do. The request must include:</p>
<ul>
<li>the date</li>
<li>a statement that it is a statutory request for flexible working</li>
<li>how you want to work flexibly, and when you want the change to start</li>
<li>whether you have made an earlier request, and its date</li>
</ul>
<ul>
<li><b>{FW["requests_a_year"]} requests in any 12 months.</b> GOV.UK says: "Employees can make 2 applications for flexible working in any 12-month period."</li>
<li><b>One at a time.</b> Acas says you can only have one "live" request with the same employer at a time. A request stays live until it is decided, withdrawn or agreed, or 2 months have passed, and during any appeal or agreed extra time.</li>
<li><b>Your employer may have a form.</b> GOV.UK says employers may ask employees to use a standard form.</li>
<li><b>You are protected for asking.</b> Acas says: "By law, employees are protected from unfair dismissal and 'detriment' for statutory flexible working requests." It says an informal request does not have that protection.</li>
</ul>

<h2>What the employer must do</h2>
<ul>
<li><b>Deal with it in a reasonable manner.</b> GOV.UK's examples: assessing the advantages and disadvantages of the application, discussing possible alternatives to the request, and offering an appeal process.</li>
<li><b>Talk to you before saying no.</b> GOV.UK says: "The employer must discuss the employee's request with them before refusing their application." Acas says an employer must consult the employee unless it agrees to the request in full.</li>
<li><b>Decide within {FW["decision_months"]} months.</b> GOV.UK says: "They must make a decision within 2 months of the request (or longer if agreed with the employee)." Acas says the 2 months includes any appeal.</li>
<li><b>Yes, part yes, or no.</b> Acas says: "Employers can accept, partially accept or reject a request."</li>
<li><b>A trial can help.</b> Acas lists whether a trial period could help test out a change as something to talk about.</li>
</ul>

<h2>The 8 reasons an employer can say no</h2>
<p>GOV.UK says: "Employers can refuse an application for any of the following reasons:"</p>
<ul>
<li>extra costs that will damage the business</li>
<li>the work cannot be reorganised among other staff</li>
<li>people cannot be recruited to do the work</li>
<li>flexible working will affect quality</li>
<li>flexible working will affect performance</li>
<li>the business will not be able to meet customer demand</li>
<li>there is a lack of work to do during the proposed working times</li>
<li>the business is planning changes to the workforce</li>
</ul>
<p>Acas says: "If there's no business reason to reject the request, you must agree to it." If the answer is no, GOV.UK says the employer must tell the employee, giving the business reasons.</p>

<h2>The meeting</h2>
<ul>
<li>Acas says there is no set time for the talk, but that an employer should have a meeting with the employee as soon as it can.</li>
<li><b>Bringing someone:</b> Acas says: "There's no legal right to be accompanied to a flexible working request meeting." It says an employer should allow it if the employee makes a reasonable request.</li>
<li><b>Missing meetings:</b> GOV.UK says an employer can treat a request as withdrawn if the employee misses 2 meetings to discuss an application or appeal without good reason, for example sickness. It must tell the employee it is doing so.</li>
</ul>

<h2>If the answer is yes</h2>
<ul>
<li>GOV.UK says the employer should write to the employee with a statement of the agreed changes and a start date, and should change the contract "as soon as possible but no later than 28 days after the request was approved".</li>
<li>Acas says an agreed change usually changes the terms of the employment contract, and that the employer must put the changes in writing within one month of agreeing them.</li>
<li><b>It is a lasting change.</b> Acas says: "Flexible working arrangements can be changed in future, as long as both the employer and employee agree to it."</li>
</ul>

<h2>If the answer is no</h2>
<ul>
<li><b>Appeals:</b> GOV.UK says: "Employees no longer have a statutory right to an appeal but may still be able to appeal." Acas says employers should give employees the option to appeal as part of a reasonable procedure. Check your employer's policy.</li>
<li><b>A tribunal cannot overturn a no just because you disagree.</b> GOV.UK says: "Employees cannot complain to a tribunal just because their flexible working request was refused."</li>
<li><b>You can complain to a tribunal</b> if the employer did not handle the request in a reasonable manner, wrongly treated it as withdrawn, dismissed you or treated you poorly because of the request, or refused it based on incorrect facts (GOV.UK's list).</li>
<li><b>Time limit:</b> GOV.UK says an employee should usually complain to the tribunal within 6 months of hearing the decision, or of the date the employer should have responded. If the problem happened before 1 October 2026, it says the limit may be 3 months. Acas says you must notify Acas first. See our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
<li><b>Changed your mind?</b> GOV.UK says employees should tell their employer in writing if they want to withdraw their application.</li>
</ul>

<h2 id="planned">What is planned to change in autumn 2027</h2>
<p>These changes are <b>not in force yet</b>. They come from the Employment Rights Act 2025. The government's factsheet (updated 25 November 2026) says: "We intend that these changes will take effect in autumn 2027."</p>
<ul>
<li><b>A refusal will have to be reasonable.</b> The factsheet says "employers can only reject a flexible working request where it is reasonable to do so".</li>
<li><b>The employer will have to explain.</b> It must "state the reason or reasons for their decision" and "explain to the employee why their decision is reasonable".</li>
<li><b>A set process before a refusal.</b> Employers will have to "follow a specified process, to be set out in secondary legislation". That process has not been made into law yet.</li>
<li><b>The 8 business reasons stay.</b> Acas says the employer will have to state the reason or reasons "from a list of 8 acceptable reasons".</li>
<li><b>It stays a right to ask.</b> The factsheet says the government is keeping the approach of the existing legal framework.</li>
<li><b>The Acas Code is being looked at.</b> Acas is consulting on its Code of Practice on requests for flexible working. Its page says the consultation closes on 17 December 2026.</li>
</ul>
<p>We will update this page when the date and the process are confirmed.</p>

<h2>Carers and parents</h2>
<ul>
<li>A flexible working request is for a lasting change. For time off, see our guides to <a href="../carers-leave/">carer's leave</a>, <a href="../time-off-for-dependants/">time off for dependants</a> and <a href="../unpaid-parental-leave/">unpaid parental leave</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Every employee can ask from day one,</b> twice in any 12 months.</li>
<li><b>You have {FW["decision_months"]} months</b> from the date of the request to give a final decision, including any appeal, unless you both agree to longer. Put any extension in writing.</li>
<li><b>You must talk to the employee before refusing,</b> and a refusal must be for one or more of the 8 business reasons.</li>
<li><b>Put the decision in writing.</b> Acas says a refusal letter should set out the business reason or reasons and how the employee can appeal.</li>
<li><b>If you agree, put the change in writing</b> within 28 days (GOV.UK) or one month (Acas). Working to 28 days meets both.</li>
<li><b>Do not treat someone worse for asking.</b> Acas says employees are protected from unfair dismissal and detriment for statutory requests.</li>
<li><b>From autumn 2027, as planned,</b> you will also have to explain why a refusal is reasonable and follow a set process first. See <a href="#planned">what is planned to change</a>.</li>
<li>Thinking about the changes to dismissal rules? See <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Northern Ireland</h2>
<ul>
<li>GOV.UK says: "Flexible working rules are different in Northern Ireland". This page covers England, Scotland and Wales.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{FW_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{FW_NOT}
</ul>
"""
faq_fw = [
    ("Who can make a flexible working request?",
     "GOV.UK says all employees have the legal right to request flexible working, and can make a request from their first day in a job."),
    ("How many flexible working requests can I make in a year?",
     "GOV.UK says employees can make 2 applications for flexible working in any 12-month period. Acas says you can only have one live request with the same employer at a time."),
    ("How long does my employer have to decide on a flexible working request?",
     "GOV.UK says the employer must make a decision within 2 months of the request, or longer if agreed with the employee. Acas says the 2 months includes any appeal."),
    ("Can my employer refuse a flexible working request?",
     "Yes, but only for one or more of 8 business reasons, such as extra costs that will damage the business or not being able to meet customer demand. GOV.UK says the employer must discuss the request with the employee before refusing it."),
    ("What must a flexible working request include?",
     "GOV.UK says the application must include the date, a statement that it is a statutory request for flexible working, details of how the employee wants to work flexibly and when they want to start, and a statement saying if and when they have made a previous application."),
    ("Can I appeal if my flexible working request is refused?",
     "GOV.UK says employees no longer have a statutory right to an appeal but may still be able to appeal, and should check whether their employer offers an appeals process. Acas says employers should offer one as part of a reasonable procedure."),
    ("Can I take my employer to a tribunal over a refused request?",
     "GOV.UK says employees cannot complain to a tribunal just because the request was refused. They can if the employer did not handle it in a reasonable manner, wrongly treated it as withdrawn, dismissed or treated them poorly because of it, or refused it based on incorrect facts."),
    ("Are the flexible working rules changing in 2027?",
     "The government's factsheet says it intends changes to take effect in autumn 2027: employers will only be able to reject a request where it is reasonable to do so, and will have to explain why. These changes are not in force yet."),
]
FW_SOURCES = (
    f'<p>Sources: the GOV.UK guide to flexible working (<a href="{SRC["govuk_fw"]}" rel="noopener">overview</a>, '
    f'<a href="{SRC["govuk_fw_types"]}" rel="noopener">types</a>, <a href="{SRC["govuk_fw_applying"]}" rel="noopener">applying</a>, '
    f'<a href="{SRC["govuk_fw_after"]}" rel="noopener">after the application</a>, <a href="{SRC["govuk_fw_appeals"]}" rel="noopener">appeals</a>); '
    f'Acas on statutory flexible working requests (<a href="{SRC["acas_fw_right"]}" rel="noopener">the right to request</a>, '
    f'<a href="{SRC["acas_fw_request"]}" rel="noopener">making a request</a>, <a href="{SRC["acas_fw_considering"]}" rel="noopener">considering a request</a>, '
    f'<a href="{SRC["acas_fw_decision"]}" rel="noopener">making a decision</a>, <a href="{SRC["acas_fw_communicating"]}" rel="noopener">communicating the decision</a>, '
    f'<a href="{SRC["acas_fw_options"]}" rel="noopener">options for agreeing changes</a>, <a href="{SRC["acas_fw_appeals"]}" rel="noopener">appeals</a>, all last updated 14 January 2026); '
    f'the government\'s <a href="{SRC["govuk_fw_factsheet"]}" rel="noopener">factsheet on flexible working</a> (updated 25 November 2026) and its '
    f'<a href="{SRC["govuk_fw_response"]}" rel="noopener">response to the consultation</a>; and Acas on the '
    f'<a href="{SRC["acas_era"]}" rel="noopener">Employment Rights Act 2025</a> (last updated 25 November 2026). Checked on {FW_CHECKED}.</p>')
guide("flexible-working-request/",
      "Flexible working request: how to ask and the 8 reasons to refuse",
      "Plain-English guide to flexible working requests: a right to ask from day one, 2 requests a year, what a request must include, the 2-month limit, the 8 business reasons for refusal, what is planned to change in autumn 2027, and a tool for the dates.",
      g_fw, faq_fw, [], FLEX_JS, checked=FW_CHECKED, sources_html=FW_SOURCES)

# ---------- Time off for bereavement ----------
# How the tool counts (rules from GOV.UK's parental bereavement guide, see bereavement in facts.json):
#  - Parental bereavement leave must finish within 56 weeks of the death: shown as the date of death plus 56 x 7 days.
#  - The first 8 weeks (same-day notice) end on the date of death plus 8 x 7 days. After that, one week's notice.
#  - A week of leave is 7 days from its first day. Pay must be claimed within 28 days starting with that first day.
#  - The official pages do not say how these periods are counted to the day, and the result says so.
BV = facts["bereavement"]
BV_CHECKED = "1 December 2026"
BV_NOT = "\n".join(f"<li>{e(x)}</li>" for x in BV["official_pages_do_not_say"])
BV_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in BV["where_the_pages_differ"])
BEREAVE_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var WIN=__WIN__,FIRST=__FIRST__,CLAIM=__CLAIM__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('bout').innerHTML=h+'</div>';$('bout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
var COUNT='These dates are by our count. The official pages do not say how the periods are counted to the day, so leave a few days to spare.';
$('bgo').addEventListener('click',function(){
  var died=parseDay($('bdied').value),start=parseDay($('bstart').value),today=todayDay();
  if(!died){box('warn','Enter the date',['Enter the date the child died or was stillborn.']);return;}
  if(died>today){box('warn','That date is in the future',['Enter the date the child died or was stillborn.']);return;}
  var end=addDays(died,WIN*7),first=addDays(died,FIRST*7),items=[],cls='';
  items.push('<b>The leave must finish by '+nice(end)+', by our count.</b> GOV.UK says it must finish within '+WIN+' weeks of the date of the death or stillbirth.');
  if(start){
    if(start<died){box('warn','Check the first day of leave',['GOV.UK says the leave can start on or after the date of the death or stillbirth.']);return;}
    var last=addDays(start,6);
    if(last>end){cls='bad';items.push('<b>A week starting '+nice(start)+' would run past that date.</b> Pick an earlier week.');}
    else{
      if(start<=first)items.push('<b>Notice for a week starting '+nice(start)+':</b> this is in the first '+FIRST+' weeks, so tell your employer before you would normally start work on the first day of the leave. It does not have to be in writing.');
      else items.push('<b>Notice for a week starting '+nice(start)+':</b> this is after the first '+FIRST+' weeks, so give at least one week\\'s notice. By our count, tell your employer by '+nice(addDays(start,-7))+'. It does not have to be in writing.');
      items.push('<b>To get the pay for that week, claim by '+nice(addDays(start,CLAIM-1))+', by our count.</b> GOV.UK says to claim within '+CLAIM+' days, starting from the first day of the week you are claiming for. The claim is in writing: your name, the dates and the date of death.');
    }
  }else{
    items.push('<b>Until '+nice(first)+', by our count,</b> you can start a week of leave by telling your employer before your normal start time that day. After that, give at least one week\\'s notice.');
  }
  items.push('<b>2 weeks in all for each child,</b> in one block or as 2 separate weeks.');
  items.push('<b>Pay is separate.</b> The leave is a right from the first day in a job. The pay needs 26 weeks with your employer and average pay of at least £129 a week.');
  items.push(COUNT);
  box(cls,'Leave to be finished by '+nice(end),items);
});
})();
"""
BEREAVE_JS = (BEREAVE_JS.replace("__WIN__", str(BV["window_weeks"])).replace("__FIRST__", str(BV["first_weeks"])).replace("__CLAIM__", str(BV["claim_days"])))
g_bv = f"""
<h1>Time off work when someone dies: what the law gives you, and what is changing</h1>
<p class="lead">Today the law gives employees time off after a death in two cases only: when a dependant dies, and when a child under 18 dies or a baby is stillborn after 24 weeks. For anyone else it is up to the employer. A wider right to bereavement leave is due to start in April 2027. This page sets out what you can take now, what is paid, and what is planned, in plain English.</p>
<dl class="facts">
<div><dt>A dependant dies</dt><dd>A "reasonable" amount of time off. Unpaid by law</dd></div>
<div><dt>A child under 18 dies</dt><dd>{BV["pbl_weeks"]} weeks' leave, within {BV["window_weeks"]} weeks. Pay if you qualify</dd></div>
<div><dt>Anyone else</dt><dd>No legal right yet. Up to the employer</dd></div>
<div><dt>Planned</dt><dd>A new unpaid right, due in {BV["planned_from"]}</dd></div>
</dl>

<h2>If a dependant has died</h2>
<ul>
<li>Acas says: "An employee has the right to 'statutory time off for dependants' if a dependant dies."</li>
<li><b>Who is a dependant:</b> Acas lists a husband, wife, civil partner or partner, a child, a parent, a person who lives in your household, or a person who relies on you, such as an elderly neighbour.</li>
<li><b>How long:</b> Acas says the law "does not say how much time off someone can take. It says the amount should be 'reasonable'."</li>
<li><b>The funeral:</b> Acas says this includes leave to arrange or attend a funeral.</li>
<li><b>Pay:</b> Acas says there is no legal right for this time off to be paid, but some employers might offer pay.</li>
<li>For more on this right, see our <a href="../time-off-for-dependants/">guide to time off for dependants</a>.</li>
</ul>

<h2>If the person was not a dependant</h2>
<ul>
<li>Acas says: "There's no legal right to time off for a funeral if the person who died was not a dependant."</li>
<li><b>An employer can choose to give time off.</b> Acas says this might be called compassionate leave or special leave. Check your contract or staff handbook.</li>
<li><b>Other choices:</b> Acas lists paid holiday and unpaid leave.</li>
<li>Acas says employers should be compassionate towards a person's individual situation, for example when a friend dies.</li>
<li><b>This is due to change in {BV["planned_from"]}.</b> See <a href="#planned">what is planned</a> below.</li>
</ul>

<h2 id="child">If your child has died, or your baby was stillborn</h2>
<p>This is called parental bereavement leave. GOV.UK says it applies if "your child dies before they turn 18, or if you have a stillbirth after 24 weeks of pregnancy".</p>
<ul>
<li><b>{BV["pbl_weeks"]} weeks' leave, from day one.</b> GOV.UK says you can take "2 weeks' leave from the first day of your employment for each child who has died or was stillborn".</li>
<li><b>One block or two.</b> GOV.UK says: "You can take 2 weeks leave in one block or as 2 separate blocks of one week."</li>
<li><b>Within {BV["window_weeks"]} weeks.</b> The leave can start on or after the date of the death or stillbirth, and must finish within {BV["window_weeks"]} weeks of it.</li>
<li><b>Who can take it:</b> the child's parent (biological, adoptive, or the parent of a child born to a surrogate), the partner of the child's parent, or someone the child had been living with for 4 weeks in a row up to the death, who had day-to-day responsibility for them. GOV.UK's eligibility page has the full list.</li>
<li><b>No proof needed.</b> GOV.UK says: "You do not need to give proof of death or stillbirth".</li>
<li><b>Your rights are protected.</b> GOV.UK says your employment rights are protected during the leave, including pay rises, building up holiday and returning to work.</li>
</ul>

<div class="card" id="bereavement-tool">
<h2 style="margin-top:0">Work out the dates for parental bereavement leave</h2>
<label for="bdied">Date the child died or was stillborn</label>
<input type="date" id="bdied">
<label for="bstart">First day of a week of leave<span class="hint">Optional. Add it to see the notice to give and the day to claim pay by.</span></label>
<input type="date" id="bstart">
<button id="bgo" type="button">Show the dates</button>
<div id="bout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h3>The pay</h3>
<ul>
<li><b>How much:</b> GOV.UK says "£194.32 a week or 90% of your average weekly earnings (whichever is lower)".</li>
<li><b>Who gets it:</b> you must have been continuously employed by your employer for at least {BV["service_weeks"]} weeks up to the end of the week before the week of the death, earn on average at least £{BV["earnings"]} a week before tax over an 8-week period, and still be employed on the day the child dies or is stillborn.</li>
<li><b>Claim within {BV["claim_days"]} days,</b> starting from the first day of the week you are claiming for. The claim is in writing: your name, the dates you are claiming for and the date of death.</li>
<li>So a new starter gets the 2 weeks of leave, but may not get the pay.</li>
</ul>

<h3>Telling your employer</h3>
<ul>
<li><b>In the first {BV["first_weeks"]} weeks:</b> GOV.UK says you must give notice "before you would normally start work on the first day" of the leave.</li>
<li><b>From week 9 to week {BV["window_weeks"]}:</b> give at least one week's notice.</li>
<li><b>What to say:</b> the date of the death, when you want the leave to begin, and whether you are taking 1 or 2 weeks.</li>
<li><b>Not in writing.</b> GOV.UK says you do not need to give notice in writing. A phone call, voicemail, text or email will do.</li>
<li><b>Changing your mind:</b> in the first {BV["first_weeks"]} weeks, you can cancel up to the time you would normally start work on the first day of the leave. After that, cancel at least one week before it starts.</li>
</ul>

<h2>Stillbirth and miscarriage</h2>
<ul>
<li><b>After 24 weeks:</b> Acas says: "If a child is stillborn after 24 weeks of pregnancy, eligible parents are still entitled to maternity or paternity leave." It says both parents may also be entitled to 2 weeks of parental bereavement leave. See our <a href="../maternity-pay-calculator/">maternity</a> and <a href="../paternity-pay-calculator/">paternity</a> pages.</li>
<li><b>Before 24 weeks:</b> Acas says "there's no entitlement to statutory maternity, paternity or parental bereavement leave." This is due to change in {BV["planned_from"]}: see below.</li>
<li>Acas says: "You do not have to tell your employer you've had a miscarriage."</li>
<li><b>If you are not well enough to work,</b> Acas says you might get sick pay if you take sick leave. See our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a>.</li>
</ul>

<h2>If your child's other parent has died</h2>
<ul>
<li>A separate right gives a father or partner up to 52 weeks of leave if the child's mother or main adopter dies in the child's first year. See our <a href="../bereaved-partners-paternity-leave/">guide to bereaved partner's paternity leave</a>.</li>
</ul>

<h2 id="planned">What is planned for {BV["planned_from"]}</h2>
<p>This is <b>not in force yet</b>. It comes from the Employment Rights Act 2025. The government's factsheet (updated 23 November 2026) says: "The entitlement is due to come into force in April 2027."</p>
<ul>
<li><b>What it is:</b> the factsheet calls it "a day-one unpaid right to 2 weeks time off for employees to grieve the loss of a loved one, including pregnancy loss".</li>
<li><b>Who it covers:</b> the factsheet lists the death of a partner (living together or not), a parent (biological, adopted or step), an adult child (biological, adopted or step), a brother or sister (biological, adopted, step or half), and the same relationships for people raised in kinship care and for foster carers.</li>
<li><b>Pregnancy loss before 24 weeks:</b> the factsheet says leave will be available for "all types of pregnancy loss before 24 weeks", including terminations and IVF embryo transfer loss. It will be for parents, partners of the mother who expected to have responsibility for the child's upbringing, and intended parents in a surrogacy arrangement.</li>
<li><b>When it can be taken:</b> "within 56 weeks of the bereavement", and it can be taken as separate single days.</li>
<li><b>Notice:</b> as soon as reasonably practicable in the first 8 weeks, and one week's notice after that. The factsheet says: "Any form of notice is acceptable."</li>
<li><b>No evidence:</b> the factsheet says: "There are no evidence requirements for this entitlement."</li>
<li><b>Unpaid.</b> The factsheet says it is for employers to decide whether to give more time or to pay.</li>
</ul>
<p>The Acas page on the Act lists this under its April 2027 changes, and says that how most of the changes will be brought in is subject to government consultations. We will update this page when the start date is confirmed.</p>

<h2>Looking after yourself, and going back</h2>
<ul>
<li>Acas says: "It's best to let your employer know as soon as you can if you need time off work."</li>
<li>Acas says it is a good idea to talk to your employer before you return to work.</li>
<li><b>Religious and cultural practices:</b> Acas says not allowing someone to attend a religious ceremony after a death could be religion or belief discrimination.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Two rights apply now:</b> reasonable time off when an employee's dependant dies, and 2 weeks of parental bereavement leave from day one when a child under 18 dies or is stillborn after 24 weeks.</li>
<li><b>No proof.</b> GOV.UK says an employee does not need to give proof of death or stillbirth to take parental bereavement leave.</li>
<li><b>Parental bereavement pay</b> is £194.32 a week or 90% of average weekly earnings, whichever is lower, for employees with {BV["service_weeks"]} weeks' service who earn at least £{BV["earnings"]} a week on average.</li>
<li><b>Have a policy.</b> Acas says a bereavement policy should cover how much time off and pay workers are entitled to, and what happens if the person who died is not a child or dependant.</li>
<li><b>Fit the support to the person.</b> Acas says to consider personal circumstances, including different religious and cultural practices.</li>
<li><b>Plan for {BV["planned_from"]}.</b> The new unpaid bereavement leave is due then. Check your handbook against it when the date is confirmed.</li>
<li>Thinking about the changes to dismissal rules? See <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Northern Ireland</h2>
<ul>
<li>{e(BV["quotes"]["countries"])} This page covers England, Scotland and Wales.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{BV_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{BV_NOT}
</ul>
"""
faq_bv = [
    ("Am I entitled to time off work when someone dies?",
     "Acas says anyone with the legal status of employee has a legal right to time off if a dependant dies, or if their child is stillborn or dies under the age of 18. For anyone else there is currently no legal right, and it is up to the employer."),
    ("Is bereavement leave paid?",
     "Acas says there is no legal right to paid time off for bereavement, unless someone is eligible for parental bereavement pay when a child dies. Check your contract or your employer's policy."),
    ("How much time off can I take when a dependant dies?",
     "Acas says the law on time off for dependants does not say how much time off someone can take. It says the amount should be reasonable, and that it includes leave to arrange or attend a funeral."),
    ("What is parental bereavement leave?",
     "GOV.UK says it is 2 weeks' leave, from the first day of your employment, for each child who has died before they turn 18 or was stillborn after 24 weeks of pregnancy. It can be taken in one block or as 2 separate weeks, and must finish within 56 weeks."),
    ("How much is parental bereavement pay?",
     "GOV.UK says £194.32 a week or 90% of your average weekly earnings, whichever is lower. To get it you need at least 26 weeks with your employer and average pay of at least £129 a week."),
    ("Can I take time off for a grandparent's or friend's funeral?",
     "Acas says there is no legal right to time off for a funeral if the person who died was not a dependant. An employer can choose to offer compassionate or special leave, or you could use holiday or unpaid leave."),
    ("Is there leave after a miscarriage?",
     "Acas says that before 24 weeks of pregnancy there is no entitlement to statutory maternity, paternity or parental bereavement leave. The government's factsheet says a new unpaid right, due in April 2027, will cover pregnancy loss before 24 weeks."),
    ("Is bereavement leave changing in 2027?",
     "The government's factsheet says a new day-one unpaid right to 2 weeks of time off after the death of a partner, parent, adult child or sibling, including pregnancy loss, is due to come into force in April 2027. It is not in force yet."),
]
BV_SOURCES = (
    f'<p>Sources: the GOV.UK guide to Statutory Parental Bereavement Pay and Leave (<a href="{SRC["govuk_pbl"]}" rel="noopener">overview</a>, '
    f'<a href="{SRC["govuk_pbl_entitled"]}" rel="noopener">what you\'re entitled to</a>, <a href="{SRC["govuk_pbl_eligible"]}" rel="noopener">eligibility</a>, '
    f'<a href="{SRC["govuk_pbl_claim"]}" rel="noopener">how to claim</a>, <a href="{SRC["govuk_pbl_cancel"]}" rel="noopener">cancelling</a>); '
    f'Acas on time off work for bereavement (<a href="{SRC["acas_bereavement"]}" rel="noopener">leave and pay when someone dies</a>, '
    f'<a href="{SRC["acas_bereavement_child"]}" rel="noopener">after a child dies</a>, <a href="{SRC["acas_bereavement_stillbirth"]}" rel="noopener">stillbirth or miscarriage</a>, '
    f'<a href="{SRC["acas_bereavement_support"]}" rel="noopener">getting support</a>, <a href="{SRC["acas_bereavement_supporting"]}" rel="noopener">supporting someone</a>, '
    f'<a href="{SRC["acas_bereavement_policy"]}" rel="noopener">having a policy</a>, all last updated 28 April 2026); the government\'s '
    f'<a href="{SRC["govuk_paternity_factsheet"]}" rel="noopener">factsheet on bereavement, paternity and unpaid parental leave</a> (updated 23 November 2026); and Acas on the '
    f'<a href="{SRC["acas_era"]}" rel="noopener">Employment Rights Act 2025</a> (last updated 25 November 2026). Checked on {BV_CHECKED}.</p>')
guide("time-off-for-bereavement/",
      "Time off work for bereavement: your rights and the 2027 change",
      "Plain-English guide to time off work when someone dies: time off for a dependant, 2 weeks of parental bereavement leave and pay, miscarriage and stillbirth, the new bereavement leave due in April 2027, and a tool for the dates.",
      g_bv, faq_bv, [], BEREAVE_JS, checked=BV_CHECKED, sources_html=BV_SOURCES)

# ---------- Zero-hours contracts ----------
# No tool on this page: nothing in the rules read can be worked out from a date or a figure yet.
ZH = facts["zero_hours"]
ZH_CHECKED = "1 December 2026"
ZH_NOT = "\n".join(f"<li>{e(x)}</li>" for x in ZH["official_pages_do_not_say"])
ZH_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in ZH["where_the_pages_differ"])
g_zh = f"""
<h1>Zero-hours contracts: your rights now, and the guaranteed hours that are planned</h1>
<p class="lead">On a zero-hours contract the employer does not promise any work. You still have legal rights, and an employer cannot stop you working for someone else as well. New rights to guaranteed hours, to notice of shifts and to payment for cancelled shifts are in the Employment Rights Act 2025, but they are not in force and no start date has been announced. This page sets out both, in plain English.</p>
<dl class="facts">
<div><dt>Now</dt><dd>Statutory rights apply. "There are no exceptions"</dd></div>
<div><dt>Other jobs</dt><dd>An employer cannot ban you from working elsewhere</dd></div>
<div><dt>Planned</dt><dd>A right to be offered guaranteed hours</dd></div>
<div><dt>When</dt><dd>Not in force. No date announced</dd></div>
</dl>

<h2>What a zero-hours contract is</h2>
<ul>
<li>GOV.UK says it is "a term often used to describe a number of different types of casual agreements between employers and workers".</li>
<li>GOV.UK says: "The employer does not guarantee any work to workers on zero hours contracts."</li>
<li>GOV.UK's guidance does not cover people who are genuinely self-employed.</li>
</ul>

<h2>Your rights now</h2>
<ul>
<li>GOV.UK says: "Everyone on a zero hours contract should get statutory employment rights. There are no exceptions."</li>
<li><b>Worker or employee?</b> GOV.UK says someone on a zero hours contract could be a "worker" or an "employee", and that this could affect certain other rights. It gives redundancy pay as something an employee builds up.</li>
<li>Our pages set out some of the main rights: the <a href="../minimum-wage-checker/">minimum wage</a>, <a href="../holiday-entitlement-calculator/">paid holiday</a> when hours change from week to week, <a href="../holiday-pay-calculator/">holiday pay</a> and <a href="../statutory-sick-pay-calculator/">statutory sick pay</a>.</li>
<li>If you are an employee, see our <a href="../unfair-dismissal-checker/">unfair dismissal checker</a> for how long you need in the job.</li>
<li><b>Your terms in writing.</b> GOV.UK says an employer must give employees and workers a written statement of the main conditions of the job when they start work. See our page on the <a href="../written-statement-of-employment/">written statement</a>.</li>
</ul>

<h2>Working for someone else as well</h2>
<ul>
<li><b>A ban on other work is against the law.</b> Acas says employers must not use exclusivity clauses if a worker is on a zero-hours contract.</li>
<li>GOV.UK says this means "an employer cannot stop these workers from looking for or accepting additional work from another employer".</li>
<li><b>Low-paid contracts too.</b> Acas says the same goes for a worker whose average weekly income is at or below the lower earnings limit, and that: "The lower earnings limit is £{ZH["lel"]} per week."</li>
<li><b>You cannot be punished for it.</b> Acas says an employer must not treat a worker less favourably for working for more than one employer, or dismiss them for it, which "could be an unfair dismissal".</li>
<li><b>If your contract has such a clause:</b> Acas says "an employer cannot enforce a clause that is against the law", and that it is a good idea to raise it informally with the employer first.</li>
</ul>

<h2>Being offered work, and cancelled shifts</h2>
<ul>
<li><b>GOV.UK treats this as good practice today.</b> Under the heading "Offering work: best practice", GOV.UK says: "Employers should not cancel work at the last minute."</li>
<li>GOV.UK says a contract should make clear how work will be offered and whether the worker can turn work down, and what compensation there might be if the employer cancels work.</li>
<li>Read your contract: it should say whether you can turn down a shift.</li>
</ul>

<h2 id="planned">What is planned: guaranteed hours, notice and payment</h2>
<p>These rights are <b>not in force</b>. GOV.UK's guidance says: "The law regarding the new zero hours measures is not yet in force". Acas says: "The government has not announced when the zero-hours and low-hours contract changes will happen."</p>
<h3>An offer of guaranteed hours</h3>
<ul>
<li>The government's factsheet (updated 23 November 2026) says the Act will require employers to offer eligible workers guaranteed hours "reflecting the hours they regularly work over a reference period".</li>
<li><b>Who:</b> workers on zero hours, or with only a small number of guaranteed hours, "at or below an 'hours threshold' which will be set in regulations", who regularly work more than those hours.</li>
<li><b>You can say no.</b> The factsheet says people will be able to reject an offer "and remain on their current arrangement if they wish".</li>
<li><b>Enforcing it:</b> by a claim to an employment tribunal.</li>
</ul>
<h3>Reasonable notice of shifts</h3>
<ul>
<li>The factsheet says the Act will require employers to give eligible workers "reasonable notice of shifts and of changes to shifts".</li>
<li>Regulations will say how much notice is presumed reasonable. The factsheet says even very short notice could count as reasonable, depending on the circumstances.</li>
<li>It applies only to changes the employer makes, not ones the worker asks for.</li>
</ul>
<h3>Payment for cancelled shifts</h3>
<ul>
<li>The factsheet says the Act requires employers to make payments to workers if they cancel, reschedule or cut short a shift at short notice.</li>
<li>It says: "The amount of the payment and what constitutes 'short notice' will be set in regulations."</li>
<li>No payment is due where the worker asked for the change.</li>
</ul>
<h3>Agency workers and union agreements</h3>
<ul>
<li>The factsheet says the Act extends the right to a guaranteed hours offer to qualifying agency workers, and that by default the hirer will have to make the offer.</li>
<li>Agencies will be responsible for making short notice payments to agency workers, and will be able to get the money back from hirers.</li>
<li>Trade unions and employers will be able to agree "more tailored conditions than the law otherwise sets out" in a collective agreement.</li>
</ul>
<p>We will update this page when a start date and the figures are set.</p>

<h2>For employers</h2>
<ul>
<li><b>Zero-hours staff have statutory rights, with no exceptions.</b> Check whether each person is a worker or an employee.</li>
<li><b>Take out any clause that stops zero-hours staff working elsewhere.</b> It is against the law and cannot be enforced.</li>
<li><b>When they suit:</b> GOV.UK's examples are busy times of year, cover when permanent staff are unexpectedly off sick, and special events.</li>
<li><b>When they do not:</b> GOV.UK says zero hours contracts "may not be suitable where work is regular and predictable over a continuous period of time".</li>
<li><b>Other ways to cover the work:</b> GOV.UK lists offering overtime to permanent staff, recruiting part time or on a fixed term contract, annualised hours contracts, and using agency staff.</li>
<li><b>Do not cancel work at the last minute,</b> and say in the contract what happens if you do.</li>
<li><b>Plan ahead.</b> When the new rights start, you will have to offer guaranteed hours to eligible workers who regularly work more than their contract says. Keeping a record of hours worked now will make that easier.</li>
<li>Thinking about the changes to dismissal rules? See <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{ZH_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{ZH_NOT}
</ul>
"""
faq_zh = [
    ("What is a zero-hours contract?",
     "GOV.UK says it is a term often used to describe a number of different types of casual agreements between employers and workers, where the employer does not guarantee any work."),
    ("Do I have rights on a zero-hours contract?",
     "Yes. GOV.UK says everyone on a zero hours contract should get statutory employment rights, and that there are no exceptions. Whether you are a worker or an employee can affect some other rights."),
    ("Can my employer stop me working for someone else on a zero-hours contract?",
     "No. Acas says employers must not use exclusivity clauses if a worker is on a zero-hours contract, and must not treat them less favourably or dismiss them for working for more than one employer."),
    ("Do I get paid if my shift is cancelled at the last minute?",
     "GOV.UK's guidance treats this as best practice today: it says employers should not cancel work at the last minute, and that a contract should say what compensation there might be. The Employment Rights Act 2025 will require a payment for shifts cancelled at short notice, but that is not in force and the amount has not been set."),
    ("When do I get the right to guaranteed hours?",
     "Not yet. The government's factsheet says the Act will require employers to offer eligible workers guaranteed hours reflecting the hours they regularly work. Acas says the government has not announced when the changes will happen."),
    ("Will I have to accept guaranteed hours?",
     "No. The government's factsheet says people will be able to reject an offer of guaranteed hours and remain on their current arrangement if they wish."),
]
ZH_SOURCES = (
    f'<p>Sources: GOV.UK, <a href="{SRC["govuk_zh_guidance"]}" rel="noopener">Zero hours contracts: guidance for employers</a> (published 28 August 2026); '
    f'Acas on <a href="{SRC["acas_exclusivity"]}" rel="noopener">terms restricting a worker\'s actions</a> (last updated 1 July 2026); the government\'s '
    f'<a href="{SRC["govuk_zh_factsheet"]}" rel="noopener">factsheet on zero hours and similar contracts</a> (updated 23 November 2026); and Acas on the '
    f'<a href="{SRC["acas_era"]}" rel="noopener">Employment Rights Act 2025</a> (last updated 25 November 2026). Checked on {ZH_CHECKED}.</p>')
guide("zero-hours-contracts/",
      "Zero-hours contracts: your rights and planned guaranteed hours",
      "Plain-English guide to zero-hours contracts: the rights you have now, the ban on clauses that stop you working elsewhere, and the planned rights to guaranteed hours, notice of shifts and payment for cancelled shifts, which are not in force yet.",
      g_zh, faq_zh, [], "", checked=ZH_CHECKED, sources_html=ZH_SOURCES)

# ---------- Written statement of employment particulars ----------
# How the tool counts (rules from GOV.UK and the Acas guide, see written_statement in facts.json):
#  - The main statement is due on or before the first day of work.
#  - The rest is due within 2 months of the start, counted to the same day of the month.
#  - A change must be put in writing within 1 month of the change, counted the same way.
#  - Acas: a worker who started before 6 April 2020 does not have the right; an employee who started before then can ask,
#    and the employer then has 1 month.
#  - The official pages do not say how these periods are counted to the day, and the result says so.
WS = facts["written_statement"]
WS_CHECKED = "1 December 2026"
WS_NOT = "\n".join(f"<li>{e(x)}</li>" for x in WS["official_pages_do_not_say"])
WS_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in WS["where_the_pages_differ"])
WS_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var REST=__REST__,CHG=__CHG__,ASK=__ASK__,LEFT=__LEFT__,CUT=parseDay('__CUT__');
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('wout').innerHTML=h+'</div>';$('wout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
var COUNT='These dates are by our count, to the same day of the month. The official pages do not say how the periods are counted to the day, so leave a few days to spare.';
$('wgo').addEventListener('click',function(){
  var st=parseDay($('wstart').value),who=$('wwho').value,ch=parseDay($('wchange').value),t=todayDay(),items=[];
  if(!st){box('warn','Enter the start date',['Use the first day of work in this job.']);return;}
  if(ch&&ch<st){box('warn','Check the date of the change',['A change to the terms cannot be before the start date.']);return;}
  var chLine=ch?'<b>The change of '+nice(ch)+' must be put in writing by '+nice(addMonths(ch,CHG))+', by our count.</b> Acas says the employer must put a change in writing within 1 month of the change, for example in a letter or email.':'';
  var EMP='<b>If you are an employee,</b> Acas says you can ask your employer for a written statement that meets the new requirements. The employer must then provide it within '+ASK+' month. You must still be working for the employer, or be within '+LEFT+' months of your leaving date.';
  var WKR='<b>If you are a worker,</b> Acas says workers do not have the right to a written statement if they started the job before 6 April 2020. Workers who started a new contract after 6 April 2020 do have the right.';
  if(st<CUT){
    if(who==='employee'){items.push(EMP);if(chLine)items.push(chLine,COUNT);box('','You can ask for an up-to-date written statement',items);return;}
    if(who==='worker'){items.push(WKR,'Not sure whether you are a worker or an employee? GOV.UK has a guide to employment status, linked below.');box('warn','A job that started before 6 April 2020: workers do not have this right',items);return;}
    items.push('This job started before 6 April 2020. Acas sets out different rules for those jobs.',EMP,WKR);if(chLine)items.push(chLine,COUNT);
    box('warn','It depends whether you are an employee or a worker',items);return;
  }
  var rest=addMonths(st,REST);
  items.push('<b>The main statement is due on or before '+nice(st)+'.</b> GOV.UK says the employer must provide it on the first day of employment. Acas says on or before the first day of work.');
  items.push('<b>Also due that day:</b> information about sick pay and procedures, other paid leave and notice periods. GOV.UK says this can be in the main statement or in a separate document you can get to.');
  items.push('<b>The rest is due by '+nice(rest)+', by our count.</b> That is '+REST+' months from the start. It covers pensions, collective agreements, training that is not compulsory, and disciplinary and grievance procedures.');
  if(t>rest)items.push('<b>Both dates have passed.</b> If you have not had the statement, see "If you do not get one, or it is wrong" below.');
  else if(t>st)items.push('<b>The first day has passed.</b> If you have not had the main statement, Acas says it is a good idea to raise it informally first by talking with your employer.');
  if(chLine)items.push(chLine);
  items.push(COUNT);
  box('','Main statement due on or before '+nice(st),items);
});
})();
"""
WS_JS = (WS_JS.replace("__REST__", str(WS["rest_months"])).replace("__CHG__", str(WS["change_months"]))
         .replace("__ASK__", str(WS["ask_months"])).replace("__LEFT__", str(WS["left_months"])).replace("__CUT__", WS["worker_cut_off"]))
g_ws = f"""
<h1>Written statement of employment particulars: what you must get in writing on day one</h1>
<p class="lead">An employer must give employees and workers a written statement of the main terms of the job. The main part is due on or before the first day of work, and the rest within {WS["rest_months"]} months. This page sets out what must be in it, when each part is due and what to do if you do not get one, in plain English.</p>
<dl class="facts">
<div><dt>Who</dt><dd>Employees and workers</dd></div>
<div><dt>Main statement</dt><dd>On or before the first day of work</dd></div>
<div><dt>The rest</dt><dd>Within {WS["rest_months"]} months of the start</dd></div>
<div><dt>A change</dt><dd>In writing within {WS["change_months"]} month</dd></div>
</dl>

<div class="card" id="statement-tool">
<h2 style="margin-top:0">Work out when each part is due</h2>
<label for="wstart">First day of work in this job</label>
<input type="date" id="wstart">
<label for="wwho">Are you an employee or a worker?<span class="hint">This only matters for a job that started before 6 April 2020.</span></label>
<select id="wwho"><option value="notsure">Not sure</option><option value="employee">Employee</option><option value="worker">Worker</option></select>
<label for="wchange">Date a term of the job changed<span class="hint">Optional. For example, the day a pay rise or new hours started.</span></label>
<input type="date" id="wchange">
<button id="wgo" type="button">Show the dates</button>
<div id="wout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>Who must get one</h2>
<ul>
<li>GOV.UK says: "An employer must give employees and workers a document stating the main conditions of employment when they start work."</li>
<li><b>Its name.</b> GOV.UK says this is known as a "written statement of employment particulars".</li>
<li><b>Short jobs too.</b> Acas says: "Employers must provide a written statement no matter how long someone is employed for."</li>
<li><b>Agency workers.</b> Acas says agency workers have the same right to a written statement as other workers and employees.</li>
<li><b>Jobs that started before 6 April 2020.</b> Acas says workers who started before that date do not have the right. Employees who started before it can ask for a statement that meets the new requirements, and the employer must then provide it within {WS["ask_months"]} month. They must still be working for the employer or be within {WS["left_months"]} months of their leaving date.</li>
<li>Not sure whether you are an employee or a worker? GOV.UK has a guide to <a href="{SRC["govuk_employment_status"]}" rel="noopener">employment status</a>.</li>
</ul>

<h2>What must be in the main statement</h2>
<p>GOV.UK calls the main document the "principal statement". It says the employer must provide it on the first day of employment, and that it must include at least:</p>
<ul>
<li>the employer's name</li>
<li>your name, your job title or a description of the work, and your start date</li>
<li>how much you will be paid, and how often</li>
<li>your hours and days of work, and if and how they may vary. That includes whether you will have to work on Sundays, at night or do overtime</li>
<li>your holiday entitlement, and whether it includes public holidays</li>
<li>where you will work, and whether you might have to relocate</li>
<li>if you work in different places, where they are and what the employer's address is</li>
<li>how long the job is expected to last, and the end date if it is a fixed-term contract</li>
<li>how long any probation period is, and what its conditions are</li>
<li>any other benefits. GOV.UK's examples are childcare vouchers and lunch</li>
<li>training you must do, whether or not the employer pays for it</li>
<li><b>for employees only:</b> the date a previous job started, if it counts towards a period of continuous employment</li>
</ul>
<p>The Acas list is worded a little differently. It also names the employer's address, when you are paid as well as how often, how holiday pay is worked out if you leave, and benefits the employer may give but can choose not to.</p>
<p>Our pages can help you check some of these: <a href="../holiday-entitlement-calculator/">holiday entitlement</a>, the <a href="../minimum-wage-checker/">minimum wage</a>, <a href="../probation-period-rules/">probation periods</a> and <a href="../zero-hours-contracts/">zero-hours contracts</a>.</p>

<h2>Also due on the first day</h2>
<p>GOV.UK says that on the first day the employer must also give information about:</p>
<ul>
<li>sick pay and procedures</li>
<li>other paid leave, for example maternity leave and paternity leave</li>
<li>notice periods</li>
</ul>
<p>GOV.UK says the employer can put this in the main statement or in a separate document. A separate document must be something you have "reasonable access to, such as on the employer's intranet". Acas says that if sick leave and pay or other paid leave are not in the document, the employer must state where to find them.</p>
<p>See our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a> and <a href="../notice-period-calculator/">notice period calculator</a> for the legal minimums.</p>

<h2>What can follow within {WS["rest_months"]} months</h2>
<p>GOV.UK calls this the "wider written statement". It must be given within {WS["rest_months"]} months of the start of employment, and must include information about:</p>
<ul>
<li>pensions and pension schemes</li>
<li>collective agreements. Acas describes these as terms and conditions that apply to other employees too</li>
<li>any other right to training that is not compulsory</li>
<li>disciplinary and grievance procedures</li>
</ul>
<p>Acas says employers can give these terms in "instalments", which do not have to be given at the same time, but all of them must be provided no later than {WS["rest_months"]} months after the start.</p>

<h2>If you will work outside the UK</h2>
<p>GOV.UK says that if you have to work outside the UK for more than a month, the main statement must also include:</p>
<ul>
<li>how long you will be abroad</li>
<li>what currency you will be paid in</li>
<li>what additional pay or benefits you will get</li>
<li>terms relating to your return to the UK</li>
</ul>

<h2>It is not the whole contract</h2>
<ul>
<li>GOV.UK says of the written statement: "It is not an employment contract."</li>
<li>Acas says: "Many people think this document is the employment contract. However legally the contract is much broader than the written statement."</li>
<li>Acas says a written statement summarises the main terms of employment, such as pay and working hours.</li>
</ul>

<h2>When something changes</h2>
<ul>
<li>GOV.UK says employers must tell employees or workers about any changes to the written statement, and: "They must do this within one month of making the change."</li>
<li>For when an employer can change your terms at all, see our page on <a href="../changes-to-employment-contract/">changes to your employment contract</a>.</li>
<li>Acas says: "By law, the employer must put a change in writing within 1 month of the change."</li>
<li><b>How:</b> Acas says, for example, they might send a letter or email. The employer might choose to update and resend the whole statement, but does not have to.</li>
</ul>

<h2 id="problems">If you do not get one, or it is wrong</h2>
<ul>
<li><b>Talk to your employer first.</b> GOV.UK's first step is to try to solve the problem with the employer informally. Acas says it is a good idea to do this by talking with your employer.</li>
<li><b>Then a grievance.</b> Both say the next step is a grievance, which Acas describes as a formal complaint to your employer.</li>
<li><b>A tribunal as a last resort.</b> GOV.UK says: "The tribunal will decide what the employment particulars in the statement should have been."</li>
<li><b>Compensation only comes with another claim.</b> GOV.UK says that if someone wins a case about another issue, the tribunal may award compensation if there has been a problem with their written statement as well. Acas gives unfair dismissal as an example of the other claim.</li>
<li><b>How much:</b> GOV.UK says: "Compensation can be up to {WS["max_weeks_pay"]} weeks' pay although there's a limit on how much a tribunal will award for a week's pay."</li>
<li>Neither page gives a time limit for this kind of claim. Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> works out the usual time limit for most tribunal claims.</li>
</ul>

<h2 id="planned">What is planned</h2>
<ul>
<li>Neither guide to written statements mentions a planned change.</li>
<li>Separately, Acas's page on the Employment Rights Act 2025 says that from 1 January 2027 employers will have a duty to tell workers about their right to join a trade union. That is planned, not in force today, and the pages we read do not say how employers will have to do it.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Have the main statement ready before the first day.</b> It is due on or before the day someone starts, for workers as well as employees, however short the job.</li>
<li><b>Say where the rest is.</b> If sick pay, other paid leave, pensions or training are set out somewhere else, the statement must say where to find them.</li>
<li><b>Send the rest within {WS["rest_months"]} months.</b> It can go in instalments.</li>
<li><b>Write the probation terms into it.</b> The statement must say how long any probation period is and what its conditions are. See <a href="../probation-period-rules/">probation periods</a> and <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
<li><b>Put every change in writing within {WS["change_months"]} month.</b> Acas gives a letter or an email as examples.</li>
<li><b>Getting it wrong can add to a tribunal award.</b> Where a person wins another claim, GOV.UK says compensation for a problem with the statement can be up to {WS["max_weeks_pay"]} weeks' pay.</li>
<li>The disciplinary and grievance procedures must be in it within {WS["rest_months"]} months. Our guide to <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a> sets out the steps in the Acas Code.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{WS_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{WS_NOT}
</ul>
"""
faq_ws = [
    ("What is a written statement of employment particulars?",
     "GOV.UK says it is a document stating the main conditions of employment, which an employer must give employees and workers when they start work. GOV.UK says it is not an employment contract."),
    ("When must my employer give me a written statement?",
     "GOV.UK says the employer must provide the main part, the principal statement, on the first day of employment, and the wider written statement within 2 months of the start. Acas says the principal statement is due on or before the first day of work."),
    ("Do workers get a written statement, or only employees?",
     "Both. GOV.UK says an employer must give it to employees and workers. Acas says workers who started their job before 6 April 2020 do not have the right, and that agency workers have the same right as other workers and employees."),
    ("What must a written statement include?",
     "GOV.UK says the principal statement must include at least the employer's name, your name, job title or a description of the work and start date, pay and how often it is paid, hours and days of work, holiday entitlement, where you will work, how long the job is expected to last, any probation period, other benefits and training you must do."),
    ("What if my employer changes my terms?",
     "GOV.UK says employers must tell employees or workers about any changes to the written statement within one month of making the change. Acas says the employer must put a change in writing within 1 month, for example in a letter or email."),
    ("What can I do if I have not been given a written statement?",
     "GOV.UK says to try to solve it with the employer informally first, then raise a grievance, and take a case to an employment tribunal as a last resort. It says compensation can be up to 4 weeks' pay, and that it may be awarded where the person wins a case about another issue as well."),
]
WS_SOURCES = (
    f'<p>Sources: GOV.UK on the <a href="{SRC["govuk_ws"]}" rel="noopener">written statement of employment particulars</a> and '
    f'<a href="{SRC["govuk_ws_problems"]}" rel="noopener">problems with a written statement</a> (no date shown on either page); '
    f'the Acas guide to written statements: <a href="{SRC["acas_ws"]}" rel="noopener">the right to a written statement</a>, '
    f'<a href="{SRC["acas_ws_when"]}" rel="noopener">when someone must get their statement</a>, '
    f'<a href="{SRC["acas_ws_include"]}" rel="noopener">what must be included</a> and '
    f'<a href="{SRC["acas_ws_changing"]}" rel="noopener">changing written terms</a> (each last updated 24 July 2025); and Acas on the '
    f'<a href="{SRC["acas_era"]}" rel="noopener">Employment Rights Act 2025</a> (last updated 25 November 2026). Checked on {WS_CHECKED}.</p>')
guide("written-statement-of-employment/",
      "Written statement of employment: what you must get on day one",
      "Plain-English guide to the written statement of employment particulars: who must get one, what must be in it on the first day, what can follow within 2 months, changes, and what to do if you do not get one. With a tool that works out the dates.",
      g_ws, faq_ws, [], WS_JS, checked=WS_CHECKED, sources_html=WS_SOURCES)

# ---------- The right to be accompanied ----------
# How the tool counts (Employment Relations Act 1999, sections 10 and 13, see accompanied in facts.json):
#  - If the chosen companion cannot make the time the employer proposed, the worker can propose another time, which must be
#    reasonable and fall before the end of 5 working days beginning with the first working day after the day proposed.
#  - A working day is not a Saturday, a Sunday, Christmas Day, Good Friday or a bank holiday. The tool leaves out weekends and
#    Christmas Day only, and says so: a bank holiday or Good Friday in the period makes the last day later, never earlier.
RA = facts["accompanied"]
RA_CHECKED = "1 December 2026"
RA_NOT = "\n".join(f"<li>{e(x)}</li>" for x in RA["official_pages_do_not_say"])
RA_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in RA["where_the_pages_differ"])
RA_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var DAYS=__DAYS__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('aout').innerHTML=h+'</div>';$('aout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function isWork(d){var w=d.getUTCDay();if(w===0||w===6)return false;return !(d.getUTCMonth()===11&&d.getUTCDate()===25);}
function lastDay(d){var n=0,x=d;while(n<DAYS){x=addDays(x,1);if(isWork(x))n++;}return x;}
var WHO='<b>Who can come:</b> someone you work with, a trade union representative your union has certified, or an official employed by a trade union. Your employer must agree to a companion from that list.';
var ASK='<b>Ask first.</b> Tell your employer who your companion is and give enough notice. The Acas Code says a request does not have to be in writing.';
var DO='<b>What they can do:</b> put your case, sum it up, respond for you to views expressed, and talk with you during the meeting. The employer does not have to let them answer questions for you.';
$('ago').addEventListener('click',function(){
  var k=$('akind').value,d=parseDay($('adate').value),items=[];
  if(k==='investigation'){box('warn','No legal right at a disciplinary investigation meeting',['Acas says: "In a disciplinary investigation meeting, there is no legal right to be accompanied. But it\\'s good practice for employers to allow it."','The Acas Code says such a right may be allowed under an employer\\'s own procedure, so check yours and ask.','If the matter goes on to a formal hearing, the legal right applies there.']);return;}
  if(k==='probation'){box('warn','It depends on what the meeting could lead to',['Acas says employees have a right to ask to be accompanied to meetings that could result in dismissal.','Acas says the right might not apply to some or all probation review meetings, but employers can offer it if they want to.','See our page on <a href="../probation-period-rules/">probation periods</a>.']);return;}
  if(k==='flexible'){box('warn','No legal right at a flexible working meeting',['Acas says: "There\\'s no legal right to be accompanied to a flexible working request meeting." It says an employer should allow it if the employee makes a reasonable request.','See our page on <a href="../flexible-working-request/">flexible working requests</a>.']);return;}
  if(k==='informal'){box('warn','The legal right is tied to formal hearings',['The law covers a hearing that could result in a formal warning or some other action by your employer.','The Acas guide says that if it becomes apparent that formal disciplinary action may be needed, this should be dealt with at a formal hearing, where the right to be accompanied applies.','You can still ask. An employer can agree to a companion at any meeting.']);return;}
  var big='Yes, you can bring a companion';
  if(k==='hearing')items.push('<b>The law covers this.</b> A disciplinary hearing is one that could result in a formal warning or some other action by your employer.');
  if(k==='appeal')items.push('<b>The law covers this.</b> Acas says an employee or worker can bring a companion to both disciplinary and grievance appeal hearings.');
  if(k==='grievance'||k==='gappeal'){big='Yes, if the grievance is about a duty your employer owes you';items.push('<b>The law covers a grievance hearing about a duty your employer owes you.</b> Acas says the right applies when the grievance is about an employer breaching a legal or contractual duty.','If the employer is unsure whether the right applies, Acas says it is good practice to allow a companion.');}
  items.push(WHO,ASK,DO);
  if(d){var l=lastDay(d);
    items.push('<b>If your companion cannot make '+nice(d)+', you can propose another time up to the end of '+nice(l)+', by our count.</b> The law says the employer must then postpone to the time you propose, if it is reasonable and falls within '+DAYS+' working days beginning with the first working day after the day the employer proposed.');
    items.push('We counted Monday to Friday and left out Christmas Day. Good Friday and bank holidays are not working days either, so if one falls in that time the last day is later than the one shown.');}
  else items.push('<b>If your companion cannot make the date,</b> enter the date above to see how far you can ask to move the meeting.');
  box('',big,items);
});
})();
"""
RA_JS = RA_JS.replace("__DAYS__", str(RA["working_days"]))
g_ra = f"""
<h1>Right to be accompanied: bringing someone to a disciplinary or grievance meeting</h1>
<p class="lead">If your employer calls you to a disciplinary hearing or a grievance hearing, the law lets you bring a companion: someone you work with, or a trade union representative or official. If they cannot make the date, you can ask to move the meeting by up to {RA["working_days"]} working days. This page sets out who can come, what they can do and what happens if your employer says no, in plain English.</p>
<dl class="facts">
<div><dt>Who</dt><dd>Employees and workers, including agency workers</dd></div>
<div><dt>Which meetings</dt><dd>Disciplinary and grievance hearings, and appeals</dd></div>
<div><dt>Companion</dt><dd>A colleague, or a trade union representative or official</dd></div>
<div><dt>Moving the date</dt><dd>Up to {RA["working_days"]} working days if your companion cannot come</dd></div>
</dl>

<div class="card" id="companion-tool">
<h2 style="margin-top:0">Can I bring someone, and can I move the date?</h2>
<label for="akind">What kind of meeting is it?</label>
<select id="akind">
<option value="hearing">Disciplinary hearing</option>
<option value="appeal">Appeal against a disciplinary decision</option>
<option value="grievance">Grievance meeting</option>
<option value="gappeal">Appeal against a grievance decision</option>
<option value="investigation">Disciplinary investigation meeting</option>
<option value="probation">Probation review meeting</option>
<option value="flexible">Meeting about a flexible working request</option>
<option value="informal">Informal chat with a manager</option>
</select>
<label for="adate">Date your employer has set for the meeting<span class="hint">Optional. Shows how far you can ask to move it if your companion cannot come.</span></label>
<input type="date" id="adate">
<button id="ago" type="button">Show my answer</button>
<div id="aout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>Who has the right</h2>
<ul>
<li>Acas says: "By law, an employee or worker has 'the right to be accompanied' at a disciplinary hearing."</li>
<li>GOV.UK says: "You have the right to take someone with you to a disciplinary hearing, but you must tell your employer about this first."</li>
<li><b>Agency workers and home workers too.</b> The Employment Relations Act 1999 says "worker" includes an agency worker and a home worker.</li>
<li><b>From day one.</b> The Act does not set a minimum time in the job for this right.</li>
<li><b>Not covered:</b> the Act leaves out members of the armed forces and people employed by the security and intelligence services.</li>
</ul>

<h2>Which meetings</h2>
<ul>
<li><b>A disciplinary hearing.</b> The Act defines this as a hearing that could result in a formal warning, in "some other action" by the employer, or in a warning or other action being confirmed.</li>
<li><b>A grievance hearing.</b> The Act defines this as a hearing "which concerns the performance of a duty by an employer in relation to a worker". Acas says the right applies when the grievance is about an employer breaching a legal or contractual duty.</li>
<li><b>Appeals.</b> Acas says an employee or worker can bring a companion "to both disciplinary and grievance appeal hearings".</li>
<li>See also our page on <a href="../raise-a-grievance-at-work/">raising a grievance at work</a>.</li>
<li><b>Not a disciplinary investigation meeting.</b> Acas says: "In a disciplinary investigation meeting, there is no legal right to be accompanied. But it's good practice for employers to allow it."</li>
<li><b>If you have been suspended</b> while your employer investigates, see our page on <a href="../suspended-from-work/">being suspended from work</a>.</li>
<li>The Acas Code says such a right "may be allowed under an employer's own procedure". Read your employer's procedure, and ask.</li>
</ul>

<h2>Who your companion can be</h2>
<ul>
<li><b>Someone you work with.</b> The Act says "another of the employer's workers".</li>
<li><b>A trade union representative.</b> The Act says the union must have certified in writing that they have experience of, or training in, acting as a companion.</li>
<li><b>An official employed by a trade union.</b></li>
<li><b>You choose.</b> The Act says the employer must permit one companion "chosen by the worker". The Acas Code says employers must agree to a companion from one of these categories.</li>
<li><b>Someone else, if the employer agrees.</b> GOV.UK says that if a colleague cannot go with you and you are not in the union, you can ask to bring a family member or a Citizens Advice worker, but: "your employer does not have to agree to this unless your employment contract says they must". Acas gives a partner or a legal representative as examples an employer might allow.</li>
<li><b>If you are disabled.</b> Acas says the employer must make reasonable adjustments. Its examples are a support worker, or someone with knowledge of the disability and its effects.</li>
</ul>

<h2>How to ask</h2>
<ul>
<li>The right depends on a reasonable request. The Act says it applies where a worker "reasonably requests to be accompanied at the hearing".</li>
<li>Acas says to tell the employer the companion's name, and whether they are someone you work with or a trade union representative.</li>
<li><b>It does not have to be in writing.</b> The Acas Code says a request "does not have to be in writing or within a certain time frame", but the worker should give the employer enough time to deal with the companion's attendance.</li>
<li>For an appeal, Acas says to tell your employer "as soon as possible who you want to be your companion".</li>
</ul>

<h2>What a companion can and cannot do</h2>
<ul>
<li><b>Can:</b> the Act says the employer must let the companion put the worker's case, sum up that case, respond on the worker's behalf to any view expressed, and confer with the worker during the hearing.</li>
<li>Acas says the companion can also take notes.</li>
<li><b>Answering questions for you:</b> the Act says the employer does not have to let the companion answer questions on the worker's behalf. Acas says the employer might agree to it, but "this is not a legal requirement".</li>
<li><b>Cannot:</b> speak at the hearing if you say you do not want them to, or stop the employer from explaining its case.</li>
</ul>

<h2 id="moving">If your companion cannot make the date</h2>
<ul>
<li>The Act says that if your chosen companion will not be available at the time the employer proposes, and you propose another time, the employer "must postpone the hearing to the time proposed by the worker".</li>
<li><b>Two conditions.</b> The time you propose must be reasonable, and it must fall before the end of {RA["working_days"]} working days, beginning with the first working day after the day the employer proposed.</li>
<li><b>Working days.</b> The Act does not count Saturdays, Sundays, Christmas Day, Good Friday or bank holidays.</li>
<li>The tool above works out the last day for you.</li>
</ul>

<h2>Protection for you and your companion</h2>
<ul>
<li><b>No punishment for asking.</b> The Act gives a worker the right "not to be subjected to any detriment" for using, or trying to use, the right to be accompanied.</li>
<li><b>The companion is protected too.</b> The same goes for a worker who accompanies, or tries to accompany, another worker. GOV.UK says: "Your companion cannot be disciplined for supporting you."</li>
<li><b>Dismissal for this reason is unfair,</b> and the Act says the qualifying period does not apply. So it does not matter how long you have been in the job. For other dismissals, see our <a href="../unfair-dismissal-checker/">unfair dismissal checker</a>.</li>
<li><b>Time off for a colleague.</b> The Act says the employer must let a worker take time off during working hours to accompany another of the employer's workers.</li>
</ul>

<h2 id="refused">If your employer says no</h2>
<ul>
<li>The Act says a worker can complain to an employment tribunal that the employer "has failed, or threatened to fail," to allow a companion, to let them take part, or to postpone the hearing.</li>
<li><b>Time limit.</b> The Act says the complaint must be made within {RA["claim_months"]} months, beginning with the date of the failure or threat. That has been the wording since 1 October 2026. Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> covers telling Acas before a claim.</li>
<li><b>Compensation.</b> If the complaint succeeds, the tribunal must order compensation "of an amount not exceeding two weeks' pay". There is a legal cap on a week's pay.</li>
<li><b>It can also count in another claim.</b> The Acas Code says tribunals take the Code into account, and can adjust awards by up to {RA["code_uplift_percent"]} per cent where someone has unreasonably failed to follow it.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Say it in the invitation.</b> The Acas guide says the notice of a meeting should "advise of the right to be accompanied at the meeting".</li>
<li><b>Agree to a companion from the three categories.</b> You cannot pick the companion for the worker.</li>
<li><b>Move the meeting if the companion cannot come</b> and the worker proposes a reasonable time within {RA["working_days"]} working days.</li>
<li><b>Let the companion take part:</b> put the case, sum up, respond to views expressed and confer with the worker.</li>
<li><b>Let a colleague have the time off</b> during working hours to act as a companion.</li>
<li><b>Never treat anyone worse for asking, or for being a companion.</b> A dismissal for that reason is unfair from the first day in the job.</li>
<li><b>Investigation meetings:</b> there is no legal right, but Acas says it is good practice to allow a companion.</li>
<li>Our guide to <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a> sets out the rest of the steps in the Acas Code. If you have new starters, see <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{RA_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{RA_NOT}
</ul>
"""
faq_ra = [
    ("Can I bring someone to a disciplinary hearing?",
     "Yes. Acas says that by law an employee or worker has the right to be accompanied at a disciplinary hearing. GOV.UK says you must tell your employer about this first."),
    ("Who can I bring to a disciplinary or grievance meeting?",
     "The Employment Relations Act 1999 lists another of the employer's workers, a trade union official certified by the union as a companion, or an official employed by a trade union. GOV.UK says you can ask to bring a family member or a Citizens Advice worker, but the employer does not have to agree unless your contract says they must."),
    ("Can my companion speak for me?",
     "Partly. The Act says the employer must let the companion put your case, sum it up, respond on your behalf to any view expressed and confer with you. It does not have to let them answer questions on your behalf."),
    ("What if my companion cannot come on the day?",
     "The Act says the employer must postpone the hearing to a time you propose, if that time is reasonable and falls within 5 working days beginning with the first working day after the day the employer proposed."),
    ("Do I have the right to be accompanied at an investigation meeting?",
     "Acas says there is no legal right to be accompanied in a disciplinary investigation meeting, but that it is good practice for employers to allow it. The Acas Code says an employer's own procedure may allow it."),
    ("What can I do if my employer refuses to let me bring a companion?",
     "The Act says a worker can complain to an employment tribunal within 6 months of the failure or threat. If the complaint succeeds, the tribunal must order compensation of an amount not exceeding two weeks' pay."),
]
RA_SOURCES = (
    f'<p>Sources: the <a href="{SRC["leg_era1999_hearings"]}" rel="noopener">Employment Relations Act 1999, sections 10 to 15</a> (latest revised version on legislation.gov.uk); '
    f'Acas on <a href="{SRC["acas_disc_hearing"]}" rel="noopener">the disciplinary hearing</a> (last updated 4 December 2025), '
    f'<a href="{SRC["acas_grievance_meeting"]}" rel="noopener">the grievance meeting</a> (21 May 2024), '
    f'<a href="{SRC["acas_investigation_meetings"]}" rel="noopener">investigation meetings</a> (24 June 2026) and '
    f'<a href="{SRC["acas_appeal_hearing"]}" rel="noopener">preparing for an appeal hearing</a> (14 August 2024); the '
    f'<a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice</a> (published 11 March 2015); the Acas guide '
    f'<a href="{SRC["acas_guide_pdf"]}" rel="noopener">Discipline and grievances at work</a> (July 2020, first 21 pages); and GOV.UK on '
    f'<a href="{SRC["govuk_disc_hearings"]}" rel="noopener">disciplinary hearings</a> and '
    f'<a href="{SRC["govuk_disc_how"]}" rel="noopener">how disciplinary procedures work</a> (no date shown). Checked on {RA_CHECKED}.</p>')
guide("right-to-be-accompanied/",
      "Right to be accompanied at a disciplinary or grievance meeting",
      "Plain-English guide to the right to be accompanied: which meetings it covers, who your companion can be, what they can do, moving the date by up to 5 working days, and what happens if an employer says no. With a tool that works out the last day.",
      g_ra, faq_ra, [], RA_JS, checked=RA_CHECKED, sources_html=RA_SOURCES)

# ---------- Payslips and deductions from pay ----------
# How the tool counts (GOV.UK and Acas, see payslips in facts.json):
#  - For a till or stock shortage in shop work, an employer cannot take more than 10% of gross pay in one pay period.
#    GOV.UK's example: a £50 shortfall and £250 gross a week means £25 a week at most.
#  - The limit does not apply to final pay when someone leaves.
#  - The 10% is rounded down to the penny, so the tool never shows more than the limit.
PS = facts["payslips"]
PS_CHECKED = "1 December 2026"
PS_NOT = "\n".join(f"<li>{e(x)}</li>" for x in PS["official_pages_do_not_say"])
PS_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in PS["where_the_pages_differ"])
PS_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var PCT=__PCT__,MONTHS=__MONTHS__;
function money(p){return '£'+(p/100).toFixed(2);}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('pout').innerHTML=h+'</div>';$('pout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
$('pgo').addEventListener('click',function(){
  var g=parseFloat($('pgross').value),s=parseFloat($('pshort').value),fin=$('pfinal').checked;
  if(!(g>0)){box('warn','Enter your pay before tax for this pay period',['Use the gross pay figure on your payslip.']);return;}
  if(!(s>0)){box('warn','Enter the shortage your employer says you owe',[]);return;}
  var gp=Math.round(g*100),sp=Math.round(s*100),cap=Math.floor(gp*PCT/100),items=[];
  var RULES='<b>Only if your contract allows it.</b> Acas says the employer must let you know in writing that you owe the money, and must claim it back within '+MONTHS+' months of finding the shortage.';
  if(fin){
    items.push('<b>The '+PCT+'% limit does not apply to final pay.</b> GOV.UK says that if you leave your job, the employer can take the full amount owed from your final pay.',RULES,'This is about shop work only. For other deductions, see the lists below.');
    box('warn','Up to '+money(sp)+' can be taken from your final pay',items);return;
  }
  if(cap<1){box('warn','Check the pay figure',['Enter your pay before tax for the whole week or month, in pounds.']);return;}
  var take=Math.min(cap,sp),periods=Math.ceil(sp/cap);
  items.push('<b>'+PCT+'% of '+money(gp)+' is '+money(cap)+'.</b> GOV.UK says an employer cannot take more than '+PCT+'% from your gross pay each pay period to cover any shortfalls.');
  if(sp>cap)items.push('<b>The rest has to wait.</b> At this rate of pay it would take '+periods+' pay periods to cover '+money(sp)+'. The limit is worked out again from your gross pay each time.');
  else items.push('The whole '+money(sp)+' is within the limit, so it can be taken in one go.');
  items.push(RULES,'This is about shop work only. For other deductions, see the lists below.');
  box('','No more than '+money(take)+' this pay period',items);
});
})();
"""
PS_JS = PS_JS.replace("__PCT__", str(PS["retail_percent"])).replace("__MONTHS__", str(PS["retail_months"]))
g_ps = f"""
<h1>Payslips and deductions from pay: what must be shown, and what an employer can take</h1>
<p class="lead">Employees and workers must get a payslip on or before payday, and it must show pay before and after deductions. An employer can only take money from pay in a short list of cases. This page sets out what a payslip must show, when money can be taken, the {PS["retail_percent"]}% limit in shop work and what to do about a deduction that is wrong, in plain English.</p>
<dl class="facts">
<div><dt>Who gets a payslip</dt><dd>Employees and workers</dd></div>
<div><dt>When</dt><dd>On or before payday</dd></div>
<div><dt>It must show</dt><dd>Pay before and after deductions</dd></div>
<div><dt>Shop shortages</dt><dd>No more than {PS["retail_percent"]}% of gross pay each pay period</dd></div>
</dl>

<div class="card" id="shortage-tool">
<h2 style="margin-top:0">Shop work: how much can be taken for a till or stock shortage?</h2>
<label for="pgross">Your pay before tax for this pay period, in pounds<span class="hint">The gross pay on your payslip, for the week or the month.</span></label>
<input type="number" id="pgross" min="0" step="0.01" inputmode="decimal">
<label for="pshort">The shortage your employer says you owe, in pounds</label>
<input type="number" id="pshort" min="0" step="0.01" inputmode="decimal">
<label style="display:flex;gap:.5rem;align-items:center"><input type="checkbox" id="pfinal" style="width:auto"> This is my final pay, because I am leaving the job</label>
<button id="pgo" type="button">Show the limit</button>
<div id="pout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>Who must get a payslip</h2>
<ul>
<li>GOV.UK says: "Your employer must provide you with a payslip."</li>
<li><b>Workers too, from the first payday.</b> Acas says employers must give all their employees and workers payslips from their first payday. That includes people on <a href="../zero-hours-contracts/">zero-hours contracts</a> and agency workers, who get payslips from their agency.</li>
<li><b>When:</b> GOV.UK says: "Payslips must be provided on or before payday."</li>
<li><b>Not by law:</b> GOV.UK says an employer does not have to give a payslip to someone who is not an employee or worker, such as a contractor or freelancer, or to someone in the police service, a merchant seaman, or a master or crew member working in share fishing. Acas adds the armed forces, and says these groups often get payslips through other arrangements.</li>
</ul>

<h2>What a payslip must show</h2>
<p>GOV.UK says your payslip must show:</p>
<ul>
<li>your earnings before and after any deductions</li>
<li>the amount of any deductions that may change each time you are paid, for example tax and National Insurance</li>
<li>the number of hours you worked, if your pay varies depending on time worked</li>
</ul>
<p>Acas's list also has a breakdown of how the wages will be paid if more than one payment method is used, and the amounts of any fixed deductions.</p>
<p><b>It may also show</b> your National Insurance number and tax code, your rate of pay, and the total pay and deductions so far in the tax year. GOV.UK's guide for employers says payslips "can" include these.</p>

<h2>Hours on the payslip</h2>
<ul>
<li>Acas says: "An employer must record variable hours on the payslip." Those are hours that change from one pay period to the next, such as overtime.</li>
<li><b>Hours that change every week:</b> Acas says all hours must be shown.</li>
<li><b>A fixed salary plus some extra hours:</b> Acas says the payslip must show the extra hours and the pay for them, plus the total pay for the fixed hours.</li>
<li><b>Different rates of pay:</b> Acas says the employer should break the hours down to show the number worked at each rate.</li>
<li>Use the hours on your payslip with our <a href="../minimum-wage-checker/">minimum wage checker</a>.</li>
</ul>

<h2>Fixed deductions and the yearly statement</h2>
<ul>
<li>GOV.UK says: "Employers must also explain any deductions fixed in amount, for example repayment of a season ticket loan."</li>
<li>This can be on the payslip, or in a separate written statement. GOV.UK says a separate statement must be sent out before the first payslip, and that employers must update it every year.</li>
<li>Acas calls it a "standing statement of fixed deductions". It says the statement should say what each deduction is for, how much it is and how often it is paid, and that it must be reissued every year, or earlier if the fixed deductions change.</li>
</ul>

<h2>Paper or online</h2>
<ul>
<li>GOV.UK says: "Employers can choose whether they provide printed or electronic (online) payslips."</li>
<li>Acas says that if an employee cannot get to their payslips online, the employer should provide them in a different format, for example paper copies.</li>
</ul>

<h2>When an employer can take money from your pay</h2>
<p>GOV.UK says your employer is not allowed to make deductions unless:</p>
<ul>
<li>it is required or allowed by law, for example National Insurance, income tax or student loan repayments</li>
<li>you agree in writing</li>
<li>your contract says they can</li>
<li>there is a statutory payment due to a public authority</li>
<li>you have not worked because you took part in a strike or industrial action</li>
<li>there has been an earlier overpayment of wages or expenses</li>
<li>a court has told your employer to take debt payments</li>
</ul>
<p>Acas's list is much the same. It says an agreement in writing must be made beforehand, and adds a salary sacrifice arrangement that the worker and employer have agreed. Acas also says: "Deductions must be clearly stated in a worker's payslip."</p>

<h2>Deductions and the minimum wage</h2>
<p>GOV.UK says: "A deduction cannot normally reduce your pay below the National Minimum Wage even if you agree to it". It lists these exceptions:</p>
<ul>
<li>tax or National Insurance</li>
<li>something you have done that your contract says you are liable for, for example a shortfall in your till if you work in a shop</li>
<li>repayment of a loan or an advance of wages</li>
<li>repayment of an accidental overpayment of wages</li>
<li>buying shares or share options in the business</li>
<li>accommodation provided by your employer</li>
<li>your own use, for example union subscriptions or pension contributions</li>
</ul>
<p>Acas says a deduction for training that the employer requires must not take the worker's wages below the minimum wage. See our <a href="../minimum-wage-checker/">minimum wage checker</a> for the rates and for what else counts.</p>

<h2 id="shop">Shop work: till and stock shortages</h2>
<ul>
<li><b>Only if the contract allows it.</b> Acas says an employer can make a deduction to cover till shortages or stock shortfalls only if it is allowed in the person's contract.</li>
<li><b>The {PS["retail_percent"]}% limit.</b> GOV.UK says: "Your employer cannot take more than {PS["retail_percent"]}% from your gross pay (pay before tax and National Insurance) each pay period to cover any shortfalls."</li>
<li><b>GOV.UK's example:</b> a shortfall of £50 and gross pay of £250 a week means no more than £25 a week.</li>
<li><b>Final pay is different.</b> GOV.UK says: "If you leave your job, they can take the full amount owed from your final pay."</li>
<li><b>In writing, and within {PS["retail_months"]} months.</b> Acas says the employer must let the worker know in writing that they owe money, explain how it will be claimed back before the next pay day, and reclaim it within {PS["retail_months"]} months of finding the shortage.</li>
</ul>

<h2>If you are overpaid</h2>
<ul>
<li>Acas says: "In most circumstances an employer has the right to claim back money if they've overpaid someone."</li>
<li><b>They should tell you first.</b> Acas says: "An employer should not deduct money from someone's wages without letting them know."</li>
<li><b>Agree how to pay it back.</b> Acas says the employer should talk to the worker first and agree how the money will be paid back, and that a repayment plan can help the worker manage their finances.</li>
<li><b>If you spot it yourself:</b> Acas says to talk to your employer as soon as possible.</li>
</ul>

<h2>Training costs</h2>
<ul>
<li>Acas says an employer can deduct money for training costs from someone's wages if it is agreed in the contract, or agreed in writing beforehand.</li>
</ul>

<h2 id="wrong">If your payslip or a deduction is wrong</h2>
<ul>
<li><b>Talk to your employer or payroll first.</b> Acas says to speak to your manager, payroll team or employer as soon as possible, and that it is usually best to raise the problem informally.</li>
<li><b>Then a grievance.</b> Acas says that if that does not work you can raise a grievance. Our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> has the steps and a letter. If you are called to a meeting about it, you may have the <a href="../right-to-be-accompanied/">right to be accompanied</a>.</li>
<li><b>No payslip at all:</b> Acas says that if you still do not get one, you can make a claim to an employment tribunal.</li>
<li><b>A deduction that was not allowed:</b> GOV.UK says: "You have the right to go to an Employment Tribunal to get your money." Acas names the claim as "unlawful deduction from wages".</li>
<li><b>How far back:</b> Acas says a worker can claim up to {PS["back_years"]} years back, as long as there is less than 3 months between deductions or the deductions are linked, for example caused by the same error.</li>
<li><b>Do not wait.</b> The two Acas pages we read give different time limits for this claim. The page on deductions says a worker "might only have 3 months minus 1 day" from the date of the deduction, or of the most recent one. The page on tribunal time limits says that for a problem on or after 1 October 2026 there are 6 months minus 1 day for most claims. Work to the shorter one, and ask Acas which applies to you.</li>
<li><b>Records:</b> Acas says an employer must keep a record of hours worked and payments made in the last {PS["records_years"]} years.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Give every employee and worker a payslip on or before payday,</b> from the first payday. Printed or electronic is your choice.</li>
<li><b>Show the hours</b> where pay varies with the time worked.</li>
<li><b>Fixed deductions:</b> show them on each payslip, or give a separate statement before the first payslip and renew it every year.</li>
<li><b>Before any deduction, check you can make it:</b> the law requires it, the contract allows it, or the person agreed in writing beforehand.</li>
<li><b>Check the minimum wage.</b> Most deductions must not take pay below it.</li>
<li><b>Shop shortages:</b> no more than {PS["retail_percent"]}% of gross pay in a pay period, tell the worker in writing, and claim it within {PS["retail_months"]} months.</li>
<li><b>Overpaid someone?</b> Tell them as soon as you know, and agree how it will be paid back before taking anything.</li>
<li>Pay, and how often it is paid, must also be in the <a href="../written-statement-of-employment/">written statement</a> given on or before day one.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{PS_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{PS_NOT}
</ul>
"""
faq_ps = [
    ("Does my employer have to give me a payslip?",
     "GOV.UK says your employer must provide you with a payslip, on or before payday. Acas says employers must give all their employees and workers payslips from their first payday."),
    ("What must a payslip show?",
     "GOV.UK says it must show your earnings before and after any deductions, the amount of any deductions that may change each time you are paid, such as tax and National Insurance, and the number of hours you worked if your pay varies depending on time worked."),
    ("Can my employer take money from my wages?",
     "Only in certain cases. GOV.UK says an employer is not allowed to make deductions unless it is required or allowed by law, you agree in writing, your contract says they can, or one of a few other cases applies, such as an earlier overpayment."),
    ("How much can be taken from my pay for a till shortage?",
     "GOV.UK says an employer cannot take more than 10% from your gross pay each pay period to cover any shortfalls, but can take the full amount owed from your final pay if you leave. Acas says this is only if it is allowed in your contract."),
    ("Can my employer take back an overpayment?",
     "Acas says that in most circumstances an employer has the right to claim back money if they have overpaid someone, but should not deduct money from someone's wages without letting them know, and should agree how it will be paid back."),
    ("Can a deduction take my pay below the minimum wage?",
     "GOV.UK says a deduction cannot normally reduce your pay below the National Minimum Wage even if you agree to it. It lists exceptions, including tax and National Insurance, repayment of a loan or an accidental overpayment, and accommodation provided by the employer."),
]
PS_SOURCES = (
    f'<p>Sources: GOV.UK on <a href="{SRC["govuk_payslips"]}" rel="noopener">payslips</a>, '
    f'<a href="{SRC["govuk_payroll_payslips"]}" rel="noopener">payslips when running payroll</a> and '
    f'<a href="{SRC["govuk_pay_deductions"]}" rel="noopener">deductions from your pay</a> (no date shown on these pages); '
    f'Acas on <a href="{SRC["acas_payslips"]}" rel="noopener">payslips</a> (last updated 2 August 2024), '
    f'<a href="{SRC["acas_deductions"]}" rel="noopener">making and checking deductions</a> and '
    f'<a href="{SRC["acas_overpayments"]}" rel="noopener">handling overpayments</a> (each last updated 1 October 2026), and '
    f'<a href="{SRC["acas_time_limits"]}" rel="noopener">employment tribunal time limits</a> (last updated 16 November 2026). Checked on {PS_CHECKED}.</p>')
guide("payslips-and-deductions-from-pay/",
      "Payslips and deductions from pay: what must be shown",
      "Plain-English guide to payslips and deductions from wages: who must get a payslip, what it must show, when an employer can take money from pay, the 10% limit for till shortages in shop work, overpayments, and what to do if a deduction is wrong.",
      g_ps, faq_ps, [], PS_JS, checked=PS_CHECKED, sources_html=PS_SOURCES)

# ---------- Raising a grievance at work ----------
# The tool writes a letter from what the reader types. Nothing is sent anywhere: the letter is put together in the
# reader's own browser and shown in a box to copy. The parts follow the Acas letter template (see grievance in facts.json):
# who it is to, that it is a formal grievance, what it is about, evidence, what would put it right, a meeting, a companion.
GR = facts["grievance"]
GR_CHECKED = "1 December 2026"
GR_NOT = "\n".join(f"<li>{e(x)}</li>" for x in GR["official_pages_do_not_say"])
GR_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in GR["where_the_pages_differ"])
GR_FIELD = 'style="width:100%;font:inherit;padding:11px 12px;border:1px solid var(--line);border-radius:10px;background:var(--bg);color:var(--ink);min-height:46px;box-sizing:border-box"'
GR_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
function v(i){return $(i).value.replace(/\\s+$/,'').replace(/^\\s+/,'');}
function warn(t){$('gmsg').innerHTML='<div class="result warn"><div class="big">'+t+'</div></div>';$('gletterwrap').style.display='none';}
$('ggo').addEventListener('click',function(){
  var to=v('gto'),what=v('gwhat'),ev=v('gevidence'),want=v('gwant'),comp=v('gcomp'),name=v('gname');
  if(!what){warn('Say what the grievance is about');return;}
  var today=new Date().toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
  var L=[today,'','Dear '+(to||'[name of your manager, HR manager or employer]')+',','','I am writing to raise a formal grievance.','',what];
  if(ev)L.push('','The evidence I have: '+ev);
  if(want)L.push('','To put this right, I would like: '+want);
  L.push('','Please let me know when we can meet to talk about this.'+(comp?' I would like to bring '+comp+' with me to the meeting.':''));
  L.push('','Yours sincerely,','',name||'[your name]');
  $('gletter').value=L.join('\\n');
  $('gmsg').innerHTML='<div class="result"><div class="big">Your letter is below</div><ul><li>Read it through, change anything you like, then copy it into an email or a document.</li><li>Keep a copy, and note the day you sent it.</li><li>Check your employer\\'s grievance procedure for who to send it to.</li></ul></div>';
  $('gletterwrap').style.display='block';$('gmsg').scrollIntoView({behavior:'smooth',block:'nearest'});
});
$('gcopy').addEventListener('click',function(){
  var t=$('gletter');t.focus();t.select();
  var done=function(){$('gcopy').textContent='Copied';setTimeout(function(){$('gcopy').textContent='Copy the letter';},2000);};
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t.value).then(done,function(){try{document.execCommand('copy');done();}catch(x){}});}
  else{try{document.execCommand('copy');done();}catch(x){}}
});
})();
"""
g_gr = f"""
<h1>Raising a grievance at work: the steps, and a letter you can use</h1>
<p class="lead">A grievance is a formal complaint to your employer about a problem at work. The usual order is: talk to your manager, put it in writing, go to a meeting, get a decision in writing, and appeal if you do not agree. This page sets out each step as GOV.UK and Acas describe it, in plain English, with a tool that writes the letter for you.</p>
<dl class="facts">
<div><dt>First</dt><dd>Talk to your manager informally</dd></div>
<div><dt>Then</dt><dd>Put it in writing, without unreasonable delay</dd></div>
<div><dt>The meeting</dt><dd>You can bring a companion</dd></div>
<div><dt>Tribunal time limits</dt><dd>A grievance does not stop the clock</dd></div>
</dl>

<div class="card" id="grievance-tool">
<h2 style="margin-top:0">Write your grievance letter</h2>
<label for="gto">Who is the letter to?<span class="hint">Your manager, the HR manager or your employer. If the problem is about your manager, choose someone else.</span></label>
<input type="text" id="gto" autocomplete="off" {GR_FIELD}>
<label for="gwhat">What is the grievance about?<span class="hint">Say what happened, when, and who was involved. Stick to the facts.</span></label>
<textarea id="gwhat" rows="5" {GR_FIELD}></textarea>
<label for="gevidence">What evidence do you have?<span class="hint">Optional. For example a payslip, your contract, emails or notes.</span></label>
<textarea id="gevidence" rows="2" {GR_FIELD}></textarea>
<label for="gwant">What would put it right?<span class="hint">Optional. Acas says to be specific and realistic.</span></label>
<textarea id="gwant" rows="2" {GR_FIELD}></textarea>
<label for="gcomp">Who would you like to bring to the meeting?<span class="hint">Optional. Someone you work with, or a trade union representative.</span></label>
<input type="text" id="gcomp" autocomplete="off" {GR_FIELD}>
<label for="gname">Your name</label>
<input type="text" id="gname" autocomplete="off" {GR_FIELD}>
<button id="ggo" type="button">Write the letter</button>
<div id="gmsg" aria-live="polite"></div>
<div id="gletterwrap" style="display:none">
<label for="gletter">Your letter</label>
<textarea id="gletter" rows="16" {GR_FIELD}></textarea>
<button id="gcopy" type="button">Copy the letter</button>
</div>
</div>
<p>Nothing you type leaves your phone or computer. The letter is put together on this page and is not saved or sent anywhere. Acas also has a free <a href="{SRC["acas_grievance_template"]}" rel="noopener">grievance letter template</a> to download.</p>

<h2>Start by talking</h2>
<ul>
<li>Acas says: "If an employee has a problem at work it's usually a good idea for them to raise it informally first."</li>
<li>Acas says employers should respond even if the problem is raised informally.</li>
<li>GOV.UK says that if you have tried solving a problem informally by talking to your manager but you are not satisfied, "you can make a formal grievance complaint in writing".</li>
</ul>

<h2>When to make it formal</h2>
<p>Acas gives three reasons someone might raise a formal grievance:</p>
<ul>
<li>they feel raising it informally has not worked</li>
<li>they do not want it dealt with informally</li>
<li>it is a very serious issue. Acas's examples are sexual harassment and whistleblowing</li>
</ul>

<h2>How to raise a formal grievance</h2>
<ul>
<li><b>Check your employer's procedure first.</b> GOV.UK says the employer should put the grievance procedure in writing and share it with all staff, such as on the company intranet or in the HR manual. It should say who to send your letter to.</li>
<li><b>Put it in writing.</b> Acas says the employee should put it in writing "to whoever is most appropriate. This could be their line manager, HR manager or employer."</li>
<li><b>If it is about your manager,</b> the Acas Code says to raise it with a manager who is not the subject of the grievance.</li>
<li><b>What to put in the letter.</b> Acas says: what the grievance is about, any evidence, for example a payslip or employment contract, and what you want your employer to do about it.</li>
<li><b>Do not leave it.</b> The Acas Code says a grievance should be raised "without unreasonable delay".</li>
</ul>

<h2>What your employer should do</h2>
<p>Employers: our page on <a href="../responding-to-a-grievance/">responding to a grievance</a> sets out your side of the steps.</p>
<ul>
<li><b>Hold a meeting.</b> The Acas Code says: "Employers should arrange for a formal meeting to be held without unreasonable delay after a grievance is received."</li>
<li><b>Look into it.</b> Acas says the employer should investigate the grievance so that it can make a fair decision.</li>
<li><b>Keep it private.</b> Acas says the employer should keep all personal information confidential.</li>
<li><b>If you are also in a disciplinary process,</b> the Code says that process may be temporarily suspended to deal with the grievance, or the two may be dealt with together where they are related.</li>
</ul>

<h2>The meeting</h2>
<ul>
<li>GOV.UK says: "The aim of the meeting is to establish the facts and find a way to resolve the problem."</li>
<li>GOV.UK says the employer runs the meeting, and will normally go through the grievance and give the worker the chance to comment. You can bring supporting documents.</li>
<li><b>You can bring someone.</b> See our page on the <a href="../right-to-be-accompanied/">right to be accompanied</a> for who can come, what they can do and how to move the date if they cannot make it.</li>
</ul>

<h2>The decision</h2>
<ul>
<li>Acas says the employer should tell the employee the outcome "as soon as possible and in writing, for example in a letter or email".</li>
<li>The Acas Code says the decision should set out, where appropriate, what action the employer intends to take to resolve the grievance.</li>
<li>The Code says the employee should be told that they can appeal if they are not content with the action taken.</li>
</ul>

<h2>Appealing</h2>
<ul>
<li><b>In writing, with your reasons.</b> The Acas Code says the employee should let the employer know the grounds for the appeal "without unreasonable delay and in writing".</li>
<li><b>Reasons to appeal.</b> Acas gives two: the outcome does not resolve the problem, or any stage of the grievance procedure was wrong or unfair.</li>
<li><b>Check the deadline.</b> GOV.UK says the employer's procedure will set out who to send the appeal to and the time limit for making it.</li>
<li><b>Someone new should hear it.</b> GOV.UK says: "If possible, a manager who has not been involved in the process should handle the appeal."</li>
<li>You have the right to be accompanied at an appeal meeting too. Afterwards, GOV.UK says the employer should write to you setting out its final decision.</li>
</ul>

<h2>Mediation</h2>
<ul>
<li>GOV.UK says: "Mediation is voluntary and confidential." The mediator cannot force you or your employer to accept a solution.</li>
<li>Acas says mediation can be used at any stage, that the mediator can be someone from inside or outside the organisation, and that both sides need to agree to it.</li>
<li>GOV.UK says it should not be used for problems that have to be formally investigated, such as discrimination or harassment.</li>
<li>See our pages on <a href="../discrimination-at-work/">discrimination at work</a> and <a href="../bullying-and-harassment-at-work/">bullying and harassment</a>.</li>
</ul>

<h2 id="tribunal">A grievance and an employment tribunal</h2>
<ul>
<li><b>A grievance does not stop the clock.</b> Acas's page on tribunal time limits says going through a grievance, disciplinary or appeal procedure does not change your time limit. Work yours out with our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
<li><b>Following the Code matters on both sides.</b> GOV.UK says you and your employer should follow the Acas Code of Practice. Otherwise, if you take a claim to a tribunal, "any compensation you might get could be adjusted by up to {GR["code_percent"]}%".</li>
<li>The Code says a tribunal can adjust an award by up to {GR["code_percent"]} per cent for an unreasonable failure to follow it, and can reduce an award by up to {GR["code_percent"]} per cent where an employee has unreasonably failed to follow it.</li>
<li>Acas says a tribunal will take into account whether an employee has a genuine reason for not following a formal procedure.</li>
<li>Acas says that if the problem is not resolved, the employee could in some cases make a claim to an employment tribunal.</li>
<li><b>Thinking of resigning over it?</b> Read our page on <a href="../constructive-dismissal/">constructive dismissal</a> first.</li>
</ul>

<h2>If several people have the same grievance</h2>
<ul>
<li>The Acas Code says it does not apply to grievances raised on behalf of two or more employees by a representative of a recognised trade union or other appropriate workplace representative. Those should be handled under the organisation's collective grievance process.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Write your grievance procedure down and share it.</b> GOV.UK says it should cover how to set out a grievance in writing, who to send it to, who to write to if that person is involved, the meeting, how to appeal, and how long each stage should take.</li>
<li><b>It must also be in the <a href="../written-statement-of-employment/">written statement</a>,</b> within 2 months of someone starting.</li>
<li><b>Respond even to an informal complaint.</b></li>
<li><b>Hold the meeting without unreasonable delay,</b> investigate, and let the person bring a companion.</li>
<li><b>Give the decision in writing,</b> with what you will do and how to appeal.</li>
<li><b>Have a different manager hear the appeal</b> wherever possible.</li>
<li><b>Keep written records</b> of the grievance, your decisions and why, and keep them confidential.</li>
<li>Our guide to <a href="../how-to-dismiss-an-employee-fairly/">dismissing an employee fairly</a> covers the disciplinary side of the same Code.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{GR_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{GR_NOT}
</ul>
"""
faq_gr = [
    ("What is a grievance at work?",
     "Acas describes a grievance procedure as a formal way for an employee to raise a problem or complaint to their employer. GOV.UK says you can make a formal grievance complaint in writing if talking to your manager informally has not solved the problem."),
    ("How do I raise a formal grievance?",
     "Acas says to put it in writing to whoever is most appropriate, which could be your line manager, HR manager or employer, and to say what the grievance is about, any evidence, and what you want your employer to do about it. Check your employer's grievance procedure for who to send it to."),
    ("Who do I send a grievance to if it is about my manager?",
     "The Acas Code says a grievance should be raised with a manager who is not the subject of the grievance. GOV.UK says the employer's procedure should say who to write to if the normal contact person is involved."),
    ("How long does my employer have to deal with a grievance?",
     "No page gives a number of days. The Acas Code says the meeting should be held without unreasonable delay and the decision given in writing without unreasonable delay. GOV.UK says the employer's own procedure should say how long each stage should take."),
    ("Can I appeal a grievance decision?",
     "Yes. The Acas Code says the employee should be told they can appeal, and should let the employer know the grounds for the appeal without unreasonable delay and in writing. GOV.UK says that if possible a manager who has not been involved should handle it."),
    ("Does raising a grievance extend the time limit for an employment tribunal?",
     "No. Acas's page on tribunal time limits says going through a grievance, disciplinary or appeal procedure does not change your time limit."),
]
GR_SOURCES = (
    f'<p>Sources: GOV.UK, Raise a grievance at work: <a href="{SRC["govuk_grievance"]}" rel="noopener">overview</a>, '
    f'<a href="{SRC["govuk_grievance_procedure"]}" rel="noopener">grievance procedure</a>, '
    f'<a href="{SRC["govuk_grievance_mediation"]}" rel="noopener">mediation</a>, '
    f'<a href="{SRC["govuk_grievance_meetings"]}" rel="noopener">grievance meetings</a> and '
    f'<a href="{SRC["govuk_grievance_appeal"]}" rel="noopener">appealing a grievance decision</a> (no date shown); '
    f'the Acas guide to the formal grievance procedure: <a href="{SRC["acas_grievance_step1"]}" rel="noopener">step 1</a>, '
    f'<a href="{SRC["acas_grievance_step2"]}" rel="noopener">step 2</a>, '
    f'<a href="{SRC["acas_grievance_step3"]}" rel="noopener">step 3</a>, '
    f'<a href="{SRC["acas_grievance_meeting"]}" rel="noopener">step 4</a>, '
    f'<a href="{SRC["acas_grievance_step5"]}" rel="noopener">step 5</a> and '
    f'<a href="{SRC["acas_grievance_step6"]}" rel="noopener">step 6</a> (each last updated 21 May 2024); the '
    f'<a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice</a> (published 11 March 2015); the Acas '
    f'<a href="{SRC["acas_grievance_template"]}" rel="noopener">grievance letter template</a> (last updated 6 February 2025); and Acas on '
    f'<a href="{SRC["acas_time_limits"]}" rel="noopener">employment tribunal time limits</a>. Checked on {GR_CHECKED}.</p>')
guide("raise-a-grievance-at-work/",
      "Raising a grievance at work: the steps and a letter to use",
      "Plain-English guide to raising a grievance at work: talking first, the formal letter, the meeting, the decision, the appeal and mediation, as GOV.UK and Acas set them out. With a tool that writes your grievance letter.",
      g_gr, faq_gr, [], GR_JS, checked=GR_CHECKED, sources_html=GR_SOURCES)

# ---------- Working hours and rest breaks ----------
# How the tool counts (GOV.UK and Acas, see working_hours in facts.json):
#  - Acas: add up the hours worked in a 17-week period and divide by 17. If fewer than 17 weeks have been worked, use the weeks worked.
#  - The limit is an average of 48 hours a week. A longer period (up to 52 weeks) only applies if it has been agreed or in some jobs.
#  - Under 18: hours cannot be averaged. No more than 8 hours a day or 40 a week.
#  - The pages read do not say how a week of holiday or sickness changes the sum, and the result says so.
WH = facts["working_hours"]
WH_CHECKED = "1 December 2026"
WH_NOT = "\n".join(f"<li>{e(x)}</li>" for x in WH["official_pages_do_not_say"])
WH_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in WH["where_the_pages_differ"])
WH_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
var LIM=__LIM__,REF=__REF__,MAXREF=__MAXREF__,YD=__YD__,YW=__YW__,MIND=__MIND__,MAXM=__MAXM__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('hout').innerHTML=h+'</div>';$('hout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
function num(x){return (Math.round(x*10)/10).toString();}
$('hgo').addEventListener('click',function(){
  var h=parseFloat($('hhours').value),w=parseInt($('hweeks').value,10),u=$('hunder').checked,o=$('hopt').checked,items=[];
  if(u){box('warn','Under 18: your hours cannot be averaged',['GOV.UK says: "If you\\'re under 18, you cannot work more than '+YD+' hours a day or '+YW+' hours a week."','GOV.UK says your working hours cannot be averaged out if you are under 18, so this sum does not apply to you.','See "If you are under 18" below for your breaks and rest.']);return;}
  if(!(h>0)){box('warn','Enter the hours you worked',['Add up your working time for the whole period. Leave out lunch breaks and holiday.']);return;}
  if(!(w>=1&&w<=MAXREF)){box('warn','Enter the number of weeks, from 1 to '+MAXREF,['The usual period is '+REF+' weeks.']);return;}
  var avg=h/w,over=avg>LIM;
  var COUNT='<b>Count only working time.</b> See the two lists below. The pages we read do not say how a week of holiday or sickness changes the sum, so treat this as a guide.';
  var PERIOD=w<REF?'Acas says that if you have worked for fewer than '+REF+' weeks, the weeks you have worked are used.':(w>REF?'The usual period is '+REF+' weeks. A longer one, up to '+MAXREF+' weeks, applies only if it has been agreed, for example by a trade union, or in some jobs.':'');
  items.push('<b>'+num(h)+' hours over '+w+' weeks is an average of '+num(avg)+' hours a week.</b> GOV.UK says: "You cannot work more than '+LIM+' hours a week on average - normally averaged over '+REF+' weeks."');
  if(PERIOD)items.push(PERIOD);
  if(over&&o){
    items.push('<b>You have opted out,</b> so you have chosen to work more than the '+LIM+'-hour average. GOV.UK says you can cancel an opt-out agreement whenever you want, with at least '+MIND+' days of notice, or up to '+MAXM+' months if your agreement says so.','Rest breaks and the limits for night workers are set out separately. See below.',COUNT);
    box('warn','About '+num(avg)+' hours a week: over '+LIM+', with an opt-out',items);return;
  }
  if(over){
    var cut=Math.ceil((h-LIM*w)*10)/10;
    items.push('<b>That is '+num(cut)+' hours more than the limit allows over those '+w+' weeks.</b> You may work more than '+LIM+' hours in one week, as long as the average stays within the limit.','<b>Some jobs are outside the limit,</b> and you may have signed an opt-out agreement. Check the lists below and your contract.','<b>What to do:</b> talk to your employer first. Acas says that if the employer does not resolve it, the '+LIM+'-hour limit can be reported to the Health and Safety Executive or to the local authority.',COUNT);
    box('bad','About '+num(avg)+' hours a week: over the '+LIM+'-hour average',items);return;
  }
  if(o)items.push('You have opted out, but on these figures you are within the average anyway.');
  items.push('Night workers have a separate limit, and everyone has rights to rest breaks. See below.',COUNT);
  box('','About '+num(avg)+' hours a week: within the '+LIM+'-hour average',items);
});
})();
"""
for a, b in (("__LIM__", "weekly_limit"), ("__REF__", "ref_weeks"), ("__MAXREF__", "max_ref_weeks"), ("__YD__", "young_day_hours"),
             ("__YW__", "young_week_hours"), ("__MIND__", "optout_min_days"), ("__MAXM__", "optout_max_months")):
    WH_JS = WH_JS.replace(a, str(WH[b]))
g_wh = f"""
<h1>Working hours and rest breaks: the 48-hour week, breaks, rest and night work</h1>
<p class="lead">Most workers cannot be made to work more than {WH["weekly_limit"]} hours a week on average, and have a right to a break during the day, {WH["daily_rest_hours"]} hours of rest between working days and a day off each week. This page sets out the limits, how to opt out and back in, the rules for night workers and under-18s, and what to do if you are not getting your rest, in plain English.</p>
<dl class="facts">
<div><dt>Weekly limit</dt><dd>{WH["weekly_limit"]} hours on average, normally over {WH["ref_weeks"]} weeks</dd></div>
<div><dt>Break at work</dt><dd>{WH["break_minutes"]} minutes if you work more than {WH["break_after_hours"]} hours</dd></div>
<div><dt>Daily rest</dt><dd>{WH["daily_rest_hours"]} hours between working days</dd></div>
<div><dt>Weekly rest</dt><dd>{WH["weekly_rest_hours"]} hours each week, or {WH["fortnight_rest_hours"]} hours each fortnight</dd></div>
</dl>

<div class="card" id="hours-tool">
<h2 style="margin-top:0">Work out your average weekly hours</h2>
<label for="hhours">Total hours you worked in the period<span class="hint">Add up every week. Count overtime. Leave out lunch breaks and holiday.</span></label>
<input type="number" id="hhours" min="0" step="0.5" inputmode="decimal">
<label for="hweeks">Number of weeks in the period<span class="hint">Normally {WH["ref_weeks"]}. Use fewer if you have not been in the job that long.</span></label>
<input type="number" id="hweeks" min="1" max="{WH["max_ref_weeks"]}" step="1" value="{WH["ref_weeks"]}" inputmode="numeric">
<label class="tick"><input type="checkbox" id="hopt"> <span>I have signed an opt-out agreement</span></label>
<label class="tick"><input type="checkbox" id="hunder"> <span>I am under 18</span></label>
<button id="hgo" type="button">Show my average</button>
<div id="hout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>The {WH["weekly_limit"]}-hour week</h2>
<ul>
<li>GOV.UK says: "You cannot work more than {WH["weekly_limit"]} hours a week on average - normally averaged over {WH["ref_weeks"]} weeks."</li>
<li><b>It is an average.</b> Acas says to add up the hours in a {WH["ref_weeks"]}-week period and divide by {WH["ref_weeks"]}. So a long week is allowed if other weeks bring the average down.</li>
<li><b>A longer period.</b> GOV.UK says the {WH["ref_weeks"]} weeks can be extended to a maximum of {WH["max_ref_weeks"]} weeks if this is agreed, for example by a trade union.</li>
<li><b>More than one job.</b> GOV.UK says: "Your combined working hours should not be more than {WH["weekly_limit"]} hours a week on average."</li>
<li><b>Who is covered.</b> Acas says the rules include agency workers, apprentices, casual and seasonal workers, doctors in training and people on <a href="../zero-hours-contracts/">zero-hours contracts</a>. It says self-employed people are not covered.</li>
</ul>
<p>GOV.UK says you may have to work more than {WH["weekly_limit"]} hours a week on average in a job:</p>
<ul>
<li>where 24-hour staffing is required</li>
<li>in the armed forces, emergency services or police</li>
<li>in security and surveillance</li>
<li>as a domestic servant in a private household</li>
<li>as a seafarer, sea-fisherman or worker on vessels on inland waterways</li>
<li>where working time is not measured and you are in control, for example a managing executive with control over your decisions</li>
</ul>

<h2>What counts as working time</h2>
<p>GOV.UK says a working week includes:</p>
<ul>
<li>job-related training</li>
<li>travel that is part of the job, and travel between home and work if you have no fixed place of work</li>
<li>working lunches</li>
<li>time spent working abroad</li>
<li>paid overtime, and unpaid overtime you are asked to do</li>
<li>time on call at the workplace</li>
<li>any time treated as working time under your contract</li>
</ul>
<p>GOV.UK says it does not include:</p>
<ul>
<li>time on call away from the workplace</li>
<li>breaks when no work is done, such as lunch breaks</li>
<li>travelling outside normal working hours</li>
<li>unpaid overtime you have volunteered for</li>
<li>paid or unpaid holiday</li>
<li>travel to and from work, if you have a fixed place of work</li>
</ul>

<h2 id="opt-out">Opting out, and opting back in</h2>
<ul>
<li>GOV.UK says: "You can choose to work more than {WH["weekly_limit"]} hours a week on average if you're over 18."</li>
<li><b>It must be your choice.</b> GOV.UK says: "It must be voluntary and in writing."</li>
<li><b>You can say no.</b> GOV.UK says: "Your employer can ask you to opt out, but you cannot be sacked or treated unfairly for refusing."</li>
<li><b>You can change your mind.</b> GOV.UK says: "You can cancel your opt-out agreement whenever you want - even if it's part of your employment contract."</li>
<li><b>Notice to cancel:</b> at least {WH["optout_min_days"]} days. GOV.UK says you may have to give up to {WH["optout_max_months"]} months, depending on what is in your agreement. Acas says the notice can never be more than {WH["optout_max_months"]} months.</li>
</ul>
<p>GOV.UK says these workers cannot opt out:</p>
<ul>
<li>airline staff</li>
<li>a worker on ships or boats</li>
<li>a worker in the road transport industry, for example delivery drivers. Drivers of vehicles under 3.5 tonnes using GB domestic drivers' hours rules are an exception</li>
<li>other staff who travel in and operate vehicles covered by EU rules on drivers' hours, for example bus conductors</li>
<li>a security guard on a vehicle carrying high-value goods</li>
</ul>

<h2 id="breaks">Rest breaks and rest</h2>
<p>GOV.UK says workers over 18 are usually entitled to three types of break:</p>
<ul>
<li><b>A break at work.</b> "One uninterrupted {WH["break_minutes"]} minute rest break during their working day, if they work more than {WH["break_after_hours"]} hours a day." GOV.UK says this could be a tea or lunch break.</li>
<li><b>Daily rest.</b> GOV.UK says: "Workers have the right to {WH["daily_rest_hours"]} hours rest between working days."</li>
<li><b>Weekly rest.</b> Either an uninterrupted {WH["weekly_rest_hours"]} hours without any work each week, or an uninterrupted {WH["fortnight_rest_hours"]} hours each fortnight.</li>
</ul>
<ul>
<li><b>Is the break paid?</b> GOV.UK says: "The break does not have to be paid - it depends on their employment contract."</li>
<li><b>When it is taken.</b> GOV.UK says the employer can say when, as long as the break is taken in one go, somewhere in the middle of the day and not at the beginning or end, and can be spent away from the workstation.</li>
<li>GOV.UK says a break does not count if the worker has to go back to work before it ends.</li>
<li><b>Longer shifts.</b> Acas says there is no automatic right to more breaks on a longer shift, such as 12 hours, but that the employer should consider it.</li>
<li><b>Extra breaks for safety.</b> Acas says employers must consider any need for extra breaks for health and safety. Its example is that people doing repetitive or very heavy work may need more rest breaks.</li>
<li><b>Split shifts and shift changes.</b> Acas says shift workers who cannot get the full {WH["daily_rest_hours"]} hours between shifts have the same right as other workers to compensatory rest: the same amount of rest, later or in a different way.</li>
</ul>

<h2>If your job means you cannot take the usual breaks</h2>
<ul>
<li>GOV.UK says the usual break rights do not apply to some workers, including those who freely choose their hours, such as a managing director, and "mobile" workers in sea, air or road transport, who may have special rules.</li>
<li><b>Compensatory rest.</b> For jobs such as shift work or round-the-clock staffing, GOV.UK says: "Compensatory rest breaks are the same length of time as the break (or part of it) that they've missed."</li>
<li>GOV.UK says the total rest entitlement for a week is {WH["comp_rest_hours"]} hours a week on average, not counting breaks at work.</li>
</ul>

<h2 id="night">Night work</h2>
<ul>
<li><b>Who is a night worker.</b> GOV.UK says: "Staff who regularly work at least {WH["night_worker_hours"]} hours during the 'night period' are night workers."</li>
<li><b>The night period.</b> GOV.UK says it is 11pm to 6am, unless the worker and employer agree a different night period.</li>
<li><b>The limit.</b> GOV.UK says: "Night workers must not work more than an average of {WH["night_limit_hours"]} hours in a 24-hour period."</li>
<li><b>No opting out.</b> GOV.UK says: "Workers cannot opt out of the limit."</li>
<li><b>Hazardous or heavy work.</b> GOV.UK says night workers who deal with special hazards, or whose work involves mental or physical strain, cannot work longer than {WH["night_limit_hours"]} hours in any 24-hour period.</li>
<li><b>Health checks.</b> GOV.UK says: "Employers must offer workers a free health assessment before they become a night worker." Workers do not have to accept.</li>
<li>Night work has no higher minimum wage rate. See our <a href="../minimum-wage-checker/">minimum wage checker</a>.</li>
</ul>

<h2 id="under-18">If you are under 18</h2>
<ul>
<li>GOV.UK says: "If you're under 18, you cannot work more than {WH["young_day_hours"]} hours a day or {WH["young_week_hours"]} hours a week." These hours cannot be averaged out.</li>
<li><b>Break:</b> {WH["young_break_minutes"]} minutes if you work more than {WH["young_break_after_hours"]} hours.</li>
<li><b>Daily rest:</b> {WH["young_daily_rest_hours"]} hours.</li>
<li><b>Weekly rest:</b> {WH["young_weekly_rest_hours"]} hours. Acas says the 2 days should be taken together, and that where there is a good business reason why that is not possible it can be at least {WH["young_weekly_rest_min_hours"]} hours, with the remaining 12 hours taken as soon as possible afterwards.</li>
<li><b>Nights:</b> GOV.UK says workers aged 16 or 17 cannot work between midnight and 4am, and usually cannot work between 10pm and 6am. There are exceptions for some kinds of work.</li>
<li>Acas gives the restricted hours as 10pm to 6am, or 11pm to 7am if the contract allows work after 10pm.</li>
<li><b>The exceptions.</b> Acas says young workers can work until midnight or from 4am in advertising, agriculture, a bakery, catering, a hospital or similar, a hotel, pub or restaurant, post or newspaper delivery, and retail. That is only if no adult workers are available and the work will not harm their education or training.</li>
<li>Acas says it is against the law for anyone under 18 to work between midnight and 4am, even in those jobs.</li>
</ul>

<h2 id="problems">If you are not getting your breaks, or your hours are over the limit</h2>
<ul>
<li><b>Talk to your manager first.</b> GOV.UK says workers who cannot take or are not allowed rest breaks should speak to their manager informally.</li>
<li><b>Then a grievance.</b> See our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a>, which has a letter you can use.</li>
<li><b>Hours over the limit.</b> Acas says that if the employer does not resolve it, the {WH["weekly_limit"]}-hour limit and the night work limits can be reported to the Health and Safety Executive, for places such as factories, building sites, hospitals and schools, or to the local authority, for places such as shops, offices and hairdressers.</li>
<li><b>Missed breaks and rest.</b> Acas says a claim to an employment tribunal can be made about the {WH["break_minutes"]}-minute break, daily rest and weekly rest. Check your time limit with our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
<li><b>You are protected for speaking up.</b> Acas says workers may be able to claim if they have experienced detriment because they raised a concern about working time.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Keep the average at {WH["weekly_limit"]} hours or under</b> for everyone who has not opted out, counting overtime.</li>
<li><b>An opt-out must be voluntary and in writing.</b> Acas says it should be separate from the employment contract, and that you must not cause a worker detriment because they do not opt out.</li>
<li><b>Give the three kinds of rest,</b> and compensatory rest where the job means a break is missed.</li>
<li><b>Night workers:</b> offer a free health assessment before they start, keep to the {WH["night_limit_hours"]}-hour average, and remember they cannot opt out of it.</li>
<li><b>Keep records for {WH["records_years"]} years.</b> Acas says employers must keep records showing the limits are being kept, and keep them for {WH["records_years"]} years from the date they were made.</li>
<li><b>Hours belong in the written statement.</b> Hours and days of work, and how they may vary, must be in the <a href="../written-statement-of-employment/">written statement</a> given on or before day one.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{WH_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{WH_NOT}
</ul>
"""
faq_wh = [
    ("What is the maximum number of hours I can work in a week?",
     "GOV.UK says you cannot work more than 48 hours a week on average, normally averaged over 17 weeks. You can choose to opt out if you are over 18, and some jobs are outside the limit."),
    ("Can my employer make me opt out of the 48-hour week?",
     "No. GOV.UK says an opt-out must be voluntary and in writing, and that you cannot be sacked or treated unfairly for refusing."),
    ("How do I cancel a 48-hour opt-out?",
     "GOV.UK says you can cancel your opt-out agreement whenever you want, even if it is part of your employment contract. You must give at least 7 days' notice, or up to 3 months if your agreement says so."),
    ("How long a break am I entitled to at work?",
     "GOV.UK says workers over 18 have the right to one uninterrupted 20 minute rest break during the working day if they work more than 6 hours a day. It does not have to be paid: that depends on the contract."),
    ("How much rest must I get between shifts?",
     "GOV.UK says workers have the right to 11 hours rest between working days, and either an uninterrupted 24 hours without work each week or 48 hours each fortnight."),
    ("What are the limits for night workers?",
     "GOV.UK says night workers must not work more than an average of 8 hours in a 24-hour period and cannot opt out of that limit. Employers must offer a free health assessment before someone becomes a night worker."),
]
WH_SOURCES = (
    f'<p>Sources: GOV.UK on <a href="{SRC["govuk_wh"]}" rel="noopener">maximum weekly working hours</a>, '
    f'<a href="{SRC["govuk_wh_calc"]}" rel="noopener">calculating your working hours</a>, '
    f'<a href="{SRC["govuk_wh_optout"]}" rel="noopener">opting out of the 48 hour week</a>, '
    f'<a href="{SRC["govuk_rest"]}" rel="noopener">rest breaks at work</a> (with its parts on '
    f'<a href="{SRC["govuk_rest_taking"]}" rel="noopener">taking breaks</a>, '
    f'<a href="{SRC["govuk_rest_comp"]}" rel="noopener">compensatory rest</a>, '
    f'<a href="{SRC["govuk_rest_exceptions"]}" rel="noopener">exceptions</a>, '
    f'<a href="{SRC["govuk_rest_young"]}" rel="noopener">young workers</a> and '
    f'<a href="{SRC["govuk_rest_disputes"]}" rel="noopener">disputes</a>) and '
    f'<a href="{SRC["govuk_night"]}" rel="noopener">night working hours</a> (no date shown on these pages); and the Acas guide to working time rules: '
    f'<a href="{SRC["acas_wt"]}" rel="noopener">the Working Time Regulations</a>, '
    f'<a href="{SRC["acas_wt_48"]}" rel="noopener">the 48-hour weekly maximum</a>, '
    f'<a href="{SRC["acas_wt_oncall"]}" rel="noopener">being on call</a>, '
    f'<a href="{SRC["acas_wt_night"]}" rel="noopener">night workers</a> and '
    f'<a href="{SRC["acas_wt_jobs"]}" rel="noopener">jobs with different rules</a> (each last updated 21 March 2025); Acas on '
    f'<a href="{SRC["acas_rest"]}" rel="noopener">the right to rest</a> and '
    f'<a href="{SRC["acas_rest_missed"]}" rel="noopener">missed rest</a> (21 March 2025) and on '
    f'<a href="{SRC["acas_young"]}" rel="noopener">people under 18</a> (31 October 2024). Checked on {WH_CHECKED}.</p>')
guide("working-hours-and-rest-breaks/",
      "Working hours and rest breaks: the 48-hour week, breaks and night work",
      "Plain-English guide to working hours: the 48-hour weekly limit and how the average is worked out, opting out and back in, rest breaks, daily and weekly rest, night work and the rules for under-18s. With a tool that works out your average weekly hours.",
      g_wh, faq_wh, [], WH_JS, checked=WH_CHECKED, sources_html=WH_SOURCES)

# ---------- Being suspended from work ----------
# How the tool counts (see suspension in facts.json):
#  - Days suspended so far: today less the start date. Acas gives no minimum or maximum, so the tool never says a suspension is too long.
#  - Medical suspension: Acas says usual pay for up to 26 weeks. The tool shows the last day of 26 weeks counted from the start date.
SU = facts["suspension"]
SU_CHECKED = "1 December 2026"
SU_NOT = "\n".join(f"<li>{e(x)}</li>" for x in SU["official_pages_do_not_say"])
SU_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in SU["where_the_pages_differ"])
SU_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var WEEKS=__WEEKS__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('sout').innerHTML=h+'</div>';$('sout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
var NEXT='<b>If you disagree, or it drags on:</b> Acas says to talk to your employer first, then raise a grievance. Our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> writes the letter for you.';
$('sgo').addEventListener('click',function(){
  var k=$('skind').value,pay=$('spay').value,con=$('scontract').value,d=parseDay($('sstart').value),t=todayDay(),items=[];
  if(d&&d>t){box('warn','Check the date',['The start date is in the future. Enter the day the suspension began, or leave it empty.']);return;}
  var n=d?Math.round((t-d)/86400000):null;
  var sofar=d?('<b>You have been suspended for '+(n===0?'less than a day':(n+(n===1?' day':' days')))+', since '+nice(d)+'.</b> '):'';
  if(k==='pregnancy'){
    var pc='',pb='Full pay, if you are an employee';
    items.push('Acas says that where a risk cannot be removed and there is no suitable other work, an employer must suspend a pregnant employee, and: "By law, the employee should still get full pay."');
    items.push('<b>How long.</b> Acas says the suspension must last until either your maternity leave begins or it is safe for you to start work again.');
    if(sofar)items.push(sofar);
    if(pay!=='full'){pc='warn';pb='Check why your pay has changed';items.push('<b>When Acas says pay can stop:</b> if an employee refuses suitable alternative work without a valid reason, the employer could suspend them without pay.');items.push('<b>If that does not fit,</b> raise it with your employer in writing. Our page on <a href="../payslips-and-deductions-from-pay/">payslips and deductions from pay</a> covers what to do when pay is short.');}
    items.push('<b>Before suspending,</b> Acas says the employer must first try to remove the risk, then change your working conditions or hours, then offer suitable alternative work at the same rate of pay.');
    items.push('<b>Workers and agency workers.</b> Acas says employers should consider suspending a worker on full pay. For agency workers there is a 12-week qualifying period.');
    box(pc,pb,items);return;
  }
  if(k==='medical'){
    var cls='',big='Usual pay for up to '+WEEKS+' weeks, if you qualify';
    items.push('Acas says the pay on medical suspension is "usual pay (including bonuses) for up to '+WEEKS+' weeks", for an employee who has been employed for a month or more.');
    if(d){var l=addDays(d,WEEKS*7-1);items.push(sofar+'By our count, '+WEEKS+' weeks from that day end on <b>'+nice(l)+'</b>.');}
    if(pay!=='full'){cls='warn';big='Check why your pay has changed';items.push('<b>When Acas says pay is not due:</b> if you are not available for suitable alternative work when reasonably asked, if you refuse suitable alternative work without good reason, or if you are an independent contractor.');items.push('<b>If none of those fits,</b> raise it with your employer in writing. Our page on <a href="../payslips-and-deductions-from-pay/">payslips and deductions from pay</a> covers what to do when pay is short.');}
    items.push('<b>Medical suspension has a narrow meaning.</b> Acas says it is for health and safety issues working with dangerous chemicals, lead or radiation, and applies only to people with the legal status of employee.');
    items.push('<b>Before suspending,</b> Acas says the employer should look at changes to the workplace and at suitable alternative work on the same pay and terms.');
    box(cls,big,items);return;
  }
  if(pay==='full'){
    items.push('GOV.UK says suspension "should normally be with pay". Acas says you should continue to get your pay and any benefits in your contract.');
    items.push('<b>It is not a punishment.</b> Acas says: "Suspension does not mean an employee has done anything wrong, and should not be used to discipline someone."');
    items.push(sofar+'Acas says there is no minimum or maximum time, but that it should be for as short a time as possible and reviewed regularly.');
    items.push('<b>What to do now:</b> ask for the suspension in writing, ask who your contact is and how often they will be in touch, and stay available to go back to work.');
    items.push(NEXT);
    box('','Suspension on full pay is the usual position',items);return;
  }
  var what=pay==='none'?'stopped':'cut';
  if(con==='yes'){
    items.push('GOV.UK says you can be suspended without pay "if your employment contract says your employer can do this, but they must be acting reasonably."');
    items.push('Acas says an employee could take legal action if pay is reduced or stopped, and that the risk for the employer remains even where the contract appears to allow it.');
    items.push('<b>Read the exact words in your contract</b> and ask your employer, in writing, which clause it is relying on and why no pay is reasonable in your case.');
    if(sofar)items.push(sofar+'Acas says a suspension should be for as short a time as possible and reviewed regularly.');
    items.push(NEXT);
    box('warn','Your contract may allow it, but your employer must act reasonably',items);return;
  }
  items.push('GOV.UK says that if your contract does not say your employer can suspend you without pay, suspension will normally be on full pay.');
  items.push('Acas says the person should continue to get their pay and any benefits in their contract, and that an employee could take legal action if pay is reduced or stopped.');
  if(con==='notsure')items.push('<b>Check your contract and any staff handbook.</b> GOV.UK says unpaid suspension is only possible if the contract says the employer can do it, and even then the employer must act reasonably.');
  items.push('<b>Raise it with your employer first.</b> Ask in writing why your pay has been '+what+' and ask for it to be put right.');
  items.push('<b>If that does not work,</b> GOV.UK says you may be able to make a claim to an employment tribunal for "unlawful deduction from wages". Our page on <a href="../payslips-and-deductions-from-pay/">payslips and deductions from pay</a> covers that, and the <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> shows the usual deadline.');
  if(sofar)items.push(sofar+'Keep a note of each pay day and what you were paid.');
  items.push(NEXT);
  box('bad','Your pay should normally continue',items);
});
})();
"""
SU_JS = SU_JS.replace("__WEEKS__", str(SU["medical_pay_weeks"]))
g_su = f"""
<h1>Suspended from work: your pay, how long it can last and what to do</h1>
<p class="lead">Being suspended means your employer has told you to stop working for a while, usually during an investigation. It is not a punishment and does not mean you have done anything wrong. Your pay should normally carry on. This page sets out what Acas and GOV.UK say about pay, how long it can last, what you can and cannot do while suspended, and what to do if you think it is unfair, in plain English.</p>
<dl class="facts">
<div><dt>What it is</dt><dd>Being told to stop work for a time, usually during an investigation</dd></div>
<div><dt>Pay</dt><dd>Normally full pay, unless your contract says otherwise</dd></div>
<div><dt>How long</dt><dd>No set limit. As short as possible, and reviewed regularly</dd></div>
<div><dt>If you disagree</dt><dd>Talk to your employer, then raise a grievance</dd></div>
</dl>

<div class="card" id="suspension-tool">
<h2 style="margin-top:0">Check your pay while suspended</h2>
<label for="skind">Why have you been suspended?</label>
<select id="skind">
<option value="investigation">During an investigation at work</option>
<option value="medical">Medical suspension (dangerous chemicals, lead or radiation)</option>
<option value="pregnancy">Health and safety while pregnant</option>
</select>
<label for="spay">What is happening to your pay?</label>
<select id="spay">
<option value="full">I am getting my full pay</option>
<option value="less">I am getting less than usual</option>
<option value="none">I am not being paid</option>
</select>
<label for="scontract">Does your contract say you can be suspended without pay?<span class="hint">Only matters if your pay has been cut or stopped during an investigation.</span></label>
<select id="scontract">
<option value="notsure">I am not sure</option>
<option value="no">No</option>
<option value="yes">Yes</option>
</select>
<label for="sstart">Date the suspension began<span class="hint">Optional. Shows how long it has lasted so far.</span></label>
<input type="date" id="sstart">
<button id="sgo" type="button">Show my answer</button>
<div id="sout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2>What suspension is, and is not</h2>
<ul>
<li>Acas says: "Suspension is when an employer tells an employee to temporarily stop carrying out work."</li>
<li><b>It is not a punishment.</b> Acas says: "Suspension does not mean an employee has done anything wrong, and should not be used to discipline someone."</li>
<li>The Acas Code of Practice says it should be made clear that a suspension is not considered a disciplinary action.</li>
<li><b>It should not be automatic.</b> Acas tells employers: "you should not use suspension automatically."</li>
<li><b>When Acas says to consider it:</b> only if the employer reasonably believes it would protect the investigation, the business, other staff or the person being investigated.</li>
<li>GOV.UK says suspension during a disciplinary procedure "does not happen very often".</li>
</ul>

<h2 id="alternatives">What an employer should try first</h2>
<p>Acas says "it's usually best to avoid suspension if possible". It lists temporary changes an employer could make instead. The person could:</p>
<ul>
<li>change shifts</li>
<li>work in a different part of the organisation</li>
<li>work from home, or from a different office or site</li>
<li>stop doing part of their job</li>
<li>work with different customers, or away from customers</li>
<li>stop using a specific system or tool</li>
</ul>
<p>If you have been suspended and one of these would have worked, you can say so to your employer.</p>

<h2 id="pay">Pay while you are suspended</h2>
<ul>
<li>GOV.UK says suspension "should normally be with pay".</li>
<li>Acas says the person should continue to get their pay and "any benefits in their contract, for example a bonus or gym membership".</li>
<li><b>Suspension without pay.</b> GOV.UK says you can be suspended without pay "if your employment contract says your employer can do this, but they must be acting reasonably."</li>
<li><b>If the contract says nothing about it,</b> GOV.UK says suspension will normally be on full pay.</li>
<li><b>If pay is cut or stopped,</b> Acas says "the employee could take legal action". It says that risk remains even where the contract appears to allow it.</li>
<li><b>If you are not paid the right amount,</b> GOV.UK says you may be able to make a claim to an employment tribunal for "unlawful deduction from wages". See our page on <a href="../payslips-and-deductions-from-pay/">payslips and deductions from pay</a>.</li>
<li><b>If you are off sick while suspended,</b> Acas says to check what the contract says about pay during suspension. It gives the example of a contract that promises full pay during suspension, which might apply even if the person is sick.</li>
</ul>

<h2 id="how-long">How long it can last</h2>
<ul>
<li>Acas says: "There is no minimum or maximum amount of time you should suspend someone for."</li>
<li><b>As short as possible.</b> Acas says to keep it for as short a time as possible while the employer investigates.</li>
<li><b>Reviewed regularly.</b> Acas says: "You should review the suspension regularly to make sure it's still needed."</li>
<li>The Acas Code of Practice says a period of suspension with pay should be as brief as possible and kept under review.</li>
<li>Acas warns employers that a longer suspension risks harm to the person's health and a breakdown of trust.</li>
</ul>

<h2 id="told">How you should be told</h2>
<ul>
<li>Acas says the employer should tell the person as soon as it can, "face to face if possible", or on a phone or video call if not.</li>
<li><b>In writing.</b> Acas says: "There's no legal requirement to give written notice for suspension." But it says it is best to put it in writing, in a letter or an email, to avoid misunderstandings.</li>
<li><b>What Acas says the employer should cover:</b> the reason; that it does not mean you are judged to have done anything wrong; that your side will be heard before any decision; what happens next; that your pay and benefits carry on; what you can and cannot do; who you can contact; and what support there is.</li>
<li><b>How much you are told.</b> Acas says that by law there are no rules on how much to tell someone about the reason for the suspension or investigation. It recommends telling the person as much as possible.</li>
</ul>

<h2 id="while">While you are suspended</h2>
<ul>
<li><b>Stay available.</b> Acas says: "The employee should make sure they're available to return to work."</li>
<li><b>Access.</b> Acas says a suspended person will not usually have access to the workplace or work systems.</li>
<li><b>Talking to people at work.</b> Acas says it is common for an employer to ask a suspended person not to talk to others at work about the investigation, and that talking to them for another reason is usually reasonable.</li>
<li>GOV.UK says that if you are told not to talk to employees, customers or suppliers and that stops you defending yourself, you could appeal. It says breaking the instruction might lead to further disciplinary action.</li>
<li><b>Your rights carry on.</b> GOV.UK says: "You keep your employment rights while suspended."</li>
<li><b>Holiday.</b> Acas says: "An employee can take holiday during suspension if their employer agrees." It says the employer can refuse or cancel holiday, and must give the correct notice to cancel it.</li>
<li><b>Support.</b> Acas says the employer has a legal duty of care to support you and look out for your wellbeing. It names an employee assistance programme, a trade union, mental health helplines, Citizens Advice and the Acas helpline as places to turn.</li>
</ul>

<h2 id="meetings">Meetings while you are suspended</h2>
<ul>
<li><b>Investigation meetings.</b> Acas says: "There's no legal right to be accompanied to an investigation meeting." It says it is good practice for the employer to allow it if you ask.</li>
<li><b>A disciplinary hearing is different.</b> There the law lets you bring a companion. See our page on <a href="../right-to-be-accompanied/">the right to be accompanied</a>.</li>
</ul>

<h2 id="ends">When it ends</h2>
<ul>
<li><b>No further action.</b> Acas says "the employer should end the suspension as soon as possible."</li>
<li>Acas says the employer should talk through your return date, what colleagues will be told, any worries you have and what support there is. It says it is good practice to confirm in writing that no further action is being taken.</li>
<li><b>If it goes to a disciplinary procedure,</b> Acas says the employer should decide whether to continue the suspension. Our guide to <a href="../how-to-dismiss-an-employee-fairly/">the steps an employer must follow</a> shows what a fair process looks like.</li>
</ul>

<h2 id="unfair">If you think your suspension is unfair</h2>
<ol>
<li><b>Talk to your employer.</b> Acas says to raise it informally first, whether you disagree with being suspended or with how it is being handled.</li>
<li><b>Raise a grievance.</b> Acas says that if it is not resolved, "you can raise a grievance". Our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> has a tool that writes the letter.</li>
<li><b>Get help.</b> Acas says a trade union representative may be able to help.</li>
<li><b>Pay.</b> If you are not paid the right amount, GOV.UK says you may be able to claim for "unlawful deduction from wages".</li>
</ol>
<p>Acas says "it's up to your employer to decide whether the suspension will continue."</p>

<h2 id="medical">Medical suspension</h2>
<ul>
<li>Acas says that by law, medical suspension is when an employer tells an employee to stop working because there are health and safety issues working with dangerous chemicals, lead or radiation.</li>
<li><b>Employees only.</b> Acas says it applies to people with the legal status of employee, and that agency, casual and zero-hours workers are not likely to be employees.</li>
<li><b>First, other options.</b> Acas says the employer should look at changes to the workplace, and at "suitable alternative work" with the same pay and terms.</li>
<li><b>Pay.</b> Acas says the pay is "usual pay (including bonuses) for up to {SU["medical_pay_weeks"]} weeks", for an employee who has been employed for a month or more.</li>
<li><b>When pay is not due.</b> Acas says there is no right to this pay if the person is not available for suitable alternative work when reasonably asked, or refuses suitable alternative work without good reason.</li>
</ul>

<h2 id="pregnancy">Suspension for health and safety during pregnancy</h2>
<ul>
<li><b>The risk assessment.</b> Acas says employers must carry out an individual risk assessment when a worker tells them in writing that they are pregnant, have given birth in the last 6 months or are breastfeeding.</li>
<li><b>Three steps before suspension.</b> Acas says the employer must take steps to remove and reduce the risks. If they cannot be removed, it must temporarily change the person's working conditions or hours if possible. If that is not possible, it must offer an employee suitable alternative work, if there is any, at the same rate of pay.</li>
<li><b>Then suspension on full pay.</b> Acas says: "In this case, an employer must suspend someone if they have the legal status of employee. By law, the employee should still get full pay."</li>
<li><b>How long.</b> Acas says the suspension must last until either maternity leave begins or it is safe to start work again.</li>
<li><b>When pay can stop.</b> Acas says that if an employee refuses suitable alternative work without a valid reason, the employer could suspend them without pay.</li>
<li><b>Workers.</b> Acas says: "Employers should consider suspending someone with the legal status of worker on full pay."</li>
<li><b>Agency workers.</b> Acas says that after the 12-week qualifying period the agency must offer suitable alternative work if possible, and if there is none it must suspend the agency worker on full pay for the length of the original assignment.</li>
<li>For your other rights while pregnant, see our page on <a href="../pregnancy-at-work/">pregnancy at work</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Do not suspend automatically.</b> Find out first what happened, who is involved and how serious it might be.</li>
<li><b>Try a temporary change first,</b> such as different shifts, a different site or working from home.</li>
<li><b>Two people involved?</b> Acas says moving the person who complained "could lead to a legal claim if it's seen as a punishment".</li>
<li><b>Keep paying.</b> Acas suggests getting legal advice before withholding pay, even if the contract appears to allow it.</li>
<li><b>Tell the person face to face if you can, and put it in writing.</b> Say it is not a punishment and name a contact.</li>
<li><b>Keep it short and review it regularly.</b> Keep in touch, and say when the investigation is likely to end.</li>
<li><b>End it as soon as you can</b> if there is no further action, and confirm that in writing.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{SU_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{SU_NOT}
</ul>
"""
faq_su = [
    ("Do I get paid if I am suspended from work?",
     "GOV.UK says suspension should normally be with pay. It says you can be suspended without pay if your employment contract says your employer can do this, but the employer must be acting reasonably. Acas says the person should continue to get their pay and any benefits in their contract."),
    ("How long can I be suspended from work?",
     "Acas says there is no minimum or maximum amount of time. It says a suspension should be for as short a time as possible and that the employer should review it regularly to make sure it is still needed."),
    ("Does being suspended mean I have done something wrong?",
     "No. Acas says suspension does not mean an employee has done anything wrong, and should not be used to discipline someone. The Acas Code of Practice says it should be made clear that suspension is not considered a disciplinary action."),
    ("Can I talk to my colleagues while I am suspended?",
     "Acas says it is common for an employer to ask a suspended person not to talk to others at work about the investigation, and that talking to them for another reason is usually reasonable. GOV.UK says that if the instruction stops you defending yourself, you could appeal."),
    ("What can I do if I think my suspension is unfair?",
     "Acas says to raise it informally with your employer first and, if it is not resolved, to raise a grievance. GOV.UK says that if you are not paid the right amount you may be able to claim to an employment tribunal for unlawful deduction from wages."),
    ("What is medical suspension and is it paid?",
     "Acas says medical suspension is when an employer tells an employee to stop working because of health and safety issues working with dangerous chemicals, lead or radiation. It says the pay is usual pay, including bonuses, for up to 26 weeks, for an employee who has been employed for a month or more."),
]
SU_SOURCES = (
    f'<p>Sources: the Acas guide "Suspension during a work investigation": '
    f'<a href="{SRC["acas_susp"]}" rel="noopener">deciding to suspend</a>, '
    f'<a href="{SRC["acas_susp_process"]}" rel="noopener">the process</a>, '
    f'<a href="{SRC["acas_susp_health"]}" rel="noopener">supporting mental health</a>, '
    f'<a href="{SRC["acas_susp_pay"]}" rel="noopener">pay and holiday</a> and '
    f'<a href="{SRC["acas_susp_end"]}" rel="noopener">ending the investigation</a> (each last updated 6 February 2025); Acas on '
    f'<a href="{SRC["acas_medical_susp"]}" rel="noopener">medical suspension</a> (6 February 2025) and '
    f'<a href="{SRC["acas_pregnancy_hs"]}" rel="noopener">health and safety during pregnancy</a> (2 March 2026); the '
    f'<a href="{SRC["acas_code"]}" rel="noopener">Acas Code of Practice</a> (published 11 March 2015); and GOV.UK on '
    f'<a href="{SRC["govuk_susp"]}" rel="noopener">suspension from work</a> (no date shown). Checked on {SU_CHECKED}.</p>')
guide("suspended-from-work/",
      "Suspended from work: pay, how long it can last and your rights",
      "Plain-English guide to being suspended from work: whether you are paid, how long a suspension can last, what you can do while suspended, medical and pregnancy suspension, and what to do if it is unfair. With a tool that checks your pay.",
      g_su, faq_su, [], SU_JS, checked=SU_CHECKED, sources_html=SU_SOURCES)

# ---------- Redundancy rights beyond the pay ----------
# How the tool counts (see redundancy_rights in facts.json):
#  - Consultation: fewer than 20 proposed redundancies is individual consultation with no set length; 20 to 99 must start at least
#    30 days before any dismissal takes effect, 100 or more at least 45 days (GOV.UK). With a start date the tool adds those days.
#  - Time off to look for work: the most an employer must pay is 40% of one week's pay, however much time is taken.
RR = facts["redundancy_rights"]
RR_CHECKED = "1 December 2026"
RR_NOT = "\n".join(f"<li>{e(x)}</li>" for x in RR["official_pages_do_not_say"])
RR_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in RR["where_the_pages_differ"])
RR_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var FROM=__FROM__,SMALL=__SMALL__,LARGE=__LARGE__,BIG=__BIG__,PCT=__PCT__,TRIAL=__TRIAL__,AWARD=__AWARD__;
function gbp(n){return '£'+(Math.round((n+1e-9)*100)/100).toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('rout').innerHTML=h+'</div>';$('rout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
$('rgo').addEventListener('click',function(){
  var raw=$('rnum').value.trim(),n=raw===''?null:Number(raw),d=parseDay($('rstart').value),two=$('ryears').value==='yes',pay=parseFloat($('rpay').value),items=[];
  if(n!==null&&(!isFinite(n)||n<1||Math.floor(n)!==n)){box('warn','Check the number',['Enter a whole number of people, or leave the box empty if you do not know.']);return;}
  if(n===null){
    items.push('<b>Consultation:</b> fewer than '+FROM+' proposed redundancies means your employer should consult you individually. '+FROM+' or more means collective consultation with a trade union or elected employee representatives as well.');
  }else if(n<FROM){
    items.push('<b>Consultation: your employer should consult you individually.</b> Acas says there are no rules in legislation about how long this lasts, and that your employer should hold a meeting with you in private at least once.');
    items.push('Acas says the talks should cover ways to avoid or reduce redundancies, how people will be selected, any issues you have with the process, and time off to look for a new job or training.');
  }else{
    var days=n>=BIG?LARGE:SMALL;
    items.push('<b>Consultation: the collective rules apply.</b> GOV.UK says that for '+(n>=BIG?BIG+' or more':FROM+' to '+(BIG-1))+' redundancies, consultation must start at least '+days+' days before any dismissals take effect.');
    if(d)items.push('<b>Consultation started on '+nice(d)+'.</b> By our count, '+days+' days after that is '+nice(addDays(d,days))+', so no dismissal should take effect before then.');
    items.push('Acas says the collective rules apply to '+FROM+' or more redundancies proposed within a 90 day period in one establishment, and that employers should also consult employees individually.');
    items.push('<b>If your employer does not consult properly,</b> Acas says a tribunal could order a protective award of up to '+AWARD+' days\\' pay for each affected employee, and that you do not need 2 years\\' service for it.');
  }
  if(two){
    var t='<b>Time off to look for work: you can ask for a reasonable amount.</b> Acas says you need to request it during your notice period. ';
    if(pay>0)t+='The most your employer has to pay for it is '+PCT+'% of a week\\'s pay, which on '+gbp(pay)+' a week is <b>'+gbp(pay*PCT/100)+'</b> in total, however much time you take.';
    else t+='The most your employer has to pay for it is '+PCT+'% of one week\\'s pay in total, however much time you take.';
    items.push(t+' Your contract may give more.');
  }else{
    items.push('<b>Time off to look for work:</b> the legal right needs 2 years with your employer by the end of your notice period. You can still ask. Your contract or your employer may allow it.');
  }
  items.push('<b>Another job with your employer:</b> if you are offered one you have the right to a '+TRIAL+'-week trial. If it is not suitable, say so in writing during the trial.');
  items.push('<b>Pay and notice:</b> see our <a href="../redundancy-pay-calculator/">redundancy pay calculator</a> and <a href="../notice-period-calculator/">notice period calculator</a>.');
  box('','Your rights in this redundancy',items);
});
})();
"""
for _k, _v in (("__FROM__", RR["collective_from"]), ("__SMALL__", RR["consult_days_small"]), ("__LARGE__", RR["consult_days_large"]), ("__BIG__", RR["large_from"]),
               ("__PCT__", RR["timeoff_pay_percent"]), ("__TRIAL__", RR["trial_weeks"]), ("__AWARD__", RR["protective_award_days"])):
    RR_JS = RR_JS.replace(_k, str(_v))
g_rr = f"""
<h1>Redundancy rights: consultation, fair selection, another job and time off to look for work</h1>
<p class="lead">Redundancy pay is only one of your rights. Your employer must also consult you, choose people fairly, offer you any suitable job it has, give you notice, and let you take time off to look for work if you have been there {RR["timeoff_years"]} years. This page sets out each right as Acas and GOV.UK describe it, in plain English.</p>
<dl class="facts">
<div><dt>Consultation</dt><dd>Always. Collective rules for {RR["collective_from"]} or more redundancies</dd></div>
<div><dt>Selection</dt><dd>Must be fair and objective, and never for a banned reason</dd></div>
<div><dt>Another job</dt><dd>A suitable vacancy must be offered, with a {RR["trial_weeks"]}-week trial</dd></div>
<div><dt>Time off to job hunt</dt><dd>After {RR["timeoff_years"]} years. Pay limited to {RR["timeoff_pay_percent"]}% of a week's pay</dd></div>
</dl>

<div class="card" id="redundancy-tool">
<h2 style="margin-top:0">Check your consultation and time off</h2>
<label for="rnum">How many people does your employer propose to make redundant?<span class="hint">At your workplace, within 90 days. Leave empty if you do not know.</span></label>
<input type="number" id="rnum" min="1" step="1" inputmode="numeric">
<label for="rstart">Date collective consultation started<span class="hint">Optional. Only used for 20 or more redundancies.</span></label>
<input type="date" id="rstart">
<label for="ryears">Will you have worked there for {RR["timeoff_years"]} years or more by the end of your notice?</label>
<select id="ryears">
<option value="yes">Yes</option>
<option value="no">No</option>
</select>
<label for="rpay">Your weekly pay before tax, in pounds<span class="hint">Optional. Shows the most your employer must pay for time off to look for work.</span></label>
<input type="number" id="rpay" min="0" step="0.01" inputmode="decimal">
<button id="rgo" type="button">Show my rights</button>
<div id="rout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2 id="genuine">When it really is redundancy</h2>
<ul>
<li>GOV.UK says: "Redundancy is a form of dismissal from your job."</li>
<li>Acas says: "Redundancy is usually a type of dismissal when a role is no longer needed."</li>
<li><b>The three situations.</b> Acas says an employer should only consider redundancies if part or all of the organisation is closing or has already closed, is changing the types or number of roles needed to do certain work, or is changing location.</li>
<li><b>If the real reason is something else,</b> Acas says: "If the main reason for your dismissal is something else, for example, your performance or conduct, it's not redundancy." Then our guide to <a href="../how-to-dismiss-an-employee-fairly/">the steps an employer must follow</a> applies.</li>
<li><b>Employees only.</b> Acas says: "Redundancy only applies to those with the legal status of employee." It says agency workers, casual workers and people on zero-hours contracts are not likely to be employees.</li>
</ul>

<h2 id="consultation">Your right to be consulted</h2>
<ul>
<li>GOV.UK says you are entitled to a consultation with your employer, covering why you are being made redundant and any alternatives to redundancy.</li>
<li><b>Fewer than {RR["collective_from"]} redundancies.</b> Acas says the employer "should inform and consult with you individually". It says: "There are no rules in legislation about how long individual consultation lasts."</li>
<li>Acas says the employer should hold a meeting with you in private at least once.</li>
<li><b>What to talk about.</b> Acas lists ways to avoid or reduce redundancies, how people will be selected, any issues you have with the process, and time off to look for a new job or training.</li>
<li><b>It must be genuine.</b> Acas says the employer must listen to your ideas and try to come to an agreement with you, but: "They do not have to agree to any ideas you suggest."</li>
<li><b>Bringing someone.</b> Acas says: "You can ask your employer if you can bring someone with you to your meeting. Your employer might not agree to this."</li>
</ul>

<h2 id="collective">Collective consultation: {RR["collective_from"]} or more redundancies</h2>
<ul>
<li>Acas says: "If your employer is proposing to make 20 or more redundancies, they must hold collective consultation."</li>
<li><b>The test.</b> Acas says it applies where the employer is proposing {RR["collective_from"]} or more redundancies within a {RR["collective_window_days"]} day period, in one establishment.</li>
<li><b>Who is consulted.</b> Recognised trade union representatives, or employee representatives if there is no recognised union. Acas says employers should also consult employees individually.</li>
<li><b>When it must start.</b> GOV.UK says that for {RR["collective_from"]} to {RR["large_from"]-1} redundancies the consultation must start at least {RR["consult_days_small"]} days before any dismissals take effect, and for {RR["large_from"]} or more at least {RR["consult_days_large"]} days. The Acas guide for employers gives the same numbers of days.</li>
<li><b>How long it lasts.</b> Acas tells employers: "There are no rules for how long consultation must last." It says that if consultation finishes sooner, no one may be made redundant before the end of the {RR["consult_days_small"]} or {RR["consult_days_large"]} days.</li>
<li><b>Who counts towards the {RR["collective_from"]}.</b> Acas says the count includes people who volunteer for redundancy and people being moved to other roles. It tells employers: "You should not stagger redundancies to avoid consultation."</li>
<li><b>The government must be told too.</b> Acas says employers must by law inform the Redundancy Payments Service about planned redundancies, and could be fined if they do not.</li>
<li><b>What it must cover.</b> GOV.UK lists ways to avoid redundancies, the reasons for them, how to keep the number of dismissals to a minimum, and how to limit the effects, for example by offering retraining.</li>
<li><b>Fixed-term contracts.</b> GOV.UK says the employer does not need to include you in collective consultation unless it is ending your contract early because of redundancy.</li>
<li><b>If the employer does not consult.</b> Acas says a tribunal could order a "protective award". It says: "From 6 April 2026, this can be up to 180 days' pay for each affected employee."</li>
<li>Acas says: "Employees do not need 2 years' service to be entitled to a protective award."</li>
</ul>

<h2 id="selection">How you are selected</h2>
<ul>
<li>GOV.UK says: "Your employer should use a fair and objective way of selecting you for redundancy."</li>
<li><b>Selection pools.</b> Acas says an employer might group similar roles together in a "selection pool", and use agreed criteria to choose from it.</li>
<li><b>Fair criteria.</b> Acas says they should be fair, based on facts that can be measured, and not affected by personal opinions. Its examples are standard of work or performance; skills, qualifications or expertise; attendance record; and disciplinary record.</li>
<li><b>Attendance.</b> Acas says an attendance record "must be accurate and not include absences related to disability, pregnancy or maternity".</li>
<li><b>Last in, first out.</b> GOV.UK lists it as one method, and warns: "If your employer uses 'last in, first out', make sure it's not discrimination". Its example is where only young people are made redundant.</li>
<li><b>No selection needed</b> if your job no longer exists, GOV.UK says, for example because the whole operation is closing.</li>
<li><b>Asked to reapply for your own job?</b> GOV.UK says that if you do not apply or are not successful, "you'll still have a job until your employer makes you redundant".</li>
</ul>

<h2 id="unfair-reasons">Reasons that make selection unfair</h2>
<p>GOV.UK says your redundancy would be classed as an unfair dismissal if you were selected for any of these reasons:</p>
<ul>
<li>sex, gender reassignment, marital status, sexual orientation, race, disability, religion or belief, or age</li>
<li>being in a trade union, or not being in one</li>
<li>health and safety activities, or taking action on health and safety grounds</li>
<li>your working pattern, for example part-time or fixed-term</li>
<li>maternity leave, birth or pregnancy</li>
<li>paternity leave, parental leave or time off for dependants</li>
<li>using your legal rights at work</li>
<li>whistleblowing</li>
<li>taking part in lawful industrial action lasting 12 weeks or less</li>
<li>jury service</li>
<li>being a trustee of a company pension scheme</li>
</ul>
<p>Acas adds that an employer must not use criteria that indirectly discriminate. Its example is choosing people because they work flexibly, which it says could be sex discrimination.</p>

<h2 id="another-job">Another job with your employer</h2>
<ul>
<li>Acas says: "If there's a suitable alternative vacancy, your employer must offer it to you or someone else who is being made redundant." It says: "You should not have to apply for the role."</li>
<li>GOV.UK says not offering suitable alternative employment that is available could make the redundancy an unfair dismissal.</li>
<li><b>What makes it suitable.</b> GOV.UK lists how similar the work is, the terms of the job, your skills, abilities and circumstances, and the pay, status, hours and location.</li>
<li><b>First offer for some people.</b> Acas says the employer must first offer the role to any employees "who are pregnant or taking maternity, shared parental or adoption leave". See <a href="#protection">extra protection</a> below.</li>
<li><b>When it must start.</b> Acas says: "The alternative role must start within 4 weeks of your current role ending." If not, it says you still count as redundant and should get redundancy pay.</li>
<li><b>The trial.</b> Acas says: "You have the right to a 4-week trial period in an alternative role."</li>
<li><b>A longer trial.</b> If you need training, a longer trial can be agreed. Acas says it "must be agreed in writing and have a clear end date". GOV.UK says it must be agreed in writing before the trial starts.</li>
<li><b>If it is not suitable, say so in writing.</b> Acas says: "If you do not, you could lose your right to redundancy pay." GOV.UK says you lose the right to statutory redundancy pay if you do not give notice within the {RR["trial_weeks"]}-week trial.</li>
<li><b>Turning a job down.</b> GOV.UK says you may lose statutory redundancy pay if you unreasonably turn down suitable alternative employment. Acas gives lower pay and disruption to family life as examples of good reasons.</li>
</ul>

<h2 id="protection">Extra protection if you are pregnant or a new parent</h2>
<ul>
<li>Acas says: "Pregnant employees and some new parents have special protection in a redundancy situation."</li>
<li><b>What it is.</b> Acas says the employer must offer them a suitable alternative vacancy, if there is one, and that anyone with this protection has priority over other employees.</li>
<li><b>Who.</b> Employees who are pregnant, or taking maternity leave, adoption leave, shared parental leave, neonatal care leave or bereaved partner's paternity leave. Acas says it does not apply to other types of leave, such as paternity leave.</li>
<li><b>Pregnancy and maternity.</b> Acas says the protection starts when the employee tells the employer they are pregnant, and ends {RR["protection_months"]} months from the exact date the baby is born. If the employer was not given the exact date, it ends {RR["protection_months"]} months from the expected week of childbirth.</li>
<li><b>Adoption leave.</b> It starts on the day adoption leave begins and ends {RR["protection_months"]} months from the date the placement starts.</li>
<li><b>Shared parental leave, neonatal care leave and bereaved partner's paternity leave.</b> It starts on the day the leave begins. With less than {RR["protection_min_leave_weeks"]} weeks of leave it ends on the last day of the leave. With {RR["protection_min_leave_weeks"]} weeks or more in one go it ends {RR["protection_months"]} months from the birth or placement.</li>
<li><b>After a miscarriage or stillbirth.</b> Acas says that after a miscarriage in the first 24 weeks the protection ends {RR["miscarriage_weeks"]} weeks from the end of the pregnancy, and that after a stillbirth after 24 weeks it ends {RR["protection_months"]} months from the date of the birth.</li>
<li><b>If the vacancy is not offered.</b> Acas says "it might be automatically unfair dismissal", and for someone who is pregnant or on maternity leave it could also be pregnancy and maternity discrimination.</li>
</ul>

<h2 id="time-off">Time off to look for work</h2>
<ul>
<li><b>Who.</b> GOV.UK says you can take time off if you have been continuously employed for {RR["timeoff_years"]} years by the date your notice period ends. Acas says you also need the legal status of employee.</li>
<li><b>What for.</b> Acas says a reasonable amount of time off to look and apply for another job, and to arrange and do training.</li>
<li><b>Ask during your notice.</b> Acas says: "You need to request this time off during your notice period."</li>
<li><b>How much time.</b> Neither page gives a number. Acas says it depends on your circumstances, such as how hard it will be to find work and how long your notice is.</li>
<li><b>Pay.</b> Acas says: "Pay for time off to look for work or training is limited to 40% of a week's pay." It says the employer does not have to pay more unless your contract says so.</li>
<li><b>GOV.UK's example:</b> if you work 5 days a week and take 4 days off in total during your notice, your employer only has to pay you for the first 2 days.</li>
</ul>

<h2 id="notice">Notice, and leaving early</h2>
<ul>
<li>GOV.UK says: "You must be given a notice period before your employment ends." Our <a href="../notice-period-calculator/">notice period calculator</a> works out the legal minimum.</li>
<li><b>Not before consultation ends.</b> Acas says of employers: "They can only give notice once they've finished the consultation and selection process."</li>
<li><b>It cannot be taken back</b> without your agreement. Acas says that once notice of redundancy is given, with the date your job will end, "they cannot withdraw it unless you agree."</li>
<li><b>Leaving early for a new job.</b> Acas says: "To leave early and still get your redundancy pay, you need to give 'counter-notice' during the 'obligatory period'." It must be in writing.</li>
<li>Acas says the obligatory period is "the period equal to your normal notice period, counting back from your dismissal date."</li>
<li><b>Redundancy pay.</b> Our <a href="../redundancy-pay-calculator/">redundancy pay calculator</a> works out the statutory amount.</li>
</ul>

<h2 id="unfair">If you think your redundancy is unfair</h2>
<ol>
<li><b>Appeal.</b> GOV.UK says: "You can appeal if you feel that you've been unfairly selected. Write to your employer explaining the reasons."</li>
<li><b>Do it quickly.</b> Acas says to appeal in writing within a reasonable timescale, and that "5 days could be reasonable."</li>
<li><b>No appeals process?</b> Acas says: "Even if there's no appeals process, you can still write to your employer with the reasons you think the redundancy is unfair."</li>
<li><b>A tribunal claim.</b> Acas lists grounds: you were unfairly selected, the employer did not follow a fair process, did not hold genuine and meaningful consultation, failed to consider alternatives, or failed to offer you a suitable role that was available.</li>
<li><b>Mind the time limit.</b> Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> shows the usual deadline, and the <a href="../unfair-dismissal-checker/">unfair dismissal checker</a> shows whether you have been in the job long enough to claim.</li>
</ol>

<h2 id="help">Help finding a new job</h2>
<ul>
<li>GOV.UK says the Jobcentre Plus Rapid Response Service can help with CVs, benefits, training and work trials, from when you suspect redundancy until up to 13 weeks after.</li>
<li>Scotland and Wales have their own services. Acas names PACE in Scotland and ReAct+ in Wales.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Check it is a real redundancy:</b> a closure, fewer or different roles, or a change of location. A performance or conduct problem needs a disciplinary procedure instead.</li>
<li><b>Consult before you decide.</b> Individually for fewer than {RR["collective_from"]} redundancies, with a private meeting at least once. Collectively as well for {RR["collective_from"]} or more.</li>
<li><b>Start collective consultation in time:</b> at least {RR["consult_days_small"]} days before any dismissal takes effect for {RR["collective_from"]} to {RR["large_from"]-1} redundancies, and {RR["consult_days_large"]} days for {RR["large_from"]} or more. The protective award for getting it wrong can be up to {RR["protective_award_days"]} days' pay for each person.</li>
<li><b>Use criteria that can be measured,</b> and leave out absences linked to disability, pregnancy or maternity.</li>
<li><b>Offer any suitable vacancy,</b> first to anyone who is pregnant or on maternity, shared parental or adoption leave. Give a {RR["trial_weeks"]}-week trial.</li>
<li><b>Give notice only after consultation and selection are finished.</b></li>
<li><b>Allow reasonable time off to look for work</b> for employees with {RR["timeoff_years"]} years, and offer an appeal.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{RR_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{RR_NOT}
</ul>
"""
faq_rr = [
    ("Does my employer have to consult me before making me redundant?",
     "GOV.UK says you are entitled to a consultation with your employer, covering why you are being made redundant and any alternatives. Acas says that for fewer than 20 redundancies the employer should inform and consult with you individually, and for 20 or more it must hold collective consultation."),
    ("How long does redundancy consultation have to last?",
     "Acas says there are no rules in legislation about how long individual consultation lasts. GOV.UK says collective consultation must start at least 30 days before any dismissals take effect for 20 to 99 redundancies, and at least 45 days for 100 or more."),
    ("Can I take time off to look for a new job during redundancy?",
     "GOV.UK says that if you have been continuously employed for 2 years by the date your notice period ends, you can take a reasonable amount of time off to look for another job or arrange training. The most the employer has to pay is 40% of one week's pay, however much time you take."),
    ("Do I have to accept another job my employer offers instead of redundancy?",
     "Acas says you do not have to take the job if you do not think it is suitable, but you need to tell your employer in writing. GOV.UK says you may lose statutory redundancy pay if you unreasonably turn down suitable alternative employment. You have the right to a 4-week trial."),
    ("What reasons make selection for redundancy unfair?",
     "GOV.UK lists reasons including sex, race, disability, age, pregnancy or maternity leave, trade union membership, working part-time or fixed-term, whistleblowing and using your legal rights. It says a redundancy for one of those reasons would be classed as an unfair dismissal."),
    ("What can I do if my employer did not consult properly?",
     "GOV.UK says you can make a claim to an employment tribunal. Acas says that where collective consultation was required, the employer could be ordered to pay a protective award of up to 180 days' pay for each affected employee from 6 April 2026."),
]
RR_SOURCES = (
    f'<p>Sources: GOV.UK\'s guide "Redundancy: your rights": <a href="{SRC["govuk_red"]}" rel="noopener">overview</a>, '
    f'<a href="{SRC["govuk_red_selected"]}" rel="noopener">being selected</a>, '
    f'<a href="{SRC["govuk_red_consultation"]}" rel="noopener">consultation</a>, '
    f'<a href="{SRC["govuk_red_alternative"]}" rel="noopener">suitable alternative employment</a>, '
    f'<a href="{SRC["govuk_redundancy_notice"]}" rel="noopener">notice periods</a> and '
    f'<a href="{SRC["govuk_red_help"]}" rel="noopener">help finding a new job</a> (no date shown); and the Acas guide "Your rights during redundancy": '
    f'<a href="{SRC["acas_red"]}" rel="noopener">when redundancy can happen</a>, '
    f'<a href="{SRC["acas_red_consult"]}" rel="noopener">how your employer must consult</a>, '
    f'<a href="{SRC["acas_red_selected"]}" rel="noopener">how you\'re selected</a>, '
    f'<a href="{SRC["acas_red_notice"]}" rel="noopener">when you\'re given notice</a>, '
    f'<a href="{SRC["acas_red_alternative"]}" rel="noopener">suitable alternative employment</a>, '
    f'<a href="{SRC["acas_red_appeal"]}" rel="noopener">appealing a redundancy</a> and '
    f'<a href="{SRC["acas_red_newjob"]}" rel="noopener">finding a job with a new employer</a> (each last updated 16 November 2026); Acas on '
    f'<a href="{SRC["acas_red_protection"]}" rel="noopener">redundancy protection for pregnancy and new parents</a> (7 April 2026); and the Acas guide for employers on collective consultation: '
    f'<a href="{SRC["acas_cc"]}" rel="noopener">when you must consult</a>, '
    f'<a href="{SRC["acas_cc_when"]}" rel="noopener">when to begin</a>, '
    f'<a href="{SRC["acas_cc_how"]}" rel="noopener">how to hold it</a> and '
    f'<a href="{SRC["acas_cc_fail"]}" rel="noopener">failure to consult</a> (30 October 2026). Checked on {RR_CHECKED}.</p>')
guide("redundancy-rights/",
      "Redundancy rights: consultation, fair selection and time off",
      "Plain-English guide to your rights in a redundancy beyond the pay: consultation, the 30 and 45 day rules, fair selection, suitable alternative work and the 4-week trial, time off to look for work, and what to do if it is unfair. With a tool.",
      g_rr, faq_rr, [], RR_JS, checked=RR_CHECKED, sources_html=RR_SOURCES)

# ---------- Changes to an employment contract ----------
# The tool writes a short "working under protest" letter from what the reader types. Nothing is sent anywhere. The three things the
# letter says are the three Acas lists (see contract_changes in facts.json): I do not agree, I am working under protest, and I may
# need to consider taking legal action. With a date, the tool also shows one month from the change (Acas: put in writing within 1 month).
CT = facts["contract_changes"]
CT_CHECKED = "1 December 2026"
CT_NOT = "\n".join(f"<li>{e(x)}</li>" for x in CT["official_pages_do_not_say"])
CT_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in CT["where_the_pages_differ"])
CT_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
function v(i){return $(i).value.replace(/\\s+$/,'').replace(/^\\s+/,'');}
function warn(t){$('cmsg').innerHTML='<div class="result warn"><div class="big">'+t+'</div></div>';$('cletterwrap').style.display='none';}
$('cgo').addEventListener('click',function(){
  var to=v('cto'),what=v('cwhat'),name=v('cname'),d=parseDay($('cdate').value),pay=$('cpay').checked;
  if(!what){warn('Say what has changed');return;}
  var today=new Date().toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
  var L=[today,'','Dear '+(to||'[name of your manager, HR manager or employer]')+',','','I am writing about a change to my terms and conditions of employment'+(d?', which took effect on '+nice(d):'')+':','',what,'',
    'I do not agree to this change. I am continuing to work, but I am working under protest. My continuing to work does not mean that I accept the change.','',
    'I would like to resolve this with you and I am happy to meet to talk about other options. If we cannot resolve it, I may need to consider taking legal action.','',
    'Yours sincerely,','',name||'[your name]'];
  $('cletter').value=L.join('\\n');
  var items=['Read it through, change anything you like, then copy it into an email or a document. Keep a copy, and note the day you sent it.',
    '<b>Say it again regularly.</b> Acas says to tell your employer in writing on a regular basis while the disagreement goes on'+(pay?'. As the change affects your pay, Acas suggests every time you get paid.':', for example every time you get paid if the change affects your pay.'),
    '<b>Not for long.</b> Acas says you should normally only work under protest for a short time, while you try to resolve it or take legal action.'];
  if(d)items.push('<b>In writing within __M__ month.</b> Acas says an employer must put a change to your main terms in writing within __M__ month of the change. By our count that is by '+nice(addMonths(d,__M__))+'.');
  if(pay)items.push('<b>If your pay has gone down,</b> see our page on <a href="../payslips-and-deductions-from-pay/">payslips and deductions from pay</a>.');
  $('cmsg').innerHTML='<div class="result"><div class="big">Your letter is below</div><ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul></div>';
  $('cletterwrap').style.display='block';$('cmsg').scrollIntoView({behavior:'smooth',block:'nearest'});
});
$('ccopy').addEventListener('click',function(){
  var t=$('cletter');t.focus();t.select();
  var done=function(){$('ccopy').textContent='Copied';setTimeout(function(){$('ccopy').textContent='Copy the letter';},2000);};
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t.value).then(done,function(){try{document.execCommand('copy');done();}catch(x){}});}
  else{try{document.execCommand('copy');done();}catch(x){}}
});
})();
"""
CT_JS = CT_JS.replace("__M__", str(CT["write_months"]))
g_ct = f"""
<h1>Changes to your employment contract: when your employer can change your pay, hours or place of work</h1>
<p class="lead">Your employer cannot usually change your contract unless you agree. If a change is pushed through anyway, carrying on as normal without objecting can count as accepting it. This page sets out what Acas and GOV.UK say about agreeing a change, clauses that allow one, what to do if you do not agree, and "fire and rehire", in plain English. It has a tool that writes a letter saying you are working under protest.</p>
<dl class="facts">
<div><dt>The rule</dt><dd>Both sides usually have to agree</dd></div>
<div><dt>In writing</dt><dd>Within {CT["write_months"]} month of a change to your main terms</dd></div>
<div><dt>If you do not agree</dt><dd>Say so in writing. Silence can count as agreeing</dd></div>
<div><dt>Fire and rehire</dt><dd>A last resort. The law is expected to change in March 2027</dd></div>
</dl>

<div class="card" id="protest-tool">
<h2 style="margin-top:0">Write a "working under protest" letter</h2>
<label for="cto">Who is the letter to?<span class="hint">Your manager, the HR manager or your employer.</span></label>
<input type="text" id="cto" autocomplete="off" {GR_FIELD}>
<label for="cwhat">What has changed?<span class="hint">For example: my hours have been cut from 37 to 30 a week, or my place of work has been moved.</span></label>
<textarea id="cwhat" rows="4" {GR_FIELD}></textarea>
<label for="cdate">Date the change took effect<span class="hint">Optional.</span></label>
<input type="date" id="cdate">
<label class="tick"><input type="checkbox" id="cpay"> <span>The change affects my pay</span></label>
<label for="cname">Your name</label>
<input type="text" id="cname" autocomplete="off" {GR_FIELD}>
<button id="cgo" type="button">Write the letter</button>
<div id="cmsg" aria-live="polite"></div>
<div id="cletterwrap" style="display:none">
<label for="cletter">Your letter</label>
<textarea id="cletter" rows="16" {GR_FIELD}></textarea>
<button id="ccopy" type="button">Copy the letter</button>
</div>
</div>
<p>Nothing you type leaves your phone or computer. The letter is put together on this page and is not saved or sent anywhere.</p>

<h2 id="agree">Both sides usually have to agree</h2>
<ul>
<li>GOV.UK says: "Usually, the employer and employee both need to agree to any contract changes."</li>
<li>GOV.UK tells employers: "You must get an employee's agreement if you want to make changes to their contract."</li>
<li><b>Agreement under pressure does not count.</b> Acas says any contract change agreed "under duress" will not be legally enforceable.</li>
<li><b>When you can insist.</b> GOV.UK says an employee can insist on a change that is covered by a legal right. Its example is not working on a Sunday.</li>
</ul>

<h2 id="clauses">Clauses that let your employer make a change</h2>
<ul>
<li>GOV.UK says: "Flexibility clauses are terms in a contract that give employers the right to change some conditions of employment, for example relocation."</li>
<li>Acas says these are sometimes called "flexibility" or "variation" clauses. Its examples are that your working days or work location can be changed.</li>
<li><b>Only reasonable changes.</b> GOV.UK says: "Employers can only use flexibility clauses to make reasonable changes."</li>
<li>GOV.UK's example: an employer could not use a flexibility clause to insist on an employee moving to another country to work with 1 week's notice.</li>
<li>Acas says moving someone at short notice to a place outside reasonable commuting distance "might be a breach of contract even if there is a flexibility clause".</li>
<li>Acas says a clause should be clear and easy to understand, and should give a reasonable notice period before a change.</li>
<li>Acas says using a clause without regard to someone's individual circumstances could sometimes be unlawful discrimination.</li>
</ul>

<h2 id="union">Changes agreed with a trade union</h2>
<ul>
<li>GOV.UK says employers must write to their staff about any changes to collective agreements with trade unions or staff associations.</li>
<li>GOV.UK says those changes might affect your pay and working hours "whether or not they're a member of the union or staff association."</li>
<li>Acas says an employer must not make offers straight to you to give up terms covered by a collective agreement, unless it has followed the agreed bargaining procedure and genuinely believes it is exhausted.</li>
</ul>

<h2 id="consult">What your employer should do before changing anything</h2>
<ul>
<li><b>Tell you.</b> Acas says an employer proposing changes must inform the employees and workers who might be affected, and any relevant employee representatives.</li>
<li><b>What you should be told.</b> Acas lists what the changes are, who might be affected, why the employer believes they may be needed, when they would start, and any other options that have been considered.</li>
<li><b>Consult you.</b> Acas says: "Consultation must always be a genuine and meaningful two-way discussion".</li>
<li>Acas says that unless representatives are negotiating for you, "your employer should always consult directly with you."</li>
<li>GOV.UK says employers should explain the reasons for changes and listen to alternative ideas from employees.</li>
</ul>

<h2 id="agreed">If you agree to the change</h2>
<ul>
<li>Acas says: "By law, your employer must put a change in writing within 1 month of the change."</li>
<li>Acas says: "If a change only affects you, your employer must write to you individually."</li>
<li>GOV.UK says employers must write to their employees within a month to tell them exactly what has changed.</li>
<li>For what must be in writing in the first place, see our page on the <a href="../written-statement-of-employment/">written statement of employment particulars</a>.</li>
</ul>

<h2 id="difficult">If you cannot agree</h2>
<ul>
<li>Acas says to "continue to explore all options for as long as is reasonably possible."</li>
<li><b>Ideas Acas gives:</b> the change could be introduced gradually rather than all at once, or on a temporary basis only, or there may be a solution that does not need a contract change at all.</li>
<li>If talking does not work, our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> has a letter you can use.</li>
</ul>

<h2 id="imposed">If a change is made without your agreement</h2>
<ul>
<li><b>Silence can count as agreeing.</b> GOV.UK says: "If an employee disagrees with new terms and conditions but does not say or do anything, this may count as agreeing to the changes."</li>
<li>Acas says that even if you do not sign anything, your actions could legally count as agreeing if you carry on working under the changed terms and do not put in writing to your employer that you object.</li>
<li><b>Working under protest.</b> Acas says this is "when you continue to work for your employer but make it clear to them that you do not agree to the change".</li>
<li><b>How.</b> Acas says to tell your employer in writing that you do not agree, that you are working under protest, and that you may need to consider taking legal action. The tool above writes that letter.</li>
<li><b>Keep saying it.</b> Acas says to do this on a regular basis while the disagreement goes on, for example "every time you get paid, if the change affects your pay."</li>
<li><b>Not for long.</b> Acas says: "You should normally only work under protest for a short time".</li>
</ul>

<h2 id="claims">Claims you might be able to make</h2>
<ul>
<li><b>Breach of contract.</b> GOV.UK says an employee may be able to take a case to a civil court or an employment tribunal.</li>
<li>GOV.UK says a tribunal can only take a breach of contract claim once the job has ended: "Usually, employees must make a claim to a tribunal within 6 months of ending their employment." It says the most a tribunal can award for it is £{CT["claim_cap"]:,}.</li>
<li><b>Unlawful deduction from wages,</b> if the change affects your pay. See our page on <a href="../payslips-and-deductions-from-pay/">payslips and deductions from pay</a>.</li>
<li><b>Discrimination.</b> Acas lists this as a possible claim.</li>
<li><b>Unfair dismissal while still in the job.</b> Acas says that if an imposed change makes your terms significantly worse than before, you might be able to claim unfair dismissal while continuing to work under the changed terms. It calls this "a very complex claim to make."</li>
<li><b>Resigning.</b> Acas says that if you believe an imposed change seriously breaches your contract, you might be able to resign and claim constructive dismissal. It warns: "Before resigning, you should get legal advice." and "A constructive dismissal claim can be very difficult to win at a tribunal." Our page on <a href="../constructive-dismissal/">constructive dismissal</a> has more.</li>
<li>Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> shows the usual deadline, and the <a href="../unfair-dismissal-checker/">unfair dismissal checker</a> shows whether you have been in the job long enough.</li>
</ul>

<h2 id="fire-and-rehire">Fire and rehire</h2>
<ul>
<li>Acas says: "Fire and rehire means dismissing you, then rehiring you on worse terms and conditions." The legal term is dismissal and re-engagement.</li>
<li><b>A last resort.</b> Acas says: "Your employer should only do this as a last resort." GOV.UK also calls it a last resort.</li>
<li><b>Consultation first.</b> Acas says the employer must have made all reasonable attempts to reach agreement through a full and thorough consultation.</li>
<li><b>It is still a dismissal.</b> Acas says that for it to be fair the employer must have a fair reason, follow a fair dismissal procedure, give the right amount of notice and offer a right of appeal. It says: "This applies even if you accept a new contract and continue to work for your employer."</li>
<li><b>You can say no.</b> Acas says: "You do not have to accept your employer's offer to be rehired on new terms."</li>
<li><b>If you accept,</b> Acas says you will usually keep your period of continuous employment.</li>
<li><b>{CT["collective_from"]} or more people.</b> Acas says the employer must by law collectively consult if it proposes to fire and rehire {CT["collective_from"]} or more employees at one establishment within 90 days: at least {CT["consult_days_small"]} days before the first proposed dismissal for {CT["collective_from"]} to 99 employees, and at least {CT["consult_days_large"]} days for 100 or more.</li>
<li><b>The Code of Practice.</b> Acas says that if the employer has unreasonably failed to follow the Code of Practice on dismissal and re-engagement, an employment tribunal could increase an award by up to {CT["code_percent"]}%.</li>
<li>Our <a href="../notice-period-calculator/">notice period calculator</a> works out the notice you are owed, and our guide to <a href="../how-to-dismiss-an-employee-fairly/">a fair dismissal</a> sets out the steps.</li>
</ul>

<h2 id="planned">Planned: a change to the law on fire and rehire</h2>
<p><b>This is not the law yet.</b> On its page last updated on 27 October 2026, Acas says:</p>
<ul>
<li>"The law on fire and rehire is expected to change sometime in March 2027."</li>
<li>"The government has not given an exact date yet."</li>
<li>"In most cases, fire and rehire will become an automatically unfair dismissal."</li>
<li>Acas says it will publish detailed advice on the new law in December 2026. We will read it and update this page.</li>
</ul>

<h2 id="you-ask">If you want a change yourself</h2>
<ul>
<li>GOV.UK says: "Explain to your employer why you want to make the changes."</li>
<li>For a change to your hours, days or place of work, see our page on <a href="../flexible-working-request/">flexible working requests</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Get agreement.</b> GOV.UK says you must get an employee's agreement to change their contract.</li>
<li><b>Tell people early and consult properly:</b> what the change is, who it affects, why, when, and what else you have considered.</li>
<li><b>A flexibility clause only covers reasonable changes,</b> with reasonable notice, and with thought for each person's circumstances.</li>
<li><b>Put an agreed change in writing within {CT["write_months"]} month.</b></li>
<li><b>Do not go round a recognised union</b> with direct offers on terms covered by a collective agreement.</li>
<li><b>Fire and rehire is a last resort.</b> Follow the Code of Practice, and consult collectively for {CT["collective_from"]} or more people. The law is expected to change in March 2027.</li>
<li>If you take on new starters, see <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{CT_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{CT_NOT}
</ul>
"""
faq_ct = [
    ("Can my employer change my contract without my agreement?",
     "GOV.UK says that usually the employer and employee both need to agree to any contract changes. A flexibility clause in the contract may let an employer change some conditions, but GOV.UK says employers can only use flexibility clauses to make reasonable changes."),
    ("What should I do if my employer changes my contract without asking?",
     "Acas says to tell your employer in writing that you do not agree, that you are working under protest and that you may need to consider taking legal action. GOV.UK says that if you disagree but do not say or do anything, this may count as agreeing to the changes."),
    ("What does working under protest mean?",
     "Acas says working under protest is when you continue to work for your employer but make it clear to them that you do not agree to the change. It says you should normally only work under protest for a short time, and should tell your employer in writing on a regular basis."),
    ("Does my employer have to put a contract change in writing?",
     "Acas says that by law your employer must put a change in writing within 1 month of the change. GOV.UK says employers must write to their employees within a month to tell them exactly what has changed."),
    ("Is fire and rehire legal?",
     "Acas says an employer should only dismiss and rehire as a last resort, after making all reasonable attempts to reach agreement. It says the law is expected to change sometime in March 2027, when in most cases fire and rehire will become an automatically unfair dismissal. The government has not given an exact date."),
    ("Can I resign if my employer changes my contract?",
     "Acas says that if you believe an imposed change seriously breaches your contract, you might be able to resign and claim constructive dismissal. It says you should get legal advice before resigning, and that a constructive dismissal claim can be very difficult to win."),
]
CT_SOURCES = (
    f'<p>Sources: GOV.UK\'s guide "Changing an employment contract": <a href="{SRC["govuk_contract_agree"]}" rel="noopener">getting agreement</a>, '
    f'<a href="{SRC["govuk_contract_making"]}" rel="noopener">making changes</a> and '
    f'<a href="{SRC["govuk_contract_problems"]}" rel="noopener">dealing with problems</a> (no date shown); and the Acas guide "Changes to your contract": '
    f'<a href="{SRC["acas_contract_proposes"]}" rel="noopener">if your employer proposes changes</a>, '
    f'<a href="{SRC["acas_contract_consulting"]}" rel="noopener">consulting</a>, '
    f'<a href="{SRC["acas_contract_agreed"]}" rel="noopener">if changes are agreed</a>, '
    f'<a href="{SRC["acas_contract_difficult"]}" rel="noopener">if changes are difficult to agree</a>, '
    f'<a href="{SRC["acas_contract_without"]}" rel="noopener">if changes happen without your agreement</a>, '
    f'<a href="{SRC["acas_contract_fire"]}" rel="noopener">fire and rehire</a> and '
    f'<a href="{SRC["acas_contract_proposing"]}" rel="noopener">proposing changes to your employer</a> (each last updated 27 October 2026). Checked on {CT_CHECKED}.</p>')
guide("changes-to-employment-contract/",
      "Can my employer change my employment contract, pay or hours?",
      "Plain-English guide to contract changes at work: when an employer can change pay, hours or place of work, flexibility clauses, what to do if you do not agree, working under protest, and fire and rehire. With a tool that writes the letter.",
      g_ct, faq_ct, [], CT_JS, checked=CT_CHECKED, sources_html=CT_SOURCES)

# ---------- Sick leave and fit notes ----------
# How the tool counts (see sick_leave in facts.json): the first day off sick is day 1 and every calendar day counts, weekends and
# bank holidays too. Days 1 to 7 can be self-certified. A fit note is needed if the person is still off on day 8. GOV.UK says more
# than 4 weeks off may be considered long-term sick, so the tool shows the first day after 28 days.
SL = facts["sick_leave"]
SL_CHECKED = "1 December 2026"
SL_NOT = "\n".join(f"<li>{e(x)}</li>" for x in SL["official_pages_do_not_say"])
SL_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in SL["where_the_pages_differ"])
SL_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var SELF=__SELF__,LONG=__LONG__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('lout').innerHTML=h+'</div>';$('lout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
$('lgo').addEventListener('click',function(){
  var d=parseDay($('lstart').value),t=todayDay(),items=[];
  if(!d){box('warn','Enter the first day you were off sick',[]);return;}
  if(d>t){box('warn','Check the date',['The first day off sick is in the future.']);return;}
  var n=Math.round((t-d)/86400000)+1,last=addDays(d,SELF-1),need=addDays(d,SELF),lt=addDays(d,LONG*7);
  var cls='',big;
  if(n<=SELF){big='Day '+n+' of '+SELF+': you can self-certify';}
  else{cls='warn';big='Day '+n+': you need a fit note';}
  items.push('<b>Self-certifying covers up to '+nice(last)+'.</b> That is '+SELF+' days in a row, counting weekends, bank holidays and other days you do not work.');
  items.push('<b>Still off on '+nice(need)+'?</b> Then you have been ill for more than '+SELF+' days in a row and GOV.UK says you must give your employer a fit note. Acas says to hand it over on the 7th day, '+nice(last)+', or as soon as possible after.');
  if(n>SELF)items.push('<b>No fit note yet?</b> Acas says to contact your employer to explain why, and when you will be able to give it.');
  if(t>=lt)items.push('<b>You have been off for more than '+LONG+' weeks.</b> GOV.UK says an employee off sick for more than '+LONG+' weeks may be considered long-term sick. It says a long-term sick employee is still entitled to annual leave.');
  else items.push('<b>From '+nice(lt)+'</b> you would have been off for more than '+LONG+' weeks, which GOV.UK says may be considered long-term sick.');
  items.push('<b>Sick pay:</b> our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a> works out what you should get.');
  box(cls,big,items);
});
})();
"""
SL_JS = SL_JS.replace("__SELF__", str(SL["self_cert_days"])).replace("__LONG__", str(SL["long_term_weeks"]))
g_sl = f"""
<h1>Sick leave and fit notes: when you need one, what it says and going back to work</h1>
<p class="lead">For the first {SL["self_cert_days"]} days of an illness you can tell your employer yourself that you are not well enough to work. After that you need a fit note from a healthcare professional. This page sets out what GOV.UK and Acas say about self-certifying, fit notes, keeping in touch, going back to work, holiday while you are off and long-term sickness, in plain English.</p>
<dl class="facts">
<div><dt>First {SL["self_cert_days"]} days</dt><dd>You self-certify. No fit note needed</dd></div>
<div><dt>After {SL["self_cert_days"]} days</dt><dd>A fit note, counting weekends and days off</dd></div>
<div><dt>Going back</dt><dd>You do not need to be signed back to work</dd></div>
<div><dt>Long-term sick</dt><dd>More than {SL["long_term_weeks"]} weeks off, GOV.UK says</dd></div>
</dl>

<div class="card" id="fit-note-tool">
<h2 style="margin-top:0">When do I need a fit note?</h2>
<label for="lstart">First day you were off sick<span class="hint">Count the first day you were ill and off work, even if it was a weekend or a day you do not usually work.</span></label>
<input type="date" id="lstart">
<button id="lgo" type="button">Show my dates</button>
<div id="lout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2 id="self-certify">The first {SL["self_cert_days"]} days: self-certifying</h2>
<ul>
<li>Acas says: "If someone is off sick for 7 calendar days or less (including weekends), they do not need a fit note."</li>
<li>Acas says: "They can tell their employer they're not well enough to work. They do not need to provide medical evidence."</li>
<li><b>Confirming it afterwards.</b> GOV.UK says that when you return to work, your employer can ask you to confirm you have been off sick. It says: "They might need to fill in a form or send details of their sick leave by email."</li>
<li><b>Can an employer ask for a fit note sooner?</b> Acas says: "An employer should only ask their employee for a fit note from the 7th day of absence."</li>
<li>GOV.UK's fit note guidance says that if your employer requires medical evidence for the first 7 days, the healthcare professional may charge a fee, "and this cost should be covered by the employer."</li>
</ul>

<h2 id="fit-note">After {SL["self_cert_days"]} days: the fit note</h2>
<ul>
<li>GOV.UK says employees must give their employer a fit note "if they have been ill for more than 7 days in a row and have taken sick leave."</li>
<li><b>Every day counts.</b> GOV.UK says: "This includes non-working days, such as weekends and bank holidays."</li>
<li><b>Who can give one.</b> GOV.UK lists a GP or hospital doctor, a registered nurse, an occupational therapist, a pharmacist or a physiotherapist.</li>
<li><b>Cost.</b> GOV.UK says: "Fit notes are free if the employee has been ill for more than 7 days when they ask for one."</li>
<li><b>Paper or digital.</b> Acas says a fit note can be given by email or as a printed copy.</li>
<li><b>When to hand it over.</b> Acas says on the 7th day of the absence, or as soon as possible after. If there is a delay, tell your employer why and when you will have it.</li>
<li><b>Who to give it to.</b> Acas says: "In most cases employees should give fit notes to their manager or supervisor." If you are not comfortable with that, it says a senior manager or HR. It says fit notes must be kept confidential.</li>
<li><b>It is yours.</b> GOV.UK's guidance says: "The fit note belongs to you. Your employer can take a copy, if they want one, for their records."</li>
</ul>

<h2 id="what-it-says">What a fit note says</h2>
<ul>
<li>GOV.UK says: "The fit note will say the employee is either 'not fit for work' or 'may be fit for work'."</li>
<li><b>Not fit for work.</b> Acas says the healthcare professional should say how long the fit note lasts. When it runs out you go back if you are well enough, or get another fit note if you need more time.</li>
<li><b>May be fit for work.</b> GOV.UK says employers should discuss any changes that might help you return, "for example, different hours or tasks".</li>
<li><b>The four kinds of change</b> in GOV.UK's guidance: a phased return to work, altered hours, amended duties, and workplace adaptations such as working from home.</li>
<li>GOV.UK's guidance says: "These options are not binding on you, and you should feel free to discuss other options."</li>
<li><b>If your employer cannot make the changes.</b> GOV.UK says: "The employee must be treated as 'not fit for work' if there's no agreement on these changes." Acas says you do not need to get another fit note to show this.</li>
<li><b>If you are disabled.</b> Acas says the employer must put the recommendations in place if they are reasonable adjustments for a disabled employee.</li>
<li><b>A doctor's report.</b> Acas says an employer can ask for one, but: "The employer must have the employee's permission to do this."</li>
</ul>

<h2 id="how-long">How long a fit note lasts, and going back early</h2>
<ul>
<li>GOV.UK's guidance says that in the first six months of a health condition, "a fit note can only be issued for a maximum of three months at a time."</li>
<li><b>You can go back before it ends.</b> The guidance says you can go back to work at any time you feel able to, including before the end of the fit note, without going back to see your healthcare professional.</li>
<li><b>You do not need to be signed back.</b> The guidance says: "If you are fit for work, you do not need a fit note." It says a healthcare professional cannot give you a fit note saying you are fit for work.</li>
<li>Acas says the employer should talk with you to make sure you are not putting your health at risk by returning early.</li>
</ul>

<h2 id="in-touch">Keeping in touch while you are off</h2>
<ul>
<li>Acas says: "An employer can contact an employee who is off sick."</li>
<li>Acas says: "The employer and employee should agree what is an appropriate level of contact."</li>
<li><b>What to agree.</b> Acas says to agree how often the contact should be, how it is made ("by email, phone or face-to-face meetings") and who it is with. It says this might be your line manager, another manager or an HR manager.</li>
<li><b>Welfare meetings.</b> Acas says meetings while you are off might be called "welfare meetings".</li>
<li><b>If contact is too hard.</b> Of someone off with a mental health problem, Acas says: "The employee might find contact too difficult. In this situation, the employer could ask if there's someone else they can check in with." Its examples are a family member or close friend.</li>
<li><b>News from work.</b> Acas says employers should update employees who are off about promotion or other job opportunities, redundancies and reorganisations that could affect their job.</li>
<li>If you have been suspended rather than signed off, see our page on <a href="../suspended-from-work/">being suspended from work</a>.</li>
</ul>

<h2 id="return">Going back to work</h2>
<ul>
<li>Acas says: "When an employee returns to work after being off sick they should have a return to work meeting with their employer."</li>
<li><b>What the meeting is.</b> Acas says: "A return to work meeting is often just an informal chat between a worker and their manager." It also says: "It's not a legal requirement to have a return to work meeting."</li>
<li><b>What it covers.</b> Acas says it is a chance to make sure you are ready to return, talk about work updates from while you were off, see if you need any support, agree a plan for returning, and talk about what you would like other workers to know and what you want kept confidential.</li>
<li><b>You choose what to share.</b> Of the reasons for an absence, Acas says: "A worker does not have to tell them anything."</li>
<li><b>A phased return</b> is when you build back up gradually. See <a href="#phased-return">phased returns and pay</a> below.</li>
<li><b>If you are disabled.</b> GOV.UK says: "Employers must make changes to an employee's working conditions if they're disabled." Its examples are working shorter hours or adapting equipment.</li>
<li>For a lasting change to your hours or place of work, see our page on <a href="../flexible-working-request/">flexible working requests</a>.</li>
</ul>

<h2 id="phased-return">Phased returns and pay</h2>
<ul>
<li>Acas says: "A phased return to work is when someone who's been absent gradually builds up to returning to work."</li>
<li><b>What it can look like.</b> Acas's examples are "starting on reduced hours", "doing work that is different to their usual job" and "having a lighter workload".</li>
<li><b>How long.</b> Acas says: "The employer and the worker should agree how long it will be for." It says a fit note will usually give advice on how long, but the two of you should still discuss and agree it together.</li>
<li><b>Keep it under review.</b> Acas says: "The employer and worker should regularly review how the phased return is going."</li>
<li><b>Pay for the hours you work.</b> On reduced hours in your usual job, Acas says: "They should get their usual rate of pay for the hours they work."</li>
<li><b>Pay for the hours you do not work.</b> Acas says this depends on what you have agreed with your employer and on its policy. It lists full pay if the employer has agreed to it or its policy says so; company sick pay, if the employer offers it; or statutory sick pay if you are eligible and the employer offers neither.</li>
<li><b>Sick pay only covers whole days.</b> Acas says: "Statutory sick pay can only be paid for full non-working days. If someone works part of a day, they cannot be paid statutory sick pay for the rest."</li>
<li><b>A lighter workload.</b> Acas says "it's up to the employer and worker to agree on a rate of pay", and that the employer should put the agreement in writing, for example in a letter or email.</li>
<li><b>If you are disabled.</b> Acas says: "If a worker is disabled, their employer must also make reasonable adjustments to support them."</li>
</ul>

<h2 id="holiday">Holiday and sickness</h2>
<ul>
<li><b>You keep building up holiday.</b> GOV.UK says statutory holiday entitlement is built up while an employee is off work sick, "no matter how long they're off".</li>
<li><b>Carrying it over.</b> GOV.UK says: "Any statutory holiday entitlement that is not used because of illness can be carried over into the next leave year."</li>
<li><b>How much, and for how long.</b> Acas says: "Workers on long-term sick leave can carry over 4 weeks' unused holiday entitlement, unless the employer allows more to be carried over." It adds: "This holiday must be used within 18 months from the date it's carried over."</li>
<li><b>Ill on holiday.</b> GOV.UK says: "If they're ill just before or during their holiday, they can take it as sick leave instead."</li>
<li><b>Tell your employer.</b> Acas says: "A worker must report their sickness to their employer if they want to take any holiday as sick leave."</li>
<li><b>Taking holiday while off sick.</b> GOV.UK says: "An employee can ask to take their paid holiday for the time they're off work sick."</li>
<li><b>What you are paid for it.</b> Acas says that while on holiday the worker should get holiday pay. Sick leave can carry on afterwards.</li>
<li><b>It is your choice.</b> GOV.UK says: "Employers cannot force employees to take annual leave when they're eligible for sick leave."</li>
<li>Our <a href="../holiday-entitlement-calculator/">holiday entitlement calculator</a> works out how much holiday you get.</li>
</ul>

<h2 id="long-term">Long-term sickness and dismissal</h2>
<ul>
<li>GOV.UK says: "Employees who are off work sick for more than 4 weeks may be considered long-term sick."</li>
<li><b>Dismissal is a last resort.</b> GOV.UK says employers can dismiss an employee who is long-term sick as a last resort, but must first consider whether the employee can return to work, for example by working flexibly or part-time, or doing different or less stressful work.</li>
<li>GOV.UK says employers must also consult with employees about when they could return to work and whether their health will improve.</li>
<li>Acas says: "An employer should take steps to avoid dismissing an employee on the grounds of capability."</li>
<li>GOV.UK says: "An employee can take their case to an employment tribunal if they think they have been unfairly dismissed." Our <a href="../unfair-dismissal-checker/">unfair dismissal checker</a> shows whether you have been in the job long enough, and our guide to <a href="../how-to-dismiss-an-employee-fairly/">a fair dismissal</a> sets out the steps.</li>
</ul>

<h2 id="pay">Sick pay</h2>
<p>Our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a> works out what you should get and for how long. Your contract may give more.</p>

<h2>For employers</h2>
<ul>
<li><b>Do not ask for a fit note before the 7th day.</b> If you want medical evidence sooner, GOV.UK's guidance says you should cover any fee.</li>
<li><b>Read a "may be fit for work" note carefully.</b> Acas says the employer should carefully consider any fit note recommendations. If you cannot make the changes, treat the person as not fit for work.</li>
<li><b>Reasonable adjustments are a legal duty</b> for a disabled employee.</li>
<li><b>Agree how you will keep in touch,</b> and hold a return to work meeting.</li>
<li><b>Keep people who are off informed</b> about job opportunities, redundancies and reorganisations that could affect their job. Acas warns that it "could be disability discrimination" if an employee who is off sick because of a disability misses a promotion opportunity.</li>
<li><b>On a phased return,</b> agree the length and the pay, put it in writing and review it regularly.</li>
<li><b>Keep fit notes confidential.</b> You can take a copy, but the note belongs to the employee.</li>
<li><b>Do not make someone use holiday</b> when they are eligible for sick leave.</li>
<li><b>Before dismissing for long-term sickness,</b> consider other work or hours and consult the employee.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{SL_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{SL_NOT}
</ul>
"""
faq_sl = [
    ("How many days can I be off sick without a fit note?",
     "Acas says that if someone is off sick for 7 calendar days or less, including weekends, they do not need a fit note. GOV.UK says a fit note is needed if you have been ill for more than 7 days in a row, including non-working days such as weekends and bank holidays."),
    ("Who can give me a fit note?",
     "GOV.UK lists a GP or hospital doctor, a registered nurse, an occupational therapist, a pharmacist or a physiotherapist. It says fit notes are free if you have been ill for more than 7 days when you ask for one."),
    ("Can my employer ask for a sick note before 7 days?",
     "Acas says an employer should only ask for a fit note from the 7th day of absence. GOV.UK's fit note guidance says that if an employer requires medical evidence for the first 7 days, the healthcare professional may charge a fee and the cost should be covered by the employer."),
    ("Do I need a fit note to go back to work?",
     "No. GOV.UK's fit note guidance says that if you are fit for work you do not need a fit note, and that you can go back to work at any time you feel able to, including before the end of the fit note, without going back to see your healthcare professional."),
    ("What does may be fit for work mean on a fit note?",
     "GOV.UK says employers should discuss any changes that might help the employee return to work, for example different hours or tasks. It says the employee must be treated as not fit for work if there is no agreement on these changes."),
    ("Can I be dismissed for being off sick long term?",
     "GOV.UK says employers can dismiss an employee who is long-term sick as a last resort, but must first consider whether the employee can return to work, for example by working flexibly or part-time, and consult with them about when they could return and whether their health will improve."),
]
SL_SOURCES = (
    f'<p>Sources: GOV.UK on <a href="{SRC["govuk_sick_leave"]}" rel="noopener">taking sick leave</a> (no date shown) and '
    f'<a href="{SRC["govuk_fit_note_guide"]}" rel="noopener">the fit note: guidance for patients and employees</a> (updated 6 October 2023); the Acas guide to fit notes: '
    f'<a href="{SRC["acas_fit"]}" rel="noopener">getting a fit note or self-certifying</a>, '
    f'<a href="{SRC["acas_fit_not"]}" rel="noopener">not fit for work</a>, '
    f'<a href="{SRC["acas_fit_might"]}" rel="noopener">might be fit for work</a> and '
    f'<a href="{SRC["acas_fit_who"]}" rel="noopener">who to give a fit note to</a> (each last updated 6 January 2025); and Acas on '
    f'<a href="{SRC["acas_sick_leave"]}" rel="noopener">when an employee is off sick</a> and '
    f'<a href="{SRC["acas_sick_ending"]}" rel="noopener">sickness and ending employment</a> (21 November 2024), '
    f'<a href="{SRC["acas_absence_touch"]}" rel="noopener">keeping in touch during absence</a> (7 April 2026), '
    f'<a href="{SRC["acas_return_meeting"]}" rel="noopener">return to work meetings</a> and <a href="{SRC["acas_phased_return"]}" rel="noopener">phased returns</a> (both 1 October 2026) and '
    f'<a href="{SRC["acas_sick_holiday"]}" rel="noopener">sick pay and holiday pay</a> (6 November 2026). Checked on {SL_CHECKED}.</p>')
guide("sick-leave-and-fit-notes/",
      "Sick leave and fit notes: when you need one and going back to work",
      "Plain-English guide to sick leave: self-certifying for 7 days, when you need a fit note and who can give one, what may be fit for work means, going back to work, holiday while off sick and long-term sickness. With a tool for the dates.",
      g_sl, faq_sl, [], SL_JS, checked=SL_CHECKED, sources_html=SL_SOURCES)

# ---------- Pregnancy at work ----------
# How the tool counts (see pregnancy_at_work in facts.json, and the maternity pay calculator above for the same weeks):
#  - The week the baby is due runs Sunday to Saturday. 15 weeks before the Sunday is the start of the 15th week before.
#  - GOV.UK: tell the employer at least 15 weeks before the beginning of the week the baby is due (on or before that Sunday).
#    Acas: no later than the 15th week before (which ends on the Saturday). The tool shows both and says work to the earlier.
#  - 4 weeks before the Sunday is the start of the time when pregnancy-related sickness starts maternity leave.
PW = facts["pregnancy_at_work"]
PW_CHECKED = "1 December 2026"
PW_NOT = "\n".join(f"<li>{e(x)}</li>" for x in PW["official_pages_do_not_say"])
PW_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in PW["where_the_pages_differ"])
PW_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var TELL=__TELL__,SICK=__SICK__;
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('pwout').innerHTML=h+'</div>';$('pwout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
$('pwgo').addEventListener('click',function(){
  var due=parseDay($('pwdue').value),t=todayDay(),items=[];
  if(!due){box('warn','Enter the date your baby is due',[]);return;}
  var ewc=addDays(due,-due.getUTCDay()),tell=addDays(ewc,-TELL*7),tellEnd=addDays(tell,6),four=addDays(ewc,-SICK*7);
  var cls='',big='Tell your employer by '+nice(tell);
  if(t>tellEnd){cls='warn';big='Tell your employer as soon as you can';}
  items.push('<b>The week your baby is due</b> starts on '+nice(ewc)+'.');
  items.push('<b>GOV.UK\\'s deadline:</b> at least '+TELL+' weeks before the beginning of that week, which is on or before '+nice(tell)+'.');
  items.push('<b>Acas\\'s wording:</b> no later than the '+TELL+'th week before the baby is due. By our count that week ends on '+nice(tellEnd)+'. Work to the earlier date.');
  if(t>tellEnd)items.push('<b>That time has passed.</b> GOV.UK says that if it was not possible, for example because you did not know you were pregnant, the employer must be told as soon as possible.');
  items.push('<b>Antenatal appointments:</b> GOV.UK says you cannot take time off for them until you have told your employer about the pregnancy. Once you have, the time off is paid.');
  items.push('<b>From '+nice(four)+',</b> '+SICK+' weeks before the week the baby is due, being off with a pregnancy-related illness starts your maternity leave automatically. Acas says it starts the day after your first day off sick.');
  items.push('<b>Pay and leave dates:</b> our <a href="../maternity-pay-calculator/">maternity pay calculator</a> works out your pay week by week.');
  box(cls,big,items);
});
})();
"""
PW_JS = PW_JS.replace("__TELL__", str(PW["tell_weeks"])).replace("__SICK__", str(PW["sick_weeks"]))
g_pw = f"""
<h1>Pregnancy at work: telling your employer, paid time off for appointments and your protection</h1>
<p class="lead">If you are pregnant and an employee, you have the right to paid time off for antenatal care, to a health and safety check of your job, to maternity leave and pay, and to protection from unfair treatment and dismissal. This page sets out what GOV.UK and Acas say about each, and when you need to tell your employer, in plain English.</p>
<dl class="facts">
<div><dt>Tell your employer</dt><dd>At least {PW["tell_weeks"]} weeks before the week the baby is due</dd></div>
<div><dt>Antenatal care</dt><dd>Paid time off for employees, from day one in the job</dd></div>
<div><dt>Safety</dt><dd>A risk assessment, and full pay if you must be suspended</dd></div>
<div><dt>Dismissal for pregnancy</dt><dd>Automatically unfair, however long you have worked there</dd></div>
</dl>

<div class="card" id="pregnancy-tool">
<h2 style="margin-top:0">When do I need to tell my employer?</h2>
<label for="pwdue">Date your baby is due</label>
<input type="date" id="pwdue">
<button id="pwgo" type="button">Show my dates</button>
<div id="pwout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer.</p>

<h2 id="rights">Your four main rights</h2>
<p>GOV.UK says: "Pregnant employees have 4 main legal rights:"</p>
<ul>
<li>paid time off for antenatal care</li>
<li>maternity leave</li>
<li>maternity pay or maternity allowance</li>
<li>protection against unfair treatment, discrimination or dismissal</li>
</ul>

<h2 id="telling">Telling your employer</h2>
<ul>
<li>GOV.UK says: "Employees must tell their employer about the pregnancy at least 15 weeks before the beginning of the week the baby is due."</li>
<li><b>If you did not know in time,</b> GOV.UK says the employer must be told as soon as possible.</li>
<li><b>In writing.</b> Acas says: "they should do it in writing. For example in a letter or email." It says an employer must respond in writing to an employee who is entitled to maternity leave.</li>
<li><b>Not entitled to maternity leave?</b> Acas says you should still tell your employer, so that it can check your job is safe.</li>
<li><b>You may want to tell them sooner.</b> GOV.UK says: "Employees cannot take time off for antenatal appointments until they have told the employer about the pregnancy."</li>
</ul>

<h2 id="antenatal">Paid time off for antenatal care</h2>
<ul>
<li>GOV.UK says: "Employers must give pregnant employees time off for antenatal care and pay their normal rate for this time off."</li>
<li><b>From day one.</b> Acas says: "An employee has this right from their first day of starting a job."</li>
<li><b>What counts.</b> GOV.UK says antenatal care is not just medical appointments, and can include antenatal or parenting classes if a doctor or midwife has recommended them. Acas also lists scans, classes for pregnancy-related health, fitness or relaxation, and sessions for mental health and wellbeing.</li>
<li><b>How much time.</b> Acas says: "The law does not say how much time can be taken off, only that it must be a 'reasonable' amount." It says there are usually up to {PW["first_baby_appointments"]} appointments for a first baby and around {PW["later_baby_appointments"]} for a later one.</li>
<li><b>Travel counts.</b> Acas says a reasonable amount of time includes travel to and from the appointment or class.</li>
<li><b>No making up the time.</b> Acas says an employer cannot unreasonably refuse time off during working hours, or expect you to make up the time later.</li>
<li><b>Proof.</b> Acas says an employer can ask for an appointment card or other evidence, but: "They can only ask for proof of appointments after the first appointment."</li>
<li><b>Agency workers.</b> Acas says they get paid time off once they have completed the {PW["agency_weeks"]}-week qualifying period.</li>
<li><b>Casual and zero-hours workers.</b> Acas says there is no legal requirement to give paid time off, but that it is good practice. See our page on <a href="../zero-hours-contracts/">zero-hours contracts</a>.</li>
</ul>

<h2 id="partner">If your partner is pregnant</h2>
<ul>
<li>GOV.UK says: "The father or pregnant woman's partner has the right to unpaid time off work to go to 2 antenatal appointments."</li>
<li>Acas says the time off is usually unpaid and is for a maximum of {PW["partner_hours"]} hours for each appointment.</li>
<li>For leave and pay after the birth, see our <a href="../paternity-pay-calculator/">paternity pay calculator</a>.</li>
</ul>

<h2 id="safety">Health and safety</h2>
<ul>
<li>GOV.UK says that when an employee tells the employer she is pregnant, the employer should assess the risks to her and her baby.</li>
<li><b>Risks GOV.UK lists:</b> heavy lifting or carrying, standing or sitting for long periods without adequate breaks, exposure to toxic substances, and long working hours.</li>
<li><b>What the employer should do.</b> GOV.UK says to take reasonable steps to remove the risks, for example by offering different work or changing your hours.</li>
<li><b>If the risk cannot be removed.</b> GOV.UK says: "The employer should suspend the employee on full pay if they cannot remove any risks." Our page on <a href="../suspended-from-work/#pregnancy">suspension during pregnancy</a> sets out the steps.</li>
<li><b>If your employer does not agree there is a risk,</b> GOV.UK says to talk to your health and safety or trade union representative. If the employer still refuses, it says to talk to your doctor or contact the Health and Safety Executive.</li>
</ul>

<h2 id="sickness">Sickness during pregnancy</h2>
<ul>
<li>Acas says to report in sick in the usual way, and that you get your usual sick pay. Our <a href="../statutory-sick-pay-calculator/">statutory sick pay calculator</a> works out the legal minimum.</li>
<li><b>It must be kept apart from other absence.</b> Acas says: "Employers should record pregnancy-related absence separately from other sickness absence. They should not count them towards any review or trigger points in the absence policy."</li>
<li><b>The last {PW["sick_weeks"]} weeks.</b> Acas says maternity leave starts automatically if you are off work with a pregnancy-related sickness during the {PW["sick_weeks"]} weeks before the week the baby is due. It says: "Maternity leave starts the day after someone's first day off sick."</li>
<li>GOV.UK says the same of Statutory Maternity Pay, and adds: "it does not matter what has been previously agreed."</li>
</ul>

<h2 id="ivf">IVF</h2>
<ul>
<li>Acas says: "When a worker reaches the 'embryo transfer' stage, they have the same rights as a pregnant worker."</li>
<li><b>If the treatment does not work,</b> Acas says: "They are protected by law for 2 weeks after finding out."</li>
<li><b>Appointments.</b> Acas says: "There's no legal right to paid time off for IVF appointments." It says employers should treat them the same as any other medical appointment.</li>
</ul>

<h2 id="loss">Miscarriage and stillbirth</h2>
<ul>
<li>Acas says: "A worker does not have to tell their employer they've had a miscarriage. But if they feel able to tell them, the employer can offer support. This could include time off."</li>
<li><b>After {PW["stillbirth_weeks"]} weeks.</b> Acas says that if someone has a stillbirth or the baby dies after {PW["stillbirth_weeks"]} weeks, they should tell their employer, and may be entitled to maternity leave or pay.</li>
<li>Our page on <a href="../time-off-for-bereavement/">time off work when someone dies</a> sets out the leave the law gives, and what is planned.</li>
</ul>

<h2 id="protection">Protection from unfair treatment</h2>
<ul>
<li>Acas says: "It's against the law to treat someone unfavourably because they are pregnant. The law is the Equality Act 2010."</li>
<li><b>Dismissal.</b> Acas says: "Pregnancy is never a valid reason to dismiss someone. If an employee is dismissed because they are pregnant it is 'automatically unfair'." It says this applies however long you have worked for your employer.</li>
<li><b>Your contract.</b> GOV.UK says: "Employers cannot change a pregnant employee's contract terms and conditions without agreement". See our page on <a href="../changes-to-employment-contract/">changes to your employment contract</a>.</li>
<li><b>Redundancy.</b> GOV.UK says pregnant employees have the right to be offered a suitable alternative job, if one is available, if they are selected for redundancy. Our page on <a href="../redundancy-rights/#protection">redundancy rights</a> shows how long that protection lasts.</li>
<li><b>If you are not an employee.</b> Acas says agency, casual and zero-hours workers who are not employees can claim only for discrimination.</li>
<li>Our page on <a href="../discrimination-at-work/">discrimination at work</a> covers the kinds of discrimination and what to do.</li>
<li><b>If it happens to you:</b> our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> has a letter you can use, and the <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> shows the usual deadline for a claim.</li>
</ul>

<h2 id="leave">Maternity leave and pay</h2>
<ul>
<li>Our <a href="../maternity-pay-calculator/">maternity pay calculator</a> works out the pay week by week and the dates that matter.</li>
<li><b>Time off after the birth is compulsory.</b> GOV.UK says that an employee who is not taking Statutory Maternity Leave must take {PW["compulsory_weeks"]} weeks off after the baby is born, or {PW["factory_weeks"]} weeks if she works in a factory.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Reply in writing</b> when an employee who is entitled to maternity leave tells you she is pregnant.</li>
<li><b>Do the risk assessment as soon as possible,</b> and act on it: remove the risk, change the work or hours, offer other suitable work, and suspend on full pay only if none of that is possible.</li>
<li><b>Give paid time off for antenatal care,</b> including travel. Do not ask for proof of the first appointment, and do not ask for the time to be made up.</li>
<li><b>Record pregnancy-related sickness separately</b> and leave it out of any absence trigger points.</li>
<li><b>Never dismiss, or choose someone for redundancy, because of pregnancy.</b> It is automatically unfair from the first day in the job. If you have new starters, see <a href="../employers-unfair-dismissal-2027/">what small employers should do before 1 January 2027</a>.</li>
<li><b>In a redundancy,</b> offer any suitable vacancy to a pregnant employee first.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{PW_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{PW_NOT}
</ul>
"""
faq_pw = [
    ("When do I have to tell my employer I am pregnant?",
     "GOV.UK says employees must tell their employer about the pregnancy at least 15 weeks before the beginning of the week the baby is due. If that is not possible, for example because you did not know you were pregnant, the employer must be told as soon as possible."),
    ("Do I get paid time off for antenatal appointments?",
     "GOV.UK says employers must give pregnant employees time off for antenatal care and pay their normal rate for this time off. Acas says an employee has this right from the first day of starting a job, and that a reasonable amount of time includes travel."),
    ("Can my partner have time off to come to antenatal appointments?",
     "GOV.UK says the father or the pregnant woman's partner has the right to unpaid time off work to go to 2 antenatal appointments. Acas says the time off is for a maximum of 6.5 hours for each appointment."),
    ("Can I be sacked for being pregnant?",
     "Acas says pregnancy is never a valid reason to dismiss someone, and that if an employee is dismissed because they are pregnant it is automatically unfair, regardless of how long they have worked for their employer."),
    ("What happens if I am off sick while pregnant?",
     "Acas says you report in sick in the usual way and get your usual sick pay, and that employers should record pregnancy-related absence separately. If you are off with a pregnancy-related sickness in the 4 weeks before the week the baby is due, maternity leave starts automatically."),
    ("Does my employer have to do a risk assessment when I am pregnant?",
     "GOV.UK says that when the employee tells the employer they are pregnant, the employer should assess the risks to the employee and their baby, and should suspend the employee on full pay if it cannot remove any risks."),
]
PW_SOURCES = (
    f'<p>Sources: GOV.UK on <a href="{SRC["govuk_pregnant_rights"]}" rel="noopener">pregnant employees\' rights</a> (no date shown); and the Acas guide "Pregnancy at work": '
    f'<a href="{SRC["acas_preg_telling"]}" rel="noopener">telling an employer</a>, '
    f'<a href="{SRC["acas_preg_rights"]}" rel="noopener">rights during pregnancy</a>, '
    f'<a href="{SRC["acas_preg_antenatal"]}" rel="noopener">antenatal appointments</a>, '
    f'<a href="{SRC["acas_pregnancy_hs"]}" rel="noopener">health and safety during pregnancy</a>, '
    f'<a href="{SRC["acas_preg_sickness"]}" rel="noopener">sickness and difficult pregnancies</a> and '
    f'<a href="{SRC["acas_preg_ivf"]}" rel="noopener">IVF treatment</a> (each last updated 2 March 2026). Checked on {PW_CHECKED}.</p>')
guide("pregnancy-at-work/",
      "Pregnancy at work: your rights and antenatal appointments",
      "Plain-English guide to your rights at work when pregnant: when to tell your employer, paid time off for antenatal appointments, the health and safety check, sickness, IVF, and protection from dismissal. With a tool for the dates.",
      g_pw, faq_pw, [], PW_JS, checked=PW_CHECKED, sources_html=PW_SOURCES)

# ---------- Constructive dismissal ----------
# How the tool counts (see constructive_dismissal in facts.json): the last day of the job is the last day of the notice period, or the
# day of resigning if no notice was given (Acas). The shorter limit is 3 months minus 1 day from that day (Acas constructive dismissal
# page). The longer one is 6 months minus 1 day, shown only for a job that ends on or after 1 October 2026 (GOV.UK and the Acas time
# limits page). The count is Acas's own: add the calendar months, then take off 1 day. The pages do not say in so many words which
# limit covers a constructive dismissal, so the tool leads with the earlier date. Time in the job is checked against the 2 years on
# the Acas page, with the planned 6 months from 1 January 2027 shown as something to ask Acas about.
CD = facts["constructive_dismissal"]
CD_CHECKED = "1 December 2026"
CD_NOT = "\n".join(f"<li>{e(x)}</li>" for x in CD["official_pages_do_not_say"])
CD_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in CD["where_the_pages_differ"])
CD_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var YRS=__YRS__,SHORT=__SHORT__,LONG=__LONG__,OCT=parseDay('__OCT__'),CHANGE=parseDay('__CHANGE__'),NEAR=8;
var CHECKER='Our <a href="../unfair-dismissal-checker/">unfair dismissal checker</a> has the detail.';
function limitDay(d,m){return addDays(addMonths(d,m),-1);}
function box(cls,big,items){
  var h='<div class="result '+cls+'"><div class="big">'+big+'</div>';
  if(items&&items.length)h+='<ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul>';
  $('cdout').innerHTML=h+'</div>';$('cdout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
$('cdgo').addEventListener('click',function(){
  var st=parseDay($('cdstart').value),en=parseDay($('cdend').value),t=todayDay(),items=[];
  if(!en){box('warn','Enter the last day of the job',['Use the last day of your notice period. If you resigned with no notice, use the day you resigned. You can also try a date you are thinking about.']);return;}
  if(st&&st>en){box('warn','Check the dates',['The job started after the day it ended.']);return;}
  var sh=limitDay(en,SHORT),lo=limitDay(en,LONG),late=en>=OCT,cls='warn',big;
  if(sh>=t)big='Work to '+nice(sh)+' as the last day to tell Acas';
  else if(late&&lo>=t){cls='bad';big='The shorter time limit passed on '+nice(sh);}
  else{cls='bad';big='The time limit looks to have passed';}
  items.push('<b>The shorter limit:</b> the Acas page on constructive dismissal says you might only have '+SHORT+' months minus 1 day from the last day of your notice period, or from the day you resigned if you gave no notice. By our count that is <b>'+nice(sh)+'</b>.');
  if(late)items.push('<b>The longer limit:</b> GOV.UK says unfair dismissal claims usually have to be made within '+LONG+' months if you were dismissed on or after 1 October 2026. Counted the way Acas counts, that is <b>'+nice(lo)+'</b>. The official pages do not say in so many words which limit covers a constructive dismissal, so work to the earlier date and ask Acas.');
  else items.push('The job ended before 1 October 2026. GOV.UK says that for a dismissal before that day you may need to make a claim within '+SHORT+' months.');
  if(cls==='bad'){
    if(late&&lo>=t)items.push('<b>Contact Acas today.</b> The longer limit may still be open, but only Acas or a tribunal can tell you which one applies.');
    else items.push('<b>Contact Acas today.</b> Acas says you can still make a claim after the limit has passed and it is up to the judge whether to accept it, but in most cases time limits are strictly enforced.');
  }
  items.push('<b>You must tell Acas before you can make a claim.</b> Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> explains how telling Acas pauses the clock.');
  if(st){
    var two=addMonths(st,YRS*12),six=addMonths(st,6);
    if(en>=two)items.push('<b>Time in the job:</b> '+YRS+' years or more on that day, which the Acas page says you usually need.');
    else if(en>=CHANGE&&en>=six)items.push('<b>Time in the job:</b> less than '+YRS+' years on that day, but 6 months or more. The Acas constructive dismissal page still says you usually need '+YRS+' years. The government says the qualifying period for unfair dismissal falls to 6 months for jobs that end on or after 1 January 2027. The pages we read do not say in so many words that this covers constructive dismissal, so ask Acas. '+CHECKER);
    else if(Math.round(((en>=CHANGE?six:two)-en)/86400000)<=NEAR)items.push('<b>Time in the job:</b> a few days short of '+(en>=CHANGE?'6 months':YRS+' years')+' on that day. A few days can decide it, so ask Acas whether you have long enough. '+CHECKER);
    else items.push('<b>Time in the job:</b> less than '+(en>=CHANGE?'6 months':YRS+' years')+' on that day. Acas says you usually need '+YRS+' years, but that in some situations you might be able to claim with less. The reasons it lists are to do with pregnancy or maternity leave, health and safety, whistleblowing, working time rights and the minimum wage.'+(en<CHANGE?' The government says the qualifying period for unfair dismissal falls to 6 months for jobs that end on or after 1 January 2027. '+CHECKER:''));
  }else items.push('<b>Time in the job:</b> enter the day the job started to see whether you would have the '+YRS+' years the Acas page says you usually need.');
  items.push('<b>This tool only works out dates.</b> It cannot tell you whether you have a case. Acas says a constructive dismissal claim can be difficult to win, and to get legal advice before you resign.');
  box(cls,big,items);
});
})();
"""
CD_JS = (CD_JS.replace("__YRS__", str(CD["service_years"])).replace("__SHORT__", str(CD["short_limit_months"])).replace("__LONG__", str(CD["long_limit_months"]))
         .replace("__OCT__", CD["long_limit_from"]).replace("__CHANGE__", facts["unfair_dismissal"]["starts"]))
g_cd = f"""
<h1>Constructive dismissal: resigning because of how your employer treated you</h1>
<p class="lead">Constructive dismissal is when you resign because your employer has seriously breached your contract. Acas says it can be a difficult claim to win, and the official advice is to try to sort the problem out and get legal advice before you resign. This page sets out what Acas and GOV.UK say counts, what to do first, when to leave, who can claim and the time limit, in plain English.</p>
<dl class="facts">
<div><dt>What it is</dt><dd>Resigning over a serious breach of your contract</dd></div>
<div><dt>Before you resign</dt><dd>Talk to your employer, raise a grievance, get legal advice</dd></div>
<div><dt>Time in the job</dt><dd>Usually {CD["service_years"]} years, Acas says</dd></div>
<div><dt>Time limit</dt><dd>Acas says you might only have {CD["short_limit_months"]} months minus 1 day</dd></div>
</dl>

<div class="card" id="dates-tool">
<h2 style="margin-top:0">The dates that matter if you resign</h2>
<label for="cdstart">The day the job started<span class="hint">You can leave this empty and just see the time limit.</span></label>
<input type="date" id="cdstart">
<label for="cdend">The last day of the job<span class="hint">The last day of your notice period. If you resigned with no notice, the day you resigned. You can try a date you are thinking about.</span></label>
<input type="date" id="cdend">
<button id="cdgo" type="button">Show my dates</button>
<div id="cdout" aria-live="polite"></div>
</div>
<p>Nothing you enter leaves your phone or computer. The tool is for England, Scotland and Wales.</p>

<h2 id="what-it-is">What constructive dismissal is</h2>
<ul>
<li>Acas says: "An employee can make a constructive dismissal claim if they resign because they think their employer has seriously breached their employment contract."</li>
<li>GOV.UK says: "Constructive dismissal is when you're forced to leave your job against your will because of your employer's conduct."</li>
<li><b>It must be serious.</b> GOV.UK says the reasons you leave your job must be serious.</li>
<li><b>One thing or several.</b> Acas says: "It could be because of one serious incident or a series of things." GOV.UK says the breach may be one serious incident or a series of incidents "that are serious when taken together."</li>
</ul>

<h2 id="examples">Examples the official pages give</h2>
<p>Acas lists:</p>
<ul>
<li>"regularly not being paid the agreed amount without a good reason"</li>
<li>"being bullied or discriminated against" (see our page on <a href="../discrimination-at-work/">discrimination at work</a>)</li>
<li>"raising a grievance that the employer refuses to look into"</li>
<li>"making unreasonable changes to working patterns or place of work without agreement"</li>
</ul>
<p>GOV.UK's examples are an employer who does any of these:</p>
<ul>
<li>"do not pay you or suddenly demote you for no reason"</li>
<li>"force you to accept unreasonable changes to how you work", for example telling you to work night shifts when your contract is only for day work</li>
<li>"let other employees harass or bully you" (see our page on <a href="../bullying-and-harassment-at-work/">bullying and harassment</a>)</li>
</ul>
<p>Our pages on <a href="../payslips-and-deductions-from-pay/">payslips and deductions from pay</a> and <a href="../changes-to-employment-contract/">changes to your employment contract</a> cover the first steps for pay that is short and for a change you did not agree to.</p>

<h2 id="before-you-resign">What to do before you resign</h2>
<ul>
<li><b>Talk to your employer.</b> GOV.UK says: "You should try and sort any issues out by speaking to your employer to solve the dispute." Acas says: "You can raise a problem informally by talking to your employer."</li>
<li><b>Then raise a grievance.</b> Acas says: "If you've already tried to resolve things informally you can raise a grievance." Our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> has the steps and a letter you can use.</li>
<li><b>Get legal advice first.</b> Acas says: "If you're going to resign, you should get legal advice first."</li>
<li><b>Say why in your resignation letter.</b> Acas says: "In your resignation letter you should explain clearly your reasons for leaving."</li>
<li><b>A settlement agreement ends the claim.</b> Acas says: "If you sign a settlement agreement, you cannot make a constructive dismissal claim to an employment tribunal."</li>
</ul>

<h2 id="when-to-leave">When to leave, and notice</h2>
<ul>
<li><b>Staying can count against you.</b> GOV.UK says that if you do have a case for constructive dismissal, "you should leave your job immediately". Its reason: "your employer may argue that, by staying, you accepted the conduct or treatment."</li>
<li><b>Leaving without working your notice.</b> Acas says: "If there's been a serious breach of contract you may want to leave your job straight away", instead of working your notice period.</li>
<li><b>That has a risk.</b> Acas says: "Doing this could be a breach of your employment contract but it can be justified sometimes." It adds: "You should get legal advice."</li>
<li><b>The usual rule on notice.</b> Acas says an employee who has worked for at least {CD["resign_notice_after_months"]} month must give at least {CD["resign_notice_weeks"]} week's notice. It lists a serious breach of contract by the employer among the exceptions. Our <a href="../notice-period-calculator/">notice period calculator</a> shows the notice when you resign.</li>
</ul>

<h2 id="who-can-claim">Who can claim</h2>
<ul>
<li>Acas says you usually have the right to make a constructive dismissal claim to an employment tribunal if you have "the legal status of employee" and have "worked for your employer for {CD["service_years"]} years".</li>
<li><b>With less than {CD["service_years"]} years.</b> Acas says: "In some situations, you might be able to claim constructive dismissal with less than 2 years' service." The reasons it lists are pregnancy, childbirth or maternity leave; health and safety; whistleblowing; asserting your rights under the Working Time Regulations; and asserting your right to the National Minimum Wage.</li>
<li><b>From 1 January 2027.</b> The government says the qualifying period for unfair dismissal falls from 2 years to 6 months for jobs that end on or after that day. The Acas constructive dismissal page does not mention this yet, so ask Acas whether it covers you. Our <a href="../unfair-dismissal-checker/">unfair dismissal checker</a> works out the dates.</li>
<li><b>Northern Ireland.</b> GOV.UK says: "In Northern Ireland, the qualifying period is normally {CD["ni_years"]} year."</li>
</ul>

<h2 id="time-limit">The time limit</h2>
<ul>
<li>Acas says: "There are strict time limits for making a claim to an employment tribunal."</li>
<li><b>The Acas constructive dismissal page</b> says you might only have {CD["short_limit_months"]} months minus 1 day from the last day of your notice period, or from the day you resigned if you did not give your employer notice.</li>
<li><b>GOV.UK</b> says: "In unfair dismissal claims you usually have to make the claim to a tribunal within {CD["long_limit_months"]} months of being dismissed." It adds that if you were dismissed before 1 October 2026 you may need to claim within 3 months.</li>
<li><b>Work to the earlier date.</b> The official pages do not say in so many words which limit covers a constructive dismissal. The tool at the top of this page shows both dates.</li>
<li>For other kinds of claim, use our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a>.</li>
</ul>

<h2 id="hard-to-win">How hard it is to win</h2>
<ul>
<li>Acas says "a constructive dismissal claim can be difficult to win at an employment tribunal."</li>
<li>Both official sources say to try to sort the problem out with your employer first, and Acas says to get legal advice before you resign.</li>
<li><b>If you were dismissed rather than resigned,</b> see our guide to <a href="../how-to-dismiss-an-employee-fairly/">what a fair dismissal looks like</a>.</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>Look into every grievance.</b> Refusing to look into one is among the examples Acas gives of a serious breach.</li>
<li><b>Pay what was agreed.</b> Regularly not paying the agreed amount without a good reason is another.</li>
<li><b>Do not change hours, shifts or place of work without agreement.</b> Our page on <a href="../changes-to-employment-contract/">changes to an employment contract</a> sets out how to do it properly.</li>
<li><b>Deal with bullying and harassment.</b> GOV.UK's examples include an employer who lets other employees harass or bully someone.</li>
<li><b>Read a resignation letter carefully.</b> Acas tells employees to explain clearly in it why they are leaving.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{CD_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{CD_NOT}
</ul>
"""
faq_cd = [
    ("What is constructive dismissal?",
     "Acas says an employee can make a constructive dismissal claim if they resign because they think their employer has seriously breached their employment contract. GOV.UK describes it as being forced to leave your job against your will because of your employer's conduct."),
    ("What counts as constructive dismissal?",
     "Acas's examples are regularly not being paid the agreed amount without a good reason, being bullied or discriminated against, raising a grievance that the employer refuses to look into, and unreasonable changes to working patterns or place of work without agreement. GOV.UK says the reasons must be serious."),
    ("Should I resign straight away?",
     "GOV.UK says that if you do have a case you should leave your job immediately, because your employer may argue that by staying you accepted the treatment. Acas says that if you are going to resign you should get legal advice first, and that leaving without working your notice could be a breach of your contract."),
    ("How long do I need to have worked there to claim constructive dismissal?",
     "Acas says you usually need the legal status of employee and to have worked for your employer for 2 years, with some exceptions. The government says the qualifying period for unfair dismissal falls to 6 months for jobs that end on or after 1 January 2027. The Acas constructive dismissal page does not mention this yet, so ask Acas."),
    ("What is the time limit for a constructive dismissal claim?",
     "The Acas constructive dismissal page says you might only have 3 months minus 1 day from the last day of your notice period, or from the day you resigned if you gave no notice. GOV.UK says unfair dismissal claims usually have to be made within 6 months. The pages differ, so work to the earlier date and ask Acas."),
    ("Is constructive dismissal hard to prove?",
     "Acas says a constructive dismissal claim can be difficult to win at an employment tribunal. It says to raise the problem with your employer, raise a grievance if that does not work, and get legal advice before you resign."),
]
CD_SOURCES = (
    f'<p>Sources: Acas on <a href="{SRC["acas_constructive"]}" rel="noopener">constructive dismissal</a> (last updated 27 October 2026) and '
    f'<a href="{SRC["acas_notice_resign"]}" rel="noopener">notice when resigning</a> (24 November 2025); GOV.UK on '
    f'<a href="{SRC["govuk_unfair"]}" rel="noopener">unfair and constructive dismissal</a> and '
    f'<a href="{SRC["govuk_what_to_do"]}" rel="noopener">what to do if you are dismissed</a> (no date shown on either page). Checked on {CD_CHECKED}. '
    f'The change on 1 January 2027 is from the government\'s <a href="{SRC["employee"]}" rel="noopener">guide for employees</a>, and the way the time limit is counted is from the Acas page on '
    f'<a href="{SRC["acas_time_limits"]}" rel="noopener">tribunal time limits</a>, both checked on 30 November 2026.</p>')
guide("constructive-dismissal/",
      "Constructive dismissal: what counts, what to do, time limit",
      "Plain-English guide to constructive dismissal: what Acas and GOV.UK say counts as a serious breach, what to do before you resign, when to leave, who can claim and the time limit. With a tool for the dates.",
      g_cd, faq_cd, [], CD_JS, checked=CD_CHECKED, sources_html=CD_SOURCES)

# ---------- Discrimination at work ----------
# The tool does two things from what the reader types, and nothing is sent anywhere. It puts together a dated record of what happened
# (Acas: keep a diary or record, with any witnesses and any evidence), and it shows the last day to tell Acas by our count from the
# date entered: 3 months minus 1 day (the Acas page on what to do) and, for a date on or after 1 October 2026, 6 months minus 1 day
# (the Acas time limits page). The pages differ, so the tool leads with the earlier date. See discrimination in facts.json.
DW = facts["discrimination"]
DW_CHECKED = "1 December 2026"
DW_NOT = "\n".join(f"<li>{e(x)}</li>" for x in DW["official_pages_do_not_say"])
DW_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in DW["where_the_pages_differ"])
DW_LIST = "\n".join(f"<li>{e(x)}</li>" for x in DW["protected_characteristics"])
DW_JS = DATE_JS + """
(function(){
var $=function(i){return document.getElementById(i);};
var SHORT=__SHORT__,LONG=__LONG__,OCT=parseDay('__OCT__');
function v(i){return $(i).value.replace(/\\s+$/,'').replace(/^\\s+/,'');}
function limitDay(d,m){return addDays(addMonths(d,m),-1);}
function warn(t,sub){$('dwout').innerHTML='<div class="result warn"><div class="big">'+t+'</div>'+(sub?'<ul><li>'+sub+'</li></ul>':'')+'</div>';$('dwrecwrap').style.display='none';}
$('dwgo').addEventListener('click',function(){
  var d=parseDay($('dwdate').value),what=v('dwwhat'),who=v('dwwho'),ev=v('dwev'),t=todayDay(),items=[];
  if(!d){warn('Enter the date it happened','If it happened more than once, use the most recent date.');return;}
  if(d>t){warn('Check the date','The date is in the future.');return;}
  var sh=limitDay(d,SHORT),lo=limitDay(d,LONG),late=d>=OCT,cls='warn',big;
  if(sh>=t)big='Work to '+nice(sh)+' as the last day to tell Acas';
  else if(late&&lo>=t){cls='bad';big='The shorter time limit passed on '+nice(sh);}
  else{cls='bad';big='The time limit looks to have passed';}
  items.push('<b>The shorter limit:</b> the Acas page on what to do says you might only have '+SHORT+' months minus 1 day from the date the discrimination happened. By our count that is <b>'+nice(sh)+'</b>.');
  if(late)items.push('<b>The longer limit:</b> the Acas page on time limits says '+LONG+' months minus 1 day for most claims where the problem happened on or after 1 October 2026. By our count that is <b>'+nice(lo)+'</b>. The two pages differ, so work to the earlier date and ask Acas.');
  if(cls==='bad'){
    if(late&&lo>=t)items.push('<b>Contact Acas today.</b> The longer limit may still be open, but only Acas or a tribunal can tell you which one applies.');
    else items.push('<b>Contact Acas today.</b> Acas says it is up to the judge to decide whether to accept a claim made after the time limit.');
  }
  items.push('<b>More than one incident, or still going on?</b> Acas says working out the limit can be complex. Ask Acas, and do not wait.');
  items.push('<b>A complaint to your employer does not stop the clock.</b> Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> explains how telling Acas pauses it.');
  if(what){
    var today=new Date().toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric'});
    var L=['Record written on '+today,'','Date it happened: '+nice(d),'','What happened:',what,'','Who was there or saw it:',who||'[no one named]','','Evidence I have (for example emails, messages, screenshots):',ev||'[none listed]'];
    $('dwrec').value=L.join('\\n');$('dwrecwrap').style.display='block';
    items.push('<b>Your record is below.</b> Copy it somewhere safe that is yours, not a work computer or work email. Add to it each time something happens.');
  }else{
    $('dwrecwrap').style.display='none';
    items.push('<b>Want a record to keep?</b> Type what happened in the box above and press the button again.');
  }
  $('dwout').innerHTML='<div class="result '+cls+'"><div class="big">'+big+'</div><ul>'+items.map(function(x){return '<li>'+x+'</li>';}).join('')+'</ul></div>';
  $('dwout').scrollIntoView({behavior:'smooth',block:'nearest'});
});
$('dwcopy').addEventListener('click',function(){
  var t=$('dwrec');t.focus();t.select();
  var done=function(){$('dwcopy').textContent='Copied';setTimeout(function(){$('dwcopy').textContent='Copy the record';},2000);};
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t.value).then(done,function(){try{document.execCommand('copy');done();}catch(x){}});}
  else{try{document.execCommand('copy');done();}catch(x){}}
});
})();
"""
DW_JS = DW_JS.replace("__SHORT__", str(DW["short_limit_months"])).replace("__LONG__", str(DW["long_limit_months"])).replace("__OCT__", DW["long_limit_from"])
g_dw = f"""
<h1>Discrimination at work: the nine protected characteristics, the four kinds and what to do</h1>
<p class="lead">It is against the law to discriminate against someone at work because of a "protected characteristic". The Equality Act 2010 names {DW["characteristics"]} "protected characteristics", and it covers job applicants and former workers as well as people in a job, with no minimum time in the job. This page sets out what GOV.UK and Acas say counts as discrimination, when different treatment is allowed, what to do and the time limit, in plain English.</p>
<dl class="facts">
<div><dt>Protected characteristics</dt><dd>{DW["characteristics"]}, listed below</dd></div>
<div><dt>Time in the job</dt><dd>None needed, Acas says</dd></div>
<div><dt>The four kinds</dt><dd>Direct, indirect, harassment, victimisation</dd></div>
<div><dt>Time limit</dt><dd>Acas says you might only have {DW["short_limit_months"]} months minus 1 day</dd></div>
</dl>

<div class="card" id="record-tool">
<h2 style="margin-top:0">Keep a record, and see the time limit</h2>
<label for="dwdate">The date it happened<span class="hint">If it happened more than once, the most recent date.</span></label>
<input type="date" id="dwdate">
<label for="dwwhat">What happened<span class="hint">Optional. Who did or said what, and where. Stick to what you saw and heard.</span></label>
<textarea id="dwwhat" rows="4" {GR_FIELD}></textarea>
<label for="dwwho">Who was there or saw it<span class="hint">Optional.</span></label>
<input type="text" id="dwwho" autocomplete="off" {GR_FIELD}>
<label for="dwev">Evidence you have<span class="hint">Optional. For example emails, messages or screenshots.</span></label>
<input type="text" id="dwev" autocomplete="off" {GR_FIELD}>
<button id="dwgo" type="button">Show the time limit and my record</button>
<div id="dwout" aria-live="polite"></div>
<div id="dwrecwrap" style="display:none">
<label for="dwrec">Your record</label>
<textarea id="dwrec" rows="12" {GR_FIELD}></textarea>
<button id="dwcopy" type="button">Copy the record</button>
</div>
</div>
<p>Nothing you type leaves your phone or computer. The record is put together on this page and is not saved or sent anywhere.</p>

<h2 id="protected">The {DW["characteristics"]} protected characteristics</h2>
<p>GOV.UK says: "You're legally protected from discrimination by the Equality Act 2010." Acas lists the protected characteristics as:</p>
<ul>
{DW_LIST}
</ul>
<p>GOV.UK spells out race as "including colour, nationality, ethnic or national origin". Our page on <a href="../pregnancy-at-work/">pregnancy at work</a> covers pregnancy and maternity in more detail.</p>

<h2 id="who">Who is protected</h2>
<ul>
<li>Acas says the Equality Act 2010 protects "anyone who works for an employer", "contractors and self-employed people hired to personally do the work", "job applicants" and "former workers".</li>
<li><b>No minimum time in the job.</b> Acas says: "You can make a discrimination claim regardless of your employment status or how long you've worked for your employer."</li>
<li><b>Because of someone you know.</b> GOV.UK says you are also protected if "you're associated with someone who has a protected characteristic, for example a family member or friend".</li>
<li><b>Because you spoke up.</b> GOV.UK says you are also protected if "you've complained about discrimination or supported someone else's claim".</li>
</ul>

<h2 id="direct">Direct discrimination</h2>
<ul>
<li>Acas says: "Direct discrimination is when someone is put at a disadvantage or treated less favourably because of a 'protected characteristic'."</li>
<li><b>Three types.</b> Acas says it can happen to a person who has a protected characteristic, who has a connection with someone who has one ("discrimination by association"), or who is thought to have one when they do not ("discrimination by perception").</li>
<li><b>An example from Acas.</b> A woman is turned down for a job selling farm machinery because the employer thinks men have better technical skills. Acas says: "This is direct discrimination because of sex."</li>
<li><b>It does not have to be meant.</b> Acas says: "It can still be discrimination even if the less favourable treatment was not intended."</li>
</ul>

<h2 id="indirect">Indirect discrimination</h2>
<ul>
<li>Acas says: "Indirect discrimination is when a working practice, policy or rule is the same for everyone but has a worse effect on someone because of a 'protected characteristic'."</li>
<li>GOV.UK describes it as rules or arrangements that apply to everyone "but that put someone with a protected characteristic at an unfair disadvantage".</li>
<li><b>An example from Acas.</b> A business advertises a head of sales job only to its own staff, and all the staff who could apply are men. Acas says: "The business does not intend to discriminate. But it could still be indirect discrimination based on sex."</li>
<li><b>When a rule can be justified.</b> Acas says the employer needs a "legitimate aim", and that the rule must be "proportionate, appropriate and necessary". It adds: "Financial reasons alone are unlikely to justify discrimination."</li>
<li>If a rule about hours or place of work is the problem, see our page on <a href="../flexible-working-request/">flexible working requests</a>.</li>
</ul>

<h2 id="harassment">Harassment</h2>
<ul>
<li>GOV.UK describes harassment as "unwanted behaviour linked to a protected characteristic that violates someone's dignity", or that creates an offensive environment for them.</li>
<li>Acas says: "This law protects workers from harassment related to protected characteristics." It says the law also protects workers from sexual harassment, and from "less favourable treatment as a result of harassment".</li>
<li><b>Once can be enough.</b> Acas says discrimination can be "a regular pattern of behaviour or a one-off incident".</li>
<li>Our page on <a href="../bullying-and-harassment-at-work/">bullying and harassment at work</a> has more, including sexual harassment and harassment by customers.</li>
</ul>

<h2 id="victimisation">Victimisation</h2>
<ul>
<li>Acas says: "Victimisation is when someone is treated unfairly as a result of being involved with a discrimination or harassment complaint."</li>
<li><b>What is protected.</b> Acas's examples include "making a complaint of discrimination or harassment" and "acting as a witness in a complaint".</li>
<li><b>Not a false complaint.</b> Acas says the protection does not cover someone who deliberately makes a false allegation.</li>
</ul>

<h2 id="when">When it can happen</h2>
<p>GOV.UK says: "The law protects you against discrimination at work, including:"</p>
<ul>
<li>dismissal</li>
<li>employment terms and conditions</li>
<li>pay and benefits</li>
<li>promotion and transfer opportunities</li>
<li>training</li>
<li>recruitment</li>
<li>redundancy</li>
</ul>
<p>Acas's list also names dress codes, performance management, sickness and absence, working hours or rest breaks, workplace facilities and work-related events.</p>

<h2 id="disability">If you are disabled</h2>
<ul>
<li>GOV.UK says: "If you're disabled you have the same rights as other workers."</li>
<li><b>Reasonable adjustments.</b> GOV.UK says employers should also make "reasonable adjustments" to help disabled employees and job applicants. Its list covers application forms, aptitude tests, interview arrangements, the right facilities and equipment, promotion, transfer and training opportunities, terms of employment including pay, discipline and grievances, and dismissal or redundancy.</li>
<li>Our page on <a href="../sick-leave-and-fit-notes/">sick leave and fit notes</a> covers adjustments when you go back to work after being ill.</li>
</ul>

<h2 id="allowed">When different treatment is allowed</h2>
<ul>
<li><b>Needed for the way the organisation works.</b> GOV.UK says: "Some forms of discrimination are only allowed if they're needed for the way the organisation works". One of its examples is "employing only women in a health centre for Muslim women".</li>
<li><b>Objective justification.</b> Acas says: "Sometimes direct discrimination is allowed if there is 'objective justification'." It adds: "It only applies in some situations related to age and disability."</li>
<li><b>Positive action.</b> GOV.UK says: "You can do something voluntarily to help people with a protected characteristic. This is called 'positive action'." It says this is legal if people with a protected characteristic are at a disadvantage, have particular needs, or are under-represented in an activity or type of work.</li>
</ul>

<h2 id="what-to-do">What to do</h2>
<ul>
<li><b>Act soon.</b> Acas says: "It's best to make a complaint as soon as possible."</li>
<li><b>Keep a record.</b> Acas says: "It's a good idea to keep a diary or record of what's happened," including any witnesses and "any evidence, for example emails or screenshots of social media posts". The tool at the top of this page makes one.</li>
<li><b>Raise it informally first.</b> Acas says: "It's usually best to raise the problem informally first." GOV.UK says employees should talk to their employer first to try and sort out the problem informally.</li>
<li><b>Then a grievance.</b> Acas says: "Raising a grievance is where you make a formal complaint to your employer." Our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> has the steps and a letter. You may have the <a href="../right-to-be-accompanied/">right to be accompanied</a> at the meeting.</li>
<li><b>Mediation.</b> GOV.UK says you can use someone else to help you sort it out, which it calls "mediation" or "alternative dispute resolution".</li>
<li><b>Then a tribunal.</b> Acas says: "If you make a formal complaint and this does not resolve the problem, you can consider making a claim to an employment tribunal."</li>
<li><b>Who can help.</b> Acas names its helpline, the Equality Advisory and Support Service and your trade union, if you have one. GOV.UK also names Citizens Advice, and says: "You can get advice from Civil Legal Advice if you're eligible."</li>
<li><b>If it gets so bad that you think of resigning,</b> read our page on <a href="../constructive-dismissal/">constructive dismissal</a> first.</li>
</ul>

<h2 id="time-limit">The time limit</h2>
<ul>
<li>The Acas page on what to do says: "There are strict time limits for making a claim. You might only have {DW["short_limit_months"]} months minus 1 day from the date the discrimination happened."</li>
<li><b>The Acas page on time limits</b> says {DW["long_limit_months"]} months minus 1 day for most claims where the problem happened on or after 1 October 2026. For discrimination it counts from the most recent date of discrimination in your claim.</li>
<li><b>Work to the earlier date.</b> The two Acas pages differ. The tool at the top of this page shows both dates.</li>
<li><b>After the limit.</b> Acas says: "It's up to the judge to decide whether they will accept your claim."</li>
<li>Our <a href="../employment-tribunal-time-limit-calculator/">tribunal time limit calculator</a> covers other kinds of claim, and how telling Acas pauses the clock.</li>
</ul>

<h2 id="employer">Who is responsible</h2>
<ul>
<li>Acas says: "'Vicarious liability' is when an employer could be held responsible if one of their workers discriminates against someone."</li>
<li><b>The employer's defence.</b> Acas says the employer is responsible unless it had already taken "all reasonable steps to prevent discrimination happening". It says a judge decides whether it did.</li>
<li><b>Customers and other outsiders.</b> Acas says: "Employers can be liable for third party harassment. This is unless they have taken all reasonable steps to prevent it."</li>
<li><b>The person who did it.</b> Acas says: "Discrimination complaints and employment tribunal claims can be made against individuals as well as employers."</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>It starts before day one.</b> Job applicants are protected, and so are former workers. There is no minimum time in the job.</li>
<li><b>You can be responsible for what your staff do,</b> unless you had already taken all reasonable steps to prevent it. Acas says the same about harassment by third parties.</li>
<li><b>Check rules that apply to everyone.</b> A rule can be indirect discrimination even if you did not mean it. Acas says financial reasons alone are unlikely to justify it.</li>
<li><b>Make reasonable adjustments</b> for disabled employees and job applicants.</li>
<li><b>Do not treat someone worse for complaining or being a witness.</b> That is victimisation.</li>
<li><b>Deal with complaints properly.</b> Our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> sets out the steps.</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{DW_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{DW_NOT}
</ul>
"""
faq_dw = [
    ("What are the 9 protected characteristics?",
     "Acas lists them as age, disability, gender reassignment, marriage and civil partnership, pregnancy and maternity, race, religion or belief, sex and sexual orientation. GOV.UK says it is against the law to discriminate against anyone because of them."),
    ("What are the types of discrimination at work?",
     "GOV.UK lists four forms: direct discrimination, indirect discrimination, harassment and victimisation. Acas adds that direct discrimination includes discrimination by association and discrimination by perception."),
    ("Do I need to have worked somewhere for 2 years to claim discrimination?",
     "No. Acas says you can make a discrimination claim regardless of your employment status or how long you have worked for your employer. It says the Equality Act 2010 also protects job applicants and former workers."),
    ("What is the time limit for a discrimination claim?",
     "The Acas page on what to do if you have been discriminated against says you might only have 3 months minus 1 day from the date the discrimination happened. The Acas page on time limits says 6 months minus 1 day for most claims where the problem happened on or after 1 October 2026. The pages differ, so work to the earlier date and ask Acas."),
    ("What should I do if I am being discriminated against at work?",
     "Acas says it is best to make a complaint as soon as possible, to keep a diary or record of what has happened, to raise the problem informally first and then to raise a grievance. If a formal complaint does not resolve it, Acas says you can consider making a claim to an employment tribunal."),
    ("Is my employer responsible if a colleague discriminates against me?",
     "Acas says an employer could be held responsible if one of their workers discriminates against someone, unless the employer had already taken all reasonable steps to prevent it. It says claims can be made against individuals as well as employers."),
]
DW_SOURCES = (
    f'<p>Sources: GOV.UK\'s guide "Discrimination: your rights": <a href="{SRC["govuk_discrim"]}" rel="noopener">types of discrimination</a>, '
    f'<a href="{SRC["govuk_discrim_how"]}" rel="noopener">how you can be discriminated against</a>, '
    f'<a href="{SRC["govuk_discrim_work"]}" rel="noopener">discrimination at work</a> and '
    f'<a href="{SRC["govuk_discrim_do"]}" rel="noopener">what you can do</a> (no date shown on the pages); the Acas guide "Discrimination at work": '
    f'<a href="{SRC["acas_discrim"]}" rel="noopener">discrimination and the Equality Act 2010</a>, '
    f'<a href="{SRC["acas_discrim_how"]}" rel="noopener">how and when discrimination can happen</a>, '
    f'<a href="{SRC["acas_discrim_liability"]}" rel="noopener">vicarious liability</a>, '
    f'<a href="{SRC["acas_discrim_direct"]}" rel="noopener">direct discrimination</a>, '
    f'<a href="{SRC["acas_discrim_indirect"]}" rel="noopener">indirect discrimination</a>, '
    f'<a href="{SRC["acas_discrim_harassment"]}" rel="noopener">harassment</a> and '
    f'<a href="{SRC["acas_discrim_victimisation"]}" rel="noopener">victimisation</a> (each last updated 30 October 2026); and Acas on '
    f'<a href="{SRC["acas_discrim_if"]}" rel="noopener">what to do if you have been discriminated against at work</a> (1 October 2026). Checked on {DW_CHECKED}. '
    f'The 6-month time limit is from the Acas page on <a href="{SRC["acas_time_limits"]}" rel="noopener">tribunal time limits</a>, checked on 30 November 2026.</p>')
guide("discrimination-at-work/",
      "Discrimination at work: the four kinds and what to do",
      "Plain-English guide to discrimination at work: the 9 protected characteristics, direct and indirect discrimination, harassment and victimisation, who is protected, what to do and the time limit. With a tool that keeps a record and shows the dates.",
      g_dw, faq_dw, [], DW_JS, checked=DW_CHECKED, sources_html=DW_SOURCES)

# ---------- Bullying and harassment at work ----------
# The tool sorts what the reader describes into what the official pages say about it (see bullying_harassment in facts.json):
#  - related to one of the 7 characteristics on both the GOV.UK and Acas lists: could be harassment, which is against the law;
#  - related to pregnancy and maternity or marriage and civil partnership: on GOV.UK's list only, so the tool says the pages differ;
#  - of a sexual nature: could be sexual harassment;
#  - none of these: GOV.UK says bullying itself is not against the law, but the employer still has a duty of care (Acas).
# It never says that something IS harassment: only a tribunal can decide that.
BH = facts["bullying_harassment"]
BH_CHECKED = "1 December 2026"
BH_NOT = "\n".join(f"<li>{e(x)}</li>" for x in BH["official_pages_do_not_say"])
BH_DIFFER = "\n".join(f"<li>{e(x)}</li>" for x in BH["where_the_pages_differ"])
BH_OPTS = ("\n".join(f'<option value="c">{e(x[0].upper() + x[1:])}</option>' for x in BH["on_both_lists"]) + "\n"
           + "\n".join(f'<option value="g">{e(x[0].upper() + x[1:])}</option>' for x in BH["govuk_list_only"]))
BH_JS = """
(function(){
var $=function(i){return document.getElementById(i);};
function box(cls,big,items){
  $('bhout').innerHTML='<div class="result '+cls+'"><div class="big">'+big+'</div><ul>'+items.map(function(t){return '<li>'+t+'</li>';}).join('')+'</ul></div>';
  $('bhout').scrollIntoView({behavior:'smooth',block:'nearest'});
}
$('bhgo').addEventListener('click',function(){
  var sel=$('bhabout'),k=sel.value,name=sel.options[sel.selectedIndex].text.toLowerCase(),who=$('bhwho').value,items=[],cls='warn',big;
  if(k==='c'){
    big='This could be harassment, which is against the law';
    items.push('<b>Why:</b> GOV.UK says harassment is unlawful when the unwanted behaviour is related to one of a list of protected characteristics. '+name.charAt(0).toUpperCase()+name.slice(1)+' is on that list, and on the Acas list too.');
    items.push('<b>The legal test:</b> Acas says the unwanted behaviour must have the purpose or effect of violating your dignity, or of creating an intimidating, hostile, degrading, humiliating or offensive environment for you.');
    items.push('<b>It does not have to be meant, or aimed at you.</b> Acas says it does not matter if the behaviour was intended or not, and that it does not have to be directed at you.');
  }else if(k==='g'){
    big='The official pages differ on this one';
    items.push('<b>GOV.UK</b> lists '+name+' among the things harassment can be related to. <b>The Acas page on bullying</b> lists seven protected characteristics and leaves it out.');
    items.push('<b>It may still be discrimination.</b> Our pages on <a href="../discrimination-at-work/">discrimination at work</a> and <a href="../pregnancy-at-work/">pregnancy at work</a> set out the protection. Ask Acas which kind of claim fits.');
  }else if(k==='s'){
    big='This could be sexual harassment, which is against the law';
    items.push('<b>What it is:</b> Acas says sexual harassment is unwanted behaviour of a sexual nature. It can happen in person or online.');
    items.push('<b>"Banter" can still count.</b> Acas says what some people might consider as joking, "banter" or part of their workplace culture can still be sexual harassment. It can count even if it was not intended.');
    items.push('<b>Your employer has a duty to prevent it.</b> Acas says that since 30 October 2026 employers have to take "all reasonable steps" to prevent sexual harassment of their workers.');
  }else{
    cls='';big='Bullying is not against the law by itself, but your employer still has to deal with it';
    items.push('<b>What the law says:</b> GOV.UK says bullying itself is not against the law, but harassment is. Acas says there is no specific law against bullying.');
    items.push('<b>Your employer still has a duty.</b> Acas says employers have a legal duty of care to protect their workers from harm, and that this includes dealing with bullying issues. It says they should take any bullying complaint seriously and look into it as soon as possible.');
    items.push('<b>If it is so bad that you have to leave:</b> Acas says you might be able to claim constructive dismissal if you have to leave because of severe bullying that your employer did nothing about. Read our page on <a href="../constructive-dismissal/">constructive dismissal</a> before you resign.');
  }
  if(who==='third'){
    if(k==='n')items.push('<b>From a customer or member of the public:</b> tell your employer. The duty of care Acas describes is about protecting workers from harm.');
    else items.push('<b>From a customer or member of the public:</b> Acas says that from 30 October 2026 employers are liable for harassment from third parties as well as from other workers, unless they have taken all reasonable steps to prevent it.');
  }
  if(who==='manager')items.push('<b>If it is your manager,</b> Acas says to talk to someone else at work instead. GOV.UK names the HR department and your trade union representative.');
  if(who==='staff')items.push('<b>From someone you manage:</b> Acas says bullying can also happen towards someone more senior, and calls it "upward bullying". It can be from one worker or a group of workers.');
  items.push('<b>What to do next:</b> Acas says it is usually best to raise the problem informally first, and to raise a grievance if that does not work or it is too serious. Our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> writes the letter.');
  items.push('<b>Keep a diary.</b> Acas says to note what happened, how it made you feel, dates and times, any evidence and any witnesses.'+(k==='n'?'':' The tool on our <a href="../discrimination-at-work/#record-tool">discrimination page</a> puts a record together and shows the time limit for a claim.'));
  items.push('This tool cannot tell you whether you would win a claim. Only an employment tribunal can decide that. GOV.UK gives the Acas helpline number: 0300 123 1100.');
  box(cls,big,items);
});
})();
"""
g_bh = f"""
<h1>Bullying and harassment at work: what counts, what the law says and what to do</h1>
<p class="lead">Bullying is not against the law by itself, but harassment is, and your employer has a duty to deal with both. Since 30 October 2026 employers can also be responsible when the harassment comes from a customer or member of the public. This page sets out what GOV.UK and Acas say counts, what to do, and what your employer must do, in plain English.</p>
<dl class="facts">
<div><dt>Bullying</dt><dd>No specific law against it, but a duty of care</dd></div>
<div><dt>Harassment</dt><dd>Against the law under the Equality Act 2010</dd></div>
<div><dt>Sexual harassment</dt><dd>Employers must take "all reasonable steps" to prevent it</dd></div>
<div><dt>From customers</dt><dd>Employers can be liable since 30 October 2026</dd></div>
</dl>

<div class="card" id="check-tool">
<h2 style="margin-top:0">Is it bullying or harassment?</h2>
<label for="bhabout">What is the behaviour about or related to?<span class="hint">Choose the nearest. If it is none of these, choose the last one.</span></label>
<select id="bhabout">
{BH_OPTS}
<option value="s">It is of a sexual nature</option>
<option value="n">None of these</option>
</select>
<label for="bhwho">Who is doing it?</label>
<select id="bhwho">
<option value="colleague">Someone I work with</option>
<option value="manager">My manager</option>
<option value="staff">Someone I manage</option>
<option value="third">A customer, client or member of the public</option>
</select>
<button id="bhgo" type="button">Show what the official pages say</button>
<div id="bhout" aria-live="polite"></div>
</div>
<p>Nothing you choose leaves your phone or computer.</p>

<h2 id="bullying">What bullying is</h2>
<ul>
<li>Acas says there is no legal definition of bullying. It describes it as unwanted behaviour from a person or group that is either "offensive, intimidating, malicious or insulting", or "an abuse or misuse of power that undermines, humiliates, or causes physical or emotional harm to someone".</li>
<li>GOV.UK says: "Bullying and harassment is behaviour that makes someone feel intimidated or offended."</li>
<li><b>Once can be enough.</b> Acas says it can "be a regular pattern of behaviour or a one-off incident".</li>
<li><b>Where.</b> Acas says it can "happen face-to-face, on social media, in emails or calls", and "at work or in other work-related situations".</li>
<li><b>It does not have to be meant.</b> Acas says: "It can still be bullying even if they do not realise it or do not intend to bully someone."</li>
</ul>
<p>Examples from Acas:</p>
<ul>
<li>"constantly criticising someone's work"</li>
<li>"spreading malicious rumours about someone"</li>
<li>"constantly putting someone down in meetings"</li>
<li>"deliberately giving someone a heavier workload than everyone else"</li>
<li>"excluding someone from team social events"</li>
<li>"putting humiliating, offensive or threatening comments or photos on social media"</li>
</ul>
<p>GOV.UK's examples also include "denying someone's training or promotion opportunities".</p>

<h2 id="upward">Bullying of a manager</h2>
<ul>
<li>Acas says: "Bullying can also happen towards someone more senior, for example a manager." It says this is sometimes called "upward bullying".</li>
<li>Its examples include "showing continued disrespect", "refusing to complete tasks" and "constantly undermining someone's authority".</li>
</ul>

<h2 id="the-law">Is it against the law?</h2>
<ul>
<li>GOV.UK says: "Bullying itself is not against the law, but harassment is."</li>
<li>GOV.UK says harassment is unlawful under the Equality Act 2010 when the unwanted behaviour is related to age, sex, disability, gender reassignment, marriage and civil partnership, pregnancy and maternity, race, religion or belief, or sexual orientation.</li>
<li>Acas says: "There is no specific law against bullying." It says bullying behaviour can be discrimination if it relates to a protected characteristic. Our page on <a href="../discrimination-at-work/">discrimination at work</a> sets out the four kinds.</li>
<li><b>Other legal issues.</b> Acas says: "Bullying that's not classed as discrimination could still lead to other legal issues." One it names is <a href="../constructive-dismissal/">constructive dismissal</a>.</li>
</ul>

<h2 id="harassment">What the law says harassment is</h2>
<ul>
<li>Acas says the unwanted behaviour must have the purpose or effect of either "violating someone's dignity" or "creating an intimidating, hostile, degrading, humiliating or offensive environment for someone".</li>
<li><b>Unwanted is judged from your side.</b> Acas says: "By law, behaviour is unwanted if the person experiencing it does not want it. This is considered from their point of view."</li>
<li><b>It does not have to be meant.</b> Acas says: "It does not matter if the unwanted behaviour was intended or not."</li>
<li><b>It does not have to be aimed at you.</b> Acas says: "The behaviour does not have to be directed at them."</li>
<li><b>You do not have to have asked for it to stop.</b> Acas says: "It can still be against the law even if the person being harassed does not ask for it to stop."</li>
</ul>

<h2 id="sexual-harassment">Sexual harassment</h2>
<ul>
<li>Acas says: "Sexual harassment is unwanted behaviour of a sexual nature."</li>
<li><b>Examples from Acas</b> include "making sexual remarks about someone's body, clothing or appearance", "asking questions about someone's sex life", "telling sexually offensive jokes" and "touching someone against their will, for example hugging them".</li>
<li><b>Banter.</b> Acas says: "What some people might consider as joking, 'banter' or part of their workplace culture can still be sexual harassment."</li>
<li><b>Online too.</b> Acas says it can happen in person or online, "for example in meetings, email, social media or messaging tools."</li>
<li><b>Who is protected.</b> Acas says the law protects employees and workers, contractors and self-employed people hired to personally do the work, and job applicants.</li>
<li><b>Reporting it.</b> Acas says: "Sexual harassment is a 'qualifying disclosure' under whistleblowing law."</li>
</ul>

<h2 id="third-parties">Harassment by customers and the public</h2>
<ul>
<li>Acas says: "From 30 October 2026, employers are liable for harassment from third parties as well as from other workers." It adds: "This is unless they have taken all reasonable steps to prevent it."</li>
<li><b>Who is a third party.</b> Acas says it can be anyone in contact with workers who does not work for their organisation, such as clients, customers, members of the public and people at conferences or events.</li>
</ul>

<h2 id="what-to-do">What to do</h2>
<ul>
<li><b>Try to sort it out informally first.</b> GOV.UK and Acas both say this. If you feel able to talk to the person, Acas suggests you "explain what they did and how it made you feel", "stay calm" and "be firm, not aggressive".</li>
<li><b>Talk to someone at work.</b> GOV.UK names your manager, the HR department or your trade union representative.</li>
<li><b>Keep a diary.</b> Acas says: "It's a good idea to keep a diary or record of the bullying". It lists what happened, how it made you feel, dates and times, evidence such as emails or screenshots, and witnesses. It adds: "This should not stop you reporting the bullying."</li>
<li><b>Raise a grievance.</b> GOV.UK says: "If this does not work, they can make a formal complaint using their employer's grievance procedure." Acas says you can also do this if the situation is too serious to be resolved informally. Our page on <a href="../raise-a-grievance-at-work/">raising a grievance</a> has the steps and a letter, and you may have the <a href="../right-to-be-accompanied/">right to be accompanied</a> at the meeting.</li>
<li><b>Then a tribunal, for harassment.</b> GOV.UK says: "If this does not work and they're still being harassed, they can take legal action at an employment tribunal." There is a time limit: see our page on <a href="../discrimination-at-work/#time-limit">discrimination at work</a>.</li>
<li><b>Support.</b> Acas names its helpline, a trade union representative, the Samaritans and an employee assistance programme, if your employer has one.</li>
</ul>

<h2 id="resigning">If it gets so bad that you leave</h2>
<ul>
<li>Acas says you might be able to claim constructive dismissal if "you have to leave your job because of severe bullying that your employer did nothing about" and you have the legal status of employee.</li>
<li>Acas says: "Resigning from your job is a big step to take. You should consider this very carefully."</li>
<li>Our page on <a href="../constructive-dismissal/">constructive dismissal</a> sets out what to do first, and the time limit.</li>
</ul>

<h2 id="employer">What your employer must do</h2>
<ul>
<li>GOV.UK says: "Employers are responsible for preventing bullying and harassment - they're liable for any harassment suffered by their employees."</li>
<li><b>A duty of care.</b> Acas says: "Employers also have a legal duty of care to protect their workers from harm. This includes dealing with bullying issues."</li>
<li><b>Complaints.</b> Acas says employers should "take any bullying complaint seriously and look into it as soon as possible".</li>
<li><b>All reasonable steps.</b> Acas says: "Employers must take all reasonable steps to prevent workers from experiencing harassment." It adds: "Taking all reasonable steps means doing what is possible with the available resources."</li>
<li><b>Sexual harassment.</b> Acas says: "On 30 October 2026, the Employment Rights Act 2025 strengthened the law so that employers have to take 'all reasonable steps'. Before, employers only had to take 'reasonable steps'."</li>
</ul>

<h2>For employers</h2>
<ul>
<li><b>The duty changed on 30 October 2026.</b> You must take all reasonable steps to prevent sexual harassment of your workers, and you can be liable for harassment by third parties unless you have taken all reasonable steps to prevent it.</li>
<li><b>No set list.</b> Acas says: "There's no set list of steps that all employers must take." It says to consider the risks, consider the steps that would reduce them, decide which are reasonable, and take them.</li>
<li><b>Steps Acas gives as examples:</b> a bullying and harassment policy, regular risk assessments, training workers, ways of reporting, and monitoring and recording incidents and the action taken.</li>
<li><b>For customers and the public,</b> Acas suggests reviewing customer and supplier contracts, telling customers the consequences of harassing workers, for example on posters, and training staff in safety and de-escalation.</li>
<li><b>Write down why.</b> Acas says: "It is a good idea for employers to record why they have not taken steps they've decided are not reasonable."</li>
<li><b>If you do not act.</b> Acas says the Equality and Human Rights Commission could take action against you, and that you might have to pay a higher rate of compensation if a worker wins a claim.</li>
<li><b>Handle complaints fairly.</b> Acas says: "Employers must follow a full and fair procedure for handling harassment complaints."</li>
</ul>

<h2>Where the official pages differ</h2>
<ul>
{BH_DIFFER}
</ul>

<h2>What the official pages do not say</h2>
<ul>
{BH_NOT}
</ul>
"""
faq_bh = [
    ("Is bullying at work illegal?",
     "GOV.UK says bullying itself is not against the law, but harassment is. Acas says there is no specific law against bullying, but that employers have a legal duty of care to protect their workers from harm, which includes dealing with bullying issues."),
    ("What is the difference between bullying and harassment?",
     "GOV.UK says harassment is unlawful under the Equality Act 2010 when the unwanted behaviour is related to a protected characteristic such as age, sex, disability or race. Acas says there is no legal definition of bullying, and that bullying behaviour can be discrimination if it relates to a protected characteristic."),
    ("What counts as harassment at work?",
     "Acas says the unwanted behaviour must have the purpose or effect of either violating someone's dignity or creating an intimidating, hostile, degrading, humiliating or offensive environment for them. It says it does not matter if the behaviour was intended or not."),
    ("Is my employer responsible if a customer harasses me?",
     "Acas says that from 30 October 2026 employers are liable for harassment from third parties as well as from other workers, unless they have taken all reasonable steps to prevent it."),
    ("What should I do if I am being bullied at work?",
     "GOV.UK says to see if you can sort out the problem informally first, then talk to your manager, HR or trade union representative, then make a formal complaint using the grievance procedure. Acas says it is a good idea to keep a diary or record of the bullying."),
    ("Can I resign and claim constructive dismissal because of bullying?",
     "Acas says you might be able to claim constructive dismissal if you have to leave your job because of severe bullying that your employer did nothing about and you have the legal status of employee. It says resigning is a big step and you should consider it very carefully."),
]
BH_SOURCES = (
    f'<p>Sources: GOV.UK on <a href="{SRC["govuk_bullying"]}" rel="noopener">workplace bullying and harassment</a> (no date shown); the Acas guide to bullying at work: '
    f'<a href="{SRC["acas_bullying"]}" rel="noopener">what bullying is</a> and <a href="{SRC["acas_bullying_if"]}" rel="noopener">if you think you are being bullied</a> (both 16 December 2025); '
    f'the Acas guide to harassment at work: <a href="{SRC["acas_harassment_law"]}" rel="noopener">what the law says</a> and <a href="{SRC["acas_harassment_prevent"]}" rel="noopener">preventing harassment</a>; '
    f'the Acas guide to sexual harassment: <a href="{SRC["acas_sexual_harassment"]}" rel="noopener">what sexual harassment is</a> and <a href="{SRC["acas_sexual_prevent"]}" rel="noopener">preventing sexual harassment</a> '
    f'(each last updated 30 October 2026); and an <a href="{SRC["acas_sexual_news"]}" rel="noopener">Acas news item</a> of 3 September 2026. Checked on {BH_CHECKED}.</p>')
guide("bullying-and-harassment-at-work/",
      "Bullying and harassment at work: what counts, the law and what to do",
      "Plain-English guide to bullying and harassment at work: what counts, whether it is against the law, sexual harassment, harassment by customers since 30 October 2026, what to do and what an employer must do. With a short checker.",
      g_bh, faq_bh, [], BH_JS, checked=BH_CHECKED, sources_html=BH_SOURCES)

# ---------- Home ----------
home = f"""
<h1>Check your job rights, free</h1>
<p class="lead">The rules on unfair dismissal change on 1 January 2027. This free checker and its plain-English guides tell you whether you have been in your job long enough to be protected, the day your protection is due to begin, and what else is changing.</p>
<div class="tools">
<a href="unfair-dismissal-checker/"><b>Unfair dismissal checker</b>Enter the day you started and, if the job is ending, your last day. See whether the 2-year or the 6-month rule applies and where you stand.</a>
</div>

<h2 id="guides">Guides</h2>
<div class="tools">
<a href="first-six-months-in-a-job/"><b>Your first 6 months in a job</b>The rights you have from day one, the notice you must get, what probation does and does not change, and the day your protection begins.</a>
<a href="probation-period-rules/"><b>Probation periods: the rules</b>What Acas says on length, reviews, extending and dismissal during probation, with a tool that shows whether a probation ends before protection from unfair dismissal begins.</a>
<a href="probation-review-meeting-letter/"><b>Probation review meeting letter</b>For employers: what Acas says about review meetings, what to put in the invitation, bringing someone, and what to do after. With a free letter to edit.</a>
<a href="extend-probation-period/"><b>Extending a probation period</b>For employers: when it makes sense, confirming it before the first period ends, what to agree, how long, and absence. With the kit's letter.</a>
<a href="how-long-does-a-warning-last/"><b>How long a warning lasts</b>Acas's examples of six and 12 months, setting periods in your procedure, and what happens when a warning expires. With a date tool.</a>
<a href="gross-misconduct/"><b>Gross misconduct</b>For employers: what it is, the examples, dismissal without notice after a fair process, and the pay still owed. With a tick list.</a>
<a href="disciplinary-investigation/"><b>Investigating before a disciplinary</b>For employers: who investigates, meetings, witnesses, the report and what comes next, from the Acas guide and Code.</a>
<a href="responding-to-a-grievance/"><b>Responding to a grievance</b>For employers: the meeting within 5 working days, the right to a companion, the written decision and the appeal, with a date tool.</a>
<a href="dismissal-letter-with-notice/"><b>Dismissal letter with notice</b>For employers: the reasons, end date, notice and right of appeal Acas says to give in writing, the legal minimum notice and pay in lieu. With the kit's letter.</a>
<a href="informal-warning-letter-of-concern/"><b>Letter of concern</b>For employers: raising conduct or performance informally first, how it differs from a formal warning, and what to put in the letter. With the kit's letter.</a>
<a href="written-reasons-for-dismissal-letter/"><b>Written reasons for dismissal</b>For employers: who can ask, the 14 days, the pregnancy and maternity rule, two weeks' pay if you fail, and what to put in the letter. With the kit's letter.</a>
<a href="continuous-employment-six-months/"><b>When the 6 months starts</b>For employers: when continuous employment starts, which weeks count, and how statutory notice can move the end date. With the kit's start dates tracker.</a>
<a href="probation-plan-for-new-starter/"><b>Probation plan for a new starter</b>For employers: what Acas says to set out on day one, what the written statement must say, and our own suggested plan. With the kit's plan.</a>
<a href="probation-passed-letter/"><b>Probation passed letter</b>For employers: confirming it in writing, the new terms, what might change, and why the 6-month rule is a separate date. With the kit's letter.</a>
<a href="disciplinary-meeting-invitation-letter/"><b>Disciplinary meeting invitation letter</b>For employers: what the Acas Code says the letter must cover, the right to bring someone, the 5 working days rule, and what to do if they do not come. With the kit's letter.</a>
<a href="probation-dismissal-letter/"><b>Probation dismissal letter</b>For employers: dismissing in the first months of a job, the notice, what to put in the letter, appeals, and why the first 6 months matter from 2027. With the kit's letters.</a>
<a href="performance-improvement-plan/"><b>Performance improvement plan</b>For employers: understanding the cause, support first, what Acas says the plan sets out, the letter, and what happens if it does not work. With the kit's letter.</a>
<a href="written-warning-letter/"><b>Written warning letter</b>For employers: the six things Acas says a first or final written warning should say, how long it lasts, appeals, and what happens next. With the kit's letter.</a>
<a href="disciplinary-appeal/"><b>Disciplinary or dismissal appeal</b>For employers: time to appeal, who should hear it, the invitation, the companion, and what the outcome letter should include. With the kit's letters.</a>
<a href="fixed-term-contract-ending/"><b>Fixed-term contract ending</b>For employers: no notice at the end date, but it is a dismissal; fair reasons, redundancy pay, written reasons, ending early and the 4-year rule. With the kit's checklist.</a>
<a href="how-to-dismiss-an-employee-fairly/"><b>How to dismiss an employee fairly</b>The steps in the Acas Code of Practice: the facts, the letter, the meeting, the right to a companion, warnings and appeals. With a list to tick through.</a>
<a href="employers-unfair-dismissal-2027/"><b>Small employers: before 1 January 2027</b>Which staff are covered on the day, December dismissals, probation, fair reasons and a short list to work through.</a>
<a href="employment-tribunal-time-limit-calculator/"><b>Tribunal time limit calculator</b>The limit for most claims went from 3 months to 6 months on 1 October 2026. Pick the kind of claim, enter the date and see the last day to tell Acas.</a>
<a href="notice-period-calculator/"><b>Notice period calculator</b>The legal minimum notice from an employer, from 1 week up to 12 weeks by years worked, the notice when you resign, and the last day of the job by our count.</a>
<a href="redundancy-pay-calculator/"><b>Redundancy pay calculator</b>The legal minimum redundancy pay from your age, years worked and weekly pay, shown line by line, with the weekly limit and the most you can get.</a>
<a href="statutory-sick-pay-calculator/"><b>Statutory sick pay calculator</b>The legal minimum sick pay from your pay and days off sick, under the rules from 6 April 2026: paid from the first full day, with no lowest amount of pay needed.</a>
<a href="holiday-entitlement-calculator/"><b>Holiday entitlement calculator</b>The legal minimum paid holiday from the days you work each week, for a full year or part of one, and for hours that change from week to week.</a>
<a href="holiday-pay-calculator/"><b>Holiday pay calculator</b>The legal minimum holiday pay: a week's pay for each week of holiday, the 52-week average if your pay or hours change, rolled-up holiday pay, and pay for holiday not taken when a job ends.</a>
<a href="minimum-wage-checker/"><b>Minimum wage checker</b>See whether your pay is at least the legal minimum for your age, from your pay and hours. With the rates from 1 April 2026 and the higher rates from 1 April 2027.</a>
<a href="maternity-pay-calculator/"><b>Maternity pay calculator</b>The legal minimum maternity pay from your due date and pay: 90% of average pay for 6 weeks, then a set weekly figure for 33 weeks. With your qualifying week and the dates to tell your employer.</a>
<a href="paternity-pay-calculator/"><b>Paternity pay calculator</b>The legal minimum paternity pay for 1 or 2 weeks from the due date and your pay, whether you have been in the job long enough, and the leave you can take from your first day in a job.</a>
<a href="shared-parental-leave-pay-calculator/"><b>Shared parental leave and pay calculator</b>How many weeks of leave and pay are left to share after maternity leave, how much the shared pay is, who qualifies and the notice to give your employer.</a>
<a href="adoption-pay-leave-calculator/"><b>Adoption pay and leave calculator</b>The legal minimum adoption pay from your pay: 90% of average pay for 6 weeks, then a set weekly figure for 33 weeks. With when your leave can start and the days to tell your employer by.</a>
<a href="neonatal-care-leave-pay-calculator/"><b>Neonatal care leave and pay calculator</b>Extra leave when a baby spends 7 full days or more in neonatal care: how many weeks have built up, up to 12, how much the pay is and the last day to take it.</a>
<a href="bereaved-partners-paternity-leave/"><b>Bereaved partner's paternity leave</b>Up to 52 weeks of leave to care for a child if the child's mother or main adopter dies in the first year. Who can take it, how to tell an employer, and a tool for the dates.</a>
<a href="unpaid-parental-leave/"><b>Unpaid parental leave</b>Up to 18 weeks off for each child before they turn 18, a right from the first day in a job. Who can take it, the 4 weeks a year limit, the 21 days' notice, and a tool for the weeks left.</a>
<a href="carers-leave/"><b>Carer's leave</b>Up to a week of unpaid leave every 12 months to care for someone with a long-term need, a right from the first day in a job. Who counts, the notice to give, and a tool for the dates.</a>
<a href="time-off-for-dependants/"><b>Time off for dependants</b>Emergency time off when someone who depends on you is ill, hurt or left without care. What counts, how much time is reasonable, whether it is paid, and what to tell your employer.</a>
<a href="flexible-working-request/"><b>Flexible working requests</b>Your right to ask to change your hours, days or place of work from day one. What a request must include, the 2-month limit, the 8 reasons an employer can say no, and a tool for the dates.</a>
<a href="time-off-for-bereavement/"><b>Time off for bereavement</b>What the law gives you when someone dies: time off for a dependant, 2 weeks of parental bereavement leave and pay, and the new bereavement leave due in April 2027. With a tool for the dates.</a>
<a href="zero-hours-contracts/"><b>Zero-hours contracts</b>The rights you have now, the ban on clauses that stop you working elsewhere, and the planned rights to guaranteed hours and to payment for cancelled shifts.</a>
<a href="written-statement-of-employment/"><b>Written statement</b>What an employer must give you in writing on or before your first day, what can follow within 2 months, and a tool that works out the dates.</a>
<a href="right-to-be-accompanied/"><b>Right to be accompanied</b>Who you can bring to a disciplinary or grievance meeting, what they can do, and how far you can move the date if they cannot come.</a>
<a href="payslips-and-deductions-from-pay/"><b>Payslips and deductions</b>What a payslip must show, when an employer can take money from your pay, and the 10% limit for till shortages in shop work.</a>
<a href="raise-a-grievance-at-work/"><b>Raising a grievance</b>The steps from a quiet word to a formal complaint, the meeting and the appeal, with a tool that writes your grievance letter.</a>
<a href="working-hours-and-rest-breaks/"><b>Working hours and breaks</b>The 48-hour week and opting out, breaks, rest between shifts, night work and under-18s, with a tool that works out your average hours.</a>
<a href="suspended-from-work/"><b>Suspended from work</b>Whether you are paid, how long it can last, what you can do while suspended and what to do if it is unfair, with a tool that checks your pay.</a>
<a href="redundancy-rights/"><b>Redundancy rights</b>Consultation, fair selection, another job with a 4-week trial and time off to look for work, with a tool for the consultation period and time off pay.</a>
<a href="changes-to-employment-contract/"><b>Changes to your contract</b>When an employer can change your pay, hours or place of work, what to do if you do not agree, and fire and rehire, with a tool that writes a "working under protest" letter.</a>
<a href="sick-leave-and-fit-notes/"><b>Sick leave and fit notes</b>Self-certifying for 7 days, when you need a fit note, what it says, going back to work and holiday while off sick, with a tool for the dates.</a>
<a href="pregnancy-at-work/"><b>Pregnancy at work</b>When to tell your employer, paid time off for antenatal appointments, the safety check of your job, sickness and protection from dismissal, with a tool for the dates.</a>
<a href="constructive-dismissal/"><b>Constructive dismissal</b>Resigning because of how your employer treated you: what counts, what to do before you resign, who can claim and the time limit, with a tool for the dates.</a>
<a href="discrimination-at-work/"><b>Discrimination at work</b>The 9 protected characteristics, direct and indirect discrimination, harassment and victimisation, what to do and the time limit, with a tool that keeps a record.</a>
<a href="bullying-and-harassment-at-work/"><b>Bullying and harassment</b>What counts, whether it is against the law, sexual harassment, harassment by customers since 30 October 2026 and what to do, with a short checker.</a>
<a href="unfair-dismissal-changes-2027/"><b>The other changes</b>The limit on compensation goes, written reasons after 6 months, spent convictions, and 6 months to claim. With a tool for your own date.</a>
</div>

<h2 id="changes">What changes on 1 January 2027</h2>
<div class="card">
<ul>
<li><b>Protection after 6 months, not 2 years.</b> Most employees will be able to claim unfair dismissal once they have been in the job for 6 months.</li>
<li><b>People already in a job are covered.</b> If you have 6 months or more on 1 January 2027, you are protected from that day.</li>
<li><b>The day the job ends decides the rule.</b> A dismissal that takes effect before 1 January 2027 is still under the 2-year rule.</li>
<li><b>No limit on compensation.</b> The cap on what a tribunal can award for unfair dismissal is removed from the same day.</li>
<li><b>Written reasons after 6 months.</b> The right to ask for written reasons for a dismissal also drops from 2 years to 6 months.</li>
<li><b>Day-one rights stay as they are.</b> Protection from discrimination and from "automatically unfair" dismissal still needs no minimum time in the job.</li>
<li><b>England, Scotland and Wales only.</b> The change does not apply in Northern Ireland.</li>
</ul>
</div>
<p>Sources: business.gov.uk guides for <a href="{SRC["employee"]}" rel="noopener">employees</a> and <a href="{SRC["employer"]}" rel="noopener">employers</a>, <a href="{SRC["govuk_eligibility"]}" rel="noopener">GOV.UK</a> and <a href="{SRC["acas_probation"]}" rel="noopener">Acas</a>. Checked on {CHECKED}.</p>

{('<h2 id="employers">For employers</h2>' + chr(10) + '<div class="tools">' + chr(10) + shop.home_card(SITE_ID) + chr(10) + '</div>' + chr(10)) if shop.on_sale(SITE_ID) else ""}
<h2>Who is this for?</h2>
<p>People in their first two years in a job who want to know where they stand, and small employers who want to get their dates right before the rule changes. It covers England, Scotland and Wales.</p>
<p>Renting a home in England? Our sister site <a href="https://fairnoticecheck.co.uk/">Fair Notice</a> has free checkers for eviction notices and rent increases.</p>
<p>Let a holiday home or a room to visitors? Our sister site <a href="https://hostrulescheck.co.uk/">Host Rules Check</a> shows which places in the UK charge a visitor levy and what a host must do.</p>
"""
page("", "Job Rights Check: unfair dismissal checker and work calculators",
     "Free plain-English checkers for England, Scotland and Wales: the 6-month unfair dismissal rule from 1 January 2027, notice, holiday, sick and redundancy pay.",
     home, 0)

# ---------- The paid kit: sales page and download page (see tools/shop.py) ----------
SHOP_PATH = shop.build(SITE_ID, page, BASE, CHECKED)

# ---------- Sitemap ----------
urls = [""] + [p for p, _ in ALL_PAGES] + [SHOP_PATH]
# Pages whose facts were read on a later day than CHECKED carry their own date.
LASTMOD = {"how-to-dismiss-an-employee-fairly/": "2026-12-01", "neonatal-care-leave-pay-calculator/": "2026-12-01",
           "paternity-pay-calculator/": "2026-12-01", "shared-parental-leave-pay-calculator/": "2026-12-01", "adoption-pay-leave-calculator/": "2026-12-01",
           "bereaved-partners-paternity-leave/": "2026-12-01", "unpaid-parental-leave/": "2026-12-01", "carers-leave/": "2026-12-01", "time-off-for-dependants/": "2026-12-01", "flexible-working-request/": "2026-12-01", "time-off-for-bereavement/": "2026-12-01", "zero-hours-contracts/": "2026-12-01", "written-statement-of-employment/": "2026-12-01", "right-to-be-accompanied/": "2026-12-01", "payslips-and-deductions-from-pay/": "2026-12-01", "raise-a-grievance-at-work/": "2026-12-01", "working-hours-and-rest-breaks/": "2026-12-01", "suspended-from-work/": "2026-12-01", "redundancy-rights/": "2026-12-01", "changes-to-employment-contract/": "2026-12-01", "sick-leave-and-fit-notes/": "2026-12-01", "pregnancy-at-work/": "2026-12-01", "constructive-dismissal/": "2026-12-01", "discrimination-at-work/": "2026-12-01", "bullying-and-harassment-at-work/": "2026-12-01"}
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{BASE}{u}</loc><lastmod>{LASTMOD.get(u, CHECKED_ISO)}</lastmod></url>\n")
    f.write("</urlset>\n")
# ---------- The "page not found" page (404.html) ----------
page("", "Page not found | Job Rights Check",
     "That page is not on Job Rights Check. Here are the free checker and the guides to job rights in England, Scotland and Wales.",
     f"""<h1>We could not find that page</h1>
<p class="lead">The address may have been typed wrongly, or the page may have moved. Everything on Job Rights Check is one press away from here.</p>
<h2>Free checker</h2>
<div class="tools">
<a href="{BASE}unfair-dismissal-checker/"><b>Unfair dismissal checker</b>Enter the day you started and, if the job is ending, your last day. See whether the 2-year or the 6-month rule applies and where you stand.</a>
</div>
<h2>Guides</h2>
<p>Every guide and calculator is listed on the <a href="{BASE}#guides">home page</a>, with <a href="{BASE}#changes">what is changing</a> and when.</p>
""", 0, not_found=True)

# ---------- robots.txt: tells search engines that every page may be read, and where the page list is ----------
with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
print("built", len(urls), "pages")

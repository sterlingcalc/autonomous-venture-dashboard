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

BASE = "https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/job-rights-check/"
OUT = os.path.join(os.path.dirname(__file__), "..", "sites", "job-rights-check")
CHECKED = "30 November 2026"
CHECKED_ISO = "2026-11-30"

facts = json.load(open(os.path.join(OUT, "facts.json"), encoding="utf-8"))
SRC = {k: v["url"] for k, v in facts["sources"].items()}
UD = facts["unfair_dismissal"]
e = html.escape

# ---------- Page view counting ----------
# The same free counter as Fair Notice (see CLAUDE.md, "Page view counts"). No cookies. Only counts on the live site.
# Keep COUNT_SPACE the same as in tools/page-views.config.json.
COUNT_SPACE = "jobrightscheck-uk"


def count_key(path):
    return path.strip("/") or "home"


def count_js(path):
    return ("(function(){try{if(location.hostname!=='sterlingcalc.github.io'||navigator.webdriver)return;"
            "fetch('https://abacus.jasoncameron.dev/hit/" + COUNT_SPACE + "/" + count_key(path) + "',"
            "{mode:'no-cors',credentials:'omit',keepalive:true}).catch(function(){});}catch(e){}})();")


ADVICE = (f'<a href="{SRC["acas"]}" rel="noopener">Acas</a> or '
          '<a href="https://www.citizensadvice.org.uk/work/" rel="noopener">Citizens Advice</a>')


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
<a class="logo" href="{up or './'}">Job Rights <span>Check</span></a>
<nav><a href="{up}unfair-dismissal-checker/">Unfair dismissal checker</a><a href="{up or "./"}#changes">What is changing</a></nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer><div class="wrap">
<p><b>Job Rights Check</b> is a free, independent guide to job rights in England, Scotland and Wales. It is general information, not legal advice, and it is not run by the government or by Acas. The rules are different in Northern Ireland.</p>
<p>Facts last checked against GOV.UK, business.gov.uk and Acas on {CHECKED}. If you have lost your job or think you are about to, get free advice from {ADVICE}.</p>
<p>This site counts how many times each page is opened, using a free counting service. It uses no cookies and collects no names or other personal details. Nothing you type into a checker leaves your phone or computer.</p>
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
<li><b>Act quickly: there are strict time limits.</b> The government says you must notify Acas within the time limit, which is usually <b>6 months minus 1 day</b>, and that this was extended from 3 months on 1 October 2026. GOV.UK says that if you were dismissed before 1 October 2026 you may need to claim within 3 months.</li>
<li>The Acas page on unfair dismissal, read on {CHECKED}, still says someone "might only have 3 months minus 1 day". The pages do not agree, so <b>do not wait</b>: check your own deadline with Acas in the first few weeks.</li>
<li>Once you get your certificate from Acas, you have at least 1 month left to make the claim.</li>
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

<p>Sources: business.gov.uk guides for <a href="{SRC["employee"]}" rel="noopener">employees</a> and <a href="{SRC["employer"]}" rel="noopener">employers</a>, the government's <a href="{SRC["factsheet"]}" rel="noopener">unfair dismissal factsheet</a>, GOV.UK on <a href="{SRC["govuk_eligibility"]}" rel="noopener">who can claim</a> and <a href="{SRC["govuk_what_to_do"]}" rel="noopener">what to do if you are dismissed</a>, and Acas on <a href="{SRC["acas"]}" rel="noopener">unfair dismissal</a> and <a href="{SRC["acas_probation"]}" rel="noopener">probation periods</a>. Checked on {CHECKED}.</p>
"""
ld = {"@context": "https://schema.org", "@type": "FAQPage",
      "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
page("unfair-dismissal-checker/",
     "Unfair dismissal checker: the 6-month rule from 1 January 2027",
     "Free checker for the new unfair dismissal rule in England, Scotland and Wales. Enter your start date to see whether the 2-year or 6-month rule applies and the day you are protected.",
     checker, 1, "<script>\n" + CHECK_JS + "</script>", head)

# ---------- Home ----------
home = f"""
<h1>Check your job rights, free</h1>
<p class="lead">The rules on unfair dismissal change on 1 January 2027. This free checker tells you, in plain English, whether you have been in your job long enough to be protected, and the day your protection is due to begin.</p>
<div class="tools">
<a href="unfair-dismissal-checker/"><b>Unfair dismissal checker</b>Enter the day you started and, if the job is ending, your last day. See whether the 2-year or the 6-month rule applies and where you stand.</a>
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

<h2>Who is this for?</h2>
<p>People in their first two years in a job who want to know where they stand, and small employers who want to get their dates right before the rule changes. It covers England, Scotland and Wales.</p>
<p>Renting a home in England? Our sister site <a href="../fair-notice/">Fair Notice</a> has free checkers for eviction notices and rent increases.</p>
"""
page("", "Job Rights Check: free unfair dismissal checker for the 6-month rule",
     "Free plain-English checker for the unfair dismissal rule change on 1 January 2027 in England, Scotland and Wales. See if you have been in your job long enough to be protected.",
     home, 0)

# ---------- Sitemap ----------
urls = ["", "unfair-dismissal-checker/"]
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{BASE}{u}</loc><lastmod>{CHECKED_ISO}</lastmod></url>\n")
    f.write("</urlset>\n")
print("built", len(urls), "pages")

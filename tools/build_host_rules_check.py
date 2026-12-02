#!/usr/bin/env python3
"""Builds the Host Rules Check pages in sites/host-rules-check/ from facts.json.

Run from the top of the repository:  python3 tools/build_host_rules_check.py
Every figure and quote on the site comes from sites/host-rules-check/facts.json, which holds what each council's or
government's own page said on the day it was read. Change CHECKED whenever the facts are read again.
Leave out anything that is not on an official page. Things the official pages do not say are listed on each page
under "What the pages we read do not say" instead of guessed.
"""
import html
import json
import os
import re
import books  # the lab's books on Amazon: one box on the pages named in tools/books.config.json (tools/books.py)

# The site has had its own address since 1 December 2026. It is still built into sites/host-rules-check/ in this
# repository, and Cloudflare Pages shows that folder at the address below (see CLAUDE.md, "Own website addresses").
HOST = "hostrulescheck.co.uk"
SITE_PATH = "/"
BASE = "https://" + HOST + SITE_PATH
# The site's name for search engines. Google reads this from WebSite data on the home page of a site that has an
# address of its own (its page "Site names in Google Search", read 1 Dec 2026). It goes on the home page only.
SITE_LD = ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite",
           "name": "Host Rules Check", "alternateName": ["hostrulescheck.co.uk"], "url": BASE}, ensure_ascii=False) + "</script>\n")
# Where the same pages still sit on the free shared address. A visitor who lands there is sent on to BASE.
OLD_HOST = "sterlingcalc.github.io"
OLD_PATH = "/autonomous-venture-dashboard/sites/host-rules-check/"
MOVE_JS = ("(function(){try{var l=location;if(l.hostname==='" + OLD_HOST + "'&&l.pathname.indexOf('" + OLD_PATH + "')===0)"
           "l.replace('" + BASE + "'+l.pathname.slice(" + str(len(OLD_PATH)) + ")+l.search+l.hash);}catch(e){}})();")
OUT = os.path.join(os.path.dirname(__file__), "..", "sites", "host-rules-check")
SITE_ID = "host-rules-check"

# Customer service address (since 2 Dec 2026): shown in the footer and under "Common questions" on every page.
# Cloudflare Email Routing passes it on to the owner's inbox, which is never written in this repository.
SUPPORT = "support@hostrulescheck.co.uk"
SUPPORT_A = '<a href="mailto:' + SUPPORT + '">' + SUPPORT + '</a>'
SUPPORT_FOOT = "<p><b>Contact:</b> questions about this site, or about something you bought from us? Email " + SUPPORT_A + ". We cannot give legal or tax advice on your own case.</p>"
SUPPORT_FAQ = '<p class="small">Something not answered here? Email ' + SUPPORT_A + '.</p>'

def with_support(body):
    """Puts the contact line straight under every 'Common questions' heading."""
    return re.sub(r'(<h2(?: id="questions")?>Common questions</h2>)', lambda m: m.group(1) + "\n" + SUPPORT_FAQ, body)
CHECKED = "1 December 2026"
CHECKED_ISO = "2026-12-01"

facts = json.load(open(os.path.join(OUT, "facts.json"), encoding="utf-8"))
SOURCES = facts["sources"]
e = html.escape
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def day(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


# ---------- Page view counting ----------
# The same free counter as the other lab sites (see CLAUDE.md, "Page view counts"). No cookies. Only counts on the live site.
# Keep COUNT_SPACE the same as in tools/page-views.config.json.
COUNT_SPACE = "hostrulescheck-uk"


def count_key(path):
    return path.strip("/") or "home"


def count_js(path):
    return ("(function(){try{var l=location;if(l.hostname!=='" + HOST + "'||l.pathname.indexOf('" + SITE_PATH + "')!==0||navigator.webdriver)return;"
            "fetch('https://abacus.jasoncameron.dev/hit/" + COUNT_SPACE + "/" + count_key(path) + "',"
            "{mode:'no-cors',credentials:'omit',keepalive:true}).catch(function(){});}catch(e){}})();")


def page(path, title, desc, body, depth, script="", head="", not_found=False):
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
<meta property="og:image:alt" content="Host Rules Check: does my place charge a visitor levy?">
<meta property="og:site_name" content="Host Rules Check">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}style.css">
{head}</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{up or './'}">Host Rules <span>Check</span></a>
<nav><a href="{up or './'}#lookup">Lookup</a><a href="{up or './'}#places">Places</a><a href="{up}visitor-levy-calculator/">Calculator</a><a href="{up}wales-visitor-levy-and-register/">Wales</a><a href="{up or './'}#guides">Guides</a></nav>
</div></header>
<main class="wrap">
{with_support(body)}{books.at(SITE_ID, path, not_found)}
</main>
<footer><div class="wrap">
<p><b>Host Rules Check</b> is a free, independent guide to visitor levies for people who let holiday homes, rooms and other places to stay in the UK. It is general information, not legal or tax advice, and it is not run by any council or government.</p>
<p>Facts last read on the councils' and governments' own pages on {CHECKED}. Dates and rates can change. Check the official page, linked at the bottom of each guide, before you rely on a figure.</p>
{SUPPORT_FOOT}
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


def a(key, text):
    return f'<a href="{e(SOURCES[key]["url"])}" rel="noopener">{e(text)}</a>'


def says(who, text):
    """One quoted line from an official page, word for word."""
    return f'<p class="q">{who}: "{e(text)}"</p>'


def ul(items, raw=False):
    return "<ul>\n" + "\n".join(f"<li>{x if raw else e(x)}</li>" for x in items) + "\n</ul>"


def sources_html(keys):
    rows = []
    for k in keys:
        s = SOURCES[k]
        date = "" if s["page_date"].startswith("no date") else f' ({e(s["page_date"])})'
        rows.append(f'<li><a href="{e(s["url"])}" rel="noopener">{e(s["name"])}</a>{date}</li>')
    return f'<h2 id="sources">Official pages this guide is based on</h2>\n<p>All read on {CHECKED}.</p>\n<ul>\n' + "\n".join(rows) + "\n</ul>"


DATE_JS = """
function parseDay(v){if(!v)return null;var p=v.split('-');var d=new Date(Date.UTC(+p[0],+p[1]-1,+p[2]));return isNaN(d)?null:d;}
function addDays(d,n){return new Date(d.getTime()+n*86400000);}
function nice(d){return d.toLocaleDateString('en-GB',{day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
"""

# ---------- "Does this booking count?" ----------
# One small checker on every place page. P is that place's rules, written from facts.json.
BOOK_JS = DATE_JS + """
var P=__P__;
function show(cls,big,lines){var h='<div class="result'+(cls?' '+cls:'')+'"><div class="big">'+esc(big)+'</div><ul>';
  for(var i=0;i<lines.length;i++)h+='<li>'+esc(lines[i])+'</li>';
  document.getElementById('bout').innerHTML=h+'</ul><p class="hint">This is a guide to the published rules, not a ruling. '+esc(P.ask)+'</p></div>';}
function plural(n,w){return n+' '+w+(n===1?'':'s');}
function checkBooking(){
  var bk=parseDay(document.getElementById('bk').value),fn=parseDay(document.getElementById('fn').value);
  var nn=parseInt(document.getElementById('nn').value,10);
  if(!bk||!fn||!(nn>=1)||nn>366){show('warn','Fill in both dates and the number of nights',['Use the day the booking was made, the first night of the stay, and how many nights it is for.']);return;}
  if(bk>fn){show('warn','Check the dates',['The day the booking was made is after the first night of the stay.']);return;}
  var start=parseDay(P.start),from=parseDay(P.from),last=addDays(fn,nn-1);
  if(last<start){show('','No levy on this stay',['Every night is before '+nice(start)+', the day the levy '+(P.live?'started':'starts')+' in '+P.name+'.']);return;}
  if(P.longStay&&nn>=P.longStay){show('','No levy on this stay',[P.longStayLine]);return;}
  var after=fn>=start?nn:Math.round((last-start)/86400000)+1;
  var liable=P.cap?Math.min(after,P.cap):after;
  if(bk>=from){
    var lines=['It was booked on or after '+nice(from)+', and it includes nights on or after '+nice(start)+'.'];
    if(fn<start)lines.push('Only nights from '+nice(start)+' count. That is '+plural(after,'night')+' of this stay.');
    if(P.cap&&after>P.cap)lines.push(P.capRefund?P.capLine.replace('{n}',after):'The levy is charged on '+plural(P.cap,'night')+', not all '+after+': '+P.capLine);
    else lines.push('The levy is charged on '+plural(liable,'night')+'.');
    if(P.cap&&fn<start)lines.push('This stay begins before the levy does. Ask the council how the limit on nights is counted for it.');
    lines.push(P.rateLine);
    show('warn','Yes, the levy applies to this booking',lines);return;
  }
  var pd=document.getElementById('pd'),ans=pd?pd.value:'none';
  var r=P.early[ans]||P.early.none;
  show(r[0],r[1],r[2]);
}
document.getElementById('bgo').addEventListener('click',checkBooking);
"""


def booking_tool(P):
    paid = ""
    if P.get("paidQ"):
        paid = (f'<label for="pd">{e(P["paidQ"])}</label>\n<select id="pd"><option value="unsure">Not sure</option>'
                '<option value="yes">Yes</option><option value="no">No</option></select>\n')
    return f"""<div class="card" id="booking-check">
<h2 style="margin-top:0">Does this booking count?</h2>
<p>Put in one booking to see whether the {e(P["name"])} levy applies to it, going by the published rules.</p>
<label for="bk">The day the booking was made</label>
<input type="date" id="bk">
<label for="fn">The first night of the stay</label>
<input type="date" id="fn">
<label for="nn">Number of nights</label>
<input type="number" id="nn" min="1" max="366" inputmode="numeric" value="2">
{paid}<button type="button" id="bgo">Check this booking</button>
<div id="bout" aria-live="polite"></div>
</div>"""


def booking_js(P):
    js = {k: v for k, v in P.items() if k != "paidQ"}
    return BOOK_JS.replace("__P__", json.dumps(js, ensure_ascii=False).replace("</", "<\\/"))


ALL_PAGES = [
    ("edinburgh-visitor-levy/", "Edinburgh visitor levy: what hosts must do"),
    ("glasgow-visitor-levy/", "Glasgow visitor levy: what hosts must do before 25 January 2027"),
    ("aberdeen-visitor-levy/", "Aberdeen visitor levy: what hosts must do before 1 April 2027"),
    ("stirling-visitor-levy/", "Stirling visitor levy: what hosts must do before 14 June 2027"),
    ("west-dunbartonshire-visitor-levy/", "West Dunbartonshire visitor levy: what hosts must do before 1 July 2027"),
    ("cardiff-visitor-levy/", "Cardiff visitor levy: what hosts must do before 1 April 2027"),
    ("scotland-tourist-tax-visitor-levy-by-council/", "Tourist tax in Scotland: the visitor levy, council by council"),
    ("wales-visitor-levy-and-register/", "Wales: the visitor levy and the register every host must join by 31 March 2027"),
    ("register-holiday-let-wales/", "Do I need to register my holiday let in Wales? A checker, and the form step by step"),
    ("wales-visitor-levy-council-by-council/", "Wales visitor levy, council by council: Anglesey, Conwy, Gwynedd, Pembrokeshire, Powys"),
    ("visitor-levy-calculator/", "Visitor levy calculator: work out the levy on one stay"),
    ("england-visitor-levy-and-register/", "England: the planned visitor levy and the short-term lets register"),
    ("tourist-tax-england-manchester-liverpool/", "Tourist tax in England: Manchester's and Liverpool's visitor charges, and the levy that is planned"),
    ("highland-visitor-levy/", "Highland visitor levy: what is proposed, and how to have your say by 10 December 2026"),
    ("fife-visitor-levy/", "Fife visitor levy: what the draft scheme proposes for hosts"),
    ("falkirk-visitor-levy/", "Falkirk visitor levy: what the draft scheme proposes for hosts"),
    ("dundee-visitor-levy/", "Dundee visitor levy: the two options the council consulted on"),
    ("argyll-and-bute-visitor-levy/", "Argyll and Bute visitor levy: the £5 a room a night proposal, and when councillors meet"),
    ("perth-and-kinross-visitor-levy/", "Perth and Kinross visitor levy: what the draft scheme proposes for hosts"),
    ("showing-the-visitor-levy-in-your-prices/", "Showing the visitor levy in your prices, on booking sites and on the bill"),
    ("airbnb-booking-com-vrbo-visitor-levy/", "Airbnb, Booking.com and Vrbo: who pays the visitor levy to the council?"),
    ("what-the-visitor-levy-is-charged-on/", "What the visitor levy is charged on: breakfast, cleaning, parking and commission"),
    ("vat-and-the-visitor-levy/", "VAT and the visitor levy: is there VAT on it, and does it count towards the threshold?"),
    ("visitor-levy-exemptions-and-refunds/", "Visitor levy exemptions and refunds: who does not pay, place by place"),
    ("visitor-levy-long-stays-and-night-limits/", "Long stays and the visitor levy: limits on nights, place by place"),
    ("visitor-levy-cancellations-no-shows-and-refunds/", "Cancelled bookings, no-shows and guests who will not pay the visitor levy"),
    ("visitor-levy-records-and-returns/", "Visitor levy records and returns: what to keep and when to send it"),
    ("registering-for-the-visitor-levy/", "Registering for the visitor levy: where, when and how, place by place"),
    ("visitor-levy-wording-for-hosts/", "Visitor levy wording for your listing, booking confirmation and receipt"),
    ("visitor-levy-penalties/", "Visitor levy penalties: what happens if you are late or get it wrong"),
    ("visitor-levy-campsites-caravans-glamping-hostels/", "Campsites, caravan parks, glamping and hostels: does the visitor levy apply?"),
    ("visitor-levy-explained-for-guests/", "The visitor levy on your bill: a page for guests"),
    ("visitor-levy-dates/", "Visitor levy dates: every start day and return date, in order"),
    ("visitor-levy-latest-changes/", "What has changed: visitor levy news for hosts, newest first"),
]


# "Tourist tax" is what most people type. Each place guide says once that it is the same thing, and answers it as a question.
_TT_SCOT = "Yes. Tourist tax is the everyday name. The law, the Visitor Levy (Scotland) Act 2024, and the council call it a visitor levy."
_TT_NOT_YET = "Tourist tax is the everyday name for a visitor levy. "
TOURIST_TAX = {
    "edinburgh-visitor-levy/": ("Many people call it the Edinburgh tourist tax.", "Is the Edinburgh visitor levy the same as the Edinburgh tourist tax?", _TT_SCOT),
    "glasgow-visitor-levy/": ("Many people call it the Glasgow tourist tax.", "Is the Glasgow visitor levy the same as the Glasgow tourist tax?", _TT_SCOT),
    "aberdeen-visitor-levy/": ("Many people call it the Aberdeen tourist tax.", "Is the Aberdeen visitor levy the same as the Aberdeen tourist tax?", _TT_SCOT),
    "stirling-visitor-levy/": ("Many people call it the Stirling tourist tax.", "Is the Stirling visitor levy the same as the Stirling tourist tax?", _TT_SCOT),
    "west-dunbartonshire-visitor-levy/": ("Many people call it a tourist tax.", "Is the West Dunbartonshire visitor levy a tourist tax?", _TT_SCOT),
    "cardiff-visitor-levy/": ("Many people call it the Cardiff tourist tax.", "Is the Cardiff visitor levy the same as the Cardiff tourist tax?", "Yes. Tourist tax is the everyday name. The Welsh Government and Cardiff Council call it a visitor levy."),
    "wales-visitor-levy-and-register/": ("Many people call the levy a tourist tax.", "Is the Welsh visitor levy the same as the Welsh tourist tax?", "Yes. Tourist tax is the everyday name. The Welsh Government calls it a visitor levy. On 1 December 2026 only Cardiff had chosen to charge one."),
    "highland-visitor-levy/": ("", "Is there a tourist tax in the Highlands?", _TT_NOT_YET + "There was none in Highland on 1 December 2026. The Highland Council is asking for views on a proposal until 10 December 2026, and its page says no decision has been made."),
    "falkirk-visitor-levy/": ("", "Is there a tourist tax in Falkirk?", _TT_NOT_YET + "There was none in Falkirk on 1 December 2026. Falkirk Council asked for views on a proposal until 25 November 2026, and its page says no final decision has been made."),
    "fife-visitor-levy/": ("", "Is there a tourist tax in Fife?", _TT_NOT_YET + "There was none in Fife on 1 December 2026. Fife Council has agreed to consult on a draft scheme, and its page says no decision has yet been made."),
    "visitor-levy-calculator/": ("Many people call the levy a tourist tax.", "Is this a tourist tax calculator?", "Yes. Tourist tax is the everyday name for a visitor levy. Pick the place and the calculator works out the levy on one stay, from the rate set for that place."),
    "visitor-levy-explained-for-guests/": ("Many people call it a tourist tax.", "Is the visitor levy a tourist tax?", "Yes. Tourist tax is the everyday name. In Scotland and Wales the law calls it a visitor levy. The £1 or £2 a night that some hotels in Manchester and Liverpool add is a different kind of charge."),
    "argyll-and-bute-visitor-levy/": ("", "Is there a tourist tax in Argyll and Bute?", _TT_NOT_YET + "There was none in Argyll and Bute on 1 December 2026. The council asked for views on a proposal until 5 October 2026, and its questions and answers say no decision has yet been taken."),
    "perth-and-kinross-visitor-levy/": ("", "Is there a tourist tax in Perth and Kinross?", _TT_NOT_YET + "There was none in Perth and Kinross on 1 December 2026. The council asked for views on a draft scheme until 11 November 2026, and its page says no decision has been made."),
    "dundee-visitor-levy/": ("", "Is there a tourist tax in Dundee?", _TT_NOT_YET + "There was none in Dundee on 1 December 2026. Dundee City Council asked for views on two options until 27 November 2026, and its page says no decision has been taken yet."),
}


def guide(path, title, desc, body, faq, keys, script=""):
    _tt = TOURIST_TAX.get(path)
    if _tt:
        if _tt[0]:
            _i = body.index('<p class="lead">'); _j = body.index('</p>', _i)
            body = body[:_j] + " " + _tt[0] + body[_j:]
        faq = list(faq) + [(_tt[1], _tt[2])]
    faq_html = "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(ans)}</p>" for q, ans in faq)
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in faq]}
    head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    note = ('<div class="note"><b>Important:</b> this is general information, not legal or tax advice. The council or government page is the '
            'one that counts. If a booking or a return is not clear cut, ask the council or an accountant before you rely on this page.</div>')
    more = ('<h2>More from Host Rules Check</h2>\n<ul>\n<li><a href="../">Does my place charge a visitor levy? The lookup</a></li>\n' + "\n".join(
        f'<li><a href="../{p}">{e(t)}</a></li>' for p, t in ALL_PAGES if p != path) + "\n</ul>")
    page(path, title, desc, body + "\n<h2 id=\"questions\">Common questions</h2>\n" + faq_html + "\n" + more + "\n" + note + "\n" + sources_html(keys),
         1, ("<script>\n" + script + "</script>") if script else "", head)


def facts_dl(rows):
    return '<dl class="facts">\n' + "\n".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in rows) + "\n</dl>"


def not_said(place, who="The council's pages"):
    out = f'<h2 id="not-said">What the pages we read do not say</h2>\n<p>{who} did not give these on {CHECKED}. We have not guessed them.</p>\n' + ul(place["official_pages_do_not_say"])
    if place.get("still_to_read"):
        out += '\n<p>Official documents we have not been through yet, which may answer some of these:</p>\n' + ul(place["still_to_read"])
    if place.get("where_the_pages_differ"):
        out += '\n<h2 id="differ">Where the official pages differ</h2>\n' + ul(place["where_the_pages_differ"])
    return out


SCOT_VAT_NOTE = "Ask HMRC or an accountant how VAT applies to you."

# ---------- Edinburgh ----------
ED = facts["edinburgh"]
EQ = ED["quotes"]
ED_C = "The City of Edinburgh Council's guide says"
ED_P = {
    "name": "Edinburgh", "live": True, "start": ED["start"], "from": ED["bookings_from"], "cap": ED["night_cap"],
    "capLine": "the council's guide says the levy is payable for at most 5 nights in a row for each booking.",
    "rateLine": "The levy is 5% of the price of the accommodation only, before VAT.",
    "ask": "If a booking is not clear cut, ask the City of Edinburgh Council.",
    "paidQ": "Was the booking paid for, in part or in full, before 1 October 2025?",
    "early": {
        "yes": ["", "No levy on this booking", ["The council's guide says a booking which has been paid for in part or in full before 1 October 2025 is exempt from the levy."]],
        "no": ["warn", "Ask the council about this one", ["The council's guide says the levy applies to stays booked on or after 1 October 2025, and that a booking paid for in part or in full before that day is exempt.", "It does not spell out a booking made before that day with nothing paid."]],
        "unsure": ["warn", "It depends on whether anything was paid before 1 October 2025", ["The council's guide says a booking paid for in part or in full before 1 October 2025 is exempt from the levy.", "Check your records for a deposit or payment taken before that day, then check again."]],
        "none": ["warn", "Ask the council about this one", []]}}
ed_rows = "\n".join(f'<tr><td>{e(r["stays"])}</td><td>{e(r["send_return"])}</td><td class="n">{e(r["pay_by"])}</td></tr>' for r in ED["return_timetable"])
ed_body = f"""<h1>Edinburgh visitor levy: what hosts must do</h1>
<p class="lead">Edinburgh's visitor levy has been running since {day(ED["start"])}. It is {ED["rate_percent"]}% of the price of the accommodation before VAT, for at most {ED["night_cap"]} nights in a row. This page sets out what the City of Edinburgh Council's own guide says a host must do.</p>
{facts_dl([("Rate", "5% of the accommodation price, before VAT"), ("Started", day(ED["start"])), ("Bookings that count", "Made on or after " + day(ED["bookings_from"])), ("Limit on nights", "5 nights in a row for each booking"), ("What you keep", "2% of the levy, towards your costs"), ("Returns", "Every 3 months, within 30 days")])}
{booking_tool(ED_P)}
<h2 id="charged-on">What the 5% is charged on</h2>
{says(ED_C, EQ["rate"])}
<p>It is not charged on:</p>
{ul(ED["left_out_of_the_sum"])}
{says("On extras, the guide says", EQ["extras"])}
<p>Small hosts are not left out. {ED_C}: "{e(EQ["small_hosts"])}"</p>
<p><b>Breakfast in the rate, a cleaning charge or commission?</b> See <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a>, with a sum for a bed and breakfast rate.</p>
<h2 id="which-bookings">Which bookings count</h2>
{says(ED_C, EQ["start_rule"])}
{says("It also says", EQ["paid_before"])}
{says("On long stays, it says", EQ["cap"])}
<p>Our page on <a href="../visitor-levy-long-stays-and-night-limits/">long stays and limits on nights</a> sets this beside the other places.</p>
<p><b>Take bookings through Airbnb, Booking.com or Vrbo?</b> None of them pays the council for you. Our page <a href="../airbnb-booking-com-vrbo-visitor-levy/">Airbnb, Booking.com and Vrbo: who pays the levy?</a> sets out what each company's own help page says.</p>
<h2 id="covered">Which places to stay are covered</h2>
{ul(ED["covered"])}
<h2 id="who-does-not-pay">Who does not pay, and how they get it back</h2>
<p>The council's exemptions page lists these people as not liable:</p>
{ul(ED["not_liable"])}
<p>{e(ED["people_who_get_it_back"])} As a host you still charge them the levy. {ED_C}: "{e(EQ["refund_route"])}"</p>
<p>{e(ED["charity_exemption"])}</p>
<h2 id="what-to-do">What you must do as a host</h2>
<ul>
<li><b>Sign up to the national service.</b> {ED_C}: "{e(EQ["platform"])}" Which sign-in to use is on our page about <a href="../registering-for-the-visitor-levy/">registering</a>.</li>
<li><b>Show the full price when the guest books.</b> "{e(EQ["price_shown"])}"</li>
<li><b>Decide whether to pass it on.</b> "{e(EQ["pass_on"])}"</li>
<li><b>Send a return every 3 months.</b> "{e(EQ["returns"])}" The time to send each one is the 30 days after the 3 months end.</li>
<li><b>Keep records.</b> The guide says to "{e(EQ["records"])}".</li>
<li><b>Keep your 2%.</b> "{e(EQ["keep_2_percent"])}"</li>
</ul>
<h2 id="dates">Return and payment dates</h2>
<p>These are the dates in the council's guide ({e(SOURCES["edin_guide"]["page_date"])}).</p>
<div class="tablewrap"><table>
<tr><th>Stays between</th><th>Send your return</th><th>Pay by</th></tr>
{ed_rows}
</table></div>
<h2 id="penalties">Penalties and appeals</h2>
<p>The council's {a("edin_scheme", "scheme")} says: "{e(EQ["penalties"])}" That page gives no amounts. It says appeals about the council's decisions on running or enforcing the scheme go through the council's Visitor Levy appeal process.</p>
<h3 id="penalty-amounts">The penalty amounts</h3>
<p>A two-page paper on the council's website, the {a("edin_penalty_framework", "Visitor Levy Penalty Framework")}, sets out amounts. The council's page describes it as "{e(EQ["pf_about"])}" The paper has no date on it. The tables below copy its wording and its spelling. "Ratable Value" is the value used for business rates, and "VL Return" is the levy on a return.</p>
<p><b>If you do not send a return.</b> The paper heads the first column "{e(EQ["pf_first"])}".</p>
<div class="tablewrap"><table>
<tr><th>Kind of property</th><th>First penalty</th><th>After six months</th><th>After 12 months</th></tr>
{"".join(f'<tr><td>{e(x["who"])}</td><td>{e(x["first"])}</td><td>{e(x["six_month"])}</td><td>{e(x["twelve_month"])}</td></tr>' for x in ED["penalty_framework"]["no_return"])}
</table></div>
<p>The paper also has a column for a three-month penalty. For both kinds of property it says only: "{e(EQ["pf_three"])}".</p>
<p><b>If you do not pay the levy.</b></p>
<div class="tablewrap"><table>
<tr><th>First penalty, 31 days after the return date</th><th>After five months</th><th>After 11 months</th></tr>
<tr><td>{e(ED["penalty_framework"]["no_payment"]["first"])}</td><td>{e(ED["penalty_framework"]["no_payment"]["five_month"])}</td><td>{e(ED["penalty_framework"]["no_payment"]["eleven_month"])}</td></tr>
</table></div>
<p><b>Other penalties and interest.</b></p>
<div class="tablewrap"><table>
<tr><th>What for</th><th>Amount in the paper</th></tr>
{"".join(f'<tr><td>{e(x["for"])}</td><td>{e(x["amount"])}</td></tr>' for x in ED["penalty_framework"]["other"])}
</table></div>
<p>The paper says the daily penalty is "{e(EQ["pf_daily_how"])}" Of the penalty for inaccurate information it says: "{e(EQ["pf_per_inaccuracy"])}" We have copied the interest line as it is written and have not tried to work out what "per day" means there.</p>
<p>Our own reading, not the council's: the surest way to stay clear of all of these is to send each return and pay it inside the dates in the table above, even when the return is nil.</p>
<p>Our page on <a href="../visitor-levy-penalties/">penalties, place by place</a> sets these beside what the other councils and Wales have published.</p>
<h3 id="appeals">Asking the council to look again</h3>
<p>The council's {a("edin_appeals", "appeals process page")} says a host can ask for a review of:</p>
{ul(ED["review_can_cover"])}
<ul>
<li><b>You have 30 days.</b> "{e(EQ["appeal_30"])}" It adds: "{e(EQ["appeal_extension"])}"</li>
<li><b>You can ask to hold off paying.</b> "{e(EQ["appeal_postpone"])}" The page says to ask within 30 days of sending the review request, and that the council decides case by case.</li>
<li><b>The council has 60 days to answer.</b> "{e(EQ["appeal_60"])}" {"; ".join(x.lower() for x in ED["review_outcomes"])}. "{e(EQ["appeal_officers"])}"</li>
<li><b>Then 30 days to settle up.</b> "{e(EQ["appeal_pay"])}"</li>
<li><b>If you still disagree.</b> "{e(EQ["appeal_tribunal"])}"</li>
</ul>
<p>The page gives the email address to send a review request to.</p>
{not_said(ED)}
<p>The council says its own guide "{e(EQ["not_legal_advice"])}"</p>"""
ed_faq = [
    ("What is the penalty for a late visitor levy return in Edinburgh?", "The council's Visitor Levy Penalty Framework, which it describes as a list of potential penalties, gives a first penalty 31 days after the return date: 10% of annual Council Tax for residential property, or 1% of rateable value for non-residential property. It gives larger amounts after six and 12 months."),
    ("What is the penalty for not paying the Edinburgh visitor levy?", "The council's Visitor Levy Penalty Framework gives 10% of the levy on the return 31 days after the return date, a further 10% after five months and a further 50% after 11 months, with interest on unpaid levy."),
    ("How do I appeal a visitor levy decision or penalty in Edinburgh?", "The council's appeals process page says a review request must be submitted within 30 days of the date of the action or decision to be reviewed. The council has 60 days to respond. A person who remains dissatisfied can then appeal to the First Tier Tribunal within 30 days of the council's review decision."),
    ("When did the Edinburgh visitor levy start?", f"It started on {day(ED['start'])}. The council's guide says it applies to overnight stays on or after that day that were booked on or after {day(ED['bookings_from'])}."),
    ("How much is the Edinburgh visitor levy?", "It is 5% of the price of the accommodation only, before VAT. Meals, drinks, laundry, entertainment, transport and separately charged parking are left out."),
    ("Is there a limit on the number of nights?", "Yes. The council's guide says the levy is payable for a maximum of 5 consecutive nights for each booking."),
    ("Do small hosts below the VAT threshold have to charge it?", "Yes. The council's guide says the levy applies to all overnight accommodation in the council's area, including hosts with a turnover below the VAT threshold."),
    ("How often do I send a return?", "Every 3 months, in arrears, through visitorlevy.scot. The council's guide gives 30 days after the end of each 3 months to send it."),
    ("Can I keep any of the levy?", "Yes. The council's guide says accommodation providers can keep 2% of the levy they are due to pay over, towards their costs."),
]
guide("edinburgh-visitor-levy/", "Edinburgh visitor levy for hosts: 5%, the 5-night limit and return dates",
      "Plain guide for Edinburgh hosts and short-term let owners: the 5% visitor levy, which bookings count, the 5-night limit, return dates and what to keep. Free booking checker.",
      ed_body, ed_faq, ED["sources"], booking_js(ED_P))

# ---------- Glasgow ----------
GL = facts["glasgow"]
GQ = GL["quotes"]
GL_C = "Glasgow City Council says"
GL_P = {
    "name": "Glasgow", "live": False, "start": GL["start"], "from": GL["bookings_from"], "cap": None, "capLine": "",
    "rateLine": "The levy is 5% of the overnight accommodation part of the price, before VAT, for every night of the stay.",
    "ask": "If a booking is not clear cut, ask Glasgow City Council's Visitor Levy Team.",
    "early": {"none": ["", "No levy on this booking, going by the council's wording", ["Glasgow City Council says advance bookings made on or after 1 April 2026 for 25 January 2027 onwards will be liable. This one was made before that day.", "The council's pages do not say more about earlier bookings."]]}}
gl_body = f"""<h1>Glasgow visitor levy: what hosts must do before {day(GL["start"])}</h1>
<p class="lead">Glasgow's visitor levy starts on {day(GL["start"])}. It is {GL["rate_percent"]}% of the price of the accommodation before VAT, for every night of the stay. Bookings made since {day(GL["bookings_from"])} for stays after the start day already count.</p>
{facts_dl([("Rate", "5% of the accommodation price, before VAT"), ("Starts", day(GL["start"])), ("Bookings that count", "Made on or after " + day(GL["bookings_from"])), ("Limit on nights", "None: every night of the stay"), ("What you keep", "1.5% of the levy, towards your costs"), ("Returns", "Every quarter. The first is due in April 2027"), ("Records", "Keep for 5 years")])}
{booking_tool(GL_P)}
<h2 id="when">When it starts and which bookings count</h2>
{says(GL_C, GQ["start_rule"])}
<p>So a guest who booked in, say, November 2026 for a stay in February 2027 is already inside the levy. If you take bookings for after {day(GL["start"])}, your prices should already allow for it.</p>
{says("The council's User Guide adds", GQ["ug_before_april"])}
{says("The council approved it in 2025", GQ["approved"])}
<h2 id="charged-on">What the 5% is charged on</h2>
{says(GL_C, GQ["rate"])}
{says("There is no limit on nights", GQ["no_cap"])}
<p>The council's {a("glasgow_user_guide", "User Guide for Accommodation Providers")} (a PDF dated October 2025) says: "{e(GQ["ug_calc"])}" It gives these as examples of what is not included:</p>
{ul(GL["not_in_the_sum"])}
<p>The User Guide's own example, for a hotel registered for VAT and a stay of one night:</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>Item</th><th>Before VAT</th><th>VAT (20%)</th><th>Total</th></tr></thead>
<tbody>
{"".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in GL["council_example"]["rows"])}
<tr><td><b>Total paid by the guest</b></td><td></td><td></td><td><b>{e(GL["council_example"]["total_paid_by_guest"])}</b></td></tr>
<tr><td>Sent to Glasgow City Council</td><td></td><td></td><td>{e(GL["council_example"]["to_the_council"])}</td></tr>
<tr><td>Sent to HMRC as VAT</td><td></td><td></td><td>{e(GL["council_example"]["to_hmrc_vat"])}</td></tr>
</tbody></table></div>
<p>So in the council's example the levy is worked out on the £100 for the room only, and VAT is then added to the levy. {SCOT_VAT_NOTE} Our <a href="../visitor-levy-calculator/">levy calculator</a> does the first sum for your own prices.</p>
<p><b>Breakfast in the rate, a cleaning charge or commission?</b> See <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a>, with a sum for a bed and breakfast rate.</p>
<h2 id="covered">Which places to stay are covered</h2>
{says(GL_C, GQ["start"])}
{says("On student halls", GQ["university"])}
{says("Guests from the UK pay too", GQ["residents_too"])}
{says("Small hosts are covered too. The User Guide says", GQ["ug_small"])}
<h2 id="who-does-not-pay">Who does not pay, and how they get it back</h2>
<p>The council says these people are not liable, because they are not visitors:</p>
{ul(GL["not_liable"])}
<p>People who get one of these benefits are exempt too:</p>
{ul(GL["benefits_that_get_it_back"])}
<p>As a host you still charge them the levy, and they claim it back. {GL_C}: "{e(GQ["refund_route"])}" "{e(GQ["refund_time"])}"</p>
{says("You do not have to judge who is exempt. The User Guide says", GQ["ug_no_decision"])}
<h2 id="cancellations">Cancellations, refunds and a guest who will not pay</h2>
<p>These three points are from the council's {a("glasgow_user_guide", "User Guide for Accommodation Providers")}.</p>
<ul>
<li><b>A booking is cancelled.</b> "{e(GQ["ug_cancel"])}" "{e(GQ["ug_cancel_unpaid"])}"</li>
<li><b>The guest stayed, and you refund them.</b> "{e(GQ["ug_refund_stay"])}"</li>
<li><b>A guest refuses to pay the levy.</b> The User Guide says this may happen where someone tries to buy a stay at the door and not in advance. "{e(GQ["ug_refusal"])}"</li>
</ul>
<h2 id="returns">Returns and paying the council</h2>
{says("The User Guide says", GQ["ug_quarterly"])}
<p>It gives the timetable for the first quarter as "an indication of how the payment schedule will be managed":</p>
{facts_dl([("Stays covered", GL["first_quarter"]["stays"]), ("Send your figures", GL["first_quarter"]["send_figures"]), ("Pay the council", GL["first_quarter"]["pay"])])}
{says("It also says", GQ["ug_timetable"])}
{says("On the 1.5% you keep", GQ["ug_keep_example"])}
{says("On the cost of the online service", GQ["ug_no_cost"])}
<h2 id="records">Records, inspections and penalties</h2>
{says("The User Guide says", GQ["ug_records"])}
<p>It lists the records to keep:</p>
{ul(GL["records_to_keep"])}
{says("On penalties", GQ["ug_penalties"])}
<p>Our page on <a href="../visitor-levy-penalties/">penalties, place by place</a> sets this beside what the other councils have published.</p>
{says("On inspections", GQ["ug_inspections"])}
<p>The User Guide is dated October 2025, which is older than the council's web pages. It says of itself that "{e(GQ["ug_may_change"])}" Where it and the council's web pages differ, go by the web pages and ask the council.</p>
<h2 id="what-to-do">What you must do as a host</h2>
<ul>
<li><b>Look for your registration code.</b> "{e(GQ["codes"])}" "{e(GQ["register"])}"</li>
<li><b>Register on visitorlevy.scot.</b> "{e(GQ["account"])}" The council says to check the details it holds about your accommodation before the scheme goes live. Which of the two sign-ins fits you is on our page about <a href="../registering-for-the-visitor-levy/">registering</a>.</li>
<li><b>No code?</b> The council says to check your junk or spam folder first, then contact its Visitor Levy Team. The contact details are on its {a("glasgow_providers", "page for accommodation providers")}.</li>
<li><b>Tell guests about the levy when they book.</b> "{e(GQ["ug_advise"])}" Our page on <a href="../showing-the-visitor-levy-in-your-prices/">showing the levy in your prices</a> has more, and <a href="../airbnb-booking-com-vrbo-visitor-levy/">Airbnb, Booking.com and Vrbo</a> sets out what Booking.com's own page for Glasgow says.</li>
<li><b>Send your first return in April 2027.</b> "{e(GQ["first_return"])}" See <a href="#returns">returns and paying the council</a>.</li>
<li><b>Keep your records for 5 years.</b> See <a href="#records">records, inspections and penalties</a>.</li>
<li><b>Keep your 1.5%.</b> "{e(GQ["keep"])}"</li>
</ul>
{not_said(GL)}"""
gl_faq = [
    ("When does the Glasgow visitor levy start?", f"On {day(GL['start'])}. Glasgow City Council says advance bookings made on or after {day(GL['bookings_from'])} for {day(GL['start'])} onwards will be liable for the levy."),
    ("How much is the Glasgow visitor levy?", "The council says it will be charged at 5% of the overnight accommodation portion of the transaction, net of VAT."),
    ("Is there a limit on the number of nights in Glasgow?", "No. The council says the levy will apply for the entire duration of the stay."),
    ("How do I register as a host in Glasgow?", "The council says registration codes are being emailed to accommodation providers from October 2026, with instructions for registering on the visitorlevy.scot portal. If you have not had one, check your junk folder, then contact the council's Visitor Levy Team."),
    ("Can I keep any of the levy?", "Yes. The council says accommodation providers will keep 1.5% of the money raised to contribute to costs."),
    ("When is the first return due?", "The council says accommodation providers will complete their first return in April 2027. Its User Guide gives 1 to 30 April 2027 for sending the figures for stays from 25 January to 31 March 2027, and 1 to 14 May 2027 for paying."),
    ("How often are Glasgow visitor levy returns due?", "Every quarter. The council's User Guide says accommodation providers will be required to submit visitor levy returns every quarter, reporting the total revenue received from accommodation charges for each month in the period."),
    ("How long must I keep visitor levy records in Glasgow?", "The council's User Guide says accommodation providers should retain records for 5 years from the date on which the submission is made."),
    ("What happens to the levy if a booking is cancelled in Glasgow?", "The council's User Guide says that where a cancellation happens on a booking that is pre-paid in advance, the accommodation provider should refund the levy to the guest and not remit it to the council. If the guest had not paid the levy before the cancellation, no refund is required."),
]
guide("glasgow-visitor-levy/", "Glasgow visitor levy for hosts: 5% from 25 January 2027, and bookings that already count",
      "Plain guide for Glasgow hosts and short-term let owners: the 5% visitor levy from 25 January 2027, why bookings made since 1 April 2026 count, registering and the first return. Free booking checker.",
      gl_body, gl_faq, GL["sources"], booking_js(GL_P))

# ---------- Aberdeen ----------
AB = facts["aberdeen"]
AQ = AB["quotes"]
AB_C = "Aberdeen City Council says"
AB_P = {
    "name": "Aberdeen", "live": False, "start": AB["start"], "from": AB["bookings_from"], "cap": None, "capLine": "",
    "rateLine": "The levy is 7% of the accommodation cost before VAT, for every night the accommodation is occupied.",
    "ask": "If a booking is not clear cut, ask Aberdeen City Council.",
    "paidQ": "Did you, or your agent, receive any payment for it before 1 October 2026? A deposit counts.",
    "early": {
        "yes": ["", "No levy on this booking, unless it has been changed", ["Aberdeen City Council says the levy does not apply where the booking contract was agreed and the accommodation provider or its agent received a payment of any amount, including a deposit, before 1 October 2026.", "If the dates, the number of rooms or the price were changed on or after 1 October 2026, the council says the date of the change is used instead, and the levy applies."]],
        "no": ["warn", "Yes, the levy applies to this booking", ["Aberdeen City Council says bookings agreed before 1 October 2026 without any payment received before that date are not protected.", "The levy is 7% of the accommodation cost before VAT, for every night the accommodation is occupied."]],
        "unsure": ["warn", "It depends on whether any payment was received before 1 October 2026", ["If a payment of any amount, including a deposit, was received before 1 October 2026, the council says the levy does not apply.", "If nothing was received before that day, the council says the booking is not protected and the levy applies."]],
        "none": ["warn", "Ask the council about this one", []]}}
ab_examples = "\n".join(f'<tr><td>{e(r["what"])}</td><td>{e(r["booked"])}</td><td>{e(r["paid"])}</td><td>{e(r["first_night"])}</td><td class="n" style="white-space:normal">{e(r["levy"])}</td></tr>' for r in AB["council_examples"])
ab_body = f"""<h1>Aberdeen visitor levy: what hosts must do before {day(AB["start"])}</h1>
<p class="lead">Aberdeen's visitor levy starts on {day(AB["start"])}. At {AB["rate_percent"]}% of the accommodation cost before VAT it is the highest of the five rates on VisitScotland's list of approved schemes, and it is charged for every night. Bookings taken since {day(AB["bookings_from"])} for stays after the start day already count.</p>
{facts_dl([("Rate", "7% of the accommodation cost, before VAT"), ("Starts", day(AB["start"])), ("Bookings that count", "Made on or after " + day(AB["bookings_from"]) + ", and earlier ones with nothing paid before then"), ("Limit on nights", "None: every night"), ("Returns", "Every 3 months, within 30 days"), ("First return", "July 2027"), ("Host keeps", f'{AB["host_keeps_percent"]:g}% of the levy, the national service says'), ("Keep records", "5 years from the day the return is made")])}
{booking_tool(AB_P)}
<h2 id="summary">The levy in the council's words</h2>
{says(AB_C, AQ["summary"])}
{says("On nights", AQ["every_night"])}
{says("The council approved it in 2025", AQ["approved"])}
<p>The council has also put out two papers, both read for this page on {CHECKED}: a {a("aberdeen_guide", "Guide to the Aberdeen Visitor Levy")} (a 12-page PDF with no date on its pages; its file name says October 2026) and a set of {a("aberdeen_faq", "questions and answers")} (a PDF last updated 14 September 2026). The guide is written mainly for companies that book business travel. It says of itself: "{e(AQ["g_pack"])}" The council says it will update its web page before 1 April 2027, so check that page too before you rely on either paper.</p>
<h2 id="charged-on">What the 7% is charged on</h2>
<p>The guide says: "{e(AQ["g_calc"])}" The questions and answers explain the part that counts: "{e(AQ["faq_portion"])}"</p>
<p>On long stays they say: "{e(AQ["faq_long"])}" Our page on <a href="../visitor-levy-long-stays-and-night-limits/">long stays and limits on nights</a> sets this beside the other places.</p>
<p>The guide's own worked example:</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>Item</th><th>Before VAT</th><th>VAT (20%)</th><th>Total</th></tr></thead>
<tbody>
{"".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in AB["council_example"]["rows"])}
<tr><td><b>Total paid by the visitor</b></td><td></td><td></td><td><b>{e(AB["council_example"]["total_paid_by_guest"])}</b></td></tr>
<tr><td>Visitor levy due to Aberdeen City Council</td><td></td><td></td><td>{e(AB["council_example"]["to_the_council"])}</td></tr>
<tr><td>VAT due to HMRC</td><td></td><td></td><td>{e(AB["council_example"]["to_hmrc_vat"])}</td></tr>
</tbody></table></div>
<p>So in the council's example the levy is worked out on the £100 for the room only, and VAT is then added to the levy. The questions and answers give the same sum without the breakfast: a room at {e(AB["faq_example"]["room_before_vat"])} before VAT, levy {e(AB["faq_example"]["levy"])}, VAT on {e(AB["faq_example"]["vat_applies_to"])} of {e(AB["faq_example"]["vat"])}, total paid {e(AB["faq_example"]["total_paid"])}, and {e(AB["faq_example"]["levy_sent"])} sent to the council. Our <a href="../visitor-levy-calculator/">levy calculator</a> does the first sum for your own prices.</p>
<h3 id="vat">VAT</h3>
<p>The questions and answers say: "{e(AQ["faq_vat"])}" And on the bill: "{e(AQ["faq_vat_line"])}" They also say of their own VAT answers: "{e(AQ["faq_not_tax_advice"])}"</p>
<p><b>Breakfast in the rate, a cleaning charge or commission?</b> See <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a>, with a sum for a bed and breakfast rate.</p>
<h2 id="which-bookings">Which bookings count</h2>
{says(AB_C, AQ["bookings_rule"])}
<p>Older bookings are protected only if money changed hands in time:</p>
{says("The council says", AQ["paid_before"])}
{says("And", AQ["not_protected"])}
<p>So for each booking made before {day(AB["bookings_from"])} for a stay from {day(AB["start"])}, check whether a deposit or any other payment was received before {day(AB["bookings_from"])}.</p>
<h2 id="changes">If a booking changes</h2>
{says(AB_C, AQ["changes"])}
{says("It adds", AQ["material"])}
<p>These are the council's own examples:</p>
<div class="tablewrap"><table>
<tr><th>Booking</th><th>Booked</th><th>Paid</th><th>First night</th><th>Does the levy apply?</th></tr>
{ab_examples}
</table></div>
<p><b>If you hold blocks of rooms for a company or a tour operator.</b> The questions and answers set out what proof the council expects before a block agreed before {day(AB["bookings_from"])} is left out of the levy: fixed dates, a fixed number of rooms, a fixed price for each night, and a payment made before that day that is tied to those rooms and cannot be refunded. They say: "{e(AQ["faq_holds"])}" Read questions 13 and 13A in the {a("aberdeen_faq", "questions and answers")} before you treat a block as outside the levy.</p>
<h2 id="covered">Which places to stay are covered</h2>
{ul(AB["covered"])}
{says("Small hosts are not left out", AQ["vat"])}
<h2 id="booking-sites">Booking sites and agents</h2>
<p>The host stays responsible whoever takes the booking. The questions and answers say the accommodation provider is the liable person in law: "{e(AQ["faq_responsible"])}"</p>
<p><b>Commission.</b> The guide says: "{e(AQ["g_commission"])}" The questions and answers put it this way: "{e(AQ["faq_agent"])}"</p>
<p><b>If you sell rooms to a company that sells them on.</b> "{e(AQ["faq_resale"])}"</p>
<p><b>Can a booking site send the levy in for you?</b> "{e(AQ["faq_third_party"])}" They add that this does not take away the host's own legal responsibility.</p>
<p>Booking.com has its own page for Aberdeen. What it says, and where its figure can differ from yours, is on <a href="../airbnb-booking-com-vrbo-visitor-levy/">Airbnb, Booking.com and Vrbo: who pays the levy?</a></p>
<h2 id="cancellations">Cancellations, no-shows and refunds</h2>
<p>The questions and answers say: "{e(AQ["faq_payable"])}"</p>
<ul>
<li><b>The booking is cancelled, or the guest does not turn up.</b> "{e(AQ["faq_cancel"])}"</li>
<li><b>The guest stayed and you refund them later.</b> "{e(AQ["faq_refund_later"])}"</li>
</ul>
<h2 id="what-to-do">What you must do as a host</h2>
<ul>
<li><b>Show the full price when the guest books.</b> "{e(AQ["price_shown"])}" The questions and answers add: "{e(AQ["faq_shown"])}"</li>
<li><b>Make the bill clear.</b> "{e(AQ["faq_invoice"])}"</li>
<li><b>Send your first return and payment in July 2027.</b> "{e(AQ["first_return"])}"</li>
<li><b>Then every 3 months.</b> "{e(AQ["returns"])}"</li>
<li><b>Send a return even with no stays.</b> "{e(AQ["nil_return"])}"</li>
<li><b>Send it within 30 days.</b> "{e(AQ["window"])}"</li>
<li><b>Keep proof of booking and payment dates.</b> "{e(AQ["evidence"])}"</li>
<li><b>Keep your records for 5 years.</b> "{e(AQ["faq_records"])}"</li>
<li><b>Keep {AB["host_keeps_percent"]:g}% of the levy towards your costs.</b> The council's own pages that we read give no figure. The national service hosts send returns through, visitorlevy.scot, says of Aberdeen on its page of {a("visitorlevy_scot_schemes", "levy schemes")}: "{e(AQ["portal_keep"])}"</li>
<li><b>Do not judge exemptions yourself.</b> The guide's notes for hosts say: "{e(AQ["g_toolkit"])}"</li>
</ul>
<p><b>If you get it wrong.</b> The questions and answers say: "{e(AQ["faq_wrong"])}" They give no penalty amounts. Our page on <a href="../visitor-levy-penalties/">penalties, place by place</a> shows what other councils have published.</p>
<p>The guide lists things the council plans to offer hosts: {", ".join(AB["materials_for_hosts"][:-1])} and {AB["materials_for_hosts"][-1]}. It says how to order them will be given separately.</p>
<p>More is coming from the council. It says: "{e(AQ["more_to_come"])}" The questions and answers end: "{e(AQ["faq_more"])}"</p>
<h2 id="who-does-not-pay">Who does not pay</h2>
<p>In Aberdeen a guest who is exempt normally pays the levy and claims it back from the council. The host does not normally take it off the bill. The council's {a("aberdeen_guide", "Guide to the Aberdeen Visitor Levy")} says, in wording written for visitors: "{e(AQ["g_disability"])}"</p>
<p>For a guest who asks you about it, the guide suggests: "{e(AQ["g_advise"])}"</p>
<p>It also says not all stays are treated the same: "{e(AQ["g_complimentary"])}"</p>
<p>The guide does not list which benefits count. The council says its information for visitors explains who is exempt and how to claim a refund. We could not find that page linked from the council's {a("aberdeen_main", "visitor levy page")} on {CHECKED}, so the list is not given here. The council gives an email address for questions about exemptions on that page.</p>
{not_said(AB)}"""
ab_faq = [
    ("When does the Aberdeen visitor levy start?", f"On {day(AB['start'])}. Aberdeen City Council says bookings made on or after {day(AB['bookings_from'])} for stays from {day(AB['start'])} will be subject to the levy, unless an exemption applies."),
    ("How much is the Aberdeen visitor levy?", "The council says it is 7% of the accommodation cost before VAT, charged for every night the accommodation is occupied, at the same rate throughout the year."),
    ("I took a booking before 1 October 2026. Does the levy apply?", "It depends on payment. The council says the levy does not apply where the booking was agreed and a payment of any amount, including a deposit, was received before 1 October 2026. Bookings agreed before then with no payment received before that date are not protected."),
    ("What if a guest changes a booking made before 1 October 2026?", "The council says that if a booking is re-booked or materially amended on or after 1 October 2026, the date of the amendment or new contract is used instead of the original booking date. A material amendment means a change to the dates of stay, number of rooms or price."),
    ("How often do I send a return in Aberdeen?", "The council says the first return and payment are due in July 2027, covering stays in April, May and June 2027, and after that every three months, in July, October, January and April."),
    ("Do I send a return if I had no guests?", "Yes. The council says that if you have had no stays you must still submit a return showing no stays, known as a nil return."),
    ("Does the levy apply if I am not registered for VAT?", "Yes. The council says the levy applies whether or not the accommodation provider is registered for VAT."),
    ("Is the Aberdeen levy worked out before or after a booking site's commission?", "Before. The council's guide says that where an intermediary acts as an agent, the levy is calculated on the eligible accommodation price before VAT, including any commission that forms part of that price, and not only on the net amount the accommodation provider receives after commission."),
    ("What happens to the levy if a guest cancels a booking in Aberdeen?", "The council's questions and answers of 14 September 2026 say that if a booking is cancelled and the visitor does not stay, the levy must not be remitted and any levy collected should be refunded. If no levy was collected before the cancellation, nothing is due."),
    ("How long must I keep visitor levy records in Aberdeen?", "The council's questions and answers say records supporting visitor levy returns must be kept for five years from the date the return is made, unless a different period is specified by the local authority."),
    ("Can a guest with a disability benefit have the Aberdeen levy taken off the bill?", "Not normally. The council's guide says a visitor who receives a qualifying disability-related benefit may be exempt, but the levy normally cannot be deducted at booking and is reclaimed from Aberdeen City Council after the stay. The guide does not list which benefits count."),
]
guide("aberdeen-visitor-levy/", "Aberdeen visitor levy for hosts: 7% from 1 April 2027, and the deposit rule",
      "Plain guide for Aberdeen hosts and short-term let owners: the 7% visitor levy from 1 April 2027, the rule on bookings and deposits taken before 1 October 2026, and return dates. Free booking checker.",
      ab_body, ab_faq, AB["sources"], booking_js(AB_P))

# ---------- Stirling ----------
ST = facts["stirling"]
SQ = ST["quotes"]
ST_C = "Stirling Council says"
ST_P = {
    "name": "Stirling", "live": False, "start": ST["start"], "from": ST["bookings_from"], "cap": None, "capLine": "",
    "rateLine": "The levy is 3%, charged before VAT, and you collect it for every night. Stirling Council says providers cannot apply exemptions when the guest books or pays: a guest who is exempt, or who has paid for 7 nights of a longer booking, claims a refund from the council.",
    "ask": "If a booking is not clear cut, ask Stirling Council.",
    "paidQ": "Was any payment for it, in part or in full, made before 1 January 2027?",
    "early": {
        "yes": ["", "No levy on this booking, going by the council's paper for hosts", ["Stirling Council's Information for Accommodation Providers (V2, July 2026) says bookings paid for in part or in full before 1 January 2027, for stays on or after 14 June 2027, are exempt from the levy.", "It says the booking must give specific dates, a precise number of rooms and a stated room price per night, and the payment must be a tangible amount, directly attributable to the accommodation and non-refundable. Keep the proof: the council says it may ask for it."]],
        "no": ["warn", "Ask the council about this one", ["The council's web page says the levy applies to bookings made on or after 1 January 2027. This one was made before that day.", "But its Information for Accommodation Providers (V2, July 2026) says bookings made before 1 January 2027 are not liable provided payment in full or part has been made. Nothing was paid on this one before that day, so the two do not give the same answer."]],
        "unsure": ["warn", "It depends on whether a payment was made before 1 January 2027", ["The council's Information for Accommodation Providers (V2, July 2026) says bookings made before 1 January 2027 are not liable provided payment in full or part has been made, and that the payment must be non-refundable.", "If nothing was paid before that day, ask the council."]],
        "none": ["warn", "Ask the council about this one", []]}}
st_body = f"""<h1>Stirling visitor levy: what hosts must do before {day(ST["start"])}</h1>
<p class="lead">Stirling's visitor levy starts on {day(ST["start"])}. At {ST["rate_percent"]}% before VAT it is the lowest of the five rates on VisitScotland's list of approved schemes. You collect it for every night, and a guest on a long booking can claim it back from the council after {ST["refund_after_paid_nights"]} paid nights. Bookings made from {day(ST["bookings_from"])} count.</p>
{facts_dl([("Rate", "3%, charged before VAT"), ("Starts", day(ST["start"])), ("Bookings that count", "Made on or after " + day(ST["bookings_from"]) + ". For earlier ones, see below"), ("Long stays", "Guests can claim back after 7 paid nights"), ("What you keep", "3% of the levy, towards your costs"), ("Sign up", "From January 2027, on visitorlevy.scot"), ("Returns", "Every quarter, the first in July 2027"), ("Records", "Keep for 5 years")])}
{booking_tool(ST_P)}
<h2 id="when">When it starts and which bookings count</h2>
{says(ST_C, SQ["start_rule"])}
<p>The council has also put out two papers, both read for this page on {CHECKED}: its {a("stirling_providers_pdf", "Information for Accommodation Providers")} (a 10-page PDF marked V2 July 2026) and the {a("stirling_scheme_pdf", "final scheme")} as amended on 11 December 2025 (a 4-page PDF). The first says of itself: "{e(SQ["ip_not_advice"])}"</p>
<p>We also read the council's two-page {a("stirling_leaflet", "Business Levy Leaflet")}, its {a("stirling_timeline", "timeline picture")} and its {a("stirling_visitors", "Information for Visitors")} page on the same day. The leaflet sums the job up in <a href="#four-steps">four steps</a>.</p>
<h3 id="early-bookings">Bookings taken before {day(ST["bookings_from"])}</h3>
<p>The Information for Accommodation Providers says: "{e(SQ["ip_early"])}"</p>
<p>Under "Advance Bookings and reservations" it says: "{e(SQ["ip_advance"])}" It says the booking or contract must specify:</p>
{ul(ST["advance_booking_must_specify"])}
<p>And that the payment or deposit must be:</p>
{ul(ST["advance_payment_must_be"])}
<p>The council's Information for Visitors page puts it a third way: "{e(SQ["vis_early"])}" It does not say the deposit must be one the guest cannot have back. The paper for hosts does, and it is the fuller of the two.</p>
<div class="note"><b>Not clear cut:</b> an early booking with nothing paid before {day(ST["bookings_from"])}, or with only a deposit the guest can have back. The council's web page and its paper for hosts do not give the same answer (see <a href="#differ">where the official pages differ</a>). Ask the council.</div>
<h2 id="charged-on">What the 3% is charged on</h2>
{says(ST_C, SQ["rate"])}
<p>The Information for Accommodation Providers adds: "{e(SQ["ip_vat"])}"</p>
<p>{e(ST["council_example"])}</p>
<p>The council says the levy applies to the accommodation only, and not to:</p>
{ul(ST["left_out_of_the_sum"])}
<p><b>Breakfast in the rate, a cleaning charge or commission?</b> See <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a>, with a sum for a bed and breakfast rate.</p>
<h2 id="covered">Which places to stay are covered</h2>
<p>The council says the levy cannot vary by type of accommodation, so it applies to all kinds, including:</p>
{ul(ST["covered"])}
{says(ST_C, SQ["whole_area"])}
<p>Small hosts are covered. The Information for Accommodation Providers says: "{e(SQ["ip_small"])}"</p>
<p><b>Caravan sites.</b> The final scheme says: "{e(SQ["sc_pitches"])}" Our page for <a href="../visitor-levy-campsites-caravans-glamping-hostels/">campsites, caravan parks, glamping and hostels</a> sets this beside the other schemes.</p>
<p><b>If you do not charge for the stay.</b> The final scheme says: "{e(SQ["sc_no_charge"])}"</p>
<h2 id="who-does-not-pay">Who does not pay, and how they get it back</h2>
<p><b>You do not decide who is exempt.</b> {ST_C}: "{e(SQ["no_host_exemptions"])}" It adds: "{e(SQ["host_pays_if_not_charged"])}"</p>
<p>The council's exemptions page says the levy is not charged at all for:</p>
{ul(ST["not_charged_at_all"])}
<p>These guests pay the levy to you first, then apply online to the council for a refund:</p>
{ul(ST["pay_then_refund"])}
<p>The Business Levy Leaflet says: "{e(SQ["lf_all_pay"])}" And: "{e(SQ["lf_exempt"])}" It asks hosts to point guests who may be eligible to the council's website. The Information for Visitors page tells guests when they can claim: "{e(SQ["vis_refund_when"])}"</p>
<h3>Long stays</h3>
<p>The council's exemptions page says a guest can apply for a refund after 7 paid nights if:</p>
{ul(ST["long_stay_conditions"])}
<p>It gives the example of a worker who books Monday to Thursday each week for 6 weeks in one booking. It says separate bookings, stays across more than one property and large gaps between stays do not count.</p>
<p>{e(ST["refund_appeal"])}</p>
<p>Our page on <a href="../visitor-levy-long-stays-and-night-limits/">long stays and limits on nights</a> sets Stirling's rule beside the other places.</p>
<h3>What the guest sends the council</h3>
<p>The final scheme lists the evidence a guest must send with a claim:</p>
{ul(ST["refund_evidence"])}
<p>It says: "{e(SQ["sc_refund_time"])}" The Information for Accommodation Providers adds: "{e(SQ["ip_carer"])}"</p>
<p>The final scheme gives one case that works differently: "{e(SQ["sc_council_paid"])}"</p>
<p>On why hosts are kept out of it, the council says: "{e(SQ["ip_policy"])}"</p>
<p>{e(ST["charity_exemption"])}</p>
<h2 id="what-to-do">What you must do as a host</h2>
<ul>
<li><b>Put the levy in the advertised price.</b> "{e(SQ["price_shown"])}"</li>
<li><b>Collect it when the guest books or pays, for every night.</b> "{e(SQ["collect"])}" On the timing, the Information for Accommodation Providers says: "{e(SQ["ip_when"])}" It lists these choices: {"; ".join(x.lower() for x in ST["when_to_charge_options"])}. Whichever you choose: "{e(SQ["ip_price"])}"</li>
<li><b>Keep your 3%.</b> "{e(SQ["keep"])}" The council's example: "{e(SQ["keep_example"])}" It says the national service works this out for you.</li>
<li><b>Report and pay through the national service, every quarter.</b> The council says hosts will use the national platform built by the Improvement Service to report the levy and pay it over, and that the platform works out the amount due. The dates are <a href="#returns">below</a>.</li>
<li><b>Keep records for 5 years.</b> "{e(SQ["records"])}" The council lists details of the chargeable transactions, and records of payments and receipts for them.</li>
</ul>
<h3 id="four-steps">The council's leaflet: four steps</h3>
<p>The council's Business Levy Leaflet sets the job out as four steps:</p>
<ol>
<li><b>Register.</b> "{e(SQ["lf_register"])}"</li>
<li><b>Collect.</b> "{e(SQ["lf_collect"])}"</li>
<li><b>Record.</b> "{e(SQ["lf_record"])}"</li>
<li><b>Submit returns and pay.</b> "{e(SQ["lf_return"])}"</li>
</ol>
<p><b>The leaflet's example.</b> The accommodation costs £1,400. The levy at 3% is £42, so the visitor pays £1,442. The host sends £40.74 to the council and keeps £1.26, which is 3% of the levy, for administration costs.</p>
<p>The leaflet also lists the help the council says is available to hosts, which includes guidance notes, training sessions and webinars, help with the registration portal and one-to-one support.</p>
<h3 id="guests-told">What the council tells your guests</h3>
<p>Your guests may have read the council's Information for Visitors page before they book. It tells them:</p>
<ul>
<li>"{e(SQ["vis_price"])}"</li>
<li>"{e(SQ["vis_receipt"])}"</li>
<li>"{e(SQ["vis_refund"])}"</li>
<li>"{e(SQ["vis_cancel"])}"</li>
</ul>
<p>So a guest in Stirling will expect the levy to be in the price they first see, and will usually expect to see it as a line of its own on the receipt.</p>
<h2 id="returns">Returns and payment</h2>
<p>The Information for Accommodation Providers says: "{e(SQ["ip_returns"])}". And: "{e(SQ["ip_free"])}"</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>For stays between</th><th>Send the return</th></tr></thead>
<tbody>
{"".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in ST["submission_periods"]["rows"])}
</tbody></table></div>
<p>"{e(SQ["ip_first"])}"</p>
<p><b>Paying.</b> "{e(SQ["ip_pay"])}" The final scheme puts it more tightly: "{e(SQ["sc_returns"])}" So plan to pay when you send the return.</p>
<p><b>Signing up.</b> The Business Levy Leaflet says: "{e(SQ["lf_register"])}" The Information for Accommodation Providers says: "{e(SQ["ip_signup"])}" The council's timeline picture is older than the leaflet and, read by eye, places "{e(SQ["tl_register"])}" at about February 2027 (see <a href="#differ">where the official pages differ</a>). No page we read gave the day. Our page about <a href="../registering-for-the-visitor-levy/">registering</a> has which sign-in to use and what happens next.</p>
<h2 id="booking-sites">Booking sites, and selling direct</h2>
<p>The Information for Accommodation Providers says: "{e(SQ["ip_ota"])}"</p>
<p>And: "{e(SQ["ip_direct"])}"</p>
<h2 id="cancellations">Cancellations, no-shows and a guest who will not pay</h2>
<p>"{e(SQ["ip_due"])}"</p>
<ul>
<li><b>A cancelled booking or a no-show.</b> "{e(SQ["ip_cancel"])}"</li>
<li><b>A guest who refuses to pay the levy.</b> "{e(SQ["ip_refusal"])}"</li>
</ul>
<h2 id="records">Records</h2>
<p>The Information for Accommodation Providers says: "{e(SQ["ip_records"])}" It gives the period as "{e(SQ["ip_records_from"])}", and lists:</p>
{ul(ST["records_to_keep"])}
<p>The council's Business Levy Leaflet gives the period a little differently: "{e(SQ["lf_record"])}"</p>
<p>If a booking site or agent collects the levy and sends returns for you: "{e(SQ["ip_third_party"])}"</p>
<h2 id="penalties">Penalties</h2>
{says(ST_C, SQ["penalties"])}
<p>The Information for Accommodation Providers says: "{e(SQ["ip_penalties"])}"</p>
<p>Our page on <a href="../visitor-levy-penalties/">penalties, place by place</a> shows what other councils have published so far.</p>
<h2 id="changes">If the scheme changes</h2>
<p>The final scheme says the council will review the scheme every three years, and: "{e(SQ["sc_review"])}" It counts a bigger area, a higher rate or the removal of an exemption as significant.</p>
{not_said(ST, "The council's pages, its two papers and its leaflet")}"""
st_faq = [
    ("When does the Stirling visitor levy start?", f"Stirling Council says it will apply for overnight stays on or after {day(ST['start'])}, for bookings made on or after {day(ST['bookings_from'])}, and all year round from then."),
    ("How much is the Stirling visitor levy?", "The council has approved a 3% levy, charged before VAT. The levy itself is treated as income and so is liable for VAT."),
    ("Is there a limit on the number of nights in Stirling?", "Not one the host applies. You collect the levy for every night. The council says a guest can apply to it for a refund after 7 paid nights if the booking is for more than 7 nights in total and was made in one single transaction."),
    ("Do people who live in Stirling pay it?", "They pay it to the host first. The council says someone who lives in Stirling, is registered for Council Tax and personally booked and paid for the accommodation can then apply to the council for a refund."),
    ("Can I leave the levy off for a guest who says they are exempt?", "No. The council says accommodation providers cannot apply exemptions at the point of booking or payment, and that a provider who does not charge the levy will have to pay it themselves and will not be refunded."),
    ("Can I keep any of the levy?", "Yes. The council says accommodation providers can retain 3% of the collected levy for transaction costs and administration."),
    ("Can I add the levy at check-out?", "Not as a surprise. The council says the levy must be included in the final price advertised to customers and cannot be added afterwards. It is up to you whether to show it as a separate line on the bill."),
    ("How long must I keep records?", "The council says accommodation providers should retain records for 5 years. Its Information for Accommodation Providers gives this as 5 years from the date on which a return is made, and its Business Levy Leaflet says 5 years plus the current year."),
    ("When do Stirling hosts have to register for the visitor levy?", "Stirling Council's Business Levy Leaflet says accommodation providers will be required to register on the visitor levy collection portal, visitorlevy.scot, from January 2027. The council says it will tell providers when the platform is available for sign up. No page we read gave the day."),
    ("When is the first Stirling visitor levy return due?", "Stirling Council's Information for Accommodation Providers (V2, July 2026) says the council expects the first return and payment to be made in July 2027, for stays from 14 June to 30 June 2027. After that returns are quarterly."),
    ("I took a Stirling booking before 1 January 2027. Does the levy apply?", "The council's Information for Accommodation Providers says bookings made before 1 January 2027 are not liable provided payment in full or part has been made, and that the payment must be a tangible amount, directly attributable to the accommodation and non-refundable. If nothing was paid before that day, ask the council."),
    ("What happens to the levy if a Stirling guest cancels or does not turn up?", "The council's Information for Accommodation Providers says that where a cancellation occurs on a booking that is pre-paid in advance, the business should refund the levy to the visitor and not remit it to the council, and that no-shows should be treated in the same way."),
]
guide("stirling-visitor-levy/", "Stirling visitor levy for hosts: 3% from 14 June 2027, exemptions and refunds",
      "Plain guide for Stirling hosts and short-term let owners: the 3% visitor levy from 14 June 2027, bookings from 1 January 2027, return dates, refunds after 7 nights, local exemptions and the 3% you keep. Free booking checker.",
      st_body, st_faq, ST["sources"], booking_js(ST_P))

# ---------- West Dunbartonshire ----------
WD = facts["west_dunbartonshire"]
WQ = WD["quotes"]
WD_C = "West Dunbartonshire Council says"
WD_P = {
    "name": "West Dunbartonshire", "live": False, "start": WD["start"], "from": WD["bookings_from"], "cap": None, "capLine": "",
    "rateLine": "The levy is 5%, charged before VAT.",
    "ask": "If a booking is not clear cut, ask West Dunbartonshire Council.",
    "paidQ": "Was the booking paid for, in part or in full, before 1 October 2026?",
    "early": {
        "yes": ["", "No levy on this booking", ["West Dunbartonshire Council says stays on or after 1 July 2027 which were booked and paid for, in part or in full, before 1 October 2026 will not be subject to the levy."]],
        "no": ["warn", "Ask the council about this one", ["The council says bookings made on or after 1 October 2026 for stays on or after 1 July 2027 are liable, and that stays booked and paid for, in part or in full, before 1 October 2026 are not.", "It does not spell out a booking made before that day with nothing paid."]],
        "unsure": ["warn", "It depends on whether anything was paid before 1 October 2026", ["The council says stays booked and paid for, in part or in full, before 1 October 2026 will not be subject to the levy.", "Check your records for a deposit or payment taken before that day, then check again."]],
        "none": ["warn", "Ask the council about this one", []]}}
wd_dates = "\n".join(f'<tr><td class="n">{e(r["when"])}</td><td>{e(r["what"])}</td></tr>' for r in WD["timeline"])
wd_body = f"""<h1>West Dunbartonshire visitor levy: what hosts must do before {day(WD["start"])}</h1>
<p class="lead">West Dunbartonshire's visitor levy starts on {day(WD["start"])}. It is {WD["rate_percent"]}% of the price of the accommodation before VAT, all year round. Bookings made since {day(WD["bookings_from"])} for stays after the start day already count.</p>
{facts_dl([("Rate", "5%, charged before VAT"), ("Starts", day(WD["start"])), ("Bookings that count", "Made on or after " + day(WD["bookings_from"])), ("What you keep", "1.5% of the levy, towards your costs"), ("Returns", "Every 3 months"), ("First return", "October 2027")])}
{booking_tool(WD_P)}
<h2 id="which-bookings">Which bookings count</h2>
{says(WD_C, WQ["bookings_rule"])}
{says("And", WQ["paid_before"])}
{says("The council decided in 2025", WQ["decided"])}
<p><b>Take bookings through Booking.com?</b> Its own page for West Dunbartonshire gives 1 July 2027 only, not the October day above. See <a href="../airbnb-booking-com-vrbo-visitor-levy/">Airbnb, Booking.com and Vrbo: who pays the levy?</a></p>
<h2 id="charged-on">What the 5% is charged on</h2>
<p>{WD_C}: "{e(WQ["rate"])}" "{e(WQ["before_vat"])}" and it "{e(WQ["extras"])}"</p>
{says("Small hosts are not left out", WQ["small_hosts"])}
<p><b>Breakfast in the rate, a cleaning charge or commission?</b> See <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a>, with a sum for a bed and breakfast rate.</p>
<h2 id="who-does-not-pay">Who does not pay, and how they get it back</h2>
<p>The council's scheme lists these people as exempt:</p>
{ul(WD["not_liable"])}
<p>And people who get one of these benefits:</p>
{ul(WD["benefits_that_get_it_back"])}
<p>As a host you still charge them the levy. {WD_C}: "{e(WQ["refund_route"])}"</p>
<p>{e(WD["charity_exemption"])}</p>
<h2 id="what-to-do">What you must do as a host</h2>
<ul>
<li><b>You are the one who owes it.</b> "{e(WQ["host_liable"])}"</li>
<li><b>Send a return every 3 months.</b> "{e(WQ["returns"])}"</li>
<li><b>Pay with the return.</b> "{e(WQ["pay"])}"</li>
<li><b>Keep records.</b> "{e(WQ["records"])}"</li>
<li><b>Keep your 1.5%.</b> "{e(WQ["keep"])}"</li>
</ul>
{says("On penalties, the council says", WQ["penalties"])}
<p>Our page on <a href="../visitor-levy-penalties/">penalties, place by place</a> shows what other councils have published so far.</p>
<h2 id="dates">Key dates</h2>
<div class="tablewrap"><table style="min-width:0">
<tr><th>When</th><th>What the council's timeline says</th></tr>
<tr><td class="n">{day(WD["bookings_from"])}</td><td>Bookings made from this day for stays on or after {day(WD["start"])} are liable.</td></tr>
{wd_dates}
</table></div>
{not_said(WD)}"""
wd_faq = [
    ("When does the West Dunbartonshire visitor levy start?", f"On {day(WD['start'])}. The council says bookings made on or after {day(WD['bookings_from'])} for stays on or after {day(WD['start'])} are liable for the levy."),
    ("How much is the West Dunbartonshire visitor levy?", "The council says the levy rate will be 5% and will apply year-round. It is charged before VAT and not on extras like parking, meals, drinks or transport."),
    ("I took a booking and a deposit before 1 October 2026. Does the levy apply?", "The council says stays on or after 1 July 2027 which were booked and paid for, in part or in full, before 1 October 2026 will not be subject to the levy."),
    ("How often do I send a return?", "The council says providers will be required to submit quarterly reports to a national online visitor levy portal, and that the levy is payable at the same time. Its timeline puts the first returns and payments in October 2027."),
    ("Can I keep any of the levy?", "Yes. The council says 1.5% of levy funds collected will be reimbursed to accommodation providers."),
    ("When can I register?", "The council's timeline says payment platform registration and training becomes available in April 2027."),
]
guide("west-dunbartonshire-visitor-levy/", "West Dunbartonshire visitor levy for hosts: 5% from 1 July 2027",
      "Plain guide for hosts and short-term let owners in West Dunbartonshire: the 5% visitor levy from 1 July 2027, bookings from 1 October 2026 and returns. Free booking checker.",
      wd_body, wd_faq, WD["sources"], booking_js(WD_P))

# ---------- Wales, and Cardiff ----------
WA = facts["wales"]
WAQ = WA["quotes"]
CA = facts["cardiff"]
CQ = CA["quotes"]
WG = "The Welsh Government's guide says"
CA_P = {
    "name": "Cardiff", "live": False, "start": CA["start"], "from": CA["bookings_from"], "cap": None, "capLine": "",
    "longStay": WA["long_stay_nights"],
    "longStayLine": "The Welsh Government's guide says you do not pay the levy on stays for 32 nights or more from 1 booking.",
    "rateLine": "The levy is £1.30 for each person for each night, or 75p for each adult in a tent on a camping pitch or a shared hostel room.",
    "ask": "If a booking is not clear cut, ask the Welsh Revenue Authority.",
    "early": {"none": ["", "No levy on this booking, going by the Welsh Government's wording", ["The Welsh Government's guide says that from 28 September 2026 you must pay the levy on the bookings made for 1 April 2027 onwards. This one was made before that day.", "If the booking is changed, the guide says you only pay for the added nights or guests."]]}}
wa_deadlines = "\n".join(f'<tr><td>{e(r["period"])}</td><td class="n">{e(r["by"])}</td></tr>' for r in WA["quarterly_deadlines"])
ca_body = f"""<h1>Cardiff visitor levy: what hosts must do before {day(CA["start"])}</h1>
<p class="lead">Cardiff is the first place in Wales to charge the visitor levy. It starts on {day(CA["start"])}, at £1.30 for each person for each night in most places to stay. In Wales the host owes the levy, not the guest, and bookings made since {day(CA["bookings_from"])} already count.</p>
{facts_dl([("Rate", "£1.30 a person a night (75p for adults in tents and shared hostel rooms)"), ("Starts", day(CA["start"])), ("Bookings that count", "Made on or after " + day(CA["bookings_from"])), ("Who owes it", "The host, who may pass it on"), ("Register by", day(WA["register_by"])), ("Paid to", "The Welsh Revenue Authority")])}
{booking_tool(CA_P)}
<h2 id="when">When it starts and which bookings count</h2>
{says("Cardiff Council says", CQ["resolved"])}
{says(WG, CQ["bookings_rule"])}
<p>The Welsh Government's Cardiff checklist says that for stays from {day(CA["start"])} you must pay the levy on new bookings and on changes to bookings. {WG}: "{e(WAQ["changes"])}"</p>
<p>The Welsh Revenue Authority's technical guidance on the levy says the same in its part on {a("wales_levy_tech_transitional", "transitional provisions")}: "{e(WAQ["lt_added_only"])}" If some of the dates are moved: "{e(WAQ["lt_moved"])}" There is more on <a href="../wales-visitor-levy-and-register/#old-bookings">our Wales page</a>.</p>
<h2 id="rates">The two rates</h2>
<p>Cardiff Council says the levy is set by Welsh law as:</p>
<ul>
<li>"{e(CQ["rate_high"])}"</li>
<li>"{e(CQ["rate_low"])}"</li>
</ul>
<p>The higher rate is for every guest, whatever their age. {WG} it is "{e(WAQ["higher_rate"].rstrip(":"))}" hotels, bed and breakfasts, guesthouses, self-catering lets and any other type of accommodation not on the lower-rate list.</p>
<p><b>Not sure which rate?</b> The Welsh Revenue Authority's technical guidance says glamping pods, pitches for caravans and campervans and private rooms in hostels are the higher rate, and tent pitches and beds in shared rooms are the lower rate. See <a href="../wales-visitor-levy-and-register/#which-rate">which rate applies to your place</a>, and <a href="../wales-visitor-levy-and-register/#caravans">caravans, seasonal pitches and long bookings</a>.</p>
{says("On VAT, Cardiff Council says", CQ["vat"])}
<h2 id="who-does-not-pay">When no levy is due</h2>
<p>Cardiff Council says a visitor will not pay the levy if:</p>
<ul>
<li>{e(CQ["under_18"])}</li>
<li>{e(CQ["long_stay"].rstrip(", or"))}</li>
<li>{e(CQ["homeless"].rstrip("."))}</li>
</ul>
<p>The Welsh Government's guide adds stays that are cancelled or where the visitors do not show up, and your own staff staying as part of their job.</p>
<h2 id="what-to-do">What you must do as a host</h2>
<ul>
<li><b>Register your accommodation.</b> "{e(CQ["checklist_register"])}" This is on the national register run by the Welsh Revenue Authority. Our <a href="../register-holiday-let-wales/">Wales register checker</a> goes through the form step by step.</li>
<li><b>Count bookings made since {day(CA["bookings_from"])}.</b> "{e(CQ["account_from"])}"</li>
<li><b>Decide how to cover it.</b> {WG}: "{e(WAQ["pass_on"])}"</li>
<li><b>Keep records of every stay.</b> The Cardiff checklist says: "{e(CQ["records"])}"</li>
<li><b>File and pay.</b> If you owe £1,000 or less in a year you can choose to do this once a year. Otherwise it is every 3 months. "{e(WAQ["pay"])}" The dates are on <a href="../wales-visitor-levy-and-register/#returns">our Wales page</a>. A return is due even for a period with no guests.</li>
<li><b>Work the levy out from the booking.</b> It goes by the people and nights the booking allows, even if a guest arrives late or leaves early. See <a href="../wales-visitor-levy-and-register/#working-out">working out the levy</a>.</li>
</ul>
{not_said(CA, "Cardiff Council's and the Welsh Government's pages")}"""
ca_faq = [
    ("When does the Cardiff visitor levy start?", f"Cardiff Council says it has resolved to implement a Visitor Levy from {day(CA['start'])}, covering the whole of Cardiff. The Welsh Government's guide says that from {day(CA['bookings_from'])} you must pay the levy on bookings made for {day(CA['start'])} onwards."),
    ("How much is the Cardiff visitor levy?", "Cardiff Council says it is £1.30 per person per night for most accommodation types, and 75p per person per night for pitches and areas for camping, and shared rooms like hostels."),
    ("Who pays the levy in Wales, the guest or the host?", "The host. The Welsh Government's guide says visitor accommodation providers pay Visitor Levy in Wales. You can choose to pass the cost on to your guests, but you are still responsible for paying it."),
    ("Do children pay the Cardiff visitor levy?", "At the £1.30 rate, yes: the Welsh Government's guide says it is for guests of all ages, including babies. Children under 18 do not pay when staying in a tent on a camping pitch or in a shared room such as a hostel or dormitory."),
    ("Is there a levy on long stays?", "Cardiff Council says a visitor will not pay if the booking allows a stay of more than 31 nights. The Welsh Government's guide puts it as stays for 32 nights or more from 1 booking."),
    ("Do I add VAT to the levy?", "Cardiff Council says that if an accommodation provider is VAT-registered, they must apply standard rate VAT to any amount collected for the levy."),
    ("A guest added a night to a booking made before 28 September 2026. Is there a levy?", "On the added night only. The Welsh Government's guide says you only pay for the added nights or guests for changes to bookings, and the Welsh Revenue Authority's technical guidance says the levy will only be calculated on the overnight stays by additional persons or nights added under the contract."),
]
guide("cardiff-visitor-levy/", "Cardiff visitor levy for hosts: £1.30 a person a night from 1 April 2027",
      "Plain guide for Cardiff hosts, B&Bs and short-term let owners: the visitor levy from 1 April 2027, why bookings made since 28 September 2026 count, the two rates and registering. Free booking checker.",
      ca_body, ca_faq, CA["sources"], booking_js(CA_P))

WRA = "The Welsh Revenue Authority says"
wa_body = f"""<h1>Wales: the visitor levy, and the register every host must join by {day(WA["register_by"])}</h1>
<p class="lead">Two things are happening in Wales. Every host must register their visitor accommodation by {day(WA["register_by"])}, wherever in Wales it is. And a council can choose to charge a visitor levy. So far only Cardiff has, from {day(CA["start"])}.</p>
{facts_dl([("Register by", day(WA["register_by"]) + ", all of Wales"), ("Councils charging a levy", "Cardiff only"), ("Rates", "£1.30 or 75p a person a night"), ("Who owes it", "The host, who may pass it on"), ("Returns", "Yearly or every 3 months"), ("Records", "Keep for 6 years"), ("Cost to register", "Free"), ("If you do not register", "£100 for each address, then more")])}
<h2 id="register">The register: every host in Wales</h2>
{says(WRA, WAQ["must_register_by_law"])}
{says("It adds", WAQ["register_even_if"])}
<p>Its {a("wales_register_overview", "overview of the register")} says you must register if all of these apply:</p>
{ul(WA["must_register_if_all"])}
<p>It says you do not have to register if:</p>
{ul(WA["no_need_to_register"])}
<p><b>Not sure where you stand?</b> Our <a href="../register-holiday-let-wales/">Wales register checker</a> asks four questions, lists what to have ready and goes through the form step by step.</p>
<p><b>It is free.</b> The overview says registration is free. {e(WA["registering"])} The Welsh Government's {a("wales_register", "registration page")} is where to start.</p>
<ul>
<li><b>Opening after 1 April 2027?</b> "{e(WAQ["new_after_april"])}"</li>
<li><b>If you use an agent:</b> "{e(WAQ["agents"])}"</li>
<li><b>What you get:</b> "{e(WAQ["number"])}" The overview adds: "{e(WAQ["public"])}"</li>
<li><b>If something changes:</b> "{e(WAQ["update_30"])}" The page gives the same 30 days to deregister after you stop taking bookings and have no more guests staying.</li>
</ul>
<h3 id="asked">What you are asked for</h3>
<p>The {a("wales_register", "registration page")} says: "{e(WAQ["need_to_provide"])}"</p>
{ul(WA["register_asks_for"])}
<p><b>You can send the form in early.</b> The Welsh Revenue Authority's {a("wales_reg_tech_when", "technical guidance")} says: "{e(WAQ["early_form"])}"</p>
<p><b>You cannot change your details online yet.</b> The registration page says: "{e(WAQ["only_registration_now"])}" It adds: "{e(WAQ["updates_next_year"])}"</p>
<h3 id="public">What the public can see</h3>
<p>The register is public, so anyone can look a host up. The Welsh Revenue Authority's {a("wales_public_register", "page about the public register")} says: "{e(WAQ["public_hides"])}"</p>
{ul(WA["public_register_hides"])}
<p>In our words, the same page says the register does show:</p>
{ul(WA["public_register_shows_in_our_words"])}
<p><b>If you let in your own name.</b> The {a("wales_reg_tech_about", "technical guidance")} says: "{e(WAQ["name_not_published"])}"</p>
<ul>
<li>"{e(WAQ["name_unless_1"])}"</li>
<li>"{e(WAQ["name_unless_2"])}"</li>
</ul>
<p><b>If you let part of your own home.</b> It says: "{e(WAQ["home_not_published"])}"</p>
<ul>
<li>"{e(WAQ["home_unless_1"])}"</li>
<li>"{e(WAQ["home_unless_2"])}"</li>
</ul>
<p>So on that wording, if you let a room in the house you live in, that address would be shown, because it is the address of the accommodation.</p>
<h3 id="information-notice">If the Authority asks you for information</h3>
<p>The technical guidance has a part on {a("wales_reg_tech_notices", "notices requesting information")}. It says: "{e(WAQ["notice_who"])}" In our words, a notice can go to:</p>
{ul(WA["notice_can_go_to_in_our_words"])}
<p>If you have what the notice asks for, you must send it. "{e(WAQ["notice_deadline"])}" The notice sets out your rights to a review and an appeal: "{e(WAQ["notice_review"])}"</p>
<h2 id="register-penalties">If you do not register in time</h2>
<p>The Welsh Revenue Authority's {a("wales_fail_register", "page on failing to register")} sets out three steps.</p>
<ol>
<li><b>£100 for each address.</b> "{e(WAQ["reg_penalty"])}" It explains: "{e(WAQ["premises"])}"</li>
<li><b>Then £10 a day for each address, for up to 30 days.</b> "{e(WAQ["another"])}" "{e(WAQ["daily"])}" Its example for three houses left for 30 more days: "{e(WAQ["daily_sum"])}".</li>
<li><b>Then £1,000 for each address.</b> "{e(WAQ["further"])}"</li>
</ol>
<p>The page's own example is an owner with three houses who never registers: "{e(WAQ["example_total"])}"</p>
<p>The same £100 for each address applies to not updating your details, or not taking a place off the register, within 30 days. "{e(WAQ["pay_penalty"])}" The page says you can ask for a review or appeal to the tribunal if you think you should not be paying.</p>
<p><b>Several places at one address count once.</b> The page says: "{e(WAQ["barn"])}"</p>
<h3 id="penalty-start">When the penalties begin</h3>
<p>The {a("wales_reg_tech_penalties", "technical guidance on penalties")} says: "{e(WAQ["penalties_from"])}" It adds the second and third steps together: "{e(WAQ["up_to_1300"])}"</p>
<p>If you never register, the Welsh Revenue Authority can do it for you. The guidance says: "{e(WAQ["wra_may_register"])}" The page on failing to register says: "{e(WAQ["wra_registers_late"])}"</p>
<h3 id="excuse">If you had a good reason</h3>
<p>The guidance says: "{e(WAQ["excuse"])}"</p>
<p>In our words, it gives these as examples of what may count as a reasonable excuse:</p>
{ul(WA["excuse_examples_in_our_words"])}
<p>And these as things that generally do not:</p>
{ul(WA["not_excuses_in_our_words"])}
<p>It also says a penalty can be reduced or cancelled for special circumstances, which it describes as uncommon or exceptional. "{e(WAQ["special"])}"</p>
<h3 id="review">Asking for a review, then appealing</h3>
<ol>
<li><b>Ask for a review within {WA["review_within_days"]} days.</b> The Welsh Revenue Authority's {a("wra_review", "page on reviews")} says: "{e(WAQ["review_30"])}" "{e(WAQ["review_late"])}" The request is made on an online form linked from that page.</li>
<li><b>Wait for the answer.</b> "{e(WAQ["review_45"])}"</li>
<li><b>Then the tribunal, if you still disagree.</b> The {a("wales_reg_tech_reviews", "technical guidance")} says: "{e(WAQ["review_first"])}" The page on reviews says: "{e(WAQ["after_review"])}"</li>
</ol>
<p><b>About the tribunal.</b> The Authority's general guide to disagreeing with one of its decisions, which is written for all the taxes it runs, has a page on {a("wra_appeal_tribunal", "appealing to the tribunal")}. It says: "{e(WAQ["tribunal_independent"])}" On a late appeal: "{e(WAQ["tribunal_late"])}" And if you lose: "{e(WAQ["tribunal_pay"])}"</p>
<p><b>Paying while you wait.</b> The technical guidance says: "{e(WAQ["pay_unless"])}" The general guide's page on {a("wra_paying_during", "paying during reviews and appeals")} says: "{e(WAQ["penalty_wait"])}" In our words, it says you must still pay on time if:</p>
{ul(WA["penalty_still_due_if_in_our_words"])}
<h2 id="where">Where a levy is charged</h2>
<p>The Welsh Government's guide lists the councils that will charge the levy. On {CHECKED} the list had one name, Cardiff, and under "Councils consulting on the levy" it said "None."</p>
<p>The guide says a council can start a levy on {e(WA["councils_can_start_on"].split(",")[0])}, and must consult and announce it a year ahead. {WG}: "{e(WAQ["six_months"])}" In Cardiff the levy was approved in March 2026, bookings counted from {day(CA["bookings_from"])}, and the levy itself starts on {day(CA["start"])}.</p>
<p>What other Welsh councils have said so far, and the notice a council must give, is on our page <a href="../wales-visitor-levy-council-by-council/">Wales, council by council</a>.</p>
<p>In Cardiff? See <a href="../cardiff-visitor-levy/">our Cardiff page</a>, which has a booking checker.</p>
<h3 id="old-bookings">An older booking that is changed later</h3>
<p>A booking made before the day bookings start to count has no levy on it. The Welsh Revenue Authority's technical guidance on the levy, in its part on {a("wales_levy_tech_transitional", "transitional provisions")}, says what happens if that booking is changed after that day:</p>
<ul>
<li><b>A person or a night is added.</b> "{e(WAQ["lt_added_only"])}"</li>
<li><b>All the dates are moved.</b> "{e(WAQ["lt_moved_all"])}"</li>
<li><b>Some of the dates are moved.</b> "{e(WAQ["lt_moved"])}"</li>
</ul>
<p class="hint">{e(WA["guidance_example_bookings_from"])} Cardiff's own date is {day(CA["bookings_from"])}.</p>
<h2 id="who-pays">Who pays it</h2>
{says(WG, WAQ["who_pays"])}
{says("And", WAQ["pass_on"])}
<p>The technical guidance, in its part on {a("wales_levy_tech_who_pays", "who pays the levy")}, says a host who passes the levy on may collect it {", ".join(WA["collect_when_in_our_words"][:-1])} or {WA["collect_when_in_our_words"][-1]}. On the price: "{e(WAQ["lt_upfront"])}" And on showing it as its own line: "{e(WAQ["lt_itemised"])}"</p>
<p>On a guest who will not pay: "{e(WAQ["lt_civil"])}"</p>
<h3 id="provider">Who counts as the provider</h3>
<p>The technical guidance, in its part on {a("wales_levy_tech_provider", "what a visitor accommodation provider is")}, says: "{e(WAQ["lt_self_assessed"])}" The provider is the one who offers the accommodation and occupies the premises. "{e(WAQ["lt_occupier_might"])}"</p>
<ul>
<li><b>A tenant who lets a spare room.</b> The guidance's example is someone who rents a flat in Cardiff and, with her landlord's permission, advertises her spare room most weekends. It says she is the occupier, and so the provider.</li>
<li><b>An agent is not usually the provider.</b> "{e(WAQ["lt_agent_occupier"])}"</li>
<li><b>Taking bookings for later counts.</b> "{e(WAQ["lt_offering"])}"</li>
<li><b>A partnership or a club.</b> Everyone shares the duty: "{e(WAQ["lt_joint"])}" But one of them can do the paperwork: "{e(WAQ["lt_one_partner"])}" That is from the part on {a("wales_levy_tech_partnerships", "partnerships and unincorporated bodies")}.</li>
</ul>
<h3 id="platforms">Booking sites and agents</h3>
<p>The guidance, in its part on {a("wales_levy_tech_third_party", "third-party arrangements")}, says a host may arrange for a booking platform, an online travel agent or someone else to collect the levy, to send returns or payments, or to make repayments. But: "{e(WAQ["lt_third_rely"])}"</p>
<p>Its part on {a("wales_levy_tech_records", "keeping records")} adds that a platform may work out and collect the levy on each booking and send the host the details. It says: "{e(WAQ["lt_platform_check"])}"</p>
<h2 id="rates">The two rates</h2>
<p>"{e(WAQ["two_rates"])}"</p>
<p><b>"{e(WAQ["lower_rate"].rstrip(":"))}"</b></p>
{ul(WA["lower_rate_places"])}
<p><b>"{e(WAQ["higher_rate"].rstrip(":"))}"</b></p>
{ul(WA["higher_rate_places"])}
<h3 id="which-rate">Which rate applies to your place</h3>
<p>Run a campsite, a caravan park, a glamping site or a hostel? Our page for <a href="../visitor-levy-campsites-caravans-glamping-hostels/">campsites, caravan parks, glamping and hostels</a> has worked sums for a tent pitch, a campervan pitch and a hostel.</p>
<p>The technical guidance has a part on {a("wales_levy_tech_rates", "levy rates")} that settles the cases hosts ask about most.</p>
<ul>
<li><b>Tent pitches are the lower rate. Pitches for caravans, motorhomes and campervans are the higher rate.</b> "{e(WAQ["lt_tent_pitch"])}" "{e(WAQ["lt_motorhome_pitch"])}"</li>
<li><b>A tent next to a campervan does not change it.</b> "{e(WAQ["lt_annexed"])}"</li>
<li><b>Glamping pods, shepherd's huts and yurts are the higher rate,</b> even beside a camping field. "{e(WAQ["lt_glamping"])}"</li>
<li><b>A private room in a hostel is the higher rate.</b> "{e(WAQ["lt_private_room"])}"</li>
<li><b>A group that books a whole hostel or bunkhouse stays at the lower rate.</b> "{e(WAQ["lt_group_books"])}"</li>
<li><b>Under 18 at the lower rate goes by the first night.</b> "{e(WAQ["lt_under18_first"])}"</li>
<li><b>If you have both kinds, keep records for each.</b> "{e(WAQ["lt_both_rates_records"])}"</li>
</ul>
<p><b>Can a council charge more than these?</b> Only if the Welsh Ministers allow it. The technical guidance says: "{e(WAQ["lt_add_rate"])}" It adds: "{e(WAQ["lt_12_months"])}"</p>
<h2 id="working-out">Working out the levy on a booking</h2>
<p>The levy goes by the people and nights the booking allows. The technical guidance, in its part on {a("wales_levy_tech_calculating", "calculating the levy")}, says: "{e(WAQ["lt_entitled"])}" You add up the nights each person is entitled to stay and multiply by the rate. Our <a href="../visitor-levy-calculator/">levy calculator</a> does the sum.</p>
<ul>
<li><b>A guest arrives late.</b> "{e(WAQ["lt_late"])}" The guidance says the same for a guest who leaves early.</li>
<li><b>Unless you change the booking.</b> "{e(WAQ["lt_varied"])}" The guidance says it is for the host and the visitor to decide whether a booking has been changed.</li>
<li><b>You do not have to count heads during the stay.</b> "{e(WAQ["lt_no_monitor"])}"</li>
<li><b>But record how many people each booking is for.</b> Without that, the guidance says, "{e(WAQ["lt_full"])}"</li>
<li><b>A guest who turns 18 during a stay at the lower rate.</b> "{e(WAQ["lt_turn18"])}"</li>
</ul>
<h2 id="no-levy">When no levy is due</h2>
{ul(WA["no_levy_on"])}
<p>{e(WA["visitor_refunds"])} "{e(WAQ["refund_guidance"])}"</p>
<h3 id="caravans">Caravans, seasonal pitches and long bookings</h3>
<p>The technical guidance, in its parts on {a("wales_levy_tech_accommodation", "what visitor accommodation is")} and {a("wales_levy_tech_overnight", "what an overnight stay is")}, works through these with examples. In our words:</p>
<ul>
<li><b>A touring pitch booked for a few nights carries the levy.</b> The guidance's example is a campervan on a caravan park pitch for 5 nights. It says the provider is liable for the levy on that stay.</li>
<li><b>A seasonal pitch does not.</b> Its example is a caravan owner whose agreement lets him keep his tourer on a pitch all season and stay when he likes. "{e(WAQ["lt_seasonal"])}"</li>
<li><b>A privately owned static caravan on a park is outside the levy until it is sub-let.</b> "{e(WAQ["lt_private_caravans"])}" "{e(WAQ["lt_sublet"])}" In its example of an owner who sub-lets his own caravan on a seasonal pitch, the owner is the provider and must register.</li>
<li><b>Family using your caravan is not a booking.</b> The guidance says no levy applies where an owner lets family use a caravan, because there is no contract with them and the owner is not a provider.</li>
<li><b>Only long lets.</b> Of a park owner with static caravans, the guidance says: "{e(WAQ["lt_only_long"])}"</li>
<li><b>One contract for more than {WA["long_stay_nights"] - 1} nights, even in separate trips.</b> Its example is one contract for 12 trips of 5 nights each, 60 nights in all, which is outside the levy. "{e(WAQ["lt_one_contract"])}"</li>
</ul>
<h3 id="counts">Stays that do count</h3>
<ul>
<li><b>Guests who stay free as part of a paid booking.</b> The guidance's example is a school trip where the teachers stay free. "{e(WAQ["lt_teachers"])}"</li>
<li><b>A booking for two where only one turns up.</b> "{e(WAQ["lt_one_enters"])}" The amount still goes by the people the booking allows, as set out under <a href="#working-out">working out the levy</a>.</li>
</ul>
<p><b>A builder or a member of staff staying to do a job is not a booking.</b> The guidance says a contract of employment, of apprenticeship or for services does not count, and gives the example of a builder who stays at a cottage while repairing it.</p>
<p><b>Keep a note of the stays with no levy too.</b> "{e(WAQ["lt_keep_no_levy"])}"</p>
<h3 id="cancelled">If you took the levy up front and the booking is cancelled</h3>
<p>The technical guidance, in its part on {a("wales_levy_tech_refunds", "refunding Visitor Levy")}, says that where a host collected an amount for the levy before the stay, "{e(WAQ["lt_cancel_refund"])}"</p>
<h3 id="repayments">Repayments from the Welsh Revenue Authority</h3>
<p>For the three cases above, the guidance says an application must be made to the Welsh Revenue Authority:</p>
<ul>
<li>"{e(WAQ["lt_repay_by"].rstrip(", and"))}"</li>
<li>"{e(WAQ["lt_repay_90"])}"</li>
</ul>
<p>It says the repayment is not the whole bill: "{e(WAQ["lt_repay_only"])}" How to claim has not been published: "{e(WAQ["lt_more_refunds"])}"</p>
<h2 id="returns">Returns and paying</h2>
<ul>
<li><b>If you owe £1,000 or less in a year:</b> "{e(WAQ["small"])}"</li>
<li><b>If you owe more than £1,000 in a year:</b> "{e(WAQ["large"])}"</li>
<li><b>Yearly returns:</b> the year runs from 1 April to 31 March. "{e(WAQ["yearly_deadline"])}"</li>
<li><b>Returns every 3 months:</b> "{e(WAQ["quarterly_deadline"])}"</li>
<li><b>How to pay:</b> "{e(WAQ["pay"])}" The guide says the online service opens on {day(WA["service_opens"])}.</li>
</ul>
<div class="tablewrap"><table style="min-width:0">
<tr><th>For stays between</th><th>File and pay by</th></tr>
{wa_deadlines}
</table></div>
<p>The technical guidance, in its part on the {a("wales_levy_tech_returns", "duty to make returns")}, adds four things.</p>
<ul>
<li><b>Yearly returns have two tests, not one.</b> "{e(WAQ["lt_annual_if"])}" "{e(WAQ["lt_annual_1"].rstrip(", and"))}", and "{e(WAQ["lt_annual_2"])}". Its example says a new host has no previous year to consider.</li>
<li><b>You can only switch at the start of a year.</b> "{e(WAQ["lt_change_freq"])}" "{e(WAQ["lt_points"])}"</li>
<li><b>A return is due even with no guests.</b> "{e(WAQ["lt_nil"])}"</li>
<li><b>A stay that runs across two periods goes in the later one.</b> Where a stay starts in one period and ends in the next, "{e(WAQ["lt_two_periods"])}"</li>
<li><b>If you stop, you still send the last return.</b> "{e(WAQ["lt_cease"])}" The guidance's {a("wales_levy_tech_ceasing", "example")} is a host on yearly returns who stops trading on 6 September 2028: the return for the year to 31 March 2029 is still due, with any payment, by 31 May 2029.</li>
<li><b>Closing for the winter is not stopping.</b> "{e(WAQ["lt_seasonal_close"])}"</li>
<li><b>A site that sits across two council areas is treated as being in one.</b> "{e(WAQ["lt_two_areas"])}" The guidance's {a("wales_levy_tech_two_areas", "example")} is a campsite with most of its land in a council area that has a levy: the levy then covers stays on all of its fields.</li>
</ul>
<p>How to fill in a return has not been published: "{e(WAQ["lt_return_guidance"])}"</p>
<h2 id="records">Records</h2>
{says(WG, WAQ["records"])}
<p>The technical guidance, in its part on {a("wales_levy_tech_records", "keeping records")}, says: "{e(WAQ["lt_records_include"])}" Its part on overnight stays adds that a host must keep copies of contracts, booking confirmations or other documents that show how the levy on each booking was worked out.</p>
<h2 id="taking-over">If a host dies, cannot carry on or becomes insolvent</h2>
<p>The technical guidance has a part on {a("wales_levy_tech_death", "death, incapacity and insolvency")}. It says another person may carry on a host's business where the host:</p>
{ul(WA["carry_on_when_in_our_words"])}
<p>If you are that person, the guidance says you must notify the Welsh Revenue Authority within 30 days of starting to carry on the business. In our words, you must tell it:</p>
{ul(WA["carry_on_tell_in_our_words"])}
<p>"{e(WAQ["lt_carry_treated"])}" So the returns and payments then fall to you.</p>
<p>You must tell it again if the host recovers, the insolvency ends or you stop running the business. "{e(WAQ["lt_carry_change"])}"</p>
<p>The technical guidance on the register has a part on {a("wales_reg_tech_death", "the same three cases")}, with the same 30 days.</p>
<h2 id="money">Where the money goes</h2>
<p>The Welsh Revenue Authority collects the levy and passes it to the council. The guidance's part on {a("wales_levy_tech_used", "how the levy can be used")} says the regulations "{e(WAQ["lt_wra_cap"])}".</p>
<p class="q">"{e(WAQ["lt_used_only"])}"</p>
<p>In our words, the guidance says that includes:</p>
{ul(WA["levy_used_for_in_our_words"])}
<p>You can see how it was spent. "{e(WAQ["lt_report"])}" In our words, the report must show:</p>
{ul(WA["council_report_shows_in_our_words"])}
<p>"{e(WAQ["lt_report_view"])}"</p>
<p><b>The law will be looked at again.</b> The guidance's part on {a("wales_levy_tech_review", "reviewing the Act")} says: "{e(WAQ["lt_review_act"])}"</p>
<p><b>More guidance is still to come.</b> The {a("wales_levy_tech_overview", "overview")} says: "{e(WAQ["lt_further_guidance"])}"</p>
<h2 id="penalties">Penalties for late levy returns</h2>
<p>Our page on <a href="../visitor-levy-penalties/">penalties, place by place</a> has the register penalties and what each Scottish council says, side by side.</p>
<p>{WG}: "{e(WAQ["late"])}" It also says: "{e(WAQ["penalty_guidance"])}" The penalties for not registering are set out <a href="#register-penalties">above</a>.</p>
{not_said(WA, "The Welsh Government's pages")}"""
wa_faq = [
    ("What can the Welsh visitor levy be spent on?", "The Welsh Revenue Authority's technical guidance says councils may only use the proceeds for destination management and improvement in the council's area. The council must publish a report every financial year it receives levy money, showing how much was collected and how it has been or will be used."),
    ("What happens to the Welsh visitor levy if a host dies or becomes insolvent?", "The technical guidance says a person who carries on the business must notify the Welsh Revenue Authority within 30 days of starting to carry it on. The Authority then treats that person as if they were the host."),
    ("Do I have to register if my council does not charge a visitor levy?", f"Yes. The Welsh Government's guide says you must register your visitor accommodation by {day(WA['register_by'])}, even if your local council does not charge Visitor Levy."),
    ("Does it cost anything to register?", "No. The Welsh Revenue Authority's overview of the register says registration is free."),
    ("What is the penalty for not registering visitor accommodation in Wales?", "The Welsh Revenue Authority says the penalty for failing to register, update, or deregister your accommodation is £100 per premises. If you still do not register there is another penalty of £10 per premises a day for up to the next 30 days (its example: £10 × 3 premises × 30 days = £900), and after those 30 days a further £1,000 penalty per premises."),
    ("When do the penalties for not registering start?", "The Welsh Revenue Authority's technical guidance says penalties for registration only come into force from 1 April 2027 onwards. The deadline to register is 31 March 2027."),
    ("Is my home address shown on the public register of visitor accommodation?", "The technical guidance says the address of an individual's sole or main residence will not be published unless the individual consents, or that home is the address of the premises where they provide visitor accommodation. The register does not show a provider's date of birth, phone number or email address."),
    ("Can I challenge a penalty for not registering?", "Yes. The Welsh Revenue Authority says you need to request a review within 30 days from the date it issues its decision letter, and that the review usually takes up to 45 days. Its technical guidance says an appeal cannot be lodged with the tribunal unless a review is first carried out."),
    ("Which councils in Wales charge a visitor levy?", f"On {CHECKED} the Welsh Government's guide listed only Cardiff Council, starting on {day(CA['start'])}, and said no councils were consulting on one."),
    ("How much is the visitor levy in Wales?", "There are two rates: 75 pence per person per night for adults staying in a tent on a camping pitch or a shared room in a hostel, bunkhouse, bothy or dormitory, and £1.30 per person per night for guests of all ages in other accommodation."),
    ("Who is responsible for paying the levy?", "The accommodation provider. The Welsh Government's guide says you can choose to pass the levy costs on to your guests, but you are still responsible for paying it, even if your guests refuse to pay."),
    ("How often do I file a return?", "If you owe £1,000 or less in a year you can choose once a year or every 3 months. If you owe more than £1,000 in a year you must file and pay every 3 months."),
    ("How long must I keep records?", "The Welsh Government's guide says you must keep your records for 6 years after you submit your return."),
    ("Do I file a visitor levy return in Wales if I had no guests?", "Yes. The Welsh Revenue Authority's technical guidance says that even where a visitor accommodation provider has no Visitor Levy to pay, because they had no overnight stays for that accounting period, they must still file a return."),
    ("What if a guest arrives late or leaves early?", "The Welsh Revenue Authority's technical guidance says the levy payable will be based on the entitlement under the contract, even though the visitors actually stay for a shorter time. If you and the guest change the booking, the levy is worked out on the changed booking."),
    ("Does the levy have to be a separate line on the bill in Wales?", "No. The Welsh Revenue Authority's technical guidance says the levy does not need to be separately itemised, though providers and visitors may find it helpful for transparency. It says providers need to be upfront about the total price a customer will pay."),
    ("Is a glamping pod the lower or the higher rate of the visitor levy in Wales?", "The higher rate, £1.30. The Welsh Revenue Authority's technical guidance says the higher rate applies where the contract is for a stay in a self-catering premise provided by the host, such as a glamping pod, shepherd's hut or yurt. The lower rate, 75 pence, applies only to tent pitches for camping and to shared dormitory-style accommodation."),
    ("Is a campervan or caravan pitch the lower rate in Wales?", "No. The technical guidance says the lower rate applies to tent pitches used for camping but does not include pitches or areas provided for mobile homes, such as caravans and campervans. Those are the higher rate, even where a tent is put up beside the vehicle."),
    ("Does the levy apply to a seasonal caravan pitch in Wales?", "Not on the guidance's own example. Where one contract entitles someone to stay for more than 31 nights, whether or not the nights are in a row, the guidance says there are no overnight stays for Visitor Levy purposes. A touring pitch booked for a few nights does carry the levy."),
    ("If a booking site collects the levy, am I still responsible for it?", "Yes. The technical guidance says providers may arrange for third parties such as booking platforms to collect the levy or make returns, but cannot solely rely on them: the responsibility for complying with the levy still lies with the visitor accommodation provider."),
    ("Can a council in Wales charge more than £1.30?", "Only if the Welsh Ministers allow it. The Welsh Revenue Authority's technical guidance says councils will only be able to add an amount to the rates if the Welsh Ministers make regulations giving them the power to do so."),
]
guide("wales-visitor-levy-and-register/", "Wales visitor levy and the accommodation register: what every host must do by 31 March 2027",
      "Plain guide for hosts in Wales: the free register every visitor accommodation provider must join by 31 March 2027, the penalties for not registering, the £1.30 and 75p levy rates, returns and records.",
      wa_body, wa_faq, WA["sources"])

# ---------- Wales: the register checker ----------
# Four questions on the Welsh Revenue Authority's own three tests, what to have ready, the form step by step and
# what a late registration costs for each address. Every figure comes from facts.json (wales and wales_register_how).
WH = facts["wales_register_how"]
WHQ = WH["quotes"]
WPEN = WA["register_penalty_gbp"]
WREG_JS = r"""
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
var DEADLINE=Date.UTC(__Y__,__M__,__D__),REGLINK='__LINK__';
function daysLeft(){var n=new Date();return Math.round((DEADLINE-Date.UTC(n.getFullYear(),n.getMonth(),n.getDate()))/86400000);}
function leftLine(){var d=daysLeft();if(d>1)return d+' days are left until __DEADLINE__.';if(d===1)return 'Tomorrow, __DEADLINE__, is the last day.';if(d===0)return 'Today, __DEADLINE__, is the last day.';return '__DEADLINE__ has passed. The official guidance says penalties for registration apply from __PENFROM__.';}
function box(cls,big,lines,link){return '<div class="result'+(cls?' '+cls:'')+'"><div class="big">'+esc(big)+'</div><ul>'+lines.map(function(l){return '<li>'+l+'</li>';}).join('')+'</ul>'+(link||'')+'</div>';}
function wcheck(){
  var w=document.getElementById('w1').value,b=document.getElementById('w2').value,r=document.getElementById('w3').value,l=document.getElementById('w4').value,o=document.getElementById('wout');
  var go='<p><a href="'+REGLINK+'" rel="noopener">Go to the official registration page</a></p>';
  if(w==='no'){o.innerHTML=box('','The Welsh register does not cover this place',['The register is for visitor accommodation in Wales.','England has a register of its own planned, and Scotland has its own rules. <a href="../england-visitor-levy-and-register/">See our England page</a> or <a href="../">look up your area</a>.']);return;}
  if(b==='free'){o.innerHTML=box('','On the published tests, you do not have to register',['The Welsh Revenue Authority says you do not have to register if you do not take bookings for the accommodation, such as friends or family staying for free.','If you start taking bookings, even for one night, the tests apply from then.']);return;}
  if(b==='stopped'){o.innerHTML=box('warn','You do not have to register a place you no longer take bookings for',['The Welsh Revenue Authority says you do not have to register if you are no longer taking bookings for overnight stays.','If the place is already on the register, you must take it off within __UPD__ days after you stop taking bookings and have no more guests staying. There is a penalty of £__P1__ for each address for not doing so.']);return;}
  if(l==='long'){o.innerHTML=box('warn','Probably not, on the published tests',['The third test is that your bookings are for 31 nights or less. You say every booking is for 32 nights or more.','One shorter booking changes the answer. The overview\'s example is a caravan owner who must register because some of her bookings are for 31 nights or less.','If you are not sure, ask the Welsh Revenue Authority before the deadline.']);return;}
  if(r==='agent'){o.innerHTML=box('warn','The owner is the one who must register. You can do it for them',['The overview says: "Agents or management companies are not responsible for registering, but they can register on your behalf."','The same page gives "act for the owner" as an example of being responsible for the accommodation. The technical guidance on the levy says an agent or management company is "unlikely to be an occupier of the premises". If you are not sure which side of the line you are on, ask the Welsh Revenue Authority.','Either way, make sure one of you has done it. '+leftLine()],go);return;}
  var lines=[];
  if(b==='plan'){lines.push('If the place opens for bookings before __PENFROM__, register it by __DEADLINE__. If it opens on or after __PENFROM__, the Welsh Revenue Authority says: "You must register your accommodation before you open it for bookings."');lines.push('Its technical guidance says the form can be filled in up to 30 days before you start.');}
  else{lines.push('You meet all three of the Welsh Revenue Authority\'s tests: you take bookings for overnight stays in Wales, you are responsible for the place, and bookings are for 31 nights or less.');lines.push(leftLine());}
  lines.push('It is free. It applies whether or not your council charges a visitor levy.');
  if(r==='shared')lines.push('You share the place, so the form\'s provider type for you is likely to be "shared responsibility or partnership", unless you run it through a company. The guide\'s example is a married couple who manage a place together.');
  lines.push('If the same people are responsible for all your places, they all go in one registration.');
  o.innerHTML=box('warn',b==='plan'?'Yes. Register before you open for bookings':'Yes. Register by __DEADLINE__',lines,go);
}
function wcost(){
  var n=parseInt(document.getElementById('wn').value,10),o=document.getElementById('wcout');
  if(!(n>=1)||n>500){o.innerHTML=box('warn','Put in the number of addresses',['Use a whole number, 1 or more.']);return;}
  var a=__P1__*n,d=__P2__*n*30,c=__P3__*n;
  function m(x){return '£'+x.toLocaleString('en-GB');}
  o.innerHTML=box('bad','Up to '+m(a+d+c)+' if '+(n===1?'it is':'they are')+' never registered',[
   'First penalty: £__P1__ for each address, '+m(a)+'.',
   'Then £__P2__ a day for each address for up to 30 more days: up to '+m(d)+'.',
   'Then a further £'+(__P3__).toLocaleString('en-GB')+' for each address if '+(n===1?'it is':'they are')+' still not registered after those 30 days: '+m(c)+'.',
   'These are the amounts on the Welsh Revenue Authority\'s page. Its own example, three houses that are never registered, comes to £4,200.',
   'Registering costs nothing. The guidance says penalties for registration apply from __PENFROM__.']);
}
document.getElementById('wgo').addEventListener('click',wcheck);
document.getElementById('wcgo').addEventListener('click',wcost);
document.getElementById('wprint').addEventListener('click',function(){window.print();});
document.getElementById('wleft').textContent=leftLine();
""".replace("__Y__", WA["register_by"][:4]).replace("__M__", str(int(WA["register_by"][5:7]) - 1)).replace("__D__", str(int(WA["register_by"][8:10]))) \
   .replace("__LINK__", SOURCES["wales_register"]["url"]).replace("__DEADLINE__", day(WA["register_by"])).replace("__PENFROM__", day(WA["register_penalties_from"])) \
   .replace("__UPD__", str(WA["update_within_days"])).replace("__P1__", str(WPEN["first"])).replace("__P2__", str(WPEN["each_day_up_to_30_days"])).replace("__P3__", str(WPEN["after_those_30_days"]))
WMAX = WPEN["first"] + WPEN["each_day_up_to_30_days"] * 30 + WPEN["after_those_30_days"]
wr_types = "\n".join(f"<tr><td><b>{e(n)}</b></td><td>{e(d)}</td></tr>" for n, d in WH["provider_types_in_our_words"])
wr_ready = "\n".join(f'<label style="font-weight:400;margin:8px 0"><input type="checkbox"> {e(x)}</label>' for x in WH["have_ready_in_our_words"])
wr_body = f"""<h1>Do I need to register my holiday let in Wales?</h1>
<p class="lead">Almost everyone who takes bookings for overnight stays in Wales must join a free national register by {day(WA["register_by"])}, whether or not their council charges a visitor levy. Answer four questions to see where you stand. Then see what to have ready, the form step by step, and what being late costs.</p>
{facts_dl([("Register by", day(WA["register_by"])), ("Cost", "Free"), ("Run by", "Welsh Revenue Authority"), ("Sign in with", "GOV.UK One Login"), ("If you are late", f"£{WPEN['first']} for each address, then more"), ("Most for one address", f"£{WMAX:,}")])}
<p class="hint" id="wleft"></p>
<div class="card" id="register-check">
<h2 style="margin-top:0">Do I have to register?</h2>
<p>This goes by the three tests on the Welsh Revenue Authority's {a("wales_register_overview", "overview of the register")}. Nothing you choose leaves your phone or computer.</p>
<label for="w1">Where is the place?</label>
<select id="w1"><option value="yes">In Wales</option><option value="no">Not in Wales</option></select>
<label for="w2">Do you take bookings for overnight stays there?</label>
<select id="w2"><option value="yes">Yes, even if only now and then</option><option value="plan">Not yet, but I plan to</option><option value="free">No. Friends or family only, free</option><option value="stopped">Not any more. I have stopped</option></select>
<label for="w3">Who is responsible for the place?</label>
<select id="w3"><option value="me">I am. I own it or rent it</option><option value="shared">I share it with someone else</option><option value="agent">I am an agent for the owner</option></select>
<p class="hint">Sharing covers a husband, wife or partner who runs it with you. Agent covers a management company.</p>
<label for="w4">How long are the bookings?</label>
<select id="w4"><option value="short">31 nights or less, some or all</option><option value="long">Always 32 nights or more</option></select>
<button type="button" id="wgo">Check</button>
<div id="wout" aria-live="polite"></div>
</div>
<h2 id="who">The three tests</h2>
<p>The overview says: "{e(WHQ["responsible"])}" It then says "{e(WHQ["all_apply"])}"</p>
{ul(WA["must_register_if_all"])}
<p>It lists these as types of accommodation that are included:</p>
{ul(WH["types_of_accommodation"])}
<p><b>Even once a year counts.</b> The overview gives the example of someone who advertises her main home on Airbnb once a year for a local event: "{e(WHQ["main_home_once"])}"</p>
<p><b>Even if only some bookings are short.</b> Its other example is a static caravan let in the summer: "{e(WHQ["some_bookings"])}"</p>
<p>And it says you do not have to register if:</p>
{ul(WA["no_need_to_register"])}
<p><b>If you own a caravan on someone else's park and sub-let it.</b> The Welsh Revenue Authority's technical guidance on the levy, in its part on {a("wales_levy_tech_accommodation", "what visitor accommodation is")}, says of privately owned static caravans on a park: "{e(WAQ["lt_sublet"])}" On its examples, an owner who sub-lets a caravan for short stays is the provider for that caravan.</p>
<h2 id="addresses">Count your addresses first</h2>
<p>The register, and the penalties, go by what the official pages call "premises". The Welsh Revenue Authority's {a("wales_fail_register", "page on failing to register")} says: "{e(WAQ["premises"])}"</p>
<ul>
<li><b>Three houses at three addresses are three.</b> "{e(WHQ["three_houses"])}"</li>
<li><b>Two places at one address are one.</b> "{e(WAQ["barn"])}"</li>
<li><b>A site is entered by its address.</b> The guide to the form says: "{e(WHQ["premises_is"])}" Its example is the address of a holiday park with glamping pods and camping pitches.</li>
</ul>
<p><b>One registration or several?</b> "{e(WHQ["same_people"])}" "{e(WHQ["different_people"])}"</p>
<div class="card" id="late-cost">
<h2 style="margin-top:0">What would being late cost?</h2>
<p>Put in the number of addresses you let. This shows the published penalties if they are never registered.</p>
<label for="wn">Addresses you take bookings at</label>
<input type="number" id="wn" min="1" max="500" inputmode="numeric" value="1">
<p class="hint">Several places at one address count as one.</p>
<button type="button" id="wcgo">Work it out</button>
<div id="wcout" aria-live="polite"></div>
</div>
<p>The penalties come in three steps: £{WPEN["first"]} for each address, then £{WPEN["each_day_up_to_30_days"]} a day for each address for up to 30 more days, then a further £{WPEN["after_those_30_days"]:,} for each address. The page says: "{e(WHQ["per_each"])}" So registering some places and missing others still brings a penalty: "{e(WHQ["one_on_time"])}"</p>
<p>The technical guidance says: "{e(WAQ["penalties_from"])}" A penalty can be reviewed, and the guidance says there is no penalty where the Welsh Revenue Authority accepts that there was a reasonable excuse. Our <a href="../wales-visitor-levy-and-register/#register-penalties">Wales guide</a> sets out the examples the guidance gives, and how to ask for a review.</p>
<h2 id="ready">What to have ready</h2>
<p>This list is ours. We put it together from the {a("wales_register", "registration page")} and the Welsh Revenue Authority's {a("wales_how_to_use", "guide to using the service")}. Tick each one off, or print the list.</p>
<div class="card" id="ready-list">
{wr_ready}
<button type="button" id="wprint">Print this page</button>
</div>
<h2 id="provider-type">Which kind of provider are you?</h2>
<p>The form asks this before anything about the place. The guide says: "{e(WHQ["six_types"])}" In our words:</p>
<div class="tablewrap"><table>
<tr><th>Type</th><th>Who it is for</th></tr>
{wr_types}
</table></div>
<p><b>A couple who run a place together.</b> The guide's example is two married, self-employed people who manage the accommodation together. It says: "{e(WHQ["married"])}"</p>
<h2 id="steps">The form, step by step</h2>
<p>These are the steps in the Welsh Revenue Authority's own guide, in our words. The guide points to a video for each one.</p>
<ol>
<li><b>Sign in.</b> The registration page says: "{e(WHQ["one_login"])}" For a new account the {a("wales_how_sign_in", "guide")} says to make sure you use {e(WH["new_one_login_needs"][0])} and have {e(WH["new_one_login_needs"][1])}.</li>
<li><b>Add your own details.</b> The first time you sign in you are asked for your {e(", ".join(WH["first_sign_in_asks"][:2]))} and {e(WH["first_sign_in_asks"][2])}. If you are doing this for a company or an organisation: "{e(WHQ["own_details"])}"</li>
<li><b>Choose the type of provider.</b> See <a href="#provider-type">the six types</a> above. {a("wales_how_provider_type", "The guide")} says you must choose one before you can add the place.</li>
<li><b>Add the provider's details.</b> {a("wales_how_provider_details", "What is asked")} depends on the type. An individual gives a date of birth and a contact address. A company gives its company number and the service fills in the rest. You can add a name you advertise under, and say whether you want updates by email or by post.</li>
<li><b>Add each address.</b> Its address and its name, if it has one. You can add more than one.</li>
<li><b>Add the accommodation at each address.</b> {a("wales_how_accommodation", "The guide")} says you choose the type, then give when in the year it is open, the number of units (its examples are {e(", ".join(WH["units_examples"]))}), their names if they have them, and the most people who can stay in total. {e(WH["hostel_example_in_our_words"])}</li>
<li><b>Check, save and finish.</b> "{e(WHQ["confirmation"])}"</li>
</ol>
<p><b>If you cannot use the online service.</b> The registration page says: "{e(WHQ["helpdesk"])}"</p>
<p><b>You can do it early.</b> The technical guidance says: "{e(WAQ["early_form"])}"</p>
<h2 id="after">After you register</h2>
<ul>
<li><b>You get a number.</b> "{e(WAQ["number"])}" The overview says you can use it to {e(WH["number_can_be_used_to"][0])} and to {e(WH["number_can_be_used_to"][1])}.</li>
<li><b>Some details go on a public register.</b> Our Wales guide lists <a href="../wales-visitor-levy-and-register/#public">what the public can and cannot see</a>.</li>
<li><b>Tell them about changes within {WA["update_within_days"]} days.</b> "{e(WAQ["update_30"])}" In our words, the overview says that includes {e("; ".join(WH["changes_to_report_in_our_words"]))}.</li>
<li><b>A new place goes on before you advertise it.</b> "{e(WHQ["new_cottage"])}"</li>
<li><b>Changes cannot be made online yet.</b> The registration page says: "{e(WAQ["only_registration_now"])}" "{e(WHQ["update_by"])}" "{e(WAQ["updates_next_year"])}"</li>
<li><b>If you stop.</b> Take the place off the register within {WA["update_within_days"]} days after you stop taking bookings and have no more guests staying. Stopping does not clear a penalty: "{e(WHQ["still_pay"])}"</li>
</ul>
<p>In Cardiff there is a levy as well as the register. See <a href="../cardiff-visitor-levy/">our Cardiff page</a>. For the levy rules across Wales, see <a href="../wales-visitor-levy-and-register/">the Wales guide</a>.</p>
<h2 id="not-said">What the pages we read do not say</h2>
<p>These were not on the pages when we read them on {CHECKED}. We have not guessed them.</p>
{ul(WH["pages_do_not_say"])}"""
wr_faq = [
    ("Do I need to register my holiday let in Wales?", f"The Welsh Revenue Authority says you must register if all of these apply: you take bookings for overnight stays in visitor accommodation in Wales, you are responsible for the accommodation, and your bookings are for 31 nights or less. The deadline is {day(WA['register_by'])}, even if your local council does not charge a visitor levy."),
    ("Do I have to register if I only let my home once a year?", "On the Welsh Revenue Authority's own example, yes. Its overview describes someone who advertises her main home on Airbnb once a year for a local event and says that, because this is a booking for 31 nights or less, she must register her main home as visitor accommodation."),
    ("Does it cost anything to register visitor accommodation in Wales?", "No. The Welsh Revenue Authority's overview says registration is free."),
    ("What do I need to register my visitor accommodation in Wales?", "The registration page says you will need contact details such as name, address, phone number, date of birth and email, a company or charity number and a trading name if you have them, the address and name of the accommodation, the types of accommodation you offer, when it is usually open for bookings, the number of rooms or bookable units, and how many people can stay. You sign in with GOV.UK One Login."),
    ("I have several holiday lets. Is that one registration or several?", "The overview says that if the same people or organisations are responsible for each premises, you must include all premises in one registration. If different people or organisations are responsible for different premises, you must register them separately."),
    ("What is the penalty for not registering a holiday let in Wales?", f"The Welsh Revenue Authority says the penalty is £{WPEN['first']} per premises, then £{WPEN['each_day_up_to_30_days']} per premises a day for up to the next 30 days, then a further £{WPEN['after_those_30_days']:,} per premises if you fail to register within those 30 days. That is up to £{WMAX:,} for one address. Its technical guidance says penalties for registration only come into force from {day(WA['register_penalties_from'])} onwards."),
    ("Can my letting agent register for me?", "Yes. The overview says agents or management companies are not responsible for registering, but they can register on your behalf."),
    ("My husband or wife and I run the let together. How do we register?", "The Welsh Revenue Authority's guide to the service gives the example of a married couple who are both self-employed and manage the accommodation together, and says they must register as a partnership. The form calls this provider type shared responsibility or partnership."),
]
guide("register-holiday-let-wales/", "Do I need to register my holiday let in Wales? Checker and steps",
      "Free checker for hosts in Wales: whether you must join the visitor accommodation register by 31 March 2027, what the form asks for, and what being late costs.",
      wr_body, wr_faq, WH["sources"], WREG_JS)

# ---------- Levy calculator ----------
# Works out the amount on one stay from each place's published rate. It does not decide whether a booking counts:
# the booking checker on each place's guide does that. Every line it shows is written from facts.json.
def keep_line(P):
    return None if P.get("host_keeps_percent") is None else P["host_keeps_percent"]


CALC_C = {
    "Edinburgh": {"kind": "pct", "rate": ED["rate_percent"], "cap": ED["night_cap"], "keep": keep_line(ED), "path": "../edinburgh-visitor-levy/",
                  "when": f"Edinburgh's levy has been running since {day(ED['start'])}, for stays booked on or after {day(ED['bookings_from'])}.",
                  "capLine": f"The City of Edinburgh Council's guide says the levy is payable for a maximum of {ED['night_cap']} consecutive nights for each booking, so {ED['night_cap']} nights are charged here.",
                  "extra": []},
    "Glasgow": {"kind": "pct", "rate": GL["rate_percent"], "cap": None, "keep": keep_line(GL), "path": "../glasgow-visitor-levy/",
                "when": f"Glasgow's levy starts on {day(GL['start'])}. It is charged for every night of the stay.", "extra": []},
    "Aberdeen": {"kind": "pct", "rate": AB["rate_percent"], "cap": None, "keep": keep_line(AB), "path": "../aberdeen-visitor-levy/",
                 "when": f"Aberdeen's levy starts on {day(AB['start'])}. It is charged for every night the accommodation is occupied.",
                 "extra": ["The 2.5% is the figure that visitorlevy.scot, the national returns service, gives for Aberdeen. The council's own pages that we read give no figure."]},
    "Stirling": {"kind": "pct", "rate": ST["rate_percent"], "cap": None, "keep": keep_line(ST), "path": "../stirling-visitor-levy/",
                 "when": f"Stirling's levy starts on {day(ST['start'])}. You collect it for every night.",
                 "extra": ["Stirling Council says a guest on one booking of more than 7 nights can apply to the council for a refund after 7 paid nights. That does not change what you collect.",
                           "If you charge VAT: the council says the levy itself is treated as income and so is liable for VAT."]},
    "West Dunbartonshire": {"kind": "pct", "rate": WD["rate_percent"], "cap": None, "keep": keep_line(WD), "path": "../west-dunbartonshire-visitor-levy/",
                            "when": f"West Dunbartonshire's levy starts on {day(WD['start'])} and applies all year round.", "extra": []},
    "Cardiff": {"kind": "pp", "hi": WA["higher_rate_pence"], "lo": WA["lower_rate_pence"], "longStay": WA["long_stay_nights"], "path": "../cardiff-visitor-levy/",
                "when": f"Cardiff's levy starts on {day(CA['start'])}.",
                "longStayLine": CA_P["longStayLine"],
                "extra": ["In Wales the host is the one who owes the levy. The Welsh Government's guide says you can choose to pass the cost on to your guests, but you are still responsible for paying it.",
                          "If you are VAT-registered: Cardiff Council says you must apply standard rate VAT to any amount collected for the levy.",
                          "Which rate? The Welsh Revenue Authority's technical guidance says tent pitches and beds in shared hostel rooms are the lower rate. Glamping pods, pitches for caravans and campervans, and private rooms in hostels are the higher rate."]},
}
CALC_JS = """
var C=__C__;
function $(i){return document.getElementById(i);}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function money(p){return '£'+(p/100).toFixed(2);}
function coin(p){return p<100?p+'p':money(p);}
function plural(n,w,ws){return n+' '+(n===1?w:(ws||w+'s'));}
function show(cls,big,lines,c){var h='<div class="result'+(cls?' '+cls:'')+'"><div class="big">'+esc(big)+'</div><ul>';
  for(var i=0;i<lines.length;i++)h+='<li>'+esc(lines[i])+'</li>';
  h+='</ul>';
  if(c)h+='<p class="hint">This works out the amount only. To see whether a booking counts at all, use the checker on <a href="'+esc(c.path)+'#booking-check">our '+esc($('cp').value)+' guide</a>. The council or government page is the one that counts.</p>';
  $('cout').innerHTML=h+'</div>';}
function pick(){var c=C[$('cp').value];$('pct').hidden=!c||c.kind!=='pct';$('pp').hidden=!c||c.kind!=='pp';$('cout').innerHTML='';}
function calc(){
  var c=C[$('cp').value];
  if(!c){show('warn','Choose a place first',['Pick where the place to stay is.']);return;}
  var n=parseInt($('cn').value,10);
  if(!(n>=1)||n>366){show('warn','Put in the number of nights',['Use a whole number from 1 to 366.']);return;}
  var lines=[c.when],levy;
  if(c.kind==='pct'){
    var price=parseFloat($('pr').value);
    if(!(price>0)||price>100000){show('warn','Put in the price for one night',['Use the price of the accommodation only, before VAT, in pounds.']);return;}
    var nights=c.cap?Math.min(n,c.cap):n;
    levy=Math.round(price*nights*c.rate);
    lines.push(c.rate+'% of '+money(Math.round(price*100))+' a night for '+plural(nights,'night')+' comes to '+money(levy)+'.');
    if(c.cap&&n>c.cap)lines.push(c.capLine);
    if(c.keep){var k=Math.round(levy*c.keep/100);lines.push('You may keep '+money(k)+' ('+c.keep+'% of the levy) towards your costs, and pay over '+money(levy-k)+'.');}
    else lines.push(c.keepLine);
  }else{
    var ad=parseInt($('ad').value,10),ch=parseInt($('ch').value,10);if(isNaN(ch))ch=0;
    if(!(ad>=0)||!(ch>=0)||ad+ch<1||ad+ch>500){show('warn','Put in the number of guests',['Use whole numbers. There must be at least one guest.']);return;}
    if(n>=c.longStay){show('','No levy on this stay',[c.longStayLine],c);return;}
    var low=$('ty').value==='lo',people=low?ad:ad+ch,rate=low?c.lo:c.hi;
    levy=people*n*rate;
    lines.push(coin(rate)+' for each of '+plural(people,'person','people')+' for each of '+plural(n,'night')+' comes to '+money(levy)+'.');
    if(low&&ch>0)lines.push('Children under 18 are not counted at the 75p rate, so only the adults are in the sum.');
    if(!low&&ch>0)lines.push('At the £1.30 rate guests of all ages count, including babies.');
  }
  for(var i=0;i<c.extra.length;i++)lines.push(c.extra[i]);
  lines.push('Amounts are rounded to the nearest penny here. Your return is what counts.');
  show('warn','Levy on this stay: '+money(levy),lines,c);
}
$('cp').addEventListener('change',pick);$('cgo').addEventListener('click',calc);pick();
""".replace("__C__", json.dumps(CALC_C, ensure_ascii=False).replace("</", "<\\/"))
calc_options = "".join(f'<option value="{e(n)}">{e(n)}</option>' for n in CALC_C)


def keep_cell(P):
    k = P.get("host_keeps_percent")
    return "Not given on the pages we read" if k is None else f"{k:g}% of the levy"


calc_rows = "\n".join(f'<tr><td class="n"><a href="{p}">{e(n)}</a></td><td>{e(r)}</td><td>{e(on)}</td><td>{e(nights)}</td><td>{e(keep)}</td></tr>' for n, p, r, on, nights, keep in [
    ("Edinburgh", "../edinburgh-visitor-levy/", "5%", "The accommodation price, before VAT", "At most 5 nights in a row for each booking", keep_cell(ED)),
    ("Glasgow", "../glasgow-visitor-levy/", "5%", "The accommodation price, before VAT", "Every night", keep_cell(GL)),
    ("Aberdeen", "../aberdeen-visitor-levy/", "7%", "The accommodation cost, before VAT", "Every night", keep_cell(AB)),
    ("Stirling", "../stirling-visitor-levy/", "3%", "The price before VAT", "Every night. Guests can claim back after 7 paid nights", keep_cell(ST)),
    ("West Dunbartonshire", "../west-dunbartonshire-visitor-levy/", "5%", "The price before VAT", "No limit given", keep_cell(WD)),
    ("Cardiff", "../cardiff-visitor-levy/", "£1.30 or 75p", "Each person, each night", "None on stays of 32 nights or more from one booking", "Not a percentage scheme"),
])
calc_body = f"""<h1>Visitor levy calculator for hosts</h1>
<p class="lead">Work out the visitor levy on one stay in Edinburgh, Glasgow, Aberdeen, Stirling, West Dunbartonshire or Cardiff, using the rate on that council's own page. It is free, and nothing you type leaves your phone or computer.</p>
<div class="card" id="calc">
<label for="cp" style="margin-top:0">Where is the place to stay?</label>
<select id="cp"><option value="">Choose a place</option>{calc_options}</select>
<div id="pct">
<label for="pr">Price of the accommodation for one night, before VAT (£)</label>
<input type="number" id="pr" min="0" step="0.01" inputmode="decimal" placeholder="For example 120">
<span class="hint">Leave out meals, drinks, parking and other extras.</span>
</div>
<div id="pp" hidden>
<label for="ty">Type of place</label>
<select id="ty"><option value="hi">Hotel, B&amp;B, guest house, self-catering let, caravan, glamping or anything else</option><option value="lo">A tent on a camping pitch, or a shared room in a hostel, bunkhouse, bothy or dormitory</option></select>
<label for="ad">Adults (18 and over)</label>
<input type="number" id="ad" min="0" max="500" inputmode="numeric" value="2">
<label for="ch">Children under 18</label>
<input type="number" id="ch" min="0" max="500" inputmode="numeric" value="0">
</div>
<label for="cn">Number of nights</label>
<input type="number" id="cn" min="1" max="366" inputmode="numeric" value="2">
<button type="button" id="cgo">Work out the levy</button>
<div id="cout" aria-live="polite"></div>
</div>
<div class="note"><b>The calculator works out the amount, not whether a booking counts.</b> Each place has a cut-off day for bookings. Use the "Does this booking count?" checker on that place's guide first.</div>
<h2 id="how">How the sum works in each place</h2>
<div class="tablewrap"><table>
<tr><th>Place</th><th>Rate</th><th>Charged on</th><th>Nights</th><th>What the host keeps</th></tr>
{calc_rows}
</table></div>
<p>Each figure is from that council's or government's own page, read on {CHECKED}. The guide for each place quotes the wording and links to the page.</p>
<h2 id="scotland">Scotland: a percentage of the price</h2>
<p>In the five Scottish schemes we have read, the levy is a percentage of the price of the accommodation before VAT.</p>
{says("The City of Edinburgh Council's guide says", EQ["rate"])}
{says("Glasgow City Council says", GQ["rate"])}
{says("Aberdeen City Council says", AQ["every_night"])}
{says("Stirling Council says", SQ["rate"])}
<p>West Dunbartonshire Council says: "{e(WQ["rate"])}" and "{e(WQ["before_vat"])}".</p>
<p><b>Leave the extras out.</b> Each council says the levy is on the accommodation only. Meals, drinks, parking charged separately and transport are not part of the sum. Our page on <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a> covers breakfast inside the rate, cleaning and commission.</p>
<p><b>Stirling's own example:</b> "{e(SQ["keep_example"])}"</p>
<h2 id="wales">Wales: an amount for each person for each night</h2>
<p>Wales does not use a percentage. {WG}: "{e(WAQ["two_rates"])}"</p>
<ul>
<li>"{e(WAQ["higher_rate"].rstrip(":"))}" hotels, B&amp;Bs, guest houses, self-catering lets and most other places.</li>
<li>"{e(WAQ["lower_rate"].rstrip(":"))}" a tent on a camping pitch, or a shared room in a hostel, bunkhouse, bothy or dormitory.</li>
</ul>
<p>So far only Cardiff will charge it, from {day(CA["start"])}. And in Wales it is the host who owes the levy: "{e(WAQ["pass_on"])}"</p>
<h2 id="vat">VAT</h2>
<p>The Scottish rates are worked out on the price before VAT. What happens to VAT on the levy itself is a separate question:</p>
<ul>
<li>Stirling Council says: "{e(SQ["rate"].split(". ", 1)[1])}"</li>
<li>Cardiff Council says: "{e(CQ["vat"])}"</li>
</ul>
<p>{SCOT_VAT_NOTE} Our page on <a href="../vat-and-the-visitor-levy/">VAT and the visitor levy</a> has every official line, the councils' worked examples and a sum for hosts near the VAT threshold.</p>"""
calc_faq = [
    ("How do I work out the visitor levy on a booking in Scotland?", "Take the price of the accommodation only, before VAT, and multiply it by the council's rate: 5% in Edinburgh, 5% in Glasgow from 25 January 2027, 7% in Aberdeen from 1 April 2027, 3% in Stirling from 14 June 2027 and 5% in West Dunbartonshire from 1 July 2027. In Edinburgh the levy is payable for a maximum of 5 consecutive nights for each booking."),
    ("Is the levy worked out on the price with VAT or without?", "Without. Edinburgh and Glasgow say their levy is charged net of VAT, and Aberdeen, Stirling and West Dunbartonshire say it is charged before VAT."),
    ("How is the visitor levy worked out in Wales?", "It is a fixed amount for each person for each night: £1.30 for guests of all ages in most accommodation, and 75 pence for adults staying in a tent on a camping pitch or a shared room in a hostel, bunkhouse, bothy or dormitory. So far only Cardiff will charge it, from 1 April 2027."),
    ("Can I keep part of the levy for my costs?", f"In Scotland, yes: 2% of the levy in Edinburgh, 1.5% in Glasgow, 3% in Stirling, 1.5% in West Dunbartonshire and 2.5% in Aberdeen. Aberdeen's figure comes from visitorlevy.scot, the national returns service. The council's own pages did not give one on {CHECKED}."),
    ("Does the levy apply to meals, parking or other extras?", "No. Each of the five Scottish councils says the levy is on the accommodation only. Aberdeen, for example, says it will not apply to extras such as meals, drinks, parking or transport."),
    ("Does the calculator tell me whether a booking counts?", "No. It works out the amount only. Each place has a day from which bookings count, so use the booking checker on that place's guide first."),
]
guide("visitor-levy-calculator/", "Visitor levy calculator for hosts: Edinburgh, Glasgow, Aberdeen, Stirling, Cardiff",
      "Free visitor levy calculator for holiday let hosts. Put in the nightly price and the nights (or the guests, in Wales) and see the levy, using each council's own published rate.",
      calc_body, calc_faq, ["edin_guide", "glasgow_main", "aberdeen_main", "stirling_details", "stirling_providers", "wdc_main", "wales_how_much", "cardiff_council"], CALC_JS)

# ---------- Home: the lookup ----------
SC = facts["scotland_overall"]
ND = facts["not_decided"]
EN = facts["england"]


def place_row(name, path, P, rate, cap, started=False):
    return {"name": name, "path": path, "rate": rate, "start": day(P["start"]), "from": day(P["bookings_from"]), "cap": cap, "started": started}


PLACES = [
    place_row("Edinburgh", "edinburgh-visitor-levy/", ED, "5% before VAT", "5 nights in a row", True),
    place_row("Glasgow", "glasgow-visitor-levy/", GL, "5% before VAT", "No limit"),
    place_row("Aberdeen", "aberdeen-visitor-levy/", AB, "7% before VAT", "No limit"),
    place_row("Stirling", "stirling-visitor-levy/", ST, "3% before VAT", "No limit for the host. Guests can claim back after 7 paid nights"),
    place_row("West Dunbartonshire", "west-dunbartonshire-visitor-levy/", WD, "5% before VAT", "None given"),
    place_row("Cardiff", "cardiff-visitor-levy/", CA, "£1.30 a person a night (75p in tents and shared hostel rooms)", "No levy on stays of 32 nights or more"),
]
LOOK = {}
for p in PLACES:
    LOOK[p["name"]] = {
        "cls": "warn", "big": ("Yes. " + p["name"] + " has a visitor levy" if p["started"] else "Yes. " + p["name"] + "'s visitor levy starts on " + p["start"]),
        "lines": ["Rate: " + p["rate"] + ".", ("Started on " if p["started"] else "Starts on ") + p["start"] + ".",
                  "Bookings count if they were made on or after " + p["from"] + ".", "Limit on nights: " + p["cap"] + "."],
        "link": p["path"], "linkText": "Read the " + p["name"] + " guide and check a booking"}
LOOK["Highland"] = {"cls": "", "big": "Not decided", "lines": [
    "Highland Council is consulting until 10 December 2026 on a levy of a fixed amount for each room for each night.",
    "The council says no decision has been made, and that councillors will consider the scheme in January 2027.",
    "If they go ahead, the council says 18 months must pass before a levy could begin."], "link": "highland-visitor-levy/", "linkText": "Read the Highland guide"}
LOOK["Falkirk"] = {"cls": "", "big": "Not decided. A draft scheme of 5% has been consulted on", "lines": [
    "Falkirk Council's consultation on a draft scheme closed on 25 November 2026.",
    "The draft is 5% of the charge for the accommodation, all year, with no limit on nights. The host would keep 2%.",
    "The council says no final decision has been made, and that it expects to consider the responses in January 2027.",
    "The draft says the earliest a levy could start is July 2028."], "link": "falkirk-visitor-levy/", "linkText": "Read the Falkirk guide"}
LOOK["Dundee"] = {"cls": "", "big": "Not decided. Two options have been consulted on", "lines": [
    "Dundee City Council's consultation closed on 27 November 2026. It asked about two options: 5% of the room price, or £5 a room a night.",
    "Under both, only the first 7 nights of a stay would be charged, and the host would keep 2%.",
    "The council's papers say no decision has been taken, and that the earliest a levy could apply is 2028/29."], "link": "dundee-visitor-levy/", "linkText": "Read the Dundee guide"}
# Eight more Scottish councils, named on VisitScotland's page as having published information on a levy.
# None has an agreed levy. Each answer is what that council's own page said when it was read (early_councils in facts.json).
EC = facts["early_councils"]
assert EC["order"] == SC["early_engagement_on_visitscotland"]
EARLY = [EC[n]["shown"] for n in EC["order"]]
for _n in EC["order"]:
    _c = EC[_n]
    # Anything shown in quotation marks must be wording held under that council's quotes.
    for _l in _c["lines"]:
        for _said in re.findall(r'"([^"]+)"', _l):
            assert any(_said in _q for _q in _c["quotes"].values()), (_n, _said)
    LOOK[_c["shown"]] = {"cls": "", "big": _c["big"], "lines": _c["lines"], "link": _c.get("guide") or SOURCES[_c["source"]]["url"],
                         "linkText": "Read our guide to what is proposed" if _c.get("guide") else ("The page we read on " + CHECKED if SOURCES[_c["source"]]["page_date"].startswith("no date") else "The page we read, dated " + SOURCES[_c["source"]]["page_date"])}
# Four more Scottish councils that are on none of VisitScotland's lists. Each answer is what that council's own page said
# when it was read (other_councils in facts.json). Two of them have a guide of their own.
OC = facts["other_councils"]
OTHER_SCOT = [OC[n]["shown"] for n in OC["order"]]
assert not set(OC["order"]) & set(SC["approved_schemes_on_visitscotland"] + SC["consultations_on_visitscotland"] + SC["early_engagement_on_visitscotland"])
for _n in OC["order"]:
    _c = OC[_n]
    for _l in _c["lines"]:
        for _said in re.findall(r'"([^"]+)"', _l):
            assert any(_said in _q for _q in _c["quotes"].values()), (_n, _said)
    LOOK[_c["shown"]] = {"cls": "", "big": _c["big"], "lines": _c["lines"], "link": _c.get("guide") or SOURCES[_c["source"]]["url"],
                         "linkText": "Read our guide to what is proposed" if _c.get("guide") else ("The page we read on " + CHECKED if SOURCES[_c["source"]]["page_date"].startswith("no date") else "The page we read, dated " + SOURCES[_c["source"]]["page_date"])}
# Welsh councils other than Cardiff that have said something on their own pages (wales_councils in facts.json). None has an agreed levy.
WC = facts["wales_councils"]
WELSH = [WC[n]["shown"] for n in WC["order"]]
for _n in WC["order"]:
    _c = WC[_n]
    for _l in _c["lines"]:
        for _said in re.findall(r'"([^"]+)"', _l):
            assert any(_said in _q for _q in _c["quotes"].values()), (_n, _said)
    LOOK[_c["shown"]] = {"cls": "", "big": _c["big"], "lines": _c["lines"], "link": "wales-visitor-levy-council-by-council/#" + _c["id"],
                         "linkText": "Wales, council by council"}
LOOK["Somewhere else in Scotland"] = {"cls": "", "big": "No approved levy on the national list", "lines": [
    "VisitScotland's list of approved schemes (last updated 9 September 2026) has five councils: Aberdeen, Edinburgh, Glasgow, Stirling and West Dunbartonshire.",
    "We have not read a levy page from your council, so we cannot say whether it is looking at one.",
    "The Scottish Government says a council must allow at least 18 months between announcing a new scheme and it coming into force.",
    "Councils can decide at any time, so check your own council's website too."], "link": "", "linkText": ""}
LOOK["Somewhere else in Wales"] = {"cls": "warn", "big": "No levy, but you must register by 31 March 2027", "lines": [
    "On 1 December 2026 the Welsh Government listed Cardiff as the only council that will charge a levy, and no councils consulting.",
    "We have not read a levy page from your council. A council must publish a notice at least 12 months before a levy starts.",
    "Every host in Wales must still register their visitor accommodation by 31 March 2027, even where no levy is charged."],
    "link": "register-holiday-let-wales/", "linkText": "Check whether you must register"}
LOOK["England"] = {"cls": "", "big": "No visitor levy law yet. One is planned", "lines": [
    "The UK government said in September 2026 that it intends to pass a law giving mayoral and foundation strategic authorities the power to charge an overnight visitor levy.",
    "It would be a percentage of the accommodation cost, and the host would be the one who owes it.",
    "The government's response gives no start date and no rate. Each authority would decide.",
    "A national register for short-term lets is also planned. GOV.UK says it is expected to begin in March 2027."], "link": "england-visitor-levy-and-register/", "linkText": "Read the England guide"}
ORDER = ["Edinburgh", "Glasgow", "Aberdeen", "Stirling", "West Dunbartonshire", "Highland", "Falkirk", "Dundee"] + OTHER_SCOT + EARLY + ["Somewhere else in Scotland",
         "Cardiff"] + WELSH + ["Somewhere else in Wales", "England"]
assert set(ORDER) == set(LOOK)
LOOK_JS = """
var L=__L__;
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function look(){var v=document.getElementById('place').value,o=document.getElementById('lout');if(!L[v]){o.innerHTML='';return;}
  var r=L[v],h='<div class="result'+(r.cls?' '+r.cls:'')+'"><div class="big">'+esc(r.big)+'</div><ul>';
  for(var i=0;i<r.lines.length;i++)h+='<li>'+esc(r.lines[i])+'</li>';
  h+='</ul>'+(r.link?'<p><a href="'+esc(r.link)+'">'+esc(r.linkText)+'</a></p>':'')+'</div>';o.innerHTML=h;}
document.getElementById('place').addEventListener('change',look);
""".replace("__L__", json.dumps(LOOK, ensure_ascii=False).replace("</", "<\\/"))
options = "".join(f'<option value="{e(n)}">{e(n)}</option>' for n in ORDER)
cards = "\n".join(f'<a href="{p["path"]}"><b>{e(p["name"])}</b>{e(p["rate"])}. {"Started" if p["started"] else "Starts"} {e(p["start"])}.</a>' for p in PLACES)
rows = "\n".join(f'<tr><td class="n"><a href="{p["path"]}">{e(p["name"])}</a></td><td>{e(p["rate"])}</td><td>{e(p["start"])}</td><td>{e(p["from"])}</td><td>{e(p["cap"])}</td></tr>' for p in PLACES)
HQ = ND["highland"]["quotes"]
home = f"""<h1>Does my place charge a visitor levy?</h1>
<p class="lead">A free, plain guide for people who let a holiday home, a room, a B&amp;B or any other place to stay in the UK. Pick your area to see whether a visitor levy applies, when it starts, and which bookings already count. A visitor levy is the charge many people call a tourist tax.</p>
<div class="card" id="lookup">
<label for="place" style="margin-top:0">Where is your place to stay?</label>
<select id="place"><option value="">Choose an area</option>{options}</select>
<div id="lout" aria-live="polite"></div>
</div>
<div class="note"><b>Bookings count before the levy starts.</b> In Glasgow, Aberdeen, West Dunbartonshire and Cardiff, bookings being taken now for stays after the start day are already inside the levy. Check your prices before you take the next one.</div>
<h2 id="places">Places with a visitor levy</h2>
<div class="tools">
{cards}
<a href="scotland-tourist-tax-visitor-levy-by-council/"><b>All of Scotland</b>The five agreed schemes side by side, the six proposals, and what the law says.</a>
<a href="wales-visitor-levy-and-register/"><b>All of Wales</b>Every host must register by {day(WA["register_by"])}, levy or not.</a>
</div>
<h2 id="not-decided">Places that have not decided</h2>
<div class="tools">
<a href="highland-visitor-levy/"><b>Highland</b>Not decided. A levy of £5 or £2 a room a night is proposed. Have your say by 10 December 2026.</a>
<a href="falkirk-visitor-levy/"><b>Falkirk</b>Not decided. A draft scheme of 5% has been consulted on. Councillors are due to decide early in 2027.</a>
<a href="dundee-visitor-levy/"><b>Dundee</b>Not decided. The council consulted on 5% or £5 a room a night, for the first 7 nights.</a>
<a href="fife-visitor-levy/"><b>Fife</b>Not decided. A draft scheme of £3, £4 or £5 a unit a night is going out to consultation.</a>
<a href="argyll-and-bute-visitor-levy/"><b>Argyll and Bute</b>Not decided. £5 a room a night is proposed. The council is due to look at the consultation findings on 17 December.</a>
<a href="perth-and-kinross-visitor-levy/"><b>Perth and Kinross</b>Not decided. A fixed amount for each night has been consulted on, with £4 as the starting point. A report is due in December 2026.</a>
<a href="wales-visitor-levy-council-by-council/"><b>Wales, council by council</b>Only Cardiff has agreed a levy. What Anglesey, Conwy, Gwynedd, Pembrokeshire and Powys have said, and how much warning a council must give.</a>
<a href="england-visitor-levy-and-register/"><b>England</b>No levy yet. A levy and a register for short-term lets are both planned.</a>
<a href="tourist-tax-england-manchester-liverpool/"><b>Manchester, Liverpool and four no votes</b>The £1 and £2 a night charges some hotels add, which people call a tourist tax, and the votes against one in Cambridge, Nottingham, Harrogate and Chester.</a>
</div>
<h2 id="tools">Free tools</h2>
<div class="tools">
<a href="visitor-levy-calculator/"><b>Levy calculator</b>Put in the nightly price and the nights, and see the levy on one stay.</a>
<a href="visitor-levy-wording-for-hosts/"><b>Wording to copy</b>Pick your place and get ready-made lines for your listing, your booking confirmation and your receipt.</a>
<a href="register-holiday-let-wales/"><b>Wales register checker</b>Do you have to register? Four questions, the form step by step, and what being late costs.</a>
<a href="visitor-levy-dates/"><b>Dates for your diary</b>Every start day and return date in order, with a calendar file for your phone.</a>
</div>
<h2 id="guides">Guides for every host</h2>
<div class="tools">
<a href="showing-the-visitor-levy-in-your-prices/"><b>Showing the levy in your prices</b>What the price a guest sees must include, on your site, on booking sites and on the bill.</a>
<a href="what-the-visitor-levy-is-charged-on/"><b>What the levy is charged on</b>Breakfast, cleaning, parking, extras and commission: what counts in the price, with a sum for a rate that includes breakfast.</a>
<a href="vat-and-the-visitor-levy/"><b>VAT and the levy</b>Is there VAT on the levy, and can the levy push a small host over the £90,000 VAT threshold? The official wording, the councils' examples and a sum.</a>
<a href="airbnb-booking-com-vrbo-visitor-levy/"><b>Airbnb, Booking.com and Vrbo</b>What each company's own help page says it does about the levy, and what you must still do yourself.</a>
<a href="visitor-levy-exemptions-and-refunds/"><b>Exemptions and refunds</b>Who does not pay, who pays first and claims it back, place by place.</a>
<a href="visitor-levy-long-stays-and-night-limits/"><b>Long stays and limits on nights</b>Where the levy stops after a number of nights, where it runs for the whole stay, and the 31-night rule in Wales.</a>
<a href="visitor-levy-cancellations-no-shows-and-refunds/"><b>Cancellations, no-shows and refusals</b>What happens to the levy when a booking is cancelled, a guest does not turn up, or a guest will not pay it.</a>
<a href="registering-for-the-visitor-levy/"><b>Registering, place by place</b>Where a host signs up, when each council opens registration, which sign-in to use and what happens next.</a>
<a href="visitor-levy-records-and-returns/"><b>Records and returns</b>What to keep, how long, and when each return is due. With a free record sheet.</a>
<a href="visitor-levy-penalties/"><b>Penalties, place by place</b>What each council and the Welsh Revenue Authority say happens if you register late, miss a return or get the levy wrong.</a>
<a href="visitor-levy-campsites-caravans-glamping-hostels/"><b>Campsites, caravan parks, glamping and hostels</b>Which kinds of place each levy covers, the lower Welsh rate for tents and shared rooms, and what is said about seasonal pitches and motorhomes.</a>
<a href="visitor-levy-explained-for-guests/"><b>A page for your guests</b>Send it to a guest who asks why the levy is on the bill and whether they can claim it back.</a>
<a href="visitor-levy-latest-changes/"><b>What has changed</b>The newest news from the councils and governments, with dates.</a>
</div>
<h2 id="table">Side by side</h2>
<div class="tablewrap"><table>
<tr><th>Place</th><th>Rate</th><th>Start</th><th>Bookings count from</th><th>Limit on nights</th></tr>
{rows}
</table></div>
<p>Each figure is from that council's or government's own page, read on {CHECKED}. The guide for each place links to the pages.</p>
<h2 id="deciding">Places still deciding: where each one has got to</h2>
<ul>
<li><b>Highland:</b> consulting until 10 December 2026 on a fixed amount for each room for each night. Highland Council says: "{e(HQ["no_decision"])}" Its latest news page says councillors will consider the scheme in January 2027. See <a href="highland-visitor-levy/">our Highland page</a>.</li>
<li><b>Falkirk:</b> the consultation on a draft scheme closed on 25 November 2026. Falkirk Council says: "{e(ND["falkirk"]["quotes"]["no_decision"])}" The draft is 5%. See <a href="falkirk-visitor-levy/">our Falkirk page</a>.</li>
<li><b>Dundee:</b> consulted until 27 November 2026 on two options, 5% of the room price or £5 a room a night. Dundee City Council said in June 2026: "{e(ND["dundee"]["quotes"]["not_before"])}" See <a href="dundee-visitor-levy/">our Dundee page</a>.</li>
<li><b>Fife:</b> not decided. Fife's page for tourism businesses says: "{e(EC["Fife"]["quotes"]["agreed"])}" The draft uses a fixed amount for each night. The page also says: "{e(EC["Fife"]["quotes"]["earliest"])}" See <a href="fife-visitor-levy/">our Fife page</a>.</li>
<li><b>Argyll and Bute:</b> the consultation on a draft scheme closed on 5 October 2026. The council's report says: "{e(ND["argyll_and_bute"]["quotes"]["rate"])}". Its questions and answers say: "{e(ND["argyll_and_bute"]["quotes"]["no_decision"])}" The findings are due at a meeting of the council on 17 December. See <a href="argyll-and-bute-visitor-levy/">our Argyll and Bute page</a>.</li>
<li><b>Perth and Kinross:</b> the consultation on a draft scheme closed on 11 November 2026. The draft is a fixed amount for each night, with £4 as the starting point. The council's page says: "{e(ND["perth_and_kinross"]["quotes"]["no_decision"])}" A report is due to go to councillors in December 2026. See <a href="perth-and-kinross-visitor-levy/">our Perth and Kinross page</a>.</li>
<li><b>East Lothian and Shetland:</b> neither had agreed a levy on the pages we read. East Lothian's council consulted on a draft scheme of 5%, and in October 2026 agreed to an independent review before deciding. Shetland's page says the council has not decided. Pick either in the box at the top of this page to see what its own page said.</li>
<li><b>Seven more Scottish councils:</b> VisitScotland's page (last updated 9 September 2026) also names Aberdeenshire, Comhairle nan Eilean Siar (Western Isles), Dumfries and Galloway, East Ayrshire, Moray, Orkney and South Ayrshire as councils that have published information on a levy. None has agreed one. Orkney's own page says its councillors decided in September 2025 not to bring one in for now, and the Western Isles council says it has paused its work on one. Pick a council in the box at the top of this page to see what its own page said.</li>
<li><b>England:</b> no levy law yet. The UK government says: "{e(EN["quotes"]["intention"])}" Its response to the consultation gives no start date. A register for short-term lets is planned too. See <a href="england-visitor-levy-and-register/">our England page</a>.</li>
</ul>
<h2 id="how">How a levy comes in</h2>
<p><b>Scotland.</b> Each council decides for itself. The Scottish Government says: "{e(SC["quotes"]["notice_18_months"])}" Hosts report and pay through one national service, visitorlevy.scot.</p>
<p><b>Wales.</b> Each council decides, and the levy is a fixed amount for each person for each night. Hosts in every part of Wales must join a national register by {day(WA["register_by"])}. The Welsh Government's guide says: "{e(WAQ["six_months"])}"</p>
<h2>Who is this for?</h2>
<p>People who let a holiday cottage, a flat, a spare room, a B&amp;B, a guest house, a glamping pod or a pitch, and want to know what a visitor levy means for their prices and paperwork. It is written for small hosts, not for hotel chains.</p>
<p>Let a home to long-term tenants in England too? Our sister site <a href="https://fairnoticecheck.co.uk/">Fair Notice</a> has free checkers for eviction notices and rent increases. Employ staff? <a href="https://jobrightscheck.co.uk/">Job Rights Check</a> has a free checker for the unfair dismissal rule that changes on 1 January 2027.</p>
<h2 id="sources">Official pages this page is based on</h2>
<p>All read on {CHECKED}: {a("visitscotland", "VisitScotland's page on the visitor levy")}, the {a("govscot_policy", "Scottish Government's page")}, the {a("wales_steps", "Welsh Government's guide for accommodation providers")}, {a("highland_news_extended", "Highland Council")}, {a("falkirk_news", "Falkirk Council")}, {a("dundee_news", "Dundee City Council")} and the {a("eng_consultation", "UK government's page on a visitor levy in England")}. Each place's guide lists that council's own pages. For the eight councils that VisitScotland names as having published information on a levy, the page we read is linked under each answer in the box at the top: {", ".join(a(EC[n]["source"], EC[n]["shown"]) for n in EC["order"])}.</p>
"""
page("", "Does my place charge a visitor levy? Free lookup for UK holiday let hosts",
     "Free plain-English lookup for UK holiday let hosts: see whether your area has a visitor levy, the rate, the start day and which bookings already count. Edinburgh, Glasgow, Aberdeen, Stirling, Cardiff and more.",
     home, 0, "<script>\n" + LOOK_JS + "</script>")

# ---------- Highland: a proposal, not a levy ----------
# Nothing is decided in Highland. Every line says "proposed" or "would". The small sum on the page uses the proposed amounts only.
HL = ND["highland"]
HLQ = HL["quotes"]
HC = "Highland Council says"
HL_JS = """
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function hsum(){
  var r=parseInt(document.getElementById('hr').value,10),n=parseInt(document.getElementById('hn').value,10),t=+document.getElementById('ht').value,o=document.getElementById('hout');
  if(!(r>=1)||r>500||!(n>=1)||n>366){o.innerHTML='<div class="result warn"><div class="big">Put in the rooms and the nights</div><ul><li>Use whole numbers, 1 or more.</li></ul></div>';return;}
  var total=r*n*t,keep=Math.round(total*__KEEP__)/100;
  o.innerHTML='<div class="result"><div class="big">Under the proposal: £'+total.toFixed(2)+'</div><ul>'
   +'<li>£'+t+' for each of '+r+(r===1?' room or area':' rooms or areas')+' for each of '+n+(n===1?' night':' nights')+'.</li>'
   +'<li>The proposal would let the host keep 5% of that, £'+keep.toFixed(2)+', towards the cost of collecting it.</li>'
   +'<li>The proposal leaves out December, January and February, so a stay in those months would have no levy.</li>'
   +'<li>This is a proposal only. No levy has been agreed in Highland, and the amounts could change.</li></ul></div>';
}
document.getElementById('hgo').addEventListener('click',hsum);
""".replace("__KEEP__", str(HL["host_keeps_percent_proposed"]))
# The council's own one-line rating for each part of its impact paper, word for word.
HL_RATINGS = "".join('<li><b>' + e(name) + ':</b> "' + e(HLQ[key]) + '"</li>\n' for name, key in HL["impact_statement"]["ratings"])
hl_body = f"""<h1>Highland visitor levy: what is proposed, and how to have your say</h1>
<p class="lead">There is no visitor levy in the Highlands, and none has been agreed. Highland Council is consulting on one until {day(HL["consultation_closes"])}. This page sets out what the council's own pages and its consultation papers said about the proposal on {CHECKED}.</p>
{facts_dl([("Decided?", "No. Consultation open"), ("Consultation closes", "Thursday " + day(HL["consultation_closes"]) + ", at " + HL["closes_at"]), ("Proposed amount", "£5 or £2 for each room or area, each night"), ("Months proposed", "Nine: March to November"), ("Councillors consider it", "January 2027"), ("Earliest start", "Summer 2028, the draft says")])}
<div class="note"><b>If you let a place to stay in the Highlands, this is the time to respond.</b> The consultation is open until Thursday {day(HL["consultation_closes"])}. {HC} "{e(HLQ["how"])}". That is the council's own site at <a href="{e(HL["engage_address"])}" rel="noopener">engage.highland.gov.uk</a>.</div>
<h2 id="decided">Has anything been decided?</h2>
{says(HC, HLQ["no_decision"])}
<h2 id="amounts">What is proposed</h2>
<p>The proposal is a fixed amount, not a percentage. The council describes it as "{e(HLQ["basis"])}".</p>
<ul>
<li><b>£5 a night:</b> "{e(HLQ["high_full"])}"</li>
<li><b>£2 a night:</b> "{e(HLQ["low"])}"</li>
<li><b>Nine months of the year:</b> "{e(HLQ["months"])}"</li>
<li><b>Everywhere in Highland:</b> "{e(HLQ["area"])}"</li>
<li><b>What a host would keep:</b> "{e(HLQ["keep"])}"</li>
</ul>
<p>That is a different design from the schemes agreed so far in Scotland, which are a percentage of the price: 5% in Edinburgh, Glasgow and West Dunbartonshire, 7% in Aberdeen and 3% in Stirling. See <a href="../#table">the side-by-side table</a>.</p>
<div class="card" id="highland-sum">
<h2 style="margin-top:0">What would the proposal add to a stay?</h2>
<p>This uses the proposed amounts. Nothing is charged today.</p>
<label for="ht">Type of place</label>
<select id="ht"><option value="5">Hotel, guest house, B&amp;B, room in a house, short-term let or similar (£5)</option><option value="2">Hostel, campsite or caravan park (£2)</option></select>
<p class="hint">Hostels: the council's page says £2, but the draft scheme names only campsites and caravan parks at £2. See <a href="#hostels">hostels</a> below.</p>
<label for="hr">Rooms or areas let</label>
<input type="number" id="hr" min="1" max="500" inputmode="numeric" value="1">
<p class="hint">A whole house or cottage let to one party would count as 1, the council's questions and answers say.</p>
<label for="hn">Number of nights</label>
<input type="number" id="hn" min="1" max="366" inputmode="numeric" value="3">
<button type="button" id="hgo">Work it out</button>
<div id="hout" aria-live="polite"></div>
</div>
<h2 id="papers">What the consultation papers add</h2>
<p>The council's consultation page links to a 16-page draft scheme and a set of questions and answers. The cover of the questions and answers says the document "{e(HLQ["faq_cover"])}" We read both in full on {CHECKED}. They are proposals, like everything else on this page.</p>
<h3 id="counted">How rooms would be counted</h3>
{says("The questions and answers say", HLQ["unit"])}
<p>They give two examples. "{e(HLQ["five_bedroom"])}", they say, "{e(HLQ["five_bedroom_unless"])}" They add that "{e(HLQ["five_rooms"].rstrip(","))}".</p>
<p>{e(HL["counted_in_our_words"][2])}</p>
<h3 id="hostels">Hostels: the papers do not agree</h3>
<p>The draft scheme says: "{e(HLQ["draft_rate"])}" It does not name hostels at £2.</p>
<p>The council's own levy page says: "{e(HLQ["low"])}" The questions and answers say the same: "{e(HLQ["faq_low"])}".</p>
<p>If you run a hostel, this is worth raising in your answer to the consultation, so that whatever is agreed is clear.</p>
<h3 id="motorhomes">Motorhomes and cruise ships</h3>
{says("The questions and answers say", HLQ["motorhomes"])}
<p>They also say "{e(HLQ["not_included"])}", and that "{e(HLQ["no_powers"])}".</p>
<h3 id="exempt">Who would not pay</h3>
<p>In our words, from the draft scheme and the questions and answers:</p>
{ul(HL["not_liable_in_our_words"])}
<p>The draft says "{e(HLQ["reimburse"])}" On that wording, the guest would pay the host as usual and then claim from the council.</p>
<p>There would be no separate exemption for people travelling for medical treatment. In its place, the draft says, "{e(HLQ["nhs"])}".</p>
<h3 id="host">What a host would have to do</h3>
{ul(HL["host_would_do_in_our_words"])}
<p>The draft says "{e(HLQ["collect"])}" and "{e(HLQ["keep_max"])}" The questions and answers list "{e(HLQ["returns"])}" among the things a host would do on the national online service: "{e(HLQ["platform"])}".</p>
<p><b>Small businesses would be included.</b> The draft says: "{e(HLQ["small"])}"</p>
<p><b>Bookings taken before a start day.</b> No rule has been written. The questions and answers say only that councils must give hosts clear information, "{e(HLQ["forward"].rstrip(","))}".</p>
<p><b>Reviews.</b> The draft says: "{e(HLQ["review"])}".</p>
<h2 id="when">When it could start</h2>
<p>No start day has been given. The draft scheme says: "{e(HLQ["summer_2028"])}" Two things would have to happen first.</p>
<ul>
<li><b>Councillors decide.</b> "{e(HLQ["january"])}"</li>
<li><b>Then 18 months.</b> "{e(HLQ["eighteen_months"])}"</li>
</ul>
<p>Our own count, not the council's: if councillors agreed a scheme in January 2027, 18 months later is July 2028. That fits the draft's "by Summer 2028". It may also never come in at all.</p>
<h2 id="impact">What the council's own impact paper says</h2>
<p>The consultation papers include a 15-page council paper called {a("highland_impact_statement", "Impact Assessment and Evidence Statement for Statutory Consultation")}. Its cover is dated 2026, with no day or month. We read it twice on {CHECKED}. It is the council's own paper. It is <b>not</b> the independent economic report the council published in November, which is <a href="#economic-report">set out below</a>.</p>
<h3 id="impact-money">How much it would raise</h3>
<p>The paper says the proposal, "{e(HLQ["impact_nine"])}", "{e(HLQ["impact_net"])}". Its table of total revenue gives £{HL["impact_statement"]["table_3_total_revenue_gbp"]:,} for each of the years {HL["impact_statement"]["table_3_years"][0]}, {HL["impact_statement"]["table_3_years"][1]} and {HL["impact_statement"]["table_3_years"][2]}.</p>
<p>That is after an allowance. The paper says "{e(HLQ["impact_fifteen"])}" to cover the 5% hosts would keep, money paid back to people who are exempt, and levy that is not paid.</p>
<h3 id="impact-bookings">What it says about bookings</h3>
<p>The paper has one figure on bookings, and it is not about this proposal. It comes from earlier work, which the paper names as the Fraser of Allander Institute Economic Impact Assessment (November 2025), on a levy of 5% of the price. On that work, the paper says, "{e(HLQ["impact_demand"])}".</p>
<p>We found no such figure in the paper for the fixed amounts of £5 and £2 now proposed. It says "{e(HLQ["impact_scale"])}" how attractive Highland is as a place to visit.</p>
<h3 id="impact-ratings">The council's own ratings</h3>
<p>The paper ends each part with a one-line rating. These are the council's words, not ours:</p>
<ul>
{HL_RATINGS}</ul>
<h3 id="impact-hosts">What it says about hosts</h3>
<p>The paper says: "{e(HLQ["impact_keep"])}" It adds: "{e(HLQ["impact_allowance"])}"</p>
<p>It also says "{e(HLQ["impact_months"])}", which matches the nine months in the draft scheme.</p>
<p>For scale, it gives these figures for tourism in Highland in 2025: "{e(HLQ["impact_visitors"])}" and "{e(HLQ["impact_jobs"])}"</p>
<h3 id="impact-missing">What is not in it</h3>
{ul(HL["impact_statement"]["not_in_it"])}
<p>The paper says some people had asked for a further independent Economic Impact Assessment, and says: "{e(HLQ["impact_commissioned"])}" The council's news page of 26 November 2026 says the consultation was extended after an extra Economic Impact Assessment, prepared independently, was published. We take that to be the same piece of work, though the pages we read do not say so in as many words.</p>
<h2 id="economic-report">What the independent economic report says</h2>
<p>The council's consultation page also has a 79-page report by the Fraser of Allander Institute at the University of Strathclyde, {a("highland_economic_report", HLQ["eia_title"])}, dated November 2026 and prepared for Highland Council. We read it on {CHECKED}. Its figures are the report's own estimates, not a decision.</p>
<ul>
<li><b>How much it would raise.</b> The report says the £5 and £2 levy "{e(HLQ["eia_raise"])}". It adds: "{e(HLQ["eia_short_lets"])}"</li>
<li><b>Visitors.</b> "{e(HLQ["eia_flat"])}"</li>
<li><b>Prices.</b> "{e(HLQ["eia_cheaper"])}" For example, "{e(HLQ["eia_hotels"])}" Its table puts the rise for rooms in houses at {HL["economic_report"]["rooms_in_houses_high_season_rise_percent"]}% from April to September and {HL["economic_report"]["rooms_in_houses_low_season_rise_percent"]}% in the low season, and for short-term lets at {HL["economic_report"]["short_term_lets_high_season_rise_percent"]}% from April to September. Those figures assume hosts pass on three quarters of the levy in the first year, "{e(HLQ["eia_pass"])}".</li>
<li><b>What changes the total most.</b> "{e(HLQ["eia_pound"])}" and "{e(HLQ["eia_exemption"])}" It says "{e(HLQ["eia_behaviour"])}"</li>
<li><b>Fewer holiday lets.</b> It says "{e(HLQ["eia_supply"])}"</li>
<li><b>Its own limits.</b> It says "{e(HLQ["eia_assumed"])}", and: "{e(HLQ["eia_not_committed"])}"</li>
</ul>
<p>The report is mostly about how much money the levy would raise. On what it costs a host to collect the levy, it points back to the institute's earlier report on a 5% levy: "{e(HLQ["eia_previous"])}". We have not read that earlier report.</p>
<p>If you are answering the consultation, the ratings, the gaps and the report's figures above are things you can agree with, question or add to from your own bookings. That suggestion is ours, not the council's.</p>
<h2 id="respond">How to have your say</h2>
<p>"{e(HLQ["open_until"])}". It opened on Monday 7 September 2026 and was extended after the council published an extra Economic Impact Assessment.</p>
<p>The council asks people to respond online through its <a href="{e(SOURCES["highland_engage"]["url"])}" rel="noopener">consultation page on Engage Highland</a>. That page gives the dates of the consultation as "{e(HLQ["phase_dates"])}", so it closes at one minute to midnight. It also says that people who cannot answer online can ask for a printed form at a Highland library or service point. When the consultation opened the council also said: "{e(HLQ["sessions"])}"</p>
<p>The council's news page says of the assessment: "{e(HLQ["eia"])}". What the independent economic report found is <a href="#economic-report">set out above</a>.</p>
<h2 id="money">What the money would be for</h2>
<p>The council's convener is quoted as saying: "{e(HLQ["revenue"].rstrip(","))}". The council's news page says "{e(HLQ["spend"])}".</p>
<p>It lists these as indicative priorities:</p>
{ul(HL["indicative_spending"])}
{not_said(HL, "Highland Council's pages")}"""
hl_faq = [
    ("Is there a visitor levy in the Highlands?", f"No. On {CHECKED} Highland Council's page said that no decision had been made to introduce a Visitor Levy in Highland. It is consulting on a proposal until Thursday {day(HL['consultation_closes'])}."),
    ("How much would the Highland visitor levy be?", "The proposal is a fixed amount: £5 per room or area per night for hotels, guest houses, B&Bs, rooms in houses, short-term lets and similar accommodation, and £2 per room or area per night for hostels, campsites and caravan parks."),
    ("When would a Highland visitor levy start?", "No start day has been given. The draft scheme says the council anticipates introducing the scheme by Summer 2028. The council says the scheme will be considered by Members in January 2027, and that if they decide to proceed an 18-month implementation period would be required first."),
    ("Would a whole cottage count as one room for the Highland levy?", "Under the proposal, yes. The council's questions and answers say a five-bedroom self-catering property would be considered as a single unit of accommodation, unless each bedroom was sold individually to different visitors."),
    ("Would hostels pay £2 or £5?", "The council's papers do not agree. Its levy page and its questions and answers say £2 for hostels, campsites and caravan parks. The draft scheme gives £2 for campsites and caravan parks and £5 for all other accommodation types."),
    ("Would motorhomes pay the Highland levy?", "Only on a paid pitch. The council's questions and answers say motorhomes are included if they are staying in formal accommodation, such as a paid pitch within a caravan park or campsite, and that motorhomes staying outside formal sites are not included."),
    ("Would the levy apply in winter?", "Not under the proposal. The council says it is proposed that the levy would apply for nine months of the year, excluding December, January and February."),
    ("How do I respond to the Highland visitor levy consultation?", f"Online, through the council's Engage Highland platform. The council says the consultation is open until Thursday {day(HL['consultation_closes'])}, and its consultation page gives the closing time as 23:59."),
    ("Would hosts keep any of the levy?", "Under the proposal, yes. The council says accommodation providers would retain 5% of the levy collected to help cover administration costs. The draft scheme words it as a maximum of 5%."),
    ("How much would a Highland visitor levy raise?", "The council's own impact paper for the consultation says the proposal is estimated to generate net revenue of approximately £9.5 million, applying over the nine months from March to November. Nothing has been decided."),
    ("Would a Highland visitor levy reduce bookings?", "The council's own impact paper rates the effect on visitor demand as low to moderate. Its one figure, that accommodation demand could be around 3.75% lower, comes from earlier work on a levy of 5% of the price, not on the fixed amounts of £5 and £2 now proposed. The independent Economic Impact Assessment published in November 2026 is a separate document, which this page does not cover."),
]
guide("highland-visitor-levy/", "Highland visitor levy: what is proposed, and how to respond by 10 December 2026",
      "Plain guide for Highland hosts and short-term let owners: the proposed visitor levy of £5 or £2 a room a night, the nine months it would cover, when councillors decide and how to respond to the consultation.",
      hl_body, hl_faq, HL["sources"], HL_JS)

# ---------- Fife: a draft scheme going to consultation, not a levy ----------
# Nothing is decided in Fife. Every line says "proposed", "draft" or "would". The small sum uses the three amounts being consulted on.
FI = ND["fife"]
FIQ = FI["quotes"]
FD = "The draft scheme says"
FI_JS = """
function fsum(){
  var u=parseInt(document.getElementById('fu').value,10),n=parseInt(document.getElementById('fn').value,10),o=document.getElementById('fout');
  if(!(u>=1)||u>500||!(n>=1)||n>366){o.innerHTML='<div class="result warn"><div class="big">Put in the units and the nights</div><ul><li>Use whole numbers, 1 or more.</li></ul></div>';return;}
  var a=__OPTS__,h='<div class="result"><div class="big">Under the draft: £'+(u*n*a[0]).toFixed(2)+' to £'+(u*n*a[a.length-1]).toFixed(2)+'</div><ul>';
  for(var i=0;i<a.length;i++){var t=u*n*a[i];h+='<li>At £'+a[i]+' a unit a night: £'+t.toFixed(2)+(a[i]===__REF__?' (the amount the draft calls its reference point)':'')+'. The host would keep £'+(Math.round(t*__KEEP__)/100).toFixed(2)+'.</li>';}
  h+='<li>'+u+(u===1?' unit':' units')+' for '+n+(n===1?' night':' nights')+'. The draft has no limit on nights.</li>'
   +'<li>This is a draft only. No levy has been agreed in Fife, and the amounts could change.</li></ul></div>';o.innerHTML=h;
}
document.getElementById('fgo').addEventListener('click',fsum);
""".replace("__OPTS__", json.dumps(FI["proposed_gbp"]["options"])).replace("__REF__", str(FI["proposed_gbp"]["reference_point"])).replace("__KEEP__", str(FI["host_keeps_percent_proposed"]))
fi_body = f"""<h1>Fife visitor levy: what the draft scheme proposes</h1>
<p class="lead">There is no visitor levy in Fife, and none has been agreed. On {day(FI["cabinet_agreed"])} Fife Council's Cabinet Committee agreed to consult on a draft scheme. This page sets out what the draft scheme and Fife's own pages said on {CHECKED}.</p>
{facts_dl([("Decided?", "No. A consultation has been agreed"), ("Consultation", "12 weeks. Dates not yet published"), ("Proposed amount", "£3, £4 or £5 for each unit, each night"), ("Months proposed", "All year"), ("Limit on nights", "None proposed"), ("Host would keep", "5% of the levy"), ("Earliest start", "Early 2029")])}
<div class="note"><b>If you let a place to stay in Fife, watch for the consultation.</b> It will run for 12 weeks. The Fife page says: "{e(FIQ["dates_to_come"])}" We look at {a("fife_levy", "that page")} again each time we update this one.</div>
<h2 id="decided">Has anything been decided?</h2>
<p>No. The Fife page says: "{e(FIQ["agreed"])}"</p>
<p>It also says: "{e(FIQ["no_decision"])}"</p>
<p>The council's questions and answers ask "Has Fife Council decided to introduce a Visitor Levy?" and reply: "{e(FIQ["faq_decided"])}"</p>
<h2 id="amounts">What is proposed</h2>
<p>The draft is a fixed amount, not a percentage. {FD}: "{e(FIQ["rates"])}"</p>
<ul>
<li><b>£4 is the starting point, not the answer.</b> The draft says "{e(FIQ["reference_point"])}" The questions and answers add: "{e(FIQ["faq_reference_point"])}"</li>
<li><b>For each unit, not each person.</b> The questions and answers begin: "{e(FIQ["unit"])}" and go on to say that it means the place booked, not the number of people staying in it. Asked why the levy cannot be for each person, they say: "{e(FIQ["per_person"])}"</li>
<li><b>All of Fife, all year.</b> {FD}: "{e(FIQ["area_and_months"])}".</li>
<li><b>No limit on nights.</b> The draft proposes the same amount for every night of a stay, "{e(FIQ["no_cap"])}". Asked whether a limit could still be brought in, the questions and answers say: "{e(FIQ["faq_cap"])}"</li>
<li><b>Small hosts are inside it.</b> The draft says the levy would apply to all paid overnight accommodation in Fife, "{e(FIQ["small_hosts"].rstrip("."))}".</li>
<li><b>VAT.</b> {FD} "{e(FIQ["vat"].rstrip("."))}". It also says this has been the subject of discussion and that any change would be for the UK government.</li>
</ul>
<p>That is a different design from the schemes agreed so far in Scotland, which are a percentage of the price: 5% in Edinburgh, Glasgow and West Dunbartonshire, 7% in Aberdeen and 3% in Stirling. Highland's proposal is also a fixed amount. See <a href="../#table">the side-by-side table</a> and <a href="../highland-visitor-levy/">our Highland page</a>.</p>
<div class="card" id="fife-sum">
<h2 style="margin-top:0">What would the draft add to a stay?</h2>
<p>This uses the three amounts being consulted on. Nothing is charged today.</p>
<label for="fu">Units let (rooms, cottages, pods and so on)</label>
<input type="number" id="fu" min="1" max="500" inputmode="numeric" value="1">
<label for="fn">Number of nights</label>
<input type="number" id="fn" min="1" max="366" inputmode="numeric" value="3">
<button type="button" id="fgo">Work it out</button>
<div id="fout" aria-live="polite"></div>
</div>
<h2 id="covered">Which places to stay would be covered</h2>
<p>In our words, from the draft scheme's list:</p>
{ul(FI["covered_in_our_words"])}
<p>The draft says the levy would <b>not</b> apply to:</p>
{ul(FI["left_out_in_our_words"])}
<p>The questions and answers say of exemptions: "{e(FIQ["exemptions_minimum"])}"</p>
<h2 id="bookings">Which bookings would count</h2>
<p>{FD}: "{e(FIQ["bookings"])}"</p>
<p>So, as in the schemes already agreed elsewhere, bookings would start to count before the levy itself starts: from the day the council formally adopts a scheme. That day has not come, and may not. Nothing you take a booking for today is inside a Fife levy.</p>
<h2 id="exempt">Who would not pay</h2>
<p>The law itself leaves some people out, such as people who get certain disability benefits and people with no usual home of their own. Under the draft they would pay first and claim it back: "{e(FIQ["pay_then_claim"])}", unless the council arranged and paid for the stay itself.</p>
<ul>
<li><b>No exemption for people who live in Fife.</b> "{e(FIQ["no_residents"])}"</li>
<li><b>No exemption for medical stays</b> is proposed. The questions and answers say it would add complexity to the scheme.</li>
<li><b>The VAT part would not come back.</b> The draft says "{e(FIQ["vat_not_back"])}"</li>
<li><b>Charities and education.</b> The draft includes an exemption the council could choose to give to a site run by a charity, or to stays that are wholly or mainly for charitable or educational purposes, such as summer schools.</li>
</ul>
<p>See how the agreed schemes handle this on <a href="../visitor-levy-exemptions-and-refunds/">our exemptions and refunds page</a>.</p>
<h2 id="host">What a host would have to do</h2>
<ul>
<li><b>Collect the levy</b> from the guest for the council.</li>
<li><b>Send a return every 3 months</b> through visitorlevy.scot, the national service the other Scottish councils use, showing the accommodation charges the levy applies to and the levy collected.</li>
<li><b>Pay with each return.</b> "{e(FIQ["pay_with_return"])}"</li>
<li><b>Keep records</b> of bookings, transactions and levy payments.</li>
<li><b>Keep a share for your costs.</b> The draft lists "{e(FIQ["keep"])}".</li>
</ul>
<p>The draft says providers who do not comply may face penalties and enforcement, and: "{e(FIQ["penalties"])}" It gives no amounts.</p>
<h2 id="when">When it could start</h2>
<p>No start day has been given. Three things would have to happen first.</p>
<ul>
<li><b>The consultation,</b> for 12 weeks. Its dates were not published on {CHECKED}.</li>
<li><b>Councillors decide.</b> "{e(FIQ["decision_2027"])}"</li>
<li><b>Then at least 18 months.</b> The law makes a council wait at least 18 months between announcing a scheme and starting it. {FD} that, if a decision is taken to go ahead, "{e(FIQ["earliest"].rstrip("."))}".</li>
</ul>
<h2 id="respond">How to have your say</h2>
<p>The consultation had not opened when we read the pages. The Fife page says: "{e(FIQ["dates_to_come"])}" The council's questions and answers list these as things that could change after the consultation:</p>
{ul(FI["open_to_change"])}
<p>If you want to be heard on the amount, the limit on nights or the exemptions, this consultation is the time. We will add the dates here when Fife publishes them.</p>
<h2 id="money">What the money would be for</h2>
<p>The law says levy money must go on things that visitors use or that benefit them. The draft sets out five aims, in our words:</p>
{ul(FI["spending_objectives_in_our_words"])}
<p>The draft says the money would be kept in separate accounts with a public report each year, that a Fife Visitor Levy Forum of accommodation providers, tourism bodies and communities would advise the council, and that the council "{e(FIQ["review"])}".</p>
{not_said(FI, "Fife's pages and papers")}"""
fi_faq = [
    ("Is there a visitor levy in Fife?", f"No. On {CHECKED} Fife's own page said no decision had been made on whether to introduce a visitor levy in Fife. The council's Cabinet Committee agreed on {day(FI['cabinet_agreed'])} to hold a 12-week consultation on a draft scheme."),
    ("How much would the Fife visitor levy be?", "The draft scheme proposes a fixed amount for each unit for each night, and the consultation will consider £3, £4 or £5. The draft calls £4 the council's initial reference point. No amount has been decided."),
    ("When would a Fife visitor levy start?", "No start day has been given. Fife's page says the results of the consultation go to councillors for a final decision in 2027, and the draft scheme says the earliest it could start would be early 2029."),
    ("Would there be a limit on the number of nights?", "Not under the draft. It proposes the same amount for every night of a stay, with no maximum. The council's questions and answers say people can give their views on a limit during the consultation."),
    ("Would tents, motorhomes and seasonal pitches pay the Fife levy?", "The draft scheme says the levy would not apply to tent pitches on camping sites, to seasonal pitches on caravan sites unless sub-let for an overnight stay, or to vehicles such as motorhomes and campervans on a journey with overnight stops."),
    ("Would hosts keep any of the levy?", "Under the draft, yes. It lists 5% of the levy for all businesses, with no cap, to help with the cost of collecting it."),
]
guide("fife-visitor-levy/", "Fife visitor levy: what the draft scheme proposes, and when it could start",
      "Plain guide for Fife hosts and short-term let owners: the draft visitor levy of £3, £4 or £5 a unit a night, who would be exempt, what a host would have to do, and why it could not start before 2029.",
      fi_body, fi_faq, FI["sources"], FI_JS)

# ---------- Falkirk: a draft scheme that has been consulted on, not a levy ----------
# Nothing is decided in Falkirk. Every line says "proposed", "draft" or "would".
FK = ND["falkirk"]
FKQ = FK["quotes"]
FKD = "The draft scheme says"
FK_JS = """
function ksum(){
  var p=parseFloat(document.getElementById('kp').value),n=parseInt(document.getElementById('kn').value,10),o=document.getElementById('kout');
  if(!(p>0)||p>100000||!(n>=1)||n>366){o.innerHTML='<div class="result warn"><div class="big">Put in the price and the nights</div><ul><li>The price for one night, in pounds, and a whole number of nights.</li></ul></div>';return;}
  var levy=Math.round(p*n*__RATE__)/100,keep=Math.round(levy*__KEEP__)/100;
  o.innerHTML='<div class="result"><div class="big">Under the draft: £'+levy.toFixed(2)+'</div><ul>'
   +'<li>__RATE__% of £'+(p*n).toFixed(2)+' for the accommodation ('+n+(n===1?' night':' nights')+' at £'+p.toFixed(2)+').</li>'
   +'<li>The draft would let the host keep __KEEP__% of that, £'+keep.toFixed(2)+', towards the cost of collecting it.</li>'
   +'<li>The draft has no limit on nights. It does not say whether the price is taken before or after VAT.</li>'
   +'<li>This is a draft only. No levy has been agreed in Falkirk, and the rate could change.</li></ul></div>';
}
document.getElementById('kgo').addEventListener('click',ksum);
""".replace("__RATE__", str(FK["proposed_percent"])).replace("__KEEP__", str(FK["host_keeps_percent_proposed"]))
fk_body = f"""<h1>Falkirk visitor levy: what the draft scheme proposes</h1>
<p class="lead">There is no visitor levy in the Falkirk area, and none has been agreed. Falkirk Council's consultation on a draft scheme closed on {day(FK["consultation_closed"])}, and councillors are expected to decide early in 2027. This page sets out what the draft scheme and the council's own pages said on {CHECKED}.</p>
{facts_dl([("Decided?", "No. Consultation closed"), ("Consultation closed", day(FK["consultation_closed"])), ("Proposed rate", "5% of the charge for the accommodation"), ("Months proposed", "All year"), ("Limit on nights", "None proposed"), ("Host would keep", "2% of the levy (proposed)"), ("Councillors decide", "Expected January 2027"), ("Earliest start", "July 2028")])}
<h2 id="decided">Has anything been decided?</h2>
{says("Falkirk Council's news page says", FKQ["no_decision"])}
<p>The consultation page says: "{e(FKQ["full_council"])}"</p>
<p>The news page of 9 November 2026 says of the answers: "{e(FKQ["january"])}"</p>
<h2 id="amounts">What is proposed</h2>
<p>The draft is a percentage of the price, like the five schemes agreed so far in Scotland. Its list of the main points gives:</p>
<ul>
<li><b>5%.</b> "{e(FKQ["rate"])}"</li>
<li><b>On the accommodation only.</b> The draft says extras that are charged separately are not part of the levy, such as meals, parking, laundry, entertainment, leisure facilities and transport.</li>
<li><b>All of the Falkirk Council area.</b> "{e(FKQ["area"])}"</li>
<li><b>All year.</b> The draft says "{e(FKQ["all_year"])}"</li>
<li><b>No limit on nights.</b> "{e(FKQ["no_cap"])}"</li>
<li><b>Small hosts are inside it.</b> The draft says the levy would apply to all paid overnight accommodation in the area, "{e(FKQ["small_hosts"].rstrip("."))}".</li>
</ul>
<p>For comparison, the agreed rates are 5% in Edinburgh, Glasgow and West Dunbartonshire, 7% in Aberdeen and 3% in Stirling. See <a href="../#table">the side-by-side table</a>.</p>
<div class="card" id="falkirk-sum">
<h2 style="margin-top:0">What would the draft add to a stay?</h2>
<p>This uses the 5% in the draft. Nothing is charged today.</p>
<label for="kp">Price for one night, for the accommodation only (£)</label>
<input type="number" id="kp" min="1" step="0.01" inputmode="decimal" value="100">
<label for="kn">Number of nights</label>
<input type="number" id="kn" min="1" max="366" inputmode="numeric" value="3">
<button type="button" id="kgo">Work it out</button>
<div id="kout" aria-live="polite"></div>
</div>
<h2 id="covered">Which places to stay would be covered</h2>
<p>In our words, from the draft scheme's list:</p>
{ul(FK["covered_in_our_words"])}
<p>The draft lists these as outside the law altogether:</p>
{ul(FK["outside_in_our_words"])}
<h2 id="exempt">Who would not pay</h2>
<p>The law leaves some people out, such as people who get certain disability benefits and people with no usual home of their own. Under the draft they would pay the host first and then ask Falkirk Council for the money back, unless the council arranged and paid for the stay itself. The draft says the council will publish how to claim, that proof of the exemption and of payment will be needed, and that there will be a way to claim for people who cannot go online.</p>
<p>See how the agreed schemes handle this on <a href="../visitor-levy-exemptions-and-refunds/">our exemptions and refunds page</a>.</p>
<h2 id="host">What a host would have to do</h2>
<ul>
<li><b>Collect the levy</b> from the guest.</li>
<li><b>Send a return every 3 months</b> through the national service, visitorlevy.scot. The draft says this would be free of charge.</li>
<li><b>Pay with each return.</b> "{e(FKQ["pay_with_return"])}"</li>
<li><b>Keep accurate records</b> of every transaction the levy applies to.</li>
<li><b>Keep a share for your costs.</b> The draft speaks of "{e(FKQ["keep"])}".</li>
</ul>
<p>On enforcement the draft says: "{e(FKQ["penalties"])}" It adds: "{e(FKQ["last_resort"])}"</p>
<h2 id="when">When it could start</h2>
<p>No start day has been given. The draft says: "{e(FKQ["subject_to"])} {e(FKQ["earliest"])}"</p>
<p>That fits the law, which makes a council wait at least 18 months between announcing a scheme and starting it. The draft says the council would set the start day after looking at the answers to the consultation. It does not give a rule for bookings taken before the start day, so nothing you take a booking for today is inside a Falkirk levy.</p>
<h2 id="respond">Can I still have a say?</h2>
<p>The consultation has closed. Falkirk Council's news page says: "{e(FKQ["closed"])}" The next thing to watch for is the council's decision, expected early in 2027. We will change this page when it is made.</p>
<h2 id="money">What the money would be for</h2>
<p>After the costs of running the scheme and the hosts' share, the draft says the money would go on four things, in our words:</p>
{ul(FK["spending_in_our_words"])}
<p>A Visitor Levy Forum would be set up within six months of a scheme being announced. The draft says: "{e(FKQ["forum"])}" It also says: "{e(FKQ["review"])}"</p>
{not_said(FK, "Falkirk Council's pages and draft scheme")}"""
fk_faq = [
    ("Is there a visitor levy in Falkirk?", f"No. On {CHECKED} Falkirk Council's page said no final decision had been made. Its consultation on a draft scheme closed on {day(FK['consultation_closed'])}, and councillors are expected to consider it early in 2027."),
    ("How much would the Falkirk visitor levy be?", "The draft scheme proposes 5% of the amount charged for overnight accommodation. Extras charged separately, such as meals and parking, would be left out. Nothing has been decided."),
    ("When would a Falkirk visitor levy start?", "No start day has been given. The draft scheme says that, subject to approval by the council in January 2027, the earliest start date would be July 2028."),
    ("Would there be a limit on the number of nights?", "Not under the draft. It says there is no cap on the maximum number of chargeable nights."),
    ("Would hosts keep any of the levy?", "Under the draft, yes. It proposes that accommodation providers could keep 2% as a contribution towards their costs."),
    ("Can I still respond to the Falkirk consultation?", f"No. The council says it closed at 11.59pm on {day(FK['consultation_closed'])}."),
]
guide("falkirk-visitor-levy/", "Falkirk visitor levy: what the draft scheme proposes, and when councillors decide",
      "Plain guide for Falkirk hosts and short-term let owners: the draft visitor levy of 5%, what it would cover, what a host would have to do, and why it could not start before July 2028.",
      fk_body, fk_faq, FK["sources"], FK_JS)

# ---------- Dundee: two options that have been consulted on, not a levy ----------
# Nothing is decided in Dundee. Every line says "proposed", "option" or "would".
DU = ND["dundee"]
DUQ = DU["quotes"]
DU_JS = """
function dsum(){
  var p=parseFloat(document.getElementById('dp').value),r=parseInt(document.getElementById('dr').value,10),n=parseInt(document.getElementById('dn').value,10),o=document.getElementById('dout');
  if(!(p>0)||p>100000||!(r>=1)||r>500||!(n>=1)||n>366){o.innerHTML='<div class="result warn"><div class="big">Put in the price, the rooms and the nights</div><ul><li>The price of one room for one night, in pounds, and whole numbers of rooms and nights.</li></ul></div>';return;}
  var c=Math.min(n,__CAP__),pc=Math.round(p*r*c*__PC__)/100,fx=r*c*__FX__;
  o.innerHTML='<div class="result"><div class="big">The percentage: £'+pc.toFixed(2)+'. The fixed amount: £'+fx.toFixed(2)+'</div><ul>'
   +'<li>__PC__% of £'+(p*r*c).toFixed(2)+' ('+r+(r===1?' room':' rooms')+', '+c+(c===1?' night':' nights')+' at £'+p.toFixed(2)+') is £'+pc.toFixed(2)+'.</li>'
   +'<li>£__FX__ for each room for each night is £'+fx.toFixed(2)+'.</li>'
   +(n>c?'<li>Only the first __CAP__ nights are counted. The other '+(n-c)+' would not be charged.</li>':'')
   +'<li>Under both, the host would keep __KEEP__%: £'+(Math.round(pc*__KEEP__)/100).toFixed(2)+' or £'+(Math.round(fx*__KEEP__)/100).toFixed(2)+'.</li>'
   +'<li>These are options only. No levy has been agreed in Dundee. The papers do not say whether the price is taken before or after VAT.</li></ul></div>';
}
document.getElementById('dgo').addEventListener('click',dsum);
""".replace("__CAP__", str(DU["options"]["nights_charged_at_most"])).replace("__PC__", str(DU["options"]["percent"])).replace("__FX__", str(DU["options"]["fixed_gbp"])).replace("__KEEP__", str(DU["host_keeps_percent_proposed"]))
du_body = f"""<h1>Dundee visitor levy: the two options the council consulted on</h1>
<p class="lead">There is no visitor levy in Dundee, and none has been agreed. Dundee City Council asked for views on two ways of charging one, and that consultation closed on {day(DU["consultation_closed"])}. This page sets out what the council's own page and its consultation papers (the questions and answers and the assessment that page links to) said on {CHECKED}.</p>
{facts_dl([("Decided?", "No. Consultation closed"), ("Consultation closed", day(DU["consultation_closed"])), ("Option: a percentage", "5% of the room price, each night"), ("Option: a fixed amount", "£5 for each room, each night"), ("Limit on nights", "First 7 nights only, in both"), ("Months proposed", "All year"), ("Host would keep", "2% of the levy"), ("Earliest start", "2028/29")])}
<h2 id="decided">Has anything been decided?</h2>
<p>No. The council's papers say: "{e(DUQ["no_decision"])}"</p>
<p>The council's page says of the answers to the consultation: "{e(DUQ["next"])}"</p>
<h2 id="options">The two options</h2>
<p>The council's page sets them out like this:</p>
<ul>
<li>"{e(DUQ["approach_percent"])}"</li>
<li>"{e(DUQ["approach_fixed"])}"</li>
</ul>
<p>The council's papers give an example: "{e(DUQ["example"])}" By our own sum, on a room under £100 a night the fixed amount would be the bigger of the two, and on a room over £100 the percentage would be.</p>
<ul>
<li><b>First 7 nights only.</b> "{e(DUQ["seven_nights"])}"</li>
<li><b>All of Dundee.</b> "{e(DUQ["whole_area"])}"</li>
<li><b>All year.</b> "{e(DUQ["all_year"])}" The papers say views were also asked for on charging only in some seasons.</li>
<li><b>Hosts of every size.</b> The papers say the levy would apply to providers of all sizes, including small independent B&amp;Bs and short-term lets.</li>
</ul>
<div class="card" id="dundee-sum">
<h2 style="margin-top:0">What would each option add to a stay?</h2>
<p>This uses the two options consulted on. Nothing is charged today.</p>
<label for="dp">Price of one room for one night (£)</label>
<input type="number" id="dp" min="1" step="0.01" inputmode="decimal" value="100">
<label for="dr">Rooms</label>
<input type="number" id="dr" min="1" max="500" inputmode="numeric" value="1">
<label for="dn">Number of nights</label>
<input type="number" id="dn" min="1" max="366" inputmode="numeric" value="2">
<button type="button" id="dgo">Work it out</button>
<div id="dout" aria-live="polite"></div>
</div>
<h2 id="covered">Which places to stay would be covered</h2>
<p>The council's page lists hotels, guest houses, B&amp;Bs, hostels, self-catering properties and short-term lets. The papers add: "{e(DUQ["pitches"])}"</p>
<p>They also say the "{e(DUQ["cruise_motorhomes"][4:])}" among the kinds of accommodation the levy would apply to.</p>
<h2 id="exempt">Who would not pay</h2>
<p>The papers list these groups, in our words:</p>
{ul(DU["exempt_in_our_words"])}
<p>They say that where an exemption cannot be checked at the time of booking, which they expect to be common for disability benefits, the levy would be charged and then claimed back, with proof of the benefit. The consultation also asked whether other groups should be exempt.</p>
<p>See how the agreed schemes handle this on <a href="../visitor-levy-exemptions-and-refunds/">our exemptions and refunds page</a>.</p>
<h2 id="host">What a host would have to do</h2>
<ul>
<li><b>Collect the levy</b> from visitors as part of the cost of their stay, however the booking was made, including through a booking site.</li>
<li><b>Pay it over every 3 months.</b> "{e(DUQ["every_three_months"])}"</li>
<li><b>Keep records and send a return</b> each quarter.</li>
<li><b>Keep a share for your costs.</b> The papers say "{e(DUQ["keep"])}"</li>
</ul>
<p>The papers say the national service for returns was built for percentage schemes, and that changing it to take a fixed amount has not yet been confirmed.</p>
<h2 id="when">When it could start</h2>
<p>No start day has been given. The council's page says: "{e(DUQ["earliest_page"])}"</p>
<p>The council's news page of 2 June 2026 said: "{e(DUQ["not_before"])}"</p>
<h2 id="respond">Can I still have a say?</h2>
<p>The consultation has closed. The council's page says: "{e(DUQ["asking"])}" The next thing to watch for is a report to councillors. We will change this page when a decision is made.</p>
<h2 id="money">What the money would be for</h2>
<p>The council's page says the money must be kept in a separate account and reported on every year, and: "{e(DUQ["not_budget_gaps"])}"</p>
<p>The papers put forward five aims, which they call proposed and not fixed. In our words:</p>
{ul(DU["spending_in_our_words"])}
{not_said(DU, "Dundee City Council's page and papers")}"""
du_faq = [
    ("Is there a visitor levy in Dundee?", f"No. Dundee City Council's papers say no decision has been taken. Its consultation on two options closed on {day(DU['consultation_closed'])}."),
    ("How much would the Dundee visitor levy be?", "Two options were consulted on: 5% of the room price for each night, or a fixed £5 for each room for each night. Neither has been chosen, and the council may decide not to have a levy at all."),
    ("Would there be a limit on the number of nights?", "Yes, under both options. The council's papers say the levy would be charged for the first seven nights of a stay only."),
    ("When would a Dundee visitor levy start?", "No start day has been given. The council's page says the law requires at least 18 months' notice and that the earliest it could apply is 2028/29."),
    ("Would hosts keep any of the levy?", "Under the proposal, yes. The council's papers say accommodation businesses would receive 2% of the amount they collect."),
    ("Can I still respond to the Dundee consultation?", f"No. The council's page says it closed on {day(DU['consultation_closed'])}."),
]
guide("dundee-visitor-levy/", "Dundee visitor levy: 5% or £5 a room a night, the two options consulted on",
      "Plain guide for Dundee hosts and short-term let owners: the two visitor levy options the council consulted on (5% or £5 a room a night, first 7 nights only), what a host would have to do, and the earliest it could start.",
      du_body, du_faq, DU["sources"], DU_JS)

# ---------- Argyll and Bute: a draft scheme that has been consulted on, not a levy ----------
# Nothing is decided. Every line says "proposed", "draft" or "would". The sums are the lab's own and are marked as that.
AY = ND["argyll_and_bute"]
AYQ = AY["quotes"]
AYR = a("argyll_report", "The council's report of 24 June 2026")
ay_body = f"""<h1>Argyll and Bute visitor levy: what is proposed, and when councillors meet</h1>
<p class="lead">There is no visitor levy in Argyll and Bute, and none has been agreed. Argyll and Bute Council asked for views on a draft scheme of £{AY["proposed_gbp"]} a room a night from {day(AY["consultation_opened"])} to {day(AY["consultation_closed"])}. Its page says the findings go to a meeting of the council on {AY["council_meets"]}. This page sets out what the council's own pages and report said on {CHECKED}.</p>
{facts_dl([("Decided?", "No. Consultation closed"), ("Consultation closed", day(AY["consultation_closed"])), ("Proposed amount", f"£{AY['proposed_gbp']} a room or area a night"), ("Months proposed", "All year"), ("Where", "All of Argyll and Bute, islands included"), ("Host would keep", "Not settled. 2% is being considered"), ("Councillors meet", AY["council_meets"]), ("Earliest start", "Summer 2028 (indicative)")])}
<h2 id="decided">Has anything been decided?</h2>
{says("The council's " + a("argyll_webinar", "questions and answers from its webinar of 25 August 2026") + " say", AYQ["no_decision"])}
<p>The {a("argyll_news_jul", "council's news page of 13 July 2026")} says: "{e(AYQ["consultation_dates"])}". The {a("argyll_levy_page", "council's visitor levy page")} now reports on the answers. It says:</p>
<ul>
<li>"{e(AYQ["responses"])}"</li>
<li>"{e(AYQ["majority_against"])}"</li>
<li>"{e(AYQ["findings"])}"</li>
</ul>
<p>It says the full report on the findings "{e(AYQ["council_december"])}" {e(AY["council_meets_note"])}</p>
<p>Before then, the page says, the council's next steps include to "{e(AYQ["next_step"])}".</p>
<div class="note"><b>The council says a significant majority of the answers were against a levy.</b> That does not settle what councillors will do. We will change this page when the council decides.</div>
<h2 id="amounts">What is proposed</h2>
<p>The draft is a fixed amount for each night, not a percentage of the price. A change to Scottish law in 2026 allowed that.</p>
<ul>
<li><b>£{AY["proposed_gbp"]} a room or area a night, all year.</b> {AYR} says: "{e(AYQ["rate"])}".</li>
<li><b>The whole council area.</b> The report says "{e(AYQ["area"].rstrip("."))}". So the proposal takes in the islands as well as the mainland.</li>
<li><b>The same amount everywhere.</b> In our words, from the draft scheme: the amount would be the same across the whole council area.</li>
<li><b>Not the same as last year's idea.</b> The council's page says: "{e(AYQ["different_2025"])}" The scheme looked at in 2025 was a percentage of the price.</li>
</ul>
<p>The report says a place to stay "{e(AYQ["room_or_area"])}". It does not say in so many words what an "area" is. Its list of places covered includes "{e(AYQ["pitches"])}".</p>
<div class="card" id="argyll-sum">
<h2 style="margin-top:0">What would the draft add to a stay?</h2>
<p>These sums are ours, using the £{AY["proposed_gbp"]} in the draft. Nothing is charged today.</p>
<ul>
<li>One room for 3 nights: 3 × £{AY["proposed_gbp"]} = £{3 * AY["proposed_gbp"]}.</li>
<li>One cottage let as a whole for 7 nights, if it counts as one room or area: 7 × £{AY["proposed_gbp"]} = £{7 * AY["proposed_gbp"]}.</li>
<li>Two rooms for 2 nights: 2 × 2 × £{AY["proposed_gbp"]} = £{4 * AY["proposed_gbp"]}.</li>
</ul>
<p class="hint">Whether a whole cottage would count once, or once for each bedroom, is not something we found in the part of the report we read. Ask the council before you rely on a figure.</p>
</div>
<h2 id="covered">Which places to stay would be covered</h2>
<p>In our words, from the report's list:</p>
{ul(AY["covered_in_our_words"])}
<p>The report lists these as outside the law altogether, again in our words:</p>
{ul(AY["outside_in_our_words"])}
<p>On vehicles and boats, the report leaves out those "{e(AYQ["journey"])}".</p>
<h2 id="exempt">Who would not pay</h2>
<p>The law itself leaves some people out, such as people who get certain disability benefits. On top of that, the council's news page says "{e(AYQ["exempt_health"])}" and "{e(AYQ["exempt_outdoor"].rstrip("."))}".</p>
<p>The council's questions and answers say the detail of how the healthcare exemption would work has not yet been decided. See how the agreed schemes handle exemptions on <a href="../visitor-levy-exemptions-and-refunds/">our exemptions and refunds page</a>.</p>
<h2 id="host">Would hosts keep a share?</h2>
<p>Not settled. The report says: "{e(AYQ["keep_modelled"])}" The council's questions and answers say "{e(AYQ["keep_considered"])}". In the five schemes agreed elsewhere in Scotland the host's share runs from 1.5% to 3%.</p>
<h2 id="when">When it could start</h2>
<p>No start day has been given. The report says: "{e(AYQ["earliest"])}" In our words, it adds that a scheme would start after the 18 months the law requires between a council's decision and the first day of a levy.</p>
<p>The pages we read give no rule for bookings taken before a start day. Nothing you take a booking for today is inside an Argyll and Bute levy.</p>
<h2 id="history">How it got here</h2>
<ul>
<li><b>2025.</b> After a 12-week consultation, the council decided in September 2025 to pause the idea. That scheme was a percentage of the price.</li>
<li><b>29 January 2026.</b> The {a("argyll_news_jan", "council's news page")} says "{e(AYQ["pause_jan"])}"</li>
<li><b>24 June 2026.</b> A report on a new draft scheme went to the council.</li>
<li><b>{day(AY["consultation_opened"])} to {day(AY["consultation_closed"])}.</b> The consultation on the new draft.</li>
<li><b>{AY["council_meets"]}.</b> The findings are due at a meeting of the council.</li>
</ul>
{not_said(AY, "Argyll and Bute Council's pages and report")}"""
ay_faq = [
    ("Is there a visitor levy in Argyll and Bute?", f"No. On {CHECKED} the council's questions and answers said no decision had yet been taken on whether a visitor levy scheme will be introduced in Argyll and Bute. Its consultation on a draft scheme closed on {day(AY['consultation_closed'])}."),
    ("How much would the Argyll and Bute visitor levy be?", f"The draft scheme proposes a flat £{AY['proposed_gbp']} for each room or area for each night, all year round. Nothing has been decided."),
    ("When will Argyll and Bute Council decide?", f"The council's page says the full report on the consultation findings goes to a meeting of the council on {AY['council_meets']}. The page prints no year. It is about the 2026 consultation."),
    ("What did the consultation find?", f"The council's page says it had {AY['responses']:,} responses, with views for and against a levy and a significant majority against."),
    ("When would an Argyll and Bute visitor levy start?", "No start day has been given. The council's report of 24 June 2026 gives the summer of 2028 as an indicative start date, and only if a scheme is approved."),
    ("Would the levy cover the islands?", "Under the draft, yes. The council's report says the proposed scheme covers the whole of the Argyll and Bute Council area, including all island communities. The draft also proposes an exemption for healthcare visits by islanders to the mainland of Argyll and Bute."),
]
guide("argyll-and-bute-visitor-levy/", "Argyll and Bute visitor levy: £5 a room a night proposed, not decided",
      "Plain guide for Argyll and Bute hosts: the draft visitor levy of £5 a room a night, what the consultation found, when councillors meet and why it could not start before summer 2028.",
      ay_body, ay_faq, AY["sources"])

# ---------- Perth and Kinross: a draft scheme that has been consulted on, not a levy ----------
# Nothing is decided. Every line says "proposed", "draft" or "would". The sums and the earliest-start sum are the lab's own and are marked as that.
PK = ND["perth_and_kinross"]
PKQ = PK["quotes"]
PKD = a("pkc_draft_scheme", "The draft scheme")
_pk = PK["proposed_gbp"]
pk_body = f"""<h1>Perth and Kinross visitor levy: what the draft scheme proposes</h1>
<p class="lead">There is no visitor levy in Perth and Kinross, and none has been agreed. Perth and Kinross Council's consultation on a draft scheme closed on {day(PK["consultation_closed"])}. The draft is a fixed amount for each night, with £{_pk["reference"]} as the starting point. This page sets out what the council's own pages and the draft said on {CHECKED}.</p>
{facts_dl([("Decided?", "No. Consultation closed"), ("Consultation closed", day(PK["consultation_closed"])), ("Proposed amount", f"£{_pk['reference']} a room or area a night (£{_pk['options'][0]} and £{_pk['options'][2]} also asked about)"), ("Where", "All of Perth and Kinross"), ("Limit on nights", "None proposed"), ("Host would keep", f"{PK['host_keeps_percent_proposed']:g}% of the levy (proposed)"), ("Report to councillors", PK["report_due"]), ("Earliest start", "Not given")])}
<h2 id="decided">Has anything been decided?</h2>
{says("The council's " + a("pkc_consultation", "consultation page") + " says", PKQ["no_decision"])}
<p>It goes on: "{e(PKQ["june_2026"])}" The page shows "{e(PKQ["opened"])}" and "{e(PKQ["closed"])}".</p>
<p>On what comes next, the {a("pkc_early", "council's earlier consultation page")} says: "{e(PKQ["december_report"])}" and that councillors will then decide whether to bring a levy in. The newer page says: "{e(PKQ["final_decision"])}"</p>
<h2 id="amounts">What is proposed</h2>
<p>The {a("pkc_faq", "council's questions and answers")} say: "{e(PKQ["fixed_rate"])}" That is an amount in pounds for each night, not a percentage of the price.</p>
<ul>
<li><b>£{_pk["reference"]} as the starting point.</b> {PKD} says "{e(PKQ["reference_point"])}"</li>
<li><b>£{_pk["options"][0]} and £{_pk["options"][2]} were asked about too.</b> "{e(PKQ["alternatives"])}".</li>
<li><b>For each room or unit, not each person.</b> The council's earlier page says councillors agreed to consult on a draft "{e(PKQ["unit"].rstrip("."))}". Asked why it could not be for each person, the questions and answers say: "{e(PKQ["not_per_person"])}"</li>
<li><b>No limit on nights.</b> "{e(PKQ["no_cap"])}"</li>
<li><b>All of Perth and Kinross.</b> The draft says "{e(PKQ["area"])}".</li>
</ul>
<div class="card" id="pk-sum">
<h2 style="margin-top:0">What would the draft add to a stay?</h2>
<p>These sums are ours, using the three amounts in the draft. Nothing is charged today.</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>Stay</th><th>At £{_pk["options"][0]}</th><th>At £{_pk["options"][1]}</th><th>At £{_pk["options"][2]}</th></tr></thead>
<tbody>
<tr><td>One room, 2 nights</td><td>£{2 * _pk["options"][0]}</td><td>£{2 * _pk["options"][1]}</td><td>£{2 * _pk["options"][2]}</td></tr>
<tr><td>One room, 7 nights</td><td>£{7 * _pk["options"][0]}</td><td>£{7 * _pk["options"][1]}</td><td>£{7 * _pk["options"][2]}</td></tr>
<tr><td>Two rooms, 3 nights</td><td>£{6 * _pk["options"][0]}</td><td>£{6 * _pk["options"][1]}</td><td>£{6 * _pk["options"][2]}</td></tr>
</tbody></table></div>
<p class="hint">The draft does not say what an "area" is, so it does not say whether a whole cottage would count once or once for each bedroom. Ask the council before you rely on a figure.</p>
</div>
<h2 id="covered">Which places to stay would be covered</h2>
<p>In our words, from the draft scheme's list:</p>
{ul(PK["covered_in_our_words"])}
<p>The draft says the levy would not apply to these, again in our words:</p>
{ul(PK["outside_in_our_words"])}
<p>On pitches the draft's own words are: "{e(PKQ["seasonal_pitches"])}"</p>
<h2 id="exempt">Who would not pay</h2>
<p>The law leaves some people out, such as people who get certain disability benefits. Under the draft they would pay the host first and then ask the council for the money back.</p>
<p>The draft adds one of its own: "{e(PKQ["residents"])}". In our words, that is for people registered for council tax in the council's area. It also says some kinds of accommodation, such as a place run by a charity, could ask the council to be left out.</p>
<p>See how the agreed schemes handle exemptions on <a href="../visitor-levy-exemptions-and-refunds/">our exemptions and refunds page</a>.</p>
<h2 id="host">What a host would have to do</h2>
<ul>
<li><b>Collect the levy.</b> The draft says accommodation providers "{e(PKQ["collect"])}".</li>
<li><b>Send a return every 3 months.</b> "{e(PKQ["quarterly"])}". That is visitorlevy.scot, the service hosts in the agreed schemes use.</li>
<li><b>Pay with each return.</b> "{e(PKQ["pay_with_return"])}"</li>
<li><b>Keep a share for your costs.</b> The draft's proposed share is "{e(PKQ["keep"])}".</li>
</ul>
<h2 id="when">When it could start</h2>
<p>No start day has been given. The draft says the start date would be confirmed after the 18 months the law requires, and: "{e(PKQ["eighteen_months"])}"</p>
<p>Our own sum, not the council's: if councillors agreed a scheme in December 2026, 18 months on would be June 2028. The council has not said that, and it has not yet decided to have a levy at all.</p>
<p>The draft does say which bookings would count if a scheme is adopted. In our words: a booking taken on or after the day the council formally adopts the scheme, for a stay on or after the start day, "{e(PKQ["bookings"])}". That day has not come, and may not. Nothing you take a booking for today is inside a Perth and Kinross levy.</p>
{not_said(PK, "Perth and Kinross Council's pages and draft scheme")}"""
pk_faq = [
    ("Is there a visitor levy in Perth and Kinross?", f"No. On {CHECKED} the council's consultation page said no decision had been made to introduce a visitor levy. Its consultation on a draft scheme closed on {day(PK['consultation_closed'])}."),
    ("How much would the Perth and Kinross visitor levy be?", f"The draft scheme is a fixed amount for each room or area for each night. It calls £{_pk['reference']} a night the council's initial reference point, and also asked about £{_pk['options'][0]} and £{_pk['options'][2]}. No amount has been decided."),
    ("When will Perth and Kinross Council decide?", "The council's page says a further report will be brought back to Perth and Kinross Council in December 2026, and that councillors will then decide."),
    ("When would a Perth and Kinross visitor levy start?", "No start day has been given. The draft scheme says the start date would be confirmed after the 18 months the law requires, which begin when a council announces its decision."),
    ("Would there be a limit on the number of nights?", "Not under the draft. It says there will be no cap on the number of nights the levy will be applied."),
    ("Would people who live in Perth and Kinross pay?", "Not under the draft. It proposes an exemption for residents of the Perth and Kinross Council area who are registered for council tax there."),
    ("Would hosts keep any of the levy?", f"Under the draft, yes. The proposed share is {PK['host_keeps_percent_proposed']:g}% of the levy for all businesses, with no cap."),
]
guide("perth-and-kinross-visitor-levy/", "Perth and Kinross visitor levy: the £4 a night draft and what comes next",
      "Plain guide for Perth and Kinross hosts: the draft visitor levy of £3, £4 or £5 a room a night, who would be exempt, what a host would have to do, and when councillors decide.",
      pk_body, pk_faq, PK["sources"])

# ---------- England: what is planned ----------
# Nothing here is in force. Every line says "planned", "expected" or "intends", as the government's own pages do.
ER = facts["england_register"]
ERQ = ER["quotes"]
ENQ = EN["quotes"]
GOVT = "The government's response says"
en_body = f"""<h1>England: the planned visitor levy and the short-term lets register</h1>
<p class="lead">England has no visitor levy and no register for short-term lets in force yet. Both are planned. This page sets out what the UK government's own pages said on {CHECKED}, and what they leave open.</p>
{facts_dl([("Visitor levy", "Planned. No law yet"), ("Levy start date", "None given"), ("Who would set it", "Mayors' and other strategic authorities"), ("How it would be worked out", "A percentage of the accommodation cost"), ("Register for short-term lets", "Planned. Expected to begin in March 2027"), ("Register fee", "Not published")])}
<div class="note"><b>Nothing on this page is in force.</b> You do not have to charge a visitor levy or join a national register in England today. Plans like these can change before they become law.</div>
<h2 id="register">The register for short-term lets</h2>
<p>GOV.UK's {a("eng_lets_guidance", "guide to letting out a self-catering holiday home in England")} has a section headed "{e(ERQ["heading"])}". It says:</p>
<p class="q">"{e(ERQ["mandatory"])}"</p>
<p class="q">"{e(ERQ["expected"])}"</p>
<p>That date is recent. The page's list of updates for 2 October 2026 reads: "{e(ERQ["update_note"])}"</p>
<p>The same page tells hosts to contact their local council to find out "{e(ERQ["ask_council_1"])}" and "{e(ERQ["ask_council_2"])}".</p>
<h3>What an older government statement said</h3>
<p>The page links to a {a("eng_register_2024", "statement on delivering the scheme")} that was published on 19 February 2024. It is nearly three years old and gives no start date, so treat it as background:</p>
<ul>
<li>It said "{e(ERQ["not_hotels_2024"])}"</li>
<li>It said the scheme should be "{e(ERQ["aim_2024"])}".</li>
<li>It said the government was "{e(ERQ["law_2024"])}"</li>
<li>On people who let their home only now and then: "{e(ERQ["threshold_2024"])}"</li>
</ul>
<h3>What the pages do not say about the register</h3>
<p>GOV.UK's pages did not give these on {CHECKED}. We have not guessed them.</p>
{ul(ER["official_pages_do_not_say"])}
<h2 id="levy">The visitor levy</h2>
<p><b>Manchester and Liverpool already have a nightly charge on some hotel stays.</b> It is not this levy. It was set up by hotels themselves under a different law. See <a href="../tourist-tax-england-manchester-liverpool/">tourist tax in England: Manchester and Liverpool</a>.</p>
{says("The UK government says", ENQ["power"])}
{says("Its response to the consultation says", ENQ["intention"])}
<p>The consultation ran from {e(EN["consultation"])}. The government's {a("eng_response", "response")} was added to GOV.UK on {day(EN["response_added"])}. It sets out what the government has decided so far.</p>
<h3>Who could charge it</h3>
{says(GOVT, ENQ["who"])}
<p>So it would be a decision for each area, as it is in Scotland and Wales. A levy would not start everywhere at once.</p>
<h3>How it would be worked out</h3>
<ul>
<li><b>A percentage, not a fixed amount.</b> "{e(ENQ["percentage"].rstrip(","))}"</li>
<li><b>Each area sets its own rate.</b> The response says "{e(ENQ["rate_local"])}", and "{e(ENQ["no_rate_cap"])}".</li>
<li><b>No limit on nights.</b> "{e(ENQ["no_night_cap"])}". That is different from Edinburgh, where the levy stops after 5 nights in a row.</li>
<li><b>On the accommodation only.</b> "{e(ENQ["meals"])}"</li>
</ul>
<h3>Who would owe it</h3>
{says(GOVT, ENQ["host_liable"])}
<p>That is the host, as in Wales. The response says "{e(ENQ["self_assess"])}", and that returns go to the area's own authority: "{e(ENQ["returns_to"])}"</p>
<h3>Which places to stay would be covered</h3>
{says(GOVT, ENQ["covers"])}
<p>The response lists these as left out everywhere:</p>
<ul>
<li>"{e(ENQ["friends"].rstrip(","))}"</li>
<li>"{e(ENQ["temporary"])}"</li>
<li>"{e(ENQ["traveller_sites"])}"</li>
<li>"{e(ENQ["refuge"])}"</li>
</ul>
<p>It adds: "{e(ENQ["by_type"])}". So the plan has no exemption based on who the guest is, unlike the benefit-based refunds in the Scottish schemes.</p>
<p><b>Local choices.</b> "{e(ENQ["local_exempt"])}". The examples it gives are "{e(ENQ["local_examples"])}".</p>
<p><b>Very small hosts.</b> The response says there will be "{e(ENQ["small_hosts"])}". It does not give the figure.</p>
<h3>Registering, penalties and appeals</h3>
<ul>
<li>"{e(ENQ["notify"])}"</li>
<li>"{e(ENQ["register_considering"])}"</li>
<li>Authorities would have "{e(ENQ["penalties"])}". No amounts are given.</li>
<li>The response says "{e(ENQ["appeals"])}".</li>
<li>Still being looked at: "{e(ENQ["platforms"])}".</li>
</ul>
<h3>When</h3>
<p>The response gives no start date. It says "{e(ENQ["no_notice_rule"].rstrip("."))}", and that "{e(ENQ["local_notice"])}".</p>
<p>The one date it does give is about spending plans, not about the levy starting: "{e(ENQ["march_2028"])}"</p>
<p>On bookings, a step-by-step outline in an annex to the response says: "{e(ENQ["bookings_from"])}" It does not say how long before the start that day would be.</p>
<h3>What the pages do not say about the levy</h3>
<p>The government's pages did not give these on {CHECKED}. We have not guessed them.</p>
{ul(EN["official_pages_do_not_say"])}
<h2 id="now">What hosts in England must do today</h2>
<p>For the levy and the national register: nothing yet. The rules that already apply to a holiday let in England are a different matter. GOV.UK's {a("eng_lets_guidance", "guide")} covers {e(", ".join(ER["guidance_also_covers"][:-1]))} and {e(ER["guidance_also_covers"][-1])}.</p>
<p>We will read these pages again and change this page when a date, a rate or a fee is published.</p>
<h2 id="compare">How England's plan compares</h2>
<div class="tablewrap"><table>
<tr><th></th><th>Scotland</th><th>Wales</th><th>England (planned)</th></tr>
<tr><td class="n">Who decides</td><td>Each council</td><td>Each council</td><td>Each mayoral or foundation strategic authority</td></tr>
<tr><td class="n">How it is worked out</td><td>A percentage of the price before VAT</td><td>£1.30 or 75p a person a night</td><td>A percentage of the accommodation cost</td></tr>
<tr><td class="n">In force</td><td>Edinburgh since {day(ED["start"])}</td><td>Cardiff from {day(CA["start"])}</td><td>No law yet</td></tr>
<tr><td class="n">Register of hosts</td><td>Hosts sign up to visitorlevy.scot where there is a levy</td><td>Every host, by {day(WA["register_by"])}</td><td>Planned for short-term lets, expected to begin in March 2027</td></tr>
</table></div>"""
en_faq = [
    ("Is there a tourist tax in England?", f"No. On {CHECKED} England had no visitor levy law. The UK government says it is giving mayoral strategic authorities the power to create local overnight visitor levies and intends to legislate in the current session of Parliament."),
    ("When will a visitor levy start in England?", "No start date has been given. The government's response to its consultation says it has decided not to set a minimum national notice period, and that each authority will need to notify businesses of the date its levy comes into effect."),
    ("Do I have to register my holiday let in England?", "Not yet. GOV.UK says the UK government is introducing a mandatory national registration scheme for short-term lets in England, under a heading marked 'not yet in force', and that it is expected to begin in March 2027."),
    ("How much will it cost to register a short-term let in England?", f"The GOV.UK pages we read on {CHECKED} did not give a fee."),
    ("Would the levy in England be a percentage or a fixed amount?", "A percentage. The government's response says the levy will be set as a percentage of the accommodation cost, that each strategic authority will set the rate for its area, and that the government does not intend to cap the rate."),
    ("Who would pay the levy in England, the guest or the host?", "The host would owe it. The government's response says accommodation providers will be the persons liable for the levy."),
]
guide("england-visitor-levy-and-register/", "England: visitor levy plans and the short-term lets register, what is known so far",
      "Plain guide for holiday let hosts in England: the planned visitor levy (no law or start date yet) and the register for short-term lets, expected to begin in March 2027. What is decided and what is not.",
      en_body, en_faq, EN["sources"])

# ---------- England: the city visitor charges in Manchester and Liverpool ----------
CC = facts["england_city_charges"]
CCQ = CC["quotes"]
CCM = CC["manchester"]; CCL = CC["liverpool"]
CCN = CC["voted_no"]; CCC = CCN["cambridge"]; CCT = CCN["nottingham"]; CCH = CCN["harrogate"]; CCR = CCN["chester"]
assert all(k in SOURCES for k in CC["sources"])
cc_body = f"""<h1>Tourist tax in England: Manchester's and Liverpool's visitor charges, and the levy that is planned</h1>
<p class="lead">England has no visitor levy in law. But a guest in a city centre hotel in Manchester or Liverpool already finds a small nightly charge on the bill, and the newspapers call it a tourist tax. It is a different thing from the levies in Scotland and Wales: hotels voted for it themselves, and it applies only to larger places to stay, such as big hotels and serviced apartments. This page sets out what the official pages said on {CHECKED}, and what it means for a small host.</p>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>Charge</th><th>Since</th><th>Who collects it</th></tr></thead>
<tbody>
<tr><td class="n">Manchester (the Accommodation BID zone)</td><td>£{CCM["charge_gbp"]} a room or unit a night, plus VAT where it applies</td><td>{e(CCM["since"])}</td><td>Paid accommodation in the zone with a rateable value of £{CCM["rateable_value_from_gbp"]:,} or more</td></tr>
<tr><td class="n">Liverpool (the Accommodation BID area)</td><td>£{CCL["charge_gbp"]} a room or unit a night, plus VAT where it applies</td><td>{day(CCL["since"])}</td><td>Hotels and serviced accommodation with a rateable value of £{CCL["rateable_value_from_gbp"]:,} or more</td></tr>
<tr><td class="n">Cambridge and South Cambridgeshire</td><td colspan="3">Larger hotels voted against a £{CCC["proposed_gbp"]} charge in {day(CCC["ballot_to"]).split(" ", 1)[1]}</td></tr>
<tr><td class="n">Nottingham</td><td colspan="3">An accommodation BID was not approved in a vote on {day(CCT["ballot"])}</td></tr>
<tr><td class="n">Harrogate</td><td colspan="3">An accommodation BID was voted down. Result declared on {day(CCH["declared"])}</td></tr>
<tr><td class="n">Chester</td><td colspan="3">An accommodation BID was not approved. Result declared on {day(CCR["declared"])}</td></tr>
<tr><td class="n">The rest of England</td><td colspan="3">No visitor levy. One is planned, with no law and no start date yet. See <a href="../england-visitor-levy-and-register/">our England page</a></td></tr>
</tbody></table></div>
<p>These are the six places we read on their own official pages: two with a charge, and four where the businesses voted against an accommodation BID. Other places may have a charge of this kind: see <a href="#not-said">what we have not read</a>.</p>
<h2 id="what-it-is">What kind of charge this is</h2>
<p>Each charge comes from a Business Improvement District, or BID: an area where businesses vote to pay a levy into a shared pot and decide together how it is spent. An accommodation BID is one for businesses that provide places to stay.</p>
<p>The Manchester Accommodation BID explains how the money moves: "{e(CCQ["m_levy"])}" So the hotel owes the BID levy. The line on the guest's bill is how the hotel covers it.</p>
<p>The Liverpool BID Company says of its charge: "{e(CCQ["l_not_tax"])}"</p>
<p>That is the difference from Scotland and Wales, where a council brings in a levy under an Act and small hosts are covered as well as hotels. See <a href="../">the lookup</a> for those places.</p>
<h2 id="manchester">Manchester: the City Visitor Charge</h2>
<p>The Manchester Accommodation BID says: "{e(CCQ["m_charge"])}"</p>
<p>And: "{e(CCQ["m_since"])}"</p>
<ul>
<li><b>Who collects it.</b> "{e(CCQ["m_who"])}"</li>
<li><b>How many places.</b> "{e(CCQ["m_count"])}"</li>
<li><b>How it began.</b> The BID says of itself: "{e(CCQ["m_ballot"])}". Its page speaks of a {CCM["term_years"]}-year term.</li>
</ul>
<p>By our own sum, where VAT applies at 20% the charge comes to £{CCM["charge_gbp"] * 1.2:.2f} a room a night.</p>
<h3>What the BID's business plan adds</h3>
<p>The {a("manchester_abid_plan", "proposal and business plan")} that hotels voted on is dated June 2022. It calls the charge a "City Tourism Charge". The BID's pages today call it the City Visitor Charge. We have read it through, apart from its list of hotels and its table of taxes in other cities, which we did not go through line by line.</p>
<ul>
<li><b>Every night, whatever the trip is for.</b> "{e(CCQ["mp_rate"])}"</li>
<li><b>The hotel chooses whether to put it on the bill.</b> "{e(CCQ["mp_opt"])}"</li>
<li><b>The hotel owes its levy either way.</b> "{e(CCQ["mp_compulsory"])}"</li>
<li><b>How the hotel's levy is worked out.</b> "{e(CCQ["mp_formula"])}" As we read that, it is the average for the city, not a count of the hotel's own guests.</li>
<li><b>Where.</b> The plan describes a city centre footprint made up of: "{e(CCQ["mp_footprint_1"])}" "{e(CCQ["mp_footprint_2"])}" "{e(CCQ["mp_footprint_3"])}" It has a map and a list of streets. The key to the map says: "{e(CCQ["mp_perimeter"])}"</li>
<li><b>Which places.</b> "{e(CCQ["mp_liability"])}" In June 2022 the plan said: "{e(CCQ["mp_count"])}" The BID's own count today is quoted above.</li>
<li><b>Places that open later.</b> "{e(CCQ["mp_new"])}"</li>
<li><b>How guests are told.</b> "{e(CCQ["mp_separate"])}" And: "{e(CCQ["mp_terms"])}"</li>
<li><b>Who collects the hotels' levy, and when.</b> "{e(CCQ["mp_collect"])}" "{e(CCQ["mp_arrears"])}"</li>
<li><b>Changing the rules.</b> "{e(CCQ["mp_alter"])}"</li>
<li><b>For how long.</b> "{e(CCQ["mp_term"])}"</li>
<li><b>A second term.</b> By our own count, five years from 1 April 2023 ends in spring 2028, and the plan's cover says 2023 to 2028. The BID's {a("manchester_abid_review", "Annual Review 2025/6")} says: "{e(CCQ["mr_second_term"])}" It gives no date for that consultation or for a vote.</li>
</ul>
<p>A plan is what was proposed. For what happens today, go by the BID's own pages quoted above, or ask the hotel.</p>
<h2 id="liverpool">Liverpool: the ABID Charge</h2>
<p>The Liverpool BID Company says: "{e(CCQ["l_charge"])}"</p>
<p>Its statement of 4 June 2025 says: "{e(CCQ["l_vat"])}"</p>
<p>Liverpool City Council ran the vote. Its {a("liverpool_council_ballot", "page on the result")} says:</p>
<ul>
<li><b>What changed.</b> "{e(CCQ["l_change"])}"</li>
<li><b>Who pays the levy.</b> "{e(CCQ["l_threshold"])}"</li>
<li><b>The vote.</b> {CCL["votes_for"]} in favour and {CCL["votes_against"]} against, in a ballot that closed on {day(CCL["ballot_closed"])}.</li>
<li><b>From when.</b> "{e(CCQ["l_from"])}"</li>
</ul>
<p>As we read that, a hotel's bill from the BID in Liverpool is worked out from average occupancy figures for the city, not from a count of its own guests.</p>
<p><b>The vote was challenged, and the challenge failed.</b> The council's news site said on 3 June 2025 that a request had been made to the Secretary of State for the ballot result to be voided, and that the levy stayed in force in the meantime. The Liverpool BID Company's {a("liverpool_abid_decision", "news page of 25 November 2025")} is headed: "{e(CCQ["l_appeal"])}" It adds: "{e(CCQ["l_held"])}"</p>
<p>By our own sum, where VAT applies at 20% the charge comes to £{CCL["charge_gbp"] * 1.2:.2f} a room a night.</p>
<h3>What the BID's business plan adds</h3>
<p>The {a("liverpool_abid_plan", "alteration ballot business plan")} is the paper hotels voted on in spring 2025. The file's own title gives version 6, 27 February 2025. We read all eight pages, apart from the figures in its finance table.</p>
<ul>
<li><b>The hotel chooses whether to put it on the bill.</b> "{e(CCQ["lp_recharge"])}" Its questions and answers add: "{e(CCQ["lp_payable_by"])}"</li>
<li><b>Where.</b> "{e(CCQ["lp_boundary"])}"</li>
<li><b>How the hotel's levy is worked out.</b> The formula is: "{e(CCQ["lp_formula"])}"</li>
<li><b>Long stays.</b> "{e(CCQ["lp_long"])}"</li>
<li><b>VAT.</b> "{e(CCQ["lp_vat"])}" We have not read anything newer on this.</li>
<li><b>Exemptions for the businesses that pay.</b> "{e(CCQ["lp_exemptions"])}"</li>
<li><b>When hotels are billed.</b> "{e(CCQ["lp_day"])}"</li>
<li><b>Until when.</b> The plan's timetable says "{e(CCQ["lp_term_begins"])}" and then: "{e(CCQ["lp_term"])}" So, going by the plan, the BID's present term ends on {day(CCL["term_until"])}. We have read nothing on what follows.</li>
</ul>
<p>A plan is what was proposed. For what happens today, go by the pages quoted above, or ask the hotel.</p>
<h2 id="voted-no">Cambridge, Nottingham, Harrogate and Chester: the vote was no</h2>
<p>A charge of this kind only starts if the businesses that would pay the BID levy vote for it. {a("nottingham_bid_levy", "Nottingham City Council's page on BID levies")} says: "{e(CCQ["n_can_only"])}" In four places we read, they did not.</p>
<p><b>Cambridge and South Cambridgeshire.</b> {a("cambridge_ballot_news", "Cambridge City Council's news page")} of 12 July 2024 says larger hotels were balloted from {day(CCC["ballot_from"])} to {day(CCC["ballot_to"])} on a proposal by the Cambridge BID. Had it passed, "{e(CCQ["c_would"])}". The result: "{e(CCQ["c_result"])}" The page gives {CCC["yes"]} votes for, {CCC["no"]} against and {CCC["invalid"]} invalid.</p>
<p><b>Nottingham.</b> The council's page says: "{e(CCQ["n_requested"])}" The ballot was on {day(CCT["ballot"])}. The declaration on the page says "{e(CCQ["n_result"])}" And: "{e(CCQ["n_majority"])}" It gives {CCT["votes_cast"]} votes cast, {CCT["in_favour"]} of them in favour. The page does not give the amount of the charge that was proposed.</p>
<p><b>Harrogate.</b> {a("northyorks_bids", "North Yorkshire Council's page on Business Improvement Districts")} gives the declaration of result of {day(CCH["declared"])} for a proposed Harrogate Accommodation Business Improvement District: {CCH["votes_cast"]} votes cast, {CCH["in_favour"]} of them in favour. It says: "{e(CCQ["h_result"])}"</p>
<p><b>Chester.</b> The {a("chester_abid_result", "declaration of result")} on Cheshire West and Chester Council's website, dated {day(CCR["declared"])}, says "{e(CCQ["ch_result"])}" It gives {CCR["votes_cast"]} votes cast, {CCR["in_favour"]} of them in favour, and explains: "{e(CCQ["ch_split"])}"</p>
<p>Chester's declaration shows why a vote can fail when the bigger businesses want it. A proposal has to win twice. Liverpool's plan puts the rule this way: "{e(CCQ["lp_two_tests"])}" In Chester, and going by the figures on the council's page in Nottingham too, it won on value and lost on numbers.</p>
<p>So none of the four had a charge of this kind on the pages we read on {CHECKED}. Cambridge's page is more than two years old and a new vote can be held later, so check the council's website for anything newer.</p>
<h2 id="small-hosts">If you let a holiday home, a flat or rooms there</h2>
<p>Going by the wording above, the places that collect these charges are the ones inside the zone with a rateable value at or over the line: £{CCM["rateable_value_from_gbp"]:,} in Manchester, £{CCL["rateable_value_from_gbp"]:,} in Liverpool. Liverpool's is worded for hotels and serviced accommodation. In our view a single holiday let will normally be well below those figures.</p>
<p>If you are near the line, or you run serviced apartments, ask the BID. It will know whether your property is in.</p>
<p>Do not add a "tourist tax" line to a guest's bill because the hotel down the road has one. These charges belong to the businesses in the BID.</p>
<h2 id="planned">What the planned levy would change</h2>
<p>The UK government has said it will give mayors' and other strategic authorities in England the power to bring in a visitor levy. That would be a levy in law, set by a public body, and it is not limited to big hotels. The government's {a("eng_response", "response to its consultation")} says: "{e(ENQ["covers"])}"</p>
<p>And: "{e(ENQ["percentage"])}"</p>
<p>So a small host in Greater Manchester or the Liverpool City Region who pays nothing today could be within a levy later, if the mayor there chooses to bring one in. The government says it plans a threshold that would leave out only occasional, informal hosts. There was no law and no start date on {CHECKED}. Our <a href="../england-visitor-levy-and-register/">England page</a> has what has been decided so far, and what has not.</p>
<h2 id="guests">If you are a guest</h2>
<ul>
<li>In Manchester and Liverpool the charge is for each room or unit for each night, not for each person.</li>
<li>It is added by the place you stay in, if that place is one of those in the BID.</li>
<li>Both BIDs' business plans leave it to the hotel whether to put the charge on your bill. The hotel owes its levy to the BID either way.</li>
<li>Manchester's 2022 plan says the charge is due whatever the trip is for. Liverpool's plan leaves long stays to the hotel. If you are staying a long time, ask the hotel before you book.</li>
<li>In Scotland and Wales the rules are different: see our <a href="../visitor-levy-explained-for-guests/">page for guests</a>.</li>
</ul>
<h2 id="not-said">What the pages we read do not say</h2>
<p>The pages we read did not give these on {CHECKED}. We have not guessed them.</p>
{ul(CC["pages_do_not_say"])}
<p>Official pages and papers we have not been through:</p>
{ul(CC["still_to_read"])}"""
cc_faq = [
    ("Is there a tourist tax in England?", "There is no visitor levy in law in England. The UK government has said it will give mayoral and other strategic authorities the power to bring one in, with no start date yet. Manchester and Liverpool have a nightly charge that some hotels and serviced apartments add to the bill, set up by the businesses themselves through an accommodation Business Improvement District."),
    ("How much is the Manchester tourist tax?", "The Manchester Accommodation BID says its City Visitor Charge is a supplementary £1, plus VAT where applicable, per room or unit per night, added to accommodation costs. It has been in place since April 2023."),
    ("How much is the Liverpool tourist tax?", "The Liverpool BID Company says the Liverpool ABID Charge is a fee of £2 per room or unit per night added to the final bill, plus VAT where applicable. Liverpool City Council says the revised levy took effect from 1 June 2025."),
    ("Do holiday lets and Airbnb hosts in Manchester have to charge the City Visitor Charge?", "The Manchester Accommodation BID says any paid accommodation establishment within its zone that has a rateable value of £75,000 or more currently collects the charge. A place below that figure, or outside the zone, is not one of those. If you are near the line, ask the BID."),
    ("Is there a tourist tax in Cambridge?", "Not on the council page we read. Cambridge City Council's news page of 12 July 2024 says larger hotels in Cambridge and South Cambridgeshire were balloted on an accommodation Business Improvement District with a £2 visitor levy per room per night, and that the majority of those who voted, voted against the proposal. Check the council's website for anything newer."),
    ("Is there a tourist tax in Nottingham?", "Not on the council page we read on 1 December 2026. Nottingham City Council's page says a ballot on a Nottingham Accommodation Business Improvement District was held on 27 November 2025 and that the proposal was not approved."),
    ("Is there a tourist tax in Chester?", "Not on the council paper we read on 1 December 2026. The declaration of result on Cheshire West and Chester Council's website, dated 27 March 2026, says the proposal for a Chester Accommodation Business Improvement District is not approved: a majority by rateable value was in favour, but a majority of the number of business ratepayers who voted, voted against."),
    ("Is there a tourist tax in Harrogate?", "Not on the council page we read on 1 December 2026. North Yorkshire Council's page gives the declaration of result of 18 February 2026 for a proposed Harrogate Accommodation Business Improvement District and says a majority of those who voted, voted against the proposal."),
    ("Does the Manchester City Visitor Charge apply to business trips?", "The Manchester Accommodation BID's proposal and business plan of June 2022 says the charge will be due from every room or unit occupied, regardless of the trip purpose. It also says hotels can opt to collect it from guests, so ask the hotel."),
    ("Does a Manchester hotel have to tell me about the charge before I book?", "The Manchester Accommodation BID's proposal and business plan of June 2022 says properties will be responsible for explaining the inclusion of the charge within their booking terms and conditions and through third party booking sites. That is what the plan proposed, so check the hotel's booking terms or ask the hotel."),
    ("Can the Manchester charge go up?", "The Manchester Accommodation BID's proposal and business plan of June 2022 sets a standard £1 per room or unit per night for the five-year term, and says any changes to the methodology relating to the levy would require an Alteration Ballot. The BID's Annual Review 2025/6 says a consultation on a second term is due, and gives no figure for it."),
    ("Where does the Liverpool charge apply?", "The Liverpool Accommodation BID's alteration ballot business plan says the BID area is the City of Liverpool and includes all Liverpool postcodes. Liverpool City Council says the levy is only payable in respect of hotel or serviced accommodation with a rateable value of £45,000 or more."),
    ("Is the Liverpool charge added on a long stay?", "The Liverpool Accommodation BID's alteration ballot business plan says it is at the hotel provider's discretion how they approach long term stays. Ask the hotel before you book."),
    ("How long will Liverpool's £2 charge last?", "The Liverpool Accommodation BID's alteration ballot business plan says the term begins on 1 June 2025 and that the Accommodation BID term will last until 1 June 2027. We have read nothing on a vote to renew it, so check the Liverpool BID Company's website nearer the time."),
    ("Who has to pay Liverpool's £2 charge to the BID?", "Liverpool City Council says the levy is only payable in respect of hotel or serviced accommodation with a rateable value of £45,000 or more."),
    ("Is the Manchester or Liverpool charge the same as the visitor levy in Scotland?", "No. In Scotland a council brings in a visitor levy under the Visitor Levy (Scotland) Act and it covers small hosts as well as hotels. The Manchester and Liverpool charges are levies on larger hotels and serviced apartments under Business Improvement District law, voted for by those businesses."),
]
guide("tourist-tax-england-manchester-liverpool/", "Tourist tax in England: Manchester's £1 and Liverpool's £2 visitor charges explained",
      "Is there a tourist tax in England? What Manchester's £1 City Visitor Charge and Liverpool's £2 charge are, which hotels collect them, why most holiday lets do not, and what the planned visitor levy would change.",
      cc_body, cc_faq, CC["sources"])

# ---------- Showing the levy in prices, bookings and bills ----------
# Every rule on this page is a quoted line from an official page. The "simple way to do it" list is marked as our own suggestions.
SL = facts["showing_the_levy"]
SLQ = SL["quotes"]
VS = "VisitScotland's FAQs say"
WG2 = "The Welsh Government says"
sl_body = f"""<h1>Showing the visitor levy in your prices, on booking sites and on the bill</h1>
<p class="lead">The price a guest sees when they book should already have the levy in it. You may show the levy as its own line, but you should not spring it on a guest later. This page sets out what the official pages said on {CHECKED}, place by place.</p>
{facts_dl([("Price shown when the guest books", "Must include the levy (Scotland)"), ("Own line for the levy", "Your choice in Scotland"), ("Adding it after booking", "Stirling: it cannot be added afterwards"), ("Booked through a booking site", "The host still owes the levy"), ("VAT", "Applies to the levy if you are VAT-registered"), ("Wales", "Be upfront about the total. An own line is not required")])}
<h2 id="scotland">Scotland: the price at booking must include the levy</h2>
<p>VisitScotland, the national tourism body, publishes questions and answers for accommodation providers ({a("vs_faq_v2", "version 2, August 2026")}). On prices it says:</p>
<p class="q">"{e(SLQ["faq_legally"])}"</p>
<p class="q">"{e(SLQ["faq_total"])}"</p>
<p class="q">"{e(SLQ["faq_separate"])}"</p>
<p class="q">"{e(SLQ["faq_format"])}"</p>
<p>So in Scotland you have two honest ways to show a price: one total that includes the levy, or the price of the stay, the levy and the total together. What you cannot do is show a price without the levy and add it later.</p>
<p>The same FAQs give two pieces of good practice:</p>
<ul>
<li>"{e(SLQ["faq_update"])}"</li>
<li>"{e(SLQ["faq_terms"])}"</li>
</ul>
<p>VisitScotland's {a("vs_la_guidance", "guidance for councils")} (October 2025) says of bills: "{e(SLQ["la_no_billing_rules"])}"</p>
<h2 id="councils">What each council says</h2>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>What its own pages say about showing the levy</th></tr></thead>
<tbody>
<tr><td><a href="../edinburgh-visitor-levy/">Edinburgh</a></td><td>The council's guide repeats the national wording: "{e(EQ["price_shown"])}". It also says: "{e(EQ["no_billing_rules"])}"</td></tr>
<tr><td><a href="../glasgow-visitor-levy/">Glasgow</a></td><td>The council's User Guide (October 2025) says: "{e(GQ["ug_advise"])}" It gives no layout for a bill.</td></tr>
<tr><td><a href="../aberdeen-visitor-levy/">Aberdeen</a></td><td>"{e(AQ["price_shown"])}" The council's {a("aberdeen_faq", "questions and answers")} (14 September 2026) add: "{e(AQ["faq_shown"])}" On bills: "{e(AQ["faq_invoice"])}"</td></tr>
<tr><td><a href="../stirling-visitor-levy/">Stirling</a></td><td>"{e(SQ["price_shown"])}" The council's {a("stirling_providers_pdf", "Information for Accommodation Providers")} (V2, July 2026) adds: "{e(SQ["ip_direct"])}"</td></tr>
<tr><td><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a></td><td>The council's main page and its page for businesses do not say. The page for businesses points hosts to VisitScotland's FAQs.</td></tr>
<tr><td><a href="../cardiff-visitor-levy/">Cardiff</a></td><td>Wales has its own rules. See the next section.</td></tr>
</tbody></table></div>
<h2 id="wales">Wales: say that you charge it, and show the total</h2>
<p>In Wales the host owes the levy and chooses how to cover it. The Welsh Government's page on {a("wales_covering", "covering Visitor Levy costs")} gives three choices: raise your prices, add levy fees, or absorb it.</p>
<ul>
<li><b>If you add levy fees:</b> "{e(WAQ["advertise"])}"</li>
<li><b>What a booking should show.</b> "{e(WAQ["bookings_show_intro"])}" {", ".join(WA["bookings_should_show"][:-1])} and {WA["bookings_should_show"][-1]}.</li>
<li><b>If you raise prices instead:</b> "{e(WAQ["raise_prices"])}"</li>
<li><b>Whether it needs its own line.</b> The Welsh Revenue Authority's technical guidance, in its part on {a("wales_levy_tech_who_pays", "who pays the levy")}, says: "{e(WAQ["lt_upfront"])}" And: "{e(WAQ["lt_itemised"])}"</li>
<li><b>If you absorb it:</b> "{e(WAQ["absorb_intro"])}" {" and ".join(WA["if_you_absorb"])}. "{e(WAQ["still_responsible"])}"</li>
</ul>
<p>The page uses the word "should" for these, not "must". Only Cardiff has decided to charge the levy so far, from {day(CA["start"])}.</p>
<h2 id="uk-law">The UK-wide rule on prices</h2>
<p>Separately from any levy, UK consumer law has rules on how prices are shown. The Competition and Markets Authority (the CMA) publishes guidance on them, and its {a("cma_summary", "summary for businesses")} says:</p>
<p class="q">"{e(SLQ["cma_invitation"])}"</p>
<p class="q">"{e(SLQ["cma_total"])}"</p>
<p class="q">"{e(SLQ["cma_mandatory"])}"</p>
<p class="q">"{e(SLQ["cma_local"])}"</p>
<p>About charges a customer has to pay, it adds: "{e(SLQ["cma_separately"])}" So give the total as well as any breakdown. Where part of the price is paid locally, it tells businesses to "{e(SLQ["cma_pay_locally"])}".</p>
<p>The CMA's full guidance (the copy dated 18 November 2025) lists, among charges a customer must pay, "{e(SLQ["cma_list_fragment"])}". VisitScotland's guidance for councils makes the link to the levy: it says "{e(SLQ["la_dmcc"])}".</p>
<h3 id="cma-local">What the CMA says about local charges and taxes</h3>
<p>The {a("cma_209", "full guidance")} has a section headed "{e(SLQ["cma_heading"])}" (paragraphs 5.37 to 5.48). It does not use the words "visitor levy". It speaks of local taxes: "{e(SLQ["cma_537"])}" It goes on: "{e(SLQ["cma_537b"])}" By "UCP provisions" it means the law on unfair commercial practices.</p>
<ul>
<li><b>In the headline price.</b> "{e(SLQ["cma_538"])}"</li>
<li><b>In an advert, before you know who is coming.</b> Its example is close to a holiday let: "{e(SLQ["cma_539"].rstrip(","))}".</li>
<li><b>A "from" price.</b> "{e(SLQ["cma_540"])}"</li>
<li><b>Once you know the booking.</b> "{e(SLQ["cma_542"])}"</li>
<li><b>If the guest pays the levy on arrival.</b> "{e(SLQ["cma_544"])}" And: "{e(SLQ["cma_547"])}"</li>
<li><b>If you really cannot work it out in advance.</b> "{e(SLQ["cma_541"])}"</li>
<li><b>If a council changes its rate after a guest has booked.</b> A footnote says that where a public body brings in or changes a charge between booking and payment, "{e(SLQ["cma_fn63"])}"</li>
<li><b>If a booking site shows your price.</b> A footnote says: "{e(SLQ["cma_fn62"])}".</li>
</ul>
<p>The CMA says of its own guidance: "{e(SLQ["cma_not_law"])}". And: "{e(SLQ["cma_doubt"])}"</p>
<h2 id="booking-sites">If a booking site takes the booking</h2>
<p><b>Scotland.</b> {VS}:</p>
<ul>
<li>"{e(SLQ["faq_liable"])}"</li>
<li>"{e(SLQ["faq_informed"])}"</li>
<li>"{e(SLQ["faq_collect_later"])}"</li>
<li>On deal and discount sites: "{e(SLQ["faq_listings"])}"</li>
<li>On the site's commission: "{e(SLQ["faq_commission"])}". Check your council's guide before you work out the levy on a booking that carries commission.</li>
</ul>
<p>Edinburgh's guide notes that "{e(EQ["ota_calc"])}". So look at each site's settings, and check the price a guest is shown there.</p>
<p>Aberdeen's {a("aberdeen_guide", "Guide to the Aberdeen Visitor Levy")} is plain on commission: "{e(AQ["g_commission"])}"</p>
<p>Stirling Council describes how it expects booking sites to work: "{e(SQ["ip_ota"])}"</p>
<p><b>Wales.</b> {WG2}: "{e(WAQ["platform"])}" "{e(WAQ["platform_check"])}"</p>
<p>What Airbnb, Booking.com and Vrbo each say they do is on its own page: <a href="../airbnb-booking-com-vrbo-visitor-levy/">Airbnb, Booking.com and Vrbo: who pays the levy to the council?</a></p>
<h2 id="vat">VAT and the bill</h2>
<p><b>Scotland.</b> For a VAT-registered host, {VS}: "{e(SLQ["faq_vat"])}" For a host who is not VAT-registered they add: "{e(SLQ["faq_turnover"])}"</p>
<p><b>Wales.</b> The Welsh Government's page on {a("wales_vat", "applying VAT to Visitor Levy")} says: "{e(WAQ["vat_total"])}" "{e(WAQ["vat_includes"])}" It also says: "{e(WAQ["vat_returns"])}"</p>
<p>{SCOT_VAT_NOTE} There is more on our page <a href="../vat-and-the-visitor-levy/">VAT and the visitor levy</a>, with a sum for hosts who are near the VAT threshold.</p>
<h2 id="cancel">If a guest cancels or does not turn up</h2>
<ul>
<li><b>Wales.</b> "{e(WAQ["refund_intro"])}" {" or ".join(WA["refund_if"])}. "{e(WAQ["no_refund_after"])}"</li>
<li><b>Scotland.</b> {VS}: "{e(SLQ["faq_refund_vat"])}" They also say: "{e(SLQ["faq_duplicate"])}"</li>
<li><b>Aberdeen.</b> The council's {a("aberdeen_faq", "questions and answers")} (14 September 2026) say: "{e(AQ["faq_cancel"])}"</li>
<li><b>Glasgow.</b> The council's User Guide (October 2025) says: "{e(GQ["ug_cancel"])}"</li>
<li><b>Stirling.</b> The council's Information for Accommodation Providers (V2, July 2026) says: "{e(SQ["ip_cancel"])}"</li>
</ul>
<h2 id="example">One price, shown two ways</h2>
<p>A made-up example. A host in Edinburgh who is not VAT-registered lets a flat for 2 nights at £100 a night. The levy is 5% of £200, which is £10. Either of these shows the guest the full price when they book:</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>One total</th><th>With the levy as its own line</th></tr></thead>
<tbody>
<tr><td>2 nights: £210<br>The price includes the Edinburgh visitor levy.</td><td>2 nights: £200<br>Edinburgh visitor levy (5%): £10<br>Total: £210</td></tr>
</tbody></table></div>
<p>For your own figures, and for a VAT-registered host, use the <a href="../visitor-levy-calculator/">levy calculator</a> and your council's guide.</p>
<p><b>Want the words written for you?</b> Our <a href="../visitor-levy-wording-for-hosts/">wording tool</a> writes lines for your listing, booking confirmation and receipt, with your place's rate and start day filled in.</p>
<h2 id="simple">A simple way to do it</h2>
<p>These are our own suggestions, drawn from the pages above. They are not rules.</p>
<ol>
<li>Put the levy into every price you show: your own website, each booking site and any quote you give by email or phone.</li>
<li>Say in the listing that the price includes the visitor levy.</li>
<li>Decide whether to show the levy as its own line. If you do, show the price of the stay, the levy and the total together.</li>
<li>Give every guest a receipt that shows the address, the dates and the levy. In Glasgow, for example, a guest who claims the levy back has to give the council proof of the overnight stay.</li>
<li>If a booking site takes the money, look at the price it shows the guest and find out whether it collects the levy or you do.</li>
<li>Write down, for each booking, the price of the accommodation and the levy. It makes the return to the council easier.</li>
</ol>
{not_said(SL, "The pages we read")}"""
sl_faq = [
    ("Do I have to show the visitor levy as a separate line on the bill?", "In Scotland, no. VisitScotland's FAQs for accommodation providers (version 2, August 2026) say you are not required to display the levy as a separate item, but you may choose to do so. Stirling Council says it is up to accommodation providers whether to list the levy as a separate line, but that it must be included in the final price advertised and cannot be added afterwards. In Wales, the Welsh Revenue Authority's technical guidance says the levy does not need to be separately itemised, though it may be helpful for transparency."),
    ("Does the advertised price have to include the visitor levy?", "In Scotland, yes. VisitScotland's FAQs say that, legally, the total price shown to visitors at the time of booking must always include the visitor levy. In Wales, the Welsh Government says you should update your advertising to show you charge levy fees, and that bookings should show the added levy fees, the price of the stay and the total booking cost."),
    ("Does the price on Airbnb or Booking.com have to include the levy?", "In Scotland, VisitScotland's FAQs say visitors must be clearly informed at the point of booking that the total price includes the visitor levy, and that the accommodation provider always remains the liable person even when a third-party platform is involved. In Wales, the Welsh Government says your booking platform may help you add levy fees on your bookings, and to check with them for details."),
    ("Is VAT charged on the visitor levy?", "For a VAT-registered host in Scotland, VisitScotland's FAQs say the levy itself is subject to VAT and the VAT element must be shown clearly on invoices and receipts. In Wales, the Welsh Government says VAT applies to the total amount guests pay for their stay, including Visitor Levy if you pass its costs on. Ask HMRC or an accountant about your own case."),
    ("Can I absorb the levy instead of charging the guest?", "Yes, but you still owe it. Edinburgh's guide says whether or not to pass on the amount is a matter for accommodation providers to decide. The Welsh Government says that if you absorb the levy you keep the same prices and do not add any levy fees, but you are still responsible for paying the levy."),
    ("Do I refund the levy if a guest cancels?", "In Wales, the Welsh Government says that if you charge the levy in advance you should refund your visitors if they cancel their booking or do not show up. In Scotland, VisitScotland's FAQs say that if you refund the levy in full, including VAT, because of a cancellation or no-show, you do not need to pay VAT to HMRC on the refunded amount."),
]
guide("showing-the-visitor-levy-in-your-prices/", "Showing the visitor levy in your prices, on booking sites and on the bill",
      "Plain guide for holiday let hosts in Scotland and Wales: how the visitor levy must be shown in the price a guest sees when booking, on booking sites and on the bill, with the official wording.",
      sl_body, sl_faq, SL["sources"])

# ---------- Airbnb, Booking.com and Vrbo ----------
# The company pages are NOT official pages. They are quoted briefly, listed apart from the official sources, and every
# line about them says whose page it is. Read each company page again when the place's own pages are read again.
BK = facts["booking_sites"]
BKQ = BK["quotes"]
def co(key, text):
    return a(key, text)
bk_rows = "\n".join(f'<tr><td>{e(r["place"])}</td><td>{e(r["rate"])}</td><td>{e(r["says"])} ({co(r["source"], "Booking.com's page")})</td></tr>' for r in BK["booking_com_pages_in_our_words"])
bk_company = "\n".join(
    f'<li><a href="{e(SOURCES[k]["url"])}" rel="noopener">{e(SOURCES[k]["name"])}</a>' +
    ("" if SOURCES[k]["page_date"] == "no date shown" else " (" + e(SOURCES[k]["page_date"].replace("no date shown: ", "")) + ")") + "</li>"
    for k in BK["company_sources"])
bk_body = f"""<h1>Airbnb, Booking.com and Vrbo: who pays the visitor levy to the council?</h1>
<p class="lead">You do. None of the three sends the levy to the council for you. Each company's own help page says the host must put the levy into the price and pay the council. This page sets out what each company says it does, next to what the official pages say, and where the two do not match.</p>
{facts_dl([("Who pays the council", "You, the host, whichever site took the booking"), ("Airbnb (Edinburgh)", "Says it has no system to pay the council for you"), ("Booking.com", "Counts part of your rate as levy. You still pay the council"), ("Vrbo (Edinburgh)", "Says to put the levy into your rates"), ("Cleaning between guests", "VisitScotland: can count as part of the price the levy is on"), ("Commission", "Check your council. Aberdeen says it is included")])}
<div class="note"><b>These are company pages, not official ones.</b> Host Rules Check is not connected with Airbnb, Booking.com or Vrbo. We read each company's public help page on {CHECKED}. A company can change its page or its system at any time, so look at your own account as well. Where a company page and your council's page differ, the council's page is the one that counts.</div>

<h2 id="official">First, what the official pages say</h2>
<ul>
<li>VisitScotland's FAQs for accommodation providers: "{e(SLQ["faq_liable"])}"</li>
<li>Aberdeen City Council's questions and answers: "{e(AQ["faq_responsible"])}"</li>
<li>Stirling Council's paper for hosts, on the duty to send returns and pay: "{e(SQ["ip_third_party"])}"</li>
<li>The Welsh Revenue Authority's guidance: "{e(WAQ["lt_third_rely"])}"</li>
</ul>
<p>So a booking site may help with the sum or the price, but the return and the payment to the council are yours.</p>

<h2 id="airbnb">Airbnb</h2>
<p>Airbnb has a help page for Edinburgh: {co("co_airbnb_edinburgh", "Frequently asked questions about the Edinburgh Visitor Levy")}. It shows no date.</p>
<ul>
<li><b>Who pays the council.</b> "{e(BKQ["airbnb_obligation"])}" It adds that "{e(BKQ["airbnb_no_system"])}".</li>
<li><b>Bookings made before the start day.</b> For stays on or after 24 July 2026 that were booked from 1 October 2025 to 23 July 2026, the page says "{e(BKQ["airbnb_calendar"])}".</li>
<li><b>Bookings made from the start day.</b> "{e(BKQ["airbnb_tool"])}" The page says more details will follow. It does not say whether the tool is now open to Edinburgh hosts.</li>
<li><b>Asking the guest for the levy later.</b> "{e(BKQ["airbnb_not_separately"])}" The page says the levy has to come out of what you receive for the booking.</li>
<li><b>What the 5% is charged on.</b> "{e(BKQ["airbnb_fees"])}" See <a href="#cleaning">cleaning fees</a> below.</li>
</ul>
<p>Airbnb's general page, {co("co_airbnb_taxes", "Adding taxes to a home listing")}, describes a tool that lets a host add a tax to a listing as a percentage or a fixed amount. Of taxes added this way it says: "{e(BKQ["airbnb_tool_sent"])}" It also says your total price goes up after you add a tax, so if the tax was already inside your nightly price you will have to adjust that price. That page is written for hosts everywhere and does not mention Edinburgh.</p>

<h2 id="booking-com">Booking.com</h2>
<p>Booking.com has a page for each of three places. Each says the same three things: it counts a share of your nightly rate as visitor levy, the price must include the levy, and you pay the council.</p>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>Share of the rate</th><th>What its page says</th></tr></thead>
<tbody>
{bk_rows}
</tbody></table></div>
<ul>
<li><b>The price.</b> "{e(BKQ["booking_must_include"])}", whether you take the payment or Booking.com does.</li>
<li><b>Its figure can be too high.</b> The pages say its system joins your room rate and any extras, such as breakfast or parking, into one nightly price, and works out the levy on the whole of it. "{e(BKQ["booking_higher"])}", unless you do not charge for extras separately.</li>
<li><b>The right figure is yours to work out.</b> "{e(BKQ["booking_responsible"])}"</li>
<li><b>Commission.</b> The Aberdeen and West Dunbartonshire pages list this among their main points: "{e(BKQ["booking_commission"])}" They do not show the sum.</li>
</ul>

<h2 id="vrbo">Vrbo</h2>
<p>Vrbo has a help page for Edinburgh: {co("co_vrbo_edinburgh", "About the Edinburgh Visitor Levy")}. It shows no date.</p>
<ul>
<li>For properties in Edinburgh, "{e(BKQ["vrbo_update"])}".</li>
<li>"{e(BKQ["vrbo_recognize"])}"</li>
<li>"{e(BKQ["vrbo_cover"])}"</li>
</ul>
<p>The page does not say that Vrbo pays the council. It points hosts to the council's own pages.</p>

<h2 id="differ">Where the company pages and the official pages do not match</h2>
<ul>
<li><b>Collecting the levy from the guest on arrival.</b> Airbnb's page says not to ask the guest for more money after they have paid. VisitScotland's FAQs say: "{e(SLQ["faq_collect_later"])}" Both agree on the main point, in VisitScotland's words: "{e(SLQ["faq_third_party_price"])}" The safe course on any site is to put the levy into the price before the guest books.</li>
<li><b>Booking.com's figure and the figure you owe.</b> Booking.com says its own figure may be higher than what you owe, because it includes extras. The levy is due on the accommodation only. Keep your own sum for each booking and use that on your return. Our <a href="../visitor-levy-calculator/">levy calculator</a> works out one stay.</li>
<li><b>West Dunbartonshire: the day bookings start to count.</b> Booking.com's page gives 1 July 2027 only. {WD_C}: "{e(WQ["bookings_rule"])}" So a booking you take now for July 2027 is already inside the levy, whatever a booking site shows. Our <a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire guide</a> has a checker for this.</li>
<li><b>Old wording on Airbnb's page.</b> Parts of Airbnb's Edinburgh page read as if written before the levy began: it says a tool will be offered and that the council would publish more about its payment system in March 2026. Returns and payments now go through visitorlevy.scot. Our <a href="../edinburgh-visitor-levy/">Edinburgh guide</a> has the dates.</li>
</ul>

<h2 id="cleaning">Is the levy charged on a cleaning fee?</h2>
<p>Airbnb's Edinburgh page says the 5% applies to all the fees you charge the guest and names cleaning fees.</p>
<p>VisitScotland's FAQs (version 2, August 2026) say the Act does not define this, but "{e(BKQ["vs_routinely"])}". "{e(BKQ["vs_not_optional"])}" The first example they give is "{e(BKQ["vs_cleaning"])}".</p>
<p>Extras a guest chooses are different: "{e(BKQ["vs_optional"])}"</p>
<p>So a cleaning charge that every guest has to pay is likely to be part of the price the levy is worked out on, and an extra a guest chooses to add is likely not to be. These are VisitScotland's words for Scotland as a whole, not a ruling by your council. If your cleaning charge is unusual, ask the council. More on <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a>.</p>

<h2 id="commission">Is the levy charged on the booking site's commission?</h2>
<p>VisitScotland's FAQs: "{e(BKQ["vs_commission_full"])}" On agency fees they say: "{e(BKQ["vs_agency"])}"</p>
<p>Aberdeen is firmer. The council's {a("aberdeen_guide", "Guide to the Aberdeen Visitor Levy")} says: "{e(AQ["g_commission"])}"</p>
<p>So in Aberdeen work out the levy on the price the guest paid for the accommodation, not on what reaches you after commission. Elsewhere in Scotland, look for a line on commission in your council's guide. If there is none, pick one way, use it for every booking and keep a note of why.</p>

<h2 id="wales">Wales</h2>
<p>None of the company pages we read mentions the Welsh levy or the Welsh register. {WG2}: "{e(WAQ["platform"])}" "{e(WAQ["platform_check"])}" The Welsh Revenue Authority's guidance says: "{e(WAQ["lt_platform_check"])}"</p>
<p>Registering with the Welsh Revenue Authority by 31 March 2027 is the host's job on every site. Our <a href="../register-holiday-let-wales/">Wales register checker</a> goes through it.</p>

<h2 id="do">What to do, site by site</h2>
<p>These are our own suggestions, drawn from the pages above. They are not rules.</p>
<ol>
<li>On each site, open a test booking as a guest would see it, for a date after your start day. Check that the total includes the levy.</li>
<li>Find out from your own account whether the site adds the levy as its own line or expects it inside your nightly rate. Do not have it in both.</li>
<li>For every booking, write down the price of the accommodation alone, before VAT, and your own levy sum. Use your figure on the return, not the site's.</li>
<li>If you charge every guest for cleaning, treat it as part of the accommodation price unless your council tells you otherwise.</li>
<li>Check bookings already taken for stays after your start day. Our place guides each have a "Does this booking count?" checker.</li>
<li>Keep the site's payout statements with your levy records.</li>
</ol>

<h2 id="not-said">What we could not find</h2>
{ul(BK["pages_do_not_say"])}

<h2 id="company-pages">The company pages we read</h2>
<p>All read on {CHECKED}. They are the companies' own help pages, not official pages.</p>
<ul>
{bk_company}
</ul>
"""
bk_faq = [
    ("Does Airbnb pay the Edinburgh visitor levy to the council for me?", "No. Airbnb's own help page for Edinburgh says the obligation is on the host to collect the levy and pay it to the City of Edinburgh Council, and that there are no systems in place that would allow Airbnb to pay it automatically on the host's behalf."),
    ("Does Booking.com collect the Glasgow visitor levy?", "It does not pay the council for you. Booking.com's page says that from 1 April 2026 it counts 5% of the nightly rate for Glasgow properties as visitor levy, and that the price shown to guests must include the levy. It says the host is responsible for updating rates to include the levy and for paying it to the council."),
    ("Booking.com's levy figure is higher than mine. Which do I use?", "Yours, if it is worked out on the accommodation alone. Booking.com's pages say its system works out the levy on the whole nightly price including extras such as breakfast or parking, so its figure may be higher than what you owe, and that you are responsible for paying the correct levy on your room-only price."),
    ("Is the visitor levy charged on my cleaning fee?", "In Scotland, VisitScotland's FAQs say services routinely included in the price should be counted as part of the accommodation cost, and give standard cleaning between visitors as an example. Extras a guest chooses to add would not usually count. Ask your council if your charge is unusual."),
    ("Is the levy worked out before or after the booking site's commission?", "VisitScotland's FAQs say the Act does not say whether commission is included, and that it is for the host to be able to show the approach taken. Aberdeen's guide says the levy is worked out on the accommodation price including any commission that forms part of it. Check your own council's guide."),
    ("Can I ask an Airbnb guest to pay the levy when they arrive?", "Airbnb's Edinburgh page says you should not ask the guest for more money to cover the levy on top of what they have paid. VisitScotland's FAQs say the total price shown at the time of booking must always include the levy. Put the levy into the price before the guest books."),
    ("Does Vrbo add the Edinburgh levy for me?", "Vrbo's help page says hosts with properties in Edinburgh must update their rates in the Vrbo owner dashboard to include the levy, and that its systems treat 5% of the rate as the levy. It says that if you do not include the levy in your rates you may have to cover the cost yourself."),
]
guide("airbnb-booking-com-vrbo-visitor-levy/", "Airbnb, Booking.com and Vrbo: who pays the visitor levy?",
      "What Airbnb, Booking.com and Vrbo each say they do about the visitor levy in Edinburgh, Glasgow, Aberdeen and West Dunbartonshire, and what the host must still do: pay the council, check the figure, cleaning fees and commission.",
      bk_body, bk_faq, BK["sources"])

# ---------- What the levy is charged on ----------
# Scotland's percentage schemes. Every rule is a quoted line from VisitScotland's FAQs (version 2) or a council's own page.
CO = facts["charged_on"]
COQ = CO["quotes"]
CO_JS = r"""
function gbp(x){return '£'+x.toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function num(id){var v=parseFloat(document.getElementById(id).value);return isNaN(v)?null:v;}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function cobox(cls,big,lines){return '<div class="result'+(cls?' '+cls:'')+'"><div class="big">'+esc(big)+'</div><ul>'+lines.map(function(l){return '<li>'+l+'</li>';}).join('')+'</ul></div>';}
function cocalc(){
  var o=document.getElementById('coout'),price=num('coprice'),people=num('copeople'),nights=num('conights'),bf=num('cobf'),rate=parseFloat(document.getElementById('corate').value);
  if(price===null||price<=0){o.innerHTML=cobox('warn','Put in the price of the stay',['Use the whole price for the stay before VAT, with breakfast in it.']);return;}
  if(!(people>=1)||!(nights>=1)||people%1!==0||nights%1!==0){o.innerHTML=cobox('warn','Put in the people and the nights',['Use whole numbers, 1 or more.']);return;}
  if(bf===null||bf<0){o.innerHTML=cobox('warn','Put in a value for one breakfast',['Use the price you charge, or would charge, one person for breakfast. Put 0 if no breakfast is included.']);return;}
  var off=bf*people*nights;
  if(off>=price){o.innerHTML=cobox('warn','The breakfasts come to as much as the whole price',['Check the figures. '+gbp(bf)+' for '+people+' '+(people===1?'person':'people')+' over '+nights+' '+(nights===1?'night':'nights')+' is '+gbp(off)+'.']);return;}
  var portion=price-off,levy=Math.round(portion*rate)/100;
  o.innerHTML=cobox('','Levy at '+rate+'%: '+gbp(levy),[
    'Breakfast taken off: '+gbp(bf)+' x '+people+' x '+nights+' = '+gbp(off)+'.',
    'Accommodation portion: '+gbp(price)+' less '+gbp(off)+' = '+gbp(portion)+'.',
    'Levy: '+rate+'% of '+gbp(portion)+' = '+gbp(levy)+'.',
    'This follows the method in VisitScotland\'s FAQs. It does not apply Edinburgh\'s limit of 5 nights in a row or tell you whether the booking counts: use the <a href="../visitor-levy-calculator/">levy calculator</a> and your place\'s guide for those.',
    'Keep a note of the breakfast value you use and use the same one for every like booking.']);
}
document.getElementById('cogo').addEventListener('click',cocalc);
"""
co_body = f"""<h1>What the visitor levy is charged on: breakfast, cleaning, parking and commission</h1>
<p class="lead">In Scotland's percentage schemes the levy is worked out on the price of the accommodation alone, before VAT. Meals, parking and other extras come out. Things every guest gets as part of the price, such as cleaning between stays, stay in. This page sets out the official wording, with a small sum for a rate that includes breakfast.</p>
{facts_dl([("Charged on", "The accommodation only, before VAT"), ("Left out by law", "Meals and drinks, parking, laundry, entertainment, transport"), ("Usually left in", "Cleaning between guests, heating and power, WiFi, soap, a welcome pack"), ("Breakfast in the rate", "Take a fair value off first"), ("Extras a guest chooses", "Usually left out"), ("Commission", "Not settled by the Act. Check your council"), ("Whole house let to a group", "On the price of the unit, not per person"), ("Wales", "Different: an amount per person per night")])}
<div class="card" id="breakfast-sum">
<h2 style="margin-top:0">A rate that includes breakfast: the sum</h2>
<p>Nothing you type leaves your phone or computer.</p>
<label for="coprice">Price of the whole stay before VAT, breakfast included (£)</label>
<input type="number" id="coprice" min="0" step="0.01" inputmode="decimal">
<label for="copeople">People who get breakfast</label>
<input type="number" id="copeople" min="1" step="1" inputmode="numeric" value="2">
<label for="conights">Nights</label>
<input type="number" id="conights" min="1" step="1" inputmode="numeric" value="1">
<label for="cobf">Value of one breakfast for one person (£)</label>
<input type="number" id="cobf" min="0" step="0.01" inputmode="decimal">
<p class="hint">The price you charge for breakfast by itself, or a fair value if you never sell it separately.</p>
<label for="corate">Levy rate</label>
<select id="corate"><option value="5">5% (Edinburgh, Glasgow, West Dunbartonshire)</option><option value="7">7% (Aberdeen)</option><option value="3">3% (Stirling)</option></select>
<button type="button" id="cogo">Work it out</button>
<div id="coout" aria-live="polite"></div>
</div>

<h2 id="rule">The rule</h2>
<p>{a("vs_faq_v2", "VisitScotland's FAQs for accommodation providers")} (version 2, August 2026) put it this way:</p>
<p class="q">"{e(COQ["portion"])}"</p>
<p class="q">"{e(COQ["act_excludes"])}"</p>
<p class="q">"{e(COQ["separate"])}"</p>
<p>On parking, the list in the FAQs reads: "{e(COQ["parking_exception"])}". So a parking space that is itself the place to stay overnight is not treated as an extra.</p>
<p>Getting it right is the host's job: "{e(COQ["your_job"])}"</p>

<h2 id="left-in">What stays in the price</h2>
<p>The FAQs say the Act does not define this, but "{e(BKQ["vs_routinely"])}". "{e(BKQ["vs_not_optional"])}"</p>
<p>The examples they give:</p>
{ul(CO["counted_in_examples"])}
<p>So a cleaning charge that every guest has to pay is likely to be part of the price the levy is worked out on, even if you show it as its own line.</p>

<h2 id="left-out">Extras a guest chooses</h2>
<p class="q">"{e(BKQ["vs_optional"])}"</p>
<p>The test in both answers is the same: can the guest have the stay without it? If not, it is probably part of the accommodation price.</p>

<h2 id="breakfast">Breakfast inside the rate</h2>
<p class="q">"{e(COQ["breakfast_methods"])}"</p>
<p>The two options they give:</p>
<ul>
<li>"{e(COQ["breakfast_separately"])}"</li>
<li>"{e(COQ["breakfast_included"])}"</li>
</ul>
<p>Their example, in our words: {e(CO["breakfast_example_in_our_words"])}</p>
<p>Whichever way you choose, the FAQs say it should be applied consistently, recorded accurately and capable of being explained to your council. Aberdeen's questions and answers make a similar point: "{e(AQ["faq_portion"])}"</p>

<h2 id="whole-unit">A whole house or flat let to a group</h2>
<p class="q">"{e(COQ["unit"])}"</p>
<p>Their example, in our words: {e(CO["unit_example_in_our_words"])} "{e(COQ["always"])}"</p>

<h2 id="commission">Commission and agency fees</h2>
<p class="q">"{e(BKQ["vs_commission_full"])}"</p>
<p>Their two examples, in our words: {e(CO["commission_examples_in_our_words"])}</p>
<p>On agency fees: "{e(BKQ["vs_agency"])}" The FAQs tell hosts to look at their council's own scheme and guidance, which may say more.</p>
<p>Aberdeen's does. The council's {a("aberdeen_guide", "Guide to the Aberdeen Visitor Levy")} says: "{e(AQ["g_commission"])}"</p>
<p>What each booking company says it does is on our page <a href="../airbnb-booking-com-vrbo-visitor-levy/">Airbnb, Booking.com and Vrbo: who pays the levy?</a></p>

<h2 id="councils">Each council's own line</h2>
<ul>
<li><b><a href="../edinburgh-visitor-levy/">Edinburgh</a>.</b> {ED_C}: "{e(EQ["rate"])}" And: "{e(EQ["extras"])}"</li>
<li><b><a href="../glasgow-visitor-levy/">Glasgow</a>.</b> {GL_C}: "{e(GQ["rate"])}" The council's User Guide gives these as examples of what is not included: {e(", ".join(x[0].lower() + x[1:] for x in GL["not_in_the_sum"]))}.</li>
<li><b><a href="../aberdeen-visitor-levy/">Aberdeen</a>.</b> {AB_C}: "{e(AQ["summary"])}"</li>
<li><b><a href="../stirling-visitor-levy/">Stirling</a>.</b> {ST_C}: "{e(SQ["rate"])}" The council says the levy applies to the accommodation only, and not to: {e(", ".join(ST["left_out_of_the_sum"]))}.</li>
<li><b><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a>.</b> The council says the levy will be charged before VAT and "{e(WQ["extras"])}"</li>
</ul>

<h2 id="records">Keep a note of how you did it</h2>
<p class="q">"{e(COQ["best_placed"])}" "{e(COQ["consistent"])}"</p>
<p>"{e(COQ["records_five"])}" "{e(COQ["evidence"])}"</p>
<p>Among the records the FAQs list: "{e(COQ["breakfast_note"])}". Each council sets its own period for keeping records: our page on <a href="../visitor-levy-records-and-returns/">records and returns</a> has them, with a free record sheet.</p>

<h2 id="vat">VAT</h2>
<p>The price to use is the price before VAT. Whether VAT is then charged on the levy, and what the levy does to a small host's turnover, is on our page <a href="../vat-and-the-visitor-levy/">VAT and the visitor levy</a>.</p>

<h2 id="wales">Wales works differently</h2>
<p>None of this applies in Wales. There the levy is a fixed amount for each person for each night, so the price of the stay, breakfast and cleaning do not come into the sum. Our <a href="../cardiff-visitor-levy/">Cardiff guide</a> and <a href="../wales-visitor-levy-and-register/">Wales guide</a> have the rates.</p>

<h2 id="not-said">What the pages we read do not say</h2>
{ul(CO["pages_do_not_say"])}
"""
co_faq = [
    ("Is the visitor levy charged on breakfast?", "No. In Scotland's percentage schemes the levy is on the accommodation only, and VisitScotland's FAQs say the Act leaves out any amount attributed to meals or drinks. If breakfast is inside your rate, the FAQs say you can take off the price you normally charge for it, or a reasonable value, before working out the levy."),
    ("Is the visitor levy charged on a cleaning fee?", "Usually yes, if every guest has to pay it. VisitScotland's FAQs say services routinely included in the room or unit price should be counted as part of the accommodation cost, and give standard cleaning between visitors as an example."),
    ("Is the visitor levy charged on parking?", "Not where parking is an extra. VisitScotland's FAQs list parking among the things the accommodation portion does not include, other than a parking area provided as overnight accommodation."),
    ("How do I split a bed and breakfast rate?", "VisitScotland's example: two visitors pay £150 before VAT for one night with breakfast, and the provider normally charges £15 a person for breakfast. The accommodation portion is £120, and at 5% the levy is £6. Use the same method for every like booking and keep a note of it."),
    ("Is the levy per person or per property for a large holiday let?", "In Scotland's percentage schemes it is on the price of the unit. VisitScotland's FAQs say the levy applies to the cost of the accommodation unit, not per person or per room. Their example is a property sleeping 10 booked for £3,000 for 5 nights: at 5% the levy is £150."),
    ("Is the levy worked out before or after a booking site's commission?", "VisitScotland's FAQs say the Act does not say whether commission is included, and that it is for the host to be able to show the approach taken. Aberdeen's guide says the levy is worked out on the accommodation price including any commission that forms part of it. Check your own council's guide."),
    ("Is the levy charged on early check-in or towel hire?", "Not usually. VisitScotland's FAQs say that in most cases optional extras, such as towel hire, early check-in or anything a visitor chooses to add on, would not be considered part of the accommodation portion."),
]
guide("what-the-visitor-levy-is-charged-on/", "What is the visitor levy charged on? Breakfast, cleaning, parking",
      "What counts in the price the Scottish visitor levy is worked out on: breakfast inside the rate, cleaning charges, parking, extras a guest chooses, commission and whole-house lets, with the official wording and a free sum.",
      co_body, co_faq, CO["sources"], CO_JS)

# ---------- VAT and the visitor levy ----------
# Every rule is a quoted line from an official page. The sum compares the host's own figures with the threshold read on GOV.UK. Not tax advice.
VT = facts["vat_and_levy"]
VTQ = VT["quotes"]
RRQ = facts["records_and_returns"]["quotes"]
VT_JS = r"""
function gbp(x){return '£'+x.toLocaleString('en-GB',{minimumFractionDigits:2,maximumFractionDigits:2});}
function num(id){var s=document.getElementById(id).value;if(s==='')return null;var v=parseFloat(s);return isNaN(v)?null:v;}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function vtbox(cls,big,lines){return '<div class="result'+(cls?' '+cls:'')+'"><div class="big">'+esc(big)+'</div><ul>'+lines.map(function(l){return '<li>'+l+'</li>';}).join('')+'</ul></div>';}
var VT_LIMIT=__LIMIT__;
function vtshow(){var own=document.getElementById('vtrate').value==='own';document.getElementById('vtownwrap').style.display=own?'block':'none';document.getElementById('vtaccwrap').style.display=own?'none':'block';}
function vtcalc(){
  var o=document.getElementById('vtout'),sales=num('vtsales'),acc=num('vtacc'),r=document.getElementById('vtrate').value,own=num('vtown'),levy,how;
  if(sales===null||sales<0){o.innerHTML=vtbox('warn','Put in your sales for the last 12 months',['Use everything your business sold in the last 12 months that VAT would apply to, before any levy.']);return;}
  if(r==='own'){
    if(own===null||own<0){o.innerHTML=vtbox('warn','Put in the levy for the 12 months',['Use the levy you charged your guests, or expect to charge them, over 12 months.']);return;}
    levy=own;how='Levy charged to guests, as you typed it: '+gbp(levy)+'.';
  }else{
    if(acc===null||acc<0){o.innerHTML=vtbox('warn','Put in the part that was overnight stays',['Use the part of your sales that was for overnight stays in a place with a levy.']);return;}
    if(acc>sales){o.innerHTML=vtbox('warn','The overnight stays are more than the total',['The part for overnight stays cannot be bigger than all your sales. Check the two figures.']);return;}
    levy=Math.round(acc*parseFloat(r))/100;how='Levy at '+r+'% of '+gbp(acc)+': '+gbp(levy)+'.';
  }
  var total=sales+levy,gap=VT_LIMIT-total,lines=['Sales before the levy: '+gbp(sales)+'.',how,'Together: '+gbp(total)+'. GOV.UK gives the threshold as '+gbp(VT_LIMIT)+' of taxable turnover in the last 12 months.'];
  var tail='This is a rough sum on your own figures, not tax advice. GOV.UK words the test as the last 12 months, so do the sum again as the months go by, and ask HMRC or an accountant.';
  if(sales>VT_LIMIT){lines.push('Your sales are over the threshold before any levy is added.');lines.push(tail);o.innerHTML=vtbox('bad','Over the threshold without the levy',lines);return;}
  if(total>VT_LIMIT){lines.push('On these figures the levy is what takes you over: without it you are '+gbp(VT_LIMIT-sales)+' under.');lines.push('GOV.UK says you have to register within 30 days of the end of the month when you went over the threshold.');lines.push(tail);o.innerHTML=vtbox('bad','With the levy: '+gbp(total-VT_LIMIT)+' over the threshold',lines);return;}
  if(gap<=VT_LIMIT*0.1){lines.push('You are within a tenth of the threshold. A busier month or a price rise could take you over.');lines.push(tail);o.innerHTML=vtbox('warn','With the levy: '+gbp(gap)+' under the threshold',lines);return;}
  lines.push(tail);o.innerHTML=vtbox('','With the levy: '+gbp(gap)+' under the threshold',lines);
}
document.getElementById('vtrate').addEventListener('change',vtshow);
document.getElementById('vtgo').addEventListener('click',vtcalc);
vtshow();
""".replace("__LIMIT__", str(int(VT["threshold_gbp"])))
VT_LIMIT_TXT = f"£{int(VT['threshold_gbp']):,}"
vt_gl = GL["council_example"]
vt_ab = AB["faq_example"]
vt_body = f"""<h1>VAT and the visitor levy: is there VAT on it, and does it count towards the threshold?</h1>
<p class="lead">The official pages in Scotland and Wales say the same two things. A host who is registered for VAT charges VAT on the levy as well as on the room. A host who is not registered charges no VAT, but the levy still counts towards the turnover that decides whether they must register. This page sets out the wording, the councils' own worked examples, and a small sum for hosts near the {VT_LIMIT_TXT} threshold. It is not tax advice.</p>
{facts_dl([("Levy worked out on", "The price before VAT (Scotland)"), ("VAT on the levy", "Yes, if you are VAT-registered"), ("Not VAT-registered", "No VAT to charge, but the levy counts towards your taxable turnover"), ("VAT registration threshold", f"{VT_LIMIT_TXT} of taxable turnover in 12 months (GOV.UK, read {CHECKED})"), ("On a levy return", "Figures before VAT (Scotland). No VAT on the return (Wales)"), ("Who to ask", "HMRC or an accountant")])}
<div class="card" id="threshold-sum">
<h2 style="margin-top:0">Could the levy take you over the VAT threshold?</h2>
<p>For hosts who are not registered for VAT. Nothing you type leaves your phone or computer.</p>
<label for="vtsales">Your sales in the last 12 months, before any levy (£)</label>
<input type="number" id="vtsales" min="0" step="0.01" inputmode="decimal">
<p class="hint">Everything your business sold that VAT would apply to if you were registered, not only the overnight stays.</p>
<label for="vtrate">Levy</label>
<select id="vtrate"><option value="5">5% (Edinburgh, Glasgow, West Dunbartonshire)</option><option value="7">7% (Aberdeen)</option><option value="3">3% (Stirling)</option><option value="own">Wales, or I will type the levy myself</option></select>
<div id="vtaccwrap">
<label for="vtacc">Of those sales, the part for overnight stays in a place with a levy (£)</label>
<input type="number" id="vtacc" min="0" step="0.01" inputmode="decimal">
<p class="hint">Leave out meals, parking and other extras: the levy is not charged on them.</p>
</div>
<div id="vtownwrap" style="display:none">
<label for="vtown">Levy charged to guests over the 12 months (£)</label>
<input type="number" id="vtown" min="0" step="0.01" inputmode="decimal">
<p class="hint">In Wales the levy is an amount for each person for each night. Our <a href="../visitor-levy-calculator/">levy calculator</a> works it out for one stay.</p>
</div>
<button type="button" id="vtgo">Work it out</button>
<div id="vtout" aria-live="polite"></div>
</div>

<h2 id="before-vat">First, the levy is worked out before VAT</h2>
<p>In Scotland's percentage schemes the levy is a percentage of the price of the accommodation with no VAT in it.</p>
<ul>
<li>{ED_C}: "{e(EQ["rate"])}"</li>
<li>{GL_C}: "{e(GQ["rate"])}"</li>
<li>Stirling Council says its levy is "charged before VAT", and West Dunbartonshire Council says: "{e(WQ["before_vat"])}".</li>
</ul>
<p>In Wales the levy is a fixed amount for each person for each night, so the price of the stay does not come into it.</p>

<h2 id="registered">If you are registered for VAT: VAT is charged on the levy</h2>
<p>{a("vs_faq_v2", "VisitScotland's FAQs for accommodation providers")} (version 2, August 2026) say of a VAT-registered provider: "{e(SLQ["faq_vat"])}"</p>
<p>Aberdeen City Council's {a("aberdeen_faq", "questions and answers")} (14 September 2026): "{e(AQ["faq_vat"].split(" For providers who are not")[0])}" And on the bill: "{e(AQ["faq_vat_line"])}"</p>
<p>Stirling Council: "{e(SQ["rate"].split(". ", 1)[1])}" Its information for accommodation providers adds: "{e(SQ["ip_vat"].split(". ")[0])}."</p>
<p>Cardiff Council: "{e(CQ["vat"])}"</p>
<p>The Welsh Government's page on {a("wales_vat", "applying VAT to Visitor Levy")}: "{e(WAQ["vat_total"])}" "{e(WAQ["vat_includes"])}"</p>
<p>So the order, in our words, is: work out the levy on the price before VAT, add the levy to the price, then work out VAT on the two together.</p>

<h2 id="examples">The councils' own worked examples</h2>
<p><b>Stirling (3%).</b> {e(ST["council_example"])}</p>
<p><b>Aberdeen (7%).</b> From the council's questions and answers, for a VAT-registered hotel: a room at {e(vt_ab["room_before_vat"])} before VAT, a levy of {e(vt_ab["levy"])}, VAT worked out on {e(vt_ab["vat_applies_to"])}, which is {e(vt_ab["vat"])}. The guest pays {e(vt_ab["total_paid"])} and {e(vt_ab["levy_sent"])} is sent to the council as levy.</p>
<p><b>Glasgow (5%).</b> From the council's User Guide (October 2025), for a hotel registered for VAT and a stay of one night:</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>Item</th><th>Before VAT</th><th>VAT (20%)</th><th>Total</th></tr></thead>
<tbody>
{"".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in vt_gl["rows"])}
<tr><td><b>Total paid by the guest</b></td><td></td><td></td><td><b>{e(vt_gl["total_paid_by_guest"])}</b></td></tr>
<tr><td>Sent to Glasgow City Council</td><td></td><td></td><td>{e(vt_gl["to_the_council"])}</td></tr>
<tr><td>Sent to HMRC as VAT</td><td></td><td></td><td>{e(vt_gl["to_hmrc_vat"])}</td></tr>
</tbody></table></div>
<p>In Glasgow's example breakfast is left out of the levy but still has VAT on it. Our page on <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a> covers breakfast, cleaning and commission.</p>

<h2 id="not-registered">If you are not registered for VAT</h2>
<p>You still have to charge the levy. {ED_C}: "{e(EQ["small_hosts"])}" Glasgow's User Guide: "{e(GQ["ug_small"])}" Aberdeen City Council: "{e(AQ["vat"])}" West Dunbartonshire Council: "{e(WQ["small_hosts"])}"</p>
<p>You do not add VAT to it. But it is not left out of your turnover:</p>
<ul>
<li>Aberdeen's questions and answers: "{e("For providers who are not" + AQ["faq_vat"].split(" For providers who are not")[1])}"</li>
<li>VisitScotland's FAQs: "{e(SLQ["faq_turnover"])}"</li>
<li>The Welsh Government: "{e(VTQ["wales_raise"])}" "{e(VTQ["wales_may_register"])}"</li>
</ul>

<h2 id="threshold">The VAT threshold</h2>
<p>{e(VT["govuk_in_our_words"])} The pages are {a("govuk_register_for_vat", "Register for VAT")} and {a("govuk_vat_thresholds", "VAT thresholds")}, read on {CHECKED}.</p>
<p>On timing GOV.UK says: "{e(VTQ["govuk_30_days"])}" "{e(VTQ["govuk_effective"])}"</p>
<p><b>An example of our own, not from an official page.</b> {e(VT["our_example"])} So a host who has been comfortably under the threshold for years can be taken over it by the levy alone. The sum at the top of this page does this for your own figures.</p>

<h2 id="returns">What goes on a levy return</h2>
<p><b>Scotland.</b> The help pages of {a("visitorlevy_scot_help", "visitorlevy.scot")}, the national returns service, say of the accommodation figure on a return: "{e(RRQ["vl_accommodation_only"])}" "{e(RRQ["vl_net"])}" VisitScotland's FAQs add: "{e(RRQ["vs2_records_vat"])}"</p>
<p><b>Wales.</b> "{e(WAQ["vat_returns"])}" {e(VT["wales_who_gets_what_in_our_words"])}</p>
<p>What to keep and when each return is due is on our page on <a href="../visitor-levy-records-and-returns/">records and returns</a>.</p>

<h2 id="refunds">If you refund the levy</h2>
<p>VisitScotland's FAQs: "{e(SLQ["faq_refund_vat"])}"</p>
<p>Who can claim the levy back, and from whom, is on our page on <a href="../visitor-levy-exemptions-and-refunds/">exemptions and refunds</a>.</p>

<h2 id="long-stays">Long stays</h2>
<p>The Welsh Government's page says: "{e(VTQ["wales_relief"])}" It points to HMRC's guidance on VAT for hotels and holiday accommodation, which we have not read for this page.</p>

<h2 id="fife">Fife's proposal</h2>
<p>Fife has not decided on a levy. Its draft scheme, which is a proposal only, says "{e(FIQ["vat"].rstrip("."))}". On refunds to people the law leaves out, the draft says "{e(FIQ["vat_not_back"].rstrip("."))}". Our <a href="../fife-visitor-levy/">Fife page</a> has the rest.</p>

<h2 id="advice">This is not tax advice</h2>
<p>The councils say the same of their own pages. Aberdeen's questions and answers: "{e(AQ["faq_not_tax_advice"])}" Stirling Council: "{e(SQ["ip_vat"].split(". ", 1)[1])}" The Welsh Government's page says you can get advice on VAT from HMRC or your accountant.</p>

<h2 id="not-said">What the pages we read do not say</h2>
{ul(VT["pages_do_not_say"])}
"""
vt_faq = [
    ("Is there VAT on the visitor levy?", "Yes, if you are registered for VAT. VisitScotland's FAQs say the levy itself is subject to VAT, Aberdeen City Council says it has the same VAT liability as the accommodation, Stirling Council says the levy is treated as income and is liable for VAT, and Cardiff Council says a VAT-registered provider must apply standard rate VAT to any amount collected for the levy."),
    ("Is the visitor levy worked out before or after VAT?", "Before, in Scotland. Edinburgh and Glasgow say their 5% is of the accommodation portion net of VAT, and Aberdeen, Stirling and West Dunbartonshire say the levy is charged before VAT. VAT is then worked out on the price and the levy together."),
    ("I am not VAT-registered. Do I charge VAT on the levy?", "No. Aberdeen City Council's questions and answers say that for providers who are not VAT-registered, VAT is not charged, but the levy still counts towards taxable turnover for VAT registration purposes. You still have to charge the levy itself."),
    ("Does the visitor levy count towards the VAT threshold?", "The official pages we read say it does. VisitScotland's FAQs say the levy still counts towards your taxable turnover, and the Welsh Government says that if you raise your prices or charge levy fees it will count towards your taxable turnover for VAT, and you may need to register."),
    ("What is the VAT registration threshold?", f"GOV.UK gave it as {VT_LIMIT_TXT} when we read the page on {CHECKED}: you must register if your total taxable turnover for the last 12 months goes over that, or if you expect it to go over that in the next 30 days."),
    ("Do I put VAT on my visitor levy return?", "No. In Scotland the national returns service says the accommodation figure on a return should be net of VAT. In Wales the Welsh Government says you must not include your VAT on your Visitor Levy returns: the levy goes to the Welsh Revenue Authority and VAT goes to HMRC."),
    ("If I refund the levy, what happens to the VAT?", "VisitScotland's FAQs say that if you refund the levy to the visitor in full, including VAT, because of a cancellation or no-show, you do not need to pay VAT to HMRC on the refunded amount."),
]
guide("vat-and-the-visitor-levy/", "VAT and the visitor levy: is there VAT on it? Does it count?",
      "Is VAT charged on the visitor levy, and does the levy count towards the VAT registration threshold? The official wording for Scotland and Wales, the councils' worked examples, and a free sum for small hosts.",
      vt_body, vt_faq, VT["sources"], VT_JS)

# ---------- Wales, council by council ----------
# Each council's answer is what its own page said when it was read (wales_councils in facts.json). None but Cardiff has an agreed levy.
WCQ = WC["guidance_quotes"]


def wc_block(n):
    c = WC[n]
    srcs = [c["source"]] + c.get("more_sources", [])
    links = ", ".join(a(k, SOURCES[k]["name"].split(": ", 1)[1]) + (" (" + SOURCES[k]["page_date"] + ")" if not SOURCES[k]["page_date"].startswith("no date") else " (no date on the page)") for k in srcs)
    return f'<h3 id="{c["id"]}">{e(c["shown"])}: {e(c["big"][0].lower() + c["big"][1:])}</h3>\n' + ul(c["lines"][:-1]) + f'\n<p class="hint">The council\'s own pages: {links}.</p>'


wc_rows = "\n".join(f'<tr><td class="n"><a href="#{WC[n]["id"]}">{e(WC[n]["shown"])}</a></td><td>{e(WC[n]["big"])}</td></tr>' for n in WC["order"])
wc_body = f"""<h1>Wales visitor levy, council by council</h1>
<p class="lead">In Wales each council chooses whether to charge a visitor levy. On {CHECKED} only Cardiff had agreed one. This page sets out what other Welsh councils have said on their own websites, and how much warning a council must give before a levy can start.</p>
{facts_dl([("Councils that will charge", "Cardiff, from " + day(CA["start"])), ("Councils consulting (Welsh Government list)", WA["councils_consulting"].rstrip(".")), ("Notice a council must give", "At least 12 months"), ("Days a levy can start", "1 April or 1 October"), ("Every host, levy or not", "Register by " + day(WA["register_by"]))])}
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>Council</th><th>Where it stands</th></tr></thead>
<tbody>
<tr><td class="n"><a href="../cardiff-visitor-levy/">Cardiff</a></td><td>Yes. The levy starts on {day(CA["start"])}, and bookings made on or after {day(CA["bookings_from"])} count</td></tr>
{wc_rows}
<tr><td class="n">The other 16 councils</td><td>Not on the Welsh Government's list as charging or consulting. We have not read a levy page from them</td></tr>
</tbody></table></div>

<h2 id="list">The Welsh Government's list</h2>
<p>The Welsh Government keeps a page called {a("wales_check", "Check if your council charges the levy")}. On {CHECKED} it gave Cardiff under "Councils that will charge Visitor Levy" and "None." under "Councils consulting on the levy". It is the first place to look.</p>
<p>If your place is in Cardiff, read our <a href="../cardiff-visitor-levy/">Cardiff guide</a>: bookings being taken now for stays from {day(CA["start"])} already count.</p>

<h2 id="councils">What five other councils have said</h2>
<p>None of these councils has agreed a levy. Each answer is from the council's own pages, read on {CHECKED}.</p>
{chr(10).join(wc_block(n) for n in WC["order"])}

<h2 id="notice">How much warning a council must give</h2>
<p>The Welsh Revenue Authority's technical guidance, {a("wales_levy_tech_introducing", "Introducing, changing, and abolishing the levy")} (last updated 6 October 2026), says "{e(WCQ["notice_12"].rstrip("."))}".</p>
{ul(WC["guidance_in_our_words"])}
<p>{e(WC["earliest_in_our_words"])}</p>
<p>The same guidance says a notice to change a levy must be published "{e(WCQ["change_6"].rstrip("."))}", and a notice to end one "{e(WCQ["abolish_12"].rstrip("."))}".</p>
<p>So a levy cannot arrive overnight. But the work starts before the start day. {WG}: "{e(WAQ["six_months"])}" In Cardiff, bookings made on or after {day(CA["bookings_from"])} count for a levy that starts on {day(CA["start"])}. When your council publishes a notice, look for that earlier day first.</p>

<h2 id="others">The other 16 councils</h2>
<p>We have not read a levy page from these councils, so we say nothing about them beyond the Welsh Government's list: {e(", ".join(WC["not_read"]))}.</p>
<p>If your council is one of them, look on its own website and on the Welsh Government's list.</p>

<h2 id="register">Whatever your council decides, you must register</h2>
<p>The register is separate from the levy and covers all of Wales. Every host who takes bookings for overnight stays must register their visitor accommodation by {day(WA["register_by"])}, levy or no levy. Our <a href="../register-holiday-let-wales/">register checker</a> asks four questions and takes you through the form, and our <a href="../wales-visitor-levy-and-register/">Wales guide</a> has the rest.</p>

<h2 id="not-said">What the pages we read do not say</h2>
{ul(WC["pages_do_not_say"])}
"""
wc_faq = [
    ("Which councils in Wales charge a visitor levy?", f"On {CHECKED} the Welsh Government's list gave only Cardiff, starting on {day(CA['start'])}, and no councils consulting."),
    ("Is there a visitor levy on Anglesey?", "No. Isle of Anglesey County Council's decision update of 24 September 2026 says Anglesey will not introduce a visitor levy at present because of the challenges already facing its tourism industry."),
    ("Is Gwynedd bringing in a visitor levy?", "It has not decided. Cyngor Gwynedd consulted from 20 May to 26 July 2026, and its page, last updated on 26 October 2026, says no decision has yet been made."),
    ("Is Conwy bringing in a visitor levy?", "Not for now. Conwy County Borough Council consulted from 20 May to 17 July 2026. On 24 September 2026 the Full Council resolved that the decision to implement a visitor levy be deferred until further evidence and experience is made available, and it gave no date for looking at it again."),
    ("Will Powys or Pembrokeshire charge a visitor levy?", "Neither has agreed one. Powys County Council's page says it has agreed not to implement a levy at this stage and that the earliest one could be introduced would be 2028. A statement on Pembrokeshire County Council's news site dated 2 April 2025 says it is not its intention to take a levy forward during this administration."),
    ("How much notice must a Welsh council give before a visitor levy starts?", "The Welsh Revenue Authority's technical guidance says the notice must be published at least 12 months before the levy is introduced, and that a levy can only start on 1 April or 1 October. It says a shorter period can be agreed by exception."),
    ("Do I have to register if my council has no levy?", f"Yes. The register covers all of Wales. Every host who takes bookings for overnight stays must register their visitor accommodation by {day(WA['register_by'])}, levy or no levy."),
]
guide("wales-visitor-levy-council-by-council/", "Wales visitor levy by council: Anglesey, Gwynedd, Conwy, Powys",
      "Which Welsh councils charge a visitor levy? Only Cardiff so far. What Anglesey, Conwy, Gwynedd, Pembrokeshire and Powys have said on their own websites, and the 12 months' notice a council must give.",
      wc_body, wc_faq, WC["sources"])

# ---------- Penalties, side by side ----------
# Nothing new is read for this page: every line is already held under its own place. Edinburgh is the only council with amounts.
PN = facts["penalties_page"]
PRQ = facts["records_and_returns"]["quotes"]
PRR = facts["records_and_returns"]
WRQ = facts["wales_register_how"]["quotes"]
pn_pf = ED["penalty_framework"]
pn_body = f"""<h1>Visitor levy penalties: what happens if you are late or get it wrong</h1>
<p class="lead">Every scheme lets the council, or in Wales the Welsh Revenue Authority, charge a penalty when a host does not do what the scheme asks. Of the pages we read on {CHECKED}, only Edinburgh's gave amounts for its levy, in a paper the council calls a list of potential penalties. Wales had published the penalties for not joining its register. This page puts what each official page says side by side.</p>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>What the official pages say</th><th>Amounts published?</th></tr></thead>
<tbody>
<tr><td class="n"><a href="../edinburgh-visitor-levy/#penalties">Edinburgh</a></td><td>Penalties for no return, no payment, no records, not complying and wrong information, with interest</td><td>Yes, as potential penalties, in a two-page paper with no date</td></tr>
<tr><td class="n"><a href="../glasgow-visitor-levy/">Glasgow</a></td><td>The council can bring in penalties for not complying or for paying late</td><td>Not yet. The rate had not been approved</td></tr>
<tr><td class="n"><a href="../aberdeen-visitor-levy/">Aberdeen</a></td><td>Councils have powers to ask for information, assess what is owed and impose penalties</td><td>No</td></tr>
<tr><td class="n"><a href="../stirling-visitor-levy/">Stirling</a></td><td>A late return or late payment can lead to a penalty</td><td>Not yet. Promised before {day(ST["start"])}</td></tr>
<tr><td class="n"><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a></td><td>Hosts who fail to comply may be subject to penalties</td><td>No</td></tr>
<tr><td class="n"><a href="../wales-visitor-levy-and-register/#register-penalties">Wales, the register</a></td><td>£100 for each premises, then £10 a day for up to 30 days, then a further £1,000</td><td>Yes. They apply from {day(WA["register_penalties_from"])}</td></tr>
<tr><td class="n"><a href="../wales-visitor-levy-and-register/#penalties">Wales, levy returns</a></td><td>You may receive a penalty if you are late</td><td>Not yet. Guidance is being prepared</td></tr>
</tbody></table></div>

<h2 id="scotland">Scotland: the same kinds of penalty everywhere, different amounts</h2>
<p>The Help Centre of {a("visitorlevy_scot_help", "visitorlevy.scot")}, the national returns service, says a council may issue a penalty for {", ".join(PRR["portal_penalties_for_in_our_words"][:-1])} and {PRR["portal_penalties_for_in_our_words"][-1]}.</p>
<p class="q">"{e(PRQ["vl_penalty_vary"])}"</p>
<p class="q">"{e(PRQ["vl_excuse"])}"</p>
<p class="q">"{e(PRQ["vl_interest"])}"</p>
<p>If you disagree with a penalty, {a("vs_faq_v2", "VisitScotland's FAQs")} give two steps: "{e(PRQ["vs2_appeal_review"])}" "{e(PRQ["vs2_appeal_tribunal"])}"</p>

<h2 id="edinburgh">Edinburgh: the only amounts published so far</h2>
<p>The council's {a("edin_scheme", "scheme")} says: "{e(EQ["penalties"])}" The amounts are in a two-page paper, the {a("edin_penalty_framework", "Visitor Levy Penalty Framework")}, which the council's page describes as "{e(EQ["pf_about"])}" The paper has no date.</p>
<p><b>No return.</b> The first penalty comes 31 days after the return date. In the paper's words:</p>
<ul>
{"".join(f"<li>{e(x['who'])}: {e(x['first'])}</li>" for x in pn_pf["no_return"])}
</ul>
<p>Larger penalties follow after six and 12 months.</p>
<p><b>No payment.</b> The first penalty is "{e(pn_pf["no_payment"]["first"])}", where "VL Return" is the levy on the return. After five months: "{e(pn_pf["no_payment"]["five_month"])}". After 11 months: "{e(pn_pf["no_payment"]["eleven_month"])}".</p>
<p><b>Other penalties.</b> The paper also lists penalties for not keeping records, for not complying or obstruction (with a daily penalty of £200 after that), and for inaccurate information, where it says: "{e(EQ["pf_per_inaccuracy"])}"</p>
<p>The full tables, in the paper's own wording, are in our <a href="../edinburgh-visitor-levy/#penalty-amounts">Edinburgh guide</a>.</p>
<p><b>Asking the council to look again.</b> "{e(EQ["appeal_30"])}" After that: "{e(EQ["appeal_tribunal"])}" The steps are in the <a href="../edinburgh-visitor-levy/#appeals">Edinburgh guide</a>.</p>

<h2 id="glasgow">Glasgow</h2>
<p>The council's User Guide (October 2025) says: "{e(GQ["ug_penalties"])}"</p>
<p>The levy starts on {day(GL["start"])}. We will read the Glasgow pages again before then.</p>

<h2 id="aberdeen">Aberdeen</h2>
<p>The council's {a("aberdeen_faq", "questions and answers")} (14 September 2026) say: "{e(AQ["faq_wrong"])}"</p>

<h2 id="stirling">Stirling</h2>
{says(ST_C, SQ["penalties"])}
<p>Its Information for Accommodation Providers says: "{e(SQ["ip_pay"])}" And: "{e(SQ["ip_penalties"])}"</p>

<h2 id="west-dunbartonshire">West Dunbartonshire</h2>
{says(WD_C, WQ["penalties"])}

<h2 id="wales-register">Wales: not joining the register</h2>
<p>This applies to every host in Wales, levy or no levy. The Welsh Revenue Authority's page on {a("wales_fail_register", "failing to register")} says:</p>
<p class="q">"{e(WAQ["reg_penalty"])}"</p>
<p>Then: "{e(WAQ["another"])}" That second penalty is £10 for each premises for each day, for up to 30 days. The page's own sum: "{e(WAQ["daily_sum"])}".</p>
<p>And then: "{e(WAQ["further"])}"</p>
<p>Its worked example is a host with three premises who never registers: "{e(WAQ["example_total"])}"</p>
<p>"{e(WRQ["per_each"])}" "{e(WAQ["pay_penalty"])}"</p>
<p><b>When they begin.</b> The {a("wales_reg_tech_penalties", "technical guidance on penalties")} says: "{e(WAQ["penalties_from"])}" The deadline to register is {day(WA["register_by"])}.</p>
<p><b>A good reason.</b> "{e(WAQ["excuse"])}" Our <a href="../wales-visitor-levy-and-register/#excuse">Wales guide</a> lists the examples the guidance gives.</p>
<p>Our <a href="../register-holiday-let-wales/#late-cost">register checker</a> works out what being late would cost for the number of addresses you let.</p>

<h2 id="wales-levy">Wales: late levy returns</h2>
<p>{WG}: "{e(WAQ["late"])}" It also says: "{e(WAQ["penalty_guidance"])}" So far only Cardiff will charge the levy, from {day(CA["start"])}.</p>

<h2 id="proposals">Places that are only proposing a levy</h2>
<p>Nothing is decided in these places. Falkirk's draft scheme says: "{e(FKQ["penalties"])}" It adds: "{e(FKQ["last_resort"])}" Fife's draft says of penalties: "{e(FIQ["penalties"])}" It gives no amounts.</p>

<h2 id="stay-clear">Five ways to stay clear of a penalty</h2>
<p>This list is our own, not from an official page.</p>
{ul(PN["ways_to_stay_clear"])}
<p>Our page on <a href="../visitor-levy-records-and-returns/">records and returns</a> has each place's dates, with a free record sheet, and the <a href="../visitor-levy-dates/">dates page</a> has a calendar file for your phone.</p>

<h2 id="not-said">What the pages we read do not say</h2>
{ul(PN["pages_do_not_say"])}
"""
pn_faq = [
    ("What is the penalty for not paying the visitor levy?", "It depends on the council. Of the councils whose pages we read, only Edinburgh has published amounts. Its penalty paper, which the council calls a list of potential penalties, gives a first penalty of 10% of the levy on the return, 31 days after the return date, with more after five and 11 months. Glasgow and Stirling say their amounts will be published later, and Aberdeen's and West Dunbartonshire's pages give none."),
    ("What happens if I do not send a visitor levy return in Edinburgh?", "The council's penalty paper gives a first penalty 31 days after the return date: for a residential property, 10% of annual Council Tax, and for a non-residential property, 1% of rateable value. Larger penalties follow after six and 12 months."),
    ("Is interest charged on a late visitor levy payment in Scotland?", "Yes. The Help Centre of visitorlevy.scot, the national returns service, says interest is added daily to late return and penalty payments, as set out in the Visitor Levy (Scotland) Act 2024."),
    ("Can a visitor levy penalty be cancelled?", "It can be challenged. The visitorlevy.scot Help Centre says penalties may be waived if the business can demonstrate a reasonable excuse. VisitScotland's FAQs say you may first ask your council to review a decision, including a penalty, and then appeal to the First-tier Tribunal."),
    ("What is the penalty for not registering a holiday let in Wales?", "The Welsh Revenue Authority says the penalty for failing to register, update, or deregister is £100 per premises. If you still do not register there is another penalty of £10 per premises a day for up to 30 days, and after those 30 days a further £1,000 per premises. Its guidance says the registration penalties only come into force from 1 April 2027."),
    ("Has Glasgow published its visitor levy penalties?", "Not in the User Guide we read. It says Glasgow City Council can implement penalties for non-compliance or late payment, and that the document will be revised once the rate of penalties has been approved."),
    ("Do I have to send a return if I had no guests?", "Our page on records and returns sets out what each place says. In Scotland the national returns service says that without an approved temporary closure in place, a return must still be submitted for that quarter."),
]
guide("visitor-levy-penalties/", "Visitor levy penalties: late returns, late payment, not registering",
      "What happens if a host is late or gets the visitor levy wrong: Edinburgh's published penalty amounts, what Glasgow, Aberdeen, Stirling and West Dunbartonshire say, and the Welsh register penalties.",
      pn_body, pn_faq, PN["sources"])

# ---------- Campsites, caravan parks, glamping and hostels ----------
# Nothing new is read for this page: every line is already held under its own place.
PH = facts["pitches_and_hostels"]
PHV = facts["records_and_returns"]["quotes"]
PHE = facts["england"]["quotes"]
ph_lo = WA["lower_rate_pence"] / 100
ph_hi = WA["higher_rate_pence"] / 100
def ph_gbp(x): return f"£{x:,.2f}"
def ph_p(x): return f"{int(round(x * 100))}p" if x < 1 else ph_gbp(x)
ph_body = f"""<h1>Campsites, caravan parks, glamping and hostels: does the visitor levy apply?</h1>
<p class="lead">In most schemes, yes. A paid pitch or a hostel bed is paid overnight accommodation. But the detail differs from place to place: Wales has a lower rate for tents and shared hostel rooms, seasonal pitches are mostly left out, and Fife's draft would leave tent pitches out altogether. This page puts what each official page says side by side. It was last checked on {CHECKED}.</p>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>Campsites and caravan sites</th><th>Hostels</th><th>Rate</th></tr></thead>
<tbody>
<tr><td class="n"><a href="../edinburgh-visitor-levy/#covered">Edinburgh</a></td><td>Covered, including tent and campervan pitches</td><td>Covered</td><td>{ED["rate_percent"]}% of the price before VAT</td></tr>
<tr><td class="n"><a href="../glasgow-visitor-levy/">Glasgow</a></td><td>Not named in the council's line</td><td>Covered</td><td>{GL["rate_percent"]}%</td></tr>
<tr><td class="n"><a href="../aberdeen-visitor-levy/#covered">Aberdeen</a></td><td>Covered</td><td>Covered</td><td>{AB["rate_percent"]}%</td></tr>
<tr><td class="n"><a href="../stirling-visitor-levy/#covered">Stirling</a></td><td>Covered. Seasonal pitches are not, unless sub-let</td><td>Covered</td><td>{ST["rate_percent"]}%</td></tr>
<tr><td class="n"><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a></td><td colspan="2">"all overnight accommodation"</td><td>{WD["rate_percent"]}%</td></tr>
<tr><td class="n"><a href="../cardiff-visitor-levy/">Cardiff</a> (Welsh rates)</td><td>Tent pitch: {ph_p(ph_lo)} for each adult for each night. Caravan, motorhome or campervan pitch: {ph_gbp(ph_hi)} for each person</td><td>Shared room: {ph_p(ph_lo)} for each adult. Private room: {ph_gbp(ph_hi)} for each person</td><td>Fixed amounts</td></tr>
</tbody></table></div>
<p>The Scottish percentages are of what is paid for the accommodation, so on a pitch the levy is worked out on the pitch fee. Our page on <a href="../what-the-visitor-levy-is-charged-on/">what the levy is charged on</a> has the parts of a bill that are left out.</p>

<h2 id="scotland">Scotland: what each council lists</h2>
<p><b>Edinburgh.</b> In our words, the council's list of places that are covered includes {e(ED["covered"][5])}; {e(ED["covered"][1])}; and {e(ED["covered"][6])}.</p>
<p><b>Aberdeen.</b> In our words, the council's list includes {e(AB["covered"][9])}, {e(AB["covered"][5])}, and {e(AB["covered"][7])}.</p>
<p><b>Stirling.</b> The council says the levy cannot vary by type of accommodation. In our words, its list includes {e(ST["covered"][5])} and {e(ST["covered"][1])}.</p>
<p><b>Glasgow.</b> {GL_C}: "{e(GQ["start"])}"</p>
<p><b>West Dunbartonshire.</b> {WD_C}: "{e(WQ["small_hosts"])}"</p>
<p><b>Parking.</b> Parking is one of the things left out of the sum, but {a("vs_faq_v2", "VisitScotland's FAQs")} word it this way: "{e(COQ["parking_exception"])}". So a space that is itself the place to stay overnight is not treated as an extra.</p>

<h2 id="seasonal">Seasonal pitches</h2>
<p>A pitch kept for a whole season is treated differently from a pitch booked for a few nights.</p>
<ul>
<li><b>Scotland.</b> VisitScotland's FAQs say: "{e(PHV["vs2_seasonal"])}"</li>
<li><b>Stirling.</b> The final scheme says: "{e(SQ["sc_pitches"])}"</li>
<li><b>Wales.</b> The Welsh Revenue Authority's guidance gives the example of a caravan owner whose agreement lets him keep his tourer on a pitch all season. "{e(WAQ["lt_seasonal"])}"</li>
<li><b>Fife (a proposal only).</b> The draft scheme would leave out: "{e(FIQ["seasonal_pitches"])}"</li>
</ul>

<h2 id="sublet">A caravan or lodge you own on someone else's park</h2>
<p>If you own a caravan or holiday home on a park and let it to visitors, the levy duties are yours, not the park's.</p>
<ul>
<li><b>Scotland.</b> VisitScotland's FAQs say: "{e(PHV["vs2_park_owner"])}"</li>
<li><b>Wales.</b> "{e(WAQ["lt_private_caravans"])}" "{e(WAQ["lt_sublet"])}"</li>
</ul>
<p>In Wales that also means joining the register. Our <a href="../register-holiday-let-wales/">register checker</a> takes two minutes.</p>

<h2 id="motorhomes">Motorhomes and campervans</h2>
<p>The line the official pages draw is between a paid pitch and a stop on a journey.</p>
<ul>
<li><b>Edinburgh.</b> In our words, the council's list has {e(ED["covered"][5])}.</li>
<li><b>Stirling.</b> The council's exemptions page says the levy is not charged at all for {e(ST["not_charged_at_all"][2])}.</li>
<li><b>Wales.</b> "{e(WAQ["lt_motorhome_pitch"])}" And a tent beside the van does not change it: "{e(WAQ["lt_annexed"])}"</li>
<li><b>Highland (a proposal only).</b> The council's questions and answers say: "{e(HLQ["motorhomes"])}" They also say "{e(HLQ["not_included"])}".</li>
<li><b>Fife (a proposal only).</b> The draft goes further. In our words, it would leave out: {e(FI["left_out_in_our_words"][0])}</li>
<li><b>Dundee (a proposal only).</b> The council's consultation papers say: "{e(DUQ["pitches"])}" They also say: "{e(DUQ["cruise_motorhomes"])}"</li>
</ul>
<p><b>A van or boat that stays put.</b> A vehicle or boat that is let as a place to stay and does not travel is covered. In our words, Edinburgh's list has {e(ED["covered"][6])}, and Aberdeen's has {e(AB["covered"][7])}.</p>

<h2 id="wales">Wales: two rates, and which one a pitch or a bed gets</h2>
<p>Welsh law fixes the amounts. So far only Cardiff will charge the levy, from {day(CA["start"])}. The Welsh Government's guide gives the lower rate as "{e(WAQ["lower_rate"].rstrip(":"))}":</p>
{ul(WA["lower_rate_places"])}
<p>And the higher rate as "{e(WAQ["higher_rate"].rstrip(":"))}":</p>
{ul(WA["higher_rate_places"])}
<p>The technical guidance on {a("wales_levy_tech_rates", "levy rates")} settles the cases in between:</p>
<ul>
<li><b>Tent pitches are the lower rate. Caravan, motorhome and campervan pitches are the higher rate.</b> "{e(WAQ["lt_tent_pitch"])}"</li>
<li><b>Glamping is the higher rate.</b> "{e(WAQ["lt_glamping"])}"</li>
<li><b>A private room in a hostel is the higher rate.</b> "{e(WAQ["lt_private_room"])}"</li>
<li><b>A group that books a whole hostel or bunkhouse stays at the lower rate.</b> "{e(WAQ["lt_group_books"])}"</li>
<li><b>Under-18s are not counted at the lower rate.</b> "{e(WAQ["lt_under18_first"])}"</li>
<li><b>If you have both kinds, keep them apart in your records.</b> "{e(WAQ["lt_both_rates_records"])}"</li>
</ul>
<h3 id="sums">Four sums</h3>
<p>These sums are our own, worked from the two Welsh rates.</p>
<div class="tablewrap"><table>
<thead><tr><th>Booking</th><th>Sum</th><th>Levy</th></tr></thead>
<tbody>
<tr><td>Two adults and two children under 18 in a tent, 3 nights</td><td>2 adults x {ph_p(ph_lo)} x 3 nights</td><td class="n">{ph_gbp(2 * ph_lo * 3)}</td></tr>
<tr><td>The same family on a campervan pitch, 3 nights</td><td>4 people x {ph_gbp(ph_hi)} x 3 nights</td><td class="n">{ph_gbp(4 * ph_hi * 3)}</td></tr>
<tr><td>Six adults in a shared hostel room, 2 nights</td><td>6 adults x {ph_p(ph_lo)} x 2 nights</td><td class="n">{ph_gbp(6 * ph_lo * 2)}</td></tr>
<tr><td>Two adults in a glamping pod, 2 nights</td><td>2 people x {ph_gbp(ph_hi)} x 2 nights</td><td class="n">{ph_gbp(2 * ph_hi * 2)}</td></tr>
</tbody></table></div>
<p>The <a href="../visitor-levy-calculator/">levy calculator</a> works out any stay, and the <a href="../wales-visitor-levy-and-register/#which-rate">Wales guide</a> has the rest of the rules.</p>

<h2 id="proposals">Places that are only proposing a levy</h2>
<p>Nothing is decided in these places.</p>
<ul>
<li><b><a href="../highland-visitor-levy/">Highland</a>.</b> A fixed amount is proposed. The draft scheme says: "{e(HLQ["draft_rate"])}" The council's questions and answers give the lower amount as "{e(HLQ["faq_low"])}", so the two papers differ on hostels.</li>
<li><b><a href="../fife-visitor-levy/">Fife</a>.</b> The draft would leave out "{e(FIQ["tent_pitches"])}" In our words, it would cover: {e(FI["covered_in_our_words"][1])}</li>
<li><b><a href="../falkirk-visitor-levy/">Falkirk</a>.</b> In our words, the draft would cover: {e(FK["covered_in_our_words"][2])}</li>
<li><b><a href="../england-visitor-levy-and-register/">England</a>.</b> There is no law yet. The government's response to its consultation says: "{e(PHE["local_exempt"])}". The examples it gives are "{e(PHE["local_examples"])}".</li>
</ul>

<h2 id="not-said">What the pages we read do not say</h2>
{ul(PH["pages_do_not_say"])}
<p>If you run a campsite or caravan park in Glasgow or West Dunbartonshire, ask the council before you rely on this page.</p>
"""
ph_faq = [
    ("Does the visitor levy apply to campsites?", "In most schemes, yes. Edinburgh's list of covered places includes caravan sites and campsites, including tent and campervan pitches, and Aberdeen's and Stirling's lists include them too. In Wales a tent pitch is charged the lower rate. Fife's draft scheme, which is only a proposal, would leave tent pitches out."),
    ("Is there a visitor levy on a motorhome or campervan?", "On a paid pitch, yes in most schemes. Edinburgh's list includes campervan pitches, and in Wales a pitch for a motorhome is charged the higher rate. Stirling's exemptions page says the levy is not charged for a campervan or motorhome when it is not on a campsite or caravan park."),
    ("Do seasonal pitches pay the visitor levy?", "Mostly not. VisitScotland's FAQs say seasonal touring pitches are not in scope. Stirling's final scheme says seasonal pitches are not eligible unless they are sub-let to another visitor for an overnight stay."),
    ("What is the Welsh visitor levy on a tent pitch?", f"The lower rate: {ph_p(ph_lo)} for each adult for each night. Under-18s are not counted at the lower rate. So far only Cardiff will charge the levy, from 1 April 2027."),
    ("Is glamping charged the lower rate in Wales?", f"No. The Welsh Revenue Authority's guidance says the higher rate applies to a glamping pod, shepherd's hut, yurt or similar. That is {ph_gbp(ph_hi)} for each person for each night."),
    ("What is the Welsh visitor levy in a hostel?", f"A shared room is the lower rate, {ph_p(ph_lo)} for each adult for each night. A private room is the higher rate, {ph_gbp(ph_hi)} for each person. A group that books a whole hostel stays at the lower rate."),
    ("I own a static caravan on a park and let it out. Who deals with the levy?", "You do. VisitScotland's FAQs say the caravan or holiday home owner is the accommodation provider and the liable person. In Wales the guidance says the provider responsible for a sub-let caravan must meet the registration and levy requirements."),
]
guide("visitor-levy-campsites-caravans-glamping-hostels/", "Visitor levy for campsites, caravan parks, glamping and hostels",
      "Which kinds of place each visitor levy covers: tent, caravan and motorhome pitches, seasonal pitches, glamping and hostels in Edinburgh, Aberdeen, Stirling, Glasgow and Wales, with the lower Welsh rate.",
      ph_body, ph_faq, PH["sources"])

# ---------- Wording tool: lines for a listing, a booking confirmation and a receipt ----------
# Every line the tool writes is our own wording. The rate, the start day and the council's name come from facts.json.
WT = facts["wording_tool"]
WTN = WT["councils"]
WT_C = {
    "Edinburgh": {"kind": "pct", "rate": ED["rate_percent"], "council": WTN["Edinburgh"], "start": day(ED["start"]), "from": day(ED["bookings_from"]), "cap": ED["night_cap"], "path": "../edinburgh-visitor-levy/"},
    "Glasgow": {"kind": "pct", "rate": GL["rate_percent"], "council": WTN["Glasgow"], "start": day(GL["start"]), "from": day(GL["bookings_from"]), "cap": None, "path": "../glasgow-visitor-levy/"},
    "Aberdeen": {"kind": "pct", "rate": AB["rate_percent"], "council": WTN["Aberdeen"], "start": day(AB["start"]), "from": day(AB["bookings_from"]), "cap": None, "path": "../aberdeen-visitor-levy/"},
    "Stirling": {"kind": "pct", "rate": ST["rate_percent"], "council": WTN["Stirling"], "start": day(ST["start"]), "from": day(ST["bookings_from"]), "cap": None, "path": "../stirling-visitor-levy/"},
    "West Dunbartonshire": {"kind": "pct", "rate": WD["rate_percent"], "council": WTN["West Dunbartonshire"], "start": day(WD["start"]), "from": day(WD["bookings_from"]), "cap": None, "path": "../west-dunbartonshire-visitor-levy/"},
    "Cardiff": {"kind": "pp", "hi": WA["higher_rate_pence"], "lo": WA["lower_rate_pence"], "council": WTN["Cardiff"], "start": day(CA["start"]), "from": day(CA["bookings_from"]), "path": "../cardiff-visitor-levy/"},
}
WT_JS = r"""
(function(){
var C=__C__;
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function money(p){return p<100?(p+'p'):('£'+(p/100).toFixed(2));}
function box(id,title,text){
  var rows=Math.min(12,Math.max(3,Math.ceil(text.length/42)+text.split('\n').length));
  return '<div class="wtb" style="margin-top:1rem"><p style="margin-bottom:.3rem"><b>'+esc(title)+'</b></p>'+
    '<textarea readonly id="'+id+'" rows="'+rows+'" style="width:100%;box-sizing:border-box;font:inherit;padding:.6rem;border:1px solid #c9d1cc;border-radius:8px;background:#fff">'+esc(text)+'</textarea>'+
    '<button type="button" class="wtc" data-t="'+id+'" style="margin-top:.4rem">Copy</button></div>';
}
var place=document.getElementById('wtp'),how=document.getElementById('wth'),howW=document.getElementById('wthw'),
    wales=document.getElementById('wtwales'),rate=document.getElementById('wtr'),whow=document.getElementById('wtwh'),out=document.getElementById('wtout');
function show(){
  var c=C[place.value];
  howW.style.display=(c&&c.kind==='pct')?'':'none';
  wales.style.display=(c&&c.kind==='pp')?'':'none';
}
function write(){
  var name=place.value,c=C[name];
  if(!c){out.innerHTML='<p>Choose a place first.</p>';return;}
  var h='',listing,confirm,receipt,guests,head='[Your business name]\n[Address of the accommodation]\nGuest: [name]\nStay: [arrival date] to [departure date], [number] nights\n';
  if(c.kind==='pct'){
    var cap=c.cap?(' It is charged for no more than '+c.cap+' nights in a row on one booking.'):'';
    var what=name+' visitor levy';
    if(how.value==='line'){
      listing='The price you see when you book is the full price. It is made up of the price of the stay and the '+what+', which is '+c.rate+'% of the accommodation price before VAT, set by '+c.council+'. The levy applies to stays from '+c.start+'.'+cap;
      confirm='Thank you for booking.\nYour stay: [arrival date] to [departure date], [number] nights\nAccommodation: £[amount]\n'+what+' ('+c.rate+'%): £[levy]\nTotal price: £[total]\nWe collect the levy for '+c.council+'.';
      receipt=head+'Accommodation: £[amount]\n'+what+' ('+c.rate+'%): £[levy]\nTotal paid: £[total]';
    }else{
      listing='Our prices include the '+what+'. This is a charge of '+c.rate+'% of the accommodation price before VAT, set by '+c.council+'. It applies to stays from '+c.start+'.'+cap;
      confirm='Thank you for booking.\nYour stay: [arrival date] to [departure date], [number] nights\nTotal price: £[total]\nThis includes the '+what+' ('+c.rate+'% of the accommodation price before VAT), which we collect for '+c.council+'.';
      receipt=head+'Total paid: £[total]\nThis includes the '+what+' of £[levy] ('+c.rate+'% of the accommodation price before VAT).';
    }
    guests='Some guests can claim the visitor levy back from '+c.council+', for example people who get certain disability benefits. Please ask the council how to claim, and keep your receipt as proof of your stay.';
  }else{
    var lo=rate.value==='lo';
    var r=lo?(money(c.lo)+' for each adult (18 and over) for each night'):(money(c.hi)+' for each person for each night');
    var who=lo?'adults':'people';
    if(whow.value==='in'){
      listing='From '+c.start+' our prices include the cost of the Cardiff visitor levy. Nothing is added for it when you book.';
      confirm='Thank you for booking.\nYour stay: [arrival date] to [departure date], [number] nights\nTotal booking cost: £[total]\nThis includes the cost of the Cardiff visitor levy.';
      receipt=head+'Total paid: £[total]\nThis includes the cost of the Cardiff visitor levy.';
      guests='';
    }else{
      listing='We add a visitor levy fee to stays in Cardiff from '+c.start+'. It is '+r+'. The amount is set by Welsh law. You will see the fee and the total price before you book.';
      confirm='Thank you for booking.\nYour stay: [arrival date] to [departure date], [number] nights\nPrice of the stay: £[amount]\nVisitor levy fee: £[levy] ([number] '+who+' x [number] nights x '+money(lo?c.lo:c.hi)+')\nTotal booking cost: £[total]';
      receipt=head+'Price of the stay: £[amount]\nVisitor levy fee: £[levy] ([number] '+who+' x [number] nights x '+money(lo?c.lo:c.hi)+')\nTotal paid: £[total]';
      guests='Some guests can apply to the Welsh Revenue Authority for a refund of the visitor levy, for example a carer who stayed to look after a disabled person. Please keep your receipt.';
    }
  }
  h+=box('wt1','For your listing or website',listing);
  h+=box('wt2','For your booking confirmation',confirm);
  h+=box('wt3','For your receipt',receipt);
  if(guests)h+=box('wt4','A line for guests who may be able to claim it back',guests);
  h+='<p style="margin-top:1rem">This is our own wording, not an official form of words. Fill in the parts in square brackets. Bookings made before '+esc(c.from)+' may be outside the levy: the <a href="'+c.path+'">'+esc(name)+' guide</a> has a booking checker.</p>';
  out.innerHTML=h;
}
place.addEventListener('change',function(){show();out.innerHTML='';});
document.getElementById('wtgo').addEventListener('click',write);
out.addEventListener('click',function(ev){
  var b=ev.target.closest?ev.target.closest('.wtc'):null;if(!b)return;
  var ta=document.getElementById(b.getAttribute('data-t'));ta.focus();ta.select();
  function done(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy';},2000);}
  function old(){try{document.execCommand('copy');done();}catch(x){}}
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(ta.value).then(done,old);}else{old();}
});
show();
})();
""".replace("__C__", json.dumps(WT_C, ensure_ascii=False).replace("</", "<\\/"))
wt_options = "".join(f'<option value="{e(n)}">{e(n)}</option>' for n in WT_C)
wt_body = f"""<h1>Visitor levy wording for your listing, booking confirmation and receipt</h1>
<p class="lead">Pick your place and this tool writes the lines for you, with the rate and the start day from the council's own page filled in. It is free, and nothing you choose leaves your phone or computer. The wording is our own. No council has approved it.</p>
<div class="card" id="wt">
<label for="wtp" style="margin-top:0">Where is the place to stay?</label>
<select id="wtp"><option value="">Choose a place</option>{wt_options}</select>
<div id="wthw">
<label for="wth">How do you show your price?</label>
<select id="wth"><option value="in">One total price that includes the levy</option><option value="line">The stay, the levy and the total, each on its own line</option></select>
</div>
<div id="wtwales" style="display:none">
<label for="wtwh">How will you cover the levy?</label>
<select id="wtwh"><option value="fee">Add a levy fee to each booking</option><option value="in">Keep it inside my prices, with nothing added</option></select>
<label for="wtr">Type of place</label>
<select id="wtr"><option value="hi">Hotel, B&amp;B, guest house, self-catering let, caravan, glamping or anything else</option><option value="lo">A tent on a camping pitch, or a shared room in a hostel, bunkhouse, bothy or dormitory</option></select>
</div>
<button type="button" id="wtgo">Write my wording</button>
<div id="wtout" aria-live="polite"></div>
</div>

<h2 id="rules">What the official pages ask for</h2>
<p><b>Scotland.</b> {a("vs_faq_v2", "VisitScotland's FAQs for accommodation providers")} say: "{e(SLQ["faq_legally"])}" And: "{e(SLQ["faq_separate"])}" That is why the tool offers two ways to show a price, and both give the guest the full price when they book.</p>
<p>The FAQs also say: "{e(SLQ["faq_update"])}" And: "{e(SLQ["faq_terms"])}"</p>
<p><b>Wales.</b> The host owes the levy and chooses how to cover it. The Welsh Revenue Authority's technical guidance says: "{e(WAQ["lt_upfront"])}" The Welsh Government's page on covering the cost says a booking should show the added levy fees, the price of the stay and the total booking cost.</p>
<p>Our page on <a href="../showing-the-visitor-levy-in-your-prices/">showing the levy in your prices</a> has each council's own wording and the UK-wide rule on prices.</p>

<h2 id="before">Before you use it</h2>
{ul(WT["before_you_use_it"])}
<p>For the amounts, use the <a href="../visitor-levy-calculator/">levy calculator</a>. If you charge VAT, read <a href="../vat-and-the-visitor-levy/">VAT and the visitor levy</a> first: VisitScotland's FAQs say "{e(SLQ["faq_vat"])}"</p>

<h2 id="rates">The rates and days the tool uses</h2>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>Rate</th><th>Stays from</th><th>Bookings count from</th></tr></thead>
<tbody>
{"".join(f'<tr><td class="n"><a href="{c["path"]}">{e(n)}</a></td><td>{(str(c["rate"]) + "% before VAT") if c["kind"] == "pct" else "£1.30 or 75p for each person for each night"}</td><td>{e(c["start"])}</td><td>{e(c["from"])}</td></tr>' for n, c in WT_C.items())}
</tbody></table></div>
<p>These were checked against each council's page on {CHECKED}. If your place is not in the list, no levy has been agreed there on the pages we read: see the <a href="../">lookup</a>.</p>
"""
wt_faq = [
    ("What should I say about the visitor levy in my listing?", "Say that the price includes it, or show it as its own line with the total. In Scotland, VisitScotland's FAQs say the total price shown to visitors at the time of booking must always include the visitor levy. The tool on this page writes a line for your place with the rate and the start day."),
    ("Do I have to show the visitor levy as a separate line?", "Not in Scotland. VisitScotland's FAQs say you are not required to display the levy as a separate item, but you may choose to do so. The total price must include it either way."),
    ("What should a receipt show for the visitor levy?", "VisitScotland's FAQs say your terms and conditions, invoices and receipts should make clear that the levy is included in the total price. A receipt with the address, the dates of the stay and the levy also helps a guest who can claim the levy back from the council."),
    ("Is this wording official?", "No. It is our own wording, built from the rate and the dates on each council's own page. No council has approved it. Read it through and change anything that does not fit your business."),
    ("What do I say in Wales if I add a levy fee?", "The Welsh Government's page on covering the cost says a booking should show the added levy fees, the price of the stay and the total booking cost. The tool writes those three lines for a place in Cardiff, the only council that has agreed a levy so far."),
]
guide("visitor-levy-wording-for-hosts/", "Visitor levy wording for hosts: listing, confirmation, receipt",
      "A free tool that writes visitor levy wording for your listing, booking confirmation and receipt, with the rate and start day for Edinburgh, Glasgow, Aberdeen, Stirling, West Dunbartonshire or Cardiff.",
      wt_body, wt_faq, WT["sources"], WT_JS)

# ---------- Long stays and limits on nights ----------
# Nothing new is read for this page: every line is held under its own place.
LS = facts["long_stays"]
assert all(k in SOURCES for k in LS["sources"])
_ls_n = LS["our_sums"]["nights"]; _ls_p = LS["our_sums"]["price_per_night_before_vat"]
_ls_tot = _ls_n * _ls_p
def _ls_gbp(x):
    return "£" + (f"{x:,.0f}" if float(x).is_integer() else f"{x:,.2f}")
_ls_ed = ED["night_cap"] * _ls_p * ED["rate_percent"] / 100
_ls_gl = _ls_tot * GL["rate_percent"] / 100
_ls_ab = _ls_tot * AB["rate_percent"] / 100
_ls_st = _ls_tot * ST["rate_percent"] / 100
_ls_beyond = [r for r in facts["records_and_returns"]["edinburgh_return_asks_each_quarter"] if "beyond 5 nights" in r["asks"]][0]
ls_body = f"""<h1>Long stays and the visitor levy: limits on nights, place by place</h1>
<p class="lead">A weekend break is simple. A contractor who books three weeks, or a family who take a month, is where the places differ. One council stops charging after five nights. Others charge every night. One charges every night and lets the guest claim some back. In Wales a long enough booking is outside the levy altogether. This page sets them side by side, from the official pages read on {CHECKED}.</p>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>Limit on nights</th><th>On a long booking</th></tr></thead>
<tbody>
<tr><td class="n"><a href="../edinburgh-visitor-levy/">Edinburgh</a></td><td>{ED["night_cap"]} nights in a row for each booking</td><td>Levy on the first {ED["night_cap"]} nights only</td></tr>
<tr><td class="n"><a href="../glasgow-visitor-levy/">Glasgow</a></td><td>None</td><td>Levy on every night</td></tr>
<tr><td class="n"><a href="../aberdeen-visitor-levy/">Aberdeen</a></td><td>None</td><td>Levy on every night</td></tr>
<tr><td class="n"><a href="../stirling-visitor-levy/">Stirling</a></td><td>None for the host</td><td>Levy on every night. The guest can apply to the council for a refund after {ST["refund_after_paid_nights"]} paid nights</td></tr>
<tr><td class="n"><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a></td><td>Not given</td><td>The pages we read did not say</td></tr>
<tr><td class="n"><a href="../cardiff-visitor-levy/">Cardiff</a> and the rest of Wales</td><td>No levy where one booking allows more than {WA["long_stay_nights"] - 1} nights</td><td>No levy on any night of that booking</td></tr>
</tbody></table></div>
<p>Only Edinburgh's levy was in force on {CHECKED}. The others have been agreed and start in 2027.</p>
<h2 id="edinburgh">Edinburgh: five nights in a row</h2>
{says(ED_C, EQ["cap"])}
<p>So the limit belongs to the booking. A guest who stays ten nights on one booking is charged the levy on five.</p>
<p><b>The return still asks about the other nights.</b> Edinburgh's quarterly return has a line for "{e(_ls_beyond["asks"])}". That is the total taken for the accommodation alone from the 6th night onwards, on stays of 6 nights in a row or more. Keep that figure as you go: see <a href="../visitor-levy-records-and-returns/">records and returns</a>.</p>
<h2 id="glasgow">Glasgow: every night</h2>
{says(GL_C, GQ["no_cap"])}
<h2 id="aberdeen">Aberdeen: every night</h2>
{says(AB_C, AQ["every_night"])}
<p>The council's {a("aberdeen_faq", "questions and answers")} (14 September 2026) say: "{e(AQ["faq_long"])}"</p>
<h2 id="stirling">Stirling: every night, then the guest can claim</h2>
<p>You collect the levy for every night. The council's exemptions page says a guest can apply to the council for a refund after {ST["refund_after_paid_nights"]} paid nights if:</p>
{ul(ST["long_stay_conditions"])}
<p>It gives the example of a worker who books Monday to Thursday each week for 6 weeks in one booking. It says separate bookings, stays across more than one property and large gaps between stays do not count.</p>
<p>The council's Information for Visitors page words it a little differently. It lists among those who can claim: "{e(SQ["vis_long"])}" The exemptions page, which is the fuller of the two, says the nights need not be in a row.</p>
<p>The host takes no part in the claim. {ST_C}: "{e(SQ["no_host_exemptions"])}"</p>
<h2 id="west-dunbartonshire">West Dunbartonshire: not given</h2>
<p>The council's pages gave no limit on nights when we read them on {CHECKED}. Ask the council before you quote for a long booking from {day(WD["start"])}.</p>
<h2 id="wales">Wales: a booking for more than {WA["long_stay_nights"] - 1} nights is outside the levy</h2>
<p>Welsh law works differently. A stay under a booking that allows more than {WA["long_stay_nights"] - 1} nights is not counted for the levy at all. Cardiff Council says a visitor will not pay the levy if "{e(CQ["long_stay"].rstrip(", or"))}".</p>
<p>The Welsh Revenue Authority's technical guidance gives examples:</p>
<ul>
<li><b>One contract, many trips.</b> One contract for 12 trips of 5 nights each, 60 nights in all, is outside the levy. "{e(WAQ["lt_one_contract"])}"</li>
<li><b>A seasonal pitch.</b> A caravan owner's agreement lets him keep his tourer on a pitch all season and stay when he likes. "{e(WAQ["lt_seasonal"])}"</li>
<li><b>Only long lets.</b> Of a park owner with static caravans: "{e(WAQ["lt_only_long"])}"</li>
</ul>
<p>What counts is what the one contract allows. The guidance stresses that there must be one single contract. A host who takes any bookings for {WA["long_stay_nights"] - 1} nights or less must still join the register: see the <a href="../register-holiday-let-wales/">Welsh register checker</a>.</p>
<h2 id="sums">The same ten nights in four places</h2>
<p>These sums are our own, to show the difference. One booking of {_ls_n} nights in a row at {_ls_gbp(_ls_p)} a night before VAT, {_ls_gbp(_ls_tot)} in all, with no extras:</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>Place</th><th>Nights charged</th><th>Levy</th></tr></thead>
<tbody>
<tr><td class="n">Edinburgh, {ED["rate_percent"]}%</td><td>{ED["night_cap"]}</td><td>{_ls_gbp(_ls_ed)}</td></tr>
<tr><td class="n">Glasgow, {GL["rate_percent"]}%</td><td>{_ls_n}</td><td>{_ls_gbp(_ls_gl)}</td></tr>
<tr><td class="n">Aberdeen, {AB["rate_percent"]}%</td><td>{_ls_n}</td><td>{_ls_gbp(_ls_ab)}</td></tr>
<tr><td class="n">Stirling, {ST["rate_percent"]}%</td><td>{_ls_n}</td><td>{_ls_gbp(_ls_st)}. The guest may then apply to the council for a refund</td></tr>
</tbody></table></div>
<p>VAT is left out of these sums. If you are registered for VAT, see <a href="../vat-and-the-visitor-levy/">VAT and the levy</a>. For your own figures, use the <a href="../visitor-levy-calculator/">levy calculator</a>.</p>
<h2 id="proposed">Places that have not decided</h2>
<p>Nothing here is in force. Each is a draft or an option that went to consultation.</p>
<ul>
<li><b><a href="../highland-visitor-levy/">Highland</a>.</b> The draft scheme and the council's questions and answers give no limit on nights.</li>
<li><b><a href="../fife-visitor-levy/">Fife</a>.</b> The draft proposes the same amount for every night, "{e(FIQ["no_cap"])}". The council lists a limit on nights among the things it is asking about.</li>
<li><b><a href="../falkirk-visitor-levy/">Falkirk</a>.</b> The draft scheme says: "{e(FKQ["no_cap"])}"</li>
<li><b><a href="../dundee-visitor-levy/">Dundee</a>.</b> The consultation papers say of both options: "{e(DUQ["seven_nights"])}"</li>
<li><b><a href="../england-visitor-levy-and-register/">England</a>.</b> The government's response to its consultation says: "{e(ENQ["no_night_cap"])}"</li>
</ul>
<h2 id="what-to-do">What to do about long bookings</h2>
<p>These are our own suggestions. No council has approved them.</p>
{ul(LS["what_to_do"])}
<h2 id="not-said">What the pages we read do not say</h2>
<p>The official pages did not give these on {CHECKED}. We have not guessed them.</p>
{ul(LS["pages_do_not_say"])}"""
ls_faq = [
    ("Is there a limit on the number of nights the visitor levy is charged?", f"It depends on the place. Edinburgh's levy is payable for a maximum of {ED['night_cap']} consecutive nights for each booking. Glasgow and Aberdeen charge every night. Stirling charges every night, and a guest can apply to the council for a refund after {ST['refund_after_paid_nights']} paid nights. West Dunbartonshire's pages gave no limit when we read them."),
    ("Does the Edinburgh visitor levy stop after 5 nights?", "Yes, for one booking. The City of Edinburgh Council's guide says the levy is payable for a maximum of 5 consecutive nights in respect of each chargeable transaction."),
    ("Do contractors and people working away pay the visitor levy?", "None of the exemption lists we read for the five Scottish schemes names people who are working away, so the levy is charged as for any other stay. In Stirling a guest on one booking of more than 7 nights can apply to the council for a refund after 7 paid nights, and the council's example is a worker who books Monday to Thursday each week for 6 weeks in one booking."),
    ("Is there a visitor levy on a stay of more than a month in Wales?", "No, where one booking allows a stay of more than 31 nights. Cardiff Council says a visitor will not pay the levy if the booking allows them to stay for more than 31 nights. The Welsh Revenue Authority's guidance says the nights do not need to be consecutive, but there must be one single contract."),
    ("Does Glasgow's visitor levy have a cap on nights?", "No. Glasgow City Council says the levy will apply for the entire duration of the stay."),
    ("Does Aberdeen's visitor levy have a cap on nights?", "No. The council's questions and answers say Aberdeen has not adopted a cap on the number of chargeable nights."),
]
guide("visitor-levy-long-stays-and-night-limits/", "Long stays and the visitor levy: Edinburgh's 5 nights, Stirling's 7, Wales's 31",
      "How the visitor levy treats long bookings, place by place: Edinburgh's limit of 5 nights in a row, every night in Glasgow and Aberdeen, Stirling's refund after 7 paid nights and the 31-night rule in Wales.",
      ls_body, ls_faq, LS["sources"])

# ---------- Registering, place by place ----------
# Nothing new is read for this page except Aberdeen's timeline (read again 1 Dec 2026): every line is held under its own place.
RG = facts["registering"]
RGV = facts["records_and_returns"]["quotes"]
RGW = facts["wales_register_how"]["quotes"]
assert all(k in SOURCES for k in RG["sources"])
_wd_reg = [r for r in WD["timeline"] if "registration" in r["what"].lower()][0]
rg_body = f"""<h1>Registering for the visitor levy: where, when and how, place by place</h1>
<p class="lead">Before a host can send a return, the host has to be registered. In Scotland that is done on one national website, visitorlevy.scot, and each council opens it for its own hosts at its own time. In Wales every host registers with the Welsh Revenue Authority, levy or no levy. This page sets out what the official pages said on {CHECKED}.</p>
{facts_dl([("Edinburgh", "Open now, on visitorlevy.scot"), ("Glasgow", "Codes sent to hosts from October 2026"), ("Aberdeen", "No day given yet"), ("Stirling", "From January 2027"), ("West Dunbartonshire", e(_wd_reg["when"])), ("Wales, every host", "By " + day("2027-03-31") + ", with the Welsh Revenue Authority"), ("England", "A register is planned, not open")])}
<h2 id="scotland">Scotland: one website for every council</h2>
<p>The service says of itself: "{e(RGV["vl_operated"])}" It is the same website whichever council your place is in.</p>
<p><b>You cannot sign up before your council opens it.</b> The service says: "{e(RGV["vl_notify"])}" And: "{e(RGV["vl_too_early"])}"</p>
<p><b>It is free.</b> Glasgow's User Guide says: "{e(GQ["ug_no_cost"])}" Stirling's Information for Accommodation Providers says: "{e(SQ["ip_free"])}"</p>
<h2 id="sign-in">Which sign-in you need</h2>
<p>You sign in to the service with one of two Scottish public-service accounts. The service says:</p>
<ul>
<li>"{e(RGV["vl_bis"])}"</li>
<li>"{e(RGV["vl_mygov"])}"</li>
</ul>
<p>It asks for a second security step: "{e(RGV["vl_2fa"])}"</p>
<p>One login covers all your properties: "{e(RGV["vl_one_login"])}"</p>
<h2 id="after">After you add a property</h2>
<p>The service says: "{e(RGV["vl_pending"])}" And: "{e(RGV["vl_pending_returns"])}"</p>
<p>So do not leave registering until the week your first return is due.</p>
<p>The service also says: "{e(RGV["vl_more_guides"])}" We have not signed in, so those guides are not covered here.</p>
<h2 id="place-by-place">Place by place</h2>
<h3 id="edinburgh">Edinburgh</h3>
<p>The levy has applied since {day(ED["start"])}. {ED_C}: "{e(EQ["platform"])}" The pages we read gave no deadline for signing up. If you take bookings in Edinburgh and have not signed up, do it now. See the <a href="../edinburgh-visitor-levy/">Edinburgh guide</a>.</p>
<h3 id="glasgow">Glasgow</h3>
<p>The levy starts on {day(GL["start"])}. {GL_C}: "{e(GQ["codes"])}" And: "{e(GQ["register"])}"</p>
<p>"{e(GQ["account"])}"</p>
<p>The council says a host with no code should check the junk or spam folder first, then contact its Visitor Levy Team. The contact details are on its {a("glasgow_providers", "page for accommodation providers")}. See the <a href="../glasgow-visitor-levy/">Glasgow guide</a>.</p>
<h3 id="aberdeen">Aberdeen</h3>
<p>The levy starts on {day(AB["start"])}, and the first return is due in July 2027. The council's {a("aberdeen_timeline", "timeline page")} gave no day for registration when we read it again on {CHECKED}. It says: "{e(AQ["tl_training"])}"</p>
<p>And: "{e(AQ["tl_service"])}"</p>
<p>Watch that page. See the <a href="../aberdeen-visitor-levy/">Aberdeen guide</a>.</p>
<h3 id="stirling">Stirling</h3>
<p>The levy starts on {day(ST["start"])}. The council's {a("stirling_leaflet", "Business Levy Leaflet")} says: "{e(SQ["lf_register"])}"</p>
<p>Its Information for Accommodation Providers says: "{e(SQ["ip_signup"])}" No page we read gave the day, and the council's older timeline picture points a little later (see the <a href="../stirling-visitor-levy/#differ">Stirling guide</a>).</p>
<h3 id="west-dunbartonshire">West Dunbartonshire</h3>
<p>The levy starts on {day(WD["start"])}. The council's {a("wdc_timeline", "timeline")} gives {e(_wd_reg["when"])} for this step: "{e(_wd_reg["what"])}" The pages we read gave no day and no deadline. See the <a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire guide</a>.</p>
<h2 id="wales">Wales: a different register, and it is for every host</h2>
<p>Wales does not use visitorlevy.scot. Hosts register with the Welsh Revenue Authority, and the duty does not depend on whether the council charges a levy. {WG}: "{e(WAQ["register_even_if"])}"</p>
<p>The Welsh Revenue Authority's pages say:</p>
<ul>
<li><b>Who registers.</b> "{e(RGW["responsible"])}"</li>
<li><b>How you sign in.</b> "{e(RGW["one_login"])}"</li>
<li><b>If you cannot use the online service.</b> "{e(RGW["helpdesk"])}"</li>
<li><b>What you get.</b> "{e(RGW["confirmation"])}"</li>
<li><b>If you miss it.</b> "{e(WAQ["reg_penalty"])}"</li>
</ul>
<p>Our <a href="../register-holiday-let-wales/">Welsh register checker</a> asks a few questions to see whether you must register, and goes through the form step by step. The <a href="../wales-visitor-levy-and-register/">Wales guide</a> has the rest.</p>
<h2 id="england">England</h2>
<p>There is nothing to register for yet. GOV.UK says: "{e(ERQ["mandatory"])}" "{e(ERQ["expected"])}" That is planned, and not in force. See the <a href="../england-visitor-levy-and-register/">England page</a>.</p>
<h2 id="before">Before you register: a short list</h2>
<p>These are our own suggestions, drawn from the pages above. No council has approved them.</p>
{ul(RG["before_you_register"])}
<h2 id="next">What comes after registering</h2>
<p>Once you are registered, the regular jobs start: showing the levy in your prices, keeping records and sending returns. See <a href="../showing-the-visitor-levy-in-your-prices/">showing the levy in your prices</a>, <a href="../visitor-levy-records-and-returns/">records and returns</a>, <a href="../visitor-levy-dates/">the dates page</a> and <a href="../visitor-levy-penalties/">penalties</a>.</p>
<h2 id="not-said">What the pages we read do not say</h2>
<p>The official pages did not give these on {CHECKED}. We have not guessed them.</p>
{ul(RG["pages_do_not_say"])}"""
rg_faq = [
    ("Where do I register for the visitor levy in Scotland?", "On visitorlevy.scot, the national online portal run by the Improvement Service for Scottish councils. Each council tells the hosts in its area when they can start to register."),
    ("Can I register on visitorlevy.scot before my council opens it?", "No. The service says that if you try to register too early you will be unable to register your property. Each council will notify providers when they can start, and may issue a code."),
    ("Do I use bisaccount or myaccount for visitorlevy.scot?", "The service says a provider who pays non-domestic rates on a business property in a levy area should sign in through bisaccount.scot, and a provider who does not pay them but operates a short-term let should sign in through mygovscot myaccount."),
    ("When can Stirling hosts register for the visitor levy?", "Stirling Council's Business Levy Leaflet says providers will be required to register on visitorlevy.scot from January 2027. No page we read on 1 December 2026 gave the day."),
    ("When can Aberdeen hosts register for the visitor levy?", "Aberdeen City Council's timeline page gave no day when we read it on 1 December 2026. It says training on the national digital service is being planned for 2027 and that more information will be published."),
    ("How long does it take for a property to be approved on visitorlevy.scot?", "The service says a property is shown as pending until the local authority approves the verification request, and to allow up to 5 working days. You cannot submit a return until it is approved."),
    ("Do I have to register in Wales if my council has no visitor levy?", "Yes. The Welsh Government's guide says you must register by 31 March 2027, even if your local council does not introduce the visitor levy. Registration is with the Welsh Revenue Authority."),
]
guide("registering-for-the-visitor-levy/", "Registering for the visitor levy: visitorlevy.scot and the Welsh register, place by place",
      "Where and when a holiday let host registers for the visitor levy: visitorlevy.scot for Edinburgh, Glasgow, Aberdeen, Stirling and West Dunbartonshire, which sign-in to use, and the Welsh register by 31 March 2027.",
      rg_body, rg_faq, RG["sources"])

# ---------- Exemptions and refunds, side by side ----------
# Built only from what each place's own section of facts.json already holds. No new facts live here.
VS2Q = facts["records_and_returns"]["quotes"]
EX_SOURCES = ["vs_faq_v2", "edin_exemptions", "edin_guide", "glasgow_visitors", "glasgow_user_guide", "aberdeen_main", "aberdeen_guide", "aberdeen_faq", "stirling_exemptions", "stirling_providers_pdf", "stirling_scheme_pdf", "wdc_scheme", "wdc_visitors",
              "wales_who_pays", "wales_check", "cardiff_council"]
five = ", ".join(GL["benefits_that_get_it_back"][:-1]) + " or " + GL["benefits_that_get_it_back"][-1]
ex_body = f"""<h1>Visitor levy exemptions and refunds: who does not pay, place by place</h1>
<p class="lead">In Scotland a host does not usually take the levy off the bill. A guest who is exempt because of a benefit pays it and claims it back from the council. Wales works differently: some stays carry no levy at all. This page puts the rules side by side, from the official pages read on {CHECKED}.</p>
{facts_dl([("Edinburgh", "Pay, then claim back from the council"), ("Glasgow", "Claim within a calendar month of the stay"), ("Stirling", "Hosts cannot apply any exemption"), ("West Dunbartonshire", "Pay, then ask the council"), ("Aberdeen", "Pay, then claim back from the council"), ("Wales", "Some stays carry no levy")])}
<h2 id="side-by-side">Side by side</h2>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>Who pays first and claims it back</th><th>Long stays</th><th>Who refunds</th></tr></thead>
<tbody>
<tr><td><a href="../edinburgh-visitor-levy/#who-does-not-pay">Edinburgh</a></td><td>People who get certain disability benefits</td><td>Levy on at most {ED["night_cap"]} nights in a row</td><td>The council</td></tr>
<tr><td><a href="../glasgow-visitor-levy/#who-does-not-pay">Glasgow</a></td><td>People who get {e(five)}</td><td>No limit: every night of the stay</td><td>The council, within 28 days</td></tr>
<tr><td><a href="../aberdeen-visitor-levy/#who-does-not-pay">Aberdeen</a></td><td>People who get a qualifying disability-related benefit. The council's guide does not list the benefits</td><td>No limit: every night</td><td>The council</td></tr>
<tr><td><a href="../stirling-visitor-levy/#who-does-not-pay">Stirling</a></td><td>People on disability or carer benefits, and Stirling residents who booked and paid themselves</td><td>Refund after {ST["refund_after_paid_nights"]} paid nights on one booking of more than 7 nights</td><td>The council</td></tr>
<tr><td><a href="../west-dunbartonshire-visitor-levy/#who-does-not-pay">West Dunbartonshire</a></td><td>People who get {e(five)}</td><td>The pages give no limit</td><td>The council</td></tr>
<tr><td><a href="../cardiff-visitor-levy/">Cardiff</a> and <a href="../wales-visitor-levy-and-register/#no-levy">Wales</a></td><td>Carers looking after a disabled person, people who were temporarily homeless, people fleeing harm or domestic violence</td><td>No levy on stays of {WA["long_stay_nights"]} nights or more from one booking</td><td>The Welsh Revenue Authority</td></tr>
</tbody></table></div>
<p>For the limits on nights by themselves, with the same ten-night booking worked out in four places, see <a href="../visitor-levy-long-stays-and-night-limits/">long stays and limits on nights</a>.</p>
<h2 id="host">If a guest tells you they are exempt</h2>
<p>In the Scottish schemes we have read, the host still charges the levy to a guest who is exempt because of a benefit, and the guest claims it back.</p>
<ul>
<li><b>Edinburgh.</b> {ED_C}: "{e(EQ["refund_route"])}"</li>
<li><b>Glasgow.</b> {GL_C}: "{e(GQ["refund_route"])}"</li>
<li><b>Stirling.</b> {ST_C}: "{e(SQ["no_host_exemptions"])}" It adds: "{e(SQ["host_pays_if_not_charged"])}"</li>
<li><b>West Dunbartonshire.</b> {WD_C}: "{e(WQ["refund_route"])}"</li>
<li><b>Across Scotland.</b> VisitScotland's {a("vs_faq_v2", "FAQs for accommodation providers")} (version 2, August 2026) say: "{e(VS2Q["vs2_exempt_collect"])}" And: "{e(VS2Q["vs2_exempt_not_verify"])}" "{e(VS2Q["vs2_exempt_direct"])}"</li>
</ul>
<p>So the useful things a host can do are small ones. These are our own suggestions, drawn from the wording above:</p>
<ol>
<li>Charge the levy as usual, unless the council has told you otherwise for that stay.</li>
<li>Give the guest a receipt that shows the address, the dates and the levy. Glasgow asks a guest for proof of the overnight stay.</li>
<li>Point the guest to the council's own page on exemptions. Each one is linked at the bottom of this page.</li>
</ol>
<h2 id="edinburgh">Edinburgh</h2>
<p>The council's exemptions page lists these people as not liable:</p>
{ul(ED["not_liable"])}
<p>{e(ED["people_who_get_it_back"])}</p>
<p>{e(ED["charity_exemption"])}</p>
<h2 id="glasgow">Glasgow</h2>
<p>The council says these people are not liable, because they are not visitors:</p>
{ul(GL["not_liable"])}
<p>People who get one of these benefits are exempt too, and claim the levy back after paying it:</p>
{ul(GL["benefits_that_get_it_back"])}
<p>{GL_C}: "{e(GQ["refund_time"])}"</p>
{says("The council's User Guide says", GQ["ug_no_decision"])}
{says("Guests from the UK pay too", GQ["residents_too"])}
<h2 id="stirling">Stirling</h2>
<p>The council's exemptions page says the levy is not charged at all for:</p>
{ul(ST["not_charged_at_all"])}
<p>These guests pay the levy to the host first, then apply online to the council for a refund:</p>
{ul(ST["pay_then_refund"])}
<p>The council's exemptions page says a guest can apply for a refund after 7 paid nights if:</p>
{ul(ST["long_stay_conditions"])}
<p>{e(ST["refund_appeal"])}</p>
<p>The council's {a("stirling_scheme_pdf", "final scheme")} (a PDF, as amended on 11 December 2025) lists what a guest sends with a claim:</p>
{ul(ST["refund_evidence"])}
<p>It says: "{e(SQ["sc_refund_time"])}" The council's {a("stirling_providers_pdf", "Information for Accommodation Providers")} (V2, July 2026) adds: "{e(SQ["ip_carer"])}"</p>
<p>{e(ST["charity_exemption"])}</p>
<h2 id="west-dunbartonshire">West Dunbartonshire</h2>
<p>The council's scheme lists these people as exempt:</p>
{ul(WD["not_liable"])}
<p>And people who get one of these benefits, who pay first and ask the council for the money back:</p>
{ul(WD["benefits_that_get_it_back"])}
<p>{e(WD["charity_exemption"])}</p>
<h2 id="aberdeen">Aberdeen</h2>
<p>The council's {a("aberdeen_guide", "Guide to the Aberdeen Visitor Levy")} (a PDF; its file name says October 2026) says, in wording written for visitors: "{e(AQ["g_disability"])}"</p>
<p>It also says: "{e(AQ["g_complimentary"])}" For hosts it adds: "{e(AQ["g_toolkit"])}"</p>
<p>On long stays, the council's {a("aberdeen_faq", "questions and answers")} (14 September 2026) say: "{e(AQ["faq_long"])}"</p>
<p>The guide does not list which benefits count. The council says its information for visitors explains who is exempt and how to claim a refund. We could not find that page linked from the council's {a("aberdeen_main", "visitor levy page")} on {CHECKED}.</p>
<h2 id="wales">Wales, including Cardiff</h2>
<p>In Wales the host owes the levy, at an amount for each person each night. The Welsh Government's guide says no levy is due on:</p>
{ul(WA["no_levy_on"])}
<p>{e(WA["visitor_refunds"])} "{e(WAQ["refund_guidance"])}"</p>
<p>Only Cardiff has decided to charge the levy so far, from {day(CA["start"])}.</p>
<h2 id="not-covered">What this page does not cover</h2>
<ul>
<li>Which benefits count in Aberdeen, and how a visitor there claims the money back. The council's guide says to check its visitor guidance, and we have not found that on the council's site yet.</li>
<li>What a host does when a guest is in a "not liable" group in Edinburgh, Glasgow or West Dunbartonshire, such as a household placed in emergency housing. Ask the council before you leave the levy off a bill.</li>
<li>How long a guest has to claim in Edinburgh, Stirling or West Dunbartonshire. Our notes hold a time limit for Glasgow only.</li>
<li>How visitor refunds will work in Wales. The Welsh Revenue Authority has said it will publish more guidance before April 2027.</li>
<li>Places that have not decided on a levy. See the <a href="../">lookup</a>.</li>
</ul>"""
ex_faq = [
    ("Can a host take the visitor levy off the bill for an exempt guest?", "In the Scottish schemes read for this page, a guest who is exempt because of a benefit pays the levy and claims it back from the council. Stirling Council says accommodation providers cannot apply exemptions at the point of booking or payment, and that a provider who does not charge the levy will have to pay it themselves and will not be refunded."),
    ("Do people on disability benefits pay the visitor levy?", f"They pay it to the host first and claim it back. Glasgow City Council and West Dunbartonshire Council both list {five}. Edinburgh and Stirling have similar rules, and Stirling adds some carer benefits."),
    ("Do local residents pay the visitor levy?", "In Glasgow, yes: the council says the charge applies to everyone booking accommodation in Glasgow, including people from Scotland and the rest of the UK. In Stirling a resident pays first, and can apply to the council for a refund if they are registered for Council Tax and booked and paid for the accommodation themselves."),
    ("Is there a limit on the number of nights the levy is charged?", f"It depends on the place. Edinburgh's levy is payable for at most {ED['night_cap']} nights in a row. Glasgow and Aberdeen charge every night. In Stirling the host collects every night and a guest on one booking of more than 7 nights can claim a refund after 7 paid nights. In Wales there is no levy on stays of {WA['long_stay_nights']} nights or more from one booking."),
    ("How long does a guest have to claim a refund in Glasgow?", "Glasgow City Council says a guest needs to apply for a reimbursement within a calendar month of the stay, and that monies will be reimbursed within 28 days."),
    ("Do children pay the visitor levy in Wales?", "The Welsh Government's guide says there is no levy on children under 18 staying in a tent on a camping pitch or in a shared room in a hostel, bunkhouse, bothy or dormitory."),
]
guide("visitor-levy-exemptions-and-refunds/", "Visitor levy exemptions and refunds: who does not pay, place by place",
      "Who is exempt from the visitor levy in Edinburgh, Glasgow, Stirling, West Dunbartonshire and Wales, who pays first and claims it back, and what a host should do. Side by side, from the official pages.",
      ex_body, ex_faq, EX_SOURCES)

# ---------- A page for guests ----------
# Written for the guest, so that a host can send one link in reply to "why is this on my bill?".
# Built only from facts already used on the other pages. No new facts go in here: add them to facts.json first.
GU_SOURCES = ["visitscotland", "govscot_policy"] + EX_SOURCES + ["stirling_details", "wales_covering"]
gu_body = f"""<h1>The visitor levy on your bill: what it is, and who can claim it back</h1>
<p class="lead">If you have booked a place to stay in Edinburgh, Glasgow, Aberdeen, Stirling, West Dunbartonshire or Cardiff, your bill may show a visitor levy. This page is for guests. It says what the levy is, why the place you are staying has to charge it, and who can ask the council for it back. Hosts are welcome to send it to anyone who asks.</p>
{facts_dl([("Who decides it", "The local council"), ("Who collects it", "The place you stay"), ("Who it is paid to", "The council"), ("Can the host take it off?", "Not usually in Scotland. Refunds come from the council"), ("In the price you were shown?", "In Scotland it must be")])}
<h2 id="what">What it is</h2>
<p>A visitor levy, sometimes called a tourism tax, is a charge that a local council can choose to put on paid overnight stays. Each council decides whether to have one, where it applies and how much it is. The place you stay collects it and pays it over to the council.</p>
<p>It is not a fee your host has made up. In the five Scottish schemes the host may keep a small share towards the cost of collecting it: {ED["host_keeps_percent"]}% of the levy in Edinburgh, {GL["host_keeps_percent"]}% in Glasgow, {AB["host_keeps_percent"]:g}% in Aberdeen, {ST["host_keeps_percent"]}% in Stirling and {WD["host_keeps_percent"]}% in West Dunbartonshire. The rest goes to the council.</p>
<h2 id="how-much">How much, place by place</h2>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>How much</th><th>When</th><th>Limit on nights</th></tr></thead>
<tbody>
<tr><td class="n"><a href="../edinburgh-visitor-levy/">Edinburgh</a></td><td>{ED["rate_percent"]}% of the price of the accommodation, before VAT</td><td>Since {day(ED["start"])}</td><td>At most {ED["night_cap"]} nights in a row</td></tr>
<tr><td class="n"><a href="../glasgow-visitor-levy/">Glasgow</a></td><td>{GL["rate_percent"]}% of the price of the accommodation, before VAT</td><td>From {day(GL["start"])}</td><td>None: every night</td></tr>
<tr><td class="n"><a href="../aberdeen-visitor-levy/">Aberdeen</a></td><td>{AB["rate_percent"]}% of the accommodation cost, before VAT</td><td>From {day(AB["start"])}</td><td>None: every night</td></tr>
<tr><td class="n"><a href="../stirling-visitor-levy/">Stirling</a></td><td>{ST["rate_percent"]}%, before VAT</td><td>From {day(ST["start"])}</td><td>Every night. A refund can be claimed after {ST["refund_after_paid_nights"]} paid nights on one booking</td></tr>
<tr><td class="n"><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a></td><td>{WD["rate_percent"]}%, before VAT</td><td>From {day(WD["start"])}</td><td>The council's pages give no limit</td></tr>
<tr><td class="n"><a href="../cardiff-visitor-levy/">Cardiff</a></td><td>£1.30 for each person for each night in most places to stay. 75p for adults in tents and shared hostel rooms</td><td>From {day(CA["start"])}</td><td>No levy where the booking allows a stay of more than 31 nights</td></tr>
</tbody></table></div>
<p>The Scottish percentages are on the accommodation only. Meals, drinks and parking that is charged separately are not part of the sum.</p>
<p>Staying a long time? See <a href="../visitor-levy-long-stays-and-night-limits/">long stays and limits on nights</a>.</p>
<p>Staying in a hotel in Manchester or Liverpool? The £1 or £2 a night on the bill there is a different kind of charge. See <a href="../tourist-tax-england-manchester-liverpool/">tourist tax in England</a>.</p>
<p>Whether the levy applies to your stay also depends on the day you booked. Each place has a day from which bookings count. The guide for each place, linked in the table, has a "Does this booking count?" checker.</p>
<h2 id="why">Why your host has to charge it</h2>
<p>In Scotland the council looks to the host for the money, whether or not the guest pays. VisitScotland's {a("vs_faq_v2", "questions and answers for accommodation providers")} (version 2, August 2026) say: "{e(SL["quotes"]["faq_liable"])}" And: "{e(VS2Q["vs2_refusal"])}"</p>
<p>{ST_C}: "{e(SQ["host_pays_if_not_charged"])}" So a host who leaves the levy off your bill pays it out of their own pocket.</p>
<p>If a guest refuses to pay, Glasgow City Council's {a("glasgow_user_guide", "User Guide")} (October 2025) says: "{e(GQ["ug_refusal"])}"</p>
<p><b>Wales is different.</b> There the host owes the levy and chooses whether to pass it on. The Welsh Government's guide says: "{e(WAQ["pass_on"])}"</p>
<h2 id="price">It should be in the price you were shown</h2>
<p>In Scotland, VisitScotland's questions and answers say: "{e(SL["quotes"]["faq_legally"])}" The host may show it as its own line or as part of one total: "{e(SL["quotes"]["faq_separate"])}"</p>
<ul>
<li><b>Aberdeen.</b> The council's {a("aberdeen_faq", "questions and answers")} (14 September 2026) say: "{e(AQ["faq_shown"])}"</li>
<li><b>Stirling.</b> {ST_C}: "{e(SQ["price_shown"])}"</li>
</ul>
<p>If you paid the levy twice by mistake, VisitScotland's questions and answers say: "{e(SL["quotes"]["faq_duplicate"])}"</p>
<h2 id="local">I live in Scotland, or in the same town. Do I still pay?</h2>
<ul>
<li><b>Glasgow.</b> {GL_C}: "{e(GQ["residents_too"])}"</li>
<li><b>Stirling.</b> The council's exemptions page says people who live in Stirling pay first and can apply to the council for a refund, if they are registered for Council Tax or live in a council tax registered property, and booked and paid for the accommodation themselves.</li>
</ul>
<p>For other places, look at the council's own page on exemptions. They are linked at the bottom of this page.</p>
<h2 id="back">Who can claim it back</h2>
<p>In the Scottish schemes, a guest who is exempt because of a benefit pays the levy to the host and then claims it back from the council. The host is told to send you to the council: VisitScotland's questions and answers say "{e(VS2Q["vs2_exempt_direct"])}"</p>
<h3>Edinburgh</h3>
<p>{e(ED["people_who_get_it_back"])}</p>
<h3>Glasgow</h3>
<p>The council lists these benefits:</p>
{ul(GL["benefits_that_get_it_back"])}
<p>{GL_C}: "{e(GQ["refund_route"])}" "{e(GQ["refund_time"])}"</p>
<h3>Aberdeen</h3>
<p>The council's {a("aberdeen_guide", "Guide to the Aberdeen Visitor Levy")} says: "{e(AQ["g_disability"])}" The guide does not list which benefits count.</p>
<h3>Stirling</h3>
<p>The council's exemptions page says these guests pay the levy first and then apply online to the council for a refund:</p>
{ul(ST["pay_then_refund"])}
<p>On long stays, it says a guest can apply for a refund after 7 paid nights if:</p>
{ul(ST["long_stay_conditions"])}
<p>The council's {a("stirling_scheme_pdf", "final scheme")} lists what to send with a claim:</p>
{ul(ST["refund_evidence"])}
<p>It says: "{e(SQ["sc_refund_time"])}" {e(ST["refund_appeal"])}</p>
<h3>West Dunbartonshire</h3>
<p>The council's scheme lists these benefits:</p>
{ul(WD["benefits_that_get_it_back"])}
<p>{WD_C}: "{e(WQ["refund_route"])}"</p>
<h3>Cardiff and Wales</h3>
<p>Cardiff Council says a visitor will not pay the levy if:</p>
{ul([CQ["under_18"], CQ["long_stay"].rstrip(", or"), CQ["homeless"].rstrip(".")])}
<p>{e(WA["visitor_refunds"])} "{e(WAQ["refund_guidance"])}"</p>
<h2 id="keep">If you plan to claim: what to keep</h2>
<p>These are our own suggestions, drawn from the wording above. They are not rules.</p>
<ol>
<li>Ask for a receipt or invoice that shows your name, the address, the dates and the levy.</li>
<li>Keep proof that you paid.</li>
<li>Have your benefit award letter, or a similar paper, to hand.</li>
<li>Apply soon after the stay. Glasgow gives a calendar month.</li>
<li>Apply to the council, not to the host. A refund for an exemption comes from the council.</li>
</ol>
<h2 id="cancel">If you cancel, or do not turn up</h2>
<p>The levy is on a stay that takes place. If you paid it in advance and then did not stay, the councils' guides tell the host to give it back to you:</p>
<ul>
<li><b>Glasgow.</b> The council's User Guide says: "{e(GQ["ug_cancel"])}"</li>
<li><b>Stirling.</b> The council's {a("stirling_providers_pdf", "Information for Accommodation Providers")} (V2, July 2026) says: "{e(SQ["ip_cancel"])}"</li>
<li><b>Aberdeen.</b> The council's questions and answers say: "{e(AQ["faq_cancel"])}"</li>
<li><b>Wales.</b> The Welsh Government's page says: "{e(WAQ["refund_intro"])}" {e(WA["refund_if"][0])} or {e(WA["refund_if"][1])}. "{e(WAQ["no_refund_after"])}"</li>
</ul>
<p>This is about the levy only. Whether you get the price of the stay back depends on the booking terms you agreed.</p>
<p>If you did stay and the host later refunds your stay, Glasgow's User Guide says: "{e(GQ["ug_refund_stay"])}"</p>
<h2 id="not-covered">What this page does not cover</h2>
<ul>
<li>Which benefits count in Aberdeen, and how to claim there. The council says its information for visitors explains this. We could not find it linked from the council's {a("aberdeen_main", "visitor levy page")} on {CHECKED}.</li>
<li>How long you have to claim in Edinburgh, Stirling or West Dunbartonshire. Our notes hold a time limit for Glasgow only.</li>
<li>How visitor refunds will work in Wales. The Welsh Revenue Authority has said it will publish more guidance before April 2027.</li>
<li>Any dispute between you and a host. This page sets out what the official pages say. It cannot say who is right in a particular case.</li>
</ul>"""
gu_faq = [
    ("Why is there a visitor levy on my bill?", "A visitor levy is a charge that a local council can choose to put on paid overnight stays. The place you stay collects it and pays it to the council. Edinburgh has charged one since 24 July 2026, and Glasgow, Aberdeen, Stirling, West Dunbartonshire and Cardiff have each agreed one that starts in 2027."),
    ("Can I refuse to pay the visitor levy?", "In Scotland the host owes the council the levy for a stay that has taken place, whether or not the guest pays. Glasgow City Council's User Guide says that where a guest refuses to pay, the accommodation provider could choose to cancel the booking or absorb the cost of the visitor levy."),
    ("Can my host take the levy off because I get a disability benefit?", "Not usually. In the Scottish schemes read for this page, a guest who is exempt because of a benefit pays the levy to the host and claims it back from the council. Stirling Council says accommodation providers cannot apply exemptions at the point of booking or payment."),
    ("Do I get the visitor levy back if I cancel?", "The levy is due only where the stay takes place. Glasgow's, Stirling's and Aberdeen's guides for hosts each say that where a booking paid in advance is cancelled, the levy should be refunded to the guest and not sent to the council. Whether the price of the stay itself is refunded depends on the booking terms."),
    ("Do people who live in Scotland pay the visitor levy?", "In Glasgow, yes: the council says the charge applies to everyone booking accommodation in Glasgow, including people from Scotland and the rest of the UK. In Stirling a resident pays first and can apply to the council for a refund if they are registered for Council Tax and booked and paid for the accommodation themselves."),
]
guide("visitor-levy-explained-for-guests/", "The visitor levy on your bill: what it is, why it is charged and who can claim it back",
      "A plain page for guests: what the visitor levy is in Edinburgh, Glasgow, Aberdeen, Stirling, West Dunbartonshire and Cardiff, why the host has to charge it, and who can claim it back from the council.",
      gu_body, gu_faq, GU_SOURCES)

# ---------- Records and returns, place by place, with a blank record sheet ----------
# Rules on this page are quoted lines from the official pages (see 'records_and_returns' in facts.json).
# The record sheet is our own layout, not an official form, and the page says so. The small checker uses
# Edinburgh's own timetable only, because Edinburgh is the one scheme already sending returns.
RR = facts["records_and_returns"]
RQ = RR["quotes"]
VSF = "VisitScotland's FAQs say"
WRK = "The Welsh Government's record keeping page says"
SHEET_COLUMNS = [
    ("Booking reference", "Your own number or the booking site's."),
    ("Date the booking was made", "Each place has a day from which bookings count."),
    ("Date the first payment was received", "A deposit paid before the cut-off day can take a booking out of the levy in some places."),
    ("Check-in date", ""),
    ("Check-out date", "Edinburgh's guide puts a stay in the return for the quarter when the guest checked out."),
    ("Number of nights", "Worked out for you in the Excel file."),
    ("Guests on the booking", "Wales charges for each person for each night."),
    ("Of which children under 18", "Wales, lower rate only."),
    ("Accommodation price before VAT and levy (£)", "Leave out meals, parking and other extras."),
    ("Nights the levy applies to", "For example at most 5 in a row in Edinburgh."),
    ("Levy charged (£)", ""),
    ("Return period it goes in", "For example October to December 2026."),
    ("Notes", "Cancelled, no-show, booked before the cut-off day, stay of 32 nights or more, guest says they are exempt."),
]
SHEET_DIR = os.path.join(OUT, "visitor-levy-records-and-returns")
os.makedirs(SHEET_DIR, exist_ok=True)
SHEET_CSV = "visitor-levy-record-sheet.csv"
SHEET_XLSX = "visitor-levy-record-sheet.xlsx"
with open(os.path.join(SHEET_DIR, SHEET_CSV), "w", encoding="utf-8-sig", newline="") as fh:
    fh.write(",".join('"' + c.replace('"', '""') + '"' for c, _ in SHEET_COLUMNS) + "\r\n")


def make_record_sheet(full):
    """The Excel copy of the record sheet. Written once: delete the file to make it again after changing SHEET_COLUMNS."""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        print("openpyxl is not installed: the Excel record sheet was not made again")
        return
    wb = Workbook()
    ws = wb.active
    ws.title = "Stays"
    for i, (col, _) in enumerate(SHEET_COLUMNS, 1):
        c = ws.cell(row=1, column=i, value=col)
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="1F4E79")
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[get_column_letter(i)].width = 30 if col == "Notes" else 18
    ws.row_dimensions[1].height = 48
    ws.freeze_panes = "A2"
    for r in range(2, 502):
        ws.cell(row=r, column=6, value=f'=IF(AND(D{r}<>"",E{r}<>""),E{r}-D{r},"")')
        for col in (2, 3, 4, 5):
            ws.cell(row=r, column=col).number_format = "DD/MM/YYYY"
        for col in (9, 11):
            ws.cell(row=r, column=col).number_format = "#,##0.00"
    notes = wb.create_sheet("How to use")
    lines = ["Visitor levy record sheet, from Host Rules Check",
             "This is our own layout. It is not an official form, and no council or government has approved it.",
             "It is general information, not legal or tax advice. Your council's or government's own page is the one that counts.",
             "Use one row for each booking. Keep rows for cancelled stays and no-shows too, and say so under Notes.",
             "The sheet works out the number of nights from the two dates. It works out nothing else: you type the levy you charged.",
             "Keep your booking confirmations, invoices and receipts as well. The sheet does not replace them.",
             "What each column is for:"] + [f"{c}: {n}" for c, n in SHEET_COLUMNS if n] + [
             "Rules, dates and the official pages: " + BASE + "visitor-levy-records-and-returns/",
             "Facts on that page were read on the official pages on " + CHECKED + "."]
    for i, line in enumerate(lines, 1):
        c = notes.cell(row=i, column=1, value=line)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if i == 1:
            c.font = Font(bold=True, size=14)
    notes.column_dimensions["A"].width = 110
    wb.save(full)


if not os.path.exists(os.path.join(SHEET_DIR, SHEET_XLSX)):
    make_record_sheet(os.path.join(SHEET_DIR, SHEET_XLSX))

# Edinburgh's timetable as dates, for the checker. The words shown come from facts.json; these dates must match them.
RR_ED_PERIODS = [("2026-07-24", "2026-09-30"), ("2026-10-01", "2026-12-31"), ("2027-01-01", "2027-03-31"), ("2027-04-01", "2027-06-30"), ("2027-07-01", "2027-09-30")]
assert len(RR_ED_PERIODS) == len(ED["return_timetable"])
for (lo, hi), row in zip(RR_ED_PERIODS, ED["return_timetable"]):
    assert row["stays"].startswith(str(int(lo[8:])) + " " + MONTHS[int(lo[5:7]) - 1]) and row["stays"].endswith(day(hi)), row["stays"]
RR_T = [{"lo": lo, "hi": hi, "stays": row["stays"], "send": row["send_return"], "pay": row["pay_by"]} for (lo, hi), row in zip(RR_ED_PERIODS, ED["return_timetable"])]
RR_JS = DATE_JS + """
var T=__T__;
function $(i){return document.getElementById(i);}
function out(cls,big,lines){var h='<div class="result'+(cls?' '+cls:'')+'"><div class="big">'+esc(big)+'</div><ul>';
  for(var i=0;i<lines.length;i++)h+='<li>'+esc(lines[i])+'</li>';
  $('rout').innerHTML=h+'</ul></div>';}
function which(){
  var d=parseDay($('co').value);
  if(!d){out('warn','Put in the check-out date',['Use the day the guest leaves.']);return;}
  var first=parseDay(T[0].lo),last=parseDay(T[T.length-1].hi);
  if(d<=first){out('','Before the levy started',['Edinburgh\\'s levy applies to overnight stays on or after 24 July 2026.']);return;}
  if(d.getTime()===addDays(last,1).getTime()){out('warn','Ask the council which return this goes in',['This guest checks out on 1 October 2027, so every night was in the quarter that ends on 30 September 2027.','The guide speaks of the quarter when the visitor checked out, and its table stops at 30 September 2027. It does not spell this case out.']);return;}
  if(d>last){out('warn','After the council\\'s published table',['The table in the council\\'s guide runs to stays up to 30 September 2027.','The guide says returns are made every 3 months, in arrears. Look on the council\\'s page for later dates.']);return;}
  for(var i=0;i<T.length;i++){var lo=parseDay(T[i].lo),hi=parseDay(T[i].hi);
    if(d>=lo&&d<=hi){
      var lines=['The council\\'s table puts stays from '+T[i].stays+' in this return.','Send the return: '+T[i].send+'.','Payment is due by '+T[i].pay+'.',
        'For a stay that starts in one quarter and ends in the next, the guide says it goes in the return for the quarter when the visitor checked out.'];
      if(d.getTime()===lo.getTime()&&i>0)lines.push('This guest checks out on the first day of a quarter, so every night was in the quarter before. The guide does not spell this case out. Ask the council which return it wants it in.');
      lines.push('This only shows which return a stay falls in. It does not decide whether the booking is inside the levy.');
      out(d.getTime()===lo.getTime()&&i>0?'warn':'','Return for stays from '+T[i].stays,lines);return;}}
}
$('rgo').addEventListener('click',which);
""".replace("__T__", json.dumps(RR_T, ensure_ascii=False).replace("</", "<\\/"))

rr_ed_asks = "\n".join(f'<tr><td>{e(r["asks"])}</td><td>{e(r["note"])}</td></tr>' for r in RR["edinburgh_return_asks_each_quarter"])
rr_ed_dates = "\n".join(f'<tr><td>{e(r["stays"])}</td><td>{e(r["send_return"])}</td><td>{e(r["pay_by"])}</td></tr>' for r in ED["return_timetable"])
rr_wa_dates = "\n".join(f'<tr><td>{e(r["period"])}</td><td>{e(r["by"])}</td></tr>' for r in WA["quarterly_deadlines"])
rr_cols = "\n".join(f'<tr><td class="n">{e(c)}</td><td>{e(n)}</td></tr>' for c, n in SHEET_COLUMNS)
NOT_ON = "Not on the pages we read"
rr_body = f"""<h1>Visitor levy records and returns: what to keep and when to send it</h1>
<p class="lead">Charging the levy is half the job. The other half is the paperwork: a record of each stay, and a return to the council or the Welsh Revenue Authority on time. This page puts each place's rules side by side, from the official pages read on {CHECKED}, with a blank record sheet you can use today.</p>
{facts_dl([("Edinburgh", "A return every 3 months. Keep records 5 years"), ("Glasgow", "A return every quarter, the first in April 2027. Keep records 5 years"), ("Aberdeen", "First return in July 2027. Keep records 5 years"), ("Stirling", "A return every quarter, the first in July 2027. Keep records 5 years"), ("West Dunbartonshire", "First returns in October 2027"), ("Wales", "Keep records 6 years")])}
<h2 id="side-by-side">Side by side</h2>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>How often</th><th>First return</th><th>Time to send it</th><th>Keep records for</th></tr></thead>
<tbody>
<tr><td class="n"><a href="../edinburgh-visitor-levy/">Edinburgh</a></td><td>Every 3 months, after the period ends</td><td>October 2026, for stays from 24 July to 30 September 2026</td><td>{ED["return_window_days"]} days after the period ends</td><td>{ED["records_years"]} years from the day the return is sent</td></tr>
<tr><td class="n"><a href="../glasgow-visitor-levy/">Glasgow</a></td><td>Every quarter</td><td>{e(GL["first_return"])}, for stays from {e(GL["first_quarter"]["stays"])}</td><td>{GL["return_window_days"]} days after the period ends, then {GL["payment_window_days"]} days to pay (first quarter, from the council's User Guide)</td><td>{GL["records_years"]} years from the day the return is sent</td></tr>
<tr><td class="n"><a href="../aberdeen-visitor-levy/">Aberdeen</a></td><td>Every 3 months: July, October, January and April</td><td>{e(AB["first_return"])}, for stays in April, May and June 2027</td><td>{AB["return_window_days"]} days after the period ends</td><td>{AB["records_years"]} years from the day the return is made</td></tr>
<tr><td class="n"><a href="../stirling-visitor-levy/#returns">Stirling</a></td><td>Every quarter</td><td>{e(ST["first_return"])}, for stays from 14 to 30 June 2027</td><td>The month after the quarter ends. Pay with the return, or within {ST["payment_window_days"]} days of the end of that month at the latest</td><td>{ST["records_years"]} years from the day the return is made</td></tr>
<tr><td class="n"><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a></td><td>Every 3 months</td><td>{e(WD["first_return"])}</td><td>{NOT_ON}. The levy is paid with the return</td><td>{NOT_ON}</td></tr>
<tr><td class="n"><a href="../wales-visitor-levy-and-register/">Wales</a>, with <a href="../cardiff-visitor-levy/">Cardiff</a></td><td>Once a year, or every 3 months if the return is over £{WA["yearly_choice_up_to_gbp"]:,}</td><td>By 31 May 2028 for 1 April 2027 to 31 March 2028, if you file once a year</td><td>By {e(WA["yearly_return_by"])} each year, or {WA["quarterly_window_days"]} days after each 3-month period</td><td>{WA["records_years"]} years after you send the return</td></tr>
</tbody></table></div>
<p>"{NOT_ON}" means just that. We have not guessed. VisitScotland's FAQs for hosts say of the Scottish schemes in general: "{e(RQ["vs_faq_quarterly"])}"</p>
<h2 id="sheet">A blank record sheet</h2>
<div class="card">
<p style="margin-top:0"><b>Free to download. Nothing to sign up for.</b> One row for each booking, with a column for each thing the official pages ask a host to be able to show.</p>
<p><a href="{SHEET_XLSX}" download><b>Excel file</b></a> (works out the nights for you; also opens in Google Sheets, Numbers and LibreOffice) &nbsp;·&nbsp; <a href="{SHEET_CSV}" download><b>CSV file</b></a> (the column headings only, for any spreadsheet or booking system)</p>
<p class="hint">This is our own layout. It is not an official form, and no council or government has approved it. Keep your booking confirmations, invoices and receipts as well: the sheet does not replace them.</p>
</div>
<div class="tablewrap"><table style="min-width:0">
<tr><th>Column</th><th>Why it is there</th></tr>
{rr_cols}
</table></div>
<h2 id="scotland">Scotland: what to keep</h2>
<p>{VSF} (version 2, August 2026): "{e(RQ["vs_faq_keep_full"])}" They list, among the things to keep:</p>
<ul>
<li>"{e(RQ["vs_faq_invoices"])}"</li>
<li>"{e(RQ["vs_faq_terms"])}"</li>
</ul>
<p>Where a host has a choice about how to work the levy out, the FAQs say "{e(RQ["vs_faq_method"])}".</p>
<p><b>Edinburgh.</b> The council's guide says "{e(RQ["edin_keep"])}" It gives the list of records from the law:</p>
{ul(RR["edinburgh_records_list"])}
<p>For a booking made before 1 October 2025 for a stay on or after 24 July 2026, the guide says "{e(RQ["edin_old_bookings"])}" And: "{e(RQ["edin_evidence"])}"</p>
<p><b>Aberdeen.</b> {AB_C}: "{e(AQ["evidence"])}" Its {a("aberdeen_faq", "questions and answers")} (a PDF last updated 14 September 2026) say: "{e(AQ["faq_records"])}"</p>
<p><b>Stirling.</b> {ST_C}: "{e(SQ["records"])}" Its {a("stirling_providers_pdf", "Information for Accommodation Providers")} (a PDF marked V2 July 2026) says: "{e(SQ["ip_records"])}" It gives the period as "{e(SQ["ip_records_from"])}", and lists:</p>
{ul(ST["records_to_keep"])}
<p>Stirling's {a("stirling_leaflet", "Business Levy Leaflet")} gives the period as "5 years plus the current year".</p>
<p><b>West Dunbartonshire.</b> {WD_C}: "{e(WQ["records"])}"</p>
<p><b>Glasgow.</b> The council's {a("glasgow_user_guide", "User Guide for Accommodation Providers")} (a PDF dated October 2025) says: "{e(GQ["ug_records"])}" It lists:</p>
{ul(GL["records_to_keep"])}
<h2 id="scotland-returns">Scotland: sending a return</h2>
<p>Hosts in Scotland send returns and pay through one national service, visitorlevy.scot. {ED_C}: "{e(RQ["edin_platform"])}"</p>
<p><b>Go by the dates of the stay, not the date of the booking.</b> {VSF}: "{e(RQ["vs_faq_stay_dates"])}", "{e(RQ["vs_faq_not_booking"])}" And: "{e(RQ["vs_faq_pay_with_return"])}"</p>
<p><b>How often.</b> {VSF}: "{e(RQ["vs2_frequency"])}" "{e(RQ["vs2_quarters"])}" Small hosts get no lighter timetable: "{e(RQ["vs2_small"])}"</p>
<p><b>What the return asks for, and paying.</b> {VSF}: "{e(RQ["vs2_return_asks"])}" Then: "{e(RQ["vs2_payments"])}" On cost: "{e(RQ["vs2_free"])}"</p>
<p><b>If there were no stays.</b> {VSF}: "{e(RQ["vs2_nil"])}" {AB_C} the same: "{e(AQ["nil_return"])}"</p>
<p><b>If you are shut for a season.</b> {VSF}: "{e(RQ["vs2_closed"])}"</p>
<p><b>If a guest does not turn up.</b> {VSF}: "{e(RQ["vs_faq_no_show"])}" And: "{e(RQ["vs2_cancel_return"])}" Edinburgh's guide says: "{e(RQ["edin_not_payable"])}"</p>
<p><b>If a guest stays and will not pay the levy.</b> {VSF}: "{e(RQ["vs2_refusal"])}" There is more on <a href="../visitor-levy-cancellations-no-shows-and-refunds/">cancelled bookings, no-shows and guests who will not pay</a>.</p>
<p><b>Signing up.</b> The FAQs say registering on the national service asks for:</p>
{ul(RR["vs_registration_asks_for"])}
<p><b>If you own a holiday home on a park and sublet it.</b> {VSF}: "{e(RQ["vs2_park_owner"])}"</p>
<h3 id="portal">What the national service's own help pages say</h3>
<p>The service itself has public pages for hosts: a {a("visitorlevy_scot_help", "Help Centre")} and a list of {a("visitorlevy_scot_schemes", "levy schemes")}. They carry no date. It describes itself this way: "{e(RQ["vl_operated"])}"</p>
<p><b>Which sign-in to use.</b> "{e(RQ["vl_bis"])}" "{e(RQ["vl_mygov"])}" The service asks for a second security step: "{e(RQ["vl_2fa"])}"</p>
<p><b>When you can sign up.</b> "{e(RQ["vl_notify"])}" "{e(RQ["vl_too_early"])}" One account covers places in more than one council area: "{e(RQ["vl_one_login"])}" When each council opens registration is on our page about <a href="../registering-for-the-visitor-levy/">registering</a>.</p>
<p><b>After you add a property.</b> "{e(RQ["vl_pending"])}" "{e(RQ["vl_pending_returns"])}"</p>
<p><b>The timetable.</b> The Help Centre gives one set of dates for every year:</p>
<div class="tablewrap"><table>
<tr><th>Quarter</th><th>Stays between</th><th>Send the return</th><th>Pay by</th></tr>
{"".join(f'<tr><td>{e(r["quarter"])}</td><td>{e(r["period"])}</td><td>{e(r["send"])}</td><td class="n">{e(r["pay_by"])}</td></tr>' for r in RR["portal_key_dates"])}
</table></div>
<p><b>Which quarter a stay goes in.</b> "{e(RQ["vl_checkout"])}"</p>
<p><b>The figure to enter.</b> "{e(RQ["vl_accommodation_only"])}" "{e(RQ["vl_net"])}" Extras the guest cannot opt out of stay in: "{e(RQ["vl_included"])}"</p>
<p><b>Bookings from before the cut-off day.</b> "{e(RQ["vl_prepaid"])}" It says the booking must have {", ".join(RR["portal_prepaid_booking_must_have"][:-1])} and {RR["portal_prepaid_booking_must_have"][-1]}, and the payment must be {", ".join(RR["portal_prepaid_payment_must_be"][:-1])} and {RR["portal_prepaid_payment_must_be"][-1]}. Your council's own page is the one that counts: see the guide for your place.</p>
<p><b>What you may keep.</b> The Help Centre lists the share each council lets a host keep: {", ".join(f"{k} {v:g}%" for k, v in RR["portal_retention_percent"].items())}. "{e(RQ["vl_retention_note"])}"</p>
<p><b>If you are shut for more than a quarter.</b> You can ask for a temporary closure on the service. "{e(RQ["vl_closure"])}" "{e(RQ["vl_no_closure"])}"</p>
<p><b>If you made a mistake on a return.</b> "{e(RQ["vl_amend_unpaid"])}" "{e(RQ["vl_amend_paid"])}"</p>
<p><b>Ways to pay.</b> The Help Centre lists three: {", ".join(RR["portal_pay_by_in_our_words"][:-1])} and {RR["portal_pay_by_in_our_words"][-1]}. By card, "{e(RQ["vl_card"])}". On BACS: "{e(RQ["vl_bacs"])}"</p>
<p>Our page on <a href="../visitor-levy-penalties/">penalties, place by place</a> has what each council has published.</p>
<p><b>If you are late.</b> The Help Centre says a council may issue a penalty for {", ".join(RR["portal_penalties_for_in_our_words"][:-1])} and {RR["portal_penalties_for_in_our_words"][-1]}. "{e(RQ["vl_penalty_vary"])}" "{e(RQ["vl_excuse"])}" And: "{e(RQ["vl_interest"])}".</p>
<p><b>Exemptions.</b> "{e(RQ["vl_exemptions"])}" It sends hosts to their council's website.</p>
<p>The step-by-step guides to sending a return are behind the sign-in: "{e(RQ["vl_more_guides"])}" We have not read them.</p>
<h3 id="reviews">If you disagree with a council's decision</h3>
<p>The FAQs describe two steps. "{e(RQ["vs2_appeal_review"])}" "{e(RQ["vs2_appeal_tribunal"])}" They recommend that hosts:</p>
{ul(RR["vs_appeal_actions"])}
<p>Edinburgh has published its own time limits. See <a href="../edinburgh-visitor-levy/#appeals">the Edinburgh guide</a>.</p>
<h3 id="edinburgh-return">What Edinburgh's return asks for</h3>
<p>Edinburgh is the one scheme already sending returns. Its guide lists what the return asks for each quarter:</p>
<div class="tablewrap"><table style="min-width:0">
<tr><th>What the return asks for</th><th>The guide's note</th></tr>
{rr_ed_asks}
</table></div>
<p>{e(RR["edinburgh_return_money_lines_are"])} The guide also lists figures the council's enforcement team may ask for: {e(", ".join(x[0].lower() + x[1:] for x in RR["edinburgh_return_on_request"]))}. So it is worth being able to count nights and bookings as well as money.</p>
<p>The host's share is worked out for you. The guide says "{e(RQ["edin_keep_2"])}" And: "{e(RQ["edin_keep_calc"])}".</p>
<h3 id="edinburgh-dates">Edinburgh's dates</h3>
<div class="tablewrap"><table style="min-width:0">
<tr><th>Stays from</th><th>Send the return</th><th>Pay by</th></tr>
{rr_ed_dates}
</table></div>
<div class="card" id="which-return">
<label for="co" style="margin-top:0">Edinburgh: which return does a stay go in? Put in the check-out date</label>
<input type="date" id="co" min="2026-07-24" max="2028-12-31">
<span class="hint">Nothing you type leaves your phone or computer.</span>
<button type="button" id="rgo">Show the return</button>
<div id="rout" aria-live="polite"></div>
</div>
<p>For a stay that runs across two quarters, the guide says "{e(RQ["edin_checkout_quarter"])}"</p>
<h3 id="other-dates">The other Scottish schemes</h3>
<ul>
<li><b>Glasgow.</b> {GL_C}: "{e(GQ["first_return"])}" Its User Guide (October 2025) says: "{e(GQ["ug_quarterly"])}" For the first quarter it gives stays from {e(GL["first_quarter"]["stays"])}, figures sent {e(GL["first_quarter"]["send_figures"])} and payment {e(GL["first_quarter"]["pay"])}, as an indication, and says more will follow once the system design is finalised.</li>
<li><b>Aberdeen.</b> {AB_C}: "{e(AQ["first_return"])}" Then: "{e(AQ["returns"])}" And: "{e(AQ["window"])}"</li>
<li><b>West Dunbartonshire.</b> {WD_C}: "{e(WQ["returns"])}" And: "{e(WQ["pay"])}" Its timeline puts the first returns in {e(WD["first_return"])}.</li>
<li><b>Stirling.</b> The council's Information for Accommodation Providers (V2, July 2026) says: "{e(SQ["ip_first"])}" After that the return for each quarter is sent in the month that follows it: October, January and April. On paying: "{e(SQ["ip_pay"])}"</li>
</ul>
<h2 id="wales">Wales: what to keep</h2>
<p>{WRK}: "{e(RQ["wales_all_stays"])}" It goes on: "{e(RQ["wales_must_include"])}"</p>
{ul(RR["wales_each_stay"])}
<ul>
<li><b>Guests on the booking.</b> "{e(RQ["wales_guests_on_booking"])}" And: "{e(RQ["wales_no_daily"])}"</li>
<li><b>Children, at the lower rate.</b> "{e(RQ["wales_children"])}" And: "{e(RQ["wales_no_names"])}"</li>
<li><b>Two rates.</b> "{e(RQ["wales_separate_totals"])}"</li>
<li><b>More than one address.</b> "{e(RQ["wales_each_address"])}"</li>
<li><b>How you keep them.</b> "{e(RQ["wales_own_system"])}"</li>
<li><b>How long.</b> "{e(RQ["wales_six_years"])}"</li>
</ul>
<p><b>Stays with no levy still go in your records.</b> The page says: "{e(RQ["wales_no_levy_stays"])}"</p>
{ul(RR["wales_no_levy_stays_list"])}
<p><b>When to start.</b> {WG}: "{e(WAQ["six_months"])}" In Cardiff that day was {day(CA["bookings_from"])}, so hosts there should be keeping records now for stays from {day(CA["start"])}.</p>
<h2 id="wales-returns">Wales: sending a return</h2>
<p>{WG}: "{e(WAQ["yearly_deadline"])}" It gives this example: "{e(RQ["wales_yearly_example"])}"</p>
<p>"{e(WAQ["switch"])}" Then: "{e(WAQ["quarterly_deadline"])}"</p>
<div class="tablewrap"><table style="min-width:0">
<tr><th>3-month period</th><th>Send the return and pay by</th></tr>
{rr_wa_dates}
</table></div>
<p>The Welsh Government's page on filing says: "{e(RQ["wales_service_opens"])}" And: "{e(RQ["wales_bank_transfer"])}" On VAT: "{e(WAQ["vat_returns"])}"</p>
<p>On being late: "{e(WAQ["late"])}"</p>
<h2 id="simple">A simple way to do it</h2>
<p>These are our own suggestions, not rules. They are drawn from the wording above.</p>
<ol>
<li>Write each booking down on the day you take it, with the date it was made and the date of the first payment. Those two dates decide whether an early booking is inside the levy.</li>
<li>Keep the booking confirmation and the receipt for every stay, on paper or as files.</li>
<li>Keep cancelled bookings and no-shows on the sheet, marked as such. Do not delete the row.</li>
<li>Add up each return period as soon as it ends, while the bookings are fresh, and put the return dates in your diary.</li>
<li>Keep everything for at least as long as your place says: 5 years in Edinburgh, Glasgow, Aberdeen and Stirling, 6 years in Wales.</li>
</ol>
{not_said(RR, "The official pages we read")}"""
rr_faq = [
    ("How long do I have to keep visitor levy records?", "It depends on the place. The City of Edinburgh Council's guide says providers should retain records for 5 years from the date on which a submission is made. Stirling Council says 5 years. Glasgow City Council's User Guide says 5 years from the date on which the submission is made. Aberdeen City Council's questions and answers say five years from the date the return is made. The Welsh Government says you must keep your records for 6 years after you submit your return. VisitScotland's FAQs give at least five years as standard good practice."),
    ("What records do I need to keep for the visitor levy in Wales?", "The Welsh Government's record keeping page says you must keep records on all stays, and that the records on each stay must include the date of the stay, the number of guests and the number of nights. At the lower rate you must record the number of children under 18, but not their names or dates of birth."),
    ("How often do I send a visitor levy return in Edinburgh?", "Every 3 months, after the period has ended. The council's guide gives a submission period of 30 days after the end of each period. For stays from 1 October to 31 December 2026 the return is sent from 1 to 30 January 2027, and payment is due by 13 February 2027."),
    ("Do I send a return if I had no stays?", "In Scotland, yes. VisitScotland's FAQs (version 2, August 2026) say that even where a provider has no visitor levy to declare for a reporting period, they will still be required to submit a nil return each quarter. Aberdeen City Council says the same. The FAQs add that a property closed for a full quarter or more can be marked as temporarily closed on the national service, at the local authority's discretion."),
    ("Does a stay go in the return for the booking date or the stay date?", "The stay date. VisitScotland's FAQs say the Act requires returns to local authorities to be made against the actual dates of stay. Edinburgh's guide says a stay that starts in one quarter and finishes in the next should be included in the return for the quarter when the visitor checked out."),
    ("Is there an official record sheet for the visitor levy?", "None of the official pages read for this guide gives one. The Welsh Government says you can choose your own system for saving records. The record sheet on this page is our own layout, not an official form."),
]
guide("visitor-levy-records-and-returns/", "Visitor levy records and returns: what hosts must keep and send, place by place",
      "What records a holiday let host must keep for the visitor levy, how long to keep them and when returns are due in Edinburgh, Glasgow, Aberdeen, Stirling, West Dunbartonshire and Wales. Free record sheet.",
      rr_body, rr_faq, RR["sources"], RR_JS)

# ---------- Cancelled bookings, no-shows and guests who will not pay ----------
# Nothing new is read for this page: every quoted line is held under its own place or under VisitScotland's FAQs.
CN = facts["cancellations"]
assert all(k in SOURCES for k in CN["sources"])
_vsq = a("vs_faq_v2", "questions and answers for accommodation providers")
cn_body = f"""<h1>Cancelled bookings, no-shows and guests who will not pay: what happens to the visitor levy</h1>
<p class="lead">The visitor levy is on a stay that takes place. So a booking that is cancelled, or a guest who never arrives, leaves no levy to pay, and any levy you took in advance goes back to the guest. A guest who stays and then will not pay is a different matter: the council still looks to you. This page gathers what the official pages say, as read on {CHECKED}.</p>
<div class="tablewrap"><table>
<thead><tr><th>What happened</th><th>Scotland</th><th>Wales</th></tr></thead>
<tbody>
<tr><td><b>Cancelled or no-show, and you had taken the levy</b></td><td>Give the levy back to the guest. Do not pay it to the council</td><td>Give back what you collected for the levy</td></tr>
<tr><td><b>Cancelled or no-show, and no levy was taken</b></td><td>Nothing to do</td><td>No levy on the stay</td></tr>
<tr><td><b>The guest stayed and will not pay the levy</b></td><td>You still owe it to the council</td><td>You still owe it</td></tr>
<tr><td><b>The guest stayed, and you later give them money back</b></td><td>Glasgow says the levy still applies. Ask your own council</td><td>You do not have to give the levy back</td></tr>
</tbody></table></div>
<p>The table is our summary. The official wording is below, place by place. Only Edinburgh's levy was in force on {CHECKED}.</p>
<h2 id="scotland">Scotland: a booking that is cancelled, or a guest who does not turn up</h2>
<p>VisitScotland's {_vsq} (version 2, August 2026) say: "{e(RQ["vs_faq_no_show"])}"</p>
<p>They also say: "{e(RQ["vs2_cancel_return"])}"</p>
<ul>
<li><b><a href="../edinburgh-visitor-levy/">Edinburgh</a>.</b> The City of Edinburgh Council's {a("edin_guide", "guide for accommodation providers")} repeats VisitScotland's guidance for a booking paid in advance that is then cancelled: "{e(EQ["cancel_refund"])}".</li>
<li><b><a href="../glasgow-visitor-levy/">Glasgow</a>.</b> The council's {a("glasgow_user_guide", "User Guide")} (October 2025) says: "{e(GQ["ug_cancel"])}" And: "{e(GQ["ug_cancel_unpaid"])}"</li>
<li><b><a href="../aberdeen-visitor-levy/">Aberdeen</a>.</b> The council's {a("aberdeen_faq", "questions and answers")} (14 September 2026) say: "{e(AQ["faq_cancel"])}"</li>
<li><b><a href="../stirling-visitor-levy/">Stirling</a>.</b> The council's {a("stirling_providers_pdf", "Information for Accommodation Providers")} (V2, July 2026) says: "{e(SQ["ip_cancel"])}" Its {a("stirling_visitors", "Information for Visitors")} page tells guests the same: "{e(SQ["vis_cancel"])}"</li>
<li><b><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a>.</b> We hold no line from the council on cancelled bookings. Go by VisitScotland's questions and answers above, and ask the council before {day(WD["start"])}.</li>
</ul>
<h2 id="wales">Wales: a booking that is cancelled, or a guest who does not turn up</h2>
<p>The Welsh Government's page on {a("wales_covering", "covering Visitor Levy costs and refunding your guests")} says: "{e(WAQ["refund_intro"])}" {e(WA["refund_if"][0])} or {e(WA["refund_if"][1])}.</p>
<p>The Welsh Revenue Authority's technical guidance, in its part on {a("wales_levy_tech_refunds", "refunding Visitor Levy")}, says that where a host collected an amount for the levy before the stay and the stay does not happen, "{e(WAQ["lt_cancel_refund"])}"</p>
<p>Cardiff's levy starts on {day(CA["start"])}. No Welsh council was charging a levy on {CHECKED}.</p>
<h2 id="non-refundable">A booking that is not refundable</h2>
<p>Many hosts sell a cheaper rate that is not refundable, or keep a deposit when a guest cancels late. The levy is treated apart from the rest.</p>
<p><b>Wales says so in terms.</b> The line above ends "whether or not other elements of the booking are partially or non-refundable". So the amount collected for the levy goes back even where you keep the rest.</p>
<p><b>Scotland.</b> None of the lines above makes an exception for a booking that is not refundable. Stirling's says no levy is due "if the visitor has not stayed overnight", and Glasgow's gives as its reason that "the guest has not resided in the accommodation". As we read those lines, the levy part goes back to the guest even where your terms let you keep the price of the room. That is our reading and not a council's ruling: ask your own council if a case is not clear.</p>
<h2 id="will-not-pay">A guest who stays and will not pay the levy</h2>
<p>In Scotland the council looks to the host. VisitScotland's questions and answers say: "{e(RQ["vs2_refusal"])}"</p>
<ul>
<li><b>Glasgow.</b> The User Guide says a refusal may happen where someone tries to buy a stay at the door and not in advance: "{e(GQ["ug_refusal"])}"</li>
<li><b>Stirling.</b> The council's Information for Accommodation Providers says: "{e(SQ["ip_refusal"])}" {ST_C} too: "{e(SQ["host_pays_if_not_charged"])}"</li>
<li><b>Wales.</b> There the host owes the levy from the start and chooses whether to pass it on. {WG}: "{e(WAQ["pass_on"])}" The technical guidance, in its part on {a("wales_levy_tech_who_pays", "who pays the levy")}, says: "{e(WAQ["lt_civil"])}"</li>
</ul>
<p>So the choice those pages give you is the same in each: turn the booking away before the stay, or let the guest stay and pay the levy yourself. A page you can send to a guest who asks why it is on the bill is here: <a href="../visitor-levy-explained-for-guests/">the visitor levy on your bill</a>.</p>
<h2 id="refund-after-stay">A guest who stayed, and gets money back afterwards</h2>
<p>A guest complains about the heating and you give back a night's money. Does the levy come back too?</p>
<ul>
<li><b>Glasgow.</b> The User Guide says: "{e(GQ["ug_refund_stay"])}"</li>
<li><b>Aberdeen.</b> The council's questions and answers say: "{e(AQ["faq_refund_later"])}"</li>
<li><b>Wales.</b> The Welsh Government's page says: "{e(WAQ["no_refund_after"])}"</li>
</ul>
<p>We hold no line on this from Edinburgh, Stirling or West Dunbartonshire. Ask the council.</p>
<h2 id="paid-twice">A guest who paid the levy twice</h2>
<p>It can happen when a booking site takes the levy and the guest is asked for it again on arrival. VisitScotland's questions and answers say: "{e(SLQ["faq_duplicate"])}" See <a href="../airbnb-booking-com-vrbo-visitor-levy/">Airbnb, Booking.com and Vrbo</a> for who collects what.</p>
<h2 id="returns-and-vat">Your return, and VAT</h2>
<p><b>The return.</b> A levy that was given back, or never collected because the stay did not happen, is left out: see the VisitScotland line near the top of this page. Edinburgh's guide says: "{e(RQ["edin_not_payable"])}" There is more on <a href="../visitor-levy-records-and-returns/">records and returns</a>.</p>
<p><b>VAT in Scotland.</b> VisitScotland's questions and answers say: "{e(SLQ["faq_refund_vat"])}" This page is not tax advice. See <a href="../vat-and-the-visitor-levy/">VAT and the visitor levy</a>.</p>
<h2 id="what-to-do">What to do</h2>
<p>These are our own suggestions. No council has approved them.</p>
{ul(CN["what_to_do"])}
<h2 id="not-said">What the pages we read do not say</h2>
<p>The official pages did not give these on {CHECKED}. We have not guessed them.</p>
{ul(CN["pages_do_not_say"])}"""
cn_faq = [
    ("Do I pay the visitor levy on a cancelled booking?", "No. The levy is on a stay that takes place. Glasgow City Council's User Guide says that where a booking paid in advance is cancelled, the accommodation provider should refund the levy to the guest and not remit it to the council. Aberdeen's and Stirling's pages say the same, and so does the Welsh guidance."),
    ("Is the visitor levy due if a guest does not turn up?", "No. Stirling Council's Information for Accommodation Providers says no-shows should be treated in the same way as cancellations, as no visitor levy is due if the visitor has not stayed overnight. VisitScotland's questions and answers say that if the visitor does not stay and no levy payment has been received, you do not need to take any action."),
    ("Do I have to refund the visitor levy on a non-refundable booking?", "In Wales, yes: the technical guidance says the host must refund any levy amounts collected whether or not other elements of the booking are partially or non-refundable. In Scotland none of the council lines we read makes an exception for a non-refundable booking, so as we read them the levy part goes back to the guest. Ask your council if a case is not clear."),
    ("What if a guest refuses to pay the visitor levy?", "If the stay takes place you still owe it. VisitScotland's questions and answers say the levy must always be paid to the local authority, regardless of the visitor's refusal to pay. Glasgow's User Guide says the provider could choose to cancel the booking or absorb the cost. In Wales the host owes the levy whether or not the guest pays."),
    ("Do I put cancelled bookings on my visitor levy return?", "No. VisitScotland's questions and answers say that if the levy is refunded in full, or not collected because of a cancellation or no-show, you do not need to include it in your levy return."),
    ("If I refund a guest who stayed, do I get the visitor levy back?", "Not in Glasgow: the council's User Guide says that if a visitor has stayed but is given a refund for the stay, the levy charge would still apply. Aberdeen's questions and answers say to keep clear records and follow its guidance once published. In Wales the Welsh Government's page says that if the stay has happened you do not have to refund your guests."),
]
guide("visitor-levy-cancellations-no-shows-and-refunds/", "Visitor levy on cancelled bookings, no-shows and refusals to pay",
      "What happens to the visitor levy when a booking is cancelled, a guest does not turn up, a booking is non-refundable, or a guest will not pay: what each council's pages and the Welsh guidance say.",
      cn_body, cn_faq, CN["sources"])

# ---------- Scotland: the visitor levy, council by council ----------
# Nothing new is read for this page: agreed schemes, proposals, early-stage councils and the law are each held under their own block.
SP = facts["scotland_page"]
assert all(k in SOURCES for k in SP["sources"])
_sp_early = [n for n in EC["order"] if EC[n]["shown"] != "Fife"]
_sp_other_rows = "\n".join(f'<li><b>{e(OC[n]["shown"])}: {e(OC[n]["big"][0].lower() + OC[n]["big"][1:])}.</b> {e(" ".join(OC[n]["lines"][:3]))}</li>' for n in OC["order"] if not OC[n].get("guide"))
_sp_early_rows = "\n".join(f'<li><b>{e(EC[n]["shown"])}: {e(EC[n]["big"][0].lower() + EC[n]["big"][1:])}.</b> {e(EC[n]["lines"][0])}</li>' for n in _sp_early)
sp_body = f"""<h1>Tourist tax in Scotland: the visitor levy, council by council</h1>
<p class="lead">Scotland has no single tourist tax. The law lets each council choose whether to charge a visitor levy, which is what most people mean by a tourist tax, and each council sets its own rate and start day. On {CHECKED} one levy was running, in Edinburgh. Four more had been agreed and start in 2027. Six more councils had a proposal on the table with nothing decided. This page sets them side by side for hosts.</p>
<h2 id="agreed">The five agreed schemes</h2>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>Rate</th><th>Starts</th><th>Bookings count from</th><th>Limit on nights</th><th>Host may keep</th></tr></thead>
<tbody>
<tr><td class="n"><a href="../edinburgh-visitor-levy/">Edinburgh</a></td><td>{ED["rate_percent"]}%</td><td>Running since {day(ED["start"])}</td><td>{day(ED["bookings_from"])}</td><td>{ED["night_cap"]} nights in a row</td><td>{ED["host_keeps_percent"]}% of the levy</td></tr>
<tr><td class="n"><a href="../glasgow-visitor-levy/">Glasgow</a></td><td>{GL["rate_percent"]}%</td><td>{day(GL["start"])}</td><td>{day(GL["bookings_from"])}</td><td>None</td><td>{GL["host_keeps_percent"]}%</td></tr>
<tr><td class="n"><a href="../aberdeen-visitor-levy/">Aberdeen</a></td><td>{AB["rate_percent"]}%</td><td>{day(AB["start"])}</td><td>{day(AB["bookings_from"])}</td><td>None</td><td>{AB["host_keeps_percent"]:g}%</td></tr>
<tr><td class="n"><a href="../stirling-visitor-levy/">Stirling</a></td><td>{ST["rate_percent"]}%</td><td>{day(ST["start"])}</td><td>{day(ST["bookings_from"])}</td><td>None for the host. The guest can claim after {ST["refund_after_paid_nights"]} paid nights</td><td>{ST["host_keeps_percent"]}%</td></tr>
<tr><td class="n"><a href="../west-dunbartonshire-visitor-levy/">West Dunbartonshire</a></td><td>{WD["rate_percent"]}%</td><td>{day(WD["start"])}</td><td>{day(WD["bookings_from"])}</td><td>Not given</td><td>{WD["host_keeps_percent"]}%</td></tr>
</tbody></table></div>
<p>Each percentage is of the price of the accommodation before VAT. "Bookings count from" is the day from which a booking for a stay after the start day already carries the levy: each guide has a checker for it. Aberdeen's {AB["host_keeps_percent"]:g}% is the figure given by {a("visitorlevy_scot_schemes", "visitorlevy.scot")}, the national returns service. The council's own pages did not give one.</p>
<p>These five are the councils on VisitScotland's {a("visitscotland", "list of approved schemes")} (last updated 9 September 2026). To work out the levy on a stay, use the <a href="../visitor-levy-calculator/">levy calculator</a>.</p>
<h2 id="proposed">Six councils with a proposal and no decision</h2>
<p>Nothing below is in force. Each council's own page says no decision has been made. VisitScotland's page (last updated 9 September 2026) lists Dundee, Falkirk and Highland under "{e(SC["quotes"]["consultations_heading"])}". Fife's Cabinet Committee agreed to consult after that, on {day(FI["cabinet_agreed"])}. Argyll and Bute and Perth and Kinross are not named on VisitScotland's page: their rows come from each council's own pages.</p>
<div class="tablewrap"><table>
<thead><tr><th>Place</th><th>What is proposed</th><th>Where it stands</th><th>Earliest start the council gives</th></tr></thead>
<tbody>
<tr><td class="n"><a href="../highland-visitor-levy/">Highland</a></td><td>A fixed amount: £{HL["proposed_gbp"]["higher"]} a night for each room or area, and £{HL["proposed_gbp"]["lower"]} on campsites and caravan parks</td><td>Views asked for until {day(HL["consultation_closes"])}</td><td>{e(HL["earliest_start"])}</td></tr>
<tr><td class="n"><a href="../fife-visitor-levy/">Fife</a></td><td>A fixed amount of £{FI["proposed_gbp"]["options"][0]}, £{FI["proposed_gbp"]["options"][1]} or £{FI["proposed_gbp"]["options"][2]} a night for each unit</td><td>A consultation on a draft scheme was agreed on {day(FI["cabinet_agreed"])}</td><td>{e(FI["earliest_start"][0].upper() + FI["earliest_start"][1:])}</td></tr>
<tr><td class="n"><a href="../falkirk-visitor-levy/">Falkirk</a></td><td>{FK["proposed_percent"]}% of the amount charged for the accommodation</td><td>Views were asked for until {day(FK["consultation_closed"])}</td><td>{e(FK["earliest_start"])}</td></tr>
<tr><td class="n"><a href="../dundee-visitor-levy/">Dundee</a></td><td>Two options: {DU["options"]["percent"]}%, or a fixed £{DU["options"]["fixed_gbp"]} a night</td><td>Views were asked for until {day(DU["consultation_closed"])}</td><td>{e(DU["earliest_start"])}</td></tr>
<tr><td class="n"><a href="../argyll-and-bute-visitor-levy/">Argyll and Bute</a></td><td>A fixed amount: £{AY["proposed_gbp"]} a night for each room or area</td><td>Views were asked for until {day(AY["consultation_closed"])}. The findings are due at a council meeting on {AY["council_meets"]}</td><td>{e(AY["earliest_start"][0].upper() + AY["earliest_start"][1:])} (indicative)</td></tr>
<tr><td class="n"><a href="../perth-and-kinross-visitor-levy/">Perth and Kinross</a></td><td>A fixed amount for each room or area for each night: £{PK["proposed_gbp"]["reference"]} as the starting point, with £{PK["proposed_gbp"]["options"][0]} and £{PK["proposed_gbp"]["options"][2]} also asked about</td><td>Views were asked for until {day(PK["consultation_closed"])}. A report is due in {PK["report_due"]}</td><td>Not given</td></tr>
</tbody></table></div>
<ul>
<li><b>Highland.</b> "{e(HLQ["no_decision"])}"</li>
<li><b>Fife.</b> "{e(FIQ["no_decision"])}"</li>
<li><b>Falkirk.</b> "{e(FKQ["no_decision"])}"</li>
<li><b>Dundee.</b> "{e(DUQ["no_decision"])}"</li>
<li><b>Argyll and Bute.</b> "{e(AYQ["no_decision"])}"</li>
<li><b>Perth and Kinross.</b> "{e(PKQ["no_decision"])}"</li>
</ul>
<h2 id="early">Seven more councils that have published something</h2>
<p>VisitScotland's page lists eight councils under the heading "{e(SC["quotes"]["early_engagement_heading"])}". Fife is one, and is in the table above. We followed the link for each of the other seven on {CHECKED}. None has an agreed levy.</p>
<ul>
{_sp_early_rows}
</ul>
<p>Some of those pages are a year or two old. The <a href="../#lookup">lookup on our home page</a> has the full answer for each, with the page we read.</p>
<h2 id="others">Two more councils whose own pages we read</h2>
<p>East Lothian and Shetland are on none of VisitScotland's lists either. We read each council's own pages on {CHECKED}. Neither has an agreed levy.</p>
<ul>
{_sp_other_rows}
</ul>
<h2 id="elsewhere">Anywhere else in Scotland</h2>
<p>A council that is not named on this page is on none of VisitScotland's three lists: approved schemes, consultations and early engagement. We have not read those councils' own pages, so we cannot say what each is doing. Being off the lists does not mean nothing is happening: Argyll and Bute and Perth and Kinross were both off them with a draft scheme out for views. VisitScotland's page was last updated on 9 September 2026, and things move. Check your own council's website.</p>
<p>What can be said for every council is the notice the law requires. The Scottish Government's page says: "{e(SC["quotes"]["notice_18_months"])}" So a council that has announced nothing cannot start a levy for at least 18 months.</p>
<h2 id="law">What the law says</h2>
<p>The {a("govscot_policy", "Scottish Government's page on the local visitor levy")} (modified 27 May 2026) says: "{e(SC["quotes"]["what_it_is"])}".</p>
<ul>
<li><b>When it was passed.</b> "{e(SC["quotes"]["act_2024"])}"</li>
<li><b>Who decides.</b> "{e(SC["quotes"]["who_decides"])}"</li>
<li><b>Notice.</b> "{e(SC["quotes"]["notice_18_months"])}" And: "{e(SC["quotes"]["notice_6_months"])}"</li>
<li><b>A fixed amount is now allowed.</b> {e(SC["amendment_act_2026"])} All five agreed schemes are percentages. The proposals in Highland, Fife, Argyll and Bute and Perth and Kinross are fixed amounts.</li>
</ul>
<h2 id="hosts">What a host in a levy area must do</h2>
<p>VisitScotland lists five things:</p>
<ol>
{"".join(f"<li>{e(x)}.</li>" for x in SC["visitscotland_host_steps"])}
</ol>
<p>{e(SC["payment_platform"])} See <a href="../registering-for-the-visitor-levy/">registering, place by place</a> and <a href="../visitor-levy-records-and-returns/">records and returns</a>.</p>
<p>The levy is the same thing for a hotel and for one room let on a booking site. Our pages on <a href="../airbnb-booking-com-vrbo-visitor-levy/">Airbnb, Booking.com and Vrbo</a>, <a href="../showing-the-visitor-levy-in-your-prices/">showing the levy in your prices</a>, <a href="../visitor-levy-exemptions-and-refunds/">exemptions</a> and <a href="../visitor-levy-penalties/">penalties</a> go through the rest.</p>
<h2 id="rest-of-uk">Wales and England</h2>
<p>Wales has its own law: <a href="../wales-visitor-levy-and-register/">the Welsh levy and the register</a>. England has no visitor levy yet: see <a href="../england-visitor-levy-and-register/">what is planned for England</a> and <a href="../tourist-tax-england-manchester-liverpool/">the hotel charges in Manchester and Liverpool</a>.</p>"""
sp_faq = [
    ("Is there a tourist tax in Scotland?", f"Not a national one. Scottish law lets each council choose whether to charge a visitor levy, which many people call a tourist tax. On 1 December 2026 Edinburgh's was running, at {ED['rate_percent']}% of the accommodation price before VAT, and four more councils had agreed one to start in 2027."),
    ("Which Scottish councils have a tourist tax?", "VisitScotland's list of approved schemes (last updated 9 September 2026) has five: City of Edinburgh, Glasgow City, Aberdeen City, Stirling and West Dunbartonshire. Edinburgh's started on 24 July 2026. The other four start in 2027."),
    ("When does the tourist tax start in Scotland?", f"It depends on the council. Edinburgh: {day(ED['start'])}. Glasgow: {day(GL['start'])}. Aberdeen: {day(AB['start'])}. Stirling: {day(ST['start'])}. West Dunbartonshire: {day(WD['start'])}. In each place, bookings made from an earlier day for stays after the start day already count."),
    ("How much is the tourist tax in Scotland?", f"Each council sets its own rate. The five agreed schemes are a percentage of the price of the accommodation before VAT: {ED['rate_percent']}% in Edinburgh, {GL['rate_percent']}% in Glasgow, {AB['rate_percent']}% in Aberdeen, {ST['rate_percent']}% in Stirling and {WD['rate_percent']}% in West Dunbartonshire."),
    ("Is there a tourist tax in the Highlands?", "No. The Highland Council has asked for views on a proposed levy until 10 December 2026, and its page says no decision has been made to introduce one."),
    ("Is there a tourist tax in Argyll and Bute or in Perth and Kinross?", "No. Both councils have asked for views on a draft scheme of a fixed amount for each room for each night, £5 in Argyll and Bute and £4 as the starting point in Perth and Kinross. On 1 December 2026 each council's own page said no decision had been made."),
    ("Who collects the visitor levy in Scotland?", "The place the guest stays. VisitScotland says an accommodation provider in a levy area must include the levy in all pricing information, collect it from the visitor, pay it to the local authority and submit records."),
]
guide("scotland-tourist-tax-visitor-levy-by-council/", "Tourist tax in Scotland: the visitor levy, council by council (rates and start dates)",
      "Scotland's tourist tax is a visitor levy set by each council. The five agreed schemes with rates and start days, the six councils with a proposal, and what the law requires of hosts.",
      sp_body, sp_faq, SP["sources"])

# ---------- Dates page, with a calendar file for each place ----------
# Every date here is taken from facts.json. A date goes into a calendar file only when an official page gives it as a day.
# A month with no day ("July 2027") is shown on the page and left out of the calendar files.
import calendar
import datetime
import hashlib
import re


def _span(text):
    """'1 to 30 October 2026', '14 June to 30 June 2027' or '13 November 2026' gives (first day, last day)."""
    s = text.split("(")[0].strip()
    m = re.fullmatch(r"(\d{1,2})(?: ([A-Z][a-z]+))? to (\d{1,2}) ([A-Z][a-z]+) (\d{4})", s)
    if m:
        d1, m1, d2, m2, y = m.groups()
        m1 = m1 or m2
        return (f"{y}-{MONTHS.index(m1) + 1:02d}-{int(d1):02d}", f"{y}-{MONTHS.index(m2) + 1:02d}-{int(d2):02d}")
    m = re.fullmatch(r"(\d{1,2}) ([A-Z][a-z]+) (\d{4})", s)
    d1, m1, y = m.groups()
    iso = f"{y}-{MONTHS.index(m1) + 1:02d}-{int(d1):02d}"
    return (iso, iso)


def _month(text):
    """'July 2027' gives (a sort key at the start of the month, the last day of the month)."""
    mname, y = text.split()
    mi = MONTHS.index(mname) + 1
    return (f"{y}-{mi:02d}-00", f"{y}-{mi:02d}-{calendar.monthrange(int(y), mi)[1]:02d}")


EVENTS = []   # sort key, last day it matters, text for 'When', place slugs, place name, what happens, source key, calendar entries


def ev(sort, end, when, slugs, place, what, src, cal=()):
    EVENTS.append({"sort": sort, "end": end, "when": when, "slugs": slugs, "place": place, "what": what, "src": src, "cal": list(cal)})


for r in ED["return_timetable"]:
    w1, w2 = _span(r["send_return"]); pay = _span(r["pay_by"])[0]
    ev(w1, pay, r["send_return"], "edinburgh", "Edinburgh", f"Send the return for stays from {r['stays']}. Pay by {r['pay_by']}.", "edin_guide",
       [(w1, f"Edinburgh visitor levy: the return for stays from {r['stays']} can be sent from today"),
        (w2, f"Edinburgh visitor levy: last day to send the return for stays from {r['stays']}"),
        (pay, f"Edinburgh visitor levy: pay by today for stays from {r['stays']}")])

ev(GL["start"], GL["start"], day(GL["start"]), "glasgow", "Glasgow", f"The levy starts. It applies to stays from this day that were booked on or after {day(GL['bookings_from'])}.", "glasgow_main",
   [(GL["start"], "Glasgow visitor levy starts today")])
_fq = GL["first_quarter"]; w1, w2 = _span(_fq["send_figures"]); p1, p2 = _span(_fq["pay"])
ev(w1, p2, _fq["send_figures"].split(" (")[0], "glasgow", "Glasgow",
   f"Send the first return, for stays from {_fq['stays']}. Then pay from {_fq['pay'].split(' (')[0]}, within 14 days of sending it. The council's User Guide gives these dates as an indication.", "glasgow_user_guide",
   [(w1, f"Glasgow visitor levy: the first return (stays from {_fq['stays']}) can be sent from today"),
    (w2, "Glasgow visitor levy: last day to send the first return (given by the council as an indication)"),
    (p2, "Glasgow visitor levy: last day to pay for the first quarter (given by the council as an indication)")])

ev(AB["start"], AB["start"], day(AB["start"]), "aberdeen", "Aberdeen",
   f"The levy starts. Bookings made on or after {day(AB['bookings_from'])} count, and so do older ones with nothing paid before that day.", "aberdeen_main",
   [(AB["start"], "Aberdeen visitor levy starts today")])
_s, _e = _month(AB["first_return"])
ev(_s, _e, AB["first_return"], "aberdeen", "Aberdeen", "First return and payment, for stays in April, May and June 2027. The council says a return must be sent within the 30 days after each period ends, and that it will publish the exact dates.", "aberdeen_main")
for _m, _what in [("October 2027", "July, August and September 2027"), ("January 2028", "October, November and December 2027"), ("April 2028", "January, February and March 2028")]:
    _s, _e = _month(_m)
    ev(_s, _e, _m, "aberdeen", "Aberdeen", f"Return and payment for stays in {_what}.", "aberdeen_main")

ev(ST["bookings_from"], ST["bookings_from"], day(ST["bookings_from"]), "stirling", "Stirling",
   f"Bookings made from this day count, for stays from {day(ST['start'])}. For bookings taken earlier, see the Stirling guide.", "stirling_details",
   [(ST["bookings_from"], f"Stirling visitor levy: bookings made from today count, for stays from {day(ST['start'])}")])
ev(ST["start"], ST["start"], day(ST["start"]), "stirling", "Stirling", "The levy starts.", "stirling_details", [(ST["start"], "Stirling visitor levy starts today")])
for _stays, _win in ST["submission_periods"]["rows"]:
    w1, w2 = _span(_win)
    ev(w1, w2, _win, "stirling", "Stirling", f"Send the return for stays from {_stays}. The council's scheme says the levy is payable when the return is sent. Its paper for hosts says then, or at least within 14 days of the end of this window.", "stirling_providers_pdf",
       [(w1, f"Stirling visitor levy: the return for stays from {_stays} can be sent from today"),
        (w2, f"Stirling visitor levy: last day of the return window for stays from {_stays}. The council's scheme says to pay with the return")])

_wd_words = {"Payment platform registration and training becomes available.": "Registration and training for the payment service become available.",
             "Visitor levy live.": f"The levy starts. Bookings made on or after {day(WD['bookings_from'])} count.",
             "Accommodation providers are due to make their first levy returns and payments.": "Hosts are due to make their first returns and payments."}
for _row in WD["timeline"]:
    if _row["when"] == day(WD["bookings_from"]): continue        # already passed: it is in the second table
    if re.fullmatch(r"[A-Z][a-z]+ \d{4}", _row["when"]):
        _s, _e = _month(_row["when"]); _cal = []
    else:
        _s = _e = _span(_row["when"])[0]; _cal = [(_s, "West Dunbartonshire visitor levy starts today")]
    ev(_s, _e, _row["when"], "west-dunbartonshire", "West Dunbartonshire", _wd_words.get(_row["what"], _row["what"]), "wdc_timeline", _cal)

ev(WA["register_by"], WA["register_by"], day(WA["register_by"]), "wales cardiff", "All of Wales",
   "Last day to register visitor accommodation with the Welsh Revenue Authority. The Welsh Government's Cardiff checklist says 'before' this day, so do not leave it until the day itself.", "wales_register",
   [(WA["register_by"], "Wales: register your visitor accommodation with the Welsh Revenue Authority by today (better: before today)")])
ev(CA["start"], CA["start"], day(CA["start"]), "cardiff", "Cardiff",
   f"The levy starts. Bookings made on or after {day(CA['bookings_from'])} count. The Welsh Government's guide says its online service opens on this day.", "cardiff_council",
   [(CA["start"], "Cardiff visitor levy starts today")])
for _dl, (_py, _by) in zip(WA["quarterly_deadlines"], [(2027, 2027), (2027, 2027), (2027, 2028), (2028, 2028)]):
    _txt = _dl["by"]
    if "leap" in _txt: _txt = "29 February" if calendar.isleap(_by) else "1 March"
    _iso = _span(f"{_txt} {_by}")[0]
    ev(_iso, _iso, f"{_txt} {_by}", "cardiff", "Cardiff", f"File and pay for stays from {_dl['period']} {_py}, if you file every 3 months.", "wales_when_to_pay",
       [(_iso, f"Cardiff visitor levy: last day to file and pay for {_dl['period']} {_py} (if you file every 3 months)")])
ev("2028-05-31", "2028-05-31", f"{WA['yearly_return_by']} 2028", "cardiff", "Cardiff", "File and pay for 1 April 2027 to 31 March 2028, if you file once a year.", "wales_when_to_pay",
   [("2028-05-31", "Cardiff visitor levy: last day to file and pay for 1 April 2027 to 31 March 2028 (if you file once a year)")])

_hc = facts["not_decided"]["highland"]["consultation_closes"]
ev(_hc, _hc, day(_hc), "highland", "Highland", "The consultation on the proposed levy closes. Nothing has been decided.", "highland_news_extended",
   [(_hc, "Highland: the consultation on the proposed visitor levy closes today")])
_s, _e = _month("January 2027")
ev(_s, _e, "January 2027", "highland", "Highland", "Councillors are due to consider whether to go ahead.", "highland_news_extended")
ev(_s, _e, "January 2027", "falkirk", "Falkirk", "The council is expected to consider the answers to its consultation when it decides whether to bring in a scheme.", "falkirk_news")
ev("2026-12-17", "2026-12-17", "17 December 2026", "argyll-and-bute", "Argyll and Bute", "The findings of the consultation on a proposed levy are due at a meeting of the council. Nothing has been decided. The council's page gives the day and month with no year: it is about the 2026 consultation.", "argyll_levy_page")
_s, _e = _month("December 2026")
ev(_s, _e, "December 2026", "perth-and-kinross", "Perth and Kinross", "A report on the consultation is due to go to the council, which will then decide whether to bring in a levy.", "pkc_early")
_s, _e = _month(facts["england_register"]["expected"])
ev(_s, _e, facts["england_register"]["expected"], "england", "England", "The national register for short-term lets is expected to begin. This is planned and not in force.", "eng_lets_guidance")
EVENTS = [x for x in EVENTS if x["end"] >= CHECKED_ISO]     # a window that had closed when the pages were read is left out
for x in EVENTS: x["cal"] = [c for c in x["cal"] if c[0] >= CHECKED_ISO]
EVENTS.sort(key=lambda x: (x["sort"], x["place"]))


def _ics_text(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _fold(line):
    out, b = [], line.encode("utf-8")
    while len(b) > 75:
        cut = 75
        while (b[cut] & 0xC0) == 0x80: cut -= 1
        out.append(b[:cut].decode("utf-8")); b = b" " + b[cut:]
    out.append(b.decode("utf-8"))
    return "\r\n".join(out)


DATES_DIR = os.path.join(OUT, "visitor-levy-dates")
os.makedirs(DATES_DIR, exist_ok=True)


def write_ics(fname, name, slug):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Host Rules Check//Visitor levy dates//EN", "CALSCALE:GREGORIAN", "METHOD:PUBLISH", "X-WR-CALNAME:" + _ics_text(name)]
    n = 0
    for x in EVENTS:
        if slug != "all" and slug not in x["slugs"].split(): continue
        for iso, summary in x["cal"]:
            d = datetime.date.fromisoformat(iso)
            note = (f"From the official pages read on {CHECKED}. Dates can change, so check the official page before you rely on this: {SOURCES[x['src']]['url']}\n"
                    f"Made by Host Rules Check, which is independent and not official. {BASE}visitor-levy-dates/")
            lines += ["BEGIN:VEVENT", "UID:" + hashlib.sha1((iso + summary).encode("utf-8")).hexdigest()[:24] + "@host-rules-check",
                      "DTSTAMP:" + CHECKED_ISO.replace("-", "") + "T000000Z", "DTSTART;VALUE=DATE:" + d.strftime("%Y%m%d"),
                      "DTEND;VALUE=DATE:" + (d + datetime.timedelta(days=1)).strftime("%Y%m%d"), "SUMMARY:" + _ics_text(summary),
                      "DESCRIPTION:" + _ics_text(note), "TRANSP:TRANSPARENT", "END:VEVENT"]
            n += 1
    lines.append("END:VCALENDAR")
    with open(os.path.join(DATES_DIR, fname), "w", encoding="utf-8", newline="") as fh:
        fh.write("\r\n".join(_fold(x) for x in lines) + "\r\n")
    return n


CAL_FILES = [("all", "every place", "visitor-levy-dates-all.ics", "Visitor levy dates (Host Rules Check)"),
             ("edinburgh", "Edinburgh", "visitor-levy-dates-edinburgh.ics", "Edinburgh visitor levy dates"),
             ("glasgow", "Glasgow", "visitor-levy-dates-glasgow.ics", "Glasgow visitor levy dates"),
             ("aberdeen", "Aberdeen", "visitor-levy-dates-aberdeen.ics", "Aberdeen visitor levy dates"),
             ("stirling", "Stirling", "visitor-levy-dates-stirling.ics", "Stirling visitor levy dates"),
             ("west-dunbartonshire", "West Dunbartonshire", "visitor-levy-dates-west-dunbartonshire.ics", "West Dunbartonshire visitor levy dates"),
             ("cardiff", "Cardiff", "visitor-levy-dates-cardiff.ics", "Cardiff visitor levy dates"),
             ("wales", "the rest of Wales", "visitor-levy-dates-wales.ics", "Wales: register your visitor accommodation")]
CAL_COUNTS = {slug: write_ics(fname, name, slug) for slug, _, fname, name in CAL_FILES}

_rows = "\n".join(f'<tr data-p="{x["slugs"]}" data-end="{x["end"]}"><td style="width:34%"><b>{e(x["when"])}</b></td><td><b>{e(x["place"])}.</b> {e(x["what"])}</td></tr>' for x in EVENTS)
_past = [(ED["bookings_from"], "Edinburgh", f"Bookings made on or after this day count, for stays from {day(ED['start'])}."),
         (GL["bookings_from"], "Glasgow", f"Bookings made on or after this day count, for stays from {day(GL['start'])}."),
         (ED["start"], "Edinburgh", "The levy started."),
         (CA["bookings_from"], "Cardiff", f"Bookings made on or after this day count, for stays from {day(CA['start'])}."),
         (AB["bookings_from"], "Aberdeen", f"Bookings made on or after this day count, for stays from {day(AB['start'])}. So do older ones with nothing paid before it."),
         (WD["bookings_from"], "West Dunbartonshire", f"Bookings made on or after this day count, for stays from {day(WD['start'])}.")]
_past.sort(key=lambda x: (x[0], x[1]))
_past_rows = "\n".join(f'<tr><td style="width:34%"><b>{day(d)}</b></td><td><b>{e(p)}.</b> {e(w)}</td></tr>' for d, p, w in _past)
_opts = "".join(f'<option value="{slug}">{e(label[0].upper() + label[1:])}</option>' for slug, label, _, _ in CAL_FILES) + '<option value="highland">Highland</option><option value="falkirk">Falkirk</option><option value="argyll-and-bute">Argyll and Bute</option><option value="perth-and-kinross">Perth and Kinross</option><option value="england">England</option>'
_cal_list = "\n".join(f'<li><a href="{fname}" download>{e(label[0].upper() + label[1:])}</a> ({CAL_COUNTS[slug]} {"entry" if CAL_COUNTS[slug] == 1 else "entries"})</li>' for slug, label, fname, _ in CAL_FILES)
dt_body = f"""<h1>Visitor levy dates for hosts: every start day and return date, in order</h1>
<p class="lead">The visitor levy comes with a lot of dates: the day it starts, the day bookings count from, and a return to send every few months. This page puts the dates the official pages give in order, with a free calendar file you can add to your phone. Read on {CHECKED}.</p>
<div class="card" id="pick">
<h2 style="margin-top:0">Show the dates for my place</h2>
<label for="dp">Where is the place you let?</label>
<select id="dp">{_opts}</select>
<div id="dcal" aria-live="polite"></div>
<p class="hint">Nothing you choose leaves your phone or computer.</p>
</div>
<h2 id="coming">The dates, in order</h2>
<p>A month with no day, such as "July 2027", means the official page gives the month only.</p>
<div class="tablewrap"><table id="dates" style="min-width:0">
<thead><tr><th>When</th><th>Where and what</th></tr></thead>
<tbody>
{_rows}
</tbody></table></div>
<h2 id="passed">Days that have already passed, and still matter</h2>
<p>Each place has a day from which bookings count. All but Stirling's had passed when this page was written, which is why a booking you already hold may carry the levy.</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>Day</th><th>Where and what</th></tr></thead>
<tbody>
{_past_rows}
</tbody></table></div>
<p>To test one booking against these days, use the "Does this booking count?" checker on the guide for your place. When each council opens registration, and how to sign in, is on our page about <a href="../registering-for-the-visitor-levy/">registering</a>.</p>
<h2 id="calendar">Add the dates to your calendar</h2>
<p>Each file below adds the dates for one place to the calendar on your phone or computer. Open the file and your calendar app will offer to add them. They work with Apple Calendar, Google Calendar and Outlook.</p>
<ul>
{_cal_list}
</ul>
<div class="note"><b>These files are our own, not official.</b> A date is in a file only where an official page gives it as a day. A month with no day is on this page and not in the files. The files do not update themselves: if a council changes a date, the entry in your calendar stays as it was. Look at this page, and your council's, before each return.</div>
<h2 id="not-given">Dates the official pages have not given</h2>
<p>The official pages did not give these on {CHECKED}. We have not guessed them.</p>
<ul>
<li>Glasgow's return and payment dates after the first quarter. The council's User Guide gives the first quarter only, as an indication.</li>
<li>The exact days for Aberdeen's returns. The council gives the months, and says a return is due within 30 days of the end of each period.</li>
<li>The exact days for West Dunbartonshire's first returns, and the day its registration opens. The council's timeline gives the months.</li>
<li>The day the national service opens for Stirling hosts to sign up. The council's Business Levy Leaflet says providers will be required to register from January 2027, and gives no day.</li>
<li>Any start day for Highland, Falkirk or Dundee. Highland and Falkirk say no decision has been made, and we have seen no decision from Dundee, whose page says a levy would not be brought in until the summer of 2028.</li>
<li>Any start day for Argyll and Bute or Perth and Kinross. Neither council has decided. Argyll and Bute's report gives the summer of 2028 as an indicative start, and Perth and Kinross's draft gives no date.</li>
<li>The day in December 2026 on which Perth and Kinross councillors will look at the report on their consultation.</li>
<li>The dates of Fife's consultation on its draft scheme, and any start day for Fife. Fife's draft scheme gives early 2029 as the earliest.</li>
<li>The day the register for short-term lets in England opens. GOV.UK says it is expected to begin in March 2027.</li>
</ul>
<p>The Edinburgh dates on this page run as far as the return for stays from July to September 2027. Edinburgh's returns carry on every 3 months after that.</p>"""
dt_faq = [
    ("When does the visitor levy start in each place?", f"Edinburgh's started on {day(ED['start'])}. Glasgow's starts on {day(GL['start'])}, Aberdeen's and Cardiff's on {day(AB['start'])}, Stirling's on {day(ST['start'])} and West Dunbartonshire's on {day(WD['start'])}."),
    ("When is the first visitor levy return due in Glasgow?", f"The council's User Guide gives the first quarter as an indication: figures for stays from {_fq['stays']} sent from {_fq['send_figures'].split(' (')[0]}, and payment from {_fq['pay'].split(' (')[0]}."),
    ("When must hosts in Wales register?", f"The Welsh Government's guide says you must register your visitor accommodation by {day(WA['register_by'])}, even if your local council does not charge Visitor Levy. Its checklist for Cardiff says to register before that day."),
    ("Are these calendar files official?", "No. They are made by Host Rules Check from the dates on the official pages. A date is in a file only where an official page gives it as a day. They do not update themselves, so check your council's page before each return."),
    ("Why do bookings count before the levy starts?", "Each scheme has two dates: the day the levy starts, which is about when the guest stays, and an earlier day from which bookings count, which is about when the booking was made. A booking made on or after the earlier day, for a stay on or after the start day, carries the levy."),
]
DT_JS = """
(function(){var FILES=__FILES__;var sel=document.getElementById('dp'),rows=document.querySelectorAll('#dates tbody tr'),cal=document.getElementById('dcal');
var n=new Date(),today=n.getFullYear()+'-'+('0'+(n.getMonth()+1)).slice(-2)+'-'+('0'+n.getDate()).slice(-2);
for(var i=0;i<rows.length;i++){if(rows[i].getAttribute('data-end')<today){rows[i].style.opacity='0.55';rows[i].cells[0].appendChild(document.createTextNode(' (passed)'));}}
function go(){var v=sel.value,shown=0;for(var i=0;i<rows.length;i++){var on=v==='all'||rows[i].getAttribute('data-p').split(' ').indexOf(v)>=0;rows[i].style.display=on?'':'none';if(on)shown++;}
var f=FILES[v],h='<p style="margin-bottom:0">'+shown+(shown===1?' date':' dates')+' shown below.</p>';
if(f&&f[1]>0)h='<p><a href="'+f[0]+'" download><b>Add '+(v==='all'?'all the dates':'these dates')+' to my calendar</b></a> ('+f[1]+(f[1]===1?' entry':' entries')+')</p>'+h;
cal.innerHTML=h;}
sel.addEventListener('change',go);go();})();
""".replace("__FILES__", json.dumps({slug: [fname, CAL_COUNTS[slug]] for slug, _, fname, _ in CAL_FILES}))
DT_SOURCES = ["edin_guide", "glasgow_main", "glasgow_timeline", "glasgow_user_guide", "aberdeen_main", "aberdeen_timeline", "stirling_details", "stirling_providers_pdf", "stirling_scheme_pdf", "stirling_leaflet",
              "wdc_main", "wdc_timeline", "wales_register", "wales_register_overview", "wales_when_to_pay", "wales_cardiff_checklist", "cardiff_council",
              "highland_news_extended", "falkirk_news", "eng_lets_guidance"]
guide("visitor-levy-dates/", "Visitor levy dates for hosts: start days, return dates and a free calendar file",
      "Every visitor levy date for hosts in one list: start days, the days bookings count from, and return and payment dates for Edinburgh, Glasgow, Aberdeen, Stirling, West Dunbartonshire and Cardiff. Free calendar file.",
      dt_body, dt_faq, DT_SOURCES, DT_JS)

# ---------- What has changed: the newest official news, with dates ----------
# The list is latest_changes in facts.json. Add a line there each time a re-read finds something new, then run this script.
LC = sorted(facts["latest_changes"]["items"], key=lambda x: x["when"], reverse=True)


def _lc_row(x):
    links = []
    if x.get("page"): links.append(f'<a href="../{x["page"]}">Our guide</a>')
    if x.get("source"): links.append(f'<a href="{e(SOURCES[x["source"]]["url"])}" rel="noopener">The official page</a>')
    tail = (" " + " · ".join(links)) if links else ""
    return f'<tr><td style="width:34%"><b>{e(x["when_text"])}</b></td><td><b>{e(x["place"])}.</b> {e(x["what"])}{tail}</td></tr>'


_lc_dated = [k for k in SOURCES if not SOURCES[k]["page_date"].startswith("no date")]
_lc_undated = len(SOURCES) - len(_lc_dated)
_lc_list = "\n".join(f'<li><a href="{e(SOURCES[k]["url"])}" rel="noopener">{e(SOURCES[k]["name"])}</a>: {e(SOURCES[k]["page_date"])}</li>' for k in _lc_dated)
lc_body = f"""<h1>What has changed: visitor levy news for hosts, newest first</h1>
<p class="lead">Councils and governments are still publishing guidance on the visitor levy, five more Scottish councils have asked for views on one, and Fife has agreed to consult. This page lists what the official pages have said and when, newest first, so that you can see at a glance whether anything is new since you last looked. Read on {CHECKED}.</p>
<h2 id="changes">The news, newest first</h2>
<p>Each date is the official page's own date, or the day the thing happened.</p>
<div class="tablewrap"><table style="min-width:0">
<thead><tr><th>When</th><th>Where and what</th></tr></thead>
<tbody>
{chr(10).join(_lc_row(x) for x in LC)}
</tbody></table></div>
<h2 id="next">What is expected next</h2>
<ul>
<li><b>{day(facts["not_decided"]["highland"]["consultation_closes"])}:</b> Highland's consultation closes.</li>
<li><b>January 2027:</b> Highland's councillors are due to consider its scheme, and Falkirk's council is expected to consider the answers to its consultation.</li>
<li><b>{day(GL["start"])}:</b> Glasgow's levy starts.</li>
<li><b>March 2027:</b> the register for short-term lets in England is expected to begin. It is planned, and not in force.</li>
<li><b>{day(WA["register_by"])}:</b> the last day for hosts in Wales to register.</li>
</ul>
<p>Every date for hosts is on the <a href="../visitor-levy-dates/">dates page</a>, with a calendar file.</p>
<h2 id="updated">The date on each official page</h2>
<p>These are the dates printed on the official pages and papers when we read them on {CHECKED}. If your council's page now shows a later date than the one here, something on it has changed since we read it.</p>
<ul>
{_lc_list}
</ul>
<p>{_lc_undated} of the official pages we read show no date at all, so the page itself cannot tell you when it last changed. They are listed, with links, at the foot of each guide.</p>
<div class="note"><b>How this page is kept.</b> We add a line here each time we read the official pages again and find something new. We only say what changed on a page when the page itself says so. The date at the top of this page is the day the official pages were last read.</div>"""
_lc_new = [x for x in LC if x.get("source")][0]
lc_faq = [
    ("What is the newest news on the visitor levy for hosts?", f"The newest official item on {CHECKED} was dated {_lc_new['when_text']}: {_lc_new['place']}. {_lc_new['what']}"),
    ("Which councils have still to decide on a visitor levy?", "Of the councils this site follows, Highland and Falkirk have consulted and say no decision has been made, and we have seen no decision from Dundee. Edinburgh, Glasgow, Aberdeen, Stirling, West Dunbartonshire and Cardiff have agreed a levy."),
    ("How do I know if my council's page has changed since you read it?", "Look at the date printed on the council's page and compare it with the date in the list on this page. If the council's date is later, something on its page has changed since we read it. Some official pages show no date."),
]
LC_SOURCES = []
for x in LC:
    if x.get("source") and x["source"] not in LC_SOURCES: LC_SOURCES.append(x["source"])
guide("visitor-levy-latest-changes/", "What has changed: visitor levy news for hosts, newest first",
      "The newest official news on the visitor levy for holiday-let hosts in Scotland, Wales and England, with dates: what each council and government page has said, and when each was last changed.",
      lc_body, lc_faq, LC_SOURCES)

# ---------- Sitemap ----------
urls = [""] + [p for p, _ in ALL_PAGES]
with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in urls:
        f.write(f"  <url><loc>{BASE}{u}</loc><lastmod>{CHECKED_ISO}</lastmod></url>\n")
    f.write("</urlset>\n")

# ---------- The "page not found" page (404.html) ----------
page("", "Page not found | Host Rules Check",
     "That page is not on Host Rules Check. Here are the free visitor levy lookup, calculator and guides for hosts.",
     f"""<h1>We could not find that page</h1>
<p class="lead">The address may have been typed wrongly, or the page may have moved. Everything on Host Rules Check is one press away from here.</p>
<h2>Free tools</h2>
<div class="tools">
<a href="{BASE}#lookup"><b>Does my place charge a visitor levy?</b>The lookup, and every place this site follows.</a>
<a href="{BASE}visitor-levy-calculator/"><b>Visitor levy calculator</b>Work out the levy on one stay, using each council's own published rate.</a>
<a href="{BASE}visitor-levy-dates/"><b>Dates for your diary</b>Every start day and return date in order.</a>
</div>
<h2>Guides</h2>
<p>Every guide is listed on the <a href="{BASE}#guides">home page</a>.</p>
""", 0, not_found=True)

# ---------- robots.txt: tells search engines that every page may be read, and where the page list is ----------
with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
    f.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")
print("built", len(urls), "pages")

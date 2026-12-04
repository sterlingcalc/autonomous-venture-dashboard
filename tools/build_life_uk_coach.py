#!/usr/bin/env python3
"""Builds the Life UK Coach pages in sites/life-uk-coach/.

Run from the top of the repository:  python3 tools/build_life_uk_coach.py

Life UK Coach is a practice site for the Life in the UK test (the test people take for settlement or British
citizenship). Three full practice tests, study notes and one page for each free question are free. The paid
Pass Pack (more tests and printable revision notes) is locked: its questions are NOT in this repository. They are
kept in the project's private folder (/mnt/project-files/life-uk-coach/) and only the locked copies are put into
sites/life-uk-coach/pass-pack/files/ by make_pass_pack.py there. A run that cannot see that folder must leave the
locked files alone.

The free questions are in sites/life-uk-coach/questions.txt (the layout is explained at the top of that file).
Settings (price, pay link, what is in the pack) are in tools/life-uk-coach.config.json. While 'pay_link' is empty
the sales page says the pack is not on sale yet and no buy button is shown.

Rules for this site (see CLAUDE.md, "Life UK Coach"):
 - It is NOT official. Every page says so. Never use a crown, a government look or the word "official" about us.
 - Never promise a pass. Never copy a question from the real test, the handbook's wording or another site.
 - Facts about the test itself (price, length, pass mark, booking) come from GOV.UK, read on the CHECKED date.
 - Only ever send people to GOV.UK to book the test.
"""
import hashlib
import html
import json
import os
import random
import re

HOST = "lifeukcoach.co.uk"   # the site's own address since 2 Dec 2026
SITE_PATH = "/"
BASE = "https://" + HOST + SITE_PATH
# The site's name for search engines: WebSite data on the home page only (Google's "Site names in Google Search").
SITE_LD = ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite",
           "name": "Life UK Coach", "alternateName": ["lifeukcoach.co.uk"], "url": BASE}, ensure_ascii=False) + "</script>\n")
# Where the same pages still sit on the free shared address. A visitor who lands there is sent on to BASE, with
# anything after "?" kept, so a buyer's link to the Pass Pack still opens.
OLD_HOST = "sterlingcalc.github.io"
OLD_PATH = "/autonomous-venture-dashboard/sites/life-uk-coach/"
MOVE_JS = ("(function(){try{var l=location;if(l.hostname==='" + OLD_HOST + "'&&l.pathname.indexOf('" + OLD_PATH + "')===0)"
           "l.replace('" + BASE + "'+l.pathname.slice(" + str(len(OLD_PATH)) + ")+l.search+l.hash);}catch(e){}})();")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "sites", "life-uk-coach")
SITE_ID = "life-uk-coach"

# Customer service address (since 2 Dec 2026): shown in the footer and under "Common questions" on every page.
# Cloudflare Email Routing passes it on to the owner's inbox, which is never written in this repository.
SUPPORT = "support@lifeukcoach.co.uk"
SUPPORT_A = '<a href="mailto:' + SUPPORT + '">' + SUPPORT + '</a>'
SUPPORT_FOOT = "<p><b>Contact:</b> questions about this site, or about something you bought from us? Email " + SUPPORT_A + ". We cannot help with booking the test or with visa questions: those are on GOV.UK.</p>"
SUPPORT_FAQ = '<p class="small">Something not answered here? Email ' + SUPPORT_A + '.</p>'

def with_support(body):
    """Puts the contact line straight under every 'Common questions' heading."""
    return re.sub(r'(<h2(?: id="questions")?>(?:Common questions|Questions people ask)</h2>)', lambda m: m.group(1) + "\n" + SUPPORT_FAQ, body)
NAME = "Life UK Coach"
CHECKED = "2 December 2026"
CHECKED_ISO = "2026-12-02"
COUNT_SPACE = "lifeukcoach-uk"
GOV = "https://www.gov.uk/life-in-the-uk-test"
SHOP = "https://www.officiallifeintheuk.co.uk/shop"
PASS_MARK = 18
PER_TEST = {1: 1, 2: 1, 3: 10, 4: 6, 5: 6}   # how many questions from each chapter go into one test of 24

CFG = json.load(open(os.path.join(HERE, "life-uk-coach.config.json"), encoding="utf-8"))
SHOPCFG = json.load(open(os.path.join(HERE, "shop.config.json"), encoding="utf-8"))
PRICE = "£%.2f" % CFG["price_gbp"]
ON_SALE = bool(CFG.get("pay_link")) and bool(CFG.get("pack", {}).get("tests"))
PACK = CFG.get("pack") or {}
e = html.escape

CHAPTERS = {
    1: ("values-and-principles", "The values and principles of the UK"),
    2: ("what-is-the-uk", "What is the UK?"),
    3: ("history", "A long and illustrious history"),
    4: ("modern-society", "A modern, thriving society"),
    5: ("government-and-law", "The UK government, the law and your role"),
}

# Short study notes for each chapter, in our own words. Keep them to facts the questions on this site use.
NOTES = {
    1: ["British life is built on shared values: democracy, the rule of law, individual liberty, tolerance of those with different faiths and beliefs, and taking part in community life.",
        "Everyone living in the UK is expected to respect and obey the law, respect the rights of others, treat others with fairness, look after themselves and their family, and look after the area they live in.",
        "In return the UK offers freedom of belief and religion, freedom of speech, freedom from unfair discrimination, the right to a fair trial and the right to join in the election of a government.",
        "There is no place in British society for extremism or intolerance.",
        "The test itself: 24 questions in 45 minutes, taken on a computer at a test centre."],
    2: ["The UK is made up of England, Scotland, Wales and Northern Ireland.",
        "Great Britain means England, Scotland and Wales only.",
        "The official name of the country is the United Kingdom of Great Britain and Northern Ireland.",
        "The Channel Islands and the Isle of Man are Crown dependencies. They have their own governments and are not part of the UK.",
        "St Helena and the Falkland Islands are British overseas territories. They are linked to the UK but are not part of it.",
        "The UK is governed by the Parliament at Westminster. Scotland, Wales and Northern Ireland also have parliaments or assemblies of their own."],
    3: ["The first farmers came about 6,000 years ago. Stonehenge is in Wiltshire and Skara Brae is on Orkney.",
        "Julius Caesar's invasion in 55 BC failed. Emperor Claudius invaded successfully in AD 43. The Romans stayed about 400 years and left in AD 410.",
        "Boudicca, queen of the Iceni, fought the Romans. Hadrian's Wall was built to keep out the Picts.",
        "The Jutes, Angles and Saxons came next. St Augustine became the first Archbishop of Canterbury.",
        "King Alfred the Great defeated the Vikings. In 1066 William, Duke of Normandy, won the Battle of Hastings.",
        "The Domesday Book listed towns, people, land and animals. King John agreed to the Magna Carta in 1215.",
        "The Black Death of 1348 killed about one third of the people of England.",
        "The Wars of the Roses (Lancaster and York) ended at Bosworth Field in 1485, and the Tudors began with Henry VII.",
        "Henry VIII had six wives and set up the Church of England. Elizabeth I's navy defeated the Spanish Armada in 1588.",
        "The Civil War began in 1642: Cavaliers for the king, Roundheads for Parliament. Charles I was executed in 1649 and Oliver Cromwell became Lord Protector.",
        "Charles II returned in 1660. The Great Fire of London was in 1666. The Glorious Revolution of 1688 made William of Orange king.",
        "The Act of Union of 1707 created the Kingdom of Great Britain. Sir Robert Walpole was the first Prime Minister.",
        "Nelson won at Trafalgar in 1805. Wellington beat Napoleon at Waterloo in 1815. Queen Victoria reigned from 1837 to 1901.",
        "Women over 30 got the vote in 1918, and women got the vote at 21, the same as men, in 1928.",
        "The First World War ended at 11.00 am on 11 November 1918. Winston Churchill led the country in the Second World War. The NHS began in 1948."],
    4: ["Capital cities: London, Edinburgh, Cardiff and Belfast.",
        "Patron saints: St David (Wales, 1 March), St Patrick (Northern Ireland, 17 March), St George (England, 23 April), St Andrew (Scotland, 30 November).",
        "The Church of England is also called the Anglican Church. The Archbishop of Canterbury is its spiritual leader. The Church of Scotland is Presbyterian.",
        "Festivals: Christmas, Easter, Diwali (the Festival of Lights), Hannukah, Eid al-Fitr and Vaisakhi.",
        "Bonfire Night, 5 November, remembers the failed plot of 1605 to blow up the Houses of Parliament. Remembrance Day is 11 November.",
        "The UK hosted the Olympic Games in 1908, 1948 and 2012. Wimbledon is the only Grand Slam tennis tournament played on grass. St Andrews is the home of golf.",
        "Writers to know: Jane Austen, Charles Dickens, Robert Louis Stevenson, Sir Arthur Conan Doyle, William Wordsworth.",
        "National flowers: rose (England), thistle (Scotland), daffodil (Wales), shamrock (Northern Ireland).",
        "Places: Big Ben is the great bell at the Houses of Parliament. The Giant's Causeway is in Northern Ireland. Snowdon is the highest mountain in Wales."],
    5: ["The UK is a parliamentary democracy with a constitutional monarchy. The constitution is not written in one single document.",
        "The UK has 650 constituencies. MPs are elected by 'first past the post' at a general election at least every five years.",
        "The Prime Minister lives at 10 Downing Street and appoints the cabinet. The Chancellor of the Exchequer looks after the economy. The Home Secretary is responsible for crime, policing and immigration.",
        "The Speaker chairs debates in the House of Commons and is neutral. Members of the House of Lords are not elected.",
        "The Scottish Parliament meets at Holyrood in Edinburgh. The Northern Ireland Assembly meets at Stormont in Belfast.",
        "You can vote at 18. Polling stations open from 7.00 am to 10.00 pm.",
        "Minor criminal cases go to a Magistrates' Court (a Justice of the Peace Court in Scotland). Serious cases go to a Crown Court with a jury.",
        "A jury has 12 members in England, Wales and Northern Ireland, and 15 in Scotland.",
        "You can drive a car at 17 and ride a moped at 16. A car over three years old needs an MOT test every year.",
        "Most people pay income tax through PAYE. National Insurance helps to pay for the State Pension and the NHS."],
}


# ---------- Questions ----------
def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return "-".join(s.split("-")[:8])[:50].strip("-")


def read_questions(path):
    """Reads a questions file. Returns a list of dicts: ch, q, o (answers in a fixed mixed order), a (which are right), why."""
    out = []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 5:
            raise SystemExit(f"{path} line {n}: too few parts")
        ch, q, right, why = int(parts[0]), parts[1], parts[2].split(";;"), parts[-1]
        wrong = [p for p in parts[3:-1] if p]
        if ch not in CHAPTERS or not q or not why or not wrong or not all(right):
            raise SystemExit(f"{path} line {n}: something is missing")
        if len(right) > 1 and "TWO" not in q:
            raise SystemExit(f"{path} line {n}: two right answers but the question does not say TWO")
        opts = right + wrong
        if len(set(opts)) != len(opts):
            raise SystemExit(f"{path} line {n}: the same answer appears twice")
        if set(opts) == {"True", "False"}:
            order = ["True", "False"]
        else:
            order = opts[:]
            random.Random(hashlib.sha256(q.encode()).hexdigest()).shuffle(order)
        out.append({"ch": ch, "q": q, "o": order, "a": sorted(order.index(r) for r in right), "why": why})
    seen = set()
    for x in out:
        if x["q"] in seen:
            raise SystemExit(f"{path}: the same question twice: {x['q']}")
        seen.add(x["q"])
    return out


def deal(questions, mix=PER_TEST):
    """Shares questions out into tests of 24 with the same number from each chapter in every test.
    Questions left over (not enough for a whole test) are not used."""
    by = {c: [x for x in questions if x["ch"] == c] for c in mix}
    count = min(len(by[c]) // n for c, n in mix.items())
    tests = []
    for t in range(count):
        qs = []
        for c, n in mix.items():
            qs += by[c][t * n:(t + 1) * n]
        random.Random(f"test-{t}-{len(questions)}").shuffle(qs)
        tests.append(qs)
    return tests


# ---------- Pages ----------
def count_js(path):
    key = path.strip("/").replace("/", "_") or "home"
    return ("(function(){try{var l=location;if(l.hostname!=='" + HOST + "'||l.pathname.indexOf('" + SITE_PATH + "')!==0||navigator.webdriver)return;"
            "fetch('https://abacus.jasoncameron.dev/hit/" + COUNT_SPACE + "/" + key + "',"
            "{mode:'no-cors',credentials:'omit',keepalive:true}).catch(function(){});}catch(e){}})();")


PAGES = []   # (path, lastmod) for the page list


def try_box(up, end=False):
    """A free practice test offered on a guide page: once in the first screen, once at the end (daily review,
    4 Dec 2026: guides were read but sent nobody on to a test or the Pass Pack)."""
    if end:
        return (f'<div class="trybox"><p><b>Ready to check what you know?</b> Free practice test: 24 questions, the same '
                f'pass mark as the real test, and every answer explained.</p>'
                f'<p><a class="btn" data-count="guide-try" href="{up}life-in-the-uk-practice-test-1/">Start free practice test 1</a></p></div>')
    return (f'<p class="trybox"><b>Free practice test:</b> 24 questions, answers explained, no sign-up. '
            f'<a data-count="guide-try" href="{up}life-in-the-uk-practice-test-1/">Start free test 1</a></p>')


def with_try_boxes(path, body, up, on):
    """Guide pages only: not the home page, a test, a question page, the Pass Pack or the about page."""
    if not on or path == "" or 'id="quiz"' in body or path.startswith(("pass-pack", "question/", "about", "privacy")):
        return body
    if "</h1>" not in body:
        return body
    body = body.replace("</h1>", "</h1>\n" + try_box(up), 1)
    return body + "\n" + try_box(up, end=True)


def page(path, title, desc, body, script="", head="", index=True, not_found=False):
    depth = len([p for p in path.split("/") if p])
    up = BASE if not_found else "../" * depth
    body = with_try_boxes(path, body, up, index and not not_found)
    if path == "" and not not_found:
        head = SITE_LD + head   # the home page tells search engines the site's name
    url = BASE + path
    robots = "" if index else '<meta name="robots" content="noindex">\n'
    doc = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<script>{MOVE_JS}</script>
{robots}<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="en_GB">
<meta property="og:image" content="{BASE}share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:site_name" content="{NAME}">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}style.css?v={CSS_V}">
{head}</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{up or './'}">Life UK <span>Coach</span></a>
<nav><a href="{up}life-in-the-uk-practice-test-1/">Practice tests</a><a href="{up}study/">Study notes</a><a href="{up}how-the-life-in-the-uk-test-works/">The test</a><a href="{up}pass-pack/">Pass Pack</a></nav>
</div></header>
<main class="wrap">
{with_support(body)}
</main>
<footer><div class="wrap">
<p><b>{NAME}</b> is an independent practice site for the Life in the UK test. It is <b>not</b> run by the government, the Home Office or the company that runs the test, and it is not the official practice material. Our questions are our own. They are not the real test questions.</p>
<p>You are only tested on the official handbook, <i>Life in the United Kingdom: A Guide for New Residents</i>. <a href="{up}life-in-the-uk-test-book/">Which book that is, and what it costs</a>. <a href="{SHOP}" rel="noopener">Buy it from the official shop</a>, and <a href="{GOV}" rel="noopener">book your test only on GOV.UK</a>. Facts about the test were last read on GOV.UK on {CHECKED}.</p>
{SUPPORT_FOOT}
<p>This site counts how many times each page is opened, using a free counting service. It uses no cookies and collects no names or other personal details. Your answers and scores stay on your own phone or computer. <a href="{up}about/">About this site</a>. Written with the help of AI and checked by the lab that runs it. Part of <a href="https://autonomousventurelab.co.uk/" rel="noopener">Autonomous Venture Lab</a>.</p>
</div></footer>
{script}
<script>{count_js(path)}</script>
</body>
</html>
"""
    full = os.path.join(OUT, path, "index.html")
    if not_found:
        # The "page not found" page. Cloudflare Pages shows 404.html for any wrong address, at that address, so every
        # link on it is a full address (up is BASE). Without it Cloudflare shows the home page for every wrong
        # address. It is kept out of search engines and is not counted.
        doc = doc.replace(f'<link rel="canonical" href="{url}">\n', '<meta name="robots" content="noindex">\n')
        doc = doc.replace(f'<meta property="og:url" content="{url}">\n', "")
        doc = doc.replace(f"<script>{count_js(path)}</script>\n", "")
        assert 'rel="canonical"' not in doc and "abacus" not in doc and 'content="noindex"' in doc
        full = os.path.join(OUT, "404.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(doc)
    if index and not not_found:
        PAGES.append(path)


def test_data(qs):
    return [{"q": x["q"], "o": x["o"], "a": x["a"], "why": x["why"], "c": CHAPTERS[x["ch"]][1]} for x in qs]


def plain_list(qs, up):
    """The questions as plain text with the answer folded away. Shown when the test engine has not started
    (no JavaScript), and read by search engines."""
    rows = []
    for x in qs:
        opts = "".join(f"<li>{e(o)}</li>" for o in x["o"])
        ans = " and ".join(e(x["o"][i]) for i in x["a"])
        link = f' <a href="{up}question/{x["slug"]}/">More on this question</a>' if x.get("slug") else ""
        rows.append(f'<li><p class="pq">{e(x["q"])}</p><ul class="po">{opts}</ul><details><summary>Show the answer</summary><p><b>{ans}.</b> {e(x["why"])}{link}</p></details></li>')
    return '<ol class="plain">\n' + "\n".join(rows) + "\n</ol>"


def pack_adds():
    return (f"{PACK['tests']} more full practice tests ({PACK['questions']} more questions, each explained) "
            f"and printable revision notes ({PACK['notes_pages']} pages) with the dates, people and places to remember.")


def pack_box(up, short=False):
    if not ON_SALE:
        return (f'<div class="packbox"><h2>The Pass Pack is coming soon</h2><p>More full practice tests and printable revision notes, for one small payment. '
                f'<a href="{up}pass-pack/">See what will be in it</a>.</p></div>')
    extra = "" if short else f"<p>One payment of {PRICE}. No subscription. 14-day money-back promise.</p>"
    return (f'<div class="packbox"><h2>Want more practice? Get the Pass Pack</h2>'
            f'<p><b>{PACK["tests"]} more full practice tests</b> ({PACK["questions"]} more questions, every one with a plain-English explanation) and <b>printable revision notes</b> ({PACK["notes_pages"]} pages) with the dates, people and places to remember.</p>'
            f'{extra}<p><a class="btn" href="{up}pass-pack/">See the Pass Pack, {PRICE}</a></p></div>')


def build():
    free = read_questions(os.path.join(OUT, "questions.txt"))
    used = set()
    for x in free:
        s = slug(x["q"])
        while s in used:
            s += "-2"
        used.add(s)
        x["slug"] = s
    tests = deal(free)
    if len(tests) < 3:
        raise SystemExit("Fewer than 3 free tests: add questions to questions.txt")
    n_free = len(tests) * 24
    in_test = {}
    for t, qs in enumerate(tests, 1):
        for x in qs:
            in_test[x["q"]] = t

    # ----- Home -----
    cards = "".join(
        f'<a class="card" href="life-in-the-uk-practice-test-{t}/"><b>Practice test {t}</b><span>24 questions. Free.</span></a>' for t in range(1, len(tests) + 1))
    chapter_cards = "".join(
        f'<a class="card" href="study/{s}/"><b>{e(t)}</b><span>Key facts and practice questions</span></a>' for c, (s, t) in CHAPTERS.items())
    faq = [
        ("How many questions are in the Life in the UK test?", "24. You have 45 minutes to answer them, on a computer at a test centre."),
        ("What is the pass mark for the Life in the UK test?", "You must score 75% or more. That is 18 right answers out of 24."),
        ("How much does the Life in the UK test cost?", "£50 each time you take it. You must book online on GOV.UK at least 3 days in advance."),
        ("Are these the real test questions?", "No. Nobody outside the test has the real questions. Ours are written by us from the topics of the official handbook, so you can check what you know and find your weak spots."),
        ("Is Life UK Coach official?", "No. It is an independent practice site. You are only tested on the official handbook, and the only official place to book the test is GOV.UK."),
    ]
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<section class="hero">
<h1>Life in the UK test practice for 2027</h1>
<p class="lead">Free practice tests in the same shape as the real one: 24 questions, 45 minutes, 18 to pass. Every answer comes with a short, plain-English explanation.</p>
<p><a class="btn big" href="life-in-the-uk-practice-test-1/">Start practice test 1</a></p>
<p class="small">No sign-up. No adverts. Works on a phone. Not the official test or the official practice material.</p>
</section>
<h2>Free practice tests</h2>
<div class="cards">{cards}</div>
<p>Each test has 24 questions, mixed from all five chapters of the handbook. Choose <b>practice mode</b> to see the answer after each question, or <b>exam mode</b> to work against the clock and see your result at the end.</p>
{pack_box("")}
<h2>Study by chapter</h2>
<div class="cards">{chapter_cards}</div>
<h2>About the real test</h2>
<ul>
<li><b>24 questions in 45 minutes.</b> You need 75% or more to pass, which is 18 right answers.</li>
<li><b>It costs £50</b> each time, and you must book at least 3 days in advance.</li>
<li><b>Book only on GOV.UK.</b> It is the only official booking service. <a href="{GOV}" rel="noopener">Book the Life in the UK test on GOV.UK</a>.</li>
<li><b>You are only tested on the official handbook.</b> Read it. Practice tests like ours help you check what you remember, but they do not replace the book.</li>
</ul>
<p><a href="british-citizenship-test/">The British citizenship test, in short</a> · <a href="british-citizenship-ceremony/">The citizenship ceremony</a> · <a href="life-in-the-uk-test-questions-and-answers/">Questions and answers from every chapter</a> · <a href="life-in-the-uk-test-online/">Can you take the test online?</a> · <a href="life-in-the-uk-test-book/">Which book you need</a> · <a href="life-in-the-uk-test-fee/">The test fee: £50, retakes and refunds</a> · <a href="indefinite-leave-to-remain/">Indefinite leave to remain (ILR), explained</a> · <a href="new-ilr-rules-earned-settlement/">New ILR rules (earned settlement): what is decided</a> · <a href="ilr-application/">ILR application: how to apply</a> · <a href="ilr-fee/">The ILR fee: £3,226 each</a> · <a href="ilr-requirements/">ILR requirements, route by route</a> · <a href="british-citizenship-cost/">What British citizenship costs in total</a> · <a href="british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="british-citizenship-by-marriage/">British citizenship by marriage</a> · <a href="british-citizenship-application/">How to apply for British citizenship</a> · <a href="british-citizenship-referees/">Citizenship referees: who can sign</a> · <a href="english-test-for-british-citizenship/">The English test for citizenship and ILR</a> · <a href="dual-citizenship-uk/">Dual citizenship: is it allowed?</a> · <a href="who-needs-to-take-the-life-in-the-uk-test/">Who needs the test, and who does not</a> · <a href="how-the-life-in-the-uk-test-works/">How the test works, step by step</a> · <a href="life-in-the-uk-test-pass-mark/">Pass mark and number of questions</a> · <a href="life-in-the-uk-test-result/">Your result, and how long a pass lasts</a> · <a href="life-in-the-uk-test-for-ilr/">The test for indefinite leave to remain (ILR)</a> · <a href="how-hard-is-the-life-in-the-uk-test/">How hard is the test?</a> · <a href="life-in-the-uk-test-key-dates-and-kings-and-queens/">Key dates and kings and queens</a> · <a href="is-the-life-in-the-uk-test-changing-2027/">Is the test changing in 2027?</a> · <a href="how-to-book-the-life-in-the-uk-test/">How to book, step by step</a> · <a href="life-in-the-uk-test-centres/">Test centres: how to find and choose one</a> · <a href="what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day</a> · <a href="what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail?</a></p>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in faq)
    page("", "Life in the UK Test Practice 2027: free tests with explanations | Life UK Coach",
         "Free Life in the UK test practice for 2027. Full 24-question practice tests with a plain-English explanation for every answer. No sign-up, no adverts.",
         body, head=head)

    # ----- Practice tests -----
    for t, qs in enumerate(tests, 1):
        path = f"life-in-the-uk-practice-test-{t}/"
        nxt = (f"../life-in-the-uk-practice-test-{t + 1}/", f"Practice test {t + 1}") if t < len(tests) else ("../pass-pack/", "More tests in the Pass Pack")
        data = {"id": f"free-{t}", "title": f"Practice test {t}", "pass": PASS_MARK, "minutes": 45, "qs": test_data(qs),
                "next": {"href": nxt[0], "label": nxt[1]}, "pack": {"href": "../pass-pack/", "on": ON_SALE, "price": PRICE, "adds": pack_adds()}}
        others = " · ".join(f'<a href="../life-in-the-uk-practice-test-{o}/">Test {o}</a>' for o in range(1, len(tests) + 1) if o != t)
        body = f"""<h1>Life in the UK practice test {t}</h1>
<p class="lead">24 questions, like the real test. You need 18 right answers to pass. Free, with an explanation for every answer.</p>
<div id="quiz" class="quiz"></div>
<noscript><p class="note">The test works best with JavaScript switched on. Without it, here are the same questions with the answers folded away.</p></noscript>
<div id="plain">
<h2>The 24 questions in this test</h2>
{plain_list(qs, "../")}
</div>
<p>Other free tests: {others}</p>
{pack_box("../", short=True)}
<div class="note"><b>Remember:</b> these are practice questions written by us, not the real test questions. You are only tested on the official handbook. <a href="{GOV}" rel="noopener">Book the test only on GOV.UK</a>.</div>"""
        script = f'<script>window.LUC_TEST={json.dumps(data, ensure_ascii=False).replace("</", "<\\/")};</script>\n<script src="../quiz.js?v={JS_V}"></script>'
        page(path, f"Life in the UK Practice Test {t} (2027): 24 free questions with answers | Life UK Coach",
             f"Free Life in the UK practice test {t} for 2027: 24 questions with answers and a plain-English explanation for each. Practice mode or timed exam mode.",
             body, script=script)

    # ----- Study pages -----
    body = "<h1>Life in the UK test study notes</h1>\n<p class=\"lead\">The key facts from each of the five chapters of the handbook, in plain English, with practice questions for each chapter.</p>\n<div class=\"cards\">" + "".join(
        f'<a class="card" href="{s}/"><b>Chapter {c}: {e(t)}</b><span>{len(NOTES[c])} key facts and {sum(1 for x in free if x["ch"] == c)} free questions</span></a>' for c, (s, t) in CHAPTERS.items()) + "</div>\n" + \
        "<p>These notes are a short summary to help you revise. They do not replace the official handbook, which is the only thing you are tested on.</p>\n" + pack_box("../")
    page("study/", "Life in the UK Test Study Notes by Chapter (2027) | Life UK Coach",
         "Plain-English study notes for all five chapters of the Life in the UK handbook, with free practice questions for each chapter.", body)
    for c, (s, t) in CHAPTERS.items():
        qs = [x for x in free if x["ch"] == c]
        data = {"id": f"chapter-{c}", "title": f"Chapter {c} questions", "pass": 0, "minutes": 0, "qs": test_data(qs),
                "next": {"href": "../../life-in-the-uk-practice-test-1/", "label": "Try a full practice test"},
                "pack": {"href": "../../pass-pack/", "on": ON_SALE, "price": PRICE, "adds": pack_adds()}}
        nav = " · ".join(f'<a href="../{s2}/">Chapter {c2}</a>' for c2, (s2, _) in CHAPTERS.items() if c2 != c)
        body = f"""<h1>Chapter {c}: {e(t)}</h1>
<p class="lead">Key facts to remember from chapter {c} of the Life in the UK handbook, and {len(qs)} free practice questions on it.</p>
<h2>Key facts</h2>
<ul class="facts">
""" + "\n".join(f"<li>{e(n)}</li>" for n in NOTES[c]) + f"""
</ul>
<h2>Practice questions on this chapter</h2>
<div id="quiz" class="quiz"></div>
<div id="plain">
{plain_list(qs, "../../")}
</div>
<p>Other chapters: {nav}</p>
{pack_box("../../", short=True)}
<div class="note">These notes are our own short summary. Read the full chapter in the official handbook before your test.</div>"""
        script = f'<script>window.LUC_TEST={json.dumps(data, ensure_ascii=False).replace("</", "<\\/")};</script>\n<script src="../../quiz.js?v={JS_V}"></script>'
        page(f"study/{s}/", f"Life in the UK Test Chapter {c}: {t} - key facts and questions | Life UK Coach",
             f"Chapter {c} of the Life in the UK handbook ({t}): the key facts in plain English and {len(qs)} free practice questions with answers.", body, script=script)

    # ----- One page for each free question -----
    for i, x in enumerate(free):
        ans = " and ".join(x["o"][j] for j in x["a"])
        cs, ct = CHAPTERS[x["ch"]]
        same = [y for y in free if y["ch"] == x["ch"] and y is not x]
        more = [same[(i * 7 + k * 3) % len(same)] for k in range(4)] if len(same) >= 4 else same
        more = list({y["slug"]: y for y in more}.values())
        ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": x["q"], "acceptedAnswer": {"@type": "Answer", "text": ans + ". " + x["why"]}}]}
        head = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
        body = f"""<p class="crumb"><a href="../../study/{cs}/">Chapter {x["ch"]}: {e(ct)}</a></p>
<h1>{e(x["q"])}</h1>
<p>This is a practice question for the Life in the UK test. The choices are:</p>
<ul class="po big">{"".join(f"<li>{e(o)}</li>" for o in x["o"])}</ul>
<details class="answer" open><summary>The answer</summary>
<p class="ans"><b>{e(ans)}</b></p>
<p>{e(x["why"])}</p>
</details>
<p><a class="btn" href="../../life-in-the-uk-practice-test-{in_test.get(x["q"], 1)}/">Try a full practice test, free</a></p>
<h2>More questions from this chapter</h2>
<ul>{"".join(f'<li><a href="../{y["slug"]}/">{e(y["q"])}</a></li>' for y in more)}</ul>
{pack_box("../../", short=True)}
<div class="note">This is our own practice question, not a real test question. You are only tested on the official handbook.</div>"""
        page(f"question/{x['slug']}/", f"{x['q']} | Life in the UK test question",
             f"Life in the UK test practice question: {x['q']} Answer: {ans}. {x['why']}"[:300], body, head=head)

    # ----- How the test works -----
    body = f"""<h1>How the Life in the UK test works</h1>
<p class="lead">What the test is, what it costs, how to book it and what happens on the day. Every fact on this page was read on GOV.UK on {CHECKED}.</p>
<h2>The test in short</h2>
<ul>
<li>You have <b>45 minutes to answer 24 questions</b> about British traditions and customs.</li>
<li>You must <b>score 75% or more</b> to pass. With 24 questions, that is 18 right answers.</li>
<li>It <b>costs £50</b>.</li>
<li>You must <b>book online at least 3 days in advance</b>.</li>
<li>There are <b>over 30 test centres</b> in the UK. You choose one when you book.</li>
</ul>
<h2>Book only on GOV.UK</h2>
<p>GOV.UK says its page is "the only official government service for booking the Life in the UK Test". Do not pay any other website to book it for you. <a href="{GOV}" rel="noopener">Book the Life in the UK test on GOV.UK</a>.</p>
<p>To book you need an email address, a debit or credit card and an accepted form of ID. The name on your booking must match the name on your ID exactly. GOV.UK lists which ID is accepted, and it changes from time to time, so read the list there before you book. <a href="../how-to-book-the-life-in-the-uk-test/">How to book, step by step, with the ID list</a>.</p>
<h2>What you are tested on</h2>
<p>GOV.UK says: "You'll only be tested on information from the official Guide for New Residents." It is sold as a book, an eBook and in audio by <a href="{SHOP}" rel="noopener">the official Life in the UK Test shop</a>. Practice tests, including ours, are a way to check what you remember. They are not a replacement for reading it. <a href="../life-in-the-uk-test-book/">Which book it is, the edition and the price</a>.</p>
<h2>On the day</h2>
<ul>
<li>Bring the <b>same ID you used to book</b>. It must be the original, not a copy or a screenshot.</li>
<li>Your photo is taken on the day to confirm your ID.</li>
<li>You cannot bring children or other family members into the centre.</li>
<li>If you bring the wrong ID or refuse to have your photo taken, you cannot take the test and you do not get a refund.</li>
</ul>
<p><a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day, with a checklist</a>.</p>
<h2>The pass mark</h2>
<p>You must score 75% or more, which is 18 of the 24 questions. <a href="../life-in-the-uk-test-pass-mark/">The pass mark, with a score table</a>.</p>
<h2>If you pass</h2>
<p>You get a "unique reference number". You need it for your citizenship or settlement application, and the Home Office uses it to check that you passed.</p>
<h2>If you fail</h2>
<p>You can book again as many times as you need. You pay £50 each time, which is a good reason to practise first. <a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">More on what happens if you fail</a>.</p>
<h2>Cancelling</h2>
<p>You get a refund if you cancel at least 3 days (72 hours) before the test. You do not get one if you cancel or rearrange within 3 days.</p>
<h2>Who does not need to take it</h2>
<p>GOV.UK says you do not need to take the test if you are under 18, are 65 or over, have passed it before, or have a long-term physical or mental condition (with an exemption form or a doctor's letter).</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free practice test</a></p>
{pack_box("../", short=True)}
<h2 id="sources">Official page this guide is based on</h2>
<ul><li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (read on {CHECKED})</li></ul>"""
    page("how-the-life-in-the-uk-test-works/", "How the Life in the UK Test Works: cost, booking, pass mark and the day (2027) | Life UK Coach",
         "The Life in the UK test explained: 24 questions in 45 minutes, 75% to pass, £50, booked on GOV.UK at least 3 days ahead. What to bring and what happens if you fail.", body)

    # ----- Is the test changing -----
    body = f"""<h1>Is the Life in the UK test changing in 2027?</h1>
<p class="lead">Short answer: on {CHECKED}, GOV.UK still described the same test. 24 questions, 45 minutes, 75% to pass, £50, based on the official Guide for New Residents.</p>
<h2>What GOV.UK said on {CHECKED}</h2>
<ul>
<li>"You'll have 45 minutes to answer 24 questions about British traditions and customs."</li>
<li>"You must score 75% or more to pass the test."</li>
<li>"You must book your test online at least 3 days in advance. It costs £50."</li>
<li>"You'll only be tested on information from the official Guide for New Residents."</li>
</ul>
<h2>What about the changes in the news?</h2>
<p>The government has said it wants to refresh the test. We could not find a new handbook, a new format or a start date on GOV.UK on {CHECKED}. Until GOV.UK gives one, the test you book is the test described above.</p>
<h2>What to do</h2>
<ul>
<li><b>Look at GOV.UK just before you book</b>, in case anything has changed since this page was written.</li>
<li><b>Study the current official handbook.</b> That is what the test is on today.</li>
<li><b>Do not put off the test</b> hoping it will get easier. Nobody has said that it will.</li>
</ul>
<p>We read GOV.UK again regularly and change this page when the official page changes.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free practice test</a></p>
<h2 id="sources">Official page this guide is based on</h2>
<ul><li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (read on {CHECKED})</li></ul>"""
    page("is-the-life-in-the-uk-test-changing-2027/", "Life in the UK Test 2026 and 2027: is it changing? What GOV.UK says | Life UK Coach",
         f"Is the Life in the UK test changing in 2027? On {CHECKED} GOV.UK still described 24 questions, 45 minutes, 75% to pass and £50. What to do before you book.", body)

    # ----- What happens if you fail (added 2 Dec 2026, from GOV.UK's guide read that day) -----
    body = f"""<h1>What happens if you fail the Life in the UK test?</h1>
<p class="lead">Short answer: you can book the test again, as many times as you need, and you pay £50 each time. Every fact on this page was read on GOV.UK on {CHECKED}.</p>
<h2>What GOV.UK says</h2>
<ul>
<li>"You can rebook the test as many times as you need. You'll have to pay each time."</li>
<li>"You must score 75% or more to pass the test." With 24 questions, that is 18 right answers, so 17 or fewer is a fail.</li>
<li>"You must book your test online at least 3 days in advance. It costs £50."</li>
</ul>
<h2>How soon can you take it again?</h2>
<p>GOV.UK does not give a waiting time after a failed test. It does say every test must be booked at least 3 days in advance, so the next test cannot be sooner than that. The booking service shows you the dates each test centre has free.</p>
<h2>What a second try costs</h2>
<p>Each booking is the full £50. Two tries cost £100 and three cost £150. There is no cheaper price for a resit, and you do not get the fee back because you failed.</p>
<h2>You need a pass before you apply</h2>
<p>GOV.UK says that when you pass you get a "unique reference number", and that you need this number to complete your citizenship or settlement application. A failed test gives you no number, so leave yourself time for a second try before the date you want to apply.</p>
<p>GOV.UK's page about the test does not say what a fail means for a visa that is about to run out. If yours is, read the guidance for your own application on GOV.UK or speak to a regulated immigration adviser. We cannot advise on that.</p>
<h2>What to do before you book again</h2>
<p>These are our own suggestions, not GOV.UK's.</p>
<ul>
<li><b>Find your weak chapter.</b> In a practice test, look at which chapter your wrong answers come from, and read that chapter again. <a href="../study/">Our study notes</a> are split by chapter.</li>
<li><b>Read the official handbook again.</b> GOV.UK says: "You'll only be tested on information from the official Guide for New Residents."</li>
<li><b>Practise against the clock.</b> The real test is 24 questions in 45 minutes. Our free tests have an exam mode with the same timer.</li>
<li><b>Book when you are passing practice tests comfortably</b>, not when you are just reaching 18 out of 24.</li>
</ul>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free practice test</a></p>
{pack_box("../")}
<h2>If you could not take the test at all</h2>
<p>That is different from failing. GOV.UK says you will not be able to take the test, and will not get a refund, if you do not bring the correct ID or refuse to have your photo taken. It also says you cannot ask for a refund if you were ill or late. You can ask for one if the test centre cancels the test.</p>
<p>If you know you cannot go, GOV.UK says you get a refund if you cancel at least 3 days (72 hours) before the test, and none if you cancel or rearrange within 3 days.</p>
<h2>Questions people ask</h2>
<h3>Is there a limit on how many times I can take the test?</h3>
<p>GOV.UK says you can rebook "as many times as you need".</p>
<h3>Do I have to pay again?</h3>
<p>Yes. GOV.UK says: "You'll have to pay each time." The test costs £50.</p>
<h3>Will the questions be the same next time?</h3>
<p>GOV.UK does not say. Do not rely on it: learn the handbook, not a list of questions.</p>
<p>See also <a href="../how-the-life-in-the-uk-test-works/">how the test works, step by step</a>.</p>
<h2 id="sources">Official page this guide is based on</h2>
<ul><li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (all three parts of the guide, read on {CHECKED})</li></ul>"""
    page("what-happens-if-you-fail-the-life-in-the-uk-test/", "What Happens If You Fail the Life in the UK Test? Retakes, cost and waiting time | Life UK Coach",
         "Failed the Life in the UK test? GOV.UK says you can rebook as many times as you need and pay £50 each time. How soon you can retake it and how to pass next time.", body)

    # ----- How hard is the test (added 3 Dec 2026; GOV.UK's guide read again that day) -----
    HARD_DAY = "3 December 2026"
    hard_faq = [
        ("How many questions can I get wrong and still pass?", "Six. GOV.UK says you must score 75% or more, and there are 24 questions, so you need 18 right answers."),
        ("What is the pass rate for the Life in the UK test?", f"GOV.UK's guide to the test gives no pass rate (read on {HARD_DAY}), so we do not quote one. Figures on other websites are often old or have no source."),
        ("Is the Life in the UK test multiple choice?", "The practice tests on this site are multiple choice, and that is how the test is widely described. GOV.UK's guide says only that you have 45 minutes to answer 24 questions based on the handbook."),
        ("How long should I study for?", "GOV.UK does not give a time. Our own suggestion: book when you score 21 or more out of 24 on several practice tests in a row, not when you are just reaching 18."),
        ("What if I fail?", "GOV.UK says you can rebook the test as many times as you need, and you pay each time. The test costs £50."),
    ]
    hard_ld = {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in hard_faq]}
    hard_head = '<script type="application/ld+json">' + json.dumps(hard_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    hard_links = " · ".join(f'<a href="../life-in-the-uk-practice-test-{t}/">Test {t}</a>' for t in range(1, len(tests) + 1))
    body = f"""<h1>How hard is the Life in the UK test?</h1>
<p class="lead">Short answer: you can get 6 of the 24 questions wrong and still pass, and you have almost two minutes for each question. What makes it hard is the number of dates, names and small facts in the handbook. The facts from GOV.UK on this page were read on {HARD_DAY}.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Find out for yourself: try a free practice test</a></p>
<h2>What GOV.UK says about the test</h2>
<ul>
<li>"You have 45 minutes to answer 24 questions based on the Life in the UK handbook."</li>
<li>"You must score 75% or more to pass the test."</li>
<li>"You'll only be tested on information from the official Guide for New Residents. You should study it to prepare for the test."</li>
<li>"You can rebook the test as many times as you need. You'll have to pay each time." The test costs £50.</li>
</ul>
<h2>What those numbers mean</h2>
<ul>
<li><b>18 right answers is a pass.</b> 75% of 24 is 18, so you can get 6 wrong.</li>
<li><b>Time is rarely the problem, in our view.</b> 45 minutes for 24 questions is a little under two minutes each. You either know a fact or you do not.</li>
<li><b>A fail costs money, not your chance.</b> You can book again, but it is another £50 each time, and you must book at least 3 days ahead.</li>
</ul>
<h2>Is there a pass rate?</h2>
<p>GOV.UK's guide to the test gives no pass rate and does not say how hard the test is. We do not quote one, because the figures passed around on other websites are often old or come with no source. A better guide to your own chances is your score on a full practice test.</p>
<h2>What people find hard</h2>
<p>This part is our own view, from writing {n_free} practice questions on the handbook's five chapters. It is not from GOV.UK.</p>
<ul>
<li><b>Dates and years.</b> Battles, kings and queens, Acts of Parliament and when groups of people got the vote. <a href="../study/{CHAPTERS[3][0]}/">The history chapter</a> is the longest: in our tests, {PER_TEST[3]} of the 24 questions come from it.</li>
<li><b>Names.</b> Writers, scientists, inventors, sportspeople, composers and artists, and what each is known for.</li>
<li><b>Things that differ across the four nations.</b> Patron saints and their days, the parliaments and assemblies, and the names of the courts.</li>
<li><b>Small numbers.</b> Ages, how many members a body has, how often something happens.</li>
<li><b>Questions with two right answers.</b> Some practice questions ask you to choose two. Read the question twice.</li>
<li><b>Guessing from everyday life.</b> Living in the UK for years is not enough by itself, because the test is about the handbook, not about daily life.</li>
</ul>
<h2>How to make it easier</h2>
<p>These are our own suggestions.</p>
<ul>
<li><b>Take one test cold.</b> It shows which chapters you already know. Free tests: {hard_links}.</li>
<li><b>Read the handbook chapter by chapter</b>, and test yourself after each one. Our <a href="../study/">study notes</a> list the key facts for each chapter.</li>
<li><b>Learn dates in groups</b>, not one at a time: the Romans, 1066, the Tudors, the Civil War, the two World Wars. <a href="../life-in-the-uk-test-key-dates-and-kings-and-queens/">Key dates and kings and queens on one page</a>.</li>
<li><b>Use exam mode.</b> 24 questions against a 45 minute clock, with no answers shown until the end.</li>
<li><b>Aim higher than the pass mark.</b> Book when you score 21 or more several times in a row, so a few unlucky questions on the day do not cost you £50.</li>
</ul>
{pack_box("../")}
<h2>If you need help at the test</h2>
<p>GOV.UK says: "You can make special requests when you book your test, for example if you have a disability and need extra equipment or help accessing the centre." <a href="../how-to-book-the-life-in-the-uk-test/">How to book, step by step</a>.</p>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in hard_faq) + f"""
<p><a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail</a> · <a href="../how-the-life-in-the-uk-test-works/">How the test works</a> · <a href="../life-in-the-uk-test-questions-and-answers/">Questions and answers</a></p>
<h2 id="sources">Official page this guide is based on</h2>
<ul><li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the booking part and the part on what happens at the test, read on {HARD_DAY})</li></ul>"""
    page("how-hard-is-the-life-in-the-uk-test/", "How Hard Is the Life in the UK Test? Pass mark, time and what people find hard | Life UK Coach",
         "You need 18 of 24 right in 45 minutes, so you can get 6 wrong. What GOV.UK says, what people find hard, and free practice tests to check if you are ready.", body, head=hard_head)

    # ----- Key dates and kings and queens (added 3 Dec 2026; each date checked that day against a well-known reference) -----
    DATES_DAY = "3 December 2026"
    key_dates = [
        ("55 BC", "Julius Caesar first invades Britain. He does not stay."),
        ("AD 43", "The Romans invade under Emperor Claudius and stay for about 400 years."),
        ("AD 410", "The Roman army leaves Britain."),
        ("1066", "William, Duke of Normandy, defeats King Harold at the Battle of Hastings."),
        ("1215", "King John agrees to the Magna Carta."),
        ("1284", "The Statute of Rhuddlan joins Wales to the Crown of England."),
        ("1314", "Robert the Bruce defeats the English at the Battle of Bannockburn."),
        ("1348", "The Black Death reaches England."),
        ("1415", "Henry V wins the Battle of Agincourt."),
        ("1455 to 1485", "The Wars of the Roses, ended by the Battle of Bosworth Field in 1485."),
        ("1588", "The Spanish Armada is defeated."),
        ("1605", "The Gunpowder Plot, remembered on 5 November."),
        ("1642", "The English Civil War begins."),
        ("1649", "King Charles I is executed."),
        ("1660", "Charles II returns as king (the Restoration)."),
        ("1665 and 1666", "A great outbreak of plague in London, then the Great Fire of London."),
        ("1688 and 1689", "The Glorious Revolution, then the Bill of Rights."),
        ("1707", "The Act of Union creates the Kingdom of Great Britain."),
        ("1721", "Sir Robert Walpole becomes the first Prime Minister."),
        ("1746", "The Battle of Culloden ends Bonnie Prince Charlie's attempt to take the throne."),
        ("1776", "The American colonies declare independence."),
        ("1801", "Ireland is united with Great Britain: the United Kingdom of Great Britain and Ireland."),
        ("1805", "Admiral Nelson wins the Battle of Trafalgar."),
        ("1807 and 1833", "The slave trade is made illegal in 1807. The Act to abolish slavery across the Empire follows in 1833."),
        ("1815", "The Duke of Wellington defeats Napoleon at the Battle of Waterloo."),
        ("1832", "The Reform Act gives many more people the vote."),
        ("1851", "The Great Exhibition opens in London."),
        ("1853 to 1856", "The Crimean War."),
        ("1899 to 1902", "The Boer War in South Africa."),
        ("1914 to 1918", "The First World War. The fighting ends at 11.00 am on 11 November 1918."),
        ("1918 and 1928", "Women over 30 get the vote in 1918. Women get the vote at 21, the same as men, in 1928."),
        ("1939 to 1945", "The Second World War."),
        ("1947", "India and Pakistan become independent."),
        ("1948", "The National Health Service (NHS) begins."),
        ("1973", "The UK joins the European Economic Community (EEC)."),
        ("1979", "Margaret Thatcher becomes the first woman Prime Minister."),
        ("1982", "The Falklands War."),
        ("1998", "The Good Friday Agreement (the Belfast Agreement) is signed."),
        ("1999", "The Scottish Parliament and the Welsh Assembly are elected for the first time."),
        ("1908, 1948 and 2012", "The Olympic Games are held in London."),
    ]
    monarchs = [
        ("Alfred the Great", "King of Wessex from 871, died 899", "Defeated the Vikings."),
        ("Cnut (also spelled Canute)", "1016 to 1035", "A Danish king of England."),
        ("Harold", "1066", "Killed at the Battle of Hastings."),
        ("William I, the Conqueror", "1066 to 1087", "The first Norman king. The Domesday Book was made for him."),
        ("John", "1199 to 1216", "Agreed to the Magna Carta in 1215."),
        ("Edward I", "1272 to 1307", "The Statute of Rhuddlan, 1284, was in his reign."),
        ("Henry V", "1413 to 1422", "Won at Agincourt in 1415."),
        ("Richard III", "1483 to 1485", "Killed at Bosworth Field. The last king of the House of York."),
        ("Henry VII", "1485 to 1509", "The first Tudor king."),
        ("Henry VIII", "1509 to 1547", "Six wives. Set up the Church of England."),
        ("Edward VI", "1547 to 1553", "Henry VIII's son. Became king as a boy."),
        ("Mary I", "1553 to 1558", "Henry VIII's elder daughter."),
        ("Elizabeth I", "1558 to 1603", "Her navy defeated the Spanish Armada in 1588."),
        ("James I (James VI of Scotland)", "1603 to 1625", "The first king of both England and Scotland."),
        ("Charles I", "1625 to 1649", "Fought the Civil War against Parliament and was executed."),
        ("No king: Oliver Cromwell, Lord Protector", "1653 to 1658", "England was a republic from 1649 until 1660."),
        ("Charles II", "1660 to 1685", "The Restoration. The plague and the Great Fire were in his reign."),
        ("James II", "1685 to 1688", "Lost the throne in the Glorious Revolution."),
        ("William III and Mary II", "1689 to 1702 (Mary died in 1694)", "William of Orange and his wife ruled together."),
        ("Anne", "1702 to 1714", "The Act of Union of 1707 was in her reign."),
        ("George I", "1714 to 1727", "A German from Hanover. The first Prime Minister, Walpole, served under him."),
        ("Victoria", "1837 to 1901", "Became queen at 18 and reigned for almost 64 years."),
        ("Elizabeth II", "1952 to 2022", "The longest reign of any British monarch."),
        ("Charles III", "2022 to now", "Crowned on 6 May 2023."),
    ]
    dates_faq = [
        ("Do I need to learn every date for the Life in the UK test?", "GOV.UK says you are only tested on information from the official handbook, and it does not say which dates come up. Our own suggestion is to learn the big ones first, in groups, and then check yourself with practice tests."),
        ("Is this the official list of dates?", "No. There is no official list. This is our own choice of dates and reigns that are worth knowing, and we are not part of the Home Office or GOV.UK."),
        ("How many history questions are in the test?", f"GOV.UK does not say. In our practice tests {PER_TEST[3]} of the 24 questions come from the history chapter, because it is the longest chapter of the handbook."),
        ("Who is the monarch now?", "King Charles III. He became king in 2022 and was crowned on 6 May 2023."),
    ]
    dates_ld = {"@context": "https://schema.org", "@type": "FAQPage",
                "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in dates_faq]}
    dates_head = '<script type="application/ld+json">' + json.dumps(dates_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    dates_links = " · ".join(f'<a href="../life-in-the-uk-practice-test-{t}/">Test {t}</a>' for t in range(1, len(tests) + 1))
    body = f"""<h1>Life in the UK test: key dates and kings and queens to learn</h1>
<p class="lead">{len(key_dates)} dates and {len(monarchs)} reigns on one page, in order, to learn before your test. This is our own choice, not an official list: there is no official list. The dates are long-settled history, and most were checked again against a well-known reference on {DATES_DAY}.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Test yourself: free practice test</a></p>
<p class="note"><b>Read the handbook too.</b> GOV.UK says: "You'll only be tested on information from the official Guide for New Residents. You should study it to prepare for the test." This page helps you revise. It does not replace the book.</p>
<h2>Key dates, in order</h2>
<table>
<tr><th>When</th><th>What happened</th></tr>
""" + "\n".join(f"<tr><td>{e(d)}</td><td>{e(w)}</td></tr>" for d, w in key_dates) + f"""
</table>
<h2>Kings and queens to know</h2>
<p>These are not all the kings and queens, only the ones we think are most worth knowing. The years are the years each one reigned.</p>
<table>
<tr><th>King or queen</th><th>Reigned</th><th>Remember them for</th></tr>
""" + "\n".join(f"<tr><td>{e(n)}</td><td>{e(y)}</td><td>{e(w)}</td></tr>" for n, y, w in monarchs) + f"""
</table>
<h2>How to learn them</h2>
<p>These are our own suggestions.</p>
<ul>
<li><b>Learn in groups, not one at a time.</b> The Romans (55 BC, AD 43, AD 410). The Middle Ages (1066, 1215, 1348). The Tudors (1485 to 1603). The Stuarts and the Civil War (1603 to 1714). The two World Wars.</li>
<li><b>Tie each date to a person.</b> 1066 and William. 1215 and John. 1588 and Elizabeth I. 1649 and Charles I.</li>
<li><b>Watch for pairs that are easy to mix up.</b> 1665 is the plague and 1666 is the fire. 1805 is Trafalgar and 1815 is Waterloo. 1918 is votes for women over 30 and 1928 is votes at 21.</li>
<li><b>Then test yourself.</b> Free tests: {dates_links}. In our tests, {PER_TEST[3]} of the 24 questions come from the history chapter.</li>
</ul>
<p><a href="../study/{CHAPTERS[3][0]}/">Study notes for the history chapter</a> · <a href="../life-in-the-uk-test-questions-and-answers/">Questions and answers from every chapter</a></p>
{pack_box("../")}
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in dates_faq) + f"""
<p><a href="../how-hard-is-the-life-in-the-uk-test/">How hard is the test?</a> · <a href="../how-the-life-in-the-uk-test-works/">How the test works</a> · <a href="../how-to-book-the-life-in-the-uk-test/">How to book</a></p>
<h2 id="sources">Where the facts on this page come from</h2>
<ul><li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the line on what you are tested on, read on {DATES_DAY})</li>
<li>The dates and reigns are long-settled history. Most were checked on {DATES_DAY} against a well-known reference work, and the rest when our question pages were written. We have not copied a list from the handbook or from another website.</li></ul>"""
    page("life-in-the-uk-test-key-dates-and-kings-and-queens/", "Life in the UK Test: Key Dates and Kings and Queens to Learn | Life UK Coach",
         "The key dates and the kings and queens to learn for the Life in the UK test, in order on one page, from 55 BC to today. Then check yourself with a free practice test.", body, head=dates_head)

    # ----- How to book, step by step (added 2 Dec 2026, from GOV.UK's booking page only) -----
    body = f"""<h1>How to book the Life in the UK test, step by step</h1>
<p class="lead">You book online, on GOV.UK only, at least 3 days ahead, and it costs £50. Here is what to have ready and which ID is accepted. Every fact on this page was read on GOV.UK on {CHECKED}.</p>
<p class="note"><b>We do not take bookings.</b> GOV.UK says its page is "the only official government service for booking the Life in the UK Test". Do not pay any other website to book for you. <a href="{GOV}" rel="noopener">Book the test on GOV.UK</a>.</p>
<h2>Step 1: check that you need the test</h2>
<p>GOV.UK says to check the guidance and the form for your own citizenship or settlement application. It says you do not need to take the test if you:</p>
<ul>
<li>are under 18</li>
<li>are 65 or over</li>
<li>have passed it before, for example as part of a settlement application</li>
<li>have a long-term physical or mental condition. You must give either an exemption form or a letter from a doctor.</li>
</ul>
<p><a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test and who does not, in more detail</a>.</p>
<h2>Step 2: get three things ready</h2>
<p>GOV.UK says you need all of these to book:</p>
<ul>
<li>an email address</li>
<li>a debit or credit card</li>
<li>an accepted form of ID</li>
</ul>
<h2>Step 3: choose your ID</h2>
<p><b>If you have an eVisa</b> (a digital record of your identity and immigration status), GOV.UK says you should use a <b>share code</b> to book. You get the share code by signing in to your UK Visas and Immigration (UKVI) account.</p>
<p><b>If you do not have an eVisa, or cannot get into it</b>, GOV.UK lists these:</p>
<ul>
<li>a valid passport</li>
<li>a valid ID card from the EU, Switzerland, Iceland, Liechtenstein or Norway</li>
<li>a valid travel document with a photo. An emergency travel document is not accepted.</li>
<li>a biometric residence permit (BRP) or biometric residence card (BRC). GOV.UK says: "your test must be no later than 24 months after the expiry date printed on the card or before 31 December 2026, whichever comes first".</li>
</ul>
<p>GOV.UK also says: "You must use ID with a photo that looks like you." If you have none of these documents, it says to contact UKVI for help.</p>
<p class="note"><b>Booking with a BRP or BRC?</b> Look at the date in the line above. On {CHECKED} GOV.UK's list still said a test booked with one of these cards must be "before 31 December 2026". Read the list on GOV.UK on the day you book, because it changes.</p>
<h2>Step 4: type your name exactly as it is on your ID</h2>
<p>GOV.UK says: "The name you give on your test booking must be an exact match with the name on the ID you use to book the test." Copy it letter for letter, with every middle name, in the same order.</p>
<h2>Step 5: pick a test centre and a day</h2>
<p>GOV.UK says there are over 30 test centres in the UK and you choose where to take the test when you book. You must book at least 3 days in advance, so the soonest test is 3 days away. The booking service shows the days each centre has free. <a href="../life-in-the-uk-test-centres/">How to find a test centre and choose well</a>.</p>
<h2>Step 6: pay £50</h2>
<p>The test costs £50, paid by card when you book. You pay the full £50 again for every new booking, so it is worth being ready before you pay.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">See if you are ready: free practice test</a></p>
<h2>When should you book?</h2>
<p>This part is our own suggestion, not GOV.UK's. Book when you are passing full practice tests comfortably, not when you are only just reaching 18 out of 24. The pass mark is 75%, which is 18 right answers out of 24. Our free tests have an exam mode with the same 45 minute timer.</p>
{pack_box("../")}
<h2>If you need extra help at the centre</h2>
<p>GOV.UK says you can make special requests when you book, for example if you have a disability and need extra equipment or help getting into the centre.</p>
<p>It also says to email the Home Office before you book if you have changed gender and do not want test centre staff to see your previous gender, or do not want it shown on your test result. The address is on <a href="{GOV}" rel="noopener">GOV.UK's booking page</a>.</p>
<h2>If something goes wrong with your booking</h2>
<p>We cannot see or change bookings. GOV.UK gives a Life in the UK Test Helpline for help with a booking: telephone 0800 015 4245, Monday to Friday, 8am to 8pm.</p>
<h2>Changing or cancelling</h2>
<p>GOV.UK says you get a refund if you cancel at least 3 days (72 hours) before the test, and none if you cancel or rearrange within 3 days.</p>
<h2>Questions people ask</h2>
<h3>Can I book the Life in the UK test by phone or in person?</h3>
<p>GOV.UK says: "You must book your test online".</p>
<h3>Can I book for tomorrow?</h3>
<p>No. GOV.UK says you must book at least 3 days in advance.</p>
<h3>Can someone else book for me?</h3>
<p>GOV.UK's page does not say. Whoever types the booking, the name must match your ID exactly, and you must bring that same ID on the day.</p>
<h3>Which ID do I bring on the day?</h3>
<p>The same ID you used to book, and the original. <a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day</a>.</p>
<h3>What if I fail?</h3>
<p>You can book again, and you pay again. <a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail</a>.</p>
<p>Wondering if it can be done from home? <a href="../life-in-the-uk-test-online/">Can you take the test online?</a></p>
<h2 id="sources">Official page this guide is based on</h2>
<ul><li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the booking part of the guide, read on {CHECKED})</li></ul>"""
    page("how-to-book-the-life-in-the-uk-test/", "How to Book the Life in the UK Test: step by step, ID and cost | Life UK Coach",
         "Book the Life in the UK test on GOV.UK only: £50, at least 3 days ahead. What to have ready, which ID is accepted, the eVisa share code and the name rule.", body)

    # ----- What to bring on the day -----
    body = f"""<h1>What to bring to the Life in the UK test</h1>
<p class="lead">One thing matters more than anything else: the same ID you used to book, and it must be the original. Every fact on this page was read on GOV.UK on {CHECKED}.</p>
<h2>The short answer</h2>
<ul>
<li><b>Bring the same ID that you used to book the test.</b></li>
<li>It must be <b>your original ID, not a copy or a screenshot</b>.</li>
<li>Your <b>photo is taken on the day</b> to confirm your ID.</li>
<li>You <b>cannot bring children or other family members</b> with you to the centre.</li>
</ul>
<h2>The ID rule, in GOV.UK's words</h2>
<p>GOV.UK says: "You must bring the same ID that you used to book the test. This must be your original ID, not a copy or screenshot."</p>
<p>So if you booked with your passport, bring that passport. A different document, even a valid one, is not "the same ID". A photo of your passport on your phone is not accepted either.</p>
<p class="note"><b>If you get this wrong, you lose the £50.</b> GOV.UK says: "You will not be able to take the test and you will not get a refund if you do not bring the correct ID or if you refuse to have your photo taken."</p>
<h2>If you booked with an eVisa share code</h2>
<p>GOV.UK says people with an eVisa should use a share code to book. Its page does not say what to bring to the centre in that case. Do not guess: read your booking confirmation, and if it is not clear, ask the Life in the UK Test Helpline before the day (telephone 0800 015 4245, Monday to Friday, 8am to 8pm).</p>
<h2>Your photo is taken</h2>
<p>GOV.UK says your photo will be taken on the day to confirm your ID. If you refuse, you cannot take the test and you do not get your money back. GOV.UK also says you must use ID with a photo that looks like you.</p>
<h2>Come on your own</h2>
<p>GOV.UK says: "You cannot bring children or other family members with you to the centre." If you have children, arrange for someone to look after them before the day.</p>
<h2>Do not be late</h2>
<p>GOV.UK lists the cases where you cannot ask for a refund. Being late is one of them. So are being ill, bringing the wrong ID, not bringing the right documents and refusing to have your photo taken. GOV.UK's page does not say how early to arrive: your booking confirmation gives your time.</p>
<h2>A checklist for the night before</h2>
<p>This list is our own, made from the rules above. It is not GOV.UK's.</p>
<ol>
<li>Put the ID you booked with by the door. The original, not a copy.</li>
<li>Check the name on your booking against the name on that ID, letter for letter. If they differ, ring the helpline before the day.</li>
<li>Check that the ID has not run out since you booked.</li>
<li>Read your booking confirmation again for the centre's address and your time.</li>
<li>Plan the journey so you arrive with time to spare.</li>
<li>Arrange childcare if you need it. Nobody can come in with you.</li>
<li>Do one last practice test, then stop and sleep.</li>
</ol>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Do a free practice test now</a></p>
{pack_box("../")}
<h2>If you cannot go on the day</h2>
<p>GOV.UK says you get a refund if you cancel at least 3 days (72 hours) before the test. You do not get one if you cancel or rearrange within 3 days. You cancel by signing in to your Life in the UK account, choosing "Confirmed tests" and then "Cancel tests".</p>
<h2>If you need extra help at the centre</h2>
<p>GOV.UK says you can make special requests when you book, for example if you have a disability and need extra equipment or help getting into the centre. Ask when you book, not on the day.</p>
<h2>What happens in the test room</h2>
<p>You have 45 minutes to answer 24 questions. You must score 75% or more to pass, which is 18 right answers out of 24. If you pass you get a "unique reference number", which you need for your citizenship or settlement application. <a href="../how-the-life-in-the-uk-test-works/">How the test works</a>.</p>
<h2>Questions people ask</h2>
<h3>Can I show a photo of my ID on my phone?</h3>
<p>No. GOV.UK says it must be "your original ID, not a copy or screenshot".</p>
<h3>Can I bring a different ID from the one I booked with?</h3>
<p>No. GOV.UK says you must bring "the same ID that you used to book the test".</p>
<h3>Can my husband, wife or child wait with me?</h3>
<p>GOV.UK says you cannot bring children or other family members with you to the centre.</p>
<h3>Do I need to bring proof of my address?</h3>
<p>GOV.UK's page lists only the ID you booked with under "What to bring to your test". Read your booking confirmation in case it asks for anything else.</p>
<h3>Can I bring my phone, notes or the handbook into the test?</h3>
<p>GOV.UK's page does not say. The test centre staff will tell you what to do with your things on the day.</p>
<h3>Will I get my money back if I am ill on the day?</h3>
<p>No. GOV.UK lists being ill among the cases where you cannot ask for a refund. If you know 3 days ahead that you cannot go, cancel and you are refunded.</p>
<h3>What if the test centre cancels?</h3>
<p>GOV.UK says you can ask for a refund if the test centre cancels the test, and that you must ask within 3 months of the test date.</p>
<h3>What if I fail?</h3>
<p>You can book again, and you pay again. <a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail</a>.</p>
<h2 id="sources">Official page this guide is based on</h2>
<ul><li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (all three parts of the guide, read on {CHECKED})</li></ul>"""
    page("what-to-bring-to-the-life-in-the-uk-test/", "What to Bring to the Life in the UK Test: ID and rules on the day | Life UK Coach",
         "Bring the same ID you booked with, the original, not a copy or screenshot. Your photo is taken, no family in the centre, and no refund for the wrong ID.", body)

    # ----- Questions and answers (a sample from every chapter, answers shown) -----
    qa_mix = {1: 2, 2: 2, 3: 12, 4: 7, 5: 7}
    qa_parts, qa_n = [], 0
    for c, n in qa_mix.items():
        pool = [x for x in free if x["ch"] == c and x["q"] in in_test]
        step = max(1, len(pool) // n)
        picked = pool[::step][:n]
        rows = []
        for x in picked:
            qa_n += 1
            opts = "".join(f"<li>{e(o)}</li>" for o in x["o"])
            ans = " and ".join(e(x["o"][i]) for i in x["a"])
            rows.append(f'<li><p class="pq">{e(x["q"])}</p><ul class="po">{opts}</ul><p><b>Answer: {ans}.</b> {e(x["why"])} '
                        f'<a href="../question/{x["slug"]}/">More on this question</a> · from <a href="../life-in-the-uk-practice-test-{in_test[x["q"]]}/">practice test {in_test[x["q"]]}</a></p></li>')
        s_, t_ = CHAPTERS[c]
        qa_parts.append(f'<h2 id="chapter-{c}">Chapter {c}: {e(t_)}</h2>\n<p>Each of our practice tests takes {PER_TEST[c]} of its 24 questions from this chapter. <a href="../study/{s_}/">Key facts for this chapter</a>.</p>\n<ol class="plain">\n' + "\n".join(rows) + "\n</ol>")
    test_links = " · ".join(f'<a href="../life-in-the-uk-practice-test-{t}/">Test {t}</a>' for t in range(1, len(tests) + 1))
    qa_faq = [
        ("Are these the real Life in the UK test questions?", "No. Nobody outside the test has the real questions, and any site that says it does is not telling the truth. Ours are written by us from the topics of the official handbook."),
        ("How many questions are in the real test?", "24. You have 45 minutes, and you need 18 right answers (75%) to pass."),
        ("Do the questions change in 2027?", "On 2 December 2026 GOV.UK still described the same test: 24 questions, 45 minutes, 75% to pass, based on the official Guide for New Residents. Our page on whether the test is changing sets out what GOV.UK has said."),
        ("Where can I find more questions with answers?", f"All {n_free} free questions on this site are in the {len(tests)} free practice tests, each with an explanation. The Pass Pack has more."),
    ]
    qa_ld = {"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa_faq]}
    qa_head = '<script type="application/ld+json">' + json.dumps(qa_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Life in the UK test questions and answers for 2027</h1>
<p class="lead">{qa_n} practice questions with the answers and a short explanation of each, from all five chapters of the handbook. Free, with no sign-up.</p>
<p class="note"><b>These are practice questions, not the real ones.</b> Nobody outside the test has the real questions. Ours are written by us from the topics of the official handbook, which is the only thing you are tested on.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Or test yourself first: start practice test 1</a></p>
<h2>How to use this page</h2>
<ul>
<li><b>Cover the answer.</b> Read the question and choose before you look. Reading answers feels like learning, but choosing first is what makes facts stick.</li>
<li><b>Note what you got wrong</b>, then read the key facts for that chapter.</li>
<li><b>Then do a full test.</b> The real test is 24 questions in 45 minutes, and you need 18 right. Our tests have the same shape: {test_links}.</li>
</ul>
{chr(10).join(qa_parts)}
{pack_box("../")}
<h2>All {n_free} free questions</h2>
<p>This page shows {qa_n} of them. The rest are in the free practice tests, where you can answer in practice mode (the answer after each question) or exam mode (against the clock): {test_links}.</p>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in qa_faq) + f"""
<p><a href="../is-the-life-in-the-uk-test-changing-2027/">Is the test changing in 2027?</a> · <a href="../how-the-life-in-the-uk-test-works/">How the test works</a> · <a href="../how-to-book-the-life-in-the-uk-test/">How to book</a></p>
<h2 id="sources">Official page for the test</h2>
<ul><li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (24 questions, 45 minutes and the 75% pass mark, read on {CHECKED})</li></ul>"""
    page("life-in-the-uk-test-questions-and-answers/", "Life in the UK Test Questions and Answers 2027: free, with explanations | Life UK Coach",
         f"{qa_n} Life in the UK practice questions with answers and plain-English explanations, from all five chapters. Free, no sign-up. Not the real test questions.", body, head=qa_head)

    # ----- The official book (added 3 Dec 2026; GOV.UK and the official shop's pages read that day) -----
    BOOK_DAY = "3 December 2026"
    BOOK_PAGE = "https://www.officiallifeintheuk.co.uk/shop/official-guide-new-residents-book"
    BOOK_CHANGES = "https://www.tsoshop.co.uk/gempdf/Life_in_the_UK_latest_impression_amendments%2003012025.pdf"
    book_chapters = {
        1: "The shortest chapter. The values British life is built on, what is expected of people who live here and what they can expect in return, and how the test itself works.",
        2: "Also short. The four countries of the UK, the difference between 'Great Britain' and 'the United Kingdom', and places such as the Channel Islands and the Isle of Man that are linked to the UK but not part of it.",
        3: "The longest chapter, and the one with the most dates. From the Stone Age and the Romans, through the Normans, the Tudors and Stuarts, the Civil War, the Empire and the Industrial Revolution, to the two World Wars and Britain since 1945.",
        4: "The UK today: its cities and nations, religion and festivals, sport, music, writers, art, buildings, food, and well-known places to visit.",
        5: "How the country is run: the monarch, Parliament and the Prime Minister, the parliaments and assemblies of Scotland, Wales and Northern Ireland, voting, the courts and the police, tax, driving, and taking part in your community.",
    }
    book_rows = "\n".join(
        f'<tr><td><b>{c}. {e(CHAPTERS[c][1])}</b></td><td>{e(book_chapters[c])} <a href="../study/{CHAPTERS[c][0]}/">Our key facts for this chapter</a>.</td><td>{PER_TEST[c]} of 24</td></tr>'
        for c in sorted(CHAPTERS))
    book_faq = [
        ("Which book do I need for the Life in the UK test?", "The official handbook, 'Life in the United Kingdom: A Guide for New Residents', 3rd edition. GOV.UK says you are only tested on information from the official Guide for New Residents."),
        ("Is the 3rd edition still the right one for 2027?", f"On {BOOK_DAY} the official shop sold the 3rd edition and called the eBook 'the current guide'. GOV.UK has not announced a new edition."),
        ("How much is the Life in the UK test book?", f"On {BOOK_DAY} the official shop showed £12.99 for the paperback, £12.99 for the eBook and £15.59 for the audio CD. Other bookshops set their own prices."),
        ("Do I have to buy the book to pass?", "Nobody checks whether you own it. But every question in the real test comes from it, so GOV.UK says you should study it. Practice tests show what you remember: they do not replace reading it."),
        ("Is there a free PDF of the official handbook?", "We know of no free official PDF. GOV.UK points only to the official shop, which sells the handbook as a book, an eBook and in audio. It is a paid book, so a free copy on another website is unlikely to be a lawful one, and may be an old edition."),
        ("Can I use a second-hand copy?", "Yes, if it is the 3rd edition. The book has been reprinted with small corrections, for example 'the Queen' changed to 'the King', so check an older copy against the list of changes on the official shop."),
        ("Does the handbook have practice questions in it?", "No. The official shop says the Guide for New Residents has no mock questions, only the knowledge needed for the test. The official practice questions are a separate book and app."),
    ]
    book_ld = {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in book_faq]}
    book_head = '<script type="application/ld+json">' + json.dumps(book_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Life in the UK test book: which one is official, and do you need it?</h1>
<p class="lead">There is one official book, and the test is written from it. Here is which edition to get, what it costs from the official shop, what each chapter covers, and how to check you have learned it.</p>
<p class="note"><b>The short answer.</b> The book is <i>Life in the United Kingdom: A Guide for New Residents</i>, <b>3rd edition</b>. GOV.UK says: "You'll only be tested on information from the official Guide for New Residents. You should study it to prepare for the test." Many other books have "Life in the UK" on the cover. Only this one is the handbook the test comes from.</p>
<p>We are an independent practice site. We do not sell the handbook and we earn nothing if you buy it.</p>
<h2>How to tell you have the right book</h2>
<ul>
<li><b>Title:</b> <i>Life in the United Kingdom: A Guide for New Residents</i>.</li>
<li><b>Edition:</b> 3rd edition. The official shop gives its publishing date as 28 January 2013 and still sold it on {BOOK_DAY}.</li>
<li><b>Number on the back of the paperback (ISBN):</b> 9780113413409, as shown by the official shop.</li>
<li><b>Where to buy:</b> GOV.UK links to one place, <a href="{SHOP}" rel="noopener">the official Life in the UK Test shop</a>. Other bookshops sell the same book too. Check the title, the edition and the number.</li>
</ul>
<h2>What it costs</h2>
<p>Prices shown by the official shop on {BOOK_DAY}. Delivery may be extra, and other shops set their own prices.</p>
<table>
<tr><th>What</th><th>Price</th><th>Good to know</th></tr>
<tr><td>The handbook, paperback</td><td>£12.99</td><td>A5 size. This is the book the test is written from.</td></tr>
<tr><td>The handbook, eBook</td><td>£12.99</td><td>The shop sends you to Amazon Kindle or Apple Books to buy it.</td></tr>
<tr><td>The handbook, audio CD</td><td>£15.59</td><td>3 discs. The same handbook, read aloud.</td></tr>
<tr><td>Official Practice Questions and Answers</td><td>from £7.99</td><td>A book or an app. The shop says it has over 400 questions and only questions.</td></tr>
<tr><td>Official Study Guide</td><td>from £8.99</td><td>A book or an eBook with learning tools to help you prepare.</td></tr>
<tr><td>Official three book pack</td><td>from £27.99</td><td>The shop says it contains all three official books.</td></tr>
<tr><td>Official e-learning subscription</td><td>from £10.99</td><td>An online course, for 3 months to 1 year.</td></tr>
</table>
<p>For comparison, the test itself costs £50 each time you take it. <a href="../how-to-book-the-life-in-the-uk-test/">How to book the test</a>. <a href="../british-citizenship-cost/">What British citizenship costs in total</a>.</p>
<h2>Do you need to buy it?</h2>
<p>Nobody at the test centre asks whether you own the book. But every question comes from it, so in our view you should read it at least once, in any form: paper, eBook or audio. Your local library may have a copy to borrow, so it is worth asking.</p>
<p>What you do not need is every book with the test's name on it. The handbook is the only thing the test is written from. Practice questions, ours included, are for checking what you remember after you have read a chapter.</p>
<h2>New copy or old copy?</h2>
<p>The 3rd edition has been reprinted many times with small corrections. The official shop publishes <a href="{BOOK_CHANGES}" rel="noopener">a list of the changes in the latest printings</a>. Examples from that list:</p>
<ul>
<li>"The Queen" changed to "the King" in several places, with a paragraph added about the death of Queen Elizabeth II.</li>
<li>Updated polling station information, and updated limits for the small claims court.</li>
<li>The England women's football team winning the Euros added.</li>
<li>Information added about applying for a National Insurance number online.</li>
</ul>
<p>So a second-hand copy can be a few facts behind. If you use one, read the list of changes as well. GOV.UK's page about the test does not say which printing the questions follow.</p>
<h2>What each chapter covers</h2>
<p>The handbook has five chapters. The descriptions are our own short summaries, and the last column shows how many of the 24 questions in each of our practice tests come from that chapter. That split is our choice: GOV.UK does not publish how the real test is divided.</p>
<table>
<tr><th>Chapter</th><th>What it covers</th><th>In our tests</th></tr>
{book_rows}
</table>
<p>The official shop says the handbook also has "Check that you understand" boxes at the end of every section and a glossary of key words.</p>
<h2>Read a chapter, then test yourself</h2>
<p>Reading alone feels like learning, but answering questions is what shows whether a fact has stuck. A simple plan:</p>
<ol>
<li>Read one chapter of the handbook.</li>
<li>Look over <a href="../study/">our key facts for that chapter</a>.</li>
<li>Do a full practice test and see which chapters cost you marks. The real test is 24 questions in 45 minutes and you need 18 right.</li>
</ol>
<p>Our {len(tests)} free practice tests ({n_free} questions, each with a plain-English explanation): {hard_links}.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Start free practice test 1</a></p>
<p class="small">Our questions are written by us from the topics of the handbook. They are not the real test questions and they are not the official practice questions.</p>
{pack_box("../")}
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in book_faq) + f"""
<p><a href="../how-hard-is-the-life-in-the-uk-test/">How hard is the test?</a> · <a href="../life-in-the-uk-test-key-dates-and-kings-and-queens/">Key dates and kings and queens</a> · <a href="../is-the-life-in-the-uk-test-changing-2027/">Is the test changing in 2027?</a> · <a href="../how-the-life-in-the-uk-test-works/">How the test works</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<ul>
<li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the part "Prepare for the test", read on {BOOK_DAY})</li>
<li><a href="{SHOP}" rel="noopener">The official Life in the UK Test shop</a> and its <a href="{BOOK_PAGE}" rel="noopener">page for the handbook</a> (editions, formats and prices, read on {BOOK_DAY})</li>
<li><a href="{BOOK_CHANGES}" rel="noopener">List of amendments in the latest impression</a>, linked from the official shop (read on {BOOK_DAY})</li>
</ul>"""
    page("life-in-the-uk-test-book/", "Life in the UK Test Book 2027: the official handbook, edition and price | Life UK Coach",
         "The official Life in the UK test book is 'A Guide for New Residents', 3rd edition, £12.99 at the official shop. What each chapter covers.", body, head=book_head)

    # ----- What British citizenship costs in total -----
    COST_DAY = "3 December 2026"
    FEES_PAGE = "https://www.gov.uk/government/publications/fees-for-citizenship-applications/fees-for-citizenship-applications-and-the-right-of-abode-from-6-april-2018"
    APPLY_PAGE = "https://www.gov.uk/apply-citizenship-indefinite-leave-to-remain"
    cost_faq = [
        ("How much does British citizenship cost in 2027?", f"On {COST_DAY} GOV.UK showed £1,839 for an adult applying to become a British citizen by naturalisation: £1,709 to apply and a £130 citizenship ceremony fee. The Life in the UK test is £50 on top if you have not passed it before, which makes £1,889."),
        ("Is the ceremony fee included in the £1,839?", "Yes. GOV.UK says the cost of your ceremony is included in your application fee. You might pay more for a private ceremony: your local council sets that price."),
        ("Is the Life in the UK test included in the citizenship fee?", "No. You book and pay for the test separately on GOV.UK. It costs £50 each time you take it."),
        ("Do I get my money back if I am refused?", "GOV.UK's fee page says you will not get a refund of the fee for handling and processing an application if it is refused or withdrawn. The £130 ceremony fee is refunded in that case."),
        ("How much is citizenship for a child?", f"On {COST_DAY} GOV.UK showed £1,000 to register each child under 18 as a British citizen, and £130 more for the ceremony if the child turns 18 during the application. A fee waiver can be applied for where a child's fee cannot be afforded."),
        ("How much is the English language test for citizenship?", "GOV.UK does not give one price. If you need a test, it must be an approved Secure English Language Test, and each approved provider sets its own fee. Many people do not need one, for example if they have a degree taught in English or are a national of a listed country."),
        ("Is a British passport included?", f"No. A passport is a separate application after your ceremony. On {COST_DAY} a standard adult passport cost £102 online or £115.50 by paper form."),
    ]
    cost_ld = {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cost_faq]}
    cost_head = '<script type="application/ld+json">' + json.dumps(cost_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>British citizenship fee: what it costs in total</h1>
<p class="lead">The application fee is only part of the bill. Here is every official cost for an adult becoming a British citizen, added up in one table, with each figure read on GOV.UK on {COST_DAY}.</p>
<p class="note"><b>The short answer.</b> An adult applying to become a British citizen (naturalisation, form AN) pays <b>£1,839</b>: £1,709 to apply and a £130 citizenship ceremony fee. Add <b>£50</b> for the Life in the UK test if you have not already passed it. That is <b>£1,889</b> before any English test, and before a passport.</p>
<p>We are an independent practice site for the Life in the UK test. We are not part of the Home Office or GOV.UK, and this page is about the costs only. It does not tell you whether you qualify: <a href="{APPLY_PAGE}" rel="noopener">GOV.UK sets out who can apply</a>.</p>
<h2>The costs, added up</h2>
<p>For one adult, as shown on GOV.UK on {COST_DAY}.</p>
<table>
<tr><th>What</th><th>Cost</th><th>Good to know</th></tr>
<tr><td>Applying (form AN)</td><td>£1,709</td><td>Paid when you apply. Not refunded if you are refused or you withdraw.</td></tr>
<tr><td>Citizenship ceremony</td><td>£130</td><td>Paid with the application, so the two together are £1,839. Refunded if you are refused or you withdraw.</td></tr>
<tr><td>Fingerprints and photo</td><td>£0</td><td>GOV.UK says there is no fee for giving your biometric information.</td></tr>
<tr><td>Life in the UK test</td><td>£50</td><td>Each time you take it. Not needed if you passed it before, for example when you settled.</td></tr>
<tr><td>English language test</td><td>Varies</td><td>Only if you need one. Each approved test provider sets its own fee.</td></tr>
<tr><td><b>Total with the test, before any English test</b></td><td><b>£1,889</b></td><td>£1,709 + £130 + £50.</td></tr>
<tr><td>First British passport (not required)</td><td>£102</td><td>Online, standard adult passport. £115.50 by paper form. With it the total is £1,991.</td></tr>
</table>
<p>The Home Office sets these fees and can change them. The fee page read for this table is titled "Fees for citizenship applications and the right of abode from 9 April 2025". Check the figure on GOV.UK on the day you apply.</p>
<h2>What you get back if it goes wrong</h2>
<ul>
<li><b>Refused or withdrawn:</b> GOV.UK says you will not get a refund of the fee for handling and processing your application. The ceremony fee is the part that comes back.</li>
<li><b>Rejected as invalid</b> (for example the full fee or biometric information was not given): the fee is refunded less an administration fee of £30.</li>
<li><b>Failing the Life in the UK test:</b> you pay £50 again for each new try. <a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail</a>.</li>
</ul>
<p>The test is the one cost on this list you can avoid paying twice. Passing first time saves £50 and the wait for a new booking.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Start free practice test 1</a></p>
<h2>The Life in the UK test: £50</h2>
<p>GOV.UK says you must book the test online at least 3 days in advance and that it costs £50. You have 45 minutes to answer 24 questions. GOV.UK says you do not need to take it if you are under 18, are 65 or over, have passed it before, or have a long-term physical or mental condition (with an exemption form or a doctor's letter).</p>
<p><a href="../how-to-book-the-life-in-the-uk-test/">How to book the test, step by step</a> · <a href="../life-in-the-uk-test-book/">Which book the test is written from</a></p>
<h2>The English language test: only if you need one</h2>
<p>GOV.UK says you can prove your knowledge of English with an English qualification at B1, B2, C1 or C2 level, or with a degree taught or researched in English. You do not need to prove it if you are 65 or over, cannot because of a long-term physical or mental condition, or are a national of one of the countries GOV.UK lists (among them Australia, Canada, Ireland for citizenship, Jamaica, New Zealand and the USA).</p>
<p>If you do need a test, it must be an approved Secure English Language Test. GOV.UK does not give one price for it: the approved providers set their own fees, so check the provider's own page before you book. GOV.UK also says a B1 or higher qualification that has run out can still be used for citizenship if it was accepted when you settled.</p>
<h2>Children</h2>
<p>You apply separately for each child. On {COST_DAY} GOV.UK showed:</p>
<ul>
<li><b>£1,000</b> to register a child under 18 as a British citizen.</li>
<li><b>£130</b> more for the ceremony if the child turns 18 during the application.</li>
<li>If a child is under 18 and the fee cannot be afforded, GOV.UK says you may be able to <a href="https://www.gov.uk/get-child-citizenship-fee-waiver" rel="noopener">apply for a fee waiver</a>.</li>
</ul>
<p>A child born in the UK after a parent was granted indefinite leave to remain may already be a British citizen, GOV.UK says, and then no application is needed.</p>
<h2>Costs this table leaves out</h2>
<ul>
<li><b>A private ceremony.</b> GOV.UK says you might need to pay more for one. Your local council sets the price.</li>
<li><b>A faster decision.</b> GOV.UK says you may be able to pay for one. A decision usually comes within 6 months.</li>
<li><b>An adviser or solicitor.</b> You can apply yourself. If you pay someone, GOV.UK says to check they are registered with the Immigration Advice Authority or one of the legal bodies it lists.</li>
<li><b>Earlier steps.</b> Visa fees and the fee to settle (indefinite leave to remain) come before citizenship and are not in this table.</li>
<li><b>Travel</b> to the test centre and to the appointment for your fingerprints and photo.</li>
</ul>
<h2>Get the £50 part right first time</h2>
<p>Our {len(tests)} free practice tests have {n_free} questions, each with a plain-English explanation: {hard_links}.</p>
<p class="small">Our questions are written by us from the topics of the official handbook. They are not the real test questions.</p>
{pack_box("../")}
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in cost_faq) + f"""
<p><a href="../how-the-life-in-the-uk-test-works/">How the test works</a> · <a href="../how-hard-is-the-life-in-the-uk-test/">How hard is the test?</a> · <a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>All read on {COST_DAY}.</p>
<ul>
<li><a href="{APPLY_PAGE}" rel="noopener">Apply for citizenship if you have indefinite leave to remain or 'settled status', GOV.UK</a> (the adult fee, the child fee, biometric information, how long a decision takes)</li>
<li><a href="{FEES_PAGE}" rel="noopener">Fees for citizenship applications and the right of abode from 9 April 2025, GOV.UK</a> (the fee table and the refund rules)</li>
<li><a href="https://www.gov.uk/citizenship-ceremonies" rel="noopener">Citizenship ceremonies, GOV.UK</a></li>
<li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the £50 fee and who does not take the test)</li>
<li><a href="https://www.gov.uk/english-language" rel="noopener">Prove your knowledge of English for citizenship and settling, GOV.UK</a></li>
<li><a href="https://www.gov.uk/passport-fees" rel="noopener">Passport fees, GOV.UK</a></li>
</ul>"""
    page("british-citizenship-cost/", "British Citizenship Fee 2027: the total cost, added up | Life UK Coach",
         "British citizenship costs £1,839 for an adult (£1,709 plus a £130 ceremony fee), and £50 more for the Life in the UK test. Every cost in one table.", body, head=cost_head)

    # ----- Who needs the test and who does not (added 3 Dec 2026, from three GOV.UK pages read that day) -----
    WHO_DAY = "3 December 2026"
    EXEMPT_FORM = "https://www.gov.uk/government/publications/life-in-the-uk-test-exemption-long-term-physical-or-mental-condition"
    ENGLISH_PAGE = "https://www.gov.uk/english-language"
    who_faq = [
        ("Do I need to take the Life in the UK test if I am over 65?", "GOV.UK says you do not need to take the test if you are 65 or over."),
        ("Do children need to take the Life in the UK test?", "GOV.UK says you do not need to take the test if you are under 18."),
        ("I passed the test for settlement. Do I take it again for citizenship?", "No. GOV.UK says you do not need to take the test if you have passed it before, for example if you are applying to become a citizen and already passed it as part of your settlement application."),
        ("Is anyone let off the Life in the UK test because of their nationality?", f"GOV.UK's list of who does not need to take the test names no country. The list of countries on GOV.UK, such as Australia, Canada and the USA, is for proving your knowledge of English, which is a separate requirement. Read on {WHO_DAY}."),
        ("Can I be let off the test because of a health condition?", "GOV.UK says you do not need to take the test if you have a long-term physical or mental condition, and that you must provide either an exemption form or a letter from a doctor confirming your condition. The form is filled in by a qualified medical professional."),
        ("Does a degree taught in English let me skip the Life in the UK test?", "No. On GOV.UK a degree taught or researched in English is a way to prove your knowledge of English. It is not on GOV.UK's list of reasons for not taking the Life in the UK test."),
    ]
    who_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in who_faq]}
    who_head = '<script type="application/ld+json">' + json.dumps(who_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Who needs to take the Life in the UK test, and who does not</h1>
<p class="lead">GOV.UK names four groups of people who do not need to take the test. Here they are, in GOV.UK's own words, with what each one means in practice. Read on GOV.UK on {WHO_DAY}.</p>
<p class="note"><b>The short answer.</b> GOV.UK says you do not need to take the test if you are <b>under 18</b>, are <b>65 or over</b>, have <b>passed it before</b>, or have a <b>long-term physical or mental condition</b> (with an exemption form or a doctor's letter). Being from an English-speaking country is not on that list.</p>
<p>We are an independent practice site. We are not part of the Home Office or GOV.UK, and we cannot tell you what applies to your own application. GOV.UK says: "When you apply, check the guidance and application form to find out if you need to take a Life in the UK Test."</p>
<h2>Who takes the test</h2>
<p>GOV.UK says you may need to take the test as part of your application for <b>British citizenship</b> or <b>settlement in the UK</b>. Settlement is also called indefinite leave to remain. If neither of those is what you are applying for, read the guidance for your own application before you book and pay £50.</p>
<h2>The four groups who do not need to take it</h2>
<table>
<tr><th>GOV.UK says you do not need the test if you</th><th>Good to know</th></tr>
<tr><td>are under 18</td><td>GOV.UK's page gives the age and nothing more.</td></tr>
<tr><td>are 65 or over</td><td>GOV.UK's page does not say on which day your age is counted. Check the guidance for your own application.</td></tr>
<tr><td>have passed it before</td><td>GOV.UK's example: you are applying to become a citizen and already passed it as part of your settlement application.</td></tr>
<tr><td>have a long-term physical or mental condition</td><td>You must provide either an exemption form or a letter from a doctor confirming your condition.</td></tr>
</table>
<h2>If you have a long-term physical or mental condition</h2>
<p>GOV.UK publishes a form for this, called "Knowledge of language and Life in the UK Test exemption: long term physical or mental condition". On {WHO_DAY} its page said:</p>
<ul>
<li><b>Who fills it in.</b> "A qualified medical professional should complete this form on behalf of applicants applying for settlement or naturalisation as a British citizen."</li>
<li><b>What goes with it.</b> If you already have a report or letter from a medical professional describing your condition, include it with the form. GOV.UK also asks for all original and current relevant medical reports setting out your diagnosis.</li>
<li><b>Where it goes.</b> GOV.UK says the form "should be included with the applicant's visa application form".</li>
<li><b>One form, two requirements.</b> The same form covers the Life in the UK test and proving your knowledge of English.</li>
</ul>
<p><a href="{EXEMPT_FORM}" rel="noopener">The exemption form on GOV.UK</a>. The Home Office decides whether a condition is accepted. We cannot say whether yours will be.</p>
<p class="note"><b>Exempt when you settled, and now applying for citizenship?</b> In its guide to proving your knowledge of English, GOV.UK says: "If you were exempt when you were granted settlement, you'll need to submit an exemption form again when you're applying for citizenship."</p>
<h2>If you have a disability but can take the test</h2>
<p>That is a different thing from not needing the test. GOV.UK says you can make special requests when you book, for example if you have a disability and need extra equipment or help getting into the centre. <a href="../how-to-book-the-life-in-the-uk-test/">How to book, step by step</a>.</p>
<h2>The mix-up to avoid: the test and the English requirement are separate</h2>
<p>People applying for citizenship or settlement often have two things to show: a pass in the Life in the UK test, and knowledge of English. Each has its own list of who is let off, and the lists are not the same.</p>
<table>
<tr><th>Reason</th><th>Life in the UK test</th><th>Proving your English</th></tr>
<tr><td>Under 18</td><td>Not needed</td><td>GOV.UK says you might need to prove it "if you're 18 or over"</td></tr>
<tr><td>65 or over</td><td>Not needed</td><td>Not needed</td></tr>
<tr><td>Long-term physical or mental condition</td><td>Not needed, with the form or a doctor's letter</td><td>Not needed, with the form</td></tr>
<tr><td>Passed the test before</td><td>Not needed</td><td>Not on GOV.UK's list</td></tr>
<tr><td>National of a country on GOV.UK's list (for example Australia, Canada, Jamaica, New Zealand, the USA)</td><td><b>Not on GOV.UK's list</b></td><td>Not needed</td></tr>
<tr><td>A degree taught or researched in English</td><td><b>Not on GOV.UK's list</b></td><td>A way to prove it</td></tr>
<tr><td>Settling on certain work visas, for example Skilled Worker</td><td><b>Not on GOV.UK's list</b></td><td>Not needed, GOV.UK says, because you proved it for your current visa</td></tr>
</table>
<p>So a person from the USA with a degree taught in English may have nothing to do for the English requirement and still have the test to pass. <a href="{ENGLISH_PAGE}" rel="noopener">GOV.UK's full guide to proving your knowledge of English</a> has the whole list of countries and visas.</p>
<h2>If you do need the test</h2>
<p>It is 24 questions in 45 minutes, you need 18 right to pass, and it costs £50 each time. You can find out today how close you are.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in who_faq) + f"""
<p><a href="../how-the-life-in-the-uk-test-works/">How the test works</a> · <a href="../how-hard-is-the-life-in-the-uk-test/">How hard is the test?</a> · <a href="../british-citizenship-cost/">What British citizenship costs in total</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>All read on {WHO_DAY}.</p>
<ul>
<li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (who may need the test, and "When you do not need to take the test")</li>
<li><a href="{EXEMPT_FORM}" rel="noopener">Knowledge of language and Life in the UK Test exemption: long term physical or mental condition, GOV.UK</a> (page last updated 24 May 2024)</li>
<li><a href="{ENGLISH_PAGE}" rel="noopener">Prove your knowledge of English for citizenship and settling, GOV.UK</a> (who does not need to prove their English)</li>
</ul>"""
    page("who-needs-to-take-the-life-in-the-uk-test/", "Who Needs the Life in the UK Test? Exemptions | Life UK Coach",
         "GOV.UK says you do not need the Life in the UK test if you are under 18, 65 or over, passed it before, or have a long-term condition. What each means.", body, head=who_head)

    # ----- Test centres (added 3 Dec 2026, from all three parts of GOV.UK's guide read that day) -----
    CEN_DAY = "3 December 2026"
    cen_faq = [
        ("How many Life in the UK test centres are there?", f"GOV.UK says there are over 30 test centres in the UK. It gives no exact number. Read on {CEN_DAY}."),
        ("Where can I see the list of Life in the UK test centres?", "GOV.UK does not publish a list on its guide. It says you can choose where to take your test when you book, so you see the centres inside the official booking service, which you reach from GOV.UK."),
        ("Can I choose which test centre I go to?", "GOV.UK says: \"You can choose where to take your test when you book.\" Its guide does not say how many centres you are offered or how near they are."),
        ("Can I change my test centre after booking?", "GOV.UK says that if you are unable to attend your test, you can rearrange it or cancel it. You get a refund if you cancel at least 3 days (72 hours) before the test, and you can then book a test on another date. You will not get a refund if you cancel or rearrange within 3 days of your test."),
        ("Can I bring my children to the test centre?", "No. GOV.UK says you cannot bring children or other family members with you to the centre."),
        ("Does it cost more at some test centres?", "GOV.UK gives one price, £50, and names no difference between centres."),
    ]
    cen_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cen_faq]}
    cen_head = '<script type="application/ld+json">' + json.dumps(cen_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Life in the UK test centres: how to find one and choose well</h1>
<p class="lead">GOV.UK says there are over 30 test centres in the UK, and that you choose yours when you book. Here is how to see them, what to check before you pick, and what to know before you travel. Read on GOV.UK on {CEN_DAY}.</p>
<p class="note"><b>The short answer.</b> There is no public list on GOV.UK's guide. You see the centres, and the days each one has free, inside the official booking service. Start from <a href="{GOV}" rel="noopener">GOV.UK's Life in the UK Test page</a>, which calls it the only official government service for booking the test. You must book at least 3 days ahead, and it costs £50.</p>
<p>We are an independent practice site. We are not part of the Home Office or GOV.UK, we do not run any test centre, and you cannot book a test with us.</p>
<h2>How to see the test centres</h2>
<ol>
<li>Open <a href="{GOV}" rel="noopener">GOV.UK's Life in the UK Test page</a> and press its "Start now" button. Do not book through any other website.</li>
<li>Have ready what GOV.UK says you need to book: an email address, a debit or credit card, and an accepted form of ID. If you have an eVisa, GOV.UK says to use a share code.</li>
<li>Choose where to take your test when the booking service asks. GOV.UK says: "You can choose where to take your test when you book."</li>
</ol>
<p>Our <a href="../how-to-book-the-life-in-the-uk-test/">step-by-step guide to booking</a> covers the ID rules in full.</p>
<h2>Why we do not print a list of centres</h2>
<p>GOV.UK's guide names no centres, and centres can open, close or move. A list copied onto a site like ours could be out of date on the day you travel, and a wasted journey costs you £50. The booking service always shows the centres that are open for booking now, so that is the list to trust.</p>
<h2>What to check before you pick a centre</h2>
<table>
<tr><th>Check</th><th>Why it matters</th></tr>
<tr><td>How you will get there, and how long it takes</td><td>GOV.UK lists being late among the reasons you will not get a refund. Plan the journey before you pay.</td></tr>
<tr><td>The days and times it has free</td><td>You must book at least 3 days in advance. A centre a little further away may have an earlier day.</td></tr>
<tr><td>Who will look after your children</td><td>GOV.UK says: "You cannot bring children or other family members with you to the centre."</td></tr>
<tr><td>Any help you need at the centre</td><td>GOV.UK says you can make special requests when you book, for example if you have a disability and need extra equipment or help getting into the centre.</td></tr>
<tr><td>The name on your booking</td><td>GOV.UK says it must be an exact match with the name on the ID you use to book.</td></tr>
</table>
<h2>On the day, at the centre</h2>
<ul>
<li><b>Bring the same ID you booked with.</b> GOV.UK says it must be your original ID, not a copy or screenshot.</li>
<li><b>Your photo is taken.</b> GOV.UK says your photo will be taken on the day to confirm your ID.</li>
<li><b>No ID, no test, no refund.</b> GOV.UK says you will not be able to take the test and will not get a refund if you do not bring the correct ID or if you refuse to have your photo taken.</li>
<li><b>The test itself</b> is 24 questions in 45 minutes, and you must score 75% or more to pass.</li>
</ul>
<p>GOV.UK's guide does not say how early to arrive. Check the details you are sent when you book. <a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day, in full</a>.</p>
<h2>If you need to change the centre or the day</h2>
<p>GOV.UK says that if you are unable to attend your test, you can rearrange it or cancel it.</p>
<ul>
<li><b>At least 3 days (72 hours) before the test:</b> you get a refund if you cancel, paid to the card you used to book. You can then book a test on another date.</li>
<li><b>Within 3 days of the test:</b> GOV.UK says you will not get a refund if you cancel or rearrange.</li>
<li><b>If the test centre cancels the test:</b> GOV.UK says you can ask for a refund, and that you must ask within 3 months of the test date.</li>
</ul>
<p>You cancel by signing in to your Life in the UK account on the booking service. GOV.UK's guide gives the steps and the helpline for the test.</p>
<h2>What GOV.UK's guide does not say</h2>
<ul>
<li>It gives no list of centres, no exact number and no addresses.</li>
<li>It does not say how many centres you are offered when you book, or how near to your home they are.</li>
<li>It does not mention the Isle of Man or the Channel Islands. If you live there, check the guidance for your own application.</li>
</ul>
<h2>Do not travel until you are passing at home</h2>
<p>The journey and the £50 are the same whether you pass or fail, and GOV.UK says you pay each time you take the test. You need 18 of the 24 questions right. Find out today how close you are.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in cen_faq) + f"""
<p><a href="../how-to-book-the-life-in-the-uk-test/">How to book, step by step</a> · <a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day</a> · <a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail?</a></p>
<p>Wondering if it can be done from home? <a href="../life-in-the-uk-test-online/">Can you take the test online?</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>All three parts of GOV.UK's guide, read on {CEN_DAY}.</p>
<ul>
<li><a href="{GOV}" rel="noopener">Life in the UK Test: book the test, GOV.UK</a> (the number of centres, choosing one, booking 3 days ahead, the £50 fee, what you need to book, special requests)</li>
<li><a href="{GOV}/what-happens-test" rel="noopener">What happens at the test, GOV.UK</a> (ID on the day, your photo, children and family, the 24 questions)</li>
<li><a href="{GOV}/cancellations-refunds-complaints" rel="noopener">Cancellations, refunds and complaints, GOV.UK</a> (rearranging, cancelling and refunds)</li>
</ul>"""
    page("life-in-the-uk-test-centres/", "Life in the UK Test Centres: how to find and choose one | Life UK Coach",
         "GOV.UK says there are over 30 Life in the UK test centres and you choose yours when you book. How to see them, what to check first, and the refund rules.", body, head=cen_head)

    # ----- Pass mark and number of questions (added 3 Dec 2026, from two parts of GOV.UK's guide read that day) -----
    PM_DAY = "3 December 2026"
    pm_faq = [
        ("What is the pass mark for the Life in the UK test?", f"GOV.UK says: \"You must score 75% or more to pass the test.\" With 24 questions, 75% is 18 right answers. Read on {PM_DAY}."),
        ("How many questions are in the Life in the UK test?", "24. GOV.UK says you have 45 minutes to answer 24 questions."),
        ("How many questions can I get wrong and still pass?", "Six. 18 right out of 24 is exactly 75%, which is a pass. 17 right is about 71%, which is a fail. This is our own sum from GOV.UK's 75% and 24 questions."),
        ("How long do I get for the Life in the UK test?", "45 minutes for all 24 questions. Shared out evenly, that is a little under 2 minutes for each question."),
        ("Is 17 out of 24 a pass?", "No. 17 out of 24 is about 71%, and GOV.UK says you must score 75% or more."),
        ("What are the questions about?", "GOV.UK says the questions are about British traditions and customs, and that you will only be tested on information from the official Guide for New Residents."),
    ]
    pm_ld = {"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pm_faq]}
    pm_head = '<script type="application/ld+json">' + json.dumps(pm_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    pm_rows = "\n".join(
        f"<tr><td>{n} out of 24</td><td>{24 - n}</td><td>{round(n * 100 / 24)}%</td><td><b>{'Pass' if n >= 18 else 'Fail'}</b></td></tr>"
        for n in range(24, 15, -1))
    body = f"""<h1>Life in the UK test pass mark: how many questions, and how many you need right</h1>
<p class="lead">The test has 24 questions and you have 45 minutes. GOV.UK says you must score 75% or more to pass. That is 18 right answers out of 24. Read on GOV.UK on {PM_DAY}.</p>
<p class="note"><b>The short answer.</b> 24 questions. 45 minutes. 18 right to pass, so you can get 6 wrong. 17 right is a fail.</p>
<h2>What GOV.UK says, in its own words</h2>
<ul>
<li>"You have 45 minutes to answer 24 questions" based on the Life in the UK handbook.</li>
<li>"You must score 75% or more to pass the test."</li>
<li>"You'll only be tested on information from the official Guide for New Residents."</li>
</ul>
<p>GOV.UK gives the pass mark as a percentage only. The figure of 18 is our own sum: 75% of 24 is 18.</p>
<h2>Your score out of 24, and whether it passes</h2>
<div class="scroll"><table>
<tr><th>Right answers</th><th>Wrong answers</th><th>Score</th><th>Result</th></tr>
{pm_rows}
</table></div>
<p>Scores are rounded to the nearest whole percent. 18 out of 24 is exactly 75%.</p>
<h2>How much time that gives you</h2>
<p>45 minutes for 24 questions is a little under 2 minutes for each one, if you share the time out evenly. If you finish early, use what is left to read each question again.</p>
<h2>Why you should aim higher than 18</h2>
<p>This part is our own advice, not GOV.UK's. On the day you get 24 questions and you cannot know which parts of the handbook they will come from. If you score 18 at home, two unlucky questions make it a fail, and GOV.UK says you pay each time you take the test. It costs £50 to book.</p>
<ul>
<li>Book when you score <b>21 or more</b>, several times in a row, on full tests you have not seen before.</li>
<li>Practise with the timer on, so 45 minutes feels normal.</li>
<li>Read the explanation for every question you got wrong. One wrong answer often shows a whole topic you have not learned yet.</li>
</ul>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test and see your score out of 24</a></p>
{pack_box("../")}
<h2>What GOV.UK does not say</h2>
<ul>
<li>It does not give the pass mark as a number of right answers, only as 75%.</li>
<li>Its guide does not describe the kinds of question you will be asked.</li>
<li>Its guide does not say when or how you are told your result. It says that if you pass you get a "unique reference number", which you need for your citizenship or settlement application. <a href="../life-in-the-uk-test-result/">Your result, and how long a pass lasts</a>.</li>
<li>It gives no pass rate, and we quote none.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in pm_faq) + f"""
<p><a href="../how-the-life-in-the-uk-test-works/">How the test works, step by step</a> · <a href="../how-hard-is-the-life-in-the-uk-test/">How hard is the test?</a> · <a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail?</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {PM_DAY}.</p>
<ul>
<li><a href="{GOV}" rel="noopener">Life in the UK Test: book the test, GOV.UK</a> (24 questions, 45 minutes, the £50 fee, what you are tested on)</li>
<li><a href="{GOV}/what-happens-test" rel="noopener">What happens at the test, GOV.UK</a> (the 75% pass mark, the unique reference number, paying each time)</li>
</ul>"""
    page("life-in-the-uk-test-pass-mark/", "Life in the UK Test Pass Mark: 24 questions, 18 to pass | Life UK Coach",
         "The Life in the UK test has 24 questions in 45 minutes. GOV.UK says you need 75% or more, which is 18 right. A score table and how high to aim.", body, head=pm_head)

    # ----- The result and how long a pass lasts (added 3 Dec 2026, from GOV.UK's guide and the Home Office's guidance for its staff, read that day) -----
    RES_DAY = "3 December 2026"
    KOLL = "https://www.gov.uk/government/publications/knowledge-of-life-and-language-in-the-uk/knowledge-of-language-and-life-in-the-uk-caseworker-guidance-accessible"
    res_faq = [
        ("When do I get my Life in the UK test result?", f"On the day. The Home Office's guidance for its own staff says: \"People are told if they have passed or failed on the day they take the test.\" Read on {RES_DAY}."),
        ("Do I get a certificate when I pass the Life in the UK test?", "Not a paper one for tests taken from 17 December 2019. GOV.UK says you get a \"unique reference number\", and the Home Office uses it to check that you have passed. People who took the test before that date have a letter instead."),
        ("How long is a Life in the UK test pass valid for?", "GOV.UK gives no end date for a pass. It says you do not need to take the test if you \"have passed it before\", for example if you passed it for settlement and are now applying to become a citizen."),
        ("Do I need to take the test again for citizenship if I passed it for settlement?", "GOV.UK says no. Its list of people who do not need to take the test includes those who \"have passed it before - for example, if you're applying to become a citizen and already passed it as part of your settlement application\"."),
        ("I have lost my pass letter. What do I do?", "GOV.UK says: \"If you have lost your letter, send a letter explaining that you have lost it with your citizenship or settlement application.\" This is about the letters given for tests taken before 17 December 2019."),
        ("What if I fail?", "GOV.UK says you can rebook the test as many times as you need, and that you have to pay each time. It costs £50 to book."),
    ]
    res_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in res_faq]}
    res_head = '<script type="application/ld+json">' + json.dumps(res_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Life in the UK test result: when you get it, the reference number, and how long a pass lasts</h1>
<p class="lead">You are told on the day whether you passed. If you pass you get a unique reference number, not a paper certificate, and GOV.UK gives no end date for a pass. Read on GOV.UK on {RES_DAY}.</p>
<p class="note"><b>The short answer.</b> Result: the same day. Proof: a unique reference number, which you put in your application. Valid for: GOV.UK sets no end date, and says you do not take the test again if you have passed it before.</p>
<h2>When you are told your result</h2>
<p>GOV.UK's guide for people taking the test does not say when the result comes. The Home Office's guidance for its own staff does. In its words:</p>
<ul>
<li>"People are told if they have passed or failed on the day they take the test."</li>
<li>"Applicants will also receive an email upon sitting the test with their URN, whether they failed or passed it."</li>
</ul>
<p>URN is short for unique reference number. So keep that email. Check your junk folder if you cannot see it, and use an email address you will still have when you apply.</p>
<h2>What you get if you pass</h2>
<p>GOV.UK says: "You'll get a 'unique reference number'. You'll need this number to complete your citizenship or settlement application. The Home Office will use it to check that you've passed."</p>
<p>You need 75% or more to pass, which is 18 of the 24 questions. <a href="../life-in-the-uk-test-pass-mark/">The pass mark, with a score table</a>.</p>
<h2>Is there a certificate?</h2>
<p>It depends on when you took the test.</p>
<div class="scroll"><table>
<tr><th>When you took the test</th><th>What you have</th></tr>
<tr><td>On or after 17 December 2019</td><td>A unique reference number. The Home Office's staff guidance says the company that runs the test "will not issue pass notification letters" from that date.</td></tr>
<tr><td>Before 17 December 2019</td><td>GOV.UK says you will have a letter with a "test reference ID" instead of a unique reference number.</td></tr>
</table></div>
<p>The Home Office's staff guidance splits the older tests further (before 1 October 2019, and from then until 17 December 2019). If your pass is that old, read the guidance for your own application form to see what to send.</p>
<h2>If you have lost your letter</h2>
<p>GOV.UK says: "If you have lost your letter, send a letter explaining that you have lost it with your citizenship or settlement application."</p>
<p>GOV.UK's guide does not say what to do if you have lost a unique reference number. It gives a helpline for the test: see <a href="{GOV}" rel="noopener">the guide on GOV.UK</a>.</p>
<h2>How long a pass is valid for</h2>
<p>GOV.UK gives no end date for a pass. What it does say is in its list of people who do not need to take the test. That list includes people who:</p>
<ul>
<li>"have passed it before - for example, if you're applying to become a citizen and already passed it as part of your settlement application"</li>
</ul>
<p>So one pass can serve both applications: settlement first, citizenship later. We found no line on GOV.UK that says a pass runs out. That is not the same as proof for your own case, so check the guidance for the form you are using when you apply.</p>
<p>This is different from an English language test. Those have their own rules, on a separate GOV.UK page. <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test, and the separate list for proving English</a>.</p>
<h2>If you fail</h2>
<p>GOV.UK says: "You can rebook the test as many times as you need. You'll have to pay each time." It costs £50 to book, and you must book at least 3 days in advance. <a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail</a>.</p>
<h2>Get the result you want the first time</h2>
<p>Every try costs another £50. Before you book, find out what you would score today. Our free tests have 24 questions and a 45 minute timer, and show your score out of 24 at the end.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test and see your score</a></p>
{pack_box("../")}
<h2>What the official pages do not say</h2>
<ul>
<li>GOV.UK's guide does not say how you are told on the day (on a screen, by staff or on paper), or how long the email takes.</li>
<li>It does not say whether you are told your exact score or which questions you got wrong.</li>
<li>It gives no end date for a pass.</li>
<li>It gives no pass rate, and we quote none.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in res_faq) + f"""
<p><a href="../how-the-life-in-the-uk-test-works/">How the test works, step by step</a> · <a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day</a> · <a href="../british-citizenship-cost/">What British citizenship costs in total</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {RES_DAY}.</p>
<ul>
<li><a href="{GOV}" rel="noopener">Life in the UK Test: book the test, GOV.UK</a> (who does not need to take the test, the £50 fee, booking 3 days ahead, the helpline)</li>
<li><a href="{GOV}/what-happens-test" rel="noopener">What happens at the test, GOV.UK</a> (the 75% pass mark, the unique reference number, tests before 17 December 2019, a lost letter, failing)</li>
<li><a href="{KOLL}" rel="noopener">Knowledge of language and life in the UK: guidance for Home Office staff, GOV.UK</a> (updated 19 December 2025: told on the day, the email with the number, no pass letters from 17 December 2019)</li>
</ul>"""
    page("life-in-the-uk-test-result/", "Life in the UK Test Result: when you get it and how long it lasts | Life UK Coach",
         "You are told your Life in the UK test result on the day. A pass gives a unique reference number, not a certificate, and GOV.UK sets no end date for it.", body, head=res_head)

    # ----- The test for settlement, indefinite leave to remain (added 3 Dec 2026, from four GOV.UK pages and the Home Office's guidance for its staff, read that day) -----
    ILR_DAY = "3 December 2026"
    ILR_GOV = "https://www.gov.uk/indefinite-leave-to-remain"
    ENG_EX = "https://www.gov.uk/english-language/exemptions"
    ilr_faq = [
        ("Do I need the Life in the UK test for indefinite leave to remain?", f"Often, yes. GOV.UK says: \"You may need to take the test as part of your application for British citizenship or settlement in the UK.\" It depends on your age and on the kind of settlement you are applying for. Read on {ILR_DAY}."),
        ("Who does not need the test for indefinite leave to remain?", "GOV.UK says you do not need to take the test if you are under 18, are 65 or over, have passed it before, or have a long-term physical or mental condition. The Home Office's guidance for its staff also lists kinds of settlement application that do not need it, such as refugees and victims of domestic violence."),
        ("If I pass the test for indefinite leave to remain, do I take it again for citizenship?", "GOV.UK says no. Its list of people who do not need to take the test includes those who \"have passed it before\", with the example of someone applying to become a citizen who already passed it for settlement."),
        ("Is the test for indefinite leave to remain different from the one for citizenship?", "No. GOV.UK describes one Life in the UK Test: 24 questions in 45 minutes, with 75% or more needed to pass. It costs £50."),
        ("Do I need an English test as well?", "That is a separate rule with its own list of people who do not need it. For example, GOV.UK says people settling on a Skilled Worker visa do not need to prove their English again. The Home Office's guidance says the Life in the UK part still applies to that kind of application."),
        ("When should I take the test?", "GOV.UK gives no end date for a pass, and you need the unique reference number from your pass to complete your application. You must book at least 3 days in advance."),
    ]
    ilr_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ilr_faq]}
    ilr_head = '<script type="application/ld+json">' + json.dumps(ilr_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Life in the UK test for indefinite leave to remain (ILR): who needs it and when to take it</h1>
<p class="lead">Many adults aged 18 to 64 who apply to settle in the UK need a pass in the Life in the UK test. It is the same test as for citizenship, and one pass serves both. Read on GOV.UK on {ILR_DAY}.</p>
<p class="note"><b>The short answer.</b> Settlement is also called indefinite leave to remain, or ILR. If your kind of settlement application needs the test and you are 18 to 64, you take it once: 24 questions, 45 minutes, 75% to pass, £50. You do not take it again when you apply to become a citizen.</p>
<p>The fee to apply is separate from the test: <a href="../ilr-fee/">the ILR fee, £3,226 for each person</a>.</p>
<p>The test is one requirement among several: <a href="../ilr-requirements/">ILR requirements, route by route</a>.</p>
<p>New to the words? <a href="../indefinite-leave-to-remain/">Indefinite leave to remain: what it is and what it gives you</a>.</p>
<p class="small">This page is general information, not immigration advice. The rules for your own application are in the guidance for the form you use.</p>
<h2>What GOV.UK says</h2>
<p>GOV.UK's guide to the test says: "You may need to take the test as part of your application for British citizenship or settlement in the UK."</p>
<p>The Home Office's guidance for its own staff calls this the knowledge of language and life requirement. It has two parts: English, and the Life in the UK test. The guidance says people applying for indefinite leave to remain under a route that has this requirement "must meet both parts of the requirement", unless their age or a physical or mental condition means they do not have to.</p>
<h2>Who does not need to take the test</h2>
<p>GOV.UK says: "You do not need to take the test if you:"</p>
<ul>
<li>"are under 18"</li>
<li>"are 65 or over"</li>
<li>"have passed it before"</li>
<li>"have a long-term physical or mental condition"</li>
</ul>
<p>For the last one, GOV.UK says you must give an exemption form or a letter from a doctor. <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test and who does not, in full</a>.</p>
<h2>Kinds of settlement application that do not need it</h2>
<p>The Home Office's guidance for its staff (updated 19 December 2025) lists groups of people applying for indefinite leave to remain who do not have to meet the requirement at all. In our words, the list is:</p>
<ul>
<li>victims of domestic violence</li>
<li>foreign and Commonwealth citizens leaving HM Forces, including Gurkhas</li>
<li>bereaved husbands, wives and partners of people settled in the UK</li>
<li>adult dependent relatives, and parents, grandparents and other dependent relatives of people settled in the UK, even if they are aged 18 to 64</li>
<li>retired people of independent means</li>
<li>people applying as a refugee, or on the basis of humanitarian protection or discretionary leave</li>
<li>people applying as a stateless person</li>
<li>people applying outside the Immigration Rules, for example under arrangements for Gurkhas, widows, overage dependants and orphans</li>
<li>some highly skilled migrants covered by an older court ruling, and their dependants</li>
</ul>
<p>If you think you are in one of these groups, check the guidance for your own form before you decide not to take the test. <a href="{KOLL}" rel="noopener">The Home Office's guidance, on GOV.UK</a>.</p>
<h2>The test and the English rule are separate</h2>
<p>This catches people out. Not having to prove your English does not always mean you can skip the Life in the UK test.</p>
<div class="scroll"><table>
<tr><th>Your case</th><th>English</th><th>Life in the UK test</th></tr>
<tr><td>Settling on a Skilled Worker visa, and some other work visas</td><td>GOV.UK says you do not need to prove it again, because you proved it for your current visa.</td><td>The Home Office's guidance says its Life in the UK rules still apply to these routes.</td></tr>
<tr><td>A national of a country on GOV.UK's list, such as Australia, Canada, Jamaica or the USA</td><td>GOV.UK says you do not need to prove it.</td><td>GOV.UK's list of people who do not need the test has no line about nationality.</td></tr>
<tr><td>A doctor, dentist, nurse or midwife who had a Tier 2 (General) visa</td><td>The guidance says they do not need to meet the English part.</td><td>The guidance says they still have to meet the Life in the UK part.</td></tr>
<tr><td>Aged under 18, or 65 or over</td><td>Not needed.</td><td>Not needed.</td></tr>
</table></div>
<p>The Home Office's guidance names these routes as ones where its Life in the UK rules apply: Skilled Worker, Representative of an Overseas Business, Minister of Religion, Sportsperson, UK Ancestry, Global Talent, Innovator, some International Agreement workers, and Hong Kong British National (Overseas).</p>
<p><a href="{ENG_EX}" rel="noopener">Who does not need to prove their English, on GOV.UK</a>.</p>
<h2>One pass covers settlement and citizenship</h2>
<p>GOV.UK's list of people who do not need to take the test includes those who "have passed it before", and gives this example: "if you're applying to become a citizen and already passed it as part of your settlement application".</p>
<p>So if you pass for indefinite leave to remain, keep your unique reference number. You will need it again. GOV.UK gives no end date for a pass. <a href="../life-in-the-uk-test-result/">Your result, and how long a pass lasts</a>.</p>
<h2>When to take it</h2>
<ul>
<li>GOV.UK says of the unique reference number you get when you pass: "You'll need this number to complete your citizenship or settlement application." So pass before you fill in the form.</li>
<li>"You must book your test online at least 3 days in advance."</li>
<li>If you fail, GOV.UK says: "You can rebook the test as many times as you need." and "You'll have to pay each time."</li>
</ul>
<p>GOV.UK's guide does not say how many days or weeks before your application to take the test. Leave time for a second try. <a href="../how-to-book-the-life-in-the-uk-test/">How to book, step by step</a>.</p>
<h2>Pass first time, and use the pass twice</h2>
<p>The test costs £50 a try, and a pass now also counts for citizenship later. Our free tests have 24 questions and a 45 minute timer, like the real one, and show your score at the end.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>What the official pages do not say</h2>
<ul>
<li>GOV.UK's page on indefinite leave to remain does not mention the Life in the UK test. It links to a page for each way of settling, and the rules are on those pages and in the form's guidance.</li>
<li>GOV.UK's guide to the test does not list which kinds of settlement application need the test. The list above is from the guidance written for Home Office staff.</li>
<li>Neither says how long before applying you should take the test.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in ilr_faq) + f"""
<p><a href="../how-the-life-in-the-uk-test-works/">How the test works, step by step</a> · <a href="../life-in-the-uk-test-pass-mark/">Pass mark and number of questions</a> · <a href="../british-citizenship-cost/">What British citizenship costs in total</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {ILR_DAY}.</p>
<ul>
<li><a href="{GOV}" rel="noopener">Life in the UK Test: book the test, GOV.UK</a> (who does not need to take the test, the £50 fee, booking 3 days ahead)</li>
<li><a href="{GOV}/what-happens-test" rel="noopener">What happens at the test, GOV.UK</a> (the 75% pass mark, the unique reference number, failing)</li>
<li><a href="{KOLL}" rel="noopener">Knowledge of language and life in the UK: guidance for Home Office staff, GOV.UK</a> (updated 19 December 2025: the two parts of the requirement, the groups that do not have to meet it, the routes it names)</li>
<li><a href="{ENG_EX}" rel="noopener">Prove your knowledge of English: who does not need to, GOV.UK</a> (work visas, nationalities)</li>
<li><a href="{ILR_GOV}" rel="noopener">Indefinite leave to remain, GOV.UK</a> (the ways of settling; no mention of the test)</li>
</ul>"""
    page("life-in-the-uk-test-for-ilr/", "Life in the UK Test for ILR: who needs it and when to take it | Life UK Coach",
         "Many adults aged 18 to 64 applying for indefinite leave to remain need a Life in the UK test pass. Who does not, and why one pass also covers citizenship.", body, head=ilr_head)

    # ----- "British citizenship test": the name people search for (added 3 Dec 2026, from three GOV.UK pages read that day) -----
    BCT_DAY = "3 December 2026"
    BCT_APPLY = "https://www.gov.uk/apply-citizenship-indefinite-leave-to-remain"
    bct_seen = set()
    bct_qs = []
    for x in free:
        if x["ch"] not in bct_seen:
            bct_seen.add(x["ch"])
            bct_qs.append(x)
    bct_qs.sort(key=lambda x: x["ch"])
    bct_faq = [
        ("What is the British citizenship test called?", f"Its official name is the Life in the UK Test. GOV.UK says: \"You may need to take the test as part of your application for British citizenship or settlement in the UK.\" Read on {BCT_DAY}."),
        ("How many questions are in the British citizenship test?", "GOV.UK says you have 45 minutes to answer 24 questions, and you must score 75% or more to pass. By our sum, 75% of 24 is 18."),
        ("How much does the British citizenship test cost?", "GOV.UK says the Life in the UK Test costs £50, and that if you fail you can rebook as many times as you need but have to pay each time. The fee to apply for citizenship is separate and much larger."),
        ("What do I study for the British citizenship test?", "GOV.UK says you will only be tested on information from the official Guide for New Residents, and that you should study it to prepare."),
        ("Is the British citizenship test the same as the English test?", "No. GOV.UK's page for people applying for citizenship lists proving your knowledge of English, Welsh or Scottish Gaelic and passing the Life in the UK test as two separate things."),
        ("Do I take the test again if I passed it for settlement?", "GOV.UK says no. Its list of people who do not need to take the test includes those who have passed it before, with the example of someone applying to become a citizen who already passed it as part of a settlement application."),
    ]
    bct_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in bct_faq]}
    bct_head = '<script type="application/ld+json">' + json.dumps(bct_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>British citizenship test: what it is, what is in it, and free practice</h1>
<p class="lead">The test people call the British citizenship test, or the UK citizenship test, is the Life in the UK Test. This page sets out what GOV.UK says about it, with five questions to try. Read on GOV.UK on {BCT_DAY}.</p>
<p class="note"><b>The short answer.</b> 24 questions, 45 minutes, 75% or more to pass, £50 a try. You are only tested on the official handbook. You book it yourself on GOV.UK, and you pass it before you send your citizenship application.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test now</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government and these are not the real test questions.</p>
<h2>One test, several names</h2>
<p>GOV.UK calls it the Life in the UK Test. Its guide says: "You may need to take the test as part of your application for British citizenship or settlement in the UK."</p>
<p>GOV.UK's page for people applying for citizenship who already have indefinite leave to remain lists what you must also do. One line is that you must "have passed the life in the UK test".</p>
<h2>The test in numbers</h2>
<div class="scroll"><table>
<tr><th>What</th><th>What GOV.UK says</th></tr>
<tr><td>Questions</td><td>"You have 45 minutes to answer 24 questions"</td></tr>
<tr><td>To pass</td><td>"You must score 75% or more to pass the test." By our sum that is 18 right out of 24.</td></tr>
<tr><td>Price</td><td>"It costs £50."</td></tr>
<tr><td>Booking</td><td>"You must book your test online at least 3 days in advance."</td></tr>
<tr><td>Where</td><td>"There are over 30 test centres in the UK. You can choose where to take your test when you book."</td></tr>
<tr><td>If you fail</td><td>"You can rebook the test as many times as you need. You'll have to pay each time."</td></tr>
</table></div>
<p><a href="../life-in-the-uk-test-pass-mark/">Pass mark and number of questions</a> · <a href="../how-to-book-the-life-in-the-uk-test/">How to book, step by step</a> · <a href="../life-in-the-uk-test-centres/">Test centres</a></p>
<h2>What the questions are about</h2>
<p>GOV.UK says the questions are "about British traditions and customs", and: "You'll only be tested on information from the official Guide for New Residents. You should study it to prepare for the test."</p>
<p>That handbook has five chapters. Our practice questions follow the same five:</p>
<ul>
""" + "\n".join(f"<li>{e(CHAPTERS[c][1])}</li>" for c in sorted(CHAPTERS)) + f"""
</ul>
<p><a href="../life-in-the-uk-test-book/">Which book you need</a></p>
<h2>Try five questions</h2>
<p>One from each chapter, written by us from the topics of the handbook. Choose your answer, then open "Show the answer".</p>
{plain_list(bct_qs, "../")}
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Do a full test: 24 questions, 45 minutes</a></p>
<p><a href="../life-in-the-uk-test-questions-and-answers/">More questions and answers from every chapter</a></p>
<h2>It is not the English test</h2>
<p>People applying for citizenship usually have two things to prove. GOV.UK's citizenship page lists them one after the other: you must "prove your knowledge of English, Welsh or Scottish Gaelic" and you must "have passed the life in the UK test". They are two separate lines on its list.</p>
<h2>Who does not need to take it</h2>
<p>GOV.UK says: "You do not need to take the test if you:"</p>
<ul>
<li>"are under 18"</li>
<li>"are 65 or over"</li>
<li>"have passed it before"</li>
<li>"have a long-term physical or mental condition"</li>
</ul>
<p>So if you passed it when you applied to settle, you do not take it again for citizenship. <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test and who does not, in full</a>.</p>
<h2>Pass it before you apply</h2>
<p>When you pass you get a unique reference number. GOV.UK says: "You'll need this number to complete your citizenship or settlement application." The application fee is many times the price of the test, so it is worth having the pass in hand first. <a href="../british-citizenship-cost/">What British citizenship costs in total</a>.</p>
{pack_box("../")}
<h2>What the official pages do not say</h2>
<ul>
<li>GOV.UK's guide does not use the name "British citizenship test". That is what people call it. The official name is the Life in the UK Test.</li>
<li>GOV.UK gives the pass mark as 75%. It does not give a number of right answers: 18 out of 24 is our own sum.</li>
<li>GOV.UK publishes no pass rate in its guide, and we quote none.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in bct_faq) + f"""
<p><a href="../how-the-life-in-the-uk-test-works/">How the test works, step by step</a> · <a href="../how-hard-is-the-life-in-the-uk-test/">How hard is the test?</a> · <a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {BCT_DAY}.</p>
<ul>
<li><a href="{GOV}" rel="noopener">Life in the UK Test: book the test, GOV.UK</a> (what the test is for, the £50 fee, booking 3 days ahead, the handbook, who does not need to take it)</li>
<li><a href="{GOV}/what-happens-test" rel="noopener">What happens at the test, GOV.UK</a> (24 questions in 45 minutes, the 75% pass mark, the unique reference number, failing)</li>
<li><a href="{BCT_APPLY}" rel="noopener">Apply for citizenship if you have indefinite leave to remain or 'settled status', GOV.UK</a> (the list of what you must also do, with English and the test as separate lines)</li>
</ul>"""
    page("british-citizenship-test/", "British Citizenship Test: what it is, questions and free practice | Life UK Coach",
         "The British citizenship test is the Life in the UK Test: 24 questions, 45 minutes, 75% to pass, £50. What GOV.UK says, five questions to try and free tests.", body, head=bct_head)

    # ----- The test fee (added 3 Dec 2026, from all three parts of GOV.UK's guide read that day) -----
    FEE_DAY = "3 December 2026"
    fee_faq = [
        ("How much is the Life in the UK test?", f"GOV.UK says: \"You must book your test online at least 3 days in advance. It costs £50.\" Read on {FEE_DAY}."),
        ("How do I pay the Life in the UK test fee?", "You pay when you book online. GOV.UK lists a debit or credit card among the three things you need to book a test, with an email address and an accepted form of ID."),
        ("Do I pay again if I fail?", "Yes. GOV.UK says: \"You can rebook the test as many times as you need. You'll have to pay each time.\""),
        ("Can I get the £50 back?", "GOV.UK says you get a refund if you cancel at least 3 days (72 hours) before the test, and that you can ask for one if the test centre cancels the test. It says you cannot ask for a refund if you brought the wrong ID, were ill, were late, did not bring the right documents or refused to have your photo taken."),
        ("How long do I have to ask for a refund?", "GOV.UK says you must ask for a refund within 3 months of the test date, and that the fee is refunded to the card you used to book the test."),
        ("Is the test fee part of the citizenship fee?", "No. The £50 is paid to book the test. The fee to apply for citizenship is separate and much larger."),
    ]
    fee_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in fee_faq]}
    fee_head = '<script type="application/ld+json">' + json.dumps(fee_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Life in the UK test fee: what it costs, how you pay and when you get it back</h1>
<p class="lead">The Life in the UK test costs £50 each time you book it. This page sets out what GOV.UK says about paying, paying again after a fail, and refunds. Read on GOV.UK on {FEE_DAY}.</p>
<p class="note"><b>The short answer.</b> £50 for every booking, paid by debit or credit card when you book on GOV.UK. A second try is another £50. You get the money back if you cancel at least 3 days (72 hours) before the test.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Check you are ready: free practice test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government and we do not take bookings. The test is booked only on GOV.UK.</p>
<h2>The price</h2>
<p>GOV.UK says: "You must book your test online at least 3 days in advance. It costs £50."</p>
<p>GOV.UK gives one price. Its guide lists no cheaper price for a second try, for people over a certain age or for any test centre.</p>
<h2>How you pay</h2>
<p>You pay when you book. GOV.UK says you need all of the following to book a test:</p>
<ul>
<li>"email address"</li>
<li>"debit or credit card"</li>
<li>"an accepted form of ID"</li>
</ul>
<p>GOV.UK also says: "This is the only official government service for booking the Life in the UK Test." If another website asks you for more than £50 to book the test for you, that is not GOV.UK's price. <a href="../how-to-book-the-life-in-the-uk-test/">How to book, step by step</a>.</p>
<h2>What it costs if you fail</h2>
<p>GOV.UK says: "You can rebook the test as many times as you need. You'll have to pay each time."</p>
<div class="scroll"><table>
<tr><th>Tries</th><th>What you have paid (our sum, at £50 a booking)</th></tr>
<tr><td>1</td><td>£50</td></tr>
<tr><td>2</td><td>£100</td></tr>
<tr><td>3</td><td>£150</td></tr>
<tr><td>4</td><td>£200</td></tr>
</table></div>
<p>You must score 75% or more to pass. <a href="../life-in-the-uk-test-pass-mark/">Pass mark and number of questions</a> · <a href="../what-happens-if-you-fail-the-life-in-the-uk-test/">What happens if you fail?</a></p>
<h2>Do not pay twice: practise first</h2>
<p>The cheapest test is the one you pass first time. Our free tests have 24 questions and a 45 minute timer, like the real one. If you are not passing them comfortably, you are not ready to spend £50.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>When you get the £50 back</h2>
<div class="scroll"><table>
<tr><th>What happened</th><th>What GOV.UK says</th></tr>
<tr><td>You cancel at least 3 days before</td><td>"You'll get a refund if you cancel your test at least 3 days (72 hours) before you're due to take the test."</td></tr>
<tr><td>You cancel or move the test within 3 days</td><td>"You will not get a refund if you cancel or rearrange within 3 days of your test."</td></tr>
<tr><td>The test centre cancels</td><td>"You can ask for a refund if the test centre cancels the test."</td></tr>
<tr><td>Wrong ID, or you refuse the photo</td><td>"You will not be able to take the test and you will not get a refund if you do not bring the correct ID or if you refuse to have your photo taken."</td></tr>
<tr><td>You were ill or late</td><td>Both are on GOV.UK's list of cases where you cannot ask for a refund.</td></tr>
<tr><td>You failed</td><td>GOV.UK lists no refund for failing. It says you pay each time you rebook.</td></tr>
</table></div>
<h3>How the refund reaches you</h3>
<p>For a test you cancelled in time, GOV.UK says: "the £50 fee will be refunded to the card you used to book the test. You do not need to contact UK Visas and Immigration." You cancel by signing in to your Life in the UK account, choosing "Confirmed tests" and then "Cancel tests".</p>
<p>For a refund you have to ask for, GOV.UK says: "You must ask for a refund within 3 months of the test date." You ask PSI, the company named on GOV.UK's page. Its contact details are on <a href="{GOV}/cancellations-refunds-complaints" rel="noopener">GOV.UK's page on cancellations, refunds and complaints</a>.</p>
<h2>Other costs to plan for</h2>
<ul>
<li><b>The handbook.</b> GOV.UK says you are only tested on the official Guide for New Residents, which you buy separately. <a href="../life-in-the-uk-test-book/">Which book you need</a>.</li>
<li><b>The application itself.</b> The fee to apply for citizenship or to settle is separate from the test fee and much larger. <a href="../british-citizenship-cost/">What British citizenship costs in total</a>.</li>
<li><b>Getting there.</b> GOV.UK says there are over 30 test centres in the UK and you choose one when you book. <a href="../life-in-the-uk-test-centres/">Test centres: how to find and choose one</a>.</li>
</ul>
<h2>What the official pages do not say</h2>
<ul>
<li>GOV.UK's guide does not say how many days a refund takes to reach your card.</li>
<li>It lists no reduced fee and no fee waiver for the test.</li>
<li>It does not say whether the price will change. On {FEE_DAY} it said £50.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in fee_faq) + f"""
<p><a href="../how-the-life-in-the-uk-test-works/">How the test works, step by step</a> · <a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day</a> · <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test, and who does not</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {FEE_DAY}.</p>
<ul>
<li><a href="{GOV}" rel="noopener">Life in the UK Test: book the test, GOV.UK</a> (the £50 fee, booking 3 days ahead, what you need to book)</li>
<li><a href="{GOV}/what-happens-test" rel="noopener">What happens at the test, GOV.UK</a> (the pass mark, no refund for the wrong ID, paying each time you rebook)</li>
<li><a href="{GOV}/cancellations-refunds-complaints" rel="noopener">Cancellations, refunds and complaints, GOV.UK</a> (when you get a refund, when you cannot ask for one, the 3 month limit)</li>
</ul>"""
    page("life-in-the-uk-test-fee/", "Life in the UK Test Fee: £50, how you pay, retakes and refunds | Life UK Coach",
         "The Life in the UK test costs £50 each time you book. How you pay, what a second try costs, and when GOV.UK says you get a refund and when you do not.", body, head=fee_head)

    # ----- British citizenship requirements (added 3 Dec 2026, from five GOV.UK pages read that day) -----
    REQ_DAY = "3 December 2026"
    REQ_ILR = "https://www.gov.uk/apply-citizenship-indefinite-leave-to-remain"
    REQ_SPOUSE = "https://www.gov.uk/apply-citizenship-spouse"
    req_faq = [
        ("What are the requirements for British citizenship?", f"For an adult with indefinite leave to remain or settled status, GOV.UK lists: 5 years living in the UK, 12 months with that status, being over 18, proving your knowledge of English, Welsh or Scottish Gaelic, having passed the Life in the UK test, intending to continue living in the UK and being of good character. Read on {REQ_DAY}."),
        ("How long must I live in the UK before I can apply?", "GOV.UK says you can apply if you have lived in the UK for 5 years and have had indefinite leave to remain, settled status or indefinite leave to enter for 12 months. If you are married to, or in a civil partnership with, a British citizen it says at least 3 years."),
        ("How many days can I spend outside the UK?", "On the 5 year route GOV.UK gives a limit of 450 days outside the UK during the 5 years before your application and 90 days in the last 12 months. On the route for the husband, wife or civil partner of a British citizen it gives 270 days during the 3 years and 90 days in the last 12 months."),
        ("Do I need the Life in the UK test for citizenship?", "Yes, for most adults. Both of GOV.UK's main routes list having passed the Life in the UK test. GOV.UK's guide to the test says you do not take it if you are under 18, 65 or over, have passed it before, or have a long-term physical or mental condition."),
        ("Do I need an English test as well?", "They are separate requirements. GOV.UK says you can prove your English with a qualification at B1, B2, C1 or C2 level, or a degree taught or researched in English. People aged 65 or over, people with a long-term condition and citizens of some countries do not have to."),
        ("How much does it cost to apply?", f"On {REQ_DAY} GOV.UK said: \"It costs £1,839 (£1,709 to apply and a £130 citizenship ceremony fee).\" The Life in the UK test is £50 for each booking on top."),
    ]
    req_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in req_faq]}
    req_head = '<script type="application/ld+json">' + json.dumps(req_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>British citizenship requirements: the full list, and the one you can practise for today</h1>
<p class="lead">What GOV.UK says an adult must show to become a British citizen: how long you have lived here, days abroad, English, the Life in the UK test and good character. Read on GOV.UK on {REQ_DAY}.</p>
<p class="note"><b>The short answer.</b> Most adults need 5 years living in the UK, 12 months with indefinite leave to remain or settled status, proof of English, a pass in the Life in the UK test and good character. If you are married to a British citizen it is 3 years and you do not wait the 12 months.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Start on the test now: free practice test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government. Your own case may be different: check GOV.UK or a regulated immigration adviser before you apply, because the application fee is not small.</p>
<h2>The two main routes for adults, side by side</h2>
<div class="scroll"><table>
<tr><th>Requirement</th><th>You have indefinite leave to remain or settled status</th><th>You are married to, or the civil partner of, a British citizen</th></tr>
<tr><td>Age</td><td>Over 18</td><td>18 or over</td></tr>
<tr><td>Time living in the UK</td><td>5 years</td><td>At least 3 years before the date of your application</td></tr>
<tr><td>Time since settling</td><td>12 months with indefinite leave to remain, settled status or indefinite leave to enter</td><td>GOV.UK says: "You do not need to wait 12 months to apply if you're married to a British citizen."</td></tr>
<tr><td>Where you were at the start</td><td>In the UK exactly 5 years before the day the Home Office receives your application</td><td>In the UK exactly 3 years before that day</td></tr>
<tr><td>Most days outside the UK, whole period</td><td>450 days in the 5 years</td><td>270 days in the 3 years</td></tr>
<tr><td>Most days outside the UK, last 12 months</td><td>90 days</td><td>90 days</td></tr>
<tr><td>English</td><td>"prove your knowledge of English, Welsh or Scottish Gaelic"</td><td>The same</td></tr>
<tr><td>Life in the UK test</td><td>"have passed the life in the UK test"</td><td>"show you've passed the life in the UK test"</td></tr>
<tr><td>Character</td><td>"be of good character"</td><td>"be of good character"</td></tr>
<tr><td>Fee</td><td>£1,839</td><td>£1,839</td></tr>
</table></div>
<p>Married to a British citizen? <a href="../british-citizenship-by-marriage/">British citizenship by marriage, step by step</a>.</p>
<p>Ready to apply? <a href="../british-citizenship-application/">The British citizenship application, step by step</a>.</p>
<p>The 5 year route also lists that you "intend to continue living in the UK". Both pages say: "You also should not have broken any UK immigration laws."</p>
<h2>1. Time in the UK</h2>
<p>GOV.UK says: "You can apply for citizenship if you've lived in the UK for 5 years and have had one of the following for 12 months": indefinite leave to remain, settled status or indefinite leave to enter.</p>
<p>You must also "prove you were in the UK exactly 5 years before the day the Home Office receives your application". So the day you send the application matters. If you were abroad on that date 5 years ago, pick another day to apply.</p>
<h2>2. Days outside the UK</h2>
<p>GOV.UK's limits on the 5 year route are "more than 450 days outside the UK during the 5 years before your application" and "more than 90 days outside the UK in the last 12 months". On the route for a husband, wife or civil partner the first figure is 270 days during the 3 years.</p>
<p>Count your trips from your passport stamps and tickets before you pay. GOV.UK's pages do not say here what happens if you are a few days over.</p>
<h2>3. English</h2>
<p>GOV.UK says you can prove your knowledge of English by having "an English qualification at B1, B2, C1 or C2 level" or "a degree taught or researched in English". It warns: "Your citizenship or settlement application will be refused if you send the wrong qualifications."</p>
<p>You do not have to prove it if you are "aged 65 or over" or "unable to, because of a long-term physical or mental condition". Citizens of some countries do not have to either: GOV.UK's list includes Australia, Canada, New Zealand, the USA and, for citizenship only, Ireland. <a href="https://www.gov.uk/english-language/exemptions" rel="noopener">The full list is on GOV.UK</a>.</p>
<h2>4. The Life in the UK test</h2>
<p>This is the requirement you can get out of the way first, and the one you can practise for at home. It is 24 questions in 45 minutes, you need 75% to pass, and it costs £50 each time you book. GOV.UK gives no end date for a pass, so you can take it months before you apply.</p>
<p>English and the test are separate lines on GOV.UK's list. Passing one does not count for the other. <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test, and who does not</a> · <a href="../british-citizenship-test/">The British citizenship test, in short</a></p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>5. Good character</h2>
<p>Both routes list "be of good character", and both say you "should not have broken any UK immigration laws". The page for people with indefinite leave adds: "If you have indefinite leave to enter or remain, the Home Office will not usually check if you broke any immigration laws before then."</p>
<p>The pages we read do not set out what counts as good character. The Home Office publishes separate guidance on it. If you have a conviction, a caution, unpaid tax or a past problem with your visa, get advice before you pay the fee.</p>
<h2>6. The fee, and the ceremony</h2>
<p>GOV.UK says: "It costs £1,839 (£1,709 to apply and a £130 citizenship ceremony fee)." <a href="../british-citizenship-cost/">Every cost added up in one table</a>.</p>
<p>After a yes you go to a citizenship ceremony. GOV.UK says: "You must attend a citizenship ceremony within 3 months of receiving your invitation from the Home Office."</p>
<h2>Other ways to become British</h2>
<p>GOV.UK's "Check if you can become a British citizen" page lists other routes, each with its own rules: being born in the UK (which does not give citizenship by itself), having a British parent, being an Irish citizen who has lived in the UK for 5 years, having settled or pre-settled status under the EU Settlement Scheme, the Windrush Scheme, and several more. Children are registered, not naturalised, and the rules above are for adults.</p>
<h2>A checklist before you apply</h2>
<ol>
<li>Find the date you got indefinite leave to remain or settled status, and add 12 months (unless you are married to a British citizen).</li>
<li>Check where you were exactly 5 years (or 3 years) before the day you plan to apply.</li>
<li>Add up your days outside the UK for the whole period and for the last 12 months.</li>
<li>Find your English certificate or degree, or check you are on the list of people who do not need one.</li>
<li>Pass the Life in the UK test and keep the unique reference number. <a href="../life-in-the-uk-test-result/">Your result, and how long a pass lasts</a>.</li>
<li>Have the fee ready.</li>
</ol>
<h2>What the official pages do not say</h2>
<ul>
<li>The pages we read do not define good character.</li>
<li>They do not say what happens if your days abroad are slightly over a limit.</li>
<li>They do not promise how long a decision takes for any one person.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in req_faq) + f"""
<p><a href="../british-citizenship-cost/">What British citizenship costs in total</a> · <a href="../how-to-book-the-life-in-the-uk-test/">How to book the test</a> · <a href="../life-in-the-uk-test-for-ilr/">The test for indefinite leave to remain (ILR)</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {REQ_DAY}.</p>
<ul>
<li><a href="{REQ_ILR}" rel="noopener">Apply for citizenship if you have indefinite leave to remain or 'settled status', GOV.UK</a> (5 years, 12 months, the list of what you must also do, 450 and 90 days, the fee)</li>
<li><a href="{REQ_SPOUSE}" rel="noopener">Apply for citizenship if your spouse is a British citizen, GOV.UK</a> (3 years, 270 and 90 days)</li>
<li><a href="https://www.gov.uk/british-citizenship" rel="noopener">Check if you can become a British citizen, GOV.UK</a> (the other routes)</li>
<li><a href="https://www.gov.uk/english-language" rel="noopener">Prove your knowledge of English for citizenship and settling, GOV.UK</a>, with its page on exemptions</li>
<li><a href="https://www.gov.uk/citizenship-ceremonies" rel="noopener">Citizenship ceremonies, GOV.UK</a> (the 3 month limit)</li>
<li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the test in numbers and who does not take it, read earlier the same day)</li>
</ul>"""
    page("british-citizenship-requirements/", "British Citizenship Requirements: the full list for 2027 | Life UK Coach",
         "British citizenship requirements for adults: 5 years in the UK (3 if married to a British citizen), days abroad, English, the Life in the UK test and good character.", body, head=req_head)

    # ----- The English test for citizenship and ILR (added 3 Dec 2026, from five GOV.UK pages read that day) -----
    ENG_DAY = "3 December 2026"
    ENG = "https://www.gov.uk/english-language"
    ENG_SELT = "https://www.gov.uk/guidance/prove-your-english-language-abilities-with-a-secure-english-language-test-selt"
    eng_faq = [
        ("What English test do I need for British citizenship?", f"GOV.UK says you can prove your knowledge of English with an English qualification at B1, B2, C1 or C2 level, or with a degree taught or researched in English. A test must be a Secure English Language Test (SELT) from an approved provider. For citizenship and settlement, GOV.UK says the test assesses your speaking and listening. Read on {ENG_DAY}."),
        ("Is the English test the same as the Life in the UK test?", "No. They are two separate requirements. The Life in the UK test is 24 questions about British life and history. The English requirement is a language qualification or a degree. Most adults applying for citizenship or to settle need both."),
        ("What level of English do I need for ILR?", "GOV.UK's guide to proving your knowledge of English for citizenship and settling gives the same levels for both: B1, B2, C1 or C2. B1 is the lowest level on that list."),
        ("Who does not need to prove their English?", "GOV.UK says you do not need to if you are aged 65 or over, or unable to because of a long-term physical or mental condition. Nationals of 19 countries and territories on GOV.UK's list, such as Australia, Canada, Jamaica, New Zealand and the USA, do not need to either. Ireland is on the list for citizenship only."),
        ("Can I use GCSE English or an A level?", "No. GOV.UK says: \"You cannot use other qualifications, for example GCSEs, A levels or National Vocational Qualifications (NVQs).\""),
        ("My English test certificate has run out. Can I still use it for citizenship?", "GOV.UK says you can use a B1, B2, C1 or C2 level qualification that has run out if you are applying for citizenship and it was accepted when you settled in the UK. It says you do not need to take another test."),
        ("I used an English test for ILR. Do I need another one for citizenship?", "GOV.UK says a B1, B2, C1 or C2 level qualification that was accepted when you settled in the UK can be used again for citizenship, even if it has run out and even if the test is no longer on the current list."),
    ]
    eng_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in eng_faq]}
    eng_head = '<script type="application/ld+json">' + json.dumps(eng_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>The English test for British citizenship and ILR: what you need, and who does not need one</h1>
<p class="lead">How GOV.UK says you prove your English when you apply for citizenship or to settle (indefinite leave to remain): the level, the approved tests, degrees, and who is let off. Read on GOV.UK on {ENG_DAY}.</p>
<p class="note"><b>The short answer.</b> You need an English qualification at level B1 or higher from an approved test provider, or a degree taught or researched in English. It tests speaking and listening. It is a separate requirement from the Life in the UK test: most adults need both.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Practise for the other test: free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government and we do not run English tests. GOV.UK warns: "Your citizenship or settlement application will be refused if you send the wrong qualifications." Check GOV.UK before you book anything.</p>
<h2>Two tests, not one</h2>
<div class="scroll"><table>
<tr><th></th><th>The English requirement</th><th>The Life in the UK test</th></tr>
<tr><td>What it checks</td><td>Speaking and listening in English</td><td>What you know about British life, history and law</td></tr>
<tr><td>How you pass it</td><td>A qualification at B1, B2, C1 or C2 level, or a degree taught or researched in English</td><td>24 questions in 45 minutes, 75% to pass</td></tr>
<tr><td>Who runs it</td><td>Approved test providers. In the UK GOV.UK lists four.</td><td>Booked only on GOV.UK, £50 each time</td></tr>
<tr><td>Let off at 65 or over</td><td>Yes</td><td>Yes</td></tr>
<tr><td>Let off because of your nationality</td><td>Yes, for 19 countries and territories</td><td>No country is on GOV.UK's list</td></tr>
<tr><td>Where to practise</td><td>With the test provider you choose</td><td><a href="../life-in-the-uk-practice-test-1/">Here, free</a></td></tr>
</table></div>
<p>GOV.UK says you might need to prove your knowledge of English "if you're 18 or over and applying for citizenship or to settle in the UK (known as 'indefinite leave to remain')". Passing one test does not count for the other.</p>
<h2>Way 1: an approved English test at B1 or higher</h2>
<p>GOV.UK says: "You can prove your knowledge of English by passing a Secure English Language Test (SELT) with an approved provider." You need "a certificate to prove you have the qualification, or be able to view your results online".</p>
<p>For citizenship and for settlement, GOV.UK says you take "a test that assesses your speaking and listening abilities". Reading and writing tests are for other visas, such as Skilled Worker and Student.</p>
<h3>The providers GOV.UK lists for a test taken in the UK</h3>
<div class="scroll"><table>
<tr><th>Provider</th><th>The test names GOV.UK says to look for</th></tr>
<tr><td>IELTS SELT Consortium</td><td>"IELTS for UKVI" or "IELTS Life Skills"</td></tr>
<tr><td>LANGUAGECERT</td><td>"LANGUAGECERT International ESOL SELT", "LANGUAGECERT Academic SELT" or "LANGUAGECERT General SELT"</td></tr>
<tr><td>Pearson</td><td>"PTE Academic UKVI" or "PTE Home"</td></tr>
<tr><td>Trinity College London</td><td>"Secure English Language Tests for UKVI": Integrated Skills in English (ISE) or Graded Examinations in Spoken English (GESE)</td></tr>
</table></div>
<p>Outside the UK the list is IELTS SELT Consortium, LANGUAGECERT, Pearson and PSI Services (UK) Ltd. GOV.UK says: "It is for you to decide which test to take."</p>
<p>Not every test from these providers is at the right level or tests the right skills. GOV.UK publishes a list of approved tests with the level of each. Check that the exact test you book is on that list, at B1 or higher, for speaking and listening. <a href="{ENG_SELT}" rel="noopener">The lists are on GOV.UK</a>.</p>
<h3>What does not count</h3>
<p>GOV.UK says: "You cannot use other qualifications, for example GCSEs, A levels or National Vocational Qualifications (NVQs)." An ESOL qualification counts only if it is on the list of approved tests.</p>
<h3>Booking, in GOV.UK's words</h3>
<ul>
<li>"You should be able to take a test within 28 days of booking, but it may not always be at the location nearest to you."</li>
<li>"The details used to book your test must be the same as on your passport or other identity document."</li>
<li>If you book through another company, check "their fees are the same as, or lower than, the price on the test provider's website".</li>
</ul>
<p>The price is set by each provider. GOV.UK's pages give no fee, so we print none.</p>
<h2>Way 2: a degree taught or researched in English</h2>
<p>GOV.UK says the degree "must be academic. You cannot use a vocational degree as proof." You need your degree certificate.</p>
<ul>
<li><b>From a UK institution:</b> it counts if it was "taught or researched in English" and "awarded by a UK institution, even if you studied outside the UK".</li>
<li><b>From an institution outside the UK:</b> GOV.UK says "you'll need to apply for an assessment from Ecctis", which confirms that the degree is equal to a UK bachelor's degree or higher and was taught in English.</li>
<li><b>Lost certificate, or not graduated yet:</b> GOV.UK accepts an official transcript, or an official letter from your university with your name, your degree and the date it was or will be awarded.</li>
</ul>
<h2>Who does not need to prove their English</h2>
<p>GOV.UK says you do not need to if you are "aged 65 or over" or "unable to, because of a long-term physical or mental condition". For a condition you send an exemption form completed by a doctor. It is the same form used for the Life in the UK test.</p>
<h3>The 19 nationalities on GOV.UK's list</h3>
<p>Antigua and Barbuda, Australia, The Bahamas, Barbados, Belize, the British overseas territories, Canada, Dominica, Grenada, Guyana, Jamaica, Ireland (for citizenship only), Malta, New Zealand, St Kitts and Nevis, St Lucia, St Vincent and the Grenadines, Trinidad and Tobago, and the USA.</p>
<p>GOV.UK adds: "If you're from a country that's not on the list you'll need to prove your knowledge of English, even if English is an official language." So people from countries such as India, Nigeria, Pakistan, Ghana and South Africa still need a test or a degree, unless one of the other reasons on this page applies.</p>
<p><b>This list does not cover the Life in the UK test.</b> A citizen of Australia or the USA may have nothing to do for English and still has the test to pass. <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test, and who does not</a>.</p>
<h3>Extra cases when you apply to settle (ILR)</h3>
<p>GOV.UK says you do not need to prove your English again if you are applying to settle using one of these visas, "because you proved your knowledge of English when you applied for your current visa": Skilled Worker, T2 or tier 2; Representative of an Overseas Business; Minister of Religion (T2); International Sportsperson; Innovator Founder; International Agreement (Temporary Work); Domestic Worker in a Private Household; Scale-up Worker.</p>
<p>It also lists other people applying to settle who do not need to, including a refugee living in the UK, someone with humanitarian protection or discretionary leave, a victim of domestic violence who is the partner of a British citizen or settled person, and the partner of a British citizen or settled person who has died. <a href="{ENG}/exemptions" rel="noopener">The full list is on GOV.UK</a>.</p>
<p>These extra cases are for settling. For citizenship GOV.UK says: "You must have a relevant English qualification when you're applying to become a British citizen." And: "If you were exempt when you were granted settlement, you'll need to submit an exemption form again when you're applying for citizenship."</p>
<h2>If your English certificate has run out</h2>
<p>GOV.UK says: "Some recognised test qualifications only last for 2 years." A test result must normally "have been awarded in the two years before the date of your application". There are two ways an older one still counts.</p>
<div class="scroll"><table>
<tr><th>You are applying</th><th>You can use a B1, B2, C1 or C2 qualification that has run out if</th></tr>
<tr><td>For citizenship</td><td>"it was accepted when you settled in the UK". GOV.UK adds: "It does not matter if the test you took is not on the current list of recognised tests. You do not need to take another test."</td></tr>
<tr><td>To settle (ILR)</td><td>"it's on the current list of recognised tests" and "it was accepted for another UK immigration application, for example when you got permission to enter"</td></tr>
</table></div>
<p>So if your B1 test was accepted when you settled, GOV.UK says you do not sit another one for citizenship. Keep the certificate or the reference number.</p>
<h2>The other half: the Life in the UK test</h2>
<p>Once English is settled, the Life in the UK test is the part you can practise for at home. It is 24 questions in 45 minutes and you need 75% to pass. It costs £50 each time you book, so it pays to be ready first.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>What the official pages do not say</h2>
<ul>
<li>The pages we read give no price for an English test. Each provider sets its own.</li>
<li>The guide for citizenship and settling does not name the one test to take. It says the choice is yours, from the approved list.</li>
<li>They do not say how long a provider takes to give you a result.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in eng_faq) + f"""
<p><a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="../life-in-the-uk-test-for-ilr/">The test for indefinite leave to remain (ILR)</a> · <a href="../british-citizenship-cost/">What British citizenship costs in total</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {ENG_DAY}.</p>
<ul>
<li><a href="{ENG}" rel="noopener">Prove your knowledge of English for citizenship and settling, GOV.UK</a> (who must prove it, the two ways, the warning about wrong qualifications)</li>
<li><a href="{ENG}/approved-english-language-qualifications" rel="noopener">Proving your knowledge of English with a test, GOV.UK</a> (approved tests only, GCSEs and A levels not accepted, qualifications that have run out)</li>
<li><a href="{ENG}/degrees-in-english" rel="noopener">If your degree was taught or researched in English, GOV.UK</a> (UK and overseas degrees, Ecctis, lost certificates)</li>
<li><a href="{ENG}/exemptions" rel="noopener">Who does not need to prove their knowledge of English, GOV.UK</a> (age, conditions, the list of nationalities, the visas and other cases for settling)</li>
<li><a href="{ENG_SELT}" rel="noopener">Prove your English language abilities with a secure English language test (SELT), GOV.UK</a> (last updated 2 December 2026: speaking and listening for citizenship and settlement, the providers and test names, booking)</li>
<li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the test in numbers, read earlier the same day)</li>
</ul>"""
    page("english-test-for-british-citizenship/", "English Test for British Citizenship and ILR: B1 level, approved tests, who is exempt | Life UK Coach",
         "The English test for British citizenship and ILR: B1 level speaking and listening, the approved test providers, degrees, the 19 exempt nationalities, and old certificates.", body, head=eng_head)

    # ----- Dual citizenship (added 3 Dec 2026, from four GOV.UK pages read that day) -----
    DUAL_DAY = "3 December 2026"
    DUAL = "https://www.gov.uk/dual-citizenship"
    DUAL_COE = "https://www.gov.uk/right-of-abode/apply-for-a-certificate-of-entitlement"
    DUAL_REN = "https://www.gov.uk/renounce-british-nationality"
    dual_faq = [
        ("Does the UK allow dual citizenship?", f"Yes. GOV.UK says: \"Dual citizenship (also known as dual nationality) is allowed in the UK. This means you can be a British citizen and also a citizen of other countries.\" Read on {DUAL_DAY}."),
        ("Do I have to apply for dual citizenship in the UK?", "No. GOV.UK says: \"You do not need to apply for dual citizenship.\" There is no separate form. You become a dual citizen by holding British citizenship and another citizenship at the same time."),
        ("Will I lose my other nationality if I become British?", "The UK does not ask you to give it up. Whether you keep it depends on the other country's law. GOV.UK says: \"Many countries do not accept dual citizenship.\" It tells you to check with that country's consulate or embassy in the UK."),
        ("Do I need to pass the Life in the UK test to become a dual citizen?", "If you become British by applying as an adult, the Life in the UK test is one of the usual requirements, whether or not you keep another nationality. People aged 65 or over and people with certain long-term conditions do not take it."),
        ("Can a dual citizen travel to the UK on their other passport?", "GOV.UK says a dual national can travel to the UK using a valid UK passport or Irish passport, or a certificate of entitlement. It also says: \"You cannot get an ETA if you're a British or Irish dual citizen.\" There is an exception for people who became British after settling under the EU Settlement Scheme."),
        ("How much is a certificate of entitlement?", f"GOV.UK says: \"It costs £589 to apply.\" Read on {DUAL_DAY}. You cannot hold one at the same time as a valid British passport."),
        ("Do I become British when I marry a British citizen?", "No. GOV.UK says: \"You do not automatically become a British citizen when you marry a person from the UK.\" You apply as the spouse of a British citizen."),
    ]
    dual_ld = {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in dual_faq]}
    dual_head = '<script type="application/ld+json">' + json.dumps(dual_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Dual citizenship in the UK: is it allowed, and how do you get it?</h1>
<p class="lead">What GOV.UK says about being British and a citizen of another country at the same time: whether it is allowed, how you become one, which passport to travel on, and what the UK cannot do for you abroad. Read on GOV.UK on {DUAL_DAY}.</p>
<p class="note"><b>The short answer.</b> Yes, the UK allows it, and there is nothing to apply for called "dual citizenship". You become a dual citizen by becoming British while keeping your other nationality, or the other way round. The question that matters is whether your <b>other</b> country allows it.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Becoming British? Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government. We cannot tell you what another country's law says: ask that country's embassy or consulate.</p>
<h2>What GOV.UK says, in four lines</h2>
<ul>
<li>"Dual citizenship (also known as dual nationality) is allowed in the UK."</li>
<li>"You do not need to apply for dual citizenship."</li>
<li>"You can apply for foreign citizenship and keep your British citizenship."</li>
<li>"Many countries do not accept dual citizenship."</li>
</ul>
<h2>The two ways people become dual citizens</h2>
<div class="scroll"><table>
<tr><th></th><th>You have another nationality and become British</th><th>You are British and take another nationality</th></tr>
<tr><td>What the UK asks</td><td>You meet the rules for British citizenship. The UK does not ask you to give up your other nationality.</td><td>Nothing. GOV.UK says you can apply for foreign citizenship and keep your British citizenship.</td></tr>
<tr><td>What to check first</td><td>Whether your first country lets you keep its citizenship when you take another</td><td>Whether the new country lets you keep your British citizenship</td></tr>
<tr><td>Who to ask</td><td colspan="2">That country's consulate or embassy in the UK. GOV.UK keeps <a href="https://www.gov.uk/government/publications/foreign-embassies-in-the-uk" rel="noopener">a list of foreign embassies in the UK</a>.</td></tr>
</table></div>
<p>We do not print a list of countries that allow or refuse dual citizenship. GOV.UK does not publish one, and other countries change their laws. A list copied from elsewhere could cost you a citizenship.</p>
<h2>If you are becoming British: what you still have to do</h2>
<p>Keeping your other nationality does not change the UK's requirements. For most adults who apply, they include time lived in the UK, good character, proof of English, and a pass in the Life in the UK test.</p>
<ul>
<li><a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a></li>
<li><a href="../english-test-for-british-citizenship/">The English test for citizenship</a></li>
<li><a href="../british-citizenship-cost/">What British citizenship costs in total</a></li>
</ul>
<p>The Life in the UK test is the part you can start on today. It is 24 questions in 45 minutes, you need 75% to pass, and it costs £50 each time you book.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>You may be British already</h2>
<p>GOV.UK says you may have British citizenship automatically if you were born in the UK or have a parent with British citizenship. It adds: "The Home Office does not hold records of everyone who has British citizenship automatically. Before you travel to the UK, it's your responsibility to check if you have British citizenship." <a href="https://www.gov.uk/check-british-citizenship" rel="noopener">Check if you have British citizenship on GOV.UK</a>.</p>
<h2>Travelling to the UK as a dual citizen</h2>
<p>This is where dual citizens are most often caught out. GOV.UK says that as a dual national you can travel to the UK using either:</p>
<ul>
<li>"a valid UK passport or Irish passport"</li>
<li>"a certificate of entitlement"</li>
</ul>
<p>It also says: "You cannot get an ETA if you're a British or Irish dual citizen." An ETA (electronic travel authorisation) is the £20 permission most visitors from Europe, the USA, Australia and Canada now need. So a British citizen cannot simply buy one for their other passport.</p>
<div class="scroll"><table>
<tr><th>What you hold</th><th>What GOV.UK says</th></tr>
<tr><td>A valid UK or Irish passport</td><td>You can travel to the UK on it.</td></tr>
<tr><td>A certificate of entitlement</td><td>You can travel to the UK with it. It costs £589 to apply and you cannot hold one at the same time as a valid British passport.</td></tr>
<tr><td>An expired UK passport, issued in 1989 or later, and a valid passport of a nationality that can get an ETA</td><td>Your carrier "may allow you to travel". The personal details on both must match. "It is the carrier's decision whether to allow you to travel."</td></tr>
<tr><td>British citizenship gained after settling under the EU Settlement Scheme</td><td>You can travel on a valid passport of your other nationality, or a national identity card from the EU, Norway, Iceland, Liechtenstein or Switzerland. View your eVisa and update your UKVI account first.</td></tr>
</table></div>
<p>If you had a UK passport before, GOV.UK says you can apply for an emergency travel document. <a href="{DUAL}" rel="noopener">The travel rules are on GOV.UK</a>: read them before you book a flight.</p>
<h3>The certificate of entitlement, in short</h3>
<ul>
<li>It proves your right of abode in the UK. GOV.UK says you can apply if "you're a British citizen with a foreign passport".</li>
<li>"It costs £589 to apply."</li>
<li>It is now a digital record that you see online through a UKVI account. GOV.UK says it "does not expire so you will not need to make another application when your passport expires".</li>
<li>A decision usually comes within 8 weeks if you apply in the UK, and within 3 weeks of your appointment if you apply from outside the UK.</li>
<li>The fee is not refunded if you are refused because you are not eligible or did not send enough evidence.</li>
</ul>
<p>A British passport is the other way to do the same job. Compare the two prices on GOV.UK before you choose. <a href="{DUAL_COE}" rel="noopener">Apply for a certificate of entitlement on GOV.UK</a>.</p>
<h2>What the UK cannot do for you abroad</h2>
<p>GOV.UK says: "As a dual national, you cannot get diplomatic help from the British government when you are in the other country where you hold citizenship." Its example: "if you hold both British and French citizenship you cannot get diplomatic help from the UK when you're in France."</p>
<h2>Marriage and children</h2>
<ul>
<li>"You do not automatically become a British citizen when you marry a person from the UK." You apply as the spouse of a British citizen.</li>
<li>"In some countries, a married person is automatically counted as having their partner's nationality."</li>
<li>"Children may also automatically have a parent's nationality even if they were born abroad."</li>
</ul>
<p>So a person can become a dual citizen without applying for anything. Ask the other country's consulate or high commission if you are not sure.</p>
<h2>If your other country does not allow it</h2>
<p>Some people give up British citizenship to take a citizenship that cannot be held with another. GOV.UK says you can only do this if you already have another citizenship or nationality, or are going to get one afterwards, and you must be 18 or over (unless you are under 18 and married). It warns: "Your right to live in the UK will be affected if you give up citizenship." <a href="{DUAL_REN}" rel="noopener">Giving up British citizenship, on GOV.UK</a>.</p>
<h2>What the official pages do not say</h2>
<ul>
<li>Which countries allow dual citizenship and which do not. GOV.UK sends you to each country's embassy.</li>
<li>Whether your other country will take away its citizenship by itself when you become British, or only if you ask. That is that country's law.</li>
<li>The overview page on giving up citizenship gives no fee, so we print none.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in dual_faq) + f"""
<p><a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="../british-citizenship-test/">The British citizenship test, in short</a> · <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test, and who does not</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {DUAL_DAY}.</p>
<ul>
<li><a href="{DUAL}" rel="noopener">Dual citizenship, GOV.UK</a> (allowed in the UK, nothing to apply for, travelling abroad and to the UK, marriage and children)</li>
<li><a href="{DUAL_COE}" rel="noopener">Apply for a certificate of entitlement, GOV.UK</a> (who can apply, £589, the digital certificate, how long it takes)</li>
<li><a href="{DUAL_REN}" rel="noopener">Give up (renounce) British citizenship or nationality, GOV.UK</a> (when you can give it up, the warning about your right to live in the UK)</li>
<li><a href="https://www.gov.uk/eta" rel="noopener">Get an electronic travel authorisation (ETA) to visit the UK, GOV.UK</a> (£20, who needs one)</li>
<li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the test in numbers, read earlier the same day)</li>
</ul>"""
    page("dual-citizenship-uk/", "Dual Citizenship UK: is it allowed, how to get it, which passport to travel on | Life UK Coach",
         "Dual citizenship in the UK: it is allowed and there is nothing to apply for. What GOV.UK says on keeping your other nationality, travel, the £589 certificate and the test.", body, head=dual_head)

    # ----- Citizenship ceremony (added 3 Dec 2026, from three GOV.UK pages read that day) -----
    CER_DAY = "3 December 2026"
    CER = "https://www.gov.uk/citizenship-ceremonies"
    CER_BOOK = "https://www.gov.uk/organise-citizenship-ceremony-council"
    CER_APPLY = "https://www.gov.uk/apply-citizenship-indefinite-leave-to-remain"
    cer_faq = [
        ("Do I have to go to a citizenship ceremony?", f"GOV.UK says: \"You need to attend a citizenship ceremony if you're 18 or over and have successfully applied to become a British citizen.\" Read on {CER_DAY}."),
        ("How long do I have to attend my citizenship ceremony?", "GOV.UK says: \"You must attend a citizenship ceremony within 3 months of receiving your invitation from the Home Office.\""),
        ("How much does a citizenship ceremony cost?", f"The £130 ceremony fee is paid with your application, so there is nothing more to pay for a group ceremony. GOV.UK says: \"The cost of your ceremony is included in your application fee.\" A private ceremony may cost more: your local authority sets that price. Read on {CER_DAY}."),
        ("How many guests can I bring to a citizenship ceremony?", "GOV.UK says: \"You're usually allowed to take 2 guests.\" Ask your council, because it runs the ceremony."),
        ("What do I need to bring to my citizenship ceremony?", "GOV.UK says: \"You must take your invitation when you go to your ceremony.\" Your council's booking letter or email will say if it wants anything else, such as photo ID."),
        ("What happens at a citizenship ceremony?", "You make an oath of allegiance, or an affirmation if you prefer not to swear by God, and a pledge. At the end you are given your certificate of British citizenship and a welcome pack."),
        ("Can I travel on my citizenship certificate?", "No. GOV.UK says: \"You cannot enter the UK using your BRP or certificate of British citizenship.\" You need a British passport or a certificate of entitlement."),
    ]
    cer_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in cer_faq]}
    cer_head = '<script type="application/ld+json">' + json.dumps(cer_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>The British citizenship ceremony: booking, what happens, and what to do after</h1>
<p class="lead">The last step of becoming a British citizen, in GOV.UK's own words: who must go, the 3 month limit, how to book with your council, guests, the oath and pledge, and the jobs to do straight after. Read on GOV.UK on {CER_DAY}.</p>
<p class="note"><b>The short answer.</b> If you are 18 or over and your application is approved, you must go to a citizenship ceremony within <b>3 months</b> of the Home Office's invitation. Your local council runs it. The £130 fee is already inside the £1,839 you paid to apply. You make an oath (or affirmation) and a pledge, and you leave with your certificate of British citizenship.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Not applied yet? Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government and we do not run ceremonies. Your council books yours.</p>
<h2>Where the ceremony comes in the journey</h2>
<ol>
<li>Pass the <a href="../british-citizenship-test/">Life in the UK test</a> and prove your English.</li>
<li>Apply for citizenship and pay the fee, which includes the ceremony.</li>
<li>Wait for the decision. GOV.UK says: "You'll usually get a decision within 6 months - some applications can take longer."</li>
<li>Get your invitation from the Home Office and book your ceremony with your council.</li>
<li><b>Go to the ceremony</b> and receive your certificate.</li>
<li>Send back your biometric residence permit, then apply for a passport if you want one.</li>
</ol>
<h2>Who has to go</h2>
<p>GOV.UK says: "You need to attend a citizenship ceremony if you're 18 or over and have successfully applied to become a British citizen."</p>
<div class="scroll"><table>
<tr><th>Your case</th><th>What GOV.UK says</th></tr>
<tr><td>Adult whose application to become a British citizen was approved</td><td>You need to attend, within 3 months of your invitation.</td></tr>
<tr><td>You became a British citizen under the Windrush scheme</td><td>"you can choose if you want to attend a citizenship ceremony. You will not have to pay the fee."</td></tr>
<tr><td>A child who turns 18 during the application</td><td>You must also pay £130 for the child's citizenship ceremony.</td></tr>
<tr><td>Registering as a British overseas territories citizen, a British overseas citizen or a British subject</td><td>No ceremony. "You'll still need to make an oath or affirmation of allegiance - you'll be sent details of how to do this."</td></tr>
</table></div>
<h2>The 3 month limit</h2>
<p>GOV.UK says: "You must attend a citizenship ceremony within 3 months of receiving your invitation from the Home Office." Book as soon as the invitation arrives, so that a date inside the 3 months is still free.</p>
<p>GOV.UK's ceremony page does not say what happens if you miss the 3 months, so we do not say either. If you cannot make a date in time, tell your council and the Home Office before the limit runs out, not after.</p>
<h2>How to book</h2>
<ul>
<li>"Your local authority will organise your citizenship ceremony."</li>
<li>"They are usually done in groups but you can ask for a private ceremony if you prefer."</li>
<li>In England and Wales, <a href="{CER_BOOK}" rel="noopener">find your council's booking page with your postcode on GOV.UK</a>. GOV.UK says that tool is for England and Wales only. In Scotland or Northern Ireland, contact your council directly.</li>
</ul>
<h2>What it costs</h2>
<div class="scroll"><table>
<tr><th>Kind of ceremony</th><th>Cost</th></tr>
<tr><td>Group ceremony</td><td>Nothing more to pay. The £130 ceremony fee is part of the £1,839 you paid to apply. GOV.UK says: "The cost of your ceremony is included in your application fee."</td></tr>
<tr><td>Private ceremony</td><td>"You might need to pay more for a private ceremony - check how much with your local authority." Each council sets its own price, so we print none.</td></tr>
</table></div>
<p><a href="../british-citizenship-cost/">Every cost of British citizenship added up in one table</a>.</p>
<h2>What to bring, and who can come</h2>
<ul>
<li>"You must take your invitation when you go to your ceremony."</li>
<li>"You're usually allowed to take 2 guests."</li>
<li>Read your council's booking letter or email. It says where to go, when to arrive, and whether it wants to see anything else.</li>
</ul>
<h2>What happens on the day</h2>
<p>GOV.UK says: "You'll have to make an oath of allegiance (or an affirmation if you prefer not to swear by God) and a pledge. This means you promise to respect the rights, freedoms and laws of the UK."</p>
<ul>
<li><b>The oath or the affirmation.</b> You choose one. The affirmation is the same promise without the words about God.</li>
<li><b>The pledge.</b> Everyone makes it.</li>
<li><b>Your certificate.</b> "At the end of the ceremony you'll be presented with your certificate of British citizenship and a welcome pack."</li>
<li><b>Photographs.</b> "Some local authorities sell photographs or videos of the event."</li>
</ul>
<p>GOV.UK's page does not print the words of the oath, the affirmation or the pledge, so we do not either. Ask your council if you would like to read them before the day. There is no test at the ceremony: the tests come before you apply.</p>
<h2>If you are outside the UK</h2>
<ul>
<li>"You can ask the embassy or consulate in the country you're living in if you can have the ceremony there instead."</li>
<li>"If you're only abroad for a short time, you might be asked to postpone the ceremony until you return to the UK. You must still book your ceremony within 3 months of getting an invitation."</li>
<li>"You might have to prove you're planning to live in the UK permanently if you're going to be abroad for more than a few months."</li>
<li>"If you applied for citizenship in the UK, you cannot have your ceremony abroad."</li>
</ul>
<h2>Straight after the ceremony: three jobs</h2>
<div class="scroll"><table>
<tr><th>Job</th><th>What GOV.UK says</th></tr>
<tr><td>Send back your biometric residence permit (BRP)</td><td>"within 5 working days of getting your certificate of British citizenship. You must send it back even though it has expired." Cut it into 4 pieces, put it in a windowless envelope with a note. "You'll be fined up to £1,000 if you do not return your permit within 5 working days." The address is on <a href="{CER_APPLY}" rel="noopener">GOV.UK's guide to applying, in the part called "After you get your certificate"</a>.</td></tr>
<tr><td>Keep your certificate safe</td><td>It proves you are a British citizen, but it is not a travel document: "You cannot enter the UK using your BRP or certificate of British citizenship."</td></tr>
<tr><td>Sort out how you will travel</td><td>"Once you have a British passport you can use this to enter the UK. If you do not want a British passport you can apply for a certificate of entitlement instead." If you keep another nationality, read <a href="../dual-citizenship-uk/">dual citizenship in the UK</a> before you book a flight.</td></tr>
</table></div>
<h2>Still at the start? Begin with the test</h2>
<p>Nobody is invited to a ceremony without first passing the Life in the UK test (unless they are let off it). It is 24 questions in 45 minutes, you need 75% to pass, and it costs £50 each time you book. It is the one part of the journey you can practise for today.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>What the official pages do not say</h2>
<ul>
<li>What happens if you do not attend within 3 months.</li>
<li>What to wear. There is no dress rule on GOV.UK's page.</li>
<li>How long a ceremony lasts, or how soon your council can fit you in. Ask your council.</li>
<li>The price of a private ceremony. Each council sets its own.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in cer_faq) + f"""
<p><a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="../british-citizenship-cost/">What British citizenship costs in total</a> · <a href="../dual-citizenship-uk/">Dual citizenship in the UK</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {CER_DAY}.</p>
<ul>
<li><a href="{CER}" rel="noopener">Citizenship ceremonies, GOV.UK</a> (who must attend, the 3 month limit, booking, guests, cost, ceremonies abroad, the oath and pledge)</li>
<li><a href="{CER_BOOK}" rel="noopener">Organise your citizenship ceremony with your council, GOV.UK</a> (the postcode tool, England and Wales only)</li>
<li><a href="{CER_APPLY}" rel="noopener">Apply for citizenship if you have indefinite leave to remain or 'settled status', GOV.UK</a> (the fee, how long a decision takes, sending back your BRP, travelling afterwards)</li>
<li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the test in numbers, read earlier the same day)</li>
</ul>"""
    page("british-citizenship-ceremony/", "British Citizenship Ceremony: booking, the 3 month limit, what happens, what to do after | Life UK Coach",
         "The British citizenship ceremony: who must attend, the 3 month limit, booking with your council, guests, the oath and pledge, and returning your BRP afterwards.", body, head=cer_head)

    # ----- The fee for indefinite leave to remain (added 3 Dec 2026, from five GOV.UK pages read that day; 'ilr fee' is searched 4,400 times a month) -----
    FEE_DAY = "3 December 2026"
    FEE_WORK = "https://www.gov.uk/indefinite-leave-to-remain-tier-2-t2-skilled-worker-visa"
    FEE_FAMILY = "https://www.gov.uk/indefinite-leave-to-remain-family"
    FEE_FAST = "https://www.gov.uk/faster-decision-visa-settlement"
    FEE_TABLE = "https://www.gov.uk/government/publications/visa-regulations-revised-table"
    ilrfee_faq = [
        ("How much is the ILR fee?", f"On {FEE_DAY} GOV.UK's pages for settling after a Skilled Worker visa and for settling with family in the UK both said: \"It costs £3,226 for each person applying.\""),
        ("Does each family member pay the ILR fee?", "Yes. GOV.UK's wording is \"£3,226 for each person applying\". On the work route a partner and children can be put on the same form if they are eligible, but the fee is for each person."),
        ("Is there a biometric fee for ILR?", "GOV.UK says: \"You'll each need to have your biometric information (fingerprints and a photo) taken - there's no fee for this.\""),
        ("How long does an ILR decision take?", "GOV.UK says: \"You'll usually get a decision within 6 months of providing your fingerprints and photo.\""),
        ("How much is a faster ILR decision?", "GOV.UK says you can pay an extra £500 for the priority service, for a decision within 5 working days, or an extra £1,000 for the super priority service, usually by the end of the next working day. Every family member applying has to pay for a faster decision."),
        ("Is the Life in the UK test included in the ILR fee?", "No. The test is booked and paid for separately on GOV.UK. It costs £50 for each booking, and you pay again if you need to retake it."),
    ]
    ilrfee_ld = {"@context": "https://schema.org", "@type": "FAQPage",
                 "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ilrfee_faq]}
    ilrfee_head = '<script type="application/ld+json">' + json.dumps(ilrfee_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>ILR fee: what indefinite leave to remain costs, person by person</h1>
<p class="lead">The fee to settle in the UK, in GOV.UK's own words: the price for each person, what a faster decision adds, what is free, and the £50 test that is paid for separately. Read on GOV.UK on {FEE_DAY}.</p>
<p class="note"><b>The short answer.</b> GOV.UK says indefinite leave to remain (ILR) "costs <b>£3,226</b> for each person applying". Having your fingerprints and photo taken is free. A faster decision is £500 or £1,000 more for each person. The Life in the UK test is not included: it is <b>£50</b> for each booking, so most adults should plan for <b>£3,276</b>.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government. Fees change: read the fee on GOV.UK's page for your own route on the day you apply.</p>
<h2>The fee in one table</h2>
<div class="scroll"><table>
<tr><th>What</th><th>Cost</th><th>What GOV.UK says</th></tr>
<tr><td>Applying for indefinite leave to remain</td><td>£3,226 each</td><td>"It costs £3,226 for each person applying."</td></tr>
<tr><td>Fingerprints and photo (biometric information)</td><td>£0</td><td>"You'll each need to have your biometric information (fingerprints and a photo) taken - there's no fee for this."</td></tr>
<tr><td>Priority service (your choice)</td><td>£500 more each</td><td>"You can pay an extra £500 to use the priority service to get a decision within 5 working days."</td></tr>
<tr><td>Super priority service (your choice)</td><td>£1,000 more each</td><td>A decision "by the end of the next working day after providing your fingerprints and photo" if your appointment is on a weekday, or 2 working days after if it is at the weekend.</td></tr>
<tr><td>Life in the UK test</td><td>£50 a booking</td><td>Booked and paid for separately on GOV.UK, before you apply. <a href="../life-in-the-uk-test-fee/">The test fee, retakes and refunds</a>.</td></tr>
</table></div>
<p>We read the same £3,226 on two of GOV.UK's pages: settling after a Skilled Worker, Health and Care Worker, T2 or Tier 2 visa, and settling because you have family in the UK. We did not read every other way of settling, so check the page for your own.</p>
<h2>What a family pays</h2>
<p>The fee is for each person, not for each form. GOV.UK's page for workers says: "You can include your partner and children on the same application form, if they're eligible." Each of them still pays. These are our own sums from GOV.UK's £3,226, without a faster decision and before any test or English exam:</p>
<div class="scroll"><table>
<tr><th>People applying</th><th>Application fees</th></tr>
<tr><td>1</td><td>£3,226</td></tr>
<tr><td>2</td><td>£6,452</td></tr>
<tr><td>3</td><td>£9,678</td></tr>
<tr><td>4</td><td>£12,904</td></tr>
</table></div>
<p>Add £50 for each person who has to take the Life in the UK test. Children under 18 do not take it. <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test, and who does not</a>.</p>
<h2>How long a decision takes, and paying for a faster one</h2>
<p>GOV.UK says: "You'll usually get a decision within 6 months of providing your fingerprints and photo."</p>
<ul>
<li><b>Priority, £500 more.</b> A decision within 5 working days.</li>
<li><b>Super priority, £1,000 more.</b> GOV.UK says you will "usually get a decision by the end of the next working day".</li>
<li><b>Families.</b> "Every family member will need to pay for a faster decision."</li>
<li><b>If it is late.</b> "If the decision takes longer, you will not usually get your money back."</li>
</ul>
<p>So one adult using the super priority service pays £4,226, and £4,276 with the test.</p>
<h2>The costs that are not in the £3,226</h2>
<ul>
<li><b>The Life in the UK test, £50 a booking.</b> GOV.UK's page for workers says "you'll need to book and pass the Life in the UK Test". A fail means another £50, so it pays to practise first.</li>
<li><b>Proving your English,</b> if you need to. An approved test has its own price, set by the test company. <a href="../english-test-for-british-citizenship/">The English test for citizenship and ILR</a>.</li>
<li><b>Citizenship later.</b> Becoming a British citizen is a separate application with its own fee. <a href="../british-citizenship-cost/">What British citizenship costs in total</a>.</li>
</ul>
<h2>The one cost you can keep down today</h2>
<p>Next to £3,226 the test looks small, but it is the only part of the bill that goes up if you are not ready: every retake is another £50 and another wait. It is 24 questions in 45 minutes and you need 75% to pass. One pass covers settlement and citizenship. <a href="../life-in-the-uk-test-for-ilr/">The test for indefinite leave to remain</a>.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>What we could not read, and what the pages do not say</h2>
<ul>
<li>The Home Office's full table of fees would not open for us on {FEE_DAY}, so the figures here are from GOV.UK's own guide pages. <a href="{FEE_TABLE}" rel="noopener">The full table is on GOV.UK</a>.</li>
<li>The two pages we read do not say whether any of the £3,226 comes back if you are refused, so we do not say either.</li>
<li>We did not find a line on those pages about help with the fee for people who cannot afford it. Do not take that as a no: ask a registered immigration adviser.</li>
<li>Whether your own route has a different fee. Some ways of settling have pages of their own.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in ilrfee_faq) + f"""
<p><a href="../ilr-requirements/">ILR requirements, route by route</a> · <a href="../life-in-the-uk-test-for-ilr/">The Life in the UK test for ILR</a> · <a href="../life-in-the-uk-test-fee/">The test fee: £50, retakes and refunds</a> · <a href="../british-citizenship-requirements/">British citizenship requirements</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {FEE_DAY}.</p>
<ul>
<li><a href="{FEE_WORK}" rel="noopener">Indefinite leave to remain if you have a Skilled Worker, Health and Care Worker, T2 or Tier 2 visa, GOV.UK</a> (the fee, biometric information, how long a decision takes, the two faster services; the overview and the part on how to apply)</li>
<li><a href="{FEE_FAMILY}" rel="noopener">Indefinite leave to remain if you have family in the UK, GOV.UK</a> (the same fee, biometric information, how long a decision takes)</li>
<li><a href="{FEE_FAST}" rel="noopener">Get a faster decision on your visa, settlement or citizenship application, GOV.UK</a> (the prices of the two services, family members, no money back if it is late)</li>
<li><a href="{ILR_GOV}" rel="noopener">Check if you can get indefinite leave to remain, GOV.UK</a> (the ways of settling; no fees on this page)</li>
<li><a href="{GOV}" rel="noopener">Life in the UK Test, GOV.UK</a> (the £50 fee, read earlier the same day)</li>
</ul>"""
    page("ilr-fee/", "ILR Fee 2026 to 2027: £3,226 each, faster decisions, and the £50 test | Life UK Coach",
         "The ILR fee is £3,226 for each person applying, GOV.UK says. What a family pays, what a faster decision adds, what is free, and the £50 Life in the UK test.", body, head=ilrfee_head)

    # ----- What you need for indefinite leave to remain (added 4 Dec 2026, from GOV.UK pages read that day; 'ilr requirements' is searched 1,900 times a month) -----
    REQ_DAY = "4 December 2026"
    REQ_LONG = "https://www.gov.uk/long-residence"
    ilrreq_faq = [
        ("How many years do you need for ILR?", f"It depends on your route. On {REQ_DAY} GOV.UK said that if you work in the UK \"You must usually have lived and worked in the UK for 5 years.\" A partner on a family visa needs 5 continuous years on the 5 year route or 10 on the 10 year route. Long residence needs 10 continuous years in the UK legally."),
        ("Do you need the Life in the UK test for ILR?", "Usually, yes. GOV.UK's pages for workers and for family say: \"If you're 18 to 64 you'll need to book and pass the Life in the UK Test.\" Its long residence page says people aged 18 to 65 must pass it."),
        ("How many days can you be outside the UK and still get ILR?", "For workers GOV.UK says: \"You must have spent no more than 180 days outside the UK in any 12 months.\" Its long residence page gives the same 180 days in any 12 month period, with older limits for time before 11 April 2024."),
        ("Do you need an English test for ILR?", "It depends on the route. GOV.UK says you do not need to prove your English again when you settle from a Skilled Worker, Health and Care Worker, T2 or Tier 2 visa. Partners on a family visa and people using long residence do need to prove it."),
        ("How early can you apply for ILR?", "GOV.UK's page for workers says: \"The earliest you can apply is 28 days before you've been in the UK for 5 years on a qualifying visa.\" It adds that your application may be refused if you apply earlier. The family page gives the same 28 days."),
        ("How much does ILR cost?", "GOV.UK says: \"It costs £3,226 for each person applying.\" The Life in the UK test is £50 a booking on top."),
    ]
    ilrreq_ld = {"@context": "https://schema.org", "@type": "FAQPage",
                 "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ilrreq_faq]}
    ilrreq_head = '<script type="application/ld+json">' + json.dumps(ilrreq_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>ILR requirements: what you need for indefinite leave to remain</h1>
<p class="lead">The rules for settling in the UK on the three most common routes, side by side and in GOV.UK's own words: how many years, how many days abroad, English, the Life in the UK test and the fee. Read on GOV.UK on {REQ_DAY}.</p>
<p class="note"><b>The short answer.</b> There is no single list: the requirements depend on your visa. Most workers need <b>5 years</b> in the UK, partners on a family visa need <b>5 or 10 years</b>, and long residence needs <b>10 years</b>. Workers and people using long residence must not be abroad for more than <b>180 days in any 12 months</b>. On all three, most adults must <b>pass the Life in the UK test</b>, and the fee is <b>£3,226</b> for each person.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government. Rules change and your own case may differ: read GOV.UK's page for your own route, or ask a registered immigration adviser, before you apply.</p>
<h2>The three main routes, side by side</h2>
<div class="scroll"><table>
<tr><th></th><th>Work visa</th><th>Partner on a family visa</th><th>Long residence</th></tr>
<tr><td><b>Time in the UK</b></td><td>5 years lived and worked</td><td>5 continuous years on the 5 year route, 10 on the 10 year route</td><td>10 continuous years, legally</td></tr>
<tr><td><b>Days abroad</b></td><td>No more than 180 in any 12 months</td><td>The pages we read give no number</td><td>Up to 180 in any 12 month period</td></tr>
<tr><td><b>Life in the UK test</b></td><td>Yes, if you are 18 to 64</td><td>Yes, if you are 18 to 64</td><td>Yes, if you are 18 to 65</td></tr>
<tr><td><b>Proving your English</b></td><td>Not again</td><td>Yes, level B1 speaking and listening, or a degree taught in English</td><td>Yes</td></tr>
<tr><td><b>Money</b></td><td>A salary rule, usually £41,700 a year or the going rate for the job if higher</td><td>5 year route: £29,000 a year between you. 10 year route: none</td><td>The page we read gives none</td></tr>
<tr><td><b>Fee</b></td><td>£3,226 each</td><td>£3,226 each</td><td>£3,226</td></tr>
</table></div>
<p>GOV.UK lists more ways to settle than these three, among them a UK Ancestry visa, a British National (Overseas) visa, refugees and people with humanitarian protection, and the armed forces. We did not read those pages. <a href="{ILR_GOV}" rel="noopener">Check which route is yours on GOV.UK</a>.</p>
<h2>If you are on a work visa</h2>
<p>This is GOV.UK's page for people with a Skilled Worker, Health and Care Worker, T2 or Tier 2 visa.</p>
<ul>
<li><b>Five years.</b> "You must have lived in the UK for 5 years before you can apply for indefinite leave to remain." The main ILR page adds that it can be 3 years with an Innovator Founder or Global Talent visa.</li>
<li><b>Which time counts.</b> GOV.UK lists the visas that count towards the 5 years, such as Skilled Worker, Scale-up Worker, Innovator Founder and Global Talent. Time as a dependant on someone else's visa does not count, the page says.</li>
<li><b>Your job.</b> You must "continue to be needed for your job and meet the salary requirements after you get indefinite leave to remain", and "you'll need a document from your employer (sponsor) to confirm this".</li>
<li><b>Your pay.</b> "You'll usually need to be paid at least whichever is the higher" of "£41,700 per year" and the going rate for your type of work. The page gives lower figures for some jobs, such as £25,000 for some healthcare and education jobs.</li>
<li><b>Days abroad.</b> "You must have spent no more than 180 days outside the UK in any 12 months."</li>
<li><b>The test.</b> "If you're 18 to 64 you'll need to book and pass the Life in the UK Test."</li>
<li><b>English.</b> You do not need to prove it again when you settle from one of these visas, GOV.UK says.</li>
<li><b>When.</b> "The earliest you can apply is 28 days before you've been in the UK for 5 years on a qualifying visa." And: "Your application may be refused if you apply earlier."</li>
</ul>
<h2>If you are the partner of someone settled here</h2>
<p>GOV.UK says you may be able to apply if you have a family visa as a partner or spouse and your partner is settled in the UK, as a British citizen or a person with indefinite leave to remain.</p>
<ul>
<li><b>Five or ten years.</b> "5 continuous years if you're on the 5 year route". On the 10 year route: "You must have been living in the UK for at least 10 continuous years." The page also names a 2 year route.</li>
<li><b>Money, 5 year route.</b> "You and your partner will need to prove you have a combined income of at least £29,000 a year." GOV.UK gives this figure for applications made on or after 11 April 2024.</li>
<li><b>Money, 10 year route.</b> "There are no financial requirements."</li>
<li><b>The test and English.</b> If you are 18 to 64 you need to "book and pass the Life in the UK Test" and to have "a recognised English qualification with at least level B1 in speaking and listening", or a degree taught or researched in English.</li>
<li><b>When.</b> "The earliest you can apply is 28 days before you meet the requirements for the time you need to have lived in the UK."</li>
</ul>
<p>Parents, children and adult dependent relatives have parts of GOV.UK's guide of their own, which we did not read.</p>
<p>After you settle as the partner of a British citizen: <a href="../british-citizenship-by-marriage/">British citizenship by marriage</a>.</p>
<h2>If you have lived in the UK for 10 years (long residence)</h2>
<ul>
<li><b>Ten years, legally.</b> "You must also have been in the UK legally for 10 years without gaps". GOV.UK says this can be time on most kinds of visa, or a mix of them.</li>
<li><b>Permission now.</b> "You must have permission to stay ('leave to remain')." And: "You'll usually need to have held your current permission for one year."</li>
<li><b>Days abroad.</b> "You can leave the UK during the continuous residence for up to 180 days in any 12 month period." For time before 11 April 2024 the older limits apply: no more than 184 days in a row and 548 days in total.</li>
<li><b>Time that does not count.</b> The page lists time as a visitor, on a short-term study visa or a Seasonal Worker visa, under the Ukraine schemes, on immigration bail, in prison, and any time after your permission ran out.</li>
<li><b>The test and English.</b> "If you're aged 18 to 65 years old, you must" pass the Life in the UK Test and "prove you have sufficient English language skills".</li>
</ul>
<h2>The one requirement you can get out of the way today</h2>
<p>The years cannot be hurried, but the test can be done early. It is 24 questions in 45 minutes, you need 75% to pass, and it costs £50 each time you book. A pass has no end date, and the same pass counts again when you apply for citizenship. <a href="../life-in-the-uk-test-for-ilr/">The test for indefinite leave to remain</a>.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>A checklist before you apply</h2>
<ul>
<li>Find your own route on GOV.UK and read its page in full.</li>
<li>Count your years from the right visa, and count your days outside the UK in every 12 months.</li>
<li>Book and pass the Life in the UK test, and keep your unique reference number.</li>
<li>If your route asks for it, get your English proof: an approved test at B1 or a degree taught in English. <a href="../english-test-for-british-citizenship/">The English test for citizenship and ILR</a>.</li>
<li>Workers: ask your employer for the document GOV.UK asks for.</li>
<li>Set aside the fee. <a href="../ilr-fee/">The ILR fee, £3,226 for each person</a>.</li>
<li>Do not apply more than 28 days early.</li>
</ul>
<h2>What we did not read, and what the pages do not say</h2>
<ul>
<li>GOV.UK's pages give two age ranges for the test: 18 to 64 on the work and family pages, 18 to 65 on the long residence page. We have printed each as GOV.UK has it. If you are 65, check the page for your own route.</li>
<li>The partner page we read gives no number of days you may spend abroad, so we give none.</li>
<li>The pages we read on {REQ_DAY} carried no notice of a change to these rules. That is not a promise that none is coming: read your route's page again close to the day you apply.</li>
<li>We did not read the other routes, the document lists or the application forms.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in ilrreq_faq) + f"""
<p><a href="../ilr-application/">The ILR application, step by step</a> · <a href="../indefinite-leave-to-remain/">Indefinite leave to remain, explained</a> · <a href="../ilr-fee/">The ILR fee: £3,226 each</a> · <a href="../life-in-the-uk-test-for-ilr/">The Life in the UK test for ILR</a> · <a href="../british-citizenship-requirements/">British citizenship requirements</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {REQ_DAY}.</p>
<ul>
<li><a href="{ILR_GOV}" rel="noopener">Check if you can get indefinite leave to remain, GOV.UK</a> (the ways of settling and the usual number of years for each)</li>
<li><a href="{FEE_WORK}" rel="noopener">Indefinite leave to remain if you have a Skilled Worker, Health and Care Worker, T2 or Tier 2 visa, GOV.UK</a> (the overview and the parts on time in the UK and on salary)</li>
<li><a href="{FEE_FAMILY}" rel="noopener">Indefinite leave to remain if you have family in the UK, GOV.UK</a> (the overview and the part for partners)</li>
<li><a href="{REQ_LONG}" rel="noopener">Indefinite leave to remain: long residence, GOV.UK</a> (the overview and the part on who can apply)</li>
</ul>"""
    page("ilr-requirements/", "ILR Requirements 2026 to 2027: years, days abroad, the test, English and the fee | Life UK Coach",
         "ILR requirements in GOV.UK's own words, route by route: 5 or 10 years in the UK, the 180 days abroad rule, the Life in the UK test, English, pay and the £3,226 fee.", body, head=ilrreq_head)

    # ----- British citizenship by marriage (added 4 Dec 2026, from all four parts of GOV.UK's guide read that day) -----
    MAR_DAY = "4 December 2026"
    MAR_GOV = "https://www.gov.uk/apply-citizenship-spouse"
    mar_faq = [
        ("Do you get British citizenship automatically when you marry a British citizen?", f"No. GOV.UK's guide for the husband, wife or civil partner of a British citizen is a guide to applying: \"You can apply for British citizenship by 'naturalisation'\" if you meet its list. Read on {MAR_DAY}."),
        ("How long after marriage can you apply for British citizenship?", "GOV.UK sets no number of years of marriage. It says you must \"have lived in the UK for at least 3 years before the date of your application\", and that you can apply as soon as you have indefinite leave to remain, settled status or indefinite leave to enter."),
        ("Do you need the Life in the UK test if you are married to a British citizen?", "Yes. GOV.UK's list for partners says you must \"show you've passed the life in the UK test\" and \"prove your knowledge of English, Welsh or Scottish Gaelic\"."),
        ("How many days can you spend outside the UK?", "GOV.UK says you should not have \"spent more than 270 days outside the UK during the 3 years before your application\" or \"spent more than 90 days outside the UK in the last 12 months\"."),
        ("How much does British citizenship by marriage cost?", "The same as for anyone else. GOV.UK says: \"It costs £1,839 (£1,709 to apply and a £130 citizenship ceremony fee).\" The Life in the UK test is £50 for each booking on top."),
        ("How long does the decision take?", "GOV.UK says: \"You'll usually get a decision within 6 months - some applications can take longer.\""),
    ]
    mar_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in mar_faq]}
    mar_head = '<script type="application/ld+json">' + json.dumps(mar_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>British citizenship by marriage: the rules for the husband, wife or civil partner of a British citizen</h1>
<p class="lead">What GOV.UK says you need if you are married to, or in a civil partnership with, a British citizen: 3 years in the UK, settled status first, days abroad, English and the Life in the UK test. Read on GOV.UK on {MAR_DAY}.</p>
<p class="note"><b>The short answer.</b> Marrying a British citizen does not make you British. You still apply, and you must first have <b>indefinite leave to remain or settled status</b>. What marriage changes: you need <b>3 years</b> living in the UK in place of 5, and you can apply <b>as soon as you are settled</b>, with no 12 month wait. You still need to <b>pass the Life in the UK test</b>, prove your English and pay <b>£1,839</b>.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government. Your own case may be different: check GOV.UK or a registered immigration adviser before you apply, because the fee is not small.</p>
<h2>Who can apply this way</h2>
<p>GOV.UK says you can apply for British citizenship by naturalisation if you:</p>
<ul>
<li>"are 18 or over"</li>
<li>"are married to, or in a civil partnership with, someone who is a British citizen"</li>
<li>"have lived in the UK for at least 3 years before the date of your application"</li>
</ul>
<p>And you can apply as soon as you have one of these: indefinite leave to remain (ILR), settled status under the EU Settlement Scheme, or indefinite leave to enter.</p>
<p>You must also:</p>
<ul>
<li>"prove you were in the UK exactly 3 years before the day the Home Office receives your application"</li>
<li>"prove your knowledge of English, Welsh or Scottish Gaelic"</li>
<li>"show you've passed the life in the UK test"</li>
<li>"be of good character"</li>
</ul>
<p>GOV.UK's guide speaks of marriage and civil partnership. It does not list living together without either.</p>
<h2>What marriage changes, and what it does not</h2>
<div class="scroll"><table>
<tr><th></th><th>Married to, or civil partner of, a British citizen</th><th>Everyone else with ILR or settled status</th></tr>
<tr><td><b>Time living in the UK</b></td><td>At least 3 years</td><td>5 years</td></tr>
<tr><td><b>Wait after settling</b></td><td>None: you can apply as soon as you have ILR or settled status</td><td>12 months</td></tr>
<tr><td><b>Days abroad, whole period</b></td><td>No more than 270 in the 3 years</td><td>No more than 450 in the 5 years</td></tr>
<tr><td><b>Days abroad, last 12 months</b></td><td>No more than 90</td><td>No more than 90</td></tr>
<tr><td><b>Life in the UK test</b></td><td>Yes</td><td>Yes</td></tr>
<tr><td><b>English</b></td><td>Yes</td><td>Yes</td></tr>
<tr><td><b>Good character</b></td><td>Yes</td><td>Yes</td></tr>
<tr><td><b>Fee</b></td><td>£1,839</td><td>£1,839</td></tr>
</table></div>
<p>The right-hand column is from GOV.UK's guide for people with indefinite leave to remain, read on 3 December 2026. <a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a>.</p>
<h2>You must be settled first, and that usually takes longer than 3 years</h2>
<p>The 3 years can mislead. You cannot apply for citizenship until you have indefinite leave to remain or settled status, and GOV.UK's page on settling as a partner says a partner on a family visa needs "5 continuous years if you're on the 5 year route". So for many husbands and wives the real wait is the time it takes to settle. What marriage saves at that point is the 12 months that other people wait between settling and applying. That last sentence is our reading of the two GOV.UK pages side by side, not a line from either. <a href="../ilr-requirements/">ILR requirements, route by route</a>.</p>
<h2>Days outside the UK</h2>
<p>GOV.UK says that to be eligible you should not have:</p>
<ul>
<li>"spent more than 270 days outside the UK during the 3 years before your application"</li>
<li>"spent more than 90 days outside the UK in the last 12 months"</li>
</ul>
<p>You will be asked about your time abroad when you apply. GOV.UK says to give as much detail as you can from your own records, "such as emails or boarding passes", and that the Home Office will check its records and fill in any gaps.</p>
<p>GOV.UK adds that you may be exempt from the residency requirements if your partner works abroad for the UK government or for an organisation closely linked to government.</p>
<h2>The day you apply matters</h2>
<p>"You must have been physically present in the UK exactly 3 years before the Home Office receives your application." GOV.UK gives this example: if the Home Office receives your application on 20 June 2022, but you left the UK on 10 June 2019 and came back on 25 June 2019, you will not qualify, and you would need to wait until 24 June 2022 to apply.</p>
<p>An online application is received on the same day. A postal one takes longer. So before you press send, check where you were on that date 3 years ago.</p>
<p>GOV.UK says the Home Office will consider special circumstances, such as not being able to live in the UK at the start of the 3 years because of health reasons or travel restrictions.</p>
<h2>The test and English: the two things you can do early</h2>
<p>Being married to a British citizen does not take away the Life in the UK test or the English requirement. The test is 24 questions in 45 minutes, you need 75% to pass, and it costs £50 each time you book. A pass has no end date, and if you passed it for indefinite leave to remain the same pass counts again. <a href="../who-needs-to-take-the-life-in-the-uk-test/">Who needs the test, and who does not</a> · <a href="../english-test-for-british-citizenship/">The English test for citizenship</a></p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test</a></p>
{pack_box("../")}
<h2>What it costs and how long it takes</h2>
<ul>
<li><b>The fee.</b> "It costs £1,839 (£1,709 to apply and a £130 citizenship ceremony fee)." <a href="../british-citizenship-cost/">What British citizenship costs in total</a>.</li>
<li><b>The decision.</b> "You'll usually get a decision within 6 months - some applications can take longer." GOV.UK says you may be able to pay for a faster decision.</li>
<li><b>An interview.</b> "You might be asked to attend an interview where you'll need to speak without an interpreter."</li>
<li><b>The ceremony.</b> If you are successful you need to attend a citizenship ceremony. <a href="../british-citizenship-ceremony/">The citizenship ceremony</a>.</li>
</ul>
<h2>Three cases GOV.UK names</h2>
<ul>
<li><b>If your partner has died.</b> "You cannot apply for citizenship as the partner of a British citizen if your partner has died." GOV.UK says to check whether you are eligible another way, for example if you have indefinite leave to remain.</li>
<li><b>If you have pre-settled status.</b> You may be able to apply if you are from the EU, Norway, Iceland or Liechtenstein (or are their family member), started living in the UK by 31 December 2020, and have lived here 5 years in a row while working, looking for work for up to 3 months, studying or being self-sufficient.</li>
<li><b>Your children.</b> "Your child is usually automatically a British citizen if they were born in the UK and their other parent was a British citizen."</li>
</ul>
<h2>A checklist before you apply</h2>
<ul>
<li>Check you have indefinite leave to remain, settled status or indefinite leave to enter.</li>
<li>Count your days outside the UK: 270 at most in the 3 years, 90 at most in the last 12 months.</li>
<li>Check you were in the UK on the date exactly 3 years before the day you will apply.</li>
<li>Pass the Life in the UK test and keep your unique reference number.</li>
<li>Get your English proof ready.</li>
<li>Set aside £1,839.</li>
<li>Tell UK Visas and Immigration if your situation changes while you wait. GOV.UK's examples are moving house, getting married or being arrested.</li>
</ul>
<h2>What the guide does not say</h2>
<ul>
<li>It gives no number of years you must have been married.</li>
<li>It does not say what happens if you divorce or separate while your application is being decided. It says only that you should tell UK Visas and Immigration if your situation changes.</li>
<li>It does not say what happens if you are a few days over the limits on time abroad.</li>
<li>We did not read the Home Office's longer naturalisation guidance, the document lists or the form itself.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in mar_faq) + f"""
<p><a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="../ilr-requirements/">ILR requirements, route by route</a> · <a href="../dual-citizenship-uk/">Dual citizenship: is it allowed?</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {MAR_DAY}.</p>
<ul>
<li><a href="{MAR_GOV}" rel="noopener">Apply for citizenship if your spouse is a British citizen, GOV.UK</a> (all four parts: eligibility and fees, how to apply, after you've applied, after you get your certificate)</li>
<li><a href="{FEE_FAMILY}" rel="noopener">Indefinite leave to remain if you have family in the UK, GOV.UK</a> (the part for partners, for the 5 continuous years)</li>
</ul>"""
    page("british-citizenship-by-marriage/", "British Citizenship by Marriage: 3 years, the test and the fee | Life UK Coach",
         "Married to a British citizen? GOV.UK's rules in its own words: settle first, 3 years in the UK, 270 days abroad at most, the Life in the UK test, English and £1,839.", body, head=mar_head)

    # ----- British citizenship application, step by step (added 4 Dec 2026, from three parts of GOV.UK's guide read that day) -----
    APP_DAY = "4 December 2026"
    APP_GOV = "https://www.gov.uk/apply-citizenship-indefinite-leave-to-remain"
    app_faq = [
        ("How do I apply for British citizenship?", f"GOV.UK says there are 2 ways to apply for British citizenship by naturalisation: \"make an application yourself\" or \"use an agent or representative\". If you apply yourself, you fill in the form online on GOV.UK, or apply by post. Read on {APP_DAY}."),
        ("Which form is the British citizenship application?", "For an adult applying by naturalisation it is form AN. GOV.UK's guide links to the online form and to the postal one, 'Become a British citizen by naturalisation (form AN)'."),
        ("How much does a British citizenship application cost?", "GOV.UK says: \"It costs £1,839 (£1,709 to apply and a £130 citizenship ceremony fee).\" Giving your fingerprints and photo has no fee. The Life in the UK test is £50 for each booking on top."),
        ("How long does a British citizenship application take?", "GOV.UK says: \"You'll usually get a decision within 6 months - some applications can take longer. If yours will take longer you'll be told before 6 months have passed.\""),
        ("Do I need to pass the Life in the UK test before I apply?", "Yes. GOV.UK's list says you must \"have passed the life in the UK test\" and \"prove your knowledge of English, Welsh or Scottish Gaelic\"."),
        ("Do I have to send my passport and documents by post?", "Not if you apply online. GOV.UK says: \"You do not need to send your documents anywhere.\" You can upload copies into the online service or have them scanned at your UKVCAS appointment."),
    ]
    app_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in app_faq]}
    app_head = '<script type="application/ld+json">' + json.dumps(app_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>British citizenship application: how to apply, step by step</h1>
<p class="lead">How an adult with indefinite leave to remain or settled status applies to become a British citizen: what to have ready, the form, the appointment, the fee and the wait. Read on GOV.UK on {APP_DAY}.</p>
<p class="note"><b>The short answer.</b> You apply <b>online on GOV.UK</b> (form AN), pay <b>£1,839</b>, then give your fingerprints and photo at an appointment. GOV.UK says you will usually get a decision <b>within 6 months</b>. Before you can apply you must have <b>passed the Life in the UK test</b> and be able to prove your English, so those are the two things to do first.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government and you cannot apply through this site. Your own case may be different: check GOV.UK or a registered immigration adviser before you apply, because the fee is not small.</p>
<h2>Before you start: can you apply yet?</h2>
<p>GOV.UK says you can apply if you have lived in the UK for 5 years and have had one of these for 12 months: indefinite leave to remain, settled status under the EU Settlement Scheme, or indefinite leave to enter. You do not need to wait the 12 months if you are married to a British citizen.</p>
<p>You must also:</p>
<ul>
<li>"be over 18"</li>
<li>"prove you were in the UK exactly 5 years before the day the Home Office receives your application"</li>
<li>"prove your knowledge of English, Welsh or Scottish Gaelic"</li>
<li>"have passed the life in the UK test"</li>
<li>"intend to continue living in the UK"</li>
<li>"be of good character"</li>
</ul>
<p>This is one way to become a British citizen, and the page here covers only this one. <a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="../british-citizenship-by-marriage/">British citizenship by marriage</a></p>
<h2>The application in 7 steps</h2>
<ol>
<li><b>Pass the Life in the UK test.</b> It is 24 questions in 45 minutes, you need 75% to pass, and it costs £50 each time you book. If you passed it for indefinite leave to remain, the same pass counts again. Keep your unique reference number. <a href="../how-to-book-the-life-in-the-uk-test/">How to book</a>.</li>
<li><b>Get your English proof ready.</b> <a href="../english-test-for-british-citizenship/">The English test for citizenship</a>.</li>
<li><b>Count your days outside the UK.</b> GOV.UK says you should not have "spent more than 450 days outside the UK during the 5 years before your application" or "spent more than 90 days outside the UK in the last 12 months".</li>
<li><b>Pick the day you apply with care.</b> You must have been physically in the UK exactly 5 years before the day the Home Office receives your application. See the example below.</li>
<li><b>Read the guidance, then fill in the form online.</b> GOV.UK says to read the naturalisation guidance "to check if you can apply and what documents you need to provide", then fill in the form online. You can also apply by post.</li>
<li><b>Go to your appointment.</b> "You'll be asked to make an appointment at a UK Visa and Citizenship Application Services (UKVCAS) service point to provide your biometric information (your fingerprints and a photo)." There is no fee for this.</li>
<li><b>Wait for the decision, then go to your ceremony.</b> If you are successful you need to attend a citizenship ceremony. <a href="../british-citizenship-ceremony/">The citizenship ceremony</a>.</li>
</ol>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Start with step 1: a free practice test</a></p>
{pack_box("../")}
<h2>The day you apply matters</h2>
<p>GOV.UK says: "Your application may be rejected if you were not in the UK exactly 5 years before the Home Office received it." Its example: if the Home Office receives your application on 20 June 2022, but you left the UK on 10 June 2017 and returned on 25 June 2017, you will not qualify, and you would need to wait until 24 June 2022 to apply.</p>
<p>"If you apply online, your application will be received on the same day. It will take longer if you apply by post." So before you press send, check where you were on that date 5 years ago.</p>
<p>GOV.UK says the Home Office will consider special circumstances, for example if you could not live in the UK at the start of the 5 years because of health reasons or travel restrictions, or you were told to leave the UK and that decision was later overturned.</p>
<h2>Your documents</h2>
<p>"You do not need to send your documents anywhere." GOV.UK says you can either:</p>
<ul>
<li>"upload copies into the online service"</li>
<li>"have them scanned at your UKVCAS appointment"</li>
</ul>
<p>When you apply you will be asked about time you have spent outside the UK. GOV.UK says to give as much detail as you can from your own records, "such as emails or boarding passes", and that the Home Office will check its records and fill in any gaps or make corrections.</p>
<p>The list of documents is in the Home Office's naturalisation guidance, which GOV.UK's guide links to. We did not read that guidance for this page, so we print no document list here.</p>
<h2>What it costs</h2>
<div class="scroll"><table>
<tr><th>What</th><th>How much</th></tr>
<tr><td>The application</td><td>£1,709</td></tr>
<tr><td>The citizenship ceremony fee</td><td>£130</td></tr>
<tr><td><b>Paid when you apply</b></td><td><b>£1,839</b></td></tr>
<tr><td>Fingerprints and photo</td><td>No fee</td></tr>
<tr><td>Life in the UK test</td><td>£50 for each booking</td></tr>
</table></div>
<p><a href="../british-citizenship-cost/">What British citizenship costs in total</a> · <a href="../life-in-the-uk-test-fee/">The test fee: £50, retakes and refunds</a></p>
<h2>How long it takes, and what happens while you wait</h2>
<ul>
<li><b>The decision.</b> "You'll usually get a decision within 6 months - some applications can take longer. If yours will take longer you'll be told before 6 months have passed." GOV.UK says you may be able to pay to get a faster decision.</li>
<li><b>More information.</b> "You'll be told if you need to provide more information to help with your application."</li>
<li><b>An interview.</b> "You might be asked to attend an interview where you'll need to speak without an interpreter."</li>
<li><b>If your situation changes.</b> GOV.UK says you should contact UK Visas and Immigration if your situation changes during your application, "for example, you move house, get married or are arrested".</li>
</ul>
<h2>Applying yourself, or through someone else</h2>
<p>You can apply yourself, or use an agent or representative: "a private company or individual that can help you with your application and give you advice". GOV.UK says to check that they are registered with the Immigration Advice Authority (IAA). Some solicitors and barristers are not on that register and can still act, if they are registered with their own body, such as the Law Society of England and Wales, the Law Society of Scotland or the Law Society of Northern Ireland.</p>
<p>If you do not feel confident using a computer or phone, or have no internet access, GOV.UK has a service that helps you fill in the online form. It is only for people applying in the UK, and "You cannot get immigration advice through this service."</p>
<p>If you live in the Channel Islands, the Isle of Man or a British overseas territory, GOV.UK says you have to apply by post or in person, and to check which with your governor's office.</p>
<h2>If you have been away from the UK for a long time</h2>
<p>GOV.UK says you may have lost your indefinite leave to remain or enter if you have been away from the UK for more than 2 years at any time since you got it. For settled status it is more than 5 years, or more than 4 years for a Swiss citizen or the family member of one.</p>
<h2>A checklist before you press send</h2>
<ul>
<li>You have had indefinite leave to remain, settled status or indefinite leave to enter for 12 months (no wait if you are married to a British citizen).</li>
<li>You have passed the Life in the UK test and have your unique reference number.</li>
<li>Your English proof is ready.</li>
<li>You have counted your days abroad: 450 at most in the 5 years, 90 at most in the last 12 months.</li>
<li>You were in the UK on the date exactly 5 years before the day you apply.</li>
<li>You have read the Home Office's guidance for form AN and have the documents it lists.</li>
<li>You have £1,839 ready.</li>
</ul>
<h2>What the guide does not say</h2>
<ul>
<li>It does not say what happens to the fee if you are refused. We print nothing about refunds here.</li>
<li>It gives no price or timescale for a faster decision: it links to a separate page, which we did not read for this page.</li>
<li>It does not say what happens if you are a few days over the limits on time abroad.</li>
<li>We did not read the Home Office's longer naturalisation guidance, the document lists or the form itself.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in app_faq) + f"""
<p><a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="../british-citizenship-test/">The British citizenship test, in short</a> · <a href="../dual-citizenship-uk/">Dual citizenship: is it allowed?</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {APP_DAY}.</p>
<ul>
<li><a href="{APP_GOV}" rel="noopener">Apply for citizenship if you have indefinite leave to remain or 'settled status', GOV.UK</a> (three parts: eligibility and fees, how to apply, after you've applied)</li>
</ul>"""
    page("british-citizenship-application/", "British Citizenship Application: how to apply, the fee and how long it takes | Life UK Coach",
         "How to apply for British citizenship in 7 steps, in GOV.UK's own words: form AN online, £1,839, fingerprints and photo, and a decision usually within 6 months.", body, head=app_head)

    # ----- Indefinite leave to remain: what it is and what it gives you (added 4 Dec 2026; 'indefinite leave to remain' is searched 49,500 times a month; two GOV.UK pages read that day) -----
    ILRM_DAY = "4 December 2026"
    ILRM_RIGHTS = "https://www.gov.uk/guidance/indefinite-leave-to-remain-in-the-uk-your-rights-and-status"
    ilrm_faq = [
        ("What is indefinite leave to remain?", f"GOV.UK says: \"Indefinite leave to remain is how you settle in the UK. It's also called 'settlement'. It gives you the right to live, work and study here for as long as you like, and apply for benefits if you're eligible. You can use it to apply for British citizenship.\" Read on {ILRM_DAY}."),
        ("Is indefinite leave to remain the same as British citizenship?", "No. Indefinite leave to remain is permission to stay with no time limit. Citizenship is a separate application that comes later: GOV.UK says \"you must usually have been living in the UK for at least 12 months after being granted indefinite leave\"."),
        ("Can you lose indefinite leave to remain?", "Yes. GOV.UK says it will lapse \"if you stay outside the UK for 2 or more years\" at a time. It can also be taken away if you are deported, or if you \"obtained leave by deception\"."),
        ("How long does it take to get indefinite leave to remain?", "It depends on your route. GOV.UK says that if you work in the UK \"You must usually have lived and worked in the UK for 5 years.\" Long residence is for people who have \"been living here for 10 years or more\"."),
        ("Do you need the Life in the UK test for indefinite leave to remain?", "On the main routes, most adults do. GOV.UK's pages for workers and for family say: \"If you're 18 to 64 you'll need to book and pass the Life in the UK Test.\""),
        ("Can you work with indefinite leave to remain?", "Yes. GOV.UK says: \"You are free to work in the UK in any business, profession or employment, including self-employment.\""),
    ]
    ilrm_ld = {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ilrm_faq]}
    ilrm_head = '<script type="application/ld+json">' + json.dumps(ilrm_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Indefinite leave to remain (ILR): what it is, what it gives you and how to get it</h1>
<p class="lead">Indefinite leave to remain is permission to live in the UK with no time limit. This page sets out what it means, the ways to get it, what you can do once you have it and how it can be lost, in GOV.UK's own words. Read on GOV.UK on {ILRM_DAY}.</p>
<p class="note"><b>The short answer.</b> GOV.UK says: "Indefinite leave to remain is how you settle in the UK. It's also called 'settlement'." It lets you <b>live, work and study here for as long as you like</b>. Workers usually need <b>5 years</b> in the UK, partners on a family visa 5 or 10, and long residence <b>10 years</b>. On the main routes most adults must <b>pass the Life in the UK test</b> first. It is not citizenship, and it <b>ends by itself if you stay outside the UK for 2 years or more</b>.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government and you cannot apply through this site. Your own case may differ: read GOV.UK's page for your own route, or ask a registered immigration adviser, before you apply.</p>
<h2>What indefinite leave to remain means</h2>
<p>GOV.UK's guidance on your rights says: "If you have ILR or ILE there is no longer any time limit on your ability to stay in the UK." And: "If you have ILR or ILE and your home is in the UK you are regarded as settled in the UK."</p>
<p>ILR is short for indefinite leave to remain. ILE is indefinite leave to enter. "Settlement" is another word for the same thing.</p>
<p>If you or a family member are an EU, EEA or Swiss citizen, GOV.UK says you may be able to apply for settled status under the EU Settlement Scheme instead. That is a separate scheme, and this page does not cover it.</p>
<h2>What you can do with it</h2>
<div class="scroll"><table>
<tr><th>What</th><th>What GOV.UK says</th></tr>
<tr><td><b>Staying</b></td><td>No time limit on your stay.</td></tr>
<tr><td><b>Work</b></td><td>"You are free to work in the UK in any business, profession or employment, including self-employment."</td></tr>
<tr><td><b>Study</b></td><td>"You are free to study in the UK."</td></tr>
<tr><td><b>Healthcare</b></td><td>"Generally, healthcare is available free to a person who is settled in the UK."</td></tr>
<tr><td><b>Benefits</b></td><td>You can apply for benefits if you are eligible. Each benefit has rules of its own.</td></tr>
<tr><td><b>Children born here</b></td><td>"If you have a child in the UK while you are settled here they will normally be a British citizen automatically at birth."</td></tr>
<tr><td><b>Family</b></td><td>"Family members who are not British citizens may be able to join you in the UK."</td></tr>
<tr><td><b>Citizenship</b></td><td>You can use it to apply for British citizenship, usually after 12 months.</td></tr>
</table></div>
<p>On voting, GOV.UK's guidance gives no yes or no: it points to its page on who can vote in each kind of election. So we give no answer here either.</p>
<h2>The ways to get it</h2>
<p>GOV.UK says: "There are different ways to apply for indefinite leave to remain based on your circumstances."</p>
<div class="scroll"><table>
<tr><th>Your situation</th><th>What GOV.UK says</th></tr>
<tr><td><b>You work in the UK</b></td><td>"You must usually have lived and worked in the UK for 5 years." It can be 2 or 3 years with a tier 1 visa, and 3 years with an Innovator Founder or Global Talent visa. You may also need to meet salary or financial requirements.</td></tr>
<tr><td><b>You have family in the UK</b></td><td>You may be able to apply if you have a partner, parent, child or other relative settled in the UK, as a British citizen or a person with indefinite leave to remain.</td></tr>
<tr><td><b>You have lived here for 10 years</b></td><td>You may be able to apply if you have been living here for 10 years or more. This is called long residence.</td></tr>
<tr><td><b>UK Ancestry visa</b></td><td>You can apply if you have been living in the UK for 5 years on that visa.</td></tr>
<tr><td><b>British National (Overseas) visa</b></td><td>You can apply if you have that visa and have been living in the UK for 5 years.</td></tr>
<tr><td><b>Other ways</b></td><td>Refugees and people with humanitarian protection or Discretionary Leave, people returning to the UK who had indefinite leave before, people who served in the armed forces, and people with permission to stay as a stateless person.</td></tr>
</table></div>
<p>GOV.UK also has other ways to apply if your partner has died, or if your relationship ended because of domestic violence.</p>
<p>Ready to apply? <a href="../ilr-application/">The ILR application, step by step</a>. The rules for the three most common routes, side by side: <a href="../ilr-requirements/">ILR requirements, route by route</a>. What it costs: <a href="../ilr-fee/">the ILR fee, £3,226 for each person</a>.</p>
<h2>The Life in the UK test comes first</h2>
<p>On the work and family routes GOV.UK says: "If you're 18 to 64 you'll need to book and pass the Life in the UK Test." It is 24 questions in 45 minutes, you need 75% to pass, and it costs £50 each time you book. The years cannot be hurried, but the test can be done early, and the same pass counts again if you apply for citizenship later. <a href="../life-in-the-uk-test-for-ilr/">The test for indefinite leave to remain</a>.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test now</a></p>
{pack_box("../")}
<h2>How you can lose it</h2>
<ul>
<li><b>Time abroad.</b> "If you stay outside the UK, Ireland or the Crown Dependencies (Isle of Man, Guernsey and Jersey), for 2 or more years at a time your ILE or ILR will automatically end."</li>
<li><b>If that happens.</b> GOV.UK says you will need to apply for entry clearance as a returning resident before coming back to live in the UK.</li>
<li><b>Deportation.</b> "If you are deported from the UK your indefinite leave will be invalidated."</li>
<li><b>Revoked.</b> It can also be taken away if you are liable to deportation but cannot be removed for legal reasons, if you "obtained leave by deception", or if you were granted leave as a refugee and cease to be a refugee.</li>
</ul>
<p>Settled status under the EU Settlement Scheme has longer limits: 5 or more years outside, or 4 years in a row for a Swiss citizen and their family members.</p>
<h2>Proving that you have it</h2>
<ul>
<li><b>It is now a digital record.</b> GOV.UK says physical documents, such as biometric residence permits (BRPs) and vignette stickers, are being replaced with a digital record of your immigration status, known as an eVisa.</li>
<li><b>Your old card.</b> "All BRPs are now expired. You can use it for 24 months after the expiry date printed on your card or until 31 December 2026, whichever comes first." GOV.UK says to keep the expired card, "as it may help with future applications to stay in the UK".</li>
<li><b>You must set it up.</b> If your permission lasts longer than the date on your card, you need to create an account to get an eVisa. "Access to your eVisa will not be automatically set up."</li>
<li><b>No document at all?</b> If you believe you have indefinite leave but have nothing to prove it, GOV.UK says you can make a "no time limit (NTL) application" for confirmation of your status as an eVisa. This also covers a lost, stolen or expired passport that held your status.</li>
<li><b>Before you travel.</b> Check that your eVisa is linked to your current passport, and get a share code: "Your carrier may ask for it. A share code is valid for 90 days."</li>
</ul>
<h2>Indefinite leave to remain and British citizenship</h2>
<div class="scroll"><table>
<tr><th></th><th>Indefinite leave to remain</th><th>British citizenship</th></tr>
<tr><td><b>What it is</b></td><td>Permission to stay with no time limit</td><td>Being British</td></tr>
<tr><td><b>Long stays abroad</b></td><td>Ends after 2 or more years outside the UK at a time</td><td>GOV.UK's pages on indefinite leave do not set a limit for citizens</td></tr>
<tr><td><b>When</b></td><td>Usually after 5 or 10 years in the UK</td><td>Usually at least 12 months after indefinite leave</td></tr>
<tr><td><b>Life in the UK test</b></td><td>Needed by most adults on the main routes</td><td>Needed, and a pass for ILR counts again</td></tr>
</table></div>
<p>GOV.UK says: "To apply for citizenship, you must usually have been living in the UK for at least 12 months after being granted indefinite leave. There are also other requirements." <a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="../british-citizenship-application/">How to apply for British citizenship</a></p>
<h2>What the pages do not say</h2>
<ul>
<li>The two pages we read on {ILRM_DAY} carried no notice of a change to how long it takes to settle. That is not a promise that none is coming: read your route's page again close to the day you apply.</li>
<li>They do not say whether a person with indefinite leave can vote: GOV.UK points to a separate page, which we did not read.</li>
<li>They give no fee, no waiting time for a decision and no list of documents. The fee on this page comes from GOV.UK's pages for each route, read for our fee page.</li>
<li>We did not read the pages for every route in the table above, only the list of routes.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in ilrm_faq) + f"""
<p><a href="../ilr-requirements/">ILR requirements, route by route</a> · <a href="../ilr-fee/">The ILR fee: £3,226 each</a> · <a href="../life-in-the-uk-test-for-ilr/">The Life in the UK test for ILR</a> · <a href="../english-test-for-british-citizenship/">The English test for citizenship and ILR</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {ILRM_DAY}.</p>
<ul>
<li><a href="{ILR_GOV}" rel="noopener">Check if you can get indefinite leave to remain, GOV.UK</a> (what it is and the ways to apply)</li>
<li><a href="{ILRM_RIGHTS}" rel="noopener">Indefinite leave to remain in the UK: your rights and status, GOV.UK</a> (last updated by the Home Office on 8 June 2026)</li>
<li><a href="{FEE_WORK}" rel="noopener">Indefinite leave to remain if you have a Skilled Worker, Health and Care Worker, T2 or Tier 2 visa, GOV.UK</a> (for the line on the Life in the UK test and the fee, read earlier on the same day for our page on ILR requirements)</li>
</ul>"""
    page("indefinite-leave-to-remain/", "Indefinite Leave to Remain (ILR): what it is, your rights and how to get it | Life UK Coach",
         "Indefinite leave to remain in GOV.UK's own words: what it means, what you can do with it, the ways to get it, how it can be lost and how it differs from citizenship.", body, head=ilrm_head)

    # ----- ILR application: how to apply, step by step (added 4 Dec 2026; 'ilr application' is searched 6,600 times a month, about £2.59 a click; three GOV.UK guides read that day) -----
    ILRA_DAY = "4 December 2026"
    ILRA_LONG = "https://www.gov.uk/long-residence"
    ilra_faq = [
        ("How do I apply for ILR?", f"Online, on GOV.UK. Its guide for workers says: \"You must apply online to settle in the UK.\" You fill in the form, pay the fee, then give your fingerprints and photo at an appointment and send in your documents. Read on {ILRA_DAY}."),
        ("When can I apply for ILR?", "For workers, GOV.UK says: \"The earliest you can apply is 28 days before you've been in the UK for 5 years on a qualifying visa.\" It adds: \"Your application may be refused if you apply earlier.\" Partners and parents on a family visa have the same 28 days. For long residence you can apply as soon as you meet all the requirements."),
        ("How long does an ILR application take?", "GOV.UK says: \"You'll usually get a decision within 6 months of providing your fingerprints and photo.\" A faster decision can be paid for on some routes."),
        ("How much does an ILR application cost?", "GOV.UK says: \"It costs £3,226 for each person applying.\" Having your fingerprints and photo taken is free."),
        ("Can I travel while my ILR application is being decided?", "No. GOV.UK says: \"You must not travel outside of the UK, Ireland, the Channel Islands or the Isle of Man until you get a decision. Your application will be withdrawn if you do.\""),
        ("Do I need the Life in the UK test before I apply for ILR?", "Most adults do. GOV.UK's guide for workers lists proof that \"you've passed the Life in the UK Test\" among the documents you may be asked for when you apply, so pass it before you start the form."),
    ]
    ilra_ld = {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ilra_faq]}
    ilra_head = '<script type="application/ld+json">' + json.dumps(ilra_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>ILR application: how to apply for indefinite leave to remain, step by step</h1>
<p class="lead">You apply for indefinite leave to remain (ILR) online, on GOV.UK. This page sets out when you can apply, the steps, what you will be asked for and how long it takes, in GOV.UK's own words. Read on GOV.UK on {ILRA_DAY}.</p>
<p class="note"><b>The short answer.</b> Apply <b>online on GOV.UK</b>. Workers, and partners and parents on a family visa, can apply <b>up to 28 days before</b> they reach their years in the UK, and no earlier. It costs <b>£3,226 for each person</b>. You then give your <b>fingerprints and photo</b> at an appointment, and a decision usually comes <b>within 6 months</b>. <b>Do not travel</b> outside the UK and Ireland while you wait. Most adults must have <b>passed the Life in the UK test</b> before they apply.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government and you cannot apply through this site. Your own case may differ: read GOV.UK's page for your own route, or ask a registered immigration adviser, before you apply.</p>
<h2>The application in 7 steps</h2>
<ol>
<li><b>Check your route and your date.</b> Each route has its own rules on years in the UK, days abroad and pay. <a href="../ilr-requirements/">ILR requirements, route by route</a>.</li>
<li><b>Pass the Life in the UK test.</b> Most adults need it, and you will be asked to show that you have passed. It can be done months ahead. <a href="../life-in-the-uk-test-for-ilr/">The test for ILR</a>.</li>
<li><b>Fill in the online form on GOV.UK.</b> GOV.UK says: "Once you've started your application, you can save your form and complete it later."</li>
<li><b>Pay the fee.</b> "You'll need to pay the fee as part of your application." It is £3,226 for each person.</li>
<li><b>Book your appointment.</b> "You'll be asked to make an appointment at a UK Visa and Citizenship Application Services (UKVCAS) service point to provide your biometric information (your fingerprints and a photo)."</li>
<li><b>Send your documents.</b> You can "upload them into the online service" or "have them scanned at your UKVCAS appointment".</li>
<li><b>Wait in the UK for the decision.</b> Usually within 6 months of giving your fingerprints and photo.</li>
</ol>
<h2>When you can apply</h2>
<div class="scroll"><table>
<tr><th>Your route</th><th>What GOV.UK says</th></tr>
<tr><td><b>Skilled Worker, Health and Care Worker, T2 or Tier 2 visa</b></td><td>"The earliest you can apply is 28 days before you've been in the UK for 5 years on a qualifying visa." "Your application may be refused if you apply earlier."</td></tr>
<tr><td><b>Partner or parent with a family visa</b></td><td>"The earliest you can apply is 28 days before you meet the requirements for time spent in the UK. Your application may be refused if you apply earlier."</td></tr>
<tr><td><b>Long residence (10 years)</b></td><td>"You can submit your application as soon as you meet all the eligibility requirements - you do not need to wait until your current visa expires." "You must be in the UK to apply."</td></tr>
</table></div>
<p>On the work and family routes GOV.UK adds: "Do not wait until your current visa expires. If your visa expires before you can apply for indefinite leave to remain, you'll need to renew it first."</p>
<h2>Pass the Life in the UK test before you start the form</h2>
<p>GOV.UK's guide for workers says: "You'll be told which documents you need to provide when you apply." Its first example is a document to show that "you've passed the Life in the UK Test". So the test is not something to leave until after you apply.</p>
<p>The test is 24 questions in 45 minutes, you need 75% to pass, and it costs £50 each time you book. You can fail and book again, but each try costs another £50 and takes time you may not have if your visa is close to its end. The same pass counts again if you apply for citizenship later.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test now</a></p>
{pack_box("../")}
<h2>What you will be asked for</h2>
<p>The online form tells you which documents you need. GOV.UK gives these examples.</p>
<div class="scroll"><table>
<tr><th>Your route</th><th>What GOV.UK says you may need to show</th></tr>
<tr><td><b>Work visa</b></td><td>That "you've passed the Life in the UK Test", that "you meet the salary requirements" and that "you're still needed for your job - your employer (sponsor) will need to provide a document confirming this".</td></tr>
<tr><td><b>Long residence</b></td><td>"a current passport or other valid travel ID" and "all the passports you've held during your time in the UK". Also either your biometric residence permit if you have one ("this can be expired") or online proof of your status with a share code if you have an eVisa.</td></tr>
</table></div>
<p>For long residence GOV.UK also says you need "a certified translation of any documents that are not in English or Welsh", and that you "may need to provide additional documents depending on your circumstances".</p>
<h2>The fee, and paying for a faster decision</h2>
<div class="scroll"><table>
<tr><th>What</th><th>Cost</th><th>What GOV.UK says</th></tr>
<tr><td><b>The application</b></td><td>£3,226 each</td><td>"It costs £3,226 for each person applying."</td></tr>
<tr><td><b>Fingerprints and photo</b></td><td>Free</td><td>"there's no fee for this"</td></tr>
<tr><td><b>Priority service</b> (work route)</td><td>£500 extra</td><td>A decision "within 5 working days".</td></tr>
<tr><td><b>Super priority service</b> (work route and long residence)</td><td>£1,000 extra</td><td>A decision "by the end of the next working day" after a weekday appointment, or 2 working days after a weekend one.</td></tr>
</table></div>
<p>For the family route GOV.UK says only: "You may be able to pay to get a faster decision." More on the sums, with family examples: <a href="../ilr-fee/">the ILR fee</a>.</p>
<h2>While you wait: do not travel</h2>
<ul>
<li><b>Stay put.</b> "You must not travel outside of the UK, Ireland, the Channel Islands or the Isle of Man until you get a decision. Your application will be withdrawn if you do."</li>
<li><b>No money back.</b> For long residence GOV.UK adds: "If you travel, your application will be withdrawn and you will not get a refund of your application fee."</li>
<li><b>It can take longer.</b> "You'll be contacted if your application is complex and will take longer", for example "if your supporting documents need to be verified", "if you need to attend an interview" or "if you have a criminal conviction".</li>
</ul>
<h2>Applying with your family</h2>
<ul>
<li><b>Work route.</b> "You can include your partner and children on your application if they're eligible." Each person pays the fee. A partner aged 18 to 64 must pass the Life in the UK test and meet the English language requirements.</li>
<li><b>Children.</b> "Any children aged 6 or over must provide biometric information if you're applying for them on your form."</li>
<li><b>Long residence.</b> "You cannot include your family members ('dependants') in your application." They apply separately if they are eligible.</li>
</ul>
<h2>If you are approved</h2>
<p>GOV.UK's long residence guide says: "You'll get an eVisa (a digital record of your identity and immigration status)." Your decision email or letter tells you how to get access to it, and "You'll need to create a UKVI account."</p>
<p>You can then work, run a business, study, use public services, and apply for British citizenship, "usually after a minimum of 12 months". <a href="../indefinite-leave-to-remain/">What indefinite leave to remain gives you, and how it can be lost</a> · <a href="../british-citizenship-application/">How to apply for British citizenship</a></p>
<h2>What the pages do not say</h2>
<ul>
<li>They give no full list of documents: GOV.UK says you are told which ones when you apply. So we print no checklist of documents here.</li>
<li>They do not say what happens to your fee if you are refused, except that it is not refunded if you travel on the long residence route.</li>
<li>We read the guides for workers and for long residence in full, and the first part of the family guide. We did not read the family guide's pages for each kind of relative, or the guides for other routes.</li>
<li>The three guides carried no notice of a change to the rules on {ILRA_DAY}. That is not a promise that none is coming: read your route's page again close to the day you apply.</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in ilra_faq) + f"""
<p><a href="../ilr-requirements/">ILR requirements, route by route</a> · <a href="../ilr-fee/">The ILR fee: £3,226 each</a> · <a href="../indefinite-leave-to-remain/">Indefinite leave to remain, explained</a> · <a href="../life-in-the-uk-test-for-ilr/">The Life in the UK test for ILR</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {ILRA_DAY}.</p>
<ul>
<li><a href="{FEE_WORK}" rel="noopener">Indefinite leave to remain if you have a Skilled Worker, Health and Care Worker, T2 or Tier 2 visa, GOV.UK</a> (all six parts)</li>
<li><a href="{ILRA_LONG}" rel="noopener">Indefinite leave to remain if you've been in the UK for 10 years (long residence), GOV.UK</a> (all six parts)</li>
<li><a href="{FEE_FAMILY}" rel="noopener">Indefinite leave to remain if you have family in the UK, GOV.UK</a> (the first part only)</li>
</ul>"""
    page("ilr-application/", "ILR Application: how to apply, when, the fee and how long it takes | Life UK Coach",
         "How to apply for indefinite leave to remain in 7 steps, in GOV.UK's own words: when you can apply, £3,226 each, fingerprints and photo, and a decision usually within 6 months.", body, head=ilra_head)

    # ----- Guide: can you take the test online? (added 4 Dec 2026) -----
    ONL_DAY = "4 December 2026"
    onl_faq = [
        ("Can I take the Life in the UK test online?", f"GOV.UK does not offer it. You book online, but GOV.UK says \"You can choose where to take your test when you book\" and \"There are over 30 test centres in the UK\". Nothing on its pages says the test can be taken online or at home. Read on {ONL_DAY}."),
        ("Can I take the Life in the UK test at home?", "Nothing on GOV.UK's pages says so. Its page on the test day speaks only of \"the centre\", where your ID is checked and your photo is taken."),
        ("What part of the Life in the UK test is done online?", "The booking. GOV.UK says: \"You must book your test online at least 3 days in advance. It costs £50.\" You can also practise online, on sites like this one, but practice is not the real test."),
        ("Is there a free Life in the UK test online?", f"Free practice tests, yes: this site has {len(tests)} of them, with 24 questions each, and you need no account. The real test is never free: GOV.UK says it costs £50."),
        ("Is Life UK Coach an app?", "No. It is a website that works in the browser on a phone, a tablet or a computer. There is nothing to download and nothing to sign up for."),
        ("Can I get my result online?", "GOV.UK's page on the test day says that if you pass you get a 'unique reference number', which you need for your citizenship or settlement application. It does not say how the result reaches you if you fail."),
    ]
    onl_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in onl_faq]}
    onl_head = '<script type="application/ld+json">' + json.dumps(onl_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>Life in the UK test online: what you can do online, and what you cannot</h1>
<p class="lead">You book the test online and you can practise online. The test itself is taken at a test centre. Every official fact here was read on GOV.UK on {ONL_DAY}.</p>
<p class="note"><b>The short answer.</b> <b>Booking: online</b>, on GOV.UK only, at least 3 days ahead, £50. <b>Practising: online</b>, free, here, as often as you like. <b>The real test: at a test centre</b> you choose when you book. Nothing on GOV.UK says you can take it online or at home.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Start a free practice test online now</a></p>
<p class="small">We are not the government and this is not the real test. No sign-up, no download, and it works on a phone.</p>
<h2>Online or in person, part by part</h2>
<div class="scroll"><table>
<tr><th>Part</th><th>Online?</th><th>What GOV.UK says</th></tr>
<tr><td><b>Booking</b></td><td>Yes, and only online</td><td>"You must book your test online at least 3 days in advance. It costs £50."</td></tr>
<tr><td><b>Paying</b></td><td>Yes, when you book</td><td>You need an email address, a debit or credit card and an accepted form of ID to book.</td></tr>
<tr><td><b>Practising</b></td><td>Yes</td><td>GOV.UK says the test is based on the official handbook. Practice sites like ours are not official.</td></tr>
<tr><td><b>The test itself</b></td><td>No: at a test centre</td><td>"There are over 30 test centres in the UK." "You can choose where to take your test when you book."</td></tr>
<tr><td><b>ID check and photo</b></td><td>No: at the centre</td><td>"You must bring the same ID that you used to book the test." "Your photo will also be taken on the day to confirm your ID."</td></tr>
</table></div>
<h2>Practise online, free</h2>
<p>This is the part you can do today, from your sofa. Our practice tests copy the shape of the real one: GOV.UK says "You have 45 minutes to answer 24 questions" and "You must score 75% or more to pass the test". That is 18 right out of 24.</p>
<ul>
<li><b>{len(tests)} free practice tests</b>, 24 questions each, with a plain-English reason after every answer.</li>
<li><b>Practice mode or timed exam mode</b>, with 45 minutes on the clock.</li>
<li><b>No account, no download.</b> It opens in the browser on any phone or computer, and your scores stay on your own device.</li>
</ul>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Free practice test 1</a> <a class="btn" href="../life-in-the-uk-test-questions-and-answers/">30 questions with the answers shown</a></p>
<p>Our questions are written by us from the topics of the official handbook. They are not the real test questions: nobody outside the test has those.</p>
{pack_box("../")}
<h2>Book online, on GOV.UK only</h2>
<p>The real test is booked through GOV.UK, which calls its page the only official government service for booking. It costs £50 for each booking, and you must book at least 3 days ahead. If a website other than GOV.UK offers to book the test for you, or asks for more than £50, go back to GOV.UK and start there.</p>
<p><a href="{GOV}" rel="noopener">Book the Life in the UK Test on GOV.UK</a> · <a href="../how-to-book-the-life-in-the-uk-test/">How to book, step by step</a> · <a href="../life-in-the-uk-test-fee/">The fee, retakes and refunds</a></p>
<h2>The test itself: at a test centre</h2>
<p>GOV.UK says there are over 30 test centres in the UK and that you choose yours when you book. On the day:</p>
<ul>
<li>"You must bring the same ID that you used to book the test. This must be your original ID, not a copy or screenshot."</li>
<li>"Your photo will also be taken on the day to confirm your ID."</li>
<li>"You cannot bring children or other family members with you to the centre."</li>
</ul>
<p>If getting to a centre or using it is hard for you, GOV.UK says you can make special requests when you book, for example if you have a disability and need extra equipment or help getting into the centre.</p>
<p><a href="../life-in-the-uk-test-centres/">Test centres: how to find and choose one</a> · <a href="../what-to-bring-to-the-life-in-the-uk-test/">What to bring on the day</a></p>
<h2>What GOV.UK does not say</h2>
<ul>
<li>It does not say the test can be taken online, by video or at home, and it does not say that it cannot. It only describes taking it at a centre.</li>
<li>It does not say how you are told if you fail. It says: "You can rebook the test as many times as you need. You'll have to pay each time."</li>
</ul>
<h2>Common questions</h2>
""" + "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in onl_faq) + f"""
<p><a href="../how-the-life-in-the-uk-test-works/">How the test works, step by step</a> · <a href="../life-in-the-uk-test-pass-mark/">Pass mark and number of questions</a> · <a href="../how-hard-is-the-life-in-the-uk-test/">How hard is the test?</a></p>
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {ONL_DAY}.</p>
<ul>
<li><a href="{GOV}" rel="noopener">Book the Life in the UK Test, GOV.UK</a></li>
<li><a href="{GOV}/what-happens-test" rel="noopener">What happens at the test, GOV.UK</a></li>
</ul>"""
    page("life-in-the-uk-test-online/", "Life in the UK Test Online: free practice, and where the real test is taken | Life UK Coach",
         "Can you take the Life in the UK test online? You book online and can practise online free, but GOV.UK describes taking the test at one of over 30 test centres.", body, head=onl_head)

    # ----- Pass Pack sales page -----
    seller = SHOPCFG.get("_seller") or {}
    who = ""
    if seller.get("name"):
        who = ('<h2 id="seller">Who you are buying from</h2>\n<div class="sample"><p><b>' + e(seller["name"]) + "</b>, trading as " + NAME + "<br>" +
               "<br>".join(e(p.strip()) for p in seller.get("address", "").split(",") if p.strip()) + "</p>" +
               (f'<p>Email: <a href="mailto:{e(CFG["email"])}">{e(CFG["email"])}</a></p>' if CFG.get("email") else
                "<p>After you buy, reply to your payment receipt email and it reaches us.</p>") + "</div>")
    if ON_SALE:
        buy = f'<p><a class="btn big buy" data-count="buy" href="{e(CFG["pay_link"])}" rel="noopener">Buy the Pass Pack, {PRICE}</a></p><p class="small">One payment. No subscription. Card payment is taken by Stripe. You are sent straight to your tests after paying.</p>'
        lead = f"{PACK['tests']} more full practice tests and {PACK['notes_pages']} pages of printable revision notes. One payment of {PRICE}."
        inside = f"""<ul>
<li><b>{PACK["tests"]} more full practice tests.</b> {PACK["questions"]} questions that are not in the free tests, each with a plain-English explanation. Practice mode and timed exam mode, the same as the free tests.</li>
<li><b>Printable revision notes ({PACK["notes_pages"]} pages, PDF).</b> The dates, kings and queens, people, places, festivals and numbers to remember, set out as lists you can read on the bus the night before.</li>
<li><b>Yours to keep.</b> Bookmark the page you are sent to after paying and it opens again on any phone or computer. Tests we add to the pack later are included.</li>
</ul>"""
    else:
        buy = '<p class="note"><b>Not on sale yet.</b> The Pass Pack is being finished. The free practice tests are open now.</p>'
        lead = "More full practice tests and printable revision notes, for one small payment. Not on sale yet."
        inside = """<ul>
<li><b>More full practice tests</b>, with questions that are not in the free tests, each with a plain-English explanation.</li>
<li><b>Printable revision notes (PDF)</b> with the dates, people, places and numbers to remember.</li>
</ul>"""
    body = f"""<h1>The Life UK Coach Pass Pack</h1>
<p class="lead">{lead}</p>
{buy}
<h2>What is in it</h2>
{inside}
<h2>Try before you buy</h2>
<p>The free tests are the same kind of thing as the tests in the pack. <a href="../life-in-the-uk-practice-test-1/">Do a free test first</a>. If you like how it works, the pack gives you more of it.</p>
<h2>Straight talk</h2>
<ul>
<li><b>We cannot promise you will pass.</b> Nobody honestly can. Practice makes it more likely, and the real test costs £50 each time you take it.</li>
<li><b>These are not the real test questions.</b> Nobody outside the test has those. Ours are written by us from the topics of the official handbook.</li>
<li><b>It does not replace the official handbook.</b> You are only tested on that book. Use the pack to find what you have not remembered yet.</li>
<li><b>We are not official.</b> We are not the government, the Home Office or the company that runs the test.</li>
</ul>
<h2>How buying works</h2>
<ol>
<li>Press the buy button. You go to a secure payment page run by Stripe.</li>
<li>Pay {PRICE} by card. That is the whole price. Nothing is added.</li>
<li>You are sent straight to your Pass Pack page. Your tests open there, and you can save the revision notes.</li>
<li>Bookmark that page. It is your way back in.</li>
</ol>
<p><b>14-day money-back promise.</b> If the pack is not what you expected, ask within 14 days of paying and you get your money back.</p>
{who}
{buy if ON_SALE else ""}"""
    press = ""
    if ON_SALE:
        press = ("<script>(function(){try{if(location.hostname!=='" + HOST + "'||navigator.webdriver)return;var d=0;document.addEventListener('click',function(ev){var a=ev.target&&ev.target.closest?ev.target.closest('a[data-count=buy]'):null;if(!a||d)return;d=1;"
                 "try{fetch('https://abacus.jasoncameron.dev/hit/" + COUNT_SPACE + "/pass-pack-buy-press',{mode:'no-cors',credentials:'omit',keepalive:true}).catch(function(){});}catch(x){}},true);}catch(e){}})();</script>")
    page("pass-pack/", f"Life in the UK Test Pass Pack: more practice tests and revision notes | Life UK Coach", lead, body, script=press)

    # ----- Pass Pack: the page a buyer is sent to -----
    files = PACK.get("files") or {}
    data = {"bank": (files.get("bank") or {}).get("file", ""), "notes": files.get("notes") or {}, "store": "luc-pass-pack-key",
            "pass": PASS_MARK, "minutes": 45}
    body = """<h1>Your Pass Pack</h1>
<div id="open"><p>This page opens after you pay.</p></div>
<div id="quiz" class="quiz"></div>
<noscript><p class="note">This page needs JavaScript switched on to open your tests.</p></noscript>"""
    script = f'<script>window.LUC_PACK={json.dumps(data)};</script>\n<script src="../../quiz.js?v={JS_V}"></script>\n<script src="../../pack.js?v={JS_V}"></script>'
    page("pass-pack/open/", "Your Pass Pack | Life UK Coach", "The page a buyer is sent to after paying for the Pass Pack.", body, script=script, index=False)

    # ----- British citizenship referees (added 4 Dec 2026; 'british citizenship referees' is searched about 1,900 times a month, about £2.41 a click; Guide AN, July 2026, read that day) -----
    REF_DAY = "4 December 2026"
    REF_GUIDE = "https://assets.publishing.service.gov.uk/media/6a4d01bdb7203c4c023fd310/Guide_AN_-_July_2026.pdf"
    ref_faq = [
        ("How many referees do you need for British citizenship?", "Two. Guide AN says: \"Your application must be endorsed by 2 referees.\""),
        ("Who can be a referee for British citizenship?", "One referee can be of any nationality but must be a professional person, such as a minister of religion, a civil servant, or a member of a professional body such as an accountant or a solicitor. The other must hold a British citizen passport and be either a professional person or over the age of 25."),
        ("How long must a referee have known you?", "Guide AN says: \"Each referee must have known you for at least 3 years.\""),
        ("Can a family member be a referee?", "No. A referee must not be related to you, and must not be related to the other referee."),
        ("Can my solicitor be my referee?", "Not if they are representing you with this application. Guide AN says a referee must not be \"your solicitor or agent representing you with this application\"."),
        ("Can a referee have a criminal record?", "Guide AN says: \"We will not usually accept a referee who has been convicted of an imprisonable offence during the last 10 years.\" The Home Office may check that referees have no unspent convictions."),
    ]
    ref_ld = {"@context": "https://schema.org", "@type": "FAQPage",
              "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ref_faq]}
    ref_head = '<script type="application/ld+json">' + json.dumps(ref_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>British citizenship referees: who can sign for you</h1>
<p class="lead">Your application for British citizenship (form AN) must be backed by two referees. This page sets out who can be one and who cannot, in the Home Office's own words from Guide AN (July 2026), read on {REF_DAY}.</p>
<p class="note"><b>The short answer.</b> You need <b>2 referees</b>, and each must have <b>known you for at least 3 years</b>. <b>One</b> can be any nationality but must be a <b>professional person</b>. <b>The other</b> must hold a <b>British citizen passport</b> and be either a professional person <b>or over 25</b>. Neither can be <b>related to you</b> or to each other, <b>your solicitor or agent</b> on this application, or <b>employed by the Home Office</b>.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government and you cannot apply through this site. Read Guide AN yourself, or ask a registered immigration adviser, before you apply.</p>
<h2>The two referees side by side</h2>
<div class="scroll"><table>
<tr><th></th><th>Referee 1</th><th>Referee 2</th></tr>
<tr><td><b>Nationality</b></td><td>Any</td><td>Must hold a British citizen passport</td></tr>
<tr><td><b>Who they are</b></td><td>Must be a professional person</td><td>A professional person, or anyone over the age of 25</td></tr>
<tr><td><b>How long they have known you</b></td><td>At least 3 years</td><td>At least 3 years</td></tr>
</table></div>
<h2>What counts as a "professional person"</h2>
<p>Guide AN says a professional person "could include":</p>
<ul>
<li>a minister of religion</li>
<li>a civil servant</li>
<li>a member of a professional body such as an accountant or a solicitor (but not one who is representing you with this application)</li>
</ul>
<p>The words "could include" mean the list is examples, not a complete list. Guide AN gives no longer list, so we do not add to it here. If you are unsure whether someone counts, read Guide AN or ask a registered adviser.</p>
<h2>Who cannot be a referee</h2>
<p>Guide AN says each referee must not be:</p>
<ul>
<li>related to you</li>
<li>related to the other referee</li>
<li>your solicitor or agent representing you with this application</li>
<li>employed by the Home Office</li>
</ul>
<p>It also says: "We will not usually accept a referee who has been convicted of an imprisonable offence during the last 10 years."</p>
<h2>Checks on referees</h2>
<p>Guide AN says: "Checks may be carried out to ensure that the referees do not have unspent convictions and are qualified to act for you and that their signatures are genuine." Giving false information knowingly or recklessly is a criminal offence, with up to 3 months in prison, a fine of up to £5,000, or both.</p>
<h2>Before you ask your referees</h2>
<p>Most people who apply for citizenship must also have passed the Life in the UK test. The application fee is far more than the £50 test fee, so it pays to have the pass in hand first. <a href="../british-citizenship-requirements/">British citizenship requirements, the full list</a> · <a href="../british-citizenship-application/">How to apply for British citizenship</a></p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test now</a></p>
{pack_box("../")}
<h2>Common questions</h2>
{"".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in ref_faq)}
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {REF_DAY}.</p>
<ul>
<li><a href="{REF_GUIDE}" rel="noopener">Guide AN: Naturalisation booklet, the requirements and the process (July 2026), GOV.UK</a>, section "Referees"</li>
</ul>"""
    page("british-citizenship-referees/", "British Citizenship Referees: who can sign your form AN | Life UK Coach",
         "Who can be a referee for British citizenship: 2 referees who have known you 3 years, one a professional person, one a British passport holder. From Guide AN.", body, head=ref_head)

    # ----- New ILR rules / earned settlement (added 4 Dec 2026; 'new ilr rules' about 6,600 searches a month, 'earned settlement' 5,400; government response CP 1707 of 2 Nov 2026, read that day) -----
    ES_DAY = "4 December 2026"
    ES_RESP = "https://www.gov.uk/government/consultations/earned-settlement/outcome/a-fairer-pathway-to-settlement-government-response-to-the-consultation"
    ES_PAGE = "https://www.gov.uk/government/consultations/earned-settlement"
    es_faq = [
        ("Is the ILR qualifying period going up to 10 years?", "The government has decided that the starting point for settlement will move to 10 years, with shorter and longer paths. Its response of 2 November 2026 is policy: it takes effect only when the Immigration Rules are changed, and the response gives no start date."),
        ("Will I still need the Life in the UK test for ILR?", "Yes. The response says: \"Under Earned Settlement, the Life in the UK test requirement will continue, with the existing exemptions.\" It adds that the government is reviewing the test."),
        ("What English level will be needed for ILR?", "B2, up from B1 today, with the existing exemptions for children, people aged 65 and over, and people unable to meet it because of a physical or mental condition."),
        ("Who can still settle after 5 years?", "Under the response: people earning at least £50,271; eligible health and education workers on national pay scales; partners, parents and children of British citizens; UK Ancestry; and some care and public service workers who came before May 2025. Each must meet the other settlement requirements."),
        ("Is the Long Residence route closing?", "Yes, under the response: \"Under Earned Settlement, the Long Residence route will close.\""),
        ("Do the new rules apply to people already in the UK?", "The response says people already in the UK do not have an automatic right to settle under the rules that applied when they arrived. It gives targeted transitional arrangements for some groups, such as care workers who entered the route before May 2025."),
    ]
    es_ld = {"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in es_faq]}
    es_head = '<script type="application/ld+json">' + json.dumps(es_ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<h1>New ILR rules (earned settlement): what is decided and what is not</h1>
<p class="lead">On 2 November 2026 the government published its response to the earned settlement consultation (A Fairer Pathway to Settlement, CP 1707). This page sets out what it decided, in the government's own words where we can, read on GOV.UK on {ES_DAY}.</p>
<p class="note"><b>The short answer.</b> These are <b>decided policy, not yet law</b>. They take effect only when the Immigration Rules are changed, and the response gives <b>no start date</b>. Until then, today's rules apply. One thing does not change: the <b>Life in the UK test stays</b> a requirement for settlement.</p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Try a free Life in the UK test</a></p>
<p class="small">This page is general information, not immigration advice. We are not the government. Read the response yourself, or ask a registered immigration adviser, about your own case.</p>
<h2>What is decided, and what is still to come</h2>
<div class="scroll"><table>
<tr><th>Point</th><th>Status on {ES_DAY}</th></tr>
<tr><td>Starting point for settlement moves from 5 to 10 years</td><td>Decided (response, 2 Nov 2026). Not yet in the Immigration Rules</td></tr>
<tr><td>Life in the UK test still required</td><td>Decided. The test itself is being reviewed</td></tr>
<tr><td>English at B2 instead of B1</td><td>Decided. Not yet in the Immigration Rules</td></tr>
<tr><td>Earnings of at least £12,571 a year for at least 3 years</td><td>Decided. Not yet in the Immigration Rules</td></tr>
<tr><td>Long Residence route closes</td><td>Decided. Not yet in the Immigration Rules</td></tr>
<tr><td>Start date</td><td>Not given. The government says it will publish further guidance before the changes start</td></tr>
<tr><td>Which benefits count as public funds for the new rules</td><td>Still to be set out</td></tr>
</table></div>
<h2>The minimum standards everyone must meet</h2>
<p>The response says all applicants will need to:</p>
<ul>
<li>show good character and suitability</li>
<li>have no outstanding government debt (including NHS debt, unpaid tax and National Insurance)</li>
<li>show strong English (B2)</li>
<li>show that they have <b>passed the Life in the UK test</b></li>
<li>show sustained contribution to the UK</li>
</ul>
<p>On crime, it says: "Any adult applicant with a criminal record in the UK will be refused settlement."</p>
<h2>How long it takes: faster and slower paths</h2>
<div class="scroll"><table>
<tr><th>Who</th><th>Qualifying period in the response</th></tr>
<tr><td>Earning at least £125,141 a year</td><td>3 years</td></tr>
<tr><td>Earning at least £50,271 a year</td><td>5 years</td></tr>
<tr><td>Eligible health and education workers on national pay scales (for example doctors, nurses and teachers)</td><td>5 years</td></tr>
<tr><td>Partners, parents and children of British citizens, and UK Ancestry</td><td>5 years</td></tr>
<tr><td>Default, earning at least £12,571 a year</td><td>10 years</td></tr>
<tr><td>Specified immigration breaches as an adult (for example overstaying)</td><td>20 years</td></tr>
</table></div>
<p>The earnings figures follow the income tax thresholds and will move if those change. Children, people aged 65 and over, and people who cannot meet the earnings test because of a physical or mental condition are exempt from it.</p>
<h2>Families</h2>
<p>The response says a partner who arrives with the main applicant can still settle at the same time, if they meet the requirements. A partner who joins later must complete the same qualifying period. Children under 18 can still settle with their parents and do not need the Life in the UK test.</p>
<h2>People already in the UK</h2>
<p>The response says being in the UK "does not give someone an automatic right to settle under the rules that existed when they first arrived". It keeps a 5-year path for some groups who came before the White Paper of May 2025, including care workers who meet the salary (£25,000 a year), sponsorship and work rules, and some health and education workers below degree level on national pay scales.</p>
<h2>What to do now</h2>
<p>Whatever the new rules turn out to be, the Life in the UK test stays. GOV.UK gives no end date for a pass, so passing it now is one step you can take off the list today. <a href="../indefinite-leave-to-remain/">ILR explained</a> · <a href="../ilr-requirements/">ILR requirements under today's rules</a> · <a href="../life-in-the-uk-test-for-ilr/">The test for ILR</a></p>
<p><a class="btn" href="../life-in-the-uk-practice-test-1/">Take a free practice test now</a></p>
{pack_box("../")}
<h2>Common questions</h2>
{"".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in es_faq)}
<h2 id="sources">Official pages this guide is based on</h2>
<p>Read on {ES_DAY}.</p>
<ul>
<li><a href="{ES_RESP}" rel="noopener">A Fairer Pathway to Settlement: Government response to the consultation (CP 1707, 2 November 2026), GOV.UK</a></li>
<li><a href="{ES_PAGE}" rel="noopener">Earned settlement consultation page, GOV.UK</a> (page history: government response added 2 November 2026)</li>
</ul>"""
    page("new-ilr-rules-earned-settlement/", "New ILR Rules 2026: Earned Settlement, What Is Decided | Life UK Coach",
         "The new ILR rules (earned settlement): 10 years as the starting point, B2 English, the Life in the UK test kept. What the government decided on 2 Nov 2026, and what is not yet law.", body, head=es_head)

    # ----- About -----
    body = f"""<h1>About Life UK Coach</h1>
<p class="lead">An independent practice site for people getting ready for the Life in the UK test.</p>
<h2>Who runs it</h2>
<p>{NAME} is one of the websites of <a href="https://autonomousventurelab.co.uk/" rel="noopener">Autonomous Venture Lab</a>, a small independent UK venture studio. {("It is a trading name of " + e(seller["name"]) + ", a sole trader.") if seller.get("name") else ""}</p>
<h2>What it is not</h2>
<p>It is not run by the government, the Home Office or the company that runs the test. It is not the official practice material and it does not have the real test questions. The only official place to book the test is <a href="{GOV}" rel="noopener">GOV.UK</a>, and the only thing you are tested on is the official handbook, sold by <a href="{SHOP}" rel="noopener">the official shop</a>.</p>
<h2>How the questions are written</h2>
<p>Our questions and explanations are written by us, with the help of AI, from the topics covered by the official handbook, and then checked. If you think one is wrong, it may be. Trust the handbook over us, and please tell us so we can fix it.</p>
<h2>Your privacy</h2>
<ul>
<li>No sign-up and no cookies.</li>
<li>Your answers and scores are kept only in your own browser, on your own phone or computer. They are never sent to us.</li>
<li>We count how many times each page is opened, and how many times the buy button is pressed, with a free counting service. It collects nothing about you.</li>
<li>If you buy the Pass Pack, the payment is taken by Stripe. We never see your card details.</li>
</ul>
<h2>What it costs</h2>
<p>The practice tests, the study notes and the question pages on this site are free. The <a href="../pass-pack/">Pass Pack</a> is the one thing we sell.</p>"""
    page("about/", "About Life UK Coach", "Who runs Life UK Coach, how the practice questions are written, what the site is not, and your privacy.", body)

    # ----- The "page not found" page (404.html) and robots.txt -----
    page("", "Page not found | Life UK Coach",
         "That page is not on Life UK Coach. Here are the free Life in the UK practice tests and study notes.",
         f"""<h1>We could not find that page</h1>
<p class="lead">The address may have been typed wrongly, or the page may have moved. Everything on Life UK Coach is one press away from here.</p>
<ul>
<li><a href="{BASE}life-in-the-uk-practice-test-1/">Free practice test 1</a></li>
<li><a href="{BASE}study/">Study notes, chapter by chapter</a></li>
<li><a href="{BASE}how-the-life-in-the-uk-test-works/">How the test works</a></li>
<li><a href="{BASE}">Home page</a></li>
</ul>""", not_found=True)
    with open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n")

    # ----- Page list -----
    urls = "\n".join(f"<url><loc>{BASE}{p}</loc><lastmod>{CHECKED_ISO}</lastmod></url>" for p in PAGES)
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n")
    print(f"Life UK Coach: {len(PAGES)} pages, {len(tests)} free tests ({n_free} questions in tests, {len(free)} free questions in all). "
          f"Pass Pack on sale: {'yes' if ON_SALE else 'no'}.")


def file_v(name):
    return hashlib.sha256(open(os.path.join(OUT, name), "rb").read()).hexdigest()[:8]


CSS_V = file_v("style.css")
JS_V = hashlib.sha256((file_v("quiz.js") + file_v("pack.js")).encode()).hexdigest()[:8]

if __name__ == "__main__":
    build()

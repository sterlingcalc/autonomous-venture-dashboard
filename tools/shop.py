"""The paid pack each lab website sells: its sales page, buy buttons and download page.

Both site build scripts import this. What is on sale, the price and the pay link are in tools/shop.config.json.
The packs themselves are NOT in this repository, because it is public. Only locked copies are
(sites/<site>/<folder>/files/*.bin). The download page unlocks them in the buyer's browser with a key that is
part of the address Stripe sends the buyer to after paying. That key is never written into this repository.
See CLAUDE.md, "Paid packs".
"""
import html
import json
import os
import struct

e = html.escape
CFG = json.load(open(os.path.join(os.path.dirname(__file__), "shop.config.json"), encoding="utf-8"))
# The name of each site's set of free counters (see "Page view counts" in CLAUDE.md). The sales page uses it
# to count presses of the buy button and of the free sample, so an advert test can be judged step by step.
SPACES = {k: v["space"] for k, v in json.load(open(os.path.join(os.path.dirname(__file__), "page-views.config.json"), encoding="utf-8"))["sites"].items()}


def price(site):
    p = CFG[site]["price_gbp"]
    return "£" + (str(int(p)) if float(p) == int(p) else f"{p:.2f}")


def on_sale(site):
    return bool(CFG[site].get("pay_link"))


COPY = {
    "fair-notice": {
        "who": "For landlords",
        "cta": "24 letters, checklists and record sheets for the renting rules that began on 1 May 2026. Rent increases, pet requests, rent arrears, notices and the landlord register.",
        "nav": "Landlord pack",
        "try_who": "Are you the landlord?",
        "try_line": "Get our first rent arrears letter, a friendly reminder, free. It is a Word file you can edit, and one of the {n} files in the Landlord Paperwork Pack. There is nothing to sign up for.",
        "try_button": "Get the free letter",
        "start": ("Landlord? Start here.", "landlord-checklist-renters-rights-act/",
                  "The checklist for private landlords", "puts every rule on this site in one list."),
        "footer": "The guides and checkers are free. We also sell a paperwork pack for landlords.",
        "title": "Landlord Paperwork Pack: 24 letters and checklists",
        "desc": "24 Word and Excel letters, checklists and records for private landlords in England, written for the rules from 1 May 2026. One payment, instant download.",
        "h1": "Landlord Paperwork Pack for the new renting rules",
        "lead": "24 ready-to-use letters, checklists and record sheets for private landlords in England, written for the renting rules that began on 1 May 2026. One payment of {price}. Download it straight away.",
        "covers": "Private renting in England",
        "checked_by": "GOV.UK",
        # Sales test of 4 Dec 2026 (judged on 11 Dec): all 10 paid clicks came from searches for Form 4A, and none
        # pressed the free sample or the buy button. So the page opens with Form 4A: what it is, the official form,
        # the three files that go with it, then the free file and the buy button. Facts read on GOV.UK on "read".
        # Take "open" away to get the page as it was before the test.
        "open": {
            "h1": "Putting the rent up with Form 4A? Here is the paperwork that goes with it",
            "lead": "Form 4A is the official notice a private landlord in England uses to propose a new rent. The form is free on GOV.UK. This pack gives you the checklist, the cover letter and the evidence sheet that go with it, and {rest} more files for the renting rules that began on 1 May 2026. One payment of {price}.",
            "read": "4 December 2026",
            "form_url": "https://www.gov.uk/guidance/assured-tenancy-forms#Form4A",
            "guide": ("how-to-increase-rent-form-4a/", "how to put the rent up with Form 4A, step by step"),
            "facts": [
                "GOV.UK says to use Form 4A if you are a landlord of a privately rented property and want to propose a new rent.",
                "You must give your tenant the completed form at least 2 months before you want the new rent to start.",
                "GOV.UK says you need to do this every time you put the rent up, even if you have already agreed the increase with your tenants.",
            ],
            "files_h": "The three Form 4A files in the pack",
            "files": [
                ("Checklist for Form 4A, question by question", "Go through it before you give the form, so a wrong date or a missed box does not cost you the increase."),
                ("Cover letter to send with Form 4A", "A Word letter that tells your tenant what the form is and when the new rent starts."),
                ("Market rent evidence sheet", "A place to keep the rents of homes like yours, in case your tenant asks the tribunal to decide the rent."),
            ],
            "sample_h": "See how the files are written before you pay",
        },
        "inside": [
            ("The rules in short", ["The new rules at a glance: every key number and date on two pages"]),
            ("Putting the rent up", ["Checklist for Form 4A, question by question", "Letter: let's talk about the rent", "Cover letter to send with Form 4A", "Market rent evidence sheet, in case the tenant goes to the tribunal"]),
            ("When a tenant asks for a pet", ["Letter asking for more details", "Letter saying yes", "Letter saying no, with the reasons that may be fair and the ones that usually are not"]),
            ("Rent arrears", ["Three letters, from a friendly reminder to the last one before a notice", "Repayment plan agreement", "Arrears log in Excel that works out the 3 months' rent test for you"]),
            ("Getting the home back", ["Which reason and how much notice: the 13 reasons private landlords use most", "Checklist before you give Form 3A", "Cover letter to send with Form 3A", "A record of how and when you gave a notice"]),
            ("When the tenant leaves", ["Reply to a tenant's notice to leave", "Agreement to end the tenancy early"]),
            ("Letting a home", ["Advert and offers checklist for the ban on bidding wars", "Money before move-in: what you can and cannot take"]),
            ("Landlord register", ["Checklist with every region's opening and closing dates", "Key dates tracker for all your tenancies, in Excel"]),
        ],
        "previews": ["A cover letter to send with Form 4A", "A letter refusing a pet, with the note that tells you which reasons are fair", "The checklist before you give Form 3A"],
        "why_h": "Why pay when the forms are free?",
        "why": [
            "The official forms, Form 4A and Form 3A, are free on GOV.UK, and our guides and checkers are free too. They stay free.",
            "This pack is the paperwork around the forms: the letter that goes with each one, the checklist that catches a mistake before it costs you months, and the record that proves when and how the tenant got it.",
            "Every letter is a Word file you can edit, with the parts to fill in marked in yellow and a short note for you on what the rules say.",
            "Every fact in it was checked against GOV.UK on {checked}.",
        ],
        "not": [
            "It is not legal advice, and it is not from the government. For a possession claim or anything with a lot at stake, speak to a solicitor or a landlord association.",
            "It does not include the official forms. Always get those fresh from GOV.UK, and do not change their wording.",
            "It covers private renting in England only. The rules are different in Wales, Scotland and Northern Ireland, and for social housing.",
        ],
        "faq": [
            ("What format are the files?", "22 Word files (.docx) and 2 Excel files (.xlsx), plus one PDF with the whole pack to read or print. They open in Word, Excel, Google Docs, Pages, Numbers and LibreOffice."),
            ("Can I use the letters for more than one property?", "Yes. Use them for all your own lettings, as often as you like. Please do not sell them on or share them publicly."),
            ("Does it include Form 4A and Form 3A?", "No. Those are free on GOV.UK and must be used with the wording unchanged, so the pack links to them. It gives you the checklist, the cover letter and the record sheet that go with each."),
            ("Is this legal advice?", "No. It is general information and plain-English paperwork, checked against GOV.UK. A court or tribunal makes the final decision in any dispute."),
            ("Can I see a file before I pay?", "Yes. One file is free to download on this page, with nothing to sign up for. Three more pages are shown as pictures."),
            ("What if it is not what I need?", "Reply to your payment receipt within 14 days and ask for your money back."),
            ("Does it cover Wales or Scotland?", "No. It is for private renting in England only."),
        ],
    },
    "job-rights-check": {
        "who": "For employers",
        "cta": "19 letters, forms and checklists for the 6-month unfair dismissal rule that is due to start on 1 January 2027. Probation plans and reviews, fair warnings, dismissal and appeal letters.",
        "nav": "Employer kit",
        "try_who": "Do you employ people?",
        "try_line": "Get our letter inviting a new starter to a probation review, free. It is a Word file you can edit, and one of the {n} files in the Six-Month Rule Kit. There is nothing to sign up for.",
        "try_button": "Get the free letter",
        "start": ("Employer? Start here.", "employers-unfair-dismissal-2027/",
                  "The guide for small employers", "sets out what to do before 1 January 2027."),
        "footer": "The guides and calculators are free. We also sell a kit of letters and checklists for small employers.",
        "title": "Six-Month Rule Kit: probation and dismissal letters",
        "desc": "19 Word and Excel letters, forms and checklists for small employers, written for the 6-month unfair dismissal rule due on 1 January 2027. Instant download.",
        # Sales test of 7 Dec 2026 (judged 14 Dec): before it, 31 sales page views, 0 free sample, 0 buy presses.
        # One change: the headline names the problem instead of the product. Old: "The Six-Month Rule Kit for small employers".
        "h1": "Staff can claim unfair dismissal after 6 months from 1 January 2027: the paperwork to get probation right",
        "lead": "From 1 January 2027 staff are due to be able to claim unfair dismissal after 6 months, not 2 years. This kit is the paperwork for that: 19 ready-to-use letters, forms and checklists for running probation properly and, if you have to, dismissing fairly. One payment of {price}. Download it straight away.",
        "covers": "England, Scotland and Wales",
        "checked_by": "GOV.UK and Acas",
        "inside": [
            ("Know where you stand", ["What changes on 1 January 2027, in plain English", "Staff start dates tracker in Excel: who is protected, and from when"]),
            ("Run probation properly", ["Probation plan for a new starter", "Probation review record", "Letter: probation review meeting", "Letter: probation passed", "Letter: probation extended", "Letter: concerns, with an improvement plan"]),
            ("If it is not working out", ["Letter: invitation to a formal meeting, with the right to be accompanied", "Formal meeting notes", "Letter: written warning", "Letter: dismissal with notice"]),
            ("Appeals and afterwards", ["Letter: appeal meeting", "Letter: appeal outcome", "Letter: written reasons for dismissal"]),
            ("Checklists", ["Fair dismissal checklist to tick through before any decision", "Fixed-term contracts checklist", "Your probation wording: points to check"]),
        ],
        "previews": ["A probation plan for a new starter", "The letter inviting someone to a formal meeting", "The fair dismissal checklist"],
        "why_h": "Why pay when Acas is free?",
        "why": [
            "Acas and GOV.UK publish the rules for free, and our guides and calculators are free too. They stay free.",
            "This kit turns those rules into paperwork you can use today: a plan and review form for every new starter, and each letter in the order the Acas Code of Practice asks for, so no step is missed.",
            "Every letter is a Word file you can edit, with the parts to fill in marked in yellow and a short note for you on what the official guidance says.",
            "Every fact in it was checked against GOV.UK and Acas on {checked}.",
        ],
        "not": [
            "It is not legal advice, and it is not from the government or Acas. Following a fair process lowers your risk. It does not remove it.",
            "It is for dismissals with notice for performance or conduct. Gross misconduct, redundancy and anything touching pregnancy, disability, sickness or whistleblowing need advice first. The kit tells you when to stop.",
            "It covers England, Scotland and Wales. The changes do not apply in Northern Ireland.",
            "The government says it intends to start the 6-month rule on 1 January 2027. It was not yet in force when the kit was checked.",
        ],
        "faq": [
            ("What format are the files?", "18 Word files (.docx) and 1 Excel file (.xlsx), plus one PDF with the whole kit to read or print. They open in Word, Excel, Google Docs, Pages, Numbers and LibreOffice."),
            ("Can I use it for all my staff?", "Yes. Use it across your own business, as often as you like. Please do not sell it on or share it publicly."),
            ("Does it help me dismiss people before they reach 6 months?", "It helps you run probation properly, with clear reviews and records, so that decisions are made on time and fairly. Acas says ending probation before protection begins does not avoid legal risks, because protection from discrimination and other rights apply from day one. The kit says so too."),
            ("Is this legal advice?", "No. It is general information and plain-English paperwork, checked against GOV.UK and Acas. An employment tribunal makes the final decision in any dispute."),
            ("Can I see a file before I pay?", "Yes. One file is free to download on this page, with nothing to sign up for. Three more pages are shown as pictures."),
            ("What if it is not what I need?", "Reply to your payment receipt within 14 days and ask for your money back."),
            ("Does it cover Northern Ireland?", "No. The changes do not apply in Northern Ireland."),
        ],
    },
}

# These styles are kept by hand at the end of each site's style.css (the build scripts do not write that file).
# When a line changes here, change it in sites/fair-notice/style.css and sites/job-rights-check/style.css too.
CSS = """
/* shop: the paid pack */
a.buy{display:inline-block;font-weight:700;background:var(--brand);color:var(--brand-ink);border-radius:10px;padding:13px 22px;margin:6px 0;text-decoration:none;min-height:46px;font-size:18px}
a.buy:hover{filter:brightness(1.08)}
.buynote{font-size:14.5px;color:var(--soft);margin:4px 0 0}
.shop{background:var(--card);border:2px solid var(--brand);border-radius:14px;padding:16px 18px;margin:30px 0 0}
.shop b.who{display:inline-block;font-size:13px;font-weight:700;padding:2px 8px;border-radius:99px;background:var(--ok-bg);margin-bottom:6px}
.shop p{margin:4px 0 10px}
.shop a.buy{font-size:16px;padding:10px 18px}
.previews{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));align-items:start;margin:16px 0}
.previews a{display:block}
.previews figure{margin:0}
.previews img{width:100%;height:auto;border:1px solid var(--line);border-radius:10px;background:#fff;display:block}
.previews figcaption{font-size:14px;color:var(--soft);margin-top:6px}
.dl a.buy{display:block;text-align:center;margin:14px 0 2px}
.sample{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:16px 0}
.sample p{margin:4px 0 10px}
a.try{display:inline-block;font-weight:700;border:2px solid var(--brand);color:var(--brand);background:transparent;border-radius:10px;padding:10px 16px;margin:4px 8px 4px 0;text-decoration:none;min-height:46px}
a.try:hover{background:var(--ok-bg)}
"""


# Pages where the box is left off, because an advert would be out of place: a page read by someone whose
# partner has just died is no place to sell dismissal letters. The menu link stays.
NO_BOX = {"bereaved-partners-paternity-leave/"}


def cta(site, up, path):
    """A small box on every other page of the site that points at the sales page. Empty until the pack is on sale."""
    c = CFG[site]
    if not on_sale(site) or path.startswith(c["folder"] + "/") or path in NO_BOX:
        return ""
    t = COPY[site]
    return (f'<aside class="shop"><b class="who">{e(t["who"])}</b>'
            f'<p><b>{e(c["name"])}, {price(site)}.</b> {e(t["cta"])}</p>'
            f'<a class="buy" href="{up}{c["folder"]}/">See what is inside</a></aside>')


def try_line(site, up):
    """One short box for the busiest free pages, pointing at the free sample file on the sales page ('Try one file
    free'). The build scripts choose the pages: only ones written for the people the pack is for. Empty until the
    pack is on sale. It reuses the .sample and a.try styles, so style.css needs no change."""
    c = CFG[site]
    if not on_sale(site) or not c.get("sample"):
        return ""
    t = COPY[site]
    return (f'<div class="sample"><p><b>{e(t["try_who"])}</b> {e(t["try_line"].format(n=c["file_count"]))}</p>'
            f'<p><a class="try" href="{up}{c["folder"]}/#sample">{e(t["try_button"])}</a></p></div>')


# The files from the pack that fit each kind of answer a free checker gives (queue line of 1 Dec 2026: show them
# straight under the free answer). The names are the ones listed under "inside" above, so they stay true to the pack.
FIT = {
    "fair-notice": {
        "rent": ["Checklist for Form 4A, question by question", "Cover letter to send with Form 4A",
                 "Market rent evidence sheet, in case the tenant goes to the tribunal"],
        "arrears": ["Three letters, from a friendly reminder to the last one before a notice",
                    "Arrears log in Excel that works out the 3 months' rent test for you", "Repayment plan agreement"],
        "notice": ["Checklist before you give Form 3A", "Cover letter to send with Form 3A",
                   "A record of how and when you gave a notice"],
    },
    # Since 2 Dec 2026: under the unfair dismissal checker ("protected") and under the notice period calculator when
    # the employer is ending the job ("notice").
    "job-rights-check": {
        "protected": ["Staff start dates tracker in Excel: who is protected, and from when",
                      "Fair dismissal checklist to tick through before any decision", "Probation review record"],
        "notice": ["Letter: dismissal with notice", "Letter: written reasons for dismissal",
                   "Fair dismissal checklist to tick through before any decision"],
    },
}


def fit(site, up):
    """A box under a free checker's answer, hidden until the checker has answered. The checker's script calls
    showFit('<kind>') after its answer, and only the list for that kind is shown. It leads to the sales page, not
    straight to Stripe: the sales page carries the seller's details, the steps of buying and the money-back promise
    that the online selling rules ask for, and its buy presses stay the ones the advert tests are read by. The free
    answer above it is always complete. Empty until the pack is on sale."""
    c = CFG[site]
    if not on_sale(site) or site not in FIT:
        return ""
    t = COPY[site]
    inside = {x for _, xs in t["inside"] for x in xs}
    bad = [x for v in FIT[site].values() for x in v if x not in inside]
    if bad:
        raise SystemExit(f"shop.fit: not in the pack's list: {bad}")
    lists = "".join(f'<ul class="hidden" data-fit="{k}">' + "".join(f"<li>{e(x)}</li>" for x in v) + "</ul>"
                    for k, v in FIT[site].items())
    sample = (f' <a href="{up}{c["folder"]}/#sample">Or get {e(c["sample"]["what"])} free</a>, with nothing to sign up for.'
              if c.get("sample") else "")
    return (f'<div id="fit" class="sample hidden"><p><b>{e(t["try_who"])}</b> These files in the {e(c["name"])} '
            f'({price(site)}) fit this answer:</p>{lists}'
            f'<p><a class="try" href="{up}{c["folder"]}/">See the {e(c["name"])}</a></p>'
            f'<p class="buynote">{sample.strip()}</p></div>\n'
            '<script>function showFit(k){var b=document.getElementById(\'fit\');if(!b)return;'
            'b.querySelectorAll(\'[data-fit]\').forEach(function(u){u.classList.toggle(\'hidden\',u.getAttribute(\'data-fit\')!==k);});'
            'b.classList.remove(\'hidden\');}</script>\n')


def writing(site, up, para, files):
    """'What to put in writing' on a page for the people the pack is for: one useful paragraph that stays free
    (every fact in it must already be on that page), then the files in the pack that do that writing, and one button
    to the sales page (not straight to Stripe, for the same reasons as fit()). Without a pack on sale only the
    paragraph is shown. `files` are names from COPY[site]["inside"], so they stay true to the pack."""
    inside = {x for _, xs in COPY[site]["inside"] for x in xs}
    bad = [f for f in files if f not in inside]
    if bad:
        raise SystemExit(f"shop.writing: not in the pack's list: {bad}")
    h = f'<h2 id="in-writing">What to put in writing</h2>\n<p>{para}</p>\n'
    if not on_sale(site):
        return h
    c, t = CFG[site], COPY[site]
    kind = "kit" if "Kit" in c["name"] else "pack"
    return (h + f'<div class="sample"><p><b>{e(t["try_who"])}</b> The {e(c["name"])} ({price(site)}) has this writing ready to edit:</p><ul>'
            + "".join(f"<li>{e(x)}</li>" for x in files)
            + f'</ul><p><a class="buy" href="{up}{c["folder"]}/">See the {kind}, {price(site)}</a></p>'
            f'<p class="buynote">Files you can edit, in Word and Excel. One of them is free to try on that page.</p></div>\n')


def nav(site, up):
    c = CFG[site]
    return f'<a href="{up}{c["folder"]}/">{e(COPY[site]["nav"])}</a>' if on_sale(site) else ""


def footer(site):
    return f"<p>{e(COPY[site]['footer'])}</p>\n" if on_sale(site) else ""


def start_here(site):
    """One short box near the top of the home page for the people the pack is for (since 2 Dec 2026). The home page
    is the most opened page on each selling site and opens with words for tenants or workers, so a landlord or an
    employer had no clear way in. It names one free guide written for them, the free sample file and the pack. It
    leads to the sales page, never straight to Stripe. Without a pack on sale only the guide link is shown."""
    t, c = COPY[site], CFG[site]
    head, path, name, rest = t["start"]
    h = f'<div class="sample"><p><b>{e(head)}</b> <a href="{path}">{e(name)}</a> {e(rest)}'
    if not on_sale(site):
        return h + '</p></div>'
    kind = "kit" if "Kit" in c["name"] else "pack"
    free = (f' Or try one of the {c["file_count"]} files in the {e(c["name"])} free.</p>'
            f'<p><a class="try" href="{c["folder"]}/#sample">{e(t["try_button"])}</a> ' if c.get("sample") else '</p><p>')
    return h + free + f'<a class="try" href="{c["folder"]}/">See the {kind}, {price(site)}</a></p></div>'


def home_card(site):
    c = CFG[site]
    if not on_sale(site):
        return ""
    t = COPY[site]
    return f'<a href="{c["folder"]}/"><b>{e(c["name"])} ({price(site)})</b>{e(t["who"])}. {e(t["cta"])}</a>'


def _buy(site, label):
    c = CFG[site]
    if not on_sale(site):
        return '<p class="note"><b>Not on sale yet.</b> The pack is finished and will be on sale here very soon. The guides and tools on this site are free to use now.</p>'
    return (f'<p><a class="buy" data-count="buy" href="{e(c["pay_link"])}" rel="noopener">{e(label)}</a></p>'
            '<p class="buynote">Secure card payment with Stripe. Instant download. Money back within 14 days if it is not useful to you.</p>')


def press_keys(site):
    """The names of the two counters on the sales page. tools/page-views.config.json lists the same names."""
    f = CFG[site]["folder"]
    return {"buy": f + "-buy-press", "sample": f + "-free-sample"}


def _size(n):
    return f"{n / 1048576:.1f} MB" if n > 1048576 else f"{round(n / 1024)} KB"


def _sample(site):
    """One file from the pack, given away free, so a visitor can judge the pack before paying."""
    c = CFG[site]
    sm = c.get("sample")
    if not sm or not on_sale(site):
        return ""
    kind = "kit" if "Kit" in c["name"] else "pack"
    # Since 1 Dec 2026 the free copy carries one more box at the end, saying which pack it is from and where the
    # sales page is ('has_note', set by make_packs.py). So it is no longer "exactly" the pack's file: say so.
    how = (f"as it comes in the {kind}, with one extra box at the end that says where the other files are"
           if sm.get("has_note") else f"exactly as it comes in the {kind}")
    return f"""
<h2 id="sample">Try one file free</h2>
<div class="sample">
<p><b>{e(sm["title"])}.</b> This is {e(sm["what"])}, {how}. Download it, open it and change it. There is nothing to pay and nothing to sign up for.</p>
<p><a class="try" data-count="sample" href="{e(sm["docx"]["file"])}" download>Word file, to edit ({_size(sm["docx"]["bytes"])})</a><a class="try" data-count="sample" href="{e(sm["pdf"]["file"])}" download>PDF copy, to read ({_size(sm["pdf"]["bytes"])})</a></p>
<p class="buynote">The other {c["file_count"] - 1} files in the {kind} are written and laid out the same way.</p>
</div>
"""


def _open(site, up):
    """The first screen of a sales page that opens with one form (a sales test: see "open" in COPY).
    What the form is, the official form, the pack's files for it, then the free file. The buy button follows."""
    c = CFG[site]
    o = COPY[site]["open"]
    sm = c.get("sample")
    out = f"""<div class="card">
<h2 style="margin-top:0">Form 4A in short</h2>
<ul>
{chr(10).join("<li>" + e(x) + "</li>" for x in o["facts"])}
</ul>
<p><a href="{e(o["form_url"])}" rel="noopener">Get Form 4A free on GOV.UK</a>. Always use the official form with its wording unchanged. Our free guide shows <a href="{up}{e(o["guide"][0])}">{e(o["guide"][1])}</a>.</p>
<p class="buynote">Read on GOV.UK on {e(o["read"])}.</p>
</div>
<h2>{e(o["files_h"])}</h2>
<ul>
{chr(10).join("<li><b>" + e(n) + ".</b> " + e(w) + "</li>" for n, w in o["files"])}
</ul>
<p>The pack does not include Form 4A itself, because the form is free and must not be changed. The other {c["file_count"] - len(o["files"])} files are listed further down this page.</p>
"""
    if sm and on_sale(site):
        out += f"""<div class="sample" id="sample">
<p><b>{e(o["sample_h"])}.</b> One file from the pack is free: {e(sm["what"])}. It is a Word file you can change, laid out like the Form 4A files. There is nothing to pay and nothing to sign up for.</p>
<p><a class="try" data-count="sample" href="{e(sm["docx"]["file"])}" download>Free Word file, to edit ({_size(sm["docx"]["bytes"])})</a><a class="try" data-count="sample" href="{e(sm["pdf"]["file"])}" download>Free PDF copy, to read ({_size(sm["pdf"]["bytes"])})</a></p>
</div>
"""
    return out


def _email(site):
    """The contact address buyers write to. Each site has its own ('email' under the site in
    tools/shop.config.json), made for buyers in the owner's own Cloudflare account and passed on to his inbox
    (1 Dec 2026). Never his private address. Falls back to '_seller.email', then to nothing."""
    return str(CFG[site].get("email") or (CFG.get("_seller") or {}).get("email") or "").strip()


def _seller(site):
    """Who the buyer is paying: the seller's name, the address they are based at and a contact email address.
    The rules on selling online ask for all three (read on 1 Dec 2026: regulation 6 of the Electronic Commerce
    (EC Directive) Regulations 2002 and Schedule 2 of the Consumer Contracts Regulations 2013 on legislation.gov.uk,
    and GOV.UK's 'Online and distance selling for businesses'). They are the owner's own details, given by him in
    the project chat: '_seller' in tools/shop.config.json. 'trading_as' on each site is the name the site sells
    under. Never guess them, and never put his private email address there. Empty means nothing is shown."""
    s = CFG.get("_seller") or {}
    name, address = (str(s.get(k) or "").strip() for k in ("name", "address"))
    email = _email(site)
    if not (name or address or email):
        return ""
    trading = str(CFG[site].get("trading_as") or "").strip()
    lines = []
    if name:
        lines.append(f"<b>{e(name)}</b>" + (f", trading as {e(trading)}" if trading else ""))
    if address:
        lines.append("<br>".join(e(part.strip()) for part in address.split(",") if part.strip()))
    if email:
        lines.append(f'Email: <a href="mailto:{e(email)}">{e(email)}</a>')
    note = ('<p class="buynote">Questions before or after you buy are welcome.</p>' if email else
            '<p class="buynote">After you buy, reply to your payment receipt email and it reaches us.</p>')
    return '<h2 id="seller">Who you are buying from</h2>\n<div class="sample"><p>' + "<br>".join(lines) + "</p>" + note + "</div>\n"


# Adds one to a free counter when the buy button or the free sample is pressed. Same service and same rules as
# the page view count: live site only, no cookies, nothing about the person. The page says so at the bottom.
PRESS_JS = r"""
(function(){try{if(location.hostname!=='__HOST__'||navigator.webdriver)return;
var K=__KEYS__,done={};
document.addEventListener('click',function(ev){var a=ev.target&&ev.target.closest?ev.target.closest('a[data-count]'):null;if(!a)return;
var k=K[a.getAttribute('data-count')];if(!k||done[k])return;done[k]=1;
try{fetch('https://abacus.jasoncameron.dev/hit/__SPACE__/'+k,{mode:'no-cors',credentials:'omit',keepalive:true}).catch(function(){});}catch(x){}
},true);}catch(e){}})();
"""


DOWNLOAD_JS = r"""
(function(){
var F=__FILES__,STORE='__STORE__',box=document.getElementById('dl');
function show(h){box.innerHTML=h;}
function hex(h){var a=new Uint8Array(h.length/2);for(var i=0;i<a.length;i++)a[i]=parseInt(h.substr(i*2,2),16);return a;}
function size(n){return n>1048576?(n/1048576).toFixed(1)+' MB':Math.round(n/1024)+' KB';}
var HELP='<p>If you have paid and cannot get your files, __HELPWHO__ and we will put it right or give you your money back.</p>';
var m=/[?&#]k=([0-9a-fA-F]{64})(?![0-9a-fA-F])/.exec(location.search+location.hash),k=m?m[1].toLowerCase():null,fresh=!!k;
try{if(!k)k=localStorage.getItem(STORE);}catch(x){}
if(!k){show('<div class="result warn"><p class="big">This page opens after you pay</p><p>You are sent here straight after paying, by a link that unlocks your files. This visit did not come from that link.</p>'+HELP+'<p><a href="../">See what is in the __KIND__</a></p></div>');return;}
if(!window.crypto||!crypto.subtle||!window.Promise||!window.fetch){show('<div class="result warn"><p class="big">This browser is too old to open the files</p><p>Please open this same link in an up-to-date browser, such as Chrome, Edge, Safari or Firefox.</p>'+HELP+'</div>');return;}
show('<p>Getting your files ready. This takes a few seconds.</p>');
crypto.subtle.importKey('raw',hex(k),'AES-GCM',false,['decrypt']).then(function(key){
  return Promise.all(F.map(function(f){
    return fetch(f.file,{cache:'no-cache'}).then(function(r){if(!r.ok)throw new Error('net');return r.arrayBuffer();}).then(function(buf){
      return crypto.subtle.decrypt({name:'AES-GCM',iv:new Uint8Array(buf,0,12)},key,new Uint8Array(buf,12)).catch(function(){throw new Error('key');});
    }).then(function(plain){return URL.createObjectURL(new Blob([plain],{type:f.type}));});
  }));
}).then(function(urls){
  try{localStorage.setItem(STORE,k);}catch(x){}
  var h='<div class="result"><p class="big">Thank you. Your files are ready.</p><p>Press a button to save a file to this phone or computer.</p></div><div class="dl">';
  for(var i=0;i<F.length;i++)h+='<a class="buy" href="'+urls[i]+'" download="'+F[i].name+'">'+F[i].label+' ('+size(F[i].bytes)+')</a><p class="buynote">'+F[i].hint+'</p>';
  h+='</div><h2>Keep this link</h2><ul><li><b>Save the files now</b>, somewhere you will find them again.</li><li><b>Bookmark this page</b> or keep the address. It opens your files again on any device.</li><li>Please do not share the link. It is for you and your own business.</li></ul>'+HELP;
  show(h);
}).catch(function(err){
  if(err&&err.message==='key'){try{if(!fresh)localStorage.removeItem(STORE);}catch(x){}show('<div class="result bad"><p class="big">This link did not unlock the files</p><p>The address may have been cut short when it was copied. Open the page again from the link you were given after paying.</p>'+HELP+'</div>');}
  else show('<div class="result warn"><p class="big">The files did not load</p><p>Check your internet connection and load this page again.</p>'+HELP+'</div>');
});
})();
"""


# The buy bar: on the sales page only, a slim bar that stays at the foot of the screen with one buy button, shown
# only while none of the page's own buy buttons is on screen and the reader has scrolled past the first one. The
# sales page is about ten phone screens long, and before this there were five screens with no buy button in reach.
# Its styles sit in the page's own head, not in style.css, so a phone that has kept an old style.css still draws it
# right. With no JavaScript it stays hidden. It also looks again on every scroll, because a jump down the page
# (a fast flick, or a link to a part of the page) can pass a button without the browser reporting it. It is hidden with 'visibility', not 'display', so the buying path
# check (tools/buying-path.check.cjs) still sees it as a buy button and tests its link and its price.
BAR_CSS = """<style>
.buybar{position:fixed;left:0;right:0;bottom:0;z-index:20;background:var(--card);border-top:1px solid var(--line);box-shadow:0 -4px 16px rgba(0,0,0,.10);padding:10px 16px calc(10px + env(safe-area-inset-bottom,0px));visibility:hidden;transform:translateY(100%);transition:transform .2s ease,visibility .2s}
.buybar.on{visibility:visible;transform:none}
.buybar div{max-width:748px;margin:0 auto;display:flex;gap:14px;align-items:center;justify-content:space-between}
.buybar span{font-size:15px;line-height:1.35;color:var(--soft);min-width:0}
.buybar span b{display:block;color:var(--ink)}
.buybar a.buy{margin:0;font-size:17px;padding:11px 18px;white-space:nowrap;flex:none;text-align:center}
@media (max-width:560px){.buybar span{display:none}.buybar a.buy{flex:1}}
@media (prefers-reduced-motion:reduce){.buybar{transition:none}}
@media print{.buybar{display:none}}
</style>
"""

BAR_JS = r"""
(function(){try{var bar=document.getElementById('buybar');if(!bar||!('IntersectionObserver' in window))return;
var btns=[].slice.call(document.querySelectorAll('a.buy[data-count="buy"]')).filter(function(a){return !bar.contains(a)});
if(!btns.length)return;var vis=[];
function upd(){var any=false;for(var i=0;i<vis.length;i++)if(vis[i])any=true;
var on=!any&&btns[0].getBoundingClientRect().bottom<0;
bar.className=on?'buybar on':'buybar';bar.setAttribute('aria-hidden',on?'false':'true');}
var io=new IntersectionObserver(function(es){for(var i=0;i<es.length;i++)vis[btns.indexOf(es[i].target)]=es[i].isIntersecting;upd();});
for(var i=0;i<btns.length;i++){vis[i]=false;io.observe(btns[i]);}
var wait=0;window.addEventListener('scroll',function(){if(wait)return;wait=1;requestAnimationFrame(function(){wait=0;upd();});},{passive:true});
document.body.style.paddingBottom=(bar.offsetHeight+10)+'px';
}catch(e){}})();
"""


def _bar(site, label):
    c = CFG[site]
    if not on_sale(site):
        return ""
    return (f'<div class="buybar" id="buybar" aria-hidden="true"><div><span><b>{e(c["name"])}</b>{price(site)}, one payment. Money back within 14 days.</span>'
            f'<a class="buy" data-count="buy" href="{e(c["pay_link"])}" rel="noopener">{e(label)}</a></div></div>\n')


def _png_size(path):
    """Width and height of a PNG picture, read from the first bytes of the file."""
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def build(site, page, base, checked):
    """Writes the sales page and the download page with the site's own page() function. Returns the sales page path."""
    c = CFG[site]
    t = COPY[site]
    folder = c["folder"] + "/"
    pr = price(site)
    inside = ""
    for head, items in t["inside"]:
        inside += f"<h3>{e(head)}</h3>\n<ul>\n" + "\n".join(f"<li>{e(i)}</li>" for i in items) + "\n</ul>\n"
    # The three pictures are made by the pack build script (kept outside this repository): page 1 of three files,
    # sharp enough to read on a phone, with the empty paper cut off. Each one opens full size when pressed.
    shots = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sites", site, c["folder"], "preview")
    previews = "\n".join(
        '<figure><a href="preview/page-{i}.png" target="_blank" rel="noopener"><img src="preview/page-{i}.png" alt="{cap}" loading="lazy" width="{w}" height="{h}"></a><figcaption>{cap}</figcaption></figure>'.format(
            i=i, cap=e(cap), w=_png_size(os.path.join(shots, f"page-{i}.png"))[0], h=_png_size(os.path.join(shots, f"page-{i}.png"))[1])
        for i, cap in enumerate(t["previews"], start=1))
    faq = "\n".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>" for q, a in t["faq"])
    kind = "kit" if "Kit" in c["name"] else "pack"
    label = f"Buy the {kind} for {pr}"
    o = t.get("open")
    em = _email(site)
    ask = (f'Email <a href="mailto:{e(em)}">{e(em)}</a> or reply to your payment receipt and ask.' if em else
           "Reply to your payment receipt and ask.")
    body = f"""
<h1>{e(o["h1"] if o else t["h1"])}</h1>
<p class="lead">{e((o or t)["lead"].format(price=pr, rest=c["file_count"] - len(o["files"]) if o else 0))}</p>
{_open(site, "../") if o else ""}{_buy(site, label)}
{'<p class="buynote"><a href="#sample">Not sure yet? Try one file free first.</a></p>' if on_sale(site) and c.get("sample") and not o else ""}
<dl class="facts">
<div><dt>Price</dt><dd>{pr}, one payment. No subscription</dd></div>
<div><dt>What you get</dt><dd>{c["file_count"]} Word and Excel files, plus a {c["pdf_pages"]}-page PDF copy</dd></div>
<div><dt>Covers</dt><dd>{e(t["covers"])}</dd></div>
<div><dt>Facts checked</dt><dd>Against {e(t["checked_by"])} on {checked}</dd></div>
</dl>

<h2>What is inside</h2>
<div class="card">
{inside}</div>

<h2>A look inside</h2>
<p>The first page of three of the {c["file_count"]} files, as they come in the {"kit" if "Kit" in c["name"] else "pack"}. The parts you fill in are marked in yellow. Press a picture to see it full size.</p>
<div class="previews">
{previews}
</div>
{"" if o else _sample(site)}{_buy(site, label) if on_sale(site) else ""}

<h2>{e(t["why_h"])}</h2>
<ul>
{chr(10).join("<li>" + e(w.format(checked=checked)) + "</li>" for w in t["why"])}
</ul>

<h2>What it is not</h2>
<ul>
{chr(10).join("<li>" + e(w) + "</li>" for w in t["not"])}
</ul>

<h2>How buying works</h2>
<ol>
<li><b>Press "{label}".</b> You go to a payment page run by Stripe. It shows the {kind} and the price before you pay.</li>
<li><b>Type your email address and card details there, then press Pay.</b> Nothing is charged until you press Pay, and you can go back without paying. This site never sees your card details.</li>
<li><b>Download straight away.</b> After you pay you are taken to your download page. Bookmark it: it opens your files again on any device. Stripe emails you a receipt.</li>
</ol>
<ul>
<li><b>{pr} is the whole price.</b> One payment. Nothing is added for tax or delivery, and nothing renews.</li>
<li><b>Money back within 14 days</b> if it is not useful to you. {ask} You do not have to give a reason.</li>
<li><b>Use it across your own {"lettings" if site == "fair-notice" else "business"}</b>, as often as you like. Please do not sell it on or share it publicly.</li>
<li>This page and the files are in English.</li>
</ul>
{_seller(site)}{_buy(site, label)}

<h2>Common questions</h2>
{faq}
{'<p class="buynote">This page also counts how many times the buy button and the free sample are pressed, with the same free counting service. It uses no cookies and collects nothing about you.</p>' if on_sale(site) else ""}
{_bar(site, label)}"""
    ld = [{"@context": "https://schema.org", "@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}]
    if on_sale(site):
        ld.append({"@context": "https://schema.org", "@type": "Product", "name": c["name"], "description": t["desc"],
                   "image": base + folder + "preview/page-1.png",
                   "offers": {"@type": "Offer", "price": f'{c["price_gbp"]:.2f}', "priceCurrency": "GBP",
                              "availability": "https://schema.org/InStock", "url": base + folder}})
    head = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False).replace("</", "<\\/") + "</script>\n" for x in ld)
    if on_sale(site):
        head = BAR_CSS + head
    host = base.split("//", 1)[1].strip("/")
    press = ""
    if on_sale(site):
        press = "<script>" + PRESS_JS.replace("__HOST__", host).replace("__SPACE__", SPACES[site]).replace("__KEYS__", json.dumps(press_keys(site))) + "</script>"
        press += "<script>" + BAR_JS + "</script>"
    page(folder, t["title"] + " (" + pr + ")", t["desc"], body, 1, press, head)

    # The labels are written by the pack build script and say "pack". On a site that sells a kit, say "kit".
    word = lambda x: x.replace("whole pack", "whole " + kind)
    files = [{"file": "../" + d["file"], "name": d["name"], "type": d["type"], "bytes": d["bytes"], "label": word(d["label"]), "hint": word(d["hint"])}
             for d in c["downloads"]]
    em = _email(site)
    who = (f'email <a href="mailto:{e(em)}">{e(em)}</a> or reply to your payment receipt' if em else
           "reply to the receipt email from your payment")
    js = DOWNLOAD_JS.replace("__FILES__", json.dumps(files)).replace("__STORE__", "shop-" + site).replace("__KIND__", kind).replace("__HELPWHO__", who)
    dbody = f"""
<h1>Your {e(c["name"])}</h1>
<div id="dl"><p>Getting your files ready.</p></div>
<noscript><p class="note">This page needs JavaScript to open your files. Please switch it on and load the page again.</p></noscript>
"""
    page(folder + "download/", "Your " + c["name"] + ": download", "The download page for people who have bought the " + c["name"] + ".",
         dbody, 2, "<script>" + js + "</script>", '<meta name="robots" content="noindex,nofollow">\n')
    return folder

#!/usr/bin/env python3
"""Builds the Autonomous Venture Lab website: sites/autonomous-venture-lab/.

One page that shows every lab business in one place, with how the lab works, how to get in touch,
a privacy page and the line that says who the lab is ("a trading name of ...").

It reads:  tools/lab-site.config.json  (name, tagline, owner's name, contact address, one line for each business)
           data.json                   (the list of businesses and each one's live address)
           tools/shop.config.json      (what each business sells, and the price)
           tools/books.config.json     (the books, and whether Amazon shows them yet)
So a new business, a new pack or a book that goes live shows up here the next time this is run.

Run from the top of the repository:   python3 tools/build_lab_site.py
To see whether the pages are up to date without changing them:   python3 tools/build_lab_site.py --check
(that ends with an error if a page would change).

Rules: plain words, no claims, no "Ltd" or "Limited" (the owner is a sole trader), no prices that are not
in tools/shop.config.json, and nothing private. The site sets no cookies and counts nothing: if that ever
changes, change the privacy page in the same run.
"""
import html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "sites", "autonomous-venture-lab")
e = lambda s: html.escape(str(s), quote=True)


def load(*p):
    with open(os.path.join(ROOT, *p), encoding="utf-8") as f:
        return json.load(f)


C = load("tools", "lab-site.config.json")
DATA = load("data.json")
SHOP = load("tools", "shop.config.json")
BOOKS = load("tools", "books.config.json")
BASE = C["address_of_site"]
NAME = C["name"]
LIVE = bool(C.get("live"))
# The free shared address the site first lived at. Once the site has an address of its own
# ('address_of_site' is no longer under it), every page sends a visitor on the old address to the same page
# at the new one, and the site gets its own 404.html and robots.txt (Cloudflare Pages shows the home page for
# every wrong address when a site has no 404.html).
OLD_HOST = "sterlingcalc.github.io"
OLD_PATH = "/autonomous-venture-dashboard/sites/autonomous-venture-lab/"
OWN = not BASE.startswith("https://" + OLD_HOST + "/")
MOVE_JS = ("<script>(function(){try{var l=location;if(l.hostname==='" + OLD_HOST + "'&&l.pathname.indexOf('" + OLD_PATH + "')===0)"
           "l.replace('" + BASE + "'+l.pathname.slice(" + str(len(OLD_PATH)) + ")+l.search+l.hash);}catch(e){}})();</script>\n") if OWN else ""


def first_sentence(t):
    m = re.match(r"(.+?[.!?])(\s|$)", t or "")
    return m.group(1) if m else (t or "")


def gbp(n):
    return "£" + (str(int(n)) if float(n) == int(n) else f"{n:.2f}")


def ventures():
    out = []
    for v in DATA.get("ventures", []):
        pb = v.get("playbook") or {}
        site = pb.get("site")
        if not site or not v.get("id"):
            continue
        line = C["lines"].get(v["id"]) or {}
        pack = SHOP.get(v["id"]) if isinstance(SHOP.get(v["id"]), dict) else None
        sells = None
        if pack and pack.get("pay_link"):
            sells = (pack["name"], gbp(pack["price_gbp"]), site.rstrip("/") + "/" + pack["folder"] + "/")
        out.append({
            "id": v["id"], "name": v["name"], "site": site,
            "what": line.get("what") or first_sentence(pb.get("what_it_does")),
            "who": line.get("who", ""),
            "colour": C["colours"].get(v["id"], "#0f1b33"),
            "sells": sells,
        })
    return out


def books():
    return [b for b in BOOKS.get("books", []) if b.get("amazon_link")]


def head(title, desc, path, not_found=False):
    robots = "" if (LIVE and not not_found) else '<meta name="robots" content="noindex">\n'
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{robots}<link rel="canonical" href="{BASE}{path}">
{MOVE_JS}<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:locale" content="en_GB">
<meta property="og:image" content="{BASE}share.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(NAME)}: {e(C['tagline'])}">
<meta property="og:site_name" content="{e(NAME)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f1b33">
<link rel="icon" href="{BASE}logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{BASE}logo-512.png">
<link rel="stylesheet" href="{BASE}style.css">
"""


def header():
    return f"""</head>
<body>
<header class="site"><div class="wrap">
<a class="logo" href="{BASE}"><img src="{BASE}logo.svg" alt="" width="34" height="34">{e(NAME)}</a>
<nav><a href="{BASE}#ventures">What we have launched</a><a href="{BASE}#how">How we work</a><a href="{BASE}#contact">Contact</a></nav>
</div></header>
"""


def footer():
    li = f' · <a href="{e(C["linkedin"])}" rel="noopener">LinkedIn</a>' if C.get("linkedin") else ""
    return f"""<footer><div class="wrap">
<p><b>{e(NAME)} is a trading name of {e(C['owner_name'])}</b>, a sole trader in the United Kingdom. {e(C['address'])}.</p>
<p>Our websites give general information, not legal advice, and none of them is run by the government.</p>
<p><a href="{BASE}">Home</a> · <a href="{BASE}privacy/">Privacy</a> · <a href="mailto:{e(C['email'])}">{e(C['email'])}</a>{li}</p>
</div></footer>
</body>
</html>
"""


def home():
    vs = ventures()
    cards = []
    for v in vs:
        sells = (f'<span class="sells">Free to use. Also sells: <a href="{e(v["sells"][2])}">{e(v["sells"][0])}, {e(v["sells"][1])}</a></span>'
                 if v["sells"] else '<span class="sells">Free to use. Nothing is sold on it.</span>')
        host = re.sub(r"^https?://", "", v["site"]).rstrip("/")
        shown = host if "/" not in host else "Open the website"
        cards.append(f"""<article class="venture" style="--c:{e(v['colour'])}">
<h3><a href="{e(v['site'])}">{e(v['name'])}</a></h3>
<p class="who">{e(v['who'])}</p>
<p>{e(v['what'])}</p>
<p>{sells}</p>
<p><a class="go" href="{e(v['site'])}">{e(shown)} <span aria-hidden="true">&rarr;</span></a></p>
</article>""")
    bk = books()
    if bk:
        items = "".join(f'<li><a href="{e(b["amazon_link"])}" rel="noopener">{e(b["title"])}</a></li>' for b in bk)
        cards.append(f"""<article class="venture" style="--c:#0f1b33">
<h3>{e(BOOKS.get('publisher', 'Books'))}</h3>
<p class="who">Short books on Amazon</p>
<p>The same rules as the websites, each in one short book. Written with the help of AI. Not legal advice.</p>
<ul>{items}</ul>
</article>""")
    n = len(vs)
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}.get(n, str(n))
    desc = f"{NAME} is an independent UK venture studio. We test, build and run promising businesses of any kind, from web tools and digital products to online shops and physical goods. See our first {words} launches."
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": NAME, "url": BASE,
          "logo": BASE + "logo-512.png", "description": C["tagline"],
          "founder": {"@type": "Person", "name": C["owner_name"]}}
    if C.get("linkedin"):
        ld["sameAs"] = [C["linkedin"]]
    site_ld = ""
    if OWN:  # Google only supports a site name for a site at the top of its own address
        site_ld = ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite",
                   "name": NAME, "url": BASE}, ensure_ascii=False) + "</script>\n")
    return (head(f"{NAME}: {C['tagline']}", desc, "")
            + f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' + site_ld
            + header() + f"""<main>
<section class="hero"><div class="wrap">
<h1>{e(C['tagline'])}</h1>
<p class="lead">{e(NAME)} is an independent UK venture studio. We look for a real need, test a small business that could meet it, and keep building and running the ones that work. Each venture is built to pay its own way.</p>
<p class="lead">We are not tied to one subject or one kind of business. A venture of ours could be a web tool, a digital product, an online shop, a dropshipping store, physical goods or something else. Our first {words} launches happen to be websites about UK rules that have just changed.</p>
<p><a class="btn" href="#ventures">See our first {words} launches</a></p>
</div></section>

<section id="ventures"><div class="wrap">
<h2>What we have launched so far</h2>
<p class="soft">Our first {words} launches are all live. Each helps people in the UK with one set of rules that has just changed, and each is free to use.</p>
<div class="grid">
{chr(10).join(cards)}
</div>
</div></section>

<section id="how"><div class="wrap">
<h2>How we work</h2>
<div class="points">
<div><h3>We start with a real need</h3><p>We look for a moment when people are searching for a clear answer or a simple tool and cannot find one. Our first launches began where UK rules had just changed. The next ones may be in quite different fields, and need not be websites at all.</p></div>
<div><h3>Test small, then build what works</h3><p>We would sooner put a small version of an idea in front of real people this week than plan a big one for months. Whatever the business model, we watch how people respond, keep building the ventures that work and stop the ones that do not.</p></div>
<div><h3>Useful for free, with paid extras that save real work</h3><p>This is how our first launches work. Their tools and guides are free, with no sign-up. Where a paid product would save someone real work, such as a pack of ready-made letters and checklists, we sell it for one payment with no subscription, and your money back within 14 days if it is not useful to you.</p></div>
<div><h3>We keep running what we launch</h3><p>A launch is the start. Facts are read on the official source, pages show the date they were last checked, and each site is looked after every day.</p></div>
<div><h3>Small, and open about how it is made</h3><p>The lab is one person's business. Everything is built and kept up to date with the help of AI, working to rules the owner has set. We say so on purpose.</p></div>
<div><h3>Honest about what we are not</h3><p>We make no promises we cannot keep. On our rule websites we are not solicitors and not part of the government: the pages are general information, and for a decision that matters we point you to the official page and to free advice services.</p></div>
</div>
</div></section>

<section id="contact"><div class="wrap">
<h2>Contact</h2>
<div class="card">
<p>Found a mistake, have a question, or want to suggest something we should build? Email <a href="mailto:{e(C['email'])}"><b>{e(C['email'])}</b></a>.</p>
<p class="soft">We cannot give advice on your own case. If you bought a pack, the quickest way to reach us is to reply to your payment receipt.</p>
</div>
</div></section>
</main>
""" + footer())


def privacy():
    desc = f"How {NAME} handles personal information on this website and on the websites it runs."
    em = f'<a href="mailto:{e(C["email"])}">{e(C["email"])}</a>'
    return (head(f"Privacy | {NAME}", desc, "privacy/") + header() + f"""<main><div class="wrap prose">
<h1>Privacy</h1>
<p class="lead">This page says, in plain English, what personal information we handle and why. Last updated {e(C['privacy_updated'])}.</p>

<h2>Who we are</h2>
<p>{e(NAME)} is a trading name of {e(C['owner_name'])}, a sole trader in the United Kingdom, who decides how your information is used (the "controller"). Postal address: {e(C['address'])}. Email: {em}.</p>

<h2>This website</h2>
<ul>
<li>It sets no cookies.</li>
<li>It has no sign-up, no forms and no adverts, and it does not count visits.</li>
<li>It is kept on GitHub Pages. Like any web host, GitHub receives technical details such as your IP address when your browser asks for a page, and may keep them in its logs for security. <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement" rel="noopener">GitHub's privacy statement</a> explains this.</li>
</ul>

<h2>If you email us</h2>
<p>We receive your email address and whatever you write. We use them only to read and answer your message, because it is in our and your interest that we can reply (the law calls this "legitimate interests"). Messages are passed on and stored by our email providers. We keep a message only for as long as we need it to deal with your question and anything that follows from it. We do not add you to a mailing list.</p>

<h2>Our other websites</h2>
<p>Each website listed on our home page has its own note at the foot of its pages. In short:</p>
<ul>
<li><b>Counting page views.</b> They count how many times each page is opened, using a free counting service. This uses no cookies and collects no names or other personal details.</li>
<li><b>Checkers and calculators.</b> What you type into a checker stays in your own browser. It is not sent to us.</li>
<li><b>Buying a pack.</b> Payment is taken by Stripe on Stripe's own page. We never see or hold your card details. Stripe shows us the details of the order, such as the email address you gave and the amount paid. We use them to send your receipt, to help you if a download fails, to give a refund, and to keep the business records the tax rules ask for, for as long as those rules require. <a href="https://stripe.com/gb/privacy" rel="noopener">Stripe's privacy policy</a> explains what Stripe does.</li>
</ul>

<h2>Who we share it with</h2>
<p>We do not sell personal information and we do not pass it on for marketing. It is handled only by the services that run the websites for us: the web hosts, our email providers and, for a purchase, Stripe. Some of these services may handle information outside the UK under their own safeguards.</p>

<h2>Your rights</h2>
<p>You can ask us for a copy of the personal information we hold about you, ask us to correct or delete it, or object to how we use it. Email {em} and we will answer within one month.</p>
<p>If you are unhappy with how we have handled your information, please tell us first. You can also complain to the Information Commissioner's Office, the UK's regulator for this: <a href="https://ico.org.uk/make-a-complaint/" rel="noopener">ico.org.uk/make-a-complaint</a>.</p>

<h2>Changes to this page</h2>
<p>If what we do changes, we will change this page and the date at the top.</p>
</div></main>
""" + footer())


def not_found():
    return (head(f"Page not found | {NAME}", "This page does not exist.", "", not_found=True) + header() + f"""<main><div class="wrap prose">
<h1>Page not found</h1>
<p class="lead">There is no page at this address. It may have moved, or the link may be wrong.</p>
<p><a class="btn" href="{BASE}">Go to the home page</a></p>
</div></main>
""" + footer())


CSS = """:root{--bg:#f4f6f8;--card:#fff;--ink:#0f1b33;--soft:#56627a;--line:#dde2ea;--navy:#0f1b33;--green:#0a8f5b;--hero-ink:#fff;--hero-soft:#c5cee0}
@media (prefers-color-scheme:dark){:root{--bg:#0b1322;--card:#131d33;--ink:#eef2f8;--soft:#a7b2c8;--line:#26324c;--navy:#0a1120;--green:#34d399}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
a{color:var(--green)}
.wrap{max-width:980px;margin:0 auto;padding:0 16px}
header.site{background:var(--card);border-bottom:1px solid var(--line)}
header.site .wrap{display:flex;gap:10px 18px;align-items:center;justify-content:space-between;flex-wrap:wrap;padding-top:12px;padding-bottom:12px}
.logo{display:flex;align-items:center;gap:10px;font-weight:800;font-size:18px;letter-spacing:-.02em;color:var(--ink);text-decoration:none}
.logo img{display:block;border-radius:8px}
nav{display:flex;flex-wrap:wrap;gap:4px 18px}
nav a{font-size:15px;font-weight:600;text-decoration:none;white-space:nowrap}
.hero{background:var(--navy);color:var(--hero-ink);padding:56px 0 60px}
.hero h1{font-size:clamp(30px,6.4vw,50px);line-height:1.1;letter-spacing:-.03em;margin:0 0 16px;max-width:17em}
.hero .lead{font-size:19px;color:var(--hero-soft);max-width:38em;margin:0 0 26px}
.btn{display:inline-block;background:#34d399;color:#06261b;font-weight:700;text-decoration:none;border-radius:10px;padding:13px 22px}
.btn:hover{filter:brightness(1.07)}
section{padding:14px 0}
h2{font-size:27px;line-height:1.2;letter-spacing:-.02em;margin:34px 0 6px}
h3{font-size:19px;line-height:1.3;margin:0 0 6px}
.soft{color:var(--soft)}
.lead{font-size:19px;color:var(--soft)}
.grid{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));margin:18px 0}
.venture{background:var(--card);border:1px solid var(--line);border-top:5px solid var(--c);border-radius:14px;padding:18px 18px 12px;display:flex;flex-direction:column}
.venture h3{font-size:21px}
.venture h3 a{color:var(--ink);text-decoration:none}
.venture h3 a:hover{text-decoration:underline}
.venture p{margin:0 0 10px}
.venture .who{font-size:14.5px;font-weight:600;color:var(--soft)}
.venture .sells{font-size:15px;color:var(--soft)}
.venture p:last-child{margin-top:auto}
.venture .go{font-weight:700;text-decoration:none;overflow-wrap:anywhere}
.venture ul{margin:0 0 10px;padding-left:20px}
.points{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));margin:18px 0}
.points div{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}
.points p{margin:0;color:var(--soft)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:16px 0}
.card p{margin:0 0 8px}
.card p:last-child{margin:0}
.prose{max-width:760px}
.prose h1{font-size:clamp(28px,6vw,40px);letter-spacing:-.02em;margin:30px 0 8px}
.prose li{margin:6px 0}
footer{border-top:1px solid var(--line);margin-top:44px;padding:22px 0 40px;color:var(--soft);font-size:14.5px}
footer p{margin:0 0 8px}
"""


def sitemap():
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"  <url><loc>{BASE}</loc></url>\n  <url><loc>{BASE}privacy/</loc></url>\n</urlset>\n")


def main():
    files = {"index.html": home(), "privacy/index.html": privacy(), "style.css": CSS, "sitemap.xml": sitemap()}
    if OWN:
        files["404.html"] = not_found()
        files["robots.txt"] = f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n"
    for name, text in files.items():
        if re.search(r"\b(Ltd|Limited)\b", re.sub(r"<[^>]+>", " ", text)):
            sys.exit(f"{name}: the words Ltd or Limited must never appear (the owner is a sole trader).")
    check = "--check" in sys.argv
    changed = []
    for name, text in files.items():
        p = os.path.join(OUT, name)
        old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
        if old != text:
            changed.append(name)
            if not check:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, "w", encoding="utf-8") as f:
                    f.write(text)
    if check and changed:
        sys.exit("Out of date, run python3 tools/build_lab_site.py: " + ", ".join(changed))
    print(("Up to date" if not changed else "Wrote " + ", ".join(changed)) + f". {len(ventures())} businesses, {len(books())} books shown.")


if __name__ == "__main__":
    main()

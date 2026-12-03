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


def css_v():
    # A short mark made from the styles themselves, so a browser that kept the old stylesheet asks for the new one
    # the moment the look changes (seen 2 Dec 2026: the new page showed with the old styles for returning visitors).
    import hashlib
    return hashlib.sha256(CSS.encode("utf-8")).hexdigest()[:8]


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
<meta name="theme-color" content="#09090B">
<meta name="color-scheme" content="dark">
<link rel="icon" href="{BASE}logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{BASE}logo-512.png">
<link rel="preload" href="{BASE}fonts/space-grotesk.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{BASE}fonts/inter.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{BASE}style.css?v={css_v()}">
"""


def header():
    return f"""</head>
<body>
<div class="bg" aria-hidden="true"></div>
<header class="site"><div class="wrap">
<a class="logo" href="{BASE}"><img src="{BASE}logo.svg" alt="" width="30" height="30"><span>{e(NAME)}</span></a>
<nav aria-label="Main"><a href="{BASE}#ventures">Ventures</a><a href="{BASE}#how">How it works</a><a href="{BASE}#contact" class="navbtn">Contact</a></nav>
</div></header>
"""


def footer():
    li = f'<a href="{e(C["linkedin"])}" rel="noopener">LinkedIn</a>' if C.get("linkedin") else ""
    return f"""<footer><div class="wrap">
<div class="fgrid">
<div>
<a class="logo" href="{BASE}"><img src="{BASE}logo.svg" alt="" width="26" height="26"><span>{e(NAME)}</span></a>
<p class="mono fpill">UK VENTURE STUDIO</p>
</div>
<div>
<h2>Who we are</h2>
<p><b>{e(NAME)} is a trading name of {e(C['owner_name'])}</b>, a sole trader in the United Kingdom.</p>
<p>{e(C['address'])}</p>
</div>
<div>
<h2>Links</h2>
<p class="flinks"><a href="{BASE}">Home</a><a href="{BASE}privacy/">Privacy</a><a href="mailto:{e(C['email'])}">{e(C['email'])}</a>{li}</p>
</div>
</div>
<p class="fnote">Our rule websites give general information, not legal advice, and none of them is run by the government.</p>
</div></footer>
<script>(function(){{var c=document.querySelectorAll('.tile');for(var i=0;i<c.length;i++)c[i].addEventListener('pointermove',function(ev){{var r=this.getBoundingClientRect();this.style.setProperty('--mx',(ev.clientX-r.left)+'px');this.style.setProperty('--my',(ev.clientY-r.top)+'px');}});}})();</script>
</body>
</html>
"""


def home():
    vs = ventures()
    cards = []
    for i, v in enumerate(vs):
        tag = (C["lines"].get(v["id"]) or {}).get("tag", "Venture")
        sells = (f'<span class="sells">Free to use. Also sells <a href="{e(v["sells"][2])}">{e(v["sells"][0])}, {e(v["sells"][1])}</a></span>'
                 if v["sells"] else '<span class="sells">Free to use. Nothing is sold on it.</span>')
        model = "FREE TOOLS + PAID PACK" if v["sells"] else "FREE TOOLS"
        host = re.sub(r"^https?://", "", v["site"]).rstrip("/")
        shown = host if "/" not in host else "Open the website"
        wide = " wide" if i % 4 in (0, 3) else ""
        if i == len(vs) - 1 and len(vs) % 2 == 1:
            wide = " full"
        cards.append(f"""<article class="tile venture{wide}" style="--c:{e(v['colour'])}">
<div class="meta"><span class="tag mono">{e(tag.upper())}</span><span class="tag mono dim">{model}</span><span class="live mono"><i></i>LIVE</span></div>
<h3><a href="{e(v['site'])}">{e(v['name'])}</a></h3>
<p class="who">{e(v['who'])}</p>
<p class="what">{e(v['what'])}</p>
<p>{sells}</p>
<p class="foot"><a class="go" href="{e(v['site'])}">{e(shown)} <span aria-hidden="true">&rarr;</span></a></p>
</article>""")
    bk = books()
    if bk:
        items = "".join(f'<li><a href="{e(b["amazon_link"])}" rel="noopener">{e(b["title"])}</a></li>' for b in bk)
        cards.append(f"""<article class="tile venture full" style="--c:#34d399">
<div class="meta"><span class="tag mono">BOOKS</span><span class="live mono"><i></i>LIVE</span></div>
<h3>{e(BOOKS.get('publisher', 'Books'))}</h3>
<p class="who">Short books on Amazon</p>
<p class="what">The same rules as the websites, each in one short book. Written with the help of AI. Not legal advice.</p>
<ul>{items}</ul>
</article>""")
    n = len(vs)
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}.get(n, str(n))
    desc = f"{NAME} is an independent UK venture studio. We test, build and run any promising business model: software, web utilities, e-commerce, physical goods or automated services. See our first {words} live launches."
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": NAME, "url": BASE,
          "logo": BASE + "logo-512.png", "description": C["tagline"],
          "founder": {"@type": "Person", "name": C["owner_name"]}}
    if C.get("linkedin"):
        ld["sameAs"] = [C["linkedin"]]
    site_ld = ""
    if OWN:  # Google only supports a site name for a site at the top of its own address
        site_ld = ('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@type": "WebSite",
                   "name": NAME, "url": BASE}, ensure_ascii=False) + "</script>\n")
    live = f"{n} LIVE VENTURE" + ("" if n == 1 else "S")
    return (head(f"{NAME}: {C['tagline']}", desc, "")
            + f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n' + site_ld
            + header() + f"""<main>
<section class="hero"><div class="glow" aria-hidden="true"></div><div class="wrap">
<p class="pills"><span class="pill mono"><i class="dot"></i>{live}</span><span class="pill mono">UK VENTURE STUDIO</span></p>
<h1>We test, build and run <span class="grad">any promising business.</span></h1>
<p class="lead">{e(NAME)} is an independent UK venture studio. We spot a real need, test a small business that could meet it, and keep building and running the ones that work.</p>
<p class="lead small">Software, web utilities, e-commerce, physical goods, automated services: the model is whatever fits the opportunity. Our first {words} launches are live below.</p>
<p class="cta"><a class="btn" href="#ventures">See what is live <span aria-hidden="true">&darr;</span></a><a class="btn ghost" href="#how">How the lab operates</a></p>
</div></section>

<section id="ventures"><div class="wrap">
<p class="eyebrow mono">01 / PORTFOLIO</p>
<h2>Our first live launches</h2>
<p class="soft sub">The first {words} ventures are websites that help people in the UK with rules that have just changed. They are where we started, not a limit on what we build next.</p>
<div class="bento">
{chr(10).join(cards)}
<article class="tile next full">
<div class="meta"><span class="tag mono">NEXT</span><span class="tag mono dim">ANY MODEL</span></div>
<h3>The next venture need not be a website.</h3>
<p class="what">Software, a web utility, an online shop, physical goods or an automated service. We follow the opportunity, not a category.</p>
</article>
</div>
</div></section>

<section id="how"><div class="wrap">
<p class="eyebrow mono">02 / PROCESS</p>
<h2>How the lab operates</h2>
<p class="soft sub">The same loop for every venture, whatever it sells.</p>
<ol class="steps">
<li class="tile"><span class="num mono">01</span><h3>Spot the opportunity</h3><p>We look for a moment when people need something and cannot easily get it: a clear answer, a simple tool, a product, a service. Our first launches began where UK rules had just changed.</p></li>
<li class="tile"><span class="num mono">02</span><h3>Validate fast</h3><p>We put a small version in front of real people within days, not months, and watch what they do. Real use and real sales decide, not our opinion.</p></li>
<li class="tile"><span class="num mono">03</span><h3>Build what works</h3><p>Ventures that show demand get more: more depth, better design, paid products where they save someone real work. Each one is built to pay its own way.</p></li>
<li class="tile"><span class="num mono">04</span><h3>Scale winners, stop the rest</h3><p>We keep running and improving what earns its place, and we close what does not. A launch is the start of the work.</p></li>
</ol>
<div class="principles">
<div class="tile"><h3>Open about how it is made</h3><p>The lab is one person's business. Everything is built and kept up to date with the help of AI, working to rules the owner has set. We say so on purpose.</p></div>
<div class="tile"><h3>Fair to customers</h3><p>On our first launches the tools and guides are free with no sign-up. Paid packs are one payment, no subscription, with your money back within 14 days if they are not useful to you.</p></div>
<div class="tile"><h3>Honest about what we are not</h3><p>We make no promises we cannot keep. Our rule websites are general information, checked against the official source. They are not legal advice and not part of the government.</p></div>
</div>
</div></section>

<section id="contact"><div class="wrap">
<div class="tile contact">
<p class="eyebrow mono">03 / CONTACT</p>
<h2>Talk to the lab</h2>
<p class="soft">Found a mistake, have a question, or want to suggest something we should build?</p>
<p><a class="btn" href="mailto:{e(C['email'])}">{e(C['email'])}</a></p>
<p class="soft fine">We cannot give advice on your own case. If you bought a pack, the quickest way to reach us is to reply to your payment receipt.</p>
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
<li>Its fonts and pictures come from this website itself, not from another company.</li>
<li>It is shown to you by Cloudflare Pages, from files kept on GitHub. Like any web host, Cloudflare receives technical details such as your IP address when your browser asks for a page, and may keep them in its logs for security. <a href="https://www.cloudflare.com/privacypolicy/" rel="noopener">Cloudflare's privacy policy</a> explains this.</li>
</ul>

<h2>If you email us</h2>
<p>We receive your email address and whatever you write. We use them only to read and answer your message, because it is in our and your interest that we can reply (the law calls this "legitimate interests"). Messages are passed on and stored by our email providers. We keep a message only for as long as we need it to deal with your question and anything that follows from it. We do not add you to a mailing list.</p>

<h2>Our other websites</h2>
<p>Each website listed on our home page has its own note at the foot of its pages. In short:</p>
<ul>
<li><b>Counting page views.</b> They count how many times each page is opened, using a free counting service. This uses no cookies and collects no names or other personal details.</li>
<li><b>Weekly totals from Cloudflare.</b> For the sites with their own address we also read from Cloudflare how many pages and requests each site had in the last 7 days. These are totals only: nothing about any one visitor.</li>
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


CSS = """@font-face{font-family:"Space Grotesk";src:url(fonts/space-grotesk.woff2) format("woff2");font-weight:300 700;font-display:swap}
@font-face{font-family:"Inter";src:url(fonts/inter.woff2) format("woff2");font-weight:100 900;font-display:swap}
@font-face{font-family:"JetBrains Mono";src:url(fonts/jetbrains-mono.woff2) format("woff2");font-weight:100 800;font-display:swap}
:root{color-scheme:dark;--bg:#09090B;--bg2:#0B0F17;--card:rgba(255,255,255,.03);--card2:rgba(255,255,255,.055);--ink:#FAFAFA;--soft:#A1A1AA;--dim:#71717A;--line:rgba(255,255,255,.08);--line2:rgba(255,255,255,.14);--em:#34D399;--cy:#22D3EE;--display:"Space Grotesk","Inter",system-ui,sans-serif;--body:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;--mono:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:84px;background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.65 var(--body);-webkit-font-smoothing:antialiased;overflow-x:hidden}
.bg{position:fixed;inset:0;z-index:-1;background:radial-gradient(rgba(255,255,255,.07) 1px,transparent 1px) 0 0/26px 26px,linear-gradient(180deg,var(--bg) 0%,var(--bg2) 100%);-webkit-mask-image:linear-gradient(180deg,#000 0%,rgba(0,0,0,.55) 60%,rgba(0,0,0,.25) 100%);mask-image:linear-gradient(180deg,#000 0%,rgba(0,0,0,.55) 60%,rgba(0,0,0,.25) 100%)}
a{color:var(--em);text-underline-offset:3px}
a:focus-visible,.btn:focus-visible{outline:2px solid var(--cy);outline-offset:3px;border-radius:6px}
::selection{background:rgba(52,211,153,.3)}
.mono{font-family:var(--mono);font-size:11.5px;font-weight:500;letter-spacing:.08em}
.wrap{max-width:1120px;margin:0 auto;padding:0 20px}
header.site{position:sticky;top:0;z-index:20;background:rgba(9,9,11,.62);-webkit-backdrop-filter:blur(12px) saturate(140%);backdrop-filter:blur(12px) saturate(140%);border-bottom:1px solid var(--line)}
header.site .wrap{display:flex;gap:12px;align-items:center;justify-content:space-between;min-height:62px}
.logo{display:flex;align-items:center;gap:10px;font:600 16.5px/1 var(--display);letter-spacing:-.02em;color:var(--ink);text-decoration:none;white-space:nowrap}
.logo img{display:block;border-radius:7px;box-shadow:0 0 0 1px var(--line2)}
nav{display:flex;align-items:center;gap:4px}
nav a{font-size:14px;font-weight:500;color:var(--soft);text-decoration:none;padding:8px 12px;border-radius:8px;white-space:nowrap;transition:color .15s,background .15s}
nav a:hover{color:var(--ink);background:rgba(255,255,255,.06)}
nav a.navbtn{color:var(--ink);border:1px solid var(--line2);margin-left:6px}
.hero{position:relative;padding:92px 0 76px;text-align:left}
.glow{position:absolute;inset:-140px 0 auto 0;height:720px;pointer-events:none;background:radial-gradient(520px 340px at 22% 34%,rgba(52,211,153,.20),transparent 70%),radial-gradient(560px 380px at 68% 22%,rgba(34,211,238,.15),transparent 70%),radial-gradient(420px 300px at 50% 72%,rgba(52,211,153,.08),transparent 70%);filter:blur(10px)}
.hero .wrap{position:relative}
.pills{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 26px}
.pill{display:inline-flex;align-items:center;gap:8px;padding:7px 12px;border:1px solid var(--line2);border-radius:999px;background:rgba(255,255,255,.04);color:#D4D4D8;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.dot,.live i{width:7px;height:7px;border-radius:50%;background:var(--em);box-shadow:0 0 0 0 rgba(52,211,153,.6);animation:pulse 2.2s infinite;display:inline-block}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(52,211,153,.55)}70%{box-shadow:0 0 0 7px rgba(52,211,153,0)}100%{box-shadow:0 0 0 0 rgba(52,211,153,0)}}
h1,h2,h3{font-family:var(--display);letter-spacing:-.03em;font-weight:600}
.hero h1{font-size:clamp(38px,7.4vw,76px);line-height:1.02;margin:0 0 24px;max-width:13em}
.grad{background:linear-gradient(92deg,var(--em) 0%,var(--cy) 85%);-webkit-background-clip:text;background-clip:text;color:transparent}
.lead{font-size:clamp(17px,2.1vw,20px);line-height:1.55;color:#D4D4D8;max-width:36em;margin:0 0 14px}
.lead.small{font-size:16.5px;color:var(--soft)}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin:30px 0 0}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--ink);color:#09090B;font-weight:600;font-size:15px;text-decoration:none;border-radius:10px;padding:12px 18px;border:1px solid transparent;transition:transform .15s,box-shadow .15s,background .15s;overflow-wrap:anywhere}
.btn:hover{transform:translateY(-1px);box-shadow:0 8px 30px rgba(52,211,153,.22)}
.btn.ghost{background:rgba(255,255,255,.04);color:var(--ink);border-color:var(--line2)}
.btn.ghost:hover{background:rgba(255,255,255,.08);box-shadow:none}
section{padding:44px 0}
.eyebrow{color:var(--em);margin:0 0 12px}
h2{font-size:clamp(28px,4.4vw,42px);line-height:1.08;margin:0 0 12px}
h3{font-size:20px;line-height:1.25;margin:0 0 8px;letter-spacing:-.02em}
.soft{color:var(--soft)}
.sub{max-width:40em;margin:0 0 28px;font-size:17px}
.fine{font-size:14px;color:var(--dim)}
.tile{position:relative;background:linear-gradient(180deg,var(--card2),var(--card));border:1px solid var(--line);border-radius:16px;padding:22px;transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);overflow:hidden}
.tile::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;background:radial-gradient(260px circle at var(--mx,50%) var(--my,0%),rgba(52,211,153,.9),rgba(34,211,238,.5) 40%,transparent 70%);-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask:linear-gradient(#000 0 0) content-box exclude,linear-gradient(#000 0 0);opacity:0;transition:opacity .25s;pointer-events:none}
.tile::after{content:"";position:absolute;inset:0;border-radius:inherit;background:radial-gradient(340px circle at var(--mx,50%) var(--my,0%),rgba(52,211,153,.07),transparent 60%);opacity:0;transition:opacity .25s;pointer-events:none}
.tile:hover{transform:translateY(-3px);border-color:transparent;box-shadow:0 18px 50px -20px rgba(0,0,0,.8)}
.tile:hover::before,.tile:hover::after{opacity:1}
.tile>*{position:relative;z-index:1}.tile>.meta{position:relative}
.bento{display:grid;gap:14px;grid-template-columns:repeat(6,1fr)}
.venture{grid-column:span 2;display:flex;flex-direction:column;min-height:270px}
.venture.wide{grid-column:span 4}
.full{grid-column:1/-1}
.venture::marker{content:""}
.meta{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:0 0 18px;padding-right:64px;min-height:24px}
.tag{padding:4px 8px;border:1px solid var(--line2);border-radius:6px;color:#D4D4D8;background:rgba(255,255,255,.03);font-size:10.5px}
.tag.dim{color:var(--dim)}
.live{position:absolute;top:2px;right:0;display:inline-flex;align-items:center;gap:7px;color:var(--em);font-size:10.5px}
.venture h3{font-size:26px}
.venture.wide h3{font-size:30px}
.venture h3 a{color:var(--ink);text-decoration:none}
.venture h3 a::after{content:"";position:absolute;inset:0}
.venture h3{position:static}
.venture p{margin:0 0 10px}
.venture .who{font-size:13.5px;color:var(--dim);font-weight:500}
.venture .what{color:#D4D4D8;max-width:34em}
.venture .sells{font-size:14px;color:var(--soft)}
.venture .sells a{position:relative;z-index:2}
.venture .foot{margin:auto 0 0;padding-top:10px}
.venture .go{font:500 13px var(--mono);text-decoration:none;color:var(--em);overflow-wrap:anywhere}
.venture ul{margin:0 0 10px;padding-left:20px}
.venture::selection{background:none}
.venture{border-top-color:var(--line)}
.venture .meta .tag:first-child{border-color:color-mix(in srgb,var(--c) 60%,white 10%);box-shadow:inset 0 0 0 99px color-mix(in srgb,var(--c) 28%,transparent)}
.next{background:repeating-linear-gradient(135deg,rgba(255,255,255,.025) 0 10px,transparent 10px 20px);border-style:dashed;border-color:var(--line2)}
.next h3{font-size:24px}
.next .what{color:var(--soft);margin:0;max-width:40em}
.steps{list-style:none;margin:0 0 14px;padding:0;display:grid;gap:14px;grid-template-columns:repeat(4,1fr)}
.steps .num{display:inline-block;color:var(--em);border:1px solid rgba(52,211,153,.35);background:rgba(52,211,153,.08);border-radius:6px;padding:3px 7px;margin:0 0 16px}
.steps p,.principles p{margin:0;color:var(--soft);font-size:15.5px}
.principles{display:grid;gap:14px;grid-template-columns:repeat(3,1fr)}
.principles h3{font-size:18px}
.contact{padding:38px 28px;text-align:center;background:radial-gradient(600px 220px at 50% 0%,rgba(52,211,153,.12),transparent 70%),linear-gradient(180deg,var(--card2),var(--card))}
.contact h2{margin-bottom:8px}
.contact p{margin:0 auto 18px;max-width:34em}
.contact .fine{margin-bottom:0}
.prose{max-width:760px;padding-top:34px;padding-bottom:20px}
.prose h1{font-size:clamp(34px,6vw,52px);line-height:1.05;margin:20px 0 14px}
.prose h2{font-size:23px;margin:36px 0 8px;letter-spacing:-.02em}
.prose p,.prose li{color:#D4D4D8}
.prose .lead{color:var(--soft)}
.prose li{margin:6px 0}
footer{border-top:1px solid var(--line);margin-top:56px;padding:40px 0 44px;color:var(--soft);font-size:14px;background:rgba(0,0,0,.25)}
.fgrid{display:grid;gap:28px;grid-template-columns:1.1fr 1.6fr 1fr}
footer h2{font:500 11px var(--mono);letter-spacing:.1em;text-transform:uppercase;color:var(--dim);margin:4px 0 12px}
footer p{margin:0 0 8px}
footer b{color:#E4E4E7;font-weight:600}
.fpill{display:inline-block;margin-top:14px;color:var(--dim)}
.flinks{display:flex;flex-direction:column;gap:8px}
.flinks a{color:var(--soft);text-decoration:none;overflow-wrap:anywhere}
.flinks a:hover{color:var(--ink)}
.fnote{margin:30px 0 0;padding-top:18px;border-top:1px solid var(--line);color:var(--dim);font-size:13px}
@media (max-width:900px){.steps{grid-template-columns:repeat(2,1fr)}.principles{grid-template-columns:1fr}.venture,.venture.wide{grid-column:span 3}.fgrid{grid-template-columns:1fr 1fr}.fgrid>div:first-child{grid-column:1/-1}}
@media (max-width:640px){body{font-size:16px}.wrap{padding:0 16px}.hero{padding:56px 0 44px}section{padding:32px 0}.bento{grid-template-columns:1fr}.venture,.venture.wide,.full{grid-column:1/-1;min-height:0}.venture h3,.venture.wide h3{font-size:24px}.steps{grid-template-columns:1fr}.fgrid{grid-template-columns:1fr}nav a{padding:8px 8px;font-size:13.5px}nav a:first-child{display:none}.logo{font-size:14.5px;gap:8px;min-width:0}.logo img{width:26px;height:26px}nav a.navbtn{margin-left:2px}.btn{width:100%;justify-content:center}.contact{padding:28px 18px}.tile{padding:20px}}
@media (max-width:420px){nav a:nth-child(2){display:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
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

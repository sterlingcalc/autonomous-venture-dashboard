"""The lab's books on Amazon ('Fair Notice Guides'): one small box on the right pages of each lab website.

The three site build scripts import this and call box(site, path) once for every page. What it shows comes from
tools/books.config.json. While a book's 'amazon_link' is empty, box() gives back nothing, so the sites do not
change until a book can really be bought. See CLAUDE.md, "Books on Amazon".

Honest selling: the box says the book is the lab's own, that it was written with the help of AI and that it is
not legal advice. The link is a plain one: no referral code and no tracking tag. The build stops if the address
is not a plain Amazon.co.uk book page.
"""
import html
import json
import os
import re

e = html.escape
# BOOKS_CONFIG names another settings file. It is only for trying the box out before a book is live
# (see tools/books.test.py). Never set it when building pages that will be published.
CFG = json.load(open(os.environ.get("BOOKS_CONFIG") or os.path.join(os.path.dirname(__file__), "books.config.json"), encoding="utf-8"))

# A plain Amazon.co.uk book page and nothing else: https://www.amazon.co.uk/dp/ and the book's ten-letter code.
# Anything after the code (a referral tag, a search trail) is refused, so no tag can slip in by copy and paste.
PLAIN_LINK = re.compile(r"https://www\.amazon\.co\.uk/dp/[A-Z0-9]{10}/?")


def _money(p):
    return "£" + (str(int(p)) if float(p) == int(p) else f"{p:.2f}")


def check(cfg=CFG):
    """Stops the build, with a plain message, if the settings are wrong. Gives back the list of books."""
    seen = set()
    for b in cfg["books"]:
        for k in ("id", "site", "title", "who", "line", "pages", "amazon_link", "live_since"):
            if k not in b:
                raise SystemExit(f"books.config.json: the book '{b.get('id', '?')}' has no '{k}'")
        if b["id"] in seen:
            raise SystemExit(f"books.config.json: two books are called '{b['id']}'")
        seen.add(b["id"])
        link = b["amazon_link"]
        if link:
            if not PLAIN_LINK.fullmatch(link):
                raise SystemExit(f"books.config.json: the Amazon address of '{b['id']}' must be a plain book page, "
                                 "https://www.amazon.co.uk/dp/ and the ten-letter code, with nothing after it")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", b["live_since"]):
                raise SystemExit(f"books.config.json: '{b['id']}' has an Amazon address but no 'live_since' date (2026-12-04)")
            if not (b.get("ebook_gbp") or b.get("paperback_gbp")):
                raise SystemExit(f"books.config.json: '{b['id']}' has an Amazon address but no price. Put in the prices seen on Amazon")
    return cfg["books"]


BOOKS = check()


def live(site):
    """The books of this site that can be bought today."""
    return [b for b in BOOKS if b["site"] == site and b["amazon_link"]]


def _prices(b):
    parts = []
    if b.get("ebook_gbp"):
        parts.append(f"Kindle e-book {_money(b['ebook_gbp'])}")
    if b.get("paperback_gbp"):
        parts.append(f"paperback {_money(b['paperback_gbp'])}")
    return " and ".join(parts)


def box(site, path):
    """The box for one page: empty unless a live book of this site names the page under 'pages'.
    It carries its own few styles, from colours every lab site already has, so no style.css needs a change."""
    out = []
    for b in live(site):
        if path not in b["pages"]:
            continue
        out.append(
            '<aside class="book" style="background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:30px 0 0">'
            f'<p style="margin:0 0 6px"><b style="display:inline-block;font-size:13px;padding:2px 8px;border-radius:99px;background:var(--ok-bg)">{e(b["who"])}: our book</b></p>'
            f'<p style="margin:4px 0 10px"><b>{e(b["title"])}.</b> {e(b["line"])} {e(_prices(b))} on Amazon when we last looked: Amazon shows the price on the day.</p>'
            f'<p style="margin:4px 0 10px"><a href="{e(b["amazon_link"])}" rel="noopener" style="display:inline-block;font-weight:700;border:2px solid var(--brand);color:var(--brand);border-radius:10px;padding:10px 16px;text-decoration:none">See the book on Amazon</a></p>'
            f'<p style="margin:0;font-size:14.5px;color:var(--soft)">We wrote this book and publish it ourselves, as {e(CFG["publisher"])}. It was written with the help of AI. It is general information, not legal advice. This site stays free.</p>'
            '</aside>')
    return "\n".join(out)


def at(site, path, not_found=False):
    """What a build script puts straight after a page's own content: the box on a line of its own, or nothing at
    all (not even an empty line), so a page with no live book is written exactly as it was before."""
    b = "" if not_found else box(site, path)
    return "\n" + b if b else ""


def links(site):
    """(title, address) of each live book of a site, for a Venture Guide or a list."""
    return [(b["title"], b["amazon_link"]) for b in live(site)]

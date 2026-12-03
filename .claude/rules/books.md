---
description: The "See the book on Amazon" box on the sites
paths:
  - "tools/books*"
---

## Books on Amazon (the link on the sites, ready since 1 Dec 2026)

The lab's books ("Fair Notice Guides" on Amazon KDP) are linked from the websites with one small box, "See the book on Amazon". **Nothing is shown until a book can really be bought.**

- **`tools/books.config.json`** lists each book: its site, its title, one plain line, the prices, the pages that show the box (`pages`, where `""` is the home page) and `amazon_link`. **`tools/books.py`** draws the box, and the Fair Notice, Job Rights Check and Host Rules Check build scripts call `books.at(SITE_ID, path, not_found)` straight after each page's own content. While `amazon_link` is empty the pages are written exactly as before.
- **The day Amazon shows a book as live:** open its page on Amazon.co.uk (in the owner's browser, or with the page reader) and see the right title and the prices. Put the page's plain address into `amazon_link` (`https://www.amazon.co.uk/dp/` and the book's ten-letter code, nothing after it), the date into `live_since`, and the prices seen on Amazon into `ebook_gbp` and `paperback_gbp` (0 for a format not on sale yet). Run that site's build script, proofread one page with the box, push, and add the link to the Venture Guides.
- **A plain link only.** No referral code and no tracking tag, ever: the build stops if the address is anything but a plain Amazon.co.uk book page. The lab is not in Amazon's referral scheme and must not join it without the owner's yes to a new account.
- **Honest selling.** The box says the book is the lab's own, that it was written with the help of AI, that it is not legal advice and that the site stays free. Keep all four. No star ratings, no "bestseller", no review quotes unless Amazon's own page shows them on the day and they are real.
- **Where it goes.** Only on pages written for the people the book is for (landlords, employers, hosts), never on a page written for tenants or for workers who have lost a job, and never on the two sales pages, so the advert tests of the packs stay clean.
- **When a price changes on Amazon,** change it here and run the build script. The box already tells readers that Amazon shows the price on the day.
- After changing `tools/books.py` or the settings, run `python3 tools/books.test.py`. To see the box before a book is live, copy the settings to a file outside the repository, fill in a pretend address, and build with `BOOKS_CONFIG=<that file>`; then build again without it and see that `git status` shows no page changed.

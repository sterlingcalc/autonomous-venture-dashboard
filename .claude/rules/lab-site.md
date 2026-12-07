---
paths: []
---
**RETIRED 7 Dec 2026: Tom manages this site himself and the folder and build script were deleted from the repo. See HANDS OFF in CLAUDE.md. Do nothing below.**

---
description: The lab's own public page and LinkedIn page
paths:
  - "sites/autonomous-venture-lab/**"
  - "tools/build_lab_site.py"
  - "tools/lab-site.config.json"
  - "tools/lab-brand.cjs"
  - "linkedin-queue.md"
---

## Autonomous Venture Lab website and LinkedIn page (since 2 Dec 2026)

The owner asked in Claude (2 Dec 2026, 02:07 UTC) for a public face for the lab itself, kept up to date for good. It is **not a business**: it is not under `ventures`, it sells nothing, it is not counted and the "no new ventures until £100" rule is not broken by keeping it up. He trades as a **sole trader: never write "Ltd" or "Limited"** about the lab or any of its businesses.

- **The site** is `sites/autonomous-venture-lab/`, live at its own address, https://autonomousventurelab.co.uk/ (bought on 2 Dec 2026 for £4.20 from the lab capital with the owner's yes, renews each December; `address_of_site` in `tools/lab-site.config.json`). It is the fourth line in `connect-own-addresses.yml`, and the build writes its `404.html` and `robots.txt` and sends a visitor on the old free address on to the new one. `tools/build_lab_site.py` writes every page from four files: `data.json` (the businesses and their addresses), `tools/shop.config.json` (what each sells), `tools/books.config.json` (books Amazon shows as live) and `tools/lab-site.config.json` (name, tagline, the owner's name and address for the footer, the contact email, one short line and a colour for each business).
- **Keep it in step, every run.** After adding or changing a business, a pack, a price, a book link or a site's address, run `python3 tools/build_lab_site.py` and push the change with the rest. Give a new business its `lines` and `colours` entry in the settings first (without one it gets the first sentence of its Venture Guide). An upkeep run runs `python3 tools/build_lab_site.py --check`, which fails if a page is out of date.
- **The look (the owner's brief in Claude, 2 Dec 2026, 02:58 UTC).** A dark studio style throughout, with no light version: obsidian background (`#09090B` / `#0B0F17`), a see-through sticky top bar, an emerald and cyan glow behind the headline, a faint dot grid, Space Grotesk for headings, Inter for text and JetBrains Mono for the small status pills, and the businesses in a grid of glass cards with a category tag and a LIVE mark each. The three fonts are open-licence files kept in `sites/autonomous-venture-lab/fonts/`: never load a font or script from another company, because the privacy page says the site does not. The status pills state facts only (the count of live businesses comes from `data.json`).
- **Look before changing the layout.** Open the live page at phone size and PC size in a test browser first, change one thing, and look again in light and dark before pushing. No sideways scrolling at phone size.
- **The footer line must stay on every page:** "Autonomous Venture Lab is a trading name of <owner's name>", with the postal address. The name and address are the ones he gave in Claude for the sales pages. Change them only from his own words in Claude.
- **The privacy page says the site sets no cookies, has no forms and counts nothing.** If any of that changes, change the page and `privacy_updated` in the same run. It also says in short what the business websites do (page view counts, Stripe): keep it true when those change.
- `BingSiteAuth.xml` in the site folder is Bing Webmaster Tools' ownership file for this address (added 2 Dec 2026), and a copy of the owner's Google file sits beside it. Never delete, move or change either. The stylesheet link carries a short mark made from the styles (`css_v()` in the build script), so a returning visitor's browser fetches new styles at once: keep it.
- **Pictures:** `logo.svg` is drawn by hand. `NODE_PATH=$(npm root -g) node tools/lab-brand.cjs` makes `logo-512.png`, `share.png` and `linkedin-banner.png` (1128 by 191) from it and the tagline. Run it when the name, tagline or logo changes.
- **How the lab is described (the owner's words in Claude, 2 Dec 2026, 02:45 UTC).** An independent UK venture studio that tests, builds and runs any promising business model: software, web utilities, e-commerce, physical goods, automated services or other ventures (he widened it at 02:49 UTC: not only "digital"). The UK rule websites are shown as its first launches, never as the only thing it does. Do not narrow the home page, the tagline or the LinkedIn page back to rule websites. This is wording only: "Focus rules" still decide what may be built.
- **Honest wording.** No claims, no review quotes, no visitor or sales figures. That includes "profitable": say a launch is built to pay its own way until the ledger shows a profit. It says the sites are built with the help of AI and are not legal advice: keep both.
- **The LinkedIn page** is the lab's company page (its address is `linkedin` in the settings once made, and it then shows in the footer). In his browser, when it answers: keep its About text, website and logo in step with the site. **A post in public still waits for his yes**: write new posts in a batch and put them in front of him. Never message anyone. His LinkedIn sign-in also looks after pages of his other businesses: open only the lab's own pages.
- **The weekly run** (`weekly-lab-presence-and-site-upkeep`, Saturdays 10:47 UK time, the owner's request of 2 Dec 2026, the "lab-presence-weekly" card under `schedule`) reads the page view counts and, in his browser, Search Console and Bing, ships one to three small layout or search improvements, keeps this site and the LinkedIn page details in step, and writes new posts into `linkedin-queue.md`. He asked for PostHog: the sites do not use it and promise no cookies, so do not add it without his yes to a new account and a changed privacy page.
- **`linkedin-queue.md`** at the top of the repository holds posts for the lab's LinkedIn page: "Waiting", "Approved", "Posted". Add a post when a site, product or real milestone goes live. Publish one only after his yes to its words in Claude.
- What is done and what is waiting is under `public_presence` in `hq-state.json`.

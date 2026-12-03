---
description: Page view counts
paths:
  - "tools/page-views*"
  - ".github/workflows/count-page-views.yml"
  - "tools/build_*.py"
---

## Page view counts

- Every page of a lab website adds one to its own free counter each time it is opened (`count_js` in the site's build script). The counters are on Abacus (abacus.jasoncameron.dev), which needs no account. No cookies are used, and every page says at the bottom that page views are counted.
- `.github/workflows/count-page-views.yml` runs `tools/page-views.mjs` three times a day, at 04:40, 12:40 and 20:40 UTC (three times since 1 Dec 2026, because GitHub often skips a timed run: if none shows for a morning, start it by hand). It reads the counters listed through `tools/page-views.config.json` and each site's `sitemap.xml`, and writes the `visitors` line and the `page_views` block of that business in `data.json`. Those two belong to that script: never type them by hand, and keep them in place when you change the rest of a business card.
- **The two sales pages also count button presses** (since 1 Dec 2026): one counter for the buy button and one for the free sample, named under `presses` in `tools/page-views.config.json` and added to by `tools/shop.py`. One press is counted for each visit to the page. The daily count writes them into `page_views.presses` of the business, apart from the page views and never added to them. **A press of the buy button is not a sale.** Only Stripe shows sales. They are there so an advert test can be read step by step: page opened, sample taken, buy pressed, paid.
- **It counts once and retries only the save** (since late on 1 Dec 2026). Counting takes about two minutes, and other runs save to the repository every few minutes, so the workflow keeps the count in a file outside the repository (`--keep`) and puts it onto the newest `data.json` (`--from`) for each try, up to eight. Before that a run counted again for each of three tries and lost them all (22:16 UTC that day). Keep it that way.
- **A line for each day** (since 1 Dec 2026). The same script keeps `page_views.by_day` for each business: one line for each day the count ran, holding the running totals at the last count of that day (UTC). `total` is all page views; a site with a pack on sale (found through `tools/shop.config.json`) also has `sales_page`, `sample` and `buy`, where a press counter is told apart by `buy` or `sample` in its name. The last 60 days are kept, and the first count of a new day is saved even when nothing moved. The business card shows the rise from one line to the next under "Day by day" (`dayByDayHtml` in `app.js`). It belongs to the script like the rest of `page_views`: never type a line by hand, and never fill in a day the count missed. Read it beside Google Ads and Stripe when judging an advert test.
- **They are page views, not people.** One person reading 3 pages counts as 3, and some search engine robots are counted. The counter names are public, so the totals are a rough guide. Never report them as visitors, customers or leads.
- If the service cannot be read, the script saves nothing. Never fill in a guess. The service is free and run by one person, so it could stop: if the workflow keeps failing, say so in the changelog and look for another free counter.
- A new website needs its own `COUNT_SPACE` and `count_js` in its build script, and a line under `sites` in `tools/page-views.config.json`. After changing `tools/page-views.mjs`, run `node --test tools/page-views.test.mjs`.

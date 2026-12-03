---
description: The weekly link check
paths:
  - "tools/check-links*"
  - ".github/workflows/check-links.yml"
  - "sites/**/*.html"
---

## Checking the links on the websites (since 1 Dec 2026)

- `.github/workflows/check-links.yml` runs `tools/check-links.mjs` every Monday at 05:20 UTC and by hand. It reads every page under `sites/` and checks two things: links between the lab's own pages (is the page there, and the place on the page), and links to other websites (GOV.UK, Acas, councils), asked for once each, slowly, from GitHub's machines. It changes no file, reads no key and needs no sign-in. The result is the run's summary.
- **The run fails only when a link is plainly broken:** one of our own links leads nowhere, an outside page answers "not found", or a GOV.UK page shows its "withdrawn" notice. A page that has moved is listed and does not fail the run. Neither does a website that will not answer a robot (Glasgow, Stirling, Cardiff and Aberdeen councils on the first day): that says nothing about the page.
- **Read its newest run at the daily review after each Monday, and start it by hand after adding several pages or a new site.** For a page that is not found or has moved: find the new address on the official site, **read the page there**, check the facts the site takes from it, and only then change the address in the site's facts file or build script. Never swap in an address that has not been opened and read. A page that has moved may have been rewritten.
- **A "not found" can be wrong.** On the first day VisitScotland's levy guidance PDF answered 404 to GitHub's machines while the lab's page reader opened it as normal. `opens_for_a_reader` in `tools/check-links.config.json` lists such pages with the date the lab opened and read them. They are listed apart and do not fail the run. Add a page there only after opening it and seeing the right document, open each one again by hand when reading a weekly run, and never add one just to make the run pass.
- **Prefer the address of a GOV.UK web page to the address of a file** (`assets.publishing.service.gov.uk/...pdf`). A file's address changes whenever the government replaces the file: the unfair dismissal factsheet, a main source for Job Rights Check, had gone within a day of being read (found 1 Dec 2026) and is now a web page.
- **The packs and books carry official links too, and they are not in this repository.** When an address changes on a site, search the pack and book sources under `/mnt/project-files/` for the same address and change it there, so the next rebuild carries it. A link that only moved does not need a rebuild by itself.
- To check only the links between our own pages, with no internet: `node tools/check-links.mjs --inside-only`. Run it after adding a page to any site. After changing the script, run `node --test tools/check-links.test.mjs`.
- The "Link check" card under `schedule` in `data.json` gives the same timetable. Change both together.

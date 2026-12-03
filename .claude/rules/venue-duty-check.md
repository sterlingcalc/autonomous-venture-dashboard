---
description: Venue Duty Check, the fourth website
paths:
  - "sites/venue-duty-check/**"
  - "tools/build_venue_duty_check.py"
---

## Venue Duty Check (the fourth website, since 1 Dec 2026)

A free site about Martyn's Law (the Terrorism (Protection of Premises) Act 2025) for people who run village halls, churches, clubs, pubs and other venues: a checker (covered or not, and which tier) and plain guides. Live at https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/venue-duty-check/ (the shared free address). **Nothing is sold on it.**

- **The law is not in force.** On 1 Dec 2026 the regulator (the Security Industry Authority, SIA) said it is expected in spring 2027 and gave no day. Keep every duty worded as "will" or "expected" until GOV.UK says it has started, then rewrite the pages.
- **Facts first.** `sites/venue-duty-check/facts.json` holds what the Act, the Home Office and the SIA said on the day they were read. Wording under `quotes` is copied word for word (some are part of a sentence): never put anything there that was not read word for word. `in_our_words` gives the paragraph each of the lab's own summaries came from. `tools/build_venue_duty_check.py` builds every page from that file, and `says()` only quotes what is held there. Change the facts, then run the script, and change `CHECKED` when the pages are read again.
- **Say what is free.** The SIA's planning tool and ProtectUK's flowcharts are free, the Home Office says venues do not need to spend money on consultants, and the SIA says neither it nor the Home Office endorses companies or services. Every page keeps pointing to the free official material. Never call anything on this site, or anything the lab might sell later, approved, certified or required.
- **It is about getting ready, not about security methods.** Only restate what the official pages say. Do not write the lab's own advice on how to respond to an attack: point to ProtectUK.
- **The lab's own lists and readings stay marked as ours** ("A simple way to start", "What to do before it starts", the village hall with a yearly fair, the 24 months sum).
- **The checker** (`CHECK_JS`, home page) takes its two numbers and the four always-standard uses from `tiers` in `facts.json`. Each use in Schedule 1 has small print the checker does not test, so its answers say "likely". After changing it, try it in a test browser: under 200, 200, 799, 800, a place of worship above 800, "none of these" and "no building".
- **Not read yet** is listed under `still_to_read` in `facts.json` (supplementary document A, the enhanced tier chapters, the planning tool, the flowcharts, Schedule 2 word for word). Read each before writing a page that leans on it.
- **Telling the regulator** (since 1 Dec 2026). The time limits (three months for those already responsible, then 28 days, 14 days for a qualifying event), what is asked for and "no fee" are on the start date page. They come from the Home Office's guidance on the notification requirement (`notification` in `facts.json`, published 14 July 2026) and the myth buster on ProtectUK (`myth_buster`), not from the regulations, which have not been read: the page says so. The ProtectUK sheets name no publisher that was read, so call them "the official myth buster on ProtectUK", never "the Home Office's". Read both again with the other pages on 5 January 2027.
- **The regulator's planning tool is an OpenDocument file** that the cloud page reader cannot open. Say nothing about what is inside it until it has been read (in the owner's browser, or with a small workflow that downloads it and prints its text).
- **The measure** is 28 February 2027 (see `venue_duty_check` in `hq-state.json`). An address of its own is asked for only if that shows readers.
- When it gets an address of its own: change `HOST`, `SITE_PATH` and `BASE` in the build script and add `MOVE_JS`, a `404.html` and a `robots.txt` (copy `tools/build_host_rules_check.py`), add the address under `sites` in `tools/page-views.config.json`, add a line to `connect-own-addresses.yml` and to the list at the top of `404.html`, and change any sister-site links to it (see "Own website addresses").

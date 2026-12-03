---
description: The Venture Guide ("playbook") on every business
paths:
  - "data.json"
  - "guide.js"
  - "guide.html"
---

## Venture Guide (a "playbook" on every business)

Owner's rule, 30 Nov 2026: **every time a business is launched or updated, write or refresh its plain-English `playbook` in `data.json` in the same run.** The dashboard shows it as a fold-out "Venture Guide" on the business card, with a "Download Printable Guide" button that saves it as a PDF. A business with no `playbook` shows no guide, so never launch one without it.

Each business under `ventures` in `data.json` has a short `id` (the same as its folder name under `sites/`, for example `fair-notice`) and a `playbook` with these fields:

| Field | What goes in it |
| --- | --- |
| `updated` | The date and time the guide was last changed. Change it every time you touch the guide. |
| `site` | The live address of the business. |
| `what_it_does` | Exactly 2 sentences: what the business is, and who uses it. |
| `how_it_makes_money` | The real prices, advert spots or referral deals, and realistic goals. |
| `what_was_built` | The live pages, tools and files, in plain English. |
| `how_it_runs` | What the scheduled runs and automatic steps do to grow it and look after it. |
| `what_you_need_to_do` | Any login, payout or approval step waiting on the owner. If there is none, the first line is "Nothing right now." |

- `what_it_does` is one piece of text. The other four are lists of short lines. A line is either plain text or `{ "text": "...", "link": "https://..." }` when it points at a live page.
- Write for a phone: short lines, simple words, no jargon, nothing a stranger could not follow.
- **Be honest about money.** State what has really been earned so far (confirmed money only). If nothing is set up to earn yet, say so plainly. Goals must be labelled as goals or rough guesses, never written as if they were income, and never made up to look good.
- `what_you_need_to_do` must always match `needs_input`: add the owner's step when you add a request, and put "Nothing right now." back when it is cleared.
- Refresh the guide whenever a page is added or removed, the way it earns changes, a scheduled task or automatic step changes, or something is asked of the owner. Keep the list of pages in `what_was_built` in step with the live site.
- The rule on private details applies here too: no emails, account IDs or payout details.
- The guide lives only in `data.json`. In `hq-state.json` each business just carries a `playbook_note` pointing at it. Keep the `playbook` in place when you change the rest of a business card.
- Do not change the field names without changing `guide.js`, which both the dashboard and `guide.html` use to draw the five sections.
- The Android app cannot print by itself, so inside the app the button opens `guide.html` in the phone's browser, where "Save as PDF" works. It does this with an address starting `http://`, on purpose: the app keeps `https://` pages of this site inside itself and hands anything else to the browser. Do not "fix" that address to `https://`.

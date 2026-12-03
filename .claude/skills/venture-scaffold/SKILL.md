---
name: venture-scaffold
description: Start a new Autonomous Venture Lab website the standard way - folder under sites/, build script, search and sharing basics, 404 and robots, page counter, state files, Venture Guide, and the own-address steps. Use when a run launches a new venture or site, or gives an existing site its own address.
---

# Starting a new venture site

Every lab site is a folder of plain pages under `sites/<id>/`, written by one build script. GitHub Pages publishes it at the shared free address straight away, at no cost.

**Which Cloudflare set-up for its own address:**
- The five sites live on 3 Dec 2026 are Cloudflare Pages projects, published by `wrangler pages deploy` in `connect-own-addresses.yml`. Leave them there.
- **A new venture targets a Cloudflare Worker with static assets** (the owner's standard since 3 Dec 2026): copy `wrangler.example.jsonc` from this folder to `sites/<id>/wrangler.jsonc`, with `assets.directory` set to the folder of built pages, `not_found_handling` set to `404-page`, and preview addresses on. Check it with `npx --yes wrangler@4 deploy --dry-run` before the first publish. The first Worker needs one more permission on the saved Cloudflare key (Workers Scripts: Edit), which is the owner's step: see `SETUP_TODO.md`. Until then the site runs on the shared free address, and nothing is lost.
- A site that needs no address of its own yet needs no Cloudflare set-up at all.

Read `CLAUDE.md` first (freedom rule: choose from measured demand, and write the search figures into the venture's `why_this`). Then work down this list. `<id>` is lower-case words joined by hyphens, the same in every place.

## 1. Facts and the build script

- Facts go in `sites/<id>/facts.json`, each with the official page it was read on and the date. Quotes are word for word.
- Copy `tools/build_host_rules_check.py` to `tools/build_<id_with_underscores>.py` as the pattern (it has every piece below). Set `SITE_ID`, `HOST`, `SITE_PATH`, `BASE`, `CHECKED`, `COUNT_SPACE` and `SUPPORT`.
- A site with no address of its own yet: `BASE` is `https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/<id>/`, no `MOVE_JS`, no `SITE_LD`, and `SUPPORT` is the lab's own support@ address.

## 2. What every page's head carries (the build script writes it)

- `<title>` and a `description` written for the one thing the page answers, and a `canonical` link to the page's own full address.
- `og:title`, `og:description`, `og:url`, `og:site_name`, and `og:image` pointing at `sites/<id>/share.png` (add a line for the site in `tools/share-pictures.cjs`, then `NODE_PATH=$(npm root -g) node tools/share-pictures.cjs`).
- `viewport` for phones, one stylesheet, no font or script from another company.
- `count_js` for the page view counter, and the footer line that says page views are counted.
- The footer on every page: not legal advice, built with the help of AI, the support address.

## 3. Files the build writes beside the pages

- `sitemap.xml` with every page's full address, and `robots.txt` naming it.
- `404.html` built with `not_found=True` (full addresses in every link, kept out of search engines, not counted) once the site has its own address.
- A copy of `google1cb4a31f034c98dd.html` in the site folder. Never change it.

## 4. Register the site (each line is one place)

| Where | What to add |
| --- | --- |
| `hq-state.json` and `data.json`, under `ventures` | the business, with its `id`, `status`, `why_this` and (in `data.json`) a full `playbook` including `playbook.site` |
| `tools/page-views.config.json`, under `sites` | the counter space, and `address` when it has its own |
| `tools/ventures.config.json` | the day it went live, the one figure it is judged on, and its sales page if it sells; then `node tools/ventures.mjs` writes `VENTURES.json` |
| `tools/lab-site.config.json` | a line under `lines` and a colour under `colours`, then `python3 tools/build_lab_site.py` |
| `tools/share-pictures.cjs` | the share picture line |
| `404.html` at the top of the repository | a line so a wrong address under the site still lands somewhere |
| `.claude/rules/<id>.md` | the site's own rules, with `sites/<id>/**` and its build script under `paths` |
| `CLAUDE.md`, the table under "Where the detailed rules are" | the new rule file's name |
| `data.json`, `schedule` | only if a new timed job was added |

**Layout and colours** follow `.claude/rules/design-tokens.md`: the spacing and type scales, break points at 480, 768 and 1024 pixels, 4.5 to 1 contrast and 44 pixel tap sizes.

**Two health checks pick the site up by themselves.** `venture-health.yml` (06:10 and 18:10 UTC) opens every business marked live in `VENTURES.json` and checks the home page, the page list, `robots.txt`, a made-up address and the buy link, and opens a GitHub issue on a fault. The quicker one is the website check in `tools/notify.mjs`: it opens `playbook.site` of every business and writes `health.json`. A site with no `playbook.site` is never checked, so set it. A static site has no health endpoint of its own and needs none.

## 5. Something to sell (only if the venture sells)

Follow `.claude/rules/paid-packs.md`. The paid files are never in this repository: they are built in `/mnt/project-files/` and only locked copies go under `sites/<id>/`. A Stripe account for the business is a new account, so it is the owner's yes and his sign-in. Keys are saved by him as a repository secret (`STRIPE_KEY_<ID>`), listed in `tools/sales-sync.config.json` and in the `env` list of `sync-sales.yml`.

## 6. Its own address (when it has earned one, or sells)

Follow `.claude/rules/own-addresses.md`: check the name is free with the `Check which website addresses are free` workflow, one `needs_input` item for the purchase, then after he has paid: `HOST`/`SITE_PATH`/`BASE`, `MOVE_JS`, `SITE_LD`, `404.html`, `robots.txt`, a line in `connect-own-addresses.yml`, `address` in `tools/page-views.config.json`, the line in the top `404.html`, and a support@ rule (`.claude/rules/customer-service.md`).

## 7. Before it goes live

```bash
python3 tools/build_<id_with_underscores>.py
bash .claude/skills/venture-scaffold/registered.sh <id>   # every place in step 4
node tools/ventures.mjs && node tools/ventures.mjs --check # the list of businesses
bash .claude/skills/venture-audit/audit.sh <id>           # links, keys, phone width
```

**Done means:** all three commands above exit 0, `bash .claude/hooks/verify.sh < /dev/null` exits 0, and after the push `node tools/venture-health.mjs` shows the new business as ok.

Proofread two built pages as plain text. Then push, start the `Tell search engines` workflow if it did not start by itself, add the changelog entry and the log line ("<Business name>: ..."), and run `node tools/money.mjs`.

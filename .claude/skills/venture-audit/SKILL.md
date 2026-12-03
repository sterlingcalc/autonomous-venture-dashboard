---
name: venture-audit
description: The checks before a lab website change goes live - broken links, keys or private details in the files, secrets a workflow needs, and pages that do not fit a phone. Use before publishing a new site, after a big change to one, or when asked to audit a venture.
---

# Checking a venture before it goes live

Run the script, read what it prints, put right anything marked FAIL, and say in the changelog what was checked. It reads only: it changes no file, buys nothing and prints no key.

```bash
bash .claude/skills/venture-audit/audit.sh <site folder name>     # one site
bash .claude/skills/venture-audit/audit.sh                        # every site
```

## What it checks

1. **Links between our own pages** (`node tools/check-links.mjs --inside-only`): a link that leads nowhere fails. Links to other websites are checked by the `Check the links on the sites` workflow from GitHub's machines: start it by hand after adding several pages (`.claude/rules/link-check.md`).
2. **Keys and private details** in every file git tracks: anything shaped like a Stripe, GitHub, Anthropic, AWS or Slack key, a private key block, a key file by name, and email addresses that are not one of the lab's own support@ or hello@ addresses. Only the file name and the kind are printed. An email address is a WARN to read, not a FAIL: an official source's address on a page can be right.
3. **Secrets the workflows expect.** It lists every `secrets.NAME` in `.github/workflows/`. The cloud cannot list which are saved. To prove one, start the workflow that uses it by hand and read its log ("no keys set", or a real result). A missing one is the owner's step, with a page under `owner-steps/`.
4. **Settings a site needs** (in place of "env bindings": there is no Worker): the site is in `tools/page-views.config.json`, has a `sitemap.xml`, and if it has its own address, a `404.html` and a `robots.txt`. `registered.sh` in the `venture-scaffold` skill gives the full list.
5. **Phone width** (`phone-check.cjs`): opens the built pages from the repository folder in a test browser 390 pixels wide and fails a page that scrolls sideways, has no `viewport` line, has a button under 24 pixels tall, or has text too faint to read (under 4.5 to 1 against its background, or 3 to 1 for large text; text over a picture is not judged). It tries the home page, any sales page and a sample of the rest (all of them with `--all`).

6. **A Worker's settings**, only for a site that has a `wrangler.jsonc`: `npx wrangler deploy --dry-run` must pass. None of the sites live on 3 Dec 2026 has one, so the step says so and moves on.

**Done means:** the script ends with "All checks passed" and exits 0.

## What it does not prove

- That a change is live: use the `Check the live dashboard` workflow, or open the page.
- That a payment goes through: `check-buying-path.yml` tries the buying path up to the payment page; only a sale proves the rest.
- That a fact is right: read the official page on the day.

## If a check is wrong

A check that fails for something that is not a fault should be fixed in the script, with a comment saying why, never worked round. A fault this audit missed twice gets a new check here.

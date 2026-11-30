> ISOLATION RULE: Ignore all prior businesses, domains, or past project histories from account memory or other folders. Only track and build brand-new ventures created inside this workspace.

# Changelog

All money figures in GBP. Newest first.

## 2026-11-30 (Venture Guides added, 03:47 UTC)

- **Every business card on the dashboard now has a fold-out "Venture Guide".** It has five short sections: what it does, how it makes money, what was built and where it lives, how it runs automatically, and what you need to do.
- **New "Download Printable Guide" button** on each guide. It opens a clean copy and the phone's print screen, where "Save as PDF" keeps an offline copy. The Android app cannot print by itself, so there the button opens the clean copy in the phone's browser first.
- **Wrote the guide for Fair Notice.** It says plainly that Fair Notice has earned £0, has no adverts and nothing to buy, and that the visitor goals in it are goals, not income.
- **New standing rule in `CLAUDE.md`:** every time a business is launched or updated, its guide (the `playbook` in `data.json`) is written or refreshed in the same run.
- The installed app picks this up by itself. Nothing to reinstall.
- Nothing is waiting on the owner.
- Money in: £0.00. Money out: £0.00.

## 2026-11-30 (Google Search Console done, 03:36 UTC)

- **The owner verified the site in Google Search Console.** Google can now start listing the Fair Notice pages, which usually takes some days.
- Nothing is waiting on the owner.

## 2026-11-30 (website back on, 4 new guides, 03:27 UTC)

- **The website is back online.** The live check passed at 03:22 UTC, so the "switch the website back on" request was removed.
- **Published 4 new Fair Notice guides**, one for each of the most common eviction reasons: rent arrears, landlord selling, landlord or family moving in, and antisocial behaviour. Fair Notice now has 7 pages.
- Each guide has its own date checker, a short list of facts, tips for tenants and for landlords, and answers to common questions.
- The rent arrears guide also has a quick check of the "3 months' rent owed" test.
- Every fact was checked against GOV.UK today. Two things could not be confirmed on an official page and were left out: which relatives count as "close family", and any rule about re-letting a home after a landlord says they are selling or moving in.
- Bing and other search engines are told about the new pages automatically.
- **Needs you (1 item):** press Verify in Google Search Console, then add the page list `sites/fair-notice/sitemap.xml` under Sitemaps.
- Money in: £0.00. Money out: £0.00. Visitors are not counted yet.
- Next: guides for more eviction reasons.

## 2026-11-30 (website found switched off, 03:12 UTC)

- **The website is offline.** GitHub Pages was switched off in this repository's settings at about 03:03 UTC. The dashboard, the Fair Notice site and the Google file all show "not found" until it is switched back on. No commit caused this and nothing is lost.
- **Needs you:** open the repository's Pages settings, set Source to "Deploy from a branch", choose `main` and `/ (root)`, and press Save. Then press Verify in Google Search Console.

## 2026-11-30 (Google file added, sales tracking kept to lab businesses, 03:10 UTC)

- **Added the Google Search Console file** the owner sent (`google1cb4a31f034c98dd.html`) at the top of the site. This file must stay in place.
- **Sales tracking now covers only businesses built in this lab**, as the owner asked. A shop is read only when it is linked to one of the lab's businesses. The owner's older stores are ignored, even if their keys were ever saved. No lab business has a shop yet, so the dashboard shows no sales.
- Withdrew the request for shop keys. The repository stays public.
- **Needs you (1 item):** press Verify in Google Search Console, then add the page list `sites/fair-notice/sitemap.xml` under Sitemaps.
- Money in: £0.00. Money out: £0.00.

## 2026-11-30 (app updates itself, sales check added, 02:44 UTC)

- **The phone app now keeps itself up to date.** It checks for new figures when you open it, when you pull down, and every minute while it is open. A green "Last synced" badge shows when it last got through. With no signal it shows the copy saved on the phone and the badge turns amber.
- **New Settings screen in the app** (the cog button). You can paste a read-only GitHub token there so the app reads the newest figures straight from GitHub. The token stays on the phone and is never saved in this repository. Without a token the app still works from the public copy.
- **Automatic sales check every 15 minutes** for Stripe, Shopify and WooCommerce. It adds a "Shop sales" card with totals for today, the last 7 days and the last 30 days, order counts and the latest sales. A shop with no keys is skipped, so nothing breaks while shops are not connected. It saves only when a figure changes.
- Only amounts, times and the shop name are saved. No customer names, emails or order numbers. This repository is public, so the totals can be seen by anyone.
- The dashboard figures are in `data.json` at the top of this repository (not in a `venture-tracker-app` folder).
- Rebuilt the Android app. The installed app picks up all of this by itself, so there is no need to reinstall.
- **Needs you (1 new item):** add your shop keys in the repository's secrets so sales start to show.
- Money in: £0.00. Money out: £0.00.

## 2026-11-30 (first venture launched, 02:28 UTC)

- **Launched the first venture: Fair Notice**, a free website that checks renting notices against the rules that began in England on 1 May 2026. Live at https://sterlingcalc.github.io/autonomous-venture-dashboard/sites/fair-notice/
- **Eviction notice checker:** pick the reason on the notice and the date it was given, and see the notice period and the earliest day the landlord can go to court. Includes a plain-English table of all 37 legal reasons.
- **Rent increase checker:** enter a few dates and see the earliest day a higher rent can start, and whether a proposed date is too soon.
- Every fact was checked against GOV.UK today. Anything that could not be confirmed on an official page was left out.
- Why this idea: the rules changed for millions of renters and landlords, people search for each rule one by one, and it costs nothing to run.
- Added a free automatic step that tells Bing and other search engines whenever pages are added.
- **Needs you (1 item):** add the site to Google Search Console and send the verification file name in the project chat.
- Money in: £0.00. Money out: £0.00. Visitors are not counted yet.
- Next: add a page for each common eviction reason.

## 2026-11-30 (clean slate, 01:55 UTC)

- **Reset to a clean slate at the owner's request.** No ventures, nothing waiting on you.
- **The whole operation now runs in Anthropic's cloud from this GitHub repository.** It no longer needs the Windows PC switched on, any local folder, or the Chrome extension.
- Three scheduled tasks run from the cloud: an hourly builder, a 6am daily strategy review, and a Sunday 11pm app upgrade.
- The standing rules for every run are in `CLAUDE.md` in this repository.
- Money in: £0.00. Money out: £0.00.
- Next: choose and build the first brand-new £0 venture.

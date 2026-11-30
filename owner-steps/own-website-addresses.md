# Giving Fair Notice and Job Rights Check their own website addresses

Written 30 November 2026. This is the first use of the £500 lab capital.

## Where things stand (30 November 2026, 21:45 UTC, 9:45 pm UK time)

- **Part 1 is done, and both prices are written down.** `fairnoticecheck.co.uk` and `jobrightscheck.co.uk` are each in the money ledger at £4.20, so £8.40 of the lab capital has been spent. If your card or bank statement shows a different amount for either one, say so in the project chat.
- **Part 2 is not finished.** You said you linked GitHub and then the app kept crashing. The lab tried both addresses from outside at 21:41 UTC. Both names are looked after by Cloudflare, which is right. But neither one points at a site yet, so neither opens.
- **What that tells us:** the last step of Part 2, "Custom domains" (step 7), has not been done for either site. The two Pages projects (steps 1 to 5) may not have been made either, if the crash came straight after linking GitHub.
- **The lab cannot do Part 2 for you.** It needs your Cloudflare sign-in, and the lab never signs in to your accounts.
- **What should help:** do Part 2 in a web browser on a PC or laptop (Chrome or Edge), not in a phone app. This link opens the right screen: <https://dash.cloudflare.com/?to=/:account/workers-and-pages>. If that screen already lists `fair-notice` or `job-rights-check`, open it and go straight to step 7 (and do step 6 if you have not). If it lists nothing, start at step 1. As GitHub is already linked, step 2 may be skipped by Cloudflare.
- If it still crashes or a screen does not match, say in the project chat which step number you were on and what the screen said.

**What you are buying:** two website addresses, for one year each.

| Site | Address to buy | Price |
| --- | --- | --- |
| Fair Notice | `fairnoticecheck.co.uk` | about £4 to £5 |
| Job Rights Check | `jobrightscheck.co.uk` | about £4 to £5 |

Both were free to buy when checked at 09:32 UTC on 30 November 2026. `fairnotice.co.uk` is already owned by someone else, which is why the Fair Notice address has "check" on the end.

**Price:** Cloudflare charges in US dollars. A price-tracking site showed $5.30 a year for a `.co.uk` address on 30 November 2026, and the same to renew. VAT may be added. Cloudflare shows the exact price before you pay. **If one address shows more than £8, do not buy it.** Say so in the project chat instead.

**Why:** both sites sit on a free shared address at the moment. Google's advert scheme does not accept a site like that, so neither could ever apply for adverts where it is. An address of their own fixes that, and is easier to share and to trust. The sites are a day old, so moving now loses nothing.

**Why Cloudflare:** the same free account can also show the sites at the new addresses, so there is one sign-in and nothing else to pay for.

## Part 1: buy the two addresses (about 5 minutes, needs your card)

1. Open <https://dash.cloudflare.com/?to=/:account/registrar/register>. Sign in, or make a free account with your email and confirm the email they send.
2. In the search box type `fairnoticecheck.co.uk` and press **Search**.
3. Press **Purchase** next to it.
4. Under **Payment option** choose 1 year. Leave auto-renew on, so the address is not lost next year. £40 of the lab capital is kept for this year and the renewal.
5. Fill in your contact details and your card. The lab never sees or stores these.
6. Press **Complete purchase**.
7. Do steps 2 to 6 again for `jobrightscheck.co.uk`.
8. In the app, press **Mark as done** on each address under "Needs your input" and type what you paid in pounds, for example "£4.20". (Or say it in the project chat, for example: "bought both addresses, £4.90 and £4.90".) Only then is it written into the money ledger.

## Part 2: show each site at its new address (about 10 minutes, free)

Do this after Part 1. It costs nothing. The sites stay in the same GitHub repository and are still built by the lab. Cloudflare just shows each site's folder at its new address, and updates by itself whenever the lab changes a page.

For **Fair Notice**:

1. Open <https://dash.cloudflare.com/?to=/:account/workers-and-pages> (this is Cloudflare's **Workers & Pages** screen). Press **Create application**, choose **Pages**, then **Connect to Git**, then **GitHub**.
2. Sign in to GitHub when asked. Choose **Only select repositories**, pick `autonomous-venture-dashboard`, and press **Install & Authorize**.
3. Pick that repository and press **Begin setup**.
4. Fill in:
   - Project name: `fair-notice`
   - Production branch: `main`
   - Framework preset: `None`
   - Build command: leave empty (if it will not let you, type `exit 0`)
   - Build output directory: `sites/fair-notice`
   - Root directory: leave as it is
5. Press **Save and Deploy** and wait for it to finish.
6. In the project open **Settings**, then **Build**, then **Build watch paths**. Under **Include paths** put `sites/fair-notice/*` and save. This makes Cloudflare rebuild only when Fair Notice changes. Without it the free allowance of 500 builds a month would run out.
7. In the project open **Custom domains**, press **Set up a domain**, type `fairnoticecheck.co.uk`, press **Continue** and confirm. Cloudflare sets the address up by itself because you bought it there.

For **Job Rights Check**, do the same seven steps with:

- Project name: `job-rights-check`
- Build output directory: `sites/job-rights-check`
- Include paths: `sites/job-rights-check/*`
- Custom domain: `jobrightscheck.co.uk`

Then press **Mark as done** on that item in the app, or say "connected" in the project chat.

If a screen does not match these steps, stop and say in the project chat what you see. Cloudflare changes its screens from time to time. The button and box names were read on Cloudflare's own help pages on 30 November 2026, and read again at about 21:25 UTC that day: they still matched. Those pages do not show an example of a site kept in a folder like ours, so the "Build output directory" line is the lab's best reading, and none of this could be tried from the cloud. If the first build fails, say so and the lab will give you the one line to change.

## What the lab does next, with nothing more from you

- Checks that both new addresses open.
- Changes each site so search engines treat the new address as the main one, and so the old address sends people on to the new one.
- Keeps counting page views at the new addresses.
- Tells Bing and other search engines about the new addresses.
- Asks you for one last small step: adding the two new addresses in Google Search Console. Your Google file is already in place in both site folders, so it should be one press of **Verify** for each.

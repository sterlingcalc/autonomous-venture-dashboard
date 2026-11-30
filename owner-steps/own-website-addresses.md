# Giving Fair Notice and Job Rights Check their own website addresses

Written 30 November 2026. This is the first use of the £500 lab capital.

## Where things stand (30 November 2026, 22:36 UTC, 10:36 pm UK time)

- **It is all done. Both sites show at their own addresses:** <https://fairnoticecheck.co.uk/> and <https://jobrightscheck.co.uk/>.
- **You asked the lab to just do the Cloudflare step for you, and it did.** It was done once, in your own Chrome, where you were already signed in to Cloudflare and GitHub. The lab made the key (called `venture-lab`), pasted it straight into the hidden GitHub box and ran the automatic step. The key was not written anywhere else.
- **The old addresses still work.** They send people on to the same page at the new address.
- **About the key.** It lets the lab change two things in your Cloudflare account: Pages projects and the records of your website addresses. It cannot buy anything and cannot see your card. You can delete it at any time at <https://dash.cloudflare.com/profile/api-tokens> and the sites stay up. The lab would then need a new one to update the sites at their new addresses.
- **One small thing is left for you:** adding the two new addresses in Google Search Console. It is on your list in the app, and the steps are at the bottom of this page.
- **Prices.** `fairnoticecheck.co.uk` and `jobrightscheck.co.uk` are each in the money ledger at £4.20, so £8.40 of the lab capital has been spent. If your card or bank statement shows a different amount for either one, say so in the project chat.
- The rest of this page is kept as a record of the steps. You do not need to do "The quick way", Part 1 or Part 2.

## The quick way: one key, then the lab does the rest (about 3 minutes, free)

You make a key in Cloudflare and save it in GitHub. The lab then makes the two projects, uploads both sites, and points both addresses at them, with nothing more from you. After that it keeps both sites up to date by itself each time a page changes.

**About the key.** It lets the lab change two things in your Cloudflare account: Pages projects and the records of your website addresses. It cannot buy anything and cannot see your card. GitHub hides it once saved: nobody can read it back, not even the lab. You can delete it in Cloudflare at any time, and the sites stay up.

**Never type the key into the Venture Tracker app or the project chat.** Paste it only into the GitHub box in step 8.

Best done in a web browser (Chrome, Edge or Safari), not inside a phone app.

**In Cloudflare**

1. Open <https://dash.cloudflare.com/?to=/:account/api-tokens> and sign in.
2. Press **Create Token**.
3. Next to **Custom Token**, press **Get started**.
4. In **Token name** type `venture-lab`.
5. Under **Permissions**, fill in two rows (press **Add more** for the second row):
   - `Account`, then `Cloudflare Pages`, then `Edit`
   - `Zone`, then `DNS`, then `Edit`
6. If it asks which zones or which account, choose all zones in your account. Leave everything else as it is.
7. Press **Continue to summary**, then **Create Token**. Cloudflare shows the key once. Press **Copy**.

**In GitHub**

8. Open <https://github.com/sterlingcalc/autonomous-venture-dashboard/settings/secrets/actions/new> and sign in. In **Name** type `CLOUDFLARE_API_TOKEN` exactly. In **Secret** paste the key. Press **Add secret**.
9. In the app press **Mark as done** on "Save a Cloudflare key", or say "key saved" in the project chat.

**What happens next.** At its next run the lab starts the automatic step and reads what Cloudflare says back. Cloudflare can take a few minutes to switch a new address on. The lab then checks both addresses open and carries on with "What the lab does next" at the bottom of this page.

**To be straight about it:** the button names in steps 2 to 4 and 7, and the first row in step 5, were read on Cloudflare's own help page on 30 November 2026. The second row and step 6 are the lab's best reading, so that screen may look a little different. The automatic step has been tried against a pretend Cloudflare, not the real one, so the first real run may need a fix by the lab. If a screen does not match, say in the project chat what you see.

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

## Part 2, by hand: only if you would rather not use the quick way (about 10 minutes, free)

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

## What the lab did next (30 November 2026)

- Checked that both new addresses open.
- Changed each site so search engines treat the new address as the main one, and so the old address sends people on to the new one.
- Kept counting page views, now at the new addresses.
- Told Bing and other search engines about the new addresses.

## The one step left for you: Google Search Console (about 2 minutes, free)

Do this once for each address: `https://fairnoticecheck.co.uk/` and `https://jobrightscheck.co.uk/`.

1. Open <https://search.google.com/search-console> and sign in.
2. Open the list of sites at the top left and press **Add property**.
3. Choose **URL prefix**, paste the address and press **Continue**.
4. Choose the **HTML file** way and press **Verify**. Your Google file is already on both sites, so there is nothing to download or upload.
5. Open **Sitemaps** in the menu, type `sitemap.xml` and press **Submit**.
6. In the app press **Mark as done** on "Add the two new website addresses in Google Search Console", or say so in the project chat.

If a screen does not match, say in the project chat what you see.

# A read-only Cloudflare key for traffic figures

**What it is for:** the lab reads how many pages and requests each site had in the last 7 days, and shows it on each business card in the app. The key can only read figures. It cannot change a setting, a record or a site.

**Time:** about 3 minutes. **Cost:** nothing.

## Steps

1. Sign in to Cloudflare and open https://dash.cloudflare.com/profile/api-tokens
2. Press **Create Token**, then **Get started** beside "Custom token".
3. Token name: `venture-lab-analytics-read`
4. Under **Permissions**, add these three lines:

   | First box | Second box | Third box |
   | --- | --- | --- |
   | Account | Account Analytics | Read |
   | Zone | Analytics | Read |
   | Zone | Zone | Read |

5. Under **Account Resources**: Include, your own account.
6. Under **Zone Resources**: Include, **Specific zone**, and add each of these (press "Add more" between them). Add no other site:
   - fairnoticecheck.co.uk
   - jobrightscheck.co.uk
   - hostrulescheck.co.uk
   - lifeukcoach.co.uk
   - autonomousventurelab.co.uk
7. Leave "Client IP Address Filtering" empty. An end date is your choice: with one, the key has to be made again when it runs out.
8. **Continue to summary**. Check that every line says **Read** and none says Edit. Then **Create Token** and press **Copy**.
9. In a terminal on the PC:

   ```
   gh secret set CF_ANALYTICS_TOKEN --repo sterlingcalc/autonomous-venture-dashboard
   ```

   Paste the key when it asks, and press Enter. Or on GitHub: the repository's Settings, Secrets and variables, Actions, New repository secret, with the name `CF_ANALYTICS_TOKEN`.

Never paste the key into a chat, an issue or a file.

## To check it worked

Under the repository's Actions tab, open **Venture health check and traffic**, press **Run workflow**, and read the step "Read 7 days of traffic from Cloudflare". It should list page views and requests for each domain. If it says the key cannot see a domain, that domain is missing from step 6.

## Good to know

- Cloudflare's figures count search engine robots as well as people, so they are higher than our own page counters.
- A site still on the shared free address (Venue Duty Check) has no Cloudflare figures.
- The permission names were read on Cloudflare's own help page on 3 December 2026 ("Configure an Analytics API token"). Cloudflare names Account Analytics: Read there; the two Zone lines let the script find each site by name and read its figures, so no site number is ever written into this public repository.

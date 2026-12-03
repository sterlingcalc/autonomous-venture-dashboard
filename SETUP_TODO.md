# Setup still to do (the owner's own steps)

These need the owner's own sign-in, so only he can do them. When one is done, take it off this list. When the list is empty, delete this file and the reminder at the top of `CLAUDE.md`.

## 1. Save the Claude subscription token, so "@claude" in a GitHub issue works

Added 3 Dec 2026. Until this is done, `.github/workflows/claude.yml` fails and changes nothing.

In a terminal on the PC, run these two commands in order:

```
claude setup-token
```

It opens a browser to sign in to Claude and then shows a long token. Copy it.

```
gh secret set CLAUDE_CODE_OAUTH_TOKEN --repo sterlingcalc/autonomous-venture-dashboard
```

Paste the token when it asks, and press Enter. Never paste the token into a chat, an issue or a file.

**To check it worked:** open a new issue on GitHub, pick "AVL task", fill it in and submit. A run should start under the Actions tab within a minute.

## 2. Make a read-only Cloudflare key for traffic figures

Added 3 Dec 2026. Until this is done, the "Last 7 days" row in the app shows only our own page counters. The full steps are in `owner-steps/cloudflare-analytics-token.md`. In short:

1. In Cloudflare: My Profile, API Tokens, Create Token, Custom token. Name it `venture-lab-analytics-read`.
2. Permissions, three lines: **Account, Account Analytics, Read**; **Zone, Analytics, Read**; **Zone, Zone, Read**.
3. Zone Resources: Include, Specific zone, and add only the lab's five domains. No other site.
4. Create the token, copy it, then in a terminal on the PC:

```
gh secret set CF_ANALYTICS_TOKEN --repo sterlingcalc/autonomous-venture-dashboard
```

Paste the token when it asks, and press Enter.

**To check it worked:** start the `Venture health check and traffic` workflow by hand under the Actions tab. Its log should show page views and requests for each domain.

## 3. Switch Arthur on (the voice assistant, the "Action needed" card and push alerts)

Added 3 Dec 2026. Until this is done the app shows what is waiting but cannot reply, call or send alerts. The full steps, with what to press on each page, are in `owner-steps/arthur-setup.md`. In short:

**a. The Cloudflare key.** Edit the lab's token at https://dash.cloudflare.com/profile/api-tokens and add **Account, Workers Scripts, Edit** and **Account, Workers KV Storage, Edit**.

**b. The Gemini key, in three steps.**

1. Open https://aistudio.google.com/apikey and sign in with the lab's Google account.
2. Press **Create API key** and copy it. Leave billing off, so the call cannot cost anything.
3. In a terminal on the PC, run this, paste the key when it asks, and press Enter:

```
gh secret set GEMINI_API_KEY --repo sterlingcalc/autonomous-venture-dashboard
```

**c. A GitHub key for issues only.** Make a fine-grained token at https://github.com/settings/personal-access-tokens/new for this repository only, with **Issues, Read and write** and nothing else. Then:

```
gh secret set ARTHUR_GITHUB_TOKEN --repo sterlingcalc/autonomous-venture-dashboard
```

**d. Your pairing phrase.** Make up at least 16 characters (five unrelated words is fine). Then:

```
gh secret set ARTHUR_APP_KEY --repo sterlingcalc/autonomous-venture-dashboard
```

**e. Publish.** On GitHub: Actions, **Publish Arthur**, **Run workflow**.

**To check it worked:** open the app, press **Pair this device** on the "Action needed" card and type the phrase, press **Turn on alerts on this device** (a test alert should arrive), then press **Talk to Arthur**. He should speak first.

## 4. Only when a new venture is built as a Cloudflare Worker (not needed yet)

Step 3a above already adds the permission this needs (**Account, Workers Scripts, Edit**). If step 3 is done, there is nothing to do here.

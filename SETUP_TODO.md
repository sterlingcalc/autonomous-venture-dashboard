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

## 3. Only when a new venture is built as a Cloudflare Worker (not needed yet)

The key saved as `CLOUDFLARE_API_TOKEN` can publish Pages sites only. The first Worker-based venture needs one more permission on it: **Account, Workers Scripts, Edit**. A run will say so when the time comes.

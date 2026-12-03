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

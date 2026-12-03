# Switching Arthur on (about 10 minutes, once)

Arthur is the voice assistant and inbox in the Venture Lab app. He needs three keys and one phrase. Each is saved as a GitHub repository secret with one command in a terminal on the PC. A workflow then hands them to Cloudflare, so you never paste anything into Cloudflare, a chat, an issue or a file.

Every command ends by asking you to paste the value. Paste, press Enter, done.

## 1. Let the Cloudflare key publish Arthur's server

The key already saved as `CLOUDFLARE_API_TOKEN` can publish Pages sites only. It needs two more permissions.

1. Open https://dash.cloudflare.com/profile/api-tokens and press the three dots beside the lab's token, then **Edit**.
2. Add two lines under Permissions: **Account, Workers Scripts, Edit** and **Account, Workers KV Storage, Edit**.
3. Press **Continue to summary**, then **Update token**. The token itself does not change, so nothing needs saving again.

## 2. The Gemini key, for the voice call (3 steps)

1. Open https://aistudio.google.com/apikey and sign in with the lab's Google account.
2. Press **Create API key**, pick or make a project, and copy the key. Leave billing off: the free tier is enough, and with billing off the call cannot cost anything.
3. In a terminal on the PC:

```
gh secret set GEMINI_API_KEY --repo sterlingcalc/autonomous-venture-dashboard
```

## 3. A GitHub key that can only answer issues in this one repository

1. Open https://github.com/settings/personal-access-tokens/new
2. Name it `arthur-issues`. Expiry: one year. Repository access: **Only select repositories**, and pick `autonomous-venture-dashboard` only.
3. Permissions, Repository permissions: **Issues, Read and write**. Nothing else.
4. Press **Generate token**, copy it, then:

```
gh secret set ARTHUR_GITHUB_TOKEN --repo sterlingcalc/autonomous-venture-dashboard
```

## 4. Your pairing phrase

Make up a phrase of at least 16 characters, for example five unrelated words. It is what stops a stranger approving things in your name, so do not reuse a password and do not make it guessable.

```
gh secret set ARTHUR_APP_KEY --repo sterlingcalc/autonomous-venture-dashboard
```

## 5. Publish, pair and switch alerts on

1. On GitHub, open the **Actions** tab, pick **Publish Arthur**, press **Run workflow**. Its summary should say "Arthur is published" and list all three keys.
2. On your Android phone, open https://sterlingcalc.github.io/autonomous-venture-dashboard/ in Chrome. If the app is not on your home screen yet, press **Install this app**. Open it from the home screen.
3. Enter your PIN. On the **Action needed** card press **Pair this device** and type the phrase from step 4.
4. Press **Turn on alerts on this device** and allow notifications. A test alert from Arthur should arrive within a few seconds.
5. Press **Talk to Arthur** and allow the microphone. He should speak first.

Repeat steps 3 to 5 of this part on the PC if you want Arthur there too.

## If something does not work

- **"Publishing failed" or "The store could not be made":** step 1 was missed.
- **No test alert:** check that notifications are allowed for the app in Android settings, then switch alerts off and on again in the card.
- **Arthur does not speak, or the call cannot connect:** tell Claude what the call screen said. The voice line has not been tried with a real key yet.
- **A phone is lost:** save a new phrase (step 4) and run **Publish Arthur** again. Every device then has to pair again.

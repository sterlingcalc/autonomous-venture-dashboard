---
description: How paid sales are read from Stripe into the dashboard
paths:
  - "tools/sync-sales*"
  - "tools/sales-sync.config.json"
  - ".github/workflows/sync-sales.yml"
---

## Sales figures on the dashboard

- (For what the sites sell and how a sale is delivered, see "Paid packs".)
- `.github/workflows/sync-sales.yml` runs `tools/sync-sales.mjs` every 15 minutes. It reads paid sales from Stripe, Shopify and WooCommerce with keys kept in the repository's secrets, and writes the `sales` block of `data.json`. A shop with no keys is skipped.
- **The lab has one Stripe account for each business,** so `stripe_accounts` in `tools/sales-sync.config.json` lists each one: the name of the repository secret that holds its read-only key (`STRIPE_KEY_FAIR_NOTICE`, `STRIPE_KEY_JOB_RIGHTS_CHECK`) and the business it belongs to. Each is read with its own key and shown under its own business. A new business with its own Stripe account needs a new line there and the same secret name added to the `env` list in `sync-sales.yml`. A key must be a restricted key that can only read charges. The owner's steps are in `owner-steps/stripe-read-only-keys.md`. He saves the keys himself: the lab never handles a key. To see whether the keys are saved, start the `Sync sales` workflow by hand and read its log ("no keys set" or a count of paid orders): the cloud cannot list the secrets.
- **Only sales of businesses built in this lab are tracked. The owner's older stores are ignored** (owner's rule, 30 Nov 2026). A shop is read only when `tools/sales-sync.config.json` links it to a business listed under `ventures` in `data.json`. Never link a shop or payment account that also takes money for a business outside this lab, and never ask the owner for keys to an older store. When a lab business gets its own shop, link it there and ask the owner for that shop's read-only keys.
- The `sales` block belongs to that script. Never edit or remove it, and keep it in place when you change the rest of `data.json`. The script never touches any other line.
- Sales in that block are not profit. `total_profit_gbp` and a venture's `revenue_gbp` only change when confirmed money is written into `ledger.json` (see the next section).
- Never put keys or shop addresses in `tools/sales-sync.config.json`.
- When `index.html`, `app.js`, `guide.js`, `mailbox.js`, `profiles.js` or `guide.html` change, raise `ui_version` in `data.json` and every number after `?v=` in `index.html` and `guide.html`, so phones pick up the new screen.

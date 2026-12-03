# Arthur's server

A small Cloudflare Worker. It holds the three keys so the public app never does, and it sends the push alerts.
The rules for changing it are in `.claude/rules/arthur.md`. The owner's setup steps are in `owner-steps/arthur-setup.md`.

- `wrangler.json` has no comments on purpose: the publishing workflow edits it with `jq` to add the store.
  - `ARTHUR_MODEL` is the voice model, one line to change. The owner named `gemini-3.1-flash-live-preview`, which Google's price page listed as free of charge on the free tier on 3 Dec 2026. Google's model page calls it a legacy preview and recommends `gemini-3.8-live`, but no price for that one was on the price page that day, so it is not the default.
  - `ARTHUR_VOICE` is one of Google's ready-made voices. The British manner comes from the briefing in `src/index.js`: the API does not take a language setting for these models.
  - `ALLOWED_ORIGINS` are the only pages a browser may call this server from.
  - The timer looks for new matters every two minutes.
- The store (`STORE`, Workers KV, named `arthur-store`) is made by the workflow on the first publish. It holds push subscriptions, the server's own push identity, which matters were announced, and one-use Approve passes.
- Never put a key in any file here. The keys are GitHub repository secrets that the workflow hands to Cloudflare: `GEMINI_API_KEY`, `ARTHUR_GITHUB_TOKEN`, `ARTHUR_APP_KEY`.

Check without publishing: `node --test workers/arthur/src/index.test.mjs` and `cd workers/arthur && npx --yes wrangler@4 deploy --dry-run`.

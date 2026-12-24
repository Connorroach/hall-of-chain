# Hosting on Cloudflare Pages (not live, prepared 2026-12-24)
Vercel's free plan is for non-commercial sites, so this keeps a Cloudflare Pages build ready. Vercel ignores this folder.

Pages project settings: production branch `main`, no framework, build command `bash scripts/cloudflare/build.sh`, output folder `dist`.

- `build.sh` publishes tracked files except those in `.vercelignore`.
- `_headers` repeats the headers in `vercel.json` (change both) and keeps the `pages.dev` copy out of Google.
- Pages serves `/states` from `states.html` and redirects the `.html` address by itself.

When the domain moves: replace the Vercel Analytics script with Cloudflare Web Analytics, update `privacy.html`, and keep the
Vercel project only for the `hall-of-chain.vercel.app` redirect.

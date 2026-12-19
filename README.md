# Hall of Chain

Daily sports chain trivia for football, basketball, baseball and hockey. Name a player, Hall of Chain names something about them, name someone else who fits, and keep going until Hall of Chain runs out of things to ask.

## What's here
- `index.html`: the whole game (HTML, CSS and JavaScript in one file)
- `data/*.json`: player and category data for each sport
- `account.js`, `config.js`: player accounts (sign up, sign in, saved scores, "My scores" page, percentile ranking) using Supabase
- `supabase.sql`: database tables and security rules for accounts
- `feedback.sql`, `admin.html`: player reports and your replies. Answer reports at `/admin` (signed in as an admin); a reply pops up for the player the next time they open the site on that browser, and on their profile if they were signed in.
- `track.js`, `plays.sql`: play counts. Every game started and finished (Hall of Chain and State Lines, signed in or not) is logged with an anonymous per-browser id. See them in Supabase > Table Editor > `daily_players` and `daily_games`.

It's a static site: any static host (Vercel, Netlify, GitHub Pages) can serve it as is. No build step.

## Turning on accounts
1. Create a free project at supabase.com.
2. In the project, open SQL Editor, paste all of `supabase.sql`, and click Run.
3. Authentication > URL Configuration: set Site URL to the website's address (for example https://daily-ball-knowledge.vercel.app).
4. Project Settings > API: copy the Project URL and the publishable (anon) key into `config.js`. Never put the secret / service_role key in this repo.

Until `config.js` is filled in, the Sign in button stays hidden and scores are kept on each device only.

## Still to do on the real website
- Online multiplayer rooms need a realtime backend (Supabase Realtime works).
- The $5 unlimited unlock needs a Stripe Payment Link (`PAY_URL` in `index.html`) and a way to remember who paid.

## Rebuilding the data
`scripts/` holds the Python scripts that build `data/*.json` from public sources (nflverse, sportsdataverse, Basketball-Reference datasets, the Lahman database, cfbfastR college rosters, and the Heisman.com finalist list in `finalists.txt`). They expect the raw downloads under `/root/data/`; paths are at the top of each script.

## $5 unlimited unlock (Stripe)
1. Create a Stripe Payment Link for a $5 one-off product. After payment, redirect to `https://hall-of-chain.vercel.app/?unlocked=1`. Put the link in `payUrl` in `config.js`.
2. Run the latest `supabase.sql` (adds the `paid` column; players can't set it themselves).
3. In Supabase, Edge Functions > Deploy a new function > via Editor, name it `stripe-webhook`, paste `supabase/functions/stripe-webhook/index.ts`, and turn off "Verify JWT".
4. In Stripe, Developers > Webhooks > Add endpoint: `https://<project>.supabase.co/functions/v1/stripe-webhook`, event `checkout.session.completed`. Copy its signing secret (`whsec_...`) into Supabase Edge Functions > Secrets as `STRIPE_WEBHOOK_SECRET`.
Players must be signed in to buy; the site passes their account id to Stripe as `client_reference_id`.

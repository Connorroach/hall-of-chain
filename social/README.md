# Daily social posts

Every morning a GitHub Action (`.github/workflows/daily-socials.yml`, 9:07 AM Eastern) does this:

1. `build.mjs` opens each sport's page on www.hallofchaingame.com, reads today's daily number,
   opener and Veteran fastest win, and renders a 1080x1350 card per game plus one for State Lines.
   Nothing past the opener is shown, so no answers are spoiled.
2. `post.mjs` posts through [Zernio](https://zernio.com) (one API for every network):
   - **X**: one post per game, 2 hours apart (9, 11, 1, 3, 5 Eastern). No links in the text,
     because X charges $0.20 for a post with a URL and $0.015 without.
   - **Instagram + TikTok**: one 5-card carousel with all games in the caption.
     Set `SPLIT=1` to post each game separately instead.
   Networks that are not connected in Zernio are skipped, so you can add X or TikTok later.

The cards are saved as a downloadable "cards" artifact on every run.

## One-time setup

1. Make the accounts: Instagram must be a Professional (Creator or Business) account. X and TikTok normal accounts.
2. Sign up at zernio.com and connect Instagram, TikTok and X (first 2 accounts free, 3rd $6/month;
   X post fees are passed through, about $2/month at 5 posts a day).
3. In Zernio create an API key.
4. In GitHub: repo Settings > Secrets and variables > Actions > New repository secret,
   name `ZERNIO_API_KEY`, paste the key.
5. Test: Actions > Daily social posts > Run workflow. Leave "dry run" ticked to only build cards,
   untick it to post for real.

## Run locally

```
cd social && npm install && npx playwright install chromium
node build.mjs            # cards in social/out/
node post.mjs             # dry run without ZERNIO_API_KEY
```

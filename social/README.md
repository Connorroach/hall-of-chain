# Daily social posts

Every morning a GitHub Action (`.github/workflows/daily-socials.yml`, 9:07 AM Eastern) does this:

1. `build.mjs` opens each sport's page on www.hallofchaingame.com, reads today's daily number,
   opener and Veteran fastest win, and renders for each of the 5 games (4 sports + State Lines):
   a 14-second 1080x1920 reel (`reel.mjs`) and a 1080x1350 card.
   Nothing past the opener is shown, so no answers are spoiled.
2. `post.mjs` posts through [Zernio](https://zernio.com), one game every 2 hours (9, 11, 1, 3, 5 Eastern):
   - **Instagram**: the game's reel with a different trending song from Instagram's library
     (only songs licensed for outside apps). Needs Instagram connected in Zernio with **Facebook Login**.
     If no track is available the reel posts with no music.
   - **TikTok**: the game's reel as a video. TikTok's API can't attach TikTok sounds, so it has no music.
     `TIKTOK_MODE=draft` sends it to the TikTok inbox instead (add a sound in the app and post);
     `TIKTOK_MODE=photo` posts the card as a photo post with TikTok's auto-added music.
   - **X**: the game's card. No links in the text, because X charges $0.20 for a post with a URL.
   Networks that are not connected in Zernio are skipped, so you can add X or TikTok later.

The reels and cards are saved as a downloadable "cards" artifact on every run.

## One-time setup

1. Make the accounts: Instagram must be a Professional (Creator or Business) account linked to a Facebook Page. X and TikTok normal accounts.
2. Sign up at zernio.com and connect Instagram (choose the Facebook login option), TikTok and X (first 2 accounts free, 3rd $6/month;
   X post fees are passed through, about $2/month at 5 posts a day).
3. In Zernio create an API key.
4. In GitHub: repo Settings > Secrets and variables > Actions > New repository secret,
   name `ZERNIO_API_KEY`, paste the key.
5. Test: Actions > Daily social posts > Run workflow. Leave "dry run" ticked to only build cards,
   untick it to post for real.

## Run locally

```
cd social && npm install && npx playwright install chromium
node build.mjs            # reels + cards in social/out/ (needs ffmpeg)
node post.mjs             # dry run without ZERNIO_API_KEY
```

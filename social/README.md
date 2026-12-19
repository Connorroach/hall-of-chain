# Daily social posts

Every morning a GitHub Action (`.github/workflows/daily-socials.yml`, ~7:45 AM Central) builds the reels
and posts the **5 strongest, one per game** (rotating daily: morning teaser, 3 "who would you have said?" losses, 1 full win), every 3 hours from about 8 AM Central (`pick: all` + `gap_hours: 1` restores hourly). Reels built:

- **5 daily reels** (`build.mjs` + `reel.mjs`): today's daily number and opener for each sport plus State Lines.
  Nothing past the opener is shown, so no answers are spoiled.
- **5 full-game reels** (`play.mjs`, kind `win`): real gameplay recorded from a practice prompt (never today's).
  The auto-player picks well-known players that leave Hall of Chain the fewest follow-ups, so it wins in a few moves.
  State Lines plays a practice puzzle (never a real daily) 10 for 10.
- **5 "we blanked" reels** (`play.mjs`, kind `loss`): a few answers, then a medium-hard question (a mid-size college,
  birthplace or jersey number with several famous answers), two wrong guesses and the clock runs out.
  The caption asks "Who would you have said?" to get comments.

Every reel ends on the gold end card, which is also its Instagram cover.

`post.mjs` posts through [Zernio](https://zernio.com):
- **Instagram**: each reel with a different trending song from Instagram's library (only songs licensed for outside apps).
  Needs Instagram connected in Zernio with **Facebook Login**. If no track is available the reel posts with no music.
- **TikTok**: the reel as a video (`TIKTOK_MODE=video`). TikTok's API can't attach TikTok sounds.
  `draft` sends it to the TikTok inbox instead; `photo` posts the daily card with TikTok's auto music.
- **X**: the daily cards only. No links in the text, because X charges $0.20 for a post with a URL.
Networks that are not connected in Zernio are skipped. Zernio holds TikTok to 15 videos a day.

The reels and covers are saved as a downloadable "cards" artifact on every run.
`PLAYS=0` skips the gameplay reels.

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

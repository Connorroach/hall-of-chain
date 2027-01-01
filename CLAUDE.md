# Hall of Chain: handoff guide for a new Claude session

Read this first. It explains how the site works and the rules the owner (Connor) has set, so a fresh Claude Code
session (yours or a friend's) can keep working without asking again. This repo is **public**: never commit keys,
secrets, passwords or anyone's email address.

## What it is
- Live site: https://www.hallofchaingame.com (old https://hall-of-chain.vercel.app 308-redirects there, see `vercel.json`).
- Hall of Chain: daily chain trivia. Name a player, the game names a fact about them, name someone else who fits it,
  and keep going until the game runs out of questions. Subjects: football, basketball, baseball, hockey, soccer, golf,
  superheroes, movies, music, geography, animals.
- State Lines (`/states` → `states.html`): second game, US map trivia, 10 questions a day, paid members only.
- Same Page (`/same-page` → `same-page.html`): third game, free. You and the computer say one word each until you both say the same one.
  Same Athlete (`/same-athlete` → `same-athlete.html`) is the sports version, linked from the sports page; who you can pick is `data/same-athlete.json` + `same-athlete-more.json`. Both run on `same-page.js` + `same-page.css` (README in `scripts/same_page/`).
- Seven Straight (`/seven-straight` → `seven-straight.html` + `.js` + `.css`): fourth game, free (Connor 2026-12-25). Seven questions, broad to narrow, no name twice; one version per category
  (opens at midnight ET on Dec 26, 2026: `bkSevenOpen` in `config.js`)
  (`#football` is Touchdown Drive, `#basketball` Buzzer Beater ...), linked from each category's page (`S7` in `index.html`). Rounds and Connor's rules for writing them: `scripts/seven/README.md`.
- Journeyman (`/journeyman` → `journeyman.html` + `.js` + `.css`): fifth game, free (Connor 2026-12-27). Guess the player from their career path. One puzzle a day per sport
  (football, basketball, baseball, hockey, soccer), four rounds that get harder; the rounds are only ever called Round 1 to Round 4 and the difficulty is never named. Daily only, no practice. Data, rules and rebuild: `scripts/journeyman/README.md`.
- Site menu (`nav.js` + `nav.css`, Connor 2026-12-27): one Menu button in every page's header, listing every subject and game. A new game or subject needs a line in the lists at the top of `nav.js`; a new page needs the
  two files and a `<button data-menu>` in its header. The sports page (`#sports`) shows the sports first and the other games under them; each sport's page starts with links to the other sports (`SPNAV`).
- Home page (`welcome()` in `index.html`, Connor 2026-12-28): one button per game, all visible without opening another page. Daily Chains is a single button that opens `/#chains` (`chainsPage()`), where you pick a subject (from `SP`). A new non-chain game needs a line in `GAMES`.
- More games page: `/#more` (`moreGames()` in `index.html`) lists the games that aren't chain games. The home page no longer links to it, but old links still work. Add new non-chain games there too.
- Static site, no build step. Every push to `main` auto-deploys on Vercel (Hobby plan).

## Files
| Path | What |
| --- | --- |
| `index.html` | The whole game (HTML + CSS + JS in one file). This repo copy is the source of truth. |
| `data/<subject>.json` | Players/items and categories per subject. `SP` sizes in `index.html` must match each JSON's byte size: update them after any data edit. |
| `account.js`, `config.js` | Supabase accounts, saved scores, profile (badges, rank, friends), multiplayer rooms (Supabase Realtime), feedback form. `config.js` holds only public values (project URL, publishable key, Stripe payment link, social handles). |
| `privacy.html` (`/privacy`) | What the site stores and who gets it: update it when that changes. |
| `track.js` | Anonymous play counts (`plays` table) and "better than X% of players today" (`day_results` RPC). |
| `admin.html` (`/admin`) | Owner page to read and reply to player reports. |
| `*.sql` | Supabase schema: `delete_account.sql` (delete button at `/admin`, not run yet as of 2026-12-22), `supabase.sql` (accounts), `feedback.sql`, `plays.sql`, `rankings.sql`, `friends.sql`, `subjects.sql`, `endless.sql`, `world.sql`. All have already been run on the live project. `profiles_private.sql` (hides sign-up date, unlock date and Stripe ID from other players; not run yet as of 2026-12-22). `world_everyone.sql` (world rankings count guests too; replaces `endless_rank` and `world_endless`) comes last: don't re-run `endless.sql` or `world.sql` after it. `drive_answers.sql` (Seven Straight: what share of players gave each answer; run 2026-12-25). `day_board.sql` (usernames on the results page's best runs of the day; run 2026-12-23) needs `world_everyone.sql`. |
| `supabase/functions/stripe-webhook/` | Edge function that sets `profiles.paid` after a Stripe checkout. Deployed on Supabase under the name `stripe-workbook`. |
| `scripts/` | Python data builders (`nfl.py`, `nfl_post.py`, `nba_leg.py`, `mlb.py`, `nhl.py`, `common.py`, `extra_cats.py`, `college_now.py`, `make_site.py`), `animals/`, `soccer/` (README there: how `data/soccer.json` is built and its rules), `state_lines/` (README there), `seven/` (README there), `verify/` (answer checks, README there). |
| `social/` + `.github/workflows/daily-socials.yml` | Daily auto-posting of reels (README there). |

## Data rules that are easy to break
- `op` in each sports JSON = frozen daily-opener lists, and `c0` = original category count. Never regenerate them, or
  past and future daily puzzles change.
- Don't rebuild a whole sport from scratch (category order changes). Patch the live JSON instead ("transplant"
  changed types), keep `c0`, then re-run `python3 scripts/extra_cats.py data/<sport>.json` and update `SP` sizes.
- **Keeping sports current:** `python3 scripts/update_current.py . [football basketball hockey baseball] [--dry]` adds new players, trades, numbers, season stats and
  managers in place from nflverse, hoopR, the NHL API and Retrosheet (adds only, positions never move), then update `SP` sizes. Run it with `--dry` first.
- After a rebuild also re-apply: franchise-era merging, college coaches (`scripts/verify/college_coaches*.py`),
  Heisman finalists for current college players, NHL birth data (`scripts/nhl_births_new.csv`),
  heroes creator fix, `scripts/verify/mlb_current.py` (positions for this season's MLB debuts), `scripts/verify/fixes/2026-12-22-nfl-names.py` (football players listed twice). `scripts/verify/fixes/2026-12-30-college-stars.py` (basketball: college stars who never played in the NBA, such as Aaron Craft). `mlb.py` overwrites the live `baseball.json` unless `OUT` is set.
- **Franchise rule (Connor):** relocated or renamed franchises count as the same team (SuperSonics players count for
  the Thunder, Nordiques for the Avalanche, Expos for the Nationals, Whalers for the Hurricanes, etc.). Old-name
  categories stay too. Never remove these. Exception: the 1947-54 Baltimore Bullets (a different, folded franchise).
  Position + team and college + team questions follow the same rule: run `scripts/verify/fixes/2026-12-30-moved-teams.py` after any change to teams, positions or colleges.
- **Snap rule, football (Connor 2026-12-30, "Everyone snap counts prove (2013 on)"):** a team a player never took an official snap for (practice squad, preseason cut) doesn't count. He stays in the list, and a guess answers
  "X never played an official snap for the Y" (`wrongText` in `index.html`, from `p[6]` in `data/football.json`). After any change to football teams or players run `scripts/verify/nfl_facts.py .` last: it applies this rule and
  adds missing teams, coaches, numbers and drafts from nflverse. Before 2013 there are no snap counts, so rosters decide. Rebuild order after that audit: `scripts/verify/fixes/2026-12-31-nfl-audit.py`, `2026-12-31-nfl-stars.py`, `2026-12-31-nfl-audit2.py`, `nfl_facts.py`.
  Live since the evening of 2026-12-30 (Connor: "make all updated answers live"). Only a daily chain someone had already started keeps the old file (`OLD_FILES` in `index.html`: how to put a data update live the same day without breaking started games).
- **Second football audit (2026-12-31):** a return touchdown means he took back a kickoff, punt or missed field goal himself: `blocked kick` and `fumble recovery` touchdowns don't count. A father counts only if he was on an NFL or AFL team
  (check the son's own page: many Jr. / II players share a name with a stranger). Hall of Fame includes players inducted as coaches. Size counts if the league ever listed him that way. nflverse play-by-play misses six games in 1999-2000
  (Ravens, Rams, Bills, Chiefs, Chargers, Dolphins), so check season marks from those years elsewhere. Season stats before 1999 come from Wikipedia and cover Pro Bowlers only.
- **Basketball audit (Connor 2026-12-30):** a pick by a team's earlier name counts for today's team too ("drafted by the Thunder" takes SuperSonics picks), and New Orleans Hornets years (2002-13) count for the Pelicans, but Charlotte's own
  players don't. A renamed team is one team for "3 or more teams". "Has a father who also played in the NBA" needs an NBA game: ABA-only or drafted-only fathers don't count. Season averages wait until the season is over.
  ABA years count for the Nets, Nuggets, Pacers and Spurs. After a rebuild run `scripts/verify/fixes/2026-12-31-basketball-audit.py .`. Then `fixes/2026-12-31-basketball-audit2.py .` (second half: coaches, size, positions, ages, career totals). Size and position count if the NBA ever listed a player that way ("weighed 260+", F-G). ABA points, rebounds and so on count toward career totals, as they do for teams.
  Each June add the new draft class: year, team and pick (the 2025 and 2026 classes had no draft year until this audit).
- **Coaches (Connor):** "coached by" counts assistant and coordinator jobs too, for every coach
  (for example Joe Brady counts for Joe Burrow).
  A pro spring-league team is not the college of the same city (Jeff Fisher's Michigan Panthers, Wade Phillips's Houston Roughnecks): `PRO` in `assistant_coaches.py`, `fixes/2027-01-01-coaches.py`.
- "Drafted by" = the team that made the pick; draft-night trades are a separate category.
- Current college players only count for college questions, and must count for all of them (Connor 2026-12-31: Jeremiah Smith was marked wrong for "won a college national title"). After `college_now.py`, and after each national
  title game (add the champion to `NATCH` in `scripts/nfl.py`), run `scripts/verify/college_facts.py` (titles, earlier schools, transfers, college coaches). "Went to X and played wide receiver" counts them through `addDuos` in `index.html`.
- Past college players (Connor 2026-12-31: "college players are just as important"): 8,700 football and 7,600 basketball players who never went pro, for college questions only (years start with "College", notable=0).
  Lists: `scripts/verify/college_past_football.csv` / `_basketball.csv`; after a rebuild run `scripts/verify/college_past.py .`, then the moved-teams script and `nfl_facts.py`. It also adds second names (Lew Alcindor). ESPN's old football
  rosters list some players years too early, and 2021 repeats old teams: trust a year only if there are stats next to it.
- Connor dislikes trivia nobody knows (birth months were removed). Superheroes: no hero/villain, gender, hair/eye questions.
- Each new season: update champions (2026: Knicks, Hurricanes, Brewers; 2026 Heisman Jeremiah Smith), add the new
  Heisman class to `scripts/finalists.txt`, refresh `college_now.py` then `extra_cats.py`.

## How questions are picked (`endlessPick` in `index.html`)
- Questions 2-6 come from `earlyPick` (since the 2026-12-24 daily, `FRESH_DAY`): any friendly, well-known category, picked by kind first. Each category
  gets its turn one day in 5 (one in 3 in small subjects and Movies, `resting`), so the first questions differ from day to day. Jersey numbers wait until question 4.
- Broad questions are rare (Connor 2026-12-30: "played in the 2020s" came up every time), from the 2027-01-01 daily (`MIX_DAY`) and in Unlimited (`LV.mix`). The more answers a category has, the longer it rests
  (`turnOf`: a decade one day in 12), kinds with few different questions are picked less (`kindWeight`, `DULL`), and "played in the [year] playoffs" is kept to every third day (`noPost`). Unlimited also skips what this browser
  was asked lately (`seen:<sport>` in localStorage, `LV.seen`); the daily never uses that, so it stays the same for everyone.
- Movies starts easier (Connor 2026-12-23): its openers and questions 2-6 come only from the well-known names in `FRIENDLY` / `FRIENDLY_MORE`, not from `op`.
- Movies asks mostly about the movies themselves, with actors mixed in (Connor 2026-12-24), from the 2026-12-26 daily (`MOVIE_DAY`): an actor question at most once
  every 5 (`CAST_GAP`), openers from `MOVIE_OPEN`, extra easy questions from `MOVIE_MORE`. Facts and 2,800 added films: `scripts/movies/` (README there). They sit at the end of
  `data/movies.json` (films from `p0` on, categories from the first `mset` on); `dropMovies` hides them before that day and can be deleted after it.
- Two-fact questions ("played quarterback and won a Super Bowl", type `duo`) are made in the browser by `addDuos` from pairs of facts in the data file
  (`DUOS` lists which kinds pair up). They are not in `data/*.json`, so fix the underlying fact and they follow. Avoid pairs that can be misread (title + decade).
- Playoff questions by year (Connor 2026-12-24), from the 2026-12-26 daily (`POST_DAY`): types `post` (2000 on, can come early) and `postold` (before 2000, asked later). Built by
  `scripts/playoffs.py` (sources and what counts are at its top): run it after each postseason, then update `SP` sizes. Basketball starts in 2002 (no open source before that);
  football asks "was on a playoff team" through 2012 and "played in the playoffs" from 2013, when snap counts start. `dropPost` can be deleted after Dec 26, 2026.
- Music lists each artist once (Connor 2026-12-25), from the 2026-12-26 daily (`MUSIC_DAY`): no "X & Y" or "X feat. Y" entries, but a singer and their own band stay separate (Tom Petty / Tom Petty And The
  Heartbreakers) and so do real duos. No "featured artist" questions, and no song titles next to names. Merges and the lists behind them: `scripts/verify/fixes/2026-12-25-music-artists.py`
  (run after `2026-12-22-music-credits.py` on a rebuild). `data/music-dec25.json` is the old list for the Dec 25 daily only and can be deleted after it.
- Baseball asks no college question before question 30 and never opens with one (Connor 2026-12-24: nobody knows where MLB players went to college). `LATE_COL`,
  `COLLEGE_Q` and `tooSoon` in `index.html`; from the 2026-12-25 daily (`COLLEGE_DAY`), Unlimited and multiplayer too. Its daily opens with a team every day.
- Coach and manager questions wait until question 15, and hometown / birthplace questions (state, province or country) until question 30, in every sport (Connor 2026-12-28).
  `HOLD` and `heldBack` in `index.html`; from the 2026-12-29 daily (`HOLD_DAY`), Unlimited and multiplayer too. Golf's "is from" and soccer's national teams are not held back.
- Changing the picking rules changes puzzles people are in the middle of: gate changes on a future day number, as `FRESH_DAY` does.

- Dec 25, 2026 only: `XMAS` in `index.html` replaces every subject's opener with a Christmas question (Connor 2026-12-24). Categories of type `holiday` have no tier, so
  they are never asked anywhere else. Answers and sources: `scripts/verify/fixes/2026-12-25/`. `christmas.js` is the Christmas look (lights, snow, hat, banner); it turns
  itself off after Sunday Dec 27, 2026 and can be deleted with its script tags after that.

- Dec 25, 2026 only: everything is free (Connor 2026-12-24). `bkFreeDay` in `config.js` opens Unlimited and State Lines to everyone by the visitor's own date, hides the $5 buttons and marks nobody as paid. After that day it does nothing and can be deleted.

- No example answers in a question (Connor 2027-01-01: "(like Rice)" gives it away). `noHint` in `index.html` cuts "(like X)" from every question as it loads (`D.raw` keeps the old wording, which the daily rotation depends on: rewording a question in the data shifts dailies); don't write new ones with examples. Brackets that explain a rule stay.

## Scoring
- No points in the chain games (Connor 2026-12-23): the score is the chain length, and that's all players see. The saved `points` / `pts` fields hold the chain length and drive the ranks, so keep them. State Lines keeps its own points.

- Shares (Connor 2026-12-27): the shared text and picture show the first two answers, the last one and the question that ended the chain. The link is `/vs?<sport>-<daily number, 0 = unlimited>-<score>[-<username>]`
  (`vsURL`, `vsOf`, `vsHTML` in `index.html`; `vs.html` starts the game through `landing.js`). It opens that sport's daily with the friend's score to beat, kept in the browser until midnight.

- Daily streak (Connor 2026-12-29): `streak.js` shows the streak box when any game ends, signed in or not. One streak for the whole site: any finished daily puzzle counts for that day (Seven Straight, unlimited and free play don't).
  A new daily game needs a line in its `GAMES` list, a `<div id="streak">` on its results and a `bkStreak.show()` call.

- After a daily chain of 5 or fewer (`SHORT_CHAIN`), the results page first suggests an easier game (`easyHTML`): Journeyman, then Same Athlete once today's Journeyman is done; Same Page outside sports. The other games are there for people who aren't as good at the chain game (Connor 2026-12-27).

## Data sources
nflverse, sportsdataverse, hoopR, cfbfastR (ESPN college rosters), Lahman, Retrosheet, Chadwick, NHL API (`api-web.nhle.com`), Wikidata, Wikipedia.
Since 2026-12-22 no answers rest on copies of Sports Reference or on MLB's API (Connor asked to replace both): every fact from them was re-checked
against the sources above, except the ones in `scripts/verify/unproven.csv` (no open source found, nothing contradicts them). How: `scripts/verify/README.md`.
**Sports Reference rule (Connor 2026-12-21: use it legally):** their terms forbid any automated access to their sites
(Pro Football / Basketball / Baseball / Hockey Reference) and building sites from data scraped there. Never script
requests to them (`scripts/verify/src.py` refuses those hosts); a person may read a page by eye. Facts themselves are free
to reuse. Prefer open sources (nflverse, hoopR, Lahman, Wikidata, Wikipedia) for new data. For baseball use Retrosheet, Lahman and Chadwick: MLB's own data notice allows only personal, non-commercial, non-bulk use, so never call its API (`src.py` refuses it). List every source
on the in-game Credits page (`#credits` in `index.html`). Kaggle and espn.com are blocked from the cloud sandbox. Known gaps: pre-1980 NFL colleges and Pro
Bowls, hockey awards/stats, movies outside the US, music labels/bands, no college baseball/hockey data.

## Answer checks (`scripts/verify/`)
- `in_play.js` runs the real game for a date in headless Chromium and lists what the daily can ask;
  `daily.py` makes the check report: `python3 scripts/verify/daily.py . YYYY-MM-DD`.
- Cadence: every other day, checking the next **two** days in one PR.
- Connor's rule: verified fixes **go live on their own**. Squash-merge after the `in_play.js` check passes, confirm the
  Vercel deploy succeeded, then send Connor a short report of what changed.
- Checker noise: roster APIs miss traded or call-up players (only the player's own page decides); baseball "wrong" hits
  are often 19th-century or Negro-league clubs sharing a nickname, but check same-name real players first.
- Fix files go in `scripts/verify/fixes/<date>.*`; look at recent ones for the patterns (movie hand-adds, dupes, etc.).

## Player feedback
- Reports land in the Supabase `feedback` table. Connor replies at `/admin`; a reply pops up for the player on their
  next visit (and on their profile if signed in).
- Claude can read reports through the read-only `bot_feedback(key, after_id)` RPC. The key is **not** in this repo:
  ask Connor for it. Claude can't run SQL on the live database; schema changes are SQL that Connor pastes into the
  Supabase SQL editor and runs.
- Requests to see or delete data come in as kind `other`, category `Data request`, and have their own tab at `/admin`. Its delete button needs `delete_account.sql`
  (Connor runs it). They are Connor's to handle: never act on one yourself.
- Never show players how many people play (Connor 2026-12-23): only "beat X% of players" / "Top X%" and the top-run leaderboards, no "#4 of 20" or charts people could be counted from (`chainCurve` is smoothed to one hump on purpose).
- Same rule as answer checks: verified fixes go live, then report what changed. Check feedback about once a day.

## Accounts and payments
- Supabase (email + password, email confirm off). Tables: `profiles` (username, paid), `scores`, `feedback`, `plays`,
  friends; RPCs `day_scores`, `day_results`, `sport_rank`, `friends_board`, admin RPCs. Security is row-level; anon
  can't read others' data except `profiles` (username, paid).
- $5 unlimited unlock is **live** (real money): Stripe Payment Link in `config.js` → webhook → edge function sets
  `profiles.paid`. Test with a real purchase and refund; Stripe pages are blocked in the cloud sandbox.

## Social auto-posting
GitHub Action, scheduled 2 AM Central (GitHub starts it hours late; it never posts before 8 AM Central, backups at 2:30 and 3 AM, one posting run a day): builds reels from the live site and posts the 3 strongest (teaser, loss, win; games rotate daily;
every 6 hours from 8 AM) to Instagram and TikTok (@hall.of.chain) via the Zernio API (repo secret `ZERNIO_API_KEY`).
X is not connected. It uses no Claude usage. Manual runs: Actions → Daily social posts → Run workflow
(`dry_run`, `kinds`, `platforms`, `oneoff=<folder in social/oneoff>` for one-off videos).

## SEO and analytics
- Page titles, descriptions, sharing tags and JSON-LD sit in the `<head>` of `index.html` and `states.html` (State Lines: also
  `scripts/state_lines/make_states.py` + `app.html`, so a rebuild keeps them). Keep both `google-site-verification` tags.
- The About / How to play / FAQ text is the `#about` section in `index.html`, shown under the subjects on the welcome page only.
  It states real rules (25 seconds, $5 unlock, midnight reset): update it when a rule changes.
- Sport pages `/nfl-trivia`, `/nba-trivia`, `/mlb-trivia`, `/nhl-trivia` are built by `scripts/landing/build.py` (text, checked examples).
  Their game comes from the homepage at load time through `landing.js`, so `index.html` changes need no rebuild. `landing.js` relies on
  `index.html` keeping `<main id="main">`, the header before it and the scripts after it.
- `vercel.json` `cleanUrls` serves `/states` and `/admin` and redirects the `.html` addresses. New public pages go in `sitemap.xml`.
- `.vercelignore` keeps `scripts/`, `supabase/`, `*.sql` and `*.md` off the live site. Don't make the site load anything from there.
- Google Analytics is off: `ga4` in `config.js` is empty. Only add an ID once Connor says so.

## Working in this repo
- Develop on a branch, open a PR, merge to `main` (deploys). Other sessions push too: fetch and rebase on
  `origin/main` before pushing, and only ship the files you changed.
- Test locally by serving the folder (`python3 -m http.server`) and opening it in Playwright.
- Be economical: Connor is on a limited Claude plan.

## Open gaps / ideas
- The "N answers would stump Hall of Chain" hint exists only in a test build; not live until Connor says.
- Online rankings rely on anonymous play logs, which started 2026-12-19.
- Vercel Hobby is non-commercial; moving to Pro is Connor's call.
- Profile tabs in `account.js` cover the four main sports only.

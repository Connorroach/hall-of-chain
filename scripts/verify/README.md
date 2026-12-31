# Answer checks

Tools for checking that every accepted answer is right, and a daily check run before each new daily puzzle.

**Rule from Connor (2026-12-20):** a relocated or renamed franchise counts as the same team. SuperSonics players count for
"played for the Thunder", Nordiques for the Avalanche, Expos for the Nationals, and so on. The old-name categories stay too.

| Script | What it does |
| --- | --- |
| `in_play.js <repo> <date> <out.json>` | Runs the real game (index.html, headless Chromium) for a date and lists what the daily can ask: the opener, the next question after the 40 best-known answers, and 12 sample 30-answer chains. `LEVELS=1` adds the old difficulty levels. |
| `daily.py <repo> [date] [report.md]` | The daily check. Runs `in_play.js` for tomorrow (New York time), auto-checks the sports team/college questions in play, writes a report listing every question in play with its answers (full list up to 40). |
| `check_nhl_teams.py` | Hockey teams vs NHL.com (api-web.nhle.com season rosters + each player's page). |
| `check_mlb_teams.py` | Baseball teams vs Lahman (finished seasons) and Retrosheet (this season), through `mlb_open.py`. Needs `pip install pylahman`. Counts regular-season games only. |
| `../update_current.py` | Not a check: adds new players, trades, numbers, season stats and managers to the four pro sports. After football, run `fixes/2026-12-22-nfl-names.py`, `assistant_coaches.py`, then `nfl_facts.py`. |
| `nfl_facts.py <repo> [--dry] [--log file.csv]` | Football teams, coaches, numbers, drafts, seasons and colleges against nflverse (rosters, stats, snap counts, draft picks). Adds what has proof, takes out what the records contradict, and applies Connor's snap rule (2026-12-30): from 2013 on, a team a player never took an official snap for doesn't count. Those teams go in `p[6]`, and `wrongText` in `index.html` tells the player so. About 15 seconds; run it last after any football change. |
| `mlb_current.py` | Not a check: fills in this season's MLB positions, handedness and birthplaces from Retrosheet, which Lahman does not have yet. Run after a baseball rebuild. |
| `fix_teams.py <repo> <sport> <report.json>` | Applies a team report (drops wrong answers and the "both"/"position for"/"N or more teams" answers built on them, adds missing ones). |
| `lineage.py <repo>` | Adds the current team to everyone who played for an earlier name of the franchise (Connor's rule). |
| `merge_dupes.py <repo> <sport>` | Merges a player listed twice under the same name (same position + college, touching years). |
| `unproven.csv` | Answers no open source confirms (and none contradicts), left in the game. See below. |
| `apply_fixes.py <repo> fixes/<date>.txt` | Applies hand-checked fixes, one per line: `subject | +/- | name | category | why`. |

After any data edit, update the `size:` values in index.html's `SP` table (they must match the JSON byte sizes),
and never change `op` or `c0` in a data file (they freeze the daily openers). Sources cache in `$CACHE` (default /tmp/hoc-verify).
**No scripts on Sports Reference sites** (Pro Football / Basketball / Baseball / Hockey Reference): their terms forbid automated access,
so `src.get` refuses those hosts. Football and basketball have no auto check: review them by eye (a person reading a page is fine).

## 2026-12-20 full pass
- Hockey: 16 goalies listed for teams they never played a game for (NHL.com), 1 missing; Thrashers/Arenas/St. Pats/Cougars/Falcons players added to the franchise they became.
- Basketball: 115 players from the 1947-54 Baltimore Bullets (a different, folded franchise) removed from "played for the Wizards"; 9 current-season trades added; Chicago Packers/Zephyrs added to the Wizards. Colleges matched Basketball Reference.
- Baseball: 578 Negro-league players filed under an MLB nickname ("Black Yankees" as Yankees, "Elite Giants" as Giants, ...) and 1943-44 Phillies ("Blue Jays") filed as Toronto Blue Jays fixed; 2,162 earlier-name players added to the current franchise (e.g. Senators 1901-60 to Twins, Beaneaters/Bees to Braves).
- Football: 220 players listed twice merged (e.g. Alex Smith 2005-2015 + 2016); pre-1999 15-rushing-TD and 20-INT seasons added for well-known players.
- Geography, Superheroes, Movies, Golf: hand fixes in `fixes/2026-12-20.txt` and `fixes/2026-12-20-movies.py`.

## Assistant coaches (Connor 2026-12-20: assistants count for "played for coach X")
- coach_stints.py <repo> football|basketball: every coaching job from each coach's Wikipedia infobox -> coaches/stints_<sport>.txt (needs a wiki cache; en.wikipedia.org API).
- assistant_coaches.py <repo>: football. NFL jobs via nflverse weekly rosters (ACTIVE weeks, 2002+; season rosters before); college jobs 2004+ via cfbfastR rosters. Adds only. Re-run after any rebuild (after college_coaches.py).
- Basketball: coach_stints.py . basketball, then assistant_coaches_nba.py (-> coaches/college_basketball_assist.txt), then college_coaches_nba.py (reads both stint files; same full-tenure rule).

## 2026-12-22: open sources only
Connor asked to replace the MLB API data and the Sports Reference copies (NBA base data, 1970-98 NFL season stats, NFL honors) without losing accuracy.
Every fact from them was matched player by player with an open source, and only answers those sources contradict were changed:
- Baseball: Lahman and Retrosheet for teams, positions, handedness, birth years and birthplaces; Lahman, Wikidata and Wikipedia for colleges.
- Basketball: each player's Wikipedia page (infobox, season table, text), Wikipedia draft, award and leader pages, Wikidata, and hoopR box scores from 2002 on.
- Football: Wikipedia season tables, league-leader lists and honors.
Fixes: `fixes/2026-12-22-open-sources.py` (mostly two players with the same name mixed up). `scripts/nba.py`, `nfl_seasons_1970_98.py` and
`mlb_draftcol.py` were removed because they read the old sources; patch `data/basketball.json` in place instead of rebuilding it.

## 2026-12-24: combined questions and split credits
`fixes/2026-12-24-structure.py` keeps "played for both the X and the Y" equal to the two team questions (moved franchises count) and gives every spelling
of a music act (Jay Z / JAY-Z) the same collaborators. Safe to re-run after any change to teams or music credits.

- `mlb_wikidata_colleges.py <repo>`: adds colleges a baseball player attended even without playing there (Jeter / Michigan) from Wikidata P69; unique names only. Re-run after a baseball rebuild.
- `assistant_coaches.py` now also counts college assistant jobs before 2004 (one-college players whose last college season falls in the stint, or the season before that too if they were drafted; `college_coaches.py` uses the same two seasons, Connor 2026-12-28: Bernie Kosar / Howard Schnellenberger).

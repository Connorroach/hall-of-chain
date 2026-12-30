# Journeyman

Guess the player from their career path (`/journeyman`). One puzzle a day per sport from Dec 27, 2026 (`START` in `journeyman.js`), four rounds, four guesses a round.

- `data/journeyman/<sport>.json`: `p` = players [name, position, path, other name], best known first; `r` = the four rounds, each a list of [player, hint]. Day N uses entry N of each list (it wraps around).
  A path is `TEAM|first-last`, `now` for a current team, `L` for a loan.
- `data/journeyman/<sport>-more.json`: everyone else in the site's own data, so any player can be typed as a guess (Connor 2026-12-30: "still missing so many players"). `t` = teams, `p` = "name|position|first year (birth year in soccer)|teams|other names".
  They have no years per team, so they are never an answer. The page loads this file after the puzzle. Built by `more.py`, which must run last: it also adds second spellings to the main file.
- `legends/<sport>.json`: older stars used as answers, football players who came in 1970-98 and basketball 1970-2000. Made once by `legends.py` from Wikipedia career boxes, kept only when the teams match the site's data; checked against
  nflverse rosters and weekly stats and hoopR box scores where those exist. Baseball goes back to 1965 debuts and hockey to 1971, from their usual sources.
- `order/<sport>.json` freezes which player comes up on which day. **Never delete or reorder it**: a rebuild keeps it and only refreshes the paths. Changed once, on 2026-12-30 with Connor's OK: puzzles from Jan 15, 2027 on were reshuffled to mix in the older stars. New answers are otherwise only added at the end of a round's list, by `finish()` in `common_jm.py`.
- Rebuild (now and then, so "now" stays true after trades): `sh fetch.sh 2026`, then `python3 <nfl|nba|mlb|nhl|soccer>.py ../.. ../../data/journeyman order` from this folder, then `python3 more.py ../.. ../../data/journeyman`. A `CHECK` line names a
  frozen player who no longer passes the checks, usually because of a new team: look at the path, it is still used.
- Every answer passed two checks: the teams match the ones in the site's own `data/<sport>.json`, and nobody else in the file has the same path.
- Same team: moved or renamed franchises are one stop (Connor's franchise rule) under the name at the end of the stop. `FR` in `journeyman.js` joins them when guesses are compared.
- Basketball and hockey years are seasons, so a mid-season trade gives two teams the same year. A team left during the current season shows the current calendar year, never the season's end year (Connor 2026-12-27: Aaron Gordon showed Nuggets 2020-27). No offensive linemen, kickers or punters as football answers. Soccer uses senior clubs only, loans marked.
- Team art is drawn in `journeyman.js` from colors and letters. No logos: they are trademarks.
- Difficulty is how well known the player is (career stats plus All-Star, award and Hall of Fame facts). Connor: never name the difficulty, just Round 1 to Round 4.
- Play counts need `journeyman.sql` (repo root), already run in Supabase (2026-12-27).
- Test: `NODE_PATH=$(npm root -g) node scripts/journeyman/test.js . /tmp/shots`.

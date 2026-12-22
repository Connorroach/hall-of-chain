# Soccer data (`data/soccer.json`)

1. `python3 fetch_wikidata.py <dir>/wd` — Wikidata (CC0): who played for each club in `clubs.txt` and each national team in
   `nations.txt`, with dates, plus birth, position, other names and fame (number of Wikipedias). `--more` adds teams that are new in the lists.
2. `python3 fetch_cats.py <dir>/cat` — English Wikipedia category lists in `categories.txt` (honors, leagues, and a second source for
   club players). Waits as long as Wikipedia asks and resumes where it stopped; expect it to take a while.
   Then run `build.py` once, `python3 check_added.py <dir>/todo.json <dir>/infobox.json` (drops youth-only players those lists include),
   and `build.py` again.
3. World Cups, into `<dir>`: `jf_{players,squads,tournaments,goals}.csv` from github.com/jfjelstul/worldcup `data-csv/` (1930-2022),
   `sq26.json` + `wc26.json` from github.com/openfootball/worldcup.json `2026/` (`worldcup.squads.json`, `worldcup.json`).
4. `python3 build.py <dir> ../../data/soccer.json`, then set `SP.soccer.size` in `index.html` to the new byte size.

`build.py` keeps the category order, the player order and the daily openers (`op`) of the existing file, so past and future dailies
and saved games (which point at players by position) don't change.
Never delete `data/soccer.json` before a rebuild.

Rules: a club's women's team counts as that club; loans count; "national team" counts men's and women's; Russia/Soviet Union,
Serbia/Yugoslavia, Czech Republic/Czechoslovakia and East/West/unified Germany are joined and the question says so.
`managers.txt`: a player counts if their dates at the club overlap the manager's. `hand.txt`: facts added by hand
(`club|<team>|<names>` adds a missing club). Birth countries only come up late in a chain, like hometowns in the other sports.
Players with fewer than about 15 Wikipedias still count as answers, but the game doesn't use them to pick questions.

# Movie facts (`data/movies.json`)
Since the 2026-12-26 daily, Movies asks mostly about the movies themselves (setting, what it is about, source, composer, awards, box office,
running time). Actor questions still come up, at most one in every five.

- `spec.py`: the questions: label, type, hand-picked titles, and lists of films to leave out (`OUT`) or to require a genre for (`NEED`).
- `facts.txt`: the result: each question with its films. `new_films.json`: well-known films the game lacked.
- `apply.py`: puts both into `data/movies.json`. Adds only, never moves a film or a question, safe to run again: `python3 scripts/movies/apply.py .`
- `build.py` / `new_films.py`: remake `facts.txt` / `new_films.json`. They need the raw Wikidata downloads, which are too big for the repo
  (the project folder `movies-build` has them, with the download scripts).

**Add a fact:** put `title<TAB>year` under its question in `facts.txt` and in the hand list in `spec.py`, run `apply.py`, then update `SP.movies.size` in `index.html`.
**Remove a wrong one:** take it out of `facts.txt`, add it to `OUT` in `spec.py`, and delete the number from that film in `data/movies.json`, since `apply.py` never removes.

Sources: Wikidata (CC0) and hand-checked lists. Wikidata counts short visits as settings, so those labels say "has scenes in".
**Each new season:** Oscars, Razzie Worst Picture and $1 billion films are hand lists in `spec.py`.

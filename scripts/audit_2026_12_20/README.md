# Easy-answer audit, 2026-12-20

One-off fix scripts applied to the live data JSONs (all idempotent, run from this folder; `lib.py` holds REPO path and helpers).
Inputs fetched during the audit (Wikidata CSVs, MLB draft rows, Pro Bowl rosters, Wikidata film cache) lived in /root/aud and are not committed.

Order used: nfl_dupes, dads, mlb_jr, nhl_births, heroes_fix, small_fix, geo_fix2, mlb_col, mlb_draftcol (removed 2026-12-22: it used MLB's API), music_fix, probowl,
movies (git checkout data/movies.json; movies_fix.py 30; movies_hand.py; movies_fix2.py), sr_bare.
After any data edit, update SP sizes in index.html. Never change "op" or "c0".

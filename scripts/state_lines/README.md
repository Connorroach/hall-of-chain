# State Lines (members-only map game)

- `curated.py`: hand-made answer lists (D1 schools, pro teams, CFB/NCAA hoops champs, NFL coaches and NBA/NFL/NHL MVPs by birth state).
- `build.py`: adds MLB All-Stars / Hall of Famers / MVPs by birthplace from `data/baseball.json`, writes `game.json`.
- `pick.json`: answer counts frozen on 2026-12-22. The page uses them to choose each day's states, so adding answers never changes a daily. Don't regenerate it.
- `states.json`: US state outlines (from npm `us-atlas` via `geo.mjs`, run in a folder with us-atlas, topojson-client, d3-geo installed).
- `app.html`: the game. `make_states.py game.json app.html ../.. site` writes `/states.html` (gated to `profiles.paid`, same as the $5 unlock). Without `site` it writes the open claude.ai preview.

`build.py` also writes `/sl-names.json` (every player in all four sports) that the answer search loads, so any name can be picked.

Rebuild: `python3 build.py && python3 make_states.py game.json app.html ../.. site`

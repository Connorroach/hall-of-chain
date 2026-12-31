# Seven Straight

One game, eleven versions (`/seven-straight`, then `#football`, `#basketball` ...). `seven-straight.js` holds each version's name, story, scene and
marker path in `V`. Rounds are in `data/seven/<category>.json`.

- Rebuild: `python3 scripts/seven/build.py [category ...]` reads `data/<category>.json`. Run it after a data update. It must print no `CHECK` lines.
- Football comes from `football.py` (13 rounds, its own hand lists plus `sb_qbs.txt` and `round1.csv`, first-rounders since 1980 from nflverse). The others have 4 rounds each in `build.py`.
- Football and basketball were rebuilt on 2026-12-31 after the answer audits. College players count for college questions only (Ohio State, Heisman), never for "in the NFL" or "in the NBA".
  `osunat` in `football.py` leaves out Ohio State players who won their title at another school: check it after each national title game.
- Test: `NODE_PATH=$(npm root -g) node scripts/seven/test.js /tmp [category ...]` plays every round to the win, tries the trap, misses and the clock.

## Connor's rules for a round
- Seven questions, broad to narrow, each with fewer answers than the one before. Question 7 has one or two answers.
- Question 6 baits people into spending those names: every answer to 7 also fits 6.
- Late questions are niche but simple: one well-known fact few people fit. Don't stack conditions, and don't step through one stat (17, then 18, then 20).
- Question 7 has to be true on its own: check that nobody outside question 6 fits it too.

## Checked on 2026-12-25 (re-check these each season)
Wikipedia: Hart, Norris, Vezina, Conn Smythe, 500-goal scorers, first overall NHL picks, NBA MVP, Finals MVP, career assists, 40-40 club (Pete Crow-Armstrong joined in 2026),
60-homer seasons, Cy Young winners, Premier League Golden Boot, both Ballon d'Or lists, World Cup final scorers, FedEx Cup, Olympic golf, highest-grossing films.
Billboard Hot 100 history (utdata/rwd-billboard-data): 12+ No. 1 hits, No. 1 Christmas songs, artists who held the whole top five or top 10.

Geography: countries inside one other country, men's World Cup hosts (through 2026), namesakes of Colombia and Bolivia.

## Percentages
`drive_answers.sql` (repo root) was run in Supabase on 2026-12-25. A question shows percentages once 5 people have answered it. A round's count starts over when its questions change.

# Same Page (`/same-page`)

Word game: the player and the computer each say a word, then each says one that connects the last two, until both say the same thing.
Same Athlete (`/same-athlete`) is the same game with athletes. Shared game: `same-page.js` + `same-page.css`; each page (`same-page.html`, `same-athlete.html`,
edit them directly) defines a `GAME` object: what can be said and how the computer connects two answers.

## Same Page The computer's word knowledge: `data/same-page.json` + `data/same-page.bin`, made by `build.py`.

- **Fairness (Connor):** the computer's next word is picked from the previous two words and locked before the answer box opens. In the page,
  `connect(a, b, used)` never receives the player's new word, and `lock()` shows a SHA-256 code of the answer. Keep both when editing.
- **One word each (Connor):** the player can only type one word, because the computer only says one.
- No AI calls and no server: everything runs in the browser, so plays cost nothing.
- Daily: the computer's first word comes from the `OPEN` list in the page, by day. Only add to the end of that list.
- Changing the data or the scoring changes the computer's answers for anyone part-way through that day's daily game.
- `same_page.sql` (repo root) lets the `plays` table accept this game. Until it is run, plays are simply not counted.

Rebuild:

    pip install numpy wordfreq nltk && python3 -m nltk.downloader wordnet
    curl -LO https://conceptnet.s3.amazonaws.com/downloads/2019/numberbatch/numberbatch-en-19.08.txt.gz
    curl -Lo bad.txt https://raw.githubusercontent.com/LDNOOBW/List-of-Dirty-Naughty-Obscene-and-Otherwise-Bad-Words/master/en
    python3 build.py numberbatch-en-19.08.txt.gz bad.txt ../../data

`data/same-page.bin`: one row per word in `words`, `dims` numbers each, 4 bits a number (value + 8), two to a byte.
Source: ConceptNet Numberbatch 19.08 (CC BY-SA 4.0), so these two data files are shared under CC BY-SA 4.0 too. Credited on `#credits`.

## Same Athlete

`data/same-athlete.json`: about 16,000 athletes the player can pick (`star` = 1 for the ~930 the computer may name), and the facts they share
(team, town, college, coach, number, honors). Rebuild after a sport's data changes much (new season, new stars):

    python3 wikidata_fame.py /tmp/fame
    python3 build_athletes.py /tmp/fame ../../data

- `data/same-athlete-more.json` (Connor 2026-12-29: too many people were missing): about 130,000 more athletes the player can pick, loaded behind the page. Everyone else in the
  football (current college players too), basketball, baseball, hockey and golf files, about 18,000 more soccer players, and tennis, boxing, UFC, WWE, racing, WNBA, softball
  and Olympic sports from Wikidata. The computer never names them, so adding people here can't change a daily game. Fact numbers point into `same-athlete.json`,
  so rebuild it after that file, or any time a sport's data gains players. People who aren't athletes go in `NOT_ATHLETES` in `athletes_hand.py`:

      python3 wikidata_others.py /tmp/others.json      # Wikidata limits how fast you can ask: run it again if it stops
      python3 add_more.py /tmp/fame /tmp/others.json ../../data
- `athletes_hand.py` holds the hand-made parts: stars of other sports (tennis, boxing, Olympics, WNBA...), the best-known names in each sport,
  team towns (with past towns, so a Brooklyn Dodger counts for New York City), all-time greats. Add new stars there.
- The daily's first athlete comes from `OPENERS` in the page. Add to the end only, and use names exactly as the data spells them.

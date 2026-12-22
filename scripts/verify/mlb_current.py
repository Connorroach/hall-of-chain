"""Fill in positions, handedness and birthplaces for current MLB players from Retrosheet (and Lahman for career games).
Why: mlb.py takes these from Lahman, which stops at the previous season, so hitters who debuted this year had no position
(Travis Bazzana wasn't "played second base"), and this year's games weren't counted toward the 100-game rule for veterans.
Same rules as mlb.py: a player's main position, plus any other with 100+ career games. Safe to re-run; run after any baseball rebuild
and after extra_cats.py, then update SP sizes in index.html.
Needs pip install pylahman. Usage: python3 scripts/verify/mlb_current.py <repo> [year]   (prints every change)"""
import json, sys
from collections import Counter
import mlb_open
from src import norm
repo, year = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '2026'
SHORT = {'pitcher': 'P', 'catcher': 'C', 'first base': '1B', 'second base': '2B', 'third base': '3B', 'shortstop': 'SS', 'outfield': 'OF', 'designated hitter': 'DH'}
VERB = {'P': 'pitched', 'C': 'played catcher', '1B': 'played first base', '2B': 'played second base', '3B': 'played third base', 'SS': 'played shortstop', 'OF': 'played outfield'}
COUNTRY = {'Dominican Republic': 'the Dominican Republic', 'Republic of Korea': 'South Korea', 'Korea': 'South Korea', 'Bahamas': 'the Bahamas', 'Netherlands': 'the Netherlands', 'United Kingdom': 'the UK', 'Curacao': 'Curaçao'}

people = [q for q in mlb_open.players(int(year)) if q['last'] == int(year)]; B = mlb_open.bio()

path = f'{repo}/data/baseball.json'
d = json.load(open(path)); lab = {l: i for i, (t, l) in enumerate(d['cats'])}
idx = {}
for p in d['players']:
    if str(p[1]).endswith(year):
        for n in {norm(x) for x in [p[0]] + (p[5].split(' / ') if len(p) > 5 and p[5] else [])}: idx.setdefault(n, []).append(p)
n = Counter(); seen = set(); skipped = []
same = Counter(k for q in people for k in q['names'])
for q in people:
    new = q['debut'] == int(year)
    c = list({id(p): p for k in q['names'] for p in idx.get(k, []) if (str(p[1]) == year) == new}.values())
    if len(c) != 1 or max(same[k] for k in q['names']) > 1 or id(c[0]) in seen: skipped.append((q['show'], q['debut'], len(c))); continue
    p = c[0]; seen.add(id(p)); tot = q['pos']
    main = max(tot, key=lambda k: (tot[k], SHORT[k] == p[2])) if tot else None
    want = [('was a pitcher' if k == 'pitcher' else f'played {k}') for k, v in tot.items() if v >= 100 or (new and k == main and v)]
    if new:
        if main and p[2] != SHORT[main]:
            if p[2] == 'P' and tot['pitcher'] < 100:   # a hitter who mopped up on the mound
                p[4] = [x for x in p[4] if d['cats'][x][1] != 'was a pitcher' and not d['cats'][x][1].startswith('pitched for the ')]
                print('fix ', p[0], 'was listed as a pitcher', dict(tot)); n['not pitcher'] += 1
            p[2] = SHORT[main]
        if p[2] in VERB:
            want += [f'{VERB[p[2]]} the {d["cats"][x][1][15:]}'.replace(' the ', ' for the ', 1) for x in p[4] if d['cats'][x][0] == 'team']
        o = B.get(q['retro'], {}); b, t = {'B': 'S'}.get(o.get('bats'), o.get('bats')), o.get('throws')
        if b == 'S': want.append('was a switch hitter')
        if b == 'L' and main != 'pitcher': want.append('batted left-handed')
        if t == 'L' and main == 'pitcher': want.append('was a lefty pitcher')
        k = o.get('birthcountry'); place = o.get('birthstate') if k == 'USA' else COUNTRY.get(k, k)
        if place in ('District of Columbia', 'D.C.'): place = 'Washington, D.C.'
        if place: want.append(f'was born in {place}')
    for l in want:
        if l in lab and lab[l] not in p[4]: p[4].append(lab[l]); p[4].sort(); n[l] += 1; print('add ', p[0], '|', l)
json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
print(sum(n.values()), 'changes', n.most_common(60)); print('not matched:', skipped)
print('still no position:', [p[0] for p in d['players'] if p[1] == year and not p[2]])

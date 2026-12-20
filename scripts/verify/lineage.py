"""Connor 2026-12-20: a relocated/renamed franchise counts as the same team. Adds the current team's
'played for the X' answer to everyone who played for an earlier name of that franchise.
Usage: python3 lineage.py <repo> [--dry]. Baseball uses MLB.com franchise rosters (statsapi); NBA/NHL use the game's own old-name categories."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__)); import src, compare
repo = sys.argv[1]; dry = '--dry' in sys.argv
def yrs(p): return compare.years(p)
def save(sp, d):
    if not dry: open(f'{repo}/data/{sp}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))
def by_cat(sp, rules):
    d = json.load(open(f'{repo}/data/{sp}.json')); lab = {l: i for i, (t, l) in enumerate(d['cats'])}; n = 0
    for old, new, y0, y1 in rules:
        a, b = lab['played for the ' + old], lab['played for the ' + new]
        for p in d['players']:
            lo, hi = yrs(p)
            if a in p[4] and b not in p[4] and lo <= y1 and hi >= y0: p[4].append(b); p[4].sort(); n += 1; print(f'add  {sp} {p[0]} ({p[1]}) | played for the {new}  [was {old}]')
    save(sp, d); print(sp, n, 'added')
by_cat('basketball', [('Packers', 'Wizards', 1961, 1962), ('Zephyrs', 'Wizards', 1962, 1963)])
by_cat('hockey', [('Thrashers', 'Jets', 1999, 2011), ('Arenas', 'Maple Leafs', 1917, 1919), ('St. Patricks', 'Maple Leafs', 1919, 1927),
                  ('Cougars', 'Red Wings', 1926, 1930), ('Falcons', 'Red Wings', 1930, 1932)])
# baseball: every season of each current franchise, from MLB.com rosters
d, byname, lab = compare.load(repo, 'baseball'); n = 0
cur = dict(src.mlb_teams(2026))
for tid, nick in cur.items():
    l = 'played for the ' + nick
    if l not in lab: print('no category', l); continue
    pairs = [(tid, y) for y in range(1876, 2027)]
    seasons = [y for y in range(1876, 2027) if any(t == tid for t, _ in src.mlb_teams(y))]
    m, e, u = compare.compare(d, byname, lab[l], src.mlb_team([(tid, y) for y in seasons]))
    for name, y0, y1, ours in m:
        for i in byname.get(src.norm(name), []):
            p = d['players'][i]; lo, hi = yrs(p)
            if lo <= y0 and y1 <= hi and lab[l] not in p[4]:   # roster years inside his career (avoids same-name mixups)
                p[4].append(lab[l]); p[4].sort(); n += 1; print(f'add  baseball {p[0]} ({p[1]}) | {l}  [MLB.com {y0}-{y1}]')
save('baseball', d); print('baseball', n, 'added')

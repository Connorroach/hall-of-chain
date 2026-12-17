"""Extra categories built from data already in each sport's JSON (run after the sport build, any number of times).
Adds: played in a decade, played for both of two teams, position + team, college + team.
Usage: python3 extra_cats.py data/<sport>.json
New categories are appended so existing category numbers (and saved games) stay the same.
"""
import json, re, sys, itertools
from collections import defaultdict

NEW = {'decade', 'both', 'posteam', 'colteam'}
POS = {
  'football': {'QB': 'played quarterback for', 'RB': 'played running back for', 'WR': 'played wide receiver for', 'TE': 'played tight end for',
               'K': 'kicked for', 'LB': 'played linebacker for', 'DB': 'played defensive back for', 'OL': 'played offensive line for', 'DL': 'played defensive line for'},
  'basketball': {'C': 'played center for', 'G': 'played guard for', 'F': 'played forward for'},
  'baseball': {'P': 'pitched for', 'C': 'played catcher for', 'SS': 'played shortstop for', '1B': 'played first base for', '2B': 'played second base for',
               '3B': 'played third base for', 'OF': 'played outfield for'},
  'hockey': {'G': 'played goalie for', 'D': 'played defense for', 'C': 'played center for', 'LW': 'played left wing for', 'RW': 'played right wing for'},
}
CAPS = {  # how many of each kind to add, per sport
  'football': {'both': 70, 'posteam': 50, 'colteam': 25},
  'basketball': {'both': 70, 'posteam': 45, 'colteam': 15},
  'baseball': {'both': 70, 'posteam': 55, 'colteam': 0},
  'hockey': {'both': 75, 'posteam': 60, 'colteam': 0},
}

def main(path):
    d = json.load(open(path)); sp = re.sub(r'.*/|\.json$', '', path)
    cats, P = d['cats'], d['players']
    keep = [i for i, c in enumerate(cats) if c[0] not in NEW]
    if len(keep) != len(cats):  # drop an earlier run's extras (they are always at the end)
        n = len(keep); assert keep == list(range(n)), 'extras must be at the end'
        cats[:] = cats[:n]
        for p in P: p[4] = [c for c in p[4] if c < n]
    d.setdefault('c0', len(cats))  # category count the daily-opener shuffle was seeded with; keeps openers stable
    label = {c[1]: i for i, c in enumerate(cats)}
    team = {i: re.sub(r'^played for the ', '', c[1]) for i, c in enumerate(cats) if c[0] == 'team'}
    col = {i: re.sub(r'^went to ', '', c[1]) for i, c in enumerate(cats) if c[0] == 'col'}
    add = []  # (type, label, members)

    def yrs(s):
        m = re.findall(r'\d{4}', s or ''); return (int(m[0]), int(m[-1])) if m else None
    dec = defaultdict(list)
    for i, p in enumerate(P):
        if str(p[1]).startswith('College'): continue  # current college players only count for college questions
        y = yrs(p[1])
        if y:
            for dd in range(y[0] // 10 * 10, y[1] // 10 * 10 + 1, 10): dec[dd].append(i)
    for dd in sorted(dec):
        if sum(P[i][3] for i in dec[dd]) >= 25: add.append(('decade', f'played in the {dd}s', dec[dd]))

    notable = lambda m: sum(1 for i in m if P[i][3])
    pairs = defaultdict(list); pt = defaultdict(list); ct = defaultdict(list)
    for i, p in enumerate(P):
        ts = sorted(c for c in p[4] if c in team)
        for a, b in itertools.combinations(ts, 2): pairs[(a, b)].append(i)
        if p[2] in POS.get(sp, {}):
            for t in ts: pt[(p[2], t)].append(i)
        for c in (c for c in p[4] if c in col):
            for t in ts: ct[(c, t)].append(i)
    cap = CAPS[sp]
    cand = sorted(((notable(m), k, m) for k, m in pairs.items() if notable(m) >= 8), key=lambda x: -x[0])
    n = 0
    for s, (a, b), m in cand:
        if n >= cap['both']: break
        A, B = sorted([team[a], team[b]])
        lab = f'played for both the {A} and the {B}'
        if lab in label: continue
        add.append(('both', lab, m)); n += 1
    cand = sorted(((notable(m), k, m) for k, m in pt.items() if notable(m) >= 10), key=lambda x: -x[0])
    for s, (pos, t), m in cand[:cap['posteam']]:
        add.append(('posteam', f'{POS[sp][pos]} the {team[t]}', m))
    cand = sorted(((notable(m), k, m) for k, m in ct.items() if notable(m) >= 5), key=lambda x: -x[0])
    for s, (c, t), m in cand[:cap['colteam']]:
        add.append(('colteam', f'went to {col[c]} and played for the {team[t]}', m))

    for typ, lab, m in add:
        ci = len(cats); cats.append([typ, lab])
        for i in m: P[i][4].append(ci)
    json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
    from collections import Counter
    print(sp, 'added', len(add), dict(Counter(a[0] for a in add)), 'total cats', len(cats))

if __name__ == '__main__':
    for p in sys.argv[1:]: main(p)

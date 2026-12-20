"""Adds 1970-1998 season-stat answers to football (the data's season stats started in 1999, so e.g. Walter Payton had no
"ran for 1,000 yards in a season"). Source: fantasydatapros/data yearly/<year>.csv (Pro Football Reference season totals),
downloaded into $CACHE/fdp. A season counts for a player only when exactly one player with that name (or alias) was active
that year (ties broken by position). Idempotent. Usage: python3 nfl_seasons_1970_98.py <repo> [--dry]"""
import csv, json, os, re, sys, unicodedata, urllib.request, collections
repo = sys.argv[1]; dry = '--dry' in sys.argv
CACHE = os.path.join(os.environ.get('CACHE', '/tmp/hoc-verify'), 'fdp'); os.makedirs(CACHE, exist_ok=True)
def nz(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().replace(' jr', '').replace(' sr', '').replace(' iii', '').replace(' ii', ''))
d = json.load(open(f'{repo}/data/football.json')); C = d['cats']; P = d['players']
lab = {l: i for i, (t, l) in enumerate(C)}
RULES = [('PassingYds', 4000, 'threw for 4,000 yards in a season'), ('PassingTD', 30, 'threw 30 touchdown passes in a season'),
         ('Int', 20, 'threw 20 interceptions in a season'), ('RushingYds', 1000, 'ran for 1,000 yards in a season'),
         ('RushingTD', 15, 'ran for 15 touchdowns in a season'), ('ReceivingYds', 1000, 'had a 1,000-yard receiving season'),
         ('Rec', 100, 'caught 100 passes in a season'), ('ReceivingTD', 12, 'caught 12 touchdowns in a season')]
for _, _, l in RULES: assert l in lab, l
GRP = {'QB': 'QB', 'RB': 'RB', 'FB': 'RB', 'HB': 'RB', 'WR': 'WR', 'TE': 'TE'}
def yrs(p):
    m = re.findall(r'\d{4}', str(p[1])); return (int(m[0]), int(m[-1])) if m else None
idx = collections.defaultdict(list)
for i, p in enumerate(P):
    if str(p[1]).startswith('College') or not yrs(p): continue
    for n in [p[0]] + (p[5].split(' / ') if len(p) > 5 and isinstance(p[5], str) and p[5] else []): idx[nz(n)].append(i)
n = 0; log = []; skip = collections.Counter()
for y in range(1970, 1999):
    f = f'{CACHE}/{y}.csv'
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        urllib.request.urlretrieve(f'https://raw.githubusercontent.com/fantasydatapros/data/master/yearly/{y}.csv', f)
    seen = set()
    rows = list(csv.reader(open(f, encoding='utf-8')))
    h = rows[0]; col = {k: h.index(k) for k in ['Player', 'Pos', 'PassingYds', 'PassingTD', 'Int', 'RushingYds', 'RushingTD', 'ReceivingYds', 'Rec', 'ReceivingTD']}
    for r in rows[1:]:
        name = re.sub(r'[*+]', '', r[col['Player']]).strip()
        if (name, r[col['Pos']]) in seen: continue
        seen.add((name, r[col['Pos']]))
        hits = [lab_ for k, v, lab_ in RULES if r[col[k]] and float(r[col[k]]) >= v]
        if not hits: continue
        cand = [i for i in dict.fromkeys(idx.get(nz(name), [])) if yrs(P[i])[0] <= y <= yrs(P[i])[1]]
        if len(cand) > 1: cand = [i for i in cand if GRP.get(P[i][2]) == GRP.get(r[col['Pos']], r[col['Pos']])] or cand
        if len(cand) != 1: skip[name] += 1; continue
        p = P[cand[0]]
        for l in hits:
            if lab[l] not in p[4]: p[4].append(lab[l]); p[4].sort(); n += 1; log.append(f'{p[0]} ({p[1]}) | {y} | {l}')
print(n, 'answers added;', len(skip), 'names not matched:', ', '.join(list(skip)[:40]))
open('/tmp/nfl_seasons.log', 'w').write('\n'.join(log))
if not dry: open(f'{repo}/data/football.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

"""Adds college head coaches to football's "played for coach X" questions (Connor 2026-12-20: Ezekiel Elliott played for
Urban Meyer at Ohio State). Coach stints: coaches/college_football.txt.
2004 on: college rosters (sportsdataverse cfbfastR-data, from ESPN) say which seasons a player was on the team.
Before that, a drafted player who went to one college counts when the coach was there in either of the two seasons before the draft;
an undrafted one only when the coach led his school for all four seasons before he reached the NFL.
Usage: python3 college_coaches.py <repo> [--dry]   (downloads rosters into $CACHE/cfb)"""
import csv, json, os, re, sys, urllib.request, collections
sys.path.insert(0, os.path.dirname(__file__)); from src import norm
repo = sys.argv[1]; dry = '--dry' in sys.argv
CACHE = os.path.join(os.environ.get('CACHE', '/tmp/hoc-verify'), 'cfb'); os.makedirs(CACHE, exist_ok=True)
ROSTER_TEAM = {'Grambling': ['Grambling', 'Grambling State'], "Hawai'i": ['Hawaii'], 'Pittsburgh': ['Pitt']}
GAME_ALIAS = {'Grambling State': ['Grambling State', 'Grambling']}
d = json.load(open(f'{repo}/data/football.json')); C = d['cats']; P = d['players']
lab = {l: i for i, (t, l) in enumerate(C)}
stints = collections.defaultdict(list)   # school -> [(coach, y0, y1)]
for l in open(os.path.join(os.path.dirname(__file__), 'coaches/college_football.txt')):
    if l.startswith('#') or not l.strip(): continue
    c, s, y = [x.strip() for x in l.split('|')]; a, b = map(int, y.split('-'))
    for s2 in GAME_ALIAS.get(s, [s]): stints[s2].append((c, a, b))
def coach_cat(c):
    l = f'played for coach {c}'
    if l not in lab: C.append(['coach', l]); lab[l] = len(C) - 1
    return lab[l]
def yrs(p):
    m = re.findall(r'\d{4}', str(p[1])); return (int(m[0]), int(m[-1])) if m else None
# rosters: (norm name, game school) -> seasons
seen = collections.defaultdict(set)
for y in range(2004, 2027):
    f = os.path.join(CACHE, f'r{y}.csv')
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        urllib.request.urlretrieve(f'https://raw.githubusercontent.com/sportsdataverse/cfbfastR-data/main/rosters/csv/cfb_rosters_{y}.csv', f)
    for r in csv.DictReader(open(f, encoding='utf-8')):
        for sch in ROSTER_TEAM.get(r['team'], [r['team']]):
            seen[(norm(r['first_name'] + ' ' + r['last_name']), sch)].add(int(r['season']))
adds = collections.Counter(); n = 0; log = []
for p in P:
    cols = [C[c][1][8:] for c in p[4] if C[c][0] == 'col' and C[c][1].startswith('went to ')]
    if not cols: continue
    y = yrs(p)
    if not y: continue
    college = str(p[1]).startswith('College')
    dy = [int(C[c][1][-4:]) for c in p[4] if C[c][0] == 'dyear']
    nfl0 = dy[0] if dy else (None if college else y[0])
    names = [p[0]] + (p[5].split(' / ') if len(p) > 5 and isinstance(p[5], str) and p[5] else [])
    for sch in cols:
        if sch not in stints: continue
        ss = set()
        for nm in names: ss |= seen.get((norm(nm), sch), set())
        if nfl0: ss = {s for s in ss if nfl0 - 6 <= s < nfl0 + 1}   # same-name guard: last 6 seasons before the pros
        if college: ss = {s for s in ss if s >= 2022}   # current college players: recent seasons only
        if college and not ss: continue
        for coach, a, b in stints[sch]:
            ok = any(a <= s <= b for s in ss)
            if not ok and not ss and nfl0 and nfl0 <= 2008 and len(cols) == 1:
                # no roster: he was surely there the season before the draft and the one before that (Connor 2026-12-28: Bernie Kosar, drafted
                # 1985, played for Howard Schnellenberger in 1983). Without a draft year his first NFL season may be late, so all four years.
                ok = any(a <= s <= b for s in (nfl0 - 1, nfl0 - 2)) if dy else a <= nfl0 - 4 and nfl0 - 1 <= b
            if ok:
                ci = coach_cat(coach)
                if ci not in p[4]: p[4].append(ci); p[4].sort(); adds[coach] += 1; n += 1; log.append(f'{p[0]} ({p[1]}) | {sch} | {coach}')
print(n, 'answers added for', len(adds), 'coaches'); print(adds.most_common(15))
open('/tmp/college_coaches.log', 'w').write('\n'.join(log))
if not dry: open(f'{repo}/data/football.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

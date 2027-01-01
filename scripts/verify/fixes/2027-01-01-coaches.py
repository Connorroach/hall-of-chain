"""Takes out "played for coach X" answers that came from a pro spring-league or NFL team sharing a college's city or state (Jeff Fisher's Michigan Panthers
counted for Michigan Wolverines, Wade Phillips's Houston Roughnecks for Houston Cougars, Todd Haley's Memphis Showboats, ...). A player keeps the coach
if a real college or NFL job also fits him. Run after assistant_coaches.py (which no longer adds them) and before nfl_facts.py.
Usage: python3 scripts/verify/fixes/2027-01-01-coaches.py <repo>"""
import json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(here, '..', 'assistant_coaches.py'); src = open(f).read()
repo = sys.argv[1]; g = {'__file__': f, '__name__': 'x'}; exec(compile(src[:src.index('adds = collections')], f, 'exec'), g)   # rosters, names and team matching
P, C, lab, norm, gcol = g['P'], g['C'], g['lab'], g['norm'], g['gcol']
rows = [[x.strip() for x in l.split(' | ')] for l in open(os.path.join(here, '..', 'coaches/stints_football.txt'), encoding='utf-8') if l.strip() and l[0] != '#']
pro = g['PRO']
def anycol(a, k):
    g['PRO'] = re.compile('$^'); r = g['college'](a, k); g['PRO'] = pro; return r
ss = lambda p, sch: {s for n in g['names'](p) for s in g['seen'].get((norm(n), sch), ())}
n = 0; seen = {}
for c, a, k, ys, role in rows:
    if not (pro.search(a) or pro.search(k)): continue
    sch = anycol(a, k); ci = lab.get(f'played for coach {c}')
    if not sch or ci is None: continue
    y0, y1 = map(int, ys.split('-')); mine = [r for r in rows if r[0] == c]
    def real(p):
        for _, a2, k2, ys2, _ in mine:
            b0, b1 = map(int, ys2.split('-')); nk = g['nfl_team'](a2, k2)
            if nk and any(norm(x) in g['onteam'].get((nk, y), ()) for x in g['names'](p) for y in range(b0, b1 + 1)): return True
            s2 = None if nk else g['college'](a2, k2)
            if s2 and gcol[s2] in p[4] and (b0 < 2004 or any(b0 <= s <= b1 for s in ss(p, s2))): return True
    for p in P:
        if ci in p[4] and gcol[sch] in p[4] and any(y0 <= s <= y1 for s in ss(p, sch)) and not real(p): p[4].remove(ci); n += 1; seen.setdefault((c, sch), []).append(p[0])
for k, v in seen.items(): print(k, len(v), v[:6])
open(f'{repo}/data/football.json', 'w').write(json.dumps(g['d'], separators=(',', ':'), ensure_ascii=False)); print(n, 'answers removed')

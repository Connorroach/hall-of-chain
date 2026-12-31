"""Basketball fixes from the 2026-12-31 audit. Every change is in the two lists next to this file, with its source:
 2026-12-31-basketball-audit.csv       draft facts (a pick by the SuperSonics, Royals, Bullets... also counts for today's team, the 2025 and 2026 drafts, undrafted
                                       players), New Orleans Hornets years for the Pelicans, fathers, jersey numbers, renamed teams counted twice
 2026-12-31-basketball-audit-aba.csv   ABA years with the four teams that joined the NBA (Julius Erving's Nets)
Then brings "played for both", position + team and college + team in line with the team questions. Safe to re-run; positions never move. Set the SP size afterwards.
Rules: "drafted by" is still the team that made the pick, never a draft-night trade partner. The 1947-54 Baltimore Bullets are not the Wizards, and
Charlotte's own 1988-2002 players do not count for the Pelicans.
Usage: python3 2026-12-31-basketball-audit.py <repo> [--no-aba]"""
import collections, csv, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', '..'))
from extra_cats import POS
f = f'{sys.argv[1]}/data/basketball.json'; d = json.load(open(f, encoding='utf-8')); C, P = d['cats'], d['players']
for l in ('was drafted in 2025', 'was drafted in 2026'):   # new categories go at the end
    if ['dyear', l] not in C: C.append(['dyear', l])
lab = {l: i for i, (_, l) in enumerate(C)}; n = collections.Counter()
def put(p, l, on):
    i = lab[l]
    if on and i not in p[4]: p[4] = sorted(p[4] + [i]); n['+ ' + C[i][0]] += 1
    if not on and i in p[4]: p[4].remove(i); n['- ' + C[i][0]] += 1
for part in [''] + ([] if '--no-aba' in sys.argv else ['-aba']):
    for r in csv.DictReader(open(f'{here}/2026-12-31-basketball-audit{part}.csv', encoding='utf-8')):
        p = P[int(r['position'])]; assert p[0] == r['name'], (p[0], r['name'])
        put(p, r['category'], r['change'] == '+')
two = []
for t, l in C:
    m = re.match(r'played for both the (.+) and the (.+)$', l)
    if m: two.append((l, None, *('played for the ' + x for x in m.groups())))
    elif t == 'colteam': two.append((l, None, *re.match(r'(went to .+) and (played for the .+)$', l).groups()))
    elif t == 'posteam': two.append((l, *next((k, 'played for ' + l[len(v) + 1:], 'played for ' + l[len(v) + 1:]) for k, v in POS['basketball'].items() if l.startswith(v + ' the '))))
for p in P:
    have = set(p[4])
    for l, pos, a, b in two:
        if lab[a] in have and lab[b] in have and pos in (None, p[2]): put(p, l, True)
json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(sum(n.values()), dict(n))

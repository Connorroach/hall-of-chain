"""Sorts films into the questions in spec.py and writes facts.txt (question, then its films), which apply.py puts into data/movies.json.
Usage: python3 build.py <repo> <folder with the Wikidata CSVs> [--show]"""
import csv, json, os, re, sys, unicodedata
from collections import defaultdict
repo, src = sys.argv[1:3]; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
from spec import Q, NEED, OUT, SAME_NAME
assert not (set(NEED) | set(OUT)) - {x[0] for x in Q}
def nz(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')).strip()
def key(s): return re.sub(r'^(the|a|an) ', '', nz(s))
D = json.load(open(f'{repo}/data/movies.json')); C, P = D['cats'], D['players']
M = json.load(open(f'{src}/map.json')); L = json.load(open(f'{src}/labels.json')); SL = json.load(open(f'{src}/sl.json'))
of = defaultdict(list)
for i, v in M.items(): of[v[0]].append(int(i))
fame = lambda i: SL.get(M[str(i)][0], 0) if str(i) in M else 0
V = {}
for k, f in dict(set='P840', gen='P136', about='P921', when='P2408', won='P166', music='P86', char='P674', by='author').items():
    d = V[k] = defaultdict(set)
    for r in csv.DictReader(open(f'{src}/{f}.csv')):
        for i in of.get(r['f'].rsplit('/', 1)[1], []): d[L.get(r['x'].rsplit('/', 1)[1])].add(i)
V['based'] = defaultdict(set)
for f, _, t in json.load(open(f'{src}/based.json')): V['based'][t].update(of.get(f, []))
num = lambda f, c: {i: float(r[c]) for r in csv.DictReader(open(f'{src}/{f}.csv')) if r[c][:4] != 'http' for i in of.get(r['f'].rsplit('/', 1)[1], [])}
gross, dur = num('P2142', 'x'), num('P2047', 'lo')
ix = defaultdict(list)
for i, p in enumerate(P):
    for n in {key(p[0]), *(key(a) for a in (p[5].split(' / ') if len(p) > 5 and p[5] else []))}: ix[n].append(i)
def find(t, what, label):
    m = re.match(r"(.*)'(\d\d)$", t.strip()); n, yy = (m.group(1), m.group(2)) if m else (t.strip(), None)
    c = [i for i in ix.get(key(n), []) if not yy or P[i][1][2:4] == yy]
    exact = [i for i in c if nz(P[i][0]) == nz(n)]; c = exact or c   # "The Heat" is not "Heat"
    if what == 'add' and len(c) > 1:   # remakes tell the same story, so they all count, unless they only share a title
        c = [i for i in c if P[i][0] + "'" + P[i][1][2:4] not in SAME_NAME]
        if len(c) > 1: amb.append(f'{label[:30]}: ' + ', '.join(P[i][0] + "'" + P[i][1][2:4] for i in c))
    return c
amb, out, miss = [], [], 0
serc = {c[1]: i for i, c in enumerate(C)}
for label, typ, s, add, drop in Q:
    got = set(); auto = set()
    for k, vals in s.items():
        for v in vals:
            if k == 'ser':
                full = [i for l, i in serc.items() if l in ('is part of ' + v, 'is part of the ' + v)] or [i for l, i in serc.items() if v in l]
                assert full, v
                got |= {i for i, p in enumerate(P) if full[0] in p[4]}
            elif k == 'word': got |= {i for i, p in enumerate(P) if v.lower() in nz(p[0]).split()}
            elif k == 'gross': auto |= {i for i, x in gross.items() if v <= x < 4e9}
            elif k == 'dur': auto |= {i for i, x in dur.items() if v <= x < 400}
            else: auto |= V[k].get(v, set())
    hand = set()
    for t in filter(None, add.split('|')):
        f = find(t, 'add', label); hand.update(f); miss += not f
    cut = {i for t in filter(None, drop.split('|')) if not t.endswith('x') for i in find(t, 'drop', label)}
    if label in NEED: auto = {i for i in auto if all(serc[c] in P[i][4] for c in NEED[label])}
    wrong = {nz(t.rstrip('x')) for t in OUT.get(label, '').split('|')}; auto = {i for i in auto if nz(P[i][0]) not in wrong and nz(P[i][0] + ' ' + P[i][1][2:4]) not in {w for w in wrong}}
    allm = (got | auto | hand) - cut
    out.append((label, typ, sorted(allm)))
    if '--show' in sys.argv:
        only = sorted(auto - hand - got - cut, key=lambda i: -fame(i))
        print(f'\n## {label} [{typ}] {len(allm)} (known {sum(P[i][3] for i in allm)}) | from Wikidata only {len(only)}: ' + ' | '.join(P[i][0] + "'" + P[i][1][2:4] for i in only[:70]))
with open(f'{here}/facts.txt', 'w') as f:
    f.write('# question TAB type, then its films (title TAB year). Made by build.py; apply.py puts them into data/movies.json\n')
    for label, typ, m in out:
        f.write(f'\n= {label}\t{typ}\n'); f.writelines(f'{P[i][0]}\t{P[i][1]}\n' for i in m)
print('\nSEVERAL VERSIONS COUNT', len(amb), *amb, sep='\n'); print('hand titles not in the data:', miss)

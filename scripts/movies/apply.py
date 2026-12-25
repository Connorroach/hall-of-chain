"""Adds new_films.json and facts.txt to data/movies.json. Adds only, never moves or removes anything; safe to run again.
Usage: python3 apply.py <repo> [--films]   (--films = only the films, before build.py sorts them into the questions)"""
import json, os, re, sys, unicodedata
repo = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__))
def nz(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')).strip()
D = json.load(open(f'{repo}/data/movies.json')); C, P = D['cats'], D['players']; lab = {c[1]: i for i, c in enumerate(C)}
D.setdefault('p0', len(P))   # films from here on only show from MOVIE_DAY (index.html)
def add(p, l):
    i = lab.get(l)
    if i is not None and i not in p[4]: p[4].append(i); p[4].sort(); return 1
    return 0
ix = {(p[0], p[1]): p for p in P}; n = 0
for t, y, d, k, f, *_ in json.load(open(f'{here}/new_films.json')):
    if (t, y) in ix: continue
    p = [t, y, 'Dir. ' + d if d else '', k, []]
    for l in f: add(p, l)
    add(p, f'came out in the {int(y) // 10 * 10}s'); add(p, 'came out in ' + y)
    m = re.sub(r'^(The|A|An) ', '', t); add(p, f'has a title starting with {nz(m)[:1].upper()} (ignoring The, A or An)')
    if t.startswith('The '): add(p, 'has a title starting with "The"')
    if ':' in t: add(p, 'has a colon in the title (like Mission: Impossible)')
    if len(t.split()) == 1: add(p, 'has a one-word title')
    if re.search(r'\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|twenty|thirty|forty|fifty|hundred|thousand|million)\b', t.lower()): add(p, 'has a number in the title')
    for l in lab:
        q = re.match(r'has "(\w+)" in the title', l)
        if q and q.group(1).lower() in nz(t).split(): add(p, l)
    P.append(p); ix[(t, y)] = p; n += 1
a = 0
if '--films' not in sys.argv:
    cur = None
    for line in open(f'{here}/facts.txt', encoding='utf8').read().split('\n'):
        if not line or line[0] == '#' and '\t' not in line or line.startswith('# question'): continue
        if line.startswith('= '):
            cur, typ = line[2:].split('\t')
            if cur not in lab: lab[cur] = len(C); C.append([typ, cur])
            continue
        a += add(ix[tuple(line.split('\t'))], cur)
open(f'{repo}/data/movies.json', 'w').write(json.dumps(D, separators=(',', ':'), ensure_ascii=False))
print('films added', n, '| facts added', a, '| bytes', os.path.getsize(f'{repo}/data/movies.json'))

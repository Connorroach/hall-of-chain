"""Merge players listed twice under the exact same name (same position, same college, touching career years), e.g.
Alex Smith 2005-2015 + Alex Smith 2016. Keeps one entry with every fact from both. Usage: python3 merge_dupes.py <repo> <sport> [--dry] [--nick]
--nick also merges nickname spellings (Mike/Michael Vick, Matt/Matthew Judon): same last name, same position, touching years,
and the same college, or one side is a short fragment (2 seasons or less) with no college. The other spelling stays as an alias."""
import json, re, sys, collections
repo, sp = sys.argv[1:3]; dry = '--dry' in sys.argv; nick = '--nick' in sys.argv
d = json.load(open(f'{repo}/data/{sp}.json')); C = d['cats']; P = d['players']
lab = {l: i for i, (t, l) in enumerate(C)}
def yrs(p):
    m = re.findall(r'\d{4}', str(p[1])); return (int(m[0]), int(m[-1])) if m else None
col = lambda p: {i for i in p[4] if C[i][0] == 'col'}
par = list(range(len(P)))
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
g = collections.defaultdict(list)
NICK = {'mike': 'michael', 'chris': 'christopher', 'matt': 'matthew', 'dave': 'david', 'steve': 'steven', 'stephen': 'steven', 'tom': 'thomas', 'tommy': 'thomas',
        'bob': 'robert', 'rob': 'robert', 'bobby': 'robert', 'bill': 'william', 'will': 'william', 'billy': 'william', 'willie': 'william', 'jim': 'james', 'jimmy': 'james',
        'joe': 'joseph', 'dan': 'daniel', 'danny': 'daniel', 'tony': 'anthony', 'andy': 'andrew', 'nick': 'nicholas', 'pat': 'patrick', 'ron': 'ronald', 'ronnie': 'ronald',
        'ken': 'kenneth', 'kenny': 'kenneth', 'greg': 'gregory', 'jeff': 'jeffrey', 'jon': 'jonathan', 'josh': 'joshua', 'zach': 'zachary', 'alex': 'alexander',
        'ben': 'benjamin', 'sam': 'samuel', 'rick': 'richard', 'rich': 'richard', 'ed': 'edward', 'eddie': 'edward', 'charlie': 'charles', 'chuck': 'charles',
        'tim': 'timothy', 'johnny': 'john', 'nate': 'nathan', 'jake': 'jacob', 'phil': 'phillip', 'philip': 'phillip', 'reggie': 'reginald', 'pete': 'peter'}
def key(n):
    w = re.sub(r"[^a-z ]", '', n.lower().replace('.', '')).split()
    if not nick or len(w) < 2: return n
    return (NICK.get(w[0], w[0]), ' '.join(w[1:]))
for i, p in enumerate(P):
    if not str(p[1]).startswith('College') and yrs(p): g[key(p[0])].append(i)
def short(p): y = yrs(p); return y[1] - y[0] <= 1
def same_col(a, b):
    if col(a) and col(a) == col(b): return True
    if nick and a[0] != b[0] and col(a) & col(b): return True
    return nick and a[0] != b[0] and ((not col(a) and short(a)) or (not col(b) and short(b)))
for ix in g.values():
    for a in ix:
        for b in ix:
            if a < b and P[a][2] == P[b][2] and same_col(P[a], P[b]):
                ya, yb = yrs(P[a]), yrs(P[b])
                if ya[0] <= yb[1] + 1 and yb[0] <= ya[1] + 1: par[f(a)] = f(b)
grp = collections.defaultdict(list)
for i in range(len(P)): grp[f(i)].append(i)
teamcat = {m.group(1): i for i, c in enumerate(C) if c[0] == 'team' for m in [re.match(r'played for the (.+)$', c[1])] if m}
combo = [(i, teamcat[m.group(1)], teamcat[m.group(2)]) for i, c in enumerate(C) for m in [re.match(r'played for both the (.+) and the (.+)$', c[1])] if m and m.group(1) in teamcat and m.group(2) in teamcat]
journ = [(i, int(m.group(1))) for i, c in enumerate(C) if c[0] == 'journey' for m in [re.match(r'played for (\d+) or more teams', c[1])] if m]
one = [i for i, c in enumerate(C) if c[0] == 'oneteam']
drop = set(); n = 0
for ix in grp.values():
    if len(ix) < 2: continue
    ix.sort(key=lambda i: (-P[i][3], -(yrs(P[i])[1] - yrs(P[i])[0]), -len(P[i][4]))); keep = P[ix[0]]
    al = [a for i in ix for a in ([P[i][0]] + (P[i][5].split(' / ') if len(P[i]) > 5 and isinstance(P[i][5], str) and P[i][5] else [])) if a != keep[0]]
    if al:
        while len(keep) < 6: keep.append('')
        keep[5] = ' / '.join(dict.fromkeys(al))
    y0 = min(yrs(P[i])[0] for i in ix); y1 = max(yrs(P[i])[1] for i in ix)
    print('merge', keep[0], ' + '.join(P[i][1] for i in ix), '->', f'{y0}–{y1}' if y0 != y1 else y0)
    keep[1] = str(y0) if y0 == y1 else f'{y0}–{y1}'; keep[3] = max(P[i][3] for i in ix)
    keep[4] = sorted(set().union(*[set(P[i][4]) for i in ix]))
    teams = {t for t in keep[4] if C[t][0] == 'team'}
    for ci, t1, t2 in combo:
        if t1 in teams and t2 in teams and ci not in keep[4]: keep[4].append(ci)
    for ci, k in journ:
        if len(teams) >= k and ci not in keep[4]: keep[4].append(ci)
    if len(teams) > 1: keep[4] = [c for c in keep[4] if c not in one]
    keep[4].sort(); drop |= set(ix[1:]); n += 1
d['players'] = [p for i, p in enumerate(P) if i not in drop]
print(n, 'players merged,', len(drop), 'duplicate entries removed')
if not dry: open(f'{repo}/data/{sp}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

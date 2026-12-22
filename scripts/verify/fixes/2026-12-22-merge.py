"""Structure fixes for the daily check of 2026-12-22/23. Never adds, removes or renames a category that `op` uses. Idempotent.
 music:   puts split band names back together (Earth + Wind & Fire, Tyler + The Creator...), merges artists listed twice,
          and gives each artist in a joint credit ("Drake, 2 Chainz & Kendrick Lamar") the collaborations of that credit.
 movies:  Se7en / Seven and Kraven the Hunter listed twice.
 animals: keeps the combined questions ("is a mammal that lives in deserts") in step with the simple ones they are made of.
Usage: python3 2026-12-22-merge.py <repo>"""
import json, re, sys
repo = sys.argv[1]
load = lambda s: json.load(open(f'{repo}/data/{s}.json'))
def save(s, d): open(f'{repo}/data/{s}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

def yrs(p): return [int(y) for y in re.findall(r'\d{4}', str(p[1]))]
def merge(P, keep, dups, name=None):
    alias = [a for p in [keep] + dups for a in [p[0]] + (p[5].split(' / ') if len(p) > 5 and p[5] else [])]
    y = sorted(y for p in [keep] + dups for y in yrs(p))
    keep[0] = name or keep[0]
    keep[1] = str(y[0]) if y[0] == y[-1] else f'{y[0]}–{y[-1]}'
    keep[3] = max(p[3] for p in [keep] + dups)
    alias = [a for a in dict.fromkeys(alias) if a != keep[0]]
    while len(keep) < 6: keep.append('')
    keep[5] = ' / '.join(alias)
    P[:] = [p for p in P if not any(p is q for q in dups)]

# ---- music
d = load('music'); P, C = d['players'], d['cats']; used = {l for v in d['op'].values() for l in v}
lab = {c[1]: i for i, c in enumerate(C)}; typ = [c[0] for c in C]
COL = 'has been on a Hot 100 song with '
def get(n): return next((p for p in P if p[0] == n), None)
def union(keep, dups, band):
    s = set(keep[4])
    for q in dups: s |= {c for c in q[4] if typ[c] not in ('letter', 'mword', 'oneword')}
    s.discard(lab['is a one-hit wonder (one top-10 hit and nothing else charted)'])
    for t in ('bdec', 'fyr'):   # only the earliest "first hit" stays
        v = sorted((c for c in s if typ[c] == t), key=lambda c: int(re.search(r'\d{4}', C[c][1]).group()))
        s -= set(v[1:])
    if band: s = {c for c in s if typ[c] not in ('feat', 'oneword')}   # they were only "featuring" themselves
    keep[4] = sorted(s)
BANDS = [('Earth, Wind & Fire', ['Earth', 'Wind & Fire', 'Wind & Fire with The Emotions'], 1),
         ('Crosby, Stills & Nash', ['Crosby', 'Stills', 'Stills & Nash', 'Nash & Young'], 1),
         ('Blood, Sweat & Tears', ['Blood', 'Sweat & Tears'], 1),
         ('Peter, Paul & Mary', ['Peter', 'Paul & Mary'], 1),
         ('Emerson, Lake & Palmer', ['Emerson', 'Lake & Palmer'], 1),
         ('Tyler, The Creator', ['Tyler', 'The Creator', 'Tyler, the Creator'], 0)]
for name, parts, amp in BANDS:
    ps = [p for p in map(get, parts) if p]
    if not ps or get(name): continue
    fam = [p for p in ps[1:]]
    union(ps[0], fam, True)
    if amp: ps[0][4] = sorted(set(ps[0][4]) | {lab['has an "&" in their name']})
    own = {lab[COL + x] for x in parts if COL + x in lab}   # nobody collaborates with themselves
    ps[0][4] = [c for c in ps[0][4] if c not in own]
    merge(P, ps[0], fam, name)
    print('band  ', name, '<-', ' + '.join(parts))
p = get('Crosby, Stills & Nash')
if p and 'CSNY' not in p[5]: p[5] += ' / Crosby, Stills, Nash & Young / CSNY'
p = get('The Emotions'); l = lab.get(COL + 'Earth')
if p and l is not None: p[4] = sorted(set(p[4]) | {l})   # Boogie Wonderland (1979)
p = get('Tyler, The Creator')
for g in ('is a rapper or hip-hop artist',): p[4] = sorted((set(p[4]) | {lab[g]}) - {lab['is a rock artist']})
for x in ('Earth',):
    l = lab.get(COL + x)
    if l is not None and COL + x not in used: C[l][1] = COL + 'Earth, Wind & Fire'; print('label ', C[l][1])
for keep, *dups in [('*NSYNC', "'N Sync"), ('Elton John', 'Elton John)'), ('G-Unit', 'G Unit'), ('GQ', 'G.Q.'), ('JAY-Z', 'Jay Z'), ('Jon B.', 'Jon B'),
                    ('K-Ci & JoJo', 'K-Ci And JoJo'), ('Lil Wayne', "Lil' Wayne"), ('Nat King Cole', 'Nat "King" Cole'), ('Ozzy Osbourne', 'Ozzy Osbourne)'),
                    ("Soulja Boy Tell'em", "Soulja Boy Tell 'em"), ('Tom Petty And The Heartbreakers', 'Tom Petty & The Heartbreakers'), ('Tony! Toni! Tone!', 'Tony Toni Tone')]:
    k = get(keep); q = [p for p in map(get, dups) if p]
    if not k or not q: continue
    if yrs(q[0])[0] < yrs(k)[0] and q[0][2] : k[2] = q[0][2] if len(q[0][4]) > len(k[4]) else k[2]
    a, b = lab.get(COL + keep), lab.get(COL + dups[0])
    union(k, q, False); merge(P, k, q); print('merge ', keep, '<-', dups[0])
    if a is not None and b is not None:
        for p in P:
            if (a in p[4]) != (b in p[4]): p[4] = sorted(set(p[4]) | {a, b})
JOINT = {'Barbra Streisand & Barry Gibb': 0, "Colby O'Donis & Kardinal Offishall": 0, 'Drake, 2 Chainz & Kendrick Lamar': 0, 'Eminem, 50 Cent': 0,
         'Gabito Ballesteros & Junior H': 0, 'Hailee Steinfeld & Alesso': 0, 'Koe Wetzel & Ella Langley': 0, 'Koe Wetzel & Jessie Murph': 0,
         'Metro Boomin, 21 Savage & Young Nudy': 0, 'Nicki Minaj & M.I.A.': 0, 'Pusha T, 2 Chainz': 0, 'Rema & Selena Gomez': 0, 'Styles & Jadakiss': 0,
         'Swedish House Mafia & The Weeknd': 0, "Trick Daddy & Lil' Boosie": 0, 'Young Dro & Gucci Mane': 0, 'Young Thug & M.I.A.': 0,
         '¥$: Kanye West & Ty Dolla $ign': 0, 'Phil Collins and Marilyn Martin': 0, 'Kenny Loggins with Steve Perry': 0, 'Dottie West with Kenny Rogers': 0,
         'Linda Martell & Shaboozey': 0, 'J Balvin & Willy William': 0}
for j in JOINT:
    q = get(j)
    if not q: continue
    parts = [x for x in map(get, re.split(r', | & | and | with ', j.replace('¥$: ', ''))) if x]
    col = {c for c in q[4] if typ[c] == 'collab'}
    for p in parts:
        own = {lab.get(COL + p[0])}
        new = (col | {lab[COL + o[0]] for o in parts if o is not p and COL + o[0] in lab}) - own - set(p[4])
        if new: p[4] = sorted(set(p[4]) | new); print('joint ', p[0], '|', '; '.join(C[c][1][len(COL):] for c in new))
save('music', d)

# ---- movies
d = load('movies'); P = d['players']
a = next((p for p in P if p[0] == 'Seven' and p[1] == '1995'), None); b = next((p for p in P if p[0] == 'Se7en' and p[1] == '1995'), None)
if a and b: a[4] = sorted(set(a[4]) | set(b[4])); merge(P, a, [b]); print('merge  Seven <- Se7en')
a = next((p for p in P if p[0] == 'Kraven the Hunter' and p[1] == '2024'), None); b = next((p for p in P if p[0] == 'Kraven the Hunter' and p[1] == '2023'), None)
if a and b:   # one film, released December 2024
    a[4] = sorted(set(a[4]) | {c for c in b[4] if d['cats'][c][1] != 'came out in 2023'}); merge(P, a, [b]); a[1] = '2024'; print('merge  Kraven the Hunter')
save('movies', d)

# ---- animals
d = load('animals'); P, C = d['players'], d['cats']; lab = {c[1]: i for i, c in enumerate(C)}
G = {'bird': 'is a bird', 'fish': 'is a fish', 'mammal': 'is a mammal', 'reptile': 'is a reptile', 'amphibian': 'is an amphibian', 'primate': 'is a primate', 'rodent': 'is a rodent',
     'bird of prey': 'is a bird of prey', 'hoofed mammal': 'is a hoofed mammal', 'marsupial': 'is a marsupial (carries its babies in a pouch)',
     'member of the cat family': 'is in the cat family', 'member of the weasel family': 'is in the weasel family'}
for l, i in list(lab.items()):
    m = re.match(r'is an? (.+?) (?:that )?(lives|native) (.+)$', l); need = None
    if m and m.group(1) in G:
        x = ('is native ' if m.group(2) == 'native' else 'lives ') + m.group(3)
        need = [G[m.group(1)], next((k for k in lab if k == x or k.startswith(x + ' (')), None)]
    m = re.match(r'is native to both (.+) and (.+)$', l)
    if m:
        f = lambda r: next((k for k in lab if k in ('is native to ' + r, 'is native to ' + r.replace('/', ' or ')) or (r == 'North America' and k == 'is native to North or Central America')), None)
        need = [f(m.group(1)), f(m.group(2))]
    if not need or None in need:
        if need: print('?', l, need)
        continue
    w = [lab[n] for n in need]
    for p in P:
        if i not in p[4] and all(c in p[4] for c in w): p[4] = sorted(p[4] + [i]); print('combo ', p[0], '|', l)
save('animals', d)

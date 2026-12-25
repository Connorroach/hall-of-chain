"""Football players split over two entries, or two players sharing one. Needs nflverse season rosters (roster_2002.csv ... roster_2026.csv):
Usage: python3 scripts/verify/fixes/2026-12-22-nfl-names.py <repo> <folder with roster_*.csv>     (safe to re-run; prints every change)
1. Same nflverse player id listed under two names (Josh Allen / Josh Hines-Allen, Darius / Shaquille Leonard, Riq / Tariq Woolen...):
   merged under the latest name, the other names stay as aliases. Only when the birth year agrees and neither entry is a mix of two people.
2. Four pairs of namesakes that shared an entry (Byron Murphy, Byron Young, David Long, DJ Turner) are separated.
The slot of a merged entry is filled with a current college player from the end of the list, so nobody else's position changes
(saved games point at players by position)."""
import collections, csv, glob, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from src import norm
repo, folder = sys.argv[1:3]; path = f'{repo}/data/football.json'
d = json.load(open(path)); C, P = d['cats'], d['players']; lab = {l: i for i, (t, l) in enumerate(C)}
born = lambda p: {int(C[c][1][-4:]) for c in p[4] if C[c][0] == 'born'}
yrs = lambda p: [int(x) for x in re.findall(r'\d{4}', p[1])]
span = lambda a, b: str(a) if a == b else f'{a}–{b}'

# ---- 2. separate namesakes: (entry, span) keeps everything but `out`; the namesake gets `labels`
SPLIT = [
 dict(find=('Byron Murphy', 'DB'), out=['was born in 2002', 'won a Super Bowl', 'played for coach Mike Macdonald', 'played for coach Klint Kubiak', 'went to Texas', 'was a first-round pick', 'was drafted by the Seahawks',
      'was drafted in 2024', 'is from Texas (hometown)', 'wore #91', 'played on the defensive line', 'has a II, III or IV after their name', 'played for the Seahawks'], also=['played at age 40 or older'],
      new=['Byron Murphy II', '2024–2026', 'DL', 1], more=['has a last name starting with M', 'played in the 2020s', 'shares the first name Byron', 'was a round 1 pick']),
 dict(find=('Byron Young', 'LB'), out=['was born in 2000', 'won a Super Bowl', 'played for coach Antonio Pierce', "played for coach Bill O'Brien", 'played for coach Doug Marrone', 'played for coach Josh McDaniels', 'played for coach Nick Saban',
      'played for coach Nick Sirianni', 'played for coach Vic Fangio', 'played for coach Steve Sarkisian', 'went to Alabama', 'was drafted by the Raiders', 'is from Mississippi (hometown)', 'won a college national title', 'wore #93', 'wore #94',
      'played on the defensive line', 'played for the Eagles', 'played for the Raiders', 'played for both the Eagles and the Rams', 'played at more than one college (JUCO counts)', 'played for coach Kliff Kingsbury'],
      new=['Byron Young', '2023–2026', 'DL', 1], more=['has a last name starting with Y', 'played in the 2020s', 'shares the first name Byron', 'was a round 3 pick', 'was drafted in 2023']),
]
for s in SPLIT:
    p = [p for p in P if p[0] == s['find'][0] and p[2] == s['find'][1] and len(born(p)) > 1]
    if len(p) != 1: print('already split:', s['find']); continue
    p = p[0]; have = {C[c][1] for c in p[4]}; miss = [l for l in s['out'] if l not in have]
    if miss: print('  not on the entry:', miss)
    out = {lab[l] for l in s['out'] if l in have}; p[4] = [c for c in p[4] if c not in out]
    q = s['new'] + [sorted(out | {lab[l] for l in s['more'] if l in lab and (l in have or l.startswith('was a round'))})]; P.append(q)
    print('split', p[0], p[1], '| kept', [C[c][1] for c in p[4]], '\n   new', q[:4], [C[c][1] for c in q[4]])
def strip(name, span_, pos, wrong):   # facts that belong to a namesake who already has his own entry
    for p in P:
        if (p[0], p[2]) == (name, pos) and p[1] == span_:
            gone = [l for l in wrong if lab.get(l) in p[4]]; p[4] = [c for c in p[4] if C[c][1] not in wrong]
            if gone: print('drop', p[0], p[1], pos, '|', gone)
strip('David Long', '2019–2026', 'DB', ['was born in 1996', 'went to West Virginia', 'was drafted by the Titans', 'is from Ohio (hometown)', 'wore #11', 'was a round 6 pick', 'played linebacker', 'played for coach Dana Holgorsen',
      'played for the Dolphins', 'played for both the Dolphins and the Lions', 'played for both the Dolphins and the Saints', 'played for both the Colts and the Dolphins', 'played defensive back for the Dolphins', 'played for coach Mike McDaniel', 'played for coach Mike Vrabel', 'played for coach Dan Campbell'])
strip('DJ Turner II', '2024–2026', 'DB', ['was born in 1997', 'played for coach Antonio Pierce', 'played for coach Chip Kelly', 'played for coach Joe Philbin', 'played for coach Josh McDaniels', 'played for coach Marvin Lewis',
      'played for coach Norv Turner', 'played for coach Pete Carroll', 'went to Maryland', 'went to Pitt', 'went undrafted', 'is from Maryland (hometown)', 'wore #19', 'played wide receiver', "is 5'9\" or shorter", 'played for the Raiders',
      'played at more than one college (JUCO counts)', 'played defensive back for the Raiders', 'played for coach Mike Locksley', 'played for coach Pat Narduzzi'])

# ---- 1. one person, two entries
G = {}
for f in sorted(glob.glob(f'{folder}/r*20*.csv')):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        if not r.get('gsis_id') or not r.get('full_name'): continue
        g = G.setdefault(r['gsis_id'], dict(names={}, born=set(), seas=set())); y = int(r['season']); g['names'][r['full_name']] = y; g['seas'].add(y)
        if r.get('birth_date'): g['born'].add(int(r['birth_date'][:4]))
idx = collections.defaultdict(list)
for i, p in enumerate(P):
    if not p[1].startswith('College'): idx[norm(p[0])].append(i)
who = collections.defaultdict(set); ent = {}
for gid, v in G.items():
    es = {i for n in v['names'] for i in idx.get(norm(n), []) if (not born(P[i]) or not v['born'] or born(P[i]) & v['born']) and yrs(P[i])[0] <= max(v['seas']) and yrs(P[i])[-1] >= min(v['seas'])}
    for i in es: who[i].add(gid)
    if len(es) > 1: ent[gid] = es
BEST = ['Brad Banta', 'Micheal Barrow', 'Tony Carter', 'Mike Cloud', 'Rich Coady', 'Rod Coleman', 'Bill Conaty', 'Jumbo Elliott', 'Lee Flowers', 'Matt Hatchette', 'Ed Jasper', 'Mike A. Jones', 'N. D. Kalu', 'Mo Lewis',
        'Monty Montgomery', 'Rich Owens', 'Ula Tuitele', 'Mookie Moore', 'Bertrand Berry', 'Reggie Swinton', 'Nick Harper', 'Snoop Minnis', 'Dante Hall', 'Stephen Neal', 'Jimmy Kleinsasser']   # shown under this name, not the latest one (2026-12-25)
SAMEPOS = {'Dante Hall', 'Stephen Neal', 'Jimmy Kleinsasser', 'Jon Condo', 'Zak Keasey'}   # same player id, listed at two positions (2026-12-25)
POSG = {'LB': 'F', 'DL': 'F', 'QB': 'Q'}   # edge rushers are listed both ways
holes = []
col = lambda p: {c for c in p[4] if C[c][0] == 'col'}
for gid, es in ent.items():
    es = [i for i in sorted(es) if i not in holes]
    if len(es) < 2 or any(len(who[i]) > 1 for i in es): continue
    grp = {POSG.get(P[i][2], P[i][2]) for i in es}
    if len(grp) > 1 and not SAMEPOS & {P[i][0] for i in es} and not set.intersection(*[col(P[i]) for i in es]): print('left alone (different positions):', [P[i][:3] for i in es]); continue
    es.sort(key=lambda i: (-P[i][3], -(yrs(P[i])[-1] - yrs(P[i])[0]), -len(P[i][4]))); k = P[es[0]]; rest = [P[i] for i in es[1:]]
    last = max([k] + rest, key=lambda p: (yrs(p)[-1], len(p[4]))); shown = next((p for p in [k] + rest if p[0] in BEST), last); name, pos = shown[0], last[2] if yrs(last)[-1] - yrs(last)[0] >= 1 else k[2]
    al = [a for p in [k] + rest for a in [p[0]] + (p[5].split(' / ') if len(p) > 5 and p[5] else [])]
    y = [y for p in [k] + rest for y in yrs(p)]; print('merge', ' + '.join(f'{p[0]} ({p[1]}, {p[2]})' for p in [k] + rest), '->', name, span(min(y), max(y)))
    drop = ('letter', 'word', 'first', 'suffix', 'hyph', 'allit'); keepname = {c for c in shown[4] if C[c][0] in drop}
    k[4] = sorted({c for p in [k] + rest for c in p[4] if C[c][0] not in drop} | keepname); k[0], k[1], k[2] = name, span(min(y), max(y)), pos; k[3] = max([k[3]] + [p[3] for p in rest] + [int(max(y) - min(y) >= 2)])
    al = [a for a in dict.fromkeys(al) if a != name]
    if al:
        while len(k) < 6: k.append('')
        k[5] = ' / '.join(al)
    ts = [C[c][1].replace('played for the ', '') for c in k[4] if C[c][0] == 'team']
    for a in ts:
        for b in ts:
            for l in (f'played for both the {a} and the {b}',):
                if l in lab and lab[l] not in k[4]: k[4].append(lab[l])
    n = len(ts) - ('Oilers' in ts and 'Titans' in ts)
    for m in (3, 8):
        if n >= m and lab[f'played for {m} or more teams'] not in k[4]: k[4].append(lab[f'played for {m} or more teams'])
    if n > 1: k[4] = [c for c in k[4] if C[c][0] != 'oneteam']
    k[4].sort(); holes += es[1:]
if not all(p[1].startswith('College') or i >= 0 for i, p in enumerate(P)): sys.exit('unexpected list')
for h in sorted(holes):
    j = len(P) - 1
    while not P[j][1].startswith('College'): j -= 1
    P[h] = P.pop(j)
print(len(holes), 'duplicate entries merged')
json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))

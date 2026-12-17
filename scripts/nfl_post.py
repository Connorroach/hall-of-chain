"""Run after nfl.py: python3 nfl_post.py football.json kaggle_nfl_players.csv
1) extra colleges + transfer flag from ESPN college rosters (2004+)
2) alternate names from the Kaggle list (nicknames like O.J. Atogwe, Josh Brent) stored as players[i][5]
3) per-sport example in the alliteration label"""
import json, re, glob, sys, collections, unicodedata, csv
import pandas as pd
path, kpath = sys.argv[1], sys.argv[2]
nn = lambda x: re.sub(r'[^a-z]', '', str(x).lower())
def kn(x):
    x = unicodedata.normalize('NFKD', str(x)).encode('ascii', 'ignore').decode().lower()
    x = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b', '', x); return re.sub(r'[^a-z]', '', x)
D = json.load(open(path)); cats = D['cats']
ti = [i for i, c in enumerate(cats) if c[0] == 'transfer'][0]
colidx = {c[1][len('went to '):]: i for i, c in enumerate(cats) if c[0] == 'col' and c[1].startswith('went to ')}
cfb = pd.concat([pd.read_csv(f, usecols=['athlete_id', 'first_name', 'last_name', 'team', 'season'], low_memory=False) for f in sorted(glob.glob('/root/data/cfb/r_*.csv'))])
cfb['athlete_id'] = pd.to_numeric(cfb.athlete_id, errors='coerce').astype('Int64').astype(str)
BY = collections.defaultdict(set); TEAMS = collections.defaultdict(set)
for r in cfb.itertuples():
    BY[(nn(str(r.first_name) + str(r.last_name)), nn(r.team))].add(r.athlete_id); TEAMS[r.athlete_id].add(r.team)
SEAS = collections.defaultdict(set)
for r in cfb.itertuples(): SEAS[r.athlete_id].add(int(r.season))
for p in D['players']:
    cs = set(p[4]); mycols = [cats[c][1][8:] for c in cs if cats[c][0] == 'col']
    eids = set()
    y0 = int(str(p[1]).split('–')[0])  # college seasons must come right before the NFL debut (no namesakes from other eras)
    for col in mycols: eids |= {e for e in BY.get((nn(p[0]), nn(col)), set()) if y0 - 6 <= max(SEAS[e]) <= y0}
    eids.discard('<NA>')
    teams = set().union(*[TEAMS[e] for e in eids]) if eids else set()
    for t in teams:
        if t in colidx: cs.add(colidx[t])
    if len({cats[c][1][8:] for c in cs if cats[c][0] == 'col'} | teams) >= 2: cs.add(ti)
    p[4] = sorted(cs)
print('transfers', sum(1 for p in D['players'] if ti in p[4]))
# merge spelling variants of one person (Devon / De'Von Achane): same letters, different punctuation, careers overlap
groups = collections.defaultdict(list)
for i, p in enumerate(D['players']): groups[kn(p[0])].append(i)
drop = set()
for k, ix in groups.items():
    if len(ix) < 2 or len({D['players'][i][0].lower() for i in ix}) < 2: continue
    ix.sort(key=lambda i: (-D['players'][i][3], -len(D['players'][i][4])))
    keep = D['players'][ix[0]]; a0, a1 = int(keep[1].split('–')[0]), int(keep[1].split('–')[-1])
    for i in ix[1:]:
        q = D['players'][i]; b0, b1 = int(q[1].split('–')[0]), int(q[1].split('–')[-1])
        if q[0].lower() != keep[0].lower() and a0 <= b0 and b1 <= a1:
            keep[4] = sorted(set(keep[4]) | set(q[4])); drop.add(i)
D['players'] = [p for i, p in enumerate(D['players']) if i not in drop]
print('merged spelling variants', len(drop))
# alternate names
have = collections.defaultdict(list); bylast = collections.defaultdict(list)
for i, p in enumerate(D['players']):
    y0 = int(p[1].split('–')[0]); have[kn(p[0])].append(y0)
    toks = [t for t in p[0].split() if t.rstrip('.').upper() not in ('JR', 'SR', 'II', 'III', 'IV', 'V')]
    bylast[kn(toks[-1])].append((y0, i))
    for part in re.split(r'[-\s]', toks[-1]):
        if kn(part) != kn(toks[-1]) and len(kn(part)) > 2: bylast[kn(part)].append((y0, i))
NICK = [{'william','bill','billy','will','willie','willy'},{'robert','bob','bobby','rob','robbie','bert'},{'richard','dick','rich','richie','rick','ricky'},
 {'john','jack','johnny','johnnie','jackie'},{'edward','ed','eddie','ted','teddy','ned'},{'charles','chuck','charlie','chas'},{'james','jim','jimmy','jimmie','jamie'},
 {'anthony','tony'},{'henry','hank','harry'},{'joseph','joe','joey'},{'thomas','tom','tommy','tommie'},{'michael','mike','mickey'},{'daniel','dan','danny'},
 {'david','dave','davey'},{'kenneth','ken','kenny'},{'lawrence','larry'},{'raymond','ray'},{'ronald','ron','ronnie'},{'donald','don','donnie'},{'gerald','jerry','gerry'},
 {'francis','frank','frankie'},{'frederick','fred','freddie'},{'leonard','len','lenny','leo'},{'albert','al','bert'},{'alan','allen','al'},{'alexander','alex'},
 {'samuel','sam','sammy'},{'stephen','steven','steve'},{'timothy','tim'},{'walter','walt'},{'theodore','ted','teddy'},{'nathaniel','nate','nathan'},
 {'patrick','pat'},{'peter','pete'},{'gregory','greg'},{'jeffrey','jeff'},{'matthew','matt'},{'andrew','andy','drew'},{'christopher','chris'},{'joshua','josh'},
 {'zachary','zach','zack'},{'benjamin','ben','benny'},{'nicholas','nick'},{'eugene','gene'},{'harold','hal'},{'clarence','clancy'},{'louis','lou'},{'vincent','vince'},
 {'jonathan','jon'},{'douglas','doug'},{'phillip','philip','phil'},{'gerard','gerry','jerry'},{'cornelius','neil'},{'oshiomogho','oj'}]
def samefirst(a, b):
    a = kn(a.split()[0]); b = kn(b.split()[0])
    if not a or not b: return False
    if a == b or (len(min(a, b, key=len)) >= 2 and (a.startswith(b) or b.startswith(a))): return True
    if len(min(a, b, key=len)) >= 4 and (a in b or b in a): return True
    if a[0] == b[0] and len(a) >= 3 and len(b) >= 3 and a[:3] == b[:3]: return True
    return any(a in s and b in s for s in NICK)
na = 0
for r in csv.DictReader(open(kpath, encoding='utf-8', errors='replace')):
    nm = r['name'].strip().rstrip('+*').strip()
    if ' ' not in nm or not r['debut'].isdigit(): continue
    d0 = int(r['debut'])
    if any(abs(y - d0) <= 1 for y in have.get(kn(nm), [])): continue
    toks = [t for t in nm.split() if t.rstrip('.').upper() not in ('JR', 'SR', 'II', 'III', 'IV', 'V')]
    if not toks[0][:1].isupper(): continue  # cut-off names like "a Cravens"
    c = {i for y, i in bylast.get(kn(toks[-1]), []) if abs(y - d0) <= 1 and samefirst(nm, D['players'][i][0])}
    if len(c) == 1:
        i = c.pop(); p = D['players'][i]
        if len(p) < 6: p.append(nm); na += 1
print('alternate names', na)
for c in cats:
    if c[0] == 'allit' and '(like' not in c[1]: c[1] = c[1] + ' (like Kevin Kolb)'
json.dump(D, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)

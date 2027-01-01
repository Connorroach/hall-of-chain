"""Adds assistant/coordinator jobs to football's "played for coach X" (Connor 2026-12-20: assistants count for every coach).
Stints: coaches/stints_football.txt (from coach_stints.py, Wikipedia infoboxes).
NFL jobs: a player counts when nflverse rosters put him on that franchise in a season the coach was on its staff.
College jobs: 2004 on via cfbfastR rosters (like college_coaches.py); before 2004 a one-college player counts when the season before his NFL start is in the stint (or, if drafted, the one before that).
NFL players count only in weeks they were active (2002 on). Only adds answers, never removes. Usage: python3 assistant_coaches.py <repo> [--dry]"""
import csv, json, os, re, sys, urllib.request, collections
sys.path.insert(0, os.path.dirname(__file__)); from src import norm
_src = open(os.path.join(os.path.dirname(__file__), '..', 'nfl.py')).read()   # reuse nfl.py's nick() without running its build
exec(_src[_src.index('def nick('):_src.index('\nSB = ')])
repo = sys.argv[1]; dry = '--dry' in sys.argv
CACHE = os.environ.get('CACHE', '/tmp/hoc-verify'); os.makedirs(f'{CACHE}/nfl', exist_ok=True); os.makedirs(f'{CACHE}/cfb', exist_ok=True)
d = json.load(open(f'{repo}/data/football.json')); C = d['cats']; P = d['players']; lab = {l: i for i, (t, l) in enumerate(C)}
def yrs(p):
    m = re.findall(r'\d{4}', str(p[1])); return (int(m[0]), int(m[-1])) if m else None
names = lambda p: [p[0]] + ([a for a in p[5].split(' / ') if a] if len(p) > 5 and isinstance(p[5], str) else [])
byname = collections.defaultdict(list)
for i, p in enumerate(P):
    for n in names(p): byname[norm(n)].append(i)
# ---- NFL franchise names (Wikipedia text) -> game nickname, with the seasons that name was used
NFL = {}
for full, nk in [('Arizona Cardinals','Cardinals'),('Phoenix Cardinals','Cardinals'),('St. Louis Cardinals','Cardinals'),('Chicago Cardinals','Cardinals'),
    ('Atlanta Falcons','Falcons'),('Baltimore Ravens','Ravens'),('Baltimore Colts','Colts'),('Indianapolis Colts','Colts'),('Buffalo Bills','Bills'),
    ('Carolina Panthers','Panthers'),('Chicago Bears','Bears'),('Cincinnati Bengals','Bengals'),('Cleveland Browns','Browns'),('Dallas Cowboys','Cowboys'),
    ('Denver Broncos','Broncos'),('Detroit Lions','Lions'),('Green Bay Packers','Packers'),('Houston Texans','Texans'),('Houston Oilers','Oilers'),
    ('Tennessee Oilers','Titans'),('Tennessee Titans','Titans'),('Jacksonville Jaguars','Jaguars'),('Kansas City Chiefs','Chiefs'),('Dallas Texans','Chiefs'),
    ('Las Vegas Raiders','Raiders'),('Oakland Raiders','Raiders'),('Los Angeles Raiders','Raiders'),('Los Angeles Chargers','Chargers'),('San Diego Chargers','Chargers'),
    ('Los Angeles Rams','Rams'),('St. Louis Rams','Rams'),('Miami Dolphins','Dolphins'),('Minnesota Vikings','Vikings'),('New England Patriots','Patriots'),
    ('Boston Patriots','Patriots'),('New Orleans Saints','Saints'),('New York Giants','Giants'),('New York Jets','Jets'),('New York Titans','Jets'),
    ('Philadelphia Eagles','Eagles'),('Pittsburgh Steelers','Steelers'),('San Francisco 49ers','49ers'),('Seattle Seahawks','Seahawks'),
    ('Tampa Bay Buccaneers','Buccaneers'),('Washington Redskins','Washington Commanders'),('Washington Football Team','Washington Commanders'),
    ('Washington Commanders','Washington Commanders'),('Washington Football Team / Commanders','Washington Commanders'),('Washington Redskins / Football Team / Commanders','Washington Commanders')]:
    NFL[full.lower()] = nk
def nfl_team(label, link):
    for s in (link, label):
        s = re.sub(r'\s*\(.*', '', s).strip().lower()
        if s in NFL: return NFL[s]
    return None
# ---- rosters
def roster(y):
    # 2002 on: weekly rosters, only weeks the player was ACTIVE (same rule as the head-coach answers in nfl.py).
    # Before 2002: season rosters (they only list players who played).
    wk = y >= 2002; f = f'{CACHE}/nfl/{"w" if wk else "r"}{y}.csv'
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        urllib.request.urlretrieve(f'https://github.com/nflverse/nflverse-data/releases/download/weekly_rosters/roster_weekly_{y}.csv' if wk else
                                   f'https://github.com/nflverse/nflverse-data/releases/download/rosters/roster_{y}.csv', f)
    return (r for r in csv.DictReader(open(f, encoding='utf-8')) if not wk or r['status'] == 'ACT')
onteam = collections.defaultdict(set)   # (nick, season) -> norm names
for y in range(1920, 2027):
    for r in roster(y):
        nk = nick(r['team'], y)
        if nk: onteam[(nk, y)].add(norm(r['full_name']))
ROSTER_TEAM = {'Grambling': ['Grambling', 'Grambling State'], "Hawai'i": ['Hawaii'], 'Pittsburgh': ['Pitt']}   # roster name -> game name (as college_coaches.py)
seen = collections.defaultdict(set)     # (norm name, game school) -> seasons (2004+)
schools = set()
for y in range(2004, 2027):
    f = f'{CACHE}/cfb/r{y}.csv'
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        urllib.request.urlretrieve(f'https://raw.githubusercontent.com/sportsdataverse/cfbfastR-data/main/rosters/csv/cfb_rosters_{y}.csv', f)
    for r in csv.DictReader(open(f, encoding='utf-8')):
        for sch in ROSTER_TEAM.get(r['team'], [r['team']]):
            seen[(norm(r['first_name'] + ' ' + r['last_name']), sch)].add(int(r['season'])); schools.add(sch)
ALIAS = {'Miami (FL)': 'Miami', 'Pittsburgh': 'Pitt', "Hawai'i": 'Hawaii', 'USC Trojans': 'USC', 'Southern California': 'USC', 'Ole Miss Rebels': 'Ole Miss',
         'Mississippi': 'Ole Miss', 'Louisiana State': 'LSU', 'Brigham Young': 'BYU', 'Central Florida': 'UCF', 'Southern Methodist': 'SMU', 'Texas Christian': 'TCU',
         'NC State': 'NC State', 'North Carolina State': 'NC State', 'UConn': 'UConn', 'Connecticut': 'UConn', 'Massachusetts': 'UMass'}
gcol = {C[i][1][8:]: i for i in range(len(C)) if C[i][0] == 'col' and C[i][1].startswith('went to ')}
# Pro teams named after a college's city or state: the Washington Commanders are not the Washington Huskies, nor the USFL's Houston Gamblers the Cougars
PRO = re.compile(r'Commanders|Redskins|Washington Football Team|Roughnecks|Gamblers|Showboats|Michigan Panthers|Memphis Express|Arizona (Hotshots|Outlaws|Wranglers|Cardinals|Rattlers)|San Diego Fleet|'
                 r'Maulers|Tuskers|Redwoods|Mountain Lions|Destroyers|Barnstormers|Louisville Fire|Colorado Stampede|Lightning Bolts|Miami Seahawks|San Diego Chargers|Breakers|Stallions|Renegades|Defenders|Buffalo Bills|Houston (Oilers|Texans)|Cincinnati Bengals|Pittsburgh Steelers|USFL|UFL|XFL|AAF|WFL|NFL', re.I)
def college(label, link):
    if PRO.search(link) or PRO.search(label): return None
    for s in (label, link):
        s = re.sub(r'\s+football$', '', s.strip()); s = ALIAS.get(s, s)
        w = s.split()
        for k in range(len(w), 0, -1):
            t = ALIAS.get(' '.join(w[:k]), ' '.join(w[:k]))
            if t in gcol and t in schools: return t
    return None
def coach_cat(c):
    l = f'played for coach {c}'
    if l not in lab: C.append(['coach', l]); lab[l] = len(C) - 1
    return lab[l]
team_cat = {m.group(1): i for i, c in enumerate(C) if c[0] == 'team' for m in [re.match(r'played for the (.+)$', c[1])] if m}
adds = collections.Counter(); log = []; unk = collections.Counter()
for l in open(os.path.join(os.path.dirname(__file__), 'coaches/stints_football.txt'), encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    coach, label, link, ys, role = [x.strip() for x in l.split(' | ')]
    a, b = map(int, ys.split('-')); ci = None
    nk = nfl_team(label, link)
    if nk:
        tc = team_cat.get(nk)
        for y in range(a, b + 1):
            for nm in onteam.get((nk, y), ()):
                hit = [i for i in byname.get(nm, []) if yrs(P[i]) and yrs(P[i])[0] <= y <= yrs(P[i])[1] and not str(P[i][1]).startswith('College') and (tc is None or tc in P[i][4])]
                if len(hit) != 1: continue
                p = P[hit[0]]; ci = ci or coach_cat(coach)
                if ci not in p[4]: p[4].append(ci); p[4].sort(); adds[coach] += 1; log.append(f'{p[0]} | {nk} {y} | {coach} ({role})')
        continue
    sch = college(label, link)
    if not sch: unk[label] += 1; continue
    gi = gcol[sch]
    if a < 2004:
        # Before 2004 (no rosters; feedback #57, Desmond Howard / Lloyd Carr): a player who went to only this college
        # was surely on its team the season before he reached the NFL, so count him when that season is in the stint.
        for i, p in enumerate(P):
            if gi not in p[4] or str(p[1]).startswith('College'): continue
            if sum(1 for c in p[4] if C[c][0] == 'col') != 1: continue
            y = yrs(p); dy = [int(C[c][1][-4:]) for c in p[4] if C[c][0] == 'dyear']
            nfl0 = dy[0] if dy else (y[0] if y else None)
            if not nfl0 or not any(a <= q <= min(b, 2003) for q in ((nfl0 - 1, nfl0 - 2) if dy else (nfl0 - 1,))): continue   # drafted: the last two seasons are sure
            ci = ci or coach_cat(coach)
            if ci not in p[4]: p[4].append(ci); p[4].sort(); adds[coach] += 1; log.append(f'{p[0]} | {sch} {nfl0 - 1} (pre-2004) | {coach} ({role})')
    if b < 2004: continue
    for i, p in enumerate(P):
        if gi not in p[4]: continue
        y = yrs(p); college_now = str(p[1]).startswith('College')
        if not y and not college_now: continue
        dy = [int(C[c][1][-4:]) for c in p[4] if C[c][0] == 'dyear']
        nfl0 = dy[0] if dy else (None if college_now else y[0])
        ss = set()
        for nm in names(p): ss |= seen.get((norm(nm), sch), set())
        if nfl0: ss = {s for s in ss if nfl0 - 6 <= s < nfl0 + 1}
        if college_now: ss = {s for s in ss if (y[0] <= s <= y[1] if y and y[1] < 2026 else s >= 2022)}   # past college players: only their own seasons (namesakes)
        if any(a <= s <= b for s in ss):
            ci = ci or coach_cat(coach)
            if ci not in p[4]: p[4].append(ci); p[4].sort(); adds[coach] += 1; log.append(f'{p[0]} | {sch} {sorted(s for s in ss if a <= s <= b)} | {coach} ({role})')
print(sum(adds.values()), 'answers added for', len(adds), 'coaches'); print(adds.most_common(12))
print('teams not matched (high school, CFL, small colleges...):', unk.most_common(25))
open('/tmp/assistant_coaches.log', 'w').write('\n'.join(log))
if not dry: open(f'{repo}/data/football.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

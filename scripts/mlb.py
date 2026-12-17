import sys, glob
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pandas as pd
from collections import defaultdict
from common import Builder, colleges, bio_cats, rival_cats, dad_cats

L = '/root/data/pip/lahman/pylahman/data/'
rd = lambda t: pd.read_parquet(L + t + '.parquet')
people = rd('People'); app = rd('Appearances'); teams = rd('Teams'); cp = rd('CollegePlaying'); sch = rd('Schools')
aw = rd('AwardsPlayers'); asg = rd('AllstarFull'); hof = rd('HallOfFame')

# suffixes (Jr.) from the Chadwick register
reg = pd.concat([pd.read_csv(f, usecols=['key_bbref', 'name_suffix'], low_memory=False) for f in glob.glob('/root/data/mlb/people-*.csv')])
suffix = {r.key_bbref: r.name_suffix for r in reg.dropna().itertuples()}

MULTI = ['Red Sox', 'White Sox', 'Blue Jays']
FIX = {'Los Angeles Angels of Anaheim': 'Angels', 'California Angels': 'Angels', 'Anaheim Angels': 'Angels', 'Los Angeles Angels': 'Angels',
       'Tampa Bay Devil Rays': 'Rays', 'Florida Marlins': 'Marlins', 'Miami Marlins': 'Marlins', 'Cleveland Guardians': 'Guardians',
       'Montreal Expos': 'Expos', 'Washington Nationals': 'Nationals', 'Houston Colt .45\'s': 'Colt .45s', 'Athletics': 'Athletics',
       'Oakland Athletics': 'Athletics', 'Kansas City Athletics': 'Athletics', 'Philadelphia Athletics': 'Athletics', 'Sacramento Athletics': 'Athletics'}
def nick(name):
    if name in FIX: return FIX[name]
    for m in MULTI:
        if name.endswith(m): return m
    return name.split()[-1]
tname = {(r.yearID, r.teamID): nick(r.name) for r in teams.itertuples()}
ws = {(r.yearID, r.teamID) for r in teams.itertuples() if str(r.WSWin) == 'Y'}
schools = {r.schoolID: r.nameFull for r in sch.itertuples()}
col = defaultdict(list)
for r in cp.itertuples():
    for c in colleges(schools.get(r.schoolID)):
        if c not in col[r.playerID]: col[r.playerID].append(c)
AW = {'Most Valuable Player': ('mvp', 'won an MVP award'), 'Cy Young Award': ('cy', 'won a Cy Young Award'), 'Rookie of the Year': ('roy', 'won Rookie of the Year'),
      'Gold Glove': ('gg', 'won a Gold Glove'), 'Silver Slugger': ('ss', 'won a Silver Slugger'), 'Triple Crown': ('tc', 'won a Triple Crown'),
      'World Series MVP': ('wsmvp', 'was World Series MVP')}
awards = defaultdict(set)
for r in aw.itertuples():
    if r.awardID in AW: awards[r.playerID].add(r.awardID)
allstar = set(asg.playerID)
hall = set(hof[(hof.inducted.astype(str) == 'Y') & (hof.category.astype(str) == 'Player')].playerID)

POSC = [('G_p', 'pitcher'), ('G_c', 'catcher'), ('G_1b', 'first base'), ('G_2b', 'second base'), ('G_3b', 'third base'), ('G_ss', 'shortstop'),
        ('G_lf', 'outfield'), ('G_cf', 'outfield'), ('G_rf', 'outfield'), ('G_dh', 'designated hitter')]
SHORT = {'pitcher': 'P', 'catcher': 'C', 'first base': '1B', 'second base': '2B', 'third base': '3B', 'shortstop': 'SS', 'outfield': 'OF', 'designated hitter': 'DH'}
STATES = {'CA':'California','TX':'Texas','FL':'Florida','NY':'New York','PA':'Pennsylvania','IL':'Illinois','OH':'Ohio','GA':'Georgia','NC':'North Carolina','MI':'Michigan',
'NJ':'New Jersey','VA':'Virginia','WA':'Washington','AZ':'Arizona','MA':'Massachusetts','TN':'Tennessee','IN':'Indiana','MO':'Missouri','MD':'Maryland','WI':'Wisconsin',
'CO':'Colorado','MN':'Minnesota','SC':'South Carolina','AL':'Alabama','LA':'Louisiana','KY':'Kentucky','OR':'Oregon','OK':'Oklahoma','CT':'Connecticut','UT':'Utah',
'IA':'Iowa','NV':'Nevada','AR':'Arkansas','MS':'Mississippi','KS':'Kansas','NM':'New Mexico','NE':'Nebraska','WV':'West Virginia','ID':'Idaho','HI':'Hawaii',
'NH':'New Hampshire','ME':'Maine','MT':'Montana','RI':'Rhode Island','DE':'Delaware','SD':'South Dakota','ND':'North Dakota','AK':'Alaska','VT':'Vermont','WY':'Wyoming','DC':'Washington, D.C.'}
COUNTRY = {'D.R.': 'the Dominican Republic', 'Venezuela': 'Venezuela', 'P.R.': 'Puerto Rico', 'Cuba': 'Cuba', 'Mexico': 'Mexico', 'CAN': 'Canada', 'Japan': 'Japan',
           'Panama': 'Panama', 'Colombia': 'Colombia', 'Nicaragua': 'Nicaragua', 'South Korea': 'South Korea', 'Curacao': 'Curaçao', 'Australia': 'Australia',
           'Aruba': 'Aruba', 'Taiwan': 'Taiwan', 'Bahamas': 'the Bahamas', 'Germany': 'Germany', 'Netherlands': 'the Netherlands', 'Ireland': 'Ireland', 'United Kingdom': 'the UK'}


# ---- season and career numbers (Lahman through 2025) ----
bat = rd('Batting').groupby(['playerID', 'yearID'])[['AB', 'H', 'HR', 'SB', 'RBI']].sum()
pit = rd('Pitching').groupby(['playerID', 'yearID'])[['W', 'SO', 'SV']].sum()
STAT = defaultdict(list)
def sflag(df, cond, k, lab):
    for pid in df[cond].index.get_level_values(0).unique(): STAT[pid].append(('stat', k, lab))
sflag(bat, bat.HR >= 50, 'hr50', 'hit 50+ home runs in a season')
sflag(bat, bat.HR >= 40, 'hr40', 'hit 40+ home runs in a season')
sflag(bat, bat.H >= 200, 'h200', 'had 200+ hits in a season')
sflag(bat, (bat.AB >= 400) & (bat.H / bat.AB.clip(lower=1) >= .350), 'avg350', 'hit .350 or better in a season')
sflag(bat, bat.SB >= 50, 'sb50', 'stole 50+ bases in a season')
sflag(bat, bat.RBI >= 130, 'rbi130', 'drove in 130+ runs in a season')
sflag(pit, pit.W >= 20, 'w20', 'won 20+ games in a season')
sflag(pit, pit.SO >= 300, 'k300', 'struck out 300+ in a season')
sflag(pit, pit.SV >= 40, 'sv40', 'saved 40+ games in a season')
CB = bat.groupby(level=0).sum(); CP = pit.groupby(level=0).sum()

# ---- 2026 season from MLB play-by-play + schedule (Lahman stops at 2025) ----
sch26 = pd.read_parquet('/root/data/mlb/sched_2026.parquet')
sch26 = sch26[sch26.game_type.isin(['R', 'F', 'D', 'L', 'W'])]
GM = {r.game_pk: (nick(r.home_team_name), nick(r.away_team_name), r.game_type) for r in sch26.itertuples()}
pbp = pd.read_parquet('/root/data/mlb/pbp_2026.parquet')
pbp = pbp[pbp.game_pk.isin(GM)]
EX = defaultdict(lambda: {'teams': set(), 'ws': False, 'pitched': False, 'hr': 0, 'h': 0, 'k': 0})
for r in pbp[['game_pk', 'half_inning', 'batter_id', 'pitcher_id', 'event_type']].itertuples():
    home, away, gt = GM[r.game_pk]
    bt, pt = (away, home) if r.half_inning == 'top' else (home, away)
    e = EX[int(r.batter_id)]; e['teams'].add(bt)
    if gt == 'W' and bt == 'Brewers': e['ws'] = True
    if r.event_type == 'home_run': e['hr'] += 1
    if r.event_type in ('single', 'double', 'triple', 'home_run'): e['h'] += 1
    q = EX[int(r.pitcher_id)]; q['teams'].add(pt); q['pitched'] = True
    if gt == 'W' and pt == 'Brewers': q['ws'] = True
    if r.event_type in ('strikeout', 'strikeout_double_play'): q['k'] += 1
chm = pd.concat([pd.read_csv(f, usecols=['key_mlbam', 'key_bbref', 'name_first', 'name_last', 'name_suffix', 'birth_year', 'birth_month'], low_memory=False)
                 for f in glob.glob('/root/data/mlb/people-*.csv')])
chm = chm[chm.key_mlbam.notna()]
CHM = {int(r.key_mlbam): r for r in chm.itertuples()}
BB2L = {r.bbrefID: r.playerID for r in people.itertuples() if isinstance(r.bbrefID, str)}
EXL = {}; NEW = {}
for mid, e in EX.items():
    c = CHM.get(mid)
    lid = BB2L.get(c.key_bbref) if c is not None and isinstance(c.key_bbref, str) else None
    if lid: EXL[lid] = e
    elif c is not None: NEW[mid] = (c, e)

def milestones(pid, hr, h, w, so, sv, sb):
    out = []
    if hr >= 500: out.append(('mile', 'hr500', 'hit 500+ career home runs'))
    if hr >= 300: out.append(('mile', 'hr300', 'hit 300+ career home runs'))
    if h >= 3000: out.append(('mile', 'h3000', 'had 3,000+ career hits'))
    if h >= 2000: out.append(('mile', 'h2000', 'had 2,000+ career hits'))
    if w >= 300: out.append(('mile', 'w300', 'won 300+ career games'))
    if w >= 200: out.append(('mile', 'w200', 'won 200+ career games'))
    if so >= 3000: out.append(('mile', 'k3000', 'struck out 3,000+ career batters'))
    if sv >= 300: out.append(('mile', 'sv300', 'saved 300+ career games'))
    if sb >= 500: out.append(('mile', 'sb500', 'stole 500+ career bases'))
    return out

pinfo_all = people.drop_duplicates('playerID').set_index('playerID')
mg = rd('Managers')
MGR = defaultdict(set)
for r in mg[mg.G >= 20].itertuples():
    if r.playerID in pinfo_all.index:
        q = pinfo_all.loc[r.playerID]
        MGR[(r.yearID, r.teamID)].add(f'{q.nameFirst} {q.nameLast}')
g = app.groupby('playerID')
b = Builder('mlb')
pinfo = people.set_index('playerID')
ROWS = []; PL = []
for pid, a in g:
    if pid not in pinfo.index: continue
    pr = pinfo.loc[pid]
    if isinstance(pr, pd.DataFrame): pr = pr.iloc[0]
    first = pr.nameFirst if isinstance(pr.nameFirst, str) else ''
    name = f'{first} {pr.nameLast}'.strip()
    suf = suffix.get(pr.bbrefID) if isinstance(pr.bbrefID, str) else None
    if isinstance(suf, str) and suf: name += ' ' + suf
    ex = EXL.get(pid)
    cats = []
    teamset = set()
    for y, t in zip(a.yearID, a.teamID):
        n = tname.get((y, t))
        if n: cats.append(('team', n, f'played for the {n}')); teamset.add(n)
        if (y, t) in ws: cats.append(('champ', 'ws', 'won a World Series'))
        for m in MGR.get((y, t), ()):
            if m != name: cats.append(('coach', m, f'played for manager {m}'))
    if ex:
        for n in ex['teams']: cats.append(('team', n, f'played for the {n}')); teamset.add(n)
        if ex['ws']: cats.append(('champ', 'ws', 'won a World Series'))
    tot = {lab: 0 for _, lab in POSC}
    for c, lab in POSC: tot[lab] += int(a[c].fillna(0).sum())
    pos = max(tot, key=tot.get) if max(tot.values()) > 0 else None
    for lab, v in tot.items():
        if v >= 100 or (pos == lab and v > 0): cats.append(('pos', lab, 'was a pitcher' if lab=='pitcher' else f'played {lab}'))
    for c in col.get(pid, []): cats.append(('col', c, f'went to {c}'))
    for aid in awards.get(pid, []): cats.append(('award', AW[aid][0], AW[aid][1]))
    if pid in allstar: cats.append(('allstar', 'a', 'was an All-Star'))
    if pid in hall: cats.append(('hof', 'h', 'is in the Hall of Fame'))
    if str(pr.bats) == 'B': cats.append(('hand', 'switch', 'was a switch hitter'))
    if str(pr.bats) == 'L' and pos != 'pitcher': cats.append(('bats', 'L', 'batted left-handed'))
    if pos == 'pitcher' and str(pr.throws) == 'L': cats.append(('hand', 'lhp', 'was a lefty pitcher'))
    if pd.notna(pr.birthYear): cats.append(('born', int(pr.birthYear), f'was born in {int(pr.birthYear)}'))
    if str(pr.birthCountry) == 'USA' and str(pr.birthState) in STATES: cats.append(('bplace', pr.birthState, f'was born in {STATES[str(pr.birthState)]}'))
    elif str(pr.birthCountry) in COUNTRY: cats.append(('bplace', pr.birthCountry, f'was born in {COUNTRY[str(pr.birthCountry)]}'))
    cats += STAT.get(pid, [])
    cb = CB.loc[pid] if pid in CB.index else None; cp_ = CP.loc[pid] if pid in CP.index else None
    v = lambda s, k: float(s[k]) if s is not None and pd.notna(s[k]) else 0
    cats += milestones(pid, v(cb, 'HR') + (ex['hr'] if ex else 0), v(cb, 'H') + (ex['h'] if ex else 0), v(cp_, 'W'),
                       v(cp_, 'SO') + (ex['k'] if ex else 0), v(cp_, 'SV'), v(cb, 'SB'))
    if ex and ex['hr'] >= 40: cats.append(('stat', 'hr40', 'hit 40+ home runs in a season'))
    if ex and ex['hr'] >= 50: cats.append(('stat', 'hr50', 'hit 50+ home runs in a season'))
    y0, y1 = int(a.yearID.min()), int(a.yearID.max())
    seasons = a.yearID.nunique()
    if ex: y1 = 2026; seasons += 1
    by = int(pr.birthYear) if pd.notna(pr.birthYear) else None
    cats += bio_cats(name, birth=by, month=int(pr.birthMonth) if pd.notna(pr.birthMonth) else None, ht=float(pr.height) if pd.notna(pr.height) else None,
                     wt=float(pr.weight) if pd.notna(pr.weight) else None, sport='mlb', seasons=seasons, teams=teamset, y0=y0, y1=y1)
    cats += rival_cats('mlb', teamset)
    games = int(a.G_all.fillna(0).sum())
    notable = (games >= 300 or (tot['pitcher'] >= 100) or pid in allstar) and y1 >= 1900
    ROWS.append((name, y0, y1, SHORT.get(pos, ''), notable, cats)); PL.append({'name': name, 'y0': y0, 'y1': y1, 'born': by})

# players whose first MLB season is 2026
for mid, (c, e) in NEW.items():
    name = f'{c.name_first} {c.name_last}'.strip()
    if isinstance(c.name_suffix, str) and c.name_suffix: name += ' ' + c.name_suffix
    cats = [('team', n, f'played for the {n}') for n in e['teams']]
    if e['ws']: cats.append(('champ', 'ws', 'won a World Series'))
    if e['pitched']: cats.append(('pos', 'pitcher', 'was a pitcher'))
    by = int(c.birth_year) if pd.notna(c.birth_year) else None
    if by: cats.append(('born', by, f'was born in {by}'))
    cats += bio_cats(name, birth=by, month=int(c.birth_month) if pd.notna(c.birth_month) else None, sport='mlb', seasons=1, teams=e['teams'], y0=2026, y1=2026)
    cats += rival_cats('mlb', e['teams'])
    ROWS.append((name, 2026, 2026, 'P' if e['pitched'] else '', False, cats)); PL.append({'name': name, 'y0': 2026, 'y1': 2026, 'born': by})

dads = dad_cats(PL)
for i, (name, y0, y1, pos, notable, cats) in enumerate(ROWS):
    if i in dads: cats.append(('dad', 'd', 'has a father who also played in the majors'))
    b.add(name, y0, y1, pos, notable, cats)
b.write(__import__('os').environ.get('OUT', '/mnt/project-files/ball-knowledge/data/baseball.json'))

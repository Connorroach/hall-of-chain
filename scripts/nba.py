import sys, glob, re
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pandas as pd
from collections import defaultdict
from common import Builder, colleges, bio_cats, rival_cats, dad_cats, strip_acc

# master list: every NBA/BAA player, 1946-47 through the current 2026-27 season (Basketball-Reference via sumitrodatta datasets)
B = '/root/data/bref/'
si = pd.read_csv(B + 'Player_Season_Info.csv')
si = si[si.lg.isin(['NBA', 'BAA'])]
car = pd.read_csv(B + 'Player_Career_Info.csv').drop_duplicates('player_id').set_index('player_id')
pg = pd.read_csv(B + 'Player_Per_Game.csv'); pg = pg[pg.lg.isin(['NBA', 'BAA'])].copy()
tot = pd.read_csv(B + 'Player_Totals.csv'); tot = tot[tot.lg.isin(['NBA', 'BAA'])].copy()
aw = pd.read_csv(B + 'Player_Award_Shares.csv')
eos = pd.read_csv(B + 'End_of_Season_Teams.csv')
asg = pd.read_csv(B + 'All-Star_Selections.csv')
dft = pd.read_csv(B + 'Draft.csv'); dft = dft[dft.lg.isin(['NBA', 'BAA'])]
ts = pd.read_csv(B + 'Team_Summaries.csv')

def nick(full):
    full = str(full).replace('*', '').strip()
    if full.endswith('Trail Blazers'): return 'Trail Blazers'
    return full.split()[-1]
TN = {(int(r.season), r.abbreviation): nick(r.team) for r in ts.itertuples() if isinstance(r.abbreviation, str)}
def tname(season, abbr):
    return TN.get((season, abbr)) or TN.get((season + 1, abbr)) or TN.get((season - 1, abbr))

CH = {1947:'Warriors',1948:'Bullets',1949:'Lakers',1950:'Lakers',1951:'Royals',1952:'Lakers',1953:'Lakers',1954:'Lakers',1955:'Nationals',1956:'Warriors',
1957:'Celtics',1958:'Hawks',1967:'76ers',1970:'Knicks',1971:'Bucks',1972:'Lakers',1973:'Knicks',1974:'Celtics',1975:'Warriors',1976:'Celtics',1977:'Trail Blazers',
1978:'Bullets',1979:'SuperSonics',1980:'Lakers',1981:'Celtics',1982:'Lakers',1983:'76ers',1984:'Celtics',1985:'Lakers',1986:'Celtics',1987:'Lakers',1988:'Lakers',
1989:'Pistons',1990:'Pistons',1991:'Bulls',1992:'Bulls',1993:'Bulls',1994:'Rockets',1995:'Rockets',1996:'Bulls',1997:'Bulls',1998:'Bulls',1999:'Spurs',
2000:'Lakers',2001:'Lakers',2002:'Lakers',2003:'Spurs',2004:'Pistons',2005:'Spurs',2006:'Heat',2007:'Spurs',2008:'Celtics',2009:'Lakers',2010:'Lakers',
2011:'Mavericks',2012:'Heat',2013:'Heat',2014:'Spurs',2015:'Warriors',2016:'Cavaliers',2017:'Warriors',2018:'Warriors',2019:'Raptors',2020:'Lakers',
2021:'Bucks',2022:'Warriors',2023:'Nuggets',2024:'Celtics',2025:'Thunder',2026:'Knicks'}
for y in list(range(1959, 1967)) + [1968, 1969]: CH[y] = 'Celtics'

def norm(n):
    n = strip_acc(str(n)).lower().replace('.', '').replace("'", '').replace('-', ' ')
    n = re.sub(r'\s+(jr|sr|ii|iii|iv)$', '', n.strip())
    return re.sub(r'\s+', ' ', n)

# jersey numbers and HS/overseas info from the NBA stats rosters and drafts (1997+)
NUM = defaultdict(set); ORG = {}
for f in sorted(glob.glob('/root/data/nba/r_*.csv')):
    r = pd.read_csv(f)
    for x in r[r.player.notna()].itertuples():
        v = str(x.num).split('.')[0].strip()
        if v.isdigit(): NUM[(norm(x.player), int(x.season))].add(int(v))
for f in sorted(glob.glob('/root/data/nba/d_*.csv')):
    if open(f).read(9) == 'Not Found': continue
    for x in pd.read_csv(f).itertuples():
        ORG[norm(x.player_name)] = x.organization_type
exec(open('/root/data/build/nba_leg.py').read())
LEGNUM = {norm(l[0]): {int(n) for n in l[2].split()} for l in LEG}

P = defaultdict(lambda: {'name': None, 'seasons': set(), 'teams': set(), 'champ': False, 'nums': set(), 'cats': []})
for x in si.itertuples():
    p = P[x.player_id]; p['name'] = x.player; y = int(x.season)
    p['seasons'].add(y)
    p['nums'] |= NUM.get((norm(x.player), y), set())
    if str(x.team).endswith('TM'): continue
    n = tname(y, x.team)
    if n:
        p['teams'].add(n)
        if CH.get(y) == n: p['champ'] = True

def add(pid, t, k, lab):
    if pid in P: P[pid]['cats'].append((t, k, lab))

# season stats: one row per player-season (combined row when traded)
pg['multi'] = pg.team.astype(str).str.endswith('TM')
pgs = pg.sort_values('multi', ascending=False).drop_duplicates(['player_id', 'season'])
pgs = pgs[pgs.g >= 40]
for col, thr, k, lab in [('pts_per_game', 30, 'ppg30', 'averaged 30+ points in a season'), ('pts_per_game', 25, 'ppg25', 'averaged 25+ points in a season'),
                         ('pts_per_game', 20, 'ppg20', 'averaged 20+ points in a season'), ('trb_per_game', 10, 'rpg10', 'averaged 10+ rebounds in a season'),
                         ('ast_per_game', 10, 'apg10', 'averaged 10+ assists in a season'), ('ast_per_game', 7, 'apg7', 'averaged 7+ assists in a season'),
                         ('blk_per_game', 2, 'bpg2', 'averaged 2+ blocks in a season'), ('stl_per_game', 2, 'spg2', 'averaged 2+ steals in a season')]:
    for pid in pgs.loc[pd.to_numeric(pgs[col], errors='coerce') >= thr, 'player_id'].unique(): add(pid, 'stat', k, lab)
tot['multi'] = tot.team.astype(str).str.endswith('TM')
tts = tot.sort_values('multi', ascending=False).drop_duplicates(['player_id', 'season'])
for pid in tts.loc[pd.to_numeric(tts.x3p, errors='coerce') >= 200, 'player_id'].unique(): add(pid, 'stat', '3pm200', 'made 200+ threes in a season')
for pid in tts.loc[pd.to_numeric(tts.trp_dbl, errors='coerce') >= 10, 'player_id'].unique(): add(pid, 'stat', 'td10', 'had 10+ triple-doubles in a season')
for c in ['pts', 'trb', 'ast', 'x3p', 'blk', 'stl']: tts[c] = pd.to_numeric(tts[c], errors='coerce')
cs = tts.groupby('player_id')[['pts', 'trb', 'ast', 'x3p', 'blk', 'stl']].sum(min_count=1)
for col, thr, k, lab in [('pts', 20000, 'p20k', 'scored 20,000+ career points'), ('pts', 10000, 'p10k', 'scored 10,000+ career points'),
                         ('trb', 10000, 'r10k', 'grabbed 10,000+ career rebounds'), ('ast', 5000, 'a5k', 'had 5,000+ career assists'),
                         ('x3p', 1500, 't1500', 'made 1,500+ career threes'), ('blk', 1500, 'b1500', 'had 1,500+ career blocks'), ('stl', 1500, 's1500', 'had 1,500+ career steals')]:
    for pid in cs.index[cs[col].fillna(0) >= thr]: add(pid, 'mile', k, lab)

AW = {'nba mvp': ('mvp', 'won MVP'), 'nba dpoy': ('dpoy', 'won Defensive Player of the Year'), 'nba roy': ('roy', 'won Rookie of the Year'),
      'baa roy': ('roy', 'won Rookie of the Year'), 'nba smoy': ('smoy', 'won Sixth Man of the Year'), 'nba mip': ('mip', 'won Most Improved Player'),
      'nba clutch_poy': ('clutch', 'won Clutch Player of the Year')}
for x in aw[aw.winner.astype(str).str.upper() == 'TRUE'].itertuples():
    if x.award in AW: add(x.player_id, 'award', *AW[x.award])
HON = {'All-NBA': ('allnba', 'made an All-NBA team'), 'All-BAA': ('allnba', 'made an All-NBA team'), 'All-Defense': ('alldef', 'made an All-Defensive team'),
       'All-Rookie': ('allrook', 'made an All-Rookie team')}
for x in eos.itertuples():
    if x.type in HON: add(x.player_id, 'honor', *HON[x.type])
    if x.type in ('All-NBA', 'All-BAA') and str(x.number_tm) == '1st': add(x.player_id, 'honor', 'allnba1', 'made All-NBA First Team')
ALLSTAR = set(asg[asg.lg.isin(['NBA', 'BAA'])].player_id)
for pid in ALLSTAR: add(pid, 'allstar', 'a', 'was an All-Star')

DR = {}
for x in dft.itertuples():
    if x.player_id not in DR: DR[x.player_id] = x

POS = {'G': 'guard', 'F': 'forward', 'C': 'center'}
b = Builder('nba')
PL = []; ROWS = []
for pid, p in P.items():
    if not p['name']: continue
    c = car.loc[pid] if pid in car.index else None
    cats = list(p['cats'])
    cats += [('team', t, f'played for the {t}') for t in p['teams']]
    nums = p['nums'] | LEGNUM.get(norm(p['name']), set())
    cats += [('num', n, f'wore #{n}') for n in nums]
    sch = []
    if c is not None and isinstance(c.colleges, str):
        for s in c.colleges.split(','):
            for cc in colleges(s.strip()):
                if cc not in sch: sch.append(cc)
    cats += [('col', s, f'went to {s}') for s in sch]
    if len(sch) >= 2: cats.append(('transfer', 't', 'played at more than one college'))
    pos = []
    if c is not None and isinstance(c.pos, str): pos = [POS[ch] for ch in c.pos.split('-') if ch in POS]
    for ps in pos: cats.append(('pos', ps, f'played {ps}'))
    if p['champ']: cats.append(('champ', 'ring', 'won an NBA title'))
    if c is not None and str(c.hof).upper() == 'TRUE': cats.append(('hof', 'h', 'is in the Hall of Fame'))
    born = month = None
    if c is not None and isinstance(c.birth_date, str) and len(c.birth_date) >= 7:
        born, month = c.birth_date[:4], int(c.birth_date[5:7])
        cats.append(('born', born, f'was born in {born}'))
    y0, y1 = min(p['seasons']) - 1, max(p['seasons']) - 1   # season start years
    d = DR.get(pid)
    if d is not None:
        dy = int(d.season); pick = int(d.overall_pick) if pd.notna(d.overall_pick) else None
        cats.append(('dyear', dy, f'was drafted in {dy}'))
        if pick == 1: cats.append(('pick1', 1, 'was a No. 1 overall pick'))
        if pick and pick <= 5: cats.append(('pick', 'top5', 'was a top-5 pick'))
        if pick and pick <= 10: cats.append(('pick', 'top10', 'was a top-10 pick'))
        if str(d.round) == '1': cats.append(('dround', 1, 'was a first-round pick'))
        if str(d.round) == '2': cats.append(('dround', 2, 'was a second-round pick'))
        dn = tname(dy + 1, d.tm)
        if dn: cats.append(('dteam', dn, f'was drafted by the {dn}'))
    elif y0 >= 1990:
        cats.append(('pick', 'undrafted', 'went undrafted'))
    org = ORG.get(norm(p['name']))
    if org == 'High School': cats.append(('hs', 'h', 'went straight from high school to the NBA'))
    if org == 'Other Team/Club': cats.append(('intl', 'i', 'came to the NBA from an overseas club'))
    ht = float(c.ht_in_in) if c is not None and pd.notna(c.ht_in_in) else None
    wt = float(c.wt) if c is not None and pd.notna(c.wt) else None
    cats += bio_cats(p['name'], birth=born, month=month, ht=ht, wt=wt, sport='nba', seasons=len(p['seasons']), teams=p['teams'], y0=y0, y1=y1)
    cats += rival_cats('nba', p['teams'])
    notable = len(p['seasons']) >= 3 or pid in ALLSTAR
    short = {'guard': 'G', 'forward': 'F', 'center': 'C'}.get(pos[0] if pos else None, '')
    ROWS.append((p['name'], y0, y1, short, notable, cats))
    PL.append({'name': p['name'], 'y0': y0, 'y1': y1, 'born': born})
dads = dad_cats(PL)
for i, (name, y0, y1, short, notable, cats) in enumerate(ROWS):
    if i in dads: cats.append(('dad', 'd', 'has a father who also played in the NBA'))
    b.add(name, y0, y1, short, notable, cats)
b.write('/mnt/project-files/ball-knowledge/data/basketball.json')

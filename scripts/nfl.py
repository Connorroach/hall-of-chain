import html
import sys, glob, re
import pandas as pd
from collections import defaultdict
from common import Builder, colleges, bio_cats, rival_cats, dad_cats, STATES
import numpy as np

def nick(code, y):
    c = code
    # franchises' first years (found by the 2026-12-30 audit). NY 1921 (Brickley's Giants), BOS 1929 and 1944-48, CLE before 1937, CHR 1946-48, DAL 1952 were other clubs
    if c == 'NY' and y >= 1925: return 'Giants'
    if c == 'CLE' and 1937 <= y <= 1945: return 'Rams'
    if c == 'BOS' and 1932 <= y <= 1936: return 'Washington Commanders'
    if c == 'POR' and 1930 <= y <= 1933: return 'Lions'
    if c == 'COW': return 'Cowboys'
    if c in ('DEC', 'CHS'): return 'Bears'
    if c == 'CHR' and y == 1960: return 'Chargers'
    if c in ('ARI', 'ARZ', 'PHO'): return 'Cardinals'
    if c == 'CHC': return 'Cardinals'
    if c in ('STL', 'SL'):
        if 1960 <= y <= 1987: return 'Cardinals'
        if 1995 <= y <= 2015: return 'Rams'
        return None
    if c in ('BAL', 'BLT'):
        if y >= 1996: return 'Ravens'
        if 1953 <= y <= 1983: return 'Colts'
        return None
    if c == 'IND': return 'Colts'
    if c in ('CLE', 'CLV'): return 'Browns' if y >= 1946 else None
    if c in ('HOU', 'HST'): return 'Oilers' if y <= 1996 else 'Texans'
    if c == 'TEN': return 'Titans'
    if c in ('LA', 'RAM'):
        if y >= 1946: return 'Rams'
        return None
    if c in ('RAI', 'OAK', 'LV'): return 'Raiders'
    if c in ('SD', 'LAC'): return 'Chargers'
    if c in ('CHB', 'CHI'): return 'Bears'
    if c == 'NE': return 'Patriots'
    if c == 'BOS': return 'Patriots' if y >= 1960 else None
    if c == 'KC': return 'Chiefs' if y >= 1963 else None
    if c == 'TEX': return 'Chiefs'  # Dallas Texans 1960-62 became the Chiefs
    if c == 'DAL': return 'Cowboys' if y >= 1960 else None
    if c == 'NYT': return 'Jets'
    if c == 'NYJ': return 'Jets'
    if c == 'MIA': return 'Dolphins' if y >= 1966 else None
    if c == 'BUF': return 'Bills' if y >= 1960 else None
    if c == 'MIN': return 'Vikings' if y >= 1961 else None
    if c == 'CIN': return 'Bengals' if y >= 1968 else None
    if c == 'DET': return 'Lions' if y >= 1934 else None
    if c == 'WAS': return 'Washington Commanders' if y >= 1937 else None
    m = {'ATL': 'Falcons', 'CAR': 'Panthers', 'DEN': 'Broncos', 'GB': 'Packers', 'JAX': 'Jaguars', 'NO': 'Saints', 'NYG': 'Giants',
         'PHI': 'Eagles', 'PIT': 'Steelers', 'SEA': 'Seahawks', 'SF': '49ers', 'TB': 'Buccaneers'}
    return m.get(c)

SB = {1966:'Packers',1967:'Packers',1968:'Jets',1969:'Chiefs',1970:'Colts',1971:'Cowboys',1972:'Dolphins',1973:'Dolphins',1974:'Steelers',1975:'Steelers',
1976:'Raiders',1977:'Cowboys',1978:'Steelers',1979:'Steelers',1980:'Raiders',1981:'49ers',1982:'Washington Commanders',1983:'Raiders',1984:'49ers',1985:'Bears',
1986:'Giants',1987:'Washington Commanders',1988:'49ers',1989:'49ers',1990:'Giants',1991:'Washington Commanders',1992:'Cowboys',1993:'Cowboys',1994:'49ers',1995:'Cowboys',
1996:'Packers',1997:'Broncos',1998:'Broncos',1999:'Rams',2000:'Ravens',2001:'Patriots',2002:'Buccaneers',2003:'Patriots',2004:'Patriots',2005:'Steelers',
2006:'Colts',2007:'Giants',2008:'Steelers',2009:'Saints',2010:'Packers',2011:'Giants',2012:'Ravens',2013:'Seahawks',2014:'Patriots',2015:'Broncos',
2016:'Patriots',2017:'Eagles',2018:'Patriots',2019:'Chiefs',2020:'Buccaneers',2021:'Rams',2022:'Chiefs',2023:'Chiefs',2024:'Eagles',2025:'Seahawks'}

POS = {'QB':'quarterback','RB':'running back','FB':'running back','HB':'running back','WR':'wide receiver','TE':'tight end',
 'OL':'offensive line','T':'offensive line','G':'offensive line','C':'offensive line','OT':'offensive line','OG':'offensive line',
 'DL':'defensive line','DE':'defensive line','DT':'defensive line','NT':'defensive line',
 'LB':'linebacker','OLB':'linebacker','ILB':'linebacker','MLB':'linebacker',
 'DB':'defensive back','CB':'defensive back','S':'defensive back','SS':'defensive back','FS':'defensive back',
 'K':'kicker','P':'punter','LS':'long snapper'}
SHORT = {'quarterback':'QB','running back':'RB','wide receiver':'WR','tight end':'TE','offensive line':'OL','defensive line':'DL','linebacker':'LB','defensive back':'DB','kicker':'K','punter':'P','long snapper':'LS'}

fr = [pd.read_csv(f, low_memory=False, usecols=lambda c: c in ['season','team','position','jersey_number','full_name','gsis_id','college','birth_date','draft_club','draft_number','entry_year','rookie_year','status','game_type','height','weight'])
      for f in sorted(glob.glob('/root/data/nfl/roster_*.csv'))]
d = pd.concat(fr)
d = d[d.season < 2002]
cols = ['season','team','position','jersey_number','full_name','gsis_id','college','birth_date','status','height','weight']
wk = pd.concat([pd.read_csv(f, low_memory=False, usecols=cols) for f in sorted(glob.glob('/root/data/nflw/w_*.csv'))])
# Kaggle "complete NFL player database" (name, position, debut, last season): everyone who appeared in a game.
import os as _os, unicodedata as _ud
def kn(x):
    x = _ud.normalize('NFKD', str(x)).encode('ascii', 'ignore').decode().lower()
    x = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b', '', x); return re.sub(r'[^a-z]', '', x)
KAG = pd.read_csv(_os.environ.get('KAGGLE', '/mnt/project-files/ball-knowledge-site/scripts/kaggle_nfl_players.csv'))
KAG = KAG[pd.to_numeric(KAG.debut, errors='coerce').notna()]
KR = defaultdict(list)
for r in KAG.itertuples(): KR[kn(r.name)].append((int(r.debut), int(r.last)))
_ok = wk.status.isin(['ACT','RES','INA','PUP','SUS','EXE','NWT','RSN','RSR'])
_kg = [any(a <= int(y) <= z for a, z in KR.get(kn(n), [])) for n, y in zip(wk.full_name, wk.season)]
print('kaggle-kept weekly rows', int((~_ok & pd.Series(_kg, index=wk.index)).sum()))
_have = set(wk.loc[_ok, 'gsis_id'].dropna()) | set(d.gsis_id.dropna())
_kg = pd.Series(_kg, index=wk.index) & ~wk.gsis_id.isin(_have)  # only players nflverse would otherwise leave out
print('kaggle-kept weekly rows (new players only)', int(_kg.sum()))
wk = wk[_ok | _kg]
wk = wk.drop_duplicates(['gsis_id','full_name','season','team','jersey_number','position'])
d = pd.concat([d, wk])
d = d[d.full_name.notna()]
d['key'] = d.full_name + '|' + d.birth_date.fillna('?')
# players with missing birth date: fall back to gsis
m = d.birth_date.isna() & d.gsis_id.notna()
d.loc[m, 'key'] = 'g|' + d.loc[m, 'gsis_id']
p = pd.read_csv('/root/data/nfl/players.csv', low_memory=False)
p['key'] = p.display_name + '|' + p.birth_date.fillna('?')
pinfo = {}
for r in p.itertuples():
    pinfo[r.key] = r
    if isinstance(r.gsis_id, str): pinfo['g|' + r.gsis_id] = r
gs2key = {}
for r in d[d.gsis_id.notna()][['gsis_id', 'key']].drop_duplicates().itertuples():
    gs2key[r.gsis_id] = r.key



# ---- ESPN college rosters (2004+): national title teams and hometown states ----
G2E = {r.gsis_id: str(int(r.espn_id)) for r in p.itertuples() if isinstance(r.gsis_id, str) and pd.notna(r.espn_id)}
cfb = pd.concat([pd.read_csv(f, usecols=['athlete_id', 'first_name', 'last_name', 'team', 'season', 'home_state', 'home_country'], low_memory=False) for f in sorted(glob.glob('/root/data/cfb/r_*.csv'))])
cfb['athlete_id'] = pd.to_numeric(cfb.athlete_id, errors='coerce').astype('Int64').astype(str)
NATCH = {2004:'USC',2005:'Texas',2006:'Florida',2007:'LSU',2008:'Florida',2009:'Alabama',2010:'Auburn',2011:'Alabama',2012:'Alabama',2013:'Florida State',
2014:'Ohio State',2015:'Alabama',2016:'Clemson',2017:'Alabama',2018:'Clemson',2019:'LSU',2020:'Alabama',2021:'Georgia',2022:'Georgia',2023:'Michigan',2024:'Ohio State',2025:'Indiana'}
import re as _re
_nn = lambda x: _re.sub(r'[^a-z]', '', str(x).lower())
BYNAME = defaultdict(set)
for r in cfb.itertuples(): BYNAME[(_nn(str(r.first_name) + str(r.last_name)), _nn(r.team))].add(r.athlete_id)
ASEAS = defaultdict(set)  # college seasons per ESPN athlete, so a name match must line up with the NFL entry year
for r in cfb.itertuples(): ASEAS[r.athlete_id].add(int(r.season))
NATTY = set(cfb[[NATCH.get(int(y)) == t for y, t in zip(cfb.season, cfb.team)]].athlete_id)
HST = {}
for r in cfb.sort_values('season').itertuples():
    if isinstance(r.home_state, str) and r.home_state in STATES and str(r.home_country) in ('USA', 'nan'): HST[r.athlete_id] = r.home_state
# ---- head coaches from game data (1999+), matched by the weeks a player was active ----
gm = pd.read_csv('/root/data/nfl/games.csv', low_memory=False)
TNORM = {'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA'}
tn = lambda t: TNORM.get(t, t)
CW = {}; CS = defaultdict(set)
for r in gm.itertuples():
    for t, c in ((r.home_team, r.home_coach), (r.away_team, r.away_coach)):
        if isinstance(c, str):
            CW[(int(r.season), int(r.week), tn(t))] = c; CS[(int(r.season), tn(t))].add(c)
COACH = defaultdict(set)
for f in sorted(glob.glob('/root/data/nflw/w_*.csv')):
    w = pd.read_csv(f, low_memory=False, usecols=['season', 'week', 'team', 'gsis_id', 'status'])
    w = w[(w.status == 'ACT') & w.gsis_id.notna()]
    for r in w.itertuples():
        c = CW.get((int(r.season), int(r.week), tn(r.team)))
        if c: COACH[r.gsis_id].add(c)
for r in d[(d.season >= 1999) & (d.season < 2002) & d.gsis_id.notna()].itertuples():
    COACH[r.gsis_id] |= CS.get((int(r.season), tn(r.team)), set())

# national champions before 2004 (AP plus coaches' poll when they differed); roster years inferred from the NFL entry year
NATPRE = {1936:'Minnesota',1937:'Pittsburgh',1938:'TCU',1939:'Texas A&M',1940:'Minnesota',1941:'Minnesota',1942:'Ohio State',1943:'Notre Dame',1944:'Army',
1945:'Army',1946:'Notre Dame',1947:'Notre Dame',1948:'Michigan',1949:'Notre Dame',1950:'Oklahoma',1951:'Tennessee',1952:'Michigan State',1953:'Maryland',
1954:'Ohio State|UCLA',1955:'Oklahoma',1956:'Oklahoma',1957:'Auburn|Ohio State',1958:'LSU',1959:'Syracuse',1960:'Minnesota',1961:'Alabama',1962:'USC',
1963:'Texas',1964:'Alabama',1965:'Alabama|Michigan State',1966:'Notre Dame',1967:'USC',1968:'Ohio State',1969:'Texas',1970:'Nebraska|Texas',1971:'Nebraska',
1972:'USC',1973:'Notre Dame|Alabama',1974:'Oklahoma|USC',1975:'Oklahoma',1976:'Pittsburgh',1977:'Notre Dame',1978:'Alabama|USC',1979:'Alabama',1980:'Georgia',
1981:'Clemson',1982:'Penn State',1983:'Miami',1984:'BYU',1985:'Oklahoma',1986:'Penn State',1987:'Miami',1988:'Notre Dame',1989:'Miami',1990:'Colorado|Georgia Tech',
1991:'Miami|Washington',1992:'Alabama',1993:'Florida State',1994:'Nebraska',1995:'Nebraska',1996:'Florida',1997:'Michigan|Nebraska',1998:'Tennessee',
1999:'Florida State',2000:'Oklahoma',2001:'Miami',2002:'Ohio State',2003:'LSU|USC'}
NATPRE = {y: {c for x in v.split('|') for c in colleges(x)} for y, v in NATPRE.items()}
FIN = defaultdict(list)
for line in open('/root/data/heis/finalists.txt'):
    y, n, sc = line.strip().split('|'); FIN[n].append(sc)
FINIDX = []
# ---- extra data: draft honors and season stats ----
dp = pd.read_csv('/root/data/nfls/draft_picks.csv', low_memory=False)
lastpick = dp.groupby('season').pick.max().to_dict()
DP = {}
for r in dp.itertuples():
    k = r.gsis_id if isinstance(r.gsis_id, str) else 'n|' + str(r.pfr_player_name)
    DP[k] = r
st = pd.concat([pd.read_csv(f, low_memory=False) for f in sorted(glob.glob('/root/data/nfls/s_*.csv'))])
STATQ = [('passing_yards',4000,'threw for 4,000 yards in a season'),('passing_tds',30,'threw 30 touchdown passes in a season'),
 ('rushing_yards',1000,'ran for 1,000 yards in a season'),('rushing_tds',15,'ran for 15 touchdowns in a season'),
 ('receiving_yards',1000,'had a 1,000-yard receiving season'),('receptions',100,'caught 100 passes in a season'),('receiving_tds',12,'caught 12 touchdowns in a season'),
 ('def_sacks',10,'had a 10-sack season'),('def_interceptions',6,'had 6+ interceptions in a season'),('fg_long',55,'made a 55+ yard field goal'),('special_teams_tds',1,'scored a kick or punt return touchdown'),
 ('passing_interceptions',20,'threw 20 interceptions in a season')]
STAT = {}
for col, thr, lab in STATQ:
    if col not in st.columns: continue
    for pid in st.loc[pd.to_numeric(st[col], errors='coerce') >= thr, 'player_id'].dropna().unique():
        STAT.setdefault(pid, []).append(('stat', col, lab))
HEIS = "Roger Staubach|Mike Garrett|Steve Spurrier|Gary Beban|O.J. Simpson|Steve Owens|Jim Plunkett|Pat Sullivan|Johnny Rodgers|John Cappelletti|Archie Griffin|Tony Dorsett|Earl Campbell|Billy Sims|Charles White|George Rogers|Marcus Allen|Herschel Walker|Mike Rozier|Doug Flutie|Bo Jackson|Vinny Testaverde|Tim Brown|Barry Sanders|Andre Ware|Ty Detmer|Desmond Howard|Gino Torretta|Rashaan Salaam|Eddie George|Danny Wuerffel|Charles Woodson|Ron Dayne|Chris Weinke|Eric Crouch|Carson Palmer|Jason White|Matt Leinart|Reggie Bush|Troy Smith|Tim Tebow|Sam Bradford|Mark Ingram|Cam Newton|Robert Griffin III|Johnny Manziel|Jameis Winston|Marcus Mariota|Derrick Henry|Lamar Jackson|Baker Mayfield|Kyler Murray|Joe Burrow|DeVonta Smith|Bryce Young|Caleb Williams|Jayden Daniels|Travis Hunter|Fernando Mendoza|Jeremiah Smith|Terry Baker|John Huarte|Joe Bellino".split('|')
HEISCOL = {'Ricky Williams':'Texas'}
PLIST = []

b = Builder('nfl')
# exclude players who only ever had CUT/practice statuses? keep all; notability needs >= 3 seasons with ACT/RES status
for key, g in d.groupby('key'):
    name = g.full_name.iloc[0]
    seasons = sorted(g.season.unique())
    act = g
    nseas = act.season.nunique()
    cats = []
    g = g[g.team.notna()]
    if not len(g): continue
    for t, y in set(zip(g.team, g.season)):
        n = nick(t, int(y))
        if n: cats.append(('team', n, f'played for the {n}'))
        if n and SB.get(int(y)) == n:
            cats.append(('champ', 'sb', 'won a Super Bowl'))
    nums = set(int(x) for x in pd.to_numeric(g.jersey_number, errors="coerce").dropna() if 0 < x < 100)
    info = pinfo.get(key)
    if info is not None and pd.notna(info.jersey_number) and 0 < info.jersey_number < 100 and not nums:
        nums.add(int(info.jersey_number))
    for n in nums: cats.append(('num', n, f'wore #{n}'))
    cols = []
    for c in g.college.dropna().unique(): cols += colleges(c)
    if not cols and info is not None: cols = colleges(info.college_name)
    for c in dict.fromkeys(cols): cats.append(('col', c, f'went to {c}'))
    poss = [POS[x] for x in g.position.dropna() if x in POS]
    pos = max(set(poss), key=poss.count) if poss else None
    if pos: cats.append(('pos', pos, f'played {pos}' if pos not in ('offensive line', 'defensive line') else f'played on the {pos}'))
    if info is not None and pd.notna(info.draft_year):
        dy = int(info.draft_year); rd = int(info.draft_round) if pd.notna(info.draft_round) else None; pk = int(info.draft_pick) if pd.notna(info.draft_pick) else None
        cats.append(('dyear', dy, f'was drafted in {dy}'))
        if rd == 1: cats.append(('dround', 1, 'was a first-round pick'))
        if pk == 1: cats.append(('pick1', 1, 'was a No. 1 overall pick'))
        if rd and rd >= 7: cats.append(('dround', 'late', 'was picked in the 7th round or later'))
        dn = nick(info.draft_team, dy) if isinstance(info.draft_team, str) else None
        if dn: cats.append(('dteam', dn, f'was drafted by the {dn}'))
    elif info is not None and info.rookie_season and info.rookie_season >= 1990 and pd.isna(info.draft_year):
        cats.append(('dround', 'undrafted', 'went undrafted'))
    bd = g.birth_date.dropna()
    if len(bd): cats.append(('born', bd.iloc[0][:4], f'was born in {bd.iloc[0][:4]}'))
    if False:
        cats.append(('journey', '5', 'played for 5 or more teams'))
    gids = set(g.gsis_id.dropna())
    for gid in gids:
        cats += STAT.get(gid, [])
    drec = None
    for gid in gids:
        if gid in DP: drec = DP[gid]
    if drec is None and ('n|' + name) in DP and info is not None and pd.notna(info.draft_year) and int(DP['n|' + name].season) == int(info.draft_year): drec = DP['n|' + name]
    if drec is None and ('n|' + name) in DP and info is None and abs(int(DP['n|' + name].season) - int(seasons[0])) <= 1: drec = DP['n|' + name]
    if drec is not None:
        if pd.notna(drec.probowls) and drec.probowls > 0: cats.append(('honor', 'pb', 'made a Pro Bowl'))
        if pd.notna(drec.allpro) and drec.allpro > 0: cats.append(('honor', 'ap', 'was a first-team All-Pro'))
        if str(drec.hof).upper() == 'TRUE': cats.append(('honor', 'hof', 'is in the Hall of Fame'))
        pk = int(drec.pick); rd = int(drec.round)
        if pk <= 5: cats.append(('pick', 'top5', 'was a top-5 pick'))
        if pk <= 10: cats.append(('pick', 'top10', 'was a top-10 pick'))
        if 2 <= rd <= 7: cats.append(('pick', f'r{rd}', f'was a round {rd} pick'))
        if pk == lastpick.get(drec.season): cats.append(('pick', 'last', 'was "Mr. Irrelevant," the last pick of a draft'))
    if name in HEIS: cats.append(('heis', 'h', 'won the Heisman Trophy'))
    eids = {G2E[x] for x in gids if x in G2E}
    if True:
        E0w = int(drec.season) if drec is not None else int(seasons[0])
        for col in g.college.dropna().unique():
            for one in html.unescape(str(col)).split(';'):
                eids |= {e for e in BYNAME.get((_nn(name), _nn(one.strip())), set()) if E0w - 6 <= max(ASEAS[e]) <= E0w}
    nat = bool(eids & NATTY)
    if not nat:
        E0 = int(drec.season) if drec is not None else int(seasons[0])
        mycols = {c for col in g.college.dropna().unique() for one in html.unescape(str(col)).split(';') for c in colleges(one.strip())}
        for extra in (getattr(info, 'college_name', None) if info is not None else None, getattr(drec, 'college', None) if drec is not None else None):
            if isinstance(extra, str):
                for one in extra.split(';'): mycols |= set(colleges(one.strip()))
        nat = any(mycols & NATPRE.get(y, set()) for y in range(max(E0 - 4, 1936), min(E0, 2004)))
    if nat: cats.append(('natty', 'n', 'won a college national title'))
    hm = [(max(ASEAS[e]) if ASEAS[e] else 0, HST[e]) for e in eids if e in HST]  # the college record closest to the NFL entry wins
    top = max((m for m, _ in hm), default=None)
    hs = sorted({h for m, h in hm if m == top})
    if len(hs) == 1: cats.append(('hstate', hs[0], f'is from {STATES[hs[0]]} (hometown)'))  # skip when matching college records disagree
    for c in set().union(*[COACH.get(x, set()) for x in gids]) if gids else []: cats.append(('coach', c, f'played for coach {c}'))
    if name in FIN: FINIDX.append((len(b.players), name, ' '.join(str(c) for c in g.college.dropna().unique())))
    raw = [html.unescape(str(c)) for c in g.college.dropna().unique()]
    if any(len([x for x in c.split(';') if x.strip()]) >= 2 for c in raw): cats.append(('transfer', 't', 'played at more than one college (JUCO counts)'))
    teamset = set(n for t, y in set(zip(g.team, g.season)) if (n := nick(t, int(y))))
    cats += rival_cats('nfl', teamset)
    bd0 = bd.iloc[0] if len(bd) else None
    ht = pd.to_numeric(g.height, errors='coerce').dropna(); wt = pd.to_numeric(g.weight, errors='coerce').dropna()
    cats += bio_cats(name, birth=bd0[:4] if bd0 else None, month=int(bd0[5:7]) if bd0 else None, ht=ht.max() if len(ht) else None, wt=wt.max() if len(wt) else None,
                     sport='nfl', seasons=nseas, teams=teamset, y0=int(seasons[0]), y1=int(seasons[-1]))
    PLIST.append({'name': name, 'y0': int(seasons[0]), 'y1': int(seasons[-1]), 'born': bd0[:4] if bd0 else None})
    b.add(name, int(seasons[0]), int(seasons[-1]), SHORT.get(pos, ''), nseas >= 3, cats)
# players in the Kaggle list that nflverse lacks entirely: add with position and years only
KPOS = {'Defensive Back':'DB','Cornerback':'DB','Safety':'DB','Free Safety':'DB','Strong Safety':'DB','Free Saftey':'DB','Linebacker':'LB','Outside Linebacker':'LB','Inside Linebacker':'LB','Edge Rusher':'LB',
 'Wide Receiver':'WR','Flanker':'WR','Split End':'WR','Running back':'RB','Running Back':'RB','Fullback':'RB','Halfback':'RB','Back':'RB','Tailback':'RB','Wingback':'RB','Blocking Back':'RB',
 'Guard':'OL','Tackle':'OL','Center':'OL','Offensive Lineman':'OL','Offensive Tackle':'OL','Offensive Guard':'OL','Left Guard':'OL','Right Guard':'OL','Left Tackle':'OL','Right Tackle':'OL',
 'Defensive End':'DL','Defensive Tackle':'DL','Nose Tackle':'DL','Defensive Lineman':'DL','Middle Guard':'DL','Defensive Guard':'DL',
 'Tight End':'TE','Quarterback':'QB','Kicker':'K','Punter':'P','Long Snapper':'LS'}
LONG = {v: k for k, v in SHORT.items()}
HAVE = defaultdict(list); BYLAST = defaultdict(list)
for p in b.players:
    sp = p[1].split('–'); HAVE[kn(p[0])].append((int(sp[0]), int(sp[-1])))
    for part in [p[0].split()[-1]] + re.split(r'-', p[0].split()[-1]):
        BYLAST[kn(part)].append((int(sp[0]), int(sp[-1])))
nk = 0
for r in KAG.itertuples():
    nm = str(r.name).strip().rstrip('+*').strip(); d0, d1 = int(r.debut), int(r.last)
    if ' ' not in nm: continue  # one-word entries in this file are cut-off names
    if any(abs(a - d0) <= 1 for a, z in HAVE.get(kn(nm), [])): continue
    if any(abs(a - d0) <= 1 or (a <= d0 <= z) for a, z in BYLAST.get(kn(nm.split()[-1]), [])): continue  # probably a nickname of someone we have
    sh = KPOS.get(r.position); lp = LONG.get(sh)
    cats = [('pos', lp, f'played {lp}' if lp not in ('offensive line', 'defensive line') else f'played on the {lp}')] if lp else []
    cats += bio_cats(nm, sport='nfl', seasons=d1 - d0 + 1, teams=set(), y0=d0, y1=d1)
    b.add(nm, d0, d1, sh or '', False, cats); nk += 1
print('kaggle-only players added', nk)
# Heisman finalists (heisman.com, 1982-2025): match by name, and by school when two players share a name
from collections import Counter as _C
_cnt = _C(n for _, n, _ in FINIDX)
fc = b.cat('heis', 'f', 'was a Heisman finalist')
_norm = lambda x: x.lower().replace('miami (fl)', 'miami').replace('mississippi', 'ole miss').replace('pittsburgh', 'pitt')
for i, n, col in FINIDX:
    ok = _cnt[n] == 1 or any(_norm(sc).split()[0] in _norm(col) for sc in FIN[n])
    if ok: b.players[i][4] = sorted(set(b.players[i][4]) | {fc})
for i in dad_cats(PLIST):
    pid = b.cat('dad', 'd', 'has a dad who also played in the league')
    b.players[i][4] = sorted(set(b.players[i][4]) | {pid})
import os; b.write(os.environ['OUT'])

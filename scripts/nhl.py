import sys
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pandas as pd
from collections import defaultdict
from common import Builder, bio_cats, rival_cats, dad_cats

NICK = {'ATL':'Thrashers','HFD':'Whalers','MNS':'North Stars','QUE':'Nordiques','WIN':'Jets','CLR':'Rockies','SEN':'Senators','HAM':'Tigers','PIR':'Pirates',
'QUA':'Quakers','DCG':'Cougars','MWN':'Wanderers','QBD':'Bulldogs','MMR':'Maroons','NYA':'Americans','SLE':'Eagles','OAK':'Seals','AFM':'Flames','KCS':'Scouts',
'CLE':'Barons','DFL':'Falcons','BRK':'Americans','NJD':'Devils','CGS':'Golden Seals','TAN':'Arenas','TSP':'St. Patricks','DET':'Red Wings','BOS':'Bruins',
'WPG':'Jets','SJS':'Sharks','PIT':'Penguins','TBL':'Lightning','PHI':'Flyers','TOR':'Maple Leafs','BUF':'Sabres','CAR':'Hurricanes','ARI':'Coyotes',
'CGY':'Flames','MTL':'Canadiens','WSH':'Capitals','LAK':'Kings','VAN':'Canucks','COL':'Avalanche','NSH':'Predators','ANA':'Ducks','VGK':'Golden Knights',
'NYI':'Islanders','SEA':'Kraken','DAL':'Stars','PHX':'Coyotes','CHI':'Blackhawks','NYR':'Rangers','CBJ':'Blue Jackets','FLA':'Panthers','EDM':'Oilers',
'MIN':'Wild','STL':'Blues','OTT':'Senators','UTA':'Utah Mammoth'}
CUP = {1947:'TOR',1948:'TOR',1949:'TOR',1950:'DET',1951:'TOR',1952:'DET',1953:'MTL',1954:'DET',1955:'DET',1956:'MTL',1957:'MTL',1958:'MTL',1959:'MTL',1960:'MTL',
1961:'CHI',1962:'TOR',1963:'TOR',1964:'TOR',1965:'MTL',1966:'MTL',1967:'TOR',1968:'MTL',1969:'MTL',1970:'BOS',1971:'MTL',1972:'BOS',1973:'MTL',1974:'PHI',
1975:'PHI',1976:'MTL',1977:'MTL',1978:'MTL',1979:'MTL',1980:'NYI',1981:'NYI',1982:'NYI',1983:'NYI',1984:'EDM',1985:'EDM',1986:'MTL',1987:'EDM',1988:'EDM',
1989:'CGY',1990:'EDM',1991:'PIT',1992:'PIT',1993:'MTL',1994:'NYR',1995:'NJD',1996:'COL',1997:'DET',1998:'DET',1999:'DAL',2000:'NJD',2001:'COL',2002:'DET',
2003:'NJD',2004:'TBL',2006:'CAR',2007:'ANA',2008:'DET',2009:'PIT',2010:'CHI',2011:'BOS',2012:'LAK',2013:'CHI',2014:'LAK',2015:'CHI',2016:'PIT',2017:'PIT',
2018:'WSH',2019:'STL',2020:'TBL',2021:'TBL',2022:'COL',2023:'VGK',2024:'FLA',2025:'FLA',2026:'CAR'}
POS = {'C':'center','L':'left wing','R':'right wing','D':'defense','G':'goalie'}
SHORT = {'center':'C','left wing':'LW','right wing':'RW','defense':'D','goalie':'G'}
CTRY = {'CAN':'Canada','USA':'the USA','SWE':'Sweden','CZE':'Czechia','RUS':'Russia','FIN':'Finland','SVK':'Slovakia','DEU':'Germany','GBR':'the UK',
'CHE':'Switzerland','UKR':'Ukraine','LVA':'Latvia','DNK':'Denmark','AUT':'Austria','FRA':'France','NOR':'Norway','BLR':'Belarus','KAZ':'Kazakhstan','SVN':'Slovenia','POL':'Poland','LTU':'Lithuania'}

t = pd.read_csv('/root/data/nhl/nhl_rosters.csv', low_memory=False)
t['y'] = t.season % 10000
t = t[t.y <= 2023]
t['full_name'] = t.first_name + ' ' + t.last_name
new = pd.concat([pd.read_csv(f'/root/data/nhl/r_{y}.csv', low_memory=False) for y in (2024, 2025, 2026, 2027)])
new = new.rename(columns={'team_abbr': 'team_code'})
new['y'] = new.season
# birth data for players who debuted 2024+ (NHL api-web player landing pages, fetched 2026-12-19; rosters files have none)
_bn = pd.read_csv(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'nhl_births_new.csv'))
new = new.merge(_bn[['player_id', 'birth_date', 'birth_country', 'birth_state_province']], on='player_id', how='left')
P = defaultdict(lambda: {'name': None, 'y': set(), 'teams': set(), 'nums': set(), 'pos': [], 'cup': False, 'born': None, 'ctry': None, 'prov': None, 'month': None, 'ht': None, 'wt': None, 'shoots': []})
for df in (t, new):
    for r in df[['player_id', 'full_name', 'team_code', 'y', 'sweater_number', 'position_code'] + [c for c in ('birth_date', 'birth_country', 'birth_state_province', 'shoots_catches', 'height_in_inches', 'weight_in_pounds') if c in df.columns]].itertuples():
        p = P[r.player_id]
        p['name'] = r.full_name
        p['y'].add(int(r.y))
        n = NICK.get(r.team_code)
        if n: p['teams'].add(n)
        if CUP.get(int(r.y)) == r.team_code: p['cup'] = True
        if pd.notna(r.sweater_number): p['nums'].add(int(r.sweater_number))
        if r.position_code in POS: p['pos'].append(POS[r.position_code])
        if hasattr(r, 'birth_date') and isinstance(r.birth_date, str):
            p['born'] = r.birth_date[:4]; p['month'] = int(r.birth_date[5:7]); p['ctry'] = r.birth_country; p['prov'] = r.birth_state_province if isinstance(r.birth_state_province, str) else None
        if hasattr(r, 'shoots_catches') and r.shoots_catches in ('L', 'R'): p['shoots'].append(r.shoots_catches)
        if hasattr(r, 'height_in_inches') and pd.notna(r.height_in_inches): p['ht'] = float(r.height_in_inches)
        if hasattr(r, 'weight_in_pounds') and pd.notna(r.weight_in_pounds): p['wt'] = float(r.weight_in_pounds)

b = Builder('nhl')
ROWS = []; PL = []
for pid, p in P.items():
    if not p['name']: continue
    cats = [('team', n, f'played for the {n}') for n in p['teams']]
    cats += [('num', n, f'wore #{n}') for n in p['nums']]
    pos = max(set(p['pos']), key=p['pos'].count) if p['pos'] else None
    if pos: cats.append(('pos', pos, {'defense': 'played defense', 'goalie': 'was a goalie'}.get(pos, f'played {pos}')))
    if p['cup']: cats.append(('champ', 'cup', 'won the Stanley Cup'))
    if p['born']: cats.append(('born', p['born'], f'was born in {p["born"]}'))
    if p['ctry'] in CTRY and p['ctry'] != 'CAN' and p['ctry'] != 'USA': cats.append(('bplace', p['ctry'], f'was born in {CTRY[p["ctry"]]}'))
    if p['ctry'] == 'USA': cats.append(('bplace', 'USA', 'was born in the USA'))
    if p['ctry'] in ('CAN', 'USA') and p['prov']: cats.append(('bprov', p['prov'], f'was born in {p["prov"]}'))
    sh = max(set(p['shoots']), key=p['shoots'].count) if p['shoots'] else None
    if sh and pos != 'goalie': cats.append(('shoots', sh, 'shoots left' if sh == 'L' else 'shoots right'))
    if sh and pos == 'goalie': cats.append(('shoots', 'G' + sh, 'is a goalie who catches left' if sh == 'L' else 'is a goalie who catches right'))
    ys = sorted(p['y'])
    y0, y1 = ys[0] - 1, ys[-1] - 1
    cats += bio_cats(p['name'], birth=p['born'], month=p['month'], ht=p['ht'], wt=p['wt'], sport='nhl', seasons=len(ys), teams=p['teams'], y0=y0, y1=y1)
    cats += rival_cats('nhl', p['teams'])
    ROWS.append((p['name'], y0, y1, SHORT.get(pos, ''), len(ys) >= 3, cats)); PL.append({'name': p['name'], 'y0': y0, 'y1': y1, 'born': p['born']})
dads = dad_cats(PL)
for i, (name, y0, y1, pos, notable, cats) in enumerate(ROWS):
    if i in dads: cats.append(('dad', 'd', 'has a father who also played in the NHL'))
    b.add(name, y0, y1, pos, notable, cats)
b.write('/mnt/project-files/ball-knowledge/data/hockey.json')

"""Bring the four pro sports up to date in place: new players, new teams after trades, jersey numbers, this season's stat lines and career marks.
Adds only (except "whole career with one team", which goes when a player joins a second team). Never reorders categories or
players (new players and new managers go at the end), so daily openers and saved games are untouched. Safe to run as often as you like.

Usage: python3 scripts/update_current.py <repo> [football basketball hockey baseball] [--dry]
Then set the SP sizes in index.html. Football: run scripts/verify/assistant_coaches.py afterwards for this season's coaches.
Sources: nflverse, hoopR (sportsdataverse), NHL.com, and Retrosheet with the Chadwick register for baseball. Update the season constants below each year. Needs pandas + pyarrow."""
import collections, concurrent.futures as cf, csv, io, json, os, re, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'verify')]
from src import norm
from common import bio_cats, name_cats, rival_cats, colleges, STATES
NFL_SEASON, NBA_SEASON, NHL_SEASON, MLB_SEASON = 2026, 2027, '20262027', 2026   # NBA seasons are named by the year they end
UA = {'User-Agent': 'Mozilla/5.0 (trivia data update)'}
def raw(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code == 404 or k == 3: raise
        except Exception:
            if k == 3: raise
def js(u): return json.loads(raw(u))
def many(f, xs, n=8):
    with cf.ThreadPoolExecutor(n) as ex: return list(ex.map(f, xs))
def inches(h):
    m = re.findall(r'\d+', str(h)); return int(m[0]) * 12 + (int(m[1]) if len(m) > 1 else 0) if m else None
def digits(x):
    m = re.search(r'\d+', str(x)); return int(m.group()) if m else None
POSTEAM = {'football': {'QB': 'played quarterback for', 'RB': 'played running back for', 'WR': 'played wide receiver for', 'TE': 'played tight end for', 'K': 'kicked for',
                        'LB': 'played linebacker for', 'DB': 'played defensive back for', 'OL': 'played offensive line for', 'DL': 'played defensive line for'},
           'basketball': {'C': 'played center for', 'G': 'played guard for', 'F': 'played forward for'},
           'hockey': {'G': 'played goalie for', 'D': 'played defense for', 'C': 'played center for', 'LW': 'played left wing for', 'RW': 'played right wing for'},
           'baseball': {'P': 'pitched for', 'C': 'played catcher for', 'SS': 'played shortstop for', '1B': 'played first base for', '2B': 'played second base for',
                        '3B': 'played third base for', 'OF': 'played outfield for'}}
CODE = {'football': 'nfl', 'basketball': 'nba', 'hockey': 'nhl', 'baseball': 'mlb'}

SPELL = {'Ronald Holland II': 'Ron Holland', 'Tyron Guerrero': 'Tayron Guerrero', 'José A. Ferrer': 'Jose Ferrer', 'Louis Varland': 'Louie Varland', 'Matthew Boyd': 'Matt Boyd',
         'Michael Soroka': 'Mike Soroka', 'Jacob Latz': 'Jake Latz', 'Guillo Zuñiga': 'Guillermo Zuniga', 'Samuel Poulin': 'Sam Poulin'}   # source spelling -> ours
class Sport:
    def __init__(s, repo, sport, season):
        s.path = f'{repo}/data/{sport}.json'; s.sport = sport; s.season = season
        s.d = json.load(open(s.path)); s.cats = s.d['cats']; s.lab = {l: i for i, (t, l) in enumerate(s.cats)}
        s.n = collections.Counter(); s.idx = collections.defaultdict(list); s.unsure = []
        for p in s.d['players']:
            if not str(p[1]).startswith('College'): s.index(p)
    def index(s, p):
        for n in {norm(x) for x in [p[0]] + (p[5].split(' / ') if len(p) > 5 and p[5] else [])}: s.idx[n].append(p)
    def years(s, p):
        y = re.findall(r'\d{4}', str(p[1])); return int(y[0]), int(y[-1])
    def born(s, p): return {int(s.cats[c][1][-4:]) for c in p[4] if s.cats[c][0] == 'born'}
    def find(s, name, born=None, recent=2):
        """the one player of that name active lately (and born that year, when both sides know it); None if there is none, False if unclear"""
        c = every = [p for p in s.idx.get(norm(SPELL.get(name, name)), []) if s.years(p)[1] >= s.season - recent]
        if born: c = [p for p in c if born in s.born(p)] or [p for p in c if not s.born(p)]
        if not c and len(every) == 1 and min(abs(y - born) for y in s.born(every[0])) <= 1: c = every   # sources sometimes disagree by a year
        if len(c) > 1:
            suf = lambda x: (re.findall(r'\b(Jr|Sr|II|III|IV)\b', x) or [''])[0]
            c = [p for p in c if suf(p[0]) == suf(name)] or c
        if len(c) > 1: s.unsure.append(name); return False
        return c[0] if c else None
    def add(s, p, label, quiet=False):
        i = s.lab.get(label)
        if i is None or i in p[4]: return
        p[4].append(i); p[4].sort(); s.n[s.cats[i][0]] += 1
        if not quiet: print(f'{s.sport} add  {p[0]} | {label}')
    def drop(s, p, label):
        i = s.lab.get(label)
        if i in p[4]: p[4].remove(i); print(f'{s.sport} drop {p[0]} | {label}')
    def span(s, p):
        a, b = s.years(p)
        if b < s.season: p[1] = f'{a}–{s.season}'; s.n['span'] += 1; print(f'{s.sport} span {p[0]} to {s.season}'); s.add(p, f'played in the {s.season // 10 * 10}s')
    def tenure(s, p, n):
        """n = seasons he has played, this one included; an earlier name of the same franchise is not a second team"""
        if n >= 15: s.add(p, 'played 15 or more seasons')
        if n >= 8 and len({FRANCHISE.get(s.sport, {}).get(t, t) for t in s.teams(p)}) == 1: s.add(p, 'spent 8+ seasons and his whole career with one team')
    def teams(s, p): return {s.cats[c][1].replace('played for the ', '') for c in p[4] if s.cats[c][0] == 'team'}
    def team(s, p, nick):
        had = s.teams(p); new = nick not in had
        s.add(p, f'played for the {nick}')
        ts = s.teams(p)
        if new:
            for a in had:
                x, y = sorted([a, nick]); s.add(p, f'played for both the {x} and the {y}')
            for _, _, l in rival_cats(CODE[s.sport], ts): s.add(p, l)
            franchises = {FRANCHISE.get(s.sport, {}).get(t, t) for t in ts}
            if len(franchises) >= 3: s.add(p, 'played for 3 or more teams')
            if len(franchises) >= 8: s.add(p, 'played for 8 or more teams')
            if len(franchises) > 1: s.drop(p, 'spent 8+ seasons and his whole career with one team')
            for l in [s.cats[c][1] for c in p[4] if s.cats[c][0] == 'col']: s.add(p, f'{l} and played for the {nick}')
        if p[2] in POSTEAM[s.sport]: s.add(p, f'{POSTEAM[s.sport][p[2]]} the {nick}')
    def new(s, name, pos, labels, born=None, **bio):
        p = [name, str(s.season), pos or '', 0, []]; s.d['players'].append(p); s.index(p); s.n['players'] += 1
        for l in labels + [l for _, _, l in name_cats(name)] + [l for _, _, l in bio_cats(name, birth=born, sport=CODE[s.sport], seasons=1, y0=s.season, y1=s.season, **bio)]:
            s.add(p, l if 'alliterative' not in l else next((x for x in s.lab if 'alliterative' in x), l), True)
        if born: s.add(p, f'was born in {born}', True)
        s.add(p, f'played in the {s.season // 10 * 10}s', True)
        print(f'{s.sport} NEW  {name} {pos}', [s.cats[c][1] for c in p[4]]); return p
    def save(s, dry):
        print(f'== {s.sport}:', dict(s.n), '| unclear names:', s.unsure)
        if not dry: json.dump(s.d, open(s.path, 'w'), ensure_ascii=False, separators=(',', ':'))
# era names that are one franchise, so they don't count twice toward "N or more teams"
FRANCHISE = {'basketball': {'SuperSonics': 'Thunder', 'Bullets': 'Wizards', 'Bobcats': 'Hornets', 'Braves': 'Clippers', 'Royals': 'Kings', 'Nationals': '76ers'},
             'football': {'Oilers': 'Titans'}, 'hockey': {'Nordiques': 'Avalanche', 'Whalers': 'Hurricanes', 'North Stars': 'Stars', 'Thrashers': 'Jets', 'Coyotes': 'Utah Mammoth'},
             'baseball': {'Expos': 'Nationals', 'Indians': 'Guardians'}}

def football(repo, dry):
    import pandas as pd
    s = Sport(repo, 'football', NFL_SEASON); G = 'https://github.com/nflverse/nflverse-data/releases/download'
    t = open(f'{HERE}/nfl.py').read(); ns = {}; exec(t[t.index('def nick('):t.index('\nSB = ')] + '\n' + t[t.index("POS = {'QB'"):t.index('\nfr = ')], ns)
    rd = lambda u: pd.read_csv(io.BytesIO(raw(f'{G}/{u}')), low_memory=False)
    w, st, pl = many(rd, [f'weekly_rosters/roster_weekly_{NFL_SEASON}.csv', f'stats_player/stats_player_reg_{NFL_SEASON}.csv', 'players/players.csv'], 3)
    w = w[w.status.isin(['ACT', 'RES', 'INA', 'PUP', 'SUS', 'EXE', 'NWT', 'RSN', 'RSR']) & w.full_name.notna()]; pl = pl.drop_duplicates('gsis_id').set_index('gsis_id'); by = {}
    print('football: rosters through week', int(w.week.max()))
    for gid, g in w.groupby('gsis_id'):
        r = g.iloc[-1]; b = int(r.birth_date[:4]) if isinstance(r.birth_date, str) else None; i = pl.loc[gid] if gid in pl.index else None
        p = s.find(r.full_name, b)
        if p is None and i is not None: p = s.find(i.display_name, b)
        if p is False: continue
        if p is None:
            if s.idx.get(norm(r.full_name)) and not (r.years_exp == 0): s.unsure.append(f'{r.full_name} ({r.team}, not added)'); continue
            pos = ns['POS'].get(r.position); L = [f'played {pos}' if 'line' not in pos or pos == 'linebacker' else f'played on the {pos}'] if pos else []
            cs = colleges(r.college if isinstance(r.college, str) else i.college_name if i is not None else None); L += [f'went to {c}' for c in cs]
            if len(cs) > 1: L.append('played at more than one college (JUCO counts)')
            if i is not None and pd.notna(i.draft_year): L += [f'was drafted in {int(i.draft_year)}'] + ([f"was drafted by the {ns['nick'](i.draft_team, int(i.draft_year))}", f'was a round {int(i.draft_round)} pick'] if pd.notna(i.draft_round) else [])
            elif i is not None: L.append('went undrafted')
            p = s.new(r.full_name, ns['SHORT'].get(pos, ''), L, b, ht=r.height if pd.notna(r.height) else None, wt=r.weight if pd.notna(r.weight) else None)
        by[gid] = p; s.span(p)
        for tm in g.team.dropna().unique(): s.team(p, ns['nick'](tm, NFL_SEASON))
        for n in pd.to_numeric(g.jersey_number, errors='coerce').dropna().unique(): s.add(p, f'wore #{int(n)}')
    # seasons played, from the yearly rosters (2004 on is enough for anyone active now)
    old = pd.concat(many(lambda y: rd(f'rosters/roster_{y}.csv')[['season', 'gsis_id', 'status']], range(2004, NFL_SEASON), 4)); old = old[~old.status.isin(['CUT', 'DEV', 'RET'])]
    seas = old.groupby('gsis_id').season.nunique()
    for gid, p in by.items(): s.tenure(p, int(seas.get(gid, 0)) + 1)
    q = re.search(r'STATQ = (\[.*?\])\nSTAT', t, re.S).group(1)
    # return touchdowns from play-by-play: the season stat also counts blocked kicks and fumbles picked up, which aren't returns (Connor's audit rule)
    pb = pd.read_parquet(io.BytesIO(raw(f'{G}/pbp/play_by_play_{NFL_SEASON}.parquet')), columns=['season_type', 'return_touchdown', 'td_player_id', 'kickoff_returner_player_id', 'punt_returner_player_id', 'punt_blocked'])
    pb = pb[(pb.season_type == 'REG') & (pb.return_touchdown == 1) & (pb.punt_blocked != 1) & ((pb.td_player_id == pb.kickoff_returner_player_id) | (pb.td_player_id == pb.punt_returner_player_id))]
    for gid in pb.td_player_id.dropna().unique():
        if gid in by: s.add(by[gid], 'scored a kick or punt return touchdown')
    for col, thr, l in eval(q):
        if col == 'special_teams_tds': continue
        for gid in st.loc[pd.to_numeric(st[col], errors='coerce') >= thr, 'player_id'].dropna() if col in st else []:
            if gid in by: s.add(by[gid], l)
    s.save(dry)
    if not dry: print('football: now run scripts/verify/nfl_facts.py, which takes out teams a player never took an official snap for')

def basketball(repo, dry):
    import pandas as pd
    s = Sport(repo, 'basketball', NBA_SEASON - 1); H = 'https://raw.githubusercontent.com/sportsdataverse/'
    box = lambda y, lg='nba', c=None: pd.read_parquet(io.BytesIO(raw(f'{H}hoopR-{lg}-data/main/{lg}/player_box/parquet/player_box_{y}.parquet')), columns=c)
    b = box(NBA_SEASON); b = b[(b.minutes.fillna(0) > 0) & (b.season_type != 1)]
    r = pd.read_parquet(io.BytesIO(raw(f'{H}hoopR-nba-data/main/nba/rosters/parquet/rosters_{NBA_SEASON}.parquet'))); R = {int(x.athlete_id): x for x in r.itertuples()}
    print('basketball: games through', b.game_date.max()); by = {}; new = []
    for a, g in b.groupby('athlete_id'):
        x = R.get(int(a)); nm = g.athlete_display_name.iloc[-1]; y = int(x.date_of_birth[:4]) if x and isinstance(x.date_of_birth, str) else None
        p = s.find(nm, y)
        if p is False: continue
        if p is None: new.append((int(a), nm, y, x, g)); continue
        by[int(a)] = p; upd_nba(s, p, g)
    cols = ['season', 'athlete_id', 'minutes', 'season_type', 'team_location', 'points', 'rebounds', 'assists', 'steals', 'blocks', 'three_point_field_goals_made']
    if new:   # colleges from ESPN box scores of the last six college seasons (same athlete ids)
        C = pd.concat(many(lambda y: box(y, 'mbb', ['athlete_id', 'team_location']), range(NBA_SEASON - 6, NBA_SEASON), 3)).drop_duplicates()
        for a, nm, y, x, g in new:
            cs = [c for l in C[C.athlete_id == a].team_location for c in colleges(l)]; pos = (x.position_abbreviation if x else g.athlete_position_abbreviation.iloc[-1])[-1:]
            L = [f"played {dict(G='guard', F='forward', C='center')[pos]}"] + [f'went to {c}' for c in cs] + (['played at more than one college'] if len(set(cs)) > 1 else [])
            p = s.new(nm, pos, L, y, ht=inches(x.height) if x else None, wt=digits(x.weight) if x else None); by[a] = p; upd_nba(s, p, g)
    # career marks for players whose whole career (2002-03 on) is in the box scores
    act = {a: p for a, p in by.items() if s.years(p)[0] >= 2002 and s.years(p)[1] - s.years(p)[0] >= 5}
    z = pd.concat(many(lambda y: box(y, c=cols), range(2003, NBA_SEASON + 1), 4)); z = z[(z.season_type == 2) & z.athlete_id.isin(act) & (z.minutes.fillna(0) > 0)]
    for a, n in z.groupby('athlete_id').season.nunique().items(): s.tenure(act[a], int(n))
    t = z.groupby('athlete_id')[cols[5:]].sum()
    for col, thr, l in [('points', 20000, 'scored 20,000+ career points'), ('points', 10000, 'scored 10,000+ career points'), ('rebounds', 10000, 'grabbed 10,000+ career rebounds'),
                        ('assists', 5000, 'had 5,000+ career assists'), ('three_point_field_goals_made', 1500, 'made 1,500+ career threes'), ('blocks', 1500, 'had 1,500+ career blocks'), ('steals', 1500, 'had 1,500+ career steals')]:
        for a in t.index[t[col] >= thr]:
            if l in s.lab and s.lab[l] not in act[a][4]: print('  total', act[a][0], int(t.loc[a, col]))
            s.add(act[a], l)
    s.save(dry)
def upd_nba(s, p, g):
    s.span(p)
    for tm in g.team_name.unique(): s.team(p, tm)
    for n in g.athlete_jersey.dropna().unique():
        if str(n).isdigit(): s.add(p, f'wore #{int(n)}')

def hockey(repo, dry):
    s = Sport(repo, 'hockey', int(NHL_SEASON[:4])); A = 'https://api-web.nhle.com/v1/'; from src import NHL
    t = open(f'{HERE}/nhl.py').read(); ns = {}; exec(t[t.index("POS = {'C'"):t.index('\nt = pd')], ns)
    PROV = {'ON': 'Ontario', 'QC': 'Quebec', 'AB': 'Alberta', 'BC': 'British Columbia', 'SK': 'Saskatchewan', 'MB': 'Manitoba', 'NS': 'Nova Scotia', 'NB': 'New Brunswick', 'NL': 'Newfoundland and Labrador', 'PE': 'Prince Edward Island'}
    nick = {c: n for n, cs in NHL.items() for c in cs}; nick['WPG'] = 'Jets'; nick['CGY'] = 'Flames'
    abbr = [x['teamAbbrev']['default'] for x in js(A + 'standings/now')['standings']]
    played = collections.defaultdict(set)
    for ab, j in zip(abbr, many(lambda a: js(f'{A}club-stats/{a}/{NHL_SEASON}/2'), abbr)):
        for x in j['skaters'] + j['goalies']:
            if x['gamesPlayed']: played[x['playerId']].add(ab)
    print('hockey:', len(abbr), 'teams,', len(played), 'players with a game this season')
    for pid, j in zip(played, many(lambda i: js(f'{A}player/{i}/landing'), played)):
        nm = f"{j['firstName']['default']} {j['lastName']['default']}"; b = int(j['birthDate'][:4]); p = s.find(nm, b)
        if p is False: continue
        if p is None:
            seas = {x['season'] for x in j.get('seasonTotals', []) if x.get('leagueAbbrev') == 'NHL' and x.get('gameTypeId') == 2}
            if len(seas) > 1: s.unsure.append(f'{nm} (played before, not in our data: check spelling)'); continue
            pos = ns['POS'][j['position']]; L = [{'defense': 'played defense', 'goalie': 'was a goalie'}.get(pos, f'played {pos}')]
            sh = j.get('shootsCatches'); L.append((f"is a goalie who catches {'left' if sh == 'L' else 'right'}") if pos == 'goalie' else f"shoots {'left' if sh == 'L' else 'right'}")
            ct = j.get('birthCountry'); pv = j.get('birthStateProvince', {}).get('default')
            if ct in ns['CTRY'] and ct != 'CAN': L.append(f"was born in {ns['CTRY'][ct]}")
            if pv and ct in ('CAN', 'USA'): L.append(f"was born in {PROV.get(pv) or STATES.get(pv) or pv}")
            p = s.new(nm, ns['SHORT'][pos], L, b, ht=j.get('heightInInches'), wt=j.get('weightInPounds'))
        s.span(p)
        for ab in played[pid]: s.team(p, nick[ab])
        if j.get('sweaterNumber') and j.get('currentTeamAbbrev') in played[pid]: s.add(p, f"wore #{j['sweaterNumber']}")
        if s.season - b >= 40: s.add(p, 'played at age 40 or older')
        s.tenure(p, len({x['season'] for x in j.get('seasonTotals', []) if x.get('leagueAbbrev') == 'NHL' and x.get('gameTypeId') == 2 and x.get('gamesPlayed')}))
    s.save(dry)

MGR_SPELL = {'Tony Lovullo': 'Torey Lovullo', 'Joey Espada': 'Joe Espada', 'Skip Schumacher': 'Skip Schumaker'}   # Retrosheet spelling -> ours
def baseball(repo, dry):
    """From Retrosheet's play-by-play files (free for any use with their notice, which is on the Credits page): who played in each game and
    who managed it, so mid-season manager changes come out right. The season is posted after it ends. MLB's own data is non-commercial only."""
    s = Sport(repo, 'baseball', MLB_SEASON); Y = MLB_SEASON; C = 'https://raw.githubusercontent.com/chadwickbureau/'
    get = lambda u: raw(C + u).decode('utf-8', 'replace'); D = f'retrosheet/master/seasons/{Y}/'
    TEAM = {r[0]: ({'D-backs': 'Diamondbacks'}.get(r[3], r[3]), r[1]) for r in csv.reader(get(f'{D}TEAM{Y}').splitlines()) if len(r) > 3 and r[0] not in ('ALS', 'NLS')}
    G = list(csv.reader(get(f'{D}GL{Y}.TXT').splitlines())); MGR = {}
    for g in G:   # date, game number, visitor, home; their managers
        MGR[g[0], g[1], g[6], 0], MGR[g[0], g[1], g[6], 1] = (g[3], g[90]), (g[6], g[92])
    out = collections.defaultdict(set); names = {}; n = collections.Counter()
    for f in many(lambda t: get(f'{D}{Y}{t}.EV{TEAM[t][1]}'), sorted({g[6] for g in G})):
        for r in csv.reader(f.splitlines()):
            if r[0] == 'info' and r[1] == 'hometeam': home = r[2]
            elif r[0] == 'info' and r[1] == 'date': day = r[2].replace('/', '')
            elif r[0] == 'info' and r[1] == 'number': game = r[2]
            elif r[0] == 'info' and r[1] in ('wp', 'save') and len(r) > 2: n[r[1], r[2]] += 1
            elif r[0] in ('start', 'sub'): names[r[1]] = r[2]; out[r[1]].add(MGR[day, game, home, int(r[3])])
            elif r[0] == 'play':
                e = r[6]
                if re.match(r'(S|D|T)\d|S/|D/|T/|S$|D$|T$|DGR|HR|H\d|H/|H$', e): n['hit', r[3]] += 1
                if re.match(r'HR|H\d|H/|H$', e): n['hr', r[3]] += 1
    REG = {}
    for f in many(lambda x: get(f'register/master/data/people-{x}.csv'), '0123456789abcdef'):
        for r in csv.DictReader(f.splitlines()):
            if r['key_retro'] in names: REG[r['key_retro']] = r
    for i, nm in sorted(names.items()):
        r = REG.get(i, {}); b = int(r['birth_year']) if r.get('birth_year') else None; p = s.find(nm, b)
        if p is None and r: p = s.find(f"{r['name_first']} {r['name_last']}", b)
        if not p: s.unsure += [nm] if p is None else []; continue
        s.span(p)
        for t, m in out[i]:
            m = MGR_SPELL.get(m, m); s.team(p, TEAM[t][0]); l = f'played for manager {m}'
            l = next((x for x in s.lab if x.startswith('played for manager') and norm(x) == norm(l)), l)   # A.J. / A. J. Hinch
            if l not in s.lab: s.cats.append(['coach', l]); s.lab[l] = len(s.cats) - 1; print('new manager category', m)
            s.add(p, l)
        for ok, l in [(n['hr', i] >= 50, 'hit 50+ home runs in a season'), (n['hr', i] >= 40, 'hit 40+ home runs in a season'), (n['hit', i] >= 200, 'had 200+ hits in a season'),
                      (n['wp', i] >= 20, 'won 20+ games in a season'), (n['save', i] >= 40, 'saved 40+ games in a season'), (b and Y - b >= 40, 'played at age 40 or older')]:
            if ok: s.add(p, l)
    print('season leaders to check by eye:', {k: [(names.get(i, i), v) for (q, i), v in n.most_common() if q == k][:3] for k in ('hr', 'hit', 'wp', 'save')})
    s.save(dry)

if __name__ == '__main__':
    repo = sys.argv[1]; dry = '--dry' in sys.argv; which = [a for a in sys.argv[2:] if a != '--dry'] or ['football', 'basketball', 'hockey', 'baseball']
    for w in which: globals()[w](repo, dry)

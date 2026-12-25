"""Playoff questions by year ("played in the 2016 NBA playoffs"), added in place to the four pro sports. Adds only, new categories go at the end,
so daily openers and saved games are untouched. Safe to run again: run it after each postseason with the season constants below moved up.

Usage: python3 scripts/playoffs.py <repo> [football basketball hockey baseball] [--dry]   then set the SP sizes in index.html
Types: 'post' = 2000 and later, 'postold' = before that (asked later in a chain). Year = the year the playoffs were played, except
football, which says "season" because the games are in January.
Sources and what counts:
- hockey: NHL.com playoff stats, 1970 on. Anyone with a playoff game (the 2020 qualifying round counts, as it does for the NHL).
- baseball: Lahman (batting, pitching, fielding), 1969 on, and Retrosheet play-by-play for the latest year. Anyone who appeared in a game.
- basketball: hoopR box scores, 2002 on (nothing open lists every playoff player before that). Minutes in a playoff game; the play-in does not count.
- football: 2013 on = a snap in a playoff game (nflverse). 1970-2012 has no snap counts, so those questions ask who "was on a playoff team":
  on the roster during the season (nflverse), playoff teams from nflverse's schedule (1999 on) and
  Wikipedia (nfl_playoff_teams.txt, before that).
Needs pandas, pyarrow, pylahman."""
import collections, csv, io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, 'verify')]
import pandas as pd
from src import norm, NHL
from update_current import raw, many, Sport
NFL_LAST, NBA_LAST, NHL_LAST, MLB_LAST = 2025, 2026, 2026, 2026   # football: season; the others: year the playoffs were played
CACHE = os.environ.get('CACHE', '/tmp/hoc-playoffs'); os.makedirs(CACHE, exist_ok=True)
def get(u):
    f = os.path.join(CACHE, re.sub(r'\W+', '_', u)[-150:])
    if not os.path.exists(f):
        b = raw(u); open(f + '.part', 'wb').write(b); os.replace(f + '.part', f)
    return open(f, 'rb').read()
text = lambda u: get(u).decode('utf-8', 'replace')
frame = lambda u: pd.read_csv(io.BytesIO(get(u)), low_memory=False)
year4 = lambda x: int(str(x)[:4]) if re.match(r'\d{4}', str(x)) else None
NFLV = 'https://github.com/nflverse/nflverse-data/releases/download'

# each source gives rows: (year in the question, season the player's years use, names, birth year or None, team nicknames, id)
def hockey():
    A = 'https://api-web.nhle.com/v1/'; nick = {c: n for n, cs in NHL.items() for c in cs}
    seas = many(lambda c: (c, json.loads(get(A + f'club-stats-season/{c}'))), nick, 6)
    jobs = [(c, s['season']) for c, v in seas for s in v if 3 in s['gameTypes'] and 1970 <= s['season'] % 10000 <= NHL_LAST]
    for (c, s), j in zip(jobs, many(lambda x: json.loads(get(A + f'club-stats/{x[0]}/{x[1]}/3')), jobs, 6)):
        for x in j['skaters'] + j['goalies']:
            if x['gamesPlayed']: yield s % 10000, s // 10000, [f"{x['firstName']['default']} {x['lastName']['default']}"], None, {nick[c]}, x['playerId']

def basketball():
    H = 'https://raw.githubusercontent.com/sportsdataverse/hoopR-nba-data/main/nba/player_box/parquet/player_box_%d.parquet'
    for y, b in zip(range(2002, NBA_LAST + 1), many(lambda y: get(H % y), range(2002, NBA_LAST + 1), 4)):
        b = pd.read_parquet(io.BytesIO(b)); b = b[(b.season_type == 3) & (pd.to_numeric(b.minutes, errors='coerce').fillna(0) > 0)]
        for i, g in b.groupby('athlete_id'): yield y, y - 1, list(g.athlete_display_name.unique()), None, set(g.team_name), int(i)

def baseball():
    import pylahman; from mlb_open import nick, bio
    T = {(r.yearID, r.teamID): nick(r.name) for r in pylahman.Teams().itertuples()}; R = {}; B = bio()
    P = {r.playerID: r for r in pylahman.People().drop_duplicates('playerID').itertuples()}
    for t in (pylahman.BattingPost(), pylahman.PitchingPost(), pylahman.FieldingPost()):
        for r in t[t.yearID >= 1969].itertuples():
            if r.G > 0: R.setdefault((int(r.yearID), r.playerID), set()).add(T[r.yearID, r.teamID])
    for (y, i), ts in R.items():
        p = P[i]; b = B.get(p.retroID, {})
        yield y, y, [f'{p.nameFirst} {p.nameLast}', f"{b.get('usename')} {b.get('lastname')}"], int(p.birthYear) if p.birthYear == p.birthYear else None, ts, i
    have = max(y for y, _ in R)
    for y in range(have + 1, MLB_LAST + 1):
        D = f'https://raw.githubusercontent.com/chadwickbureau/retrosheet/master/seasons/{y}/'; O = {}
        tm = {r[0]: {'D-backs': 'Diamondbacks'}.get(r[3], r[3]) for r in csv.reader(text(f'{D}TEAM{y}').splitlines()) if len(r) > 3}
        for f in [f'{l}{r}' for l in ('AL', 'NL') for r in ('W1', 'W2', 'D1', 'D2', 'CS')] + ['WS']:
            for r in csv.reader(text(f'{D}{y}{f}.EVE').splitlines()):
                if r[0] == 'info' and r[1] == 'visteam': v = r[2]
                elif r[0] == 'info' and r[1] == 'hometeam': h = r[2]
                elif r[0] in ('start', 'sub'): O.setdefault(r[1], (r[2], set()))[1].add(tm[(v, h)[int(r[3])]])
        for i, (n, ts) in O.items():
            b = B.get(i, {}); yield y, y, [n, f"{b.get('usename')} {b.get('lastname')}"], year4(b.get('birthdate')), ts, i

def football():
    t = open(f'{HERE}/nfl.py').read(); ns = {}; exec(t[t.index('def nick('):t.index('\nSB = ')], ns); nick = ns['nick']
    ros = {y: f'{NFLV}/rosters/roster_{y}.csv' if y < 2002 else f'{NFLV}/weekly_rosters/roster_weekly_{y}.csv' for y in range(1970, 2013)}
    snap = {y: f'{NFLV}/snap_counts/snap_counts_{y}.csv' for y in range(2013, NFL_LAST + 1)}
    many(get, [*ros.values(), *snap.values()], 6)
    g = frame('https://raw.githubusercontent.com/nflverse/nfldata/master/data/games.csv'); g = g[g.game_type != 'REG']; IN = playoff_teams()
    for y in range(1999, 2013):
        x = g[g.season == y]; a = {nick(t, y) for t in [*x.away_team, *x.home_team]}
        assert y > 2001 or a == IN[y], (y, a ^ IN[y])   # Wikipedia and nflverse agree where both exist
        IN[y] = a
    for y, u in ros.items():
        r = frame(u); r = r[r.status.isin(['ACT', 'INA', 'RES', 'PUP', 'TRC', 'TRD', 'TRT']) & r.full_name.notna()]
        r = r.assign(nk=[nick(t, y) for t in r.team]); r = r[r.nk.isin(IN[y])]; assert r.nk.nunique() == len(IN[y]), (y, IN[y] - set(r.nk))
        for (i, _), z in r.groupby([r.gsis_id.fillna(r.full_name), 'full_name']): yield y, y, [z.full_name.iloc[0]], year4(z.birth_date.iloc[0]), set(z.nk), i
    pl = frame(f'{NFLV}/players/players.csv').drop_duplicates('pfr_id').set_index('pfr_id')
    for y, u in snap.items():
        s = frame(u); s = s[(s.game_type != 'REG') & (s.offense_snaps + s.defense_snaps + s.st_snaps > 0)]
        for i, z in s.groupby('pfr_player_id'):
            p = pl.loc[i] if i in pl.index else None
            yield y, y, [z.player.iloc[0]] + ([p.display_name, f'{p.common_first_name} {p.last_name}'] if p is not None else []), year4(p.birth_date) if p is not None else None, {nick(t, y) for t in z.team}, i

def playoff_teams():   # {season: nicknames}, 1970-2001
    return {int(l[:4]): set(l[6:].strip().split(', ')) for l in open(f'{HERE}/nfl_playoff_teams.txt') if l[0] != '#'}

LABEL = {'football': lambda y: f'played in the NFL playoffs in the {y} season' if y >= 2013 else f'was on an NFL playoff team in the {y} season', 'basketball': lambda y: f'played in the {y} NBA playoffs',
         'hockey': lambda y: f'played in the {y} Stanley Cup playoffs', 'baseball': lambda y: f'played in the {y} MLB playoffs'}
SOURCE = {'football': football, 'basketball': basketball, 'hockey': hockey, 'baseball': baseball}

# source ids settled by hand: another spelling, a same-name teammate, or a player who joined that team only for the playoffs -> (our name, birth year)
HAND = {'basketball': {24: ('Darrell Armstrong', 1968), 543: ('Stanislav Medvedenko', 1979), 972: ('Wang Zhizhi', 1977), 1042: ('Charles Smith', 1975), 2175: ('Mike Sweetney', 1982), 2450: ('D.J. Mbenga', 1980),
                       2444: ('J.R. Smith', 1985), 2447: ('Vassilis Spanoulis', 1982), 3058: ('Walter Herrmann', 1979), 3414: ('Ömer Aşık', 1986), 4280: ('Jerome Jordan', 1986), 532: ('Tracy McGrady', 1979),
                       2819: ('Dwayne Jones', 1983), 6546: ('Gustavo Ayón', 1985), 6644: ('Scott Machado', 1990), 2585629: ('Gigi Datome', 1987), 2282117: ('John Holland', 1988), 4000: ('Ty Lawson', 1987),
                       3133874: ('Jaylen Adams', 1996), 6474: ('Tristan Thompson', 1991), 2991274: ('Shaquille Harrison', 1993), 4683771: ('Ron Holland', 2005)},
        'hockey': {8480012: ('Elias Pettersson', 1998), 8444894: ('Greg Adams', 1963), 8444898: ('Greg Adams', 1960), 8446178: ('Alain Cote', 1957), 8449275: ('Richard Martin', 1951), 8460595: ('Nisse Ekman', 1976)}}

def run(repo, sport, dry):
    s = Sport(repo, sport, 0); seen = {}; miss = []; got = collections.defaultdict(set)
    rows = list(SOURCE[sport]())
    for y, season, names, born, teams, i in rows:
        c = {id(p): p for n in names for p in s.idx.get(norm(n), [])}.values()
        inspan = [p for p in c if s.years(p)[0] - 1 <= season <= s.years(p)[1] + 1]
        def on(p): return any(t in s.teams(p) for t in teams)
        exact = [p for p in inspan if born and born in s.born(p)]
        tries = [[p for p in exact if on(p)], [p for p in inspan if on(p) and (not born or not s.born(p) or min(abs(born - b) for b in s.born(p)) <= 1)]]
        if sport != 'football' or y >= 2013: tries.append(exact)   # they played, even if our teams or the source's team are off
        hit = next((t for t in tries if t), [])
        if i in HAND.get(sport, {}): n, b = HAND[sport][i]; hit = [p for p in s.d['players'] if p[0] == n and b in s.born(p)]; assert len(hit) == 1, (n, b, len(hit))
        if len(hit) == 1 or (hit and hit[0] in exact):   # two with the same name, team and birth year = one person listed twice
            for p in hit: got[y].add(id(p)); seen.setdefault(i, set()).add(id(p))
        else: miss.append((y, names[0], born, sorted(teams), len(hit), [(p[0], p[1], sorted(s.born(p)), sorted(s.teams(p))) for p in c][:3], i))
    ours = collections.defaultdict(set)
    for i, v in seen.items():
        for k in v: ours[k].add(i)
        if len(v) > 1: print('one source player matched two of ours:', i, [next(p[:2] for p in s.d['players'] if id(p) == k) for k in v])
    by = {id(p): p for p in s.d['players']}
    for k, v in ours.items():
        if len({str(x) for x in v if sum(c.isdigit() for c in str(x)) == max(sum(c.isdigit() for c in str(z)) for z in v)}) > 1: print('two source players matched the same one of ours:', by[k][0], by[k][1], v)
    for y in sorted(got):
        l = LABEL[sport](y)
        if l not in s.lab: s.cats.append(['post' if y >= 2000 else 'postold', l]); s.lab[l] = len(s.cats) - 1
        for k in got[y]: s.add(by[k], l, True)
    print(sport, len(rows), 'player-years,', len(miss), 'not matched;', {y: len(v) for y, v in sorted(got.items())})
    json.dump(miss, open(f'{CACHE}/miss_{sport}.json', 'w'), ensure_ascii=False, indent=0)
    s.save(dry)

if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--dry']
    for sp in a[1:] or SOURCE: run(a[0], sp, '--dry' in sys.argv)

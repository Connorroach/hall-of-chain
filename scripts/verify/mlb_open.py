"""Baseball facts from open sources only: Lahman (pip install pylahman, CC BY-SA) for finished seasons, Retrosheet's play-by-play files and
biographies for the current one. MLB's own API is limited to personal, non-commercial, non-bulk use, so nothing here calls it."""
import collections, csv, functools, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from update_current import raw, many
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from src import norm
RS = 'https://raw.githubusercontent.com/chadwickbureau/retrosheet/master/'
POS = {1: 'pitcher', 2: 'catcher', 3: 'first base', 4: 'second base', 5: 'third base', 6: 'shortstop', 7: 'outfield', 8: 'outfield', 9: 'outfield', 10: 'designated hitter'}
COL = {'G_p': 1, 'G_c': 2, 'G_1b': 3, 'G_2b': 4, 'G_3b': 5, 'G_ss': 6, 'G_of': 7, 'G_dh': 10}
NICK = {'Los Angeles Angels of Anaheim': 'Angels', "Houston Colt .45's": 'Colt .45s', 'Tampa Bay Devil Rays': 'Rays', 'Arizona Diamondbacks': 'Diamondbacks'}
def nick(name): return NICK.get(name) or next((m for m in ('Red Sox', 'White Sox', 'Blue Jays') if name.endswith(m)), name.split()[-1])
def rows(text): return csv.reader(text.splitlines())

@functools.lru_cache(None)
def bio(): return {r['id']: r for r in csv.DictReader(raw(RS + 'reference/biofile0.csv').decode('utf-8', 'replace').splitlines())}

@functools.lru_cache(None)
def season(year):
    """This season from Retrosheet: {player id: (name, {teams}, Counter of games by position)}."""
    get = lambda u: raw(f'{RS}seasons/{year}/{u}').decode('utf-8', 'replace')
    T = {r[0]: ({'D-backs': 'Diamondbacks'}.get(r[3], r[3]), r[1]) for r in rows(get(f'TEAM{year}')) if len(r) > 3 and r[0] not in ('ALS', 'NLS')}
    out = {}
    for f in many(lambda t: get(f'{year}{t}.EV{T[t][1]}'), sorted(T)):
        for r in rows(f):
            if r[0] == 'id': seen = set()
            elif r[0] == 'info' and r[1] in ('visteam', 'hometeam'): side = {**(side if r[1] == 'hometeam' else {}), '01'[r[1] == 'hometeam']: r[2]}
            elif r[0] in ('start', 'sub'):
                o = out.setdefault(r[1], (r[2], set(), collections.Counter())); o[1].add(T[side[r[3]]][0]); p = POS.get(int(r[5]))
                if p and (r[1], p) not in seen: seen.add((r[1], p)); o[2][p] += 1
    return out

@functools.lru_cache(None)
def players(year=2026):
    """[{names, bref (Lahman id), retro, seasons: {(team, year)}, pos: Counter, debut}] for everyone who appeared in a game. A season counts for the
    team's name that year and for the franchise's current name (Connor's franchise rule)."""
    import pylahman, pandas as pd
    t = pylahman.Teams(); now = t.sort_values('yearID').groupby('franchID').last().name.map(nick).to_dict()
    lab = {(r.yearID, r.teamID): {nick(r.name), now[r.franchID]} for r in t.itertuples()}; P = {}; B = bio()
    for r in pylahman.People().drop_duplicates('playerID').itertuples():
        b = B.get(r.retroID, {}); g = str(r.nameGiven).split(' ')[0]
        P[r.playerID] = {'names': {norm(f'{r.nameFirst} {r.nameLast}'), norm(f'{g} {r.nameLast}'), norm(f"{b.get('usename')} {b.get('lastname')}")}, 'bref': r.playerID,
                         'show': f'{r.nameFirst} {r.nameLast}', 'retro': r.retroID, 'seasons': set(), 'pos': collections.Counter()}
    for r in pylahman.Appearances().itertuples():
        p = P[r.playerID]; p['seasons'] |= {(n, int(r.yearID)) for n in lab.get((r.yearID, r.teamID), ())}
        for c, k in COL.items():
            v = getattr(r, c, 0)
            if not pd.isna(v): p['pos'][POS[k]] += int(v)
    by = {p['retro']: p for p in P.values() if isinstance(p['retro'], str)}
    for i, (nm, teams, pos) in season(year).items():
        b = B.get(i, {}); p = by.get(i) or P.setdefault(i, {'names': set(), 'show': nm, 'retro': i, 'bref': None, 'seasons': set(), 'pos': collections.Counter()})
        p['names'] |= {norm(nm), norm(f"{b.get('usename')} {b.get('lastname')}")}; p['seasons'] |= {(n, year) for n in teams}; p['pos'] += pos
    out = [p for p in P.values() if p['seasons']]
    for p in out: p['debut'] = min(y for _, y in p['seasons']); p['last'] = max(y for _, y in p['seasons'])
    return out

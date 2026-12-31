"""Football facts re-checked against nflverse for every player (started from Connor's audit of Dec 30 2026). Safe to re-run; run after update_current.py or a rebuild.
Adds, only with proof: teams, draft year / team / round / pick, colleges, head coaches, jersey numbers, 15+ seasons, 3 decades, one-team careers.
Removes: "went undrafted" for drafted players, one-team careers with a second team, and the answers of players who never got into a game (below).
Proof that he played for a team: season rosters before 2002, official stats from 1999, snap counts from 2013; for 2002-12 also a week on the active roster inside
his career span in kaggle_nfl_players.csv (a list of players who got into a game).
Snap rule (Connor 2026-12-31): from 2013 on, a team he never took an official snap for does not count, and the game says "X never played an official snap for the Y".
Those teams are kept in p[6] (category numbers of "played for the Y"). Someone with no snap for anybody keeps only college and draft answers, like current college players.
Franchises count under every name (Oilers draftees are Titans draftees; the 1997-98 Tennessee Oilers are also Oilers).
Then run: assistant_coaches.py, fixes/2026-12-30-moved-teams.py, fixes/2026-12-24-structure.py, and set the SP size.
Usage: python3 scripts/verify/nfl_facts.py <repo> [--dry] [--log file.csv]     (needs pandas; downloads about 700 MB into $CACHE/nflverse)"""
import collections as C, concurrent.futures as cf, csv, html, json, os, re, sys, time, urllib.request
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']
from src import norm
from common import colleges, name_cats
NOW = 2026; SNAP0 = 2013
DIR = os.environ.get('CACHE', '/tmp/hoc-verify') + '/nflverse'; URL = 'https://github.com/nflverse/nflverse-data/releases/download/'
T0 = open(HERE + '/../nfl.py').read(); ns = {}
exec(T0[T0.index('def nick('):T0.index('\nSB = ')] + '\n' + T0[T0.index("POS = {'QB'"):T0.index('\nfr = ')], ns); nick, POS, SHORT = ns['nick'], ns['POS'], ns['SHORT']
IN, OUT_ = {'S', 'ACT'}, {'RES', 'INA', 'PUP', 'SUS', 'EXE', 'NWT', 'RSN', 'RSR'}
ONE = 'spent 8+ seasons and his whole career with one team'
_s = open(HERE + '/college_facts.py').read(); SCHOOL = dict(eval(_s[_s.index("SAME = {") + 7:_s.index("\ndef get(")])['football'])   # schools listed under two names
KEEP = {'col', 'hstate', 'transfer', 'natty', 'heis', 'dyear', 'dteam', 'dround', 'pick', 'pick1', 'dtrade', 'coach'}   # coach: only his college ones
SURE = []   # schools only the NFL's own list has (it mixes up Florida and Florida State, for one): logged, not added
def BOTH(D):
    if not hasattr(D, 'both'): D.both = [(l, *m.groups()) for l in D.lab for m in [re.match('played for both the (.+) and the (.+)$', l)] if m]
    return D.both
def PAIR(D):   # position + team, college + team
    if not hasattr(D, 'pair'):
        from extra_cats import POS as PT
        D.pair = [(l, l[len(v) + 5:], k) for l in D.lab for k, v in PT['football'].items() if l.startswith(v + ' the ')]
        D.pair += [(l, m[2], m[1]) for l in D.lab for m in [re.match('(went to .+) and played for the (.+)$', l)] if m]
        D.gone = C.defaultdict(set)
        for a, i, l, w in D.log:
            if a == 'drop' and l.startswith('played for the '): D.gone[i].add(l[15:])
    return D.pair
def fetch(f):
    p = f'{DIR}/{f.split("/")[-1]}'
    if not os.path.exists(p) or os.path.getsize(p) < 100: urllib.request.urlretrieve(URL + f, p)
    return p
def rd(a):
    p, cols = a; return pd.read_csv(p, low_memory=False, usecols=lambda x: x in cols)
def people():
    os.makedirs(DIR, exist_ok=True)
    fs = {'s': [f'rosters/roster_{y}.csv' for y in range(1920, 2002)], 'w': [f'weekly_rosters/roster_weekly_{y}.csv' for y in range(2002, NOW + 1)],
          'st': [f'stats_player/stats_player_week_{y}.csv' for y in range(1999, NOW + 1)], 'sn': [f'snap_counts/snap_counts_{y}.csv' for y in range(SNAP0, NOW + 1)],
          'x': ['players/players.csv', 'draft_picks/draft_picks.csv', 'schedules/games.csv']}
    with cf.ThreadPoolExecutor(8) as ex: got = {k: list(ex.map(fetch, v)) for k, v in fs.items()}
    rc = {'season', 'team', 'position', 'jersey_number', 'full_name', 'gsis_id', 'birth_date', 'status', 'week'}
    sc = {'player', 'pfr_player_id', 'team', 'season', 'offense_snaps', 'defense_snaps', 'st_snaps'}
    with cf.ProcessPoolExecutor(4) as ex:
        s = pd.concat(ex.map(rd, [(p, rc) for p in got['s']])); w = pd.concat(ex.map(rd, [(p, rc) for p in got['w']]))
        st = pd.concat(ex.map(rd, [(p, {'player_id', 'player_display_name', 'season', 'team'}) for p in got['st']])).dropna().drop_duplicates()
        sn = pd.concat(ex.map(rd, [(p, sc) for p in got['sn']]))
    sn = sn[(sn.offense_snaps.fillna(0) + sn.defense_snaps.fillna(0) + sn.st_snaps.fillna(0)) > 0].drop_duplicates(['player', 'pfr_player_id', 'team', 'season'])
    s['status'] = 'S'; s['week'] = 0; d = pd.concat([s, w]); d = d[d.full_name.notna() & d.team.notna()]
    d['key'] = d.gsis_id.where(d.gsis_id.notna(), d.full_name + '|' + d.birth_date.fillna('?'))
    games = list(csv.DictReader(open(got['x'][2], encoding='utf-8'))); week, head = {}, C.defaultdict(set)
    for g in games:
        for t, c in ((g['home_team'], g['home_coach']), (g['away_team'], g['away_coach'])):
            if c: y = int(g['season']); n = nick(t, y); week[n, y, int(g['week'])] = c; head[n, y].add(c)
    Q = C.defaultdict(lambda: dict(names=set(), born=set(), act=C.defaultdict(set), res=C.defaultdict(set), dev=C.defaultdict(set), num=C.defaultdict(set), coach=C.defaultdict(set), pos=set(), played=C.defaultdict(set), codes=set(), col=None))
    U = lambda f, *x: f[['key', *x]].dropna().drop_duplicates().itertuples(index=False)
    for k, n in U(d, 'full_name'): Q[k]['names'].add(n)
    for k, n in U(d, 'birth_date'): Q[k]['born'].add(n[:4])
    for k, p in U(d, 'position'):
        if p in POS: Q[k]['pos'].add(SHORT[POS[p]])
    for k, t, y, x in U(d, 'team', 'season', 'status'):
        y = int(y); n = nick(t, y); q = Q[k]; q['codes'].add((t, y))
        if n: q['act' if x in IN else 'res' if x in OUT_ else 'dev'][n].add(y)
    a = d[d.status.isin(IN)]
    for k, x, t, y in U(a, 'jersey_number', 'team', 'season'):
        x = pd.to_numeric(x, errors='coerce')
        if 0 < x < 100: Q[k]['num'][int(x)].add((nick(t, int(y)), int(y)))
    for k, t, y, wk in U(a[a.season >= 2002], 'team', 'season', 'week'):
        c = week.get((nick(t, int(y)), int(y), int(wk)))
        if c: Q[k]['coach'][c].add((nick(t, int(y)), int(y)))
    pl = pd.read_csv(got['x'][0], low_memory=False); pf = {}
    for r in pl[pl.gsis_id.notna()].itertuples():
        if isinstance(r.pfr_id, str): pf[r.pfr_id] = r.gsis_id
        if r.gsis_id in Q:
            q = Q[r.gsis_id]; q['names'].add(str(r.display_name)); q['col'] = r.college_name if isinstance(r.college_name, str) else None
            if isinstance(r.birth_date, str): q['born'].add(r.birth_date[:4])
    byname = C.defaultdict(set)   # name -> (team, season) with stats or snaps, for players whose ids do not line up
    for g, n, y, t in st[['player_id', 'player_display_name', 'season', 'team']].itertuples(index=False):
        t = nick(t, int(y)); byname[norm(n)].add((t, int(y)))
        if g in Q: Q[g]['played'][t].add(int(y))
    for g, n, y, t in sn[['pfr_player_id', 'player', 'season', 'team']].itertuples(index=False):
        t = nick(t, int(y)); byname[norm(n)].add((t, int(y))); g = pf.get(g)
        if g in Q: Q[g]['played'][t].add(int(y))
    return Q, head, byname, list(csv.DictReader(open(got['x'][1], encoding='utf-8')))

class Data:
    def __init__(s, repo):
        s.path = f'{repo}/data/football.json'; s.d = json.load(open(s.path, encoding='utf-8')); s.C, s.P = s.d['cats'], s.d['players']
        s.lab = {l: i for i, (t, l) in enumerate(s.C)}; s.log = []; s.reindex()
    def reindex(s):
        s.ix = C.defaultdict(set)
        for i, p in enumerate(s.P):
            if not s.college(i):
                for n in s.names(i): s.ix[norm(n)].add(i)
    def college(s, i): return s.P[i][1].startswith('College')
    def names(s, i): p = s.P[i]; return [p[0]] + ([a for a in p[5].split(' / ') if a] if len(p) > 5 and p[5] else [])
    def yrs(s, i): y = re.findall(r'\d{4}', s.P[i][1]); return int(y[0]), int(y[-1])
    def of(s, i, *t): return [s.C[c][1] for c in s.P[i][4] if s.C[c][0] in t]
    def has(s, i, l): return s.lab.get(l, -1) in s.P[i][4]
    def add(s, i, l, why):
        c = s.lab.get(l)
        if c is None or s.C[c][0] == 'x' or c in s.P[i][4]: return
        s.P[i][4] = sorted(s.P[i][4] + [c]); s.log.append(('add', i, l, why))
    def drop(s, i, l, why):
        c = s.lab.get(l)
        if c in s.P[i][4]: s.P[i][4] = [x for x in s.P[i][4] if x != c]; s.log.append(('drop', i, l, why))
seasons = lambda q: {y for a in ('act', 'res') for v in q[a].values() for y in v}
def match(D, Q):
    """nflverse person -> entry, one to one; namesakes are told apart by birth year and position, and left alone when that is not enough"""
    E, W = {}, C.defaultdict(set)
    for k, q in Q.items():
        se = seasons(q) or {y for v in q['dev'].values() for y in v}
        if not se: continue
        es = {i for n in q['names'] for i in D.ix.get(norm(n), ()) if D.yrs(i)[0] <= max(se) + 1 and D.yrs(i)[1] >= min(se) - 1}
        b = {i: {l[-4:] for l in D.of(i, 'born')} for i in es}
        E[k] = {i for i in es if b[i] & q['born']} or {i for i in es if not b[i] or not q['born']}
        for i in E[k]: W[i].add(k)
    M = {}
    for k, v in E.items():
        pos = lambda i, q: D.P[i][2] in q['pos']
        if len(v) > 1: v = {i for i in v if pos(i, Q[k])}
        if len(v) != 1: continue
        i = next(iter(v)); real = lambda q: bool(seasons(q) or q['played'])
        if any(o != k and (real(Q[o]) or not real(Q[k])) and (len(E[o]) == 1 or pos(i, Q[o])) for o in W[i]): continue
        M[k] = i
    return M, E, W

def main():
    repo = sys.argv[1]; dry = '--dry' in sys.argv; logf = sys.argv[sys.argv.index('--log') + 1] if '--log' in sys.argv else None
    now = [f'weekly_rosters/roster_weekly_{NOW}.csv', f'stats_player/stats_player_week_{NOW}.csv', f'snap_counts/snap_counts_{NOW}.csv', 'players/players.csv']
    for f in now:   # this season's files change every week
        p = f'{DIR}/{f.split("/")[-1]}'
        if os.path.exists(p) and time.time() - os.path.getmtime(p) > 43200: os.remove(p)
    Q, head, byname, picks = people(); D = Data(repo)
    M, E, W = match(D, Q)
    for i, p in enumerate(D.P):   # schools under two names; someone listed under both went to one school, not two
        for a in [c for c in D.of(i, 'col') if c[8:] in SCHOOL]:
            both = D.has(i, 'went to ' + SCHOOL[a[8:]]); D.drop(i, a, 'same school'); D.add(i, 'went to ' + SCHOOL[a[8:]], 'same school')
            if both and len(D.of(i, 'col')) == 1 and not D.college(i): D.drop(i, 'played at more than one college (JUCO counts)', 'same school twice')
    KG = C.defaultdict(list)
    for r in csv.DictReader(open(HERE + '/../kaggle_nfl_players.csv', encoding='utf-8', errors='replace')):
        if r['debut'].isdigit() and r['last'].isdigit(): KG[norm(r['name'])].append((int(r['debut']), int(r['last'])))
    T = 'played for the '; FR = lambda ts: {'Titans' if t == 'Oilers' else t for t in ts}
    def proof(k):
        """team -> seasons he certainly played for it"""
        q = Q[k]; se = seasons(q) or {0}; g = C.defaultdict(set)
        span = [x for n in q['names'] for x in KG.get(norm(n), ()) if x[0] <= max(se) + 1 and x[1] >= min(se) - 1]
        for n, ys in q['played'].items():
            on = q['act'].get(n, set()) | q['res'].get(n, set()) | q['dev'].get(n, set()); g[n] |= {y for y in ys if y in on or y < 2002}
        for n, ys in q['act'].items(): g[n] |= {y for y in ys if y < 1999 or (y < SNAP0 and any(a <= y <= b for a, b in span))}
        if {t for t, y in q['codes'] if t == 'TEN' and y in (1997, 1998)}: g['Oilers'] |= {y for y in (1997, 1998) if y in g.get('Titans', ())}
        return {n: y for n, y in g.items() if n and y}
    # ---- coaches: who was on which staff (head coaches from the schedule, everyone else from Wikipedia)
    src = open(HERE + '/assistant_coaches.py').read(); aux = {'re': re}; exec(src[src.index('NFL = {}'):src.index('# ---- rosters')], aux)
    staff = C.defaultdict(set); school = C.defaultdict(list)
    for (n, y), cs in head.items(): staff[n, y] |= cs
    for f in ('stints_football.txt', 'college_football.txt'):
        for l in open(f'{HERE}/coaches/{f}', encoding='utf-8'):
            if l.startswith('#') or not l.strip(): continue
            x = [z.strip() for z in l.split(' | ')]; a, b = map(int, x[-1 if len(x) == 3 else 3].split('-')); n = aux['nfl_team'](x[1], x[2]) if len(x) > 3 else None
            if n: [staff[n, y].add(x[0]) for y in range(a, b + 1)]
            else: school[x[0]].append((norm(x[1]), norm(x[2]) if len(x) > 3 else '', a, b))
    AL = {'pitt': 'pittsburgh', 'olemiss': 'mississippi', 'uconn': 'connecticut', 'umass': 'massachusetts', 'ucf': 'centralflorida', 'smu': 'southernmethodist', 'tcu': 'texaschristian', 'byu': 'brighamyoung', 'lsu': 'louisianastate', 'ncstate': 'northcarolinastate'}
    def college_coach(i, c, y0):
        cs = {norm(l[8:]) for l in D.of(i, 'col')}; cs |= {AL[x] for x in cs if x in AL}
        return any((s in cs or any(k and k.startswith(x) for x in cs)) and a <= y0 and b >= y0 - 7 for s, k, a, b in school.get(c, ()))
    # ---- draft records
    CODE = {'GNB': 'GB', 'KAN': 'KC', 'NOR': 'NO', 'SFO': 'SF', 'NWE': 'NE', 'TAM': 'TB', 'SDG': 'SD', 'LVR': 'LV', 'LAR': 'LA', 'PHO': 'ARI', 'RAM': 'LA', 'RAI': 'OAK'}
    byid, bypick = C.defaultdict(list), C.defaultdict(list)
    for r in picks:
        y = int(r['season']); r = dict(r, y=y, rd=int(r['round']), pk=int(r['pick']), nick=nick(CODE.get(r['team'], r['team']), y), pos=SHORT.get(POS.get(r['position']), r['position']))
        if r['gsis_id'].startswith('00-'): byid[r['gsis_id']].append(r)
        else: bypick[norm(r['pfr_player_name'])].append(r)
    def drafts(k, q):
        if byid.get(k): return byid[k]
        if not q['born'] or not seasons(q): return []
        y0 = min(seasons(q)); b = {int(x) for x in q['born']}
        r = [x for n in q['names'] for x in bypick.get(norm(n), ()) if x['y'] - 1 <= y0 <= x['y'] + 4 and any(20 <= x['y'] - z <= 27 for z in b) and x['pos'] in q['pos']]
        r = list({(x['y'], x['pk']): x for x in r}.values()); return r if len(r) == 1 else []
    # ==== every player nflverse and the game agree on
    for k, i in sorted(M.items(), key=lambda x: x[1]):
        q = Q[k]; g = proof(k); p = D.P[i]
        if g and not D.of(i, 'letter') and p[1][:4] >= '2013':   # had no snap at an earlier run, has one now: give him his name, position and age answers back
            y0, y1 = D.yrs(i); ps = next((a for a, b in SHORT.items() if b == p[2]), None)
            for l in [l for _, _, l in name_cats(p[0])] + [f'was born in {min(q["born"])}'] * (len(q['born']) == 1) + ([f'played on the {ps}' if ps.endswith(' line') else f'played {ps}'] if ps else []):
                D.add(i, l if 'alliterative' not in l else next(x for x in D.lab if 'alliterative' in x), 'plays now')
        for n, ys in g.items(): D.add(i, T + n, f'{n} {min(ys)}')
        for x, v in q['num'].items():
            ok = [y for n, y in v if y in g.get(n, ())]
            if ok: D.add(i, f'wore #{x}', f'{min(ok)} roster')
        for c, v in q['coach'].items():
            ok = [(n, y) for n, y in v if y in g.get(n, ())]
            if ok: D.add(i, f'played for coach {c}', '%s %s' % min(ok))
        for n, ys in g.items():
            for y in ys:
                if y >= 1999 and y in q['played'].get(n, ()) and len(head[n, y]) == 1: D.add(i, f'played for coach {min(head[n, y])}', f'{n} {y}')
        for r in drafts(k, q):
            w = f"{r['y']} round {r['rd']}, pick {r['pk']}, {r['team']}"; D.drop(i, 'went undrafted', w)
            for ok, l in ((1, f"was drafted in {r['y']}"), (1, f"was drafted by the {r['nick']}"), (r['team'] == 'TEN' and r['y'] < 1999, 'was drafted by the Oilers'), (r['rd'] == 1, 'was a first-round pick'),
                          (r['rd'] > 1, f"was a round {r['rd']} pick"), (r['rd'] >= 7, 'was picked in the 7th round or later'), (r['pk'] == 1, 'was a No. 1 overall pick'), (r['pk'] <= 5, 'was a top-5 pick'), (r['pk'] <= 10, 'was a top-10 pick')):
                if ok: D.add(i, l, w)
        cs = list(dict.fromkeys(SCHOOL.get(c, c) for c in colleges(html.unescape(q['col'] or ''))))
        if cs and not D.of(i, 'col'): D.add(i, f'went to {cs[0]}', f"nflverse: {q['col']}"); cs = cs[1:]
        SURE.extend((i, c, q['col']) for c in cs if f'went to {c}' in D.lab and not D.has(i, f'went to {c}'))
        al = set().union(*g.values()) if g else set()
        for dec in {y // 10 * 10 for y in al}: D.add(i, f'played in the {dec}s', f'{min(y for y in al if y // 10 * 10 == dec)}')
        if len(al) >= 15: D.add(i, 'played 15 or more seasons', f'{len(al)} seasons')
        if len({y // 10 for y in al}) >= 3: D.add(i, 'played in 3 different decades', f'{min(al)}-{max(al)}')
        f = FR(g); every = {nick(t, y) for t, y in q['codes']}
        if len(f) > 1: D.drop(i, ONE, ', '.join(sorted(f)))
        elif len(f) == 1 and len(al) >= 8 and None not in every and len(FR(every)) == 1 and len(FR(l[len(T):] for l in D.of(i, 'team'))) == 1: D.add(i, ONE, f'{len(al)} seasons')
    for i in range(len(D.P)):
        if D.has(i, 'was drafted by the Oilers'): D.add(i, 'was drafted by the Titans', 'Oilers')
    # ==== the snap rule
    never = 0
    for i, p in enumerate(D.P):
        if D.college(i) or not W.get(i): continue
        ks = [M_k for M_k in W[i] if M.get(M_k) == i]
        if len(ks) != 1: continue
        q = Q[ks[0]]; yrs = C.defaultdict(set)
        for a in ('act', 'res', 'dev'):
            for n, y in q[a].items(): yrs[n] |= y
        hits = {t for n in D.names(i) for t in byname.get(norm(n), ())}
        no = [n for n, ys in yrs.items() if min(ys) >= SNAP0 and n not in q['played'] and not any((n, y) in hits for y in range(min(ys) - 1, max(ys) + 2))]
        if len(p) > 6: del p[6]
        if not no: continue
        while len(p) < 6: p.append('')
        p.append(sorted(D.lab[T + n] for n in no)); y0 = min(min(y) for y in yrs.values())
        gone = [n for n in no if D.has(i, T + n)]; nobody = not q['played'] and len(no) == len(yrs) and y0 >= SNAP0
        for n in gone: D.drop(i, T + n, 'no official snap')
        if nobody:
            never += 1; p[3] = 0
            for l in [D.C[c][1] for c in p[4] if D.C[c][0] not in KEEP]: D.drop(i, l, 'no official snap for anybody')
            for l in D.of(i, 'coach'):
                if not college_coach(i, l[len('played for coach '):], y0): D.drop(i, l, 'no official snap for anybody')
        elif gone:
            g = proof(ks[0]); mine = {c for n, ys in g.items() for y in ys for c in staff[n, y]} | {c for n, ys in q['played'].items() for y in ys for c in staff[n, y]}
            for c in {c for n in gone for y in yrs[n] for c in staff[n, y]} - mine:
                if D.has(i, f'played for coach {c}') and not college_coach(i, c, D.yrs(i)[0]): D.drop(i, f'played for coach {c}', 'only through ' + ', '.join(gone))
    print(never, 'players never took an official snap')
    # ==== questions made of other answers follow
    for i, p in enumerate(D.P):
        if D.college(i): continue
        ts = {l[len(T):] for l in D.of(i, 'team')}; cols = set(D.of(i, 'col')); no = {D.C[c][1][len(T):] for c in p[6]} if len(p) > 6 else set()
        for l, a, b in BOTH(D):
            if a in ts and b in ts: D.add(i, l, 'both teams')
            elif {a, b} & no: D.drop(i, l, 'no official snap')
        for l, t, x in PAIR(D):
            if t in ts and (x == p[2] or x in cols): D.add(i, l, 'team')
            elif t in no and D.has(i, l): D.drop(i, l, 'no official snap')
        for m in (3, 8):
            l = f'played for {m} or more teams'
            if len(FR(ts)) >= m: D.add(i, l, f'{len(FR(ts))} teams')
            elif no & set(D.gone.get(i, ())): D.drop(i, l, 'no official snap')
        if len(cols) > 1 and (p[0], p[1]) not in {('Michael Carter', '2021–2026')}: D.add(i, 'played at more than one college (JUCO counts)', 'two schools')
    n = C.Counter((a, D.C[D.lab[l]][0]) for a, i, l, w in D.log); print({f'{a} {t}': v for (a, t), v in sorted(n.items())}); print('players touched', len({x[1] for x in D.log}))
    if logf:
        with open(logf, 'w', newline='', encoding='utf-8') as h:
            w = csv.writer(h); w.writerow(['change', 'player', 'years', 'answer', 'why']); w.writerows((a, D.P[i][0], D.P[i][1], l, y) for a, i, l, y in D.log)
            w.writerows(('not added: one source only', D.P[i][0], D.P[i][1], f'went to {c}', y) for i, c, y in SURE)
    if not dry: json.dump(D.d, open(D.path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
if __name__ == '__main__': main()

"""Past college players who never played in the NFL or NBA (Connor 2026-12-31: "college players are just as important", "do this for nba and nfl").
Adds the players in college_past_football.csv / college_past_basketball.csv at the end of the list with notable=0 (the game never counts on them, so no
puzzle changes) and college facts only: school, more than one college, coaches, and in football national title, Heisman finalist and hometown state.
"pro" rows add a missing college or a second name (Lew Alcindor, Pearl/Dwayne Washington) to a player who is already in the game.
Where the lists come from: football = everyone with real playing time in college play-by-play since 2004 (cfbfastR / sportsdataverse) plus
Wikipedia's All-America teams since 1940; basketball = 500 points or 40 starts since 2004-05 (hoopR box scores) plus All-America teams since 1940.
All-Americans from before that are listed with their All-America years only. Years are seasons; basketball seasons go by the year they END.
Safe to run twice. Rebuild order: this, then fixes/2026-12-30-moved-teams.py and (football) nfl_facts.py, then the SP sizes in index.html.
Usage: python3 scripts/verify/college_past.py <repo> [football] [basketball]"""
import csv, json, os, re, sys
V = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, V)
from src import norm
ROOT = sys.argv[1]
AL = {'Miami (FL)': 'Miami', 'Southern California': 'USC', 'Mississippi': 'Ole Miss', 'Louisiana State': 'LSU', 'Brigham Young': 'BYU', 'Central Florida': 'UCF',
      'Southern Methodist': 'SMU', 'Texas Christian': 'TCU', 'North Carolina State': 'NC State', 'Pittsburgh': 'Pitt'}
lines = lambda f: [[x.strip() for x in l.split('|')] for l in open(f'{V}/coaches/{f}.txt', encoding='utf-8') if l.strip() and l[0] != '#']


def run(sport):
    path = f'{ROOT}/data/{sport}.json'; d = json.load(open(path, encoding='utf-8')); C, P = d['cats'], d['players']; lab = {l: i for i, (t, l) in enumerate(C)}
    fb = sport == 'football'; stints = []; champs = {}; fin = set(); NAT = FIN = None
    MORE = next(i for i, (t, l) in enumerate(C) if t == 'transfer')
    if fb:
        stints = [(c, s, *map(int, y.split('-'))) for c, s, y in lines('college_football')]
        for c, a, _, y, *_ in lines('stints_football'): a = re.sub(r'\s+football$', '', a); stints.append((c, AL.get(a, a), *map(int, y.split('-'))))
        src = open(f'{V}/../nfl.py', encoding='utf-8').read(); grab = lambda n: eval(re.search(n + r' = (\{.*?\})', src, re.S).group(1))
        champs = {**grab('NATPRE'), **grab('NATCH')}; NAT = lab['won a college national title']; FIN = lab['was a Heisman finalist']
        fin = {(norm(n), AL.get(s, s), int(y)) for y, n, s in (l.strip().split('|') for l in open(f'{V}/../finalists.txt', encoding='utf-8') if l.strip())}
    else: stints = [(c, s, *map(int, y.split('-'))) for f in ('college_basketball', 'college_basketball_assist') for c, s, y in lines(f)]
    by = {}
    for c, s, a, b in stints:
        if 'played for coach ' + c in lab: by.setdefault(s, []).append((lab['played for coach ' + c], a, b))
    have = {}
    for i, p in enumerate(P): have.setdefault((p[0], p[1]), []).append(i)
    n = [0, 0, 0]
    for r in csv.DictReader(open(f'{V}/college_past_{sport}.csv', encoding='utf-8')):
        S = [(m[1], int(m[2]), int(m[3])) for m in (re.match(r'(.+) (\d{4})-(\d{4})$', s) for s in r['schools'].split('; ') if s)]; f = set()
        for s, a, b in S:
            f.add(lab['went to ' + s]); f |= {c for c, x, z in by.get(s, ()) if x <= b and z >= a}
            if fb:
                if any(s in champs.get(y, '').split('|') for y in range(a, b + 1)): f.add(NAT)
                if any((norm(q), s, y) in fin for q in [r['name'], r['also']] if q for y in range(a, b + 1)): f.add(FIN)
        if r['more than one college']: f.add(MORE)
        h = f"is from {r['home']} (hometown)"
        if r['home'] and h in lab: f.add(lab[h])
        if r['kind'] == 'pro':
            i, = have[(r['name'], r['years'])]; p = P[i]
            if r['also'] and norm(r['also']) not in norm(p[5] if len(p) > 5 and p[5] else ''): p[5:6] = [' / '.join([x for x in p[5:6] if x] + [r['also']])]; n[2] += 1
            if f - set(p[4]): p[4] = sorted(set(p[4]) | f); n[1] += 1
            continue
        a, b = min(x[1] for x in S) - (not fb), max(x[2] for x in S); span = f'College {a}–{b}' if a < b else f'College {a}'; sch = {lab['went to ' + s] for s, _, _ in S}
        old = [i for i in have.get((r['name'], span), []) if sch & set(P[i][4])]
        if old: P[old[0]][4] = sorted(set(P[old[0]][4]) | f); continue
        have.setdefault((r['name'], span), []).append(len(P)); P.append([r['name'], span, r['pos'], 0, sorted(f)] + ([r['also']] if r['also'] else [])); n[0] += 1
    for p in P:   # the Patriots linebacker went to Miami of Ohio, not Miami
        if fb and p[:2] == ['Ed Philpott', '1967–1971'] and 'went to Miami' in lab: p[4] = [c for c in p[4] if c != lab['went to Miami']]
    # titles the old ESPN rosters gave to players who had left the school or were not there yet (found 2026-12-31)
    for p in P:
        if fb and p[:2] in (['Brenton Cox Jr.', '2023–2026'], ['Otis Reese', '2023–2024'], ['Aaron Robinson', '2021–2023'], ['Malcolm Pridgeon', '2020']): p[4] = [c for c in p[4] if c != NAT]
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'{sport}: {n[0]} players added, {n[1]} pros given a college or college fact, {n[2]} second names added')


for s in sys.argv[2:] or ['football', 'basketball']: run(s)

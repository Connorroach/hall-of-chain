"""What current college players did before this season (Connor 2026-12-31: Jeremiah Smith did not count for "won a college national title").
college_now.py adds them with this season's school only, so run this after it, once a month, and after each national title game (add the champion to
NATCH in nfl.py first). It adds, from the yearly rosters (football: cfbfastR 2004 on; basketball: hoopR rosters and box scores 2005 on), matched on the
ESPN player ID and never on the name alone:
  football    won a college national title, earlier schools, played at more than one college
  basketball  earlier schools, played at more than one college, played for coach X (coaches/college_basketball*.txt; the coach's seasons there)
Pro players get earlier schools too, but only when the same ESPN player also played for a school already on his list (or he has none).
It also puts schools that were listed under two names (Grambling / Grambling State) under one: the spare category stays in the file with no answers.
Only adds answers, safe to re-run. Then: college_coaches.py, assistant_coaches.py, fixes/2026-12-30-moved-teams.py, SP sizes in index.html.
Usage: python3 college_facts.py <repo> [--dry]   (needs pandas, pyarrow; downloads into $CACHE)"""
import collections, csv, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); from src import norm
repo = sys.argv[1]; dry = '--dry' in sys.argv; CACHE = os.environ.get('CACHE', '/tmp/hoc-verify')
GH = 'https://raw.githubusercontent.com/sportsdataverse/'
NATCH = eval(re.search(r'NATCH = (\{.*?\})', open(f'{HERE}/../nfl.py').read(), re.S).group(1))
SKIP = {('football', 'Cornell Armstrong'), ('football', 'Brenton Cox Jr.'), ('football', 'Otis Reese'), ('football', 'Aaron Robinson'), ('football', 'Malcolm Pridgeon')}   # ESPN mixes two people, or its old rosters have him at a school in a title year when he wasn't there
SAME = {'football': [('Grambling', 'Grambling State'), ('UMass Amherst', 'UMass'), ('Middle Tennessee State', 'Middle Tennessee'), ('Tennessee-Chattanooga', 'Chattanooga'),
    ('North Carolina-Charlotte', 'Charlotte'), ('Stephen F. Austin State', 'Stephen F. Austin'), ('Texas State-San Marcos', 'Texas State'), ('California-Davis', 'UC Davis'),
    ('Southeast Missouri', 'Southeast Missouri State'), ('U. of Pacific', 'Pacific'), ('Northwestern State', 'Northwestern State (LA)'), ('UT Martin', 'Tennessee-Martin'),
    ('Arkansas-Pine Bluff', 'Arkansas at Pine Bluff'), ('Bowling Green State', 'Bowling Green'), ('California, Pa.', 'California (PA)'), ('Colorado State-Pueblo', 'Colorado State (Pueblo)'),
    ('Grand Valley', 'Grand Valley State'), ('Lenoir Rhyne', 'Lenoir-Rhyne'), ('Minn. State-Mankato', 'Minnesota State'), ('NW Missouri State', 'Northwest Missouri State'),
    ('Pittsburg State (KS)', 'Pittsburg State'), ('Southern Utah State', 'Southern Utah'), ('Towson State', 'Towson'), ('West Chester State', 'West Chester'), ('West Texas State', 'West Texas A&M'),
    ('Northeastern', 'Northeastern University, Mass')], 'basketball': []}
def get(job):
    url, f = job
    if not os.path.exists(f) or os.path.getsize(f) < 1000:
        os.makedirs(os.path.dirname(f), exist_ok=True); urllib.request.urlretrieve(url, f)
def football_seasons():
    fs = {y: f'{CACHE}/cfb/r{y}.csv' for y in range(2004, max(NATCH) + 2)}
    list(ThreadPoolExecutor(6).map(get, [(f'{GH}cfbfastR-data/main/rosters/csv/cfb_rosters_{y}.csv', f) for y, f in fs.items()]))
    for y, f in fs.items():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['athlete_id']: yield r['athlete_id'], y, r['team'], f"{r['first_name']} {r['last_name']}"
def basketball_seasons():
    B = f'{GH}hoopR-mbb-data/main/mbb/'; last = max(NATCH) + 2
    ro = {y: f'{CACHE}/mbb/r{y}.parquet' for y in range(2025, last + 1)}; bx = {y: f'{CACHE}/mbb/b{y}.parquet' for y in range(2005, last + 1)}
    list(ThreadPoolExecutor(6).map(get, [(f'{B}rosters/parquet/rosters_{y}.parquet', f) for y, f in ro.items()] + [(f'{B}player_box/parquet/player_box_{y}.parquet', f) for y, f in bx.items()]))
    box = set()
    for y, f in bx.items():
        q = pd.read_parquet(f, columns=['athlete_id', 'team_id', 'athlete_display_name', 'did_not_play']); q = q[q.did_not_play != True].drop(columns='did_not_play').dropna()
        q = q[q.groupby(['athlete_id', 'team_id']).team_id.transform('size') >= 3].drop_duplicates()   # one odd box score is not a school he went to
        for r in q.itertuples(): box.add((str(int(r.athlete_id)), y)); yield str(int(r.athlete_id)), y, int(r.team_id), r.athlete_display_name
    for y, f in ro.items():   # rosters also have players who have not played; where the two disagree, the box scores win
        for r in pd.read_parquet(f, columns=['athlete_id', 'team_id', 'display_name']).dropna().itertuples():
            if (str(int(r.athlete_id)), y) not in box: yield str(int(r.athlete_id)), y, int(r.team_id), r.display_name
for sport, seasons in (('football', football_seasons), ('basketball', basketball_seasons)):
    f = f'{repo}/data/{sport}.json'; d = json.load(open(f, encoding='utf-8')); C, P = d['cats'], d['players']; lab = {c[1]: i for i, c in enumerate(C)}
    n = collections.Counter(); log = []
    def add(p, l):
        i = lab.get(l)
        if i is not None and i not in p[4]: p[4].append(i); p[4].sort(); n[C[i][0] + (' (current)' if p[1].startswith('College') else ' (pro)')] += 1; log.append(f'{p[0]} ({p[1]}) | {l}')
    for a, b in SAME[sport]:
        a, b = lab[f'went to {a}'], lab[f'went to {b}']
        for p in P:
            if a in p[4]: p[4] = sorted(set(p[4]) - {a} | {b}); n['school under two names'] += 1
    cols = lambda p: {C[c][1][8:] for c in p[4] if C[c][0] == 'col'}
    now = [p for p in P if re.match(r'College 20(2[6-9]|[3-9]\d)(–\d\d)?$', p[1])];   # this season's players, not the past ones of college_past.py
    pros = [p for p in P if not p[1].startswith('College')]
    S = collections.defaultdict(lambda: collections.defaultdict(set)); ids = collections.defaultdict(set)   # ESPN id -> season -> schools; name -> ids
    for i, y, t, nm in seasons(): S[i][y].add(t); ids[norm(nm)].add(i)
    last = max(y for s in S.values() for y in s)
    if sport == 'basketball':   # before 2022 ESPN sometimes gives two players one ID (A.J. Lawson at McNeese and South Carolina in one season): leave those out
        for i in [i for i, s in S.items() if any(len(t) > 1 for t in s.values())]: del S[i]
        for v in ids.values(): v &= S.keys()
    # roster school -> the game's label, learned from where this season's players already are
    vote = collections.defaultdict(collections.Counter); voters = collections.Counter(); byname = collections.defaultdict(list)
    for p in now: byname[norm(p[0])].append(p)
    for nm, ps in byname.items():
        for i in ids[nm]:
            for t in S[i].get(last, ()):
                for p in ps:
                    if sport == 'football' or len(ids[nm]) == 1: vote[t].update(cols(p)); voters[t] += 1
    school = {t: v.most_common(1)[0][0] for t, v in vote.items() if v.most_common(1)[0][1] >= 5 and v.most_common(1)[0][1] > .6 * voters[t]}
    if '--map' in sys.argv: print(sorted((str(t), s) for t, s in school.items() if str(t) != s))
    coaches = collections.defaultdict(list)
    if sport == 'basketball':
        for fn in ('college_basketball.txt', 'college_basketball_assist.txt'):
            for l in open(f'{HERE}/coaches/{fn}', encoding='utf-8'):
                if l.strip() and not l.startswith('#'): c, s, y = [x.strip() for x in l.split('|')]; coaches[s].append((c, *map(int, y.split('-'))))
    more = next(c[1] for c in C if c[0] == 'transfer'); lost = 0
    for p in now:
        home = cols(p); hit = [i for i in ids[norm(p[0])] if any(school.get(t) in home for t in S[i].get(last, ()))]
        if len(hit) != 1: lost += 1; continue   # not on the latest roster, or two players with one name at one school
        s = S[hit[0]]
        for y, ts in s.items():
            for t in ts:
                if sport == 'football' and NATCH.get(y) == t: add(p, 'won a college national title')
                if t in school:
                    add(p, f'went to {school[t]}')
                    for c, a, b in coaches[school[t]]:
                        if a <= y <= b: add(p, f'played for coach {c}')
        if len(set().union(*s.values())) > 1: add(p, more)
    for p in pros:
        if (sport, p[0]) in SKIP or not re.match(r'\d{4}', p[1]): continue
        y0 = int(p[1][:4]); home = cols(p)
        if y0 < 2008: continue
        hit = []
        for i in ids[norm(p[0])]:
            s = {y: t for y, t in S[i].items() if y <= y0}
            if s and max(s) >= y0 - 4 and any(school.get(t) in home for ts in s.values() for t in ts): hit.append(s)
        if len(hit) != 1: continue
        ts = set().union(*hit[0].values())
        for t in ts:
            if t in school: add(p, f'went to {school[t]}')
            if sport == 'football' and any(NATCH.get(y) == t and t in x for y, x in hit[0].items()): add(p, 'won a college national title')
        if len(ts) > 1: add(p, more)
    print(sport, dict(n), '| current players not matched:', lost, 'of', len(now), '| schools known:', len(school))
    open(f'/tmp/college_facts_{sport}.log', 'w').write('\n'.join(log))
    if not dry: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

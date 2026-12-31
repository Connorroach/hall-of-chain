"""Football, 2026-12-31 (follows the basketball college stars of 2026-12-30). The list held everyone who played in the NFL plus this season's college players, so
Jason White, Tommie Frazier and the Heisman winners who never played in the NFL could not even be typed. Adds them with college facts only (school, title,
Heisman, transfer, home state, college coaches), notable=0 so no puzzle counts on them. Span "College 1992–1995"; college_now.py keeps those.
Also: every Heisman winner is now a finalist too, and finalists in scripts/finalists.txt who were missed get the fact, matched on school and year.
Each player checked on Wikipedia (school, seasons, position, no regular-season NFL game known; titles come from the same champions list as everyone else's).
Safe to re-run; run again after a rebuild. Then set the SP size in index.html. Usage: python3 2026-12-31-football-stars.py <repo>"""
import json, os, re, sys
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, V); from src import norm
f = sys.argv[1] + '/data/football.json'; d = json.load(open(f, encoding='utf-8')); C, P = d['cats'], d['players']; lab = {c[1]: i for i, c in enumerate(C)}
WIN, FIN, NAT = lab['won the Heisman Trophy'], lab['was a Heisman finalist'], lab['won a college national title']; MORE = next(i for i, c in enumerate(C) if c[0] == 'transfer')
# name / other name | position | school years, school years | home state (high school) | t = also played at a junior college or a school not listed
STARS = """Tommie Frazier | QB | Nebraska 1992-1995 | Florida |
Robbie Bosco | QB | BYU 1981-1985 | California |
Gordie Lockbaum / Gordon Lockbaum | RB | Holy Cross 1984-1987 | New Jersey |
Major Harris | QB | West Virginia 1987-1989 | Pennsylvania |
Tony Rice | QB | Notre Dame 1987-1989 | South Carolina |
Darian Hagan | QB | Colorado 1988-1991 | California |
Dee Dowis | QB | Air Force 1986-1989 | Georgia |
Brad Banks | QB | UCF 1998-1998, Iowa 2001-2002 | Florida |
Jason White | QB | Oklahoma 1999-2004 | Oklahoma |
Collin Klein | QB | Kansas State 2008-2012 | Colorado |
Diego Pavia | QB | New Mexico State 2022-2023, Vanderbilt 2024-2025 | New Mexico | t
Charlie Ward | QB | Florida State 1990-1993 | Georgia |
Jordan Lynch | QB | Northern Illinois 2009-2013 | Illinois |
Chris Leak | QB | Florida 2003-2006 | North Carolina |
J.T. Barrett | QB | Ohio State 2013-2017 | Texas |
Marcus Lattimore | RB | South Carolina 2010-2012 | South Carolina |
Brook Berringer | QB | Nebraska 1992-1995 | Kansas |
Jamelle Holieway | QB | Oklahoma 1985-1988 | California |
Turner Gill | QB | Nebraska 1980-1983 | Texas |
Matt Grothe | QB | South Florida 2005-2009 | Florida |
Tyrone Prothro | WR | Alabama 2003-2005 | Alabama |
Eric LeGrand | DL | Rutgers 2008-2010 | New Jersey |
Rudy Ruettiger / Daniel Ruettiger | DL | Notre Dame 1974-1975 | Illinois |
Zac Taylor | QB | Wake Forest 2002-2003, Nebraska 2005-2006 | Oklahoma | t
Dabo Swinney | WR | Alabama 1990-1992 | Alabama |
Steve Sarkisian | QB | BYU 1995-1996 | California | t
Kirby Smart | DB | Georgia 1995-1998 | Georgia |
Mike Gundy | QB | Oklahoma State 1986-1989 | Oklahoma |
Ryan Day | QB | New Hampshire 1998-2001 | New Hampshire |
Lincoln Riley | QB | Texas Tech 2002-2002 | Texas |
Tyler Van Dyke | QB | Miami 2020-2023, Wisconsin 2024-2024, SMU 2025-2025 | Connecticut |
Grayson McCall | QB | Coastal Carolina 2019-2023, NC State 2024-2024 | North Carolina |
Zach Collaros | QB | Cincinnati 2007-2011 | Ohio |
Tajh Boyd | QB | Clemson 2009-2013 | Virginia |
Stephen Garcia | QB | South Carolina 2007-2011 | Florida |
Bo Wallace | QB | Arkansas State 2010-2010, Ole Miss 2012-2014 | Tennessee | t
Tommy Rees | QB | Notre Dame 2010-2013 | Illinois |
Everett Golson | QB | Notre Dame 2011-2014, Florida State 2015-2015 | South Carolina |
Blake Sims | QB | Alabama 2010-2014 | Georgia |
Taylor Martinez | QB | Nebraska 2009-2013 | California |
McKenzie Milton | QB | UCF 2016-2020, Florida State 2021-2021 | Hawaii |
Payton Thorne | QB | Michigan State 2019-2022, Auburn 2023-2024 | Illinois |
Cameron Rising | QB | Texas 2018-2018, Utah 2019-2024 | California |
Todd Boeckman | QB | Ohio State 2003-2008 | Ohio |
Justin Zwick | QB | Ohio State 2002-2006 | Ohio |
Maurice Clarett | RB | Ohio State 2002-2002 | Ohio |
Casey Clausen | QB | Tennessee 2000-2003 | California |
Jared Zabransky | QB | Boise State 2003-2006 | Oregon |
Ian Johnson | RB | Boise State 2005-2008 | California |
Kyle Brotzman | K | Boise State 2007-2010 | Idaho |
Jevan Snead | QB | Texas 2006-2006, Ole Miss 2007-2009 | Texas |
Jarrett Lee | QB | LSU 2007-2011 | Texas |
Myles Brennan | QB | LSU 2017-2021 | Mississippi |
Brennan Armstrong | QB | Virginia 2018-2022, NC State 2023-2023 | Ohio |
Sean Glennon | QB | Virginia Tech 2004-2008 | Virginia |
Bryan Randall | QB | Virginia Tech 2001-2004 | Virginia |
Jerod Evans | QB | Virginia Tech 2016-2016 | Texas | t
Ell Roberson | QB | Kansas State 2000-2003 | Texas |
Todd Reesing | QB | Kansas 2006-2009 | Texas |
Maty Mauk | QB | Missouri 2012-2015, Eastern Kentucky 2016-2016 | Ohio |
Major Applewhite | QB | Texas 1998-2001 | Louisiana |
Case McCoy | QB | Texas 2010-2013 | Texas |
Jerrod Johnson | QB | Texas A&M 2006-2010 | Texas |
B.J. Symons | QB | Texas Tech 2000-2003 | Texas |
Sonny Cumbie | QB | Texas Tech 2000-2004 | Texas |
Seth Doege | QB | Texas Tech 2008-2012 | Texas |
Casey Pachall | QB | TCU 2010-2013 | Texas |
Dayne Crist | QB | Notre Dame 2008-2011, Kansas 2012-2012 | California |
Andrew Zow | QB | Alabama 1998-2001 | Florida |
Jay Berwanger | RB | Chicago 1933-1935 | Iowa |
Larry Kelley | WR | Yale 1934-1936 | |
Clint Frank | RB | Yale 1935-1937 | Illinois |
Nile Kinnick | RB | Iowa 1937-1939 | Nebraska |
Doc Blanchard / Felix Blanchard | RB | North Carolina 1943-1943, Army 1944-1946 | Mississippi |
Dick Kazmaier | RB | Princeton 1949-1951 | Ohio |
Pete Dawkins | RB | Army 1956-1958 | Michigan |
Ernie Davis | RB | Syracuse 1959-1961 | New York |"""
WON = set(map(norm, ['Jason White', 'Charlie Ward', 'Jay Berwanger', 'Larry Kelley', 'Clint Frank', 'Nile Kinnick', 'Doc Blanchard', 'Dick Kazmaier', 'Pete Dawkins', 'Ernie Davis']))
src = open(f'{V}/../nfl.py', encoding='utf-8').read(); grab = lambda n: eval(re.search(n + r' = (\{.*?\})', src, re.S).group(1))
champs = {**grab('NATPRE'), **grab('NATCH')}
FL = [l.strip().split('|') for l in open(f'{V}/../finalists.txt', encoding='utf-8') if l.strip()]; SCH = {'Mississippi': 'Ole Miss', 'Pittsburgh': 'Pitt'}
stints = []   # coach, school, first, last
for l in open(f'{V}/coaches/college_football.txt', encoding='utf-8'):
    if l.strip() and l[0] != '#': c, s, y = [x.strip() for x in l.split('|')]; stints.append((c, s, *map(int, y.split('-'))))
AL = {'Miami (FL)': 'Miami', 'Southern California': 'USC', 'Mississippi': 'Ole Miss', 'Louisiana State': 'LSU', 'Brigham Young': 'BYU', 'Central Florida': 'UCF',
      'Southern Methodist': 'SMU', 'Texas Christian': 'TCU', 'North Carolina State': 'NC State', 'Pittsburgh': 'Pitt'}
for l in open(f'{V}/coaches/stints_football.txt', encoding='utf-8'):
    if l.strip() and l[0] != '#':
        c, a, _, y, _ = [x.strip() for x in l.split(' | ')]; a = re.sub(r'\s+football$', '', a); stints.append((c, AL.get(a, a), *map(int, y.split('-'))))
n = 0
for l in STARS.split('\n'):
    names, pos, schools, home, jc = [x.strip() for x in l.split('|')]; names = names.split(' / '); have = set(); yrs = []
    S = [(m[1], int(m[2]), int(m[3])) for m in (re.match(r'(.+) (\d{4})-(\d{4})$', s) for s in schools.split(', '))]
    for s, a, b in S:
        have.add(lab['went to ' + s]); yrs += [a, b]
        if any(s in champs.get(y, '').split('|') for y in range(a, b + 1)): have.add(NAT)
        have |= {lab['played for coach ' + c] for c, s2, x, z in stints if s2 == s and x <= b and z >= a and 'played for coach ' + c in lab}
        if any(norm(fn) in map(norm, names) and SCH.get(fs, fs) == s for _, fn, fs in FL): have.add(FIN)
    if len(S) > 1 or jc: have.add(MORE)
    if f'is from {home} (hometown)' in lab: have.add(lab[f'is from {home} (hometown)'])
    if norm(names[0]) in WON: have |= {WIN, FIN}
    a, b = min(yrs), max(yrs); span = f'College {a}–{b}' if a < b else f'College {a}'
    old = [p for p in P if norm(p[0]) == norm(names[0]) and p[1] == span]
    if old: old[0][4] = sorted(set(old[0][4]) | have); continue
    if any(norm(p[0]) == norm(names[0]) and p[1][:1].isdigit() for p in P): print('same name as an NFL player, look:', names[0], [p[:3] for p in P if norm(p[0]) == norm(names[0])])
    P.append([names[0], span, pos, 0, sorted(have)] + ([' / '.join(names[1:])] if names[1:] else [])); n += 1
    print(names[0], span, [C[c][1] for c in sorted(have) if C[c][0] != 'hstate'])
print(n, 'added')
for p in P:   # Heisman facts on players already here
    if p[0] == 'Frankie Sinkwich':
        if len(p) == 5: p.append('Frank Sinkwich')
        if WIN not in p[4]: p[4] = sorted(p[4] + [WIN]); print('winner', p[0], p[1])
    y0 = int(p[1][:4]) if p[1][:4].isdigit() else None; cols = {C[c][1][8:] for c in p[4] if C[c][0] == 'col'}
    if FIN not in p[4] and (WIN in p[4] or y0 and any(norm(fn) == norm(p[0]) and SCH.get(fs, fs) in cols and 1 <= y0 - int(y) <= 4 for y, fn, fs in FL)):
        p[4] = sorted(p[4] + [FIN]); print('finalist', p[0], p[1])
json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

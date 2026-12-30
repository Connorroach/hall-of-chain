"""Connor 2026-12-30: Aaron Craft was missing from basketball. The list held everyone who played in the NBA plus current college players, so a
college star who never got into an NBA game was not in it. Adds him with only what is true of him outside the NBA, notable=0 (the game never
counts on him, so no puzzle changes). The span starts with the school, not "College": college_now.py deletes "College ..." rows on every run.
Also lets Penny Hardaway be found by that name. Checked against Wikipedia. Safe to run twice; keep after a rebuild.
Usage: python3 2026-12-30-college-stars.py <repo>, then extra_cats.py is not needed; update the SP size in index.html."""
import json, sys
path = f'{sys.argv[1]}/data/basketball.json'; d = json.load(open(path)); P = d['players']
lab = {l: i for i, (t, l) in enumerate(d['cats'])}
STARS = [('Aaron Craft', 'Ohio State 2010–2014', 'G', ['went to Ohio State', 'played for coach Thad Matta', 'was born in 1991', 'was born in February',
          'shares the first name Aaron', 'has a last name starting with C', 'played guard', 'went undrafted', 'played in the 2010s'])]
for name, span, pos, facts in STARS:
    if not any(p[0] == name for p in P): P.append([name, span, pos, 0, sorted(lab[f] for f in facts)])
# All-Americans since 1980 (consensus first and second team lists on Wikipedia) who never played in the NBA; facts from each player's page.
# name | schools with first-last year | born | position(s) | draft: year, pick, team ("-" = went undrafted, blank = never up for the draft) | size
# RJ Luis Jr. is left out: LSU played him in November 2026, so he is a current college player.
MORE = """Kevin Magee | Irvine 1980-1982 | January 1959 | F C | 1982 39 Suns |
Len Bias | Maryland 1982-1986 | November 1963 | F | 1986 2 Celtics |
Hank Gathers | USC 1985-1986, Loyola Marymount 1987-1990 | February 1967 | F | |
Billy McCaffrey | Duke 1989-1991, Vanderbilt 1992-1994 | May 1971 | G | - |
Chris Carrawell | Duke 1996-2000 | November 1977 | G F | 2000 41 Spurs |
Scoonie Penn | Boston College 1995-1997, Ohio State 1998-2000 | January 1977 | G | 2000 57 Hawks | short
Steve Logan | Cincinnati 1998-2002 | March 1980 | G | 2002 30 Warriors | short
Sam Clancy Jr. | USC 1998-2002 | May 1980 | F C | 2002 45 76ers | heavy
Jason Gardner | Arizona 1999-2003 | November 1980 | G | - | short
Hollis Price | Oklahoma 1999-2003 | October 1979 | G | - |
Blake Stepp | Gonzaga 2000-2004 | February 1982 | G | 2004 58 Timberwolves |
Chris Lofton | Tennessee 2004-2008 | March 1986 | G | - |
Shan Foster | Vanderbilt 2004-2008 | August 1986 | G F | 2008 51 Mavericks |
Scottie Reynolds | Villanova 2006-2010 | October 1987 | G | - |
Jon Scheyer | Duke 2006-2010 | August 1987 | G | - |
Jordan Taylor | Wisconsin 2008-2012 | September 1989 | G | - |
Marcus Denmon | Missouri 2008-2012 | March 1990 | G | 2012 59 Spurs |
C.J. Fair | Syracuse 2010-2014 | September 1991 | F | - |
Seth Tuttle | Northern Iowa 2011-2015 | September 1992 | F | - |
Perry Ellis | Kansas 2012-2016 | September 1993 | F | - |
Trevon Bluiett | Xavier 2014-2018 | November 1994 | G F | - |
Keenan Evans | Texas Tech 2014-2018 | August 1996 | G | - |
Ethan Happ | Wisconsin 2015-2019 | May 1996 | F C | - |
Kofi Cockburn | Illinois 2019-2022 | September 1999 | C | - | tall heavy
Azuolas Tubelis | Arizona 2020-2023 | March 2002 | F C | - |
RJ Davis | UNC 2020-2025 | October 2001 | G | - |"""
import os, re
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); sys.path.insert(0, os.path.join(V, '..'))
from common import name_cats, WORDS
stints = [[x.strip() for x in l.split('|')] for f in ('college_basketball', 'college_basketball_assist')
          for l in open(f'{V}/coaches/{f}.txt', encoding='utf-8') if l.strip() and l[0] != '#']   # seasons by the year they end
word = {}   # name questions by kind, whatever the exact wording in the data file
for l, i in lab.items():
    for k, w in WORDS.items():
        if d['cats'][i][0] == 'word' and l.split(' (')[0] == w[0].split(' (')[0]: word[k] = l
skipped = []
for line in MORE.split('\n'):
    name, schools, born, pos, draft, size = [x.strip() for x in line.split('|')]
    month, year = born.split(); f = [f'was born in {month}', f'was born in {year}']; yrs = []
    for s in schools.split(', '):
        school, a, b = re.match(r'(.+) (\d{4})-(\d{4})$', s).groups(); a, b = int(a), int(b); yrs += [a, b]
        f.append('went to ' + school)
        f += ['played for coach ' + c for c, sc, y in stints if sc == school and int(y.split('-')[0]) <= b and int(y.split('-')[1]) >= a + 1]
    if ',' in schools or name == 'Kevin Magee': f.append('played at more than one college')   # Magee: Saddleback College first
    f += {'played in the %ds' % (y // 10 * 10) for y in range(min(yrs), max(yrs) + 1)}
    f += ['played ' + {'G': 'guard', 'F': 'forward', 'C': 'center'}[p] for p in pos.split()]
    if draft == '-': f.append('went undrafted')
    elif draft:
        y, n, team = draft.split(); f += [f'was drafted in {y}', f'was drafted by the {team}'] + ['was a top-10 pick'] * (int(n) <= 10) + ['was a top-5 pick'] * (int(n) <= 5)
    f += [{'short': 'is 6 feet or shorter', 'tall': 'is 7 feet or taller', 'heavy': 'weighed 260+ pounds'}[x] for x in size.split()]
    for t, k, l in name_cats(name): f.append(word.get(k, l) if t == 'word' else next(x for x in lab if x.startswith('has an alliterative')) if t == 'allit' else l)
    skipped += [(name, x) for x in f if x not in lab]
    if not any(p[0] == name and not str(p[1]).startswith('College') for p in P):
        P.append([name, f'{school} {min(yrs)}–{max(yrs)}', pos[0], 0, sorted({lab[x] for x in f if x in lab})])
print('no such question in the game:', skipped)
for name, other in [('Anfernee Hardaway', 'Penny Hardaway')]:
    p, = [p for p in P if p[0] == name]
    if len(p) == 5: p.append(other)
open(path, 'w').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')))

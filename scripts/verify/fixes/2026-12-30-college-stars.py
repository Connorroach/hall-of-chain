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
for name, other in [('Anfernee Hardaway', 'Penny Hardaway')]:
    p, = [p for p in P if p[0] == name]
    if len(p) == 5: p.append(other)
open(path, 'w').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')))

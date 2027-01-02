"""Structure fixes for the daily check of 2027-01-02/03 (safe to run again). Usage: python3 2027-01-02-structure.py <repo>, before apply_fixes.py with 2027-01-02.txt.
 movies: eight films were listed twice, once per release year (Challengers 2023 and 2024...): merged under the year the film's own page gives, with the facts of both.
         The freed places are filled with films from the end of the list (new ones from scripts/movies/new_films.json), so no other film moves.
 football: Michael Trigg was listed as a college player and again as a 2026 rookie."""
import json, subprocess, sys
repo = sys.argv[1]; path = f'{repo}/data/movies.json'
subprocess.run([sys.executable, f'{repo}/scripts/movies/apply.py', repo, '--films'], check=True)   # adds the new films at the end
d = json.load(open(path)); P = d['players']
for name, years, year in (('Challengers', ('2023', '2024'), '2024'), ('Revolver', ('2007', '2005'), '2005'), ('Battle for Terra', ('2009', '2007'), '2007'), ('Penelope', ('2008', '2006'), '2006'),
                          ('The Current War', ('2019', '2017'), '2017'), ('The Upside', ('2019', '2017'), '2017'), ('The Fall', ('2008', '2006'), '2006'), ('Superman II', ('1980', '1981'), '1980')):
    at = [i for i, p in enumerate(P) if p[0] == name and p[1] in years]
    if len(at) != 2: print('already done', name); continue
    a, b = at; P[a][4] = sorted(set(P[a][4]) | set(P[b][4])); P[a][1] = year; P[a][3] = max(P[a][3], P[b][3]); P[b] = P[-1]; P.pop(); print('merged', name, year, '| place', b, 'now', P[b][0])
open(path, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))
path = f'{repo}/data/football.json'; d = json.load(open(path)); P = d['players']
at = [i for i, p in enumerate(P) if p[0] == 'Michael Trigg']
if len(at) == 2:
    a, b = at; old = P[a]; P[a] = P[b]; P[a][4] = sorted(set(P[a][4]) | set(old[4])); P.pop(b); print('merged Michael Trigg', P[a][:4])
    open(path, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

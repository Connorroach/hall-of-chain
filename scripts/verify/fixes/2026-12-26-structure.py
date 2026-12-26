"""Structure fixes for the daily check of 2026-12-26/27. Safe to run again; never adds or renames a category.
 baseball: the St. Louis Browns of 1882-1898 became the Cardinals (franchise rule), so their players count for the Cardinals, and
           their pitchers for "pitched for the Cardinals". Players are matched by name and first year in Lahman (pip install pylahman).
 golf:     two players listed twice are merged, and a source's "Do Not Use" note comes out of a name.
 heroes:   Adam Strange first appeared in 1958; Captain Planet is not a Marvel character.
Usage: python3 2026-12-26-structure.py <repo>, then 2026-12-24-structure.py for the "played for both" answers."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import check_mlb_teams, compare
from src import norm
repo = sys.argv[1]
def load(s): return json.load(open(f'{repo}/data/{s}.json'))
def save(s, d): open(f'{repo}/data/{s}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

label = 'played for the Cardinals'; miss = check_mlb_teams.run(repo, [label])[label]['missing']
d = load('baseball'); lab = {l: i for i, (_, l) in enumerate(d['cats'])}; n = 0
for name, first, last in miss:
    ps = [p for p in d['players'] if p[0] == name and compare.years(p)[0] <= last and compare.years(p)[1] >= first and lab[label] not in p[4]]
    if last < 1882 or first > 1898 or len(ps) != 1: print('skip', name, first, last, len(ps)); continue
    new = {lab[label]} | ({lab['pitched for the Cardinals']} if lab['pitched for the Browns'] in ps[0][4] else set())
    ps[0][4] = sorted(set(ps[0][4]) | new); n += 1
save('baseball', d); print('baseball', n, 'Browns added to the Cardinals')

d = load('golf'); lab = {l: i for i, (_, l) in enumerate(d['cats'])}
for keep, dupe, wrong in (('Sangmoon Bae', 'Bae Sang-moon', 'has a last name starting with S'), ('K.T. Kim', 'Kim Kyung-tae', None)):
    k = next(p for p in d['players'] if p[0] == keep)
    for p in [p for p in d['players'] if p[0] == dupe]:
        k[4] = sorted((set(k[4]) | set(p[4])) - {lab.get(wrong)}); k[3] = max(k[3], p[3]); d['players'].remove(p)
        while len(k) < 6: k.append('')
        k[5] = ' / '.join([a for a in k[5].split(' / ') if a] + [dupe])
for p in d['players']:
    if p[0] == 'Wang Jeung-hun Do Not Use': p[0] = 'Jeunghun Wang'; p[5:] = ['Wang Jeung-hun']
save('golf', d); print('golf', len(d['players']), 'players')

d = load('heroes')
for p in d['players']:
    if p[0] == 'Adam Strange': p[1] = 'Debuted 1958'
    if p[0] == 'Captain Planet': p[2] = 'Turner'
save('heroes', d)

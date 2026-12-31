"""Connor's second football audit (audit-football.csv, 354 rows, 2026-12-31), checked row by row, plus what turned up next to it. Every change is in 2026-12-31-nfl-audit2.csv with
its source. Rules behind them:
- "scored a kick or punt return touchdown" = he took a kickoff, punt or missed field goal back himself (nflverse play-by-play 1999 on, his Wikipedia page before that).
  Blocked kicks, fumble recoveries and laterals of a blocked kick don't count.
- "has a father who also played in the NFL" needs a father who was on an NFL or AFL team, named on the son's own page.
- "is in the Hall of Fame" includes men who played and were inducted as coaches or executives (Shula, Landry, Dungy).
- Size counts if the league ever listed him that way, the same rule as basketball.
Run after 2026-12-31-nfl-stars.py and before ../nfl_facts.py. Safe to re-run. Usage: python3 scripts/verify/fixes/2026-12-31-nfl-audit2.py <repo>"""
import csv, json, os, sys
path = f'{sys.argv[1]}/data/football.json'; d = json.load(open(path, encoding='utf-8')); lab = {l: i for i, (t, l) in enumerate(d['cats'])}
by = {}; [by.setdefault((p[0], p[1], p[2]), []).append(p) for p in d['players']]; n = {'add': 0, 'drop': 0}; miss = set()
for r in csv.DictReader(open(os.path.splitext(os.path.abspath(__file__))[0] + '.csv', encoding='utf-8')):
    es = by.get((r['player'], r['years'], r['pos']), []); c = lab[r['answer']]
    if len(es) != 1: miss.add((r['player'], r['years'], r['pos'])); continue
    have = c in es[0][4]
    if r['change'] == 'add' and not have: es[0][4] = sorted(es[0][4] + [c]); n['add'] += 1
    if r['change'] == 'drop' and have: es[0][4].remove(c); n['drop'] += 1
# other names people type; Bill Wood was a different man from Willie Wood
ALIAS = {('Hopalong Cassady', '1956–1963'): 'Howard Cassady', ('Crazy Legs Hirsch', '1946–1957'): 'Elroy Hirsch', ('Billy Wade', '1954–1966'): 'Bill Wade', ('Whizzer White', '1938–1941'): 'Byron White',
    ('Boley Dancewicz', '1946–1948'): 'Frank Dancewicz', ('Corby Davis', '1938–1942'): 'Corbett Davis', ('Timmy Brown', '1959–1968'): 'Timothy Brown', ('Willie Wood', '1960–1971'): ''}
for p in d['players']:
    a = ALIAS.get((p[0], p[1]))
    if a is not None: p[5:6] = [a] if a or len(p) > 6 else []
print(n, '| not found:', sorted(miss)); json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

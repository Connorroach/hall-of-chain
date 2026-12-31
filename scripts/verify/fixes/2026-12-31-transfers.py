"""Football, after college_facts.py put schools listed under two names under one: "played at more than one college" no longer counts players whose two
schools were the same one (Alex Highsmith: Charlotte and North Carolina-Charlotte), and now counts everyone with two real ones (Marion Motley).
FALSE was made by comparing the file before and after PR 138 (Charvarius Ward, Robert Jones and Ryan Flournoy are kept: junior college). Safe to re-run. Usage: python3 2026-12-31-transfers.py <repo>"""
import json, sys
f = sys.argv[1] + '/data/football.json'; d = json.load(open(f, encoding='utf-8')); C = d['cats']
t = next(i for i, c in enumerate(C) if c[0] == 'transfer'); col = {i for i, c in enumerate(C) if c[0] == 'col'}
FALSE = [['Aaron Brewer', '2020–2026'],
 ['Alex Highsmith', '2020–2026'],
 ['BJ Thompson', '2023–2025'],
 ['Cole Strange', '2022–2026'],
 ['Corey Levin', '2017–2026'],
 ['Daniel Whelan', '2023–2026'],
 ['Darius Harris', '2019–2025'],
 ['Elijah Wilkinson', '2017–2026'],
 ['Isaiah Rodgers', '2020–2026'],
 ['John Franklin-Myers', '2018–2026'],
 ['Kevin Byard', '2016–2026'],
 ['Larry Ogunjobi', '2017–2025'],
 ['Markees Watts', '2023–2025'],
 ['Mike Ford', '2018–2026'],
 ['Reed Blankenship', '2022–2026'],
 ['Trent Scott', '2018–2025'],
 ['Xavier Gipson', '2023–2026']]
MIXED = {('Michael Carter', '2021–2026')}   # two people in one entry: neither transferred
for p in d['players']:
    n = len(col & set(p[4]))
    if [p[0], p[1]] in FALSE and n == 1 and t in p[4]: p[4].remove(t); print('drop', p[0], p[1])
    elif n > 1 and t not in p[4] and (p[0], p[1]) not in MIXED and not p[1].startswith('College'): p[4] = sorted(p[4] + [t]); print('add ', p[0], p[1])
json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

"""Facts for famous and decorated NFL players that nflverse doesn't have, from Wikipedia (2026-12-31, Connor: "what about missed answers ... the 200 most famous players"):
NFL drafts 1936-79 (rounds, top-5 and top-10 picks), and the infoboxes of about 1,000 stars and Pro Bowlers (hometown = where they went to high school, jersey
numbers before 1999, Pro Bowls, first-team All-Pro, colleges, national titles). The answers are in 2026-12-31-nfl-stars.csv, one per line with its source.
Run after 2026-12-31-nfl-audit.py and before ../nfl_facts.py. Safe to re-run. Usage: python3 scripts/verify/fixes/2026-12-31-nfl-stars.py <repo>"""
import csv, json, os, sys
path = f'{sys.argv[1]}/data/football.json'; d = json.load(open(path, encoding='utf-8')); lab = {l: i for i, (t, l) in enumerate(d['cats'])}
by = {}; [by.setdefault((p[0], p[1], p[2]), []).append(p) for p in d['players']]; n = {'add': 0, 'drop': 0}; miss = set()
for r in csv.DictReader(open(os.path.splitext(os.path.abspath(__file__))[0] + '.csv', encoding='utf-8')):
    es = by.get((r['player'], r['years'], r['pos']), []); c = lab[r['answer']]
    if len(es) != 1: miss.add((r['player'], r['years'])); continue
    have = c in es[0][4]
    if r['change'] == 'add' and not have: es[0][4] = sorted(es[0][4] + [c]); n['add'] += 1
    if r['change'] == 'drop' and have: es[0][4].remove(c); n['drop'] += 1
print(n, '| not found:', sorted(miss)); json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

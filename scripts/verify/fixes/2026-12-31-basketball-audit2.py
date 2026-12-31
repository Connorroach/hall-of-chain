"""Basketball fixes from the second half of the 2026-12-31 audit: college coaches, height and weight, positions, position + team, teenage debuts, players at 40, jersey
numbers and career totals. Every change is in 2026-12-31-basketball-audit2.csv with its source: official NBA rosters 1996-97 on (sportsdataverse nba_stats_rosters),
ESPN NBA and college box scores (sportsdataverse), coaches/*.txt, Wikipedia for careers before 1993-94. Run it after 2026-12-31-basketball-audit.py.
Rules: a size or position counts if the NBA listed the player that way in any season; nothing is removed just because a listing changed or two sources disagree.
Safe to re-run; players and categories never move. Set the SP size afterwards. Usage: python3 2026-12-31-basketball-audit2.py <repo>"""
import collections, csv, json, os, sys
f = f'{sys.argv[1]}/data/basketball.json'; d = json.load(open(f, encoding='utf-8')); C, P = d['cats'], d['players']
lab = {l: i for i, (_, l) in enumerate(C)}; n = collections.Counter()
for r in csv.DictReader(open(os.path.splitext(os.path.abspath(__file__))[0] + '.csv', encoding='utf-8')):
    p = P[int(r['position'])]; assert p[0] == r['name'], (p[0], r['name'])
    i = lab[r['category']]; on = r['change'] == '+'
    if on != (i in p[4]):
        if on: p[4] = sorted(p[4] + [i])
        else: p[4].remove(i)
        n[r['change'] + ' ' + C[i][0]] += 1
d['v'] = max(d.get('v', 1), 2)   # data version, see OLD_FILES in index.html
json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(sum(n.values()), dict(n))

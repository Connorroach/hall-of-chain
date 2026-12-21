"""Joe Brady was LSU passing game coordinator in 2019 (Connor 2026-12-20: Burrow played for him). Adds 'played for coach Joe Brady'
to NFL players on LSU's 2019 roster (cfbfastR rosters) whose NFL career starts 2020+. Usage: python3 assistant_brady.py <repo>"""
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__)); from src import norm
repo = sys.argv[1]; f = os.path.join(os.environ.get('CACHE', '/tmp/hoc-verify'), 'cfb', 'r2019.csv')
lsu = {norm(r['first_name'] + ' ' + r['last_name']) for r in csv.DictReader(open(f, encoding='utf-8')) if r['team'] == 'LSU'}
d = json.load(open(f'{repo}/data/football.json')); C = d['cats']; lab = {l: i for i, (t, l) in enumerate(C)}
ci, li, n = lab['played for coach Joe Brady'], lab['went to LSU'], 0
for p in d['players']:
    y = re.findall(r'\d{4}', str(p[1]))
    if str(p[1]).startswith('College') or not y or int(y[0]) < 2020 or li not in p[4]: continue
    if any(norm(x) in lsu for x in [p[0]] + (p[5].split(' / ') if len(p) > 5 and p[5] else [])) and ci not in p[4]:
        p[4].append(ci); p[4].sort(); n += 1
print(n, 'players added')
open(f'{repo}/data/football.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

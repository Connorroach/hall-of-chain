"""Position + team ("pitched for the Dodgers") and college + team questions now accept everyone the plain team question accepts, so
players from a franchise's earlier city or name count there too (Earl Lloyd's Syracuse Nationals for the 76ers). Connor 2026-12-30: yes.
Adds only, never adds or renames a category, safe to re-run. Run it after lineage.py or any change to teams, positions or colleges, then set the SP sizes.
Usage: python3 2026-12-30-moved-teams.py <repo> [--dry]"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from extra_cats import POS
repo = sys.argv[1]; dry = '--dry' in sys.argv
for sport in ('football', 'basketball', 'baseball', 'hockey'):
    f = f'{repo}/data/{sport}.json'; d = json.load(open(f, encoding='utf-8')); C = d['cats']; lab = {l: i for i, (_, l) in enumerate(C)}
    pos, col, n = [], [], collections.Counter()
    for i, (t, l) in enumerate(C):
        if t == 'posteam':
            k, team = next((k, l[len(v) + 1:]) for k, v in POS[sport].items() if l.startswith(v + ' the '))
            pos.append((i, k, lab['played for ' + team]))
        elif t == 'colteam':
            a, b = re.match(r'(went to .+) and (played for the .+)$', l).groups(); col.append((i, lab[a], lab[b]))
    for p in d['players']:
        have = set(p[4])
        new = {i for i, k, t in pos if p[2] == k and t in have} | {i for i, a, b in col if a in have and b in have}
        if new - have: n.update(C[i][1] for i in new - have); p[4] = sorted(have | new)
    if not dry: open(f, 'w', encoding='utf-8').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))
    print(sport, 'added', sum(n.values()), dict(n.most_common(5)))

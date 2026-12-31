"""Baseball: position + team answers left over from a different club with the same nickname (New York Black Yankees, the 1884 Boston Reds of the
Union Association) come off, 21 players (Connor 2026-12-30: yes). Every one checked in Lahman: none played for the Yankees or the Cincinnati Reds.
Ben Stephens did pitch for the 1892 Cincinnati Reds (Lahman), so he keeps that answer and gets the team questions he was missing.
Safe to re-run; run after 2026-12-30-moved-teams.py. Then set the SP size. Usage: python3 2026-12-30-baseball-namesakes.py <repo>"""
import json, re, sys
f = sys.argv[1] + '/data/baseball.json'; d = json.load(open(f, encoding='utf-8')); C = d['cats']; lab = {l: i for i, (_, l) in enumerate(C)}
ben, = [p for p in d['players'] if p[0] == 'Ben Stephens' and p[1] == '1892–1894']
have = set(ben[4]) | {lab['played for the Reds'], lab['played for 3 or more teams']}
for i, (t, l) in enumerate(C):
    m = re.match(r'played for both the (.+) and the (.+)$', l)
    if m and all(lab.get('played for the ' + x) in have for x in m.groups()): have.add(i)
print('Ben Stephens +', [C[i][1] for i in have - set(ben[4])]); ben[4] = sorted(have)
n = 0
for t in ('Yankees', 'Reds'):
    for l in ('pitched for the ', 'played outfield for the '):
        a, b = lab[l + t], lab['played for the ' + t]
        for p in d['players']:
            if a in p[4] and b not in p[4]: p[4].remove(a); n += 1; print('-', p[0], p[1], '|', l + t)
print('removed', n); open(f, 'w', encoding='utf-8').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

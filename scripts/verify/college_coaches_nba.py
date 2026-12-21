"""Adds college head coaches to basketball as "played for coach X" questions (Connor 2026-12-20: add college coaches in
every sport where it applies). Coach stints: coaches/college_basketball.txt (season-ending years).
No college roster source, so a player counts only when he went to one college and the coach led that school for all four
seasons before the player's draft (or first NBA season; the last two for players drafted at 20 or younger, three at 21) - so coaching changes never give a wrong answer.
Current college players are skipped. Idempotent. Usage: python3 college_coaches_nba.py <repo> [--dry]"""
import json, os, sys, collections
repo = sys.argv[1]; dry = '--dry' in sys.argv
stints = collections.defaultdict(list)
for fn in ('college_basketball.txt', 'college_basketball_assist.txt'):   # assist = assistant jobs too (Connor 2026-12-20)
    fp = os.path.join(os.path.dirname(__file__), 'coaches', fn)
    if not os.path.exists(fp): continue
    for l in open(fp, encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        c, s, y = [x.strip() for x in l.split('|')]; a, b = map(int, y.split('-')); stints[s].append((c, a, b))
d = json.load(open(f'{repo}/data/basketball.json')); C = d['cats']; P = d['players']
lab = {l: i for i, (t, l) in enumerate(C)}
for s in stints: assert 'went to ' + s in lab, s
def cat(c):
    l = f'played for coach {c}'
    if l not in lab: C.append(['coach', l]); lab[l] = len(C) - 1
    return lab[l]
adds = collections.Counter(); log = []
for p in P:
    if str(p[1]).startswith('College'): continue
    cols = [C[c][1][8:] for c in p[4] if C[c][0] == 'col']
    if len(cols) != 1 or cols[0] not in stints: continue
    if any(C[c][0] == 'transfer' for c in p[4]): continue
    dy = [int(C[c][1][-4:]) for c in p[4] if C[c][0] == 'dyear']
    y0 = dy[0] if dy else int(str(p[1])[:4])   # draft 2019 = last college season 2018-19 (ends 2019)
    teen = any(C[c][1] == 'debuted as a teenager' for c in p[4])
    by = [int(C[c][1][-4:]) for c in p[4] if C[c][0] == 'born']
    age = y0 - by[0] if by else 99   # age in the draft year: 20 or under = at most 2 college seasons, 21 = 3
    back = 1 if teen or age <= 20 else 2 if age == 21 else 3
    for coach, a, b in stints[cols[0]]:
        if a <= y0 - back and y0 <= b:
            ci = cat(coach)
            if ci not in p[4]: p[4].append(ci); p[4].sort(); adds[coach] += 1; log.append(f'{p[0]} ({p[1]}) | {cols[0]} | {coach}')
names = collections.defaultdict(list)
for p in P:
    if p[3] == 1 and not str(p[1]).startswith('College'): names[p[0]].append(p)
for l in open(os.path.join(os.path.dirname(__file__), 'coaches/college_basketball_hand.txt'), encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    nm, coach = [x.strip() for x in l.split('|')]
    assert len(names[nm]) == 1, (nm, len(names[nm]))   # one well-known player with that name
    p = names[nm][0]; ci = cat(coach)
    if ci not in p[4]: p[4].append(ci); p[4].sort(); adds[coach] += 1; log.append(f'{p[0]} ({p[1]}) | hand | {coach}')
print(sum(adds.values()), 'answers added for', len(adds), 'coaches'); print(adds.most_common(12))
open('/tmp/college_coaches_nba.log', 'w').write('\n'.join(log))
if not dry: open(f'{repo}/data/basketball.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

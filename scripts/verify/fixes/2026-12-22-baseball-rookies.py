"""Baseball players mlb_current.py can't place by itself. Run before it: python3 scripts/verify/fixes/2026-12-22-baseball-rookies.py .
Chase DeLauter (MLB 800050) was missing: he debuted in the 2025 postseason, so neither Lahman nor the 2026-debut list had him.
Luis García Jr. (MLB 671277) shares his name; 133 career games at first base."""
import json, sys
path = f'{sys.argv[1]}/data/baseball.json'
d = json.load(open(path)); lab = {l: i for i, (t, l) in enumerate(d['cats'])}
def add(p, labels):
    for l in labels:
        if l not in lab: print('no category:', l); continue
        if lab[l] not in p[4]: p[4].append(lab[l]); print('add', p[0], '|', l)
    p[4].sort()
de = next((p for p in d['players'] if p[0] == 'Chase DeLauter'), None)
if not de: de = ['Chase DeLauter', '2025–2026', 'OF', 0, []]; d['players'].append(de)
add(de, ['played for the Guardians', 'played outfield', 'played outfield for the Guardians', 'batted left-handed', 'was born in 2001', 'was born in October',
         'was born in Maryland', 'went to James Madison', 'shares the first name Chase', 'has a last name starting with D', 'played in the 2020s'])
add(next(p for p in d['players'] if p[0] == 'Luis Garcia' and p[1] == '2020–2026'), ['played first base'])
json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))

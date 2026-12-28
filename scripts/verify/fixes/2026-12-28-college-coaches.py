"""Connor 2026-12-28: Bernie Kosar wasn't accepted for "played for coach Howard Schnellenberger". Applies the new pre-2004 rule of
college_coaches.py and assistant_coaches.py (a drafted, one-college player was there in both seasons before his draft) without their
roster downloads. Only adds players to coach questions that already exist. Usage: python3 2026-12-28-college-coaches.py <repo> [--dry]"""
import collections, json, os, re, sys
repo = sys.argv[1]; V = f'{repo}/scripts/verify'; d = json.load(open(f'{repo}/data/football.json')); C, P = d['cats'], d['players']
lab = {l: i for i, (t, l) in enumerate(C)}; src = open(f'{V}/assistant_coaches.py').read()
exec(src[src.index('ALIAS = {'):src.index('gcol = {')])
def school(*ss):
    for s in ss:
        s = re.sub(r'\s+football$', '', s.strip()); w = ALIAS.get(s, s).split()
        for k in range(len(w), 0, -1):
            t = ALIAS.get(' '.join(w[:k]), ' '.join(w[:k]))
            if 'went to ' + t in lab: return t
NFLNAME = re.compile('|'.join(re.escape(m) for m in re.findall(r"\('([^']+)','", src[src.index("[('Arizona"):src.index(']:\n    NFL[')])))
at = collections.defaultdict(set)   # (school, season) -> coaches
for f, col in (('college_football', 3), ('stints_football', 5)):
    for l in open(f'{V}/coaches/{f}.txt', encoding='utf-8'):
        x = [q.strip() for q in l.split('|')]
        if l.startswith('#') or len(x) < col: continue
        if col == 5 and (NFLNAME.match(x[2]) or NFLNAME.match(x[1])): continue
        s = x[1] if col == 3 and 'went to ' + x[1] in lab else school(x[1], x[2] if col == 5 else x[1])
        a, b = map(int, x[col - 1 if col == 3 else 3].split('-'))
        for y in range(a, min(b, 2003) + 1): at[(s, y)].add(x[0])
log = []
for p in P:
    if str(p[1]).startswith('College'): continue
    cols = [C[c][1][8:] for c in p[4] if C[c][0] == 'col']; dy = [int(C[c][1][-4:]) for c in p[4] if C[c][0] == 'dyear']
    if len(cols) != 1 or not dy: continue
    for coach in sorted(at[(cols[0], dy[0] - 1)] | at[(cols[0], dy[0] - 2)]):
        ci = lab.get('played for coach ' + coach)
        if ci is not None and ci not in p[4]: p[4].append(ci); log.append((p[0], p[1], p[3], cols[0], dy[0], coach, [y for y in (dy[0] - 2, dy[0] - 1) if coach in at[(cols[0], y)]]))
    p[4].sort()
# earlier college years, by hand from the player's Wikipedia page: Vinny Testaverde was at Miami 1982-1986
for name, coach in [('Vinny Testaverde', 'Howard Schnellenberger')]:
    p = next(p for p in P if p[0] == name); ci = lab['played for coach ' + coach]
    if ci not in p[4]: p[4].append(ci); p[4].sort(); log.append((name, p[1], p[3], 'Miami', 1987, coach, [1982, 1983]))
print(len(log), 'answers for', len({x[5] for x in log}), 'coaches,', len({x[:2] for x in log}), 'players')
if '--dry' not in sys.argv: open(f'{repo}/data/football.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

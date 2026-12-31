"""Single mistakes from Connor's NFL audit (2026-12-31) that scripts/verify/nfl_facts.py can't fix by rule: three players listed twice, and entries
holding a namesake's or another player's facts. Run before nfl_facts.py. Safe to re-run. Usage: python3 scripts/verify/fixes/2026-12-31-nfl-audit.py <repo>"""
import json, re, sys
path = f'{sys.argv[1]}/data/football.json'; d = json.load(open(path, encoding='utf-8')); C, P = d['cats'], d['players']; lab = {l: i for i, (t, l) in enumerate(C)}
yrs = lambda p: [int(x) for x in re.findall(r'\d{4}', p[1])]
find = lambda n, y, pos: next((i for i, p in enumerate(P) if (p[0], p[1], p[2]) == (n, y, pos)), None)

# ---- one person, two entries: (entry that stays, entry that goes, name shown); nflverse has one id for each pair
NAME = ('letter', 'word', 'first', 'suffix', 'hyph', 'allit'); holes = []
for a, b, shown in ((('Mike Green', '2002–2008', 'DB'), ('Michael Green', '2000–2001', 'DB'), 'Mike Green'),
                    (('Cam Brown', '2020–2023', 'LB'), ('Cameron Brown', '2020–2024', 'LB'), 'Cam Brown'),
                    (('Nathan Rourke', '2023', 'QB'), ('Nathan Rourke', '2022', 'QB'), 'Nathan Rourke')):
    i, j = find(*a), find(*b)
    if i is None or j is None: print('already merged:', shown); continue
    k, o = P[i], P[j]; y = yrs(k) + yrs(o); k[4] = sorted(set(k[4]) | {c for c in o[4] if C[c][0] not in NAME}); k[0], k[1] = shown, f'{min(y)}–{max(y)}'; k[3] = max(k[3], o[3])
    al = [n for n in dict.fromkeys(([*k[5].split(' / ')] if len(k) > 5 and k[5] else []) + [a[0], b[0]] + ([*o[5].split(' / ')] if len(o) > 5 and o[5] else [])) if n != shown]
    if al: k[5:6] = [' / '.join(al)]
    holes.append(j); print('merged', a, b)
for h in sorted(holes):   # filled with a current college player from the end of the list, so nobody else moves
    j = max(x for x, p in enumerate(P) if p[1].startswith('College')); P[h] = P.pop(j)

# ---- facts that belong to someone else, and facts nflverse's one-row-per-player tables miss
FIX = [
 # nobody but the Buccaneers' No. 1 pick of 1986, who went back into the 1987 draft; one Pro Bowl (1990 season)
 (('Bo Jackson', '1987–1990', 'RB'), [], ['was drafted in 1986', 'was a round 7 pick', 'made a Pro Bowl']),
 # the quarterback (Long Beach State, 1989 Packers pick) had the Ohio State receiver's draft
 (('Jeff Graham', '1991–1995', 'QB'), ['was drafted by the Steelers', 'was drafted in 1991', 'was a round 2 pick'], []),
 # drafted once, 1980 round 10 by the Cowboys
 (('Matthew Teague', '1981', 'DL'), ['was drafted by the Falcons', 'was a No. 1 overall pick'], []),
 # a Fordham tight end who never got into a game, mixed with Quinnen Williams
 (('Isaiah Searight', '2019', 'DL'), '*', ['went to Fordham', 'went undrafted']),
 # Army linebacker, mixed with Andre Carter of Indiana and Western Michigan (Bengals practice squad)
 (('Andre Carter II', '2023–2026', 'LB'), ['went to Indiana', 'went to Western Michigan', 'played for the Bengals', 'was born in June', 'is from Michigan (hometown)', 'wore #46', 'played at more than one college (JUCO counts)'], []),
 # a listing at 180 pounds or less in nflverse rosters
 *[((n, None, None), [], ['weighed 180 pounds or less']) for n in ('Penny Hart', 'Tavon Austin', 'Victor Bolden')],
 (('Derrick Mason', '1997–2010', 'WR'), [], ['played 15 or more seasons']),   # 1997-2011
]
for (n, y, pos), out, more in FIX:
    es = [p for p in P if p[0] == n and (y is None or (p[1] == y and p[2] == pos))]
    if len(es) != 1: print('NOT FOUND', n, y, pos, len(es)); continue
    p = es[0]; have = {C[c][1] for c in p[4]}; bad = [l for l in more if l not in lab]
    if bad: sys.exit(f'no such category {bad}')
    gone = have - set(more) if out == '*' else have & set(out); new = set(more) - have
    p[4] = sorted({lab[l] for l in (have - gone) | set(more)})
    if gone or new: print(n, '| out', sorted(gone), '| in', sorted(new))
for p in P:
    if p[0] == 'Isaiah Searight': p[2], p[3] = 'TE', 0; p[5:] = ['', [lab['played for the Giants']]]
    if p[0] == 'Derrick Mason' and p[1] == '1997–2010': p[1] = '1997–2011'
json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

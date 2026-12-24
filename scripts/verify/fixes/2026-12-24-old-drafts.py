"""Draft facts for NFL and AFL drafts 1936-1973 (nflverse draft data starts 1974). Source: Wikipedia's "<year> NFL draft" and
"<year> American Football League draft" pages (raw wikitext, saved in $DRAFTS by the fetch loop in this folder's .sh). Parsed into
picks.json by /tmp/dp/parse.py (copy: old_drafts_parse.py). A pick goes to a player only when the name matches and his NFL career starts
0-5 years after the draft (6 in the war years); with several such players, the college must match too. Adds only.
Usage: python3 2026-12-24-old-drafts.py <repo> <picks.json> [--write]"""
import collections, json, re, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from src import norm
repo, pj = sys.argv[1], sys.argv[2]; write = '--write' in sys.argv
d = json.load(open(f'{repo}/data/football.json')); C = d['cats']; P = d['players']; lab = {l: i for i, (t, l) in enumerate(C)}
R1, LATE, NO1 = lab['was a first-round pick'], lab['was picked in the 7th round or later'], lab['was a No. 1 overall pick']
TOP5, TOP10, UND = lab['was a top-5 pick'], lab['was a top-10 pick'], lab['went undrafted']
RND = {k: lab[f'was a round {k} pick'] for k in range(2, 8)}
names = lambda p: [p[0]] + ([a for a in p[5].split(' / ') if a] if len(p) > 5 and isinstance(p[5], str) else [])
by = collections.defaultdict(list)
for i, p in enumerate(P):
    if str(p[1]).startswith('College'): continue
    for n in names(p): by[norm(n)].append(i)
def start(p):
    m = re.findall(r'\d{4}', str(p[1])); return int(m[0]) if m else None
cols = lambda p: [C[c][1][8:] for c in p[4] if C[c][0] == 'col']
DEFUNCT = re.compile(r'Yanks|Bulldogs|Brooklyn|Boston Redskins|Phil-Pitt|Card-Pitt')
def team_cat(pk):
    t = re.sub(r'\s*\(.*?\)', '', pk['team0'] or pk['team']).strip()
    if DEFUNCT.search(t) or (t == 'Dallas Texans' and pk['lg'] == 'NFL') or (t == 'Baltimore Colts' and pk['y'] < 1953): return None
    nk = {'Redskins': 'Washington Commanders', 'Titans': 'Jets', 'Texans': 'Chiefs', 'Pirates': 'Steelers'}.get(t.split()[-1], t.split()[-1]) if t else None
    if t == 'Houston Texans': return None
    return lab.get(f'was drafted by the {nk}')
picks = [p for p in json.load(open(pj)) if p['y'] <= 1973]
add = collections.Counter(); amb = []; log = []
for pk in picks:
    cand = [i for i in set(by.get(norm(pk['name']), [])) if start(P[i]) and 0 <= start(P[i]) - pk['y'] <= (6 if 1942 <= pk['y'] <= 1946 else 5)]
    if len(cand) > 1:
        cc = norm(pk['col']); cand = [i for i in cand if any(norm(c) and (norm(c) in cc or cc in norm(c)) for c in cols(P[i]))]
    if len(cand) != 1:
        if by.get(norm(pk['name'])) and pk['rnd'] == 1: amb.append((pk['y'], pk['name'], len(cand)))
        continue
    p = P[cand[0]]; new = []
    r = pk['rnd']
    if r == 1: new.append(R1)
    if r == 1 and pk['pick'] == 1: new.append(NO1)
    if r == 1 and 0 < pk['pick'] <= 5: new.append(TOP5)
    if r == 1 and 0 < pk['pick'] <= 10: new.append(TOP10)
    if 2 <= r <= 7: new.append(RND[r])
    if r >= 7: new.append(LATE)
    tc = team_cat(pk)
    if tc is not None: new.append(tc)
    for c in new:
        if c not in p[4]: p[4].append(c); add[C[c][1]] += 1; log.append(f"{p[0]} | {p[1]} | {pk['y']} {pk['lg']} r{r} p{pk['pick']} {pk['team0']} | {C[c][1]}")
    if new and UND in p[4]: p[4].remove(UND); add['removed went undrafted'] += 1
print(sum(add.values()), add.most_common(50)); print('first-rounders not matched:', len(amb), amb[:40])
open('/tmp/dp/log.txt', 'w').write('\n'.join(log))
if write: open(f'{repo}/data/football.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

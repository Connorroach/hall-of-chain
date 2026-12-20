"""Apply a team check report: drop 'played for the X' answers the source says are wrong (plus the 'both', 'rival',
'played <pos> for the X' and 'N or more teams' answers that relied on them) and add the missing ones.
Usage: python3 fix_teams.py <repo> <sport> <report.json> [--dry]. Answers from the current season (last year >= CUR) are
only listed, never dropped, because a call-up may not have played yet. Prints every change."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__)); import compare
repo, sport, rep = sys.argv[1:4]; dry = '--dry' in sys.argv
CUR = int(os.environ.get('CUR', '2026'))
d, byname, lab = compare.load(repo, sport); r = json.load(open(rep))
cats = d['cats']
def find(name, yrs):
    return [i for i in byname.get(compare.norm(name), []) if d['players'][i][0] == name and (yrs is None or d['players'][i][1] == yrs)]
def teams_in(lbl):
    return re.findall(r'the ((?:[A-Z0-9.][\w.\'-]*\s?)+?)(?= and |$)', lbl)
removed = added = 0; held = []
for l, v in r.items():
    if 'wrong' not in v or l not in lab: continue
    nick = l.replace('played for the ', ''); ci = lab[l]
    for name, yrs, other in v['wrong']:
        last = max(int(x) for x in re.findall(r'\d{4}', yrs)) if re.findall(r'\d{4}', yrs) else 0
        if last >= CUR: held.append((l, name, yrs)); continue
        for i in find(name, yrs):
            p = d['players'][i]
            drop = [c for c in p[4] if c == ci or (cats[c][0] in ('both', 'rival', 'posteam', 'colteam') and nick in teams_in(cats[c][1]))]
            for c in drop: p[4].remove(c)
            nteams = sum(1 for c in p[4] if cats[c][0] == 'team')
            for c in list(p[4]):
                m = re.match(r'played for (\d+) or more teams', cats[c][1])
                if cats[c][0] == 'journey' and m and nteams < int(m.group(1)): p[4].remove(c); drop.append(c)
            if drop: removed += 1; print('drop', p[0], p[1], '|', '; '.join(cats[c][1] for c in drop))
    for row in v.get('missing', []):
        name = row[0]
        for i in find(name, None):
            p = d['players'][i]
            if ci not in p[4]: p[4].append(ci); p[4].sort(); added += 1; print('add ', p[0], p[1], '|', l)
print(f'{removed} players lost wrong team answers, {added} answers added; held (current season, check by hand): {held}')
if not dry: open(f'{repo}/data/{sport}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

"""Every coaching job (head coach AND assistant/coordinator) of each coach in the game's "played for coach X" categories,
read from the coach's Wikipedia infobox (coach_years/coach_team rows, or past_coaching bullets).
Connor 2026-12-20: assistants count (Joe Brady coached Joe Burrow as LSU passing game coordinator).
Usage: python3 coach_stints.py <repo> <football|basketball> -> coaches/stints_<sport>.txt  (coach | team text | y0-y1 | role)
Needs the wiki cache from fetch (en.wikipedia.org API), path $WIKI (default /tmp/wk/<sport>.json)."""
import json, os, re, sys
sp = sys.argv[2]; repo = sys.argv[1]
W = json.load(open(os.environ.get('WIKI', f'/tmp/wk/{sp}.json')))
NOW = 2026
SKIP = re.compile(r'intern|scout|consultant|analyst|volunteer|director|coordinator of (football )?operations|recruiting coordinator(?! &)|personnel|administrat|general manager|\bGM\b|player personnel|video', re.I)

def clean(s):
    s = re.sub(r'<ref[^>]*/>|<ref.*?</ref>', '', s, flags=re.S)
    Y = r'(?:nfly|cfby|cfb year|nfl year|nbay|NBA Year|nba year|cbby|cbb year|afly|year)'
    s = re.sub(r'\{\{' + Y + r'\|(\d{4})\|(\d{4})[^}]*\}\}', r'\1–\2', s, flags=re.I)
    s = re.sub(r'\{\{' + Y + r'\|(\d{4})[^}]*\}\}', r'\1', s, flags=re.I)
    s = re.sub(r'\{\{(?:ubl|plainlist|unbulleted list)\|', '', s, flags=re.I)
    return s
def years(s):
    s = re.sub(r'\[\[[^]|]*\|', '', s)
    ys = [int(y) for y in re.findall(r'(?<!\d)(1[89]\d\d|20[0-3]\d)(?!\d)', s)]
    if not ys: return None
    y1 = NOW if re.search(r'present', s, re.I) else max(ys)
    return min(ys), max(y1, max(ys))
def team(s):
    s = re.sub(r'^[\s*]+', '', s)
    m = re.match(r"'*\[\[([^]|]+)(?:\|([^]]+))?\]\]", s)
    if m: return (m.group(2) or m.group(1)).strip(), m.group(1).strip()
    s = re.split(r'\s\(|<br|\{\{', s)[0]
    m = re.search(r'\[\[([^]|]+)(?:\|([^]]+))?\]\]', s)
    if m: return (m.group(2) or m.group(1)).strip(), m.group(1).strip()
    t = re.split(r'\(|<br|\{\{', s)[0].strip(" *'"); return t, t
def role(s):
    m = re.findall(r'\(([^()]*)\)', re.sub(r'\[\[[^]|]*\|([^]]*)\]\]', r'\1', re.sub(r'\[\[([^]|]*)\]\]', r'\1', s)))
    m = [x for x in m if not re.fullmatch(r'[\d–\-, present]+', x.strip())]
    return m[-1].strip() if m else ''
out = []
for key, v in sorted(W.items()):
    coach = key.split('|')[0]
    t = clean(v['text']); got = []
    rows = dict(re.findall(r'\|\s*coach_years(\d+)\s*=\s*([^\n]*)', t))
    for k, ys in rows.items():
        m = re.search(r'\|\s*coach_team' + k + r'\s*=\s*([^\n]*)', t)
        if not m: continue
        y = years(ys); tm = m.group(1)
        if y and tm.strip(): got.append((team(tm), y, role(tm)))
    if not got:
        m = re.search(r'\|\s*past_coaching\s*=(.*?)(?=\n\s*\|\s*[a-z_]+\s*=|\n\}\})', t, re.S)
        if m:
            lines = m.group(1).split('\n'); cur = None
            for l in lines:
                l2 = l.strip()
                if l2.startswith('**') and cur:
                    y = years(l2); r = re.sub(r'\(.*', '', re.sub(r'^\*+\s*', '', l2)).strip()
                    if y: got.append((cur[0], y, r))
                    cur[2] = True
                elif l2.startswith('*'):
                    tm = team(l2); head = l2.split('<br')[0]; y = years(head)
                    r = re.sub(r'.*<br\s*/?>', '', l2).strip() if '<br' in l2 else ''
                    if y: got.append((tm, y, r)); cur = [tm, y, False]
    for (lab, tgt), (a, b), r in got:
        if b - a > 45: continue
        if SKIP.search(r): continue
        out.append(f'{coach} | {lab} | {tgt} | {a}-{b} | {r[:60]}')
open(f'{repo}/scripts/verify/coaches/stints_{sp}.txt', 'w').write('# coach | team label | wiki link | seasons | role (from Wikipedia infobox)\n' + '\n'.join(out) + '\n')
have = {l.split(' | ')[0] for l in out}; W = {k.split('|')[0]: 1 for k in W}
print(len(out), 'stints for', len(have), 'of', len(W), 'coaches. No stints:', [c for c in W if c not in have])

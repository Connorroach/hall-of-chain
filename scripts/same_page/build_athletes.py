"""Builds data/same-athlete.json: who the athletes game (/same-athlete) knows and what they share. See README.md here.

usage: python3 build_athletes.py WIKIDATA_DIR ../../data
WIKIDATA_DIR holds <sport>.json files made by wikidata_fame.py (how many Wikipedia languages cover each athlete).
"""
import html, json, math, os, re, sys, unicodedata
from collections import Counter, defaultdict
from athletes_hand import CITY, GOAT, MOVED, OTHER, PIONEER, TOP, TWO_SPORTS

LG = dict(football='NFL', basketball='NBA', baseball='MLB', hockey='NHL', soccer='Soccer', golf='Golf')
KEEP = dict(football=4500, basketball=2600, baseball=3600, hockey=2200, soccer=2600, golf=350)   # athletes the player can pick
SAY = dict(football=230, basketball=210, baseball=150, hockey=90, soccer=95, golf=35)             # stars the computer may name
FAMET = {'stat', 'award', 'honor', 'allstar', 'hof', 'champ', 'mile', 'career', 'pick1', 'heis', 'oneteam', 'strophy', 'sboot', 'wcwin', 'wcgoal', 'scap', 'gmajany', 'gmulti', 'gslam', 'gw20', 'no1', 'gplay', 'fedex'}
key = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower())

def place(l):
    l = re.sub(r'^(was born in|is from|played for the) (the )?', '', l); return re.sub(r' (\(hometown\)|national team)$', '', l)

def city(sp, team, y):
    """the team's town during this career; none if the team moved part-way through it"""
    now = CITY.get(sp, {}).get(team)
    if not now or not y: return now
    for end, c in MOVED.get((sp, team), []):
        if y[0] <= end: return c if y[1] <= end else None
    return now

def facts(sp, t, l, y):
    """(kind, label) pairs for one category; label is shown to players as what two athletes have in common"""
    if t == 'team':
        n = re.sub(r'^played for (the )?', '', l); out = [('team', f'{n} ({LG[sp]})')]
        c = city(sp, n, y); return out + ([('city', c)] if c else [])
    if t == 'col' and l.startswith('went to '): return [('col', l[8:])]
    if t in ('bplace', 'bprov', 'hstate', 'natl', 'country'): return [('place', place(l))]
    if t == 'coach': return [('coach', re.sub(r'^played for (coach|manager) ', 'coach ', l))]
    if t == 'num': return [('num', l.replace('wore ', ''))]
    if t == 'wcnum': return [('num', l.replace('wore No. ', '#').replace(' at a World Cup', ''))]
    if t == 'pos': return [('pos', f'{re.sub(r"^(played on the|played|was a|is a) ", "", l)} ({LG[sp]})')]
    if t == 'hof' or 'Hall of Fame' in l: return [('honor', 'Hall of Fame')]
    if re.search(r'\bMVP\b', l) and t in ('award', 'strophy'): return [('honor', 'MVP winners')]
    if t == 'champ': return [('champ', l.replace('won ', '').replace('the ', '').replace('an ', '').replace('a ', '', 1) + ' winners')]
    if t == 'pick1': return [('honor', 'No. 1 overall picks')]
    if t == 'heis' and 'won' in l: return [('honor', 'Heisman winners')]
    if t in ('mile', 'wcwin', 'gmajany', 'gslam', 'ctitle') or t == 'strophy' and l.startswith(('won', 'was named')) or t in ('gmaj',): return [('feat', l)]
    if t == 'dad': return [('misc', 'dad was a pro too')]
    if t == 'liv': return [('misc', 'LIV Golf')]
    return []

def years(s, sp):
    y = [int(x) for x in re.findall(r'\d{4}', s or '')]
    if not y: return None
    if sp == 'soccer': return y[0] + 19, min(y[0] + 35, 2026)
    return y[0], y[-1]

def main(wd, out):
    people = []
    for sp in LG:
        d = json.load(open(os.path.join(out, sp + '.json'))); cats = [(t, html.unescape(l)) for t, l in d['cats']]
        links = {}
        for n, c, *_ in json.load(open(os.path.join(wd, sp + '.json'))): links.setdefault(key(n), c)
        top = {key(n) for n in TOP[sp].replace('\n', '|').split('|')}; best = {}
        rows = []
        for p in d['players']:
            y = years(p[1], sp); aw = sum(cats[c][0] in FAMET for c in p[4])
            f = aw + .25 * min(20, (y[1] - y[0] + 1 if y and sp != 'soccer' else 0)) + (.03 * max(0, y[1] - 1970) if y else 0)
            rows.append([p, y, f])
        rows.sort(key=lambda r: -r[2]); mx = rows[0][2]; ml = math.log(1 + max(links.get(key(r[0][0]), 0) for r in rows[:3000]))
        claimed = set()
        for r in rows:   # the best player of a name gets that name's fame
            k = key(r[0][0]); first = k not in claimed; claimed.add(k)
            r[2] = r[2] / mx + (1.5 * math.log(1 + links.get(k, 0)) / ml if first else 0) + (1.2 if first and k in top else 0)
        rows.sort(key=lambda r: -r[2])
        for p, y, f in rows[:KEEP[sp]]:
            fs = {x for c in p[4] for x in facts(sp, *cats[c], y)}
            people.append(dict(n=html.unescape(p[0]), sp=LG[sp], y=y, f=f / rows[0][2], fs=fs, pos=p[2], alt=p[5] if len(p) > 5 else ''))
        for q in people[-min(KEEP[sp], len(rows)):][:SAY[sp]]: q['say'] = 1
    have = {(key(p['n']), p['sp']) for p in people}
    towns = {c for m in CITY.values() for c in m.values()}; cols = {l for p in people for k, l in p['fs'] if k == 'col'}
    for line in OTHER.split('\n'):
        n, sp, country, y, tags = line.split('|')
        fs = {('place', country)}
        for t in filter(None, tags.split(',')):
            if t in ('goat', 'pioneer'): fs.add(('honor', {'goat': 'All-time greats', 'pioneer': 'Pioneers'}[t]))
            elif t == 'siblings': fs.add(('misc', 'famous siblings'))
            elif t == 'olympic gold': fs.add(('honor', 'Olympic gold'))
            elif t in towns: fs.add(('city', t))
            elif t in cols: fs.add(('col', t))
            else: fs.add(('place', t))
        if sp == 'Basketball': sp = 'WNBA'
        if (key(n), sp) in have: print('already there:', n); continue
        people.append(dict(n=n, sp=sp, y=tuple(map(int, y.split('-'))), f=.8, fs=fs, pos=country, alt='', say=1))
    for n in TWO_SPORTS:   # one person listed under two sports
        same = sorted((p for p in people if key(p['n']) == key(n)), key=lambda p: -p['f'])
        for q in same[1:]:
            if q['sp'] not in TWO_SPORTS[n]: continue
            same[0]['fs'] |= q['fs'] | {('sport', q['sp'])}; people.remove(q)
    people.sort(key=lambda p: -p['f']); dup = Counter(); seen = Counter()
    for p in people:
        a, b = p['y'] or (0, 0)
        p['fs'].add(('sport', p['sp'] if p['sp'] != 'WNBA' else 'NBA'))
        if p['sp'] == 'WNBA': p['fs'].add(('misc', 'WNBA'))
        if a: p['fs'] |= {('era', f'{x}s') for x in range(max(a, 1870) // 10 * 10, b + 1, 10) if min(b, x + 9) - max(a, x) >= 2}
        if a and b >= 2026 and p['sp'] != 'Soccer' or p['sp'] == 'Soccer' and a > 2009: p['fs'].add(('misc', 'active today'))
        if p['n'] in GOAT: p['fs'].add(('honor', 'All-time greats'))
        if p['n'] in PIONEER: p['fs'].add(('honor', 'Pioneers'))
        p['fs'].add(('first', 'the name ' + p['n'].split()[0]))
        dup[p['n']] += 1   # the best-known athlete keeps the plain name
        lab = p['n'] if dup[p['n']] == 1 else f"{p['n']} ({p['sp']}, {p['pos']})" if p['pos'] else f"{p['n']} ({p['sp']})"
        seen[lab] += 1; p['lab'] = lab if seen[lab] == 1 else f"{lab[:-1]}, {a})"
    n = Counter(x for p in people for x in p['fs']); ns = Counter(x for p in people if p.get('say') for x in p['fs'])
    use = [x for x, c in n.items() if c > 1 and (ns[x] or x[0] in ('team', 'col', 'city'))]
    W = dict(team=2.6, city=1.2, col=2, place=.9, coach=.6, num=.8, pos=.8, honor=1.1, champ=.7, feat=1, misc=.7, sport=1.5, era=.7, first=1.1)
    N = sum(1 for p in people if p.get('say')); ids = {x: i for i, x in enumerate(use)}
    wt = [round(W[k] * math.log(1 + N / (ns[(k, l)] + 3)), 2) for k, l in use]
    P = [[p['lab'], p['sp'], f"{p['y'][0]}-{p['y'][1]}" if p['y'] and p['sp'] != 'Soccer' else '', round(p['f'], 2), 1 if p.get('say') else 0, sorted(ids[x] for x in p['fs'] if x in ids)] + ([p['alt']] if isinstance(p['alt'], str) and p['alt'] else []) for p in sorted(people, key=lambda p: -p['f'])]
    path = os.path.join(out, 'same-athlete.json')
    json.dump({'facts': [[k, l] for k, l in use], 'w': wt, 'p': P}, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)
    print(len(P), 'athletes,', N, 'the computer can say,', len(use), 'facts,', os.path.getsize(path), 'bytes')
    return P, use, wt

if __name__ == '__main__': main(*sys.argv[1:3])

"""Builds data/same-athlete-more.json: every other athlete a player of /same-athlete can pick, on top of data/same-athlete.json. See README.md here.

usage: python3 add_more.py WIKIDATA_DIR OTHERS.json ../../data
WIKIDATA_DIR is the output of wikidata_fame.py and OTHERS.json that of wikidata_others.py.

The computer never names anyone from this file, and no existing athlete, fact or weight changes, so its answers stay the same
in games people are in the middle of. Facts the page can work out itself (sport, decades, first name, playing today) are left out.
"""
import html, json, math, os, re, sys
from collections import Counter, defaultdict
from athletes_hand import NOT_ATHLETES, RENAME, SAME_PERSON, TWO_SPORTS
from build_athletes import FAMET, LG, facts, key, years

COUNTRY = {'United States of America': 'United States', 'Kingdom of the Netherlands': 'Netherlands', 'Czech Republic': 'Czechia', 'Republic of Ireland': 'Ireland', 'Germany': 'Germany'}
WTOWN = dict(zip('Fever|Sky|Mercury|Storm|Sparks|Aces|Liberty|Wings|Sun|Mystics|Lynx|Dream|Comets|Monarchs|Sting|Rockers|Shock|Valkyries|Tempo|Fire'.split('|'),
    'Indianapolis|Chicago|Phoenix|Seattle|Los Angeles|Las Vegas|New York City|Dallas||Washington DC|Minnesota|Atlanta|Houston|Sacramento|Charlotte|Cleveland|Detroit|San Francisco|Toronto|Portland'.split('|')))

def main(wd, others, out):
    core = json.load(open(os.path.join(out, 'same-athlete.json'))); F = [tuple(f) for f in core['facts']]; ids = {f: i for i, f in enumerate(F)}
    labels = {p[0] for p in core['p']}; bare = lambda s: re.sub(r' \([^)]*\)$', '', s)
    waiting = defaultdict(list)
    for p in core['p']: waiting[(key(bare(p[0])), p[1])].append(p)
    known = defaultdict(list)     # name -> first seasons, to spot one person listed under two sports
    new, lost = [], []
    for sp in LG:
        d = json.load(open(os.path.join(out, sp + '.json'))); cats = [(t, html.unescape(l)) for t, l in d['cats']]; links = {}
        path = os.path.join(wd, sp + '.json')
        for n, c, *_ in json.load(open(path)) if os.path.exists(path) else []: links.setdefault(key(n), c)
        rows = []
        for p in d['players']:
            y = years(p[1], sp); aw = sum(cats[c][0] in FAMET for c in p[4])
            fs = {ids[x] for c in p[4] for x in facts(sp, *cats[c], y) if x in ids}
            span = f'{y[0]}-{y[1]}' if y else ''
            rows.append(dict(p=p, y=y, fs=fs, span=span, f=aw + (.25 * min(20, y[1] - y[0] + 1) if y and sp != 'soccer' else 0) + (.03 * max(0, y[1] - 1970) if y else 0), k=key(html.unescape(p[0]))))
        # which rows are already in same-athlete.json: same name and sport, closest facts
        byname = defaultdict(list)
        for r in rows: byname[r['k']].append(r)
        for (k, s), ps in waiting.items():
            if s != LG[sp]: continue
            for p in ps:
                left = [r for r in byname.get(k, []) if 'core' not in r]
                if not left: lost.append(p[0]); continue
                max(left, key=lambda r: (r['span'] == p[2], len(r['fs'] & set(p[5]))))['core'] = 1
        mx = max(r['f'] for r in rows); ml = math.log(1 + max(links.values(), default=1)); claimed = set()
        for r in sorted(rows, key=lambda r: -r['f']):
            k, p, y = r['k'], r['p'], r['y']; first = k not in claimed; claimed.add(k); n = links.get(k, 0) if first else 0
            if y: known[k].append(y[0])
            if 'core' in r or not k: continue
            if any(key(t) == k and LG[sp] in v for t, v in TWO_SPORTS.items()): continue
            if sp == 'soccer' and not (p[3] or n >= 20 or any(cats[c][1] in ('played in MLS', 'played in the NWSL') for c in p[4])): continue
            college = 'College' in p[1]
            keep = sorted(i for i in r['fs'] if F[i][0] not in ('coach', 'sport'))
            new.append(dict(n=html.unescape(p[0]), sp=LG[sp], y='' if college else r['span'], f=(r['f'] / mx + 1.5 * math.log(1 + n) / ml) / 3.7, fs=keep, pos=p[2], a=y[0] if y else 0,
                            alt=p[5] if len(p) > 5 and isinstance(p[5], str) else ''))
    if lost: print(len(lost), 'in same-athlete.json but not matched in the sport data:', lost[:20])
    coreo = {key(bare(p[0])) for p in core['p'] if p[1] not in LG.values()} | {key(n) for n in SAME_PERSON}
    seen = set(); byspn = {(key(p['n']), p['sp']) for p in new} | set(waiting); skip = {key(n) for n in NOT_ATHLETES}
    for n, sp, places, born, langs, teams, q in json.load(open(others)):
        n = RENAME.get(n, n); k = key(n)
        if re.search(r', (\d+\w\w |Prince|Princess|Baron|Lord)| of (Sweden|Monaco|Greece|Denmark|Norway|Spain|Belgium)$|/', n): continue
        if not k or q in seen or k in coreo or k in skip or (k, sp) in byspn: continue
        seen.add(q)
        if born and any(16 <= a - born <= 36 for a in known.get(k, [])): continue   # same person, already listed under the main sport
        byspn.add((k, sp))
        fs = {('place', COUNTRY.get(c, c)) for c in places if c != 'Georgia'}
        for t in teams:
            w = t.split()[-1]
            if WTOWN.get(w): fs.add(('city', WTOWN[w]))
        new.append(dict(n=n, sp=sp, y='', f=min(.4, .075 * math.log(1 + langs)), fs=sorted(ids[x] for x in fs if x in ids), pos=(places or [''])[0], a=born, alt=''))
    new.sort(key=lambda p: -p['f']); P = []; dropped = 0
    for p in new:
        n = p['n']
        for lab in (n, f"{n} ({p['sp']}, {p['pos']})" if p['pos'] else f"{n} ({p['sp']})", f"{n} ({p['sp']}, {p['pos'] + ', ' if p['pos'] else ''}{'born ' if not p['y'] or p['sp'] == 'Soccer' else ''}{p['a'] - 19 if p['sp'] == 'Soccer' else p['a']})"):
            if lab not in labels: break
        else: dropped += 1; continue
        labels.add(lab); P.append([lab, p['sp'], p['y'], round(p['f'], 2), p['fs']] + ([p['alt']] if p['alt'] else []))
    path = os.path.join(out, 'same-athlete-more.json')
    json.dump({'p': P}, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)
    print(len(P), 'more athletes,', dropped, 'dropped (same name and details),', os.path.getsize(path), 'bytes', dict(Counter(p[1] for p in P)))

if __name__ == '__main__': main(*sys.argv[1:4])

"""Golf, fall 2026: Marco Penge won the RSM Classic (22-23 Nov 2026), and LIV Golf said on 5 Nov 2026 that it is
winding down, so its 2026 teams are now in the past tense. The other fall winners were already in.
Safe to re-run. Usage: python3 scripts/verify/fixes/2026-12-22-golf.py <repo>"""
import json, sys
path = f"{sys.argv[1]}/data/golf.json"
d = json.load(open(path, encoding='utf-8'))
for c in d['cats']:
    if c[0] == 'livteam':
        c[1] = c[1].replace('plays for', 'played for', 1)
at = {c[1]: i for i, c in enumerate(d['cats'])}
p = next(p for p in d['players'] if p[0] == 'Marco Penge')
p[1], p[3] = '2026', 1
p[4] = sorted(set(p[4]) | {at[l] for l in ('won the RSM Classic (2012–2026)', 'has a last name starting with P',
                                          'won a PGA Tour event in 2012 or later', 'won a PGA Tour event in 2026')})
json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

"""Add current college players (this season's rosters) so they count for "went to <college>" questions.
Usage: python3 college_now.py football data/football.json /root/data/cfb/r_2026.csv
They are added with notable=0 (Hall of Chain never counts on them), span "College <season>", and only their college category.
Re-running replaces the earlier batch. Run extra_cats.py afterwards (it skips these players), then verify/college_facts.py (titles, earlier schools, transfers, coaches)."""
import sys, re, json
import pandas as pd
sport, path, src = sys.argv[1:4]
nn = lambda x: re.sub(r'[^a-z]', '', str(x).lower())
ALIAS = {'football': {
  'Pittsburgh': ['Pitt'], 'Southern Miss': ['Southern Mississippi'], 'App State': ['Appalachian State'], 'UTSA': ['Texas-San Antonio'],
  'Louisiana': ['Louisiana-Lafayette'], 'Massachusetts': ['UMass'], 'San José State': ['San Jose State'], 'Grambling': ['Grambling State'],
  'Sam Houston': ['Sam Houston State'], 'UL Monroe': ['Louisiana-Monroe'], 'Nicholls': ['Nicholls State'], 'SE Louisiana': ['Southeastern Louisiana'],
  'McNeese': ['McNeese State'], 'Cal Poly': ['Cal Poly (San Luis Obispo)'], 'Pennsylvania': ['Penn'], 'UT Martin': ['Tennessee-Martin'],
  'The Citadel': ['Citadel'], 'Tennessee Tech': ['Tennessee Technological Univ'], 'Northwestern State': ['Northwestern State (LA)'],
  'Arkansas-Pine Bluff': ['Arkansas at Pine Bluff'], 'East Texas A&M': ['Texas A&M-Commerce'], 'Monmouth': ['Monmouth, N.J.'],
}, 'basketball': {
  'North Carolina': ['UNC'], 'Pittsburgh': ['Pitt'], 'Massachusetts': ['UMass'], 'Long Beach State': ['Cal State Long Beach'],
  'Charleston': ['College of Charleston'], 'Austin Peay': ['Austin Peay State'], 'Grambling': ['Grambling State'], 'San José State': ['San Jose State'],
  'Seattle U': ['Seattle'], 'Loyola Maryland': ['Loyola (MD)'], 'Long Island University': ['Long Island'], 'UC Irvine': ['Irvine'], 'Utah Tech': ['Dixie State (UT)'],
}}.get(sport, {})
POS = {} if sport != 'football' else {'S': 'DB', 'CB': 'DB', 'OT': 'OL', 'OG': 'OL', 'G': 'OL', 'T': 'OL', 'C': 'OL', 'DE': 'DL', 'DT': 'DL', 'NT': 'DL', 'OLB': 'LB', 'ILB': 'LB', 'MLB': 'LB', 'FB': 'RB', 'PK': 'K', 'EDGE': 'DL', 'DB': 'DB'}
D = json.load(open(path)); cats = D['cats']
D['players'] = [p for p in D['players'] if not re.match(r'College 20(2[6-9]|[3-9]\d)(–\d\d)?$', str(p[1]))]  # keeps the college stars of fixes/2026-12-31-football-stars.py ("College 1992–1995")
col = {nn(c[1][len('went to '):]): i for i, c in enumerate(cats) if c[0] == 'col'}
lab = {c[1][len('went to '):]: i for i, c in enumerate(cats) if c[0] == 'col'}
from common import STATES
hst = {c[1]: i for i, c in enumerate(cats) if c[0] == 'hstate'}
r = pd.read_csv(src, low_memory=False)
season = int(r.season.max()); r = r[r.season == season]
seen = set(); add = 0
span = f'College {season}' if sport == 'football' else f'College {season - 1}–{str(season)[2:]}'  # basketball seasons are named by their end year
for x in r.itertuples():
    fn, ln = str(x.first_name).strip(), str(x.last_name).strip()
    if fn in ('nan', '') or ln in ('nan', ''): continue
    name = f'{fn} {ln}'
    cs = [lab[a] for a in ALIAS.get(x.team, []) if a in lab] or ([col[nn(x.team)]] if nn(x.team) in col else [])
    if not cs or (name, x.team) in seen: continue
    st = getattr(x, 'home_state', None)  # hometown state (football rosters have it) also counts for "is from <state>"
    if isinstance(st, str) and st in STATES and str(getattr(x, 'home_country', 'USA')) in ('USA', 'nan'):
        h = hst.get(f'is from {STATES[st]} (hometown)')
        if h is not None: cs = cs + [h]
    seen.add((name, x.team))
    pos = str(x.position) if isinstance(x.position, str) else ''
    D['players'].append([name, span, POS.get(pos, pos), 0, sorted(cs)]); add += 1
json.dump(D, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
print(sport, 'college players added', add, 'season', season)

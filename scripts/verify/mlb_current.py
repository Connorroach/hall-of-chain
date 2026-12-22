"""Fill in positions, handedness and birthplaces for current MLB players from the MLB Stats API.
Why: mlb.py takes these from Lahman, which stops at the previous season, so hitters who debuted this year had no position
(Travis Bazzana wasn't "played second base"), and this year's games weren't counted toward the 100-game rule for veterans.
Same rules as mlb.py: a player's main position, plus any other with 100+ career games. Safe to re-run; run after any baseball rebuild
and after extra_cats.py, then update SP sizes in index.html.
Usage: python3 scripts/verify/mlb_current.py <repo> [year]   (prints every change)"""
import json, sys, urllib.request
from collections import Counter
from src import norm
repo, year = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '2026'
SHORT = {'pitcher': 'P', 'catcher': 'C', 'first base': '1B', 'second base': '2B', 'third base': '3B', 'shortstop': 'SS', 'outfield': 'OF', 'designated hitter': 'DH'}
CODE = {'1': 'pitcher', '2': 'catcher', '3': 'first base', '4': 'second base', '5': 'third base', '6': 'shortstop', '7': 'outfield', '8': 'outfield', '9': 'outfield', '10': 'designated hitter'}
VERB = {'P': 'pitched', 'C': 'played catcher', '1B': 'played first base', '2B': 'played second base', '3B': 'played third base', 'SS': 'played shortstop', 'OF': 'played outfield'}
COUNTRY = {'Dominican Republic': 'the Dominican Republic', 'Republic of Korea': 'South Korea', 'Korea': 'South Korea', 'Bahamas': 'the Bahamas', 'Netherlands': 'the Netherlands', 'United Kingdom': 'the UK', 'Curacao': 'Curaçao'}
STATE = dict(x.split(':') for x in 'CA:California,TX:Texas,FL:Florida,NY:New York,PA:Pennsylvania,IL:Illinois,OH:Ohio,GA:Georgia,NC:North Carolina,MI:Michigan,NJ:New Jersey,VA:Virginia,WA:Washington,AZ:Arizona,MA:Massachusetts,TN:Tennessee,IN:Indiana,MO:Missouri,MD:Maryland,WI:Wisconsin,CO:Colorado,MN:Minnesota,SC:South Carolina,AL:Alabama,LA:Louisiana,KY:Kentucky,OR:Oregon,OK:Oklahoma,CT:Connecticut,UT:Utah,IA:Iowa,NV:Nevada,AR:Arkansas,MS:Mississippi,KS:Kansas,NM:New Mexico,NE:Nebraska,WV:West Virginia,ID:Idaho,HI:Hawaii,NH:New Hampshire,ME:Maine,MT:Montana,RI:Rhode Island,DE:Delaware,SD:South Dakota,ND:North Dakota,AK:Alaska,VT:Vermont,WY:Wyoming,DC:Washington, D.C.'.replace('Washington, D.C.', 'Washington; D.C.').split(','))
STATE['DC'] = 'Washington, D.C.'
api = lambda q: json.load(urllib.request.urlopen('https://statsapi.mlb.com/api/v1/' + q, timeout=60))

ids = sorted({s['player']['id'] for g in ('fielding', 'hitting', 'pitching')
              for s in api(f'stats?stats=season&group={g}&season={year}&sportId=1&playerPool=ALL&limit=6000&gameType=R')['stats'][0]['splits']})
people = []
for i in range(0, len(ids), 50):
    people += api('people?personIds=' + ','.join(map(str, ids[i:i + 50])) + '&hydrate=stats(group=fielding,type=career)')['people']

path = f'{repo}/data/baseball.json'
d = json.load(open(path)); lab = {l: i for i, (t, l) in enumerate(d['cats'])}
suffixless = lambda s: ' '.join(w for w in norm(s).split() if w not in ('jr', 'sr', 'ii', 'iii', 'iv'))
idx = {}
for p in d['players']:
    if str(p[1]).endswith(year):
        for n in {suffixless(x) for x in [p[0]] + ((p[5].split(' / ') if len(p) > 5 and p[5] else []))}: idx.setdefault(n, []).append(p)
n = Counter(); seen = set(); skipped = []
same = Counter(suffixless(q['fullName']) for q in people)
for q in people:
    new = q.get('mlbDebutDate', '')[:4] == year
    c = [p for k in {suffixless(q['fullName']), suffixless(q.get('nameFirstLast', '')), suffixless(q.get('firstName', '') + ' ' + q.get('lastName', ''))} for p in idx.get(k, [])]
    c = list({id(p): p for p in c if (str(p[1]) == year) == new}.values())
    if len(c) != 1 or same[suffixless(q['fullName'])] > 1 or id(c[0]) in seen: skipped.append((q['fullName'], q.get('mlbDebutDate'), len(c))); continue
    p = c[0]; seen.add(id(p)); tot = Counter()
    for st in q.get('stats', []):
        for s in st['splits']:
            if s['position']['code'] in CODE: tot[CODE[s['position']['code']]] += s['stat'].get('games', 0)
    main = max(tot, key=tot.get) if tot else None
    want = [('was a pitcher' if k == 'pitcher' else f'played {k}') for k, v in tot.items() if v >= 100 or (new and k == main and v)]
    if new:
        if main and p[2] != SHORT[main]:
            if p[2] == 'P' and tot['pitcher'] < 100:   # a hitter who mopped up on the mound
                p[4] = [x for x in p[4] if d['cats'][x][1] != 'was a pitcher' and not d['cats'][x][1].startswith('pitched for the ')]
                print('fix ', p[0], 'was listed as a pitcher', dict(tot)); n['not pitcher'] += 1
            p[2] = SHORT[main]
        if p[2] in VERB:
            want += [f'{VERB[p[2]]} the {d["cats"][x][1][15:]}'.replace(' the ', ' for the ', 1) for x in p[4] if d['cats'][x][0] == 'team']
        b, t = q.get('batSide', {}).get('code'), q.get('pitchHand', {}).get('code')
        if b == 'S': want.append('was a switch hitter')
        if b == 'L' and main != 'pitcher': want.append('batted left-handed')
        if t == 'L' and main == 'pitcher': want.append('was a lefty pitcher')
        k = q.get('birthCountry')
        place = STATE.get(q.get('birthStateProvince')) if k == 'USA' else COUNTRY.get(k, k)
        if place: want.append(f'was born in {place}')
    for l in want:
        if l in lab and lab[l] not in p[4]: p[4].append(lab[l]); p[4].sort(); n[l] += 1; print('add ', p[0], '|', l)
json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
print(sum(n.values()), 'changes', n.most_common(60)); print('not matched:', skipped)
print('still no position:', [p[0] for p in d['players'] if p[1] == year and not p[2]])

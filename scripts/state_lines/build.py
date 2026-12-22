"""Build game.json for State Lines from curated.py + data/football.json + data/basketball.json.
No birthplace questions (Connor, 2026-12-17)."""
import json, sys, os, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from curated import *
DATA = os.path.join(HERE, '..', '..', 'data', '')
STATES = json.load(open(os.path.join(HERE, 'states.json')))
def parse(s): return [it.split('=') for it in s.split('|') if it]
qs, pools = {}, {}
def add(t, dct): qs[t] = {k: parse(v) for k, v in dct.items() if v}
add('pro', PRO); add('d1', D1); add('cfb', CFB); add('hoops', HOOPS); add('power', POWER); add('bowl', BOWLS)
# teams by league + champions by league
home = {}
for lg, s in LEAGUE.items():
    t = 'tm_' + lg; qs[t] = {}
    for it in s.split('|'):
        team, st = it.split('@'); qs[t].setdefault(st, []).append([team]); home.setdefault(team, set()).add(st)
    pools[t] = sorted({[x for x in it.split('@')][0] for it in s.split('|')})
for lg, key in (('Super Bowl', 'ch_NFL'), ('NBA Finals', 'ch_NBA'), ('World Series', 'ch_MLB'), ('Stanley Cup', 'ch_NHL')):
    qs[key] = {}
    for team in CHAMPS[lg].split('|'):
        assert team in home, team
        for st in home[team]: qs[key].setdefault(st, []).append([team])
    pools[key] = pools['tm_' + key[3:]]
# college -> state
cstate = {}
for st, v in D1.items():
    for it in v.split('|'):
        for a in it.split('='): cstate[a] = st
cstate.update(COLLEGE_STATE)
def by_college(sport, labels):
    d = json.load(open(DATA + sport + '.json')); c = d['cats']
    ids = {i for i, x in enumerate(c) if x[1] in labels}
    out, pool = {}, []
    ps = [p for p in d['players'] if ids & set(p[4])]
    ps.sort(key=lambda p: -len(p[4]))
    for p in ps:
        pool.append(p[0])
        sts = {cstate.get(c[j][1][8:]) for j in p[4] if c[j][0] == 'col'} - {None}
        for st in sts: out.setdefault(st, []).append([p[0]])
    return out, pool
add('heis', HEIS)
for st in qs['heis']: qs['heis'][st].reverse()  # recent winners are the obvious ones
qs['nflcol'], pools['nflcol'] = by_college('football', {'made a Pro Bowl'})
qs['nbacol'], pools['nbacol'] = by_college('basketball', {'was an All-Star'})
for t in ('pro', 'd1', 'bowl', 'heis'):
    seen = {}; [seen.setdefault(a[0], a) for v in qs[t].values() for a in v]; pools[t] = list(seen.values())
for t in ('cfb', 'hoops', 'power'):  # school questions search every D1 school
    seen = {}; [seen.setdefault(a[0], a) for d in (qs['d1'], qs[t]) for v in d.values() for a in v]; pools[t] = list(seen.values())
for t, p in pools.items(): pools[t] = [a if isinstance(a, list) else [a] for a in p]
for t, d in qs.items():
    for s in d: assert s in STATES, (t, s)
    print(t, len(d), 'states', sum(len(v) for v in d.values()), 'answers', len(pools[t]), 'pool')
# pick.json: answer counts frozen on 2026-12-22, used only to choose each day's states, so new answers don't change the daily
PICK = json.load(open(os.path.join(HERE, 'pick.json')))
json.dump({'states': STATES, 'q': qs, 'pool': pools, 'pick': PICK}, open(os.path.join(HERE, 'game.json'), 'w'), separators=(',', ':'))
print(os.path.getsize(os.path.join(HERE, 'game.json')))
# Every player in all four sports, for the answer search (so any name can be picked, right or wrong).
# One line per player "Name" or "Name|Alternate name", best-known first. Fetched by the page as sl-names.json.
allp = {}
for sp in ('football', 'basketball', 'baseball', 'hockey'):
    d = json.load(open(DATA + sp + '.json'))
    for p in d['players']:
        if p[1].startswith('College'): continue  # current college players only count for college questions in the main game
        k = p[0] if len(p) < 6 or not p[5] else p[0] + '|' + p[5]
        allp[k] = max(allp.get(k, 0), len(p[4]))
names = sorted(allp, key=lambda k: -allp[k])
json.dump(names, open(os.path.join(HERE, '..', '..', 'sl-names.json'), 'w'), separators=(',', ':'))
print('names', len(names), os.path.getsize(os.path.join(HERE, '..', '..', 'sl-names.json')))

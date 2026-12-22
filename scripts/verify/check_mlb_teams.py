"""Baseball 'played for the X' answers vs Lahman (finished seasons) and Retrosheet (this season): see mlb_open.py. Needs pip install pylahman.
Only regular-season games count, so a player who appeared for a team only in the postseason shows up as wrong: read before applying."""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import compare, mlb_open
from src import norm
def run(repo, only=None):
    d, byname, lab = compare.load(repo, 'baseball'); idx = collections.defaultdict(list); out = {}
    for q in mlb_open.players():
        for n in q['names']: idx[n].append(q)
    def match(p):   # Lahman/Retrosheet players with his name whose years overlap his; the same first year wins
        lo, hi = compare.years(p); c = {id(q): q for n in compare.names_of(p) for q in idx.get(norm(n), []) if q['debut'] <= hi and q['last'] >= lo}
        return [q for q in c.values() if q['debut'] == lo] or list(c.values())
    M = [match(p) for p in d['players']]; known = {n for q in mlb_open.players() for n, _ in q['seasons']}
    for l, ci in lab.items():
        if d['cats'][ci][0] != 'team' or (only and l not in only): continue
        nick = l.replace('played for the ', ''); wrong, miss, unsure = [], [], []
        if nick not in known: out[l] = {'note': 'team not in Lahman (other league)'}; continue
        for p, c in zip(d['players'], M):
            has = [any(n == nick for n, _ in q['seasons']) for q in c]
            if ci in p[4] and not c: unsure.append((p[0], p[1]))
            elif ci in p[4] and not any(has): wrong.append((p[0], p[1], sorted({n for q in c for n, _ in q['seasons']})))
            elif ci not in p[4] and len(c) == 1 and has[0]: miss.append((p[0], c[0]['debut'], c[0]['last']))
        out[l] = {'wrong': wrong, 'missing': miss, 'unsure': unsure, 'not_in_game': []}
        print(f'{l}: {len(wrong)} wrong, {len(miss)} missing, {len(unsure)} unsure', flush=True)
    return out
if __name__ == '__main__':
    r = run(sys.argv[1], sys.argv[2:] or None)
    json.dump(r, open(os.environ.get('OUT', '/tmp/mlb_teams.json'), 'w'), indent=1)

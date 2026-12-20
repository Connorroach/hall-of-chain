"""Basketball 'played for the X' answers vs basketball-reference franchise pages (NBA/BAA seasons only)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); import src, compare
def run(repo, only=None):
    d, byname, lab = compare.load(repo, 'basketball')
    nicks = sorted((l.replace('played for the ', '') for l, ci in lab.items() if d['cats'][ci][0] == 'team'), key=len, reverse=True)
    def nick(tn):
        for n in nicks:
            if tn.endswith(' ' + n) or tn == n: return n
        return None
    sure, maybe = {}, {}   # nickname -> {norm name: (name, y0, y1)}
    poss = {}              # norm name -> set of nicknames he could have played for
    for code in src.nba_franchises():
        seasons, players = src.nba_franchise(code)
        for name, pid, a, b in players:
            ns = {nick(tn) for y, (lg, tn) in seasons.items() if a <= y <= b and lg in ('NBA', 'BAA')} - {None}
            fr = {nick(tn) for lg, tn in seasons.values() if lg in ('NBA', 'BAA')} - {None}   # Connor: every name of a franchise counts
            k = src.norm(name)
            for n in ns:
                (sure if len(ns) == 1 else maybe).setdefault(n, {})[k] = (name, a, b)
            if ns:
                for n in fr: maybe.setdefault(n, {}).setdefault(k, (name, a, b)); poss.setdefault(k, set()).add(n)
    out = {}
    for n in nicks:
        l = 'played for the ' + n
        if only and l not in only: continue
        ci = lab[l]
        srcmap = {k: [(v[0], v[1]), (v[0], v[2])] for k, v in {**maybe.get(n, {}), **sure.get(n, {})}.items()}
        m, e, u = compare.compare(d, byname, ci, srcmap)
        miss = [x for x in m if src.norm(x[0]) in sure.get(n, {})]
        wrong = [(nm, y, sorted(poss.get(src.norm(nm), []))) for nm, y in e if src.norm(nm) in poss]
        unsure = [(nm, y) for nm, y in e if src.norm(nm) not in poss]
        out[l] = {'wrong': wrong, 'missing': miss, 'unsure': unsure, 'not_in_game': u}
        print(f'{l}: {len(wrong)} wrong, {len(miss)} missing, {len(unsure)} unsure, {len(u)} not in game', flush=True)
    return out
if __name__ == '__main__':
    r = run(sys.argv[1], sys.argv[2:] or None)
    json.dump(r, open(os.environ.get('OUT', '/tmp/nba_teams.json'), 'w'), indent=1)

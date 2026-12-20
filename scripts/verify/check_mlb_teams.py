"""Baseball 'played for the X' answers vs MLB.com (statsapi). Season rosters find candidates; each player's MLB.com stats decide."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__)); import src, compare
def run(repo, only=None):
    d, byname, lab = compare.load(repo, 'baseball')
    idx = src.mlb_nick_index()            # nickname -> [(team id, year)]
    nick_of = {(t, y): n for n, prs in idx.items() for t, y in prs}
    ids = {}                              # norm name -> {person id}
    allpairs = [pr for prs in idx.values() for pr in prs]
    rost = src.pget([f'https://statsapi.mlb.com/api/v1/teams/{t}/roster?season={y}&rosterType=fullSeason' for t, y in allpairs])
    for t in rost.values():
        for r in json.loads(t or '{}').get('roster', []): ids.setdefault(src.norm(r['person'].get('fullName', '')), set()).add(r['person']['id'])
    out = {}
    for l, ci in lab.items():
        if d['cats'][ci][0] != 'team' or (only and l not in only): continue
        nick = l.replace('played for the ', '')
        if nick not in idx: out[l] = {'note': 'nickname not in MLB.com (other league)'}; continue
        m, e, u = compare.compare(d, byname, ci, src.mlb_team(idx[nick]))
        fids = {t for t, y in idx[nick]}   # Connor 2026-12-20: every era of a franchise counts as the same team
        need = {i for name, *_ in e + m for i in ids.get(src.norm(name), set())}
        src.pget([f'https://statsapi.mlb.com/api/v1/people/{i}?hydrate=stats(group=[hitting,pitching,fielding],type=yearByYear)' for i in need])
        def teams_of(name, y0=0, y1=9999):
            pids = ids.get(src.norm(name), set())
            s = set()
            for i in pids: s |= {(t, y) for t, y in (src.mlb_person_teams(i) or set()) if y0 - 1 <= y <= y1 + 1}  # same name, same years
            return s or None
        wrong, miss, unsure = [], [], []
        for name, yrs in e:
            yy = [int(x) for x in re.findall(r'\d{4}', yrs)] or [0, 9999]
            t = teams_of(name, min(yy), max(yy))
            if t is None: unsure.append((name, yrs))
            elif not ({tid for tid, y in t} & fids): wrong.append((name, yrs, sorted({nick_of.get(pr, '?') for pr in t})))
        for name, y0, y1, ours in m:
            t = teams_of(name, y0, y1)
            if t and (nick, ) and any(nick_of.get(pr) == nick for pr in t): miss.append((name, y0, y1))
        out[l] = {'wrong': wrong, 'missing': miss, 'unsure': unsure, 'not_in_game': u}
        print(f'{l}: {len(wrong)} wrong, {len(miss)} missing, {len(unsure)} unsure, {len(u)} not in game', flush=True)
    return out
if __name__ == '__main__':
    r = run(sys.argv[1], sys.argv[2:] or None)
    json.dump(r, open(os.environ.get('OUT', '/tmp/mlb_teams.json'), 'w'), indent=1)

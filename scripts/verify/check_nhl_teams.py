"""Hockey 'played for the X' answers vs NHL.com. Season rosters find candidates; each player's NHL.com page decides."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); import src, compare
NAMES = {  # NHL.com team names (all eras) -> game nickname
 'Black Hawks':'Blackhawks','Mighty Ducks':'Ducks','Mammoth':'Utah Mammoth','Hockey Club':'Utah Mammoth','St. Pats':'St. Patricks','Patricks':'St. Patricks',
}
# Connor 2026-12-20: a relocated/renamed franchise counts as the same team (Nordiques players count for the Avalanche, etc.)
LINEAGE = [['Nordiques','Avalanche'],['Whalers','Hurricanes'],['North Stars','Stars'],['Scouts','Rockies','Devils'],['Thrashers','Jets'],
           ['Winnipeg Jets (1979)','Jets','Coyotes','Utah Mammoth'],['Seals','Golden Seals','Barons'],['Arenas','St. Patricks','Maple Leafs'],
           ['Cougars','Falcons','Red Wings'],['Pirates','Quakers'],['Senators','Eagles'],['Tigers','Americans'],['Flames']]
def same(teams):
    out = set(teams)
    for grp in LINEAGE:
        if out & set(grp): out |= set(grp)
    return out
def nick_of(team):
    for k, v in NAMES.items():
        if team.endswith(k): return v
    for n in sorted(src.NHL, key=len, reverse=True):
        if team.endswith(n): return n
    return team
def run(repo, only=None):
    d, byname, lab = compare.load(repo, 'hockey')
    ids = src.nhl_ids(); out = {}
    for nick in src.NHL:
        l = f'played for the {nick}'
        if (only and l not in only) or l not in lab: continue
        m, e, u = compare.compare(d, byname, lab[l], src.nhl_team(nick))
        wrong, miss, unsure = [], [], []
        for name, yrs in e:   # we accept him; does NHL.com agree?
            pids = ids.get(src.norm(name), set())
            teams = set().union(*[{nick_of(t) for t in (src.nhl_player_teams(i) or (set(),))[0]} for i in pids]) if pids else None
            if teams is None: unsure.append((name, yrs, 'not found on NHL.com'))
            elif nick not in same(teams): wrong.append((name, yrs, sorted(teams)))
        for name, y0, y1, ours in m:
            pids = ids.get(src.norm(name), set())
            teams = set().union(*[{nick_of(t) for t in (src.nhl_player_teams(i) or (set(),))[0]} for i in pids])
            if nick in teams: miss.append((name, y0, y1))
        out[l] = {'wrong': wrong, 'missing': miss, 'unsure': unsure}
        print(f'{l}: {len(wrong)} wrong, {len(miss)} missing, {len(unsure)} unsure', flush=True)
    return out
if __name__ == '__main__':
    r = run(sys.argv[1], sys.argv[2:] or None)
    json.dump(r, open(os.environ.get('OUT', '/tmp/nhl_teams.json'), 'w'), indent=1)

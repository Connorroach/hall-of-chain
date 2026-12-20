"""Outside sources for checking Hall of Chain answers. Every fetch is cached on disk (CACHE env, default /tmp/hoc-verify)."""
import json, os, re, time, hashlib, unicodedata, urllib.request, concurrent.futures as cf
CACHE = os.environ.get('CACHE', '/tmp/hoc-verify'); os.makedirs(CACHE, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'}
_last = {}

def get(url, gap=0.0, ttl=None):
    """GET with disk cache. gap: seconds between calls to the same host (sports-reference allows ~20/min)."""
    f = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest())
    if os.path.exists(f) and (ttl is None or time.time() - os.path.getmtime(f) < ttl):
        return open(f, encoding='utf-8').read()
    host = url.split('/')[2]
    for k in range(4):
        w = _last.get(host, 0) + gap - time.time()
        if w > 0: time.sleep(w)
        _last[host] = time.time()
        try:
            s = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'replace')
            open(f, 'w', encoding='utf-8').write(s); return s
        except urllib.error.HTTPError as e:
            if e.code == 404: open(f, 'w').write(''); return ''
            if e.code == 429: time.sleep(60 * (k + 1)); continue
            time.sleep(3 * (k + 1))
        except Exception:
            time.sleep(3 * (k + 1))
    return None

def pget(urls, workers=8, **kw):
    with cf.ThreadPoolExecutor(workers) as ex: return dict(zip(urls, ex.map(lambda u: get(u, **kw), urls)))

def norm(name):
    s = unicodedata.normalize('NFKD', str(name)).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?', '', s)
    return re.sub(r'[^a-z]', '', s)

# ---------- NHL: api-web.nhle.com season rosters ----------
NHL = {  # game label nickname -> NHL API team codes
 'Americans':['NYA','BRK'],'Arenas':['TAN'],'Avalanche':['COL'],'Barons':['CLE'],'Blackhawks':['CHI'],'Blue Jackets':['CBJ'],
 'Blues':['STL'],'Bruins':['BOS'],'Bulldogs':['QBD'],'Canadiens':['MTL'],'Canucks':['VAN'],'Capitals':['WSH'],'Cougars':['DCG'],
 'Coyotes':['PHX','ARI'],'Devils':['NJD'],'Ducks':['ANA'],'Eagles':['SLE'],'Falcons':['DFL'],'Flames':['AFM','CGY'],'Flyers':['PHI'],
 'Golden Knights':['VGK'],'Golden Seals':['CGS'],'Hurricanes':['CAR'],'Islanders':['NYI'],'Jets':['WIN','WPG'],'Kings':['LAK'],
 'Kraken':['SEA'],'Lightning':['TBL'],'Maple Leafs':['TOR'],'Maroons':['MMR'],'Nordiques':['QUE'],'North Stars':['MNS'],'Oilers':['EDM'],
 'Panthers':['FLA'],'Penguins':['PIT'],'Pirates':['PIR'],'Predators':['NSH'],'Quakers':['QUA'],'Rangers':['NYR'],'Red Wings':['DET'],
 'Rockies':['CLR'],'Sabres':['BUF'],'Scouts':['KCS'],'Seals':['OAK'],'Senators':['SEN','OTT'],'Sharks':['SJS'],'St. Patricks':['TSP'],
 'Stars':['DAL'],'Thrashers':['ATL'],'Tigers':['HAM'],'Utah Mammoth':['UTA'],'Wanderers':['MWN'],'Whalers':['HFD'],'Wild':['MIN'],
}
def nhl_team(nick, ids=None):
    """{norm name: [(full name, season start year)]} for everyone who played for that nickname. Seasons 1917-; current season refetched daily."""
    out = {}
    for code in NHL[nick]:
        seasons = json.loads(get(f'https://api-web.nhle.com/v1/roster-season/{code}') or '[]')
        if code == 'TOR': seasons = [s for s in seasons if s >= 19271928]  # Maple Leafs from 1927
        urls = [f'https://api-web.nhle.com/v1/roster/{code}/{s}' for s in seasons]
        cur = max(seasons) if seasons else 0
        for u, t in pget(urls).items():
            if not t: continue
            y = int(u[-8:-4]); j = json.loads(t)
            for grp in ('forwards', 'defensemen', 'goalies'):
                for p in j.get(grp, []):
                    nm = p['firstName']['default'] + ' ' + p['lastName']['default']
                    out.setdefault(norm(nm), []).append((nm, y))
                    if ids is not None: ids.setdefault(norm(nm), set()).add(p['id'])
    return out

# ---------- MLB: statsapi.mlb.com full-season rosters ----------
def mlb_teams(year):
    j = json.loads(get(f'https://statsapi.mlb.com/api/v1/teams?sportId=1&season={year}') or '{}')
    return [(t['id'], t.get('teamName') or t['name']) for t in j.get('teams', [])]
def mlb_nick_index(y0=1876, y1=2026):
    """{nickname: [(team id, year)]} from statsapi team names by season."""
    idx = {}
    for y in range(y0, y1 + 1):
        for tid, nick in mlb_teams(y): idx.setdefault(nick, []).append((tid, y))
    return idx
def mlb_team(pairs):
    urls = [f'https://statsapi.mlb.com/api/v1/teams/{t}/roster?season={y}&rosterType=fullSeason' for t, y in pairs]
    out = {}
    for u, t in pget(urls).items():
        if not t: continue
        y = int(re.search(r'season=(\d+)', u).group(1))
        for r in json.loads(t).get('roster', []):
            nm = r['person'].get('fullName')
            if not nm: continue
            out.setdefault(norm(nm), []).append((nm, y))
    return out

_nhl_ids = None
def nhl_ids():
    """{norm name: {player ids}} from every NHL season roster."""
    global _nhl_ids
    if _nhl_ids is None:
        _nhl_ids = {}
        for nick in NHL: nhl_team(nick, _nhl_ids)
    return _nhl_ids
def nhl_player_teams(pid):
    """Set of NHL team names a player appeared for (regular season or playoffs), from his NHL.com page."""
    t = get(f'https://api-web.nhle.com/v1/player/{pid}/landing')
    if not t: return None
    j = json.loads(t)
    return {s['teamName']['default'] for s in j.get('seasonTotals', []) if s.get('leagueAbbrev') == 'NHL'}, j

def mlb_person_teams(pid):
    """{(team name, year)} a player appeared for, from MLB.com year-by-year stats (hitting + pitching + fielding)."""
    t = get(f'https://statsapi.mlb.com/api/v1/people/{pid}?hydrate=stats(group=[hitting,pitching,fielding],type=yearByYear)')
    if not t: return None
    out = set()
    for pp in json.loads(t).get('people', []):
        for st in pp.get('stats', []):
            for sp in st.get('splits', []):
                if sp.get('sport', {}).get('id', 1) == 1 and 'team' in sp: out.add((sp['team'].get('id'), int(sp['season'])))
    return out

# ---------- NBA: basketball-reference franchise pages ----------
BBR = 'https://www.basketball-reference.com'
def bbr(path): return get(BBR + path, gap=3.5)
def nba_franchises():
    s = bbr('/teams/')
    return sorted(set(re.findall(r'/teams/([A-Z]{3})/"', s)))
def nba_franchise(code):
    """(seasons {year: (league, team name)}, players [(name, bbref id, first year, last year)]) for one franchise."""
    s = bbr(f'/teams/{code}/') or ''
    seasons = {}
    for row in re.findall(r'<tr ><th scope="row" class="left " data-stat="season" >(.*?)</tr>', s):
        y = re.search(r'(\d{4})-\d\d', row); lg = re.search(r'data-stat="lg_id" ><a[^>]*>(\w+)<', row); tn = re.search(r'data-stat="team_name" ><a[^>]*>([^<]+)<', row)
        if y and lg and tn: seasons[int(y.group(1)) + 1] = (lg.group(1), tn.group(1))
    p = bbr(f'/teams/{code}/players.html') or ''
    players = [(html_un(n), pid, int(a), int(b)) for pid, n, a, b in re.findall(
        r'data-append-csv="([^"]+)" data-stat="player"[^>]*><a[^>]*>([^<]+)</a></td><td class="right " data-stat="year_min" >(\d+)</td><td class="right " data-stat="year_max" >(\d+)<', p)]
    return seasons, players
def html_un(s):
    import html; return html.unescape(s)

"""Christmas openers for the 2026-12-25 daily (Connor 2026-12-24: "all the first questions are christmas themed").
Adds the answers index.html's XMAS table asks for: new 'holiday' categories (no TIER, so they are never asked in any other place or on any
other day), missing Christmas movies, and missing answers in the existing categories used as openers. Idempotent. Update the SP sizes after.
Usage: python3 build.py <repo>
Sources: football.txt = everyone on the roster of a team in one of the 35 NFL Christmas Day games (nflverse schedules and rosters, 1971-2025) plus the six
teams playing on 2026-12-25 (nfl_christmas.py). basketball.txt = everyone with minutes in a Christmas box score since 2001 (hoopR); Lakers-Heat 2005
and 2006 have no box score there, so both teams' December players count; plus the ten teams playing on 2026-12-25 (nba_christmas.py).
Movies: Wikipedia's list of Christmas films, Wikidata's Christmas film genre, directors and casts from Wikidata. Music: Billboard Hot 100."""
import csv, json, os, re, sys, unicodedata
repo = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
def nz(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')).strip()
class Data:
    def __init__(s, sp): s.f = f'{repo}/data/{sp}.json'; s.sp = sp; s.d = json.load(open(s.f)); s.P = s.d['players']; s.C = s.d['cats']; s.lab = {l: i for i, (t, l) in enumerate(s.C)}; s.n = 0
    def cat(s, label):
        if label not in s.lab: s.lab[label] = len(s.C); s.C.append(['holiday', label])
        return s.lab[label]
    def add(s, p, label, must=True):
        if label not in s.lab:
            assert not must, label
            return
        if s.lab[label] not in p[4]: p[4].append(s.lab[label]); p[4].sort(); s.n += 1
    def one(s, name, year=None):
        c = [p for p in s.P if p[0] == name and (not year or str(p[1])[:4] == year)]
        assert len(c) == 1, (s.sp, name, year, len(c)); return c[0]
    def save(s): open(s.f, 'w').write(json.dumps(s.d, separators=(',', ':'), ensure_ascii=False)); print(s.sp, s.n, 'facts added')

for sp, label in (('football', 'was on an NFL team that played on Christmas Day'), ('basketball', 'has played in an NBA game on Christmas Day since 2001')):
    x = Data(sp); x.cat(label)
    for l in open(f'{HERE}/{sp}.txt'):
        i, name, yrs = l.rstrip('\n').split('|'); p = x.P[int(i)]
        assert p[0] == name and str(p[1])[:4] == yrs[:4], l
        x.add(p, label)
    x.save()

g = Data('geo'); g.cat('has land inside the Arctic Circle')
for n in ['United States', 'Canada', 'Russia', 'Norway', 'Sweden', 'Finland', 'Denmark', 'Iceland']: g.add(g.one(n), 'has land inside the Arctic Circle')
g.save()

h = Data('heroes')
for n in ['Abin Sur', 'Adam Strange', 'Adam Warlock', 'Air-Walker', 'Alan Scott', 'Angel Salvadore', 'Amazo', 'Annihilus', 'Aurora', 'Batman (Terry McGinnis)', 'Beast Boy', 'Black Bolt',
          'Blue Beetle (Jaime Reyes)', 'Booster Gold', 'Bumblebee', 'Cannonball', 'Captain Atom', 'Captain Britain', 'Captain Marvel (Frederick Christopher Freeman)', 'Captain Planet',
          'Cyborg', 'Darkhawk', 'Darkstar', 'Doctor Doom', 'Doctor Fate', 'Dormammu', 'Drax the Destroyer', 'Exodus', 'Fin Fang Foom', 'Firebird', 'Goblin Queen', 'Gravity', 'Green Goblin',
          'Hyperion', 'Iron Monger', 'Ironheart', 'Isis', 'Jack of Hearts', 'Justice', 'Kilowog', 'Krypto', 'Legion', 'Mach-IV', 'Man-Bat', 'Marvel Girl', 'Match', 'Miss Martian',
          'Mister Mxyzptlk', 'Moonstone', 'Namor', 'Namora', 'Namorita', 'Northstar', 'Nova (Frankie Raye)', 'Onslaught', 'Orion', 'Osiris', 'Polaris', 'Raven', 'Ray', 'Red Tornado',
          'Scarlet Witch', 'Shriek', 'Sinestro', 'Siryn', 'Snowbird', 'Songbird', 'Space Ghost', 'Spawn', 'Spectre', 'Star-Lord', 'Star Sapphire', 'Stardust', 'Stargirl', 'Steel', 'Sunspot',
          'Thor Girl', 'Thunderstrike', 'Ultragirl', 'Vindicator', 'Vulture', 'Warlock', 'Wildfire', 'Wonder Girl', 'Wonder Man', 'X-Man', 'Yellowjacket', 'Yellowjacket (Rita DeMara)']:
    h.add(h.one(n), 'can fly')
h.save()

a = Data('animals')
for n in ['Harbor seal', 'Humpback whale', 'Raven', 'Red fox', 'Brown bear', 'Moose', 'Peregrine falcon', 'Goose', 'Weasel', 'Golden eagle', 'Seagull', 'Hare', 'Mosquito', 'Bumblebee']:
    p = a.one(n); a.add(p, 'lives in the Arctic')
    if a.lab['is a mammal'] in p[4]: a.add(p, 'is a mammal that lives in the Arctic')
a.save()

m = Data('music'); X = 'has a Christmas or holiday song on the Hot 100'
for n in ['Idina Menzel', 'Ray Charles', 'Kenny G', 'Carrie Underwood', 'SHeDAISY', 'Johnny Cash', 'The Harry Simeone Chorale', 'Thurl Ravenscroft', 'Santo & Johnny', 'Chloe', 'Dan Fogelberg',
          'John Lennon', 'The Beach Boys', 'Busta Rhymes', 'Bobby Rydell', 'Chubby Checker', 'Clyde McPhatter', 'Merle Haggard', 'Adam Sandler']:
    c = [p for p in m.P if p[0] == n]
    if len(c) != 1: print('music: not added', n, len(c)); continue
    m.add(c[0], X)
m.save()

v = Data('movies'); L = 'is a Christmas movie or takes place at Christmas'; v.cat(L)
GEN = dict(c='comedy', d='drama', r='romance', h='horror movie', a='action movie', f='fantasy movie', fam='family movie', an='animated', m='musical', t='thriller', w='war movie', cr='crime movie', bio='biopic', s='sci-fi movie')
FLAG = dict(seq='is a sequel', rem='is a remake', nb='is based on a novel or book')
for r in csv.DictReader(open(f'{HERE}/christmas_movies.csv')):
    ti, y = r['title'], r['year']
    old = [p for p in v.P if nz(p[0]) == nz(ti) and str(p[1]) == y]
    if old: p = old[0]
    else:
        dirs = r['directors'].split('; '); p = [ti, y, 'Dir. ' + dirs[0], 1, []]; v.P.append(p)
        if r['aliases']: p.append(r['aliases'])
        for q in dirs: v.add(p, 'was directed by ' + q, False)
        for q in r['cast'].split('; '): v.add(p, 'stars ' + q, False)
        for q in r['genres'].split(): v.add(p, 'is animated' if q == 'an' else ('is an ' if GEN[q][0] in 'aeiou' else 'is a ') + GEN[q])
        for q in r['flags'].split(): v.add(p, FLAG[q])
        v.add(p, 'came out in the %ds' % (int(y) // 10 * 10)); v.add(p, 'came out in ' + y, False)
        tt = re.sub(r'^(The|A|An) ', '', ti); v.add(p, 'has a title starting with %s (ignoring The, A or An)' % tt[0].upper(), False)
        if ti.startswith('The '): v.add(p, 'has a title starting with "The"', False)
        if len(ti.split()) == 1: v.add(p, 'has a one-word title', False)
        for l in v.lab:
            q = re.match(r'has "(\w+)" in the title', l)
            if q and q.group(1).lower() in nz(ti).split(): v.add(p, l)
    v.add(p, L)
g = v.one('How the Grinch Stole Christmas', '2000')
for l in ('won at least one Oscar', 'was nominated for at least one Oscar', 'was made or released by Universal'): v.add(g, l)
for l in open(f'{HERE}/christmas_movies_in_data.txt'):
    ti, y = l.rstrip('\n').rsplit('|', 1); v.add(v.one(ti, y), L)
v.save()

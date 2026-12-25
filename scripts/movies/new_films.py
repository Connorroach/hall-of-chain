"""Well-known films movies.json lacked, from Wikidata: US, UK, Canadian, Australian and Irish films with 22+ Wikipedia language editions, plus hand-listed ones.
Writes new_films.json (title, year, director, well known?, facts); apply.py adds them. Only facts whose question already exists are used.
Usage: python3 new_films.py <repo> <folder with cand.json, keep.json and the k_*.csv files>"""
import csv, glob, json, os, re, sys, unicodedata
from collections import defaultdict
repo, src = sys.argv[1:3]
D = json.load(open(f'{repo}/data/movies.json')); lab = {c[1] for c in D['cats']}
C = json.load(open(f'{src}/cand.json')); keep = json.load(open(f'{src}/keep.json'))
def nz(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')).strip()
V = defaultdict(lambda: defaultdict(set))
for f in glob.glob(f'{src}/k_*.csv'):
    for r in csv.DictReader(open(f)): V[os.path.basename(f).split('_')[1]][r['f'].rsplit('/', 1)[1]].add(r['l'])
GEN = {'is a comedy': 'comed|parody|satir|screwball|slapstick|spoof', 'is a drama': r'\bdrama\b|melodrama|docudrama', 'is an action movie': r'^action|\baction film|buddy cop|superhero|martial arts|kung fu',
 'is a thriller': 'thriller|suspense', 'is a romance': 'roman(ce|tic)', 'is a horror movie': 'horror|slasher|zombie|vampire|werewol|splatter|giallo', 'is a sci-fi movie': 'science fiction|dystopian|post-apoc|cyberpunk|alien invasion|time-travel',
 'is a fantasy movie': '^fantasy|sword and sorcery|dark fantasy|fairy tale', 'is a crime movie': 'crime|gangster|heist|mafia|buddy cop', 'is an adventure movie': 'adventure|swashbuckler|pirate|treasure', 'is a musical': '^musical|rock opera|jukebox',
 'is a biopic': 'biographical', 'is a war movie': r'\bwar (film|drama)|anti-war', 'is a historical movie': 'historical|sword-and-sandal|period drama|costume', 'is a family movie': "family film|children's film", 'is a superhero movie': 'superhero',
 'is a western': 'western', 'is a film noir': '^film noir', 'is a supernatural movie': 'supernatural|ghost film|satanic', 'is a mystery': 'mystery|detective|whodunit', 'is a sports movie': 'sport film|boxing|football film|baseball|basketball|racing film',
 'is a spy movie': r'\bspy', 'is a slasher movie': 'slasher', 'is a martial arts movie': 'martial arts|kung fu|ninja|wuxia', 'is a teen movie': 'teen', 'is a satire': 'satir', 'is a political movie': '^political', 'is a disaster movie': 'disaster',
 'is a courtroom or legal movie': 'trial film|courtroom|legal', 'is a documentary': 'documentary film|music documentary', 'is a dance movie': 'dance film|ballet film'}
assert set(GEN) <= lab, set(GEN) - lab
CO = {'Warner Bros.': 'warner bros|warner brothers', '20th Century Fox': '20th century', 'Columbia Pictures': '^columbia', 'Universal': '^universal', 'Paramount': '^paramount', 'Metro-Goldwyn-Mayer': 'metro-goldwyn', 'Blumhouse': 'blumhouse', 'Walt Disney Animation Studios': 'walt disney animation studios', 'A24': '^a24', 'Netflix': '^netflix', 'DreamWorks Animation': 'dreamworks animation', 'Marvel Studios': '^marvel studios', 'Lionsgate': 'lionsgate|lions gate', 'Pixar': '^pixar', 'New Line Cinema': '^new line', 'Lucasfilm': '^lucasfilm', 'Amblin': '^amblin'}
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from spec import Q
HAND = {nz(re.sub(r"'\d\d$", '', x)) for q in Q for x in q[3].split('|')}   # films that came to mind while writing the lists: well known in the US
have = {nz(n) + ' ' + str(int(p[1][:4]) + d) for p in D['players'] for n in [p[0]] + (p[5].split(' / ') if len(p) > 5 and p[5] else []) for d in (-1, 0, 1)}
FR = {}   # franchises already in the data, by the names they go by
for l in lab:
    m = re.match(r'is part of (?:the )?(.*) franchise$', l)
    if m:
        for x in re.split(r' or | / ', m.group(1)): FR[x] = l
FR.update({'James Bond': 'is a James Bond movie', 'Chucky': FR["Child's Play"]}); del FR['Dune'], FR['Frozen'], FR['Cars']
out = []; skip = 0; fr = []
BAD = re.compile('television series|short film|animated short|miniseries|episode|concert|video game|musical work|film series|trilogy|duology|unfinished|lost film|unproduced|pornographic|book|novel|franchise|fictional|season|stage|play$')
for q in keep:
    sl, _, t, y = C[q]
    kinds = V['P31'][q]
    if not any('film' in k.lower() for k in kinds) or any(BAD.search(k.lower()) for k in kinds) or 'academy awards' in t.lower() or nz(t) + ' ' + str(y) in have or not nz(t) or y > 2026: skip += 1; continue
    dirs = sorted(V['P57'][q]); g = ' | '.join(sorted(V['P136'][q])).lower(); gs = [x.lower() for x in V['P136'][q]]
    if any('porn' in x for x in gs): skip += 1; continue
    f = ['was directed by ' + d for d in dirs] + ['stars ' + a for a in sorted(V['P161'][q])]
    f += [l for l, rx in GEN.items() if any(re.search(rx, x) for x in gs)]
    if any('animated' in k.lower() for k in kinds | V['P136'][q]) and not any('live-action' in k for k in kinds | V['P136'][q]): f.append('is animated')
    f += ['was made or released by ' + l for l, rx in CO.items() if any(re.search(rx, x.lower()) for x in V['P272'][q])]
    won = [a for a in V['P166'][q] if a.startswith('Academy Award for')]
    if won: f.append('won at least one Oscar')
    if won or any(a.startswith('Academy Award') for a in V['P1411'][q]): f.append('was nominated for at least one Oscar')
    if 'Academy Award for Best Picture' in won: f.append('won Best Picture at the Oscars')
    for x, l in FR.items():
        if any(re.search(r'\b' + re.escape(x) + r'\b', z) for z in V['P179'][q]) or re.match(re.escape(x) + r'( \d| I|:| Part|\'s?$|$)', t) and V['P155'][q]: f.append(l); fr.append(f'{t} {y} -> {l}')
    if V['P155'][q] and V['P179'][q]: f.append('is a sequel')
    b = {x.lower() for x in V['P144'][q]}
    if any(re.search(r'\bplay\b|dramatic work|dramatico-musical|musical', x) for x in b): f.append('is based on a play or stage musical')
    elif any(re.search('literary work|written work|novel|short story|book series|children', x) and 'graphic' not in x for x in b) and not any(re.search('comic|manga', x) for x in b): f.append('is based on a novel or book')
    if any(re.search('comic|manga|graphic', x) for x in b): f.append('is based on a comic book')
    if 'is animated' in f and any('Walt Disney' in x for x in V['P272'][q]) and not any('Disneytoon' in x or 'Television' in x for x in V['P272'][q]) and y < 2000: f.append('was made or released by Walt Disney Animation Studios')
    if t in ('Tarzan & Jane', "Doug's 1st Movie"): f.remove('was made or released by Walt Disney Animation Studios')
    if t == 'Snow White and the Seven Dwarfs': dirs = ['David Hand']
    out.append([t, str(y), ' & '.join(dirs) if len(dirs) < 3 else '', 1 if sl >= 28 or sl >= 14 and nz(t) in HAND else 0, sorted(set(f) & lab), q, sl])
out.sort(key=lambda r: -r[6])
json.dump(out, open(os.path.dirname(os.path.abspath(__file__)) + '/new_films.json', 'w'), ensure_ascii=False, indent=0, separators=(',', ':'))
print(len(out), 'films,', sum(r[3] for r in out), 'well known, skipped', skip); print(' | '.join(f'{r[0]} {r[1]}' for r in out[:350]))
print('\n'.join(fr))
print([r[0] for r in out if 'was made or released by Walt Disney Animation Studios' in r[4]])

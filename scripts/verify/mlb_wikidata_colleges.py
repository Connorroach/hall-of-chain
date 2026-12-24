"""Adds colleges a baseball player attended (even without playing there, e.g. Derek Jeter / Michigan, feedback #41) from Wikidata
"educated at" (P69) for people with a Baseball-Reference ID (P1825, an identifier only: nothing is fetched from Sports Reference).
Only adds to existing "went to X" questions, only when the name is unique both in Wikidata's list and in ours. High schools skipped.
Usage: python3 mlb_wikidata_colleges.py <repo> [--dry]   (queries query.wikidata.org once)"""
import csv, collections, io, json, os, re, sys, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..')]
from common import college; from src import norm
repo = sys.argv[1]; dry = '--dry' in sys.argv
Q = """SELECT ?p ?n ?s ?sn WHERE { ?p wdt:P1825 ?b; wdt:P69 ?s. ?p rdfs:label ?n FILTER(lang(?n)='en') ?s rdfs:label ?sn FILTER(lang(?sn)='en') }"""
MAP = {'University of California, Los Angeles': 'UCLA', "Saint Mary's College of California": "Saint Mary's (CA)", 'California State University, Fullerton': 'Cal State Fullerton',
       'California State University, Long Beach': 'Long Beach State', 'University of North Carolina at Chapel Hill': 'North Carolina', 'California State University, Fresno': 'Fresno State',
       'University of Illinois Urbana-Champaign': 'Illinois', 'University of Nebraska–Lincoln': 'Nebraska', 'Pennsylvania State University': 'Penn State',
       'University of Wisconsin–Madison': 'Wisconsin', 'University of Nevada, Reno': 'Nevada', 'University of California, Santa Barbara': 'UC Santa Barbara',
       'Southern Illinois University Carbondale': 'Southern Illinois', 'University of Massachusetts Amherst': 'UMass', 'Miami Dade College': 'Miami-Dade College',
       'Indiana University Bloomington': 'Indiana', 'California Polytechnic State University': 'Cal Poly', 'University of California, Riverside': 'UC Riverside',
       'California State University, Northridge': 'Cal State Northridge', 'University of Louisiana at Lafayette': 'Louisiana', 'College of William & Mary': 'William & Mary',
       'California State Polytechnic University, Pomona': 'Cal Poly Pomona', 'University of Hawaiʻi at Mānoa': 'Hawaii', 'Miami University': 'Miami (OH)',
       'University of Miami': 'Miami'}
SKIP = re.compile(r'High School|Academy|Prep|Secondary|Gymnasium|Liceo|Colegio|System$|Heritage Schools|^Clark College$', re.I)
u = 'https://query.wikidata.org/sparql?' + urllib.parse.urlencode({'query': Q})
rows = list(csv.DictReader(io.StringIO(urllib.request.urlopen(urllib.request.Request(u, headers={'Accept': 'text/csv', 'User-Agent': 'HallOfChainData/1.0'}), timeout=300).read().decode())))
d = json.load(open(f'{repo}/data/baseball.json')); C = d['cats']; P = d['players']; lab = {l: i for i, (t, l) in enumerate(C)}
by = collections.defaultdict(list)
for i, p in enumerate(P):
    if not str(p[1]).startswith('College'): by[norm(p[0])].append(i)
qid = collections.defaultdict(set)
for r in rows: qid[norm(r['n'])].add(r['p'])
n = 0
for r in rows:
    if SKIP.search(r['sn']): continue
    nm = norm(r['n'])
    if len(qid[nm]) != 1 or len(by.get(nm, [])) != 1: continue
    l = f"went to {MAP.get(r['sn']) or college(r['sn'])}"
    if l not in lab: continue
    p = P[by[nm][0]]
    if lab[l] not in p[4]: p[4].append(lab[l]); n += 1; print(p[0], '|', p[1], '|', l, '|', r['sn'])
print(n, 'colleges added')
if not dry: open(f'{repo}/data/baseball.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

"""Athletes from sports the site has no data file for (tennis, boxing, NASCAR, WNBA...), from Wikidata (CC0). Input for add_more.py.

usage: python3 wikidata_others.py OUT_FILE    writes [name, sport, country, birth year, languages, [WNBA teams]] rows
"""
import hashlib, json, os, sys, tempfile, time, urllib.parse, urllib.request
import concurrent.futures as cf
# (sport, occupation, languages needed, languages needed for an American); the first sport that lists a person wins a tie
OCC = [('Tennis', 'Q10833314', 12, 4), ('Boxing', 'Q11338576', 10, 5), ('MMA', 'Q11607585', 5, 3), ('Wrestling', 'Q13474373', 8, 5), ('Racing', 'Q10349745', 8, 3),
       ('Racing', 'Q10841764', 8, 5), ('Racing', 'Q378622', 8, 3), ('Track', 'Q11513337', 15, 7), ('Track', 'Q4009406', 12, 5), ('Swimming', 'Q10843402', 14, 6),
       ('Gymnastics', 'Q13381572', 12, 5), ('Skiing', 'Q4144610', 14, 5), ('Figure Skating', 'Q13219587', 14, 5), ('Cycling', 'Q2309784', 18, 8),
       ('Volleyball', 'Q15117302', 14, 5), ('Skateboarding', 'Q17502714', 4, 2), ('Snowboarding', 'Q15709642', 8, 4), ('Speed Skating', 'Q10866633', 14, 5),
       ('Cricket', 'Q12299841', 14, 5), ('Rugby', 'Q14089670', 14, 5), ('Softball', 'Q13388586', 5, 2)]
WOMEN = [('Golf', 'Q11303721', 5, 3), ('Soccer', 'Q937857', 10, 5)]   # the golf and soccer files are mostly men
val = lambda b, k: b[k]['value'].rsplit('/', 1)[-1] if k in b else ''

def run(s):   # answers are kept in the temp folder, so a run that Wikidata cuts off can be started again
    keep = os.path.join(tempfile.gettempdir(), 'wd-' + hashlib.md5(s.encode()).hexdigest() + '.json')
    if os.path.exists(keep): return json.load(open(keep))
    req = urllib.request.Request('https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(s), headers={'User-Agent': 'trivia-data-build/1.0'})
    for go in range(3):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=65))['results']['bindings']; json.dump(r, open(keep, 'w')); return r
        except Exception:
            if go == 2: raise
            time.sleep(20)

BODY = '''wikibase:sitelinks ?n. FILTER(?n>=%d) ?p rdfs:label ?l. FILTER(LANG(?l)="en")
 OPTIONAL{?p wdt:P27 ?z} OPTIONAL{?p wdt:P1532 ?s} OPTIONAL{?p wdt:P569 ?b. BIND(YEAR(?b) AS ?y)}'''
def sport(o, women):
    return run('SELECT ?p ?l ?n ?z ?s ?y WHERE { ?p wdt:P106 wd:%s; %s %s }' % (o[1], 'wdt:P21 wd:Q6581072;' if women else '', BODY % o[3]))
def wnba():
    return run('''SELECT ?p ?l ?n ?z ?s ?y ?tl WHERE { ?tm wdt:P118 wd:Q2593221; rdfs:label ?tl. FILTER(LANG(?tl)="en") ?p wdt:P54 ?tm; wdt:P106 wd:Q3665646; ''' + BODY % 1 + '}')

def main(out):
    with cf.ThreadPoolExecutor(2) as ex:
        jobs = [(o, ex.submit(sport, o, w)) for l, w in ((OCC, 0), (WOMEN, 1)) for o in l]; w = ex.submit(wnba)
        got = [(o, j.result()) for o, j in jobs] + [(('WNBA', '', 1, 1), w.result())]
    ids = sorted({val(b, k) for _, r in got for b in r for k in 'zs' if k in b and val(b, k).startswith('Q')}); names = {}
    for i in range(0, len(ids), 300):
        for b in run('SELECT ?c ?l WHERE { VALUES ?c {%s} ?c rdfs:label ?l. FILTER(LANG(?l)="en") }' % ' '.join('wd:' + x for x in ids[i:i + 300])): names[val(b, 'c')] = b['l']['value']
    people = {}
    for (sp, q, least, us), rows in got:
        mine = {}
        for b in rows:
            p = mine.setdefault(val(b, 'p'), dict(n=b['l']['value'], sp=sp, c=[], s=[], y=val(b, 'y'), k=int(b['n']['value']), t=set()))
            for f, k in (('z', 'c'), ('s', 's')):
                if names.get(val(b, f)) and names[val(b, f)] not in p[k]: p[k].append(names[val(b, f)])
            if 'tl' in b: p['t'].add(b['tl']['value'])
        for q_, p in mine.items():
            place = p['s'] or p['c']
            if p['k'] >= (us if 'United States' in place + p['c'] or 'United States of America' in place + p['c'] else least): people.setdefault((q_, sp), p | {'c': place})
    rows = sorted(([p['n'], p['sp'], p['c'], int(p['y'] or 0), p['k'], sorted(p['t']), q] for (q, _), p in people.items()), key=lambda r: (-r[4], r[0], r[1]))
    json.dump(rows, open(out, 'w'), ensure_ascii=False); print(len(rows))

if __name__ == '__main__': main(sys.argv[1])

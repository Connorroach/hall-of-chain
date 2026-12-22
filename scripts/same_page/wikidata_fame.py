"""How many Wikipedia languages cover each athlete (a rough measure of fame), from Wikidata (CC0).

usage: python3 wikidata_fame.py OUT_DIR    writes OUT_DIR/<sport>.json as [name, count] lists, for build_athletes.py
"""
import json, os, sys, time, urllib.parse, urllib.request
OCC = dict(football=('Q19204627', 12), basketball=('Q3665646', 14), baseball=('Q10871364', 9), hockey=('Q11774891', 12), soccer=('Q937857', 45), golf=('Q11303721', 10))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for sport, (q, least) in OCC.items():
    sparql = f'SELECT ?p ?l ?n WHERE {{ ?p wdt:P106 wd:{q}; wikibase:sitelinks ?n. FILTER(?n>={least}) ?p rdfs:label ?l. FILTER(LANG(?l)="en") }}'
    req = urllib.request.Request('https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(sparql), headers={'User-Agent': 'trivia-data-build/1.0'})
    for go in range(3):
        try: rows = json.load(urllib.request.urlopen(req, timeout=70))['results']['bindings']; break
        except Exception:
            if go == 2: raise
            time.sleep(5)
    rows = sorted(([b['l']['value'], int(b['n']['value'])] for b in rows), key=lambda r: -r[1])
    json.dump(rows, open(os.path.join(out, sport + '.json'), 'w')); print(sport, len(rows))

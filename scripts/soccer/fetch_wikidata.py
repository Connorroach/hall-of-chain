"""Wikidata (CC0) facts for the soccer build.  usage: fetch_wikidata.py <outdir>
spells.json : [player id, team article, start, end] for every club in clubs.txt and national team in nations.txt
people.json : id -> article title, fame (number of Wikipedias), birth date/country, positions, other names"""
import json, os, re, sys, time, urllib.request, urllib.parse, urllib.error
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
def sparql(q):
    for k in range(8):
        try:
            r = urllib.request.Request('https://query.wikidata.org/sparql', data=urllib.parse.urlencode({'query': q}).encode(), headers={'User-Agent': 'trivia-data-builder/1.0', 'Accept': 'application/sparql-results+json'})
            with urllib.request.urlopen(r, timeout=90) as f: return [{a: b['value'] for a, b in x.items()} for x in json.load(f)['results']['bindings']]
        except urllib.error.HTTPError as e:
            w = int(e.headers.get('retry-after') or 10*(k+1)); print('wait', e.code, w, flush=True); time.sleep(w+1)
        except Exception as e: print('retry', repr(e)[:80], flush=True); time.sleep(8)
    raise SystemExit('failed: '+q[:200])
names = lambda ts: ' '.join('"%s"@en' % t.replace('"', '\\"') for t in ts)
sf = out+'/spells.json'
spells = json.load(open(sf)) if os.path.exists(sf) else []
seen = {x[1] for x in spells}
if not spells or '--more' in sys.argv:  # --more: only teams that have no players yet (after fixing an article name)
    arts = []
    for l in open(here+'/clubs.txt', encoding='utf-8'):
        if l[0] != '#' and l.strip(): a, _, _, more = l.rstrip('\n').split('|'); arts += [a]+[m for m in more.split(';') if m]
    for l in open(here+'/nations.txt', encoding='utf-8'):
        n = l.split('|')[0]; s = 'soccer' if n in ('United States', 'Canada', 'Australia', 'South Africa') else 'football'
        arts += [f"{n} national {s} team", f"{n} men's national {s} team", f"{n} women's national {s} team"]
    arts = [a for a in arts if a not in seen]
    for i in range(0, len(arts), 48):
        for r in sparql('''SELECT ?n (SUBSTR(STR(?p),32) AS ?i) ?s ?e WHERE { VALUES ?n { %s } ?ca schema:name ?n; schema:isPartOf <https://en.wikipedia.org/>; schema:about ?c.
          ?st ps:P54 ?c. ?p p:P54 ?st. OPTIONAL{?st pq:P580 ?s} OPTIONAL{?st pq:P582 ?e} }''' % names(arts[i:i+48])):
            spells.append([r['i'], r['n'], r.get('s','')[:10], r.get('e','')[:10]]); seen.add(r['n'])
        print(i, len(spells), flush=True); time.sleep(.5)
    print('NO PLAYERS:', [a for a in arts if a not in seen])
    json.dump(spells, open(sf, 'w'), ensure_ascii=False)
ids = sorted({s[0] for s in spells if re.match(r'Q\d+$', s[0])}); pf = out+'/people.json'
P = json.load(open(pf)) if os.path.exists(pf) else {}
todo = [i for i in ids if i not in P]; print(len(ids), 'people', len(todo), 'to get', flush=True)
for k in range(0, len(todo), 6000):
    ch = todo[k:k+6000]; v = ' '.join('wd:'+i for i in ch); got = {i: {'pos': set(), 'alt': set()} for i in ch}
    for r in sparql('''SELECT (SUBSTR(STR(?p),32) AS ?i) ?t ?n ?b ?ct ?g WHERE { VALUES ?p { %s } ?a schema:about ?p; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?t. ?p wikibase:sitelinks ?n.
      OPTIONAL{?p wdt:P569 ?b} OPTIONAL{?p wdt:P19/wdt:P17 ?bc. ?bc rdfs:label ?ct FILTER(lang(?ct)="en")} OPTIONAL{?p wdt:P21 ?g} }''' % v):
        g = got[r['i']]; g.update(t=r['t'], n=int(r['n']), g='F' if r.get('g','').endswith('Q6581072') else 'M'); g.setdefault('b', r.get('b','')[:10]); g.setdefault('bc', []); 
        if r.get('ct') and r['ct'] not in g['bc']: g['bc'].append(r['ct'])
    for r in sparql('''SELECT (SUBSTR(STR(?p),32) AS ?i) ?l WHERE { VALUES ?p { %s } ?p wdt:P413 ?x. ?x rdfs:label ?l FILTER(lang(?l)="en") }''' % v): got[r['i']]['pos'].add(r['l'])
    for r in sparql('''SELECT (SUBSTR(STR(?p),32) AS ?i) ?l WHERE { VALUES ?p { %s } ?p skos:altLabel ?l FILTER(lang(?l)="en") }''' % v): got[r['i']]['alt'].add(r['l'])
    for i, g in got.items(): P[i] = {**g, 'pos': sorted(g['pos']), 'alt': sorted(g['alt'])} if 't' in g else None
    json.dump(P, open(pf+'.tmp', 'w'), ensure_ascii=False); os.replace(pf+'.tmp', pf); print(k+len(ch), flush=True); time.sleep(.5)
if '--titles' in sys.argv:  # people in the Wikipedia lists (<dir>/../cat) who never played for our teams
    import glob
    have = {p['t'] for p in P.values() if p}; tried = set(json.load(open(out+'/tried.json'))) if os.path.exists(out+'/tried.json') else set()
    want = sorted({t for f in glob.glob(out+'/../cat/*.json') for t in json.load(open(f))['titles'] if ':' not in t and not t.startswith('List of')} - have - tried); print(len(want), 'titles')
    for k in range(0, len(want), 3000):
        ch = want[k:k+3000]; got = {}
        for r in sparql('''SELECT (SUBSTR(STR(?p),32) AS ?i) ?t ?n ?b ?ct ?g WHERE { VALUES ?t { %s } ?a schema:name ?t; schema:isPartOf <https://en.wikipedia.org/>; schema:about ?p. ?p wikibase:sitelinks ?n; wdt:P31 wd:Q5.
          OPTIONAL{?p wdt:P569 ?b} OPTIONAL{?p wdt:P19/wdt:P17 ?bc. ?bc rdfs:label ?ct FILTER(lang(?ct)="en")} OPTIONAL{?p wdt:P21 ?g} }''' % names(ch)):
            g = got.setdefault(r['i'], {'pos': set(), 'alt': set(), 'bc': []}); g.update(t=r['t'], n=int(r['n']), g='F' if r.get('g','').endswith('Q6581072') else 'M'); g.setdefault('b', r.get('b','')[:10])
            if r.get('ct') and r['ct'] not in g['bc']: g['bc'].append(r['ct'])
        v = ' '.join('wd:'+i for i in got)
        for r in sparql('''SELECT (SUBSTR(STR(?p),32) AS ?i) ?l WHERE { VALUES ?p { %s } ?p wdt:P413 ?x. ?x rdfs:label ?l FILTER(lang(?l)="en") }''' % v): got[r['i']]['pos'].add(r['l'])
        for r in sparql('''SELECT (SUBSTR(STR(?p),32) AS ?i) ?l WHERE { VALUES ?p { %s } ?p skos:altLabel ?l FILTER(lang(?l)="en") }''' % v): got[r['i']]['alt'].add(r['l'])
        for i, g in got.items(): P[i] = {**g, 'pos': sorted(g['pos']), 'alt': sorted(g['alt'])}
        tried |= set(ch); json.dump(P, open(pf+'.tmp', 'w'), ensure_ascii=False); os.replace(pf+'.tmp', pf); json.dump(sorted(tried), open(out+'/tried.json', 'w')); print(k+len(ch), len(got), flush=True)
print('DONE')

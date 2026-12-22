"""Wikipedia's club categories also hold youth players who never played for the first team (Declan Rice at Chelsea). For every
well-known player a category would add to a men's club, read the senior clubs in the article's infobox and keep only real ones.
usage: check_added.py <todo.json from build.py> <confirmed.json>   (one request per 50 articles, resumes)"""
import json, os, re, sys, time, urllib.request, urllib.parse, urllib.error
todo, out = json.load(open(sys.argv[1])), sys.argv[2]
box = json.load(open(out)) if os.path.exists(out) else {}
want = sorted({t for t, _, _ in todo} - set(box)); print(len(want), 'articles', flush=True)
for i in range(0, len(want), 50):
    d = urllib.parse.urlencode({'action':'query','prop':'revisions','rvprop':'content','rvslots':'main','rvsection':'0','format':'json','formatversion':'2','redirects':'1','titles':'|'.join(want[i:i+50])}).encode()
    while True:
        try:
            with urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php', data=d, headers={'User-Agent':'trivia-data-builder/1.0'}), timeout=60) as r: j = json.load(r); break
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(int(e.headers.get('retry-after') or 30)+1)
    red = {r['to']: r['from'] for r in j['query'].get('redirects', [])}
    for p in j['query']['pages']:
        w = p['revisions'][0]['slots']['main']['content'] if p.get('revisions') else ''
        box[red.get(p['title'], p['title'])] = [m.strip() for m in re.findall(r'\|\s*clubs?\d+\s*=([^\n]*)', w)]
    json.dump(box, open(out, 'w'), ensure_ascii=False); print(i+50, flush=True); time.sleep(1.5)
print('DONE')

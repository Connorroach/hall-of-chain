"""Fetch the members of the English Wikipedia categories the soccer build uses. One request at a time, waits as long as
Wikipedia's Retry-After says, keeps every page on disk so it can stop and resume.  usage: fetch_cats.py <outdir>"""
import json, os, re, sys, time, urllib.request, urllib.parse, urllib.error
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
here = os.path.dirname(os.path.abspath(__file__))
want = [l.strip() for l in open(here+'/categories.txt', encoding='utf-8') if l.strip() and l[0] != '#']
def get(q):
    url = 'https://en.wikipedia.org/w/api.php?' + urllib.parse.urlencode(q)
    while True:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'trivia-data-builder/1.0'}), timeout=60) as r: return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            w = int(e.headers.get('retry-after') or 30) + 1; print('wait', w, flush=True); time.sleep(w)
for c in want:
    f = f'{out}/{c.replace("/","_")}.json'
    if os.path.exists(f): continue
    titles, subs, q = [], [], {'action':'query','list':'categorymembers','cmtitle':'Category:'+c,'cmlimit':'500','cmprop':'title|type','format':'json','maxlag':'5'}
    while True:
        j = get(q)
        if 'query' not in j: print('??', c, str(j)[:200], flush=True); time.sleep(10); continue
        for m in j['query']['categorymembers']: (subs if m['type']=='subcat' else titles).append(m['title'])
        if 'continue' not in j: break
        q.update(j['continue']); time.sleep(1.5)
    if not titles and not subs: print("EMPTY", c, flush=True); continue
    json.dump({'cat': c, 'titles': titles, 'subs': subs}, open(f,'w'), ensure_ascii=False)
    print(len(titles), len(subs), c, flush=True); time.sleep(1.5)
print('DONE', flush=True)

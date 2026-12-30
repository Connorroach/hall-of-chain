"""Wikipedia: the top section of many articles at once. pages([titles]) -> {title: wikitext}, following redirects."""
import json,time,urllib.request,urllib.parse,urllib.error,concurrent.futures as cf
def batch(b):
    q=urllib.parse.urlencode({'action':'query','format':'json','formatversion':2,'redirects':1,'prop':'revisions','rvprop':'content','rvslots':'main','rvsection':0,'titles':'|'.join(b)})
    for k in range(8):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php',data=q.encode(),headers={'User-Agent':'trivia-data-builder/1.0'}),timeout=60))
            if 'query' in j:break
            time.sleep(3)
        except urllib.error.HTTPError as e:time.sleep(int(e.headers.get('Retry-After') or 5)+1)
        except OSError:time.sleep(3*(k+1))
    else:print('FAIL',b[:3],flush=True);return {}
    j=j['query'];m={x['from']:x['to'] for k in('normalized','redirects') for x in j.get(k,[])};pg={x['title']:x for x in j.get('pages',[])};o={}
    for p in b:
        t=p
        for _ in range(3):t=m.get(t,t)
        x=pg.get(t)
        if x and 'revisions' in x:o[p]=x['revisions'][0]['slots']['main']['content']
    return o
def pages(titles):
    t=sorted(set(titles));o={}
    with cf.ThreadPoolExecutor(3) as x:
        for r in x.map(batch,[t[i:i+50] for i in range(0,len(t),50)]):o.update(r)
    return o

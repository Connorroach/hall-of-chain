import json,os,urllib.request,urllib.parse,time,re
d=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../../data/soccer.json'))
P=[p for p in d['players'][:2600] if p[3]==1]
print(len(P))
res={}
for i in range(0,len(P),50):
    b=P[i:i+50];q=urllib.parse.urlencode({'action':'query','format':'json','formatversion':2,'redirects':1,'prop':'revisions','rvprop':'content','rvslots':'main','rvsection':0,'titles':'|'.join(p[0] for p in b)})
    for k in range(6):
        try:
            j=json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php',data=q.encode(),headers={'User-Agent':'trivia-data-builder/1.0'}),timeout=60));break
        except urllib.error.HTTPError as e:print(e.code,e.headers.get('Retry-After'),flush=True);time.sleep(int(e.headers.get('Retry-After') or 5)+1)
    j=j['query'];m={x['from']:x['to'] for k in('normalized','redirects') for x in j.get(k,[])}
    pg={x['title']:x for x in j['pages']}
    for p in b:
        t=p[0]
        for _ in range(3):t=m.get(t,t)
        x=pg.get(t)
        if x and 'revisions' in x:res[p[0]]=x['revisions'][0]['slots']['main']['content']
    json.dump(res,open('/tmp/journeyman/soc/wt.json','w'));print(i,len(res),flush=True);time.sleep(.5)
json.dump(res,open('/tmp/journeyman/soc/wt.json','w'));print(len(res),sum('nfobox football bio' in v for v in res.values()))
print(res['Lionel Messi'][:200]);print(re.findall(r'\|\s*(?:years|clubs|youth\w*|caps)\d+\s*=.*',res['Zlatan Ibrahimović']))

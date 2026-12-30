"""Shared pieces of the Journeyman builders."""
import json,re,collections,random,os,datetime,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s.replace('ø','o').replace('ł','l').replace('đ','d')).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z]','',re.sub(r'\b(jr|sr|ii|iii|iv|v)\b\.?','',s))
class Site:
    """the site's own data for a sport: used to double-check teams and for the second hint"""
    def __init__(s,repo,sport):
        d=json.load(open(f'{repo}/data/{sport}.json'));s.c=d['cats'];s.ix=collections.defaultdict(list)
        for r,p in enumerate(d['players']):
            if str(p[1]).startswith('College'):continue
            for n in {norm(x) for x in [p[0]]+(p[5].split(' / ') if len(p)>5 and p[5] else [])}:s.ix[n].append((r,p))
    def find(s,name,ok):
        c=[x for x in s.ix[norm(name)] if ok(x[1])];return c[0] if len(c)==1 else None
    def tags(s,p,t):return [s.c[i][1] for i in p[4] if s.c[i][0]==t]
def year0(p):
    m=re.search(r'\d{4}',str(p[1]));return int(m.group()) if m else 0
def merge(st):
    """[(key, first year, last year, loan)] in order -> joined when the same team follows itself"""
    o=[]
    for k,a,b,l in st:
        if o and o[-1][0]==k and o[-1][3]==l:o[-1][2]=b
        else:o.append([k,a,b,l])
    return o
YEAR=datetime.date.today().year
def text(st):
    """a stint that ended during the current season never shows a year that hasn't come yet"""
    return ','.join(f"{k}|{a}-{b if b=='now' else min(b,YEAR)}{'L' if l else ''}" for k,a,b,l in st)
HERE=os.path.dirname(os.path.abspath(__file__))
def finish(sport,everyone,answers,outdir,orderdir,sizes,cap=10,keep=None):
    """everyone: {id: (fame, name, position, path text, other name)}; answers: {id: hint}. legends/<sport>.json (legends.py) adds the older stars.
    The order of the daily rounds is frozen in orderdir: a rebuild keeps it and refreshes the paths. New answers as well known as a round's players go at its end."""
    f=f'{HERE}/legends/{sport}.json';leg=json.load(open(f)) if os.path.exists(f) else {}
    for i,(fame,n,pos,path,h) in leg.items():everyone[i]=(fame,n,pos,path,None);answers[i]=h
    ids=sorted(everyone,key=lambda i:(-everyone[i][0],str(i)));ix={str(i):n for n,i in enumerate(ids)}
    cnt=collections.Counter(everyone[i][3] for i in ids)
    good=[i for i in ids if i in answers and cnt[everyone[i][3]]==1 and 2<=everyone[i][3].count(',')+1<=cap]
    f=f'{orderdir}/{sport}.json';order=json.load(open(f)) if os.path.exists(f) else None
    if order is None:
        order=[];a=0
        for k,n in enumerate(sizes):
            x=[str(i) for i in good[a:a+n]];a+=n;random.Random(f'{sport}{k}').shuffle(x);order.append(x)
    else:
        used={i for x in order for i in x};low=[sorted(everyone[ids[ix[i]]][0] for i in x if i in ix)[max(0,len(x)//20)] for x in order];new=[[] for _ in order]
        for i in good:
            k=next((k for k,v in enumerate(low) if everyone[i][0]>=v),None)
            if str(i) not in used and k is not None:new[k].append(str(i))
        for k,x in enumerate(new):random.Random(f'{sport}{k}+').shuffle(x);order[k]+=x
        if any(new):print('added at the end of the rounds',[len(x) for x in new]);[print('   ',k+1,[everyone[ids[ix[i]]][1] for i in x]) for k,x in enumerate(new)]
    json.dump(order,open(f,'w'),separators=(',',':'))
    if keep:   # everyone past the best-known `keep` goes in <sport>-more.json (more.py) unless they are an answer
        a={i for x in order for i in x};ids=[i for n,i in enumerate(ids) if n<keep or str(i) in a];ix={str(i):n for n,i in enumerate(ids)}
    hint={str(k):v for k,v in answers.items()};miss=[i for x in order for i in x if i not in ix or i not in hint]
    f=f'{HERE}/../../data/journeyman/{sport}.json'   # a frozen player who fails a check this time keeps the hint he had
    if os.path.exists(f):
        o=json.load(open(f));h0={(o['p'][a][0],o['p'][a][2].split(',')[0].split('-')[0]):h for x in o['r'] for a,h in x if h}
        for i in miss:
            if i in ix:v=everyone[ids[ix[i]]];hint[i]=h0.get((v[1],v[3].split(',')[0].split('-')[0]),'')
    P=[[everyone[i][1],everyone[i][2],everyone[i][3]]+([everyone[i][4]] if everyone[i][4] else []) for i in ids]
    if miss:print('CHECK: in the frozen order but no longer pass',[(i,P[ix[i]][:3] if i in ix else None) for i in miss])
    json.dump({'p':P,'r':[[[ix[i],hint.get(i,'')] for i in x if i in ix] for x in order]},open(f'{outdir}/{sport}.json','w'),ensure_ascii=False,separators=(',',':'))
    print(sport,len(P),'players,',len(good),'usable,',[len(x) for x in order],os.path.getsize(f'{outdir}/{sport}.json'))

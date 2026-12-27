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
def finish(sport,everyone,answers,outdir,orderdir,sizes,cap=10):
    """everyone: {id: (fame, name, position, path text, other name)}; answers: {id: hint}.
    The order of the daily rounds is frozen in orderdir: a rebuild keeps it, refreshes the paths and adds new answers at the end."""
    ids=sorted(everyone,key=lambda i:(-everyone[i][0],str(i)));ix={str(i):n for n,i in enumerate(ids)}
    cnt=collections.Counter(everyone[i][3] for i in ids)
    good=[i for i in ids if i in answers and cnt[everyone[i][3]]==1 and 2<=everyone[i][3].count(',')+1<=cap]
    f=f'{orderdir}/{sport}.json';order=json.load(open(f)) if os.path.exists(f) else None
    if order is None:
        order=[];a=0
        for k,n in enumerate(sizes):
            x=[str(i) for i in good[a:a+n]];a+=n;random.Random(f'{sport}{k}').shuffle(x);order.append(x)
        json.dump(order,open(f,'w'),separators=(',',':'))
    hint={str(k):v for k,v in answers.items()};old={}
    P=[[everyone[i][1],everyone[i][2],everyone[i][3]]+([everyone[i][4]] if everyone[i][4] else []) for i in ids]
    miss=[i for x in order for i in x if i not in ix or i not in hint]
    if miss:print('CHECK: in the frozen order but no longer pass',[(i,P[ix[i]][:3] if i in ix else None) for i in miss])
    json.dump({'p':P,'r':[[[ix[i],hint.get(i,'')] for i in x if i in ix] for x in order]},open(f'{outdir}/{sport}.json','w'),ensure_ascii=False,separators=(',',':'))
    print(sport,len(P),'players,',len(good),'usable,',[len(x) for x in order],os.path.getsize(f'{outdir}/{sport}.json'))
    for x in order:print('  ',[P[ix[i]][0]+' '+P[ix[i]][2] for i in x[:7] if i in ix])

import sys, re, collections
sys.path.insert(0,'/root/aud/fix'); from lib import *
d=load('football'); C=d['cats']; P=d['players']
T={c[1]:i for i,c in enumerate(C)}
colof=lambda p:{i for i in p[4] if C[i][0]=='col'}
g=collections.defaultdict(list)
for i,p in enumerate(P):
    if str(p[1]).startswith('College'): continue
    g[nosuf(p[0])].append(i)
pairs=[]
for k,ix in g.items():
    for a in ix:
        for b in ix:
            if a>=b: continue
            p,q=P[a],P[b]
            if p[0]==q[0] or p[2]!=q[2]: continue
            ya,yb=yrs(p),yrs(q)
            if not(ya[0]<=yb[1]+1 and yb[0]<=ya[1]+1): continue
            ca,cb=colof(p),colof(q)
            if ca and cb and not (ca&cb): continue
            sh=len(set(p[4])&set(q[4]))
            if sh<8 and not (ca and ca==cb): continue
            pairs.append((a,b))
print(len(pairs))
teamcat={}
for i,c in enumerate(C):
    m=re.match(r'played for the (.+)$',c[1])
    if c[0]=='team' and m: teamcat[m.group(1)]=i
combo=[]
for i,c in enumerate(C):
    m=re.match(r'played for both the (.+) and the (.+)$',c[1])
    if m and m.group(1) in teamcat and m.group(2) in teamcat: combo.append((i,teamcat[m.group(1)],teamcat[m.group(2)]))
j3=T['played for 3 or more teams']; j8=T.get('played for 8 or more teams'); one=T['spent 8+ seasons and his whole career with one team']
drop=set(); used=set()
for a,b in pairs:
    if a in used or b in used: continue
    p,q=P[a],P[b]
    # keep the one with the suffix if any, else the one with more facts
    suf=lambda n: bool(re.search(r'\b(Jr\.?|Sr\.?|II|III|IV)$',n))
    keep,other=(p,q) if (suf(p[0]),len(p[4]))>=(suf(q[0]),len(q[4])) else (q,p)
    ya,yb=yrs(keep),yrs(other); y0,y1=min(ya[0],yb[0]),max(ya[1],yb[1])
    keep[1]=str(y0) if y0==y1 else f'{y0}–{y1}'
    keep[3]=max(keep[3],other[3])
    keep[4]=sorted(set(keep[4])|set(other[4]))
    al=[x for x in ([keep[5]] if len(keep)>5 and keep[5] else [])+([other[5]] if len(other)>5 and other[5] else [])+[other[0]] if nz(x)!=nz(keep[0])]
    al=list(dict.fromkeys(al))
    while len(keep)<6: keep.append('')
    keep[5]=' / '.join(al)
    teams=[t for t in keep[4] if C[t][0]=='team']
    for ci,t1,t2 in combo:
        if t1 in keep[4] and t2 in keep[4]: add(keep,ci)
    if len(teams)>=3: add(keep,j3)
    if len(teams)>=8: add(keep,j8)
    if len(teams)>1: rem(keep,one)
    # drafted info: only one drafting team
    used|={a,b}; drop.add(id(other))
    print('merged', keep[0], keep[1], '<-', other[0])
d['players']=[p for p in P if id(p) not in drop]
save('football',d)

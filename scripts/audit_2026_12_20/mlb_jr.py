import sys, csv, re; sys.path.insert(0,'/root/aud/fix'); from lib import *
d=load('baseball'); P=d['players']; C=d['cats']
by={i:int(m.group(1)) for i,c in enumerate(C) if (m:=re.match(r'was born in (\d{4})$',c[1]))}
extra=[('Ronald Acuña Jr.',1997),('Fernando Tatis Jr.',1999),('Vladimir Guerrero Jr.',1999),('Bobby Witt Jr.',2000),('Lourdes Gurriel Jr.',1993),('Jackie Bradley Jr.',1990),('Luis García Jr.',2000),('Lance McCullers Jr.',1993),('Ronald Acuna Jr.',1997),('Jazz Chisholm Jr.',1998),('Michael Harris II',2001),('Cal Ripken Jr.',1960),('Sandy Alomar Jr.',1966),('LaMonte Wade Jr.',1994),('Victor Robles',None)]
rows=[(r['l'].replace(', Jr.',' Jr.'), int(r['by']) if r['by'] else None) for r in csv.DictReader(open('/root/aud/mlb_jr.csv'))]+[x for x in extra if x[1]]
n=0
for L,b in rows:
    base=nosuf(L)
    if nz(L) in {nz(p[0]) for p in P}: continue  # already named with suffix
    cand=[p for p in P if nosuf(p[0])==base and not re.search(r'\b(Jr|Sr|II|III)\.?$',p[0])]
    if b: cand=[p for p in cand if any(by.get(i)==b for i in p[4])] or ([] if len(cand)!=1 else cand)
    if len(cand)!=1: continue
    p=cand[0]
    while len(p)<6: p.append('')
    if nz(L) in nz(p[5]): continue
    p[5]=' / '.join([x for x in [p[5],L] if x]); n+=1; print(p[0],p[1],'->',p[5])
save('baseball',d); print(n)

"""How football.txt was made: rosters of every team in an NFL Christmas Day game. Needs pandas; downloads to /tmp/x. Same-name players were settled by hand."""
import json,re,sys,collections,subprocess,os
import pandas as pd
sys.path[:0]=['/home/user/hall-of-chain/scripts','/home/user/hall-of-chain/scripts/verify']
from src import norm
G={1971:'DAL MIN MIA KC',1989:'CIN MIN',1993:'HOU SF',1994:'DET MIA',1995:'DAL ARI',1999:'DEN DET',2000:'DAL TEN',2004:'OAK KC DEN TEN',2005:'CHI GB MIN BAL',2006:'PHI DAL NYJ MIA',2009:'SD TEN',2010:'DAL ARI',2011:'CHI GB',2016:'BAL PIT DEN KC',2017:'PIT HOU OAK PHI',2020:'MIN NO',2021:'CLE GB IND ARI',2022:'GB MIA DEN LA TB ARI',2023:'LV KC NYG PHI BAL SF',2024:'KC PIT BAL HOU',2025:'DAL WAS DET MIN DEN KC',2026:'GB CHI BUF DEN LA SEA'}
wk={y:16 for y in G}; wk.update({2024:17,2025:17})
d=json.load(open('/home/user/hall-of-chain/data/football.json'))
idx=collections.defaultdict(list)
for i,p in enumerate(d['players']):
    if str(p[1]).startswith('College'): continue
    for n in {norm(x) for x in [p[0]]+(p[5].split(' / ') if len(p)>5 and p[5] else [])}: idx[n].append(i)
yrs=lambda p:(lambda y:(int(y[0]),int(y[-1])))(re.findall(r'\d{4}',str(p[1])))
B='https://github.com/nflverse/nflverse-data/releases/download/'
hit=set(); miss=[]; amb=[]
for y,t in G.items():
    weekly=y>=2002; f=f'/tmp/x/nfl{y}.csv'
    if not os.path.exists(f): subprocess.run(['curl','-sL','-m','120','-o',f,B+(f'weekly_rosters/roster_weekly_{y}.csv' if weekly else f'rosters/roster_{y}.csv')])
    r=pd.read_csv(f,low_memory=False); T=set(t.split())
    al={'LAR':'LA','STL':'LA','ARZ':'ARI','PHO':'ARI','PHX':'ARI','HST':'HOU','BLT':'BAL','CLV':'CLE','LVR':'LV','JAC':'JAX'}
    codes=set(r.team.dropna())
    r['tm']=r.team
    lack=[x for x in T if x not in codes]
    if lack: r['tm']=r.team.map(lambda x:al.get(x,x)); lack=[x for x in T if x not in set(r.tm)]
    if weekly:
        w=r[r.week==min(wk[y],r.week.max())] if y!=2026 else r[r.week==r.week.max()]
        w=w[~w.status.isin(['DEV','CUT','RET','TRC','TRD','TRT','EXE','RSN'])]
    else: w=r
    w=w[w.tm.isin(T)]
    n0=len(hit); c=collections.Counter()
    for _,x in w.iterrows():
        nm=str(x.full_name); c0=[i for i in idx.get(norm(nm),[]) if yrs(d['players'][i])[0]-1<=y<=yrs(d['players'][i])[1]+1]
        if len(c0)>1:
            pos=str(x.position); m={'CB':'DB','S':'DB','FS':'DB','SS':'DB','DE':'DL','DT':'DL','NT':'DL','OLB':'LB','ILB':'LB','MLB':'LB','T':'OL','G':'OL','C':'OL','OT':'OL','OG':'OL','FB':'RB','HB':'RB'}
            q=[i for i in c0 if m.get(pos,pos) in str(d['players'][i][2])]
            if len(q)>=1: c0=q
        if len(c0)==1: hit.add(c0[0]); c['ok']+=1
        elif c0: amb.append((y,x.tm,nm,x.position,[(i,d['players'][i][:3]) for i in c0])); c['amb']+=1
        else: miss.append((y,x.tm,nm,x.position,x.status)); c['miss']+=1
    print(y,'lack',lack,dict(c),{k:int(v) for k,v in w.tm.value_counts().items()},'max wk',int(r.week.max()) if weekly else '')
print(len(hit),'ambig',len(amb),'miss',len(miss)); print(amb[:12]); print(miss[:60])
json.dump({'hit':sorted(hit),'amb':[[a[0],a[1],a[2],a[3],[k[0] for k in a[4]]] for a in amb]},open('/tmp/nfl_hit.json','w'))

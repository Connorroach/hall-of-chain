"""Step 2 for basketball.txt: match box-score names to our players, add Lakers-Heat 2005/2006 and the teams playing on 2026-12-25. A few spellings were settled by hand."""
import pandas as pd,json,re,sys,collections,subprocess
sys.path[:0]=['/home/user/hall-of-chain/scripts','/home/user/hall-of-chain/scripts/verify']
from src import norm
x=pd.read_csv('/tmp/nba_xmas.csv')
S=[(r.athlete_display_name,int(r.season),'box') for r in x.itertuples()]
for y,lo,hi in((2006,'2005-12-10','2006-01-10'),(2007,'2006-12-10','2007-01-10')):
    b=pd.read_parquet(f'/tmp/x/s{y}.parquet'); b=b[b.team_abbreviation.isin(['LAL','MIA'])&(b.game_date.astype(str)>=lo)&(b.game_date.astype(str)<=hi)&(pd.to_numeric(b.minutes,errors='coerce').fillna(0)>0)]
    n=sorted(b.athlete_display_name.unique()); print(y,n); S+=[(a,y,'dec') for a in n]
subprocess.run(['curl','-sL','-m','60','-o','/tmp/x/sch.parquet','https://raw.githubusercontent.com/sportsdataverse/hoopR-nba-data/main/nba/schedules/parquet/nba_schedule_2027.parquet'])
c=pd.read_parquet('/tmp/x/sch.parquet'); col=[k for k in c.columns if 'date' in k]; print(col)
k=c[c.game_date.astype(str)=='2026-12-25'] if 'game_date' in c else c[c.date.astype(str).str.startswith('2026-12-25')]
print(k[[q for q in c.columns if q in('game_date','date','home_abbreviation','away_abbreviation')]])
T=set(k.home_abbreviation)|set(k.away_abbreviation)
b=pd.read_parquet('/tmp/x/s2027.parquet'); b=b[pd.to_numeric(b.minutes,errors='coerce').fillna(0)>0].sort_values('game_date')
last=b.groupby('athlete_display_name').team_abbreviation.last(); print(sorted(T),len(last)); S+=[(a,2027,'tomorrow') for a,t in last.items() if t in T]
d=json.load(open('/home/user/hall-of-chain/data/basketball.json')); idx=collections.defaultdict(list)
for i,p in enumerate(d['players']):
    if str(p[1]).startswith('College'): continue
    for n in {norm(q) for q in [p[0]]+(p[5].split(' / ') if len(p)>5 and p[5] else [])}: idx[n].append(i)
yr=lambda p:(lambda y:(int(y[0]),int(y[-1])))(re.findall(r'\d{4}',str(p[1])))
hit=set(); bad=set()
for n,y,s in S:
    c=[i for i in idx.get(norm(n),[]) if yr(d['players'][i])[0]-1<=y<=yr(d['players'][i])[1]+2]
    if len(c)==1: hit.add(c[0])
    else: bad.add((n,y,len(c)))
print(len(hit),sorted(bad)); json.dump(sorted(hit),open('/tmp/nba_hit.json','w')); print(d['players'][5][:4])

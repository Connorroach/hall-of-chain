"""Basketball: hoopR box scores (2002 on). Years are seasons: 2003-2010 means 2003-04 to 2009-10."""
import sys,glob,pandas as pd
from common_jm import *
REPO,OUT,ORD=sys.argv[1:4];CUR=2027
K={1:'ATL',2:'BOS',3:'NOP',4:'CHI',5:'CLE',6:'DAL',7:'DEN',8:'DET',9:'GSW',10:'HOU',11:'IND',12:'LAC',13:'LAL',14:'MIA',15:'MIL',16:'MIN',17:'BKN',18:'NYK',19:'ORL',20:'PHI',21:'PHX',22:'POR',23:'SAC',24:'SAS',25:'OKC',26:'UTA',27:'WAS',28:'TOR',29:'MEM',30:'CHA'}
N=dict(zip('Hawks Celtics Pelicans Bulls Cavaliers Mavericks Nuggets Pistons Warriors Rockets Pacers Clippers Lakers Heat Bucks Timberwolves Nets Knicks Magic 76ers Suns Kings Spurs Thunder SuperSonics Jazz Wizards Raptors Grizzlies Hornets Bobcats'.split(),'ATL BOS NOP CHI CLE DAL DEN DET GSW HOU IND LAC LAL MIA MIL MIN BKN NYK ORL PHI PHX SAC SAS OKC OKC UTA WAS TOR MEM CHA CHA'.split()));N['Trail Blazers']='POR'
def key(k,e):return 'SEA' if k=='OKC' and e<=2008 else 'NOH' if k=='NOP' and e<=2013 else 'CHB' if k=='CHA' and e<=2014 else k
col=['season','season_type','game_date','athlete_id','athlete_display_name','team_id','minutes','points','rebounds','assists','steals','blocks','athlete_position_abbreviation']
d=pd.concat(pd.read_parquet(f,columns=col) for f in sorted(glob.glob('/tmp/journeyman/nba/box_*.parquet')))
d=d[(d.season_type==2)&(d.minutes.fillna(0)>0)&d.team_id.isin(K)&d.athlete_id.notna()].sort_values('game_date',kind='stable')
r=pd.read_parquet('/tmp/journeyman/nba/ros.parquet');R={int(x.athlete_id):K.get(int(x.team_id)) for x in r.itertuples()}
S=Site(REPO,'basketball');every={};ans={};why=collections.Counter()
for a,g in d.groupby('athlete_id'):
    a=int(a);st=merge([(K[t],s-1,s,0) for t,s in zip(g.team_id,g.season)])
    y=st[0][1]
    if y<2001:continue
    name=g.athlete_display_name.iloc[-1];last=st[-1]
    pa=text([(key(k,b),x,'now' if i==len(st)-1 and b==CUR and R.get(a)==k else b,0) for i,(k,x,b,_) in enumerate(st)])
    hit=S.find(name,lambda p:abs(year0(p)-y)<=1);t=lambda c:S.tags(hit[1],c) if hit else []
    if y==2001 and not(hit and year0(hit[1])==2001):continue
    s=g[['points','rebounds','assists','steals','blocks']].sum()
    f=s.points/220+s.rebounds/130+s.assists/100+(s.steals+s.blocks)/70+30*bool(t('allstar'))+15*bool(t('award'))+(12 if st[-1][2]>=2020 else 0)
    pos={'G':'Guard','F':'Forward','C':'Center'}.get(str(g.athlete_position_abbreviation.dropna().iloc[-1] if g.athlete_position_abbreviation.notna().any() else 'F')[-1],'Forward')
    every[a]=(f,name,pos,pa,None)
    if len(st)<2 or f<25:continue
    if not hit:why['not in site']+=1;continue
    have={N[x[15:]] for x in t('team') if x[15:] in N};mine={x[0] for x in st}
    if 'NOP' in mine and 'CHA' not in mine:have.discard('CHA')
    if 'CHA' in mine and 'NOP' not in mine:have.discard('NOP')
    if any(k=='NOP' and b<=2013 for k,_,b,_ in st) and 'played for the Hornets' in t('team'):have|={'NOP'}
    if have!=mine:why['teams differ']+=1;(f>95 and print('  differs',name,sorted(have^mine)));continue
    if a in R and R[a]!=last[0]:why['new team, no game yet']+=1;continue
    c=[x[8:] for x in t('col')];b=t('born')
    h='College: '+' / '.join(c) if c else 'Went straight from high school' if t('hs') else b and 'Born: '+b[0][-4:]
    if h:ans[a]=h
print(why);finish('basketball',every,ans,OUT,ORD,(70,120,180,250))

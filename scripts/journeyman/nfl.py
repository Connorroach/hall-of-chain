"""Football: nflverse games (weekly stats 1999 on, snap counts 2012 on) and rosters."""
import csv,glob,sys
from common_jm import *
REPO,OUT,ORD=sys.argv[1:4];CUR=2026
N='/tmp/journeyman/nfl/'
TM={'OAK':'LV','SD':'LAC','STL':'LA','SL':'LA','LAR':'LA','BLT':'BAL','CLV':'CLE','HST':'HOU','ARZ':'ARI','JAC':'JAX','WSH':'WAS','GNB':'GB','KAN':'KC','NWE':'NE','NOR':'NO','SFO':'SF','TAM':'TB','SDG':'LAC','RAI':'LV','RAM':'LA'}
t=lambda x:TM.get(x,x)
P={r['gsis_id']:r for r in csv.DictReader(open(N+'players.csv'))}
pfr={r['pfr_id']:g for g,r in P.items() if r['pfr_id']}
G=collections.defaultdict(set) # gsis->{(season,week,team)}
S=collections.defaultdict(collections.Counter)
for f in sorted(glob.glob(N+'stats_player_week_*.csv')):
    for r in csv.DictReader(open(f)):
        g=r['player_id']; 
        if not r['team'] or r['season_type']!='REG': continue
        G[g].add((int(r['season']),int(r['week']),t(r['team'])))
        for k in('passing_yards','rushing_yards','receiving_yards','passing_tds','rushing_tds','receiving_tds','def_sacks','def_interceptions','def_tackles_solo','fg_made'):
            try:S[g][k]+=float(r.get(k)or 0)
            except:pass
miss=0
for f in sorted(glob.glob(N+'snap_counts_*.csv')):
    for r in csv.DictReader(open(f)):
        g=pfr.get(r['pfr_player_id'])
        if not g: miss+=1; continue
        if r['game_type']!='REG': continue
        if sum(float(r[k]or 0) for k in('offense_snaps','defense_snaps','st_snaps'))>0:G[g].add((int(r['season']),int(r['week']),t(r['team'])))
A=collections.defaultdict(set);last={}
for f in sorted(glob.glob(N+'roster_weekly_*.csv')):
    for r in csv.DictReader(open(f)):
        g=r['gsis_id']
        if not g: continue
        if r['status']=='ACT' :A[g].add((int(r['season']),int(r['week'] or 0),t(r['team'])))
        if r['season']==str(CUR):
            w=int(r['week'] or 0)
            if g not in last or last[g][0]<=w: last[g]=(w,t(r['team']),r['status'],r['jersey_number'])
def path(gs):
    out=[]
    for s,w,tm in sorted(gs):
        if out and out[-1][0]==tm: out[-1][2]=s; out[-1][3]+=1
        else: out.append([tm,s,s,1])
    return out
NICK={'Cardinals':'ARI','Falcons':'ATL','Ravens':'BAL','Bills':'BUF','Panthers':'CAR','Bears':'CHI','Bengals':'CIN','Browns':'CLE','Cowboys':'DAL','Broncos':'DEN','Lions':'DET','Packers':'GB','Texans':'HOU','Colts':'IND','Jaguars':'JAX','Chiefs':'KC','Rams':'LA','Chargers':'LAC','Raiders':'LV','Dolphins':'MIA','Vikings':'MIN','Patriots':'NE','Saints':'NO','Giants':'NYG','Jets':'NYJ','Eagles':'PHI','Steelers':'PIT','Seahawks':'SEA','49ers':'SF','Buccaneers':'TB','Titans':'TEN','Commanders':'WAS','Oilers':'TEN'}
POS={'QB':'Quarterback','RB':'Running back','FB':'Fullback','HB':'Running back','WR':'Wide receiver','TE':'Tight end','DE':'Defensive line','DT':'Defensive line','NT':'Defensive line','DL':'Defensive line','LB':'Linebacker','OLB':'Linebacker','ILB':'Linebacker','MLB':'Linebacker','EDGE':'Edge rusher','CB':'Cornerback','S':'Safety','FS':'Safety','SS':'Safety','DB':'Defensive back','SAF':'Safety'}
REST={'K':'Kicker','P':'Punter','LS':'Long snapper'}
S0=Site(REPO,'football');every={};ans={};why=collections.Counter()
for g,gs in G.items():
    r=P.get(g)
    if not r or not r['rookie_season'] or int(r['rookie_season'])<1999:continue
    pa=path(gs);s=S[g];ps=r['position'];y=int(r['rookie_season']);name=r['display_name']
    now=pa[-1][2]==CUR and g in last and last[g][1]==pa[-1][0] and last[g][2] not in('CUT','RET')
    pt=text([(k,a,'now' if now and i==len(pa)-1 else b,0) for i,(k,a,b,_) in enumerate(pa)])
    hit=S0.find(name,lambda p:abs(year0(p)-y)<=1);t=lambda c:S0.tags(hit[1],c) if hit else []
    f=s['passing_yards']/220+(s['rushing_yards']+s['receiving_yards'])/75+s['def_sacks']*1.3+s['def_interceptions']*2.5+s['def_tackles_solo']/14
    f=0 if ps in REST else f
    f+=30*any('Pro Bowl' in x for x in t('honor'))+12*(pa[-1][2]>=2019)
    if ps not in('QB','RB','WR','TE','HB'):f*=.62
    if hit:name=hit[1][0]
    al=[x for x in (r['display_name'],r['first_name']+' '+r['last_name'],(r['common_first_name']or r['first_name'])+' '+r['last_name']) if norm(x)!=norm(name)]
    every[g]=(f,name,POS.get(ps,REST.get(ps,'Offensive line')),pt,al[0] if al else None)
    if len(pa)<2 or f<42 or ps not in POS:continue
    if not hit:why['not in site']+=1;continue
    if {NICK[x[15:]] if x[15:] in NICK else 'WAS' for x in t('team')}!={x[0] for x in pa}:why['teams differ']+=1;continue
    if g in last and last[g][1]!=pa[-1][0]:why['new team, no game yet']+=1;continue
    col=[c.strip() for c in r['college_name'].split(';') if c.strip()];col=[c for c in col if not re.search(r'\b(CC|JC)\b|City College',c)] or col
    if col:ans[g]='College: '+' / '.join(col)
print(why);finish('football',every,ans,OUT,ORD,(70,120,200,300))

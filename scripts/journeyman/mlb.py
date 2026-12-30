"""Baseball: Lahman (pip install pylahman) and, for this season, Retrosheet."""
import sys,csv,pylahman as L
from common_jm import *
REPO,OUT,ORD=sys.argv[1:4];Y=2026
sys.path[:0]=[REPO+'/scripts/verify',REPO+'/scripts'];import mlb_open as M
TF=L.Teams();FR={(int(a),b):c for a,b,c in zip(TF.yearID,TF.teamID,TF.franchID)}
SH={'KCR':'KC','SDP':'SD','SFG':'SF','TBD':'TB','WSN':'WSH','CHW':'CWS','ANA':'LAA','FLA':'MIA','OAK':'ATH'}
NICK={'Angels':'LAA','Diamondbacks':'ARI','Athletics':'ATH','Braves':'ATL','Orioles':'BAL','Red Sox':'BOS','White Sox':'CWS','Cubs':'CHC','Reds':'CIN','Guardians':'CLE','Indians':'CLE','Rockies':'COL','Tigers':'DET','Astros':'HOU','Royals':'KC','Dodgers':'LAD','Marlins':'MIA','Brewers':'MIL','Twins':'MIN','Yankees':'NYY','Mets':'NYM','Phillies':'PHI','Pirates':'PIT','Padres':'SD','Mariners':'SEA','Giants':'SF','Cardinals':'STL','Rays':'TB','Rangers':'TEX','Blue Jays':'TOR','Nationals':'WSH','Expos':'WSH','Senators':'TEX','Pilots':'MIL'}
def key(k,b):return 'MON' if k=='WSH' and b<=2004 else 'CLI' if k=='CLE' and b<=2021 else 'WSA' if k=='TEX' and b<=1971 else 'SEP' if k=='MIL' and b<=1969 else k
pe=L.People();pe=pe.astype(object).where(pe.notna(),None);PP={r.playerID:r for r in pe.itertuples()};retro={r.retroID:r.playerID for r in pe.itertuples() if isinstance(r.retroID,str)}
s0=collections.defaultdict(list);B=L.Batting().fillna(0);stat=collections.defaultdict(collections.Counter)
for r in B.itertuples():
    k=FR[int(r.yearID),r.teamID];s0[r.playerID].append((int(r.yearID),int(r.stint),SH.get(k,k)))
    for q in('H','HR','RBI','SB'):
        v=getattr(r,q)
        if v==v:stat[r.playerID][q]+=v
for r in L.Pitching().fillna(0).itertuples():
    for q in('W','SV','SO'):
        v=getattr(r,q)
        if v==v:stat[r.playerID]['p'+q]+=v
    s0[r.playerID].append((int(r.yearID),int(r.stint),SH.get(FR[int(r.yearID),r.teamID],FR[int(r.yearID),r.teamID])))
# this season, in game order, from Retrosheet
get=lambda u:M.raw(f'{M.RS}seasons/{Y}/{u}').decode('utf-8','replace')
T={r[0]:(NICK[{'D-backs':'Diamondbacks'}.get(r[3],r[3])],r[1]) for r in csv.reader(get(f'TEAM{Y}').splitlines()) if len(r)>3 and r[0] not in('ALS','NLS')}
seen=collections.defaultdict(set)
for f in M.many(lambda t:get(f'{Y}{t}.EV{T[t][1]}'),sorted(T)):
    for r in csv.reader(f.splitlines()):
        if r[0]=='info':
            if r[1]=='visteam':v=r[2]
            elif r[1]=='hometeam':h=r[2]
            elif r[1]=='date':day=r[2]
        elif r[0] in('start','sub'):seen[r[1]].add((day,T[h if r[3]=='1' else v][0]))
for i,g in seen.items():
    if i in retro:
        for n,(dy,t) in enumerate(sorted(g)):s0[retro[i]].append((Y,n,t))
G=collections.defaultdict(collections.Counter)
for r in L.Appearances().fillna(0).itertuples():
    for q,n in(('G_p','Pitcher'),('G_c','Catcher'),('G_1b','First base'),('G_2b','Second base'),('G_3b','Third base'),('G_ss','Shortstop'),('G_of','Outfield'),('G_dh','Designated hitter')):
        v=getattr(r,q)
        if v==v:G[r.playerID][n]+=v
S=Site(REPO,'baseball');every={};ans={};why=collections.Counter()
for i,s in s0.items():
    if min(s)[0]<1965 or i not in PP:continue
    st=merge([(t,y,y,0) for y,_,t in sorted(set(s))]);p=PP[i];name=f'{p.nameFirst} {p.nameLast}'
    hit=S.find(name,lambda q:abs(year0(q)-st[0][1])<=1);t=lambda c:S.tags(hit[1],c) if hit else []
    c=stat[i];pos=G[i].most_common(1)[0][0] if G[i] else 'Pitcher'
    f=(c['H']/28+c['HR']/6+c['RBI']/40+c['SB']/14 if pos!='Pitcher' else c['pW']/2.2+c['pSV']/6+c['pSO']/50)+30*bool(t('allstar'))+18*bool(t('award'))+15*bool(t('hof'))+(12 if st[-1][2]>=2017 else 0)
    f-=3*max(0,1986-st[0][1])   # older stars are less known today, so they come up in later rounds
    pa=text([(key(k,b),a,b,0) for k,a,b,_ in st]);sn=hit[1][0] if hit else name
    every[i]=(f,sn,pos,pa,name if norm(sn)!=norm(name) else None)
    if len(st)<2 or f<42:continue
    if not hit:why['not in site']+=1;continue
    have={NICK[x[15:]] for x in t('team') if x[15:] in NICK};mine={x[0] for x in st}
    if have!=mine:why['teams differ']+=1;(f>110 and print('  differs',name,sorted(have^mine)));continue
    b=t('bplace');y=t('born')
    if b or y:ans[i]='Born in: '+b[0][12:] if b else 'Born: '+y[0][-4:]
print(why);finish('baseball',every,ans,OUT,ORD,(70,120,180,250))

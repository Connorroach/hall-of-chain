"""Everyone in data/<sport>.json who isn't in the Journeyman file yet, as a name to guess: <sport>-more.json = {t: teams, p: ["name|position|first year|teams|other name"]}.
They have no years per team, so they are never an answer; the game only says which of the puzzle's teams they also played for. Run last: python3 more.py ../.. ../../data/journeyman"""
import sys
from common_jm import *
REPO,OUT=sys.argv[1:3]
src=lambda f:open(os.path.join(HERE,f)).read()
def grab(f,name):
    m=re.search(r'^'+name+r'=(\{.*?\})(?=$|;|\n)',src(f),re.M);return eval(m[1])
NBA=dict(zip('Hawks Celtics Pelicans Bulls Cavaliers Mavericks Nuggets Pistons Warriors Rockets Pacers Clippers Lakers Heat Bucks Timberwolves Nets Knicks Magic 76ers Suns Kings Spurs Thunder SuperSonics Jazz Wizards Bullets Raptors Grizzlies Hornets Bobcats'.split(),'ATL BOS NOP CHI CLE DAL DEN DET GSW HOU IND LAC LAL MIA MIL MIN BKN NYK ORL PHI PHX SAC SAS OKC OKC UTA WAS WAS TOR MEM CHA CHA'.split()));NBA['Trail Blazers']='POR'
NFL=grab('nfl.py','NICK');NFL['Washington Commanders']='WAS';MLB=grab('mlb.py','NICK')
NHL=dict(zip('Blackhawks,Blues,Bruins,Canadiens,Canucks,Capitals,Coyotes,Devils,Rockies,Scouts,Ducks,Flames,Flyers,Golden Knights,Hurricanes,Whalers,Islanders,Kings,Kraken,Lightning,Maple Leafs,Oilers,North Stars,Stars,Panthers,Penguins,Predators,Rangers,Red Wings,Sabres,Senators,Sharks,Thrashers,Utah Mammoth,Wild,Nordiques,Avalanche,Blue Jackets,Golden Seals,Seals,Barons'.split(','),'CHI,STL,BOS,MTL,VAN,WSH,UTA,NJD,NJD,NJD,ANA,CGY,PHI,VGK,CAR,CAR,NYI,LAK,SEA,TBL,TOR,EDM,DAL,DAL,FLA,PIT,NSH,NYR,DET,BUF,OTT,SJS,WPG,UTA,MIN,COL,COL,CBJ,CGS,CGS,CLE'.split(',')))
POS={'football':{'QB':'Quarterback','RB':'Running back','FB':'Fullback','HB':'Running back','WR':'Wide receiver','TE':'Tight end','DL':'Defensive line','DE':'Defensive line','DT':'Defensive line','NT':'Defensive line','OL':'Offensive line','LB':'Linebacker','DB':'Defensive back','CB':'Cornerback','S':'Safety','K':'Kicker','P':'Punter','LS':'Long snapper'},'basketball':{'G':'Guard','F':'Forward','C':'Center'},'baseball':{'P':'Pitcher','C':'Catcher','1B':'First base','2B':'Second base','3B':'Third base','SS':'Shortstop','OF':'Outfield','LF':'Outfield','CF':'Outfield','RF':'Outfield','DH':'Designated hitter'},'hockey':{'LW':'Left wing','RW':'Right wing','C':'Center','D':'Defense','G':'Goalie'},'soccer':{'GK':'Goalkeeper','DF':'Defender','MF':'Midfielder','FW':'Forward'}}
jn=lambda n:re.sub(r'[^a-z0-9]+',' ',re.sub(r"[.'’]",'',unicodedata.normalize('NFKD',n.replace('ø','o').replace('ł','l').replace('đ','d').replace('ı','i')).encode('ascii','ignore').decode().lower())).strip()   # norm() in journeyman.js
def alias(q,n):
    """q can be found by the name n too"""
    if any(jn(x).startswith(jn(n)) for x in [q[0]]+(q[3].split(', ') if len(q)>3 else [])):return
    if len(q)<4:q.append(n)
    else:q[3]+=', '+n
last=lambda n:norm(re.sub(r' (Jr\.?|Sr\.?|I{2,3}|IV|V)$','',n).split()[-1])
for sp in sys.argv[3:] or POS:
    M=json.load(open(f'{OUT}/{sp}.json'));J=M['p'];D=json.load(open(f'{REPO}/data/{sp}.json'));C=D['cats'];soc=sp=='soccer'
    T=[];ti={};out=[];BY=collections.defaultdict(list);LA=collections.defaultdict(list);unknown=collections.Counter();skip=[]
    fr={'SEA':'OKC','NOH':'NOP','CHB':'CHA','BUL':'WAS','BUF':'LAC'} if sp=='basketball' else {'CLI':'CLE','MON':'WSH','WSA':'TEX','SEP':'MIL'} if sp=='baseball' else {'QUE':'COL','HFD':'CAR','MNS':'DAL','ATL':'WPG','ARI':'UTA','WIN':'UTA','AFM':'CGY','CLR':'NJD','KCS':'NJD'} if sp=='hockey' else {'HOI':'TEN'} if sp=='football' else {}
    for p in J:
        s=p[2].split(',');a=int(re.search(r'\|(\d+)',s[0])[1]);e=[int(x) for x in re.findall(r'-(\d{4})',p[2])];e=max(e) if e and 'now' not in p[2] else YEAR
        r=(a,e,{fr.get(x.split('|')[0],x.split('|')[0]) for x in s},p[0],p)
        for n in {norm(p[0])}|({norm(p[3])} if len(p)>3 else set()):BY[n].append(r)
        LA[last(p[0])].append(r)
    names=collections.Counter(norm(p[0]) for p in D['players'] if not str(p[1]).startswith('College'))
    for p in D['players']:
        if str(p[1]).startswith('College'):continue
        y=year0(p);tm=[C[i][1][11:] for i in p[4] if C[i][0]=='team'];codes=[]
        for t in tm:
            t=t.removeprefix('for ').removeprefix('the ')
            if soc:k=t
            elif sp=='hockey' and t=='Jets':k='WPG' if y>=1997 else 'UTA'
            elif sp=='basketball' and t in('Hornets','Braves'):k='LAC' if t=='Braves' else 'CHA'
            else:k={'football':NFL,'basketball':NBA,'baseball':MLB,'hockey':NHL}[sp].get(t) if not soc else t
            if k is None:unknown[t]+=1
            elif k not in codes:codes.append(k)
        if soc and not p[2] and not any(C[i][0] in('team','natl','league') for i in p[4]):skip.append(p[0]);continue
        al=[norm(x) for x in [p[0]]+(p[5].split(' / ') if len(p)>5 and p[5] else [])];ys=[int(x) for x in re.findall(r'\d{4}',str(p[1]))]
        if soc:   # same name: the same person when clubs overlap and the ages fit, or when only one player has the name
            if any(14<=a-y<=26 and (names[norm(p[0])]==1 or set(codes)&t or not codes) for n in al for a,e,t,*_ in BY[n]):continue
        elif (same:=[q for n in al for a,e,t,_,q in BY[n] if abs(a-y)<=2]):
            if len({id(q) for q in same})==1:alias(same[0],p[0])
            continue
        elif codes and LA[last(p[0])]:   # the same player under another spelling or a nickname: it becomes his other name
            tw=[q for a,e,t,n,q in LA[last(p[0])] if n[0]==p[0][0] and abs(a-y)<=1 and abs(e-max(ys))<=2 and len(t&set(codes))*2>len(t|set(codes)) and names[norm(n)]==0]
            if tw:
                skip.append(f'{p[0]} = {tw[0][0]}')
                alias(tw[0],p[0])
                continue
        for k in codes:
            if k not in ti:ti[k]=len(T);T.append(k)
        ps=' / '.join(POS[sp].get(x,x) for x in str(p[2] or '').split('/')) if soc else POS[sp].get(str(p[2] or '').split('/')[0].split('-')[0],str(p[2] or ''))
        o=[p[0].replace('|',''),ps,str(y or ''),','.join(str(ti[k]) for k in codes),(p[5].split(' / ')[0] if len(p)>5 and p[5] else '')]
        fame=len(p[4])*(3 if p[3]==1 else 1);out.append((-fame if not soc else 0,'|'.join(o).rstrip('|')))
    out.sort(key=lambda x:x[0]);f=f'{OUT}/{sp}-more.json';json.dump({'t':T,'p':[x[1] for x in out]},open(f,'w'),ensure_ascii=False,separators=(',',':'))
    json.dump(M,open(f'{OUT}/{sp}.json','w'),ensure_ascii=False,separators=(',',':'))
    print(sp,len(out),'more names',os.path.getsize(f),'left out as the same person',len(skip),skip[:70],'\n  teams with no gear',unknown.most_common(12),'\n  ',[x[1] for x in out[:6]])

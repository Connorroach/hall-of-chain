"""Football stars who came in before 1999 and basketball stars before 2001 (the seasons the game files don't cover): career boxes of English Wikipedia
articles, kept only when the teams match data/<sport>.json and, for football, the nflverse season rosters. Writes legends/<sport>.json, which the builders read.
These careers are over, so this never needs to run again unless the lists should grow. python3 legends.py ../.. legends"""
import sys,csv,glob
from common_jm import *
from wiki import pages
REPO,OUT=sys.argv[1:3]
def clean(x):return re.sub(r"<!--.*?-->|<ref[^>/]*/>|<ref.*?</ref>|'''?|&nbsp;",'',x,flags=re.S)
def count(w,what):
    """how many times an honor was won, from the highlights list ("6× [[Pro Bowl]]")"""
    n=0
    for l in w.split('\n'):
        if re.match(r'\s*\*',l) and re.search(what,l):m=re.search(r'(\d+)\s*(×|x\b|&times;)',l);n+=int(m[1]) if m else 1
    return n
def titles(p,kinds):
    y=re.search(r'\d{4}',str(p[1]));return [p[0]]+[f'{p[0]} ({k})' for k in kinds]
# --- football
FT={'Cardinals':'ARI','Falcons':'ATL','Ravens':'BAL','Bills':'BUF','Panthers':'CAR','Bears':'CHI','Bengals':'CIN','Browns':'CLE','Cowboys':'DAL','Broncos':'DEN','Lions':'DET','Packers':'GB','Texans':'HOU','Colts':'IND','Jaguars':'JAX','Chiefs':'KC','Rams':'LA','Chargers':'LAC','Raiders':'LV','Dolphins':'MIA','Vikings':'MIN','Patriots':'NE','Saints':'NO','Giants':'NYG','Jets':'NYJ','Eagles':'PHI','Steelers':'PIT','Seahawks':'SEA','49ers':'SF','Buccaneers':'TB','Titans':'TEN','Redskins':'WAS','Commanders':'WAS','Oilers':'TEN'}
FPOS={'QB':'Quarterback','RB':'Running back','FB':'Fullback','HB':'Running back','WR':'Wide receiver','TE':'Tight end','DE':'Defensive line','DT':'Defensive line','NT':'Defensive line','DL':'Defensive line','LB':'Linebacker','OLB':'Linebacker','ILB':'Linebacker','MLB':'Linebacker','CB':'Cornerback','S':'Safety','FS':'Safety','SS':'Safety','DB':'Defensive back'}
def fpath(w):
    m=re.search(r'\|\s*(?:past_?teams|teams)\s*=(.*?)(?=\n\s*\|\s*\w+\s*=|\n\}\})',w,re.S|re.I)
    if not m:return
    o=[]
    for l in m[1].split('\n'):
        if not l.strip().startswith('*') or re.search(r'\)\s*\}*\s*(\*|\{\{ref|<nowiki|†|\^)',l):continue   # a star after the years: never played there
        y=[int(q) for q in re.findall(r'(?<!\d)(?:19|20)\d\d(?!\d)',l[l.rfind('(', 0, len(l)):] if '(' in l else l)];t=re.sub(r'\{\{.*','',re.sub(r'\[\[([^\]|]*\|)?([^\]]*)\]\]',r'\2',l)).strip('* ').split(' (')[0].strip()
        k=FT.get(t.split()[-1] if t else '')
        if not k or 'Memphis' in t or 'Houston Gamblers' in t or not y:
            if y and 'USFL' not in l and 'WFL' not in l and 'CFL' not in l and 'XFL' not in l and 'AFL Year' not in l:return
            continue
        o.append((k,y[0],y[-1],0))
    return o
# --- basketball: a year is the season's first year, as in nba.py
BT=dict(zip('Hawks Celtics Bulls Cavaliers Mavericks Nuggets Pistons Warriors Rockets Pacers Clippers Lakers Heat Bucks Timberwolves Nets Knicks Magic 76ers Suns Kings Spurs Thunder SuperSonics Jazz Wizards Bullets Raptors Grizzlies Bobcats Pelicans Braves'.split(),'ATL BOS CHI CLE DAL DEN DET GSW HOU IND LAC LAL MIA MIL MIN BKN NYK ORL PHI PHX SAC SAS OKC OKC UTA WAS WAS TOR MEM CHA NOP LAC'.split()));BT['Trail Blazers']='POR'
def bkey(k,e):return 'SEA' if k=='OKC' and e<=2008 else 'NOH' if k=='NOP' and e<=2013 else 'CHB' if k=='CHA' and 2004<e<=2014 else 'BUL' if k=='WAS' and e<=1997 else 'BUF' if k=='LAC' and e<=1978 else k
def bseason(x):
    """'{{nbay|1992|start}}–{{nbay|1995|end}}' -> (1992, 1996). Bare years are only trusted when they span seasons and nothing touches them."""
    T=re.findall(r'\{\{\s*nbay\s*\|\s*(\d{4})\s*(?:\|\s*(start|end|full=y|full=yes)?\s*)?[^}]*\}\}',x,re.I);r=re.sub(r'\{\{.*?\}\}','',x)
    bare=re.findall(r'\d{4}',r)
    if T and not bare:return int(T[0][0]),int(T[-1][0])+1,True
    if T:return
    if len(bare)==2 and bare[0]<bare[1]:return int(bare[0]),int(bare[1]),False
def bpath(w):
    F={}
    for m in re.finditer(r'\n\s*\|\s*(years|team)(\d+)\s*=[ \t]*([^\n]*)',w):F.setdefault(int(m[2]),{})[m[1]]=m[3]
    o=[];sure=[]
    for n in sorted(F):
        t=re.sub(r'\[\[([^\]|]*\|)?([^\]]*)\]\]',r'\2',F[n].get('team','')).strip().replace("Philadelphia Sixers","Philadelphia 76ers")
        k='POR' if 'Trail Blazers' in t else 'NOP' if t.startswith('New Orleans') and 'Jazz' not in t else 'CHA' if t=='Charlotte Hornets' else BT.get(t.split()[-1] if t else '')
        if not k or not re.match(r'Atlanta|St\. Louis|Boston|Buffalo|Chicago|Cleveland|Dallas|Denver|Detroit|Golden|San |Houston|Indiana|Los|Miami|Milw|Minn|New|Brook|Orl|Phi|Pho|Port|Sac|Kansas|Okl|Seat|Utah|Wash|Capital|Balt|Tor|Van|Mem|Char',t):continue
        y=bseason(F[n].get('years',''))
        if not y:return
        o.append((k,y[0],y[1],0));sure.append(y[2])
    # two bare-year stops that share a year could be either season
    for i in range(1,len(o)):
        if o[i][1]<o[i-1][1] or not(sure[i] and sure[i-1]) and o[i][1]<=o[i-1][2] and o[i][1]!=o[i-1][2]:return
        if not sure[i] and o[i][1]==o[i-1][2] and not SUMMER(o,i):return
    return o
def SUMMER(o,i):return False
# years on the books without a game (hoopR box scores, 2002 on, show none), so the stop is cut to the seasons actually played
FIX={'Alonzo Mourning':('MIA',1995,1995,2002),'Stephon Marbury':('NYK',2003,2003,2008),'Richard Hamilton':('DET',2002,2002,2011),'Glenn Robinson':('PHI',2003,2003,2004),'Antonio McDyess':('NYK',2002,2003,2004),'Hedo Türkoğlu':('ORL',2010,2010,2013)}
def run(sport,since,before,kinds):
    S=Site(REPO,sport);D=json.load(open(f'{REPO}/data/{sport}.json'))['players'];C=S.c;cand=[]
    tags=lambda p:{t:[C[i][1] for i in p[4] if C[i][0]==t] for t in('honor','allstar','award','hof','champ','team','col','hs','born','mile')}
    for p in D:
        y=year0(p)
        if not since<=y<before or str(p[1]).startswith('College'):continue
        t=tags(p);star=len([x for x in t['honor'] if 'Rookie' not in x])+len(t['allstar'])+len(t['award'])+len(t['hof'])+len(t['mile'])
        if star and len(t['team'])>1:cand.append((p,t))
    W=pages([p[0] for p,_ in cand])
    box=lambda w:bool(w) and bool(re.search('nfobox (NFL|gridiron|basketball)',w,re.I))   # a plain name that leads elsewhere is tried again with "(quarterback)" and so on
    W.update(pages([x for p,_ in cand if not box(W.get(p[0])) for x in titles(p,kinds)[1:]]));out={};why=collections.Counter();R=collections.defaultdict(set)
    if sport=='football':
        OLD={'SD':'LAC','STL':'LA','RAM':'LA','RAI':'LV','OAK':'LV','BOS':'NE'}
        GAMES=collections.defaultdict(set);NOW={'OAK':'LV','SD':'LAC','STL':'LA','LAR':'LA','BLT':'BAL','CLV':'CLE','HST':'HOU','ARZ':'ARI','JAC':'JAX','WSH':'WAS'}
        for y in range(1999,2016):
            for r in csv.DictReader(open(f'/tmp/journeyman/nfl/stats_player_week_{y}.csv')):
                if r['season_type']=='REG' and r['team']:GAMES[norm(r['player_display_name'])].add((y,NOW.get(r['team'],r['team'])))
        for f in glob.glob('/tmp/journeyman/nflr/*.csv'):
            for r in csv.DictReader(open(f)):
                y=int(r['season']);k=r['team']
                k='ARI' if k in('STL','PHO','PHX') and y<1995 else 'IND' if k=='BAL' and y<1984 else 'TEN' if k=='HOU' and y<2002 else 'LA' if k=='LA' and y<1995 else OLD.get(k,k)
                R[norm(r['full_name'])].add((y,k))
    for p,t in cand:
        got=None
        for x in titles(p,kinds):
            w=W.get(x)
            if not w or 'nfobox' not in w:continue
            w=clean(w);st=(fpath if sport=='football' else bpath)(w)
            if not st:continue
            if abs(st[0][1]-year0(p))>1:continue
            got=(w,merge(st));break
        if not got:why['no clear career box']+=1;continue
        w,st=got;mine={x[0] for x in st}
        if sport=='football':
            have={FT.get(x[15:],'WAS') for x in t['team']};st=[x for x in st if x[0] in have] if mine-have else st;st=merge([tuple(x) for x in st]);mine={x[0] for x in st}
            r={x for x in R[norm(p[0])] if st[0][1]<=x[0]<=st[-1][2]}
            if not all(any(k==q and a<=y<=b for y,q in r) for k,a,b,_ in st if a<=2001):why['rosters differ']+=1;print('  rosters',p[0],st);continue
            if any(k in mine and not any(k==q and a<=y<=b for q,a,b,_ in st) for y,k in r if y<1999):why['roster years differ']+=1;print('  years',p[0],st,sorted(r));continue
        else:
            have={'POR' if x.endswith('Trail Blazers') else 'CHA' if x.endswith('Hornets') else BT.get(x[15:]) for x in t['team']}
            if 'NOP' in mine:have|={'NOP'};
            if 'CHA' not in mine and 'NOP' in mine:have.discard('CHA')
            st=merge([tuple(x) for x in st if x[0] in have]);mine={x[0] for x in st}
        if have!=mine:why['teams differ']+=1;print('  differs',p[0],sorted(have^mine,key=str),st);continue
        ys=re.findall(r'\d{4}',p[1])
        # a box can count a year under contract without a game: the site's own first and last year decide
        lo,hi=int(ys[0]),int(ys[-1])+(sport!='football')
        if st and lo-1<=st[0][1]<=lo<=st[0][2]:st[0][1]=lo
        if st and st[-1][1]<=hi<st[-1][2]:st[-1][2]=hi
        if not st or st[0][1]!=lo or st[-1][2]!=hi:why['first or last year differs']+=1;print('  ends',p[0],p[1],st);continue
        if len(st)<2 or any(st[i][1]<st[i-1][2]-(sport!='football') for i in range(1,len(st))):why['years overlap or one team']+=1;continue
        new=year0(p)
        if sport=='basketball' and p[0] in FIX:st=[[k,*FIX[p[0]][2:],l] if (k,a)==FIX[p[0]][:2] else [k,a,b,l] for k,a,b,l in st]
        if sport=='football':
            ps=str(p[2]).split('/')[0]
            if ps not in FPOS:why['position '+ps]+=1;continue
            f=9*count(w,r'Pro Bowl\b(?!.*MVP)')+9*count(w,r'First-team \[*(All-Pro|\[)')+25*('is in the Hall of Fame' in t['honor'])+25*count(w,r'NFL Most Valuable Player|NFL MVP')
            f=f*(1 if ps in('QB','RB','WR','TE','HB') else .62)+(new-1980)*2.2
            path=[('HOI' if k=='TEN' and b<=1998 else k,a,b,0) for k,a,b,_ in st]
            for q in range(len(path)):   # injured or just under contract: from 1999 on a season counts only if the weekly stats have the player in it
                k,a,b,l=path[q];g={y for y,z in GAMES[norm(p[0])] if z==('TEN' if k=='HOI' else k)}
                if g:
                    if b>=1999:b=max([y for y in g if a<=y<=b]+([1998] if a<1999 else []) or [b])
                    if a>=1999:a=min([y for y in g if a<=y<=b] or [a])
                    if [a,b]!=list(path[q][1:3]):print('  cut',p[0],path[q],'->',a,b)
                    path[q]=(k,a,b,l)
        else:
            f=11*count(w,r'NBA All-Star(?! Game MVP)')+7*count(w,r'All-NBA')+25*bool(t['hof'])+25*count(w,r'NBA Most Valuable Player|NBA MVP')+10*len(t['mile'])+(new-1980)*2.2;path=[(bkey(k,b),a,b,0) for k,a,b,_ in st];ps=p[2]
        c=[x[8:] for x in t['col']];h='College: '+' / '.join(c) if c else 'Went straight from high school' if t['hs'] else t['born'] and 'Born: '+t['born'][0][-4:]
        if not h:continue
        POS=FPOS[ps] if sport=='football' else {'G':'Guard','F':'Forward','C':'Center'}[ps[0]]
        out[f'{p[0]}|{ys[0]}']=[round(f,1),p[0],POS,text(path),h]
    out=dict(sorted(out.items(),key=lambda x:-x[1][0]));json.dump(out,open(f'{OUT}/{sport}.json','w'),ensure_ascii=False,indent=0)
    print(sport,len(cand),'candidates,',len(out),'kept',dict(why))
    for i,v in enumerate(out.values()):print(i,*v)
if __name__=='__main__':
    for a in sys.argv[3:] or('football','basketball'):
        if a=='football':run(a,1970,1999,['American football','quarterback','running back','wide receiver','tight end','linebacker','defensive end','defensive tackle','cornerback','safety','defensive back','defensive lineman'])
        else:run(a,1970,2001,['basketball','basketball player'])

#!/usr/bin/env python3
"""Touchdown Drive: builds players.json + drives.json from Hall of Chain's football.json.
Usage: python3 football.py <path to data/football.json> <out dir>. build.py runs it; run that instead.
Plays 1-5 mostly come from the data file; plays 6 and 7 are hand lists checked against nflverse and Wikipedia."""
import json,sys,re,collections
src,out=sys.argv[1:3]
d=json.load(open(src)); P=d['players']; C=d['cats']
# Heisman winners who never played in the NFL, so the data file lacks them
for n,y,pos in [("Larry Kelley","College 1936","E"),("Jay Berwanger","College 1935","RB"),("Clint Frank","College 1937","RB"),("Nile Kinnick","College 1939","RB"),("Doc Blanchard","College 1945","RB"),("Dick Kazmaier","College 1951","RB"),("Pete Dawkins","College 1958","RB"),("Ernie Davis","College 1961","RB")]:
    if not any(p[0]==n and str(p[1]).startswith('College') for p in P): P.append([n,y,pos,0,[]])
S=[set(p[4]) for p in P]; T={}
for i,c in enumerate(C): T.setdefault(c[1],set()).add(i)
def has(*txt,college=False):
    "college=True also counts players who never played in the NFL: for questions about college only (Connor 2026-12-31)"
    ids=[]
    for t in txt:
        assert t in T,t
        ids.append(T[t])
    return {i for i,s in enumerate(S) if (college or not str(P[i][1]).startswith('College')) and all(s&x for x in ids)}
byname=collections.defaultdict(list)
for i,p in enumerate(P): byname[p[0]].append(i)
YR=lambda p:[int(y) for y in re.findall(r'\d{4}',str(p[1]))]
missing=[]
# First-round picks since 1980 from nflverse draft_picks: the site's own first-round tags miss most players drafted before the mid-70s
nk=lambda n:re.sub(r'\b(jr|sr|ii|iii|iv|v)$','',re.sub(r'[^a-z ]','',n.lower().replace('-',' '))).strip()
nn=collections.defaultdict(list)
for i,p in enumerate(P):
    if YR(p) and not str(p[1]).startswith('College'):
        for nm in {nk(p[0]),nk(p[5]) if len(p)>5 else nk(p[0])}: nn[nm].append(i)
NICK={'beanie wells':'chris wells','r jay soward':'rjay soward','olu fashanu':'olumuyiwa fashanu','cadillac williams':'carnell williams'}
R80={}; lost1=[]
for l in open(__file__.replace('football.py','round1.csv')):
    y,k,nm,ps=l.rstrip('\n').split(',')[:4]; y,k=int(y),int(k); q=nk(nm); q=NICK.get(q,q)
    c=[i for i in nn[q] if y-1<=YR(P[i])[0]<=y+6]
    if len(c)>1:
        t=[i for i in c if T['was a first-round pick']&S[i]]; c=t if len(t)==1 else sorted(c,key=lambda i:-len(S[i]))[:1]
    if c: R80[c[0]]=k
    else: lost1.append((y,k,nm))
FR=set(R80); top=lambda n:{i for i,k in R80.items() if k<=n}
def who(*names):
    """'Name' or 'Name@1984' (a year that player was active)"""
    r=set()
    for n in names:
        n0,_,ps=n.partition('#'); nm,_,y=n0.partition('@'); c=[i for i in byname.get(nm,[]) if not ps or P[i][2]==ps]
        if y: c=[i for i in c if YR(P[i]) and YR(P[i])[0]<=int(y)<=YR(P[i])[-1]]
        if len(c)>1: c=[i for i in c if not str(P[i][1]).startswith('College')] or [i for i in c if P[i][2]=='WR']
        if len(c)!=1: missing.append((n,[P[i][:3] for i in c]))
        r|=set(c[:1])
    return r
QB,RB,WR,DB,DL,LB=[f'played {x}' for x in('quarterback','running back','wide receiver','defensive back','on the defensive line','linebacker')]
RING='won a Super Bowl'; R1='was a first-round pick'; HOF='is in the Hall of Fame'; AP='was a first-team All-Pro'
K1='ran for 1,000 yards in a season'; W1='had a 1,000-yard receiving season'; N1='was a No. 1 overall pick'
FIN='was a Heisman finalist'; NAT='won a college national title'; RET='scored a kick or punt return touchdown'
SK='had a 10-sack season'; OSU='went to Ohio State'; GB='played for the Packers'; TD15='ran for 15 touchdowns in a season'

heis=who("O.J. Simpson","Andre Ware","Archie Griffin","Baker Mayfield","Barry Sanders","Billy Sims","Bo Jackson","Bryce Young","Caleb Williams@2024","Cam Newton@2015","Carson Palmer","Charles White@1980","Charles Woodson","Chris Weinke","Danny Wuerffel","DeVonta Smith@2021","Derrick Henry","Desmond Howard","Doak Walker","Doug Flutie","Earl Campbell","Eddie George","George Rogers@1981","Gino Torretta","Herschel Walker","Jameis Winston","Jayden Daniels","Jim Plunkett","Joe Bellino","Joe Burrow","John Cappelletti","John Huarte","Kyler Murray","Lamar Jackson@2019","Marcus Allen@1985","Marcus Mariota","Mark Ingram@2012","Matt Leinart","Mike Garrett@1967","Mike Rozier","Pat Sullivan@1973","Paul Hornung","Rashaan Salaam","Reggie Bush","Ricky Williams@1999","Robert Griffin III","Roger Staubach","Ron Dayne","Sam Bradford","Steve Owens@1971","Steve Spurrier","Terry Baker","Tim Brown@1990","Tim Tebow","Tony Dorsett","Troy Smith@2008","Ty Detmer","Vinny Testaverde","Eric Crouch","Fernando Mendoza","Gary Beban","Johnny Manziel","Johnny Rodgers","Travis Hunter","Jeremiah Smith","Charlie Ward@1993","Jason White@2003","Leon Hart","Vic Janowicz","Hopalong Cassady","Les Horvath","Alan Ameche","John David Crow","Billy Cannon@1965","Johnny Lujack","Johnny Lattner","Billy Vessels","Tommy Harmon","Frankie Sinkwich","Davey O'Brien","Glenn Davis@1950","Angelo Bertelli","Bruce Smith@1945","Larry Kelley","Jay Berwanger","Clint Frank","Nile Kinnick","Doc Blanchard","Dick Kazmaier","Pete Dawkins","Ernie Davis@1961")
sbstart=who(*open(__file__.replace('football.py','sb_qbs.txt')).read().split('\n')[0].split('|'))
sbwon=who(*open(__file__.replace('football.py','sb_qbs.txt')).read().split('\n')[1].split('|'))
sbmvpqb=who("Bart Starr","Joe Namath","Len Dawson","Roger Staubach","Terry Bradshaw","Jim Plunkett","Joe Montana","Phil Simms","Doug Williams@1980","Mark Rypien","Troy Aikman","Steve Young@1994","John Elway","Kurt Warner","Tom Brady","Peyton Manning","Eli Manning","Drew Brees","Aaron Rodgers","Joe Flacco","Nick Foles","Patrick Mahomes","Jalen Hurts")
multi=who("Bart Starr","Bob Griese","Roger Staubach","Terry Bradshaw","Jim Plunkett","Joe Montana","John Elway","Troy Aikman","Tom Brady","Ben Roethlisberger","Eli Manning","Peyton Manning","Patrick Mahomes")
r2k=who("O.J. Simpson","Eric Dickerson","Barry Sanders","Terrell Davis","Jamal Lewis@2003","Chris Johnson@2015","Adrian Peterson@2012","Derrick Henry","Saquon Barkley")
td17=who("Cris Carter","Ja'Marr Chase","Bill Groman","Rob Gronkowski","Crazy Legs Hirsch","Don Hutson","Randy Moss","Carl Pickens","Jerry Rice","Davante Adams","Mark Clayton@1985","Sterling Sharpe")
y5k=who("Dan Marino","Drew Brees","Tom Brady","Matthew Stafford","Peyton Manning","Ben Roethlisberger","Patrick Mahomes","Jameis Winston","Justin Herbert")
sk20=who("Michael Strahan","T.J. Watt","Jared Allen","Mark Gastineau","Justin Houston","Chris Doleman","Reggie White@1987","Aaron Donald","Lawrence Taylor","J.J. Watt","Derrick Thomas@1995","DeMarcus Ware","Myles Garrett")
kk=who("Roger Craig","Marshall Faulk","Christian McCaffrey")
kr=who("Fulton Walker","Stanford Jennings","Andre Coleman@1995","Desmond Howard","Tim Dwight","Ron Dixon","Jermaine Lewis","Devin Hester","Jacoby Jones@2010","Percy Harvin")
wrmvp=who("Lynn Swann","Fred Biletnikoff","Jerry Rice","Deion Branch","Hines Ward","Santonio Holmes","Julian Edelman","Cooper Kupp","Desmond Howard")
osuh=who("Les Horvath","Vic Janowicz","Hopalong Cassady","Archie Griffin","Eddie George","Troy Smith@2008","Jeremiah Smith")
# Ohio State's title teams: out go players who won theirs at another school or came to Columbus later (cfbfastR rosters of 2014 and 2024), in goes Cassady (1954; the data file lacks his school)
osunat=(has(OSU,NAT,college=True)|who("Hopalong Cassady"))-who("Joe Burrow","Kendall Sheffield","Kent Graham","Mike Furrey","Anthony Schlegel","Antonio Williams@2021","Cam Calhoun")
hnon=who("Larry Kelley","Leon Hart","Johnny Rodgers","Tim Brown@1990","Desmond Howard","Charles Woodson","DeVonta Smith@2021","Travis Hunter","Jeremiah Smith")
notqb=lambda s:{i for i in s-has(QB) if P[i][2]!='QB'}
gbqb=has(QB,GB)
gbstart=who("Bart Starr","Brett Favre","Aaron Rodgers")
no1w=who("Terry Bradshaw","Jim Plunkett","John Elway","Troy Aikman","Peyton Manning","Eli Manning","Matthew Stafford")

rbmvp=who("Jim Brown","Jim Taylor@1961","Paul Hornung","Larry Brown#RB","O.J. Simpson","Walter Payton","Earl Campbell","Marcus Allen@1985","Thurman Thomas","Emmitt Smith","Barry Sanders","Terrell Davis","Marshall Faulk","Shaun Alexander","LaDainian Tomlinson","Adrian Peterson@2012")
rbopoy=who("Larry Brown#RB","O.J. Simpson","Walter Payton","Earl Campbell","Marcus Allen@1985","Eric Dickerson","Roger Craig","Thurman Thomas","Barry Sanders","Terrell Davis","Marshall Faulk","Priest Holmes","Jamal Lewis@2003","Shaun Alexander","LaDainian Tomlinson","Chris Johnson@2015","Adrian Peterson@2012","DeMarco Murray","Todd Gurley","Derrick Henry","Christian McCaffrey","Saquon Barkley")
qbmvp2=who("Johnny Unitas","Joe Montana","Steve Young@1994","Brett Favre","Kurt Warner","Peyton Manning","Tom Brady","Aaron Rodgers","Patrick Mahomes","Lamar Jackson@2019")
rec1000=who("Jerry Rice","Larry Fitzgerald","Tony Gonzalez","Jason Witten","Travis Kelce","Keenan Allen","Marvin Harrison","Cris Carter","Tim Brown@1990","Terrell Owens","Anquan Boldin","Reggie Wayne","Andre Johnson@2007","Davante Adams","Steve Smith@2005","Isaac Bruce","DeAndre Hopkins","Stefon Diggs","Hines Ward")
dpoy=who("Alan Page","Joe Greene","Dick Anderson#DB","Mel Blount","Jack Lambert","Harvey Martin","Randy Gradishar","Lee Roy Selmon","Lester Hayes","Lawrence Taylor","Doug Betters","Kenny Easley","Mike Singletary","Reggie White@1987","Keith Millard","Bruce Smith@1990","Pat Swilling","Cortez Kennedy","Rod Woodson","Deion Sanders","Bryce Paup","Dana Stubblefield","Warren Sapp","Ray Lewis","Michael Strahan","Derrick Brooks","Ed Reed","Brian Urlacher","Jason Taylor","Bob Sanders#DB","James Harrison","Charles Woodson","Troy Polamalu","Terrell Suggs","J.J. Watt","Luke Kuechly","Khalil Mack","Aaron Donald","Stephon Gilmore","T.J. Watt","Nick Bosa","Myles Garrett","Pat Surtain II")
BEARS='played for the Bears'
DR=[
 ("rb2k",[("played running back in the NFL",has(RB)),("rushed for 1,000 yards in a season",has(K1)|r2k),("ran for 15 touchdowns in a season",has(TD15)),("are a running back in the Hall of Fame",has(RB,HOF)),("won AP NFL MVP as a running back",rbmvp),("rushed for 2,000 yards in a season",r2k),("rushed for 2,000 yards and won the Super Bowl in the same season",who("Terrell Davis","Saquon Barkley"))]),
 ("sbqb",[("won a Super Bowl",has(RING)|sbwon),("started a Super Bowl at quarterback",sbstart),("won a Super Bowl as the starting quarterback",sbwon),("won Super Bowl MVP as a quarterback",sbmvpqb),("won more than one Super Bowl as the starting quarterback",multi),("won Super Bowl MVP more than once",who("Bart Starr","Terry Bradshaw","Joe Montana","Tom Brady","Eli Manning","Patrick Mahomes")),("won Super Bowl MVP with two different teams",who("Tom Brady"))]),
 ("wrtd",[("played wide receiver in the NFL",has(WR)),("had a 1,000-yard receiving season",has(W1)),("caught 100 passes in a season",has('caught 100 passes in a season')),("are a wide receiver in the Hall of Fame",has(WR,HOF)),("have 1,000 career catches",rec1000),("are top five all-time in touchdown catches",who("Jerry Rice","Randy Moss","Terrell Owens","Cris Carter","Marvin Harrison")),("caught 20 or more touchdowns in a season",who("Jerry Rice","Randy Moss"))]),
 ("heis",[("played quarterback or running back in the NFL",has(QB)|has(RB)),("were a Heisman finalist",has(FIN,college=True)|heis),("won the Heisman Trophy",heis),("won the Heisman and a Super Bowl",{i for i in heis if i in has(RING)}),("won the Heisman and are in the Pro Football Hall of Fame",{i for i in heis if i in has(HOF)}),("won the Heisman and NFL MVP",who("Paul Hornung","O.J. Simpson","Earl Campbell","Marcus Allen@1985","Barry Sanders","Cam Newton@2015","Lamar Jackson@2019")),("won the Heisman, NFL MVP and Super Bowl MVP",who("Marcus Allen@1985"))]),
 ("sack",[("played defensive line or linebacker in the NFL",has(DL)|has(LB)),("had a 10-sack season",has(SK)|sk20),("are a defensive lineman or linebacker in the Hall of Fame",has(DL,HOF)|has(LB,HOF)),("won Defensive Player of the Year",dpoy),("had a 20-sack season since sacks became official in 1982",sk20),("won Defensive Player of the Year more than once",who("Joe Greene","Lawrence Taylor","Mike Singletary","Bruce Smith@1990","Reggie White@1987","Ray Lewis","J.J. Watt","Aaron Donald","Myles Garrett")),("had two different 20-sack seasons since 1982",who("J.J. Watt"))]),
 ("no1",[("played quarterback in the NFL",has(QB)),("threw for 4,000 yards in a season",has('threw for 4,000 yards in a season')|y5k),("were a quarterback drafted No. 1 overall",has(QB,N1)),("won a Super Bowl as the starting quarterback",sbwon),("won Super Bowl MVP as a quarterback",sbmvpqb),("were a No. 1 overall pick who won a Super Bowl as the starting quarterback",no1w),("won a Super Bowl as the starting quarterback and have a dad who played quarterback in the NFL",who("Peyton Manning","Eli Manning"))]),
 ("pack",[("played for the Packers",has(GB)),("played for the Packers and have a Super Bowl ring from any team",has(GB,RING)|gbstart),("played quarterback for the Packers",gbqb|gbstart),("played for the Packers and are in the Hall of Fame",has(GB,HOF)),("won NFL MVP with the Packers",who("Don Hutson","Paul Hornung","Jim Taylor@1961","Bart Starr","Brett Favre","Aaron Rodgers")),("started a Super Bowl at quarterback for the Packers",gbstart),("won Super Bowl MVP as the Packers' quarterback",who("Bart Starr","Aaron Rodgers"))]),
 ("ret",[("played wide receiver in the NFL",has(WR)),("played for the Bears",has(BEARS)),("played wide receiver for the Bears",has(WR,BEARS)),("played for the Bears and made first-team All-Pro with any team",has(BEARS,AP)),("played for the Bears and are in the Hall of Fame",has(BEARS,HOF)),("returned a kickoff for a touchdown in the Super Bowl",kr),("returned the opening kickoff of a Super Bowl for a touchdown",who("Devin Hester"))]),
 ("p5k",[("played quarterback in the NFL",has(QB)),("threw for 4,000 yards in a season",has('threw for 4,000 yards in a season')|y5k),("threw 30 touchdown passes in a season",has('threw 30 touchdown passes in a season')|y5k),("won Super Bowl MVP as a quarterback",sbmvpqb),("won NFL MVP more than once as a quarterback",qbmvp2),("threw for 5,000 yards in a season",y5k),("threw for 5,000 yards and 50 touchdowns in the same season",who("Peyton Manning","Patrick Mahomes"))]),
 ("osu",[("went to Ohio State",has(OSU,college=True)|osuh),("won a national title at Ohio State",osunat),("went to Ohio State and won a Super Bowl",has(OSU,RING)),("went to Ohio State and made first-team All-Pro",has(OSU,AP)),("were a Heisman finalist at Ohio State",(has(OSU,FIN,college=True)|osuh)-who("Joe Burrow")),("won the Heisman at Ohio State",osuh),("won the Heisman twice",who("Archie Griffin"))]),
 ("wrmvp",[("won a Super Bowl",has(RING)),("were a wide receiver with a Super Bowl ring",has(WR,RING)),("caught 100 passes in a season",has('caught 100 passes in a season')),("are a wide receiver in the Hall of Fame",has(WR,HOF)),("have 1,000 career catches",rec1000),("won Super Bowl MVP as a wide receiver",wrmvp),("won Super Bowl MVP and led the NFL in receiving yards in any season",who("Jerry Rice","Cooper Kupp"))]),
 ("cb",[("played wide receiver or defensive back in the NFL",has(WR)|has(DB)),("were a Heisman finalist",has(FIN,college=True)|heis),("won the Heisman Trophy",heis),("won the Heisman and weren't a quarterback",notqb(heis)),("won the Heisman and a Super Bowl",{i for i in heis if i in has(RING)}),("won the Heisman without being a quarterback or a running back",hnon),("won the Heisman while playing cornerback",who("Charles Woodson","Travis Hunter"))]),
 ("dual",[("played running back in the NFL",has(RB)),("rushed for 1,000 yards in a season",has(K1)|kk),("ran for 15 touchdowns in a season",has(TD15)),("are a running back in the Hall of Fame",has(RB,HOF)),("won Offensive Player of the Year as a running back",rbopoy),("had 1,000 rushing and 1,000 receiving yards in the same season",kk),("had 1,000 rushing and 1,000 receiving yards in the same season, and won a Super Bowl at some point",who("Roger Craig","Marshall Faulk"))]),
]
print('round 1 not matched:',len(lost1),lost1[:40])
if missing: print('CHECK NAMES',*missing,sep='\n  ')
FT={i for i,c in enumerate(C) if c[0] in('honor','stat','heis','champ','pick1','natty','career')}
fame=[4*len(s&FT)+.5*((YR(p)[-1]-YR(p)[0]+1) if YR(p) else 1)+6*(p[3] or 0) for p,s in zip(P,S)]
need=set().union(*(a for _,q in DR for _,a in q))
keep=[i for i,p in enumerate(P) if i in need or not str(p[1]).startswith('College')]
keep.sort(key=lambda i:-fame[i]); new={o:n for n,o in enumerate(keep)}
bad=0
for id,q in DR:
    n=[len(a) for _,a in q]; print(id,n)
    if any(a<=b for a,b in zip(n,n[1:])): bad+=1; print('   ^^ not narrowing')
    a6,a7=q[5][1],q[6][1]
    assert a7<=a6 and 1<=len(a7)<=2,id
    if n[5]>10 or n[4]>45: print('   too broad late')
    if n[4]<30: print('   play 5:',[P[i][0] for i in q[4][1]])
    for k in range(5):
        lost=[P[i][0] for i in a7-q[k][1]]
        if lost: print('   play',k+1,'does not include',lost)
SHOW={'Crazy Legs Hirsch':'Elroy "Crazylegs" Hirsch','Hopalong Cassady':'Howard "Hopalong" Cassady','Frankie Sinkwich':'Frank Sinkwich','Tommy Harmon':'Tom Harmon'}
json.dump([[SHOW.get(P[i][0],P[i][0]),P[i][1],P[i][2]]+([P[i][5]] if len(P[i])>5 and P[i][5] else []) for i in keep],open(out+'/players.json','w'),ensure_ascii=False,separators=(',',':'))
# play answers: positions in players.json, best-known first
json.dump([{'id':id,'plays':[{'q':t,'a':sorted(new[i] for i in a)} for t,a in q]} for id,q in DR],open(out+'/drives.json','w'),ensure_ascii=False,separators=(',',':'))
for id,q in DR: print(id,'|',' / '.join(', '.join(P[keep[i]][0] for i in sorted(new[i] for i in a)[:5]) for _,a in q[3:6]))

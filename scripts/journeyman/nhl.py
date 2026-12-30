"""Hockey: NHL.com career pages. Years are seasons, as in nba.py."""
import sys
from common_jm import *
REPO,OUT,ORD=sys.argv[1:4]

from nhl_fetch import A,fame
FR={'PHX':'UTA','ARI':'UTA','WIN':'UTA','ATL':'WPG','QUE':'COL','HFD':'CAR','MNS':'DAL','AFM':'CGY','CLR':'NJD','KCS':'NJD','OAK':'CGS'}
FULL={'Chicago Blackhawks':'CHI','St. Louis Blues':'STL','Boston Bruins':'BOS','Montréal Canadiens':'MTL','Montreal Canadiens':'MTL','Vancouver Canucks':'VAN','Washington Capitals':'WSH','Phoenix Coyotes':'UTA','Arizona Coyotes':'UTA','New Jersey Devils':'NJD','Mighty Ducks of Anaheim':'ANA','Anaheim Ducks':'ANA','Calgary Flames':'CGY','Philadelphia Flyers':'PHI','Vegas Golden Knights':'VGK','Carolina Hurricanes':'CAR','Hartford Whalers':'CAR','New York Islanders':'NYI','Winnipeg Jets':'WPG','Winnipeg Jets (1979)':'UTA','Los Angeles Kings':'LAK','Seattle Kraken':'SEA','Tampa Bay Lightning':'TBL','Toronto Maple Leafs':'TOR','Edmonton Oilers':'EDM','Minnesota North Stars':'DAL','Dallas Stars':'DAL','Florida Panthers':'FLA','Pittsburgh Penguins':'PIT','Nashville Predators':'NSH','New York Rangers':'NYR','Detroit Red Wings':'DET','Buffalo Sabres':'BUF','Ottawa Senators':'OTT','San Jose Sharks':'SJS','Atlanta Thrashers':'WPG','Utah Hockey Club':'UTA','Utah Mammoth':'UTA','Minnesota Wild':'MIN','Quebec Nordiques':'COL','Colorado Avalanche':'COL','Columbus Blue Jackets':'CBJ','Atlanta Flames':'CGY','Colorado Rockies':'NJD','Kansas City Scouts':'NJD','California Golden Seals':'CGS','Oakland Seals':'CGS','Cleveland Barons':'CLE'}
NICK={**{re.sub(r'^(St\. Louis|New Jersey|New York|Los Angeles|Tampa Bay|San Jose|\S+) ','',k):v for k,v in FULL.items() if 'Anaheim' not in k and 'Utah' not in k and '1979' not in k},'Ducks':'ANA','Utah Mammoth':'UTA','Coyotes':'UTA','Rockies':'NJD','Scouts':'NJD','Golden Seals':'CGS','Seals':'CGS'}
def key(k,b):
    if k=='NJD' and b<=1982:return 'CLR' if b>1976 else 'KCS'
    if k=='UTA':return 'WIN' if b<=1996 else 'ARI' if b<=2024 else 'UTA'
    return {'WPG':'ATL','COL':'QUE','CAR':'HFD','DAL':'MNS'}[k] if k in('WPG','COL','CAR','DAL') and b<={'WPG':2011,'COL':1995,'CAR':1997,'DAL':1993}[k] else k
POS={'L':'Left wing','R':'Right wing','C':'Center','D':'Defense','G':'Goalie'}
S=Site(REPO,'hockey');every={};ans={};why=collections.Counter()
for i,(n,c,s,_) in A.items():
    if min(q[0] for q in s)<1971:continue
    f=f'/tmp/journeyman/nhlp/{i}.json';name=n[0];now=None
    if os.path.exists(f):
        j=json.load(open(f));rows=[x for x in j['seasonTotals'] if x['leagueAbbrev']=='NHL' and x['gameTypeId']==2 and x.get('gamesPlayed',1)>0]
        rows=sorted(rows,key=lambda x:(x['season'],x['sequence']));bad=[x['teamName']['default'] for x in rows if x['teamName']['default'] not in FULL]
        if bad:print('unknown team',bad);continue
        st=[(FULL[x['teamName']['default']],x['season']//10000,x['season']%10000,0) for x in rows]
        if j.get('isActive'):now=j.get('currentTeamAbbrev')
        raw=[x['teamName']['default'] for x in rows]
    else:st=[('UTA' if t=='WIN' else FR.get(t,t),y,y+1,0) for y,t,_ in sorted(s)];raw=[]
    st=merge(st)
    if not st:continue
    cur=st[-1][2]==2027 and now==st[-1][0]
    pa=text([(key(k,b),a,'now' if cur and q==len(st)-1 else b,0) for q,(k,a,b,_) in enumerate(st)])
    hit=S.find(name,lambda p:abs(year0(p)-st[0][1])<=1);t=lambda x:S.tags(hit[1],x) if hit else []
    v=fame(i)+8*bool(t('champ'))-3*max(0,1986-st[0][1]);every[i]=(v,name,POS[n[1]],pa,None)
    if len(st)<2 or not raw or v<40:continue
    if not hit:why['not in site']+=1;continue
    have={NICK[x[15:]] for x in t('team') if x[15:] in NICK};mine={x[0] for x in st}
    if 'Winnipeg Jets (1979)' in raw:
        mine|={'WPG'}
        if not any('Coyotes' in x or 'Utah' in x for x in raw):mine.discard('UTA');have.discard('UTA')
    if have!=mine:why['teams differ']+=1;(v>150 and print('  differs',name,sorted(have^mine)));continue
    if now and now!=st[-1][0]:why['new team, no game yet']+=1;continue
    b=t('bprov') or t('bplace');y=t('born')
    if b or y:ans[i]='Born in: '+b[0][12:] if b else 'Born: '+y[0][-4:]
print(why);finish('hockey',every,ans,OUT,ORD,(70,120,180,250))

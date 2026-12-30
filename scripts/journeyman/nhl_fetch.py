"""NHL.com (api-web.nhle.com): every team's season from 1970-71 on, then the career page of the 2,000 best-known players who changed teams.
Delete /tmp/journeyman/nhl/*<this season>.json and /tmp/journeyman/nhlp first for a fresh season. Imported by nhl.py."""
import json,glob,re,collections,urllib.request,concurrent.futures as cf,os,time,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../../scripts/verify');from src import norm
T={'COL':1995,'QUE':1979,'CHI':0,'CBJ':2000,'STL':0,'BOS':0,'MTL':0,'VAN':0,'WSH':1974,'PHX':1996,'ARI':2014,'NJD':1982,'ANA':1993,'CGY':1980,'PHI':0,'VGK':2017,'CAR':1997,'HFD':1979,'NYI':1972,'WIN':1979,'WPG':2011,'LAK':0,'SEA':2021,'TBL':1992,'TOR':0,'EDM':1979,'MNS':0,'FLA':1993,'PIT':0,'NSH':1998,'NYR':0,'DET':0,'BUF':0,'OTT':1992,'SJS':1991,'DAL':1993,'ATL':1999,'UTA':2024,'MIN':2000,'AFM':1972,'CLR':1976,'KCS':1974,'CGS':1970,'OAK':1970,'CLE':1976}
E={'QUE':1994,'PHX':2013,'ARI':2023,'HFD':1996,'WIN':1995,'MNS':1992,'ATL':2010,'AFM':1979,'CLR':1981,'KCS':1975,'CGS':1975,'OAK':1975,'CLE':1977};SEASON=2026
def get(u,f):
    if os.path.exists(f):return
    for k in range(5):
        try:
            d=urllib.request.urlopen(urllib.request.Request('https://api-web.nhle.com/v1/'+u,headers={'User-Agent':'Mozilla/5.0 (trivia data)'}),timeout=30).read();open(f,'wb').write(d);return
        except urllib.error.HTTPError as e:
            if e.code==404:return
            time.sleep(3*(k+1))
        except Exception:time.sleep(3*(k+1))
    print('fail',u)
os.makedirs('/tmp/journeyman/nhl',exist_ok=True)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(8) as x:list(x.map(lambda a:get(f'club-stats/{a[0]}/{a[1]}{a[1]+1}/2',f'/tmp/journeyman/nhl/{a[0]}{a[1]}.json'),[(c,y) for c,s in T.items() for y in range(max(1970,s),E.get(c,SEASON)+1) if y!=2004]))
D=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../../data/hockey.json'));C=D['cats'];site=collections.defaultdict(list)
for p in D['players']:site[norm(p[0])].append(p)
A=collections.defaultdict(lambda:[None,collections.Counter(),[],0])
for f in glob.glob('/tmp/journeyman/nhl/*.json'):
    c,y=re.search(r'/([A-Z]+)(\d+)\.json',f).groups();j=json.load(open(f))
    for k in('skaters','goalies'):
        for r in j[k]:
            a=A[r['playerId']];a[0]=(r['firstName']['default']+' '+r['lastName']['default'],r.get('positionCode','G'));a[2].append((int(y),c,r['gamesPlayed']))
            for q in('goals','assists','wins','gamesPlayed'):a[1][q]+=r.get(q) or 0
def fame(i):
    n,c,s,_=A[i];x=c
    return (x['wins']/3.2 if n[1]=='G' else x['goals']/3.5+x['assists']/6*(1.35 if n[1]=='D' else 1)+x['gamesPlayed']/40)+(12 if max(q[0] for q in s)>=2017 else 0)
cand=sorted((i for i in A if min(q[0] for q in A[i][2])>=1971 and len({q[1] for q in A[i][2]})>1),key=fame,reverse=True)[:2000]
os.makedirs('/tmp/journeyman/nhlp',exist_ok=True)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(8) as x:list(x.map(lambda i:get(f'player/{i}/landing',f'/tmp/journeyman/nhlp/{i}.json'),cand))
    print('done',len(os.listdir('/tmp/journeyman/nhlp')))

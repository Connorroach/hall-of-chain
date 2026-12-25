# Heisman winners on the right same-name player (nfl.py tags by name only). Re-run after a football rebuild: python3 scripts/verify/fixes/2026-12-24-heisman.py --write
import json,re,sys,collections
sys.path.insert(0,'scripts/verify'); from src import norm
W="""1935 Jay Berwanger|1936 Larry Kelley|1937 Clint Frank|1938 Davey O'Brien|1939 Nile Kinnick|1940 Tom Harmon|1941 Bruce Smith|1942 Frank Sinkwich|1943 Angelo Bertelli|1944 Les Horvath|1945 Doc Blanchard|1946 Glenn Davis|1947 Johnny Lujack|1948 Doak Walker|1949 Leon Hart|1950 Vic Janowicz|1951 Dick Kazmaier|1952 Billy Vessels|1953 Johnny Lattner|1954 Alan Ameche|1955 Howard Cassady/Hopalong Cassady|1956 Paul Hornung|1957 John David Crow|1958 Pete Dawkins|1959 Billy Cannon|1960 Joe Bellino|1961 Ernie Davis|1962 Terry Baker|1963 Roger Staubach|1964 John Huarte|1965 Mike Garrett|1966 Steve Spurrier|1967 Gary Beban|1968 O.J. Simpson|1969 Steve Owens|1970 Jim Plunkett|1971 Pat Sullivan|1972 Johnny Rodgers|1973 John Cappelletti|1975 Archie Griffin|1976 Tony Dorsett|1977 Earl Campbell|1978 Billy Sims|1979 Charles White|1980 George Rogers|1981 Marcus Allen|1982 Herschel Walker|1983 Mike Rozier|1984 Doug Flutie|1985 Bo Jackson|1986 Vinny Testaverde|1987 Tim Brown|1988 Barry Sanders|1989 Andre Ware|1990 Ty Detmer|1991 Desmond Howard|1992 Gino Torretta|1993 Charlie Ward|1994 Rashaan Salaam|1995 Eddie George|1996 Danny Wuerffel|1997 Charles Woodson|1998 Ricky Williams|1999 Ron Dayne|2000 Chris Weinke|2001 Eric Crouch|2002 Carson Palmer|2003 Jason White|2004 Matt Leinart|2005 Reggie Bush|2006 Troy Smith|2007 Tim Tebow|2008 Sam Bradford|2009 Mark Ingram|2010 Cam Newton|2011 Robert Griffin III|2012 Johnny Manziel|2013 Jameis Winston|2014 Marcus Mariota|2015 Derrick Henry|2016 Lamar Jackson|2017 Baker Mayfield|2018 Kyler Murray|2019 Joe Burrow|2020 DeVonta Smith|2021 Bryce Young|2022 Caleb Williams|2023 Jayden Daniels|2024 Travis Hunter|2025 Fernando Mendoza|2026 Jeremiah Smith""".split('|')
d=json.load(open('data/football.json'));C=d['cats'];P=d['players']
WIN=[i for i,c in enumerate(C) if c[1]=='won the Heisman Trophy'][0]
names=lambda p:[p[0]]+([a for a in p[5].split(' / ') if a] if len(p)>5 and isinstance(p[5],str) else [])
by=collections.defaultdict(list)
for i,p in enumerate(P):
    for n in names(p): by[norm(n)].append(i)
def start(p):
    if str(p[1]).startswith('College'): return 9999
    m=re.findall(r'\d{4}',str(p[1])); return int(m[0]) if m else None
right=set();report=[]
for w in W:
    y=int(w[:4]); ns=w[5:].split('/')
    cand=sorted({i for n in ns for i in by.get(norm(n),[])})
    best=None
    for i in cand:
        s=start(P[i])
        if s==9999 and y==2026 and P[i][2]=='WR': best=i
        elif s and y+1<=s<=y+7 and (best is None or s<start(P[best])): best=i
    if best is not None: right.add(best)
    else: report.append(('not in data',w))
before={i for i,p in enumerate(P) if WIN in p[4]}
for i in before-right: P[i][4].remove(WIN); report.append(('removed',P[i][0],P[i][1],P[i][2]))
for i in right-before: P[i][4].append(WIN); report.append(('added',P[i][0],P[i][1],P[i][2]))
for r in report: print(*r)
if '--write' in sys.argv: open('data/football.json','w').write(json.dumps(d,separators=(',',':'),ensure_ascii=False))

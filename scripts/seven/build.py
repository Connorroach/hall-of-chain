#!/usr/bin/env python3
"""Builds the 7-question games (Seven Straight, /seven-straight) into data/seven/<subject>.json from data/<subject>.json.
Usage (from the repo root): python3 scripts/seven/build.py [subject ...]     (no subject = all of them)
Each round is 7 questions, broad to narrow. Questions 1-5 mostly use the category texts of the data file, 6 and 7 are short
hand lists checked against the sources in README.md. Question 7 has one or two answers, all of them also right for question 6."""
import json,sys,os,re,collections,subprocess,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); OUT=ROOT+'/data/seven'
os.makedirs(OUT,exist_ok=True)

def one(q):
    "'were a rapper' -> 'was a rapper': rounds are written in the plural, the page asks 'Name a player who was ...'"
    B={'were':'was','are':'is','have':'has','live':'lives','eat':'eats','share':'shares','use':'uses','play':'plays'}
    q=re.sub(r'^(were|are|have|live|eat|play|share|use) ',lambda m:B[m[1]]+' ',q); q=re.sub(r'\b(and) (were|are|have|live) ',lambda m:'and '+B[m[2]]+' ',q)
    return q.replace("weren't","wasn't").replace(', were ',', was ')

class Sub:
    def __init__(s,name):
        s.name=name; d=json.load(open(f'{ROOT}/data/{name}.json')); s.P=d['players']; s.rounds=[]; s.problems=[]
        s.S=[set(p[4]) for p in s.P]; s.T=collections.defaultdict(set)
        for i,c in enumerate(d['cats']): s.T[c[1]].add(i)
        s.by=collections.defaultdict(list)
        for i,p in enumerate(s.P): s.by[p[0]].append(i)
        s.drop=set()
    def has(s,*texts):
        for t in texts: assert t in s.T,(s.name,t)
        return {i for i,x in enumerate(s.S) if i not in s.drop and all(x&s.T[t] for t in texts)}
    def who(s,*names):
        "'Name', or 'Name@text' where text is part of the name's details (years, position, director)"
        r=set()
        for n in names:
            nm,_,h=n.partition('@'); c=[i for i in s.by.get(nm,[]) if i not in s.drop and h in f'{s.P[i][1]} {s.P[i][2]}']
            if len(c)!=1: s.problems.append(('name',n,[s.P[i][:3] for i in c]))
            r|=set(c[:1])
        return r
    def add(s,id,*plays): s.rounds.append((id,plays))
    def write(s):
        bad=0
        for id,q in s.rounds:
            n=[len(a) for _,a in q]; print(f'{s.name:10} {id:9}',n)
            assert len(q)==7,id
            if any(a<=b for a,b in zip(n,n[1:])): s.problems.append((id,'not narrowing',n))
            if not(q[6][1]<=q[5][1] and 1<=n[6]<=2): s.problems.append((id,'last play',n))
            if n[5]>10: s.problems.append((id,'play 6 too broad',n))
            for t,a in q[4:]:
                if len(a)<=32: print('     ',t,'|',', '.join(sorted(s.P[i][0] for i in a)))
        keep=[i for i in range(len(s.P)) if i not in s.drop]
        keep.sort(key=lambda i:(-(s.P[i][3] or 0),-len(s.S[i]))); new={o:k for k,o in enumerate(keep)}
        rows=[]
        for i in keep:
            p=s.P[i]; r=[p[0],str(p[1]),'' if s.name=='music' else str(p[2])]  # no song titles next to artists (Connor 2026-12-25)
            if len(p)>5 and p[5]: r.append(p[5])
            rows.append(r)
        json.dump({'players':rows,'rounds':[{'id':id,'plays':[{'q':one(t),'a':sorted(new[i] for i in a)} for t,a in q]} for id,q in s.rounds]},
                  open(f'{OUT}/{s.name}.json','w'),ensure_ascii=False,separators=(',',':'))
        for p in s.problems: print('  CHECK',s.name,*p)

def football():
    # the football rounds have their own, older builder
    with tempfile.TemporaryDirectory() as t:
        r=subprocess.run([sys.executable,HERE+'/football.py',ROOT+'/data/football.json',t],capture_output=True,text=True); 
        if r.returncode: sys.exit(r.stderr)
        print('\n'.join(l for l in r.stdout.split('\n') if 'CHECK' in l or '^^' in l))
        P=json.load(open(t+'/players.json')); D=json.load(open(t+'/drives.json'))
    for r in D:
        for q in r['plays']: q['q']=one(q['q'])
    json.dump({'players':P,'rounds':D},open(OUT+'/football.json','w'),ensure_ascii=False,separators=(',',':')); print('football  ',len(D),'rounds')

def basketball():
    s=Sub('basketball'); h,w=s.has,s.who
    nba={i for i,p in enumerate(s.P) if re.match(r'\d{4}',str(p[1]))}  # the data file also has college players, listed by school ('Ohio State 2010–2014')
    s.add('boards',('played center in the NBA',h('played center')&nba),('averaged 10 rebounds in a season',h('averaged 10+ rebounds in a season')),
      ('are in the Hall of Fame',h('is in the Hall of Fame')),('grabbed 10,000 career rebounds',h('grabbed 10,000+ career rebounds')),('won MVP',h('won MVP')),
      ('averaged 20 rebounds in a season',w('Wilt Chamberlain','Bill Russell','Bob Pettit','Jerry Lucas','Nate Thurmond')),
      ('averaged 50 points in a season',w('Wilt Chamberlain')))
    f3=w('Michael Jordan','LeBron James','Magic Johnson',"Shaquille O'Neal",'Tim Duncan')
    s.add('fmvp',('were an NBA All-Star',h('was an All-Star')),('averaged 20 points in a season',h('averaged 20+ points in a season')),('made an All-NBA team',h('made an All-NBA team')),
      ('made All-NBA First Team',h('made All-NBA First Team')),('won MVP',h('won MVP')),('won Finals MVP three or more times',f3),('won Finals MVP with three different teams',w('LeBron James')))
    s.add('dimes',('played guard in the NBA',h('played guard')&nba),('averaged 7 assists in a season',h('averaged 7+ assists in a season')),('averaged 2 steals in a season',h('averaged 2+ steals in a season')),
      ('had 5,000 career assists',h('had 5,000+ career assists')),('averaged 10 assists in a season',h('averaged 10+ assists in a season')),
      ('had 10,000 career assists',w('John Stockton','Chris Paul','LeBron James','Jason Kidd','Russell Westbrook','Steve Nash','Mark Jackson@G','Magic Johnson')),
      ('averaged 14 assists in a season',w('John Stockton')))
    hs1=w('Kwame Brown','LeBron James','Dwight Howard')
    s.add('preps',('made an All-Rookie team',h('made an All-Rookie team')),('were a top-5 pick',h('was a top-5 pick')),('won Rookie of the Year',h('won Rookie of the Year')),
      ('were a No. 1 overall pick',h('was a No. 1 overall pick')),('went straight from high school to the NBA',h('went straight from high school to the NBA')),
      ('went No. 1 overall straight out of high school',hs1),('went No. 1 out of high school and won an NBA title',w('LeBron James','Dwight Howard')))
    s.write()

def baseball():
    s=Sub('baseball'); h,w=s.has,s.who
    s.add('sixty',('played outfield in the majors',h('played outfield')),('hit 300 career home runs',h('hit 300+ career home runs')),('hit 40 home runs in a season',h('hit 40+ home runs in a season')),
      ('hit 50 home runs in a season',h('hit 50+ home runs in a season')),('hit 500 career home runs',h('hit 500+ career home runs')),
      ('hit 60 home runs in a season',w('Babe Ruth','Roger Maris','Mark McGwire','Sammy Sosa','Barry Bonds','Aaron Judge','Cal Raleigh')),('hit 60 home runs in a season more than once',w('Mark McGwire','Sammy Sosa')))
    pit=[t for t in s.T if t=='pitched' or t=='was a pitcher' or t=='pitched in the majors']; 
    W=[t for t in s.T if re.search(r'^(won|had|struck).*(20|200|300)',t) and 'World' not in t]
    print(pit,W)
    s.add('cyyoung',('pitched in the majors',h(pit[0]) if pit else set()),('won 20 games in a season',h(next(t for t in W if re.search(r'\b20\+? ',t)))),('won 200 career games',h(next(t for t in W if '200' in t and 'hit' not in t))),
      ('won a Cy Young Award',h('won a Cy Young Award')),('struck out 300 batters in a season',h(next(t for t in W if '300' in t and ('strik' in t or 'struck' in t)))),
      ('won four or more Cy Young Awards',w('Roger Clemens','Randy Johnson@P','Greg Maddux','Steve Carlton')),('won a Cy Young Award with four different teams',w('Roger Clemens')))
    s.add('four00',('played outfield in the majors',h('played outfield')),('had 2,000 career hits',h('had 2,000+ career hits')),('had 200 hits in a season',h('had 200+ hits in a season')),
      ('hit .350 in a season',h('hit .350 or better in a season')),('had 3,000 career hits',h('had 3,000+ career hits')),
      ('hit .400 in an American or National League season since 1900',w('Nap Lajoie','Ty Cobb','Shoeless Joe Jackson','George Sisler','Rogers Hornsby','Harry Heilmann','Bill Terry','Ted Williams')),
      ('hit .400 three times since 1900',w('Ty Cobb','Rogers Hornsby')))
    s.add('forty',('were an All-Star',h('was an All-Star')),('won a Gold Glove',h('won a Gold Glove')),('stole 50 bases in a season',h('stole 50+ bases in a season')),('won an MVP award',h('won an MVP award')),
      ('stole 500 career bases',h('stole 500+ career bases')),('had 40 homers and 40 steals in the same season',w('Jose Canseco','Barry Bonds','Alex Rodriguez','Alfonso Soriano','Ronald Acuña','Shohei Ohtani','Pete Crow-Armstrong')),
      ('had 50 homers and 50 steals in the same season',w('Shohei Ohtani')))
    s.write()

def hockey():
    s=Sub('hockey'); h,w=s.has,s.who
    hart=w("Wayne Gretzky","Gordie Howe","Eddie Shore","Howie Morenz","Bobby Orr","Bobby Clarke","Mario Lemieux","Alex Ovechkin","Connor McDavid","Nels Stewart","Bill Cowley","Jean Beliveau","Bobby Hull","Stan Mikita","Phil Esposito","Guy Lafleur","Mark Messier","Dominik Hasek","Sidney Crosby","Nikita Kucherov","Frank Nighbor","Billy Burch","Herb Gardiner","Roy Worters","Aurel Joliat","Babe Siebert","Toe Blake","Ebbie Goodfellow","Tom Anderson","Babe Pratt","Elmer Lach","Max Bentley","Maurice Richard","Buddy O'Connor","Sid Abel","Chuck Rayner","Milt Schmidt","Al Rollins","Ted Kennedy","Andy Bathgate","Bernie Geoffrion","Jacques Plante","Bryan Trottier","Brett Hull","Sergei Fedorov","Eric Lindros","Jaromir Jagr","Chris Pronger","Joe Sakic","Jose Theodore","Peter Forsberg","Martin St. Louis","Joe Thornton","Henrik Sedin","Corey Perry","Evgeni Malkin","Carey Price","Patrick Kane","Taylor Hall@2026","Leon Draisaitl","Auston Matthews","Nathan MacKinnon","Connor Hellebuyck")
    norris=w("Bobby Orr","Doug Harvey","Nicklas Lidstrom","Ray Bourque","Pierre Pilote","Denis Potvin","Paul Coffey","Chris Chelios","Erik Karlsson","Larry Robinson","Rod Langway","Brian Leetch","Duncan Keith","Cale Makar","Red Kelly","Tom Johnson","Jacques Laperriere","Harry Howell","Randy Carlyle","Doug Wilson","Rob Blake","Al Macinnis","Chris Pronger","Scott Niedermayer","Zdeno Chara","P.K. Subban","Drew Doughty","Brent Burns","Victor Hedman","Mark Giordano","Roman Josi","Adam Fox","Quinn Hughes","Zach Werenski")
    vez=w("Dominik Hasek","Martin Brodeur","Patrick Roy","Connor Hellebuyck","Ed Belfour","Tim Thomas","Sergei Bobrovsky","Billy Smith@G","Pete Peeters","Tom Barrasso","Pelle Lindbergh","John Vanbiesbrouck","Ron Hextall","Grant Fuhr","Jim Carey","Olie Kolzig","Jose Theodore","Miikka Kiprusoff","Ryan Miller","Henrik Lundqvist","Tuukka Rask","Carey Price","Braden Holtby","Pekka Rinne","Andrei Vasilevskiy","Marc-Andre Fleury","Igor Shesterkin","Linus Ullmark")
    csg=w("Patrick Roy","Bernie Parent","Roger Crozier","Glenn Hall","Ken Dryden","Billy Smith@G","Ron Hextall","Bill Ranford","Mike Vernon","Jean-Sebastien Giguere","Cam Ward","Tim Thomas","Jonathan Quick","Andrei Vasilevskiy")
    csm=csg|w("Bobby Orr","Wayne Gretzky","Mario Lemieux","Sidney Crosby","Jean Beliveau","Dave Keon","Serge Savard","Yvan Cournoyer","Reggie Leach","Guy Lafleur","Larry Robinson","Bob Gainey","Bryan Trottier","Butch Goring","Mike Bossy","Mark Messier","Al Macinnis","Brian Leetch","Claude Lemieux","Joe Sakic","Steve Yzerman","Joe Nieuwendyk","Scott Stevens","Nicklas Lidstrom","Brad Richards","Scott Niedermayer","Henrik Zetterberg","Evgeni Malkin","Jonathan Toews","Patrick Kane","Justin Williams","Duncan Keith","Alex Ovechkin","Ryan O'Reilly","Victor Hedman","Cale Makar","Jonathan Marchessault","Connor McDavid","Sam Bennett","Jordan Staal")
    g500=w("Alex Ovechkin","Wayne Gretzky","Gordie Howe","Jaromir Jagr","Brett Hull","Marcel Dionne","Phil Esposito","Mike Gartner","Mark Messier","Steve Yzerman","Mario Lemieux","Teemu Selanne","Luc Robitaille","Brendan Shanahan","Sidney Crosby","Dave Andreychuk","Joe Sakic","Jarome Iginla","Steven Stamkos","Bobby Hull","Dino Ciccarelli","Jari Kurri","Mark Recchi","Mike Bossy","Patrick Marleau","Joe Nieuwendyk","Mats Sundin","Mike Modano","Guy Lafleur","Johnny Bucyk","Ron Francis","Michel Goulet","Maurice Richard","Stan Mikita","Keith Tkachuk","Frank Mahovlich","Evgeni Malkin","Marian Hossa","John Tavares","Bryan Trottier","Pat Verbeek","Dale Hawerchuk","Pierre Turgeon","Jeremy Roenick","Gilbert Perreault","Patrick Kane","Jean Beliveau","Peter Bondra","Joe Mullen","Lanny Mcdonald")
    no1=w("Garry Monahan","Michel Plasse","Rejean Houle","Gilbert Perreault","Guy Lafleur","Billy Harris@1972","Denis Potvin","Greg Joly","Mel Bridgman","Rick Green","Dale McCourt","Bobby Smith","Rob Ramage","Doug Wickenheiser","Dale Hawerchuk","Gord Kluzak","Brian Lawton","Mario Lemieux","Wendel Clark","Joe Murphy","Pierre Turgeon","Mike Modano","Mats Sundin","Owen Nolan","Eric Lindros","Roman Hamrlik","Alexandre Daigle","Ed Jovanovski","Bryan Berard","Chris Phillips","Joe Thornton","Vincent Lecavalier","Patrik Stefan","Rick DiPietro","Ilya Kovalchuk","Rick Nash","Marc-Andre Fleury","Alex Ovechkin","Sidney Crosby","Erik Johnson","Patrick Kane","Steven Stamkos","John Tavares","Taylor Hall@2026","Ryan Nugent-Hopkins","Nail Yakupov","Nathan MacKinnon","Aaron Ekblad","Connor McDavid","Auston Matthews","Nico Hischier","Rasmus Dahlin","Jack Hughes@2026","Alexis Lafrenière","Owen Power","Juraj Slafkovský","Connor Bedard","Macklin Celebrini","Matthew Schaefer","Gavin McKenna","Barry Gibbs")
    goalie={i for i,p in enumerate(s.P) if p[2]=='G'}
    s.add('snipers',('played center in the NHL',h('played center')),('debuted in the NHL as a teenager',h('debuted as a teenager')),('played in three different decades',h('played in 3 different decades')),
      ('won the Hart Trophy as league MVP',hart),('scored 500 career goals',g500),('scored 70 goals in a season',w("Phil Esposito","Jari Kurri","Wayne Gretzky","Mario Lemieux","Brett Hull","Bernie Nicholls","Alexander Mogilny","Teemu Selanne")),
      ('had 200 points in a season',w('Wayne Gretzky')))
    s.add('blueline',('played defense in the NHL',h('played defense')),('won the Stanley Cup',h('won the Stanley Cup')),('played 15 or more seasons',h('played 15 or more seasons')),
      ('won playoff MVP (the Conn Smythe Trophy)',csm),('won the Norris Trophy as best defenseman',norris),('won three or more Norris Trophies',w("Bobby Orr","Doug Harvey","Nicklas Lidstrom","Ray Bourque","Pierre Pilote","Denis Potvin","Paul Coffey","Chris Chelios","Erik Karlsson")),
      ('led the whole NHL in points as a defenseman',w('Bobby Orr')))
    s.add('goalies',('played goalie in the NHL',goalie),('won the Stanley Cup as a goalie',goalie&h('won the Stanley Cup')),('are a goalie who catches with the right hand',h('is a goalie who catches right')),
      ('won the Vezina Trophy in 1982 or later',vez),('won playoff MVP (the Conn Smythe Trophy) as a goalie',csg),('won 500 games as a goalie',w('Martin Brodeur','Patrick Roy','Marc-Andre Fleury')),
      ('won playoff MVP three times',w('Patrick Roy')))
    s.add('russia',('debuted in the NHL as a teenager',h('debuted as a teenager')),('were born in Sweden',h('was born in Sweden')),('were born in Russia',h('was born in Russia')),
      ('were a No. 1 overall pick',no1),('scored 500 career goals',g500),('won league MVP (the Hart Trophy) and were born in Russia',w('Sergei Fedorov','Alex Ovechkin','Evgeni Malkin','Nikita Kucherov')),
      ('scored 900 career goals',w('Alex Ovechkin')))
    s.write()

def soccer():
    s=Sub('soccer'); h,w=s.has,s.who
    ballon=h('won the Ballon d’Or'); boot=h('won the Premier League Golden Boot')
    s.add('hattrick',('scored a goal at a World Cup',h('scored a goal at a World Cup')),('won the World Cup',h('won the World Cup')),('scored 5 or more World Cup goals',h('scored 5 or more World Cup goals')),
      ('scored a hat trick at a World Cup',h('scored a hat trick at a World Cup')),('won the World Cup Golden Boot',h('won the World Cup Golden Boot (top scorer)')),
      ('scored a hat trick in a World Cup final',w('Geoff Hurst','Kylian Mbappé','Carli Lloyd')),('scored a hat trick in a World Cup final and lost',w('Kylian Mbappé')))
    s.add('ballon',('won the Champions League or European Cup',h('won the Champions League (or European Cup)')),('won the World Cup',h('won the World Cup')),('scored 5 or more World Cup goals',h('scored 5 or more World Cup goals')),
      ('were the top scorer in La Liga',h('was La Liga’s top scorer (Pichichi)')),('won the Ballon d’Or',ballon),
      ('won the Ballon d’Or three or more times',w('Lionel Messi','Cristiano Ronaldo','Johan Cruyff','Michel Platini','Marco van Basten','Aitana Bonmatí','Alexia Putellas')),
      ('have won the Ballon d’Or and scored 100 goals for their country',w('Lionel Messi','Cristiano Ronaldo')))
    s.add('boot',('played in the Premier League',h('played in the Premier League')),('played for the England national team',h('played for the England national team')),('played for Manchester United',h('played for Manchester United')),
      ('played for both Arsenal and Chelsea',h('played for both Arsenal and Chelsea')),('won the Premier League Golden Boot',boot),
      ('won the Premier League Golden Boot three or more times',w('Thierry Henry','Mohamed Salah','Alan Shearer','Harry Kane','Erling Haaland')),('scored 250 Premier League goals',w('Alan Shearer')))
    usa=next(t for t in s.T if re.search(r'^played for the (United States|USA?|U\.S\.).*national team',t)); mas=next(t for t in s.T if 'MLS All-Star' in t)
    s.add('mls',('played in MLS',h('played in MLS')),('played for the United States national team',h(usa)),('were an MLS All-Star',h(mas)),('played in both the Premier League and MLS',h('played in both the Premier League and MLS')),
      ('won MLS MVP',h('won the MLS MVP award')),('won the Ballon d’Or and played in MLS',w('Lionel Messi','Kaká@1982','Lothar Matthäus','Hristo Stoichkov')),('won MLS MVP and the Ballon d’Or',w('Lionel Messi')))
    s.write()

def golf():
    s=Sub('golf'); h,w=s.has,s.who
    slam=h('won all four majors (career Grand Slam)')
    s.add('jacket',('won a major championship',h('won a major championship')),('won the U.S. Open',h('won the U.S. Open')),('won the Masters',h('won the Masters')),('won 3 or more majors',h('won 3 or more majors')),
      ('won 20 or more PGA Tour events',h('won 20 or more PGA Tour events')),('won all four majors in their career',slam),('won the Masters five or more times',w('Jack Nicklaus','Tiger Woods')))
    s.add('fedex',('won a PGA Tour event in 2012 or later',h('won a PGA Tour event in 2012 or later')),('played in the Ryder Cup for Europe',h('played in the Ryder Cup for Europe')),('have played in LIV Golf',h('has played in LIV Golf')),
      ('won the Players Championship',h('won the Players Championship')),('won the FedEx Cup',h('won the FedEx Cup')),('won the FedEx Cup more than once',w('Tiger Woods','Rory McIlroy','Scottie Scheffler')),
      ('won the FedEx Cup three times',w('Rory McIlroy')))
    s.add('lefty',('played in the Ryder Cup for the United States',h('played in the Ryder Cup for the United States')),('won the U.S. Open',h('won the U.S. Open')),('won the Masters',h('won the Masters')),
      ('won a major in the 2010s',h('won a major in the 2010s')),('play left-handed',h('plays left-handed')),('won a major playing left-handed',w('Bob Charles','Phil Mickelson','Mike Weir','Bubba Watson','Brian Harman')),
      ('won the Masters more than once playing left-handed',w('Phil Mickelson','Bubba Watson')))
    print('lefty majors in data:',[s.P[i][0] for i in h('plays left-handed','won a major championship')],'medal+masters:',[s.P[i][0] for i in h('won an Olympic medal in golf','won the Masters')],'fedex+europe',[s.P[i][0] for i in h('won the FedEx Cup','played in the Ryder Cup for Europe')])
    s.add('medal',('played in the Ryder Cup for Europe',h('played in the Ryder Cup for Europe')),('won the Open Championship (British Open)',h('won the Open Championship (British Open)')),('won the Players Championship',h('won the Players Championship')),
      ('won a major in the 2010s',h('won a major in the 2010s')),('have been ranked No. 1 in the world',h('has been ranked world No. 1')),('won an Olympic medal in men’s golf in 2016 or later',h('won an Olympic medal in golf')),
      ('won an Olympic medal and the Masters',w('Scottie Scheffler','Hideki Matsuyama')))
    s.write()

def heroes():
    s=Sub('heroes'); h,w=s.has,s.who
    s.add('claws',('are a Marvel character',h('is a Marvel character')),('are a mutant',h('is a mutant')),('have been one of the X-Men',h('has been one of the X-Men')),('have appeared in an X-Men or Deadpool movie',h('has appeared in an X-Men or Deadpool movie')),
      ('have been a member of X-Force',h('has been a member of X-Force')|w('Wolverine','X-23')),('are known for a healing factor',h('has a healing factor')),('were played by Hugh Jackman',w('Wolverine')))
    s.add('six',('have appeared in the Marvel Cinematic Universe',h('has appeared in the Marvel Cinematic Universe')),('can fly',h(next(t for t in s.T if re.search('fl(y|ies)',t)))),('have been a member of the Avengers',h('has been a member of the Avengers')),
      ('have starred in their own live-action movie',h('has starred in their own live-action movie')),('have had their own animated TV series',h('has had their own animated TV series')),
      ('are one of the six original Avengers in the MCU',w('Iron Man','Captain America','Thor','Hulk','Black Widow','Hawkeye')),('are an original MCU Avenger who dies in Avengers: Endgame',w('Iron Man','Black Widow')))
    robins=w('Robin','Nightwing','Red Hood','Red Robin','Robin (Jason Todd)','Robin (Tim Drake)','Robin (Damian Wayne)','Robin (Carrie Kelley)','Batgirl (Stephanie Brown)','Batman (Dick Grayson)')
    s.add('robin',('are a DC character',h('is a DC character')),('can fly',h(next(t for t in s.T if re.search('fl(y|ies)',t)))),('have appeared in a live-action DC movie',h('has appeared in a live-action DC movie')),
      ('have been a member of the Justice League',h('has been a member of the Justice League')),('are part of the Batman Family',h('is part of the Batman Family')),('have been Batman’s sidekick Robin',robins),
      ('were the Robin that the Joker killed',w('Red Hood','Robin (Jason Todd)')))
    s.add('spidey',('are a Marvel character',h('is a Marvel character')),('have super strength',h('has super strength')),('have appeared in an animated TV series',h('has appeared in an animated TV series')),
      ('are a Spider-Man villain',h('is a Spider-Man villain')),('have been in the Sinister Six',h('has been in the Sinister Six')),('are a Spider-Man enemy with their own live-action movie',w('Venom','Morbius','Kraven the Hunter')),
      ('are a Spider-Man enemy played by Tom Hardy',w('Venom')))
    s.write()

def movies():
    s=Sub('movies'); s.drop={i for i,p in enumerate(s.P) if p[0]=='Jurassic Park 3D'}
    s.P.append(['Ne Zha 2','2025','Dir. Yu Yang',1,[]]); s.S.append(set()); s.by['Ne Zha 2']=[len(s.P)-1]
    h,w=s.has,s.who; bp='won Best Picture at the Oscars'
    s.add('bigfive',('were nominated for an Oscar',h('was nominated for at least one Oscar')),('won an Oscar',h('won at least one Oscar')),('won the Best Actor Oscar',h('won the Best Actor Oscar')),('won Best Picture',h(bp)),
      ('won both the Best Actor and Best Actress Oscars',h('won the Best Actor Oscar','won the Best Actress Oscar')),
      ('won the big five Oscars: picture, director, actor, actress and screenplay',w('It Happened One Night',"One Flew Over the Cuckoo's Nest",'The Silence of the Lambs')),
      ('won the big five Oscars and has Hannibal Lecter in it',w('The Silence of the Lambs')))
    s.add('billions',('are a sequel',h('is a sequel')),('are a superhero movie',h('is a superhero movie')),('were the highest-grossing movie of its year',h('was the highest-grossing movie of its year')),('made more than $1 billion',h('made more than $1 billion at the box office')|w('Ne Zha 2')),
      ('are part of the Marvel Cinematic Universe',h('is part of the Marvel Cinematic Universe')),
      ('made more than $2 billion',w('Avengers: Endgame','Avatar@2009','Spider-Man: Brand New Day','Avatar: The Way of Water','Titanic@1997','Ne Zha 2','Star Wars: The Force Awakens','Avengers: Infinity War')),
      ('made more than $2 billion and won Best Picture',w('Titanic@1997')))
    sf=next(t for t in s.T if re.search('^is a (science fiction|sci-fi)',t)); jp=h('is part of the Jurassic Park franchise')
    s.add('dinos',('are a sci-fi movie',h(sf)),('are an adventure movie',h('is an adventure movie')),('were released by Universal',h('was made or released by Universal')),('have music by John Williams',h('has music by John Williams')),
      ('were directed by Steven Spielberg',h('was directed by Steven Spielberg')),('are a Jurassic Park or Jurassic World movie',jp),('are a Jurassic movie directed by Steven Spielberg',w('Jurassic Park@1993','The Lost World: Jurassic Park')))
    s.add('toys',('are animated',h('is animated')),('are a family movie',h('is a family movie')),('came from Walt Disney Animation Studios',h('was made or released by Walt Disney Animation Studios')),('were made by Pixar',h('was made or released by Pixar')),
      ('won the Best Animated Feature Oscar',h('won the Best Animated Feature Oscar')),('are a Toy Story movie (spinoff included)',h('is part of the Toy Story franchise')),('are a Toy Story movie that won Best Animated Feature',w('Toy Story 3','Toy Story 4')))
    s.write()

def music():
    s=Sub('music'); h,w=s.has,s.who; n1='has had a #1 hit on the Billboard Hot 100'
    twelve=w('The Beatles','Mariah Carey','Taylor Swift','Rihanna','Drake','The Supremes','Michael Jackson','Madonna')
    s.add('ones',('had a top-10 hit',h('has had a top-10 hit')),('had a No. 1 hit',h(n1)),('had 3 or more No. 1 hits',h('has had 3 or more #1 hits')),('had hits in 4 or more different decades',h('had hits in 4 or more different decades')),
      ('had 8 or more No. 1 hits',h('has had 8 or more #1 hits')),('had 12 or more No. 1 hits on the Hot 100',twelve),('had 12 or more No. 1 hits on the Hot 100 after starting out in a band with their brothers',w('Michael Jackson')))
    s.add('halftime',('had a No. 1 hit',h(n1)),('are a rapper',h('is a rapper or hip-hop artist')),('were on a Hot 100 song with Lil Wayne',h('has been on a Hot 100 song with Lil Wayne')),('were on a Hot 100 song with Drake',h('has been on a Hot 100 song with Drake')),
      ('were on a Hot 100 song with 50 Cent',h('has been on a Hot 100 song with 50 Cent')),
      ('rapped in the 2022 Super Bowl halftime show',w('Dr. Dre','Snoop Dogg','Eminem','Kendrick Lamar','50 Cent')),('won a Pulitzer Prize for music',w('Kendrick Lamar')))
    s.add('xmas',('had a hit in the 1960s',h('had a Hot 100 hit in the 1960s')),('had a No. 1 hit',h(n1)),('had a Christmas or holiday song on the Hot 100',h('has a Christmas or holiday song on the Hot 100')),('had 3 or more No. 1 hits',h('has had 3 or more #1 hits')),
      ('had 75 or more songs on the Hot 100',h('has had 75 or more songs on the Hot 100')),('hit No. 1 with a Christmas song',w('Mariah Carey','Brenda Lee','The Chipmunks','David Seville')),('hit No. 1 in both the 1960s and the 2020s',w('Brenda Lee')))
    s.add('topfive',('are a pop artist',h('is a pop artist')),('had 25 or more songs on the Hot 100',h('has had 25 or more songs on the Hot 100')),('had 3 or more No. 1 hits',h('has had 3 or more #1 hits')),
      ('had a song stay on the Hot 100 for a year',h('had a song stay on the Hot 100 for a year or more')),('had 20 or more top-10 hits',h('has had 20 or more top-10 hits')),
      ('had the entire top five to themselves one week',w('The Beatles','Drake','Taylor Swift','Kendrick Lamar')),('had the entire top 10 to themselves one week',w('Taylor Swift')))
    s.write()

def animals():
    s=Sub('animals'); h,w=s.has,s.who
    s.add('roar',('are a mammal',h('is a mammal')),('eat mostly other animals',h('is a carnivore (eats mostly other animals)')),('live on the African savanna',h('lives on the African savanna')),('have stripes or rings',h('has stripes or rings (even just on its tail or face)')),
      ('are in the cat family',h('is in the cat family')),('are a cat that can roar',w('Lion','Tiger','Leopard','Jaguar')),('are a cat with a mane',w('Lion')))
    s.add('wings',('are native to the United States',h('is native to the United States')),('can fly',h('can fly')),('are a bird',h('is a bird')),('are a US state bird',h('is a US state bird')),('are a bird of prey',h('is a bird of prey')),
      ('are a bird that can’t fly',h('is a bird that can’t fly')),('are the biggest bird alive',w('Ostrich')))
    s.add('tusks',('are a mammal',h('is a mammal')),('are native to North or Central America',h('is native to North or Central America')),('live in the ocean',h('lives in the ocean')),('have babies called calves',h('has babies called calves')),
      ('live in the Arctic',h('lives in the Arctic')),('have tusks',h('has tusks')),('have tusks and live in the Arctic',w('Walrus','Narwhal')))
    s.add('spines',('are a mammal',h('is a mammal')),('are native to the United States',h('is native to the United States')),('are active at night',h('is nocturnal (active at night)')),('are native to Australia',h('is native to Australia')),
      ('eat mostly insects, ants or termites',h('eats mostly insects (or ants and termites)')),('have quills or spines',h('has quills or spines')),('are a spiny mammal that lays eggs',w('Echidna')))
    s.write()

def geo():
    s=Sub('geo'); h,w=s.has,s.who
    s.add('inside',('are in Africa',h('is in Africa')),('are in Europe',h('is in Europe')),('are landlocked',h('is landlocked (no coastline)')),('are a monarchy',h('is a monarchy (has a king, queen, emperor, sultan or similar)')),
      ('are one of the 10 smallest countries in the world',h('is one of the smallest countries in the world')),('are completely surrounded by one other country',w('Lesotho','San Marino','Vatican City')),('are completely surrounded by Italy',w('San Marino','Vatican City')))
    s.add('stan',('are in Asia',h('is in Asia')),('are landlocked',h('is landlocked (no coastline)')),('have more than 100 million people',h('has more than 100 million people')),('share a border with China',h('borders China')),
      ('are one of the 10 biggest countries by area',h('is one of the 10 biggest countries by area')),('have a name ending in -stan',h('has a name ending in -stan')),('have a name ending in -stan and an ocean coastline',w('Pakistan')))
    s.add('cuphost',('have English as an official language',h('has English as an official language')),('are in Europe',h('is in Europe')),('use the euro',h('uses the euro')),('have hosted the FIFA World Cup',h('has hosted the FIFA World Cup')),
      ('have hosted the Winter Olympics',h('has hosted the Winter Olympics')),('have hosted the men’s World Cup more than once',w('Mexico','Italy','France','Germany','Brazil','United States')),('have hosted the men’s World Cup three times',w('Mexico')))
    s.add('andes',('have a name ending in -ia',h('has a name ending in -ia')),('use a currency called the dollar',h('uses a currency called the dollar')),('have Spanish as an official language',h('has Spanish as an official language')),
      ('have a capital named after the country',h('has a capital named after the country (like Mexico City)')),('are crossed by the equator',h('is crossed by the equator')),('have part of the Andes',h('has part of the Andes')),
      ('have part of the Andes and are named after a person',w('Colombia','Bolivia')))
    s.write()

ALL=['football','basketball','baseball','hockey','soccer','golf','heroes','movies','music','geo','animals']
for n in sys.argv[1:] or ALL: globals()[n]()
ids=[r['id'] for f in os.listdir(OUT) for r in json.load(open(f'{OUT}/{f}'))['rounds']]; assert len(ids)==len(set(ids)),'round ids must be unique'

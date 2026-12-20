import sys, csv; sys.path.insert(0,'/root/aud/fix'); from lib import *
CFG={'football':('nfl','has a dad who also played in the league'),
     'basketball':('nba','has a father who also played in the NBA'),
     'baseball':('mlb','has a father who also played in the majors'),
     'hockey':('nhl','has a dad who also played in the NHL')}
MANUAL={'basketball':[('Stephen Curry','Dell Curry'),('Klay Thompson','Mychal Thompson'),('Kobe Bryant','Joe Bryant'),('Gary Payton II','Gary Payton'),
  ('Tim Hardaway Jr.','Tim Hardaway'),('Jalen Brunson','Rick Brunson'),('Domantas Sabonis','Arvydas Sabonis'),('Andrew Wiggins','Mitchell Wiggins'),
  ('Kevin Love','Stan Love'),('Jaren Jackson Jr.','Jaren Jackson'),('Larry Nance Jr.','Larry Nance'),('Scotty Pippen Jr.','Scottie Pippen'),
  ('Austin Rivers','Doc Rivers'),('Bronny James','LeBron James'),('Seth Curry','Dell Curry'),('Al Horford','Tito Horford'),('Cole Anthony','Greg Anthony'),
  ('Devin Booker','Melvin Booker'),('Jabari Parker','Sonny Parker'),('Brent Barry','Rick Barry'),('Jon Barry','Rick Barry'),('Drew Barry','Rick Barry'),
  ('Mike Dunleavy Jr.','Mike Dunleavy'),('Glenn Robinson III','Glenn Robinson'),('Kenyon Martin Jr.','Kenyon Martin'),('Luke Walton','Bill Walton'),
  ('Gerald Henderson Jr.','Gerald Henderson'),('Patrick Ewing Jr.','Patrick Ewing'),('Jalen Rose','Jimmy Walker'),('Kyle Korver',None)],
 'baseball':[('Fernando Tatis Jr.','Fernando Tatis'),('Barry Bonds','Bobby Bonds'),('Bo Bichette','Dante Bichette'),('Cavan Biggio','Craig Biggio'),
  ('Vladimir Guerrero Jr.','Vladimir Guerrero'),('Prince Fielder','Cecil Fielder'),('Bret Boone','Bob Boone'),('Aaron Boone','Bob Boone'),('Bob Boone','Ray Boone'),
  ('Moises Alou','Felipe Alou'),('Roberto Alomar','Sandy Alomar'),('Sandy Alomar Jr.','Sandy Alomar'),('Bobby Witt Jr.','Bobby Witt'),('Jackson Holliday','Matt Holliday'),
  ('Jack Leiter','Al Leiter'),('Dee Strange-Gordon','Tom Gordon'),('Dale Berra','Yogi Berra'),('Eduardo Perez','Tony Perez'),('Tony Gwynn Jr.','Tony Gwynn'),
  ('Ken Griffey Jr.','Ken Griffey'),('Josh Bell',None),('Pete Rose Jr.','Pete Rose'),('Tim Raines Jr.','Tim Raines'),('Lance Berkman',None),
  ('Dante Bichette Jr.','Dante Bichette'),('Kyle Tucker',None),('Travis Bazzana',None),('Luis Robert',None),('Mike Yastrzemski',None),
  ('Ivan Rodriguez',None),('Pete Crow-Armstrong',None),('Jose Canseco',None),('Ozzie Albies',None),('Nolan Jones',None),('Jackie Bradley Jr.',None),
  ('Lourdes Gurriel Jr.','Lourdes Gurriel'),('Yuli Gurriel','Lourdes Gurriel'),('Marcus Stroman',None),('Brian Wilson',None)],
 'football':[('Peyton Manning','Archie Manning'),('Eli Manning','Archie Manning'),('Christian McCaffrey','Ed McCaffrey'),('Shedeur Sanders','Deion Sanders'),
  ('Nick Bosa','John Bosa'),('Joey Bosa','John Bosa'),('Kyle Long','Howie Long'),('Chris Long','Howie Long'),('Marvin Harrison Jr.','Marvin Harrison'),
  ('Brenden Rice','Jerry Rice'),('Jarrett Payton','Walter Payton'),('Kellen Winslow II','Kellen Winslow'),('Patrick Surtain II','Patrick Surtain'),
  ('Clay Matthews III','Clay Matthews Jr.'),('Cooper Kupp','Craig Kupp'),('Joe Alt','John Alt'),('Andrew Luck','Oliver Luck'),('DK Metcalf','Terrence Metcalf'),
  ('Matthew Slater','Jackie Slater'),('Marlon Humphrey','Bobby Humphrey'),('Tremaine Edmunds','Ferrell Edmunds'),('Terrell Edmunds','Ferrell Edmunds'),
  ('Cameron Heyward','Craig Heyward'),('Mason Taylor','Jason Taylor'),('Kyle Shanahan',None)],
 'hockey':[('Brett Hull','Bobby Hull'),('Matthew Tkachuk','Keith Tkachuk'),('Brady Tkachuk','Keith Tkachuk'),('Max Domi','Tie Domi'),('Ryan Johansen',None),
  ('Jake Sanderson','Geoff Sanderson'),('Kirby Dach',None),('Owen Power',None),('Cole Caufield',None),('Marcus Johansson',None),
  ('Eric Staal',None),('Mark Howe','Gordie Howe'),('Marty Howe','Gordie Howe'),('Paul Stastny','Peter Stastny'),('Yan Stastny','Peter Stastny'),
  ('Blake Geoffrion','Dan Geoffrion'),('Dan Geoffrion','Bernie Geoffrion'),('Bobby Ryan',None),('Ryan Nugent-Hopkins',None),('Kailer Yamamoto',None),
  ('Ryan Callahan',None),('Brendan Shanahan',None),('Luke Hughes',None),('Trevor Zegras',None),('Logan Stanley',None),('Logan Cooley',None),
  ('Ryan Leonard',None),('Gavin McKenna',None),('Kasper Halttunen',None),('Kirill Kaprizov',None),('Dylan Strome',None),('Matt Boldy',None),
  ('Matthew Savoie',None),('Jack Quinn',None),('Kent Johnson',None),('Jesper Bratt',None),('Ivan Miroshnichenko',None),
  ('Ryan Suter','Bob Suter'),('Keegan Kolesar',None),('Kasperi Kapanen','Sami Kapanen'),('Sam Bennett',None),('Nick Foligno','Mike Foligno'),('Marcus Foligno','Mike Foligno'),
  ('Brock Boeser',None),('Travis Konecny',None),('Mason McTavish',None),('Ryan Hartman',None),('Adam Fox',None),('Morgan Rielly',None),('Alexander Nylander','Michael Nylander'),('William Nylander','Michael Nylander'),
  ('Sam Reinhart','Paul Reinhart'),('Max Reinhart','Paul Reinhart'),('Griffin Reinhart','Paul Reinhart'),('Ryan Strome',None),('Darnell Nurse',None),('Jamie Benn',None),
  ('Quinn Hughes',None),('Jack Hughes',None),('Ian Moore',None),('Jordan Staal',None),('Mike Modano',None),('Tyler Seguin',None),('Lucas Raymond',None)]}
for s,(lg,label) in CFG.items():
    d=load(s); P=d['players']; ix=index(d)
    ci=cat(d,'dad',label)
    pairs=[]
    for r in csv.DictReader(open(f'/root/aud/{lg}_dads.csv')): pairs.append((r['kL'],r['fL']))
    pairs+= [x for x in MANUAL.get(s,[]) if x[1]]
    def find(n, pro=True):
        out=[]
        for k in {nz(n), nosuf(n)}:
            out+= [i for i in ix.get(k,[]) if not str(P[i][1]).startswith('College')]
        if not out:
            out=[i for i,p in enumerate(P) if nosuf(p[0])==nosuf(n) and not str(p[1]).startswith('College')]
        return sorted(set(out))
    n=0; added=[]
    for k,f in pairs:
        kc, fc = find(k), find(f)
        if not kc or not fc: continue
        # father must start earlier; choose kid candidates starting >=15 years after some father candidate
        ok=[i for i in kc if any(yrs(P[i]) and yrs(P[j]) and yrs(P[i])[0]-yrs(P[j])[0]>=14 for j in fc if j!=i)]
        # if exact name match is unique prefer it
        if len(ok)>1:
            ex=[i for i in ok if nz(P[i][0])==nz(k)]
            ok=ex if len(ex)==1 else ok
        if len(ok)!=1: continue
        if add(P[ok[0]],ci): n+=1; added.append(P[ok[0]][0])
    cnt=sum(1 for p in P if ci in p[4])
    print(s, 'added',n,'now',cnt, added)
    save(s,d)

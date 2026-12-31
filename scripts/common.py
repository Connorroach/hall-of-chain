import os
import re, json, unicodedata
from collections import defaultdict

ALIAS = {
 'Southern California':'USC','Southern Cal':'USC','Louisiana State':'LSU','Miami (Fla.)':'Miami','Miami (FL)':'Miami','Miami, Fla.':'Miami',
 'Miami, O.':'Miami (OH)','Miami (Ohio)':'Miami (OH)','Miami of Ohio':'Miami (OH)','Ohio U.':'Ohio','Mississippi':'Ole Miss',
 'Brigham Young':'BYU','Texas Christian':'TCU','Central Florida':'UCF','Southern Methodist':'SMU','Nevada-Las Vegas':'UNLV',
 'California-Los Angeles':'UCLA','Nevada, Las Vegas':'UNLV','North Carolina State':'NC State','N.C. State':'NC State',
 'Pittsburgh':'Pitt','Connecticut':'UConn','Texas-El Paso':'UTEP','Alabama-Birmingham':'UAB','Massachusetts':'UMass',
 'Virginia Commonwealth':'VCU','Long Beach State':'Long Beach State','St. John\'s (N.Y.)':'St. John\'s','Saint John\'s':'St. John\'s',
 'Penn':'Penn','Pennsylvania':'Penn','California, Berkeley':'California','Cal':'California','Navy':'Navy','Naval Academy':'Navy',
 'Army':'Army','Texas at Austin':'Texas','California - Berkeley':'California','California - Los Angeles':'UCLA','California-Berkeley':'California','Southern California':'USC','Louisiana State':'LSU','Mississippi':'Ole Miss','Miami':'Miami','Military Academy':'Army','Georgia Institute of Technology':'Georgia Tech','Texas A & M':'Texas A&M','Texas A&M University':'Texas A&M',
}
FULLNAME = {
    'California University of Pennsylvania': 'California (PA)', 'California Polytechnic State University - Pomona': 'Cal Poly Pomona',
    'University of Maryland - Baltimore County': 'UMBC', 'University of Minnesota - Morris': 'Minnesota-Morris',
    'Cornell College': 'Cornell College', 'Florida College': 'Florida College', 'Mississippi College': 'Mississippi College',
    'Texas College': 'Texas College', 'Washington College': 'Washington College', 'Temple College': 'Temple College',
    'Rhode Island College': 'Rhode Island College', 'Howard College': 'Howard College', 'Pacific University': 'Pacific University',
    'New Orleans University': 'New Orleans University', 'East Central College': 'East Central College', 'Xavier College': 'Xavier College',
    "St. Mary's College": "St. Mary's College", "St. John's College": "St. John's College", "St. Joseph's University": "St. Joseph's University",
    'St. Thomas University': 'St. Thomas University', 'Southwestern College': 'Southwestern College', 'Trinity College': 'Trinity College',
    'Union College': 'Union College', 'Lincoln College': 'Lincoln College',
}

def college(s):
    if not isinstance(s, str): return None
    s = s.strip()
    if not s or s.lower() in ('none','nan','no college','unknown'): return None
    s = re.sub(r'^The ', '', s)
    # different schools that would otherwise collapse to the same short name (campuses, College vs University)
    if s in FULLNAME: return FULLNAME[s]
    m = re.match(r'^University of California - (.+)$', s)
    if m: return {'Berkeley': 'California', 'Los Angeles': 'UCLA'}.get(m.group(1), 'UC ' + m.group(1))
    s = re.sub(r'^University of (the )?', '', s)
    s = re.sub(r' University$', '', s)
    s = re.sub(r' College$', '', s) if not re.search(r'Boston College|Community|Junior', s) else s
    s = re.sub(r' St\.$', ' State', s)
    s = re.sub(r' - .*$', '', s)
    s = re.sub(r'^(Missouri|Texas) (Columbia|at Austin)$', r'\1', s)
    s = re.sub(r' University of Pennsylvania$', '', s)
    s = re.sub(r', (Main Campus|[A-Z][a-z]+)$', lambda m: '' if m.group(1)=='Main Campus' else m.group(0), s)
    s = ALIAS.get(s, s)
    if re.search(r'Community|Junior College|\bJC\b|\bCC\b|J\.C\.|C\.C\.|High School|\bHS\b', s): return None
    return s

def colleges(s):
    if not isinstance(s, str): return []
    out = []
    for part in s.split(';'):
        c = college(part)
        if c and c not in out: out.append(c)
    return out

WORDS = {
 'group': ('has a group word in their name (like Peoples-Jones)', 'People Peoples Crew Band Gang Pack Herd Flock Bunch Team Crowd Club Mob Troop Party Squad Posse Tribe Fleet Choir Legion Horde Swarm Batch Pair Couple'),
 'color': ('has a color in their name', 'Brown Green White Black Gray Grey Blue Gold Golden Silver Rose Red Pink Orange Violet Amber Tan Olive'),
 'animal': ('has an animal in their name', 'Wolf Bird Hawk Crow Lamb Bull Bass Fish Swan Drake Robin Crane Finch Bear Buck Colt Hare Moose Mink Steer Partridge Peacock Sparrow Raven Eagle Eagles Sheep Goat Hound Badger Beaver Mule Pigeon Salmon Pike Duck Lynx Seal Roach Wren Jay Fawn Doe Hart Bee Fox Catfish'),
 'job': ('has a job in their name (like Baker)', 'Smith Baker Cooper Carpenter Fisher Hunter Miller Taylor Mason Cook Porter Shepherd Butler Turner Archer Farmer Barber Gardener Potter Weaver Tanner Sawyer Fletcher Thatcher Chandler Painter Brewer Glover Slater Skinner Mayor Judge Dean Chaplain Page Steward Sailor Banker Shoemaker Tailor Driver Fowler Cartwright Wainwright Goldsmith Collier Dyer Packer Cutler'),
 'food': ('has a food in their name (like Rice or Curry)', 'Rice Bean Berry Pepper Salt Sugar Honey Candy Cherry Apple Peach Plum Lemon Olive Ham Bacon Beef Steak Salmon Corn Wheat Cake Pie Curry Ginger Mustard Cream Butter Cheese Bread Mango Melon Lime Peanut Almond Pecan Bagel Taco Burger Cookie Biscuit Gravy Chili Toast Fry Fries Rye Barley Basil Sage Mint Onion Rolls Cabbage Radish Pickles Jelly Sweet Sweets Cherry Berries Fig Lamb Mutton Veal Chicken Turkey Lobster Shrimp Oyster'),
 'body': ('has a body part in their name', 'Hand Hands Foot Head Heart Back Chin Bone Bones Cheek Shin Toe Palm Brain Brow Neck Knuckles Thumb Elbow Ribs Liver Lung Skull Kidney Tooth Teeth Beard Hair Shoulders Shank'),
 'ride': ('has a vehicle in their name (like Ford)', 'Ford Rider Train Bus Ship Wagon Cart Jet Truck Van Tank Sled Cab Bike Coach Taxi Plane Kart Car Carriage Trolley Buggy Chevy Porsche Lincoln Dodge Jeep'),
 'place': ('has a place in their name (like Jordan or Houston)', 'Houston Austin Dallas Denver Phoenix Boston Washington Orlando Tampa Memphis Cleveland Columbus Charlotte Madison Raleigh Paris London Berlin Sydney Toronto Montana Georgia Carolina Kansas Virginia Florence Hudson Jordan Chad Israel Holland England Ireland Brooklyn Jersey Dakota Indiana Nevada Kenya Cuba Peru Chile China India Jamaica Hamilton Camden Lancaster Lansing Albany Dayton Troy Sparta Vienna Milan Lyon Dublin Bristol Chester Kent Wales Scotland Sterling Burlington Sheffield Preston Bradford Durham Carlisle Lincoln Augusta Savannah Sedona Tucson Reno Aurora Salem Fresno Dover Trenton Frankfort Columbia Brussels'),
 'money': ('has money in their name (like Bonds or Cash)', 'Cash Money Penny Nickel Nickels Dollar Price Rich Bond Bonds Banks Pound Pounds Mint Coin Coins Grant Buck Bucks Fortune Rich Riches Gold Silver'),
 'royal': ('has royalty or a title in their name (like King)', 'King Prince Knight Bishop Duke Earl Pope Queen Lord Baron Major Noble Royal Royals Sheriff Marshal Saint Count Squire Chief'),
 'nature': ('has nature in their name (like Rivers)', 'Rivers River Woods Wood Hill Hills Stone Stones Rock Rocks Lake Lakes Fields Field Branch Forest Brooks Brook Banks Moss Marsh Glen Vale Dale Valley Meadows Meadow Ford Pond Bush Bushes Ash Oak Pine Root Roots Shore Shores Cliff Sands Mountain Mount Hollow Grove Groves Leaf Reed Reeds Flowers Flower Rose Berry Berries Cherry Plum Peach Apple Lemon Olive Clay Creek Bay Bays Beach Ocean Sky Star Stars Moon Sun Snow Rain Frost Storm Winter Winters Summers Summer Spring Springs Cloud Thunder Lightning Breeze Hail Wind Winds'),
}
WORDSETS = {k: set(v[1].split()) for k, v in WORDS.items()}

def strip_acc(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))

def name_cats(name):
    """returns list of (type,key,label)"""
    out = []
    if not name: return out
    toks = [t for t in re.split(r"[\s\-]+", name) if t]
    first = name.split()[0].rstrip('.')
    if len(first) > 2 and not first.endswith('.'):
        out.append(('first', first, f'shares the first name {first}'))
    words = set()
    for t in toks:
        t2 = strip_acc(t).strip(".,'")
        words.add(t2)
        if t2.endswith("'s"): words.add(t2[:-2])
    # first name too, for nature/color words like "Sky", but not for common first names that collide
    for k, ws in WORDSETS.items():
        if k == 'nature':
            ws = ws - {'Ray', 'Dale', 'Glenn', 'Glen', 'Clay', 'Dawn', 'Forrest'}
        if words & ws:
            out.append(('word', k, WORDS[k][0]))
    if '-' in name.split(' ', 1)[-1] and len(toks) >= 3:
        out.append(('hyph', 'h', 'has a hyphenated last name'))
    suf = toks[-1].rstrip('.').upper()
    if suf in ('JR', 'SR'): out.append(('suffix', 'jr' if suf == 'JR' else 'sr', 'is a Jr.' if suf == 'JR' else 'is a Sr.'))
    if suf in ('II', 'III', 'IV', 'V'): out.append(('suffix', 'roman', 'has a II, III or IV after their name'))
    # whole words only, so a hyphenated last name (Davis-Gaither) starts with its first part
    core = [t for t in name.replace(',', ' ').split() if t.rstrip('.').upper() not in ('JR', 'SR', 'II', 'III', 'IV', 'V')]
    if len(core) >= 2:
        a, b = strip_acc(core[0])[0].upper(), strip_acc(core[-1])[0].upper()
        if a == b and a.isalpha(): out.append(('allit', 'a', 'has an alliterative name, with first and last names starting with the same letter'))
        out.append(('letter', b, f'has a last name starting with {b}'))
    return out

class Builder:
    def __init__(self, sport):
        self.sport = sport
        self.cats = {}      # (type,key) -> [label, idx]
        self.players = []   # [name, span, pos, notable, set(catidx)]
    def cat(self, t, k, label):
        key = (t, str(k))
        if key not in self.cats: self.cats[key] = [label, len(self.cats)]
        return self.cats[key][1]
    def add(self, name, y0, y1, pos, notable, catlist):
        ids = set()
        for t, k, l in catlist:
            if k is None or k == '' : continue
            ids.add(self.cat(t, k, l))
        for t, k, l in name_cats(name):
            ids.add(self.cat(t, k, l))
        span = f'{y0}' if y0 == y1 else f'{y0}–{y1}'
        self.players.append([name, span, pos or '', 1 if notable else 0, sorted(ids)])
    def write(self, path):
        # merge duplicate entries of the same person spelled two ways (A.J. / AJ) with the same career span
        import re as _r
        seen = {}; merged = []
        for p in self.players:
            k = (_r.sub(r'[^a-z]', '', strip_acc(p[0]).lower()), p[1])
            if k in seen:
                q = seen[k]; q[3] = max(q[3], p[3]); q[4] = sorted(set(q[4]) | set(p[4]))
                if '.' in p[0] and '.' not in q[0]: q[0] = p[0]
                continue
            seen[k] = p; merged.append(p)
        self.players = merged
        # drop categories with fewer than 2 members overall (can never be used)
        cnt = defaultdict(int); notable = defaultdict(int)
        for p in self.players:
            for c in p[4]:
                cnt[c] += 1
                if p[3]: notable[c] += 1
        keep = [k for k, v in self.cats.items() if notable[v[1]] >= 3]
        keep.sort(key=lambda k: (k[0], k[1]))
        remap = {self.cats[k][1]: i for i, k in enumerate(keep)}
        cats = [[k[0], self.cats[k][0]] for k in keep]
        pl = []
        for p in self.players:
            c = sorted(remap[x] for x in p[4] if x in remap)
            pl.append([p[0], p[1], p[2], p[3], c])
        pl.sort(key=lambda p: (-p[3], p[0]))
        json.dump({'sport': self.sport, 'cats': cats, 'players': pl}, open(path, 'w'), separators=(',', ':'), ensure_ascii=False)
        import os
        print(self.sport, 'players', len(pl), 'notable', sum(p[3] for p in pl), 'cats', len(cats), 'bytes', os.path.getsize(path))

FIRSTNAMES = set(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "firstnames.txt")).read().split())  # first names used by 4+ players in any league
def lastfirst(name):
    toks=[t for t in name.split() if t.rstrip('.').upper() not in ('JR','SR','II','III','IV','V')]
    return len(toks)>=2 and toks[-1] in FIRSTNAMES
MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
def bio_cats(name, birth=None, month=None, ht=None, wt=None, sport=None, seasons=None, teams=None, y0=None, y1=None, nteams_by_season=None):
    """extra categories from bio/career facts. ht in inches, wt in pounds."""
    out=[]
    if lastfirst(name): out.append(('word','lastfirst','has a last name that is also a first name'))
    if month: out.append(('month', month, f'was born in {MONTHS[int(month)-1]}'))
    H = {'nfl':(77,69),'nba':(84,72),'mlb':(77,68),'nhl':(76,69)}.get(sport)
    if ht and H:
        if ht >= H[0]: out.append(('size','tall', f"is {H[0]//12}'{H[0]%12}\" or taller" if H[0]%12 else f"is {H[0]//12} feet or taller"))
        if ht <= H[1]: out.append(('size','short', f"is {H[1]//12}'{H[1]%12}\" or shorter" if H[1]%12 else f"is {H[1]//12} feet or shorter"))
    if wt and sport=='nfl' and wt>=320: out.append(('size','heavy','weighed 320+ pounds'))
    if wt and sport=='nfl' and wt<=180: out.append(('size','light','weighed 180 pounds or less'))
    if wt and sport=='nba' and wt>=260: out.append(('size','heavy','weighed 260+ pounds'))
    if wt and sport=='mlb' and wt>=250: out.append(('size','heavy','weighed 250+ pounds'))
    if wt and sport=='nhl' and wt>=230: out.append(('size','heavy','weighed 230+ pounds'))
    if birth and y1 and y1-int(birth)>=40: out.append(('age','40','played at age 40 or older'))
    if birth and y0 and y0-int(birth)<=19: out.append(('age','teen','debuted as a teenager'))
    if seasons is not None:
        if seasons>=15: out.append(('career','15','played 15 or more seasons'))
        if teams is not None and len(teams)==1 and seasons>=8: out.append(('oneteam','1','spent 8+ seasons and his whole career with one team'))
    if teams is not None and len(teams)>=3: out.append(('journey','3','played for 3 or more teams'))
    if teams is not None and len(teams)>=8: out.append(('journey','8','played for 8 or more teams'))
    if y0 and y1 and len({d for d in range(y0//10, y1//10+1)})>=3: out.append(('career','decades','played in 3 different decades'))
    return out
RIVALS = {
 'nfl':[('Bears','Packers'),('Cowboys','Eagles'),('Cowboys','Giants'),('Steelers','Ravens'),('Patriots','Jets'),('Chiefs','Raiders'),('49ers','Seahawks'),('Browns','Steelers'),('Packers','Vikings'),('Eagles','Giants'),('Broncos','Raiders'),('Saints','Falcons')],
 'nba':[('Lakers','Celtics'),('Knicks','Heat'),('Bulls','Pistons'),('Lakers','Clippers'),('Celtics','76ers'),('Knicks','Nets'),('Warriors','Cavaliers'),('Spurs','Mavericks')],
 'mlb':[('Yankees','Red Sox'),('Cubs','Cardinals'),('Dodgers','Giants'),('Yankees','Mets'),('Cubs','White Sox'),('Phillies','Mets'),('Astros','Rangers'),('Orioles','Nationals')],
 'nhl':[('Canadiens','Maple Leafs'),('Oilers','Flames'),('Rangers','Islanders'),('Penguins','Flyers'),('Bruins','Canadiens'),('Red Wings','Avalanche'),('Blackhawks','Red Wings'),('Kings','Ducks')],
}
def rival_cats(sport, teams):
    return [('rival', f'{a}|{b}', f'played for both the {a} and the {b}') for a,b in RIVALS.get(sport,[]) if a in teams and b in teams]
def dad_cats(players):
    """players: list of dicts with name, y0, y1, born. returns set of indexes whose father (same name, Sr.) played in the league."""
    import re as _r
    base = {}
    for i,p in enumerate(players):
        n=_r.sub(r'\s+(Jr\.?|Sr\.?|II|III|IV)$','',p['name'])
        base.setdefault(n,[]).append(i)
    out=set()
    for i,p in enumerate(players):
        m=_r.search(r'\s+(Jr\.?|II|III|IV)$',p['name'])
        if not m: continue
        n=_r.sub(r'\s+(Jr\.?|II|III|IV)$','',p['name'])
        for j in base.get(n,[]):
            if j==i: continue
            q=players[j]
            if q['y1'] and p['y0'] and q['y0'] < p['y0']-10 and (not (q['born'] and p['born']) or 16 <= int(p['born'])-int(q['born']) <= 50):
                out.add(i); break
    return out

STATES = {'CA':'California','TX':'Texas','FL':'Florida','NY':'New York','PA':'Pennsylvania','IL':'Illinois','OH':'Ohio','GA':'Georgia','NC':'North Carolina','MI':'Michigan',
'NJ':'New Jersey','VA':'Virginia','WA':'Washington','AZ':'Arizona','MA':'Massachusetts','TN':'Tennessee','IN':'Indiana','MO':'Missouri','MD':'Maryland','WI':'Wisconsin',
'CO':'Colorado','MN':'Minnesota','SC':'South Carolina','AL':'Alabama','LA':'Louisiana','KY':'Kentucky','OR':'Oregon','OK':'Oklahoma','CT':'Connecticut','UT':'Utah',
'IA':'Iowa','NV':'Nevada','AR':'Arkansas','MS':'Mississippi','KS':'Kansas','NM':'New Mexico','NE':'Nebraska','WV':'West Virginia','ID':'Idaho','HI':'Hawaii',
'NH':'New Hampshire','ME':'Maine','MT':'Montana','RI':'Rhode Island','DE':'Delaware','SD':'South Dakota','ND':'North Dakota','AK':'Alaska','VT':'Vermont','WY':'Wyoming','DC':'Washington, D.C.'}

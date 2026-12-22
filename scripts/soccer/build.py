"""Build data/soccer.json.  usage: build.py <dir with wd/ cat/ jf_*.csv sq26.json wc26.json goalscorers.csv> <out.json>
See README.md here for where the inputs come from. "op" (the daily openers) is frozen: an existing out.json keeps its list and
its category order, new categories go on the end."""
import collections, csv, glob, itertools, json, os, re, sys, unicodedata
R, OUT = sys.argv[1:3]; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here+'/..')
from common import name_cats, lastfirst
def lines(f): return [l.rstrip('\n').split('|') for l in open(f'{here}/{f}', encoding='utf-8') if l.strip() and l[0] != '#']
XL = str.maketrans({'ø':'o','Ø':'O','ł':'l','Ł':'L','ß':'ss','đ':'d','Đ':'D','ð':'d','Ð':'D','ı':'i','æ':'ae','Æ':'Ae','œ':'oe','þ':'th','Þ':'Th','ə':'a','’':"'",'‘':"'",'ʻ':"'"})
asc = lambda s: ''.join(c for c in unicodedata.normalize('NFKD', s.translate(XL)) if not unicodedata.combining(c))
key = lambda s: re.sub(r'[^a-z0-9 ]', '', asc(s).lower().replace('-', ' ')).strip()
clean = lambda t: re.sub(r' \([^)]*\)$', '', t)
clubs = lines('clubs.txt'); CLUB, LG = {}, {}
for a, n, lg, more in clubs:
    LG[n] = lg
    for x in [a]+[m for m in more.split(';') if m]: CLUB[x] = n
NAT = {}
NLAB = {'Russia':'Russia (or Soviet Union)','Serbia':'Serbia (or Yugoslavia)','the Czech Republic':'Czech Republic (or Czechoslovakia)','Germany':'Germany (West or East too)'}
NL = lambda n: 'played for the '+(NLAB.get(n) or re.sub('^the ', '', n))+' national team'
for n, lab in lines('nations.txt'): NAT[n] = lab
SOVIET = re.compile(r"(men's |women's )?national (football|soccer) team$")
NATS = set(NAT.values())
# ---- people
P = {}; wd = json.load(open(R+'/wd/people.json')); byt = {}
MF = {'midfielder','defensive midfielder','attacking midfielder','central midfielder','wide midfielder','right midfielder','left midfielder','wing half','half-back','winger'}
def posset(l):
    o = set()
    for x in l:
        if 'goalkeeper' == x: o.add('GK')
        elif x in ('defender','full-back','centre-back','fullback','right-back','left-back','left back','right back','stopper','sweeper','libero','centerhalf','wing-back'): o.add('DF')
        if x in MF: o.add('MF')
        if x in ('forward','winger','inside forward','centre-forward','attacker','left winger','right winger','striker','wing half','outside forward','second striker','attacking midfielder'): o.add('FW')   # Wikidata's "wing half" is mostly used for wingers
    return o
for i, p in wd.items():
    if not p: continue
    q = P[i] = {'t': p['t'], 'name': clean(p['t']), 'n': p['n'], 'b': p.get('b','')[:10] if p.get('b','')[:4].isdigit() else '', 'bc': p.get('bc',[]), 'f': p['g'] == 'F', 'pos': posset(p['pos']), 'alt': p['alt'], 'clubs': collections.defaultdict(list), 'c': set()}
    byt[p['t']] = q
for i, t, s, e in json.load(open(R+'/wd/spells.json')):
    q = P.get(i)
    if not q: continue
    if t in CLUB: q['clubs'][CLUB[t]].append((s, e))
    elif SOVIET.search(t):
        n = SOVIET.sub('', t).strip()
        if n in NAT: q['c'].add(('natl', NAT[n]))
        else: print('nation?', t)
def new(name, b, pos, f=False):
    q = {'t': name, 'name': name, 'n': 0, 'b': b, 'bc': [], 'f': f, 'pos': set(), 'alt': [], 'clubs': collections.defaultdict(list), 'c': set()}; P['x'+name+b] = q; return q
byb = collections.defaultdict(list)
for q in P.values():
    if q['b']: byb[q['b']].append(q)
byname = collections.defaultdict(list)
for q in P.values():
    for x in {key(q['name'])}|{key(a) for a in q['alt']}: byname[x].append(q)
def find(name, b, url=''):
    if not b[:4].isdigit(): b = ''
    from urllib.parse import unquote
    t = unquote(url.rsplit('/wiki/', 1)[-1]).replace('_', ' ') if '/wiki/' in url else ''
    if t in byt: return byt[t]
    toks = set(key(name).split())
    c = [q for q in byb.get(b, []) if toks & set(key(q['name']+' '+' '.join(q['alt'])).split())]
    if len(c) == 1: return c[0]
    if len(c) > 1: return max(c, key=lambda q: len(toks & set(key(q['name']+' '+' '.join(q['alt'])).split())))
    c = [q for q in byname.get(key(name), []) if q['b'][:4] and b[:4] and abs(int(q['b'][:4])-int(b[:4])) <= 1]
    return c[0] if len(c) == 1 else None
# ---- World Cups (Fjelstul database to 2022, openfootball for 2026)
J = lambda f: list(csv.DictReader(open(f'{R}/jf_{f}.csv', encoding='utf-8')))
T = {r['tournament_id']: r for r in J('tournaments')}; jp = {}; miss = 0
POSN = {'goal keeper':'GK','defender':'DF','midfielder':'MF','forward':'FW'}
for r in J('players'):
    nm = r['family_name'] if r['given_name'] == 'not applicable' else r['given_name']+' '+r['family_name']
    q = find(nm, r['birth_date'], r['player_wikipedia_link'])
    if not q: miss += 1; q = new(nm, r['birth_date'], None, r['female'] == '1')
    jp[r['player_id']] = q
print('World Cup players with no Wikidata match:', miss)
JN = {'West Germany':'Germany','East Germany':'Germany','Soviet Union':'Russia','Yugoslavia':'Serbia','Serbia and Montenegro':'Serbia','Czechoslovakia':'the Czech Republic','Zaire':'DR Congo'}
def nat(n):
    n = JN.get(n, n); return NAT.get(n, n if n in NAT.values() else None)
wcs = collections.defaultdict(set)
def squad(q, year, w, team, num, pos, won):
    wcs[id(q)].add((year, w)); q['wc'] = q.get('wc', set()) | {(year, w)}
    if nat(team): q['c'].add(('natl', nat(team)))
    if pos: q['pos'].add(pos)
    W = "Women’s World Cup" if w else 'World Cup'
    if year >= 1994: q['c'].add(('wcsq', f'was on a {year} {W} roster'))
    if num and 1 <= num <= 23 or num == 26: q['c'].add(('wcnum', f'wore No. {num} at a World Cup'))
    if won:
        q['c'].add(('wcwin', 'won the World Cup'))
        if year >= 1966: q['c'].add(('wcyr', f'won the {year} {W}'))
for r in J('squads'):
    t = T[r['tournament_id']]; w = "Women's" in t['tournament_name']
    squad(jp[r['player_id']], int(t['year']), w, r['team_name'], int(r['shirt_number'] or 0), POSN.get(r['position_name']), t['winner'] == r['team_name'])
s26 = {}; SCORER = {'Mohammad Mohebbi':'Mohammad Mohebi','Mostafa Zico':'Mostafa Ziko','Maxi Araújo':'Maximiliano Araújo','Agustín Cano':'Agustín Canobbio','Mousa Al-Tamari':'Musa Al-Taamari','Stephan Eustáquio':'Stephen Eustáquio'}  # spelled differently in the scores file
for t in json.load(open(R+'/sq26.json')):
    for r in t['players']:
        q = find(r['name'], r['date_of_birth'])
        if not q: print('2026 squad, no match:', r['name'], t['name']); q = new(r['name'], r['date_of_birth'], None)
        s26[(t['name'], key(r['name']))] = q; q['s26'] = 1
        squad(q, 2026, False, t['name'], r['number'], r['pos'], t['name'] == 'Spain')
goals, fin, hat = collections.Counter(), set(), set(); per = collections.Counter()
for r in J('goals'):
    if r['own_goal'] == '1': continue
    q = jp[r['player_id']]; goals[id(q)] += 1; per[(id(q), r['match_id'])] += 1
    if r['stage_name'] == 'final': fin.add(id(q))
for m in json.load(open(R+'/wc26.json'))['matches']:
    for side in (1, 2):
        tn = m.get(f'team{side}')
        for g in m.get(f'goals{side}') or []:
            if g.get('owngoal'): continue
            tn2 = {'USA':'United States','Bosnia & Herzegovina':'Bosnia and Herzegovina'}.get(tn, tn); k = key(SCORER.get(g['name'], g['name']))
            c = [q for (t, n), q in s26.items() if t == tn2 and (n == k or set(k.split()) <= set(n.split()) or set(n.split()) <= set(k.split()) or k in {key(a) for a in q['alt']})]
            if len({id(x) for x in c}) != 1: print('2026 scorer?', tn, g['name'], len(c)); continue
            q = c[0]; goals[id(q)] += 1; per[(id(q), str(m['date'])+tn)] += 1
            if m['round'] == 'Final': fin.add(id(q))
hat = {a for (a, _), n in per.items() if n >= 3}
for q in P.values():
    g = goals[id(q)]
    if g: q['c'].add(('wcgoal', 'scored a goal at a World Cup'))
    if g >= 5: q['c'].add(('wcgoal', 'scored 5 or more World Cup goals'))
    if id(q) in fin: q['c'].add(('wcgoal', 'scored in a World Cup final'))
    if id(q) in hat: q['c'].add(('wcgoal', 'scored a hat trick at a World Cup'))
    if len(q.get('wc', ())) >= 3: q['c'].add(('wcsq', 'was on 3 or more World Cup rosters'))
    if len(q.get('wc', ())) >= 5: q['c'].add(('wcsq', 'was on 5 or more World Cup rosters'))
# ---- honours, leagues and club lists from Wikipedia categories
CAT = {'UEFA Champions League–winning players': ('ctitle','won the Champions League (or European Cup)'), "UEFA Women's Champions League–winning players": ('ctitle','won the Champions League (or European Cup)'),
 'UEFA European Championship–winning players': ('ctitle','won the Euros'), "UEFA Women's Championship–winning players": ('ctitle','won the Euros'), 'Copa América–winning players': ('ctitle','won the Copa América'),
 'Africa Cup of Nations–winning players': ('ctitle','won the Africa Cup of Nations'), 'UEFA Europa League–winning players': ('ctitle','won the Europa League (or UEFA Cup)'),
 "FIFA World Cup–winning players": ('wcwin','won the World Cup'), "FIFA Women's World Cup–winning players": ('wcwin','won the World Cup'),
 "Ballon d'Or winners": ('strophy','won the Ballon d’Or'), "Ballon d'Or Féminin winners": ('strophy','won the Ballon d’Or'), 'FIFA World Player of the Year winners': ('strophy','was named FIFA’s best player of the year'), "The Best FIFA Men's Player winners": ('strophy','was named FIFA’s best player of the year'),
 'Golden Boy winners': ('strophy','won the Golden Boy award (best young player in Europe)'), 'European Golden Shoe winners': ('sboot','won the European Golden Shoe'), 'Pichichi Trophy winners': ('sboot','was La Liga’s top scorer (Pichichi)'),
 "FIFA Men's Century Club": ('scap','played 100 or more games for a national team'), "FIFA Women's Century Club": ('scap','played 100 or more games for a national team'),
 'Major League Soccer All-Stars': ('strophy','was an MLS All-Star'), 'Olympic gold medalists for the United States in soccer': ('ctitle','won Olympic gold in soccer for the United States'),
 'Premier League players': ('league','played in the Premier League'), 'La Liga players': ('league','played in La Liga'), 'Serie A players': ('league','played in Serie A (Italy)'), 'Bundesliga players': ('league','played in the Bundesliga'), 'Ligue 1 players': ('league','played in Ligue 1 (France)'),
 'Major League Soccer players': ('league','played in MLS'), "National Women's Soccer League players": ('league','played in the NWSL'), 'Saudi Pro League players': ('league','played in the Saudi Pro League'), 'UEFA Euro 2024 players': ('strophy','played at Euro 2024'), '2024 Copa América players': ('strophy','played at the 2024 Copa América')}
have = {}
for f in glob.glob(R+'/cat/*.json'): j = json.load(open(f)); have[j['cat']] = [t for t in j['titles'] if not re.match(r'(List of|Category:|Template:|User:|Draft:)', t)]
print('missing categories:', [c for c in CAT if c not in have])
for c, f in CAT.items():
    un = 0
    for t in have.get(c, []):
        if t in byt: byt[t]['c'].add(f)
        else: un += 1
    if have.get(c): print(c, len(have[c]), 'not in our people:', un)
TODO, BOX = [], json.load(open(R+'/infobox.json')) if os.path.exists(R+'/infobox.json') else {}
for c, ts in have.items():
    for a, n in CLUB.items():
        if c == a+' players' or c == a+' footballers':
            add = [byt[t] for t in ts if t in byt and n not in byt[t]['clubs']]
            if LG[n] not in ('W', 'MLS', 'USA') and not re.search(r"Women|W\.F\.C\.|Femen|Lyonnes", a):   # these lists include youth players: see check_added.py
                TODO += [(q['t'], a, n) for q in add if q['n'] >= 13]
                add = [q for q in add if any(a.lower() in x.lower() or re.search(r'\b'+re.escape(n)+r'\b', x) for x in BOX.get(q['t'], []) if not re.search(r' [BC](\]|\|)|\b(II|U-?\d\d|Under|Academy|Castilla|Atlètic|Reserves|Primavera|Next Gen|Futuro)\b', x))]
            for q in add: q['clubs'][n].append(('', ''))
            print(n, len(ts), 'listed,', len(add), 'added from Wikipedia:', [q['name'] for q in sorted(add, key=lambda q: -q['n'])[:6]])
json.dump(TODO, open(R+'/todo.json', 'w'), ensure_ascii=False)
# hand facts: type|label|names
def who(n):  # an exact article title, else the best-known player with that name, else that nickname
    return [byt[n]] if n in byt else sorted(byname.get(key(n), []), key=lambda q: (key(q['name']) != key(n), -q['n']))
for l in lines('hand.txt'):
    if l[0] == 'club':
        for n in l[2].split(';'):
            c = who(n)
            if c: c[0]['clubs'][l[1]].append(('',''))
            else: print('hand club, unknown:', n)
        continue
    for n in l[2].split(';'):
        n = n.strip(); c = who(n)
        if not c: print('hand, unknown player:', n, l[1]); continue
        c[0]['c'].add((l[0], l[1]))
# ---- managers: the player's own dates at the club must overlap (year-only dates run July to June)
def span(s, e):
    s = '' if s.startswith('0') else s; e = '' if e.startswith('0') else e
    a = (s[:4]+'-07-01' if s.endswith('-01-01') else s) or None; b = (e[:4]+'-06-30' if e.endswith('-01-01') else e) or None
    if a and b and b < a: a = s
    return a, b
M = collections.defaultdict(list)
for m, c, a, b in lines('managers.txt'): assert c in LG, c; M[c].append((m, a, b))
for q in P.values():
    if q['f']: continue
    for c, sp in q['clubs'].items():
        for s, e in sp:
            a, b = span(s, e)
            if not a: continue
            if not b: b = '2026-12-31' if q['b'][:4] >= '1986' else a
            for m, x, y in M.get(c, []):
                if a < y and b > x and max(a, x) < min(b, y): q['c'].add(('coach', 'played for manager '+m))
# ---- everything else
LAB5 = ['played in the Premier League','played in La Liga','played in Serie A (Italy)','played in the Bundesliga','played in Ligue 1 (France)']
SHORT = dict(zip(LAB5, ['the Premier League','La Liga','Serie A','the Bundesliga','Ligue 1'])); SHORT['played in MLS'] = 'MLS'
ORD = {'played goalkeeper':'GK','played defender':'DF','played midfielder':'MF','played forward':'FW'}
POSV = {'GK':'is a goalkeeper','DF':'is a defender','MF':'is a midfielder','FW':'is a forward'}; POSW = {'GK':'goalkeeper','DF':'defense','MF':'midfield','FW':'forward'}
def NOTE(q):  # well known enough for the game to build questions on (every other player still counts as an answer)
    n, y = q['n'], q['b'][:4]
    if any(f[0] == 'natl' and 'Japan' in f[1] for f in q['c']): n -= 18   # Japanese players have articles on many small Wikipedias
    if n >= 45 or y >= '1945' and n >= 22: return 1
    us = any(LG[c] in ('MLS', 'W') for c in q['clubs']) or any(f[0] == 'natl' and 'United States' in f[1] for f in q['c'])
    return 1 if y >= '1950' and n >= 13 and (us or q['f'] or q.get('s26') or ('league', 'played in the Premier League') in q['c'] and y >= '1970') else 0
CB = {'United Kingdom':None,'United States':'the United States','Netherlands':'the Netherlands','Kingdom of the Netherlands':'the Netherlands','Kingdom of Denmark':'Denmark',"People's Republic of China":'China','Democratic Republic of the Congo':'DR Congo','Ivory Coast':'the Ivory Coast','Czech Republic':'the Czech Republic','Philippines':'the Philippines','Soviet Union':None}
RIV = [('Barcelona','Real Madrid'),('Real Madrid','Atlético Madrid'),('AC Milan','Inter Milan'),('Inter Milan','Juventus'),('Manchester United','Manchester City'),('Manchester United','Liverpool'),('Liverpool','Everton'),('Arsenal','Tottenham'),('Arsenal','Chelsea'),('Chelsea','Tottenham'),('Bayern Munich','Borussia Dortmund'),('Roma','Lazio'),('Boca Juniors','River Plate'),('Ajax','Feyenoord'),('Benfica','Porto'),('Celtic','Rangers'),('Paris Saint-Germain','Marseille'),('Galatasaray','Fenerbahçe'),('the LA Galaxy','LAFC'),('Club América','Chivas (Guadalajara)'),('Manchester United','Leeds United')]
RIV = {frozenset(x): x for x in RIV}
big = collections.Counter(c for q in P.values() if NOTE(q) for c in q['clubs']); top = {c for c, _ in big.most_common(34)}; top16 = {c for c, _ in big.most_common(16)}
for q in P.values():
    c = q['c']; C = sorted(q['clubs']); w = q['f']
    for t in C:
        c.add(('team', 'played for '+t))
        if LG[t] == 'MLS': c.add(('league', 'played in MLS'))
        if LG[t] == 'W': c.add(('league', 'played in the NWSL'))
        if t in top16:
            for p in q['pos']: c.add(('posteam', f'played {POSW[p]} for {t}'))
    for a, b in itertools.combinations(C, 2):
        r = RIV.get(frozenset((a, b)))
        if r: c.add(('rival', f'played for both {r[0]} and {r[1]}'))
        elif a in top and b in top: c.add(('both', f'played for both {a} and {b}'))
    for p in q['pos']: c.add(('pos', POSV[p]))
    ls = [l for l in SHORT if ('league', l) in c]
    for a, b in itertools.combinations(ls, 2): c.add(('lboth', f'played in both {SHORT[a]} and {SHORT[b]}'))
    if len([l for l in ls if l in LAB5]) >= 3: c.add(('lboth', 'played in 3 or more of Europe’s top 5 leagues (England, Spain, Italy, Germany, France)'))
    for n in q['bc']:
        n = CB.get(n, n)
        if n in NATS or n in ('Suriname','Zambia','Zimbabwe','Kenya','Belarus','Lithuania','Latvia','Estonia','Mozambique','Guinea-Bissau','Sierra Leone','Lebanon','Syria','Luxembourg','Kosovo','Cuba','Guatemala','Thailand','Philippines','Congo','Benin','Moldova','Kazakhstan','the Gambia','The Gambia','Uganda'): c.add(('bplace', 'was born in '+n))
    nm = q['name']
    for t, k, lab in name_cats(nm):
        if t == 'hyph' and (c & {('natl', x) for x in ('South Korea','China')} or set(q['bc']) & {'South Korea','North Korea','Taiwan',"People's Republic of China"}): continue   # the hyphen is in the given name
        if t in ('word','hyph','allit'): c.add((t, lab+' (like Marco Materazzi)' if t == 'allit' else lab))
    if lastfirst(nm): c.add(('word', 'has a last name that is also a first name'))
    if len(nm.split()) == 1 and '-' not in nm and q['b'][:4] >= '1920': c.add(('oneword', 'goes by just one name (like Pelé)'))
    q['c'] = {('natl', NL(l)) if t == 'natl' else (t, l) for t, l in c}
keep = [q for q in P.values() if q['c'] and (q['n'] >= 3 or q.get('wc') or q['b'][:4] >= '1980') and key(q['name'])]
cnt, nc = collections.Counter(), collections.Counter()
for q in keep:
    for f in q['c']: cnt[f] += 1; nc[f] += NOTE(q)
MIN = {'team':6,'natl':5,'both':5,'rival':3,'posteam':8,'bplace':6,'lboth':8,'coach':12,'wcnum':8,'word':10}
cats = [f for f in sorted(cnt) if nc[f] >= MIN.get(f[0], 4)]
old = json.load(open(OUT)) if os.path.exists(OUT) else None
if old:
    oc = [tuple(x) for x in old['cats']]; cats = oc+[f for f in cats if f not in set(oc)]
cid = {f: i for i, f in enumerate(cats)}; players = []; famous = {key(q['name']) for q in keep if NOTE(q)}
for q in sorted(keep, key=lambda q: (-NOTE(q), -q['n'], q['name'])):
    ids = sorted(cid[f] for f in q['c'] if f in cid)
    if not ids: continue
    al = []; base = key(q['name'])
    a0 = asc(q['name'])
    if a0 != ''.join(ch for ch in unicodedata.normalize('NFKD', q['name']) if not unicodedata.combining(ch)): al.append(a0)
    if q['n'] >= 12:
        for a in sorted(q['alt'], key=len):
            k = key(a)
            if k and k not in base and k not in famous and len(a.split()) <= 3 and len(al) < 4 and re.match(r'^[\x20-\u024f’]+$', a) and k not in {key(x) for x in al}: al.append(asc(a))
    row = [q['name'], 'born '+q['b'][:4] if q['b'][:4].isdigit() else '', '/'.join(p for p in ('GK','DF','MF','FW') if p in q['pos']) or 'Player', NOTE(q), ids]
    if al: row.append(', '.join(al))
    players.append(row)
if old:  # saved games point at players by position in this list: known players stay where they were, new ones go on the end
    new_ = collections.defaultdict(list)
    for r in players: new_[(r[0], r[1])].append(r)
    kept = [new_[(r[0], r[1])].pop(0) if new_[(r[0], r[1])] else r for r in old['players']]
    left = {id(r) for l in new_.values() for r in l}; players = kept+[r for r in players if id(r) in left]
if old and old.get('op'): op = old['op']
else:
    t = ['Barcelona','Manchester United','Real Madrid','Liverpool','the LA Galaxy','Arsenal','Juventus','Chelsea','Paris Saint-Germain','Manchester City','Inter Miami','AC Milan','Bayern Munich','Tottenham','Inter Milan','Atlético Madrid','Everton','Borussia Dortmund','Leicester City','Ajax','the New York Red Bulls','Roma','Newcastle United','Benfica','Aston Villa','Napoli','West Ham','Porto','the Seattle Sounders','Monaco','Leeds United','Celtic','D.C. United','Sevilla','Marseille','Rangers','Valencia','LAFC','Bayer Leverkusen','Lyon','Toronto FC','Boca Juniors','Fulham','Atlanta United','Galatasaray','Lazio','Wolves','Santos','Sporting CP','Club América','Crystal Palace']
    n = ['the United States','Brazil','England','Argentina','France','Spain','Mexico','Italy','Portugal','the Netherlands','Belgium','Uruguay','Croatia','Colombia','Nigeria','Canada','Sweden','Scotland','the Ivory Coast','Japan','Denmark','Morocco','Senegal','Switzerland','Poland','Ghana','Australia','Chile','South Korea','Wales','Norway','Cameroon','Turkey','Ireland','Austria','Paraguay','Costa Rica']
    lab = {f[1] for f in cats}; t = ['played for '+x for x in t]; n = [NL(x) for x in n]; t, n = [x for x in t if x in lab], [x for x in n if x in lab]
    for l in (t, n):
        if len(l) % 2 == 0: l.pop()
    # daily number d opens with t[2d] (even days) or n[2d] (odd days), wrapping round: lay the lists out so soccer's first day (6) starts at the top
    def lay(l, d0): o = [None]*len(l); [o.__setitem__((2*(d0+2*i)) % len(l), x) for i, x in enumerate(l)]; return o
    t, n = lay(t, 6), lay(n, 7); assert all(t) and all(n)
    op = {'team': t, 'col': n}
json.dump({'sport':'soccer','cats':[list(f) for f in cats],'players':players,'c0':old['c0'] if old else len(cats),'noera':1,'op':op}, open(OUT,'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))
print(len(players),'players',sum(p[3] for p in players),'well known',len(cats),'categories',os.path.getsize(OUT),'bytes; openers',len(op['team']),len(op['col']))
tt = collections.defaultdict(list)
for f in cats: tt[f[0]].append((f[1], nc[f], cnt[f]))
json.dump(tt, open(R+'/report.json','w'), ensure_ascii=False)

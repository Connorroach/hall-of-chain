"""Basketball: turns coaches/stints_basketball.txt (every college job from Wikipedia, incl. assistant) into
coaches/college_basketball_assist.txt (game school label | season-ending years), which college_coaches_nba.py also reads.
Wikipedia years run start-end (1971-2000 = 1971-72 to 1999-2000 = ending 1972-2000). High school / NBA jobs are skipped.
Usage: python3 assistant_coaches_nba.py <repo>"""
import json, os, re, sys
repo = sys.argv[1]; D = os.path.dirname(__file__)
d = json.load(open(f'{repo}/data/basketball.json'))
gcol = {c[1][8:] for c in d['cats'] if c[0] == 'col' and c[1].startswith('went to ')}
ALIAS = {'Pittsburgh': 'Pitt', 'Miami (FL)': 'Miami', 'UConn': 'UConn', 'Connecticut': 'UConn', 'North Carolina': 'UNC', 'Massachusetts': 'UMass',
         'Southern California': 'USC', 'Louisiana State': 'LSU', 'Brigham Young': 'BYU', 'Nevada-Las Vegas': 'UNLV', 'Texas-El Paso': 'UTEP'}
# another school or a pro team whose name starts like one of ours: Florida Atlantic is not Florida, Miami (OH) is not Miami (FL)
NOT = re.compile(r'Atlantic|Gulf Coast|\(OH\)|\(PA\)|Kingsville|Abbey|Jefferson|Northwestern State|Shock')
def school(label, link):
    if NOT.search(label): return None
    for s in (label, link):
        s = re.sub(r"\s+(men's\s+)?basketball$", '', s.strip()); s = ALIAS.get(s, s); w = s.split()
        for k in range(len(w), 0, -1):
            t = ALIAS.get(' '.join(w[:k]), ' '.join(w[:k]))
            if t in gcol: return t
    return None
out = []; skip = set()
for l in open(os.path.join(D, 'coaches/stints_basketball.txt'), encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    coach, label, link, ys, role = [x.strip() for x in l.split(' | ')]
    if re.search(r'\bHS\b|High School|Academy|NBA|\b(Celtics|Lakers|Knicks|Nets|Bulls|Pistons|Pacers|Hawks|Heat|Magic|Hornets|Wizards|Bucks|Cavaliers|Raptors|76ers|Grizzlies|Spurs|Rockets|Mavericks|Pelicans|Thunder|Nuggets|Jazz|Suns|Kings|Clippers|Warriors|Trail Blazers|Timberwolves|SuperSonics)\b', label + ' ' + link):
        continue
    sch = school(label, link)
    if not sch: skip.add(label); continue
    a, b = map(int, ys.split('-')); a2 = a + 1 if b > a else a
    out.append(f'{coach} | {sch} | {a2}-{b}')
open(os.path.join(D, 'coaches/college_basketball_assist.txt'), 'w').write('# from stints_basketball.txt (Wikipedia, every college job incl. assistant): coach | school | season-ending years\n' + '\n'.join(sorted(set(out))) + '\n')
print(len(set(out)), 'college jobs; schools not in the game:', sorted(skip)[:40])

"""Famous movies the data lacked (daily check 2026-12-21: Bond, Leone, Godzilla, Polanski, Raimi...). Adds each film with year, director, cast, studio, genre,
source and Oscar facts, using only categories that already exist (no new questions). Idempotent.
Usage: python3 2026-12-21-movies-hand.py <repo>"""
import json, re, sys, unicodedata
repo = sys.argv[1]
def nz(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')).strip()
W, N, BP = 'won', 'nom', 'bp'
# title, year, director, cast, studio, genres, based-on, oscars, aliases, series
F = [
('Dr. No', '1962', 'Terence Young', ['Sean Connery', 'Ursula Andress', 'Joseph Wiseman', 'Jack Lord'], '', ['spy movie', 'action movie', 'thriller'], ['novel or book'], [], ['Doctor No'], ['is a James Bond movie']),
('From Russia with Love', '1963', 'Terence Young', ['Sean Connery', 'Daniela Bianchi', 'Robert Shaw', 'Lotte Lenya'], '', ['spy movie', 'action movie', 'thriller'], ['novel or book', 'sequel'], [], [], ['is a James Bond movie']),
('Goldfinger', '1964', 'Guy Hamilton', ['Sean Connery', 'Honor Blackman', 'Gert Fröbe'], '', ['spy movie', 'action movie', 'thriller'], ['novel or book', 'sequel'], [W], [], ['is a James Bond movie']),
('Thunderball', '1965', 'Terence Young', ['Sean Connery', 'Claudine Auger', 'Adolfo Celi'], '', ['spy movie', 'action movie', 'thriller'], ['novel or book', 'sequel'], [W], [], ['is a James Bond movie']),
('Tomorrow Never Dies', '1997', 'Roger Spottiswoode', ['Pierce Brosnan', 'Jonathan Pryce', 'Michelle Yeoh', 'Teri Hatcher', 'Judi Dench'], 'Metro-Goldwyn-Mayer', ['spy movie', 'action movie', 'thriller'], ['sequel'], [], [], ['is a James Bond movie']),
('Die Another Day', '2002', 'Lee Tamahori', ['Pierce Brosnan', 'Halle Berry', 'Rosamund Pike', 'Toby Stephens', 'Judi Dench'], 'Metro-Goldwyn-Mayer', ['spy movie', 'action movie', 'thriller'], ['sequel'], [], [], ['is a James Bond movie']),
('A Fistful of Dollars', '1964', 'Sergio Leone', ['Clint Eastwood', 'Gian Maria Volonté'], '', ['western'], [], [], [], []),
('For a Few Dollars More', '1965', 'Sergio Leone', ['Clint Eastwood', 'Lee Van Cleef', 'Gian Maria Volonté'], '', ['western', 'action movie'], ['sequel'], [], [], []),
('Godzilla', '1954', 'Ishirō Honda', ['Takashi Shimura', 'Akira Takarada'], '', ['sci-fi movie', 'horror movie', 'disaster movie'], [], [], ['Gojira'], ['is part of the Godzilla franchise']),
('Godzilla Minus One', '2023', 'Takashi Yamazaki', ['Ryunosuke Kamiki', 'Minami Hamabe'], '', ['sci-fi movie', 'drama', 'disaster movie'], [], [W], [], ['is part of the Godzilla franchise']),
('Shin Godzilla', '2016', 'Hideaki Anno', [], '', ['sci-fi movie', 'disaster movie'], [], [], [], ['is part of the Godzilla franchise']),
('King Kong vs. Godzilla', '1962', 'Ishirō Honda', [], '', ['sci-fi movie'], [], [], [], ['is part of the Godzilla franchise']),
('The Pianist', '2002', 'Roman Polanski', ['Adrien Brody', 'Thomas Kretschmann'], '', ['drama', 'war movie', 'biopic'], ['true story', 'novel or book'], [W, N], [], []),
('Repulsion', '1965', 'Roman Polanski', ['Catherine Deneuve'], '', ['horror movie', 'thriller'], [], [], [], []),
('Tess', '1979', 'Roman Polanski', ['Nastassja Kinski'], '', ['drama', 'romance'], ['novel or book'], [W, N], [], []),
('Darkman', '1990', 'Sam Raimi', ['Liam Neeson', 'Frances McDormand'], 'Universal', ['superhero movie', 'action movie'], [], [], [], []),
('A Simple Plan', '1998', 'Sam Raimi', ['Bill Paxton', 'Billy Bob Thornton', 'Bridget Fonda'], 'Paramount', ['crime movie', 'thriller', 'drama'], ['novel or book'], [N], [], []),
('For Love of the Game', '1999', 'Sam Raimi', ['Kevin Costner', 'Kelly Preston', 'John C. Reilly'], 'Universal', ['sports movie', 'romance', 'drama'], ['novel or book'], [], [], []),
('El Mariachi', '1992', 'Robert Rodriguez', ['Carlos Gallardo'], 'Columbia Pictures', ['action movie'], [], [], [], []),
('Planet Terror', '2007', 'Robert Rodriguez', ['Rose McGowan', 'Freddy Rodriguez', 'Josh Brolin'], '', ['horror movie', 'action movie'], [], [], [], []),
('The Foreigner', '2017', 'Martin Campbell', ['Jackie Chan', 'Pierce Brosnan'], '', ['action movie', 'thriller'], ['novel or book'], [], [], []),
('The Protégé', '2021', 'Martin Campbell', ['Maggie Q', 'Michael Keaton', 'Samuel L. Jackson'], 'Lionsgate', ['action movie', 'thriller'], [], [], ['The Protege'], []),
('(500) Days of Summer', '2009', 'Marc Webb', ['Joseph Gordon-Levitt', 'Zooey Deschanel', 'Chloë Grace Moretz'], '', ['romance', 'comedy', 'drama'], [], [], ['500 Days of Summer'], []),
('Brick', '2005', 'Rian Johnson', ['Joseph Gordon-Levitt', 'Nora Zehetner', 'Lukas Haas'], '', ['mystery', 'crime movie', 'film noir'], [], [], [], []),
('The Brothers Bloom', '2008', 'Rian Johnson', ['Adrien Brody', 'Rachel Weisz', 'Mark Ruffalo', 'Rinko Kikuchi'], '', ['comedy', 'crime movie'], [], [], [], []),
('Frost/Nixon', '2008', 'Ron Howard', ['Frank Langella', 'Michael Sheen', 'Kevin Bacon', 'Sam Rockwell', 'Oliver Platt', 'Rebecca Hall'], 'Universal', ['drama', 'historical movie', 'political movie'], ['play or stage musical', 'true story'], [N], ['Frost Nixon'], []),
('The Queen', '2006', 'Stephen Frears', ['Helen Mirren', 'Michael Sheen', 'James Cromwell'], '', ['drama', 'biopic'], ['true story'], [W, N], [], []),
('Tron: Legacy', '2010', 'Joseph Kosinski', ['Jeff Bridges', 'Garrett Hedlund', 'Olivia Wilde', 'Michael Sheen'], '', ['sci-fi movie', 'action movie'], ['sequel'], [N], ['Tron Legacy'], []),
('Martha Marcy May Marlene', '2011', 'Sean Durkin', ['Elizabeth Olsen', 'John Hawkes', 'Sarah Paulson'], '', ['thriller', 'drama'], [], [], [], []),
('Ingrid Goes West', '2017', 'Matt Spicer', ['Aubrey Plaza', 'Elizabeth Olsen', "O'Shea Jackson Jr."], '', ['comedy', 'thriller'], [], [], [], []),
('Another Round', '2020', 'Thomas Vinterberg', ['Mads Mikkelsen'], '', ['comedy', 'drama'], [], [W, N], ['Druk'], []),
('The Hunt', '2012', 'Thomas Vinterberg', ['Mads Mikkelsen'], '', ['drama'], [], [N], ['Jagten'], []),
('Affliction', '1997', 'Paul Schrader', ['Nick Nolte', 'James Coburn', 'Sissy Spacek', 'Willem Dafoe'], '', ['drama', 'crime movie'], ['novel or book'], [W, N], [], []),
('Our Man Flint', '1966', 'Daniel Mann', ['James Coburn', 'Lee J. Cobb'], '20th Century Fox', ['spy movie', 'comedy', 'action movie'], [], [], [], []),
('The Raven', '2012', 'James McTeigue', ['John Cusack', 'Luke Evans', 'Alice Eve'], '', ['thriller', 'mystery', 'horror movie'], [], [], [], []),
('28 Years Later: The Bone Temple', '2026', 'Nia DaCosta', ['Ralph Fiennes', "Jack O'Connell", 'Alfie Williams'], 'Columbia Pictures', ['horror movie'], ['sequel'], [], [], []),
('About Last Night', '1986', 'Edward Zwick', ['Rob Lowe', 'Demi Moore', 'Jim Belushi', 'Elizabeth Perkins'], '', ['romance', 'comedy', 'drama'], ['play or stage musical'], [], [], []),
]
d = json.load(open(f'{repo}/data/movies.json')); C = d['cats']
lab = {l: i for i, (t, l) in enumerate(C)}
ix = {}
for i, p in enumerate(d['players']): ix.setdefault((nz(p[0]), str(p[1])), i)
def add(p, l):
    i = lab.get(l)
    if i is not None and i not in p[4]: p[4].append(i); p[4].sort()
n = 0
for t, y, dr, cast, co, gen, bas, osc, al, ser in F:
    if (nz(t), y) in ix: continue
    p = [t, y, 'Dir. ' + dr, 1, []]
    if al: p.append(' / '.join(al))
    add(p, 'was directed by ' + dr)
    for c in cast: add(p, 'stars ' + c)
    if co: add(p, 'was made or released by ' + co)
    for g in gen: add(p, g if g.startswith('is ') else ('is ' + g if g == 'animated' else ('is an ' if g[0] in 'aeiou' else 'is a ') + g))
    for b in bas: add(p, 'is a remake' if b == 'remake' else 'is a sequel' if b == 'sequel' else 'is based on a ' + b)
    if W in osc: add(p, 'won at least one Oscar')
    if N in osc or W in osc: add(p, 'was nominated for at least one Oscar')
    if BP in osc: add(p, 'won Best Picture at the Oscars')
    for s in ser: add(p, s)
    add(p, 'came out in the %ds' % (int(y) // 10 * 10)); add(p, 'came out in ' + y)
    tt = re.sub(r'^(The|A|An) ', '', t); add(p, 'has a title starting with %s (ignoring The, A or An)' % tt[0].upper())
    if t.startswith('The '): add(p, 'has a title starting with "The"')
    if len(t.split()) == 1: add(p, 'has a one-word title')
    for l in lab:
        m = re.match(r'has "(\w+)" in the title', l)
        if m and m.group(1).lower() in nz(t).split(): add(p, l)
    d['players'].append(p); n += 1
    print(t, '|', '; '.join(C[i][1] for i in p[4]))
open(f'{repo}/data/movies.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); print('added', n)

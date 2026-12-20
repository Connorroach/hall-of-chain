"""Famous movies the data lacked (promo-day pass 2026-12-20). Adds each film with year, director, cast, studio, genre,
source and Oscar facts, using only categories that already exist (no new questions). Idempotent.
Usage: python3 2026-12-20-movies-hand.py <repo>"""
import json, re, sys, unicodedata
repo = sys.argv[1]
def nz(s): return re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFD', str(s)).encode('ascii', 'ignore').decode().lower().replace('&', 'and')).strip()
W, N, BP = 'won', 'nom', 'bp'
# title, year, director, cast, studio, genres, based-on, oscars, aliases
F = [
('The Prestige', '2006', 'Christopher Nolan', ['Hugh Jackman', 'Christian Bale', 'Michael Caine', 'Scarlett Johansson', 'Rebecca Hall', 'Andy Serkis', 'David Bowie'], 'Warner Bros.', ['mystery', 'thriller', 'sci-fi movie', 'drama'], ['novel or book'], [N], []),
('The Grand Budapest Hotel', '2014', 'Wes Anderson', ['Ralph Fiennes', 'Tony Revolori', 'Saoirse Ronan', 'Adrien Brody', 'Willem Dafoe', 'Jeff Goldblum', 'Edward Norton', 'Bill Murray', 'Tilda Swinton', 'Owen Wilson', 'Jude Law', 'F. Murray Abraham', 'Léa Seydoux', 'Harvey Keitel', 'Jason Schwartzman'], '', ['comedy'], [], [W, N], []),
('Minority Report', '2002', 'Steven Spielberg', ['Tom Cruise', 'Colin Farrell', 'Samantha Morton', 'Max von Sydow'], '20th Century Fox', ['sci-fi movie', 'action movie', 'thriller', 'mystery'], [], [N], []),
('Billy Elliot', '2000', 'Stephen Daldry', ['Jamie Bell', 'Julie Walters'], 'Universal', ['drama', 'comedy', 'dance movie'], [], [N], []),
('Sense and Sensibility', '1995', 'Ang Lee', ['Emma Thompson', 'Kate Winslet', 'Hugh Grant', 'Alan Rickman'], 'Columbia Pictures', ['drama', 'romance'], ['novel or book'], [W, N], []),
('Hamlet', '1948', 'Laurence Olivier', ['Laurence Olivier', 'Jean Simmons'], '', ['drama'], ['play or stage musical'], [W, N, BP], []),
('Tom Jones', '1963', 'Tony Richardson', ['Albert Finney', 'Susannah York'], '', ['comedy'], ['novel or book'], [W, N, BP], []),
('Mickey 17', '2025', 'Bong Joon-ho', ['Robert Pattinson', 'Naomi Ackie', 'Steven Yeun', 'Toni Collette', 'Mark Ruffalo'], 'Warner Bros.', ['sci-fi movie', 'comedy'], ['novel or book'], [], []),
('Begin Again', '2013', 'John Carney', ['Keira Knightley', 'Mark Ruffalo', 'Adam Levine', 'Hailee Steinfeld', 'Catherine Keener'], '', ['comedy', 'drama', 'romance'], [], [N], []),
('Just Like Heaven', '2005', 'Mark Waters', ['Reese Witherspoon', 'Mark Ruffalo', 'Jon Heder'], '', ['romance', 'comedy', 'fantasy movie'], ['novel or book'], [], []),
('You Can Count on Me', '2000', 'Kenneth Lonergan', ['Laura Linney', 'Mark Ruffalo', 'Matthew Broderick'], '', ['drama'], [], [N], []),
('The Idea of You', '2024', 'Michael Showalter', ['Anne Hathaway', 'Nicholas Galitzine'], '', ['romance', 'comedy'], ['novel or book'], [], []),
("Valentine's Day", '2010', 'Garry Marshall', ['Jessica Alba', 'Jessica Biel', 'Bradley Cooper', 'Patrick Dempsey', 'Jamie Foxx', 'Jennifer Garner', 'Topher Grace', 'Anne Hathaway', 'Ashton Kutcher', 'Queen Latifah', 'Taylor Lautner', 'Shirley MacLaine', 'Emma Roberts', 'Julia Roberts', 'Taylor Swift'], 'Warner Bros.', ['romance', 'comedy'], [], [], []),
('Angels & Demons', '2009', 'Ron Howard', ['Tom Hanks', 'Ewan McGregor', 'Stellan Skarsgård'], 'Columbia Pictures', ['mystery', 'thriller'], ['novel or book', 'sequel'], [], ['Angels and Demons']),
('That Thing You Do!', '1996', 'Tom Hanks', ['Tom Everett Scott', 'Liv Tyler', 'Steve Zahn', 'Tom Hanks', 'Charlize Theron'], '20th Century Fox', ['comedy'], [], [N], []),
('Finch', '2021', 'Miguel Sapochnik', ['Tom Hanks', 'Caleb Landry Jones'], '', ['sci-fi movie', 'drama'], [], [], []),
('Amistad', '1997', 'Steven Spielberg', ['Morgan Freeman', 'Anthony Hopkins', 'Matthew McConaughey', 'Djimon Hounsou'], '', ['historical movie', 'drama'], ['true story'], [N], []),
('Eat Drink Man Woman', '1994', 'Ang Lee', [], '', ['drama', 'comedy'], [], [N], []),
('Lust, Caution', '2007', 'Ang Lee', ['Tony Leung Chiu-wai'], '', ['spy movie', 'thriller', 'romance', 'drama'], ['novel or book'], [], []),
('6 Underground', '2019', 'Michael Bay', ['Ryan Reynolds', 'Mélanie Laurent'], 'Netflix', ['action movie'], [], [], ['Six Underground']),
('IF', '2024', 'John Krasinski', ['Ryan Reynolds', 'John Krasinski', 'Steve Carell', 'Phoebe Waller-Bridge'], 'Paramount', ['family movie', 'fantasy movie', 'comedy'], [], [], []),
('Spirited', '2022', 'Sean Anders', ['Will Ferrell', 'Ryan Reynolds', 'Octavia Spencer'], '', ['musical', 'comedy'], [], [], []),
('Woman in Gold', '2015', 'Simon Curtis', ['Helen Mirren', 'Ryan Reynolds', 'Daniel Brühl', 'Katie Holmes'], '', ['drama', 'biopic'], ['true story'], [], []),
('The Voices', '2014', 'Marjane Satrapi', ['Ryan Reynolds', 'Gemma Arterton', 'Anna Kendrick'], 'Lionsgate', ['comedy', 'horror movie'], [], [], []),
('Following', '1998', 'Christopher Nolan', [], '', ['crime movie', 'thriller'], [], [], []),
('The End of the Affair', '1999', 'Neil Jordan', ['Ralph Fiennes', 'Julianne Moore', 'Stephen Rea'], 'Columbia Pictures', ['drama', 'romance'], ['novel or book'], [N], []),
('A Bigger Splash', '2015', 'Luca Guadagnino', ['Tilda Swinton', 'Ralph Fiennes', 'Dakota Johnson', 'Matthias Schoenaerts'], '', ['drama', 'thriller'], ['remake'], [], []),
('The Dig', '2021', 'Simon Stone', ['Carey Mulligan', 'Ralph Fiennes', 'Lily James'], 'Netflix', ['drama', 'historical movie'], ['novel or book', 'true story'], [], []),
('Se7en', '1995', 'David Fincher', ['Brad Pitt', 'Morgan Freeman', 'Gwyneth Paltrow', 'Kevin Spacey'], 'New Line Cinema', ['crime movie', 'thriller', 'mystery'], [], [N], ['Seven']),
('Love Actually', '2003', 'Richard Curtis', ['Hugh Grant', 'Liam Neeson', 'Colin Firth', 'Emma Thompson', 'Alan Rickman', 'Keira Knightley', 'Bill Nighy', 'Laura Linney', 'Martin Freeman', 'Rowan Atkinson', 'Chiwetel Ejiofor'], 'Universal', ['romance', 'comedy'], [], [], []),
('Clueless', '1995', 'Amy Heckerling', ['Alicia Silverstone', 'Paul Rudd', 'Brittany Murphy', 'Stacey Dash'], 'Paramount', ['comedy', 'teen movie'], ['novel or book'], [], []),
('Casino', '1995', 'Martin Scorsese', ['Robert De Niro', 'Sharon Stone', 'Joe Pesci', 'James Woods'], 'Universal', ['crime movie', 'drama'], ['novel or book', 'true story'], [N], []),
("Singin' in the Rain", '1952', 'Stanley Donen', ['Gene Kelly', 'Debbie Reynolds', "Donald O'Connor"], 'Metro-Goldwyn-Mayer', ['musical', 'comedy', 'romance'], [], [N], ["Singing in the Rain"]),
('The Wizard of Oz', '1939', 'Victor Fleming', ['Judy Garland', 'Frank Morgan', 'Ray Bolger', 'Bert Lahr', 'Jack Haley', 'Margaret Hamilton'], 'Metro-Goldwyn-Mayer', ['fantasy movie', 'musical', 'family movie', 'adventure movie'], ['novel or book'], [W, N], []),
("Breakfast at Tiffany's", '1961', 'Blake Edwards', ['Audrey Hepburn', 'George Peppard', 'Mickey Rooney'], 'Paramount', ['romance', 'comedy'], ['novel or book'], [W, N], []),
('O Brother, Where Art Thou?', '2000', 'Joel Coen', ['George Clooney', 'John Turturro', 'Tim Blake Nelson', 'Holly Hunter', 'John Goodman'], 'Universal', ['comedy', 'crime movie', 'adventure movie', 'musical'], [], [N], []),
('Spirited Away', '2001', 'Hayao Miyazaki', [], '', ['animated', 'fantasy movie', 'family movie'], [], [W, N], []),
('Trainspotting', '1996', 'Danny Boyle', ['Ewan McGregor', 'Jonny Lee Miller', 'Robert Carlyle', 'Kelly Macdonald'], '', ['drama', 'comedy', 'crime movie'], ['novel or book'], [N], []),
('Amélie', '2001', 'Jean-Pierre Jeunet', ['Audrey Tautou'], '', ['romance', 'comedy'], [], [N], ['Amelie']),
("Pan's Labyrinth", '2006', 'Guillermo del Toro', ['Ivana Baquero', 'Sergi López', 'Maribel Verdú', 'Doug Jones'], '', ['fantasy movie', 'war movie', 'drama', 'horror movie'], [], [W, N], []),
('City of God', '2002', 'Fernando Meirelles', [], '', ['crime movie', 'drama'], ['novel or book', 'true story'], [N], []),
('Old School', '2003', 'Todd Phillips', ['Luke Wilson', 'Will Ferrell', 'Vince Vaughn', 'Ellen Pompeo', 'Jeremy Piven'], '', ['comedy'], [], [], []),
('Dodgeball: A True Underdog Story', '2004', 'Rawson Marshall Thurber', ['Vince Vaughn', 'Ben Stiller', 'Christine Taylor', 'Justin Long'], '20th Century Fox', ['comedy', 'sports movie'], [], [], ['Dodgeball']),
('Saltburn', '2023', 'Emerald Fennell', ['Barry Keoghan', 'Jacob Elordi', 'Rosamund Pike', 'Richard E. Grant', 'Carey Mulligan'], 'Metro-Goldwyn-Mayer', ['thriller', 'comedy', 'drama'], [], [], []),
('Rudy', '1993', 'David Anspaugh', ['Sean Astin', 'Ned Beatty', 'Charles S. Dutton', 'Jon Favreau', 'Vince Vaughn'], '', ['sports movie', 'drama', 'biopic'], ['true story'], [], []),
('The Sandlot', '1993', 'David Mickey Evans', ['Karen Allen', 'Denis Leary', 'James Earl Jones'], '20th Century Fox', ['sports movie', 'comedy', 'family movie'], [], [], ['Sandlot']),
('Major League', '1989', 'David S. Ward', ['Tom Berenger', 'Charlie Sheen', 'Corbin Bernsen', 'Wesley Snipes', 'Rene Russo'], 'Paramount', ['sports movie', 'comedy'], [], [], []),
('Slap Shot', '1977', 'George Roy Hill', ['Paul Newman'], 'Universal', ['sports movie', 'comedy'], [], [], []),
('Miracle', '2004', "Gavin O'Connor", ['Kurt Russell', 'Patricia Clarkson'], '', ['sports movie', 'drama', 'historical movie'], ['true story'], [], []),
('Friday Night Lights', '2004', 'Peter Berg', ['Billy Bob Thornton', 'Lucas Black', 'Garrett Hedlund', 'Derek Luke', 'Tim McGraw'], 'Universal', ['sports movie', 'drama'], ['novel or book', 'true story'], [], []),
('The Waterboy', '1998', 'Frank Coraci', ['Adam Sandler', 'Kathy Bates', 'Henry Winkler', 'Fairuza Balk'], '', ['sports movie', 'comedy'], [], [], ['Waterboy']),
('Glory Road', '2006', 'James Gartner', ['Josh Lucas', 'Derek Luke', 'Jon Voight'], '', ['sports movie', 'drama'], ['true story'], [], []),
('He Got Game', '1998', 'Spike Lee', ['Denzel Washington', 'Milla Jovovich', 'Rosario Dawson'], '', ['sports movie', 'drama'], [], [], []),
("White Men Can't Jump", '1992', 'Ron Shelton', ['Woody Harrelson', 'Wesley Snipes', 'Rosie Perez'], '20th Century Fox', ['sports movie', 'comedy'], [], [], []),
('Hustle', '2022', 'Jeremiah Zagar', ['Adam Sandler', 'Queen Latifah', 'Ben Foster', 'Robert Duvall'], 'Netflix', ['sports movie', 'drama'], [], [], []),
('Million Dollar Arm', '2014', 'Craig Gillespie', ['Jon Hamm', 'Bill Paxton', 'Alan Arkin', 'Lake Bell'], '', ['sports movie', 'drama', 'biopic'], ['true story'], [], []),
('Emilia Pérez', '2024', 'Jacques Audiard', ['Zoe Saldaña', 'Karla Sofía Gascón', 'Selena Gomez'], 'Netflix', ['musical', 'crime movie', 'drama'], ['novel or book'], [W, N], ['Emilia Perez']),
]
d = json.load(open(f'{repo}/data/movies.json')); C = d['cats']
lab = {l: i for i, (t, l) in enumerate(C)}
ix = {}
for i, p in enumerate(d['players']): ix.setdefault((nz(p[0]), str(p[1])), i)
def add(p, l):
    i = lab.get(l)
    if i is not None and i not in p[4]: p[4].append(i); p[4].sort()
# fix a junk title
for p in d['players']:
    if p[0] == 'Goonies, The': p[0] = 'The Goonies'; p[5:] = ['Goonies']
n = 0
for t, y, dr, cast, co, gen, bas, osc, al in F:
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

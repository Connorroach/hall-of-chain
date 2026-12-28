"""Structure fixes for the daily check of 2026-12-28/29. Safe to run again; never adds or renames a category.
 movies: Oscar winners that lacked "won at least one Oscar" (names from Wikipedia's list of Academy Award-winning films), every film with an
         Oscar for a category or Best Picture also counts as a winner and a nominee, and two wrong years (My Left Foot, Dangerous Animals).
 heroes: first appearances that were blank.
Usage: python3 2026-12-28-structure.py <repo>, after apply_fixes.py with 2026-12-28.txt and before 2026-12-22-merge.py (animals)."""
import json, re, sys
repo = sys.argv[1]
def load(s): return json.load(open(f'{repo}/data/{s}.json'))
def save(s, d): open(f'{repo}/data/{s}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

d = load('movies'); lab = {l: i for i, (_, l) in enumerate(d['cats'])}; n = 0
WINNERS = """Frankenstein 2025|Hamnet 2025|Weapons 2025|F1 2025|A Real Pain 2024|The Holdovers 2023|RRR 2022|CODA 2021|The Eyes of Tammy Faye 2021|No Time to Die 2021|West Side Story 2021|Belfast 2021|The Power of the Dog 2021|King Richard 2021|Nomadland 2021|Minari 2021|Mank 2020|Sound of Metal 2020|Ma Rainey's Black Bottom 2020|Rocketman 2019|Vice 2018|BlacKkKlansman 2018|American Sniper 2014|Selma 2014|Skyfall 2012|Zero Dark Thirty 2012|The Muppets 2011|The King's Speech 2010|La Vie en rose 2007|Once 2007|Letters from Iwo Jima 2006|Pirates of the Caribbean: Dead Man's Chest 2006|Hustle & Flow 2005|Wallace & Gromit: The Curse of the Were-Rabbit 2005|8 Mile 2002|A Beautiful Mind 2001|Pearl Harbor 2001|Wonder Boys 2000|U-571 2000|Tarzan 1999|The Prince of Egypt 1998|Evita 1996|The Ghost and the Darkness 1996|Bullets over Broadway 1994|Dances with Wolves 1990|The Hunt for Red October 1990|Indiana Jones and the Last Crusade 1989|Working Girl 1988|Top Gun 1986|White Nights 1985|The River 1984|Flashdance 1983|Return of the Jedi 1983|The Black Stallion 1979|Thank God It's Friday 1978|Superman 1978|You Light Up My Life 1977|A Star is Born 1976|Logan's Run 1976|One Flew Over the Cuckoo's Nest 1975|Nashville 1975|Shaft 1971|Lovers and Other Strangers 1970|Woodstock 1970|The Thomas Crown Affair 1968|Planet of the Apes 1968|The Graduate 1967|The Great Race 1965|The Sandpiper 1965|All Quiet on the Western Front 1930|The Awful Truth 1937|Bicycle Thieves 1948|The Big Broadcast of 1938 1938|The Broadway Melody 1929|Broken Lance 1954|Butterfield 8 1960|Calamity Jane 1953|Captain Carey, U.S.A. 1950|The Charge of the Light Brigade 1936|The Circus 1928|Days of Wine and Roses 1962|The Divine Lady 1929|The Garden of Allah 1936|The Gay Divorcee 1934|Giant 1956|Gold Diggers of 1935 1935|The Greatest Show on Earth 1952|The Harvey Girls 1946|Hello, Frisco, Hello 1943|Here Comes the Groom 1951|A Hole in the Head 1959|Holiday Inn 1942|In Which We Serve 1942|It's a Mad, Mad, Mad, Mad World 1963|The Jazz Singer 1927|The Joker Is Wild 1957|Lady Be Good 1941|The Lives of a Bengal Lancer 1935|The Man Who Knew Too Much 1956|Mr. Deeds Goes to Town 1936|Mr. Smith Goes to Washington 1939|Mutiny on the Bounty 1935|Neptune's Daughter 1950|The Paleface 1948|Panic in the Streets 1950|Papa's Delicate Condition 1963|Rashomon 1950|The Search 1948|Skippy 1931|Snow White and the Seven Dwarfs 1937|Song of the South 1946|A Star Is Born 1937|Swing Time 1936|Viva Villa! 1934|Waikiki Wedding 1937|You Can't Take It with You 1938"""
want = {tuple(x.rsplit(' ', 1)) for x in WINNERS.split('|')}
won, nom = lab['won at least one Oscar'], lab['was nominated for at least one Oscar']
awards = {i for i, (t, _) in enumerate(d['cats']) if t in ('oscarcat', 'bp')}
for p in d['players']:
    s = set(p[4])
    if (p[0], p[1]) in want or awards & s: s.add(won)
    if won in s: s.add(nom)
    if s != set(p[4]): p[4] = sorted(s); n += 1
for name, old, new in (('My Left Foot', '1979', '1989'), ('Dangerous Animals', '2005', '2025')):
    for p in d['players']:
        if (p[0], p[1]) == (name, old):
            drop = {lab.get(f'came out in {old}'), lab.get(f'came out in the {old[:3]}0s')}
            p[4] = sorted(set(p[4]) - drop | ({lab.get(f'came out in {new}'), lab.get(f'came out in the {new[:3]}0s')} - {None})); p[1] = new
save('movies', d); print('movies', n, 'Oscar films')

YEARS = {'Air-Walker': 1973, 'Anti-Monitor': 1985, 'Ares': 1966, 'Beyonder': 1984, 'Big Barda': 1971, 'Big Daddy': 2008, 'Boom-Boom': 1985, 'Box (Madison Jeffries)': 1984,
         'Brainiac 5': 1961, 'Bumblebee': 1976, 'Captain Atom': 1960, 'Feral': 1991, 'Fin Fang Foom': 1961, 'Firebird': 1981, 'Firelord': 1975, 'Franklin Richards': 1968,
         'Hercules': 1965, 'Hit-Girl': 2008, 'Hyperion': 1969, 'Kick-Ass': 2008, 'Killer Frost': 1978, 'Leader': 1964, 'Lightning Lad': 1958, 'Machine Man': 1977,
         'Man-Wolf': 1973, 'Maxima': 1989, 'MODOK': 1967, 'Mimic': 1966, 'Multiple Man': 1975, 'Parademon': 1970, 'Pyro': 1981, 'Red Mist': 2008,
         'Robin (Carrie Kelley)': 1986, 'Sage': 1980, 'Sasquatch': 1979, 'Shadow Lass': 1968, 'Shocker': 1967, 'Shriek': 1993, 'Siryn': 1981, 'Snowbird': 1979,
         'Triplicate Girl': 1961, 'Vibe': 1984, 'Warlock': 1984, 'Wolfsbane': 1982, 'Wonder Man': 1964, 'Firestorm (Jason Rusch)': 2004,
         'Leonardo': 1984, 'Donatello': 1984, 'Michelangelo': 1984, 'Raphael': 1984}
d = load('heroes'); lab = {l: i for i, (_, l) in enumerate(d['cats'])}; n = 0
for p in d['players']:
    if p[0] in YEARS and p[1] == 'Comics':
        y = YEARS[p[0]]; p[1] = f'Debuted {y}'; p[4] = sorted(set(p[4]) | {lab[f'first appeared in the {y // 10 * 10}s']}); n += 1
save('heroes', d); print('heroes', n, 'debut years')

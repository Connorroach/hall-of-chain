"""Superheroes: movie and TV appearances that were refused, through Avengers: Doomsday (December 2026).
MCU = Marvel Studios films and shows plus the Marvel Television shows. Checked against each title's cast list. Safe to re-run.
Usage: python3 scripts/verify/fixes/2026-12-22-heroes.py <repo>, then update SP.heroes.size in index.html."""
import json, sys
path = f"{sys.argv[1]}/data/heroes.json"
MCU, FILM, SHOW = 'has appeared in the Marvel Cinematic Universe', 'has been played by a real actor in a live-action movie or show', 'has appeared in a live-action TV series'
DC, OWN, OWNTV, XMEN = 'has appeared in a live-action DC movie', 'has starred in their own live-action movie', 'has had their own live-action TV series', 'has appeared in an X-Men or Deadpool movie'
ADD = {
    # Avengers: Doomsday, The Fantastic Four: First Steps, Spider-Man films
    'Namora': [MCU, FILM], 'Namor': [FILM], 'Franklin Richards': [MCU, FILM], 'Mole Man': [MCU, FILM], 'Jean Grey': [MCU, FILM], 'Phoenix': [MCU, FILM],
    'J. Jonah Jameson': [MCU, FILM], 'Mary Jane Watson': [MCU, FILM], 'Shocker': [MCU, FILM], 'Tinkerer': [MCU, FILM],
    # Deadpool & Wolverine
    'Colossus': [MCU, FILM, XMEN], 'Negasonic Teenage Warhead': [MCU, FILM, XMEN], 'Azazel': [MCU, FILM, XMEN], 'Lady Deathstrike': [MCU, FILM, XMEN],
    'Psylocke': [MCU, FILM, XMEN], 'Callisto': [MCU, FILM, XMEN], 'Arclight': [MCU, FILM, XMEN], 'Quill': [MCU, FILM, XMEN], 'Blob': [MCU, FILM, XMEN],
    # other MCU films, specials and Disney+ shows
    'Black Knight (Dane Whitman)': [MCU, FILM], 'MODOK': [MCU, FILM], 'Doc Samson': [MCU, FILM], 'Man-Thing': [MCU], 'Watcher': [MCU],
    'Battlestar': [MCU, FILM, SHOW], 'Skaar': [MCU, FILM, SHOW], 'Ronin': [MCU, FILM], 'Storm': [MCU],
    # Agents of S.H.I.E.L.D., Inhumans, Jessica Jones, Luke Cage, Cloak & Dagger
    'Absorbing Man': [MCU, FILM, SHOW], 'Blizzard (Donald Gill)': [MCU, FILM, SHOW], 'Deathlok': [MCU, FILM, SHOW], 'Mockingbird': [MCU, FILM, SHOW],
    'Black Bolt': [MCU, FILM, SHOW], 'Medusa': [MCU, FILM, SHOW], 'Crystal': [MCU, FILM, SHOW], 'Triton': [MCU, FILM, SHOW],
    'Purple Man': [MCU, FILM, SHOW], 'Hellcat': [MCU, FILM, SHOW], 'Diamondback': [MCU, FILM, SHOW],
    'Cloak': [MCU, FILM, SHOW, OWNTV], 'Dagger': [MCU, FILM, SHOW, OWNTV],
    # DC: Superman, Supergirl, Clayface, Lanterns
    'Clayface': [DC, FILM, OWN], 'Lobo': [DC, FILM], 'Supergirl': [DC, FILM, OWN], 'Krypto': [DC], 
    'Hawkgirl': [DC, FILM], 'Guy Gardner': [DC, FILM, SHOW], 'Lex Luthor': [DC, FILM], 'Lois Lane': [DC, FILM],
    'Hal Jordan': [DC, FILM, SHOW, OWNTV], 'Sinestro': [DC, FILM, SHOW], 'Peacemaker': [DC, FILM, SHOW, OWNTV],
}
NEW = [  # famous since Superman (2025) and Lanterns (2026), and not in the data at all
    ['John Stewart', 'Debuted 1971', 'DC', 1, ['first appeared in the 1970s', 'has been a member of the Green Lantern Corps', 'has been a member of the Justice League',
        'can fly', 'is a DC character', 'has appeared in an animated movie', 'has starred in their own animated movie', 'has appeared in an animated TV series', FILM, SHOW, OWNTV], 'Green Lantern'],
    ['Metamorpho', 'Debuted 1965', 'DC', 1, ['first appeared in the 1960s', 'has been a member of the Justice League', 'has been a member of the Outsiders', 'can shapeshift',
        'is a DC character', 'has appeared in an animated TV series', DC, FILM], 'Rex Mason'],
    ['Mister Terrific', 'Debuted 1997', 'DC', 1, ['first appeared in the 1990s', 'has been a member of the Justice League', 'has been a member of the Justice Society',
        'has no superpowers (just skills, gadgets or money)', 'has "Mister" in their name', 'is a DC character', 'has appeared in an animated TV series', DC, FILM], 'Michael Holt'],
]
d = json.load(open(path, encoding='utf-8'))
at = {c[1]: i for i, c in enumerate(d['cats'])}
used, n = set(), 0
for p in d['players']:
    more = {at[l] for l in ADD.get(p[0], [])} - set(p[4])
    if p[0] in ADD: used.add(p[0])
    if more:
        p[4] = sorted(set(p[4]) | more); n += len(more)
        print(p[0], '|', p[2], '|', p[5] if len(p) > 5 else '', '|', [d['cats'][i][1] for i in sorted(more)])
for new in NEW:
    if not any(p[0] == new[0] for p in d['players']):
        d['players'].append(new[:4] + [sorted(at[l] for l in new[4])] + new[5:]); print('new:', new[0])
json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(n, 'facts added; not in the data:', sorted(set(ADD) - used))

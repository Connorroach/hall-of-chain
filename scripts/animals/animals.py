# Builds data/animals.json (Animals subject) from the hand-checked list in animals_data.py.
# usage: python3 animals.py <out animals.json>
import json, random, re, sys, os
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from animals_data import ROWS
OUT = sys.argv[1] if len(sys.argv) > 1 else 'animals.json'

CLS = {'M': ('Mammal', 'is a mammal'), 'B': ('Bird', 'is a bird'), 'R': ('Reptile', 'is a reptile'), 'A': ('Amphibian', 'is an amphibian'),
       'F': ('Fish', 'is a fish'), 'I': ('Insect', 'is an insect'), 'S': ('Arachnid', None),
       'C': ('Crustacean', 'is a crustacean'), 'L': ('Mollusk', None),
       'O': ('Sea creature', None)}
CONT = {'AF': 'Africa', 'AS': 'Asia', 'EU': 'Europe', 'NA': 'North America', 'SA': 'South America', 'AU': 'Australia', 'AN': 'Antarctica', 'NZ': 'New Zealand'}
# tag -> (type, label). Types are new TIER keys in index.html (patch_animals.py).
TAGS = {
 'car': ('zdiet', 'is a carnivore (eats mostly other animals)'), 'her': ('zdiet', 'is a herbivore (eats only plants)'), 'omn': ('zdiet', 'is an omnivore (eats plants and animals)'),
 'ins': ('zins', 'eats mostly insects (or ants and termites)'),
 'AF': ('zcont', 'is native to Africa'), 'AS': ('zcont', 'is native to Asia'), 'EU': ('zcont', 'is native to Europe'),
 'NA': ('zcont', 'is native to North or Central America'), 'SA': ('zcont', 'is native to South America'), 'AU': ('zcont', 'is native to Australia'),
 'AN': ('zcont', 'lives in Antarctica'), 'NZ': ('zisl', 'is native to New Zealand'), 'mad': ('zisl', 'lives in the wild on Madagascar'),
 'oc': ('zhab', 'lives in the ocean'), 'fw': ('zhab', 'lives in or around fresh water (rivers, lakes, swamps)'), 'des': ('zhab', 'lives in deserts'),
 'rf': ('zhab', 'lives in rainforests'), 'sav': ('zhab', 'lives on the African savanna'), 'arc': ('zhab', 'lives in the Arctic'), 'mtn': ('zhab', 'lives in mountains'),
 'cat': ('zgrp', 'is in the cat family'), 'dog': ('zgrp', 'is in the dog family'), 'bear': ('zgrp', 'is a bear'),
 'pri': ('zgrp', 'is a primate'), 'rod': ('zgrp', 'is a rodent'), 'mar': ('zgrp', 'is a marsupial (carries its babies in a pouch)'),
 'ceta': ('zgrp', 'is a whale or dolphin'), 'rap': ('zgrp', 'is a bird of prey'), 'snk': ('zgrp', 'is a snake'),
 'liz': ('zgrp', 'is a lizard'), 'tur': ('zgrp', 'is a turtle or tortoise'), 'shk': ('zgrp', 'is a shark or ray'), 'ung': ('zgrp', 'is a hoofed mammal'),
 'wea': ('zgrp', 'is in the weasel family'), 'pin': ('zgrp', 'is a seal, sea lion or walrus'), 'par': ('zgrp', 'is a parrot'),
 'peng': ('zgrp', 'is a penguin'), 'duck': ('zgrp', 'is a duck, goose or swan'), 'frog': ('zgrp', 'is a frog or toad'), 'croc': ('zgrp', 'is a crocodile or alligator'),
 'bee': ('zgrp', 'is a bee, wasp or ant'),
 'ape': ('zsub', 'is an ape'), 'mon': ('zsub', 'is a monkey'), 'deer': ('zsub', 'is in the deer family'), 'antel': ('zsub', 'is an antelope'),
 'beet': ('zsub', 'is a beetle'), 'bfly': ('zsub', 'is a butterfly or moth'), 'bat': ('zsub', 'is a bat'),
 'fly': ('zfly', 'can fly'), 'nofly': ('zbeh', 'is a bird that can’t fly'), 'noc': ('zbeh', 'is nocturnal (active at night)'), 'hib': ('zbeh', 'hibernates in winter'),
 'mig': ('zbeh', 'migrates long distances'), 'ven': ('zbeh', 'is venomous or poisonous'), 'herd': ('zbeh', 'lives in herds'),
 'pack': ('zbeh', 'lives in packs, pods or prides'), 'chg': ('zbeh', 'can change color (or changes coat color with the seasons)'),
 'eggm': ('zbeh', 'is a mammal that lays eggs'),
 'str': ('zlook', 'has stripes or rings (even just on its tail or face)'), 'spot': ('zlook', 'has spots'), 'bw': ('zlook', 'is black and white'), 'horn': ('zlook', 'has horns (or horn-like knobs, like a giraffe)'),
 'ant': ('zlook', 'has antlers'), 'tusk': ('zlook', 'has tusks'), 'shell': ('zlook', 'has a hard shell'), 'quill': ('zlook', 'has quills or spines'),
 'hump': ('zlook', 'has a hump'), 'trunk': ('zlook', 'has a trunk'), 'mane': ('zlook', 'has a mane'), 'leg8': ('zlook', 'has eight legs'),
 'pet': ('zhome', 'is often kept as a pet'), 'farm': ('zhome', 'is a farm animal'),
 'nfl': ('zteam', 'is the animal behind an NFL team’s name'), 'nba': ('zteam', 'is the animal behind an NBA team’s name'),
 'mlb': ('zteam', 'is the animal behind an MLB team’s name'), 'nhl': ('zteam', 'is the animal behind an NHL team’s name'),
 'lk': ('zmov', 'has a main character in The Lion King'),
 'nemo': ('zmov', 'has a character in Finding Nemo or Finding Dory'), 'kfp': ('zmov', 'is Po or one of his friends or teachers in Kung Fu Panda'),
 'jb': ('zmov', 'has a character in Disney’s The Jungle Book (1967)'), 'pooh': ('zmov', 'has a character in Winnie the Pooh'),
 'mdg': ('zmov', 'has a main character in DreamWorks’ Madagascar'), 'bambi': ('zmov', 'has a character in Bambi'),
 'nat': ('znat', 'is a national animal or national symbol of a country'),
 'zod': ('zzod', 'is a Chinese zodiac animal (any species of it counts)'),
 'stb': ('zstb', 'is a US state bird'), 'thr': ('zthr', 'is a threatened species (vulnerable, endangered or critically endangered)'),
 'cub': ('zbaby', 'has babies called cubs'), 'calf': ('zbaby', 'has babies called calves'), 'joey': ('zbaby', 'has babies called joeys'), 'foal': ('zbaby', 'has babies called foals'),
 'xn': ('zname', 'has a different animal’s name inside its name'),
}
NOT_US = {'Capuchin monkey', 'Howler monkey', 'Spider monkey', 'Sloth', 'Vampire bat', 'Harpy eagle', 'Toucan', 'Scarlet macaw', 'Resplendent quetzal',
          'Boa constrictor', 'Caiman', 'Poison dart frog', 'Red-eyed tree frog', 'Axolotl', 'Blue-footed booby', 'Green iguana'}
# combos (accurate by construction): class or group x continent / habitat, e.g. "is a bird native to South America"
CN = {'zcls': {'is a mammal': 'a mammal', 'is a bird': 'a bird', 'is a reptile': 'a reptile', 'is a fish': 'a fish', 'is an insect': 'an insect', 'is an amphibian': 'an amphibian'},
      'zgrp': {'is in the cat family': 'a member of the cat family', 'is in the dog family': 'a member of the dog family', 'is a bear': 'a bear',
               'is a primate': 'a primate', 'is a rodent': 'a rodent', 'is a snake': 'a snake', 'is a lizard': 'a lizard',
               'is a bird of prey': 'a bird of prey', 'is a hoofed mammal': 'a hoofed mammal', 'is a parrot': 'a parrot',
               'is in the weasel family': 'a member of the weasel family', 'is a crocodile or alligator': 'a crocodile or alligator',
               'is a frog or toad': 'a frog or toad', 'is a marsupial (carries its babies in a pouch)': 'a marsupial'}}
WH = {'zcont': lambda l: l.replace('is native to ', 'native to ').replace('lives in Antarctica', 'that lives in Antarctica'),
      'zhab': lambda l: 'that ' + l.split(' (')[0]}
COLOR = re.compile(r'\b(red|blue|green|black|white|gr[ae]y|gold(en)?|brown|pink|yellow|orange)', re.I)
A = []
for line in ROWS.strip().splitlines():
    name, alt, cl, tags = [x.strip() for x in line.split('|')]
    tags = tags.split(); assert len(set(tags)) == len(tags), (name, tags)
    for t in tags: assert t in TAGS, (name, t)
    f = {TAGS[t] for t in tags if t != 'antel'}  # 'is an antelope' cut (Connor 2026-12-21: too hard)
    if CLS[cl][1]: f.add(('zcls', CLS[cl][1]))
    if cl in 'ISCLO': f.add(('zcls', 'is an invertebrate (no backbone)'))
    if COLOR.search(name): f.add(('zname', 'has a color in its name'))
    if re.search(r'\bsea', name, re.I): f.add(('zname', 'has “sea” in its name'))
    if 'NA' in tags and name not in NOT_US: f.add(('zus', 'is native to the United States'))
    conts = sorted(t for t in tags if t in CONT and t not in ('NZ',))
    for i in range(len(conts)):
        for j in range(i + 1, len(conts)): f.add(('zboth', f'is native to both {CONT[conts[i]]} and {CONT[conts[j]]}'.replace('both North America', 'both North/Central America')))
    for ty, lab in list(f):
        if ty in CN and lab in CN[ty]:
            for ty2, lab2 in list(f):
                if ty2 in WH: f.add(('zcomb', f'is {CN[ty][lab]} {WH[ty2](lab2)}'))
    A.append((name, alt, cl, tags, f))
names = [a[0] for a in A]; assert len(names) == len(set(names)), [n for n, c in Counter(names).items() if c > 1]
cnt = Counter(x for a in A for x in a[4])
MIN = {'zcomb': 4, 'zboth': 4}
# Connor 2026-12-20: no questions that just name the animal ("is a crocodile or alligator"), at least 4 answers each
CUT = {'is a bear', 'is a penguin', 'is a crocodile or alligator', 'is a snake', 'is a lizard', 'is a turtle or tortoise', 'is a shark or ray', 'is a parrot',
       'is a duck, goose or swan', 'is a frog or toad', 'is a bee, wasp or ant', 'is a seal, sea lion or walrus', 'is a whale or dolphin', 'is a beetle',
       'is a butterfly or moth', 'is a bat', 'is a monkey', 'is in the deer family', 'has eight legs', 'has a trunk'}
for f in list(cnt):
    if f[1] in CUT or (f[0] == 'zcomb' and re.match(r'is an? (bear|snake|lizard|parrot|crocodile|frog)', f[1])) or cnt[f] < 4: del cnt[f]
cats = sorted(f for f in cnt if cnt[f] >= MIN.get(f[0], 2))
# a combo that matches every animal of its class/group (e.g. every penguin is in the ocean) adds nothing
base = {lab: cnt[(ty, lab)] for ty in CN for lab in CN[ty]}
cats = [f for f in cats if not (f[0] == 'zcomb' and any(cnt[f] == base[l] for l in base if f[1].startswith('is ' + CN['zcls' if l in CN['zcls'] else 'zgrp'][l] + ' ')))]
cid = {f: i for i, f in enumerate(cats)}
players = []
for name, alt, cl, tags, f in sorted(A, key=lambda a: a[0].lower()):
    where = [CONT[t] for t in tags if t in CONT]
    w2 = ', '.join(where[:2]) + (' +' if len(where) > 2 else '') if where else ('Ocean' if 'oc' in tags else 'Domestic' if ('pet' in tags or 'farm' in tags) else 'Worldwide')
    row = [name, CLS[cl][0], w2, 1, sorted(cid[x] for x in f if x in cid)]
    if alt: row.append(alt)
    players.append(row)
nn = Counter(c for p in players for c in p[4])
team = [cats[i][1] for i in range(len(cats)) if cats[i][0] in ('zcont', 'zhab', 'zgrp', 'zcls') and nn[i] >= 8]
col = [cats[i][1] for i in range(len(cats)) if cats[i][0] in ('zlook', 'zbeh', 'zteam', 'zhome', 'zsub', 'zmov') and nn[i] >= 6]
r = random.Random(7); r.shuffle(team); r.shuffle(col)
json.dump({'sport': 'animals', 'cats': [list(f) for f in cats], 'players': players, 'c0': len(cats), 'op': {'team': team, 'col': col}, 'noera': 1},
          open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(players), 'animals', len(cats), 'cats; openers', len(team), len(col))
print(Counter(f[0] for f in cats))
print('dropped:', len([f for f in cnt if f not in set(cats)]))
print('cats per animal: min', min(len(p[4]) for p in players), 'median', sorted(len(p[4]) for p in players)[len(players)//2])
for f in cats: print(f'{cnt[f]:4d} {f[0]:6s} {f[1]}')

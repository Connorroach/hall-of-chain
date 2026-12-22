"""Answers that Lahman, Retrosheet, Wikidata and Wikipedia all contradict (found while replacing the MLB and
Basketball-Reference copies with open sources, Dec 22 2026). Each line removes one wrong answer from one player and, where
the open sources agree on the right one, adds it. Positions of players and categories never move. Safe to re-run.
Usage: python3 scripts/verify/fixes/2026-12-22-open-sources.py <repo> [--dry]"""
import json, sys
repo = sys.argv[1]; dry = '--dry' in sys.argv
W = 'went to '; T = 'played for the '; B = 'was born in '; D = 'was drafted by the '; TR = 'was traded right after being drafted'; PB = 'made a Pro Bowl'
# sport: (player, first year, wrong label, right labels)
FIX = {
 'baseball': [
  # same-name mix-ups in the old MLB name matching: teams (Lahman + Retrosheet show no season there)
  ('Al Shaw', 1907, T+'Braves'), ('Al Shaw', 1907, T+'Red Sox'), ('Bill Hallman', 1901, T+'Guardians'), ('Bill Holland', 1920, T+'Twins'),
  ('Daniel Robertson', 2017, T+'Guardians'), ('Earl Smith', 1919, T+'Twins'), ('Bill Webb', 1917, T+'Phillies'),
  ('Jack Weisenburger III', 2026, B+'Michigan', B+'North Carolina'),
  ('Charlie Householder', 1884, T+'Dodgers'), ('Edgar Smith', '1883–1890', T+'Braves'),
  # 1932 Washington Pilots and 1924/1932 Cleveland Browns (Negro leagues), and the 1890s St. Louis Browns (now the Cardinals)
  *[(n, y, T+'Brewers') for n, y in [('George Sias', 1932), ('Webster McDonald', 1925), ('Bert Johnson', 1932), ('Eppie Hampton', 1923),
    ('Roosevelt Kinard', 1932), ('Sylvester Foreman', 1921), ("Willie O'Bryant", 1932)]],
  *[(n, y, T+'Orioles') for n, y in [('Bill Francis', 1906), ('Bill Hallman', 1888), ('Billy Hoy', 1888), ('Eggie Hensley', 1922), ('Henry McHenry', 1930),
    ('Paul Arnold', 1926), ('Benny Brown', 1932), ('Don Hammond', 1924), ('Earl Davis', 1932), ('Ed Dudley', 1926), ('Farmer Brady', 1924),
    ('John Shackelford', 1924), ('Orville Singer', 1921), ('Ruby Tyrees', 1916), ('Stovall', 1924), ('Sylvester Foreman', 1921)]],
  # and colleges (Wikidata/Wikipedia name a different school)
  ('Bobby Jones', 1993, W+'Cal State Fullerton', W+'Fresno State'), ('Daniel Robertson', 2017, W+'Oregon State'),
  ('Greg Harris', 1988, W+'Gonzaga', W+'Elon'), ('Mark Smith', 1994, W+'Texas', W+'USC'), ('Rich Hill', 2005, W+'Texas', W+'Michigan'),
  ('T. J. Mathews', 1995, W+'Nevada', W+'UNLV'), ('Bobby Cramer', 2010, W+'Cal State Fullerton', W+'Long Beach State'),
  ('Bobby Korecky', 2008, W+'Texas', W+'Michigan'), ('Bronson Heflin', 1996, W+'UCF', W+'Tennessee'),
  ('Bryan Ward', 1998, W+'South Carolina', W+'USC Aiken'), ('Chris Robinson', 2013, W+'Louisiana Tech', W+'Illinois'),
  ('Cole Kimball', 2011, W+'Centenary College of Louisiana', W+"St. John's"), ('Danny Garcia', 1981, W+'Pepperdine', W+'Baruch'),
  ('Dave Baker', 1982, W+'Stanford', W+'UCLA'), ('Doug Davis', 1988, W+'Eastern Michigan', W+'NC State'),
  ('Erasmo Ramirez', 2003, W+'Cal State Northridge', W+'Cal State Fullerton'), ('Jack Fimple', 1983, W+'Cal Poly Pomona', W+'Humboldt State'),
  ('James Naile', 2022, W+'Alabama', W+'UAB'), ('Jason Rakers', 1998, W+'Quincy', W+'New Mexico State', W+'Pitt'),
  ('Lake Bachar', 2024, W+'Wisconsin', W+'Wisconsin–Whitewater'), ('McKinley Moore', 2023, W+'Arkansas', W+'Little Rock'),
  ('Stephen Smitherman', 2003, W+'Arkansas', W+'Little Rock'), ('Mike Campbell', 1987, W+'Cal State LA', W+'Hawaii'),
  ('Mike Walker', 1988, W+'Houston'), ('Tom Brown', 1978, W+'Washington State', W+'ULM'), ('Wes Whisler', 2009, W+'California', W+'UCLA'),
 ],
 'basketball': [(n, y, B+str(a), B+str(b)) for n, y, a, b in [  # Wikipedia and Wikidata agree on another birth year
   ('Art Spector', 1946, 1918, 1920), ('Bob Brannum', 1949, 1926, 1925), ('Bob Christian', 1970, 1944, 1946), ('Don Carlson', 1946, 1919, 1921),
   ('Maceo Baston', 2002, 1975, 1976), ('Nate Hawthorne', 1973, 1950, 1951), ('Odie Spears', 1948, 1924, 1925), ('Stan Miasek', 1946, 1923, 1924),
   ('Ben Clyde', 1974, 1952, 1951), ('Bob Santini', 1955, 1935, 1932), ('Dick Bunt', 1952, 1930, 1929), ('Dick Rosenthal', 1954, 1930, 1933),
   ('Doug Holcomb', 1948, 1921, 1925), ('Jake Ford', 1970, 1945, 1946), ('Jamel Thomas', 1999, 1973, 1976), ('Les Pugh', 1948, 1922, 1923),
   ('Matt Mooney', 2019, 1996, 1995), ('Ray Wertis', 1946, 1923, 1922), ('Red Klotz', 1947, 1920, 1921), ('Ricky Grace', 1993, 1967, 1966),
   ('Sam Ranzino', 1951, 1928, 1927)]] + [
  ('Kevin Williams', 1983, W+'TCU', W+"St. John's"), ('Lachlan Olbrich', 2025, W+'California', W+'UC Riverside'),
  ('Nerlens Noel', 2014, D+'Hornets', D+'Pelicans'), ('Asa Newell', 2025, D+'Pacers', D+'Pelicans'),
  ('Jack Turner', 1961, 'was a top-10 pick'),   # 18th; the 1954 Jack Turner went 8th
  ('Kim Anderson', 1978, 'was drafted in 1978', 'was drafted in 1977')] +
  # birth months, same check
  [(n, y, B+a, B+b) for n, y, a, b in [('Ariel Maughan', 1946, 'February', 'April'), ('Jamal Shead', 2024, 'June', 'July'), ('Ron Brewer', 1978, 'July', 'September'), ('Stan Miasek', 1946, 'September', 'August'), ("Boniface N'Dong", 2005, 'March', 'September'), ('Coby Karl', 2007, 'March', 'June'), ('Curtis Jones', 2025, 'December', 'October'),
   ('Didi Louzada', 2020, 'February', 'July'), ('Hal Tidrick', 1948, 'April', 'August'), ('Jamel Thomas', 1999, 'March', 'July'), ('Ken McBride', 1954, 'May', 'March'), ('Payton Sandfort', 2025, 'December', 'July'), ('Ray Wertis', 1946, 'July', 'January'), ('Rick Calloway', 1990, 'December', 'October')]] +
  [('Kevin Williams', 1983, 'played at more than one college'), ('Lachlan Olbrich', 2025, 'played at more than one college'),
   ('Kay Felder', 2016, 'went straight from high school to the NBA')] +
  # cut, waived or signed elsewhere, never traded
  [(n, y, TR) for n, y in [('Alex Groza', 1949), ('Ralph Beard', 1949), ('Wah Wah Jones', 1949), ('Cliff Barker', 1949), ('Bobby Phills', 1991),
   ('Joe Kopicki', 1982), ('Mike Glenn', 1977), ('Anton Watson', 2024), ('Dave Britton', 1980), ('DeJuan Wheat', 1997), ('Larry Mikan', 1970),
   ('Mark Jones', 1983), ('Mark Sibley', 1973), ('Matt Freije', 2004), ('Slavko Vraneš', 2003), ('Saul Mariaschin', 1947)]],
 'football': [(n, y, PB) for n, y in [('A.J. Hawk', 2006), ('Bernard Pollard', 2006), ('James Williams', 2000), ('Devon Key', None),
   ('Jordyn Brooks', None), ('Ray Davis', None), ('Will Reichard', None)]],
}
for sport, rows in FIX.items():
    f = f'{repo}/data/{sport}.json'; d = json.load(open(f, encoding='utf-8')); C = [l for _, l in d['cats']]; n = a = 0
    for name, y, bad, *good in rows:
        c = [i for i, p in enumerate(d['players']) if p[0] == name and (y is None or p[1].startswith(str(y)))]
        if y is None: c = [i for i in c if C.index(bad) in d['players'][i][4]]
        if len(c) != 1: print('SKIP', sport, name, y, len(c)); continue
        g = d['players'][c[0]][4]
        if bad in C and C.index(bad) in g: g.remove(C.index(bad)); n += 1
        else: print('already gone:', name, bad)
        if bad.startswith(T):   # answers built on it: "pitched for the X", "played for both the X and the Y", "played for 3 or more teams"
            t = bad[len(T):]
            for i in [i for i in g if C[i].endswith((f' for the {t}', f' and the {t}')) or f'both the {t} and' in C[i]]: print('  also', name, '|', C[i]); g.remove(i)
            k = 'played for 3 or more teams'
            if k in C and C.index(k) in g and sum(C[i].startswith(T) for i in g) < 3: print('  also', name, '|', k); g.remove(C.index(k))
        for l in good:
            if l not in C: print('no such question:', name, l); continue
            if C.index(l) not in g: g.append(C.index(l)); g.sort(); a += 1
    print(sport, 'removed', n, 'added', a)
    if not dry: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

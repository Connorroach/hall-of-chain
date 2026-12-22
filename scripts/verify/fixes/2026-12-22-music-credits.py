#!/usr/bin/env python3
"""Give artists credit for hits Billboard billed under a longer name.

A player named Prince for 'a top-40 hit with "Rain" in the title' and was refused: Billboard credits Purple Rain to
"Prince And The Revolution", which music.json keeps as a separate artist. This reads the Hot 100 history again, works
out every billing an existing artist appears in ("X And The Band", "X & Y", "X/Y", "X + Y", older names of the same
act) and adds the facts those songs prove. Categories, their order, c0 and op stay as they are; nothing is removed
except "one-hit wonder" from artists who turn out to have more than one charted song.

Usage: python3 2026-12-22-music-credits.py hot-100-current.csv [data/music.json] [--write] [-v]
Source: https://raw.githubusercontent.com/utdata/rwd-billboard-data/main/data-out/hot-100-current.csv
"""
import collections, csv, json, re, sys

args = [a for a in sys.argv[1:] if not a.startswith('-')]
SRC, DATA = args[0], args[1] if len(args) > 1 else 'data/music.json'

SPLIT = re.compile(r"\s*(?:/|\+|,|;|\[|\]|\(|\))\s*|\s+(?:featuring|feat\.?|ft\.?|with|w/|duet with|and|&|x|vs\.?|or)\s+", re.I)
JR = re.compile(r',\s*(?=Jr\b)', re.I)


def key(s):
    return re.sub(r'[^a-z0-9$]', '', re.sub(r'^the ', '', s.lower().strip()))


# Same act under another billing: every name in a row shares its songs
SAME = [
    ['Rick Nelson', 'Ricky Nelson'],
    ['John Mellencamp', 'John Cougar', 'John Cougar Mellencamp'],
    ['Snoop Dogg', 'Snoop Doggy Dogg'],
    ['Diddy', 'P. Diddy', 'Puff Daddy'],
    ['Janet Jackson', 'Janet'],
    ['Kanye West', 'Ye'],
    ['Missy Elliott', 'Missy "Misdemeanor" Elliott'],
    ['Lil Wayne', "Lil' Wayne"],
    ['D.J. Jazzy Jeff & The Fresh Prince', 'Jazzy Jeff & The Fresh Prince'],
    ['Martha & The Vandellas', 'Martha Reeves & The Vandellas'],
    ['Bob Seger', 'Bob Seger System'],
    ['John Lennon', 'John Ono Lennon', 'John Lennon Plastic Ono Band', 'John & Yoko'],
    ['Mystikal', '& Mystikal'],
]
# The singer gets the band's songs, not the other way round
LEADS = {
    'Paul McCartney': ['Wings'],
    'Gloria Estefan': ['Miami Sound Machine'],
    'Frankie Valli': ['the "Sound of Frankie Valli"', 'The 4 Seasons', 'The Four Seasons'],
}
# Pieces of a billing that only look like another artist's name: (artist, words in the billing)
NOT = [
    ('B.o.B', r'\bbob\b'), ('CJ', r'company'), ('Derek', r'dominos'), ('Wind', r'earth'), ('Joe', r'tony and|joe &|& joe'),
    ('Trina', r'tamara'), ('JoJo', r'k-ci'), ('ERNEST', r'john & ernest'), ('Love', r'theft'), ('War', r'treaty'),
    ('The Romantics', r'ruby'), ('The Originals', r'rosie'), ('The Rebels', r'duane'), ('Toya', r'cam|zekey'),
    ('Kandi', r'jt money'), ('The Drifters', r'cliff'), ('Monica', r'jim and'), ('Rufus', r'carla'),
    ('The Angels', r'airwaves'), ('The Band', r'(and|&) band'), ('The Chartbusters', r'robin'), ('Traffic', r'etc'),
    ('M.I.A.', r'\bmia x'),
]
# Names shared by different acts (or by a word in a billing), so the match can't be trusted: left as they were
SKIP = {'Baby', 'Do', 'Five', 'Mia', 'LTD', 'Ltd.', 'L.T.D.', 'LISA', 'Lloyd', 'M', 'Ray', 'fun.', 'The Wailers', 'The Trade Winds',
        'The Twilights', 'The Prodigy', 'Veronica'}


def main():
    raw = open(DATA).read()
    d = json.loads(raw)
    C, P = d['cats'], d['players']
    cid = {c[1]: i for i, c in enumerate(C)}
    songs = {}
    for r in csv.DictReader(open(SRC)):
        s = songs.setdefault((r['title'], r['performer']), {'t': r['title'], 'p': r['performer'], 'pk': 999, 'w': 0, 'y': set()})
        s['pk'] = min(s['pk'], int(r['peak_pos']))
        s['w'] = max(s['w'], int(r['wks_on_chart']))
        s['y'].add(int(r['chart_week'][:4]))
    byname = collections.defaultdict(list)
    for i, p in enumerate(P):
        byname[key(p[0])].append(i)
    collabs = {key(c[1].split(' with ', 1)[1]): i for i, c in enumerate(C) if c[0] == 'collab'}
    alias = collections.defaultdict(set)
    for g in SAME:
        for a in g:
            alias[key(a)] |= {key(b) for b in g}
    for a, g in LEADS.items():
        alias[key(a)] |= {key(b) for b in g}
    owners = collections.defaultdict(set)
    for a, g in alias.items():
        for b in g:
            owners[b].add(a)

    got = collections.defaultdict(list)
    for s in songs.values():
        pieces = {key(x) for x in SPLIT.split(JR.sub(' ', s['p']))} | {key(s['p'])}
        # "X And The Y featuring Z": keep multi-word acts whole too
        pieces |= {key(x) for x in re.split(r'\s+(?:featuring|feat\.|with|duet with)\s+', s['p'], flags=re.I)}
        pieces.discard('')
        s['k'] = pieces
        for k in set(pieces) | {a for x in pieces for a in owners.get(x, ())}:
            for i in byname.get(k, ()):
                if any(P[i][0] == n and re.search(rx, s['p'], re.I) for n, rx in NOT):
                    continue
                got[i].append(s)

    log = []
    for i, ss in got.items():
        if P[i][0] in SKIP:
            continue
        p, me = P[i], {key(P[i][0])} | alias.get(key(P[i][0]), set())
        mine = {key(x) for x in SPLIT.split(p[0])}
        want = set()
        t10, n1 = sum(s['pk'] <= 10 for s in ss), sum(s['pk'] == 1 for s in ss)
        years = {y for s in ss for y in s['y']}
        for ok, lab in [
            (n1 >= 1, 'has had a #1 hit on the Billboard Hot 100'), (t10 >= 1, 'has had a top-10 hit'),
            (t10 >= 10, 'has had 10 or more top-10 hits'), (t10 >= 20, 'has had 20 or more top-10 hits'),
            (n1 >= 3, 'has had 3 or more #1 hits'), (n1 >= 8, 'has had 8 or more #1 hits'),
            (len(ss) >= 25, 'has had 25 or more songs on the Hot 100'), (len(ss) >= 75, 'has had 75 or more songs on the Hot 100'),
            (any(s['w'] >= 52 for s in ss), 'had a song stay on the Hot 100 for a year or more'),
            (len({y // 10 for y in years}) >= 4, 'had hits in 4 or more different decades'),
        ]:
            if ok:
                want.add(cid[lab])
        for y in years:
            if p[0] == 'The Raiders' and y < 1960:  # another group's 1959 single
                continue
            want.add(cid.get(f'had a Hot 100 hit in the {y // 10 * 10}s'))
        for n, c in enumerate(C):
            if c[0] == 'tword':
                w = re.search(r'"(.+)"', c[1]).group(1)
                if any(s['pk'] <= 40 and re.search(rf'\b{w}\b', s['t'], re.I) for s in ss):
                    want.add(n)
        for s in ss:
            for k in s['k'] - me - mine:
                n = collabs.get(k)
                other = C[n][1].split(' with ', 1)[1] if n is not None else ''
                if n is not None and other not in ('Mia', 'Do') and not any(other == a and re.search(rx, s['p'], re.I) for a, rx in NOT):
                    want.add(n)
        want.discard(None)
        new = want - set(p[4])
        one = cid['is a one-hit wonder (one top-10 hit and nothing else charted)']
        drop = one in p[4] and len({re.sub(r'\W', '', s['t'].lower()) for s in ss}) > 1
        if new or drop:
            p[4] = sorted((set(p[4]) | new) - ({one} if drop else set()))
            log.append((p[0], [C[n][1] for n in sorted(new)], drop, ss))
    for name, new, drop, ss in sorted(log, key=lambda x: x[0]):
        print(name, '|', '; '.join(new) + (' {' + ' ~ '.join(sorted({s['p'] + ' ' + str(min(s['y'])) for s in ss if key(s['p'].split(' Feat')[0]) != key(name)})) + '}' if '-v' in sys.argv else '') + (' | no longer a one-hit wonder' if drop else ''))
    print(len(log), 'artists,', sum(len(x[1]) for x in log), 'facts added,', sum(x[2] for x in log), 'one-hit wonders dropped')
    if '--write' in sys.argv:
        with open(DATA, 'w') as f:
            json.dump(d, f, separators=(',', ':'), ensure_ascii='\\u' in raw)


if __name__ == '__main__':
    main()

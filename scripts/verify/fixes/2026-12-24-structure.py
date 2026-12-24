"""Structure fixes for the daily check of 2026-12-24/25. Idempotent; never adds or renames a category.
 sports: "played for both the X and the Y" now always matches the two team questions, so franchises that moved count here too
         (Wendel Clark's Nordiques years for the Red Wings and the Avalanche, Moses Malone's Buffalo Braves for the Bucks and the Clippers).
 golf:   adds Sami Valimaki (2025 RSM Classic winner), merges Soren Hansen listed twice.
Usage: python3 2026-12-24-structure.py <repo>"""
import json, re, sys
repo = sys.argv[1]
def load(s): return json.load(open(f'{repo}/data/{s}.json'))
def save(s, d): open(f'{repo}/data/{s}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

for sport in ('football', 'basketball', 'baseball', 'hockey'):
    d = load(sport); lab = {l: i for i, (_, l) in enumerate(d['cats'])}; both = []
    for l, i in lab.items():
        m = re.match(r'played for both the (.+) and the (.+)$', l)
        if m and all('played for the ' + t in lab for t in m.groups()): both.append((i, *(lab['played for the ' + t] for t in m.groups())))
    added = dropped = 0
    for p in d['players']:
        have = set(p[4]); new = set(have)
        for i, a, b in both: (new.add if a in have and b in have else new.discard)(i)
        added += len(new - have); dropped += len(have - new)
        if have - new: print('drop', sport, p[0], p[1], [d['cats'][i][1] for i in have - new])
        if new != have: p[4] = sorted(new)
    save(sport, d); print(sport, 'both-team answers added', added, 'dropped', dropped)

d = load('golf'); lab = {l: i for i, (_, l) in enumerate(d['cats'])}
if not any(p[0] == 'Sami Välimäki' for p in d['players']):
    facts = ['won the RSM Classic (2012–2026)', 'won a PGA Tour event in 2012 or later', 'won a PGA Tour event in 2025', 'has a last name starting with V']
    d['players'].append(['Sami Välimäki', '2019–2026', 'Finland', 1, sorted(lab[f] for f in facts if f in lab), 'Sami Valimaki'])
keep = next(p for p in d['players'] if p[0] == 'Søren Hansen')
for p in [p for p in d['players'] if p[0] == 'Soren Hansen']:
    keep[4] = sorted(set(keep[4]) | set(p[4])); d['players'].remove(p)
save('golf', d); print('golf', len(d['players']), 'players')

# ---- music: one act credited under several spellings (Jay Z / JAY-Z, Lil' Wayne / Lil Wayne, Puff Daddy / Diddy) gave each
# "has been on a Hot 100 song with ..." question only part of its answers. Every spelling now takes all of them, and a
# collaboration counts in both directions.
SAME = [['JAY-Z', 'Jay Z'], ['Lil Wayne', "Lil' Wayne"], ['Jeezy', 'Young Jeezy'], ['Pharrell', 'Pharrell Williams'], ['JD', 'Jermaine Dupri'],
        ['Janet', 'Janet Jackson'], ['Kanye West', 'Ye'], ['Birdman', 'Baby'], ['Diddy', 'P. Diddy', 'Puff Daddy'], ['Too $hort', 'Too Short'],
        ['Travis Scott', 'Travi$ Scott'], ['The Game', 'Game'], ['Missy Elliott', 'Missy "Misdemeanor" Elliott'], ['Mystikal', '& Mystikal'],
        ['Beyonce', 'Beyonce Knowles'], ['Tyler, The Creator', 'Tyler', 'The Creator'], ['Foxy Brown', 'Foxxy Brown'], ['Snoop Dogg', 'Snoop Doggy Dogg']]
act = {n: g[0] for g in SAME for n in g}
who = lambda n: act.get(n, n)
d = load('music'); pre = 'has been on a Hot 100 song with '
labels = {}
for i, (_, l) in enumerate(d['cats']):
    if l.startswith(pre): labels.setdefault(who(l[len(pre):]), []).append(i)
owner = {i: a for a, ix in labels.items() for i in ix}
pairs = {frozenset((who(p[0]), owner[i])) for p in d['players'] for i in p[4] if i in owner}
pairs.add(frozenset(('Ja Rule', 'JAY-Z')))   # Can I Get A... (1998), credited as "Ja"
mates = {}
for pr in pairs:
    if len(pr) == 2:
        a, b = pr; mates.setdefault(a, set()).add(b); mates.setdefault(b, set()).add(a)
n = 0
for p in d['players']:
    new = set(p[4]) | {i for b in mates.get(who(p[0]), ()) for i in labels.get(b, ())}
    new -= set(labels.get(who(p[0]), ()))   # nobody collaborates with themselves
    if new != set(p[4]): n += len(new ^ set(p[4])); p[4] = sorted(new)
save('music', d); print('music collaborations changed', n)

"""Structure fixes for the daily check of 2027-01-01/02 (safe to run again). Usage: python3 2027-01-01-structure.py <repo>, after apply_fixes.py with 2027-01-01.txt.
 movies: two wrong years (Companion is the 2025 film, Rock 'n' Roll High School came out in 1979).
 basketball: jersey numbers of well-known players and NBA champions who had none (Bill Bradley 24, Jamaal Wilkes 52), from the infobox of each player's own
             Wikipedia page (2027-01-01-numbers.csv); kept only when the page's birth year and at least one team match ours."""
import csv, json, os, sys
repo = sys.argv[1]; here = os.path.dirname(os.path.abspath(__file__))
def load(s): return json.load(open(f'{repo}/data/{s}.json'))
def save(s, d): open(f'{repo}/data/{s}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))
d = load('movies'); lab = {l: i for i, (_, l) in enumerate(d['cats'])}
for name, old, new in (('Companion', '2013', '2025'), ("Rock 'n' Roll High School", '1978', '1979')):
    for p in d['players']:
        if (p[0], p[1]) == (name, old):
            drop = {lab.get(f'came out in {old}'), lab.get(f'came out in the {old[:3]}0s')}
            p[4] = sorted(set(p[4]) - drop | ({lab.get(f'came out in {new}'), lab.get(f'came out in the {new[:3]}0s')} - {None})); p[1] = new; print(name, new)
save('movies', d)
d = load('basketball'); lab = {l: i for i, (_, l) in enumerate(d['cats'])}; n = 0
for name, years, nums in csv.reader(open(f'{here}/2027-01-01-numbers.csv')):
    ps = [p for p in d['players'] if p[0] == name and p[1].split('–')[0] == years.split('–')[0]]
    if len(ps) != 1: print('SKIP', name, years); continue
    for x in nums.split():
        ci = lab.get(f'wore #{x}')
        if ci is not None and ci not in ps[0][4]: ps[0][4] = sorted(ps[0][4] + [ci]); n += 1
save('basketball', d); print(n, 'jersey numbers')

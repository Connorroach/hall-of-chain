"""Movies: add 2024-2026 films that were missing, and cast missing from 2024-2026 films already in.
The list (2026-12-22-movies.json) was made from Wikidata (US films with 15+ Wikipedia pages, released by 2026-12-22) and
checked by eye. Only existing categories are used and new films go at the end. Safe to re-run.
Usage: python3 scripts/verify/fixes/2026-12-22-movies.py <repo>, then update SP.movies.size in index.html."""
import json, os, sys
path = f"{sys.argv[1]}/data/movies.json"
d = json.load(open(path, encoding='utf-8'))
fix = json.load(open(os.path.splitext(os.path.abspath(__file__))[0] + '.json', encoding='utf-8'))
at = {c[1]: i for i, c in enumerate(d['cats'])}
have = {(p[0], p[1]): p for p in d['players']}
new = links = 0
for title, year, director, notable, labels in fix['new']:
    if (title, year) in have:
        continue
    d['players'].append([title, year, f'Dir. {director}' if director else '', notable, sorted({at[l] for l in labels})])
    new += 1
for title, year, labels in fix['add']:
    p = have[title, year]
    more = {at[l] for l in labels} - set(p[4])
    p[4] = sorted(set(p[4]) | more)
    links += len(more)
json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(f'{new} films added, {links} facts added to films already in')

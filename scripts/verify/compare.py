"""Compare one game category's answers with an outside list. Returns what each side has that the other lacks."""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__)); from src import norm

def names_of(p):
    a = p[5] if len(p) > 5 else None
    return [p[0]] + (a if isinstance(a, list) else a.split(' / ') if isinstance(a, str) and a else [])

def load(repo, sport):
    d = json.load(open(f'{repo}/data/{sport}.json'))
    byname = {}
    for i, p in enumerate(d['players']):
        for n in names_of(p): byname.setdefault(norm(n), []).append(i)
    lab = {l: i for i, (t, l) in enumerate(d['cats'])}
    return d, byname, lab

def years(p):
    y = [int(x) for x in re.findall(r'\d{4}', str(p[1]))]
    return (min(y), max(y)) if y else (0, 9999)

def compare(d, byname, ci, src, slack=1):
    """src: {norm name: [(name, year)]}. missing = source players we don't accept; extra = our answers the source doesn't list."""
    mem = {i for i, p in enumerate(d['players']) if ci in p[4]}
    missing, extra, unknown = [], [], []
    for k, rows in src.items():
        ys = [y for _, y in rows]
        cands = [i for i in byname.get(k, []) if years(d['players'][i])[0] - slack <= max(ys) and years(d['players'][i])[1] + slack >= min(ys)]
        if not cands: unknown.append((rows[0][0], min(ys), max(ys))); continue
        if not any(i in mem for i in cands):
            missing.append((rows[0][0], min(ys), max(ys), [d['players'][i][0] for i in cands]))
    srckeys = set(src)
    for i in mem:
        p = d['players'][i]
        if not any(norm(n) in srckeys for n in names_of(p)): extra.append((p[0], p[1]))
    return missing, extra, unknown

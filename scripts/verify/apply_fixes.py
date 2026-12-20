"""Apply hand-checked answer fixes. fixes file lines: subject | +/- | player name | category label | source/reason  (or subject | = | name | alias | why)
A name may be written "Name (years)", e.g. Lamar Jackson (2020–2024), when several players share it.
Usage: python3 apply_fixes.py <repo> <fixes.txt>. Never creates categories; skips lines it can't match and says so."""
import json, re, sys
repo, path = sys.argv[1:3]
rows = [[x.strip() for x in l.split('|')] for l in open(path) if l.strip() and not l.startswith('#')]
for subj in sorted({r[0] for r in rows}):
    d = json.load(open(f'{repo}/data/{subj}.json')); lab = {l: i for i, (t, l) in enumerate(d['cats'])}; n = 0
    for s, op, name, label, why in [r[:5] for r in rows if r[0] == subj]:
        m = re.match(r'(.+) \((.+)\)$', name)   # "Name (years)" picks one of several same-name players
        ps = [p for p in d['players'] if p[0] == name] or ([p for p in d['players'] if p[0] == m.group(1) and str(p[1]) == m.group(2)] if m else [])
        if op == '=':   # "subject | = | name | other name players type | why": adds an alias
            ps = [p for p in ps if p[3] == 1] if len(ps) > 1 else ps
            if len(ps) != 1: print('SKIP alias', name, f'({len(ps)} players)'); continue
            p = ps[0]
            while len(p) < 6: p.append('')
            al = [a for a in (p[5].split(' / ') if p[5] else []) if a]
            if label not in al and label != p[0]: al.append(label); p[5] = ' / '.join(al); n += 1; print('alias', s, name, '=', label)
            continue
        if label in lab and len(ps) > 1:   # several share the name: the one already holding it (drop) / the well-known one (add)
            ps = [p for p in ps if lab[label] in p[4]] if op == '-' else ([p for p in ps if p[3] == 1] if sum(p[3] == 1 for p in ps) == 1 else ps)
        if label not in lab or len(ps) != 1: print('SKIP', s, op, name, '|', label, '(no such category)' if label not in lab else f'({len(ps)} players named that)'); continue
        p, ci = ps[0], lab[label]
        if op == '+' and ci not in p[4]: p[4].append(ci); p[4].sort(); n += 1; print('add ', s, name, '|', label)
        elif op == '-' and ci in p[4]: p[4].remove(ci); n += 1; print('drop', s, name, '|', label)
    open(f'{repo}/data/{subj}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); print(subj, n, 'changes')

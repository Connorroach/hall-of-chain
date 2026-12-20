"""Apply hand-checked answer fixes. fixes file lines: subject | +/- | player name | category label | source/reason
Usage: python3 apply_fixes.py <repo> <fixes.txt>. Never creates categories; skips lines it can't match and says so."""
import json, sys
repo, path = sys.argv[1:3]
rows = [[x.strip() for x in l.split('|')] for l in open(path) if l.strip() and not l.startswith('#')]
for subj in sorted({r[0] for r in rows}):
    d = json.load(open(f'{repo}/data/{subj}.json')); lab = {l: i for i, (t, l) in enumerate(d['cats'])}; n = 0
    for s, op, name, label, why in [r[:5] for r in rows if r[0] == subj]:
        ps = [p for p in d['players'] if p[0] == name]
        if label not in lab or len(ps) != 1: print('SKIP', s, op, name, '|', label, '(no such category)' if label not in lab else f'({len(ps)} players named that)'); continue
        p, ci = ps[0], lab[label]
        if op == '+' and ci not in p[4]: p[4].append(ci); p[4].sort(); n += 1; print('add ', s, name, '|', label)
        elif op == '-' and ci in p[4]: p[4].remove(ci); n += 1; print('drop', s, name, '|', label)
    open(f'{repo}/data/{subj}.json', 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False)); print(subj, n, 'changes')

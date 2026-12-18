"""Tiny US map (one path per state, coarse) for the State Lines promo icon. Usage: python3 mini_map.py states.json > mini.json"""
import json, re, sys
S = 4.0  # 975x610 -> ~244x153
d = json.load(open(sys.argv[1])); out = {}
for st, v in d.items():
    parts = []
    for sub in re.findall(r'M[^M]+', v['d']):
        pts = [(round(float(x)/S), round(float(y)/S)) for x, y in re.findall(r'(-?[\d.]+),(-?[\d.]+)', sub)]
        q = []
        for p in pts:
            if not q or p != q[-1]: q.append(p)
        if len(q) < 3: continue
        xs = [p[0] for p in q]; ys = [p[1] for p in q]
        if (max(xs)-min(xs))*(max(ys)-min(ys)) < 2: continue
        parts.append('M' + 'L'.join(f'{x} {y}' for x, y in q) + 'Z')
    out[st] = ''.join(parts)
print(json.dumps(out))

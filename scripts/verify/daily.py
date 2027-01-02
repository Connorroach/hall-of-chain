"""Daily pre-release answer check. Runs the real game for DATE (default: tomorrow, New York time), lists every category
the upcoming daily puzzles can ask, checks sports team/college answers against outside sources, and writes a report
for a reviewer (Claude) to read. Usage: python3 daily.py <repo> [YYYY-MM-DD] [report.md]"""
import sys, os, json, subprocess, datetime, collections, re
sys.path.insert(0, os.path.dirname(__file__))
from zoneinfo import ZoneInfo
repo = os.path.abspath(sys.argv[1])
date = sys.argv[2] if len(sys.argv) > 2 else (datetime.datetime.now(ZoneInfo('America/New_York')) + datetime.timedelta(days=1)).strftime('%Y-%m-%d')
outp = sys.argv[3] if len(sys.argv) > 3 else f'/tmp/hoc-check-{date}.md'
ip = f'/tmp/inplay-{date}.json'
subprocess.run(['node', os.path.join(os.path.dirname(__file__), 'in_play.js'), repo, date, ip], check=True)
P = json.load(open(ip))
cats = collections.defaultdict(collections.Counter)   # subject -> label -> how many ways it comes up
for s, lvs in P['subjects'].items():
    for lv, x in lvs.items():
        cats[s][x['opener']] += 100
        for _, n in x['next']:
            if n: cats[s][n] += 1
        for c, _ in x['parPath']: cats[s][c] += 1
        for ch in x.get('chains', []):
            for c, _ in ch: cats[s][c] += 1
auto = {}
def run(mod, sport, labels):
    labels = [l for l in labels if l.startswith('played for the ') or l.startswith('went to ')]
    if not labels: return
    try:
        m = __import__(mod); r = m.run(repo, labels)
        for l, v in r.items(): auto[(sport, l)] = v
    except Exception as e: auto[(sport, '*')] = {'note': f'{mod} failed: {e}'}
run('check_nhl_teams', 'hockey', list(cats['hockey']))
run('check_mlb_teams', 'baseball', [l for l in cats['baseball'] if l.startswith('played for')])
json.dump({f'{k[0]}|{k[1]}': v for k, v in auto.items()}, open(outp.replace('.md', '-auto.json'), 'w'), indent=1)
W = open(outp, 'w')
def shown(l):   # the wording players see: noHint in index.html cuts the "(like X)" examples that the data files keep
    return re.sub(r', like [^,)]*\)', ')', re.sub(r' \(like [^)]*\)', '', l), count=1).replace('has a group word in', 'has a word for a group in')
W.write(f'# Answer check for Daily #{P["day"]} ({P["key"]})\n\nAuto checks: hockey teams (NHL.com), baseball teams (Lahman and Retrosheet). '
        'Everything else needs a by-eye review. Relocated/renamed franchises count as the same team (Connor rule).\n\n')
for s, lvs in P['subjects'].items():
    d = json.load(open(f'{repo}/data/{s}.json')); lab = {shown(l): i for i, (t, l) in enumerate(d['cats'])}
    mem = collections.defaultdict(list)
    for p in d['players']:
        for c in p[4]: mem[c].append(p)
    W.write(f'\n## {s}\n\n')
    for lv, x in lvs.items(): W.write(f'- {lv}: opener "{x["opener"]}" ({x["answers"]} answers)' + (f', fastest win {x["par"]} moves' if x['par'] >= 0 else '') + '\n')
    if any(x['par'] == 0 for x in lvs.values()): W.write('- WARNING: a puzzle has no winning route found (par 0)\n')
    for ch in lvs.get('daily', {}).get('chains', [])[:3]: W.write('- sample chain: ' + ' > '.join(f'{c} = {n}' for c, n in ch) + '\n')
    for l, k in cats[s].most_common():
        ci = lab.get(l); ps = mem.get(ci, [])
        two = lvs.get('daily', {}).get('facts', {}).get(l)  # a two-fact question: everyone who fits both facts
        if two: a, b = (lab[x] for x in two); ps = [p for p in mem[a] if b in p[4]]
        W.write(f'\n### {l} ({len(ps)} answers{", OPENER" if k >= 100 else ""})\n')
        a = auto.get((s, l))
        if a:
            for key in ('wrong', 'missing', 'unsure', 'note'):
                if a.get(key): W.write(f'- auto {key} ({len(a[key]) if not isinstance(a[key], str) else 1}): {a[key] if isinstance(a[key], str) else a[key][:15]}\n')
        if len(ps) <= 40: W.write('- answers: ' + '; '.join(f'{p[0]} ({p[1]})' for p in sorted(ps, key=lambda p: p[0])) + '\n')
        else:
            top = sorted(ps, key=lambda p: -len(p[4]))[:15]
            W.write('- best-known answers: ' + '; '.join(f'{p[0]} ({p[1]})' for p in top) + '\n')
W.close(); print(outp)

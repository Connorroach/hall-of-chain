"""Basketball 'went to X' answers vs basketball-reference college pages. Colleges are matched by name; unmatched ones are listed."""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__)); import src, compare
ALIAS = {'UCLA':'ucla','USC':'usc','LSU':'lsu','BYU':'byu','UNLV':'unlv','SMU':'smu','TCU':'tcu','UConn':'uconn','North Carolina':'unc',
         'NC State':'ncstate','Ole Miss':'olemiss','Miami':'miamifl','Pitt':'pitt','UTEP':'utep','VCU':'vcu','UCF':'ucf','UAB':'uab','UMass':'umass','Boston College':'bostoncoll'}
def key(s): return re.sub(r'\b(university|college|of|the|at)\b', '', s.lower()).replace('&', 'and').replace('state', 'st').replace(' ', '').replace('.', '').replace('-', '')
def run(repo, only=None):
    d, byname, lab = compare.load(repo, 'basketball')
    idx = dict((key(n.strip()), c) for c, n in re.findall(r'colleges.fcgi\?college=([a-z0-9]+)">([^<]+)<', src.bbr('/friv/colleges.fcgi')))
    out = {}
    for l, ci in lab.items():
        if d['cats'][ci][0] != 'col' or (only and l not in only): continue
        nm = l.replace('went to ', ''); code = ALIAS.get(nm) or idx.get(key(nm))
        if not code: out[l] = {'note': 'college not matched on basketball-reference'}; continue
        s = src.bbr(f'/friv/colleges.fcgi?college={code}') or ''
        srcmap = {}
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', s):
            n = re.search(r'data-stat="player"[^>]*><a[^>]*>([^<]+)</a>', tr); a = re.search(r'data-stat="year_min" >(\d+)<', tr); b = re.search(r'data-stat="year_max" >(\d+)<', tr)
            if n and a and b: name = src.html_un(n.group(1)); srcmap.setdefault(src.norm(name), []).extend([(name, int(a.group(1))), (name, int(b.group(1)))])
        if not srcmap: out[l] = {'note': f'no players on basketball-reference page {code}'}; continue
        m, e, u = compare.compare(d, byname, ci, srcmap)
        e = [(n, y) for n, y in e if not str(y).startswith('College')]   # current college players are added on purpose
        out[l] = {'code': code, 'wrong': [(n, y, []) for n, y in e], 'missing': m, 'not_in_game': u}
        print(f'{l} [{code}]: {len(e)} not on bbref list, {len(m)} missing', flush=True)
    return out
if __name__ == '__main__':
    r = run(sys.argv[1], sys.argv[2:] or None)
    json.dump(r, open(os.environ.get('OUT', '/tmp/nba_col.json'), 'w'), indent=1)

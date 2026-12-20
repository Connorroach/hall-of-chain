import json, re, unicodedata, collections
REPO='/home/user/hall-of-chain'
def load(s): return json.load(open(f'{REPO}/data/{s}.json'))
def save(s,d):
    open(f'{REPO}/data/{s}.json','w').write(json.dumps(d,separators=(',',':'),ensure_ascii=False))
def nz(s): return re.sub(r'[^a-z0-9]+',' ',unicodedata.normalize('NFD',str(s)).encode('ascii','ignore').decode().lower().replace('&','and')).strip()
def nosuf(s): return ' '.join(w for w in nz(s).split() if w not in ('jr','sr','ii','iii','iv','v'))
def cat(d, typ, label, create=True):
    for i,c in enumerate(d['cats']):
        if c[1]==label: return i
    if not create: return None
    d['cats'].append([typ,label]); return len(d['cats'])-1
def add(p, ci):
    if ci is None: return False
    if ci in p[4]: return False
    p[4].append(ci); p[4].sort(); return True
def rem(p, ci):
    if ci in p[4]: p[4].remove(ci); return True
    return False
def index(d, alias=True):
    m=collections.defaultdict(list)
    for i,p in enumerate(d['players']):
        m[nz(p[0])].append(i)
        if alias and len(p)>5 and isinstance(p[5],str) and p[5]: 
            for a in p[5].split(' / '): m[nz(a)].append(i)
    return m
def yrs(p):
    m=re.findall(r'\d{4}',str(p[1])); return (int(m[0]),int(m[-1])) if m else None

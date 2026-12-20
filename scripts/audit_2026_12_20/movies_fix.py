import sys, json, glob, re, collections
sys.path.insert(0,'/root/aud/fix'); from lib import *
sys.path.insert(0,'/mnt/project-files/new-subjects-test/scripts')
from movies_curated import BEST_PICTURE, FRANCHISE, BOND, MCU, STUDIOS
MINSL=int(sys.argv[1]) if len(sys.argv)>1 else 40
d=load('movies'); P=d['players']; C=d['cats']
W=json.load(open('/root/aud/wdfilm.json'))
A=[]
for f in sorted(glob.glob('/root/aud/prust/*.json')): A+=json.load(open(f))
pr={}
for m in A:
    if m.get('href'): pr.setdefault((nz(m['title']),m['year']),m)
L={c[1]:i for i,c in enumerate(C)}
cnt=collections.Counter(i for p in P for i in p[4])
GEN = {'Drama':'is a drama','Comedy':'is a comedy','Western':'is a western','Romance':'is a romance','Crime':'is a crime movie','Action':'is an action movie','Thriller':'is a thriller',
 'Musical':'is a musical','Adventure':'is an adventure movie','Horror':'is a horror movie','War':'is a war movie','Science Fiction':'is a sci-fi movie','Mystery':'is a mystery',
 'Noir':'is a film noir','Animated':'is animated','Fantasy':'is a fantasy movie','Biography':'is a biopic','Historical':'is a historical movie','Sports':'is a sports movie','Sport':'is a sports movie',
 'Family':'is a family movie','Supernatural':'is a supernatural movie','Slasher':'is a slasher movie','Superhero':'is a superhero movie','Spy':'is a spy movie','Teen':'is a teen movie',
 'Martial Arts':'is a martial arts movie','Disaster':'is a disaster movie','Satire':'is a satire','Political':'is a political movie','Legal':'is a courtroom or legal movie','Dance':'is a dance movie','Documentary':'is a documentary'}
WORDS = ['Man','Love','Night','Dead','Day','Girl','King','Story','Black','Star','Life','House','Last','Little','American','Dark','Lost','City','War','Wars','Big','Blood','Red','Death','Christmas','Wild','Time','World','Boy','Rise','Return','Dragon','Kill','Woman','Ghost','Monster','Murder','Heart','Secret','Girls','Island','Magic','Blue','Gold','Space','Moon','Sun','Fire','Kid','Game','Lady','Lion']
NUMW = r'\b(\d+|One|Two|Three|Four|Five|Six|Seven|Eight|Nine|Ten|Twelve|Hundred|Thousand|II|III|IV)\b'
bp = {(nz(t), y) for y, t in BEST_PICTURE.items()}
def labels(t,y,ex,genres,dirs,cast,wins,noms):
    out=[('decade',f'came out in the {y//10*10}s'),('myear',f'came out in {y}')]
    out+=[('genre',GEN[g]) for g in genres if g in GEN]
    out+=[('dir',f'was directed by {x}') for x in dirs[:2]]
    out+=[('cast',f'stars {a}') for a in cast[:5]]
    if (nz(t),y) in bp or (nz(t),y-1) in bp: out.append(('bp','won Best Picture at the Oscars'))
    if wins: out.append(('oscar','won at least one Oscar'))
    if wins or noms: out.append(('nombp','was nominated for at least one Oscar'))
    for lab, rx in FRANCHISE:
        if re.search(rx, t): out.append(('series', f'is part of the {lab} franchise' if not lab.startswith('The ') else f'is part of {lab} franchise'))
    if t in BOND and y>=1962: out.append(('series','is a James Bond movie'))
    if t in MCU and y>=2008: out.append(('series','is part of the Marvel Cinematic Universe'))
    for lab, rx in STUDIOS:
        if re.search(rx, ex): out.append(('company', f'was made or released by {lab}'))
    if re.search(r'based on (the |a |an )?(\d{4} )?(best-selling |bestselling )?(novel|book|novella)', ex): out.append(('based','is based on a novel or book'))
    if re.search(r'based on (the |a )?(.{0,30})(comic|Marvel Comics|DC Comics|graphic novel)', ex): out.append(('based','is based on a comic book'))
    if re.search(r'based on (the |a )?(\d{4} )?(Broadway |stage |hit )?(play|musical)\b', ex): out.append(('based','is based on a play or stage musical'))
    if re.search(r'\b(remake of|a remake)\b', ex): out.append(('based','is a remake'))
    if re.search(r'\b(sequel to|the sequel|second installment|third installment|fourth installment|fifth installment)\b', ex): out.append(('based','is a sequel'))
    if re.search(r'based on (the )?(true story|real events|true events|life of|the life)', ex): out.append(('based','is based on a true story'))
    if re.search(NUMW, t): out.append(('tnum','has a number in the title'))
    tw = re.findall(r"[A-Za-z']+", t)
    out+=[('tword',f'has "{w}" in the title') for w in WORDS if w in tw]
    if t.startswith('The '): out.append(('tword','has a title starting with "The"'))
    if len(tw)==1: out.append(('oneword','has a one-word title'))
    if ':' in t: out.append(('tword','has a colon in the title (like Mission: Impossible)'))
    first=re.sub(r'^(The|A|An) ','',t)[:1].upper()
    if first.isalpha(): out.append(('letter',f'has a title starting with {first} (ignoring The, A or An)'))
    return out
def exdir(ex):
    mm=re.search(r"directed[^.]{0,40}? by ((?:[A-Z][\w'\-]*\.? ?){1,4})", ex)
    if not mm: return []
    n=re.split(r'(?<=[a-z]{2})\.\s|,| and | from | who | with ',mm.group(1)+' ')[0].strip().rstrip('.')
    return [n] if len(n.split())>=2 else []
def wdrec(t,y):
    for k in (0,-1,1):
        m=pr.get((nz(t),y+k))
        if m and W.get(m['href']): return m, W[m['href']]
    return None, None
# 1) enrich existing films
pend=collections.defaultdict(list)   # new label -> films
stats=collections.Counter()
have={(nz(p[0]),int(p[1])) for p in P}
for p in P:
    m,w=wdrec(p[0],int(p[1]))
    if not w:
        m=next((pr.get((nz(p[0]),int(p[1])+k)) for k in (0,-1,1) if pr.get((nz(p[0]),int(p[1])+k))),None)
        if not m: continue
        w=[None,0,'',0,0]
    qid,sl,dirs,wins,noms=w
    dirs=[x for x in dirs.split('|') if x][:2] or exdir(m.get('extract') or '')
    if p[2]=='Film' and dirs: p[2]='Dir. '+dirs[0]; stats['dirline']+=1
    labs=[('dir',f'was directed by {x}') for x in dirs]
    if wins: labs.append(('oscar','won at least one Oscar'))
    if wins or noms: labs.append(('nombp','was nominated for at least one Oscar'))
    for t,l in labs:
        if l in L:
            if add(p,L[l]): stats['add '+t]+=1
        else: pend[(t,l)].append(p)
# 2) add famous missing films
new=[]
for m in A:
    h=m.get('href'); w=W.get(h) if h else None
    if not w or w[1]<MINSL or m['year']<1920: continue
    if any((nz(m['title']),m['year']+k) in have for k in (-1,0,1)): continue
    ex=m.get('extract') or ''
    if re.search(r'short film|television film|TV film|direct-to-video|documentary series',ex[:300]) or (m['year']>=2026 and 'upcoming' in ex[:300]): continue
    have.add((nz(m['title']),m['year']))
    qid,sl,dirs,wins,noms=w; dirs=[x for x in dirs.split('|') if x][:2] or exdir(ex)
    p=[m['title'],str(m['year']),('Dir. '+dirs[0]) if dirs else 'Film',1 if sl>=30 else 0,[]]
    for t,l in labels(m['title'],m['year'],ex,m.get('genres',[]),dirs,m.get('cast',[]),wins,noms):
        if l in L: add(p,L[l])
        else: pend[(t,l)].append(p)
    P.append(p); new.append(p)
MIN={'cast':4,'dir':3,'myear':6,'letter':3,'series':2}
for (t,l),ps in pend.items():
    tot=len({id(x) for x in ps})
    if tot>=MIN.get(t,3):
        ci=cat(d,t,l)
        for x in ps: add(x,ci)
        stats['newcat '+t]+=1
print(dict(stats)); print('added films',len(new)); print(sorted([(p[0],p[1]) for p in new], key=lambda x:x[1])[-40:])
for p in P:
    if p[2].startswith('Dir. '): p[2]='Dir. '+re.sub(r'(?<=[a-z]{2})\. .*$','',p[2][5:])
for c in C:
    if c[0]=='dir': c[1]=re.sub(r'(?<=[a-z]{2})\. .*$','',c[1])
first={}
for i,c in enumerate(C):
    if c[1] in first:
        for p in P:
            if i in p[4]: rem(p,i); add(p,first[c[1]])
        c[1]=c[1]+' (dup)'; c[0]='x'
    else: first[c[1]]=i
save('movies',d)

import sys, csv, re, collections; sys.path.insert(0,'/root/aud/fix'); sys.path.insert(0,'/home/user/hall-of-chain/scripts'); from lib import *
from common import college
d=load('baseball'); P=d['players']; C=d['cats']
col={c[1][8:]:i for i,c in enumerate(C) if c[0]=='col'}
by={i:int(m.group(1)) for i,c in enumerate(C) if (m:=re.match(r'was born in (\d{4})$',c[1]))}
byname=collections.defaultdict(list)
for p in P:
    b=[by[i] for i in p[4] if i in by]
    for k in {nz(p[0]),nosuf(p[0])}|({nz(a) for a in p[5].split(' / ')} if len(p)>5 and isinstance(p[5],str) and p[5] else set()):
        byname[k].append((p,b[0] if b else None))
pend={}; unk=collections.Counter(); n=0; who=collections.Counter(); before=sum(1 for p in P if any(C[i][0]=='col' for i in p[4]))
ROWS=list(csv.DictReader(open('/root/aud/mlb_edu.csv')))
NEWOK=set(sys.argv[1:])
for r in ROWS:
    s=r['sl']
    if re.search(r'High School|Academy|Preparatory|\bPrep\b|Secondary|Escuela|Liceo|Colegio',s): continue
    s=re.sub(r'^(University of California), ', r'\1 - ', s); s=re.sub(r', ',' - ',s)
    s=s.replace('Indiana University Bloomington','Indiana University').replace('San José','San Jose')
    c=college(s)
    M_={'Saint Mary\'s College of California':"Saint Mary's",'California Polytechnic State':'Cal Poly','College of William & Mary':'College of William and Mary','Illinois Urbana-Champaign':'Illinois at Urbana-Champaign','Nebraska–Lincoln':'Nebraska at Lincoln','Wisconsin–Madison':'Wisconsin at Madison','Nevada':'Nevada-Reno','Minnesota–Twin Cities':'Minnesota','Miami Dade':None,'California State University':None,'Illinois System':None,'Indiana':'Indiana University-Bloomington','Virginia Tech':'Virginia Polytechnic Institute and State','Cal Poly':'California Polytechnic State University',"Saint Mary's":"St. Mary's College of California",'Maine':'Maine at Orono','California State Polytechnic University':'Cal Poly Pomona'}; c=M_.get(c,c)
    c=M_.get(c,c)
    if not c: continue
    if not c: continue
    if c not in col and c in NEWOK: col[c]=cat(d,'col','went to '+c)
    if c not in col: unk[c]+=1; pend.setdefault(c,[]).append(r); continue
    name=r['pl'].replace(', Jr.',' Jr.')
    cand=[]
    for k in {nz(name),nosuf(name)}: cand+=byname.get(k,[])
    cand=list({id(p):(p,b) for p,b in cand}.values())
    if r['by']: cand=[(p,b) for p,b in cand if b==int(r['by'])] 
    if len(cand)!=1: continue
    p=cand[0][0]
    if add(p,col[c]): n+=1; who[p[0]]+=1
after=sum(1 for p in P if any(C[i][0]=='col' for i in p[4]))
print('facts added',n,'players with a college',before,'->',after)
print('top unknown schools',unk.most_common(25))
REN={'Indiana University-Bloomington':'Indiana','Virginia Polytechnic Institute and State':'Virginia Tech','California Polytechnic State University':'Cal Poly',"St. Mary's College of California":"Saint Mary's (CA)",'Maine at Orono':'Maine','Illinois at Urbana-Champaign':'Illinois','Nebraska at Lincoln':'Nebraska','Wisconsin at Madison':'Wisconsin','Nevada-Reno':'Nevada','College of William and Mary':'William & Mary'}
ops={l for v in d['op'].values() for l in v} if isinstance(d.get('op'),dict) else set()
labels={c[1] for c in C}
for a,b in REN.items():
    i=next((k for k,c in enumerate(C) if c[1]=='went to '+a),None)
    if i is None or 'went to '+a in ops or 'went to '+b in labels: print('skip rename',a); continue
    C[i][1]='went to '+b
save('baseball',d)

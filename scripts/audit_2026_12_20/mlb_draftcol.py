import sys, json, re, collections; sys.path.insert(0,'/root/aud/fix'); sys.path.insert(0,'/home/user/hall-of-chain/scripts'); from lib import *
from common import college
d=load('baseball'); P=d['players']; C=d['cats']
REN={'California State University Fresno':'Fresno State','California State University Fullerton':'Cal State Fullerton','California State University Long Beach':'Long Beach State','California State University Los Angeles':'Cal State LA','California State University Northridge':'Cal State Northridge','Hawaii at Manoa':'Hawaii','Massachusetts Amherst':'UMass','Miami University of Ohio':'Miami (OH)','North Carolina at Chapel Hill':'North Carolina','North Carolina at Charlotte':'Charlotte','Pennsylvania State':'Penn State','Southern Illinois University Carbondale':'Southern Illinois','Louisiana at Lafayette':'Louisiana','Louisiana at Monroe':'ULM'}
ops={l for v in d['op'].values() for l in v} if isinstance(d.get('op'),dict) else set()
labels={c[1] for c in C}
for c in C:
    if c[0]=='col' and c[1][8:] in REN and c[1] not in ops and 'went to '+REN[c[1][8:]] not in labels: c[1]='went to '+REN[c[1][8:]]
col={c[1][8:]:i for i,c in enumerate(C) if c[0]=='col'}
by={i:int(m.group(1)) for i,c in enumerate(C) if (m:=re.match(r'was born in (\d{4})$',c[1]))}
byname=collections.defaultdict(list)
for p in P:
    b=[by[i] for i in p[4] if i in by]
    for k in {nz(p[0]),nosuf(p[0])}|({nz(a) for a in p[5].split(' / ')} if len(p)>5 and isinstance(p[5],str) and p[5] else set()):
        byname[k].append((p,b[0] if b else None))
M={'UNC':'North Carolina','UNC Chapel Hill':'North Carolina','Cal Poly San Luis Obispo':'Cal Poly','UC Berkeley':'California','Nebraska Lincoln':'Nebraska','Cal State Long Beach':'Long Beach State',"St. John's (NY)":"St. John's",'Southwest Missouri State':'Missouri State','Hawaii at Manoa':'Hawaii','Indiana':'Indiana','Virginia Tech':'Virginia Tech','Cal Poly':'Cal Poly','Maine':'Maine','Illinois':'Illinois','Nebraska':'Nebraska','Wisconsin':'Wisconsin','Nevada':'Nevada',"William & Mary":'William & Mary',"William and Mary":'William & Mary',
   "St. Mary's":"Saint Mary's (CA)","Saint Mary's":"Saint Mary's (CA)",'Cal State Fullerton':'Cal State Fullerton','Pittsburgh':'Pitt','Connecticut':'UConn','Central Florida':'UCF','Nevada-Las Vegas':'UNLV','UNLV':'UNLV','Texas-Arlington':'UT Arlington','Hawaii':'Hawaii','Miami (Fla.)':'Miami','Miami':'Miami'}
unk=collections.Counter(); n=0; ppl=set(); before=sum(1 for p in P if any(C[i][0]=='col' for i in p[4]))
for name,bys,school,deb in json.load(open('/root/aud/draft_rows.json')):
    if not school or re.search(r'\bHS\b|High School|H\.S\.|Academy|Prep|\bCC\b|\bJC\b|J\.C\.|Community|Junior|Coll\. of|Christian School|School$',school): continue
    c=college(school.replace(' Univ.',' University'))
    if not c: continue
    c=M.get(c,c)
    if c not in col:
        if c in ('UNC',): pass
        unk[c]+=1; continue
    cand=[]
    for k in {nz(name),nosuf(name)}: cand+=byname.get(k,[])
    cand=list({id(p):(p,b) for p,b in cand}.values())
    if bys: cand=[(p,b) for p,b in cand if b==int(bys)] or ([] if len(cand)!=1 else cand)
    if len(cand)!=1: continue
    p=cand[0][0]
    if add(p,col[c]): n+=1; ppl.add(p[0])
after=sum(1 for p in P if any(C[i][0]=='col' for i in p[4]))
print('facts',n,'players with college',before,'->',after); print(unk.most_common(40))
save('baseball',d)

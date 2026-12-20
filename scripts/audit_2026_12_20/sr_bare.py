# "Tony Gwynn Sr." -> "Tony Gwynn" (alias keeps "Sr.") when no other player has the bare name
from lib import *
import sys
for s in ['football','basketball','baseball','hockey']:
    d=load(s); names=collections.Counter(p[0] for p in d['players']); n=0
    for p in d['players']:
        if p[0].endswith(' Sr.'):
            b=p[0][:-4]
            if names[b]==0:
                al=[a for a in (p[5].split(' / ') if len(p)>5 and p[5] else []) if a!=b]+[p[0]]
                p[0]=b; p[5:]=[' / '.join(al)]; n+=1
    save(s,d); print(s,n)

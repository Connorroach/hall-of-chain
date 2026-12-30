"""Career boxes of every notable player in data/soccer.json -> /tmp/journeyman/soc/wt.json {"name|born 1976": wikitext}.
A plain name often leads to somebody else (Ronaldo, Luis Suárez), so those are tried again as "Name (footballer, born 1976)" and so on."""
import json,os,re
from wiki import pages
P=[p for p in json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../../data/soccer.json'))['players'] if p[3]==1]
key=lambda p:p[0]+'|'+p[1]
def right(p,w):
    b=re.search(r'birth[ _-]date[^\n]*?\|\s*(\d{4})\s*\|',w,re.I);y=re.search(r'\d{4}',p[1])
    return bool(re.search('nfobox (football|soccer) bio',w,re.I) and b and y and b[1]==y[0])
res={};left=P
for form in(['{n}'],['{n} (footballer)','{n} (footballer, born {y})','{n} (soccer)','{n} (soccer, born {y})','{n} (soccer player)']):
    T={key(p):[f.format(n=p[0],y=(re.search(r'\d{4}',p[1]) or [''])[0]) for f in form] for p in left};W=pages([t for v in T.values() for t in v])
    for p in left:
        for t in T[key(p)]:
            if t in W and right(p,W[t]):res[key(p)]=W[t];break
    left=[p for p in left if key(p) not in res];print(len(res),'found,',len(left),'left',flush=True)
    os.makedirs('/tmp/journeyman/soc',exist_ok=True);json.dump(res,open('/tmp/journeyman/soc/wt.json','w'))
print([key(p) for p in left[:60]])

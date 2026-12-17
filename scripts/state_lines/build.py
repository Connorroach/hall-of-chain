import json,sys,re
import os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from curated import *
DATA=os.path.join(HERE,'..','..','data','')
bb=json.load(open(DATA+'baseball.json'))
cats=bb['cats']
def ci(kind,label):
  return next(i for i,c in enumerate(cats) if c[0]==kind and c[1]==label)
STATES=json.load(open(os.path.join(HERE,'states.json')))
names=[s for s in STATES if s!='District of Columbia']
def parse(s):
  out=[]
  for item in s.split('|'):
    if not item: continue
    parts=item.split('=');out.append(parts)
  return out
qs={}  # type -> {state: [[name,alias...],...]}
def add(t,dct):
  qs[t]={k:parse(v) for k,v in dct.items() if v}
add('pro',PRO);add('d1',D1);add('cfb',CFB);add('hoops',HOOPS);add('coach',COACH)
# baseball derived
def fame(p): return len(p[4])
def bset(catidx,state):
  b=ci('bplace','was born in '+state)
  ps=[p for p in bb['players'] if catidx in p[4] and b in p[4]]
  ps.sort(key=fame,reverse=True)
  return [[p[0]] for p in ps]
allstar=ci('allstar','was an All-Star');hof=ci('hof','is in the Hall of Fame');mvp=ci('award','won an MVP award')
qs['allstar']={};qs['hof']={};mv=dict((k,parse(v)) for k,v in MVP.items() if v)
for s in names:
  try: ci('bplace','was born in '+s)
  except StopIteration: continue
  a=bset(allstar,s)
  if a: qs['allstar'][s]=a
  h=bset(hof,s)
  if h: qs['hof'][s]=h
  m=bset(mvp,s)
  if m: mv[s]=mv.get(s,[])+m
qs['mvp']=mv
def allwith(ci_):
  ps=[p for p in bb['players'] if ci_ in p[4]];ps.sort(key=fame,reverse=True);return [[p[0]] for p in ps]
pools={}
for t,d in qs.items():
  seen={};[seen.setdefault(a[0],a) for v in d.values() for a in v];pools[t]=list(seen.values())
for t,c_ in (('allstar',allstar),('hof',hof),('mvp',mvp)):
  have={a[0] for a in pools[t]};pools[t]+= [a for a in allwith(c_) if a[0] not in have]
for t,d in qs.items():
  for s in d: assert s in STATES,(t,s)
  print(t,len(d),'states',sum(len(v) for v in d.values()),'answers')
json.dump({'states':STATES,'q':qs,'pool':pools},open(os.path.join(HERE,'game.json'),'w'),separators=(',',':'))
import os;print(os.path.getsize(os.path.join(HERE,'game.json')))

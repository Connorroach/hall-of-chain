import sys,re; sys.path.insert(0,'/root/aud/fix'); from lib import *
d=load('football'); P=d['players']; C=d['cats']; L={c[1]:i for i,c in enumerate(C)}
pb=L['made a Pro Bowl']; ix=index(d)
txt=open(sys.argv[1]).read(); yr=int(sys.argv[2])
miss=[];amb=[]
for n in re.findall(r'([^,()]+) \(',txt):
    n=n.strip(); c=[i for i in set(ix.get(nz(n),[])+ix.get(nosuf(n),[])) if yrs(P[i]) and yrs(P[i])[0]<=yr-1<=yrs(P[i])[1]]
    if len(c)!=1: amb.append(n); continue
    if pb not in P[c[0]][4]: miss.append(n)
print(len(miss),miss,'amb',amb)

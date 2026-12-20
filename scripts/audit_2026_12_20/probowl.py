import sys,re,glob,os; sys.path.insert(0,'/root/aud/fix'); from lib import *
d=load('football'); P=d['players']; C=d['cats']; L={c[1]:i for i,c in enumerate(C)}
pb=L['made a Pro Bowl']; ix=index(d)
tot=0; amb=[]; nf=[]; added=[]
for f in sorted(glob.glob('/root/aud/pb/*.txt')):
    yr=int(os.path.basename(f)[:4])
    for n in open(f).read().split(','):
        n=re.sub(r'\s+',' ',n.replace('. ','.').strip())
        if not n: continue
        c=set(ix.get(nz(n),[])+ix.get(nosuf(n),[]))
        if not c: c={i for i,p in enumerate(P) if nosuf(p[0])==nosuf(n)}
        c=[i for i in c if yrs(P[i]) and yrs(P[i])[0]<=yr<=yrs(P[i])[1] and not str(P[i][1]).startswith('College')]
        if len(c)!=1: (amb if c else nf).append((yr,n)); continue
        if add(P[c[0]],pb): tot+=1; added.append(P[c[0]][0])
print('added',tot,sorted(set(added))[:400]); print('ambiguous',amb); print('not found',nf)
save('football',d)

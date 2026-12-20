import sys; sys.path.insert(0,'/root/aud/fix'); from lib import *
def one(d,n):
    r=[p for p in d['players'] if p[0]==n]; assert len(r)==1,(n,len(r)); return r[0]
g=load('geo'); L={c[1]:i for i,c in enumerate(g['cats'])}
add(one(g,'Russia'),L['is in Asia']); add(one(g,'Turkey'),L['is in Europe'])
for n in ('Iran','Egypt'): add(one(g,n),L['is in the Middle East'])
for n in ('Germany','Switzerland','Liechtenstein'): add(one(g,n),L['is in Central Europe'])
rem(one(g,'Zimbabwe'),L['uses the euro'])
save('geo',g)
b=load('basketball'); L={c[1]:i for i,c in enumerate(b['cats'])}
for n in ('Kevin Garnett','Moses Malone','Darryl Dawkins','Bill Willoughby'): print(n, add(one(b,n),L['went straight from high school to the NBA']))
save('basketball',b)
m=load('baseball'); L={c[1]:i for i,c in enumerate(m['cats'])}
print('ruth',add(one(m,'Babe Ruth'),L['was a lefty pitcher'])); save('baseball',m)

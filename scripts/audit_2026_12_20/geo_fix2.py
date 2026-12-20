import sys; sys.path.insert(0,'/root/aud/fix'); from lib import *
g=load('geo'); L={c[1]:i for i,c in enumerate(g['cats'])}
def one(n):
    r=[p for p in g['players'] if p[0]==n]; assert len(r)==1,n; return r[0]
ADD={'is (mostly) in the Southern Hemisphere':['Rwanda','DR Congo','Republic of the Congo','Nauru','Ecuador'],
 'is in Southern Africa':['Zimbabwe','Zambia','Mozambique','Malawi','Angola','Madagascar'],
 'is in East Africa':['South Sudan'],
 'is in Eastern Europe':['Serbia','Bosnia and Herzegovina','Montenegro','North Macedonia','Albania','Kosovo','Croatia'],
 'is in Western Europe':['Italy'],
 'is in Europe':['Georgia','Armenia','Azerbaijan','Kazakhstan'],
 'has the Danube flowing through it':['Ukraine']}
REM={'is in the Middle East':['Armenia','Azerbaijan','Georgia'],'is in South Asia':['Iran']}
for l,ns in ADD.items():
    for n in ns: add(one(n),L[l])
for l,ns in REM.items():
    for n in ns: rem(one(n),L[l])
save('geo',g)
g=load('geo'); L={c[1]:i for i,c in enumerate(g['cats'])}
for n in ('Austria','Switzerland'): add(one(n),L['has German as an official language'])
add(one('Rwanda'),L['has Swahili as an official language']); add(one('Burundi'),L['has English as an official language'])
for n in ('Azerbaijan','Turkmenistan','Uzbekistan'): rem(one(n),L['has Russian as an official language'])
for l in ('uses a currency called the pound','uses a currency called the rupee'): rem(one('Zimbabwe'),L[l])
for n in ('Brazil','Algeria'): add(one(n),L['has a capital named after the country (like Mexico City)'])
save('geo',g)
g=load('geo'); L={c[1]:i for i,c in enumerate(g['cats'])}
rem(one('Zimbabwe'),L['is in the Commonwealth']); save('geo',g)

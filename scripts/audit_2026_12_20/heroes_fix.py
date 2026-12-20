import sys; sys.path.insert(0,'/root/aud/fix'); from lib import *
d=load('heroes'); P=d['players']; C=d['cats']
L={c[1]:i for i,c in enumerate(C)}
def P_(n): 
    r=[p for p in P if p[0]==n]; assert len(r)==1,n; return r[0]
def alias(n,a):
    p=P_(n)
    while len(p)<6: p.append('')
    if nz(a) not in nz(p[5]): p[5]=' / '.join(x for x in [p[5],a] if x)
add(P_('Batgirl'),L['is part of the Batman Family'])
add(P_('Mantis'),L['has been a member of the Guardians of the Galaxy'])
add(P_('Captain America'),L['has appeared in an animated movie'])
alias('Captain Marvel (Billy Batson)','Shazam'); alias('Hal Jordan','Green Lantern'); alias('Mister Freeze','Mr. Freeze')
alias('Professor Zoom','Reverse-Flash'); alias('Static','Static Shock'); alias('Spider-Gwen','Ghost-Spider')
SCR=L['has been played by a real actor in a live-action movie or show']
NEW=[
 ('Morbius','Debuted 1971','Marvel','Michael Morbius',['is a Spider-Man villain','has starred in their own live-action movie','first appeared in the 1970s','is a Marvel character','has appeared in an animated TV series',None]),
 ('Killmonger','Debuted 1973','Marvel','Erik Killmonger / N\'Jadaka',['has appeared in the Marvel Cinematic Universe','first appeared in the 1970s','is a Marvel character',None]),
 ('Yelena Belova','Debuted 1999','Marvel','Black Widow',['has appeared in the Marvel Cinematic Universe','first appeared in the 1990s','is a Marvel character','has been a member of the Thunderbolts','has no superpowers (just skills, gadgets or money)',None]),
 ('Hawkman','Debuted 1940','DC','Carter Hall',['has been a member of the Justice Society','has been a member of the Justice League','has appeared in a live-action DC movie','has appeared in a live-action TV series','has appeared in an animated TV series','can fly','first appeared in the 1940s','is a DC character','has "Hawk" in their name','has "Man" in their name',None]),
 ('Mad Hatter','Debuted 1948','DC','Jervis Tetch',['is a Batman villain','has appeared in a live-action TV series','has appeared in an animated TV series','first appeared in the 1940s','is a DC character',None]),
 ('Hush','Debuted 2002','DC','Thomas Elliot',['is a Batman villain','has appeared in an animated movie','first appeared in the 2000s','is a DC character','has no superpowers (just skills, gadgets or money)']),
 ('Booster Gold','Debuted 1986','DC','Michael Jon Carter',['has been a member of the Justice League','has appeared in an animated TV series','has appeared in a live-action TV series','first appeared in the 1980s','is a DC character',None]),
]
have={p[0] for p in P}
for n,y,pub,rn,cl in NEW:
    if n in have: continue
    cs=sorted({L[c] if c else SCR for c in cl})
    P.append([n,y,pub,1,cs,rn]); print('added',n)
save('heroes',d)

# hand-add famous Oscar films the source data lacks
import re
from lib import *
F=[('Moonlight','2016','Barry Jenkins',['Mahershala Ali','Naomie Harris','Janelle Monáe','Trevante Rhodes','André Holland'],'A24',['drama'],[]),
('Poor Things','2023','Yorgos Lanthimos',['Emma Stone','Mark Ruffalo','Willem Dafoe','Ramy Youssef'],'Searchlight',['comedy','sci-fi movie'],['novel or book']),
('Killers of the Flower Moon','2023','Martin Scorsese',['Leonardo DiCaprio','Robert De Niro','Lily Gladstone','Jesse Plemons','Brendan Fraser'],'Apple',['drama','crime movie','western'],['novel or book','true story']),
('Maestro','2023','Bradley Cooper',['Bradley Cooper','Carey Mulligan','Matt Bomer','Maya Hawke'],'Netflix',['drama'],['true story']),
('Hamnet','2025','Chloé Zhao',['Jessie Buckley','Paul Mescal','Emily Watson','Joe Alwyn'],'Focus',['drama'],['novel or book']),
('Bugonia','2025','Yorgos Lanthimos',['Emma Stone','Jesse Plemons','Alicia Silverstone'],'Focus',['comedy','sci-fi movie'],['remake']),
('Train Dreams','2025','Clint Bentley',['Joel Edgerton','Felicity Jones','William H. Macy','Kerry Condon'],'Netflix',['drama'],['novel or book']),
('Parasite','2019','Bong Joon-ho',['Song Kang-ho','Choi Woo-shik','Park So-dam'],'Neon',['drama','comedy','thriller'],[]),
('Lawrence of Arabia','1962','David Lean',["Peter O'Toole",'Alec Guinness','Anthony Quinn','Omar Sharif'],'Columbia',['drama','war movie'],['true story']),
('The Bridge on the River Kwai','1957','David Lean',['Alec Guinness','William Holden','Jack Hawkins'],'Columbia',['drama','war movie'],['novel or book'])]
BP=['Moonlight','Parasite','Lawrence of Arabia','The Bridge on the River Kwai','Birdman']
d=load('movies'); ix=index(d); n=0
def find(pref):
    for i,c in enumerate(d['cats']):
        if c[1]==pref: return i
for t,y,dr,cast,co,gen,bas in F:
    if any(d['players'][i][1]==y for i in ix.get(nz(t),[])): continue
    p=[t,y,'Dir. '+dr,1,[]]
    add(p,find('was directed by '+dr))
    for c in cast: add(p,find('stars '+c))
    for i,c in enumerate(d['cats']):
        if c[0]=='company' and co.lower() in c[1].lower(): add(p,i)
    for g in gen: add(p,find('is a '+g)); add(p,find('is an '+g))
    for b in bas: add(p,find(('is a ' if b=='remake' else 'is based on a ')+b))
    add(p,find('came out in the %ds'%(int(y)//10*10))); add(p,find('came out in '+y))
    tt=re.sub(r'^(The|A|An) ','',t); add(p,find('has a title starting with %s (ignoring The, A or An)'%tt[0].upper()))
    if len(t.split())==1: add(p,find('has a one-word title'))
    for i,c in enumerate(d['cats']):
        m=re.match(r'has "(\w+)" in the title',c[1])
        if m and m.group(1).lower() in nz(t).split(): add(p,i)
    d['players'].append(p); n+=1
    print(t,[d['cats'][i][1] for i in p[4]])
for p in d['players']:
    if p[0]=='Birdman or (The Unexpected Virtue of Ignorance)': p[0]='Birdman'; p[5:]=['Birdman or (The Unexpected Virtue of Ignorance)']
    if p[0] in BP and p[1] in('2016','2019','1962','1957','2014'):
        add(p,7); add(p,find('was nominated for at least one Oscar')); add(p,find('won at least one Oscar'))
save('movies',d); print('added',n)

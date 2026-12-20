import sys,re; sys.path.insert(0,'/root/aud/fix'); from lib import *
d=load('movies'); P=d['players']; C=d['cats']; L={c[1]:i for i,c in enumerate(C)}
W=['Barbie|2023','Poor Things|2023','Dune: Part Two|2024','Wicked|2024','Conclave|2024','Anora|2024','The Brutalist|2024','Dune|2021','Top Gun: Maverick|2022','Avatar: The Way of Water|2022','Everything Everywhere All at Once|2022','Black Panther: Wakanda Forever|2022','One Battle After Another|2025','Oppenheimer|2023','Tenet|2020','Soul|2020','Encanto|2021','Spider-Man: Into the Spider-Verse|2018','Coco|2017','Joker|2019','Ford v Ferrari|2019','Once Upon a Time in Hollywood|2019','Toy Story 4|2019','1917|2019','Black Panther|2018','Bohemian Rhapsody|2018','Green Book|2018','A Star Is Born|2018','Dunkirk|2017','Blade Runner 2049|2017','Get Out|2017','Three Billboards Outside Ebbing, Missouri|2017','La La Land|2016','Moonlight|2016','Zootopia|2016','Inside Out|2015','Mad Max: Fury Road|2015','The Revenant|2015','Whiplash|2014','Interstellar|2014','Frozen|2013','Gravity|2013']
N=['Killers of the Flower Moon|2023','Maestro|2023','Past Lives|2023','Inside Out 2|2024','The Wild Robot|2024','A Complete Unknown|2024','Elvis|2022','The Fabelmans|2022','Glass Onion: A Knives Out Mystery|2022','Spider-Man: Across the Spider-Verse|2023','Sinners|2025','Frankenstein|2025','Marty Supreme|2025','Avatar: Fire and Ash|2025','Wicked: For Good|2025','Hamnet|2025','F1|2025','Bugonia|2025','Train Dreams|2025','KPop Demon Hunters|2025','Zootopia 2|2025','Elio|2025']
byk={(nz(p[0]),p[1]):p for p in P}
miss=[]
for lst,labs in ((W,['won at least one Oscar','was nominated for at least one Oscar']),(N,['was nominated for at least one Oscar'])):
    for k in lst:
        t,y=k.split('|'); p=byk.get((nz(t),y))
        if not p: miss.append(k); continue
        for l in labs: add(p,L[l])
print('not in data',miss)
hg=cat(d,'based','was the highest-grossing movie of its year')
for line in open('/root/aud/fix/topgross.txt'):
    y,t=[x.strip() for x in line.split('|')]
    t={"Harry Potter and the Philosopher's Stone":"Harry Potter and the Sorcerer's Stone"}.get(t,t)
    p=byk.get((nz(t),y))
    if not p: p=next((q for q in P if nz(q[0])==nz(t) and abs(int(q[1])-int(y))<=1),None)
    if p: add(p,hg)
    else: miss.append(t)
print('hg missing',miss[-30:]); print('hg size',sum(1 for p in P if hg in p[4]))
save('movies',d)

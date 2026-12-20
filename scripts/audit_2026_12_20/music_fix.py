import sys, json, re, collections; sys.path.insert(0,'/root/aud/fix'); from lib import *
d=load('music'); P=d['players']; C=d['cats']; L={c[1]:i for i,c in enumerate(C)}
W=json.load(open('/root/aud/wdmusic.json'))
RULES=[('is a rapper or hip-hop artist',r'hip hop|hip-hop|\brap\b|trap music|gangsta|drill|crunk|grime|horrorcore'),
 ('is a rock artist',r'\brock\b|metal|punk|grunge|rockabilly|new wave|britpop|emo\b'),
 ('is an R&B artist',r'r&b|rhythm and blues|\bsoul\b|funk|motown|doo-wop|new jack swing|quiet storm'),
 ('is a pop artist',r'^pop music$|dance-pop|teen pop|synth-pop|electropop|pop rock|power pop|bubblegum|k-pop|^pop$|indie pop|sophisti-pop|art pop|europop'),
 ('is a Latin artist',r'latin|reggaeton|salsa|bachata|merengue|cumbia|regional mexican|banda|corrido|tejano|mariachi|ranchera|urbano'),
 ('is an electronic or dance (EDM) artist',r'electronic dance|\bedm\b|house music|techno|trance|dubstep|electro house|big room|future bass|drum and bass|progressive house|electronic music')]
stats=collections.Counter()
for p in P:
    w=W.get(p[0])
    if not w: continue
    g=[x.lower() for x in w[1].split('|')]
    for lab,rx in RULES:
        if lab in L and sum(1 for x in g if re.search(rx,x))>=1:
            # require the genre be a main one: at least 1 match, and for pop require it not be only rock-adjacent
            if add(p,L[lab]): stats[lab]+=1
print(dict(stats))
for lab,_ in RULES: print(lab, sum(1 for p in P if L[lab] in p[4]))
save('music',d)

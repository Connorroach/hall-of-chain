"""Soccer: career boxes of English Wikipedia articles, checked against data/soccer.json."""
import sys
from common_jm import *
REPO,OUT,ORD=sys.argv[1:4]
W=json.load(open('/tmp/journeyman/soc/wt.json'));D=json.load(open(f'{REPO}/data/soccer.json'));C=D['cats']
LAB=[c[1][11:].removeprefix('the ') for c in C if c[0]=='team']
JUNK=r"\b(f\.?c\.?|a\.?f\.?c\.?|c\.?f\.?|s\.?c\.?|a\.?c\.?|a\.?s\.?|s\.?s\.?c?\.?|s\.?l\.?|u\.?c\.?|r\.?c\.?d?\.?|s\.?k\.?|j\.?k\.?|f\.?k\.?|n\.?k\.?|gnk|hnk|pfc|fbpa|bc|cfc|sv|vfb|vfl|tsg|tsv|ogc|osc|ca|cr|se|sfc|acf|w\.?f\.?c\.?|ladies|women|calcio|balompié|kv|bk|if|rsc|r\.s\.c\.|1899|1913|1907|1909|1919|1917|1860|1936|04|05|1\.|foot-ball|futebol|football club|football|clube?|esporte|sport|sociedade esportiva|de fútbol|de|do|do rio|kaa|krc|ssc|usl?|u\.s\.)(?!\w)|\(.*?\)"
def base(t):return re.sub(r'\s+',' ',re.sub(JUNK,' ',t,flags=re.I)).strip(' .')
AL={'Milan':'AC Milan','AC Milan':'AC Milan','A.C. Milan':'AC Milan','FC Bayern Munich':'Bayern Munich','Olympique de Marseille':'Marseille','Olympique Lyonnais':'Lyon','OL Lyonnes':'Lyon','Bayer 04 Leverkusen':'Bayer Leverkusen','Hamburger SV':'Hamburg','FC Schalke 04':'Schalke','VfB Stuttgart':'Stuttgart','VfL Wolfsburg':'Wolfsburg','Borussia Mönchengladbach':'Mönchengladbach','PSV Eindhoven':'PSV','Club Atlético River Plate':'River Plate','Sport Club Corinthians Paulista':'Corinthians','Sociedade Esportiva Palmeiras':'Palmeiras','SE Palmeiras':'Palmeiras','Clube de Regatas do Flamengo':'Flamengo','CR Flamengo':'Flamengo','Wolverhampton Wanderers F.C.':'Wolves','West Ham United F.C.':'West Ham','Tottenham Hotspur F.C.':'Tottenham','Tottenham Hotspur F.C. Women':'Tottenham','Brighton & Hove Albion F.C.':'Brighton','Bolton Wanderers F.C.':'Bolton','AS Monaco FC':'Monaco','Lille OSC':'Lille','Parma Calcio 1913':'Parma','C.D. Guadalajara':'Chivas (Guadalajara)','CD Guadalajara':'Chivas (Guadalajara)','Los Angeles FC':'LAFC','Tigres UANL':'Tigres','C.F. Monterrey':'Monterrey','CF Monterrey':'Monterrey','Al-Nassr FC':'Al Nassr','Al Nassr FC':'Al Nassr','Al Hilal SFC':'Al Hilal','Al-Hilal SFC':'Al Hilal','Al-Ahli Saudi FC':'Al-Ahli','Al-Ittihad Club (Jeddah)':'Al-Ittihad','Ittihad FC':'Al-Ittihad','Real Betis':'Real Betis','Athletic Bilbao':'Athletic Bilbao','Real Madrid CF':'Real Madrid','Real Madrid Femenino':'Real Madrid','FC Barcelona Femení':'Barcelona','Atlético Madrid Femenino':'Atlético Madrid','Montreal Impact':'CF Montréal','Seattle Reign FC':'Seattle Reign','OL Reign':'Seattle Reign','Sky Blue FC':'Gotham FC','NJ/NY Gotham FC':'Gotham FC','Chicago Red Stars':'Chicago Stars (Red Stars)','Kansas City Wizards':'Sporting Kansas City','MetroStars':'New York Red Bulls','Leeds United F.C.':'Leeds United','Santos FC':'Santos','Santos FC (women)':'Santos','São Paulo FC':'São Paulo','CR Vasco da Gama':'Vasco da Gama','Juventus F.C.':'Juventus','Inter Milan':'Inter Milan','New York Cosmos (1970–1985)':'New York Cosmos','Chivas USA':'Chivas USA','San Jose Clash':'San Jose Earthquakes','Dallas Burn':'FC Dallas','Columbus Crew SC':'Columbus Crew','Chicago Fire FC':'Chicago Fire','Grêmio Foot-Ball Porto Alegrense':'Grêmio','Grêmio FBPA':'Grêmio','Sport Club Internacional':'Internacional','Cruzeiro Esporte Clube':'Cruzeiro','Clube Atlético Mineiro':'Atlético Mineiro','FC Girondins de Bordeaux':'Bordeaux','Deportivo de La Coruña':'Deportivo La Coruña','1. FC Köln':'Köln','FC Red Bull Salzburg':'Red Bull Salzburg','FC Zenit Saint Petersburg':'Zenit','PFC CSKA Moscow':'CSKA Moscow','GNK Dinamo Zagreb':'Dinamo Zagreb','AS Saint-Étienne':'Saint-Étienne','RCD Espanyol':'Espanyol','Queens Park Rangers F.C.':'QPR','West Bromwich Albion F.C.':'West Brom','Birmingham City F.C.':'Birmingham City','Club Nacional de Football':'Nacional','RSC Anderlecht':'Anderlecht','AZ Alkmaar':'AZ Alkmaar','Sporting CP':'Sporting CP','Racing Club de Avellaneda':'Racing Club','Club Atlético Independiente':'Independiente','Botafogo de Futebol e Regatas':'Botafogo'}
for l in LAB:AL.setdefault(l,l)
KN=set(x.split(',')[0] for x in re.search(r'const KIT=\{\};`(.*?)`',open(REPO+'/journeyman.js').read(),re.S)[1].split('|'))   # clubs with a drawn shirt
BL={norm(base(l)):l for l in LAB if norm(base(l))}
KB={k:n for n in sorted(KN) for k in {norm(n),norm(base(n)),norm('Real '+n) if n in('Zaragoza','Valladolid') else norm(n)} if k}
RES=re.compile(r"( II| III| B| C|Castilla|Reserves|Atlètic|Mestalla|Next Gen|Primavera|\bU-?\d\d|Academy|Youth|Under-|Promesas|Sevilla Atlético|\bJong\b|Fortuna|Juvenil|Amateur|Subiza|Bilbao Athletic|Atlético Madrid B)( \(.*\))?$|^Jong |U-?2\d|Reserves")
def club(target,shown):
    t=target.strip().replace('_',' ').split('#')[0]
    if t in AL:return AL[t]
    b=norm(base(t))
    if b in BL:return BL[b]
    if b in KB:return KB[b]
    if '1970' not in t and shown and shown.strip() in AL:return AL[shown.strip()]
    return re.sub(r'\s*\(.*?\)','',(shown or base(t) or t)).strip().replace('|','').replace(',','')
def clean(x):return re.sub(r'<!--.*?-->|<ref[^>/]*/>|<ref.*?</ref>|\'\'\'?|&nbsp;|\{\{nowrap\||\{\{0\}\}','',x,flags=re.S)
def path(w):
    w=clean(w)
    if 'nfobox football bio' not in w.lower() and 'nfobox soccer bio' not in w.lower():return
    F={}
    for m in re.finditer(r'\|\s*(years|clubs)(\d+)\s*=[ \t]*([^\n]*)',w):F.setdefault(int(m[2]),{}).setdefault(m[1],m[3])
    o=[]
    for n in sorted(F):
        y,c=F[n].get('years','').strip(),F[n].get('clubs','').strip()
        if not c:continue
        l=re.search(r'\[\[([^\]|]+)(?:\|([^\]]*))?\]\]',c);nm=(l[1],l[2] or l[1]) if l else (re.sub(r'→|\(loan\)|\(.*?\)|[{}\[\]]','',c).strip(),)*2
        if not nm[0] or RES.search(nm[0].strip()) or RES.search((nm[1] or '').strip()):continue
        y=re.sub(r'[–—−]|&ndash;|\{\{ndash\}\}','-',y);m=re.fullmatch(r'\s*(\d{4})\s*(-?)\s*(\d{4}|\d\d)?\s*(present)?\s*',y)
        if not m:return
        a=int(m[1]);b=(int(m[3]) if len(m[3])==4 else a//100*100+int(m[3])) if m[3] else 'now' if m[2] else a
        o.append((club(*nm),a,b,int('loan' in c.lower())))
    if sum(b=='now' for _,_,b,l in o if not l)>1:return
    # the years must run forward
    if any(o[i][1]<o[i-1][1] for i in range(1,len(o))):return
    out=[]
    for x in o:
        if out and out[-1][0]==x[0] and (out[-1][3]==x[3] or not x[3] or not out[-1][3]):
            out[-1][2]=x[2];out[-1][3]=out[-1][3]&x[3]
        else:out.append(list(x))
    return out
if __name__=='__main__':
    every={};ans={};why=collections.Counter();other=collections.Counter()
    POS={'GK':'Goalkeeper','DF':'Defender','MF':'Midfielder','FW':'Forward'}
    for r,p in enumerate(D['players']):
        if p[3]!=1:continue
        w=W.get(p[0]+'|'+p[1]);st=path(w) if w else None
        if not st:why['no clear career box']+=1;continue
        by=re.search(r'\d{4}',p[1]);bw=re.search(r'birth[ _-]date[^\n]*?\|\s*(\d{4})\s*\|',w,re.I)
        if not by or not bw or by.group()!=bw[1]:why['birth year unclear']+=1;continue
        t=lambda k:[C[i][1] for i in p[4] if C[i][0]==k]
        big=len(t('strophy'))+len(t('ctitle'))+len(t('sboot'))*2+len(t('wcwin'))*2+len(t('wcgoal'))
        f=100-r/18+min(big,8)*7+(12 if st[-1][2]=='now' or st[-1][2]>=2018 else 0)+(10 if int(by.group())>=1975 else -25)
        every[r]=(f,p[0],' / '.join(POS.get(x,x) for x in p[2].split('/')),text(st),(p[5].split(' / ')[0] if len(p)>5 and p[5] else None))
        if len(st)<2 or int(by.group())<1965:continue
        have={x[11:].removeprefix('the ') for x in t('team')};mine={x[0] for x in st}&set(LAB)
        if have!=mine:why['clubs differ']+=1;(r<260 and print('  differs',p[0],sorted(have-mine),sorted(mine-have)));continue
        un=[x[0] for x in st if x[0] not in KN]
        for u in un:other[u]+=1
        if len(set(mine))<2 and not r<120:why['one known club']+=1;continue
        if len(un)*2>len(st):why['mostly small clubs']+=1;continue
        n=t('natl');b=re.sub('^played for the | national team.*','',n[0]) if n else None
        if b:ans[r]='National team: '+b
        else:why['no national team']+=1
    print(why);print(other.most_common(150));finish('soccer',every,ans,OUT,ORD,(70,120,150,180),keep=3000)

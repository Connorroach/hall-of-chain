import sys, json, glob, re; sys.path.insert(0,'/root/aud/fix'); from lib import *
d=load('hockey'); P=d['players']; C=d['cats']
L={c[1]:i for i,c in enumerate(C)}
PROV={'AB':'Alberta','BC':'British Columbia','MB':'Manitoba','NB':'New Brunswick','NL':'Newfoundland and Labrador','NS':'Nova Scotia','ON':'Ontario','PE':'Prince Edward Island','QC':'Quebec','SK':'Saskatchewan',
 'AK':'Alaska','AZ':'Arizona','CA':'California','CO':'Colorado','CT':'Connecticut','DC':'District of Columbia','FL':'Florida','GA':'Georgia','IL':'Illinois','IN':'Indiana','IA':'Iowa','ME':'Maine','MA':'Massachusetts','MI':'Michigan','MN':'Minnesota','MO':'Missouri','NE':'Nebraska','NH':'New Hampshire','NJ':'New Jersey','NY':'New York','NC':'North Carolina','ND':'North Dakota','OH':'Ohio','OK':'Oklahoma','PA':'Pennsylvania','RI':'Rhode Island','TX':'Texas','UT':'Utah','VA':'Virginia','WA':'Washington','WI':'Wisconsin'}
CTRY={'AUT':'Austria','BLR':'Belarus','CHE':'Switzerland','CZE':'Czechia','DEU':'Germany','DNK':'Denmark','FIN':'Finland','FRA':'France','GBR':'the UK','KAZ':'Kazakhstan','LVA':'Latvia','NOR':'Norway','POL':'Poland','RUS':'Russia','SVK':'Slovakia','SWE':'Sweden','UKR':'Ukraine','USA':'the USA'}
MON=['January','February','March','April','May','June','July','August','September','October','November','December']
R={}
for f in glob.glob('/root/aud/nhl/*.json'):
    j=json.load(open(f))
    for g in ('forwards','defensemen','goalies'):
        for x in j.get(g,[]):
            n=nz(x['firstName']['default']+' '+x['lastName']['default'])
            R.setdefault(n,{})[x['id']]=x
ix=index(d,alias=False); n=0
for p in P:
    y=yrs(p)
    if not y or y[0]<2021: continue
    if any(C[i][0] in ('born','month') for i in p[4]): continue
    c=R.get(nz(p[0]),{})
    if len(c)!=1: continue
    x=list(c.values())[0]; bd=x.get('birthDate')
    if not bd: continue
    by,bm=int(bd[:4]),int(bd[5:7])
    add(p,L.get('was born in %d'%by)); add(p,L['was born in '+MON[bm-1]])
    pr=x.get('birthStateProvince',{}).get('default') if x.get('birthStateProvince') else None
    if pr and PROV.get(pr): add(p,L.get('was born in '+PROV[pr]))
    ct=CTRY.get(x.get('birthCountry'))
    if ct: add(p,L.get('was born in '+ct))
    # teenager at debut: debut season starts in autumn of y[0]-? spans use season start? check: age on Sep 15 of first year
    import datetime
    age=(datetime.date(y[0],9,15)-datetime.date(by,bm,int(bd[8:10]))).days/365.25
    if age<20: add(p,L['debuted as a teenager'])
    n+=1
print('filled',n); save('hockey',d)

import re,glob,json,os
def link_text(s):
    m=re.search(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]',s)
    if m: return m.group(1).strip(), (m.group(2) or m.group(1)).strip()
    t=re.sub(r'<[^>]+>|\{\{[^}]*\}\}|\'\'+','',s).strip(); return t,t
def clean(s):
    s=re.sub(r'\{\{\s*sortname\s*\|([^|}]+)\|([^|}]+)(?:\|([^|}=]+))?[^}]*\}\}',lambda m:f"[[{(m.group(3) or (m.group(1)+' '+m.group(2))).strip()}|{m.group(1).strip()} {m.group(2).strip()}]]",s,flags=re.I)
    return re.sub(r'<ref.*?(</ref>|/>)|<sup>.*?</sup>|<[^>]+>','',s,flags=re.S)
out=[]
for f in sorted(glob.glob('/tmp/drafts/*.txt')):
    y,lg=os.path.basename(f)[:-4].split('_'); y=int(y); t=open(f).read()
    if len(t)<5000: print('MISSING',f); continue
    # template rows
    for m in re.finditer(r'\{\{NFLDraft-row(.*?)\}\}\s*$',t,flags=re.M|re.S):
        kv={}
        for part in re.split(r'\|(?![^\[]*\]\])',m.group(1)):
            if '=' in part: k,v=part.split('=',1); kv[k.strip()]=v.strip()
        name=(kv.get('dab') or f"{kv.get('first','')} {kv.get('last','')}").strip()
        out.append(dict(y=y,lg=lg,rnd=int(re.sub(r'\D','',kv.get('round','0')) or 0),pick=int(re.sub(r'\D','',kv.get('picknum','0')) or 0),
            team=kv.get('teamdab') or kv.get('team',''),team0=kv.get('team',''),name=re.sub(r'\s*\(.*?\)','',name),col=kv.get('collegelink') or kv.get('collegeteam',''),pos=kv.get('position','')))
    # wikitables
    rnd=0
    for blk in re.split(r'\n(?==)',t):
        h=re.match(r'=+\s*([^=]+?)\s*=+',blk)
        if h:
            m=re.search(r'Round\s+(\d+|one|two|three|four|five)\b',h.group(1),re.I)
            words={'one':1,'two':2,'three':3,'four':4,'five':5}
            if m: rnd=int(m.group(1)) if m.group(1).isdigit() else words[m.group(1).lower()]
            elif re.search(r'round',h.group(1),re.I): rnd=0
        for row in blk.split('\n|-')[1:]:
            row=clean(row)
            cells=[c for c in re.split(r'\|\||\n\|',('\n'+row.split('\n',1)[-1]) if not row.startswith('|') else '\n'+row) if c.strip()]
            cells=[re.sub(r'^[^|\[]*\|(?![^\[]*\]\])','',c,count=1) if re.match(r'\s*(style|align|bgcolor|rowspan)',c) else c for c in cells]
            cells=[c.strip() for c in cells if c.strip() and not c.strip().startswith('!')]
            if len(cells)<4: continue
            pick=0; i=0
            if re.fullmatch(r'\d+',cells[0]): pick=int(cells[0]); i=1
            if i==1 and len(cells)>=5 and re.fullmatch(r'\d+',cells[1]): i=2   # round || pick
            team=link_text(cells[i]); pl=link_text(cells[i+1])
            if not re.search(r'[A-Za-z]{3}',team[1]) or not re.search(r'[A-Za-z]',pl[1]): continue
            col=link_text(cells[i+3])[1] if len(cells)>i+3 else ''
            out.append(dict(y=y,lg=lg,rnd=rnd,pick=pick,team=re.sub(r'^\d{4} | season$','',team[0]),team0=team[1],name=re.sub(r'\s*\(.*?\)','',pl[0]),col=col,pos=link_text(cells[i+2])[1]))
json.dump(out,open('/tmp/dp/picks.json','w'))
import collections
c=collections.Counter((o['y'],o['lg']) for o in out); r1=collections.Counter((o['y'],o['lg']) for o in out if o['rnd']==1)
for k in sorted(c): print(k,c[k],r1[k],end=' | ')

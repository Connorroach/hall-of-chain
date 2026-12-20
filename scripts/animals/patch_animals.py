# Adds the Animals subject to the live index.html (which already has Geography) and account.js.
# usage: python3 patch_animals.py <repo dir>   (needs <repo>/data/animals.json already written)
import sys, os
R = sys.argv[1]
def patch(fn, edits):
    p = os.path.join(R, fn); s = open(p, encoding='utf-8').read()
    for a, b in edits:
        c = s.count(a); assert c == 1, (fn, c, a[:100]); s = s.replace(a, b)
    open(p, 'w', encoding='utf-8').write(s)
size = os.path.getsize(os.path.join(R, 'data/animals.json'))
ART = ('<svg class="art" viewBox="0 0 300 320" preserveAspectRatio="xMidYMid slice"><rect width="300" height="320" fill="#163a24"/>'
  '<g fill="#1f5a33"><path d="M-20 60C40 20 90 40 110 90 60 100 10 90-20 60z"/><path d="M320 40C260 0 200 30 190 80c50 8 100-6 130-40z"/>'
  '<path d="M-10 250c50-40 110-30 130 20-50 20-100 14-130-20z"/><path d="M310 260c-40-50-110-50-130 0 46 24 96 26 130 0z"/></g>'
  '<g fill="#2e7d46" opacity=".8"><path d="M30 150c30-30 70-26 84 6-34 14-64 12-84-6z"/><path d="M270 150c-30-30-70-26-84 6 34 14 64 12 84-6z"/></g>'
  '<g fill="#f4a261"><ellipse cx="150" cy="170" rx="44" ry="38"/><ellipse cx="98" cy="118" rx="17" ry="23" transform="rotate(-20 98 118)"/>'
  '<ellipse cx="132" cy="92" rx="17" ry="24" transform="rotate(-6 132 92)"/><ellipse cx="168" cy="92" rx="17" ry="24" transform="rotate(6 168 92)"/>'
  '<ellipse cx="202" cy="118" rx="17" ry="23" transform="rotate(20 202 118)"/></g>'
  '<rect width="300" height="320" fill="url(#agr)"/><defs><linearGradient id="agr" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#000" stop-opacity="0"/>'
  '<stop offset="1" stop-color="#000" stop-opacity=".75"/></linearGradient></defs></svg>')
TIERS = 'zcls:1,zdiet:1,zfly:1,zhome:1,zcont:1,zhab:2,zgrp:2,zlook:2,zteam:2,zus:2,zname:3,zbeh:3,zsub:3,zmov:3,zzod:3,zins:3,zcomb:3,zboth:4,zstb:4,zthr:4,zbaby:4,zisl:4,znat:3'
patch('index.html', [
  ("&family=Lilita+One&", "&family=Lilita+One&family=Luckiest+Guy&"),
  ('<a href="#geo"><i>\U0001F30D </i>Geography</a></div>', '<a href="#geo"><i>\U0001F30D </i><u>Geography</u><s>Geo</s></a><a href="#animals"><i>\U0001F43E </i>Animals</a></div>'),
  ("  blurb:'Every country in the world: continents, borders, languages, seas, rivers, Olympic hosts and more.'};\n",
   "  blurb:'Every country in the world: continents, borders, languages, seas, rivers, Olympic hosts and more.'};\n"
   "SP.animals = {name:'Animals',lg:'Animals',grp:'pop',file:'data/animals.json',size:%d,em:'\\u{1F43E}',noun:'animal',nouns:'animals',art:'an',who:'that',all:'animal',ph:'Start typing an animal',\n"
   "  blurb:'About 300 well-known animals: where they live, what they eat, their families, team mascots, movie characters and more.'};\n" % size),
  ("geo:['Tourist','Backpacker','World Traveler','Explorer']};", "geo:['Tourist','Backpacker','World Traveler','Explorer'], animals:['Zoo Visitor','Ranger','Zookeeper','Wildlife Expert']};"),
  ("geo:`<svg class=\"art\"", "animals:`" + ART + "`,\ngeo:`<svg class=\"art\""),
  ("gsea:3};", "gsea:3," + TIERS + "};"),
  ("gbord:'border',", "gbord:'border',zcont:'zwhere',zboth:'zwhere',zus:'zwhere',zisl:'zwhere',zcomb:'zwhere',"),
  ("body[data-s=geo] .top{background:#061a2e}",
   "body[data-s=geo] .top{background:#061a2e}\n"
   "body[data-s=animals]{--bg:#163a24;--panel:#0f2a1a;--acc:#f4a261;--acc2:#e9c46a;--hfont:'Luckiest Guy',Impact,sans-serif;--card:#1c4a2e}\n"
   "body[data-s=animals] main{background:radial-gradient(circle at 15% 20%,rgba(244,162,97,.22),transparent 40%),radial-gradient(circle at 85% 75%,rgba(233,196,106,.18),transparent 45%),repeating-linear-gradient(135deg,#163a24 0 22px,#18402a 22px 44px)}\n"
   "body[data-s=animals] .top{background:#0c2215}\n"
   "body[data-s=animals] .cat{letter-spacing:.02em}"),
  ("@media(min-width:641px){.sports.ptiles{grid-template-columns:repeat(4,minmax(0,1fr))}}", "@media(min-width:641px){.sports.ptiles{grid-template-columns:repeat(5,minmax(0,1fr))}}"),
  ("@media(max-width:640px){.sports.ptiles{grid-template-columns:repeat(2,minmax(0,1fr))}}", "@media(max-width:640px){.sports.ptiles{grid-template-columns:repeat(2,minmax(0,1fr))}.sports.ptiles>a:last-child:nth-child(odd){grid-column:1/-1}}"),
  ("geo:['#08203a','#ffb703',\"'Lilita One'\"]};", "geo:['#08203a','#ffb703',\"'Lilita One'\"],animals:['#0f2a1a','#f4a261',\"'Luckiest Guy'\"]};"),
  ("geo:\"'Lilita One'\"})[k]", "geo:\"'Lilita One'\",animals:\"'Luckiest Guy'\"})[k]"),
  ("  geo:{a:'#061a2e',b:'#0d3359',", "  animals:{a:'#0c2215',b:'#1f5a33',stripe:'rgba(255,255,255,.05)',acc:'#f4a261',acc2:'#e9c46a',ink:'#ffffff',font:'Luckiest Guy'},\n  geo:{a:'#061a2e',b:'#0d3359',"),
  ("      <li>Baseball:", "      <li>Animals: hand-checked list (IUCN Red List status, native ranges, team names and movie characters)</li>\n      <li>Baseball:"),
])
patch('account.js', [
  (".me .sptabs{display:grid;grid-template-columns:repeat(9,minmax(0,1fr));", ".me .sptabs{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));"),
  (".me .sptabs [data-sp=geo]{--tb:#0d3359;--tp:#08203a;--ta:#ffb703;--tf:'Lilita One',Impact,sans-serif}",
   ".me .sptabs [data-sp=geo]{--tb:#0d3359;--tp:#08203a;--ta:#ffb703;--tf:'Lilita One',Impact,sans-serif}\n.me .sptabs [data-sp=animals]{--tb:#1f5a33;--tp:#0f2a1a;--ta:#f4a261;--tf:'Luckiest Guy',Impact,sans-serif;--ts:12px}"),
])
# other names are search-only for animals (lists like "grizzly bear grizzly kodiak bear" crowd the dropdown)
p = os.path.join(R, 'index.html'); s = open(p, encoding='utf-8').read()
A0 = "${D.P[i][5]?` <small>(${esc(D.P[i][5])})</small>`:''}"; assert s.count(A0) == 2
open(p, 'w', encoding='utf-8').write(s.replace(A0, "${D.P[i][5]&&D!==DATA.animals?` <small>(${esc(D.P[i][5])})</small>`:''}"))
for fn in ('subjects.sql', 'supabase.sql'):
    patch(fn, [("'music','geo')", "'music','geo','animals')")])
print('ok animals', size)

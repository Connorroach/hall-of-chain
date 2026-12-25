// Plays every round of every version in a browser and checks the rules.
// From the repo root: NODE_PATH=$(npm root -g) node scripts/seven/test.js [folder for screenshots] [category ...]   (WIDTH=1280 or 390 runs one screen size)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),ROOT=path.join(__dirname,'../..'),[,,out='/tmp',...only]=process.argv;
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json'};
const srv=http.createServer((q,r)=>{let f=ROOT+decodeURIComponent(q.url.split('?')[0]);if(f.endsWith('/'))f+='index.html';if(!path.extname(f))f+='.html';if(!fs.existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',types[path.extname(f)]||'application/octet-stream');r.end(fs.readFileSync(f))}).listen(0,async()=>{
const u='http://localhost:'+srv.address().port,b=await chromium.launch(),bad=[],subs=only.length?only:fs.readdirSync(ROOT+'/data/seven').map(f=>f.slice(0,-5));
const FC={},fonts=p=>p.route(/fonts\.g/,async r=>{const k=r.request().url();try{FC[k]=FC[k]||r.fetch().then(async x=>({status:x.status(),headers:x.headers(),body:await x.body()}));await r.fulfill(await FC[k])}catch(e){await r.abort().catch(()=>{})}}); // each font is downloaded once
const run=async(s,w,h)=>{
  const D=JSON.parse(fs.readFileSync(`${ROOT}/data/seven/${s}.json`)),P=D.players,c=await b.newContext({viewport:{width:w,height:h}}),p=await c.newPage(),B=m=>bad.push(`${s} ${w}: ${m}`);
  p.on('pageerror',e=>B(e.message));p.on('dialog',()=>B('dialog'));await p.route(/supabase|vercel/,r=>r.fulfill({status:404,body:'{}'}));
  await fonts(p);await p.clock.install();await p.goto(`${u}/seven-straight#${s}`);await p.waitForFunction(()=>!document.getElementById('hike').disabled);
  if(w<500)await p.screenshot({path:`${out}/${s}-${w}-start.png`});
  const label=i=>P[i][0]+[P[i][2],P[i][1]].filter(Boolean).join(', ');
  const say=async i=>{await p.$eval('#ans',(e,t)=>{e.value=t;e.dispatchEvent(new Event('input'))},P[i][0]);const n=await p.$$eval('#list li',(l,t)=>l.findIndex(x=>x.textContent===t),label(i));if(n<0)return B('not offered: '+label(i));await p.$eval(`#list li:nth-child(${n+1})`,e=>e.click())};
  const step=()=>p.clock.runFor(1800),go=async k=>{await p.evaluate(k=>{document.querySelectorAll('#chips button')[k].click();document.getElementById('hike').click()},k)};
  for(let k=0;k<D.rounds.length;k++){const d=D.rounds[k],need=d.plays[6].a,used=[],plan=[];for(let i=6;i>=0;i--)plan[i]=d.plays[i].a.find(a=>!plan.includes(a)&&(i===6||!need.includes(a)));await go(k); // plan from the last question back
    for(let i=0;i<7;i++){const x=plan[i];if(x===undefined){B(d.id+' no free answer on '+(i+1));break}used.push(x);if(k===0&&[0,3,6].includes(i)){await p.waitForTimeout(1100);await p.screenshot({path:`${out}/${s}-${w}-${i}.png`})}await say(x);await step()}
    if(!(await p.isVisible('#end'))||!/ of 7/.test(await p.textContent('#es'))===false)B(d.id+' not won: '+await p.textContent('#et'));
    if(k===0){await p.waitForTimeout(300);await p.screenshot({path:`${out}/${s}-${w}-end.png`,fullPage:true})}
    // trap: use up the last question's names on the way, then name one of them
    if(w>500){const u2=[];await go(k);for(let i=0;i<6;i++){const left=need.filter(a=>!u2.includes(a)),q=d.plays[i].a.filter(a=>!u2.includes(a)),x=(i>=6-left.length||left.length>6-i-1)&&q.find(a=>left.includes(a))||q.find(a=>!need.includes(a))||q[0];u2.push(x);await say(x);await step()}
      if(need.every(a=>u2.includes(a))){await say(need[0]);if(!/already used/.test(await p.textContent('#es')))B(d.id+' trap: '+await p.textContent('#et'))}else console.log(s,d.id,'trap leaves one name')}
  }
  // four misses: one wrong name three times and the clock once
  await go(0);const wrong=P.findIndex((x,i)=>!D.rounds[0].plays[0].a.includes(i)&&P.filter(y=>y[0]===x[0]).length===1);await say(wrong);await p.clock.runFor(25500);if(!/clock ran out/.test(await p.textContent('#msg')))B('clock: '+await p.textContent('#msg'));await say(wrong);await say(wrong);if(!await p.isVisible('#end'))B('four misses did not end it');
  if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))B('sideways scroll');await c.close()};
await Promise.all([[1280,800],[390,844]].filter(z=>!process.env.WIDTH||z[0]==process.env.WIDTH).map(async z=>{for(const s of subs)await run(s,...z)}));
for(const [w,h] of [[1280,900],[390,844]]){const p=await b.newPage({viewport:{width:w,height:h}});p.on('pageerror',e=>bad.push('hub '+e.message));await p.route(/supabase|vercel/,r=>r.abort());await fonts(p);await p.goto(u+'/seven-straight');await p.waitForTimeout(500);if(await p.$$eval('.tile',l=>l.length)!==10)bad.push('hub tiles');if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))bad.push('hub sideways scroll');await p.screenshot({path:`${out}/hub-${w}.png`,fullPage:true})}
console.log(bad.length?bad.join('\n'):'All good');await b.close();srv.close();process.exit(bad.length?1:0)});

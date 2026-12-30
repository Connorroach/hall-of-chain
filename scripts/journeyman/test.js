// NODE_PATH=$(npm root -g) node test.js <repo> <screenshot folder>: checks the data, then plays every sport's daily and every ending.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [dir,out]=process.argv.slice(2);let bad=0;const ok=(c,m)=>{console.log(c?'ok  ':'FAIL',m);if(!c)bad++};
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json'};
(async()=>{
const srv=http.createServer((q,r)=>{let f=q.url.split('?')[0];if(f==='/')f='/index.html';if(f==='/journeyman')f+='.html';try{const b=fs.readFileSync(path.join(dir,f));r.setHeader('content-type',types[path.extname(f)]||'application/octet-stream');r.end(b)}catch(e){r.statusCode=404;r.end()}}).listen(0);
const base='http://localhost:'+srv.address().port,K=['football','basketball','baseball','hockey','soccer'],D={};
const js=fs.readFileSync(dir+'/journeyman.js','utf8');
for(const k of K){const d=D[k]=JSON.parse(fs.readFileSync(`${dir}/data/journeyman/${k}.json`)),n={};d.p.forEach(x=>n[x[2]]=(n[x[2]]||0)+1);const A=d.r.flat();
 ok(A.every(([i,h])=>n[d.p[i][2]]===1&&h),`${k}: ${A.length} puzzles, one answer each, all with a hint`);ok(new Set(A.map(x=>x[0])).size===A.length,`${k}: nobody comes up twice`);
 ok(d.p.every(x=>x[2].split(',').every(y=>/^[^|]+\|\d{4}-(\d{4}|now)L?$/.test(y)&&(y.includes('now')||+y.match(/\|\d+-(\d+)/)[1]>=+y.match(/\|(\d+)/)[1]))),`${k}: paths well formed`);
 if(k!=='soccer'){const t=js.slice(js.indexOf(k+':{'));const codes=new Set([...t.slice(0,t.indexOf('}')).matchAll(/([A-Z]{2,3}):\[/g)].map(m=>m[1]));ok(d.p.every(x=>x[2].split(',').every(y=>codes.has(y.split('|')[0]))),`${k}: every team has art`)}}
const b=await chromium.launch(),errs=[];
const open=async(u,o)=>{const c=await b.newContext(o),p=await c.newPage();p.setDefaultTimeout(6000);p.on('pageerror',e=>errs.push(e.message));await p.route(x=>!x.href.startsWith(base)&&!/fonts\.g/.test(x.href),r=>r.abort());
 await p.route('**/journeyman.js',r=>r.fulfill({contentType:'text/javascript',body:js.replace('const DATA={}','const DATA=window.DATA={}').replace('const norm=','const norm=window.norm=')}));await p.clock.setFixedTime(new Date('2026-12-28T12:00:00'));await p.goto(base+u);return p};
const phone={viewport:{width:390,height:844}},p=await open('/journeyman',phone);await p.waitForSelector('.stop');
const ans=(k,r)=>D[k].p[D[k].r[r][1][0]];
const type=async(q,n)=>{await q.fill('#ans',n[0]);await q.waitForSelector('#list li');const i=await q.$$eval('#list li',(e,a)=>e.findIndex(x=>x.firstChild.textContent===a[0]&&(!x.lastChild.textContent||x.lastChild.textContent===`${a[1]}, from ${a[2].match(/\|(\d+)/)[1]}`)),n);if(i<0)throw Error('not in list: '+n[0]);await q.click(`#list li:nth-child(${i+1})`)};
await p.screenshot({path:out+'/football.png'});
const wrong=D.football.p.find(x=>!D.football.r.some(r=>D.football.p[r[1][0]]===x)&&x[0]!==ans('football',0)[0]);
await type(p,wrong);ok((await p.innerText('#log')).includes(wrong[0])&&(await p.innerText('#hints')).includes('Position'),'a miss is logged and shows a hint');
await type(p,wrong);ok(await p.locator('#log li').count()===1,'the same wrong guess is free');
await p.reload();await p.waitForSelector('.stop');ok(await p.locator('#log li').count()===1,'progress survives a reload');
ok(await p.locator('#steps button:disabled').count()===3,'later rounds locked');
await type(p,ans('football',0));ok((await p.innerText('#dw')).includes('2'),'round 1 won on the 2nd guess');await p.click('#next');
for(let i=0;i<4;i++)await p.click('#hint');ok(await p.innerText('#dw')==='It was','round 2 lost after 4');await p.click('#next');
await p.click('#give');await p.click('#next');await type(p,ans('football',3));ok(await p.innerText('#sh')==='2 of 4 today','football ends 2 of 4');await p.screenshot({path:out+'/end.png',fullPage:true});
for(const k of K.slice(1)){await p.click('#other');await p.waitForFunction(k=>location.hash==='#'+k&&document.querySelector('#lv').textContent.toLowerCase().startsWith(k)&&document.querySelector('.stop'),k);await p.screenshot({path:`${out}/${k}.png`});
 for(let r=0;r<4;r++){await type(p,ans(k,r));if(r<3)await p.click('#next')}ok(await p.innerText('#sh')==='4 of 4 today',k+' played to 4 of 4')}
ok(!await p.locator('#other').isVisible(),'nothing left to play today');ok(!/rookie|veteran|all-pro|harde|easy/i.test(await p.innerText('body')),'difficulty is never named');
await p.clock.setFixedTime(new Date('2026-12-29T00:05:00'));await p.reload();await p.waitForSelector('.stop');ok(await p.locator('#play').isVisible()&&(await p.innerText('#lv')).includes('#3'),'a new puzzle at midnight');
// names: the stars people look for and every name in the site's own data come up, and a guess-only player shows shared teams
const WANT={football:['Jerry Rice','Randy Moss','Barry Sanders','Jim Brown','Dan Marino','Joe Namath'],basketball:["Shaquille O'Neal",'Kobe Bryant','Tim Duncan','Magic Johnson','Bill Russell','Wilt Chamberlain','J.R. Smith'],baseball:['Babe Ruth','Rickey Henderson','Willie Mays','Cal Ripken','Ken Griffey'],hockey:['Wayne Gretzky','Mario Lemieux','Bobby Orr','Gordie Howe'],soccer:['Ronaldo','Luis Suárez','Pelé','Diego Maradona','Tobin Heath','Kasey Keller','Nani']};
await Promise.all(K.map(async k=>{const q=await open('/journeyman#'+k,phone);await q.waitForSelector('.stop');await q.waitForFunction(k=>DATA[k]&&DATA[k].more,k);
 const no=[];for(const n of WANT[k]){await q.fill('#ans',n);if(!await q.$$eval('#list li',(e,n)=>e.some(x=>x.firstChild.textContent.replace(/\./g,'').startsWith(n.replace(/\./g,''))),n))no.push(n)}ok(!no.length,`${k}: stars come up when typed ${no}`);
 const site=JSON.parse(fs.readFileSync(`${dir}/data/${k}.json`)).players.filter(x=>!String(x[1]).startsWith('College')&&(k!=='soccer'||x[2])).map(x=>x[0]);
 const miss=await q.evaluate(([k,s])=>{const h=new Set(DATA[k].key.flat());const l=[...h].sort(),low=n=>{let a=0,b=l.length;while(a<b){const m=a+b>>1;l[m]<n?a=m+1:b=m}return l[a]||''};return s.filter(n=>!low(norm(n)).startsWith(norm(n)))},[k,site]);ok(miss.length<=site.length*.002,`${k}: ${site.length-miss.length} of ${site.length} names can be guessed ${miss.slice(0,8)}`);
 const slow=await q.evaluate(()=>{const a=document.getElementById('ans'),t=performance.now();for(const v of['jo','john','johns']){a.value=v;search()}return (performance.now()-t)/3});ok(slow<120,`${k}: ${Math.round(slow)} ms per letter typed`);await q.screenshot({path:`${out}/type-${k}.png`})}));
// longest path in every sport on a small phone, and on a computer in both themes
for(const k of K){const L=D[k].r.map((r,c)=>r.map((x,i)=>[D[k].p[x[0]][2].length,c,i])).flat().sort((a,b)=>b[0]-a[0])[0];
 const q=await open('/journeyman#'+k,{viewport:{width:360,height:740}});const t=new Date(2026,11,27+L[2],12);await q.clock.setFixedTime(t);
 await q.evaluate(([k,c,d])=>localStorage.setItem('jm-daily',JSON.stringify({day:d,s:{[k]:{cur:c,games:[0,1,2,3].map(i=>({g:[],end:i<c?'loss':''}))}}})),[k,L[1],L[2]]);await q.reload();await q.waitForSelector('.stop');
 ok(await q.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),k+' longest path fits a 360px phone');await q.screenshot({path:`${out}/long-${k}.png`})}
const w=await open('/journeyman#baseball',{viewport:{width:1280,height:800}});await w.waitForSelector('.stop');await w.screenshot({path:out+'/wide.png'});
const n=await open('/journeyman#soccer',{viewport:{width:1280,height:800},colorScheme:'dark'});await n.waitForSelector('.stop');await n.screenshot({path:out+'/dark.png'});
const h=await open('/#more',{viewport:{width:1100,height:800}});await h.waitForSelector('.mcard');ok(await h.locator('.mcard[href="/journeyman"]').count()===1,'on the More games page');await h.screenshot({path:out+'/more.png'});
const s=await open('/#hockey',phone);await s.waitForSelector('.slpromo[href="/journeyman#hockey"]');ok(true,'linked from the hockey page');await s.locator('.slpromo[href="/journeyman#hockey"]').scrollIntoViewIfNeeded();await s.screenshot({path:out+'/hockey-page.png'});
ok(!errs.length,'no script errors '+errs);await b.close();srv.close();process.exit(bad?1:0)})().catch(e=>{console.log('FAIL',e.message.slice(0,400));process.exit(1)});

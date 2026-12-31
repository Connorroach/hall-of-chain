// Same Page and Same Athlete: the shared game. Each page defines GAME (what can be said, and how the computer connects two answers)
// and then loads this file. Fairness rule (Connor): the computer's next answer is picked from the last two answers and locked
// before the answer box opens, so GAME.connect() must never be given what the player is about to say.
//
// GAME = {key, name:[first,second], path, launch, open, load(), read(text) -> {w, note} or {bad}, GAME.same(a,b), connect(a,b,used), heat(a,b) -> 0..2,
//         common(a,b) -> html or '', why(a,b,c) -> html or '', suggest(text) -> [{w, sub}] (optional), track, t:{...texts}}
const URL_=location.origin+GAME.path, KEY=GAME.key, OPEN=GAME.open, T=GAME.t;
const $=s=>document.querySelector(s),app=$('#app'),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const store={get(k){try{return JSON.parse(localStorage.getItem(KEY+k)||'null')}catch(e){return null}},set(k,v){try{localStorage.setItem(KEY+k,JSON.stringify(v))}catch(e){}}};
const DAY=(()=>{const d=new Date();return Math.max(1,Math.floor((Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())-GAME.launch)/864e5)+1)})();
const track=(e,f)=>window.bkTrack&&window.bkTrack(e,{game:'same',sport:GAME.track,...f});

const HEAT=[['🧊','Far'],['🌤️','Close'],['🔥','So close']];

/* ---------- the lock ---------- */
const sha=async t=>{const h=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(t));return[...new Uint8Array(h)].map(x=>x.toString(16).padStart(2,'0')).join('')};
const short=h=>h.slice(0,4).toUpperCase()+' '+h.slice(4,8).toUpperCase();
// Seals the computer's answer before the answer box opens. The code on screen is the SHA-256 of "answer:random letters".
async function lock(word){const salt=[...crypto.getRandomValues(new Uint8Array(8))].map(x=>x.toString(16).padStart(2,'0')).join('');const seal=word+':'+salt;return{word,seal,code:await sha(seal)}}

/* ---------- game ---------- */
let G=null; // {daily, rounds:[{you,cpu,heat,seal,code}], next:lock, done:'win'|'stop'|null}
const slot=()=>G.daily?'d'+DAY:'free';
const save=()=>store.set(slot(),G);
async function start(daily){
 const s=store.get(daily?'d'+DAY:'free');
 if(s&&(daily||!s.done))G=s;
 else{G={daily,rounds:[],done:null,next:null};
  const w=daily?OPEN[(DAY-1)%OPEN.length]:OPEN[crypto.getRandomValues(new Uint32Array(1))[0]%OPEN.length];
  G.next=await lock(w);save();track('start',{mode:daily?'daily':'free'})}
 G.done?result():play();
}
const LOCK='<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17 9V7A5 5 0 0 0 7 7v2H5v13h14V9zM9 7a3 3 0 0 1 6 0v2H9z"/></svg>';
const FAIR=`<p>The computer picks using only the last two ${T.many}, before your answer box opens. It never sees yours until both are shown.</p><p>The lock code is a fingerprint of its answer. If the answer changed, the code would no longer fit. When the game ends you can see every answer next to its code.</p>`;
const pair=(r,cls='')=>`<div class="pair ${cls}"><div class="tile you new"><small>You</small><b>${esc(r.you)}</b></div><div class="tile cpu new"><small>Computer</small><b>${esc(r.cpu)}</b></div></div>`;
const hist=rs=>rs.length?`<ul class="hist"><li class="hd"><span></span><span>You</span><span>Computer</span><span></span></li>${rs.map((r,i)=>[r,i]).reverse().map(([r,i])=>`<li><i>${i+1}</i><span>${esc(r.you)}</span><span>${esc(r.cpu)}</span><span class="t">${r.win?(window.bkEmo||(x=>x))('🤝')+' Match':(window.bkEmo||(x=>x))(HEAT[r.heat][0])+' '+HEAT[r.heat][1]}</span></li>`).join('')}</ul>`:'';
const gameLabel=()=>G.daily?`Daily #${DAY}`:'Free play';
function play(note=''){
 const n=G.rounds.length,last=G.rounds[n-1];
 app.innerHTML=`<div class="top"><span>${gameLabel()}</span><span>Round ${n+1}</span></div>${last?pair(last)+common(last):''}
 <h2 class="ask">${last?T.ask:T.first}</h2>
 <div class="lock">${LOCK}<div><b>The computer’s answer is locked in</b><span>Lock code <code>${short(G.next.code)}</code></span></div></div>
 <div class="pick"><form id="f"><input id="in" maxlength="40" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" enterkeyhint="go" aria-gameLabel="${T.label}" placeholder="${last?T.hint:T.hint1}"><button class="btn">Say it</button></form><div class="dd" id="dd" role="listbox" hidden></div></div>
 <p class="msg" id="msg" role="status">${esc(note)}</p>
 ${n>1?hist(G.rounds.slice(0,-1)):''}
 ${n?'<div class="row"><button class="btn ghost" id="stop">Stop here</button></div>':''}
 <details><summary>How do I know it isn’t cheating?</summary>${FAIR}</details>`;
 $('#in').focus({preventScroll:true});
 $('#f').onsubmit=e=>{e.preventDefault();submit($('#dd').hidden?$('#in').value:DD[SEL].w)};
 if(GAME.suggest)picker();
 if(n)$('#stop').onclick=()=>{G.done='stop';save();track('finish',{mode:G.daily?'daily':'free',won:false,moves:G.rounds.length});result()};
}
// name search: tap a name, or use the arrow keys and Enter
let DD=[],SEL=0;
function picker(){
 const box=$('#dd'),inp=$('#in');DD=[];
 const draw=()=>{box.hidden=!DD.length;box.innerHTML=DD.map((o,i)=>`<div role="option" data-i="${i}" class="${i===SEL?'sel':''}"><span>${esc(o.w)}</span><small>${esc(o.sub)}</small></div>`).join('')};
 inp.oninput=()=>{SEL=0;DD=GAME.suggest(inp.value);draw()};
 inp.onkeydown=e=>{const d=e.key==='ArrowDown'?1:e.key==='ArrowUp'?-1:0;if(d&&DD.length){e.preventDefault();SEL=(SEL+d+DD.length)%DD.length;draw();box.children[SEL].scrollIntoView({block:'nearest'})}else if(e.key==='Escape'){DD=[];draw()}};
 box.onmousedown=e=>e.preventDefault();
 box.onclick=e=>{const d=e.target.closest('[data-i]');if(d)submit(DD[+d.dataset.i].w)};
}
let busy=false;
async function submit(text){
 if(busy)return;const bad=t=>{const m=$('#msg');m.textContent=t;m.className='msg bad'};
 const said=GAME.read(text);if(said.bad)return bad(said.bad);
 const w=said.w;
 const used=G.rounds.flatMap(r=>[r.you,r.cpu]);
 if(used.some(u=>GAME.same(u,w)))return bad(`“${w}” has already been said. ${T.fresh}`);
 busy=true;
 try{
  const cpu=G.next,last=G.rounds[G.rounds.length-1],win=GAME.same(cpu.word,w);
  const rounds=[...G.rounds,{you:w,cpu:cpu.word,heat:GAME.heat(w,cpu.word),win,seal:cpu.seal,code:cpu.code,why:last?GAME.why(last.you,last.cpu,cpu.word):''}];
  // lock the next answer now, before the box opens again
  const next=win?null:await lock(GAME.connect(w,cpu.word,rounds.flatMap(r=>[r.you,r.cpu])));
  G.rounds=rounds;G.next=next;
  if(win){G.done='win';const s=store.get('stats')||{n:0,sum:0,best:0};s.n++;s.sum+=rounds.length;s.best=s.best?Math.min(s.best,rounds.length):rounds.length;store.set('stats',s);
   track('finish',{mode:G.daily?'daily':'free',won:true,moves:rounds.length})}
  save();win?result():play(said.note||'');
 }finally{busy=false}
}
// what the two answers share, and how the computer got to its own
const common=r=>{const c=r.win?'':GAME.common(r.you,r.cpu),w=r.why||'';return c||w?`<p class="common">${[c,w].filter(Boolean).join('<br>')}</p>`:''};
const rnd=n=>n+(n===1?' round':' rounds');
function shareText(){const n=G.rounds.length,e=G.rounds.map(r=>r.win?'🤝':HEAT[r.heat][0]);return `HALL OF CHAIN · ${GAME.name.join(' ').toUpperCase()}${G.daily?' #'+DAY:''}\n${(e.length>12?['…',...e.slice(-12)]:e).join('')}\n${G.done==='win'?`${T.share} in ${rnd(n)}`:`No match after ${rnd(n)}`}\n${URL_}`}
async function result(){
 const n=G.rounds.length,last=G.rounds[n-1],win=G.done==='win',s=store.get('stats');
 app.innerHTML=`<div class="top"><span>${gameLabel()}</span><span>${rnd(n)}</span></div>
 <h1>${win?T.won:'Not <span>yet</span>'}</h1><p class="sub">${win?`${T.both} in ${rnd(n)}.`:`You stopped after ${rnd(n)} without a match.`}</p>
 ${pair(last,win?'win':'')}${common(last)}
 <div id="streak"></div>
 <div class="row">${win?'':'<button class="btn" id="on">Keep going</button>'}<button class="btn ${win?'':'ghost'}" id="again">${win?'Play again':'New game'}</button></div>
 ${s?`<div class="stats"><span><b>${s.best}</b>Best</span><span><b>${(s.sum/s.n).toFixed(1)}</b>Average</span><span><b>${s.n}</b>Matches</span></div>`:''}
 <h2 class="ask">Share it</h2>
 <div class="row"><button class="btn ghost" id="shNative">Share</button><button class="btn ghost" id="shCopy">Copy</button><a class="btn ghost" id="shSms">Text it</a><a class="btn ghost" id="shX" target="_blank" rel="noopener">Post on X</a></div><p class="msg" id="msg" role="status"></p>
 <h2 class="ask">Every round</h2>${hist(G.rounds)}
 <details><summary>Check the computer’s locks</summary>${FAIR}<ul class="chk" id="chk"></ul><p>To check one yourself, put the text in quotes into any SHA-256 tool. You will get the same code.</p></details>
 <p class="foot">${G.daily?'A new daily game comes out at midnight. ':''}Score is the number of rounds, so lower is better.</p>`;
 window.bkStreak&&window.bkStreak.show($('#streak'));
 if(!win)$('#on').onclick=()=>{G.done=null;save();play()};
 $('#again').onclick=()=>{store.set('free',null);start(false)};
 const t=shareText(),E=encodeURIComponent(t);$('#shSms').href=`sms:${/iPhone|iPad|Macintosh/.test(navigator.userAgent)?'&':'?'}body=${E}`;$('#shX').href='https://twitter.com/intent/tweet?text='+E;
 if(!navigator.share)$('#shNative').hidden=true;$('#shNative').onclick=()=>navigator.share({text:t}).catch(()=>{});
 $('#shCopy').onclick=async()=>{try{await navigator.clipboard.writeText(t);$('#msg').textContent='Copied. Paste it anywhere.'}catch(e){$('#msg').textContent='Your browser blocked copying here.'}};
 scrollTo(0,0);
 const ok=await Promise.all(G.rounds.map(async r=>await sha(r.seal)===r.code&&r.seal.split(':')[0]===r.cpu));
 const c=$('#chk');if(c)c.innerHTML=G.rounds.map((r,i)=>`<li>Round ${i+1}: <b>${esc(r.cpu)}</b> · code ${short(r.code)} <span class="ok">${ok[i]?(window.bkEmo||(x=>x))('✓')+' Fits':(window.bkEmo||(x=>x))('✗')+' Does not fit'}</span><code>“${esc(r.seal)}”</code><code>${r.code}</code></li>`).join('');
}
function home(ready){
 const d=store.get('d'+DAY),f=store.get('free');
 app.innerHTML=`<h1>${GAME.name[0]} <span>${GAME.name[1]}</span></h1><p class="sub">${T.sub}</p>
 <ul class="rules">${T.rules.map((r,i)=>`<li><span class="num">${i+1}</span><span>${r}</span></li>`).join('')}</ul>
 <div class="lock">${LOCK}<div><b>No cheating</b><span>The computer locks in its answer before you type yours, and you can check every lock at the end.</span></div></div>
 <div class="row"><button class="btn" id="day" ${ready?'':'disabled'}>${!ready?'Loading…':d&&d.done?'See today’s result':d?'Keep playing today’s game':'Play today’s game'}</button><button class="btn ghost" id="free" ${ready?'':'disabled'}>${f&&!f.done?'Continue free play':'Free play'}</button></div>
 <p class="foot">${T.foot}</p>`;
 $('#day').onclick=()=>start(true);$('#free').onclick=()=>start(false);
}
home(false);
GAME.load().then(()=>home(true)).catch(()=>{$('#day').outerHTML='<button class="btn" id="day">Try again</button>';$('#day').onclick=()=>location.reload();$('.foot').textContent='The game didn’t load. Check your connection and try again.'});

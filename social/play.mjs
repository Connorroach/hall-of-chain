// Records gameplay reels from past/practice prompts (never today's daily):
//   kind 'win'  : a run of famous answers (endless mode has no winner; the reel shows a long chain)
//   kind 'loss' : plays a few answers, then misses a medium-hard question (e.g. a mid-size college) and runs out the clock
// Works for the 4 sports (Unlimited games) and State Lines (practice puzzles that are never a daily).
// The site is served from the repo checkout; an engine hook is injected so moves can be planned in-page.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const W = 412, H = 732, DSF = 1080 / 412;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const LG = { football: 'NFL', basketball: 'NBA', baseball: 'MLB', hockey: 'NHL' };
const EM = { football: '🏈', basketball: '🏀', baseball: '⚾', hockey: '🏒', states: '🗺️' };
// question types that make good "you know this one!" misses
const LOSS_TYPES = { football: ['col'], basketball: ['col', 'dteam'], baseball: ['team', 'posteam'], hockey: ['bplace', 'bprov', 'num'] };

export function serve(port = 0) {
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml', '.ico': 'image/x-icon', '.css': 'text/css', '.webmanifest': 'application/json' };
  const srv = http.createServer((req, res) => {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (p === '/') p = '/index.html';
    if (p === '/states') p = '/states.html';
    const f = path.join(ROOT, path.normalize(p));
    if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise(r => srv.listen(port, '127.0.0.1', () => r({ srv, url: `http://127.0.0.1:${srv.address().port}` })));
}

const HOOK = `ensurePar = async g => { if (g.par == null) { g.par = 0; g.parPath = []; } return { n: 0, path: [] }; };\nwindow.H={newGame,startCat,ensurePar,setG,play,fameOf,derive,opts,rich,load,MODES,SP,todayKey,dayNo,get DATA(){return DATA},get G(){return G},get S(){return S}};\nroute();`;

// in-page planner for the sports games (runs inside the browser)
const PLAN = () => {
  window.PLAN = {
    setup(sp, lv, seed) {
      const D = H.DATA[sp], g = H.newGame(sp, 'free', lv);
      const today = H.startCat(D, 0, H.dayNo(), lv);
      g.seed = seed >>> 0; g.start = g.ask = H.startCat(D, g.seed, null, lv);
      for (let k = 1; g.start === today && k < 50; k++) g.start = g.ask = H.startCat(D, g.seed + k, null, lv);
      H.setG(g); return g;
    },
    fame(sp) { const D = H.DATA[sp]; return D._F || (D._F = H.fameOf(D)); },
    famous(sp) { // fame threshold for "everyone knows him"
      const D = H.DATA[sp]; if (D._T) return D._T; const F = this.fame(sp);
      const v = D.P.map((p, i) => p[3] ? F[i] : -1).filter(x => x >= 0).sort((a, b) => b - a);
      return D._T = v[Math.floor(v.length * 0.02)];
    },
    best(sp, g, ask, used) { const D = H.DATA[sp], F = this.fame(sp); let b = null;
      for (const q of D.members[ask]) { if (!D.P[q][3] || used.has(q)) continue; if (b == null || F[q] > F[b]) b = q; } return b; },
    // a well-known answer that leaves Hall of Chain the fewest follow-ups
    closer(sp, st, T) { const D = H.DATA[sp], F = this.fame(sp);
      const c = D.members[st.ask].filter(q => D.P[q][3] && !st.usedP.has(q) && F[q] >= T * 0.6).sort((a, b) => F[b] - F[a]).slice(0, 60);
      let best = null, bv = 1e9;
      for (const q of c) { const rem = Int32Array.from(st.rem); for (const k of D.P[q][4]) rem[k]--;
        const o = H.opts(D, q, st.usedC, rem, true); const v = o.length === 0 ? (H.rich(D, q) ? -1 : 1e8) : o.length;
        if (v < bv) { bv = v; best = q; } }
      return best; },
    // greedy famous chain; returns plan when Hall of Chain runs out within maxMoves
    win(sp, lv, seed, maxMoves) {
      const g = this.setup(sp, lv, seed), D = H.DATA[sp], F = this.fame(sp), T = this.famous(sp), moves = [];
      for (let i = 0; i < maxMoves; i++) {
        const st = H.derive(g); if (st.ask === -1 || st.ask == null) return null;
        const q = this.closer(sp, st, T); if (q == null) return null;
        moves.push({ q, name: D.P[q][0], ask: D.label[st.ask] }); g.chain.push({ p: q, c: st.ask });
        const after = H.derive(g); if (after.ask === -1) return { seed, lv, start: g.start, moves };
      }
      return null;
    },
    // endless mode (2026-12-19): a run of the most famous fitting answers
    run(sp, seed, n) {
      const g = this.setup(sp, 'endless', seed), D = H.DATA[sp], F = this.fame(sp), T = this.famous(sp), moves = [];
      for (let i = 0; i < n; i++) {
        const st = H.derive(g); if (st.ask === -1 || st.ask == null) return null;
        const q = this.best(sp, g, st.ask, st.usedP); if (q == null || F[q] < T * 0.4) return null;
        moves.push({ q, name: D.P[q][0], ask: D.label[st.ask] }); g.chain.push({ p: q, c: st.ask });
      }
      return { seed, lv: 'endless', start: g.start, moves };
    },
    // find a mid-ranked question of a good type with several famous answers, reached after 1-4 famous answers
    loss(sp, lv, seed, types) {
      const g = this.setup(sp, lv, seed), D = H.DATA[sp], F = this.fame(sp), T = this.famous(sp), moves = [];
      const rankOf = c => { if (D._R) return D._R[c]; D._R = new Int32Array(D.C).fill(9999);
        const by = {}; for (let k = 0; k < D.C; k++) (by[D.type[k]] = by[D.type[k]] || []).push(k);
        for (const t in by) by[t].sort((a, b) => D.ncount[b] - D.ncount[a]).forEach((k, r) => D._R[k] = r); return D._R[c]; };
      for (let i = 0; i < 10; i++) {
        const st = H.derive(g); if (st.ask === -1 || st.ask == null) return null; const c = st.ask;
        if ((i >= 1 || sp === 'basketball') && types.includes(D.type[c]) && rankOf(c) >= 5 && rankOf(c) <= 45) {
          const stars = D.members[c].filter(q => D.P[q][3] && !st.usedP.has(q) && F[q] >= T * (sp === 'basketball' ? 0.7 : 1)).sort((a, b) => F[b] - F[a]);
          const lastP = g.chain.length ? g.chain[g.chain.length - 1].p : -1;
          const usedStar = D.members[c].some(q => q !== lastP && st.usedP.has(q) && F[q] >= T);
          if (stars.length >= 2 && !usedStar) {
            // plausible wrong guesses: famous players from a similar-sounding category of the same type, else big stars
            const words = D.label[c].replace(/^\S+ \S+ /, '').split(/\W+/).filter(w => w.length > 3);
            const near = []; for (let k = 0; k < D.C; k++) if (k !== c && D.type[k] === D.type[c] && words.some(w => D.label[k].includes(w))) near.push(k);
            const pool = new Set(); for (const k of near) for (const q of D.members[k]) if (D.P[q][3] && !D.pc[q].has(c) && F[q] >= T) pool.add(q);
            let wrong = [...pool].sort((a, b) => F[b] - F[a]);
            if (wrong.length < 2) wrong = wrong.concat(D.P.map((p, q) => q).filter(q => D.P[q][3] && !D.pc[q].has(c) && !st.usedP.has(q) && D.type[c] && D.P[q][4].some(k => D.type[k] === D.type[c] && rankOf(k) < 5)).sort((a, b) => F[b] - F[a]));
            wrong = [...new Set(wrong)].filter(q => !st.usedP.has(q)).slice(0, 2);
            if (wrong.length === 2) return { seed, lv, start: g.start, moves, miss: { ask: D.label[c], wrong: wrong.map(q => ({ q, name: D.P[q][0] })), stars: stars.slice(0, 4).map(q => D.P[q][0]) } };
          }
        }
        const q = this.best(sp, g, c, st.usedP); if (q == null || F[q] < T * 0.5) return null;
        moves.push({ q, name: D.P[q][0], ask: D.label[c] }); g.chain.push({ p: q, c });
      }
      return null;
    },
  };
};

const CAPCSS = `#capb{position:fixed;left:0;right:0;top:0;z-index:99998;background:#0d120e;border-bottom:3px solid #f2b828;padding:14px 16px 12px;text-align:center;font-family:'Saira Condensed',Impact,sans-serif;color:#fff;min-height:96px;display:flex;flex-direction:column;justify-content:center}
#capb small{display:block;font:800 15px/1.1 Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:#ff7a1a;margin-bottom:5px}
#capb b{display:block;font:800 27px/1.05 'Saira Condensed',Impact,sans-serif}
body{padding-top:96px!important}.top{display:none!important}header{display:none!important}
.tapfx{position:fixed;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid #fff;pointer-events:none;z-index:99999;animation:tapfx .45s ease-out forwards}@keyframes tapfx{from{transform:scale(.4);opacity:1}to{transform:scale(1.4);opacity:0}}`;

async function recorder(browser, base, pagePath, inject) {
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DSF, isMobile: true, hasTouch: true });
  await ctx.addInitScript(css => {
    try { localStorage.setItem('bk5:shared', 'true'); localStorage.setItem('bk5:firstsport', '"football"'); } catch (e) {}
    addEventListener('DOMContentLoaded', () => {
      const st = document.createElement('style'); st.textContent = css; document.head.append(st);
      const b = document.createElement('div'); b.id = 'capb'; b.innerHTML = '<small></small><b></b>'; document.body.append(b);
      window.setCap = (s, t) => { b.querySelector('small').textContent = s || ''; b.querySelector('b').textContent = t || ''; };
      addEventListener('mousedown', e => { const d = document.createElement('div'); d.className = 'tapfx'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.append(d); setTimeout(() => d.remove(), 500); }, true);
    });
  }, CAPCSS);
  await ctx.route('**/*', async route => {
    const u = new URL(route.request().url());
    if (u.origin !== base) { // keep fonts, block analytics/auth/etc.
      return /fonts\.(googleapis|gstatic)\.com/.test(u.host) ? route.continue() : route.abort();
    }
    const file = u.pathname === '/' ? '/index.html' : u.pathname;
    if (inject[file]) { const body = inject[file](fs.readFileSync(path.join(ROOT, file), 'utf8')); return route.fulfill({ status: 200, contentType: 'text/html', body }); }
    return route.continue();
  });
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('  page error:', e.message));
  const cdp = await ctx.newCDPSession(p);
  const frames = [], marks = {}; let rec = false, dir = null;
  cdp.on('Page.screencastFrame', async f => {
    try { await cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }); } catch (e) {}
    if (!rec) return; fs.writeFileSync(`${dir}/${String(frames.length).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); frames.push(f.metadata.timestamp);
  });
  const api = {
    p, sleep,
    async open(hash = '') { await p.goto(base + pagePath + hash); },
    async start(d) { dir = d; fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
      await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 88, maxWidth: 1080, maxHeight: 1920, everyNthFrame: 1 }); rec = true; await sleep(300); },
    async stop() { await sleep(300); rec = false; await cdp.send('Page.stopScreencast'); await sleep(200); await ctx.close(); return { frames, marks }; },
    mark(n) { marks[n] = Date.now() / 1000; },
    cap: (s, t) => p.evaluate(([s, t]) => window.setCap(s, t), [s, t]),
    async tapEl(el) { await el.scrollIntoViewIfNeeded().catch(() => {}); const bb = await el.boundingBox(); await p.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2); await p.mouse.down(); await sleep(60); await p.mouse.up(); },
    async tap(sel) { await api.tapEl(await p.$(sel)); },
    async type(text, speed = 70) { for (const ch of text) { await p.keyboard.type(ch); await sleep(speed * (0.6 + Math.random() * 0.8)); } },
  };
  return api;
}

// frames (+ speed-up ranges between marks) -> CFR mp4 at 1080x1920
function framesToMp4(dir, frames, marks, fast, out) {
  const t0 = frames[0], list = [];
  const factor = t => { for (const [a, b, f] of fast) if (marks[a] && marks[b] && t >= marks[a] && t < marks[b]) return f; return 1; };
  frames.forEach((t, i) => { const nx = frames[i + 1] ?? t + 0.6; list.push(`file '${String(i).padStart(5, '0')}.jpg'\nduration ${Math.max(0.001, (nx - t) / factor(t)).toFixed(4)}`); });
  list.push(`file '${String(frames.length - 1).padStart(5, '0')}.jpg'`);
  fs.writeFileSync(path.join(dir, 'list.txt'), list.join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', path.join(dir, 'list.txt'),
    '-vf', 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x0d120e,setsar=1,fps=30,format=yuv420p',
    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-an', out]);
  return (frames[frames.length - 1] - t0);
}

// ---------- sports ----------
async function sportReel(browser, base, kind, sp, seedBase, dir) {
  const a = await recorder(browser, base, '/index.html', { '/index.html': h => h.replace(/\nroute\(\);\s*\n/, '\n' + HOOK + '\n') });
  await a.p.addInitScript(PLAN);
  await a.open('#' + sp);
  await a.p.waitForSelector('#go', { timeout: 90000 });
  // plan a game
  const plan = await a.p.evaluate(async ([kind, sp, seedBase, types]) => {
    for (let k = 0; k < 400; k++) {
      const seed = (seedBase + k * 7919) >>> 0;
      const r = kind === 'win' ? PLAN.run(sp, seed, 10) : PLAN.loss(sp, 'endless', seed, types);
      if (r) return r;
    }
    return null;
  }, [kind, sp, seedBase, LOSS_TYPES[sp]]);
  if (!plan) throw new Error(`no ${kind} plan for ${sp}`);
  console.log(`  ${sp} ${kind}: ${plan.lv} seed ${plan.seed}, ${plan.moves.map(m => m.name).join(' → ')}${plan.miss ? ` | miss: ${plan.miss.ask} (stars: ${plan.miss.stars.join(', ')}; wrong: ${plan.miss.wrong.map(w => w.name).join(', ')})` : ''}`);
  // set up the planned game and record it
  await a.p.evaluate(async ([sp, lv, seed]) => { const g = PLAN.setup(sp, lv, seed); await H.ensurePar(g); H.setG(g); H.play(); }, [sp, plan.lv, plan.seed]);
  await a.p.waitForFunction(() => document.querySelector('#q'), null, { timeout: 30000 });
  await a.cap(`${LG[sp]} · Hall of Chain`, 'How far can we get?');
  await a.start(dir); a.mark('open'); await sleep(1800);
  const answer = async (q, name, o = {}) => {
    await a.p.evaluate(() => document.querySelector('#q')?.focus()); await a.type(o.typed || name, o.speed || 60); await sleep(o.pause || 400);
    const btn = await a.p.$(`#sug button[data-i="${q}"]`);
    if (!btn) { console.log('  no suggestion for', name, (await a.p.evaluate(() => document.querySelector('#main')?.innerText.slice(0, 300)))); await a.p.fill('#q', ''); return false; }
    await a.tapEl(btn); await sleep(100); return true;
  };
  for (let i = 0; i < plan.moves.length; i++) {
    const m = plan.moves[i];
    if (i === 1) await a.cap(`${LG[sp]} · Hall of Chain`, 'Every answer makes it harder');
    const fast = kind === 'win' && i >= 2 && i < plan.moves.length - 1;
    if (!(await answer(m.q, m.name, { speed: fast ? 35 : 60, pause: fast ? 220 : 400 }))) throw new Error('answer failed');
    await sleep(fast ? 700 : 1400);
  }
  let caption;
  if (kind === 'win') {
    await a.cap(`${plan.moves.length} in a row`, 'And it only gets harder…');
    a.mark('win'); await sleep(3200); await a.p.mouse.wheel(0, 450); await sleep(2200);
    caption = `${EM[sp]} ${LG[sp]}: ${plan.moves.length} in a row, and every question gets harder.\n\n${plan.moves.map(m => m.name).join(' → ')}\n\nHow far can you go? Free daily puzzles at hallofchaingame.com (link in bio).`;
  } else {
    const ms = plan.miss;
    await a.cap('Uh oh…', 'Name a player who ' + ms.ask); a.mark('miss'); await sleep(2200);
    for (const w of ms.wrong) { await answer(w.q, w.name, { speed: 80, pause: 500 }); await sleep(1700); }
    await a.cap('Name a player who ' + ms.ask, 'Come on… you know this one 😩'); await a.p.evaluate(() => document.querySelector('#q')?.focus());
    await a.type(ms.wrong[0].name.slice(0, 2), 150); await sleep(900); await a.p.keyboard.press('Backspace'); await a.p.keyboard.press('Backspace');
    a.mark('stall');
    await a.p.waitForFunction(() => !document.querySelector('#q'), null, { timeout: 30000 }).catch(() => {});
    a.mark('timeout'); await a.cap(`Time’s up. Chain over at ${plan.moves.length}.`, 'Who would YOU have said? 👇'); await sleep(3400);
    caption = `${EM[sp]} Name a player who ${ms.ask}.\n\nWe blanked and the chain ended 😩 Who would you have said? Drop it below 👇\n\nFree daily puzzles at hallofchaingame.com (link in bio).`;
  }
  const { frames, marks } = await a.stop();
  return { frames, marks, caption, fast: [['stall', 'timeout', 3]], meta: plan };
}

// ---------- State Lines ----------
async function statesReel(browser, base, kind, n, dir) {
  // n <= 0: practice puzzles that are never a daily
  const a = await recorder(browser, base, '/states.html', { '/states.html': h => h
    .replace('window.SL_ACCESS = async () => {', 'window.SL_ACCESS = async () => ({ok:true}); window.SL_X = async () => {')
    .replace('const N=today(),', `const N=${n},`).replace(/Daily #\$\{N\}/g, 'Practice')
    .replace('function home(){', 'window.SLH={get P(){return P},get G(){return G},get TYPES(){return TYPES},get S(){return S}};\nfunction home(){') });
  await a.open();
  await a.p.waitForSelector('#go', { timeout: 60000 });
  await a.p.waitForFunction(() => window.SLH, null, { timeout: 20000 });
  const plan = await a.p.evaluate(() => { const { P, G, TYPES } = SLH; return P.map(q => ({ s: q.s, t: q.t, lv: q.lv, p: TYPES[q.t].p, ans: G.q[q.t][q.s].map(x => x[0]),
    others: Object.entries(G.q[q.t]).filter(([s]) => s !== q.s).map(([, v]) => v[0][0]) })); });
  const lossAt = kind === 'loss' ? Math.max(3, plan.findIndex((q, i) => i >= 3 && q.lv >= 5 && q.ans.length >= 3)) : -1;
  console.log(`  states ${kind}: practice ${n}${kind === 'loss' ? `, miss on #${lossAt + 1}: ${plan[lossAt].p} (${plan[lossAt].s})` : ''}`);
  await a.cap('State Lines', kind === 'win' ? 'Can we go 10 for 10?' : 'How far can we get?');
  await a.start(dir); a.mark('open'); await sleep(1500);
  await a.tap('#go'); await sleep(400);
  const pick = async (full, o = {}) => {
    const typed = full.length > 7 ? full.slice(0, Math.min(full.length, 6)) : full;
    await a.p.click('#in').catch(() => {}); await a.type(typed, o.speed || 75); await sleep(o.pause || 450);
    for (const e of await a.p.$$('#dd [data-i]')) if ((await e.textContent()) === full) { await a.tapEl(e); return; }
    console.log('  no dropdown match for', full, '|', (await a.p.evaluate(() => document.body.innerText.slice(0, 200))).replace(/\n/g, ' / '));
    if (await a.p.$('#in')) { await a.p.fill('#in', full); await a.p.keyboard.press('Enter'); }
  };
  const last = kind === 'win' ? plan.length : lossAt + 1;
  let caption;
  for (let i = 0; i < last; i++) {
    const q = plan[i]; await sleep(900);
    if (kind === 'win' && i === 2) await a.cap('State Lines', 'Difficulty climbs every state');
    if (i === lossAt) {
      await a.cap(`Difficulty ${q.lv}/10`, q.p); a.mark('miss'); await sleep(1500);
      const wrong = [...new Set(q.others.filter(x => !q.ans.includes(x)))].slice(0, 3);
      for (const w of wrong) { await pick(w, { speed: 90, pause: 550 }); await sleep(1500); }
      await a.cap(`It was ${q.s}…`, 'Who would YOU have said? 👇'); await sleep(3600);
      caption = `🗺️ ${q.p}… and the state was ${q.s}.\n\nWe whiffed all 3 guesses 😩 What would you have said? 👇\n\nState Lines: 10 states a day for members at hallofchaingame.com/states (link in bio).`;
      break;
    }
    await pick(q.ans[0], i >= 3 && kind === 'win' ? { speed: 45, pause: 250 } : {});
    await sleep(kind === 'win' && i >= 3 && i < 9 ? 900 : 1600);
    await a.tap('#nx').catch(() => {});
  }
  if (kind === 'win') {
    await sleep(800); await a.cap('10 for 10', 'Every state, first try'); a.mark('win'); await sleep(2600); await a.p.mouse.wheel(0, 400); await sleep(2000);
    caption = `🗺️ State Lines: 10 states, 10 for 10.\n\nOne state lights up, you name a team, school or player that fits. Could you do it?\n\nMembers play daily at hallofchaingame.com/states (link in bio).`;
  }
  const { frames, marks } = await a.stop();
  return { frames, marks, caption, fast: [], meta: { n, kind } };
}

// main entry: records the clip, then appends the end card clip and returns {file, cover, caption}
export async function gameReel(browser, base, { kind, game, seed, out, endClip }) {
  const dir = out + '.frames';
  const r = game === 'states' ? await statesReel(browser, base, kind, seed, dir) : await sportReel(browser, base, kind, game, seed, dir);
  const raw = out.replace(/\.mp4$/, '.raw.mp4');
  framesToMp4(dir, r.frames, r.marks, r.fast, raw);
  fs.rmSync(dir, { recursive: true, force: true });
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', raw, '-i', endClip, '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100',
    '-filter_complex', '[0:v]setsar=1[a0];[1:v]setsar=1[a1];[a0][a1]concat=n=2:v=1:a=0,fps=30,format=yuv420p[v]', '-map', '[v]', '-map', '2:a', '-shortest',
    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out]);
  fs.rmSync(raw, { force: true });
  return { file: out, caption: r.caption, meta: r.meta };
}

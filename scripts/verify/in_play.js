// Runs the real game (index.html) for a given date and lists every category the daily puzzles can ask:
// each subject x difficulty opener, the computer's next question after the 40 best-known opener answers,
// and the fastest winning route (par). Usage: node in_play.js <repo dir> <YYYY-MM-DD> <out.json>
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [ROOT, DATE, OUT] = process.argv.slice(2);
const TYPES = {'.html':'text/html','.js':'text/javascript','.json':'application/json','.css':'text/css'};
const srv = http.createServer((q, r) => {
  const f = path.join(path.resolve(ROOT), decodeURIComponent(q.url.split('?')[0]).replace(/^\/$/, '/index.html'));
  if (!f.startsWith(path.resolve(ROOT)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, {'content-type': TYPES[path.extname(f)] || 'application/octet-stream'});
  if (f.endsWith('index.html')) {  // the game script is one block; expose what this checker calls
    const s = fs.readFileSync(f, 'utf8').replace(/(\nconst DATA = \{\};)/, '$1 window.__H = {SP, DATA, load, setG, dayNo, todayKey, endlessPick};');
    return r.end(s);
  }
  fs.createReadStream(f).pipe(r);
}).listen(0, async () => {
  const port = srv.address().port, b = await chromium.launch();
  const ctx = await b.newContext({ timezoneId: 'America/New_York' });
  await ctx.route('**/*', rt => rt.request().url().startsWith(`http://127.0.0.1:${port}/`) ? rt.continue() : rt.abort());
  const pg = await ctx.newPage();
  await pg.clock.setFixedTime(new Date(DATE + 'T12:00:00-05:00'));
  pg.on('pageerror', e => console.error('pageerror', e.message)); pg.on('console', m => { if (m.type()==='error') console.error('console', m.text()); });
  await pg.goto(`http://127.0.0.1:${port}/index.html`, { waitUntil: 'domcontentloaded' });
  await pg.waitForFunction(() => window.__H && typeof newGame === 'function', null, { polling: 500 });
  const res = await pg.evaluate(async (LEVELS) => {
    const {SP, load, setG, dayNo, todayKey, endlessPick} = window.__H; const out = { day: dayNo(), key: todayKey(), subjects: {} };
    for (const sp of Object.keys(SP)) {
      const D = await load(sp); const F = fameOf(D); const sub = out.subjects[sp] = {};
      { // the daily players see (one mode, questions ramp up): opener, the next question after the 40 best-known answers,
        // and 12 sample chains of 30 answers where the player always names the best-known player that fits
        const g = newGame(sp, 'daily', 'endless'); setG(g);
        const top = D.members[g.start].filter(q => D.P[q][3]).sort((a,b) => F[b]-F[a]).slice(0, 40);
        const next = [], chains = [];
        for (const q of top) {
          const rem = Int32Array.from(D.ncount); for (const c of D.P[q][4]) rem[c]--;
          const e = endlessPick(D, q, new Set([g.start]), rem, 1, g.seed + 1); next.push([D.P[q][0], e ? D.label[e.c] : null]);
        }
        for (const q0 of top.slice(0, 12)) {
          const usedC = new Set([g.start]), usedP = new Set(), rem = Int32Array.from(D.ncount), ch = []; let q = q0, ask = g.start;
          for (let i = 0; i < 30 && q != null; i++) {
            usedP.add(q); if (D.P[q][3]) for (const c of D.P[q][4]) rem[c]--;
            ch.push([D.label[ask], D.P[q][0]]);
            const e = endlessPick(D, q, usedC, rem, i+1, g.seed + i*7919 + 1); if (!e) break; ask = e.c; usedC.add(ask);
            q = D.members[ask].filter(x => !usedP.has(x)).sort((a,b) => F[b]-F[a])[0];
          }
          chains.push(ch);
        }
        // two-fact questions are made in the browser, so list which two data facts each one is
        const facts = {}; for (const l of new Set([...next.map(x=>x[1]), ...chains.flat().map(x=>x[0])])){ const c = D.label.indexOf(l), d = D.duo && D.duo.get(c); if (d) facts[l] = d.map(x=>D.label[x]); }
        sub.daily = { facts, opener: D.label[g.start], openerType: D.type[g.start], answers: D.ncount[g.start], par: -1, parPath: [], next, chains };
      }
      for (const lv of (LEVELS ? ['rookie','veteran','allpro','hof'] : [])) {  // old difficulty levels: LEVELS=1
        const g = newGame(sp, 'daily', lv); setG(g);
        const r = await ensurePar(g); setG(g);
        const top = D.members[g.start].filter(q => D.P[q][3]).sort((a,b) => F[b]-F[a]).slice(0, 40);
        const next = [];
        for (const q of top) {
          const rem = Int32Array.from(D.ncount); for (const c of D.P[q][4]) rem[c]--;
          const used = new Set([g.start]); const o = opts(D, q, used, rem, true, 0);
          const ask = o.length ? computerPick(D, o, g.seed + 1, rem, 0) : null;
          next.push([D.P[q][0], ask == null ? null : D.label[ask]]);
        }
        sub[lv] = { opener: D.label[g.start], openerType: D.type[g.start], answers: D.ncount[g.start], par: r.n,
          parPath: (r.path||[]).map(([c, q]) => [D.label[c], D.P[q][0]]), next };
      }
    }
    return out;
  }, !!process.env.LEVELS);
  fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
  await b.close(); srv.close();
});

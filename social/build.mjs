// Builds today's spoiler-free social cards and reels for all 5 Hall of Chain dailies.
// Reads each sport's public intro page on the live site (daily number, opener,
// fastest win), renders 1080x1350 JPEG cards and 14s 1080x1920 reels (reel.mjs), and writes social/out/posts.json.
// Usage: node social/build.mjs   (env: SITE, TZ_NAME, OUT, REELS=0 to skip videos)
import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';
import { makeReel, makeEndCard } from './reel.mjs';
import { serve, gameReel } from './play.mjs';
const HERE = path.dirname(new URL(import.meta.url).pathname);
const REELS = process.env.REELS !== '0';
const PLAYS = REELS && process.env.PLAYS !== '0'; // full-game + loss gameplay reels

const SITE = (process.env.SITE || 'https://www.hallofchaingame.com').replace(/\/$/, '');
const TZ = process.env.TZ_NAME || 'America/New_York';
const OUT = process.env.OUT || path.join(path.dirname(new URL(import.meta.url).pathname), 'out');
fs.mkdirSync(OUT, { recursive: true });

const SPORTS = {
  football:   { lg: 'NFL', name: 'Football',   em: '🏈', bg: '#1b5e2e', panel: '#0d2414', acc: '#ff6a13', acc2: '#ffd23f', ink: '#f3f6f2', font: "'Saira Condensed'", tags: '#NFL #NFLTrivia #FootballTrivia', chips: ['Same college', 'Wore #12', 'Pro Bowler', 'Played QB'] , tagline: 'Think you can stump it?' },
  basketball: { lg: 'NBA', name: 'Basketball', em: '🏀', bg: '#c98b4f', panel: '#1c130c', acc: '#ff7a1a', acc2: '#ffe08a', ink: '#f3f6f2', font: 'Bungee', h1: 76, tags: '#NBA #NBATrivia #BasketballTrivia', chips: ['Same college', 'All-Star', 'Wore #23', 'Lefty'] , tagline: 'How far can you take it?' },
  baseball:   { lg: 'MLB', name: 'Baseball',   em: '⚾', bg: '#2c7a35', panel: '#0f2a17', acc: '#e2231a', acc2: '#f5f1e6', ink: '#f3f6f2', font: "'Roboto Slab'", tags: '#MLB #MLBTrivia #BaseballTrivia', chips: ['Same team', 'All-Star', 'Bats left', 'Wore #42'] , tagline: 'Think you’d beat the clock?' },
  hockey:     { lg: 'NHL', name: 'Hockey',     em: '🏒', bg: '#e9f3f9', panel: '#ffffff', acc: '#d2232a', acc2: '#1f4e9e', ink: '#0f1f2e', font: "'Barlow Condensed'", tags: '#NHL #NHLTrivia #HockeyTrivia', chips: ['Same team', 'Born in Canada', 'Wore #99', 'Goalie'] , tagline: 'Drop your answer in the comments' },
};
const STATES_LAUNCH = Date.UTC(2026, 11, 17); // State Lines Daily #1 (states.html LAUNCH)

const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

function localDate() {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' })
    .formatToParts(new Date()).map(x => [x.type, x.value]));
  return { y: +p.year, m: +p.month, d: +p.day, key: `${p.year}-${p.month}-${p.day}` };
}

async function readSport(browser, sp) {
  const ctx = await browser.newContext({ timezoneId: TZ, viewport: { width: 412, height: 900 } });
  const page = await ctx.newPage();
  await page.goto(`${SITE}/#${sp}`, { waitUntil: 'domcontentloaded' });
  await page.waitForSelector('.intro h2', { timeout: 90000 });
  const info = await page.evaluate(() => ({
    pill: document.querySelector('.intro .pill')?.textContent || '',
    opener: document.querySelector('.intro h2 em')?.textContent || '',
  }));
  let par = null;
  try {
    await page.waitForFunction(() => !/Working out/.test(document.getElementById('parnote')?.textContent || 'x'), null, { timeout: 30000 });
    const m = /fastest win: (\d+)/i.exec(await page.textContent('#parnote'));
    if (m) par = +m[1];
  } catch (e) { /* optional */ }
  await ctx.close();
  const day = +(/#(\d+)/.exec(info.pill) || [])[1];
  if (!day || !info.opener) throw new Error(`Could not read ${sp} daily: ${JSON.stringify(info)}`);
  const o = info.opener.trim();
  return { day, opener: o, lc: o.charAt(0).toLowerCase() + o.slice(1), par };
}

async function logoSvg(browser) {
  const page = await browser.newPage();
  await page.goto(`${SITE}/`, { waitUntil: 'domcontentloaded' });
  const html = await page.content();
  await page.close();
  const m = /<symbol id="hocmark"[\s\S]*?<\/symbol>/.exec(html);
  if (!m) return '';
  return m[0].replace('<symbol id="hocmark"', '<svg xmlns="http://www.w3.org/2000/svg"').replace(/<\/symbol>$/, '</svg>');
}

const FONTS = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Bebas+Neue&family=Saira+Condensed:wght@700;800&family=Bungee&family=Roboto+Slab:wght@800&family=Barlow+Condensed:wght@700&display=swap" rel="stylesheet">';

function cardHTML({ logo, t, pill, kicker, headline, sub, foot }) {
  return `<!DOCTYPE html><html><head><meta charset="utf-8">${FONTS}<style>
  *{box-sizing:border-box}html,body{margin:0}
  body{width:1080px;height:1350px;background:${t.bg};font-family:Inter,sans-serif;color:${t.ink};display:flex;padding:56px}
  .c{flex:1;background:${t.panel};border-radius:44px;padding:72px 76px;display:flex;flex-direction:column;box-shadow:0 30px 80px rgba(0,0,0,.35);position:relative;overflow:hidden}
  .brand{display:flex;align-items:center;gap:22px;font:400 74px/1 'Bebas Neue',sans-serif;letter-spacing:1px}
  .brand svg{width:96px;height:96px}.brand i{font:800 26px/1 Inter;font-style:normal;background:${t.ink};color:${t.panel};border-radius:999px;padding:8px 14px;margin:0 4px;position:relative;top:-6px}
  .brand .g{background:linear-gradient(135deg,#fff6c2,#f2b705 55%,#a86b00);-webkit-background-clip:text;color:transparent}
  .pill{align-self:flex-start;margin-top:70px;font:800 34px/1 Inter;padding:16px 28px;border-radius:999px;background:${t.acc};color:#fff;letter-spacing:.5px}
  .k{margin-top:64px;font:600 40px/1.2 Inter;opacity:.8}
  h1{margin:18px 0 0;font:800 ${t.h1||104}px/1.06 ${t.font},Impact,sans-serif;color:${t.ink}}
  h1 em{font-style:normal;color:${t.acc}}
  .sub{margin-top:44px;font:600 38px/1.35 Inter;opacity:.85}
  .foot{margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end;font:800 34px/1.25 Inter}
  .foot b{color:${t.acc};font-size:40px;white-space:nowrap}.em{font-size:150px;line-height:1}
  </style></head><body><div class="c">
  <div class="brand">${logo}<span>Hall</span><i>OF</i><span class="g">Chain</span></div>
  <div class="pill">${esc(pill)}</div>
  <div class="k">${esc(kicker)}</div>
  <h1>${headline}</h1>
  <div class="sub">${esc(sub)}</div>
  <div class="foot"><div>${foot}</div><div class="em">${t.em}</div></div>
  </div></body></html>`;
}

const fitClass = s => s.length > 34 ? 'font-size:84px' : s.length > 24 ? 'font-size:94px' : '';

async function render(browser, html, file) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: file, type: 'jpeg', quality: 92 });
  await page.close();
}

const browser = await chromium.launch();
const logo = await logoSvg(browser);
const date = localDate();
const games = [];

for (const [sp, t] of Object.entries(SPORTS)) {
  const g = await readSport(browser, sp);
  const file = path.join(OUT, `${sp}.jpg`);
  const head = `Name a player who <em style="${t.h1 ? '' : fitClass(g.opener)}">${esc(g.opener)}</em>`;
  await render(browser, cardHTML({
    logo, t, pill: `${t.lg} · DAILY #${g.day}`, kicker: 'Today’s Veteran opener',
    headline: head,
    sub: 'Then Hall of Chain picks something about your player and you name someone else who fits. Stump it in as few moves as you can.',
    foot: g.par ? `Veteran fastest win today: <b>${g.par} moves</b><br>hallofchaingame.com` : `Free daily puzzle<br><b>hallofchaingame.com</b>`,
  }), file);
  const line = `${t.em} ${t.lg} Daily #${g.day}, Veteran: name a player who ${g.lc}.`;
  const reel = REELS ? await makeReel(browser, {
    t: { ...t, card: 'rgba(127,127,127,.14)' }, logo, pill: `${t.lg} · DAILY #${g.day}`,
    hook: ['Can you stump', 'Hall of Chain?'], kicker: 'Today’s Veteran opener', headline: head.replace(/ style="[^"]*"/, ''),
    chipsTitle: 'Then Hall of Chain fires back', chips: t.chips,
    stat: g.par ? `Fastest Veteran win today:<br><b>${g.par} moves</b>` : 'Keep the chain alive.<br><b>25 seconds per answer</b>',
    endTop: t.tagline, endSub: `${t.lg} Daily #${g.day} is live · new puzzle daily`, endUrl: 'hallofchaingame.com',
  }, path.join(OUT, `${sp}.mp4`)) : null;
  games.push({ reel, cover: reel && reel.replace(/\.mp4$/, '-cover.jpg'),
    id: sp, file,
    x: `${line}\n\nThen keep the chain going until you stump Hall of Chain.${g.par ? ` Fastest Veteran win today: ${g.par} moves.` : ''} Free to play, link in bio.\n\n${t.tags.split(' ').slice(0, 2).join(' ')} #HallOfChain`,
    line,
    tags: t.tags,
  });
}

{ // State Lines (members only): no question content, just the daily
  const n = Math.floor((Date.UTC(date.y, date.m - 1, date.d) - STATES_LAUNCH) / 864e5) + 1;
  const t = { bg: '#101611', panel: '#151d17', acc: '#ff6a13', acc2: '#ffd23f', ink: '#f3f6f2', font: "'Bebas Neue'", em: '🗺️' };
  const file = path.join(OUT, 'states.jpg');
  await render(browser, cardHTML({
    logo, t, pill: `STATE LINES · DAILY #${n}`, kicker: 'New map game for members',
    headline: 'One state lights up. <em>Name what fits.</em>',
    sub: '10 states, 20 seconds each, 3 guesses. Starts easy, ends at Difficulty 10. Niche answers score more.',
    foot: `Unlocked with Hall of Chain Unlimited<br><b>hallofchaingame.com/states</b>`,
  }), file);
  const line = `🗺️ State Lines Daily #${n}: 10 states, 20 seconds each, Difficulty 1 to 10.`;
  const map = fs.readFileSync(path.join(HERE, '..', 'scripts', 'us_mini.svg'), 'utf8');
  const reel = REELS ? await makeReel(browser, {
    t: { ...t, card: 'rgba(127,127,127,.14)' }, logo, pill: `STATE LINES · DAILY #${n}`,
    hook: ['Know your', 'State Lines?'], kicker: 'One state lights up', headline: 'Name a team, school or player <em>that fits</em>', map,
    chipsTitle: 'Every day', chips: ['10 states', '20 seconds', '3 guesses', 'Difficulty 1 → 10'],
    stat: 'Niche answers <b>score more</b>',
    endTop: 'Think you can go 10 for 10?', endSub: `State Lines Daily #${n} · new states daily · members`, endUrl: 'hallofchaingame.com/states',
  }, path.join(OUT, 'states.mp4')) : null;
  games.push({ reel, cover: reel && reel.replace(/\.mp4$/, '-cover.jpg'),
    id: 'states', file,
    x: `${line}\n\nOne state lights up with a prompt and you name a team, school or player that fits. Niche answers score more. Members only, link in bio.\n\n#SportsTrivia #HallOfChain`,
    line, tags: '#SportsTrivia #MapGame',
  });
}
// Gameplay reels from practice prompts (never today's): a full winning game and a "we blanked" loss for each of the 5 games
const plays = [];
if (PLAYS) {
  const { srv, url } = await serve();
  const dayIdx = Math.floor((Date.UTC(date.y, date.m - 1, date.d) - STATES_LAUNCH) / 864e5);
  const ids = ['football', 'basketball', 'baseball', 'hockey', 'states'];
  for (const kind of ['win', 'loss']) for (const [k, id] of ids.entries()) {
    const t = SPORTS[id] || { lg: 'State Lines', tags: '#SportsTrivia #MapGame' };
    const out = path.join(OUT, `${id}-${kind}.mp4`), cover = out.replace(/\.mp4$/, '-cover.jpg');
    const endSub = id === 'states' ? 'State Lines · new states daily · members' : `${t.lg} · new puzzle daily · free to play`;
    const ec = await makeEndCard(browser, { logo, endTop: kind === 'win' ? (id === 'states' ? 'Think you can go 10 for 10?' : 'Think you can beat it?') : 'Who would you have said?',
      endSub, endUrl: id === 'states' ? 'hallofchaingame.com/states' : 'hallofchaingame.com' }, cover, out.replace(/\.mp4$/, '-end.mp4'));
    const seed = id === 'states' ? -(100 + dayIdx * 2 + (kind === 'loss' ? 1 : 0)) : (((dayIdx + 1) * 1000003 + k * 7777 + (kind === 'loss' ? 99991 : 0)) >>> 0);
    try {
      const r = await gameReel(browser, url, { kind, game: id, seed, out, endClip: ec.clipFile });
      fs.rmSync(ec.clipFile, { force: true });
      plays.push({ id: `${id}-${kind}`, kind, reel: out, cover, file: null, caption: `${r.caption}\n\n${t.tags} #HallOfChain`, line: r.caption.split('\n')[0] });
    } catch (e) { console.log(`  skipped ${id} ${kind}: ${e.message}`); }
  }
  srv.close();
}
await browser.close();

// one post an hour: interleave today's dailies with full games and losses
const order = [];
const byId = Object.fromEntries([...games, ...plays].map(g => [g.id, g]));
const ids = ['football', 'basketball', 'baseball', 'hockey', 'states'];
for (let i = 0; i < 5; i++) for (const [j, kind] of ['daily', 'win', 'loss'].entries()) {
  const id = ids[(i + j * 2) % 5], key = kind === 'daily' ? id : `${id}-${kind}`;
  if (byId[key]) order.push(key);
}
// ~5 a day, each a different game (rotating daily): the morning teaser, then the reels that get people
// commenting (losses: "who would YOU have said?") and one full win.
const day = Math.floor(Date.parse(date.key) / 864e5);
const top5 = ['daily', 'loss', 'win', 'loss', 'loss'].map((kind, k) => {
  const id = ids[(k + day) % 5];
  return kind === 'daily' ? id : `${id}-${kind}`;
}).filter(k => byId[k]);
for (const k of order) if (top5.length < 5 && !top5.includes(k)) top5.push(k);
const out = { date: date.key, tz: TZ, games, plays, order, top5 };
fs.writeFileSync(path.join(OUT, 'posts.json'), JSON.stringify(out, null, 2));
console.log(JSON.stringify({ date: date.key, games: games.map(g => ({ id: g.id, line: g.line })) }, null, 2));

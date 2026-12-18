// Posts today's cards (from build.mjs) through Zernio (zernio.com), one API for X, Instagram and TikTok.
// X: one post per game, spread through the day. Instagram + TikTok: one 5-image carousel.
// Env: ZERNIO_API_KEY (required unless DRY_RUN=1), OUT, X_GAP_HOURS (default 2),
//      PLATFORMS (default "twitter,instagram,tiktok"; only connected accounts are used),
//      SPLIT=1 to also post each game separately on Instagram/TikTok instead of a carousel.
import fs from 'node:fs';
import path from 'node:path';

const API = 'https://zernio.com/api/v1';
const KEY = process.env.ZERNIO_API_KEY;
const DRY = process.env.DRY_RUN === '1' || !KEY;
const OUT = process.env.OUT || path.join(path.dirname(new URL(import.meta.url).pathname), 'out');
const GAP = +(process.env.X_GAP_HOURS || 2);
const WANT = (process.env.PLATFORMS || 'twitter,instagram,tiktok').split(',').map(s => s.trim()).filter(Boolean);
const SPLIT = process.env.SPLIT === '1';
const posts = JSON.parse(fs.readFileSync(path.join(OUT, 'posts.json'), 'utf8'));

async function api(method, p, body) {
  const r = await fetch(API + p, {
    method,
    headers: { Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await r.text();
  let j; try { j = JSON.parse(text); } catch { j = { raw: text }; }
  if (!r.ok && r.status !== 207) throw new Error(`${method} ${p} -> ${r.status}: ${text.slice(0, 500)}`);
  return { status: r.status, body: j };
}

async function accounts() {
  const { body } = await api('GET', '/accounts');
  const list = Array.isArray(body) ? body : body.accounts || body.data || [];
  const by = {};
  for (const a of list) {
    const plat = String(a.platform || '').toLowerCase().replace(/^x$/, 'twitter');
    const id = a._id || a.id || a.accountId;
    if (plat && id && !by[plat] && a.isActive !== false) by[plat] = { id, name: a.username || a.displayName || a.name || '' };
  }
  return by;
}

async function upload(file) {
  const name = path.basename(file);
  const bytes = fs.readFileSync(file);
  const { body } = await api('POST', '/media/presign', { filename: `hoc-${posts.date}-${name}`, contentType: 'image/jpeg', size: bytes.length });
  const put = await fetch(body.uploadUrl, { method: 'PUT', headers: { 'Content-Type': 'image/jpeg' }, body: bytes });
  if (!put.ok) throw new Error(`upload ${name} -> ${put.status}`);
  return body.publicUrl;
}

const tiktokSettings = description => ({
  privacy_level: 'PUBLIC_TO_EVERYONE',
  allow_comment: true,
  media_type: 'photo',
  photo_cover_index: 0,
  description,
  auto_add_music: true,
  content_preview_confirmed: true,
  express_consent_given: true,
});

function plan(acc) {
  const jobs = [];
  const at = h => new Date(Date.now() + h * 3600e3).toISOString();
  if (acc.twitter) posts.games.forEach((g, i) => jobs.push({
    label: `X: ${g.id}`,
    body: {
      content: g.x,
      mediaItems: [{ type: 'image', file: g.file }],
      platforms: [{ platform: 'twitter', accountId: acc.twitter.id }],
      ...(i === 0 ? { publishNow: true } : { scheduledFor: at(i * GAP) }),
    },
  }));
  const vis = ['instagram', 'tiktok'].filter(p => acc[p]);
  const visual = (label, content, files, when) => {
    const body = {
      content,
      mediaItems: files.map(file => ({ type: 'image', file })),
      platforms: vis.map(p => ({ platform: p, accountId: acc[p].id })),
      ...when,
    };
    if (acc.tiktok) {
      body.tiktokSettings = tiktokSettings(content);
      // TikTok uses `content` as a 90-char photo title; the full caption is tiktokSettings.description
      body.platforms.find(p => p.platform === 'tiktok').customContent = content.split('\n')[0].slice(0, 90);
    }
    jobs.push({ label, body });
  };
  if (vis.length) {
    if (SPLIT) posts.games.forEach((g, i) => visual(`${vis.join('+')}: ${g.id}`,
      `${g.line}\n\nPlay free at hallofchaingame.com (link in bio).\n\n${g.tags} #HallOfChain`, [g.file],
      i === 0 ? { publishNow: true } : { scheduledFor: at(i * GAP) }));
    else visual(`${vis.join('+')}: carousel`, posts.carousel, posts.games.map(g => g.file), { publishNow: true });
  }
  return jobs;
}

let acc;
if (DRY) {
  acc = Object.fromEntries(WANT.map(p => [p, { id: `dry-${p}`, name: 'dry run' }]));
  console.log(KEY ? 'DRY_RUN=1: nothing will be posted.' : 'No ZERNIO_API_KEY: dry run, nothing will be posted.');
} else {
  const all = await accounts();
  acc = Object.fromEntries(Object.entries(all).filter(([p]) => WANT.includes(p)));
  console.log('Connected accounts:', Object.entries(acc).map(([p, a]) => `${p} (${a.name})`).join(', ') || 'none');
  const missing = WANT.filter(p => !acc[p]);
  if (missing.length) console.log('Not connected yet, skipping:', missing.join(', '));
}

const jobs = plan(acc);
if (!jobs.length) { console.log('No connected accounts to post to.'); process.exit(0); }

const urls = {};
let failed = 0;
for (const job of jobs) {
  for (const m of job.body.mediaItems) {
    if (!urls[m.file]) urls[m.file] = DRY ? `file://${m.file}` : await upload(m.file);
    m.url = urls[m.file]; delete m.file;
  }
  if (DRY) { console.log(`\n[dry] ${job.label}\n${JSON.stringify(job.body, null, 2)}`); continue; }
  try {
    const { status, body } = await api('POST', '/posts', job.body);
    const res = (body.post && body.post.platforms) || body.platforms || [];
    const bad = res.filter(p => p.status === 'failed');
    console.log(`${job.label}: HTTP ${status} ${(body.post && body.post.status) || ''} ${res.map(p => `${p.platform}=${p.status}${p.platformPostUrl ? ' ' + p.platformPostUrl : ''}${p.errorMessage ? ' (' + p.errorMessage + ')' : ''}`).join(', ')}`);
    if (status === 207 || bad.length) failed++;
  } catch (e) {
    console.log(`${job.label}: FAILED ${e.message}`);
    failed++;
  }
}
if (failed) { console.log(`\n${failed} post(s) failed.`); process.exit(1); }
console.log('\nAll posts sent or scheduled.');

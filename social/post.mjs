// Posts today's cards (from build.mjs) through Zernio (zernio.com), one API for X, Instagram and TikTok.
// One post per game on each network, spread through the day (game i goes out at i*GAP hours):
//   Instagram: the game's reel with a trending Instagram track (account must be connected with Facebook Login)
//   TikTok:    TIKTOK_MODE=video (default) posts the reel (TikTok's API can't add its sounds);
//              draft sends it to the TikTok inbox to add a sound there; photo posts the card with TikTok's auto-added music
//   X:         the game's card (no URL in the text: X charges $0.20 for posts with links)
// Every Instagram reel uses its end card as the cover (instagramThumbnail), so the grid matches.
// Env: ZERNIO_API_KEY (required unless DRY_RUN=1), OUT, GAP_HOURS (default 2),
//      KINDS (default "daily,win,loss"), LIMIT (max posts this run),
//      PLATFORMS (default "twitter,instagram,tiktok"; only connected accounts are used).
import fs from 'node:fs';
import path from 'node:path';

const API = 'https://zernio.com/api/v1';
const KEY = (process.env.ZERNIO_API_KEY || '').trim().replace(/^Bearer\s+/i, '').replace(/^["']|["']$/g, '');
const DRY = process.env.DRY_RUN === '1' || !KEY;
const OUT = process.env.OUT || path.join(path.dirname(new URL(import.meta.url).pathname), 'out');
const GAP = +(process.env.GAP_HOURS || process.env.X_GAP_HOURS || 1);
const TIKTOK_MODE = (process.env.TIKTOK_MODE || 'video').toLowerCase(); // draft | video | photo
const WANT = (process.env.PLATFORMS || 'twitter,instagram,tiktok').split(',').map(s => s.trim()).filter(Boolean);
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
  const type = name.endsWith('.mp4') ? 'video/mp4' : 'image/jpeg';
  const { body } = await api('POST', '/media/presign', { filename: `hoc-${posts.date}-${name}`, contentType: type, size: bytes.length });
  const put = await fetch(body.uploadUrl, { method: 'PUT', headers: { 'Content-Type': type }, body: bytes });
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

// Today's trending Instagram tracks (licensed for third-party apps), a different one per reel.
async function trending(accountId) {
  try {
    const { body } = await api('GET', `/accounts/${accountId}/instagram/audio?audioType=music`);
    const list = (body.audio || []).filter(a => a.audioId && (!a.durationInMs || a.durationInMs >= 14000));
    const day = Math.floor(Date.now() / 864e5);
    return list.map((_, i) => list[(i + day) % list.length]); // rotate so the same song doesn't always lead
  } catch (e) {
    console.log(`Trending audio unavailable (${e.message.slice(0, 200)}). Reels will post with no music.`);
    return [];
  }
}

function startTime() {
  const now = Date.now();
  const m = /^(\d{1,2}):(\d{2})$/.exec(process.env.START_LOCAL || '');
  if (!m) return now;
  const tz = process.env.START_TZ || 'America/Chicago';
  const local = new Date(new Date(now).toLocaleString('en-US', { timeZone: tz })); // wall clock in tz
  const target = new Date(local); target.setHours(+m[1], +m[2], 0, 0);
  const t = now + (target - local);
  if (t > now) console.log(`Holding the first post until ${m[1]}:${m[2]} ${tz} (${new Date(t).toISOString()}).`);
  return Math.max(now, t);
}

function plan(acc, tracks) {
  const jobs = [];
  // START_LOCAL (e.g. 08:00 in START_TZ): never post the first reel before then; later ones follow every GAP hours.
  const base = startTime();
  const at = h => new Date(base + h * 3600e3).toISOString();
  const all = Object.fromEntries([...posts.games, ...(posts.plays || [])].map(g => [g.id, g]));
  const kinds = (process.env.KINDS || 'daily,win,loss').split(',').map(k => k.trim());
  const kindOf = id => /-(win|loss)$/.exec(id)?.[1] || 'daily';
  const pick = process.env.PICK === 'top5' && posts.top5 ? posts.top5 : (posts.order || posts.games.map(g => g.id));
  const list = pick.filter(id => kinds.includes(kindOf(id))).map(id => all[id]).filter(Boolean)
    .slice(0, +(process.env.LIMIT || 99));
  // REQUEUE: rebuild what cancel.mjs (CANCEL=all) deleted, on the same platform at the same time.
  const rq = path.join(OUT, 'cancelled.json');
  if (process.env.REQUEUE === '1' && fs.existsSync(rq)) {
    const capOf = g => g.caption || `${g.line}\n\nThen keep the chain going until you stump Hall of Chain. Free daily puzzles at hallofchaingame.com (link in bio).\n\n${g.tags} #HallOfChain #SportsTrivia`;
    const items = Object.values(all);
    const first = s => String(s).trim().split('\n')[0];
    JSON.parse(fs.readFileSync(rq, 'utf8')).forEach((c, i) => {
      const g = items.find(g => capOf(g).trim() === String(c.content).trim()) || items.find(g => first(capOf(g)) === first(c.content));
      if (!g) { console.log(`Requeue: no rebuilt post matches ${c.platform} ${c.scheduledFor}: ${first(c.content).slice(0, 80)}`); return; }
      const t = Date.parse(c.scheduledFor);
      const when = t > Date.now() + 120e3 ? { scheduledFor: new Date(t).toISOString() } : { publishNow: true };
      const one = { [c.platform]: acc[c.platform] };
      if (one[c.platform]) jobs.push(...build(g, i, when, one));
    });
    return jobs;
  }
  list.forEach((g, i) => {
    const when = i === 0 && base <= Date.now() + 60e3 ? { publishNow: true } : { scheduledFor: at(i * GAP) };
    jobs.push(...build(g, i, when, acc));
  });
  return jobs;

  function build(g, i, when, acc) {
    const jobs = [];
    const caption = g.caption || `${g.line}\n\nThen keep the chain going until you stump Hall of Chain. Free daily puzzles at hallofchaingame.com (link in bio).\n\n${g.tags} #HallOfChain #SportsTrivia`;
    // A one-off with an `image` goes to Instagram and Facebook as a picture post instead of a reel.
    if (g.image) for (const [plat, name] of [['instagram', 'Instagram'], ['facebook', 'Facebook']]) if (acc[plat]) jobs.push({
      label: `${name} picture: ${g.id}`,
      body: {
        content: caption,
        mediaItems: [{ type: 'image', file: g.image }],
        platforms: [{ platform: plat, accountId: acc[plat].id }],
        ...when,
      },
    });
    if (acc.instagram && g.reel && !g.image) {
      const track = tracks[i % Math.max(1, tracks.length)];
      jobs.push({
        label: `Instagram reel: ${g.id}${track ? ` (${track.title || track.audioId}${track.displayArtist ? ' - ' + track.displayArtist : ''})` : ' (no music)'}`,
        cover: g.cover,
        body: {
          content: caption,
          mediaItems: [{ type: 'video', file: g.reel }],
          platforms: [{
            platform: 'instagram', accountId: acc.instagram.id,
            platformSpecificData: { shareToFeed: true,  ...(track ? { audioConfiguration: { audioId: track.audioId, audioVolume: 100, videoVolume: 0 } } : {}) },
          }],
          ...when,
        },
      });
    }
    if (acc.tiktok && TIKTOK_MODE === 'photo' && g.file) jobs.push({
      label: `TikTok photo: ${g.id}`,
      body: {
        content: g.line.slice(0, 90),
        mediaItems: [{ type: 'image', file: g.file }],
        platforms: [{ platform: 'tiktok', accountId: acc.tiktok.id }],
        tiktokSettings: tiktokSettings(caption),
        ...when,
      },
    });
    else if (acc.tiktok && g.reel) jobs.push({
      // TikTok's API can't add TikTok sounds. 'draft' sends the reel to the TikTok inbox so a trending
      // sound can be picked in the app before posting; 'video' posts it straight away (silent).
      label: `TikTok ${TIKTOK_MODE === 'draft' ? 'draft' : 'video'}: ${g.id}`,
      body: {
        content: caption,
        mediaItems: [{ type: 'video', file: g.reel }],
        platforms: [{ platform: 'tiktok', accountId: acc.tiktok.id }],
        tiktokSettings: {
          privacy_level: 'PUBLIC_TO_EVERYONE', allow_comment: true, allow_duet: true, allow_stitch: true,
          content_preview_confirmed: true, express_consent_given: true,
          ...(TIKTOK_MODE === 'draft' ? { draft: true } : {}),
        },
        ...when,
      },
    });
    if (acc.twitter && g.file) jobs.push({
      label: `X: ${g.id}`,
      body: {
        content: g.x,
        mediaItems: [{ type: 'image', file: g.file }],
        platforms: [{ platform: 'twitter', accountId: acc.twitter.id }],
        ...when,
      },
    });
    return jobs;
  }
}

let acc;
if (KEY) { // with a key, always check the setup (read-only), even in a dry run
  const all = await accounts();
  acc = Object.fromEntries(Object.entries(all).filter(([p]) => WANT.includes(p)));
  console.log('Connected accounts:', Object.entries(acc).map(([p, a]) => `${p} (${a.name})`).join(', ') || 'none');
  const missing = WANT.filter(p => !acc[p]);
  if (missing.length) console.log('Not connected yet, skipping:', missing.join(', '));
  if (DRY) console.log('DRY_RUN=1: nothing will be posted.');
} else {
  acc = Object.fromEntries(WANT.map(p => [p, { id: `dry-${p}`, name: 'dry run' }]));
  console.log('No ZERNIO_API_KEY: dry run, nothing will be posted.');
}

const tracks = KEY && acc.instagram ? await trending(acc.instagram.id) : [];
if (tracks.length) console.log('Trending tracks:', tracks.slice(0, 15).map(t => `${t.title} - ${t.displayArtist}`).join(' | '));
const jobs = plan(acc, tracks);
if (!jobs.length) { console.log('No connected accounts to post to.'); process.exit(0); }

const urls = {};
let failed = 0;
for (const job of jobs) {
  if (job.cover) { // custom reel cover = the end card (Instagram can't change it after publishing)
    if (!urls[job.cover]) urls[job.cover] = DRY ? `file://${job.cover}` : await upload(job.cover);
    job.body.platforms[0].platformSpecificData.instagramThumbnail = urls[job.cover];
  }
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

import fs from 'node:fs';
// Deletes still-scheduled TikTok PHOTO posts in Zernio (the old card format), so the reel videos replace them.
// Only touches posts that are status "scheduled", go to TikTok alone, and carry only images.
// CANCEL=all instead deletes every still-scheduled post (to rebuild and requeue them).
// Env: ZERNIO_API_KEY, DRY_RUN=1 lists them without deleting.
const API = 'https://zernio.com/api/v1';
const KEY = (process.env.ZERNIO_API_KEY || '').trim().replace(/^Bearer\s+/i, '').replace(/^["']|["']$/g, '');
const DRY = process.env.DRY_RUN === '1';
const ALL = process.env.CANCEL === 'all';
if (!KEY) { console.log('No ZERNIO_API_KEY.'); process.exit(0); }
const H = { Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' };
const seen = new Map();
for (let page = 1; page <= 10; page++) {
  const r = await fetch(`${API}/posts?status=scheduled&limit=100&page=${page}`, { headers: H });
  const t = await r.text();
  if (!r.ok) { console.log(`GET /posts -> ${r.status}: ${t.slice(0, 300)}`); process.exit(1); }
  const j = JSON.parse(t);
  const list = Array.isArray(j) ? j : j.posts || j.data || [];
  if (page === 1) console.log(`Scheduled posts found: ${list.length}${list[0] ? ` (keys: ${Object.keys(list[0]).join(',')})` : ''}`);
  let fresh = 0;
  for (const p of list) { const id = p._id || p.id; if (id && !seen.has(id)) { seen.set(id, p); fresh++; } }
  if (!fresh || list.length < 100) break;
}
let n = 0;
const gone = [];
for (const [id, p] of seen) {
  const plats = (p.platforms || []).map(x => String(x.platform || x).toLowerCase());
  const media = p.mediaItems || [];
  const photo = media.length && media.every(m => m.type === 'image') || p.tiktokSettings?.media_type === 'photo';
  const ok = p.status === 'scheduled' && (ALL || (plats.length === 1 && plats[0] === 'tiktok' && photo));
  if (!ok) continue;
  n++;
  if (DRY) { console.log(`[dry] would delete ${plats.join('+')} post ${id} at ${p.scheduledFor}: ${String(p.content || '').slice(0, 60).replace(/\n/g, ' ')}`); continue; }
  const r = await fetch(`${API}/posts/${id}`, { method: 'DELETE', headers: H });
  console.log(`Deleted ${plats.join('+')} post ${id} (${p.scheduledFor}): HTTP ${r.status}`);
  if (r.ok) gone.push({ platform: plats[0], scheduledFor: p.scheduledFor, content: p.content || '' });
}
if (ALL && !DRY && process.env.OUT) fs.writeFileSync(`${process.env.OUT}/cancelled.json`, JSON.stringify(gone, null, 1));
console.log(`${n} scheduled post(s) ${DRY ? 'matched' : 'removed'}.`);

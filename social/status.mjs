// Prints recent posts as Zernio reports them (per-platform status, URL, TikTok privacy), to check what went public.
const KEY = (process.env.ZERNIO_API_KEY || '').trim().replace(/^Bearer\s+/i, '').replace(/^["']|["']$/g, '');
const H = { Authorization: `Bearer ${KEY}` };
for (const status of ['published', 'failed', 'scheduled']) {
  const r = await fetch(`https://zernio.com/api/v1/posts?status=${status}&limit=30`, { headers: H });
  const j = await r.json().catch(() => ({}));
  const list = Array.isArray(j) ? j : j.posts || j.data || [];
  console.log(`\n== ${status}: ${list.length} (HTTP ${r.status})`);
  for (const p of list) for (const x of p.platforms || []) console.log([
    p.scheduledFor || p.publishedAt || p.createdAt, x.platform, x.status, x.platformPostUrl || '',
    x.platform === 'tiktok' ? `privacy=${p.tiktokSettings?.privacy_level || x.platformSpecificData?.privacy_level || '?'}` : '',
    x.errorMessage || '', String(p.content || '').split('\n')[0].slice(0, 50),
  ].join(' | '));
}
const acc = await (await fetch('https://zernio.com/api/v1/accounts', { headers: H })).json();
for (const a of (Array.isArray(acc) ? acc : acc.accounts || [])) if (/tiktok/i.test(a.platform)) {
  const { _id, platform, username, isActive, metadata, settings } = a;
  console.log('\nTikTok account:', JSON.stringify({ _id, platform, username, isActive, metadata, settings }).slice(0, 1500));
}

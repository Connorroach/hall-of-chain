// Play counts for Hall of Chain and State Lines: logs each game started and finished, signed in or not.
// Sends only an anonymous random id kept in this browser (no account, email or name), plus sport, difficulty and score.
// When a player signs in, account.js links that id to their account (player_links) so world rankings count them once.
// Rows go to Supabase public.plays (insert-only; see plays.sql). Counts: Supabase > Table Editor > daily_players / daily_games.
(() => {
  const C = window.BK_CONFIG || {};
  if (!(C.supabaseUrl && C.supabaseKey)) { window.bkTrack = () => {}; return; }
  const uid = () => (crypto.randomUUID ? crypto.randomUUID() : 'x' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12));
  let pid = null;
  try { pid = localStorage.getItem('hoc-pid'); if (!pid) { pid = uid(); localStorage.setItem('hoc-pid', pid); } } catch (e) { pid = pid || uid(); }
  window.bkPid = pid; // also tags feedback reports, so replies find their way back to this browser
  const day = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
  const clip = (v, n) => v == null ? null : String(v).slice(0, n);
  const num = v => Number.isFinite(+v) && v !== null && v !== '' ? Math.max(0, Math.min(1e7, Math.round(+v))) : null;
  // everyone's finished daily results for a sport + difficulty today (needs rankings.sql): [{won, points}, ...] or null
  window.bkDay = async (sport, level, d) => {
    try {
      const r = await fetch(C.supabaseUrl + '/rest/v1/rpc/day_results', { method: 'POST',
        headers: { apikey: C.supabaseKey, 'Content-Type': 'application/json' }, body: JSON.stringify({ d: d || day(), s: sport, l: level }) });
      if (!r.ok) return null; const j = await r.json(); return Array.isArray(j) ? j : null;
    } catch (e) { return null; }
  };
  // tells open results pages and profiles that a daily was just finished, so they reload their stats (bkLive in account.js).
  // The message is empty: the numbers always come from the database, so a made-up message can't change anything.
  const ping = sport => fetch(C.supabaseUrl + '/realtime/v1/api/broadcast', { method: 'POST', keepalive: true,
    headers: { apikey: C.supabaseKey, 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages: [{ topic: 'live-' + sport, event: 'finish', payload: {}, private: false }] }) }).catch(() => {});
  window.bkTrack = (event, f = {}) => {
    try {
      const row = { player: pid, event, day: f.day || day(), game: f.game || 'chain', sport: clip(f.sport, 20), level: clip(f.level, 20),
        mode: clip(f.mode, 10), won: typeof f.won === 'boolean' ? f.won : null, moves: num(f.moves), points: num(f.points) };
      fetch(C.supabaseUrl + '/rest/v1/plays', { method: 'POST', keepalive: true,
        headers: { apikey: C.supabaseKey, 'Content-Type': 'application/json', Prefer: 'return=minimal' }, body: JSON.stringify(row) })
        .then(r => { if (r.ok && event === 'finish' && row.game === 'chain' && row.mode === 'daily' && row.sport) ping(row.sport); }).catch(() => {});
    } catch (e) {}
  };
})();
// Google Analytics 4: off until config.js has a ga4 id. Then it sends page views plus game_start, game_complete
// (with chain_length) and share (with the button used), on top of the play counts above.
(() => {
  const id = (window.BK_CONFIG || {}).ga4;
  if (!/^G-[A-Z0-9]+$/.test(id || '')) return;
  window.dataLayer = window.dataLayer || [];
  const gtag = window.gtag = function () { window.dataLayer.push(arguments); };
  gtag('js', new Date());
  gtag('config', id, { allow_google_signals: false, allow_ad_personalization_signals: false });
  const el = document.createElement('script'); el.async = true; el.src = 'https://www.googletagmanager.com/gtag/js?id=' + id; document.head.appendChild(el);
  const log = window.bkTrack;
  window.bkTrack = (event, f = {}) => {
    log(event, f);
    const g = { game_name: f.game || 'chain', subject: f.sport || 'states', play_mode: f.mode };
    if (event === 'start') gtag('event', 'game_start', g);
    if (event === 'finish') gtag('event', 'game_complete', { ...g, chain_length: f.moves, score: f.points });
  };
  // share buttons on the results screens
  const SHARE = { Native: 'native', Sms: 'text', X: 'x', Wa: 'whatsapp', Fb: 'facebook', Save: 'image', Copy: 'copy' };
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('button[id],a[id]'), m = b && /^sh(Native|Sms|X|Wa|Fb|Save|Copy)$/.exec(b.id);
    if (m) gtag('event', 'share', { method: SHARE[m[1]] });
  }, true);
})();

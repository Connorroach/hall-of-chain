// Player accounts for the Hall of Chain website (Supabase auth + score history).
// Loaded before the game script. Does nothing until config.js has the Supabase URL and publishable key.
(() => {
  const C = window.BK_CONFIG || {};
  const on = !!(C.supabaseUrl && C.supabaseKey && window.supabase && window.supabase.createClient);
  const sb = on ? window.supabase.createClient(C.supabaseUrl, C.supabaseKey) : null;
  const $ = id => document.getElementById(id);
  let A = null, session = null, profile = null, recovering = false;

  const css = document.createElement('style');
  css.textContent = `
#acct{display:flex;align-items:center}
@media(max-width:640px){#acct{margin-left:auto}}
.acct-b{min-height:38px;padding:0 14px;border-radius:999px;border:2px solid var(--acc);background:transparent;color:#fff;font:700 14px/1 Inter,sans-serif;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;max-width:160px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
body[data-s=hockey] .acct-b{color:#fff}
.acct-b:hover{background:var(--acc);color:#111}
.am-bg{position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:50;display:flex;align-items:center;justify-content:center;padding:16px}
.am{background:var(--panel);color:var(--cardink);border-radius:18px;padding:24px;width:100%;max-width:400px;box-shadow:0 30px 60px rgba(0,0,0,.5);position:relative}
.am h2{font:400 28px/1.1 var(--hfont);margin:0 0 6px}
.am p{margin:0 0 12px;color:var(--mute);font-size:14px}
.am label{display:block;font-weight:700;font-size:14px;margin:12px 0 4px}
.am input{width:100%;min-height:48px;padding:10px 14px;border-radius:12px;border:2px solid var(--line);background:rgba(127,127,127,.08);color:var(--cardink);font-size:16px}
.am input:focus{border-color:var(--acc);outline:none}
.am .btn{width:100%;margin-top:18px}
.am .tabs{display:flex;gap:6px;margin-bottom:14px}
.am .tabs button{flex:1;min-height:40px;border-radius:999px;border:2px solid var(--line);background:none;color:var(--cardink);font-weight:700;cursor:pointer}
.am .tabs button.on{background:var(--acc);border-color:var(--acc);color:#111}
.am .x{position:absolute;top:10px;right:12px;background:none;border:0;color:var(--mute);font-size:26px;cursor:pointer;min-width:44px;min-height:44px}
.am .msg{min-height:20px;margin-top:12px;font-size:14px;font-weight:600}
.am .msg.bad{color:var(--bad)}.am .msg.good{color:var(--good)}
.am .link{background:none;border:0;color:var(--acc);font-weight:700;cursor:pointer;padding:10px 0 0;font-size:14px}
.me h2{font:400 34px/1.1 var(--hfont);margin:0}
.me h3{font:400 22px/1.1 var(--hfont);margin:24px 0 8px}
.me .sp{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:12px}
.me .sp > div{border:2px solid var(--line);border-radius:14px;padding:14px}
.me .sp h4{margin:0 0 8px;font-size:17px}
.me table{width:100%;border-collapse:collapse;font-size:14px}
.me td,.me th{padding:6px 4px;text-align:left;border-bottom:1px solid var(--line)}
.me th{color:var(--mute);font-weight:600;font-size:12px}
.me td.n,.me th.n{text-align:right}
.me .w{color:var(--good);font-weight:800}
.me .mhd{display:flex;flex-wrap:wrap;gap:10px;align-items:center;justify-content:space-between}
.me .tot{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;text-align:center;margin-top:16px}
.me .tot b{display:block;font:400 28px/1.1 var(--hfont);color:var(--acc)}
.me .tot span{font-size:12px;color:var(--mute)}
.me .sptabs{display:grid;grid-template-columns:repeat(10,minmax(0,1fr));gap:8px;margin:18px 0 6px}
.me .sptabs button{--tb:#222;--tp:#111;--ta:#ff6a13;--ti:#fff;--tf:Inter,sans-serif;position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;min-height:78px;padding:10px 4px 8px;border-radius:16px;border:2px solid color-mix(in srgb,var(--ta) 45%,transparent);background:linear-gradient(160deg,var(--tb),var(--tp));color:var(--ti);cursor:pointer;opacity:.78;transition:transform .15s,opacity .15s,box-shadow .15s}
.me .sptabs button i{font-style:normal;font-size:26px;line-height:1}
.me .sptabs button span{font:400 var(--ts,14px)/1.05 var(--tf);letter-spacing:.01em;white-space:nowrap;max-width:100%;overflow:hidden;text-overflow:ellipsis}
.me .sptabs button:hover{opacity:1;transform:translateY(-2px)}
.me .sptabs button[aria-selected=true]{opacity:1;border-color:var(--ta);box-shadow:0 0 0 3px color-mix(in srgb,var(--ta) 35%,transparent),0 8px 22px rgba(0,0,0,.35);transform:translateY(-2px)}
.me .sptabs button[aria-selected=true]::after{content:'';position:absolute;left:28%;right:28%;bottom:5px;height:3px;border-radius:3px;background:var(--ta)}
.me .sptabs [data-sp=football]{--tb:#1b5e2e;--tp:#0d2414;--ta:#ff6a13;--tf:'Saira Condensed',Impact,sans-serif}
.me .sptabs [data-sp=basketball]{--tb:#c98b4f;--tp:#5a3a1c;--ta:#ff7a1a;--tf:Bungee,Impact,sans-serif;--ts:11px}
.me .sptabs [data-sp=baseball]{--tb:#2c7a35;--tp:#0f2a17;--ta:#e2231a;--tf:'Roboto Slab',Georgia,serif}
.me .sptabs [data-sp=hockey]{--tb:#ffffff;--tp:#cfe3f0;--ta:#d2232a;--ti:#0f1f2e;--tf:'Barlow Condensed','Arial Narrow',sans-serif}
.me .sptabs [data-sp=soccer]{--tb:#1b2a78;--tp:#0b1030;--ta:#2ff3a0;--tf:Anton,Impact,sans-serif}
.me .sptabs [data-sp=golf]{--tb:#145c3c;--tp:#0a2e21;--ta:#f2c230;--tf:'Playfair Display',Georgia,serif}
.me .sptabs [data-sp=heroes]{--tb:#2a1f7a;--tp:#100c2e;--ta:#ffcc00;--tf:Bangers,Impact,sans-serif}
.me .sptabs [data-sp=movies]{--tb:#5a0b0f;--tp:#140606;--ta:#e50914;--ti:#f5c518;--tf:Limelight,Georgia,serif}
.me .sptabs [data-sp=music]{--tb:#2a1846;--tp:#0b0b1a;--ta:#1ed760;--tf:Righteous,Impact,sans-serif}
.me .sptabs [data-sp=geo]{--tb:#0d3359;--tp:#08203a;--ta:#ffb703;--tf:'Lilita One',Impact,sans-serif}
.me .sptabs [data-sp=animals]{--tb:#1f5a33;--tp:#0f2a1a;--ta:#f4a261;--tf:'Luckiest Guy',Impact,sans-serif;--ts:12px}
.me .tot > div{background:color-mix(in srgb,var(--cardink,#fff) 6%,transparent);border:1px solid var(--line);border-radius:14px;padding:12px 6px}
.me .rank{margin-top:14px;padding:14px 16px;border:2px solid color-mix(in srgb,var(--acc) 55%,transparent);border-radius:16px;display:flex;gap:14px;align-items:center;background:linear-gradient(90deg,color-mix(in srgb,var(--acc) 16%,transparent),transparent)}
.me .rank b{flex:none;font:400 40px/1 var(--hfont);color:var(--acc)}
.me .rank span{font-size:14px;color:var(--mute)}
.me .rank strong{display:block;font:400 20px/1.15 var(--hfont);color:var(--cardink);margin-bottom:4px}
.me .badges{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px}
.me .bdg{border:2px solid var(--line);border-radius:12px;padding:10px;text-align:center}
.me .bdg i{display:block;font-style:normal;font-size:28px;line-height:1.2}
.me .bdg b{display:block;font-size:14px;margin-top:4px}
.me .bdg small{display:block;font-size:12px;color:var(--mute);margin-top:2px}
.me .bdg.off{opacity:.38;filter:grayscale(1)}
.me .fav{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px}
.me .fav > div{border:2px solid var(--line);border-radius:12px;padding:12px 8px;text-align:center}
.me .fav i{display:block;font-style:normal;font:400 26px/1 var(--hfont);color:var(--acc)}
.me .fav b{display:block;font-size:15px;margin-top:6px}
.me .fav small{display:block;font-size:12px;color:var(--mute);margin-top:2px}
.me .fr-add{display:flex;gap:8px;margin-top:8px}
.me .fr-add input{flex:1;min-height:44px;padding:8px 12px;border-radius:12px;border:2px solid var(--line);background:rgba(127,127,127,.08);color:inherit;font-size:16px}
.me .fr-add .btn{min-height:44px}
.me .fr-msg{min-height:18px;font-size:13px;font-weight:600;margin-top:6px}
.me .fr-msg.bad{color:var(--bad)}.me .fr-msg.good{color:var(--good)}
.me .sm{border:2px solid var(--line);background:none;color:inherit;border-radius:999px;padding:4px 10px;font-weight:700;font-size:12px;cursor:pointer;margin-left:4px}
.me .sm.go{background:var(--acc);border-color:var(--acc);color:#111}
.me tr.you td{font-weight:800}
.fbr{border:2px solid var(--line);border-radius:14px;padding:12px 14px;margin-top:10px;text-align:left}
.fbr-q{margin-top:6px;font-style:italic;color:var(--mute);font-size:14px;white-space:pre-wrap}
.fbr-a{margin-top:10px;padding:10px 12px;border-radius:10px;background:rgba(127,127,127,.1);border-left:4px solid var(--acc)}
.fbr-a b{font-size:13px}.fbr-a p{margin:4px 0 0;color:var(--cardink);font-size:15px;white-space:pre-wrap}
@media(max-width:760px){.me .sptabs{grid-template-columns:repeat(5,minmax(0,1fr));gap:6px}.me .sptabs button{min-height:62px;padding:8px 2px 9px;border-radius:13px;gap:3px}.me .sptabs button i{font-size:22px}.me .sptabs button span{font-size:calc(var(--ts,14px) * .78)}.me .sptabs [data-sp=basketball]{--tf:'Barlow Condensed','Arial Narrow',sans-serif;--ts:15px}.me .sptabs [data-sp=basketball] span{text-transform:uppercase;font-weight:700}}
@media(max-width:560px){.me .tot{grid-template-columns:repeat(2,minmax(0,1fr))}}
`;
  document.head.appendChild(css);

  const esc = s => A ? A.esc(s) : String(s);
  const SPORTS = ['football', 'basketball', 'baseball', 'hockey'];

  function header() {
    const el = $('acct'); if (!el) return;
    if (!on) { el.innerHTML = ''; return; }
    if (session) el.innerHTML = `<a class="acct-b" href="#me" title="Profile">${esc(profile && profile.username || 'Profile')}</a>`;
    else { el.innerHTML = `<button class="acct-b" id="acctin">Sign in</button>`; $('acctin').onclick = () => modal('up'); }
  }

  // ---------- sign in / sign up dialog ----------
  function close() { const m = $('am'); if (m) m.remove(); }
  function modal(tab) {
    close();
    const wrap = document.createElement('div');
    wrap.className = 'am-bg'; wrap.id = 'am';
    const up = tab === 'up', reset = tab === 'reset', newpw = tab === 'newpw';
    wrap.innerHTML = `<form class="am" novalidate>
      <button type="button" class="x" aria-label="Close">×</button>
      ${reset || newpw ? '' : `<div class="tabs"><button type="button" data-t="up" class="${up ? 'on' : ''}">Create account</button><button type="button" data-t="in" class="${up ? '' : 'on'}">Sign in</button></div>`}
      <h2>${up ? 'Save your scores' : reset ? 'Reset password' : newpw ? 'Choose a new password' : 'Welcome back'}</h2>
      <p>${up ? 'Keep every daily result, your streaks and your best scores on any device, and see how you rank.' : reset ? 'We’ll email you a link to set a new password.' : newpw ? 'Enter a new password for your account.' : 'Sign in to see your scores.'}</p>
      ${up ? `<label for="am-u">Username</label><input id="am-u" autocomplete="username" maxlength="20" placeholder="Shown on rankings">` : ''}
      ${newpw ? '' : `<label for="am-e">Email</label><input id="am-e" type="email" autocomplete="email">`}
      ${reset ? '' : `<label for="am-p">Password</label><input id="am-p" type="password" autocomplete="${up || newpw ? 'new-password' : 'current-password'}" placeholder="${up || newpw ? 'At least 8 characters' : ''}">`}
      <button class="btn" type="submit">${up ? 'Create account' : reset ? 'Send reset link' : newpw ? 'Save password' : 'Sign in'}</button>
      ${!up && !reset && !newpw ? '<button type="button" class="link" id="am-f">Forgot your password?</button>' : ''}
      <div class="msg" id="am-m" role="status"></div></form>`;
    document.body.appendChild(wrap);
    const f = wrap.querySelector('form'), msg = (t, ok) => { const m = $('am-m'); m.textContent = t; m.className = 'msg ' + (ok ? 'good' : 'bad'); };
    wrap.querySelector('.x').onclick = close;
    wrap.addEventListener('mousedown', e => { if (e.target === wrap) close(); });
    wrap.querySelectorAll('.tabs button').forEach(b => b.onclick = () => modal(b.dataset.t));
    if ($('am-f')) $('am-f').onclick = () => modal('reset');
    (wrap.querySelector('input') || f).focus();
    f.onsubmit = async e => {
      e.preventDefault();
      const btn = f.querySelector('.btn'), email = ($('am-e') || {}).value, pw = ($('am-p') || {}).value;
      btn.disabled = true;
      try {
        if (up) {
          const u = $('am-u').value.trim();
          if (!/^[A-Za-z0-9_]{3,20}$/.test(u)) return msg('Usernames are 3 to 20 letters, numbers or underscores.');
          if (!email || !email.includes('@')) return msg('Enter your email.');
          if (!pw || pw.length < 8) return msg('Passwords need at least 8 characters.');
          const { data: taken } = await sb.rpc('username_taken', { u });
          if (taken) return msg('That username is taken. Try another.');
          const { data, error } = await sb.auth.signUp({ email, password: pw, options: { data: { username: u }, emailRedirectTo: location.origin + '/#me' } });
          if (error) return msg(error.message);
          if (data.session) { close(); return; }
          msg('Almost done: check your email and tap the link to confirm your account.', true);
        } else if (reset) {
          if (!email) return msg('Enter your email.');
          const { error } = await sb.auth.resetPasswordForEmail(email, { redirectTo: location.origin + '/' });
          if (error) return msg(error.message);
          msg('Check your email for the reset link.', true);
        } else if (newpw) {
          if (!pw || pw.length < 8) return msg('Passwords need at least 8 characters.');
          const { error } = await sb.auth.updateUser({ password: pw });
          if (error) return msg(error.message);
          recovering = false; msg('Password saved.', true); setTimeout(close, 900);
        } else {
          if (!email || !pw) return msg('Enter your email and password.');
          const { error } = await sb.auth.signInWithPassword({ email, password: pw });
          if (error) return msg(error.message === 'Invalid login credentials' ? 'That email and password don’t match.' : error.message);
          close();
        }
      } catch (err) { msg('Something went wrong. Try again.'); }
      finally { btn.disabled = false; }
    };
  }

  // ---------- syncing ----------
  const dayOf = k => k.split(':')[3];
  const rowFor = (g, day) => ({
    user_id: session.user.id, day, sport: g.sp, level: g.lv, won: !!g.won,
    points: g.pts || 0 /* chain length */, moves: (g.chain || []).length, par: g.par || null,
    score: g.score != null ? g.score : (g.won ? 100000 : 0) + (g.pts || 0), game: g,
  });
  async function sync() {
    if (!session) return;
    const uid = session.user.id, doneKey = 'synced:' + uid, done = new Set(A.store.get(doneKey, []));
    const rows = [];
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i);
      if (!k || !k.startsWith('bk5:daily:')) continue;
      const kk = k.slice(4); if (done.has(kk)) continue;
      const g = A.store.get(kk, null);
      if (g && g.over && g.mode === 'daily') { rows.push(rowFor(g, dayOf(kk))); done.add(kk); }
    }
    if (rows.length) {
      const { error } = await sb.from('scores').upsert(rows, { onConflict: 'user_id,day,sport,level', ignoreDuplicates: true });
      if (!error) A.store.set(doneKey, [...done]);
    }
    // bring this account's games onto this device, so stats, streaks and "already played" follow you
    const since = new Date(Date.now() - 400 * 864e5).toISOString().slice(0, 10);
    const { data } = await sb.from('scores').select('day,sport,level,game').eq('user_id', uid).gte('day', since);
    for (const r of data || []) {
      const k = `daily:${r.sport}:${r.level}:${r.day}`, cur = A.store.get(k, null);
      if ((!cur || !cur.over) && r.game) { A.store.set(k, r.game); done.add(k); }
    }
    A.store.set(doneKey, [...done]);
  }
  // ties this browser's anonymous play log to the account, so world rankings don't count the same person twice (world_everyone.sql)
  function linkPlayer() { if (session && window.bkPid) sb.rpc('link_player', { dev: window.bkPid }).then(() => {}, () => {}); }
  async function loadProfile() {
    if (!session) { profile = null; return; }
    const { data } = await sb.from('profiles').select('username,paid').eq('id', session.user.id).maybeSingle();
    profile = data || null;
  }
  function refresh() {
    const h = location.hash.slice(1);
    if (!h || h === 'me' || document.querySelector('.board.intro')) A.route();
  }

  // ---------- badges (per sport, from this account's daily games) ----------
  const BADGES = [
    ['🎟️', 'First Game', 'Play a daily puzzle', (rs) => rs.length >= 1],
    ['🏆', 'First Win', 'Beat Hall of Chain', (rs) => rs.some(r => r.won)],
    ['📅', 'Regular', 'Play 10 dailies', (rs) => rs.length >= 10],
    ['🎖️', 'Veteran', 'Play 50 dailies', (rs) => rs.length >= 50],
    ['🔥', 'On a Roll', '3-day streak', (rs, st) => st.best >= 3],
    ['💪', 'Iron Man', '7-day streak', (rs, st) => st.best >= 7],
    ['🗓️', 'Every Day', '30-day streak', (rs, st) => st.best >= 30],
    ['🎯', 'Perfect Chain', 'Win in the fewest possible moves', (rs) => rs.some(r => r.won && r.par && r.moves <= r.par)],
    ['💯', 'Big Game', 'Score 1,000+ in one game', (rs) => rs.some(r => r.points >= 1000)],
    ['🧹', 'Clean Sweep', 'Win all 4 difficulties in one day', (rs) => { const by = {}; rs.forEach(r => { if (r.won) (by[r.day] = by[r.day] || new Set()).add(r.level); }); return Object.values(by).some(x => x.size >= 4); }],
    ['👑', 'Hall of Famer', 'Beat Hall of Fame mode', (rs) => rs.some(r => r.won && r.level === 'hof')],
    ['🔎', 'Deep Cut', 'Name a player deeper than 90% of those who fit', (rs, st, deep) => deep >= 90],
    // more badges (Connor 2026-12-19)
    ['🌱', 'Rookie Champ', 'Beat Rookie mode', (rs) => rs.some(r => r.won && r.level === 'rookie')],
    ['⭐', 'Veteran Champ', 'Beat Veteran mode', (rs) => rs.some(r => r.won && r.level === 'veteran')],
    ['🌟', 'All-Pro Champ', 'Beat All-Pro mode', (rs) => rs.some(r => r.won && r.level === 'allpro')],
    ['⚡', 'Quick Draw', 'Win in 5 moves or fewer', (rs) => rs.some(r => r.won && r.moves <= 5)],
    ['🏃', 'Marathon', 'Name 20+ players in one game', (rs) => rs.some(r => r.moves >= 20)],
    ['🔁', 'Hat Trick', 'Win 3 games in a row', (rs) => { let run = 0; for (const r of [...rs].sort((a, b) => a.day < b.day ? -1 : a.day > b.day ? 1 : LVO.indexOf(a.level) - LVO.indexOf(b.level))) { run = r.won ? run + 1 : 0; if (run >= 3) return true; } return false; }],
    ['🥇', 'Ten Wins', 'Win 10 games', (rs) => rs.filter(r => r.won).length >= 10],
    ['🏅', 'Fifty Wins', 'Win 50 games', (rs) => rs.filter(r => r.won).length >= 50],
    ['🚀', 'Huge Game', 'Score 2,500+ in one game', (rs) => rs.some(r => r.points >= 2500)],
    ['💰', 'Point Machine', 'Earn 10,000 total points', (rs) => rs.reduce((a, r) => a + (r.points || 0), 0) >= 10000],
    ['📆', 'Two Weeks Strong', '14-day streak', (rs, st) => st.best >= 14],
    ['🎳', 'Century', 'Play 100 dailies', (rs) => rs.length >= 100],
    ['🕵️', 'Deepest Cut', 'Name a player deeper than 99% of those who fit', (rs, st, deep) => deep >= 99],
  ];
  const LVO = ['rookie', 'veteran', 'allpro', 'hof'];
  // endless mode badges (Connor 2026-12-19): es = endless games (points = chain length), fin = daily finishes [{rank, n}]
  const EBADGES = [
    ['🎟️', 'First Run', 'Play a daily', (es) => es.length >= 1],
    ['🟨', 'Warmed Up', 'Chain 5 answers in one run', (es) => es.some(r => r.points >= 5)],
    ['🟧', 'Getting Serious', 'Chain 10 answers in one run', (es) => es.some(r => r.points >= 10)],
    ['🟥', 'Deep Diver', 'Chain 15 answers in one run', (es) => es.some(r => r.points >= 15)],
    ['🏃', 'Twenty Deep', 'Chain 20 answers in one run', (es) => es.some(r => r.points >= 20)],
    ['🚀', 'Thirty Deep', 'Chain 30 answers in one run', (es) => es.some(r => r.points >= 30)],
    ['🌌', 'Fifty Deep', 'Chain 50 answers in one run', (es) => es.some(r => r.points >= 50)],
    ['📈', 'Personal Best', 'Beat your own longest run', (es) => { let b = -1, k = 0; for (const r of [...es].sort((a, c) => a.day < c.day ? -1 : 1)) { if (b >= 0 && r.points > b) k++; b = Math.max(b, r.points); } return k >= 1; }],
    ['🎯', 'Consistent', 'Average 10+ over your last 5 runs', (es) => es.length >= 5 && es.slice(0, 5).reduce((a, r) => a + r.points, 0) >= 50],
    ['🧱', 'No Fluke', 'Chain 15+ answers in 5 different runs', (es) => es.filter(r => r.points >= 15).length >= 5],
    ['💯', 'Hundred Answers', 'Chain 100 answers in total', (es) => es.reduce((a, r) => a + r.points, 0) >= 100],
    ['💰', 'Thousand Answers', 'Chain 1,000 answers in total', (es) => es.reduce((a, r) => a + r.points, 0) >= 1000],
    ['📅', 'Regular', 'Play 10 dailies', (es) => es.length >= 10],
    ['🎖️', 'Veteran', 'Play 50 dailies', (es) => es.length >= 50],
    ['🎳', 'Century', 'Play 100 dailies', (es) => es.length >= 100],
    ['🔥', 'On a Roll', '3-day streak', (es, st) => st.best >= 3],
    ['💪', 'Iron Man', '7-day streak', (es, st) => st.best >= 7],
    ['📆', 'Two Weeks Strong', '14-day streak', (es, st) => st.best >= 14],
    ['🗓️', 'Every Day', '30-day streak', (es, st) => st.best >= 30],
    ['📊', 'Top Half', 'Finish a daily in the top half', (es, st, d, fin) => fin.some(f => f.n >= 2 && f.rank <= f.n / 2)],
    ['🔝', 'Top 10%', 'Finish a daily in the top 10%', (es, st, d, fin) => fin.some(f => f.n >= 10 && f.rank <= f.n / 10)],
    ['🥉', 'Podium', 'Finish a daily in the top 3', (es, st, d, fin) => fin.some(f => f.n >= 3 && f.rank <= 3)],
    ['👑', 'Daily Champ', 'Finish #1 in a daily', (es, st, d, fin) => fin.some(f => f.n >= 2 && f.rank === 1)],
    ['🔎', 'Deep Cut', 'Name a player deeper than 90% of those who fit', (es, st, deep) => deep >= 90],
    ['🕵️', 'Deepest Cut', 'Name a player deeper than 99% of those who fit', (es, st, deep) => deep >= 99],
  ];
  const ebadgesHTML = (es, cl, st, deep, fin) => { const got = EBADGES.map(b => b[3](es, st, deep, fin || [])), n = got.filter(Boolean).length;
    return `<h3>Badges <span class="small" style="font:600 14px Inter,sans-serif;color:var(--mute)">${n} of ${EBADGES.length}</span></h3><div class="badges">${EBADGES.map((b, i) => `<div class="bdg${got[i] ? '' : ' off'}" title="${esc(b[2])}"><i>${b[0]}</i><b>${esc(b[1])}</b><small>${esc(b[2])}</small></div>`).join('')}</div>`
; };
  // where you finished in each Endless daily (everyone who played that day, signed in or not; needs rankings.sql)
  const byFinish = (a, b) => a.rank / a.n - b.rank / b.n || a.rank - b.rank || (a.day < b.day ? 1 : -1);
  const finishes = async (sp, es) => { const out = [];
    await Promise.all(es.slice(0, 30).map(async r => { try {
      const res = await fetch(C.supabaseUrl + '/rest/v1/rpc/day_results', { method: 'POST', headers: { apikey: C.supabaseKey, Authorization: 'Bearer ' + C.supabaseKey, 'Content-Type': 'application/json' }, body: JSON.stringify({ d: r.day, s: sp, l: 'endless' }) });
      if (!res.ok) return; const rows = await res.json(); if (!Array.isArray(rows) || !rows.length) return;
      const pts = rows.map(x => +x.points || 0); if (!pts.includes(r.points)) pts.push(r.points);
      out.push({ day: r.day, points: r.points, rank: 1 + pts.filter(p => p > r.points).length, n: pts.length }); } catch (e) {} }));
    return out.sort(byFinish); };
  const badgesHTML = (rs, st, deep) => { const got = BADGES.map(b => b[3](rs, st, deep)), n = got.filter(Boolean).length;
    return `<h3>Badges <span class="small" style="font:600 14px Inter,sans-serif;color:var(--mute)">${n} of ${BADGES.length}</span></h3><div class="badges">${BADGES.map((b, i) => `<div class="bdg${got[i] ? '' : ' off'}" title="${esc(b[2])}"><i>${b[0]}</i><b>${esc(b[1])}</b><small>${esc(b[2])}</small></div>`).join('')}</div>`; };

  // ---------- friends (Connor 2026-12-19): add by username, both need accounts; needs friends.sql ----------
  // world leaderboard (Connor 2026-12-19: "you should be ranked by the world"): top 10 by longest run + your row; needs world_everyone.sql, hides until run; guests (no username) count too
  async function loadWorld(sp) {
    const box = $('world'); if (!box) return;
    let r; try { r = await sb.rpc('world_endless', { s: sp }); } catch (e) { return; }
    if ($('world') !== box || r.error || !Array.isArray(r.data) || !r.data.length) return;   // another subject was picked, or keep what's there
    const top = r.data.filter(x => x.rank <= 10 || x.me).slice(0, 11);
    box.innerHTML = `<h3>All-time world leaderboard</h3><p class="small" style="margin:-4px 0 8px">The best ${esc(A.SP[sp].name.toLowerCase())} games ever, not just today’s. Each player’s longest run counts once${r.data.some(x => !x.username) ? ', signed in or not' : ''}.</p><table><tr><th>#</th><th>Player</th><th class="n">Longest run</th></tr>${top.map((x, i) => `${x.me && x.rank > 11 && i ? '<tr><td colspan="3" class="small">…</td></tr>' : ''}<tr class="${x.me ? 'you' : ''}"><td>${x.rank === 1 ? '👑' : i < 10 ? x.rank : '–'}</td><td class="notc">${x.username ? esc(x.username) : '<span style="color:var(--mute)">Guest</span>'}${x.me ? ' (you)' : ''}</td><td class="n">${x.best}</td></tr>`).join('')}</table>`;
  }
  async function loadFriends(sp) {
    const box = $('friends'); if (!box || !session) return;
    const me = session.user.id;
    const { data: fr, error } = await sb.from('friends').select('requester,addressee,status');
    if (error) { box.innerHTML = ''; return; }   // friends.sql not run yet: hide the section
    const other = r => r.requester === me ? r.addressee : r.requester;
    const ids = [...new Set((fr || []).map(other))];
    const names = new Map();
    if (ids.length) { const { data: ps } = await sb.from('profiles').select('id,username').in('id', ids); (ps || []).forEach(p => names.set(p.id, p.username)); }
    const nm = id => esc(names.get(id) || 'Player');
    const incoming = (fr || []).filter(r => r.status === 'pending' && r.addressee === me), sent = (fr || []).filter(r => r.status === 'pending' && r.requester === me);
    const friends = (fr || []).filter(r => r.status === 'accepted');
    let board = null;
    let byRun = false;
    if (friends.length) { const r = await sb.rpc('friends_endless', { s: sp }); if (!r.error && Array.isArray(r.data)) { board = r.data; byRun = true; } else { const { data } = await sb.rpc('friends_board', { s: sp }); board = Array.isArray(data) ? data : null; } }
    if (!$('friends')) return;
    const SPn = esc(A.SP[sp].name.toLowerCase());
    box.innerHTML = `<h3>Friends</h3>
      ${incoming.length ? `<p class="small" style="margin:0 0 6px">Friend requests</p><table>${incoming.map(r => `<tr><td class="notc"><b>${nm(r.requester)}</b></td><td class="n"><button class="sm go" data-acc="${r.requester}">Accept</button><button class="sm" data-del="${r.requester}">Decline</button></td></tr>`).join('')}</table>` : ''}
      ${friends.length ? `<p class="small" style="margin:10px 0 6px">You and your friends in ${SPn}: ${byRun ? 'longest run first' : 'wins first, then total points'}</p><table><tr><th>#</th><th>Player</th><th class="n">Played</th>${byRun ? '<th class="n">Longest run</th>' : '<th class="n">Wins</th><th class="n">Points</th>'}<th></th></tr>${(board || []).map((r, i) => `<tr class="${r.me ? 'you' : ''}"><td>${i + 1}</td><td class="notc">${esc(r.username)}${r.me ? ' (you)' : ''}</td><td class="n">${r.played}</td>${byRun ? `<td class="n">${r.best || '—'}</td>` : `<td class="n">${r.wins}</td><td class="n">${Number(r.points).toLocaleString()}</td>`}<td class="n">${r.me ? '' : `<button class="sm" data-rm="${r.id}" title="Remove friend">✕</button>`}</td></tr>`).join('')}</table>` : '<p class="small" style="margin:0">Add friends to see how you stack up against them in every sport.</p>'}
      ${sent.length ? `<p class="small" style="margin:10px 0 0">Waiting on: ${sent.map(r => `<span class="notc">${nm(r.addressee)}</span> <button class="sm" data-del="${r.addressee}">Cancel</button>`).join(' ')}</p>` : ''}
      <div class="fr-add"><input id="fr-u" placeholder="Friend’s username" autocomplete="off" autocapitalize="off" spellcheck="false" maxlength="20"><button class="btn" id="fr-go">Add friend</button></div>
      <div class="fr-msg" id="fr-m"></div>`;
    const msg = (t, ok) => { const m = $('fr-m'); if (m) { m.textContent = t; m.className = 'fr-msg ' + (ok ? 'good' : 'bad'); } };
    const pair = id => `and(requester.eq.${me},addressee.eq.${id}),and(requester.eq.${id},addressee.eq.${me})`;
    box.querySelectorAll('[data-acc]').forEach(b => b.onclick = async () => { await sb.from('friends').update({ status: 'accepted' }).eq('requester', b.dataset.acc).eq('addressee', me); loadFriends(sp); });
    box.querySelectorAll('[data-del],[data-rm]').forEach(b => b.onclick = async () => { const id = b.dataset.del || b.dataset.rm; await sb.from('friends').delete().or(pair(id)); loadFriends(sp); });
    const add = async () => {
      const u = ($('fr-u').value || '').trim().replace(/^@/, '');
      if (!/^[A-Za-z0-9_]{3,20}$/.test(u)) { msg('Type their username (3 to 20 letters, numbers or _).'); return; }
      const { data: ps } = await sb.from('profiles').select('id,username').ilike('username', u.replace(/_/g, '\\_'));
      const p = (ps || []).find(x => x.username.toLowerCase() === u.toLowerCase());
      if (!p) { msg('No player with that username. They need a free account first.'); return; }
      if (p.id === me) { msg('That’s you!'); return; }
      const ex = (fr || []).find(r => other(r) === p.id);
      if (ex && ex.status === 'accepted') { msg(`You’re already friends with ${p.username}.`); return; }
      if (ex && ex.requester === p.id) { await sb.from('friends').update({ status: 'accepted' }).eq('requester', p.id).eq('addressee', me); await loadFriends(sp); msg(`You and ${p.username} are now friends.`, true); return; }
      if (ex) { msg(`Request already sent to ${p.username}.`); return; }
      const { error: e2 } = await sb.from('friends').insert({ requester: me, addressee: p.id });
      if (e2) { msg('Couldn’t send that request. Try again.'); return; }
      await loadFriends(sp); msg(`Request sent. Once ${p.username} accepts, you’ll see each other here.`, true);
    };
    $('fr-go').onclick = add; $('fr-u').onkeydown = e => { if (e.key === 'Enter') add(); };
  }

  // ---------- my scores page ----------
  async function page(main) {
    if (!on) { main.innerHTML = `<div class="wrap"><div class="board me"><h2>Profiles are coming soon</h2></div></div>`; return; }
    if (!session) {
      main.innerHTML = `<div class="wrap"><div class="board me"><span class="pill">Profile</span><h2 style="margin-top:8px">Create a free account to get your profile</h2><p>Your profile keeps your best scores, times played, nichest answers and days-in-a-row streak for every sport, on any device.</p>
        <div class="row" style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px"><button class="btn" id="me-up">Create free account</button><button class="btn ghost" id="me-in">Sign in</button></div></div></div>`;
      $('me-up').onclick = () => modal('up'); $('me-in').onclick = () => modal('in'); return;
    }
    main.innerHTML = `<div class="wrap"><div class="board me"><p>Loading your profile…</p></div></div>`;
    const { data, error } = await sb.from('scores').select('day,sport,level,won,points,moves,par,game').eq('user_id', session.user.id).order('day', { ascending: false }).limit(2000);
    if (location.hash !== '#me') return;
    const rows = data || [], M = A.MODES, SP = A.SP;
    const ymd = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    const streaks = rs => { const days = new Set(rs.map(r => r.day)); let cur = 0; const d = new Date(); if (!days.has(ymd(d))) d.setDate(d.getDate() - 1);
      while (days.has(ymd(d))) { cur++; d.setDate(d.getDate() - 1); }
      let best = 0, run = 0, prev = null; for (const day of [...days].sort()) { const t = new Date(day + 'T12:00:00'); run = prev && (t - prev) / 864e5 < 1.5 ? run + 1 : 1; best = Math.max(best, run); prev = t; }
      return { cur, best }; };
    const fmt = d => new Date(d + 'T12:00:00').toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
    const first = (rows[0] && SP[rows[0].sport]) ? rows[0].sport : 'football';
    let cur = A.store.get('profsp', first);
    main.innerHTML = `<div class="wrap"><div class="board me">
      <div class="mhd"><div><span class="pill">Profile</span><h2 class="notc" style="margin-top:8px">${esc(profile && profile.username || 'Player')}</h2></div><button class="btn ghost" id="me-out">Sign out</button></div>
      ${error ? '<p>Couldn’t load your profile right now. Refresh to try again.</p>' : ''}
      <div class="sptabs" role="tablist">${Object.keys(SP).map(sp => `<button role="tab" data-sp="${sp}" title="${esc(SP[sp].name)}"><i aria-hidden="true">${SP[sp].em || ''}</i><span>${esc(SP[sp].name)}</span></button>`).join('')}</div>
      <div id="prof"></div>
      <p class="small" style="margin-top:18px">Daily games only. Unlimited games aren’t saved.</p>
      <div id="myfb"></div>
    </div></div>`;
    myFeedback().then(fs => { const el = $('myfb'); if (!el || !fs.length) return;
      el.innerHTML = `<h3>Your reports</h3><p class="small" style="margin:-4px 0 8px">Problems and ideas you sent us, and our replies.</p>${fs.slice(0, 10).map(fbCard).join('')}`;
      const unseen = fs.filter(f => f.reply && !f.seen).map(f => f.id); if (unseen.length) sb.rpc('seen_feedback', { dev: window.bkPid || null, ids: unseen }).then(() => {}, () => {}); });
    $('me-out').onclick = async () => { await sb.auth.signOut(); location.hash = ''; };
    const showEndless = async (sp, rs, es, cl, st, el) => {
      const longest = es.length ? Math.max(...es.map(r => r.points)) : 0, runs = [...es].sort((a, b) => b.points - a.points || (a.day < b.day ? 1 : -1)).slice(0, 5);
      el.innerHTML = `<div class="rank" id="rank"><span>Finding your all-time rank in ${esc(SP[sp].name.toLowerCase())}…</span></div><div class="tot"><div><b>${rs.length}</b><span>Times played</span></div><div><b>${es.length ? longest : '—'}</b><span>Longest run</span></div><div><b>${st.cur}</b><span>Day streak</span></div><div><b>${st.best}</b><span>Longest streak</span></div></div>
        <div id="world"></div><div id="friends"></div>
        <h3>Longest runs</h3>${runs.length ? '' : `<p class="small">Play today’s ${esc(SP[sp].name.toLowerCase())} daily to start your longest runs.</p>`}<table${runs.length ? '' : ' hidden'}><tr><th>Date</th><th class="n">Chain</th></tr>${runs.map((r, i) => `<tr><td>${i === 0 ? '🏆 ' : ''}${fmt(r.day)}</td><td class="n"><b>${r.points}</b></td></tr>`).join('')}</table>
        <h3>Top ranked finishes</h3><p class="small" style="margin:-4px 0 8px">Your best daily finishes against everyone who played that day.</p><div id="fins"><p class="small">Loading…</p></div>
        <h3>Favorite players</h3><p class="small" style="margin:-4px 0 8px">The 3 players you name the most.</p><div id="favs"><p class="small">Loading…</p></div>
        <div id="badges">${ebadgesHTML(es, cl, st, 0, [])}</div>
        <h3>Nichest answers</h3><p class="small" style="margin:-4px 0 8px">Your deepest cuts: the least-known players you named, compared with everyone who fit that category.</p><div id="bestans"><p class="small">Loading…</p></div>
        <h3>Recent games</h3><table><tr><th>Date</th><th>Mode</th><th>Result</th></tr>${rs.slice(0, 15).map(r => `<tr><td>${fmt(r.day)}</td><td>${r.level === 'endless' ? 'Daily' : esc(M[r.level] ? (A.LVN ? A.LVN(sp, r.level) : M[r.level].name) : r.level)}</td><td>${r.level === 'endless' ? `Chain of ${r.points}` : r.won ? `<span class="w">Won</span> in ${r.moves}` : `${r.moves} answer${r.moves === 1 ? '' : 's'}`}</td></tr>`).join('')}</table>`;
      // rank by longest run among everyone, signed in or not (needs world_everyone.sql), else hides
      const loadRank = again => sb.rpc('endless_rank', { s: sp }).then(({ data, error }) => { const r = Array.isArray(data) ? data[0] : data, box = $('rank'); if (cur !== sp || !box) return;
        if (error || !r) { if (!again) box.remove(); return; }
        const top = Math.max(1, Math.round(r.rank / r.players * 100));
        box.innerHTML = `<b>${r.rank == 1 ? '#1' : `Top ${top}%`}</b><span><strong>Your all-time rank</strong>Among all ${esc(SP[sp].name.toLowerCase())} players<br>Based on your best daily game ever: a chain of ${Number(r.best)}</span>`; }).catch(() => { const box = $('rank'); if (box && !again) box.remove(); });
      loadRank();
      loadFriends(sp); loadWorld(sp);
      let fin = [], deep = 0;
      const drawFins = f => { fin = f; if (cur !== sp || !$('fins')) return;
        $('fins').innerHTML = f.length ? `<table><tr><th>Date</th><th class="n">Chain</th><th class="n">Finish</th></tr>${f.slice(0, 5).map(x => `<tr><td>${x.rank === 1 ? '👑 ' : x.rank === 2 ? '🥈 ' : x.rank === 3 ? '🥉 ' : ''}${fmt(x.day)}</td><td class="n">${x.points}</td><td class="n"><b>${x.rank === 1 ? 'Best of the day' : `Top ${Math.max(1, Math.round(x.rank / x.n * 100))}%`}</b></td></tr>`).join('')}</table>` : '<p class="small">Your best daily finishes will show up here.</p>';
        if ($('badges')) $('badges').innerHTML = ebadgesHTML(es, cl, st, deep, fin); };
      const today = es.filter(r => r.day === A.todayKey()), here = $('fins');
      finishes(sp, es).then(f => { drawFins(f);
        if (cur !== sp || $('fins') !== here) return;
        live(sp, async () => { if ($('fins') !== here) return false;
          const [now] = await Promise.all([today.length ? finishes(sp, today) : [], loadRank(true), loadWorld(sp)]);   // only today's finish can still change
          if ($('fins') !== here) return false;
          if (now.length) drawFins([...fin.filter(x => x.day !== now[0].day), ...now].sort(byFinish)); }); });
      const all = [], used = new Map();
      for (const r of rs) { if (!r.game) continue; let a = null; try { a = await A.answersOf(r.game); } catch (e) {} (a || []).forEach(x => { used.set(x[0], (used.get(x[0]) || 0) + 1); if (x[4] >= 5) all.push({ n: x[0], c: x[1], p: x[2], q: x[3], m: x[4], day: r.day, lv: r.level }); }); }
      if (cur !== sp || !$('bestans')) return;
      const favs = [...used].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)).slice(0, 3);
      if ($('favs')) $('favs').innerHTML = favs.length ? `<div class="fav">${favs.map(([n, k], i) => `<div><i>#${i + 1}</i><b class="notc">${esc(n)}</b><small>Named ${k} time${k === 1 ? '' : 's'}</small></div>`).join('')}</div>` : '<p class="small">Your most-named players will show up here.</p>';
      if (all.length){ deep = Math.max(...all.map(x => x.q)); if ($('badges')) $('badges').innerHTML = ebadgesHTML(es, cl, st, deep, fin); }
      const seen = new Set(), top = all.sort((a, b) => b.q - a.q || b.m - a.m || (a.day < b.day ? 1 : -1)).filter(x => { const k = x.n + '|' + x.c; if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, 8);
      $('bestans').innerHTML = top.length ? `<table>${top.map(x => `<tr><td><b>${esc(x.n)}</b><div class="small">${esc(A.ASK ? A.ASK(sp) : 'Name a player who')} ${esc(x.c)}</div></td><td class="n"><span class="w">Deeper than ${x.q}%</span><div class="small">of ${x.m.toLocaleString()} who fit · ${fmt(x.day)}</div></td></tr>`).join('')}</table>` : '<p class="small">Your deepest cuts will show up here.</p>';
    };
    const show = async sp => {
      cur = sp; A.store.set('profsp', sp);
      main.querySelectorAll('.sptabs button').forEach(b => b.setAttribute('aria-selected', b.dataset.sp === sp));
      if (location.hash === '#me') document.body.dataset.s = sp;  // the page takes on the picked subject's theme (Connor 2026-12-19)
      const rs = rows.filter(r => r.sport === sp && r.level === 'endless'), el = $('prof');  // only the current game (Connor 2026-12-19: no classic modes anywhere)
      if (!rs.length) { el.innerHTML = `<p style="margin-top:18px">No ${esc(SP[sp].name.toLowerCase())} games yet.</p><a class="btn" href="#${sp}">Play today’s ${esc(SP[sp].name.toLowerCase())} puzzle</a>`; return; }
      const st = streaks(rs), wins = rs.filter(r => r.won).length, best = Math.max(...rs.map(r => r.points));
      const es = rs.filter(r => r.level === 'endless'), cl = rs.filter(r => r.level !== 'endless');
      return showEndless(sp, rs, es, cl, st, el);  // every profile uses the new stats (Connor 2026-12-19)
      el.innerHTML = `<div class="rank" id="rank"><span>Finding your all-time rank in ${esc(SP[sp].name.toLowerCase())}…</span></div><div class="tot"><div><b>${rs.length}</b><span>Times played</span></div><div><b>${best.toLocaleString()}</b><span>Best score</span></div><div><b>${st.cur}</b><span>Day streak</span></div><div><b>${st.best}</b><span>Longest streak</span></div></div>
        <h3>Best scores</h3><table><tr><th>Difficulty</th><th class="n">Played</th><th class="n">Wins</th><th class="n">Best</th></tr>${Object.keys(M).map(l => { const x = rs.filter(r => r.level === l); return `<tr><td>${esc(A.LVN ? A.LVN(sp, l) : M[l].name)}</td><td class="n">${x.length}</td><td class="n">${x.filter(r => r.won).length}</td><td class="n">${x.length ? Math.max(...x.map(r => r.points)).toLocaleString() : '—'}</td></tr>`; }).join('')}</table>
        <p class="small" style="margin:6px 0 0">${wins} win${wins === 1 ? '' : 's'} in ${rs.length} game${rs.length === 1 ? '' : 's'}</p>
        <h3>Favorite players</h3><p class="small" style="margin:-4px 0 8px">The 3 players you name the most.</p><div id="favs"><p class="small">Loading…</p></div>
        <div id="badges">${badgesHTML(rs, st, 0)}</div>
        <h3>Nichest answers</h3><p class="small" style="margin:-4px 0 8px">Your deepest cuts: the least-known players you named, compared with everyone who fit that category.</p><div id="bestans"><p class="small">Loading…</p></div>
        <h3>Recent games</h3><table><tr><th>Date</th><th>Difficulty</th><th>Result</th><th class="n">Points</th></tr>${rs.slice(0, 15).map(r => `<tr><td>${fmt(r.day)}</td><td>${esc(M[r.level] ? (A.LVN ? A.LVN(sp, r.level) : M[r.level].name) : r.level)}</td><td>${r.won ? `<span class="w">Won</span> in ${r.moves}` : `${r.moves} answer${r.moves === 1 ? '' : 's'}`}</td><td class="n">${r.points.toLocaleString()}</td></tr>`).join('')}</table>`;
      // community rank in this sport: wins first, then total points (needs rankings.sql)
      sb.rpc('sport_rank', { s: sp }).then(({ data, error }) => { const r = Array.isArray(data) ? data[0] : data, box = $('rank'); if (cur !== sp || !box) return;
        if (error || !r) { box.remove(); return; }
        const top = Math.max(1, Math.round(r.rank / r.players * 100));
        box.innerHTML = `<b>${r.rank == 1 ? '#1' : `Top ${top}%`}</b><span>among all ${esc(SP[sp].name.toLowerCase())} players<br>${Number(r.wins).toLocaleString()} win${r.wins == 1 ? '' : 's'} · ${Number(r.points).toLocaleString()} total points</span>`; }).catch(() => { const box = $('rank'); if (box) box.remove(); });
      loadFriends(sp);
      const all = [], used = new Map();
      for (const r of rs) { if (!r.game) continue; let a = null; try { a = await A.answersOf(r.game); } catch (e) {} (a || []).forEach(x => { used.set(x[0], (used.get(x[0]) || 0) + 1); if (x[4] >= 5) all.push({ n: x[0], c: x[1], p: x[2], q: x[3], m: x[4], day: r.day, lv: r.level }); }); }
      if (cur !== sp || !$('bestans')) return;
      const favs = [...used].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)).slice(0, 3);
      if ($('favs')) $('favs').innerHTML = favs.length ? `<div class="fav">${favs.map(([n, k], i) => `<div><i>#${i + 1}</i><b class="notc">${esc(n)}</b><small>Named ${k} time${k === 1 ? '' : 's'}</small></div>`).join('')}</div>` : '<p class="small">Your most-named players will show up here.</p>';
      if (all.length && $('badges')) $('badges').innerHTML = badgesHTML(rs, st, Math.max(...all.map(x => x.q)));
      const seen = new Set(), top = all.sort((a, b) => b.q - a.q || b.m - a.m || (a.day < b.day ? 1 : -1)).filter(x => { const k = x.n + '|' + x.c; if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, 8);
      $('bestans').innerHTML = top.length ? `<table>${top.map(x => `<tr><td><b>${esc(x.n)}</b><div class="small">Name a player who ${esc(x.c)}</div></td><td class="n"><span class="w">Deeper than ${x.q}%</span><div class="small">of ${x.m.toLocaleString()} who fit · ${fmt(x.day)}</div></td></tr>`).join('')}</table>` : '<p class="small">Your deepest cuts will show up here.</p>';
    };
    main.querySelectorAll('.sptabs button').forEach(b => b.onclick = () => show(b.dataset.sp));
    show(SPORTS.includes(cur) ? cur : first);
  }

  // ---------- hooks the game calls ----------
  async function gameDone(g) {
    if (!on || !session) return null;
    linkPlayer();
    try {
      const day = A.todayKey();
      const { error } = await sb.from('scores').upsert([rowFor(g, day)], { onConflict: 'user_id,day,sport,level', ignoreDuplicates: true });
      if (!error) { const k = 'synced:' + session.user.id, d = new Set(A.store.get(k, [])); d.add(`daily:${g.sp}:${g.lv}:${day}`); A.store.set(k, [...d]); }
      const { data } = await sb.rpc('day_scores', { d: day, s: g.sp, l: g.lv });
      return Array.isArray(data) ? data.map(x => typeof x === 'number' ? x : x.day_scores) : null;
    } catch (e) { return null; }
  }
  // leaderboards on the results page: rows of {rank, username, best, me}, or null when not available
  const rowsOf = async (fn, args) => { if (!on) return null; try { const { data, error } = await sb.rpc(fn, args); return !error && Array.isArray(data) ? data : null; } catch (e) { return null; } };
  const board = (sp, all, day) => all ? rowsOf('world_endless', { s: sp }) : rowsOf('day_board', { d: day || A.todayKey(), s: sp, dev: window.bkPid || null });  // day_board.sql
  // ---------- live stats (Connor 2026-12-24: "updated to the second") ----------
  // Calls redraw() about a second after anyone finishes a daily in this subject (track.js sends the message), when the tab is
  // opened again, and every 30 seconds in case a message was missed. redraw returns false once its page is gone. One at a time.
  let liveStop = null;
  function live(sp, redraw) {
    if (liveStop) liveStop();
    if (!on) return;
    let timer = null, busy = false, again = false, off = false, last = 0, gap = 1000;
    const run = async () => { timer = null;
      if (off) return; if (document.hidden || busy) { again = true; return; }
      busy = true; again = false; gap = Date.now() - last < 15000 ? Math.min(10000, gap * 1.5) : 1000; last = Date.now();   // a rush of finishes slows it to one reload per 10 seconds
      let keep = true; try { keep = await redraw(); } catch (e) {}
      busy = false; if (keep === false) stop(); else if (again) soon(); };
    const soon = () => { if (!off && !timer) timer = setTimeout(run, Math.max(1000, last + gap - Date.now())); };
    const wake = () => { if (!document.hidden) soon(); };
    const ch = sb.channel('live-' + sp).on('broadcast', { event: 'finish' }, soon); ch.subscribe();
    const beat = setInterval(() => { if (!document.hidden) soon(); }, 30000);
    const stop = () => { if (off) return; off = true; clearTimeout(timer); clearInterval(beat); if (liveStop === stop) liveStop = null;
      document.removeEventListener('visibilitychange', wake); window.removeEventListener('hashchange', stop); sb.removeChannel(ch).catch(() => {}); };
    document.addEventListener('visibilitychange', wake); window.addEventListener('hashchange', stop);
    liveStop = stop;
  }
  function noRank(el) {
    if (!on) { el.textContent = 'Player rankings are coming soon.'; return; }
    if (session) { el.textContent = 'Saved to your account.'; return; }
    el.innerHTML = 'Want to see how you rank? <button class="link-b" style="background:none;border:0;color:var(--acc);font:inherit;font-weight:800;cursor:pointer;padding:0;text-decoration:underline">Create a free account</button> to save this score.';
    el.querySelector('button').onclick = () => modal('up');
  }
  function init(app) {
    A = app; header();
    if (!on) return;
    sb.auth.onAuthStateChange((ev, s) => {
      const was = session && session.user.id; session = s;
      if (ev === 'PASSWORD_RECOVERY') { recovering = true; setTimeout(() => modal('newpw'), 0); }
      if (!s) { profile = null; header(); if (was) refresh(); else if (ev === 'INITIAL_SESSION') { afterCheckout(); setTimeout(checkReplies, 1200); } return; }
      if (was === s.user.id && ev !== 'USER_UPDATED') return;
      setTimeout(async () => { await loadProfile(); header(); linkPlayer(); await sync(); if (!recovering) refresh(); afterCheckout(); setTimeout(checkReplies, 1200); }, 0);
    });
  }
  // ---------- multiplayer rooms over Supabase Realtime presence (same calls as the claude.ai room) ----------
  function room() {
    if (!on) return null;
    const me = Math.random().toString(36).slice(2, 10);
    return { join: name => new Promise((resolve, reject) => {
      const ch = sb.channel('hoc-' + name, { config: { presence: { key: me } } });
      let mine = {}, joined = false, list = [];
      const subs = new Set();
      const read = () => { const st = ch.presenceState(); list = Object.entries(st).map(([peer, metas]) => {
          const m = metas[metas.length - 1] || {}; const { presence_ref, ...presence } = m;
          return { peer, isMe: peer === me, sameTab: peer === me, by: null, kind: 'viewer', guest: false, presence: presence.p || {}, updatedAt: presence.at || 0 };
        });
        if (!list.some(x => x.isMe)) list.push({ peer: me, isMe: true, sameTab: true, by: null, kind: 'viewer', guest: false, presence: mine, updatedAt: Date.now() });
        return list; };
      const fire = () => { const l = read(); subs.forEach(f => { try { f({ peers: l, joined: [], left: [], updated: [] }); } catch (e) {} }); };
      ch.on('presence', { event: 'sync' }, fire);
      let pending = null, timer = null, last = 0;
      const send = () => { timer = null; last = Date.now(); if (joined) ch.track({ p: mine, at: Date.now() }); };
      const api = { name,
        presence: async patch => { mine = { ...mine }; for (const k in patch) { if (patch[k] === null) delete mine[k]; else mine[k] = patch[k]; }
          fire(); if (!timer) { const wait = Math.max(0, 120 - (Date.now() - last)); timer = setTimeout(send, wait); } },
        peers: () => read(), onPeers: f => { subs.add(f); setTimeout(fire, 0); return () => subs.delete(f); },
        connected: () => joined, leave: async () => { try { await ch.untrack(); } catch (e) {} try { await sb.removeChannel(ch); } catch (e) {} } };
      const to = setTimeout(() => { if (!joined) reject(new Error('timeout')); }, 10000);
      ch.subscribe(status => { if (status === 'SUBSCRIBED') { joined = true; clearTimeout(to); ch.track({ p: mine, at: Date.now() }); resolve(api); }
        else if ((status === 'CHANNEL_ERROR' || status === 'TIMED_OUT') && !joined) { clearTimeout(to); reject(new Error(status)); } });
    }) };
  }
  // ---------- $5 unlock ----------
  const paid = () => !!(profile && profile.paid);
  function buy(msgEl) {
    const say = t => { if (msgEl) msgEl.textContent = t; };
    if (window.bkFreeDay && window.bkFreeDay()) return say('No need to pay today: everything is free for Christmas. Refresh the page to play.');
    if (!on || !C.payUrl) return say('Payments aren’t switched on yet. Check back soon.');
    if (!session) { say('Create a free account first, so your unlock works on every device.'); return modal('up'); }
    const u = new URL(C.payUrl);
    u.searchParams.set('client_reference_id', session.user.id);
    if (session.user.email) u.searchParams.set('prefilled_email', session.user.email);
    location.href = u.toString();
  }
  function toast(t) {
    const d = document.createElement('div'); d.className = 'am-bg'; d.id = 'am';
    d.innerHTML = `<div class="am"><button type="button" class="x" aria-label="Close">×</button><h2>${t[0]}</h2><p>${t[1]}</p><button class="btn" type="button">Let’s play</button></div>`;
    close(); document.body.appendChild(d); d.querySelectorAll('button').forEach(b => b.onclick = close);
  }
  async function afterCheckout() {
    if (!/[?&]unlocked=1/.test(location.search)) return;
    history.replaceState(null, '', location.pathname + location.hash);
    if (!session) return toast(['Thanks!', 'Sign in with the account you used to pay, and unlimited mode will be waiting.']);
    for (let i = 0; i < 15 && !paid(); i++) { await new Promise(r => setTimeout(r, 2000)); await loadProfile(); }
    if (paid()) { toast(['Unlimited unlocked 🏆', 'Play as many games as you want in every sport and difficulty.']); A.route(); }
    else toast(['Payment received', 'Your unlock is still processing. Refresh in a minute. If it doesn’t show up, contact us and we’ll sort it out.']);
  }
  // player feedback (wrong answers that should count, bugs, ideas): insert-only table, Connor reads it in Supabase
  async function feedback(row) {
    if (!sb) return false;
    const clip = (v, n) => v == null ? null : String(v).slice(0, n);
    const r = { kind: clip(row.kind, 20) || 'other', sport: clip(row.sport, 20), level: clip(row.level, 20), day: row.day || null,
      player: clip(row.player, 80), category: clip(row.category, 120), message: clip(row.message, 1000), page: clip(location.hash || '/', 60),
      user_id: session ? session.user.id : null, device: clip(window.bkPid, 40), email: clip((row.email || '').trim(), 120) || null };
    let { error } = await sb.from('feedback').insert(r);
    if (error && /device|email/.test(error.message || '')) { delete r.device; delete r.email; ({ error } = await sb.from('feedback').insert(r)); } // before feedback.sql's reply columns exist
    return !error;
  }
  // ---------- replies to feedback (written by Connor at /admin) ----------
  const fbWhen = d => new Date(d).toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
  const fbWhat = f => f.kind === 'answer' ? `${f.player ? esc(f.player) : 'An answer'}${f.category ? ` for “${esc(f.category)}”` : ''}` : { bug: 'Something broken', idea: 'An idea', other: 'Your message' }[f.kind] || 'Your message';
  const fbCard = f => `<div class="fbr"><div class="small">You sent this ${fbWhen(f.created_at)} · ${fbWhat(f)}</div>${f.message ? `<div class="fbr-q">${esc(f.message)}</div>` : ''}
    ${f.reply ? `<div class="fbr-a"><b>Hall of Chain replied${f.replied_at ? ' ' + fbWhen(f.replied_at) : ''}</b><p>${esc(f.reply)}</p></div>` : '<div class="small" style="margin-top:6px">We read it. No reply yet.</div>'}</div>`;
  async function myFeedback() {
    if (!sb) return [];
    try { const { data, error } = await sb.rpc('my_feedback', { dev: window.bkPid || null }); return error || !Array.isArray(data) ? [] : data; } catch (e) { return []; }
  }
  let fbChecked = '';
  async function checkReplies() {
    const who = (session ? session.user.id : '') + '|' + (window.bkPid || '');
    if (!on || fbChecked === who) return; fbChecked = who;
    const fresh = (await myFeedback()).filter(f => f.reply && !f.seen);
    if (!fresh.length) return;
    const showIt = () => {
      if ($('am') || document.querySelector('.fb-bg')) return setTimeout(showIt, 4000); // wait for other popups to close
      const d = document.createElement('div'); d.className = 'am-bg'; d.id = 'am';
      d.innerHTML = `<div class="am" role="dialog" aria-modal="true" aria-labelledby="fbrh" style="max-height:90vh;overflow:auto"><button type="button" class="x" aria-label="Close">×</button>
        <h2 id="fbrh">We replied to you</h2><p>Thanks for helping make Hall of Chain better.</p>${fresh.slice(0, 5).map(fbCard).join('')}
        ${session ? '<p class="small" style="margin-top:10px">You can find these on your profile too.</p>' : ''}<button class="btn" type="button">Got it</button></div>`;
      document.body.appendChild(d);
      const done = () => { close(); sb.rpc('seen_feedback', { dev: window.bkPid || null, ids: fresh.map(f => f.id) }).then(() => {}, () => {}); };
      d.querySelectorAll('button').forEach(b => b.onclick = done);
    };
    showIt();
  }
  window.bkAccount = { init, page, gameDone, noRank, board, live, room, paid, buy, feedback };
})();
// pick up new versions of the site: when someone goes back to the home page and the site has been updated since they opened it, reload
(() => {
  let tag = null, last = 0;
  const etag = () => fetch('/', { method: 'HEAD', cache: 'no-store' }).then(r => r.headers.get('etag')).catch(() => null);
  etag().then(t => { tag = t; last = Date.now(); });
  addEventListener('hashchange', async () => {
    if (location.hash && location.hash !== '#') return;
    if (!tag || Date.now() - last < 60000) return;
    last = Date.now(); const t = await etag();
    if (t && t !== tag) location.reload();
  });
})();

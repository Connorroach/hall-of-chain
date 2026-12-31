// The site menu: every game one tap away from every page. Any <button data-menu> opens it. A new game or subject needs one line in the lists below.
(() => {
  const SPORTS = [['football','Football'],['basketball','Basketball'],['baseball','Baseball'],['hockey','Hockey'],['soccer','Soccer'],['golf','Golf']];
  const MORE = [['heroes','Superheroes'],['movies','Movies'],['music','Music'],['geo','Geography'],['animals','Animals']];
  const GAMES = [['/journeyman','Journeyman','Guess the player from their career path'],['/seven-straight','Seven Straight','Seven questions, no repeat answers'],['/same-athlete','Same Athlete','Name the same athlete as the computer'],
    ['/same-page','Same Page','Say the same word as the computer'],['/states','State Lines','Members only. Name a star from each state']];
  const day = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`; };
  const played = k => { try { return !!JSON.parse(localStorage.getItem(`bk5:daily:${k}:endless:${day()}`)).over; } catch (e) { return false; } };  // same key index.html saves today's chain under
  const path = () => location.pathname.replace(/\.html$/, '').replace(/^\/index$/, '/');
  const onHome = () => path() === '/' || !!document.body.dataset.sport;  // the sport pages (/nfl-trivia) run the homepage's game
  let box = null;
  function html(){
    const cur = on => on ? ' aria-current="page"' : '', h = onHome() ? location.hash : null;
    const subj = ([k, n]) => `<a href="/#${k}"${cur(h === '#' + k)}>${n}${played(k) ? '<small>Played today</small>' : ''}</a>`;
    return `<div class="smtop"><a href="/">Home</a><a href="/#me">My profile</a><button type="button" class="smx" aria-label="Close menu"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/></svg></button></div>
      <nav aria-label="All games"><h2>Daily chains: sports</h2><div class="smg">${SPORTS.map(subj).join('')}</div>
      <h2>Daily chains: everything else</h2><div class="smg">${MORE.map(subj).join('')}</div>
      <h2>More games</h2><div class="sml">${GAMES.map(([u, n, t]) => `<a href="${u}"${cur(path() === u)}><b>${n}</b><small>${t}</small></a>`).join('')}</div></nav>
      <div class="smf"><a href="/#credits">Credits</a><a href="/privacy">Privacy</a></div>`;
  }
  function open(){
    if (!box){
      box = document.createElement('dialog'); box.id = 'sitemenu'; box.className = 'notc'; box.setAttribute('aria-label', 'Menu'); document.body.append(box);
      box.addEventListener('click', e => {
        const a = e.target.closest('a');
        if (e.target === box || e.target.closest('.smx') || a) box.close();
        if (!a || e.metaKey || e.ctrlKey || e.shiftKey || !onHome()) return;
        // already inside the homepage's game: switch without reloading, also when the page picked is the one showing (a game in progress goes back to its first screen)
        const to = new URL(a.href); if (to.pathname !== '/') return;
        e.preventDefault();
        if (to.hash === location.hash) dispatchEvent(new HashChangeEvent('hashchange')); else location.hash = to.hash;
      });
    }
    box.innerHTML = html(); box.showModal(); box.scrollTop = 0;
  }
  document.addEventListener('click', e => { if (e.target.closest('[data-menu]')) open(); });
})();

// Sharp icons (2026-12-31): one set of vector icons for every page, in place of emoji in the interface.
// bkIco('trophy') gives an inline SVG that takes the text colour; bkEmo('🏆') gives the icon for an emoji, or the emoji itself when there is none.
// Shared texts (the copied results) keep their emoji on purpose: they are pasted into other apps.
(() => {
  const F = 'fill="currentColor" stroke="none"';
  const I = {
    trophy: '<path d="M7 4h10v4.5a5 5 0 0 1-10 0z"/><path d="M7 6H4.5v1a3.5 3.5 0 0 0 3 3.5M17 6h2.5v1a3.5 3.5 0 0 1-3 3.5M12 13.5V17M8.5 20.5h7M10 17h4"/>',
    bolt: `<path ${F} d="M13.5 2 4.5 13.5h6.5L9.5 22l10-12.5H13z"/>`,
    clapper: '<path d="M4 10.5h16V19a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 19z"/><path d="m3.6 7.4 14.5-3.9.8 3-14.5 3.9z"/><path d="m8 6.2 2.2 2.6M12.6 5l2.2 2.6"/>',
    note: '<path d="M9 18V5.5l11-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.6 2.5 4 5.6 4 9s-1.4 6.5-4 9c-2.6-2.5-4-5.6-4-9s1.4-6.5 4-9z"/>',
    paw: `<g ${F}><ellipse cx="12" cy="16.2" rx="4.8" ry="3.9"/><ellipse cx="5.3" cy="11" rx="2" ry="2.5"/><ellipse cx="9.2" cy="6.6" rx="2.05" ry="2.6"/><ellipse cx="14.8" cy="6.6" rx="2.05" ry="2.6"/><ellipse cx="18.7" cy="11" rx="2" ry="2.5"/></g>`,
    check: '<path d="m4.5 12.5 5 5L19.5 7"/>',
    x: '<path d="M6 6l12 12M18 6 6 18"/>',
    crown: `<path ${F} d="M3 8.5 7.5 12 12 5l4.5 7L21 8.5 19.4 18H4.6z"/><path d="M4.5 21h15"/>`,
    star: `<path ${F} d="m12 2.8 2.8 5.7 6.2.9-4.5 4.4 1.1 6.2L12 17l-5.6 3 1.1-6.2L3 9.4l6.2-.9z"/>`,
    star2: `<path ${F} d="m12 5.5 2 4.1 4.5.6-3.3 3.2.8 4.5-4-2.1-4 2.1.8-4.5-3.3-3.2 4.5-.6z"/><path d="M12 1.5v1.5M3 7l1.3.8M21 7l-1.3.8M5 20l1-1.2M19 20l-1-1.2"/>`,
    sparkle: `<path ${F} d="M10 2.5 11.9 8 17.5 10l-5.6 2L10 17.5 8.1 12 2.5 10 8.1 8z"/><path ${F} d="m18 14 .9 2.1L21 17l-2.1.9L18 20l-.9-2.1L15 17l2.1-.9z"/>`,
    link: '<path d="M10.2 13.8a4 4 0 0 0 5.6 0l3-3a4 4 0 0 0-5.6-5.6l-1.2 1.1"/><path d="M13.8 10.2a4 4 0 0 0-5.6 0l-3 3a4 4 0 0 0 5.6 5.6l1.2-1.1"/>',
    flame: '<path d="M12 21.5a6.2 6.2 0 0 0 6.2-6.2c0-4.6-4-6.8-4.7-12-2.4 1.8-3.6 4.6-3 7.4-1.3-.6-2.2-1.9-2.4-3.2-1.6 2-2.3 4.6-2.3 7.8a6.2 6.2 0 0 0 6.2 6.2z"/>',
    snow: '<path d="M12 2.5v19M3.8 7.25l16.4 9.5M20.2 7.25 3.8 16.75M9.3 4.3 12 7l2.7-2.7M9.3 19.7 12 17l2.7 2.7"/>',
    suncloud: '<path d="M8 2.5V4M2.5 8H4M4.1 4.1l1 1M11.9 4.1l-1 1"/><path d="M5.3 10.9a3.2 3.2 0 1 1 5.6-3.1"/><path d="M8.5 20.5h9a3.6 3.6 0 0 0 .3-7.2 5 5 0 0 0-9.6 1.2 3 3 0 0 0 .3 6z"/>',
    match: '<circle cx="9" cy="12" r="6"/><circle cx="15" cy="12" r="6"/><path d="M12 7.2v9.6"/>',
    ticket: '<path d="M3.5 6.5h17v3a2.5 2.5 0 0 0 0 5v3h-17v-3a2.5 2.5 0 0 0 0-5z"/><path d="M14.5 7.5v9" stroke-dasharray="1.6 2.4"/>',
    calendar: '<rect x="3.5" y="5" width="17" height="15.5" rx="2.2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    calcheck: '<rect x="3.5" y="5" width="17" height="15.5" rx="2.2"/><path d="M3.5 10h17M8 3v4M16 3v4M9 15.2l2 2 4-4"/>',
    caldots: `<rect x="3.5" y="5" width="17" height="15.5" rx="2.2"/><path d="M3.5 10h17M8 3v4M16 3v4"/><g ${F}><circle cx="8" cy="14" r="1.2"/><circle cx="12" cy="14" r="1.2"/><circle cx="16" cy="14" r="1.2"/><circle cx="8" cy="17.5" r="1.2"/><circle cx="12" cy="17.5" r="1.2"/></g>`,
    medal: `<path d="M8.5 2.5 11 8.5M15.5 2.5 13 8.5"/><circle cx="12" cy="14.5" r="6"/><path ${F} d="m12 11.2 1 2.1 2.3.3-1.7 1.6.4 2.3-2-1.1-2 1.1.4-2.3-1.7-1.6 2.3-.3z"/>`,
    dumbbell: '<path d="M6.5 6.5v11M17.5 6.5v11M3.5 9.5v5M20.5 9.5v5M6.5 12h11"/>',
    target: `<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle ${F} cx="12" cy="12" r="1.6"/>`,
    gem: '<path d="M6.5 4h11l3.5 5-9 11.5L3 9z"/><path d="M3 9h18M9.5 4 12 9l2.5-5M8 9l4 11.5L16 9"/>',
    search: '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8"/>',
    deep: `<circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8"/><path ${F} d="m10.5 6.8 1.1 2.3 2.5.4-1.8 1.7.4 2.5-2.2-1.2-2.2 1.2.4-2.5-1.8-1.7 2.5-.4z"/>`,
    fast: '<path d="M4 6l7 6-7 6M13 6l7 6-7 6"/>',
    rocket: '<path d="M12.5 15.5 8.5 11.5C10 6.5 13.5 3.8 20.5 3.5c-.3 7-3 10.5-8 12z"/><circle cx="15.5" cy="8.5" r="1.7"/><path d="M8.5 11.5H5l2.5-3.5H11M12.5 15.5V19l3.5-2.5V13M6.5 17.5c-1 1-1.5 3-1.5 3s2-.5 3-1.5"/>',
    coins: '<ellipse cx="12" cy="6.5" rx="7" ry="3"/><path d="M5 6.5v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5M5 11.5v5c0 1.7 3.1 3 7 3s7-1.3 7-3v-5"/>',
    laurel: `<path d="M8.5 20.5C4.5 18 3 14 3.8 9M15.5 20.5c4-2.5 5.5-6.5 4.7-11.5"/><g ${F}><ellipse cx="4.2" cy="8" rx="1.3" ry="2.4" transform="rotate(-20 4.2 8)"/><ellipse cx="4.6" cy="12.6" rx="1.3" ry="2.4" transform="rotate(-50 4.6 12.6)"/><ellipse cx="6.7" cy="16.6" rx="1.3" ry="2.4" transform="rotate(-70 6.7 16.6)"/><ellipse cx="19.8" cy="8" rx="1.3" ry="2.4" transform="rotate(20 19.8 8)"/><ellipse cx="19.4" cy="12.6" rx="1.3" ry="2.4" transform="rotate(50 19.4 12.6)"/><ellipse cx="17.3" cy="16.6" rx="1.3" ry="2.4" transform="rotate(70 17.3 16.6)"/><path d="m12 6.5 1.4 2.9 3.1.4-2.3 2.2.6 3.1-2.8-1.5-2.8 1.5.6-3.1-2.3-2.2 3.1-.4z"/></g>`,
    sprout: '<path d="M12 21v-8.5"/><path d="M12 12.5C12 8 9 5.5 4.5 5.5c0 4.5 3 7 7.5 7zM12 14.5c0-4 2.6-6.5 7.5-6.5 0 4-2.6 6.5-7.5 6.5z"/>',
    repeat: '<path d="m17 2.5 3 3-3 3"/><path d="M4 11V9.5a4 4 0 0 1 4-4h12M7 21.5l-3-3 3-3"/><path d="M20 13v1.5a4 4 0 0 1-4 4H4"/>',
    orbit: `<circle cx="12" cy="12" r="3.2"/><ellipse cx="12" cy="12" rx="10" ry="4.3" transform="rotate(-25 12 12)"/><circle ${F} cx="19.5" cy="6.8" r="1.4"/>`,
    chart: '<path d="M3.5 20.5h17"/><path d="m4.5 16 5-5 3.5 3.5 6.5-7"/><path d="M15 7.5h4.5V12"/>',
    bricks: '<rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="M3 9.7h18M3 14.3h18M9 5v4.7M15 5v4.7M12 9.7v4.6M8 14.3V19M16 14.3V19"/>',
    bars: '<path d="M4 20.5h16M7 17v-5M12 17V6M17 17V9"/>',
    top: '<path d="M5 3.5h14M12 21V8M6.5 13.5 12 8l5.5 5.5"/>',
    home: `<path ${F} d="M12 3 2 11.5h3V21h5.5v-6h3v6H19v-9.5h3z"/>`,
    lock: '<rect x="4.5" y="10.5" width="15" height="10.5" rx="2.2"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/>',
    map: '<path d="m3 6.5 6-2.5 6 2.5 6-2.5v13.5l-6 2.5-6-2.5-6 2.5z"/><path d="M9 4v13.5M15 6.5V20"/>',
  };
  const tint = {'🥇':'#f5c22b','🥈':'#c9d3dc','🥉':'#d88a4a','🟨':'#ffd23f','🟧':'#ff8a1f','🟥':'#ff4d4d','🟩':'#38d27a'};
  const EMO = {'🏆':'trophy','🦸':'bolt','🎬':'clapper','🎵':'note','🌍':'globe','🐾':'paw','✓':'check','✔':'check','✅':'check','✕':'x','✗':'x','❌':'x','👑':'crown','⭐':'star','🌟':'star2','🧹':'sparkle','🔗':'link',
    '🔥':'flame','🧊':'snow','🌤':'suncloud','🤝':'match','🎟':'ticket','📅':'calendar','🗓':'calcheck','📆':'caldots','🎖':'medal','🏅':'medal','🥇':'medal','🥈':'medal','🥉':'medal','💪':'dumbbell','🎯':'target',
    '💯':'gem','🔎':'search','🕵':'deep','🏃':'fast','🚀':'rocket','💰':'coins','🎳':'laurel','🌱':'sprout','⚡':'bolt','🔁':'repeat','🌌':'orbit','📈':'chart','🧱':'bricks','📊':'bars','🔝':'top','🟨':'link','🟧':'link','🟥':'link','🟩':'link','🗺':'map'};
  const ico = (name, cls = '') => I[name] ? `<svg class="hico${cls ? ' ' + cls : ''}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${I[name]}</svg>` : '';
  const emo = (e, cls = '') => { const k = String(e).replace(/[\uFE0F\u200D]/g, ''), n = EMO[k]; if (!n) return e; const s = ico(n, cls); return tint[k] ? s.replace('<svg ', `<svg style="color:${tint[k]}" `) : s; };
  window.bkIco = ico; window.bkEmo = emo;
})();

// Motion (2026-12-31): a wrong answer shakes its message and a right one pops, in every game, by watching the message line each game already has.
(() => {
  if (!window.MutationObserver || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const SEL = '#msg, .msg';
  const kick = el => { const bad = el.classList.contains('bad'), good = el.classList.contains('good') || el.classList.contains('ok');
    if (!bad && !good) return; const c = bad ? 'hoc-shake' : 'hoc-pop'; el.classList.remove('hoc-shake', 'hoc-pop'); void el.offsetWidth; el.classList.add(c); };
  const seen = new WeakMap();
  new MutationObserver(ms => { for (const m of ms){ const el = m.target.nodeType === 1 ? m.target : m.target.parentElement; const t = el && el.closest && el.closest(SEL); if (!t || !t.textContent.trim()) continue;
      const k = t.className.replace(/\s*hoc-(shake|pop)/g, '') + '|' + t.textContent; if (seen.get(t) === k) continue; seen.set(t, k); kick(t); } })
    .observe(document.documentElement, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['class']});
})();

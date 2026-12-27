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

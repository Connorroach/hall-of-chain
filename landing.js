// Runs the real game on a sport page (nfl-trivia.html and friends). The game itself stays in index.html: this reads it from
// the homepage and starts it on this page's sport, so a change to index.html shows up here without rebuilding anything.
(() => {
  const sport = document.body.dataset.sport, own = '#' + sport;
  history.replaceState(null, '', location.pathname + location.search + own);
  // every other tab, page or sport lives on the homepage
  addEventListener('hashchange', e => {
    if (location.hash === own) return;
    e.stopImmediatePropagation();
    location.replace('/' + location.hash);
  });
  const fail = () => { document.getElementById('main').innerHTML = `<div class="loading"><p>The game didn’t load here.</p><p><a class="btn" href="/${own}">Play on the homepage</a></p></div>`; };
  (async () => {
    const res = await fetch('/');
    if (!res.ok) throw new Error('homepage ' + res.status);
    const doc = new DOMParser().parseFromString(await res.text(), 'text/html');
    const main = doc.getElementById('main'), scripts = [...doc.body.querySelectorAll('script')];
    if (!main || !scripts.length) throw new Error('homepage layout changed');
    const sheets = [...doc.head.querySelectorAll('link[rel=stylesheet][href]')].map(l => new Promise(done => { const n = document.createElement('link'); n.rel = 'stylesheet'; n.href = l.getAttribute('href'); n.onload = n.onerror = done; document.head.append(n); }));
    doc.head.querySelectorAll('style').forEach(s => document.head.append(document.adoptNode(s)));
    const top = document.getElementById('landtop'), before = [];
    for (let el = doc.body.firstElementChild; el && el !== main; el = el.nextElementSibling) before.push(el);
    top.replaceWith(...before.map(el => document.adoptNode(el)));
    // the sport's fonts, so the first screen doesn't jump when they arrive (never waits longer than 1.5 seconds)
    const face = getComputedStyle(document.body).getPropertyValue('--hfont').split(',')[0];
    const fonts = Promise.race([new Promise(r => setTimeout(r, 1500)), Promise.all(sheets).then(() => Promise.all(['400 16px Inter', '800 16px Inter', '400 40px ' + face].map(f => document.fonts.load(f)))).catch(() => {})]);
    // files first, in order, then the game script
    await Promise.all(scripts.filter(s => s.getAttribute('src')).map(s => new Promise(done => {
      const n = document.createElement('script'); n.async = false; if (s.integrity) { n.integrity = s.integrity; n.crossOrigin = 'anonymous'; } n.src = s.getAttribute('src'); n.onload = n.onerror = done; document.body.append(n); })));
    await fonts;
    scripts.filter(s => !s.getAttribute('src')).forEach(s => { const n = document.createElement('script'); n.textContent = s.textContent; document.body.append(n); });
  })().catch(e => { console.error(e); fail(); });
})();

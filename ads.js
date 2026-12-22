// Ads: one tall box on each side of wide desktop screens, and one box at the very bottom of the page.
// Off until config.js has the AdSense ids (ads.client plus a slot id). Add ?ads=preview to any chain game address to see
// labelled placeholder boxes instead; nothing is loaded from Google then.
// Rules this file keeps:
// - never during a round, in multiplayer, or on the profile, credits, loading and "come back tomorrow" pages
// - members ($5 unlock) see none, unless ads.members is true. Nothing loads until we know who is signed in.
// - the side boxes scroll away with the page: AdSense allows only one sticky ad at a time, so they must not be made sticky
// - every box has a fixed size, so the page never jumps when an ad arrives
// - automated browsers (the social reel recorder, answer checks) never load ads
(() => {
  const C = (window.BK_CONFIG || {}).ads || {}, main = document.getElementById('main');
  const preview = new URLSearchParams(location.search).get('ads') === 'preview';
  const live = /^ca-pub-\d{16}$/.test(C.client || '') && !navigator.webdriver;
  if (!main || !(preview || live)) return;
  const slotOf = k => /^\d+$/.test(C[k] || '') ? C[k] : '';

  const css = document.createElement('style');
  css.textContent = `.adbox{display:none;color:#c9d1cb;font:600 11px/16px Inter,system-ui,sans-serif;text-align:center}
.adbox>span{display:inline-block;padding:0 6px;border-radius:4px;background:#0d120e}
.adbox .adin{overflow:hidden;margin:4px auto 0}
.adbox .adph{display:flex;align-items:center;justify-content:center;width:100%;height:100%;box-sizing:border-box;border:2px dashed rgba(255,255,255,.4);border-radius:8px;background:rgba(0,0,0,.35);color:#fff;font-size:14px}
.adside{position:absolute;width:160px}.adside .adin{width:160px;height:600px}
.adside.l{left:calc(50% - 684px)}.adside.r{left:calc(50% + 524px)}
.adbot{padding:14px 0 22px;background:#0d120e;border-top:1px solid rgba(255,255,255,.12)}.adbot .adin{width:320px;height:100px;max-width:100%}
@media(min-width:760px){.adbot .adin{width:728px;height:90px}}
@media(min-width:1400px){body.ads-on .adside{display:block}}
body.ads-on .adbot{display:block}
body.ads-on #main{min-height:calc(100vh - 220px)}
.adbox.adnone{display:none!important}`;
  document.head.append(css);

  const make = (cls, key) => {
    const el = document.createElement('div'); el.className = 'adbox ' + cls;
    el.innerHTML = '<span>Advertisement</span><div class="adin"></div>';
    if (!preview && !slotOf(key)) el.classList.add('adnone');
    return { el, key, filled: false };
  };
  const sides = [make('adside l', 'side'), make('adside r', 'side')], bottom = make('adbot', 'bottom'), all = [...sides, bottom];
  document.body.append(...sides.map(s => s.el));
  (document.querySelector('.land') || main).after(bottom.el); // sport pages: below their article

  let script = null;
  const load = () => script || (script = (() => {
    const s = document.createElement('script'); s.async = true; s.crossOrigin = 'anonymous';
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + C.client;
    s.onerror = () => all.forEach(a => a.el.classList.add('adnone')); // blocked: no empty boxes
    document.head.append(s); return s;
  })());
  function fill(a) {
    const box = a.el.querySelector('.adin');
    if (a.filled || !box.offsetWidth) return; // not showing at this screen size
    a.filled = true;
    if (preview) { box.innerHTML = `<div class="adph">Ad ${box.offsetWidth} × ${box.offsetHeight}</div>`; return; }
    load();
    const ins = document.createElement('ins'); ins.className = 'adsbygoogle';
    ins.style.cssText = `display:inline-block;width:${box.offsetWidth}px;height:${box.offsetHeight}px`;
    ins.dataset.adClient = C.client; ins.dataset.adSlot = slotOf(a.key);
    new MutationObserver(() => { if (ins.dataset.adStatus === 'unfilled') a.el.classList.add('adnone'); }).observe(ins, { attributes: true });
    box.append(ins);
    try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
  }

  // true: no ads for this person, false: ads are fine, null: not known yet
  const member = () => preview || C.members === true ? false : window.bkAccount && window.bkAccount.adFree ? window.bkAccount.adFree() : null;
  const goodPage = () => !/^#(me|credits)$/.test(location.hash) && !main.querySelector('#clock') &&
    !!main.querySelector('.welcome,.sports,.mgrid,.result,.board.intro:not(.mp):not(.locked-pg)');
  function update() {
    const show = goodPage() && member() === false;
    document.body.classList.toggle('ads-on', show);
    if (!show) return;
    const top = main.offsetTop + 20;
    sides.forEach(s => { s.el.style.top = top + 'px'; });
    all.forEach(fill);
  }
  new MutationObserver(update).observe(main, { childList: true });
  addEventListener('bk-account', update);
  addEventListener('resize', update);
  update();
})();

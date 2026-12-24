// Christmas look (Connor 2026-12-24): string lights, snow and a Santa hat on every page until Sunday Dec 27, 2026 at midnight (the visitor's own time),
// then it switches itself off. Nothing else depends on it, so after that this file and its <script> tags can be deleted.
(() => {
  const END = new Date(2026, 11, 28), left = END - Date.now(), root = document.documentElement;
  if (left <= 0) return;
  const svg = s => `url("data:image/svg+xml,${encodeURIComponent(s)}")`;
  const BULBS = [[16, 8.1, '#ff4b4b'], [40, 11, '#ffcf3f'], [64, 8.1, '#3ddc84'], [96, 8.1, '#ff4b4b'], [120, 11, '#5bb8ff'], [144, 8.1, '#ffcf3f']];
  const strip = inner => svg(`<svg xmlns="http://www.w3.org/2000/svg" width="160" height="34">${inner}</svg>`);
  const wire = strip(`<path d="M0 3Q40 19 80 3Q120 19 160 3" fill="none" stroke="#0c3d26" stroke-width="2.5"/>` + BULBS.map(([x, y, c]) => `<rect x="${x-2.5}" y="${y-1}" width="5" height="5" rx="1" fill="#0c3d26"/><ellipse cx="${x}" cy="${y+9}" rx="4.6" ry="6.4" fill="${c}"/><ellipse cx="${x-1.5}" cy="${y+7}" rx="1.2" ry="2.2" fill="#fff" opacity=".7"/>`).join(''));
  const glow = odd => strip(`<defs>${BULBS.map(([, , c], i) => `<radialGradient id="g${i}"><stop offset="0" stop-color="${c}" stop-opacity=".85"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`).join('')}</defs>` + BULBS.map(([x, y], i) => i % 2 === odd ? `<circle cx="${x}" cy="${y+9}" r="14" fill="url(#g${i})"/>` : '').join(''));
  // snow lying along the top edge of a card
  const cap = svg('<svg xmlns="http://www.w3.org/2000/svg" width="120" height="18"><path d="M0 0H120V7C114 7 113 12 107 12S99 8 93 8 85 17 77 17 69 9 62 9 54 13 47 13 40 7 33 7 25 15 17 15 8 7 0 7Z" fill="#c9dcea"/><path d="M0 0H120V5C114 5 113 10 107 10S99 6 93 6 85 15 77 15 69 7 62 7 54 11 47 11 40 5 33 5 25 13 17 13 8 5 0 5Z" fill="#fff"/></svg>');
  const tree = (x, y, s, c) => `<g transform="translate(${x} ${y}) scale(${s})"><path d="M0-100L26-58H14L38-24H20L48 14H-48L-20-24H-38L-14-58H-26Z" fill="${c}"/><path d="M0-100L13-79Q6-74 0-80-6-74-13-79ZM-24-27-14-41Q0-31 14-41L24-27Q12-18 0-26-12-18-24-27Z" fill="#fff" opacity=".85"/></g>`;
  const woods = svg(`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260">${tree(70,215,1.5,'#1a5a3c')}${tree(170,225,1,'#226b49')}${tree(265,232,.7,'#1a5a3c')}${tree(1130,215,1.5,'#1a5a3c')}${tree(1030,225,1,'#226b49')}${tree(935,232,.7,'#1a5a3c')}</svg>`);
  const css = document.createElement('style');
  css.textContent = `
html.xmas header.top{border-bottom-color:#0c3d26}
html.xmas:not(.xsub) main{position:relative}
html.xmas:not(.xsub) main::before,html.xmas:not(.xsub) main::after,html.xsub body::before,html.xsub body::after{content:"";position:absolute;left:0;right:0;top:0;height:34px;pointer-events:none;background-repeat:repeat-x;background-position:50% 0}
html.xsub body{position:relative;padding-top:26px}
html.xmas:not(.xsub) main::before,html.xsub body::before{background-image:${wire}}
html.xmas:not(.xsub) main::after,html.xsub body::after{background-image:${glow(0)},${glow(1)};animation:xtw 2.4s ease-in-out infinite alternate}
@keyframes xtw{0%{opacity:.35}100%{opacity:1}}
html.xmas main>.wrap,html.xmas .home>.wrap,html.xsub .wrap{position:relative;z-index:1}
html.xmas:not(.xsub) main{padding-top:14px}
html.xmas body[data-s=home]{--acc:#d8323c;--bg:#0a1f17}
html.xmas .home{background:radial-gradient(900px 420px at 50% -60px,#1d5a3f,transparent),linear-gradient(#0f3324,#0a1f17 620px)}
html.xmas .welcome{background:${woods} 50% 6px/1200px 260px no-repeat,radial-gradient(900px 420px at 50% -60px,#1d5a3f,transparent),linear-gradient(#0f3324,#0a1f17 620px)}
html.xmas .morel,html.xmas .slpromo{background:linear-gradient(100deg,#123d2a,#5a1218);border-color:#d8323c}html.xmas .morel i,html.xmas .slpromo i{color:#ffd23f}
html.xmas .wcat,html.xmas .morel,html.xmas .board,html.xmas .mcard,html.xmas .slpromo,html.xmas .side{position:relative}
html.xmas .wcat::after,html.xmas .sports .tile::after,html.xmas .mcard::after,html.xmas .morel::after,html.xmas .slpromo::after,html.xmas main>.wrap>.board::after,html.xmas .game>.board::after{content:"";position:absolute;left:0;right:0;top:-1px;height:18px;border-radius:16px 16px 0 0;background:${cap} 0 0/120px 18px repeat-x;pointer-events:none;filter:drop-shadow(0 2px 2px rgba(0,0,0,.25))}
html.xmas main>.wrap>.board,html.xmas .game>.board{padding-top:calc(clamp(16px,3vw,28px) + 12px)}
body[data-s=hockey] main>.wrap>.board::after,body[data-s=hockey] .game>.board::after{filter:drop-shadow(0 2px 2px rgba(15,31,46,.35))}
.xhat{display:inline}html.xmas .logo svg,html.xmas .wmark,html.xmas .hero .mark{overflow:visible}
.xban{display:flex;align-items:center;justify-content:center;gap:14px;margin:0 auto 6px;max-width:640px;padding:12px 18px;border-radius:14px;background:repeating-linear-gradient(135deg,#c4242e 0 18px,#b01c26 18px 36px);border:2px solid #ffd23f;color:#fff;text-align:left;box-shadow:0 10px 24px rgba(0,0,0,.35)}
.xban svg{flex:none;width:40px;height:40px}.xban b{display:block;font:400 26px/1 'Bebas Neue',Impact,sans-serif;letter-spacing:.05em}.xban span{font-size:14px;font-weight:600;line-height:1.35}
#xsnow{position:fixed;inset:0;width:100%;height:100%;z-index:0;pointer-events:none}
@media(max-width:760px){html.xmas .welcome{background-size:760px 165px,auto,auto}html.xmas .wcat .wtx{padding-top:14px}.xban{padding:9px 14px}.xban b{font-size:22px}.xban span{font-size:13px}.xban svg{width:32px;height:32px}}
@media(prefers-reduced-motion:reduce){html.xmas:not(.xsub) main::after,html.xsub body::after{animation:none}}`;
  document.head.append(css);
  root.classList.add('xmas');
  if (!document.querySelector('header.top')) root.classList.add('xsub');
  // Santa hat on the logo: drawn into the shared mark, so it shows wherever the logo does. Hidden without this stylesheet (social cards copy the mark).
  const mark = document.getElementById('hocmark');
  if (mark){ mark.setAttribute('overflow', 'visible');
    mark.insertAdjacentHTML('beforeend', '<g class="xhat" display="none" transform="rotate(-16 20 8)"><path d="M3 9C6-9 20-19 33-15 41-13 47-5 48 3 42-3 38-4 35-3L38 9Z" fill="#d8232f"/><path d="M35-3L38 9H30C31 3 30-3 26-8 30-8 33-6 35-3Z" fill="#a8141f"/><rect x="0" y="6" width="42" height="9" rx="4.5" fill="#fff"/><circle cx="48.5" cy="5" r="5.5" fill="#fff"/></g>'); }
  const day = () => { const d = new Date(); return d.getMonth() === 11 ? d.getDate() : 0; };
  const GIFT = '<svg viewBox="0 0 40 40" aria-hidden="true"><rect x="4" y="17" width="32" height="20" rx="2" fill="#0f7a47"/><rect x="2" y="11" width="36" height="8" rx="2" fill="#159a5a"/><path d="M17 11h6v26h-6z" fill="#ffd23f"/><path d="M20 11C14 11 8 8 11 4s8 1 9 7c1-6 6-11 9-7s-3 7-9 7z" fill="none" stroke="#ffd23f" stroke-width="3"/></svg>';
  window.bkXmas = { banner: () => {
    if (Date.now() >= END) return '';
    const [t, s] = day() <= 24 ? ['Merry Christmas Eve!', 'Tomorrow only: everything is free! Unlimited games in every subject, plus State Lines. No account needed.']
      : day() === 25 ? ['Merry Christmas!', 'Everything is free today: play Unlimited in every subject, and State Lines too.'] : ['Happy Holidays!', 'Thanks for playing Hall of Chain. New puzzles every night at midnight.'];
    return `<section class="xban" aria-label="Christmas">${GIFT}<div><b>${t}</b><span>${s}</span></div></section>`; } };
  // the lights hang from the top of the page and scroll away with it, so they never cover a question on a phone
  // snow falls behind the cards, never over a question or the answer box
  let cv = null, raf = 0;
  if (!matchMedia('(prefers-reduced-motion:reduce)').matches){
    cv = document.createElement('canvas'); cv.id = 'xsnow'; cv.setAttribute('aria-hidden', 'true'); document.body.append(cv);
    const x = cv.getContext('2d'); let W, H, F = [], last = 0;
    const flake = y => ({ x: Math.random()*W, y, r: 1.2 + Math.random()*2.6, v: 18 + Math.random()*34, s: Math.random()*6.3 });
    const size = () => { const w = innerWidth, h = innerHeight, d = Math.min(2, devicePixelRatio || 1); if (w === W && Math.abs(h - H) < 120) return;  // phones resize as the address bar hides
      W = w; H = h; cv.width = W*d; cv.height = H*d; x.setTransform(d, 0, 0, d, 0, 0); F = Array.from({length: Math.round(Math.min(110, W*H/9000) * (root.classList.contains('xsub') ? .5 : 1))}, () => flake(Math.random()*H)); };
    const draw = t => { raf = requestAnimationFrame(draw); if (t - last < 32) return; const dt = Math.min(.1, (t - last)/1000); last = t;
      x.clearRect(0, 0, W, H); x.fillStyle = document.body.dataset.s === 'hockey' ? 'rgba(120,165,200,.75)' : 'rgba(255,255,255,.8)'; x.beginPath();
      for (const f of F){ f.y += f.v*dt; f.s += dt; if (f.y > H + 5) Object.assign(f, flake(-5)); const px = f.x + Math.sin(f.s)*12; x.moveTo(px + f.r, f.y); x.arc(px, f.y, f.r, 0, 6.3); } x.fill(); };
    size(); addEventListener('resize', size); raf = requestAnimationFrame(draw);
  }
  setTimeout(() => { root.classList.remove('xmas', 'xsub'); css.remove(); cancelAnimationFrame(raf); if (cv) cv.remove(); document.querySelectorAll('.xban,.xhat').forEach(e => e.remove()); }, left);
})();

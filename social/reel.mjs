// Renders a ~14s 1080x1920 spoiler-free reel for one daily (frame-stepped, then ffmpeg).
// The video carries a silent audio track; the trending song is attached on Instagram at publish time.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const FPS = 30, DUR = 14;
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const FONTS = '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Bebas+Neue&family=Saira+Condensed:wght@700;800&family=Bungee&family=Roboto+Slab:wght@800&family=Barlow+Condensed:wght@700&display=swap" rel="stylesheet">';

// o: {t theme, logo, pill, hook:[line1,line2], kicker, headline(html), chipsTitle, chips[], stat(html), endTop, endUrl, map(svg|null)}
function html(o) {
  const t = o.t;
  return `<!DOCTYPE html><html><head><meta charset="utf-8">${FONTS}<style>
  *{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden}
  body{background:radial-gradient(120% 80% at 50% 0%,${t.bg} 0%,${t.panel} 70%);font-family:Inter,sans-serif;color:${t.ink};position:relative}
  .s{position:absolute;inset:0;padding:150px 90px;display:flex;flex-direction:column;justify-content:center;opacity:0}
  .brand{display:flex;align-items:center;gap:20px;font:400 104px/1 'Bebas Neue',sans-serif;letter-spacing:1px;justify-content:center}
  .brand svg{width:140px;height:140px}.brand i{font:800 28px/1 Inter;font-style:normal;background:${t.ink};color:${t.panel};border-radius:999px;padding:8px 14px;margin:0 4px;position:relative;top:-6px}
  .g{background:linear-gradient(135deg,#fff6c2,#f2b705 55%,#a86b00);-webkit-background-clip:text;color:transparent}
  .pill{align-self:center;font:800 54px/1 Inter;padding:24px 44px;border-radius:999px;background:${t.acc};color:#fff;letter-spacing:.5px;margin-top:70px}
  .hook{text-align:center;font:800 ${t.h1 ? 140 : 190}px/1.02 ${t.font},Impact,sans-serif;margin-top:80px}
  .hook div{display:block}.hook .b{color:${t.acc}}
  .k{font:700 64px/1.2 Inter;opacity:.8;text-align:center}
  h1{margin:30px 0 0;text-align:center;font:800 ${t.h1 ? 104 : 156}px/1.06 ${t.font},Impact,sans-serif}
  h1 em{font-style:normal;color:${t.acc};display:inline-block}
  .clock{margin:110px auto 0;width:360px;height:360px;position:relative}
  .clock svg{width:100%;height:100%;transform:rotate(-90deg)}
  .clock b{position:absolute;inset:0;display:grid;place-items:center;font:800 150px/1 Inter;color:${t.ink}}
  .chips{display:flex;flex-wrap:wrap;gap:26px;justify-content:center;margin-top:60px}
  .chip{font:800 64px/1 Inter;padding:32px 44px;border-radius:24px;background:${t.card || 'rgba(255,255,255,.08)'};border:4px solid ${t.acc};opacity:0}
  .stat{margin-top:110px;text-align:center;font:800 72px/1.3 Inter}.stat b{color:${t.acc}}
  .url{margin:80px auto 0;font:800 ${o.endUrl.length > 22 ? 60 : 70}px/1 Inter;background:linear-gradient(135deg,#fff6c2,#f2b705 55%,#a86b00);color:#16140f;padding:34px 56px;border-radius:999px}
  .small{margin-top:44px;text-align:center;font:600 56px/1.3 Inter;opacity:.8}
  .map{margin:60px auto 0;width:900px}.map svg{width:100%;height:auto}
  .map path{fill:${t.acc2}!important;opacity:.9;stroke:${t.panel};stroke-width:.6}
  .end{background:#0d120e;color:#fff;justify-content:flex-start;padding-top:330px;align-items:center}
  .end .glow{position:absolute;left:50%;top:560px;width:900px;height:900px;margin:-450px 0 0 -450px;border-radius:50%;background:radial-gradient(circle,rgba(242,184,40,.38),rgba(242,184,40,0) 65%)}
  .badge{position:relative;width:330px;height:330px;border-radius:50%;background:#0b0b09;display:grid;place-items:center;box-shadow:0 0 60px rgba(242,184,40,.35)}
  .badge svg{width:250px;height:250px}
  .ewm{position:relative;margin-top:60px;display:flex;align-items:center;gap:22px;font:800 150px/1 'Saira Condensed',sans-serif}
  .ewm i{font:800 52px/1 'Saira Condensed';font-style:normal;background:#f2b828;color:#16140f;border-radius:14px;padding:6px 14px}
  .etop{position:relative;margin-top:60px;text-align:center;font:800 ${o.endTop.length > 26 ? 78 : 92}px/1.05 'Saira Condensed',sans-serif}
  .esub{position:relative;margin-top:26px;text-align:center;font:700 50px/1.2 'Saira Condensed',sans-serif;color:#ff7a1a}
  .end .url{position:relative;margin-top:70px}.end .small{position:relative;color:#c8c8be;opacity:1}
  .em{font-size:240px;text-align:center;line-height:1}
  </style></head><body>
  <div class="s" id="s1">
    <div class="brand">${o.logo}<span>Hall</span><i>OF</i><span class="g">Chain</span></div>
    <div class="hook"><div id="h1a">${esc(o.hook[0])}</div><div class="b" id="h1b">${esc(o.hook[1])}</div></div>
    <div class="pill" id="pill">${esc(o.pill)}</div>
  </div>
  <div class="s" id="s2">
    <div class="k">${esc(o.kicker)}</div>
    <h1>${o.headline}</h1>
    ${o.map ? `<div class="map" id="map">${o.map}</div>` : `<div class="clock"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="none" stroke="rgba(127,127,127,.3)" stroke-width="8"/><circle id="ring" cx="50" cy="50" r="44" fill="none" stroke="${t.acc}" stroke-width="8" stroke-linecap="round" stroke-dasharray="276.5" stroke-dashoffset="0"/></svg><b id="num">20</b></div>`}
  </div>
  <div class="s" id="s3">
    <div class="k">${esc(o.chipsTitle)}</div>
    <div class="chips">${o.chips.map((c, i) => `<div class="chip" id="c${i}">${esc(c)}</div>`).join('')}</div>
    <div class="stat" id="stat">${o.stat}</div>
  </div>
  <div class="s end" id="s4">
    <div class="glow"></div>
    <div class="badge">${o.logo}</div>
    <div class="ewm"><span>Hall</span><i>OF</i><span class="g">Chain</span></div>
    <div class="etop">${esc(o.endTop)}</div>
    <div class="esub">${esc(o.endSub || 'New puzzle daily · NFL · NBA · MLB · NHL')}</div>
    <div class="url">${esc(o.endUrl)}</div>
    <div class="small">Free to play · Link in bio</div>
  </div>
  <script>
  const $=id=>document.getElementById(id);
  const cl=x=>Math.max(0,Math.min(1,x)), eo=x=>1-Math.pow(1-cl(x),3), back=x=>{x=cl(x);const c=1.7;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
  const win=(t,a,b,f=.35)=>Math.min(eo((t-a)/f), 1-eo((t-(b-f))/f));
  window.setT=t=>{
    const S=[['s1',0,2.8],['s2',2.8,8.4],['s3',8.4,11.4],['s4',11.4,99]];
    if(t>=99){for(const [id] of S)$(id).style.opacity=id==='s4'?1:0;$('s4').style.transform='none';return}
    for(const [id,a,b] of S){const v=win(t,a,b);$(id).style.opacity=v;$(id).style.transform='scale('+(0.94+0.06*v)+')'}
    $('h1a').style.transform='translateY('+(1-eo((t-.15)/.5))*120+'px)';$('h1a').style.opacity=eo((t-.15)/.5);
    $('h1b').style.transform='scale('+(0.6+0.4*back((t-.55)/.5))+')';$('h1b').style.opacity=eo((t-.55)/.3);
    $('pill').style.transform='scale('+back((t-1.1)/.45)+')';
    const em=document.querySelector('h1 em'); if(em){em.style.transform='scale('+(0.5+0.5*back((t-3.4)/.5))+')';em.style.opacity=eo((t-3.4)/.3)}
    if($('ring')){const c=Math.max(0,t-4.2), left=Math.max(0,20-c*1.6);$('ring').setAttribute('stroke-dashoffset',276.5*(1-left/20));$('num').textContent=Math.ceil(left)}
    if($('map')){$('map').style.filter='drop-shadow(0 0 '+(20+18*Math.sin(t*4))+'px ${t.acc})'}
    document.querySelectorAll('.chip').forEach((c,i)=>{const a=8.7+i*.35;c.style.opacity=eo((t-a)/.25);c.style.transform='translateY('+(1-back((t-a)/.4))*60+'px)'});
    $('stat').style.opacity=eo((t-10)/.4);
  };
  setT(0);
  </script></body></html>`;
}

export async function makeReel(browser, o, outFile) {
  const dir = outFile + '.frames';
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.setContent(html(o), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  const n = FPS * DUR;
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.setT(t), i / FPS);
    await page.screenshot({ path: path.join(dir, `${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 90 });
  }
  await page.evaluate(() => window.setT(99));
  await page.screenshot({ path: outFile.replace(/\.mp4$/, '-cover.jpg'), type: 'jpeg', quality: 92 });
  await page.close();
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, '%04d.jpg'),
    '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=44100',
    '-shortest', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(FPS),
    '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', outFile]);
  fs.rmSync(dir, { recursive: true, force: true });
  return outFile;
}

// Just the end card: a cover image plus a short still clip to append to gameplay reels.
export async function makeEndCard(browser, o, coverFile, clipFile, secs = 3) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const t = o.t || { bg: '#101611', panel: '#151d17', acc: '#ff6a13', acc2: '#ffd23f', ink: '#f3f6f2', font: "'Bebas Neue'", em: '' };
  await page.setContent(html({ pill: '', hook: ['', ''], kicker: '', headline: '', chipsTitle: '', chips: [], stat: '', ...o, t }), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => window.setT(99));
  await page.screenshot({ path: coverFile, type: 'jpeg', quality: 92 });
  await page.close();
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-loop', '1', '-framerate', String(FPS), '-i', coverFile, '-t', String(secs),
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(FPS), clipFile]);
  return { coverFile, clipFile };
}

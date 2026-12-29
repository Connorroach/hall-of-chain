// The daily streak box shown when a game ends, for everyone, signed in or not (Connor 2026-12-29).
// One streak for the whole site: a day counts when any daily puzzle is finished (a chain, a Journeyman sport, Same Page, Same Athlete or
// State Lines). Unlimited, free play and Seven Straight have no daily puzzle, so they show the streak but don't add to it.
// Days live in this browser as 'hoc-days' and are filled in from the games saved here, so streaks from before this file count too.
// Signing in copies an account's chain games to the device (account.js), so those days follow the player.
(() => {
  const DAY = 864e5, two = n => String(n).padStart(2, '0');
  const key = d => `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}`;
  const add = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
  const from = (utc, n) => new Date(utc + n * DAY).toISOString().slice(0, 10);   // day n of a game that launched on that date
  const read = k => { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } };
  // saved daily games: [key pattern, the day it was for, is it finished]
  const GAMES = [
    [/^bk5:daily:[^:]+:[^:]+:(\d{4}-\d\d-\d\d)$/, m => m[1], g => g.over],
    [/^sp1d(\d+)$/, m => from(Date.UTC(2026, 11, 21), m[1] - 1), g => g.done],
    [/^sa1d(\d+)$/, m => from(Date.UTC(2026, 11, 22), m[1] - 1), g => g.done],
    [/^bk4sl3-(\d+)$/, m => from(Date.UTC(2026, 11, 17), m[1] - 1), g => g.done],
  ];
  function days() {
    const old = read('hoc-days'), set = new Set(Array.isArray(old) ? old : []), had = set.size;
    try {
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i);
        for (const [re, day, done] of GAMES) { const m = re.exec(k); if (!m) continue; const d = day(m); if (!set.has(d)) { const g = read(k); if (g && done(g)) set.add(d); } }
      }
      const jm = read('jm-daily');   // Journeyman keeps only the latest day
      if (jm && jm.s && Object.values(jm.s).some(r => r.games.every(q => q.end))) set.add(from(Date.UTC(2026, 11, 27), jm.day));
      if (set.size !== had) localStorage.setItem('hoc-days', JSON.stringify([...set].sort()));
    } catch (e) {}
    return set;
  }
  // n = days in a row, today = is today in it yet, best = longest ever
  function streak(now = new Date()) {
    const set = days(), today = set.has(key(now));
    let n = 0; for (let d = today ? now : add(now, -1); set.has(key(d)); d = add(d, -1)) n++;
    let best = 0, run = 0, prev = 0;
    for (const d of [...set].sort()) { const t = Date.parse(d); run = t - prev === DAY ? run + 1 : 1; prev = t; best = Math.max(best, run); }
    return { n, today, best };
  }
  const left = now => { const m = Math.max(1, Math.ceil((add(now, 1) - now) / 6e4)), h = Math.floor(m / 60); return h ? `${h}h ${m % 60}m` : `${m}m`; };
  const CSS = `.streak{display:flex;align-items:center;gap:16px;margin:16px 0;padding:16px;border-radius:16px;background:#1c120b;border:2px solid #ff7a1a;color:#fff;font:600 16px/1.4 Inter,Saira,system-ui,sans-serif;text-align:left}
.streak .sf{flex:none;position:relative;width:76px;height:92px}.streak .sf svg{display:block;width:100%;height:100%}
.streak .sf b{position:absolute;inset:auto 0 9px;text-align:center;font:800 34px/1 Inter,Saira,system-ui,sans-serif;color:#1c120b}.streak .sf b.l{font-size:24px;bottom:14px}
.streak.off .sf svg{filter:grayscale(1) brightness(.8)}
.streak .st{flex:1;min-width:0}.streak .sh{margin:0;font:800 25px/1.15 Inter,Saira,system-ui,sans-serif;color:#fff}.streak p{margin:4px 0 0;color:#f3dfcf}.streak p b{color:#ffc247;white-space:nowrap}
.streak .sd{display:grid;grid-template-columns:repeat(7,minmax(0,30px));gap:6px;margin-top:12px}.streak .sd i{aspect-ratio:1;border-radius:50%;display:grid;place-items:center;font:800 12px/1 Inter,Saira,system-ui,sans-serif;background:#3a2a1f;color:#cdb5a3}
.streak .sd i.on{background:#ff9a2e;color:#1c120b}.streak .sd i.nx{background:none;box-shadow:inset 0 0 0 2px #ffc247;color:#ffc247}
.streak a{color:#ffc247;font-weight:800}@media(max-width:400px){.streak{gap:12px;padding:14px}.streak .sf{width:62px;height:75px}.streak .sf b{font-size:28px;bottom:7px}.streak .sf b.l{font-size:20px;bottom:11px}.streak .sh{font-size:22px}.streak .sd{gap:4px}}`;
  const FLAME = '<svg viewBox="0 0 76 92" aria-hidden="true"><path d="M40 2c3 15 27 27 30 52 2 21-13 36-32 36S4 76 6 55c1-13 9-20 13-32 5 4 8 9 9 15C36 29 42 17 40 2Z" fill="#ff7a1a"/><path d="M39 36c3 9 17 15 17 31 0 11-8 19-18 19s-18-8-18-19c0-9 6-13 9-20 3 2 5 4 6 8 3-5 5-11 4-19Z" fill="#ffd34d"/></svg>';
  function inner(now) {
    const { n, today, best } = streak(now), show = n || 0, t = `<b>${left(now)}</b>`;
    const head = today && n === 1 ? 'Day 1 of your streak' : n ? `${n}-day streak` : 'Start a streak';
    const text = today ? `Come back tomorrow to make it ${n + 1}. New puzzles in ${t}.${best > n ? ` Your best is ${best} days.` : ''}`
      : n ? `Finish <a href="/">a daily puzzle</a> in the next ${t} to keep it going.` : 'Finish <a href="/">a daily puzzle</a> today and it begins.';
    // seven days at a time, from the first day of this stretch, so there is always a next one to fill
    const at = today ? (n - 1) % 7 : n % 7, start = add(now, -at);
    const dots = Array.from({ length: 7 }, (_, i) => `<i class="${i < at || (i === at && today) ? 'on' : i === at + (today ? 1 : 0) ? 'nx' : ''}">${'SMTWTFS'[add(start, i).getDay()]}</i>`).join('');
    return { off: !today, html: `<div class="sf">${FLAME}<b${show > 99 ? ' class="l"' : ''}>${show}</b></div><div class="st"><p class="sh">${head}</p><p>${text}</p><div class="sd" aria-hidden="true">${dots}</div></div>` };
  }
  let timer = 0;
  // puts the box into el and keeps the time left right while it is on screen
  function show(el) {
    if (!el) return;
    if (!document.getElementById('streakcss')) { const s = document.createElement('style'); s.id = 'streakcss'; s.textContent = CSS; document.head.append(s); }
    let last = '';
    const draw = () => { const { off, html } = inner(new Date()); if (html === last) return; last = html; el.className = 'streak notc' + (off ? ' off' : ''); el.innerHTML = html; };
    clearInterval(timer); draw();
    timer = setInterval(() => el.isConnected ? draw() : clearInterval(timer), 1e4);
  }
  window.bkStreak = { get: streak, show };
  days();   // remember days played before this visit
})();

"""Build State Lines. Usage: python3 make_states.py <game.json> <app.html> <out_dir> [site]
Without 'site': claude.ai artifact (open to all). With 'site': hallofchaingame.com page gated to paid members."""
import sys, os
gj, tpl, out = sys.argv[1:4]; site = len(sys.argv) > 4
s = open(tpl, encoding='utf-8').read(); d = open(gj, encoding='utf-8').read()
s = s.replace('/*DATA*/null', d)
if site:
    s = s.replace('<!--HEAD-->', '''<meta name="description" content="State Lines is a daily sports map game from Hall of Chain. A US state lights up and you have 20 seconds to name a team, champion or star from it. Ten states a day.">
<link rel="canonical" href="https://www.hallofchaingame.com/states">
<meta name="theme-color" content="#101611">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website"><meta property="og:site_name" content="Hall of Chain">
<meta property="og:title" content="State Lines – Daily US Map Sports Trivia Game | Hall of Chain"><meta property="og:description" content="State Lines is a daily sports map game from Hall of Chain. A US state lights up and you have 20 seconds to name a team, champion or star from it. Ten states a day.">
<meta property="og:url" content="https://www.hallofchaingame.com/states"><meta property="og:image" content="https://www.hallofchaingame.com/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="Hall of Chain, the daily sports trivia chain game">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="State Lines – Daily US Map Sports Trivia Game | Hall of Chain"><meta name="twitter:description" content="State Lines is a daily sports map game from Hall of Chain. A US state lights up and you have 20 seconds to name a team, champion or star from it. Ten states a day."><meta name="twitter:image" content="https://www.hallofchaingame.com/og.png">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"VideoGame","name":"State Lines","url":"https://www.hallofchaingame.com/states","description":"State Lines is a daily sports map game from Hall of Chain. A US state lights up and you have 20 seconds to name a team, champion or star from it. Ten states a day.","genre":["Trivia","Sports"],"gamePlatform":"Web browser","applicationCategory":"GameApplication","operatingSystem":"Any","playMode":"https://schema.org/SinglePlayer","inLanguage":"en","image":"https://www.hallofchaingame.com/og.png","publisher":{"@type":"Organization","@id":"https://www.hallofchaingame.com/#org","name":"Hall of Chain","url":"https://www.hallofchaingame.com/"},"offers":{"@type":"Offer","name":"Hall of Chain Unlimited (one-time unlock)","price":"5.00","priceCurrency":"USD"}}</script>''')
    s = s.replace('<!--GATE-->', '''<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.121.0/dist/umd/supabase.js" integrity="sha384-8iyj9fdzaHyaEbnrpV+/XO7DfQDpyCLUCXjvf8ZUSCdo2V6Tl2aFEkgp+PKsaN+p" crossorigin="anonymous"></script>
<script src="christmas.js"></script>
<script src="config.js"></script>
<link rel="stylesheet" href="nav.css"><script src="nav.js"></script>
<script src="track.js"></script>
<script src="streak.js"></script>
<script>
// Members only: same Supabase account + profiles.paid flag as the $5 Unlimited unlock on the main game.
window.SL_HOME = '/';
window.SL_ACCESS = async () => {
  const free = () => !!(window.bkFreeDay && window.bkFreeDay()); if (free()) return { ok: true };  // config.js: Christmas Day 2026
  const C = window.BK_CONFIG || {};
  if (!(C.supabaseUrl && C.supabaseKey && window.supabase)) return { ok: false };
  const sb = window.supabase.createClient(C.supabaseUrl, C.supabaseKey);
  const { data: { session } } = await sb.auth.getSession();
  const buy = () => { if (free()) { location.reload(); return true; } if (!C.payUrl || !session) return false; const u = new URL(C.payUrl);
    u.searchParams.set('client_reference_id', session.user.id); if (session.user.email) u.searchParams.set('prefilled_email', session.user.email);
    location.href = u.toString(); return true; };
  if (!session) return { ok: false, buy };
  const { data } = await sb.from('profiles').select('paid').eq('id', session.user.id).maybeSingle();
  return { ok: !!(data && data.paid), session, buy };
};
</script>''')
    name = 'states.html'
else:
    s = s.replace('<!--HEAD-->\n', '').replace('<!--GATE-->\n', ''); name = 'index.html'
open(os.path.join(out, name), 'w', encoding='utf-8').write(s); print(name, len(s))

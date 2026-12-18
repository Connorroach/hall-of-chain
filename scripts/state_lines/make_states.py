"""Build State Lines. Usage: python3 make_states.py <game.json> <app.html> <out_dir> [site]
Without 'site': claude.ai artifact (open to all). With 'site': hallofchaingame.com page gated to paid members."""
import sys, os
gj, tpl, out = sys.argv[1:4]; site = len(sys.argv) > 4
s = open(tpl, encoding='utf-8').read(); d = open(gj, encoding='utf-8').read()
s = s.replace('/*DATA*/null', d)
if site:
    s = s.replace('<!--HEAD-->', '''<meta name="description" content="State Lines is the members-only daily map game from Hall of Chain. A state lights up, you name a team, champion, school or star from it. Ten states a day.">
<link rel="canonical" href="https://www.hallofchaingame.com/states">
<meta name="theme-color" content="#101611">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:title" content="State Lines · Hall of Chain"><meta property="og:image" content="https://www.hallofchaingame.com/og.png">''')
    s = s.replace('<!--GATE-->', '''<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>
<script src="config.js"></script>
<script src="track.js"></script>
<script>
// Members only: same Supabase account + profiles.paid flag as the $5 Unlimited unlock on the main game.
window.SL_HOME = '/';
window.SL_ACCESS = async () => {
  const C = window.BK_CONFIG || {};
  if (!(C.supabaseUrl && C.supabaseKey && window.supabase)) return { ok: false };
  const sb = window.supabase.createClient(C.supabaseUrl, C.supabaseKey);
  const { data: { session } } = await sb.auth.getSession();
  const buy = () => { if (!C.payUrl || !session) return false; const u = new URL(C.payUrl);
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

// Supabase settings for player accounts. Both values are safe to be public
// (Supabase > Project Settings > API: "Project URL" and the publishable/anon key).
// Never put the secret or service_role key here.
window.BK_CONFIG = {
  supabaseUrl: 'https://cfxxqnbtfbogkappbwpy.supabase.co',
  // Stripe Payment Link for the $5 unlimited unlock (https://buy.stripe.com/...). Empty = payments off.
  payUrl: 'https://buy.stripe.com/28E14gd0y0Vng9i6sLcjS02', // LIVE link (real money)
  // Social accounts shown as "Follow our socials" at the bottom of the home page. Put the handle (without @); leave '' to hide one.
  socials: { instagram: 'hall.of.chain', x: '', tiktok: 'hall.of.chain' },
  // Google Analytics 4 Measurement ID ('G-...'). Empty = Google Analytics is off and nothing is loaded from or sent to Google.
  ga4: '',
  supabaseKey: 'sb_publishable_5kX0E_lwoEEK7Z9tR1Ss_Q_W_YcX_MG',
};

// Everything free for everyone on Christmas Day 2026 only (Connor 2026-12-24): Unlimited and State Lines, no account needed. Goes by the
// visitor's own date and switches itself off at midnight. Nobody's account is marked as paid.
window.bkFreeDay = () => { const d = new Date(); return d.getFullYear() === 2026 && d.getMonth() === 11 && d.getDate() === 25; };

// Seven Straight opens for everyone at midnight Eastern, Dec 26, 2026 (Connor 2026-12-25). Until then the live site hides its links and the page says
// when it opens; previews and local copies are open. After that day this can be deleted along with its uses.
window.bkSevenAt = Date.UTC(2026, 11, 26, 5);
window.bkSevenOpen = () => Date.now() >= window.bkSevenAt || !/(^|\.)hallofchaingame\.com$/.test(location.hostname);

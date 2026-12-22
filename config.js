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
  // Google AdSense (ads.js). client = publisher id ('ca-pub-' + 16 digits), side / bottom = ad unit slot ids. Empty = ads are off and
  // nothing is loaded from Google. members: true would show ads to people who paid for the $5 unlock too.
  ads: { client: '', side: '', bottom: '', members: false },
  supabaseKey: 'sb_publishable_5kX0E_lwoEEK7Z9tR1Ss_Q_W_YcX_MG',
};

// Supabase settings for player accounts. Both values are safe to be public
// (Supabase > Project Settings > API: "Project URL" and the publishable/anon key).
// Never put the secret or service_role key here.
window.BK_CONFIG = {
  supabaseUrl: 'https://cfxxqnbtfbogkappbwpy.supabase.co',
  // Stripe Payment Link for the $5 unlimited unlock (https://buy.stripe.com/...). Empty = payments off.
  payUrl: 'https://buy.stripe.com/test_9B6fZh4KW2jodnx5XX87K00', // TEST MODE link (fake money). Swap for the live link before launch.
  supabaseKey: 'sb_publishable_5kX0E_lwoEEK7Z9tR1Ss_Q_W_YcX_MG',
};

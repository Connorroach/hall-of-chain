-- Hides account details that the site never shows. Paste into Supabase > SQL Editor and click Run (safe to run again).
-- Before: anyone could list every profile, with the sign-up date, unlock date and Stripe checkout ID.
-- After: visitors who aren't signed in can't read profiles; signed-in players can read only id, username and paid.
-- Run this last: running supabase.sql again does not undo it.
revoke select on public.profiles from public, anon, authenticated;
grant select (id, username, paid) on public.profiles to authenticated;

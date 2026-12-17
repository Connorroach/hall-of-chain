-- ---------- player feedback ----------
-- Anyone (signed in or not) can send feedback; nobody can read it from the website.
-- Read it in Supabase: Table Editor > feedback.
create table if not exists public.feedback (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  user_id uuid references auth.users(id) on delete set null,
  kind text not null default 'other' check (kind in ('answer','bug','idea','other')),
  sport text check (char_length(sport) <= 20),
  level text check (char_length(level) <= 20),
  day date,
  player text check (char_length(player) <= 80),
  category text check (char_length(category) <= 120),
  message text check (char_length(message) <= 1000),
  page text check (char_length(page) <= 60),
  status text not null default 'new'
);
alter table public.feedback enable row level security;
drop policy if exists "anyone can send feedback" on public.feedback;
create policy "anyone can send feedback" on public.feedback for insert to anon, authenticated
  with check (user_id is null or user_id = auth.uid());
revoke all on public.feedback from anon, authenticated;
grant insert (user_id, kind, sport, level, day, player, category, message, page) on public.feedback to anon, authenticated;

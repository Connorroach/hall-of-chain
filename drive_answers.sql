-- Seven Straight (/seven-straight): what everyone answered to each question (Connor 2026-12-25).
-- Run once in Supabase > SQL Editor. Safe to run again.
-- Keeps an anonymous random id per browser, the round, the question and the name given. Nobody can read the table from the website;
-- the page only gets percentages, and only once 5 people have answered a play, so nobody can work out how many play.
create table if not exists public.drive_answers (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  player text not null check (char_length(player) between 8 and 40),
  drive text not null check (drive ~ '^[a-z0-9]{2,12}-[a-z0-9]{1,8}$'),
  play smallint not null check (play between 1 and 7),
  answer text not null check (char_length(answer) between 2 and 120),
  unique (player, drive, play)
);
create index if not exists drive_answers_idx on public.drive_answers (drive, play, answer);
alter table public.drive_answers enable row level security;
revoke all on public.drive_answers from anon, authenticated;

-- Saves a finished drive. Only the first try at a drive counts, so replaying it can't skew the numbers.
create or replace function public.drive_log(p text, d text, picks text[])
returns void language sql volatile security definer set search_path = public as $$
  insert into public.drive_answers (player, drive, play, answer)
  select p, d, k.n, k.a from unnest(picks[1:7]) with ordinality as k(a, n)
  where k.a is not null and not exists (select 1 from public.drive_answers x where x.player = p and x.drive = d)
  on conflict do nothing;
$$;

-- For each play: the two most common answers plus the caller's own. pct = share of the people who got that play right.
create or replace function public.drive_stats(d text, picks text[])
returns table(play int, answer text, pct int, top int)
language sql stable security definer set search_path = public as $$
  with c as (select a.play, a.answer, count(*) as n from public.drive_answers a where a.drive = d group by 1, 2),
  r as (select c.*, sum(n) over (partition by c.play) as total, row_number() over (partition by c.play order by n desc, c.answer) as rk from c)
  select r.play::int, r.answer, round(100.0 * n / total)::int, case when rk <= 2 then rk::int end
  from r where total >= 5 and (rk <= 2 or r.answer = picks[r.play]) order by r.play, rk;
$$;
revoke all on function public.drive_log(text, text, text[]), public.drive_stats(text, text[]) from public;
grant execute on function public.drive_log(text, text, text[]), public.drive_stats(text, text[]) to anon, authenticated;

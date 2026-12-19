-- Endless mode (2026-12-19): lets signed-in Endless games save, and ranks players by their longest run.
-- Run once in Supabase SQL Editor when Endless goes live.
alter table public.scores drop constraint if exists scores_level_check;
alter table public.scores add constraint scores_level_check check (level in ('rookie','veteran','allpro','hof','endless'));

create or replace function public.endless_rank(s text) returns table(rank bigint, players bigint, best int, runs bigint)
language sql stable security definer set search_path = public as $$
  with b as (select user_id, max(points) as best, count(*) as runs from public.scores where sport = s and level = 'endless' group by user_id),
       r as (select user_id, best, runs, rank() over (order by best desc) as rk, count(*) over () as n from b)
  select rk, n, best, runs from r where user_id = auth.uid();
$$;
grant execute on function public.endless_rank(text) to authenticated;

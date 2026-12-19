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

-- friends ranked by longest run (2026-12-19): longest chain first, then most games
create or replace function public.friends_endless(s text)
returns table(id uuid, username text, me boolean, played int, best int)
language plpgsql security definer set search_path = public stable as $$
begin
  return query
  with f as (
    select case when fr.requester = auth.uid() then fr.addressee else fr.requester end as uid
    from public.friends fr where fr.status = 'accepted' and auth.uid() in (fr.requester, fr.addressee)
    union select auth.uid()
  )
  select p.id, p.username, p.id = auth.uid(), count(sc.user_id)::int, coalesce(max(sc.points), 0)::int
  from f join public.profiles p on p.id = f.uid
  left join public.scores sc on sc.user_id = p.id and sc.sport = s and sc.level = 'endless'
  group by p.id, p.username
  order by 5 desc, 4 desc, 2;
end $$;
revoke all on function public.friends_endless(text) from public, anon;
grant execute on function public.friends_endless(text) to authenticated;
-- world leaderboard (2026-12-19): everyone ranked by longest run in one subject; top 10 plus your own row
create or replace function public.world_endless(s text)
returns table(rank bigint, username text, best int, me boolean)
language sql stable security definer set search_path = public as $$
  with b as (select sc.user_id, max(sc.points) as best from public.scores sc where sc.sport = s and sc.level = 'endless' group by sc.user_id),
       r as (select b.user_id, b.best, rank() over (order by b.best desc) as rk from b)
  select r.rk, p.username, r.best::int, r.user_id = auth.uid()
  from r join public.profiles p on p.id = r.user_id
  where r.rk <= 10 or r.user_id = auth.uid()
  order by r.rk, p.username
  limit 25;
$$;
grant execute on function public.world_endless(text) to anon, authenticated;

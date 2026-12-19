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

-- today's best runs with usernames, for the results page (Connor 2026-12-23)
-- Run once in Supabase > SQL Editor. Safe to run again. Needs world_everyone.sql first. Only reads; changes no data.
-- Until it has run, the results page shows today's best runs without names.
-- Top 10 for one subject and day, plus your own row (dev = this browser's anonymous id). Guests have no username (null).
-- One row per browser, like day_results, so the ranks match "Your rank today". A username shows only when that account
-- saved the same score that day. A run only counts if the game's start was logged at least one second per answer earlier.
create or replace function public.day_board(d date, s text, dev text default null)
returns table(rank bigint, username text, best int, me boolean)
language sql stable security definer set search_path = public as $$
  with f as (
    select distinct on (player) player, points, created_at from public.plays
    where day = d and game = 'chain' and sport = s and level = 'endless' and mode = 'daily' and event = 'finish' and points is not null
    order by player, created_at desc),
  r as (
    select f.points, u.username, (f.player = dev or coalesce(u.user_id = auth.uid(), false)) is true as mine, rank() over (order by f.points desc) as rk
    from f left join lateral (
      select p.username, l.user_id from public.player_links l
        join public.scores sc on sc.user_id = l.user_id and sc.day = d and sc.sport = s and sc.level = 'endless' and sc.points = f.points
        join public.profiles p on p.id = l.user_id
      where l.player = f.player order by coalesce(l.user_id = auth.uid(), false) desc, l.guess, l.created_at limit 1) u on true
    where exists (select 1 from public.plays st where st.player = f.player and st.sport = s and st.level = 'endless'
      and st.mode = 'daily' and st.game = 'chain' and st.event = 'start' and st.day between d - 1 and d
      and st.created_at <= f.created_at - make_interval(secs => f.points))),
  o as (select r.*, row_number() over (order by rk, mine desc, r.username nulls last) as rn from r)
  select rk, username, points, mine from o where rn <= 10 or mine order by rn;
$$;
grant execute on function public.day_board(date, text, text) to anon, authenticated;

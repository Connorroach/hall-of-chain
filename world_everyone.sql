-- world rankings that count everyone, signed in or not (Connor 2026-12-22)
-- Run once in Supabase > SQL Editor. Safe to run again. Needs supabase.sql, plays.sql and endless.sql first.
-- Replaces endless_rank (endless.sql) and world_endless (world.sql): those only counted players with an account.

-- which browsers belong to an account, so a signed-in player's games aren't also counted as a guest's.
-- The site adds a row when a signed-in player opens it. Nobody can read this from the website.
create table if not exists public.player_links (
  player text not null check (char_length(player) between 8 and 40),   -- plays.player (anonymous id per browser)
  user_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (player, user_id)
);
alter table public.player_links enable row level security;
revoke all on public.player_links from anon, authenticated;

create or replace function public.link_player(dev text) returns void
language sql volatile security definer set search_path = public as $$
  insert into public.player_links (player, user_id)
  select dev, auth.uid() where auth.uid() is not null and char_length(dev) between 8 and 40
  on conflict do nothing;
$$;
revoke all on function public.link_player(text) from public, anon;
grant execute on function public.link_player(text) to authenticated;

-- games from before this file: a saved score and a logged finish are the same game when sport, day and chain match and
-- only one browser fits, either within 15 seconds, or (score saved later, at sign-up) any earlier time for chains of 10+
insert into public.player_links (player, user_id)
select min(p.player), sc.user_id
from public.scores sc
join public.plays p on p.day = sc.day and p.sport = sc.sport and p.points = sc.points
  and p.level = 'endless' and p.mode = 'daily' and p.game = 'chain' and p.event = 'finish'
where sc.level = 'endless' and abs(extract(epoch from sc.created_at - p.created_at)) <= 15
group by sc.user_id, sc.day, sc.sport having count(distinct p.player) = 1
union
select min(p.player), sc.user_id
from public.scores sc
join public.plays p on p.day = sc.day and p.sport = sc.sport and p.points = sc.points
  and p.level = 'endless' and p.mode = 'daily' and p.game = 'chain' and p.event = 'finish'
where sc.level = 'endless' and sc.points >= 10 and p.created_at <= sc.created_at + interval '15 seconds'
group by sc.user_id, sc.day, sc.sport having count(distinct p.player) = 1
on conflict do nothing;

create index if not exists plays_endless_idx on public.plays (sport, player) where level = 'endless' and mode = 'daily' and game = 'chain';

-- longest run per player in one subject: accounts from their saved scores, guests from the play log.
-- Anyone can add rows to the play log, so a guest's run only counts if that browser also logged the start of that game
-- at least one second per answer earlier.
create or replace function public.endless_bests(s text) returns table(user_id uuid, best int, runs bigint)
language sql stable security definer set search_path = public as $$
  select sc.user_id, max(sc.points), count(*) from public.scores sc
  where sc.sport = s and sc.level = 'endless' group by sc.user_id
  union all
  select null::uuid, max(f.points), count(distinct f.day) from public.plays f
  where f.sport = s and f.level = 'endless' and f.mode = 'daily' and f.game = 'chain' and f.event = 'finish'
    and f.points is not null
    and exists (select 1 from public.plays st where st.player = f.player and st.sport = s and st.level = 'endless'
      and st.mode = 'daily' and st.game = 'chain' and st.event = 'start' and st.day between f.day - 1 and f.day   -- a game can run past midnight
      and st.created_at <= f.created_at - make_interval(secs => f.points))
    and not exists (select 1 from public.player_links l where l.player = f.player)
  group by f.player
$$;
revoke all on function public.endless_bests(text) from public, anon, authenticated;

-- your rank among everyone (profile page)
create or replace function public.endless_rank(s text) returns table(rank bigint, players bigint, best int, runs bigint)
language sql stable security definer set search_path = public as $$
  with r as (select b.*, rank() over (order by b.best desc) as rk, count(*) over () as n from public.endless_bests(s) b)
  select rk, n, best, runs from r where user_id = auth.uid();
$$;
grant execute on function public.endless_rank(text) to authenticated;

-- world leaderboard: top 10 plus your own row. Guests have no username (null). On a tie: you, then accounts, then guests.
create or replace function public.world_endless(s text)
returns table(rank bigint, username text, best int, me boolean)
language sql stable security definer set search_path = public as $$
  with r as (select b.user_id, b.best, rank() over (order by b.best desc) as rk from public.endless_bests(s) b),
       o as (select r.rk, p.username, r.best, coalesce(r.user_id = auth.uid(), false) as mine,
               row_number() over (order by r.rk, coalesce(r.user_id = auth.uid(), false) desc, p.username nulls last) as rn
             from r left join public.profiles p on p.id = r.user_id)
  select rk, username, best, mine from o where rn <= 10 or mine order by rn;
$$;
grant execute on function public.world_endless(text) to anon, authenticated;

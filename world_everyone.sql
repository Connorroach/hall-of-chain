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
-- guess = matched from past games, not yet seen signed in. The first version of this file had no such column: its matches were all guesses.
do $$ begin
  if not exists (select 1 from information_schema.columns where table_schema = 'public' and table_name = 'player_links' and column_name = 'guess') then
    alter table public.player_links add column guess boolean not null default false;
    update public.player_links set guess = true where created_at = (select min(created_at) from public.player_links);
  end if;
end $$;
alter table public.player_links enable row level security;
revoke all on public.player_links from anon, authenticated;

-- Every account game is also in the play log. For account games no linked browser explains, pick the likeliest browser:
-- same subject, day and chain, finished before the score was saved; most games in common first, then closest in time.
-- When two browsers fit equally well either one is taken, so the player still counts once.
create or replace function public.guess_links(uids uuid[]) returns void
language plpgsql volatile security definer set search_path = public as $$
declare c record;
begin
  delete from public.player_links where guess and user_id = any(uids);
  for c in
    with sc as (select user_id, day, sport, points, created_at from public.scores where level = 'endless' and user_id = any(uids)),
         f as (select player, day, sport, points, created_at from public.plays
               where level = 'endless' and mode = 'daily' and game = 'chain' and event = 'finish' and points is not null)
    select sc.user_id, f.player,
      count(*) filter (where f.points = sc.points) - count(*) filter (where f.points <> sc.points) as fit,
      min(abs(extract(epoch from sc.created_at - f.created_at))) filter (where f.points = sc.points) as gap
    from sc join f on f.day = sc.day and f.sport = sc.sport and f.created_at <= sc.created_at + interval '15 seconds'
    group by sc.user_id, f.player having bool_or(f.points = sc.points)
    order by fit desc, gap, f.player
  loop
    if not exists (select 1 from public.player_links l where l.player = c.player)
      and exists (   -- a game of theirs that this browser explains and none of their linked browsers does
        select 1 from public.scores sc join public.plays p on p.player = c.player and p.day = sc.day and p.sport = sc.sport and p.points = sc.points
          and p.level = 'endless' and p.mode = 'daily' and p.game = 'chain' and p.event = 'finish'
        where sc.user_id = c.user_id and sc.level = 'endless' and p.created_at <= sc.created_at + interval '15 seconds'
          and not exists (select 1 from public.player_links l join public.plays q on q.player = l.player
            where l.user_id = c.user_id and q.day = sc.day and q.sport = sc.sport and q.points = sc.points
              and q.level = 'endless' and q.mode = 'daily' and q.game = 'chain' and q.event = 'finish'))
    then
      insert into public.player_links (player, user_id, guess) values (c.player, c.user_id, true);
    end if;
  end loop;
end $$;
revoke all on function public.guess_links(uuid[]) from public, anon, authenticated;

-- called by the site when a signed-in player opens it: the real browser replaces any guess
create or replace function public.link_player(dev text) returns void
language plpgsql volatile security definer set search_path = public as $$
declare redo uuid[];
begin
  if auth.uid() is null or dev is null or char_length(dev) not between 8 and 40 then return; end if;
  if exists (select 1 from public.player_links where player = dev and user_id = auth.uid() and not guess) then return; end if;
  select array_agg(user_id) into redo from public.player_links where player = dev and guess and user_id <> auth.uid();
  delete from public.player_links where player = dev and guess;
  insert into public.player_links (player, user_id) values (dev, auth.uid()) on conflict do nothing;
  perform public.guess_links(array_append(coalesce(redo, '{}'), auth.uid()));
end $$;
revoke all on function public.link_player(text) from public, anon;
grant execute on function public.link_player(text) to authenticated;

create index if not exists plays_player_idx on public.plays (player);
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

select public.guess_links(array(select distinct user_id from public.scores where level = 'endless'));   -- games from before this file

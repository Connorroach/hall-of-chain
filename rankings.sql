-- ---------- daily rankings for everyone (signed in or not) ----------
-- Run once in Supabase > SQL Editor. Safe to run again. Includes plays.sql (the play log this reads from).

-- ---------- play counts (every game started / finished, signed in or not) ----------
-- Run once in Supabase > SQL Editor. The website can only add rows; nobody can read them from the website.
-- See the numbers in Supabase > Table Editor > daily_players (one row per day) and daily_games (per sport/difficulty).
create table if not exists public.plays (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  player text not null check (char_length(player) between 8 and 40),   -- anonymous random id per browser
  event text not null check (event in ('start','finish')),
  day date not null,                                                     -- the player's local date
  game text not null default 'chain' check (game in ('chain','states')),
  sport text check (char_length(sport) <= 20),
  level text check (char_length(level) <= 20),
  mode text check (mode in ('daily','free')),
  won boolean,
  moves int check (moves between 0 and 10000000),
  points int check (points between 0 and 10000000)
);
create index if not exists plays_day_idx on public.plays (day);
alter table public.plays enable row level security;
drop policy if exists "anyone can log a play" on public.plays;
create policy "anyone can log a play" on public.plays for insert to anon, authenticated
  with check (day between current_date - 2 and current_date + 2);
revoke all on public.plays from anon, authenticated;
grant insert (player, event, day, game, sport, level, mode, won, moves, points) on public.plays to anon, authenticated;

-- one row per day: how many different people played, games started and finished, across Hall of Chain and State Lines
create or replace view public.daily_players with (security_invoker = true) as
select day,
  count(distinct player) as players,
  count(distinct player) filter (where game = 'chain') as hall_of_chain_players,
  count(distinct player) filter (where game = 'states') as state_lines_players,
  count(*) filter (where event = 'start') as games_started,
  count(*) filter (where event = 'finish') as games_finished,
  count(*) filter (where event = 'finish' and won) as wins
from public.plays group by day order by day desc;

-- per day, game, sport, difficulty and daily/unlimited
create or replace view public.daily_games with (security_invoker = true) as
select day, game, sport, level, mode,
  count(distinct player) as players,
  count(*) filter (where event = 'start') as started,
  count(*) filter (where event = 'finish') as finished,
  count(*) filter (where event = 'finish' and won) as wins,
  round(avg(points) filter (where event = 'finish')) as avg_points
from public.plays group by day, game, sport, level, mode order by day desc, game, sport, level, mode;

revoke all on public.daily_players, public.daily_games from anon, authenticated;

-- every player's finished daily result for one sport + difficulty + day (no ids, just won/points), for "better than X%" and the histogram
create or replace function public.day_results(d date, s text, l text) returns table(won boolean, points int)
language sql stable security definer set search_path = public as $$
  select distinct on (player) coalesce(won, false), points from public.plays
  where day = d and game = 'chain' and sport = s and level = l and mode = 'daily' and event = 'finish' and points is not null
  order by player, created_at desc
$$;
grant execute on function public.day_results(date, text, text) to anon, authenticated;

-- your community rank in one sport (profile page): wins first, then total points, over every daily you've saved
create or replace function public.sport_rank(s text) returns table(rank bigint, players bigint, wins bigint, points bigint)
language plpgsql stable security definer set search_path = public as $$
begin
  return query
  with t as (select sc.user_id, count(*) filter (where sc.won) as w, coalesce(sum(sc.points), 0)::bigint as p from public.scores sc where sc.sport = s group by sc.user_id),
       r as (select t.user_id, t.w, t.p, rank() over (order by t.w desc, t.p desc) as rk, count(*) over () as n from t)
  select r.rk, r.n, r.w, r.p from r where r.user_id = auth.uid();
end
$$;
grant execute on function public.sport_rank(text) to authenticated;

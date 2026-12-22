-- Hall of Chain accounts and scores. Paste into Supabase > SQL Editor and click Run (safe to run again).

create table if not exists public.profiles (
  id uuid primary key references auth.users on delete cascade,
  username text not null check (username ~ '^[A-Za-z0-9_]{3,20}$'),
  created_at timestamptz not null default now()
);
create unique index if not exists profiles_username_lower on public.profiles (lower(username));

create table if not exists public.scores (
  user_id uuid not null references auth.users on delete cascade,
  day date not null,
  sport text not null check (sport in ('football','basketball','baseball','hockey','golf','soccer','heroes','movies','music','geo','animals')),
  level text not null check (level in ('rookie','veteran','allpro','hof')),
  won boolean not null,
  points int not null check (points between 0 and 100000),
  moves int not null check (moves >= 0),
  par int,
  score int not null,
  game jsonb,
  created_at timestamptz not null default now(),
  primary key (user_id, day, sport, level)
);
create index if not exists scores_day on public.scores (day, sport, level);

alter table public.profiles enable row level security;
alter table public.scores enable row level security;

drop policy if exists "profiles readable" on public.profiles;
create policy "profiles readable" on public.profiles for select using (true);
drop policy if exists "own profile update" on public.profiles;
create policy "own profile update" on public.profiles for update using (auth.uid() = id) with check (auth.uid() = id);

-- players read and add only their own games; nobody can edit or delete a saved daily result
drop policy if exists "own scores read" on public.scores;
create policy "own scores read" on public.scores for select using (auth.uid() = user_id);
drop policy if exists "own scores insert" on public.scores;
create policy "own scores insert" on public.scores for insert with check (auth.uid() = user_id);

-- make a profile when someone signs up
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, username) values (new.id, new.raw_user_meta_data->>'username');
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- everyone's scores for one daily puzzle (numbers only), for "you beat X% of players"
create or replace function public.day_scores(d date, s text, l text) returns setof int
language sql stable security definer set search_path = public as $$
  select score from public.scores where day = d and sport = s and level = l
$$;
create or replace function public.username_taken(u text) returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.profiles where lower(username) = lower(u))
$$;
grant execute on function public.day_scores(date, text, text) to anon, authenticated;
grant execute on function public.username_taken(text) to anon, authenticated;

-- ---------- $5 unlimited unlock ----------
-- "paid" is set only by the stripe-webhook Edge Function (service role); players can't change it themselves.
alter table public.profiles add column if not exists paid boolean not null default false;
alter table public.profiles add column if not exists paid_at timestamptz;
alter table public.profiles add column if not exists stripe_session text;
revoke update on public.profiles from anon, authenticated;
grant update (username) on public.profiles to authenticated;

-- ---------- scoring update (points for every answer + win bonus) ----------
alter table public.scores drop constraint if exists scores_points_check;
alter table public.scores add constraint scores_points_check check (points between 0 and 100000);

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
-- ---------- friends (both players need accounts) ----------
-- Run once in Supabase > SQL Editor (safe to run again).
create table if not exists public.friends (
  requester uuid not null references auth.users on delete cascade,
  addressee uuid not null references auth.users on delete cascade,
  status text not null default 'pending' check (status in ('pending','accepted')),
  created_at timestamptz not null default now(),
  primary key (requester, addressee),
  check (requester <> addressee)
);
alter table public.friends enable row level security;
drop policy if exists "see own friendships" on public.friends;
create policy "see own friendships" on public.friends for select to authenticated using (auth.uid() in (requester, addressee));
drop policy if exists "send a request" on public.friends;
create policy "send a request" on public.friends for insert to authenticated with check (requester = auth.uid() and status = 'pending');
drop policy if exists "accept a request" on public.friends;
create policy "accept a request" on public.friends for update to authenticated using (addressee = auth.uid()) with check (addressee = auth.uid() and status = 'accepted');
drop policy if exists "remove a friend" on public.friends;
create policy "remove a friend" on public.friends for delete to authenticated using (auth.uid() in (requester, addressee));
revoke all on public.friends from anon;
grant select, insert, update, delete on public.friends to authenticated;

-- you + your accepted friends in one sport: games played, wins, total points (wins first, then points)
create or replace function public.friends_board(s text)
returns table(id uuid, username text, me boolean, played int, wins int, points bigint)
language plpgsql security definer set search_path = public stable as $$
begin
  return query
  with f as (
    select case when fr.requester = auth.uid() then fr.addressee else fr.requester end as uid
    from public.friends fr where fr.status = 'accepted' and auth.uid() in (fr.requester, fr.addressee)
    union select auth.uid()
  )
  select p.id, p.username, p.id = auth.uid(),
    count(sc.user_id)::int, (count(*) filter (where sc.won))::int, coalesce(sum(sc.points), 0)::bigint
  from f join public.profiles p on p.id = f.uid
  left join public.scores sc on sc.user_id = f.uid and sc.sport = s
  where auth.uid() is not null
  group by p.id, p.username
  order by 5 desc, 6 desc, 2;
end $$;
revoke all on function public.friends_board(text) from public, anon;
grant execute on function public.friends_board(text) to authenticated;

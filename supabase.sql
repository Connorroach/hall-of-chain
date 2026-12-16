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
  sport text not null check (sport in ('football','basketball','baseball','hockey')),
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

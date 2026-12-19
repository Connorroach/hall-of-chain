-- ---------- player feedback ----------
-- Anyone (signed in or not) can send feedback; nobody can read it from the website except admins (see the bottom).
-- Replies: answer each report at /admin. The player sees your reply the next time they open the site on the same
-- browser (every report carries that browser's anonymous id), and on their profile if they were signed in.
-- Safe to run again: it only adds what's missing.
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
alter table public.feedback add column if not exists device text check (char_length(device) between 8 and 40);
alter table public.feedback add column if not exists email text check (char_length(email) <= 120);
alter table public.feedback add column if not exists reply text check (char_length(reply) <= 2000);
alter table public.feedback add column if not exists replied_at timestamptz;
alter table public.feedback add column if not exists reply_seen_at timestamptz;
create index if not exists feedback_device_idx on public.feedback (device);
create index if not exists feedback_user_idx on public.feedback (user_id);

alter table public.feedback enable row level security;
drop policy if exists "anyone can send feedback" on public.feedback;
create policy "anyone can send feedback" on public.feedback for insert to anon, authenticated
  with check (user_id is null or user_id = auth.uid());
revoke all on public.feedback from anon, authenticated;
grant insert (user_id, kind, sport, level, day, player, category, message, page, device, email) on public.feedback to anon, authenticated;

-- ---------- players: read the replies to their own reports ----------
-- dev = the browser's anonymous id (only that browser knows it). Signed-in players also get replies to anything sent from their account.
create or replace function public.my_feedback(dev text)
returns table (id bigint, created_at timestamptz, kind text, sport text, player text, category text, message text,
               reply text, replied_at timestamptz, seen boolean)
language sql stable security definer set search_path = public as $$
  select f.id, f.created_at, f.kind, f.sport, f.player, f.category, f.message, f.reply, f.replied_at, f.reply_seen_at is not null
  from public.feedback f
  where (dev is not null and char_length(dev) >= 8 and f.device = dev) or (auth.uid() is not null and f.user_id = auth.uid())
  order by f.created_at desc limit 50;
$$;
create or replace function public.seen_feedback(dev text, ids bigint[])
returns void language sql volatile security definer set search_path = public as $$
  update public.feedback f set reply_seen_at = now()
  where f.id = any(ids) and f.reply is not null and f.reply_seen_at is null
    and ((dev is not null and char_length(dev) >= 8 and f.device = dev) or (auth.uid() is not null and f.user_id = auth.uid()));
$$;
revoke all on function public.my_feedback(text) from public;
revoke all on function public.seen_feedback(text, bigint[]) from public;
grant execute on function public.my_feedback(text) to anon, authenticated;
grant execute on function public.seen_feedback(text, bigint[]) to anon, authenticated;

-- ---------- admins: read every report and reply (the /admin page) ----------
create table if not exists public.admins (user_id uuid primary key references auth.users(id) on delete cascade);
alter table public.admins enable row level security;
revoke all on public.admins from anon, authenticated;

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admins where user_id = auth.uid());
$$;
create or replace function public.admin_feedback()
returns table (id bigint, created_at timestamptz, kind text, sport text, level text, day date, player text, category text,
               message text, page text, status text, email text, signed_in boolean, username text, can_reply boolean,
               reply text, replied_at timestamptz, seen boolean)
language plpgsql stable security definer set search_path = public as $$
#variable_conflict use_column
begin
  if not public.is_admin() then raise exception 'not an admin'; end if;
  return query
  select f.id, f.created_at, f.kind, f.sport, f.level, f.day, f.player, f.category, f.message, f.page, f.status, f.email,
         f.user_id is not null, p.username::text, (f.device is not null or f.user_id is not null),
         f.reply, f.replied_at, f.reply_seen_at is not null
  from public.feedback f left join public.profiles p on p.id = f.user_id
  order by f.created_at desc limit 1000;
end $$;
-- r = your reply (empty = no reply); st = 'new', 'replied' or 'done'
create or replace function public.admin_reply(fid bigint, r text, st text)
returns void language plpgsql volatile security definer set search_path = public as $$
begin
  if not public.is_admin() then raise exception 'not an admin'; end if;
  update public.feedback set
    reply = nullif(btrim(left(r, 2000)), ''),
    replied_at = case when nullif(btrim(r), '') is null then null when reply is distinct from nullif(btrim(left(r, 2000)), '') then now() else replied_at end,
    reply_seen_at = case when reply is distinct from nullif(btrim(left(r, 2000)), '') then null else reply_seen_at end,
    status = coalesce(nullif(st, ''), status)
  where id = fid;
end $$;
revoke all on function public.is_admin() from public;
revoke all on function public.admin_feedback() from public;
revoke all on function public.admin_reply(bigint, text, text) from public;
grant execute on function public.is_admin() to authenticated;
grant execute on function public.admin_feedback() to authenticated;
grant execute on function public.admin_reply(bigint, text, text) to authenticated;

-- Make your website account an admin: put the email you sign in to Hall of Chain with between the quotes.
insert into public.admins (user_id) select id from auth.users where lower(email) = lower('YOUR-EMAIL-HERE') on conflict do nothing;

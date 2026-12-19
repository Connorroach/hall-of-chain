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

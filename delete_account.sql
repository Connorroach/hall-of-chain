-- Delete button on /admin > Data requests. Run once in Supabase > SQL Editor (safe to run again).
-- Deletes the account behind one data request: sign-in and email, profile, scores, friends, play log from its own browsers, and other reports.
-- The request itself stays, without the account or email, so the player sees the reply and you have a record.
create or replace function public.admin_delete_account(fid bigint, uname text)
returns void language plpgsql volatile security definer set search_path = public as $$
declare uid uuid;
begin
  if not public.is_admin() then raise exception 'not an admin'; end if;
  select f.user_id into uid from public.feedback f where f.id = fid and f.kind = 'other' and f.category = 'Data request';
  if uid is null then raise exception 'This is not a data request from a signed-in player.'; end if;
  if exists (select 1 from public.admins a where a.user_id = uid) then raise exception 'That is an admin account.'; end if;
  if not exists (select 1 from public.profiles p where p.id = uid and lower(p.username::text) = lower(btrim(uname))) then
    raise exception 'The username does not match this request.'; end if;
  -- only browsers seen signed in to this account (not guesses), and not ones another account also uses
  delete from public.plays where player in (
    select l.player from public.player_links l where l.user_id = uid and not l.guess
      and not exists (select 1 from public.player_links o where o.player = l.player and o.user_id <> uid));
  delete from public.feedback where user_id = uid and id <> fid;
  update public.feedback set email = null, user_id = null, status = 'replied', replied_at = now(), reply_seen_at = null,
    reply = 'Done. Your account and the data saved with it have been deleted.' where id = fid;
  delete from auth.users where id = uid;   -- profile, scores, friends and browser links go with it
end $$;
revoke all on function public.admin_delete_account(bigint, text) from public, anon;
grant execute on function public.admin_delete_account(bigint, text) to authenticated;

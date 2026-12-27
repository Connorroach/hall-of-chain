-- Lets the play counts accept Journeyman as well (replaces same_page.sql). Run once in Supabase > SQL Editor.
do $$ declare c text; begin
  for c in select conname from pg_constraint where conrelid = 'public.plays'::regclass and contype = 'c'
           and pg_get_constraintdef(oid) like '%states%' loop
    execute format('alter table public.plays drop constraint %I', c);
  end loop;
end $$;
alter table public.plays add constraint plays_game_check check (game in ('chain','states','same','journeyman'));

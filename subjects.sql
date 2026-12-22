-- Allow scores for every subject (sports including Soccer, Superheroes, Movies, Music, Geography, Animals).
-- Run the whole file in the Supabase SQL editor. Removes the old sport check whatever it's named, then adds the new one
-- (not valid = only checks new scores, so old rows can't make it fail).
do $$
declare c record;
begin
  for c in select conname from pg_constraint
           where conrelid = 'public.scores'::regclass and contype = 'c'
             and pg_get_constraintdef(oid) ilike '%sport%'
  loop
    execute format('alter table public.scores drop constraint %I', c.conname);
  end loop;
end $$;

alter table public.scores add constraint scores_sport_check
  check (sport in ('football','basketball','baseball','hockey','golf','soccer','heroes','movies','music','geo','animals')) not valid;

-- Allow scores for the new subjects (Superheroes, Movies, Music) and Golf.
alter table public.scores drop constraint if exists scores_sport_check;
alter table public.scores add constraint scores_sport_check
  check (sport in ('football','basketball','baseball','hockey','golf','heroes','movies','music','geo','animals'));

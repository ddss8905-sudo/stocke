-- Server-side screeners use service_role. No browser role needs table access.
begin;
alter table public.screening_runs enable row level security;
alter table public.screening_results enable row level security;
revoke all privileges on table public.screening_runs, public.screening_results from public, anon, authenticated;
grant select, insert, update, delete on table public.screening_runs, public.screening_results to service_role;
commit;

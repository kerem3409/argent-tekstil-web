-- Apply after obtaining approval for the 90-day retention period.
-- Only explicitly rejected records are eligible; active, hired, archived and legal-hold records are protected.
begin;
alter table public.job_applications add column if not exists retention_due_at timestamptz;
alter table public.job_applications drop constraint job_applications_status_check;
alter table public.job_applications add constraint job_applications_status_check check(status in ('Yeni','İncelendi','Görüşülecek','İşe alındı','Olumsuz','Arşiv','Hukuki saklama'));
create schema if not exists recruit_private;
revoke all on schema recruit_private from public,anon,authenticated,service_role;
create or replace function recruit_private.set_rejection_retention() returns trigger
language plpgsql set search_path = '' as $$
begin
 if new.status = 'Olumsuz' then
   if old.status in ('Olumsuz','Hukuki saklama') and old.retention_due_at is not null then
     new.retention_due_at := old.retention_due_at;
   else
     new.retention_due_at := now() + interval '90 days';
   end if;
 elsif new.status = 'Hukuki saklama' then
   new.retention_due_at := old.retention_due_at;
 else
   new.retention_due_at := null;
 end if;
 return new;
end;
$$;
revoke all on function recruit_private.set_rejection_retention() from public,anon,authenticated,service_role;
drop trigger if exists recruit_retention_on_status on public.job_applications;
create trigger recruit_retention_on_status before update of status on public.job_applications
for each row execute function recruit_private.set_rejection_retention();
create index if not exists recruit_retention_due_idx on public.job_applications(retention_due_at) where status='Olumsuz';
create or replace function recruit_private.purge_expired_rejections() returns integer
language plpgsql set search_path = '' as $$
declare affected integer;
begin
 delete from public.job_applications where status='Olumsuz' and retention_due_at is not null and retention_due_at <= now();
 get diagnostics affected = row_count;
 return affected;
end;
$$;
revoke all on function recruit_private.purge_expired_rejections() from public,anon,authenticated,service_role;
commit;
-- Run daily, 02:15 UTC / 05:15 Türkiye time, through Supabase Cron.
-- Cron installation and scheduling are separate from the schema migration to simplify verification.
create extension if not exists pg_cron with schema pg_catalog;
select cron.schedule('argent-recruit-retention-90d','15 2 * * *','select recruit_private.purge_expired_rejections();');

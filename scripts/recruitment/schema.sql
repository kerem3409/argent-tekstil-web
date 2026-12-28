-- Run on a dedicated Supabase project. No application data in GitHub.
begin;
create table public.recruit_admins (
 user_id uuid primary key references auth.users(id) on delete cascade
);
alter table public.recruit_admins enable row level security;
revoke all on public.recruit_admins from anon, authenticated;
create function public.is_recruit_admin() returns boolean language sql stable security definer set search_path = '' as $$
 select exists(select 1 from public.recruit_admins where user_id = auth.uid());
$$;
revoke all on function public.is_recruit_admin() from public;
grant execute on function public.is_recruit_admin() to authenticated;
create table public.job_applications (
 id uuid primary key default gen_random_uuid(),
 request_id uuid not null unique,
 created_at timestamptz not null default now(),
 full_name text not null check (length(trim(full_name)) between 2 and 100),
 phone text not null check (phone ~ '^[+0-9]{10,16}$'),
 location text not null check (length(trim(location)) between 2 and 120),
 position text not null check (position in ('Dikim / Makineci','Kesimhane','Nakış ve Baskı','Kalite Kontrol','Ütü ve Paketleme','Genel Üretim Personeli')),
 experience text not null check (experience in ('Deneyimim yok','1 yıldan az','1–3 yıl','3–5 yıl','5 yıl ve üzeri')),
 employment text check (employment in ('Evet','Hayır')),
 availability text not null check (availability in ('Hemen','1 hafta içerisinde','15 gün içerisinde','1 ay içerisinde','Diğer')),
 machines text[] not null default '{}' check (machines <@ array['Düz dikiş','Overlok','Reçme','İlik / Düğme','Diğer']::text[] and cardinality(machines)<=5 and (position='Dikim / Makineci' or cardinality(machines)=0)),
 notes text not null default '' check (length(notes)<=600),
 notice_version text not null,
 status text not null default 'Yeni' check(status in ('Yeni','İncelendi','Görüşülecek','Arşiv')),
 notification_state text not null default 'pending' check(notification_state in ('pending','sent','failed'))
);
alter table public.job_applications enable row level security;
revoke all on public.job_applications from anon,authenticated;
grant select on public.job_applications to authenticated;
grant update(status) on public.job_applications to authenticated;
grant select, insert, update on public.job_applications to service_role;
create policy recruit_select on public.job_applications for select to authenticated using (public.is_recruit_admin());
create policy recruit_update on public.job_applications for update to authenticated using (public.is_recruit_admin()) with check (public.is_recruit_admin());
create index recruit_created_at on public.job_applications(created_at desc);
create index recruit_position_status on public.job_applications(position,status);
commit;
-- After creating a verified admin account in Auth (public signup disabled):
-- insert into public.recruit_admins(user_id) values ('<admin-user-uuid>');
-- Set a documented retention schedule before go-live; delete expired applications via a scheduled privileged job.

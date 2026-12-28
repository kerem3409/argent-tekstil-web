-- Draft migration. Apply only to the approved recruitment project with form disabled.
begin;
alter table public.job_applications add column positions text[], add column role_details jsonb not null default '{}'::jsonb, add column staff_note text not null default '' check(length(staff_note)<=1500);
update public.job_applications set positions=array[position] where positions is null;
alter table public.job_applications alter column positions set not null;
alter table public.job_applications add constraint recruit_positions_check check (cardinality(positions) between 1 and 6 and position=any(positions) and positions <@ array['Dikim / Makineci','Kesimhane','Nakış ve Baskı','Kalite Kontrol','Ütü ve Paketleme','Genel Üretim Personeli']::text[]);
alter table public.job_applications add constraint recruit_role_details_check check (jsonb_typeof(role_details)='object' and octet_length(role_details::text)<=10000);
grant update(staff_note) on public.job_applications to authenticated;
create index recruit_positions_gin on public.job_applications using gin(positions);
commit;

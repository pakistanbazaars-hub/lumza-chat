-- Applied to Supabase project qqatqulylmpfcmswnrjh on 2026-12-03.
-- Adds the user's incoming-call preference and private FCM device-token storage.
alter table public.lumza_profiles
  add column if not exists incoming_calls_enabled boolean not null default true;

create table if not exists public.lumza_fcm_device_tokens (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  fcm_token text not null unique,
  device_label text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  last_seen_at timestamptz not null default now()
);

alter table public.lumza_fcm_device_tokens enable row level security;
grant select, insert, update, delete on public.lumza_fcm_device_tokens to authenticated;
drop policy if exists "LUMZA users manage only their own FCM device tokens" on public.lumza_fcm_device_tokens;
create policy "LUMZA users manage only their own FCM device tokens"
on public.lumza_fcm_device_tokens for all to authenticated
using ((select auth.uid()) = user_id)
with check ((select auth.uid()) = user_id);
create index if not exists lumza_fcm_device_tokens_user_id_idx on public.lumza_fcm_device_tokens(user_id);

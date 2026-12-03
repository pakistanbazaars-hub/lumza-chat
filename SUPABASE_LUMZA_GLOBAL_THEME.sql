-- LUMZA global administrator-controlled app theme.
-- Applied to Supabase project qqatqulylmpfcmswnrjh on 2026-12-03.
alter table public.lumza_app_settings
  add column if not exists theme_config jsonb not null default
  '{"preset":"whatsapp","bg":"#080d10","panel":"#111b21","panel2":"#202c33","accent":"#25d366","accentSoft":"#a8e6bd","text":"#e9edef","muted":"#aebac1","line":"#2a3942","sent":"#005c4b","received":"#202c33","sentText":"#e9edef","receivedText":"#e9edef"}'::jsonb;

grant select on public.lumza_app_settings to authenticated;

do $$
begin
  if not exists (
    select 1 from pg_publication_tables
    where pubname='supabase_realtime'
      and schemaname='public'
      and tablename='lumza_app_settings'
  ) then
    alter publication supabase_realtime add table public.lumza_app_settings;
  end if;
end
$$;

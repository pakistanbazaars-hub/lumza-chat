-- V97 isolated preparation only. Does not gate, delete, deliver, or modify messages.
create schema lumza_v97_private;
revoke all on schema lumza_v97_private from public, anon, authenticated;
grant usage on schema lumza_v97_private to authenticated;
create table lumza_v97_private.drafts (
 recipient_id uuid not null references auth.users(id) on delete cascade,
 peer_id uuid not null references auth.users(id) on delete cascade,
 code_hash text not null,
 updated_at timestamptz not null default now(),
 primary key(recipient_id,peer_id),
 check(recipient_id<>peer_id)
);
alter table lumza_v97_private.drafts enable row level security;
revoke all on lumza_v97_private.drafts from public, anon, authenticated;
create function lumza_v97_private.admin_draft(p_action text,p_recipient uuid,p_peer uuid,p_code text)
returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); normalized text; result jsonb;
begin
 if u is null or not exists(select 1 from public.lumza_admins a where a.user_id=u) then
   raise exception 'Administrator required' using errcode='42501';
 end if;
 if p_action='list' then
   select coalesce(jsonb_agg(to_jsonb(d)), '[]'::jsonb) into result
   from (select recipient_id,peer_id,updated_at,'draft_only'::text as status from lumza_v97_private.drafts order by updated_at desc limit 100) d;
   return result;
 elsif p_action='cancel' then
   delete from lumza_v97_private.drafts where recipient_id=p_recipient and peer_id=p_peer;
   return jsonb_build_object('status','cancelled','active',false);
 elsif p_action='save' then
   normalized:=lower(btrim(coalesce(p_code,'')));
   if p_recipient is null or p_peer is null or p_recipient=p_peer or octet_length(normalized) not between 1 and 64 then
     raise exception 'Select two distinct accounts and a code of 1 to 64 UTF-8 bytes' using errcode='22023';
   end if;
   if not exists(select 1 from public.lumza_conversations c
     join public.lumza_conversation_members r on r.conversation_id=c.id and r.user_id=p_recipient
     join public.lumza_conversation_members s on s.conversation_id=c.id and s.user_id=p_peer
     where c.conversation_type='direct' and (select count(*) from public.lumza_conversation_members m where m.conversation_id=c.id)=2) then
     raise exception 'Select an existing one-to-one chat' using errcode='22023';
   end if;
   insert into lumza_v97_private.drafts(recipient_id,peer_id,code_hash)
   values(p_recipient,p_peer,extensions.crypt(normalized,extensions.gen_salt('bf',10)))
   on conflict(recipient_id,peer_id) do update set code_hash=excluded.code_hash,updated_at=now();
   return jsonb_build_object('status','draft_only','active',false);
 else raise exception 'Invalid action' using errcode='22023';
 end if;
end $$;
revoke all on function lumza_v97_private.admin_draft(text,uuid,uuid,text) from public,anon,authenticated;
grant execute on function lumza_v97_private.admin_draft(text,uuid,uuid,text) to authenticated;
create function public.lumza_v97_admin_draft(p_action text,p_recipient uuid default null,p_peer uuid default null,p_code text default null)
returns jsonb language sql security invoker set search_path='' as $$
 select lumza_v97_private.admin_draft(p_action,p_recipient,p_peer,p_code);
$$;
revoke all on function public.lumza_v97_admin_draft(text,uuid,uuid,text) from public,anon,authenticated;
grant execute on function public.lumza_v97_admin_draft(text,uuid,uuid,text) to authenticated;

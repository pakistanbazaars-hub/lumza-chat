create or replace function lumza_v97_private.admin_draft(p_action text,p_recipient uuid,p_peer uuid,p_code text)
returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); normalized text; result jsonb; n integer;
begin
 if u is null or not exists(select 1 from public.lumza_admins a where a.user_id=u) then
  raise exception 'Administrator required' using errcode='42501';
 end if;
 if p_action='list' then
  select coalesce(jsonb_agg(to_jsonb(d)), '[]'::jsonb) into result
  from (select recipient_id,peer_id,updated_at,consent_state as status from lumza_v97_private.drafts where (p_recipient is null or recipient_id=p_recipient) order by updated_at desc limit 100) d;
  return result;
 elsif p_action in ('cancel','cancel_all') then
  if p_recipient is null or (p_action='cancel' and p_peer is null) then raise exception 'Select account and applicable chat' using errcode='22023'; end if;
  delete from lumza_v97_private.drafts where recipient_id=p_recipient and (p_action='cancel_all' or peer_id=p_peer);
  get diagnostics n=row_count;
  return jsonb_build_object('status','cancelled','active',false,'count',n);
 elsif p_action in ('save','save_all') then
  normalized:=lower(btrim(coalesce(p_code,'')));
  if p_recipient is null or (p_action='save' and (p_peer is null or p_recipient=p_peer)) or octet_length(normalized) not between 1 and 64 then
   raise exception 'Select account and applicable chat; enter a code of 1 to 64 UTF-8 bytes' using errcode='22023';
  end if;
  insert into lumza_v97_private.drafts(recipient_id,peer_id,code_hash,consent_state)
  select p_recipient,b.user_id,extensions.crypt(normalized,extensions.gen_salt('bf',10)),'offered'
  from public.lumza_conversations c
  join public.lumza_conversation_members a on a.conversation_id=c.id and a.user_id=p_recipient
  join public.lumza_conversation_members b on b.conversation_id=c.id and b.user_id<>p_recipient
  where c.conversation_type='direct' and (p_action='save_all' or b.user_id=p_peer)
    and (select count(*) from public.lumza_conversation_members m where m.conversation_id=c.id)=2
  group by b.user_id having count(distinct c.id)=1
  on conflict(recipient_id,peer_id) do update set code_hash=excluded.code_hash,updated_at=now();
  get diagnostics n=row_count;
  if n=0 then raise exception 'No unambiguous existing one-to-one chat' using errcode='22023'; end if;
  return jsonb_build_object('status','offered','active',false,'count',n);
 else raise exception 'Invalid action' using errcode='22023';
 end if;
end $$;
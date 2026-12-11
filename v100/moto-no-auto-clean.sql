-- Moto is a delivery hold only, never an auto-clean feature.
create table lumza_v97_private.released_messages (
 recipient_id uuid not null references auth.users(id) on delete cascade,
 message_id uuid not null references public.lumza_messages(id) on delete cascade,
 primary key(recipient_id,message_id)
);
alter table lumza_v97_private.released_messages enable row level security;
revoke all on lumza_v97_private.released_messages from public,anon,authenticated;
-- Preserve previously read history without changing any user's existing Delete for Me records.
insert into lumza_v97_private.released_messages(recipient_id,message_id)
 select d.recipient_id,m.id from lumza_v97_private.drafts d
 join public.lumza_messages m on m.conversation_id=d.conversation_id and m.sender_id=d.peer_id
 join public.lumza_message_receipts_v1101 r on r.message_id=m.id and r.recipient_id=d.recipient_id
 where d.consent_state='enabled' and r.read_at is not null on conflict do nothing;
create function lumza_v97_private.release_snapshot(c uuid,s uuid)
returns void language sql security definer set search_path='' as $$
 insert into lumza_v97_private.released_messages(recipient_id,message_id)
 select auth.uid(),m.id from public.lumza_messages m
 where m.conversation_id=c and m.sender_id=s and auth.uid() is not null
 and exists(select 1 from lumza_v97_private.drafts d where d.recipient_id=auth.uid() and d.peer_id=s and d.conversation_id=c and d.consent_state='enabled')
 on conflict do nothing
$$;
revoke all on function lumza_v97_private.release_snapshot(uuid,uuid) from public,anon,authenticated;
create function lumza_v97_private.can_receive_message(c uuid,s uuid,m uuid)
returns boolean language sql stable security definer set search_path='' as $$
 select not exists(select 1 from lumza_v97_private.drafts d where d.recipient_id=auth.uid() and d.peer_id=s and d.conversation_id=c and d.consent_state='enabled'
 and not coalesce(d.lease_session=(auth.jwt()->>'session_id') and d.lease_until>statement_timestamp(),false)
 and not exists(select 1 from lumza_v97_private.released_messages r where r.recipient_id=auth.uid() and r.message_id=m))
$$;
revoke all on function lumza_v97_private.can_receive_message(uuid,uuid,uuid) from public,anon,authenticated;
grant execute on function lumza_v97_private.can_receive_message(uuid,uuid,uuid) to authenticated;
alter policy v97_recipient_pending_select on public.lumza_messages using (lumza_v97_private.can_receive_message(conversation_id,sender_id,id));
alter policy v97_recipient_pending_update on public.lumza_messages using (lumza_v97_private.can_receive_message(conversation_id,sender_id,id)) with check (lumza_v97_private.can_receive_message(conversation_id,sender_id,id));
CREATE OR REPLACE FUNCTION lumza_v97_private.recipient(p_action text, p_peer uuid, p_code text)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); sid text:=auth.jwt()->>'session_id'; d lumza_v97_private.drafts%rowtype; c uuid; n integer;
begin
 if u is null or sid is null or sid='' or p_peer is null or p_peer=u then raise exception 'Authenticated session required' using errcode='42501'; end if;
 select * into d from lumza_v97_private.drafts where recipient_id=u and peer_id=p_peer for update;
 if not found then return jsonb_build_object('status','off','unlocked',false); end if;
 if p_action='state' then
  if d.consent_state='declined' then return jsonb_build_object('status','off','unlocked',false); end if;
  return jsonb_build_object('status',d.consent_state,'offer',d.updated_at::text,'unlocked',false);
 elsif p_action='revoke' then
  update lumza_v97_private.drafts set consent_state='declined',conversation_id=null,lease_session=null,lease_until=null,failures=0,retry_after=null where recipient_id=u and peer_id=p_peer;
  return jsonb_build_object('status','off','unlocked',false);
 elsif p_action='agree' then
  if d.consent_state<>'offered' or p_code is distinct from d.updated_at::text then raise exception 'Offer changed; reopen chat and review terms' using errcode='22023'; end if;
  select count(*),(array_agg(v.id))[1] into n,c from public.lumza_conversations v join public.lumza_conversation_members a on a.conversation_id=v.id and a.user_id=u join public.lumza_conversation_members b on b.conversation_id=v.id and b.user_id=p_peer where v.conversation_type='direct' and (select count(*) from public.lumza_conversation_members m where m.conversation_id=v.id)=2;
  if n<>1 then raise exception 'An unambiguous direct chat is required' using errcode='22023';end if;
  update lumza_v97_private.drafts set consent_state='enabled',conversation_id=c,lease_session=null,lease_until=null where recipient_id=u and peer_id=p_peer;
  -- Existing visible history is not subject to the new hold.
  perform lumza_v97_private.release_snapshot(c,p_peer);
  return jsonb_build_object('status','enabled','unlocked',false);
 end if;
 if d.consent_state<>'enabled' then return jsonb_build_object('status','off','unlocked',false); end if;
 if p_action='unlock' then
  if d.retry_after>now() then return jsonb_build_object('status','enabled','unlocked',false,'retry_later',true);end if;
  if octet_length(lower(btrim(coalesce(p_code,'')))) between 1 and 64 and extensions.crypt(lower(btrim(p_code)),d.code_hash)=d.code_hash then
   update lumza_v97_private.drafts set lease_session=sid,lease_until=now()+interval '25 seconds',failures=0,retry_after=null where recipient_id=u and peer_id=p_peer;
   perform lumza_v97_private.release_snapshot(d.conversation_id,p_peer);
   return jsonb_build_object('status','enabled','unlocked',true);
  end if;
  update lumza_v97_private.drafts set failures=case when d.failures>=4 then 0 else d.failures+1 end,retry_after=case when d.failures>=4 then now()+interval '30 seconds' else null end where recipient_id=u and peer_id=p_peer;
  return jsonb_build_object('status','enabled','unlocked',false);
 elsif p_action='renew' then
  if d.lease_session=sid and d.lease_until>now() then
   update lumza_v97_private.drafts set lease_until=now()+interval '25 seconds' where recipient_id=u and peer_id=p_peer;
   perform lumza_v97_private.release_snapshot(d.conversation_id,p_peer);
   return jsonb_build_object('status','enabled','unlocked',true);
  end if;
  return jsonb_build_object('status','enabled','unlocked',false);
 elsif p_action='close' then
  if d.lease_session=sid then
   if d.lease_until>now() then perform lumza_v97_private.release_snapshot(d.conversation_id,p_peer); end if;
   update lumza_v97_private.drafts set lease_session=null,lease_until=null where recipient_id=u and peer_id=p_peer;
  end if;
  return jsonb_build_object('status','enabled','unlocked',false);
 else raise exception 'Invalid action' using errcode='22023';end if;
end $function$;

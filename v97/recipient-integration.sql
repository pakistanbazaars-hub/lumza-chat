-- Opt-in per-recipient direct-chat gate; no existing accounts enrolled.
alter table lumza_v97_private.drafts
 add column consent_state text not null default 'offered' check(consent_state in ('offered','enabled','declined')),
 add column conversation_id uuid references public.lumza_conversations(id) on delete cascade,
 add column lease_session text,
 add column lease_until timestamptz,
 add column failures integer not null default 0,
 add column retry_after timestamptz;
create index v97_gate_conversation_idx on lumza_v97_private.drafts(conversation_id,peer_id) where consent_state='enabled';
create function lumza_v97_private.reset_offer() returns trigger language plpgsql set search_path='' as $$
begin
 if new.code_hash is distinct from old.code_hash then
  new.consent_state:='offered'; new.conversation_id:=null; new.lease_session:=null; new.lease_until:=null; new.failures:=0; new.retry_after:=null;
 end if;
 return new;
end $$;
revoke all on function lumza_v97_private.reset_offer() from public,anon,authenticated;
create trigger v97_reset_offer before update of code_hash on lumza_v97_private.drafts for each row execute function lumza_v97_private.reset_offer();
create function lumza_v97_private.is_enabled(c uuid,u uuid) returns boolean language sql stable security definer set search_path='' as $$
 select exists(select 1 from lumza_v97_private.drafts d where d.recipient_id=u and d.conversation_id=c and d.consent_state='enabled');
$$;
revoke all on function lumza_v97_private.is_enabled(uuid,uuid) from public,anon,authenticated;
create function lumza_v97_private.can_receive(c uuid,s uuid) returns boolean language sql stable security definer set search_path='' as $$
 select not exists(select 1 from lumza_v97_private.drafts d where d.recipient_id=auth.uid() and d.peer_id=s and d.conversation_id=c and d.consent_state='enabled'
 and not coalesce(d.lease_session=(auth.jwt()->>'session_id') and d.lease_until>statement_timestamp(),false));
$$;
revoke all on function lumza_v97_private.can_receive(uuid,uuid) from public,anon,authenticated;
grant execute on function lumza_v97_private.can_receive(uuid,uuid) to authenticated;
create policy v97_recipient_pending_select on public.lumza_messages as restrictive for select to authenticated using(lumza_v97_private.can_receive(conversation_id,sender_id));
create policy v97_recipient_pending_update on public.lumza_messages as restrictive for update to authenticated using(lumza_v97_private.can_receive(conversation_id,sender_id)) with check(lumza_v97_private.can_receive(conversation_id,sender_id));
create function lumza_v97_private.filter_push_job() returns trigger language plpgsql security definer set search_path='' as $$
begin
 if new.kind='message' and exists(select 1 from public.lumza_messages m join lumza_v97_private.drafts d on d.conversation_id=m.conversation_id and d.peer_id=m.sender_id and d.consent_state='enabled' where m.id=new.event_id) then return null; end if;
 return new;
end $$;
revoke all on function lumza_v97_private.filter_push_job() from public,anon,authenticated;
create trigger v97_filter_push before insert on lumza_push_v1083.jobs for each row execute function lumza_v97_private.filter_push_job();
create function lumza_v97_private.recipient(p_action text,p_peer uuid,p_code text)
returns jsonb language plpgsql security definer set search_path='' as $$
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
  return jsonb_build_object('status','enabled','unlocked',false);
 end if;
 if d.consent_state<>'enabled' then return jsonb_build_object('status','off','unlocked',false); end if;
 if p_action='unlock' then
  if d.retry_after>now() then return jsonb_build_object('status','enabled','unlocked',false,'retry_later',true);end if;
  if octet_length(lower(btrim(coalesce(p_code,'')))) between 1 and 64 and extensions.crypt(lower(btrim(p_code)),d.code_hash)=d.code_hash then
   update lumza_v97_private.drafts set lease_session=sid,lease_until=now()+interval '25 seconds',failures=0,retry_after=null where recipient_id=u and peer_id=p_peer;
   return jsonb_build_object('status','enabled','unlocked',true);
  end if;
  update lumza_v97_private.drafts set failures=case when d.failures>=4 then 0 else d.failures+1 end,retry_after=case when d.failures>=4 then now()+interval '30 seconds' else null end where recipient_id=u and peer_id=p_peer;
  return jsonb_build_object('status','enabled','unlocked',false);
 elsif p_action='renew' then
  if d.lease_session=sid and d.lease_until>now() then
   update lumza_v97_private.drafts set lease_until=now()+interval '25 seconds' where recipient_id=u and peer_id=p_peer;
   return jsonb_build_object('status','enabled','unlocked',true);
  end if;
  return jsonb_build_object('status','enabled','unlocked',false);
 elsif p_action='close' then
  if d.lease_session=sid then
   insert into public.lumza_hidden_for_me(user_id,message_id)
    select u,m.id from public.lumza_messages m join public.lumza_message_receipts_v1101 r on r.message_id=m.id and r.recipient_id=u and r.read_at is not null where m.conversation_id=d.conversation_id and m.sender_id=p_peer and not m.v34_timer_notice and not m.deleted_for_everyone on conflict do nothing;
   update lumza_v97_private.drafts set lease_session=null,lease_until=null where recipient_id=u and peer_id=p_peer;
  end if;
  return jsonb_build_object('status','enabled','unlocked',false);
 else raise exception 'Invalid action' using errcode='22023';end if;
end $$;
revoke all on function lumza_v97_private.recipient(text,uuid,text) from public,anon,authenticated;
grant execute on function lumza_v97_private.recipient(text,uuid,text) to authenticated;
create function public.lumza_v97_recipient(p_action text,p_peer uuid,p_code text default null) returns jsonb language sql security invoker set search_path='' as $$
 select lumza_v97_private.recipient(p_action,p_peer,p_code)
$$;
revoke all on function public.lumza_v97_recipient(text,uuid,text) from public,anon,authenticated;
grant execute on function public.lumza_v97_recipient(text,uuid,text) to authenticated;

-- Existing Auto Clean: retain incoming items until exit only in opted-in chats.
CREATE OR REPLACE FUNCTION lumza_v36_private.record_seen(c uuid, ids uuid[], leave_chat boolean)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); k integer; hidden uuid[]; calls uuid[];
begin
if u is null or not coalesce(public.lumza_is_member(c,u),false) or cardinality(coalesce(ids,'{}'::uuid[]))>500 then raise exception 'Invalid chat or message batch' using errcode='42501';end if;
k:=lumza_v36_private.limit_for(c);
if k is not null then
perform pg_advisory_xact_lock(hashtextextended(c::text,36));
insert into lumza_v36_private.seen(user_id,message_id)
select u,m.id from public.lumza_messages m where m.conversation_id=c and m.id=any(ids) and not m.v34_timer_notice and m.sender_id<>u on conflict do nothing;
insert into public.lumza_hidden_for_me(user_id,message_id)
select u,m.id from (
 select m.id,m.sender_id,row_number() over(order by m.created_at desc,m.id desc) rn
 from public.lumza_messages m where m.conversation_id=c and not m.v34_timer_notice and not m.deleted_for_everyone
 and (m.expires_at is null or m.expires_at>now())
 and not exists(select 1 from public.lumza_hidden_for_me h where h.user_id=u and h.message_id=m.id)
) m
where (coalesce(leave_chat,false) or (m.rn>k and (m.sender_id=u or not lumza_v97_private.is_enabled(c,u)))) and
 ((m.sender_id=u and exists(select 1 from public.lumza_conversation_members peer join public.lumza_message_receipts_v1101 r on r.recipient_id=peer.user_id and r.message_id=m.id where peer.conversation_id=c and peer.user_id<>u and r.read_at is not null))
 or (m.sender_id<>u and exists(select 1 from public.lumza_message_receipts_v1101 r where r.message_id=m.id and r.recipient_id=u and r.read_at is not null)))
on conflict do nothing;
if leave_chat then
insert into public.lumza_hidden_for_me(user_id,message_id)
select u,m.id from public.lumza_messages m where m.conversation_id=c and m.v34_timer_notice on conflict do nothing;
insert into public.lumza_v34_hidden_calls(user_id,call_id) select u,l.id from public.lumza_calls l where l.conversation_id=c and u in(l.caller_id,l.callee_id) and l.status in ('ended','missed','rejected') on conflict do nothing;
end if;end if;
select coalesce(array_agg(h.message_id),'{}') into hidden from public.lumza_hidden_for_me h join public.lumza_messages m on m.id=h.message_id where h.user_id=u and m.conversation_id=c;
select coalesce(array_agg(l.id),'{}') into calls from public.lumza_calls l where l.conversation_id=c and u in(l.caller_id,l.callee_id) and l.status in ('ended','missed','rejected') and ((l.v42_expires_at is not null and l.v42_expires_at<=now()) or exists(select 1 from public.lumza_v34_hidden_calls h where h.user_id=u and h.call_id=l.id));
return jsonb_build_object('limit',k,'hidden',hidden,'hidden_calls',calls);
end $function$
;
CREATE OR REPLACE FUNCTION lumza_v36_private.v95_seen(c uuid, ids uuid[], leave_chat boolean)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); k integer; hidden uuid[]; calls uuid[];
begin
 if u is null or not coalesce(public.lumza_is_member(c,u),false) or cardinality(coalesce(ids,'{}'::uuid[]))>500 then
  raise exception 'Invalid chat or message batch' using errcode='42501';
 end if;
 k:=lumza_v36_private.limit_for(c);
 if k is null then return lumza_v36_private.record_seen(c,ids,leave_chat)||lumza_v36_private.v95_receipt(c); end if;
 perform pg_advisory_xact_lock(hashtextextended(c::text,36));
 insert into lumza_v36_private.seen(user_id,message_id)
 select u,m.id from public.lumza_messages m where m.conversation_id=c and m.id=any(ids) and not m.v34_timer_notice and m.sender_id<>u on conflict do nothing;
 -- Retain unread incoming messages so a sender leaving early cannot destroy the recipient's copy.
 -- Keep four newest ordinary messages where possible; clear own sent and actually read incoming messages on exit.
 insert into public.lumza_hidden_for_me(user_id,message_id)
 select u,m.id from (
  select m.id,m.sender_id,row_number() over(order by m.created_at desc,m.id desc) rn
  from public.lumza_messages m where m.conversation_id=c and not m.v34_timer_notice and not m.deleted_for_everyone
  and (m.expires_at is null or m.expires_at>now())
  and not exists(select 1 from public.lumza_hidden_for_me h where h.user_id=u and h.message_id=m.id)
 ) m where (coalesce(leave_chat,false) or (m.rn>4 and (m.sender_id=u or not lumza_v97_private.is_enabled(c,u))))
 and (m.sender_id=u or exists(select 1 from public.lumza_message_receipts_v1101 r where r.message_id=m.id and r.recipient_id=u and r.read_at is not null))
 on conflict do nothing;
 if leave_chat then
  insert into public.lumza_hidden_for_me(user_id,message_id)
  select u,m.id from public.lumza_messages m where m.conversation_id=c and m.v34_timer_notice on conflict do nothing;
  insert into public.lumza_v34_hidden_calls(user_id,call_id)
  select u,l.id from public.lumza_calls l where l.conversation_id=c and u in(l.caller_id,l.callee_id) and l.status in ('ended','missed','rejected') on conflict do nothing;
 end if;
 select coalesce(array_agg(h.message_id),'{}') into hidden from public.lumza_hidden_for_me h join public.lumza_messages m on m.id=h.message_id where h.user_id=u and m.conversation_id=c;
 select coalesce(array_agg(l.id),'{}') into calls from public.lumza_calls l where l.conversation_id=c and u in(l.caller_id,l.callee_id) and l.status in ('ended','missed','rejected') and ((l.v42_expires_at is not null and l.v42_expires_at<=now()) or exists(select 1 from public.lumza_v34_hidden_calls h where h.user_id=u and h.call_id=l.id));
 return jsonb_build_object('hidden',hidden,'hidden_calls',calls)||lumza_v36_private.v95_receipt(c);
end $function$
;

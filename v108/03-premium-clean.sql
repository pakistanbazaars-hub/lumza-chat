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
-- Active premium Auto Clean or accepted Message Code: hide only the sender's personal copy on exit.
if coalesce(leave_chat,false) and (k is not null or lumza_v97_private.is_enabled(c,u)) then
 perform pg_advisory_xact_lock(hashtextextended(c::text,36));
 insert into public.lumza_hidden_for_me(user_id,message_id)
 select u,m.id from public.lumza_messages m where m.conversation_id=c and m.sender_id=u and not m.v34_timer_notice and not m.deleted_for_everyone on conflict do nothing;
end if;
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
CREATE OR REPLACE FUNCTION lumza_v34_maintenance.purge_two_hour_history()
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare cutoff timestamptz := now()-interval '2 minutes'; m integer; a integer; c integer;
begin
 if not pg_try_advisory_xact_lock(18426012) then return jsonb_build_object('skipped',true); end if;
 insert into lumza_v34_maintenance.delete_permits(message_id,transaction_id)
 select x.id,txid_current() from public.lumza_messages x
 where x.created_at<=cutoff and (x.deleted_for_everyone is true or x.delivered_at<=cutoff)
 and not exists(select 1 from lumza_v97_private.drafts d where d.conversation_id=x.conversation_id and d.peer_id=x.sender_id and d.consent_state='enabled' and not exists(select 1 from lumza_v97_private.released_messages r where r.message_id=x.id and r.recipient_id=d.recipient_id))
 and (x.deleted_for_everyone is true or (x.expires_at is not null and x.expires_at<=now()) or (not lumza_v97_private.is_enabled(x.conversation_id,x.sender_id) and lumza_v36_private.limit_for(x.conversation_id) is null) or not exists(select 1 from public.lumza_conversation_members cm where cm.conversation_id=x.conversation_id and cm.user_id<>x.sender_id and not exists(select 1 from public.lumza_message_receipts_v1101 r where r.message_id=x.id and r.recipient_id=cm.user_id and r.read_at is not null)))
 and (x.deleted_for_everyone is true or not exists(select 1 from public.lumza_conversation_members cm where cm.conversation_id=x.conversation_id and cm.user_id<>x.sender_id and cm.joined_at<=x.created_at and not exists(select 1 from public.lumza_message_receipts_v1101 r where r.message_id=x.id and r.recipient_id=cm.user_id and r.delivered_at<=cutoff)))
 order by x.created_at,x.id limit 5000 for update of x skip locked
 on conflict(message_id) do update set transaction_id=excluded.transaction_id;
 delete from public.lumza_pinned_messages p using lumza_v34_maintenance.delete_permits d where d.transaction_id=txid_current() and p.message_id=d.message_id;
 delete from public.lumza_messages x using lumza_v34_maintenance.delete_permits d where d.transaction_id=txid_current() and x.id=d.message_id;
 get diagnostics m=row_count;
 delete from lumza_v34_maintenance.delete_permits where transaction_id=txid_current();
 delete from public.lumza_message_admin_archive z where coalesce(z.original_created_at,z.archived_at)<=cutoff and not exists(select 1 from public.lumza_messages x where x.id=z.original_message_id);
 get diagnostics a=row_count;
 delete from public.lumza_calls x where
 (coalesce(x.updated_at,x.created_at)<=cutoff and x.status in ('ended','missed','rejected'))
 or (x.status in ('accepted','ringing') and coalesce(x.updated_at,x.created_at)<=now()-interval '24 hours' and not exists(select 1 from public.lumza_call_signals s where s.call_id=x.id and s.created_at>now()-interval '2 hours'));
 get diagnostics c=row_count;
 return jsonb_build_object('messages',m,'archives',a,'calls',c);
end $function$
;

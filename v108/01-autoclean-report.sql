create table if not exists lumza_v97_private.v108_read_report (
 owner_id uuid not null references auth.users(id) on delete cascade,
 conversation_id uuid not null references public.lumza_conversations(id) on delete cascade,
 message_id uuid not null, sent_at timestamptz not null, state smallint not null check(state between 1 and 3),
 primary key(owner_id,conversation_id)
);
alter table lumza_v97_private.v108_read_report enable row level security;
revoke all on lumza_v97_private.v108_read_report from public,anon,authenticated;
create or replace function lumza_v97_private.v108_sent() returns trigger language plpgsql security definer set search_path='' as $$
begin
 if not new.v34_timer_notice and not new.deleted_for_everyone and lumza_v97_private.is_enabled(new.conversation_id,new.sender_id) then
 insert into lumza_v97_private.v108_read_report as t(owner_id,conversation_id,message_id,sent_at,state) values(new.sender_id,new.conversation_id,new.id,new.created_at,1)
 on conflict(owner_id,conversation_id) do update set message_id=excluded.message_id,sent_at=excluded.sent_at,state=1 where (excluded.sent_at,excluded.message_id)>(t.sent_at,t.message_id);
 end if;
 return new;
end $$;
revoke all on function lumza_v97_private.v108_sent() from public,anon,authenticated;
drop trigger if exists v108_report_sent on public.lumza_messages;
create trigger v108_report_sent after insert on public.lumza_messages for each row execute function lumza_v97_private.v108_sent();
create or replace function lumza_v97_private.v108_receipt() returns trigger language plpgsql security definer set search_path='' as $$
begin
 update lumza_v97_private.v108_read_report t set state=greatest(t.state,case when new.read_at is not null then 3 else 2 end)
 where t.message_id=new.message_id and t.owner_id<>new.recipient_id and exists(select 1 from public.lumza_conversation_members m where m.conversation_id=t.conversation_id and m.user_id=new.recipient_id)
 and lumza_v97_private.is_enabled(t.conversation_id,t.owner_id);
 return new;
end $$;
revoke all on function lumza_v97_private.v108_receipt() from public,anon,authenticated;
drop trigger if exists v108_report_receipt on public.lumza_message_receipts_v1101;
create trigger v108_report_receipt after insert or update on public.lumza_message_receipts_v1101 for each row execute function lumza_v97_private.v108_receipt();
create or replace function lumza_v97_private.v108_forget() returns trigger language plpgsql security definer set search_path='' as $$
begin
 if old.conversation_id is not null then
 if tg_op='DELETE' then
 delete from lumza_v97_private.v108_read_report where owner_id=old.recipient_id and conversation_id=old.conversation_id;
 elsif new.consent_state<>'enabled' or new.conversation_id is distinct from old.conversation_id then
 delete from lumza_v97_private.v108_read_report where owner_id=old.recipient_id and conversation_id=old.conversation_id;
 end if;
 end if;
 return null;
end $$;
revoke all on function lumza_v97_private.v108_forget() from public,anon,authenticated;
drop trigger if exists v108_report_forget on lumza_v97_private.drafts;
create trigger v108_report_forget after update or delete on lumza_v97_private.drafts for each row execute function lumza_v97_private.v108_forget();
create or replace function lumza_v97_private.v108_reports() returns jsonb language sql stable security definer set search_path='' as $$
select coalesce(jsonb_agg(jsonb_build_object('c',t.conversation_id,'id',t.message_id,'at',t.sent_at,'n',t.state)),'[]'::jsonb)
from lumza_v97_private.v108_read_report t where t.owner_id=auth.uid() and auth.uid() is not null and public.lumza_is_member(t.conversation_id,auth.uid()) and lumza_v97_private.is_enabled(t.conversation_id,auth.uid())
$$;
revoke all on function lumza_v97_private.v108_reports() from public,anon;
grant execute on function lumza_v97_private.v108_reports() to authenticated;
create or replace function public.lumza_v108_reports() returns jsonb language sql stable security invoker set search_path='' as $$ select lumza_v97_private.v108_reports() $$;
revoke all on function public.lumza_v108_reports() from public,anon;
grant execute on function public.lumza_v108_reports() to authenticated;
insert into lumza_v97_private.v108_read_report(owner_id,conversation_id,message_id,sent_at,state)
select distinct on (m.sender_id,m.conversation_id) m.sender_id,m.conversation_id,m.id,m.created_at,
 case when exists(select 1 from public.lumza_message_receipts_v1101 r where r.message_id=m.id and r.read_at is not null) then 3 when exists(select 1 from public.lumza_message_receipts_v1101 r where r.message_id=m.id) then 2 else 1 end
from public.lumza_messages m join lumza_v97_private.drafts d on d.conversation_id=m.conversation_id and d.recipient_id=m.sender_id and d.consent_state='enabled'
where not m.v34_timer_notice and not m.deleted_for_everyone order by m.sender_id,m.conversation_id,m.created_at desc,m.id desc on conflict do nothing;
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
-- Only the consenting code recipient's own outgoing messages are hidden on exit.
if coalesce(leave_chat,false) and lumza_v97_private.is_enabled(c,u) then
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
 and (x.deleted_for_everyone is true or (x.expires_at is not null and x.expires_at<=now()) or not lumza_v97_private.is_enabled(x.conversation_id,x.sender_id) or not exists(select 1 from public.lumza_conversation_members cm where cm.conversation_id=x.conversation_id and cm.user_id<>x.sender_id and not exists(select 1 from public.lumza_message_receipts_v1101 r where r.message_id=x.id and r.recipient_id=cm.user_id and r.read_at is not null)))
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

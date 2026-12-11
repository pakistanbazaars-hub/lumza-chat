-- V95 only: separate RPCs. V94 and earlier clients are unchanged.
create or replace function lumza_v36_private.v95_receipt(c uuid)
returns jsonb language plpgsql security definer set search_path to '' as $$
declare u uuid:=auth.uid(); k integer; receipt integer; latest uuid;
begin
 if u is null or not coalesce(public.lumza_is_member(c,u),false) then raise exception 'Invalid chat' using errcode='42501'; end if;
 k:=lumza_v36_private.limit_for(c);
 if k is null then return jsonb_build_object('conversation_id',c,'limit',null,'v95_receipt',0,'v95_checked_at',clock_timestamp()); end if;
 select coalesce(min(case when r.read_at is not null then 3 when r.delivered_at is not null then 2 else 1 end),0)
 into receipt
 from public.lumza_messages m
 join public.lumza_conversation_members peer on peer.conversation_id=c and peer.user_id<>u
 left join public.lumza_message_receipts_v1101 r on r.message_id=m.id and r.recipient_id=peer.user_id
 where m.conversation_id=c and m.sender_id=u and not m.v34_timer_notice and not m.deleted_for_everyone
 and (m.expires_at is null or m.expires_at>now());
 select m.id into latest from public.lumza_messages m where m.conversation_id=c and m.sender_id=u and not m.v34_timer_notice and not m.deleted_for_everyone
 and (m.expires_at is null or m.expires_at>now()) order by m.created_at desc,m.id desc limit 1;
 return jsonb_build_object('conversation_id',c,'limit',4,'v95_receipt',receipt,'v95_latest',latest,'v95_checked_at',clock_timestamp());
end $$;
create or replace function lumza_v36_private.v95_seen(c uuid, ids uuid[], leave_chat boolean)
returns jsonb language plpgsql security definer set search_path to '' as $$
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
 ) m where (coalesce(leave_chat,false) or m.rn>4)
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
end $$;
create or replace function public.lumza_v95_seen(p_conversation uuid,p_ids uuid[],p_leave boolean default false)
returns jsonb language sql security invoker set search_path to '' as $$
select lumza_v36_private.v95_seen(p_conversation,p_ids,p_leave)
$$;
create or replace function lumza_v36_private.v95_receipts(cs uuid[])
returns jsonb language plpgsql security definer set search_path to '' as $$
declare u uuid:=auth.uid(); result jsonb;
begin
 if u is null or cardinality(coalesce(cs,'{}'::uuid[]))>81 then raise exception 'Invalid receipt batch' using errcode='42501'; end if;
 select coalesce(jsonb_agg(lumza_v36_private.v95_receipt(c)),'[]'::jsonb) into result
 from (select distinct c from unnest(cs) t(c) where coalesce(public.lumza_is_member(c,u),false)) allowed;
 return result;
end $$;
create or replace function public.lumza_v95_receipts(p_conversations uuid[])
returns jsonb language sql security invoker set search_path to '' as $$
select lumza_v36_private.v95_receipts(p_conversations)
$$;
revoke all on function lumza_v36_private.v95_receipt(uuid),lumza_v36_private.v95_seen(uuid,uuid[],boolean),lumza_v36_private.v95_receipts(uuid[]) from public,anon;
grant execute on function lumza_v36_private.v95_seen(uuid,uuid[],boolean),lumza_v36_private.v95_receipts(uuid[]) to authenticated;
revoke all on function public.lumza_v95_seen(uuid,uuid[],boolean),public.lumza_v95_receipts(uuid[]) from public,anon;
grant execute on function public.lumza_v95_seen(uuid,uuid[],boolean),public.lumza_v95_receipts(uuid[]) to authenticated;

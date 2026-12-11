-- V95 candidate. Review and test in isolation before deploying.
-- Existing V94 public RPC and rules remain unchanged.
begin;
create or replace function lumza_v36_private.v95_seen(c uuid, ids uuid[], leave_chat boolean)
returns jsonb language plpgsql security definer set search_path to '' as $$
declare u uuid:=auth.uid(); k integer; out jsonb; receipt integer;
begin
 if u is null or not coalesce(public.lumza_is_member(c,u),false) or cardinality(coalesce(ids,'{}'::uuid[]))>500 then
  raise exception 'Invalid chat or message batch' using errcode='42501';
 end if;
 k:=lumza_v36_private.limit_for(c);
 if k is null then return lumza_v36_private.record_seen(c,ids,leave_chat); end if;
 perform pg_advisory_xact_lock(hashtextextended(c::text,36));
 -- Hide only own sent messages on exit, and older own messages while chatting.
 -- Do not delete message rows or alter the recipient's copy or receipts.
 insert into public.lumza_hidden_for_me(user_id,message_id)
 select u,m.id from (
  select m.id,m.sender_id,row_number() over(order by m.created_at desc,m.id desc) rn
  from public.lumza_messages m
  where m.conversation_id=c and not m.v34_timer_notice and not m.deleted_for_everyone
    and (m.expires_at is null or m.expires_at>now())
    and not exists(select 1 from public.lumza_hidden_for_me h where h.user_id=u and h.message_id=m.id)
 ) m where m.sender_id=u and (coalesce(leave_chat,false) or m.rn>k)
 on conflict do nothing;
 -- Retain existing incoming-read and call-history behavior.
 out:=lumza_v36_private.record_seen(c,ids,leave_chat);
 select coalesce(min(case when r.read_at is not null then 3 when r.delivered_at is not null then 2 else 1 end),0)
 into receipt
 from public.lumza_messages m
 join public.lumza_conversation_members peer on peer.conversation_id=c and peer.user_id<>u
 left join public.lumza_message_receipts_v1101 r on r.message_id=m.id and r.recipient_id=peer.user_id
 where m.conversation_id=c and m.sender_id=u and not m.v34_timer_notice and not m.deleted_for_everyone
 and (m.expires_at is null or m.expires_at>now());
 return out || jsonb_build_object('v95_receipt',receipt);
end $$;
revoke all on function lumza_v36_private.v95_seen(uuid,uuid[],boolean) from public,anon;
grant execute on function lumza_v36_private.v95_seen(uuid,uuid[],boolean) to authenticated;
create or replace function public.lumza_v95_seen(p_conversation uuid,p_ids uuid[],p_leave boolean default false)
returns jsonb language sql security invoker set search_path to '' as $$
select lumza_v36_private.v95_seen(p_conversation,p_ids,p_leave)
$$;
revoke all on function public.lumza_v95_seen(uuid,uuid[],boolean) from public,anon;
grant execute on function public.lumza_v95_seen(uuid,uuid[],boolean) to authenticated;
commit;

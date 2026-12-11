-- V96: Hi Sir reports the newest outgoing message, not unrelated older unread messages.
-- Preserve membership validation, Premium scope, and existing grants.
create or replace function lumza_v36_private.v95_receipt(c uuid)
returns jsonb language plpgsql security definer set search_path to '' as $$
declare u uuid:=auth.uid(); k integer; receipt integer; latest uuid;
begin
 if u is null or not coalesce(public.lumza_is_member(c,u),false) then
  raise exception 'Invalid chat' using errcode='42501';
 end if;
 k:=lumza_v36_private.limit_for(c);
 if k is null then
  return jsonb_build_object('conversation_id',c,'limit',null,'v95_receipt',0,'v95_checked_at',clock_timestamp());
 end if;
 select m.id into latest
 from public.lumza_messages m
 where m.conversation_id=c and m.sender_id=u
   and not m.v34_timer_notice and not m.deleted_for_everyone
   and (m.expires_at is null or m.expires_at>now())
 order by m.created_at desc,m.id desc limit 1;
 if latest is null then
  receipt:=0;
 else
  select coalesce(min(case when r.read_at is not null then 3
                            when r.delivered_at is not null then 2 else 1 end),1)
  into receipt
  from public.lumza_conversation_members peer
  left join public.lumza_message_receipts_v1101 r
    on r.message_id=latest and r.recipient_id=peer.user_id
  where peer.conversation_id=c and peer.user_id<>u;
 end if;
 return jsonb_build_object('conversation_id',c,'limit',4,'v95_receipt',receipt,
  'v95_latest',latest,'v95_checked_at',clock_timestamp());
end $$;

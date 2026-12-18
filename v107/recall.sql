alter table lumza_conf_v1081.members add column if not exists invite_expired boolean not null default false, add column if not exists recall_count integer not null default 0 check(recall_count between 0 and 2);
CREATE OR REPLACE FUNCTION lumza_conf_v1081.action(p_action text, p_room uuid, p_data jsonb)
 RETURNS jsonb
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); r lumza_conf_v1081.rooms%rowtype; m lumza_conf_v1081.members%rowtype; other uuid; g uuid; src uuid; k text; target uuid; targets uuid[]; after_seq bigint; item jsonb; result jsonb; src_peer uuid; cap integer:=6;
begin
 if u is null or not exists(select 1 from public.lumza_profiles where user_id=u) then raise exception 'Authentication required' using errcode='42501';end if;
 if p_action='inbox' then
  select coalesce(jsonb_agg(to_jsonb(x)),'[]'::jsonb) into result from (
   select a.room_id as id,rr.kind,rr.group_id,coalesce(c.group_name,p.display_name,'LUMZA call') as label,a.inviter_id,a.last_seen as invited_at,
    case when dc.caller_id=u or dc.callee_id=u then rr.source_call end as source_call
   from lumza_conf_v1081.members a join lumza_conf_v1081.rooms rr on rr.id=a.room_id left join public.lumza_conversations c on c.id=rr.group_id left join public.lumza_profiles p on p.user_id=a.inviter_id left join public.lumza_calls dc on dc.id=rr.source_call
   where a.user_id=u and a.state='invited' and a.last_seen>now()-interval '90 seconds'
   and rr.created_at>now()-interval '12 hours'
   and exists(select 1 from lumza_conf_v1081.members b where b.room_id=rr.id and b.state='joined' and b.last_seen>now()-interval '75 seconds')
   and (rr.group_id is null or exists(select 1 from public.lumza_conversation_members gm where gm.conversation_id=rr.group_id and gm.user_id=u))
   and lumza_contact_privacy_private.is_allowed(a.inviter_id,u)
   and coalesce((select incoming_calls_enabled from public.lumza_profiles where user_id=u),true)
   order by a.last_seen desc limit 10) x;
  return result;
 end if;
 if p_action in ('start','join') then perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(u::text,1081)); end if; if p_action='start' then
  k:=p_data->>'kind';g:=nullif(p_data->>'group_id','')::uuid;src:=nullif(p_data->>'source_call','')::uuid;
  if k is null or k not in ('audio','video') or (g is not null and src is not null) then raise exception 'Invalid call';end if;
  if g is not null and not exists(select 1 from public.lumza_conversations c join public.lumza_conversation_members gm on gm.conversation_id=c.id where c.id=g and c.conversation_type='group' and gm.user_id=u) then raise exception 'Not a group member' using errcode='42501';end if;
  if src is not null then perform pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended(src::text,1082)); if exists(select 1 from lumza_conf_v1081.rooms rr join lumza_conf_v1081.members mm on mm.room_id=rr.id where rr.source_call=src and mm.state='joined' and mm.last_seen>now()-interval '75 seconds') then raise exception 'A conference is already being prepared for this call';end if;
   select case when caller_id=u then callee_id else caller_id end into other from public.lumza_calls where id=src and status='accepted' and (caller_id=u or callee_id=u);
   if other is null then raise exception 'Active direct call not found';end if;
  end if;
  if exists(select 1 from lumza_conf_v1081.members a join lumza_conf_v1081.rooms rr on rr.id=a.room_id where a.user_id=u and a.state='joined' and a.last_seen>now()-interval '75 seconds' and rr.created_at>now()-interval '12 hours') then raise exception 'Conference already active';end if;
  delete from lumza_conf_v1081.rooms where created_at<now()-interval '12 hours';
  insert into lumza_conf_v1081.rooms(owner_id,group_id,source_call,kind) values(u,g,src,k) returning * into r;
  insert into lumza_conf_v1081.members(room_id,user_id,inviter_id,state) values(r.id,u,u,'joined');
  p_room:=r.id;
 else
  select * into r from lumza_conf_v1081.rooms where id=p_room and created_at>now()-interval '12 hours' for update;
  if not found then raise exception 'Conference unavailable';end if;
  select * into m from lumza_conf_v1081.members where room_id=r.id and user_id=u;
  if not found then raise exception 'Not invited' using errcode='42501';end if;
  if p_action in ('leave','decline') then
   update lumza_conf_v1081.members set state='left',last_seen=now(),invite_expired=false where room_id=r.id and user_id=u;
   return jsonb_build_object('ok',true);
  end if;
  if r.group_id is not null and not exists(select 1 from public.lumza_conversation_members gm where gm.conversation_id=r.group_id and gm.user_id=u) then raise exception 'Not a group member' using errcode='42501';end if;
  if p_action='join' then
   if m.state<>'invited' or m.last_seen<=now()-interval '90 seconds' or not exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.state='joined' and a.last_seen>now()-interval '75 seconds') then raise exception 'Invitation expired';end if;
   if not lumza_contact_privacy_private.is_allowed(m.inviter_id,u) or not coalesce((select incoming_calls_enabled from public.lumza_profiles where user_id=u),true) then raise exception 'Call permission restricted' using errcode='42501';end if;
   if exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.state='joined' and a.last_seen>now()-interval '75 seconds' and a.user_id<>u and (not lumza_contact_privacy_private.is_allowed(u,a.user_id) or not lumza_contact_privacy_private.is_allowed(a.user_id,u))) then raise exception 'Participant privacy restricted' using errcode='42501';end if;
   if exists(select 1 from lumza_conf_v1081.members a join lumza_conf_v1081.rooms rr on rr.id=a.room_id where a.user_id=u and a.room_id<>r.id and a.state='joined' and a.last_seen>now()-interval '75 seconds' and rr.created_at>now()-interval '12 hours') then raise exception 'Conference already active';end if;
   update lumza_conf_v1081.members set state='joined',last_seen=now(),invite_expired=false where room_id=r.id and user_id=u;
  elsif m.state<>'joined' or m.last_seen<=now()-interval '75 seconds' then raise exception 'Conference membership expired' using errcode='42501';
  end if;
 end if;
 update lumza_conf_v1081.members a set state='left',invite_expired=(a.state='invited' and a.last_seen<=now()-interval '90 seconds') where a.room_id=r.id and a.user_id<>u and ((a.state='joined' and a.last_seen<=now()-interval '75 seconds') or (a.state='invited' and a.last_seen<=now()-interval '90 seconds') or (r.group_id is not null and not exists(select 1 from public.lumza_conversation_members gm where gm.conversation_id=r.group_id and gm.user_id=a.user_id)));
 if p_action in ('start','invite') then
  if jsonb_typeof(p_data->'targets') is distinct from 'array' or jsonb_array_length(p_data->'targets')>cap then raise exception 'Select up to five contacts';end if;
  select coalesce(array_agg(distinct x::uuid),'{}'::uuid[]) into targets from jsonb_array_elements_text(p_data->'targets') x where x::uuid<>u;
  if other is not null and not (other=any(targets)) then targets:=array_append(targets,other);end if;
  if p_action='start' and cardinality(targets)=0 then raise exception 'Select contacts';end if;
  foreach target in array targets loop if exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.user_id=target and a.state='left') then raise exception 'A participant who left cannot rejoin this room; start a new conference if needed';end if;
   if exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.user_id=target and a.state in ('joined','invited')) then continue;end if;
   if (select count(*) from lumza_conf_v1081.members where room_id=r.id and state in ('joined','invited'))>=cap then raise exception 'Conference supports up to six participants';end if;
   if not exists(select 1 from public.lumza_profiles where user_id=target and coalesce(incoming_calls_enabled,true)) or not lumza_contact_privacy_private.is_allowed(u,target) or (r.group_id is not null and not exists(select 1 from public.lumza_conversation_members gm where gm.conversation_id=r.group_id and gm.user_id=target)) then raise exception 'A selected contact is not available for calls' using errcode='42501';end if;
   if exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.state in ('joined','invited') and a.user_id<>target and (not lumza_contact_privacy_private.is_allowed(a.user_id,target) or not lumza_contact_privacy_private.is_allowed(target,a.user_id))) then raise exception 'A selected contact has restricted communication' using errcode='42501';end if;
   insert into lumza_conf_v1081.members(room_id,user_id,inviter_id,state,last_seen) values(r.id,target,u,'invited',now()) on conflict(room_id,user_id) do nothing;
  end loop;
 elsif p_action='recall' then
 target:=nullif(p_data->>'target','')::uuid;
 if target is null or target=u then raise exception 'Invalid contact';end if;
 if not exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.user_id=target and a.inviter_id=u and a.recall_count<2 and ((a.state='invited' and a.last_seen<=now()-interval '60 seconds') or (a.state='left' and a.invite_expired))) then raise exception 'Recall unavailable';end if;
 if (select count(*) from lumza_conf_v1081.members where room_id=r.id and state in ('joined','invited') and user_id<>target)>=cap then raise exception 'Conference full';end if;
 if not exists(select 1 from public.lumza_profiles where user_id=target and coalesce(incoming_calls_enabled,true)) or not lumza_contact_privacy_private.is_allowed(u,target) or (r.group_id is not null and not exists(select 1 from public.lumza_conversation_members gm where gm.conversation_id=r.group_id and gm.user_id=target)) then raise exception 'Contact not available for calls' using errcode='42501';end if;
 if exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.state in ('joined','invited') and a.user_id<>target and (not lumza_contact_privacy_private.is_allowed(a.user_id,target) or not lumza_contact_privacy_private.is_allowed(target,a.user_id))) then raise exception 'Participant privacy restricted' using errcode='42501';end if;
 update lumza_conf_v1081.members set state='invited',last_seen=now(),invite_expired=false,recall_count=recall_count+1 where room_id=r.id and user_id=target;
 elsif p_action not in ('join','sync') then raise exception 'Unknown conference action';end if;
 update lumza_conf_v1081.members set last_seen=now() where room_id=r.id and user_id=u and state='joined';
 -- A privacy change ends the caller's media path instead of exposing blocked participants.
 if exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.state='joined' and a.user_id<>u and (not lumza_contact_privacy_private.is_allowed(u,a.user_id) or not lumza_contact_privacy_private.is_allowed(a.user_id,u))) then raise exception 'Conference privacy changed' using errcode='42501';end if;
 if p_action='sync' and p_data ? 'outbox' then
  if jsonb_typeof(p_data->'outbox') is distinct from 'array' or jsonb_array_length(p_data->'outbox')>60 or octet_length((p_data->'outbox')::text)>350000 then raise exception 'Invalid signal batch';end if;
  for item in select value from jsonb_array_elements(p_data->'outbox') loop
   target:=(item->>'to')::uuid;k:=item->>'kind';
   if k not in ('offer','answer','ice') or jsonb_typeof(item->'payload') is distinct from 'object' or octet_length((item->'payload')::text)>65000 then raise exception 'Invalid signal';end if;
   if target<>u and exists(select 1 from lumza_conf_v1081.members a where a.room_id=r.id and a.user_id=target and a.state='joined') then
    insert into lumza_conf_v1081.signals(room_id,sender_id,recipient_id,kind,payload) values(r.id,u,target,k,item->'payload');
   end if;
  end loop;
 end if;
 after_seq:=greatest(0,coalesce((p_data->>'after')::bigint,0));
 select case when caller_id=u then callee_id when callee_id=u then caller_id end into src_peer from public.lumza_calls where id=r.source_call;
 return jsonb_build_object('id',r.id,'kind',r.kind,'group_id',r.group_id,'source_call',case when src_peer is not null then r.source_call end,'source_peer',src_peer,'members',(
 select coalesce(jsonb_agg(jsonb_build_object('user_id',a.user_id,'state',a.state,'display_name',p.display_name,'avatar_url',p.avatar_url,'username',p.username,'invited_at',case when a.state='invited' or a.invite_expired then a.last_seen end,'can_recall',a.inviter_id=u and a.recall_count<2 and ((a.state='invited' and a.last_seen<=now()-interval '60 seconds') or (a.state='left' and a.invite_expired))) order by a.user_id),'[]'::jsonb) from lumza_conf_v1081.members a join public.lumza_profiles p on p.user_id=a.user_id where a.room_id=r.id and (a.state in ('invited','joined') or (a.state='left' and a.invite_expired and a.inviter_id=u))),
 'signals',(select coalesce(jsonb_agg(to_jsonb(s) order by s.seq),'[]'::jsonb) from (select seq,sender_id,kind,payload from lumza_conf_v1081.signals where room_id=r.id and recipient_id=u and seq>after_seq order by seq limit 250) s));
end $function$
;

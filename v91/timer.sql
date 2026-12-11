set local lock_timeout='3s';
CREATE OR REPLACE FUNCTION lumza_v35_private.effective_timer(c uuid)
 RETURNS integer
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$declare t integer;setter uuid;begin select seconds,updated_by into t,setter from public.lumza_v34_chat_timer where conversation_id=c;if not found then return 0;end if;if t in (300,420,600,1200,1800) and not lumza_v43_private.allowed(setter,'timer',c) then return 0;end if;return t;end $function$;
CREATE OR REPLACE FUNCTION public.lumza_v34_set_timer(p_conversation uuid, p_seconds integer)
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); old_secs integer; label text; st jsonb;
begin
 perform pg_advisory_xact_lock(hashtextextended(p_conversation::text,34));
 st:=public.lumza_v35_timer_state(p_conversation);old_secs:=(st->>'seconds')::integer;
 if p_seconds is null or p_seconds not in (0,300,420,600,1200,1800,3600,86400,172800,604800) then raise exception 'Invalid duration';end if;
 if p_seconds in (300,420,600,1200,1800) and not (st->>'special')::boolean then raise exception 'Special timer permission required' using errcode='42501';end if;
 if old_secs=p_seconds then return jsonb_build_object('seconds',p_seconds,'changed',false);end if;
 insert into public.lumza_v34_chat_timer(conversation_id,seconds,updated_by) values(p_conversation,p_seconds,u) on conflict(conversation_id) do update set seconds=excluded.seconds,updated_by=u,updated_at=now();
 label:=case p_seconds when 300 then '5 minutes' when 420 then '7 minutes' when 600 then '10 minutes' when 1200 then '20 minutes' when 1800 then '30 minutes' when 3600 then '1 hour' when 86400 then '24 hours' when 172800 then '2 days' when 604800 then '7 days' else 'Off' end;
 insert into public.lumza_messages(conversation_id,sender_id,body,v34_timer_notice) values(p_conversation,u,case when p_seconds=0 then 'Disappearing messages turned off.' else 'Disappearing messages turned on. New messages disappear after '||label||'.' end,true);
 return jsonb_build_object('seconds',p_seconds,'changed',true);
end;$function$;
CREATE OR REPLACE FUNCTION lumza_v35_private.guard_timer()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$begin if new.seconds in (300,420,600,1200,1800) and (auth.uid() is null or new.updated_by<>auth.uid() or not lumza_v43_private.allowed(auth.uid(),'timer',new.conversation_id)) then raise exception 'Select this number in Premium first' using errcode='42501';end if;return new;end $function$;
CREATE OR REPLACE FUNCTION lumza_v43_private.unlimited(u uuid, k text)
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$select k='timer' or lumza_v43_private.company(u) or coalesce((select unlimited from lumza_v43_private.limits where owner=u and kind=k),false)$function$;
CREATE OR REPLACE FUNCTION lumza_v43_private.allowed(u uuid, k text, c uuid)
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$select lumza_v43_private.approved(u,k) and exists(select 1 from public.lumza_conversations where id=c and conversation_type='direct') and exists(select 1 from public.lumza_conversation_members where conversation_id=c and user_id=u) and (k='timer' or exists(select 1 from public.lumza_conversation_members m join lumza_v43_private.numbers n on n.peer=m.user_id and n.owner=u and n.kind=k where m.conversation_id=c and m.user_id<>u))$function$;
alter table public.lumza_v34_chat_timer drop constraint lumza_v34_chat_timer_seconds_check, add constraint lumza_v34_chat_timer_seconds_check check (seconds in (0,300,420,600,1200,1800,3600,86400,172800,604800));

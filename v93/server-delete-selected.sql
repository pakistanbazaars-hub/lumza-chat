-- V93 server-only optimization for Delete for Me. No message data migration.
set local lock_timeout='2s';
CREATE OR REPLACE FUNCTION public.lumza_clear_history_v1020(p_conversation uuid, p_mode text, p_keep uuid[] DEFAULT '{}'::uuid[], p_cutoff timestamp with time zone DEFAULT NULL::timestamp with time zone, p_ids uuid[] DEFAULT '{}'::uuid[])
 RETURNS jsonb
 LANGUAGE plpgsql
 SET search_path TO ''
AS $function$
declare u uuid:=auth.uid(); cutoff timestamptz; n integer;
begin
 if u is null or not coalesce(public.lumza_is_member(p_conversation,u),false) then raise exception 'Not a conversation member' using errcode='42501'; end if;
 if p_mode is null or p_mode not in ('all','media','ids') then raise exception 'Invalid clear mode'; end if;
 cutoff:=least(coalesce(p_cutoff,statement_timestamp()),statement_timestamp());
 if p_mode='ids' then
 insert into public.lumza_hidden_for_me(user_id,message_id)
 select u,m.id from public.lumza_messages m
 where m.conversation_id=p_conversation
 and m.created_at<=cutoff
 and m.id=any(coalesce(p_ids,'{}'::uuid[]))
 and not (m.id=any(coalesce(p_keep,'{}'::uuid[])))
 on conflict(user_id,message_id) do nothing;
 get diagnostics n=row_count;
 else
 insert into public.lumza_hidden_for_me(user_id,message_id)
 select u,m.id from public.lumza_messages m where m.conversation_id=p_conversation
 and m.created_at<=cutoff
 and not (m.id=any(coalesce(p_keep,'{}'::uuid[])))
 and (p_mode='all' or (p_mode='media' and (nullif(m.media_url,'') is not null or nullif(m.media_type,'') is not null or nullif(m.media_name,'') is not null)) or (p_mode='ids' and m.id=any(coalesce(p_ids,'{}'::uuid[]))))
 on conflict(user_id,message_id) do nothing;
 get diagnostics n=row_count;
 end if;
 return jsonb_build_object('count',n,'cutoff',cutoff);
end;$function$;

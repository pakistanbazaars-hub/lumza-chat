create or replace function lumza_v97_private.admin_simple(p_action text,p_recipient text default null,p_sender text default null,p_code text default null,p_recipient_id uuid default null,p_peer_id uuid default null)
returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); r uuid; s uuid; n integer; term text; result jsonb;
begin
 if u is null or not exists(select 1 from public.lumza_admins a where a.user_id=u) then raise exception 'Administrator required' using errcode='42501'; end if;
 if p_action='list' then
  select coalesce(jsonb_agg(to_jsonb(x)),'[]'::jsonb) into result from (
   select d.recipient_id,d.peer_id,d.consent_state as status,d.updated_at,
    rp.display_name as recipient_name,sp.display_name as sender_name,
    coalesce(rv.agent_number,rm.phone_e164,rp.username) as recipient_number,
    coalesce(sv.agent_number,sm.phone_e164,sp.username) as sender_number
   from lumza_v97_private.drafts d
   join public.lumza_profiles rp on rp.user_id=d.recipient_id join public.lumza_profiles sp on sp.user_id=d.peer_id
   left join public.lumza_verified_agents rv on rv.user_id=d.recipient_id left join public.lumza_verified_agents sv on sv.user_id=d.peer_id
   left join public.lumza_auth_phone_map rm on rm.user_id=d.recipient_id left join public.lumza_auth_phone_map sm on sm.user_id=d.peer_id
   order by d.updated_at desc limit 200
  ) x; return result;
 end if;
 if p_action not in ('enable','edit','disable','delete') then raise exception 'Invalid action'; end if;
 if p_recipient_id is not null and p_peer_id is not null and p_action in ('disable','delete','edit') then
   r:=p_recipient_id;s:=p_peer_id;
   if not exists(select 1 from lumza_v97_private.drafts d where d.recipient_id=r and d.peer_id=s) then raise exception 'Saved setting not found'; end if;
 else
  term:=lower(btrim(coalesce(p_recipient,'')));
  if term='' then raise exception 'Enter recipient number or exact name'; end if;
  select count(*),(array_agg(x.user_id))[1] into n,r from (select distinct p.user_id from public.lumza_profiles p left join public.lumza_verified_agents v on v.user_id=p.user_id left join public.lumza_auth_phone_map m on m.user_id=p.user_id where lower(p.display_name)=term or lower(p.username)=term or lower(v.agent_number)=term or (term ~ '^[+0-9 ()-]+$' and regexp_replace(term,'[^0-9]','','g')<>'' and regexp_replace(coalesce(m.phone_e164,''),'[^0-9]','','g')=regexp_replace(term,'[^0-9]','','g'))) x;
  if n<>1 then raise exception 'Recipient number/name must match exactly one account (matches: %)',n; end if;
  term:=lower(btrim(coalesce(p_sender,'')));
  if term='' then raise exception 'Enter sender number'; end if;
  select count(*),(array_agg(x.user_id))[1] into n,s from (select distinct p.user_id from public.lumza_profiles p left join public.lumza_verified_agents v on v.user_id=p.user_id left join public.lumza_auth_phone_map m on m.user_id=p.user_id where lower(p.display_name)=term or lower(p.username)=term or lower(v.agent_number)=term or (term ~ '^[+0-9 ()-]+$' and regexp_replace(term,'[^0-9]','','g')<>'' and regexp_replace(coalesce(m.phone_e164,''),'[^0-9]','','g')=regexp_replace(term,'[^0-9]','','g'))) x;
  if n<>1 then raise exception 'Sender number/name must match exactly one account (matches: %)',n; end if;
 end if;
 if r=s then raise exception 'Choose two different accounts'; end if;
 if p_action in ('enable','edit') then return lumza_v97_private.admin_draft('save',r,s,p_code); end if;
 if p_action='disable' then
  update lumza_v97_private.drafts set consent_state='declined',conversation_id=null,lease_session=null,lease_until=null,failures=0,retry_after=null,updated_at=now() where recipient_id=r and peer_id=s;
  get diagnostics n=row_count;
  if n=0 then raise exception 'No saved setting for these numbers'; end if;
  return jsonb_build_object('status','disabled','count',n);
 end if;
 return lumza_v97_private.admin_draft('cancel',r,s,null);
end $$;
revoke all on function lumza_v97_private.admin_simple(text,text,text,text,uuid,uuid) from public,anon,authenticated;
grant execute on function lumza_v97_private.admin_simple(text,text,text,text,uuid,uuid) to authenticated;
create or replace function public.lumza_v99_admin_simple(p_action text,p_recipient text default null,p_sender text default null,p_code text default null,p_recipient_id uuid default null,p_peer_id uuid default null) returns jsonb language sql security invoker set search_path='' as $$ select lumza_v97_private.admin_simple(p_action,p_recipient,p_sender,p_code,p_recipient_id,p_peer_id) $$;
revoke all on function public.lumza_v99_admin_simple(text,text,text,text,uuid,uuid) from public,anon,authenticated;
grant execute on function public.lumza_v99_admin_simple(text,text,text,text,uuid,uuid) to authenticated;
-- Authenticated recipient-only chat composer command. Never sends the matching code as a message.
create or replace function lumza_v97_private.composer_command(p_peer uuid,p_text text)
returns jsonb language plpgsql security definer set search_path='' as $$
declare u uuid:=auth.uid(); d lumza_v97_private.drafts%rowtype; t text:=lower(btrim(coalesce(p_text,''))); out jsonb;
begin
 if u is null or coalesce(auth.jwt()->>'session_id','')='' or p_peer is null or p_peer=u then
  raise exception 'Authenticated session required' using errcode='42501';
 end if;
 select * into d from lumza_v97_private.drafts where recipient_id=u and peer_id=p_peer and consent_state='enabled' for update;
 if not found or octet_length(t) not between 1 and 64 then return jsonb_build_object('consumed',false); end if;
 -- Nonmatching normal chat text is not a failed password attempt.
 if extensions.crypt(t,d.code_hash) is distinct from d.code_hash then return jsonb_build_object('consumed',false); end if;
 out:=lumza_v97_private.recipient('unlock',p_peer,t);
 return out || jsonb_build_object('consumed',true);
end $$;
revoke all on function lumza_v97_private.composer_command(uuid,text) from public,anon,authenticated;
grant execute on function lumza_v97_private.composer_command(uuid,text) to authenticated;
create or replace function public.lumza_v99_composer_command(p_peer uuid,p_text text)
returns jsonb language sql security invoker set search_path='' as $$
 select lumza_v97_private.composer_command(p_peer,p_text)
$$;
revoke all on function public.lumza_v99_composer_command(uuid,text) from public,anon,authenticated;
grant execute on function public.lumza_v99_composer_command(uuid,text) to authenticated;
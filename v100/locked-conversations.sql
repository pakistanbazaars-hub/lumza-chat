-- Return only the signed-in recipient's consented message-lock conversation IDs.
create or replace function lumza_v97_private.locked_conversations()
returns uuid[] language sql stable security definer set search_path='' as $$
 select coalesce(array_agg(distinct d.conversation_id),'{}'::uuid[]) from lumza_v97_private.drafts d
 where d.recipient_id=auth.uid() and auth.uid() is not null and d.consent_state='enabled' and d.conversation_id is not null
$$;
revoke all on function lumza_v97_private.locked_conversations() from public,anon,authenticated;
grant execute on function lumza_v97_private.locked_conversations() to authenticated;
create or replace function public.lumza_v100_locked_conversations()
returns uuid[] language sql stable security invoker set search_path='' as $$ select lumza_v97_private.locked_conversations() $$;
revoke all on function public.lumza_v100_locked_conversations() from public,anon,authenticated;
grant execute on function public.lumza_v100_locked_conversations() to authenticated;
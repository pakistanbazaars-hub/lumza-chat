-- LUMZA audio/video calling: least-privilege database access.
-- Applied to Supabase project qqatqulylmpfcmswnrjh on 2026-12-03.
-- Existing lumza_calls and lumza_call_signals tables are retained.
-- Both tables are already members of the supabase_realtime publication.

grant select, insert on table public.lumza_calls to authenticated;
grant update (status, answer, updated_at) on table public.lumza_calls to authenticated;
grant select, insert on table public.lumza_call_signals to authenticated;

drop policy if exists "lumza_calls_insert_caller" on public.lumza_calls;
drop policy if exists "lumza_calls_read_participants" on public.lumza_calls;
drop policy if exists "lumza_calls_update_participants" on public.lumza_calls;
drop policy if exists "lumza_call_signals_insert_sender" on public.lumza_call_signals;
drop policy if exists "lumza_call_signals_read_participants" on public.lumza_call_signals;

drop policy if exists "LUMZA call participants can read calls" on public.lumza_calls;
create policy "LUMZA call participants can read calls"
on public.lumza_calls for select to authenticated
using ((select auth.uid()) = caller_id or (select auth.uid()) = callee_id);

drop policy if exists "LUMZA users can start calls in shared direct chats" on public.lumza_calls;
create policy "LUMZA users can start calls in shared direct chats"
on public.lumza_calls for insert to authenticated
with check (
  caller_id = (select auth.uid())
  and caller_id <> callee_id
  and status = 'ringing'
  and exists (
    select 1 from public.lumza_conversations c
    where c.id = lumza_calls.conversation_id
      and c.conversation_type = 'direct'
  )
  and exists (
    select 1 from public.lumza_conversation_members m
    where m.conversation_id = lumza_calls.conversation_id
      and m.user_id = lumza_calls.caller_id
  )
  and exists (
    select 1 from public.lumza_conversation_members m
    where m.conversation_id = lumza_calls.conversation_id
      and m.user_id = lumza_calls.callee_id
  )
);

drop policy if exists "LUMZA participants can update call status and answer" on public.lumza_calls;
create policy "LUMZA participants can update call status and answer"
on public.lumza_calls for update to authenticated
using ((select auth.uid()) = caller_id or (select auth.uid()) = callee_id)
with check ((select auth.uid()) = caller_id or (select auth.uid()) = callee_id);

drop policy if exists "LUMZA call participants can read their signals" on public.lumza_call_signals;
create policy "LUMZA call participants can read their signals"
on public.lumza_call_signals for select to authenticated
using ((select auth.uid()) = sender_id or (select auth.uid()) = recipient_id);

drop policy if exists "LUMZA call participants can send signals to each other" on public.lumza_call_signals;
create policy "LUMZA call participants can send signals to each other"
on public.lumza_call_signals for insert to authenticated
with check (
  sender_id = (select auth.uid())
  and sender_id <> recipient_id
  and exists (
    select 1 from public.lumza_calls c
    where c.id = call_id
      and c.status in ('ringing', 'accepted')
      and (
        (c.caller_id = sender_id and c.callee_id = recipient_id)
        or (c.callee_id = sender_id and c.caller_id = recipient_id)
      )
  )
);

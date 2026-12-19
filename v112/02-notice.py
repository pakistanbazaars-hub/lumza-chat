from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(old,new):
 global s
 assert s.count(old)==1,(old[:120],s.count(old))
 s=s.replace(old,new,1)
# Preserve verified notification route options through the existing locked-chat wrapper.
rep("const oldOpen=openChat;openChat=async function(u,g){const k=keyFor(u,g);","const oldOpen=openChat;openChat=async function(u,g,options){const k=keyFor(u,g);")
rep("return oldOpen.call(this,u,g)};","return oldOpen.call(this,u,g,options)};")
rep("let conversationId=groupConversation?.id||await resolveDirectConversationId(user.user_id);","let conversationId=groupConversation?.id||(routeOptions?.verifiedRoute&&f55Uuid(routeOptions.cid)?routeOptions.cid:await resolveDirectConversationId(user.user_id));")
# Open once, fetch the actual message IDs using existing RLS, never copy notification
# text into the conversation or acknowledge an unseen message.
start=s.index("async function fV17OpenNotice(c,owner){")
end=s.index("\nfunction fV17BindNoticeGestures",start)
old=s[start:end]
assert old.count("fV17Dismiss(c,owner)")==2
s=s[:start]+old.replace("async function fV17OpenNotice(","async function v112OriginalNotice(")+r"""
let v112NoticeTask=null,v112NoticeEpoch=0;
const v112Delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function v112NoticeScope(owner,cid,peerId,token){
 return me?.id===owner&&chatHistoryOpen&&activeConversation===cid&&chatLoadToken===token&&!document.hidden&&!window.v46Hidden?.()&&!f1058Blocked(peerId,cid)&&!f1058HiddenPeer(peerId,cid);
}
async function v112LoadNoticeRows(owner,cid,peerId,ids,token,alive){
 const live=()=>alive()&&v112NoticeScope(owner,cid,peerId,token);
 const pending=window.v67PendingClean?.(cid,owner);if(pending)await pending.catch(()=>{});
 if(!live())return false;
 await f1020ImportLegacy(owner,cid);if(!live())return false;
 let scrolled=false;
 for(const pause of [0,300,700,1400,2400,4000]){
  if(pause)await v112Delay(pause);if(!live())return false;
  const missing=ids.filter(id=>!$('messages').querySelector('[data-msg="'+id+'"]'));
  if(!missing.length)return true;
  try{
   const {data,error}=await sb.from('lumza_messages').select('*').eq('conversation_id',cid).in('id',missing).abortSignal(AbortSignal.timeout(4000));
   if(error||!live())continue;
   const rows=(data||[]).filter(m=>m.sender_id===peerId&&m.conversation_id===cid&&missing.includes(m.id)&&!f1013Hidden(m,owner)&&!m.deleted_for_everyone&&!m.v34_timer_notice);
   for(const m of rows){if(!live())return false;await appendMessage(m,{silent:true,history:true});if(!live())return false;v67QueueMedia(m);}
   if(rows.length){void markMessagesDelivered(rows).catch(console.warn);if(!scrolled){const last=rows.at(-1),el=$('messages').querySelector('[data-msg="'+last.id+'"]');if(el){el.scrollIntoView({block:'nearest'});scrolled=true;}}}
   if(ids.every(id=>$('messages').querySelector('[data-msg="'+id+'"]')))return true;
  }catch(e){console.warn('Notification message fetch:',e.message);}
 }
 return false;
}
async function fV17OpenNotice(c,owner){
 if(c?.kind!=='message'||!f55Uuid(c?.cid)||!f55Uuid(c?.uid))return v112OriginalNotice(c,owner);
 if(!fV17NoticeAllowed(c,owner)||window.v46Hidden?.())return;
 const ids=[...new Set((c.entries||[]).map(x=>x.id).filter(f55Uuid))];
 if(!ids.length)return v112OriginalNotice(c,owner);
 if(v112NoticeTask?.key===c.key&&v112NoticeTask.owner===owner)return v112NoticeTask.promise;
 const epoch=++v112NoticeEpoch,startToken=chatLoadToken;
 const live=()=>epoch===v112NoticeEpoch&&me?.id===owner&&!document.hidden&&!window.v46Hidden?.();
 const t={key:c.key,owner,promise:null};v112NoticeTask=t;
 t.promise=(async()=>{
  try{
   // The server confirms the exact conversation and its participants, not a stale directory guess.
   const [g,members]=await Promise.all([
    sb.from('lumza_conversations').select('*').eq('id',c.cid).maybeSingle().abortSignal(AbortSignal.timeout(4500)),
    sb.from('lumza_conversation_members').select('user_id').eq('conversation_id',c.cid).abortSignal(AbortSignal.timeout(4500))
   ]);
   if(!live()||chatLoadToken!==startToken||!fV17NoticeAllowed(c,owner)||g.error||members.error||!g.data||!members.data?.some(x=>x.user_id===owner)||!members.data?.some(x=>x.user_id===c.uid))return;
   const group=g.data.conversation_type==='group';
   if(group?window.f76IsHidden?.(null,g.data):window.f76IsHidden?.({user_id:c.uid},null))return;
   if(!group&&members.data.length!==2)return;
   const u=group?{user_id:'group:'+c.cid,group:true,group_name:g.data.group_name}:(cachedDirectory||[]).find(x=>x.user_id===c.uid)||{user_id:c.uid};
   chatOrderCache.byConversation[c.cid]=g.data;
   if(!group)chatOrderCache.byPeer[c.uid]=c.cid;
   if(!(chatHistoryOpen&&activeConversation===c.cid)){
    let finished=false;const opening=Promise.resolve(openChat(u,group?g.data:null,{verifiedRoute:true,cid:c.cid}));opening.then(()=>finished=true,()=>finished=true);
    // Don't wait for unrelated profile/history requests once the verified chat is active.
    const until=Date.now()+10000;
    while(live()&&!finished&&activeConversation!==c.cid&&Date.now()<until)await v112Delay(40);
   }
   if(!live()||activeConversation!==c.cid||!chatHistoryOpen)return;
   const token=chatLoadToken;f1057Render();
   await v112LoadNoticeRows(owner,c.cid,c.uid,ids,token,live);
   // Only the existing actual-visible/read path clears the notification.
  }catch(e){console.warn('Notification navigation:',e.message);}
  finally{if(v112NoticeTask===t)v112NoticeTask=null;}
 })();
 return t.promise;
}
"""+s[end:]
# Hide the card only while its actual chat is open so it cannot obscure the incoming message.
# Keep it in memory until the existing Read code removes it, and restore it on exit if unread.
rep("for(const c of [...f1057Cards.values()].reverse()){if(f1058Blocked(c.uid,c.cid))","for(const c of [...f1057Cards.values()].reverse()){if(c.kind==='message'&&c.cid===activeConversation&&chatHistoryOpen&&document.body.classList.contains('chat-mode'))continue;if(f1058Blocked(c.uid,c.cid))")
rep("function f1057Render(){","new MutationObserver(()=>{if(f1057Cards.size)f1057Render();}).observe(document.body,{attributes:true,attributeFilter:['class']});\nfunction f1057Render(){")
# Bounded, faster recovery for failed initial message loads; never retry after leaving.
start=s.index("function v67RetryInbox(owner,cid,token){")
end=s.index("\n",start)
assert "setTimeout(retry,3000)" in s[start:end]
s=s[:start]+"""function v67RetryInbox(owner,cid,token){
 const key=owner+'|'+cid+'|'+token,prev=v67Retry.get(key)||{count:0,timer:0};
 if(prev.timer||prev.count>=3)return;
 prev.count++;prev.timer=setTimeout(()=>{prev.timer=0;if(me?.id===owner&&activeConversation===cid&&chatLoadToken===token&&chatHistoryOpen&&!document.hidden)void loadMessages().catch(console.warn);else v67Retry.delete(key);},[350,900,1800][prev.count-1]);
 v67Retry.set(key,prev);while(v67Retry.size>100){const oldest=v67Retry.keys().next().value;clearTimeout(v67Retry.get(oldest)?.timer);v67Retry.delete(oldest);}
}"""+s[end:]
rep("return;}if(!valid())return;\n const anchor=viewport.follow?null:f1140Anchor(pane);","return;}if(!valid())return;\n const retryKey=owner+'|'+conv+'|'+token;clearTimeout(v67Retry.get(retryKey)?.timer);v67Retry.delete(retryKey);\n const anchor=viewport.follow?null:f1140Anchor(pane);")
# Use the same exact-ID recovery after web-push message navigation (normal authenticated route).
rep("if(g.conversation_type==='group'){clickPending=null;await openChat({user_id:'group:'+g.id,group:true,group_name:g.group_name},g);}else{const uid=membership.find(x=>x.user_id!==owner)?.user_id;","if(g.conversation_type==='group'){clickPending=null;await openChat({user_id:'group:'+g.id,group:true,group_name:g.group_name},g,{verifiedRoute:true,cid:g.id});}else{const uid=membership.find(x=>x.user_id!==owner)?.user_id;")
rep("clickPending=null;if(u&&me?.id===owner)await openChat(u);}}else clickPending=null;","clickPending=null;if(u&&me?.id===owner){chatOrderCache.byPeer[uid]=g.id;chatOrderCache.byConversation[g.id]=g;await openChat(u,null,{verifiedRoute:true,cid:g.id});if(uuid(p.id)&&activeConversation===g.id)void v112LoadNoticeRows(owner,g.id,uid,[p.id],chatLoadToken,()=>me?.id===owner);}}}else clickPending=null;")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v112Notice' in raw or 'v112LoadNoticeRows' in raw or 'function v67RetryInbox' in raw or 'routeOptions?.cid' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
print('V112 point 02: verified notice routing, exact message fetch and bounded retry',flush=True)

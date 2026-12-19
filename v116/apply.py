from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:130],s.count(a))
 s=s.replace(a,b,1)
# Main Chats is a root, not a history entry above Select Contact.
rep(""" if(pushHistory&&view!==currentAppView)f26History("pushState",{lumzaRoot:true,lumzaView:view,f1094PageEntry:true},'',location.href);
 currentAppView=view;""",""" if(view!==currentAppView){
  window.v116ResetExit?.();
  if(view==='chatsView'&&(pushHistory||currentAppView==='contactsView')){
   f26History('replaceState',{lumzaRoot:true,lumzaView:'chatsView'},'',location.href);
  }else if(pushHistory)f26History("pushState",{lumzaRoot:true,lumzaView:view,f1094PageEntry:true},'',location.href);
 }
 currentAppView=view;""")
rep("q('f11back').onclick=()=>history.back();","q('f11back').onclick=()=>{activateAppView('chatsView',false);f26History('replaceState',{lumzaRoot:true,lumzaView:'chatsView'},'',location.href);};")
# Never reopen a stale Select Contact page when an idle Home receives popstate.
rep("window.addEventListener('popstate',e=>{if(window.v36ClosePremium?.())","window.addEventListener('popstate',e=>{if(currentAppView==='chatsView'&&!chatHistoryOpen&&e.state?.lumzaView==='contactsView'&&!document.querySelector('dialog[open]')&&!activeCall&&!window.v46Hidden?.()){e.stopImmediatePropagation();f26History('replaceState',{lumzaRoot:true,lumzaView:'chatsView'},'',location.href);return;}if(window.v36ClosePremium?.())")
# Only change the final native Back decision after the existing dialog, lock,
# calculator, call, attachment, media and admin handlers have had priority.
rep(" let pending=false;window.f1150ClearNativePending=()=>{pending=false;};",""" let pending=false,exitAt=0,exitOwner='',exitTimer=null;
 const home=()=>!!me?.id&&currentAppView==='chatsView'&&!chatHistoryOpen&&q('chatArea')&&!q('chatArea').classList.contains('hidden');
 function resetExit(){exitAt=0;exitOwner='';clearTimeout(exitTimer);q('v116ExitToast')?.remove();}
 window.v116ResetExit=resetExit;
 document.addEventListener('visibilitychange',resetExit);
 document.addEventListener('pointerdown',resetExit,{capture:true,passive:true});
 function homeBack(){
  const now=Date.now(),owner=me.id;
  if(exitAt&&exitOwner===owner&&now-exitAt<=2000){resetExit();window.f1118SyncCall?.();return 2;}
  resetExit();exitAt=now;exitOwner=owner;
  const toast=document.createElement('div');toast.id='v116ExitToast';toast.setAttribute('role','status');toast.textContent='Press back again to exit';document.body.append(toast);
  exitTimer=setTimeout(resetExit,2000);return true;
 }
 window.f1150ClearNativePending=()=>{pending=false;};""")
rep(" window.lumzaNativeBack1094=()=>{\n  if(v40CloseVideo())"," window.lumzaNativeBack1094=()=>{\n  if(!home()||document.querySelector('dialog[open]')||document.body.classList.contains('image-viewer-open'))resetExit();\n  if(v40CloseVideo())")
rep("""  if(chatHistoryOpen){if(history.state?.lumzaChat)return pop();closeChat(false);return true;}
  if(currentAppView!=='chatsView'){if(history.state?.f1094PageEntry)return pop();activateAppView('chatsView',false);f26History('replaceState',{lumzaRoot:true,lumzaView:'chatsView'},'');return true;}
  if(history.state?.f1094PageEntry)return pop();
  window.f1118SyncCall?.();""","""  if(chatHistoryOpen){if(history.state?.lumzaChat)return pop();closeChat(false);return true;}
  if(currentAppView==='contactsView'){resetExit();activateAppView('chatsView',false);f26History('replaceState',{lumzaRoot:true,lumzaView:'chatsView'},'');return true;}
  if(currentAppView!=='chatsView'){if(history.state?.f1094PageEntry)return pop();activateAppView('chatsView',false);f26History('replaceState',{lumzaRoot:true,lumzaView:'chatsView'},'');return true;}
  if(home()){f26History('replaceState',{lumzaRoot:true,lumzaView:'chatsView'},'');return homeBack();}
  if(history.state?.f1094PageEntry)return pop();
  window.f1118SyncCall?.();""")
rep("  if(!chatHistoryOpen){f26History(\"pushState\",{lumzaRoot:true,lumzaView:\"chatsView\",lumzaChat:true},'',location.href);chatHistoryOpen=true;}","  if(!chatHistoryOpen){window.v116ResetExit?.();f26History(\"pushState\",{lumzaRoot:true,lumzaView:\"chatsView\",lumzaChat:true},'',location.href);chatHistoryOpen=true;}")
s+='\n<style id="v116ExitStyle">#v116ExitToast{position:fixed;left:50%;bottom:calc(max(90px,env(safe-area-inset-bottom) + 80px));transform:translateX(-50%);z-index:2147482999;background:#32373b;color:#fff;padding:10px 17px;border-radius:22px;font-size:14px;white-space:nowrap;box-shadow:0 3px 14px #0005;pointer-events:none;max-width:95vw}</style>\n'
# Reuse exact incoming call candidate instead of dropping its ID when the
# regular poll happens to be in flight. All original validation still runs.
rep("f1097Queued=false,f1097IncomingOwner=null;","f1097Queued=null,f1097IncomingOwner=null;")
rep("if(f1092IncomingBusy){if(candidate)f1097Queued=true;return;}","if(f1092IncomingBusy){if(candidate?.callee_id===owner&&candidate.status==='ringing'&&f1097Fresh(candidate))f1097Queued=candidate;return;}")
rep("if(f1097Queued){f1097Queued=false;queueMicrotask(()=>void f1092CheckIncoming());}","if(f1097Queued){const queued=f1097Queued;f1097Queued=null;queueMicrotask(()=>{if(me?.id===queued.callee_id)void f1092CheckIncoming(queued);});}")
# Warm relay credentials as soon as an eligible incoming call rings, without
# waiting for acceptance or requesting camera/microphone early.
rep("callType:c.call_type,offer:c.offer};v19WatchCall(c.id);","callType:c.call_type,offer:c.offer};v19WatchCall(c.id);void f1055RTCConfig();")
# Deduplicate concurrent history refreshes for the exact same owner/chat/token.
# Realtime and notice exact-ID reads remain independent.
rep("async function loadMessages(){\n const token=chatLoadToken,conv=activeConversation,pane=$('messages');","""let v116HistoryFlight=null;
async function loadMessages(){
 const key=me?.id+'|'+activeConversation+'|'+chatLoadToken;
 if(!me?.id||!activeConversation||!chatHistoryOpen)return;
 if(v116HistoryFlight?.key===key)return v116HistoryFlight.promise;
 const task={key,promise:null};v116HistoryFlight=task;
 task.promise=Promise.resolve().then(()=>v116LoadMessages()).finally(()=>{if(v116HistoryFlight===task)v116HistoryFlight=null;});
 return task.promise;
}
async function v116LoadMessages(){
 const token=chatLoadToken,conv=activeConversation,pane=$('messages');""")
# Only remove a cached row if it has not been updated by a verified realtime
# or exact-ID response since the history fetch began.
rep(" const query=()=>sb.from('lumza_messages').select('*').eq('conversation_id',conv).or('expires_at.is.null,expires_at.gt.'+new Date().toISOString()).order('created_at',{ascending:false}).limit(CHAT_INITIAL_MESSAGES)"," const v116Snapshot=new Map(cached.map(m=>[m.id,f1104Cache.get(conv)?.get(m.id)]));\n const query=()=>sb.from('lumza_messages').select('*').eq('conversation_id',conv).or('expires_at.is.null,expires_at.gt.'+new Date().toISOString()).order('created_at',{ascending:false}).limit(CHAT_INITIAL_MESSAGES)")
rep("if(!latestIds.has(String(m.id))&&(!boundary||m.created_at>=boundary)){pane.querySelector","if(!latestIds.has(String(m.id))&&(!boundary||m.created_at>=boundary)&&f1104Cache.get(conv)?.get(m.id)===v116Snapshot.get(m.id)){pane.querySelector")
# An interrupted catch-up request must not leave background sync permanently busy.
rep(".gt('created_at',start).order('created_at',{ascending:true}).limit(200);",".gt('created_at',start).order('created_at',{ascending:true}).limit(200).abortSignal(AbortSignal.timeout(7000));")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(k in raw for k in ('v116','f1097Queued','fix1099-message-catchup', "q('f11back').onclick")):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
g=Path('app/build.gradle.kts');t=g.read_text()
assert t.count('versionName = "1.2.176"')==1
g.write_text(t.replace('versionName = "1.2.176"','versionName = "1.2.177"'))
print('V116 home root/double Back, call warmup and exact candidate retry, message history deduplication',flush=True)

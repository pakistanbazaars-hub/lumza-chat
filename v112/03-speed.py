from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(old,new):
 global s
 assert s.count(old)==1,(old[:140],s.count(old))
 s=s.replace(old,new,1)
# Use a white illuminated bulb with the already thin pure-white edge.
rep('background:#ffd64c!important;color:#604100!important;border-color:#fff3be!important;box-shadow:0 0 8px 3px #ffda50bb,0 0 24px 5px #ffc96666!important','background:#fff!important;color:#17252e!important;border-color:#fff!important;box-shadow:0 0 6px 1px #ffffff88!important')
# Keep the notice stack clear when the target card is suppressed.
rep("const clear=f1057El('div',null,'f1057clear');","if(!stack.children.length)return;const clear=f1057El('div',null,'f1057clear');")
# Rerender once the actual chat scope is assigned (including switching between open chats).
rep("activeConversation=conversationId;f55ChatTarget.cid=conversationId;","activeConversation=conversationId;f55ChatTarget.cid=conversationId;if(typeof f1057Render==='function'&&f1057Cards.size)f1057Render();")
# Warm TURN while the user is in a chat, and on foreground/network recovery.
rep("if(!groupConversation)void startChatPresence().catch(console.warn);","if(!activeCall&&!document.hidden)void f1055RTCConfig();if(!groupConversation)void startChatPresence().catch(console.warn);")
s+='\n<script id="v112CallWarmup">\n(()=>{const warm=()=>{if(me?.id&&!document.hidden&&!activeCall&&!window.v46Hidden?.())void f1055RTCConfig();};window.addEventListener("online",warm);document.addEventListener("visibilitychange",warm);})();\n</script>\n'
# The realtime candidate is authenticated/validated before showing the call, but its
# existing permission lookup can run concurrently with the existing call-row lookup.
rep("const {data,error}=await callTask;\n  const latest=candidate?data:data?.[0];","""const prefQuery=()=>sb.from('lumza_profiles').select('incoming_calls_enabled').eq('user_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(4500));
  const prefTask=candidate?Promise.resolve(prefQuery()).catch(error=>({error})):null;
  const {data,error}=await callTask;
  const latest=candidate?data:data?.[0];""")
rep("const {data:preference,error:prefError}=await sb.from('lumza_profiles').select('incoming_calls_enabled').eq('user_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(4500));","const {data:preference,error:prefError}=await (prefTask||prefQuery());")
rep("void processPendingNativeCallAction();void f1092CheckIncoming();},2000);","void processPendingNativeCallAction();void f1092CheckIncoming();},1200);")
rep("interval=f1055Connected?3000:now-v95Started<8000?500:1000;","interval=f1055Connected?3000:now-v95Started<8000?350:750;")
rep("f1012Poll=setInterval(check,500);check();","f1012Poll=setInterval(check,250);check();")
# A verified realtime echo can finish the pending text send without waiting on its
# duplicate REST response. No optimistic delivery/read ticks; same message ID.
rep("j.row=m;j.el?.remove();v87PendingText.delete(m.id);","j.row=m;for(const resolve of j.v112Waiters||[])resolve({data:m,error:null});j.el?.remove();v87PendingText.delete(m.id);")
rep("async function v77InsertText(payload){","""async function v112TextResponse(job,request){
 if(!job)return await request;
 if(job.row)return {data:job.row,error:null};
 let finish;const echo=new Promise(resolve=>{finish=resolve;});
 const waiters=job.v112Waiters??=new Set();waiters.add(finish);
 try{return await Promise.race([Promise.resolve(request),echo]);}finally{waiters.delete(finish);}
}
async function v77InsertText(payload){""")
rep("const r=await sb.from('lumza_messages').insert(payload).select('*').single().abortSignal(AbortSignal.timeout(7000));","const r=await v112TextResponse(job,sb.from('lumza_messages').insert(payload).select('*').single().abortSignal(AbortSignal.timeout(7000)));")
# Only increase bounded foreground catch-up cadence, not database cleanup or privacy.
rep("setInterval(catchup,15000);","setInterval(catchup,6000);")
# Prioritize the active conversation's attachments. A fast network may prefetch one
# extra file; the original data-saver and active-call protections stay intact.
rep("for(const j of v67Jobs.values()){if(v67Running>=2)break;","const slots=navigator.connection?.effectiveType==='4g'&&Number(navigator.connection.downlink)>=8?3:2;const priority=j=>(j.m.conversation_id===activeConversation?10:0)+(/^(audio|image)\\//i.test(j.m.media_type||'')?1:0);for(const j of [...v67Jobs.values()].sort((a,b)=>priority(b)-priority(a))){if(v67Running>=slots)break;")
# Retrieve the upload session concurrently with preparation/permission, and reuse it
# for immediate resumable chunks only under the original five-second freshness check.
rep("const recipient=file&&!activeUser?.group?activeUser?.user_id:null;","const recipient=file&&!activeUser?.group?activeUser?.user_id:null;\n const v112UploadToken=file?f1090Token(userId).then(token=>({token,owner:userId,at:Date.now()}),()=>null):null;")
rep("await f1090Upload(path,uploadFile,doc?'application/octet-stream':file.type,userId,pendingEl);","await f1090Upload(path,uploadFile,doc?'application/octet-stream':file.type,userId,pendingEl,v112UploadToken);")
rep("file.slice(start,end),owner,n=>progress(start+n),null,control);","file.slice(start,end),owner,n=>progress(start+n),preparedToken,control);")
# Normal native message shortcuts must not be consumed before their chat has opened.
# Keep the separate existing group and calculator routes intact.
start=s.index("let busy=false;async function check(){if(busy||!me||!window.LUMZAAndroid?.pendingChatShortcut)")
end=s.index("setInterval(check,1500)})();",start)
old=s[start:end]
assert "LUMZAAndroid.clearChatShortcut();row.click();" in old
s=s[:start]+"""let busy=false,lastAttempt=0;async function check(){
 if(busy||!me||document.hidden||window.v46Hidden?.()||!window.LUMZAAndroid?.pendingChatShortcut)return;
 if(window.LUMZAAndroid.isBiometricLockEnabled?.()&&!window.LUMZAAndroid.isBiometricUnlocked?.())return;
 if(Date.now()-lastAttempt<800)return;
 busy=true;try{
  const owner=me.id,x=JSON.parse(LUMZAAndroid.pendingChatShortcut()||'{}');
  if(x.owner!==owner||!f55Uuid(x.peer))return;
  lastAttempt=Date.now();
  if(f1058Blocked(x.peer,chatOrderCache.byPeer[x.peer])||f1058HiddenPeer(x.peer,chatOrderCache.byPeer[x.peer]))return;
  if(chatHistoryOpen&&activeUser?.user_id===x.peer&&activeConversation){void loadMessages().catch(console.warn);}
  else{
   let u=(cachedDirectory||[]).find(r=>r.user_id===x.peer);
   if(!u||!chatOrderCache.byPeer[x.peer]){await refreshChatOrderCache();if(me?.id!==owner)return;u=(cachedDirectory||[]).find(r=>r.user_id===x.peer);}
   const cid=chatOrderCache.byPeer[x.peer];
   if(!u||!cid||f1058HiddenPeer(x.peer,cid)||f1058Blocked(x.peer,cid)||chatOrderCache.preferences?.[cid]?.is_locked)return;
   await openChat(u);
  }
  if(me?.id===owner&&chatHistoryOpen&&activeUser?.user_id===x.peer&&activeConversation){
   const latest=JSON.parse(LUMZAAndroid.pendingChatShortcut()||'{}');
   if(latest.owner===owner&&latest.peer===x.peer)LUMZAAndroid.clearChatShortcut();
  }
 }catch(e){console.warn('Message shortcut:',e.message)}finally{busy=false;}
}"""+s[end:]
rep("setInterval(check,1500)})();</script><style id=\"fix83-agent\">","setInterval(check,800);window.addEventListener('focus',check);document.addEventListener('visibilitychange',check)})();</script><style id=\"fix83-agent\">")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(t in raw for t in ('v112','function f1092CheckIncoming','function v67Pump','function f1012StartRecovery','function f1090Upload','fix1099-message-catchup','lastAttempt=0;async function check')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
print('V112 point 03: faster authorized call setup, send confirmation and active-chat media priority',flush=True)

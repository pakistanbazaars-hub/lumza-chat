from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b,1)

# Keep existing server-side lock, PIN and membership checks. Ignore stale navigation after awaits.
rep("if(window.v97BeforeChat && !await window.v97BeforeChat(user,groupConversation))return;",
"""const v101Valid=()=>!routeOptions?.v101Request||window.v101NavValid?.(routeOptions.v101Request);
 if(!v101Valid())return;
 if(window.v97BeforeChat && !await window.v97BeforeChat(user,groupConversation,v101Valid))return;
 if(!v101Valid())return;""")
rep("if(!localStorage.getItem(localKey('pin_hash'))||!await verifyPin())return;}if(activeConversation&&activeUser?.user_id!==user.user_id)",
"if(!localStorage.getItem(localKey('pin_hash'))||!await verifyPin())return;}if(!v101Valid())return;if(activeConversation&&activeUser?.user_id!==user.user_id)")
rep("if(fromButton&&chatHistoryOpen&&history.state?.lumzaChat){history.back();return;}",
"if(fromButton&&chatHistoryOpen&&history.state?.lumzaChat){window.v101CancelOpen?.();history.back();return;}")
rep("window.v97LeaveChat?.();window.v36Exit?.(activeConversation);",
"window.v101CancelOpen?.();window.v97LeaveChat?.();window.v36Exit?.(activeConversation);")
# The V97 gate must never allow an older RPC result to open a different chat.
rep("window.v97BeforeChat=async(user,group)=>{",
"window.v97BeforeChat=async(user,group,routeValid=()=>true)=>{\n if(!routeValid())return false;")
rep("if(group||!uid()||!user?.user_id){await leave();return true;}",
"if(group||!uid()||!user?.user_id){await leave();return routeValid();}")
rep("if(live||armed)await leave();const ticket=++seq;",
"if(live||armed)await leave();if(!routeValid())return false;const ticket=++seq;")
rep("const valid=()=>ticket===seq&&uid()===owner;",
"const valid=()=>ticket===seq&&uid()===owner&&routeValid();")
rep("if(['PGRST202','42883'].includes(e.code))return true;console.warn('Code Lock state:',e.message);return true;",
"if(['PGRST202','42883'].includes(e.code))return valid();console.warn('Code Lock state:',e.message);return valid();")
rep("if(answer==='decline'){try{await rpc('revoke',peer);}catch{}return true;}",
"if(answer==='decline'){try{await rpc('revoke',peer);}catch{}return valid();}")
rep("if(state?.status!=='enabled')return true;\n armed={peer,owner};",
"if(!valid())return false;\n if(state?.status!=='enabled')return true;\n armed={peer,owner};")

runtime=r"""(()=>{
'use strict';
let request=null;
const originalOpen=openChat;
const owner=()=>me?.id||null;
const current=r=>request===r&&!r.cancelled&&owner()===r.owner;
window.v101NavValid=current;
function clear(r){
 if(request!==r)return;
 request=null;
 r.row?.removeAttribute('aria-busy');
 r.row?.classList.remove('v101Opening');
}
window.v101CancelOpen=()=>{
 const r=request;if(!r)return;
 r.cancelled=true;clear(r);
 // Cancels a code-lock prompt or state check; never changes persisted consent.
 window.v97LeaveChat?.();
};
openChat=function(user,group=null,options=null){
 const uid=owner(),key=group?.id?'g:'+group.id:'u:'+user?.user_id;
 if(!uid||!user?.user_id)return Promise.resolve();
 if(request&&current(request)&&request.key===key)return request.promise;
 if(request)window.v101CancelOpen();
 const row=[...document.querySelectorAll('#userList [data-f44-key]')].find(el=>el.dataset.f44Key===key);
 const r={owner:uid,key,row,cancelled:false,promise:null};
 request=r;
 row?.setAttribute('aria-busy','true');row?.classList.add('v101Opening');
 // Schedule after assigning the shared promise, so duplicate handlers share one request.
 r.promise=Promise.resolve().then(()=>{
  if(!current(r))return;
  return originalOpen.call(this,user,group,{...(options||{}),v101Request:r});
 }).finally(()=>clear(r));
 return r.promise;
};
const previousBack=window.f62NativeBack;
window.f62NativeBack=()=>{
 if(request&&!chatHistoryOpen&&!document.querySelector('dialog[open]')){
  window.v101CancelOpen();return true;
 }
 return previousBack?.()||false;
};
window.addEventListener('popstate',()=>{if(request&&!chatHistoryOpen)window.v101CancelOpen();},true);
})();
"""
subprocess.run(['node','--check'],input=runtime.encode(),check=True)
s+='\n<style>#userList .v101Opening{opacity:.76;transition:opacity .12s}#userList .v101Opening:active{opacity:.9}</style>\n<script id="v101ChatNavigation">\n'+runtime+'\n</script>\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v101Valid' in raw or 'v101CancelOpen' in raw or 'routeValid=()=>true' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts')
k=p.read_text()
assert k.count('versionCode = 165')==1 and k.count('versionName = "1.2.162"')==1
p.write_text(k.replace('versionCode = 165','versionCode = 166').replace('versionName = "1.2.162"','versionName = "1.2.163"'))
print('V101: one in-flight open per chat, stale request cancellation, existing privacy checks preserved')

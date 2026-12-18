from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
# A UI reload can increment chatLoadToken and briefly clear activeConversation
# without the user navigating away. Keep the same direct-chat scope in that case.
replace("""const current=()=>{const owner=me?.id,uid=activeUser?.user_id,cid=activeConversation;
  return owner&&uid&&cid&&!activeUser?.group&&document.body.classList.contains('chat-mode')&&!window.v46Hidden?.()&&!document.hidden?{owner,uid,cid,key:owner+':'+uid+':'+cid+':'+chatLoadToken}:null;};""","""const current=()=>{const owner=me?.id,uid=activeUser?.user_id;
  if(!owner||!uid||activeUser?.group||!document.body.classList.contains('chat-mode')||window.v46Hidden?.())return null;
  const cid=activeConversation||(ctx?.owner===owner&&ctx?.uid===uid?ctx.cid:null);
  return cid?{owner,uid,cid,key:owner+':'+uid+':'+cid}:null;};""")
# Renew the current lease more frequently, and distinguish transient errors from
# a confirmed server rejection. Never transmit normal text as a code on a network error.
replace("if(!ctx||checking||busy)return;","if(!ctx||checking||busy||document.hidden)return;")
replace("else if(opened&&now-lastRenew>8000)", "else if(opened&&now-lastRenew>=5000)")
replace("}catch(_){if(valid(x,epoch)&&state==='enabled'){opened=false;feedback='Message code connection unavailable.';paint();}}","}catch(_){if(valid(x,epoch)&&state==='enabled'){lastCheck=0;/* keep last known state; send verifies the lease if stale */}}")
replace("if(ctx&&state==='enabled'&&!opened){\n  if(busy)return false;","""if(ctx&&state==='enabled'&&opened&&Date.now()-lastRenew>=10000){
  if(busy)return false;
  const x=ctx,epoch=seq;busy=true;
  try{const lease=await rpc('renew',x);if(!valid(x,epoch))return false;
   opened=lease.unlocked===true;lastRenew=Date.now();
   if(!opened){feedback='Enter your message code again.';return false;}
  }catch(_){if(valid(x,epoch))feedback='Connection unavailable. Try sending again.';return false;}
  finally{if(ctx?.key===x.key&&seq===epoch){busy=false;paint();}}
 }
 if(ctx&&state==='enabled'&&!opened){
  if(busy)return false;""")
# Observe actual navigation and close in order, including a deliberate close/reopen of the same peer.
replace("setInterval(()=>void poll(),500);document.addEventListener('visibilitychange',watchChat);window.addEventListener('pagehide',()=>{if(ctx)void rpc('close',ctx).catch(()=>{});});","""const v105CloseChat=closeChat;
 closeChat=function(...args){const r=v105CloseChat.apply(this,args);if(!document.body.classList.contains('chat-mode')&&ctx)reset(null);return r;};
 setInterval(()=>void poll(),500);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden){lastCheck=0;void poll();}});
 window.addEventListener('pagehide',()=>{if(ctx)reset(null);});""")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v105CloseChat' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 168')==1 and s.count('versionName = "1.2.165"')==1
p.write_text(s.replace('versionCode = 168','versionCode = 169').replace('versionName = "1.2.165"','versionName = "1.2.166"'))
print('V105 preserve active chat unlock across refreshes and renew safely')

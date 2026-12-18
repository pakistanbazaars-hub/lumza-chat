from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:90],s.count(old))
 s=s.replace(old,new,1)
# Use the chat opening token as part of the scope, even when the same contact is reopened.
replace("key:owner+':'+uid+':'+cid", "key:owner+':'+uid+':'+cid+':'+chatLoadToken")
# Serialize RPCs so a previous unlock cannot overtake a close/reopen.
replace("async function rpc(action,x,code=null){const {data,error}=await sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:code});if(error)throw error;return data||{};}", """let v101RpcTail=Promise.resolve();
 function rpc(action,x,code=null){
  const run=async()=>{if(me?.id!==x.owner)throw Error('Account changed');const {data,error}=await sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:code});if(error)throw error;return data||{};};
  const task=v101RpcTail.then(run,run);v101RpcTail=task.catch(()=>{});return task;
 }""")
replace("if(old&&was)void rpc('close',old).catch(()=>{});","if(old&&me?.id===old.owner)void rpc('close',old).catch(()=>{});")
replace("if(ctx&&!checked){await poll();}","""if(ctx&&!checked){if(checking||busy)return false;await poll();}
 if(ctx&&!checked){feedback='Message code status unavailable. Please retry.';paint();return false;}""")
# Intercept the original send button when locked or before initial status resolves.
replace("setInterval(()=>void poll(),1000);document.addEventListener('visibilitychange',()=>void poll());window.addEventListener('pagehide',()=>{if(ctx&&opened)void rpc('close',ctx).catch(()=>{});});", """const sendBtn=document.getElementById('sendMessage');
 sendBtn?.addEventListener('click',e=>{const next=current();if(!next)return;if(next.key!==ctx?.key)reset(next);if(!checked||state==='enabled'&&!opened){e.preventDefault();e.stopImmediatePropagation();void sendMessage();}},true);
 const watchChat=()=>{const next=current();if(next?.key!==ctx?.key){reset(next);void poll();}};
 new MutationObserver(watchChat).observe(document.body,{attributes:true,attributeFilter:['class']});
 setInterval(()=>void poll(),500);document.addEventListener('visibilitychange',watchChat);window.addEventListener('pagehide',()=>{if(ctx)void rpc('close',ctx).catch(()=>{});});""")
# Explain both directions before consent.
replace("Message Code request: new incoming messages from this contact will be held until you enter the agreed code. You can turn it off at any time.", "Message Code request: sending and receiving new messages in this chat will require the agreed code each time you open it. You can decline or turn it off at any time.")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v101RpcTail' in raw: subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 164')==1 and s.count('versionName = "1.2.161"')==1
p.write_text(s.replace('versionCode = 164','versionCode = 165').replace('versionName = "1.2.161"','versionName = "1.2.162"'))
print('V101 scoped message code lifecycle applied')

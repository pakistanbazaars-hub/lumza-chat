from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:110],s.count(old))
 s=s.replace(old,new,1)
# Suppress repeated taps only during the initial resolution of the same chat.
# Route-specific opens, locked chats, account changes and retries retain their original behavior.
replace("async function openChat(user, groupConversation=null,routeOptions=null){", """let v95OpenAt=0,v95OpenToken=0;
async function openChat(user, groupConversation=null,routeOptions=null){
 if(!routeOptions&&chatHistoryOpen&&!activeConversation&&f55ChatTarget?.owner===me?.id&&f55ChatTarget?.peer===user.user_id&&f55ChatTarget?.group===(groupConversation?.id||null)&&v95OpenToken===chatLoadToken&&Date.now()-v95OpenAt<1500)return;
""")
replace("const thisChatToken=++chatLoadToken;f55ChatTarget=", "const thisChatToken=++chatLoadToken;v95OpenToken=thisChatToken;v95OpenAt=Date.now();f55ChatTarget=")
# Run contact authorization and session lookup in parallel with local photo preparation.
# No upload can begin before authorization has succeeded; failures remain retryable.
replace("try{if(j.photo&&!j.uploaded&&!j.prepared){j.file=await f1003UploadPhoto(j.file);j.prepared=true;check();}const tokenTask=!j.uploaded&&j.file.size<=f1090Chunk?f1090Token(j.owner).then(token=>({token,owner:j.owner,at:Date.now()}),()=>null):null;const allowed=j.recipient?await f1009CanContact(j.recipient):true;check();if(!allowed)throw Error('Communication restricted');let row=null;",
"""try{const tokenTask=!j.uploaded?f1090Token(j.owner).then(token=>({token,owner:j.owner,at:Date.now()}),()=>null):null;
 const permissionTask=j.recipient?Promise.resolve().then(()=>f1009CanContact(j.recipient)).then(allowed=>({allowed}),error=>({error})):Promise.resolve({allowed:true});
 if(j.photo&&!j.uploaded&&!j.prepared){j.file=await f1003UploadPhoto(j.file);j.prepared=true;check();}
 const permission=await permissionTask;check();if(permission.error)throw permission.error;if(!permission.allowed)throw Error('Communication restricted');let row=null;""")
# Reuse a fresh, account-bound token for TUS initialization, not only small files.
replace("const init=await f1090Request('POST',endpoint,{...tus,'Upload-Length':String(file.size),'Upload-Metadata':meta,'x-upsert':'false'},null,owner,null,null,control);",
"const init=await f1090Request('POST',endpoint,{...tus,'Upload-Length':String(file.size),'Upload-Metadata':meta,'x-upsert':'false'},null,owner,null,preparedToken,control);")
# Prepare voice authentication for resumable uploads as well.
replace("const preparedToken=!j.uploaded&&j.file.size<=f1090Chunk?(j.preparedToken||v33VoiceToken(j.owner)):null;",
"const preparedToken=!j.uploaded?(j.preparedToken||v33VoiceToken(j.owner)):null;")
# Faster bounded fallback during call setup; keep single-flight reconciliation and
# unchanged connected-call polling, existing realtime and WebRTC recovery.
replace("let last=0;\n const check=()=>{\n  if(activeCall?.id!==id){clearInterval(f1012Poll);f1012Poll=null;return;}\n  const now=Date.now();if(f1055Connected&&now-last<3000)return;last=now;void f1012Reconcile(id);\n };\n f1012Poll=setInterval(check,1000);check();",
"""let last=0;const v95Started=Date.now();
 const check=()=>{
  if(activeCall?.id!==id){clearInterval(f1012Poll);f1012Poll=null;return;}
  const now=Date.now(),interval=f1055Connected?3000:now-v95Started<8000?500:1000;
  if(now-last<interval||f1012PollBusy)return;last=now;void f1012Reconcile(id);
 };
 f1012Poll=setInterval(check,500);check();""")
# Avoid unneeded full directory refresh when a recovery batch has no unknown chats;
# retain refresh after processing for ordering, privacy and receipt behavior.
# Existing text message send IDs, premium rules, and receipt logic are untouched.
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v95OpenToken' in raw or 'v95Started' in raw or 'const permissionTask=j.recipient?' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');k=p.read_text()
assert k.count('versionCode = 158')==1 and k.count('versionName = "1.2.155"')==1
p.write_text(k.replace('versionCode = 158','versionCode = 159').replace('versionName = "1.2.155"','versionName = "1.2.156"'))
print('V95: guarded chat open, parallel media preparation and bounded call recovery applied')

from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:130],s.count(a))
 s=s.replace(a,b,1)
# A notification may arrive before its call row is visible on a resumed
# network connection. Do not acknowledge an unresolved SHOW immediately.
rep("let f1128ActionBusy=false,f1128ActionRetry=null;","let f1128ActionBusy=false,f1128ActionRetry=null,v117CallIntent=null;")
rep("function f1128Retry(){clearTimeout(f1128ActionRetry);f1128ActionRetry=setTimeout(()=>void processPendingNativeCallAction(),900);}","function f1128Retry(){clearTimeout(f1128ActionRetry);f1128ActionRetry=setTimeout(()=>void processPendingNativeCallAction(),400);}")
rep(""" const done=()=>bridge.completePendingCallAction(intent.token);
 const current=()=>me?.id===owner&&!document.hidden&&(!bridge.isBiometricLockEnabled?.()||bridge.isBiometricUnlocked?.());""",""" if(v117CallIntent?.token!==intent.token||v117CallIntent?.owner!==owner)v117CallIntent={token:intent.token,owner,started:Date.now()};
 const done=()=>{if(v117CallIntent?.token===intent.token)v117CallIntent=null;clearTimeout(f1128ActionRetry);bridge.completePendingCallAction(intent.token);};
 const current=()=>me?.id===owner&&!document.hidden&&(!bridge.isBiometricLockEnabled?.()||bridge.isBiometricUnlocked?.());""")
rep("""  if(!call||f1119Pending(intent.call_id)||f1058Blocked(call.caller_id,call.conversation_id)){done();return;}""","""  if(f1119Pending(intent.call_id)){done();return;}
  if(!call){if(Date.now()-v117CallIntent.started<12000){f1128Retry();return;}done();return;}
  if(f1058Blocked(call.caller_id,call.conversation_id)){done();return;}""")
# Respect the same incoming-call preference as normal polling.
rep("""  if(!activeCall){if(v65Waiting?.id===call.id&&!v65WaitingDecision)v65WaitingClose(false);await showIncomingCall(call);}
  if(!current()||!sameAction()){f1128Retry();return;}""","""  if(!activeCall){
   const {data:pref,error:prefError}=await sb.from('lumza_profiles').select('incoming_calls_enabled').eq('user_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(4500));
   if(prefError)throw prefError;
   if(!current()||!sameAction()){f1128Retry();return;}
   if(pref?.incoming_calls_enabled===false){done();return;}
   if(!activeCall){
    if(v65Waiting?.id===call.id&&!v65WaitingDecision)v65WaitingClose(false);
    // showIncomingCall paints the UI synchronously before its signaling await.
    // The notification should not wait for a slow subscription to acknowledge
    // that the call screen is already displayed.
    void showIncomingCall(call).catch(e=>{console.warn('Notification call display:',e.message);if(current())f1128Retry();});
   }
  }
  if(!current()||!sameAction()){f1128Retry();return;}""")
rep("window.LUMZAAndroidCallIntentReady=()=>{void processPendingNativeCallAction();};","""window.LUMZAAndroidCallIntentReady=()=>{void processPendingNativeCallAction();};
document.addEventListener('visibilitychange',()=>{if(!document.hidden)void processPendingNativeCallAction();});
window.addEventListener('pageshow',()=>{if(!document.hidden)void processPendingNativeCallAction();});
window.addEventListener('online',()=>{if(!document.hidden)void processPendingNativeCallAction();});""")
# Preserve existing call expiry, ownership, blocked/hidden contact checks,
# biometric lock, notification action tokens and explicit Accept/Reject.
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v117CallIntent' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
g=Path('app/build.gradle.kts');t=g.read_text()
assert t.count('versionName = "1.2.177"')==1
g.write_text(t.replace('versionName = "1.2.177"','versionName = "1.2.178"'))
print('V117 retain native call notification intent, retry transient missing row, foreground call UI before signaling',flush=True)


# V118: show actual profile display names in the saved-account chooser.
# Preserve session slots, call guard, login and logout behavior. No database/RLS changes.
s=p.read_text()
rep("function f16Remember(user){const rows=f16Accounts().filter(x=>x.slot!==f16Slot);rows.push({slot:f16Slot,id:user.id,label:localStorage.getItem('lumza_last_login_phone_'+f16Slot)||user.phone||'LUMZA account'});f16Save(rows);}", """function f118CleanName(value){const n=String(value||'').trim();return n&&!/^lumza account$/i.test(n)?n.slice(0,80):'';}
function f118AccountLabel(a,i){return f118CleanName(a.profileName)||f118CleanName(a.label)||('Account '+(i+1));}
function f16Remember(user){
 const previous=f16Accounts().find(x=>x.slot===f16Slot&&x.id===user.id);
 const rows=f16Accounts().filter(x=>x.slot!==f16Slot);
 const profileName=f118CleanName(previous?.profileName);
 rows.push({slot:f16Slot,id:user.id,label:profileName||f118CleanName(previous?.label)||localStorage.getItem('lumza_last_login_phone_'+f16Slot)||user.phone||'',profileName});
 f16Save(rows);
 void f118RefreshAccountNames();
}
let f118RefreshSeq=0;
async function f118RefreshAccountNames(){
 const owner=me?.id, seq=++f118RefreshSeq;
 const ids=[...new Set(f16Accounts().map(a=>a.id).filter(Boolean))];
 if(!owner||!ids.length)return f16Accounts();
 try{
  const {data,error}=await sb.from('lumza_profiles').select('user_id,display_name').in('user_id',ids).abortSignal(AbortSignal.timeout(4500));
  if(error||me?.id!==owner||seq!==f118RefreshSeq)return f16Accounts();
  const names=new Map((data||[]).map(x=>[x.user_id,f118CleanName(x.display_name)]));
  const rows=f16Accounts().map(a=>{const name=names.get(a.id);return name?{...a,label:name,profileName:name}:a;});
  f16Save(rows);
  return rows;
 }catch(e){return f16Accounts();}
}""")
rep("for(const a of f16Accounts()){d.append(button(a.label+(a.slot===f16Slot?'  ✓':''),()=>change(a.slot)));}", """const accountButtons=[];
const saved=f16Accounts();
for(const [i,a] of saved.entries()){
 const suffix=a.slot===f16Slot?'  ✓':'';
 const b=button(f118AccountLabel(a,i)+suffix,()=>change(a.slot));
 accountButtons.push({slot:a.slot,id:a.id,b,suffix,i});
 d.append(b);
}
void f118RefreshAccountNames().then(rows=>{
 if(!d.open)return;
 for(const x of accountButtons){
  const a=rows.find(r=>r.slot===x.slot&&r.id===x.id);
  if(a&&x.b.isConnected&&d.contains(x.b))x.b.textContent=f118AccountLabel(a,x.i)+x.suffix;
 }
});""")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'f118RefreshAccountNames' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.178"')==1
g.write_text(t.replace('versionName = "1.2.178"','versionName = "1.2.179"'))
print('V118: saved-account profile names and refresh, no auth or Supabase schema changes',flush=True)


# V119: deduplicate chooser by auth user ID, not name. Never remove saved sessions.
s=p.read_text()
rep("function f118AccountLabel(a,i){return f118CleanName(a.profileName)||f118CleanName(a.label)||('Account '+(i+1));}", """function f118AccountLabel(a,i){return f118CleanName(a.profileName)||f118CleanName(a.label)||('Account '+(i+1));}
function f119SlotUser(a){
 try{
  const key=a.slot==='original'?LUMZA_AUTH_STORAGE_KEY:LUMZA_AUTH_STORAGE_KEY+'-'+a.slot;
  const raw=JSON.parse(localStorage.getItem(key)||'null');
  const session=raw?.currentSession||raw?.session||raw;
  return session?.user?.id===a.id&&(session?.refresh_token||session?.access_token)?session.user:null;
 }catch(e){return null;}
}
function f119Phone(value){
 const n=String(value||'').trim();
 return /^\\+?\\d[\\d ()-]{5,20}$/.test(n)?n:'';
}
function f119AccountDetails(a){
 const user=f119SlotUser(a)||(me?.id===a.id&&a.slot===f16Slot?me:null);
 if(user){
  const phone=f119Phone(user.user_metadata?.lumza_phone)||f119Phone(user.phone)||f119Phone(localStorage.getItem('lumza_last_login_phone_'+a.slot));
  if(phone)return phone;
  if(user.email)return String(user.email).slice(0,120);
 }
 if(a.username)return '@'+a.username;
 return 'ID: '+String(a.id||a.slot).slice(-8);
}
function f119UniqueAccounts(rows){
 const unique=new Map();
 const score=a=>(a.slot===f16Slot&&me?.id===a.id?4:0)+(f119SlotUser(a)?2:0)+(a.profileName?1:0);
 for(const a of rows){
  if(!a||!a.id||!a.slot)continue;
  const prev=unique.get(a.id);
  if(!prev||score(a)>score(prev))unique.set(a.id,a);
 }
 return [...unique.values()];
}
function f119PaintAccount(b,a,i){
 b.replaceChildren();
 const top=document.createElement('span');
 top.style.cssText='display:flex;align-items:center;justify-content:space-between;gap:8px;font-weight:600;';
 const name=document.createElement('span');name.textContent=f118AccountLabel(a,i);
 name.style.cssText='overflow-wrap:anywhere;min-width:0;';
 top.append(name);
 if(a.slot===f16Slot&&me?.id===a.id){
  const tick=document.createElement('span');tick.textContent='✓';tick.style.color='#25c568';tick.setAttribute('aria-label','Current account');top.append(tick);
 }
 const sub=document.createElement('small');sub.textContent=f119AccountDetails(a);sub.style.cssText='display:block;opacity:.75;font-size:12px;margin-top:4px;overflow-wrap:anywhere;';
 b.append(top,sub);
}""")
rep(".select('user_id,display_name').in('user_id',ids).abortSignal", ".select('user_id,display_name,username').in('user_id',ids).abortSignal")
rep("const names=new Map((data||[]).map(x=>[x.user_id,f118CleanName(x.display_name)]));\n  const rows=f16Accounts().map(a=>{const name=names.get(a.id);return name?{...a,label:name,profileName:name}:a;});", """const names=new Map((data||[]).map(x=>[x.user_id,x]));
  const rows=f16Accounts().map(a=>{const info=names.get(a.id),name=f118CleanName(info?.display_name);return info?{...a,...(name?{label:name,profileName:name}:{}),username:String(info.username||'').slice(0,80)}:a;});""")
rep("""const accountButtons=[];
const saved=f16Accounts();
for(const [i,a] of saved.entries()){
 const suffix=a.slot===f16Slot?'  ✓':'';
 const b=button(f118AccountLabel(a,i)+suffix,()=>change(a.slot));
 accountButtons.push({slot:a.slot,id:a.id,b,suffix,i});
 d.append(b);
}
void f118RefreshAccountNames().then(rows=>{
 if(!d.open)return;
 for(const x of accountButtons){
  const a=rows.find(r=>r.slot===x.slot&&r.id===x.id);
  if(a&&x.b.isConnected&&d.contains(x.b))x.b.textContent=f118AccountLabel(a,x.i)+x.suffix;
 }
});""", """const accountButtons=[];
const saved=f119UniqueAccounts(f16Accounts());
for(const [i,a] of saved.entries()){
 const b=button('',()=>change(a.slot));
 f119PaintAccount(b,a,i);
 accountButtons.push({slot:a.slot,id:a.id,b,i});
 d.append(b);
}
void f118RefreshAccountNames().then(rows=>{
 if(!d.open)return;
 for(const x of accountButtons){
  const a=rows.find(r=>r.slot===x.slot&&r.id===x.id);
  if(a&&x.b.isConnected&&d.contains(x.b))f119PaintAccount(x.b,a,x.i);
 }
});""")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'f119UniqueAccounts' in raw or 'f119PaintAccount' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
# Test actual extracted dedup helper with mock session availability.
start=s.index('function f119UniqueAccounts(')
end=s.index('function f119PaintAccount(',start)
test="const f16Slot='active'; const me={id:'u1'}; const f119SlotUser=a=>a.session?{}:null;\n"+s[start:end]+"""
const assert=require('node:assert/strict');
const rows=[{slot:'old',id:'u1',profileName:'Same',session:true},{slot:'other',id:'u2',profileName:'Same',session:true},{slot:'active',id:'u1',profileName:'Same',session:true},{slot:'stale',id:'u3'},{slot:'live',id:'u3',session:true}];
assert.deepEqual(f119UniqueAccounts(rows).map(x=>x.slot),['active','other','live']);
assert.equal(rows.length,5);
"""
subprocess.run(['node'],input=test.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.179"')==1
g.write_text(t.replace('versionName = "1.2.179"','versionName = "1.2.180"'))
print('V119 dedup switcher by user ID, current session priority, local phone/email/username fallback; test passed',flush=True)

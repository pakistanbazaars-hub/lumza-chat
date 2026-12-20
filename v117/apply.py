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


# V120: approved presentation polish only. No routing, database, messaging,
# call, session, premium or permission behavior changes.
s=p.read_text()
for selector in ['id="userList"','id="directorySearch"','id="settingsView"','f1144Label','f119PaintAccount']:
 assert selector in s,selector
# Scope visual overrides to home, menu, settings index and account chooser.
# Preserve selected theme colors on Light and all actual message content.
style=r'''<style id="v120ProfessionalUI">
/* Home: LTR structure, natural bidi text within user content. */
html body:not(.chat-mode) #lumzaHomeHeader,
html body:not(.chat-mode) #chatsView .f76searchwrap,
html body:not(.chat-mode) #userList,
html body:not(.chat-mode) #appNav{direction:ltr!important;}
html body:not(.chat-mode) #userList .contact{
 direction:ltr!important;flex-direction:row!important;text-align:left!important;
 min-height:69px!important;padding:10px 12px!important;gap:12px!important;
 border-bottom:1px solid var(--line,#243239)!important;
}
html body:not(.chat-mode) #userList .contact .fix2Avatar,
html body:not(.chat-mode) #userList .contact>img{
 width:46px!important;height:46px!important;flex:0 0 46px!important;
 border-radius:50%!important;order:-1;
}
html body:not(.chat-mode) #userList .contact b{
 font-size:16px!important;font-weight:650!important;line-height:1.3!important;
 text-align:left!important;unicode-bidi:plaintext;letter-spacing:0!important;
}
html body:not(.chat-mode) #userList .contact small:not([hidden]){
 font-size:13px!important;line-height:1.35!important;font-weight:400!important;
 margin-top:3px!important;unicode-bidi:plaintext;text-align:left!important;
}
html body:not(.chat-mode) #userList .contact .fix2Time{
 order:2;flex-shrink:0;align-self:flex-start;text-align:right!important;
 margin-top:4px!important;font-size:11px!important;line-height:1.4;
}
html body:not(.chat-mode) #userList .contact .f1028unread{
 font-size:11px!important;min-width:18px;height:18px;
}
html body:not(.chat-mode) #userList .v25-cache-row{direction:ltr!important;text-align:left!important}
html body:not(.chat-mode) #userList .contact .f1144ListVerified{font-size:11px!important;font-weight:650!important;gap:3px}
html body:not(.chat-mode) #userList .contact .f1144ListVerified svg{width:13px;height:13px}
html body:not(.chat-mode) #chatsView #directorySearch{
 border-radius:24px!important;height:44px!important;font-size:15px!important;
 text-align:left!important;direction:ltr!important;box-shadow:none!important;
}
html body:not(.chat-mode) #lumzaHomeHeader>strong{font-weight:700!important;letter-spacing:.35px!important}
html body:not(.chat-mode) #lumzaHomeHeader>#f1015Shop:not([hidden]){animation:none!important;box-shadow:none!important;border-radius:8px!important}
html body:not(.chat-mode) #appNav button>span:last-of-type{font-weight:600!important}
html body:not(.chat-mode) #appNav{border-top:1px solid var(--line,#233137)!important}
html body:not(.fix2Light):not(.chat-mode) #chatsView,
html body:not(.fix2Light):not(.chat-mode) #chatsView .chatlayout,
html body:not(.fix2Light):not(.chat-mode) #chatsView .contacts,
html body:not(.fix2Light):not(.chat-mode) #lumzaHomeHeader,
html body:not(.fix2Light):not(.chat-mode) #appNav{background:#0d151a!important}
html body:not(.fix2Light):not(.chat-mode) #directorySearch{background-color:#202a30!important}
html body:not(.fix2Light) #appNav button.active,
html body:not(.fix2Light) #appNav button.active .fix2Icon{color:#25c568!important}
html body:not(.fix2Light) #chatsView #refreshUsers{color:#25c568!important}
/* Keep the real three-dot menu and every existing action. */
html body #fix2Menu{direction:ltr!important;border-radius:15px!important;padding:7px!important}
html body #fix2Menu>button{
 direction:ltr!important;flex-direction:row!important;text-align:left!important;
 min-height:48px!important;padding:10px 9px!important;gap:12px!important;
 font-size:15px!important;font-weight:600!important;line-height:1.35!important;
 border-radius:8px!important;border-bottom-width:1px!important;
}
html body #fix2Menu>button .f1144Label{font-weight:600!important;text-align:left!important}
html body #fix2Menu>button .f1144Icon{width:21px;height:21px;flex-basis:21px;color:#8ecbb0}
html body #fix2Menu>button .f1144Arrow{margin-left:auto;margin-right:0;width:14px;height:14px;flex-basis:14px}
html body #fix2Menu>button .f1144Label small{font-weight:400!important;font-size:11px!important}
html body #fix2Menu>button:active,html body #fix2Menu>button:focus-visible{box-shadow:none!important}
html body:not(.fix2Light):has(#fix2Menu:not(.hidden)) #fix2Menu{background:#10191e!important;border-color:#34444b!important}
/* Settings: use the existing controls and descriptions, do not invent sections. */
html body #settingsView #fix2SettingsIndex{direction:ltr!important;text-align:left!important}
html body #settingsView #fix2SettingsIndex .fix2SettingRow{
 position:relative;min-height:61px!important;text-align:left!important;
 padding:11px 35px 11px 43px!important;border:0!important;
 border-bottom:1px solid var(--line,#243239)!important;border-radius:0!important;
 background:transparent!important;box-shadow:none!important;
 font-size:16px!important;font-weight:600!important;line-height:1.35!important;
}
html body #settingsView #fix2SettingsIndex .fix2SettingRow small{
 display:block;font-size:12px!important;font-weight:400!important;
 line-height:1.4!important;color:var(--muted)!important;margin-top:3px;
}
html body #settingsView #fix2SettingsIndex .fix2SettingRow.v120SettingIcon::before{
 content:"";position:absolute;left:10px;top:50%;transform:translateY(-50%);
 width:21px;height:21px;background:currentColor;color:#6e9f8c;
 -webkit-mask:var(--v120icon) center/contain no-repeat;mask:var(--v120icon) center/contain no-repeat;
 pointer-events:none;
}
html body #settingsView #fix2SettingsIndex .fix2SettingRow::after{
 content:"";position:absolute;right:12px;top:50%;width:7px;height:7px;
 border-top:1.6px solid var(--muted);border-right:1.6px solid var(--muted);
 transform:translateY(-50%) rotate(45deg);pointer-events:none;
}
html body #settingsView #fix2SettingsIndex .fix2Profile[role=button]{
 direction:ltr!important;gap:8px!important;padding:16px 8px!important;
 border-bottom:1px solid var(--line,#243239)!important;
}
html body #settingsView #fix2SettingsIndex .fix2Profile .fix2Avatar{
 width:72px!important;height:72px!important;font-size:30px!important;
}
html body #settingsView #settingsIdentity{font-size:19px!important;font-weight:650!important;unicode-bidi:plaintext}
html body #settingsView #f1027Rows button{min-height:60px;font-size:16px!important;font-weight:600!important}
html body #settingsView #f1027Rows button small{font-size:13px!important;font-weight:400!important}
html body #settingsView #f1027Rows{direction:ltr;text-align:left}
html body #settingsView #f1027Switch{font-size:14px!important;font-weight:600!important}
html body #settingsView #fix2SettingsIndex .fix2SettingRow[data-v120premium]{
 color:var(--gold,#e8bc50)!important
}
html body #settingsView #fix2SettingsIndex .fix2SettingRow[data-v120premium]::before{color:var(--gold,#e8bc50)}
/* Keep account list direction consistent; never mutate saved account data. */
dialog.v120AccountChooser{direction:ltr;text-align:left}
dialog.v120AccountChooser h3{color:var(--accent,#25c568);font-size:19px}
dialog.v120AccountChooser button{direction:ltr;text-align:left;border-radius:12px!important;min-height:44px;box-shadow:none!important}
dialog.v120AccountChooser button small{font-weight:400}
@media(prefers-reduced-motion:reduce){
 html body #lumzaHomeHeader>#f1015Shop,html body #fix2Menu,html body #settingsView #fix2SettingsIndex{animation:none!important;transition:none!important}
}
</style>'''
# Mark the account chooser in its own existing open function.
rep("function open(){d.replaceChildren();const h=document.createElement('h3');h.textContent='Switch account';", "function open(){d.classList.add('v120AccountChooser');d.replaceChildren();const h=document.createElement('h3');h.textContent='Switch account';")
# The existing search is a contact search, not an advertised AI feature.
# Use a presentation-only placeholder and actual existing setting-row icons.
script=r'''<script id="v120ProfessionalUIJS">
(()=>{
 const search=document.getElementById('directorySearch');
 if(search)search.placeholder='Search';
 const index=document.getElementById('fix2SettingsIndex');
 if(!index)return;
 const paths={
  profile:'<circle cx="12" cy="8" r="3"/><path d="M4 21v-2a7 7 0 0 1 7-7h2a7 7 0 0 1 7 7v2"/>',
  account:'<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a8 8 0 0 1 16 0v2"/>',
  privacy:'<rect x="5" y="10" width="14" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
  chats:'<path d="M21 11.5a8.5 8.5 0 0 1-8.5 8.5H5l-3 2 1.5-5.5A8.5 8.5 0 1 1 21 11.5Z"/>',
  notifications:'<path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9M10 21h4"/>',
  calls:'<path d="M5 3h4l2 5-3 2a15 15 0 0 0 6 6l2-3 5 2v4c0 2-2 2-3 2C9 20 4 15 3 6c0-2 0-3 2-3Z"/>',
  devices:'<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 21h8m-4-5v5"/>',
  premium:'<path d="m3 6 5 5 4-7 4 7 5-5-3 13H6Z"/>',
  storage:'<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
  help:'<circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 1 1 4 3c-1 1-1 2-1 3m0 3h.01"/>',
  security:'<path d="M12 2 4 6v6c0 5 4 8 8 10 4-2 8-5 8-10V6Z"/><path d="m8 12 3 3 5-6"/>',
  info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v6m0-10h.01"/>',
  settings:'<circle cx="12" cy="12" r="3"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/>'
 };
 const decorate=()=>{
  for(const row of index.querySelectorAll('.fix2SettingRow')){
   if(row.classList.contains('v120SettingIcon'))continue;
   const label=String(row.firstChild?.textContent||row.textContent||'').trim().toLowerCase();
   const k=Object.keys(paths).find(x=>label.includes(x))||'settings';
   const svg='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'+paths[k]+'</svg>';
   row.style.setProperty('--v120icon','url("data:image/svg+xml,'+encodeURIComponent(svg)+'")');
   row.classList.add('v120SettingIcon');
   if(k==='premium')row.dataset.v120premium='true';
  }
 };
 decorate();
 new MutationObserver(decorate).observe(index,{childList:true,subtree:true});
})();
</script>'''
s+='\n'+style+'\n'+script+'\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v120SettingIcon' in raw or 'v120AccountChooser' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.180"')==1
g.write_text(t.replace('versionName = "1.2.180"','versionName = "1.2.181"'))
print('V120 professional UI: scoped home/settings/menu styles, LTR and search label; existing functionality retained',flush=True)


# V121: incoming-call notification navigation reliability.
# Keep notification proof, owner, biometric, expiry and blocked-contact checks.
s=p.read_text()
# A visible call belonging to the verified pending notification can be restored
# without waiting on a redundant network round trip. Never auto-answer.
rep(""" const sameAction=()=>{try{return JSON.parse(bridge.peekPendingCallAction()||'null')?.token===intent.token;}catch(_){return false;}};
 try{""",""" const sameAction=()=>{try{return JSON.parse(bridge.peekPendingCallAction()||'null')?.token===intent.token;}catch(_){return false;}};
 const reveal=()=>{
  if(!current()||!sameAction()||activeCall?.id!==intent.call_id||activeCall.role!=='callee'||f1119Pending(intent.call_id))return false;
  if(f1077Minimized)f1077Minimize();
  const overlay=$('callOverlay');
  if(!overlay)return false;
  overlay.classList.remove('hidden');
  // Ordinary menus/dialogs must not cover the authenticated call page.
  // Do not dismiss biometric/authentication or any unrelated security UI.
  if(typeof window.lumzaCloseHomeMenu==='function')window.lumzaCloseHomeMenu();
  for(const d of document.querySelectorAll('dialog.v120AccountChooser[open]'))d.close();
  return overlay.isConnected&&!overlay.classList.contains('hidden')&&overlay.getClientRects().length>0;
 };
 try{
  if(reveal()){done();return;}""")
rep("if(Date.now()-v117CallIntent.started<12000){f1128Retry();return;}","if(Date.now()-v117CallIntent.started<45000){f1128Retry();return;}")
rep("if(call.status==='accepted'&&activeCall?.id===call.id){if(f1077Minimized)f1077Minimize();$('callOverlay').classList.remove('hidden');done();return;}","if(call.status==='accepted'&&activeCall?.id===call.id){if(reveal())done();else f1128Retry();return;}")
rep("""  if(f1077Minimized)f1077Minimize();$('callOverlay').classList.remove('hidden');

  done();""","""  if(reveal())done();else f1128Retry();""")
# Catch a native callback during startup, a background/foreground transition,
# or a WebView focus change; the bridge retains and verifies the actual token.
rep("window.LUMZAAndroidCallIntentReady=()=>{void processPendingNativeCallAction();};","""window.LUMZAAndroidCallIntentReady=()=>{
 void processPendingNativeCallAction();
 for(const delay of [250,800,1600,3000])setTimeout(()=>{if(!document.hidden)void processPendingNativeCallAction();},delay);
};""")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'const reveal=()=>{' in raw and 'processPendingNativeCallAction' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
# Native Activity: repeat delivery on the UI thread while the authenticated
# notification is still pending. Existing JS/native token checks prevent repeats.
p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
rep("""        web.evaluateJavascript("window.LUMZAAndroidCallIntentReady?.();", null)
    }

    override fun onWindowFocusChanged""","""        web.evaluateJavascript("window.LUMZAAndroidCallIntentReady?.();", null)
        for (delay in longArrayOf(300L, 900L, 1800L, 3500L)) {
            web.postDelayed({
                if (!isFinishing && !isDestroyed && f1092TrustedPage && f1118Resumed &&
                    getSharedPreferences(PREFS_NAME, MODE_PRIVATE).contains("pending_call_id")) {
                    web.evaluateJavascript("window.LUMZAAndroidCallIntentReady?.();", null)
                }
            }, delay)
        }
    }

    override fun onWindowFocusChanged""")
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.181"')==1
g.write_text(t.replace('versionName = "1.2.181"','versionName = "1.2.182"'))
print('V121: retry verified notification navigation across lifecycle and restore visible call page without automatic answer',flush=True)


# V122: final scoped voice-player layout. Keep existing playback and message actions.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
assert 'function f1086VoicePlayer(' in s and 'bubble-action-trigger' in s
style=r'''<style id="v122VoiceLayout">
/* Outer wrapper stays invisible; only the player is a coloured capsule. */
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending),
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble.f1021-agent-message:not(.f1124VoicePending){
 position:relative!important;display:flex!important;flex-direction:column!important;align-items:stretch!important;
 box-sizing:border-box!important;width:min(310px,94%)!important;max-width:94%!important;min-width:0!important;
 padding:0!important;margin-block:3px!important;gap:3px!important;background:transparent!important;
 background-image:none!important;border:0!important;border-radius:0!important;box-shadow:none!important;overflow:visible!important;
 direction:ltr!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending):not(.mine){align-self:flex-start!important}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble.mine:not(.f1124VoicePending){align-self:flex-end!important}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)::before,
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)::after{display:none!important;content:none!important}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)>.f1086VoiceRow{
 display:flex!important;align-items:center!important;flex-flow:row nowrap!important;gap:5px!important;
 box-sizing:border-box!important;width:100%!important;max-width:100%!important;min-width:0!important;
 min-height:44px!important;height:auto!important;margin:0!important;padding:4px 10px!important;
 border:0!important;border-radius:999px!important;background:#26343b!important;background-image:none!important;
 box-shadow:none!important;color:#fff!important;direction:ltr!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble.mine:not(.f1124VoicePending)>.f1086VoiceRow{
 background:#194778!important;background-image:none!important;color:#fff!important;
}
/* The menu remains the original button and handler. Reserve space on every
   player with a direct menu trigger, including verified agents. */
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending):has(>.bubble-action-trigger)>.f1086VoiceRow{
 padding-right:42px!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)>.bubble-action-trigger{
 position:absolute!important;left:auto!important;right:2px!important;top:0!important;bottom:auto!important;
 transform:none!important;display:flex!important;align-items:center!important;justify-content:center!important;
 width:38px!important;height:44px!important;min-width:38px!important;min-height:44px!important;
 margin:0!important;padding:0!important;box-sizing:border-box!important;border:0!important;
 border-radius:22px!important;background:transparent!important;color:white!important;
 z-index:5!important;opacity:1!important;pointer-events:auto!important;touch-action:manipulation!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)>.f1086VoiceRow>button{
 display:flex!important;align-items:center!important;justify-content:center!important;
 flex:0 0 30px!important;width:30px!important;min-width:30px!important;min-height:30px!important;height:30px!important;
 margin:0!important;padding:0!important;border:0!important;border-radius:50%!important;background:rgba(255,255,255,.12)!important;
 color:white!important;box-shadow:none!important;font-size:0!important;touch-action:manipulation!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)>.f1086VoiceRow>button::after{
 content:""!important;display:block!important;width:0!important;height:0!important;border-top:7px solid transparent!important;
 border-bottom:7px solid transparent!important;border-left:10px solid white!important;margin-left:2px!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)>.f1086VoiceRow>button[aria-label="Pause voice message"]::after{
 width:10px!important;height:14px!important;border:0!important;border-left:3px solid white!important;
 border-right:3px solid white!important;box-sizing:border-box!important;margin-left:0!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)>.f1086VoiceRow>input[type="range"]{
 flex:1 1 0!important;width:0!important;min-width:0!important;max-width:100%!important;height:26px!important;
 padding:0!important;margin:0!important;accent-color:#d9efff!important;background:transparent!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending) .f1086VoiceTime{
 flex:0 0 auto!important;position:static!important;font-size:11px!important;line-height:15px!important;
 white-space:nowrap!important;font-variant-numeric:tabular-nums!important;margin:0!important;padding:0!important;color:#fff!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)>small{
 position:static!important;display:flex!important;flex-wrap:wrap!important;justify-content:flex-end!important;align-items:center!important;
 gap:4px!important;max-width:100%!important;padding:0 5px!important;margin:0!important;background:transparent!important;
 line-height:14px!important;font-size:10px!important;
}
html body #activeChatPanel #messages#messages .bubble.f1086VoiceBubble:not(.f1124VoicePending)>audio[hidden]{display:none!important}
</style>'''
assert 'v122VoiceLayout' not in s
# App archive contains subsequent style blocks after the closing body; append
# last to override older appearance rules, as in the preceding UI patch.
s+='\n'+style+'\n'
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.182"')==1
g.write_text(t.replace('versionName = "1.2.182"','versionName = "1.2.183"'))
print('V122: capsule voice players, fixed menu spacing, existing playback and delete handlers preserved',flush=True)


# V123: latency improvements without changing privacy, delivery truth or retention.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# Reserve a voice preparation slot for an explicit Play tap. Background
# prefetch uses two slots; a user-requested job may use a third.
rep("function v33VoicePump(){while(v33VoiceActive<3&&v33VoiceQueue.length){const job=v33VoiceQueue.shift();if(!job.alive()){job.resolve(false);continue;}v33VoiceActive++;Promise.resolve().then(job.run).then(job.resolve,()=>job.resolve(false)).finally(()=>{v33VoiceActive--;v33VoicePump();});}}",
"""function v33VoicePump(){
 while(v33VoiceQueue.length){
  const job=v33VoiceQueue[0];
  if(!job.alive()){v33VoiceQueue.shift();job.resolve(false);continue;}
  if(v33VoiceActive>=(job.urgent?3:2))break;
  v33VoiceQueue.shift();v33VoiceActive++;
  Promise.resolve().then(job.run).then(job.resolve,()=>job.resolve(false)).finally(()=>{v33VoiceActive--;v33VoicePump();});
 }
}""")
rep("function v33VoicePrepare(run,alive,urgent=false){return new Promise(resolve=>{const job={run,alive,resolve};if(urgent)v33VoiceQueue.unshift(job);else v33VoiceQueue.push(job);v33VoicePump();});}",
"""function v33VoicePrepare(run,alive,urgent=false){
 let job;const result=new Promise(resolve=>{job={run,alive,resolve,urgent};if(urgent)v33VoiceQueue.unshift(job);else v33VoiceQueue.push(job);v33VoicePump();});
 result.prioritize=()=>{const i=v33VoiceQueue.indexOf(job);if(i>=0){job.urgent=true;v33VoiceQueue.splice(i,1);v33VoiceQueue.unshift(job);v33VoicePump();}};
 return result;
}""")
# Promote a queued preparation if the user taps Play before prefetch starts.
rep("let busy=false,loaded=false,url=null,pending=null,expiry=0,near=null,watch=null,requested=false;","let busy=false,loaded=false,url=null,pending=null,queuedPreparation=null,expiry=0,near=null,watch=null,requested=false;")
rep("if(pending)return pending;pending=v33VoicePrepare(async()=>{if(!alive())return false;","if(pending){if(urgent)queuedPreparation?.prioritize?.();return pending;}queuedPreparation=v33VoicePrepare(async()=>{if(!alive())return false;")
rep("},alive,urgent).finally(()=>{pending=null;});return pending;};","},alive,urgent);pending=queuedPreparation.finally(()=>{pending=null;queuedPreparation=null;});return pending;};")
# Deliver already-known conversation rows without waiting for a directory
# lookup needed only by unknown conversations. Preserve the existing final
# cache refresh, cursor and authenticated owner guard.
rep("if(rows.some(m=>!chatOrderCache.byConversation?.[m.conversation_id]))await refreshChatOrderCache();if(me?.id!==o)return;for(const m of rows){v67Receive(m,o);window.f1028Incoming?.(m);}",
"""const unknown=[];
 const receive=m=>{v67Receive(m,o);window.f1028Incoming?.(m);};
 for(const m of rows){if(me?.id!==o)return;if(chatOrderCache.byConversation?.[m.conversation_id])receive(m);else unknown.push(m);}
 if(unknown.length){await refreshChatOrderCache();if(me?.id!==o)return;for(const m of unknown)receive(m);}""")
# Reuse existing bounded TURN cache/in-flight request. Prewarm on the home
# screen too, without requesting camera/mic or bypassing biometric checks.
rep('(()=>{const warm=()=>{if(me?.id&&!document.hidden&&!activeCall&&!window.v46Hidden?.())void f1055RTCConfig();};window.addEventListener("online",warm);document.addEventListener("visibilitychange",warm);})();',
'''(()=>{
 let lastOwner='',lastWarm=0;
 const warm=()=>{
  const owner=me?.id;
  if(!owner||document.hidden||activeCall||f1055Starting||window.v46Hidden?.()||navigator.onLine===false)return;
  if(window.LUMZAAndroid?.isBiometricLockEnabled?.()&&!window.LUMZAAndroid?.isBiometricUnlocked?.())return;
  const now=Date.now();
  if(lastOwner===owner&&now-lastWarm<15000)return;
  lastOwner=owner;lastWarm=now;void f1055RTCConfig();
 };
 window.addEventListener("online",()=>{lastWarm=0;warm();});
 document.addEventListener("visibilitychange",warm);
 window.addEventListener("focus",warm);
 setInterval(warm,30000);
})();''')
# Verify the JS blocks and test urgent queue admission with a mocked queue.
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(k in raw for k in ('function v33VoicePump','const unknown=[];','lastOwner===owner&&now-lastWarm')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
start=s.index('function v33VoicePump()')
end=s.index('function v31AudioCard(',start)
queue=s[start:end]
subprocess.run(['node','-e',"""
const assert=require('node:assert/strict');
let v33VoiceActive=0,v33VoiceQueue=[];
"""+queue+"""
;(async()=>{
 const release=[];const run=()=>new Promise(r=>release.push(r));
 const a=v33VoicePrepare(run,()=>true),b=v33VoicePrepare(run,()=>true),c=v33VoicePrepare(run,()=>true);
 await Promise.resolve();assert.equal(v33VoiceActive,2);assert.equal(v33VoiceQueue.length,1);
 c.prioritize();await Promise.resolve();assert.equal(v33VoiceActive,3);assert.equal(v33VoiceQueue.length,0);
 release.forEach(r=>r(true));await Promise.all([a,b,c]);console.log('Voice queue priority verified');
})().catch(e=>{console.error(e);process.exitCode=1;});
"""],check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.183"')==1
g.write_text(t.replace('versionName = "1.2.183"','versionName = "1.2.184"'))
print('V123: prioritize requested voice playback, immediate known-chat catch-up, bounded foreground TURN warmup',flush=True)


# V124: temporary system telephone interruption, scoped to the existing call ID.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("function f1131CallPhase(pc=peer){\n const c=activeCall;if(!c)return 'Calling…';","function f1131CallPhase(pc=peer){\n const c=activeCall;if(!c)return 'Calling…';\n if(window.v124Held?.())return 'Hold';")
rep("function f1076Play(){const call=activeCall?.id,","function f1076Play(){if(window.v124Held?.())return;const call=activeCall?.id,")
rep("async function f1076Tick(s){\n if(!f1076Current(s)||!s.pc.remoteDescription)return;","async function f1076Tick(s){\n if(!f1076Current(s)||!s.pc.remoteDescription)return;\n if(window.v124Held?.()){window.v124ResetWatchdog?.(s);return;}")
rep("function v22EndStalled(s){if(!f1076Current(s)||s.v22Ending)return;","function v22EndStalled(s){if(!f1076Current(s)||s.v22Ending||window.v124Held?.())return;")
rep("if(sig.payload?.f1086==='ringing'){","if(sig.signal_type==='offer'&&sig.payload?.v124SystemHold===true){window.v124RemoteHold?.(sig);return;}\n  if(sig.payload?.f1086==='ringing'){")
rep("['hangup','reject'].includes(sig.signal_type)||sig.payload?.f1086==='ringing'","['hangup','reject'].includes(sig.signal_type)||sig.payload?.f1086==='ringing'||sig.payload?.v124SystemHold===true")
rep("async function cleanupCall(message=''){\n","async function cleanupCall(message=''){\n window.v124ClearHold?.();\n")
# Explicitly prevent changing the ordinary mute/camera preference during a hold.
rep("$('f1055Mute').onclick=()=>{const tracks=","$('f1055Mute').onclick=()=>{if(window.v124Held?.())return;const tracks=")
rep("$('f1055Camera').onclick=()=>{const tracks=","$('f1055Camera').onclick=()=>{if(window.v124Held?.())return;const tracks=")
s+=r'''
<script id="v124SystemHold">
(()=>{
 let state=null;
 const ready=()=>!!(me?.id&&activeCall?.id&&(f1055Connected||activeCall.accepted||peer?.remoteDescription));
 function scoped(){
  if(!ready())return null;
  if(state?.id!==activeCall.id||state.owner!==me.id)state={id:activeCall.id,owner:me.id,local:false,remote:false,remoteSeq:0,seq:0,tracks:new Map(),held:false,sendPending:false};
  return state;
 }
 function current(st){return state===st&&me?.id===st.owner&&activeCall?.id===st.id;}
 window.v124Held=()=>!!(state&&current(state)&&(state.local||state.remote));
 window.v124ResetWatchdog=s=>{
  const now=Date.now();s.started=now;s.lastAudio=now;s.lastVideo=now;s.v22FaultAt=0;s.disconnectedAt=0;s.v30LocalFaultAt=0;s.v30OutSince=0;s.v30OutLast=0;s.v33StatsFaultAt=0;s.v58MicFaultAt=0;s.audioStalled=false;
 };
 function paint(st){
  if(!current(st))return;
  const hold=st.local||st.remote;
  if(hold){
   for(const track of [...(localStream?.getTracks()||[]),...(peer?.getSenders().map(x=>x.track).filter(Boolean)||[])]){
    if(!st.tracks.has(track))st.tracks.set(track,track.enabled);
    track.enabled=false;
   }
   const a=$('f1076RemoteAudio');if(a){a.muted=true;a.pause();}
   if(!st.held){st.held=true;v23StopRecoveryCue();if(f1076State)window.v124ResetWatchdog(f1076State);}
   $('callSubheading').textContent='Hold';
   $('callOverlay').classList.add('v124Held');
  }else if(st.held){
   st.held=false;
   for(const [track,wasEnabled] of st.tracks){if(track.readyState==='live')track.enabled=wasEnabled;}
   st.tracks.clear();$('callOverlay').classList.remove('v124Held');
   if(f1076State)window.v124ResetWatchdog(f1076State);
   try{window.LUMZAAndroid?.v62AutoAudio?.(st.id,activeCall.callType);}catch(_){}
   f1076Play();f1131PaintPhase();if(f1076State)void f1076Tick(f1076State);void f1012Reconcile(st.id);
  }
 }
 function announce(st){
  if(!current(st)||st.sendPending)return;
  st.sendPending=true;const seq=st.seq,held=st.local;
  void sendCallSignal('offer',{v124SystemHold:true,held,seq}).catch(()=>{if(current(st)&&st.seq===seq)setTimeout(()=>announce(st),1500);}).finally(()=>{
   st.sendPending=false;if(current(st)&&st.seq!==seq)announce(st);
  });
 }
 function nativeState(held){
  const st=scoped();if(!st||typeof held!=='boolean')return;
  if(st.local!==held){st.local=held;st.seq++;paint(st);announce(st);}
  else if(st.held)paint(st);
 }
 window.v124SystemInterrupt=nativeState;
 window.v124RemoteHold=sig=>{
  const st=scoped(),p=sig.payload;
  if(!st||sig.call_id!==st.id||sig.sender_id!==activeCall.otherUserId||sig.recipient_id!==st.owner||typeof p.held!=='boolean'||!Number.isSafeInteger(p.seq)||p.seq<=st.remoteSeq)return;
  st.remoteSeq=p.seq;st.remote=p.held;paint(st);
 };
 function sample(){
  const st=scoped();if(!st)return;
  try{const value=window.LUMZAAndroid?.v124TelephoneBusy?.(st.owner);if(value==='hold'||value==='idle')nativeState(value==='hold');}catch(_){}
  if(st.held)paint(st);
 }
 window.v124ClearHold=()=>{state=null;$('callOverlay')?.classList.remove('v124Held');};
 setInterval(sample,500);
 window.addEventListener('online',()=>{sample();const st=scoped();if(st?.seq)announce(st);});
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)sample();});
})();
</script>
<style id="v124SystemHoldStyle">
#callOverlay.v124Held #callSubheading{color:#ffca65!important;font-weight:800!important}
#callOverlay.v124Held #f1055Mute,#callOverlay.v124Held #f1055Camera{opacity:.45!important}
</style>
'''
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v124' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
# AudioManager exposes system telephony mode without requesting call-log access,
# phone number or contacts. Native UI-thread sampling complements WebView timers.
p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
rep("    private var f1122StatusPip = false",
"""    private var f1122StatusPip = false
    private val v124PhoneHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private var v124Watching = false
    private var v124LastState: Boolean? = null
    private fun v124Busy(): Boolean {
        val audio = getSystemService(android.media.AudioManager::class.java) ?: return false
        val mode = audio.mode
        return mode == android.media.AudioManager.MODE_IN_CALL || mode == android.media.AudioManager.MODE_RINGTONE
    }
    fun v124TelephoneBusy(owner: String): String {
        if (!f1092ShareAllowed(owner)) return ""
        return if (v124Busy()) "hold" else "idle"
    }
    private val v124PhonePoll = object : Runnable {
        override fun run() {
            if (!v124Watching || isDestroyed || !f1130ActiveCall()) return
            val busy = v124Busy()
            if (::web.isInitialized && f1092TrustedPage && v124LastState != busy) {
                v124LastState = busy
                web.evaluateJavascript("window.v124SystemInterrupt?.($busy)", null)
            }
            v124PhoneHandler.postDelayed(this, 500L)
        }
    }
    private fun v124WatchPhone(active: Boolean) {
        if (v124Watching == active) return
        v124Watching = active
        v124LastState = null
        v124PhoneHandler.removeCallbacks(v124PhonePoll)
        if (active) v124PhoneHandler.post(v124PhonePoll)
    }""")
rep('        f1130AudioCall=kind=="audio"\n        if(f1130ActiveCall()) {','        f1130AudioCall=kind=="audio"\n        v124WatchPhone(f1130ActiveCall())\n        if(f1130ActiveCall()) {')
rep("override fun onDestroy() {\n","override fun onDestroy() {\n        v124WatchPhone(false)\n")
rep('    @JavascriptInterface fun v62AutoAudio(id: String, kind: String): String = LumzaAudioRoute.begin(activity,id,kind)',
'''    @JavascriptInterface fun v124TelephoneBusy(owner: String): String = (activity as? MainActivity)?.v124TelephoneBusy(owner).orEmpty()
    @JavascriptInterface fun v62AutoAudio(id: String, kind: String): String = LumzaAudioRoute.begin(activity,id,kind)''')
p.write_text(s)
p=Path('app/src/main/java/com/lumza/app/LumzaAudioRoute.kt')
s=p.read_text()
rep("        if (savedMode == null) return \"\"\n        return runCatching {\n            a.mode = AudioManager.MODE_IN_COMMUNICATION","        if (savedMode == null) return \"\"\n        if (a.mode == AudioManager.MODE_IN_CALL || a.mode == AudioManager.MODE_RINGTONE) return applied\n        return runCatching {\n            a.mode = AudioManager.MODE_IN_COMMUNICATION")
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.184"')==1
g.write_text(t.replace('versionName = "1.2.184"','versionName = "1.2.185"'))
print('V124: system telephone hold, authenticated peer notification, preserve mute/camera state and resume existing call',flush=True)


# V125 / 1.2.186: disable accidental page zoom, unify direct/group hold handling.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
old='<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
new='<meta name="viewport" content="width=device-width,initial-scale=1,minimum-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">'
assert s.count(old)==1
s=s.replace(old,new,1)
anchor='function renderDirectory(rows){'
assert s.count(anchor)==1
s=s.replace(anchor,r"""
// Single gesture state, independent of row redraws. No native contextmenu shortcut.
let v125Press=null,v125SuppressUntil=0;
function v125Stop(){if(v125Press){clearTimeout(v125Press.timer);v125Press=null;}}
document.addEventListener('pointerdown',e=>{
 if(v125Press&&e.pointerId!==v125Press.id){v125Stop();return;}
 if(e.isPrimary)v125SuppressUntil=0;
},true);
document.addEventListener('pointermove',e=>{
 const p=v125Press;if(p&&e.pointerId===p.id&&Math.hypot(e.clientX-p.x,e.clientY-p.y)>10)v125Stop();
}, {capture:true,passive:true});
document.addEventListener('pointerup',e=>{
 if(v125Press?.id===e.pointerId)v125Stop();
 if(v125SuppressUntil>performance.now())v125SuppressUntil=performance.now()+750;
},true);
document.addEventListener('pointercancel',v125Stop,true);
document.addEventListener('scroll',v125Stop,{capture:true,passive:true});
window.addEventListener('blur',v125Stop);
document.addEventListener('visibilitychange',()=>{if(document.hidden)v125Stop();});
document.addEventListener('click',e=>{
 if(v125SuppressUntil>performance.now()&&e.detail!==0){e.preventDefault();e.stopImmediatePropagation();v125SuppressUntil=0;}
},true);
function v125BindChatHold(row,onHold,onStart){
 row.oncontextmenu=e=>{e.preventDefault();e.stopPropagation();};
 row.addEventListener('pointerdown',e=>{
  if(!e.isPrimary||e.button!==0)return;
  onStart();v125Stop();
  if(f44HoldIsSelection())return;
  const p={id:e.pointerId,x:e.clientX,y:e.clientY,owner:me?.id,row,timer:null};
  v125Press=p;
  p.timer=setTimeout(()=>{
   if(v125Press!==p||!row.isConnected||!p.owner||me?.id!==p.owner||chatHistoryOpen){v125Stop();return;}
   v125Stop();v125SuppressUntil=performance.now()+1200;
   onHold({type:'longpress',preventDefault(){},stopPropagation(){},clientX:p.x,clientY:p.y});
  },600);
 },{passive:true});
 row.addEventListener('pointerleave',e=>{if(v125Press?.row===row&&v125Press.id===e.pointerId)v125Stop();});
}
function f44HoldIsSelection(){return f44Selected.size>0;}
"""+anchor,1)
a=s.index('el.oncontextmenu=ev=>{ev.preventDefault();ev.stopPropagation();if(chatHoldFired)')
b=s.index('el.onclick=async(ev)=>{if(chatHoldFired)',a)
s=s[:a]+"""let chatHoldFired=false;v125BindChatHold(el,ev=>{chatHoldFired=true;showChatActions(u,el,ev);},()=>{chatHoldFired=false;if(f46HoldKey===el.dataset.f44Key)f46HoldUntil=0;});"""+s[b:]
a=s.index('row.oncontextmenu=ev=>{ev.preventDefault();ev.stopPropagation();if(row.dataset.longPressed')
b=s.index('section.append(row);',a)
s=s[:a]+"""v125BindChatHold(row,ev=>{row.dataset.longPressed='1';showGroupChatActions(g,row,ev);},()=>{row.dataset.longPressed='0';if(f46HoldKey===row.dataset.f44Key)f46HoldUntil=0;});"""+s[b:]
s+='\n<style id="v125-chat-touch">#userList .contact{touch-action:pan-y!important;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none}#userList .contact *{-webkit-touch-callout:none}#messageImageViewer img{touch-action:none!important}</style>\n'
# The photo viewer already implements its own pinch and double-tap scaling.
assert 'f1103-photo-zoom-js' in s
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v125BindChatHold' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
g=Path('app/build.gradle.kts')
t=g.read_text()
assert t.count('versionName = "1.2.185"')==1
g.write_text(t.replace('versionName = "1.2.185"','versionName = "1.2.186"'))
print('V125: fixed app viewport and 600ms contact hold; preserved photo zoom',flush=True)


# V126: permanently remove the old recipient dialog from the final APK.
# Every incoming Android share uses the existing Chats list and actual composer.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
for old_id in ('f1092ShareInbox','v89NativePhotoShare'):
    s,n=re.subn(r'<script\s+id="'+old_id+r'"[^>]*>[\s\S]*?</script\s*>','',s,count=1,flags=re.I)
    assert n==1,('Expected legacy share script',old_id)
share_js=r"""
(()=>{
 const bridge=window.LUMZAAndroid;
 if(!bridge?.f1092ShareMeta)return;
 const list=$('userList'),view=$('chatsView'),composer=document.querySelector('.compose-wrap');
 if(!list||!view||!composer)return;
 let pending=null,busy=false,shown='',queue=null;
 const strip=document.createElement('div');
 strip.id='v126ShareStrip';strip.hidden=true;
 strip.style.cssText='display:flex;align-items:center;gap:8px;padding:8px 12px;background:var(--panel,#163139);color:var(--text,#fff);flex:none';
 const label=document.createElement('span');label.style.flex='1';
 const cancel=document.createElement('button');cancel.type='button';cancel.className='btn';cancel.textContent='Cancel';
 strip.append(label,cancel);view.insertBefore(strip,view.firstChild);
 const css=document.createElement('style');
 css.textContent='#v126ShareStrip[hidden]{display:none!important}';
 document.head.append(css);
 function clearNative(p){try{bridge.f1092ClearShare(p.owner,p.share.token)}catch(_){}}
 function reset(clear=true){const p=pending;pending=null;busy=false;strip.hidden=true;if(clear&&p)clearNative(p);}
 cancel.onclick=()=>reset();
 function valid(p){return pending===p&&me?.id===p.owner;}
 function draftBusy(){return !!selectedMedia||!!$('messageInput').value.trim()||$('f50photo')?.hidden===false;}
 function stageText(text){const input=$('messageInput');input.value=text||'';input.dispatchEvent(new Event('input',{bubbles:true}));}
 async function getFile(p,f){
  if(f.size>50*1024*1024)throw Error('Shared files must be 50 MB or smaller.');
  const r=await fetch('/lumza-share/'+encodeURIComponent(p.share.token)+'/'+f.index,{cache:'no-store'});
  if(!r.ok)throw Error('Shared file is no longer available.');
  const blob=await r.blob();
  if(!blob.size||blob.size>50*1024*1024)throw Error('Invalid or oversized attachment.');
  return new File([blob],f.name,{type:f.type||'application/octet-stream'});
 }
 function stageFile(file){selectMedia(file);if(!selectedMedia)throw Error('Attachment could not be prepared.');}
 function queueCurrent(q){return queue===q&&me?.id===q.p.owner&&chatHistoryOpen&&activeConversation===q.cid&&activeUser?.user_id===q.uid;}
 function dropQueue(clear=true){const q=queue;queue=null;if(q){q.bar.remove();if(clear)clearNative(q.p);}}
 function attachRemaining(p,cid,uid,remaining){
  if(!remaining.length){clearNative(p);return;}
  const bar=document.createElement('div'),status=document.createElement('span'),next=document.createElement('button'),stop=document.createElement('button');
  bar.id='v126ShareQueue';bar.style.cssText='display:flex;align-items:center;gap:8px;padding:6px;flex-wrap:wrap';
  next.type=stop.type='button';next.className=stop.className='btn';next.textContent='Next attachment';stop.textContent='Cancel remaining';
  bar.append(status,next,stop);composer.prepend(bar);
  const q={p,cid,uid,remaining,bar};queue=q;
  function draw(){status.textContent=q.remaining.length+' attachment(s) remaining';}
  draw();stop.onclick=()=>dropQueue();
  next.onclick=async()=>{
   if(!queueCurrent(q))return;
   if(draftBusy()){status.textContent='Send or remove the current draft first.';return;}
   next.disabled=true;
   try{
    const file=await getFile(p,q.remaining[0]);
    if(!queueCurrent(q)||draftBusy())return;
    stageFile(file);q.remaining.shift();
    if(!q.remaining.length)dropQueue();else draw();
   }catch(e){if(queueCurrent(q))status.textContent=e.message||'Could not prepare attachment.';}
   finally{next.disabled=false;}
  };
 }
 async function check(){
  if(busy||!me?.id||document.hidden||document.querySelector('dialog[open]'))return;
  const owner=me.id;let share;
  try{const raw=bridge.f1092ShareMeta(owner);if(!raw)return;share=JSON.parse(raw);}catch(_){return;}
  if(!share.token||share.token===shown||!Array.isArray(share.files))return;
  // Do not discard an unrelated unsent draft, call, or open photo preview.
  if(chatHistoryOpen&&draftBusy())return;
  if(chatHistoryOpen){closeChat(false);if(chatHistoryOpen)return;}
  if(me?.id!==owner)return;
  if(pending)reset(false);
  if(queue)dropQueue(false);
  activateAppView('chatsView',false);
  if($('directorySearch'))$('directorySearch').value='';
  hideChatActionMenu();
  pending={share,owner};shown=share.token;
  label.textContent='Choose a chat to share';strip.hidden=false;
  renderDirectory(cachedDirectory);void loadUsers().catch(()=>{});
 }
 list.addEventListener('click',async e=>{
  const p=pending,row=e.target.closest?.('.contact[data-f44-key]');
  if(!p||!row||currentAppView!=='chatsView'||chatHistoryOpen)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(busy||!valid(p))return;
  const key=row.dataset.f44Key||'',id=key.slice(2);let user=null,group=null;
  if(key.startsWith('u:')){
   user=cachedDirectory.find(u=>u.user_id===id);const cid=chatOrderCache.byPeer[id];
   if(!user||user.user_id===p.owner||window.f76IsHidden?.(user,null)||f1058Blocked(id,cid)||chatOrderCache.preferences?.[cid]?.is_locked||JSON.parse(localStorage.getItem(localKey('locked_chats'))||'[]').includes(id))return;
  }else if(key.startsWith('g:')){
   group=chatOrderCache.byConversation[id];
   if(!group||chatDeleted(id)||window.f76IsHidden?.(null,group)||chatOrderCache.preferences?.[id]?.is_locked)return;
   user={user_id:'group:'+id,group:true,group_name:group.group_name};
  }else return;
  busy=true;label.textContent='Opening chat…';
  try{
   if(!group&&!await f1009CanContact(user.user_id))throw Error('This contact is unavailable.');
   if(!valid(p)||chatHistoryOpen||currentAppView!=='chatsView')return;
   const files=p.share.files.slice(),first=files.length?await getFile(p,files[0]):null;
   if(!valid(p)||chatHistoryOpen||currentAppView!=='chatsView')return;
   await openChat(user,group);
   if(!valid(p))return;
   if(!chatHistoryOpen||activeUser?.user_id!==user.user_id||!activeConversation||(group&&activeConversation!==group.id))throw Error('Could not open this chat.');
   if(draftBusy())throw Error('Clear your current draft first.');
   if(first)stageFile(first);
   stageText(p.share.text||'');
   const cid=activeConversation,uid=user.user_id;
   // Never send on receipt or recipient selection: only the normal composer Send button sends.
   reset(false);
   attachRemaining(p,cid,uid,files.slice(1));
  }catch(e){
   if(valid(p)){
    if(chatHistoryOpen&&activeUser?.user_id===user.user_id&&!draftBusy())closeChat(false);
    label.textContent=e.message||'Could not prepare share.';
   }
  }finally{if(valid(p))busy=false;}
 },true);
 window.v89CheckNativeShare=()=>void check();
 setInterval(()=>{if(pending&&me?.id!==pending.owner)reset(false);else if(pending&&!busy&&(currentAppView!=='chatsView'||chatHistoryOpen))reset();if(queue&&!queueCurrent(queue))dropQueue();void check();},500);
 window.addEventListener('popstate',()=>{if(pending&&!busy)reset();},true);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)void check();});
 void check();
})();
"""
subprocess.run(['node','--check'],input=share_js.encode(),check=True)
s+='\n<script id="v126-full-page-share">\n'+share_js+'\n</script>\n'
assert 'Share to LUMZA' not in s, 'Legacy recipient popup returned'
assert 'id="f1092ShareInbox"' not in s and 'id="v89NativePhotoShare"' not in s
p.write_text(s)

# Request a full-screen Android task instead of a resizable freeform share window.
# Keep the existing video-call picture-in-picture declaration.
manifest=Path('app/src/main/AndroidManifest.xml')
m=manifest.read_text()
m,n=re.subn(r'(<activity\s+android:name="\.MainActivity"[^>]*?android:resizeableActivity=")true(")',r'\g<1>false\2',m,count=1)
assert n==1,'Expected resizable MainActivity declaration'
assert 'android:supportsPictureInPicture="true"' in m
manifest.write_text(m)
g=Path('app/build.gradle.kts')
t=g.read_text()
assert t.count('versionName = "1.2.186"')==1
g.write_text(t.replace('versionName = "1.2.186"','versionName = "1.2.187"'))
print('V126: legacy share modal removed; real Chats list and composer for all file types; non-resizable main activity',flush=True)


# V127: allow ordinary Android screenshots and user-started screen recording
# across LUMZA-owned screens. Do not request or start any capture.
root=Path('app/src/main')
for native in root.rglob('*'):
    if native.suffix not in ('.kt','.java'):continue
    code=native.read_text()
    original=code
    # Disable the secure-window bit only, preserving any other window flags.
    code=re.sub(r'(?m)^[ \t]*import[ \t]+(?:static[ \t]+)?android\.view\.WindowManager\.LayoutParams\.FLAG_SECURE[ \t]*;?[ \t]*\n','',code)
    code=re.sub(r'(?<![\w.])(?:(?:android\.view\.)?WindowManager\.LayoutParams\.|LayoutParams\.)?FLAG_SECURE\b','0',code)
    # SurfaceView can independently prevent capture even in a non-secure window.
    code=re.sub(r'\.setSecure\(\s*true\s*\)', '.setSecure(false)',code)
    if code!=original:native.write_text(code)
# Keep other Android permissions, authentication and capture consent unchanged.
g=Path('app/build.gradle.kts')
t=g.read_text()
assert t.count('versionName = "1.2.187"')==1
g.write_text(t.replace('versionName = "1.2.187"','versionName = "1.2.188"'))
print('V127: allow system screenshots and user-started screen recording in LUMZA screens',flush=True)


# V128: open chat documents directly with Android's native file handlers.
# Preserve message access, expiry and auto-clean rules; never auto-install APKs.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
doc_js=r"""function v31DocumentCard(el,m){
 const owner=me.id,b=document.createElement('button'),name=m.media_name||'document',id=String(m.id);
 b.className='file-link';b.type='button';b.title=name;el.classList.add('v160DocumentBubble');el.append(b);
 const isApk=/\.apk$/i.test(name);
 const allowed=()=>me?.id===owner&&activeConversation===m.conversation_id&&v31Allowed(owner,m);
 const bridge=window.LUMZAAndroid, native=!!bridge?.v128DocBegin;
 const key=()=>v31Persist(owner,m)?id:id+'-'+Math.random().toString(36).slice(2);
 const ready=()=>native&&v31Persist(owner,m)&&!!bridge.v130DocReady?.(owner,id,name);
 let bytes=0;
 const ext=(name.match(/\.([a-z0-9]{1,8})$/i)?.[1]||'FILE').toUpperCase();
 const label=ext.length<=5?ext:'FILE';
 const formatSize=n=>n>=1048576?(n/1048576).toFixed(1)+' MB':n>=1024?(n/1024).toFixed(1)+' KB':n+' B';
 const icon=document.createElementNS('http://www.w3.org/2000/svg','svg');
 icon.setAttribute('viewBox','0 0 40 48');icon.setAttribute('aria-hidden','true');icon.style.cssText='width:28px;height:34px;flex:none;display:block';
 const glyph={APK:'#829baf',PDF:'#b05e61',ZIP:'#b49b63',XLSX:'#588e73',XLS:'#588e73',DOCX:'#6489ae',DOC:'#6489ae'}[label]||'#829baf';
 const svg=(tag,attrs)=>{const n=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);return n;};
 icon.append(svg('path',{d:'M4 1H25L37 13V43Q37 47 33 47H8Q4 47 4 43Z',fill:glyph}),svg('path',{d:'M25 1V13H37Z',fill:'#d1dce5'}));
 const mark=svg('text',{x:'20',y:'33','font-size':label.length>4?'9':label.length>3?'10':'13','font-weight':'700','text-anchor':'middle',fill:'#fff'});mark.textContent=label;icon.append(mark);
 const info=document.createElement('span');info.style.cssText='display:flex;flex:1;min-width:0;flex-direction:column;gap:2px;align-items:flex-start;text-align:left';
 const title=document.createElement('span');title.textContent=name;title.style.cssText='display:block;max-width:100%;overflow-wrap:anywhere;font-weight:500;font-size:13px;line-height:1.25;text-align:left';
 const detail=document.createElement('span');detail.style.cssText='display:block;font-size:11px;font-weight:400;opacity:.75;text-align:left';
 const action=document.createElementNS('http://www.w3.org/2000/svg','svg');action.setAttribute('viewBox','0 0 24 24');action.setAttribute('aria-hidden','true');action.style.cssText='width:18px;height:18px;flex:none;opacity:1;color:#fff';
 const arrow=svg('path',{d:'M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4',fill:'none',stroke:'#fff','stroke-width':'1.8','stroke-linecap':'round','stroke-linejoin':'round'});action.append(arrow);
 info.append(title,detail);b.append(icon,info,action);
 const paint=(status)=>{if(!bytes&&ready())try{bytes=Number(bridge.v159DocSize?.(owner,id,name))||0;}catch(_){}const downloaded=ready();detail.textContent=(bytes>0?formatSize(bytes)+' · ':'')+ext+(status?' · '+status:'');arrow.setAttribute('d',downloaded?'M5 12l4 4L19 6':'M12 3v12m-5-5 5 5 5-5M4 17v4h16v-4');b.setAttribute('aria-label',name+' · '+detail.textContent+' · '+(downloaded?(isApk?'Install':'Open'):(isApk?'Download and install':'Download')));};
 b.style.cssText='display:flex;align-items:center;gap:7px;max-width:100%;width:100%;padding:0;border:0;background:transparent;color:#fff;text-align:left;white-space:normal;cursor:pointer;box-sizing:border-box;direction:ltr';paint();
 void v31Get(owner,m).then(blob=>{if(blob?.size&&allowed()&&b.isConnected&&!b.disabled){bytes=blob.size;paint();}}).catch(()=>{});
 const to64=blob=>new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result).split(',')[1]||'');reader.onerror=reject;reader.readAsDataURL(blob);});
 b.onclick=async e=>{
  e.stopPropagation();if(b.disabled||!allowed())return;b.disabled=true;
  let token='',finished=false;
  try{
   const fileKey=key();
   if(native&&v31Persist(owner,m)&&bridge.v128DocOpen(owner,fileKey,name)){paint();return;}
   if(isApk&&!native)throw Error('Install requires the updated LUMZA Android app');
   paint('Downloading…');
   let blob=await v31Get(owner,m);
   if(!allowed())return;
   if(!blob){
    const r=await sb.storage.from('lumza-media').createSignedUrl(m.media_url,300,{download:name});
    if(!allowed())return;if(r.error||!r.data?.signedUrl)throw Error('Download unavailable');
    if(!native){const a=document.createElement('a');a.href=r.data.signedUrl;a.download=name;a.rel='noopener noreferrer';document.body.append(a);a.click();a.remove();return;}
    paint('Downloading…');
    const response=await fetch(r.data.signedUrl,{cache:'no-store'});
    if(!response.ok)throw Error('Download unavailable');
    blob=await response.blob();
   }
   if(!allowed())return;
   if(!native){const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000);return;}
   bytes=blob.size;
   if(!blob.size||blob.size>50*1024*1024)throw Error('File must be 50 MB or smaller');
   token=bridge.v128DocBegin(owner,fileKey,name,blob.size,v31Persist(owner,m));
   if(!token)throw Error('Could not prepare document');
   for(let off=0;off<blob.size;off+=192*1024){
    if(!allowed())return;
    const part=await to64(blob.slice(off,off+192*1024));
    if(!allowed())return;
    if(!bridge.v128DocAppend(owner,token,part))throw Error('Could not save document');
    paint('Downloading '+Math.min(100,Math.round((off+192*1024)*100/blob.size))+'%');
    await new Promise(resolve=>setTimeout(resolve,0));
   }
   if(!allowed())return;
   if(!bridge.v128DocFinish(owner,token))throw Error('Could not finish document');
   finished=true;
   if(allowed()&&!bridge.v128DocOpen(owner,fileKey,name))throw Error('Could not open document');
  }catch(err){if(allowed()){const msg=err?.message||'Download unavailable. Try again.';window.lumzaNotice?.(msg);paint(msg+' · Tap to retry');}}
  finally{if(token&&!finished)bridge?.v128DocAbort(owner,token);b.disabled=false;if(finished||ready())paint();}
 };
}"""
s,n=re.subn(r'(?m)^function v31DocumentCard\(el,m\)\{[^\n]*\}',lambda _:doc_js,s,count=1)
assert n==1,'Expected original document card'
subprocess.run(['node','--check'],input=doc_js.encode(),check=True)
p.write_text(s)

p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
native=r"""    private data class V128Doc(val owner:String,val temporary:java.io.File,val finalFile:java.io.File,val size:Long)
    private val v128Docs=mutableMapOf<String,V128Doc>()
    private fun v128Allowed(owner:String)= (activity as? MainActivity)?.f1092ShareAllowed(owner)==true
    private fun v128Hash(raw:String):String=java.security.MessageDigest.getInstance("SHA-256").digest(raw.toByteArray(Charsets.UTF_8)).joinToString(""){"%02x".format(it.toInt() and 255)}
    private fun v128File(owner:String,key:String,name:String):java.io.File? {
        if(!key.matches(Regex("[A-Za-z0-9_-]{1,120}")))return null
        val clean=name.replace(Regex("[^\\p{L}\\p{N}._ ()-]"),"_").take(180).trim('.',' ').ifBlank{"document.bin"}
        val dir=java.io.File(activity.cacheDir,"lumza-documents/"+v128Hash(owner+"|"+key))
        return java.io.File(dir,clean)
    }
    @Synchronized @JavascriptInterface fun v128DocBegin(owner:String,key:String,name:String,size:Long,persist:Boolean):String {
        if(!v128Allowed(owner)||size<=0||size>50L*1024*1024)return ""
        return runCatching{
            val root=java.io.File(activity.cacheDir,"lumza-documents")
            val now=System.currentTimeMillis()
            root.listFiles()?.forEach{dir->if(dir.isDirectory&&now-dir.lastModified()>7L*24*60*60*1000&&!v128Docs.values.any{it.temporary.parentFile==dir})dir.deleteRecursively()}
            val file=v128File(owner,key,name)?:return ""
            file.parentFile?.mkdirs()
            val token=java.util.UUID.randomUUID().toString()
            val temp=java.io.File(file.parentFile,"."+token+".part")
            if(!temp.createNewFile())return ""
            v128Docs[token]=V128Doc(owner,temp,file,size)
            if(!persist)file.delete()
            token
        }.getOrDefault("")
    }
    @Synchronized @JavascriptInterface fun v128DocAppend(owner:String,token:String,data:String):Boolean {
        val doc=v128Docs[token]?:return false
        if(doc.owner!=owner||!v128Allowed(owner)||data.length>280000)return false
        return runCatching{
            val bytes=android.util.Base64.decode(data,android.util.Base64.DEFAULT)
            if(doc.temporary.length()+bytes.size>doc.size)return false
            doc.temporary.appendBytes(bytes);true
        }.getOrDefault(false)
    }
    @Synchronized @JavascriptInterface fun v128DocFinish(owner:String,token:String):Boolean {
        val doc=v128Docs[token]?:return false
        if(doc.owner!=owner||!v128Allowed(owner)||doc.temporary.length()!=doc.size)return false
        return runCatching{
            if(doc.finalFile.exists())doc.finalFile.delete()
            if(!doc.temporary.renameTo(doc.finalFile))return false
            doc.finalFile.parentFile?.setLastModified(System.currentTimeMillis())
            v128Docs.remove(token);true
        }.getOrDefault(false)
    }
    @Synchronized @JavascriptInterface fun v128DocAbort(owner:String,token:String){
        val doc=v128Docs[token]?:return
        if(doc.owner==owner){doc.temporary.delete();v128Docs.remove(token)}
    }
    @JavascriptInterface fun v130DocReady(owner:String,key:String,name:String):Boolean {
        if(!v128Allowed(owner))return false
        val file=v128File(owner,key,name)?:return false
        return file.isFile&&file.length()>0
    }
    @JavascriptInterface fun v159DocSize(owner:String,key:String,name:String):Long {
        if(!v128Allowed(owner))return 0L
        val file=v128File(owner,key,name)?:return 0L
        return if(file.isFile)file.length() else 0L
    }
    @JavascriptInterface fun v128DocOpen(owner:String,key:String,name:String):Boolean {
        if(!v128Allowed(owner))return false
        val file=v128File(owner,key,name)?:return false
        if(!file.isFile||file.length()<=0)return false
        activity.runOnUiThread{
            if(!v128Allowed(owner)||activity.isFinishing||activity.isDestroyed)return@runOnUiThread
            try{
                val uri=androidx.core.content.FileProvider.getUriForFile(activity,activity.packageName+".capture",file)
                val ext=file.extension.lowercase(java.util.Locale.ROOT)
                if(ext=="apk"&&android.os.Build.VERSION.SDK_INT>=26&&!activity.packageManager.canRequestPackageInstalls()){
                    android.app.AlertDialog.Builder(activity).setTitle("Install APK").setMessage("Allow LUMZA to install apps from this source, then return and tap Install on the file. Android will ask you to confirm installation.").setNegativeButton("Cancel",null).setPositiveButton("Open settings"){_,_->
                        runCatching{activity.startActivity(Intent(android.provider.Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,android.net.Uri.parse("package:"+activity.packageName)))}.onFailure{android.widget.Toast.makeText(activity,"Open Settings to allow LUMZA to install apps",android.widget.Toast.LENGTH_LONG).show()}
                    }.show()
                    return@runOnUiThread
                }
                val mime=if(ext=="apk")"application/vnd.android.package-archive" else android.webkit.MimeTypeMap.getSingleton().getMimeTypeFromExtension(ext)?:"application/octet-stream"
                val intent=Intent(Intent.ACTION_VIEW).setDataAndType(uri,mime).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                intent.clipData=android.content.ClipData.newRawUri("LUMZA document",uri)
                activity.startActivity(intent)
            }catch(_:Exception){
                android.widget.Toast.makeText(activity,"No app available to open this file",android.widget.Toast.LENGTH_LONG).show()
            }
        }
        return true
    }

"""
anchor='    @JavascriptInterface fun f1048OpenAttachment(raw: String): Boolean {'
assert s.count(anchor)==1,'Expected existing attachment bridge'
p.write_text(s.replace(anchor,native+anchor,1))

paths=Path('app/src/main/res/xml/lumza_capture_paths.xml')
s=paths.read_text()
assert s.count('</paths>')==1
paths.write_text(s.replace('</paths>','<cache-path name="lumza_documents" path="lumza-documents/"/></paths>',1))

# Android itself must request installation consent; never bypass it.
manifest=Path('app/src/main/AndroidManifest.xml')
m=manifest.read_text()
if 'android.permission.REQUEST_INSTALL_PACKAGES' not in m:
    m=m.replace('<uses-permission android:name="android.permission.INTERNET" />','<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />',1)
assert 'android.permission.REQUEST_INSTALL_PACKAGES' in m
manifest.write_text(m)
g=Path('app/build.gradle.kts')
t=g.read_text()
assert t.count('versionName = "1.2.188"')==1
g.write_text(t.replace('versionName = "1.2.188"','versionName = "1.2.189"'))
print('V128: chat document opens via private local file and native Android viewer; explicit APK install confirmation',flush=True)


# V129: a missing server row is not a local delete event.
# Preserve existing explicit hidden/expiry/delete-for-everyone checks.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
a="for(const m of cached){if(!latestIds.has(String(m.id))&&(!boundary||m.created_at>=boundary)&&f1104Cache.get(conv)?.get(m.id)===v116Snapshot.get(m.id)){pane.querySelector('[data-msg=\"'+m.id+'\"]')?.remove();f1104Cache.get(conv)?.delete(m.id);}}"
b="for(const m of cached){if(f1013Hidden(m,owner)||m.deleted_for_everyone){pane.querySelector('[data-msg=\"'+m.id+'\"]')?.remove();f1104Cache.get(conv)?.delete(m.id);}}"
assert s.count(a)==1,'Expected server-missing reconciliation'
s=s.replace(a,b,1)
a="for(const m of f1104Rows(cid)){if(!latest.has(m.id)&&(!boundary||m.created_at>=boundary))f1104Cache.get(cid)?.delete(m.id);}"
b="for(const m of f1104Rows(cid)){if(f1013Hidden(m,owner)||m.deleted_for_everyone)f1104Cache.get(cid)?.delete(m.id);}"
assert s.count(a)==1,'Expected prefetch reconciliation'
s=s.replace(a,b,1)
# Do not silently discard the recent history merely because seven days passed.
a='saved?.owner===owner&&Date.now()-saved.at<7*86400000'
assert s.count(a)==1
s=s.replace(a,'saved?.owner===owner',1)
# Keep existing privacy controls and bounded warm cache; this is not a durable
# full-history acknowledgement and must not authorize ordinary server purges.
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'function f1104Remember' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
g=Path('app/build.gradle.kts')
t=g.read_text()
assert t.count('versionName = "1.2.189"')==1
g.write_text(t.replace('versionName = "1.2.189"','versionName = "1.2.190"'))
print('V129: preserve locally cached chat messages across server retention cleanup',flush=True)

# V130: explicit APK download/install card and Android installation permission flow.
g=Path("app/build.gradle.kts")
t=g.read_text()
assert t.count('versionName = "1.2.190"')==1
g.write_text(t.replace('versionName = "1.2.190"','versionName = "1.2.191"'))
print("V130: in-chat download/install card, cached file reuse and explicit Android install permission",flush=True)



# V131: download complete voice blobs before playback; retain existing privacy gates.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
start=s.index('function v31AudioCard(')
end=s.find('\nfunction ',start+1)
assert end>start
part=s[start:end]
a="const {data,error}=await sb.storage.from('lumza-media').createSignedUrl(m.media_url,3600);if(!alive()||error||!data?.signedUrl)return false;a.preload='auto';a.src=data.signedUrl;expiry=Date.now()+3600000;loaded=true;return true;"
b="""const {data,error}=await sb.storage.from('lumza-media').createSignedUrl(m.media_url,300);if(!alive()||error||!data?.signedUrl)return false;const response=await fetch(data.signedUrl,{cache:'no-store',signal:AbortSignal.timeout(120000)});if(!alive()||!response.ok||Number(response.headers.get('content-length'))>v31MaxVideo)return false;const full=await response.blob();if(!alive()||!full.size||full.size>v31MaxVideo)return false;const complete=new Blob([full],{type:m.media_type||full.type||'audio/webm'});if(v31Persist(owner,m))await v31Put(owner,m,complete);if(!alive())return false;if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(complete);a.preload='auto';a.src=url;expiry=Infinity;loaded=true;return true;"""
assert part.count(a)==1,'Expected voice streaming fallback'
part=part.replace(a,b,1)
a="const dispose=()=>"
b="""const voiceTime=el.querySelector('.f1086VoiceTime');
 if(voiceTime&&!loaded)voiceTime.textContent='Tap to load';
 a.addEventListener('error',()=>{if(!alive())return;loaded=false;expiry=0;if(url){URL.revokeObjectURL(url);url=null;}if(voiceTime)voiceTime.textContent='Retry';});
 const dispose=()=>"""
assert part.count(a)==1,'Expected voice disposal'
part=part.replace(a,b,1)
s=s[:start]+part+s[end:]
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'function v31AudioCard' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
g=Path('app/build.gradle.kts')
t=g.read_text()
assert t.count('versionName = "1.2.191"')==1
g.write_text(t.replace('versionName = "1.2.191"','versionName = "1.2.192"'))
print('V131: complete voice file download and local cache before playback; no premature cleanup acknowledgement',flush=True)



# V132: ordinary chats must not wait for unnecessary cleanup or discard a Send tap.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def v132rep(a,b):
 global s
 assert s.count(a)==1,('V132 anchor',a[:120],s.count(a))
 s=s.replace(a,b,1)

# Mark only successful server replies as confirmation of the current clean state.
v132rep('st.limit=data.limit;for(const id of data.hidden||[])',
         'st.limit=data.limit;st.v132ConfirmedAt=Date.now();for(const id of data.hidden||[])')
# A fresh OFF confirmation from both independent privacy features permits an
# ordinary chat to leave without an exit-clean RPC. Unknown/active stays fail-closed.
v132rep('seen.delete(k);ack.delete(k);const ticket={ids,promise:null,receipt:null};',
         '''seen.delete(k);ack.delete(k);
 if(st.limit===null&&Date.now()-(st.v132ConfirmedAt||0)<20000&&window.v132CodeKnownOff?.(cid,owner)&&!inflight.has(k)&&!pending.has(k))return;
 const ticket={ids,promise:null,receipt:null};''')

# Do not serialize an unnecessary close for a chat confirmed to have no code lease.
v132rep("if(old&&me?.id===old.owner)void rpc('close',old).catch(()=>{});",
         "if(old&&me?.id===old.owner&&(was||old.v132NeedsClose!==false))void rpc('close',old).catch(()=>{});")
v132rep("state=r.status||'off';offer=r.offer||'';checked=true;",
         "state=r.status||'off';offer=r.offer||'';checked=true;x.v132NeedsClose=state==='enabled';x.v132CheckedAt=Date.now();")
v132rep("state=r.status||'off';checked=true;opened=r.unlocked===true;lastRenew=Date.now();",
         "state=r.status||'off';checked=true;opened=r.unlocked===true;lastRenew=Date.now();x.v132NeedsClose=state==='enabled';x.v132CheckedAt=Date.now();")
v132rep("const prior=sendMessage;",
         """window.v132CodeKnownOff=(cid,owner)=>!!(ctx&&ctx.cid===cid&&ctx.owner===owner&&checked&&state==='off'&&!opened&&!busy&&Date.now()-(ctx.v132CheckedAt||0)<15000);
 let v132SendWait=null;
 const prior=sendMessage;""")
# A tap during the initial status check waits for that same check, rather than
# being silently discarded. Preserve the exact draft and chat identity, and
# do not transmit a code or message to the wrong chat after navigation.
v132rep("""if(ctx&&!checked){if(checking||busy)return false;await poll();}
 if(ctx&&!checked){feedback='Message code status unavailable. Please retry.';paint();return false;}""",
         """if(ctx&&!checked){
  const x=ctx,epoch=seq,draft=input.value,file=selectedMedia;
  if(v132SendWait)return false;
  const ticket={};v132SendWait=ticket;
  const deadline=Date.now()+8000;
  const btn=document.getElementById('sendMessage');
  btn?.setAttribute('aria-busy','true');
  try{
   while(valid(x,epoch)&&!checked&&Date.now()<deadline){
    if(!checking&&!busy){void poll();}
    await new Promise(resolve=>setTimeout(resolve,100));
   }
   if(!valid(x,epoch)||input.value!==draft||selectedMedia!==file)return false;
   if(!checked){window.f1092Notice?.('Connection unavailable. Message kept. Tap Send to retry.');return false;}
   if(state==='enabled'&&!opened){feedback='Enter your message code first.';paint();return false;}
  }finally{if(v132SendWait===ticket){v132SendWait=null;btn?.removeAttribute('aria-busy');}}
 }""")

# Display loading feedback rather than an unexplained empty history while
# retaining all existing access, local visibility and cleanup checks.
v132rep("async function loadMessages(){",
         """let v132LoadEpoch=0;
 async function loadMessages(){
  const pane=$('messages'),epoch=++v132LoadEpoch;
  if(pane)pane.dataset.v132Loading='1';
  try{return await v132LoadMessagesCore();}
  finally{if(pane&&epoch===v132LoadEpoch)delete pane.dataset.v132Loading;}
 }
 async function v132LoadMessagesCore(){""")

# High-contrast document card independent of custom message text colours.
s+='''
<style id="v132ChatFeedback">
html body #messages[data-v132-loading="1"]:empty::before{content:"Loading messages…";display:block;padding:18px;text-align:center;color:#b5c3cb;font-size:13px}
html body #sendMessage[aria-busy="true"]{opacity:.65}
html body #activeChatPanel #messages .bubble button.file-link,html body #activeChatPanel #messages .bubble button.file-link span{color:#fff!important;text-decoration:none!important;text-shadow:none!important}
html body #activeChatPanel #messages .bubble.v160DocumentBubble{box-sizing:border-box!important;width:fit-content!important;min-width:0!important;max-width:min(78vw,272px)!important;padding:7px 9px 5px!important;min-height:0!important;border-radius:12px!important;box-shadow:none!important}
html body #activeChatPanel #messages .bubble.v160DocumentBubble>button.file-link{display:flex!important;align-items:center!important;gap:7px!important;min-width:0!important;max-width:100%!important;width:100%!important;min-height:0!important;padding:0!important;margin:0!important;border:0!important;outline:0;box-shadow:none!important;background:transparent!important;border-radius:0!important;color:#fff!important;text-align:left!important}
html body #activeChatPanel #messages .bubble.v160DocumentBubble>button.file-link:focus-visible{outline:2px solid #fff;outline-offset:2px}
html body #activeChatPanel #messages .bubble.v160DocumentBubble>button.file-link svg{color:#fff!important;flex-shrink:0!important}
html body #activeChatPanel #messages .bubble.v160DocumentBubble>small{margin-top:3px!important;font-size:11px!important;line-height:1.2!important}
</style>
'''
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(k in raw for k in ('v132LoadMessagesCore','v132ConfirmedAt','v132SendWait')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
g=Path('app/build.gradle.kts')
t=g.read_text()
assert t.count('versionName = "1.2.192"')==1
g.write_text(t.replace('versionName = "1.2.192"','versionName = "1.2.193"'))
print('V132: confirmed ordinary-chat fast exit, retain send taps during privacy checks, clear document contrast',flush=True)



# V133: state reads do not queue behind a previous chat's unlock/close.
# Mutating operations remain serialized; unknown code state still fails closed.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def v133rep(a,b):
 global s
 assert s.count(a)==1,('V133 anchor',a[:120],s.count(a))
 s=s.replace(a,b,1)
v133rep("function rpc(action,x,code=null){\n  const run=async()=>{if(me?.id!==x.owner)throw Error('Account changed');",
"""function rpc(action,x,code=null){
  if(action==='state')return (async()=>{
   if(me?.id!==x.owner)throw Error('Account changed');
   const {data,error}=await sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:null}).abortSignal(AbortSignal.timeout(12000));
   if(error)throw error;if(me?.id!==x.owner)throw Error('Account changed');return data||{};
  })();
  const run=async()=>{if(me?.id!==x.owner)throw Error('Account changed');""")
# A slow network is not an immediate send failure. Keep the selected attachment
# and draft until the verified state arrives; no unverified send is permitted.
v133rep("const deadline=Date.now()+8000;", "const deadline=Date.now()+18000;")
v133rep("if(!checked){window.f1092Notice?.('Connection unavailable. Message kept. Tap Send to retry.');return false;}",
"""if(!checked){try{f1013Toast('Still connecting. Your message or attachment is kept. Tap Send to retry.');}catch(_){}return false;}""")
# A stalled initial status check should be retried rather than indefinitely
# waiting on the last status timestamp. Avoid aggressive retry loops.
v133rep("}catch(_){if(valid(x,epoch)&&state==='enabled'){lastCheck=0;/* keep last known state; send verifies the lease if stale */}}",
"""}catch(_){if(valid(x,epoch)){if(state==='enabled'){lastCheck=Date.now()-1500;/* send still verifies a stale lease */}else if(!checked){lastCheck=Date.now()-1500;}}}""")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v132SendWait' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
g=Path('app/build.gradle.kts')
t=g.read_text()
assert t.count('versionName = "1.2.193"')==1
g.write_text(t.replace('versionName = "1.2.193"','versionName = "1.2.194"'))
print('V133: independent bounded code-state request; preserve draft and existing access checks',flush=True)


# V134: align conference client with the live host-authorized conference RPC.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("Select LUMZA contacts. Up to 6 participants including you.","Select LUMZA contacts to invite. You can add more during the call.")
rep("const max=()=>Math.max(0,6-(s?s.members.filter(m=>m.state==='joined'||m.state==='invited').length:source?2:1));","const max=()=>Infinity;")
rep("if(group&&!s&&c.length<=max())for(const u of c)selected.add(u.user_id);","// Select contacts explicitly; do not invite the entire group automatically.\n ")
rep("if(input.checked&&selected.size>=max()){input.checked=false;status.textContent='Only '+max()+' additional contacts can be selected.';return;}","")
rep("owner,stream,config,members:r.members||[],peers:new Map()","owner,host:r.host_id||null,stream,config,members:r.members||[],peers:new Map()")
rep("head.append(s.title,s.clock,btn('＋ Add call',()=>void picker(s.kind,s.group,s),'f1081Green'));","""s.manage=btn('Participants',()=>v134Manage(s));s.manage.hidden=s.host!==s.owner;
 head.append(s.title,s.clock,btn('＋ Add call',()=>void picker(s.kind,s.group,s),'f1081Green'),s.manage);""")
rep("controls.append(spk,btn('End',()=>void stop(s,true),'f1081Red'));","controls.append(spk,btn('Leave',()=>{if(confirm('Leave this call?'))void stop(s,true);},'f1081Red'));")
rep("function apply(s,r){if(!live(s)||r.id!==s.id)return;s.members=r.members||[];","function apply(s,r){if(!live(s)||r.id!==s.id)return;s.host=r.host_id||null;s.members=r.members||[];if(s.manage)s.manage.hidden=s.host!==s.owner;")
rep("function paint(s){if(!live(s))return;","""function v134Manage(s){
 if(!live(s)||s.host!==s.owner)return;
 const d=dialog('Manage participants');const list=el('div','f1081Choices'),status=el('p','f1081Msg','Choose one participant to remove. The others stay connected.');
 let busy=false;
 async function change(action,id){
  if(busy||!live(s)||s.host!==s.owner)return;
  if(!confirm(action==='end_all'?'End the conference for everyone?':'Remove this participant only?'))return;
  busy=true;for(const b of d.querySelectorAll('button'))b.disabled=true;
  try{
   // Serialize host mutations with sync so stale replies cannot resurrect a removed peer.
   const until=Date.now()+6000;
   while(live(s)&&s.busy&&Date.now()<until)await new Promise(resolve=>setTimeout(resolve,40));
   if(!live(s)||s.host!==s.owner||s.busy)throw Error('Connection busy; try again.');
   s.busy=true;
   try{
    const r=await rpc(action,s.id,{target:id,after:s.cursor});
    if(!live(s))return;
    if(action==='end_all'){close(d);await stop(s,false);return;}
    s.out=s.out.filter(x=>x.to!==id);
    apply(s,r);close(d);
   }finally{s.busy=false;}
  }catch(e){if(d.open){status.textContent=e.message||'Could not update participants';for(const b of d.querySelectorAll('button'))b.disabled=false;}}
  finally{busy=false;}
 }
 for(const m of s.members.filter(m=>m.user_id!==s.owner&&['joined','invited'].includes(m.state))){
  const row=el('div','f1081Choice');row.append(el('span','',name(m)+' · '+(m.state==='joined'?'Joined':'Ringing')),btn('Remove',()=>void change('remove',m.user_id),'f1081Red'));list.append(row);
 }
 if(!list.children.length)list.append(el('p','','No other participants yet.'));
 d.append(list,status,btn('End for everyone',()=>void change('end_all',null),'f1081Red'),btn('Close',()=>close(d)));
}
function paint(s){if(!live(s))return;""")
# The exact notification's verified call takes precedence over a different waiting call.
rep("if(current()&&sameAction()&&p?.incoming_calls_enabled!==false)v65WaitingShow(call);\n   }done();return;","""if(!current()||!sameAction()){f1128Retry();return;}
    if(p?.incoming_calls_enabled===false){done();return;}
    if(v65WaitingDecision){f1128Retry();return;}
    if(v65Waiting&&v65Waiting.id!==call.id)v65WaitingClose();
    if(v65WaitingShow(call)&&document.getElementById('v65WaitingPage')){done();return;}
    f1128Retry();return;
   }f1128Retry();return;""")
# A notification may arrive while a different call is still connecting. Retry
# only within the existing freshness window instead of marking it handled.
s+='''
<style id="v134ConferenceScroll">
#f1081Room[data-v107-layout] .f1081Strip{overflow-y:auto!important;overscroll-behavior:contain}
#f1081Room[data-v107-layout="grid"] .f1081Strip{grid-auto-rows:minmax(95px,1fr)!important}
#f1081Room[data-v107-layout="single"] .f1081Strip,#f1081Room[data-v107-layout="double"] .f1081Strip{grid-auto-rows:minmax(95px,1fr)!important}
#f1081Room .f1081Head{flex-wrap:wrap!important}
#f1081Room .f1081Head button[hidden]{display:none!important}
</style>
'''
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'function v134Manage' in raw or 'v117CallIntent' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.194"')==1
g.write_text(t.replace('versionName = "1.2.194"','versionName = "1.2.195"'))
print('V134: host removal and end-all, open participant selection, exact waiting notification navigation',flush=True)


# V135: direct notification-to-call navigation, without flashing the Chats list.
# Only the trusted native pending-call route can activate the temporary gate.
# Existing owner, biometric, hidden/blocked, preference and Accept/Reject
# checks remain authoritative; never construct a call from notification text.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
gate_js=r"""
(()=>{
 const root=document.documentElement;
 let started=0,exhausted=false,lastToken='';
 const visibleCall=()=>{
  for(const id of ['callOverlay','v65WaitingPage']){
   const e=document.getElementById(id);
   if(e&&!e.hidden&&!e.classList.contains('hidden')&&e.getClientRects().length&&getComputedStyle(e).display!=='none'&&getComputedStyle(e).visibility!=='hidden')return true;
  }
  return false;
 };
 function sync(){
  const bridge=window.LUMZAAndroid;
  let intent=null,nativePending=false;
  try{
   nativePending=bridge?.v135HasPendingCallNavigation?.()===true;
   intent=JSON.parse(bridge?.peekPendingCallAction?.()||'null');
  }catch(_){}
  const token=typeof intent?.token==='string'?intent.token:'';
  const action=String(intent?.action||'').toLowerCase();
  const pending=(nativePending||!!token)&&!/(reject|decline|dismiss)/.test(action);
  if(!pending){started=0;exhausted=false;lastToken='';root.classList.remove('v135CallLaunch');return;}
  if(token&&token!==lastToken){lastToken=token;started=0;exhausted=false;}
  if(!started)started=Date.now();
  if(Date.now()-started>45000)exhausted=true;
  root.classList.toggle('v135CallLaunch',!exhausted&&!visibleCall());
 }
 window.v135SyncCallLaunch=sync;
 sync();
 document.addEventListener('DOMContentLoaded',sync,{once:true});
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)sync();});
 window.addEventListener('pageshow',sync);
 window.addEventListener('focus',sync);
 setInterval(()=>{if(!document.hidden)sync();},200);
})();
"""
gate_css=r"""
html.v135CallLaunch #chatsView,html.v135CallLaunch #userList{visibility:hidden!important;pointer-events:none!important}
html.v135CallLaunch #chatsView::after{content:'Opening call…';visibility:visible!important;position:fixed;inset:0;display:grid;place-items:center;background:var(--bg,#102a33);color:var(--text,#fff);font-size:17px;pointer-events:none}
html.v135CallLaunch #callOverlay:not(.hidden),html.v135CallLaunch #v65WaitingPage:not(.hidden){visibility:visible!important;pointer-events:auto!important}
"""
# Install in the initial document head, rather than after the main Chats render.
s,n=re.subn(r'(?i)(<head\b[^>]*>)',lambda m:m.group(1)+'\n<style id="v135CallLaunchStyle">'+gate_css+'</style>\n<script id="v135CallLaunchGate">'+gate_js+'</script>\n',s,count=1)
assert n==1,'Expected document head'
rep("window.LUMZAAndroidCallIntentReady=()=>{\n void processPendingNativeCallAction();","window.LUMZAAndroidCallIntentReady=()=>{\n window.v135SyncCallLaunch?.();\n void processPendingNativeCallAction();")
rep("bridge.completePendingCallAction(intent.token);};","bridge.completePendingCallAction(intent.token);window.v135SyncCallLaunch?.();};")
# Start the existing preference check concurrently with the call-row query.
rep("if(reveal()){done();return;}","""if(reveal()){done();return;}
  const v135PreferenceTask=Promise.resolve(sb.from('lumza_profiles').select('incoming_calls_enabled').eq('user_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(4500))).catch(error=>({error}));""")
rep("const {data:pref,error:prefError}=await sb.from('lumza_profiles').select('incoming_calls_enabled').eq('user_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(4500));","const {data:pref,error:prefError}=await v135PreferenceTask;")
# The authorized overlay replaces the transition immediately, not on the next poll.
rep("overlay.classList.remove('hidden');\n  // Ordinary menus","overlay.classList.remove('hidden');\n  document.documentElement.classList.remove('v135CallLaunch');\n  // Ordinary menus")
rep("if(v65WaitingShow(call)&&document.getElementById('v65WaitingPage')){done();return;}","if(v65WaitingShow(call)&&document.getElementById('v65WaitingPage')){document.documentElement.classList.remove('v135CallLaunch');done();return;}")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v135SyncCallLaunch' in raw or 'v135PreferenceTask' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)

p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
# This boolean exposes no identity or call content and is trusted-page-only.
rep("    override fun onWindowFocusChanged","""    fun v135HasPendingCallNavigation(): Boolean =
        f1092TrustedPage && getSharedPreferences(PREFS_NAME, MODE_PRIVATE).contains("pending_call_id")

    override fun onWindowFocusChanged""")
rep("    @Synchronized @JavascriptInterface fun v128DocBegin(","""    @JavascriptInterface fun v135HasPendingCallNavigation(): Boolean =
        (activity as? MainActivity)?.v135HasPendingCallNavigation() == true
    @Synchronized @JavascriptInterface fun v128DocBegin(""")
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.195"')==1
g.write_text(t.replace('versionName = "1.2.195"','versionName = "1.2.196"'))
print('V135: hide intermediate chat list for verified notification launch, overlap call permission lookup; preserve existing call UI and signing',flush=True)


# V136: returning to Android from a live video call restores the full call
# rather than leaving the in-app minimized preview above the Chats list.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("window.f1118SystemPip=(on)=>{mode=!!on;document.body.classList.toggle('f1118SystemPip',mode);sync();return mode&&ready();};","""window.f1118SystemPip=(on)=>{
 const wasPip=mode;mode=!!on;document.body.classList.toggle('f1118SystemPip',mode);sync();
 if(!mode&&wasPip)window.v136RequestCallRestore?.();
 return mode&&ready();
 };""")
v136_js=r"""
(()=>{
 let returnCallId='',pendingRestoreId='',pendingOwner='',pendingUntil=0;
 function restore(){
  if(!pendingRestoreId)return;
  if(Date.now()>pendingUntil||!activeCall||activeCall.id!==pendingRestoreId||me?.id!==pendingOwner){pendingRestoreId='';return;}
  const bridge=window.LUMZAAndroid;
  if(document.hidden||document.body.classList.contains('f1118SystemPip')||
     window.v46Hidden?.()||(bridge?.isBiometricLockEnabled?.()&&!bridge?.isBiometricUnlocked?.()))return;
  if(!f1055Connected||activeCall.callType!=='video')return;
  pendingRestoreId='';
  if(f1077Minimized)f1077Minimize();
  $('callOverlay').classList.remove('hidden');
 }
 window.v136RequestCallRestore=()=>{
  if(!me?.id||!activeCall||activeCall.callType!=='video')return;
  pendingRestoreId=activeCall.id;pendingOwner=me.id;pendingUntil=Date.now()+8000;restore();
 };
 document.addEventListener('visibilitychange',()=>{
  if(document.hidden){returnCallId=activeCall?.callType==='video'?activeCall.id:'';return;}
  if(returnCallId&&activeCall?.id===returnCallId)window.v136RequestCallRestore();
  returnCallId='';restore();
 });
 window.addEventListener('focus',restore);
 // Retry only an actual pending return, never an intentional in-app Minimize.
 setInterval(restore,250);
 // Mirror only the local front-camera preview, not the transmitted stream,
 // the remote participant, rear camera, screen sharing or call controls.
 function cameraPreview(){
  const localTrack=typeof localStream!=='undefined'?localStream?.getVideoTracks?.()[0]:null;
  let front=false;
  if(localTrack&&localTrack.readyState!=='ended'&&!f1077Share){
   const settings=localTrack.getSettings?.()||{},constraints=localTrack.getConstraints?.()||{};
   const raw=settings.facingMode||constraints.facingMode||'';
   const facing=String(typeof raw==='object'?(raw.exact||raw.ideal||''):raw).toLowerCase();
   const label=String(localTrack.label||'').toLowerCase();
   front=facing==='user'||(!facing&&!/(back|rear|environment|world)/.test(label));
  }
  for(const video of document.querySelectorAll('#callOverlay video,#f1093CallStrip video,#f1118PipView video')){
   const tracks=video.srcObject?.getVideoTracks?.()||[];
   const own=!!localTrack&&tracks.some(t=>t===localTrack||t.id===localTrack.id);
   video.classList.toggle('v136FrontPreview',front&&own);
  }
 }
 cameraPreview();
 document.addEventListener('loadedmetadata',e=>{if(e.target?.tagName==='VIDEO')cameraPreview();},true);
 document.addEventListener('playing',e=>{if(e.target?.tagName==='VIDEO')cameraPreview();},true);
 setInterval(cameraPreview,200);
})();
"""
# Individual scale does not change the existing drag/placement transform.
s+='\n<style id="v136FrontCamera">#callOverlay video.v136FrontPreview,#f1093CallStrip video.v136FrontPreview,#f1118PipView video.v136FrontPreview{scale:-1 1!important}</style>\n<script id="v136CallReturn">'+v136_js+'</script>\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v136RequestCallRestore' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.196"')==1
g.write_text(t.replace('versionName = "1.2.196"','versionName = "1.2.197"'))
print('V136: restore full video call on Android return and mirror only own front-camera preview',flush=True)


# V137: restore a live call from Android's actual resume lifecycle, including
# an app return that does not emit a WebView visibility or PiP transition.
# Do not override the intentional in-app Chat/minimize action.
p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
rep("""        f1118PipShown=false;f1118SetUi(false)
        F1099MessageVisibility.foreground=true""","""        f1118PipShown=false;f1118SetUi(false)
        F1099MessageVisibility.foreground=true
        if (::web.isInitialized && f1092TrustedPage) {
            web.evaluateJavascript("window.v136RequestCallRestore?.();", null)
        }""")
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.197"')==1
g.write_text(t.replace('versionName = "1.2.197"','versionName = "1.2.198"'))
print('V137: Android foreground resumes live video call; prompt local front preview orientation on both peers; retain direct notification routing and permanent signing',flush=True)


# V138 step 1: Android message notifications open their exact authenticated chat.
# The in-app white message notice stack is not shown; missed-call UI is unchanged.
p=Path('app/src/main/java/com/lumza/app/F1057Notices.kt')
s=p.read_text()
rep('    private fun settings(c:Context,o:String)=', '''    private fun v138Foreground(c:Context):Boolean =
        F1099MessageVisibility.foreground &&
        c.getSystemService(android.os.PowerManager::class.java).isInteractive &&
        !c.getSystemService(android.app.KeyguardManager::class.java).isKeyguardLocked

    @Synchronized private fun v138Launch(c:Context,nt:String,o:String,peer:String,cid:String,id:String,missed:Boolean):Intent {
        val i=Intent(c,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP)
        if(!missed && uuid.matches(cid) && uuid.matches(id) && uuid.matches(peer) && active(c,o)){
            val token=java.util.UUID.randomUUID().toString()
            val now=System.currentTimeMillis()
            val store=prefs(c)
            val edit=store.edit()
            for((key,value) in store.all){
                if(key.startsWith("v138_route_") && value is String){
                    val at=runCatching{JSONObject(value).optLong("at",0L)}.getOrDefault(0L)
                    if(now-at>30L*24*60*60*1000)edit.remove(key)
                }
            }
            edit.putString("v138_route_"+nt,JSONObject().put("token",token).put("owner",o)
                .put("peer",peer).put("cid",cid).put("id",id).put("at",now).toString()).apply()
            i.putExtra("v138_route_tag",nt).putExtra("v138_route_token",token)
        }
        return i
    }
    @Synchronized fun v138Peek(c:Context,i:Intent?,o:String):String{
        if(!active(c,o)||i==null)return ""
        val nt=i.getStringExtra("v138_route_tag")?:return ""
        val token=i.getStringExtra("v138_route_token")?:return ""
        if(nt.length>200||!nt.startsWith("f1057:"+o+":message:")||!uuid.matches(token))return ""
        val r=runCatching{JSONObject(prefs(c).getString("v138_route_"+nt,"{}")?:"{}")}.getOrDefault(JSONObject())
        if(r.optString("token")!=token||r.optString("owner")!=o)return ""
        if(System.currentTimeMillis()-r.optLong("at",0L) !in 0L..(30L*24*60*60*1000))return ""
        val peer=r.optString("peer");val cid=r.optString("cid");val id=r.optString("id")
        if(!uuid.matches(peer)||!uuid.matches(cid)||!uuid.matches(id)||F1058Privacy.blocked(c,peer,cid))return ""
        return r.toString()
    }
    @Synchronized fun v138Complete(c:Context,i:Intent?,o:String,token:String):Boolean{
        val r=runCatching{JSONObject(v138Peek(c,i,o))}.getOrNull()?:return false
        if(r.optString("token")!=token)return false
        val nt=i?.getStringExtra("v138_route_tag")?:return false
        prefs(c).edit().remove("v138_route_"+nt).apply()
        return true
    }
    private fun settings(c:Context,o:String)=''')
rep('if(!missed&&fetchPreview&&F1099MessageVisibility.foreground&&uuid.matches(requestedCid)&&prefs(c).getString("f1099_visible_cid","")==requestedCid)return@runCatching',
    'if(!missed&&v138Foreground(c))return@runCatching')
rep('val launch=PendingIntent.getActivity(c,noticeTag.hashCode(),Intent(c,MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_SINGLE_TOP),PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)',
    'val launch=PendingIntent.getActivity(c,noticeTag.hashCode(),v138Launch(c,noticeTag,o,peer,cid,id,missed),PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)')
rep('if(active(c,o)&&!F1058Privacy.blocked(c,peer,cid)){if(!missed){if(v85WasRead',
    'if(active(c,o)&&!F1058Privacy.blocked(c,peer,cid)){if(!missed){if(v138Foreground(c))return@runCatching;if(v85WasRead')
p.write_text(s)
p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
rep('    @JavascriptInterface fun pendingChatShortcut(): String {','''    @JavascriptInterface fun v138PeekMessageNotice(owner:String):String {
        if((activity as? MainActivity)?.f1092ShareAllowed(owner)!=true)return ""
        return F1057Notices.v138Peek(activity,activity.intent,owner)
    }
    @JavascriptInterface fun v138CompleteMessageNotice(owner:String,token:String):Boolean {
        if((activity as? MainActivity)?.f1092ShareAllowed(owner)!=true)return false
        return F1057Notices.v138Complete(activity,activity.intent,owner,token)
    }
    @JavascriptInterface fun pendingChatShortcut(): String {''')
p.write_text(s)
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("function f1057Notice(kind,uid,m){","function f1057Notice(kind,uid,m){if(kind==='message'&&window.LUMZAAndroid&&!document.hidden)return;")
rep("for(const c of [...f1057Cards.values()].reverse()){if(c.kind==='message'&&c.cid===activeConversation",
    "for(const c of [...f1057Cards.values()].reverse()){if(window.LUMZAAndroid&&c.kind==='message')continue;if(c.kind==='message'&&c.cid===activeConversation")
v138_message_js=r"""
(()=>{
 let busy=false,lastToken='',firstSeen=0,lastAttempt=0;
 const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
 async function openNotice(){
  const bridge=window.LUMZAAndroid,owner=me?.id;
  if(!owner||busy||document.hidden||window.v46Hidden?.()||!bridge?.v138PeekMessageNotice)return;
  if(bridge.isBiometricLockEnabled?.()&&!bridge.isBiometricUnlocked?.())return;
  if(bridge.v135HasPendingCallNavigation?.())return;
  let n;try{n=JSON.parse(bridge.v138PeekMessageNotice(owner)||'null');}catch(_){return;}
  if(!n||n.owner!==owner||![n.cid,n.peer,n.id,n.token].every(f55Uuid))return;
  if(lastToken!==n.token){lastToken=n.token;firstSeen=Date.now();lastAttempt=0;}
  if(Date.now()-firstSeen>25000||Date.now()-lastAttempt<1000)return;
  lastAttempt=Date.now();busy=true;
  const same=()=>{try{return me?.id===owner&&!document.hidden&&!window.v46Hidden?.()&&JSON.parse(bridge.v138PeekMessageNotice(owner)||'null')?.token===n.token;}catch(_){return false;}};
  const complete=()=>bridge.v138CompleteMessageNotice(owner,n.token);
  const startToken=chatLoadToken;
  try{
   if(f1058Blocked(n.peer,n.cid)||f1058HiddenPeer(n.peer,n.cid)){complete();return;}
   const [g,m,pref]=await Promise.all([
    sb.from('lumza_conversations').select('*').eq('id',n.cid).maybeSingle().abortSignal(AbortSignal.timeout(4500)),
    sb.from('lumza_conversation_members').select('user_id').eq('conversation_id',n.cid).abortSignal(AbortSignal.timeout(4500)),
    sb.from('lumza_chat_preferences').select('is_locked').eq('user_id',owner).eq('conversation_id',n.cid).maybeSingle().abortSignal(AbortSignal.timeout(4500))
   ]);
   if(!same()||chatLoadToken!==startToken)return;
   if(g.error||m.error||pref.error)return;
   if(!g.data||!m.data?.some(x=>x.user_id===owner)||!m.data?.some(x=>x.user_id===n.peer)){complete();return;}
   const group=g.data.conversation_type==='group';
   if(!group&&m.data.length!==2){complete();return;}
   if(pref.data?.is_locked||chatOrderCache.preferences?.[n.cid]?.is_locked||
       (group?window.f76IsHidden?.(null,g.data):window.f76IsHidden?.({user_id:n.peer},null))||
       f1058Blocked(n.peer,n.cid)||f1058HiddenPeer(n.peer,n.cid)){complete();return;}
   const u=group?{user_id:'group:'+n.cid,group:true,group_name:g.data.group_name}:
       (cachedDirectory||[]).find(x=>x.user_id===n.peer)||{user_id:n.peer};
   chatOrderCache.byConversation[n.cid]=g.data;
   if(!group)chatOrderCache.byPeer[n.peer]=n.cid;
   if(!(chatHistoryOpen&&activeConversation===n.cid)){
    let settled=false;
    Promise.resolve(openChat(u,group?g.data:null,{verifiedRoute:true,cid:n.cid})).then(()=>settled=true,()=>settled=true);
    const until=Date.now()+7000;
    while(same()&&!settled&&activeConversation!==n.cid&&Date.now()<until)await delay(50);
   }
   if(!same()||!chatHistoryOpen||activeConversation!==n.cid)return;
   const chatToken=chatLoadToken;
   if(!complete())return;
   const live=()=>me?.id===owner&&!document.hidden&&chatHistoryOpen&&activeConversation===n.cid&&chatLoadToken===chatToken;
   const loaded=await v112LoadNoticeRows(owner,n.cid,n.peer,[n.id],chatToken,live);
   if(loaded&&live()){
    const el=$('messages')?.querySelector('[data-msg="'+n.id+'"]');
    el?.scrollIntoView({block:'nearest'});
   }
  }catch(e){console.warn('Native message notification:',e.message);}
  finally{busy=false;}
 }
 setInterval(openNotice,500);
 for(const event of ['focus','pageshow','online'])window.addEventListener(event,openNotice);
 document.addEventListener('visibilitychange',openNotice);
})();
"""
s+='\n<script id="v138MessageNoticeRoute">'+v138_message_js+'</script>\n'
subprocess.run(['node','--check'],input=v138_message_js.encode(),check=True)
p.write_text(s)
print('V138 step 1: suppress foreground message previews and route native tap to the verified exact conversation/message',flush=True)

# V138 step 2: show incoming call controls during verification instead of an
# indefinite Opening call message. A user choice is bound to the native proof
# and is applied only to the actual, authorized ringing call; never auto-answer.
s=p.read_text()
rep("html.v135CallLaunch #chatsView::after{content:'Opening call…';visibility:visible!important;position:fixed;inset:0;display:grid;place-items:center;background:var(--bg,#102a33);color:var(--text,#fff);font-size:17px;pointer-events:none}",
    "html.v135CallLaunch #chatsView::after{content:none!important}")
rep("  return overlay.isConnected&&!overlay.classList.contains('hidden')&&overlay.getClientRects().length>0;",
    """  const visible=overlay.isConnected&&!overlay.classList.contains('hidden')&&overlay.getClientRects().length>0;
  if(visible)window.v138ApplyCallDecision?.(intent,owner);
  return visible;""")
v138_call_js=r"""
(()=>{
 const root=document.documentElement;
 let shell=null,status=null,yes=null,no=null,choice=null,lastPoll=0;
 function build(){
  if(shell?.isConnected)return;
  shell=document.createElement('section');shell.id='v138CallShell';shell.hidden=true;
  shell.setAttribute('role','dialog');shell.setAttribute('aria-label','Incoming call');
  const h=document.createElement('h2');h.textContent='Incoming call';
  status=document.createElement('p');status.setAttribute('aria-live','polite');
  const row=document.createElement('div');
  yes=document.createElement('button');yes.type='button';yes.textContent='Accept';yes.className='v138Accept';
  no=document.createElement('button');no.type='button';no.textContent='Decline';no.className='v138Decline';
  row.append(no,yes);shell.append(h,status,row);document.body.append(shell);
  const select=action=>{
   const p=validIntent();
   if(!p||!root.classList.contains('v135CallLaunch')||activeCall||choice)return;
   choice={token:p.token,id:p.call_id,owner:p.owner,action};
   status.textContent=action==='accept'?'Accept selected. Connecting…':'Decline selected. Checking call…';
   yes.disabled=no.disabled=true;
   void processPendingNativeCallAction();
  };
  yes.onclick=()=>select('accept');no.onclick=()=>select('decline');
 }
 function validIntent(){
  try{
   const bridge=window.LUMZAAndroid;
   if(!me?.id||document.hidden||window.v46Hidden?.()||!bridge||bridge.isBiometricLockEnabled?.()&&!bridge.isBiometricUnlocked?.())return null;
   const p=JSON.parse(bridge.peekPendingCallAction?.()||'null');
   return p?.owner===me.id&&p.action==='SHOW'&&f55Uuid(p.call_id)&&p.token?p:null;
  }catch(_){return null;}
 }
 window.v138ApplyCallDecision=(intent,owner)=>{
  const c=choice;
  if(!c||c.token!==intent.token||c.id!==intent.call_id||c.owner!==owner)return;
  choice=null;
  queueMicrotask(()=>{
   const bridge=window.LUMZAAndroid;
   if(me?.id!==owner||document.hidden||window.v46Hidden?.()||
      bridge?.isBiometricLockEnabled?.()&&!bridge?.isBiometricUnlocked?.()||
      activeCall?.id!==c.id||activeCall.role!=='callee'||activeCall.accepted||activeCall.accepting||
      f1119Pending(c.id))return;
   if(c.action==='accept')void acceptIncomingCall();
   else void rejectIncomingCall();
  });
 };
 function sync(){
  if(!document.body)return;
  const p=validIntent();
  if(choice&&(!p||choice.token!==p.token))choice=null;
  const visible=!!p&&root.classList.contains('v135CallLaunch')&&!activeCall;
  if(visible){
   build();shell.hidden=false;
   yes.disabled=no.disabled=!!choice;
   if(!choice)status.textContent='Connecting to the incoming call…';
   if(Date.now()-lastPoll>400){lastPoll=Date.now();void processPendingNativeCallAction();}
  }else if(shell)shell.hidden=true;
 }
 setInterval(sync,150);
 document.addEventListener('visibilitychange',sync);
 window.addEventListener('focus',sync);
})();
"""
s+='''
<style id="v138CallShellStyle">
#v138CallShell{position:fixed;inset:0;z-index:100001;background:var(--bg,#102a33);color:var(--text,#fff);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:24px;text-align:center;padding:24px}
#v138CallShell[hidden]{display:none!important}#v138CallShell h2{font-size:26px;margin:0}#v138CallShell p{max-width:300px;min-height:44px}
#v138CallShell>div{display:flex;gap:22px;justify-content:center;width:100%}
#v138CallShell button{border:0;color:#fff;font-weight:700;font-size:17px;min-width:120px;min-height:54px;border-radius:28px}
#v138CallShell .v138Accept{background:#15803d}#v138CallShell .v138Decline{background:#b91c1c}#v138CallShell button:disabled{opacity:.6}
html:not(.v135CallLaunch) #v138CallShell{display:none!important}
</style>
<script id="v138CallShellScript">'''+v138_call_js+'</script>\n'
subprocess.run(['node','--check'],input=v138_call_js.encode(),check=True)
p.write_text(s)
print('V138 step 2: incoming-call controls while native proof and server validation resolve',flush=True)

# V138 step 3: make a slow initial message-code status check bounded and
# visible; preserve the exact draft, reply, attachment and fail-closed privacy.
s=p.read_text()
rep("const deadline=Date.now()+18000;","const deadline=Date.now()+8500;")
rep("sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:null}).abortSignal(AbortSignal.timeout(12000))",
    "sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:null}).abortSignal(AbortSignal.timeout(4500))")
rep("""  btn?.setAttribute('aria-busy','true');
  try{
   while(valid(x,epoch)&&!checked&&Date.now()<deadline){""",
    """  btn?.setAttribute('aria-busy','true');
  const feedback=document.createElement('div');
  feedback.className='v138SendChecking';
  feedback.setAttribute('role','status');
  feedback.textContent='Pending · Checking connection…';
  const pane=document.getElementById('messages');
  if(pane){pane.append(feedback);pane.scrollTop=pane.scrollHeight;}
  try{
   while(valid(x,epoch)&&!checked&&Date.now()<deadline){""")
rep("}finally{if(v132SendWait===ticket){v132SendWait=null;btn?.removeAttribute('aria-busy');}}",
    "}finally{feedback.remove();if(v132SendWait===ticket){v132SendWait=null;btn?.removeAttribute('aria-busy');}}")
# Pending text must have a synchronous DOM fallback for delayed history rendering.
# Preserve the existing retry message UUID and real server-confirmed ticks.
rep("let pendingEl=pendingPane.querySelector('[data-msg=\"'+tempId+'\"]');if(file&&!pendingEl){",
    "let pendingEl=pendingPane.querySelector('[data-msg=\"'+tempId+'\"]');if(!pendingEl){")
rep("pendingEl.dataset.msg=tempId;pendingPane.append(pendingEl);}if(file&&pendingEl){",
    "pendingEl.dataset.msg=tempId;if(!file){const bodyEl=document.createElement('span');bodyEl.textContent=body;pendingEl.append(bodyEl,document.createElement('small'));}pendingPane.append(pendingEl);}if(file&&pendingEl){")
s+='''
<style id="v138SendFeedback">#messages .v138SendChecking{align-self:flex-end;max-width:90%;padding:7px 12px;margin:5px 0;border-radius:12px;background:#264957;color:#fff;font-size:12px}#messages .message-pending small:empty{display:none}</style>
'''
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(k in raw for k in ('v138ApplyCallDecision','v138SendChecking','v138PeekMessageNotice','function f1057Render','function f1093SendMessageCore')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.198"')==1
g.write_text(t.replace('versionName = "1.2.198"','versionName = "1.2.199"'))
print('V138 step 3: immediate pending feedback, bounded initial privacy lookup, unchanged confirmed ticks and retry IDs',flush=True)


# V139: show the front-camera preview in natural, face-to-face orientation.
# The user's anatomical right appears on the viewer's left, as in the
# transmitted video. Remove the previous horizontal preview reflection only.
# Remote feeds, rear camera, screen sharing, PiP placement and signaling stay unchanged.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep('video.v136FrontPreview{scale:-1 1!important}',
    'video.v136FrontPreview{scale:1 1!important}')
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.199"')==1
g.write_text(t.replace('versionName = "1.2.199"','versionName = "1.2.200"'))
print('V139: natural face-to-face front-camera preview for both peers, no transmitted-video flip',flush=True)


# V140: preserve the small self-preview presentation from 1.2.199.
# The user reports that this view is correct and only the enlarged self-view
# needs the natural face-to-face orientation introduced in V139.
# Size is a layout state, not a change to the captured/transmitted stream.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep('#callOverlay video.v136FrontPreview,#f1093CallStrip video.v136FrontPreview,#f1118PipView video.v136FrontPreview{scale:1 1!important}',
    '''#callOverlay video.v136FrontPreview,#f1093CallStrip video.v136FrontPreview,#f1118PipView video.v136FrontPreview{scale:-1 1!important}
html body #callOverlay.f1073Swap.f1055Video:not(.f1055Incoming) #localCallVideo.v136FrontPreview{scale:1 1!important;transform:scaleX(1)!important;transform-origin:center center!important;backface-visibility:hidden}
''')
# Honor the explicit facing marker after a camera switch, even if WebView
# reports stale capture constraints. Do not apply camera styling to screen share.
rep("const raw=settings.facingMode||constraints.facingMode||'';",
    "const raw=localTrack.f1125Facing||settings.facingMode||constraints.facingMode||'';")
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.200"')==1
g.write_text(t.replace('versionName = "1.2.200"','versionName = "1.2.201"'))
print('V140: retain known small self-preview, isolate natural orientation to enlarged self-view; no remote video change',flush=True)


# V141: match the user's known-good small front-camera self-preview when enlarged.
# Apply the same single horizontal reflection in both sizes; reset the enlarged
# video's legacy transform to prevent a second reflection. Remote media unchanged.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("html body #callOverlay.f1073Swap.f1055Video:not(.f1055Incoming) #localCallVideo.v136FrontPreview{scale:1 1!important;transform:scaleX(1)!important;transform-origin:center center!important;backface-visibility:hidden}",
    "html body #callOverlay.f1073Swap.f1055Video:not(.f1055Incoming) #localCallVideo.v136FrontPreview{scale:-1 1!important;transform:scaleX(1)!important;transform-origin:center center!important;backface-visibility:hidden}")
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.201"')==1
g.write_text(t.replace('versionName = "1.2.201"','versionName = "1.2.202"'))
print('V141: consistent mirrored local front-camera preview in small and enlarged views',flush=True)


# V142: preserve the user-tested correct enlarged local front-camera view.
# In the small local tile, neutralize the legacy transform exactly as in the
# enlarged tile, so individual scale is the only horizontal reflection.
# Scope to local front-camera video; leave remote media and layout untouched.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("html body #callOverlay.f1073Swap.f1055Video:not(.f1055Incoming) #localCallVideo.v136FrontPreview{scale:-1 1!important;transform:scaleX(1)!important;transform-origin:center center!important;backface-visibility:hidden}",
    "html body #callOverlay.f1073Swap.f1055Video:not(.f1055Incoming) #localCallVideo.v136FrontPreview{scale:-1 1!important;transform:scaleX(1)!important;transform-origin:center center!important;backface-visibility:hidden}\nhtml body #callOverlay:not(.f1073Swap).f1055Video:not(.f1055Incoming) #localCallVideo.v136FrontPreview{scale:-1 1!important;transform:scaleX(1)!important;transform-origin:center center!important;backface-visibility:hidden}")
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.202"')==1
g.write_text(t.replace('versionName = "1.2.202"','versionName = "1.2.203"'))
print('V142: small local camera uses same single reflection as user-tested enlarged preview',flush=True)



# V143: explicit camera on/off confirmation for direct and conference video calls.
# Keep the existing track toggle, signaling, hold handling and audio behavior.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("controls.append(cam);const flip=btn('Switch Camera',()=>void v107SwitchCamera(s,flip));",
    "cam.dataset.v143Camera='1';cam.v143State=()=>s.stream.getVideoTracks().some(t=>t.enabled&&t.readyState==='live');cam.v143Call=()=>live(s)?s:null;controls.append(cam);const flip=btn('Switch Camera',()=>void v107SwitchCamera(s,flip));")
s+=r'''
<style id="v143CameraMenuStyle">
#v143CameraMenu{position:fixed;inset:auto 0 max(86px,calc(env(safe-area-inset-bottom) + 72px)) 0;margin:0 auto;width:min(280px,calc(100vw - 32px));box-sizing:border-box;border:1px solid #536171;border-radius:16px;padding:14px;color:#fff;background:#202832;box-shadow:0 6px 30px #0008;z-index:2147483647}
#v143CameraMenu::backdrop{background:transparent}
#v143CameraMenu .v143Title{font-size:14px;font-weight:700;margin:0 0 10px}
#v143CameraMenu button{display:block;width:100%;min-height:44px;border:0;border-radius:10px;font-size:16px;font-weight:700;touch-action:manipulation;margin:0}
#v143CameraAction{background:#b62d40;color:#fff}
#v143CameraAction[data-on="0"]{background:#167747;color:#fff}
#v143CameraCancel{background:transparent;color:#dce3eb;margin-top:4px!important}
</style>
<script id="v143CameraMenuScript">
(()=>{
 const menu=document.createElement('dialog');
 menu.id='v143CameraMenu';
 menu.setAttribute('aria-label','Camera settings');
 const title=document.createElement('div');title.className='v143Title';title.textContent='Camera';
 const action=document.createElement('button');action.type='button';action.id='v143CameraAction';
 const cancel=document.createElement('button');cancel.type='button';cancel.id='v143CameraCancel';cancel.textContent='Cancel';
 menu.append(title,action,cancel);document.body.append(menu);
 let pending=null,replaying=null;
 const isDirect=b=>b.id==='f1055Camera';
 const call=b=>isDirect(b)?(activeCall?.id||null):b.v143Call?.();
 const state=b=>isDirect(b)?!!localStream?.getVideoTracks().some(t=>t.enabled&&t.readyState==='live'):!!b.v143State?.();
 const allowed=b=>b.isConnected&&!b.disabled&&!!call(b)&&(!isDirect(b)||!window.v124Held?.());
 function close(){pending=null;if(menu.open)menu.close();}
 cancel.onclick=close;
 menu.addEventListener('cancel',close);
 menu.addEventListener('click',e=>{if(e.target===menu){const r=menu.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close();}});
 action.onclick=()=>{
  const p=pending;close();
  if(!p||!allowed(p.b)||call(p.b)!==p.call||state(p.b)!==p.on)return;
  replaying=p.b;
  try{p.b.click();}finally{replaying=null;}
 };
 document.addEventListener('click',e=>{
  const b=e.target?.closest?.('#f1055Camera,[data-v143-camera="1"]');
  if(!b||b===replaying)return;
  e.preventDefault();e.stopImmediatePropagation();
  if(!allowed(b))return;
  const on=state(b);pending={b,call:call(b),on};
  action.dataset.on=on?'1':'0';action.textContent=on?'Camera Off':'Camera On';
  if(!menu.open)menu.showModal();
 },true);
 setInterval(()=>{if(pending&&(!allowed(pending.b)||call(pending.b)!==pending.call||state(pending.b)!==pending.on))close();},250);
})();
</script>
'''
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.203"')==1
g.write_text(t.replace('versionName = "1.2.203"','versionName = "1.2.204"'))
print('V143: camera button opens explicit On/Off option; preserve existing media toggles',flush=True)



# V144: independent waiting-call media, explicit hold/swap and two-source conference.
# No schema change: the deployed authenticated conference RPC already supports
# secondary_call. Do not terminate either source simply to answer the other.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("state.local||state.remote","state.local||state.remote||state.manual")
rep("const hold=st.local||st.remote;","const hold=st.local||st.remote||st.manual;")
rep("const seq=st.seq,held=st.local;","const seq=st.seq,held=!!(st.local||st.manual);")
rep("window.v124SystemInterrupt=nativeState;","""window.v144PrimaryHold=held=>{
  const st=scoped();if(!st)return false;
  if(!!st.manual!==!!held){st.manual=!!held;st.seq++;paint(st);announce(st);}
  return true;
 };
 window.v144TrackPreference=track=>{
  const st=scoped();return st?.tracks.has(track)?st.tracks.get(track):track.enabled;
 };
 window.v124SystemInterrupt=nativeState;""")
# The original destructive option remains explicit, not the default answer.
rep("const owner=me?.id;if(!owner||c.callee_id!==owner||c.status!=='ringing'||!f1097Fresh(c)||f1119Pending(c.id)||f1058Blocked(c.caller_id,c.conversation_id)||!activeCall?.accepted||activeCall.id===c.id)return false;",
    "const owner=me?.id;if(window.v144HasSecond?.()||window.f1081Conference?.state||!owner||c.callee_id!==owner||c.status!=='ringing'||!f1097Fresh(c)||f1119Pending(c.id)||f1058Blocked(c.caller_id,c.conversation_id)||!activeCall?.accepted||activeCall.id===c.id)return false;")
rep("Another call is in progress. Decline to keep it, or end it and answer.",
    "First call is active. Swipe up or tap to hold and answer, merge, or decline.")
rep("for(const [label,color,accept] of [['Decline','#d52c40',false],['End & Accept','#15964d',true]]){",
    "for(const [label,color,accept] of [['Hold & Accept','#15964d','hold'],['Merge & Accept','#236e9e','merge'],['Decline','#d52c40',false],['End & Accept','#59626a',true]]){")
rep("b.onclick=()=>void v65WaitingChoose(c,accept,buttons,note);buttons.append(b);",
    "window.v144Swipe(b,()=>void v65WaitingChoose(c,accept,buttons,note));buttons.append(b);")
rep("  // Explicit consent to end current call, not a silent replacement or hold.",
    """  if(accept==='hold'||accept==='merge'){
   note.textContent='Connecting second call. First call stays connected.';
   await window.v144AcceptWaiting(fresh);
   v65WaitingClose();
   if(accept==='merge')void window.v144RequestMerge();
   return;
  }
  // Explicit consent to end current call, not a silent replacement or hold.""")
rep("const owner=me?.id;if(!owner||!activeCall?.accepted||document.hidden||v65WaitingBusy||v65WaitingDecision)return;",
    "const owner=me?.id;if(window.v144HasSecond?.()||window.f1081Conference?.state||!owner||!activeCall?.accepted||document.hidden||v65WaitingBusy||v65WaitingDecision)return;")
# Keep secondary media and primary state isolated from ordinary incoming polling.
rep("async function f1092CheckIncoming(candidate=null){",
    "async function f1092CheckIncoming(candidate=null){if(window.v144HasSecond?.())return;")
# Preserve original enabled preferences when cloning held tracks for conference.
rep("const c=t.clone();c.enabled=t.enabled;return c;",
    "const c=t.clone();c.enabled=window.v144TrackPreference?.(t)??t.enabled;return c;")
rep("async function start(kind,group,source,targets,owner){",
    "async function start(kind,group,source,targets,owner,secondary=null){")
rep("try{stream=await getMedia(kind,source);const config=",
    "try{stream=secondary?await window.v144ConferenceMedia(kind):await getMedia(kind,source);const config=")
rep("source_call:source?.id||null,targets});",
    "source_call:source?.id||null,secondary_call:secondary?.id||null,targets});")
rep("openRoom(r,stream,config,owner);stream=null;",
    "openRoom(r,stream,config,owner);if(secondary&&conf){conf.v144Secondary=secondary;conf.v144SecondaryDone=false;}stream=null;")
rep("audio.muted=s.sourcePeer===id&&activeCall?.id===s.source;",
    "audio.muted=s.sourcePeer===id&&activeCall?.id===s.source||s.v144Secondary?.otherUserId===id&&!s.v144SecondaryDone;")
rep("async function handoff(s,id,p){",
    """async function handoff(s,id,p){
 if(s.v144Secondary?.otherUserId===id&&!s.v144SecondaryDone&&live(s)&&p.pc.connectionState==='connected'){
  try{
   const stats=await p.pc.getStats();let incoming=false;
   stats.forEach(x=>{if(x.type==='inbound-rtp'&&(x.kind==='audio'||x.mediaType==='audio')&&x.packetsReceived>0)incoming=true;});
   if(incoming&&live(s)&&!s.v144SecondaryDone){
    s.v144SecondaryDone=true;p.audio.muted=false;window.v144ConferenceHandoff?.(s.v144Secondary.id);
    p.audio.play().catch(()=>{});
   }
  }catch(_){}
  return;
 }
""")
rep("if(activeCall?.id!==s.source&&p.audio.muted){",
    "if(activeCall?.id!==s.source&&p.audio.muted&&!(s.v144Secondary?.otherUserId===id&&!s.v144SecondaryDone)){")
rep("if(conf===s)conf=null;clearInterval(s.poll);",
    "if(conf===s)conf=null;window.v144ConferenceEnded?.(s);clearInterval(s.poll);")
rep("window.f1081Conference={get state(){return conf;},get ready(){return true;}};",
    """window.f1081Conference={get state(){return conf;},get ready(){return true;}};
 window.v144MergeDirect=async secondary=>{
  if(!activeCall?.accepted||!secondary?.id||conf||starting)throw Error('Both calls must be active.');
  const kind=activeCall.callType==='video'||secondary.callType==='video'?'video':'audio';
  await start(kind,null,{...activeCall},[],me.id,secondary);
 };""")
# Secondary call has its own peer and signalling. It never assigns activeCall,
# peer, localStream, the primary signal channel, or its call cleanup globals.
v144_js=r"""
(()=>{
 let second=null,choiceBusy=false;
 const $id=id=>document.getElementById(id);
 const live=s=>!!s&&second===s&&me?.id===s.owner&&!s.closed;
 const primary=s=>activeCall?.id===s.firstId&&activeCall.accepted;
 const room=()=>window.f1081Conference?.state;
 const callName=id=>{const x=cachedDirectory.find(v=>v.user_id===id);return x?.display_name||x?.public_name||x?.username||'LUMZA caller';};
 const locked=()=>window.LUMZAAndroid?.isBiometricLockEnabled?.()&&!window.LUMZAAndroid?.isBiometricUnlocked?.();
 function button(text,fn){const b=document.createElement('button');b.type='button';b.textContent=text;b.onclick=fn;return b;}
 window.v144Swipe=(b,fn)=>{
  let down=null,swiped=false;b.style.touchAction='none';
  b.addEventListener('pointerdown',e=>{if(b.disabled)return;down={y:e.clientY,id:e.pointerId};try{b.setPointerCapture(e.pointerId);}catch(_){}});
  b.addEventListener('pointermove',e=>{if(down?.id===e.pointerId)b.style.transform='translateY(-'+Math.max(0,Math.min(64,down.y-e.clientY))+'px)';});
  b.addEventListener('pointerup',e=>{if(down?.id!==e.pointerId)return;const yes=down.y-e.clientY>=36;down=null;b.style.transform='';if(yes&&!b.disabled){swiped=true;fn();setTimeout(()=>swiped=false,600);}});
  b.addEventListener('pointercancel',()=>{down=null;b.style.transform='';});
  b.onclick=()=>{if(swiped){swiped=false;return;}if(!b.disabled)fn();};
 };
 async function signal(s,type,payload){
  if(!live(s))return;const row={id:crypto.randomUUID(),call_id:s.id,sender_id:s.owner,recipient_id:s.otherUserId,signal_type:type,payload};
  for(let i=0;i<3&&live(s);i++){
   let err;try{({error:err}=await sb.from('lumza_call_signals').insert(row).abortSignal(AbortSignal.timeout(5000)));}catch(e){err=e;}
   if(!err||err.code==='23505')return;
   if(i===2||!v29Transient(err))throw err;
   await new Promise(resolve=>setTimeout(resolve,300*(i+1)));
  }
 }
 function effective(s){return s.manual||s.remoteHold||s.systemHold;}
 function applyMedia(s){
  if(!live(s))return;const hold=effective(s);
  for(const t of s.stream?.getTracks()||[])t.enabled=!!s.armed&&!hold&&s.preferences.get(t)!==false;
  if(s.audio){s.audio.muted=!!hold||!s.armed;if(!hold&&s.armed)s.audio.play().catch(()=>{});}
  paint(s);
 }
 function localHold(s,held){
  if(!live(s))return;const before=s.manual||s.systemHold;s.manual=!!held;applyMedia(s);
  if(before!==(s.manual||s.systemHold))announce(s);
 }
 function announce(s){
  if(!live(s)||!s.accepted)return;
  const seq=++s.seq,held=!!(s.manual||s.systemHold);
  void signal(s,'offer',{v124SystemHold:true,held,seq}).catch(()=>{if(live(s)&&s.seq===seq)setTimeout(()=>{if(live(s)&&s.seq===seq)announce(s);},1000);});
 }
 async function cloneMedia(source,kind,pref){
  const tracks=[];
  try{
   for(const t of source?.getTracks()||[]){
    if(t.readyState!=='live'||(t.kind==='video'&&kind!=='video'))continue;
    const c=t.clone();c.enabled=pref(t);tracks.push(c);
   }
   if(!tracks.some(t=>t.kind==='audio')||kind==='video'&&!tracks.some(t=>t.kind==='video')){
    const capture=await v19Deadline(navigator.mediaDevices.getUserMedia({audio:!tracks.some(t=>t.kind==='audio')?{echoCancellation:true,noiseSuppression:true,autoGainControl:true}:false,video:kind==='video'&&!tracks.some(t=>t.kind==='video')?{facingMode:'user',width:{ideal:640},height:{ideal:480},frameRate:{ideal:24,max:24}}:false}),12000,'Camera or microphone timed out',late=>late.getTracks().forEach(t=>t.stop()));
    tracks.push(...capture.getTracks());
   }
   return new MediaStream(tracks);
  }catch(e){tracks.forEach(t=>t.stop());throw e;}
 }
 function build(s){
  const root=document.createElement('section');root.id='v144Second';root.setAttribute('role','dialog');root.setAttribute('aria-label','Second call');
  const h=document.createElement('h2');h.textContent=callName(s.otherUserId);
  const status=document.createElement('p');status.setAttribute('role','status');s.status=status;
  const remote=document.createElement('video'),local=document.createElement('video'),audio=document.createElement('audio');
  for(const v of [remote,local]){v.autoplay=true;v.playsInline=true;v.muted=true;}
  remote.className='v144Remote';remote.srcObject=s.incoming;local.className='v144Local';local.srcObject=s.stream;
  audio.autoplay=true;audio.playsInline=true;audio.srcObject=s.incoming;s.audio=audio;
  const previews=document.createElement('div');previews.className='v144Previews';previews.append(remote,local);previews.hidden=s.callType!=='video';
  const controls=document.createElement('div');controls.className='v144Controls';
  const swap=button('Swap call',()=>swapCalls(s)),merge=button('Merge conference',()=>void requestMerge());
  const mic=button('Mute',()=>toggle(s,'audio')),cam=button('Camera Off',()=>cameraMenu(s)),end=button('End current call',()=>void closeSecond(s,true));
  end.className='v144Red';cam.hidden=s.callType!=='video';controls.append(swap,merge,mic,cam,end);
  const banner=document.createElement('section');banner.id='v144HeldBanner';const label=document.createElement('span');label.textContent='Second call on hold';
  const back=button('Swap',()=>swapCalls(s)),join=button('Merge',()=>void requestMerge()),endHeld=button('End held',()=>void closeSecond(s,true));endHeld.className='v144Red';
  banner.append(label,back,join,endHeld);root.append(h,status,previews,audio,controls);document.body.append(root,banner);
  Object.assign(s,{root,banner,swap,merge,mic,cam,remote,local,previews});paint(s);
 }
 function paint(s){
  if(!live(s)||!s.root)return;
  const inRoom=!!room(),hasPrimary=!!primary(s);
  s.root.hidden=inRoom||s.selected==='first';
  s.banner.hidden=inRoom||s.selected!=='first'||!hasPrimary;
  const connected=s.pc?.connectionState==='connected'||['connected','completed'].includes(s.pc?.iceConnectionState);
  s.status.textContent=effective(s)?'On hold':connected?'Connected':s.accepted?'Connecting / reconnecting…':'Answering…';
  s.swap.hidden=!hasPrimary;s.merge.hidden=!hasPrimary;s.swap.disabled=!s.accepted||s.merging;s.merge.disabled=!s.accepted||s.merging;
  s.mic.disabled=effective(s);s.cam.disabled=effective(s);
  const on=kind=>s.stream?.getTracks().some(t=>t.kind===kind&&s.preferences.get(t)!==false);
  s.mic.textContent=on('audio')?'Mute':'Unmute';s.cam.textContent=on('video')?'Camera Off':'Camera On';
  s.local.hidden=!on('video')||effective(s);
 }
 function toggle(s,kind){
  if(!live(s)||effective(s))return;
  const tracks=s.stream.getTracks().filter(t=>t.kind===kind),on=tracks.some(t=>s.preferences.get(t)!==false);
  for(const t of tracks)s.preferences.set(t,!on);applyMedia(s);
 }
 function cameraMenu(s){
  if(!live(s)||effective(s))return;
  const d=document.createElement('dialog');d.className='v144CameraChoice';
  const label=s.stream.getVideoTracks().some(t=>s.preferences.get(t)!==false)?'Camera Off':'Camera On';
  const action=button(label,()=>{if(live(s)&&!effective(s))toggle(s,'video');d.close();});
  d.append(action,button('Cancel',()=>d.close()));d.addEventListener('close',()=>d.remove(),{once:true});document.body.append(d);d.showModal();
 }
 function swapCalls(s){
  if(!live(s)||!s.accepted||!primary(s)||s.merging||room())return;
  if(s.selected==='second'){
   localHold(s,true);
   window.v144PrimaryHold(false);s.selected='first';
  }else{
   if(!window.v144PrimaryHold(true))return;
   s.selected='second';localHold(s,false);
  }
  paint(s);
 }
 async function closeSecond(s,notify,merged=false){
  if(!live(s))return;
  if(notify){f1119Queue(s,'ended',true);void f1119Flush();}
  s.closed=true;second=null;clearInterval(s.poll);
  if(s.channel)try{void sb.removeChannel(s.channel);}catch(_){}
  try{s.pc?.close();}catch(_){}
  s.stream?.getTracks().forEach(t=>t.stop());s.incoming?.getTracks().forEach(t=>t.stop());
  if(s.audio)s.audio.srcObject=null;s.root?.remove();s.banner?.remove();
  if(primary(s)&&!merged)window.v144PrimaryHold(false);
  else if(!activeCall&&!room()){try{window.LUMZAAndroid?.v56CallMedia?.(s.owner,'');}catch(_){}}
 }
 function enqueue(s,sig){
  if(!live(s)||!sig||sig.call_id!==s.id||sig.recipient_id!==s.owner||sig.sender_id!==s.otherUserId||s.seen.has(sig.id))return;
  s.seen.add(sig.id);
  s.chain=s.chain.catch(()=>{}).then(async()=>{
   if(!live(s))return;const p=sig.payload||{};
   if(['hangup','reject'].includes(sig.signal_type)){await closeSecond(s,false,!!room());return;}
   if(p.v124SystemHold===true&&typeof p.held==='boolean'&&Number.isSafeInteger(p.seq)&&p.seq>s.remoteSeq){s.remoteSeq=p.seq;s.remoteHold=p.held;applyMedia(s);return;}
   if(sig.signal_type==='ice'&&p.candidate){if(!s.pc?.remoteDescription){s.ice.push(p.candidate);return;}try{await s.pc.addIceCandidate(p.candidate);}catch(_){if(s.ice.length<512)s.ice.push(p.candidate);}return;}
   if(p.f1076==='restart-offer'&&p.description?.type==='offer'&&typeof p.token==='string'&&s.pc.signalingState==='stable'){
    if(p.relayOnly&&s.pc.getConfiguration().iceServers?.length)s.pc.setConfiguration({...s.pc.getConfiguration(),iceTransportPolicy:'relay'});
    else if(p.fallback)s.pc.setConfiguration({...s.pc.getConfiguration(),iceTransportPolicy:'all'});
    await s.pc.setRemoteDescription(p.description);await drain(s);
    await s.pc.setLocalDescription(await s.pc.createAnswer());
    await signal(s,'answer',{f1076:'restart-answer',token:p.token,description:s.pc.localDescription.toJSON()});
   }
  }).catch(e=>console.warn('Waiting-call signal:',e.message));
 }
 async function drain(s){
  if(!s.pc?.remoteDescription)return;
  for(const c of s.ice.splice(0))try{await s.pc.addIceCandidate(c);}catch(_){if(s.ice.length<512)s.ice.push(c);}
 }
 async function poll(s){
  if(!live(s)||s.polling)return;s.polling=true;
  try{
   const [row,signals]=await Promise.all([v29ReadCall(s.id),sb.from('lumza_call_signals').select('*').eq('call_id',s.id).eq('recipient_id',s.owner).limit(512).abortSignal(AbortSignal.timeout(4500))]);
   if(!live(s))return;
   if(!row.error&&row.data&&['ended','missed','rejected'].includes(row.data.status)){await closeSecond(s,false,!!room());return;}
   if(!signals.error)for(const x of signals.data||[])enqueue(s,x);
   const pc=s.pc;
   if(pc?.connectionState==='connected'||['connected','completed'].includes(pc?.iceConnectionState))s.connectedOnce=true;
   if(s.accepted&&!s.connectedOnce&&!effective(s)&&Date.now()-s.started>40000){await closeSecond(s,true);if(primary(s))v29Notice('Second call could not connect. First call resumed.');return;}
   if(s.accepted&&!effective(s)&&pc&&['failed','disconnected'].includes(pc.connectionState)&&Date.now()-s.lastRestart>10000){s.lastRestart=Date.now();void signal(s,'offer',{f1076:'restart-request',token:crypto.randomUUID()}).catch(()=>{});}
  }catch(_){}finally{s.polling=false;}
 }
 function tick(s){
  if(!live(s)){if(second===s){s.closed=true;second=null;clearInterval(s.poll);try{s.pc?.close();}catch(_){}if(s.channel)try{void sb.removeChannel(s.channel);}catch(_){}s.stream?.getTracks().forEach(t=>t.stop());s.root?.remove();s.banner?.remove();}return;}
  if(!primary(s)&&!room()&&!s.sole){s.sole=true;s.selected='second';localHold(s,false);try{window.LUMZAAndroid?.v56CallMedia?.(s.owner,s.callType);}catch(_){}}
  if(!room()){
   try{const native=window.LUMZAAndroid?.v124TelephoneBusy?.(s.owner);if(native==='hold'||native==='idle'){const before=s.manual||s.systemHold;s.systemHold=native==='hold';if(before!==(s.manual||s.systemHold))announce(s);applyMedia(s);}}catch(_){}
  }
  paint(s);void poll(s);
 }
 window.v144HasSecond=()=>!!second;
 window.v144AcceptWaiting=async c=>{
  if(second||choiceBusy||!activeCall?.accepted||!peer||!localStream||locked()||room())throw Error('First call is not ready.');
  const owner=me.id,firstId=activeCall.id;
  const s={id:c.id,otherUserId:c.caller_id,callType:c.call_type,firstId,owner,selected:'second',preferences:new Map(),incoming:new MediaStream(),ice:[],seen:new Set(),chain:Promise.resolve(),manual:false,remoteHold:false,systemHold:false,seq:0,remoteSeq:0,accepted:false,armed:false,closed:false,lastRestart:0,started:Date.now(),connectedOnce:false};
  choiceBusy=true;second=s;
  try{
   const current=()=>live(s)&&primary(s)&&!locked();
   const config=peer.getConfiguration();
   if(c.call_type==='video'&&activeCall.callType!=='video')await v58PrepareCallMedia(owner,'video',f1055Attempt,true);
   s.stream=await cloneMedia(localStream,c.call_type,t=>window.v144TrackPreference?.(t)??t.enabled);
   if(!current())throw Error('First call changed.');
   if(c.call_type==='video'&&activeCall.callType!=='video')await v58PrepareCallMedia(owner,'video',f1055Attempt,false);
   for(const t of s.stream.getTracks()){s.preferences.set(t,t.enabled);t.enabled=false;}
   s.pc=new RTCPeerConnection(config);const pc=s.pc;
   for(const t of s.stream.getTracks())pc.addTrack(t,s.stream);
   f1090TunePeer(pc);
   pc.ontrack=e=>{if(!live(s))return;if(!s.incoming.getTracks().some(t=>t.id===e.track.id))s.incoming.addTrack(e.track);applyMedia(s);};
   pc.onicecandidate=e=>{if(e.candidate&&live(s))void signal(s,'ice',{candidate:e.candidate.toJSON()}).catch(()=>{});};
   pc.onconnectionstatechange=()=>paint(s);pc.oniceconnectionstatechange=()=>paint(s);
   await pc.setRemoteDescription(c.offer);
   for(const t of pc.getTransceivers())if(t.receiver.track.kind==='video'&&!t.sender.track)t.direction='sendrecv';
   await pc.setLocalDescription(await pc.createAnswer());
   if(!current()||!window.v144PrimaryHold(true))throw Error('First call changed.');
   s.armed=true;applyMedia(s);
   const accepted=await v29AcceptCall(s.id,pc.localDescription.toJSON(),current);
   s.accepted=!!accepted;
   if(!accepted||!current())throw Error('Second call is no longer available.');
   s.started=Date.now();build(s);applyMedia(s);
   s.channel=sb.channel('lumza-waiting-'+s.id).on('postgres_changes',{event:'INSERT',schema:'public',table:'lumza_call_signals',filter:'call_id=eq.'+s.id},e=>enqueue(s,e.new))
    .on('postgres_changes',{event:'UPDATE',schema:'public',table:'lumza_calls',filter:'id=eq.'+s.id},e=>{if(live(s)&&['ended','missed','rejected'].includes(e.new.status))void closeSecond(s,false,!!room());}).subscribe(()=>void poll(s));
   s.poll=setInterval(()=>tick(s),1000);tick(s);
  }catch(e){if(live(s))await closeSecond(s,!!s.accepted);else {try{s.pc?.close();}catch(_){}s.stream?.getTracks().forEach(t=>t.stop());if(second===s)second=null;}throw e;}
  finally{choiceBusy=false;}
 };
 window.v144ConferenceMedia=async kind=>{
  const s=second;if(!live(s))throw Error('Second call unavailable.');
  return s.selected==='first'&&primary(s)?cloneMedia(localStream,kind,t=>window.v144TrackPreference?.(t)??t.enabled):cloneMedia(s.stream,kind,t=>s.preferences.get(t)!==false);
 };
 async function requestMerge(){
  const s=second;if(!live(s)||!s.accepted||!primary(s)||s.merging||room())return;
  s.merging=true;paint(s);
  try{await window.v144MergeDirect({id:s.id,otherUserId:s.otherUserId,callType:s.callType});}
  catch(e){if(live(s))v29Notice(e.message||'Merge failed. Both calls are still available.');}
  finally{if(live(s)){s.merging=false;paint(s);}}
 }
 window.v144RequestMerge=requestMerge;
 window.v144ConferenceHandoff=id=>{if(second?.id===id)void closeSecond(second,true,true);};
 window.v144ConferenceEnded=s=>{if(second){paint(second);return;}if(s.v144Secondary&&activeCall?.id===s.source)window.v144PrimaryHold(false);};
 const oldStart=startCall;startCall=function(kind){if(second){v29Notice('Use Merge or end the second call first.');return;}return oldStart(kind);};
 const oldIncoming=showIncomingCall;showIncomingCall=function(c){if(second)return;return oldIncoming(c);};
 const oldBack=window.f62NativeBack;window.f62NativeBack=()=>{if(second&&!room()){if(second.selected==='second'&&primary(second)){swapCalls(second);return true;}if(second.selected==='second')return true;}return oldBack?.()||false;};
})();
"""
s+='''
<style id="v144WaitingStyle">
#v65WaitingPage button{min-width:135px!important;touch-action:none}
#v144Second,#v144HeldBanner{position:fixed;box-sizing:border-box;background:#101b21;color:#fff;z-index:2147483000}
#v144Second[hidden],#v144HeldBanner[hidden],#v144Second [hidden]{display:none!important}
#v144Second{inset:0;padding:calc(env(safe-area-inset-top) + 16px) 12px calc(env(safe-area-inset-bottom) + 14px);display:flex;flex-direction:column;justify-content:center;gap:12px;text-align:center;overflow:auto}
#v144Second h2,#v144Second p{margin:0}
#v144Second .v144Previews{position:relative;flex:1;min-height:140px;max-height:65vh;background:#080d10;border-radius:12px;overflow:hidden}
#v144Second .v144Remote{height:100%;width:100%;object-fit:contain}
#v144Second .v144Local{position:absolute;right:8px;top:8px;width:28%;max-height:35%;object-fit:cover;transform:scaleX(-1);border:2px solid #d4af37;border-radius:10px}
#v144Second .v144Controls{display:flex;flex-wrap:wrap;gap:8px;justify-content:center}
#v144Second button,#v144HeldBanner button,.v144CameraChoice button{border:0;border-radius:12px;padding:12px 14px;background:#216b42;color:#fff;font-weight:700;font-size:14px}
#v144Second .v144Red,#v144HeldBanner .v144Red{background:#a52635}
#v144Second button:disabled{opacity:.45}
#v144HeldBanner{left:8px;right:8px;bottom:calc(env(safe-area-inset-bottom) + 88px);border:1px solid #547268;border-radius:12px;padding:8px;display:flex;justify-content:center;align-items:center;gap:5px;flex-wrap:wrap}
#v144HeldBanner span{font-size:12px}#v144HeldBanner button{padding:9px}
.v144CameraChoice{background:#202832;color:white;border:1px solid #536171;border-radius:12px;padding:14px}.v144CameraChoice button{display:block;width:100%;margin:6px 0}
</style>
<script id="v144WaitingScript">'''+v144_js+'</script>'
subprocess.run(['node','--check'],input=v144_js.encode(),check=True)
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(x in raw for x in ('window.v144PrimaryHold','function v65WaitingShow','window.v144MergeDirect')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.204"')==1
g.write_text(t.replace('versionName = "1.2.204"','versionName = "1.2.205"'))
print('V144: hold/accept, swap two independent direct calls, explicit merge, swipe controls',flush=True)



# V145: narrowly repair notification acceptance, waiting status and the
# existing message-code lookup. No change to signing, camera, chat storage,
# conference authorization or ordinary message privacy.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# A waiting acknowledgement must refer to the waiting call, never the first call.
rep("v65Waiting=c;\n const page=document.createElement('div');",
    "v65Waiting=c;\n void window.v145WaitingSignal?.(c,'waiting');\n const page=document.createElement('div');")
rep("const title=document.createElement('h2');title.textContent=c.call_type==='video'?'Incoming video call':'Incoming audio call';",
    "const title=document.createElement('h2');title.textContent=c.call_type==='video'?'Video call waiting':'Audio call waiting';")
rep("note.textContent='Connecting second call. First call stays connected.';",
    "note.textContent='Connecting second call. First call stays connected.';\n   void window.v145WaitingSignal?.(fresh,'accepting');")
# Notify the caller that the recipient explicitly chose Accept, before
# Android permission/capture and SDP finish. Never claim Connected early.
rep("activeCall.accepting=true;f1131PaintPhase();await setupPeer(activeCall.callType==='video');",
    "activeCall.accepting=true;f1131PaintPhase();void sendCallSignal('offer',{f1086:'accepting'}).catch(()=>{});await setupPeer(activeCall.callType==='video');")
rep("if(sig.payload?.f1086==='ringing'){if(activeCall.role==='caller'",
    """if(sig.signal_type==='offer'&&['waiting','accepting'].includes(sig.payload?.f1086)){
   if(activeCall.role==='caller'&&!activeCall.accepted&&!peer?.remoteDescription&&!f1055Connected){
    activeCall.ringingAck=true;
    if(sig.payload.f1086==='accepting'){
     activeCall.remoteAccepting=true;f1056StopRingback();
    }else if(!activeCall.remoteAccepting){activeCall.remoteWaiting=true;f1056StartRingback(activeCall.id);}
    f1131PaintPhase();
   }return;
  }
  if(sig.payload?.f1086==='ringing'){if(activeCall.role==='caller'&&!activeCall.remoteAccepting""")
rep("sig.payload?.f1086==='ringing'||sig.payload?.v124SystemHold===true",
    "['ringing','waiting','accepting'].includes(sig.payload?.f1086)||sig.payload?.v124SystemHold===true")
rep("if(c.accepted||c.accepting||peer?.remoteDescription)acceptedAt ||= now;",
    "if(c.accepted||c.accepting||c.remoteAccepting||peer?.remoteDescription)acceptedAt ||= now;")
rep("if(c.accepted||c.accepting||pc?.remoteDescription)return",
    "if(c.accepted||c.accepting||c.remoteAccepting||pc?.remoteDescription)return")
rep("return c.ringingAck?'Ringing…':'Calling…';",
    "return c.remoteWaiting?'Waiting…':c.ringingAck?'Ringing…':'Calling…';")
rep("if(call.status==='ringing'&&activeCall.role==='caller'&&Date.now()-Date.parse(call.created_at)>45000){",
    "if(call.status==='ringing'&&activeCall.role==='caller'&&!activeCall.remoteAccepting&&Date.now()-Date.parse(call.created_at)>45000){")
# Do not reissue the incoming-call preference lookup in the waiting branch.
# Both branches use the same already-running owner-scoped request.
rep("const {data:p,error:e}=await sb.from('lumza_profiles').select('incoming_calls_enabled').eq('user_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(4500));if(e)throw e;\n    if(!current()||!sameAction())",
    "const {data:p,error:e}=await v135PreferenceTask;if(e)throw e;\n    if(!current()||!sameAction())")
# A slow request must not be aborted repeatedly before the server can respond.
# The notification preference and exact ringing-row lookup stay parallel.
rep("const v135PreferenceTask=Promise.resolve(sb.from('lumza_profiles').select('incoming_calls_enabled').eq('user_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(4500)))",
    "const v135PreferenceTask=Promise.resolve(sb.from('lumza_profiles').select('incoming_calls_enabled').eq('user_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(10000)))")
rep("eq('id',intent.call_id).eq('callee_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(4500));if(error)throw error;",
    "eq('id',intent.call_id).eq('callee_id',owner).maybeSingle().abortSignal(AbortSignal.timeout(10000));if(error)throw error;")
# Keep the existing message-code gate fail-closed, but give an explicit Send
# priority over the background poll interval; never drop the user's draft.
rep("sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:null}).abortSignal(AbortSignal.timeout(4500))",
    "sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:null}).abortSignal(AbortSignal.timeout(11000))")
rep("async function poll(){const next=current();if(next?.key!==ctx?.key)reset(next);if(!ctx||checking||busy||document.hidden)return;\n const x=ctx,epoch=seq,now=Date.now();if(now-lastCheck<3500)return;",
    "async function poll(force=false){const next=current();if(next?.key!==ctx?.key)reset(next);if(!ctx||checking||busy||document.hidden)return;\n const x=ctx,epoch=seq,now=Date.now();if(!force&&now-lastCheck<3500)return;")
rep("const deadline=Date.now()+8500;\n  const btn=document.getElementById('sendMessage');",
    "const deadline=Date.now()+20000;let nextAttempt=0;\n  const btn=document.getElementById('sendMessage');")
rep("const feedback=document.createElement('div');\n  feedback.className='v138SendChecking';\n  feedback.setAttribute('role','status');\n  feedback.textContent='Pending · Checking connection…';\n  const pane=document.getElementById('messages');\n  if(pane){pane.append(feedback);pane.scrollTop=pane.scrollHeight;}",
    "const pendingNotice=document.createElement('div');\n  pendingNotice.className='v138SendChecking';\n  pendingNotice.setAttribute('role','status');\n  pendingNotice.textContent='Pending · Checking connection…';\n  const pane=document.getElementById('messages');\n  if(pane){pane.append(pendingNotice);pane.scrollTop=pane.scrollHeight;}")
rep("if(!checking&&!busy){void poll();}\n    await new Promise(resolve=>setTimeout(resolve,100));",
    "if(!checking&&!busy&&Date.now()>=nextAttempt){nextAttempt=Date.now()+1000;void poll(true);}\n    await new Promise(resolve=>setTimeout(resolve,100));")
rep("}finally{feedback.remove();if(v132SendWait===ticket)",
    "}finally{pendingNotice.remove();if(v132SendWait===ticket)")
v145_js=r"""
(()=>{
 window.v145WaitingSignal=async(c,kind)=>{
  const owner=me?.id;
  if(!owner||c?.callee_id!==owner||!['waiting','accepting'].includes(kind)||!f55Uuid(c.id)||!f1097Fresh(c)||c.status!=='ringing'||v65Waiting?.id!==c.id)return;
  if(window.LUMZAAndroid?.isBiometricLockEnabled?.()&&!window.LUMZAAndroid?.isBiometricUnlocked?.())return;
  const row={id:crypto.randomUUID(),call_id:c.id,sender_id:owner,recipient_id:c.caller_id,signal_type:'offer',payload:{f1086:kind}};
  try{await sb.from('lumza_call_signals').insert(row).abortSignal(AbortSignal.timeout(8000));}catch(_){}
 };
})();
"""
s+='\n<script id="v145WaitingSignal">'+v145_js+'</script>'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(k in raw for k in ('remoteAccepting','v145WaitingSignal','pendingNotice')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.205"')==1
g.write_text(t.replace('versionName = "1.2.205"','versionName = "1.2.206"'))
print('V145: explicit waiting and answer acknowledgement; bounded priority lookup, unchanged message-code privacy',flush=True)



# V146: common dual-call UI, fast in-band hold signalling with DB fallback,
# and coordinated conference cutover. No chat, auth, signing, or schema edits.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# A primary call ending must not stop the microphone foreground service or
# reset Android audio routing while another call or conference still uses it.
rep("try{window.LUMZAAndroid?.v56CallMedia?.(endedOwner||'','');}catch(e){console.warn('Active call cleanup',e);}",
    "try{if(!window.v146KeepMedia?.())window.LUMZAAndroid?.v56CallMedia?.(endedOwner||'','');}catch(e){console.warn('Active call cleanup',e);}")
rep("try{window.LUMZAAndroid?.f1073ResetAudio?.();}catch(_){}f1073ResetUI();}",
    "try{if(!window.v146KeepMedia?.())window.LUMZAAndroid?.f1073ResetAudio?.();}catch(_){}f1073ResetUI();}")
rep("if(endedId&&(wasConnected||message==='Call ended'||message==='Call rejected'))v21PlayEndCue(endedId,endedOwner);",
    "if(endedId&&!window.v146KeepMedia?.()&&(wasConnected||message==='Call ended'||message==='Call rejected'))v21PlayEndCue(endedId,endedOwner);")
rep("try{window.v54CalculatorCallEnded?.();}catch(e){console.warn('Calculator call return',e);}",
    "try{if(!window.v146KeepMedia?.())window.v54CalculatorCallEnded?.();}catch(e){console.warn('Calculator call return',e);}")
# Direct peer connections negotiate a small ordered control channel. Existing
# server-authorized signal remains the fallback for old clients/closed channels.
rep("const pc=peer;peer.ontrack=e=>{if(pc!==peer||!remoteStream)return;",
    """const pc=peer;
 window.v146BindHold?.(pc,!activeCall,payload=>{
  if(peer===pc&&activeCall&&me?.id)window.v124RemoteHold?.({call_id:activeCall.id,sender_id:activeCall.otherUserId,recipient_id:me.id,payload});
 });
 peer.ontrack=e=>{if(pc!==peer||!remoteStream)return;""")
rep("function announce(st){\n  if(!current(st)||st.sendPending)return;",
    """function announce(st){
  if(!current(st))return;
  window.v146SendHold?.(peer,{v124SystemHold:true,held:!!(st.local||st.manual),seq:st.seq});
  if(st.sendPending)return;""")
rep("s.pc=new RTCPeerConnection(config);const pc=s.pc;",
    """s.pc=new RTCPeerConnection(config);const pc=s.pc;
   window.v146BindHold?.(pc,false,p=>{
    if(live(s)&&Number.isSafeInteger(p.seq)&&p.seq>s.remoteSeq&&typeof p.held==='boolean'){s.remoteSeq=p.seq;s.remoteHold=p.held;applyMedia(s);}
   });""")
rep("const seq=++s.seq,held=!!(s.manual||s.systemHold);",
    "const seq=++s.seq,held=!!(s.manual||s.systemHold);\n  window.v146SendHold?.(s.pc,{v124SystemHold:true,held,seq});")
# Avoid re-reading every historical signal once realtime is subscribed.
rep("const [row,signals]=await Promise.all([v29ReadCall(s.id),sb.from('lumza_call_signals').select('*').eq('call_id',s.id).eq('recipient_id',s.owner).limit(512).abortSignal(AbortSignal.timeout(4500))]);",
    """const recovery=!s.realtime||Date.now()-(s.lastRecovery||0)>6000;
   if(recovery)s.lastRecovery=Date.now();
   const [row,signals]=await Promise.all([v29ReadCall(s.id),recovery?sb.from('lumza_call_signals').select('*').eq('call_id',s.id).eq('recipient_id',s.owner).limit(512).abortSignal(AbortSignal.timeout(8000)):Promise.resolve({data:[]})]);""")
rep("}).subscribe(()=>void poll(s));\n   s.poll=setInterval(()=>tick(s),1000);tick(s);",
    "}).subscribe(status=>{s.realtime=status==='SUBSCRIBED';s.lastRecovery=0;void poll(s);});\n   s.poll=setInterval(()=>tick(s),1800);tick(s);")
# Use one integrated call screen for both sessions. The original single-call UI
# remains untouched until there are two calls, and remains underneath for its
# existing WebRTC controls. No floating banner is created.
old=s.index(" function build(s){\n  const root=document.createElement('section');root.id='v144Second';")
end=s.index(" function toggle(s,kind){",old)
s=s[:old]+r'''
 function v146Icon(name){
  const paths={swap:'M4 7h15l-4-4M20 17H5l4 4M19 7l-4 4M5 17l4-4',merge:'M16 21v-3a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v3M9 10a4 4 0 1 0 0-8 4 4 0 0 0 0 8M22 21v-3a4 4 0 0 0-3-3.9M16 2a4 4 0 0 1 0 8',add:'M16 21v-3a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v3M9 10a4 4 0 1 0 0-8 4 4 0 0 0 0 8M19 8v6M16 11h6',mic:'M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3M5 10v2a7 7 0 0 0 14 0v-2M12 19v3M9 22h6',camera:'M3 5h12v14H3zM15 10l6-4v12l-6-4',speaker:'M3 9v6h4l5 4V5L7 9zM16 8a6 6 0 0 1 0 8M19 5a10 10 0 0 1 0 14',end:'M3 15c0-6 18-6 18 0v3h-5v-4H8v4H3z',person:'M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8M4 22v-2a8 8 0 0 1 16 0v2',pause:'M9 5v14M15 5v14'};
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','1.8');svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');const path=document.createElementNS(svg.namespaceURI,'path');path.setAttribute('d',paths[name]||paths.person);svg.append(path);return svg;
 }
 function v146Control(icon,label,fn){
  const b=button('',fn),circle=document.createElement('span'),caption=document.createElement('span');b.className='v146Control';circle.className='v146Circle';caption.className='v146Label';caption.textContent=label;circle.append(v146Icon(icon));b.append(circle,caption);b.setAttribute('aria-label',label);b.v146Label=caption;return b;
 }
 function v146Label(b,label){b.v146Label.textContent=label;b.setAttribute('aria-label',label);}
 function v146Time(ms){const n=Math.max(0,Math.floor(ms/1000));return String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0');}
 function v146Video(v,stream,visible){if(v.srcObject!==stream)v.srcObject=stream||null;v.hidden=!visible;if(visible&&v.paused)v.play().catch(()=>{});}
 function v146HasVideo(stream){return !!stream?.getVideoTracks().some(t=>t.readyState==='live'&&t.enabled&&!t.muted);}
 function build(s){
  const root=document.createElement('section');root.id='v144Second';root.className='v146Dual';root.setAttribute('role','dialog');root.setAttribute('aria-label','LUMZA call');
  const header=document.createElement('header');header.className='v146Head';const status=document.createElement('span');status.setAttribute('role','status');status.className='v146Status';const clock=document.createElement('span');clock.className='v146Clock';header.append(status,clock);
  const h=document.createElement('h2'),kind=document.createElement('span');kind.className='v146Kind';
  const remote=document.createElement('video'),local=document.createElement('video'),audio=document.createElement('audio');
  for(const v of [remote,local]){v.autoplay=true;v.playsInline=true;v.muted=true;}
  remote.className='v144Remote';local.className='v144Local';audio.autoplay=true;audio.playsInline=true;audio.srcObject=s.incoming;s.audio=audio;
  for(const v of [remote,local])v.addEventListener('loadeddata',()=>{if(live(s))paint(s);});
  const previews=document.createElement('div');previews.className='v144Previews';const avatar=document.createElement('div');avatar.className='v146Avatar';avatar.append(v146Icon('person'));previews.append(avatar,remote,local);
  const hold=document.createElement('div');hold.className='v146Hold';const holdIcon=document.createElement('span');holdIcon.className='v146HoldIcon';holdIcon.append(v146Icon('pause'));const holdText=document.createElement('div');const heldName=document.createElement('strong'),heldState=document.createElement('small');heldState.textContent='On hold';holdText.append(heldName,heldState);const heldClock=document.createElement('span');heldClock.className='v146Clock';hold.append(holdIcon,holdText,heldClock);
  const controls=document.createElement('div');controls.className='v144Controls';
  const swap=v146Control('swap','Swap',()=>swapCalls(s)),merge=v146Control('merge','Merge',()=>void requestMerge()),add=v146Control('add','Add call',()=>void requestMerge(true));
  const first=()=>s.selected==='first'&&primary(s);
  const mic=v146Control('mic','Mute',()=>{if(first())$id('f1055Mute')?.click();else toggle(s,'audio');paint(s);});
  const cam=v146Control('camera','Camera',()=>{if(first())$id('f1055Camera')?.click();else cameraMenu(s);});
  const spk=v146Control('speaker','Speaker',()=>{try{const n=window.LUMZAAndroid;if(n?.f1073Speaker){const next=n.v62AudioRoute?.()!=='Speaker';n.f1073Speaker(next);}}catch(_){}paint(s);});
  const end=v146Control('end','End call',()=>{if(first()){void finishCall('ended',true);}else void closeSecond(s,true);});end.classList.add('v146End');
  controls.append(swap,merge,add,mic,cam,spk);
  root.append(header,h,kind,previews,hold,audio,controls,end);document.body.append(root);
  Object.assign(s,{root,swap,merge,add,mic,cam,spk,remote,local,previews,avatar,status,clock,h,kind,hold,heldName,heldClock});paint(s);
 }
 function paint(s){
  if(!live(s)||!s.root)return;
  const inRoom=!!room(),hasPrimary=!!primary(s),first=hasPrimary&&s.selected==='first';
  s.root.hidden=inRoom;
  const currentCall=first?activeCall:s,other=first?s:activeCall;
  const stream=first?localStream:s.stream,incoming=first?remoteStream:s.incoming,pc=first?peer:s.pc;
  const connected=pc?.connectionState==='connected'||['connected','completed'].includes(pc?.iceConnectionState);
  const held=first?!!window.v124Held?.():!!effective(s);
  s.status.textContent=held?'On hold':connected?'Connected':s.accepted?'Connecting…':'Answering…';
  s.status.dataset.state=held?'hold':connected?'connected':'connecting';
  s.h.textContent=callName(currentCall.otherUserId);s.kind.textContent=currentCall.callType==='video'?'Video call':'Audio call';
  const secondTime=v146Time(Date.now()-s.started),firstTime=$id('f1055Timer')?.textContent||'00:00';
  s.clock.textContent=first?firstTime:secondTime;s.heldClock.textContent=first?secondTime:firstTime;
  s.hold.hidden=!hasPrimary;s.heldName.textContent=other?callName(other.otherUserId):'';
  s.swap.hidden=!hasPrimary;s.merge.hidden=!hasPrimary;s.add.hidden=!hasPrimary;s.swap.disabled=!s.accepted||s.merging;s.merge.disabled=!s.accepted||s.merging;s.add.disabled=s.merge.disabled;
  v146Label(s.merge,s.merging?'Merging…':'Merge');
  s.mic.disabled=held;s.cam.disabled=held;s.cam.hidden=currentCall.callType!=='video';
  const on=k=>first?!!stream?.getTracks().some(t=>t.kind===k&&t.enabled):!!stream?.getTracks().some(t=>t.kind===k&&s.preferences.get(t)!==false);
  v146Label(s.mic,on('audio')?'Mute':'Unmute');s.mic.classList.toggle('v146Active',!on('audio'));
  v146Label(s.cam,on('video')?'Camera':'Camera off');s.cam.classList.toggle('v146Active',!on('video'));
  try{s.spk.classList.toggle('v146Active',window.LUMZAAndroid?.v62AudioRoute?.()==='Speaker');}catch(_){}
  const video=currentCall.callType==='video',remoteOn=video&&!held&&v146HasVideo(incoming);
  s.previews.classList.toggle('v146AudioOnly',!video);s.avatar.hidden=remoteOn;
  v146Video(s.remote,incoming,remoteOn);v146Video(s.local,stream,video&&!held&&on('video'));
 }
'''+s[end:]
# Immediately switch existing streams, without waiting for a backend round trip.
rep("localHold(s,true);\n   window.v144PrimaryHold(false);s.selected='first';",
    "localHold(s,true);\n   s.selected='first';window.v144PrimaryHold(false);")
rep("async function requestMerge(){\n  const s=second;",
    "async function requestMerge(addAfter=false){\n  const s=second;")
rep("s.merging=true;paint(s);\n  try{await window.v144MergeDirect",
    "s.merging=true;s.addAfterMerge=!!addAfter;paint(s);\n  try{await window.v144MergeDirect")
rep("{id:s.id,otherUserId:s.otherUserId,callType:s.callType});}\n  catch(e)",
    "{id:s.id,otherUserId:s.otherUserId,callType:s.callType,addAfterMerge:s.addAfterMerge});}\n  catch(e)")
# Pass both source IDs before the first peer is built, instead of attaching
# secondary metadata after openRoom has already started its initial sync.
rep("openRoom(r,stream,config,owner);if(secondary&&conf){conf.v144Secondary=secondary;conf.v144SecondaryDone=false;}stream=null;",
    "openRoom(r,stream,config,owner,secondary);stream=null;")
rep("function openRoom(r,stream,config,owner){",
    "function openRoom(r,stream,config,owner,secondary=null){")
rep("handoff:false,tiles:new Map()};conf=s;",
    "handoff:false,tiles:new Map(),v144Secondary:secondary,v144SecondaryDone:false,v146Staged:!!r.source_call,v146Committed:false,v146Ready:false,v146ReadyKey:'',v146MediaBusy:false};conf=s;")
# Conference audio is silent locally while the direct source call still exists.
rep("audio.muted=s.sourcePeer===id&&activeCall?.id===s.source||s.v144Secondary?.otherUserId===id&&!s.v144SecondaryDone;",
    "audio.muted=s.v146Staged&&!s.v146Committed;")
rep("s.peers.set(id,p);\n for(const t of s.stream.getTracks())",
    """s.peers.set(id,p);
 v146BindConference(s,id,p);
 for(const t of s.stream.getTracks())""")
# Both endpoints use authenticated WebRTC peer channels to prove that the
# entire joined conference mesh is ready. Never end just one source early.
a=s.index("async function handoff(s,id,p){")
b=s.index("function dropPeer(s,id){",a)
s=s[:a]+r'''
function v146Key(s){return s.members.filter(m=>m.state==='joined').map(m=>m.user_id).sort().join(',');}
function v146Send(p,data){try{if(p.control?.readyState==='open'){p.control.send(JSON.stringify(data));return true;}}catch(_){}return false;}
function v146BindConference(s,id,p){
 const attach=ch=>{
  if(ch.label!=='lumza-conference-ready-v1'||!live(s)){try{ch.close();}catch(_){}return;}
  p.control=ch;ch.onopen=()=>void v146MediaCheck(s);ch.onmessage=e=>{
   if(!live(s)||s.peers.get(id)!==p||typeof e.data!=='string'||e.data.length>16000)return;
   let d;try{d=JSON.parse(e.data);}catch(_){return;}
   if(d?.type==='ready'&&typeof d.key==='string'&&typeof d.ready==='boolean'&&typeof d.video==='boolean'){
    const changed=p.report?.key!==d.key||p.report?.ready!==d.ready||p.report?.video!==d.video;
    p.report={key:d.key,ready:d.ready,video:d.video,at:Date.now()};if(changed)void v146MediaCheck(s);return;
   }
   if(d?.type==='commit'&&id===s.host&&typeof d.key==='string'&&d.key===v146Key(s)&&s.v146Ready&&s.v146ReadyKey===d.key&&!s.v146Committed){
    v146Commit(s);
   }
  };
 };
 if(p.offerer)attach(p.pc.createDataChannel('lumza-conference-ready-v1',{ordered:true}));
 else p.pc.ondatachannel=e=>attach(e.channel);
}
async function v146MediaCheck(s){
 if(!live(s)||s.v146MediaBusy||s.v146Committed||s.group||!s.v146Staged&&Date.now()-s.started>90000)return;
 if(Date.now()-(s.v146LastCheck||0)<400)return;s.v146LastCheck=Date.now();s.v146MediaBusy=true;
 try{
  const joined=s.members.filter(m=>m.state==='joined').map(m=>m.user_id),key=v146Key(s),ids=joined.filter(id=>id!==s.owner);
  const results=await Promise.all(ids.map(async id=>{
   const p=s.peers.get(id);if(!p||p.pc.connectionState!=='connected'||p.control?.readyState!=='open'||!p.report||p.report.key!==key)return false;
   try{let audio=false,video=false;const stats=await p.pc.getStats();
    stats.forEach(x=>{if(x.type!=='inbound-rtp'||x.isRemote)return;const kind=x.kind||x.mediaType;if(kind==='audio'&&x.packetsReceived>0)audio=true;if(kind==='video'&&(x.framesDecoded>0||x.packetsReceived>0))video=true;});
    return audio&&(!p.report.video||video);
   }catch(_){return false;}
  }));
  if(!live(s)||key!==v146Key(s))return;
  s.v146Ready=ids.length>0&&results.every(Boolean);s.v146ReadyKey=key;
  const video=s.kind==='video'&&s.stream.getVideoTracks().some(t=>t.readyState==='live'&&t.enabled);
  for(const p of s.peers.values())v146Send(p,{type:'ready',key,ready:s.v146Ready,video});
  if(s.v146Staged&&s.owner===s.host&&s.v146Ready&&joined.length>=3&&joined.includes(s.sourcePeer)&&(!s.v144Secondary||joined.includes(s.v144Secondary.otherUserId))&&ids.every(id=>{
   const p=s.peers.get(id);return p?.report?.key===key&&p.report.ready&&Date.now()-p.report.at<9000&&p.control?.readyState==='open';
  })){
   // Send commit only after all source participants and every joined peer
   // confirm real incoming media for the same membership snapshot.
   if(ids.every(id=>v146Send(s.peers.get(id),{type:'commit',key})))v146Commit(s);
  }
 }finally{s.v146MediaBusy=false;}
}
function v146Commit(s){
 if(!live(s)||s.v146Committed)return;s.v146Committed=true;s.handoff=true;s.v144SecondaryDone=true;
 for(const p of s.peers.values()){p.audio.muted=false;p.audio.play().catch(()=>{});}
 if(s.v144Secondary)window.v144ConferenceHandoff?.(s.v144Secondary.id);
 if(s.source&&activeCall?.id===s.source)void finishCall('ended',true);
 try{window.LUMZAAndroid?.v56CallMedia?.(s.owner,s.kind);window.LUMZAAndroid?.v62AutoAudio?.(String(s.id),s.kind);}catch(_){}
 s.status.textContent='Conference connected';paint(s);
 if(s.v144Secondary?.addAfterMerge&&s.owner===s.host)void picker(s.kind,s.group,s);
}
async function handoff(s,id,p){if(live(s)&&!s.v146Committed)void v146MediaCheck(s);}
'''+s[b:]
# Do not unmute a staged conference before commit. A peer added after commit
# uses the normal independent media path.
rep("if(activeCall?.id!==s.source&&p.audio.muted&&!(s.v144Secondary?.otherUserId===id&&!s.v144SecondaryDone)){",
    "if((!s.v146Staged||s.v146Committed)&&p.audio.muted){")
rep("s.status.textContent=connected?connected+' participant'+(connected===1?'':'s')+' connected':s.members.some(x=>x.state==='invited')?'Waiting for participants…':'Connecting media…';paint(s);",
    "s.status.textContent=s.v146Staged&&!s.v146Committed?(s.members.some(x=>x.state==='invited')?'Waiting for participants…':'Connecting conference…'):connected?connected+' participant'+(connected===1?'':'s')+' connected':s.members.some(x=>x.state==='invited')?'Waiting for participants…':'Connecting media…';paint(s);")
rep("if(s.source&&!s.handoff&&activeCall?.id===s.source&&Date.now()-s.started>35000)s.status.textContent='Original call is still connected. End conference to return to it.';",
    """if(!s.v146Committed)void v146MediaCheck(s);
 if(s.v146Staged&&!s.v146Committed&&Date.now()-s.started>75000&&!s.v146Aborting){
  s.v146Aborting=true;
  if(s.owner===s.host)void rpc('end_all',s.id).catch(()=>{});
  void stop(s,s.owner!==s.host,'Conference could not connect. Original calls retained.');
 }""")
# Pace sync requests; don't flood the room row while ICE/media negotiations run.
rep("s.poll=setInterval(()=>{if(s.out.length||[...s.peers.values()].some(p=>p.pc.connectionState!=='connected'))void sync(s);else if(Date.now()-s.lastGood>=1100)void sync(s);},550);",
    "s.poll=setInterval(()=>{const connecting=s.v146Staged&&!s.v146Committed||[...s.peers.values()].some(p=>p.pc.connectionState!=='connected');if(s.out.length||Date.now()-s.lastGood>=(connecting?1400:4000))void sync(s);},700);")
rep("const {data:r,error}=await sb.rpc('lumza_f1081_conference',{p_action:action,p_room:id,p_data:data});",
    "const {data:r,error}=await sb.rpc('lumza_f1081_conference',{p_action:action,p_room:id,p_data:data}).abortSignal(AbortSignal.timeout(35000));")
rep("Date.now()-s.lastGood>25000){await stop(s,true,e.message||'Conference disconnected');}",
    "s.fail>=3&&Date.now()-s.lastGood>65000){await stop(s,true,e.message||'Conference disconnected');}")
rep("}else{s.status.textContent='Reconnecting…';}}finally{s.busy=false;}}",
    "}else{s.status.textContent='Reconnecting…';}}finally{s.busy=false;if(live(s)&&s.out.length)setTimeout(()=>void sync(s),150);}}")
rep("},1800);document.addEventListener('visibilitychange',()=>{if(!document.hidden){void inbox();if(conf)void sync(conf);}});",
    "},3000);document.addEventListener('visibilitychange',()=>{if(!document.hidden){void inbox();if(conf)void sync(conf);}});")
# Do not leave native audio in conference mode if all sessions have ended.
rep("if(!activeCall){try{window.LUMZAAndroid?.f1073ResetAudio?.();}catch(_){}}close(pickerDialog);",
    "if(!activeCall&&!window.v144HasSecond?.()){try{window.LUMZAAndroid?.v56CallMedia?.(s.owner,'');window.LUMZAAndroid?.f1073ResetAudio?.();}catch(_){}}close(pickerDialog);")
v146_js=r"""
(()=>{
 const channels=new WeakMap();
 window.v146BindHold=(pc,offerer,receive)=>{
  const attach=ch=>{
   if(ch.label!=='lumza-hold-v1'){return;}
   channels.set(pc,ch);ch.onmessage=e=>{
    if(typeof e.data!=='string'||e.data.length>256)return;
    let p;try{p=JSON.parse(e.data);}catch(_){return;}
    if(p?.v124SystemHold===true&&typeof p.held==='boolean'&&Number.isSafeInteger(p.seq)&&p.seq>0)receive(p);
   };
  };
  try{if(offerer)attach(pc.createDataChannel('lumza-hold-v1',{ordered:true}));else pc.addEventListener('datachannel',e=>attach(e.channel));}catch(_){}
 };
 window.v146SendHold=(pc,p)=>{try{const ch=channels.get(pc);if(ch?.readyState==='open'){ch.send(JSON.stringify(p));return true;}}catch(_){}return false;};
 window.v146KeepMedia=()=>!!window.v144HasSecond?.()||!!window.f1081Conference?.state;
})();
"""
s+='\n<script id="v146HoldTransport">'+v146_js+'</script>'
s+=r'''
<style id="v146UnifiedCallStyle">
#v144Second.v146Dual{background:#101b21;inset:0;padding:calc(env(safe-area-inset-top) + 14px) 16px calc(env(safe-area-inset-bottom) + 14px);gap:8px;justify-content:flex-start;align-items:stretch;overflow-y:auto;color:#f5f7fa}
#v144Second .v146Head{display:flex;align-items:center;justify-content:space-between;min-height:25px}
#v144Second .v146Status{font-size:13px;padding:5px 10px;border-radius:18px;background:#24333a;color:#d8e0e5;font-weight:700}
#v144Second .v146Status[data-state=connected]{background:#153a2d;color:#75e6a5}
#v144Second .v146Status[data-state=hold]{background:#493c26;color:#ffd07b}
#v144Second .v146Clock{font-size:13px;font-variant-numeric:tabular-nums;color:#dbe4e8}
#v144Second h2{margin:0;font-size:23px;line-height:1.2;overflow-wrap:anywhere}
#v144Second .v146Kind{font-size:12px;color:#a9bec7}
#v144Second .v144Previews{flex:1 1 150px;min-height:110px;max-height:52vh;border-radius:16px;background:#15262d;display:flex;align-items:center;justify-content:center;position:relative}
#v144Second .v144Previews.v146AudioOnly{min-height:70px;max-height:120px;background:transparent}
#v144Second .v146Avatar{border-radius:50%;background:#31474f;color:#cbdce0;width:72px;height:72px;display:grid;place-items:center}
#v144Second .v146Avatar svg{width:44px;height:44px}
#v144Second .v144Remote{width:100%;height:100%;position:absolute;inset:0;object-fit:contain}
#v144Second .v144Local{width:26%;max-height:42%;top:8px;right:8px;border:1px solid #78949b;border-radius:10px}
#v144Second .v146Hold{display:flex;gap:10px;align-items:center;text-align:left;padding:10px 12px;border-radius:12px;background:#23343c;min-height:42px;flex:0 0 auto}
#v144Second .v146HoldIcon{width:28px;height:28px;display:grid;place-items:center;color:#edc174}
#v144Second .v146HoldIcon svg{width:23px;height:23px}
#v144Second .v146Hold>div{flex:1;min-width:0;display:flex;flex-direction:column;gap:2px}
#v144Second .v146Hold strong{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:14px}
#v144Second .v146Hold small{font-size:11px;color:#e2bd79}
#v144Second .v144Controls{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;padding:3px 0;flex:0 0 auto}
#v144Second .v146Control{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;padding:2px 0;background:none;border:0;min-height:58px;min-width:0;color:#f5f7fa;box-shadow:none;font-weight:600;touch-action:manipulation}
#v144Second .v146Circle{width:44px;height:44px;display:grid;place-items:center;border-radius:50%;background:#30454e;flex:none}
#v144Second .v146Circle svg{width:23px;height:23px}
#v144Second .v146Label{font-size:11px;line-height:1.15;white-space:nowrap}
#v144Second .v146Active .v146Circle{background:#24734c}
#v144Second .v146End{align-self:center;min-height:0;flex:0 0 auto}
#v144Second .v146End .v146Circle{width:112px;height:42px;border-radius:26px;background:#d52d43}
#v144Second .v146End .v146Label{font-size:12px}
#v144Second [hidden]{display:none!important}
#v144HeldBanner{display:none!important}
#f1081Room .f1081Head{padding:8px 10px!important;gap:7px!important}
#f1081Room .f1081Head button,#f1081Room .f1081Controls button{border-radius:22px!important;min-height:42px!important;padding:8px 12px!important}
#f1081Room .f1081Tile{border-radius:14px!important;overflow:hidden!important}
@media(max-height:580px){#v144Second.v146Dual{gap:4px;padding-top:6px;padding-bottom:6px}#v144Second .v144Previews{min-height:65px}#v144Second .v146Control{min-height:45px}#v144Second .v146Circle{width:34px;height:34px}#v144Second .v146Circle svg{width:19px;height:19px}#v144Second .v146Hold{min-height:30px;padding:5px 10px}#v144Second .v146End .v146Circle{height:34px}}
</style>
'''
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(k in raw for k in ('v146BindConference','v146BindHold','v146Icon','v146KeepMedia','v146SendHold')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.206"')==1
g.write_text(t.replace('versionName = "1.2.206"','versionName = "1.2.207"'))
print('V146: unified dual-call controls, in-band hold, all-party media-confirmed conference cutover',flush=True)



# V147: opt-in voice typing only inside the existing private Call Chat.
# The call's outgoing audio toggle stays independent. A clone of the existing
# local microphone feeds the Android recognition service through a PCM pipe.
# No new backend, chat protocol, call negotiation or signing changes.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# Install controls within this closure, reusing its authenticated call channel
# and existing submission handler, not the persistent ordinary chat sender.
anchor="const strip=make('div');strip.id='f1093CallStrip';"
voice_js=r"""
// V147 Call Chat voice typing. Do not share the remote audio or open a second
// call. Stop on a different call, hidden chat, hold, lock or background.
const v147Bar=make('div');v147Bar.id='v147CallVoiceBar';
const v147Audio=make('button','Call Audio ON');v147Audio.type='button';v147Audio.id='v147CallAudio';
const v147Voice=make('button','Voice Typing OFF');v147Voice.type='button';v147Voice.id='v147CallVoice';
const v147Lang=make('select');v147Lang.id='v147CallLanguage';v147Lang.setAttribute('aria-label','Voice typing language');
for(const [value,label] of [['ur-PK','اردو'],['en-US','English'],['roman','Roman Urdu'],['mixed','Urdu + English']]){const option=make('option',label);option.value=value;v147Lang.append(option);}
v147Lang.value='roman';
const v147Status=make('div');v147Status.id='v147VoiceStatus';v147Status.setAttribute('role','status');v147Status.hidden=true;
v147Voice.title='Uses your phone speech recognition service; audio may be processed by that service.';v147Bar.append(v147Audio,v147Voice,v147Lang,v147Status);chat.insertBefore(v147Bar,form);
let v147Session=null,v147Starting=false;
const v147Bridge=()=>window.LUMZAAndroid;
function v147Visible(){return callMode&&activeChatCall()&&!document.hidden&&!f1077Minimized&&!overlay.classList.contains('hidden')&&!window.v124Held?.()&&!window.v144HasSecond?.()&&!window.f1081Conference?.state&&!(v147Bridge()?.isBiometricLockEnabled?.()&&!v147Bridge()?.isBiometricUnlocked?.());}
function v147Live(x){return v147Session===x&&v147Visible()&&activeCall?.id===x.callId&&uid()===x.owner&&localStream===x.source&&x.track.readyState==='live';}
function v147Paint(){
 const tracks=localStream?.getAudioTracks()||[],on=tracks.some(t=>t.enabled);
 v147Bar.hidden=!callMode||!activeChatCall();
 v147Audio.disabled=!v147Visible()||!tracks.length;
 v147Audio.textContent=on?'Call Audio ON':'Call Audio OFF';v147Audio.classList.toggle('off',!on);v147Audio.setAttribute('aria-pressed',String(!on));
 v147Voice.disabled=!v147Visible()||!remoteReady||v147Starting;
 v147Voice.textContent=v147Session?'Voice Typing ON':'Voice Typing OFF';v147Voice.classList.toggle('on',!!v147Session);v147Voice.setAttribute('aria-pressed',String(!!v147Session));
 v147Lang.disabled=!!v147Session||v147Starting;
}
v147Audio.onclick=()=>{if(v147Visible()){$('f1055Mute')?.click();v147Paint();}};
function v147Roman(text){
 // Approximate, local Urdu-to-Latin rendering. English words are unchanged.
 const words={'میں':'main','مجھ':'mujh','مجھے':'mujhe','میرا':'mera','میری':'meri','میرے':'mere','ہم':'hum','آپ':'aap','تم':'tum','وہ':'woh','یہ':'yeh','ہے':'hai','ہیں':'hain','ہوں':'hun','ہو':'ho','تھا':'tha','تھی':'thi','تھے':'thay','کیا':'kya','کیوں':'kyun','کیسے':'kaise','کہاں':'kahan','کب':'kab','کون':'kaun','نہیں':'nahi','جی':'ji','ہاں':'haan','اور':'aur','یا':'ya','اگر':'agar','تو':'to','کہ':'ke','کے':'ke','کا':'ka','کی':'ki','کو':'ko','سے':'se','پر':'par','بھی':'bhi','اب':'ab','ابھی':'abhi','پھر':'phir','بعد':'baad','پہلے':'pehle','آج':'aaj','کل':'kal','آؤ':'aao','آنا':'aana','آیا':'aaya','آ':'aa','جانا':'jana','جاؤں':'jaun','جا':'ja','گا':'ga','گی':'gi','گے':'ge','کرو':'karo','کر':'kar','کرنا':'karna','رہا':'raha','رہی':'rahi','رہے':'rahe','بہت':'bohat','اچھا':'acha','ٹھیک':'theek','شکریہ':'shukriya','سلام':'salam','السلام':'assalam','علیکم':'alaikum','والیکم':'walaikum','وقت':'waqt','بات':'baat','کام':'kaam','کال':'call','میسج':'message','ویڈیو':'video','آڈیو':'audio','لنچ':'lunch','آفس':'office','گھر':'ghar','وہاں':'wahan','یہاں':'yahan','چلو':'chalo','چاہیے':'chahiye','چاہتا':'chahta','چاہتی':'chahti','دینا':'dena','دے':'de','دو':'do','لو':'lo','لیے':'liye','ساتھ':'saath','صبح':'subah','رات':'raat','دن':'din','چار':'chaar','سیکنڈ':'second','خود':'khud','بخود':'bakhud','بند':'band','کھانا':'khana','بول':'bol','بولنا':'bolna','سنو':'suno','سن':'sun','سمجھ':'samajh','سمجھا':'samjha','ضروری':'zaroori','ضرورت':'zaroorat','صحیح':'sahi','غلط':'ghalat','پہنچ':'pohanch','رہنمائی':'rehnumai','لیول':'level','شیٹ':'sheet','سائن':'sign'};
 const letters={'ا':'a','آ':'aa','ب':'b','پ':'p','ت':'t','ٹ':'t','ث':'s','ج':'j','چ':'ch','ح':'h','خ':'kh','د':'d','ڈ':'d','ذ':'z','ر':'r','ڑ':'r','ز':'z','ژ':'zh','س':'s','ش':'sh','ص':'s','ض':'z','ط':'t','ظ':'z','ع':'a','غ':'gh','ف':'f','ق':'q','ک':'k','گ':'g','ل':'l','م':'m','ن':'n','ں':'n','و':'o','ہ':'h','ھ':'h','ی':'i','ے':'e','ء':'','ئ':'i','ؤ':'o','ي':'i','ك':'k','ه':'h','َ':'a','ِ':'i','ُ':'u','ّ':'','ْ':'','ٰ':'a'};
 return text.replace(/[\u0621-\u065f\u0670-\u06d3]+/g,w=>words[w]??Array.from(w).map(c=>letters[c]??c).join('')).replace(/،/g,',').replace(/۔/g,'.');
}
const v147Format=(x,t)=>x.lang==='roman'||x.lang==='mixed'?v147Roman(t):t;
function v147Draft(x){return v147Format(x,[...x.parts,x.partial].filter(Boolean).join(' ').trim()).slice(0,2000);}
function v147Show(x,status){if(!v147Live(x))return;input.value=v147Draft(x);v147Status.textContent=status;v147Status.hidden=false;}
function v147Stop(reason='',keep=true){
 const x=v147Session;v147Session=null;
 if(x){
  if(x.token)try{v147Bridge()?.v147SpeechStop(x.owner,x.token);}catch(_){}
  clearInterval(x.poll);try{x.node.onaudioprocess=null;x.node.disconnect();x.mic.disconnect();x.gain.disconnect();}catch(_){}
  try{x.track.stop();void x.ctx.close();}catch(_){}
  if(keep&&uid()===x.owner&&activeCall?.id===x.callId&&v147Draft(x)&&!x.sending)input.value=v147Draft(x);
 }
 input.readOnly=false;v147Status.hidden=!reason;v147Status.textContent=reason;v147Paint();
}
function v147BeginPhrase(x){
 if(!v147Live(x)||x.token||x.finishing)return false;
 x.token=crypto.randomUUID();x.ready=false;x.nativeDone=false;x.ending=false;x.segmented=false;x.seenSpeech=false;x.startedAt=Date.now();x.partial='';x.pending=[];
 const lang=x.lang==='en-US'?'en-US':'ur-PK';
 let ok=false;try{ok=v147Bridge()?.v147SpeechStart(x.owner,x.token,lang,16000,x.lang==='mixed')===true;}catch(_){}
 if(!ok){v147Stop('Voice typing is not supported by this phone’s speech service.');return false;}
 return true;
}
function v147Pcm(x,bytes){
 if(!v147Live(x)||!x.token||x.nativeDone||x.ending)return;
 if(!x.ready){if(x.pending.length<25)x.pending.push(bytes);else v147Stop('Speech service did not start. Try again.');return;}
 try{if(!v147Bridge().v147SpeechPcm(x.owner,x.token,bytes))v147Stop('Speech service unavailable. Draft retained.');}catch(_){v147Stop('Speech service unavailable. Draft retained.');}
}
function v147FinishPhrase(x){
 if(!v147Live(x)||x.finishing||!x.lastVoice)return;
 x.finishing=true;
 if(!x.token||x.nativeDone){void v147SendPhrase(x);return;}
 x.ending=true;x.finalDeadline=Date.now()+9000;
 try{if(!v147Bridge().v147SpeechEnd(x.owner,x.token))v147Stop('Could not finalize speech. Draft retained.');}catch(_){v147Stop('Could not finalize speech. Draft retained.');}
 v147Show(x,'Finalizing message…');
}
async function v147SendPhrase(x){
 if(!v147Live(x)||x.sending)return;
 // Do not auto-send unconfirmed partial results on recognition errors.
 if(x.partial.trim()){v147Stop('Speech was not finalized. Review the draft and press Send.');return;}
 const text=v147Draft(x);
 if(!text){v147ResetPhrase(x);return;}
 if(!remoteReady||sending||channelPeer!==x.callId){v147Stop('Call Chat unavailable. Draft retained.');return;}
 x.sending=true;input.value=text;v147Show(x,'Sending…');
 try{
  await form.onsubmit(new Event('submit',{cancelable:true}));
  if(!v147Live(x))return;
  if(input.value.trim()){x.sending=false;v147Stop('Message not sent. Draft retained.');return;}
  v147ResetPhrase(x);v147Show(x,'Listening · 4 seconds to send');
 }catch(_){if(v147Live(x)){x.sending=false;v147Stop('Message not sent. Draft retained.');}}
}
function v147ResetPhrase(x){
 if(x.token)try{v147Bridge().v147SpeechStop(x.owner,x.token);}catch(_){}
 x.token=null;x.parts=[];x.partial='';x.pending=[];x.finishing=false;x.sending=false;x.nativeDone=false;x.ending=false;x.lastVoice=0;x.finalDeadline=0;x.pre=[];x.preVoice=0;input.value='';
}
function v147Events(x){
 if(!v147Live(x)){if(v147Session===x)v147Stop('',false);return;}
 if(x.token){
  let events=[];try{events=JSON.parse(v147Bridge().v147SpeechPoll(x.owner,x.token)||'[]');}catch(_){v147Stop('Speech service unavailable. Draft retained.');return;}
  for(const event of events){
   if(!v147Live(x))return;
   if(event.kind==='ready'){x.ready=true;for(const b of x.pending.splice(0))v147Pcm(x,b);}
   else if(event.kind==='partial'){x.partial=String(event.text||'');v147Show(x,'Listening · 4 seconds to send');}
   else if(event.kind==='segment'){if(event.text)x.parts.push(String(event.text));x.partial='';x.segmented=true;v147Show(x,'Listening · 4 seconds to send');}
   else if(event.kind==='final'){
    if(!x.segmented&&event.text)x.parts.push(String(event.text));
    else if(x.partial.trim()){v147Stop('Speech was not finalized. Review and send the draft.');return;}
    x.partial='';x.nativeDone=true;v147Show(x,'Listening · 4 seconds to send');
    if(x.finishing){void v147SendPhrase(x);return;}
   }else if(event.kind==='error'){
    v147Stop('Speech recognition paused ('+String(event.text||'unavailable')+'). Draft retained.');return;
   }
  }
 }
 if(x.ending&&Date.now()>x.finalDeadline){v147Stop('Speech finalization timed out. Draft retained.');return;}
 if(x.lastVoice&&!x.finishing&&Date.now()-x.lastVoice>=4000){v147FinishPhrase(x);return;}
 if(x.lastVoice&&!x.finishing&&x.parts.length&&v147Draft(x).length>=1900){v147Stop('Message length limit. Review and send the draft.');return;}
 if(x.lastVoice&&!x.finishing&&Date.now()-x.startedAt>90000){v147Stop('Long message paused. Review and send the draft.');return;}
 if(x.lastVoice&&!x.finishing&&x.partial.trim()||x.lastVoice&&!x.finishing&&x.parts.length){
  const remaining=Math.max(1,Math.ceil((4000-(Date.now()-x.lastVoice))/1000));
  v147Status.textContent=Date.now()-x.lastVoice<250?'Listening…':'Auto Send in '+remaining+'s';
 }
}
function v147Encode(samples,sampleRate){
 const ratio=sampleRate/16000,n=Math.floor(samples.length/ratio),bytes=new Uint8Array(n*2),view=new DataView(bytes.buffer);let rms=0;
 for(let i=0;i<n;i++){const start=Math.floor(i*ratio),end=Math.max(start+1,Math.floor((i+1)*ratio));let v=0;for(let j=start;j<end&&j<samples.length;j++)v+=samples[j];v/=end-start;v=Math.max(-1,Math.min(1,v));rms+=v*v;view.setInt16(i*2,v<0?v*32768:v*32767,true);}
 return {data:btoa(String.fromCharCode(...bytes)),rms:Math.sqrt(rms/Math.max(1,n)),ms:n/16};
}
async function v147Start(){
 if(v147Starting||v147Session||!v147Visible()||!remoteReady)return;
 if(input.value.trim()){v147Status.hidden=false;v147Status.textContent='Send or clear the current draft first.';return;}
 const bridge=v147Bridge();
 if(!bridge?.v147SpeechSupported?.()){v147Status.hidden=false;v147Status.textContent='Voice typing needs Android 13+ and a compatible speech service.';return;}
 const source=localStream,original=source?.getAudioTracks().find(t=>t.readyState==='live');
 if(!original)return;
 const callId=activeCall.id,owner=uid();v147Starting=true;v147Paint();
 let track,ctx;
 try{
  track=original.clone();track.enabled=true;
  const AC=window.AudioContext||window.webkitAudioContext;
  ctx=new AC({sampleRate:16000});
  await ctx.resume();
  if(!v147Visible()||activeCall?.id!==callId||uid()!==owner||localStream!==source)throw Error('Call changed');
  const mic=ctx.createMediaStreamSource(new MediaStream([track])),node=ctx.createScriptProcessor(2048,1,1),gain=ctx.createGain();
  gain.gain.value=0;mic.connect(node);node.connect(gain);gain.connect(ctx.destination);
  const x={callId,owner,source,track,ctx,mic,node,gain,lang:v147Lang.value,token:null,parts:[],partial:'',pre:[],preVoice:0,lastVoice:0,pending:[],finishing:false,sending:false,nativeDone:false};
  v147Session=x;input.readOnly=true;v147Show(x,'Listening · 4 seconds to send');
  node.onaudioprocess=e=>{
   if(!v147Live(x)||x.finishing||x.sending)return;
   const chunk=v147Encode(e.inputBuffer.getChannelData(0),ctx.sampleRate),now=Date.now();
   // Require multiple voiced frames to reject isolated clicks; retain a short
   // lead-in so the first word is not lost. Echo cancellation is from the call.
   const voiced=chunk.rms>0.012;
   if(!x.token||x.nativeDone){
    x.pre.push(chunk.data);while(x.pre.length>Math.ceil(450/chunk.ms))x.pre.shift();
    x.preVoice=voiced?x.preVoice+chunk.ms:0;
    if(x.preVoice<100)return;
    if(x.nativeDone&&x.token){try{bridge.v147SpeechStop(x.owner,x.token);}catch(_){}x.token=null;x.nativeDone=false;x.partial='';}
    if(!v147BeginPhrase(x))return;
    x.lastVoice=now;for(const b of x.pre.splice(0))v147Pcm(x,b);x.preVoice=0;
   }else{if(voiced)x.lastVoice=now;v147Pcm(x,chunk.data);}
  };
  x.poll=setInterval(()=>v147Events(x),150);
 }catch(e){try{track?.stop();void ctx?.close();}catch(_){}v147Stop('Voice typing could not start.');}
 finally{v147Starting=false;v147Paint();}
}
v147Voice.onclick=()=>{if(v147Session)v147Stop('Voice typing OFF · draft retained');else void v147Start();};
const v147OriginalSubmit=form.onsubmit;
form.onsubmit=async e=>{if(v147Session&&!v147Session.sending)v147Stop('',true);return v147OriginalSubmit(e);};
send.addEventListener('click',()=>{if(v147Session&&!v147Session.sending)v147Stop('',true);});
const v147Refresh=()=>{if(v147Session&&!v147Live(v147Session))v147Stop('',false);v147Paint();};
setInterval(v147Refresh,200);
document.addEventListener('visibilitychange',v147Refresh);
window.addEventListener('pagehide',()=>v147Stop('',false));
"""
# The existing form handler is already installed at this point.
assert s.count(anchor)==1
s=s.replace(anchor,voice_js+'\n'+anchor,1)
# Stop synchronously on leaving the chat or clearing the current call.
rep("function setCallMode(on){callMode=!!on&&activeChatCall();",
    "function setCallMode(on){if(!on&&typeof v147Session!=='undefined'&&v147Session)v147Stop('',false);callMode=!!on&&activeChatCall();")
# Scoped CSS only, no global or ordinary-chat styles.
s+=r'''
<style id="v147CallVoiceStyle">
#v147CallVoiceBar{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr) auto;gap:5px;align-items:center;background:#152830e8;border-radius:12px;padding:5px;direction:ltr}
#v147CallVoiceBar[hidden],#v147CallVoiceBar [hidden]{display:none!important}
#v147CallVoiceBar button,#v147CallVoiceBar select{font-size:11px;line-height:1.25;font-weight:700;border-radius:9px;border:1px solid #52676d;background:#2a3c44;color:#fff;min-width:0;min-height:38px;padding:4px 5px;white-space:normal}
#v147CallAudio.off{background:#74323b!important;border-color:#b9616a!important}
#v147CallVoice.on{background:#126345!important;border-color:#50c68d!important}
#v147CallVoiceBar button:disabled{opacity:.45}
#v147VoiceStatus{grid-column:1/-1;color:#a7f3cd;font-size:11px;line-height:1.2;padding:2px 5px;text-align:left}
#v147CallLanguage{max-width:105px}
#f1093CallChat.f1100Passive #v147CallVoiceBar{display:none!important}
</style>
'''
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v147BeginPhrase' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
# Android recognition bridge with bounded in-memory PCM queue. No voice file
# or recording storage is created; Android's selected speech provider may
# process the user's speech according to its own settings.
p=Path('app/src/main/java/com/lumza/app/V147CallSpeech.kt')
p.write_text(r'''
package com.lumza.app

import android.content.Context
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.ParcelFileDescriptor
import android.speech.RecognitionListener
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.ArrayBlockingQueue
import java.util.concurrent.ConcurrentLinkedQueue
import java.util.concurrent.TimeUnit

internal class V147CallSpeech(private val context: Context) {
    private val main = Handler(Looper.getMainLooper())
    @Volatile private var current: Session? = null
    private class Session(val owner: String, val token: String) {
        val events = ConcurrentLinkedQueue<JSONObject>()
        val audio = ArrayBlockingQueue<ByteArray>(64)
        @Volatile var closed = false
        @Volatile var ending = false
        @Volatile var ready = false
        var recognizer: SpeechRecognizer? = null
        var read: ParcelFileDescriptor? = null
        var write: ParcelFileDescriptor? = null
        var writer: Thread? = null
        var segmented = false
        @Volatile var terminal = false
    }
    fun supported(): Boolean = Build.VERSION.SDK_INT >= 33 &&
        runCatching { SpeechRecognizer.isRecognitionAvailable(context) }.getOrDefault(false)
    private fun push(s: Session, kind: String, text: String = "") {
        if (current !== s || s.closed) return
        if (s.events.size >= 128) { s.events.clear(); s.events.add(JSONObject().put("kind","error").put("text","buffer overflow")); return }
        s.events.add(JSONObject().put("kind",kind).put("text",text.take(2000)))
    }
    private fun valid(s: Session, owner: String, token: String) =
        !s.closed && s.owner == owner && s.token == token
    fun start(owner: String, token: String, language: String, rate: Int, mixed: Boolean): Boolean {
        if (!supported() || rate != 16000 || language !in setOf("ur-PK","en-US") ||
            !token.matches(Regex("[0-9a-fA-F-]{36}"))) return false
        val s = Session(owner,token)
        main.post {
            dispose(current)
            current = s
            try {
                val pipe = ParcelFileDescriptor.createPipe()
                s.read = pipe[0]; s.write = pipe[1]
                val recognizer = SpeechRecognizer.createSpeechRecognizer(context)
                s.recognizer = recognizer
                val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE,language)
                    .putExtra(RecognizerIntent.EXTRA_PARTIAL_RESULTS,true)
                    .putExtra(RecognizerIntent.EXTRA_MAX_RESULTS,1)
                    .putExtra("android.speech.extra.AUDIO_SOURCE",pipe[0])
                    .putExtra("android.speech.extra.AUDIO_SOURCE_CHANNEL_COUNT",1)
                    .putExtra("android.speech.extra.AUDIO_SOURCE_ENCODING",2)
                    .putExtra("android.speech.extra.AUDIO_SOURCE_SAMPLING_RATE",rate)
                    .putExtra("android.speech.extra.SEGMENTED_SESSION","android.speech.extra.AUDIO_SOURCE")
                    .putExtra(RecognizerIntent.EXTRA_SPEECH_INPUT_COMPLETE_SILENCE_LENGTH_MILLIS,4000L)
                if (mixed && Build.VERSION.SDK_INT >= 34) {
                    intent.putExtra("android.speech.extra.ENABLE_LANGUAGE_DETECTION",true)
                    intent.putExtra("android.speech.extra.ENABLE_LANGUAGE_SWITCH","balanced")
                    intent.putStringArrayListExtra("android.speech.extra.LANGUAGE_SWITCH_ALLOWED_LANGUAGES",arrayListOf("ur-PK","en-US"))
                }
                recognizer.setRecognitionListener(object: RecognitionListener {
                    private fun text(b: Bundle?) = b?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull().orEmpty()
                    private fun active() = current === s && !s.closed && !s.terminal
                    override fun onReadyForSpeech(params: Bundle?) {}
                    override fun onBeginningOfSpeech() {}
                    override fun onRmsChanged(rmsdB: Float) {}
                    override fun onBufferReceived(buffer: ByteArray?) {}
                    override fun onEndOfSpeech() {}
                    override fun onEvent(eventType: Int, params: Bundle?) {}
                    override fun onPartialResults(partialResults: Bundle?) { if(active()) push(s,"partial",text(partialResults)) }
                    override fun onSegmentResults(segmentResults: Bundle) {
                        if(active()){s.segmented=true;push(s,"segment",text(segmentResults))}
                    }
                    override fun onEndOfSegmentedSession() { if(active()){push(s,"final");s.terminal=true;closeWriter(s)} }
                    override fun onResults(results: Bundle?) {
                        if(active()){push(s,"final",if(s.segmented) "" else text(results));s.terminal=true;closeWriter(s)}
                    }
                    override fun onError(error: Int) { if(active()){push(s,"error",error.toString());s.terminal=true;closeWriter(s)} }
                })
                val out = ParcelFileDescriptor.AutoCloseOutputStream(pipe[1])
                s.writer=Thread({
                    try {
                        out.use { stream ->
                            while (!s.closed) {
                                val bytes=s.audio.poll(250,TimeUnit.MILLISECONDS)
                                if(bytes==null){if(s.ending)break;continue}
                                if(bytes.isEmpty())break
                                stream.write(bytes)
                            }
                        }
                    } catch (_: Exception) {
                        if(!s.closed&&!s.ending&&!s.terminal)main.post { if(current===s&&!s.closed&&!s.terminal){push(s,"error","audio pipe unavailable");s.terminal=true} }
                    }
                },"LumzaCallSpeech").apply { isDaemon=true;start() }
                recognizer.startListening(intent)
                s.ready=true;push(s,"ready")
                main.postDelayed({if(current===s&&!s.closed&&!s.terminal){push(s,"error","session timeout");s.terminal=true;closeWriter(s);runCatching{recognizer.cancel()}}},105000)
            } catch (_: Exception) { push(s,"error","speech service unavailable");s.terminal=true;closeWriter(s) }
        }
        return true
    }
    fun pcm(owner: String, token: String, encoded: String): Boolean {
        val s=current?:return false
        if(!valid(s,owner,token)||!s.ready||encoded.length>16000)return false
        // A terminal recognition callback may arrive before JS polls it.
        // Accept trailing PCM as a no-op rather than aborting a valid result.
        if(s.terminal||s.ending)return true
        return runCatching { val b=Base64.decode(encoded,Base64.DEFAULT); b.size in 2..8192 && b.size%2==0 && s.audio.offer(b) }.getOrDefault(false)
    }
    fun end(owner: String, token: String): Boolean {
        val s=current?:return false
        if(!valid(s,owner,token))return false
        if(s.terminal||s.ending)return true
        s.ending=true
        if(!s.audio.offer(ByteArray(0))) { main.post { if(current===s&&!s.closed){push(s,"error","audio buffer full");s.terminal=true;closeWriter(s)} };return false }
        main.postDelayed({if(current===s&&!s.closed&&!s.terminal)runCatching{s.recognizer?.stopListening()}},1800)
        return true
    }
    fun poll(owner: String, token: String): String {
        val s=current?:return "[]"
        if(!valid(s,owner,token))return "[]"
        val a=JSONArray()
        repeat(64){val item=s.events.poll()?:return a.toString();a.put(item)}
        return a.toString()
    }
    fun stop(owner: String,token: String) { main.post {val s=current;if(s!=null&&valid(s,owner,token))dispose(s)} }
    fun shutdown() { if(Looper.myLooper()==Looper.getMainLooper())dispose(current) else main.post{dispose(current)} }
    private fun closeWriter(s: Session) {
        s.ending=true;s.audio.clear();s.audio.offer(ByteArray(0))
        runCatching{s.write?.close()};s.write=null
    }
    private fun dispose(s: Session?) {
        if(s==null)return
        if(current===s)current=null
        s.closed=true;closeWriter(s);runCatching{s.read?.close()};s.read=null
        runCatching{s.recognizer?.cancel()};runCatching{s.recognizer?.destroy()};s.recognizer=null
        s.events.clear()
    }
}
''')
p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
rep("    override fun onWindowFocusChanged","""    private val v147CallSpeech by lazy { V147CallSpeech(this) }
    fun v147SpeechSupported(): Boolean = f1092TrustedPage && v147CallSpeech.supported()
    fun v147SpeechStart(owner:String,token:String,language:String,rate:Int,mixed:Boolean):Boolean =
        f1092ShareAllowed(owner) && f1130ActiveCall() && v147CallSpeech.start(owner,token,language,rate,mixed)
    fun v147SpeechPcm(owner:String,token:String,pcm:String):Boolean =
        f1092ShareAllowed(owner) && f1130ActiveCall() && v147CallSpeech.pcm(owner,token,pcm)
    fun v147SpeechEnd(owner:String,token:String):Boolean =
        f1092ShareAllowed(owner) && f1130ActiveCall() && v147CallSpeech.end(owner,token)
    fun v147SpeechPoll(owner:String,token:String):String =
        if(f1092ShareAllowed(owner)&&f1130ActiveCall())v147CallSpeech.poll(owner,token) else "[]"
    fun v147SpeechStop(owner:String,token:String) { if(f1092TrustedPage)v147CallSpeech.stop(owner,token) }

    override fun onWindowFocusChanged""")
rep("override fun onDestroy() {\n        v124WatchPhone(false)",
    "override fun onDestroy() {\n        v147CallSpeech.shutdown()\n        v124WatchPhone(false)")
rep('        v124WatchPhone(f1130ActiveCall())\n        if(f1130ActiveCall()) {','        v124WatchPhone(f1130ActiveCall())\n        if(!f1130ActiveCall())v147CallSpeech.shutdown()\n        if(f1130ActiveCall()) {')
rep('    @JavascriptInterface fun v135HasPendingCallNavigation(): Boolean =',
'''    @JavascriptInterface fun v147SpeechSupported():Boolean = (activity as? MainActivity)?.v147SpeechSupported()==true
    @JavascriptInterface fun v147SpeechStart(owner:String,token:String,language:String,rate:Int,mixed:Boolean):Boolean =
        (activity as? MainActivity)?.v147SpeechStart(owner,token,language,rate,mixed)==true
    @JavascriptInterface fun v147SpeechPcm(owner:String,token:String,pcm:String):Boolean =
        (activity as? MainActivity)?.v147SpeechPcm(owner,token,pcm)==true
    @JavascriptInterface fun v147SpeechEnd(owner:String,token:String):Boolean =
        (activity as? MainActivity)?.v147SpeechEnd(owner,token)==true
    @JavascriptInterface fun v147SpeechPoll(owner:String,token:String):String =
        (activity as? MainActivity)?.v147SpeechPoll(owner,token).orEmpty()
    @JavascriptInterface fun v147SpeechStop(owner:String,token:String) { (activity as? MainActivity)?.v147SpeechStop(owner,token) }
    @JavascriptInterface fun v135HasPendingCallNavigation(): Boolean =''')
p.write_text(s)
# Discover system speech service on Android 11+ without adding any permission.
manifest=Path('app/src/main/AndroidManifest.xml')
m=manifest.read_text()
if 'android.speech.RecognitionService' not in m:
    intent='<intent><action android:name="android.speech.RecognitionService" /></intent>'
    if '</queries>' in m:m=m.replace('</queries>',intent+'</queries>',1)
    else:m=re.sub(r'(<application\b)',lambda x:'<queries>'+intent+'</queries>\n    '+x.group(1),m,count=1)
manifest.write_text(m)
t=g.read_text()
assert t.count('versionName = "1.2.207"')==1
g.write_text(t.replace('versionName = "1.2.207"','versionName = "1.2.208"'))
print('V147: opt-in call-chat voice typing with independent mute, four-second silence and Android speech bridge',flush=True)



# V148: approved video Call Chat overlay only. Keep video, call media,
# negotiation, ordinary chat and permanent APK signing unchanged.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
a=s.index('function renderMessages(follow=true){const oldTop=messages.scrollTop;updateChatVisibility();')
b=s.index('function setCallMode(on)',a)
s=s[:a]+s[a:b].replace('function renderMessages(','function v148OldRender(',1)+r'''
function v148Video(){return activeChatCall()&&activeCall?.callType==='video';}
function v148Receipt(m,state){
 const ch=channel,owner=uid();if(!ch||!remoteReady||!owner||channelPeer!==activeCall?.id)return;
 void ch.send({type:'broadcast',event:'receipt-v148',payload:{sender:owner,id:m.id,state}}).then(result=>{
  if(result==='ok'&&state==='read')m.receiptSent=true;
 }).catch(()=>{});
}
function v148Direction(t){for(const c of t){if(/\p{L}/u.test(c))return /[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff]/u.test(c)?'rtl':'ltr';}return 'ltr';}
function v148Seen(){
 if(!v148Video()||document.hidden||chat.hidden||overlay.classList.contains('hidden')||f1077Minimized||document.body.classList.contains('f1118SystemPip'))return;
 const rect=messages.getBoundingClientRect();
 if(rect.height<1)return;
 for(const b of messages.children){
  const m=received.find(x=>x.id===b.dataset.messageId),r=b.getBoundingClientRect();
  if(m&&!m.own&&r.height>0&&r.top>=rect.top-2&&r.bottom<=rect.bottom+2&&r.top>=0&&r.bottom<=innerHeight){
   if(!m.read){m.read=true;v148Receipt(m,'read');}
   const tick=b.querySelector('.v148Tick');if(tick){tick.textContent='✓✓';tick.classList.add('read');}
  }
 }
}
function renderMessages(follow=true){
 if(!v148Video()){v148OldRender(follow);return;}
 updateChatVisibility();messages.replaceChildren();
 const start=callMode?0:previewStart;
 const max=Math.max(65,Math.min(innerHeight*.38,(window.visualViewport?.height||innerHeight)*.38));
 messages.style.maxHeight=max+'px';
 for(const m of received.slice(start).slice(-40)){
  const full=expanded.has(m.id),dir=v148Direction(m.text),length=Array.from(m.text).length;
  const b=btn('',()=>{if(expanded.has(m.id))expanded.delete(m.id);else{expanded.clear();expanded.add(m.id);}renderMessages(false);});
  b.dataset.messageId=m.id;b.dir=dir;b.className='v148Message '+(m.own?'own':'other')+(full?' expanded':'');
  b.style.fontSize=(length<=35?28:length<=110?26:23)+'px';
  const body=make('span',m.text,'v148Body');body.dir=dir;
  const tick=make('span',m.read?'✓✓':m.delivered||!m.own?'✓✓':'✓','v148Tick');if(m.read)tick.classList.add('read');
  b.append(body,tick);messages.append(b);
  if(!full&&body.scrollHeight>body.clientHeight+2)b.append(make('small','Read more','v148More'));
  else if(full)b.append(make('small','Read less','v148More'));
 }
 if(expanded.size){
  const target=[...messages.children].find(b=>expanded.has(b.dataset.messageId));
  if(target){messages.replaceChildren(target);target.style.maxHeight=max+'px';}
 }else while(messages.children.length>1&&messages.scrollHeight>max+2)messages.firstElementChild.remove();
 const rows=[...messages.children];rows.forEach((row,i)=>{row.style.opacity=!expanded.size&&rows.length>=3&&i===0?'.7':!expanded.size&&rows.length>=5&&i===1?'.87':'1';});
 messages.scrollTop=expanded.size?0:messages.scrollHeight;requestAnimationFrame(v148Seen);
}
'''+s[b:]
rep("remoteTyping=false;clearTimeout(typingTimer);const follow=messages.scrollHeight-messages.scrollTop-messages.clientHeight<40;received.push({id:x.id,text:x.text});renderMessages(follow);",
    "remoteTyping=false;clearTimeout(typingTimer);const follow=messages.scrollHeight-messages.scrollTop-messages.clientHeight<40;const m={id:x.id,text:x.text,own:false,delivered:true,read:false};received.push(m);if(v148Video())v148Receipt(m,'delivered');renderMessages(follow);")
rep("}).on('broadcast',{event:'typing'},({payload:x})=>{if(!valid(x))return;remoteTyping",
    """}).on('broadcast',{event:'receipt-v148'},({payload:x})=>{
  if(!valid(x)||!v148Video()||typeof x.id!=='string'||!['delivered','read'].includes(x.state))return;
  const m=received.find(m=>m.own&&m.id===x.id);if(!m)return;
  m.delivered=true;if(x.state==='read')m.read=true;
  const tick=[...messages.children].find(b=>b.dataset.messageId===m.id)?.querySelector('.v148Tick');
  if(tick){tick.textContent='✓✓';tick.classList.toggle('read',!!m.read);}
 }).on('broadcast',{event:'typing'},({payload:x})=>{if(!valid(x))return;remoteTyping""")
rep("const focused=document.activeElement===input;sending=true;send.disabled=true;try{const result=await ch.send({type:'broadcast',event:'text',payload:{id:crypto.randomUUID(),sender:owner,text}});",
    """const focused=document.activeElement===input,msg={id:crypto.randomUUID(),text,own:true,delivered:false,read:false},video=v148Video();sending=true;send.disabled=true;
 if(video){received.push(msg);renderMessages();}
 try{const result=await ch.send({type:'broadcast',event:'text',payload:{id:msg.id,sender:owner,text}});""")
rep("clearTimeout(typingEnd);}}catch(e){warn(e.message||'Message not sent');}finally{if(channel===ch)",
    "clearTimeout(typingEnd);}}catch(e){if(video&&channel===ch&&!msg.delivered){received=received.filter(m=>m!==msg);renderMessages();}warn(e.message||'Message not sent');}finally{if(channel===ch)")
# Keep voice ON as a call-scoped user preference, independent of a transient
# recognition session. Actual capture still pauses for hidden/locked chat.
rep("let v147Session=null,v147Starting=false;",
    """let v147Session=null,v147Starting=false,v148Wanted=false,v148Owner='',v148Call='',v148RetryAt=0,v148Failures=0,v148DraftBlocked=false,v148LastStatus='';
function v148Recover(reason,keep=true){
 const x=v147Session;
 v147Stop(reason,keep);
 if(v148Wanted){v148Failures++;v148RetryAt=Date.now()+Math.min(10000,500*Math.pow(2,Math.min(4,v148Failures)));v148DraftBlocked=!!(keep&&input.value.trim());v148LastStatus=reason;v147Paint();}
}
function v148Toggle(){
 if(v148Wanted){v148Wanted=false;v148DraftBlocked=false;v147Stop('Voice typing OFF',true);return;}
 if(!v147Visible())return;
 v148Wanted=true;v148Owner=uid();v148Call=activeCall.id;v148RetryAt=0;v148Failures=0;v148DraftBlocked=false;v148LastStatus='';v147Paint();void v147Start();
}""")
rep("v147Voice.disabled=!v147Visible()||!remoteReady||v147Starting;\n v147Voice.textContent=v147Session?'Voice Typing ON':'Voice Typing OFF';v147Voice.classList.toggle('on',!!v147Session);v147Voice.setAttribute('aria-pressed',String(!!v147Session));\n v147Lang.disabled=!!v147Session||v147Starting;",
    """v147Voice.disabled=!v147Visible()&&!v148Wanted;
 v147Voice.textContent=v148Wanted?'Voice Typing ON':'Voice Typing OFF';v147Voice.classList.toggle('on',v148Wanted);v147Voice.setAttribute('aria-pressed',String(v148Wanted));
 v147Lang.disabled=false;v147Audio.textContent=on?'Audio ON':'Audio OFF';
 if(v148Wanted&&!v147Session){v147Status.hidden=false;v147Status.textContent=v148DraftBlocked?'Voice ON · review or send draft':!v147Visible()?'Voice ON · paused':v148LastStatus?'Voice ON · '+v148LastStatus:'Voice ON · reconnecting…';}""")
a=s.index('function v147BeginPhrase(x){')
b=s.index("const strip=make('div');strip.id='f1093CallStrip';",a)
chunk=s[a:b].replace("v147Stop('","v148Recover('")
chunk=chunk.replace("if(v147Session===x)v148Recover('',false);","if(v147Session===x)v147Stop('',true);")
chunk=chunk.replace("v147ResetPhrase(x);v147Show(x,'Listening · 4 seconds to send');","v147ResetPhrase(x);v148Failures=0;v148LastStatus='';v147Show(x,'Listening · 4 seconds to send');")
chunk=chunk.replace("if(v147Starting||v147Session||!v147Visible()||!remoteReady)return;","if(v147Starting||v147Session||!v148Wanted||!v147Visible()||!remoteReady)return;")
chunk=chunk.replace("if(!v147Visible()||activeCall?.id!==callId||uid()!==owner||localStream!==source)","if(!v148Wanted||!v147Visible()||activeCall?.id!==callId||uid()!==owner||localStream!==source)")
chunk=chunk.replace("v147Status.textContent='Voice typing needs Android 13+ and a compatible speech service.';return;","v148LastStatus='compatible Android speech service required';v148RetryAt=Date.now()+12000;v147Status.textContent='Voice ON · '+v148LastStatus;return;")
# No-match/timeout without any text simply rearms; unconfirmed text stays
# in the draft, never silently sent as a successful recognition.
chunk=chunk.replace("v148Recover('Speech recognition paused ('+String(event.text||'unavailable')+'). Draft retained.');return;",
 "v148Recover(v147Draft(x)?'Review speech draft':'Listening again…');return;")
c=chunk.index('v147Voice.onclick=')
chunk=chunk[:c]+r'''
v147Voice.onclick=v148Toggle;
const v147OriginalSubmit=form.onsubmit;
form.onsubmit=async e=>{
 if(v147Session&&!v147Session.sending)v147Stop('',true);
 await v147OriginalSubmit(e);
 if(v148Wanted&&!input.value.trim()){v148DraftBlocked=false;v148RetryAt=Date.now()+250;v148LastStatus='';}
};
send.addEventListener('click',()=>{if(v147Session&&!v147Session.sending)v147Stop('',true);});
const v147Refresh=()=>{
 if(v148Wanted&&(activeCall?.id!==v148Call||uid()!==v148Owner)){v148Wanted=false;v148DraftBlocked=false;v147Stop('',false);}
 if(v147Session&&!v147Live(v147Session))v147Stop('',true);
 if(v148Wanted&&!v147Session&&!v147Starting&&v147Visible()&&remoteReady&&Date.now()>=v148RetryAt){
  if(!input.value.trim())v148DraftBlocked=false;
  if(!v148DraftBlocked&&!input.value.trim()){v148RetryAt=Date.now()+1500;void v147Start();}
 }
 v147Paint();v148HeaderSync();
};
new MutationObserver(()=>{if(overlay.classList.contains('v148VideoChat')&&overlay.classList.contains('f1086Clean'))overlay.classList.remove('f1086Clean');}).observe(overlay,{attributes:true,attributeFilter:['class']});
setInterval(v147Refresh,250);
document.addEventListener('visibilitychange',v147Refresh);
window.addEventListener('pagehide',()=>v147Stop('',false));
'''
s=s[:a]+chunk+s[b:]
# Compact custom language popup, no native Android selection modal.
rep("v147Voice.title='Uses your phone speech recognition service; audio may be processed by that service.';v147Bar.append(v147Audio,v147Voice,v147Lang,v147Status);chat.insertBefore(v147Bar,form);",
    """v147Voice.title='Uses your phone speech recognition service; audio may be processed by that service.';
v147Lang.hidden=true;
const v148LangBox=make('div');v148LangBox.id='v148LangBox';
const v148LangBtn=make('button','Roman Urdu ▾');v148LangBtn.type='button';v148LangBtn.id='v148LangBtn';v148LangBtn.setAttribute('aria-expanded','false');
const v148Menu=make('div');v148Menu.id='v148LangMenu';v148Menu.hidden=true;
function v148CloseMenu(){v148Menu.hidden=true;v148LangBtn.setAttribute('aria-expanded','false');}
v148LangBtn.onclick=()=>{v148Menu.hidden=!v148Menu.hidden;v148LangBtn.setAttribute('aria-expanded',String(!v148Menu.hidden));};
for(const option of v147Lang.options){
 const b=make('button',option.textContent);b.type='button';b.onclick=()=>{
  if(v147Session)v147Stop('',true);
  v147Lang.value=option.value;v148LangBtn.textContent=option.textContent+' ▾';v148CloseMenu();input.dir=option.value==='ur-PK'?'rtl':'auto';
  v148DraftBlocked=!!input.value.trim();v148RetryAt=0;v148LastStatus='';
  for(const item of v148Menu.children)item.setAttribute('aria-pressed',String(item===b));
 };b.setAttribute('aria-pressed',String(option.value===v147Lang.value));v148Menu.append(b);
}
document.addEventListener('pointerdown',e=>{if(!v148LangBox.contains(e.target))v148CloseMenu();},true);
v148LangBox.append(v148LangBtn,v148Menu,v147Lang);
v147Bar.append(v147Voice,v148LangBox,v147Status);chat.insertBefore(v147Bar,form);
actions.replaceChildren(end,hide,v147Audio);end.textContent='End Call';input.dir='auto';
const v148Header=make('div');v148Header.id='v148CallHeader';v148Header.hidden=true;
const v148Phase=make('span'),v148Time=make('span'),v148Identity=make('span'),v148Add=make('button','+ Add Call');
v148Phase.id='v148Phase';v148Time.id='v148Time';v148Identity.id='v148Identity';v148Add.type='button';v148Add.id='v148Add';
v148Add.onclick=()=>$('f1081DirectAdd')?.click();
v148Header.append(v148Phase,v148Time,v148Identity,v148Add);card.append(v148Header);
function v148HeaderSync(){
 const show=callMode&&v148Video()&&!f1077Minimized&&!overlay.classList.contains('hidden')&&!window.f1081Conference?.state&&!window.v144HasSecond?.();
 v148Header.hidden=!show;overlay.classList.toggle('v148VideoChat',!!show);
 if(!show)return;
 overlay.classList.remove('f1086Clean');
 const phase=$('callSubheading')?.textContent||'Connecting…';
 if(v148Phase.textContent!==phase)v148Phase.textContent=phase;
 v148Phase.classList.toggle('connected',/^connected$/i.test(phase.trim()));
 const time=$('f1055Timer')?.textContent||'00:00';if(v148Time.textContent!==time)v148Time.textContent=time;
 const identity=($('f1039CallIdentity')?.textContent||$('callHeading')?.textContent||'').trim().replace(/\\s*\\n\\s*/g,' · ');
 if(v148Identity.textContent!==identity)v148Identity.textContent=identity;
 v148Identity.title=identity;v148Add.disabled=!!$('f1081DirectAdd')?.hidden;
}""")
rep("function setCallMode(on){if(!on&&typeof v147Session!=='undefined'&&v147Session)v147Stop('',false);",
    "function setCallMode(on){if(!on&&typeof v147Session!=='undefined'&&v147Session)v147Stop('',true);")
rep("function clearChat(){stopBell();remoteTyping=false;setCallMode(false);",
    "function clearChat(){stopBell();remoteTyping=false;v148Wanted=false;v148DraftBlocked=false;setCallMode(false);")
# Fit to available height when the keyboard opens, without a fixed message
# count and without changing the live video's dimensions.
rep("window.addEventListener('pagehide',()=>v147Stop('',false));",
    """window.addEventListener('pagehide',()=>v147Stop('',false));
window.visualViewport?.addEventListener('resize',()=>{if(callMode&&v148Video())renderMessages();});
messages.addEventListener('scroll',()=>requestAnimationFrame(v148Seen));""")
s+=r'''
<style id="v148PrivateCallChat">
#callOverlay.v148VideoChat #callHeading,#callOverlay.v148VideoChat #callSubheading,#callOverlay.v148VideoChat #f1039CallIdentity,#callOverlay.v148VideoChat #f1055Timer,#callOverlay.v148VideoChat #f1053CallAvatar,#callOverlay.v148VideoChat #f1081DirectAdd{display:none!important}
#callOverlay.v148VideoChat.f1086Clean #f1055Timer{display:none!important}
#callOverlay.v148VideoChat #v148CallHeader:not([hidden]){position:absolute;top:max(8px,env(safe-area-inset-top));left:8px;right:8px;z-index:130;display:flex!important;align-items:center;gap:5px;box-sizing:border-box;padding:6px;border-radius:9px;background:#14262de0;direction:ltr;white-space:nowrap;color:white;font-size:11px;font-weight:700}
#v148Phase.connected{color:#39ff86}
#v148Time{font-variant-numeric:tabular-nums;flex:none}
#v148Identity{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;text-align:right}
#v148Add{flex:none;font-size:10px;padding:5px 6px;min-height:26px;border-radius:6px;color:white;background:#304950;border:0}
#v148CallHeader[hidden]{display:none!important}
#callOverlay.v148VideoChat.f1086Clean .call-card>#f1093CallChat:not([hidden]){display:grid!important}
#callOverlay.v148VideoChat #f1093CallChat{bottom:max(8px,env(safe-area-inset-bottom));gap:5px;background:transparent!important}
#f1093CallMessages:has(.v148Message){width:100%;overflow-y:auto;overflow-x:hidden;align-items:stretch;gap:4px;max-height:38dvh;mask-image:linear-gradient(to bottom,#000b 0,#000 12%,#000 100%)}
#f1093CallMessages button.v148Message{flex-shrink:0;max-width:95%;width:fit-content;min-width:0;background:transparent!important;box-shadow:none!important;border:0!important;padding:3px 5px;line-height:1.25;font-weight:800!important;white-space:normal;text-shadow:0 1px 3px #000,1px 0 2px #000,-1px 0 2px #000,0 -1px 2px #000;word-break:normal;overflow-wrap:anywhere;color:#fff!important}
#f1093CallMessages button.v148Message.own{color:#ffadc5!important}
#f1093CallMessages button.v148Message[dir=ltr]{direction:ltr!important;text-align:left!important;align-self:flex-start}
#f1093CallMessages button.v148Message[dir=rtl]{direction:rtl!important;text-align:right!important;align-self:flex-end}
#f1093CallMessages .v148Body{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;white-space:pre-wrap;unicode-bidi:plaintext;overflow-wrap:anywhere}
#f1093CallMessages button.v148Message.expanded{font-size:23px!important;width:95%;max-height:38dvh;overflow:auto;background:#10212de8!important}
#f1093CallMessages button.v148Message.expanded.own{color:#ffadc5!important}
#f1093CallMessages .v148Message.expanded .v148Body{display:block;-webkit-line-clamp:unset;overflow:visible}
#f1093CallMessages .v148Tick{font-size:12px;color:#d5dde0;display:inline-block;direction:ltr;vertical-align:middle;margin-inline-start:4px;text-shadow:0 1px 3px #000}
#f1093CallMessages .v148Tick.read{color:#39ff86}
#f1093CallMessages .v148More{color:#e4eff3;font-size:12px;display:inline-block;margin-inline-start:5px}
#v147CallVoiceBar{grid-template-columns:minmax(0,1fr) minmax(0,1fr);padding:4px;gap:5px;background:#192b33e8}
#v147VoiceStatus{color:#83ffb5}
#v148LangBox{position:relative;min-width:0}
#v148LangBtn{width:100%;text-align:center;background:#30434c!important}
#v148LangMenu{position:absolute;bottom:calc(100% + 5px);left:0;right:0;z-index:150;display:grid;background:#293e47;border:1px solid #70848c;border-radius:9px;padding:4px;box-shadow:0 4px 18px #0008}
#v148LangMenu button{border:0!important;min-height:35px!important;text-align:left;background:transparent!important}
#v148LangMenu button[aria-pressed=true]{background:#176044!important}
#v148LangMenu[hidden],#v147CallLanguage[hidden]{display:none!important}
#f1100CallChatActions{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px!important}
#f1100CallChatActions[hidden]{display:none!important}
#f1100CallChatActions button{width:100%;min-width:0;padding:8px 3px!important;font-size:12px!important;min-height:36px;border-radius:18px;color:white;font-weight:700;border:0}
#f1093ChatEnd{background:#d52c43!important}
#f1100HideCallChat{background:#263940!important}
#v147CallAudio{background:#146044!important}
#v147CallAudio.off{background:#84313d!important}
#f1093CallForm input{unicode-bidi:plaintext}
</style>
'''
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v148Receipt' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.208"')==1
g.write_text(t.replace('versionName = "1.2.208"','versionName = "1.2.209"'))
print('V148: approved call-chat overlay, real read receipts and persistent voice toggle',flush=True)


# V156: exact 1.2.209 baseline. Only bounded login/session and pending
# call checks, plus automatic in-call video acknowledgement. Preserve
# all authorization, existing media controls, UI and signing.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
rep("if(method!=='GET'||!url.startsWith(SUPABASE_URL+'/rest/v1/'))return fetch(input,init);",
    "if(!(method==='GET'&&url.startsWith(SUPABASE_URL+'/rest/v1/'))&&!url.startsWith(SUPABASE_URL+'/auth/v1/token'))return fetch(input,init);")
rep("  setAuthMode('login');\n  const {data,error}=await sb.auth.getSession();",
    "  setAuthMode('login');\n  const {data,error}=await v19Deadline(sb.auth.getSession(),18000,'Session connection timed out');")
rep("const {data:ready,error:registrationError}=await sb.rpc('lumza_fix71_ready');",
    "const {data:ready,error:registrationError}=await v19Deadline(sb.rpc('lumza_fix71_ready').abortSignal(AbortSignal.timeout(10000)),11500,'Registration check timed out');")
rep("const {data,error}=await sb.rpc('lumza_v113_login_hint',{p_username:value});",
    "const {data,error}=await v19Deadline(sb.rpc('lumza_v113_login_hint',{p_username:value}).abortSignal(AbortSignal.timeout(5500)),6500,'Login lookup timed out');")
rep("  const d=await lookup(name);if(user.value.trim()!==name||authMode!=='login')return;present(d);",
    r"  let d=hint; if(!d){try{d=await lookup(name);}catch(e){if(!v29Transient(e)||!(/^[a-z0-9]+@gmail\.com$/.test(normalize(gmail.value))))throw e;d={kind:'gmail'};}}if(user.value.trim()!==name||authMode!=='login')return;present(d);")
rep("  const check=await sb.rpc('lumza_v113_verify_login_identifier',{p_username:name});\n  if(check.error||check.data!==true)throw Error('Username or assigned number does not match this account.');",
    "  const check=await v19Deadline(sb.rpc('lumza_v113_verify_login_identifier',{p_username:name}).abortSignal(AbortSignal.timeout(10000)),11500,'Username verification timed out');\n  if(check.error)throw check.error;if(check.data!==true)throw Error('Username or assigned number does not match this account.');")
rep("  if(err||!data?.user)throw Error('Sign in failed. Check your username, Gmail (if registered) and password.');",
    "  if(err&&v29Transient(err))throw Error('Login connection timed out. Please retry.');if(err||!data?.user)throw Error('Sign in failed. Check your username, Gmail (if registered) and password.');")
rep("if(authId&&me?.id!==authId)await sb.auth.signOut({scope:'local'}).catch(()=>{});fail(e.message||'Sign in failed.');",
    "if(authId&&me?.id!==authId)await v19Deadline(sb.auth.signOut({scope:'local'}),12000,'Sign out timed out').catch(()=>{});fail(e.message||'Sign in failed.');")
rep("try{return await f1009CanContact(recipient);}catch(e)",
    "try{return await v19Deadline(f1009CanContact(recipient),9500,'Contact check timed out');}catch(e)")
rep("async function v29ReadCall(id){return await sb.from('lumza_calls').select('id,status,caller_id,callee_id,conversation_id,call_type,answer,created_at').eq('id',id).maybeSingle().abortSignal(AbortSignal.timeout(4500));}",
    "async function v29ReadCall(id){return await v19Deadline(sb.from('lumza_calls').select('id,status,caller_id,callee_id,conversation_id,call_type,answer,created_at').eq('id',id).maybeSingle().abortSignal(AbortSignal.timeout(4500)),6000,'Call lookup timed out');}")
rep("const r=await sb.from('lumza_calls').insert(row).select('id,status,caller_id,callee_id,conversation_id,call_type,answer,created_at').single().abortSignal(AbortSignal.timeout(i?14000:10000));",
    "const r=await v19Deadline(sb.from('lumza_calls').insert(row).select('id,status,caller_id,callee_id,conversation_id,call_type,answer,created_at').single().abortSignal(AbortSignal.timeout(i?14000:10000)),i?15500:11500,'Call request timed out');")
rep("const {data,error}=await callTask;\n  const latest=candidate?data:data?.[0];",
    "const {data,error}=await v19Deadline(callTask,6000,'Incoming call lookup timed out');\n  const latest=candidate?data:data?.[0];")
rep("await (prefTask||prefQuery());",
    "await v19Deadline(prefTask||prefQuery(),6000,'Incoming call preference timed out');")
rep("f1012PollBusy=true;\n try{","const pollTicket={};f1012PollBusy=pollTicket;\n try{")
rep("finally{f1012PollBusy=false;}","finally{if(f1012PollBusy===pollTicket)f1012PollBusy=false;}")
rep("const {data:call,error}=await sb.from('lumza_calls').select('id,status,answer,created_at').eq('id',id).maybeSingle().abortSignal(AbortSignal.timeout(5000));",
    "const {data:call,error}=await v19Deadline(sb.from('lumza_calls').select('id,status,answer,created_at').eq('id',id).maybeSingle().abortSignal(AbortSignal.timeout(5000)),6500,'Call reconciliation timed out');")
rep("const {data:signals,error:signalError}=await signalTask;",
    "const {data:signals,error:signalError}=await v19Deadline(signalTask,6500,'Call signal lookup timed out');")
rep("f1012Poll=null;f1012AnswerTask=null;\n try{window.LUMZAAndroid?.stopCallRingtone?.();}",
    "f1012Poll=null;f1012AnswerTask=null;f1012PollBusy=false;\n try{window.LUMZAAndroid?.stopCallRingtone?.();}")
rep("f1077Cleanup();f1076Reset();f1073Cleanup();const caller=activeCall?.role==='caller';",
    "for(const fn of [f1077Cleanup,f1076Reset,f1073Cleanup])try{fn();}catch(e){console.warn('Optional call cleanup',e);}const caller=activeCall?.role==='caller';")
rep("const {data,error}=await sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:null}).abortSignal(AbortSignal.timeout(11000));",
    "const {data,error}=await v19Deadline(sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:x.uid,p_code:null}).abortSignal(AbortSignal.timeout(11000)),12500,'Message connection timed out');")
a=s.index("case 'video-request':{",s.index('async function f1073Signal(p)'))
b=s.index("case 'video-accept':",a)
old=s[a:b]
assert 'Video call request' in old and 'await v75StartBothVideo(call)' in old
new="""case 'video-request':{if(!f1073Sender()){await f1073Send('video-decline',p.token);return;}if(!f1073VideoReady){f1073ShowVideo();$('callOverlay').classList.remove('f1073Swap');$('f1073Video').hidden=true;const camera=$('f1055Camera'),on=!!localStream?.getVideoTracks().some(t=>t.readyState==='live'&&t.enabled);camera.textContent=on?'Camera off':'Camera on';camera.setAttribute('aria-pressed',String(!on));}await f1073Send('video-accept',p.token);break;}
"""
rep(old,new)
rep("f1073Status('Waiting for video acceptance…');","f1073Status('Starting video…');")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(k in raw for k in ('async function restoreLumzaSession','async function f1073Signal(p)','Login lookup timed out','Message connection timed out','const pollTicket={}')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.209"')==1
g.write_text(t.replace('versionName = "1.2.209"','versionName = "1.2.217"'))
print('V156: exact 1.2.209 base with bounded login and call checks, automatic video acknowledgement',flush=True)



# V157: full-page forwarding and Android share recipient selection only.
# Retain normal send pipeline, privacy checks, local cache rules and signing.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# A forwarded text must never be interpreted as a message unlock code.
rep("if(ctx&&state==='enabled'&&!opened){\n  if(busy)return false;",
    """if(ctx&&state==='enabled'&&!opened){
  if(window.v157Sending?.owner===me?.id&&window.v157Sending?.cid===activeConversation){feedback='Unlock this chat before forwarding.';paint();return false;}
  if(busy)return false;""")
a=s.index('<script id="v126-full-page-share">')
b=s.index('</script>',a)+len('</script>')
original=s[a:b]
assert original.count('window.v89CheckNativeShare')==1
v157_js=r"""
(()=>{
 const bridge=window.LUMZAAndroid,input=$('messageInput');
 let job=null,seen='',working=false;
 const el=(tag,text,cls)=>{const e=document.createElement(tag);if(text!=null)e.textContent=text;if(cls)e.className=cls;return e;};
 const btn=(label,fn,cls)=>{const b=el('button',label,cls);b.type='button';b.onclick=fn;return b;};
 const draftBusy=()=>!!selectedMedia||!!input.value.trim()||!!v34CurrentReply(activeConversation,me?.id)||$('f50photo')?.hidden===false;
 const scope=j=>job===j&&me?.id===j.owner&&!activeCall&&!window.v46Hidden?.()&&window.f1157PrivacyKnown?.()!==false;
 const toast=t=>{try{f1013Toast(t);}catch(_){}};
 function nativeClear(j){if(j.native)try{bridge?.f1092ClearShare(j.owner,j.native.token);}catch(_){}}
 function discard(j,clear=true){if(job!==j)return;job=null;working=false;j.files.clear();if(clear)nativeClear(j);if(j.page.open)j.page.close();j.page.remove();}
 function allowed(t,owner){
  if(!owner||owner!==me?.id||window.f1157PrivacyKnown?.()===false)return false;
  const cid=t.group?.id||chatOrderCache.byPeer[t.user.user_id],pref=chatOrderCache.preferences?.[cid];
  if(pref?.is_locked||pref?.is_archived)return false;
  if(t.group)return !chatDeleted(cid)&&!window.f76IsHidden?.(null,t.group);
  const uid=t.user.user_id;
  if(!f55Uuid(uid)||uid===owner||window.f76IsHidden?.(t.user,null)||f1058Blocked(uid,cid))return false;
  try{if(JSON.parse(localStorage.getItem(localKey('locked_chats'))||'[]').includes(uid))return false;}catch(_){return false;}
  return true;
 }
 function contacts(j){
  const list=[];
  for(const u of cachedDirectory||[]){const t={key:'u:'+u.user_id,user:u,group:null};if(allowed(t,j.owner)){const x=f1039Identity(u);t.name=x.name||publicLabel(u);t.number=x.number||'';list.push(t);}}
  for(const g of Object.values(chatOrderCache.byConversation||{})){if(g.conversation_type!=='group'||!f55Uuid(g.id))continue;const t={key:'g:'+g.id,user:{user_id:'group:'+g.id,group:true,group_name:g.group_name},group:g,name:g.group_name||'LUMZA Group',number:''};if(allowed(t,j.owner))list.push(t);}
  return list.sort((a,b)=>a.name.localeCompare(b.name));
 }
 function paint(j){
  if(!scope(j)||working)return;
  const all=contacts(j),query=j.search.value.trim().toLowerCase(),available=new Set(all.map(t=>t.key));
  for(const key of j.chosen.keys())if(!available.has(key))j.chosen.delete(key);
  j.list.replaceChildren();
  for(const t of all){
   if(query&&!((t.name+' '+t.number).toLowerCase().includes(query)))continue;
   const picked=j.chosen.has(t.key),b=btn('',()=>{
    if(!scope(j)||working)return;
    if(j.chosen.has(t.key))j.chosen.delete(t.key);else if(j.chosen.size<10)j.chosen.set(t.key,t);else{toast('Select up to 10 chats.');return;}
    paint(j);
   },'v157Contact');
   b.setAttribute('aria-pressed',String(picked));const avatar=el('span',t.group?'G':Array.from(t.name||'?')[0]?.toUpperCase(),'v157Avatar');
   const label=el('span',null,'v157Identity');label.append(el('strong',t.name));if(t.number)label.append(el('small',t.number));
   b.append(avatar,label,el('span',picked?'✓':'','v157Check'+(picked?' on':'')));j.list.append(b);
  }
  if(!j.list.children.length)j.list.append(el('p','No available chats.','v157Empty'));
  j.count.textContent=j.chosen.size+' selected · '+j.items.length+' item(s)';
  j.send.disabled=!j.chosen.size;
 }
 function sourceAllowed(j,m){
  return !!(m&&f55Uuid(m.id)&&m.conversation_id===j.source&&!m.deleted_for_everyone&&!m.v34_timer_notice&&!m.expires_at&&!f1013Hidden(m,j.owner)&&f1121Eligible(j.source,j.owner)&&!window.v57SpecialNoPreview?.(j.source,j.owner)&&(!m.media_url||v31Allowed(j.owner,m)));
 }
 async function boundedBlob(response,limit){
  if(!response.ok||Number(response.headers.get('content-length'))>limit)throw Error('Attachment unavailable or too large.');
  if(!response.body?.getReader){const b=await response.blob();if(!b.size||b.size>limit)throw Error('Attachment unavailable or too large.');return b;}
  const reader=response.body.getReader();let size=0;const parts=[];
  try{for(;;){const {done,value}=await reader.read();if(done)break;size+=value.byteLength;if(size>limit){await reader.cancel();throw Error('Attachment too large.');}parts.push(value);}}finally{reader.releaseLock();}
  if(!size)throw Error('Attachment empty.');return new Blob(parts);
 }
 async function prepare(j,item){
  if(!item.file&&!item.row?.media_url)return null;
  if(j.files.has(item.key))return j.files.get(item.key);
  if(!scope(j))throw Error('Account changed.');
  let blob,name,type;
  if(item.file){
   const f=item.file;if(f.size>50*1024*1024)throw Error('Shared files must be 50 MB or smaller.');
   const response=await fetch('/lumza-share/'+encodeURIComponent(j.native.token)+'/'+f.index,{cache:'no-store',signal:AbortSignal.timeout(120000)});
   blob=await boundedBlob(response,50*1024*1024);name=f.name;type=f.type;
  }else{
   const m=item.row;if(!sourceAllowed(j,m))throw Error('Original message is no longer available.');
   name=m.media_name||String(m.media_url).split('/').pop()||'Attachment';type=m.media_type||'application/octet-stream';
   const limit=f1090IsDocument({type})?50*1024*1024:100*1024*1024;
   blob=await v31Get(j.owner,m);
   if(!blob){
    const {data,error}=await v19Deadline(sb.storage.from('lumza-media').createSignedUrl(m.media_url,300),10000,'Attachment connection timed out.');
    if(error||!data?.signedUrl)throw Error('Original attachment unavailable.');
    blob=await boundedBlob(await fetch(data.signedUrl,{cache:'no-store',signal:AbortSignal.timeout(120000)}),limit);
   }
   if(!sourceAllowed(j,m)||!blob.size||blob.size>limit)throw Error('Original attachment unavailable.');
  }
  if(!scope(j))throw Error('Account changed.');
  const file=new File([blob],String(name||'Attachment'),{type:type||'application/octet-stream'});
  // Keep a bounded in-memory copy to avoid a second source download when
  // the same attachment is forwarded to more than one recipient.
  let used=0;for(const f of j.files.values())used+=f.size;
  if(used+file.size<=100*1024*1024)j.files.set(item.key,file);
  return file;
 }
 async function run(j){
  if(!scope(j)||working||!j.chosen.size)return;
  if(draftBusy()){toast('Send or clear the existing draft first.');return;}
  if(j.source&&(activeConversation!==j.source||!j.items.every(i=>sourceAllowed(j,i.row))||(!activeUser?.group&&!window.v132CodeKnownOff?.(j.source,j.owner)))){toast('Original chat is protected or unavailable.');return;}
  const targets=[...j.chosen.values()],items=j.items.slice(),note=j.note.value.trim();
  if(note)items.push({key:'note',text:note});
  working=true;j.send.disabled=j.back.disabled=j.search.disabled=j.note.disabled=true;
  let submitted=0,attempted=false;
  try{
   // Retrieve source files before leaving their chat when practical.
   for(const i of items){if(!scope(j))throw Error('Account changed.');if(i.file||i.row?.media_url){j.count.textContent='Preparing attachment…';await prepare(j,i);}}
   for(const t of targets){
    if(!scope(j)||!allowed(t,j.owner))throw Error('A selected chat is unavailable.');
    if(draftBusy())throw Error('An unsent draft is present.');
    if(!t.group&&!await v19Deadline(f1009CanContact(t.user.user_id),10000,'Contact check timed out.'))throw Error('A selected contact is unavailable.');
    if(!scope(j))throw Error('Account changed.');
    if(!chatHistoryOpen||activeUser?.user_id!==t.user.user_id||!activeConversation){
     j.count.textContent='Opening '+t.name+'…';await openChat(t.user,t.group);
    }
    if(!scope(j)||!chatHistoryOpen||activeUser?.user_id!==t.user.user_id||!activeConversation||(t.group&&activeConversation!==t.group.id))throw Error('Could not open selected chat.');
    const cid=activeConversation;
    for(const i of items){
     if(!scope(j)||activeConversation!==cid||activeUser?.user_id!==t.user.user_id||draftBusy())throw Error('Chat changed or draft is occupied.');
     if(i.row&&!sourceAllowed(j,i.row))throw Error('Original message is no longer available.');
     j.count.textContent='Sending '+(submitted+1)+' / '+(targets.length*items.length)+'…';
     const file=await prepare(j,i);
     if(!scope(j)||activeConversation!==cid||activeUser?.user_id!==t.user.user_id||draftBusy())throw Error('Chat changed or draft is occupied.');
     if(file){selectMedia(file);if(!selectedMedia)throw Error('Attachment could not be prepared.');}
     input.value=i.text||'';input.dispatchEvent(new Event('input',{bubbles:true}));
     if(!file&&!input.value.trim())throw Error('Empty message.');
     attempted=true;window.v157Sending={owner:j.owner,cid};
     let result;
     try{result=await sendMessage();}finally{window.v157Sending=null;}
     if(result!==true)throw Error('Send not confirmed. Check the open chat before retrying.');
     ++submitted;
    }
   }
   if(scope(j)){discard(j);toast(submitted+' message(s) submitted. Check chat ticks for delivery.');}
   else discard(j,false);
  }catch(e){
   if(job!==j)return;
   if(attempted||submitted||draftBusy()){
    discard(j,!!j.native);toast(submitted+' submitted. '+(e.message||'Forward stopped.')+' Remaining items were not sent.');
   }else if(scope(j)){working=false;j.back.disabled=j.search.disabled=j.note.disabled=false;j.send.disabled=!j.chosen.size;j.count.textContent=e.message||'Could not prepare share.';}
   else discard(j,false);
  }finally{window.v157Sending=null;if(job===j)working=false;}
 }
 function open(j){
  if(job||!me?.id||activeCall||document.hidden||window.v46Hidden?.()||window.f1157PrivacyKnown?.()===false||document.querySelector('dialog[open]'))return false;
  j.owner=me.id;j.chosen=new Map();j.files=new Map();
  const d=el('dialog',null,'v157Page');j.page=d;
  const head=el('header',null,'v157Head');j.back=btn('‹',()=>{if(!working)discard(j);},'v157Back');j.back.setAttribute('aria-label','Back');
  head.append(j.back,el('strong',j.native?'Share to':'Forward to'));
  j.search=el('input');j.search.placeholder='Search name or number';j.search.type='search';j.search.className='v157Search';j.search.oninput=()=>paint(j);
  j.count=el('div',null,'v157Count');j.list=el('div',null,'v157List');const footer=el('footer',null,'v157Footer');j.note=el('input');j.note.placeholder='Add a message…';j.note.maxLength=4000;j.send=btn('➤',()=>void run(j),'v157Send');j.send.setAttribute('aria-label','Send to selected chats');j.send.disabled=true;
  footer.append(j.note,j.send);d.append(head,j.search,j.count,j.list,footer);
  d.addEventListener('cancel',e=>{e.preventDefault();if(!working)discard(j);});
  d.addEventListener('close',()=>{if(job===j&&!working)discard(j);});
  document.body.append(d);job=j;input.blur();d.showModal();paint(j);
  void loadUsers().then(()=>{if(scope(j))paint(j);}).catch(()=>{});
  return true;
 }
 window.v157Forward=rows=>{
  if(!me?.id||!activeConversation||draftBusy()){toast('Send or clear your current draft first.');return false;}
  if(!Array.isArray(rows)||!rows.length||rows.length>20){toast('Select up to 20 messages.');return false;}
  const j={owner:me.id,source:activeConversation,items:[]};
  if(!rows.every(m=>sourceAllowed(j,m))||(!activeUser?.group&&!window.v132CodeKnownOff?.(j.source,j.owner))){toast('Deleted, disappearing or protected messages cannot be forwarded.');return false;}
  j.items=rows.slice().sort((a,b)=>String(a.created_at).localeCompare(String(b.created_at))).map(m=>({key:m.id,row:{...m},text:m.body||''}));
  return open(j);
 };
 function checkNative(){
  if(job||!bridge?.f1092ShareMeta||!me?.id||activeCall||document.hidden||document.querySelector('dialog[open]')||draftBusy()||window.v46Hidden?.()||window.f1157PrivacyKnown?.()===false)return;
  let share;try{const raw=bridge.f1092ShareMeta(me.id);if(raw)share=JSON.parse(raw);}catch(_){return;}
  if(!share?.token||share.token===seen||!Array.isArray(share.files))return;
  if(share.files.length>20){toast('Share up to 20 attachments at a time.');seen=share.token;try{bridge.f1092ClearShare(me.id,share.token);}catch(_){}return;}
  if(chatHistoryOpen){closeChat(false);if(chatHistoryOpen)return;}
  activateAppView('chatsView',false);hideChatActionMenu();
  const items=share.files.map((f,i)=>({key:'native-'+i,file:f,text:i===0?share.text||'':''}));
  if(!items.length&&share.text)items.push({key:'native-text',text:share.text});
  if(!items.length){seen=share.token;try{bridge.f1092ClearShare(me.id,share.token);}catch(_){}return;}
  if(open({native:share,items}))seen=share.token;
 }
 window.v89CheckNativeShare=()=>void checkNative();
 setInterval(()=>{if(job&&!scope(job)&&!working)discard(job,false);if(!job)checkNative();},500);
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)checkNative();});
})();
"""
# Replace old one-recipient/next-attachment UI, never append a second
# Android share handler. Full-page recipient selection is shared by both paths.
style=r"""<style id="v157ForwardStyle">
dialog.v157Page{position:fixed!important;inset:0!important;margin:0!important;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;padding:0!important;border:0!important;border-radius:0!important;box-sizing:border-box;background:var(--panel,#101d24);color:var(--text,#fff);overflow:hidden}
dialog.v157Page[open]{display:flex!important;flex-direction:column}
.v157Head{display:flex;align-items:center;gap:12px;padding:12px 14px;border-bottom:1px solid #66747c55;font-size:19px}
.v157Back{background:transparent;color:inherit;font-size:32px;border:0;min-width:40px;min-height:40px}
.v157Search{margin:10px 12px 5px;padding:12px;border:0;border-radius:22px;background:var(--panel2,#26353d);color:inherit;font-size:15px}
.v157Count{padding:8px 14px;color:#a9bfc7;font-size:13px;overflow-wrap:anywhere}
.v157List{flex:1;min-height:0;overflow:auto}
.v157Contact{display:flex;align-items:center;text-align:left;gap:12px;width:100%;padding:10px 14px;border:0;border-bottom:1px solid #66747c33;background:transparent;color:inherit;min-height:62px}
.v157Avatar{width:42px;height:42px;border-radius:50%;background:#344750;color:#f1f5f5;display:grid;place-items:center;font-weight:700;flex:none}
.v157Identity{display:flex;flex:1;min-width:0;flex-direction:column;overflow-wrap:anywhere;font-size:15px}
.v157Identity small{font-size:12px;color:#a9bfc7}
.v157Check{height:24px;width:24px;border:2px solid #798e96;border-radius:50%;display:grid;place-items:center;flex:none}
.v157Check.on{background:#20bf65;border-color:#20bf65;color:#fff;font-weight:800}
.v157Empty{padding:16px}
.v157Footer{display:flex;gap:10px;align-items:center;padding:10px 12px max(10px,env(safe-area-inset-bottom));border-top:1px solid #66747c55}
.v157Footer input{flex:1;min-width:0;background:var(--panel2,#26353d);color:inherit;border:0;border-radius:22px;padding:12px;font-size:15px}
.v157Send{width:48px;height:48px;flex:none;border:0;border-radius:50%;background:#20bf65;color:white;font-size:25px}
.v157Send:disabled{opacity:.45}
</style>"""
s=s[:a]+style+'\n<script id="v157-full-page-share">'+v157_js+'</script>'+s[b:]
assert s.count('window.v89CheckNativeShare=')==1
assert 'v126ShareQueue' not in s
subprocess.run(['node','--check'],input=v157_js.encode(),check=True)
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'window.v157Forward' in raw or 'window.v157Sending' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.217"')==1
g.write_text(t.replace('versionName = "1.2.217"','versionName = "1.2.218"'))
print('V157: full-page multi-recipient share and forwarding; existing send pipeline and private media rules retained',flush=True)



# V158: replace the old message-selection toolbar, not the messaging
# transport. Match the latest approved WhatsApp screenshot: physical left Back,
# count, then right-side action icons and contextual overflow menu.
p=Path('app/src/main/assets/index.html')
s=p.read_text()
a=s.index(' function draw(){if(!picks.size){clear();return}if(!bar){')
b=s.index('\n window.f1072Select=',a)
old=s[a:b]
assert "picks.size+' selected'" in old and "button('Reply'" in old
new=r"""
 let v158Menu=null,v158Work=false;
 const v158Icons={
 back:'<path d="m11 4-8 8 8 8M3 12h18"/>',
 reply:'<path d="m9 5-6 6 6 6M3 11h11a7 7 0 0 1 7 7"/>',
 star:'<path d="m12 3 2.7 5.5 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>',
 trash:'<path d="M3 6h18M8 6V3h8v3M5 6l1 15h12l1-15M10 10v7M14 10v7"/>',
 forward:'<path d="M2 20v-3a7 7 0 0 1 7-7h6m-6-5 6 5-6 5m8-10 5 5-5 5"/>',
 menu:'<circle cx="12" cy="5" r="1.6" fill="currentColor"/><circle cx="12" cy="12" r="1.6" fill="currentColor"/><circle cx="12" cy="19" r="1.6" fill="currentColor"/>'
 };
 const v158Rows=()=>[...picks.keys()].map(id=>v34Find(id)?.v34Row);
 const v158Current=()=>!!picks.size&&pickScope===scope()&&chatHistoryOpen&&!busy&&!v158Work;
 function v158HideMenu(){v158Menu?.remove();v158Menu=null;bar?.querySelector('[data-action=menu]')?.setAttribute('aria-expanded','false');}
 function v158Icon(name,label,fn,disabled=false){
  const b=button('',fn);b.className='v158Icon';b.dataset.action=name;b.title=label;b.setAttribute('aria-label',label);b.disabled=disabled;
  b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+v158Icons[name]+'</svg>';
  return b;
 }
 function v158Info(m){
  if(!v158Current()||!v34Available(m))return;
  const owner=me.id,cid=activeConversation,d=document.createElement('dialog');d.className='f1072dialog v158Info';const title=document.createElement('h3');title.textContent='Message info';const sent=document.createElement('p');sent.textContent='Sent: '+new Date(m.created_at).toLocaleString();const result=document.createElement('p');result.textContent='Checking delivery and read receipts…';d.append(title,sent,result,button('Close',()=>d.close()));d.addEventListener('close',()=>d.remove(),{once:true});document.body.append(d);d.showModal();
  void(async()=>{try{
   let query=sb.from('lumza_message_receipts_v1101').select('delivered_at,read_at').eq('message_id',m.id);
   if(m.sender_id!==owner)query=query.eq('recipient_id',owner);
   const {data,error}=await v19Deadline(query.abortSignal(AbortSignal.timeout(6500)),7500,'Receipt check timed out');
   if(!d.open||me?.id!==owner||activeConversation!==cid){if(d.open)d.close();return;}
   if(error)throw error;const rows=data||[];
   const delivered=rows.map(r=>r.delivered_at).filter(Boolean),read=rows.map(r=>r.read_at).filter(Boolean);
   result.replaceChildren();
   for(const [label,values] of [['Delivered',delivered],['Read',read]]){
    const p=document.createElement('p');
    p.textContent=label+': '+(values.length?(activeUser?.group?values.length+' receipt(s)':new Date(values.sort()[0]).toLocaleString()):'Not confirmed');
    result.append(p);
   }
  }catch(_){if(d.open)result.textContent='Receipt information unavailable. Try again.';}})();
 }
 function v158Star(){
  if(!v158Current())return;
  const rows=v158Rows().filter(m=>v34Available(m)),owner=me.id,cid=activeConversation;
  if(rows.length!==picks.size){f1013Toast('Some selected messages are unavailable.');return;}
  const stars=new Set(f1013State(owner,cid).stars||[]),all=rows.every(m=>stars.has(String(m.id)));
  for(const m of rows){const el=v34Find(m.id);if(el&&stars.has(String(m.id))===all)f1013Star(m,el);}
  clear();f1013Toast(all?'Messages unstarred':'Messages starred');
 }
 async function v158Pin(){
  if(!v158Current())return;const rows=v158Rows(),owner=me.id,cid=activeConversation;
  if(rows.length!==1||!v34Available(rows[0]))return;
  const m=rows[0];v158HideMenu();await v45TogglePin(m);if(me?.id===owner&&activeConversation===cid)clear();
 }
 function v158OpenMenu(){
  if(v158Menu){v158HideMenu();return;}
  if(!v158Current())return;
  const rows=v158Rows(),single=rows.length===1&&v34Available(rows[0]),valid=rows.every(m=>v34Available(m));
  v158Menu=document.createElement('div');v158Menu.className='v158Menu';v158Menu.setAttribute('role','menu');v158Menu.dir='ltr';
  const option=(label,fn,enabled=true)=>{const b=button(label,()=>{if(!v158Current())return;v158HideMenu();fn();});b.setAttribute('role','menuitem');b.disabled=!enabled;v158Menu.append(b);};
  if(single&&rows[0].sender_id===me.id)option('Info',()=>v158Info(rows[0]));
  if(valid)option('Share',()=>{if(window.v158Share?.(rows))clear();});
  if(single)option(v45IsPinned(rows[0].id)?'Unpin':'Pin',()=>void v158Pin());
  bar.append(v158Menu);bar.querySelector('[data-action=menu]')?.setAttribute('aria-expanded','true');
 }
 document.addEventListener('pointerdown',e=>{if(v158Menu&&!v158Menu.contains(e.target)&&!e.target.closest('[data-action=menu]'))v158HideMenu();},true);
 function draw(){
  if(!picks.size){clear();return;}
  if(!bar){q('chatMoreMenu')?.classList.add('hidden');bar=document.createElement('div');bar.id='v158Selection';bar.className='v158Selection';bar.dir='ltr';v93Panel.prepend(bar);v93Panel.classList.add('v158Selecting');}
  v158HideMenu();bar.replaceChildren();
  const rows=v158Rows(),single=rows.length===1&&v34Available(rows[0]),valid=rows.every(m=>v34Available(m));
  const actions=document.createElement('div');actions.className='v158Actions';
  if(single)actions.append(v158Icon('reply','Reply',()=>{if(!v158Current())return;const m=rows[0];clear();v34SetReply(m);}));
  const starred=valid&&rows.every(m=>(f1013State(me.id,activeConversation).stars||[]).includes(String(m.id)));
  const star=v158Icon('star',starred?'Unstar':'Star',v158Star,!valid);if(starred)star.classList.add('v158StarOn');actions.append(star);
  actions.append(v158Icon('trash','Delete',confirmDelete));
  actions.append(v158Icon('forward','Forward',()=>{if(v158Current()&&window.v157Forward?.(v158Rows()))clear();},!valid));
  if(valid||single){const more=v158Icon('menu','More options',v158OpenMenu);more.setAttribute('aria-expanded','false');actions.append(more);}
  const spacer=document.createElement('span');spacer.className='v158Spacer';const n=document.createElement('strong');n.className='v158Count';n.textContent=String(picks.size);
  bar.append(v158Icon('back','Cancel selection',clear),n,spacer,actions);v93Schedule();
 }
"""
s=s[:a]+new+s[b:]
rep("function clear(){picks.clear();bar?.remove();bar=null;","function clear(){v158HideMenu();v93Panel.classList.remove('v158Selecting');picks.clear();bar?.remove();bar=null;")
rep("const tick=document.createElement('span');tick.className='v93SelectTick '+(el.classList.contains('mine')?'v93Left':'v93Right');tick.textContent='✓';strip.append(tick);rows.append(strip);","rows.append(strip);")
rep("if(picks.size){clear();return true}if(v||starting)","if(picks.size){if(v158Menu){v158HideMenu();return true;}clear();return true}if(v||starting)")
# Delete the obsolete toolbar CSS and old red tick styling. The swipe and
# link guards reference the new selection bar, rather than a dead class.
s,n=re.subn(r'\.f1072select\{[^{}]*\}\.f1072select button\{[^{}]*\}', '',s)
assert n==1
s=s.replace(',.f1072select button','').replace('.f1072select button.v93Destructive,','')
s,n=re.subn(r'#activeChatPanel \.v93SelectTick(?:\.v93(?:Left|Right))?\{[^{}]*\}', '',s)
assert n==3
s=s.replace('f1072select','v158Selection')
# Remove the old 20-message/10-contact restriction for in-app forwarding;
# retain per-file limits, sequential sends and the existing privacy gates.
rep("if(j.chosen.has(t.key))j.chosen.delete(t.key);else if(j.chosen.size<10)j.chosen.set(t.key,t);else{toast('Select up to 10 chats.');return;}","if(j.chosen.has(t.key))j.chosen.delete(t.key);else j.chosen.set(t.key,t);")
rep("if(!Array.isArray(rows)||!rows.length||rows.length>20){toast('Select up to 20 messages.');return false;}","if(!Array.isArray(rows)||!rows.length)return false;")
# The source check deliberately does not loosen protected/disappearing
# message restrictions. An explicit external Share grants URI access only
# to the app chosen by the user, never makes a storage object public.
anchor=" window.v157Forward=rows=>{"
share=r"""
 let v158Exporting=false;
 function v158StageFile(owner,file,live){
  const key='v158-'+crypto.randomUUID(),name=file.name,bridge=window.LUMZAAndroid;
  let token='',finished=false;
  return (async()=>{
   try{
    if(!live())throw Error('Chat changed.');
    token=bridge.v128DocBegin(owner,key,name,file.size,false);
    if(!token)throw Error('Could not prepare shared attachment.');
    for(let off=0;off<file.size;off+=192*1024){
     if(!live())throw Error('Chat changed.');
     const bytes=new Uint8Array(await file.slice(off,off+192*1024).arrayBuffer());
     let raw='';for(let k=0;k<bytes.length;k+=8192)raw+=String.fromCharCode(...bytes.subarray(k,k+8192));
     if(!live()||!bridge.v128DocAppend(owner,token,btoa(raw)))throw Error('Could not prepare shared attachment.');
     await new Promise(r=>setTimeout(r,0));
    }
    if(!live()||!bridge.v128DocFinish(owner,token))throw Error('Could not finish shared attachment.');
    finished=true;return {key,name,type:file.type||'application/octet-stream'};
   }finally{if(token&&!finished)try{bridge.v128DocAbort(owner,token);}catch(_){}}
  })();
 }
 window.v158Share=rows=>{
  if(job||v158Exporting||!me?.id||!activeConversation||!Array.isArray(rows)||!rows.length||activeCall||document.hidden)return false;
  const j={owner:me.id,source:activeConversation,items:[],files:new Map()};
  if(!rows.every(m=>sourceAllowed(j,m))||(!activeUser?.group&&!window.v132CodeKnownOff?.(j.source,j.owner))){toast('Protected, disappearing or deleted messages cannot be shared.');return false;}
  if(!bridge?.v158ShareFiles){toast('Android sharing requires the updated app.');return false;}
  j.items=rows.slice().sort((a,b)=>String(a.created_at).localeCompare(String(b.created_at))).map(m=>({key:m.id,row:{...m},text:m.body||''}));
  const live=()=>scope(j)&&activeConversation===j.source&&!document.hidden&&j.items.every(i=>{const m=v34Find(i.row.id)?.v34Row;return sourceAllowed(j,m)&&m.media_url===i.row.media_url&&m.body===i.row.body;})&&(activeUser?.group||window.v132CodeKnownOff?.(j.source,j.owner));
  job=j;working=true;v158Exporting=true;
  void(async()=>{
   const staged=[];let handed=false,total=0;
   try{
    toast('Preparing '+j.items.length+' selected item(s)…');
    for(const item of j.items){
     if(!live())throw Error('Chat changed or message unavailable.');
     const file=await prepare(j,item);
     if(file){total+=file.size;if(total>250*1024*1024)throw Error('Share up to 250 MB at once.');staged.push(await v158StageFile(j.owner,file,live));}
    }
    if(!live())throw Error('Chat changed or message unavailable.');
    const text=j.items.map(i=>i.text).filter(t=>t&&t.trim()).join('\n\n');
    if(!staged.length&&!text)throw Error('No shareable content.');
    if(!bridge.v158ShareFiles(j.owner,JSON.stringify(staged),text))throw Error('Could not open Android share menu.');
    handed=true;
   }catch(e){toast(e.message||'Share unavailable.');}
   finally{
    if(!handed&&staged.length)try{bridge.v158DiscardShare(j.owner,JSON.stringify(staged));}catch(_){}
    j.files.clear();if(job===j)job=null;working=false;v158Exporting=false;
   }
  })();
  return true;
 };
"""
rep(anchor,share+anchor)
# Avoid a stale previous forward/selection toolbar or parallel export.
# Retain the existing full-screen contact picker and its validated send path.
style=r"""
<style id="v158SelectionStyle">
#activeChatPanel.v158Selecting>.chathead,#activeChatPanel.v158Selecting>#v36PremiumStrip,body.chat-mode #chatsView.chat-open #activeChatPanel.v158Selecting>.chathead,body.chat-mode #chatsView.chat-open #activeChatPanel.v158Selecting>#v36PremiumStrip{display:none!important}
body.chat-mode #chatsView.chat-open #activeChatPanel:not(.v158Selecting) #chatMoreMenu{width:min(236px,68vw)!important;max-height:calc(100dvh - 90px)!important;border-radius:8px!important;padding:5px 0!important}
body.chat-mode #chatsView.chat-open #activeChatPanel:not(.v158Selecting) #chatMoreMenu>button{min-height:46px!important;padding:10px 16px!important;font-size:15px!important;line-height:1.35!important;text-align:left!important}
#activeChatPanel>#v158Selection{display:flex!important;direction:ltr!important;flex-direction:row!important;align-items:center;justify-content:flex-start;position:relative;z-index:35;flex:0 0 56px;min-height:56px;max-height:56px;background:#161b20;color:#f5f7f8;padding:0 5px;box-sizing:border-box;gap:0;overflow:visible}
#v158Selection .v158Actions{display:flex;align-items:center;flex:0 0 auto;gap:0;direction:ltr}
#v158Selection .v158Icon{background:transparent!important;border:0!important;box-shadow:none!important;color:#f5f7f8!important;padding:0!important;min-width:0!important;width:clamp(31px,13vw,48px)!important;max-width:48px!important;height:48px;min-height:48px;display:grid!important;place-items:center;border-radius:0!important}
#v158Selection .v158Icon svg{width:23px;height:23px;display:block}
#v158Selection .v158Icon:disabled{opacity:.35}
#v158Selection .v158StarOn svg{fill:currentColor}
#v158Selection .v158Spacer{flex:1;min-width:0}
#v158Selection .v158Count{font-size:21px;font-weight:400;flex:0 0 36px;min-width:26px;text-align:center;font-variant-numeric:tabular-nums}
#v158Selection .v158Menu{position:absolute;right:4px;left:auto;top:100%;width:min(55vw,240px);min-width:min(200px,calc(100vw - 8px));box-sizing:border-box;background:#161b20;color:#f5f7f8;border:0;border-radius:0 0 8px 8px;box-shadow:0 5px 12px #0006;padding:5px 0;z-index:100;direction:ltr!important}
#v158Selection .v158Menu button{width:100%;display:block;min-height:54px;border:0!important;border-radius:0!important;background:transparent!important;color:inherit!important;font-size:16px!important;font-weight:400!important;text-align:left!important;padding:12px 16px!important;white-space:normal}
#v158Selection .v158Menu button:disabled{opacity:.35}
#activeChatPanel .v93SelectedRow{background:rgba(32,201,107,.25)!important}
.v158Info p{overflow-wrap:anywhere}
</style>
"""
s+=style
assert "Forward ➜" not in s and 'v93SelectTick' not in s and 'f1072select' not in s
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v158Icon' in raw or 'v158StageFile' in raw or 'v158Selection' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
# Native Android share uses existing authenticated, chunked temporary-file
# staging and existing FileProvider. No public storage or raw filesystem URLs.
p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
rep("if(!v128Allowed(owner)||size<=0||size>50L*1024*1024)return \"\"",
    "if(!v128Allowed(owner)||size<=0||size>(if(key.startsWith(\"v158-\"))100L else 50L)*1024*1024)return \"\"")
native=r"""
    @JavascriptInterface fun v158DiscardShare(owner:String,raw:String) {
        if(!v128Allowed(owner)||raw.length>300000)return
        runCatching{
            val list=org.json.JSONArray(raw)
            for(i in 0 until list.length()){
                val item=list.getJSONObject(i);val key=item.getString("key")
                if(key.matches(Regex("v158-[0-9a-fA-F-]{36}")))v128File(owner,key,item.getString("name"))?.delete()
            }
        }
    }
    @JavascriptInterface fun v158ShareFiles(owner:String,raw:String,text:String):Boolean {
        if(!v128Allowed(owner)||raw.length>300000||text.length>150000)return false
        return runCatching{
            val list=org.json.JSONArray(raw)
            val uris=java.util.ArrayList<android.net.Uri>()
            val types=mutableListOf<String>()
            var total=0L
            for(i in 0 until list.length()){
                val item=list.getJSONObject(i);val key=item.getString("key")
                if(!key.matches(Regex("v158-[0-9a-fA-F-]{36}")))return false
                val file=v128File(owner,key,item.getString("name"))?:return false
                if(!file.isFile||file.length()<=0||file.length()>100L*1024*1024)return false
                total+=file.length();if(total>250L*1024*1024)return false
                val uri=androidx.core.content.FileProvider.getUriForFile(activity,activity.packageName+".capture",file)
                uris.add(uri)
                val supplied=item.optString("type","application/octet-stream")
                val mime=if(file.extension.equals("apk",true))"application/vnd.android.package-archive" else if(supplied.matches(Regex("[A-Za-z0-9.+_-]+/[A-Za-z0-9.+_-]+")))supplied else "application/octet-stream"
                types.add(mime)
            }
            if(uris.isEmpty()&&text.isBlank())return false
            val intent=Intent(if(uris.size>1)Intent.ACTION_SEND_MULTIPLE else Intent.ACTION_SEND)
            intent.type=if(uris.isEmpty())"text/plain" else if(types.distinct().size==1)types.first() else if(types.map{it.substringBefore('/')}.distinct().size==1)types.first().substringBefore('/')+"/*" else "*/*"
            if(text.isNotBlank())intent.putExtra(Intent.EXTRA_TEXT,text)
            if(uris.size==1)intent.putExtra(Intent.EXTRA_STREAM,uris[0]) else if(uris.size>1)intent.putParcelableArrayListExtra(Intent.EXTRA_STREAM,uris)
            if(uris.isNotEmpty()){
                val clip=android.content.ClipData.newRawUri("LUMZA attachment",uris[0])
                for(i in 1 until uris.size)clip.addItem(android.content.ClipData.Item(uris[i]))
                intent.clipData=clip;intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
            }
            activity.runOnUiThread{
                if(!v128Allowed(owner)||activity.isFinishing||activity.isDestroyed)return@runOnUiThread
                runCatching{activity.startActivity(Intent.createChooser(intent,"Share"))}.onFailure{android.widget.Toast.makeText(activity,"No sharing app available",android.widget.Toast.LENGTH_LONG).show()}
            }
            true
        }.getOrDefault(false)
    }

"""
anchor='    @JavascriptInterface fun v130DocReady(owner:String,key:String,name:String):Boolean {'
rep(anchor,native+anchor)
p.write_text(s)
t=g.read_text()
assert t.count('versionName = "1.2.218"')==1
g.write_text(t.replace('versionName = "1.2.218"','versionName = "1.2.222"'))
print('V158 revised: exclusive normal/selection headers, WhatsApp icon order, compact supported menus',flush=True)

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

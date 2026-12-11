from pathlib import Path
import subprocess
p=Path('app/src/main/assets/index.html')
b=p.read_bytes()
def replace(old,new):
 global b
 old=old.encode();new=new.encode()
 assert b.count(old)==1, ('missing or ambiguous V90 marker',old[:100],b.count(old))
 b=b.replace(old,new,1)
replace("[600,'10 Minutes'],[1800,'30 Minutes']", "[600,'10 Minutes'],[1200,'20 Minutes'],[1800,'30 Minutes']")
replace("if(!d.unlimited)group.append(make('p',Math.max(0,3-d.changes)+' number changes remaining (via Admin)'));","if(!d.unlimited){const remaining=Math.max(0,3-d.numbers.length);group.append(make('p',remaining?'You can add '+remaining+' more number'+(remaining===1?'':'s')+'.':'All 3 numbers saved.'));group.append(make('p','To change a saved number, message Admin 786. '+Math.max(0,3-d.changes)+' admin changes remaining.'));}")
replace("if(d.unlimited||d.numbers.length<3)group.append(button('Select Numbers','Select Numbers',()=>picker()));","if(f===1){group.append(button('Choose chat / Set timer','Choose chat / Set timer',()=>{hide();window.v91TimerPicker?.();}));}else if(d.unlimited||d.numbers.length<3)group.append(button('Select Numbers','Select Numbers',()=>picker()));")
replace("if(!d.numbers.some(n=>n.id===activeUser.user_id))group.append(make('p','For Premium short timers or Auto Clean, select this contact in Saved Numbers first.'));","if(f===0&&!d.numbers.some(n=>n.id===activeUser.user_id))group.append(make('p','For Auto Clean, select this contact in Saved Numbers first.'));")
# Only update Auto Clean privacy from the server-confirmed state; unknown direct chats use a secure window until checked.
replace("function apply(cid,owner,data){const k=key(cid,owner)","function apply(cid,owner,data){if(me?.id===owner&&cid===activeConversation)window.v91SecureState?.(owner,cid,data.limit>0);const k=key(cid,owner)")
replace("activeConversation=conversationId;f55ChatTarget.cid=conversationId;","activeConversation=conversationId;f55ChatTarget.cid=conversationId;if(!groupConversation)window.v91SecureOpen?.(me.id,conversationId);else window.v91SecureClose?.();")
replace("window.v36Exit?.(activeConversation);f1140Stop();","window.v36Exit?.(activeConversation);window.v91SecureClose?.();f1140Stop();")
# Keep native call/media code unchanged; add only a guarded bridge.
p.write_bytes(b+b'\n'+Path('v91/premium.html').read_bytes()+b'\n'+Path('v91/secure.html').read_bytes())
p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
k=p.read_text()
marker='    internal fun f1092ShareAllowed(owner:String):Boolean {'
assert k.count(marker)==1
k=k.replace(marker,'''    internal fun v91SecureChat(owner: String, enabled: Boolean) = runOnUiThread {
        if (!f1092TrustedPage) return@runOnUiThread
        val currentOwner = getSharedPreferences(PREFS_NAME, MODE_PRIVATE).getString("user_id", "")
        if (enabled && (owner.isBlank() || currentOwner != owner)) return@runOnUiThread
        if (enabled && !f1130ActiveCall()) window.addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE)
        else window.clearFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE)
    }
'''+marker,1)
marker='class LumzaAndroidBridge(private val activity: Activity) {'
assert k.count(marker)==1
k=k.replace(marker,marker+'\n    @JavascriptInterface fun v91SecureChat(owner: String, enabled: Boolean) { (activity as? MainActivity)?.v91SecureChat(owner, enabled) }',1)
p.write_text(k)
p=Path('app/build.gradle.kts');k=p.read_text();assert k.count('versionCode = 154')==1 and k.count('versionName = "1.2.151"')==1
p.write_text(k.replace('versionCode = 154','versionCode = 155').replace('versionName = "1.2.151"','versionName = "1.2.152"'))
for path in ['v91/premium.html','v91/secure.html']:
 raw=Path(path).read_bytes()
 subprocess.run(['node','--check'],input=raw.split(b'>',1)[1].rsplit(b'</script>',1)[0],check=True)
print('V91 scoped premium changes applied')

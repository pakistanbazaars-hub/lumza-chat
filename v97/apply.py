from pathlib import Path
import re,subprocess
p=Path('app/src/main/java/com/lumza/app/MainActivity.kt')
s=p.read_text()
anchor='class LumzaAndroidBridge(private val activity: Activity) {'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'''
    // Read the phone's actual alert mode without changing its volume or DND.
    @JavascriptInterface fun v97AlertMode(): String = runCatching {
        val a=activity.getSystemService(android.media.AudioManager::class.java)
        val nm=activity.getSystemService(android.app.NotificationManager::class.java)
        if(nm.currentInterruptionFilter!=android.app.NotificationManager.INTERRUPTION_FILTER_ALL) "silent"
        else when(a.ringerMode) {
            android.media.AudioManager.RINGER_MODE_VIBRATE -> "vibrate"
            android.media.AudioManager.RINGER_MODE_NORMAL -> if(LumzaAudioRoute.alertsAllowed(activity)) "normal" else "silent"
            else -> "silent"
        }
    }.getOrDefault("silent")
''',1)
anchor='if (kind != "retry" && kind != "restored") return false'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+'\n        if (v97AlertMode() != "normal") { v23StopRecoveryCue(); return true }',1)
p.write_text(s)
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# Prevent browser-generated chat and call alert fallbacks from bypassing native ringer mode.
def guard(name,code):
 global s
 pattern=r'(function '+re.escape(name)+r'\([^)]*\)\{)'
 s,n=re.subn(pattern,lambda m:m.group(1)+code,s,count=1)
 assert n==1,name
guard('playSound',"if(window.v97ToneAllowed?.()===false)return;")
guard('f1078Play',"if(window.v97ToneAllowed?.()===false)return true;")
guard('f1056Note',"if(window.v97ToneAllowed?.()===false)return;")
guard('f1042Tone',"if(window.v97ToneAllowed?.()===false)return;")
guard('f1078StartRing',"if(window.v97ToneAllowed?.()===false){f1078StopRing();return;}")
guard('f1078PreviewSound',"if(window.v97ToneAllowed?.()===false)return;")
guard('f1042Vibrate',"if(window.v97AlertMode?.()==='silent')return;")
# Keep native IME and enable language suggestions. No custom keyboard overlay.
anchor='<textarea id="messageInput" rows="1" placeholder="Message" autocomplete="off"'
assert s.count(anchor)==1
s=s.replace(anchor,'<textarea id="messageInput" rows="1" placeholder="Message" inputmode="text" autocapitalize="sentences" spellcheck="true" autocomplete="off"',1)
extra=Path('v97/keyboard-alerts.html').read_text()
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',extra,re.I):
 subprocess.run(['node','--check'],input=raw.encode(),check=True)
s+='\n'+extra+'\n'
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 160')==1 and s.count('versionName = "1.2.157"')==1
p.write_text(s.replace('versionCode = 160','versionCode = 161').replace('versionName = "1.2.157"','versionName = "1.2.158"'))
print('V97 native IME and device alert mode controls applied')

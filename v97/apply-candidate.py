from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
replace('async function openChat(user, groupConversation=null,routeOptions=null){','async function openChat(user, groupConversation=null,routeOptions=null){\n if(window.v97BeforeChat && !await window.v97BeforeChat(user,groupConversation))return;')
replace('window.v36Exit?.(activeConversation);window.v91SecureClose?.();','window.v97LeaveChat?.();window.v36Exit?.(activeConversation);window.v91SecureClose?.();')
# Check the typed command before translation, pending bubble, upload or insertion.
replace('if((!typed&&!file)||!conv||!userId)return;',"""if((!typed&&!file)||!conv||!userId)return;
 if(window.v99HandleComposer && await window.v99HandleComposer(typed,file,conv,userId))return;
 if(me?.id!==userId||activeConversation!==conv)return;""")
runtime=Path('v97/runtime-candidate.js').read_text()
subprocess.run(['node','--check'],input=runtime.encode(),check=True)
s+='\n<script id="v97CodeLockCandidate">\n'+runtime+'\n</script>\n'
for raw in re.findall(r'<script(?:\\s[^>]*?)?>([\\s\\S]*?)</script\\s*>',s,re.I):
 if 'v97BeforeChat' in raw or 'v97LeaveChat' in raw: subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts'); k=p.read_text()
assert k.count('versionCode = 160')==1 and k.count('versionName = "1.2.157"')==1
p.write_text(k.replace('versionCode = 160','versionCode = 162').replace('versionName = "1.2.157"','versionName = "1.2.159"'))
print('V97 candidate: recipient consent/unlock hooks; backend activation requires review')

from pathlib import Path
import subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1, (a,s.count(a))
 s=s.replace(a,b,1)
rep("noPreview=!!(window.v57SpecialNoPreview?.(cid,me.id)||window.v95IsClean?.(me.id,cid));","noPreview=!!(window.v57SpecialNoPreview?.(cid,me.id)||window.v95IsClean?.(me.id,cid)||window.v100IsLocked?.(cid,me.id)||window.v100PrivacyUnknown?.());")
rep("function privateCid(cid){","function privateCid(cid){if(window.v100IsLocked?.(cid,owner)||window.v100PrivacyUnknown?.())return true;")
rep("window.f1028Incoming=m=>{","window.f1028Incoming=m=>{if(window.v100IsLocked?.(m?.conversation_id,owner))return;")
rep("const cid=m?.conversation_id||chatOrderCache.byPeer?.[uid];","const cid=m?.conversation_id||chatOrderCache.byPeer?.[uid];if(kind==='message'&&window.v100IsLocked?.(cid,owner))return;")
rep("if(f1058Blocked(c.uid,c.cid)){","if(f1058Blocked(c.uid,c.cid)||(c.kind==='message'&&window.v100IsLocked?.(c.cid))){")
rep("armed={peer,owner};return valid();","armed={peer,owner};void window.v100RefreshLocks?.();return valid();")
runtime=Path('v100/privacy.js').read_text()
subprocess.run(['node','--check'],input=runtime.encode(),check=True)
s+='\n<script id="v100LockPrivacy">\n'+runtime+'\n</script>\n'
p.write_text(s)
p=Path('app/build.gradle.kts')
k=p.read_text()
assert k.count('versionCode = 164')==1 and k.count('versionName = "1.2.161"')==1
p.write_text(k.replace('versionCode = 164','versionCode = 165').replace('versionName = "1.2.161"','versionName = "1.2.162"'))
print('V100: recipient-approved lock preview, unread count, message alert filtering; normal chat flow retained')

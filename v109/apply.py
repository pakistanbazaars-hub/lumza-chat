from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
old="q('f83LoginGo').disabled=true;try{const loginEmail="
new="""if(n==='7799'){q('f83LoginPassword').value='';if(window.v109OpenAdmin?.(password)){dialog.close();}else{q('f83LoginStatus').textContent='Unable to open administration.';}return;}q('f83LoginGo').disabled=true;try{const loginEmail="""
assert s.count(old)==1,s.count(old)
s=s.replace(old,new,1)
s+='\n'+Path('v109/admin-entry.html').read_text()+'\n'
admin=Path('v109/admin-v100.html').read_text()
assert "persistSession:false" in admin and "lumza_admins" in admin and "v97DraftAdmin" in admin
for src in (s,admin):
 for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',src,re.I):
  if 'v109' in raw or 'f83LoginForm' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
assert '<script id="v109AdminFrame">' not in s
assert '<script id="v109AdminEntryScript">' in s
assert 'iframe#v109AdminFrame{' in s
p.write_text(s)
p.with_name('admin-v100.html').write_text(admin)
p=Path('app/build.gradle.kts')
s=p.read_text()
assert s.count('versionCode = 172')==1 and s.count('versionName = "1.2.169"')==1
p.write_text(s.replace('versionCode = 172','versionCode = 174').replace('versionName = "1.2.169"','versionName = "1.2.171"'))
print('V109 authenticated 7799 administrator entry with restored admin panel',flush=True)

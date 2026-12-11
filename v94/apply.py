from pathlib import Path
import hashlib, re, subprocess
p=Path('app/src/main/assets/index.html')
b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=='17cd0a31b99ab7c0b9b7b881374d9fe31cace7ec7f47b940a6b1ae99654da502', 'Unexpected V93 HTML baseline'
old=b'<svg viewBox="0 0 24 24" class="f83Ticks" aria-hidden="true"><path d="m2 12 5 5L18 6M12 17 23 6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
assert b.count(old)==1
assert b'<span>Verified Agent</span>'+old in b
new=b.replace(old,b'',1)
assert new.count(b'<span>Verified Agent</span>')==b.count(b'<span>Verified Agent</span>')
for raw in re.findall(rb'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',new,re.I):
 if b'function f83Badge()' in raw:
  subprocess.run(['node','--check'],input=raw,check=True)
p.write_bytes(new)
p=Path('app/build.gradle.kts'); k=p.read_text()
assert k.count('versionCode = 157')==1 and k.count('versionName = "1.2.154"')==1
p.write_text(k.replace('versionCode = 157','versionCode = 158').replace('versionName = "1.2.154"','versionName = "1.2.155"'))
print('V94: removed only decorative verified badge double tick; all receipt logic unchanged')

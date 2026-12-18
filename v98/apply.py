from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
extra=Path('v98/composer.html').read_text()
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',extra,re.I):
 subprocess.run(['node','--check'],input=raw.encode(),check=True)
assert 'id="messageInput"' in s
s+='\n'+extra+'\n'
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 161')==1 and s.count('versionName = "1.2.158"')==1
p.write_text(s.replace('versionCode = 161','versionCode = 162').replace('versionName = "1.2.158"','versionName = "1.2.159"'))
print('V98 larger text and quick emoji strip applied')

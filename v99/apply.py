from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
extra=Path('v99/message-code.html').read_text()
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',extra,re.I):
 subprocess.run(['node','--check'],input=raw.encode(),check=True)
assert 'id="messageInput"' in s and 'async function sendMessage()' in s
assert 'v99MessageCodeClient' not in s
s+='\n'+extra+'\n'
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 162')==1 and s.count('versionName = "1.2.159"')==1
p.write_text(s.replace('versionCode = 162','versionCode = 163').replace('versionName = "1.2.159"','versionName = "1.2.160"'))
print('V99 recipient approval and unlock UI applied')

from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:120],s.count(old))
 s=s.replace(old,new,1)
for n in range(1,16):
 path=Path(f'v107/{n:02d}.py')
 exec(compile(path.read_text(),str(path),'exec'))
 print(f'V107 point {n:02d}: applied',flush=True)
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(x in raw for x in ('v107','v106','v105CloseChat','v102Paint')):
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts')
s=p.read_text()
assert s.count('versionCode = 170')==1 and s.count('versionName = "1.2.167"')==1
p.write_text(s.replace('versionCode = 170','versionCode = 171').replace('versionName = "1.2.167"','versionName = "1.2.168"'))
print('V107 patches and JavaScript syntax checks passed',flush=True)

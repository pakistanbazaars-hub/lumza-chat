from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
old='if(!share.token||share.token===shown)return;if(window.v89BeginPhotoShare?.(share,owner)){shown=share.token;return;}shown=share.token;running=true;'
new='if(!share.token||share.token===shown)return;if(window.v89BeginPhotoShare?.(share,owner)){shown=share.token;return;}return;running=true;'
assert s.count(old)==1
s=s.replace(old,new,1)
runtime=Path('v98/share.js').read_text()
subprocess.run(['node','--check'],input=runtime.encode(),check=True)
pattern=r'<script id="v89NativePhotoShare">[\s\S]*?</script>'
s,n=re.subn(pattern,lambda _: '<script id="v89NativePhotoShare">\n'+runtime+'\n</script>',s)
assert n==1
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v89BeginPhotoShare' in raw: subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');k=p.read_text()
assert k.count('versionCode = 162')==1 and k.count('versionName = "1.2.159"')==1
p.write_text(k.replace('versionCode = 162','versionCode = 164').replace('versionName = "1.2.159"','versionName = "1.2.161"'))
print('V98: native shares of files, photos and text use normal chat directory; explicit Send retained')

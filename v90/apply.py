from pathlib import Path
import hashlib, subprocess
p=Path('app/src/main/assets/index.html')
b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=='3bf903179742793ac37bc6333ccf4b899ac8f11ca2cd71ea93a4afe31135db02'
old=b"window.v89CheckNativeShare=()=>void check();setInterval(check,500);"
new=b"window.v89CheckNativeShare=()=>void check();(function v90Poll(){setTimeout(()=>{void check();v90Poll();},window.v90PublicSettings?.sharePollMs||500);})();"
assert b.count(old)==1
b=b.replace(old,new)
old=b"label.textContent='Choose a chat to share '+(share.files.length===1?'photo':share.files.length+' photos');"
new=b"label.textContent=share.files.length===1?(window.v90PublicSettings?.sharePrompt||'Choose a chat to share photo'):('Choose a chat to share '+share.files.length+' photos');"
assert b.count(old)==1
b=b.replace(old,new)
runtime=Path('v90/runtime.html').read_bytes()
script=runtime.split(b'>',1)[1].rsplit(b'</script>',1)[0]
subprocess.run(['node','--check'],input=script,check=True)
p.write_bytes(b+b'\n'+runtime)
p=Path('app/build.gradle.kts')
b=p.read_bytes()
assert b.count(b'versionCode = 153')==1 and b.count(b'versionName = "1.2.150"')==1
p.write_bytes(b.replace(b'versionCode = 153',b'versionCode = 154').replace(b'versionName = "1.2.150"',b'versionName = "1.2.151"'))
print("V90 public config installed; V89 base verified")

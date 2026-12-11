from pathlib import Path
import hashlib,re,subprocess
p=Path('app/src/main/assets/index.html')
b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=='d336119cb1c53f9f109ea5a0185c627fa59a50d3a1043fac2754e7c0566db1f0','Unexpected V94 baseline'
s=b.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b,1)
runtime=Path('v95/runtime.js').read_text()
subprocess.run(['node','--check'],input=runtime.encode(),check=True)
rep('function apply(cid,owner,data){',runtime+'\nfunction apply(cid,owner,data){v95Accept(cid,owner,data);')
rep("const {data,error}=await sb.rpc('lumza_v36_seen',{p_conversation:cid,p_ids:ids.slice(i,i+500),p_leave:leave&&i+500>=ids.length}).abortSignal(AbortSignal.timeout(9000));if(error)throw error;", """const params={p_conversation:cid,p_ids:ids.slice(i,i+500),p_leave:leave&&i+500>=ids.length};let {data,error}=await sb.rpc('lumza_v95_seen',params).abortSignal(AbortSignal.timeout(9000));if(error&&['PGRST202','42883'].includes(error.code)){({data,error}=await sb.rpc('lumza_v36_seen',params).abortSignal(AbortSignal.timeout(9000)));}if(error)throw error;""")
rep('window.v36Exit=cid=>{','window.v36Exit=cid=>{v95ClearBadge();')
rep('window.v36BeforeLoad=async(cid)=>{','window.v36BeforeLoad=async(cid)=>{v95Paint();')
rep("if(prior!==undefined&&prior<3&&n===3&&enabled(o,c))playSound('delivery');", "if(prior!==undefined&&prior<3&&n===3&&enabled(o,c)&&!window.v95IsClean?.(o,c))playSound('delivery');")
s+='\n<style id="v95CleanStyle">'+Path('v95/style.css').read_text()+'</style>\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v95Accept' in raw or 'v95IsClean' in raw: subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');k=p.read_text()
assert k.count('versionCode = 158')==1 and k.count('versionName = "1.2.155"')==1
p.write_text(k.replace('versionCode = 158','versionCode = 159').replace('versionName = "1.2.155"','versionName = "1.2.156"'))
print('V95 Premium in-chat read marker and scoped clean candidate; JavaScript syntax checked')

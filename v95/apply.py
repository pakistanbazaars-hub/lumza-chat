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
# V96: do not expose a confirmed Premium Auto Clean conversation's body in the directory.
rep("noPreview=!!window.v57SpecialNoPreview?.(cid,me.id)&&!last;", "noPreview=!!(window.v57SpecialNoPreview?.(cid,me.id)||window.v95IsClean?.(me.id,cid));")
rep("if(noPreview){sm.hidden=true;sm.setAttribute('aria-hidden','true');}", "if(noPreview){sm.textContent='';sm.hidden=true;sm.setAttribute('aria-hidden','true');}")
# Remove a temporary outgoing bubble even if its asynchronous render completes after acknowledgement.
rep("void appendMessage(pendingRow,{silent:true}).catch(e=>console.warn('Pending message display:',e.message));", """let v96PendingSettled=false;
 const v96RemovePending=()=>{pendingPane.querySelector('[data-msg="'+tempId+'"]')?.remove();};
 void appendMessage(pendingRow,{silent:true}).then(()=>{if(v96PendingSettled)v96RemovePending();}).catch(e=>console.warn('Pending message display:',e.message));""")
rep("committed=true;pendingEl?.remove();", "committed=true;v96PendingSettled=true;pendingEl?.remove();v96RemovePending();if(sentRow&&!file)window.v96TrackSent?.(userId,conv,sentRow.id);")
# Extend the verified V95 runtime; retain actual receipt-only green state.
def runtime_rep(old,new):
 global runtime
 assert runtime.count(old)==1, (old[:90],runtime.count(old))
 runtime=runtime.replace(old,new,1)
runtime=Path('v95/runtime.js').read_text()
runtime_rep("v95Bubble=null,v95PaintQueued=false;", "v95Bubble=null,v95PaintQueued=false,v96RefreshPending=false,v96PendingSent=new Map();")
runtime_rep("v95Owner=owner;v95Watch=new Map();", "v95Owner=owner;v95Watch=new Map();v96PendingSent.clear();")
runtime_rep("rec=v95Watch.get(cid);", "rec=v95Watch.get(cid)||(window.v57SpecialNoPreview?.(cid,owner)?{state:0}:null);")
runtime_rep("v95Watch.delete(cid);v95Watch.set(cid,{state,latest,stamp});", "v95Watch.delete(cid);v95Watch.set(cid,{state,latest,stamp});if(!prior&&v19VisibleChatList()&&cachedDirectory?.length)renderDirectory(cachedDirectory);")
runtime_rep("if(prior&&state===3&&(prior.state===1||prior.state===2||prior.latest!==latest)&&latest)v95Notify();", """const tracked=v96PendingSent.get(cid);
 if(state===3&&latest&&(tracked===latest||(prior&&(prior.state===1||prior.state===2||prior.latest!==latest)))){v96PendingSent.delete(cid);v95Notify();}""")
runtime_rep("setInterval(v95Poll,2500);", """window.v96TrackSent=(owner,cid,id)=>{
 if(owner!==v95Account()||!f55Uuid(cid)||!f55Uuid(id)||!(v95Watch.has(cid)||window.v57SpecialNoPreview?.(cid,owner)))return;
 v96PendingSent.set(cid,id);
 if(v95Busy)v96RefreshPending=true;else void v95Poll();
};
setInterval(v95Poll,2500);""")
runtime_rep("finally{v95Busy=false;}", "finally{v95Busy=false;if(v96RefreshPending){v96RefreshPending=false;queueMicrotask(()=>void v95Poll());}}")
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
p.write_text(k.replace('versionCode = 158','versionCode = 160').replace('versionName = "1.2.155"','versionName = "1.2.157"'))
print('V96 Premium privacy, pending message display and read notification candidate; JavaScript syntax checked')

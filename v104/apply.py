from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
start=s.index("  const x=ctx,epoch=seq;busy=true;feedback='';paint();",s.index(" const prior=sendMessage;"))
end=s.index(" return prior.apply(this,args);",start)
s=s[:start]+"""  const x=ctx,epoch=seq;busy=true;feedback='';
  // A valid server lease must not be reported as a failed unlock merely because a local repaint fails.
  let result=null,problem=null;
  try{result=await rpc('unlock',x,code);}
  catch(e){problem=e;}
  try{
   if(!valid(x,epoch))return false;
   if(problem){
    // If the connection lost the response, renew only an already granted lease for this authenticated session.
    try{result=await rpc('renew',x);if(!valid(x,epoch))return false;}catch(_){}
   }
   if(result?.unlocked===true){opened=true;lastRenew=Date.now();feedback='';}
   else{opened=false;feedback=problem?'Unlock connection failed. Try again.':result?.retry_later?'Too many attempts. Try again shortly.':'Incorrect code. Message not sent.';}
   if(!opened&&problem){const c=String(problem?.code||'');if(/^[A-Z0-9_]{3,12}$/.test(c))feedback+=' ('+c+')';}
   // Keep input/DOM errors separate from the server response.
   try{if(input.value.trim()===code){input.value='';resizeMessageInput();}}catch(_){}
   if(opened)refresh();
  }finally{if(ctx?.key===x.key&&seq===epoch){busy=false;try{paint();}catch(_){}}}
  return false;
 }
"""+s[end:]
# Prevent stale state polling from overwriting an in-flight unlock result.
old="if(!valid(x,epoch))return;const before=state;state=r.status||'off';"
assert s.count(old)==1
s=s.replace(old,"if(!valid(x,epoch)||busy)return;const before=state;state=r.status||'off';",1)
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v103CodeSettings' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 167')==1 and s.count('versionName = "1.2.164"')==1
p.write_text(s.replace('versionCode = 167','versionCode = 168').replace('versionName = "1.2.164"','versionName = "1.2.165"'))
print('V104 isolate unlock RPC result from UI and recover an existing session lease')

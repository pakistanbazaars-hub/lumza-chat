from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:80],s.count(old))
 s=s.replace(old,new,1)
# Reuse viewport on refresh of the same conversation and coalesce scroll writes.
replace("function f1140Start(pane,token,conv){f1140Stop();", "function f1140Start(pane,token,conv){if(f1140Viewport?.valid()&&f1140Viewport.pane===pane&&f1140Viewport.token===token&&f1140Viewport.conv===conv)return f1140Viewport;f1140Stop();")
replace("st.valid=valid;st.bottom=()=>{if(valid()&&st.follow)pane.scrollTop=pane.scrollHeight;};", """st.valid=valid;st.bottom=()=>{if(!valid()||!st.follow||st.bottomFrame)return;st.bottomFrame=requestAnimationFrame(()=>{st.bottomFrame=0;if(valid()&&st.follow&&pane.scrollHeight-pane.clientHeight-pane.scrollTop>1)pane.scrollTop=pane.scrollHeight;});};""")
replace("if(!pendingClean)for(const m of cached)void appendMessage(m,{silent:true,history:true,older:true}).catch(console.warn);viewport.bottom();", "if(!pendingClean)for(const m of cached){if(!pane.querySelector('[data-msg=\"'+m.id+'\"]'))void appendMessage(m,{silent:true,history:true,older:true}).catch(console.warn);}viewport.bottom();")
replace("function refresh(){try{void Promise.resolve(loadMessages()).catch(()=>{});}catch(_){}}", """let v100RefreshBusy=false,v100RefreshAgain=false;
 function refresh(){if(v100RefreshBusy){v100RefreshAgain=true;return;}const key=ctx?.key;if(!key)return;v100RefreshBusy=true;Promise.resolve().then(()=>{if(ctx?.key===key)return loadMessages();}).catch(()=>{}).finally(()=>{v100RefreshBusy=false;if(v100RefreshAgain){v100RefreshAgain=false;if(ctx)refresh();}});}""")
s+='\n<style id="v100StableChatScroll">html body.chat-mode #messages{scroll-behavior:auto!important;overflow-anchor:none!important}</style>\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'st.bottomFrame' in raw or 'v100RefreshBusy' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 163')==1 and s.count('versionName = "1.2.160"')==1
p.write_text(s.replace('versionCode = 163','versionCode = 164').replace('versionName = "1.2.160"','versionName = "1.2.161"'))
print('V100 stable chat viewport and serialized MOTO refresh applied')

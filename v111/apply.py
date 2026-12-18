from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(s,old,new):
 assert s.count(old)==1,(old[:100],s.count(old))
 return s.replace(old,new,1)
s=rep(s," const prior=window.handleAndroidBack;window.handleAndroidBack=function(...args){if(frame){try{if(frame.contentWindow.handleAndroidBack?.())return true;}catch(_){}close();return true;}return prior?.apply(this,args)||false;};", """ function adminBack(){
  if(!frame)return false;
  try{const child=frame.contentWindow;if(typeof child.v111AdminBack==='function'){child.v111AdminBack();return true;}}catch(_){}
  close();return true;
 }
 const priorNative=window.lumzaNativeBack1094;window.lumzaNativeBack1094=function(...args){return adminBack()||priorNative?.apply(this,args)||false;};
 const prior=window.handleAndroidBack;window.handleAndroidBack=function(...args){return adminBack()||prior?.apply(this,args)||false;};""")
p.write_text(s)
p=p.with_name('admin-v100.html')
a=p.read_text()
# Embedded dashboard maintains its own stack, independent from the outer WebView's browser history.
a=rep(a,"function stamp(method,i){try{history[method](state(i),'')}","function stamp(method,i){if(window.parent!==window)return;try{history[method](state(i),'')}")
a=rep(a,"back.hidden=key==='home';logo.hidden=key!=='home';","back.hidden=key==='home'&&window.parent===window;logo.hidden=key!=='home';")
a=rep(a,"function backOne(){if(!active||!visible()||stack.length<=1)return false;const before=stack.length;history.back();return true}back.onclick=backOne;","""function backOne(){if(!active||!visible())return false;
 if(stack.at(-1)?.key==='premium37'&&premium37.v111Back?.())return true;
 if(stack.length<=1)return false;
 if(window.parent!==window){stack.pop();render();return true;}
 history.back();return true}
 window.v111SectionBack=backOne;
 back.onclick=()=>{if(window.parent!==window&&window.v111AdminBack)return window.v111AdminBack();return backOne();};""")
# Premium has nested views inside one dashboard section. Register their explicit return actions.
a=rep(a,"function manageNumbers(r){out();const kind=k,number=r.number;","function manageNumbers(r,fromHome=false){out();premium37.v111Back=()=>{if(fromHome)home();else{tab='list';edit=null;draw();}return true;};const kind=k,number=r.number;")
a=rep(a,"premium37.append(B('‹ Members',()=>{tab='list';draw();}),make('h3','Manage Offer Numbers — '+number));","premium37.append(B(fromHome?'‹ Premium Features':'‹ Members',()=>premium37.v111Back()),make('h3','Manage Offer Numbers — '+number));")
a=rep(a,"function home(){k=null;out();const vis=B(","function home(){k=null;out();premium37.v111Back=null;const vis=B(")
a=rep(a,"k='clean';manageNumbers({number:'786'});","k='clean';manageNumbers({number:'786'},true);")
a=rep(a,"k='timer';manageNumbers({number:'786'});","k='timer';manageNumbers({number:'786'},true);")
a=rep(a,"async function reply(){out();premium37.append","async function reply(){out();premium37.v111Back=()=>{home();return true;};premium37.append")
a=rep(a,"function draw(notice=''){out();premium37.append","function draw(notice=''){out();premium37.v111Back=()=>{if(edit){edit=null;tab='list';draw();}else home();return true;};premium37.append")
# Complaint/support uses nested dialogs with their own render stack.
a=rep(a,"function stamp(method){if(!historyOK)return;","function stamp(method){if(!historyOK||window.parent!==window)return;")
a=rep(a,"if(historyOK&&history.state?.f103===marker){history.back();return true}","if(window.parent===window&&historyOK&&history.state?.f103===marker){history.back();return true}")
a=rep(a,"dlg.addEventListener('cancel',e=>{e.preventDefault();back()});const nativeBack=window.f62NativeBack;","dlg.addEventListener('cancel',e=>{e.preventDefault();back()});const nativeBack=window.f62NativeBack;")
# One controller: modal first (respect its cancel handler), then section stack, then safe logout.
a=rep(a," $('directAdminLogout').onclick=logout;",""" let leaving=false;
 window.v111AdminBack=()=>{
  if(leaving)return true;
  const ds=[...document.querySelectorAll('dialog[open]')];
  if(ds.length){const d=ds.at(-1);const e=new Event('cancel',{cancelable:true});if(d.dispatchEvent(e)&&d.open)d.close();return true;}
  if(window.v111SectionBack?.())return true;
  if(isAdmin&&me?.id){leaving=true;void logout();return true;}
  if(!callParent())location.reload();
  return true;
 };
 $('directAdminLogout').onclick=logout;""")
# Keep Status App & Call Chat's close control visible while scrolling.
a=rep(a,"d.append(mk('h2','Status App & Call Chat'),msg,b('Close',()=>d.close()));","""const head=mk('div');head.style.cssText='position:sticky;top:-16px;z-index:3;display:flex;align-items:center;gap:12px;background:#203039;padding:10px 0';const back=b('←',()=>d.close());back.type='button';back.setAttribute('aria-label','Back');back.style.cssText='flex:none;min-width:44px;min-height:44px';const title=mk('h2','Status App & Call Chat');title.style.margin='0';head.append(back,title);d.append(head,msg);""")
for src in (s,a):
 for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',src,re.I):
  if 'v111' in raw or 'const head=mk(\'div\');head.style.cssText=\'position:sticky;top:-16px' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(a)
p=Path('app/build.gradle.kts')
s=p.read_text()
assert s.count('versionCode = 174')==1 and s.count('versionName = "1.2.171"')==1
p.write_text(s.replace('versionCode = 174','versionCode = 175').replace('versionName = "1.2.171"','versionName = "1.2.172"'))
print('V111 embedded administrator modal and page-by-page back navigation',flush=True)

from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
replace("const picks=new Map();let pickScope='',bar=null,ignoreUntil=0,busy=false;", """const picks=new Map();let pickScope='',bar=null,ignoreUntil=0,busy=false;
 let v93Layer=null,v93Frame=0;
 const v93Pane=q('messages'),v93Panel=q('activeChatPanel');
 function v93Paint(){
  v93Frame=0;
  if(!picks.size||pickScope!==scope()||!chatHistoryOpen){v93Layer?.remove();v93Layer=null;return;}
  if(!v93Layer){v93Layer=document.createElement('div');v93Layer.className='v93SelectionLayer';v93Layer.setAttribute('aria-hidden','true');v93Panel.append(v93Layer);}
  const pane=v93Pane.getBoundingClientRect(),panel=v93Panel.getBoundingClientRect();
  Object.assign(v93Layer.style,{left:(pane.left-panel.left)+'px',top:(pane.top-panel.top)+'px',width:pane.width+'px',height:pane.height+'px'});
  const rows=document.createDocumentFragment();
  for(const el of v93Pane.querySelectorAll('.bubble[data-msg]')){
   const selected=picks.has(el.dataset.msg);
   if(el.classList.contains('f1072picked')!==selected)el.classList.toggle('f1072picked',selected);
   if(!selected)continue;
   const r=el.getBoundingClientRect();
   if(r.bottom<=pane.top||r.top>=pane.bottom||!r.height)continue;
   const strip=document.createElement('div');strip.className='v93SelectedRow';strip.style.top=(r.top-pane.top)+'px';strip.style.height=r.height+'px';
   const tick=document.createElement('span');tick.className='v93SelectTick '+(el.classList.contains('mine')?'v93Left':'v93Right');tick.textContent='✓';strip.append(tick);rows.append(strip);
  }
  v93Layer.replaceChildren(rows);
 }
 function v93Schedule(){if(!v93Frame)v93Frame=requestAnimationFrame(v93Paint);}
 v93Pane.addEventListener('scroll',v93Schedule,{passive:true});
 window.addEventListener('resize',v93Schedule);
 window.visualViewport?.addEventListener('resize',v93Schedule);
 new MutationObserver(()=>{if(picks.size)v93Schedule()}).observe(v93Pane,{childList:true,subtree:true});
 if(window.ResizeObserver)new ResizeObserver(()=>{if(picks.size)v93Schedule()}).observe(v93Pane);
 function v93Destructive(label,fn){const b=button(label,fn);b.classList.add('v93Destructive');return b;}
""")
replace("function clear(){picks.clear();bar?.remove();bar=null;document.querySelectorAll('.f1072picked').forEach(e=>e.classList.remove('f1072picked'));pickScope='';}","function clear(){picks.clear();bar?.remove();bar=null;document.querySelectorAll('.f1072picked').forEach(e=>e.classList.remove('f1072picked'));pickScope='';v93Layer?.remove();v93Layer=null;}")
replace("bar.append(button('Delete',confirmDelete));}","bar.append(v93Destructive('Delete',confirmDelete));v93Schedule();}")
replace("window.f1072Select(e.target.closest('.bubble'));},true);","let el=e.target.closest('.bubble');if(!el){el=[...v93Pane.querySelectorAll('.bubble[data-msg]')].find(b=>{const r=b.getBoundingClientRect();return e.clientY>=r.top&&e.clientY<r.bottom;});}window.f1072Select(el);},true);")
replace("d.append(button('Delete for me',()=>go('me')));if(allMine)d.append(button('Delete for everyone',()=>go('everyone')));","d.append(v93Destructive('Delete for me',()=>go('me')));if(allMine)d.append(v93Destructive('Delete for everyone',()=>go('everyone')));")
replace("d.id='lumzaV26Dialog';const title=","d.id='lumzaV26Dialog';if(kind==='confirm'&&/^Delete this message for everyone\\?$/i.test(String(message)))d.classList.add('v93DeleteConfirm');const title=")
replace("b.textContent=label;b.onclick=async()=>{hideMessageActionMenu();await fn();};menu.append(b);","b.textContent=label;if(/^Delete for (Me|Everyone)$/i.test(label))b.classList.add('v93Destructive');b.onclick=async()=>{hideMessageActionMenu();await fn();};menu.append(b);")
# Preserve the existing deletion logic, delivery ticks, voice recorder, and call code.
s+='\n'+Path('v93/selection.html').read_text()+'\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v93' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');k=p.read_text()
assert k.count('versionCode = 156')==1 and k.count('versionName = "1.2.153"')==1
p.write_text(k.replace('versionCode = 156','versionCode = 157').replace('versionName = "1.2.153"','versionName = "1.2.154"'))
print('V93 selection controls applied; inline JS syntax passed')

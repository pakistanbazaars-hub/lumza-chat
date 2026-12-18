from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
# Remove the overlapping V96 supplemental drag listener; integrate with the original drag lifecycle.
s,n=re.subn(r'<script id="v96MiniControls">[\s\S]*?</script>', '',s,count=1)
assert n==1
replace("let drag=null,position=null;const isSmall=el=>", """let drag=null,position=null,miniHidden=false,v102CallId=null;
const drop=document.createElement('button'),restore=document.createElement('button');
drop.id='v96Drop';drop.type='button';drop.textContent='×';drop.setAttribute('aria-label','Hide mini video');
restore.id='v96Restore';restore.type='button';restore.textContent='📹';restore.setAttribute('aria-label','Restore mini video');
drop.hidden=restore.hidden=true;card.append(drop,restore);
const v102Available=()=>!!activeCall&&!!f1055Connected&&o.classList.contains('f1055Video')&&!o.classList.contains('f1055Incoming')&&!o.classList.contains('f1077Minimized')&&!document.body.classList.contains('f1118SystemPip');
function v102Paint(){const id=activeCall?.id||null;if(id!==v102CallId){v102CallId=id;miniHidden=false;drag=null;drop.hidden=true;}const ok=v102Available();for(const id of ['localCallVideo','remoteCallVideo']){const v=$(id);v.classList.toggle('v96MiniHidden',ok&&miniHidden&&isSmall(v));}restore.hidden=!ok||!miniHidden;if(!ok)drop.hidden=true;}
function v102Hide(){if(!v102Available())return;miniHidden=true;drag=null;drop.hidden=true;v102Paint();}
drop.onclick=e=>{e.stopPropagation();v102Hide();};
restore.onclick=e=>{e.stopPropagation();miniHidden=false;place();v102Paint();};
const isSmall=el=>""")
replace("function place(){if(o.classList.contains('f1077Minimized'))return;", "function place(){v102Paint();if(o.classList.contains('f1077Minimized'))return;")
replace("||!isSmall(v))return;const r=v.getBoundingClientRect(),cr=card.getBoundingClientRect();drag=", "||!isSmall(v)||miniHidden)return;const r=v.getBoundingClientRect(),cr=card.getBoundingClientRect();drag=")
replace("if(drag.moved){position={x:(drag.left+dx)/card.clientWidth,y:(drag.top+dy)/card.clientHeight};place();}", "if(drag.moved){if(dy>12||!drop.hidden)drop.hidden=false;position={x:(drag.left+dx)/card.clientWidth,y:(drag.top+dy)/card.clientHeight};place();}")
replace("if(drag?.id===e.pointerId&&drag.v===v){if(!drag.moved){o.classList.toggle('f1073Swap');place();}drag=null;e.stopPropagation();}", """if(drag?.id===e.pointerId&&drag.v===v){
 const r=drop.getBoundingClientRect(),hit=drag.moved&&!drop.hidden&&e.clientX>=r.left-24&&e.clientX<=r.right+24&&e.clientY>=r.top-24&&e.clientY<=r.bottom+24;
 const moved=drag.moved;drag=null;if(v.hasPointerCapture(e.pointerId))v.releasePointerCapture(e.pointerId);
 if(hit){v102Hide();}else if(!moved){drop.hidden=true;o.classList.toggle('f1073Swap');place();}else{const cr=card.getBoundingClientRect();drop.hidden=e.clientY<cr.top+cr.height*.66;}
 e.stopPropagation();}""")
replace("v.addEventListener('pointercancel',()=>drag=null);v.onkeydown=", "v.addEventListener('pointercancel',()=>{drag=null;drop.hidden=true;});v.onkeydown=")
replace("position=null;drag=null;o.classList.remove('f1086Clean','f1086PipMoved','f1086IncomingTheme');", "position=null;drag=null;miniHidden=false;drop.hidden=restore.hidden=true;for(const id of ['localCallVideo','remoteCallVideo'])$(id).classList.remove('v96MiniHidden');o.classList.remove('f1086Clean','f1086PipMoved','f1086IncomingTheme');")
# Hide signal quality indicator, but use existing actual connection phase for a central recovery label.
extra=Path('v102/call-fix.html').read_text()
s+='\n'+extra+'\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v102Paint' in raw or 'v102Reconnect' in raw: subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 165')==1 and s.count('versionName = "1.2.162"')==1
p.write_text(s.replace('versionCode = 165','versionCode = 166').replace('versionName = "1.2.162"','versionName = "1.2.163"'))
print('V102 central reconnecting and integrated mini video controls applied')

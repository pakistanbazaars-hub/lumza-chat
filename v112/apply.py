from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(old,new):
 global s
 assert s.count(old)==1,(old[:120],s.count(old))
 s=s.replace(old,new,1)
# Thin pure-white edge illumination only, no translucent gradient over faces.
rep('top:max(10px,env(safe-area-inset-top))!important;z-index:2147483001!important}', 'top:var(--v112LightTop,max(64px,calc(env(safe-area-inset-top) + 58px)))!important;z-index:2147483001!important}')
rep('background:linear-gradient(to right,#fff8e4 0%,#fff0c4 3%,#ffe8ad99 6%,transparent 12%,transparent 88%,#ffe8ad99 94%,#fff0c4 97%,#fff8e4 100%),linear-gradient(to bottom,#fff8e4 0%,#fff0c4 3%,#ffe8ad88 5%,transparent 10%,transparent 90%,#ffe8ad88 95%,#fff0c4 97%,#fff8e4 100%);opacity:var(--v108Alpha,1);','background:none;border:solid #fff;border-width:8px 6px;opacity:1;')
rep('border:solid #fff3d5!important;border-width:clamp(16px,4vh,38px) clamp(12px,6vw,32px)!important;box-shadow:inset 0 0 22px #ffd790aa!important;border-image:linear-gradient(135deg,#fffdf5,#ffe5ae 45%,#fffdf5 100%) 1!important;','border:solid #fff!important;border-width:8px 6px!important;box-shadow:none!important;border-image:none!important;')
rep('.v108Intensity input{width:100%;accent-color:#ffd64c;min-width:0}', '''#callOverlay .call-card>.v108Intensity{top:calc(var(--v112LightTop,max(64px,calc(env(safe-area-inset-top) + 58px))) + 52px)!important}
@media(max-height:420px){#callOverlay.v108Lit .call-videos::after,#f1081Room.v108Lit[data-v107-layout]{border-width:4px 4px!important}}
.v108Intensity input{width:100%;accent-color:#ffd64c;min-width:0}''')
rep('const now=current();direct.hidden=now?.button!==direct;if(confButton)confButton.hidden=now?.button!==confButton;', '''const now=current();direct.hidden=now?.button!==direct;if(confButton)confButton.hidden=now?.button!==confButton;
 // Use the actual Add call button's bottom edge so font size, safe area and rotation cannot overlap.
 if(!direct.hidden){
  const add=card.querySelector('#f1081DirectAdd');
  if(add&&!add.hidden&&add.getClientRects().length&&getComputedStyle(add).display!=='none'){
   const cr=card.getBoundingClientRect(),ar=add.getBoundingClientRect();
   const top=Math.max(0,Math.ceil(ar.bottom-cr.top-card.clientTop+8))+'px';
   if(card.style.getPropertyValue('--v112LightTop')!==top)card.style.setProperty('--v112LightTop',top);
  }else card.style.removeProperty('--v112LightTop');
 }''')
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v112LightTop' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts')
s=p.read_text()
rep('versionCode = 175','versionCode = 176')
rep('versionName = "1.2.172"','versionName = "1.2.173"')
p.write_text(s)
print('V112 thin pure-white call lighting and separated Add call button',flush=True)

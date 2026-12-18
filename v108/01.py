from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
# Track a confirmed send immediately, independent of UI rendering and exit cleanup.
replace("if(!options.history&&m.sender_id===me?.id&&f55Uuid(String(m.id)))window.f1148ReceiptSeen?.(me.id,m.conversation_id,m.id);","if(!options.history&&m.sender_id===me?.id&&f55Uuid(String(m.id))){window.f1148ReceiptSeen?.(me.id,m.conversation_id,m.id);window.v108TrackSent?.(m);}")
# Keep the normal receipt bell for normal chats. For code chats use the independent
# report bell, including while in the inbox; preserve explicit delivery-tone settings.
replace("if(prior!==undefined&&prior<3&&n===3&&enabled(o,c))playSound('delivery');};","""if(prior!==undefined&&prior<3&&n===3&&enabled(o,c)&&!window.v107CodeEnabled?.(o,c))playSound('delivery');};
 window.v108ReportBell=(o,c,m)=>{if(o!==me?.id||!m)return;try{const specific=localStorage.getItem(localKey(o,c)),global=localStorage.getItem('lumza_delivery_enabled_'+o);if((specific??global)==='0')return;const k='lumza_v108_bell_'+o+'_'+c;if(localStorage.getItem(k)===m)return;localStorage.setItem(k,m);playSound('delivery');}catch(_){} };""")
# Keep the report element fixed and independent of message cache cleanup.
replace(Path('v107/read-report.html').read_text(),Path('v108/01-read-report.html').read_text())
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v108' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
print('V108 point 01: personal Auto Clean and independent receipt reporting applied')

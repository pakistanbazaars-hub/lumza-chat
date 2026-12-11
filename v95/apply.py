from pathlib import Path
import hashlib,re,subprocess
p=Path('app/src/main/assets/index.html')
b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=='d336119cb1c53f9f109ea5a0185c627fa59a50d3a1043fac2754e7c0566db1f0'
s=b.decode('utf-8')
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:90],s.count(a))
 s=s.replace(a,b,1)
rep('<div class="messages" id="messages"></div>', '<div id="v95CleanStatus" hidden role="status" aria-label="Auto Clean read status"></div><div class="messages" id="messages"></div>')
rep('function apply(cid,owner,data){','''function v95ClearBadge(){const e=q('v95CleanStatus');if(e){e.hidden=true;e.replaceChildren();}}
function v95Badge(cid,owner,data){
 if(owner!==me?.id||cid!==activeConversation)return;
 const e=q('v95CleanStatus');if(!e)return;
 if(!data.limit||!Number.isInteger(data.v95_receipt)){v95ClearBadge();return;}
 const state=data.v95_receipt;
 const label=state===3?'All outgoing messages read':state===2?'Delivered, not all read':state===1?'Sent, delivery pending':'No outgoing messages';
 const signature=owner+':'+cid+':'+state;
 if(e.dataset.signature===signature&&!e.hidden)return;
 const note=make('div','Auto Clean active on this chat','v95Notice');
 const bubble=make('div',null,'v95Badge');bubble.append(make('strong','Hi Sir'));
 const meta=make('div',null,'v95Meta');meta.append(make('span','12:00 AM'));
 const tick=make('span',state>=2?'✓✓':state===1?'✓':'—','v95Tick');
 tick.dataset.state=String(state);tick.setAttribute('aria-label',label);tick.title=label;meta.append(tick);bubble.append(meta);
 e.replaceChildren(note,bubble);e.dataset.signature=signature;e.hidden=false;
}
function apply(cid,owner,data){v95Badge(cid,owner,data);''')
rep("const {data,error}=await sb.rpc('lumza_v36_seen',{p_conversation:cid,p_ids:ids.slice(i,i+500),p_leave:leave&&i+500>=ids.length}).abortSignal(AbortSignal.timeout(9000));if(error)throw error;", """const params={p_conversation:cid,p_ids:ids.slice(i,i+500),p_leave:leave&&i+500>=ids.length};let {data,error}=await sb.rpc('lumza_v95_seen',params).abortSignal(AbortSignal.timeout(9000));if(error&&['PGRST202','42883'].includes(error.code)){({data,error}=await sb.rpc('lumza_v36_seen',params).abortSignal(AbortSignal.timeout(9000)));}if(error)throw error;""")
rep('window.v36Exit=cid=>{','window.v36Exit=cid=>{v95ClearBadge();')
rep('window.v36BeforeLoad=async(cid)=>{','window.v36BeforeLoad=async(cid)=>{if(q("v95CleanStatus")?.dataset.signature?.split(":").slice(0,2).join(":")!==key(cid))v95ClearBadge();')
s+='\n<style id="v95CleanStyle">#v95CleanStatus{flex:none;padding:5px 12px;background:var(--panel,#14251e);display:flex;flex-direction:column;gap:3px}#v95CleanStatus[hidden]{display:none!important}.v95Notice{font-size:11px;text-align:center;color:var(--text,#fff)}.v95Badge{align-self:flex-end;background:#245b43;color:white;border-radius:10px;padding:6px 10px;min-width:125px}.v95Meta{display:flex;justify-content:flex-end;gap:6px;font-size:10px;color:#d2dad5}.v95Tick{font-size:14px;letter-spacing:-2px;color:#b9c3bd}.v95Tick[data-state="3"]{color:#55ef87}</style>\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v95Badge' in raw: subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');k=p.read_text()
assert k.count('versionCode = 158')==1 and k.count('versionName = "1.2.155"')==1
p.write_text(k.replace('versionCode = 158','versionCode = 159').replace('versionName = "1.2.155"','versionName = "1.2.156"'))
print('V95 Auto Clean candidate: existing V94 base verified; JS syntax checked')

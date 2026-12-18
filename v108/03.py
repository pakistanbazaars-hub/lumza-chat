from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
# A rapid inbox -> same chat transition must wait for the actual exit cleanup,
# including the read acknowledgement that precedes its server request.
replace("window.v36BeforeLoad=async(cid)=>{const owner=me?.id;try{await sync(cid,[],false,owner);}catch(e){console.warn('Auto Clean sync:',e.message);}};","""window.v36BeforeLoad=async(cid)=>{const owner=me?.id;try{const exiting=pending.get(key(cid,owner))?.promise;if(exiting)await exiting;if(owner!==me?.id)return;await sync(cid,[],false,owner);}catch(e){console.warn('Auto Clean sync:',e.message);}};""")
# Confirm visible incoming receipts even if the cached premium state is stale.
# Only the existing visibility-captured IDs are acknowledged; server permissions
# still decide whether Auto Clean applies.
replace("ticket.receipt=(async()=>{if(received.length&&st.limit!==null)await f1101Ack(received,true);})();","ticket.receipt=(async()=>{if(received.length)await f1101Ack(received,true);})();")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v36BeforeLoad=async' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
print('V108 point 03: wait for premium Auto Clean exit before reopening',flush=True)

from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
# Finish the exit receipt acknowledgement before closing the short message-code lease.
replace("const ticket={ids,promise:null};pending.set(k,ticket);ticket.promise=(async()=>{try{if(received.length&&st.limit!==null)await f1101Ack(received,true);if(me?.id!==owner)return;await sync(cid,ids,true,owner);", """const ticket={ids,promise:null,receipt:null};pending.set(k,ticket);
 ticket.receipt=(async()=>{if(received.length&&st.limit!==null)await f1101Ack(received,true);})();
 ticket.promise=(async()=>{try{await ticket.receipt.catch(()=>{});if(me?.id!==owner)return;await sync(cid,ids,true,owner);""")
replace("window.v67PendingClean=(cid,owner=me?.id)=>pending.get(key(cid,owner))?.promise||null;", """window.v67PendingClean=(cid,owner=me?.id)=>pending.get(key(cid,owner))?.promise||null;
 window.v106ExitReceipt=(cid,owner)=>pending.get(key(cid,owner))?.receipt||null;""")
# Serialize close with the actual exit receipt acknowledgement, not with UI redraw.
replace("if(old&&me?.id===old.owner)void rpc('close',old).catch(()=>{});", """if(old&&me?.id===old.owner)void rpc('close',old).catch(()=>{});""")
replace("const run=async()=>{if(me?.id!==x.owner)throw Error('Account changed');const {data,error}=await sb.rpc('lumza_v97_recipient'", """const run=async()=>{if(me?.id!==x.owner)throw Error('Account changed');
  if(action==='close'){const receipt=window.v106ExitReceipt?.(x.cid,x.owner);if(receipt){await Promise.race([Promise.resolve(receipt).catch(()=>{}),new Promise(resolve=>setTimeout(resolve,2000))]);}}
  if(me?.id!==x.owner)throw Error('Account changed');const {data,error}=await sb.rpc('lumza_v97_recipient'""")
# Retry a confirmed navigation cleanup once on a temporary failure, never fabricate receipts.
replace("await sync(cid,ids,true,owner);}catch(e){console.warn('Auto Clean exit not confirmed:',e.message);}", """try{await sync(cid,ids,true,owner);}catch(e){if(me?.id!==owner)throw e;await sync(cid,ids,true,owner);}}catch(e){console.warn('Auto Clean exit not confirmed:',e.message);}""")
s+='\n'+Path('v106/read-report.html').read_text()+'\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v106' in raw or 'v105CloseChat' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 169')==1 and s.count('versionName = "1.2.166"')==1
p.write_text(s.replace('versionCode = 169','versionCode = 170').replace('versionName = "1.2.166"','versionName = "1.2.167"'))
print('V106 Auto Clean exit receipt ordering and verified read report')

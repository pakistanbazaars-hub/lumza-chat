from pathlib import Path
import subprocess, re
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1, (old[:100],s.count(old))
 s=s.replace(old,new,1)
# Update local sender's UI immediately after confirmation, but never label a pending deletion as confirmed.
replace("function updateMessageFromRow(m){", """const v92PendingDeletes=new Set();
function v92DeleteKey(owner,cid,id){return [owner,cid,id].join(':');}
function v92DeletePending(owner,cid,ids,on){
 for(const id of ids){
  const key=v92DeleteKey(owner,cid,id);
  if(on)v92PendingDeletes.add(key);else v92PendingDeletes.delete(key);
  if(me?.id!==owner||activeConversation!==cid)continue;
  const el=document.querySelector('[data-msg="'+id+'"]');
  if(!el)continue;
  el.classList.toggle('v92Deleting',on&&!el.v34Row?.deleted_for_everyone);
  if(on)el.querySelectorAll('audio,video').forEach(a=>a.pause());
 }
}
function updateMessageFromRow(m){""")
replace("if(m.deleted_for_everyone){el.classList.remove('v73PhotoBubble','f59-photo');el.innerHTML='';", "if(m.deleted_for_everyone){el.classList.remove('v73PhotoBubble','f59-photo','v92Deleting');el.dataset.f1072Deleted='1';el.querySelectorAll('audio,video').forEach(a=>a.pause());el.innerHTML='';")
replace("if(!me||!activeConversation)return;\n const menu=$('messageActionMenu');", "if(!me||!activeConversation||v92PendingDeletes.has(v92DeleteKey(me.id,activeConversation,m.id)))return;\n const menu=$('messageActionMenu');")
old="""add('Delete for Everyone',async()=>{if(!(await window.lumzaConfirm('Delete this message for everyone?')))return;try{const {data:updated,error}=await sb.from('lumza_messages').update({deleted_for_everyone:true,deleted_at:new Date().toISOString(),deleted_by:me.id}).eq('id',m.id).eq('sender_id',me.id).select('id,conversation_id,deleted_for_everyone,deleted_at').maybeSingle();if(error)throw error;if(!updated)throw Error('Supabase did not allow deletion or this message does not belong to you.');updateMessageFromRow({...m,...updated,deleted_for_everyone:true});}catch(e){alert('Could not delete for everyone: '+e.message);}});"""
new="""add('Delete for Everyone',async()=>{const owner=me?.id,cid=m.conversation_id,key=v92DeleteKey(owner,cid,m.id);if(!owner||m.sender_id!==owner||activeConversation!==cid||v92PendingDeletes.has(key))return;if(!(await window.lumzaConfirm('Delete this message for everyone?')))return;if(me?.id!==owner||activeConversation!==cid||v92PendingDeletes.has(key))return;v92DeletePending(owner,cid,[m.id],true);try{const {data:updated,error}=await sb.from('lumza_messages').update({deleted_for_everyone:true,deleted_at:new Date().toISOString(),deleted_by:owner}).eq('id',m.id).eq('conversation_id',cid).eq('sender_id',owner).select('id,conversation_id,deleted_for_everyone,deleted_at').maybeSingle();if(error)throw error;if(!updated?.deleted_for_everyone)throw Error('Supabase did not confirm deletion.');if(me?.id===owner)updateMessageFromRow({...m,...updated,deleted_for_everyone:true});}catch(e){if(me?.id===owner){f1013Toast('Could not confirm deletion: '+e.message);if(activeConversation===cid)void loadMessages().catch(()=>{});}}finally{v92DeletePending(owner,cid,[m.id],false);}});"""
replace(old,new)
replace("else{const now=new Date().toISOString();const {data,error}=await sb.from('lumza_messages').update({deleted_for_everyone:true", "else{v92DeletePending(owner,cid,ids,true);d.close();const now=new Date().toISOString();const {data,error}=await sb.from('lumza_messages').update({deleted_for_everyone:true")
replace("if(data?.length!==ids.length)throw Error('Some messages were not eligible for deletion.');}d.close();clear();}catch(e){alert(e.message||'Delete failed');if(scope()===pickScope)await loadMessages();clear();d.close()}finally{busy=false}", "if(data?.length!==ids.length)throw Error('Some messages were not eligible for deletion.');}if(d.open)d.close();clear();}catch(e){if(me?.id===owner)alert(e.message||'Delete failed');if(scope()===pickScope)await loadMessages();clear();if(d.open)d.close()}finally{if(mode==='everyone')v92DeletePending(owner,cid,ids,false);busy=false}")
replace("if(m.deleted_for_everyone){const gone=document.createElement('div');gone.className='deleted-message';", "if(!m.deleted_for_everyone&&v92PendingDeletes.has(v92DeleteKey(me.id,m.conversation_id,m.id)))el.classList.add('v92Deleting');\n  if(m.deleted_for_everyone){const gone=document.createElement('div');gone.className='deleted-message';")
css="""<style id="v92DeletedCompact">
#messages .bubble:has(>.deleted-message),#messages .bubble.v92Deleting {
 padding:4px 7px!important;min-width:0!important;min-height:0!important;width:fit-content!important;max-width:85%!important;
 font-size:12px!important;line-height:1.25!important;gap:2px!important;border-radius:8px!important;
}
#messages .bubble>.deleted-message {font-size:12px!important;font-weight:400!important;font-style:italic!important;line-height:1.25!important;opacity:.78;white-space:normal;overflow-wrap:anywhere;}
#messages .bubble:has(>.deleted-message)>small {font-size:10px!important;line-height:1.15!important;margin:1px 0 0!important;padding:0!important;}
#messages .bubble.v92Deleting>* {display:none!important;}
#messages .bubble.v92Deleting::before {content:'Deleting…';display:block;font-size:12px!important;font-style:italic;opacity:.78;}
</style>"""
s+= '\n'+css+'\n'
p.write_text(s)
p=Path('app/build.gradle.kts');k=p.read_text()
assert k.count('versionCode = 155')==1 and k.count('versionName = "1.2.152"')==1
p.write_text(k.replace('versionCode = 155','versionCode = 156').replace('versionName = "1.2.152"','versionName = "1.2.153"'))
# Check edited inline scripts.
for raw in re.findall(r'<script(?:\\s[^>]*?)?>([\\s\\S]*?)</script\\s*>',s,re.I):
 if 'v92PendingDeletes' in raw or 'v92DeletePending' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
print('V92: compact deleted bubbles and immediate pending feedback applied')

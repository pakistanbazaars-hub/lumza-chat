# A new invitation timestamp is a new ring; do not repeatedly reopen the same unanswered invitation.
replace("function showInvite(r){if(inviteDialog?.open||starting||conf||activeCall&&activeCall.id!==r.source_call)return;", """const v107ShownInvites=new Set();
function showInvite(r){if(inviteDialog?.open||starting||conf||activeCall&&activeCall.id!==r.source_call)return;
const key=me?.id+':'+r.id+':'+(r.invited_at||'legacy');if(v107ShownInvites.has(key))return;
v107ShownInvites.add(key);if(v107ShownInvites.size>200)v107ShownInvites.delete(v107ShownInvites.values().next().value);""")
replace("async function invite(s,targets){", """async function v107Recall(s,id){
 if(!live(s)||s.recalling?.has(id))return;
 (s.recalling??=new Set()).add(id);
 try{const r=await rpc('recall',s.id,{target:id,after:s.cursor});if(live(s))apply(s,r);}
 catch(e){if(live(s))s.status.textContent=e.message||'Recall unavailable';}
 finally{s.recalling.delete(id);if(live(s))paint(s);}
}
async function invite(s,targets){""")

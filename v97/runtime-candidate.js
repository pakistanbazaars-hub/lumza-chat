// V97 candidate: recipient-controlled invitation, explicit consent and unlock UI.
// No gate is activated unless the matching reviewed server migration is deployed.
(()=>{
'use strict';
let live=null, armed=null, seq=0, dialog=null, busy=false, commandBusy=false;
const uid=()=>me?.id||null;
const rpc=async(action,peer,code=null)=>{const {data,error}=await sb.rpc('lumza_v97_recipient',{p_action:action,p_peer:peer,p_code:code}).abortSignal(AbortSignal.timeout(7000));if(error)throw error;return data;};
const node=(tag,t)=>{const e=document.createElement(tag);if(t!=null)e.textContent=t;return e;};
function ask(title,detail,choices,field=false){
 return new Promise(resolve=>{
  if(dialog)dialog.finish(null);
  const d=node('dialog');d.style.cssText='width:min(92vw,430px);max-height:80dvh;overflow:auto;background:#10251e;color:white;border:1px solid #638779;border-radius:16px;padding:18px';
  const input=node('input');input.type='password';input.autocomplete='off';input.placeholder='Message code';input.maxLength=64;input.style.cssText='width:100%;padding:12px;margin:8px 0';
  const finish=value=>{if(dialog?.d!==d)return;dialog=null;input.value='';d.close();d.remove();resolve(value);};
  dialog={d,finish};d.append(node('h2',title),node('p',detail));if(field)d.append(input);
  for(const [label,value] of choices){const b=node('button',label);b.type='button';b.style.cssText='display:block;width:100%;padding:12px;margin:6px 0;border-radius:8px';b.onclick=()=>finish(value==='code'?{code:input.value}:value);d.append(b);}
  d.addEventListener('cancel',e=>{e.preventDefault();finish(null);});document.body.append(d);d.showModal();
 });
}
async function leave(){
 const prev=live;live=null;armed=null;seq++;if(dialog)dialog.finish(null);
 if(prev&&prev.owner===uid())try{await rpc('close',prev.peer);}catch(e){console.warn('Code Lock close:',e.message);}
}
window.v97BeforeChat=async(user,group)=>{
 if(group||!uid()||!user?.user_id){await leave();return true;}
 const peer=user.user_id,owner=uid();if(live?.peer===peer&&live.owner===owner)return true;
 if(live||armed)await leave();const ticket=++seq;
 const valid=()=>ticket===seq&&uid()===owner;
 let state;
 try{state=await rpc('state',peer);}catch(e){if(['PGRST202','42883'].includes(e.code))return true;console.warn('Code Lock state:',e.message);return true;}
 if(!valid())return false;
 if(state?.status==='off')return true;
 if(state?.status==='offered'){
  const answer=await ask('Optional Message Code Lock','An administrator has offered a code lock for this chat. If you enable it, incoming messages from this chat partner wait until you type the code in the normal chat message box and tap Send. Push alerts for this chat are paused. Read messages are removed from your own chat history when you leave. You can turn it off at any time. Normal chatting remains available if you decline.',[['Agree & enable','agree'],['Continue without lock','decline'],['Cancel',null]]);
  if(!valid()||!answer)return false;
  if(answer==='decline'){try{await rpc('revoke',peer);}catch{}return true;}
  try{state=await rpc('agree',peer,state.offer);}catch(e){alert(e.message||'Could not save consent');return false;}
 }
 if(state?.status!=='enabled')return true;
 armed={peer,owner};return valid();
};
window.v99HandleComposer=async(typed,file,conv,owner)=>{
 const peer=activeUser?.user_id, a=armed;
 if(file||!typed||!a||a.owner!==owner||a.peer!==peer||new TextEncoder().encode(typed.trim()).length>64)return false;
 if(commandBusy)return true;
 commandBusy=true;
 const same=()=>armed===a&&uid()===owner&&activeConversation===conv&&activeUser?.user_id===peer;
 try{
  const {data,error}=await sb.rpc('lumza_v99_composer_command',{p_peer:peer,p_text:typed}).abortSignal(AbortSignal.timeout(7000));
  if(error)throw error;
  if(!same()){if(data?.unlocked)void rpc('close',peer).catch(()=>{});return true;}
  if(!data?.consumed)return false;
  if(!data?.unlocked){alert('Code could not be accepted. Please try again.');return true;}
  live={peer,owner};
  const input=$('messageInput');
  if(input.value.trim()===typed){input.value='';resizeMessageInput();input.focus();}
  await loadMessages();
  // Fetch older visible pages too; messages unavailable while locked now become readable.
  while(same()&&live?.peer===peer&&hasOlderMessages&&olderMessagesCursor){
   const previous=olderMessagesCursor;
   await loadOlderMessages();
   if(olderMessagesCursor===previous)break;
  }
  if(same())$('messages').scrollTop=$('messages').scrollHeight;
  return true;
 }catch(e){if(same())alert('Could not check or load the message code. Please try again.');return true;}
 finally{commandBusy=false;}
};

window.v97LeaveChat=()=>{void leave();};
document.addEventListener('visibilitychange',()=>{if(document.hidden&&(live||armed)){const prev=live||armed;void leave();if(activeUser?.user_id===prev.peer&&typeof closeChat==='function')closeChat(false);}});
setInterval(async()=>{
 const now=live;if(!now||busy||document.hidden)return;
 if(now.owner!==uid()||activeUser?.user_id!==now.peer||!document.body.classList.contains('chat-mode')){void leave();return;}
 busy=true;
 try{const s=await rpc('renew',now.peer);if(live===now&&!s?.unlocked){void leave();closeChat(false);}}catch(e){if(live===now){void leave();closeChat(false);}}finally{busy=false;}
},10000);
})();

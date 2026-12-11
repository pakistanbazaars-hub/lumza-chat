// V97 draft administration panel. Requires existing LUMZA authenticated sb session.
(()=>{'use strict';
const el=(tag,text)=>{const n=document.createElement(tag);if(text!=null)n.textContent=text;return n};
const rpc=async(name,args)=>{const {data,error}=await sb.rpc(name,args);if(error)throw Error(error.message);return data};
const admin=()=>!!(isAdmin&&me?.id);
function open(){
 if(!admin()||document.getElementById('v97DraftDialog'))return;
 const owner=me.id,d=el('dialog');d.id='v97DraftDialog';d.style.cssText='width:min(94vw,480px);max-height:85dvh;overflow:auto;background:#18312a;color:white;border:1px solid #75998b;border-radius:15px;padding:16px';
 const status=el('p','Select any number, including 0000. Enable requests require recipient approval. Disable restores normal delivery.');status.setAttribute('role','status');
 const btn=(t,fn)=>{const b=el('button',t);b.type='button';b.className='btn';b.onclick=fn;return b};
 const selection={recipient:null,peer:null};const alive=()=>d.isConnected&&admin()&&me.id===owner;
 function picker(key,label){
  const section=el('section'),input=el('input'),list=el('div'),picked=el('p','Not selected');input.type='search';input.placeholder='Name or number';input.maxLength=150;input.autocomplete='off';
  let seq=0;const search=async()=>{const version=++seq;selection[key]=null;picked.textContent='Not selected';list.replaceChildren();if(!alive()||!input.value.trim())return;
   try{const data=await rpc('lumza_f85_directory',{p_agents:false,p_search:input.value.trim(),p_offset:0});if(!alive()||seq!==version)return;
    for(const row of data?.rows||[]){const title=(row.display_name||'Unnamed')+' — '+(row.agent_number||row.original_number||row.username||'');list.append(btn(title,()=>{selection[key]=row.user_id;picked.textContent=title;list.replaceChildren();}));}
    if(!list.children.length)list.append(el('p','No matching accounts.'));
   }catch(e){if(alive()&&seq===version)status.textContent=e.message;}
  };
  input.oninput=()=>{seq++;selection[key]=null;picked.textContent='Not selected';list.replaceChildren();};
  section.append(el('h3',label),input,btn('Search',search),picked,list);return section;
 }
 const all=el('input');all.type='checkbox';const scope=el('label',' All existing one-to-one chats for selected number');scope.prepend(all);const code=el('input');code.type='password';code.placeholder='New code (e.g. Moto)';code.maxLength=64;code.autocomplete='new-password';
 let busy=false;
 const records=el('div');
 async function refresh(){
  if(!alive()||!selection.recipient)return;
  const recipient=selection.recipient;
  try{const rows=await rpc('lumza_v97_admin_draft',{p_action:'list',p_recipient:recipient});
   if(!alive()||selection.recipient!==recipient)return;
   records.replaceChildren(el('h3','Saved settings'));
   const relevant=(Array.isArray(rows)?rows:[]).filter(r=>all.checked||!selection.peer||r.peer_id===selection.peer);
   for(const r of relevant)records.append(el('p',r.status==='enabled'?'Enabled':r.status==='offered'?'Awaiting recipient approval':'Disabled'));
   if(!relevant.length)records.append(el('p','No matching code lock setting.'));
  }catch(e){if(alive())status.textContent=e.message;}
 }
 async function change(disable){
  if(!alive()||busy)return;
  if(!selection.recipient||(!all.checked&&(!selection.peer||selection.recipient===selection.peer))||(!disable&&!code.value.trim())){status.textContent='Select number and chat (or all existing chats); enter a new code to enable or edit.';return;}
  if(all.checked&&!confirm((disable?'Disable':'Offer or change code for')+' all existing direct chats for this selected account?'))return;
  busy=true;save.disabled=off.disabled=true;
  try{
   const out=await rpc('lumza_v97_admin_draft',{p_action:disable?(all.checked?'cancel_all':'cancel'):(all.checked?'save_all':'save'),p_recipient:selection.recipient,p_peer:all.checked?null:selection.peer,p_code:disable?null:code.value});
   if(alive()){code.value='';status.textContent=disable?'Disabled: '+out.count+' chat(s).':'Code saved for '+out.count+' chat(s). Awaiting recipient approval.';await refresh();}
  }catch(e){if(alive())status.textContent=e.message;}finally{busy=false;save.disabled=off.disabled=false;}
 }
 const save=btn('Enable / Edit Code',()=>change(false)),off=btn('Disable',()=>change(true));
 const close=()=>{code.value='';d.close();d.remove()};d.addEventListener('cancel',e=>{e.preventDefault();close()});
 d.append(btn('‹ Back',close),el('h2','Message Code Lock'),status,picker('recipient','Select number / recipient account'),scope,picker('peer','One-to-one chat partner (optional for all chats)'),el('label','New code (case insensitive)'),code,save,off,btn('Check saved settings',refresh),records);document.body.append(d);d.showModal();
}
function mount(){const home=document.getElementById('f89Home');if(!home||!admin()||document.getElementById('v97DraftAdmin'))return;
 const b=el('button','Message Code Lock');b.type='button';b.className='f89Card';b.id='v97DraftAdmin';b.onclick=open;home.append(b);
}
setInterval(mount,1000);mount();
})();

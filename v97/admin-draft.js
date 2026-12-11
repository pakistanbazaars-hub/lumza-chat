// V97 draft administration panel. Requires existing LUMZA authenticated sb session.
(()=>{'use strict';
const el=(tag,text)=>{const n=document.createElement(tag);if(text!=null)n.textContent=text;return n};
const rpc=async(name,args)=>{const {data,error}=await sb.rpc(name,args);if(error)throw Error(error.message);return data};
const admin=()=>!!(isAdmin&&me?.id);
function open(){
 if(!admin()||document.getElementById('v97DraftDialog'))return;
 const owner=me.id,d=el('dialog');d.id='v97DraftDialog';d.style.cssText='width:min(94vw,480px);max-height:85dvh;overflow:auto;background:#18312a;color:white;border:1px solid #75998b;border-radius:15px;padding:16px';
 const status=el('p','Draft only. No message delivery changes until recipient consent and release verification.');status.setAttribute('role','status');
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
 const code=el('input');code.type='password';code.placeholder='Proposed code';code.maxLength=64;code.autocomplete='new-password';
 let busy=false;
 const save=btn('Save draft',async()=>{
  if(!alive()||busy)return;if(!selection.recipient||!selection.peer||selection.recipient===selection.peer||!code.value.trim()){status.textContent='Select two different accounts and enter a code.';return;}
  busy=true;save.disabled=true;
  try{const out=await rpc('lumza_v97_admin_draft',{p_action:'save',p_recipient:selection.recipient,p_peer:selection.peer,p_code:code.value});if(alive()){code.value='';status.textContent=out?.status==='draft_only'?'Draft saved. Not active.':'Unexpected response.';}}catch(e){if(alive())status.textContent=e.message;}finally{busy=false;save.disabled=false;}
 });
 const close=()=>{code.value='';d.close();d.remove()};d.addEventListener('cancel',e=>{e.preventDefault();close()});
 d.append(btn('‹ Back',close),el('h2','Message Code Lock — V97 Draft'),status,picker('recipient','Recipient account'),picker('peer','One-to-one chat partner'),el('label','Proposed code (case insensitive)'),code,save);document.body.append(d);d.showModal();
}
function mount(){const home=document.getElementById('f89Home');if(!home||!admin()||document.getElementById('v97DraftAdmin'))return;
 const b=el('button','Message Code Lock — Draft');b.type='button';b.className='f89Card';b.id='v97DraftAdmin';b.onclick=open;home.append(b);
}
setInterval(mount,1000);mount();
})();

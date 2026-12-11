(()=>{'use strict';
let owner=null, ids=new Set(), ready=false, busy=false, last=0;
const current=()=>typeof me!=='undefined'&&me?.id||null;
function sync(){const u=current();if(u===owner)return;owner=u;ids=new Set();ready=false;last=0;
 if(u)try{const saved=JSON.parse(localStorage.getItem('lumza_v100_locks_'+u)||'[]');if(Array.isArray(saved))ids=new Set(saved);}catch{}
}
window.v100IsLocked=(cid,u)=>{sync();return !!owner&&(!u||u===owner)&&ids.has(cid);};
window.v100PrivacyUnknown=()=>{sync();return !!owner&&!ready;};
async function refresh(force=false){sync();const u=owner;if(!u||busy||(!force&&Date.now()-last<3000))return;
 busy=true;last=Date.now();
 try{const {data,error}=await sb.rpc('lumza_v100_locked_conversations').abortSignal(AbortSignal.timeout(5000));if(error)throw error;
 if(current()!==u)return;const next=new Set(Array.isArray(data)?data:[]);const changed=!ready||next.size!==ids.size||[...next].some(x=>!ids.has(x));ids=next;ready=true;
 try{localStorage.setItem('lumza_v100_locks_'+u,JSON.stringify([...ids]));}catch{}
 if(changed&&typeof renderDirectory==='function'&&typeof cachedDirectory!=='undefined'&&cachedDirectory&&document.body&&!document.body.classList.contains('chat-mode'))renderDirectory(cachedDirectory);
 // Repaint unread badges after the directory is regenerated.
 if(changed&&typeof window.f1028Count==='function'&&typeof chatOrderCache!=='undefined'){
  for(const row of document.querySelectorAll('#userList [data-f44-key]')){
   const k=row.dataset.f44Key||'',c=k.startsWith('g:')?k.slice(2):chatOrderCache.byPeer?.[k.slice(2)];
   if(ids.has(c)){row.querySelector('.f1028unread')?.remove();row.classList.remove('f1028new');}
  }
 }
 }catch(e){console.warn('Code lock directory state:',e.message);}finally{busy=false;}
}
window.v100RefreshLocks=()=>refresh(true);
setInterval(()=>void refresh(),3000);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)void refresh(true);});
void refresh(true);
})();
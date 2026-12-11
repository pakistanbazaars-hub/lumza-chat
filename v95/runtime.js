// V95: a normal in-flow chat bubble, never a real transmitted message.
let v95Owner='',v95Watch=new Map(),v95Busy=false,v95Bubble=null,v95PaintQueued=false;
function v95Account(){
 const owner=me?.id||'';
 if(owner!==v95Owner){
  v95ClearBadge();v95Owner=owner;v95Watch=new Map();
  if(owner)try{const saved=JSON.parse(localStorage.getItem('lumza_v95_receipts_'+owner)||'[]');for(const [cid,r] of saved)if(f55Uuid(cid)&&r&&Number.isInteger(r.state))v95Watch.set(cid,r);}catch{}
 }
 return owner;
}
function v95Save(){if(!v95Owner)return;try{localStorage.setItem('lumza_v95_receipts_'+v95Owner,JSON.stringify([...v95Watch].slice(-80)));}catch{}}
function v95ClearBadge(){v95Bubble?.remove();v95Bubble=null;}
function v95Bell(){
 const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('class','v95Bell');svg.setAttribute('aria-hidden','true');
 for(const d of ['M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9','M10 21h4']){const p=document.createElementNS(ns,'path');p.setAttribute('d',d);p.setAttribute('fill','none');p.setAttribute('stroke','currentColor');p.setAttribute('stroke-width','2');p.setAttribute('stroke-linecap','round');p.setAttribute('stroke-linejoin','round');svg.append(p);}return svg;
}
function v95Notify(){
 if(document.hidden||!v95Owner||v95Owner!==me?.id)return;
 try{playSound('delivery');}catch{}
 q('v95ReadBell')?.remove();const notice=make('div',null,'v95ReadBell');notice.id='v95ReadBell';notice.setAttribute('role','status');notice.append(v95Bell(),make('span','Messages read'));document.body.append(notice);setTimeout(()=>notice.remove(),3000);
}
function v95Paint(){
 const owner=v95Account(),cid=activeConversation,pane=q('messages'),rec=v95Watch.get(cid);
 if(!owner||!cid||!pane||!rec||activeUser?.group||!document.body.classList.contains('chat-mode')){v95ClearBadge();return;}
 const signature=owner+':'+cid+':'+rec.state;
 if(!v95Bubble||v95Bubble.dataset.scope!==signature){
  v95ClearBadge();const b=make('div',null,'bubble mine v95ReadMarker');b.dataset.scope=signature;b.setAttribute('aria-label',rec.state===3?'Hi Sir. Messages read.':'Hi Sir. Premium read status.');
  const body=make('div','Hi Sir','message-body');if(rec.state===3)body.classList.add('v95ReadText');b.append(body);
  const meta=make('small','12:00 AM');if(rec.state===3)meta.append(v95Bell());b.append(meta);v95Bubble=b;
 }
 // Keep it in the scrollable message history, above newer messages; no data-msg ID, so it is never selected, sent, counted, or deleted.
 if(pane.firstElementChild!==v95Bubble)pane.prepend(v95Bubble);
}
function v95QueuePaint(){if(v95PaintQueued)return;v95PaintQueued=true;requestAnimationFrame(()=>{v95PaintQueued=false;v95Paint();});}
function v95Accept(cid,owner,data){
 if(owner!==v95Account()||!cid||!data)return;
 if(!Object.prototype.hasOwnProperty.call(data,'v95_receipt')){if(!data.limit){v95Watch.delete(cid);v95Save();v95QueuePaint();}return;}
 if(!data.limit){v95Watch.delete(cid);v95Save();v95QueuePaint();return;}
 const state=data.v95_receipt;if(!Number.isInteger(state)||state<0||state>3)return;
 const prior=v95Watch.get(cid),stamp=Date.parse(data.v95_checked_at)||0,latest=String(data.v95_latest||'');
 if(prior&&stamp&&prior.stamp>stamp)return;
 v95Watch.delete(cid);v95Watch.set(cid,{state,latest,stamp});
 while(v95Watch.size>80)v95Watch.delete(v95Watch.keys().next().value);
 v95Save();
 if(prior&&state===3&&(prior.state===1||prior.state===2||prior.latest!==latest)&&latest)v95Notify();
 v95QueuePaint();
}
window.v95IsClean=(owner,cid)=>owner===v95Account()&&v95Watch.has(cid);
const v95Pane=q('messages');if(v95Pane)new MutationObserver(v95QueuePaint).observe(v95Pane,{childList:true});
new MutationObserver(v95QueuePaint).observe(document.body,{attributes:true,attributeFilter:['class']});
async function v95Poll(){
 const owner=v95Account();if(!owner||document.hidden||v95Busy)return;
 const ids=[...v95Watch.keys()];if(activeConversation&&!activeUser?.group&&!ids.includes(activeConversation))ids.push(activeConversation);
 if(!ids.length)return;v95Busy=true;
 try{const {data,error}=await sb.rpc('lumza_v95_receipts',{p_conversations:ids}).abortSignal(AbortSignal.timeout(9000));if(!error&&owner===me?.id)for(const row of data||[])v95Accept(row.conversation_id,owner,row);}catch{}finally{v95Busy=false;}
}
setInterval(v95Poll,2500);
document.addEventListener('visibilitychange',()=>{if(!document.hidden){v95QueuePaint();void v95Poll();}});

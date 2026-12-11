(()=>{
 let pending=null,busy=false,generation=0,queue=null;
 const list=$('userList'),view=$('chatsView');
 const strip=document.createElement('div');strip.id='v89ShareStrip';strip.hidden=true;strip.style.cssText='display:flex;align-items:center;gap:8px;padding:8px 12px;background:var(--panel,#163139);color:var(--text,#fff);flex:none';
 const label=document.createElement('span');label.style.flex='1';label.setAttribute('role','status');label.textContent='Choose a chat to share';
 const button=(text,fn)=>{const b=document.createElement('button');b.type='button';b.className='btn';b.textContent=text;b.onclick=fn;return b;};
 strip.append(label,button('Cancel',()=>reset()));view.insertBefore(strip,view.firstChild);
 const style=document.createElement('style');style.textContent='#v89ShareStrip[hidden],#v98ShareQueue[hidden]{display:none!important}#v98ShareQueue{max-height:25dvh;overflow:auto;padding:8px;display:grid;gap:6px}#v98ShareQueue button{text-align:left;overflow-wrap:anywhere}';document.head.append(style);
 function reset(clear=true){const p=pending;pending=null;busy=false;++generation;strip.hidden=true;label.textContent='Choose a chat to share';if(clear&&p)try{window.LUMZAAndroid.f1092ClearShare(p.owner,p.share.token)}catch(_){}}
 function clearQueue(){queue?.panel.remove();queue=null;}
 function current(p,g){return pending===p&&generation===g&&me?.id===p.owner;}
 function imageType(f){const t=String(f.type||'').toLowerCase();if(t.startsWith('image/'))return t;return ({jpg:'image/jpeg',jpeg:'image/jpeg',png:'image/png',webp:'image/webp',gif:'image/gif',heic:'image/heic',heif:'image/heif'})[String(f.name||'').split('.').pop().toLowerCase()]||'';}
 function fileType(f){return imageType(f)||String(f.type||'').toLowerCase()||'application/octet-stream';}
 const queueValid=q=>queue===q&&me?.id===q.owner&&chatHistoryOpen&&activeConversation===q.cid;
 function stage(file,text){
  if(selectedMedia||$('messageInput').value.trim())throw Error('Send or clear the current draft first.');
  selectMedia(file);
  if(!selectedMedia)throw Error('Attachment type or size is not supported.');
  $('messageInput').value=text||'';resizeMessageInput();
 }
 function openQueue(files,text,owner,cid){
  clearQueue();const panel=document.createElement('div');panel.id='v98ShareQueue';
  const title=document.createElement('span');const q={files:files.slice(),text,owner,cid,panel};queue=q;
  const draw=()=>{if(!queueValid(q)){clearQueue();return;}panel.replaceChildren();title.textContent='Shared attachments — select a file, then Send in chat ('+q.files.length+' left)';panel.append(title);
   for(const file of q.files){panel.append(button(file.name,()=>{if(!queueValid(q))return;try{stage(file,q.text);q.text='';q.files.splice(q.files.indexOf(file),1);if(!q.files.length)clearQueue();else draw();}catch(e){title.textContent=e.message;}}));}
   panel.append(button('Cancel remaining files',clearQueue));};
  $('attachmentPreview').before(panel);draw();
 }
 window.v89BeginPhotoShare=(share,owner)=>{
  if(!Array.isArray(share.files)||(!share.files.length&&!String(share.text||'').trim())||me?.id!==owner)return false;
  if(pending?.share.token===share.token)return true;
  if(pending)reset(false);
  if(chatHistoryOpen)closeChat(false);
  if(chatHistoryOpen)return false;
  clearQueue();activateAppView('chatsView',false);if($('directorySearch'))$('directorySearch').value='';hideChatActionMenu();
  pending={share,owner};strip.hidden=false;
  const photos=share.files.length>0&&share.files.every(imageType);
  label.textContent=photos?(share.files.length===1?(window.v90PublicSettings?.sharePrompt||'Choose a chat to share photo'):'Choose a chat to share '+share.files.length+' photos'):(share.files.length?'Choose a chat to share '+(share.files.length===1?'file':share.files.length+' files'):'Choose a chat to share text');
  renderDirectory(cachedDirectory);void loadUsers().catch(()=>{});return true;
 };
 list.addEventListener('click',async e=>{
  const p=pending,row=e.target.closest?.('.contact[data-f44-key]');if(!p||!row||currentAppView!=='chatsView'||chatHistoryOpen)return;
  e.preventDefault();e.stopImmediatePropagation();if(busy)return;
  if(me?.id!==p.owner){reset(false);return;}
  const key=row.dataset.f44Key||'',id=key.slice(2);let group=null,user=null;
  if(key.startsWith('u:')){user=cachedDirectory.find(u=>u.user_id===id);const cid=chatOrderCache.byPeer[id];if(!user||window.f76IsHidden?.(user,null)||f1058Blocked(id,cid)||chatOrderCache.preferences?.[cid]?.is_locked||JSON.parse(localStorage.getItem(localKey('locked_chats'))||'[]').includes(id))return;}
  else if(key.startsWith('g:')){group=chatOrderCache.byConversation[id];if(!group||chatDeleted(id)||window.f76IsHidden?.(null,group)||chatOrderCache.preferences?.[id]?.is_locked)return;user={user_id:'group:'+id,group:true,group_name:group.group_name};}else return;
  busy=true;const g=generation;label.textContent='Opening shared item…';
  try{
   const files=[];let total=0;
   for(const f of p.share.files){if(!current(p,g))return;if(f.size>50*1024*1024)throw Error('Shared file must be 50 MB or smaller.');const r=await fetch('/lumza-share/'+encodeURIComponent(p.share.token)+'/'+f.index,{cache:'no-store'});if(!r.ok)throw Error('Shared file is no longer available.');const blob=await r.blob();total+=blob.size;if(!blob.size||blob.size>50*1024*1024||total>150*1024*1024)throw Error('Invalid or oversized attachment.');files.push(new File([blob],f.name||'attachment',{type:fileType(f)}));}
   if(!current(p,g)||currentAppView!=='chatsView'||chatHistoryOpen)return;
   await openChat(user,group);if(!current(p,g))return;
   if(!chatHistoryOpen||activeUser?.user_id!==user.user_id||!activeConversation||(group&&activeConversation!==group.id))throw Error('Could not open this chat.');
   if(selectedMedia||$('messageInput').value.trim())throw Error('Send or clear the current draft first.');
   const text=p.share.text||'';
   if(files.length&&files.every(f=>f.type.startsWith('image/'))){$('messageInput').value=text;window.f50Preview(files);if($('f50photo')?.hidden!==false)throw Error('Photo preview unavailable.');}
   else if(files.length===1)stage(files[0],text);
   else if(files.length>1)openQueue(files,text,p.owner,activeConversation);
   else{$('messageInput').value=text;resizeMessageInput();}
   reset(); // Nothing is sent without the user's normal Send action.
  }catch(err){if(current(p,g)){label.textContent=err?.message||'Could not open shared item.';if(chatHistoryOpen)closeChat(false);}}
  finally{if(current(p,g))busy=false;}
 },true);
 setInterval(()=>{if(queue&&!queueValid(queue))clearQueue();if(!pending)return;if(me?.id!==pending.owner){reset(false);return;}if(!busy&&(currentAppView!=='chatsView'||chatHistoryOpen))reset();},250);
 window.addEventListener('popstate',()=>{if(pending&&!busy)reset();if(queue)clearQueue();},true);
})();

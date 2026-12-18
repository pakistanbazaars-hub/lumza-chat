# Switch the local camera across all conference video senders, keeping audio connected.
replace("controls.append(cam);}","controls.append(cam);const flip=btn('Switch Camera',()=>void v107SwitchCamera(s,flip));controls.append(flip);}")
replace("cam.classList.toggle('f1081Green',on);paintMain(s);","cam.classList.toggle('f1081Green',on);paint(s);")
replace("function trackStream(s,uid){","""async function v107SwitchCamera(s,b){
 if(!live(s)||s.switching)return;
 if(s.source&&activeCall?.id===s.source&&!s.handoff){s.status.textContent='Wait until conference connects.';return;}
 const old=s.stream.getVideoTracks()[0];if(!old||old.readyState!=='live'||!old.enabled){s.status.textContent='Turn on your camera first.';return;}
 const settings=old.getSettings(),previous=settings.facingMode||s.v107Facing||'user',next=previous==='environment'?'user':'environment';
 s.switching=true;b.disabled=true;let replacement=null,released=false;const changed=new Set();
 const capture=async v=>{const stream=await navigator.mediaDevices.getUserMedia({audio:false,video:{...v,width:{ideal:640},height:{ideal:480},frameRate:{ideal:24,max:24}}});const t=stream.getVideoTracks()[0];if(!t)throw Error('Camera unavailable');return t;};
 const swap=async(track,from)=>{for(const p of s.peers.values()){const sender=p.pc.getSenders().find(x=>x.track===from);if(sender){await sender.replaceTrack(track);changed.add(sender);}}};
 try{
  try{replacement=await capture({facingMode:{exact:next}});}catch(e){if(!live(s)||!['NotReadableError','AbortError'].includes(e.name))throw e;old.stop();released=true;replacement=await capture({facingMode:{exact:next}});}
  if(!live(s))throw Error('Call ended');
  await swap(replacement,old);if(!live(s))throw Error('Call ended');
  s.stream.removeTrack(old);s.stream.addTrack(replacement);s.v107Facing=next;old.stop();replacement=null;s.status.textContent='';paint(s);
 }catch(e){
  if(live(s)){
   let restore=old;
   if(released){try{restore=await capture(settings.deviceId?{deviceId:{exact:settings.deviceId}}:{facingMode:{exact:previous}});}catch(_){restore=null;}}
   if(!live(s)){if(restore&&restore!==old)restore.stop();}
   else if(restore){for(const sender of changed)try{await sender.replaceTrack(restore);}catch(_){}if(released){try{await swap(restore,old);}catch(_){}s.stream.removeTrack(old);s.stream.addTrack(restore);} }
   s.status.textContent='Could not switch camera. Audio continues.';paint(s);
  }
 }finally{replacement?.stop();s.switching=false;b.disabled=false;}
}
function trackStream(s,uid){""")

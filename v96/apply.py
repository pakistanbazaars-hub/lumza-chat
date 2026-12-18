from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def swap(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
# 01: maintain the original call until conference audio AND video arrive.
swap("if(!incoming||!live(s)||s.handoff||activeCall?.id!==s.source)return;s.handoff=true;", """if(!incoming||!live(s)||s.handoff||activeCall?.id!==s.source)return;
 if(s.kind==='video'&&!hasVideo(p.stream)&&hasVideo(remoteStream))return;
 s.handoff=true;""")
# Show a live track as soon as it is available; video playback events, rather than
# replacing the streams, refresh the selected tile. Keep one audio element per peer.
swap("e.track.onmute=()=>paint(s);audio.play()", "e.track.onmute=()=>paint(s);e.track.onended=()=>paint(s);audio.play()")
swap("const video=el('video');video.autoplay=true;video.playsInline=true;video.muted=true;const icon=logo()", "const video=el('video');video.autoplay=true;video.playsInline=true;video.muted=true;video.addEventListener('loadeddata',()=>{if(live(s))paintMain(s);});const icon=logo()")
# If the direct source lacks a live camera track, explicitly acquire one for a video conference.
swap("return new MediaStream(tracks);}\n return navigator.mediaDevices.getUserMedia", """if(kind==='video'&&!tracks.some(t=>t.kind==='video')){
 try{const camera=await navigator.mediaDevices.getUserMedia({audio:false,video:{facingMode:'user',width:{ideal:640},height:{ideal:480},frameRate:{ideal:20,max:24}}});tracks.push(...camera.getVideoTracks());}catch(e){tracks.forEach(t=>t.stop());throw e;}
 }return new MediaStream(tracks);}
 return navigator.mediaDevices.getUserMedia""")
# 04: send queued conference signaling immediately without overlapping sync RPCs.
swap("function send(s,id,kind,payload){if(live(s)&&s.out.length<600)s.out.push({to:id,kind,payload:{...payload,_key:crypto.randomUUID()}});}", """function send(s,id,kind,payload){if(live(s)&&s.out.length<600){s.out.push({to:id,kind,payload:{...payload,_key:crypto.randomUUID()}});if(!s.busy)queueMicrotask(()=>void sync(s));}}""")
swap("s.poll=setInterval(()=>void sync(s),1100);paint(s);void sync(s);","s.poll=setInterval(()=>{if(s.out.length||[...s.peers.values()].some(p=>p.pc.connectionState!=='connected'))void sync(s);else if(Date.now()-s.lastGood>=1100)void sync(s);},550);paint(s);void sync(s);")
# 05: status list displays only 24-hour items; do not delete records/storage
# or change publishing permissions on production DB.
old="select('id,title,path,duration_seconds,kind,publisher').order('created_at',{ascending:false})"
assert s.count(old)==2,s.count(old)
s=s.replace(old,"select('id,title,path,duration_seconds,kind,publisher,created_at').gt('created_at',new Date(Date.now()-86400000).toISOString()).order('created_at',{ascending:false})")
# 02/03: scope visual overrides to direct call video and conference elements.
# Hide only the movable preview, not the stream, mic, main screen, or call.
extra=Path('v96/call-ui.html').read_text()
s+='\n'+extra+'\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v96Restore' in raw or 'function ensurePeer(s,m)' in raw or 'function v70SetRows' in raw:
  subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');k=p.read_text()
assert k.count('versionCode = 159')==1 and k.count('versionName = "1.2.156"')==1
p.write_text(k.replace('versionCode = 159','versionCode = 160').replace('versionName = "1.2.156"','versionName = "1.2.157"'))
print('V96 targeted call UI, conference signaling and status age filter applied')

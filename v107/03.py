# Use a clear ringing state and promptly check pending invitations while app is visible.
replace("m.state==='invited'?'Invited':m.user_id===s.owner","m.state==='invited'?'Ringing…':m.user_id===s.owner")
replace("setInterval(()=>{if(conf&&me?.id!==conf.owner)void stop(conf,false);void inbox();},4000);","setInterval(()=>{if(conf&&me?.id!==conf.owner)void stop(conf,false);void inbox();},1800);")
# Standard tap as well as swipe to answer, without issuing two join requests.
replace("b.onclick=e=>{if(e.detail===0)action();};","b.onclick=e=>{if(b.dataset.v107Swipe==='1'){delete b.dataset.v107Swipe;return;}action();};")
replace("if(ok)action();});b.addEventListener('pointercancel'","if(ok){b.dataset.v107Swipe='1';action();setTimeout(()=>delete b.dataset.v107Swipe,500);}});b.addEventListener('pointercancel'")
# Suppress duplicate acceptance/decline and end the ring immediately on decision.
replace("const accept=btn('↑ Accept',()=>void join(r,d),'f1081Green');const reject=btn('↑ Decline',()=>{close(d);void rpc('decline',r.id).catch(()=>{});},'f1081Red');","const accept=btn('↑ Accept',()=>{if(starting||!d.open)return;f1078StopRing();void join(r,d);},'f1081Green');const reject=btn('↑ Decline',()=>{if(starting||!d.open)return;close(d);void rpc('decline',r.id).catch(()=>{});},'f1081Red');")

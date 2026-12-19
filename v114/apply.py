from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
# Compatibility for accounts that previously signed in using a registered phone number.
rep('placeholder="Enter username or assigned number"','placeholder="Username or registered number"')
rep('Enter your account details.','Enter your username or registered number.')
# A slow membership lookup must not require another notification tap.
rep("""   const [g,members]=await Promise.all([
    sb.from('lumza_conversations').select('*').eq('id',c.cid).maybeSingle().abortSignal(AbortSignal.timeout(4500)),
    sb.from('lumza_conversation_members').select('user_id').eq('conversation_id',c.cid).abortSignal(AbortSignal.timeout(4500))
   ]);""","""   let g,members;
   for(const delay of [0,250,800]){
    if(delay)await v112Delay(delay);
    if(!live()||chatLoadToken!==startToken||!fV17NoticeAllowed(c,owner))return;
    try{
     [g,members]=await Promise.all([
      sb.from('lumza_conversations').select('*').eq('id',c.cid).maybeSingle().abortSignal(AbortSignal.timeout(4500)),
      sb.from('lumza_conversation_members').select('user_id').eq('conversation_id',c.cid).abortSignal(AbortSignal.timeout(4500))
     ]);
     if(!g.error&&!members.error&&g.data&&members.data?.some(x=>x.user_id===owner)&&members.data?.some(x=>x.user_id===c.uid))break;
    }catch(e){g=null;members=null;}
   }
   if(!g||!members)return;""")
rep("if(!(chatHistoryOpen&&activeConversation===c.cid)){\n    let finished=false;const opening=Promise.resolve(openChat(u,group?g.data:null,{verifiedRoute:true,cid:c.cid}));opening.then(()=>finished=true,()=>finished=true);","let opening=null;\n   if(!(chatHistoryOpen&&activeConversation===c.cid)){\n    let finished=false;opening=Promise.resolve(openChat(u,group?g.data:null,{verifiedRoute:true,cid:c.cid}));opening.then(()=>finished=true,()=>finished=true);")
rep("""   const found=await v112LoadNoticeRows(owner,c.cid,c.uid,ids,token,live);if(found&&live()){await v112Delay(500);if(v112NoticeScope(owner,c.cid,c.uid,token)&&ids.some(id=>!$('messages').querySelector('[data-msg="'+id+'"]')))await v112LoadNoticeRows(owner,c.cid,c.uid,ids,token,live);}""","""   const found=await v112LoadNoticeRows(owner,c.cid,c.uid,ids,token,live);
   const verifyAgain=async()=>{if(live()&&v112NoticeScope(owner,c.cid,c.uid,token)&&ids.some(id=>!$('messages').querySelector('[data-msg="'+id+'"]')))await v112LoadNoticeRows(owner,c.cid,c.uid,ids,token,live);};
   // A slower normal history request may finish after the first exact-ID request.
   // Recheck after it settles; do not reopen a chat or resurrect a cleared message.
   if(opening)await Promise.race([opening.catch(()=>{}),v112Delay(3500)]);
   if(live())await verifyAgain();""")
rep("&&!f1058Blocked(peerId,cid)&&!f1058HiddenPeer(peerId,cid);","&&!f1058Blocked(peerId,cid)&&!f1058HiddenPeer(peerId,cid)&&!chatOrderCache.preferences?.[cid]?.is_locked;")
# Native notification shortcuts should await a real history refresh when already open.
rep("if(chatHistoryOpen&&activeUser?.user_id===x.peer&&activeConversation){void loadMessages().catch(console.warn);}","if(chatHistoryOpen&&activeUser?.user_id===x.peer&&activeConversation){await loadMessages();}")
# Avoid an extra database permission query every 1.2 seconds when no incoming call exists.
# Realtime candidates still check the call and incoming-call preference in parallel.
rep("const prefTask=Promise.resolve(prefQuery()).catch(error=>({error}));","const prefTask=candidate?Promise.resolve(prefQuery()).catch(error=>({error})):null;")
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if any(k in raw for k in ('verifyAgain','id="v113LoginUsername"','function f1092CheckIncoming','function v112NoticeScope','lastAttempt=0;async function check')):subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts')
t=p.read_text()
assert t.count('versionName = "1.2.174"')==1
p.write_text(t.replace('versionName = "1.2.174"','versionName = "1.2.175"'))
print('V114 notification retries and registered number login compatibility, reduced idle call polling overhead',flush=True)

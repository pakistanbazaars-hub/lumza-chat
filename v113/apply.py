from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
a=p.with_name('admin-v100.html')
def rep(s,x,y,count=1):
 assert s.count(x)==count,(x[:100],s.count(x),count)
 return s.replace(x,y,count)
s=p.read_text()
# Optional company-review policy defaults to hidden until the authoritative setting is loaded.
s,n=re.subn(r'(<p\b[^>]*>)([^<]*Authorized administrators may review work chats after you accept the Company Chat Policy\. Read the policy after login\.</p>)',r'<p id="v113WelcomePolicy" hidden>\2',s,count=1)
assert n==1
start=s.index('let account=\'\',policy=null,prompted=false,request=0,busy=false;',s.index('<script id="fix86-company-admin">'))
end=s.index('const nativeBack=window.f62NativeBack;',start)
old=s[start:end]
new=r"""let account='',policy=null,prompted=false,request=0,busy=false,publicPolicy=false,policyEpoch='',statusTask=null;
const signedIn=()=>!!me?.id,directAdmin=!!q('directAdminLogout');
function welcomeKey(id){return 'lumza.welcome.dismissed.v113:'+id+':'+policyEpoch}
function welcomeSeen(id){try{return !!id&&localStorage.getItem(welcomeKey(id))==='1'}catch(_){return false}}
function rememberWelcome(){if(me?.id){prompted=true;try{localStorage.setItem(welcomeKey(me.id),'1')}catch(_){}}}
function paintPolicy(){
 document.documentElement.classList.toggle('v113PolicyEnabled',publicPolicy);
 const intro=q('v113WelcomePolicy');if(intro)intro.hidden=!publicPolicy;
 const btn=q('v113PolicyButton');if(btn)btn.hidden=!publicPolicy||!signedIn()||directAdmin;
 notice.hidden=!publicPolicy||chatHistoryOpen||!signedIn()||directAdmin;
 if(!publicPolicy&&dialog.open)dialog.close();
 window.dispatchEvent(new CustomEvent('v113PolicyChange',{detail:publicPolicy}));
}
function update(){paintPolicy();line.textContent=policy?.accepted?'Monitoring':'Monitoring off';stateLine.textContent=policy?.accepted?'Policy accepted '+new Date(policy.accepted_at).toLocaleString():'Company review is not enabled on this account.';label.hidden=!!policy?.accepted;accept.hidden=!!policy?.accepted;accept.disabled=busy||!publicPolicy||!check.checked;}
async function refreshStatus(){
 if(statusTask)return statusTask;
 statusTask=(async()=>{try{const d=await rpc('lumza_v113_policy_status',{});const epoch=String(d.epoch||'');if(epoch!==policyEpoch){policyEpoch=epoch;prompted=false;policy=null;check.checked=false;}publicPolicy=d.enabled===true;paintPolicy();return publicPolicy;}catch(_){publicPolicy=false;paintPolicy();return false;}finally{statusTask=null;}})();
 return statusTask;
}
window.v113PolicyStatus=()=>publicPolicy;
async function fetchPolicy(force=false){const id=me?.id;if(!id||directAdmin)return null;if(account!==id){account=id;policy=null;prompted=false;request++;if(dialog.open)dialog.close()}if(!await refreshStatus()||me?.id!==id)return null;if(policy&&!force){update();return policy}const seq=++request;try{const d=await rpc('lumza_f86_policy',{});if(me?.id!==id||seq!==request)return null;policy=d;publicPolicy=d.enabled===true;update();return d;}catch(_){policy=null;publicPolicy=false;paintPolicy();return null}}
check.onchange=()=>{accept.disabled=busy||!publicPolicy||!check.checked};
dialog.addEventListener('cancel',e=>{e.preventDefault();if(!busy){rememberWelcome();dialog.close();}});
async function showPolicy(force=false){if(!signedIn()||directAdmin)return;const id=me.id,d=await fetchPolicy(force);if(me?.id!==id||!d?.enabled)return;update();if(!dialog.open)dialog.showModal();}
notice.setAttribute('role','button');notice.tabIndex=0;notice.addEventListener('click',()=>showPolicy(true));notice.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();showPolicy(true)}});
const policyButton=button('Company Chat Policy',()=>showPolicy(true),'fix2SettingRow');policyButton.id='v113PolicyButton';policyButton.hidden=true;q('fix2SettingsIndex')?.append(policyButton);
const withdraw=button('Withdraw acceptance',()=>savePolicy(false));withdraw.className='f86PolicyAccept';policyScroll.append(withdraw);
async function savePolicy(grant){if(!signedIn()||busy||!publicPolicy||(grant&&!check.checked))return;if(!grant&&!confirm('Withdraw your consent to company work-chat review?'))return;const id=me.id,seq=++request;busy=true;update();try{const d=await rpc('lumza_f86_policy',{p_accept:grant});if(me?.id!==id||seq!==request)return;policy=d;publicPolicy=d.enabled===true;rememberWelcome();dialog.close()}catch(e){alert(e.message||'Unable to save consent.');}finally{busy=false;update()}}
async function firstLogin(force=false){if(directAdmin||!signedIn())return;const id=me.id,d=await fetchPolicy(force);if(me?.id!==id||!d?.enabled||d.accepted||prompted||welcomeSeen(id)||document.hidden||document.querySelector('dialog[open]')||activeCall)return;prompted=true;await showPolicy()}
const priorLogin=afterLogin;afterLogin=async function(...args){const r=await priorLogin.apply(this,args);void firstLogin(true);return r;};
const prior=openChat;openChat=async function(...args){const r=await prior.apply(this,args);paintPolicy();return r;};const close=closeChat;closeChat=function(...args){const r=close.apply(this,args);paintPolicy();return r};
function resetPolicy(){request++;account='';policy=null;prompted=false;notice.hidden=true;if(dialog.open)dialog.close();paintPolicy();}
q('logoutBtn')?.addEventListener('click',resetPolicy,true);
let lastCheck=0;async function tickPolicy(){if(document.hidden)return;if(!signedIn()&&account)resetPolicy();const now=Date.now();if(now-lastCheck<12000&&account===me?.id)return;lastCheck=now;await refreshStatus();if(signedIn())await firstLogin(true);}
setInterval(()=>void tickPolicy(),3000);document.addEventListener('visibilitychange',()=>{if(!document.hidden){lastCheck=0;void tickPolicy();}});void tickPolicy();
"""
s=s[:start]+new+s[end:]
# Hide optional standalone review-related text while the company policy is OFF.
s=s.replace("const policyLabel=el('div','Company Chat Policy','btn f93Jump');","const policyLabel=el('div','Company Chat Policy','btn f93Jump v113CompanyOnly');")
s=s.replace("'f94Disclosure'));","'f94Disclosure v113CompanyOnly'));")
s=s.replace("const group=el('section');group.append(el('h3',section.title));","const group=el('section');if(/^[89]\\. Company/.test(section.title))group.classList.add('v113CompanyOnly');group.append(el('h3',section.title));")
s=s.replace("list.append(el('li',clause));if(number===6)","const li=el('li',clause);if(/company.chat.policy|company.review.notice|company.review.rules|company.chat.acceptance|company.review.acceptance|withdraw acceptance|policy control between clauses/i.test(clause))li.classList.add('v113CompanyOnly');list.append(li);if(number===6)")
s+='\n<style id="v113PolicyCSS">html:not(.v113PolicyEnabled) .v113CompanyOnly,html:not(.v113PolicyEnabled) #f93PolicyControl,html:not(.v113PolicyEnabled) #v113PolicyButton,#v113WelcomePolicy[hidden]{display:none!important}</style>\n'
# Place direct password login above existing registration / OTP routes. Never ask for a Google password.
s+=Path('v113/login.html').read_text()
# Existing V112 exact-ID recovery stays in place; improve call permission check concurrency only.
s=rep(s,"const prefTask=candidate?Promise.resolve(prefQuery()).catch(error=>({error})):null;","const prefTask=Promise.resolve(prefQuery()).catch(error=>({error}));")
# Don't delay TURN warmup until opening a conversation.
s=s.replace("if(me?.id&&!document.hidden&&!activeCall&&!window.v46Hidden?.())void f1055RTCConfig();","if(me?.id&&!document.hidden&&!activeCall&&!window.v46Hidden?.())void f1055RTCConfig();")
s+='\n<script id="v113CallWarm">(()=>{const old=afterLogin;afterLogin=async function(...args){const r=await old.apply(this,args);if(me?.id&&!document.hidden&&!window.v46Hidden?.())void f1055RTCConfig();return r;}})();</script>\n'
# Keep existing message privacy/receipt checks. Retry when a history redraw replaces the just-inserted row.
s=rep(s,"await v112LoadNoticeRows(owner,c.cid,c.uid,ids,token,live);","const found=await v112LoadNoticeRows(owner,c.cid,c.uid,ids,token,live);if(found&&live()){await v112Delay(500);if(v112NoticeScope(owner,c.cid,c.uid,token)&&ids.some(id=>!$('messages').querySelector('[data-msg=\"'+id+'\"]')))await v112LoadNoticeRows(owner,c.cid,c.uid,ids,token,live);}")
p.write_text(s)
d=a.read_text()
# Add native dashboard card and a true navigation page to the existing admin stack.
d=rep(d,"const timerPermissions=page('timerPermissions');","const v113ControlPage=page('v113Controls');v113ControlPage.id='v113ControlPage';\n"+Path('v113/admin.js').read_text()+"\nconst timerPermissions=page('timerPermissions');")
d=rep(d,"window.f89OpenAdminSection=k=>go(k,labels[k],","window.f89OpenAdminSection=k=>go(k,k==='v113Controls'?'Company Policy & Supabase':labels[k],k==='v113Controls'?v113Controls:")
# Insert custom card after normal nav setup, without altering other menu definitions.
d=rep(d,"function addGroup(t){home.insertBefore","const v113Card=make('button',null,'f89Card');v113Card.type='button';const v113Icon=icon('shield');v113Icon.className='f89Icon';const v113Text=make('span',null,'f89Text');v113Text.append(make('b','Company Policy & Supabase'),make('small','Policy and data retention controls'));v113Card.append(v113Icon,v113Text,make('span','›','f89Chevron'));v113Card.onclick=()=>go('v113Controls','Company Policy & Supabase',v113Controls);home.insertBefore(v113Card,log||null);\nfunction addGroup(t){home.insertBefore")
a.write_text(d)
for src in (s,d):
 for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',src,re.I):
  if 'v113' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
g=Path('app/build.gradle.kts');t=g.read_text();g.write_text(rep(t,'versionName = "1.2.173"','versionName = "1.2.174"'))
print('V113 policy, Admin data retention, login, notification and call changes applied',flush=True)

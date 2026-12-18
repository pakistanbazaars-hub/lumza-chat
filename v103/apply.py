from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def replace(old,new):
 global s
 assert s.count(old)==1,(old[:100],s.count(old))
 s=s.replace(old,new,1)
# Keep initial informed consent, remove the in-chat lock banner after acceptance.
replace("bar.setAttribute('aria-label','Message code');wrap.before(bar);", """bar.setAttribute('aria-label','Message code');wrap.before(bar);
 const menu=document.getElementById('chatMoreMenu'),settings=document.createElement('button');
 settings.type='button';settings.id='v103CodeSettings';settings.hidden=true;settings.classList.add('hidden');
 settings.textContent='Turn off message code';menu?.append(settings);
 settings.onclick=()=>{if(ctx&&state==='enabled'&&window.confirm('Turn off the message code for this chat?')){menu?.classList.add('hidden');void action('revoke');}};
 let lastFeedback='';""")
replace("feedback='';shown='';bar.hidden=true;bar.replaceChildren();", "feedback='';lastFeedback='';shown='';bar.hidden=true;bar.replaceChildren();settings.hidden=true;settings.classList.add('hidden');")
start=s.index(" function paint(){const key=[ctx?.key,state,offer,opened,busy,feedback]")
end=s.index(" function refresh(){",start)
s=s[:start]+""" function paint(){
 const enabled=!!ctx&&state==='enabled';
 settings.hidden=!enabled;settings.classList.toggle('hidden',!enabled);
 const key=[ctx?.key,state,offer,opened,busy,feedback].join('|');if(shown===key)return;shown=key;
 bar.replaceChildren();bar.hidden=!(ctx&&state==='offered');
 if(bar.hidden){
  if(feedback&&!busy&&feedback!==lastFeedback){lastFeedback=feedback;try{f1013Toast(feedback);}catch(_){}}
  if(!feedback)lastFeedback='';
  return;
 }
 const actions=document.createElement('div');actions.className='v99CodeActions';
 text('Message Code request: sending and receiving new messages in this chat will require the agreed code each time you open it. Type the agreed code into the normal message box and press Send. You can decline or turn off the code in Chat settings at any time.');
 button('Accept',()=>void action('agree',offer),actions);button('Decline',()=>void action('revoke'),actions);
 if(feedback)text(feedback);bar.append(actions);if(busy)for(const b of actions.querySelectorAll('button'))b.disabled=true;
 }
"""+s[end:]
# Never send a code attempt as a chat message. Clear the accepted command from the normal composer.
replace("opened=r.unlocked===true;lastRenew=Date.now();if(opened){input.value='';input.dispatchEvent(new Event('input',{bubbles:true}));refresh();}else feedback=r.retry_later?'Too many attempts. Try again shortly.':'Incorrect code. Message not sent.';", "opened=r.unlocked===true;lastRenew=Date.now();if(input.value.trim()===code){input.value='';input.dispatchEvent(new Event('input',{bubbles:true}));}if(opened){refresh();}else feedback=r.retry_later?'Too many attempts. Try again shortly.':'Incorrect code. Message not sent.';")
# Add an explicit hidden rule regardless of the existing menu stylesheet.
s+='\n<style id="v103CodeMenu">#v103CodeSettings[hidden]{display:none!important}</style>\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v103CodeSettings' in raw: subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');s=p.read_text()
assert s.count('versionCode = 166')==1 and s.count('versionName = "1.2.163"')==1
p.write_text(s.replace('versionCode = 166','versionCode = 167').replace('versionName = "1.2.163"','versionName = "1.2.164"'))
print('V103 normal composer code unlock; first-time consent and chat settings retained')

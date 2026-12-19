from pathlib import Path
import re,subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
def rep(a,b):
 global s
 assert s.count(a)==1,(a[:120],s.count(a))
 s=s.replace(a,b,1)
# Shared password-eye controller already mounts on each password input; remove the
# redundant custom V113 text button and listener, which overlapped it on Android.
rep('<button id="v113LoginEye" type="button" aria-label="Show password" aria-pressed="false">Show</button>','')
rep("q('v113LoginEye').onclick=()=>{const show=pw.type==='password';pw.type=show?'text':'password';const b=q('v113LoginEye');b.textContent=show?'Hide':'Show';b.setAttribute('aria-pressed',String(show));b.setAttribute('aria-label',show?'Hide password':'Show password');};","")
# In signup, OTP verification creates the account; do not install the returned
# temporary auth session in the app. Login remains an explicit separate action.
rep("const {data,error}=await sb.auth.setSession({access_token:result.access_token,refresh_token:result.refresh_token});if(error||!data.user)throw error||Error('Could not open verified account.');localStorage.setItem('lumza_last_login_phone_'+f16Slot,result.phone);pending=null;deadline=0;remember();try{localStorage.removeItem('lumza_fix72_registration_draft_'+f16Slot);}catch(_){}msg('Gmail verified. Registration completed successfully.');await afterLogin(data.user);","""const registeredEmail=pending.email,registeredPhone=result.phone;
 localStorage.setItem('lumza_last_login_phone_'+f16Slot,registeredPhone);
 pending=null;deadline=0;remember();try{localStorage.removeItem('lumza_fix72_registration_draft_'+f16Slot);}catch(_){}
 e('password').value='';setAuthMode('login');page('f66old');
 window.v115RegistrationComplete?.(registeredPhone,registeredEmail);""")
# Main Login button name, without changing its authentication logic.
rep('id="v113LoginSubmit" type="submit" class="btn primary">Sign In</button>','id="v113LoginSubmit" type="submit" class="btn primary">Login</button>')
rep("submit.textContent='Sign In';","submit.textContent='Login';")
# Keep the original registration implementation, OTP and admin-only agent flows.
s+='\n'+Path('v115/auth.html').read_text()+'\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v115' in raw or 'v113LoginForm' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=Path('app/build.gradle.kts');t=p.read_text()
assert t.count('versionName = "1.2.175"')==1
p.write_text(t.replace('versionName = "1.2.175"','versionName = "1.2.176"'))
print('V115 separate auth tabs, exclusive forms, single password eye, verified Gmail registration then Login',flush=True)

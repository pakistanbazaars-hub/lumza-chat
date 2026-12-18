# Double mode: tap a participant to choose the second large tile; keep at most two.
replace("if(s.v107Layout==='single'&&s.selected===id){s.v107Layout='grid';}else{s.selected=id;s.v107Layout='single';}paint(s);","""if(s.v107Layout==='double'){
 const pair=s.v107Pair||[];
 if(!pair.includes(id))s.v107Pair=[pair.at(-1),id].filter(Boolean);
 }else if(s.v107Layout==='single'&&s.selected===id){s.v107Layout='grid';}
 else{s.selected=id;s.v107Layout='single';}
 paint(s);""")
replace("s.strip=el('div','f1081Strip');s.stage=el('div','f1081Stage');","""s.v107Layout='grid';s.v107Pair=[];
 const layouts=el('div','v107Layouts');
 for(const [mode,label] of [['grid','Grid'],['single','Single'],['double','Double']]){
 const b=btn(label,()=>{if(!live(s))return;s.v107Layout=mode;if(mode==='double'){const ids=s.members.filter(m=>m.state==='joined').map(m=>m.user_id);s.v107Pair=[s.selected,...ids.filter(id=>id!==s.selected)].filter(id=>ids.includes(id)).slice(0,2);}paint(s);});
 b.dataset.mode=mode;layouts.append(b);}
 s.v107Layouts=layouts;
 s.strip=el('div','f1081Strip');s.stage=el('div','f1081Stage');""")
replace("root.append(head,s.strip,s.stage,s.status,s.audioGate,controls);","root.append(head);if(s.kind==='video')root.append(s.v107Layouts);root.append(s.strip,s.stage,s.status,s.audioGate,controls);")
replace("for(const [id,t] of s.tiles){const big=s.v107Layout==='single'&&id===s.selected;t.root.classList.toggle('v107Large',big);t.root.style.order=big?'0':'1';}","""const ids=members.filter(m=>m.state==='joined').map(m=>m.user_id);
 if(s.v107Layout==='double'){s.v107Pair=[...new Set([...(s.v107Pair||[]),...ids])].filter(id=>ids.includes(id)).slice(0,2);}
 for(const b of s.v107Layouts.children)b.setAttribute('aria-pressed',String(b.dataset.mode===s.root.dataset.v107Layout));
 for(const [id,t] of s.tiles){const big=s.v107Layout==='single'&&id===s.selected||s.v107Layout==='double'&&s.v107Pair.includes(id);t.root.classList.toggle('v107Large',big);t.root.style.order=big?'0':'1';}""")

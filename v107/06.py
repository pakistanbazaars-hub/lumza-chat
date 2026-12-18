# Participant focus is local presentation only; never alters remote call tracks.
replace("function paint(s){if(!live(s))return;","""function v107Select(s,id){
 s.selected=id;s.v107Layout='single';paint(s);
}
function paint(s){if(!live(s))return;""")
replace("if(fresh?.state==='joined'){s.selected=m.user_id;paint(s);}","if(fresh?.state==='joined'){if(s.kind==='video')v107Select(s,m.user_id);else{s.selected=m.user_id;paint(s);}}")
replace("s.title.textContent=(s.kind==='video'?'Video':'Audio')+' conference · '+members.filter(m=>m.state==='joined').length;paintMain(s);","""if(s.kind==='video'){
 s.root.dataset.v107Layout=s.v107Layout||'grid';s.strip.dataset.v107Count=String(members.length);
 for(const [id,t] of s.tiles){const big=s.v107Layout==='single'&&id===s.selected;t.root.classList.toggle('v107Large',big);t.root.style.order=big?'0':'1';}
 }
 s.title.textContent=(s.kind==='video'?'Video':'Audio')+' conference · '+members.filter(m=>m.state==='joined').length;paintMain(s);""")

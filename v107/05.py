# Keep real participant streams in their tiles, and surface unanswered calls.
replace("const members=s.members.filter(m=>m.state==='joined'||m.state==='invited');","const members=s.members.filter(m=>m.state==='joined'||m.state==='invited'||m.can_recall===true);")
replace("if(live(s)&&s.members.some(x=>x.user_id===m.user_id&&x.state==='joined')){s.selected=m.user_id;paint(s);}","if(!live(s))return;const fresh=s.members.find(x=>x.user_id===m.user_id);if(fresh?.can_recall){void v107Recall(s,m.user_id);return;}if(fresh?.state==='joined'){s.selected=m.user_id;paint(s);}")
replace("if(live(s))paintMain(s);});const icon=logo()","if(live(s))paint(s);});const icon=logo()")
replace("tile.state.textContent=m.state==='invited'?'Ringing…':","tile.state.textContent=m.can_recall?'No answer · Recall':m.state==='invited'?'Ringing…':")
replace("tile.root.disabled=m.state!=='joined';","tile.root.disabled=(m.state!=='joined'&&!m.can_recall)||!!s.recalling?.has(m.user_id);tile.root.classList.toggle('v107Recall',!!m.can_recall);")
replace("const max=()=>Math.max(0,6-(s?s.members.length:source?2:1));","const max=()=>Math.max(0,6-(s?s.members.filter(m=>m.state==='joined'||m.state==='invited').length:source?2:1));")

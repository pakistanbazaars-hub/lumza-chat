# Renewal must not restart the chat or interrupt Auto Clean. Unlock still refreshes held messages.
replace("if(!opened)feedback='Code required again.';else refresh();","if(!opened)feedback='Code required again.';")
# Auto Clean exits are already acknowledged before code-close in V106.
# Prevent a second concurrent exit ticket from overwriting the first.
replace("window.v36Exit=cid=>{if(!cid||activeUser?.group||!me?.id)return;const k=key(cid),ids=capture(cid)","window.v36Exit=cid=>{if(!cid||activeUser?.group||!me?.id)return;const k=key(cid);if(pending.has(k))return pending.get(k).promise;const ids=capture(cid)")

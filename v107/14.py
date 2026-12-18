# Recognize dropping the preview itself onto the red target, not only the finger position.
replace("const r=drop.getBoundingClientRect(),hit=drag.moved&&!drop.hidden&&e.clientX>=r.left-24&&e.clientX<=r.right+24&&e.clientY>=r.top-24&&e.clientY<=r.bottom+24;", """const r=drop.getBoundingClientRect(),vr=v.getBoundingClientRect();
 const fingerHit=e.clientX>=r.left-24&&e.clientX<=r.right+24&&e.clientY>=r.top-24&&e.clientY<=r.bottom+24;
 const previewHit=vr.left<r.right&&vr.right>r.left&&vr.top<r.bottom&&vr.bottom>r.top;
 const hit=drag.moved&&!drop.hidden&&(fingerHit||previewHit);""")

# The older clean-mode selector was also hiding the drop and restore buttons.
replace("#callOverlay.f1086Clean .call-card> :not(.call-videos):not(#f1055Timer):not(#f1086ShareFloat){display:none!important}", "#callOverlay.f1086Clean .call-card> :not(.call-videos):not(#f1055Timer):not(#f1086ShareFloat):not(#v96Drop):not(#v96Restore){display:none!important}")
replace("if(dy>12||!drop.hidden)drop.hidden=false;","if(dy>8||!drop.hidden)drop.hidden=false;")
s += """
<style id="v107Drop">
#callOverlay.f1055Video:not(.f1077Minimized) .call-card>#v96Drop:not([hidden]){display:flex!important;align-items:center!important;justify-content:center!important;position:absolute!important;bottom:max(88px,calc(env(safe-area-inset-bottom) + 72px))!important;z-index:2147483000!important;background:#d92339!important;border:2px solid white!important;color:#fff!important;width:70px!important;height:70px!important;font-size:42px!important;line-height:1!important;pointer-events:auto!important;}
</style>
"""

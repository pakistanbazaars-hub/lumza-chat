# Keep the golden restore camera control available even in clean/full-screen mode.
replace("restore.textContent='📹';restore.setAttribute('aria-label','Restore mini video');","restore.textContent='📹';restore.setAttribute('aria-label','Restore mini video');restore.title='Show small video';")
s += """
<style id="v107Restore">
#callOverlay.f1055Video:not(.f1077Minimized) .call-card>#v96Restore:not([hidden]){display:flex!important;align-items:center!important;justify-content:center!important;position:absolute!important;right:max(8px,env(safe-area-inset-right))!important;top:45%!important;z-index:2147483000!important;width:49px!important;height:49px!important;box-shadow:0 2px 12px #0009!important;border:2px solid #fff0b0!important;background:#d4af37!important;color:#1c1603!important;pointer-events:auto!important;touch-action:manipulation!important;}
</style>
"""

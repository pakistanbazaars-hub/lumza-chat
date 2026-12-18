from pathlib import Path
import re, subprocess
p=Path('app/src/main/assets/index.html')
s=p.read_text()
# Keep light visible even when normal call controls are hidden.
old=':not(#v96Drop):not(#v96Restore){display:none!important}'
assert s.count(old)==1, s.count(old)
s=s.replace(old,':not(#v96Drop):not(#v96Restore):not(#v108DirectLight):not(.v108Intensity){display:none!important}',1)
s+='\n'+Path('v108/02-screen-light.html').read_text()+'\n'
for raw in re.findall(r'<script(?:\s[^>]*?)?>([\s\S]*?)</script\s*>',s,re.I):
 if 'v108' in raw:subprocess.run(['node','--check'],input=raw.encode(),check=True)
p.write_text(s)
p=next(Path('app/src/main').rglob('MainActivity.kt'))
s=p.read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
replace('    @Volatile internal var v54CalculatorCallActive = false','''    private var v108SavedBrightness: Float? = null
    private val v108BrightnessHandler = android.os.Handler(android.os.Looper.getMainLooper())
    private val v108RestoreTask = Runnable { v108RestoreBrightness() }
    private fun v108RestoreBrightness() {
        v108BrightnessHandler.removeCallbacks(v108RestoreTask)
        val previous = v108SavedBrightness ?: return
        v108SavedBrightness = null
        window.attributes = window.attributes.apply { screenBrightness = previous }
    }
    fun v108ScreenLight(owner: String, level: Int) = runOnUiThread {
        if (level == 0) { v108RestoreBrightness(); return@runOnUiThread }
        if (level !in 20..100 || !f1118Resumed || !f1092ShareAllowed(owner) ||
            (Build.VERSION.SDK_INT >= 26 && isInPictureInPictureMode)) return@runOnUiThread
        if (v108SavedBrightness == null) v108SavedBrightness = window.attributes.screenBrightness
        window.attributes = window.attributes.apply { screenBrightness = level / 100f }
        v108BrightnessHandler.removeCallbacks(v108RestoreTask)
        v108BrightnessHandler.postDelayed(v108RestoreTask, 2500L)
    }
    @Volatile internal var v54CalculatorCallActive = false''')
replace('    override fun onPause() {','    override fun onPause() {\n        v108RestoreBrightness()')
replace('    override fun onDestroy() {','    override fun onDestroy() {\n        v108RestoreBrightness()')
replace('    override fun onPictureInPictureModeChanged(inPip:Boolean,newConfig:android.content.res.Configuration) {','    override fun onPictureInPictureModeChanged(inPip:Boolean,newConfig:android.content.res.Configuration) {\n        if(inPip) v108RestoreBrightness()')
replace('class LumzaAndroidBridge(private val activity: Activity) {','''class LumzaAndroidBridge(private val activity: Activity) {
    @JavascriptInterface fun v108ScreenLight(owner: String, level: Int) {
        (activity as? MainActivity)?.v108ScreenLight(owner,level)
    }''')
p.write_text(s)
p=Path('app/build.gradle.kts')
s=p.read_text()
assert s.count('versionCode = 171')==1 and s.count('versionName = "1.2.168"')==1
p.write_text(s.replace('versionCode = 171','versionCode = 172').replace('versionName = "1.2.168"','versionName = "1.2.169"'))
print('V108 point 02: front screen light, scoped native brightness and automatic restore applied',flush=True)

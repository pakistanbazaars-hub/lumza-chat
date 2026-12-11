from pathlib import Path
import hashlib
def sha(b): return hashlib.sha256(b).hexdigest()
def update(path, before, after, transform):
 p=Path(path)
 b=p.read_bytes()
 if sha(b)==after: return
 assert sha(b)==before, f"Unexpected V88 source: {path}"
 b=transform(b)
 assert sha(b)==after, f"V89 source verification failed: {path}, {sha(b)}"
 p.write_bytes(b)
def html(b):
 b=b.replace(b'if(!share.token||share.token===shown)return;shown=share.token;',b'if(!share.token||share.token===shown)return;if(window.v89BeginPhotoShare?.(share,owner)){shown=share.token;return;}shown=share.token;')
 b=b.replace(b"setInterval(check,1500);document.addEventListener('visibilitychange',()=>{if(!document.hidden)void check();});})();",b"window.v89CheckNativeShare=()=>void check();setInterval(check,500);document.addEventListener('visibilitychange',()=>{if(!document.hidden)void check();});})();")
 return b+b'\n'+Path('v89/photo-share.html').read_bytes()
update('app/src/main/assets/index.html','9a6fe5f2a0b2b45aa55e33cc737dbd9457b710aabdd8a8d6270607dd61c3eedf','3bf903179742793ac37bc6333ccf4b899ac8f11ca2cd71ea93a4afe31135db02',html)
update('app/src/main/java/com/lumza/app/MainActivity.kt','a21b1f64064398030f82d0229a702295fce6763238115cb7807fc5eff8b5ca6c','09a87d8285b410019b6305cbb04373edf187972baaaaae05997ff02b5198223d',lambda b:b.replace(b'        setIntent(intent)\n        f1092CaptureShare(intent)\n        captureF1074Contact(intent)',b'        setIntent(intent)\n        f1092CaptureShare(intent)\n        if (::web.isInitialized && f1092TrustedPage && (intent.action == Intent.ACTION_SEND || intent.action == Intent.ACTION_SEND_MULTIPLE)) web.evaluateJavascript("window.v89CheckNativeShare?.();", null)\n        captureF1074Contact(intent)'))
update('app/build.gradle.kts','a5f55ddc99395e5bb8f3b85befc2e732ba077f0342e458e96476fc34c1947092','3e6d57cd1a257047e5270e46bf241d0e941a84f4324e3f787c5ae648ca9f8ba9',lambda b:b.replace(b'versionCode = 152',b'versionCode = 153').replace(b'versionName = "1.2.149"',b'versionName = "1.2.150"'))
print("V89 verified")

# LUMZA — Secret Hide / Unhide Android Wrapper

یہ Native Android project، آپ کی تازہ HTML فائل کو Android WebView میں چلاتا ہے اور Secret Hide / Unhide کے لیے Android manifest receiver مہیا کرتا ہے۔

## خفیہ ڈائلر کوڈ

- ابتدائی کوڈ: `*#*#7799#*#*`
- فون کے Dialer میں یہی کوڈ ملانے سے ایپ Visible اور Hidden حالت کے درمیان Toggle ہوگی۔
- Hidden ہونے پر Launcher icon بند ہو جاتا ہے؛ دوبارہ یہی کوڈ ملانے پر icon واپس آتا ہے اور LUMZA کھل جاتی ہے۔
- کوڈ کے digits `app/build.gradle.kts` میں Gradle property `lumzaSecretCode` سے آتے ہیں۔
- مثال: `-PlumzaSecretCode=123456`
- **کوڈ تبدیل کرنے کے بعد APK دوبارہ build کرنا لازمی ہے** کیونکہ Android کا `SECRET_CODE` host Manifest میں compile ہوتا ہے۔ HTML میں کوڈ لکھنے سے Android dialer receiver خود تبدیل نہیں ہو سکتا۔

## HTML شامل کرنا

تازہ ترمیم شدہ HTML کو اس نام سے رکھیں:
`app/src/main/assets/index.html`

## APK build

Android Studio میں یہ فولڈر کھولیں، Gradle sync کریں، پھر Build > Build Bundle(s) / APK(s) > Build APK(s) منتخب کریں۔

یا command line سے:
`gradle assembleDebug -PlumzaSecretCode=7799`

APK:
`app/build/outputs/apk/debug/app-debug.apk`

## Share-sheet حفاظت

Manifest میں `ACTION_SEND` یا `ACTION_SEND_MULTIPLE` intent filters اور sharing shortcuts شامل نہیں کیے گئے۔ اس لیے LUMZA Gallery، ویڈیو، لنک یا فائل Share target کے طور پر ظاہر نہیں ہوگی اور Share intent سے launch نہیں ہوگی۔

## Android کی حد

Launcher icon چھپایا جا سکتا ہے، لیکن عام Android ایپ اپنے آپ کو Android Settings کی Installed Apps فہرست سے مکمل طور پر نہیں ہٹا سکتی۔ اس کے لیے عام ایپ کو حاصل نہ ہونے والے privileged / device-owner اختیارات درکار ہوتے ہیں۔ Android dialer کی SECRET_CODE broadcast پر OS کی پابندی ہے: Android 10+ میں sender کو Default Dialer یا Carrier privileges درکار ہیں۔ عام LUMZA install میں broadcast نہ ملنے کا امکان ہے؛ فون ساز کے مطابق بھی عملی ٹیسٹ ضروری ہے۔

## اہم

یہ ایک Native Android source project ہے، پہلے سے compiled اور ہر فون پر آزمودہ APK نہیں۔ موجودہ Supabase configuration اور HTML app code جوں کا توں رکھا گیا ہے؛ HTML صرف assets میں رکھا جائے۔


## LUMZA برانڈ لوگو

- تاج والا گولڈ، بلیک اور پنک لوگو Android launcher icon کے طور پر شامل ہے۔
- اصل استعمال کے لیے PNG یہاں ہے: `app/src/main/assets/lumza_logo.png`
- Android launcher icon عام طور پر جامد ہوتا ہے؛ ہوم اسکرین پر مسلسل حرکت کی ضمانت نہیں دی جا سکتی۔

## منتخب شدہ واحد LUMZA لوگو
- آپ کی بھیجی ہوئی تاج، گولڈ/پنک روشنی، بلیک چیٹ ببل اور لاک والی تصویر ہی واحد آفیشل لوگو ہے۔
- اسی ایک تصویر سے Android کے تمام launcher icon سائز بنائے گئے ہیں؛ کوئی دوسرا/متبادل لوگو شامل نہیں کیا گیا۔
- اصل تصویر: `app/src/main/assets/lumza_logo.png`


## نئی اپڈیٹ: Audio Call، Video Call اور Voice Message (v1.1)

- Android WebView اب `WebViewAssetLoader` کے ذریعے `https://appassets.androidplatform.net/assets/index.html` پر چلتا ہے۔ اس سے bundled app کو secure HTTPS origin ملتا ہے، جو WebRTC، `getUserMedia` اور `MediaRecorder` کے لیے ضروری ہے۔
- Android Manifest میں microphone، camera اور audio settings permissions شامل ہیں۔ WebView کی mic/camera درخواست پر Android runtime permission مانگی جاتی ہے؛ صرف LUMZA کے اپنے app-assets origin کو اجازت دی جاتی ہے۔
- WebView file chooser بھی فعال ہے تاکہ voice/audio اور دیگر supported attachments منتخب کیے جا سکیں۔
- موجودہ HTML میں one-to-one Audio Call، Video Call، incoming call accept/reject، end call اور voice recording/send UI موجود ہے؛ ICE signaling replay شامل کیا گیا ہے تاکہ channel subscribe ہونے سے پہلے پہنچنے والے candidates بھی حاصل ہو سکیں۔
- Supabase میں `lumza_calls` اور `lumza_call_signals` ٹیبلز پہلے سے موجود تھیں۔ ان پر authenticated-only RLS policies سخت/درست کی گئی ہیں؛ صرف direct conversation کے دونوں members کال شروع یا اس کے signaling records پڑھ/بھیج سکتے ہیں۔ دونوں ٹیبلز پہلے ہی `supabase_realtime` publication میں شامل تھیں۔
- `lumza-media` storage bucket نجی ہے، 100 MB حد کے ساتھ `audio/webm` اور `audio/mp4` قبول کرتا ہے۔ موجودہ user-folder upload اور chat-member read policies برقرار ہیں۔
- SQL ریکارڈ: `SUPABASE_CALL_SECURITY.sql`

### اہم عملی حدود / ریلیز سے پہلے ضروری ٹیسٹ

- موجودہ WebRTC ICE configuration میں Google STUN server ہے، TURN relay credentials شامل نہیں۔ مختلف موبائل نیٹ ورکس، carrier NAT یا سخت firewalls پر کال کے قابلِ اعتماد رابطے کے لیے معتبر TURN سروس اور اس کی محفوظ credentials درکار ہوں گی۔
- Incoming-call listener ایپ کے چلنے اور Supabase Realtime سے connected ہونے پر کام کرتا ہے۔ ایپ بند یا پس منظر میں ہونے پر ringing/notification کے لیے Firebase Cloud Messaging اور Android notification/foreground-call handling الگ سے درکار ہے۔
- اس build میں حقیقی دو اکاؤنٹس اور دو مختلف Android فونز پر microphone/camera، network traversal اور voice upload/playback کا end-to-end ٹیسٹ ابھی نہیں کیا گیا۔
- `gradle assembleDebug` سے APK بنائیں۔ اس environment میں Gradle executable/Gradle wrapper موجود نہ ہونے کی وجہ سے APK compilation یہاں verify نہیں ہو سکی۔

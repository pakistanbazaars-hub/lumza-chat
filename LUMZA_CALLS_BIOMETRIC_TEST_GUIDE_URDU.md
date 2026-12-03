# LUMZA — کال، Firebase اور فنگر پرنٹ لاک: موجودہ حالت

## اس سورس میں شامل کوڈ
- Firebase Cloud Messaging سے FCM ٹوکن حاصل کرنا اور لاگ اِن صارف کے Supabase اکاؤنٹ کے ساتھ محفوظ کرنا
- نئی کال بننے کے بعد `lumza-send-call-push` Edge Function چلانا
- ایپ پس منظر میں یا بند ہونے پر Incoming Call نوٹیفکیشن
- نوٹیفکیشن میں Accept اور Reject بٹن
- Android full-screen incoming-call intent
- Settings میں Incoming Calls ON/OFF
- Settings میں Fingerprint / Phone Screen Lock سے پوری ایپ محفوظ کرنے کا آپشن
- انفرادی چیٹس کا موجودہ PIN لاک الگ برقرار ہے

## Supabase / Firebase
- Firebase project: `lumza-9fd91`
- Android package: `com.lumza.app`
- Supabase project: `qqatqulylmpfcmswnrjh`
- Edge Function: `lumza-send-call-push` — فعال، version 2، JWT verification ON
- صارف نے تصدیق کی ہے کہ `FIREBASE_SERVICE_ACCOUNT_JSON` Supabase Edge Function Secrets میں محفوظ کر دیا ہے۔
- نجی Service Account JSON اس ZIP میں شامل نہیں ہے؛ اسے Android یا HTML میں کبھی شامل نہ کریں۔

## پہلے سے کی گئی جانچ
- HTML کے JavaScript حصے کی syntax جانچ کامیاب
- Android Manifest XML درست parse ہوا
- `google-services.json` درست parse ہوا
- Firebase project اور Android package کا ملاپ درست
- FCM، Push، Incoming Call، Accept/Reject، Biometric اور incoming-call preference کے کوڈ کی static جانچ کامیاب
- Supabase میں `incoming_calls_enabled` اور `lumza_fcm_device_tokens` موجود ہونے کی تصدیق

## ضروری آخری ٹیسٹ
اس ماحول میں Android SDK اور Gradle دستیاب نہیں تھے، اس لیے APK build نہیں کیا جا سکا۔ دو حقیقی Android فونز پر یہ ٹیسٹ ضروری ہیں:

1. دونوں فونز میں نئی APK انسٹال کریں اور LUMZA میں الگ الگ اکاؤنٹس سے لاگ اِن کریں۔
2. دونوں فونز پر Notifications کی اجازت دیں۔
3. Android 14 یا اس کے بعد کے فون پر LUMZA کے لیے Full-screen notifications کی اجازت بھی دیں، اگر سسٹم پوچھے۔
4. فون B پر LUMZA کھلی ہو، پھر فون A سے آڈیو کال کریں؛ B پر Incoming Call اور Accept/Reject چیک کریں۔
5. یہی ٹیسٹ فون B کی ایپ کو پس منظر میں بھیج کر، اسکرین لاک کرکے، اور ایپ کو Recent Apps سے بند کرکے دہرائیں۔
6. Accept کرنے پر کال جڑنی چاہیے؛ Reject کرنے پر کال مسترد ہونی چاہیے۔
7. کال بجتے وقت Volume Up یا Volume Down دباکر ringtone خاموش ہونے کی جانچ کریں۔
8. فون B کی Settings میں Incoming Calls بند کرکے دوبارہ کال کریں؛ کال کرنے والے کو incoming calls disabled کا پیغام ملنا چاہیے۔
9. Settings میں Fingerprint Lock فعال کریں، LUMZA بند کرکے دوبارہ کھولیں؛ فنگر پرنٹ یا فون کا screen lock مانگا جانا چاہیے۔

## اہم حد
Android کے مختلف برانڈز میں Battery Optimization، Auto-start اور Full-screen notification کی ترتیبات مختلف ہوتی ہیں۔ اس لیے ایپ بند ہونے پر کال کی نمائش کی ضمانت صرف اصل فونز پر ٹیسٹ کے بعد دی جا سکتی ہے۔

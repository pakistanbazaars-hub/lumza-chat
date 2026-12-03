# LUMZA — کال نوٹیفکیشن اور فنگر پرنٹ لاک

## صارف کی طرف سے ایک مرتبہ اجازتیں
1. LUMZA انسٹال کرکے لاگ اِن کریں۔ لاگ اِن کے بعد Android FCM ٹوکن خود Supabase میں رجسٹر ہوگا۔
2. Settings > Incoming calls میں `Allow incoming audio and video calls` آن رکھیں، اگر کالیں وصول کرنی ہیں۔
3. `Enable call notification permissions` دبائیں۔ Android 13+ پر Notifications کی اجازت دیں۔ Android 14+ پر اگر Full-screen intent کی اجازت بند ہو تو Android Settings میں LUMZA کے لیے اسے آن کریں۔
4. Settings > App & chat lock میں `Enable Fingerprint / phone screen-lock protection for LUMZA` آن کریں۔ فنگر پرنٹ یا فون کا PIN/Pattern استعمال کیا جا سکتا ہے۔
5. ہر فون پر Android Settings میں فنگر پرنٹ یا Screen lock پہلے سے سیٹ ہونا چاہیے۔

## کال کا بہاؤ
- کال شروع ہوتے ہی WebView موجود Supabase session کے ذریعے `lumza-send-call-push` کو call_id بھیجتا ہے۔
- Edge Function caller کی شناخت، ringing call، recipient preference اور recipient کے FCM tokens چیک کرکے Firebase HTTP v1 data message بھیجتا ہے۔
- Android service کال نوٹیفکیشن بناتی ہے، جس میں Accept / Reject actions اور full-screen Activity intent ہے۔
- Accept یا Reject action MainActivity کے ذریعے موجود Supabase/WebRTC call flow تک پہنچتی ہے۔
- Volume Up/Down دبانے سے، جب incoming-call Activity سامنے ہو، ringtone بند ہوتی ہے؛ کال reject نہیں ہوتی۔

## اہم حدود
- Android کی اپنی notification/full-screen پالیسی لاک اسکرین پر مکمل کال اسکرین دکھانے کو محدود کر سکتی ہے۔ اس لیے Full-screen intent کی اجازت ضروری ہو سکتی ہے۔
- Android میں Force stop کرنے کے بعد FCM اس وقت تک نہیں آتا جب تک صارف ایپ دوبارہ نہ کھولے۔
- صرف source code میں تبدیلی سے APK تیار یا دو فونوں پر ٹیسٹ نہیں ہوتا۔ Release سے پہلے دو حقیقی Android فونوں پر ٹیسٹنگ لازمی ہے۔
- موجودہ WebRTC ترتیب میں STUN ہے، TURN relay نہیں۔ کچھ نیٹ ورکس پر کال کنیکٹ نہ ہونے کا امکان ہے؛ قابلِ اعتماد عالمی کالنگ کے لیے TURN شامل کرنا ہوگا۔

## خفیہ معلومات
Firebase Service Account JSON صرف Supabase Edge Function Secret `FIREBASE_SERVICE_ACCOUNT_JSON` میں رہے۔ اسے Android APK، HTML، GitHub یا چیٹ میں شامل نہ کریں۔

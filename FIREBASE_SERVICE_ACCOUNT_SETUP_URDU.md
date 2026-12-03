# LUMZA Firebase service account setup (Urdu)

Firebase project: `lumza-9fd91`
Supabase project: `qqatqulylmpfcmswnrjh`
Edge Function: `lumza-send-call-push`

## Important security rule
`google-services.json` is the Android client configuration only. Do NOT use it as the server credential. Never place a Firebase service-account private key in the Android app, HTML, GitHub, or a chat message.

## Add the server credential directly in Supabase
1. Open Firebase Console and select project `lumza-9fd91`.
2. Open Project settings (gear) > Service accounts.
3. Choose Firebase Admin SDK and click Generate new private key. Download the JSON to your own device.
4. Do not upload that private-key JSON here. Keep it private.
5. Open Supabase project `qqatqulylmpfcmswnrjh` > Edge Functions > Secrets.
6. Add one secret:
   - Name: `FIREBASE_SERVICE_ACCOUNT_JSON`
   - Value: the complete contents of the downloaded service-account JSON file.
7. Save the secret. Supabase Edge Functions can read it as an environment variable.

The function also requires the caller's valid Supabase login JWT. It verifies that the signed-in caller owns the ringing call before sending a push. It checks `incoming_calls_enabled` and only reads FCM tokens for the intended recipient.

## Remaining implementation and tests
- Android native FCM service must obtain the device token and securely register it in `lumza_fcm_device_tokens` for the signed-in user.
- The app must invoke `lumza-send-call-push` after creating a ringing call.
- Native Android incoming-call notification/full-screen UI, accept/reject routing, notification channel, and volume-key mute behavior still need to be implemented.
- Test on at least two real Android devices. Do not claim production-ready calling until those tests pass.

# V97 integration preparation
Based on successful V96 commit a17000eb7459c6bf941a8890a0c16a65074fc340. No changes to the main branch.
- draft.sql: isolated administrator-only draft persistence; verifies existing one-to-one chat, stores a case-normalized salted hash, no message triggers or policies changed, no recipient activation.
- admin-draft.js: add-on for existing standalone admin panel with its authenticated sb/isAdmin/me variables and f89Home. Saves proposed recipient/peer/code as an inactive draft.
- No code lock is activated. Recipient consent UI, actual pending delivery, realtime/push/receipt integration, safe cleanup on Back, and two-device tests remain required. Do not distribute as a finished APK. No real account identifiers or codes committed.

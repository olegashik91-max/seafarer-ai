# Firebase account activation — owner checklist

Status: NOT ACTIVE. The site remains usable without an account. Cloud Firestore remains disabled.

1. Open https://console.firebase.google.com/ using the project owner's Google account. Create or select the Seafarer AI project. Do not enable billing or Analytics without explicit owner choice.
2. Register a Web App in Project settings > General. Copy only its public firebaseConfig object. Never share a service-account JSON, private key, OAuth client secret or password. References: https://firebase.google.com/docs/web/learn-more and https://firebase.google.com/docs/projects/api-keys.
3. Authentication > Get started > Sign-in method: enable Email/Password, and optionally Google (configure the support email). Authentication > Settings > Authorized domains: add olegashik91-max.github.io. Configure password policy (minimum 12 characters) and email enumeration protection before public use. References: https://firebase.google.com/docs/auth/web/password-auth and https://firebase.google.com/docs/auth/web/google-signin.
4. Only after the actual public configuration is available: verify the SDK version and pin it, adjust the CSP narrowly for the exact Firebase project authDomain, official SDK and authentication endpoints; keep Firestore disabled. Current CSP intentionally does not permit the Firebase CDN or auth endpoints. Do not add wildcard script or frame permissions. Verify Google popup flow, any reCAPTCHA dependency and session persistence in a test browser before activation.
5. Use test accounts to check register, email verification, wrong password, password reset, Google popup, cancelled popup, logout, reload and offline behavior. Confirm no authentication requests or private data transfer when registration is disabled. Do not claim that account sign-in isolates local browser data. Test account deletion and retention before public launch.
6. Cloud backup requires separately deployed and tested Firestore rules, ownership validation, data migration/isolation, backup and deletion flows and privacy notice. Leave cloudEnabled=false until those checks pass.

No SDK secrets or production credentials belong in the repository. The service worker must not cache auth API responses or credentials. Offline login is not supported; existing local tools remain available.

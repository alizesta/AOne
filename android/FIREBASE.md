# Firebase on Android (Avan)

Avan's Android package is com.kira.app. The Firebase setup from the historical
AOne-Android project was registered as ai.kira.mobile; that old registration
cannot be used for this app package. Keep the Firebase project, but register a
new Android app inside it.

## Firebase Console

1. Open the existing Firebase project kira-4b72f (or the intended replacement project).
2. Add an Android app with package name exactly com.kira.app.
3. Register the SHA-1 and SHA-256 fingerprints of the Avan Release signing certificate.
   The certificate is the same one used by the Android APK workflow; obtain its
   fingerprints with keytool -list -v -keystore <release-keystore> -alias <alias>.\n   The Android Actions log also prints the active Release certificate SHA-1 and SHA-256.
4. In Authentication → Sign-in method, enable **Google** and set the support email.
5. Download the google-services.json for the newly registered com.kira.app app.
   It must include a Web OAuth client (oauth_client with client_type: 3) for
   Google Credential Manager.

## Local Android builds

Place the downloaded file at:

    android/google-services.json

This file is ignored by Git. android/native.py validates the package name and
injects only the required Firebase values into the generated Android BuildConfig.
Do not rename the old ai.kira.mobile config to com.kira.app; the build rejects it.

## GitHub Actions

Create the repository Actions secret:

    FIREBASE_ANDROID_CONFIG_BASE64

Its value must be the base64 encoding of the complete google-services.json file.
For example, on PowerShell:

    [Convert]::ToBase64String([IO.File]::ReadAllBytes("google-services.json"))

The Android workflow decodes the secret into the ignored local config file before
preparing the Tauri Android project. If the secret is absent, the APK can still
build, but Google account sign-in reports that Firebase is not configured.

## App behavior and scope

- Settings → Account exposes **Continue with Google** and **Sign out** on Android.
- Google Credential Manager obtains the Google ID token; Firebase Authentication
  exchanges it for a Firebase session.
- Firebase Auth's native session persistence is used; the app does not store ID
  tokens in JavaScript or local storage.
- Firebase Analytics, Firestore, and Storage SDKs are included for future use.
  Cloud chat/history synchronization and file upload are not implemented by this
  authentication change.
- The Firebase Google provider must be enabled in the Firebase Console before
  sign-in can succeed.

## Validation

python -m unittest discover -s android -p "*_test.py" -v tests the Gradle
configuration helper, including rejection of a config registered for the old
ai.kira.mobile package.

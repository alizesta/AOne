# Firebase on Android (AOne)

AOne's Android package is com.AOne.app. Register the Android client in the new Firebase project named AOne using the exact package ID below.

## Firebase Console

1. Open the new Firebase project AOne.
2. Add an Android app with package name exactly com.AOne.app.
3. Register the SHA-1 and SHA-256 fingerprints of the AOne Release signing certificate.
   The certificate is the same one used by the Android APK workflow; obtain its
   fingerprints with `keytool -list -v -keystore <release-keystore> -alias <alias>`.
   The Android Actions log also prints the active Release certificate SHA-1 and SHA-256.
4. In Authentication → Sign-in method, enable **Google** and set the support email.
5. Download the google-services.json for the newly registered com.AOne.app app.
   It must include a Web OAuth client (oauth_client with client_type: 3) for
   Google Credential Manager.

## Local Android builds

Place the downloaded file at:

    android/google-services.json

This file is ignored by Git. android/native.py validates the package name and
injects only the required Firebase values into the generated Android BuildConfig.
Do not reuse a google-services.json registered for a different package; the build rejects it.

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

`python -m unittest discover -s android -p "*_test.py" -v` tests Android preparation,
Firebase dependency pins, generated Gradle/Kotlin toolchain patching, and signing
configuration, including rejection of historical package IDs.

## Stable Android build toolchain

The Android workflow pins the compatible stable toolchain:

- Rust 1.101.0 and Tauri CLI / Rust crates 2.13.1.
- Node.js 26.15.1 with npm 12.2.3.
- Python 3.15.3.
- JDK 26, matching Kotlin 2.5's supported JVM target while remaining supported by Gradle 9.9.3.
- Android SDK platform 37.0, Build Tools 37.0.0, and NDK 30.0.16248370.
- Android Gradle Plugin 9.5.3, Gradle 9.9.3, and Kotlin Gradle Plugin 2.5.0.
- Firebase BoM 35.3.0, AndroidX Credentials 1.6.0, and Google Identity 1.2.1.

The Tauri CLI generates the base Android project. Before Gradle runs,
`android/native.py` applies the AGP/Gradle/Kotlin versions through
`android/gradle_toolchain.py`. Keep these versions aligned with Firebase's
Kotlin metadata and verify the generated project and Release APK together.

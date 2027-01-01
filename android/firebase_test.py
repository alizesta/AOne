from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

from firebase import ANDROID_APPLICATION_ID, FIREBASE_DEPENDENCIES, configure_firebase


GRADLE = """plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "__ANDROID_APPLICATION_ID__"
    defaultConfig {
        applicationId = "__ANDROID_APPLICATION_ID__"
        minSdk = 26
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.15.0")
}
""".replace("__ANDROID_APPLICATION_ID__", ANDROID_APPLICATION_ID)


def firebase_config(package_name: str = ANDROID_APPLICATION_ID) -> dict:
    return {
        "project_info": {
            "project_number": "923525907829",
            "project_id": "aone-test",
            "storage_bucket": "aone-test.firebasestorage.app",
        },
        "client": [{
            "client_info": {
                "mobilesdk_app_id": "1:923525907829:android:example",
                "android_client_info": {"package_name": package_name},
            },
            "api_key": [{"current_key": "AIzaExamplePublicFirebaseKey"}],
            "oauth_client": [{
                "client_id": "923525907829-example.apps.googleusercontent.com",
                "client_type": 3,
            }],
        }],
    }


class FirebaseAndroidConfigTests(unittest.TestCase):
    def test_firebase_dependencies_match_current_tauri_kotlin_toolchain(self):
        self.assertIn('firebase-bom:35.3.0', FIREBASE_DEPENDENCIES[0])
        self.assertIn('implementation("androidx.credentials:credentials:1.6.0")', FIREBASE_DEPENDENCIES)
        self.assertIn('implementation("androidx.credentials:credentials-play-services-auth:1.6.0")', FIREBASE_DEPENDENCIES)
        self.assertIn('implementation("com.google.android.libraries.identity.googleid:googleid:1.2.1")', FIREBASE_DEPENDENCIES)
        self.assertFalse(any('1.3.0' in item or '33.8.0' in item or '1.1.1' in item or '1.2.0' in item for item in FIREBASE_DEPENDENCIES))

    def test_adds_firebase_and_google_identity_dependencies_idempotently(self):
        with tempfile.TemporaryDirectory() as directory:
            app_dir = pathlib.Path(directory)
            gradle = app_dir / "build.gradle.kts"
            config = app_dir / "google-services.json"
            gradle.write_text(GRADLE, encoding="utf-8")
            config.write_text(json.dumps(firebase_config()), encoding="utf-8")

            values = configure_firebase(app_dir, config)
            once = gradle.read_text(encoding="utf-8")
            second_values = configure_firebase(app_dir, config)
            twice = gradle.read_text(encoding="utf-8")

        self.assertEqual(once, twice)
        self.assertEqual(values, second_values)
        for dependency in FIREBASE_DEPENDENCIES:
            self.assertEqual(twice.count(dependency), 1)
        self.assertIn(r'buildConfigField("String", "FIREBASE_PROJECT_ID", "\"aone-test\"")', twice)
        self.assertIn(r'buildConfigField("String", "FIREBASE_WEB_CLIENT_ID", "\"923525907829-example.apps.googleusercontent.com\"")', twice)
        self.assertIn("buildFeatures { buildConfig = true }", twice)

    def test_build_without_firebase_config_keeps_empty_safe_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            app_dir = pathlib.Path(directory)
            gradle = app_dir / "build.gradle.kts"
            gradle.write_text(GRADLE, encoding="utf-8")

            values = configure_firebase(app_dir, app_dir / "missing.json")
            result = gradle.read_text(encoding="utf-8")

        self.assertTrue(all(value == "" for value in values.values()))
        self.assertIn(r'buildConfigField("String", "FIREBASE_APP_ID", "\"\"")', result)
        self.assertTrue(all(dependency in result for dependency in FIREBASE_DEPENDENCIES))

    def test_rejects_firebase_config_without_oauth_web_client(self):
        config_value = firebase_config()
        config_value["client"][0]["oauth_client"] = [
            item for item in config_value["client"][0]["oauth_client"]
            if item.get("client_type") != 3
        ]
        with tempfile.TemporaryDirectory() as directory:
            app_dir = pathlib.Path(directory)
            (app_dir / "build.gradle.kts").write_text(GRADLE, encoding="utf-8")
            config = app_dir / "google-services.json"
            config.write_text(json.dumps(config_value), encoding="utf-8")

            with self.assertRaisesRegex(RuntimeError, "OAuth web client"):
                configure_firebase(app_dir, config)

    def test_rejects_old_firebase_registration_for_different_package(self):
        with tempfile.TemporaryDirectory() as directory:
            app_dir = pathlib.Path(directory)
            (app_dir / "build.gradle.kts").write_text(GRADLE, encoding="utf-8")
            config = app_dir / "google-services.json"
            config.write_text(json.dumps(firebase_config("ai.kira.mobile")), encoding="utf-8")

            with self.assertRaisesRegex(RuntimeError, ANDROID_APPLICATION_ID):
                configure_firebase(app_dir, config)

    def test_rejects_previous_package_registration(self):
        with tempfile.TemporaryDirectory() as directory:
            app_dir = pathlib.Path(directory)
            (app_dir / "build.gradle.kts").write_text(GRADLE, encoding="utf-8")
            config = app_dir / "google-services.json"
            config.write_text(json.dumps(firebase_config("com.kira.app")), encoding="utf-8")

            with self.assertRaisesRegex(RuntimeError, ANDROID_APPLICATION_ID):
                configure_firebase(app_dir, config)

    def test_native_kotlin_package_matches_android_application_id(self):
        source = pathlib.Path(__file__).with_name("KiraNative.kt").read_text(encoding="utf-8")
        self.assertIn(f"package {ANDROID_APPLICATION_ID}", source.splitlines()[0])

    def test_rejects_malformed_firebase_config(self):
        with tempfile.TemporaryDirectory() as directory:
            app_dir = pathlib.Path(directory)
            (app_dir / "build.gradle.kts").write_text(GRADLE, encoding="utf-8")
            config = app_dir / "google-services.json"
            config.write_text("{", encoding="utf-8")

            with self.assertRaisesRegex(RuntimeError, "valid JSON"):
                configure_firebase(app_dir, config)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import pathlib
import tempfile
import unittest

from gradle_compat import patch_tauri_fs_android_gradle


class TauriFsGradleCompatibilityTests(unittest.TestCase):
    def make_cache(self, root: pathlib.Path, source: str) -> pathlib.Path:
        path = (
            root / "registry/src/index.crates.io-example/"
            "tauri-plugin-fs-2.3.0/android/build.gradle.kts"
        )
        path.parent.mkdir(parents=True)
        path.write_text(source, encoding="utf-8")
        return path

    def test_removes_only_library_target_sdk_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            cargo_home = pathlib.Path(directory)
            path = self.make_cache(
                cargo_home,
                'android {\\n    defaultConfig {\\n        minSdk = 24\\n'
                '        targetSdk = 34\\n    }\\n}\\n',
            )
            returned = patch_tauri_fs_android_gradle(cargo_home)
            once = path.read_text(encoding="utf-8")
            patch_tauri_fs_android_gradle(cargo_home)
            twice = path.read_text(encoding="utf-8")

        self.assertEqual(returned, path)
        self.assertNotIn("targetSdk =", once)
        self.assertIn(
            "// AOne compatibility: targetSdk is configured by the consuming app.",
            once,
        )
        self.assertEqual(once, twice)
        self.assertIn("minSdk = 24", twice)

    def test_rejects_unexpected_library_target_sdk_instead_of_guessing(self):
        with tempfile.TemporaryDirectory() as directory:
            cargo_home = pathlib.Path(directory)
            self.make_cache(
                cargo_home,
                "android { defaultConfig { targetSdk = 35 } }\\n",
            )
            with self.assertRaisesRegex(RuntimeError, "Unexpected tauri-plugin-fs"):
                patch_tauri_fs_android_gradle(cargo_home)

    def test_requires_exactly_one_cached_plugin_source(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(RuntimeError, "found 0"):
                patch_tauri_fs_android_gradle(pathlib.Path(directory))


if __name__ == "__main__":
    unittest.main()

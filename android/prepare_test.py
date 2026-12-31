from __future__ import annotations

import json
import pathlib
import tempfile
import unittest

from firebase import ANDROID_APPLICATION_ID
from prepare import configure_android_capabilities, configure_android_cargo, prepare_android_project


class AndroidPrepareTests(unittest.TestCase):
    def test_android_cargo_is_idempotent_and_excludes_desktop_integrations(self):
        with tempfile.TemporaryDirectory() as directory:
            cargo = pathlib.Path(directory) / "Cargo.toml"
            cargo.write_text(
                '[package]\nname = "aone-desktop-app"\n\n'
                '[[bin]]\nname = "aone-desktop"\n\n'
                '[dependencies]\n'
                'tauri = { version = "=2.13.1", features = ["tray-icon", "image-png"] }\n'
                'aone-app = { path = "../../rust/aone_app" }\n'
                'tauri-plugin-global-shortcut = "=2.4.1"\n',
                encoding="utf-8",
            )
            configure_android_cargo(cargo)
            once = cargo.read_text(encoding="utf-8")
            configure_android_cargo(cargo)
            twice = cargo.read_text(encoding="utf-8")
        self.assertEqual(once, twice)
        self.assertIn('name = "kira_mobile"', twice)
        self.assertIn('jni = "0.21"', twice)
        self.assertIn('aone-core = { path = "../../rust/aone-core" }', twice)
        self.assertNotIn("tray-icon", twice)
        self.assertNotIn("tauri-plugin-global-shortcut", twice)

    def test_android_capability_keeps_host_ipc_but_removes_desktop_commands(self):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / "main-window.json"
            path.write_text(json.dumps({
                "identifier": "main-window",
                "windows": ["main", "companion"],
                "permissions": [
                    "allow-aone-host-dispatch",
                    "core:event:allow-listen",
                    "core:event:allow-unlisten",
                    "core:window:allow-close",
                    "global-shortcut:allow-register",
                    "clipboard-manager:allow-read-text",
                    "dialog:allow-open",
                ],
            }), encoding="utf-8")
            configure_android_capabilities(path)
            result = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(result["windows"], ["main"])
        self.assertIn("allow-aone-host-dispatch", result["permissions"])
        self.assertIn("core:event:allow-listen", result["permissions"])
        self.assertIn("core:app:allow-register-listener", result["permissions"])
        self.assertIn("core:app:allow-remove-listener", result["permissions"])
        self.assertIn("clipboard-manager:allow-read-text", result["permissions"])
        self.assertNotIn("core:window:allow-close", result["permissions"])
        self.assertNotIn("global-shortcut:allow-register", result["permissions"])

    def test_project_preparation_is_idempotent_and_leaves_desktop_configuration_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            android = root / "android"
            tauri = root / "ui/src-tauri"
            (android).mkdir()
            (tauri / "src").mkdir(parents=True)
            (tauri / "capabilities").mkdir()
            (android / "lib.rs").write_text("mod keystore;\n", encoding="utf-8")
            (android / "keystore.rs").write_text("// Android vault\n", encoding="utf-8")
            (tauri / "Cargo.toml").write_text(
                '[package]\nname = "aone-desktop-app"\n\n[[bin]]\nname = "aone-desktop"\n'
                '\n[dependencies]\ntauri = { version = "=2.13.1", features = ["tray-icon", "image-png"] }\n'
                'aone-app = { path = "../../rust/aone_app" }\n'
                'tauri-plugin-global-shortcut = "=2.4.1"\n',
                encoding="utf-8",
            )
            desktop_config = '{"identifier":"com.kira.desktop","app":{"windows":[{"label":"main"},{"label":"companion"}]}}\n'
            (tauri / "tauri.conf.json").write_text(desktop_config, encoding="utf-8")
            (tauri / "capabilities/main-window.json").write_text(json.dumps({
                "identifier": "main-window",
                "windows": ["main", "companion"],
                "permissions": [
                    "allow-aone-host-dispatch",
                    "core:event:allow-listen",
                    "core:event:allow-unlisten",
                    "global-shortcut:allow-register",
                ],
            }), encoding="utf-8")
            (tauri / "capabilities/companion-window.json").write_text("{}", encoding="utf-8")

            prepare_android_project(root, android)
            once = (tauri / "tauri.android.conf.json").read_text(encoding="utf-8")
            prepare_android_project(root, android)
            twice = (tauri / "tauri.android.conf.json").read_text(encoding="utf-8")
            result = json.loads(twice)

            self.assertEqual(once, twice)
            self.assertEqual((tauri / "tauri.conf.json").read_text(encoding="utf-8"), desktop_config)
            self.assertFalse((tauri / "capabilities/companion-window.json").exists())
            self.assertEqual((tauri / "src/lib.rs").read_text(encoding="utf-8"), "mod keystore;\n")
            self.assertIn("kira_mobile::run()", (tauri / "src/main.rs").read_text(encoding="utf-8"))
            self.assertEqual(result["identifier"], ANDROID_APPLICATION_ID)
            self.assertEqual(result["bundle"]["android"]["minSdkVersion"], 26)
            self.assertNotIn("companion", json.dumps(result))
            cargo = (tauri / "Cargo.toml").read_text(encoding="utf-8")
            self.assertNotIn("tray-icon", cargo)
            self.assertNotIn("tauri-plugin-global-shortcut", cargo)
            build = (tauri / "build.rs").read_text(encoding="utf-8")
            self.assertIn('"aone_host_dispatch"', build)
            self.assertNotIn("aone_companion", build)


if __name__ == "__main__":
    unittest.main()

"""Prepare the Android-only Tauri target in a disposable CI checkout.

Desktop source configuration is never rewritten. Platform-specific settings live in
tauri.android.conf.json, and the UI has already been integrated through real modules.
"""
from __future__ import annotations

import json
import pathlib
import re
import shutil


ROOT = pathlib.Path(__file__).resolve().parent.parent


def configure_android_cargo(cargo_path: pathlib.Path) -> None:
    source = cargo_path.read_text(encoding="utf-8")
    if "[lib]" not in source:
        marker = "[[bin]]"
        if source.count(marker) != 1:
            raise RuntimeError("Expected one Tauri binary target in ui/src-tauri/Cargo.toml")
        library = '[lib]\nname = "kira_mobile"\ncrate-type = ["staticlib", "cdylib", "rlib"]\n\n'
        source = source.replace(marker, library + marker, 1)
    elif 'name = "kira_mobile"' not in source or 'crate-type = ["staticlib", "cdylib", "rlib"]' not in source:
        raise RuntimeError("The existing Android library target has an unexpected definition")

    tauri_dependency = re.search(r'(?m)^tauri\s*=\s*\{[^\n]*\}$', source)
    if not tauri_dependency:
        raise RuntimeError("The Tauri dependency declaration is missing")
    line = tauri_dependency.group(0)
    if "tray-icon" in line:
        updated = line.replace('"tray-icon", ', "").replace(', "tray-icon"', "")
        if updated == line:
            raise RuntimeError("Could not remove the desktop-only tray-icon feature")
        source = source[:tauri_dependency.start()] + updated + source[tauri_dependency.end():]

    source, removed_shortcut = re.subn(r'(?m)^tauri-plugin-global-shortcut\s*=.*\n', "", source)
    if removed_shortcut > 1:
        raise RuntimeError("Duplicate global-shortcut dependencies were found")

    if "aone-core = { path = "../../rust/aone-core" }" not in source:
        app_dependency = 'aone-app = { path = "../../rust/aone_app" }'
        if source.count(app_dependency) != 1:
            raise RuntimeError("Could not locate the aone-app dependency to add Android Keystore support")
        source = source.replace(
            app_dependency,
            app_dependency + '\naone-core = { path = "../../rust/aone-core" }',
            1,
        )
    if not re.search(r'(?m)^jni\s*=\s*"0\.21"', source):
        marker = 'aone-core = { path = "../../rust/aone-core" }'
        if source.count(marker) != 1:
            raise RuntimeError("The Android Keystore dependency anchor is ambiguous")
        source = source.replace(marker, marker + '\njni = "0.21"', 1)

    final_tauri_dependency = re.search(r'(?m)^tauri\\s*=\\s*\\{[^\\n]*\\}
    cargo_path.write_text(source, encoding="utf-8")


def configure_android_capabilities(capability_path: pathlib.Path) -> None:
    capability = json.loads(capability_path.read_text(encoding="utf-8"))
    permissions = capability.get("permissions")
    if not isinstance(permissions, list):
        raise RuntimeError("The main-window capability has no permission list")
    allowed_prefixes = (
        "allow-aone-host",
        "core:event:",
        "clipboard-manager:",
        "dialog:",
        "fs:",
        "notification:",
    )
    filtered = [
        item for item in permissions
        if isinstance(item, str) and item.startswith(allowed_prefixes)
    ]
    required = {
        "allow-aone-host-dispatch",
        "core:event:allow-listen",
        "core:event:allow-unlisten",
    }
    missing = required.difference(filtered)
    if missing:
        raise RuntimeError("Android IPC capability is missing required permissions: " + ", ".join(sorted(missing)))
    capability["windows"] = ["main"]
    capability["permissions"] = filtered
    capability_path.write_text(json.dumps(capability, indent=2) + "\n", encoding="utf-8")


def prepare_android_project(root: pathlib.Path = ROOT, android_dir: pathlib.Path | None = None) -> None:
    root = root.resolve()
    android_dir = (android_dir or root / "android").resolve()
    tauri = root / "ui" / "src-tauri"
    src = tauri / "src"
    capabilities = tauri / "capabilities"

    for name in ("lib.rs", "keystore.rs"):
        origin = android_dir / name
        if not origin.is_file():
            raise RuntimeError(f"Android native source is missing: {origin}")
        shutil.copyfile(origin, src / name)

    (src / "main.rs").write_text(
        "fn main() {\n    kira_mobile::run();\n}\n",
        encoding="utf-8",
    )
    (tauri / "build.rs").write_text(
        """fn main() {
    // Android exposes exactly one command; desktop window APIs are not registered.
    let attributes = tauri_build::Attributes::new()
        .app_manifest(tauri_build::AppManifest::new().commands(&["aone_host_dispatch"]));
    if let Err(error) = tauri_build::try_build(attributes) {
        eprintln!("tauri build configuration failed: {error:#}");
        std::process::exit(1);
    }
}
""",
        encoding="utf-8",
    )

    configure_android_cargo(tauri / "Cargo.toml")
    configure_android_capabilities(capabilities / "main-window.json")
    companion = capabilities / "companion-window.json"
    if companion.exists():
        companion.unlink()

    native_script = (android_dir / "native.py").resolve()
    android_config = {
        "$schema": "../node_modules/@tauri-apps/cli/config.schema.json",
        "identifier": "com.kira.app",
        "build": {
            "beforeBuildCommand": f'npm run build && python3 "{native_script}"',
        },
        "app": {
            "windows": [{"label": "main", "title": "AOne"}],
        },
        "bundle": {
            "resources": [],
            "targets": "all",
            "android": {"minSdkVersion": 26},
        },
    }
    (tauri / "tauri.android.conf.json").write_text(
        json.dumps(android_config, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    prepare_android_project()
, source)
    if "tauri-plugin-global-shortcut" in source or not final_tauri_dependency or "tray-icon" in final_tauri_dependency.group(0):
        raise RuntimeError("Android Cargo configuration still includes a desktop-only feature")
    cargo_path.write_text(source, encoding="utf-8")


def configure_android_capabilities(capability_path: pathlib.Path) -> None:
    capability = json.loads(capability_path.read_text(encoding="utf-8"))
    permissions = capability.get("permissions")
    if not isinstance(permissions, list):
        raise RuntimeError("The main-window capability has no permission list")
    allowed_prefixes = (
        "allow-aone-host",
        "core:event:",
        "clipboard-manager:",
        "dialog:",
        "fs:",
        "notification:",
    )
    filtered = [
        item for item in permissions
        if isinstance(item, str) and item.startswith(allowed_prefixes)
    ]
    required = {
        "allow-aone-host-dispatch",
        "core:event:allow-listen",
        "core:event:allow-unlisten",
    }
    missing = required.difference(filtered)
    if missing:
        raise RuntimeError("Android IPC capability is missing required permissions: " + ", ".join(sorted(missing)))
    capability["windows"] = ["main"]
    capability["permissions"] = filtered
    capability_path.write_text(json.dumps(capability, indent=2) + "\n", encoding="utf-8")


def prepare_android_project(root: pathlib.Path = ROOT, android_dir: pathlib.Path | None = None) -> None:
    root = root.resolve()
    android_dir = (android_dir or root / "android").resolve()
    tauri = root / "ui" / "src-tauri"
    src = tauri / "src"
    capabilities = tauri / "capabilities"

    for name in ("lib.rs", "keystore.rs"):
        origin = android_dir / name
        if not origin.is_file():
            raise RuntimeError(f"Android native source is missing: {origin}")
        shutil.copyfile(origin, src / name)

    (src / "main.rs").write_text(
        "fn main() {\n    kira_mobile::run();\n}\n",
        encoding="utf-8",
    )
    (tauri / "build.rs").write_text(
        """fn main() {
    // Android exposes exactly one command; desktop window APIs are not registered.
    let attributes = tauri_build::Attributes::new()
        .app_manifest(tauri_build::AppManifest::new().commands(&["aone_host_dispatch"]));
    if let Err(error) = tauri_build::try_build(attributes) {
        eprintln!("tauri build configuration failed: {error:#}");
        std::process::exit(1);
    }
}
""",
        encoding="utf-8",
    )

    configure_android_cargo(tauri / "Cargo.toml")
    configure_android_capabilities(capabilities / "main-window.json")
    companion = capabilities / "companion-window.json"
    if companion.exists():
        companion.unlink()

    native_script = (android_dir / "native.py").resolve()
    android_config = {
        "$schema": "../node_modules/@tauri-apps/cli/config.schema.json",
        "identifier": "com.kira.app",
        "build": {
            "beforeBuildCommand": f'npm run build && python3 "{native_script}"',
        },
        "app": {
            "windows": [{"label": "main", "title": "AOne"}],
        },
        "bundle": {
            "resources": [],
            "targets": "all",
            "android": {"minSdkVersion": 26},
        },
    }
    (tauri / "tauri.android.conf.json").write_text(
        json.dumps(android_config, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    prepare_android_project()

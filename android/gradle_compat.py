"""Narrow compatibility patches for pinned third-party Android Gradle plugins."""
from __future__ import annotations

import os
import pathlib
import re


FS_PLUGIN_RELATIVE_PATH = pathlib.Path(
    "registry/src"
)  # Cargo registry source roots are hash-suffixed and vary by runner.


def patch_tauri_fs_android_gradle(cargo_home: pathlib.Path | None = None) -> pathlib.Path:
    """Remove library-only targetSdk from the pinned tauri-plugin-fs 2.3.0 Android DSL.

    targetSdk belongs to the consuming app, not an Android library/AAR. AGP 9
    removed it from the library defaultConfig DSL, while this pinned plugin
    still declares it. The exact version and exact assignment are guarded so a
    future crate update cannot silently receive an unintended source rewrite.
    """
    if cargo_home is None:
        cargo_home = pathlib.Path(os.environ.get("CARGO_HOME", pathlib.Path.home() / ".cargo"))
    cargo_home = cargo_home.resolve()
    matches = sorted(
        (cargo_home / FS_PLUGIN_RELATIVE_PATH).glob(
            "*/tauri-plugin-fs-2.3.0/android/build.gradle.kts"
        )
    )
    if len(matches) != 1:
        raise RuntimeError(
            "Expected exactly one cached tauri-plugin-fs 2.3.0 Android Gradle file; "
            f"found {len(matches)}"
        )

    gradle_path = matches[0]
    source = gradle_path.read_text(encoding="utf-8")
    marker = "// AOne compatibility: targetSdk is configured by the consuming app."
    if marker in source:
        if re.search(r"(?m)^\s*targetSdk\s*=", source):
            raise RuntimeError("The tauri-plugin-fs compatibility marker exists beside targetSdk")
        return gradle_path

    assignment = re.compile(r"(?m)^(?P<indent>[ \t]*)targetSdk[ \t]*=[ \t]*34[ \t]*(?:\r?\n|$)")
    found = list(assignment.finditer(source))
    if len(found) != 1:
        raise RuntimeError(
            "Unexpected tauri-plugin-fs 2.3.0 Android targetSdk declaration; "
            f"expected one 'targetSdk = 34', found {len(found)}"
        )

    source = assignment.sub(
        lambda match: (
            f"{match.group('indent')}{marker}\n"
        ),
        source,
        count=1,
    )
    gradle_path.write_text(source, encoding="utf-8")
    return gradle_path

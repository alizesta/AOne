"""Pin the generated Tauri Android project to a mutually compatible stable toolchain."""
from pathlib import Path
import re

AGP_VERSION = "9.6.0"
GRADLE_VERSION = "9.9.3"
KOTLIN_VERSION = "2.5.0"

_PATTERNS = {
    "agp": (
        re.compile(r'(classpath\(\s*["\']com\.android\.tools\.build:gradle:)\d+\.\d+\.\d+(["\']\s*\))'),
        re.compile(r'(?m)^(\s*agp\s*=\s*["\'])\d+\.\d+\.\d+(["\'])'),
        re.compile(r'(id\(\s*["\']com\.android\.(?:application|library)["\']\s*\)\s*version\s*["\'])\d+\.\d+\.\d+(["\'])'),
    ),
    "kotlin": (
        re.compile(r'(?m)^(\s*kotlin\s*=\s*["\'])\d+\.\d+\.\d+(["\'])'),
        re.compile(r'(?m)^(\s*(?:kotlinVersion|kotlin_version)\s*=\s*["\'])\d+\.\d+\.\d+(["\'])'),
        re.compile(r'(classpath\(\s*["\']org\.jetbrains\.kotlin:kotlin-gradle-plugin:)\d+\.\d+\.\d+(["\']\s*\))'),
        re.compile(r'(id\(\s*["\']org\.jetbrains\.kotlin\.android["\']\s*\)\s*version\s*["\'])\d+\.\d+\.\d+(["\'])'),
    ),
    "gradle": (
        re.compile(r'(?m)^(distributionUrl=.*?gradle-)\d+\.\d+(?:\.\d+)?(-bin\.zip.*)$'),
    ),
}

_TARGETS = {"agp": AGP_VERSION, "kotlin": KOTLIN_VERSION, "gradle": GRADLE_VERSION}


def patch_generated_android_toolchain(project_dir: Path) -> dict[str, int]:
    """Update Tauri's generated AGP/Kotlin/Gradle versions and fail on unknown templates."""
    project_dir = Path(project_dir)
    if not project_dir.is_dir():
        raise RuntimeError(f"Generated Android project directory is missing: {project_dir}")

    found = {name: False for name in _PATTERNS}
    changed = {name: 0 for name in _PATTERNS}
    suffixes = {".gradle", ".kts", ".toml", ".properties"}

    for path in project_dir.rglob("*"):
        if not path.is_file() or path.suffix not in suffixes:
            continue
        try:
            original = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        updated = original

        for name, patterns in _PATTERNS.items():
            target = _TARGETS[name]
            for pattern in patterns:
                if pattern.search(updated):
                    found[name] = True
                    candidate, count = pattern.subn(
                        lambda match, version=target: f"{match.group(1)}{version}{match.group(2)}",
                        updated,
                    )
                    if candidate != updated:
                        changed[name] += count
                        updated = candidate

        if updated != original:
            path.write_text(updated, encoding="utf-8")

    missing = [name for name, present in found.items() if not present]
    if missing:
        raise RuntimeError(
            "Unrecognized Tauri Android Gradle template; could not locate version declarations for: "
            + ", ".join(missing)
        )
    return changed

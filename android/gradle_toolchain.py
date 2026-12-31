"""Pin the generated Tauri Android project to a mutually compatible stable toolchain."""
from pathlib import Path
import re

AGP_VERSION = "9.5.3"
GRADLE_VERSION = "9.9.3"
KOTLIN_VERSION = "2.5.0"

_PATTERNS = {
    "agp": (
        re.compile(r'((?:classpath|implementation)\(\s*["\']com\.android\.tools\.build:gradle:)\d+\.\d+\.\d+(["\']\s*\))'),
        re.compile(r'(?m)^(\s*agp\s*=\s*["\'])\d+\.\d+\.\d+(["\'])'),
        re.compile(r'(id\(\s*["\']com\.android\.(?:application|library)["\']\s*\)\s*version\s*["\'])\d+\.\d+\.\d+(["\'])'),
    ),
    "kotlin": (
        re.compile(r'(?m)^(\s*kotlin\s*=\s*["\'])\d+\.\d+\.\d+(["\'])'),
        re.compile(r'(?m)^(\s*(?:kotlinVersion|kotlin_version)\s*=\s*["\'])\d+\.\d+\.\d+(["\'])'),
        re.compile(r'((?:classpath|implementation)\(\s*["\']org\.jetbrains\.kotlin:kotlin-gradle-plugin:)\d+\.\d+\.\d+(["\']\s*\))'),
        re.compile(r'(id\(\s*["\']org\.jetbrains\.kotlin\.android["\']\s*\)\s*version\s*["\'])\d+\.\d+\.\d+(["\'])'),
    ),
    "gradle": (
        re.compile(r'(?m)^(distributionUrl=.*?gradle-)\d+\.\d+(?:\.\d+)?(-bin\.zip.*)$'),
    ),
}

_TARGETS = {"agp": AGP_VERSION, "kotlin": KOTLIN_VERSION, "gradle": GRADLE_VERSION}


def _pin_build_src_kotlin(path: Path) -> int:
    """buildSrc loads first: AGP brings its own older Kotlin plugin there, which then wins
    over the root classpath. Declaring ours next to AGP makes buildSrc resolve it."""
    if not path.is_file():
        return 0
    source = path.read_text(encoding="utf-8")
    if "kotlin-gradle-plugin" in source:
        return 0
    updated, count = re.subn(
        r'(?m)^([ \t]*)implementation\(\s*["\']com\.android\.tools\.build:gradle:[^)]*\)[ \t]*$',
        lambda match: f'{match.group(0)}\n{match.group(1)}implementation("org.jetbrains.kotlin:kotlin-gradle-plugin:{KOTLIN_VERSION}")',
        source,
        count=1,
    )
    if count != 1:
        raise RuntimeError("buildSrc/build.gradle.kts has no Android Gradle plugin dependency to pin Kotlin beside")
    path.write_text(updated, encoding="utf-8")
    return count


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

    changed["kotlin"] += _pin_build_src_kotlin(project_dir / "buildSrc" / "build.gradle.kts")

    missing = [name for name, present in found.items() if not present]
    if missing:
        raise RuntimeError(
            "Unrecognized Tauri Android Gradle template; could not locate version declarations for: "
            + ", ".join(missing)
        )
    return changed

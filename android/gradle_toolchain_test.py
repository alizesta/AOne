import tempfile
import unittest
from pathlib import Path

from gradle_toolchain import (
    AGP_VERSION,
    GRADLE_VERSION,
    KOTLIN_VERSION,
    patch_generated_android_toolchain,
)


class GeneratedAndroidToolchainTests(unittest.TestCase):
    def test_patches_agp_gradle_and_kotlin_versions(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            (project / "gradle").mkdir()
            (project / "gradle" / "wrapper").mkdir()
            (project / "build.gradle.kts").write_text(
                'plugins {\n'
                '    id("com.android.application") version "9.6.0" apply false\n'
                '    id("org.jetbrains.kotlin.android") version "2.5.0" apply false\n'
                '}\n',
                encoding="utf-8",
            )
            (project / "gradle" / "libs.versions.toml").write_text(
                '[versions]\nagp = "9.3.1"\nkotlin = "2.2.0"\n',
                encoding="utf-8",
            )
            (project / "gradle" / "wrapper" / "gradle-wrapper.properties").write_text(
                'distributionUrl=https\\://services.gradle.org/distributions/gradle-9.9.3-bin.zip\n',
                encoding="utf-8",
            )

            changed = patch_generated_android_toolchain(project)

            self.assertEqual(changed, {"agp": 2, "kotlin": 2, "gradle": 1})
            self.assertIn(f'version "{AGP_VERSION}"', (project / "build.gradle.kts").read_text())
            self.assertIn(f'version "{KOTLIN_VERSION}"', (project / "build.gradle.kts").read_text())
            self.assertIn(f'agp = "{AGP_VERSION}"', (project / "gradle" / "libs.versions.toml").read_text())
            self.assertIn(f'kotlin = "{KOTLIN_VERSION}"', (project / "gradle" / "libs.versions.toml").read_text())
            self.assertIn(f"gradle-{GRADLE_VERSION}-bin.zip", (project / "gradle" / "wrapper" / "gradle-wrapper.properties").read_text())

    def test_patch_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            (project / "gradle" / "wrapper").mkdir(parents=True)
            (project / "build.gradle.kts").write_text(
                'plugins {\n'
                f'    id("com.android.application") version "{AGP_VERSION}" apply false\n'
                f'    id("org.jetbrains.kotlin.android") version "{KOTLIN_VERSION}" apply false\n'
                '}\n',
                encoding="utf-8",
            )
            (project / "gradle" / "libs.versions.toml").write_text(
                f'[versions]\nagp = "{AGP_VERSION}"\nkotlin = "{KOTLIN_VERSION}"\n',
                encoding="utf-8",
            )
            (project / "gradle" / "wrapper" / "gradle-wrapper.properties").write_text(
                f"distributionUrl=https\\://services.gradle.org/distributions/gradle-{GRADLE_VERSION}-bin.zip\n",
                encoding="utf-8",
            )

            changed = patch_generated_android_toolchain(project)

            self.assertEqual(changed, {"agp": 0, "kotlin": 0, "gradle": 0})

    def test_unknown_template_fails_instead_of_building_with_an_old_compiler(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            (project / "build.gradle.kts").write_text("plugins {}\n", encoding="utf-8")
            with self.assertRaisesRegex(RuntimeError, "Unrecognized Tauri Android Gradle template"):
                patch_generated_android_toolchain(project)


if __name__ == "__main__":
    unittest.main()

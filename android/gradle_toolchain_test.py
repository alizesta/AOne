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
    def test_patches_tauri_cli_buildscript_and_wrapper_versions(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            (project / "gradle" / "wrapper").mkdir(parents=True)
            (project / "build.gradle.kts").write_text(
                'buildscript {\n'
                '    dependencies {\n'
                '        classpath("com.android.tools.build:gradle:9.5.2")\n'
                '        classpath("org.jetbrains.kotlin:kotlin-gradle-plugin:2.2.10")\n'
                '    }\n'
                '}\n',
                encoding="utf-8",
            )
            wrapper = project / "gradle" / "wrapper" / "gradle-wrapper.properties"
            wrapper.write_text(
                'distributionUrl=https\\://services.gradle.org/distributions/gradle-9.9.2-bin.zip\n',
                encoding="utf-8",
            )

            changed = patch_generated_android_toolchain(project)

            self.assertEqual(changed, {"agp": 1, "kotlin": 1, "gradle": 1})
            build_file = (project / "build.gradle.kts").read_text(encoding="utf-8")
            self.assertIn(f"com.android.tools.build:gradle:{AGP_VERSION}", build_file)
            self.assertIn(f"org.jetbrains.kotlin:kotlin-gradle-plugin:{KOTLIN_VERSION}", build_file)
            self.assertIn(f"gradle-{GRADLE_VERSION}-bin.zip", wrapper.read_text(encoding="utf-8"))

    def test_pins_kotlin_in_build_src_where_agp_would_load_an_older_one(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            (project / "gradle" / "wrapper").mkdir(parents=True)
            (project / "buildSrc").mkdir()
            (project / "build.gradle.kts").write_text(
                'buildscript {\n    dependencies {\n'
                '        classpath("com.android.tools.build:gradle:9.5.2")\n'
                '        classpath("org.jetbrains.kotlin:kotlin-gradle-plugin:2.2.10")\n'
                '    }\n}\n',
                encoding="utf-8",
            )
            # Tauri CLI 2.13.1 buildSrc template.
            (project / "buildSrc" / "build.gradle.kts").write_text(
                'plugins {\n    `kotlin-dsl`\n}\n\ndependencies {\n'
                '    compileOnly(gradleApi())\n'
                '    implementation("com.android.tools.build:gradle:9.5.2")\n}\n',
                encoding="utf-8",
            )
            (project / "gradle" / "wrapper" / "gradle-wrapper.properties").write_text(
                'distributionUrl=https\\://services.gradle.org/distributions/gradle-9.9.2-bin.zip\n',
                encoding="utf-8",
            )

            patch_generated_android_toolchain(project)
            once = (project / "buildSrc" / "build.gradle.kts").read_text(encoding="utf-8")
            patch_generated_android_toolchain(project)
            twice = (project / "buildSrc" / "build.gradle.kts").read_text(encoding="utf-8")

        self.assertEqual(once, twice)
        self.assertIn(f"com.android.tools.build:gradle:{AGP_VERSION}", once)
        self.assertEqual(once.count(f'implementation("org.jetbrains.kotlin:kotlin-gradle-plugin:{KOTLIN_VERSION}")'), 1)

    def test_patches_plugin_dsl_and_version_catalog_templates(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            (project / "gradle").mkdir()
            (project / "gradle" / "wrapper").mkdir()
            (project / "build.gradle.kts").write_text(
                'plugins {\n'
                '    id("com.android.application") version "9.5.2" apply false\n'
                '    id("org.jetbrains.kotlin.android") version "2.2.10" apply false\n'
                '}\n',
                encoding="utf-8",
            )
            (project / "gradle" / "libs.versions.toml").write_text(
                '[versions]\nagp = "9.5.2"\nkotlin = "2.2.10"\n',
                encoding="utf-8",
            )
            (project / "gradle" / "wrapper" / "gradle-wrapper.properties").write_text(
                'distributionUrl=https\\://services.gradle.org/distributions/gradle-9.9.2-bin.zip\n',
                encoding="utf-8",
            )

            changed = patch_generated_android_toolchain(project)

            self.assertEqual(changed, {"agp": 2, "kotlin": 2, "gradle": 1})
            self.assertIn(f'version "{AGP_VERSION}"', (project / "build.gradle.kts").read_text())
            self.assertIn(f'version "{KOTLIN_VERSION}"', (project / "build.gradle.kts").read_text())
            self.assertIn(f'agp = "{AGP_VERSION}"', (project / "gradle" / "libs.versions.toml").read_text())
            self.assertIn(f'kotlin = "{KOTLIN_VERSION}"', (project / "gradle" / "libs.versions.toml").read_text())

    def test_patch_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temporary:
            project = Path(temporary)
            (project / "gradle" / "wrapper").mkdir(parents=True)
            (project / "build.gradle.kts").write_text(
                'buildscript {\n'
                '    dependencies {\n'
                f'        classpath("com.android.tools.build:gradle:{AGP_VERSION}")\n'
                f'        classpath("org.jetbrains.kotlin:kotlin-gradle-plugin:{KOTLIN_VERSION}")\n'
                '    }\n'
                '}\n',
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

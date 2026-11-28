import tempfile
import unittest
from pathlib import Path
from unity_preflight import inspect


class PreflightTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write("ProjectSettings/ProjectVersion.txt", "m_EditorVersion: 2017.4.40f1\n")
        self.write("ProjectSettings/ProjectSettings.asset", "  AndroidTargetArchitectures: 5\n  AndroidMinSdkVersion: 22\n  AndroidKeystoreName: private-secret\n")
        self.write("ProjectSettings/EditorBuildSettings.asset", "  - enabled: 1\n    path: Assets/Menu.unity\n  - enabled: 0\n    path: Assets/Disabled.unity\n")
        self.write("Assets/Menu.unity", "fixture")

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def test_metadata_and_secret_exclusion(self):
        report = inspect(self.root)
        self.assertEqual(report["editor_version"], "2017.4.40f1")
        self.assertEqual(report["android_architectures_raw"], "5")
        self.assertEqual(report["enabled_scenes"], ["Assets/Menu.unity"])
        self.assertNotIn("private-secret", str(report))

    def test_missing_scene(self):
        (self.root / "Assets/Menu.unity").unlink()
        self.assertEqual(inspect(self.root)["missing_scenes"], ["Assets/Menu.unity"])

    def test_native_and_network_indicators(self):
        self.write("Assets/Code.cs", '[DllImport("mono")] void X(); UnityWebRequest r;')
        hits = inspect(self.root)["source_indicators"]
        self.assertEqual(hits["native_import"][0]["matches"], ["mono"])
        self.assertEqual(hits["network_api"][0]["matches"], ["UnityWebRequest"])

    def test_plugins(self):
        self.write("Assets/Plugins/Android/example.aar", "fixture")
        self.assertEqual(inspect(self.root)["plugin_files"], ["Assets/Plugins/Android/example.aar"])

    def test_invalid_project(self):
        (self.root / "ProjectSettings/ProjectVersion.txt").write_text("invalid")
        with self.assertRaises(ValueError):
            inspect(self.root)


if __name__ == "__main__":
    unittest.main()

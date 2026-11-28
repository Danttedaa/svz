"""Synthetic APK fixtures only; no copyrighted game data."""
import importlib.util
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "input_audit", Path(__file__).resolve().parents[1] / "tools/input_audit.py")
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def elf(abi):
    cls, machine = audit.ELF[abi]
    return b"\x7fELF" + bytes([cls, 1, 1]) + bytes(11) + machine.to_bytes(2, "little")


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.apk = Path(self.temp.name) / "fixture.apk"

    def write(self, entries):
        with zipfile.ZipFile(self.apk, "w") as archive:
            for name, data in entries:
                archive.writestr(name, data)

    def mono(self, abi):
        return [
            ("AndroidManifest.xml", b"fixture"),
            ("assets/bin/Data/Managed/Assembly-CSharp.dll", b"fixture"),
            (f"lib/{abi}/libunity.so", elf(abi)),
            (f"lib/{abi}/libmono.so", elf(abi)),
        ]

    def test_legacy_mono(self):
        self.write(self.mono("armeabi-v7a"))
        report = audit.inspect(self.apk)
        self.assertEqual(report["runtime_candidate"], "unity-mono-candidate")
        self.assertFalse(report["arm64_runtime_candidate"])

    def test_arm64_mono_candidate(self):
        self.write(self.mono("arm64-v8a"))
        self.assertTrue(audit.inspect(self.apk)["arm64_runtime_candidate"])

    def test_arm64_il2cpp_candidate(self):
        self.write([
            ("AndroidManifest.xml", b"fixture"),
            ("assets/bin/Data/Managed/Metadata/global-metadata.dat", b"fixture"),
            ("lib/arm64-v8a/libunity.so", elf("arm64-v8a")),
            ("lib/arm64-v8a/libil2cpp.so", elf("arm64-v8a")),
        ])
        report = audit.inspect(self.apk)
        self.assertEqual(report["runtime_candidate"], "unity-il2cpp-candidate")
        self.assertTrue(report["arm64_runtime_candidate"])

    def test_wrong_elf_architecture(self):
        entries = self.mono("arm64-v8a")
        entries[-1] = (entries[-1][0], elf("armeabi-v7a"))
        self.write(entries)
        report = audit.inspect(self.apk)
        self.assertFalse(report["arm64_runtime_candidate"])
        self.assertEqual(report["invalid_elf_headers"], [entries[-1][0]])

    def test_missing_arm64_backend(self):
        self.write(self.mono("armeabi-v7a") +
                   [("lib/arm64-v8a/libunity.so", elf("arm64-v8a"))])
        report = audit.inspect(self.apk)
        self.assertFalse(report["arm64_runtime_candidate"])
        self.assertIn("arm64-mono-runtime", report["missing_arm64_runtime_components"])

    def test_missing_manifest(self):
        self.write([("other.txt", b"fixture")])
        with self.assertRaises(ValueError):
            audit.inspect(self.apk)

    def test_duplicate_names(self):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            self.write([("AndroidManifest.xml", b"a"), ("AndroidManifest.xml", b"b")])
        with self.assertRaises(ValueError):
            audit.inspect(self.apk)

    def test_unknown_runtime(self):
        self.write([("AndroidManifest.xml", b"fixture")])
        self.assertFalse(audit.inspect(self.apk)["arm64_runtime_candidate"])


if __name__ == "__main__":
    unittest.main()

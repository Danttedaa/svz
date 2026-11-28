#!/usr/bin/env python3
"""Read-only inventory of a locally supplied APK for SvZ2 route selection.

No extraction, execution, downloads, uploads or modifications to the input.
This is structural evidence, not signature, package identity or device acceptance.
"""
import argparse
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path

LIB = re.compile(r"lib/([^/]+)/([^/]+\.so)$")
# ELF class and e_machine for Android's four common ABIs.
ELF = {"arm64-v8a": (2, 183), "armeabi-v7a": (1, 40),
       "x86": (1, 3), "x86_64": (2, 62)}


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def elf_matches(header, abi):
    if len(header) < 20 or header[:4] != b"\x7fELF" or header[5] != 1:
        return False
    return (header[4], int.from_bytes(header[18:20], "little")) == ELF.get(abi)


def inspect(path):
    path = Path(path)
    with zipfile.ZipFile(path) as archive:
        files = [i for i in archive.infolist() if not i.is_dir()]
        names = {i.filename for i in files}
        if len(files) != len(names):
            raise ValueError("duplicate ZIP file names")
        if "AndroidManifest.xml" not in names:
            raise ValueError("not a standalone APK: missing AndroidManifest.xml")
        libs = {}
        bad_elf = []
        for item in files:
            match = LIB.fullmatch(item.filename)
            if not match:
                continue
            abi, library = match.groups()
            libs.setdefault(abi, []).append(library)
            if abi in ELF:
                with archive.open(item) as f:
                    if not elf_matches(f.read(20), abi):
                        bad_elf.append(item.filename)
        managed = any(n.endswith("/Managed/Assembly-CSharp.dll") for n in names)
        unity = any("libunity.so" in v for v in libs.values())
        il2cpp = any("libil2cpp.so" in v for v in libs.values())
        metadata = any(n.endswith("/global-metadata.dat") for n in names)
        mono = any(any(x.startswith("libmono") for x in v) for v in libs.values())
        if unity and il2cpp and metadata and not managed:
            runtime = "unity-il2cpp-candidate"
        elif unity and mono and managed and not il2cpp:
            runtime = "unity-mono-candidate"
        else:
            runtime = "unknown-or-mixed"
        arm = set(libs.get("arm64-v8a", []))
        required = {"libunity.so"}
        if runtime == "unity-il2cpp-candidate":
            required.add("libil2cpp.so")
        elif runtime == "unity-mono-candidate" and not any(x.startswith("libmono") for x in arm):
            required.add("arm64-mono-runtime")
        missing = sorted(required - arm)
        arm_candidate = bool(arm) and not missing and not bad_elf and runtime != "unknown-or-mixed"
        return {
            "sha256": digest(path),
            "runtime_candidate": runtime,
            "managed_game_assembly": managed,
            "il2cpp_metadata": metadata,
            "native_libraries": {k: sorted(v) for k, v in sorted(libs.items())},
            "invalid_elf_headers": sorted(bad_elf),
            "missing_arm64_runtime_components": missing,
            "arm64_runtime_candidate": arm_candidate,
            "limitations": [
                "No manifest identity, version, signing or full ELF validation.",
                "No split APK, OBB, dependency or device compatibility validation.",
                "A candidate is not a playable or installable build."
            ]
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apk", type=Path)
    args = parser.parse_args()
    try:
        report = inspect(args.apk)
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        print(f"input audit refused: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

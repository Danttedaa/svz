#!/usr/bin/env python3
"""Inventory a local Unity project without modifying, importing or building it."""
import argparse
import json
import re
from pathlib import Path

PATTERNS = {
    "native_import": r'\bDllImport\s*\(\s*"([^"]+)"',
    "runtime_codegen": r'\b(?:Reflection\.Emit|DynamicMethod|AssemblyBuilder)\b',
    "android_java": r'\bAndroidJava(?:Object|Class|Proxy)\b',
    "network_api": r'\b(?:UnityWebRequest|WWW|HttpClient|WebRequest|Socket)\b',
    "mono_gc": r'\bmono_gc_\w+\b',
}
PLUGIN_EXTENSIONS = {".so", ".aar", ".jar", ".dll", ".a", ".bundle"}


def inspect(root):
    root = Path(root).resolve()
    settings = root / "ProjectSettings"
    version = (settings / "ProjectVersion.txt").read_text(encoding="utf-8-sig")
    player = (settings / "ProjectSettings.asset").read_text(encoding="utf-8-sig")
    scenes = (settings / "EditorBuildSettings.asset").read_text(encoding="utf-8-sig")
    assets = root / "Assets"
    if not assets.is_dir():
        raise ValueError("missing Assets directory")
    match = re.search(r'^m_EditorVersion:\s*(\S+)', version, re.M)
    if not match:
        raise ValueError("missing editor version")
    def scalar(name):
        m = re.search(r'^\s*' + re.escape(name) + r':[^\S\n]*([^\n]*)', player, re.M)
        return m.group(1).strip() if m else None
    enabled = re.findall(r'^\s*- enabled: 1\s*\n\s*path: (.+)$', scenes, re.M)
    hits = {key: [] for key in PATTERNS}
    plugins = []
    for path in sorted(assets.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if not path.resolve().is_relative_to(root):
            continue
        if path.suffix.lower() in PLUGIN_EXTENSIONS:
            plugins.append(relative)
        if path.suffix.lower() == ".cs":
            source = path.read_text(encoding="utf-8-sig", errors="replace")
            for key, pattern in PATTERNS.items():
                matches = re.findall(pattern, source)
                if matches:
                    hits[key].append({"path": relative, "matches": sorted(set(matches))})
    return {"editor_version": match.group(1),
            "android_architectures_raw": scalar("AndroidTargetArchitectures"),
            "android_min_sdk_raw": scalar("AndroidMinSdkVersion"),
            "android_target_sdk_raw": scalar("AndroidTargetSdkVersion"),
            "enabled_scenes": enabled,
            "missing_scenes": [s for s in enabled if not (root / s).is_file()],
            "plugin_files": plugins, "source_indicators": hits,
            "limitations": "Lexical inventory only; comments, inactive code and false positives possible. Not a compile or rights audit."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(inspect(args.project), indent=2, sort_keys=True))
    except (OSError, ValueError) as error:
        parser.exit(2, f"preflight failed: {error}\n")


if __name__ == "__main__":
    main()

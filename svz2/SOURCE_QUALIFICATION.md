# SvZ2 M0 — Candidate source qualification

## Remote evidence

Candidate: Decomp-And-Recomp/Samurai-Vs-Zombies-2
Reviewed revision: 209fd9eedf755e631193c265f1fe7fe439ca498e
https://github.com/Decomp-And-Recomp/Samurai-Vs-Zombies-2/tree/209fd9eedf755e631193c265f1fe7fe439ca498e

- ProjectVersion.txt: Unity 2017.4.40f1.
- ProjectSettings.asset: Android scriptingBackend 0 (Mono), raw AndroidTargetArchitectures 5, min SDK 22, target SDK 29, stripEngineCode enabled, ForceInternetPermission disabled. These are source settings, not final manifest or actual native ABI evidence.
- EditorBuildSettings.asset: 12 enabled scenes, starting with LoadingScreen, AllMenus, BundleBuildConfig; several day/night environments and Battlefield.
- Packages/manifest.json: standard Unity modules, including analytics and web request modules. Presence alone is not evidence that they execute.
- README documents desktop keyboard/mouse bindings. Android touch behavior is not established by this document.
- Source search identifies native imports in MemoryScanner (mono GC functions), Glu diagnostics, Flurry, Cocoa IAP and GameCenter. Whether these execute on Android is still unknown.
- A root LICENSE lookup returned 404. This does not establish redistribution permission. Obtain appropriate authorization before copying or building third-party game content. Never reuse the upstream signing key.

## Engineering decision

Prefer a bounded Unity migration proof before a Godot port: the candidate has
a serialized Unity project and scene graph. Preserve the built-in renderer
initially, avoid URP and gameplay changes, and use an isolated working copy.
Read each intervening LTS upgrade guide; aim for a supported Unity 6 version
with Android tools and ARM64 IL2CPP. The exact editor patch must be selected and
pinned on the build host. No successful migration has been demonstrated.

References:
- https://docs.unity3d.com/6000.0/Manual/upgrade-project.html
- https://docs.unity3d.com/6000.0/ScriptReference/PlayerSettings.Android-targetArchitectures.html
- https://docs.unity3d.com/2021.1/Manual/UpgradeGuides.html

### Next build-host steps

1. Obtain authorized local project input at the reviewed revision; inspect its
   provenance, third-party terms and native binaries before opening in Unity.
2. Run the preflight with Python 3.9+:
   python svz2/tools/unity_preflight.py /path/to/local/project
3. Review the report privately. Audit native libraries and plugin importer
   platform settings; separate platform-specific and unused SDK code from
   necessary gameplay dependencies. Review Mono-only imports, dynamic code
   generation, reflection/stripping and network access. No blanket stubbing.
4. Use a disposable working copy and staged editor upgrades with build logs.
   First preserve the desktop baseline if possible; then configure Android
   IL2CPP ARM64, distinct package io.github.danttedaa.svz2, test-only signing,
   and current compatible Android SDK/NDK. No production signing reuse.
5. Produce a local test APK only after permission/provenance checks; run
   input_audit.py, apksigner, manifest/ABI and 16 KiB compatibility checks.
   Prove an actual menu screenshot and touch navigation on a supported device
   before claiming M1. Never publish game binaries.

Fallback to the SvZ1 Godot bridge only if the Unity proof fails on concrete
blockers that cost more to resolve than extending the bridge.

## Implemented and verified

unity_preflight.py is a read-only lexical inventory of editor settings, enabled
scenes, native/plugin files, P/Invoke, Mono GC, dynamic code, Android Java and
network API indicators. It deliberately omits signing settings. The scan is not
a semantic compiler or a security audit. Run against authorized local projects
only; keep output private if it contains game-related file names.

Local synthetic tests: 5/5 passed, verified against GitHub blobs
2174de3f5a35ecbdc104a3e0c1867009e66a1c0f and
01bad581603e62e80e7003ebf3f9bb20948af8c0.
Command: python -m unittest discover -s svz2/tools -p test_unity_preflight.py -v

Earlier M0 APK fixture test results are recorded in README.md; rerun in hosted
CI to establish current independent evidence.

## Blockers

The current execution environment has no Unity editor and cannot resolve
github.com via git. Only selected remote files were reviewed using GitHub API.
The full project, APK, actual plugin inventory and device tests were not run.
No new repository, signing key, APK or changes to the SvZ1 pin were made.

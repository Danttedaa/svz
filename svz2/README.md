# SvZ2 Enhanced — M0 restoration kickoff

Status: input qualification started; no SvZ2 game build or runtime acceptance yet.
SvZ1 stays on its existing private build pin. This branch starts at
a72d11ef6f9c37e8a3f5b22270bd7fedd8dcb911, which includes RESTORATION_TOOLKIT.md.
SvZ2 files live under svz2/ until an independent repository is available.

## Objectives

- Android ARM64, no root or compatibility layer; separate package and saves.
- Offline single-player gameplay preserving original characters, levels,
  artwork, progression, upgrades, combat and controls.
- 120 FPS ceiling where the device supports it, measured 60 FPS fallback,
  and consistent simulation speed independent of render rate.
- Original-looking readable UI, audio settings, minimal tutorial interruptions;
  no more than one diagnostic hold gesture. No speculative graphics settings.
- Verify crowded battles, reward/save exactly-once behavior and safe updates.

## M0 — qualify the actual input

Candidate A: Decomp-And-Recomp/Samurai-Vs-Zombies-2
(https://github.com/Decomp-And-Recomp/Samurai-Vs-Zombies-2).
Its repository contains a Unity project and documents PC controls. The earlier
SvZ1 handoff records Unity 2017.4 and a 32-bit R-1.1 Android build; recheck
against the exact selected revision and input, not a moving release name.
Do not import third-party game content, bundled keystores or proprietary code
into this public repository. Review rights, dependencies, plugins and network
behavior before building. Use authorized local input only.

Run from repository root with Python 3:

    python -m unittest discover -s svz2/tests -v
    python svz2/tools/input_audit.py /path/to/authorized-svz2.apk

The inventory is read-only and records SHA-256, runtime indicators and ELF
class/machine for native libraries. Treat it as preliminary structural evidence,
not a verified signature or full compatibility verdict. Separately verify
manifest package/version, signer, original provenance, dependencies and any
required expansion data. Pin exact source commit and approved input hashes
privately; leave unspecified until obtained.

## Route selection (no commitment yet)

1. Evaluate building the existing Unity reconstruction in an Android ARM64
   compatible Unity version using IL2CPP; validate managed assembly compatibility,
   native plugins, serialization, shader compatibility and touch controls.
2. If that path fails a bounded proof of concept, evaluate the existing SvZ1
   Godot compatibility layer against the actual SvZ2 Unity API surface.
3. Choose based on demonstrated boot, playable battle, save/reload and expected
   maintenance burden. Do not copy SvZ1 exact IL signatures into SvZ2.
   Avoid a new engine rewrite until both reuse paths have been evaluated.

## Milestones

| Stage | Exit criterion |
|---|---|
| M0 input | Authorized source/input pinned; ABI/runtime/dependency audit; route selected |
| M1 native boot | Private ARM64 APK, manifest/signature checked, real visible main menu on emulator and phone |
| M2 playability | Actual battle, touch, heroes/allies, abilities, shop, upgrades, rewards and save/reload verified |
| M3 performance | Frame pacing/resume and fallback proven; reproducible crowded battle on target phone |
| M4 visual/UI | Original visual identity; readable UI, no clipping; audio controls and minimal tutorial |
| M5 acceptance | Offline permissions audited; same-key update retains save; full regression and release evidence |

Reuse SvZ1 policies and test procedures after compatibility review. Keep raw
game inputs, APKs, diagnostics and signing keys out of public GitHub. Do not
change SvZ1 build configuration or use its package/signing configuration for
SvZ2. A separate private build pipeline is required before producing game APKs.
A private repository does not by itself establish distribution rights.

## Handoff

Implemented: input_audit.py and synthetic unittest fixtures. Local Python
unittest run: 8/8 passed. Both local source files were verified byte-for-byte
against their GitHub blob IDs (88f65f030e05d78b605e007bf3f93cd11af39506 and
f917606e672112a27605ef93665ee2d3dc801979). This was not a hosted CI run.
Blocked: actual SvZ2 input, exact source revision and runtime build/phone
evidence. Next action: qualify candidate A. Never call M0 complete merely
because the audit tool exists.

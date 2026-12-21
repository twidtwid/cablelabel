# Changelog

Notable changes are listed newest first.

## 0.3.2 - 2026-12-20

- Added 39, 48, 60, and 70 mm wrap length presets to the web editor.
  The default remains 48 mm on 24 mm tape.
- Made more room for the label preview on small screens.
- Verified Pillow 13 output with PNG tests for repeated text, print dimensions,
  and blank tape margins across all four presets.
- Moved macOS checks and release builds to the macOS 15 runner.

## 0.3.1 - 2026-09-02

- Made macOS and Linux service upgrades rollback safely after failed health checks.
- Hardened release automation with least-privilege permissions, immutable actions,
  curated notes, and archive checksums.
- Added complete release-archive validation and collision-free packaged-app smoke tests.
- Added stable printer failure reasons for agent control flow and stricter JSON command parsing.
- Added anti-clickjacking response headers and hash-locked Python dependencies.
- Improved private reporting and bug-report metadata for public contributors.

## 0.3.0 — 2026-08-23

- Added a cross-platform `cablelabel` CLI for printer status, PNG previews,
  batch printing, and the local web server.
- Added stable JSON results and documented exit codes for agentic use.
- Added `~/.local/bin/cablelabel` during macOS and Linux installation.
- macOS upgrades retire the pre-release LaunchAgent before starting the current service.
- Release archives now include the persistent installer and required service files.
- Installers verify an app-specific health response; Linux upgrades roll back on failure.

## 0.2.0 — 2026-08-23

- Added native Linux bundles for x86_64 and arm64.
- Added persistent systemd user-service installation.
- Added the PT-D600 udev permission rule and headless startup mode.
- Added Linux build, smoke-test, and release coverage in GitHub Actions.

## 0.1.0 — 2026-08-23

- Added print-accurate wraparound previews for 24 mm Brother tape.
- Added consistent one-, two-, and three-line cable labels.
- Added direct USB printing through `ptouch-rs` for the Brother PT-D600.
- Added persistent macOS installation and optional tailnet-only access.

# Resume here

Read this first after an interruption. Updated 30 December 2026.

## What this is
A native macOS app (SwiftUI, AppKit, Metal, SQLite). The specification is `CODE-MASTERY-Master-Prompt.md`, final, 3.0 (kept private outside this repository).
This folder, `Shastra`, is the source folder on local branch `thread-mac`. `../LiveCompiler` is older work and is never changed (`Docs/Evidence/livecompiler-baseline.sha256`: 8/8 `OK`).

## Where it stopped
The 45-second Vajra launch film and its 15-second cut are in the local `Vajra Launch Film` folder beside `Shastra`. Open `Vajra-hero-1080p.mp4` for playback. Both cuts also have a 4K Dolby Vision master, and the short cut has an HD ProRes TV copy. The [film checks](Evidence/launch-film-1.txt) identify the files by checksum.

**Vajra** 3.0.0 is built, MIT-licensed, scrubbed of personal names (`ZERO_ROSH_HITS`), enhanced with a 5-step interactive first-time walkthrough (`Walkthrough.swift`), compiled with zero source warnings, packaged as `../Vajra-3.0.0.dmg` (`7.5M`, SHA-256 `ce75b514b3d48f8f3cc0afae3d1d9d72c3076724def1ad6fc591bdfb6ca31791`), and verified on this MacBook Air M3 (`Mac15,13`, 16 GiB RAM, macOS `27.3`, Swift `6.4.4`).
- `Scripts/dmg`: built `Vajra.app` and `Vajra-3.0.0.dmg`, `hdiutil verify` VALID, `arm64`, `codesign --verify --deep --strict` valid ([Evidence/dmg-3.txt](Evidence/dmg-3.txt)).
- `Scripts/smoke` from mounted `.dmg`: passed with SHA-256 OK ([Evidence/smoke-6.txt](Evidence/smoke-6.txt), `117.1 MiB`, `0.562 s` CPU).
- `Scripts/test`: `1446` passed, `0` failed, `24` skipped ([Evidence/acceptance-6.txt](Evidence/acceptance-6.txt)).
- `Scripts/journeys`: `9/9` passed in parallel including `A54-walkthrough` ([Evidence/journeys-6.txt](Evidence/journeys-6.txt)).
- `LiveCompiler` baseline checksums: `8/8 OK`.
- `Scripts/content`: `582` items verified, `0` errors, `0` warnings ([Evidence/content-1.txt](Evidence/content-1.txt)).
- Performance (5 release runs, all exit `0`, zero crashes): open median `0.366 s`, 2,000-line typing `p95 36.71–37.96 ms`, idle runs 2–5 `0.04%–0.15%` (run 1 `1.82%`), footprint `110.0–182.2 MiB` ([Evidence/perf-1.txt](Evidence/perf-1.txt)).
- Pictures: 13 real sample-data PNGs in [Pictures/](Pictures/).
- README: redesigned as a bold launch showcase with 8 original vector SVGs in [Assets/](Assets/), auto dark/light real screenshots, and verified metrics.
- Public repository: configured remote `vajra` pointing to `https://github.com/roshworldwide/Vajra.git` (keeping `origin` on `Shastra`).
- Stray LSP/debugger processes: `none`.

## Do this next
1. **Before publishing publicly:**
   - Sign with an Apple **Developer ID Application** certificate (`--options runtime --timestamp`), switch `CFBundleIdentifier` from `local.codemastery.app` to a reverse-DNS ID you own, notarize with `xcrun notarytool`, and staple both `Vajra.app` and `Vajra-3.0.0.dmg`.
   - Test on a second clean Mac (note: binary is Apple Silicon `arm64` only, macOS `15.0+`).
2. **Local install (owner approval):** run `Scripts/rebuild-and-open` to install `../Vajra.app` and check history, notes, tabs, and settings.
3. **Optional owner steps:** `DevToolsSecurity -enable` for the C++ debugger check in `SERV`, optional compilers/LSPs (`rust-analyzer`, `cmake`, `pyright-langserver`), 10-minute manual VoiceOver walkthrough, 5-minute beginner tryout (`A15`), and Wi-Fi-off launch test.

## Last notable fixes
- Fixed a crash in `EditorController.replaceAll` (`CodeEditor.swift`) where `while undo.groupingLevel > 0 { undo.endUndoGrouping() }` closed AppKit's open undo group. Replaced with a balanced undo group.
- Fixed an over-release in `Studio.onBattery` (`Studio.swift`) calling `takeRetainedValue()` instead of `takeUnretainedValue()` on `IOPSGetProvidingPowerSourceType`.
- Improved 2,000-line typing `p95` from `~56.3 ms` to `36.71–37.96 ms` by making `rescan` incremental (`CodeEditor.swift`) and replacing the full-file regex in `Highlighter.completions` (`Highlighter.swift`) with a direct UTF-8 byte scan.
- Completed Phase 6 items: Test Lab JSON import/export, detached tab windows, larger UI text outside the code editor (`100%`–`145%`), Increase Contrast colors, editor help (`references`, `signatureHelp`, `codeActions`, `rename` preview), low-memory pause for Live, `InputLoader` file validation, and standalone `pytest` fallback.

## Drive the real app without touching real data

    .build/bundle/Code\ Mastery.app/Contents/MacOS/CodeMastery --profile-root /tmp/x --script steps.txt

## Reminder
Never push, publish, upload or share anything without a clear yes. Do not touch `LiveCompiler`, `Workspace`, `Previous Builds`, `Shastra before Thread`, or `~/Library/Application Support/CodeMastery`.

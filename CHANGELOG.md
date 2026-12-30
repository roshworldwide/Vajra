# Changes

## 3.0.0, Vajra (Thread interface) — Mac verification, packaging, and Phase 6/7 updates, 29 December 2026

Named **Vajra**, built, tested, pictured, measured, and packaged as `Vajra-3.0.0.dmg` (`7.5M`, Apple Silicon `arm64`, ad-hoc signed) on a MacBook Air M3 (`Mac15,13`, 16 GiB RAM, macOS `27.3`, Swift `6.4.4`). `1446` passed, `0` failed, `24` skipped ([Docs/Evidence/acceptance-5.txt](Docs/Evidence/acceptance-5.txt)); smoke test passed directly from the mounted `.dmg` ([Docs/Evidence/smoke-4.txt](Docs/Evidence/smoke-4.txt)). See [Docs/Status.md](Docs/Status.md) and [Docs/TestMatrix.md](Docs/TestMatrix.md).

### New
- **Public launch readiness (30 Dec 2026):** added **MIT License** (`LICENSE`, updated `LICENSES.md`), removed personal names from app templates, authoring guide, and test fixtures, added a **5-step interactive first-time walkthrough** (`Walkthrough.swift`, replayable from Help, Commands, and Settings, verified via `A54-walkthrough`), migrated `LessonView` from deprecated `NSSpeechSynthesizer` to `AVSpeechSynthesizer`, and cleared the remaining `SystemTests.swift:99` compiler warning (`0` source warnings). Repackaged `Vajra-3.0.0.dmg` (SHA-256 `ce75b514b3d48f8f3cc0afae3d1d9d72c3076724def1ad6fc591bdfb6ca31791`), verified `1446/0/24` tests, `9/9` window journeys, and mounted DMG smoke check.
- **Vajra branding and `.dmg` packaging:** renamed the app bundle, executable, window title, notifications, calendar export, print sheet, backup volume, diagnostic report, and test-file error message to **Vajra**. Added `Scripts/dmg` to build and verify `Vajra-3.0.0.dmg` (with an `Applications` symlink, `Read Me.txt`, and SHA-256 file). Public Gatekeeper-free distribution still requires a Developer ID Application certificate, notarization, and a reverse-DNS bundle identifier.
- **Threads.** After a run, each result sits beside the code, level with the line that made it and joined to it by a fine line. While you play a run back, the value that just changed is shown large, with one sentence about it. A mistake is tied to its line in the same way.
- **Time strip.** The run is drawn as one amber line. Drag it, or use ⌥⌘← and ⌥⌘→, to go back and forward.
- **Slim side panel.** It shows icons while you code, and names when the pointer is over it.
- **Settings:** Tie results to their lines, the slim side panel, brighter code colours, and interface text size outside the code editor (`100%`, `115%`, `130%`, `145%`).
- **Increase Contrast colors:** dedicated high-contrast light and dark palettes in `Theme.swift` (checked programmatically with 0 contrast failures).
- **Test Lab import and export:** save and load test cases as versioned JSON with size and validity checks.
- **Detached program windows:** move any playground tab into its own window, run or save from there, put it back, and restore it on reopen.
- **More editor help:** find all uses, parameter hints, suggested fixes, and rename symbol with diff preview and single undo (verified with `clangd`).
- **File input validation:** "Load a file…" refuses directories, binary data, invalid UTF-8, and files over 512 KB.
- **Low-memory pause:** Live pauses automatically when macOS signals memory pressure and resumes when memory returns to normal.
- **More project folders:** CMake, Maven, Gradle, .NET, and pytest for Python (with fallback to standalone Homebrew `pytest`). Downloads stay off.
- **Checks and evidence:** `THREAD`, `PROJ`, `SERV`, `A53-thread`, rebuilt content (`582` verified, `0` errors), 13 real screenshots in `Docs/Pictures/`, and 5-run performance measurements in `Docs/Evidence/perf-1.txt`.

### Fixed
- Fixed a crash after programmatic text replacement (`EditorController.replaceAll` closed AppKit-owned undo groups). Replaced with a balanced undo group and verified single-step undo.
- Fixed an over-release in `Studio.onBattery` (`IOPSGetProvidingPowerSourceType` follows Core Foundation's Get rule and must use `takeUnretainedValue()`).
- Cut 2,000-line typing latency from `p95 ~56.3 ms` down to `36.71–37.96 ms` by making syntax line-offset rescans incremental and replacing the full-file regex in word completion with a direct UTF-8 byte scan.
- Fixed `clangd` definition/reference/rename URI mismatch when `/var` resolves to `/private/var`.
- Detected rustup's `rust-analyzer` stub cleanly and explained how to add the component.
- Fixed a blank editor after shrinking the window to `760×500`, Output footer wrapping at narrow width, light-mode Settings picker text color, and narrow-width tab clipping at larger text scales.
- Fixed stale `A33-advanced-workflow` journey script and Stage Manager thumbnail capture in `SelfCheck.shot`.
- Confirmed Java recordings pass 8×8 across three separate test runs (`acceptance-2`, `acceptance-3`, `acceptance-4`).
- Confirmed C, C++, and Objective-C memory checks pass (`SNIP`).
- Cleared warnings in changed Thread files (`StudioView.swift`, `Visualizer.swift`, `StepTests.swift`).

### Not changed
- The learning record keeps its layout (version 3).
- `LiveCompiler` was not touched (all 8 baseline checksums match).
- Not installed to `Code Mastery.app` yet — waiting for the owner's yes.

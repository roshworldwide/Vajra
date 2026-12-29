# Changed files

Differences on the local `thread-mac` branch from the imported Thread package (`0748dbd`) through 29 December 2026, plus the original Thread package notes below. `LiveCompiler`, `Database.swift`, `Profile.swift`, `Info.plist`, and `VERSION` were not changed.

## Added for Vajra packaging

| File | What changed |
|---|---|
| `Scripts/dmg` | New script that packages `Vajra.app`, an `Applications` symlink, and `Read Me.txt` into a compressed, verified `Vajra-3.0.0.dmg` plus `.sha256` |
| `Resources/Info.plist` | Set `CFBundleName`, `CFBundleDisplayName`, and `CFBundleExecutable` to `Vajra`; updated copyright text (`CFBundleIdentifier` stays `local.codemastery.app` for compatibility until Developer ID signing) |
| `Scripts/common.sh`, `Scripts/bundle`, `Scripts/install`, `Scripts/journeys`, `Scripts/doctor` | Built and referenced `Vajra.app` and `Contents/MacOS/Vajra` |
| `Sources/CodeMastery/App.swift`, `BenchView.swift`, `PlanView.swift`, `SettingsView.swift`, `Sources/MasteryCore/Planner.swift`, `TestLab.swift` | Renamed user-visible strings from `Code Mastery` to `Vajra` (`~/Library/Application Support/CodeMastery` unchanged) |
| `Docs/Evidence/` | Added `dmg-1.txt`, `smoke-4.txt`, `acceptance-5.txt`, `journeys-4.txt`, `journeys-4-a52.txt` |

## Added on this Mac (Phases 2–7)

| File | What changed |
|---|---|
| `Sources/CodeMastery/CodeEditor.swift` | Handed off `EditorSlot` properly when shrinking to narrow layout; replaced unsafe `endUndoGrouping` loop in `replaceAll` with a balanced undo group; made `rescan` incremental (avoiding full-file copies and duplicate scan on `replaceAll`) |
| `Sources/MasteryCore/Highlighter.swift` | Replaced full-file regex in `completions` with an equivalent UTF-8 byte scan |
| `Sources/CodeMastery/Studio.swift` | Added low-memory pressure monitor (`memorySource` / `setLowMemory`); added detached-tab `runDoc`/`saveDoc`; added `findReferences`, `showSignature`, `loadFixes`, `applyFix`, `prepareRename`, `applyRename`; fixed `onBattery` `takeUnretainedValue()` on `IOPSGetProvidingPowerSourceType` |
| `Sources/CodeMastery/StudioView.swift` | Made `StudioSplit.side` `nonisolated`; added editor-help menu items, rename-symbol alert, and "Move tab to its own window" menu/context menu items |
| `Sources/CodeMastery/Lens.swift` | Fixed narrow Output footer wrapping with `ViewThatFits`; added `ViewThatFits` overflow for tabs (`uiScale`) and Test Lab `Import…`/`Export…`; added `InputLoader` validation message; added editor-help panels (uses, parameter hints, suggested fixes, rename diff preview) |
| `Sources/CodeMastery/Theme.swift` | Added `TypeScale` for UI text scaling outside the code editor; added `hcLight`/`hcDark` Increase Contrast palettes |
| `Sources/CodeMastery/Model.swift` | Called `NSApp.appearance` in `applyAppearance()` (fixes light-mode Settings pickers); added `uiScale` (backward-compatible decode) and detached tab window state |
| `Sources/CodeMastery/SettingsView.swift` | Added interface text size picker (`100%`, `115%`, `130%`, `145%`) |
| `Sources/CodeMastery/Shell.swift` | Restored detached tab windows on reopen |
| `Sources/CodeMastery/App.swift` | Added `WindowGroup("Program")` / `DetachedDocView`, editor-help menu commands, `uiscale`/`detach` check steps, and offscreen fallback in `SelfCheck.shot` when Stage Manager shrinks window-server captures |
| `Sources/CodeMastery/Today.swift` | Nudged star-map mask range to `0.40..0.64` |
| `Sources/CodeMastery/Visualizer.swift` | Avoided implicit strong capture warning (`[weak self]`) |
| `Sources/CodeMastery/Library.swift` | Passed standalone `pytest` fallback to `ProjectPlan` |
| `Sources/MasteryCore/Services.swift` | Normalized symlink URIs (`/var` vs `/private/var`) for `clangd`; detected rustup `rust-analyzer` proxy stub; added `references`, `signatureHelp`, `codeActions`, `renameEdits`, and `applyEdits` |
| `Sources/MasteryCore/TestLab.swift` | Added `TestCaseIO` (versioned JSON import/export, 2 MB cap, atomic save, validation) and `InputLoader` (512 KB cap, rejects directories/binary/invalid UTF-8) |
| `Sources/MasteryCore/Runner.swift` | Added `LivePauseState` helper for low-memory pause |
| `Sources/MasteryCore/LanguageHealth.swift` | Supported standalone Homebrew `pytest` fallback |
| `Sources/acceptance/StepTests.swift` | Cleared redundant `?? ""` warnings |
| `Sources/acceptance/CoreTests.swift` | Added tests for `InputLoader` validation and `LivePauseState` |
| `Sources/acceptance/SystemTests.swift` | Added tests for `TestCaseIO` import/export |
| `Sources/acceptance/ProjectTests.swift` | Added `pytest` check and honest skips for absent tools/caches |
| `Sources/acceptance/ServiceTests.swift` | Added `clangd` uses/signatures/fixes/rename checks and honest `rust-analyzer` stub skip |
| `Tests/journeys/A33-advanced-workflow.txt` | Added missing `finish` before Arena and matched actual `ProofView` heading |
| `Resources/content/` (16 files) | Rebuilt cleanly by `Scripts/content` (`582` verified, `0` errors; updated `ref_seconds`, version hash, and `B12-E24` randomized valid sum-free subset) |
| `Docs/Pictures/` (13 PNGs) | Real sample-data screenshots from this Mac |
| `Docs/Evidence/` | Added `acceptance-2.txt`, `acceptance-3.txt`, `acceptance-4.txt`, `content-1.txt`, `journeys-1.txt`, `journeys-2.txt`, `journeys-3.txt`, `smoke-1.txt`, `smoke-2.txt`, `smoke-3.txt`, `perf-1.txt` |
| `Docs/*.md`, `CHANGELOG.md` | Updated with real Mac results, open gaps, and fixes |

## Original Thread package changes (from `0748dbd`)

New: `Sources/MasteryCore/Thread.swift`, `Sources/CodeMastery/ThreadView.swift`, `Sources/acceptance/ThreadTests.swift`, `Sources/acceptance/ProjectTests.swift`, `Sources/acceptance/ServiceTests.swift`, `Tests/journeys/A53-thread.txt`, `Docs/Architecture.md`, `Docs/DataAndRecovery.md`, `Docs/Decisions.md`, `Docs/LanguageSupport.md`, `Docs/Requirements.md`, `Docs/TestMatrix.md`, `Docs/ChangedFiles.md`, `Docs/Evidence/acceptance-pc.txt`, `CHANGELOG.md`, `LICENSES.md`.

Modified in the Thread package: `StudioView`, `Lens`, `Studio`, `CodeEditor`, `Shell`, `Model`, `SettingsView`, `Theme`, `Wire`, `Sky`, `Today`, `Visualizer`, `Markdown`, `App`, `BenchView`, `DesignStudio`, `Learn`, `NotebookView`, `VisualLabView`, `VisualizerView`, `Tools/icon.swift`, `Services`, `LanguageHealth`, `Recorder`, `StepTests`, `main.swift`, `README.md`, `Docs/Status.md`, `Docs/Resume.md`.

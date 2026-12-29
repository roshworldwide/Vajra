# Resume here

Read this first after an interruption. Updated 29 December 2026.

## What this is
A native macOS app (SwiftUI, AppKit, Metal, SQLite). The specification is `CODE-MASTERY-Master-Prompt.md`, final, 3.0 (kept private outside this repository).
This folder, `Shastra`, is the source folder on local branch `thread-mac`. `../LiveCompiler` is older work and is never changed (`Docs/Evidence/livecompiler-baseline.sha256`: 8/8 `OK`).

## Where it stopped
Phases 0–4, Phase 6, and automated Phase 7 are done on this MacBook Air M3 (`Mac15,13`, 16 GiB RAM, macOS `27.3`, Swift `6.4.4`).
- `Scripts/content`: `582` items verified, `0` errors, `0` warnings ([Evidence/content-1.txt](Evidence/content-1.txt)).
- `Scripts/test`: `1446` passed, `0` failed, `24` skipped ([Evidence/acceptance-4.txt](Evidence/acceptance-4.txt)).
- `Scripts/bundle`: built `.build/bundle/Code Mastery.app` (`20M`).
- `Scripts/smoke`: passed on the bundle ([Evidence/smoke-3.txt](Evidence/smoke-3.txt), `117.7 MiB`, `0.532 s` CPU).
- `Scripts/journeys`: all 8 passed ([Evidence/journeys-3.txt](Evidence/journeys-3.txt), `78` ok, `0` failed).
- Performance (5 release runs, all exit `0`, zero crashes): open median `0.366 s`, 2,000-line typing `p95 36.71–37.96 ms`, idle runs 2–5 `0.04%–0.15%` (run 1 `1.82%`), footprint `110.0–182.2 MiB` ([Evidence/perf-1.txt](Evidence/perf-1.txt)).
- Pictures: 13 real sample-data PNGs in [Pictures/](Pictures/).
- Stray LSP/debugger processes: `none`.

## Do this next
1. **Owner approval for first install:** after reviewing the real pictures and results, ask the owner before running:

       Scripts/rebuild-and-open

   That copies `.build/bundle/Code Mastery.app` to `../Code Mastery.app` and opens it. Then check history, notes, tabs, and settings.
2. **Optional owner steps:**
   - Run `DevToolsSecurity -enable` (needs password) if they want the C++ debugger check in `Scripts/test SERV`.
   - Install `rustup component add rust-analyzer`, `brew install cmake`, `pyright-langserver`, or extra languages if desired.
   - Run a 10-minute manual VoiceOver walkthrough, a 5-minute beginner tryout (`A15`), and a Wi-Fi-off launch test.

## Last notable fixes
- Fixed a crash in `EditorController.replaceAll` (`CodeEditor.swift`) where `while undo.groupingLevel > 0 { undo.endUndoGrouping() }` closed AppKit's open undo group. Replaced with a balanced undo group.
- Fixed an over-release in `Studio.onBattery` (`Studio.swift`) calling `takeRetainedValue()` instead of `takeUnretainedValue()` on `IOPSGetProvidingPowerSourceType`.
- Improved 2,000-line typing `p95` from `~56.3 ms` to `36.71–37.96 ms` by making `rescan` incremental (`CodeEditor.swift`) and replacing the full-file regex in `Highlighter.completions` (`Highlighter.swift`) with a direct UTF-8 byte scan.
- Completed Phase 6 items: Test Lab JSON import/export, detached tab windows, larger UI text outside the code editor (`100%`–`145%`), Increase Contrast colors, editor help (`references`, `signatureHelp`, `codeActions`, `rename` preview), low-memory pause for Live, `InputLoader` file validation, and standalone `pytest` fallback.

## Drive the real app without touching real data

    .build/bundle/Code\ Mastery.app/Contents/MacOS/CodeMastery --profile-root /tmp/x --script steps.txt

## Reminder
Never push, publish, upload or share anything without a clear yes. Do not touch `LiveCompiler`, `Workspace`, `Previous Builds`, `Shastra before Thread`, or `~/Library/Application Support/CodeMastery`.

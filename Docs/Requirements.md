# Requirements

This list follows the sections of `CODE-MASTERY-Master-Prompt.md`, the final 3.0 specification. There is no overall percentage, on purpose.

**Status labels**
- **tested on this Mac**: automated check or real screenshot confirmed on this MacBook Air M3 on 29 December 2026 (`acceptance-4.txt`, `journeys-3.txt`, `smoke-3.txt`, `content-1.txt`, `perf-1.txt`).
- **built but not tested**: implemented in source, not yet exercised end-to-end by an automated check on this Mac.
- **a tool is missing**: skipped because an optional language, language server, build tool, or offline cache is not present on this Mac.
- **not supported**: intentionally omitted or not implemented in this version.
- **not finished**: needs an owner action (install, Developer Mode, Wi-Fi-off test, VoiceOver walkthrough, or beginner tryout).

Results for each group are in [TestMatrix.md](TestMatrix.md).

## The app and its safety

| ID | What | Where in the source | Status | Check | Still open |
|---|---|---|---|---|---|
| R01 | First five minutes: a small program, change it, break it, fix it | `StudioView`, `Today` | tested on this Mac | Journey `A16` (`10/0`) | Real beginner tryout pending |
| R02a | Existing work stays untouched | `Workspace` in `Profile.swift`, `Scripts/install` | tested on this Mac | `A07`, `livecompiler-baseline.sha256` (8/8 OK) | Recheck hashes after first install |
| R02b | Trust before anything from outside runs | `Runner`, `ProjectPlan` | tested on this Mac | `A07`, `PROJ` | |
| R04 | Native app: SwiftUI, AppKit, Metal. No web editor | `Sources/CodeMastery` | tested on this Mac | `Scripts/bundle`, `smoke-3.txt` | First install awaits owner's yes |
| R05a | Sidebar, palette, shortcuts that can be changed, Learn, Practice, Exam and Project modes | `Shell`, `SettingsView` | tested on this Mac | Journeys `A10`, `A15` | |
| R05b | Editor: numbers, folding, guides, pairs, find and replace, several cursors, snippets, detached tab window | `CodeEditor`, `App.swift`, `StudioView`, `Shell` | tested on this Mac | `SNIP`, `detached-window.png`, undo check | No minimap, by choice. Fixed undo-group crash in `replaceAll` and 2,000-line typing speed |
| R05c | Editor help from language servers: completion, hover, definition, uses, parameter hints, suggested fixes, rename preview | `Services`, `Studio`, `Lens` | tested on this Mac (`clangd`); a tool is missing (`rust-analyzer`, `pyright-langserver`) | `SERV` (`13` `clangd` checks passed) | `rust-analyzer` component and `pyright-langserver` absent on this Mac |
| R05d | VoiceOver names, keyboard use, Reduce Motion, Increase Contrast colors, larger text outside editor | all screens, `Theme`, `Lens`, `SettingsView` | tested on this Mac (automated + WCAG); not finished (manual VoiceOver) | `audit` in journeys, WCAG script (`0` failures), `larger-text-narrow.png` | 10-minute manual VoiceOver walkthrough pending |
| R05e | The Thread interface | `Thread`, `ThreadView`, `Wire` | tested on this Mac | `THREAD`, journey `A53` (`17/0`), `Pictures/` | |
| R06 | 33 languages that run, 6 file formats, and your own; project folders | `Languages`, `LanguageHealth` | tested on this Mac (16 languages, `unittest`, `pytest`); a tool is missing (17 languages, `cmake`, `dotnet`, offline `mvn`/`gradle`) | `A13`, `PROJ` | [LanguageSupport.md](LanguageSupport.md) |
| R07a | Live runs, stop, limits, no late answers, low-memory pause | `Studio`, `Runner`, `ProcessSupervisor`, `cmguard` | tested on this Mac | `A03`–`A06` | Also fixed `Studio.onBattery` over-release on `IOPSGetProvidingPowerSourceType` |
| R07b | Input typed, prepared, file-loaded with validation, or interactive | `Studio`, `Lens`, `TestLab` (`InputLoader`) | tested on this Mac | `A03`, `A06` | |

## Learning

| ID | What | Where in the source | Status | Check | Still open |
|---|---|---|---|---|---|
| R08a | Lesson cycle with a prediction first and hints in steps | `LessonView`, `Problems` | tested on this Mac | Journeys `A16`, `A35` | |
| R08b | Reviews after 1, 3, 7, 14 and 30 days | `Learning` | tested on this Mac | `A10`, `A18`, `A19`, `A37` | |
| R08c | Honest measurement of progress | `Learning`, `ProgressScreen` | tested on this Mac | `A30`, `A50` | Real learning gains need weeks of real use |
| R09 | 14 bands and 12 strands | `Content`, `Resources/content` | tested on this Mac | `A13`, `A17`, `A34`, `content-1.txt` | `162` lessons, `338` exercises, `72` labs, `10` projects (`582` verified, `0` errors) |
| R10 | The model lesson, "first total that reaches a goal" | `Content/bands` | tested on this Mac | `A03`, `A13` | |
| R11a | Test Lab, stress tests, smallest failing case, JSON import/export | `TestLab`, `Lens` | tested on this Mac | `A08` | |
| R11b | Real recordings, forward and back | `Trace`, `Recorder`, `Instrumenter`, `Visualizer` | tested on this Mac | `A09`, `STEP` (Java 8×8 passed on 3 runs), `STEP2`, `VIS` | `A52-visualizer` flaked once under parallel load in Phase 4; passed standalone, `journeys-2`, `journeys-3` |
| R11c | Debugger | `Services` | a tool is missing / OS setting off (`Developer Mode` disabled) | `SERV` (skipped honestly) | Owner must run `DevToolsSecurity -enable` to enable C++ debugger check |
| R11d | Visual Lab (23 demonstrations) | `Visual`, `Walks`, `VisualLabView` | tested on this Mac | `VIS`, `visualizer-dark.png`, `perf-1.txt` | |
| R12a | Notebook, mistakes, recall cards, search | `NotebookView`, `Profile` | tested on this Mac (core); not supported (rendered math) | `A11`, `A29` | No LaTeX/math rendering in Notebook |
| R12b | Tutor that works offline | `Library` (`AskView`), `Diagnostics` | tested on this Mac | `A29`, `A32` | No local language model, by choice |
| R13 | Record, backup, restore, upgrade, force-quit recovery | `Database`, `Profile` | tested on this Mac | `A11`, `A31`, `A41`, `A51`, `kill -9` recovery check | Network-off launch (Wi-Fi off) needs owner |
| R13b | Speed and memory targets | `measure` in `App.swift`, `CodeEditor`, `Highlighter` | tested on this Mac | [Evidence/perf-1.txt](Evidence/perf-1.txt) | Run 1 idle `1.82%` before settling; runs 2–5 `0.04%–0.15%`. All targets met |
| R15 | 10× Learning Engine: next step, diagnosis, exposure, "what would break this" | `Learning`, `Planner`, `Problems` | tested on this Mac | `A18`–`A23`, `A36`, `PLAN` | |
| R16 | Contests, team rehearsal, own rating file, writing problems | `Contest`, `Arena`, `Studios` | tested on this Mac | `A24`–`A28`, journey `A48` (`6/0`) | |
| R17 | Everyday tools: reference shelf, compare, guest, weekly plan | `Library`, `PlanView`, `SettingsView` | tested on this Mac | `A31`, `PLAN` | |

## Engineering

| ID | What | Where in the source | Status | Check | Still open |
|---|---|---|---|---|---|
| R19 | Labs and capstones in unfamiliar code | `LabBench`, `BenchView` | tested on this Mac | `A38`, `A39`, `A45` | |
| R20a | Design studio, incidents, queues, rollouts | `Engineering`, `DesignStudio` | tested on this Mac | `A40`, `A42`–`A44` | |
| R20b | Interview room and review of a patch | `Studios` | tested on this Mac | `A49` | |
| R21 | From contest ideas to useful products, and back | `Engineering`, `DesignStudio` (`BridgeView`) | tested on this Mac | `A47` | |
| R22 | Scoring with evidence, and fair comparison | `Engineering`, `ProgressScreen` | tested on this Mac | `A46`, `A50` | |

## Delivery

| ID | What | Where in the source | Status | Still open |
|---|---|---|---|---|
| R14a | Scripts to check, build, test, install and clean | `Scripts` | tested on this Mac (`doctor`, `build`, `test`, `bundle`, `content`, `smoke`, `journeys`) | `rebuild-and-open` waits for owner's yes |
| R14b | Documents | `README.md`, `Docs` | tested on this Mac (updated 29 Dec 2026) | |
| R14c | Pictures of the real app | `Docs/Pictures` (13 PNGs) | tested on this Mac | Offscreen `Today` capture omits SwiftUI `.mask(...)` on Metal view |
| R14d | A walk-through with a real beginner (`A15`) | | not finished | Needs a person |
| R23 | Final report | `Docs/Status.md`, `Docs/TestMatrix.md` | tested on this Mac (updated 29 Dec 2026) | |

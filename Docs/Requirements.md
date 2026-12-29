# Requirements

This list follows the sections of `CODE-MASTERY-Master-Prompt.md`, the final 3.0 specification. There is no overall percentage, on purpose. One number would hide what is missing.

**Status words**
- **Mac-tested**: an automated check passed on the Mac. The proof is [Evidence/acceptance-1.txt](Evidence/acceptance-1.txt), saved before the Thread interface was added.
- **PC-tested**: an automated check passed on a Windows PC on 29 December 2026, with the current source. This covers the engine, never a window.
- **Built, not proven**: the code is there, and no saved result proves it.
- **Partly built** and **Not built**: the last column says what is missing.

Results for each group are in [TestMatrix.md](TestMatrix.md).

## The app and its safety

| ID | What | Where in the source | Status | Check | Still open |
|---|---|---|---|---|---|
| R01 | First five minutes: a small program, change it, break it, fix it | `StudioView`, `Today` | Built, not proven | Journey A16 | Run it with the new interface |
| R02a | Existing work stays untouched | `Workspace` in `Profile.swift`, `Scripts/install` | Mac-tested | A07, `Evidence/livecompiler-baseline.sha256` | Compare the hashes once more after installing |
| R02b | Trust before anything from outside runs | `Runner`, `ProjectPlan` | Mac-tested | A07 | |
| R04 | Native app: SwiftUI, AppKit, Metal. No web editor | `Sources/CodeMastery` | Built, not proven | `Scripts/bundle`, `Scripts/smoke` | **The current source has not been compiled on a Mac** |
| R05a | Sidebar, palette, shortcuts that can be changed, Learn, Practice, Exam and Project modes | `Shell`, `SettingsView` | Built, not proven | Journeys A10, A15 | |
| R05b | Editor: numbers, folding, guides, pairs, find and replace, several cursors, snippets | `CodeEditor` | Built, not proven | SNIP, which is not in the saved Mac result | No minimap, by choice. A tab cannot move into its own window |
| R05c | Editor help from language servers | `Services` | Partly built. What is there is PC-tested with clangd | SERV (new) | Completion, explanations and definitions only. No list of uses, parameter hints, suggested fixes or rename |
| R05d | VoiceOver names, keyboard use, Reduce Motion | all screens, `Theme` | Partly built | `audit` in journeys | No special colours for Increase Contrast. Only code text can be made larger. Nobody has tried it by hand with VoiceOver |
| R05e | The Thread interface | `Thread`, `ThreadView`, `Wire` | Engine PC-tested. Window built, not proven | THREAD, journey A53 | Open it on the Mac |
| R06 | 33 languages that run, 6 file formats, and your own | `Languages`, `LanguageHealth` | Mac-tested for the 15 with tools there | A13, PROJ | [LanguageSupport.md](LanguageSupport.md) |
| R07a | Live runs, stop, limits, no late answers | `Studio`, `Runner`, `ProcessSupervisor`, `cmguard` | Mac-tested | A03 to A06 | Live slows down with Save energy, pauses when the Mac is hot, and can pause on battery (Settings, off at first). It does not watch memory pressure |
| R07b | Input typed, prepared or interactive | `Studio`, `Lens` | Mac-tested | A03, A06 | No check covers the **Load a file…** button |

## Learning

| ID | What | Where in the source | Status | Check | Still open |
|---|---|---|---|---|---|
| R08a | Lesson cycle with a prediction first and hints in steps | `LessonView`, `Problems` | Built, not proven | Journeys A16, A35 | |
| R08b | Reviews after 1, 3, 7, 14 and 30 days | `Learning` | PC-tested, Mac-tested | A10, A18, A19, A37 | |
| R08c | Honest measurement of progress | `Learning`, `ProgressScreen` | PC-tested, Mac-tested | A30, A50 | Real learning gains need weeks of real use |
| R09 | 14 bands and 12 strands | `Content`, `Resources/content` | Mac-tested. On the PC A17 and A34 passed, and A13 in part | A13, A17, A34 | 162 lessons, 338 exercises, 72 labs, 10 projects |
| R10 | The model lesson, "first total that reaches a goal" | `Content/bands` | Mac-tested | A03, A13 | |
| R11a | Test Lab, stress tests, smallest failing case | `TestLab` | Mac-tested | A08 | Cases cannot be imported or exported as a file |
| R11b | Real recordings, forward and back | `Trace`, `Recorder`, `Instrumenter`, `Visualizer` | Mac-tested, except Java | A09, STEP, STEP2, VIS | Four Java failures in the saved result. Addressed in the source, not confirmed |
| R11c | Debugger | `Services` | Built, not proven | SERV (new) | C, C++, Rust and Swift. The check covers C++. It is skipped while the Mac's Developer Mode is off |
| R11d | Visual Lab | `Visual`, `Walks`, `VisualLabView` | PC-tested, Mac-tested | VIS | |
| R12a | Notebook, mistakes, recall cards, search | `NotebookView`, `Profile` | Mac-tested in part | A11, A29 | |
| R12b | Tutor that works offline | `Library` (`AskView`), `Diagnostics` | Mac-tested | A29, A32 | No local language model, by choice |
| R13 | Record, backup, restore, upgrade | `Database`, `Profile` | Mac-tested. On the PC only A51 passed in full | A11, A31, A41, A51 | [DataAndRecovery.md](DataAndRecovery.md) |
| R13b | Speed and memory targets | `measure` in `App.swift` | Built, not proven | `measure` step in a script | No saved measurements |
| R15 | 10× Learning Engine: next step, diagnosis, exposure, "what would break this" | `Learning`, `Planner`, `Problems` | Mac-tested | A18 to A23, A36, PLAN | |
| R16 | Contests, team rehearsal, own rating file, writing problems | `Contest`, `Arena`, `Studios` | PC-tested, Mac-tested | A24 to A28, journey A48 | |
| R17 | Everyday tools: reference shelf, compare, guest, weekly plan | `Library`, `PlanView`, `SettingsView` | Mac-tested in part | A31, PLAN | |

## Engineering

| ID | What | Where in the source | Status | Check | Still open |
|---|---|---|---|---|---|
| R19 | Labs and capstones in unfamiliar code | `LabBench`, `BenchView` | Mac-tested | A38, A39, A45 | |
| R20a | Design studio, incidents, queues, rollouts | `Engineering`, `DesignStudio` | PC-tested, Mac-tested | A40, A42 to A44 | |
| R20b | Interview room and review of a patch | `Studios` | PC-tested, Mac-tested | A49 | |
| R21 | From contest ideas to useful products, and back | `Engineering`, `DesignStudio` (`BridgeView`) | PC-tested, Mac-tested | A47 | |
| R22 | Scoring with evidence, and fair comparison | `Engineering`, `ProgressScreen` | PC-tested, Mac-tested | A46, A50 | |

## Delivery

| ID | What | Where in the source | Status | Still open |
|---|---|---|---|---|
| R14a | Scripts to check, build, test, install and clean | `Scripts` | Built, not proven | Run them on the current source |
| R14b | Documents | `README.md`, `Docs` | Done | |
| R14c | Pictures of the real app | | Not built | They need the app open on the Mac. The preview page is a drawing, and it is never used as proof |
| R14d | A walk-through with a real beginner (A15) | | Not built | Needs a person |
| R23 | Final report | `Docs/Status.md`, `Docs/TestMatrix.md` | Partly built | Fill in the Mac results after the first build |

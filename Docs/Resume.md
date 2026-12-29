# Resume here

Read this first after an interruption. Updated 28 December 2026.

## What this is
Native macOS app (SwiftUI, AppKit, Metal, SQLite). The specification is `CODE-MASTERY-Master-Prompt.md` (final, 3.0).
This folder, `Shastra`, is the source folder the specification calls `AppSource`. `../LiveCompiler` is older work and is never changed.
`Docs/Evidence/livecompiler-baseline.*` proves that: rerun the hashes and compare.

## Build and look
    swift build                                   # debug build
    .build/debug/acceptance [A05 A06 …]           # acceptance groups; several shards can run side by side
    .build/debug/CodeMastery --profile-root /tmp/x --script steps.txt   # drive the real app without touching real data
Script steps are listed in `Sources/CodeMastery/App.swift`, `SelfCheck`.

## Content
- `Content/bands`, `Content/strands`, `Content/projects` hold the source. `python3 Content/build.py --native` runs every program and writes `Resources/content` only when there are no errors.
- `Content/extras` holds the reference shelf, claims, incidents, interviews and so on. `python3 Content/extras_build.py` checks and writes `Resources/content/extras.json`.
- `Content/AUTHORING.md` and `Content/PLAN.md` are the rules for authors.

## Where things are
| Part | Files |
|---|---|
| Running programs | `cmguard`, `ProcessSupervisor`, `Runner`, `Languages`, `LanguageHealth`, `Diagnostics`, `Trace`, `Services` |
| Learning record | `Database`, `Profile`, `Learning`, `Contest`, `Engineering`, `LabBench` |
| Screens | `Shell`, `Today`, `Learn`, `LessonView`, `Problems`, `StudioView`, `BenchView`, `Arena`, `Studios`, `DesignStudio`, `Library`, `SettingsView`, `NotebookView`, `ProgressScreen`, `Sky` |

## Left to do
See `Docs/Status.md`.

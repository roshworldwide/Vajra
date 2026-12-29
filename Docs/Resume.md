# Resume here

Read this first after an interruption. Updated 29 December 2026.

## What this is
A native macOS app (SwiftUI, AppKit, Metal, SQLite). The specification is `CODE-MASTERY-Master-Prompt.md`, final, 3.0.
This folder, `Shastra`, is the source folder the specification calls `AppSource`. `../LiveCompiler` is older work and is never changed. `Docs/Evidence/livecompiler-baseline.*` proves that: make the hashes again and compare.

## Where it stopped
The Thread interface was written on a Windows PC. The engine passed its new checks there. **The next step is the first build on the Mac.**

## Do this next, on the Mac, in this order

    Scripts/doctor                 # what is installed. Changes nothing
    Scripts/build                  # the first real compile of the new interface. Fix what it reports
    Scripts/test                   # every automatic group. Save the output as Docs/Evidence/acceptance-2.txt
    Scripts/bundle                 # makes the app inside .build
    Scripts/journeys               # drives the real window. A53-thread is the new one
    Scripts/install                # puts the app beside this folder and keeps the old one
    Scripts/smoke                  # opens it the way Finder does

Then fill in the Mac column of `Docs/TestMatrix.md`, and take real pictures with sample data.

**Most likely places for a first error:** `ThreadView.swift`, `StudioView.swift`, `Wire.swift` and `Shell.swift`. They changed the most.
**If the threads look wrong,** Settings, *Tie results to their lines* switches them off, and the rest of the app does not depend on them.

## Files of the Thread interface
Every changed file is listed in [ChangedFiles.md](ChangedFiles.md). In short:
- New: `MasteryCore/Thread.swift`, `CodeMastery/ThreadView.swift`, `acceptance/ThreadTests.swift`, `acceptance/ProjectTests.swift`, `acceptance/ServiceTests.swift`, `Tests/journeys/A53-thread.txt`.
- Changed most: `StudioView`, `Studio`, `Wire`, `Theme`, `CodeEditor`, `Lens`, `Shell`, `Sky`, `Today`, `Model`, `SettingsView`, `App`, and `LanguageHealth` and `Services` in the engine.

## Content
- `Content/bands`, `Content/strands` and `Content/projects` hold the source. `Scripts/content` runs every program and writes `Resources/content` only when nothing is wrong.
- `Content/extras` holds the reference shelf, claims, incidents and interviews.
- `Content/AUTHORING.md` and `Content/PLAN.md` are the rules for authors.

## Drive the real app without touching real data

    .build/debug/CodeMastery --profile-root /tmp/x --script steps.txt

The steps are listed in `Sources/CodeMastery/App.swift`, under `SelfCheck`.

## A message to continue with
> Read `Docs/Resume.md` and `Docs/Status.md` in Shastra. Run the commands under "Do this next" in order, fix what fails, save each output in `Docs/Evidence`, and update `Docs/TestMatrix.md`. Do not push or publish anything.

## What is left
See the known gaps in `Docs/Status.md`.

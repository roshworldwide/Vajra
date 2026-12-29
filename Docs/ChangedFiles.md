# Changed files

Every difference from the public `shastra` repository, as downloaded on 29 December 2026. Files that are not listed are byte for byte the same. Nothing was removed.

The learning record was not touched: `Database.swift`, `Profile.swift`, `Info.plist` and `VERSION` are unchanged.

## New files

| File | What it is |
|---|---|
| `Sources/MasteryCore/Thread.swift` | Works out which line made which result |
| `Sources/CodeMastery/ThreadView.swift` | Draws the notes and the lines that tie them to the code |
| `Sources/acceptance/ThreadTests.swift` | Checks for `Thread.swift` |
| `Sources/acceptance/ProjectTests.swift` | Checks for project folders |
| `Sources/acceptance/ServiceTests.swift` | Checks for editor help and the debugger |
| `Tests/journeys/A53-thread.txt` | Drives the new interface in the real window |
| `Docs/Architecture.md` | How the app is built |
| `Docs/DataAndRecovery.md` | Your data, backup and restore |
| `Docs/Decisions.md` | What was decided, and why |
| `Docs/LanguageSupport.md` | What works in each language |
| `Docs/Requirements.md` | The specification, row by row |
| `Docs/TestMatrix.md` | Test results, Mac and PC |
| `Docs/ChangedFiles.md` | This list |
| `Docs/Evidence/acceptance-pc.txt` | The saved PC test output |
| `CHANGELOG.md` | What is new, in plain words |
| `LICENSES.md` | Licences |

## Changed: the screens

| File | What changed |
|---|---|
| `Sources/CodeMastery/StudioView.swift` | The lines between code and results. One amber time strip |
| `Sources/CodeMastery/Lens.swift` | The Output panel shows notes level with their lines |
| `Sources/CodeMastery/Studio.swift` | Remembers how far the code is scrolled, so the lines follow it |
| `Sources/CodeMastery/CodeEditor.swift` | Quieter code colours. Tells the lines where to start |
| `Sources/CodeMastery/Shell.swift` | The slim side panel |
| `Sources/CodeMastery/Model.swift` | Three new settings. Older saved settings still load |
| `Sources/CodeMastery/SettingsView.swift` | Switches for those settings |
| `Sources/CodeMastery/Theme.swift` | One accent colour, amber |
| `Sources/CodeMastery/Wire.swift` | The time strip's light is amber |
| `Sources/CodeMastery/Sky.swift` | The star map uses the new colours |
| `Sources/CodeMastery/Today.swift` | The star map fades out before the words |
| `Sources/CodeMastery/Visualizer.swift` | Says when no steps were recorded, and offers **Try again** |
| `Sources/CodeMastery/Markdown.swift` | Uses the new code colours |
| `Sources/CodeMastery/App.swift` | Lets a journey test the threads |
| `Sources/CodeMastery/BenchView.swift` | One colour name |
| `Sources/CodeMastery/DesignStudio.swift` | One colour name |
| `Sources/CodeMastery/Learn.swift` | One colour name |
| `Sources/CodeMastery/NotebookView.swift` | One colour name |
| `Sources/CodeMastery/VisualLabView.swift` | One colour name |
| `Sources/CodeMastery/VisualizerView.swift` | One colour name, in seven places |
| `Tools/icon.swift` | The icon in the new colours |

## Changed: the engine and its checks

| File | What changed |
|---|---|
| `Sources/MasteryCore/Services.swift` | Three faults fixed in the debugger and editor help. See the [changelog](../CHANGELOG.md) |
| `Sources/MasteryCore/LanguageHealth.swift` | More kinds of project folder. Correct "recorded trace" label |
| `Sources/MasteryCore/Recorder.swift` | An empty recording is reported as one |
| `Sources/acceptance/StepTests.swift` | Java is recorded eight times |
| `Sources/acceptance/main.swift` | Runs the three new groups |

## Changed: documents

| File | What changed |
|---|---|
| `README.md` | A part on reading the screen |
| `Docs/Status.md` | Where things stand now |
| `Docs/Resume.md` | How to go on |

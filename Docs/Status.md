# Status

29 December 2026, version 3.0.0 with the Thread interface.

**In one sentence:** the source is complete enough to build, its engine was tested on a Windows PC, and the app with the new interface still has to be built and opened on the Mac for the first time.

## What is true today

| Question | Answer |
|---|---|
| Has the new interface been seen running? | **No.** A Mac is needed. The preview page is a drawing that uses real recordings |
| Has the current source been compiled? | The engine and its tests, on Windows. **Not the app** |
| Did an earlier version pass its tests on the Mac? | Yes: 1326 passed, 4 failed, 17 skipped. All four failures are one Java recording |
| Is anything published or signed with a paid identity? | No |

## Milestones

| Milestone | State |
|---|---|
| G0 Preserve | Done. The older `LiveCompiler` project was not touched |
| G1 Core, G2 Reliable practice | Passed on the Mac before the Thread interface. To be repeated on the current source |
| G3 Teach | Lessons, hints and reviews are written and checked by machine |
| G4 Expand | 33 languages that run, 15 of them proven on the Mac. Project folders for 12 kinds of build file |
| G5 Understand | All screens written. Thread interface added. No look at the real window yet |
| G6 Complete content | 162 lessons, 338 exercises, 72 labs, 10 projects |
| G7 Ship | **Not done.** Needs the first Mac build, the window checks, measurements and real pictures |

## Known gaps

1. The app has not been built on the Mac since the interface changed.
2. Java recordings may still come back empty. Look at `Scripts/test STEP`.
3. The debugger has never been checked by a machine. The new group `SERV` does it, on a Mac with Developer Mode on (`DevToolsSecurity -enable`). Its other half, editor help for C++, passed on the PC.
4. Not in the app: importing or exporting test cases, moving a tab into its own window, and larger text outside the editor.
5. Editor help does not list uses, show parameter hints, suggest fixes or rename.
6. Live running does not watch memory pressure.
7. Increase Contrast has no colours of its own. Nobody has tried the app by hand with VoiceOver.
8. No saved speed or memory measurements. No walk-through with a real beginner.

The details are in [Requirements.md](Requirements.md) and [TestMatrix.md](TestMatrix.md).

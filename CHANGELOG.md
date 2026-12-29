# Changes

## 3.0.0, Thread interface, 29 December 2026

Written on a Windows PC. The engine was built and tested there. **The app itself has not been built or opened since these changes.** That needs the Mac. See [Docs/Status.md](Docs/Status.md).

### New
- **Threads.** After a run, each result sits beside the code, level with the line that made it and joined to it by a fine line. While you play a run back, the value that just changed is shown large, with one sentence about it. A mistake is tied to its line in the same way.
- **Time strip.** The run is drawn as one amber line. Drag it, or use ⌥⌘← and ⌥⌘→, to go back and forward.
- **Slim side panel.** It shows icons while you code, and names when the pointer is over it.
- **Settings:** Tie results to their lines, the slim side panel, and brighter code colours. Each can be switched off.
- **More project folders:** CMake, Maven, Gradle, .NET, and pytest for Python. The app asks before it trusts a folder, and downloads stay off.
- **Checks:** the groups `THREAD`, `PROJ` and `SERV`, and the window journey `A53-thread`.
- **Documents:** changed files, architecture, languages, data and recovery, requirements, decisions, test results, licences and this list.

### Changed
- One accent colour, amber, in the app, its icon and the star map. Code colours are quieter.
- The star map on Today fades out before it reaches the words.
- VoiceOver reads each note with its line number.

### Fixed
- A run that passed but recorded no steps now says so and offers **Try again**. Before, it showed an empty recording.
- The Languages page now says "recorded trace" for every language that has one, not only for some.
- Each finished debugging session left a debugger program running until the app was closed. It now ends with the session.
- If the debugger refused to start a program, the app waited for ever. It now says why.
- A language server that was stopped and started again at once could be closed by the end of the old one.
- The Java recording check now runs eight times, because the old failure came and went. It is **not yet confirmed fixed**: there was no Java on the PC.

### Not changed
- The learning record keeps its layout (version 3). Lessons and exercises are the same files as before.
- `LiveCompiler` was not touched.

# How the app is built

One Swift package, no third-party code. It needs macOS 15 and Swift 6.2 or later.

## The four parts

| Part | Folder | What it does |
|---|---|---|
| `MasteryCore` | `Sources/MasteryCore` | Everything that is not a window: running programs, recording steps, the learning record, scheduling, contests, labs. It has no user interface, so tests can use it directly |
| `CodeMastery` | `Sources/CodeMastery` | The app: windows, editor, screens. All of it runs on the main actor |
| `cmguard` | `Sources/cmguard` | A small C helper that starts each program in its own process group and ends the whole group, also when the app disappears |
| `acceptance` | `Sources/acceptance` | The automated checks |

## From a key press to an answer

1. `CodeEditor` (an `NSTextView`) reports the edit. `Studio` waits for a short quiet time.
2. `Studio` builds a `RunRequest`. It holds a copy of the text, the input, the language, the trust decision and the limits, and it never changes afterwards.
3. `Runner` gives the request to `ProcessSupervisor`. Arguments go to the tool as a list, and no shell is involved.
4. Events come back with the run's own id. An answer that belongs to an older edit is dropped before it reaches the screen.
5. `Diagnostics` turns the tool's message into a line, a plain explanation and the raw text.
6. `TraceEngine` records the steps where the language allows it. `ThreadBuilder` works out which line made which result.

## The Thread interface

| File | Its job |
|---|---|
| `MasteryCore/Thread.swift` | Decides what is said beside the code: the value a line just changed, what it printed, or what went wrong. `ThreadLayout` places the notes level with their lines and keeps them from overlapping |
| `CodeMastery/ThreadView.swift` | Draws the notes and the fine lines that join them to the code |
| `CodeMastery/StudioView.swift` | The code, the notes and the time strip together |
| `CodeMastery/Wire.swift` | The glowing line between code and result, drawn with Metal |
| `CodeMastery/Theme.swift` | Every colour, for dark and light |

Nothing in these notes is guessed. A note comes from recorded steps, from the program's output or from the compiler's message. When there is no recording, the app shows the ordinary output.

Animations are limited to 60 frames a second. They stop with Reduce Motion, and the background stands still with Save energy.

## Recording steps

- **Python, JavaScript, TypeScript, Ruby, Perl, Bash, Zsh, Java:** the language's own debugging hook, in a separate process. The scripts are in `Resources/python` and `Resources/tracers`.
- **C, C++, Objective-C, Rust, Swift, Go:** `Instrumenter` puts probes into a private copy of the program. Your file is never changed.
- **SQL:** statements run one by one in a throwaway in-memory database.
- **Others:** the Visualizer shows a worked example and says that it is one.

## Lessons

`Content/` holds the source of every lesson, exercise, lab and project. `Scripts/content` runs all of their programs and writes `Resources/content`, and it writes nothing when a check fails. Solutions sit in separate sealed files that the screens open only after you ask for the answer.

## Rules worth keeping

- The learning record is a list of events that are only ever added to. Every status you see is worked out again from that list.
- Time comes from a clock that tests can set, so a month of reviews can be checked in a second.
- A new language is a row of data. A new kind of project folder is one too.

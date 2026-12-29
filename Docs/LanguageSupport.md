# Languages

**The live answer is in the app.** Open **Languages**. That page looks at the tools on your Mac, runs a small sample in each language, and gives a reason for every cell. This page is a summary for people who read the source.

The app never installs a language. When a tool is missing, only that language is affected, and its page says how to get it.

## Languages that run

"Sample passed on the Mac" comes from the saved result in [Evidence/acceptance-1.txt](Evidence/acceptance-1.txt), recorded before the Thread interface was added. "Tool not there" means the language is set up in the app, and its sample has never run on that Mac.

| Language | Sample on the Mac | Runs while you type | Records steps | Editor help | Formatter | Debugger | Project folder |
|---|---|---|---|---|---|---|---|
| Python | Passed | Yes | Yes, both ways | pyright | – | Use the recording | `pyproject.toml` (unittest, pytest) |
| C++ | Passed | Yes | Yes | clangd | clang-format | LLDB | `CMakeLists.txt`, `Makefile` |
| Rust | Passed | Yes | Yes | rust-analyzer | rustfmt | LLDB | `Cargo.toml` |
| C | Passed | Yes | Yes | clangd | clang-format | LLDB | `CMakeLists.txt`, `Makefile` |
| Swift | Passed | Yes | Yes | sourcekit-lsp | swift-format | LLDB | `Package.swift` |
| JavaScript | Passed | Yes | Yes | – | – | – | `package.json` |
| TypeScript | Passed | Yes | Yes | – | – | – | `package.json` |
| Go | Passed | Yes | Yes | – | gofmt | – | `go.mod` |
| Java | Passed | Yes | Yes, see below | – | – | – | `pom.xml`, `build.gradle`, `build.gradle.kts` |
| Objective-C | Passed | Yes | Yes | – | – | – | – |
| Ruby, Perl | Passed | Yes | Yes | – | – | – | – |
| Bash, Zsh | Passed | No, on purpose | Yes | – | – | – | – |
| SQL | Passed | Yes | Yes | – | – | – | – |
| HTML | Shown as a page | Yes | Its structure | – | – | – | – |
| Kotlin | Tool not there | Yes | No | – | – | – | `build.gradle.kts` |
| C#, F# | Tool not there | Yes | No | – | – | – | `*.csproj`, `*.fsproj` |
| Scala, PHP, R, Lua, Julia, Zig, Dart, Haskell, OCaml, Elixir, Erlang, Clojure, Fortran, Nim | Tool not there | Yes | No | – | – | – | – |

CSS, JSON, YAML, TOML, Markdown and plain text open for editing. They are not programs, so they do not run.

## What to know

- **Java recordings.** The saved Mac result has four failures, all in one Java recording: the program passed and no steps were captured. The app now says so and offers another try. The cause was addressed in the source, and it has not been confirmed on a Mac yet. Run `Scripts/test STEP`.
- **TypeScript** needs Node 23.6 or later. Node removes the types and does not check them.
- **C#** single files need .NET 10 or later.
- **Editor help** covers completion, explanations and Go to definition. Finding all uses, parameter hints, suggested fixes and renaming across a file are not in the app.
- **SQL** runs in a throwaway database in memory. It cannot open other files.
- **HTML** is shown in a closed preview: the network is off and links do not open.
- **Project folders** run only after you trust them. The app asks again when the build file changes. Only the button **Restore, uses the network** (.NET) downloads anything.

## Which project folders have really been run

| Folder kind | State |
|---|---|
| Python with unittest | Ran on the Windows PC on 29 December 2026 (check `PROJ`) |
| CMake | The check exists. It is skipped where CMake is not installed, and it has not run yet |
| pytest, Maven, Gradle, .NET | Added and recognised. Never run |

## Add your own

See [Adding a language](Guides/Adding%20a%20language.md).

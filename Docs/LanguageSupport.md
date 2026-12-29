# Languages

**The live answer is in the app.** Open **Languages**. That page looks at the tools on your Mac, runs a small sample in each language, and gives a reason for every cell. This page is a summary for people who read the source.

The app never installs a language. When a tool is missing, only that language is affected, and its page says how to get it.

## Languages that run

"Sample on this Mac" comes from [Evidence/acceptance-4.txt](Evidence/acceptance-4.txt), run on 29 December 2026 on macOS `27.3` with Swift `6.4.4`. "Tool not there" means the language is set up in the app, and its sample was skipped because the compiler or runtime is not installed.

| Language | Sample on this Mac | Runs while you type | Records steps | Editor help | Formatter | Debugger | Project folder |
|---|---|---|---|---|---|---|---|
| Python | Passed | Yes | Yes, both ways | pyright (missing) | – | Use the recording | `pyproject.toml` (unittest, pytest) |
| C++ | Passed | Yes | Yes | clangd (passed) | clang-format | LLDB (needs Developer Mode) | `CMakeLists.txt` (cmake missing), `Makefile` |
| Rust | Passed | Yes | Yes | rust-analyzer (component missing) | rustfmt | LLDB | `Cargo.toml` |
| C | Passed | Yes | Yes | clangd (passed) | clang-format | LLDB | `CMakeLists.txt`, `Makefile` |
| Swift | Passed | Yes | Yes | sourcekit-lsp | swift-format | LLDB | `Package.swift` |
| JavaScript | Passed | Yes | Yes | – | – | – | `package.json` |
| TypeScript | Passed | Yes | Yes | – | – | – | `package.json` |
| Go | Passed | Yes | Yes | – | gofmt | – | `go.mod` |
| Java | Passed | Yes | Yes (8×8 passed) | – | – | – | `pom.xml`, `build.gradle`, `build.gradle.kts` |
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

- **Java recordings.** Passed 8×8 on three separate runs (`acceptance-2.txt`, `acceptance-3.txt`, and `acceptance-4.txt`).
- **Memory checks (`SNIP`).** C, C++, and Objective-C memory checks passed (`41` passed, `0` failed in standalone `VERBOSE=1 Scripts/test SNIP`, and passed inside `acceptance-4.txt`).
- **TypeScript** needs Node 23.6 or later. Node removes the types and does not check them.
- **C#** single files need .NET 10 or later.
- **Editor help** now covers completion, hover, Go to definition, Find all uses (`references`), parameter hints (`signatureHelp`), suggested fixes (`codeActions`), and rename with diff preview and single undo. All 13 `clangd` checks passed in `SERV`; `rust-analyzer` is a rustup stub on this Mac (needs `rustup component add rust-analyzer`) and `pyright-langserver` is not installed.
- **SQL** runs in a throwaway database in memory. It cannot open other files.
- **HTML** is shown in a closed preview: the network is off and links do not open.
- **Project folders** run only after you trust them. The app asks again when the build file changes. Only the button **Restore, uses the network** (.NET) downloads anything.

## Which project folders have really been run

| Folder kind | State on this Mac (29 Dec 2026) |
|---|---|
| Python with `unittest` | Passed (`PROJ`) |
| Python with `pytest` | Passed (`PROJ`, falls back to standalone `pytest` when `python3 -m pytest` is absent) |
| CMake | Skipped: `cmake` not installed |
| Maven | Skipped: no offline cache (`~/.m2/repository`); downloads stay off |
| Gradle | Skipped: `~/.gradle/caches` is empty; downloads stay off |
| .NET | Skipped: `dotnet` not installed |

## Add your own

See [Adding a language](Guides/Adding%20a%20language.md).

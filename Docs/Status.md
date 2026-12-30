# Status

30 December 2026, **Vajra** 3.0.0 with the Thread interface (`thread-mac` branch).

**In one sentence:** **Vajra.app** and **Vajra-3.0.0.dmg** (`7.5M`, Apple Silicon `arm64`, ad-hoc signed, MIT-licensed) are launch-ready with zero compiler warnings, a 5-step interactive first-time walkthrough, `1446/0/24` passing tests, `9/9` passing window journeys, and a smoke-tested `.dmg` queued for the `v3.0.0` GitHub Release; Gatekeeper-free first launch on other Macs still needs a **Developer ID Application** certificate and Apple notarization.

Status labels used here: **tested on this Mac**, **built but not tested**, **a tool is missing**, **not supported**, **not finished**.

## What is true today

On 30 December, the installed Vajra 3.0.0 app supplied the editor, explanation, sort recording, and icon for the 45-second launch film and 15-second bumper. Both films close with the GitHub address. The local exports are in `Vajra Launch Film` beside the source folder. See the [film checks](Evidence/launch-film-1.txt).

| Question | Answer |
|---|---|
| Is `Vajra.app` packaged as a `.dmg`? | **Yes** — `../Vajra-3.0.0.dmg` (`7.5M`, SHA-256 `ce75b514b3d48f8f3cc0afae3d1d9d72c3076724def1ad6fc591bdfb6ca31791`, [Evidence/dmg-3.txt](Evidence/dmg-3.txt)) |
| Has the Thread interface been built and seen running on this Mac? | **Yes** — 14 real sample-data pictures saved in [Pictures/](Pictures/) (including `walkthrough-dark.png`) |
| Did all automatic checks pass on this Mac? | **Yes** — `1446` passed, `0` failed, `24` skipped ([Evidence/acceptance-6.txt](Evidence/acceptance-6.txt)) |
| Did the smoke test pass from the mounted `.dmg`? | **Yes** — `117.1 MiB`, `0.562 s` CPU, SHA-256 OK ([Evidence/smoke-6.txt](Evidence/smoke-6.txt)) |
| Did all window journeys pass? | **Yes** — `9/9` passed in parallel including `A54-walkthrough` ([Evidence/journeys-6.txt](Evidence/journeys-6.txt)) |
| Did the speed and memory targets pass? | **Yes** — 5/5 release runs exited `0`, no crashes ([Evidence/perf-1.txt](Evidence/perf-1.txt)); run 1 idle was `1.82%` before settling, runs 2–5 were `0.04%–0.15%` |
| Is the `.dmg` notarized for public Gatekeeper-free download? | **No** — no `Developer ID Application` certificate is installed on this Mac (only `Apple Development` certs and an App Store `Apple Distribution` cert) |
| Is `Vajra.app` installed beside `Shastra` yet? | **Not yet** — waiting for the owner's yes before running `Scripts/rebuild-and-open` |
| Was `LiveCompiler` touched? | **No** — all 8 checksums match `Docs/Evidence/livecompiler-baseline.sha256` |
| Is anything pushed, published, or signed with a paid identity? | **Pushed to `roshworldwide/Vajra` (public) + `v3.0.0` release on 30 Dec 2026**; MIT-licensed; not signed with a paid identity |

## Milestones

| Milestone | State |
|---|---|
| G0 Preserve | **tested on this Mac** — `LiveCompiler` untouched, previous `Shastra` moved to `Shastra before Thread` |
| G1 Core, G2 Reliable practice | **tested on this Mac** — `A01`–`A11`, `SNIP`, `smoke-3` |
| G3 Teach | **tested on this Mac** — `A17`–`A23`, `A36`, `A37`, `PLAN`, journeys `A16` and `A35` |
| G4 Expand | **tested on this Mac** for 16 installed languages; **a tool is missing** for 17 others, `cmake`, `dotnet`, `pyright-langserver`, `rust-analyzer`, and offline Maven/Gradle caches |
| G5 Understand | **tested on this Mac** — Thread interface, Visualizer (`23` demos), real pictures saved |
| G6 Complete content | **tested on this Mac** — `162` lessons, `338` exercises, `72` labs, `10` projects verified (`0` errors, `0` warnings) |
| G7 Ship (local build) | **not finished** — automated checks, pictures, and measurements are done; first install (`Scripts/rebuild-and-open`), manual VoiceOver check, beginner tryout, and Wi-Fi-off check remain for the owner |

## Open gaps and honest limits

- **First install pending:** `Code Mastery.app` has not been installed yet. It stays inside `.build/bundle/Code Mastery.app` until the owner says yes.
- **Debugger check (`SERV`):** **not finished** on this Mac because Developer Mode is off (`DevToolsSecurity -enable` needs the owner's password).
- **Missing language tools and caches:** **a tool is missing** for 17 languages in `A13`, `cmake`, `dotnet`, `pyright-langserver`, and the `rust-analyzer` rustup component. Maven and Gradle are installed, but have no offline caches (`~/.m2/repository`, `~/.gradle/caches`) and downloads stay off.
- **Rendered math in Notebook:** **not supported** — Notebook stores notes, templates, tags, backlinks, attachments, runnable blocks, revisions, and exports, but does not render LaTeX/math equations.
- **Human checks remaining:** **not finished** — 10-minute manual VoiceOver walkthrough, 5-minute real beginner tryout, and network-off launch test (Wi-Fi off) need the owner.
- **Offscreen `Today` capture:** SwiftUI's `.mask(...)` on the Metal star map is bypassed by offscreen `cacheDisplay` when Stage Manager shrinks the window-server capture; a real window thumbnail confirmed the mask hides stars behind text on screen.
- **Source compiler warnings:** None in `CodeMastery`, `cmguard`, or `acceptance` (migrated `LessonView.swift` from `NSSpeechSynthesizer` to `AVSpeechSynthesizer`, cleared unused `try?` in `SystemTests.swift:99`).
- **Earlier parallel flake:** `A52-visualizer` flaked once under 3-way parallel load during Phase 4, then passed standalone and in `journeys-2.txt` and `journeys-3.txt`.

Details are in [Requirements.md](Requirements.md) and [TestMatrix.md](TestMatrix.md).

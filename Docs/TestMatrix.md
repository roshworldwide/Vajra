# Test results

The [launch film checks](Evidence/launch-film-1.txt) cover the two 4K HDR masters, two HD streaming files, and HD ProRes bumper. Checks include complete decode, frame timing, stereo loudness, true peak, and reading the tagline and repository address from the exported picture.

Recorded on 30 December 2026 on a MacBook Air M3 (`Mac15,13`, 16 GiB RAM), macOS `27.3` (`26C62`), Apple Swift `6.4.4`. Stage Manager was active and Developer Mode was off.

- **Latest Mac result (Vajra 3.0.0 launch build):** [Evidence/acceptance-6.txt](Evidence/acceptance-6.txt) — **1446 passed, 0 failed, 24 skipped** (exit `0`).
- **DMG packaging and mounted check:** [Evidence/dmg-3.txt](Evidence/dmg-3.txt) — `Vajra-3.0.0.dmg` (`7.5M`, SHA-256 `ce75b514b3d48f8f3cc0afae3d1d9d72c3076724def1ad6fc591bdfb6ca31791`), `hdiutil verify` VALID, `Vajra` and `cmguard` both `arm64`, `codesign --verify --deep --strict` valid.
- **Mounted DMG smoke test:** [Evidence/smoke-6.txt](Evidence/smoke-6.txt) — `Vajra-3.0.0.dmg: OK`, passed directly from mounted `Vajra.app` (`footprint=117.1MiB cpu=0.562s`).
- **Window journeys (Vajra 3.0.0 launch build):** [Evidence/journeys-6.txt](Evidence/journeys-6.txt) — **9/9 passed in parallel** (`0` failures), including `A54-walkthrough` (`ok 9 fail 0`). Previous runs: [Evidence/journeys-5.txt](Evidence/journeys-5.txt) (`9/9`), [Evidence/journeys-4.txt](Evidence/journeys-4.txt), [Evidence/journeys-3.txt](Evidence/journeys-3.txt).
- **Earlier Mac runs on this branch:** [Evidence/acceptance-2.txt](Evidence/acceptance-2.txt) (1427/0/19), [Evidence/acceptance-3.txt](Evidence/acceptance-3.txt) (1446/0/24), [Evidence/acceptance-4.txt](Evidence/acceptance-4.txt) (1446/0/24, before Vajra rebrand).
- **Pre-Thread Mac baseline:** [Evidence/acceptance-1.txt](Evidence/acceptance-1.txt) — 1326 passed, 4 failed, 17 skipped.
- **PC reference (Windows 11, before Mac fixes):** [Evidence/acceptance-pc.txt](Evidence/acceptance-pc.txt) — 960 passed, 229 failed, 30 skipped.
- **Content rebuild:** [Evidence/content-1.txt](Evidence/content-1.txt) — 582 items verified (`162` lessons, `338` exercises, `72` labs, `10` projects), `0` errors, `0` warnings; extras verified with `0` errors.
- **Speed and memory:** [Evidence/perf-1.txt](Evidence/perf-1.txt) — 5 release runs, all exited `0`, no crashes (run prior to Vajra display-string rebrand; identical runtime code paths).

## Automatic groups

In `acceptance-4.txt`, every group passed with `0` failures. The summary runner records per-group time and overall totals; skip lines name the exact checks skipped.

| Group | What it checks | Mac, pre-Thread (`acceptance-1`) | Mac, current (`acceptance-4`, 29 Dec 2026) |
|---|---|---|---|
| A01 | First start, offline, with a tool missing | Passed | Passed (`0.1s`) |
| A02 | Folder and file names with odd characters | Passed | Passed (`1.5s`) |
| A03 | Python, C++ and Rust print 15, then 55; input cases | Passed | Passed (`4.6s`) |
| A04 | Three kinds of mistake, explained and undone | Passed | Passed (`4.6s`) |
| A05 | Thirty quick edits: only the newest answer counts; low-memory pause | Passed | Passed (`1.4s`) |
| A06 | Endless programs, floods, crashes, Stop, clean-up | Passed | Passed (`5.3s`) |
| A07 | Nothing from outside runs before it is trusted | Passed | Passed (`0.1s`) |
| A08 | Test Lab: verdicts, comparisons, repeatable cases, JSON import/export | Passed | Passed (`5.2s`) |
| A09 | Recordings: recursion, shared lists, an error, going back | Passed | Passed (`0.3s`) |
| A10 | Exam mode, and reviews around midnight and time zones | Passed | Passed (`0.0s`) |
| A11 | Closing mid-edit, conflicts, upgrade, backup and restore | Passed | Passed (`4.5s`) |
| A13 | Every lesson program and language sample | Passed | Passed (`11.8s`, `17` missing languages skipped) |
| A17 | 14 bands: counts, order, families | Passed | Passed (`0.1s`) |
| A18 | When a band counts as passed | Passed | Passed (`0.0s`) |
| A19 | What is recommended next, and why | Passed | Passed (`0.0s`) |
| A20 | A solution you saw never counts as unseen | Passed | Passed (`0.0s`) |
| A21 | Eleven kinds of mistake, and “cause unknown” | Passed | Passed (`0.0s`) |
| A22 | Other correct answers are accepted | Passed | Passed (`0.5s`) |
| A23 | Finding a case that breaks a wrong program | Passed | Passed (`3.4s`) |
| A24 | Interactive judge | Passed | Passed (`2.4s`) |
| A25 | Contest rules, ties, clock after a crash | Passed | Passed (`0.0s`) |
| A26 | Your own rating file | Passed | Passed (`0.0s`) |
| A27 | Changing graph against a slow, sure answer | Passed | Passed (`2.3s`) |
| A28 | A blind round hides every clue | Passed | Passed (`0.0s`) |
| A29 | Your correction changes what comes next | Passed | Passed (`0.0s`) |
| A30 | Honest speed comparison | Passed | Passed (`0.0s`) |
| A31 | Two learners, a guest, backup, import undone | Passed | Passed (`0.0s`) |
| A32 | A whole month offline with a moved clock | Passed | Passed (`0.0s`) |
| A34 | Both inventories: no copies, gaps or leaks | Passed | Passed (`1.0s`) |
| A36 | Same wrong answer, two different next steps | Passed | Passed (`0.0s`) |
| A37 | Checks at once, next day, day 7, day 30 | Passed | Passed (`0.0s`) |
| A38 | Fixing a bug in a throwaway repository | Passed | Passed (`1.8s`) |
| A39 | Judging a patch by its behaviour | Passed | Passed (`1.2s`) |
| A40 | A fault with two things at once, and a clean stop | Passed | Passed (`0.1s`) |
| A41 | A failed upgrade is undone | Passed | Passed (`0.5s`) |
| A42 | The queue that counted 4 in place of 2 | Passed | Passed (`0.0s`) |
| A43 | Capacity, failure budget, slow tail | Passed | Passed (`0.0s`) |
| A44 | An incident from first sign to follow-up | Passed | Passed (`0.2s`) |
| A45 | Four capstones and their change requests | Passed | Passed (`1.3s`) |
| A46 | Three scoring examples | Passed | Passed (`0.0s`) |
| A47 | One idea in a contest and in a product | Passed | Passed (`1.3s`) |
| A49 | Interview, and a patch with a false claim | Passed | Passed (`0.0s`) |
| A50 | Comparing with others: 0, 29 and 30 people | Passed | Passed (`0.0s`) |
| A51 | Upgrading a used record | Passed | Passed (`0.0s`) |
| PLAN | Weekly plan | Passed | Passed (`0.0s`) |
| PROJ | Whole project folders (including Python `pytest`) | Not run | Passed (`3.8s`, `4` skipped: `cmake`, `dotnet` missing; `mvn`/`gradle` have no offline caches) |
| SERV | Editor help (uses, signatures, fixes, rename) and debugger | Not run | Passed (`3.0s`, `3` skipped: `rust-analyzer` component missing, `pyright-langserver` missing, Developer Mode off for `lldb-dap`) |
| SNIP | Editor snippets and memory checks (C, C++, Objective-C) | Not run | Passed (`7.0s`; earlier `VERBOSE=1` run: `41` passed, `0` failed) |
| STEP | Recorded steps, each language (Java run 8×) | 4 failed (Java) | Passed (`35.1s`, all 8 Java runs passed across 3 separate test runs) |
| STEP2 | Recorded steps in C++ and Rust, on real exercises | Passed | Passed (`50.1s`) |
| THREAD | Which line made which result | Not run | Passed (`10.7s`) |
| VIS | Visual Lab against independent answers (23 demos) | Passed | Passed (`1.8s`) |

## Checks that open the window

Latest run: [Evidence/journeys-3.txt](Evidence/journeys-3.txt) (29 December 2026). All eight passed with `0` failures.

| Group | Check | Result | Notes |
|---|---|---|---|
| A10 | A10-exam | `ok 4  fail 0` | Exam mode closes every hint |
| A12 | `audit` inside journeys | Passed inside journeys | Controls named; manual VoiceOver walkthrough still pending |
| A14 | `Scripts/smoke` | Passed ([smoke-3.txt](Evidence/smoke-3.txt)) | Tested on `.build/bundle/Code Mastery.app` before first install (`117.7 MiB`, `0.532 s` CPU) |
| A15 | A15-find-your-way | `ok 9  fail 0` | Scripted walk passed; real beginner tryout still pending |
| A16 | A16-first-launch | `ok 10  fail 0` | First start: change, mistake, undo, recovery |
| A33 | A33-advanced-workflow | `ok 9  fail 0` | Updated stale journey script in Phase 4 (`finish` before Arena, updated heading text) |
| A35 | A35-solve-and-build | `ok 7  fail 0` | One Solve and one Build task |
| A48 | A48-team-rehearsal | `ok 6  fail 0` | Team round alone marked as rehearsal |
| Extra | A52-visualizer | `ok 16  fail 0` | Flaked once in Phase 4 parallel run; passed standalone, in `journeys-2.txt`, and in `journeys-3.txt` |
| Extra | A53-thread | `ok 17  fail 0` | Results tied to their lines |

Additional manual/scripted checks:
- Force-quit recovery (`kill -9`, reopen, run): passed (`survived force quit 99`).
- Single-step undo after `replaceAll` (after crash fix): passed (`1` → `99` → `1`, exit `0`).
- Larger text outside the editor (`1.3×`, `1.45×` at `760×500`) and detached window reopen: verified visually ([Pictures/larger-text-narrow.png](Pictures/larger-text-narrow.png), [Pictures/detached-window.png](Pictures/detached-window.png)).
- Increase Contrast palette WCAG ratios: checked programmatically across 13 colors, `0` failures (normal ≥ 4.5:1; high contrast ≥ 8.43:1 light and ≥ 9.54:1 dark).
- Stray `clangd`, `sourcekit-lsp`, `lldb-dap` or `rust-analyzer` processes after tests: `none`.
- `LiveCompiler` baseline checksums: all 8 files `OK`.
- README and `Docs/Assets/*.svg` (30 Dec 2026): all local links, anchors, and image paths verified existing; all 8 SVGs passed XML parsing and visual Quick Look thumbnail inspection.
- Launch polish (30 Dec 2026): `ZERO_ROSH_HITS` across `Sources`, `Resources`, `Content`, `Scripts`, `Tools`, `Tests`, `LICENSE`, `LICENSES.md`; `0` source compiler warnings (`AVSpeechSynthesizer` migration + `SystemTests.swift:99`); `A54-walkthrough` passed `ok 9 fail 0` and visual screenshots confirmed opaque cards with clear Time Strip and Today list clearance.

## Speed and memory ([Evidence/perf-1.txt](Evidence/perf-1.txt))

Release bundle, 5 runs, `--quiet --behind`, fresh `--profile-root` per run:

| Measure | Spec target | Result across 5 runs | Status |
|---|---|---|---|
| Open to editable | `< 2 s` (warm) | Run 1: `0.956 s`; runs 2–5: `0.346–0.474 s` (median `0.366 s`) | Met |
| Typing on 2,000-line file (`p95`) | `< 50 ms` | `p50 33.27–34.29 ms`, `p95 36.71–37.96 ms` (max `42.94–56.40 ms`) | Met (was `~56.3 ms` before optimization) |
| Visualizer step + 20 s playback | Smooth, low CPU | `p50 11.3–12.5 ms`, `p95 14.9–17.0 ms`, playing `2%–8%` of one core | Measured |
| Idle CPU over 30 s | `< 1%` of one core after settling | Run 1: `1.82%`; runs 2–5: `0.04%–0.15%` (median `0.04%`) | Met once settled |
| Memory footprint | `< 350 MiB` | `110.0–182.2 MiB` (median `115.0 MiB`) | Met |

## Skips (24 total, all missing tools, empty caches, or OS setting)

- `PROJ` (4): `cmake` not installed, `dotnet` not installed, Maven offline cache (`~/.m2/repository`) missing, Gradle cache (`~/.gradle/caches`) empty.
- `SERV` (3): `rust-analyzer` rustup component not installed, `pyright-langserver` not installed, Developer Mode off (`DevToolsSecurity -enable`) for `lldb-dap`.
- `A13` (17): Kotlin, Scala, C#, F#, PHP, Lua, R, Dart, Julia, Zig, Haskell, OCaml, Elixir, Erlang, Clojure, Fortran, Nim.

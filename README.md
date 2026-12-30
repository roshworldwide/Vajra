<div align="center">

<img src="Docs/Assets/hero-vajra.svg" alt="Vajra 3.0 — Every line. Illuminated." width="100%" />

<br />

<img src="Docs/Assets/badges-bar.svg" alt="macOS 15.0+ · Apple Silicon arm64 · Swift 6 & Metal · 7.5 MB DMG · 16 Live Languages · 100% Offline" width="100%" />

<br />

**[Install](#install)** &nbsp;&nbsp;·&nbsp;&nbsp; **[Live Threads](#threads)** &nbsp;&nbsp;·&nbsp;&nbsp; **[Visualizer](#visualizer)** &nbsp;&nbsp;·&nbsp;&nbsp; **[Mastery Engine](#mastery)** &nbsp;&nbsp;·&nbsp;&nbsp; **[Apple Silicon](#apple-silicon)** &nbsp;&nbsp;·&nbsp;&nbsp; **[Docs](#docs)**

</div>

<br />

<a id="install"></a>
<div align="center">

### One line. Ready in seconds.

</div>

```bash
(t=$(mktemp -d); trap 'hdiutil detach "$t/m" -quiet 2>/dev/null; rm -rf "$t"' EXIT; curl -fSL "https://github.com/roshworldwide/Vajra/releases/download/v3.0.0/Vajra-3.0.0.dmg" -o "$t/Vajra.dmg" && echo "ce75b514b3d48f8f3cc0afae3d1d9d72c3076724def1ad6fc591bdfb6ca31791  $t/Vajra.dmg" | shasum -a 256 -c - && hdiutil attach "$t/Vajra.dmg" -readonly -nobrowse -mountpoint "$t/m" -quiet && ditto "$t/m/Vajra.app" /Applications/Vajra.app && open /Applications/Vajra.app)
```

<div align="center">
  <sub>Downloads <code>Vajra-3.0.0.dmg</code> (<code>7.5 MB</code>), verifies its SHA-256 checksum, installs to <code>/Applications</code>, cleans up, and launches.<br />Requires Apple silicon (<code>arm64</code>) &amp; macOS <code>15.0+</code>. Free &amp; open source under the <a href="LICENSE">MIT License</a>.<br /><i>Unnotarized ad-hoc build:</i> on first open, allow Vajra once in <b>System Settings → Privacy &amp; Security</b> (or <a href="#get-started">build locally</a> with zero Gatekeeper prompt).</sub>
</div>

<br />

<div align="center">

## Code shouldn’t live in a black box.

**Most editors wait for you to run, print, squint, and guess.**<br />
**Vajra draws a living thread from every line of code to the exact value it produced —**<br />
**as you type, at native speed, with nothing leaving your Mac.**

</div>

<br />

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="Docs/Pictures/live-editor-dark.png" />
    <source media="(prefers-color-scheme: light)" srcset="Docs/Pictures/live-editor-light.png" />
    <img src="Docs/Pictures/live-editor-dark.png" alt="Vajra 3.0 live editor showing amber threads joining Python code to its runtime value and time strip" width="100%" />
  </picture>
  <sub><b>Real capture of Vajra 3.0</b> — auto-switches between dark and light mode. No mockups. No staged output.</sub>
</div>

<br />

<div align="center">

### Engineered like hardware. Felt on the first keystroke.

<img src="Docs/Assets/bento-specs.svg" alt="Vajra 3.0 verified metrics: 0.366 s cold launch, 37.05 ms p95 typing on 2,000 lines, 0.04% settled idle CPU, 1,446 automated checks passed, 582 verified learning items, 0 third-party packages" width="100%" />

<sub>Measured on Apple M3 (<code>Mac15,13</code>, 16 GiB RAM, macOS 27.3, Swift 6.4.4). See <a href="Docs/Evidence/perf-1.txt">perf-1.txt</a>, <a href="Docs/Evidence/acceptance-6.txt">acceptance-6.txt</a>, <a href="Docs/Evidence/content-1.txt">content-1.txt</a>, and <a href="Docs/Evidence/dmg-3.txt">dmg-3.txt</a>.<br />Cold launch range: <code>0.346–0.956 s</code> (runs 2–5: <code>0.346–0.474 s</code>). Run 1 idle CPU was <code>1.82%</code> before settling; runs 2–5: <code>0.04%–0.15%</code>. Settled memory: <code>110.0–117.8 MiB</code> (run 1: <code>182.2 MiB</code>).</sub>

</div>

<br />

---

<br />

<a id="threads"></a>
<img src="Docs/Assets/pillar-threads.svg" alt="01 · Live Threads — See the exact line. The exact instant." width="100%" />

<br />

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>&#9670; Live while you type</h3>
      Change <code>limit = 5</code> to <code>limit = 10</code> and watch the answer update instantly. Every value comes from a real run — never guessed.
    </td>
    <td width="33%" valign="top">
      <h3>&#9670; Scrub time itself</h3>
      One continuous amber strip at the bottom captures your entire run. Drag it — or press <code>⌥⌘←</code> / <code>⌥⌘→</code> — to rewind any variable to any step.
    </td>
    <td width="33%" valign="top">
      <h3>&#9670; Mistakes that explain</h3>
      When something breaks, red light leads directly to the offending line with a plain-English reason, counterexample finder, and one-press jump.
    </td>
  </tr>
</table>

<br />

<table>
  <tr>
    <td width="50%" valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="Docs/Pictures/mistake-dark.png" />
        <source media="(prefers-color-scheme: light)" srcset="Docs/Pictures/mistake-light.png" />
        <img src="Docs/Pictures/mistake-dark.png" alt="Runtime error connected by a red thread straight to the offending line in Vajra" width="100%" />
      </picture>
      <div align="center"><sub><b>Instant diagnosis.</b> A red thread points straight at the bug.</sub></div>
    </td>
    <td width="50%" valign="top">
      <img src="Docs/Pictures/failed-test-dark.png" alt="Test Lab comparing expected and actual output with a button to shrink to a smaller failing case" width="100%" />
      <div align="center"><sub><b>Built-in Test Lab.</b> Spot the diff, step through the case, or shrink it.</sub></div>
    </td>
  </tr>
</table>

<br />

---

<br />

<a id="visualizer"></a>
<img src="Docs/Assets/pillar-visualizer.svg" alt="02 · Visualizer — Stop imagining memory. Watch it move." width="100%" />

<br />

<div align="center">
  <img src="Docs/Pictures/visualizer-dark.png" alt="Vajra Visualizer showing a live list swap with values highlighted and synchronized step playback" width="100%" />
  <sub><b>23 interactive demos</b> backed by real recorded execution — watch swaps, indices, recursion frames, and mutations unfold frame by frame.</sub>
</div>

<br />

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>&#9670; One sentence per step</h3>
      No cryptic trace dumps. Every transition explains itself in plain words — <i>“numbers swaps places 1 and 2: 5 and 4 trade.”</i>
    </td>
    <td width="33%" valign="top">
      <h3>&#9670; Playback on your terms</h3>
      Step forward, jump back, change speed, or drop straight into the Playground to mutate the code and watch the new trace.
    </td>
    <td width="33%" valign="top">
      <h3>&#9670; Checked independently</h3>
      Every Visual Lab demo is verified against independent reference answers inside the automated suite (<code>VIS</code>).
    </td>
  </tr>
</table>

<br />

---

<br />

<a id="mastery"></a>
<img src="Docs/Assets/pillar-curriculum.svg" alt="03 · Mastery Engine — From absolute zero to unshakeable." width="100%" />

<br />

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="Docs/Pictures/today-dark.png" alt="Vajra Today view featuring a calm daily starting point over a subtle Metal constellation star map" width="100%" />
      <div align="center"><sub><b>Today.</b> One calm next step over a Metal constellation map.</sub></div>
    </td>
    <td width="50%" valign="top">
      <img src="Docs/Pictures/learn-dark.png" alt="Vajra Learn view displaying the 14 structured mastery bands from Absolute zero through 3000+ practice" width="100%" />
      <div align="center"><sub><b>14 structured bands.</b> From your first <code>print</code> to 3000+ practice.</sub></div>
    </td>
  </tr>
</table>

<br />

<div align="center">

| Pillar | What’s inside |
|---|---|
| **Original Curriculum** | **162** lessons · **338** exercises · **72** labs · **10** capstone projects — all verified (`0` errors, `0` warnings) |
| **Deep Retention** | Spaced-repetition **Review** queue, **Mistake Journal**, **Notebook** with runnable blocks, backlinks & revisions |
| **Real Engineering** | **Arena**, **Design**, **Reference**, **Visual Lab**, **Progress**, Test Lab JSON import/export, and detached tab windows |
| **Built for Focus** | Time-budgeted daily plans (`5–90 min`), slim hover-expanding sidebar, **Exam mode**, and `100%–145%` UI text scaling |

</div>

<br />

---

<br />

<a id="apple-silicon"></a>
<img src="Docs/Assets/pillar-native.svg" alt="04 · Pure Apple Silicon — Zero Electron. Zero excuses." width="100%" />

<br />

**No Chromium. No Node runtime powering your UI. No background sync daemon.**<br />
Just **Swift 6**, **SwiftUI**, **AppKit**, **Metal**, and **SQLite** — talking straight to macOS.

<br />

| | Vajra 3.0 |
|---|---|
| **UI & Rendering** | Native SwiftUI + AppKit editor + Metal star map |
| **External Dependencies** | **0** packages listed in `Package.swift` |
| **Cold Launch to Editable** | **0.366 s** median (`0.346–0.956 s` across 5 release runs) |
| **2,000-Line Typing (`p95`)** | **37.05 ms** median (`36.71–37.96 ms`, incremental rescan & UTF-8 completion scan) |
| **Idle CPU / Memory** | **0.04%** settled median · **115.0 MiB** median footprint (`110.0–182.2 MiB`) |
| **App Installer Size** | **7.5 MB** compressed `.dmg` (`arm64`, macOS `15.0+`) |
| **Accessibility** | Dedicated **Increase Contrast** light & dark palettes (`0` WCAG failures across 13 checked colors) |
| **Privacy & Safety** | 100% offline. No account. No telemetry. Memory-pressure auto-pause. Project folders run only after you trust them. |

<br />

<details>
<summary><b>Languages supported — 16 verified live on Apple Silicon, 33 configured</b></summary>

<br />

Vajra never silently installs toolchains. It detects what is already on your Mac, runs live samples inside **Languages**, and explains anything missing.

- **Verified passing on this Mac:** Python · C++ · Rust · C · Swift · JavaScript · TypeScript · Go · Java (8×8 recordings passed) · Objective-C · Ruby · Perl · Bash · Zsh · SQL (in-memory) · HTML (closed offline preview)
- **Configured (install compiler to enable):** Kotlin · C# · F# · Scala · PHP · R · Lua · Julia · Zig · Dart · Haskell · OCaml · Elixir · Erlang · Clojure · Fortran · Nim
- **Editor help (LSP):** Completion, hover, Go to definition, Find all uses, parameter hints, suggested fixes, and rename with diff preview & single undo (`clangd` 13/13 verified; `rust-analyzer` and `pyright-langserver` optional)
- **Project folders:** `pyproject.toml` (`unittest`, `pytest`), `CMakeLists.txt`, `Makefile`, `Cargo.toml`, `Package.swift`, `package.json`, `go.mod`, `pom.xml`, `build.gradle`, `*.csproj` / `*.fsproj` — downloads stay off unless you explicitly opt in.

Full matrix: [Docs/LanguageSupport.md](Docs/LanguageSupport.md).

</details>

<details>
<summary><b>More real captures — light mode, narrow window, detached tabs & high scale</b></summary>

<br />

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="Docs/Pictures/narrow-dark.png" alt="Vajra running cleanly at compact 760×500 window width" width="100%" />
      <div align="center"><sub>Compact window — dark</sub></div>
    </td>
    <td width="50%" valign="top">
      <img src="Docs/Pictures/settings-light.png" alt="Vajra Settings in light mode" width="100%" />
      <div align="center"><sub>Settings — light</sub></div>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="Docs/Pictures/detached-window.png" alt="A detached playground tab running in its own macOS window" width="100%" />
      <div align="center"><sub>Detached tab window</sub></div>
    </td>
    <td width="50%" valign="top">
      <img src="Docs/Pictures/larger-text-narrow.png" alt="Vajra at larger UI text scaling in a narrow window" width="100%" />
      <div align="center"><sub>Larger UI text scaling</sub></div>
    </td>
  </tr>
</table>

</details>

<br />

---

<br />

<a id="get-started"></a>
## Get Started

**Requirements:** Mac with Apple silicon (`arm64`) · **macOS 15.0+**.

### Guided first-time walkthrough
Open Vajra on a fresh profile and a calm **5-step interactive tour** guides you live through **Playground**, **Live Threads & Time Strip**, **Visualizer**, **Today & 14 Bands**, and **Languages & Shortcuts**. Replay it anytime from **Help → First-Time Walkthrough…**, `⇧⌘P` → *Take the walkthrough*, or **Settings → Look → Replay walkthrough**.

<div align="center">
  <img src="Docs/Pictures/walkthrough-dark.png" alt="Vajra interactive 5-step walkthrough highlighting live amber threads and the time strip" width="100%" />
</div>

<br />

### Download manually
Grab **`Vajra-3.0.0.dmg`** (`7.5 MB`) and `Vajra-3.0.0.dmg.sha256` from the [v3.0.0 Release](https://github.com/roshworldwide/Vajra/releases/tag/v3.0.0), drag **Vajra.app** to **Applications**, and allow it once in **System Settings → Privacy & Security** on first open.

### Or build from source (no Gatekeeper prompt)

Requires Xcode Command Line Tools (`xcode-select --install`). All 57 verified content files are already included in the repo:

```bash
(t=$(mktemp -d) && git clone --depth 1 https://github.com/roshworldwide/Vajra.git "$t/Vajra" && "$t/Vajra/Scripts/bundle" && ditto "$t/Vajra/.build/bundle/Vajra.app" /Applications/Vajra.app && rm -rf "$t" && open /Applications/Vajra.app)
```

Or clone permanently to run tests or build a `.dmg`:

```bash
git clone https://github.com/roshworldwide/Vajra.git
cd Vajra
Scripts/bundle                          # build release .build/bundle/Vajra.app (ad-hoc signed)
Scripts/dmg                             # optional: package Vajra-3.0.0.dmg + SHA-256
Scripts/test                            # run the automated acceptance suite (1,446 passed, 0 failed)
Scripts/smoke .build/bundle/Vajra.app   # smoke-test the built app with a disposable profile

# Always pass --profile-root when testing so you keep your real learning record untouched:
.build/bundle/Vajra.app/Contents/MacOS/Vajra --profile-root /tmp/vajra-try
```

### Your first minute inside Vajra
1. Press **Try a loop** — a five-line program appears beside the thread stage.
2. Predict what it prints, then press **See the result** → `15`.
3. Change `limit = 5` to `limit = 10`. Don’t press Run. Watch it snap to `55`.
4. Delete a letter from `print`, read the plain-English fix in **Explain**, then hit `⌘Z`.

<br />

---

<br />

## Honest limits & current status

Great engineering names its boundaries clearly:

- **Signing:** Builds from `Scripts/bundle` and `Scripts/dmg` are **ad-hoc signed locally**, not notarized with a Developer ID certificate. Public Gatekeeper-free distribution still requires a Developer ID Application certificate, reverse-DNS bundle ID, and `notarytool` notarization.
- **Platform:** Apple silicon (`arm64`) only, macOS `15.0+`.
- **Optional checks:** C++ LLDB debugging (`SERV`) requires Developer Mode (`DevToolsSecurity -enable`). Seventeen additional languages and `cmake` / `dotnet` / `pyright-langserver` / `rust-analyzer` stay cleanly skipped until installed.
- **Notebook math:** Notes support templates, tags, backlinks, attachments, runnable blocks, revisions, and exports — LaTeX rendering is not yet supported.
- **License:** Free and open source under the **MIT License** — see [LICENSE](LICENSE) and [LICENSES.md](LICENSES.md).

<br />

<a id="docs"></a>
## Explore the documentation

| | |
|---|---|
| [Docs/Status.md](Docs/Status.md) | What is tested, built, pending, or out of scope today |
| [Docs/TestMatrix.md](Docs/TestMatrix.md) | Full breakdown of 1,446 checks, window journeys & perf runs |
| [Docs/LanguageSupport.md](Docs/LanguageSupport.md) | Live status of all 33 configured languages & project folders |
| [Docs/Architecture.md](Docs/Architecture.md) | How SwiftUI, AppKit, Metal, SQLite, and `cmguard` fit together |
| [Docs/DataAndRecovery.md](Docs/DataAndRecovery.md) | Local storage, backups, restore & crash recovery |
| [Docs/Guides/Shortcuts.md](Docs/Guides/Shortcuts.md) | Keyboard shortcuts & navigation |
| [Docs/Guides/What%20runs%20on%20my%20Mac.md](Docs/Guides/What%20runs%20on%20my%20Mac.md) | Exactly what your code is allowed to do |
| [Docs/Guides/First%20week.md](Docs/Guides/First%20week.md) | Your first seven days with Vajra |
| [Docs/Guides/Adding%20a%20language.md](Docs/Guides/Adding%20a%20language.md) | Add another compiler or runtime |
| [Docs/Guides/Troubleshooting.md](Docs/Guides/Troubleshooting.md) | Fixes when something goes wrong |
| [CHANGELOG.md](CHANGELOG.md) | What shipped in 3.0.0 |
| [LICENSES.md](LICENSES.md) | MIT License, dependencies (none) & system frameworks |

<br />

<div align="center">

<img src="Docs/Assets/closing-cta.svg" alt="One more thing: Think clearer. Build sharper. Vajra 3.0." width="100%" />

<br />

<sub><b>Vajra 3.0.0</b> · All screenshots are real captures from sample data. All metrics link directly to raw evidence logs inside <code>Docs/Evidence/</code>.<br />Not affiliated with Apple, Codeforces, USACO, or ICPC. macOS, Swift, SwiftUI, AppKit, and Metal are trademarks of Apple Inc.</sub>

</div>

# Decisions

Each entry says what was chosen, why, and what would change it.

| ID | Decision | Why | What would change it |
|---|---|---|---|
| D01 | Shastra is the one source project | It already had the engine, all lessons and every screen. A second app would mean two records of one learner | Nothing planned |
| D02 | Swift package with scripts, no Xcode project | Builds from Terminal with one command, and every step can be read | A need for App Store delivery |
| D03 | macOS 15 or later | Uses current SwiftUI scrolling, `Mutex` and Swift 6 checks. The Mac this is for already has it | A request to support an older Mac |
| D04 | No third-party packages | Nothing to update, nothing to audit, works offline | A feature that Apple's frameworks cannot do |
| D05 | The system's SQLite, one file for each learner | A backup is one safe copy | Records too large for one file |
| D06 | Learning history is only added to | A correction never erases what happened, and any status can be explained | Nothing planned |
| D07 | A run is not a sandbox, and the app says so | macOS gives no simple, honest way to seal off a compiler and its program | A supported system sandbox for such tools |
| D08 | Signed for this Mac only | No paid identity was approved | The owner wants to share the app |
| D09 | The Thread look: one near-black surface, few buttons, each result tied to its line | Chosen by the owner from several directions, after looking at current interface work on Dribbble. The eye does not have to search for which line did what | The owner prefers the plain result. Settings already has a switch |
| D10 | One accent, amber. Red only for faults, green only for passes | Colour then always means something | Nothing planned |
| D11 | Animations stay at 60 frames a second | The owner asked for this. It also saves battery | The owner asks again |
| D12 | Notes come from recordings only | A guessed value that looks real would teach the wrong thing | Nothing. This one is a rule |
| D13 | The side panel folds to icons while you code | The code gets the space. Names return when the pointer is there, and the full panel is one key away (⌘B) | Learners cannot find a place. A15 checks this |
| D14 | Project folders never download by themselves | A download can run other people's code. For .NET, whose tools need it once, it is a separate button that says it uses the network | Nothing planned |
| D15 | Streaks and daily quotas are not shown as a goal | The specification asks for it, and a missed day should cost nothing | The learner asks for them |

## Left out on purpose

- **A local language model.** The specification makes it optional. The tutor answers from lessons, messages and measured evidence, and says when it cannot.
- **An editor minimap.** The specification makes it optional, and it works against D09.

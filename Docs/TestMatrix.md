# Test results

This page is made from two saved outputs. No number was typed by hand.

- **Mac** is the result in [Evidence/acceptance-1.txt](Evidence/acceptance-1.txt): 1326 passed, 4 failed, 17 skipped. It was recorded on the MacBook **before** the Thread interface was added.
- **PC** is the current source on Windows 11, 29 December 2026: 960 passed, 229 failed, 30 skipped in the groups that finished. The output is in [Evidence/acceptance-pc.txt](Evidence/acceptance-pc.txt).

**The current source has not been built or tested on a Mac.** Run `Scripts/test`, then `Scripts/rebuild-and-open`, `Scripts/smoke` and `Scripts/journeys`.

The PC cannot run the Mac's process control, `git`, Node, Java or Ruby, and it uses stand-ins for the process and checksum parts, and Python's copy of SQLite. So a failure there is a question for the Mac, not yet a known fault in the app. It is also not proof that the app is fine.

## Automatic groups

| Group | What it checks | Mac, older source | PC, current source |
|---|---|---|---|
| A01 | First start, offline, with a tool missing | Passed | 3 passed, **2 failed** |
| A02 | Folder and file names with odd characters | Passed | 0 passed, **2 failed** |
| A03 | Python, C++ and Rust print 15, then 55; input cases | Passed | 13 passed |
| A04 | Three kinds of mistake, explained and undone | Passed | 15 passed |
| A05 | Thirty quick edits: only the newest answer counts | Passed | 3 passed, **2 failed** |
| A06 | Endless programs, floods, crashes, Stop, clean-up | Passed | 8 passed, **5 failed** |
| A07 | Nothing from outside runs before it is trusted | Passed | 12 passed, **4 failed** |
| A08 | Test Lab: verdicts, comparisons, repeatable cases | Passed | 11 passed, **1 failed** |
| A09 | Recordings: recursion, shared lists, an error, going back | Passed | 11 passed |
| A10 | Exam mode, and reviews around midnight and time zones | Passed | 15 passed |
| A11 | Closing mid-edit, conflicts, upgrade, backup and restore | Passed | 15 passed, **1 failed**, 1 skipped |
| A13 | Every lesson program and language sample | Passed | 76 passed, **2 failed**, 26 skipped |
| A17 | 14 bands: counts, order, families | Passed | 46 passed |
| A18 | When a band counts as passed | Passed | 10 passed |
| A19 | What is recommended next, and why | Passed | 11 passed |
| A20 | A solution you saw never counts as unseen | Passed | 3 passed |
| A21 | Eleven kinds of mistake, and “cause unknown” | Passed | 14 passed |
| A22 | Other correct answers are accepted | Passed | 7 passed |
| A23 | Finding a case that breaks a wrong program | Passed | 1 passed, **1 failed** |
| A24 | Interactive judge | Passed | 8 passed |
| A25 | Contest rules, ties, clock after a crash | Passed | 7 passed |
| A26 | Your own rating file | Passed | 7 passed |
| A27 | Changing graph against a slow, sure answer | Passed | 4 passed |
| A28 | A blind round hides every clue | Passed | 8 passed |
| A29 | Your correction changes what comes next | Passed | 6 passed |
| A30 | Honest speed comparison | Passed | 7 passed |
| A31 | Two learners, a guest, backup, import undone | Passed | 2 passed, **1 failed** |
| A32 | A whole month offline with a moved clock | Passed | 8 passed |
| A34 | Both inventories: no copies, gaps or leaks | Passed | 18 passed |
| A36 | Same wrong answer, two different next steps | Passed | 3 passed |
| A37 | Checks at once, next day, day 7, day 30 | Passed | 8 passed |
| A38 | Fixing a bug in a throwaway repository | Passed | 0 passed, **1 failed** |
| A39 | Judging a patch by its behaviour | Passed | 12 passed, **4 failed** |
| A40 | A fault with two things at once, and a clean stop | Passed | 9 passed |
| A41 | A failed upgrade is undone | Passed | 6 passed, **2 failed** |
| A42 | The queue that counted 4 in place of 2 | Passed | 10 passed |
| A43 | Capacity, failure budget, slow tail | Passed | 12 passed |
| A44 | An incident from first sign to follow-up | Passed | 19 passed |
| A45 | Four capstones and their change requests | Passed | 5 passed |
| A46 | Three scoring examples | Passed | 5 passed |
| A47 | One idea in a contest and in a product | Passed | 12 passed |
| A49 | Interview, and a patch with a false claim | Passed | 11 passed |
| A50 | Comparing with others: 0, 29 and 30 people | Passed | 6 passed |
| A51 | Upgrading a used record | Passed | 6 passed |
| PLAN | Weekly plan | Passed | 24 passed |
| PROJ | Whole project folders (new) | Not in the saved result | 12 passed, 1 skipped |
| SERV | Editor help and the debugger, with the real tools (new) | Not in the saved result | 11 passed, 1 skipped |
| SNIP | Editor snippets run in each language | Not in the saved result | 15 passed, **26 failed** |
| STEP | Recorded steps, each language | 4 failed | 364 passed, **70 failed**, 1 skipped |
| STEP2 | Recorded steps in C++ and Rust, on real exercises | Passed | 3 passed, **105 failed** |
| THREAD | Which line made which result (new) | Not in the saved result | 32 passed |
| VIS | Visual Lab against independent answers | Passed | 26 passed |

### Read this before you trust the PC column
- **Crashed or stopped:** none.
- **Failed:** A01, A02, A05, A06, A07, A08, A11, A13, A23, A31, A38, A39, A41, SNIP, STEP, STEP2. All of them passed in the saved Mac result, with two exceptions: SNIP is not in it, and STEP had four Java failures.
  - A08 and A23: the case generator uses a Unix timer that Windows does not have, so no cases were made.
  - A38, and the labs in A39 and A41: they start `/usr/bin/git`, which is not on this PC.
  - STEP and STEP2: the recorders for compiled languages write to a Unix channel, and the other languages are not installed. Python and SQL recordings passed.
  - A01, A07, A11 and A31: they expect tools in Mac folders, macOS paths, links and file permissions.
  - A13: Objective-C needs Apple's runtime, and fewer languages are installed here than the check expects.
  - SNIP: most tools are missing, and the memory check for C and C++ does not work the same way here. The Python part ran out of time while four compilers started at once. By itself it passed three times out of three.
  - A02, A05 and A06: command lines, cancelling and ending child programs. The stand-in for the Mac's process control does these differently. That is the likely cause, and it was not proven.

## Checks that open the window

These drive the real app. They need a Mac, and no saved result exists for them.

| Group | Check | What it covers |
|---|---|---|
| A10 | A10-exam | Exam mode closes every hint |
| A12 | `audit` inside the journeys | Names, keyboard and contrast. VoiceOver by hand is still to do |
| A14 | `Scripts/smoke` | The built app, opened the way Finder opens it |
| A15 | A15-find-your-way | Finding each place. A real beginner is still needed |
| A16 | A16-first-launch | First start: change, mistake, recovery |
| A33 | A33-advanced-workflow | From an unknown problem to a review a month later |
| A35 | A35-solve-and-build | One Solve and one Build task |
| A48 | A48-team-rehearsal | A team round alone is called a rehearsal |
| Extra | A52-visualizer | The Visualizer |
| Extra | A53-thread (new) | Results tied to their lines |

## Lessons, exercises, labs and projects

The content builder runs every reference program, checks that wrong programs are caught, and compares with a second, independent solution.

| What | Result on the PC |
|---|---|
| Bands B00 to B13 | 450 of 452 items confirmed |
| Exercise B13-E16 in C++ | Not confirmed. It needs a 128-bit division that the Windows compiler does not supply |
| Lesson B01-L04 | Confirmed when Python was set to UTF-8, as the app sets it |
| Labs and projects | 120 of 130 items confirmed |
| E03-X06, E06-X06, E08-X06, E10-X05, E10-X06, C01, C02, C03, C04, P04 | Not confirmed. They stopped on Windows differences. The builder on the Mac had marked them as confirmed |

## Screens

The 29 files of the interface were checked for type errors against hand-written descriptions of Apple's frameworks. The files changed for the Thread interface have no errors except seven in `App.swift`, in older lines that the descriptions cannot express. **This is weaker than a real build.** Expect that the first build on the Mac may still find something.

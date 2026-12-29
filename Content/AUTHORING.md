# Content author guide

You write original teaching content for a native Mac app that trains one motivated learner, Roshan, from zero to
3000+-level practice and to real engineering work. `build.py` executes everything you write. Read `authoring.py`
(the API) and `bands/b01_model.py` (the quality bar) before writing.

## Rules

1. Original work only. Never copy a problem, editorial or phrase from Codeforces, LeetCode, USACO, CSES or a book.
2. Every exercise is a different skill test. A changed number, story or language is not a new exercise.
3. The oracle must be derived differently from the solution (brute force, formula, exhaustive search), never a rewrite.
4. Every wrong solution is a mistake a real person makes, and the tests must catch it.
5. No placeholders, no filler, no padding to reach a word count. Never weaken build.py or edit files you do not own.
6. Voice: talk to one capable adult. Short sentences, plain words, actual values. No hype, no "simply", no exclamation marks.
7. No fabricated ratings or sources. `level` is an approximate internal target inside the band's range.

## Text format

Paragraphs, **bold**, *italic*, `code`, `-` and `1.` lists, tables, fenced code blocks. No headings, HTML, links, images or
LaTeX. Use Unicode maths: ≤ ≥ ≠ √ Σ ⊕ · ² ₁ O(n log n). In Python source, use raw strings (r""" """) for code
containing backslashes.

## Lessons: `lesson(...)`

- `first`: first encounter. One small everyday analogy, real values, one new term at a time, and where the analogy stops working.
  In B07+ use a concrete tiny instance instead of a childish analogy.
- `build`: inputs, outputs, a hand simulation (a table when state changes), the invariant, numbered pseudocode.
- `reason`: correctness, termination, time and space with assumptions, a counterexample or edge case, an alternative and its tradeoff,
  and a real difference between Python, C++ and Rust where one matters.
- `code`: a complete runnable program of 5–45 lines that prints something informative. `stdin` if it reads input.
- `lines`: why selected lines exist, and what breaks without them. `blanks`: 2–4 pieces to fill in, `(line, exact substring, hint)`.
- `mistake`: a near miss (full program, same stdin) with different output, its symptom and its repair.
- `checks`: 2–4 multiple-choice questions that catch real misconceptions. `card`: one recall question and answer.
- `skill`: one kebab-case skill id introduced by this lesson. Every exercise's `skill` must be taught by a lesson in this band or an earlier one.
- `prereqs`: lesson ids from this band or earlier bands. No cycles. `exit`: a guided exercise id. `transfer`: a transfer exercise id.

## Exercises: `exercise(...)`, 24 per band

| Ids | slot | Purpose |
|---|---|---|
| E01–E08 | guided | One per lesson, in lesson order. Practise the taught idea. |
| E09–E12 | debug or contrast | Two of each. `debug` gives a buggy `starter`. `contrast` gives a `flawed` program plus a `valid` input checker that prints `valid`. |
| E13–E18 | checkpoint | Sealed. New families the learner has not met. At least three families, none reused from E01–E12. |
| E19–E21 | transfer | Sealed. The idea in a structurally different setting. New families. |
| E22–E24 | reserve | Sealed reassessment. New families. |

- Sealed titles and statements must not name or hint at the technique.
- All programs read stdin and write stdout. Python 3 standard library only. Solutions must finish each test within 5 seconds in CPython.
- `samples`: 1–2 inputs. `tests`: chosen edge cases. `gen`: a lambda or function `(rng, i) -> str`, small enough for the oracle, and
  `n` between 8 and 14. Make small dense inputs so collisions and ties happen. Add at most two larger inputs. Keep all inputs under 60 KB in total.
- `hints`: exactly six, in order: clarify the goal; smallest revealing example; the invariant or key fact; data structure and reason;
  pseudocode; minimal partial code. Never the full solution.
- `proof`: a real argument. `complexity`: with assumptions. `failure`: the most common wrong turn. `transfer_q`: changes one assumption.
- Nonunique answers: give `checker`, Python source defining `check(inp, out, expected) -> bool`. It must reject malformed output without crashing
  and must accept both the solution's and the oracle's output.
- `float_tol=1e-6` for real-valued answers.
- `cpp` and `rust`: only on the exercises you are asked to make trilingual. Idiomatic, safe integer widths, correct for the full constraints.

## Labs: `lab(...)`, 6 per engineering strand, ids `E05-X01` … `E05-X06`

Slots in order: `reading`, `implement`, `repair`, `testdesign`, `unassisted`, `transfer`. `transfer` uses a different codebase and domain.

- `ticket`: who is affected, what they see, how to reproduce or observe it, and the constraints. Realistic, at least 40 words.
- `files`: a small believable codebase (usually 2–6 files, 60–250 lines in total). `editable`: what the learner may change.
- `visible` and `heldout`: Python scripts run as `python3 _check.py` inside the lab folder. Print one line per check, `PASS name` or
  `FAIL name: reason`, and exit 1 if anything fails. Never crash with a traceback: catch exceptions and report them as FAIL. Held-out checks cover behaviour
  the ticket implies but the visible checks do not. Any correct implementation must pass, so test behaviour and never source text.
- Determinism: no sleeps, wall-clock assertions, network, or random without a seed. Use injected clocks, manual schedules, `socket.socketpair()`,
  in-memory or temp-file SQLite. `/usr/bin/clang++`, `rustc`, `swiftc` and `git` may be used from a check through subprocess. The home folder is off limits.
- `testdesign`: the learner writes tests or a measurement in one file. The held-out check runs it against a correct implementation and at least three mutants.
- `questions` (`reading` needs 4–6; others may use 1–2 predictions): `(id, question, answer, why)` or `(id, question, answer, why, [options])`. Prefer options.
  Answers must be exact and derivable from the files. A reading lab may set `visible=None, heldout=None, solution={}, wrong=[]`, and `editable=[]`.
- `wrong`: at least one plausible patch that passes the visible check or looks right but fails the held-out check.
- `dims`: only the rubric dimensions really tested: requirements, correctness, testing, design, reliability, performance, communication.
- `hints`: 4–6, progressive. `notes`: instructor notes with the reasoning, alternative valid solutions and what to look for.

## Working method

Write files in pieces and validate often: `python3 build.py --only b04` (add `--native` when you have C++ or Rust). Fix the content, not the checker, unless
the checker is clearly wrong, in which case report it. Split a large band over files such as `b04_a.py`, `b04_b.py`; `--only b04` loads them all.
Done means: 0 errors for your prefixes. Then reread your weakest three items as the learner would, and improve them.
Report back in under 150 words: counts, trilingual ids, anything you could not verify. Do not paste content.

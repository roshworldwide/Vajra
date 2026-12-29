"""C04 maintain someone else's product. The starter, the solution and the checks are in the c04_* modules next to this file."""
import hashlib
import json

from authoring import _d, project
from projects.c01_kit import KIT, swap
from projects.c04_checks import CHECKS
from projects.c04_solution import MAINTENANCE, SOLUTION
from projects.c04_starter import FILES

# Files that some milestone has to change. Everything else stays as it is from the first to the last day.
FREE = {"README.md", "CHANGELOG.md", "try.py", "vendor/tabular.py", "vendor/VENDORED.md"} | {
    f"cafe/{name}.py" for name in ("__init__", "dates", "model", "storage", "config", "intake", "schedule", "listing", "reports", "cli")}
START = {path: hashlib.sha256(_d(text).encode()).hexdigest() for path, text in FILES.items()}
FROZEN = {path: digest for path, digest in START.items() if path not in FREE}
OLD_CHANGES = _d(FILES["CHANGELOG.md"])
OLD_CHANGES = hashlib.sha256(OLD_CHANGES[OLD_CHANGES.index("## 2.3.0 (2026-09-12)"):].rstrip().encode()).hexdigest()


def check(name, world=True):
    text = KIT + (CHECKS["world"] if world else "") + CHECKS[name]
    return text.replace("@FROZEN@", json.dumps(FROZEN)).replace("@START@", json.dumps(START)).replace("@CHANGELOG@", OLD_CHANGES)


project(
    id="C04", kind="capstone", title="Maintain someone else's product", minutes=1080, timeout=40,
    prereqs=("E01-L03", "E02-L01", "E02-L02", "E02-L04", "E03-L02", "E10-L04", "E12-L03"),
    story="""
    On Saturdays the old school kitchen becomes a repair café. People bring toasters, walking frames and teddy bears, and a small program at the door decides who is next, prints the labels, and counts for the town at the end of the month. Three people have looked after it before you. The last one, Nadja, left in September. There is nobody you can ask.

    What you have is what she left: the code, its tests, two years of releases, a log from a real Saturday, and a folder with issues. Two of them contradict each other. One describes a fault that nobody has understood. The town library reads the same file with an older release and cannot change that before January. A new helper has sent in a patch, with good intentions.

    Nothing here is meant to be rewritten. Your work is good if on the next Saturday three things are better, everything else is exactly as it was, and the person after you finds their way faster than you did.
    """,
    constraints="""
    - Read `README.md`, `CONTRIBUTING.md` and `docs/format.md` before you change anything. The seven rules in `CONTRIBUTING.md` are part of every check.
    - Files that have nothing to do with a task stay as they are, to the last character. This includes the issues, the logs, the data, the released archive, the tests that are there, and the label.
    - `cafe.cli.run(argv, out)` is the way in for the checks. It returns 0, or 2 if something was refused.
    - Release 2.3.0 is packed in `releases/cafe-2.3.0.json`. The checks unpack it and compare its answers with yours.
    - Try things on a copy. `try.py` does that for you, and in a terminal you can give `--data` another path. `data/items.json` stays as it is.
    - Nobody has written down what this program does badly. If you notice something, make a note of it. You will need it in the last milestone.
    - Python 3.9 or newer, standard library only, no network.
    """,
    files=FILES,
    milestones=[
        dict(title="Find your way", kind="write", check=check("m1", world=False), brief="""
        Spend the first hour reading, not typing. Run `try.py`. Follow one command from `cafe/cli.py` down to the file and back. Then write `docs/map.md` for yourself, with these lines:

        - `Module that writes the data file:` and `Modules that import tabular:` names from `cafe/`
        - `A field that 2.3.0 does not know:` what happens to a file that has one
        - `Place for new data that 2.3.0 keeps:` the name of a field
        - `Open issues:` and `Issues that contradict each other:` numbers
        - `Who opens our file with an older release:`
        - `Items in data/items.json:`, `Paused items in data/items.json:`, `Lines on a label:` and `Tests today:` numbers

        A value can be a list such as `one, two`.
        """),
        dict(title="The part is here and nobody is called", kind="repair", check=check("m2"), brief="""
        Issue 41, without a guide. Tomas describes two things that went wrong on 3 October, and Mara has attached `logs/desk-2026-10-03.log`. Reproduce them before you change a line. They have one cause, and it does damage in more places than the two in the issue. Find those as well.

        Afterwards this is true:

        - An item that waits for a part is called from the day that was meant, and not a day earlier. This holds for everything that `pause`, `--today` and the others accept today, and for files that exist already. Nobody will edit those by hand.
        - What depends on a day is right too: who came first, and what the report counts.
        - A day that does not exist is refused with the same words as before.
        - All other answers and the file are the same as with 2.3.0.

        Keep the change small: at most three modules in `cafe/`. Put your tests into a new file in `tests/`. At least one of them has to fail with the old program. The check tries that.

        Write `docs/fix-41.md` with the lines `Cause:`, `Also wrong because of it:` and `Why the tests did not notice:`.
        """),
        dict(title="Two people, one wish and its opposite", kind="write", check=check("m3", world=False), brief="""
        Mara wants items with a date to be called first (33). Tomas wants that nobody overtakes, ever (35). Both have good reasons, and both will read what you decide. The library (36) and the label printer (29) have no wishes, but they set limits.

        Decide with the rules in `CONTRIBUTING.md`, and write `docs/decision-needed-by.md` before you write code:

        - `Asked for by:` and `Objection by:`
        - `Default order:` what `next NAME` does when nobody asks for anything
        - `Way to get the other order:`
        - `Where the date is stored:` and `Who would be locked out by a new field:`
        - `On the label:` what changes there, and why
        - `Not granted:` the part of a wish that is not met, in a sentence that the person can accept
        - `Look at it again:` when
        """),
        dict(title="Needed by Thursday", kind="change", check=check("m4"), brief="""
        Build what you have decided.

        - `add ... --needed-by 2026-10-08` stores a date. It is checked like every other date.
        - `next NAME --needed-first`: of the items that this person could get now, those that are needed today, within the next seven days, or before today come first. The earliest day comes first, and with the same day whoever arrived first. If there are none, the usual order applies. On 3 October the 10th still counts, and the 11th does not.
        - `next NAME` without the option works exactly as before, also if there are items with a date.
        - `list --needed` adds a last column with the title `needed by`. The usual `list` does not change.
        - `show ID` has the line `needed by: 2026-10-08` for an item with a date, and nothing new for the others.
        - The label stays as it is.
        - Release 2.3.0 opens the file, works on it and saves it, and afterwards the dates are still there.

        Add tests in a new file. The check tries them on a copy in which `next` always calls needed items first, and on one in which the option does nothing. Both times at least one test has to fail, so the tests go through `cafe.cli.run`.
        """),
        dict(title="A library with other habits", kind="change", check=check("m5"), brief="""
        Issue 40. `incoming/tabular-2.0/` has the new version and its list of changes. Take it over.

        - Before you begin, keep the output of `list` and of a few reports. Afterwards every character is the same. This includes a month in which nothing came in, an empty list, and notes with a line break. Two programs outside this house read these texts.
        - `vendor/tabular.py` is replaced as a whole. It is not edited, also not to make the change easier.
        - `vendor/VENDORED.md` has the new `version:` and `sha256:`. `shasum -a 256 vendor/tabular.py` prints the sum, and so do two lines with `hashlib`.
        - Two modules use tabular today, so this change has to be made twice. Next time it should be once: exactly one module in `cafe/` imports it.

        `list --needed` looks as it did after the last milestone.
        """),
        dict(title="A patch from Ivo", kind="diagnose", check=check("m6"), brief="""
        Ivo has been here for two Saturdays and has sent patch 52: `review/patch-52.md` says why, `review/patch-52.diff` says what, and `review/patched/search.py` is the complete new file. It does what issue 38 asks for. It also has two real defects, and it changes something that has nothing to do with the issue.

        Show the defects instead of claiming them. Write `review/reproduce_52.py`:

        - It gets the path of a `search.py` and loads it. Without a path it takes `review/patched/search.py`.
        - It calls `find(items, text)` with items from `cafe.model` and prints one line that starts with `DEFECT` for each problem that it sees. It ends with 1 if there was one, and with 0 if not.
        - The check gives it other versions as well: some with only one of the two defects, one with none, and today's `cafe/search.py`. Good code must not be blamed. Finding text without regard to capitals is the purpose and not a defect, and the search of today is right in its own way.

        Then answer Ivo in `docs/review-52.md`, with the lines `Verdict:`, `Purpose of the patch:`, `Defect 1:` and `Defect 2:` (when it happens, and what somebody at the desk would see), `Outside the purpose:`, `Good:` and `Next step:`. Write it so that Ivo sends a second patch.

        Do not merge anything. `cafe/search.py` and the label stay as they are.
        """),
        dict(title="Rehearse the way back", kind="release", check=check("m7"), brief="""
        A release that you cannot take back is a bet. Before you release 2.4.0, show that the desk can return to 2.3.0 with a file that the new release has already written to.

        Write `tools/rehearse.py`. It gets the path of a data file, and without one it takes `data/items.json`. On a copy in a temporary folder it does this:

        1. The new release takes in one item with a needed-by date.
        2. Release 2.3.0, unpacked from the archive in `releases/`, opens this file and takes in one more item.
        3. The new release opens the file again, and the script looks at what is left.

        It prints at least these lines, here with the values for our own file:

        - `Items at the start: 19`
        - `Old release opens the file: yes`
        - `Items at the end: 21`
        - `Needed-by dates kept: 1 of 1` with all dates that were in the file before step 2
        - `Rehearsal: passed`

        If an item or a date is lost, if a release refuses the file, or if the file cannot be read at all, the last line is `Rehearsal: failed` and the script ends with 1. Otherwise it ends with 0. The original and the project folder do not change. The check also uses archives that are broken on purpose, because a rehearsal that always passes is worth nothing.

        Write `docs/rollback.md` for somebody who has never seen this folder: `When:`, `Who decides:`, `Step 1:`, `Step 2:`, `Step 3:`, `What stays:`, `What is missing then:` and `Rehearsed with:` (the number of items at the start). First the data are safe, then the old release comes back, and then somebody looks whether it worked.
        """),
        dict(title="Release 2.4.0", kind="release", check=check("m8"), brief="""
        - The command `version` answers `2.4.0`.
        - `CHANGELOG.md` has a section for 2.4.0 at the top that names the issues. What is below stays as it is.
        - `README.md` shows `--needed-by`, `--needed-first` and `list --needed`.
        - `python3 tools/release.py`, or the Run button on this file, packs `releases/cafe-2.4.0.json`. If you change something afterwards, pack again. `published.txt` stays as it is, that line is added when the release has left the house.

        `docs/release-2.4.0.md` is for four kinds of readers who do not read code. It has these lines:

        - `Fixed:` what was wrong, as somebody at the desk has seen it
        - `Numbers that change:` the town has reports on paper. Compare `report 2026-09` with 2.3.0 and with your version
        - `New:`
        - `Stays the same:` for Tomas, and for the programs that read our texts
        - `For the library:`
        - `Not in this release:` a wish that is still open
        - `Way back:`
        """),
        dict(title="What you would have liked to know", kind="release", check=check("m9"), brief="""
        You arrived without a handoff. Write the one that you would have needed: `docs/handoff.md`.

        - `Issue 33:`, `Issue 35:`, `Issue 36:`, `Issue 38:`, `Issue 40:` and `Issue 41:` each with `open` or `done` and what the next person should know
        - `Do first:` and `Do not touch:`

        Then the honest part. Every program has limits, and so does this one, and none of them is written down anywhere. Look for them as you looked for the defects in the patch: ask what the program takes for granted, and try the opposite. Describe at least two that you have found yourself, each with three lines:

        - `Limit:` what the program does, and what that means for people
        - `Command:` a command that shows it, beginning with `python3 -m cafe.cli`. Several can be joined with `&&`. It runs in a copy of the project folder, so `--data data/items.json` is safe here
        - `Shows:` a piece of the output that proves it

        The check runs your commands and looks for these pieces. Whether a limit matters is for you to judge. The reference solution has a list to compare with, and yours may well hold something that is missing there.

        Do not repair the limits now. A release with surprises is not a release.
        """),
    ],
    solution=SOLUTION,
    design_choices="""
    **Where do you repair a wrong date?**

    - *Where it is typed.* The file stays clean from now on. The cost: files that exist already stay wrong, and nobody notices until October.
    - *Where dates are compared.* Old files work. The cost: every comparison has to remember it, and there are more of them than you think.
    - *At both doors.* A date gets its form when it is typed and when an item is read. Everything in between can rely on it. The cost is that opening and saving an old file changes how some dates are written.

    **How do you store something new in a shared file?**

    - *A new field.* Clear and easy to find. It locks out every older release, because 2.3.0 refuses fields that it does not know.
    - *A new format number.* Honest if the change is large. It has the same effect on the library, and it needs a date that all agree on.
    - *The place that is meant for it.* `extra` keeps the old release working. The price is that no old release can check what is in there, and that a spelling mistake in a name stays unseen.

    **A default or an option?** Mara's wish as the default would help people with an appointment and break what everybody in the room can see and check. An option costs a habit: somebody has to type it. A setting for each repairer would be a third way. It hides the difference, and then nobody knows why two tables work in different orders.

    **Adapt the callers, or put a layer in front?** With two callers you could change both. A small module of your own keeps the habits of the old version in one place, and the next change happens there. It is worth it because the output is a promise to others. For a library that is used once and whose output nobody reads, the layer would be ballast.

    **Merge and repair, or send back?** You could fix Ivo's patch in ten minutes. The program would be better on Saturday, and Ivo would have learned that somebody else finishes the work. Sending it back takes a week and may win you a colleague.
    """,
    debugging="""
    - **You cannot reproduce the fault.** Type exactly what is in the log, with the same day. Then compare what the people meant with what the file holds. `show ID` helps.
    - **The answers look the same, but the check says they differ.** Print both with `repr()`. Spaces at the end of a line and the last line break cannot be seen otherwise.
    - **Something works in your folder and not with 2.3.0.** Unpack the old release with `python3 tools/release.py unpack 2.3.0 some/folder`, go there, and run the same command with the same data file.
    - **An import finds the wrong program.** Two folders contain a package called `cafe`. Print `cafe.__file__`. In a script that compares releases, each one needs its own process.
    - **A file has changed that you never touched.** Look into the history of the project. An editor that tidies up while saving, or a command without `--data`, are the usual reasons.
    - **Your reproduction script blames good code.** Run each of your probes against today's search first. A probe that fails there tests your taste and not a defect.
    """,
    refactor="""
    The strongest wish in this project is to tidy up, and the rules forbid most of it. Make a list instead of a change. For each entry write down what it costs to leave it, who would notice the difference, and which test would have to exist first.

    One place earned its change: the tables. Two modules knew a library whose habits had become a promise to other people. After the change one module knows it, and its first lines say which habits are ours. Look at your own version. Would the next person understand from that module alone why the output has to stay as it is?
    """,
    extensions=[
        "**Ivo's second patch.** Write the version of `find` that you would accept: capitals make no difference, signs mean themselves, and a changed note is found at once. Your own reproduction script is its first test.",
        "**One of your limits.** Choose the one that hurts people most and write an issue for it, with a way to see it, a proposal, and what the library would notice. Then build it as release 2.5.0.",
        "**January.** The library changes to the new release. Plan the step from `extra` to a proper field: which release reads both, which one writes the new form, and when may the old form be forgotten?",
        "**A quieter Monday.** Write a small script that the next maintainer can run in one go: tests, comparison with the last release, rehearsal of the way back, and one line for each result.",
        "**Another language.** Write a small program in C++ or Swift that reads the data file and prints the report, byte for byte the same.",
    ],
    rubric={
        "requirements": "The decision note uses the rules of the house and names whose wish is not met. The release note tells the town that numbers for past months can change.",
        "correctness": "Both faults of issue 41 and the report have one repair, for typed dates and for old files. The new order holds at its boundaries, also at the end of a month.",
        "testing": "Each repair and each new option has a test that fails without it. The reproduction script tells defects from differences and blames no good version.",
        "design": "The change is as small as the fault. One module knows the table library, and new data goes to the place that older releases leave alone.",
        "reliability": "An older release opens, changes and saves the file without a loss. The rehearsal fails when it should, and it never touches the original.",
        "performance": "The learner can say what Ivo's index would have saved with twenty items and with 5,000, and why it was not worth a wrong answer.",
        "communication": "The review is friendly, exact and useful to a beginner. The handoff names limits that can be seen with one command, and the way back can be followed by a stranger.",
    },
    wrong=[
        ("repairs dates only when they are typed, so old files stay wrong", swap(SOLUTION, "cafe/model.py", (
            "        if getattr(item, name):\n            setattr(item, name, dates.check(getattr(item, name)))\n", "        assert dates and hasattr(item, name)\n"))),
        ("stores the new date in a field of its own, so 2.3.0 refuses the file", swap(SOLUTION, "cafe/model.py", (
            "        return asdict(self)\n", '        data = asdict(self)\n        if "needed_by" in data["extra"]:\n            data["needed_by"] = data["extra"].pop("needed_by")\n        return data\n'),
            ("    unknown = set(data)", '    if "needed_by" in data:\n        data["extra"]["needed_by"] = data.pop("needed_by")\n    unknown = set(data)'))),
        ("calls needed items first for everybody", swap(SOLUTION, "cafe/cli.py", ("today, args.needed_first)", "today, True)"))),
        ("takes over tabular 2.0 together with its new habits", swap(SOLUTION, "cafe/tables.py", (
            'return tabular.render(columns, cells, gap="  ") + "\\n"', "return tabular.render(columns, cells)"))),
        ("prints the new date on the label", {**SOLUTION, "cafe/labels.py": swap(FILES, "cafe/labels.py", (
            "short_name(item.visitor), item.kind]", 'short_name(item.visitor), f"{item.kind} {item.extra.get(\'needed_by\', \'\')}"]'))["cafe/labels.py"]}),
        ("merges the patch of the second contributor as it is", {**SOLUTION, "cafe/search.py": FILES["review/patched/search.py"]}),
        ("sees only one of the two defects in the patch", swap(SOLUTION, "review/reproduce_52.py", (
            'if got != ["R-002"]:', "if not isinstance(got, list):"))),
        ("rehearses the way back without looking at the result", swap(SOLUTION, "tools/rehearse.py", (
            "safe = safe and good", "safe = safe and value is not None"))),
    ],
    maintenance=dict(check=check("maint"), solution=MAINTENANCE, brief="""
    A letter has arrived. Ana Lindt had things repaired here and asks that her name and her phone number are removed. She has a right to that. The town still wants its numbers for past months.

    Add the command `forget PHONE`, for example `forget "+49 30 5550 101"`:

    - The phone number says who it is, because two visitors can have the same name. Spaces, hyphens, slashes and brackets in a number make no difference. A part of a number is another number.
    - In each item of this person the visitor becomes `removed`, and the phone becomes empty. In the name of the thing, the note and the history of these items, her full name and her number are replaced by the word `removed`, whatever the capitals and however the number was typed.
    - The number also disappears from the texts of other people's items. Her name stays there, since it may belong to somebody else.
    - Afterwards no file next to the data file holds her name or her number in connection with her items, and no older state of the file remains.
    - The reports for all months are the same as before, and so are the items of everybody else.
    - The answer is `removed from 3 items`, without the name or the number. A number that belongs to nobody changes no item, and the answer is `removed from 0 items`. So is the answer to the same request made again. Without a number the command is refused.
    - If one of her things is not finished yet, we still need to reach her. Then the command is refused, starting with `cannot:` like every refusal, the answer names the items that are still here, and nothing changes.
    - The library can still open the file with 2.3.0.
    """),
)

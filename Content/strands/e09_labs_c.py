"""E09-X06: a snapshot test that was tamed until it could not see anything."""
from authoring import lab
from strands.e05_harness import HARNESS

EXPORT_DOC = r'''
"""The weekly programme of a radio station as plain text. Newspapers print it.

export(shows, made_at, machine)
    shows   a list of (day, start, title, hosts), for example
            ("Mon", "07:30", "Early Birds", ["Ola", "Pim"])

The text has these lines:
    made 2031-05-04 08:12 on studio-3, run 7f3a91
        Who made the file and when. The run number has six digits from 0-9 and a-f.
        It tells two runs apart, so this line may be different each time.
    Mon 07:30  Early Birds  with Ola, Pim
        One line for each show, from Monday to Sunday, then by start, then by title.
        Hosts stand in the order of the show: the first one leads it. A name that is
        listed twice is printed once. A show without hosts has no "with" part.
    hosts: Ola, Pim, Zed
        The last line. All hosts of the week, each once, in alphabetical order.

Apart from the first line, the same shows give the same text on every run and on
every computer, in whatever order the list `shows` arrives.
"""
import random

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

'''

EXPORT_OLD = EXPORT_DOC + r'''
def export(shows, made_at, machine):
    lines = [f"made {made_at} on {machine}, run {random.getrandbits(24):06x}"]
    everybody = set()
    for day, start, title, hosts in sorted(shows, key=lambda show: DAYS.index(show[0])):
        names = set(hosts)
        everybody |= names
        lines.append(f"{day} {start}  {title}" + (f"  with {', '.join(names)}" if names else ""))
    lines.append("hosts: " + ", ".join(everybody))
    return "\n".join(lines) + "\n"
'''

EXPORT_SOL = EXPORT_DOC + r'''
def export(shows, made_at, machine):
    lines = [f"made {made_at} on {machine}, run {random.getrandbits(24):06x}"]
    everybody = set()
    for day, start, title, hosts in sorted(shows, key=lambda show: (DAYS.index(show[0]), show[1], show[2])):
        names = list(dict.fromkeys(hosts))      # each name once, in the order of the show
        everybody.update(names)
        lines.append(f"{day} {start}  {title}" + (f"  with {', '.join(names)}" if names else ""))
    lines.append("hosts: " + ", ".join(sorted(everybody)))
    return "\n".join(lines) + "\n"
'''

SNAP_DOC = r'''
"""Snapshot tests: compare a text with an approved one that a person has read.

clean(text)
    Replaces the three changing parts of the first line by fixed words:
        made <time> on <machine>, run <run>
    This happens only in line 1, and only if the line has exactly the form that
    export.py describes. Every other character of the text stays.
compare(approved, actual)
    Cleans both texts and compares them line by line, by position. Returns a list of
    (line number, approved line, actual line) for all lines that differ. The first line
    has the number 1. If one text is shorter, its missing lines are None.
check(path, text, update=False)
    Returns compare(approved text in the file, text). It writes nothing.
    With update=True it saves the cleaned text as the new approved text and returns [].
    If there is no file and update is False, it raises FileNotFoundError. A text that
    nobody has read must not count as approved.
"""
import os
import re

'''

SNAP_OLD = SNAP_DOC + r'''
def clean(text):
    # everything with digits changed all the time, so it is masked
    text = re.sub(r"[0-9a-f]*[0-9][0-9a-f]*", "#", text)
    # the hosts came in a different order each time, and so did the shows
    return "\n".join(sorted(" ".join(sorted(re.findall(r"[\w#]+", line))) for line in text.split("\n")))


def compare(approved, actual):
    pairs = zip(clean(approved).split("\n"), clean(actual).split("\n"))
    return [(number, old, new) for number, (old, new) in enumerate(pairs, 1) if old != new]


def check(path, text, update=False):
    if update or not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return []
    with open(path, encoding="utf-8") as f:
        return compare(f.read(), text)
'''

SNAP_SOL = SNAP_DOC + r'''
from itertools import zip_longest

FIRST_LINE = re.compile(r"made \d{4}-\d\d-\d\d \d\d:\d\d on \S+, run [0-9a-f]{6}")


def clean(text):
    first, newline, rest = text.partition("\n")
    if FIRST_LINE.fullmatch(first):
        first = "made <time> on <machine>, run <run>"
    return first + newline + rest


def compare(approved, actual):
    pairs = zip_longest(clean(approved).splitlines(), clean(actual).splitlines())
    return [(number, old, new) for number, (old, new) in enumerate(pairs, 1) if old != new]


def check(path, text, update=False):
    if update:
        with open(path, "w", encoding="utf-8") as f:
            f.write(clean(text))
        return []
    with open(path, encoding="utf-8") as f:         # a missing file is an error, not an approval
        return compare(f.read(), text)
'''

WEEK = r'''
"""One week of the station, for the test and for your own experiments."""

SHOWS = [
    ("Mon", "07:30", "Early Birds", ["Ola", "Pim"]),
    ("Sat", "17:30", "Football Hour", ["Zed", "Ana", "Pim"]),
    ("Mon", "19:00", "Jazz Cellar", ["Ida"]),
    ("Sat", "17:30", "Board Games", []),
    ("Sun", "09:00", "Slow Morning", ["Ola", "Kai", "Ola"]),
]
'''

TEST = r'''
"""The station's snapshot test. Run: python3 test_export.py [update]"""
import sys

from export import export
from snapshot import check
from week import SHOWS

text = export(SHOWS, "2031-05-04 08:12", "studio-3")
differences = check("approved.txt", text, update="update" in sys.argv)
for number, old, new in differences:
    print(f"line {number}\n  approved: {old}\n  now:      {new}")
sys.exit("the programme has changed" if differences else 0)
'''

APPROVED = r'''
made 2031-04-27 08:05 on studio-1, run 0c41d2
Mon 07:30  Early Birds  with Ola, Pim
Mon 19:00  Jazz Cellar  with Ida
Sat 19:30  Board Games
Sat 19:30  Football Hour  with Zed, Ana, Pim
Sun 09:00  Slow Morning  with Ola, Kai
hosts: Ana, Ida, Kai, Ola, Pim, Zed
'''

HELP = r'''
import os, random, re, subprocess, sys, tempfile
export, snapshot, week = use("export"), use("snapshot"), use("week")
WHEN, WHERE = "2031-05-04 08:12", "studio-3"
GOOD = """made 2031-05-04 08:12 on studio-3, run 7f3a91
Mon 07:30  Early Birds  with Ola, Pim
Mon 19:00  Jazz Cellar  with Ida
Sat 17:30  Board Games
Sat 17:30  Football Hour  with Zed, Ana, Pim
Sun 09:00  Slow Morning  with Ola, Kai
hosts: Ana, Ida, Kai, Ola, Pim, Zed
"""
OTHER_RUN = GOOD.replace("05-04 08:12 on studio-3, run 7f3a91", "06-11 23:59 on laptop.local, run 00beef")

def body(text):
    return text.split("\n", 1)[1]

def fresh(seed):
    """The export of a new process. Python arranges sets differently for each hash seed."""
    code = "from export import export; from week import SHOWS; print(export(SHOWS, '2031-05-04 08:12', 'studio-3'), end='')"
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env={**os.environ, "PYTHONHASHSEED": str(seed)})
    if r.returncode:
        raise RuntimeError(r.stderr[-200:])
    return r.stdout
'''

lab(
    id="E09-X06", slot="transfer", title="The programme that no test was reading", family="e09-snapshot-discipline", skill="flaky-tests", minutes=95,
    objective="Remove the causes of a noisy snapshot test, mask only what may really change, and make every real change visible again.",
    ticket="""
    A radio station sends its weekly programme to newspapers. Last week the football show was printed at 17:30, but it starts at 19:30. Hundreds of people switched on two hours early. A snapshot test compares the text with an approved one. It was green.

    The history explains it. At first the test was red on every run, because the names stood in a new order each time. Somebody then changed the test until it was quiet. Now it masks every number and sorts all words and lines, so it cannot see a wrong time or a new main host. It also approves a missing file by itself.

    Repair it at the cause. `export.py` must give the same text for the same shows, and `snapshot.py` must mask only what its contract names. Both contracts stand at the top of the files. Newspapers read the text, so its format must not change in any other way. When you are done, `python3 test_export.py` should be red and show the two lines with the wrong time. The data in `week.py` is wrong, and the editors will correct it themselves.
    """,
    files={"export.py": EXPORT_OLD, "snapshot.py": SNAP_OLD, "week.py": WEEK, "test_export.py": TEST, "approved.txt": APPROVED},
    editable=["export.py", "snapshot.py"],
    visible=HARNESS + HELP + r'''
@case("two new processes write the same programme")
def _():
    a, b = body(fresh(1)), body(fresh(2))
    if a != b:
        line = next((x, y) for x, y in zip(a.split("\n"), b.split("\n")) if x != y)
        return f"the same shows gave {line[0]!r} and {line[1]!r}"

@case("another run on another computer is no difference")
def _():
    got = snapshot.compare(GOOD, OTHER_RUN)
    if got:
        return f"only time, computer and run number differ, but compare reports {got}"

@case("a wrong start time is a difference")
def _():
    got = snapshot.compare(GOOD, GOOD.replace("Sat 17:30  Football", "Sat 19:30  Football"))
    want = [(5, "Sat 17:30  Football Hour  with Zed, Ana, Pim", "Sat 19:30  Football Hour  with Zed, Ana, Pim")]
    if got != want:
        return f"expected one difference in line 5, got {got}"

done()
''',
    heldout=HARNESS + HELP + r'''
@case("ten new processes write exactly the promised text")
def _():
    for seed in range(10):
        got = fresh(seed)
        if body(got) != body(GOOD):
            line = next(((x, y) for x, y in zip(body(got).split("\n"), body(GOOD).split("\n")) if x != y), ("the length", "differs"))
            return f"hash seed {seed}: got {line[0]!r}, the contract says {line[1]!r}"

@case("the order of the list of shows does not matter")
def _():
    rng = random.Random(3)
    for _i in range(50):
        shows = list(week.SHOWS)
        rng.shuffle(shows)
        got = export.export(shows, WHEN, WHERE)
        if body(got) != body(GOOD):
            return f"for the order {[s[2] for s in shows]} the text changed"

@case("the first host stays first, and nobody is printed twice")
def _():
    got = export.export([("Tue", "10:00", "Talk", ["Yan", "Bea", "Yan", "Ada", "Bea"])], WHEN, WHERE).split("\n")
    if got[1:3] != ["Tue 10:00  Talk  with Yan, Bea, Ada", "hosts: Ada, Bea, Yan"]:
        return f"got {got[1:3]}"

@case("the first line still tells two runs apart")
def _():
    lines = {export.export(week.SHOWS, WHEN, WHERE).split("\n")[0] for _i in range(6)}
    bad = [x for x in lines if not re.fullmatch(r"made 2031-05-04 08:12 on studio-3, run [0-9a-f]{6}", x)]
    if bad:
        return f"the first line is {bad[0]!r}"
    if len(lines) == 1:
        return "six runs have the same run number"

@case("the shows of the caller stay as they were")
def _():
    shows = [("Sun", "09:00", "B", ["x", "a", "x"]), ("Mon", "09:00", "A", ["b"])]
    export.export(shows, WHEN, WHERE)
    if shows != [("Sun", "09:00", "B", ["x", "a", "x"]), ("Mon", "09:00", "A", ["b"])]:
        return f"the list is now {shows}"

@case("clean changes the first line and nothing else")
def _():
    want = "made <time> on <machine>, run <run>\n" + body(GOOD)
    got = snapshot.clean(GOOD)
    if got != want:
        return f"got {got[:160]!r}"

@case("a title that looks like the first line is not masked")
def _():
    a = GOOD.replace("Jazz Cellar", "made 2031-05-04 08:12 on studio-3, run 7f3a91")
    b = GOOD.replace("Jazz Cellar", "made 1999-01-01 00:00 on studio-9, run aaaaaa")
    if len(snapshot.compare(a, b)) != 1:
        return f"line 3 has a different title, compare gave {snapshot.compare(a, b)}"

@case("a first line in another form is a difference")
def _():
    for line in ("made 2031-05-04 08:12 on studio-3", "made yesterday on studio-3, run 7f3a91",
                 "made 2031-05-04 08:12 on studio-3, run 7f3a91 (draft)", "made 2031-05-04 08:12 on studio-3, run XYZ"):
        text = line + "\n" + body(GOOD)
        got = snapshot.compare(GOOD, text)
        if len(got) != 1 or got[0][0] != 1 or got[0][2] != line:
            return f"the first line is {line!r}, compare gave {got}"

for name, change in (("another main host", lambda t: t.replace("Zed, Ana, Pim", "Ana, Zed, Pim", 1)),
                     ("a run number inside a title", lambda t: t.replace("Slow Morning", "Slow Morning 7f3a91")),
                     ("a letter in another case", lambda t: t.replace("Board Games", "Board games")),
                     ("one more space", lambda t: t.replace("Jazz Cellar  with", "Jazz Cellar   with"))):
    @case("notices " + name)
    def _():
        got = snapshot.compare(GOOD, change(OTHER_RUN))
        if len(got) != 1:
            return f"one line has changed, compare gave {got}"

@case("notices lines that are missing or new at the end")
def _():
    short = "\n".join(GOOD.split("\n")[:-2]) + "\n"
    last = "hosts: Ana, Ida, Kai, Ola, Pim, Zed"
    got = snapshot.compare(GOOD, short), snapshot.compare(short, GOOD)
    if got != ([(7, last, None)], [(7, None, last)]):
        return f"line 7 is missing in one text, compare gave {got}"

@case("a missing file is not approved by itself")
def _():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "new.txt")
        try:
            got = snapshot.check(path, GOOD)
        except FileNotFoundError:
            got = "refused"
        if got != "refused" or os.path.exists(path):
            return "nobody has read this text, but the test accepted it"

@case("only an update writes the file, and it saves the cleaned text")
def _():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "a.txt")
        if snapshot.check(path, GOOD, update=True) != []:
            return "an update returns an empty list"
        saved = open(path, encoding="utf-8").read()
        if saved != "made <time> on <machine>, run <run>\n" + body(GOOD):
            return f"the saved text begins with {saved[:80]!r}"
        if snapshot.check(path, OTHER_RUN) != []:
            return f"another run of the same programme: {snapshot.check(path, OTHER_RUN)}"
        if len(snapshot.check(path, GOOD.replace("Ida", "Udo"))) != 2:
            return "a new host changes two lines"
        if open(path, encoding="utf-8").read() != saved:
            return "a check without update has changed the approved file"

@case("the station's own test is red and names the two wrong times")
def _():
    r = subprocess.run([sys.executable, "test_export.py"], capture_output=True, text=True)
    if r.returncode == 0:
        return "week.py says 17:30 and the approved text says 19:30, but the test is green"
    if r.stdout.count("approved:") != 2 or "19:30  Football" not in r.stdout:
        return f"expected lines 4 and 5, got {r.stdout[:200]!r} {r.stderr[-100:]!r}"

done()
''',
    solution={"export.py": EXPORT_SOL, "snapshot.py": SNAP_SOL},
    wrong=[
        ("The hosts of each show are sorted by name. The text is now stable, but it names the wrong person first, and the first one is the main host.", {
            "export.py": EXPORT_SOL.replace("list(dict.fromkeys(hosts))      # each name once, in the order of the show", "sorted(set(hosts))"), "snapshot.py": SNAP_SOL}),
        ("The mask looks for times and run numbers in the whole text. A run number or a date inside a title is hidden as well.", {
            "export.py": EXPORT_SOL, "snapshot.py": SNAP_SOL.replace('''    first, newline, rest = text.partition("\\n")
    if FIRST_LINE.fullmatch(first):
        first = "made <time> on <machine>, run <run>"
    return first + newline + rest
''', '''    text = re.sub(r"made \\S+ \\d\\d:\\d\\d on \\S+, run", "made <time> on <machine>, run", text)
    return re.sub(r"\\b[0-9a-f]{6}\\b", "<run>", text)
''')}),
        ("The comparison stops at the end of the shorter text. If the last lines of the programme are missing, the test stays green.", {
            "export.py": EXPORT_SOL, "snapshot.py": SNAP_SOL.replace("zip_longest(", "zip(")}),
        ("A missing approved file is created without a question. A typing mistake in the file name then turns the test green for ever.", {
            "export.py": EXPORT_SOL, "snapshot.py": SNAP_SOL.replace("    if update:\n", "    if update or not os.path.exists(path):\n")}),
    ],
    hints=[
        "Run `python3 -c \"from export import export; from week import SHOWS; print(export(SHOWS, 'x', 'y'))\"` a few times. Which lines change, and which Python type do they come from?",
        "There are two kinds of change. One is noise that the program should not make. The other is information that is different for good reasons. Repair the first and mask the second.",
        "A set forgets the order. For the last line, alphabetical order is the rule. For a show, the order has a meaning, so the names need a way to lose duplicates and keep their places.",
        "Two shows on the same day at the same time also need a fixed order. What does `sorted` do with equal keys if the list arrives in another order?",
        "Split the text at its first newline. Test the first part against the complete form with `fullmatch`. Do not touch the second part at all.",
        "Check three situations for `check`: no file, a file that differs, and an update. In which of them may something be written?",
    ],
    notes="""
    The story is common: a noisy test is tamed until it is blind. The learner has to undo two sorts of damage and separate noise from information.

    There are three sources of noise: the order of a set, the order of the input for equal times, and the first line. Only the first line may be masked. The trap is the order of the hosts. Sorting makes everything stable and changes the meaning.

    A stricter alternative injects the run number, so that the test needs no mask at all. That would be a better design. The interface is fixed here, because other programs call it.

    Look at the behaviour with the station's own test. At the end it must be *red*, because the data is wrong. A learner who corrects `approved.txt` to get a green test has repeated the mistake of the story.
    """,
    dims=["testing", "correctness", "requirements", "reliability"], prereqs=("E09-L03",),
    failure_injection="Ten hash seeds, shuffled input, titles that look like the masked line, missing lines and a missing approved file.",
    change_request="The newspapers want a second format with one block for each day. Decide what one snapshot should cover, so that a small change does not turn ten tests red at once.",
    recovery="Work on `export.py` alone until ten runs give the same text below the first line. Then write `clean`, and only then `compare` and `check`.",
)

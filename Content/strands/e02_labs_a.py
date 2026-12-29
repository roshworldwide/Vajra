from authoring import lab
from strands.e01_kit import CHECK, TREE, folded

lab(
    id="E02-X01", slot="reading", title="Zero pages per day", family="e02-journal-trace",
    skill="trace-behaviour", minutes=30,
    objective="Follow a wrong-looking sentence through a small program to the line that decides it, and predict what would change if that line changed.",
    ticket="""
    A school runs a reading journal. Every Sunday each reader gets an e-mail. Kim read 5 pages this week, and Kim's mail said: “Kim read 5 pages, 0 pages per day”. Kim's parents asked whether the program is broken.

    You have never seen this code. Run `python3 mail.py` to see the mails. Find the line that produces the 0, and work out who else would notice if it were changed. Answer the questions from the code. Nothing needs to be edited, and the school has not decided yet what the mail should say.
    """,
    files={
        "journal.txt": """
# reader;day;pages
kim;Mon;5
lou;Mon;60
lou;Wed;40
lou;Sat;40
sam;Tue;139
""",
        "config.py": """
DAYS = 7
GOAL_PER_DAY = 20
""",
        "store.py": '''
def load(text):
    """Turn journal lines into {reader: [pages, pages, ...]}."""
    readers = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        reader, _day, pages = line.split(";")
        readers.setdefault(reader, []).append(int(pages))
    return readers
''',
        "stats.py": '''
from config import DAYS, GOAL_PER_DAY


def total(pages):
    return sum(pages)


def per_day(pages):
    return total(pages) // DAYS


def reached_goal(pages):
    return per_day(pages) >= GOAL_PER_DAY
''',
        "wording.py": '''
from stats import per_day, reached_goal, total


def sentence(reader, pages):
    return f"{reader.title()} read {total(pages)} pages, {per_day(pages)} pages per day"


def badge(pages):
    return "[goal reached]" if reached_goal(pages) else "[keep going]"
''',
        "mail.py": '''
from store import load
from wording import badge, sentence


def mails(text):
    return [f"{sentence(r, pages)} {badge(pages)}" for r, pages in load(text).items()]


if __name__ == "__main__":
    with open("journal.txt") as f:
        print("\\n".join(mails(f.read())))
''',
        "export.py": '''
from stats import per_day, total
from store import load


def rows(text):
    """Lines for the town library: reader,total,per_day.

    Their import program reads the last two columns with int().
    """
    return [f"{r},{total(p)},{per_day(p)}" for r, p in load(text).items()]


if __name__ == "__main__":
    with open("journal.txt") as f:
        print("\\n".join(rows(f.read())))
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "You search all files for the fixed words `pages per day`. In which file do you land?", "wording.py",
         "Only `sentence` contains these words. `mail.py` passes the finished sentence on.", ["mail.py", "wording.py", "stats.py", "store.py"]),
        ("q2", "Which expression turns Kim's 5 pages into 0?", "`total(pages) // DAYS`",
         "5 // 7 is 0, because `//` drops the fraction. The other places only pass the value on or compare it.",
         ["`int(pages)`", "`total(pages) // DAYS`", "`per_day(pages) >= GOAL_PER_DAY`", "`load(text).items()`"]),
        ("q3", "What is the smallest weekly total for which the mail shows 1 page per day?", "7", "7 // 7 = 1, and 6 // 7 = 0.", ["1", "4", "7", "14"]),
        ("q4", "Somebody changes `per_day` to return the value with one decimal, such as 0.7. Which outputs change although nobody edits their files?",
         "The mail sentence and the library export",
         "Both print the result of `per_day`. The journal file is only read.",
         ["Only the mail sentence", "The mail sentence and the library export", "Only the library export", "The mail sentence and journal.txt"]),
        ("q5", "Same change: 0.7 instead of 0. Can the badge change for any reader?", "No. 139 pages give 19.9 and 140 give 20.0, so the edge stays at 140",
         "With whole numbers the goal of 20 is reached from 140 pages on. With one decimal, 139 / 7 is 19.857, shown as 19.9, which is still below 20.",
         ["Yes, every reader's badge", "Yes, for readers just below the goal", "No. 139 pages give 19.9 and 140 give 20.0, so the edge stays at 140"]),
        ("q6", "Now somebody suggests `round(total(pages) / DAYS)` instead. What is the smallest weekly total that would get the goal badge?", "137",
         "137 / 7 = 19.57 is rounded to 20. 136 / 7 = 19.43 becomes 19. So three totals (137, 138, 139) would suddenly earn the badge.",
         ["133", "137", "139", "140"]),
        ("q7", "Which user of the number would a search for `per_day` in this folder *not* show you?", "The import program of the town library",
         "It reads the exported text with int(). A value such as 0.7 would make it fail, and only the comment in `export.py` tells you so.",
         ["The export", "The sentence in the mail", "The goal badge", "The import program of the town library"]),
    ],
    hints=[
        "Start from the words in the mail, not from `mail.py`. Which part of the sentence is written in the code and does not change from reader to reader?",
        "`sentence` contains two values. Follow only the one that looks wrong.",
        "For the badge, compare the old and new value for totals of 139 and 140.",
        "`per_day` is used in three places. One of them passes its result to a program that is not in this folder.",
        "For `round`, find the total where the value divided by 7 first reaches 19.5.",
    ],
    notes="""
    The chain has three hops: the words in `wording.py`, the call `per_day`, the `//` in `stats.py`. A learner who reads the files in alphabetical order gets there too, but should be asked how that would go with 200 files.

    q5 and q6 are the heart of the impact part. One decimal leaves the badge alone, rounding does not. The two changes look equally harmless. The reasoning is about the edge of the comparison: ⌊x⌋ ≥ 20 and x ≥ 20 are the same statement for a whole-number goal.

    q7 shows the limit of every search by name. The dependency lives in a text format.
    """,
    dims=["correctness", "communication"],
    change_request="The school decides: “less than 1 page per day” instead of 0. List the files you would edit, the files you would only retest, and the one person you would write to.",
    recovery="Nothing here can break. If you lose the thread, run `python3 mail.py` and `python3 export.py` and start again from their output.",
)

lab(
    id="E02-X02", slot="implement", title="Who uses this name?", family="e02-name-search",
    skill="impact-prediction", minutes=30,
    objective="Write a small search tool that lists every line in which a name is used as a whole word.",
    ticket="""
    Two people maintain 40 small scripts for a youth orchestra. Last week one of them renamed `total` to `total_fee`. They searched by eye and missed two places. A plain text search was worse: it also found `subtotal` and `total_seats` and they stopped reading after the first screen.

    They want a tool that answers one question: in which lines does this exact name appear? `subtotal` must not count for `total`. Finish `find_name` in `search.py`. `report.py` prints the result, and `sample.py` is a file you can try it on.
    """,
    files={
        "search.py": '''
def find_name(files, name):
    """List every line that uses `name` as a whole word.

    files: a dictionary from path to the text of that file.
    name:  letters, digits and underscores, such as "total" or "row_2".
    Returns a list of (path, line number) pairs. Paths are in alphabetical
    order, line numbers count from 1, and a line is listed once even if it
    uses the name several times.
    """
    found = []
    for path in files:
        for line in files[path].split("\\n"):
            if name in line:
                found.append((path, 0))
    return found
''',
        "report.py": '''
import sys
from search import find_name


def report(files, name):
    hits = find_name(files, name)
    if not hits:
        return f"{name}: not used"
    lines = [f"{name}: {len(hits)} lines"]
    for path, number in hits:
        text = files[path].split("\\n")[number - 1].strip()
        lines.append(f"  {path}:{number}: {text}")
    return "\\n".join(lines)


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "total"
    files = {}
    for path in ("sample.py", "report.py", "search.py"):
        with open(path) as f:
            files[path] = f.read()
    print(report(files, name))
''',
        "sample.py": '''
def total(prices):
    subtotal = sum(prices)
    return subtotal


def ticket_line(prices, total_seats):
    return f"{total_seats} seats, {total(prices)} to pay"
''',
    },
    editable=["search.py"],
    visible=CHECK + r'''
def find(files, name):
    from search import find_name
    return [tuple(hit) for hit in find_name(files, name)]


def sample():
    with open("sample.py") as f:
        files = {"sample.py": f.read()}
    return differs(find(files, "total"), [("sample.py", 1), ("sample.py", 7)], "the lines that use `total`")


check("whole words only, in sample.py", sample)
check("line numbers start at 1", lambda: differs(find({"a.py": "x = 1\ny = x"}, "y"), [("a.py", 2)]))
check("a name that is not there", lambda: differs(find({"a.py": "x = 1"}, "z"), []))
finish()
''',
    heldout=CHECK + r'''
def find(files, name):
    from search import find_name
    return [tuple(hit) for hit in find_name(files, name)]


def lines_with(name, *lines):
    return [n for _, n in find({"f.py": "\n".join(lines)}, name)]


def reference():
    import random
    import re
    rng = random.Random(5)
    pieces = ["fee", "fees", "a_fee", "fee_", "fee2", "2fee", "(", ")", " ", "=", ".", "+", "-", '"', "x", "_"]
    for _ in range(400):
        text = "\n".join("".join(rng.choice(pieces) for _ in range(rng.randint(0, 7))) for _ in range(4))
        want = [n for n, line in enumerate(text.split("\n"), 1) if "fee" in re.split(r"[^A-Za-z0-9_]+", line)]
        got = [n for _, n in find({"r.py": text}, "fee")]
        if got != want:
            return f"for the text {text!r} the lines were {got}, expected {want}"


def report_text():
    from report import report
    got = report({"b.py": "pay(fee)", "a.py": "x = 1\nfee = 3"}, "fee")
    return differs(got, "fee: 2 lines\n  a.py:2: fee = 3\n  b.py:1: pay(fee)", "the report")


check("the name comes after a longer word in the same line", lambda: differs(lines_with("total", "subtotal = total"), [1]))
check("a line with two uses is listed once", lambda: differs(lines_with("n", "n = n + 1", "m = 2"), [1]))
check("next to brackets, dots and quotes", lambda: differs(lines_with("fee", "pay(fee)", "x.fee=1", "fee", "'fee'"), [1, 2, 3, 4]))
check("digits and underscores belong to the word", lambda: differs(lines_with("row", "row2 = 1", "_row = 1", "row_ = 1", "2row"), []))
check("files come in alphabetical order", lambda: differs(find({"b.py": "k", "a.py": "\nk", "c.py": "kk"}, "k"), [("a.py", 2), ("b.py", 1)]))
check("400 mixed lines agree with splitting into words", reference)
check("the printed report points at the right lines", report_text)
finish()
''',
    solution={"search.py": '''
LETTERS = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")


def words_in(line):
    """Split a line into names and numbers. Everything else is a separator."""
    words = []
    word = ""
    for c in line + " ":
        if c in LETTERS:
            word += c
        elif word:
            words.append(word)
            word = ""
    return words


def find_name(files, name):
    """List every line that uses `name` as a whole word.

    files: a dictionary from path to the text of that file.
    name:  letters, digits and underscores, such as "total" or "row_2".
    Returns a list of (path, line number) pairs. Paths are in alphabetical
    order, line numbers count from 1, and a line is listed once even if it
    uses the name several times.
    """
    found = []
    for path in sorted(files):
        for number, line in enumerate(files[path].split("\\n"), 1):
            if name in words_in(line):
                found.append((path, number))
    return found
'''},
    wrong=[
        ("looks only at the first place where the letters occur", {"search.py": '''
def part_of_word(c):
    return c.isalnum() or c == "_"


def find_name(files, name):
    found = []
    for path in sorted(files):
        for number, line in enumerate(files[path].split("\\n"), 1):
            at = line.find(name)
            if at < 0:
                continue
            before = line[at - 1] if at > 0 else " "
            after = line[at + len(name)] if at + len(name) < len(line) else " "
            if not part_of_word(before) and not part_of_word(after):
                found.append((path, number))
    return found
'''}),
        ("splits at spaces only", {"search.py": '''
def find_name(files, name):
    found = []
    for path in sorted(files):
        for number, line in enumerate(files[path].split("\\n"), 1):
            if name in line.replace("(", " ").replace(")", " ").replace("{", " ").split():
                found.append((path, number))
    return found
'''}),
    ],
    hints=[
        "What makes `total` in `subtotal` different from `total` in `total(prices)`? Look at the characters next to it.",
        "Try the line `subtotal = total` by hand. Your program must say yes, although the first match in it is a wrong one.",
        "A line is a row of words with other characters between them. If you have the list of words, the question becomes easy: is the name in the list?",
        "To build the words, walk through the characters. Letters, digits and `_` extend the current word. Anything else ends it. Do not forget the word at the end of the line.",
        "`for number, line in enumerate(text.split(\"\\n\"), 1)` counts from 1. `sorted(files)` gives the paths in order.",
    ],
    notes="""
    The naive search in the starter has three faults: part-words, a line number of 0, and the order of the files. The visible checks show the first two.

    The trap is `subtotal = total`. A program that looks at the first occurrence and gives up answers no. Splitting the line into words avoids the whole question of positions. A regular expression with `\\b` on both sides of the name is a good short solution. Mention that `\\b` treats letters such as é as part of a word, which is right for Python names.

    The tool also reports names inside comments and strings. For a rename that is useful, because comments must be updated as well.
    """,
    dims=["correctness", "testing"],
    questions=[("p1", "You rename `total` in `sample.py`. How many lines do you have to edit in that file?", "2",
                "Line 1 defines it and line 7 calls it. `subtotal` and `total_seats` are other names.", ["1", "2", "4"])],
    change_request="They now ask for “definitions first”: lines that start with `def name` or `name =` should be listed before all others. Which part of your program stays untouched?",
    recovery="Restore `search.py`. All it gets right is the case of a name that is not there.",
)

# ------------------------------------------------------------ X03 running log
_DUR1 = '''
def parse(text):
    """'25:10' or '1:02:30' as a number of seconds."""
    seconds = 0
    for part in text.split(":"):
        seconds = seconds * 60 + int(part)
    return seconds


def show(seconds):
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours}:{minutes}:{seconds}"
    return f"{minutes}:{seconds}"
'''
_DUR5 = _DUR1.replace('{hours}:{minutes}:{seconds}', '{hours}:{minutes:02d}:{seconds:02d}').replace('"{minutes}:{seconds}"', '"{minutes}:{seconds:02d}"')
_DUR6 = _DUR5.replace('''    """'25:10' or '1:02:30' as a number of seconds."""
    seconds = 0
    for part in text.split(":"):
        seconds = seconds * 60 + int(part)
    return seconds
''', '''    """'25:10' or '1:02:30' as a number of seconds.

    Raises ValueError for anything that is not a duration.
    """
    parts = [int(part) for part in text.split(":")]
    if not 2 <= len(parts) <= 3 or min(parts) < 0 or parts[-1] > 59:
        raise ValueError(f"not a duration: {text!r}")
    minutes, seconds = parts[-2:]
    return minutes * 60 + seconds
''')
assert _DUR6 != _DUR5
_DURFIX = _DUR6.replace('''    minutes, seconds = parts[-2:]
    return minutes * 60 + seconds
''', '''    seconds = 0
    for part in parts:
        seconds = seconds * 60 + part
    return seconds
''')
_RUNS1 = '''
from duration import parse


def load(text):
    """Lines such as 'Mon 10.0 52:30' as a list of (day, km, seconds)."""
    runs = []
    for line in text.splitlines():
        day, km, time = line.split()
        runs.append((day, float(km), parse(time)))
    return runs
'''
_RUNS4 = _RUNS1.replace('''        day, km, time = line.split()
''', '''        line = line.split("#")[0].strip()
        if not line:
            continue
        day, km, time = line.split()
''')
_RUNS9 = _RUNS4.replace('float(km)', 'float(km.replace("km", ""))').replace("'Mon 10.0 52:30'", "'Mon 10.0km 52:30'")
_SUM1 = '''
from duration import show
from runs import load


def week(text):
    """The lines of the weekly overview."""
    lines = []
    for day, km, seconds in load(text):
        lines.append(f"{day}: {km:.1f} km in {show(seconds)}")
    return lines


if __name__ == "__main__":
    with open("log.txt") as f:
        print("\\n".join(week(f.read())))
'''
_SUM2 = _SUM1.replace('''    return lines
''', '''    runs = load(text)
    lines.append(f"Total: {sum(r[1] for r in runs):.1f} km")
    return lines
''')
_SUM3 = _SUM2.replace('in {show(seconds)}")', 'in {show(seconds)}, {show(int(seconds / km))} per km")')
_SUM7 = _SUM3.replace("int(seconds / km)", "round(seconds / km)")
_SUM8 = _SUM7.replace('''    return lines
''', '''    longest = max(runs, key=lambda r: r[2])
    lines.append(f"Longest run: {longest[0]}")
    return lines
''')
_LOG = """
Mon 8.0 44:00
Wed 10.0 52:30
Fri 6.0 31:12
Sun 21.1 1:58:00
"""
_X03_FIND = """
# Which revision was the first to show the wrong time? Write it after the colon, for example r3.
first bad:
"""
_X03_TEST = '''
"""Regression test for ticket 31. Functions whose name starts with test_ are run."""
'''
_X03_HISTORY = [
    ("r1 Weekly overview from a text log", {"duration.py": _DUR1, "runs.py": _RUNS1, "overview.py": _SUM1, "log.txt": _LOG}),
    ("r2 Add the total distance", {"overview.py": _SUM2}),
    ("r3 Show the pace per kilometre", {"overview.py": _SUM3}),
    ("r4 Allow blank lines and comments in the log", {"runs.py": _RUNS4}),
    ("r5 Print 5:07 instead of 5:7", {"duration.py": _DUR5}),
    ("r6 Reject durations that make no sense", {"duration.py": _DUR6}),
    ("r7 Round the pace to the nearest second", {"overview.py": _SUM7}),
    ("r8 Name the longest run of the week", {"overview.py": _SUM8}),
    ("r9 Accept 10km as well as 10", {"runs.py": _RUNS9}),
    ("r10 Open ticket 31: files for the finding and the test", {"finding.txt": _X03_FIND, "test_duration.py": _X03_TEST}),
]

lab(
    id="E02-X03", slot="repair", title="The half marathon that took 58 minutes", family="e02-running-log-bisect",
    skill="bisect-history", minutes=50,
    objective="Find the first bad revision in a prepared history, repair the cause without losing what that revision was for, and leave a test that detects the fault.",
    ticket="""
    A running club prints a weekly overview from a text log. Ola ran a half marathon on Sunday in 1:58:00. The overview says “21.1 km in 58:00, 2:45 per km” and in other weeks the wrong day is named as the longest run. At the start of the season, in revision r2, times were right. Nobody knows since when they are wrong.

    The folder is a git repository with ten revisions, r1 to r10. `python3 overview.py` shows the symptom. Three things are needed. Write the first bad revision into `finding.txt`. Repair the program so that everything added since then still works. Put a test into `test_duration.py` that would have caught this fault.
    """,
    files=folded(_X03_HISTORY),
    editable=["duration.py", "runs.py", "overview.py", "finding.txt", "test_duration.py"],
    history=_X03_HISTORY,
    visible=CHECK + TREE + r'''
def sunday():
    from overview import week
    return differs(week("Sun 21.1 1:58:00")[0], "Sun: 21.1 km in 1:58:00, 5:36 per km", "the Sunday line")


def finding():
    import re
    with open("finding.txt") as f:
        lines = [x for x in f.read().splitlines() if not x.startswith("#")]
    if not re.search(r"first bad:\s*r\d+\s*$", "\n".join(lines)):
        return "finding.txt needs a line such as: first bad: r3"


def own_tests():
    count, failure = tests_in_copy("test_duration.py", {})
    if count == 0:
        return failure or "test_duration.py has no function whose name starts with test_"
    return failure


check("Sunday's run is shown correctly", sunday)
check("a finding is written down", finding)
check("your own test passes on your repair", own_tests)
finish()
''',
    heldout=CHECK + TREE + "BROKEN = r'''" + _DUR6 + "'''\nREPAIRED = r'''" + _DURFIX + "'''\nOVERVIEW = r'''" + _SUM8 + "'''\n" + r'''
def finding():
    import re
    with open("finding.txt") as f:
        text = "\n".join(x for x in f.read().splitlines() if not x.startswith("#"))
    named = re.findall(r"\br(\d+)\b", text)
    if named != ["6"]:
        return f"the finding names {['r' + n for n in named]}, and that is not the first bad revision"


def times():
    from duration import parse
    for text, want in [("1:58:00", 7080), ("0:05", 5), ("52:30", 3150), ("75:00", 4500), ("2:00:01", 7201), ("10:00:00", 36000), ("0:00:09", 9)]:
        got = parse(text)
        if got != want:
            return f"{text} is read as {got} seconds, expected {want}"


def still_rejects():
    from duration import parse
    for text in ("90", "1:2:3:4", "5:-3", "12:75", "abc"):
        try:
            got = parse(text)
        except ValueError:
            continue
        return f"{text!r} is accepted as {got} seconds. r6 was made to reject such input"


def later_features():
    from overview import week
    got = week("# week 12\nMon 10km 50:00\n\nSun 21.1 1:58:00  # race\nTue 1.0 4:07\n")
    want = ["Mon: 10.0 km in 50:00, 5:00 per km", "Sun: 21.1 km in 1:58:00, 5:36 per km",
            "Tue: 1.0 km in 4:07, 4:07 per km", "Total: 32.1 km", "Longest run: Sun"]
    return differs(got, want, "the overview")


def test_on(files, should_pass, story):
    def run():
        count, failure = tests_in_copy("test_duration.py", files)
        if count == 0:
            return "no test_ function could be run: " + str(failure)
        if should_pass and failure:
            return failure
        if not should_pass and failure is None:
            return story
    return run


reworded = OVERVIEW.replace("Total: ", "Whole week: ").replace("Longest run: ", "Longest: ")
off = REPAIRED.replace("seconds = seconds * 60 + part", "seconds = seconds * 60 + part if seconds < 60 else seconds + part")
check("the first bad revision", finding)
check("hours, minutes and seconds are all read", times)
check("impossible durations are still rejected", still_rejects)
check("everything added after r6 still works", later_features)
check("your test fails on the faulty version", test_on({"duration.py": BROKEN}, False, "your test passes although the hour is dropped"))
check("your test fails if an hour counts as one minute", test_on({"duration.py": off}, False, "your test passes although the hour has the wrong size"))
check("your test passes on another correct repair", test_on({"duration.py": REPAIRED}, True, ""))
check("your test does not depend on the wording of the overview", test_on({"duration.py": REPAIRED, "overview.py": reworded}, True, ""))
finish()
''',
    solution={
        "duration.py": _DURFIX,
        "finding.txt": """
# Which revision was the first to show the wrong time? Write it after the colon, for example r3.
first bad: r6
""",
        "test_duration.py": '''
"""Regression test for ticket 31. Functions whose name starts with test_ are run."""
from duration import parse


def test_the_hour_is_counted():
    got = parse("1:58:00")
    assert got == 7080, f"1:58:00 was read as {got} seconds, expected 7080"
'''},
    wrong=[
        ("puts the old parser back, so nonsense is accepted again", {
            "duration.py": _DUR5,
            "finding.txt": "first bad: r6\n",
            "test_duration.py": '''
from duration import parse


def test_hour():
    assert parse("1:58:00") == 7080
'''}),
        ("blames the rounding of the pace and tests only the fixed minutes", {
            "duration.py": _DURFIX,
            "finding.txt": "first bad: r7\n",
            "test_duration.py": '''
from duration import parse


def test_minutes():
    assert parse("58:00") == 3480
'''}),
    ],
    hints=[
        "First decide on the test for a revision: one command and one line of output that says good or bad. Do not look at any code yet.",
        "r2 is good and r10 is bad. Which revision lies in the middle? `git stash` or a clean folder helps before you check out another revision.",
        "With `git switch --detach` and a commit id you can visit a revision. `git switch -` brings you back. Four visits are enough.",
        "`git show` on the first bad revision has about ten changed lines. What happens to the first of three parts?",
        "r6 had a purpose: it rejects “90” and “12:75”. Going back to r5 would lose that. Keep the checks and repair only the calculation.",
        "In your test, use a time with an hour. Run the test on the faulty version once and watch it fail before you trust it.",
    ],
    notes="""
    The bisect goes r2 good, r10 bad, r6 bad, r4 good, r5 good. The answer is r6 after three tests. r7 is the decoy: it touches the pace, and the pace looks wrong in the overview.

    The commit message of r6 is honest, but it does not mention that the calculation was rewritten too. This is typical. A good review comment would have been: why does this change touch the return value?

    Reverting r6 repairs the symptom and removes the validation. The held-out check looks for exactly that. Alternatives for the calculation: `sum(p * 60 ** i for i, p in enumerate(reversed(parts)))`, or padding the list with a leading 0.
    """,
    dims=["correctness", "testing", "communication"],
    questions=[("p1", "r2 is good and r10 is bad. Including both ends of the search, how many further revisions must you test at most?", "3",
                "Seven revisions lie between them. The gap is 8, and 8 → 4 → 2 → 1 takes three tests.", ["3", "4", "7"])],
    change_request="The club also logs swims, with times such as 0:58.4. Which of the three functions in the chain must learn about tenths, and which test do you write first?",
    recovery="`git status` shows what you changed. `git switch -` returns from an old revision. If you are lost, note your good and bad revisions on paper and start again from these two.",
    tools=("python3 standard library", "git"),
)

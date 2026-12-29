"""P01 Expense summary. Reachable after B00 and B01: lists, loops, functions, no dictionaries needed."""
from authoring import project


def swap(source, old, new):
    """Replace one piece of a program, and insist that it is there exactly once."""
    assert source.count(old) == 1, (source.count(old), old)
    return source.replace(old, new)


KIT = r'''
import contextlib
import importlib
import io
import os
import subprocess
import sys
import tempfile
import traceback

sys.dont_write_bytecode = True
_failed = 0


class Missing(Exception):
    """Something the brief asks for is not there. The message is a whole sentence."""


def trouble(e):
    """An exception in one line, with the place in the project where it happened."""
    here = [f for f in traceback.extract_tb(e.__traceback__) if os.path.isfile(os.path.basename(f.filename))
            and not f.filename.endswith("_check.py")]
    place = f" ({os.path.basename(here[-1].filename)}, line {here[-1].lineno})" if here else ""
    return f"{type(e).__name__}: {e}{place}"


def check(name, fn):
    """fn returns None when all is well, or a sentence that says what is wrong."""
    global _failed
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            why = fn()
    except Missing as e:
        why = str(e)
    except BaseException as e:
        why = f"expected an answer, received {trouble(e)}"
    if why:
        _failed += 1
        why = str(why).replace("\r", "\\r").replace("\n", " | ")
        print(f"FAIL {name}: {why[:900]}", flush=True)
    else:
        print(f"PASS {name}", flush=True)


def finish():
    sys.exit(1 if _failed else 0)


def use(module, name):
    if not os.path.isfile(module + ".py"):
        raise Missing(f"given the project folder, expected a file {module}.py, received no such file")
    try:
        found = getattr(importlib.import_module(module), name, None)
    except (Exception, SystemExit) as e:
        raise Missing(f"given {module}.py, expected a file that can be imported, received {trouble(e)}")
    if found is None:
        raise Missing(f"given {module}.py, expected it to define {name}, received no such name")
    return found


def same(given, expected, call):
    """Compare one answer. The sentence says what was given, expected and received."""
    try:
        got = call()
    except Missing:
        raise
    except (Exception, SystemExit) as e:
        return f"given {given}, expected {expected!r}, received {trouble(e)}"
    if got != expected:
        return f"given {given}, expected {expected!r}, received {got!r}"


def same_lines(given, expected, got):
    """Compare printed lines and name the first one that differs."""
    for i in range(max(len(expected), len(got))):
        a = repr(expected[i]) if i < len(expected) else "nothing more"
        b = repr(got[i]) if i < len(got) else "nothing more"
        if a != b:
            return f"given {given}, expected line {i + 1} of the output to be {a}, received {b}"


def launch(*arguments):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, "-B", "summary.py", *arguments], capture_output=True,
                          encoding="utf-8", timeout=10, env=env, stdin=subprocess.DEVNULL)


def ending(run):
    """The last line that a program wrote."""
    return ((run.stdout + run.stderr).strip().splitlines() or ["nothing"])[-1]


def program(text, *more):
    """The lines that summary.py prints for a file with this text."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "tin.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        run = launch(path, *more)
    if run.returncode:
        return ["(the program stopped) " + ending(run)]
    return run.stdout.replace(path, "tin.txt").splitlines()

'''

WEEK = """
2026-03-02;groceries;18.40
2026-03-03;transport;7
2026-03-05;Groceries;11.05
2026-03-07;household;18.40
"""

MARCH = """
2026-03-02;groceries;18.40
2026-03-03;transport;7
2026-03-05;groceries;11.05
2026-03-07;household;18.40
2026-03-09;eating out;23.00
2026-03-11;transport;3.20
2026-03-14;groceries;27.85
2026-03-17;household;6.5
2026-03-20;groceries;14.10
2026-03-22;transport;7
2026-03-27;eating out;31.9
2026-03-30;groceries;20.55
"""

APRIL = """
# Money tin, April 2026
2026-04-01;groceries;22.15
2026-04-03;groceries

2026-04-04;household;9.9
2026-04-06;transport;12,50
2026-04-08;;4.10
2026-04-09;Transport;3.2
"""

MONEY = '''
"""Amounts of money as whole cents, so that nothing is lost in rounding."""


def to_cents(text):
    """"18.40" gives 1840 and "7" gives 700."""
    if "." not in text:
        return int(text) * 100
    euros, cents = text.split(".")
    return int(euros) * 100 + int(cents)


def show(cents):
    """1840 gives "18.40"."""
    return f"{cents // 100}.{cents % 100:02d}"
'''

STARTER = '''
"""Summary of the money tin. Run it with: python3 summary.py march.txt"""
import sys


def read_lines(path):
    """The lines of a text file, without the line ends."""
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


def main(arguments):
    path = arguments[0] if arguments else "march.txt"
    lines = read_lines(path)
    print(f"{path} has {len(lines)} lines")


if __name__ == "__main__":
    main(sys.argv[1:])
'''

FINDING = """
Which line of march.txt is the first one that the program reads wrongly?
Write its number after the colon. The first line has number 1.
line:
"""

CASES = '''
"""Test cases for parse_line.

Each case is a pair: a line, and what the rules say about it. That is either
the record or the word "refused".
"""
CASES = [
    ("2026-03-02;groceries;12.50", ("2026-03-02", "groceries", 1250)),
]
'''

TRY_CASES = '''
"""Runs every case on your own parse_line and on the three versions in suspects."""
from cases import CASES
from summary import parse_line
from suspects import ana, ben, cleo


def answer(function, line):
    try:
        return function(line)
    except ValueError:
        return "refused"


def differences(function):
    return [(line, answer(function, line)) for line, expected in CASES if answer(function, line) != expected]


if __name__ == "__main__":
    print(f"{len(CASES)} cases")
    for name, function in (("yours", parse_line), ("ana", ana.parse_line), ("ben", ben.parse_line), ("cleo", cleo.parse_line)):
        found = differences(function)
        print(f"{name}: agrees with every case" if not found else f"{name}: differs, for example {found[0]}")
'''

ANA = '''
"""Ana's version."""


def parse_line(line):
    parts = [part.strip() for part in line.split(";")]
    if len(parts) != 3:
        raise ValueError(f"expected 3 parts separated by ;, found {len(parts)}")
    date, category, amount = parts
    if category == "":
        raise ValueError("the category is missing")
    digits = amount.replace(".", "", 1)
    if not digits.isdecimal() or amount.startswith(".") or amount.endswith("."):
        raise ValueError(f'"{amount}" is not an amount such as 12.50')
    if "." in amount and len(amount.split(".")[1]) > 2:
        raise ValueError(f'"{amount}" is not an amount such as 12.50')
    return date, category.lower(), int(float(amount) * 100)
'''

BEN = '''
"""Ben's version."""


def parse_line(line):
    parts = [part.strip() for part in line.split(";")]
    if len(parts) < 3:
        raise ValueError(f"expected 3 parts separated by ;, found {len(parts)}")
    date, category, amount = parts[:3]
    if category == "":
        raise ValueError("the category is missing")
    whole, dot, part = amount.partition(".")
    if not whole.isdecimal() or (dot and not (part.isdecimal() and len(part) <= 2)):
        raise ValueError(f'"{amount}" is not an amount such as 12.50')
    return date, category.lower(), int(whole) * 100 + int(part.ljust(2, "0"))
'''

CLEO = '''
"""Cleo's version."""


def parse_line(line):
    parts = [part.strip() for part in line.split(";")]
    if len(parts) != 3:
        raise ValueError(f"expected 3 parts separated by ;, found {len(parts)}")
    date, category, amount = parts
    if category == "":
        raise ValueError("the category is missing")
    whole, dot, part = amount.replace(",", ".").partition(".")
    if not whole.isdecimal() or (dot and not (part.isdecimal() and len(part) <= 2)):
        raise ValueError(f'"{amount}" is not an amount such as 12.50')
    return date, category.lower(), int(whole) * 100 + int(part.ljust(2, "0"))
'''

MONEY_DONE = '''
"""Amounts of money as whole cents, so that nothing is lost in rounding."""


def to_cents(text):
    """"18.40" gives 1840, "18.4" gives 1840 and "7" gives 700.

    Raises ValueError for anything else.
    """
    euros, dot, cents = text.partition(".")
    if not euros.isdecimal() or (dot and not (cents.isdecimal() and len(cents) <= 2)):
        raise ValueError(f'"{text}" is not an amount such as 12.50')
    return int(euros) * 100 + int(cents.ljust(2, "0"))


def show(cents):
    """1840 gives "18.40"."""
    return f"{cents // 100}.{cents % 100:02d}"
'''

DONE = '''
"""Summary of the money tin. Run it with: python3 summary.py march.txt"""
import sys

from money import show, to_cents


def read_lines(path):
    """The lines of a text file, without the line ends."""
    with open(path, encoding="utf-8") as f:
        return f.read().splitlines()


def parse_line(line):
    """One line as (date, category, cents). Raises ValueError with the reason."""
    parts = [part.strip() for part in line.split(";")]
    if len(parts) != 3:
        raise ValueError(f"expected 3 parts separated by ;, found {len(parts)}")
    date, category, amount = parts
    if category == "":
        raise ValueError("the category is missing")
    return date, category.lower(), to_cents(amount)


def read_records(lines):
    """Two lists: the good records, and one message for each line that is not right."""
    records = []
    problems = []
    number = 0
    for line in lines:
        number += 1
        if line.strip() == "" or line.startswith("#"):
            continue
        try:
            records.append(parse_line(line))
        except ValueError as problem:
            problems.append(f"line {number}: {problem}")
    return records, problems


def total(records):
    cents = 0
    for record in records:
        cents += record[2]
    return cents


def by_category(records):
    """Pairs (category, cents) in the order in which the categories first appear."""
    names = []
    for record in records:
        if record[1] not in names:
            names.append(record[1])
    pairs = []
    for name in names:
        pairs.append((name, total([record for record in records if record[1] == name])))
    return pairs


def largest(records):
    """The record with the highest amount. The first one wins a tie. None if there are no records."""
    best = None
    for record in records:
        if best is None or record[2] > best[2]:
            best = record
    return best


def report_lines(records, problems):
    """The whole summary as a list of lines. Prints nothing."""
    lines = [f"expenses: {len(records)}", f"total: {show(total(records))}"]
    for category, cents in by_category(records):
        lines.append(f"  {category}: {show(cents)}")
    best = largest(records)
    if best is not None:
        lines.append(f"largest: {best[0]} {best[1]} {show(best[2])}")
    if problems:
        lines.append(f"lines to repair: {len(problems)}")
        for problem in problems:
            lines.append("  " + problem)
    return lines


def main(arguments):
    path = arguments[0] if arguments else "march.txt"
    try:
        lines = read_lines(path)
    except FileNotFoundError:
        print(f"There is no file called {path}.")
        sys.exit(1)
    records, problems = read_records(lines)
    for line in report_lines(records, problems):
        print(line)


if __name__ == "__main__":
    main(sys.argv[1:])
'''

CASES_DONE = '''
"""Test cases for parse_line.

Each case is a pair: a line, and what the rules say about it. That is either
the record or the word "refused".
"""
CASES = [
    ("2026-03-02;groceries;12.50", ("2026-03-02", "groceries", 1250)),
    ("2026-03-02;groceries;18.40", ("2026-03-02", "groceries", 1840)),
    ("2026-03-02;groceries;19.99", ("2026-03-02", "groceries", 1999)),
    ("2026-03-02;groceries;0.05", ("2026-03-02", "groceries", 5)),
    ("2026-03-02;groceries;18.4", ("2026-03-02", "groceries", 1840)),
    ("2026-03-02;groceries;7", ("2026-03-02", "groceries", 700)),
    ("2026-03-02;Groceries;7", ("2026-03-02", "groceries", 700)),
    (" 2026-03-02 ; groceries ; 7 ", ("2026-03-02", "groceries", 700)),
    ("2026-03-02;groceries", "refused"),
    ("2026-03-02;groceries;7;paid by card", "refused"),
    ("2026-03-02;;7", "refused"),
    ("2026-03-02;groceries;12,50", "refused"),
    ("2026-03-02;groceries;-3.00", "refused"),
    ("2026-03-02;groceries;1.234", "refused"),
]
'''

SOLUTION = {"summary.py": DONE, "money.py": MONEY_DONE, "cases.py": CASES_DONE,
            "finding.txt": FINDING.replace("line:\n", "line: 8\n")}

FILTERED = swap(swap(DONE, '''    records, problems = read_records(lines)
''', '''    records, problems = read_records(lines)
    if len(arguments) > 1:
        wanted = arguments[1].strip().lower()
        records = only(records, wanted)
        if not records:
            print(f"There are no expenses for {wanted}.")
            sys.exit(1)
'''), '''def report_lines(records, problems):
''', '''def only(records, category):
    """The records of one category."""
    return [record for record in records if record[1] == category]


def report_lines(records, problems):
''')


def version(**changes):
    """The reference solution with some files replaced."""
    return dict(SOLUTION, **{name.replace("_py", ".py"): body for name, body in changes.items()})


project(
    id="P01", kind="foundation", title="Where did the money go?", minutes=240,
    prereqs=["B00-L09", "B00-L10", "B01-L02", "B01-L04", "B01-L05", "B01-L06", "B01-L07"],
    story="""
    Ines shares a flat with three other people. Everybody pays into one money tin, and whoever buys something writes one line into a text file: the date, a category and the amount. At the end of the month Ines reads the file at the kitchen table and answers the same questions every time. How much did we spend? On what? What was the biggest purchase?

    Ines adds it all up with a phone calculator, and that takes an hour. The file is typed on phones, so there is always a line with a missing part or a comma where a dot should be. One bad line must not hide the rest, and Ines wants to know exactly which line to repair.

    You build a small program for Ines. You start with a program that only counts the lines of the file. After each step it can do a little more, and it works the whole time.
    """,
    constraints="""
    - One expense per line: `date;category;amount`. Amounts are in euros, with a dot: `18.40`, `18.4` or `7`.
    - The program counts in whole cents. A sum of decimal fractions in Python can be off by a tiny bit, and money must not be.
    - It only reads the file. It never changes it.
    - The date is kept as text and is not checked. That is a known gap, and one of the ideas for later closes it.
    - A file has at most a few hundred lines, so clear code matters more than fast code.
    - Python 3.9 or newer, without extra packages.
    """,
    files={"summary.py": STARTER, "money.py": MONEY, "week.txt": WEEK, "march.txt": MARCH, "april.txt": APRIL,
           "finding.txt": FINDING, "cases.py": CASES, "try_cases.py": TRY_CASES,
           "suspects/ana.py": ANA, "suspects/ben.py": BEN, "suspects/cleo.py": CLEO},
    milestones=[
        dict(title="One line becomes one record", brief="""
        Run `summary.py` first. It says how many lines `march.txt` has, and nothing about what is in them.

        Write a function `parse_line(line)` in `summary.py`. It takes one line of text and returns its three parts together: the date, the category and the amount in cents.

        ```
        parse_line("2026-03-02;groceries;18.40")
        gives ("2026-03-02", "groceries", 1840)

        parse_line("2026-03-03;transport;7")
        gives ("2026-03-03", "transport", 700)
        ```

        - Spaces around a part do not count. `" 2026-03-02 ; groceries ; 18.40 "` gives the same record as the first example.
        - The category comes back in small letters. `Eating Out` becomes `eating out`, so that two ways of typing it are one category.

        `money.py` already turns an amount into cents. The line `from money import to_cents` at the top of `summary.py` makes it available there. For now every line is a good one, and `main` may print whatever helps you.

        Three small things may be new. `text.strip()` removes the spaces at both ends. `text.lower()` gives small letters. `return a, b, c` gives back three values at once, and such a group is called a tuple.
        """, check=KIT + r'''
def parse(line, expected):
    return lambda: same(f"the line {line!r}", expected, lambda: use("summary", "parse_line")(line))


check("a plain line", parse("2026-03-02;groceries;18.40", ("2026-03-02", "groceries", 1840)))
check("an amount without a dot", parse("2026-03-03;transport;7", ("2026-03-03", "transport", 700)))
check("spaces around the parts", parse(" 2026-03-02 ; groceries ; 18.40 ", ("2026-03-02", "groceries", 1840)))
check("capital letters and a category of two words", parse("2026-03-09;Eating Out;23.00", ("2026-03-09", "eating out", 2300)))
finish()
'''),
        dict(title="Add it up", brief="""
        Now the program answers Ines's three questions. Write three functions in `summary.py`. Each one takes a list of records.

        - `total(records)` gives the sum in cents. Without records it is 0.
        - `by_category(records)` gives a list of pairs, category and cents. The categories stand in the order in which they first appear. A category may come back later in the list, and it still gets only one pair.
        - `largest(records)` gives the record with the highest amount. If two are equally high, the earlier one wins. Without records the answer is `None`.

        Then let `main` print the summary. `python3 summary.py week.txt` must print exactly this:

        ```
        expenses: 4
        total: 54.85
          groceries: 29.45
          transport: 7.00
          household: 18.40
        largest: 2026-03-02 groceries 18.40
        ```

        For an empty file only the first two lines appear, with `0` and `0.00`. There is no largest expense if nothing was spent.

        `show` in `money.py` writes cents as euros. Test with `week.txt` for now. `march.txt` is the subject of the next step.
        """, check=KIT + "WEEK = '''" + WEEK.lstrip("\n") + "'''\n" + r'''
A = ("2026-05-01", "food", 500)
B = ("2026-05-02", "bus", 250)
C = ("2026-05-03", "food", 125)
D = ("2026-05-04", "books", 500)


def totals():
    f = use("summary", "total")
    return same("three records with 500, 250 and 125 cents", 875, lambda: f([A, B, C])) or same("no records", 0, lambda: f([]))


def categories():
    f = use("summary", "by_category")
    return (same("food 500, bus 250, food 125", [("food", 625), ("bus", 250)], lambda: [tuple(x) for x in f([A, B, C])])
            or same("no records", [], lambda: f([])))


def biggest():
    f = use("summary", "largest")
    return (same("bus 250, food 500, food 125", A, lambda: f([B, A, C]))
            or same("two records with 500 cents, food before books", A, lambda: f([A, B, D]))
            or same("no records", None, lambda: f([])))


def week():
    want = ["expenses: 4", "total: 54.85", "  groceries: 29.45", "  transport: 7.00", "  household: 18.40",
            "largest: 2026-03-02 groceries 18.40"]
    return same_lines("the file week.txt", want, program(WEEK))


check("the total", totals)
check("one pair per category, in order of appearance", categories)
check("the largest expense, and who wins a tie", biggest)
check("the printed summary of week.txt", week)
check("an empty file", lambda: same_lines("an empty file", ["expenses: 0", "total: 0.00"], program("")))
finish()
'''),
        dict(title="The tin disagrees", kind="debug", brief="""
        Ines counted the paper receipts for March by hand: 188.95. The program says something else for `march.txt`. Every line in that file is typed correctly, so the fault is in the code you were given or in yours.

        Do not repair anything yet. First find the place:

        1. Run the program on `march.txt` and note the difference to 188.95.
        2. Decide on one cheap look that cuts the search in half. You can print each record next to its line, for example.
        3. Write the number of the **first** line that is read wrongly into `finding.txt`.

        Then repair the cause, not this one line. Afterwards `18.4` and `18.40` mean the same amount, and `3.05` still means three euros and five cents.
        """, check=KIT + "MARCH = '''" + MARCH.lstrip("\n") + "'''\n" + r'''
def cents(text, expected):
    return same(f"the amount {text!r}", expected, lambda: use("money", "to_cents")(text))


def finding():
    with open("finding.txt", encoding="utf-8") as f:
        numbers = [x.split(":", 1)[1].strip() for x in f.read().splitlines() if x.startswith("line:")]
    if not numbers or not numbers[-1]:
        return "given finding.txt, expected a number after 'line:', received nothing"
    if numbers[-1] != "8":
        return f"given finding.txt, expected the first line that is read wrongly, received {numbers[-1]!r}, which is not that line"


def march():
    got = [x for x in program(MARCH) if x.startswith(("total", "(the program"))]
    return same_lines("the file march.txt (only the line with the total)", ["total: 188.95"], got)


check("the first wrong line is named", finding)
check("one digit after the dot", lambda: cents("18.4", 1840) or cents("0.5", 50))
check("two digits after the dot", lambda: cents("18.40", 1840) or cents("3.05", 305) or cents("0.05", 5))
check("no dot at all", lambda: cents("7", 700) or cents("0", 0))
check("March agrees with the receipts", march)
finish()
'''),
        dict(title="Lines that are not right", brief="""
        Run the program on `april.txt`. It stops at the first bad line, and Ines sees nothing. From now on a bad line is reported and the others are still counted.

        First, `parse_line` refuses a bad line. It raises a `ValueError` with one of these messages, checked in this order:

        | Line | Message |
        |---|---|
        | `2026-04-03;groceries` | `expected 3 parts separated by ;, found 2` |
        | `2026-04-08;;4.10` | `the category is missing` |
        | `2026-04-06;transport;12,50` | `"12,50" is not an amount such as 12.50` |

        An amount is made of digits. After them there may be a dot and one or two more digits. Everything else is refused, for example `abc`, `-3.00`, `1.234`, `12.` and an empty amount.

        Second, write `read_records(lines)`. It returns two lists: the good records and the problems. A problem is a text such as `line 3: expected 3 parts separated by ;, found 2`. Blank lines and lines that start with `#` are skipped without a problem. They still count for the line number, because Ines looks for that line in an editor.

        `python3 summary.py april.txt` then prints:

        ```
        expenses: 3
        total: 35.25
          groceries: 22.15
          household: 9.90
          transport: 3.20
        largest: 2026-04-01 groceries 22.15
        lines to repair: 3
          line 3: expected 3 parts separated by ;, found 2
          line 6: "12,50" is not an amount such as 12.50
          line 7: the category is missing
        ```

        Without problems, the part from `lines to repair` on does not appear.

        If there is no such file, the program prints `There is no file called aprl.txt.` (with the name that was asked for) and ends with `sys.exit(1)`.

        Raising and catching an error looks like this in another program:

        ```python
        def age(text):
            if not text.isdecimal():
                raise ValueError(text + " is not an age")
            return int(text)

        try:
            print(age("ten"))
        except ValueError as problem:
            print("skipped:", problem)
        ```
        """, check=KIT + "APRIL = '''" + APRIL.lstrip("\n") + "'''\n" + r'''
def refused(line, message):
    given, parse_line = f"the line {line!r}", use("summary", "parse_line")
    try:
        got = parse_line(line)
    except ValueError as e:
        if str(e) != message:
            return f"given {given}, expected a ValueError with the message {message!r}, received the message {str(e)!r}"
        return None
    except Exception as e:
        return f"given {given}, expected a ValueError with the message {message!r}, received {type(e).__name__}: {e}"
    return f"given {given}, expected a ValueError with the message {message!r}, received the record {got!r}"


def amounts():
    for text in ("12,50", "abc", "-3.00", "1.234", "12.", "", ".50", "1.2.3", "+5"):
        why = refused(f"2026-04-06;transport;{text}", f'"{text}" is not an amount such as 12.50')
        if why:
            return why


def parts():
    return (refused("2026-04-03;groceries", "expected 3 parts separated by ;, found 2")
            or refused("2026-04-03;groceries;7;card", "expected 3 parts separated by ;, found 4")
            or refused("2026-04-08;;4.10", "the category is missing")
            or refused("2026-04-08; ;abc", "the category is missing"))


def numbers():
    lines = ["# tin", "", "2026-04-01;food;1", "x", "", "2026-04-02;bus;2", "y;z"]
    want = ([("2026-04-01", "food", 100), ("2026-04-02", "bus", 200)],
            ["line 4: expected 3 parts separated by ;, found 1", "line 7: expected 3 parts separated by ;, found 2"])

    def call():
        records, problems = use("summary", "read_records")(lines)
        return [tuple(r) for r in records], list(problems)
    return same(f"the lines {lines!r}", want, call)


def april():
    want = ["expenses: 3", "total: 35.25", "  groceries: 22.15", "  household: 9.90", "  transport: 3.20",
            "largest: 2026-04-01 groceries 22.15", "lines to repair: 3",
            "  line 3: expected 3 parts separated by ;, found 2",
            '  line 6: "12,50" is not an amount such as 12.50', "  line 7: the category is missing"]
    return same_lines("the file april.txt", want, program(APRIL))


def only_bad():
    want = ["expenses: 0", "total: 0.00", "lines to repair: 1", "  line 1: expected 3 parts separated by ;, found 1"]
    return same_lines("a file with the single line 'hello'", want, program("hello\n"))


def missing():
    run = launch("no-such-month.txt")
    want = "There is no file called no-such-month.txt."
    if (run.stdout + run.stderr).strip() != want or run.returncode != 1:
        return f"given a file name that does not exist, expected {want!r} and exit status 1, received {ending(run)!r} and exit status {run.returncode}"


check("missing parts and missing categories are named", parts)
check("amounts that are not amounts", amounts)
check("line numbers count every line", numbers)
check("the printed summary of april.txt", april)
check("a file with nothing but bad lines", only_bad)
check("a file that is not there", missing)
finish()
'''),
        dict(title="Separate the words from the printing", kind="refactor", brief="""
        The program is right, but `main` now reads, calculates, words the summary and prints it. Ines would like the same text in an e-mail one day. That is hard while the text only exists on the screen.

        This step changes how the program is built and nothing about what it does. Move the wording into a new function `report_lines(records, problems)`. It returns the whole summary as a list of lines, for example:

        ```
        report_lines([("2026-05-01", "food", 500)], [])
        gives ["expenses: 1",
               "total: 5.00",
               "  food: 5.00",
               "largest: 2026-05-01 food 5.00"]
        ```

        - The function prints nothing and does not change the two lists it gets.
        - `main` calls it and prints the lines. The output for every file stays the same, down to each space.

        Keep a copy of the output for `week.txt` and `april.txt` before you start, and compare afterwards. If the two differ, undo the last small change instead of searching.
        """, check=KIT + "WEEK = '''" + WEEK.lstrip("\n") + "'''\nAPRIL = '''" + APRIL.lstrip("\n") + "'''\n" + r'''
import random


def expected(records, problems):
    """A second, separately written version of the summary."""
    euros = lambda c: str(c // 100) + "." + str(c % 100).rjust(2, "0")
    out = ["expenses: " + str(len(records)), "total: " + euros(sum(r[2] for r in records))]
    sums = {}
    for _, name, c in records:
        sums[name] = sums.get(name, 0) + c
    out += ["  " + name + ": " + euros(c) for name, c in sums.items()]
    if records:
        top = max(records, key=lambda r: r[2])
        out.append("largest: " + top[0] + " " + top[1] + " " + euros(top[2]))
    if problems:
        out += ["lines to repair: " + str(len(problems))] + ["  " + p for p in problems]
    return out


def example():
    want = ["expenses: 1", "total: 5.00", "  food: 5.00", "largest: 2026-05-01 food 5.00"]
    return same("one record, food for 500 cents, and no problems", want,
                lambda: use("summary", "report_lines")([("2026-05-01", "food", 500)], []))


def many():
    f, rng = use("summary", "report_lines"), random.Random(11)
    for _ in range(200):
        records = [(f"2026-05-{rng.randint(1, 30):02d}", rng.choice(["food", "bus", "books"]), rng.choice([5, 90, 500, 1234]))
                   for _ in range(rng.randint(0, 6))]
        problems = [f"line {n}: the category is missing" for n in range(rng.randint(0, 2))]
        why = same(f"the records {records!r} and {len(problems)} problems", expected(records, problems), lambda: f(records, problems))
        if why:
            return why


def quiet():
    records, problems = [("2026-05-02", "bus", 250), ("2026-05-01", "food", 500)], ["line 9: the category is missing"]
    before = repr((records, problems))
    screen = io.StringIO()
    with contextlib.redirect_stdout(screen):
        use("summary", "report_lines")(records, problems)
    if screen.getvalue():
        return f"given two records, expected report_lines to print nothing, received {screen.getvalue()!r} on the screen"
    if repr((records, problems)) != before:
        return f"given the lists {before}, expected them to stay as they are, received {(records, problems)!r} afterwards"


def unchanged(name, text):
    records, problems = [], []
    for n, line in enumerate(text.splitlines(), 1):
        parts = line.split(";")
        if not line or line.startswith("#"):
            continue
        if len(parts) != 3:
            problems.append(f"line {n}: expected 3 parts separated by ;, found {len(parts)}")
        elif not parts[1]:
            problems.append(f"line {n}: the category is missing")
        elif "," in parts[2]:
            problems.append(f'line {n}: "{parts[2]}" is not an amount such as 12.50')
        else:
            records.append((parts[0], parts[1].lower(), round(float(parts[2]) * 100)))
    return lambda: same_lines(f"the file {name}", expected(records, problems), program(text))


check("the lines come back as a list", example)
check("200 mixed lists give the same words as before", many)
check("nothing is printed and nothing is changed", quiet)
check("week.txt prints as before", unchanged("week.txt", WEEK))
check("april.txt prints as before", unchanged("april.txt", APRIL))
finish()
'''),
        dict(title="Cases that catch a wrong version", kind="tests", brief="""
        Three people in the flat wrote their own `parse_line`. You find them in the folder `suspects`. Each version works for the line that Ines tried, and each breaks one of the rules from the earlier steps.

        `cases.py` holds a list of cases. A case is a line together with what the *rules* say about it: the record, or the word `"refused"`. Run `try_cases.py`. With the one case that is there, nobody is caught.

        Add cases until each of the three differs from the rules at least once, while your own version agrees with all of them.

        - Take the expected answer from the rules, never from a program. A wrong expected answer is found too.
        - Read a suspect slowly and ask which line it would treat differently. Try amounts, the number of parts and the comma.
        - The check also runs a fourth version that you cannot see. It breaks a rule from the first step.
        """, check=KIT + "SUSPECTS = {'ana': r'''" + ANA.replace("'''", '"""') + "''', 'ben': r'''" + BEN + "''', 'cleo': r'''" + CLEO + "'''}\n" + r'''
def reference(line):
    parts = [p.strip() for p in line.split(";")]
    if len(parts) != 3 or not parts[1]:
        return "refused"
    whole, dot, rest = parts[2].partition(".")
    digits = "0123456789"
    if not whole or any(c not in digits for c in whole + rest) or (dot and len(rest) not in (1, 2)):
        return "refused"
    return parts[0], parts[1].lower(), int(whole + (rest + "00")[:2])


def cases():
    found = use("cases", "CASES")
    for case in found:
        if len(case) != 2 or not isinstance(case[0], str):
            raise ValueError(f"a case is a pair of a line and its answer, received {case!r}")
    return [(line, tuple(want) if isinstance(want, list) else want) for line, want in found]


def rules():
    if len(cases()) < 2:
        return f"given cases.py, expected more than the one case that was there, received {len(cases())}"
    for line, want in cases():
        if reference(line) != want:
            return f"given the line {line!r}, expected {reference(line)!r} by the rules, received {want!r} in your case"


def caught(name, function, hint):
    def run():
        for line, want in cases():
            try:
                got = function(line)
            except ValueError:
                got = "refused"
            if got != want:
                return None
        return f"given cases.py (cases so far: {len(cases())}), expected at least one that {name} gets wrong, received none. {hint}"
    return run


def load(source):
    space = {}
    exec(source, space)
    return space["parse_line"]


def unseen(line):
    parts = [p.strip() for p in line.split(";")]
    answer = reference(line)
    return answer if answer == "refused" else (parts[0], parts[1], answer[2])


def own():
    f = use("summary", "parse_line")
    for line, want in cases():
        try:
            got = f(line)
        except ValueError:
            got = "refused"
        if got != want:
            return f"given the line {line!r}, expected {want!r} by your case, received {got!r} from your own parse_line"


check("your expected answers agree with the rules", rules)
check("your own version agrees with your cases", own)
check("the version of Ana is caught", caught("Ana's version", load(SUSPECTS["ana"]), "Look at how it gets from a text to cents."))
check("the version of Ben is caught", caught("Ben's version", load(SUSPECTS["ben"]), "Look at the number of parts."))
check("the version of Cleo is caught", caught("Cleo's version", load(SUSPECTS["cleo"]), "Look at what it does with the amount before it checks it."))
check("the unseen version is caught", caught("the unseen version", unseen, "It breaks a rule about the category from the first step."))
finish()
'''),
    ],
    solution=SOLUTION,
    wrong=[
        ("adds up only neighbours, so a category that returns later appears twice", version(summary_py=swap(DONE, '''    names = []
    for record in records:
        if record[1] not in names:
            names.append(record[1])
    pairs = []
    for name in names:
        pairs.append((name, total([record for record in records if record[1] == name])))
    return pairs
''', '''    pairs = []
    for _, category, cents in records:
        if pairs and pairs[-1][0] == category:
            pairs[-1] = (category, pairs[-1][1] + cents)
        else:
            pairs.append((category, cents))
    return pairs
'''))),
        ("lets the last expense win a tie", version(summary_py=swap(DONE, "record[2] > best[2]", "record[2] >= best[2]"))),
        ("still reads 18.4 as 18 euros and 4 cents", version(money_py=swap(MONEY_DONE, 'int(cents.ljust(2, "0"))', "int(cents or 0)"))),
        ("does not count blank lines and comments for the line number", version(summary_py=swap(DONE, '''        number += 1
        if line.strip() == "" or line.startswith("#"):
            continue
''', '''        if line.strip() == "" or line.startswith("#"):
            continue
        number += 1
'''))),
        ("prints inside report_lines", version(summary_py=swap(DONE, '''            lines.append("  " + problem)
    return lines
''', '''            lines.append("  " + problem)
    for line in lines:
        print(line)
    return []
'''))),
        ("has test cases for ordinary lines only", version(cases_py='''
CASES = [
    ("2026-03-02;groceries;12.50", ("2026-03-02", "groceries", 1250)),
    ("2026-03-03;transport;7", ("2026-03-03", "transport", 700)),
    ("2026-03-05;household;3.25", ("2026-03-05", "household", 325)),
]
''')),
    ],
    design_choices="""
    **Cents or decimal numbers?** Whole cents add up exactly, and you must convert at the two edges, when reading and when printing. Decimal fractions need no conversion, but `0.1 + 0.2` is not `0.3` in Python, and a total can be one cent off. The module `decimal` is exact too. It is worth it when there are currencies with other rules, and it is one more thing to learn.

    **Stop, skip or report?** Stopping at the first bad line is honest and useless to Ines, who would repair the file line by line. Skipping silently is comfortable and gives a total that is wrong without anybody knowing. Reporting costs a second list that has to travel through the program.

    **A tuple or a small class for a record?** A tuple is short, and `record[2]` says nothing about its meaning. A class with `record.cents` reads better and costs a few more lines. For three values in one file both are fine. With a fourth value the class wins.
    """,
    debugging="""
    - Compare with something that does not come from the program: receipts, a sum by hand, a file with two lines.
    - Find the **first** wrong value, not the most visible one. A total is the end of a long chain.
    - Cut the search in half. If the records are right, the fault is in the adding or in the wording. If they are wrong, it is in the reading.
    - Print with `repr(x)`. It shows quotation marks, spaces and the difference between `7` and `"7"`.
    - After a repair, think of the neighbours. If `18.4` was wrong, what about `3.05`?
    """,
    refactor="""
    You did the most important step already: the words are made in one place and printed in another. Two more are worth a look.

    `by_category` walks through all records once per category. That is clear and fast enough for a few hundred lines. A dictionary does it in one walk. Change it, run the checks and compare which version you would rather read in a year.

    The rules for an amount live in `money.py` alone. Keep it that way. As soon as a second place knows what an amount looks like, the two will disagree one day.
    """,
    extensions=[
        "Check the date. `2026-02-30` should be reported like every other problem. Decide first what the message says.",
        "Compare two months: `python3 compare.py march.txt april.txt` prints for each category how much more or less was spent. What happens with a category that only one month has?",
        "Add a fourth, optional part with the name of the person who paid, and work out who still owes how much to the tin.",
        "Print a bar of `#` signs next to each category, scaled so that the longest bar has 30 signs. Decide what a category with a very small share looks like.",
    ],
    rubric={
        "requirements": "The output for `week.txt` and `april.txt` matches the examples exactly. You can name one thing the program does not promise, such as checking dates.",
        "correctness": "`march.txt` gives 188.95. Empty files, files with only bad lines and ties give the answers from the brief, and you can say why.",
        "testing": "`cases.py` has at least one case for each rule, with answers taken from the rules. Each of the four wrong versions is caught, and you can say by which case.",
        "design": "Reading, calculating, wording and printing are separate functions. Only `main` prints. Only `money.py` knows what an amount looks like.",
        "reliability": "A bad line never hides a good one. Every message names the line and the reason. A missing file gives a sentence and not a traceback.",
        "performance": "You can say how often `by_category` walks through the records, and why that is no problem for a few hundred lines.",
        "communication": "`finding.txt` names the first wrong line. The names of functions say what they return, and your hand-off explains the cause of the March fault in two sentences.",
    },
    maintenance=dict(brief="""
    Two months later Ines writes: “We argue about the shopping. Can I see only the groceries?”

    Add an optional second argument with a category. `python3 summary.py week.txt groceries` prints the same summary, made only from the records of that category:

    ```
    expenses: 2
    total: 29.45
      groceries: 29.45
    largest: 2026-03-02 groceries 18.40
    ```

    - Capital letters and spaces around the name do not matter: `Groceries` works too.
    - Lines to repair are still listed, all of them. Nobody knows which category a broken line belongs to.
    - If the category has no expenses, the program prints `There are no expenses for travel.` and ends with exit status 1.
    - Without a second argument nothing changes.
    """, check=KIT + "WEEK = '''" + WEEK.lstrip("\n") + "'''\nAPRIL = '''" + APRIL.lstrip("\n") + "'''\n" + r'''
GROCERIES = ["expenses: 2", "total: 29.45", "  groceries: 29.45", "largest: 2026-03-02 groceries 18.40"]


def april():
    want = ["expenses: 1", "total: 3.20", "  transport: 3.20", "largest: 2026-04-09 transport 3.20", "lines to repair: 3",
            "  line 3: expected 3 parts separated by ;, found 2",
            '  line 6: "12,50" is not an amount such as 12.50', "  line 7: the category is missing"]
    return same_lines("april.txt and the category transport", want, program(APRIL, "transport"))


def nothing():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "week.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(WEEK)
        run = launch(path, "travel")
    want = "There are no expenses for travel."
    if (run.stdout + run.stderr).strip() != want or run.returncode != 1:
        return f"given week.txt and the category travel, expected only {want!r} and exit status 1, received {ending(run)!r} as the last line and exit status {run.returncode}"


def everything():
    want = ["expenses: 4", "total: 54.85", "  groceries: 29.45", "  transport: 7.00", "  household: 18.40",
            "largest: 2026-03-02 groceries 18.40"]
    return same_lines("week.txt without a category", want, program(WEEK))


check("one category", lambda: same_lines("week.txt and the category groceries", GROCERIES, program(WEEK, "groceries")))
check("capital letters and spaces", lambda: same_lines("week.txt and the category ' Groceries '", GROCERIES, program(WEEK, " Groceries ")))
check("broken lines are still listed", april)
check("a category without expenses", nothing)
check("without a category nothing changes", everything)
finish()
''', solution={"summary.py": FILTERED}),
    timeout=30,
)

"""P02 Text statistics. Unicode words, ties, and files that do not fit into memory comfortably."""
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
    return subprocess.run([sys.executable, "-B", "stats.py", *arguments], capture_output=True,
                          encoding="utf-8", timeout=10, env=env, stdin=subprocess.DEVNULL)


def ending(run):
    """The last line that a program wrote."""
    return ((run.stdout + run.stderr).strip().splitlines() or ["nothing"])[-1]


def program(text, *more):
    """The lines that stats.py prints for a file with this text."""
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "text.txt")
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        extra = []
        for i, body in enumerate(more):
            extra.append(os.path.join(folder, f"extra{i}.txt"))
            with open(extra[-1], "w", encoding="utf-8", newline="") as f:
                f.write(body)
        run = launch(path, *extra)
    if run.returncode:
        return ["(the program stopped) " + ending(run)]
    return run.stdout.replace(path, "text.txt").splitlines()

'''

# A second way to split a line, used to check the learner's way. It first turns every character
# into one of the classes L (letter), M (mark), ' and space, and then cuts by position.
ORACLE = r'''
import random
import re
import unicodedata


def split_again(line):
    line = unicodedata.normalize("NFC", line).lower()
    kinds = ""
    for c in line:
        kinds += "L" if c.isalpha() else "M" if unicodedata.category(c)[0] == "M" else "'" if c in "'\u2019" else " "
    return [line[m.start():m.end()].replace("\u2019", "'") for m in re.finditer(r"L[LM]*(?:'L[LM]*)*", kinds)]


def mixed_lines(pieces, count, seed):
    rng = random.Random(seed)
    return ["".join(rng.choice(pieces) for _ in range(rng.randint(0, 9))) for _ in range(count)]


def peak_of(call):
    """How many kilobytes the call needed at its worst moment, and what it returned."""
    import tracemalloc
    call_result = None
    tracemalloc.start()
    try:
        call_result = call()
        return tracemalloc.get_traced_memory()[1] // 1024, call_result
    finally:
        tracemalloc.stop()

'''

HARBOUR = """
The harbour wakes before the town does.
Nets dry on the wall, and the gulls count them twice.
“Don’t wake the harbour master,” says Signe. “He’s been up since two.”
The blåbær jam is for the crew, and the rømme is for nobody’s cat.
At 6 o'clock the ferry comes in, and the town is awake.
"""

# The accents in lines 2 and 3 are partly stored as characters of their own.
MARKET = """
Saturday market. The first stall on the left is the café.
The cafe\u0301 sells cre\u0300me bru\u0302le\u0301e by the slice.
Ask at the cafe\u0301 for the key. The café closes at four.
A sign over the book stall reads \u1ecd\u0300r\u1ecd\u0300, which is Yoruba for word.
"""

COMMON = """
the
and
a
is
for
at
on
"""

WORDS = '''
"""Splitting a line into words."""


def words(line):
    """The words of one line. A rough version: it only cuts at spaces."""
    return line.split()
'''

STATS = '''
"""Statistics about a text. Run it with: python3 stats.py texts/harbour.txt"""
import sys

from words import words


def main(arguments):
    path = arguments[0] if arguments else "texts/harbour.txt"
    with open(path, encoding="utf-8") as f:
        text = f.read()
    print(f"lines: {len(text.splitlines())}")
    print(f"words: {len(words(text))}, roughly")


if __name__ == "__main__":
    main(sys.argv[1:])
'''

FINDING = """
One kind of character in texts/market.txt breaks words apart.
Write the Unicode name of one such character after the colon.
unicodedata.name(c) gives the name of the character c.
name:
"""

TESTS = '''
"""Tests for words(line). Every function whose name starts with test_ is run."""
from words import words


def test_two_plain_words():
    assert words("salt wind") == ["salt", "wind"]
'''

TRY_TESTS = '''
"""Runs test_words.py on your own words function and on the versions in suspects."""
import importlib
import sys


def first_failure(module):
    """The name of the first test that fails for this module, or None."""
    sys.modules["words"] = importlib.import_module(module)
    sys.modules.pop("test_words", None)
    tests = importlib.import_module("test_words")
    for name in dir(tests):
        if name.startswith("test_"):
            try:
                getattr(tests, name)()
            except AssertionError:
                return name


if __name__ == "__main__":
    for module in ("words", "suspects.pattern", "suspects.strip", "suspects.numbers"):
        failed = first_failure(module)
        print(f"{module}: " + (f"caught by {failed}" if failed else "passes every test"))
'''

PATTERN = '''
"""Finds words with a pattern."""
import re


def words(line):
    line = line.lower().replace("\u2019", "'")
    return re.findall(r"[a-z]+(?:'[a-z]+)*", line)
'''

STRIP = '''
"""Cuts at spaces and removes signs at both ends."""
import string


def words(line):
    line = line.lower().replace("\u2019", "'")
    pieces = [piece.strip(string.punctuation + "\u201c\u201d") for piece in line.split()]
    return [piece for piece in pieces if piece and not piece.isdigit()]
'''

NUMBERS = '''
"""Walks through the line."""


def words(line):
    line = line.lower().replace("\u2019", "'")
    found = []
    word = ""
    for i, c in enumerate(line):
        if c.isalnum() or (c == "'" and word and line[i + 1:i + 2].isalnum()):
            word += c
        elif word:
            found.append(word)
            word = ""
    if word:
        found.append(word)
    return found
'''

WORDS_DONE = '''
"""Splitting a line into words."""
import unicodedata


def is_mark(c):
    """True for an accent or another sign that is stored after its letter."""
    return unicodedata.category(c).startswith("M")


def words(line):
    """The words of one line, in small letters.

    A word is a run of letters. An apostrophe between two letters belongs to
    it, and so does an accent that is stored as a character of its own.
    """
    line = unicodedata.normalize("NFC", line).replace("\u2019", "'").lower()
    found = []
    word = ""
    for i, c in enumerate(line):
        if c.isalpha() or (word and is_mark(c)):
            word += c
        elif c == "'" and word and line[i + 1:i + 2].isalpha():
            word += c
        elif word:
            found.append(word)
            word = ""
    if word:
        found.append(word)
    return found
'''

STATS_DONE = '''
"""Statistics about a text. Run it with: python3 stats.py texts/harbour.txt"""
import sys

from words import words


class Tally:
    """Statistics that grow line by line. It keeps the counts and never the text."""

    def __init__(self):
        self.lines = 0
        self.counts = {}

    def add(self, line):
        self.lines += 1
        for word in words(line):
            self.counts[word] = self.counts.get(word, 0) + 1

    def result(self):
        """Everything known so far. Asking changes nothing."""
        total = sum(self.counts.values())
        characters = sum(len(word) * count for word, count in self.counts.items())
        size = max((len(word) for word in self.counts), default=0)
        return {
            "lines": self.lines,
            "words": total,
            "different": len(self.counts),
            "average": characters / total if total else 0.0,
            "longest": sorted(word for word in self.counts if len(word) == size),
            "counts": dict(self.counts),
        }


def summarise(lines):
    """All statistics in one walk through the lines."""
    tally = Tally()
    for line in lines:
        tally.add(line)
    return tally.result()


def count_words(lines):
    """How often each word occurs. The lines may come from a list, a file or a generator."""
    return summarise(lines)["counts"]


def top(counts, n):
    """The n most frequent words with their counts, and everybody who ties with the last one."""
    ranked = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    if n <= 0 or len(ranked) <= n:
        return ranked[:max(n, 0)]
    last = ranked[n - 1][1]
    return [pair for pair in ranked if pair[1] >= last]


def report(result):
    lines = [f"lines: {result['lines']}", f"words: {result['words']}", f"different words: {result['different']}"]
    if result["words"]:
        lines.append(f"average length: {result['average']:.1f}")
        lines.append("longest: " + ", ".join(result["longest"]))
        lines.append("most common:")
        for word, count in top(result["counts"], 3):
            lines.append(f"  {word} {count}")
    return lines


def main(arguments):
    path = arguments[0] if arguments else "texts/harbour.txt"
    try:
        with open(path, encoding="utf-8") as f:
            result = summarise(f)
    except FileNotFoundError:
        print(f"There is no file called {path}.")
        sys.exit(1)
    except UnicodeDecodeError:
        print(f"{path} is not UTF-8 text.")
        sys.exit(1)
    for line in report(result):
        print(line)


if __name__ == "__main__":
    main(sys.argv[1:])
'''

TESTS_DONE = '''
"""Tests for words(line). Every function whose name starts with test_ is run."""
from words import words


def test_two_plain_words():
    assert words("salt wind") == ["salt", "wind"]


def test_letters_outside_a_to_z():
    assert words("Blåbær, Straße") == ["blåbær", "straße"]


def test_apostrophes_inside_and_outside():
    assert words("Don’t say 'boats' or dogs'") == ["don't", "say", "boats", "or", "dogs"]


def test_hyphens_and_digits_separate():
    assert words("snow-white 40 x3y") == ["snow", "white", "x", "y"]


def test_a_line_without_words():
    assert words(" 12 - ' ") == []


def test_an_accent_of_its_own():
    assert words("cafe\\u0301 noir") == ["caf\\u00e9", "noir"]
'''

SOLUTION = {"words.py": WORDS_DONE, "stats.py": STATS_DONE, "test_words.py": TESTS_DONE,
            "finding.txt": FINDING.replace("name:\n", "name: COMBINING ACUTE ACCENT\n")}


def version(**changes):
    """The reference solution with some files replaced."""
    return dict(SOLUTION, **{name.replace("_py", ".py"): body for name, body in changes.items()})


SKIPPING = swap(swap(swap(swap(STATS_DONE, '''def report(result):
    lines =''', '''def report(result, skipped=()):
    """The lines to print. Skipped words are missing from the list of common words only."""
    lines ='''), '''        lines.append("most common:")
        for word, count in top(result["counts"], 3):
            lines.append(f"  {word} {count}")
''', '''        kept = {word: count for word, count in result["counts"].items() if word not in skipped}
        if kept:
            lines.append("most common:")
        for word, count in top(kept, 3):
            lines.append(f"  {word} {count}")
'''), '''    path = arguments[0] if arguments else "texts/harbour.txt"
    try:
        with open(path, encoding="utf-8") as f:
            result = summarise(f)
''', '''    path = arguments[0] if arguments else "texts/harbour.txt"
    skipped = {}
    try:
        with open(path, encoding="utf-8") as f:
            result = summarise(f)
        if len(arguments) > 1:
            path = arguments[1]
            with open(path, encoding="utf-8") as f:
                skipped = count_words(f)
'''), "in report(result):", "in report(result, skipped):")

project(
    id="P02", kind="foundation", title="Which text fits the class?", minutes=300,
    prereqs=["B01-L04", "B01-L07", "B02-L04", "B03-L01", "B00-L10"],
    story="""
    Tomasz runs a reading hour for adults in a town library. The group learns Norwegian, English and French side by side, and every week Tomasz has to pick a text of the right size. Tomasz wants to see how long a text is, how many different words it has, which words come up most and which are the longest.

    The programs Tomasz tried were made for English. They tore `blåbær` into three pieces and counted `don’t` and `don't` as two words. One of them opened a collection of old novels, a single file of 300 MB, and froze the library computer.

    You build a small text counter that treats every alphabet with the same care and reads one line at a time. The starting program counts pieces between spaces, which is roughly right and wrong in every detail that matters to Tomasz.
    """,
    constraints="""
    - Texts are UTF-8 files. Another encoding is refused with a sentence, never guessed.
    - Memory must not grow with the length of the text. It may grow with the number of *different* words.
    - A lambda, a generator or a class is allowed where it helps. None of them is a goal.
    - Words are compared in small letters. The alphabetical order is the plain order of Python, so å comes after z. For Norwegian that happens to be right. For French, é after z is not.
    - Python 3.9 or newer, without extra packages. `unicodedata` is part of Python.
    """,
    files={"stats.py": STATS, "words.py": WORDS, "texts/harbour.txt": HARBOUR, "texts/market.txt": MARKET, "texts/common.txt": COMMON,
           "finding.txt": FINDING, "test_words.py": TESTS, "try_tests.py": TRY_TESTS,
           "suspects/pattern.py": PATTERN, "suspects/strip.py": STRIP, "suspects/numbers.py": NUMBERS},
    milestones=[
        dict(title="What is a word?", brief="""
        Rewrite `words(line)` in `words.py`. It returns the words of one line as a list, in small letters.

        - A word is a run of letters, from any alphabet. `c.isalpha()` knows them all.
        - An apostrophe between two letters belongs to the word. At the start or the end it does not.
        - There are two kinds of apostrophe, `'` and `’`. In the result it is always `'`, so that `don’t` and `don't` are the same word.
        - Everything else separates words: spaces, digits, hyphens, underscores, quotation marks.

        | Line | Words |
        |---|---|
        | `Blåbær og rømme, 40 kr` | `blåbær`, `og`, `rømme`, `kr` |
        | `Don’t panic, it's 3 o'clock` | `don't`, `panic`, `it's`, `o'clock` |
        | `'Boats' and dogs'` | `boats`, `and`, `dogs` |
        | `snow-white line_2 x3y` | `snow`, `white`, `line`, `x`, `y` |

        A line without letters gives an empty list. Do not forget the word at the very end of a line.
        """, check=KIT + ORACLE + r'''
def split(line, *expected):
    return lambda: same(f"the line {line!r}", list(expected), lambda: use("words", "words")(line))


def nothing():
    f = use("words", "words")
    for line in ("", "\n", " 12 -- ' ", "\u2019\u2019 3_4"):
        why = same(f"the line {line!r}", [], lambda: f(line))
        if why:
            return why


def mixed():
    f = use("words", "words")
    for line in mixed_lines(["a", "B", "\u00e9", "\u00f8", "\u00df", "\u0436", "'", "\u2019", " ", "-", "3", ",", "_"], 400, 21):
        why = same(f"the line {line!r}", split_again(line), lambda: f(line))
        if why:
            return why


check("letters of every alphabet", split("Bl\u00e5b\u00e6r og r\u00f8mme, 40 kr", "bl\u00e5b\u00e6r", "og", "r\u00f8mme", "kr"))
check("apostrophes inside a word", split("Don\u2019t panic, it's 3 o'clock", "don't", "panic", "it's", "o'clock"))
check("apostrophes at the edge of a word", split("'Boats' and dogs'", "boats", "and", "dogs"))
check("hyphens, digits and underscores separate", split("snow-white line_2 x3y", "snow", "white", "line", "x", "y"))
check("a line without words", nothing)
check("400 mixed lines agree with a second method", mixed)
finish()
'''),
        dict(title="Count without holding the text", brief="""
        Write `count_words(lines)` in `stats.py`. It returns a dictionary from each word to the number of times it occurs.

        ```
        count_words(["Sea, boat, sea\\n", "The boat\\n"])
        gives {"sea": 2, "boat": 2, "the": 1}
        ```

        `lines` can be a list, an open file or a generator. All three can be walked through with `for line in lines`. An open file hands over one line at a time, so the program never needs the whole text.

        - Hold one line at a time. Never collect the lines in a list and never join them into one long text.
        - A word does not reach across the end of a line, not even if the line has no line break at its end.
        - Then change `main`: use the open file directly and print the exact number of words, so `words: 55` for `texts/harbour.txt`, without the word “roughly”.

        The check watches the memory while about 900,000 characters go by. The counts need a few kilobytes, the whole text would need close to a megabyte.
        """, check=KIT + ORACLE + "HARBOUR = '''" + HARBOUR.lstrip("\n") + "'''\n" + r'''
def small():
    return same("the lines 'Sea, boat, sea' and 'The boat'", {"sea": 2, "boat": 2, "the": 1},
                lambda: dict(use("stats", "count_words")(["Sea, boat, sea\n", "The boat\n"])))


def generator():
    return same("a generator with the lines 'net', 'NET' and 'rope'", {"net": 2, "rope": 1},
                lambda: dict(use("stats", "count_words")(line for line in ("net\n", "NET\n", "rope\n"))))


def edges():
    return (same("the lines 'sea' and 'gull' without line breaks", {"sea": 1, "gull": 1}, lambda: dict(use("stats", "count_words")(["sea", "gull"])))
            or same("no lines at all", {}, lambda: dict(use("stats", "count_words")([]))))


def memory():
    f = use("stats", "count_words")
    lines = (f"{'salt wind rope ' * 19}{'net' if n % 2 else 'sail'}\n" for n in range(3000))
    peak, got = peak_of(lambda: dict(f(lines)))
    want = {"salt": 57000, "wind": 57000, "rope": 57000, "net": 1500, "sail": 1500}
    if got != want:
        return f"given 3000 long lines, expected {want!r}, received {got!r}"
    if peak > 400:
        return f"given 3000 lines with 900,000 characters in total, expected to need less than 400 KB, received a peak of {peak} KB"


def printed():
    got = [x for x in program(HARBOUR) if x.startswith(("words", "(the program"))]
    return same_lines("texts/harbour.txt (only the line with the number of words)", ["words: 55"], got)


check("words are counted over several lines", small)
check("lines from a generator", generator)
check("lines without a line break, and no lines", edges)
check("the text is not kept in memory", memory)
check("the program prints the exact number of words", printed)
finish()
'''),
        dict(title="The top of the list, fair to ties", brief="""
        Write `top(counts, n)` in `stats.py`. It returns pairs of word and count. The most frequent word comes first. Words with the same count are in alphabetical order.

        Tomasz has one more wish. If the list has room for two and three words share the second place, nobody should drop out because of the alphabet. So every word that ties with the last place is included:

        ```
        counts = {"net": 2, "sea": 3, "boat": 2, "salt": 1}

        top(counts, 1) gives [("sea", 3)]
        top(counts, 2) gives [("sea", 3), ("boat", 2), ("net", 2)]
        top(counts, 9) gives all four, "salt" last
        ```

        For `n` equal to 0 the list is empty.

        Then let the program end its output with the top 3. For `texts/harbour.txt` the last lines are:

        ```
        most common:
          the 10
          and 3
          is 3
        ```

        Each word stands after two spaces and is followed by one space and its count.
        """, check=KIT + ORACLE + "HARBOUR = '''" + HARBOUR.lstrip("\n") + "'''\n" + r'''
COUNTS = {"net": 2, "sea": 3, "boat": 2, "salt": 1}


def top(n, expected, counts=COUNTS):
    return same(f"the counts {counts!r} and n = {n}", expected, lambda: [tuple(p) for p in use("stats", "top")(dict(counts), n)])


def mixed():
    rng = random.Random(8)
    for _ in range(300):
        counts = {w: rng.randint(1, 4) for w in rng.sample("abcdefgh", rng.randint(0, 8))}
        n = rng.randint(0, 9)
        # A word belongs to the list if fewer than n words are strictly more frequent.
        chosen = [w for w in counts if sum(c > counts[w] for c in counts.values()) < n]
        want = []
        for size in (4, 3, 2, 1):
            want += [(w, size) for w in sorted(chosen) if counts[w] == size]
        why = top(n, want, counts)
        if why:
            return why


def printed(name, text, want):
    def run():
        got = program(text)
        start = got.index("most common:") if "most common:" in got else len(got)
        return same_lines(f"{name} (from the line 'most common:' on)", want, got[start:] if start < len(got) else got[-1:])
    return run


check("the most frequent word is first", lambda: top(1, [("sea", 3)]))
check("ties with the last place are included", lambda: top(2, [("sea", 3), ("boat", 2), ("net", 2)]))
check("a list that is longer than the text needs", lambda: top(9, [("sea", 3), ("boat", 2), ("net", 2), ("salt", 1)]))
check("room for nobody", lambda: top(0, []))
check("300 mixed counts agree with a second method", mixed)
check("the program ends with the top 3", printed("texts/harbour.txt", HARBOUR, ["most common:", "  the 10", "  and 3", "  is 3"]))
check("the program shows a tie for the third place", printed("the text 'a a a b b c d'", "a a a b b c d\n", ["most common:", "  a 3", "  b 2", "  c 1", "  d 1"]))
finish()
'''),
        dict(title="Two words that look the same", kind="debug", brief="""
        Run the program on `texts/market.txt` and read the file next to it. The café is mentioned four times. The report says something else, and if you print all counts you find words that are not in the text, such as `cre` and `me`.

        Both files on the shelf look perfectly normal on the screen. Do not change `words` yet. First find the cause:

        1. Take one line with a wrong result. Make it shorter as long as the result stays wrong.
        2. Look at what the computer has, not at what the screen shows. `print(ascii(text))` writes every unusual character as its number, and `len(text)` counts them.
        3. Write the name of a character that breaks the words into `finding.txt`. `unicodedata.name(c)` gives you the name.

        Then repair `words` so that this holds:

        - The two ways of storing `café` give the same word. Both have 4 characters in the result.
        - Some letters exist only in the longer form. The Yoruba word in the last line of the file is one of them. It must stay in one piece.
        - Everything from the first step still holds.

        `unicodedata.normalize("NFC", text)` joins a letter and its accent into one character wherever Unicode has such a character. That is most of the way, and not all of it.
        """, check=KIT + ORACLE + "MARKET = '''" + MARKET.lstrip("\n") + "'''\n" + r'''
def split(line, expected):
    return same(f"the line {ascii(line)}", [ascii(w) for w in expected], lambda: [ascii(w) for w in use("words", "words")(line)])


def finding():
    with open("finding.txt", encoding="utf-8") as f:
        names = [x.split(":", 1)[1].strip().upper() for x in f.read().splitlines() if x.startswith("name:")]
    if not names or not names[-1]:
        return "given finding.txt, expected the name of a character after 'name:', received nothing"
    try:
        c = unicodedata.lookup(names[-1])
    except KeyError:
        return f"given finding.txt, expected a name that Unicode knows, received {names[-1]!r}"
    if c not in MARKET or unicodedata.category(c) != "Mn":
        return f"given finding.txt, expected a character that breaks a word in market.txt, received {names[-1]!r}, which does not"


def mixed():
    f = use("words", "words")
    for line in mixed_lines(["a", "B", "e", "e\u0301", "\u00e9", "\u1ecd\u0300", "o\u0302", "'", "\u2019", " ", "-", "3"], 400, 34):
        want = [ascii(w) for w in split_again(line)]
        why = same(f"the line {ascii(line)}", want, lambda: [ascii(w) for w in f(line)])
        if why:
            return why


def market():
    got = program(MARKET)
    start = got.index("most common:") if "most common:" in got else 0
    return same_lines("texts/market.txt (from the line 'most common:' on)", ["most common:", "  the 9", "  caf\u00e9 4", "  at 2", "  for 2", "  is 2", "  stall 2"], got[start:])


check("the cause is named", finding)
check("both ways of storing an accent give one word", lambda: split("cafe\u0301 caf\u00e9", ["caf\u00e9", "caf\u00e9"]))
check("an accent in the middle does not cut a word", lambda: split("Cre\u0300me bru\u0302le\u0301e", ["cr\u00e8me", "br\u00fbl\u00e9e"]))
check("a letter without a short form stays whole", lambda: split("reads \u1ecd\u0300r\u1ecd\u0300, which", ["reads", "\u1ecd\u0300r\u1ecd\u0300", "which"]))
check("400 mixed lines agree with a second method", mixed)
check("the caf\u00e9 is counted four times", market)
finish()
'''),
        dict(title="The whole report in one walk", brief="""
        Write `summarise(lines)` in `stats.py`. It walks through the lines **once** and returns a dictionary with six entries. For the two lines `Sea, boat, sea` and `The boat` they are:

        | Key | Value | Meaning |
        |---|---|---|
        | `lines` | 2 | number of lines |
        | `words` | 5 | number of words |
        | `different` | 3 | number of different words |
        | `average` | 3.4 | characters per word |
        | `longest` | `["boat"]` | all longest words, in alphabetical order |
        | `counts` | `{"sea": 2, "boat": 2, "the": 1}` | as before |

        A generator can be used up only once. A second walk through it finds nothing. Without words, `average` is 0.0 and `longest` is an empty list.

        The program now prints everything. For `texts/harbour.txt`:

        ```
        lines: 5
        words: 55
        different words: 39
        average length: 3.9
        longest: nobody's
        most common:
          the 10
          and 3
          is 3
        ```

        - The average has one digit after the dot, as `f"{value:.1f}"` writes it. Several longest words are joined with a comma and a space.
        - For a text without words the report ends after `different words: 0`.
        - If there is no such file, it prints `There is no file called x.txt.` with the given name. If the file is not UTF-8, it prints `x.txt is not UTF-8 text.` In both cases nothing else is printed and the exit status is 1.

        Think about *when* Python notices a wrong byte in the middle of a file that it reads line by line.
        """, check=KIT + ORACLE + "HARBOUR = '''" + HARBOUR.lstrip("\n") + "'''\n" + r'''
def tidy(result):
    result = dict(result)
    result["average"] = round(result["average"], 6)
    return result


def example():
    want = {"lines": 2, "words": 5, "different": 3, "average": 3.4, "longest": ["boat"], "counts": {"sea": 2, "boat": 2, "the": 1}}
    return same("the lines 'Sea, boat, sea' and 'The boat'", want, lambda: tidy(use("stats", "summarise")(["Sea, boat, sea\n", "The boat\n"])))


def once():
    want = {"lines": 3, "words": 3, "different": 3, "average": 3.666667, "longest": ["gull", "kelp"], "counts": {"kelp": 1, "gull": 1, "sea": 1}}
    return same("a generator with the lines 'kelp', 'gull' and 'sea'", want, lambda: tidy(use("stats", "summarise")(x for x in ("kelp\n", "gull\n", "sea\n"))))


def without_words():
    want = {"lines": 1, "words": 0, "different": 0, "average": 0.0, "longest": [], "counts": {}}
    return (same("the line '12 - 13'", want, lambda: tidy(use("stats", "summarise")(["12 - 13\n"])))
            or same_lines("a file with the line '12 - 13'", ["lines: 1", "words: 0", "different words: 0"], program("12 - 13\n")))


def harbour():
    want = ["lines: 5", "words: 55", "different words: 39", "average length: 3.9", "longest: nobody's", "most common:", "  the 10", "  and 3", "  is 3"]
    return same_lines("texts/harbour.txt", want, program(HARBOUR))


def ties():
    want = ["lines: 1", "words: 3", "different words: 3", "average length: 3.7", "longest: gull, kelp", "most common:", "  gull 1", "  kelp 1", "  sea 1"]
    return same_lines("the text 'kelp gull sea'", want, program("kelp gull sea\n"))


def refused():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "old.txt")
        with open(path, "wb") as f:
            f.write(b"salt wind\n" * 30000 + b"bl\xe5b\xe6r\n")
        for name, want in ((path, f"{path} is not UTF-8 text."), ("no-such-text.txt", "There is no file called no-such-text.txt.")):
            run = launch(name)
            if (run.stdout + run.stderr).strip() != want or run.returncode != 1:
                given = "a file with 30,000 good lines and one wrong byte near the end" if name == path else "a file name that does not exist"
                return (f"given {given}, expected only {want.replace(path, 'old.txt')!r} and exit status 1, "
                        f"received {ending(run).replace(path, 'old.txt')!r} as the last line and exit status {run.returncode}")


def memory():
    main = use("stats", "main")
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "long.txt")
        with open(path, "w", encoding="utf-8") as f:
            for _ in range(3000):
                f.write("salt wind rope " * 20 + "\n")
        peak, _ = peak_of(lambda: main([path]))
    if peak > 500:
        return f"given a file with 900,000 characters, expected main to need less than 500 KB, received a peak of {peak} KB"


check("the six entries", example)
check("lines from a generator are walked through once", once)
check("a text without words", without_words)
check("the printed report of texts/harbour.txt", harbour)
check("several longest words", ties)
check("a missing file and a file in another encoding", refused)
check("the program never holds the whole text", memory)
finish()
'''),
        dict(title="Give the counting a home", kind="refactor", brief="""
        `summarise` does everything inside one loop. Tomasz would like to see the statistics grow while a long text is being read, and the loop allows nobody to look in.

        Move the counting into a class `Tally` in `stats.py`:

        - `Tally()` starts with nothing.
        - `tally.add(line)` takes in one line.
        - `tally.result()` returns the same six entries as `summarise`. It may be asked at any time, also between two lines, and asking changes nothing.

        `summarise(lines)` stays, with the same answers as before. It now uses a `Tally`. The printed report does not change by a single character.

        Two things often go wrong here. Two tallies must not share their counts. And whoever gets a result may change it, for example by removing a word from `counts`, without damaging the tally.
        """, check=KIT + ORACLE + "HARBOUR = '''" + HARBOUR.lstrip("\n") + "'''\n" + r'''
def tidy(result):
    result = dict(result)
    result["average"] = round(result["average"], 6)
    return result


def by_hand(lines):
    found = [w for line in lines for w in split_again(line)]
    size = max([len(w) for w in found] or [0])
    return {"lines": len(lines), "words": len(found), "different": len(set(found)),
            "average": round(len("".join(found)) / len(found), 6) if found else 0.0,
            "longest": sorted({w for w in found if len(w) == size}), "counts": {w: found.count(w) for w in set(found)}}


def texts():
    pieces = ["a", "bo", "sea", "net's", " ", " ", " ", "-", "\u00f8re"]
    return [mixed_lines(pieces, n % 5, 500 + n) for n in range(150)]


def before():
    f = use("stats", "summarise")
    for lines in texts():
        why = same(f"the lines {lines!r}", by_hand(lines), lambda: tidy(f(lines)))
        if why:
            return why


def fed(lines):
    tally = use("stats", "Tally")()
    for line in lines:
        tally.add(line)
    return tally


def step_by_step():
    for lines in texts():
        why = same(f"a Tally with the lines {lines!r}", by_hand(lines), lambda: tidy(fed(lines).result()))
        if why:
            return why


def between():
    tally = fed(["sea boat"])
    tally.result()
    first = tidy(tally.result())
    tally.add("sea")
    return (same("a Tally with 'sea boat', asked twice", by_hand(["sea boat"]), lambda: first)
            or same("the same Tally after one more line 'sea'", by_hand(["sea boat", "sea"]), lambda: tidy(tally.result())))


def apart():
    a, b = fed(["sea"]), fed(["rope rope"])
    got = a.result()
    got["counts"].clear()
    got["longest"].append("x")
    return (same("a Tally with 'sea', after somebody emptied the counts of an earlier result", by_hand(["sea"]), lambda: tidy(a.result()))
            or same("a second Tally with 'rope rope'", by_hand(["rope rope"]), lambda: tidy(b.result())))


def printed():
    want = ["lines: 5", "words: 55", "different words: 39", "average length: 3.9", "longest: nobody's", "most common:", "  the 10", "  and 3", "  is 3"]
    return same_lines("texts/harbour.txt", want, program(HARBOUR))


check("summarise answers as before on 150 texts", before)
check("a tally fed line by line gives the same", step_by_step)
check("asking in between changes nothing", between)
check("tallies and results are independent", apart)
check("the printed report is unchanged", printed)
finish()
'''),
        dict(title="Tests that catch other people's word splitters", kind="tests", brief="""
        The library network collects word splitters. Three are in the folder `suspects`, and each looks reasonable. Each breaks at least one rule from the first step.

        Write tests in `test_words.py`. A test is a function whose name starts with `test_`. It calls `words` and compares with `assert`:

        ```python
        def test_two_plain_words():
            assert words("salt wind") == ["salt", "wind"]
        ```

        `python3 try_tests.py` runs your file on your own version and on the three suspects, and says who was caught by which test.

        - Your own version must pass every test. So must any other version that follows the rules.
        - Write at least 4 tests, one idea per test. When one fails, its name should already say what is wrong.
        - The check also runs two versions that you cannot see. One loses a word that ends together with the line. One treats the two kinds of apostrophe as different.
        """, check=KIT + ORACLE + "SUSPECTS = {'pattern': r'''" + PATTERN + "''', 'strip': r'''" + STRIP + "''', 'numbers': r'''" + NUMBERS + "'''}\n" + r'''
import types


def outcome(source):
    """Runs test_words.py against one version of words.py. Returns (number of tests, first failure)."""
    module = types.ModuleType("words")
    if callable(source):
        module.words = source
    else:
        exec(compile(source, "words.py", "exec"), module.__dict__)
    saved = sys.modules.get("words")
    sys.modules["words"] = module
    try:
        space = {"__name__": "test_words"}
        with open("test_words.py", encoding="utf-8") as f:
            exec(compile(f.read(), "test_words.py", "exec"), space)
        tests = [(k, v) for k, v in space.items() if k.startswith("test_") and callable(v)]
        for name, test in tests:
            try:
                test()
            except Exception as e:
                return len(tests), f"{name} failed with {type(e).__name__} {e}".strip()
        return len(tests), None
    finally:
        sys.modules.pop("words")
        if saved is not None:
            sys.modules["words"] = saved


def own():
    with open("words.py", encoding="utf-8") as f:
        count, failure = outcome(f.read())
    if failure:
        return f"given your own words.py, expected every test to pass, received: {failure}"
    if count < 4:
        return f"given test_words.py, expected at least 4 tests, received {count}"


def fair():
    failure = outcome(split_again)[1]
    if failure:
        return f"given another version that follows the rules, expected every test to pass, received: {failure}"


def caught(source, given):
    def run():
        if outcome(source)[1] is None:
            return f"given {given}, expected at least one failing test, received none"
    return run


def forgets_the_end(line):
    found = split_again(line)
    return found[:-1] if found and line[-1:].isalpha() else found


def two_apostrophes(line):
    again, found = split_again(line.replace("\u2019", "\u02bc")), []
    return [w.replace("\u02bc", "\u2019") for w in again]


check("your own version passes at least 4 tests", own)
check("another correct version passes too", fair)
check("suspects/pattern.py is caught", caught(SUSPECTS["pattern"], "suspects/pattern.py, which knows only 26 letters"))
check("suspects/strip.py is caught", caught(SUSPECTS["strip"], "suspects/strip.py, which looks only at the ends of a piece"))
check("suspects/numbers.py is caught", caught(SUSPECTS["numbers"], "suspects/numbers.py, which uses isalnum"))
check("a version that forgets the last word is caught", caught(forgets_the_end, "a version that loses a word at the very end of the line"))
check("a version with two kinds of apostrophe is caught", caught(two_apostrophes, "a version that leaves the curly apostrophe as it is"))
finish()
'''),
    ],
    solution=SOLUTION,
    wrong=[
        ("cuts the list after n words, so the alphabet decides who is in", version(stats_py=swap(STATS_DONE, '''    last = ranked[n - 1][1]
    return [pair for pair in ranked if pair[1] >= last]
''', '''    return ranked[:n]
'''))),
        ("collects all lines in a list before it counts", version(stats_py=swap(STATS_DONE, '''    tally = Tally()
    for line in lines:
''', '''    tally = Tally()
    for line in list(lines):
'''))),
        ("normalises accents and still cuts where no short form exists", version(words_py=swap(WORDS_DONE, "c.isalpha() or (word and is_mark(c))", "c.isalpha()"))),
        ("counts the lines in one walk and the words in a second one", version(stats_py=swap(STATS_DONE, '''    tally = Tally()
    for line in lines:
        tally.add(line)
    return tally.result()
''', '''    number = sum(1 for _ in lines)
    tally = Tally()
    for line in lines:
        tally.add(line)
    return dict(tally.result(), lines=number)
'''))),
        ("hands out its own dictionary, so a reader can damage the tally", version(stats_py=swap(STATS_DONE, '"counts": dict(self.counts),', '"counts": self.counts,'))),
        ("catches the wrong encoding only while opening the file", version(stats_py=swap(STATS_DONE, '''    try:
        with open(path, encoding="utf-8") as f:
            result = summarise(f)
    except FileNotFoundError:
        print(f"There is no file called {path}.")
        sys.exit(1)
    except UnicodeDecodeError:
        print(f"{path} is not UTF-8 text.")
        sys.exit(1)
''', '''    try:
        f = open(path, encoding="utf-8")
    except FileNotFoundError:
        print(f"There is no file called {path}.")
        sys.exit(1)
    except UnicodeDecodeError:
        print(f"{path} is not UTF-8 text.")
        sys.exit(1)
    with f:
        result = summarise(f)
'''))),
        ("tests only plain English words", version(test_words_py='''
from words import words


def test_two():
    assert words("salt wind") == ["salt", "wind"]


def test_capitals():
    assert words("Salt WIND") == ["salt", "wind"]


def test_comma():
    assert words("salt, wind.") == ["salt", "wind"]


def test_empty():
    assert words("") == []
''')),
    ],
    design_choices="""
    **A pattern or a walk through the characters?** A regular expression is one line, and every reader has to decode it. Python's `re` has no short way to say “letter from any alphabet, with its accents”. A loop is longer and shows each decision in its own line. If the rules grow, the loop grows in one place.

    **Keep every word or keep counts?** A list of all words makes each question easy and costs memory for the whole text. Counts need memory only for different words, but the order of the words is gone. Questions such as “which words stand next to each other” would need a new design.

    **Stop at a wrong byte or replace it?** `errors="replace"` always gives a report. For a file in an old Norwegian encoding it would silently turn `blåbær` into three pieces. Refusing is less comfortable, and Tomasz knows that the file must be converted first.
    """,
    debugging="""
    - The screen is not the text. `ascii(x)`, `len(x)` and `[unicodedata.name(c, "?") for c in x]` show what is stored.
    - Make the example smaller while it stays wrong. One wrong word is easier to think about than a page.
    - Memory trouble has a simple test: double the text. If the need for memory doubles too, something keeps the lines.
    - A generator that is empty the second time looks like a wrong count. Ask who walked through it first.
    - If two words look alike and are not equal, compare their lengths before you look for a fault in the comparison.
    """,
    refactor="""
    Before you move code, save the output for both texts in files. After each small step run the program again and compare with `diff old.txt new.txt`. If a line differs, take back only the last step.

    A good place to continue is `main`. It opens a file, handles two kinds of trouble and prints. The report itself is already a function that returns lines. Ask of each function whether you could test it without a file and without a screen.
    """,
    extensions=[
        "Read several files at once: `python3 stats.py a.txt b.txt c.txt` prints one report for each and one for all together. Give `Tally` a method that takes in another tally, and prove with a test that the order does not matter.",
        "Count sentences and print the average number of words per sentence. Write down your rule for “Dr. Berg arrived at 3.15 p.m.” before you write code.",
        "Sort by the rules of a language. In French, `é` belongs next to `e`. Look at `locale.strxfrm` and at building your own sort key, and compare what happens on a computer without the French settings.",
        "Print which words of a text do not occur in a list of words the group already knows. That number says more about difficulty than the average length does.",
    ],
    rubric={
        "requirements": "Each of the four example lines gives the listed words. You can say what counts as a word here and name one language for which the rule is too simple.",
        "correctness": "Both stored forms of `café` are one word, `top` keeps ties, and a text without words gives a sensible report. The mixed lines agree with the second method.",
        "testing": "At least 4 tests, one idea each, catch all five wrong splitters and pass on every correct one. The names of the tests describe the rule.",
        "design": "`words` knows nothing about files. `Tally` knows nothing about printing. A result can be changed without damaging the tally.",
        "reliability": "A missing file or a wrong encoding gives one sentence and exit status 1, even if the wrong byte comes late. No half report appears.",
        "performance": "Memory stays under the limit for 900,000 characters. You can say which part still grows with the text, and why that is acceptable.",
        "communication": "`finding.txt` names the character. Your hand-off explains to Tomasz, without technical words, why the café was counted twice.",
    },
    maintenance=dict(brief="""
    Tomasz is happy and has a new wish: “The top 3 is always *the*, *and*, *is*. I know that already.”

    Add an optional second argument, a file with words to leave out, as in `python3 stats.py texts/harbour.txt texts/common.txt`. Take a text with the one line `The sea and the boat and the sea. Café!` and a list with the words `the` and `and`. The report is then:

    ```
    lines: 1
    words: 9
    different words: 5
    average length: 3.2
    longest: boat, café
    most common:
      sea 2
      boat 1
      café 1
    ```

    - Only the list `most common` changes, and its rule about ties stays. All other numbers, also the longest words, still describe the whole text.
    - The words in the second file are read by the same rules as a text. Capital letters, several words per line and both kinds of accents work.
    - If no word is left, the line `most common:` is not printed.
    - If the second file is missing or is not UTF-8, the message names that file.
    - Without a second argument nothing changes.
    """, check=KIT + ORACLE + r'''
TEXT = "The sea and the boat and the sea. Cafe\u0301!\n"


def listed(given, skip, want):
    return same_lines(f"the text 'The sea and the boat and the sea. Caf\u00e9!' and {given}", want, program(TEXT, skip))


HEAD = ["lines: 1", "words: 9", "different words: 5", "average length: 3.2", "longest: boat, caf\u00e9"]


def missing():
    with tempfile.TemporaryDirectory() as folder:
        path, old = os.path.join(folder, "text.txt"), os.path.join(folder, "old.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(TEXT)
        with open(old, "wb") as f:
            f.write(b"bl\xe5b\xe6r\n")
        for name, want in (("no-such-list.txt", "There is no file called no-such-list.txt."), (old, f"{old} is not UTF-8 text.")):
            run = launch(path, name)
            if (run.stdout + run.stderr).strip() != want or run.returncode != 1:
                return (f"given a good text and the word list {os.path.basename(name)}, expected only {want.replace(old, 'old.txt')!r} and exit status 1, "
                        f"received {ending(run).replace(old, 'old.txt')!r} as the last line and exit status {run.returncode}")


check("skipped words leave the list and nothing else", lambda: listed("a list with 'the' and 'and'", "the\nand\n", HEAD + ["most common:", "  sea 2", "  boat 1", "  caf\u00e9 1"]))
check("the list is read like a text", lambda: listed("a list with the line 'THE, caf\u00e9'", "THE, caf\u00e9\n", HEAD + ["most common:", "  and 2", "  sea 2", "  boat 1"]))
check("nothing left to list", lambda: listed("a list with all its words", "the sea and boat caf\u00e9", HEAD))
check("trouble with the word list names the word list", missing)
check("without a second file nothing changes", lambda: same_lines("the text without a word list", HEAD + ["most common:", "  the 3", "  and 2", "  sea 2"], program(TEXT)))
finish()
''', solution={"stats.py": SKIPPING}),
    timeout=30,
)

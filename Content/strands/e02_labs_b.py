from authoring import lab
from strands.e01_kit import CHECK, SWAP, TREE, folded

# ------------------------------------------------------------ X04 undo
_DOC = '''
class Document:
    """A text with undo and redo. Each call of type() is one step."""

    def __init__(self, text=""):
        self.text = text
        self._undo = []
        self._redo = []

    def type(self, more):
        self._undo.append(self.text)
        self._redo.clear()
        self.text += more

    def undo(self):
        if self._undo:
            self._redo.append(self.text)
            self.text = self._undo.pop()

    def redo(self):
        if self._redo:
            self._undo.append(self.text)
            self.text = self._redo.pop()
'''

lab(
    id="E02-X04", slot="testdesign", title="The sentence that came back from the dead", family="e02-undo-regression",
    skill="focused-regression-test", minutes=40,
    objective="Write regression tests that detect the original fault and four half-hearted repairs of it, and that survive a complete rewrite of the class.",
    ticket="""
    Writers using a small text editor lost work. They typed “The cat”, pressed undo, typed “The dog” instead, and later pressed redo by accident. The editor replaced “The dog” with the old “The cat”. The rule was always meant to be: **once you type something new, there is nothing left to redo.**

    The fault was repaired yesterday in `document.py`, and the repair is correct. There is no test for it. Next week a colleague will replace the two lists inside `Document` with something faster and rename everything that starts with an underscore.

    Write the tests in `test_document.py`. They will be run against the old faulty version, against four repairs that somebody might try, and against next week's rewrite.
    """,
    files={
        "document.py": _DOC,
        "test_document.py": '''
"""Tests for undo and redo. Every function whose name starts with test_ is run."""
from document import Document


def test_typing_adds_text():
    d = Document("The")
    d.type(" cat")
    assert d.text == "The cat"
''',
        "story.py": '''
"""Replays the report from the ticket. Run it to see the correct behaviour."""
from document import Document

d = Document()
for step, argument in [("type", "The cat"), ("undo", None), ("type", "The dog"), ("redo", None)]:
    if argument is None:
        getattr(d, step)()
    else:
        getattr(d, step)(argument)
    print(f"{step:<5} {argument or '':<8} -> {d.text!r}")
''',
    },
    editable=["test_document.py"],
    visible=CHECK + SWAP + r'''
with open("document.py") as f:
    CURRENT = f.read()


def own():
    count, failure = run_tests("test_document.py", "document", CURRENT)
    if count < 2:
        return failure or "there is still only the test for typing"
    return failure


def catches_report():
    faulty = CURRENT.replace("        self._redo.clear()\n", "")
    count, failure = run_tests("test_document.py", "document", faulty)
    if failure is None:
        return "all your tests pass on the version from the ticket"


check("your tests pass on the repaired version", own)
check("your tests fail on the version from the ticket", catches_report)
finish()
''',
    heldout=CHECK + SWAP + r'''
with open("document.py") as f:
    CURRENT = f.read()


def swap(old, new):
    assert CURRENT.count(old) == 1, old
    return CURRENT.replace(old, new)


CLEAR = "        self._redo.clear()\n"
REWRITE = """
class Document:
    def __init__(self, text=""):
        self.states = [text]
        self.at = 0

    @property
    def text(self):
        return self.states[self.at]

    def type(self, more):
        self.states[self.at + 1:] = [self.text + more]
        self.at += 1
        return self

    def undo(self):
        moved = self.at > 0
        self.at -= moved
        return bool(moved)

    def redo(self):
        moved = self.at < len(self.states) - 1
        self.at += moved
        return bool(moved)
"""
FAULTY = [
    ("the version from the ticket", swap(CLEAR, "")),
    ("a repair that forgets only the newest redo step", swap(CLEAR, "        self._redo[-1:] = []\n")),
    ("a repair that turns redo off completely", swap("            self._redo.append(self.text)\n", "            self._redo.clear()\n")),
    ("a repair that also throws away the undo steps", swap(CLEAR, CLEAR + "        del self._undo[:-1]\n")),
    ("a repair that blocks only the first redo after typing",
     swap(CLEAR, "        self._blocked = bool(self._redo)\n").replace(
         "        if self._redo:\n", "        if getattr(self, '_blocked', False):\n            self._blocked = False\n        elif self._redo:\n")),
]


def passes(source):
    def run():
        count, failure = run_tests("test_document.py", "document", source)
        return failure if count else (failure or "no test_ functions were found")
    return run


def fails(source):
    def run():
        first = passes(CURRENT)()
        if first:
            return "your tests do not pass on the correct version: " + first
        if run_tests("test_document.py", "document", source)[1] is None:
            return "all your tests pass on it"
    return run


check("the correct version passes", passes(CURRENT))
check("next week's rewrite passes", passes(REWRITE))
for story, source in FAULTY:
    check("caught: " + story, fails(source))
finish()
''',
    solution={"test_document.py": '''
"""Tests for undo and redo. Every function whose name starts with test_ is run."""
from document import Document


def test_typing_adds_text():
    d = Document("The")
    d.type(" cat")
    assert d.text == "The cat"


def test_typing_after_undo_leaves_nothing_to_redo():
    d = Document()
    d.type("one ")
    d.type("two ")
    d.type("three")
    d.undo()
    d.undo()
    d.type("new")
    for attempt in range(1, 4):
        d.redo()
        assert d.text == "one new", f"redo number {attempt} brought back {d.text!r}"


def test_redo_still_works_when_nothing_was_typed():
    d = Document()
    d.type("a")
    d.type("b")
    d.undo()
    d.undo()
    d.redo()
    assert d.text == "a"
    d.redo()
    assert d.text == "ab"


def test_undo_reaches_back_past_the_new_text():
    d = Document()
    d.type("a")
    d.type("b")
    d.undo()
    d.type("c")
    d.undo()
    assert d.text == "a"
    d.undo()
    assert d.text == ""
'''},
    wrong=[
        ("replays the ticket word for word and nothing more", {"test_document.py": '''
from document import Document


def test_typing():
    d = Document()
    d.type("a")
    assert d.text == "a"


def test_ticket():
    d = Document()
    d.type("The cat")
    d.undo()
    d.type("The dog")
    d.redo()
    assert d.text == "The dog"
'''}),
        ("looks inside the object", {"test_document.py": '''
from document import Document


def test_redo_list_is_empty():
    d = Document()
    d.type("a")
    d.type("b")
    d.undo()
    d.undo()
    d.type("c")
    assert d._redo == []
    assert len(d._undo) == 1


def test_redo_works():
    d = Document()
    d.type("a")
    d.undo()
    d.redo()
    assert d.text == "a"
'''}),
    ],
    hints=[
        "Run `python3 story.py`. Your first test is this story with one comparison at the end.",
        "The ticket has one undo step. What if there were two? Think of a repair that forgets one redo step and keeps another.",
        "A repair can go too far. Which ordinary use of redo must still work? Which use of undo?",
        "Use only what the editor uses: `type`, `undo`, `redo` and `text`. Everything with an underscore will be gone next week.",
        "Press redo more than once after typing. The text must stay the same each time.",
        "Three tests are enough: nothing to redo after typing, redo works without typing, undo reaches back past the new text.",
    ],
    notes="""
    The story from the ticket catches only the original fault. The variants show why a regression test should describe the *rule* and not the incident: “once you type something new, there is nothing left to redo”, however many steps were undone and however often redo is pressed.

    Two of the variants are over-repairs. They satisfy the rule and break something else. Tests for ordinary redo and undo belong next to the regression test for this reason.

    The rewrite keeps one list and a position. Tests that read `_redo` fail there although nothing is wrong for the writer. Ask the learner which of their assertions a writer would care about.
    """,
    dims=["testing", "design"],
    questions=[("p1", "Text is empty. type a, type b, undo, undo, type c, redo, redo. What does the correct version show?", "c",
                "Two undos lead back to the empty text. Typing c makes it “c” and removes both redo steps.", ["ab", "ac", "c", "cb"])],
    change_request="Undo should now join letters typed in a row into one step, until a space is typed. Which of your tests must change, and which ones should not?",
    recovery="Keep the first test, delete the rest, and add one story at a time. Run the visible check after each.",
    failure_injection="The held-out check replaces `document.py` in memory with six other versions and runs your tests on each.",
)

# ------------------------------------------------------------ X05 graph bisect
_X05_TRACK = r'''
def cone(parents, commit):
    """The commit and everything it is built on."""
    seen, stack = {commit}, [commit]
    while stack:
        for p in parents[stack.pop()]:
            if p not in seen:
                seen.add(p)
                stack.append(p)
    return seen


class Lab:
    """Answers questions about one repository and checks the rules of the README."""

    def __init__(self, parents, good, bad, culprit, broken=()):
        self.parents, self.good, self.bad = parents, good, bad
        self.culprit, self.broken = culprit, set(broken)
        cache = {}
        self.cone = lambda c: cache[c] if c in cache else cache.setdefault(c, cone(parents, c))
        self.left = set(self.cone(bad)) - self.cone(good)
        self.skipped, self.asked, self.problem, self.end = set(), [], None, bad

    def best(self):
        n = len(self.left)
        sizes = {c: len(self.cone(c) & self.left) for c in self.left - self.skipped if c != self.end}
        return max((min(k, n - k) for k in sizes.values()), default=0), sizes

    def test(self, c):
        n = len(self.left)
        self.asked.append(c)
        if self.problem is None:
            if c not in self.left or c == self.end or c in self.skipped:
                self.problem = f"test number {len(self.asked)} asks about {c}, whose answer cannot help"
            elif self.strict:
                top, sizes = self.best()
                mine = min(sizes[c], n - sizes[c])
                if mine < top:
                    self.problem = (f"test number {len(self.asked)} asks about {c}, which guarantees to remove {mine} of {n} "
                                    f"suspects. Another commit guarantees {top}")
        if len(self.asked) > 400:
            raise RuntimeError("more than 400 tests")
        if c in self.broken:
            self.skipped.add(c)
            return "skip"
        if self.culprit in self.cone(c):
            self.left &= self.cone(c)
            self.end = c
            return "bad"
        self.left -= self.cone(c)
        return "good"

    def run(self, strict=True):
        from bisect_graph import locate
        self.strict = strict
        got = set(locate({c: list(p) for c, p in self.parents.items()}, self.good, self.bad, self.test))
        if self.problem:
            return self.problem
        if self.culprit not in got:
            return f"the culprit {self.culprit} is not in the answer {sorted(got)[:8]}"
        untested = self.left - self.skipped - {self.end}
        if untested:
            return f"stopped although {sorted(untested)[0]} could still be tested"
        if got != self.left:
            return f"the answer is {sorted(got)[:8]}, but the tests leave the suspects {sorted(self.left)[:8]}"


def line(n):
    return {f"c{i}": ([f"c{i - 1}"] if i else []) for i in range(n)}
'''

lab(
    id="E02-X05", slot="unassisted", title="Bisect a history with branches", family="e02-graph-bisect",
    skill="bisect-history", minutes=80,
    objective="Find the first bad commit in a history with merges and untestable commits, and always choose the test that removes the most suspects in the worst case.",
    ticket="""
    A robotics team tests firmware on a real arm. One test takes 40 minutes, so every unnecessary one hurts. Their history has branches and merges, and some commits do not build. Their current script walks along the first parent only. Last month it blamed a merge commit with no changes of its own and cost them two days.

    `README.txt` defines the rules. Write `locate` in `bisect_graph.py`. The function gets the graph and a `test` function, and returns every commit that could still be the first bad one. When all commits around the fault can be tested, that is exactly one.

    Histories have up to 3,000 commits. `simulate.py` lets you try your function on a small invented history.
    """,
    files={
        "README.txt": """
parents   a dictionary: commit name -> list of its parent commits.
          The first commit has []. A merge has two or more parents.
good      a commit known to be good.
bad       a commit known to be bad.
test(c)   builds commit c and returns "good", "bad" or "skip".
          "skip" means that c does not build. It says nothing about the fault.

What you may rely on
  Exactly one commit introduced the fault. A commit is bad exactly when it
  is that commit or is built on it, through any chain of parents. `bad` is
  bad and `good` is good. `good` may lie on a side branch.

Suspects
  A commit is a suspect if it is `bad` or `bad` is built on it, and it is
  not `good` and `good` is not built on it. Each answer removes suspects:
    c is bad   the culprit is c or something c is built on
    c is good  c and everything it is built on are innocent

Which commit to test
  Let n be the number of suspects, and let k be the number of suspects that
  are c itself or that c is built on. "bad" leaves k suspects, "good"
  leaves n - k. Always test a commit with the largest min(k, n - k) among
  the suspects that may still be tested. If several are equal, take any.
  Never test a commit twice, and never test one whose answer is known.

Result
  When no test can remove another suspect, return the remaining suspects as
  a list, in any order. With skipped commits there may be more than one.
""",
        "bisect_graph.py": '''
def locate(parents, good, bad, test):
    """Return the commits that may have introduced the fault. See README.txt."""
    # The old script: follow the first parent and hope for the best.
    path = [bad]
    while path[-1] != good and parents[path[-1]]:
        path.append(parents[path[-1]][0])
    path.reverse()
    low, high = 0, len(path) - 1
    while high - low > 1:
        middle = (low + high) // 2
        if test(path[middle]) == "bad":
            high = middle
        else:
            low = middle
    return [path[high]]
''',
        "simulate.py": '''
r"""A small invented history. The fault arrives in e, on a side branch.

    a - b - c - d ------- m - n
         \\               /
          e - f - g - h -
"""
from bisect_graph import locate

PARENTS = {
    "a": [], "b": ["a"], "c": ["b"], "d": ["c"],
    "e": ["b"], "f": ["e"], "g": ["f"], "h": ["g"],
    "m": ["d", "h"], "n": ["m"],
}
BAD = set("efghmn")


def test(commit):
    answer = "bad" if commit in BAD else "good"
    print(f"40 minutes for {commit}: {answer}")
    return answer


if __name__ == "__main__":
    print("suspects:", locate(PARENTS, "a", "n", test))
''',
    },
    editable=["bisect_graph.py"],
    visible=CHECK + _X05_TRACK + r'''
def branches():
    from simulate import PARENTS
    return Lab(PARENTS, "a", "n", "e").run()


def straight():
    job = Lab(line(16), "c0", "c15", "c11")
    return job.run() or (len(job.asked) > 4 and f"{len(job.asked)} tests for 15 suspects, 4 are enough") or None


def one_skip():
    return Lab(line(6), "c0", "c5", "c4", broken=["c3"]).run()


check("the culprit on a side branch", branches)
check("a straight history needs few tests", straight)
check("a commit that does not build", one_skip)
finish()
''',
    heldout=CHECK + _X05_TRACK + r'''
def every_culprit():
    from simulate import PARENTS
    for culprit in "bcdefghmn":
        bad = Lab(PARENTS, "a", "n", culprit).run()
        if bad:
            return f"culprit {culprit}: {bad}"


def merge_itself():
    return Lab({"r": [], "x": ["r"], "y": ["r"], "z": ["r"], "m": ["x", "y", "z"], "t": ["m"]}, "r", "t", "m").run()


def good_on_a_branch():
    graph = {"a": [], "b": ["a"], "c": ["b"], "d": ["c"], "e": ["d"], "s": ["b"], "t": ["s"]}
    return Lab(graph, "t", "e", "c").run()


def neighbours():
    return Lab({"a": [], "b": ["a"]}, "a", "b", "b").run()


def surrounded():
    job = Lab(line(9), "c0", "c8", "c5", broken=["c3", "c4", "c5", "c6"])
    return job.run()


def nothing_builds():
    return Lab(line(5), "c0", "c4", "c2", broken=["c1", "c2", "c3"]).run()


def budget():
    for n in (2, 3, 9, 33, 100, 257):
        most = 0
        while 2 ** most < n - 1:
            most += 1
        for k in sorted({1, 2, n // 3, n // 2, n - 2, n - 1} & set(range(1, n))):
            job = Lab(line(n), "c0", f"c{n - 1}", f"c{k}")
            bad = job.run()
            if bad:
                return f"{n} commits in a row: {bad}"
            if len(job.asked) > most:
                return f"{n - 1} suspects in a row took {len(job.asked)} tests, {most} are enough"


def random_graphs():
    import random
    rng = random.Random(77)
    for round_ in range(300):
        n = rng.randint(2, 14)
        names = [f"k{i}" for i in range(n)]
        rng.shuffle(names)
        graph = {names[0]: []}
        for i in range(1, n):
            graph[names[i]] = [names[j] for j in sorted(rng.sample(range(max(0, i - 4), i), min(i, rng.choice([1, 1, 2, 3]))))]
        bad = names[-1]
        culprit = rng.choice(sorted(cone(graph, bad) - {names[0]}))
        good = rng.choice([c for c in names if culprit not in cone(graph, c)])
        broken = [c for c in names if c not in (good, bad) and rng.random() < rng.choice([0, 0.2, 0.6])]
        job = Lab(graph, good, bad, culprit, broken)
        wrong = job.run()
        if wrong:
            return f"round {round_}, history {graph}, good {good}, bad {bad}, not building {broken}: {wrong}"


def long_history():
    n = 3000
    graph = line(n)
    for i in range(10, n, 10):
        graph[f"c{i}"].append(f"c{i - 7}")
    job = Lab(graph, "c0", f"c{n - 1}", "c2317")
    bad = job.run(strict=False)
    if bad:
        return bad
    if len(job.asked) > 12:
        return f"{len(job.asked)} tests for a nearly straight history of {n} commits"


check("every possible culprit in the drawn history", every_culprit)
check("the merge itself can be the culprit", merge_itself)
check("the good commit lies on a side branch", good_on_a_branch)
check("two neighbours need no test", neighbours)
check("commits that do not build surround the culprit", surrounded)
check("nothing in between builds", nothing_builds)
check("few tests on a straight history", budget)
check("300 random histories with branches and broken builds", random_graphs)
check("3,000 commits", long_history)
finish()
''',
    solution={"bisect_graph.py": '''
def built_on(parents, commit):
    """The commit and everything it is built on. No recursion: histories are long."""
    seen, stack = {commit}, [commit]
    while stack:
        for parent in parents[stack.pop()]:
            if parent not in seen:
                seen.add(parent)
                stack.append(parent)
    return seen


def choose(parents, suspects, end, untestable):
    """The testable suspect with the largest guaranteed gain, or None."""
    best, best_gain = None, 0
    n = len(suspects)
    for commit in suspects:
        if commit == end or commit in untestable:
            continue
        k = 0
        seen, stack = {commit}, [commit]
        while stack:
            k += 1
            for parent in parents[stack.pop()]:
                if parent in suspects and parent not in seen:
                    seen.add(parent)
                    stack.append(parent)
        gain = min(k, n - k)
        if gain > best_gain:
            best, best_gain = commit, gain
            if gain == n // 2:
                break
    return best


def locate(parents, good, bad, test):
    """Return the commits that may have introduced the fault. See README.txt.

    Invariant: the culprit is in `suspects`, and `end` is the only suspect
    that is known to be bad.
    """
    suspects = built_on(parents, bad) - built_on(parents, good)
    end = bad
    untestable = set()
    while True:
        commit = choose(parents, suspects, end, untestable)
        if commit is None:
            return sorted(suspects)
        answer = test(commit)
        if answer == "skip":
            untestable.add(commit)
        elif answer == "bad":
            suspects &= built_on(parents, commit)
            end = commit
        else:
            suspects -= built_on(parents, commit)
'''},
    wrong=[
        ("puts the suspects in one row and halves that row", {"bisect_graph.py": '''
def cone(parents, c):
    seen, stack = {c}, [c]
    while stack:
        for p in parents[stack.pop()]:
            if p not in seen:
                seen.add(p)
                stack.append(p)
    return seen


def locate(parents, good, bad, test):
    left = cone(parents, bad) - cone(parents, good)
    skipped = set()
    end = bad
    while True:
        row = sorted((c for c in left if c != end and c not in skipped), key=lambda c: (len(cone(parents, c)), c))
        if not row:
            return list(left)
        c = row[(len(row) - 1) // 2]
        answer = test(c)
        if answer == "skip":
            skipped.add(c)
        elif answer == "bad":
            left &= cone(parents, c)
            end = c
        else:
            left -= cone(parents, c)
'''}),
        ("treats a commit that does not build as bad", {"bisect_graph.py": '''
def cone(parents, c):
    seen, stack = {c}, [c]
    while stack:
        for p in parents[stack.pop()]:
            if p not in seen:
                seen.add(p)
                stack.append(p)
    return seen


def locate(parents, good, bad, test):
    left = cone(parents, bad) - cone(parents, good)
    end = bad
    while len(left) > 1:
        n = len(left)
        c = max((c for c in left if c != end), key=lambda c: min(len(cone(parents, c) & left), n - len(cone(parents, c) & left)))
        if test(c) == "good":
            left -= cone(parents, c)
        else:
            left &= cone(parents, c)
            end = c
    return list(left)
'''}),
    ],
    hints=[
        "Draw the history from `simulate.py` and write k next to each commit: how many suspects are the commit itself or below it. Which commit has the best min(k, n − k)?",
        "Two sets describe the whole state: the suspects, and the commits known not to build. Write down how each of the three answers changes them.",
        "“Everything c is built on” is a walk along parent links. Write it once, with a list as a stack. A recursive version fails on 3,000 commits in a row.",
        "One suspect is always known to be bad: the last commit that tested bad, or `bad` at the start. Testing it again tells you nothing.",
        "After a skip nothing is removed, but the choice changes. After a bad answer keep the suspects c is built on, plus c. After a good answer remove those.",
        "Stop when no testable suspect is left besides the known bad one. What remains is the answer, whether it is 1 commit or 5.",
    ],
    notes="""
    This is close to what `git bisect` does. The surprise for most learners is that the middle of a sorted list is not the middle of a graph. In the drawn history, sorting by depth mixes both branches, and one test may remove two suspects where another would remove four.

    The check follows the game with its own bookkeeping. It accepts any commit that reaches the best guaranteed gain, and it computes from the actual answers which suspects must be left. So the order in which equal commits are chosen does not matter.

    Counting k for every suspect costs O(n · m) per test. With 3,000 commits that is a few million steps in the first round, half in the second. Bit sets make it faster and are not needed. Ask for an argument why a straight history never needs more than ⌈log₂ n⌉ tests: the best choice leaves at most ⌈n / 2⌉.
    """,
    dims=["correctness", "performance", "reliability"],
    questions=[("p1", "In `simulate.py`, a is good and n is bad, so there are 9 suspects. Which commit is a best first test?", "h",
                "h has k = 5: b, e, f, g, h. min(5, 4) = 4 is the highest possible value. g has 4 and 5, so it is equally good. m has 8 and 1.", ["b", "h", "m", "d"])],
    change_request="Building is now cheap for some commits and expensive for others: `cost[c]` in minutes. What would you maximise instead, and can you give a history where the new choice is worse in the worst case?",
    recovery="Go back to straight histories. Once they need the right number of tests, add one merge, and only then commits that do not build.",
    failure_injection="Some commits answer “skip”, including the culprit itself.",
)

# ------------------------------------------------------------ X06 frost station
_FEED1 = '''
from collections import namedtuple

Reading = namedtuple("Reading", "station minute temp")


def read_all(text):
    """Radio lines such as 'OAK 130 0.9': station, minutes after midnight, degrees."""
    readings = []
    for line in text.splitlines():
        if line.strip():
            station, minute, temp = line.split()
            readings.append(Reading(station, int(minute), float(temp)))
    return readings
'''
_FEED5 = _FEED1.replace('minutes after midnight, degrees."""', '''minutes after midnight, degrees.

    Temperatures are kept as whole tenths, so 0.9 becomes 9. Sums and averages
    stay exact that way.
    """''').replace("float(temp)", "round(float(temp) * 10)")
_CLOCK1 = '''
def show(minute):
    return f"{minute // 60:02d}:{minute % 60:02d}"
'''
_CLOCK7 = _CLOCK1.replace("show", "hhmm")
_PAGE1 = '''
import clock


def table(readings):
    return [f"{r.station} {clock.show(r.minute)} {r.temp:.1f}" for r in readings]
'''
_PAGE5 = _PAGE1.replace("{r.temp:.1f}", "{r.temp / 10:.1f}")
_ALERT2 = '''
import clock

LIMIT = 1  # degrees: open the water valves below this


def frost(readings):
    """One line per reading that is cold enough to act."""
    return [f"{r.station}: frost risk at {clock.show(r.minute)}" for r in readings if r.temp < LIMIT]
'''
_ALERT10 = '''
import clock

LIMIT = 1  # degrees: open the water valves below this


def frost(readings):
    """One line per station and night: the first reading that is cold enough to act."""
    first = {}
    for r in readings:
        if r.temp < LIMIT and r.station not in first:
            first[r.station] = r.minute
    return [f"{station}: frost risk since {clock.hhmm(minute)}" for station, minute in first.items()]
'''
_DAILY3 = '''
import clock


def night(readings):
    """The coldest reading of the night, and how many readings were below zero."""
    coldest = min(readings, key=lambda r: r.temp)
    below = sum(1 for r in readings if r.temp < 0)
    return [f"coldest: {coldest.temp:.1f} at {coldest.station}, {clock.show(coldest.minute)}", f"below zero: {below} readings"]
'''
_DAILY5 = _DAILY3.replace("{coldest.temp:.1f}", "{coldest.temp / 10:.1f}")
_HEAT4 = '''
COMFORT = 2  # degrees: heaters start below this


def fuel(readings):
    """Litres of fuel for the night: 0.5 per reading for each degree below COMFORT."""
    litres = sum(0.5 * (COMFORT - r.temp) for r in readings if r.temp < COMFORT)
    return [f"fuel: {litres:.1f} litres"]
'''
_TREND9 = '''
FAST = 2  # degrees between two readings of one station


def falling(readings):
    """Stations whose temperature drops by more than FAST from one reading to the next."""
    last, fast = {}, []
    for r in readings:
        if r.station in last and last[r.station] - r.temp > FAST and r.station not in fast:
            fast.append(r.station)
        last[r.station] = r.temp
    return ["falling fast: " + (", ".join(fast) or "none")]
'''


def _main(*parts):
    names = {"page": "table", "alerts": "frost", "daily": "night", "heating": "fuel", "trend": "falling"}
    imports = "\n".join(f"from {p} import {names[p]}" for p in parts)
    calls = " + ".join(f"{names[p]}(readings)" for p in parts)
    return f'''
from feed import read_all
{imports}


def everything(text):
    readings = read_all(text)
    return {calls}


if __name__ == "__main__":
    with open("night.txt") as f:
        print("\\n".join(everything(f.read())))
'''


_NIGHT = """
OAK 60 3.4
ELM 60 2.6
OAK 130 0.9
ELM 130 1.4
OAK 200 0.2
ELM 200 1.0
OAK 270 -0.6
ELM 270 0.3
"""
_X06_FIND = """
# Fill in both lines. A revision looks like s4.
# Modules: every file whose output is wrong today because of the same cause,
# separated by spaces, for example: page.py daily.py
first bad:
wrong modules:
"""
_X06_TEST = '''
"""Regression tests for the frost station. Every function named test_... is run."""
'''
_S6 = {"page.py": _PAGE5.replace('"{r.station} ', '"{r.station:<4} ').replace('[f"{r.station} ', '[f"{r.station:<4} ')}
_X06_HISTORY = [
    ("s1 Read the radio lines and print a table", {"feed.py": _FEED1, "clock.py": _CLOCK1, "page.py": _PAGE1, "night.txt": _NIGHT, "night.py": _main("page")}),
    ("s2 Frost alerts", {"alerts.py": _ALERT2, "night.py": _main("page", "alerts")}),
    ("s3 Summary of the night", {"daily.py": _DAILY3, "night.py": _main("page", "alerts", "daily")}),
    ("s4 Fuel estimate for the heaters", {"heating.py": _HEAT4, "night.py": _main("page", "alerts", "daily", "heating")}),
    ("s5 Exact sums: keep temperatures as whole tenths, output unchanged", {"feed.py": _FEED5, "page.py": _PAGE5, "daily.py": _DAILY5}),
    ("s6 Line up the table", _S6),
    ("s7 Rename clock.show to clock.hhmm", {"clock.py": _CLOCK7, "page.py": _S6["page.py"].replace("clock.show", "clock.hhmm")}),
    ("s8 Rename the forgotten callers too", {"alerts.py": _ALERT2.replace("clock.show", "clock.hhmm"), "daily.py": _DAILY5.replace("clock.show", "clock.hhmm")}),
    ("s9 Warn when it gets cold quickly", {"trend.py": _TREND9, "night.py": _main("page", "alerts", "daily", "heating", "trend")}),
    ("s10 One alert per station and night", {"alerts.py": _ALERT10}),
    ("s11 Open the ticket: files for the finding and the tests", {"finding.txt": _X06_FIND, "test_night.py": _X06_TEST}),
]
_X06_FILES = folded(_X06_HISTORY)
assert _X06_FILES["page.py"].count(":<4") == 1 and "hhmm" in _X06_FILES["daily.py"]
_ALERT_OK = _X06_FILES["alerts.py"].replace("r.temp < LIMIT", "r.temp < LIMIT * 10")
_HEAT_OK = _HEAT4.replace("(COMFORT - r.temp)", "(COMFORT - r.temp / 10)").replace("if r.temp < COMFORT", "if r.temp < COMFORT * 10")
_TREND_OK = _TREND9.replace("- r.temp > FAST", "- r.temp > FAST * 10")


def _dictionary(name, files):
    return f"{name} = " + repr(files) + "\n"


_FIXED = {"feed.py": _FEED5, "alerts.py": _ALERT_OK, "heating.py": _HEAT_OK, "trend.py": _TREND_OK,
          "daily.py": _X06_FILES["daily.py"], "page.py": _X06_FILES["page.py"], "clock.py": _CLOCK7, "night.py": _X06_FILES["night.py"]}
# The same program with temperatures in degrees, compared after rounding to one decimal.
_DEGREES = dict(_FIXED)
_DEGREES.update({"feed.py": _FEED1, "alerts.py": _X06_FILES["alerts.py"], "heating.py": _HEAT4,
                 "trend.py": _TREND9.replace("last[r.station] - r.temp > FAST", "round(last[r.station] - r.temp, 1) > FAST"),
                 "daily.py": _DAILY3.replace("clock.show", "clock.hhmm"), "page.py": _X06_FILES["page.py"].replace("r.temp / 10", "r.temp")})

lab(
    id="E02-X06", slot="transfer", title="The frost alarm that came an hour late", family="e02-frost-station",
    skill="impact-prediction", minutes=90,
    objective="Find the revision that broke an alarm, discover what else the same change broke without anybody noticing, repair all of it and leave tests that survive a change of units.",
    ticket="""
    Fruit growers open water valves when the orchard station warns of frost. The rule is: warn at the first reading **below 1.0 degree**. Last night OAK measured 0.9 at 02:10, and the warning came for 04:30. Two rows of apricot trees are lost. In revision s4 the warning was on time. Not every revision runs.

    The folder is a git repository with revisions s1 to s11, and `python3 night.py` prints everything for last night. Start there.

    The growers ask a second question: “What else is wrong that we have not noticed?” Answer both in `finding.txt`. Repair every module whose output is wrong for the same reason. Then write tests in `test_night.py`, at least one for each repaired module. The team may change the way temperatures are stored again, so the tests must work from radio lines to printed lines.
    """,
    files=_X06_FILES,
    editable=["feed.py", "page.py", "alerts.py", "daily.py", "heating.py", "trend.py", "finding.txt", "test_night.py"],
    history=_X06_HISTORY,
    visible=CHECK + TREE + r'''
def alarm():
    from alerts import frost
    from feed import read_all
    return differs(frost(read_all("OAK 60 3.4\nOAK 130 0.9\nOAK 270 -0.6")), ["OAK: frost risk since 02:10"], "the alert")


def finding():
    with open("finding.txt") as f:
        text = "\n".join(x for x in f.read().splitlines() if not x.startswith("#"))
    import re
    if not re.search(r"first bad:\s*s\d+", text) or not re.search(r"wrong modules:\s*\w+\.py", text):
        return "both lines of finding.txt need an answer"


def own_tests():
    count, failure = tests_in_copy("test_night.py", {})
    return failure or (None if count else "test_night.py has no test_ functions yet")


check("last night's alert comes at 02:10", alarm)
check("the finding is filled in", finding)
check("your tests pass on your repair", own_tests)
finish()
''',
    heldout=CHECK + TREE + _dictionary("FIXED", _FIXED) + _dictionary("DEGREES", _DEGREES)
    + _dictionary("OLD", {k: _X06_FILES[k] for k in ("alerts.py", "heating.py", "trend.py")}) + r'''
def lines(text):
    from night import everything
    return everything(text)


def finding():
    import re
    with open("finding.txt") as f:
        text = "\n".join(x for x in f.read().splitlines() if not x.startswith("#"))
    bad = re.search(r"first bad:\s*s(\d+)", text)
    if not bad or bad[1] != "5":
        return f"first bad is {bad and 's' + bad[1]}"
    named = set(re.findall(r"\w+\.py", text.split("wrong modules:")[-1]))
    extra, missing = named - set(OLD), set(OLD) - named
    if extra:
        return f"{sorted(extra)} printed correct results all the time"
    if missing:
        return f"{len(missing)} more module(s) print wrong results for the same reason"


def alarm_edge():
    from alerts import frost
    from feed import read_all
    got = frost(read_all("ELM 10 1.0\nELM 20 1.1\nOAK 30 0.9\nELM 40 0.9\nOAK 50 -3.0"))
    return differs(got, ["OAK: frost risk since 00:30", "ELM: frost risk since 00:40"], "the alerts around 1.0 degree")


def fuel():
    from feed import read_all
    from heating import fuel
    return (differs(fuel(read_all("OAK 1 1.0\nOAK 2 -1.0\nOAK 3 2.0\nOAK 4 9.5")), ["fuel: 2.0 litres"], "the fuel line")
            or differs(fuel(read_all("OAK 1 1.9\nOAK 2 1.7")), ["fuel: 0.2 litres"], "the fuel line"))


def falling():
    from feed import read_all
    from trend import falling
    return (differs(falling(read_all("OAK 1 5.0\nELM 1 5.0\nOAK 2 3.0\nELM 2 2.9")), ["falling fast: ELM"], "the trend line")
            or differs(falling(read_all("OAK 1 5.0\nOAK 2 4.0\nOAK 3 3.0")), ["falling fast: none"], "the trend line"))


def rest():
    got = lines("OAK 60 3.4\nELM 61 -0.6\nOAK 62 -0.4\n")
    want = ["OAK  01:00 3.4", "ELM  01:01 -0.6", "OAK  01:02 -0.4", "ELM: frost risk since 01:01", "OAK: frost risk since 01:02",
            "coldest: -0.6 at ELM, 01:01", "below zero: 2 readings", "fuel: 2.5 litres", "falling fast: OAK"]
    return differs(got, want, "the output of night.py")


def on(files, should_fail=None):
    def run():
        count, failure = tests_in_copy("test_night.py", files)
        if count == 0:
            return "no test_ function could be run: " + str(failure)
        if should_fail is None:
            return failure
        if failure is None:
            return f"all your tests pass although {should_fail} is as wrong as last night"
    return run


check("the revision and the modules in finding.txt", finding)
check("alerts at 0.9, 1.0 and 1.1 degrees", alarm_edge)
check("the fuel estimate", fuel)
check("the warning for quickly falling temperatures", falling)
check("table and summary still print the same", rest)
check("your tests pass on another correct repair", on(FIXED))
check("your tests pass if temperatures are stored in degrees again", on(DEGREES))
for name in OLD:
    broken = dict(FIXED)
    broken[name] = OLD[name]
    check("your tests notice the old " + name, on(broken, name))
finish()
''',
    solution={
        "alerts.py": _ALERT_OK, "heating.py": _HEAT_OK, "trend.py": _TREND_OK,
        "finding.txt": """
# Fill in both lines. A revision looks like s4.
# Modules: every file whose output is wrong today because of the same cause,
# separated by spaces, for example: page.py daily.py
first bad: s5
wrong modules: alerts.py heating.py trend.py
""",
        "test_night.py": '''
"""Regression tests for the frost station. Every function named test_... is run."""
from alerts import frost
from feed import read_all
from heating import fuel
from trend import falling


def test_alert_at_the_first_reading_below_one_degree():
    got = frost(read_all("OAK 60 1.0\\nOAK 130 0.9\\nOAK 270 -0.6"))
    assert got == ["OAK: frost risk since 02:10"], got


def test_fuel_counts_degrees():
    got = fuel(read_all("OAK 60 1.0\\nOAK 70 -1.0"))
    assert got == ["fuel: 2.0 litres"], got


def test_a_drop_of_one_degree_is_not_fast():
    got = falling(read_all("OAK 60 5.0\\nOAK 70 4.0"))
    assert got == ["falling fast: none"], got


def test_a_drop_of_three_degrees_is_fast():
    got = falling(read_all("OAK 60 5.0\\nOAK 70 2.0"))
    assert got == ["falling fast: OAK"], got
'''},
    wrong=[
        ("repairs the alarm and stops looking", {
            "alerts.py": _ALERT_OK,
            "finding.txt": "first bad: s5\nwrong modules: alerts.py\n",
            "test_night.py": '''
from alerts import frost
from feed import read_all


def test_alarm():
    assert frost(read_all("OAK 130 0.9")) == ["OAK: frost risk since 02:10"]
'''}),
        ("repairs everything, but the tests build readings in tenths by hand", {
            "alerts.py": _ALERT_OK, "heating.py": _HEAT_OK, "trend.py": _TREND_OK,
            "finding.txt": "first bad: s5\nwrong modules: alerts.py heating.py trend.py\n",
            "test_night.py": '''
from alerts import frost
from feed import Reading
from heating import fuel
from trend import falling


def test_alarm():
    assert frost([Reading("OAK", 130, 9)]) == ["OAK: frost risk since 02:10"]


def test_fuel():
    assert fuel([Reading("OAK", 60, 10)]) == ["fuel: 0.5 litres"]


def test_trend():
    assert falling([Reading("OAK", 60, 50), Reading("OAK", 70, 40)]) == ["falling fast: none"]
'''}),
    ],
    hints=[
        "Write down what you look for in the output of each revision: the first warning for OAK must name 02:10. Then bisect between s4 and s10.",
        "One revision stops with an error before it prints a warning. That is neither good nor bad. Test the one next to it.",
        "The first bad revision does not touch `alerts.py` at all. What did it change about the values that `alerts.py` receives?",
        "Search for every use of `.temp`. For each one ask: does the answer change if the number is ten times larger? A comparison with 0 and a comparison with 1 behave differently.",
        "One of the wrong modules did not exist yet in the first bad revision. It was written later, against the wrong idea of the unit.",
        "Start each test with a radio line such as `OAK 130 0.9` and end it with the printed line. Then the unit in between may change.",
    ],
    notes="""
    s5 says “output unchanged”, and its author adjusted the two modules that print temperatures. The three modules that *compare or calculate* were missed. `alerts.py` never changes between s2 and s8 except for a rename, so reading its history leads nowhere. This is why the lab is about impact and not only about bisecting.

    `daily.py` is the interesting innocent. `min` and `< 0` do not depend on the scale, and the printed value was adjusted. Naming it as wrong shows that the learner searched but did not think about each use.

    Two repairs are good: scale the limits in the three modules, or give `Reading` a method that returns degrees and use it everywhere. The second makes the next mistake harder. Undoing s5 repairs everything too, but gives up the exact sums. If the learner chooses it, ask who should be told. With degrees, 5.0 − 2.9 is not exactly 2.1, so the comparison at 2.0 needs care.
    """,
    dims=["correctness", "testing", "reliability", "communication"],
    questions=[
        ("p1", "Temperatures are stored ten times larger than before. Which comparison gives the same answer as before?", "`r.temp < 0`",
         "Multiplying by 10 does not change the sign. All other limits must be scaled too.", ["`r.temp < LIMIT` with LIMIT = 1", "`r.temp < 0`", "`last - r.temp > FAST` with FAST = 2"]),
        ("p2", "A colleague proposes to set LIMIT to 10 in `alerts.py` and to close the ticket. What is still wrong?", "The fuel estimate and the falling warning",
         "`heating.py` and `trend.py` compare tenths with whole degrees as well.", ["Nothing", "The table", "The fuel estimate and the falling warning", "The count of readings below zero"]),
    ],
    change_request="A new sensor reports hundredths of a degree. Describe the smallest change to `feed.py` and `Reading` after which no other module needs to know that.",
    recovery="`git switch -` leads back from an old revision. If your repair gets confusing, restore the three modules and write one failing test for the alarm first.",
    tools=("python3 standard library", "git"),
)

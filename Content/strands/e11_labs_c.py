"""E11-X04: tests for the place of the keyboard in a list that changes."""
from authoring import lab
from strands.e05_harness import HARNESS

FOCUS = r'''
"""A list of bird sightings that can be used with the keyboard and a screen reader. No window in this file.

Sightings(names)      names are different texts. The focus is on the first one, or on nothing if the list is empty.
names()               the names in the order of the screen
focus()               the name that has the focus, or None. It is None only if the list is empty.
press(key)            "down" and "up" go one step, "home" to the first and "end" to the last.
                      At the end of the list the focus stays where it is. It does not jump to the other end.
                      Other keys do nothing.
remove(name)          If the removed name had the focus, the focus goes to the name that came after it.
                      If it was the last one, the focus goes to the new last one. Otherwise the focus stays on its name.
insert(index, name)   Puts a new name before the present position index (0 is the top, len(names()) the end).
                      The focus stays on its name. In an empty list the new name gets the focus.
arrange(names)        The same names in a new order. The focus stays on its name.
spoken()              what the screen reader says: "Wren, 2 of 5, selected", or "No sightings"
"""


class Sightings:
    def __init__(self, names):
        self._names = list(names)
        self._at = 0

    def names(self):
        return list(self._names)

    def focus(self):
        return self._names[self._at] if self._names else None

    def press(self, key):
        last = max(0, len(self._names) - 1)
        if key == "down":
            self._at = min(last, self._at + 1)
        elif key == "up":
            self._at = max(0, self._at - 1)
        elif key == "home":
            self._at = 0
        elif key == "end":
            self._at = last

    def remove(self, name):
        gone = self._names.index(name)
        del self._names[gone]
        if gone < self._at or self._at == len(self._names):
            self._at = max(0, self._at - 1)

    def insert(self, index, name):
        if self._names and index <= self._at:
            self._at += 1
        self._names.insert(index, name)

    def arrange(self, names):
        focused = self.focus()
        self._names = list(names)
        self._at = self._names.index(focused) if self._names else 0

    def spoken(self):
        if not self._names:
            return "No sightings"
        return f"{self.focus()}, {self._at + 1} of {len(self._names)}, selected"
'''

MUTANTS = r'''
def make(fault=None):
    class Sightings:
        """Remembers the focused name and not a position, so it differs from the version in the folder."""

        def __init__(self, names):
            self.list, self.name = list(names), None
            if self.list and fault != "starts without a focus":
                self.name = self.list[0]

        def names(self):
            return list(self.list)

        def focus(self):
            return self.name

        def press(self, key):
            if self.name is None:
                if fault == "crashes on a key in an empty list" and not self.list:
                    raise IndexError("list index out of range")
                return
            i, last = self.list.index(self.name), len(self.list) - 1
            if key == "down":
                i = (i + 1) % len(self.list) if fault == "jumps from the last name to the first" else min(last, i + 1)
            elif key == "up":
                i = (i - 1) % len(self.list) if fault == "jumps from the first name to the last" else max(0, i - 1)
            elif key == "home":
                i = 0
            elif key == "end":
                i = last - 1 if fault == "goes to the last but one with the key end" and last > 0 else last
            elif fault == "moves on when a letter is pressed":
                i = min(last, i + 1)
            self.name = self.list[i]

        def remove(self, name):
            i = self.list.index(name)
            self.list.remove(name)
            if not self.list:
                self.name = None
            elif name == self.name:
                if fault == "loses the focus when the focused name is removed":
                    self.name = None
                elif fault == "goes to the top when the focused name is removed":
                    self.name = self.list[0]
                elif fault == "goes up when the focused name is removed":
                    self.name = self.list[max(0, i - 1)]
                elif fault == "loses the focus when the last name is removed" and i == len(self.list):
                    self.name = None
                else:
                    self.name = self.list[min(i, len(self.list) - 1)]
            elif fault == "slips to the next name when one above is removed":
                at = self.list.index(self.name)
                self.name = self.list[min(at + 1, len(self.list) - 1)] if i <= at else self.name

        def insert(self, index, name):
            at = self.list.index(self.name) if self.name is not None else None
            self.list.insert(index, name)
            if at is None:
                self.name = None if fault == "gives no focus to the first name of an empty list" else name
            elif fault == "slips to another name when one is inserted above" and index <= at:
                self.name = self.list[at]
            elif fault == "gives the focus to every new name":
                self.name = name

        def arrange(self, names):
            at = self.list.index(self.name) if self.name is not None else None
            self.list = list(names)
            if fault == "keeps the position and not the name in a new order" and at is not None:
                self.name = self.list[at]

        def spoken(self):
            if not self.list:
                return "" if fault == "says nothing for an empty list" else "No sightings"
            at = self.list.index(self.name) if self.name is not None else 0
            return f"{self.name}, {at if fault == 'counts from zero when it speaks' else at + 1} of {len(self.list)}, selected"
    return Sightings

FAULTS = ["starts without a focus", "crashes on a key in an empty list", "jumps from the last name to the first",
          "jumps from the first name to the last", "goes to the last but one with the key end", "moves on when a letter is pressed",
          "loses the focus when the focused name is removed", "goes to the top when the focused name is removed",
          "goes up when the focused name is removed", "loses the focus when the last name is removed",
          "slips to the next name when one above is removed", "gives no focus to the first name of an empty list",
          "slips to another name when one is inserted above", "gives the focus to every new name",
          "keeps the position and not the name in a new order", "says nothing for an empty list", "counts from zero when it speaks"]

def verdict(run, sightings):
    try:
        run(sightings)
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None
'''

TEST_SOL = r'''
"""Tests for the place of the keyboard. `run` receives a class with the contract of sightings.py."""

BIRDS = ["Wren", "Robin", "Heron", "Swift", "Magpie"]


def at(Sightings, name, names=BIRDS):
    """A list with the focus on this name, reached with the keyboard."""
    s = Sightings(names)
    for _ in range(names.index(name)):
        s.press("down")
    assert s.focus() == name, f"after {names.index(name)} steps down the focus is on {s.focus()}"
    return s


def check(s, focus, names, story):
    assert s.names() == names, f"{story}: the list is {s.names()}, expected {names}"
    assert s.focus() == focus, f"{story}: the focus is on {s.focus()}, expected {focus}"
    spoken = f"{focus}, {names.index(focus) + 1} of {len(names)}, selected" if names else "No sightings"
    assert s.spoken() == spoken, f"{story}: spoken {s.spoken()!r}, expected {spoken!r}"


def run(Sightings):
    check(Sightings(BIRDS), "Wren", BIRDS, "a new list")

    # Every key on every place, also at both ends
    for i, name in enumerate(BIRDS):
        for key, goal in (("down", min(i + 1, 4)), ("up", max(i - 1, 0)), ("home", 0), ("end", 4), ("x", i)):
            s = at(Sightings, name)
            s.press(key)
            check(s, BIRDS[goal], BIRDS, f"{key} on {name}")

    # Remove every name while every name has the focus
    for i, focused in enumerate(BIRDS):
        for gone in BIRDS:
            s = at(Sightings, focused)
            s.remove(gone)
            left = [name for name in BIRDS if name != gone]
            check(s, focused if gone != focused else left[min(i, 3)], left, f"{gone} removed, focus was on {focused}")

    # Insert at every index while every name has the focus
    for focused in BIRDS:
        for index in range(6):
            s = at(Sightings, focused)
            s.insert(index, "Kestrel")
            check(s, focused, BIRDS[:index] + ["Kestrel"] + BIRDS[index:], f"insert at {index}, focus was on {focused}")

    for focused in BIRDS:
        s = at(Sightings, focused)
        s.arrange(sorted(BIRDS))
        check(s, focused, sorted(BIRDS), f"sorted, focus was on {focused}")

    # An empty list, and the way there and back
    s = Sightings(["Wren"])
    s.remove("Wren")
    check(s, None, [], "the only name removed")
    for key in ("down", "up", "home", "end"):
        s.press(key)
    check(s, None, [], "keys in an empty list")
    s.arrange([])
    s.insert(0, "Robin")
    check(s, "Robin", ["Robin"], "first name in an empty list")


if __name__ == "__main__":
    from sightings import Sightings
    run(Sightings)
    print("the current version passes")
'''

lab(
    id="E11-X04", slot="testdesign", title="Where did the keyboard go?", family="e11-focus-tests", skill="accessible-focus", minutes=45,
    objective="Write tests that follow the keyboard focus through every change of a list, including the ends and the empty list.",
    ticket="""
    A birdwatcher who is blind uses an app for sightings with the keyboard and a screen reader. The message was short: "When I delete a bird, I am nowhere. I press the arrow key and hear nothing. I have to begin at the top of the window again, every time." Sighted people had never noticed, because they click.

    A second version put the focus on the top of the list after each deletion. That was hardly better with 200 birds. The current version seems right, but nobody dares to change it.

    The behaviour is a plain class without a window. Its rules stand at the top of `sightings.py`. Write `run(Sightings)` in `test_sightings.py`. It receives a class, uses only the public methods, and raises `AssertionError` if a rule is broken. Versions with a single small fault will be handed to it. Each must be caught, and correct versions must pass, whatever they look like inside.
    """,
    files={
        "sightings.py": FOCUS,
        "test_sightings.py": r'''
"""Tests for the place of the keyboard. `run` receives a class with the contract of sightings.py."""


def run(Sightings):
    s = Sightings(["Wren", "Robin"])
    s.press("down")
    assert s.focus() == "Robin"
    s.remove("Wren")
    assert s.names() == ["Robin"]


if __name__ == "__main__":
    from sightings import Sightings
    run(Sightings)
    print("the current version passes")
''',
    },
    editable=["test_sightings.py"],
    visible=HARNESS + MUTANTS + r'''
tests, current = use("test_sightings"), use("sightings")

@case("your tests accept the current version")
def _():
    why = verdict(tests.run, current.Sightings)
    if why:
        return f"rejected with {why}"

for fault in ("loses the focus when the focused name is removed", "goes to the top when the focused name is removed"):
    @case(f"your tests catch a list that {fault}")
    def _():
        if verdict(tests.run, make(fault)) is None:
            return "every test passed, so the person of the ticket would be lost again"

done()
''',
    heldout=HARNESS + MUTANTS + r'''
tests, current = use("test_sightings"), use("sightings")

@case("accepts the current version")
def _():
    why = verdict(tests.run, current.Sightings)
    if why:
        return f"rejected with {why}"

@case("accepts another correct version that remembers the name and not the position")
def _():
    why = verdict(tests.run, make())
    if why:
        return f"rejected with {why}"

for fault in FAULTS:
    @case(f"catches a list that {fault}")
    def _():
        if verdict(tests.run, make(fault)) is None:
            return "all tests passed"

done()
''',
    solution={"test_sightings.py": TEST_SOL},
    wrong=[
        ("Each rule is tested once with a focus in the middle of the list. The ends and the empty list are never tried, and there the focus gets lost.", {"test_sightings.py": r'''
def run(Sightings):
    birds = ["Wren", "Robin", "Heron", "Swift"]
    s = Sightings(birds)
    s.press("down")
    assert s.focus() == "Robin"
    s.remove("Robin")
    assert s.focus() == "Heron"
    s.remove("Wren")
    assert s.focus() == "Heron"
    s.insert(0, "Kestrel")
    assert s.focus() == "Heron"
    s.arrange(["Swift", "Heron", "Kestrel"])
    assert s.focus() == "Heron"
    s.press("up")
    assert s.focus() == "Swift"
'''}),
        ("The tests check where the focus is, but never what is spoken. A person who only listens could hear the wrong number or nothing at all.", {
            "test_sightings.py": TEST_SOL.replace("    assert s.spoken() == spoken, f\"{story}: spoken {s.spoken()!r}, expected {spoken!r}\"\n", "")}),
        ("The tests read the private position of the current version. A correct version that stores the name instead is rejected.", {
            "test_sightings.py": TEST_SOL.replace("    spoken = f\"", "    assert not names or s._at == names.index(focus)\n    spoken = f\"", 1)}),
    ],
    questions=[("t1", "The focus is on the last of five names, and exactly this one is removed. Where must the focus be?", "On the new last name",
                "There is no name after it. The nearest place that still exists is the new end of the list.", ["On the first name", "On nothing", "On the new last name"])],
    hints=[
        "Give each method a row and ask: where can the focus be? At the top, in the middle, at the end, or nowhere.",
        "Write a helper that brings the focus to a certain name with the arrow keys. Then each test is one short story.",
        "One list with five names has only 25 pairs of *focused* and *removed*. Two loops try them all.",
        "After each step compare three things: the names, the focus and the spoken text. A helper `check` keeps the tests short.",
        "Walk into the empty list and out again: remove the only name, press all keys, insert a new one.",
    ],
    notes="""
    The focus is data. Once it is data, it can be tested like any other value, quickly and without a window. That is the main lesson.

    A table of all pairs is better than clever examples. Five names give 25 removals and 30 insertions, and this finds faults that nobody would have thought of. Most faults hide at the end of the list or in the empty list.

    The spoken text belongs into the tests. For a person who listens, it *is* the screen. A wrong number is as bad as a wrong picture.

    The limit is just as important: these tests prove that the model is right. Whether the real window follows the model, and whether the sentence is pleasant to hear, needs the running app with a screen reader and a person who uses one.
    """,
    dims=["testing", "requirements", "communication"], prereqs=("E11-L03",),
    failure_injection="Seventeen versions of the list, each with one fault that only shows at certain places of the focus.",
    change_request="Several names can be selected and deleted together. Extend the contract: where does the focus go if the focused name is among them, and what does the screen reader say?",
)

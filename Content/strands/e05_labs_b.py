"""E05-X04: tests for a bounded queue."""
from authoring import lab
from strands.e05_harness import HARNESS

BOUNDED = r'''
"""The line of scanned pages between the scanner and the text reader.

The contract:

    offer(page)   Store the page and return True. If the line is full or closed,
                  store nothing and return False. It never waits and never
                  removes a page to make room.
    take()        Return the oldest page and free its place. Return None if no
                  page is waiting. This also works after close().
    close()       From now on every offer is refused. Waiting pages stay.
    finished()    True only when the line is closed and no page is waiting.
                  The text reader stops when it sees True.

A page is any value except None. Capacity is at least 1.
"""
from collections import deque


class BoundedQueue:
    def __init__(self, capacity):
        self._capacity = capacity
        self._pages = deque()
        self._closed = False

    def offer(self, page):
        if self._closed or len(self._pages) >= self._capacity:
            return False
        self._pages.append(page)
        return True

    def take(self):
        return self._pages.popleft() if self._pages else None

    def close(self):
        self._closed = True

    def finished(self):
        return self._closed and not self._pages
'''

MUTANTS = r'''
def make(fault=None):
    """The scanner line again, built separately, with one fault switched on."""
    class Line:
        def __init__(self, capacity):
            self.cap = capacity
            self.items = []
            self.shut = False
            self.ever = 0

        def offer(self, page):
            if self.shut and fault != "still accepts pages after close":
                return False
            used = self.ever if fault == "places are never freed again" else len(self.items)
            room = self.cap + (1 if fault == "holds one page too many" else 0)
            if used >= room:
                if fault == "throws away the oldest page when full":
                    self.items.pop(0)
                elif fault == "says True but loses the page when full":
                    return True
                else:
                    return False
            self.items.append(page)
            self.ever += 1
            return True

        def take(self):
            if not self.items:
                return None
            if fault == "stops handing out pages after close" and self.shut:
                return None
            return self.items.pop(-1 if fault == "hands out the newest page first" else 0)

        def close(self):
            self.shut = True
            if fault == "close throws waiting pages away":
                self.items.clear()

        def finished(self):
            if fault == "reports finished while pages are waiting":
                return self.shut
            if fault == "reports finished whenever it is empty":
                return not self.items
            return self.shut and not self.items
    return Line

def verdict(run, queue):
    """None if the learner's tests accept this queue, otherwise their complaint."""
    try:
        run(queue)
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None
'''

lab(
    id="E05-X04", slot="testdesign", title="Tests for a line that can say no", family="e05-bounded-queue-tests", skill="backpressure", minutes=35,
    objective="Turn a written contract into tests that accept every correct bounded queue and reject the realistic broken ones.",
    ticket="""
    A library scans old newspapers. The scanner is faster than the program that reads the text, so 9,000 pages once piled up in memory and the computer froze. The team now uses a line with a fixed number of places. When it is full, `offer` returns False and the scanner pauses.

    The class has been rewritten three times this year, and each release broke something different: a lost page, a reader that stopped too early, a scanner that never got a place again. The only test checks one page. Write `run(Queue)` in `test_line.py`. It receives a class, exercises it, and raises `AssertionError` if the class breaks the contract written at the top of `bounded.py`. It must accept any class that keeps the contract, so use only the four public methods.
    """,
    files={
        "bounded.py": BOUNDED,
        "test_line.py": r'''
"""Tests for the scanner line. `run` receives a class with the BoundedQueue contract."""


def run(Queue):
    line = Queue(2)
    assert line.offer("page 1") is True, "an empty line must accept a page"
    assert line.take() == "page 1", "the page must come back"


if __name__ == "__main__":
    from bounded import BoundedQueue
    run(BoundedQueue)
    print("the current version passes")
''',
    },
    editable=["test_line.py"],
    visible=HARNESS + MUTANTS + r'''
tests, bounded = use("test_line"), use("bounded")

@case("your tests accept the current version")
def _():
    why = verdict(tests.run, bounded.BoundedQueue)
    if why:
        return f"a correct queue was rejected with {why}"

@case("your tests catch a queue that hands out the newest page first")
def _():
    if verdict(tests.run, make("hands out the newest page first")) is None:
        return "the tests passed, so the order of pages is not checked yet"

done()
''',
    heldout=HARNESS + MUTANTS + r'''
tests, bounded = use("test_line"), use("bounded")

@case("accepts the current version")
def _():
    why = verdict(tests.run, bounded.BoundedQueue)
    if why:
        return why

@case("accepts another correct version with different insides")
def _():
    why = verdict(tests.run, make())
    if why:
        return f"rejected with {why}"

for fault in ("holds one page too many", "throws away the oldest page when full", "says True but loses the page when full",
              "places are never freed again", "hands out the newest page first", "still accepts pages after close",
              "close throws waiting pages away", "stops handing out pages after close",
              "reports finished while pages are waiting", "reports finished whenever it is empty"):
    @case(f"rejects a queue that {fault}" if not fault.startswith("close") else "rejects a queue whose close throws waiting pages away")
    def _():
        if verdict(tests.run, make(fault)) is None:
            return "every test passed on this broken queue"

done()
''',
    solution={"test_line.py": r'''
"""Tests for the scanner line. `run` receives a class with the BoundedQueue contract."""


def oldest_first(Queue):
    line = Queue(3)
    for page in ("p1", "p2", "p3"):
        assert line.offer(page) is True, f"there is room for {page}"
    got = [line.take(), line.take(), line.take()]
    assert got == ["p1", "p2", "p3"], f"pages came back as {got}"
    assert line.take() is None, "an empty line returns None"


def full_line_refuses_and_keeps(Queue):
    line = Queue(2)
    assert line.offer("p1") and line.offer("p2")
    assert line.offer("p3") is False, "a full line must refuse"
    assert line.take() == "p1", "a refusal must not remove a waiting page"
    assert line.take() == "p2"
    assert line.take() is None, "the refused page must not appear"


def places_are_reused(Queue):
    line = Queue(1)
    for number in range(5):
        assert line.offer(number) is True, f"page {number}: the place was free again"
        assert line.offer("extra") is False
        assert line.take() == number


def closing(Queue):
    line = Queue(3)
    assert line.finished() is False, "an open empty line is not finished"
    line.offer("p1")
    line.offer("p2")
    line.close()
    assert line.offer("late") is False, "a closed line refuses"
    assert line.finished() is False, "two pages are still waiting"
    assert [line.take(), line.take()] == ["p1", "p2"], "waiting pages survive close"
    assert line.finished() is True, "closed and empty means finished"


def run(Queue):
    for test in (oldest_first, full_line_refuses_and_keeps, places_are_reused, closing):
        test(Queue)


if __name__ == "__main__":
    from bounded import BoundedQueue
    run(BoundedQueue)
    print("the current version passes")
'''},
    wrong=[
        ("checks order and capacity but never closes the line", {"test_line.py": r'''
def run(Queue):
    line = Queue(2)
    assert line.offer("a") is True
    assert line.offer("b") is True
    assert line.offer("c") is False
    assert line.take() == "a"
    assert line.offer("d") is True
    assert line.take() == "b"
    assert line.take() == "d"
    assert line.take() is None
'''}),
        ("looks at private fields, so another correct version fails", {"test_line.py": r'''
def run(Queue):
    line = Queue(2)
    line.offer("a")
    line.offer("b")
    assert line.offer("c") is False
    assert list(line._pages) == ["a", "b"]
    assert line.take() == "a"
    line.close()
    assert line.offer("d") is False
    assert not line.finished()
    assert line.take() == "b"
    assert line.finished()
'''}),
    ],
    questions=[("p1", "A test fills a line of 2 places, sees the third offer refused and stops there. Which broken queue can still pass?", "One that never frees a place after take()",
                "The test never offers a page after a take, so it cannot tell a freed place from a lost one.",
                ["One that holds one page too many", "One that never frees a place after take()", "One that accepts everything"])],
    hints=[
        "Read the contract line by line. Write down one observable consequence for each sentence before you write code.",
        "A refusal makes two promises: the return value is False, and nothing in the line changed. Check both.",
        "Fill, refuse, take, then offer again. What should the last offer return?",
        "Close a line that still holds two pages. Ask `finished()` before and after you take them.",
        "Is an open, empty line finished? A reader that believes so would stop while the scanner is warming up.",
    ],
    notes="""
    Good tests here follow sequences of calls, because most faults show only after a second or third step. The strongest single test is fill → refuse → take → offer. Closing needs its own test with pages still waiting.

    Reject tests that read `_pages` or `_capacity`: the held-out check includes a correct version with other field names. A model-based test, which runs random calls against a plain list and compares results, is also an excellent answer if the seed is fixed. Ask the learner which fault would be the most expensive in the library: silent loss is worse than a crash, because nobody notices it.
    """,
    dims=["testing", "requirements"], prereqs=("E05-L04",),
    failure_injection="Ten queue versions, each with one realistic fault.",
    change_request="The library wants `offer` to tell apart *full* and *closed*. Change the contract first, then your tests, and list which old callers would notice.",
)

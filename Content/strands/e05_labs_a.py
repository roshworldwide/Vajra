"""E05 labs X01-X03: schedules, atomic saves, locks."""
from authoring import lab
from strands.e05_harness import HARNESS

lab(
    id="E05-X01", slot="reading", title="Two clerks, one seat count", family="e05-schedule-reading", skill="step-interleaving", minutes=20,
    objective="Follow a schedule by hand and say exactly which step makes a shared number wrong.",
    ticket="""
    A small cinema sells tickets at two desks. Both desks share one number: the seats still free. On Friday the screen said 4 seats were free, but 5 seats minus 2 sold tickets is 3. One guest also arrived with a ticket for a seat that did not exist.

    Nothing crashed and no error was logged. The team rebuilt the sale as two separate steps, `look` and `sell`, and wrote a player that runs those steps in any order you list. Read the three files. Work each answer out on paper first, then run `demo.py` if you want to compare. You do not need to change any code.
    """,
    files={
        "box.py": r'''
"""Tonight's free seats, shared by two clerks."""


class Box:
    def __init__(self, free):
        self.free = free      # the shared number on the screen
        self.sold = []        # one name for every ticket handed out


class Clerk:
    def __init__(self, name, box):
        self.name = name
        self.box = box
        self.seen = None      # this clerk's private note

    def look(self):
        """Step 1: copy the shared number onto the private note."""
        self.seen = self.box.free

    def sell(self):
        """Step 2: trust the note, hand out a ticket, write the new number."""
        if self.seen > 0:
            self.box.sold.append(self.name)
            self.box.free = self.seen - 1
''',
        "player.py": r'''
"""Run the clerks' steps in exactly the order given. No threads, no luck."""
from box import Box, Clerk


def play(free, order):
    """`order` is a string such as "Al As Bl Bs".

    The first letter is the clerk: A for Ana, B for Ben.
    The second letter is the step: l for look, s for sell.
    """
    box = Box(free)
    clerks = {"A": Clerk("Ana", box), "B": Clerk("Ben", box)}
    for step in order.split():
        clerk = clerks[step[0]]
        if step[1] == "l":
            clerk.look()
        else:
            clerk.sell()
    return box
''',
        "demo.py": r'''
"""Change the lists below and run this file to test a prediction."""
from player import play

EXAMPLES = [
    (5, "Al As"),
    (5, "Al As Al As"),
    (2, "Bl Bs Al As"),
]

for free, order in EXAMPLES:
    box = play(free, order)
    print(f"start {free}, order {order!r}: free is now {box.free}, tickets handed out {len(box.sold)}")
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "`play(5, \"Al As Bl Bs\")` returns a box. What is `free`?", "3",
         "Ana finishes before Ben looks. Ben's note says 4, so Ben writes 3. When whole sales run one after the other the number is right.", ["2", "3", "4", "5"]),
        ("q2", "`play(5, \"Al Bl As Bs\")` hands out two tickets. What is `free` at the end?", "4",
         "Both notes say 5. Ana writes 4. Ben also writes 5 − 1 = 4 and covers Ana's update. This is Friday's screen.", ["2", "3", "4", "5"]),
        ("q3", "In that same run, which step is the first one that leaves the shared number wrong?", "Bs",
         "After `As` the number is 4 and one ticket is sold, which is right. After `Bs` two tickets are sold and the number is still 4. `Bl` only made a private note, which will soon be out of date.",
         ["Al", "Bl", "As", "Bs"]),
        ("q4", "One seat is left: `play(1, \"Al Bl As Bs\")`. How many tickets are handed out?", "2",
         "Both notes say 1, so both `if self.seen > 0` tests pass. The test reads the note, not the shared number. One guest has no seat.", ["0", "1", "2"]),
        ("q5", "`play(5, \"Al Bl As Al As Bs\")`: three tickets are handed out. How many of those sales does the final number forget?", "2",
         "Ana takes the number to 4 and then 3. Ben still has the note 5 and writes 4. Three tickets were sold but the number only fell by one, so two sales are forgotten.",
         ["0", "1", "2", "3"]),
        ("q6", "Which change removes the fault for every possible order?", "Make look and sell one step that no other clerk can enter halfway",
         "The gap between looking and selling is the fault. Looking again, waiting or hurrying makes a bad order less likely, but some order still fits into the gap.",
         ["Ask each clerk to look twice before selling", "Wait a moment before every sell", "Make look and sell one step that no other clerk can enter halfway", "Use a faster computer"]),
    ],
    hints=[
        "Draw three columns: the shared number, Ana's note, Ben's note. Fill in one row per step.",
        "`look` never changes the shared number. `sell` never reads it. Check the code to be sure.",
        "A note stays the same until that clerk looks again, even if the shared number moves.",
        "For the first wrong state, compare two facts after every step: starting seats minus tickets handed out, and the number on the screen.",
    ],
    notes="""
    The lab separates three ideas that learners often merge: the shared value, the private copy and the order of steps. Q3 is the diagnostic one. Many people pick `Bl` because it is where the trouble starts. Accept a spoken argument that the *cause* is the gap opened at `Bl`, but the first wrong business state is after `Bs`.

    Q6 should lead to the word "atomic" in the learner's own terms: nobody else can see or enter the middle. Watch for answers that treat waiting as a fix. Ask them for an order that still breaks it.
    """,
    dims=["correctness", "communication"], prereqs=("E05-L01",),
)

lab(
    id="E05-X02", slot="implement", title="The notes file that came back empty", family="e05-atomic-save", skill="step-interleaving", minutes=25,
    objective="Order a few file operations so that a power cut at any moment leaves the old notes or the new notes, never something in between.",
    ticket="""
    A student's laptop battery died while the notes app was saving. After the restart the notes file existed but was empty. Two hours of revision were gone. Support has eleven reports like this.

    `save_notes` writes straight into the real file. Writing is not one action: the disk first empties the file, then fills it piece by piece, and keeps the result in memory until it is flushed. `disk.py` imitates this and can cut the power after any number of steps. Rewrite `save_notes` so that after a power cut and a restart the reader finds either all of the old text or all of the new text. When `save_notes` returns normally, the new text must survive a power cut in the next instant. You may only change `notes.py`.
    """,
    files={
        "disk.py": r'''
"""A tiny imitation of a disk whose power can fail between any two steps."""


class PowerCut(Exception):
    pass


class Disk:
    def __init__(self, steps_before_cut=None):
        self.files = {}                       # what programs see right now
        self.safe = {}                        # what survives a power cut
        self.steps_left = steps_before_cut    # None means the power never fails

    def _step(self):
        if self.steps_left is not None:
            if self.steps_left == 0:
                raise PowerCut("the battery died")
            self.steps_left -= 1

    def write(self, path, text):
        """Replace the content of `path`. This takes three steps, not one."""
        half = len(text) // 2
        for part in ("", text[:half], text):
            self._step()
            self.files[path] = part
            self.safe[path] = ""              # the name is on disk, the text is not

    def flush(self, path):
        """One step: force the text of `path` out of memory and onto the disk."""
        self._step()
        self.safe[path] = self.files[path]

    def rename(self, old, new):
        """One step: `new` now names what `old` named. Any earlier `new` is replaced."""
        self._step()
        self.files[new] = self.files.pop(old)
        self.safe[new] = self.safe.pop(old)

    def remove(self, path):
        """One step: delete `path`."""
        self._step()
        del self.files[path]
        del self.safe[path]

    def restart(self):
        """Turn the machine on again. Only flushed text is still there."""
        self.files = dict(self.safe)
        self.steps_left = None
''',
        "notes.py": r'''
"""Saving and loading the student's notes."""


def save_notes(disk, path, text):
    disk.write(path, text)
    disk.flush(path)


def load_notes(disk, path):
    """Return the saved text, or an empty string if nothing was ever saved."""
    return disk.files.get(path, "")
''',
        "demo.py": r'''
"""Cut the power after 0, 1, 2 ... steps and show what the reader finds."""
from disk import Disk, PowerCut
from notes import load_notes, save_notes

for steps in range(8):
    disk = Disk()
    save_notes(disk, "notes.txt", "old notes")
    disk.steps_left = steps
    try:
        save_notes(disk, "notes.txt", "new notes")
        result = "saved"
    except PowerCut:
        result = "power cut"
    disk.restart()
    print(f"after {steps} steps: {result:9} reader finds {load_notes(disk, 'notes.txt')!r}")
''',
    },
    editable=["notes.py"],
    visible=HARNESS + r'''
disk_mod = use("disk")
notes = use("notes")

@case("a normal save can be read back")
def _():
    d = disk_mod.Disk()
    notes.save_notes(d, "notes.txt", "hello")
    got = notes.load_notes(d, "notes.txt")
    if got != "hello":
        return f"expected 'hello', the reader found {got!r}"

@case("a power cut after the first step keeps the old notes")
def _():
    d = disk_mod.Disk()
    notes.save_notes(d, "notes.txt", "old notes")
    d.steps_left = 1
    try:
        notes.save_notes(d, "notes.txt", "new notes")
    except disk_mod.PowerCut:
        pass
    d.restart()
    got = notes.load_notes(d, "notes.txt")
    if got != "old notes":
        return f"expected 'old notes', the reader found {got!r}"

done()
''',
    heldout=HARNESS + r'''
disk_mod = use("disk")
notes = use("notes")
Disk, PowerCut = disk_mod.Disk, disk_mod.PowerCut

def attempt(d, path, text, steps):
    d.steps_left = steps
    try:
        notes.save_notes(d, path, text)
        finished = True
    except PowerCut:
        finished = False
    d.restart()
    return finished

@case("every cut point leaves the old text or the new text")
def _():
    for steps in range(30):
        d = Disk()
        notes.save_notes(d, "n.txt", "the old text")
        finished = attempt(d, "n.txt", "a much longer new text", steps)
        got = notes.load_notes(d, "n.txt")
        if got not in ("the old text", "a much longer new text"):
            return f"cut after {steps} steps: the reader finds {got!r}"
        if finished:
            return None
    return "the save needs more than 30 steps"

@case("text is safe as soon as the save returns")
def _():
    d = Disk()
    notes.save_notes(d, "n.txt", "first")
    d.restart()
    if notes.load_notes(d, "n.txt") != "first":
        return f"after a restart the reader finds {notes.load_notes(d, 'n.txt')!r}"
    notes.save_notes(d, "n.txt", "second")
    d.restart()
    if notes.load_notes(d, "n.txt") != "second":
        return f"after the second save and a restart the reader finds {notes.load_notes(d, 'n.txt')!r}"

@case("saving works again after any earlier power cut")
def _():
    for steps in range(12):
        d = Disk()
        notes.save_notes(d, "n.txt", "old")
        attempt(d, "n.txt", "lost attempt", steps)
        notes.save_notes(d, "n.txt", "final")
        d.restart()
        if notes.load_notes(d, "n.txt") != "final":
            return f"after a cut at step {steps} and a clean save the reader finds {notes.load_notes(d, 'n.txt')!r}"

@case("two different files do not disturb each other")
def _():
    d = Disk()
    notes.save_notes(d, "maths.txt", "sums")
    notes.save_notes(d, "art.txt", "colours")
    attempt(d, "art.txt", "shapes", 2)
    if notes.load_notes(d, "maths.txt") != "sums":
        return "saving art.txt changed maths.txt"

@case("saving an empty text is allowed")
def _():
    d = Disk()
    notes.save_notes(d, "n.txt", "something")
    notes.save_notes(d, "n.txt", "")
    d.restart()
    if notes.load_notes(d, "n.txt") != "":
        return "an intentionally empty note did not stay empty"

done()
''',
    solution={"notes.py": r'''
"""Saving and loading the student's notes."""


def save_notes(disk, path, text):
    """Prepare the new text under another name, make it durable, then switch names.

    The rename is a single step, so a reader sees the old file or the new file.
    """
    draft = path + ".saving"
    disk.write(draft, text)
    disk.flush(draft)
    disk.rename(draft, path)


def load_notes(disk, path):
    """Return the saved text, or an empty string if nothing was ever saved."""
    return disk.files.get(path, "")
'''},
    wrong=[
        ("renames a draft that was never flushed", {"notes.py": r'''
def save_notes(disk, path, text):
    draft = path + ".saving"
    disk.write(draft, text)
    disk.rename(draft, path)


def load_notes(disk, path):
    return disk.files.get(path, "")
'''}),
        ("deletes the old file before the switch", {"notes.py": r'''
def save_notes(disk, path, text):
    draft = path + ".saving"
    disk.write(draft, text)
    disk.flush(draft)
    if path in disk.files:
        disk.remove(path)
    disk.rename(draft, path)


def load_notes(disk, path):
    return disk.files.get(path, "")
'''}),
    ],
    questions=[("p1", "Before you change anything: the old notes are saved, then the power fails after 4 steps of the second save. What does the reader find after the restart?",
                "the new notes", "Steps 1–3 are the write, step 4 is the flush. After 4 steps the new text is durable, so the original code happens to survive here. It loses everything after 1, 2 or 3 steps.",
                ["the old notes", "half of the new notes", "nothing", "the new notes"])],
    hints=[
        "Run `demo.py` first. Which numbers of steps lose the student's work?",
        "The old text is the only safe copy until the new text is completely on the disk. So do not touch the old file yet.",
        "You can write the new text under a different name. What must happen to that file before it is worth trusting?",
        "Look for the one operation in `disk.py` that replaces a file in a single step.",
        "Three calls are enough: write a draft, flush the draft, and then give it the real name.",
    ],
    notes="""
    The order write → flush → rename is the whole lab. It is the same pattern real programs use with a temporary file, `os.fsync` and `os.replace`. On a real system the directory entry may need its own sync, and the temporary file must be in the same file system for the rename to be atomic. Mention this only after the learner succeeds.

    Another valid solution keeps two numbered copies and a pointer file, as long as switching the pointer is the last single step. Look for learners who add a flush after the rename: ask what the reader finds if the power fails between those two calls.
    """,
    dims=["correctness", "reliability"], prereqs=("E05-L01",),
    failure_injection="The disk raises PowerCut after a chosen number of steps. The held-out check tries every step.",
    recovery="Call `disk.restart()` and load the notes again. A leftover draft file is harmless and the next save overwrites it.",
    change_request="The app now keeps the previous version as `notes.txt.bak`. Show the order of steps that never leaves the student without at least one complete copy.",
)

LEDGER_V1 = r'''
"""Moving loyalty points between two cards. Frozen copy of the release behind the incident."""
from turns import give, take


def transfer(book, source, target, amount):
    """Move `amount` points. Return True if moved, False if the source has too few."""
    have = yield from book.read(source)
    there = yield from book.read(target)
    if have < amount:
        return False
    yield take(book.locks[source])
    yield take(book.locks[target])
    yield from book.write(source, have - amount)
    yield from book.write(target, there + amount)
    give(book.locks[target])
    give(book.locks[source])
    return True
'''

SCHED = r'''
"""A scheduler you control. Workers are generators and pause at every `yield`.

    run({"A": worker_a, "B": worker_b}, "AABAB")

lets A run to its next pause, then A again, then B, and so on. After the last
letter the workers that are left run one after another until all have ended.
"""


class Deadlock(Exception):
    pass


class Lock:
    def __init__(self, name):
        self.name = name
        self.owner = None


class take:
    """`yield take(lock)` pauses the worker until the lock is free, then owns it."""

    def __init__(self, lock):
        self.lock = lock


def give(lock):
    """Release a lock. This happens at once and does not pause the worker."""
    lock.owner = None


def run(workers, order=""):
    """Return each worker's return value. Raise Deadlock if nobody can move."""
    waiting_for = dict.fromkeys(workers)     # the lock each worker wants, or None
    results = {}

    def turn(name):
        """Give one turn to `name`. Return True if it moved."""
        if name in results or name not in workers:
            return False
        lock = waiting_for[name]
        if lock is not None:
            if lock.owner is not None:
                return False
            lock.owner = name
            waiting_for[name] = None
        try:
            pause = next(workers[name])
        except StopIteration as end:
            results[name] = end.value
            return True
        if isinstance(pause, take):
            waiting_for[name] = pause.lock
        return True

    for name in order:
        turn(name)
    while len(results) < len(workers):
        moved = False
        for name in workers:
            while turn(name):
                moved = True
        if not moved:
            stuck = {n: waiting_for[n].name for n in workers if n not in results}
            raise Deadlock(f"nobody can move, waiting for: {stuck}")
    return results
'''

BOOK = r'''
"""The shared table of points. Every read and write is a place where others may run."""
from turns import Lock


class Book:
    def __init__(self, points):
        self._points = dict(points)
        self.locks = {card: Lock(card) for card in points}

    def read(self, card):
        yield f"about to read {card}"
        return self._points[card]

    def write(self, card, value):
        yield f"about to write {card}"
        self._points[card] = value

    def snapshot(self):
        """For tests and reports, after all workers have ended."""
        return dict(self._points)
'''

lab(
    id="E05-X03", slot="repair", title="Points that vanish between two cards", family="e05-lost-update-repair", skill="critical-section", minutes=45,
    objective="Write a schedule that reproduces a lost update every time, then repair the critical section without creating a deadlock.",
    ticket="""
    A bookshop lets customers move loyalty points between family cards. Ana's card had 100 points. Two transfers from Ana to Ben, one of 30 and one of 20, were confirmed at almost the same moment. Ana ended with 80 points and Ben with 20. Thirty points are gone and both customers have a confirmation.

    The previous developer added locks and closed the issue, but it came back. Nobody could reproduce it, because it depends on timing. You have a scheduler that runs the workers in any order you write down.

    Do two things. First put an order in `repro.py` that makes the frozen release `ledger_v1.py` lose points for exactly these two transfers. Then repair `transfer` in `ledger.py`. A card must never go below zero, a transfer that returns False must change nothing, and all transfers must end, whatever the order. The import tool sometimes sends a card's points to the same card. That is allowed and must leave the balance as it was.
    """,
    files={
        "turns.py": SCHED, "book.py": BOOK, "ledger_v1.py": LEDGER_V1,
        "ledger.py": LEDGER_V1.replace(" Frozen copy of the release behind the incident.", ""),
        "repro.py": r'''
"""One order of turns that makes ledger_v1 lose points.

Worker A moves 30 from ana to ben. Worker B moves 20 from ana to ben.
Each letter gives one turn to that worker. After the last letter A runs to its
end, and then B. An empty order therefore runs one transfer after the other.
"""
from book import Book
from turns import run

ORDER = ""


def play(transfer, order):
    book = Book({"ana": 100, "ben": 0})
    results = run({"A": transfer(book, "ana", "ben", 30), "B": transfer(book, "ana", "ben", 20)}, order)
    return results, book.snapshot()


if __name__ == "__main__":
    import ledger_v1
    print(play(ledger_v1.transfer, ORDER))
''',
    },
    editable=["ledger.py", "repro.py"],
    visible=HARNESS + r'''
book, sched, v1 = use("book"), use("turns"), use("ledger_v1")
ledger, repro = use("ledger"), use("repro")

def two_transfers(transfer, order):
    b = book.Book({"ana": 100, "ben": 0})
    results = sched.run({"A": transfer(b, "ana", "ben", 30), "B": transfer(b, "ana", "ben", 20)}, order)
    return results, b.snapshot()

@case("your order makes the old release lose points")
def _():
    results, points = two_transfers(v1.transfer, repro.ORDER)
    if points == {"ana": 50, "ben": 50}:
        return f"with ORDER = {repro.ORDER!r} the old release is still right: {points}"

@case("the same order is harmless after your repair")
def _():
    results, points = two_transfers(ledger.transfer, repro.ORDER)
    if points != {"ana": 50, "ben": 50} or results != {"A": True, "B": True}:
        return f"expected ana 50 and ben 50 with both confirmed, got {points} and {results}"

@case("one transfer alone still works")
def _():
    b = book.Book({"ana": 10, "ben": 1})
    r = sched.run({"A": ledger.transfer(b, "ana", "ben", 10)})
    if b.snapshot() != {"ana": 0, "ben": 11} or r["A"] is not True:
        return f"moving all 10 points gave {b.snapshot()} and returned {r['A']}"

done()
''',
    heldout=HARNESS + r'''
from itertools import combinations
import random
book, sched, v1 = use("book"), use("turns"), use("ledger_v1")
ledger, repro = use("ledger"), use("repro")

def orders(n):
    """Every order with n turns for A and n turns for B."""
    for spots in combinations(range(2 * n), n):
        yield "".join("A" if i in spots else "B" for i in range(2 * n))

def play(start, moves, order):
    b = book.Book(start)
    r = sched.run({w: ledger.transfer(b, *m) for w, m in moves.items()}, order)
    return r, b.snapshot(), b

ALL = list(orders(6))

@case("the reproduction works on the old release")
def _():
    b = book.Book({"ana": 100, "ben": 0})
    sched.run({"A": v1.transfer(b, "ana", "ben", 30), "B": v1.transfer(b, "ana", "ben", 20)}, repro.ORDER)
    if b.snapshot() == {"ana": 50, "ben": 50}:
        return "ORDER does not make the old release lose points"

@case("same direction: right for all 924 orders")
def _():
    for o in ALL:
        r, p, _b = play({"ana": 100, "ben": 0}, {"A": ("ana", "ben", 30), "B": ("ana", "ben", 20)}, o)
        if p != {"ana": 50, "ben": 50} or r != {"A": True, "B": True}:
            return f"order {o}: {p}, {r}"

@case("opposite directions: right for all orders and nobody waits for ever")
def _():
    for o in ALL:
        try:
            r, p, _b = play({"ana": 100, "ben": 100}, {"A": ("ana", "ben", 30), "B": ("ben", "ana", 45)}, o)
        except sched.Deadlock as e:
            return f"order {o}: {e}"
        if p != {"ana": 115, "ben": 85}:
            return f"order {o}: {p}"

@case("not enough points for both: exactly one succeeds")
def _():
    for o in ALL:
        r, p, _b = play({"ana": 100, "ben": 0, "cy": 0}, {"A": ("ana", "ben", 80), "B": ("ana", "cy", 80)}, o)
        if sorted(r.values()) != [False, True] or p["ana"] != 20 or sum(p.values()) != 100:
            return f"order {o}: {p}, {r}"

@case("a refused transfer leaves no lock behind")
def _():
    b = book.Book({"ana": 5, "ben": 0})
    r = sched.run({"A": ledger.transfer(b, "ana", "ben", 6)})
    if r["A"] is not False or b.snapshot() != {"ana": 5, "ben": 0}:
        return f"moving 6 of 5 points returned {r['A']} with {b.snapshot()}"
    r = sched.run({"B": ledger.transfer(b, "ana", "ben", 5)})
    if r["B"] is not True or b.snapshot() != {"ana": 0, "ben": 5}:
        return f"the next transfer gave {r['B']} with {b.snapshot()}"

@case("a card can send points to itself")
def _():
    b = book.Book({"ana": 50, "ben": 0})
    r = sched.run({"A": ledger.transfer(b, "ana", "ana", 20)})
    if b.snapshot() != {"ana": 50, "ben": 0}:
        return f"the balance changed to {b.snapshot()}"
    r = sched.run({"B": ledger.transfer(b, "ana", "ben", 50)})
    if b.snapshot() != {"ana": 0, "ben": 50}:
        return f"the next transfer gave {b.snapshot()}"

@case("a ring of three transfers under 400 mixed orders")
def _():
    rng = random.Random(5)
    moves = {"A": ("ana", "ben", 10), "B": ("ben", "cy", 20), "C": ("cy", "ana", 30)}
    for _i in range(400):
        o = "".join(rng.choice("ABC") for _ in range(24))
        try:
            r, p, _b = play({"ana": 40, "ben": 40, "cy": 40}, moves, o)
        except sched.Deadlock as e:
            return f"order {o}: {e}"
        if p != {"ana": 60, "ben": 30, "cy": 30}:
            return f"order {o}: {p}"

done()
''',
    solution={
        "repro.py": r'''
"""One order of turns that makes ledger_v1 lose points.

A's first three turns read both balances. Then B runs from start to finish.
A continues with two old numbers and writes over B's transfer.
"""
from book import Book
from turns import run

ORDER = "AAABBBBBBBB"


def play(transfer, order):
    book = Book({"ana": 100, "ben": 0})
    results = run({"A": transfer(book, "ana", "ben", 30), "B": transfer(book, "ana", "ben", 20)}, order)
    return results, book.snapshot()


if __name__ == "__main__":
    import ledger_v1
    print(play(ledger_v1.transfer, ORDER))
''',
        "ledger.py": r'''
"""Moving loyalty points between two cards."""
from turns import give, take


def transfer(book, source, target, amount):
    """Move `amount` points. Return True if moved, False if the source has too few.

    Both cards stay locked from the first read to the last write. Locks are always
    taken in name order, so two transfers can never hold one each and wait.
    """
    cards = sorted({source, target})
    for card in cards:
        yield take(book.locks[card])
    try:
        have = yield from book.read(source)
        if have < amount:
            return False
        if source != target:
            there = yield from book.read(target)
            yield from book.write(source, have - amount)
            yield from book.write(target, there + amount)
        return True
    finally:
        for card in cards:
            give(book.locks[card])
''',
    },
    wrong=[
        ("locks both cards before reading, but in the order of the arguments", {
            "repro.py": 'ORDER = "AAABBBBBBBB"\n',
            "ledger.py": r'''
from turns import give, take


def transfer(book, source, target, amount):
    if source == target:
        return True
    yield take(book.locks[source])
    yield take(book.locks[target])
    have = yield from book.read(source)
    there = yield from book.read(target)
    ok = have >= amount
    if ok:
        yield from book.write(source, have - amount)
        yield from book.write(target, there + amount)
    give(book.locks[target])
    give(book.locks[source])
    return ok
'''}),
        ("checks the balance before taking the locks", {
            "repro.py": 'ORDER = "AAABBBBBBBB"\n',
            "ledger.py": r'''
from turns import give, take


def transfer(book, source, target, amount):
    if source == target:
        return True
    have = yield from book.read(source)
    if have < amount:
        return False
    first, second = sorted([source, target])
    yield take(book.locks[first])
    yield take(book.locks[second])
    have = yield from book.read(source)
    there = yield from book.read(target)
    yield from book.write(source, have - amount)
    yield from book.write(target, there + amount)
    give(book.locks[second])
    give(book.locks[first])
    return True
'''}),
        ("returns early and keeps the locks", {
            "repro.py": 'ORDER = "AAABBBBBBBB"\n',
            "ledger.py": r'''
from turns import give, take


def transfer(book, source, target, amount):
    cards = sorted({source, target})
    for card in cards:
        yield take(book.locks[card])
    have = yield from book.read(source)
    if have < amount:
        return False
    yield from book.write(source, have - amount)
    there = yield from book.read(target)
    yield from book.write(target, there + amount)
    for card in cards:
        give(book.locks[card])
    return True
'''}),
    ],
    questions=[("p1", "The old release already takes both locks. Which statement explains why points can still vanish?", "The balances are read before the locks are taken",
                "A lock only protects what happens while it is held. The numbers `have` and `there` are already old when the writes begin.",
                ["The locks are released in the wrong order", "The balances are read before the locks are taken", "Two locks cannot be held by one worker"])],
    hints=[
        "Start with `repro.py`. How many turns does A need before it has read both balances but written nothing?",
        "Let A read both balances, then let B run until it has ended, then let A continue. Print the result with `python3 repro.py`.",
        "In `ledger.py`, mark the first line that reads a balance and the last line that writes one. Everything between must happen while both locks are held.",
        "Now try two transfers in opposite directions. If A holds ana and B holds ben, what is each one waiting for?",
        "If everyone takes the locks in the same order, for example by name, a circle of waiting cannot form. What does that rule do when both names are equal?",
        "Release the locks on every way out, including the early `return False`. A `try` … `finally` around the protected part does this.",
    ],
    notes="""
    Three faults have to be avoided, and each has its own check: reading outside the lock (lost update), checking the balance outside the lock (overdraft) and taking two locks in different orders (deadlock). Leaving a lock held after a refusal is a fourth, quieter one.

    Also valid: one module-level lock for all transfers. It is simpler and slower under load, because unrelated cards wait for each other. Another valid design locks the source for its check and write, releases it, then locks the target. No points are lost, but a report taken in the middle would see them missing. Ask which of these the shop needs. Retrying after a version check would also work, but this Book has no versions.

    A learner who submits only the repair and no reproduction has not shown that the repaired fault was the reported one.
    """,
    dims=["correctness", "reliability", "testing"], prereqs=("E05-L02",),
    failure_injection="The scheduler places one worker's complete run between another worker's read and write.",
    recovery="Points already lost cannot be recomputed from balances. Compare the confirmations with the balances and credit the difference.",
    change_request="Transfers now have a fee that goes to a third card. State your lock rule for three cards and show why it still cannot deadlock.",
)

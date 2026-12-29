"""E08 labs X01-X04: acknowledgements, convergence, durable receipts, lease tests."""
from authoring import lab
from strands.e05_harness import HARNESS

lab(
    id="E08-X01", slot="reading", title="Two workers and the locker codes", family="e08-ack-order-reading", skill="delivery-guarantees", minutes=20,
    objective="Predict which messages are lost and which are repeated when a worker stops between its effect and its acknowledgement.",
    ticket="""
    A parcel locker service sends each customer a code by text message. The messages wait in a line. A worker takes the first one, sends it, and acknowledges it, and only then does the line forget it. There are two versions of the worker, written by two people. They contain the same three steps in a different order.

    Support has two piles of complaints. Some customers never got a code. Others got the same code three times. The worker computer restarts a few times a day, and nobody has connected the two facts yet. Read the three files. For each question follow the attempts one by one on paper. You can compare with `play.py` afterwards. Nothing needs to be changed.
    """,
    files={
        "line.py": r'''
"""A waiting line that keeps a message until somebody acknowledges it."""


class Line:
    def __init__(self, messages):
        self.waiting = list(messages)

    def first(self):
        """Look at the oldest message. It stays in the line."""
        return self.waiting[0]

    def acknowledge(self, message):
        """The message is done. Forget it."""
        self.waiting.remove(message)
''',
        "workers.py": r'''
"""Two versions of the worker. `stops` is True if the computer restarts in the middle."""


class Restart(Exception):
    pass


def worker_one(line, sent, stops):
    message = line.first()
    line.acknowledge(message)
    if stops:
        raise Restart
    sent.append(message)          # the text message leaves the building


def worker_two(line, sent, stops):
    message = line.first()
    sent.append(message)          # the text message leaves the building
    if stops:
        raise Restart
    line.acknowledge(message)
''',
        "play.py": r'''
"""Run a worker until the line is empty."""
from line import Line
from workers import Restart, worker_one, worker_two


def play(worker, messages, stops_at):
    """`stops_at` lists the attempts, counted from 1, in which the computer restarts."""
    line, sent, attempt = Line(messages), [], 0
    while line.waiting:
        attempt += 1
        try:
            worker(line, sent, attempt in stops_at)
        except Restart:
            pass                  # the computer is back and takes the next attempt
    return sent


if __name__ == "__main__":
    print("one, no restart:", play(worker_one, ["A", "B"], []))
    print("two, no restart:", play(worker_two, ["A", "B"], []))
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "`play(worker_one, [\"A\", \"B\", \"C\"], [2])` returns which messages?", "A C",
         "Attempt 2 acknowledges B and then stops. The line has forgotten B, and B was never sent. Nobody will notice, except the customer.", ["A B C", "A C", "A B B C", "B C"]),
        ("q2", "`play(worker_two, [\"A\", \"B\", \"C\"], [2])` returns which messages?", "A B B C",
         "Attempt 2 sends B and stops before the acknowledgement. B is still first in the line, so attempt 3 sends it again.", ["A B C", "A C", "A B B C", "A A B C"]),
        ("q3", "`play(worker_two, [\"A\", \"B\"], [1, 2, 3])`: how often is A sent?", "4",
         "Attempts 1, 2 and 3 all send A and stop. Attempt 4 sends A once more and acknowledges it. There is no upper limit to repetitions.", ["1", "2", "3", "4"]),
        ("q4", "Which promise does each worker keep when computers may restart?", "One: at most once. Two: at least once",
         "Worker one may lose a message but never repeats it. Worker two never loses one but may repeat it. The order of two lines decides.",
         ["One: at least once. Two: at most once", "One: at most once. Two: at least once", "Both: exactly once"]),
        ("q5", "A customer never got a code, and the line is empty. Which worker was running?", "worker_one",
         "With worker two a message leaves the line only after it was sent. An empty line then means that every code went out at least once.", ["worker_one", "worker_two", "Both are possible"]),
        ("q6", "Someone suggests another place for `acknowledge`, so that each code is sent exactly once. What is true?", "No place works, because sending and acknowledging are two steps with a gap between them",
         "Whichever comes first, a restart in the gap leaves one done and the other not. You need a receiver that ignores repetitions, or a way to make both one step.",
         ["Put it before the send", "Put it after the send", "No place works, because sending and acknowledging are two steps with a gap between them"]),
    ],
    hints=[
        "Make a table with one row per attempt: first message in the line, was it sent, was it acknowledged.",
        "A restart skips every line of the worker below it. Which line is that in each version?",
        "A message comes again exactly when it was not acknowledged.",
        "To find lost messages, look for an acknowledgement without a send. To find repeated ones, look for a send without an acknowledgement.",
    ],
    notes="""
    The two piles of complaints map onto the two workers: missing codes come from acknowledging first, repeated codes from acknowledging last. Q6 is the bridge to the repair lab. Learners often propose a third order or a longer pause. Ask them to name the state after a restart in the gap.

    For a locker code, repetition is harmless and loss is not, so worker two is the better choice. For a payment, neither is acceptable. Let the learner find one more example for each side.
    """,
    dims=["correctness", "communication"], prereqs=("E08-L01",),
)

LIST_DOC = r'''
"""The shopping list that three phones share.

Every change is a dict:
    {"item": "milk", "version": 3, "by": "Ana", "state": "buy"}
state is "buy", "bought" or "removed".

A phone keeps, for each item, the winning change. `book` is a dict: item -> change.

Which of two changes for the same item wins?
  * The one with the higher version.
  * With equal versions, the one whose `by` comes later in the alphabet.
"""
'''

lab(
    id="E08-X02", slot="implement", title="Three phones, one shopping list", family="e08-convergent-merge", skill="version-ordering", minutes=28,
    objective="Write a rule for applying changes so that every phone ends with the same list, whatever order the changes arrive in and however often.",
    ticket="""
    Ana, Ben and Cem share a flat and a shopping list app. Each phone sends its changes to the others. The messages travel on different ways, so they arrive in different orders, and some arrive twice. On Saturday Ana's phone said "milk: bought", Ben's said "milk: buy", and the bread that Cem had removed was back on one phone.

    Write two functions in `flatlist.py`. `apply` takes one change and updates the phone's book by the rule at the top of the file. `to_buy` returns what is left to buy. The aim is that three phones which have received the same changes show the same list, in whatever order the changes came. There is no server that could decide.
    """,
    files={
        "flatlist.py": LIST_DOC + r'''

def apply(book, change):
    """Take one change into account. Return nothing."""
    if change["state"] == "removed":
        book.pop(change["item"], None)
    else:
        book[change["item"]] = change


def to_buy(book):
    """The items with state "buy", in alphabetical order."""
    return []
''',
        "phones.py": r'''
"""Saturday's messages in the order in which each phone received them."""
from flatlist import apply, to_buy

MILK_1 = {"item": "milk", "version": 1, "by": "Ana", "state": "buy"}
MILK_2 = {"item": "milk", "version": 2, "by": "Ben", "state": "bought"}
BREAD_1 = {"item": "bread", "version": 1, "by": "Ben", "state": "buy"}
BREAD_2 = {"item": "bread", "version": 2, "by": "Cem", "state": "removed"}
EGGS_A = {"item": "eggs", "version": 1, "by": "Ana", "state": "buy"}
EGGS_C = {"item": "eggs", "version": 1, "by": "Cem", "state": "bought"}

ARRIVED = {
    "Ana": [MILK_1, BREAD_1, MILK_2, BREAD_2, EGGS_A, EGGS_C],
    "Ben": [MILK_2, BREAD_1, MILK_1, BREAD_2, EGGS_C, EGGS_A],
    "Cem": [BREAD_2, MILK_1, MILK_1, BREAD_1, EGGS_C, EGGS_A, MILK_2],
}


def book_of(phone):
    book = {}
    for change in ARRIVED[phone]:
        apply(book, change)
    return book


if __name__ == "__main__":
    for phone in ARRIVED:
        book = book_of(phone)
        print(phone, {item: change["state"] for item, change in sorted(book.items())}, "to buy:", to_buy(book))
''',
    },
    editable=["flatlist.py"],
    visible=HARNESS + r'''
flatlist, phones = use("flatlist"), use("phones")

@case("a newer change replaces an older one")
def _():
    book = {}
    flatlist.apply(book, phones.MILK_1)
    if flatlist.to_buy(book) != ["milk"]:
        return f"after the first change the list is {flatlist.to_buy(book)}"
    flatlist.apply(book, phones.MILK_2)
    if flatlist.to_buy(book) != []:
        return f"the milk was bought, but the list is {flatlist.to_buy(book)}"

@case("an older change that arrives later is ignored")
def _():
    book = {}
    flatlist.apply(book, phones.MILK_2)
    flatlist.apply(book, phones.MILK_1)
    if flatlist.to_buy(book) != []:
        return f"the list is {flatlist.to_buy(book)}"

done()
''',
    heldout=HARNESS + r'''
from itertools import permutations
flatlist, phones = use("flatlist"), use("phones")

def after(changes):
    book = {}
    for change in changes:
        flatlist.apply(book, change)
    return flatlist.to_buy(book)

def change(item, version, by, state):
    return {"item": item, "version": version, "by": by, "state": state}

@case("Saturday: all three phones show the same list")
def _():
    lists = {p: flatlist.to_buy(phones.book_of(p)) for p in phones.ARRIVED}
    if any(x != [] for x in lists.values()):
        return f"nothing is left to buy, but the phones show {lists}"

@case("a removed item stays removed when an old change arrives late")
def _():
    got = after([phones.BREAD_2, phones.BREAD_1])
    if got != []:
        return f"the bread is back: {got}"
    got = after([phones.BREAD_1, phones.BREAD_2, change("bread", 3, "Ana", "buy")])
    if got != ["bread"]:
        return f"a newer change may put it back on the list, but the list is {got}"

@case("equal versions: the later name wins, in both orders")
def _():
    a, c = change("eggs", 4, "Ana", "bought"), change("eggs", 4, "Cem", "buy")
    if after([a, c]) != ["eggs"] or after([c, a]) != ["eggs"]:
        return f"Ana then Cem gives {after([a, c])}, Cem then Ana gives {after([c, a])}"

@case("version 10 is newer than version 9")
def _():
    if after([change("tea", 10, "Ana", "bought"), change("tea", 9, "Ana", "buy")]) != []:
        return "version 9 replaced version 10"

@case("all 720 orders of six changes, each delivered twice, give one list")
def _():
    six = [change("milk", 1, "Ana", "buy"), change("milk", 2, "Ben", "removed"), change("milk", 2, "Cem", "buy"),
           change("rice", 1, "Cem", "buy"), change("rice", 3, "Ana", "removed"), change("jam", 1, "Ben", "buy")]
    for order in permutations(six):
        got = after([*order, *order[::-1]])
        if got != ["jam", "milk"]:
            return f"order {[(c['item'], c['version'], c['by']) for c in order]} gives {got}"

@case("the list is sorted and a change is never modified")
def _():
    changes = [change(x, 1, "Ana", "buy") for x in ("tea", "apples", "milk")]
    before = [dict(c) for c in changes]
    got = after(changes)
    if got != ["apples", "milk", "tea"]:
        return f"got {got}"
    if changes != before:
        return "apply changed the message itself"

done()
''',
    solution={"flatlist.py": LIST_DOC + r'''

def rank(change):
    """Changes are compared by version first, and by name if the versions are equal."""
    return change["version"], change["by"]


def apply(book, change):
    """Keep the change with the highest rank. A removed item stays in the book as removed."""
    known = book.get(change["item"])
    if known is None or rank(change) > rank(known):
        book[change["item"]] = change


def to_buy(book):
    """The items with state "buy", in alphabetical order."""
    return sorted(item for item, change in book.items() if change["state"] == "buy")
'''},
    wrong=[
        ("forgets a removed item, so an old change brings it back", {"flatlist.py": r'''
def apply(book, change):
    known = book.get(change["item"])
    if known is None or (change["version"], change["by"]) > (known["version"], known["by"]):
        if change["state"] == "removed":
            book.pop(change["item"], None)
        else:
            book[change["item"]] = change


def to_buy(book):
    return sorted(item for item, change in book.items() if change["state"] == "buy")
'''}),
        ("ignores the name, so equal versions depend on the order of arrival", {"flatlist.py": r'''
def apply(book, change):
    known = book.get(change["item"])
    if known is None or change["version"] >= known["version"]:
        book[change["item"]] = change


def to_buy(book):
    return sorted(item for item, change in book.items() if change["state"] == "buy")
'''}),
    ],
    questions=[("p1", "BREAD_2 says that the bread was removed, and it arrives before BREAD_1. Why is it wrong to forget the bread completely?", "Without a trace of version 2, version 1 looks new",
                "The phone must remember *that* the bread was removed and in which version. Such a memory of something deleted is called a tombstone.",
                ["Without a trace of version 2, version 1 looks new", "The dictionary would be too small", "Cem might want the bread back"])],
    hints=[
        "Run `phones.py`. The three phones got the same changes. Where do their books differ, and which change arrived last on each?",
        "The order of arrival must not matter. So what may your decision depend on? Only on what is inside the two changes.",
        "Build one value from version and name that can be compared, for example a tuple. Python compares tuples from left to right.",
        "Store a change only if nothing is known about the item, or if the new one ranks higher. What does this do with a change that arrives twice?",
        "Treat \"removed\" as an ordinary state that is stored like the others. Only `to_buy` leaves it out.",
    ],
    notes="""
    The rule "keep the maximum" has three properties that solve the three problems: the order does not matter, the grouping does not matter, and repeating does not matter. The learner does not need the words, but should be able to say why a repeated change is harmless.

    The tie rule looks unfair, and it is. Its only job is that all phones decide in the same way. Ask what is lost: with equal versions one person's change disappears without a message. For a shopping list that is acceptable. For a shared essay it would not be.

    Also ask when a tombstone may be thrown away. Only when no older change can still be on its way, which is hard to know.
    """,
    dims=["requirements", "correctness"], prereqs=("E08-L03",),
    change_request="The flat wants a quantity: Ana adds 2 bottles and Ben adds 3 at the same time, and the list should say 5. Why does the highest version no longer give the right answer?",
)

TIMELINE = r'''
"""The incident, step by step, with a real database file.

A worker is one running program. A restart means a new connection and a new Worker:
everything that was only in memory is gone, everything that was committed is still there.
"""
import os
import tempfile

from store import count, open_store
from worker import Worker


class Stopped(Exception):
    """The worker's computer stops at this moment."""


A = {"id": "A", "session": "algebra-1", "minutes": 25}
B = {"id": "B", "session": "algebra-2", "minutes": 40}


class Queue:
    """Remembers which events were acknowledged. An acknowledgement can get lost."""

    def __init__(self):
        self.acknowledged = []
        self.lose_next = False

    def ack(self, event_id):
        if self.lose_next:
            self.lose_next = False
            raise Stopped("the worker stopped before its acknowledgement arrived")
        self.acknowledged.append(event_id)


def play(show=lambda text: None):
    """Return the final count after the four successful processing attempts."""
    path = os.path.join(tempfile.mkdtemp(), "study.db")
    queue = Queue()

    worker = Worker(open_store(path))
    queue.lose_next = True
    try:
        worker.process(A, queue.ack)
    except Stopped:
        worker.db.close()
    show(f"A delivered, committed, acknowledgement lost   count {count(open_store(path))}")

    worker = Worker(open_store(path))
    worker.process(A, queue.ack)
    show(f"worker restarted, A delivered again            count {count(open_store(path))}")
    worker.process(B, queue.ack)
    show(f"B delivered                                    count {count(open_store(path))}")
    worker.process(B, queue.ack)
    show(f"B replayed once                                count {count(open_store(path))}")
    return count(open_store(path))


if __name__ == "__main__":
    play(print)
'''

WORKER_DOC = r'''
"""Counts completed study sessions.

process(event, ack) handles one delivery. An event is a dict with "id", "session" and
"minutes". The queue may deliver an event more than once, also after a restart, and two
workers may get the same event at the same time.

  * Each event id raises the count exactly once.
  * ack(event["id"]) tells the queue to forget the event. It is called for repeated events
    too, but never before the effect is permanent.
  * The same id with a different session or different minutes is not a repetition. It raises
    Conflict, changes nothing, and is not acknowledged. A person has to look at it.

`db` comes from store.open_store. It is in autocommit mode: a transaction exists only
between BEGIN and COMMIT.
"""


class Conflict(Exception):
    pass
'''

WORKER_SOL = WORKER_DOC + r'''

class Worker:
    def __init__(self, db):
        self.db = db

    def process(self, event, ack):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            new = self.db.execute(
                "INSERT INTO receipt (event_id, session, minutes) VALUES (?, ?, ?) ON CONFLICT (event_id) DO NOTHING",
                (event["id"], event["session"], event["minutes"])).rowcount
            if new:
                self.db.execute("UPDATE counter SET value = value + 1 WHERE name = 'sessions'")
            else:
                known = self.db.execute("SELECT session, minutes FROM receipt WHERE event_id = ?", (event["id"],)).fetchone()
                if tuple(known) != (event["session"], event["minutes"]):
                    raise Conflict(f"event {event['id']} was {known}, now it is {event}")
            self.db.execute("COMMIT")
        except BaseException:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        ack(event["id"])          # only now is the effect permanent
'''

SCHEMA_V1 = r'''
CREATE TABLE IF NOT EXISTS counter (
    name  TEXT PRIMARY KEY,
    value INTEGER NOT NULL
);
INSERT OR IGNORE INTO counter VALUES ('sessions', 0);
'''

SCHEMA_SOL = SCHEMA_V1 + r'''
-- One line per event that was counted. The content is kept to recognise conflicts.
CREATE TABLE IF NOT EXISTS receipt (
    event_id TEXT PRIMARY KEY,
    session  TEXT NOT NULL,
    minutes  INTEGER NOT NULL
);
'''

WORKER_CHECK = r'''
import os, sqlite3, tempfile
store, worker_mod, timeline = use("store"), use("worker"), use("timeline")
Worker, Conflict = worker_mod.Worker, worker_mod.Conflict
A, B = timeline.A, timeline.B
folder = tempfile.mkdtemp()
made = [0]

class Killed(BaseException):
    """The process dies. No handler of the worker can continue after this."""

def new_file():
    made[0] += 1
    return os.path.join(folder, f"{made[0]}.db")

def total(path):
    db = store.open_store(path)
    try:
        return store.count(db)
    finally:
        db.close()

class Watched:
    """A connection that can run an action before its n-th statement."""
    def __init__(self, db, at=0, action=None):
        self.db, self.at, self.action, self.n = db, at, action, 0

    def _step(self):
        self.n += 1
        if self.n == self.at:
            self.action()

    def execute(self, sql, params=()):
        if not sql.strip().upper().startswith("ROLLBACK"):
            self._step()
        return self.db.execute(sql, params)

    def commit(self):
        self._step()
        self.db.commit()

    def __enter__(self):
        return self

    def __exit__(self, kind, *_rest):
        if kind is None:
            self.commit()
        else:
            self.db.rollback()
        return False

    def __getattr__(self, name):
        return getattr(self.db, name)

def deliver(path, event, acks=None):
    """A fresh worker process handles one delivery."""
    acks = [] if acks is None else acks
    db = store.open_store(path)
    try:
        Worker(db).process(event, acks.append)
    finally:
        db.close()
    return acks

def die():
    raise Killed()
'''

lab(
    id="E08-X03", slot="repair", title="The acknowledgement that never arrived", family="e08-durable-receipt-repair", skill="durable-deduplication", minutes=60,
    objective="Repair a counter so that repeated deliveries, restarts and parallel workers count every completed session exactly once.",
    ticket="""
    A learning app counts completed study sessions. Teachers see the number on a dashboard and use it for certificates. Since Tuesday some students have more sessions than exist. The queue that delivers the events may deliver one again when it has not received an acknowledgement. That is its documented behaviour and it will not change.

    `timeline.py` plays the incident. Event A is delivered and its effect is committed, but the acknowledgement is lost because the worker stops. The worker restarts and A is delivered again. Then B is delivered, and later B is replayed once. Two sessions were completed, so the count must be 2.

    Before you run it, write down the count you expect after each step, and the first step at which the number is wrong. Then make the smallest repair that lasts. You may change `worker.py` and `schema.sql`. Keep the rules at the top of `worker.py`. A log line that says "duplicate ignored" is not evidence. The stored count is.
    """,
    files={
        "schema.sql": SCHEMA_V1,
        "store.py": r'''
"""Opens the database file that all workers share."""
import sqlite3
from pathlib import Path


def open_store(path):
    """A new connection, as a freshly started worker would get. It does not wait for locks."""
    db = sqlite3.connect(path, isolation_level=None, timeout=0)
    db.execute("PRAGMA synchronous = OFF")       # faster tests; a real store would not do this
    db.executescript(Path(__file__).with_name("schema.sql").read_text())
    return db


def count(db):
    """The number on the dashboard."""
    return db.execute("SELECT value FROM counter WHERE name = 'sessions'").fetchone()[0]
''',
        "worker.py": WORKER_DOC + r'''

class Worker:
    def __init__(self, db):
        self.db = db

    def process(self, event, ack):
        self.db.execute("UPDATE counter SET value = value + 1 WHERE name = 'sessions'")
        ack(event["id"])
''',
        "timeline.py": TIMELINE,
    },
    editable=["worker.py", "schema.sql"],
    visible=HARNESS + WORKER_CHECK + r'''
@case("the incident ends with a count of 2")
def _():
    got = timeline.play()
    if got != 2:
        return f"the count is {got}"

@case("a repeated event is acknowledged too")
def _():
    path, acks = new_file(), []
    deliver(path, A, acks)
    deliver(path, A, acks)
    if acks != ["A", "A"]:
        return f"acknowledgements: {acks}. Without one, the queue sends A for ever"

done()
''',
    heldout=HARNESS + WORKER_CHECK + r'''
@case("the incident ends with a count of 2, twice in a row")
def _():
    got = timeline.play(), timeline.play()
    if got != (2, 2):
        return f"the counts are {got}"

@case("a stop before any statement: nothing is half done, and the next delivery counts once")
def _():
    # The first statement, then the second, and so on. This covers: before either write, between the writes, before the commit.
    for at in range(1, 30):
        path, acks = new_file(), []
        db = store.open_store(path)
        watched = Watched(db, at, die)
        try:
            Worker(watched).process(A, acks.append)
            reached = False
        except Killed:
            reached = True
        db.close()
        if not reached:
            return None if at > 1 else "process sent no statement at all"
        if acks:
            return f"stopped before statement {at}, but A was already acknowledged"
        if total(path) not in (0, 1):
            return f"stopped before statement {at}: the count is {total(path)}"
        deliver(path, A)
        if total(path) != 1:
            return f"stopped before statement {at}, then A was delivered again: the count is {total(path)}"
        deliver(path, B)
        if total(path) != 2:
            return f"stopped before statement {at}: a fresh event after the recovery gives {total(path)}"
    return "process needs 30 statements for one event"

@case("a stop after the commit and before the acknowledgement")
def _():
    path = new_file()
    db = store.open_store(path)
    try:
        Worker(db).process(A, lambda _id: die())
    except Killed:
        pass
    db.close()
    if total(path) != 1:
        return f"the acknowledgement was tried while the stored count was {total(path)}"
    for _i in range(3):
        deliver(path, A)
    if total(path) != 1:
        return f"after three more deliveries the count is {total(path)}"

@case("when the acknowledgement is sent, another program already sees the new count")
def _():
    path, seen = new_file(), []
    db = store.open_store(path)
    Worker(db).process(A, lambda _id: seen.append(total(path)))
    db.close()
    if seen != [1]:
        return f"at the moment of the acknowledgement other programs saw {seen}"

@case("a new worker process does not count an old event again")
def _():
    path = new_file()
    for event in (A, B, A, B, B, A):
        deliver(path, event)
    if total(path) != 2:
        return f"six deliveries of two events in six processes give {total(path)}"

@case("two workers claim the same event, at every possible moment")
def _():
    for at in range(1, 30):
        path, acks = new_file(), []
        other_failed = []
        def other():
            try:
                deliver(path, A, acks)
            except sqlite3.OperationalError:      # the file is locked, so this worker leaves the event in the queue
                other_failed.append(True)
        db = store.open_store(path)
        watched = Watched(db, at, other)
        try:
            Worker(watched).process(A, acks.append)
        except (sqlite3.OperationalError, sqlite3.IntegrityError):
            pass                                   # this worker lost the race and leaves the event in the queue
        db.close()
        if watched.n < at:
            return None
        if total(path) > 1:
            return f"the second worker came before statement {at}: the count is {total(path)}"
        deliver(path, A)
        if total(path) != 1:
            return f"the second worker came before statement {at}: after one more delivery the count is {total(path)}"

@case("the same id with other content is a conflict")
def _():
    path, acks = new_file(), []
    deliver(path, A, acks)
    for change in ({"session": "history-9"}, {"minutes": 26}):
        try:
            deliver(path, {**A, **change}, acks)
        except Conflict:
            continue
        return f"id A with {change} was accepted silently"
    if total(path) != 1 or acks != ["A"]:
        return f"after two conflicts the count is {total(path)} and the acknowledgements are {acks}"
    deliver(path, A, acks)
    deliver(path, B, acks)
    if total(path) != 2 or acks != ["A", "A", "B"]:
        return f"after a conflict the worker does not go on correctly: count {total(path)}, acknowledgements {acks}"

@case("a conflict leaves no lock behind")
def _():
    path = new_file()
    db = store.open_store(path)
    w = Worker(db)
    w.process(A, lambda _id: None)
    try:
        w.process({**A, "minutes": 1}, lambda _id: None)
    except Conflict:
        pass
    if db.in_transaction:
        return "a transaction is still open"
    deliver(path, B)
    w.process(B, lambda _id: None)
    if total(path) != 2:
        return f"the count is {total(path)}"

@case("two sessions with the same content and different ids are two sessions")
def _():
    path = new_file()
    deliver(path, A)
    deliver(path, {**A, "id": "C"})
    if total(path) != 2:
        return f"the count is {total(path)}"

done()
''',
    solution={"worker.py": WORKER_SOL, "schema.sql": SCHEMA_SOL},
    wrong=[
        ("remembers the ids in memory", {"worker.py": WORKER_DOC + r'''

class Worker:
    seen = {}

    def __init__(self, db):
        self.db = db
        self.seen = {}

    def process(self, event, ack):
        if event["id"] in self.seen:
            if self.seen[event["id"]] != event:
                raise Conflict(event["id"])
        else:
            self.db.execute("UPDATE counter SET value = value + 1 WHERE name = 'sessions'")
            self.seen[event["id"]] = dict(event)
        ack(event["id"])
'''}),
        ("acknowledges before the commit", {"schema.sql": SCHEMA_SOL, "worker.py": WORKER_SOL.replace('            self.db.execute("COMMIT")\n', '            ack(event["id"])\n            self.db.execute("COMMIT")\n').replace('        ack(event["id"])          # only now is the effect permanent\n', "")}),
        ("stores the receipt first, in its own transaction", {"schema.sql": SCHEMA_SOL, "worker.py": WORKER_SOL.replace('            if new:\n', '            self.db.execute("COMMIT")\n            self.db.execute("BEGIN IMMEDIATE")\n            if new:\n')}),
        ("ignores every repeated id without comparing the content", {"schema.sql": SCHEMA_SOL, "worker.py": WORKER_SOL.replace('                if tuple(known) != (event["session"], event["minutes"]):', "                if known is None:")}),
    ],
    questions=[
        ("p1", "What count does the starting code show at the end of the timeline?", "4", "Four deliveries were processed successfully, and each one adds 1. Two sessions were completed, so the right number is 2.", ["2", "3", "4"]),
        ("p2", "Which is the first moment at which the stored count is wrong?", "After A was delivered again: the count is 2 and one session is complete",
         "The lost acknowledgement alone does no harm: the count is 1 and one session is complete. The repetition is what the worker fails to recognise.",
         ["After the first delivery of A: the acknowledgement was lost", "After A was delivered again: the count is 2 and one session is complete", "After B was replayed: the count is 4"]),
    ],
    hints=[
        "Run `python3 timeline.py` and write the number of *completed sessions* next to each count. Where do the two columns separate?",
        "The worker needs a memory of the events it has counted. What happens to a memory in a Python variable when the worker restarts?",
        "Now there are two writes: the memory of the event and the count. Imagine a stop between them, in both orders. What is the result after the next delivery?",
        "Put both writes into one transaction. Let the database decide whether the id is new, with a primary key on the event id.",
        "Only a newly inserted receipt allows the increment. `rowcount` of the insert tells you whether it was new.",
        "Where does the acknowledgement go? Ask what the queue does if the worker stops just before it, and just after it.",
    ],
    notes="""
    The repair in one sentence: a unique receipt and the increment are stored in one transaction, only a new receipt authorises the increment, and the acknowledgement follows the commit.

    Go through the tempting alternatives. Memory works until the restart in the timeline. A receipt in an earlier transaction loses the session if the worker stops between the two: the receipt says "done" and the count was never raised. Acknowledging before the commit loses it as well. `SELECT` first and then `INSERT` is safe only inside `BEGIN IMMEDIATE` or together with the primary key, because two workers can both see "not there".

    A lost race is not an error: the worker that finds the file locked leaves the event in the queue. Valid variants store a hash of the content, compute the count as `COUNT(*)` of receipts and drop the counter update, or catch IntegrityError. Counting receipts is a very good answer, if `store.count` still shows the right number, for example through a trigger.

    Transfer question: the effect is now an email. Why does the same reasoning no longer prove anything? The email is outside the transaction. That leads to the last lab.
    """,
    dims=["correctness", "reliability", "testing"], prereqs=("E08-L02",),
    failure_injection="The worker is stopped before every statement and between commit and acknowledgement. A second worker processes the same event at every moment.",
    recovery="Rebuild the count from distinct event ids in the queue's archive. The number of deliveries cannot be used.",
    change_request="Teachers now upload sessions by hand. Two rows with the same content and different ids may be one session or two. Define the identity rule in words before you change any code.",
)

LEASE_DOC = r'''
"""Two computers can run the theatre's lights. Only one may be in charge at a time.

LeaseDesk(clock) gives out the right to be in charge for a limited time, a lease.

  acquire(who, seconds)         Return a token, or None if somebody holds a valid lease,
                                also if it is the same computer. A lease given at time t for
                                s seconds is valid while the time is below t + s. Every
                                token is a whole number, higher than all earlier ones.
  renew(who, token, seconds)    If this is the valid lease of `who`, it is now valid for
                                `seconds` from now with the same token: True. Else False,
                                and nothing changes.
  release(who, token)           If this is the valid lease of `who`, it ends now: True.
                                Else False, and nothing changes.

LightBoard() is the board itself. It has no clock and does not know the desk.

  show(token, scene)            Refuse (False) if it has already accepted a higher token.
                                Otherwise show the scene and return True.
  scene                         The scene that is shown now. At first it is "dark".
"""
'''

LEASE_MUTANTS = r'''
def make(fault=None):
    """Separately written desk and board, with one fault switched on."""
    class Desk:
        def __init__(self, clock):
            self._clock, self._last, self._lease = clock, 0, None

        def _valid(self):
            if self._lease is None:
                return False
            if fault == "never lets a lease run out":
                return True
            if fault == "keeps a lease one moment too long":
                return self._clock.now <= self._lease["end"]
            return self._clock.now < self._lease["end"]

        def _mine(self, who, token):
            if fault == "lets an old token renew or release the new lease of the same computer":
                return self._valid() and self._lease["who"] == who
            if fault == "lets anybody renew or release":
                return self._valid()
            return self._valid() and self._lease["who"] == who and self._lease["token"] == token

        def acquire(self, who, seconds):
            if self._valid() and fault != "gives two computers a lease at the same time":
                return None
            if not (fault == "gives the same token again after a lease ran out" and self._lease):
                self._last += 1
            self._lease = {"who": who, "token": self._last, "end": self._clock.now + seconds}
            return self._last

        def renew(self, who, token, seconds):
            if fault == "renews a lease that has run out":
                ok = self._lease is not None and self._lease["who"] == who and self._lease["token"] == token
            else:
                ok = self._mine(who, token)
            if ok and fault != "says True to a renewal and does nothing":
                self._lease["end"] = self._clock.now + seconds
            return ok

        def release(self, who, token):
            if not self._mine(who, token):
                return False
            self._lease = None
            if fault == "starts counting tokens again after a release":
                self._last = 0
            return True

    class Board:
        def __init__(self):
            self.scene, self._highest = "dark", 0

        def show(self, token, scene):
            if fault == "accepts an old token on the board":
                self.scene = scene
                return True
            if token < self._highest or (fault == "refuses the second scene of the same token" and token == self._highest):
                if fault == "refuses an old token but shows its scene":
                    self.scene = scene
                return False
            self._highest, self.scene = token, scene
            return True
    return Desk, Board

def verdict(run, pair):
    try:
        run(*pair)
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None
'''

lab(
    id="E08-X04", slot="testdesign", title="The light computer that came back from its nap", family="e08-lease-fencing-tests", skill="version-ordering", minutes=45,
    objective="Write tests with a manual clock which prove that an expired leader cannot renew, release or overwrite the work of its successor.",
    ticket="""
    A theatre has two computers for the stage lights. One is in charge, the other waits. Last month the first computer froze for 40 seconds. The second took over and set the stage to blue for the storm. Then the first one woke up, believed that it was still in charge, and switched to "sunny". The audience laughed at the wrong moment.

    The new design has a desk that gives out time-limited leases with rising numbers, and a light board that refuses old numbers. The contract is at the top of `lease.py`. The theatre wants tests before the premiere. Write `run(Desk, Board)` in `test_lease.py`. It receives the two classes and raises `AssertionError` if either breaks its contract. Time comes from a clock that you set by hand. Use only the public methods.
    """,
    files={
        "lease.py": LEASE_DOC + r'''

class LeaseDesk:
    def __init__(self, clock):
        self.clock = clock
        self.last_token = 0
        self.holder = None          # (who, token) of the latest lease
        self.valid_until = 0

    def _holds(self, who, token):
        return self.holder == (who, token) and self.clock.now < self.valid_until

    def acquire(self, who, seconds):
        if self.holder and self.clock.now < self.valid_until:
            return None
        self.last_token += 1
        self.holder = (who, self.last_token)
        self.valid_until = self.clock.now + seconds
        return self.last_token

    def renew(self, who, token, seconds):
        if not self._holds(who, token):
            return False
        self.valid_until = self.clock.now + seconds
        return True

    def release(self, who, token):
        if not self._holds(who, token):
            return False
        self.holder = None
        return True


class LightBoard:
    def __init__(self):
        self.scene = "dark"
        self.highest = 0

    def show(self, token, scene):
        if token < self.highest:
            return False
        self.highest = token
        self.scene = scene
        return True
''',
        "test_lease.py": r'''
"""Tests for the theatre's lights. `run` receives the two classes."""


class Clock:
    now = 0


def run(Desk, Board):
    clock = Clock()
    desk, board = Desk(clock), Board()
    token = desk.acquire("left", 10)
    assert token is not None, "a free desk must give a lease"
    assert board.show(token, "blue") is True
    assert board.scene == "blue"


if __name__ == "__main__":
    from lease import LeaseDesk, LightBoard
    run(LeaseDesk, LightBoard)
    print("the current version passes")
''',
    },
    editable=["test_lease.py"],
    visible=HARNESS + LEASE_MUTANTS + r'''
tests, lease = use("test_lease"), use("lease")

@case("your tests accept the current version")
def _():
    why = verdict(tests.run, (lease.LeaseDesk, lease.LightBoard))
    if why:
        return f"a correct version was rejected with {why}"

@case("your tests catch a board that accepts an old token")
def _():
    if verdict(tests.run, make("accepts an old token on the board")) is None:
        return "the tests passed, so last month's accident could happen again"

done()
''',
    heldout=HARNESS + LEASE_MUTANTS + r'''
tests, lease = use("test_lease"), use("lease")

@case("accepts the current version")
def _():
    why = verdict(tests.run, (lease.LeaseDesk, lease.LightBoard))
    if why:
        return why

@case("accepts another correct version")
def _():
    why = verdict(tests.run, make())
    if why:
        return f"rejected with {why}"

@case("accepts a correct version whose tokens are 100 apart")
def _():
    Desk, Board = make()
    class Wide(Desk):
        def acquire(self, who, seconds):
            token = super().acquire(who, seconds)
            return token and token * 100
        def renew(self, who, token, seconds):
            return super().renew(who, token / 100, seconds)
        def release(self, who, token):
            return super().release(who, token / 100)
    why = verdict(tests.run, (Wide, Board))
    if why:
        return f"rejected with {why}"

for fault in ("gives two computers a lease at the same time", "never lets a lease run out", "keeps a lease one moment too long",
              "gives the same token again after a lease ran out", "starts counting tokens again after a release",
              "renews a lease that has run out", "says True to a renewal and does nothing", "lets anybody renew or release",
              "lets an old token renew or release the new lease of the same computer", "accepts an old token on the board",
              "refuses an old token but shows its scene", "refuses the second scene of the same token"):
    @case(f"rejects a version that {fault}")
    def _():
        if verdict(tests.run, make(fault)) is None:
            return "every test passed on this broken version"

done()
''',
    solution={"test_lease.py": r'''
"""Tests for the theatre's lights. `run` receives the two classes."""


class Clock:
    def __init__(self):
        self.now = 0


def one_holder_at_a_time(Desk, Board):
    clock = Clock()
    desk = Desk(clock)
    first = desk.acquire("left", 10)
    assert first is not None
    assert desk.acquire("right", 10) is None, "the lease of left is still valid"
    assert desk.acquire("left", 10) is None, "also not for left itself"
    clock.now = 9.9
    assert desk.acquire("right", 10) is None
    clock.now = 10
    second = desk.acquire("right", 10)
    assert second is not None, "at 10 the lease of left has run out"
    assert second > first, "a later lease needs a higher token"


def the_expired_holder_has_no_power(Desk, Board):
    clock = Clock()
    desk = Desk(clock)
    old = desk.acquire("left", 10)
    clock.now = 10
    assert desk.renew("left", old, 10) is False, "a lease that has run out cannot be renewed"
    new = desk.acquire("right", 10)
    assert desk.renew("left", old, 50) is False
    assert desk.release("left", old) is False
    assert desk.release("left", new) is False, "left does not own this token"
    assert desk.acquire("left", 10) is None, "right must still be in charge"


def an_old_token_of_the_same_computer(Desk, Board):
    clock = Clock()
    desk = Desk(clock)
    old = desk.acquire("left", 10)
    clock.now = 10
    new = desk.acquire("left", 10)
    assert desk.release("left", old) is False, "the token belongs to the earlier lease"
    assert desk.renew("left", old, 99) is False
    assert desk.renew("left", new, 10) is True


def renewal_extends_from_now(Desk, Board):
    clock = Clock()
    desk = Desk(clock)
    token = desk.acquire("left", 10)
    clock.now = 6
    assert desk.renew("left", token, 10) is True
    clock.now = 15
    assert desk.acquire("right", 5) is None, "renewed at 6 for 10, so valid until 16"
    clock.now = 16
    assert desk.acquire("right", 5) is not None


def release_frees_the_desk(Desk, Board):
    desk = Desk(Clock())
    first = desk.acquire("left", 10)
    assert desk.release("left", first) is True
    second = desk.acquire("right", 10)
    assert second is not None and second > first, "tokens keep rising after a release"


def the_board_refuses_the_past(Desk, Board):
    clock = Clock()
    desk, board = Desk(clock), Board()
    assert board.scene == "dark"
    old = desk.acquire("left", 10)
    assert board.show(old, "sunny") is True
    assert board.show(old, "cloudy") is True, "one holder may show many scenes"
    clock.now = 40
    new = desk.acquire("right", 10)
    assert board.show(new, "blue") is True
    assert board.show(old, "sunny") is False, "left woke up too late"
    assert board.scene == "blue", "a refused scene must not be shown"


def run(Desk, Board):
    for test in (one_holder_at_a_time, the_expired_holder_has_no_power, an_old_token_of_the_same_computer,
                 renewal_extends_from_now, release_frees_the_desk, the_board_refuses_the_past):
        test(Desk, Board)


if __name__ == "__main__":
    from lease import LeaseDesk, LightBoard
    run(LeaseDesk, LightBoard)
    print("the current version passes")
'''},
    wrong=[
        ("replays last month's accident and nothing else", {"test_lease.py": r'''
class Clock:
    now = 0


def run(Desk, Board):
    clock = Clock()
    desk, board = Desk(clock), Board()
    old = desk.acquire("left", 10)
    assert board.show(old, "sunny")
    clock.now = 40
    new = desk.acquire("right", 10)
    assert new > old
    assert board.show(new, "blue")
    assert not board.show(old, "sunny")
    assert board.scene == "blue"
'''}),
        ("expects the tokens 1, 2, 3", {"test_lease.py": r'''
class Clock:
    def __init__(self):
        self.now = 0


def run(Desk, Board):
    clock = Clock()
    desk, board = Desk(clock), Board()
    assert desk.acquire("left", 10) == 1
    assert desk.acquire("right", 10) is None
    clock.now = 10
    assert desk.renew("left", 1, 10) is False
    assert desk.acquire("right", 10) == 2
    assert desk.release("left", 1) is False
    assert board.show(2, "blue") and board.show(2, "red")
    assert not board.show(1, "sunny") and board.scene == "red"
'''}),
    ],
    hints=[
        "Go through the contract and give every sentence a test. *Below t + s* asks for two moments: just before, and exactly at t + s.",
        "Write a test for the computer that wakes up. What can it try? Renew, release, acquire and show. What should each one return?",
        "After a refused renew or release, check that the other computer is still in charge. Returning False is only half of the promise.",
        "The same computer can hold an old and a new lease one after the other. Its name is then right and its token is wrong.",
        "The contract says that tokens rise. It does not say by how much. Compare tokens with `>` and not with fixed numbers.",
    ],
    notes="""
    The lab separates two mechanisms. The lease limits how long a mistake can last, and depends on clocks. The token makes a late write harmless, and needs no clock at all. The accident is prevented by the board, not by the desk: the frozen computer cannot check its own lease while it is frozen.

    Good suites follow stories with several steps. The mutant with an old token of the same computer is the most missed one. Tests that expect tokens 1, 2, 3 reject a correct version with larger steps, which the contract allows.

    An excellent extension: ask what happens if the new holder has a lease but has not used the board yet. The board then still accepts the old token. That is correct by the contract, and worth a discussion with the theatre.
    """,
    dims=["testing", "requirements", "reliability"], prereqs=("E08-L03",),
    failure_injection="Twelve versions of desk or board, each with one realistic fault.",
    change_request="The desk itself must survive a restart. Which of its values have to be on disk before `acquire` returns, and what goes wrong if one is missing?",
)

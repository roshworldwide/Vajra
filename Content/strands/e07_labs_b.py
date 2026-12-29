"""E07 lab X05: an incremental sync client against an unreliable service."""
from authoring import lab
from strands.e05_harness import HARNESS

MUSEUM = r'''
"""The museum's catalogue service, in this process, with everything that can go wrong.

Every change gets the next number: 1, 2, 3 ... Several copies of the catalogue answer
requests. A copy can be behind. "As-Of: 40" means: this copy knows changes 1 to 40.

`plan` has one word per request, in order. After the last word everything is "ok".
    ok        answered at once by an up-to-date copy
    silent    no answer, the caller waits until its timeout
    error     status 503
    cut       the connection breaks after some complete lines of the body
    old:N     answered by a copy that is N changes behind
"""
import json


class NoAnswer(Exception):
    pass


class Reply:
    def __init__(self, status, headers=None, body=b""):
        self.status, self.headers, self.body = status, headers or {}, body


class Museum:
    def __init__(self, clock, plan=()):
        self.clock = clock
        self.plan = list(plan)
        self.changes = []            # (object id, title), title None means deleted
        self.requests = []           # (time, what was asked)
        self.before_answer = None    # tests can let the museum work between two requests

    def edit(self, object_id, title):
        """Create, rename or (with None) delete an object. Returns the change number."""
        self.changes.append((object_id, title))
        return len(self.changes)

    def newest(self, as_of):
        """object id -> (change number, title), as a copy at `as_of` knows it."""
        return {obj: (number, title) for number, (obj, title) in enumerate(self.changes[:as_of], 1)}

    def get_changes(self, after, limit, timeout):
        """The objects whose newest change is later than `after`, earliest change first.

        At most `limit` objects, one JSON line each: {"id", "seq", "title"}. The header
        More is "yes" if this copy has further ones.
        """
        def answer(as_of):
            rows = sorted((n, obj, title) for obj, (n, title) in self.newest(as_of).items() if n > after)
            lines = [json.dumps({"id": o, "seq": n, "title": t}) + "\n" for n, o, t in rows[:limit]]
            return 200, lines, {"More": "yes" if len(rows) > limit else "no"}
        return self._request(f"changes after {after}", timeout, answer)

    def get_object(self, object_id, timeout):
        """One JSON line for this object, or status 404 if the copy does not know it."""
        def answer(as_of):
            if object_id not in self.newest(as_of):
                return 404, [], {}
            number, title = self.newest(as_of)[object_id]
            return 200, [json.dumps({"id": object_id, "seq": number, "title": title}) + "\n"], {}
        return self._request(f"object {object_id}", timeout, answer)

    def _request(self, what, timeout, answer):
        self.requests.append((self.clock.now, what))
        if self.before_answer:
            self.before_answer(self)
        event = self.plan.pop(0) if self.plan else "ok"
        if event == "silent":
            self.clock.sleep(timeout)
            raise NoAnswer(what)
        if event == "error":
            return Reply(503)
        behind = int(event[4:]) if event.startswith("old:") else 0
        as_of = max(0, len(self.changes) - behind)
        status, lines, headers = answer(as_of)
        body = "".join(lines).encode()
        headers |= {"Content-Length": str(len(body)), "As-Of": str(as_of)}
        if event == "cut":
            body = "".join(lines[: len(lines) // 2]).encode()
        return Reply(status, headers, body)
'''

CATALOGUE = r'''
"""The tablet's own copy of the catalogue."""
import sqlite3


def open_catalogue(path=":memory:"):
    """Autocommit mode: a transaction exists only between BEGIN and COMMIT."""
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("""CREATE TABLE IF NOT EXISTS object (
        id INTEGER PRIMARY KEY, seq INTEGER NOT NULL, title TEXT)     -- title NULL: deleted""")
    db.execute("""CREATE TABLE IF NOT EXISTS news (
        line INTEGER PRIMARY KEY, object_id INTEGER NOT NULL, seq INTEGER NOT NULL)""")
    db.execute("CREATE TABLE IF NOT EXISTS progress (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
    db.execute("INSERT OR IGNORE INTO progress VALUES ('cursor', 0), ('seen', 0)")
    return db


def visible(db):
    """What the visitor sees: object id -> title."""
    return dict(db.execute("SELECT id, title FROM object WHERE title IS NOT NULL"))
'''

SYNC_DOC = r'''
"""Keeps the tablet's catalogue up to date over a poor connection.

Stored in `progress`:
    cursor   every object whose newest change has this number or a lower one is in our
             catalogue, up to date
    seen     the highest As-Of of any usable answer so far

sync(db, museum, clock, budget) returns True when complete, False when time ran out.
  1. It asks for the changes after `cursor`, PAGE objects at a time.
  2. A change is applied only if its number is higher than the stored one for that object.
     Each applied change adds exactly one line to `news`. A deleted object stays in the
     table with title NULL.
  3. One page, its news, `cursor` and `seen` are stored together or not at all.
  4. An answer is usable only if its status is 200, the body has as many bytes as
     Content-Length says, and As-Of is not lower than `seen`. After an unusable answer or
     no answer it pauses PAUSE seconds and asks again.
  5. It returns True only after a usable answer with "More: no".
  6. One request waits at most WAIT seconds. Everything together takes at most `budget`
     seconds. A pause that does not fit is not started. What was stored stays stored.

refresh(db, museum, clock, object_id) is called when a visitor opens one object.
  7. It sends one request, waits at most WAIT seconds, and follows rules 2 and 4 without
     asking again. It returns the title that is then stored, or None. It never claims in
     `cursor` that other changes have arrived.
"""
'''

SYNC_V1 = SYNC_DOC + r'''
import json

PAGE, WAIT, PAUSE = 3, 2, 1


def store(db, line):
    change = json.loads(line)
    db.execute("INSERT OR REPLACE INTO object VALUES (?, ?, ?)", (change["id"], change["seq"], change["title"]))
    db.execute("INSERT INTO news (object_id, seq) VALUES (?, ?)", (change["id"], change["seq"]))
    db.execute("UPDATE progress SET value = ? WHERE name = 'cursor'", (change["seq"],))


def sync(db, museum, clock, budget):
    while True:
        after = db.execute("SELECT value FROM progress WHERE name = 'cursor'").fetchone()[0]
        reply = museum.get_changes(after, PAGE, WAIT)
        for line in reply.body.splitlines():
            store(db, line)
        if reply.headers["More"] == "no":
            return True


def refresh(db, museum, clock, object_id):
    store(db, museum.get_object(object_id, WAIT).body)
    return db.execute("SELECT title FROM object WHERE id = ?", (object_id,)).fetchone()[0]
'''

SYNC_SOL = SYNC_DOC + r'''
import json

from museum import NoAnswer

PAGE, WAIT, PAUSE = 3, 2, 1


def progress(db, name):
    return db.execute("SELECT value FROM progress WHERE name = ?", (name,)).fetchone()[0]


def usable(db, reply):
    """Complete, successful, and not from a copy that knows less than we have already seen."""
    return (reply is not None and reply.status == 200
            and len(reply.body) == int(reply.headers["Content-Length"])
            and int(reply.headers["As-Of"]) >= progress(db, "seen"))


def ask(request):
    try:
        return request()
    except NoAnswer:
        return None


def store(db, reply, move_cursor):
    """Everything this answer proves becomes true in one step."""
    changes = [json.loads(line) for line in reply.body.splitlines()]
    db.execute("BEGIN IMMEDIATE")
    try:
        for change in changes:
            row = db.execute("SELECT seq FROM object WHERE id = ?", (change["id"],)).fetchone()
            if row is None or row[0] < change["seq"]:
                db.execute("INSERT OR REPLACE INTO object VALUES (?, ?, ?)", (change["id"], change["seq"], change["title"]))
                db.execute("INSERT INTO news (object_id, seq) VALUES (?, ?)", (change["id"], change["seq"]))
        if move_cursor and changes:
            db.execute("UPDATE progress SET value = ? WHERE name = 'cursor'", (changes[-1]["seq"],))
        db.execute("UPDATE progress SET value = max(value, ?) WHERE name = 'seen'", (int(reply.headers["As-Of"]),))
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise


def sync(db, museum, clock, budget):
    deadline = clock.now + budget
    while clock.now < deadline:
        after = progress(db, "cursor")
        wait = min(WAIT, deadline - clock.now)
        reply = ask(lambda: museum.get_changes(after, PAGE, wait))
        if usable(db, reply):
            store(db, reply, move_cursor=True)
            if reply.headers["More"] == "no":
                return True
            continue
        if clock.now + PAUSE >= deadline:
            break
        clock.sleep(PAUSE)
    return False


def refresh(db, museum, clock, object_id):
    reply = ask(lambda: museum.get_object(object_id, WAIT))
    if usable(db, reply):
        store(db, reply, move_cursor=False)
    row = db.execute("SELECT title FROM object WHERE id = ?", (object_id,)).fetchone()
    return row[0] if row else None
'''

CLOCK = r'''
"""Time that moves only when the program waits."""


class Clock:
    def __init__(self):
        self.now = 0.0

    def sleep(self, seconds):
        if seconds < 0:
            raise ValueError("cannot sleep a negative time")
        self.now += seconds
'''

SYNC_CHECK = r'''
import os, random, sqlite3, tempfile
clock_mod, museum_mod, cat, sync = use("clock"), use("museum"), use("catalogue"), use("sync")

def world(plan=(), titles=(), path=":memory:"):
    c = clock_mod.Clock()
    m = museum_mod.Museum(c, plan)
    for i, t in enumerate(titles, 1):
        m.edit(i, t)
    return c, m, cat.open_catalogue(path)

def truth(m, as_of=None):
    n = len(m.changes) if as_of is None else as_of
    return {o: t for o, (k, t) in m.newest(n).items() if t is not None}

def progress(db):
    return dict(db.execute("SELECT name, value FROM progress"))

def broken_promise(db, m):
    """What must hold at every moment, also after a crash."""
    p = progress(db)
    have = dict(db.execute("SELECT id, seq FROM object"))
    for obj, (number, title) in m.newest(len(m.changes)).items():
        if number <= p["cursor"] and have.get(obj, 0) < number:
            return f"cursor says {p['cursor']}, but change {number} of object {obj} is missing"
    lines = db.execute("SELECT object_id, seq FROM news ORDER BY line").fetchall()
    if len(set(lines)) != len(lines):
        return f"a change is announced twice: {lines}"
    last = {}
    for obj, seq in lines:
        if seq <= last.get(obj, 0):
            return f"news about object {obj} goes back in time: {lines}"
        last[obj] = seq
    if last != have:
        return f"stored objects {have} and announced objects {last} differ"
'''

lab(
    id="E07-X05", slot="unassisted", title="The catalogue that is almost up to date", family="e07-cursor-sync", skill="changing-data-reads", minutes=110,
    objective="Build a sync client that pages through changing data, rejects short and outdated answers, survives a crash at any moment, and says “complete” only when it is true.",
    ticket="""
    Visitors of a museum borrow tablets with the catalogue on them. The tablets update over the building's weak wireless network. Three faults were seen this month. A statue that was moved to storage came back on some tablets after a restart. The "new" list showed the same painting four times. And a tablet reported "up to date" while a third of the catalogue was missing.

    The service is described in `museum.py`. Its answers come from several copies, and some copies are behind. A broken connection can end the body after a complete line, so the rest still looks like valid data. Write `sync` and `refresh` in `sync.py` according to the seven rules at the top of the file. The tablet can be switched off at any moment. The museum keeps editing while the tablets are reading. You may only change `sync.py`.
    """,
    files={"clock.py": CLOCK, "museum.py": MUSEUM, "catalogue.py": CATALOGUE, "sync.py": SYNC_V1, "demo.py": r'''
"""A tablet that has the first change and now asks a copy that is far behind."""
from catalogue import open_catalogue, visible
from clock import Clock
from museum import Museum
from sync import sync

clock = Clock()
museum = Museum(clock, ["ok", "old:9", "ok"])
tablet = open_catalogue()
museum.edit(1, "Bronze horse")
print("complete:", sync(tablet, museum, clock, budget=10), visible(tablet))
for number in range(2, 9):
    museum.edit(number, f"Painting {number}")
museum.edit(1, None)
print("complete:", sync(tablet, museum, clock, budget=10), visible(tablet))
print("requests:", museum.requests)
'''},
    editable=["sync.py"],
    visible=HARNESS + SYNC_CHECK + r'''
@case("eight objects arrive in pages of three")
def _():
    c, m, db = world(titles=[f"P{i}" for i in range(8)])
    if sync.sync(db, m, c, 10) is not True or cat.visible(db) != truth(m):
        return f"the tablet shows {cat.visible(db)}"
    if len(m.requests) != 3:
        return f"{len(m.requests)} requests were sent, expected 3"

@case("a missing answer and a server error are followed by another attempt")
def _():
    c, m, db = world(["silent", "error"], ["P1"])
    if sync.sync(db, m, c, 10) is not True or cat.visible(db) != {1: "P1"}:
        return f"the tablet shows {cat.visible(db)}"

@case("a body that was cut is not stored as a complete page")
def _():
    c, m, db = world(["cut"], ["P1", "P2"])
    if sync.sync(db, m, c, 10) is not True or cat.visible(db) != truth(m):
        return f"the tablet shows {cat.visible(db)}, the museum has {truth(m)}"

@case("a deleted object disappears from the tablet")
def _():
    c, m, db = world(titles=["P1", "P2"])
    sync.sync(db, m, c, 10)
    m.edit(1, None)
    sync.sync(db, m, c, 10)
    if cat.visible(db) != {2: "P2"}:
        return f"the tablet shows {cat.visible(db)}"

done()
''',
    heldout=HARNESS + SYNC_CHECK + r'''
@case("an old copy cannot make the tablet believe that it is complete")
def _():
    c, m, db = world(titles=["P1"])
    sync.sync(db, m, c, 10)
    for i in range(2, 8):
        m.edit(i, f"P{i}")
    # The first page tells the tablet that change 7 exists. Then a copy that is behind answers.
    m.plan = ["ok", "old:5", "ok"]
    got = sync.sync(db, m, c, 10)
    if got is not True or cat.visible(db) != truth(m):
        return f"sync returned {got}, the tablet shows {cat.visible(db)}, the museum has {truth(m)}"
    return broken_promise(db, m)

@case("what the tablet has seen is remembered after a restart")
def _():
    path = os.path.join(tempfile.mkdtemp(), "t.db")
    c, m, db = world(titles=["P1", "P2", "P3"], path=path)
    sync.sync(db, m, c, 10)
    db.close()
    m.edit(4, "P4")
    m.plan = ["ok"]
    db = cat.open_catalogue(path)
    sync.refresh(db, m, c, 4)
    db.close()
    m.edit(1, None)
    m.plan = ["old:3", "old:4", "ok"]
    db = cat.open_catalogue(path)
    n = len(m.requests)
    got = sync.sync(db, m, c, 10)
    if got is not True or cat.visible(db) != truth(m):
        return f"sync returned {got}, the tablet shows {cat.visible(db)}"
    if len(m.requests) - n != 3:
        return f"{len(m.requests) - n} requests were sent, but only the third answer was usable"

@case("opening one object does not hide the others")
def _():
    c, m, db = world(titles=["P1", "P2", "P3", "P4", "P5"])
    if sync.refresh(db, m, c, 5) != "P5":
        return "refresh did not return the title"
    if progress(db)["cursor"] != 0:
        return f"cursor is {progress(db)['cursor']} after one object, so changes 1 to 4 would never be asked for"
    sync.sync(db, m, c, 10)
    return broken_promise(db, m) or (None if cat.visible(db) == truth(m) else f"the tablet shows {cat.visible(db)}")

@case("an old answer cannot bring a deleted object back")
def _():
    c, m, db = world(titles=["Horse", "Lamp"])
    sync.sync(db, m, c, 10)
    m.edit(1, None)
    sync.sync(db, m, c, 10)
    m.plan = ["old:1", "silent", "error", "cut"]
    got = [sync.refresh(db, m, c, 1) for _i in range(4)]
    if got != [None] * 4 or cat.visible(db) != {2: "Lamp"}:
        return f"refresh returned {got}, the tablet shows {cat.visible(db)}"
    if sync.refresh(db, m, c, 99) is not None:
        return "an unknown object must give None"
    return broken_promise(db, m)

@case("the museum edits between two pages")
def _():
    c, m, db = world(titles=[f"P{i}" for i in range(1, 9)])
    todo = [lambda: None, lambda: (m.edit(1, "P1 new"), m.edit(8, None)), lambda: m.edit(5, "P5 new"), lambda: m.edit(20, "late")]
    m.before_answer = lambda _m: todo.pop(0)() if todo else None
    got = sync.sync(db, m, c, 10)
    if got is not True or cat.visible(db) != truth(m):
        return f"sync returned {got}, the tablet shows {cat.visible(db)}, the museum has {truth(m)}"
    return broken_promise(db, m)

@case("time is bounded and progress is kept")
def _():
    c, m, db = world(["ok"] + ["silent"] * 50, [f"P{i}" for i in range(9)])
    c.now = 700.0
    got = sync.sync(db, m, c, 5.5)
    if got is not False:
        return f"nothing but silence after the first page, but sync returned {got}"
    if c.now > 705.5 + 1e-9:
        return f"it took {c.now - 700:.2f} seconds, the budget was 5.5"
    if progress(db)["cursor"] != 3 or len(cat.visible(db)) != 3:
        return f"the first page was not kept: {progress(db)}"
    if [round(t - 700, 3) for t, w in m.requests] != [0, 0, 3]:
        return f"requests were sent at {[round(t - 700, 3) for t, w in m.requests]}, expected [0, 0, 3]"
    m.plan = []
    n = len(m.requests)
    if sync.sync(db, m, c, 5) is not True or cat.visible(db) != truth(m) or len(m.requests) - n != 2:
        return "the next sync did not continue after the first page"

@case("an empty museum is complete at once")
def _():
    c, m, db = world()
    if sync.sync(db, m, c, 5) is not True or m.requests != [(0.0, "changes after 0")]:
        return f"requests {m.requests}"

@case("switched off at any moment: no gap, no double news, and the next sync finishes")
def _():
    folder = tempfile.mkdtemp()
    def attempt(stop_at):
        where = f"stopped at moment {stop_at}" if stop_at > 0 else "without any stop"
        path = os.path.join(folder, f"{stop_at}.db")
        c, m, db = world(titles=["P1", "P2", "P3", "P4", "P5"], path=path)
        sync.refresh(db, m, c, 4)
        m.edit(2, None)
        count = [0]
        def tick():
            count[0] += 1
            return 1 if count[0] == stop_at else 0
        db.set_progress_handler(tick, 4)
        try:
            sync.sync(db, m, c, 10)
        except sqlite3.Error:
            pass
        db.set_progress_handler(None, 0)
        db.close()
        db = cat.open_catalogue(path)
        why = broken_promise(db, m)
        if why:
            return count[0], f"{where}: {why}"
        if sync.sync(db, m, c, 10) is not True or cat.visible(db) != truth(m):
            return count[0], f"{where}: the next sync ends with {cat.visible(db)}"
        why = broken_promise(db, m)
        return count[0], why and f"{where}, after the next sync: {why}"
    total, why = attempt(-1)
    for stop_at in range(1, total + 1):
        why = why or attempt(stop_at)[1]
    return why

@case("300 random months")
def _():
    for month in range(300):
        rng = random.Random(7500 + month)
        c, m, db = world()
        def edits(_m=None):
            for _i in range(rng.choice([0, 0, 1, 2])):
                m.edit(rng.randint(1, 7), rng.choice([None, "a", "b", "c"]))
        for _i in range(rng.randint(0, 10)):
            m.edit(rng.randint(1, 7), rng.choice([None, "a", "b", "c", "d"]))
        m.before_answer = edits
        for _i in range(6):
            m.plan = [rng.choice(["ok", "ok", "silent", "error", "cut", f"old:{rng.randint(1, 6)}"]) for _j in range(rng.randint(0, 5))]
            begin, budget = c.now, rng.choice([2, 5, 12])
            if rng.random() < 0.3:
                sync.refresh(db, m, c, rng.randint(1, 7))
            else:
                got = sync.sync(db, m, c, budget)
                if c.now - begin > budget + 1e-9:
                    return f"month {month}: a sync took {c.now - begin} of {budget} seconds"
                p = progress(db)
                if got and cat.visible(db) != truth(m, p["seen"]):
                    return f"month {month}: complete, but the tablet shows {cat.visible(db)} instead of {truth(m, p['seen'])}"
            why = broken_promise(db, m)
            if why:
                return f"month {month}: {why}"
        m.before_answer, m.plan = None, []
        if sync.sync(db, m, c, 60) is not True or cat.visible(db) != truth(m):
            return f"month {month}: the final sync shows {cat.visible(db)}, expected {truth(m)}"

done()
''',
    solution={"sync.py": SYNC_SOL},
    wrong=[
        ("does not compare As-Of, so an old copy ends the sync early", {"sync.py": SYNC_SOL.replace('            and len(reply.body) == int(reply.headers["Content-Length"])\n            and int(reply.headers["As-Of"]) >= progress(db, "seen"))', '            and len(reply.body) == int(reply.headers["Content-Length"]))')}),
        ("commits the cursor before the objects", {"sync.py": SYNC_SOL.replace('    db.execute("BEGIN IMMEDIATE")\n    try:\n', '    if move_cursor and changes:\n        db.execute("UPDATE progress SET value = ? WHERE name = \'cursor\'", (changes[-1]["seq"],))\n    db.execute("BEGIN IMMEDIATE")\n    try:\n')}),
        ("lets a single object move the cursor", {"sync.py": SYNC_SOL.replace("move_cursor=False", "move_cursor=True")}),
        ("announces every delivered change, also a repeated one", {"sync.py": SYNC_SOL.replace('''                db.execute("INSERT INTO news (object_id, seq)''', '''            db.execute("INSERT INTO news (object_id, seq)''')}),
    ],
    hints=[
        "Write one function that decides whether an answer is usable, and one that stores a usable answer. Both `sync` and `refresh` can use them.",
        "A cut body can consist of complete lines. Only the number of bytes tells you that something is missing.",
        "What does an empty page with `More: no` prove? Only that this copy knows nothing newer. Compare its As-Of with the highest one you have stored.",
        "`cursor` is a claim about *all* objects up to a change number. Which of the two functions has evidence for such a claim?",
        "If the tablet is switched off between storing a page and storing the cursor, the page comes again. If it is the other way round, changes are lost. One transaction avoids both.",
        "Compute the deadline once. Before each request the wait is the smaller of WAIT and the time that is left. Before each pause check that it fits.",
    ],
    notes="""
    The heart is the meaning of two numbers. `cursor` says "I have every object up to this change", so only a page that starts at the cursor may move it. `seen` says "a newer world exists", so an answer from an older world cannot close the sync. Learners who mix them up either lose changes (refresh moves the cursor) or stop too early.

    Three wrong conclusions are tested: a short body that parses, an empty page from an old copy, and a repeated change that is announced again. The crash sweep checks the order of commits without asking how it is implemented.

    Valid variants: keep the pages of old copies and only refuse to finish on them, provided the number comparison protects each object. Storing `seen` outside the transaction is harmless here, because it can only cause one more request. Ask the learner to argue why. Page numbers instead of a cursor would skip objects when the museum edits between pages. Let the learner construct that example.
    """,
    dims=["requirements", "correctness", "reliability", "design"], prereqs=("E07-L04", "E06-L03"),
    failure_injection="Silence, errors, bodies cut after whole lines, outdated copies, edits between pages, and an interruption at every moment of storing.",
    recovery="Setting cursor to 0 downloads everything again. Because of rule 2 this repairs gaps without announcing old changes twice.",
    change_request="The museum wants to delete its record of old changes after a year. A tablet that was in a drawer for two years then asks for changes after a number that no longer exists. Design the answer and the tablet's reaction.",
)

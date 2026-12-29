"""C03 job queue: the repository the learner opens. Registers nothing."""

FILES = {
    "README.md": r'''
# Lantern jobs

Lantern is an app for study clubs. When a member finishes a session, the app hands in a job and
goes on. Behind the scenes, worker computers take the jobs and do three kinds of work: they
count the session on the start page, send a text message, or print a certificate.

    python3 demo.py                          one evening in simulated time
    python3 -m unittest discover -s tests    the tests

| File | What it does |
|---|---|
| lantern/queue.py | `Queue`, where jobs wait |
| lantern/pool.py | `Pool`, the workers of one computer |
| lantern/counter.py | `Counter`, the number of finished sessions on the start page |
| lantern/courier.py | the company that sends text messages, as a simulation. It is not ours |
| lantern/clock.py | the simulated clock. Nothing here ever waits for real |
| lantern/db.py | opens the database file |
| lantern/errors.py | what can go wrong |
| docs/words.md | what we mean by attempt, effect and report |
| docs/courier.md | the contract with the company that sends text messages |
| data/day.json | how many jobs came in on a normal Tuesday |

Python 3.9 or newer, standard library only.
''',
    "demo.py": r'''
"""One evening in simulated time: three sessions, and a power cut at 00:05."""
import os
import tempfile

from lantern.clock import Clock
from lantern.counter import Counter
from lantern.db import connect
from lantern.pool import Pool
from lantern.queue import Queue

EVENTS = [{"id": f"session-{x}", "member": who, "started": "2026-04-17T17:30", "minutes": 30}
          for x, who in (("A", "ana"), ("B", "ben"), ("C", "cem"))]


def office(path, clock):
    """Everything that runs on one worker computer after it was switched on."""
    db = connect(path)
    counter = Counter(db)
    queue = Queue(db, clock)
    return queue, counter, Pool(queue, {"count": lambda job: (2, lambda: counter.count(job["data"]))}, clock)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "lantern.db")
        clock = Clock()
        queue, counter, pool = office(path, clock)
        for event in EVENTS[:2]:
            queue.put(event["id"], "count", event)
        pool.start()
        clock.run_until(5)
        print("two sessions were handed in, the start page shows", counter.total())

        queue.put(EVENTS[2]["id"], "count", EVENTS[2])
        print("a third session is handed in, and the power goes")
        queue, counter, pool = office(path, clock)
        pool.start()
        clock.run_until(60)
        print("after a restart and one minute, the start page shows", counter.total())
''',
    "docs/courier.md": r'''
# Contract with the courier

`send(key, to, text)` sends a text message. We choose the key.

- `"accepted"`: the message goes out.
- `Refused`: the number is not a phone number. Trying again does not help.
- `NoAnswer`: the line broke. The message may have gone out, or not. Nobody can tell from here.

The courier remembers every key for 24 hours after it accepted the message. If the same key comes
again in this time, the answer is `"accepted"`, and no second message goes out. After 24 hours
the key is forgotten, and the same key sends a new message.

`lookup(key)` says `"sent"` or `"unknown"`. `"unknown"` means that the key is not remembered. It
does not mean that the message never went out.

Every message costs money, and two equal messages make members angry. A message that never
arrives makes them angry too.
''',
    "docs/words.md": r'''
# Words

**Job.** A piece of work with an id that the app has chosen. The id stays the same for ever.

**Attempt.** A worker takes a job and starts. One job can need several attempts.

**Effect.** What somebody outside can see afterwards: the number on the start page is one
higher, a phone rings, a sheet of paper lies in the printer. Members only care about effects.

**Report.** The worker tells the queue how an attempt ended. A worker that loses its power sends
no report. Then the queue does not know whether the effect has happened.

**Lease.** When a worker takes a job, the job belongs to it for some seconds. If no report comes
in that time, the job may be given to somebody else.

These words are not the same thing. Three attempts can have one effect, or none, or three.
''',
    "data/day.json": r'''
{
  "note": "Jobs that came in during each hour of a normal Tuesday, and the seconds of work for one job.",
  "seconds": {"count": 2, "message": 6, "certificate": 45},
  "hours": {
    "00:00": {"count": 4, "message": 1, "certificate": 0},
    "01:00": {"count": 2, "message": 0, "certificate": 0},
    "02:00": {"count": 0, "message": 0, "certificate": 0},
    "03:00": {"count": 0, "message": 0, "certificate": 0},
    "04:00": {"count": 0, "message": 0, "certificate": 0},
    "05:00": {"count": 6, "message": 2, "certificate": 0},
    "06:00": {"count": 20, "message": 8, "certificate": 1},
    "07:00": {"count": 45, "message": 15, "certificate": 2},
    "08:00": {"count": 60, "message": 20, "certificate": 4},
    "09:00": {"count": 70, "message": 24, "certificate": 4},
    "10:00": {"count": 80, "message": 30, "certificate": 6},
    "11:00": {"count": 90, "message": 30, "certificate": 6},
    "12:00": {"count": 110, "message": 40, "certificate": 8},
    "13:00": {"count": 100, "message": 36, "certificate": 8},
    "14:00": {"count": 120, "message": 40, "certificate": 10},
    "15:00": {"count": 200, "message": 70, "certificate": 12},
    "16:00": {"count": 380, "message": 120, "certificate": 20},
    "17:00": {"count": 640, "message": 210, "certificate": 30},
    "18:00": {"count": 900, "message": 300, "certificate": 40},
    "19:00": {"count": 620, "message": 200, "certificate": 60},
    "20:00": {"count": 300, "message": 100, "certificate": 160},
    "21:00": {"count": 160, "message": 50, "certificate": 30},
    "22:00": {"count": 60, "message": 20, "certificate": 6},
    "23:00": {"count": 20, "message": 6, "certificate": 1}
  }
}
''',
    "lantern/__init__.py": r'''
"""Lantern, the jobs behind a study app."""
''',
    "lantern/clock.py": r'''
"""Simulated time in seconds. It moves only when somebody calls run_until."""
import heapq


class Clock:
    def __init__(self, now=0):
        self.now = now
        self._plan = []
        self._count = 0

    def call_at(self, time, action):
        """Run `action()` when the clock reaches `time`. Equal times run in the order of the calls."""
        self._count += 1
        heapq.heappush(self._plan, (max(time, self.now), self._count, action))

    def run_until(self, time):
        """Move the clock forward and run everything that is planned up to and including `time`."""
        while self._plan and self._plan[0][0] <= time:
            self.now, _, action = heapq.heappop(self._plan)
            action()
        self.now = max(self.now, time)
''',
    "lantern/counter.py": r'''
"""The number of finished sessions on the start page.

An event is a dict with id, member, started and minutes, for example
{"id": "session-A", "member": "ana", "started": "2026-04-17T17:30", "minutes": 30}
"""


class Counter:
    def __init__(self, db):
        self.db = db
        db.execute("CREATE TABLE IF NOT EXISTS counter (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
        db.execute("INSERT OR IGNORE INTO counter VALUES ('sessions', 0)")

    def count(self, event):
        self.db.execute("UPDATE counter SET value = value + 1 WHERE name = 'sessions'")

    def total(self):
        return self.db.execute("SELECT value FROM counter WHERE name = 'sessions'").fetchone()[0]
''',
    "lantern/courier.py": r'''
"""The company that sends text messages, as a simulation. See docs/courier.md. We may not change it.

    Courier(clock, ["silent", "ok"])

The list says what happens to the next calls. "ok" is a normal answer. "lost" means that our call
never arrives. "silent" means that it arrives, but the answer does not. In both cases we only see
NoAnswer. When the list is used up, everything is "ok".
"""


class NoAnswer(Exception):
    pass


class Refused(Exception):
    pass


class Courier:
    REMEMBERS = 24 * 3600

    def __init__(self, clock, plan=()):
        self._clock = clock
        self._plan = list(plan)
        self._keys = {}
        self.calls = 0
        self.phones = []          # (to, text) for every message that really rang on a phone

    def send(self, key, to, text):
        self.calls += 1
        what = self._plan.pop(0) if self._plan else "ok"
        if what == "lost":
            raise NoAnswer("no answer")
        if not to.startswith("+"):
            raise Refused(f"{to!r} is not a phone number")
        if self.lookup(key) == "unknown":
            self._keys[key] = self._clock.now
            self.phones.append((to, text))
        if what == "silent":
            raise NoAnswer("no answer")
        return "accepted"

    def lookup(self, key):
        accepted = self._keys.get(key)
        return "sent" if accepted is not None and self._clock.now - accepted < self.REMEMBERS else "unknown"
''',
    "lantern/db.py": r'''
"""Opens the database file that all worker computers share."""
import sqlite3


def connect(path):
    """Every statement is saved at once, except between BEGIN and COMMIT.

    A computer that loses its power loses its connection. What was not committed is gone.
    """
    db = sqlite3.connect(path, isolation_level=None, timeout=0)
    db.row_factory = sqlite3.Row
    return db
''',
    "lantern/errors.py": r'''
"""What can go wrong with a job."""


class Full(Exception):
    """The queue takes no more jobs at the moment. The caller should try later."""


class Mixed(Exception):
    """The same id came with two different contents. A person has to look at it."""


class TryAgain(Exception):
    """This attempt failed, a later one may work."""


class Hopeless(Exception):
    """No later attempt can work."""
''',
    "lantern/pool.py": r'''
"""The workers of one computer."""


class Pool:
    """handlers maps a kind of job to a function. handler(job) returns (seconds, effect):

    how long the work takes, and a function that has the effect at the end of that time.
    """

    def __init__(self, queue, handlers, clock, size=2, name="pool"):
        self.queue = queue
        self.handlers = handlers
        self.clock = clock
        self.size = size
        self.name = name

    def start(self):
        job = self.queue.claim(self.name)
        while job is not None:
            self._begin(job)
            job = self.queue.claim(self.name)

    def _begin(self, job):
        seconds, effect = self.handlers[job["kind"]](job)
        self.clock.call_at(self.clock.now + seconds, lambda: self._finish(job, effect))

    def _finish(self, job, effect):
        effect()
        self.queue.done(job["ticket"])
''',
    "lantern/queue.py": r'''
"""Jobs that wait for a worker."""


class Queue:
    def __init__(self, db, clock):
        self.db = db
        self.clock = clock
        self.jobs = []

    def put(self, job_id, kind, data):
        """Hand in a job."""
        self.jobs.append({"id": job_id, "kind": kind, "data": data, "attempt": 1, "ticket": job_id})
        return "new"

    def claim(self, worker):
        """Give the oldest job to a worker, or None if nothing waits."""
        return self.jobs.pop(0) if self.jobs else None

    def done(self, ticket):
        """The worker reports that the job is finished."""
        return True
''',
    "logs/incident-0417.log": r'''
# Lantern, 17 April. Worker computers W1 and W2. "count" is the number on the start page.
# Two members finished one session each: session-A and session-B.
18:00:00  counter                          count 0
18:02:10  queue     claim  session-A  W1   attempt 1
18:02:11  counter   +1     session-A       count 1
18:02:11  W1        power lost
18:02:40  queue     lease of session-A ended without a report
18:02:41  W1        started
18:02:42  queue     claim  session-A  W1   attempt 2
18:02:43  counter   +1     session-A       count 2
18:02:43  queue     done   session-A
18:03:05  queue     claim  session-B  W2   attempt 1
18:03:06  counter   +1     session-B       count 3
18:03:06  queue     done   session-B
18:20:00  operator  "the number looks odd, I run session-B again to be safe"
18:20:01  queue     claim  session-B  W2   attempt 2
18:20:02  counter   +1     session-B       count 4
18:20:02  queue     done   session-B
''',
    "tests/test_queue.py": r'''
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lantern.clock import Clock
from lantern.db import connect
from lantern.queue import Queue


class QueueTest(unittest.TestCase):
    def setUp(self):
        self.queue = Queue(connect(":memory:"), Clock())

    def test_jobs_come_out_in_the_order_in_which_they_went_in(self):
        for name in ("a", "b", "c"):
            self.queue.put(name, "count", {})
        self.assertEqual([self.queue.claim("w")["id"] for _ in range(3)], ["a", "b", "c"])

    def test_an_empty_queue_gives_nothing(self):
        self.assertIsNone(self.queue.claim("w"))


if __name__ == "__main__":
    unittest.main()
''',
}

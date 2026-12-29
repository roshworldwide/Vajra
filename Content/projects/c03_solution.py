"""C03 job queue: the reference solution and the later maintenance change. Registers nothing."""

SOLUTION = {
    "docs/design.md": r'''
# Numbers before code

All numbers come from data/day.json, a normal Tuesday.

- Jobs in the whole day: 5717
- Hour with the most jobs: 18:00
- Hour with the most work: 20:00
- Seconds of work in that hour: 8400
- Workers needed in that hour: 3

At 20:00 fewer jobs come in than at 18:00, but 160 of them are certificates, and each takes 45
seconds. Over the whole day the average is 34,266 / 86,400, about 0.4 workers. Somebody who plans
with the average builds a queue that grows for the whole evening.

- Seconds until 100 jobs wait: 290 (1,240 jobs in 3,600 seconds, if all workers stop at 18:00)

What counts as an attempt and what as an effect:

- Case A attempts: 2
- Case A effects: 1
- Case B attempts: 2
- Case B effects: 2
- Case C attempts: 1
- Case C effects: 0
- Can the queue tell case A from case B: no, in both cases the first attempt ends without a report
''',
    "docs/handoff.md": r'''
# Handoff for the people on call

- Promise of the queue: every job is delivered at least once
- Promise of the counter: every event has its effect once, because receipt and number are saved in one transaction
- Promise of the messages: at most one message per id. If nobody knows for 24 hours whether it arrived, the state is person and we do not send again

- Attempts before a job is put aside: 4
- Pauses between attempts in seconds: 10, 20, 40

What to do when an alarm rings:

- Alarm stuck: look whether any pool is running, then start one, the jobs wait safely
- Alarm nearly full: start another pool, the app gets Full above the limit and tries later
- Alarm aside: read queue.aside(), remove the cause, then call queue.release(job_id)
- Message in state person: ask the member, then call messenger.settle(message_id, arrived)

- Way back: stop all pools, install the old version, start again. The new tables stay in the file and are ignored, but the old counter counts repeated jobs twice again
- Run the tests: python3 -m unittest discover -s tests
- Limit: finished jobs and the log stay in the file for ever, so the file grows every day
- Limit: a handler that never ends keeps its lease, because the pool goes on extending it
- Limit: a message that waits for a person can stay unsent for a long time, and no alarm of its own tells anybody
''',
    "docs/incident-0417.md": r'''
# Two sessions, count four

On 17 April the start page showed four finished sessions. Two members had finished one each.
Nobody lost anything, but the number is the reason why people trust the page.

- Count that was shown: 4
- Right count: 2
- First wrong line: 18:02:43
- Attempts in total: 4

W1 counted session-A and lost its power before it could report. The queue did the right thing and
gave the job out again. The counter did the wrong thing: it added one for every attempt.

- Would reporting before counting help: no, then a power cut in between loses the session for ever
- Would a list of counted ids in memory help: no, W1 lost its memory at 18:02:11
- Smallest lasting repair: save a receipt with the id of the event in the same transaction as the new number, and add one only if the receipt is new
- Test that would have caught it: count session-A, open the file again, count session-A once more, and expect 1
- Prevention: the team of the counter owns a test that stops the computer before every statement, and it runs before each release
''',
    "lantern/alarms.py": r'''
"""When should somebody be woken up? Each alarm asks for one action, see docs/handoff.md."""

STUCK_AFTER = 300                # seconds


def alarms(report, limit=100):
    """The names of all alarms that ring for a report of the queue."""
    found = []
    if report["oldest_wait"] > STUCK_AFTER:
        found.append("stuck")
    if (report["waiting"] + report["running"]) * 100 >= limit * 80:
        found.append("nearly full")
    if report["aside"]:
        found.append("aside")
    return found
''',
    "lantern/counter.py": r'''
"""The number of finished sessions on the start page.

An event is a dict with id, member, started and minutes, for example
{"id": "session-A", "member": "ana", "started": "2026-04-17T17:30", "minutes": 30}

An event can be delivered several times. Its receipt and the new number are saved together, so
there is never one without the other.
"""
from lantern.db import transaction
from lantern.errors import Mixed


class Counter:
    def __init__(self, db):
        self.db = db
        db.execute("CREATE TABLE IF NOT EXISTS counter (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
        db.execute("INSERT OR IGNORE INTO counter VALUES ('sessions', 0)")
        db.execute("CREATE TABLE IF NOT EXISTS receipt (event_id TEXT PRIMARY KEY, member TEXT NOT NULL, "
                   "started TEXT NOT NULL, minutes INTEGER NOT NULL)")

    def count(self, event):
        """Count an event once. Return True if the number has changed."""
        content = (event["member"], event["started"], event["minutes"])
        with transaction(self.db):
            known = self.db.execute("SELECT member, started, minutes FROM receipt WHERE event_id = ?", (event["id"],)).fetchone()
            if known:
                if tuple(known) != content:
                    raise Mixed(f"event {event['id']!r} was counted before with another content")
                return False
            self.db.execute("INSERT INTO receipt VALUES (?, ?, ?, ?)", (event["id"], *content))
            self.db.execute("UPDATE counter SET value = value + 1 WHERE name = 'sessions'")
        return True

    def total(self):
        return self.db.execute("SELECT value FROM counter WHERE name = 'sessions'").fetchone()[0]
''',
    "lantern/db.py": r'''
"""Opens the database file that all worker computers share."""
import sqlite3
from contextlib import contextmanager


def connect(path):
    """Every statement is saved at once, except between BEGIN and COMMIT.

    A computer that loses its power loses its connection. What was not committed is gone.
    """
    db = sqlite3.connect(path, isolation_level=None, timeout=0)
    db.row_factory = sqlite3.Row
    return db


@contextmanager
def transaction(db):
    """Everything in the block is saved together, or not at all. Nobody else writes in between."""
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
''',
    "lantern/messenger.py": r'''
"""Sends text messages through the courier, at most one per message id.

The effect happens at another company, so it can never be in one transaction with our file. The
way out has three parts: a note before every call, a key that stays the same, and an end to
guessing after the courier has forgotten the key.

  unknown   we have called, or were about to. Nobody here can tell whether a phone rang
  sent      the courier has accepted it
  refused   the courier says that the number is wrong
  person    unknown for so long that trying again could send it twice
"""
from lantern.courier import NoAnswer, Refused
from lantern.errors import Hopeless, TryAgain

REMEMBERED = 24 * 3600           # seconds, promised in docs/courier.md


class Messenger:
    def __init__(self, db, courier, clock):
        self.db = db
        self.courier = courier
        self.clock = clock
        db.execute("CREATE TABLE IF NOT EXISTS message (id TEXT PRIMARY KEY, state TEXT NOT NULL, first_try INTEGER NOT NULL)")

    def deliver(self, message_id, to, text):
        """Return "sent", or raise TryAgain or Hopeless. Calling it again is always safe."""
        self.db.execute("INSERT OR IGNORE INTO message VALUES (?, 'unknown', ?)", (message_id, self.clock.now))
        row = self.db.execute("SELECT state, first_try FROM message WHERE id = ?", (message_id,)).fetchone()
        if row["state"] == "sent":
            return "sent"
        if row["state"] == "refused":
            raise Hopeless("the courier refused the number")
        if row["state"] == "person" or self.clock.now - row["first_try"] >= REMEMBERED:
            self._set(message_id, "person")
            raise Hopeless("nobody knows whether this message has arrived, a person has to ask")
        try:
            self.courier.send(message_id, to, text)
        except NoAnswer:
            raise TryAgain("the courier did not answer") from None
        except Refused:
            self._set(message_id, "refused")
            raise Hopeless("the courier refused the number") from None
        self._set(message_id, "sent")
        return "sent"

    def state(self, message_id):
        row = self.db.execute("SELECT state FROM message WHERE id = ?", (message_id,)).fetchone()
        return row["state"] if row else None

    def settle(self, message_id, arrived):
        """A person has asked the member. Return False if nothing had to be decided."""
        if self.state(message_id) != "person":
            return False
        if arrived:
            self._set(message_id, "sent")
        else:
            self.db.execute("DELETE FROM message WHERE id = ?", (message_id,))
        return True

    def _set(self, message_id, state):
        self.db.execute("UPDATE message SET state = ? WHERE id = ?", (state, message_id))
''',
    "lantern/pool.py": r'''
"""The workers of one computer, in simulated time."""
from lantern.errors import Hopeless, TryAgain


class Pool:
    """handlers maps a kind of job to a function. handler(job) returns (seconds, effect):

    how long the work takes, and a function that has the effect at the end of that time.
    """
    LOOK_EVERY = 5

    def __init__(self, queue, handlers, clock, size=2, name="pool"):
        self.queue = queue
        self.handlers = handlers
        self.clock = clock
        self.size = size
        self.name = name
        self.running = {}        # ticket -> job
        self.open = False

    def start(self):
        if not self.open:
            self.open = True
            self._look()

    def stop(self):
        """Take no new jobs. What runs already is finished."""
        self.open = False

    def _look(self):
        """Every few seconds, because a job can become ready without anybody telling us."""
        if self.open:
            self._fill()
            self.clock.call_at(self.clock.now + self.LOOK_EVERY, self._look)

    def _fill(self):
        while self.open and len(self.running) < self.size:
            job = self.queue.claim(self.name)
            if job is None:
                return
            self._begin(job)

    def _begin(self, job):
        ticket = job["ticket"]
        handler = self.handlers.get(job["kind"])
        if handler is None:
            self.queue.failed(ticket, f"nobody here can do {job['kind']!r}", final=True)
            return
        try:
            seconds, effect = handler(job)
        except Exception as error:
            self._report(ticket, error)
            return
        self.running[ticket] = job
        self.clock.call_at(self.clock.now + seconds, lambda: self._finish(ticket, effect))
        self._plan_beat(ticket)

    def _plan_beat(self, ticket):
        self.clock.call_at(self.clock.now + max(1, self.queue.lease // 3), lambda: self._beat(ticket))

    def _beat(self, ticket):
        """Tell the queue that a long job is still alive."""
        if ticket in self.running and self.queue.extend(ticket):
            self._plan_beat(ticket)

    def _finish(self, ticket, effect):
        del self.running[ticket]
        if self.queue.stopping(ticket):
            self.queue.stopped(ticket)
        elif self.queue.extend(ticket):          # still ours, so nobody else is doing the same
            try:
                effect()
            except Exception as error:
                self._report(ticket, error)
            else:
                self.queue.done(ticket)
        self._fill()

    def _report(self, ticket, error):
        """The text of an unknown error may contain private data, so only its name is kept."""
        reason = str(error) if isinstance(error, (TryAgain, Hopeless)) else type(error).__name__
        self.queue.failed(ticket, reason, final=isinstance(error, Hopeless))
''',
    "lantern/queue.py": r'''
"""Jobs that wait for a worker, in a database file.

A job is delivered at least once: until somebody reports the end of it, it is given out again.
Whoever needs an effect only once has to take care of that where the effect happens.
"""
import json
import math

from lantern.db import transaction
from lantern.errors import Full, Mixed

SCHEMA = """
CREATE TABLE IF NOT EXISTS job (
    place       INTEGER PRIMARY KEY AUTOINCREMENT,
    id          TEXT NOT NULL UNIQUE,
    kind        TEXT NOT NULL,
    data        TEXT NOT NULL,
    state       TEXT NOT NULL DEFAULT 'waiting',
    ready_at    INTEGER NOT NULL,            -- waits until this time at least
    put_at      INTEGER NOT NULL,
    first_claim INTEGER,
    attempts    INTEGER NOT NULL DEFAULT 0,  -- since the job was handed in or released
    claims      INTEGER NOT NULL DEFAULT 0,  -- all attempts ever, so that no ticket comes twice
    ticket      TEXT,
    lease_end   INTEGER,
    stop_wish   INTEGER NOT NULL DEFAULT 0,
    reason      TEXT
)
"""
LOG_SCHEMA = """
CREATE TABLE IF NOT EXISTS job_log (
    place INTEGER PRIMARY KEY AUTOINCREMENT, time INTEGER NOT NULL, job TEXT NOT NULL,
    event TEXT NOT NULL, attempt INTEGER NOT NULL
)
"""
FIRST_PAUSE = 10


class Queue:
    def __init__(self, db, clock, lease=30, attempts=4, limit=100):
        self.db = db
        self.clock = clock
        self.lease = lease
        self.attempts = attempts
        self.limit = limit
        db.execute(SCHEMA)
        db.execute(LOG_SCHEMA)

    # For the app

    def put(self, job_id, kind, data):
        """Hand in a job. Return "new", or "known" if exactly this job was handed in before."""
        text = json.dumps(data, sort_keys=True)
        with self._now():
            known = self.db.execute("SELECT kind, data FROM job WHERE id = ?", (job_id,)).fetchone()
            if known:
                if (known["kind"], known["data"]) != (kind, text):
                    raise Mixed(f"job {job_id!r} was handed in before with another content")
                return "known"
            open_jobs = self.db.execute("SELECT COUNT(*) FROM job WHERE state IN ('waiting', 'running')").fetchone()[0]
            if open_jobs >= self.limit:
                raise Full(f"{open_jobs} jobs are waiting or running, please try later")
            self.db.execute("INSERT INTO job (id, kind, data, ready_at, put_at) VALUES (?, ?, ?, ?, ?)",
                            (job_id, kind, text, self.clock.now, self.clock.now))
            self._note(job_id, "put")
        return "new"

    def state(self, job_id):
        """One word for where the job is, or None if it is unknown."""
        with self._now():
            row = self._job(job_id)
        return row["state"] if row else None

    def cancel(self, job_id):
        """Ask for an end. A job that runs cannot be stopped from here, only its worker can do that."""
        with self._now():
            row = self._job(job_id)
            if row is None:
                return None
            if row["state"] == "done":
                return "too late"
            if row["state"] == "running":
                self._set(job_id, stop_wish=1)
                return "stopping"
            if row["state"] != "cancelled":
                self._set(job_id, state="cancelled")
                self._note(job_id, "cancelled")
        return "cancelled"

    def aside(self):
        """Jobs that need a person, the oldest first."""
        with self._now():
            rows = self.db.execute("SELECT id, reason, attempts FROM job WHERE state = 'aside' ORDER BY place").fetchall()
        return [dict(row) for row in rows]

    def release(self, job_id):
        """A person has removed the cause. Give a job that was put aside a new start."""
        with self._now():
            row = self._job(job_id)
            if row is None or row["state"] != "aside":
                return False
            self._set(job_id, state="waiting", attempts=0, ready_at=self.clock.now, reason=None)
        return True

    # For the workers

    def claim(self, worker):
        """Give the oldest job that is ready to a worker for the time of the lease, or None."""
        with self._now():
            row = self.db.execute("SELECT * FROM job WHERE state = 'waiting' AND ready_at <= ? ORDER BY place LIMIT 1",
                                  (self.clock.now,)).fetchone()
            if row is None:
                return None
            attempt, ticket = row["attempts"] + 1, f"{row['id']}#{row['claims'] + 1}"
            first = self.clock.now if row["first_claim"] is None else row["first_claim"]
            self._set(row["id"], state="running", attempts=attempt, claims=row["claims"] + 1, ticket=ticket,
                      first_claim=first, lease_end=self.clock.now + self.lease)
            self._note(row["id"], "claim")
        return {"id": row["id"], "kind": row["kind"], "data": json.loads(row["data"]), "attempt": attempt, "ticket": ticket}

    def done(self, ticket):
        """The work is finished. Return False if this ticket is no longer valid."""
        with self._now():
            row = self._holder(ticket)
            if row is None:
                self._late(ticket)
                return False
            self._set(row["id"], state="done")
            self._note(row["id"], "done")
        return True

    def failed(self, ticket, reason, final=False):
        """The attempt failed. Wait 10, 20, 40 ... seconds, or put the job aside for a person."""
        with self._now():
            row = self._holder(ticket)
            if row is None:
                self._late(ticket)
                return False
            self._note(row["id"], "failed")
            if row["stop_wish"]:
                self._end(row["id"], "cancelled", reason)
            elif final or row["attempts"] >= self.attempts:
                self._end(row["id"], "aside", reason)
            else:
                pause = FIRST_PAUSE * 2 ** (row["attempts"] - 1)
                self._set(row["id"], state="waiting", ready_at=self.clock.now + pause, reason=reason)
        return True

    def stopping(self, ticket):
        """Has somebody asked for the end of this job?"""
        with self._now():
            row = self._holder(ticket)
        return bool(row and row["stop_wish"])

    def stopped(self, ticket):
        """The worker has stopped on request, before the effect."""
        with self._now():
            row = self._holder(ticket)
            if row is None:
                return False
            self._end(row["id"], "cancelled", None)
        return True

    def extend(self, ticket):
        """The worker is alive and needs more time. False means that the job is no longer its own."""
        with self._now():
            row = self._holder(ticket)
            if row is None:
                return False
            self._set(row["id"], lease_end=self.clock.now + self.lease)
        return True

    # For the people on call

    def report(self):
        """Numbers about the queue. They count attempts. What members have seen is counted elsewhere."""
        with self._now():
            rows = self.db.execute("SELECT state, ready_at, put_at, first_claim, claims FROM job").fetchall()
        now = self.clock.now
        result = {name: sum(row["state"] == name for row in rows) for name in ("waiting", "running", "done", "aside", "cancelled")}
        result["attempts"] = sum(row["claims"] for row in rows)
        result["oldest_wait"] = max((now - row["ready_at"] for row in rows if row["state"] == "waiting" and row["ready_at"] <= now), default=0)
        waits = sorted(row["first_claim"] - row["put_at"] for row in rows if row["first_claim"] is not None)
        result["wait_p95"] = waits[math.ceil(0.95 * len(waits)) - 1] if waits else 0
        return result

    def log(self):
        """What happened to the jobs, in order. It never contains the data of a job."""
        with self._now():
            rows = self.db.execute("SELECT time, job, event, attempt FROM job_log ORDER BY place").fetchall()
        return [dict(row) for row in rows]

    # Inside

    def _now(self):
        """A transaction in which every lease that has ended is already dealt with."""
        return _Swept(self)

    def _sweep(self):
        ended = self.db.execute("SELECT * FROM job WHERE state = 'running' AND lease_end <= ? ORDER BY place", (self.clock.now,)).fetchall()
        for row in ended:
            # A job that stops the whole computer never reports a failure. Its attempts count too.
            if row["stop_wish"]:
                self._end(row["id"], "cancelled", "no report")
            elif row["attempts"] >= self.attempts:
                self._end(row["id"], "aside", "no report")
            else:
                self._set(row["id"], state="waiting", ready_at=row["lease_end"], ticket=None, reason="no report")

    def _job(self, job_id):
        return self.db.execute("SELECT * FROM job WHERE id = ?", (job_id,)).fetchone()

    def _holder(self, ticket):
        return self.db.execute("SELECT * FROM job WHERE state = 'running' AND ticket = ?", (ticket,)).fetchone()

    def _set(self, job_id, **values):
        names = ", ".join(f"{name} = ?" for name in values)
        self.db.execute(f"UPDATE job SET {names} WHERE id = ?", (*values.values(), job_id))

    def _end(self, job_id, state, reason):
        self._set(job_id, state=state, reason=reason, ticket=None, stop_wish=0)
        self._note(job_id, state)

    def _note(self, job_id, event):
        self.db.execute("INSERT INTO job_log (time, job, event, attempt) SELECT ?, id, ?, attempts FROM job WHERE id = ?",
                        (self.clock.now, event, job_id))

    def _late(self, ticket):
        self._note(str(ticket).rpartition("#")[0], "late")


class _Swept:
    def __init__(self, queue):
        self.queue = queue
        self.inner = transaction(queue.db)

    def __enter__(self):
        self.inner.__enter__()
        try:
            self.queue._sweep()
        except BaseException as e:
            self.inner.__exit__(type(e), e, e.__traceback__)
            raise

    def __exit__(self, *error):
        return self.inner.__exit__(*error)
''',
    "tests/test_effects.py": r'''
"""Attempts may repeat. Effects may not."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lantern.alarms import alarms
from lantern.clock import Clock
from lantern.counter import Counter
from lantern.courier import Courier
from lantern.db import connect
from lantern.errors import Full, Hopeless, Mixed, TryAgain
from lantern.messenger import Messenger
from lantern.pool import Pool
from lantern.queue import Queue

A = {"id": "session-A", "member": "ana", "started": "2026-04-17T17:30", "minutes": 30}


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "lantern.db")
        self.clock = Clock()

    def open(self):
        """What a computer sees after it was switched on."""
        db = connect(self.path)
        self.addCleanup(db.close)
        return db


class Effects(Case):
    def test_an_event_counts_once_also_after_a_restart(self):
        self.assertTrue(Counter(self.open()).count(A))
        self.assertFalse(Counter(self.open()).count(A))
        self.assertEqual(Counter(self.open()).total(), 1)
        with self.assertRaises(Mixed):
            Counter(self.open()).count({**A, "minutes": 31})

    def test_a_silent_courier_rings_one_phone_once(self):
        courier = Courier(self.clock, ["silent", "lost", "ok"])
        for _ in range(2):
            with self.assertRaises(TryAgain):
                Messenger(self.open(), courier, self.clock).deliver("m1", "+49 1", "Well done")
        self.assertEqual(Messenger(self.open(), courier, self.clock).deliver("m1", "+49 1", "Well done"), "sent")
        self.assertEqual(len(courier.phones), 1)

    def test_after_a_day_a_person_decides(self):
        courier = Courier(self.clock, ["silent"])
        messenger = Messenger(self.open(), courier, self.clock)
        with self.assertRaises(TryAgain):
            messenger.deliver("m1", "+49 1", "Well done")
        self.clock.run_until(24 * 3600)
        with self.assertRaises(Hopeless):
            messenger.deliver("m1", "+49 1", "Well done")
        self.assertEqual((len(courier.phones), messenger.state("m1")), (1, "person"))


class Jobs(Case):
    def test_a_job_without_a_report_comes_back(self):
        queue = Queue(self.open(), self.clock)
        queue.put("a", "count", {})
        first = queue.claim("w1")
        self.clock.run_until(30)
        second = Queue(self.open(), self.clock).claim("w2")
        self.assertEqual((second["id"], second["attempt"]), ("a", 2))
        self.assertFalse(queue.done(first["ticket"]))
        self.assertTrue(queue.done(second["ticket"]))

    def test_a_job_that_stops_every_computer_is_put_aside(self):
        queue = Queue(self.open(), self.clock)
        queue.put("a", "count", {})
        for n in range(4):
            queue.claim("w")
            self.clock.run_until(30 * (n + 1))
        self.assertIsNone(queue.claim("w"))
        self.assertEqual(alarms(queue.report()), ["aside"])

    def test_the_limit(self):
        queue = Queue(self.open(), self.clock, limit=1)
        queue.put("a", "count", {})
        with self.assertRaises(Full):
            queue.put("b", "count", {})
        self.assertEqual(queue.put("a", "count", {}), "known")

    def test_a_long_job_is_not_given_out_twice(self):
        seen = []
        for name in ("one", "two"):
            Pool(Queue(self.open(), self.clock), {"print": lambda job: (100, lambda: seen.append(job["id"]))}, self.clock, name=name).start()
        queue = Queue(self.open(), self.clock)
        queue.put("a", "print", {})
        self.clock.run_until(300)
        self.assertEqual((seen, queue.report()["attempts"]), (["a"], 1))


if __name__ == "__main__":
    unittest.main()
''',
}

MAINTENANCE = {
    "lantern/counter.py": r'''
"""The number of finished sessions on the start page.

An event is a dict with id, member, started and minutes, for example
{"id": "session-A", "member": "ana", "started": "2026-04-17T17:30", "minutes": 30}

An event can be delivered several times, and the app can send one session under two ids. What
makes a session is the member and the time at which it started. A person cannot be in two sessions
that start at the same minute. The receipt and the new number are saved together.
"""
from lantern.db import transaction
from lantern.errors import Mixed


class Counter:
    def __init__(self, db):
        self.db = db
        db.execute("CREATE TABLE IF NOT EXISTS counter (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
        db.execute("INSERT OR IGNORE INTO counter VALUES ('sessions', 0)")
        db.execute("CREATE TABLE IF NOT EXISTS receipt (event_id TEXT PRIMARY KEY, member TEXT NOT NULL, "
                   "started TEXT NOT NULL, minutes INTEGER NOT NULL)")
        # Not UNIQUE: receipts from before this rule may already contain one session twice.
        db.execute("CREATE INDEX IF NOT EXISTS receipt_session ON receipt (member, started)")

    def count(self, event):
        """Count an event once. Return True if the number has changed."""
        content = (event["member"], event["started"], event["minutes"])
        with transaction(self.db):
            known = self.db.execute("SELECT member, started, minutes FROM receipt WHERE event_id = ?", (event["id"],)).fetchone()
            if known:
                if tuple(known) != content:
                    raise Mixed(f"event {event['id']!r} was counted before with another content")
                return False
            twins = self.db.execute("SELECT minutes FROM receipt WHERE member = ? AND started = ?", content[:2]).fetchall()
            if twins:
                if all(row["minutes"] != event["minutes"] for row in twins):
                    raise Mixed(f"event {event['id']!r} tells another length for a session that was counted before")
                return False
            self.db.execute("INSERT INTO receipt VALUES (?, ?, ?, ?)", (event["id"], *content))
            self.db.execute("UPDATE counter SET value = value + 1 WHERE name = 'sessions'")
        return True

    def total(self):
        return self.db.execute("SELECT value FROM counter WHERE name = 'sessions'").fetchone()[0]

    def doubles(self):
        """Sessions that were counted more than once before the rule changed. Nothing is corrected here."""
        found = {}
        for row in self.db.execute("SELECT event_id, member, started FROM receipt ORDER BY member, started, event_id"):
            found.setdefault((row["member"], row["started"]), []).append(row["event_id"])
        return [{"member": member, "started": started, "events": ids}
                for (member, started), ids in found.items() if len(ids) > 1]
''',
}

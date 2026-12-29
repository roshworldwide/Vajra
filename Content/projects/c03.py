"""C03 reliable job queue. The starter, the solution and the checks are in the c03_* modules next to this file."""
import hashlib

from authoring import _d, project
from projects.c01_kit import KIT, swap
from projects.c03_checks import CHECKS
from projects.c03_solution import MAINTENANCE, SOLUTION
from projects.c03_starter import FILES

COURIER_HASH = hashlib.sha256(_d(FILES["lantern/courier.py"]).encode()).hexdigest()


def check(name, world=True):
    return KIT + (CHECKS["world"] if world else "") + CHECKS[name].replace("@COURIER@", COURIER_HASH)


project(
    id="C03", kind="capstone", title="Reliable job queue", minutes=1020, timeout=30,
    prereqs=("E05-L04", "E06-L03", "E07-L03", "E08-L01", "E08-L02", "E10-L03"),
    story="""
    Lantern is an app for study clubs. When somebody finishes a session, the number on the start page goes up, a text message says "well done", and now and then a certificate comes out of a printer. The app only hands in a job. Worker computers do the rest, and they lose their power more often than anybody likes.

    The queue you inherit is a Python list. A restart empties it. The pool starts every job at once, and the counter adds one for each attempt, whether the session was counted before or not. On 17 April two members finished a session, and the start page said four.

    You will build a queue that survives power cuts, workers that share the jobs without stepping on each other, and effects that happen as often as they should. You will also learn to say honestly where that is impossible: once a text message has left the building, nobody can call it back. All of it runs in simulated time, so an evening passes in a moment and every power cut happens exactly when you want it.
    """,
    constraints="""
    - Read `docs/words.md` first. An **attempt** is something a worker does. An **effect** is something a member can see. The whole project is about the difference.
    - All worker computers share one SQLite file and nothing else. Each has its own connection from `lantern/db.py`. A connection saves every statement at once, except between `BEGIN` and `COMMIT`.
    - The clock is `lantern/clock.py`. No real waiting, no threads, no network, no random numbers without a seed.
    - `lantern/courier.py` stands for another company. You may call it, but not change it.
    - A power cut can come before any statement. The checks try them one after the other.
    - `Queue(db, clock)`, `Pool(queue, handlers, clock, size=2, name="pool")` and `Counter(db)` keep their first parameters. Each class creates the tables that it needs.
    - Python 3.9 or newer, standard library only.
    """,
    files=FILES,
    milestones=[
        dict(title="Numbers before code", kind="write", check=check("m1", world=False), brief="""
        How many workers does Lantern need? `data/day.json` has the jobs of a normal Tuesday, hour by hour, and the seconds of work for one job of each kind. Work it out with a few lines of Python or on paper, and write `docs/design.md` with these lines:

        - `Jobs in the whole day:`
        - `Hour with the most jobs:` and `Hour with the most work:` such as `07:00`. They are not the same hour.
        - `Seconds of work in that hour:` and `Workers needed in that hour:` for the hour with the most work. One worker has 3,600 seconds in an hour.
        - `Seconds until 100 jobs wait:` in the hour with the most jobs, if the queue is empty and all workers stop. Assume that the jobs come in evenly, and leave out the fraction.

        Then three cases with a job that counts a session. The counter is the one from the starter.

        | Case | What happens |
        |---|---|
        | A | The worker loses its power just before it counts. The job is given out again and all goes well |
        | B | The worker counts, and loses its power before it reports. The job is given out again and all goes well |
        | C | The worker takes the job and reports a failure before it counts. Nobody tries again |

        - `Case A attempts:` and `Case A effects:`, and the same for B and C
        - `Can the queue tell case A from case B:` yes or no
        """),
        dict(title="A queue that survives a restart", kind="build", check=check("m2"), brief="""
        Run `demo.py`. The third session is gone after the power cut. Build the smallest queue that does not lose a job.

        - `put(job_id, kind, data)` returns `"new"`. If exactly this job was handed in before, it returns `"known"` and changes nothing, also if the job is finished long ago. The same id with another kind or other data raises `Mixed`. `data` is anything that JSON can hold.
        - `claim(worker)` gives the oldest job that is ready to a worker, or `None`. The result is a dict with `id`, `kind`, `data`, `attempt` (1 for the first) and `ticket`. Every attempt has its own ticket.
        - The job then belongs to this worker for the time of its lease. `Queue(db, clock, lease=30)` sets it in seconds. A job that is claimed at second 100 is ready again at second 130 if no report came, and not at second 129.
        - `done(ticket)` returns `True` and ends the job. A ticket whose lease has ended is worth nothing: the result is `False`, even if nobody else has taken the job yet. So is a ticket that was used before.
        - `state(job_id)` is `"waiting"`, `"running"`, `"done"`, or `None` for an unknown id. When a lease ends, the job is waiting again.
        - Two computers that claim at the same moment get two different jobs.

        Decide which statements belong into one transaction before you write them.
        """),
        dict(title="Jobs that fail, and jobs that kill", kind="build", check=check("m3"), brief="""
        A printer without paper needs a pause. A job that can never work needs a person. And one kind of job is worse: it stops the whole computer, so that nobody is left to report a failure.

        - `failed(ticket, reason, final=False)`: after failure 1, 2 and 3 the job waits 10, 20 and 40 seconds. After failure 4 it is put aside, with the state `"aside"`. With `final=True` it is put aside at once.
        - A lease that ends without a report is an attempt too. The job is ready again without a pause, but after the fourth such attempt it is put aside. The reason says that no report came. `Queue(..., attempts=4)` sets the number.
        - While a job pauses, other jobs go on.
        - `aside()` lists the jobs for the person as dicts with `id`, `reason` and `attempts`, the oldest first. `release(job_id)` gives one a new start with attempt 1, and returns `True`, or `False` if it was not put aside. Tickets from before stay worthless.
        - `cancel(job_id)` returns `"cancelled"` for a job that waits, was put aside, or is cancelled already. It returns `"stopping"` for a job that runs, `"too late"` for a finished one, and `None` for an unknown id.
        - Only the worker can stop a job that runs. `stopping(ticket)` tells it whether somebody has asked. `stopped(ticket)` reports that it has stopped, and the state becomes `"cancelled"`. If the worker reports `done` instead, the effect has happened, and the state is `"done"`. After a failure or a lost report the job is cancelled and not tried again.
        - `done`, `failed` and `stopped` return `False` for a ticket that is no longer valid, and change nothing.
        """),
        dict(title="A few workers, long jobs, a full house", kind="build", check=check("m4"), brief="""
        The pool of the starter begins every job at once. Rewrite it for a computer with a fixed number of workers.

        `handler(job)` returns `(seconds, effect)`. The pool waits that long on the simulated clock and then calls `effect()`.

        - At most `size` jobs run at the same time. When one ends, the next begins. A job that is handed in while a worker is free begins within 5 seconds.
        - A certificate takes 45 seconds and a lease only 30. Add `Queue.extend(ticket)`: it starts the lease anew and returns `True`, or `False` if the job is no longer the worker's own. The pool extends the lease of a long job in time, so that nobody else gets it.
        - Just before the effect, the pool asks two questions. Is the job still ours? If not, there is no effect. Has somebody cancelled it? Then it reports `stopped`.
        - If the handler or the effect raises `TryAgain`, the attempt has failed. With `Hopeless` the job is put aside at once. Both give their text as the reason. Any other error is a failed attempt, and the reason is only the name of its class, because the text might hold something private. A kind without a handler is put aside after one attempt.
        - `stop()` takes no new jobs and finishes the running ones. `start()` goes on.
        - The queue has a limit: `Queue(..., limit=100)`. If that many jobs wait or run, `put` raises `Full` for a new job. A known job is still `"known"`.

        The check also plays the hour from 20:00 with 560 jobs on two computers with three workers in total. You have calculated whether this works.
        """),
        dict(title="The report that never arrived", kind="diagnose", check=check("m5", world=False), brief="""
        17 April. `logs/incident-0417.log` shows how two sessions became four. Before you read it to the end, cover the last column and predict the count after every line.

        Write `docs/incident-0417.md` with these lines:

        - `Count that was shown:` and `Right count:`
        - `First wrong line:` the time of the first line after which the start page showed more than had happened.
        - `Attempts in total:`
        - `Would reporting before counting help:` yes or no, and what a power cut between the two steps would do.
        - `Would a list of counted ids in memory help:` yes or no, and why. Look at 18:02:11.
        - `Smallest lasting repair:` what is stored besides the number, and what has to be saved together with what.
        - `Test that would have caught it:` the steps and the number that you expect.
        - `Prevention:` one thing that keeps this from coming back, and the role that owns it.

        The queue did nothing wrong here. Say so in the note, and say why.
        """),
        dict(title="Count once, whatever happens", kind="repair", check=check("m6"), brief="""
        Repair the counter. `count(event)` returns `True` if the number has changed, and `False` if this event was counted before.

        - Each event id raises the number once: after a restart, after a repeated delivery, and if two workers have the same event at the same moment.
        - A power cut before any statement leaves the event counted completely or not at all. The next delivery then puts it right.
        - The same id with another member, start or length is not a repetition. It raises `Mixed` and changes nothing.
        - The table with the receipts is called `receipt` and has the columns `event_id`, `member`, `started` and `minutes`, in this order. The people who write the monthly report read it.
        - A file from before the repair opens as usual. The number in it stays, also if it is wrong. Correcting it is a decision for people, and it would need its own note.

        The check plays the evening of 17 April, a power cut before each statement, two workers at every point, and 25 seeded evenings with queue, pool and counter together, in which computers lose their power between the effect and the report.
        """),
        dict(title="An effect that you cannot take back", kind="change", check=check("m7"), brief="""
        Release 1 is out, and now text messages move to the queue. In the last milestone the receipt and the effect were in one transaction. The courier is another company. No transaction reaches that far, and that is the assumption which breaks. Read `docs/courier.md` slowly.

        Write `lantern/messenger.py` with `Messenger(db, courier, clock)`:

        - `deliver(message_id, to, text)` returns `"sent"` when the courier has accepted the message. Afterwards further calls return `"sent"` without another call to the courier.
        - `NoAnswer` means that nobody knows. The state becomes `"unknown"`, and `TryAgain` is raised, so that the queue tries again. A second attempt within 24 hours must never ring the phone twice.
        - Before the courier is called, a note is on the disk. Another computer that looks at that moment sees `"unknown"`. So a power cut at any point leaves a trace of whatever may have been sent.
        - 24 hours after the first attempt the courier may have forgotten the key. If the state is still `"unknown"` then, nobody guesses: the state becomes `"person"` and `Hopeless` is raised, now and at each later attempt.
        - `settle(message_id, arrived)` ends this after somebody has asked the member. With `True` the message is `"sent"`. With `False` the next `deliver` sends it as if it were new. It returns `False` if the state was not `"person"`.
        - `Refused` leads to the state `"refused"` and to `Hopeless`, without further calls.
        - `state(message_id)` is one of these words, or `None` before the first attempt.
        - The table of the messenger holds neither phone numbers nor texts, and no error text contains one.
        """),
        dict(title="What the people on call can see", kind="build", check=check("m8"), brief="""
        At three in the morning somebody asks: is it stuck, is it full, or does it need me? Give them numbers that mean something.

        `Queue.report()` returns a dict:

        | Key | Meaning |
        |---|---|
        | `waiting`, `running`, `done`, `aside`, `cancelled` | the number of jobs in this state |
        | `attempts` | how many times a job was claimed, all together, also before a release |
        | `oldest_wait` | the longest time in seconds that a waiting job has been ready. Jobs that pause do not count. 0 if there is none |
        | `wait_p95` | the 95th percentile of the seconds from handing in to the first claim, over all jobs that were ever claimed. Sort the values and take number ⌈0.95 · n⌉. 0 if there are none |

        `Queue.log()` returns the history of all jobs, in order, as dicts with `time`, `job`, `event` and `attempt`. The events are `put` (attempt 0), `claim`, `done`, `failed`, `aside`, `cancelled`, and `late` when somebody reports `done` or `failed` with a ticket that is no longer valid. The attempt is the number the job is at. A hopeless failure is two events, `failed` and `aside`. The data of a job never appears.

        `lantern/alarms.py` has `alarms(report, limit=100)`. It returns a list with those of these names that apply, in this order:

        - `"stuck"`: the oldest wait is more than 300 seconds
        - `"nearly full"`: waiting and running jobs take 80 percent of the limit or more
        - `"aside"`: at least one job needs a person

        Notice what is missing: the report cannot say how many phones rang. Only the place where the effect happens knows that.
        """),
        dict(title="Release 2.0 and handoff", kind="release", check=check("m9"), brief="""
        Release 2.0 goes to the people who will be on call. They did not build it.

        **Tests.** `python3 -m unittest discover -s tests` runs from a clean folder and passes, with at least 8 tests. The check tries them on two copies: one with a courier that forgets its keys at once, one with the counter from before 17 April. In both, at least one of your tests must fail.

        **Page.** `docs/handoff.md` has these lines:

        - `Promise of the queue:`, `Promise of the counter:` and `Promise of the messages:` how often each thing happens, and what makes it true. Promise nothing that you cannot keep.
        - `Attempts before a job is put aside:` and `Pauses between attempts in seconds:`
        - `Alarm stuck:`, `Alarm nearly full:`, `Alarm aside:` and `Message in state person:` what to do, with the calls that are needed
        - `Way back:` how to return to the old version, and which old fault comes back with it
        - `Limit:` at least two such lines, each with something that the system does not do
        """),
    ],
    solution=SOLUTION,
    design_choices="""
    **When does the queue forget a job?**

    - *When it gives the job out.* Nothing is ever done twice. The cost: every power cut loses the job in the worker's hands, and nobody notices.
    - *When the worker reports the end.* Nothing is lost. The cost: some jobs are done twice, and each effect has to cope with that.

    There is no third choice called "exactly once". The report itself can get lost, and then the queue has to guess. This project takes the second way, and moves the question to the place where the effect happens.

    **How does an effect cope with a repetition?**

    - *A receipt in the same transaction.* Exact, cheap, and only possible if the effect lives in the same database.
    - *A key that the other side remembers.* Works across companies, for as long as they remember. You depend on a promise in somebody else's contract.
    - *An effect that may be repeated.* Setting a value to 5 twice is harmless, adding 1 twice is not. If you can turn the second into the first, you need no receipts.
    - *A person.* Slow and expensive, and for the rare case that remains it is the only honest answer.

    **A long lease or many short ones?** With a lease of ten minutes no certificate is given out twice, but after a power cut each job waits ten minutes. A short lease that the worker extends finds dead computers fast. The cost is more writing, and a worker whose extension comes too late has to give up its job.

    **What happens above the limit?** A queue without a limit hides the problem until the members have waited for an hour. Refusing with `Full` is unfriendly and honest, and the app can react. Throwing away the oldest jobs fits numbers that are out of date soon anyway. It does not fit certificates.

    **Why SQLite?** One file gives transactions, order and survival. A separate message service takes more load and more computers. It has to be run by somebody, and a transaction with the counter is no longer possible.
    """,
    debugging="""
    - **"Given a power cut before statement 4."** Print every statement with a number, with `db.set_trace_callback(print)`. Look at what is already saved before number 4, and ask whether the file makes sense at this moment.
    - **`database is locked`.** Somebody holds a transaction. Look for a `BEGIN` without an end after an error, or for a call to the outside in the middle of a transaction.
    - **A job is done twice, but only sometimes.** Print time, job, attempt and ticket at each claim. If the second claim comes exactly 30 seconds after the first, the lease ended while the worker was still busy.
    - **The number is right and the report is wrong, or the other way round.** Decide first whether you are looking at attempts or at effects. They have different sources.
    - **A test never ends.** In simulated time something plans itself again at the same second. Every repeated action must be planned for a later time.
    """,
    refactor="""
    Every public method of the queue begins in the same way: open a transaction, deal with the leases that have ended, find the job. Write this down once. A method that forgets the second step works in nearly every test and fails at night.

    Then look at the states. Draw the arrows between waiting, running, done, aside and cancelled, and write the method next to each arrow. An arrow without a method, or a method without an arrow, is a question for you. Keep the drawing in the docs, it is the shortest description of the queue.
    """,
    extensions=[
        "**Urgent jobs.** Some jobs may overtake others. Make sure that an ordinary job still runs within an hour if urgent ones never stop coming.",
        "**One member at a time.** Two jobs of the same member never run together and keep their order, while jobs of different members run side by side.",
        "**Tidying up.** Finished jobs are removed after 30 days. What happens if the app hands in a job again that was removed? Decide, and write it into the handoff.",
        "**A dashboard in text.** Print the last 60 minutes of a simulated evening as bars: jobs coming in, jobs finished, oldest wait. Find the minute in which one more worker would have helped.",
        "**The queue in another language.** Write the claim with its lease in Swift, C++ or Rust against the same SQLite file, and let a Python pool and the new worker share the jobs.",
    ],
    rubric={
        "requirements": "The design note separates the hour with the most jobs from the hour with the most work, and attempts from effects. The promises in the handoff are neither too large nor too small.",
        "correctness": "No power cut and no order of two workers loses a job or changes the number twice. A late report never changes a job that belongs to somebody else.",
        "testing": "The learner's tests fail with a courier that forgets and with the old counter. Power cuts are tried at every statement and not only at one that seemed interesting.",
        "design": "The queue knows nothing about counters or couriers. The protection against repetition lives where the effect happens, and the learner can say why.",
        "reliability": "Jobs that kill their computer are put aside. The limit, the pauses and the end of a lease behave exactly at their boundary seconds. Unknown stays unknown until somebody knows.",
        "performance": "The learner can derive the number of workers from the hardest hour and explain why the average of the day misleads. They can name the first thing that slows down when the file grows.",
        "communication": "A person on call can act on every alarm without reading code. The incident note clears the queue, explains the counter, and blames nobody.",
    },
    wrong=[
        ("ends a job when it is given out, so a power cut loses it", swap(SOLUTION, "lantern/queue.py", (
            'self._set(row["id"], state="running", attempts=attempt,', 'self._set(row["id"], state="done", attempts=attempt,'))),
        ("gives a job that never reports out again for ever", swap(SOLUTION, "lantern/queue.py", (
            """            elif row["attempts"] >= self.attempts:
                self._end(row["id"], "aside", "no report")
""", ""))),
        ("does not extend the lease of long jobs", swap(SOLUTION, "lantern/pool.py", (
            "        self.running[ticket] = job\n", "        self.running[ticket] = job\n        self.queue.extend(ticket)\n"),
            ("lambda: self._finish(ticket, effect))\n        self._plan_beat(ticket)\n", "lambda: self._finish(ticket, effect))\n"))),
        ("saves the receipt first and the number in a second step", swap(SOLUTION, "lantern/counter.py", (
            """            self.db.execute("UPDATE counter SET value = value + 1 WHERE name = 'sessions'")
        return True
""", """        self.db.execute("UPDATE counter SET value = value + 1 WHERE name = 'sessions'")
        return True
"""))),
        ("remembers the counted ids only in memory", swap(SOLUTION, "lantern/counter.py", (
            '            known = self.db.execute("SELECT member, started, minutes FROM receipt WHERE event_id = ?", (event["id"],)).fetchone()\n',
            '            known = self.__dict__.setdefault("seen", {}).get(event["id"])\n            self.seen.setdefault(event["id"], content)\n'),
            ('self.db.execute("INSERT INTO receipt VALUES', 'self.db.execute("INSERT OR REPLACE INTO receipt VALUES'))),
        ("uses a new key for each attempt at a message", swap(SOLUTION, "lantern/messenger.py", (
            "self.courier.send(message_id, to, text)", 'self.courier.send(f"{message_id}-{self.clock.now}", to, text)'))),
        ("sends again after a day, because the courier says that the key is unknown", swap(SOLUTION, "lantern/messenger.py", (
            ' or self.clock.now - row["first_try"] >= REMEMBERED:', ":"))),
    ],
    maintenance=dict(check=check("maint"), solution=MAINTENANCE, brief="""
    In May the start page is wrong again, by a little. The queue and the receipts work. The cause is a new version of the phone app: after it is installed again, it sends the last sessions once more, **with new ids**. So one session can arrive as `e1` and as `e2`.

    Until now the id decided what is "the same". That rule is no longer right. Before you write code, decide what really makes a session. The people who own the app have confirmed: nobody can start two sessions at the same minute. Two members can.

    - The same member and the same start is the same session, whatever the id says. It is counted once, and further events for it return `False`. This also holds if two workers have the two ids at the same moment.
    - If the length differs from what was counted for this session, nobody guesses: `Mixed`, and no change.
    - An id that comes back with other content still raises `Mixed`.
    - Files of release 2.0 must open. Some already hold two receipts for one session. Opening such a file changes neither the number nor the receipts.
    - `Counter.doubles()` lists the sessions that were counted more than once in the past, so that people can decide. Each entry is a dict with `member`, `started` and `events`, the sorted ids. The list is sorted by member and then by start. A session that was counted once does not appear, even if a second id for it was refused later.
    """),
)

"""E05 lab X05: bounded shutdown of a job pool."""
from authoring import lab
from strands.e05_harness import HARNESS

JOBS = r'''
"""What a background job looks like.

A job is a generator. Each `next(job)` does one tick of work and stops at a pause:

    yield          a safe pause. The job may be told to stop here.
    yield BUSY     the job is halfway through something that must not be cut,
                   for example two writes that belong together.

A job is told to stop with `job.throw(Cancelled())`. It may end at once, or catch
Cancelled and use a few more ticks to tidy up. A bad job ignores it.
"""


class Cancelled(Exception):
    pass


BUSY = "busy"
'''

POOL_HEAD = r'''
"""Runs the photo backup's background jobs, a few at a time.

`shutdown(grace, cleanup)` is called when the user quits. Its rules:

 1. From the call on, submit() returns False, even for a job that calls it from
    inside its own step.
 2. Waiting jobs are never started. They are reported as "not_started".
 3. Running jobs continue for at most `grace` ticks. Return early if none is left.
 4. Every job still there is then told to stop, exactly once, as soon as it is at
    a safe pause. Telling it costs no tick. A job at a BUSY pause keeps working
    on `cleanup` ticks until it reaches a safe pause or ends. If the last cleanup
    tick takes it to a safe pause, it is still told.
 5. After being told, a job may use what is left of the `cleanup` ticks.
 6. Whatever remains then is "abandoned" and never gets another step.
 7. The report has every accepted job in exactly one list. A job that ends before
    it was told to stop is "finished", or "failed" if it raised an exception. A
    job that ends after it was told is "cancelled", however it ends.
 8. A second call returns the same report and runs nothing.

One tick gives every job that is still there at most one `next`.
"""
from collections import deque
'''

POOL_V1 = POOL_HEAD + r'''

class Pool:
    def __init__(self, workers, backlog):
        self.workers = workers
        self.backlog = backlog
        self.waiting = deque()      # (name, job) pairs that have no worker yet
        self.running = []           # (name, job) pairs that had at least one step
        self.report = {"finished": [], "failed": [], "cancelled": [], "not_started": [], "abandoned": []}

    def submit(self, name, job):
        """Accept the job and return True, or return False if the line is full."""
        if len(self.waiting) >= self.backlog:
            return False
        self.waiting.append((name, job))
        return True

    def tick(self):
        """Give free workers a waiting job, then give every running job one step."""
        while self.waiting and len(self.running) < self.workers:
            self.running.append(self.waiting.popleft())
        for entry in list(self.running):
            name, job = entry
            try:
                next(job)
            except StopIteration:
                self.running.remove(entry)
                self.report["finished"].append(name)
            except Exception:
                self.running.remove(entry)
                self.report["failed"].append(name)

    def shutdown(self, grace, cleanup):
        while self.running or self.waiting:
            self.tick()
        return self.report
'''

POOL_SOL = POOL_HEAD + r'''
from jobs import BUSY, Cancelled


class Entry:
    """One accepted job and what the pool knows about it."""

    def __init__(self, name, job):
        self.name = name
        self.job = job
        self.pause = None       # the value of its last yield
        self.told = False       # has it been told to stop?


class Pool:
    def __init__(self, workers, backlog):
        self.workers = workers
        self.backlog = backlog
        self.waiting = deque()
        self.running = []
        self.closing = False
        self.report = {"finished": [], "failed": [], "cancelled": [], "not_started": [], "abandoned": []}

    def submit(self, name, job):
        if self.closing or len(self.waiting) >= self.backlog:
            return False
        self.waiting.append(Entry(name, job))
        return True

    def tick(self):
        while self.waiting and len(self.running) < self.workers:
            self.running.append(self.waiting.popleft())
        self._step_all()

    def _step_all(self):
        for entry in list(self.running):
            self._advance(entry, lambda: next(entry.job))

    def _advance(self, entry, action):
        """Run `action` on one job and file the job in the report if it ended."""
        try:
            entry.pause = action()
            return
        except StopIteration:
            outcome = "finished"
        except Exception:
            outcome = "failed"
        self.running.remove(entry)
        self.report["cancelled" if entry.told else outcome].append(entry.name)

    def _tell_to_stop(self):
        for entry in list(self.running):
            if not entry.told and entry.pause != BUSY:
                entry.told = True
                self._advance(entry, lambda: entry.job.throw(Cancelled()))

    def shutdown(self, grace, cleanup):
        if self.closing:
            return self.report
        self.closing = True
        self.report["not_started"] += [entry.name for entry in self.waiting]
        self.waiting.clear()
        for _ in range(grace):
            if not self.running:
                break
            self._step_all()
        self._tell_to_stop()
        for _ in range(cleanup):
            if not self.running:
                break
            self._step_all()
            self._tell_to_stop()
        self.report["abandoned"] += [entry.name for entry in self.running]
        return self.report
'''

POOL_CHECK = r'''
jobs, pool_mod = use("jobs"), use("pool")
Cancelled, BUSY, Pool = jobs.Cancelled, jobs.BUSY, pool_mod.Pool

class RanTooLong(BaseException):
    pass

class Job:
    """Follows a script and writes down what the pool does to it.

    '.' safe pause   'B' busy pause   '!' raise an error   '*' safe pauses for ever
    '#' busy pauses for ever   end of script: the job ends
    `after` is the script used once it is told to stop. None means it ignores that.
    """
    def __init__(self, script, after=""):
        self.script, self.after = script, after
        self.paused, self.ended = None, False
        self.steps = self.told = self.cut = 0

    def _play(self):
        if self.ended or not self.script:
            self.ended = True
            raise StopIteration
        mark = self.script[0]
        if mark not in "*#":
            self.script = self.script[1:]
        if mark == "!":
            self.ended = True
            raise ValueError("bad photo")
        self.paused = BUSY if mark in "B#" else None
        return self.paused

    def __iter__(self):
        return self

    def __next__(self):
        self.steps += 1
        if self.steps > 300:
            raise RanTooLong("a job was still being run after 300 steps")
        return self._play()

    def send(self, value):
        return next(self)

    def throw(self, *what):
        self.told += 1
        self.cut += self.paused == BUSY
        if self.after is not None:
            if self.after == "":
                self.ended = True
                raise Cancelled()
            self.script = self.after
        return self._play()

    def close(self):
        self.ended = True

def lists(report):
    return {k: sorted(v) for k, v in report.items() if k in ("finished", "failed", "cancelled", "not_started", "abandoned")}

def want(**given):
    return {k: sorted(given.get(k, [])) for k in ("finished", "failed", "cancelled", "not_started", "abandoned")}

def compare(report, expected):
    got = lists(report)
    if got != expected:
        return "expected " + str({k: v for k, v in expected.items() if v}) + ", got " + str({k: v for k, v in got.items() if v})
'''

lab(
    id="E05-X05", slot="unassisted", title="Quit means quit", family="e05-bounded-shutdown", skill="bounded-shutdown", minutes=70,
    objective="Stop a pool of background jobs within a fixed amount of work, without cutting a write in half or losing track of a job.",
    ticket="""
    People who choose Quit in the photo backup app wait minutes for it to close. One job watches a folder and never ends, so some people wait for ever and then force the app to stop. Forcing it has cut the photo index in half twice, because one job was between two writes that belong together.

    `shutdown` in `pool.py` just keeps working until everything is done. The team has agreed on eight rules, written at the top of that file. Implement them in `pool.py`. Submitting and running jobs before the shutdown must behave as today, including the order in which jobs start and the limit on waiting jobs. There are no threads and no clock: one tick is one round of work, so every test can count exactly.
    """,
    files={
        "jobs.py": JOBS, "pool.py": POOL_V1,
        "demo.py": r'''
"""Three ordinary jobs. Try grace and cleanup values and read the report."""
from jobs import BUSY, Cancelled
from pool import Pool


def upload(photo, parts):
    for part in range(parts):
        print(f"  {photo}: part {part + 1} of {parts}")
        yield


def watch_folder():
    try:
        while True:
            yield
    except Cancelled:
        print("  watcher: closing the folder")
        yield


def update_index():
    print("  index: first write")
    yield BUSY
    print("  index: second write")
    yield


if __name__ == "__main__":
    pool = Pool(workers=2, backlog=5)
    pool.submit("lake.jpg", upload("lake.jpg", 3))
    pool.submit("index", update_index())
    pool.submit("dog.jpg", upload("dog.jpg", 2))
    # Add watch_folder() once your shutdown is bounded.
    pool.tick()
    print(pool.shutdown(grace=1, cleanup=3))
''',
    },
    editable=["pool.py"],
    visible=HARNESS + POOL_CHECK + r'''
@case("a running job may finish during the grace period")
def _():
    p, a = Pool(2, 5), Job("...")
    p.submit("a", a)
    p.tick()
    return compare(p.shutdown(5, 2), want(finished=["a"]))

@case("an endless job is told to stop, once")
def _():
    p, a = Pool(2, 5), Job("*")
    p.submit("watch", a)
    p.tick()
    why = compare(p.shutdown(3, 2), want(cancelled=["watch"]))
    return why or (None if a.told == 1 else f"it was told {a.told} times")

@case("waiting jobs are never started")
def _():
    p, a, b = Pool(1, 5), Job("..."), Job("...")
    p.submit("a", a)
    p.submit("b", b)
    p.tick()
    why = compare(p.shutdown(9, 2), want(finished=["a"], not_started=["b"]))
    return why or (None if b.steps == 0 else "job b was started during the shutdown")

@case("a job that ignores the request is abandoned")
def _():
    p, a = Pool(1, 5), Job("*", after=None)
    p.submit("deaf", a)
    p.tick()
    return compare(p.shutdown(2, 3), want(abandoned=["deaf"]))

done()
''',
    heldout=HARNESS + POOL_CHECK + r'''
import random

@case("ordinary work before a shutdown is unchanged")
def _():
    p = Pool(2, 2)
    a, b, c = Job("."), Job("!"), Job("..")
    got = [p.submit("a", a), p.submit("b", b), p.submit("c", c)]
    if got != [True, True, False]:
        return f"with 2 places the three submits returned {got}"
    p.tick()
    if not p.submit("c", c):
        return "a place in the line was free after a tick, but submit refused"
    p.tick()
    p.tick()
    return compare(p.shutdown(5, 5), want(finished=["a", "c"], failed=["b"]))

@case("a busy job is not told until it is safe")
def _():
    p, a = Pool(1, 1), Job("BBB.*")
    p.submit("index", a)
    p.tick()
    why = compare(p.shutdown(0, 5), want(cancelled=["index"]))
    if a.cut:
        return "Cancelled was thrown at a BUSY pause"
    return why or (None if a.told == 1 else f"it was told {a.told} times")

@case("a busy job that gets safe on the last cleanup tick is still told")
def _():
    p, a = Pool(1, 1), Job("BB.*")
    p.submit("index", a)
    p.tick()
    return compare(p.shutdown(0, 2), want(cancelled=["index"]))

@case("a job that stays busy for ever is abandoned without being cut")
def _():
    p, a = Pool(1, 1), Job("#")
    p.submit("index", a)
    p.tick()
    why = compare(p.shutdown(2, 4), want(abandoned=["index"]))
    if a.told:
        return "it was told to stop at a BUSY pause"
    return why or (None if a.steps <= 7 else f"it got {a.steps} steps, the limit is 1 + 2 + 4")

@case("a busy job that ends by itself during cleanup keeps its own outcome")
def _():
    p, a, b = Pool(2, 2), Job("BB"), Job("BB!")
    p.submit("a", a)
    p.submit("b", b)
    p.tick()
    return compare(p.shutdown(0, 6), want(finished=["a"], failed=["b"]))

@case("a job that ends after being told is cancelled, even if it crashes while tidying")
def _():
    p = Pool(3, 3)
    for n, after in (("quiet", "."), ("crash", ".!"), ("crash at once", "!")):
        p.submit(n, Job("*", after=after))
    p.tick()
    return compare(p.shutdown(1, 5), want(cancelled=["quiet", "crash", "crash at once"]))

@case("a job cannot slip new work in during the shutdown")
def _():
    p = Pool(2, 9)
    answers = []
    late = Job("...")
    def sneaky():
        yield
        while True:
            answers.append(p.submit("late", late))
            try:
                yield
            except Cancelled:
                answers.append(p.submit("late", late))
                return
    p.submit("sneaky", sneaky())
    p.tick()
    why = compare(p.shutdown(2, 2), want(cancelled=["sneaky"]))
    if any(answers):
        return f"submit returned {answers} during the shutdown"
    if p.submit("later", Job(".")):
        return "submit returned True after the shutdown"
    return why or (None if late.steps == 0 else "the late job was run")

@case("no grace and no cleanup still tells every safe job")
def _():
    p, a, b = Pool(2, 2), Job("*"), Job("*", after="..")
    p.submit("a", a)
    p.submit("b", b)
    p.tick()
    why = compare(p.shutdown(0, 0), want(cancelled=["a"], abandoned=["b"]))
    return why or (None if a.steps == b.steps == 1 else f"steps were {a.steps} and {b.steps}, expected 1 and 1")

@case("a second call changes nothing")
def _():
    p, a = Pool(1, 3), Job("*", after=None)
    p.submit("deaf", a)
    p.submit("waiting", Job("."))
    p.tick()
    first = lists(p.shutdown(1, 1))
    steps, told = a.steps, a.told
    second = lists(p.shutdown(50, 50))
    if first != second:
        return f"first {first}, second {second}"
    if (a.steps, a.told) != (steps, told):
        return "the abandoned job was touched again"

def fate(script, after, grace, cleanup):
    """What must happen to one job, worked out alone. Every job got one tick first."""
    j = Job(script, after)
    told = False
    for turn in range(1 + grace + cleanup + 1):
        if turn > grace and not told and j.paused != BUSY:
            told = True
            try:
                j.throw(Cancelled())
            except BaseException:
                return "cancelled"
        if turn == 1 + grace + cleanup:
            return "abandoned"
        try:
            next(j)
        except StopIteration:
            return "cancelled" if told else "finished"
        except ValueError:
            return "cancelled" if told else "failed"

@case("600 random pools: every accepted job lands in the right list")
def _():
    rng = random.Random(55)
    for round_ in range(600):
        workers, grace, cleanup = rng.randint(1, 4), rng.randint(0, 4), rng.randint(0, 4)
        p, expected, made = Pool(workers, 6), want(), []
        for k in range(rng.randint(1, 6)):
            script = "".join(rng.choice("..B") for _i in range(rng.randint(0, 6))) + rng.choice(["", "", "!", "*", "#"])
            after = rng.choice([None, "", ".", "..", "B.", ".!", "...", "*"])
            j = Job(script, after)
            p.submit(f"j{k}", j)
            made.append(j)
            expected["not_started" if k >= workers else fate(script, after, grace, cleanup)].append(f"j{k}")
        p.tick()
        why = compare(p.shutdown(grace, cleanup), {k: sorted(v) for k, v in expected.items()})
        if why:
            return f"round {round_}, workers {workers}, grace {grace}, cleanup {cleanup}: {why}"
        for k, j in enumerate(made):
            if j.steps > 1 + grace + cleanup:
                return f"round {round_}: job j{k} got {j.steps} steps, limit {1 + grace + cleanup}"
            if j.told > 1:
                return f"round {round_}: job j{k} was told {j.told} times"

done()
''',
    solution={"pool.py": POOL_SOL},
    wrong=[
        ("tells busy jobs to stop as well", {"pool.py": POOL_SOL.replace("if not entry.told and entry.pause != BUSY:", "if not entry.told:")}),
        ("closes the door only after the shutdown is over", {"pool.py": POOL_SOL.replace(
            '        self.closing = True\n        self.report["not_started"]', '        self.report["not_started"]').replace(
            "for entry in self.running]\n        return", "for entry in self.running]\n        self.closing = True\n        return")}),
        ("reports a job that ends quietly as finished", {"pool.py": POOL_SOL.replace(
            '"cancelled" if entry.told else outcome', '"cancelled" if entry.told and outcome == "failed" else outcome')}),
    ],
    hints=[
        "Give each job two facts of its own: the value of its last pause, and whether it was already told to stop.",
        "Write one helper that does something to a job, either `next` or `throw`, and files the job in the report if it ended. Both ways can end a job.",
        "Order the shutdown like this: close the door, empty the line, grace ticks, tell, cleanup ticks. After each cleanup tick, tell the jobs that have just become safe.",
        "With `cleanup=1`, a job goes from busy to safe in that only tick. Does your loop still tell it, or does it leave first?",
        "For rule 7, decide the list from *whether the job was told*, not from the kind of exception that ended it.",
    ],
    notes="""
    The bound is the point: no job gets more than grace + cleanup further steps, and nothing the job does can extend that. Good solutions make this visible with two counted loops. One loop with a phase variable is equally good.

    Typical defects: the flag that refuses new work is set too late, so a job adds work during the shutdown; Cancelled is thrown at a BUSY pause; a job that catches Cancelled and returns is reported as finished, which would tell the user that an incomplete upload is complete. Python runs `finally` blocks when it deletes an unfinished generator, so an abandoned real job may still execute a little code. An operating system faces the same three stages with processes: ask, wait, force.

    Judge the report as carefully as the stopping. The next start of the app relies on it to resume `not_started`, `cancelled` and `abandoned` work.
    """,
    dims=["requirements", "correctness", "reliability", "design"], prereqs=("E05-L03",),
    failure_injection="Jobs that never end, ignore the request, crash while tidying, stay busy, or submit new work during the shutdown.",
    recovery="Jobs listed as not_started, cancelled or abandoned are queued again at the next start. A finished job is not.",
    change_request="Some jobs now depend on others: an upload must not be cancelled before its thumbnail job has ended. Decide what the grace period means for the pair and write the rule before the code.",
)

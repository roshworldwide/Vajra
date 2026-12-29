"""C03 job queue: one check per milestone, and one for the maintenance ticket. Registers nothing."""

CHECKS = {
    "m1": r'''
DOC = "docs/design.md"

def number(name):
    m = re.search(r"\d[\d,]*", fact(DOC, name))
    return int(m[0].replace(",", "")) if m else None

def hour(name):
    m = re.search(r"(\d{1,2}):?(\d\d)?", fact(DOC, name))
    return int(m[1]) if m else None

@case("the day is added up")
def _():
    same("data/day.json, 'Jobs in the whole day'", 5717, number("Jobs in the whole day"))

@case("most jobs and most work are two different hours")
def _():
    same("data/day.json, 'Hour with the most jobs'", 18, hour("Hour with the most jobs"))
    same("data/day.json, 'Hour with the most work' (jobs of each kind times their seconds)", 20, hour("Hour with the most work"))
    same("'Seconds of work in that hour'", 8400, number("Seconds of work in that hour"))

@case("the number of workers fits the hardest hour")
def _():
    same("the seconds of work in the hardest hour, and one worker who has 3,600 seconds in an hour, 'Workers needed in that hour'", 3, number("Workers needed in that hour"))

@case("the time until the queue is full is known")
def _():
    got = number("Seconds until 100 jobs wait")
    if got not in (290, 291):
        return f"given the hour with the most jobs, no worker at all and an empty queue, expected 290 seconds for 100 jobs, received {got}"

@case("attempts and effects are counted separately")
def _():
    for name, attempts, effects in (("A", 2, 1), ("B", 2, 2), ("C", 1, 0)):
        same(f"case {name}, attempts and effects", (attempts, effects), (number(f"Case {name} attempts"), number(f"Case {name} effects")))

@case("what the queue cannot know is written down")
def _():
    same("'Can the queue tell case A from case B'", "no", re.split(r"[ ,;(]", fact(DOC, "Can the queue tell case A from case B"))[0])

done()
''',
    "m2": r'''
Queue = use("lantern.queue").Queue

@case("jobs survive a restart, in their order")
def _():
    path, clock = new_file(), Clock()
    db = connect(path)
    q = Queue(db, clock)
    data = {"member": "ana", "minutes": 30, "tags": ["maths", None]}
    for name in ("b", "a", "c"):
        same(f"handing in {name}", "new", q.put(name, "count", data))
    db.close()
    q = Queue(connect(path), clock)
    got = [q.claim("w") for _n in range(3)]
    same("three jobs, a restart, three claims", ["b", "a", "c"], [j and j["id"] for j in got])
    same("the fields of the first job", ("count", data, 1), (got[0]["kind"], got[0]["data"], got[0]["attempt"]))
    same("a fourth claim", None, q.claim("w"))

@case("handing in the same job twice is harmless")
def _():
    path, clock = new_file(), Clock()
    q = Queue(connect(path), clock)
    q.put("a", "count", {"x": 1, "y": 2})
    same("the same job again, with the keys in another order", "known", q.put("a", "count", {"y": 2, "x": 1}))
    refuses("the id 'a' with other data", errors.Mixed, lambda: q.put("a", "count", {"x": 1, "y": 3}))
    refuses("the id 'a' with another kind", errors.Mixed, lambda: q.put("a", "print", {"x": 1, "y": 2}))
    job = q.claim("w")
    same("claims after that", (1, None), (job["data"]["x"], q.claim("w")))
    q.done(job["ticket"])
    same("the same job after it was finished", ("known", None), (q.put("a", "count", {"x": 1, "y": 2}), q.claim("w")))

@case("a job without a report is given out again after 30 seconds")
def _():
    clock = Clock(100)
    q = Queue(connect(new_file()), clock)
    q.put("a", "count", {})
    first = q.claim("w1")
    clock.run_until(129)
    same("29 seconds after the claim, another claim", None, q.claim("w2"))
    clock.run_until(130)
    second = q.claim("w2")
    same("30 seconds after the claim, id and attempt", ("a", 2), (second["id"], second["attempt"]) if second else None)
    if first["ticket"] == second["ticket"]:
        return f"given two attempts of one job, expected two different tickets, received {first['ticket']!r} twice"

@case("a report with an old ticket is worth nothing")
def _():
    clock = Clock()
    q = Queue(connect(new_file()), clock)
    q.put("a", "count", {})
    first = q.claim("w1")
    clock.run_until(30)
    same("a report exactly when the lease has ended", False, q.done(first["ticket"]))
    second = q.claim("w2")
    same("a late report while somebody else has the job", (False, "running"), (q.done(first["ticket"]), q.state("a")))
    same("the report of the new owner, the state, and a second report", (True, "done", False), (q.done(second["ticket"]), q.state("a"), q.done(second["ticket"])))
    clock.run_until(500)
    same("a claim long after the end", None, q.claim("w3"))
    same("a ticket that never existed", False, q.done("nonsense"))

@case("the length of the lease can be chosen")
def _():
    clock = Clock()
    q = Queue(connect(new_file()), clock, lease=5)
    q.put("a", "count", {})
    q.claim("w")
    clock.run_until(4)
    before = q.claim("w")
    clock.run_until(5)
    same("lease=5, claims after 4 and after 5 seconds", (None, "a"), (before, (q.claim("w") or {}).get("id")))

@case("the state of a job in one word")
def _():
    clock = Clock()
    q = Queue(connect(new_file()), clock)
    same("a job that nobody has handed in", None, q.state("a"))
    q.put("a", "count", {})
    seen = [q.state("a")]
    q.claim("w")
    seen.append(q.state("a"))
    clock.run_until(30)
    seen.append(q.state("a"))
    q.done(q.claim("w")["ticket"])
    same("handed in, claimed, lease ended, claimed and finished", ["waiting", "running", "waiting", "done"], seen + [q.state("a")])

@case("two computers never get the same job")
def _():
    n, reached = 1, True
    while reached and n < 40:
        path, clock = new_file(), Clock()
        q = Queue(connect(path), clock)
        q.put("a", "count", {})
        q.put("b", "count", {})
        def take(db):
            return (Queue(db, clock).claim("w") or {}).get("id")
        a, b, reached = meanwhile(path, n, take, take)
        same(f"a second computer claims just before statement {n} of the first, the two jobs", ["a", "b"], sorted(map(str, (a, b))))
        n += 1

@case("a power cut at any statement loses no job")
def _():
    for work, given in ((lambda q: q.put("b", "count", {"n": 2}), "handing in b"), (lambda q: q.claim("w"), "claiming a"),
                        (lambda q: q.done(q.claim("w")["ticket"]), "claiming and finishing a")):
        for n in range(1, 40):
            path, clock = new_file(), Clock()
            Queue(connect(path), clock).put("a", "count", {"n": 1})
            finished = cut(path, n, lambda db: work(Queue(db, clock)))
            clock.run_until(30)
            q = Queue(connect(path), clock)
            q.put("b", "count", {"n": 2})
            seen = []
            for _n in range(3):
                job = q.claim("w")
                if job:
                    seen.append(job["id"])
                    q.done(job["ticket"])
            want = ["b"] if finished and "finishing" in given else ["a", "b"]
            if seen != want and not (not finished and "finishing" in given and seen == ["b"]):
                return f"given a power cut before statement {n} of {given}, expected {want} to be worked on afterwards, received {seen}"
            if finished:
                break

done()
''',
    "m3": r'''
Queue = use("lantern.queue").Queue

def office(**options):
    path, clock = new_file(), Clock()
    q = Queue(connect(path), clock, **options)
    q.put("a", "count", {})
    return path, clock, q

@case("the pauses are 10, 20 and 40 seconds")
def _():
    path, clock, q = office()
    for attempt, pause in ((1, 10), (2, 20), (3, 40)):
        job = q.claim("w")
        same(f"attempt {attempt}, id and attempt", ("a", attempt), (job["id"], job["attempt"]) if job else None)
        same("the report of a failure", True, q.failed(job["ticket"], "no paper"))
        clock.run_until(clock.now + pause - 1)
        same(f"{pause - 1} seconds after failure {attempt}, a claim and the state", (None, "waiting"), (q.claim("w"), q.state("a")))
        clock.run_until(clock.now + 1)
    same(f"70 seconds of pauses, the next attempt", 4, (q.claim("w") or {}).get("attempt"))

@case("after four attempts a person has to look")
def _():
    path, clock, q = office()
    for n in range(4):
        job = q.claim("w")
        q.failed(job["ticket"], f"no paper, attempt {n + 1}")
        clock.run_until(clock.now + 100)
    same("four failures, a claim and the state", (None, "aside"), (q.claim("w"), q.state("a")))
    same("the list for the person", [{"id": "a", "reason": "no paper, attempt 4", "attempts": 4}], [dict(x) for x in q.aside()])

@case("a job that stops every computer is put aside too")
def _():
    path, clock, q = office()
    q.put("b", "count", {})
    for n in range(4):
        same(f"attempt {n + 1}, the job", "a", (q.claim("w") or {}).get("id"))
        clock.run_until(30 * (n + 1))
    same("four leases that ended without a report, the next job and the state of a", ("b", "aside"), ((q.claim("w") or {}).get("id"), q.state("a")))
    entry = (q.aside() or [{}])[0]
    if not entry.get("reason"):
        return f"given a job that was put aside because no report came, expected a reason, received {entry}"

@case("a hopeless job is put aside at once")
def _():
    path, clock, q = office()
    same("a failure with final=True", True, q.failed(q.claim("w")["ticket"], "no such printer", final=True))
    same("state, reason and attempts", ("aside", "no such printer", 1), (q.state("a"), q.aside()[0]["reason"], q.aside()[0]["attempts"]))

@case("one bad job does not hold up the others")
def _():
    path, clock, q = office()
    for name in ("b", "c"):
        q.put(name, "count", {})
    q.failed(q.claim("w")["ticket"], "no paper")
    same("a waits after a failure, the next two claims", ["b", "c"], [q.claim("w")["id"], q.claim("w")["id"]])

@case("a released job gets a new start")
def _():
    path, clock, q = office()
    old = q.claim("w")
    q.failed(old["ticket"], "no paper", final=True)
    same("releasing a job that was put aside, and once more", (True, False), (q.release("a"), q.release("a")))
    same("releasing an unknown job", False, q.release("x"))
    job = q.claim("w")
    same("the next claim, id and attempt", ("a", 1), (job["id"], job["attempt"]) if job else None)
    same("the ticket from before the release", False, q.done(old["ticket"]))
    q.failed(job["ticket"], "again")
    clock.run_until(10)
    same("the pause after the release starts at 10 seconds again", 2, (q.claim("w") or {}).get("attempt"))
    same("the list of jobs that were put aside", [], q.aside())

@case("cancelling depends on where the job is")
def _():
    path, clock, q = office()
    same("cancelling a waiting job, twice", ("cancelled", "cancelled"), (q.cancel("a"), q.cancel("a")))
    same("a claim, the state, and handing it in again", (None, "cancelled", "known"), (q.claim("w"), q.state("a"), q.put("a", "count", {})))
    q.put("b", "count", {})
    q.done(q.claim("w")["ticket"])
    same("cancelling a finished job, its state", ("too late", "done"), (q.cancel("b"), q.state("b")))
    q.put("c", "count", {})
    q.failed(q.claim("w")["ticket"], "x", final=True)
    same("cancelling a job that was put aside", ("cancelled", []), (q.cancel("c"), q.aside()))
    same("cancelling an unknown job", None, q.cancel("x"))

@case("a running job stops only when its worker agrees")
def _():
    path, clock, q = office()
    job = q.claim("w")
    same("before anybody asks", False, q.stopping(job["ticket"]))
    same("cancelling a running job, the state, and what the worker is told", ("stopping", "running", True), (q.cancel("a"), q.state("a"), q.stopping(job["ticket"])))
    same("the worker has stopped", (True, "cancelled", None), (q.stopped(job["ticket"]), q.state("a"), q.claim("w")))
    q.put("b", "count", {})
    job = q.claim("w")
    q.cancel("b")
    same("the effect was faster than the wish, the report and the state", (True, "done"), (q.done(job["ticket"]), q.state("b")))
    for name, end in (("c", lambda t: q.failed(t, "no paper")), ("d", lambda t: clock.run_until(clock.now + 30))):
        q.put(name, "count", {})
        job = q.claim("w")
        q.cancel(name)
        end(job["ticket"])
        clock.run_until(clock.now + 60)
        same(f"a wish to stop and then {'a failure' if name == 'c' else 'no report at all'}, state and next claim", ("cancelled", None), (q.state(name), q.claim("w")))

@case("late reports of a failure are ignored")
def _():
    path, clock, q = office()
    first = q.claim("w1")
    clock.run_until(30)
    second = q.claim("w2")
    same("a late failure and a late stop", (False, False), (q.failed(first["ticket"], "x", final=True), q.stopped(first["ticket"])))
    same("the owner finishes", (True, "done"), (q.done(second["ticket"]), q.state("a")))

@case("the number of attempts can be chosen and survives a restart")
def _():
    path, clock, q = office(attempts=2)
    q.failed(q.claim("w")["ticket"], "x")
    clock.run_until(10)
    q = Queue(connect(path), clock, attempts=2)
    q.failed(q.claim("w")["ticket"], "y")
    same("attempts=2, one failure, a restart, another failure", "aside", Queue(connect(path), clock, attempts=2).state("a"))

done()
''',
    "m4": r'''
Queue, Pool = use("lantern.queue").Queue, use("lantern.pool").Pool

class Office:
    """One database file, one clock, and any number of computers."""
    def __init__(self, seconds=2, **options):
        self.path, self.clock, self.options = new_file(), Clock(), options
        self.seconds, self.effects, self.now, self.most, self.power = seconds, [], 0, 0, {}
        self.queue = Queue(connect(self.path), self.clock, **options)
    def handler(self, job):
        self.now += 1
        self.most = max(self.most, self.now)
        seconds = job["data"].get("seconds", self.seconds)
        def effect():
            self.now -= 1
            error = job["data"].get("error")
            if error:
                raise {"try": errors.TryAgain, "hopeless": errors.Hopeless}.get(error, ValueError)(job["data"].get("text", "no paper"))
            self.effects.append((self.clock.now, job["id"]))
        return seconds, effect
    def pool(self, name="one", size=2, **handlers):
        self.power[name] = Power(self.clock)
        p = Pool(Queue(connect(self.path), self.power[name], **self.options), {"work": self.handler, **handlers}, self.power[name], size=size, name=name)
        p.start()
        return p
    def put(self, *names, **data):
        for name in names:
            self.queue.put(name, "work", data)
    def names(self):
        return [name for _t, name in self.effects]

@case("never more jobs at once than workers")
def _():
    o = Office(seconds=10)
    o.put(*"abcdef")
    o.pool(size=2)
    o.clock.run_until(9)
    same("6 jobs of 10 seconds and 2 workers, jobs that have started after 9 seconds", 2, o.now)
    o.clock.run_until(60)
    same("the effects and the largest number of jobs at once", (list("abcdef"), 2), (sorted(o.names()), o.most))
    same("the last effect, in seconds after the start", 30, o.effects[-1][0])

@case("jobs that come later are found within 5 seconds")
def _():
    o = Office(seconds=2)
    o.pool()
    o.clock.run_until(100)
    o.put("a")
    o.clock.run_until(107)
    same("a job handed in at second 100 that takes 2 seconds, effects at second 107", ["a"], o.names())
    same("the state", "done", o.queue.state("a"))

@case("a long job stays with its worker")
def _():
    o = Office(seconds=100)
    o.put("a")
    o.pool("one")
    o.pool("two")
    o.clock.run_until(400)
    same("100 seconds of work, a lease of 30 and two computers, the effects", [(100, "a")], o.effects)
    same("the state", "done", o.queue.state("a"))

@case("another computer takes over after a power cut")
def _():
    o = Office(seconds=20)
    o.put("a", "b")
    o.pool("one", size=1)
    o.pool("two", size=1)
    o.clock.run_until(10)
    o.power["one"].off()
    o.clock.run_until(200)
    same("computer one loses its power after 10 seconds, all effects", ["a", "b"], sorted(o.names()))
    same("both states", ("done", "done"), (o.queue.state("a"), o.queue.state("b")))

@case("a worker that has lost its job has no effect")
def _():
    o = Office(seconds=20)
    o.put("a")
    o.pool("one", size=1)
    o.clock.run_until(5)
    other = connect(o.path)
    q = Queue(other, Clock(40))
    ticket = q.claim("two")
    same("another computer whose clock is 35 seconds ahead claims the job", "a", ticket and ticket["id"])
    o.clock.run_until(25)
    same("the first worker comes to the end of its work, the effects", [], o.effects)

@case("failures lead to a pause, to a person, or to neither")
def _():
    o = Office()
    o.put("t", error="try", text="the printer is busy")
    o.put("h", error="hopeless", text="no such printer")
    o.put("v", error="other", text="ana, +49 171 555")
    o.queue.put("k", "dance", {})
    o.put("fine")
    o.pool()
    o.clock.run_until(4)
    same("one good and four bad jobs after 4 seconds, the effects", [], [n for n in o.names() if n != "fine"])
    o.clock.run_until(200)
    same("the good job", ["fine"], o.names())
    got = {x["id"]: (x["reason"], x["attempts"]) for x in o.queue.aside()}
    same("TryAgain and Hopeless, reason and attempts", {"t": ("the printer is busy", 4), "h": ("no such printer", 1)}, {k: got.get(k) for k in "th"})
    same("a ValueError with a phone number in its text, reason and attempts", ("ValueError", 4), got.get("v"))
    same("a kind that nobody can do, attempts", 1, got.get("k", (None, None))[1])

@case("cancelling a running job prevents the effect")
def _():
    o = Office(seconds=50)
    o.put("a", "b")
    o.pool(size=1)
    o.clock.run_until(20)
    same("cancelling a job that runs", "stopping", o.queue.cancel("a"))
    o.clock.run_until(200)
    same("effects, and the two states", (["b"], "cancelled", "done"), (o.names(), o.queue.state("a"), o.queue.state("b")))

@case("a stopped pool finishes what it has begun")
def _():
    o = Office(seconds=50)
    o.put("a", "b", "c")
    p = o.pool(size=2)
    o.clock.run_until(10)
    p.stop()
    o.clock.run_until(300)
    same("stop after 10 seconds, effects and the state of the third job", (["a", "b"], "waiting"), (o.names(), o.queue.state("c")))
    p.start()
    o.clock.run_until(400)
    same("after another start", ["a", "b", "c"], o.names())

@case("a full queue says so")
def _():
    o = Office(limit=3)
    o.put("a", "b")
    o.queue.claim("w")
    o.put("c")
    refuses("limit=3, one running and two waiting jobs, a fourth one", errors.Full, lambda: o.put("d"))
    same("the refused job, and a known one while the queue is full", (None, "known"), (o.queue.state("d"), o.queue.put("a", "work", {})))
    o.pool()
    o.clock.run_until(100)
    same("the queue is empty again", "new", o.queue.put("d", "work", {}))
    o = Office()
    for n in range(100):
        o.put(f"j{n}")
    refuses("the usual limit and job 101", errors.Full, lambda: o.put("j100"))

@case("the hardest hour of data/day.json fits three workers")
def _():
    day = json.loads(read("data/day.json"))
    jobs = [kind for kind, n in day["hours"]["20:00"].items() for _n in range(n)]
    random.Random(20).shuffle(jobs)
    o, full = Office(), []
    for size, name in ((2, "one"), (1, "two")):
        o.pool(name, size=size)
    for n, kind in enumerate(jobs):
        o.clock.run_until(n * 3600 // len(jobs))
        try:
            o.queue.put(f"{kind}-{n}", "work", {"seconds": day["seconds"][kind]})
        except errors.Full:
            full.append(n)
    o.clock.run_until(4500)
    same("560 jobs in one hour, refused jobs, effects, and different effects", (0, 560, 560), (len(full), len(o.effects), len(set(o.names()))))

done()
''',
    "m5": r'''
DOC = "docs/incident-0417.md"

def number(name):
    m = re.search(r"\d+", fact(DOC, name))
    return int(m[0]) if m else None

def first_word(name):
    return re.split(r"[ ,;.(]", fact(DOC, name))[0]

@case("the damage is stated in numbers")
def _():
    same("logs/incident-0417.log, 'Count that was shown'", 4, number("Count that was shown"))
    same("two finished sessions, 'Right count'", 2, number("Right count"))

@case("the first wrong line is found")
def _():
    got = fact(DOC, "First wrong line")
    if "18:02:43" not in got:
        return f"given logs/incident-0417.log, expected the time of the first line after which the number was higher than the number of finished sessions, received {got!r}"

@case("attempts are counted")
def _():
    same("the log, 'Attempts in total'", 4, number("Attempts in total"))

@case("reporting first is judged")
def _():
    got = fact(DOC, "Would reporting before counting help")
    if first_word("Would reporting before counting help") != "no" or not re.search(r"los|never|miss|gone|forg", got):
        return f"given a power cut between the report and the count, expected 'no' and what happens to the session then, received {got!r}"

@case("a list in memory is judged")
def _():
    got = fact(DOC, "Would a list of counted ids in memory help")
    if first_word("Would a list of counted ids in memory help") != "no" or not re.search(r"power|restart|memory|lost|18:02:11|start", got):
        return f"given what happened to W1 at 18:02:11, expected 'no' and the reason, received {got!r}"

@case("the smallest lasting repair is named")
def _():
    got = fact(DOC, "Smallest lasting repair")
    if not re.search(r"receipt|event id|id of the event|ids? ", got) or not re.search(r"same transaction|one transaction|together|single transaction", got):
        return f"expected 'Smallest lasting repair' to say what is stored besides the number, and that both are saved in one transaction, received {got!r}"

@case("a test and a prevention are named")
def _():
    test, got = fact(DOC, "Test that would have caught it"), fact(DOC, "Prevention")
    if len(test.split()) < 8:
        return f"expected 'Test that would have caught it' to give the steps and the expected number, received {test!r}"
    if len(got.split()) < 8 or not re.search(r"\b(own|owns|owner|owned|by|responsible)\b", got):
        return f"expected 'Prevention' to say what will be done and who owns it, received {got!r}"

done()
''',
    "m6": r'''
Counter = use("lantern.counter").Counter
A = {"id": "session-A", "member": "ana", "started": "2026-04-17T17:30", "minutes": 30}
B = {"id": "session-B", "member": "ben", "started": "2026-04-17T17:40", "minutes": 25}

def total(path):
    db = connect(path)
    try:
        return Counter(db).total()
    finally:
        db.close()

def receipts(path):
    db = connect(path)
    try:
        return [tuple(r) for r in db.execute("SELECT event_id, member, started, minutes FROM receipt ORDER BY event_id")]
    finally:
        db.close()

def row(e):
    return e["id"], e["member"], e["started"], e["minutes"]

@case("the evening of 17 April ends with two")
def _():
    path = new_file()
    got = []
    for event in (A, A, B, B):
        db = connect(path)
        got.append(Counter(db).count(dict(event)))
        db.close()
    same("A, a restart, A again, B, B once more: results, number and receipts", ([True, False, True, False], 2, [row(A), row(B)]), (got, total(path), receipts(path)))

@case("a power cut before any statement leaves all or nothing")
def _():
    for n in range(1, 40):
        path = new_file()
        Counter(connect(path)).count(dict(B))
        finished = cut(path, n, lambda db: Counter(db).count(dict(A)))
        after = (total(path), len(receipts(path)))
        if after not in ((1, 1), (2, 2)):
            return f"given a power cut before statement {n} of counting A, expected number and receipts to be 1 and 1, or 2 and 2, received {after[0]} and {after[1]}"
        db = connect(path)
        Counter(db).count(dict(A))
        db.close()
        same(f"a power cut before statement {n}, then A is delivered again", (2, 2), (total(path), len(receipts(path))))
        if finished:
            break

@case("two workers with the same event count it once")
def _():
    n, reached = 1, True
    while reached and n < 40:
        path = new_file()
        Counter(connect(path))
        def work(db):
            return Counter(db).count(dict(A))
        a, b, reached = meanwhile(path, n, work, work)
        same(f"a second worker counts A just before statement {n} of the first: results and number", ([False, True], 1), (sorted((a, b)), total(path)))
        n += 1

@case("two workers with different events count both")
def _():
    n, reached = 1, True
    while reached and n < 40:
        path = new_file()
        Counter(connect(path))
        a, b, reached = meanwhile(path, n, lambda db: Counter(db).count(dict(A)), lambda db: Counter(db).count(dict(B)))
        same(f"a second worker counts B just before statement {n} of the first: results and number", ((True, True), 2), ((a, b), total(path)))
        n += 1

@case("one id with two contents is reported, not guessed")
def _():
    path = new_file()
    c = Counter(connect(path))
    c.count(dict(A))
    for key, value in (("minutes", 31), ("member", "cem"), ("started", "2026-04-17T18:30")):
        refuses(f"event session-A again with another value for {key}", errors.Mixed, lambda: c.count({**A, key: value}))
    same("the number and the receipts afterwards", (1, [row(A)]), (total(path), receipts(path)))
    same("a new event after the error", True, c.count(dict(B)))

@case("the number that is already there stays")
def _():
    path = new_file()
    db = connect(path)
    db.execute("CREATE TABLE counter (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
    db.execute("INSERT INTO counter VALUES ('sessions', 41)")
    db.close()
    Counter(connect(path)).count(dict(A))
    same("a file from before the repair that says 41, and one new event", 42, total(path))

@case("queue, pool and counter together, with 25 seeded power cuts")
def _():
    Queue, Pool = use("lantern.queue").Queue, use("lantern.pool").Pool
    for seed in range(25):
        rng, path, clock = random.Random(seed), new_file(), Clock()
        events = [{**A, "id": f"s{n}", "member": f"m{n}"} for n in range(12)]
        q = Queue(connect(path), clock)
        def switch_on():
            power, db = Power(clock), connect(path)
            counter = Counter(db)
            def effect(job):
                counter.count(job["data"])
                if rng.random() < 0.2:          # counted, but the report never leaves the computer
                    power.off()
                    raise Killed()
            pool = Pool(Queue(db, power), {"count": lambda job: (rng.randrange(1, 40), lambda: effect(job))}, power)
            pool.start()
        for e in events:
            q.put(e["id"], "count", e)
        switch_on()
        for _n in range(200):
            try:
                clock.run_until(clock.now + 20)
            except Killed:
                switch_on()
            except sqlite3.OperationalError as e:
                return f"seed {seed}: {e}"
        left = [e["id"] for e in events if q.state(e["id"]) not in ("done", "aside")]
        same(f"seed {seed}, jobs that never came to an end", [], left)
        same(f"seed {seed}, 12 sessions, the number on the start page", 12, total(path))

done()
''',
    "m7": r'''
import hashlib
Messenger, courier_mod = use("lantern.messenger").Messenger, use("lantern.courier")
TryAgain, Hopeless = errors.TryAgain, errors.Hopeless
DAY = 24 * 3600
TO, TEXT = "+49 171 555", "Well done, Ana"

class World:
    def __init__(self, *plan):
        self.path, self.clock = new_file(), Clock(1000)
        self.courier = courier_mod.Courier(self.clock, plan)
    def on(self, db=None):
        return Messenger(db or connect(self.path), self.courier, self.clock)
    def phones(self):
        return len(self.courier.phones)

@case("a normal message rings one phone once")
def _():
    w = World()
    m = w.on()
    same("before the first attempt", None, m.state("m1"))
    same("one message", ("sent", "sent", [(TO, TEXT)]), (m.deliver("m1", TO, TEXT), m.state("m1"), w.courier.phones))
    same("the same message again after a restart: result, phones, calls", ("sent", 1, 1), (w.on().deliver("m1", TO, TEXT), w.phones(), w.courier.calls))
    w.on().deliver("m2", TO, TEXT)
    same("another id with the same text is another message", 2, w.phones())

@case("no answer is not a failure and not a success")
def _():
    for plan, phones in (("lost", 0), ("silent", 1)):
        w = World(plan)
        refuses(f"a courier that is {plan}", TryAgain, lambda: w.on().deliver("m1", TO, TEXT))
        same(f"a courier that is {plan}, state after a restart and phones", ("unknown", phones), (w.on().state("m1"), w.phones()))
        w.clock.run_until(1000 + 3600)
        same(f"one hour later, result and phones", ("sent", 1), (w.on().deliver("m1", TO, TEXT), w.phones()))

@case("many silent attempts still ring one phone")
def _():
    w = World("silent", "lost", "silent", "silent")
    for n in range(4):
        refuses(f"attempt {n + 1} without an answer", TryAgain, lambda: w.on().deliver("m1", TO, TEXT))
        w.clock.run_until(w.clock.now + 60)
    same("the fifth attempt, phones", ("sent", 1), (w.on().deliver("m1", TO, TEXT), w.phones()))

@case("there is a note on the disk before the call")
def _():
    w = World()
    seen, send = [], w.courier.send
    def watch(*args):
        db = connect(w.path)
        seen.append(Messenger(db, w.courier, w.clock).state("m1"))
        db.close()
        return send(*args)
    w.courier.send = watch
    w.on().deliver("m1", TO, TEXT)
    same("the state that another computer reads during the call", ["unknown"], seen)

@case("a power cut at any statement never sends twice")
def _():
    for n in range(1, 40):
        w = World()
        w.on()
        finished = cut(w.path, n, lambda db: w.on(db).deliver("m1", TO, TEXT))
        if w.phones() and w.on().state("m1") is None:
            return f"given a power cut before statement {n}, expected a trace of the message that was sent, received the state None"
        w.clock.run_until(w.clock.now + 600)
        same(f"a power cut before statement {n}, and another attempt after 10 minutes: result and phones", ("sent", 1), (w.on().deliver("m1", TO, TEXT), w.phones()))
        if finished:
            break

@case("after 24 hours nobody guesses")
def _():
    for plan, phones in (("silent", 1), ("lost", 0)):
        w = World(plan)
        refuses("the first attempt", TryAgain, lambda: w.on().deliver("m1", TO, TEXT))
        w.clock.run_until(1000 + DAY)
        refuses(f"a courier that was {plan}, and another attempt 24 hours later", Hopeless, lambda: w.on().deliver("m1", TO, TEXT))
        same("state and phones", ("person", phones), (w.on().state("m1"), w.phones()))
        refuses("one more attempt", Hopeless, lambda: w.on().deliver("m1", TO, TEXT))
        same("the phones after it", phones, w.phones())
    w = World("silent")
    refuses("the first attempt", TryAgain, lambda: w.on().deliver("m1", TO, TEXT))
    w.clock.run_until(1000 + DAY - 1)
    same("one second before the 24 hours are over, result and phones", ("sent", 1), (w.on().deliver("m1", TO, TEXT), w.phones()))

@case("a person can settle it")
def _():
    for arrived, plan, state, phones in ((True, "silent", "sent", 1), (False, "lost", "sent", 1)):
        w = World(plan)
        refuses("the first attempt", TryAgain, lambda: w.on().deliver("m1", TO, TEXT))
        same("settling a message that is still unknown", False, w.on().settle("m1", True))
        w.clock.run_until(1000 + 2 * DAY)
        refuses("two days later", Hopeless, lambda: w.on().deliver("m1", TO, TEXT))
        same(f"the member says that it {'arrived' if arrived else 'never arrived'}", True, w.on().settle("m1", arrived))
        same("the next attempt: result, state and phones", ("sent", state, phones), (w.on().deliver("m1", TO, TEXT), w.on().state("m1"), w.phones()))
    same("settling an unknown id", False, w.on().settle("x", True))

@case("a wrong number is not tried again")
def _():
    w = World()
    e = refuses("the number '0171 555'", Hopeless, lambda: w.on().deliver("m1", "0171 555", TEXT))
    same("the state", "refused", w.on().state("m1"))
    refuses("another attempt", Hopeless, lambda: w.on().deliver("m1", "0171 555", TEXT))
    same("calls to the courier", 1, w.courier.calls)
    if "0171" in str(e):
        return f"the text of the error is kept in the queue. Expected no phone number in it, received {str(e)!r}"

@case("our notes hold no number and no text")
def _():
    w = World("silent")
    refuses("a silent courier", TryAgain, lambda: w.on().deliver("m1", TO, TEXT))
    w.on().deliver("m2", TO, TEXT)
    dump = "\n".join(connect(w.path).iterdump())
    same("the phone number and the text in the database of the messenger", (False, False), ("171" in dump, "Well done" in dump))

@case("the simulation of the courier is untouched")
def _():
    if hashlib.sha256(read("lantern/courier.py").encode()).hexdigest() != "@COURIER@":
        return "lantern/courier.py stands for another company. Expected it unchanged, received a different file"

done()
''',
    "m8": r'''
Queue, alarms = use("lantern.queue").Queue, use("lantern.alarms").alarms

def office():
    path, clock = new_file(), Clock()
    return path, clock, Queue(connect(path), clock)

def part(report, *names):
    return {n: report.get(n) for n in names}

@case("the report counts jobs by state")
def _():
    path, clock, q = office()
    same("an empty queue", {"waiting": 0, "running": 0, "done": 0, "aside": 0, "cancelled": 0, "attempts": 0, "oldest_wait": 0, "wait_p95": 0}, q.report())
    for name in "abcdef":
        q.put(name, "count", {})
    q.done(q.claim("w")["ticket"])
    q.failed(q.claim("w")["ticket"], "x", final=True)
    q.claim("w")
    q.cancel("f")
    same("six jobs, one of each end", {"waiting": 2, "running": 1, "done": 1, "aside": 1, "cancelled": 1, "attempts": 3}, part(q.report(), "waiting", "running", "done", "aside", "cancelled", "attempts"))

@case("attempts are not effects")
def _():
    path, clock, q = office()
    counter = use("lantern.counter").Counter(connect(path))
    event = {"id": "s", "member": "ana", "started": "2026-04-17T17:30", "minutes": 30}
    q.put("s", "count", event)
    for n in range(3):
        job = q.claim("w")
        counter.count(job["data"])
        if n < 2:
            clock.run_until(clock.now + 30)
    q.done(job["ticket"])
    same("three attempts of one session, two without a report: attempts, finished jobs, number on the start page", (3, 1, 1), (q.report()["attempts"], q.report()["done"], counter.total()))
    clock.run_until(1000)
    q.put("p", "count", {})
    q.failed(q.claim("w")["ticket"], "x", final=True)
    q.release("p")
    q.claim("w")
    same("a job that was put aside and released, all attempts", 5, q.report()["attempts"])

@case("the oldest wait looks at jobs that could run")
def _():
    path, clock, q = office()
    q.put("a", "count", {})
    q.failed(q.claim("w")["ticket"], "x")
    same("a job that pauses until second 10", 0, q.report()["oldest_wait"])
    clock.run_until(7)
    q.put("b", "count", {})
    clock.run_until(50)
    same("at second 50, a is ready since second 10 and b since second 7", 43, q.report()["oldest_wait"])
    q.claim("w")
    q.claim("w")
    same("both are running", 0, q.report()["oldest_wait"])

@case("the 95th percentile of the waiting time")
def _():
    path, clock, q = office()
    for n in range(20):
        q.put(f"j{n}", "count", {})
    q.put("late", "count", {})
    for n in range(20):
        clock.run_until(n + 1)
        q.done(q.claim("w")["ticket"])
    same("waits of 1 to 20 seconds, value number 19 of 20", 19, q.report()["wait_p95"])
    clock.run_until(100)
    job = q.claim("w")
    same("a wait of 100 seconds more, value number 20 of 21", 20, q.report()["wait_p95"])
    q.failed(job["ticket"], "x")
    clock.run_until(500)
    q.claim("w")
    same("a second attempt changes nothing, only the first claim counts", 20, q.report()["wait_p95"])

@case("the alarms ring at their limits")
def _():
    calm = {"waiting": 0, "running": 0, "done": 5, "aside": 0, "cancelled": 0, "attempts": 5, "oldest_wait": 0, "wait_p95": 0}
    for given, change, limit, want in (("a calm report", {}, 100, []), ("oldest_wait 300", {"oldest_wait": 300}, 100, []), ("oldest_wait 301", {"oldest_wait": 301}, 100, ["stuck"]),
                                       ("79 of 100 places", {"waiting": 70, "running": 9}, 100, []), ("80 of 100 places", {"waiting": 70, "running": 10}, 100, ["nearly full"]),
                                       ("8 of 10 places", {"waiting": 8}, 10, ["nearly full"]), ("one job for a person", {"aside": 1}, 100, ["aside"]),
                                       ("everything at once", {"oldest_wait": 999, "waiting": 100, "aside": 3}, 100, ["stuck", "nearly full", "aside"])):
        same(given, want, list(alarms({**calm, **change}, limit)))

@case("the log tells the story of a job")
def _():
    path, clock, q = office()
    q.put("a", "count", {})
    first = q.claim("w")
    clock.run_until(30)
    second = q.claim("w")
    q.done(first["ticket"])
    q.failed(second["ticket"], "x")
    clock.run_until(60)
    q.done(q.claim("w")["ticket"])
    got = [(x["time"], x["job"], x["event"], x["attempt"]) for x in Queue(connect(path), clock).log()]
    same("a job with a lost report, a late report and a failure", [(0, "a", "put", 0), (0, "a", "claim", 1), (30, "a", "claim", 2), (30, "a", "late", 2), (30, "a", "failed", 2), (60, "a", "claim", 3), (60, "a", "done", 3)], got)

@case("endings by a person or by a rule are in the log")
def _():
    path, clock, q = office()
    for name in "abc":
        q.put(name, "count", {})
    q.failed(q.claim("w")["ticket"], "x", final=True)
    job = q.claim("w")
    q.cancel("b")
    q.stopped(job["ticket"])
    q.cancel("c")
    q.cancel("c")
    got = [(x["job"], x["event"]) for x in q.log() if x["event"] not in ("put", "claim")]
    same("a hopeless job, a stopped one, and one that was cancelled twice", [("a", "failed"), ("a", "aside"), ("b", "cancelled"), ("c", "cancelled")], got)

@case("log and report hold nothing private")
def _():
    path, clock, q = office()
    q.put("m1", "message", {"to": "+49 171 555", "text": "Well done, Ana"})
    q.failed(q.claim("w")["ticket"], "the courier did not answer")
    seen = repr((q.log(), q.report()))
    same("the phone number and the text of a message in log() and report()", (False, False), ("171" in seen, "Ana" in seen))

done()
''',
    "m9": r'''
import shutil, subprocess
DOC = "docs/handoff.md"

def suite(where):
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=where, capture_output=True, text=True, timeout=8)
    m = re.search(r"Ran (\d+) test", r.stderr)
    return r.returncode == 0, int(m[1]) if m else 0, r.stderr.strip().splitlines()[-1:]

def tried_on(path, text):
    """Run the learner's tests on a copy in which one part of the world breaks its promise."""
    with tempfile.TemporaryDirectory() as d:
        copy_ = os.path.join(d, "copy")
        shutil.copytree(".", copy_, ignore=shutil.ignore_patterns("_check.py", "__pycache__"))
        with open(os.path.join(copy_, *path.split("/")), "a", encoding="utf-8") as f:
            f.write(text)
        return suite(copy_)

@case("the tests run in a clean folder and pass")
def _():
    ok, n, last = suite(".")
    if not ok or n < 8:
        return f"given python3 -m unittest discover -s tests, expected at least 8 passing tests, received {n} tests and {last}"

@case("the tests notice a courier that forgets its keys")
def _():
    ok, n, last = tried_on("lantern/courier.py", "\n\nCourier.REMEMBERS = -1\n")
    if ok:
        return f"given a copy in which the courier sends every repeated key again, expected a failing test, received {n} passing tests. One test must repeat a message after a silent call and count the phones"

@case("the tests notice a counter that adds one every time")
def _():
    ok, n, last = tried_on("lantern/counter.py", "\n\ndef _every_time(self, event):\n    self.db.execute(\"UPDATE counter SET value = value + 1 WHERE name = 'sessions'\")\n    return True\n\n\nCounter.count = _every_time\n")
    if ok:
        return f"given a copy with the counter from before 17 April, expected a failing test, received {n} passing tests"

@case("three promises, and no more than is true")
def _():
    got = fact(DOC, "Promise of the queue")
    if "at least once" not in got:
        return f"given a queue that repeats a job when no report comes, expected 'Promise of the queue' to say how often a job is delivered, received {got!r}"
    got = fact(DOC, "Promise of the counter")
    if "once" not in got or "transaction" not in got:
        return f"expected 'Promise of the counter' to say how often an event has its effect, and what makes this true, received {got!r}"
    got = fact(DOC, "Promise of the messages")
    if not re.search(r"24|day", got) or not re.search(r"person|nobody knows|unknown|do not send|not sent", got):
        return f"expected 'Promise of the messages' to say what happens after 24 hours without an answer, received {got!r}"

@case("the settings are written down")
def _():
    m = re.search(r"\d+", fact(DOC, "Attempts before a job is put aside"))
    same("'Attempts before a job is put aside'", 4, int(m[0]) if m else None)
    same("'Pauses between attempts in seconds'", ["10", "20", "40"], re.findall(r"\d+", fact(DOC, "Pauses between attempts in seconds")))

@case("every alarm leads to an action")
def _():
    for name, words, what in (("Alarm stuck", r"pool|worker", "the workers"), ("Alarm nearly full", r"pool|worker|full", "more workers or what the app is told"),
                              ("Alarm aside", r"release", "the call that gives a job a new start"), ("Message in state person", r"settle", "the call that ends the question")):
        got = fact(DOC, name)
        if not re.search(words, got) or len(got.split()) < 5:
            return f"expected '{name}' to tell the person on call what to do, naming {what}, received {got!r}"

@case("the way back and at least two limits are honest")
def _():
    got = fact(DOC, "Way back")
    if len(got.split()) < 8 or not re.search(r"twice|double|again|repeat", got):
        return f"expected 'Way back' to say what to do and which old fault returns with the old version, received {got!r}"
    limits = [x for x in facts(DOC).get("limit", []) if len(x.split()) >= 6]
    if len(set(limits)) < 2:
        return f"expected two lines 'Limit: ...' that say what the system does not do, received {limits}"

done()
''',
    "maint": r'''
Counter = use("lantern.counter").Counter
A = {"id": "e1", "member": "ana", "started": "2026-05-04T18:00", "minutes": 25}

def old_file(value, *rows):
    """A file as release 2.0 has left it."""
    path = new_file()
    db = connect(path)
    db.execute("CREATE TABLE counter (name TEXT PRIMARY KEY, value INTEGER NOT NULL)")
    db.execute("INSERT INTO counter VALUES ('sessions', ?)", (value,))
    db.execute("CREATE TABLE receipt (event_id TEXT PRIMARY KEY, member TEXT NOT NULL, started TEXT NOT NULL, minutes INTEGER NOT NULL)")
    for r in rows:
        db.execute("INSERT INTO receipt VALUES (?, ?, ?, ?)", r)
    db.close()
    return path

def total(path):
    return Counter(connect(path)).total()

@case("one session under two ids counts once")
def _():
    path = new_file()
    c = Counter(connect(path))
    same("the same session as e1 and, after the app was installed again, as e2: results and number", (True, False, 1), (c.count(dict(A)), c.count({**A, "id": "e2"}), c.total()))
    same("e2 is delivered once more after a restart", (False, 1), (Counter(connect(path)).count({**A, "id": "e2"}), total(path)))

@case("different sessions still count separately")
def _():
    c = Counter(connect(new_file()))
    c.count(dict(A))
    same("another member at the same time", True, c.count({**A, "id": "e2", "member": "ben"}))
    same("the same member with a later session of the same length", True, c.count({**A, "id": "e3", "started": "2026-05-04T19:00"}))
    same("the number", 3, c.total())

@case("two lengths for one session go to a person")
def _():
    c = Counter(connect(new_file()))
    c.count(dict(A))
    refuses("ana's session from 18:00 as e2 with 40 instead of 25 minutes", errors.Mixed, lambda: c.count({**A, "id": "e2", "minutes": 40}))
    refuses("e1 again with 40 minutes", errors.Mixed, lambda: c.count({**A, "minutes": 40}))
    same("the number afterwards", 1, c.total())

@case("an old file opens, also with doubles in it")
def _():
    path = old_file(3, ("e1", "ana", "2026-05-04T18:00", 25), ("e2", "ana", "2026-05-04T18:00", 25), ("e3", "ben", "2026-05-04T18:00", 30))
    c = Counter(connect(path))
    same("an old file with three receipts for two sessions, the number is not corrected in secret", 3, c.total())
    same("one more id for ana's session, then a new session", (False, True, 4), (c.count({**A, "id": "e4"}), c.count({**A, "id": "e5", "started": "2026-05-05T18:00"}), c.total()))
    same("opening it once more", 4, total(path))

@case("the doubles of the past can be listed")
def _():
    path = old_file(5, ("e2", "ana", "2026-05-04T18:00", 25), ("e1", "ana", "2026-05-04T18:00", 25), ("e3", "ben", "2026-05-04T18:00", 30),
                    ("e5", "ben", "2026-05-01T18:00", 30), ("e4", "ben", "2026-05-01T18:00", 30))
    same("doubles()", [{"member": "ana", "started": "2026-05-04T18:00", "events": ["e1", "e2"]}, {"member": "ben", "started": "2026-05-01T18:00", "events": ["e4", "e5"]}], Counter(connect(path)).doubles())
    c = Counter(connect(new_file()))
    c.count(dict(A))
    c.count({**A, "id": "e2"})
    same("doubles() after one session came under two ids and was counted once", [], c.doubles())

@case("two workers with two ids of one session")
def _():
    n, reached = 1, True
    while reached and n < 40:
        path = new_file()
        Counter(connect(path))
        a, b, reached = meanwhile(path, n, lambda db: Counter(db).count(dict(A)), lambda db: Counter(db).count({**A, "id": "e2"}))
        same(f"a second worker counts e2 just before statement {n} of the first: results and number", ([False, True], 1), (sorted((a, b)), total(path)))
        n += 1

@case("a power cut still leaves all or nothing")
def _():
    for n in range(1, 40):
        path = old_file(1, ("e0", "ben", "2026-05-04T18:00", 30))
        finished = cut(path, n, lambda db: Counter(db).count(dict(A)))
        c = Counter(connect(path))
        c.count({**A, "id": "e2"})
        c.count(dict(A))
        same(f"a power cut before statement {n}, then the session under both ids", 2, c.total())
        if finished:
            break

done()
''',
    "world": r'''
import atexit, json, random, shutil, sqlite3, tempfile
errors, clock_mod = use("lantern.errors"), use("lantern.clock")
Clock = clock_mod.Clock
folder = tempfile.mkdtemp()
atexit.register(shutil.rmtree, folder, ignore_errors=True)
made = [0]

class Killed(BaseException):
    """The computer loses its power. No handler of the program can continue after this."""

class Cursor(sqlite3.Cursor):
    def execute(self, *args):
        self.connection.step()
        return super().execute(*args)

class Connection(sqlite3.Connection):
    """Like lantern.db.connect, but it can do something just before its n-th statement."""
    seen, at, action, busy = 0, None, None, False
    def cursor(self, factory=Cursor):
        return super().cursor(factory)
    def step(self):
        if self.busy:
            return
        self.seen += 1
        if self.at is not None and self.seen >= self.at:
            self.action()
    def execute(self, *args):
        self.step()
        self.busy, before = True, self.busy
        try:
            return super().execute(*args)
        finally:
            self.busy = before
    def before(self, n, action):
        self.seen, self.at, self.action = 0, n, action

def new_file():
    made[0] += 1
    return os.path.join(folder, f"{made[0]}.db")

def connect(path):
    db = sqlite3.connect(path, isolation_level=None, timeout=0, factory=Connection)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA synchronous = OFF")
    return db

def killed():
    raise Killed("the power is gone")

def cut(path, n, work):
    """Run work(db) on a computer that loses its power before statement n. True if it finished first."""
    db = connect(path)
    db.before(n, killed)
    try:
        work(db)
        return True
    except Killed:
        return False
    finally:
        db.close()

def meanwhile(path, n, first, second):
    """Run first(db1), and second(db2) from another computer before statement n of the first.

    If the file is locked at that moment, the second computer comes right after the first.
    """
    one, two, out = connect(path), connect(path), {}
    def other():
        one.at = None
        try:
            out["second"] = second(two)
        except sqlite3.OperationalError as e:
            if "locked" not in str(e):
                raise
            if two.in_transaction:
                two.execute("ROLLBACK")
    one.before(n, other)
    out["first"] = first(one)
    reached = one.at is None
    if "second" not in out:
        out["second"] = second(two)
    one.close()
    two.close()
    return out["first"], out["second"], reached

class Power:
    """The clock as one computer sees it. After off() nothing that it has planned happens any more."""
    def __init__(self, clock):
        self.clock, self.alive = clock, True
    @property
    def now(self):
        return self.clock.now
    def call_at(self, time, action):
        self.clock.call_at(time, lambda: action() if self.alive else None)
    def off(self):
        self.alive = False
''',
}

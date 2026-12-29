"""E08-X05: a replicated value on five computers, and an honest sheet of what each setting guarantees and costs."""
from authoring import lab
from strands.e05_harness import HARNESS

CLUSTER = r'''
"""Five clinic computers and the bad line between them. This file is given. Do not change it."""
from dataclasses import dataclass


class NoAnswer(Exception):
    """The computer did not answer in time. It may or may not have done what you asked."""


@dataclass(frozen=True)
class Record:
    """A value with its stamp. A stamp is (counter, client), for example (4, "anna")."""
    stamp: tuple = (0, "")
    value: object = None


class Cluster:
    def __init__(self, names, keep, trouble=None):
        self.names = list(names)
        self.keep = keep                    # keep(stored, incoming) decides what a computer remembers
        self.data = {name: Record() for name in self.names}
        self.down = set()                   # a computer that is down keeps its disk and may come back
        self.late = []                      # messages that are still on their way
        self.trouble = trouble or (lambda action, name: None)

    def fetch(self, name):
        """Return the record of one computer, or raise NoAnswer."""
        problem = self.trouble("fetch", name)
        if name in self.down or problem in ("lost", "silent", "late"):
            raise NoAnswer(name)
        return self.data[name]

    def store(self, name, record):
        """Send a record to one computer. Returns when the computer confirms, or raises NoAnswer.

        trouble("store", name) may answer:
          "lost"    the message never arrives
          "silent"  the record is stored, but the confirmation is lost
          "late"    the message arrives some time later, long after you stopped waiting
          "twice"   the message arrives now, and a second copy arrives later
        """
        problem = self.trouble("store", name)
        if name in self.down or problem == "lost":
            raise NoAnswer(name)
        if problem in ("late", "twice"):
            self.late.append((name, record))
        if problem == "late":
            raise NoAnswer(name)
        self.data[name] = self.keep(self.data[name], record)
        if problem == "silent":
            raise NoAnswer(name)

    def deliver(self, index=0):
        """One of the late messages arrives now. If its computer is down, it is gone."""
        name, record = self.late.pop(index)
        if name not in self.down:
            self.data[name] = self.keep(self.data[name], record)
'''

DOC = r'''
"""One value on several computers: the doctor who is on call tonight.

Contract

Register(cluster, client, needed)
    Every Register object gets a client name that nobody else uses, also after a restart.
    `needed` is the number of answers it waits for. It talks to the computers only
    through cluster.fetch and cluster.store.

write(value)
    returns           at least `needed` computers have confirmed the value.
    raises Unavailable  too few computers told us their stamp. No record was sent.
    raises Unknown      the record was sent, but too few computers confirmed it.
                        It may take effect now, later or never.

read()
    returns the newest value it found, once at least `needed` computers hold that value or a newer one.
    Before the first write the value is None.
    raises Unavailable  if it cannot reach that. It then promises nothing about the value.

If `needed` is more than half of the computers, then also:
    A read after a confirmed write returns that value or a newer one.
    Once a read has returned a value, no later read returns an older one.
    Each write takes effect at most once.
These hold although messages are lost, late or doubled and computers go down and come back.
"""
from cluster import NoAnswer, Record


class Unavailable(Exception):
    """Too few computers answered."""


class Unknown(Exception):
    """The write may or may not take effect."""

'''

STARTER = DOC + r'''
def keep(stored, incoming):
    """Which of the two records does a computer remember?"""
    return incoming


class Register:
    def __init__(self, cluster, client, needed):
        self.cluster = cluster
        self.client = client
        self.needed = needed

    def _first_answer(self):
        for name in self.cluster.names:
            try:
                return self.cluster.fetch(name)
            except NoAnswer:
                pass
        raise Unavailable("no computer answered")

    def write(self, value):
        counter = self._first_answer().stamp[0] + 1
        record = Record((counter, self.client), value)
        confirmed = 0
        for name in self.cluster.names:
            try:
                self.cluster.store(name, record)
                confirmed += 1
            except NoAnswer:
                pass
        if confirmed == 0:
            raise Unavailable("nobody confirmed")

    def read(self):
        return self._first_answer().value
'''

SOL = DOC + r'''
def keep(stored, incoming):
    """The higher stamp wins, in whatever order the records arrive."""
    return incoming if incoming.stamp > stored.stamp else stored


class Register:
    def __init__(self, cluster, client, needed):
        self.cluster = cluster
        self.client = client
        self.needed = needed
        self.last_counter = 0       # the highest counter this client has ever sent

    def _fetch_all(self):
        records = []
        for name in self.cluster.names:
            try:
                records.append(self.cluster.fetch(name))
            except NoAnswer:
                pass
        if len(records) < self.needed:
            raise Unavailable(f"{len(records)} of {self.needed} needed answers")
        return records

    def _store_all(self, record):
        confirmed = 0
        for name in self.cluster.names:
            try:
                self.cluster.store(name, record)
                confirmed += 1
            except NoAnswer:
                pass
        return confirmed

    def write(self, value):
        seen = max(record.stamp[0] for record in self._fetch_all())
        self.last_counter = max(seen, self.last_counter) + 1
        record = Record((self.last_counter, self.client), value)
        if self._store_all(record) < self.needed:
            raise Unknown("sent, but not confirmed often enough")

    def read(self):
        records = self._fetch_all()
        newest = max(records, key=lambda record: record.stamp)
        holders = sum(record.stamp == newest.stamp for record in records)
        if holders < self.needed and self._store_all(newest) < self.needed:
            raise Unavailable("the newest value is not safe yet")
        return newest.value
'''

CLAIMS = r'''
"""The sheet that hangs on the wall of every clinic. There are five computers.

The lines speak about your finished Register. Each line has two answers:
the first for needed = 1, the second for needed = 3.
Write True only if it holds in every case that cluster.py allows. One counterexample makes it False.
"""

CLAIMS = {
    "a read after a confirmed write never shows an older value": (None, None),
    "two reads, one after the other, never go back in time": (None, None),
    "with 2 computers down and a good line, reading and writing still work": (None, None),
    "with 3 computers down and a good line, reading and writing still work": (None, None),
    "a write that ended in Unknown will never be seen": (None, None),
}


def waiting_time(delays, needed):
    """How long until `needed` answers are there, if all computers are asked at the same moment?

    `delays` holds one number of milliseconds per computer, or None if that computer is down.
    Return None if there can never be enough answers.
    """
    raise NotImplementedError
'''

CLAIMS_SOL = CLAIMS.replace('older value": (None, None)', 'older value": (False, True)') \
    .replace('back in time": (None, None)', 'back in time": (False, True)') \
    .replace('2 computers down and a good line, reading and writing still work": (None, None)', '2 computers down and a good line, reading and writing still work": (True, True)') \
    .replace('3 computers down and a good line, reading and writing still work": (None, None)', '3 computers down and a good line, reading and writing still work": (True, False)') \
    .replace('never be seen": (None, None)', 'never be seen": (False, False)') \
    .replace("    raise NotImplementedError\n", "    answers = sorted(delay for delay in delays if delay is not None)\n    return answers[needed - 1] if len(answers) >= needed else None\n")

DEMO = r'''
"""The night of the wrong phone call. Run: python3 demo.py"""
from cluster import Cluster
from register import Register, keep

villages = ["Ash", "Birch", "Cedar", "Dell", "Elm"]
bad_line = set()
cluster = Cluster(villages, keep, lambda action, name: "lost" if action == "store" and name in bad_line else None)
office = Register(cluster, "office", 3)
nurse = Register(cluster, "nurse", 3)


def attempt(text, action):
    try:
        print(f"{text}: {action()}")
    except Exception as problem:
        print(f"{text}: {type(problem).__name__} ({problem})")


attempt("office writes Adams", lambda: office.write("Adams"))
bad_line.update(["Birch", "Cedar", "Dell", "Elm"])
attempt("the line is bad, office writes Brook", lambda: office.write("Brook"))
attempt("nurse asks", nurse.read)
cluster.down = {"Ash"}
attempt("Ash loses power, nurse asks again", nurse.read)
bad_line.clear()
attempt("the line is good, nurse asks again", nurse.read)
print({name: record.value for name, record in cluster.data.items()})
'''

HELP = r'''
import itertools, random
cluster, register, claims = use("cluster"), use("register"), use("claims")
FIVE = ["c1", "c2", "c3", "c4", "c5"]

def setup(names=FIVE):
    weather = {}
    c = cluster.Cluster(names, register.keep, lambda action, name: weather.get((action, name)))
    return c, weather

def result(action, *args):
    """The returned value, or the name of the contract's exception."""
    try:
        return action(*args)
    except (register.Unavailable, register.Unknown) as e:
        return type(e).__name__
'''

lab(
    id="E08-X05", slot="unassisted", title="Who is on call tonight?", family="e08-majority-register", skill="consistency-cost", minutes=110,
    objective="Build a value on several computers that never goes back in time although messages and computers fail, and state truthfully what this costs.",
    ticket="""
    Five village clinics share one fact: which doctor is on call tonight. Each clinic keeps a copy on a small computer, because the line between the villages fails often. Last Tuesday the plan changed from Adams to Brook, and the office saw no error. An hour later a nurse asked the system and got Adams, who was asleep at home. A patient waited 20 minutes longer.

    `python3 demo.py` shows a night of this kind. The contract at the top of `register.py` says what the clinics need. The present code does not keep it: it takes the first answer, ignores `needed`, and lets old messages replace new ones.

    The clinics also want an honest sheet for the wall. It says what the fast setting (`needed = 1`) and the careful setting (`needed = 3`) guarantee, and how long people wait. Fill in `claims.py`.

    You may change `register.py` and `claims.py`. A central server, more computers and clocks are not available. This is a lab without guidance, so plan the cases on paper first.
    """,
    files={"cluster.py": CLUSTER, "register.py": STARTER, "claims.py": CLAIMS, "demo.py": DEMO},
    editable=["register.py", "claims.py"],
    visible=HARNESS + HELP + r'''
@case("a computer keeps the newer record when an old one arrives late")
def _():
    old, new = cluster.Record((3, "a"), "Adams"), cluster.Record((4, "a"), "Brook")
    got = register.keep(new, old)
    if got != new:
        return f"kept {got}"

@case("a confirmed write is seen by another client while two computers are down")
def _():
    c, _ = setup()
    one, two = register.Register(c, "one", 3), register.Register(c, "two", 3)
    one.write("Adams")
    c.down = {"c1", "c2"}
    one.write("Brook")
    c.down = {"c3", "c4"}
    got = result(two.read)
    if got != "Brook":
        return f"read gave {got!r}, expected 'Brook'"

@case("with three computers down, needed = 3 says Unavailable")
def _():
    c, _ = setup()
    one = register.Register(c, "one", 3)
    one.write("Adams")
    c.down = {"c1", "c3", "c5"}
    got = result(one.read), result(one.write, "Brook")
    if got != ("Unavailable", "Unavailable"):
        return f"read and write gave {got}"

@case("a write that only one computer confirms is not a success")
def _():
    c, weather = setup()
    weather.update({("store", name): "lost" for name in FIVE[1:]})
    got = result(register.Register(c, "one", 3).write, "Adams")
    if got is None:
        return "write returned as if the value were safe"

@case("waiting_time")
def _():
    got = claims.waiting_time([30, 2, 80, 9, 31], 3)
    if got != 30:
        return f"three answers from 30, 2, 80, 9, 31 ms take 30 ms, got {got}"

@case("every line of the sheet has two answers")
def _():
    empty = [line for line, pair in claims.CLAIMS.items() if len(pair) != 2 or not all(type(x) is bool for x in pair)]
    if empty:
        return f"{len(empty)} lines are not True or False yet, the first is: {empty[0]}"

done()
''',
    heldout=HARNESS + HELP + r'''
@case("the kept record does not depend on the order or number of arrivals")
def _():
    records = [cluster.Record(s, v) for s, v in (((1, "a"), "p"), ((2, "a"), "q"), ((2, "b"), "r"), ((1, "z"), "s"))]
    for order in itertools.permutations(records + records[1:3]):
        now = cluster.Record()
        for record in order:
            now = register.keep(now, record)
        if now != records[2]:
            return f"after {[r.stamp for r in order]} it kept {now.stamp}, the highest stamp is (2, 'b')"

@case("a confirmed write is visible whichever two computers are down before and after")
def _():
    for before in itertools.combinations(FIVE, 2):
        for after in itertools.combinations(FIVE, 2):
            c, _ = setup()
            one, two = register.Register(c, "one", 3), register.Register(c, "two", 3)
            one.write("old")
            c.down = set(before)
            if result(two.write, "new") is not None:
                return f"the write failed although only {before} were down"
            c.down = set(after)
            got = result(one.read)
            if got != "new":
                return f"written while {before} were down, read while {after} were down: got {got!r}"

@case("three computers with needed = 2 work the same way")
def _():
    names = ["x", "y", "z"]
    for before in names:
        for after in names:
            c, _ = setup(names)
            one, two = register.Register(c, "one", 2), register.Register(c, "two", 2)
            c.down = {before}
            one.write("new")
            c.down = {after}
            got = result(two.read)
            if got != "new":
                return f"written without {before}, read without {after}: got {got!r}"
    c.down = {"x", "y"}
    if result(one.write, "more") != "Unavailable":
        return "one computer of three is not enough for needed = 2"

@case("Unavailable means that nothing was sent")
def _():
    c, weather = setup()
    one = register.Register(c, "one", 3)
    one.write("Adams")
    before = dict(c.data)
    weather.update({("fetch", "c1"): "lost", ("fetch", "c2"): "silent", ("fetch", "c4"): "late"})
    got = result(one.write, "Brook")
    if got != "Unavailable":
        return f"only two stamps could be read, but write gave {got!r}"
    if c.data != before or c.late:
        return "the write said Unavailable, but a computer has received the new record"

@case("a write without enough confirmations is Unknown, also if all computers have stored it")
def _():
    for problem, count in (("lost", 3), ("silent", 3), ("late", 3), ("silent", 5), ("lost", 5)):
        c, weather = setup()
        weather.update({("store", name): problem for name in FIVE[:count]})
        got = result(register.Register(c, "one", 3).write, "Adams")
        if got != "Unknown":
            return f"{count} answers were missing ({problem}), and write gave {got!r}. The office must learn that the outcome is open"

@case("a value that was read once does not disappear again")
def _():
    c, weather = setup()
    office, nurse, other = (register.Register(c, n, 3) for n in ("office", "nurse", "other"))
    office.write("Adams")
    weather.update({("store", name): "lost" for name in FIVE[1:]})
    result(office.write, "Brook")           # reaches c1 only
    weather.clear()
    c.down = {"c4", "c5"}
    first = result(nurse.read)
    c.down = {"c1", "c2"}
    second = result(other.read)
    if (first, second) != ("Brook", "Brook"):
        return f"Brook reached one computer. The first read gave {first!r}, the next one {second!r}"

@case("read gives no value that it cannot make safe")
def _():
    c, weather = setup()
    office, nurse = register.Register(c, "office", 3), register.Register(c, "nurse", 3)
    office.write("Adams")
    weather.update({("store", name): "lost" for name in FIVE[1:]})
    result(office.write, "Brook")
    got = result(nurse.read)
    if got != "Unavailable":
        return f"Brook is on one computer and cannot be copied, but read returned {got!r}. The next read may say Adams"

@case("a client never uses the same stamp for two values")
def _():
    c, weather = setup()
    office, nurse = register.Register(c, "office", 3), register.Register(c, "nurse", 3)
    weather.update({("store", name): "lost" for name in FIVE[1:]})
    result(office.write, "Adams")           # Unknown, reaches c1 only
    weather.clear()
    c.down = {"c1"}
    if result(office.write, "Brook") is not None:
        return "four computers are up, so the second write must succeed"
    c.down = {"c4", "c5"}
    got = result(nurse.read)
    if got != "Brook":
        return f"Brook was confirmed after Adams had ended in Unknown, but read gave {got!r}"

@case("needed = 1 works with a single computer")
def _():
    for alive in FIVE:
        c, _ = setup()
        c.down = set(FIVE) - {alive}
        one = register.Register(c, "one", 1)
        got = result(one.read), result(one.write, "Adams"), result(one.read)
        if got != (None, None, "Adams"):
            return f"only {alive} is up: read, write, read gave {got}"

def night(seed):
    """One random night. Returns a reason if some read cannot be explained by any order of the writes."""
    r = random.Random(seed)
    risk = r.choice([0.05, 0.2, 0.4])
    c = cluster.Cluster(FIVE, register.keep,
                        lambda action, name: r.choice(["lost", "silent", "late", "twice"]) if r.random() < risk else None)
    clients = [register.Register(c, name, 3) for name in "abc"]
    current, open_writes, refused, log = None, set(), set(), []
    for number in range(1, 31):
        c.down = set(r.sample(FIVE, r.choice([0, 1, 2, 2, 3])))
        while c.late and r.random() < 0.4:
            c.deliver(r.randrange(len(c.late)))
        who = r.choice(clients)
        if r.random() < 0.45:
            got = result(who.write, number)
            log.append(f"write {number}: {got or 'ok'}")
            if got is None:
                current = number
            elif got == "Unknown":
                open_writes.add(number)
            else:
                refused.add(number)
        else:
            got = result(who.read)
            log.append(f"read: {got}")
            if got == "Unknown":
                return "read raised Unknown"
            if got == "Unavailable" or got == current:
                continue
            if got in open_writes:          # the open write has taken effect now
                open_writes.discard(got)
                current = got
            elif got in refused:
                return f"night {seed}: read {got}, whose write was reported as Unavailable. " + ", ".join(log[-6:])
            else:
                return f"night {seed}: read {got}, but {current} was already certain. " + ", ".join(log[-6:])

@case("500 random nights with lost, late and doubled messages")
def _():
    for seed in range(500):
        why = night(seed)
        if why:
            return why

@case("waiting_time with missing computers")
def _():
    tries = [(([2, 9, 30, 31, 80], 1), 2), (([80, 31, 30, 9, 2], 5), 80), (([None, 9, None, 31, 5], 3), 31),
             (([None, None, None, 31, 5], 3), None), (([7, 7, 7], 2), 7), (([0, None], 1), 0)]
    for args, want in tries:
        got = claims.waiting_time(list(args[0]), args[1])
        if got != want:
            return f"waiting_time{args} should be {want}, got {got}"

TRUTH = {
    "a read after a confirmed write never shows an older value": ((False, True), "with 1, the only computer that confirmed may be down when somebody reads. Two groups of 3 out of 5 always share a computer"),
    "two reads, one after the other, never go back in time": ((False, True), "with 1, the second read may ask a computer that has not heard the news"),
    "with 2 computers down and a good line, reading and writing still work": ((True, True), "three computers are left, which is enough for both settings"),
    "with 3 computers down and a good line, reading and writing still work": ((True, False), "two computers are left: enough for 1, too few for 3"),
    "a write that ended in Unknown will never be seen": ((False, False), "the record may be stored already, or it may still be on its way"),
}
for line, (want, why) in TRUTH.items():
    @case("the sheet is true: " + line)
    def _():
        got = claims.CLAIMS.get(line)
        if got is None or tuple(got) != want:
            return f"the sheet says {got}. Think of this: {why}"

done()
''',
    solution={"register.py": SOL, "claims.py": CLAIMS_SOL},
    wrong=[
        ("a read returns the newest value but does not spread it", {
            "register.py": SOL.replace("        holders = sum(record.stamp == newest.stamp for record in records)\n        if holders < self.needed and self._store_all(newest) < self.needed:\n            raise Unavailable(\"the newest value is not safe yet\")\n", ""),
            "claims.py": CLAIMS_SOL}),
        ("forgets its own counter after an Unknown write", {
            "register.py": SOL.replace("max(seen, self.last_counter) + 1", "seen + 1"), "claims.py": CLAIMS_SOL}),
        ("reports a write with an open outcome as Unavailable", {
            "register.py": SOL.replace('raise Unknown("sent', 'raise Unavailable("sent'), "claims.py": CLAIMS_SOL}),
        ("compares only the counter of two stamps", {
            "register.py": SOL.replace("incoming.stamp > stored.stamp", "incoming.stamp[0] >= stored.stamp[0]"), "claims.py": CLAIMS_SOL}),
        ("the sheet promises that an Unknown write is gone", {
            "register.py": SOL, "claims.py": CLAIMS_SOL.replace('never be seen": (False, False)', 'never be seen": (False, True)')}),
    ],
    hints=[
        "Draw five boxes. Mark three that confirm a write, then mark any three that answer a read. Can the two groups miss each other?",
        "A write needs a stamp that is higher than every confirmed one. Where can it learn the highest confirmed stamp? How many computers must it ask?",
        "Suppose a write reached one computer and ended in Unknown. One nurse reads the new name, the next nurse reads the old one. What could the first read do before it returns?",
        "The office gets Unknown for Adams and then writes Brook. If the only computer that knows Adams is down, which counter would the office pick for Brook? What must it remember by itself?",
        "Both `write` and `read` have two rounds: collect records from `needed` computers, then send one record to all and count the confirmations. They differ in which record they send, and in what a failed second round means.",
    ],
    notes="""
    The solution is the classic register on overlapping majorities. Two groups of 3 out of 5 share at least one computer, so a read always meets a confirmed write. The write-back in `read` is the step that most strong students miss: without it, a value that sits on one computer can be seen and then vanish.

    A read may always write back, or only when fewer than `needed` answers hold the newest stamp. Both are right. The second saves a round in the usual case.

    The cost is visible in three numbers. With delays of 2, 9, 30, 31 and 80 ms, the fast setting reads in 2 ms and the careful one in 30, or 60 if it has to spread the value. A careful write takes 60 for its two rounds. And the careful setting stops when three computers are down.

    Look for honesty about Unknown. A learner who retries silently or calls it a failure has hidden the most important fact. The register does not support *read, add one, write* safely: two clients can read the same number.
    """,
    dims=["requirements", "correctness", "design", "reliability", "performance", "communication"], prereqs=("E08-L04",),
    questions=[
        ("q1", "Five computers answer after 2, 9, 30, 31 and 80 ms. Each round asks all of them at once. How long does a careful write (`needed = 3`) take when nothing fails?", "60 ms",
         "The third answer arrives after 30 ms. A write has two rounds: learn the stamps, then send the record. 30 + 30 = 60.", ["6 ms", "30 ms", "60 ms", "160 ms"]),
        ("q2", "How many of seven computers may be down if every operation needs a majority?", "3",
         "A majority of seven is four. 7 - 4 = 3 may be missing.", ["2", "3", "4", "6"]),
    ],
    failure_injection="Lost, silent, late and doubled messages, computers that go down and come back with old data, and 500 seeded random nights.",
    change_request="The clinics now want to count free beds with *read, subtract one, write*. Show a run in which two clinics give away the same bed, and say what the register would need to prevent it.",
    recovery="Copy the contract into a table with one row per exception. Then make the two rounds work without any trouble before you add failures.",
)

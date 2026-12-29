"""E12-X05: a program that decides whether a release goes on."""
from authoring import lab
from strands.e05_harness import HARNESS

CONTROL_DOC = r'''
"""Decides how far a new release of the ferry app goes. It decides from numbers, and it survives a restart.

STAGES are the shares of the phones in percent. A rollout begins at the first stage. Time is a whole number of minutes.

Rollout(now)                a new rollout that begins now
status                      "running", "finished" (everybody has the new version) or "stopped" (nobody has it)
percent                     the present share. 0 after a stop, 100 after the end.

receive(report, now)        numbers from the phones:
        {"id": 17, "percent": 10, "old": [bookings, failed], "new": [bookings, failed]}
    Reports can arrive twice and late. A report counts only if the rollout is running, its id has not been
    counted before, and it was measured at the present share. All other reports are ignored completely.

decide(now)                 returns "stop", "wait", "advance" or "finish". The first rule that fits decides:
    1. "wait"       The rollout is not running.
    2. "stop"       The new version has at least 100 bookings in this stage, and its failure rate is more
                    than 2 percentage points above the old one.
    3. "stop"       120 minutes or more have passed since the last report that counted in this stage, or
                    since the stage began if there was none. Nobody can see what this release does.
    4. "advance"    The stage has lasted at least 60 minutes, the last report that counted is at most
                    30 minutes old, the new version has at least 500 bookings in this stage, and its rate
                    is at most 0.5 percentage points above the old one. In the last stage: "finish".
    5. "wait"       Everything else.
    "advance" begins the next stage now, with all counts at zero. "stop" and "finish" end the rollout.

The old rate is the one of the present stage if the old version has at least 100 bookings in it. Otherwise it is the
last old rate of an earlier stage that had at least 100. (In the last stage nobody uses the old version any more.)
If there is no such rate at all, rules 2 and 4 do not fit.
All comparisons are exact. A difference of exactly 2 points does not stop, and exactly 0.5 points may advance.

save()                      the whole state as a JSON text
Rollout.load(text)          a rollout that goes on exactly as the saved one would have
"""
import json

STAGES = [1, 10, 50, 100]

'''

CONTROL_OLD = CONTROL_DOC + r'''
class Rollout:
    def __init__(self, now):
        self.status = "running"
        self.percent = STAGES[0]
        self.reports = []

    def receive(self, report, now):
        self.reports.append(report)

    def decide(self, now):
        bookings = sum(r["new"][0] + r["old"][0] for r in self.reports)
        failed = sum(r["new"][1] + r["old"][1] for r in self.reports)
        if failed / bookings > 0.02:
            self.status, self.percent = "stopped", 0
            return "stop"
        if self.percent == 100:
            self.status = "finished"
            return "finish"
        self.percent = STAGES[STAGES.index(self.percent) + 1]
        return "advance"

    def save(self):
        return json.dumps({"percent": self.percent})

    @classmethod
    def load(cls, text):
        rollout = cls(0)
        rollout.percent = json.loads(text)["percent"]
        return rollout
'''

CONTROL_SOL = CONTROL_DOC.replace("import json\n", "import json\nfrom fractions import Fraction\n") + r'''
def rate(bookings, failed):
    return Fraction(failed, bookings)


class Rollout:
    def __init__(self, now):
        self.status = "running"
        self.percent = STAGES[0]
        self._seen = set()          # ids of all reports that have counted, over all stages
        self._old_rate = None       # [bookings, failed] of the last stage with enough bookings of the old version
        self._begin(now)

    def _begin(self, now):
        self._started = self._heard = now
        self._old, self._new = [0, 0], [0, 0]

    def receive(self, report, now):
        if self.status != "running" or report["id"] in self._seen or report["percent"] != self.percent:
            return
        self._seen.add(report["id"])
        self._heard = now
        for total, part in ((self._old, report["old"]), (self._new, report["new"])):
            total[0] += part[0]
            total[1] += part[1]

    def _difference(self):
        """How far the new failure rate is above the old one. None if it cannot be known."""
        old = self._old if self._old[0] >= 100 else self._old_rate
        if old is None or self._new[0] == 0:
            return None
        return rate(*self._new) - rate(*old)

    def decide(self, now):
        if self.status != "running":
            return "wait"
        difference = self._difference()
        too_bad = difference is not None and self._new[0] >= 100 and difference > Fraction(2, 100)
        if too_bad or now - self._heard >= 120:
            self.status, self.percent = "stopped", 0
            return "stop"
        good = difference is not None and self._new[0] >= 500 and difference <= Fraction(5, 1000)
        if not good or now - self._started < 60 or now - self._heard > 30:
            return "wait"
        if self.percent == STAGES[-1]:
            self.status = "finished"
            return "finish"
        if self._old[0] >= 100:
            self._old_rate = self._old
        self.percent = STAGES[STAGES.index(self.percent) + 1]
        self._begin(now)
        return "advance"

    def save(self):
        return json.dumps({
            "status": self.status, "percent": self.percent, "seen": sorted(self._seen), "old_rate": self._old_rate,
            "started": self._started, "heard": self._heard, "old": self._old, "new": self._new,
        })

    @classmethod
    def load(cls, text):
        data = json.loads(text)
        rollout = cls(data["started"])
        rollout.status, rollout.percent = data["status"], data["percent"]
        rollout._seen, rollout._old_rate = set(data["seen"]), data["old_rate"]
        rollout._heard, rollout._old, rollout._new = data["heard"], data["old"], data["new"]
        return rollout
'''

lab(
    id="E12-X05", slot="unassisted", title="Nobody watches the dashboard at lunch", family="e12-rollout-control", skill="incident-diagnosis", minutes=100,
    objective="Build a controller that advances, waits or stops a release from late, repeated and missing measurements, and that survives a restart.",
    ticket="""
    A ferry company releases its booking app in four stages. Until now a person looked at a dashboard and pressed *Next stage*. Last month the new version failed for four percent of the passengers. The dashboard showed all bookings together, and in the first stage only one booking in a hundred used the new version. The total looked fine. Then lunch came, and the rollout stood at 100 percent before anybody noticed.

    A program will decide now. The first draft in `control.py` repeats the mistakes of the dashboard, and it forgets nearly everything when the server restarts.

    Write the class `Rollout`. The contract at the top is complete. The reports come from phones on ships: they arrive late, twice, or not at all. The controller must never advance because it knows nothing. All numbers are invented, and nothing is really released.
    """,
    files={"control.py": CONTROL_OLD}, editable=["control.py"],
    visible=HARNESS + r'''
Rollout = use("control").Rollout

def report(i, percent, old, new):
    return {"id": i, "percent": percent, "old": list(old), "new": list(new)}

@case("a good first stage advances after an hour, not before")
def _():
    r = Rollout(0)
    r.receive(report(1, 1, (50000, 400), (600, 5)), 50)
    got = [r.decide(55), r.decide(60)]
    if got != ["wait", "advance"] or r.percent != 10:
        return f"decisions {got}, share {r.percent}"

@case("a bad new version stops, although the total looks fine")
def _():
    r = Rollout(0)
    r.receive(report(1, 1, (50000, 400), (600, 24)), 20)
    got = r.decide(20)
    if (got, r.status, r.percent) != ("stop", "stopped", 0):
        return f"decision {got!r}, status {r.status!r}, share {r.percent}"

@case("without reports nothing advances")
def _():
    got = Rollout(0).decide(60)
    if got != "wait":
        return f"after an hour of silence the decision is {got!r}"

done()
''',
    heldout=HARNESS + r'''
import json, random
from fractions import Fraction
control = use("control")
Rollout, STAGES = control.Rollout, [1, 10, 50, 100]

def report(i, percent, old, new):
    return {"id": i, "percent": percent, "old": list(old), "new": list(new)}

def shows(r, *want):
    got = (r.status, r.percent)
    return None if got == want else f"status and share are {got}, expected {want}"

def at_stage(percent, old=(10000, 100), new=(1000, 10)):
    """A rollout that has reached this share. Returns it and the minute in which the stage began."""
    r, now = Rollout(0), 0
    for i, stage in enumerate(STAGES):
        if stage == percent:
            return r, now
        r.receive(report(-1 - i, stage, old, new), now + 60)
        now += 60
        got = r.decide(now)
        if got != "advance":
            raise AssertionError(f"a good stage at {stage} percent gave {got!r}")

@case("from the first stage to the end")
def _():
    r, now = at_stage(100)
    r.receive(report(9, 100, (0, 0), (5000, 60)), now + 59)
    got = [r.decide(now + 59), r.decide(now + 60), r.decide(now + 61), r.decide(now + 9999)]
    if got != ["wait", "finish", "wait", "wait"]:
        return f"decisions in the last stage: {got}"
    return shows(r, "finished", 100)

@case("the last stage is compared with the old rate from before")
def _():
    r, now = at_stage(100)
    r.receive(report(9, 100, (0, 0), (5000, 160)), now + 5)
    if r.decide(now + 5) != "stop":
        return "3.2 % failures against 1 % before must stop the rollout, also when nobody uses the old version any more"
    r, now = at_stage(100)
    r.receive(report(9, 100, (99, 90), (5000, 60)), now + 60)
    got = r.decide(now + 60)
    return None if got == "finish" else f"99 bookings of the old version are too few for a rate, the decision was {got!r}"

@case("the old rate of the present stage goes first")
def _():
    r, now = at_stage(10)
    r.receive(report(9, 10, (1000, 50), (1000, 52)), now + 60)
    if r.decide(now + 60) != "advance":
        return "old and new both rose to 5 %. This is not the fault of the new version"
    r.receive(report(10, 50, (60, 0), (600, 32)), now + 120)
    got = r.decide(now + 120)
    return None if got == "advance" else f"the newest old rate with enough bookings is 5 %, the decision was {got!r}"

@case("the borders of the differences are exact")
def _():
    for old, new, want in (((200, 1), (1000, 25), "wait"), ((1000, 15), (1000, 35), "wait"), ((1000, 15), (1000, 36), "stop"), ((1000, 10), (1000, 15), "advance"),
                           ((1000, 29), (1000, 34), "advance"), ((1000, 10), (2000, 31), "wait"), ((1000, 57), (1000, 77), "wait"), ((1000, 100), (1000, 0), "advance"),
                           ((3000, 1), (3000, 61), "wait"), ((3000, 1), (3000, 62), "stop"), ((3000, 7), (3000, 22), "advance")):
        r = Rollout(0)
        r.receive(report(1, 1, old, new), 60)
        got = r.decide(60)
        if got != want:
            return f"old {old}, new {new}: expected {want!r}, got {got!r}"

@case("small numbers decide nothing")
def _():
    for new, old, want in (((99, 99), (1000, 10), "wait"), ((100, 4), (1000, 10), "stop"), ((499, 0), (1000, 10), "wait"), ((500, 0), (1000, 10), "advance"),
                           ((600, 600), (99, 0), "wait"), ((600, 0), (99, 0), "wait"), ((600, 600), (100, 0), "stop"), ((0, 0), (1000, 10), "wait")):
        r = Rollout(0)
        r.receive(report(1, 1, old, new), 60)
        got = r.decide(60)
        if got != want:
            return f"new {new}, old {old}: expected {want!r}, got {got!r}"

@case("silence: 30 minutes delay the next stage, 120 minutes stop")
def _():
    for last, now, want in ((60, 90, "advance"), (60, 91, "wait"), (60, 179, "wait"), (60, 180, "stop"), (0, 60, "wait")):
        r = Rollout(0)
        r.receive(report(1, 1, (1000, 10), (1000, 10)), last)
        got = r.decide(now)
        if got != want:
            return f"last report in minute {last}, now {now}: expected {want!r}, got {got!r}"
    r = Rollout(1000)
    got = [r.decide(1119), r.decide(1120)]
    if got != ["wait", "stop"]:
        return f"a stage without any report, after 119 and 120 minutes: {got}"
    r, now = at_stage(50)
    got = [r.decide(now + 119), r.decide(now + 120)]
    return None if got == ["wait", "stop"] else f"no report since the third stage began: {got}"

@case("a report counts only once, and only for its own stage")
def _():
    r = Rollout(0)
    for minute in (10, 20, 30):
        r.receive(report(7, 1, (1000, 10), (300, 3)), minute)
    r.receive(report(8, 10, (1000, 10), (300, 3)), 60)
    if r.decide(60) != "wait":
        return "300 bookings were counted several times, or a report from another share was counted"
    if r.decide(129) != "wait" or r.decide(130) != "stop":
        return "a repeated or foreign report is no sign of life. The last one that counted came in minute 10"
    r, now = at_stage(10)
    r.receive(report(50, 1, (1000, 10), (2000, 2000)), now + 1)
    r.receive(report(51, 10, (1000, 10), (600, 6)), now + 60)
    if r.decide(now + 60) != "advance":
        return "a late report from the first stage changed the second one"
    r.receive(report(51, 50, (1000, 10), (600, 600)), now + 61)
    if r.decide(now + 61) != "wait":
        return "an id that has counted in an earlier stage counted again"
    r.receive(report(50, 50, (1000, 10), (600, 6)), now + 120)
    got = r.decide(now + 120)
    return None if got == "advance" else "an ignored report must not use up its id"

@case("many small reports add up")
def _():
    r = Rollout(0)
    for i in range(60):
        r.receive(report(i, 1, (100, i % 2), (10, 1 if i % 20 == 0 else 0)), i)
    got = r.decide(60)
    return None if got == "advance" else f"600 bookings with 3 failures in 60 reports: {got!r}"

@case("a stopped or finished rollout stays as it is")
def _():
    r = Rollout(0)
    r.receive(report(1, 1, (1000, 0), (1000, 900)), 1)
    r.decide(1)
    for i, percent in enumerate((0, 1, 10)):
        r.receive(report(10 + i, percent, (1000, 10), (1000, 10)), 60)
    got = [r.decide(60), r.decide(500)]
    if got != ["wait", "wait"]:
        return f"after the stop: {got}"
    return shows(r, "stopped", 0)

@case("a restart at any moment changes nothing")
def _():
    seen = set()
    for seed in range(120):
        rng = random.Random(seed)
        one = two = None
        now, story, sent = rng.randrange(1000), [], []
        one, two = Rollout(now), Rollout(now)
        for step in range(40):
            now += rng.choice([1, 5, 20, 30, 31])
            if rng.random() < 0.7:
                if sent and rng.random() < 0.2:
                    r = rng.choice(sent)
                else:
                    n, m = rng.choice([50, 400, 3000]), rng.choice([20, 150, 600])
                    r = report(step, rng.choice([one.percent] * 5 + STAGES), (n, n // 100), (m, m * rng.choice([1, 1, 1, 1, 1, 6]) // 100))
                    sent.append(r)
                one.receive(json.loads(json.dumps(r)), now); two.receive(json.loads(json.dumps(r)), now)
            text = two.save()
            if not isinstance(text, str) or json.loads(text) is None:
                return "save() must return a JSON text"
            two = Rollout.load(text)
            a, b = one.decide(now), two.decide(now)
            story.append(a)
            if (a, one.status, one.percent) != (b, two.status, two.percent):
                return f"start value {seed}, step {step}: {a!r} at {one.percent} percent without a restart, {b!r} at {two.percent} percent with one"
        seen |= set(story)
    if not {"advance", "stop", "wait"} <= seen:
        return f"in 120 rollouts only these decisions were made: {seen}"

done()
''',
    solution={"control.py": CONTROL_SOL},
    wrong=[
        ("The state is saved without the ids of the reports. After a restart a report that arrives again is counted twice, and the stage advances with half of the evidence.", {
            "control.py": CONTROL_SOL.replace('"seen": sorted(self._seen)', '"seen": []')}),
        ("In the last stage nobody uses the old version, and the controller takes “no old rate” as “no difference”. Exactly there, with all passengers, it cannot stop any more.", {
            "control.py": CONTROL_SOL.replace('''        if old is None or self._new[0] == 0:
            return None
''', '''        if self._new[0] == 0:
            return None
        if self._old[0] < 100:
            return Fraction(0)
''')}),
        ("Every report counts as a sign of life, also a repeated one. A phone that sends the same old report again and again hides that no new numbers arrive.", {
            "control.py": CONTROL_SOL.replace('''        if self.status != "running" or''', '''        if self.status == "running":
            self._heard = now
        if self.status != "running" or''')}),
        ("The rates are compared as decimal fractions. 3.5 % minus 1.5 % is a tiny bit more than 0.02 in the computer, so a rollout stops at a difference that is allowed.", {
            "control.py": CONTROL_SOL.replace("return Fraction(failed, bookings)", "return failed / bookings").replace("Fraction(2, 100)", "0.02").replace("Fraction(5, 1000)", "0.005")}),
    ],
    hints=[
        "List what has to be remembered: status, share, two sums, two moments, the ids and one old rate. This list is also what `save` has to write.",
        "Write one function for the difference of the rates. It returns None if the difference cannot be known. Then the rules read almost like the contract.",
        "Which event resets which value? Put everything that belongs to one stage into one method that begins a stage.",
        "Work with the order of the rules. Rule 2 looks at the numbers, and rule 3 looks at the clock. Both stand before rule 4.",
        "`0.035 - 0.015 > 0.02` is True in Python. `fractions.Fraction` calculates exactly, and so do whole numbers after multiplying.",
    ],
    notes="""
    The core idea is that *not knowing* is a state of its own. Too few bookings, no old rate and no reports all mean: do not advance. If this lasts long enough, it means: stop.

    The last stage deserves a conversation. The comparison group disappears when everybody has the new version. The contract keeps the last known rate, which is good enough here. Real systems often keep a small group on the old version until the end.

    A restart is not a special case but a normal one. The test loads the state after every single step. A learner who writes a list of all remembered values first passes it without effort.

    The numbers 2, 0.5, 100 and 500 are a policy. Ask who should be allowed to change them, and whether that may happen during a rollout.
    """,
    dims=["correctness", "reliability", "requirements", "design"], prereqs=("E12-L03", "E12-L01"),
    failure_injection="Repeated, late and missing reports, exact borders, a comparison group that disappears, and a restart after every step.",
    change_request="Two versions shall be tried at the same time, against the same old one. What changes in the reports and in the state? How many bookings does each stage need now, and what does that do to the duration?",
    recovery="Begin with rules 1, 4 and 5 for one stage. Then add stopping, then the other stages, then the restart.",
)

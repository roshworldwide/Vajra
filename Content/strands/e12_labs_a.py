"""E12 labs X01-X02: reading a release from its telemetry, and choosing who gets a new feature."""
from authoring import lab
from strands.e05_harness import HARNESS

lab(
    id="E12-X01", slot="reading", title="Stop or go on?", family="e12-release-reading", skill="staged-rollout", minutes=25,
    objective="Read a rollout plan, a release log and a table of measurements, and decide whether a release may go on.",
    ticket="""
    A laundry with washing machines in forty houses has an app. People book a machine and open its door with their phone. Version 5.2 is being released in steps: first a few phones, then more. After each step the team looks at the numbers and decides.

    It is Wednesday, 12:00. The dashboard shows a success rate of 98.9 percent for all bookings together, which looks fine. Somebody asks whether the step to 50 percent can begin.

    Read `plan.md` first, then `releases.log`, then `telemetry.csv`. In the table, each row counts the bookings of one hour, for one version. `python3 summary.py` adds up the hours, so you do not have to. Decide with the numbers, not with a feeling. All data is invented.
    """,
    files={
        "plan.md": r'''
# Rollout of version 5.2

Steps: 1 % -> 10 % -> 50 % -> 100 % of the phones. The other phones keep version 5.1.

A step may begin only if, for the present step,

1. at least 24 hours have passed,
2. at least 500 bookings were made with 5.2,
3. the failure rate of 5.2 is at most 0.5 percentage points above the rate of 5.1 in the same hours.

If rule 3 is broken by more than 2 percentage points, and there are at least 500 bookings, the rollout is stopped:
all phones go back to 5.1. This takes about ten minutes and loses no bookings.

A failure is a booking that ends with an error message. A person who cancels is not a failure.
''',
        "releases.log": r'''
Mon 09:00  5.2 to 1 %     step begins
Tue 10:00  5.2 to 10 %    step begins (25 h, 512 bookings, failure rates 0.8 % and 0.8 %)
Tue 16:30  server: new certificate for the door service, all versions
Wed 08:00  server: price list for the holidays, all versions
''',
        "telemetry.csv": r'''
hour,version,bookings,failed,slowest_1_percent_ms
Wed 08,5.1,1820,15,410
Wed 08,5.2,196,8,430
Wed 09,5.1,2110,17,415
Wed 09,5.2,241,10,425
Wed 10,5.1,1975,15,405
Wed 10,5.2,215,9,440
Wed 11,5.1,1890,16,420
Wed 11,5.2,208,9,435
''',
        "summary.py": r'''
"""Adds up the hours of telemetry.csv for each version and for all together."""
import csv

totals = {}
with open("telemetry.csv", newline="") as file:
    for row in csv.DictReader(file):
        for name in (row["version"], "all"):
            bookings, failed = totals.get(name, (0, 0))
            totals[name] = (bookings + int(row["bookings"]), failed + int(row["failed"]))

for name, (bookings, failed) in totals.items():
    print(f"{name:4} {bookings:6} bookings {failed:4} failed {100 * failed / bookings:6.2f} %")
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "What is the failure rate of 5.2 on Wednesday from 8 to 12?", "about 4.2 %",
         "8 + 10 + 9 + 9 = 36 failures in 860 bookings. 36 / 860 is 4.19 percent.", ["about 1.1 %", "about 4.2 %", "about 0.8 %"]),
        ("q2", "Why does the dashboard with all bookings together look fine?", "Most bookings still come from 5.1 and hide the others",
         "Only about one booking in ten uses 5.2. All together, the rate is 1.14 percent. Only the split by version shows the difference.",
         ["The dashboard is broken", "Most bookings still come from 5.1 and hide the others", "Failures are counted a day later"]),
        ("q3", "What does the plan say now?", "Stop the rollout, all phones go back to 5.1",
         "4.19 - 0.81 is 3.4 percentage points, more than 2, and there are 860 bookings. This is the rule for stopping.",
         ["Begin the step to 50 %", "Wait until 24 hours have passed", "Stop the rollout, all phones go back to 5.1"]),
        ("q4", "Could the new certificate on Tuesday be the only reason for the failures of 5.2?", "No, it was changed for all versions, and 5.1 is fine",
         "It may play a part together with something new in 5.2. But the certificate alone would hit 5.1 as well.",
         ["Yes, it came shortly before", "No, it was changed for all versions, and 5.1 is fine", "Yes, certificates always do that"]),
        ("q5", "The step to 1 % had 512 bookings and equal rates. Name the best explanation of why the fault did not show there.", "Something changed later, or the few phones were not typical",
         "The numbers of step 1 were fine by the plan. The certificate, the price list, other houses or other phones came later. A step limits the damage. It does not prove that all is well.",
         ["The plan was not followed", "Something changed later, or the few phones were not typical", "500 bookings are always enough to find any fault"]),
        ("q6", "What do you do first: go back to 5.1, or search for the cause?", "Go back to 5.1",
         "Going back takes ten minutes and loses nothing, and every hour costs about nine bookings. The data for the search is kept.", ["Go back to 5.1", "Search for the cause", "Call all people whose booking failed"]),
    ],
    hints=[
        "Do not look at the dashboard number again. Ask: compared with what? The plan names the comparison.",
        "`python3 summary.py` prints the rate for each version. Then subtract one rate from the other.",
        "There are two limits in the plan, 0.5 and 2 percentage points. Check also the number of bookings.",
        "For each entry in the log, ask which versions it touches. A cause that touches all versions alone cannot explain a difference between them.",
    ],
    notes="""
    A release in steps needs three things: a comparison group, a rule that was written down before, and a way back. The learner meets all three.

    The total hides the fault, because the new version is only a tenth. This is the most important trap in reading telemetry. The second one is the wrong question *what is the cause?* at a moment when people cannot open their washing machine.

    If somebody wants to wait for the 24 hours, point to the plan again. The waiting time is a condition for going on and not for stopping.
    """,
    dims=["reliability", "communication", "requirements"], prereqs=("E12-L01",),
)

ROLL_DOC = r'''
"""Who gets a new feature? Everything here is calculated. No list of people is stored.

bucket(person, feature)
    A whole number from 0 to 9999 for this person and this feature.
    It is always the same: in every program run and on every computer. Calculate it like this:
        take the text  feature + ":" + person, encode it as UTF-8, and calculate its SHA-256 as a hexadecimal text,
        read the first 8 characters as a number with base 16, and take the remainder of a division by 10000.

is_on(person, feature, percent)
    True for about this percentage of all persons. percent is a number from 0 to 100, for example 0.5.
        0 means nobody, and 100 means everybody.
        If the percentage is raised, everybody who had the feature keeps it.
    An unusable percentage (below 0 or above 100) raises ValueError.
"""
import hashlib

'''

lab(
    id="E12-X02", slot="implement", title="Ten percent of the readers", family="e12-stable-share", skill="staged-rollout", minutes=25,
    objective="Choose a stable share of people for a new feature, so that a larger share always contains the smaller one.",
    ticket="""
    A town library has a reading app. A new page for returning books will be shown to 10 percent of the readers first. The first attempt used `random.random() < 0.1` each time the page was opened. Readers saw the new page, then the old one, then the new one again. The library got angry calls, and nobody could say who had seen what.

    The second attempt used `hash(name)`. It gave other results after each start of the program.

    Write `bucket` and `is_on` in `rollout.py`. Each reader gets a fixed number, calculated from the name of the feature and the reader. The contract at the top says exactly how, so that the phone and the server come to the same result. `python3 demo.py` shows a rollout in four steps.
    """,
    files={
        "rollout.py": ROLL_DOC + r'''
def bucket(person, feature):
    raise NotImplementedError


def is_on(person, feature, percent):
    raise NotImplementedError
''',
        "demo.py": r'''
"""Four steps of a rollout for 2000 invented readers. Run: python3 demo.py"""
from rollout import bucket, is_on

readers = [f"reader-{n}" for n in range(2000)]
print("reader-7 has the number", bucket("reader-7", "new-return-page"))
before = set()
for percent in (1, 10, 50, 100):
    now = {r for r in readers if is_on(r, "new-return-page", percent)}
    print(f"{percent:3} %: {len(now):4} readers, {len(before - now)} of the earlier ones lost it")
    before = now
''',
    },
    editable=["rollout.py"],
    visible=HARNESS + r'''
rollout = use("rollout")

@case("the number of a reader is the agreed one")
def _():
    got = [rollout.bucket("reader-7", "new-return-page"), rollout.bucket("reader-8", "new-return-page")]
    if got != [6765, 9581]:
        return f"reader-7 and reader-8 should have [6765, 9581], got {got}"

@case("nobody at 0 and everybody at 100 percent")
def _():
    for n in range(300):
        if rollout.is_on(f"r{n}", "f", 0) or not rollout.is_on(f"r{n}", "f", 100):
            return f"wrong for r{n}"

@case("about a tenth at 10 percent")
def _():
    count = sum(rollout.is_on(f"r{n}", "f", 10) for n in range(3000))
    if not 240 <= count <= 360:
        return f"{count} of 3000 readers have the feature"

done()
''',
    heldout=HARNESS + r'''
import hashlib
rollout = use("rollout")
PEOPLE = [f"reader-{n}" for n in range(3000)]

def number(person, feature):
    return int.from_bytes(hashlib.sha256(f"{feature}:{person}".encode("utf-8")).digest()[:4], "big") % 10000

@case("the numbers of many readers, also with other letters")
def _():
    for person in PEOPLE[:500] + ["Zoë", "李雷", "", "a:b", " "]:
        for feature in ("x", "neue-Übersicht"):
            got = rollout.bucket(person, feature)
            if got != number(person, feature):
                return f"bucket({person!r}, {feature!r}) is {got}, expected {number(person, feature)}"

@case("whoever has a feature keeps it when the share grows")
def _():
    before = set()
    for percent in (0, 0.01, 0.5, 1, 2.5, 10, 33, 50, 99, 99.99, 100):
        now = {p for p in PEOPLE if rollout.is_on(p, "page", percent)}
        if before - now:
            return f"at {percent} percent {len(before - now)} readers lost the feature"
        if abs(len(now) / 30 - percent) > 3:
            return f"at {percent} percent {len(now)} of 3000 readers have the feature"
        before = now

@case("the border is exact")
def _():
    for percent in (0.01, 0.5, 7, 10, 99.99):
        for person in PEOPLE[:1500]:
            want = number(person, "page") < round(percent * 100)
            if rollout.is_on(person, "page", percent) != want:
                return f"number {number(person, 'page')} at {percent} percent: expected {want}"

@case("two features choose different readers")
def _():
    one, two = ({p for p in PEOPLE if rollout.is_on(p, f, 10)} for f in ("page-a", "page-b"))
    if len(one & two) > 70:
        return f"{len(one & two)} readers got both features, about 30 were expected. The same people test everything"

@case("results are yes or no, and wrong shares are refused")
def _():
    if rollout.is_on("a", "b", 100) is not True or rollout.is_on("a", "b", 0) is not False:
        return "is_on must return True or False"
    for percent in (-1, 100.5, -0.001):
        try:
            got = rollout.is_on("a", "b", percent)
        except ValueError:
            continue
        return f"{percent} percent gave {got}"

done()
''',
    solution={"rollout.py": ROLL_DOC + r'''
def bucket(person, feature):
    code = hashlib.sha256(f"{feature}:{person}".encode("utf-8")).hexdigest()
    return int(code[:8], 16) % 10000


def is_on(person, feature, percent):
    if not 0 <= percent <= 100:
        raise ValueError(f"{percent} is not a percentage from 0 to 100")
    return bucket(person, feature) < round(percent * 100)
'''},
    wrong=[
        ("The number depends only on the person. The same tenth of the readers then tests every new feature, and the others never do.", {"rollout.py": ROLL_DOC + r'''
def bucket(person, feature):
    code = hashlib.sha256(f"{feature}:{person}".encode("utf-8")).hexdigest()
    return int(code[:8], 16) % 10000


def is_on(person, feature, percent):
    if not 0 <= percent <= 100:
        raise ValueError(f"{percent} is not a percentage from 0 to 100")
    return bucket(person, "") < round(percent * 100)
'''}),
        ("The percentage is part of the calculation. When the share grows from 10 to 50 percent, half of the first readers lose the page that they already know.", {"rollout.py": ROLL_DOC + r'''
def bucket(person, feature):
    code = hashlib.sha256(f"{feature}:{person}".encode("utf-8")).hexdigest()
    return int(code[:8], 16) % 10000


def is_on(person, feature, percent):
    if not 0 <= percent <= 100:
        raise ValueError(f"{percent} is not a percentage from 0 to 100")
    if percent in (0, 100):
        return percent == 100
    return bucket(person, f"{feature}@{percent}") < round(percent * 100)
'''}),
    ],
    questions=[("p1", "At 10 percent, everybody with a number below 1000 has the feature. Who gets it at 50 percent?", "Everybody with a number below 5000",
                "The first 1000 numbers are part of the first 5000. So nobody loses the feature.",
                ["Everybody with a number from 5000 to 9999", "Everybody with a number below 5000", "A new random half"])],
    hints=[
        "Follow the recipe for `bucket` word by word: join, encode, calculate, cut, convert, remainder. Print each step for one reader.",
        "`hashlib.sha256(...)` wants bytes. `.hexdigest()` gives the text, and `int(text, 16)` reads a number with base 16.",
        "There are 10000 numbers for 100 percent. How many numbers belong to 1 percent, and how many to 0.5 percent?",
        "Everybody below a border gets the feature. Raise the border, and nobody falls out.",
    ],
    notes="""
    The function is small, but it solves four problems at once: the choice is stable, it needs no storage, a growing share contains the smaller one, and different features choose different people.

    The name of the feature in the text matters. Without it the same readers would always be the first, with all the faults and none of the peace.

    `round(percent * 100)` is there because 0.07 * 100 is not exactly 7. Ask the learner to try `0.57 * 100` in Python.

    Point out that a stable share is not a fair sample of everything. If the numbers are compared later, people are compared, and not page views.
    """,
    dims=["correctness", "requirements"], prereqs=("E12-L01",),
    failure_injection="Shares that grow in small steps, borders with decimals, names in other scripts, and two features at the same time.",
    change_request="The people who work in the library want every new feature first, whatever their number is. Where do you add this, and why should they not be counted in the comparison of failure rates?",
)

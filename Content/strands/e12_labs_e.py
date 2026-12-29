"""E12-X06: a complete incident, from the first sign to the review. All farms and numbers are invented."""
import json

from authoring import lab
from strands.e05_harness import HARNESS

METERS = r'''
# Meters on the farms

| Type | Since | Sends | Example |
|---|---|---|---|
| A | always | only a value, in litres | {"value": 412} |
| A2 | last year | value and unit "l" | {"value": 380, "unit": "l"} |
| B | this month | value in kilograms, unit "kg" | {"value": 515, "unit": "kg"} |

One litre of milk weighs 1.03 kilograms. Farms are paid for whole litres, rounded to the nearest.
A unit that is not in this table is an error. The driver then enters the litres by hand.
'''

DAIRY_1 = r'''
"""The accounts of the farms that deliver milk to the dairy. Runs on the phone in each truck."""


def litres(reading):
    """Whole litres of one delivery. The meters are described in meters.md."""
    if "unit" in reading and reading["unit"] != "l":
        raise ValueError(f"unknown unit {reading['unit']!r}")
    return reading["value"]


def apply(accounts, event):
    """Adds one event to the accounts. The caller takes care that each event is applied only once."""
    account = accounts.setdefault(event["farm"], {"litres": 0, "paid_cents": 0, "phone": ""})
    if event["kind"] == "delivery":
        account["litres"] += litres(event["reading"])
    elif event["kind"] == "payment":
        account["paid_cents"] += event["cents"]
    elif event["kind"] == "correction":
        account["litres"] += event["litres"]


def statement(farm, account):
    return f"{farm}: {account['litres']} l"
'''

DAIRY_2 = DAIRY_1.replace('''    if "unit" in reading and reading["unit"] != "l":
        raise ValueError(f"unknown unit {reading['unit']!r}")
    return reading["value"]
''', '''    if reading.get("unit") == "l":
        return reading["value"]
    return round(reading["value"] * 100 / 103)          # kilograms
''')
DAIRY_3 = DAIRY_2.replace('''    return f"{farm}: {account['litres']} l"
''', '''    return f"{farm:10} {account['litres']:7} l   paid {account['paid_cents'] / 100:9.2f}"
''')
DAIRY_SOL = DAIRY_3.replace('''    if reading.get("unit") == "l":
        return reading["value"]
    return round(reading["value"] * 100 / 103)          # kilograms
''', '''    unit = reading.get("unit", "l")                     # meters of type A send no unit
    if unit == "l":
        return reading["value"]
    if unit == "kg":
        return round(reading["value"] * 100 / 103)
    raise ValueError(f"unknown unit {unit!r}")
''')


def _module(source):
    names = {}
    exec(source, names)
    return names


def _world():
    """Six days of deliveries. The accounts are calculated with the version that each truck had on that day."""
    code = {"4.1": _module(DAIRY_1), "4.2": _module(DAIRY_2), "4.3": _module(DAIRY_3)}
    true = _module(DAIRY_SOL)
    version = {(day, truck): "4.1" for day in range(10, 16) for truck in range(1, 5)}
    version.update({(12, 3): "4.2", (13, 3): "4.2", (13, 4): "4.2", (14, 3): "4.3", (14, 4): "4.3", (15, 3): "4.3", (15, 4): "4.3"})
    meter = {"Birk": {}, "Elm": {}, "Fern": {}, "Heath": {"unit": "kg"}, "Moor": {"unit": "l"}, "Willow": {}}
    route = {"Birk": 3, "Elm": 1, "Fern": 4, "Heath": 3, "Moor": 4, "Willow": 4}
    size = {"Birk": 412, "Elm": 655, "Fern": 298, "Heath": 515, "Moor": 380, "Willow": 187}
    events, telemetry, number = [], [], 200
    for day in range(10, 16):
        totals = {}
        for farm in meter:
            if (farm == "Willow" and day < 13) or (farm == "Heath" and day < 12):
                continue
            number += 1
            truck = route[farm] if (farm, day) != ("Fern", 14) else 2
            app = version[day, truck]
            event = {"number": number, "day": day, "truck": truck, "app": app, "kind": "delivery", "farm": farm,
                     "reading": {"value": size[farm] + (day * 37 + len(farm) * 11) % 29, **meter[farm]}}
            events.append(event)
            counts = totals.setdefault(truck, [app, 0, 0, 0])
            counts[1] += 1
            counts[2] += code[app]["litres"](event["reading"])
            counts[3] += true["litres"](event["reading"])
        for truck in sorted(totals):
            app, deliveries, counted, tank = totals[truck]
            telemetry.append(f"{day},{truck},{app},{deliveries},0,{counted},{tank}")
        if day == 11:
            number += 1
            events.append({"number": number, "day": day, "kind": "correction", "farm": "Moor", "litres": -5, "because": "spilled while loading"})
        if day == 14:
            number += 1
            events.append({"number": number, "day": day, "kind": "payment", "farm": "Fern", "cents": 61250})
        if day == 15:
            number += 1
            events.append({"number": number, "day": day, "kind": "correction", "farm": "Birk", "litres": 12, "because": "too few litres"})
            number += 1
            events.append({"number": number, "day": day, "kind": "correction", "farm": "Willow", "litres": 40, "because": "entered by hand, meter was off"})
    accounts = {"Birk": {"litres": 3710, "paid_cents": 148400, "phone": "555-0111"}, "Elm": {"litres": 5902, "paid_cents": 236080, "phone": "555-0112"},
                "Fern": {"litres": 2688, "paid_cents": 107520, "phone": "555-0113"}, "Moor": {"litres": 3421, "paid_cents": 136840, "phone": "555-0115"}}
    backups = {}
    for event in events:
        code[event.get("app", "4.1")]["apply"](accounts, event)
        backups[event["day"]] = json.dumps({"last": event["number"], "accounts": accounts}, indent=1)
        if event["day"] == 12 and "Heath" in accounts:
            accounts["Heath"]["phone"] = "555-0114"
        if event["day"] == 13 and "Willow" in accounts:
            accounts["Willow"]["phone"] = "555-0116"
        if event["day"] == 14:
            accounts["Elm"]["phone"] = "555-0199"
    accounts["Aspen"] = {"litres": 0, "paid_cents": 0, "phone": "555-0117"}
    current = json.dumps({"last": number, "accounts": accounts}, indent=1)
    lines = [json.dumps(event) for event in events]
    late = next(i for i, e in enumerate(events) if e["day"] == 13 and e["farm"] == "Fern")
    lines.insert(late + 6, lines.pop(late))                 # this phone had no signal for a while
    twice = next(i for i, e in enumerate(events) if e["day"] == 12 and e["farm"] == "Birk")
    lines.insert(twice + 3, lines[twice])                   # and this one sent an event two times
    bad = [e for e in events if e["kind"] == "delivery" and e["app"] != "4.1" and "unit" not in e["reading"]]
    missing = sum(true["litres"](e["reading"]) - code[e["app"]]["litres"](e["reading"]) for e in bad)
    return {"events": "\n".join(lines) + "\n", "telemetry": "day,truck,version,deliveries,errors,litres_counted,litres_in_tank\n" + "\n".join(telemetry) + "\n",
            "backup10": backups[10] + "\n", "backup13": backups[13] + "\n", "accounts": current + "\n", "farms": sorted({e["farm"] for e in bad}), "missing": missing}


WORLD = _world()

LOG = r'''
day  1  08:00  4.1 to 100 % of the trucks
day 10  22:00  backup-day10.json written
day 12  08:00  4.2 to 25 % (truck 3). Reads the new meters of type B. Released by Mika
day 13  08:00  4.2 to 50 % (trucks 3 and 4). No errors in the telemetry
day 13  22:00  backup-day13.json written
day 14  08:00  4.3 to 50 % (trucks 3 and 4). Nicer statements. Released by Mika
day 15  10:00  Birk calls: the statement shows too few litres. 12 litres added by hand
day 16  09:00  you take over
'''

REPAIR_DOC = r'''
"""Repairs the accounts after the incident. Everything is calculated, nothing is guessed.

A state is {"last": number of the last event in it, "accounts": {farm: {"litres", "paid_cents", "phone"}}}.

rebuild(backup, events, current)     returns the repaired state. The three arguments stay unchanged.
    - It begins with the accounts of the backup. They contain all events up to number backup["last"].
    - Each later event is applied once, with the repaired dairy.py, in the order of the numbers.
      The log can contain an event twice, and events can stand in the wrong order.
    - Corrections with "because": "too few litres" were made by hand to hide this fault. They are left out.
      All other corrections count.
    - Phone numbers are not in the log. For each farm in `current` the phone number is taken from there.
      A farm that exists only in `current` stays, as it is there.
    - "last" is the highest number among the backup and the events.
differences(before, after)           {farm: litres in after minus litres in before}, only for farms with a difference
"""
import dairy


'''

REPAIR_START = REPAIR_DOC + r'''def rebuild(backup, events, current):
    raise NotImplementedError


def differences(before, after):
    raise NotImplementedError
'''

REPAIR_SOL = REPAIR_DOC.replace("import dairy\n", "import copy\n\nimport dairy\n") + r'''def rebuild(backup, events, current):
    accounts = copy.deepcopy(backup["accounts"])
    later = {event["number"]: event for event in events if event["number"] > backup["last"]}
    for number in sorted(later):
        event = later[number]
        if event["kind"] == "correction" and event["because"] == "too few litres":
            continue
        dairy.apply(accounts, event)
    for farm, account in current["accounts"].items():
        if farm in accounts:
            accounts[farm]["phone"] = account["phone"]
        else:
            accounts[farm] = dict(account)
    return {"last": max([backup["last"], *later]), "accounts": accounts}


def differences(before, after):
    old, new = before["accounts"], after["accounts"]
    changes = {farm: new.get(farm, {"litres": 0})["litres"] - old.get(farm, {"litres": 0})["litres"] for farm in sorted({*old, *new})}
    return {farm: change for farm, change in changes.items() if change}
'''

TEST_START = r'''
"""The test that was missing. run(dairy) receives a version of dairy.py and raises AssertionError if it is faulty."""


def run(dairy):
    assert dairy.litres({"value": 380, "unit": "l"}) == 380
    assert dairy.litres({"value": 515, "unit": "kg"}) == 500


if __name__ == "__main__":
    import dairy
    run(dairy)
    print("passes")
'''

TEST_SOL = TEST_START.replace('''    assert dairy.litres({"value": 515, "unit": "kg"}) == 500
''', '''    assert dairy.litres({"value": 515, "unit": "kg"}) == 500
    # One case for every meter in meters.md. Type A sends no unit, and release 4.2 took its litres for kilograms.
    assert dairy.litres({"value": 412}) == 412
    try:
        dairy.litres({"value": 100, "unit": "gallon"})
    except ValueError:
        pass
    else:
        raise AssertionError("an unknown unit must be refused")
    accounts = {}
    dairy.apply(accounts, {"kind": "delivery", "farm": "Test", "reading": {"value": 1000}})
    assert accounts["Test"]["litres"] == 1000
''')

REVIEW_START = json.dumps({
    "first_bad_version": "", "good_backup": "", "began": "day ?? ??:??", "noticed": "day ?? ??:??", "hours_until_noticed": 0,
    "farms_with_too_few_litres": [], "litres_missing": 0, "what_happened": "", "how_we_prevent_it": "",
}, indent=1) + "\n"

REVIEW_SOL = json.dumps({
    "first_bad_version": "4.2", "good_backup": "backup-day10.json", "began": "day 12 08:00", "noticed": "day 15 10:00", "hours_until_noticed": 74,
    "farms_with_too_few_litres": WORLD["farms"], "litres_missing": WORLD["missing"],
    "what_happened": "Release 4.2 learned to read meters that send kilograms. It treated every reading without a unit as kilograms too. "
                     "Meters of type A send no unit, so their farms were credited about three percent too little. No error was raised.",
    "how_we_prevent_it": "A test now covers every meter type of the table. Each evening the counted litres are compared with the litres in the tank, "
                         "for each version, and a difference of more than one percent stops the rollout.",
}, indent=1) + "\n"

SHOW = r'''
"""Shows what your repair would change. It writes nothing. Run: python3 show.py backup-day10.json"""
import json
import sys

import dairy
import repair

backup, current = json.load(open(sys.argv[1])), json.load(open("accounts.json"))
events = [json.loads(line) for line in open("events.jsonl")]
repaired = repair.rebuild(backup, events, current)
for farm in sorted(repaired["accounts"]):
    print(dairy.statement(farm, repaired["accounts"][farm]))
print("differences:", repair.differences(current, repaired))
'''

FILES = {
    "dairy.py": DAIRY_3, "meters.md": METERS, "releases.log": LOG, "telemetry.csv": WORLD["telemetry"],
    "release.json": json.dumps({"version": "4.3", "percent": 50, "fallback": "4.2"}, indent=1) + "\n",
    "events.jsonl": WORLD["events"], "backup-day10.json": WORLD["backup10"], "backup-day13.json": WORLD["backup13"], "accounts.json": WORLD["accounts"],
    "repair.py": REPAIR_START, "show.py": SHOW, "test_dairy.py": TEST_START, "review.json": REVIEW_START,
}

TASKS = r'''
# Your five tasks, in this order

1. **Stop the damage.** `release.json` says which version is being rolled out, to how many percent of the trucks,
   and which version (`fallback`) all other trucks use. Set `percent` to 0. Make sure that the fallback is a version
   without the fault. The version under `version` stays as it is.
2. **Repair the program.** `dairy.litres` must follow every row of `meters.md`, also the last sentence.
3. **Repair the data.** Write `repair.py`. Its contract stands at its top. Choose the right backup.
   `python3 show.py backup-....json` shows the result. It writes nothing.
4. **Write the test that was missing.** `run(dairy)` in `test_dairy.py` must accept a good version, and reject
   4.2, 4.3 and every version that breaks a row of `meters.md` or accepts an unknown unit.
5. **Write the review** in `review.json`:

| Key | Meaning |
|---|---|
| first_bad_version, good_backup | a version, a file name |
| began, noticed | when the fault reached the first truck, and when somebody first noticed it: "day 7 08:00" |
| hours_until_noticed | the hours between the two |
| farms_with_too_few_litres | sorted names of all farms that the fault has credited too little, also if corrected by hand |
| litres_missing | how many litres too few, all farms together, before any correction by hand |
| what_happened, how_we_prevent_it | 15 to 80 words each. No names of people: the review asks what the system allowed, not who it was |
'''
FILES["tasks.md"] = TASKS

HISTORY = [
    ("Release 4.1", {"dairy.py": DAIRY_1, "meters.md": METERS.replace('| B | this month | value in kilograms, unit "kg" | {"value": 515, "unit": "kg"} |\n', ""),
                     "test_dairy.py": TEST_START.replace('    assert dairy.litres({"value": 515, "unit": "kg"}) == 500\n', "")}),
    ("Release 4.2: read the new meters that send kilograms", {"dairy.py": DAIRY_2, "meters.md": METERS, "test_dairy.py": TEST_START}),
    ("Release 4.3: statements with aligned columns", {"dairy.py": DAIRY_3}),
    ("Collect the data of the incident", {k: v for k, v in FILES.items() if k not in ("dairy.py", "meters.md", "test_dairy.py")}),
]

CHECK_HELP = r'''
import copy, json, random, types

def data(name):
    with open(name, encoding="utf-8") as f:
        return json.load(f)

def version(source):
    module = types.ModuleType("dairy")
    exec(source, module.__dict__)
    return module

BAD = r"""%s"""
''' % DAIRY_3.replace('"""', "'''")

lab(
    id="E12-X06", slot="transfer", title="Three percent less milk", family="e12-dairy-incident", skill="incident-diagnosis", minutes=140,
    objective="Lead a local incident from start to end: stop the rollout, repair program and data, write the missing test and a review with checked facts.",
    ticket="""
    A dairy collects milk from small farms. A phone in each truck reads the meter of the farm and credits the litres. On day 15 the farm Birk calls: the statement shows too few litres. Somebody has added 12 litres by hand and hoped that this was all. The telemetry shows zero errors, and the rollout of version 4.3 is still running.

    It is day 16, 09:00, and you take over. You have the release log, the telemetry, the log of all events, two backups, the present accounts and the history of the program in git. `tasks.md` lists five tasks in their order. Stop the damage first. A payment that was made, a phone number that was changed and a new farm must not get lost by the repair.

    Everything is a local simulation. All farms, people and numbers are invented.
    """,
    files=FILES, editable=["release.json", "dairy.py", "repair.py", "test_dairy.py", "review.json"], history=HISTORY,
    visible=HARNESS + CHECK_HELP + r'''
@case("the rollout is stopped")
def _():
    got = data("release.json")
    if got.get("percent") != 0:
        return f"4.3 still goes to {got.get('percent')} percent of the trucks"

@case("a meter that sends no unit measures litres")
def _():
    got = use("dairy").litres({"value": 412})
    if got != 412:
        return f"412 litres were credited as {got}"

@case("a small repair")
def _():
    account = {"litres": 100, "paid_cents": 0, "phone": "1"}
    events = [{"number": 6, "kind": "delivery", "farm": "Birk", "reading": {"value": 200}}, {"number": 5, "kind": "delivery", "farm": "Birk", "reading": {"value": 50}}]
    got = use("repair").rebuild({"last": 5, "accounts": {"Birk": account}}, events, {"last": 6, "accounts": {"Birk": {"litres": 294, "paid_cents": 0, "phone": "2"}}})
    if got != {"last": 6, "accounts": {"Birk": {"litres": 300, "paid_cents": 0, "phone": "2"}}}:
        return f"got {got}"

@case("your test rejects version 4.3")
def _():
    try:
        use("test_dairy").run(version(BAD))
    except AssertionError:
        return None
    return "it passes, so this release would go out again"

done()
''',
    heldout=HARNESS + CHECK_HELP + r'''
@case("release: stopped, with a good version for all trucks")
def _():
    got = data("release.json")
    if got != {"version": "4.3", "percent": 0, "fallback": "4.1"}:
        return f"release.json is {got}. Which version did all trucks use before the fault?"

@case("dairy: every row of the table of meters")
def _():
    litres = use("dairy").litres
    for value in list(range(0, 1200, 7)) + [515, 412, 1030]:
        for reading, want in (({"value": value}, value), ({"value": value, "unit": "l"}, value), ({"value": value, "unit": "kg"}, (200 * value + 103) // 206)):
            got = litres(reading)
            if got != want or type(got) is not int:
                return f"{reading} gives {got}, expected {want}"
    for unit in ("gallon", "", "KG", None):
        try:
            got = litres({"value": 5, "unit": unit})
        except ValueError:
            continue
        return f"the unit {unit!r} was accepted and gave {got}"

@case("dairy: the rest works as before")
def _():
    dairy, accounts = use("dairy"), {}
    for event in ({"kind": "delivery", "farm": "A", "reading": {"value": 103, "unit": "kg"}}, {"kind": "payment", "farm": "A", "cents": 70}, {"kind": "correction", "farm": "B", "litres": -3}):
        dairy.apply(accounts, event)
    if accounts != {"A": {"litres": 100, "paid_cents": 70, "phone": ""}, "B": {"litres": -3, "paid_cents": 0, "phone": ""}}:
        return f"accounts are {accounts}"
    if dairy.statement("A", accounts["A"]) != version(BAD).statement("A", accounts["A"]):
        return "the statement has changed"

def true_litres(reading):
    return (200 * reading["value"] + 103) // 206 if reading.get("unit") == "kg" else reading["value"]

def expected(backup, events, current):
    """The same rules, calculated farm by farm instead of event by event."""
    later = {e["number"]: e for e in events if e["number"] > backup["last"]}.values()
    farms = {}
    for farm in {*backup["accounts"], *current["accounts"], *(e["farm"] for e in later)}:
        mine = [e for e in later if e["farm"] == farm and e.get("because") != "too few litres"]
        old = backup["accounts"].get(farm)
        if old is None and not any(e["farm"] == farm for e in later):
            farms[farm] = current["accounts"][farm]
            continue
        old = old or {"litres": 0, "paid_cents": 0, "phone": ""}
        farms[farm] = {"litres": old["litres"] + sum(true_litres(e["reading"]) if e["kind"] == "delivery" else e.get("litres", 0) for e in mine),
                       "paid_cents": old["paid_cents"] + sum(e.get("cents", 0) for e in mine), "phone": current["accounts"].get(farm, old)["phone"]}
    return {"last": max([backup["last"]] + [e["number"] for e in later]), "accounts": farms}

def compare(got, want, story):
    if got == want:
        return None
    if not isinstance(got, dict) or set(got) != {"last", "accounts"} or got["last"] != want["last"]:
        return f"{story}: last should be {want['last']}, got {str(got)[:120]}"
    for farm in sorted({*got["accounts"], *want["accounts"]}):
        if got["accounts"].get(farm) != want["accounts"].get(farm):
            return f"{story}: {farm} should be {want['accounts'].get(farm)}, got {got['accounts'].get(farm)}"

@case("repair: the accounts of this incident")
def _():
    repair = use("repair")
    backup, current = data("backup-day10.json"), data("accounts.json")
    with open("events.jsonl", encoding="utf-8") as f:
        events = [json.loads(line) for line in f]
    before = copy.deepcopy((backup, events, current))
    got = repair.rebuild(backup, events, current)
    if (backup, events, current) != before:
        return "the backup, the events or the present accounts were changed. If the repair fails now, nothing is left to start from"
    want = expected(*before)
    why = compare(got, want, "repaired")
    if why:
        return why
    if repair.rebuild(backup, events, got) != got:
        return "repairing the repaired accounts changes them again"
    changes = repair.differences(current, got)
    true = {f: want["accounts"][f]["litres"] - current["accounts"][f]["litres"] for f in want["accounts"] if want["accounts"][f]["litres"] != current["accounts"][f]["litres"]}
    return None if changes == true else f"differences are {changes}, expected {true}"

@case("repair: 150 invented incidents")
def _():
    repair = use("repair")
    for seed in range(150):
        rng = random.Random(seed)
        names = ["Ash", "Beech", "Cedar", "Oak", "Pine"]
        def account():
            return {"litres": rng.randrange(5000), "paid_cents": rng.randrange(9999), "phone": str(rng.randrange(99))}
        backup = {"last": rng.randrange(5, 15), "accounts": {n: account() for n in rng.sample(names, rng.randint(0, 4))}}
        events = []
        for number in range(1, rng.randint(1, 30)):
            event = {"number": number, "farm": rng.choice(names), "kind": rng.choice(["delivery", "delivery", "payment", "correction"])}
            event.update({"delivery": {"reading": {"value": rng.randrange(900), **rng.choice([{}, {"unit": "l"}, {"unit": "kg"}])}}, "payment": {"cents": rng.randrange(9999)},
                          "correction": {"litres": rng.randrange(-20, 20), "because": rng.choice(["too few litres", "spilled", "too few litres in the tank"] if event["farm"] in backup["accounts"] else ["spilled"])}}[event["kind"]])
            events += [event] * rng.choice([1, 1, 1, 2])
        rng.shuffle(events)
        current = {"last": 30, "accounts": {n: account() for n in rng.sample(names + ["Yew"], rng.randint(0, 6))}}
        why = compare(repair.rebuild(copy.deepcopy(backup), copy.deepcopy(events), copy.deepcopy(current)), expected(backup, events, current), f"start value {seed}")
        if why:
            return why

@case("repair: differences between two states")
def _():
    a = {"last": 1, "accounts": {"Oak": {"litres": 5, "paid_cents": 0, "phone": ""}, "Yew": {"litres": 7, "paid_cents": 0, "phone": ""}, "Ash": {"litres": 0, "paid_cents": 0, "phone": ""}}}
    b = {"last": 2, "accounts": {"Oak": {"litres": 2, "paid_cents": 9, "phone": "1"}, "Yew": {"litres": 7, "paid_cents": 9, "phone": "1"}, "Fir": {"litres": 4, "paid_cents": 0, "phone": ""}}}
    got = use("repair").differences(a, b)
    return None if got == {"Oak": -3, "Fir": 4} else f"got {got}, expected Oak -3 and Fir 4"

GOOD = """
def litres(reading):
    factor = {"l": 1, "kg": 100 / 103}
    if reading.get("unit", "l") not in factor:
        raise ValueError(reading["unit"])
    return round(factor[reading.get("unit", "l")] * reading["value"])

def apply(accounts, event):
    a = accounts.setdefault(event["farm"], {"litres": 0, "paid_cents": 0, "phone": ""})
    a["litres"] += event.get("litres", 0) + (litres(event["reading"]) if "reading" in event else 0)
    a["paid_cents"] += event.get("cents", 0)

def statement(farm, account):
    return farm
"""

def rejected(source):
    """True if the learner's test finds a fault, a text if the test itself breaks."""
    try:
        use("test_dairy").run(version(source))
    except AssertionError:
        return True
    except Exception as e:
        return f"the test ends with {type(e).__name__}: {e}"
    return False

@case("test: accepts good versions")
def _():
    if rejected(GOOD) is not False:
        return "a correct version that is written in another way was rejected"
    with open("dairy.py", encoding="utf-8") as f:
        if rejected(f.read()) is not False:
            return "your own dairy.py was rejected"

@case("test: rejects every version that breaks the table")
def _():
    faults = {
        "4.3": BAD,
        "4.2, with the old statements": BAD.replace("statement(farm, account):", "statement(farm, account):\n    return farm\n    "),
        "one that reads kilograms as litres": GOOD.replace("100 / 103", "1"),
        "one that reads the unit l as kilograms": GOOD.replace("def litres(reading):", 'def litres(reading):\n    if reading.get("unit") == "l":\n        return round(reading["value"] * 100 / 103)'),
        "one that accepts any unit": GOOD.replace('raise ValueError(reading["unit"])', 'return reading["value"]'),
    }
    for name, source in faults.items():
        got = rejected(source)
        if got is not True:
            return f"version {name}: " + (got or "your test passes")

@case("review: the facts")
def _():
    got = data("review.json")
    for key, want in FACTS.items():
        value = got.get(key)
        if value != want:
            return f"{key} is {value!r}. That does not agree with the logs and the data"

@case("review: two short texts without names of people")
def _():
    got = data("review.json")
    for key in ("what_happened", "how_we_prevent_it"):
        text = str(got.get(key, ""))
        if not 15 <= len(text.split()) <= 80:
            return f"{key} has {len(text.split())} words, 15 to 80 are asked for"
        if "mika" in text.lower():
            return f"{key} names a person. Describe what the program and the process allowed"

done()
'''.replace("FACTS.items()", repr({k: v for k, v in json.loads(REVIEW_SOL).items() if k not in ("what_happened", "how_we_prevent_it")}) + ".items()"),
    solution={"dairy.py": DAIRY_SOL, "repair.py": REPAIR_SOL, "test_dairy.py": TEST_SOL, "review.json": REVIEW_SOL,
              "release.json": json.dumps({"version": "4.3", "percent": 0, "fallback": "4.1"}, indent=1) + "\n"},
    wrong=[
        ("The rollout is stopped, but all trucks fall back to 4.2. This is the version that brought the fault, so now every truck counts wrong and not only half of them.", {
            "release.json": json.dumps({"version": "4.3", "percent": 0, "fallback": "4.2"}, indent=1) + "\n", "dairy.py": DAIRY_SOL, "repair.py": REPAIR_SOL, "test_dairy.py": TEST_SOL, "review.json": REVIEW_SOL}),
        ("The repair replays the log line by line. An event that a phone has sent twice is credited twice, so the repair brings a new fault into the accounts.", {
            "release.json": json.dumps({"version": "4.3", "percent": 0, "fallback": "4.1"}, indent=1) + "\n", "dairy.py": DAIRY_SOL, "test_dairy.py": TEST_SOL, "review.json": REVIEW_SOL,
            "repair.py": REPAIR_SOL.replace('''    later = {event["number"]: event for event in events if event["number"] > backup["last"]}
    for number in sorted(later):
        event = later[number]
''', '''    later = sorted((event["number"] for event in events if event["number"] > backup["last"]))
    for event in sorted((e for e in events if e["number"] > backup["last"]), key=lambda e: e["number"]):
''')}),
        ("The corrections by hand stay in the accounts although the fault itself is now repaired. Birk is credited twice for the same missing litres.", {
            "release.json": json.dumps({"version": "4.3", "percent": 0, "fallback": "4.1"}, indent=1) + "\n", "dairy.py": DAIRY_SOL, "test_dairy.py": TEST_SOL, "review.json": REVIEW_SOL,
            "repair.py": REPAIR_SOL.replace('''        if event["kind"] == "correction" and event["because"] == "too few litres":
            continue
''', '')}),
        ("The state is rebuilt from backup and log alone. Phone numbers and a new farm that were entered later stand in no log, and they are lost.", {
            "release.json": json.dumps({"version": "4.3", "percent": 0, "fallback": "4.1"}, indent=1) + "\n", "dairy.py": DAIRY_SOL, "test_dairy.py": TEST_SOL, "review.json": REVIEW_SOL,
            "repair.py": REPAIR_SOL.replace('''    for farm, account in current["accounts"].items():
        if farm in accounts:
            accounts[farm]["phone"] = account["phone"]
        else:
            accounts[farm] = dict(account)
''', '')}),
    ],
    questions=[
        ("i1", "The column `errors` was 0 in every line of the telemetry. Which two columns show the fault anyway?", "litres_counted and litres_in_tank",
         "The program was sure of its result, so it reported no error. Only a second, independent measurement could contradict it.",
         ["deliveries and errors", "litres_counted and litres_in_tank", "day and truck"]),
        ("i2", "Each line of telemetry takes 300 bytes, a truck makes 200 deliveries a day, there are 50 trucks, and lines are kept for 100 days. How much is that?", "300 MB",
         "300 × 200 × 50 × 100 = 300,000,000 bytes. A sum for each truck and day, as in the table here, would need 1.5 MB and would have shown the fault.", ["3 MB", "300 MB", "30 GB"]),
    ],
    hints=[
        "Task 1 comes before any search for the cause. Compare `litres_counted` with `litres_in_tank` in `telemetry.csv`: with which version does the difference begin?",
        "`git log -p dairy.py` shows what each release has changed. Compare the new lines with each row of `meters.md`.",
        "A backup is good if it was written before the fault reached the first truck. `releases.log` has both times.",
        "For the repair, put the later events into a dictionary with the number as key. That solves the double event. Sorting the numbers solves the order.",
        "Ask for each value in `accounts.json`: does it follow from backup and log? If not, it must come from the present state.",
        "Write the review with a small script: go through all deliveries of 4.2 and 4.3 without a unit, and add up right minus wrong litres.",
    ],
    notes="""
    The order of the tasks is the first lesson: stop, repair, restore, test, review. A learner who begins with the cause leaves two trucks counting wrongly in the meantime.

    The fault is silent. No exception, no red line. What reveals it is a second measurement that does not come from the program: the tank. This is the independent oracle from the strand on quality, now in operation.

    The repair of the data has four traps: an event that was sent twice, an event that arrived late, a correction by hand that hides the fault, and values that stand in no log. Each has its counterpart in real incidents. The payment stays as it is, because the money has been paid.

    In the review, look at the sentence on prevention. "Be more careful" is not a measure. A test for each row of the table and a daily comparison with the tank are measures. The check reads only the facts, the length and the names. The quality of the two texts needs a human reader.
    """,
    dims=["reliability", "correctness", "testing", "communication"], prereqs=("E12-L03", "E12-L02"),
    failure_injection="A doubled and a late event, a damaged backup, corrections by hand, values outside the log, and 150 invented incidents.",
    change_request="The dairy wants to know within one hour if a new version counts wrongly. Which comparison do you run, how many deliveries does it need, and what does it cost to store its data for a year?",
    recovery="Do the five tasks one at a time and commit after each. Stopping the rollout and repairing `dairy.py` are small, and they already end the damage.",
)

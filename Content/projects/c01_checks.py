"""C01 room booking: one check per milestone, and one for the maintenance ticket. Registers nothing."""

CHECKS = {
    "m1": r'''
DOC = "docs/rules.md"

def answer(name):
    return re.split(r"[ ,;(]", fact(DOC, name))[0]

def number(name):
    m = re.search(r"\d+", fact(DOC, name))
    return int(m[0]) if m else None

@case("the two ends of a booking are decided")
def _():
    same("the porter's message of 13 January, 'Start of a booking'", "included", answer("Start of a booking"))
    same("the key that changes hands at 11:00, 'End of a booking'", "excluded", answer("End of a booking"))

@case("the three limits are written down in minutes")
def _():
    for name, minutes in (("Shortest booking", 15), ("Longest for a student", 120), ("Longest for a teacher", 480)):
        same(f"the message of 16 January, '{name}'", minutes, number(name))

@case("the five example wishes are decided")
def _():
    asked = {"A": ("11:00 to 12:00 after a booking from 10:00 to 11:00", "allowed"),
             "B": ("09:00 to 12:00 around a booking from 10:00 to 11:00", "refused"),
             "C": ("a student who asks for 08:00 to 10:00", "allowed"),
             "D": ("14:00 to 14:10 in a free room", "refused"),
             "E": ("10:59 to 11:30 after a booking from 10:00 to 11:00", "refused")}
    for letter, (given, expected) in asked.items():
        same(f"case {letter}, {given}", expected, answer(f"Case {letter}"))

@case("what the first version leaves out is named")
def _():
    out = fact(DOC, "Not in the first version")
    for word in ("coffee", "photo", "waiting list"):
        if word not in out:
            return f"given the message of the student council, expected 'Not in the first version' to name {word!r}, received {out!r}"

@case("the weekly seminar is promised for later")
def _():
    later = fact(DOC, "Later")
    if not re.search(r"week|seminar|series|recurr", later):
        return f"given the message of Dr Okafor, expected 'Later' to name the weekly seminar, received {later!r}"

@case("at least one open question is asked")
def _():
    asked = facts(DOC).get("open question", [])
    if not any(q.endswith("?") and len(q.split()) >= 5 for q in asked):
        return f"expected a line 'Open question: ...?' with something that the messages do not answer, received {asked}"

done()
''',
    "m10": r'''
need_zones()
import shutil, subprocess, tempfile
DOC = "docs/handoff.md"

def suite(folder):
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"], cwd=folder, capture_output=True, text=True, timeout=8)
    m = re.search(r"Ran (\d+) test", r.stderr)
    return r.returncode == 0, int(m[1]) if m else 0, r.stderr.strip().splitlines()[-1:]

@case("the tests run in a clean folder and pass")
def _():
    ok, n, last = suite(".")
    if not ok or n < 8:
        return f"given python3 -m unittest discover -s tests, expected at least 8 passing tests, received {n} tests and {last}"

@case("the tests notice a file service that accepts every save")
def _():
    with tempfile.TemporaryDirectory() as d:
        copy_ = os.path.join(d, "copy")
        shutil.copytree(".", copy_, ignore=shutil.ignore_patterns("_check.py", "__pycache__"))
        with open(os.path.join(copy_, "rooms", "store.py"), "a", encoding="utf-8") as f:
            f.write("\n\ndef _always(self, version, bookings):\n    self.save(bookings)\n    return True\n\n\nStore.save_if = _always\n")
        ok, n, last = suite(copy_)
        if ok:
            return f"given a copy in which save_if never says no, expected a failing test, received {n} passing tests. One test must play two desks at once, see tools/turns.py"

@case("the rule and the two ends are written down")
def _():
    rule = fact(DOC, "The rule that must never break")
    if not (re.search("overlap|same time|at once|two groups", rule) and "room" in rule):
        return f"expected the rule about two confirmed bookings of one room, received {rule!r}"
    same("'Start of a booking'", "included", fact(DOC, "Start of a booking").split()[0])
    same("'End of a booking'", "excluded", fact(DOC, "End of a booking").split()[0])

@case("the next person can start and stop things")
def _():
    if "unittest" not in fact(DOC, "Run the tests"):
        return f"expected 'Run the tests' to give the command, received {fact(DOC, 'Run the tests')!r}"
    if "gap_minutes" not in fact(DOC, "Undo release 1.1"):
        return f"expected 'Undo release 1.1' to name the setting that switches the change off, received {fact(DOC, 'Undo release 1.1')!r}"

@case("borrowed parts and open decisions are named")
def _():
    if not re.search(r"\bit\b", fact(DOC, "Owner of the file service")):
        return f"expected 'Owner of the file service' to name college IT, received {fact(DOC, 'Owner of the file service')!r}"
    same("'Waiting for a decision'", ["l-103", "l-109"], sorted(items(fact(DOC, "Waiting for a decision"))))

@case("at least two honest limits are listed")
def _():
    limits = [x for x in facts(DOC).get("limit", []) if len(x.split()) >= 6]
    if len(set(limits)) < 2:
        return f"expected two lines 'Limit: ...' that say what the program does not do, received {limits}"

done()
''',
    "m2": r'''
def try_book(d, who, room, a, b):
    try:
        return d.book(who, room, a, b)
    except errors.Conflict as e:
        return e

@case("back-to-back bookings are both confirmed")
def _():
    d = desk(Store())
    first = d.book("okafor", "glass", at("10:00"), at("11:00"))
    for a, b in (("11:00", "12:00"), ("09:00", "10:00")):
        got = try_book(d, "ana", "glass", at(a), at(b))
        if isinstance(got, Exception):
            return f"given 10:00 to 11:00 is booked, expected {a} to {b} to be confirmed, received Conflict: {got}"
    same("three bookings in a row", ["09:00", "10:00", "11:00"], [b["start"][11:] for b in d.confirmed("glass")])

@case("a wish around, inside or across a booking is refused")
def _():
    for a, b in (("09:00", "12:00"), ("10:15", "10:45"), ("09:30", "10:01"), ("10:59", "11:30"), ("10:00", "11:00")):
        d = desk(Store())
        first = d.book("okafor", "glass", at("10:00"), at("11:00"))
        e = refuses(f"10:00 to 11:00 is booked and somebody asks for {a} to {b}", errors.Conflict,
                    lambda: d.book("duarte", "glass", at(a), at(b)))
        same(f"the clashes of {a} to {b}", [first["id"]], getattr(e, "clashes", None))

@case("the error names every booking in the way, earliest first")
def _():
    d = desk(Store())
    late = d.book("okafor", "glass", at("14:00"), at("15:00"))
    early = d.book("okafor", "glass", at("10:00"), at("11:00"))
    d.book("okafor", "glass", at("16:00"), at("17:00"))
    e = refuses("bookings at 10:00, 14:00 and 16:00 and a wish from 09:00 to 16:00", errors.Conflict,
                lambda: d.book("duarte", "glass", at("09:00"), at("16:00")))
    same("the clashes", [early["id"], late["id"]], e.clashes)

@case("300 random wishes agree with a chart of single minutes")
def _():
    rng = random.Random(20260302)
    for round_ in range(6):
        store, taken = Store(), {"glass": set(), "attic": set()}
        d = desk(store)
        for n in range(50):
            room, start = rng.choice(["glass", "attic"]), rng.randrange(8 * 60, 20 * 60, 5)
            end = start + rng.randrange(15, 125, 5)
            minutes = set(range(start, end))
            free = not (minutes & taken[room])
            got = try_book(d, "okafor", room, at(clock(start)), at(clock(end)))
            if free == isinstance(got, Exception):
                return (f"given round {round_}, wish {n}, {room} {clock(start)} to {clock(end)}, expected "
                        f"{'a confirmation' if free else 'Conflict'}, received {got!r}")
            if free:
                taken[room] |= minutes
        same("the number of confirmed minutes", sum(map(len, taken.values())),
             sum(int(b["end"][11:13]) * 60 + int(b["end"][14:]) - int(b["start"][11:13]) * 60 - int(b["start"][14:]) for b in confirmed(store)))

@case("nonsense is refused and changes nothing")
def _():
    store = Store()
    d = desk(store)
    d.book("okafor", "glass", at("10:00"), at("11:00"))
    before = store.load()[1]
    for given, room, a, b in (("the room 'cellar'", "cellar", at("09:00"), at("10:00")), ("an end before the start", "glass", at("15:00"), at("14:00")),
                              ("an end equal to the start", "glass", at("15:00"), at("15:00")), ("14 minutes", "glass", at("15:00"), at("15:14")),
                              ("the time '9 o'clock'", "glass", "9 o'clock", at("10:00")), ("30 February", "glass", "2026-02-30T09:00", "2026-02-30T10:00")):
        refuses(given, errors.BadRequest, lambda: d.book("okafor", room, a, b))
        same(f"{given}, the bookings afterwards", before, store.load()[1])
    refuses("a taken room", errors.Conflict, lambda: d.book("duarte", "glass", at("10:30"), at("11:30")))
    same("a refused wish, the bookings afterwards", before, store.load()[1])
    d.book("okafor", "glass", at("15:00"), at("15:15"))

@case("a booking may run past midnight")
def _():
    d = desk(Store())
    d.book("okafor", "glass", at("23:00"), at("01:00", "2026-03-03"))
    refuses("23:00 to 01:00 is booked and somebody asks for 00:30 to 02:00", errors.Conflict,
            lambda: d.book("duarte", "glass", at("00:30", "2026-03-03"), at("02:00", "2026-03-03")))
    d.book("duarte", "glass", at("01:00", "2026-03-03"), at("02:00", "2026-03-03"))

@case("the record has the promised fields and its own id")
def _():
    store = Store()
    d = desk(store)
    made = [d.book("okafor", "glass", at(f"{h}:00"), at(f"{h + 1}:00")) for h in range(10, 16)]
    got = {k: made[0].get(k) for k in ("room", "start", "end", "owner", "status")}
    same("a booking by okafor", {"room": "glass", "start": at("10:00"), "end": at("11:00"), "owner": "okafor", "status": "confirmed"}, got)
    same("six bookings, the number of different ids", 6, len(set(ids(made))))
    same("the records in the file", sorted(ids(made)), sorted(ids(store.load()[1])))

done()
''',
    "m3": r'''
NA, BR, CF = errors.NotAllowed, errors.BadRequest, errors.Conflict

@case("only people in the list may do anything")
def _():
    store = Store()
    d = desk(store)
    made = d.book("ana", "glass", at("09:00"), at("10:00"))
    refuses("a booking by 'mallory', who is not in the list", NA, lambda: d.book("mallory", "glass", at("12:00"), at("13:00")))
    refuses("a cancellation by 'mallory'", NA, lambda: d.cancel("mallory", made["id"]))
    refuses("'mallory' asks for the day", NA, lambda: d.day("mallory", "glass", "2026-03-02"))
    refuses("a booking by a guest", NA, lambda: d.book("visitor", "glass", at("12:00"), at("13:00")))
    refuses("a cancellation by a guest", NA, lambda: d.cancel("visitor", made["id"]))
    same("the bookings afterwards", [made["id"]], ids(confirmed(store)))

@case("the limits belong to the person at the keyboard")
def _():
    for who, minutes in (("ana", 120), ("okafor", 480), ("lindqvist", 480)):
        d = desk(Store())
        d.book(who, "glass", at("08:00"), at(clock(8 * 60 + minutes)))
        refuses(f"{who} asks for {minutes + 1} minutes", BR, lambda: d.book(who, "attic", at("08:00"), at(clock(8 * 60 + minutes + 1))))
    d = desk(Store())
    made = d.book("lindqvist", "glass", at("08:00"), at("12:00"), owner="ana")
    same("a librarian books 240 minutes for ana, the owner", "ana", made["owner"])

@case("only a librarian books for somebody else")
def _():
    d = desk(Store())
    for who in ("ana", "okafor"):
        refuses(f"{who} books for ben", NA, lambda: d.book(who, "glass", at("09:00"), at("10:00"), owner="ben"))
    refuses("the librarian books for 'nobody-here'", BR, lambda: d.book("lindqvist", "glass", at("09:00"), at("10:00"), owner="nobody-here"))
    same("ana names herself as the owner", "ana", d.book("ana", "glass", at("09:00"), at("10:00"), owner="ana")["owner"])

@case("everybody cancels their own, the librarian cancels all")
def _():
    store = Store()
    d = desk(store)
    a = d.book("ana", "glass", at("09:00"), at("10:00"))
    o = d.book("okafor", "glass", at("10:00"), at("11:00"))
    for who, b in (("ben", a), ("okafor", a), ("ana", o)):
        refuses(f"{who} cancels a booking of {b['owner']}", NA, lambda: d.cancel(who, b["id"]))
    same("three refused cancellations, the confirmed bookings", 2, len(confirmed(store)))
    same("ana cancels her booking, the status", "cancelled", d.cancel("ana", a["id"])["status"])
    d.cancel("lindqvist", o["id"])
    same("both are cancelled, the confirmed bookings", [], d.confirmed("glass"))
    refuses("the librarian cancels 'B999'", BR, lambda: d.cancel("lindqvist", "B999"))

@case("a cancelled booking frees the room and stays on record")
def _():
    store = Store()
    d = desk(store)
    a = d.book("ana", "glass", at("09:00"), at("10:00"))
    d.cancel("ana", a["id"])
    b = d.book("ben", "glass", at("09:30"), at("10:30"))
    kept = {x["id"]: (x["status"], x.get("cancelled_by")) for x in store.load()[1]}
    same("a cancelled and a new booking, the file", {a["id"]: ("cancelled", "ana"), b["id"]: ("confirmed", None)}, kept)

@case("a second cancellation changes nothing")
def _():
    store = Store()
    d = desk(store)
    a = d.book("ana", "glass", at("09:00"), at("10:00"))
    d.cancel("ana", a["id"])
    before = store.load()[1]
    same("the librarian cancels it again, the status", "cancelled", d.cancel("lindqvist", a["id"])["status"])
    same("the file afterwards", before, store.load()[1])

@case("the day shows names only to those who may see them")
def _():
    d = desk(Store())
    d.book("okafor", "glass", at("11:00"), at("12:00"))
    d.book("ana", "glass", at("09:00"), at("10:00"))
    d.cancel("ben", d.book("ben", "glass", at("14:00"), at("15:00"))["id"])
    d.book("ben", "attic", at("09:00"), at("10:00"))
    for who, names in (("visitor", ["busy", "busy"]), ("ana", ["ana", "busy"]), ("ben", ["busy", "busy"]),
                       ("okafor", ["ana", "okafor"]), ("lindqvist", ["ana", "okafor"])):
        got = d.day(who, "glass", "2026-03-02")
        same(f"{who} looks at the day", [{"start": at("09:00"), "end": at("10:00"), "owner": names[0]},
                                         {"start": at("11:00"), "end": at("12:00"), "owner": names[1]}], [dict(x) for x in got])

@case("a booking over midnight belongs to both days")
def _():
    d = desk(Store())
    d.book("okafor", "glass", at("23:00"), at("01:00", "2026-03-03"))
    d.book("okafor", "attic", at("22:00"), at("00:00", "2026-03-03"))
    for room, day, n in (("glass", "2026-03-01", 0), ("glass", "2026-03-02", 1), ("glass", "2026-03-03", 1), ("glass", "2026-03-04", 0),
                         ("attic", "2026-03-02", 1), ("attic", "2026-03-03", 0)):
        same(f"{room} on {day}, the number of entries", n, len(d.day("okafor", room, day)))

done()
''',
    "m4": r'''
import ast, subprocess

def sources():
    for folder in ("rooms", "tools"):
        for name in sorted(os.listdir(folder)):
            if name.endswith(".py"):
                yield os.path.join(folder, name), ast.parse(read(os.path.join(folder, name)))

@case("rooms/engine.py is empty or gone")
def _():
    if os.path.exists("rooms/engine.py"):
        body = ast.parse(read("rooms/engine.py")).body
        code = [type(n).__name__ for n in body if not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
        same("rooms/engine.py, the statements that are left (a docstring is fine)", [], code)

@case("no engine, builder, factory or registry moved elsewhere")
def _():
    found = [f"{path}: {n.name}" for path, tree in sources() for n in ast.walk(tree)
             if isinstance(n, ast.ClassDef) and re.search("engine|builder|factory|registry", n.name, re.I)]
    same("all classes in rooms and tools", [], found)

@case("every module loads without the engine")
def _():
    code = ("import importlib, sys\nsys.modules['rooms.engine'] = None\n"
            "for m in ('rooms.times', 'rooms.errors', 'rooms.store', 'rooms.sign', 'rooms.desk'):\n    importlib.import_module(m)\nprint('fine')")
    r = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, timeout=8)
    if r.stdout.strip() != "fine":
        return f"given rooms.engine does not exist, expected all other modules to load, received {r.stderr.strip().splitlines()[-1:]}"

@case("the porter's script prints the same signs as before")
def _():
    r = subprocess.run([sys.executable, "-B", "tools/door_signs.py", "2026-03-04"], capture_output=True, text=True, timeout=8)
    want = ("ATTIC  2026-03-04\n  taken 13:00 to 14:00\nGLASS  2026-03-04\n  taken 09:00 to 10:30\n  taken 10:30 to 12:00\n"
            "  taken 23:00 to 01:00\nPIER  2026-03-04\n  taken 09:00 to 11:00\nOpening hours: 08:00 to 24:00\n")
    if r.returncode:
        return f"given python3 tools/door_signs.py 2026-03-04, expected nine lines, received an error: {r.stderr.strip().splitlines()[-1:]}"
    for a, b in itertools.zip_longest(want.splitlines(), r.stdout.splitlines()):
        same("python3 tools/door_signs.py 2026-03-04, one line of the output", a, b)

@case("the desk still decides as before")
def _():
    store = Store()
    d = desk(store)
    a = d.book("ana", "glass", at("10:00"), at("11:00"))
    b = d.book("ben", "glass", at("12:00"), at("13:00"))
    e = refuses("bookings at 10:00 and 12:00 and a wish from 09:00 to 12:30", errors.Conflict, lambda: d.book("okafor", "glass", at("09:00"), at("12:30")))
    same("the clashes", [a["id"], b["id"]], e.clashes)
    d.cancel("ana", a["id"])
    d.book("cem", "glass", at("11:00"), at("12:00"))
    refuses("14 minutes", errors.BadRequest, lambda: d.book("okafor", "glass", at("15:00"), at("15:14")))
    same("the confirmed bookings", ["11:00", "12:00"], [x["start"][11:] for x in d.confirmed("glass")])

@case("the door sign works for an empty day and for midnight")
def _():
    sign = use("rooms.sign")
    late = {"id": "B1", "room": "glass", "start": at("22:00"), "end": at("00:00", "2026-03-03"), "owner": "ana", "status": "confirmed"}
    same("a booking until midnight", "GLASS  2026-03-02\n  taken 22:00 to 24:00", sign.door_sign("glass", [late], "2026-03-02"))
    same("a cancelled booking", "GLASS  2026-03-02\n  free all day", sign.door_sign("glass", [{**late, "status": "cancelled"}], "2026-03-02"))

done()
''',
    "m5": r'''
DOC = "docs/incident.md"

def number(name):
    m = re.search(r"\d+", fact(DOC, name))
    return int(m[0]) if m else None

@case("the people who lost a booking are named")
def _():
    same("logs/pilot-week.log, 'Lost bookings' (a confirmation was mailed, but the file no longer holds the booking)",
         ["ana", "ben"], sorted(items(fact(DOC, "Lost bookings"))))

@case("the first wrong line is found")
def _():
    got = fact(DOC, "First wrong line")
    if "14:20:07.310" not in got:
        return f"given logs/pilot-week.log, expected the time of the first call after which the file was wrong, received {got!r}. Compare the file with the confirmations after each line"

@case("the two versions are named")
def _():
    same("the first loss, 'Version D2 had read'", 40, number("Version D2 had read"))
    same("the first loss, 'Version in the file when D2 saved'", 41, number("Version in the file when D2 saved"))

@case("the tempting repair is judged")
def _():
    same("the question whether a second check just before saving would close the gap", "no",
         re.split(r"[ ,;(]", fact(DOC, "Would a second check before saving help"))[0])

@case("the call that closes the gap is named")
def _():
    got = fact(DOC, "Call that closes the gap")
    if not re.search(r"save_?if", got):
        return f"given the calls in rooms/store.py, expected the one that notices a newer version, received {got!r}"

@case("a prevention has an owner")
def _():
    got = fact(DOC, "Prevention")
    if len(got.split()) < 8 or not re.search(r"\b(own|owns|owner|owned|by|responsible)\b", got):
        return f"expected a line 'Prevention' that says what will be done and who owns it, received {got!r}"

done()
''',
    "m6": r'''
import hashlib
LETTERS = ("D1", "D2")
ORDERS = list(itertools.product(LETTERS, repeat=7))

def job(call):
    return lambda store: call(desk(store))

def booking(who, room, a, b):
    return job(lambda d: d.book(who, room, at(a), at(b)))

def story(order):
    return " ".join(order)

def agree(store, before, results, order):
    """What was confirmed to a person must be in the file, once, and nothing else may be there."""
    told = sorted((r["id"], r["owner"]) for r in results.values() if isinstance(r, dict))
    kept = sorted((b["id"], b["owner"]) for b in confirmed(store) if b["id"] not in before)
    same(f"the order {story(order)} and these confirmations, the bookings in the file", told, kept)

@case("two overlapping wishes, one confirmation, in all 128 orders")
def _():
    for order in ORDERS:
        store = Store()
        results = at_once(store, {"D1": booking("ana", "glass", "14:00", "15:00"), "D2": booking("ben", "glass", "14:30", "15:30")}, order)
        kinds = sorted(type(r).__name__ for r in results.values())
        same(f"the order {story(order)}", ["Conflict", "dict"], kinds)
        agree(store, set(), results, order)

@case("two wishes that do not overlap are both kept")
def _():
    for order in ORDERS:
        store = Store()
        results = at_once(store, {"D1": booking("ana", "glass", "14:00", "15:00"), "D2": booking("ben", "attic", "14:00", "15:00")}, order)
        same(f"the order {story(order)}, both people", ["dict", "dict"], sorted(type(r).__name__ for r in results.values()))
        agree(store, set(), results, order)
        same(f"the order {story(order)}, the number of different ids", 2, len(set(ids(store.load()[1]))))

@case("a cancellation and a booking do not undo each other")
def _():
    for order in ORDERS:
        store = Store()
        old = desk(store).book("ana", "glass", at("09:00"), at("10:00"))
        at_once(store, {"D1": job(lambda d: d.cancel("ana", old["id"])), "D2": booking("ben", "attic", "09:00", "10:00")}, order)
        got = sorted((b["owner"], b["status"]) for b in store.load()[1])
        same(f"the order {story(order)}, the file", [("ana", "cancelled"), ("ben", "confirmed")], got)

@case("a freed time goes to exactly one of two people")
def _():
    for order in ORDERS:
        store = Store()
        old = desk(store).book("okafor", "glass", at("09:00"), at("10:00"))
        def swap_over(d):
            d.cancel("lindqvist", old["id"])
            return d.book("ana", "glass", at("09:00"), at("10:00"))
        results = at_once(store, {"D1": job(swap_over), "D2": booking("ben", "glass", "09:15", "10:15")}, order)
        same(f"the order {story(order)}, confirmed bookings of the room", 1, len(confirmed(store, "glass")))
        agree(store, {old["id"]}, results, order)

@case("five desks in 150 seeded orders agree with the file")
def _():
    rng = random.Random(41)
    for n in range(150):
        store, jobs = Store(), {}
        for k in range(5):
            a = rng.randrange(9 * 60, 12 * 60, 30)
            jobs[f"D{k}"] = booking(["ana", "ben", "cem", "okafor", "duarte"][k], rng.choice(["glass", "attic"]), clock(a), clock(a + rng.choice([30, 60, 90])))
        order = [rng.choice(list(jobs)) for _ in range(25)]
        results = at_once(store, jobs, order)
        agree(store, set(), results, order)
        for x, y in itertools.combinations(confirmed(store), 2):
            if x["room"] == y["room"] and x["start"] < y["end"] and y["start"] < x["end"]:
                return f"given the order {story(order)}, expected no overlap, received {x} and {y}"

class Restless(Store):
    """Somebody else always saves first. After `patience` attempts it gives in."""
    def __init__(self, patience):
        super().__init__()
        self.patience, self.tried = patience, 0
    def save_if(self, version, bookings):
        self.tried += 1
        if self.tried > 500:
            raise Stuck("tried to save more than 500 times")
        if self.tried <= self.patience:
            return False
        return super().save_if(version, bookings)

@case("a desk gives up after a while and says so")
def _():
    store = Restless(10 ** 9)
    refuses("a file service that refuses every save", errors.Busy, lambda: desk(store).book("ana", "glass", at("09:00"), at("10:00")))
    same("Busy was raised, the bookings in the file", [], store.load()[1])
    store = Restless(3)
    got = desk(store).book("ana", "glass", at("09:00"), at("10:00"))
    same("three refused saves and then a good one", [got["id"]], ids(store.load()[1]))

@case("the file service of the college is untouched")
def _():
    got = hashlib.sha256(read("rooms/store.py").encode()).hexdigest()
    if got != "@STORE@":
        return "rooms/store.py belongs to college IT. Expected it unchanged, received a different file. Put the repair into your own modules"

done()
''',
    "m7": r'''
need_zones()
NA, BR, CF = errors.NotAllowed, errors.BadRequest, errors.Conflict

def starts(bookings):
    return [b["start"] for b in bookings]

@case("a weekly seminar keeps its time on the clock")
def _():
    store = Store()
    made = desk(store).book_weekly("okafor", "glass", "2026-03-18T09:00", "2026-03-18T10:30", 3)
    same("three weeks from 18 March, the local starts", ["2026-03-18T09:00", "2026-03-25T09:00", "2026-04-01T09:00"], starts(made))
    same("the same three weeks in UTC (the clocks change on 29 March)", ["2026-03-18T08:00Z", "2026-03-25T08:00Z", "2026-04-01T07:00Z"], [b.get("start_utc") for b in made])
    same("the number of records and of different ids", (3, 3), (len(store.load()[1]), len(set(ids(store.load()[1])))))

@case("a series is booked completely or not at all")
def _():
    store = Store()
    d = desk(store)
    b1 = d.book("ana", "glass", "2026-03-25T10:00", "2026-03-25T11:00")
    b2 = d.book("ben", "glass", "2026-04-01T09:30", "2026-04-01T10:00")
    before = store.load()[1]
    e = refuses("two of three weeks are taken", CF, lambda: d.book_weekly("okafor", "glass", "2026-03-18T09:00", "2026-03-18T10:30", 3))
    same("the clashes over the whole series", [b1["id"], b2["id"]], e.clashes)
    same("the file afterwards", before, store.load()[1])

@case("only teachers and librarians book a series, of 1 to 20 weeks")
def _():
    d = desk(Store())
    for who in ("ana", "visitor"):
        refuses(f"{who} asks for a series", NA, lambda: d.book_weekly(who, "glass", at("09:00"), at("10:00"), 2))
    for weeks in (0, -1, 21, 2.5, "3"):
        refuses(f"{weeks!r} weeks", BR, lambda: d.book_weekly("okafor", "glass", at("09:00"), at("10:00"), weeks))
    same("20 weeks", 20, len(d.book_weekly("okafor", "glass", at("09:00"), at("10:00"), 20)))
    same("the librarian books for duarte, the owner", "duarte", d.book_weekly("lindqvist", "attic", at("09:00"), at("10:00"), 1, owner="duarte")[0]["owner"])

@case("a time that the clocks skip is refused")
def _():
    store = Store()
    d = desk(store)
    refuses("02:30 on 29 March in Hamburg", BR, lambda: d.book("ana", "glass", "2026-03-29T02:30", "2026-03-29T03:30"))
    e = refuses("a weekly 02:30 that meets 29 March in the third week", BR, lambda: d.book_weekly("okafor", "glass", "2026-03-15T02:30", "2026-03-15T03:30", 4))
    if "2026-03-29" not in str(e):
        return f"given a series with one impossible date, expected the text to name 2026-03-29, received {str(e)!r}"
    same("the file afterwards", [], store.load()[1])
    d.book("ana", "pier", "2026-03-29T02:30", "2026-03-29T03:30")

@case("the length counts minutes that really pass")
def _():
    d = desk(Store())
    d.book("ana", "glass", "2026-03-29T01:00", "2026-03-29T04:00")
    refuses("01:50 to 03:00 on 29 March, which is 10 minutes", BR, lambda: d.book("ana", "attic", "2026-03-29T01:50", "2026-03-29T03:00"))
    refuses("01:30 to 03:30 on 25 October, which is 180 minutes", BR, lambda: d.book("ana", "attic", "2026-10-25T01:30", "2026-10-25T03:30"))

@case("a wish can come from the clock in another zone")
def _():
    d = desk(Store())
    made = d.book("duarte", "glass", "2026-03-18T10:00", "2026-03-18T11:00", zone="America/Halifax")
    same("10:00 in Halifax on 18 March, on the wall in Hamburg", ("2026-03-18T14:00", "2026-03-18T15:00"), (made["start"], made["end"]))
    refuses("that hour is taken and somebody in Hamburg asks for 14:30", CF, lambda: d.book("ana", "glass", "2026-03-18T14:30", "2026-03-18T15:30"))
    d.book("ana", "glass", "2026-03-18T15:00", "2026-03-18T16:00")
    refuses("the zone 'Mars/Base'", BR, lambda: d.book("ana", "glass", at("09:00"), at("10:00"), zone="Mars/Base"))

@case("a weekly call from Halifax moves on the wall in Hamburg")
def _():
    made = desk(Store()).book_weekly("duarte", "glass", "2026-03-04T10:00", "2026-03-04T11:00", 5, zone="America/Halifax")
    same("10:00 in Halifax for five weeks from 4 March. Halifax changes on 8 March, Hamburg on 29 March",
         ["2026-03-04T15:00", "2026-03-11T14:00", "2026-03-18T14:00", "2026-03-25T14:00", "2026-04-01T15:00"], starts(made))

@case("the hour that happens twice in October")
def _():
    d = desk(Store())
    first = d.book("ana", "glass", "2026-10-25T02:15", "2026-10-25T02:45")
    same("02:15 in Hamburg means the first of the two, in UTC", "2026-10-25T00:15Z", first.get("start_utc"))
    second = d.book("duarte", "glass", "2026-10-24T22:15", "2026-10-24T22:45", zone="America/Halifax")
    same("22:15 in Halifax is the second 02:15 in Hamburg", ("2026-10-25T02:15", "2026-10-25T01:15Z"), (second["start"], second.get("start_utc")))
    same("the day in the right order", [first["id"], second["id"]], ids(d.confirmed("glass")))

@case("records without UTC times still count")
def _():
    old = {"id": "B1", "room": "pier", "start": "2026-03-18T09:00", "end": "2026-03-18T10:00", "owner": "ana", "status": "confirmed"}
    d = desk(Store([old]))
    refuses("an old record at 09:00 in Halifax and a wish for 13:30 on a Hamburg clock", CF,
            lambda: d.book("okafor", "pier", "2026-03-18T13:30", "2026-03-18T14:00", zone="Europe/Berlin"))
    d.book("okafor", "pier", "2026-03-18T14:00", "2026-03-18T15:00", zone="Europe/Berlin")

@case("two desks and two series, in all orders")
def _():
    for order in itertools.product(("D1", "D2"), repeat=5):
        store = Store()
        results = at_once(store, {"D1": lambda s: desk(s).book_weekly("okafor", "glass", at("09:00"), at("10:00"), 3),
                                  "D2": lambda s: desk(s).book_weekly("duarte", "glass", at("09:30", "2026-03-09"), at("10:30", "2026-03-09"), 3)}, order)
        same(f"the order {' '.join(order)}", (["Conflict", "list"], 3), (sorted(type(r).__name__ for r in results.values()), len(confirmed(store))))

done()
''',
    "m8": r'''
need_zones()
legacy = use("rooms.legacy")
HEAD = "nr;room;date;from;to;name;state\n"

def bring(store, *lines):
    return legacy.import_legacy(store, copy.deepcopy(ROOMS), HEAD + "\n".join(lines) + "\n")

def short(report):
    return {k: report.get(k) for k in ("confirmed", "cancelled", "held", "repeated", "already")}

@case("a clean line becomes a booking")
def _():
    store = Store()
    r = bring(store, "7; GLASS  room;4.3.2026;9.00;10.30;ana;ok", "8;pier;04.03.2026;18.00;24.00;frau-hansen;ok")
    same("two good lines, the report", {"confirmed": ["L-7", "L-8"], "cancelled": [], "held": [], "repeated": 0, "already": 0}, short(r))
    got = [(b["id"], b["room"], b["start"], b["end"], b["owner"], b["status"]) for b in store.load()[1]]
    same("the records", [("L-7", "glass", "2026-03-04T09:00", "2026-03-04T10:30", "ana", "confirmed"),
                         ("L-8", "pier", "2026-03-04T18:00", "2026-03-05T00:00", "frau-hansen", "confirmed")], got)

@case("a contradiction is held for a person and blocks nothing")
def _():
    store = Store()
    b = desk(store).book("okafor", "glass", at("09:00"), at("10:00"))
    r = bring(store, "1;glass;02.03.2026;9.30;10.30;ana;ok", "2;glass;02.03.2026;10.15;11.00;ben;ok", "3;glass;02.03.2026;10.45;12.00;cem;ok")
    same("line 1 meets a booking, line 3 meets line 2", (["L-2"], ["L-1", "L-3"]), (r["confirmed"], r["held"]))
    same("the confirmed bookings", [b["id"], "L-2"], ids(desk(store).confirmed("glass")))
    desk(store).book("duarte", "glass", at("11:00"), at("12:00"))

@case("storno lines are kept as cancelled")
def _():
    store = Store()
    r = bring(store, "1;glass;02.03.2026;9.00;10.00;ana;storno", "2;glass;02.03.2026;9.30;10.30;ben;ok")
    same("a storno line and an overlapping good one", (["L-1"], ["L-2"], []), (r["cancelled"], r["confirmed"], r["held"]))
    same("the statuses in the file", ["cancelled", "confirmed"], [b["status"] for b in store.load()[1]])

@case("bad lines are reported and the rest is imported")
def _():
    store = Store()
    r = bring(store, "1;cellar;02.03.2026;9.00;10.00;ana;ok", "2;glass;31.02.2026;9.00;10.00;ana;ok", "3;glass;02.03.2026;11.00;10.00;ana;ok",
              "4;glass;02.03.2026;9.00;10.00;ana;maybe", "5;glass;29.03.2026;2.30;3.30;ana;ok", "6;glass;02.03.2026;9.00", "", "7;glass;02.03.2026;9.00;10.00;ana;ok")
    same("six bad lines, the rejected line numbers (the header is line 1)", [2, 3, 4, 5, 6, 7], [x["line"] for x in r["rejected"]])
    if not all(str(x.get("why", "")).strip() for x in r["rejected"]):
        return f"expected a reason in 'why' for every rejected line, received {r['rejected']}"
    same("the one good line", ["L-7"], ids(store.load()[1]))

@case("a repeated number counts once, a reused number is rejected")
def _():
    store = Store()
    r = bring(store, "1;glass;02.03.2026;9.00;10.00;ana;ok", "1;glass;02.03.2026;9.00;10.00;ana;ok", "1;attic;02.03.2026;9.00;10.00;ana;ok")
    same("the same line twice, then number 1 for another room", (["L-1"], [], 1, [4]), (r["confirmed"], r["held"], r["repeated"], [x["line"] for x in r["rejected"]]))

@case("a second run changes nothing")
def _():
    store = Store()
    text = read("data/legacy.csv")
    first = legacy.import_legacy(store, copy.deepcopy(ROOMS), text)
    before = store.load()[1]
    r = legacy.import_legacy(store, copy.deepcopy(ROOMS), text)
    same("the second run, the report", {"confirmed": [], "cancelled": [], "held": [], "repeated": 1, "already": len(before)}, short(r))
    same("the file after the second run", before, store.load()[1])

@case("a desk may book while the import runs")
def _():
    line = "1;glass;02.03.2026;9.00;10.00;ana;ok"
    for order in itertools.product(("D1", "D2"), repeat=6):
        store = Store()
        results = at_once(store, {"D1": lambda s: bring(s, line), "D2": lambda s: desk(s).book("okafor", "glass", at("09:30"), at("10:30"))}, order)
        if isinstance(results["D1"], Exception):
            return f"given the order {' '.join(order)}, expected a report, received {results['D1']!r}"
        booked = isinstance(results["D2"], dict)
        same(f"the order {' '.join(order)}, the file", ["B", "L"] if booked else ["L"], sorted(b["id"][0] for b in store.load()[1]))
        same(f"the order {' '.join(order)}, the confirmed bookings", 1, len(confirmed(store)))

@case("the import can be taken back and ids stay unique for ever")
def _():
    store = Store()
    d = desk(store)
    d.book("okafor", "glass", at("08:00"), at("09:00"))
    legacy.import_legacy(store, copy.deepcopy(ROOMS), read("data/legacy.csv"))
    d.book("okafor", "glass", at("09:00", "2026-05-04"), at("10:00", "2026-05-04"))
    mine = [b for b in store.load()[1] if not b["id"].startswith("L-")]
    gone = legacy.remove_legacy(store)
    same("the removed ids all start with", ["L-"], sorted({x[:2] for x in gone}))
    same("the records that are left", mine, store.load()[1])
    for n in range(1, 21):
        d.book("okafor", "attic", at("09:00", f"2026-06-{n:02}"), at("10:00", f"2026-06-{n:02}"))
    all_ids = ids(store.load()[1])
    same("20 more bookings after the way back, ids that were given out twice", [], sorted({x for x in all_ids if all_ids.count(x) > 1}))

@case("the release note carries the real numbers")
def _():
    doc = "docs/release-1.0.md"
    store = Store(json.loads(read("data/bookings.json")))
    r = legacy.import_legacy(store, copy.deepcopy(ROOMS), read("data/legacy.csv"))
    for name, value in (("Confirmed", 8), ("Cancelled", 1), ("Repeated lines", 1)):
        m = re.search(r"\d+", fact(doc, name))
        same(f"data/legacy.csv into data/bookings.json, '{name}' in {doc}", value, int(m[0]) if m else None)
    same(f"'Held for a person' in {doc}", ["l-103", "l-109"], sorted(items(fact(doc, "Held for a person"))))
    same(f"'Rejected lines' in {doc}", ["10", "13", "14", "17"], sorted(items(fact(doc, "Rejected lines"))))
    if "remove_legacy" not in fact(doc, "Way back"):
        return f"expected 'Way back' in {doc} to name the function that takes the import back, received {fact(doc, 'Way back')!r}"
    if not re.search("lindqvist|librar", fact(doc, "Who has to act")):
        return f"given two held bookings, expected 'Who has to act' to name the librarian, received {fact(doc, 'Who has to act')!r}"
    same("your own import, the same numbers", (8, 1, ["L-103", "L-109"]), (len(r["confirmed"]), len(r["cancelled"]), r["held"]))

done()
''',
    "m9": r'''
need_zones()
CF = errors.Conflict
GAP = {**ROOMS, "attic": {**ROOMS["attic"], "gap_minutes": 15}}

def studio(bookings=()):
    store = Store(bookings)
    return store, desk(store, GAP)

@case("another person needs 15 minutes, in both directions")
def _():
    for a, b, free in (("11:14", "12:00", False), ("11:15", "12:00", True), ("09:00", "09:46", False), ("09:00", "09:45", True), ("11:00", "12:00", False)):
        store, d = studio()
        first = d.book("ana", "attic", at("10:00"), at("11:00"))
        given = f"ana has the attic from 10:00 to 11:00 and ben asks for {a} to {b}"
        if free:
            d.book("ben", "attic", at(a), at(b))
        else:
            e = refuses(given, CF, lambda: d.book("ben", "attic", at(a), at(b)))
            same(given + ", the clashes", [first["id"]], e.clashes)

@case("the same person needs no gap")
def _():
    store, d = studio()
    d.book("ana", "attic", at("10:00"), at("11:00"))
    d.book("ana", "attic", at("11:00"), at("12:00"))
    d.book("lindqvist", "attic", at("12:00"), at("13:00"), owner="ana")
    refuses("ana has three bookings and ben wants the next minute", CF, lambda: d.book("ben", "attic", at("13:00"), at("14:00")))
    refuses("ana asks for a time she already has", CF, lambda: d.book("ana", "attic", at("10:30"), at("11:30")))

@case("rooms without the setting work as before")
def _():
    store, d = studio()
    d.book("ana", "glass", at("10:00"), at("11:00"))
    d.book("ben", "glass", at("11:00"), at("12:00"))
    same("two bookings in a row in the glass room", 2, len(d.confirmed("glass")))

@case("bookings from before the change stay confirmed")
def _():
    old = [{"id": f"B{n}", "room": "attic", "start": at(f"{8 + n}:00".zfill(5)), "end": at(f"{9 + n}:00".zfill(5)), "owner": who, "status": "confirmed"}
           for n, who in ((1, "ana"), (2, "ben"), (3, "cem"))]
    store, d = studio(old)
    d.book("okafor", "attic", at("15:00"), at("16:00"))
    same("three old bookings without gaps", ["B1", "B2", "B3"], ids(d.confirmed("attic"))[:3])
    same("the old records in the file", old, store.load()[1][:3])

@case("a cancelled booking needs no cleaning")
def _():
    store, d = studio()
    a = d.book("ana", "attic", at("10:00"), at("11:00"))
    d.cancel("ana", a["id"])
    d.book("ben", "attic", at("11:00"), at("12:00"))

@case("a series respects the gap in every week")
def _():
    store, d = studio()
    b = d.book("ana", "attic", "2026-03-16T10:10", "2026-03-16T11:00")
    e = refuses("a series 09:00 to 10:00 and one booking at 10:10 in the third week", CF, lambda: d.book_weekly("okafor", "attic", at("09:00"), at("10:00"), 4))
    same("the clashes", [b["id"]], e.clashes)
    same("four weeks until 09:55", 4, len(d.book_weekly("okafor", "attic", at("09:00"), at("09:55"), 4)))

@case("the signs and the day show the real times")
def _():
    store, d = studio()
    d.book("ana", "attic", at("10:00"), at("11:00"))
    same("the day of the attic", [{"start": at("10:00"), "end": at("11:00"), "owner": "ana"}], d.day("okafor", "attic", "2026-03-02"))

@case("old spreadsheet lines are not held because of a gap")
def _():
    legacy = use("rooms.legacy")
    store = Store()
    r = legacy.import_legacy(store, copy.deepcopy(GAP), "nr;room;date;from;to;name;state\n1;attic;02.03.2026;9.00;10.00;ana;ok\n2;attic;02.03.2026;10.00;11.00;ben;ok\n")
    same("two old bookings in a row in the attic", (["L-1", "L-2"], []), (r["confirmed"], r["held"]))

@case("the setting is switched on for the attic only")
def _():
    rooms = json.loads(read("data/rooms.json"))
    same("gap_minutes in data/rooms.json", {"attic": 15}, {k: v["gap_minutes"] for k, v in rooms.items() if v.get("gap_minutes")})
    same("the zones in data/rooms.json", {k: v["zone"] for k, v in ROOMS.items()}, {k: v.get("zone") for k, v in rooms.items()})

done()
''',
    "maint": r'''
need_zones()
NA, BR, CF = errors.NotAllowed, errors.BadRequest, errors.Conflict
GAP = {**ROOMS, "attic": {**ROOMS["attic"], "gap_minutes": 15}}

def start_with(*wishes):
    store = Store()
    d = desk(store, GAP)
    if not hasattr(d, "move"):
        raise Wrong("expected BookingDesk to have a method move, received none")
    return store, d, [d.book(who, room, at(a), at(b)) for who, room, a, b in wishes]

@case("a booking moves and keeps its id")
def _():
    store, d, (a,) = start_with(("ana", "glass", "09:00", "10:00"))
    got = d.move("ana", a["id"], at("14:00"), at("15:00"))
    same("09:00 moved to 14:00", (a["id"], at("14:00"), at("15:00"), "ana", "confirmed"), tuple(got[k] for k in ("id", "start", "end", "owner", "status")))
    same("the UTC times in the file", [("2026-03-02T13:00Z", "2026-03-02T14:00Z")], [(b["start_utc"], b["end_utc"]) for b in store.load()[1]])
    d.book("ben", "glass", at("09:00"), at("10:00"))

@case("a booking may overlap its own old time")
def _():
    store, d, (a,) = start_with(("ana", "glass", "09:00", "10:00"))
    d.move("ana", a["id"], at("09:30"), at("10:30"))
    same("09:00 to 10:00 moved by 30 minutes", [at("09:30")], [b["start"] for b in confirmed(store)])

@case("if the new time is taken, the old one stays")
def _():
    store, d, (a, b, c) = start_with(("ana", "glass", "09:00", "10:00"), ("ben", "glass", "11:00", "12:00"), ("cem", "attic", "09:00", "10:00"))
    before = store.load()[1]
    e = refuses("ana moves to 11:30, where ben is", CF, lambda: d.move("ana", a["id"], at("11:30"), at("12:30")))
    same("the clashes", [b["id"]], e.clashes)
    same("the file afterwards", before, store.load()[1])

@case("the rules of booking hold for moving too")
def _():
    store, d, (a, o) = start_with(("ana", "attic", "09:00", "10:00"), ("okafor", "attic", "12:00", "13:00"))
    before = store.load()[1]
    refuses("ana moves to 11:00-11:50, 10 minutes before okafor", CF, lambda: d.move("ana", a["id"], at("11:00"), at("11:50")))
    refuses("a student stretches a booking to 121 minutes", BR, lambda: d.move("ana", a["id"], at("09:00"), at("11:01")))
    refuses("ben moves a booking of ana", NA, lambda: d.move("ben", a["id"], at("09:30"), at("10:30")))
    refuses("a guest moves a booking of ana", NA, lambda: d.move("visitor", a["id"], at("09:30"), at("10:30")))
    refuses("the librarian moves 'B999'", BR, lambda: d.move("lindqvist", "B999", at("09:30"), at("10:30")))
    refuses("a time that the clocks skip", BR, lambda: d.move("ana", a["id"], "2026-03-29T02:30", "2026-03-29T03:30"))
    same("six refused moves, the file", before, store.load()[1])
    same("the librarian moves it, the owner", "ana", d.move("lindqvist", a["id"], at("10:00"), at("11:00"))["owner"])

@case("a cancelled booking cannot be moved")
def _():
    store, d, (a,) = start_with(("ana", "glass", "09:00", "10:00"))
    d.cancel("ana", a["id"])
    refuses("moving a cancelled booking", BR, lambda: d.move("ana", a["id"], at("14:00"), at("15:00")))
    same("the confirmed bookings", [], confirmed(store))

@case("a move and a booking for the same time, in all orders")
def _():
    for order in itertools.product(("D1", "D2"), repeat=7):
        store, d, (a,) = start_with(("ana", "glass", "09:00", "10:00"))
        results = at_once(store, {"D1": lambda s: desk(s, GAP).move("ana", a["id"], at("14:00"), at("15:00")),
                                  "D2": lambda s: desk(s, GAP).book("ben", "glass", at("14:30"), at("15:30"))}, order)
        same(f"the order {' '.join(order)}, the two results", ["Conflict", "dict"], sorted(type(r).__name__ for r in results.values()))
        moved = isinstance(results["D1"], dict)
        same(f"the order {' '.join(order)}, the starts in the file", [("ana", at("14:00"))] if moved else [("ana", at("09:00")), ("ben", at("14:30"))],
             sorted((b["owner"], b["start"]) for b in confirmed(store)))

@case("the old time goes to at most one person, in all orders")
def _():
    for order in itertools.product(("D1", "D2"), repeat=7):
        store, d, (a,) = start_with(("ana", "glass", "09:00", "10:00"))
        results = at_once(store, {"D1": lambda s: desk(s, GAP).move("ana", a["id"], at("14:00"), at("15:00")),
                                  "D2": lambda s: desk(s, GAP).book("ben", "glass", at("09:00"), at("10:00"))}, order)
        booked = isinstance(results["D2"], dict)
        same(f"the order {' '.join(order)}, the people in the file", ["ana", "ben"] if booked else ["ana"], sorted(b["owner"] for b in confirmed(store)))
        same(f"the order {' '.join(order)}, ana's new start", [at("14:00")], [b["start"] for b in confirmed(store) if b["owner"] == "ana"])

done()
''',
    "world": r'''
import copy, itertools, json, random, threading

class Store:
    """The check's own copy of the file service."""
    def __init__(self, bookings=()):
        self._version, self._bookings = 0, copy.deepcopy(list(bookings))
    def load(self):
        return self._version, copy.deepcopy(self._bookings)
    def save(self, bookings):
        self._bookings = copy.deepcopy(list(bookings))
        self._version += 1
    def save_if(self, version, bookings):
        if version != self._version:
            return False
        self.save(bookings)
        return True

class Seat:
    """One desk computer. It moves only when it has the turn."""
    def __init__(self, store, job):
        self.store, self.job = store, job
        self.go, self.pause = threading.Semaphore(0), threading.Semaphore(0)
        self.ended, self.result = False, None
        threading.Thread(target=self.work, daemon=True).start()
        self.pause.acquire()
    def work(self):
        try:
            self.result = self.job(self)
        except BaseException as e:
            self.result = e
        self.ended = True
        self.pause.release()
    def call(self, name, *args):
        self.pause.release()
        self.go.acquire()
        return getattr(self.store, name)(*args)
    def load(self): return self.call("load")
    def save(self, bookings): return self.call("save", bookings)
    def save_if(self, version, bookings): return self.call("save_if", version, bookings)
    def turn(self):
        if not self.ended:
            self.go.release()
            self.pause.acquire()

def at_once(store, jobs, order):
    seats = {name: Seat(store, job) for name, job in jobs.items()}
    for name in order:
        seats[name].turn()
    for seat in seats.values():
        while not seat.ended:
            seat.turn()
    return {name: seat.result for name, seat in seats.items()}

ROOMS = {"glass": {"name": "Glass Room", "seats": 6, "zone": "Europe/Berlin"},
         "attic": {"name": "Attic Studio", "seats": 12, "zone": "Europe/Berlin"},
         "pier": {"name": "Pier Room", "seats": 20, "zone": "America/Halifax"}}
PEOPLE = {"ana": {"role": "student"}, "ben": {"role": "student"}, "cem": {"role": "student"}, "visitor": {"role": "guest"},
          "okafor": {"role": "teacher"}, "duarte": {"role": "teacher"}, "lindqvist": {"role": "librarian"}}

desk_mod, errors = use("rooms.desk"), use("rooms.errors")

def desk(store, rooms=ROOMS):
    return desk_mod.BookingDesk(store, copy.deepcopy(rooms), copy.deepcopy(PEOPLE))

def at(clock, day="2026-03-02"):
    return f"{day}T{clock}"

def clock(minutes):
    return f"{minutes // 60:02}:{minutes % 60:02}"

def ids(bookings):
    return [b["id"] for b in bookings]

def confirmed(store, room=None):
    return [b for b in store.load()[1] if b["status"] == "confirmed" and room in (None, b["room"])]

def need_zones():
    """Without time zone data nobody can pass, and that is not the learner's fault."""
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    for name in ("Europe/Berlin", "America/Halifax"):
        try:
            ZoneInfo(name)
        except ZoneInfoNotFoundError:
            say("FAIL", f"time zone data is installed: this Python cannot find the time zone {name}. That is a problem of this computer, not of your code. "
                "Python looks in /usr/share/zoneinfo, or in the package tzdata")
            sys.exit(1)
''',
}

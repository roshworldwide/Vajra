"""E10-X06: a food bank shares numbers with the city without telling who came."""
from authoring import lab
from strands.e05_harness import HARNESS

SHARE_DOC = r'''
"""What the food bank stores, how long it keeps it, and what the city may see.

Days are whole numbers. Month m has the days 30 * m to 30 * m + 29.

minimal(form)
    Turns a sign-up form into the record that is stored. The record has exactly these fields:
        "district"   one of DISTRICTS
        "people"     a whole number from 1 to 20
        "consent"    True only if the form says exactly True, else False
        "phone"      only if the form has "remind": True and a phone number. Otherwise the field is absent.
    Other fields of the form are not needed for the work, so they are not stored.
    A wrong district or number of people raises ValueError. The error is written to a log that many people
    read. So its message must not contain anything that the person has typed.

purge(households, visits, today)
    Returns two new values (households, visits). A visit is kept for 365 days: one from day today - 365 stays,
    an older one goes. A household stays if it has a visit that is kept, or if it signed up on day
    today - 365 or later. Visits of households that are not there any more go too.
        households   {id: {"district", "people", "consent", "since", and perhaps "phone"}}
        visits       a list of (household id, day)

report(households, visits, month)
    The table for the city: {district: {"1-2": n, "3-4": n, "5+": n, "all": n}} for every one of DISTRICTS.
    The columns are sizes of households. n is the number of different *households* that came in this month.
    Only households with consent count.
    A small number points to a person. So in each row:
      - every number from 1 to 4 is replaced by "hidden", also in the column "all",
      - "hidden" tells the reader: at least 1. Nobody may be able to work out a number from 1 to 4 from the
        rest of the row, for example by subtracting from "all". Where that is possible, one more number
        that is not 0 is hidden, but not "all",
      - nothing else is hidden. A 0 is always shown.

export(user, households, visits, month, log)
    Returns the report if the user has the role "coordinator" and "active" is True. Everybody else gets Denied.
    Every attempt adds one entry to the list `log`:
        {"who": name of the user, "month": month, "allowed": True or False}
"""
DISTRICTS = ["Harbour", "Hill", "Mill"]
SIZES = ["1-2", "3-4", "5+"]


class Denied(Exception):
    pass

'''

SHARE_OLD = SHARE_DOC + r'''
def size(people):
    return "1-2" if people <= 2 else "3-4" if people <= 4 else "5+"


def minimal(form):
    if form["district"] not in DISTRICTS or not 1 <= form["people"] <= 20:
        raise ValueError(f"cannot store {form}")
    return dict(form)


def purge(households, visits, today):
    return households, [(who, day) for who, day in visits if day > today - 365]


def report(households, visits, month):
    table = {district: {**{name: 0 for name in SIZES}, "all": 0} for district in DISTRICTS}
    for who, day in visits:
        if day // 30 == month:
            row = table[households[who]["district"]]
            row[size(households[who]["people"])] += 1
            row["all"] += 1
    return table


def export(user, households, visits, month, log):
    log.append({"who": user["name"], "month": month, "allowed": True})
    return report(households, visits, month)
'''

SHARE_SOL = SHARE_DOC + r'''
def size(people):
    return "1-2" if people <= 2 else "3-4" if people <= 4 else "5+"


def minimal(form):
    people = form.get("people")
    if form.get("district") not in DISTRICTS:
        raise ValueError("the district is not one of ours")
    if type(people) is not int or not 1 <= people <= 20:
        raise ValueError("the number of people must be a whole number from 1 to 20")
    record = {"district": form["district"], "people": people, "consent": form.get("consent") is True}
    if form.get("remind") is True and form.get("phone"):
        record["phone"] = form["phone"]
    return record


def purge(households, visits, today):
    oldest = today - 365
    kept = [(who, day) for who, day in visits if day >= oldest and who in households]
    active = {who for who, day in kept}
    return {who: dict(record) for who, record in households.items() if who in active or record["since"] >= oldest}, kept


def is_small(number):
    return 1 <= number <= 4


def protect(row):
    """Hide small numbers, and one more if the hidden ones could still be worked out."""
    hidden = {name for name in SIZES if is_small(row[name])}
    if hidden and not is_small(row["all"]):
        rest = sum(row[name] for name in hidden)        # the reader gets this by subtraction
        # One hidden number is the rest itself. And if the rest equals the count of hidden numbers, each one is 1.
        if len(hidden) == 1 or rest == len(hidden):
            hidden.add(min((name for name in SIZES if name not in hidden and row[name] > 0), key=lambda name: row[name]))
    if is_small(row["all"]):
        hidden.add("all")
    return {name: "hidden" if name in hidden else number for name, number in row.items()}


def report(households, visits, month):
    came = {who for who, day in visits if day // 30 == month and who in households and households[who]["consent"] is True}
    table = {}
    for district in DISTRICTS:
        sizes = [size(households[who]["people"]) for who in came if households[who]["district"] == district]
        table[district] = protect({**{name: sizes.count(name) for name in SIZES}, "all": len(sizes)})
    return table


def export(user, households, visits, month, log):
    allowed = user.get("role") == "coordinator" and user.get("active") is True
    log.append({"who": user.get("name"), "month": month, "allowed": allowed})
    if not allowed:
        raise Denied("only an active coordinator may export the report")
    return report(households, visits, month)
'''

DEMO = r'''
"""One month with invented households. Run: python3 demo.py"""
from share import export, minimal

form = {"name": "Invented Person", "street": "Quay 4", "birthday": "1990-02-30", "district": "Mill",
        "people": 3, "consent": True, "phone": "555-0199", "remind": False, "remarks": "lost the job in May"}
print("stored:", minimal(form))

households, visits = {}, []
for number, (district, people) in enumerate([("Harbour", 2)] * 9 + [("Harbour", 6)] + [("Mill", 3)] * 7 + [("Hill", 1)]):
    households[number] = {"district": district, "people": people, "consent": True, "since": 0}
    visits += [(number, 3), (number, 17)]
log = []
for user in ({"name": "Pat", "role": "driver", "active": True}, {"name": "Sam", "role": "coordinator", "active": True}):
    try:
        for district, row in export(user, households, visits, 0, log).items():
            print(user["name"], district, row)
    except Exception as problem:
        print(user["name"], type(problem).__name__)
print("log:", log)
'''

HELP = r'''
import copy, itertools, random
share = use("share")
SIZES, DISTRICTS = share.SIZES, share.DISTRICTS
PEOPLE = {"1-2": 2, "3-4": 3, "5+": 7}

def month_with(*counts, district="Hill", month=2):
    """Households and visits so that this many households of each size came to one district."""
    households, visits = {}, []
    for name, count in zip(SIZES, counts):
        for _i in range(count):
            number = len(households)
            households[number] = {"district": district, "people": PEOPLE[name], "consent": True, "since": 0}
            visits.append((number, 30 * month + number % 30))
    return households, visits

def row_for(*counts):
    return share.report(*month_with(*counts), 2)["Hill"]

def denied(*args):
    try:
        share.export(*args)
    except share.Denied:
        return True
    return False
'''

lab(
    id="E10-X06", slot="transfer", title="One large family in the harbour district", family="e10-small-counts", skill="data-minimisation", minutes=115,
    objective="Store only what the work needs, let old data go, and publish counts from which nobody can work out a single household.",
    ticket="""
    A food bank gets money from the city. In return it sends a monthly table: how many households came, by district and by size. In March the table said that one household with five or more people came from the harbour district. Everybody there knew who that was. A child was teased at school about it.

    The program has more problems of this kind. It stores the whole sign-up form, although the work needs only a few fields. It never lets a household go. Its error messages contain what people have typed. Anybody who is logged in can export the table. And it counts visits, although the city asked for households.

    `python3 demo.py` shows an invented month. Bring `share.py` in line with the contract at its top. The city needs the totals, so hide as little as the rules allow. Remember that a reader can add and subtract. All names and numbers here are invented.
    """,
    files={"share.py": SHARE_OLD, "demo.py": DEMO}, editable=["share.py"],
    visible=HARNESS + HELP + r'''
@case("a small number is hidden, zeros and totals are shown")
def _():
    got = row_for(3, 3, 0)
    if got != {"1-2": "hidden", "3-4": "hidden", "5+": 0, "all": 6}:
        return f"3, 3 and 0 households gave {got}"

@case("a row without small numbers is shown completely")
def _():
    got = row_for(5, 0, 12)
    if got != {"1-2": 5, "3-4": 0, "5+": 12, "all": 17}:
        return f"5, 0 and 12 households gave {got}"

@case("the record has only the fields that the work needs")
def _():
    got = share.minimal({"name": "Invented", "district": "Mill", "people": 3, "consent": True, "phone": "555-0199", "remind": False})
    if got != {"district": "Mill", "people": 3, "consent": True}:
        return f"stored: {got}"

@case("a driver cannot export the table")
def _():
    if not denied({"name": "Pat", "role": "driver", "active": True}, {}, [], 2, []):
        return "the report was handed out"

done()
''',
    heldout=HARNESS + HELP + r'''
@case("no number from 1 to 4 can be worked out from any row")
def _():
    for counts in itertools.product([0, 1, 2, 3, 4, 5, 6, 20], repeat=3):
        row, total = row_for(*counts), sum(counts)
        shown = [row[name] for name in SIZES]
        for value, true in zip(shown + [row["all"]], (*counts, total)):
            if value != "hidden" and (value != true or 1 <= true <= 4):
                return f"{counts} households gave {row}"
        possible = [c for c in itertools.product(range(0, 21), repeat=3) if all((a >= 1) if s == "hidden" else a == s for a, s in zip(c, shown))
                    and (sum(c) >= 1 if row["all"] == "hidden" else sum(c) == total)] if "hidden" in shown and total <= 20 else None
        if possible is None and "hidden" in shown:
            rest = total - sum(s for s in shown if s != "hidden")
            n = shown.count("hidden")
            certain = row["all"] != "hidden" and (n == 1 or rest == n)
            if certain:
                return f"{counts} households gave {row}. The hidden numbers follow from a subtraction"
        for i, true in enumerate(counts):
            if possible is not None and 1 <= true <= 4 and len({c[i] for c in possible}) < 2:
                return f"{counts} households gave {row}. Only {true} is possible for {SIZES[i]}"

@case("no more is hidden than necessary")
def _():
    for counts in itertools.product([0, 1, 2, 3, 4, 5, 6, 20], repeat=3):
        row, total = row_for(*counts), sum(counts)
        small = [c for c in counts if 1 <= c <= 4]
        extra = [c for c, name in zip(counts, SIZES) if row[name] == "hidden" and not 1 <= c <= 4]
        needed = bool(small) and total > 4 and (len(small) == 1 or sum(small) == len(small))
        if 0 in extra or len(extra) > needed:
            return f"{counts} households gave {row}. Too much is hidden"
        if row["all"] == "hidden" and not 1 <= total <= 4:
            return f"{counts} households gave {row}. The total {total} can be shown"

@case("households are counted, not visits")
def _():
    households, _v = month_with(1, 6, 0)
    visits = [(0, 60 + i) for i in range(9)] + [(n, 61) for n in range(1, 7)] * 2
    row = share.report(households, visits, 2)["Hill"]
    if row["all"] != 7 or row["1-2"] != "hidden":
        return f"one household came nine times and six others twice: {row}"

@case("only this month, only with consent, only known households, every district")
def _():
    households, visits = month_with(8, 0, 9)
    for number in (0, 1):
        households[number]["consent"] = False
    households[2]["consent"] = "yes"
    visits += [(999, 65)] + [(n, d) for n in range(3) for d in (59, 90)]
    got = share.report(households, visits, 2)
    zero = {"1-2": 0, "3-4": 0, "5+": 0, "all": 0}
    if got != {"Harbour": zero, "Hill": {"1-2": 5, "3-4": 0, "5+": 9, "all": 14}, "Mill": zero}:
        return f"got {got}"
    if share.report(households, visits, 1)["Hill"]["all"] != 0 or share.report({}, [], 0) != {d: zero for d in DISTRICTS}:
        return "a month without counted visits must be all zeros"

@case("sizes of households are sorted into the right column")
def _():
    for people, name in ((1, "1-2"), (2, "1-2"), (3, "3-4"), (4, "3-4"), (5, "5+"), (20, "5+")):
        households = {n: {"district": "Mill", "people": people, "consent": True, "since": 0} for n in range(6)}
        got = share.report(households, [(n, 0) for n in range(6)], 0)["Mill"]
        if got[name] != 6 or got["all"] != 6:
            return f"six households with {people} people: {got}"

@case("the stored record is minimal in every case")
def _():
    base = {"name": "Invented", "street": "Quay 4", "birthday": "x", "remarks": "y", "district": "Hill", "people": 5, "phone": "555-0199"}
    for extra, want in (({"consent": True, "remind": True}, {"consent": True, "phone": "555-0199"}), ({}, {"consent": False}),
                        ({"consent": "yes", "remind": "no"}, {"consent": False}), ({"consent": 1, "remind": True, "phone": ""}, {"consent": False}),
                        ({"consent": True, "remind": False}, {"consent": True})):
        form = {**base, **extra}
        before = copy.deepcopy(form)
        got = share.minimal(form)
        if got != {"district": "Hill", "people": 5, **want}:
            return f"the form with {extra} gave {got}"
        if form != before:
            return "the form was changed"

@case("a refused form is not repeated in the message")
def _():
    good = {"name": "Zanzibar", "street": "Quay 4", "district": "Hill", "people": 3, "phone": "555-0199", "consent": True}
    for wrong in ({"district": "Zanzibar Street 9"}, {"people": 0}, {"people": 21}, {"people": "555-0199"}, {"people": 2.5}, {"people": True}, {"people": None}, {"district": None}):
        try:
            got = share.minimal({**good, **wrong})
        except ValueError as e:
            text = f"{e} {e.args} {e.__cause__ or ''}"
            if any(word in text for word in ("Zanzibar", "555-0199", "Quay")):
                return f"{wrong}: the message is {str(e)!r}"
            continue
        return f"{wrong} was accepted as {got}"

@case("old visits and households go, and the border is exact")
def _():
    def home(since):
        return {"district": "Hill", "people": 2, "consent": True, "since": since, "phone": "555"}
    households = {1: home(0), 2: home(0), 3: home(635), 4: home(634), 5: home(0)}
    visits = [(1, 635), (2, 634), (1, 100), (5, 900), (77, 990), (2, 0)]
    before = copy.deepcopy((households, visits))
    got = share.purge(households, visits, 1000)
    if (households, visits) != before:
        return "the given data was changed. A caller who holds on to it would lose or keep the wrong things"
    if set(got[0]) != {1, 3, 5}:
        return f"on day 1000 the households 1, 3 and 5 stay, got {sorted(got[0])}"
    if got[0][1] != home(0) or sorted(got[1]) != [(1, 635), (5, 900)]:
        return f"visits that stay: {sorted(got[1])}, expected (1, 635) and (5, 900)"

@case("every attempt is noted, also a refused one, and without household data")
def _():
    households, visits = month_with(9, 9, 9)
    log = []
    good = {"name": "Sam", "role": "coordinator", "active": True}
    if share.export(good, households, visits, 2, log) != share.report(households, visits, 2):
        return "a coordinator gets the report"
    for user in ({"name": "Pat", "role": "driver", "active": True}, {**good, "active": False}, {"name": "Sam", "role": "coordinator"}, {**good, "role": "Coordinator"}, {"name": "Eve"}):
        if not denied(user, households, visits, 3, log):
            return f"{user} got the report"
    want = [{"who": "Sam", "month": 2, "allowed": True}] + [{"who": n, "month": 3, "allowed": False} for n in ("Pat", "Sam", "Sam", "Sam", "Eve")]
    if log != want:
        return f"the log is {log}"

done()
''',
    solution={"share.py": SHARE_SOL},
    wrong=[
        ("Small numbers are hidden, but the total is shown beside them. If only one number is hidden, a reader gets it back with one subtraction.", {
            "share.py": SHARE_SOL.replace("if len(hidden) == 1 or rest == len(hidden):", "if False:")}),
        ("One hidden number is protected, but two are thought to be safe. If their sum is 2, both must be 1, because hidden means at least 1.", {
            "share.py": SHARE_SOL.replace("if len(hidden) == 1 or rest == len(hidden):", "if len(hidden) == 1:")}),
        ("The error message repeats the form. The phone number of somebody who made a typing mistake then stands in a log that many people read.", {
            "share.py": SHARE_SOL.replace('raise ValueError("the number of people must be a whole number from 1 to 20")', 'raise ValueError(f"{people!r} is not a number of people from 1 to 20")')}),
        ("Refused attempts raise an exception before anything is noted. Nobody will ever see that somebody without permission keeps trying.", {
            "share.py": SHARE_SOL.replace('''    log.append({"who": user.get("name"), "month": month, "allowed": allowed})
    if not allowed:
        raise Denied("only an active coordinator may export the report")
''', '''    if not allowed:
        raise Denied("only an active coordinator may export the report")
    log.append({"who": user.get("name"), "month": month, "allowed": allowed})
''')}),
    ],
    questions=[
        ("q1", "A row shows `hidden`, 20, 0 and the total 23. How many households are hidden?", "3",
         "23 - 20 - 0 = 3. The word hidden has protected nobody.", ["It cannot be known", "3", "at least 5"]),
        ("q2", "A row shows `hidden`, `hidden`, 0 and the total 8. Can a reader know one of the two numbers?", "No, there are several possible pairs",
         "1 and 7, 2 and 6, 3 and 5 and so on all fit. Hidden says only: at least 1.", ["Yes, both are 4", "No, there are several possible pairs", "Yes, one is 0"]),
    ],
    hints=[
        "Work on the four functions one after the other. `minimal`, `purge` and `export` need only careful reading. `report` needs paper.",
        "For `report`, first write the true table with households, without any hiding. A set of household ids counts each one once.",
        "Now be the reader. You see a row with one hidden number and the total. Which sum do you calculate? What if two numbers are hidden and their sum is 2?",
        "If the total itself is from 1 to 4, it is hidden, and then the reader has nothing to subtract from. In which cases is one more hidden number still needed?",
        "Choose the smallest other number that is not 0. Check your rule by trying all rows with small numbers and listing what a reader considers possible.",
    ],
    notes="""
    The lab joins four habits: store less, keep it for a limited time, publish with care, and note who asked. The mathematical part is the smallest, but it is where careful people fail.

    Hiding a cell is useless while the total stands beside it. The learner should discover the subtraction, and then the second case: two hidden numbers with the sum 2. With three columns, one further hidden number is always enough. A brute-force check over all small rows is the best proof and connects to the strand on testing.

    A design question remains. The function accepts only whole months. If it accepted any first and last day, two reports that differ by one day would reveal who came on that day. This is a reason to keep an interface narrow.

    Discuss the limit: hiding small numbers protects against a reader of this table. A reader who also knows other tables may still find somebody.
    """,
    dims=["requirements", "correctness", "design", "communication"], prereqs=("E10-L02", "E10-L01"),
    failure_injection="All rows of three numbers from a set with small, border and large values, forms with wrong fields, border days, and refused users.",
    change_request="The city asks for one more row with the sum over all districts. Show with an example what a reader could now work out, and suggest a rule that prevents it.",
    recovery="If `report` takes too long, hide the complete row whenever it contains a small number. That is safe. Then make it more useful step by step.",
)

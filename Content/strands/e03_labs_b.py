from authoring import lab
from strands.e01_kit import CHECK, SWAP

# ------------------------------------------------------------ X04 bike states
_BIKE = '''
class WrongState(Exception):
    """The action is not possible right now. The bike has not changed."""


class Bike:
    """A rental bike.

    docked    free for anybody
    reserved  one person has 10 minutes to come and unlock it
    riding    one person is using it
    broken    nobody can use it until it is repaired

    reserve(who)     docked -> reserved
    unlock(who)      docked -> riding, or reserved -> riding for the same person
    dock()           riding -> docked
    cancel()         reserved -> docked
    report_broken()  docked or riding -> broken
    repair()         broken -> docked

    Everything else raises WrongState.
    """

    def __init__(self):
        self._state = "docked"
        self._who = None

    def status(self):
        """What the map shows: "docked", "reserved for Ana", "ridden by Ana" or "broken"."""
        words = {"reserved": "reserved for ", "riding": "ridden by "}
        return words.get(self._state, self._state) + (self._who or "")

    def _go(self, allowed, state, who=None):
        if self._state not in allowed:
            raise WrongState(f"not possible while the bike is {self._state}")
        self._state, self._who = state, who

    def reserve(self, who):
        self._go(["docked"], "reserved", who)

    def unlock(self, who):
        if self._state == "reserved" and self._who != who:
            raise WrongState("reserved for somebody else")
        self._go(["docked", "reserved"], "riding", who)

    def dock(self):
        self._go(["riding"], "docked")

    def cancel(self):
        self._go(["reserved"], "docked")

    def report_broken(self):
        self._go(["docked", "riding"], "broken")

    def repair(self):
        self._go(["broken"], "docked")
'''

lab(
    id="E03-X04", slot="testdesign", title="A bike that two people reserved", family="e03-bike-state-tests",
    skill="invalid-states", minutes=45,
    objective="Write tests that walk through allowed and forbidden steps of a state machine, and that check the state after a refused step.",
    ticket="""
    A bike rental runs four different programs for its bikes, one per city, all with the same methods. In Lyon two people reserved the same bike. In Turin a bike was refused to a second person, and after that it no longer opened for the person who had reserved it. Both programs had passed “the tests”, which only covered one happy ride.

    The company wants one test file that every city must pass. The rules are in the description at the top of `bike.py`, and that version follows them. Write the tests in `test_bike.py`. Use only the public methods, because each city stores its state in another way. Your file will be run on a second correct program and on seven programs with a fault.
    """,
    files={
        "bike.py": _BIKE,
        "test_bike.py": '''
"""Every function whose name starts with test_ is run on the program of each city."""
from bike import Bike, WrongState


def refused(action, *arguments):
    """True if the action raises WrongState."""
    try:
        action(*arguments)
    except WrongState:
        return True
    return False


def test_a_normal_ride():
    b = Bike()
    b.reserve("Ana")
    b.unlock("Ana")
    assert b.status() == "ridden by Ana"
    b.dock()
    assert b.status() == "docked"
''',
    },
    editable=["test_bike.py"],
    visible=CHECK + SWAP + r'''
with open("bike.py") as f:
    CURRENT = f.read()


def own():
    count, failure = run_tests("test_bike.py", "bike", CURRENT)
    if failure:
        return failure
    if count < 3:
        return f"{count} test functions so far. One happy ride is what the company already had"


def lyon():
    faulty = CURRENT.replace('self._go(["docked"], "reserved", who)', 'self._go(["docked", "reserved"], "reserved", who)')
    if run_tests("test_bike.py", "bike", faulty)[1] is None:
        return "all your tests pass on the program from Lyon"


check("your tests pass on the correct program", own)
check("your tests fail in Lyon, where two people reserved one bike", lyon)
finish()
''',
    heldout=CHECK + SWAP + r'''
with open("bike.py") as f:
    CURRENT = f.read()


def swap(old, new):
    assert CURRENT.count(old) == 1, old
    return CURRENT.replace(old, new)


OTHER_CITY = """
class WrongState(Exception):
    pass

class Docked:
    text = "docked"

class Broken:
    text = "broken"

class Reserved:
    def __init__(self, person):
        self.person = person
        self.text = "reserved for " + person

class Riding:
    def __init__(self, person):
        self.text = "ridden by " + person

class Bike:
    def __init__(self):
        self.now = Docked()

    def status(self):
        return self.now.text

    def need(self, *kinds):
        if not isinstance(self.now, kinds):
            raise WrongState("no")

    def reserve(self, who):
        self.need(Docked)
        self.now = Reserved(who)

    def unlock(self, who):
        self.need(Docked, Reserved)
        if isinstance(self.now, Reserved) and self.now.person != who:
            raise WrongState("somebody else")
        self.now = Riding(who)

    def dock(self):
        self.need(Riding)
        self.now = Docked()

    def cancel(self):
        self.need(Reserved)
        self.now = Docked()

    def report_broken(self):
        self.need(Docked, Riding)
        self.now = Broken()

    def repair(self):
        self.need(Broken)
        self.now = Docked()
"""
FAULTY = [
    ("Lyon: a second person can reserve", swap('self._go(["docked"], "reserved", who)', 'self._go(["docked", "reserved"], "reserved", who)')),
    ("Turin: a refused unlock still changes who holds the bike", swap(
        '        if self._state == "reserved" and self._who != who:\n',
        '        if self._state == "reserved" and self._who != who:\n            self._who = who\n')),
    ("Porto: anybody can unlock a reserved bike", swap('self._who != who', 'False')),
    ("Ghent: a broken bike can be unlocked", swap('self._go(["docked", "reserved"], "riding", who)', 'self._go(["docked", "reserved", "broken"], "riding", who)')),
    ("Basel: docking twice is accepted", swap('self._go(["riding"], "docked")', 'self._go(["riding", "docked"], "docked")')),
    ("Malmo: a ridden bike can be reserved for later", swap('self._go(["docked"], "reserved", who)', 'self._go(["docked", "riding"], "reserved", who)')),
    ("Graz: a bike cannot be reported broken during a ride", swap('self._go(["docked", "riding"], "broken")', 'self._go(["docked"], "broken")')),
]


def passes(source):
    def run():
        count, failure = run_tests("test_bike.py", "bike", source)
        return failure if count else (failure or "no test_ functions were found")
    return run


def caught(source):
    def run():
        bad = passes(CURRENT)()
        if bad:
            return "your tests do not pass on the correct program: " + bad
        if run_tests("test_bike.py", "bike", source)[1] is None:
            return "all your tests pass on this program"
    return run


check("the correct program passes", passes(CURRENT))
check("a correct program with another inside passes", passes(OTHER_CITY))
for story, source in FAULTY:
    check(story, caught(source))
finish()
''',
    solution={"test_bike.py": '''
"""Every function whose name starts with test_ is run on the program of each city."""
from bike import Bike, WrongState

ACTIONS = {
    "reserve": ("Bo",), "unlock": ("Bo",), "dock": (), "cancel": (), "report_broken": (), "repair": (),
}
# How to reach each state, and what each action leads to from there.
# Actions that are not listed must be refused.
ROUTES = {
    "docked": [],
    "reserved for Ana": [("reserve", "Ana")],
    "ridden by Ana": [("unlock", "Ana")],
    "broken": [("report_broken",)],
}
ALLOWED = {
    "docked": {"reserve": "reserved for Bo", "unlock": "ridden by Bo", "report_broken": "broken"},
    "reserved for Ana": {"cancel": "docked"},
    "ridden by Ana": {"dock": "docked", "report_broken": "broken"},
    "broken": {"repair": "docked"},
}


def bike_in(state):
    b = Bike()
    for name, *arguments in ROUTES[state]:
        getattr(b, name)(*arguments)
    assert b.status() == state, f"could not reach {state}: {b.status()}"
    return b


def test_every_action_in_every_state():
    for state, allowed in ALLOWED.items():
        for action, arguments in ACTIONS.items():
            b = bike_in(state)
            try:
                getattr(b, action)(*arguments)
                refused = False
            except WrongState:
                refused = True
            expected = allowed.get(action, state)
            assert refused == (action not in allowed), f"{action} while {state}: refused is {refused}"
            assert b.status() == expected, f"{action} while {state}: now {b.status()}, expected {expected}"


def test_the_person_with_the_reservation_can_still_unlock_after_a_stranger_tried():
    b = bike_in("reserved for Ana")
    try:
        b.unlock("Bo")
    except WrongState:
        pass
    b.unlock("Ana")
    assert b.status() == "ridden by Ana"


def test_a_docked_bike_is_free_for_everybody():
    b = bike_in("ridden by Ana")
    b.dock()
    b.unlock("Bo")
    assert b.status() == "ridden by Bo"
'''},
    wrong=[
        ("checks that forbidden steps are refused, but never looks at the bike afterwards", {"test_bike.py": '''
from bike import Bike, WrongState


def refused(action, *arguments):
    try:
        action(*arguments)
    except WrongState:
        return True
    return False


def test_ride():
    b = Bike()
    b.reserve("Ana")
    b.unlock("Ana")
    b.dock()
    assert b.status() == "docked"


def test_refusals():
    b = Bike()
    assert refused(b.dock)
    b.reserve("Ana")
    assert refused(b.reserve, "Bo")
    assert refused(b.unlock, "Bo")
    b = Bike()
    b.unlock("Ana")
    assert refused(b.reserve, "Bo")


def test_broken():
    b = Bike()
    b.unlock("Ana")
    b.report_broken()
    assert refused(b.unlock, "Bo")
    b.repair()
    assert b.status() == "docked"
'''}),
        ("sets the hidden fields directly to reach a state", {"test_bike.py": '''
from bike import Bike, WrongState


def expect_refusal(state, action, *arguments):
    b = Bike()
    b._state, b._who = state, "Ana"
    before = b.status()
    try:
        getattr(b, action)(*arguments)
    except WrongState:
        assert b.status() == before
        return
    raise AssertionError(f"{action} was accepted while {state}")


def test_a():
    expect_refusal("reserved", "reserve", "Bo")
    expect_refusal("reserved", "unlock", "Bo")


def test_b():
    expect_refusal("broken", "unlock", "Bo")
    expect_refusal("riding", "reserve", "Bo")


def test_c():
    b = Bike()
    b.unlock("Ana")
    b.report_broken()
    b.repair()
    try:
        b.dock()
    except WrongState:
        return
    raise AssertionError("docked twice")
'''}),
    ],
    hints=[
        "Draw the four states as circles and the six actions as arrows. Every arrow that is *not* in your drawing is a test too.",
        "4 states and 6 actions make 24 pairs. Only 7 of them are allowed for a stranger. A loop over a table can cover them all.",
        "WrongState promises two things: the action is refused, and “the bike has not changed”. Check `status()` after every refusal.",
        "For the story from Turin: Ana reserves, Bo tries and is refused, then Ana unlocks. What must happen?",
        "Reach each state through public methods, for example `report_broken()` on a new bike. Fields with an underscore are different in each city.",
    ],
    notes="""
    The table approach is the strong solution: for each state and each action, the expected next state or a refusal. It turns “did I think of everything” into counting to 24. A learner who writes seven separate stories can also pass and should be asked how they would notice a missing one.

    Turin is the fault that most suites miss. The action is refused correctly and the damage is already done. Checking the state after an error is a habit worth building.

    In Rust this class could be four types with methods that consume the old one: `Docked::reserve(self, who) -> Reserved`. Then most of these tests are not needed, because the forbidden calls do not compile. In Python the tests are the safety net.
    """,
    dims=["testing", "correctness"],
    questions=[("p1", "A new bike and the actions reserve, unlock, dock, cancel, report_broken and repair. How many of the six are allowed in the state docked?", "3",
                "reserve, unlock and report_broken. The other three need a reservation, a ride or a broken bike.", ["2", "3", "4", "6"])],
    change_request="A reservation now ends after 10 minutes. Time is given as a parameter: `status(now)`. Which new pairs of state and action appear in your table?",
    recovery="Keep the helper `refused` and the happy ride. Add one state at a time.",
    failure_injection="The held-out check runs your file against eight other programs with the same methods.",
)

# ------------------------------------------------------------ X05 pricing engine
_ENGINE = '''
"""A general rule engine. Rules can be added, ordered, stopped and hooked."""

STOP = object()


class Context(dict):
    """The data of one run. Rules change context["price"]."""

    def __init__(self, data):
        super().__init__(data)
        self["applied"] = []


class Rule:
    def __init__(self, function, priority):
        self.function = function
        self.name = function.__name__
        self.priority = priority

    def run(self, context):
        before = context.get("price")
        try:
            outcome = self.function(context)
        except KeyError:
            return None    # the rule needs a detail that this ticket does not have
        context["price"] = round(context["price"])
        if context["price"] != before:
            context["applied"].append(self.name)
        return outcome


class Engine:
    def __init__(self):
        self.rules = []
        self.finishers = []

    def rule(self, priority):
        """Decorator: add a rule. Rules with a higher priority run earlier."""
        def add(function):
            position = 0
            while position < len(self.rules) and self.rules[position].priority > priority:
                position += 1
            self.rules.insert(position, Rule(function, priority))
            return function
        return add

    def finisher(self, function):
        """Decorator: runs at the end, whatever the rules did."""
        self.finishers.append(function)
        return function

    def run(self, data):
        context = Context(data)
        for rule in self.rules:
            if rule.run(context) is STOP:
                break
        for function in self.finishers:
            function(context)
        return context
'''
_RULES = '''
"""The entry prices of the swimming pool, in cents."""
from engine import STOP, Engine

pool = Engine()


@pool.rule(priority=10)
def voucher(c):
    c["price"] = c["price"] - c["voucher"]


@pool.rule(priority=100)
def base(c):
    c["price"] = 650 if c["age"] >= 16 else 350


@pool.rule(priority=50)
def member(c):
    if c["member"]:
        c["price"] = c["price"] * 0.85


@pool.rule(priority=50)
def late(c):
    if c["hour"] >= 20:
        c["price"] = c["price"] - 150


@pool.rule(priority=90)
def toddler(c):
    if c["age"] < 4:
        c["price"] = 0
        return STOP


@pool.rule(priority=40)
def group(c):
    if c["group"] >= 10 and "member" not in c["applied"]:
        c["price"] = c["price"] * 0.75


@pool.finisher
def ten_cent_steps(c):
    c["price"] = c["price"] // 10 * 10


@pool.finisher
def never_negative(c):
    c["price"] = max(c["price"], 0)
'''
_X05_REF = r'''
import sys as _sys


class _Gone:
    """The files that are deleted on Friday."""

    def find_spec(self, name, path=None, target=None):
        if name in ("engine", "rules"):
            raise ImportError(f"{name}.py was deleted on Friday")


_sys.meta_path.insert(0, _Gone())


def half_even(numerator, denominator):
    whole, rest = divmod(numerator, denominator)
    if 2 * rest > denominator or (2 * rest == denominator and whole % 2):
        whole += 1
    return whole


def expected(t):
    """Price and steps, worked out with whole numbers only."""
    price = 650 if t["age"] >= 16 else 350
    steps = [("base", price)]
    if t["age"] < 4:
        return 0, steps + [("toddler", 0)]
    if t["hour"] >= 20:
        price -= 150
        steps.append(("late", price))
    if t["member"]:
        price = half_even(price * 85, 100)
        steps.append(("member", price))
    elif t.get("group", 0) >= 10:
        price = half_even(price * 75, 100)
        steps.append(("group", price))
    if t.get("voucher"):
        price = max(price - t["voucher"], 0)
        steps.append(("voucher", price))
    if price % 10:
        price -= price % 10
        steps.append(("rounding", price))
    return price, steps


def quoted(t):
    from prices import quote
    return quote(t)


def rows(*cases):
    def run():
        for t in cases:
            got, want = quoted(dict(t)), expected(t)[0]
            if got != want:
                return f"{t} costs {got}, until now it cost {want}"
    return run


def T(age, hour=12, member=False, **more):
    return dict(age=age, hour=hour, member=member, **more)
'''

lab(
    id="E03-X05", slot="unassisted", title="The rule engine with one set of rules", family="e03-delete-the-engine",
    skill="remove-abstraction", minutes=75,
    objective="Remove a general engine that serves a single price list, keep every price to the cent, and gain a feature that the engine made hard.",
    ticket="""
    The entry price of a swimming pool goes through `engine.py`: priorities, hooks, a context and a way to stop. It was written three years ago “for all future price lists”. There has been one price list ever since. Last month a cashier asked why an evening ticket for a member costs 4.20, and it took two people an afternoon to answer.

    `engine.py` and `rules.py` will be deleted on Friday. Rewrite `prices.py` so that it works without them. **Every price must stay the same to the cent**, also where you find it odd. In addition, finance needs `explain(ticket)`, which lists each step. `README.txt` describes it.

    `till.py` and `website.py` belong to others and call `quote`. The checks run with both old files gone.
    """,
    files={
        "README.txt": """
A ticket is a dictionary.
  age      whole years
  hour     hour of entry, 0 to 23
  member   True or False
  group    number of people in the group. Missing if there is no group.
  voucher  value in cents, 0 or more. Missing if there is no voucher.
Other entries, such as a name, may be present and have no effect.

quote(ticket)    the price in cents. The ticket is not changed.

explain(ticket)  a list of pairs (step, price after this step).
  The first pair is always ("base", ...). After it, only steps that changed
  the price, in the order in which they happen. The names are those of the
  functions in rules.py: late, member, group, voucher, toddler.
  A voucher never takes the price below 0, and the list shows 0 then.
  If cutting to 10-cent steps changes the price, the last pair is
  ("rounding", ...). The last price in the list is the price of the ticket.
""",
        "engine.py": _ENGINE,
        "rules.py": _RULES,
        "prices.py": '''
from rules import pool


def quote(ticket):
    """The price of one ticket in cents."""
    return pool.run(ticket)["price"]


def explain(ticket):
    """The steps that lead to the price. See README.txt."""
    return [(name, None) for name in pool.run(ticket)["applied"]]
''',
        "till.py": '''
from prices import quote


def button_text(ticket):
    cents = quote(ticket)
    return "free" if cents == 0 else f"{cents // 100}.{cents % 100:02d}"
''',
        "website.py": '''
from prices import quote


def family_price(tickets):
    """All tickets of one order. The same dictionary may appear several times."""
    return sum(quote(t) for t in tickets)
''',
    },
    editable=["prices.py"],
    visible=CHECK + _X05_REF + r'''
def explained():
    from prices import explain
    t = T(30, hour=21, member=True)
    return differs([tuple(s) for s in explain(t)], [("base", 650), ("late", 500), ("member", 425), ("rounding", 420)], "the explanation of the 4.20 ticket")


check("single tickets without engine.py", rows(T(30), T(12), T(3), T(30, member=True)))
check("the ticket the cashier asked about costs 4.20", rows(T(30, hour=21, member=True)))
check("its explanation", explained)
finish()
''',
    heldout=CHECK + _X05_REF + r'''
def every_combination():
    import itertools
    for age, hour, member, group, voucher in itertools.product(
            (0, 3, 4, 15, 16, 70), (0, 19, 20, 23), (True, False), (None, 1, 9, 10, 40), (None, 0, 1, 5, 99, 350, 425, 5000)):
        t = T(age, hour, member)
        if group is not None:
            t["group"] = group
        if voucher is not None:
            t["voucher"] = voucher
        price, steps = expected(t)
        got = quoted(dict(t))
        if got != price or isinstance(got, bool) or not isinstance(got, int):
            return f"{t} costs {got!r}, until now it cost {price}"
        from prices import explain
        told = [tuple(s) for s in explain(dict(t))]
        if told != steps:
            return f"{t} is explained as {told}, expected {steps}"


def unchanged():
    t = T(30, 21, True, voucher=100, name="Ana", applied="yes", price=5)
    before = dict(t)
    first, second = quoted(t), quoted(t)
    return differs(t, before, "the ticket after a quote") or differs((first, second), (320, 320), "two quotes for the same ticket")


def callers():
    from till import button_text
    from website import family_price
    child = T(9, group=12)
    return (differs(button_text(T(2)), "free", "the button for a toddler") or differs(button_text(T(30, 21, True)), "4.20", "the button")
            or differs(family_price([child, child, T(40, group=12)]), expected(child)[0] * 2 + expected(T(40, group=12))[0], "the family price"))


check("the evening discount comes before the member discount", rows(T(30, 20, True), T(9, 22, True)))
check("half cents are rounded as before", rows(T(30, 12, True), T(9, 12, True), T(9, 12, group=10), T(30, 12, group=10), T(30, 20, group=10)))
check("a member in a group gets one discount", rows(T(30, 12, True, group=20), T(30, 12, False, group=20)))
check("vouchers: larger than the price, zero, and for toddlers", rows(T(30, voucher=1000), T(30, voucher=0), T(2, voucher=100), T(30, voucher=5)))
check("1,920 tickets: price and explanation", every_combination)
check("a ticket is not changed by a quote", unchanged)
check("till and website", callers)
finish()
''',
    solution={"prices.py": '''
def explain(ticket):
    """The steps that lead to the price, as (step, price after it). See README.txt."""
    age = ticket["age"]
    price = 650 if age >= 16 else 350
    steps = [("base", price)]

    def step(name, new_price):
        nonlocal price
        if new_price != price:
            price = new_price
            steps.append((name, price))

    if age < 4:
        step("toddler", 0)
        return steps
    # The evening discount comes first, so members get 15 % off the lower price.
    if ticket["hour"] >= 20:
        step("late", price - 150)
    if ticket["member"]:
        step("member", round(price * 0.85))
    elif ticket.get("group", 0) >= 10:
        step("group", round(price * 0.75))
    step("voucher", max(price - ticket.get("voucher", 0), 0))
    step("rounding", price // 10 * 10)
    return steps


def quote(ticket):
    """The price of one ticket in cents."""
    return explain(ticket)[-1][1]
'''},
    wrong=[
        ("applies the member discount first, as the order in rules.py suggests", {"prices.py": '''
def explain(ticket):
    price = 650 if ticket["age"] >= 16 else 350
    steps = [("base", price)]
    if ticket["age"] < 4:
        return steps + [("toddler", 0)]
    if ticket["member"]:
        price = round(price * 0.85)
        steps.append(("member", price))
    if ticket["hour"] >= 20:
        price -= 150
        steps.append(("late", price))
    if not ticket["member"] and ticket.get("group", 0) >= 10:
        price = round(price * 0.75)
        steps.append(("group", price))
    if ticket.get("voucher"):
        price = max(0, price - ticket["voucher"])
        steps.append(("voucher", price))
    if price % 10:
        price -= price % 10
        steps.append(("rounding", price))
    return steps


def quote(ticket):
    return explain(ticket)[-1][1]
'''}),
        ("keeps calling the engine and adds an explanation on top", {"prices.py": '''
from rules import pool


def quote(ticket):
    return pool.run(ticket)["price"]


def explain(ticket):
    context = pool.run(ticket)
    return [(name, context["price"]) for name in context["applied"]]
'''}),
        ("gives members in a group both discounts", {"prices.py": '''
def explain(ticket):
    price = 650 if ticket["age"] >= 16 else 350
    steps = [("base", price)]
    if ticket["age"] < 4:
        return steps + [("toddler", 0)]
    for name, active, new in (
        ("late", ticket["hour"] >= 20, lambda p: p - 150),
        ("member", ticket["member"], lambda p: round(p * 0.85)),
        ("group", ticket.get("group", 0) >= 10, lambda p: round(p * 0.75)),
        ("voucher", ticket.get("voucher"), lambda p: max(0, p - ticket["voucher"])),
        ("rounding", price, lambda p: p // 10 * 10),
    ):
        if active and new(price) != price:
            price = new(price)
            steps.append((name, price))
    return steps


def quote(ticket):
    return explain(ticket)[-1][1]
'''}),
    ],
    hints=[
        "Before you write anything, save today's prices: run the old `quote` for all combinations of a few ages, hours, groups and vouchers and keep the result.",
        "List the rules in the order in which they really run. Print the names in `pool.rules` instead of trusting the order in the file. Two rules share the priority 50.",
        "Look for behaviour that the engine adds without being asked: it rounds after each rule, it ignores a KeyError, and it stops for toddlers.",
        "Once the order is known, the price is seven plain steps from top to bottom. Try to write them as one function without classes.",
        "`explain` already contains everything `quote` needs: the last price in the list.",
    ],
    notes="""
    The best answer is one function of about 25 lines. The feature that finance wanted, a list of steps, is easy there and hard in the engine. That is a concrete argument against the layer, better than calling it overengineered.

    Three things hide in the engine. Equal priorities run in *reverse* order of registration, because `insert` places a new rule before the ones with the same number. Rounding happens after every rule and goes to the even neighbour. A missing detail skips a rule through a swallowed KeyError.

    A learner may copy a smaller engine into `prices.py`. The checks pass, but the ticket's reason, being able to answer a cashier, is not served. Ask them to explain 4.20 from their code within a minute. Data-driven tables of rules are a fair middle way once a second price list exists.
    """,
    dims=["design", "correctness", "testing", "communication"],
    questions=[
        ("p1", "Both `member` and `late` have priority 50. Which one runs first?", "late",
         "`rule` inserts a new rule before existing rules with the same priority. `late` is added after `member`, so it ends up in front.", ["member", "late", "It changes from run to run"]),
        ("p2", "A child of 12 comes with a group of 10 at noon. The price after the group step is 262. What does the ticket cost?", "260",
         "350 · 0.75 = 262.5, rounded to the even neighbour 262, then cut to 10-cent steps.", ["260", "262", "263", "270"]),
    ],
    change_request="The pool opens a sauna with its own price list: three steps, none of them shared. Do you want the engine back? Say what would have to be true for your answer to change.",
    recovery="`engine.py` and `rules.py` are still in the folder. Use them to compare as long as you like. Only `prices.py` must not import them in the end.",
)

# ------------------------------------------------------------ X06 C++ camera
_VENDOR = r'''
// Delivered by the camera maker. Do not change.
// At most 2 cameras can be open at the same time.
#pragma once
#include <map>

namespace vendor {

struct Fake { int width, height; bool read_fails; };
inline std::map<int, Fake> cameras;   // filled by the tests
inline int open_now = 0;
inline int closed_twice = 0;
inline std::map<int, int> handles;    // handle -> camera
inline int next_handle = 100;

// Returns a handle, or -1 if there is no such camera, or -2 if two are open already.
inline int cam_open(int camera) {
    if (!cameras.count(camera)) return -1;
    if (open_now == 2) return -2;
    ++open_now;
    handles[++next_handle] = camera;
    return next_handle;
}

inline void cam_close(int handle) {
    if (!handles.erase(handle)) { ++closed_twice; return; }
    --open_now;
}

inline void cam_size(int handle, int* width, int* height) {
    const Fake& c = cameras.at(handles.at(handle));
    *width = c.width;
    *height = c.height;
}

// Writes width * height bytes, one per pixel. Returns false if the picture was lost.
inline bool cam_read(int handle, unsigned char* out) {
    const Fake& c = cameras.at(handles.at(handle));
    if (c.read_fails) { if (c.width > 0) out[0] = 255; return false; }
    for (int i = 0; i < c.width * c.height; ++i) out[i] = static_cast<unsigned char>(i % 251);
    return true;
}

}  // namespace vendor
'''
_FRAMES = r'''
#pragma once
#include <string>
#include "vendor.h"

inline std::string last_error = "";

// Takes one picture. Returns width * height bytes that the caller must delete[],
// or nullptr. width and height may be nullptr if the caller does not need them.
// After a failure *width and *height are 0 and last_error says why.
// After a success last_error is empty.
inline unsigned char* grab_frame(int camera, int* width, int* height) {
    int w = 0, h = 0;
    if (width) *width = 0;
    if (height) *height = 0;
    int handle = vendor::cam_open(camera);
    if (handle == -1) { last_error = "no such camera"; return nullptr; }
    if (handle == -2) { last_error = "camera busy"; return nullptr; }
    vendor::cam_size(handle, &w, &h);
    if (w <= 0 || h <= 0) { last_error = "camera reports no picture"; return nullptr; }
    unsigned char* pixels = new unsigned char[w * h];
    if (!vendor::cam_read(handle, pixels)) { last_error = "picture lost"; return nullptr; }
    vendor::cam_close(handle);
    if (width) *width = w;
    if (height) *height = h;
    last_error = "";
    return pixels;
}
'''
_FRAMES_OK = r'''
#pragma once
#include <algorithm>
#include <cstddef>
#include <string>
#include <variant>
#include <vector>
#include "vendor.h"

enum class GrabError { no_such_camera, busy, no_picture, picture_lost };

struct Frame {
    int width;
    int height;
    std::vector<unsigned char> pixels;
};

// Holds one open camera and closes it when it goes out of scope.
class OpenCamera {
public:
    explicit OpenCamera(int camera) : handle_(vendor::cam_open(camera)) {}
    ~OpenCamera() { if (handle_ >= 0) vendor::cam_close(handle_); }
    OpenCamera(const OpenCamera&) = delete;
    OpenCamera& operator=(const OpenCamera&) = delete;
    int handle() const { return handle_; }

private:
    int handle_;
};

inline std::variant<Frame, GrabError> grab(int camera) {
    OpenCamera device(camera);
    if (device.handle() == -1) return GrabError::no_such_camera;
    if (device.handle() < 0) return GrabError::busy;
    Frame frame{0, 0, {}};
    vendor::cam_size(device.handle(), &frame.width, &frame.height);
    if (frame.width <= 0 || frame.height <= 0) return GrabError::no_picture;
    frame.pixels.resize(static_cast<std::size_t>(frame.width) * static_cast<std::size_t>(frame.height));
    if (!vendor::cam_read(device.handle(), frame.pixels.data())) return GrabError::picture_lost;
    return frame;
}

inline const char* text(GrabError error) {
    switch (error) {
        case GrabError::no_such_camera: return "no such camera";
        case GrabError::busy: return "camera busy";
        case GrabError::no_picture: return "camera reports no picture";
        case GrabError::picture_lost: return "picture lost";
    }
    return "unknown error";
}

inline std::string last_error = "";

// Old interface for viewer.h and counter.h. The caller must delete[] the result.
inline unsigned char* grab_frame(int camera, int* width, int* height) {
    if (width) *width = 0;
    if (height) *height = 0;
    auto result = grab(camera);
    if (auto* error = std::get_if<GrabError>(&result)) {
        last_error = text(*error);
        return nullptr;
    }
    const Frame& frame = std::get<Frame>(result);
    auto* copy = new unsigned char[frame.pixels.size()];
    std::copy(frame.pixels.begin(), frame.pixels.end(), copy);
    if (width) *width = frame.width;
    if (height) *height = frame.height;
    last_error = "";
    return copy;
}
'''
_X06_HARNESS = r'''
import os
import shutil
import subprocess
import tempfile

HEAD = r"""
#include <cstdio>
#include <cstdlib>
#include <new>
static long live = 0;
void* operator new(std::size_t n) { ++live; void* p = std::malloc(n ? n : 1); if (!p) std::abort(); return p; }
void* operator new[](std::size_t n) { ++live; void* p = std::malloc(n ? n : 1); if (!p) std::abort(); return p; }
void operator delete(void* p) noexcept { if (p) { --live; std::free(p); } }
void operator delete[](void* p) noexcept { if (p) { --live; std::free(p); } }
void operator delete(void* p, std::size_t) noexcept { if (p) { --live; std::free(p); } }
void operator delete[](void* p, std::size_t) noexcept { if (p) { --live; std::free(p); } }
#include "viewer.h"
#include "counter.h"
#include "frames.h"
#include <type_traits>
#include <utility>
static void say(const char* name, bool ok, const std::string& why) {
    std::printf("%s|%d|%s\n", name, ok ? 1 : 0, why.c_str());
}
static void reset() {
    vendor::cameras = {{1, {4, 3, false}}, {2, {4, 3, true}}, {3, {0, 0, false}}, {4, {1, 1, false}}, {5, {-2, 5, false}}, {6, {300, 200, false}}};
    vendor::handles.clear();
    vendor::open_now = vendor::closed_twice = 0;
}
#define N(x) std::to_string(x)
"""


def run_cpp(body, names):
    """Compile and run one program; it prints name|ok|why for each check."""
    folder = tempfile.mkdtemp(prefix="labcpp")
    try:
        with open(os.path.join(folder, "main.cpp"), "w") as f:
            f.write(HEAD + body)
        built = subprocess.run(["/usr/bin/clang++", "-std=c++20", "-O1", "-I", os.getcwd(), "main.cpp", "-o", "main"],
                               cwd=folder, capture_output=True, text=True)
        if built.returncode:
            errors = [x.split("/")[-1] for x in built.stderr.splitlines() if "error:" in x]
            for name in names:
                check(name, lambda: "the program does not compile: " + "; ".join(errors[:2] or [built.stderr[:200]]))
            return
        ran = subprocess.run([os.path.join(folder, "main")], capture_output=True, text=True, timeout=10)
        seen = {}
        for row in ran.stdout.splitlines():
            if row.count("|") >= 2:
                name, ok, why = row.split("|", 2)
                seen[name] = None if ok == "1" else why
        for name in names:
            check(name, lambda: seen.get(name, f"the program stopped before this check (exit status {ran.returncode})"))
    finally:
        shutil.rmtree(folder, ignore_errors=True)
'''

lab(
    id="E03-X06", slot="transfer", title="The camera that is busy until somebody restarts it", family="e03-cpp-camera-migration",
    skill="compatible-api-change", minutes=90,
    objective="Wrap a C-style interface in C++ types that own what they hold and name every failure, while old callers compile and behave exactly as before.",
    ticket="""
    A greenhouse takes pictures of its plants through `frames.h`. After two lost pictures every camera reports “camera busy” until the program is restarted, so the gardeners restart it each morning. `grab_frame` returns a raw pointer. Three of the last five bugs were a missing `delete[]` or a forgotten check for `nullptr`.

    New code should call `grab(camera)`, described in `README.txt`. It returns either a picture that cleans up after itself or a named error. `viewer.h` and `counter.h` are used on machines you cannot update this year. They must compile unchanged and get the same results from `grab_frame`, including the texts in `last_error`.

    Edit only `frames.h`. `vendor.h` comes from the maker of the cameras. The checks compile with `/usr/bin/clang++ -std=c++20`.
    """,
    files={
        "README.txt": """
In frames.h, for new code:

  enum class GrabError { no_such_camera, busy, no_picture, picture_lost };

  struct Frame {
      int width;
      int height;
      std::vector<unsigned char> pixels;   // width * height values, row by row
  };

  std::variant<Frame, GrabError> grab(int camera);

After every call, successful or not, the camera is closed again.
grab does not touch last_error. A camera that reports a width or height of 0
or less gives no_picture.

For old code, unchanged: grab_frame and last_error, as described in the
comment above grab_frame today.
""",
        "vendor.h": _VENDOR,
        "frames.h": _FRAMES,
        "viewer.h": r'''
// Old caller, installed on the wall displays. Do not change.
#pragma once
#include <string>
#include "frames.h"

inline std::string view(int camera) {
    int w = -1, h = -1;
    unsigned char* p = grab_frame(camera, &w, &h);
    if (p == nullptr)
        return "error: " + last_error + " (" + std::to_string(w) + "x" + std::to_string(h) + ")";
    p[0] = 7;   // the display marks the first pixel in its own copy
    std::string text = std::to_string(w) + "x" + std::to_string(h) + " last=" + std::to_string(p[w * h - 1]);
    delete[] p;
    return text;
}
''',
        "counter.h": r'''
// Old caller, counts bright pixels in the first row. Do not change.
#pragma once
#include "frames.h"

inline int bright_in_first_row(int camera, int limit) {
    int w = 0;
    unsigned char* p = grab_frame(camera, &w, nullptr);
    int count = 0;
    for (int x = 0; p && x < w; ++x) count += p[x] >= limit;
    delete[] p;
    return p ? count : -1;
}
''',
        "try.cpp": r'''
// clang++ -std=c++20 try.cpp -o try && ./try
#include <iostream>
#include "viewer.h"

int main() {
    vendor::cameras = {{1, {4, 3, false}}, {2, {4, 3, true}}};
    for (int camera : {1, 2, 2, 1})
        std::cout << "camera " << camera << ": " << view(camera) << "\n";
}
''',
    },
    editable=["frames.h"], timeout=60, tools=("clang++ (C++20)", "python3 standard library"),
    visible=CHECK + _X06_HARNESS + r'''
run_cpp(r"""
int main() {
    reset();
    std::string a = view(1), b = view(2), c = view(2), d = view(1);
    say("the camera works again after two lost pictures", d == "4x3 last=11", "the display shows: " + d);
    {
        auto r = grab(1);
        auto* f = std::get_if<Frame>(&r);
        say("grab returns a picture", f && f->width == 4 && f->height == 3 && f->pixels.size() == 12 && f->pixels[5] == 5, "camera 1 should give 4 x 3 pixels");
    }
    auto e = grab(9);
    say("grab names the error", std::holds_alternative<GrabError>(e) && std::get<GrabError>(e) == GrabError::no_such_camera, "camera 9 does not exist");
}
""", ["the camera works again after two lost pictures", "grab returns a picture", "grab names the error"])
finish()
''',
    heldout=CHECK + _X06_HARNESS + r'''
run_cpp(r"""
static bool gives(int camera, GrabError want) {
    auto r = grab(camera);
    return std::holds_alternative<GrabError>(r) && std::get<GrabError>(r) == want;
}

int main() {
    reset();
    say("each failure has its name", gives(9, GrabError::no_such_camera) && gives(2, GrabError::picture_lost) && gives(3, GrabError::no_picture)
        && gives(5, GrabError::no_picture), "cameras 9, 2, 3 and 5 should give no_such_camera, picture_lost, no_picture, no_picture");
    say("every call closes the camera once", vendor::open_now == 0 && vendor::closed_twice == 0,
        N(vendor::open_now) + " cameras still open, " + N(vendor::closed_twice) + " closed twice");

    reset();
    int h1 = vendor::cam_open(1), h2 = vendor::cam_open(4);
    bool busy = gives(1, GrabError::busy);
    say("busy when two cameras are open elsewhere", busy && vendor::open_now == 2 && vendor::closed_twice == 0,
        "expected GrabError::busy and no closing of the other two cameras");
    vendor::cam_close(h1); vendor::cam_close(h2);

    reset();
    std::string shown = view(1) + " / " + view(9) + " / " + view(3) + " / " + view(2) + " / " + view(4);
    std::string want = "4x3 last=11 / error: no such camera (0x0) / error: camera reports no picture (0x0) / error: picture lost (0x0) / 1x1 last=7";
    say("the wall display shows the same as before", shown == want, "it shows: " + shown);

    reset();
    say("the counter still works without a height", bright_in_first_row(1, 2) == 2 && bright_in_first_row(2, 2) == -1,
        "expected 2 bright pixels and -1");

    view(2);
    bool set = last_error == "picture lost";
    { auto r = grab(1); auto s = grab(9); }
    bool kept = last_error == "picture lost";
    view(1);
    say("last_error belongs to the old interface", set && kept && last_error.empty(),
        "grab must leave last_error alone, and a successful grab_frame must clear it");

    reset();
    for (int camera : {1, 2, 3, 4, 5, 6, 9}) { view(camera); auto r = grab(camera); }
    view(2); view(1);
    long before = live;
    for (int i = 0; i < 50; ++i) for (int camera : {1, 2, 3, 4, 5, 6, 9}) { view(camera); bright_in_first_row(camera, 3); auto r = grab(camera); }
    view(2); view(1);
    say("no memory is lost in 1,050 calls", live == before, N(live - before) + " blocks were never freed");

    reset();
    {
        auto r = grab(6);
        auto* f = std::get_if<Frame>(&r);
        bool ok = f != nullptr;
        if (ok) {
            Frame copy = *f;
            copy.pixels[0] = 99;
            Frame moved = std::move(copy);
            ok = f->pixels[0] == 0 && moved.pixels[0] == 99 && moved.pixels.size() == 60000 && moved.pixels[59999] == 59999 % 251;
        }
        auto again = grab(6);
        say("pictures are independent values", ok && vendor::open_now == 0, "changing a copy must not change the first picture, and no camera stays open while a picture is kept");
    }
}
""", ["each failure has its name", "every call closes the camera once", "busy when two cameras are open elsewhere",
      "the wall display shows the same as before", "the counter still works without a height", "last_error belongs to the old interface",
      "no memory is lost in 1,050 calls", "pictures are independent values"])
finish()
''',
    solution={"frames.h": _FRAMES_OK},
    wrong=[
        ("closes the camera on every path but forgets the buffer of a lost picture", {"frames.h": _FRAMES.replace(
            'last_error = "camera reports no picture"; return', 'vendor::cam_close(handle); last_error = "camera reports no picture"; return').replace(
            'last_error = "picture lost"; return', 'vendor::cam_close(handle); last_error = "picture lost"; return').replace(
            '#include <string>', '#include <string>\n#include <variant>\n#include <vector>') + r'''
enum class GrabError { no_such_camera, busy, no_picture, picture_lost };
struct Frame { int width; int height; std::vector<unsigned char> pixels; };

inline std::variant<Frame, GrabError> grab(int camera) {
    int w = 0, h = 0;
    std::string saved = last_error;
    unsigned char* p = grab_frame(camera, &w, &h);
    std::string why = last_error;
    last_error = saved;
    if (!p) {
        if (why == "no such camera") return GrabError::no_such_camera;
        if (why == "camera busy") return GrabError::busy;
        if (why == "picture lost") return GrabError::picture_lost;
        return GrabError::no_picture;
    }
    Frame f{w, h, std::vector<unsigned char>(p, p + w * h)};
    delete[] p;
    return f;
}
'''}),
        ("the destructor closes a camera even if opening it failed", {"frames.h": _FRAMES_OK.replace(
            "if (handle_ >= 0) vendor::cam_close(handle_);", "vendor::cam_close(handle_);")}),
        ("the adapter forgets to clear the sizes and the error text", {"frames.h": _FRAMES_OK.replace(
            "    if (width) *width = 0;\n    if (height) *height = 0;\n", "").replace('    last_error = "";\n    return copy;', "    return copy;")}),
    ],
    hints=[
        "Compile and run `try.cpp`. Then list every `return` in `grab_frame` and write next to each: is the camera closed, is the memory freed?",
        "Build the new function first and turn `grab_frame` into an adapter that calls it. Then every leak has to be repaired only once.",
        "A small class that opens in its constructor and closes in its destructor covers all returns. What must its destructor do if opening failed? What happens if somebody copies it?",
        "Let a `std::vector` own the pixels. `resize` gives you the space, and `data()` is what the maker's function wants to write to.",
        "Old callers will `delete[]` the pointer. So the adapter must hand out memory made with `new[]`, not the inside of a vector.",
        "Read the comment above `grab_frame` again. It promises things about width, height and `last_error` in both cases, and either pointer may be null.",
    ],
    notes="""
    The leak has two parts: the open camera and the pixel buffer of a lost picture. Closing the camera by hand at each return repairs what the gardeners see and leaves the memory leak. With an owning class and a vector, both disappear without a single explicit release in `grab`.

    The adapter costs one copy per picture. That is a fair price for old callers. `std::expected` from C++23 reads better than `variant` if the compiler has it. Some learners turn `last_error` into part of `grab`. That keeps the hidden global that made the old interface fragile.

    Ask for the comparison: in Rust, `Result<Frame, GrabError>` with `#[must_use]` warns if nobody looks at it, and `Drop` closes the camera. In Python, a `with` block and an exception per error give the same behaviour, but nothing reminds the caller.
    """,
    dims=["design", "reliability", "correctness"],
    questions=[("p1", "Run `try.cpp` in your head: cameras 1, 2, 2, 1, and camera 2 always loses the picture. What does the last line say today?", "camera 1: error: camera busy (0x0)",
                "Each lost picture leaves one camera open. After two of them the limit of 2 is reached.",
                ["camera 1: 4x3 last=11", "camera 1: error: picture lost (0x0)", "camera 1: error: camera busy (0x0)", "The program crashes"])],
    change_request="A new kind of camera delivers 3 bytes per pixel. Which part of your new interface has to change, and how do the wall displays stay as they are?",
    recovery="Restore `frames.h`. Add the new types and `grab` first without touching `grab_frame`, compile, and only then turn the old function into an adapter.",
    failure_injection="The fake cameras lose pictures, report impossible sizes, do not exist or are held by somebody else. Memory is counted by replacing operator new and delete.",
)

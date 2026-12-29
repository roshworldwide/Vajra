from authoring import lab
from strands.e01_kit import CHECK

# ---------------------------------------------------------------- X04 parking
PARKING = '''
def minutes(clock):
    hours, mins = clock.split(":")
    return int(hours) * 60 + int(mins)


def receipt(arrive, leave, lost=False):
    """The text the machine prints. Times look like 09:05."""
    stay = minutes(leave) - minutes(arrive)
    if stay <= 0:
        stay += 24 * 60
    if stay <= 15:
        cents = 0
    else:
        started_hours = (stay + 59) // 60
        cents = min(200 * started_hours, 1200)
    if lost:
        cents = 1500
    return "\\n".join([
        "Welcome to Mill Street",
        f"Time: {stay // 60} h {stay % 60} min",
        f"Pay: {cents // 100}.{cents % 100:02d}",
        "Drive safely",
    ])
'''

_X04_HELD = CHECK + r'''
GOOD = open("parking.py").read()


def swap(old, new):
    assert GOOD.count(old) == 1, old
    return GOOD.replace(old, new)


def build(source):
    space = {}
    exec(compile(source, "parking.py", "exec"), space)
    return space["receipt"]


REWORDED = swap('"Welcome to Mill Street"', '"Mill Street Parking, level 2"').replace('"Drive safely"', '"See you soon", "Printed by machine 4"')
BROKEN = [
    ("the first 15 minutes", swap("stay <= 15", "stay < 15")),
    ("where the free time ends", swap("stay <= 15", "stay <= 20")),
    ("every started hour counts", swap("(stay + 59) // 60", "max(1, stay // 60)")),
    ("a full hour is one hour, not two", swap("(stay + 59) // 60", "stay // 60 + 1")),
    ("the free minutes are not taken off a longer stay", swap("(stay + 59) // 60", "(stay - 15 + 59) // 60")),
    ("the most a day can cost", swap("min(200 * started_hours, 1200)", "200 * started_hours")),
    ("staying past midnight", swap("stay += 24 * 60", "stay = 0")),
    ("a lost ticket", swap("cents = 1500", "cents = 1200")),
    ("a lost ticket after a short stay", swap("if lost:", "if lost and stay > 15:")),
]


def examples():
    import acceptance
    return acceptance.EXAMPLES


def first_failure(receipt):
    for name, given, seen in examples():
        try:
            text = receipt(*given)
        except Exception as e:
            return f"“{name}” crashed: {type(e).__name__}"
        for line in seen:
            if line not in text.split("\n"):
                return f"“{name}” did not show the line {line!r}"
    return None


def small_enough():
    n = len(examples())
    if n > 14:
        return f"{n} examples. Nobody at the desk will read that many; stay at 14 or fewer"


def catches(rule, source):
    def run():
        if first_failure(build(GOOD)) is None and first_failure(build(source)) is None:
            return "a machine that gets this wrong still passes all your examples"
        return first_failure(build(GOOD))
    return run


check("your examples fit on one page", small_enough)
check("the correct machine passes", lambda: first_failure(build(GOOD)))
check("a machine with a new greeting passes too", lambda: first_failure(build(REWORDED)))
for rule, source in BROKEN:
    check("rule guarded: " + rule, catches(rule, source))
finish()
'''

lab(
    id="E01-X04", slot="testdesign", title="Agree on the parking receipt", family="e01-parking-acceptance",
    skill="acceptance-tests", minutes=40,
    objective="Choose a small set of user-visible examples that a correct machine passes, whatever its greeting, and that every machine with a broken rule fails.",
    ticket="""
    Mill Street car park is replacing its ticket machines. Two suppliers will deliver their own program, and the owner will never see the code. The owner wants one page of examples: arrival time, leaving time, and the lines a driver must see. A machine is accepted if it passes them all.

    The rules are in `rules.txt`. `parking.py` is a machine that is known to be correct. Fill in `EXAMPLES` in `acceptance.py`, at most 14 of them. After you submit, your page is tried on a second correct machine and on nine machines that each break one rule.
    """,
    files={
        "rules.txt": """
1. The first 15 minutes are free. Minute 16 is not.
2. After that you pay 2.00 for every started hour of the whole stay.
3. A stay costs at most 12.00.
4. A leaving time that is not later than the arrival time means the next day.
5. A lost ticket costs 15.00, however short the stay was.

The receipt always has a line such as "Time: 1 h 5 min" and a line such as
"Pay: 4.00". The greeting and any other lines are up to the supplier.
""",
        "parking.py": PARKING,
        "acceptance.py": '''
# Each example: (a name, what goes in, the lines the driver must see).
# What goes in is (arrive, leave) or (arrive, leave, True) for a lost ticket.
EXAMPLES = [
    ("half an hour in the morning", ("09:00", "09:30"), ["Time: 0 h 30 min", "Pay: 2.00"]),
]
''',
        "show.py": '''
"""Prints one receipt, for example: python3 show.py 09:00 10:01"""
import sys
from parking import receipt

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(receipt("09:00", "10:01"))
    else:
        print(receipt(sys.argv[1], sys.argv[2], "lost" in sys.argv[3:]))
''',
    },
    editable=["acceptance.py"],
    visible=CHECK + r'''
def well_formed():
    from acceptance import EXAMPLES
    if len(EXAMPLES) < 5:
        return f"only {len(EXAMPLES)} examples so far, and there are five rules"
    names = [e[0] for e in EXAMPLES]
    if len(set(names)) != len(names):
        return "two examples have the same name"
    for name, given, seen in EXAMPLES:
        if len(given) not in (2, 3) or not seen or isinstance(seen, str):
            return f"“{name}” needs (arrive, leave) or (arrive, leave, True), and a list of lines"


def machine_passes():
    from acceptance import EXAMPLES
    from parking import receipt
    for name, given, seen in EXAMPLES:
        shown = receipt(*given).split("\n")
        for line in seen:
            if line not in shown:
                return f"“{name}”: the machine shows {shown}, and {line!r} is not there"


check("the page is filled in", well_formed)
check("the known correct machine passes", machine_passes)
finish()
''',
    heldout=_X04_HELD,
    solution={"acceptance.py": '''
EXAMPLES = [
    ("exactly 15 minutes is free", ("09:00", "09:15"), ["Time: 0 h 15 min", "Pay: 0.00"]),
    ("minute 16 is paid", ("09:00", "09:16"), ["Pay: 2.00"]),
    ("one full hour is one hour", ("09:00", "10:00"), ["Time: 1 h 0 min", "Pay: 2.00"]),
    ("one minute into the second hour", ("09:00", "10:01"), ["Pay: 4.00"]),
    ("six hours reach the limit", ("08:00", "14:00"), ["Pay: 12.00"]),
    ("a whole day stays at the limit", ("08:00", "20:30"), ["Time: 12 h 30 min", "Pay: 12.00"]),
    ("past midnight", ("23:30", "00:20"), ["Time: 0 h 50 min", "Pay: 2.00"]),
    ("same time on the next day", ("10:00", "10:00"), ["Time: 24 h 0 min", "Pay: 12.00"]),
    ("lost ticket after a long stay", ("08:00", "12:00", True), ["Pay: 15.00"]),
    ("lost ticket after five minutes", ("08:00", "08:05", True), ["Pay: 15.00"]),
]
'''},
    wrong=[
        ("ordinary examples only, none at an edge", {"acceptance.py": '''
EXAMPLES = [
    ("short stop", ("09:00", "09:10"), ["Pay: 0.00"]),
    ("half an hour", ("09:00", "09:30"), ["Pay: 2.00"]),
    ("a morning", ("09:00", "11:30"), ["Pay: 6.00"]),
    ("all day", ("08:00", "18:00"), ["Pay: 12.00"]),
    ("overnight", ("22:00", "07:00"), ["Pay: 12.00"]),
    ("lost", ("09:00", "12:00", True), ["Pay: 15.00"]),
]
'''}),
        ("good edges, but the greeting is part of the examples", {"acceptance.py": '''
EXAMPLES = [
    ("free", ("09:00", "09:15"), ["Welcome to Mill Street", "Pay: 0.00"]),
    ("minute 16", ("09:00", "09:16"), ["Pay: 2.00"]),
    ("one hour", ("09:00", "10:00"), ["Pay: 2.00", "Drive safely"]),
    ("61 minutes", ("09:00", "10:01"), ["Pay: 4.00"]),
    ("limit", ("08:00", "20:30"), ["Pay: 12.00"]),
    ("midnight", ("23:30", "00:20"), ["Pay: 2.00"]),
    ("lost", ("08:00", "12:00", True), ["Pay: 15.00"]),
    ("lost, short", ("08:00", "08:05", True), ["Pay: 15.00"]),
]
'''}),
    ],
    hints=[
        "Go through the rules one at a time. For each one, think of a machine that gets only that rule wrong. Which times would show it?",
        "“Free for 15 minutes” has two sides. One example at 15 and one at 16 pin it down. One at 10 and one at 30 leave room for many wrong machines.",
        "A machine might take the free 15 minutes off a longer stay. Look for a stay whose price changes if it is 15 minutes shorter: 61 minutes becomes 46.",
        "Rule 5 says “however short”. An example with a long stay does not test those words.",
        "List only lines the owner cares about. The rules say which two lines are fixed and which are up to the supplier.",
        "Useful stays: 15, 16, 60 and 61 minutes, more than 6 hours, across midnight, and a lost ticket twice.",
    ],
    notes="""
    Nine broken machines, and a page of 8 to 10 examples catches all of them. The edges do the work: 15 against 16, 60 against 61. An example with 150 minutes proves almost nothing about either edge.

    The second correct machine punishes examples that copy the whole receipt. The owner allowed any greeting, so an example with the greeting rejects a supplier who did nothing wrong.

    Other valid pages: 75 minutes instead of 61 also catches the machine that subtracts the free time (75 − 15 = 60, one hour), but it does not separate 60 from 61. Ask the learner which machine each example is there for. An example without an answer can go.
    """,
    dims=["testing", "requirements", "communication"],
    questions=[("p1", "A machine subtracts the free 15 minutes from every longer stay before it counts hours. For which stay does the driver pay too little?", "61 minutes",
                "61 − 15 = 46 minutes is one started hour, so it asks 2.00 where 4.00 is right. For 50 minutes both ways give one hour.",
                ["15 minutes", "50 minutes", "61 minutes", "24 hours"])],
    change_request="The owner adds: “Between 20:00 and 06:00 the first hour is free.” Write the questions you must ask before you can add a single example.",
    recovery="Start again from the single example in the file. Add one example at a time and run the visible check after each.",
)

# ---------------------------------------------------------------- X05 policy analysis
MODEL = '''
"""Data that policy.py reads and returns. Do not change this file."""
from dataclasses import dataclass, field


class PolicyError(Exception):
    """The text is not a valid policy. `line` counts from 1."""

    def __init__(self, line, reason):
        super().__init__(f"line {line}: {reason}")
        self.line = line


@dataclass
class Report:
    # (first rule, second rule, a request both apply to), in file order
    conflicts: list = field(default_factory=list)
    # a request that no rule applies to, or None if every request is covered
    gap: object = None
    # names of rules that can never apply, in file order
    impossible: list = field(default_factory=list)
'''

_X05_REF = r'''
def ref_parse(text):
    fields, rules = {}, []
    for raw in text.splitlines():
        s = raw.split("#")[0].strip()
        if s.startswith("field"):
            name, spec = s[5:].split(":")
            spec = spec.strip()
            if ".." in spec:
                a, b = spec.split("..")
                fields[name.strip()] = (int(a), int(b))
            else:
                fields[name.strip()] = spec.split()
        elif s:
            head, body = s[4:].split(":")
            conds, out = body.split("->")
            cs = []
            for c in conds.split():
                for op in ("!=", "<=", ">=", "=", "<", ">"):
                    if op in c:
                        f, v = c.split(op)
                        cs.append((f, op, v))
                        break
            rules.append((head.strip(), cs, out.strip()))
    return fields, rules


def applies(rule, request):
    for f, op, v in rule[1]:
        x = request[f]
        if isinstance(x, int):
            v = int(v)
        ok = {"=": x == v, "!=": x != v}.get(op)
        if ok is None:
            ok = {"<": x < v, "<=": x <= v, ">": x > v, ">=": x >= v}[op]
        if not ok:
            return False
    return True


def legal(fields, request):
    if not isinstance(request, dict) or set(request) != set(fields):
        return False
    for f, dom in fields.items():
        x = request[f]
        if isinstance(dom, tuple):
            if isinstance(x, bool) or not isinstance(x, int) or not dom[0] <= x <= dom[1]:
                return False
        elif x not in dom:
            return False
    return True


def judge(text, conflicts, has_gap, impossible):
    """Compare a report with known facts. Any legal witness is accepted."""
    from policy import analyse
    fields, rules = ref_parse(text)
    by_name = {r[0]: r for r in rules}
    rep = analyse(text)
    got = [(a, b) for a, b, _ in rep.conflicts]
    if got != conflicts:
        return f"conflicting pairs are {got}, expected {conflicts}"
    for a, b, w in rep.conflicts:
        if not legal(fields, w):
            return f"the request {w} for {a} and {b} is not a complete legal request"
        if not (applies(by_name[a], w) and applies(by_name[b], w)):
            return f"{a} and {b} do not both apply to {w}"
    if list(rep.impossible) != impossible:
        return f"impossible rules are {rep.impossible}, expected {impossible}"
    if not has_gap and rep.gap is not None:
        return f"reported the gap {rep.gap}, but every request is covered"
    if has_gap:
        if rep.gap is None:
            return "every request is reported as covered, but some are not"
        if not legal(fields, rep.gap):
            return f"the gap {rep.gap} is not a complete legal request"
        hit = [r[0] for r in rules if applies(r, rep.gap)]
        if hit:
            return f"the gap {rep.gap} is covered by {hit}"
'''

lab(
    id="E01-X05", slot="unassisted", title="Find the holes in the door policy", family="e01-policy-analyser",
    skill="rule-conflicts", minutes=75,
    objective="Write an analyser that reads a rule file and returns proof of every conflict, one uncovered request, and the rules that can never apply, even when number ranges are huge.",
    ticket="""
    A research building decides at each door whether a badge is let in. The rules come from four departments, and guards keep finding visitors for whom two rules disagree. The building manager wants a tool that reads the rule file **before** it goes live and names a concrete visitor for every problem. “Rules R2 and R3 may overlap” is not enough. “A guest of 17 at 22 o'clock” is.

    `README.txt` describes the file format and the report. `cli.py` prints the report for people. Write `analyse(text)` in `policy.py`. Badge numbers go up to 1,000,000,000, so trying every value will not finish. There are at most 5 fields and 25 rules, and all conditions together contain at most 60 numbers.
    """,
    files={
        "README.txt": """
A policy file has one item per line. Text after # is a comment.
Blank lines are ignored.

  field role: staff guest student     a choice field with its possible values
  field age: 0..120                   a number field, both ends included
  rule R1: role=staff -> allow        a name, conditions, an outcome
  rule R2: role=guest hour>=20 -> deny
  rule R3: -> ask                     no conditions: applies to everybody

A rule applies when all its conditions hold. Conditions are separated by
spaces and contain none. Number fields know = != < <= > >=. Choice fields
know = and != only. Fields are declared before the rules that use them.

A request gives every field a value: {"role": "guest", "age": 17}.
Numbers are Python ints, choices are strings.

analyse(text) returns model.Report:
  conflicts   each pair of rules with different outcomes for which some
              request makes both apply, with one such request. Pairs follow
              the order of the file: (R1,R2), (R1,R3), (R2,R3).
  gap         one request to which no rule applies, or None.
  impossible  rules to which no request at all applies.

If the text is wrong, raise model.PolicyError with the line number:
an unknown field in a rule, a value that a choice field does not have,
< <= > >= on a choice field, a number that cannot be read, a rule or field
name used twice, or a line that is neither a field nor a rule.
""",
        "model.py": MODEL,
        "policy.py": '''
from model import PolicyError, Report


def analyse(text):
    """Return a Report for the policy in `text`. See README.txt."""
    raise NotImplementedError("the analysis described in README.txt")
''',
        "door.policy": """
# Main entrance
field role: staff guest student
field age: 0..120
field hour: 0..23

rule R1: role=staff -> allow
rule R2: role=guest age<18 -> deny
rule R3: hour>=22 -> deny
rule R4: role=student hour<22 -> allow
rule R5: age>=18 role=guest hour<20 -> allow
""",
        "cli.py": '''
import sys
from policy import analyse


def show(request):
    return ", ".join(f"{k} {v}" for k, v in request.items())


def main(path):
    with open(path) as f:
        report = analyse(f.read())
    for a, b, who in report.conflicts:
        print(f"{a} and {b} disagree about: {show(who)}")
    if report.gap is not None:
        print(f"no rule for: {show(report.gap)}")
    for name in report.impossible:
        print(f"{name} can never apply")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "door.policy")
''',
    },
    editable=["policy.py"],
    visible=CHECK + _X05_REF + r'''
def door():
    return judge(open("door.policy").read(), [("R1", "R3")], True, [])


def tiny():
    text = """
field ok: yes no
rule A: ok=yes -> allow
rule B: ok=no -> deny
rule C: ok=yes ok=no -> deny
"""
    return judge(text, [], False, ["C"])


def bad_line():
    from policy import analyse
    from model import PolicyError
    try:
        analyse("field ok: yes no\nrule A: okay=yes -> allow\n")
    except PolicyError as e:
        return differs(e.line, 2, "the line number")
    return "an unknown field was accepted"


check("the main entrance: one conflict and one gap", door)
check("full cover, and a rule that contradicts itself", tiny)
check("an unknown field is reported with its line", bad_line)
finish()
''',
    heldout=CHECK + _X05_REF + r'''
def huge():
    text = """
field badge: 1..1000000000
field level: 0..1000000000
rule LOW: badge<=499999999 -> allow
rule HIGH: badge>500000000 -> allow
rule TOP: level>=1000000000 badge=77 -> deny
"""
    return judge(text, [("LOW", "TOP")], True, [])


def not_equal():
    text = """
field n: 0..5
rule A: n!=0 n!=1 n!=2 n!=4 n!=5 -> allow   # only 3 is left
rule B: n=3 -> deny
rule C: n!=3 -> ask
rule D: n>3 n<4 -> deny
"""
    return judge(text, [("A", "B")], False, ["D"])


def one_value_left():
    text = """
field role: a b c
field n: 1..1000000
rule X: role!=b n!=1000000 -> ok
rule Y: role=b role!=b -> no
rule Z: role=b -> no
rule W: role=a -> ok
rule V: role=c n=1000000 -> ok
"""
    bad = judge(text, [], False, ["Y"])
    if bad:
        return bad
    return judge(text.replace("rule V: role=c n=1000000 -> ok", ""), [], True, ["Y"])


def ends_and_negatives():
    text = """
field t: -40..40
rule COLD: t<-40 -> deny
rule HOT: t>=40 -> deny
rule MILD: t<=39 -> allow
rule ANY: -> allow
"""
    return judge(text, [("HOT", "ANY")], False, ["COLD"])


def same_outcome_is_fine():
    text = "field n: 0..9\nrule A: n<7 -> ok\nrule B: n>2 -> ok\nrule C: n=5 -> no\n"
    return judge(text, [("A", "C"), ("B", "C")], False, [])


def no_rules():
    return judge("field n: 0..9\nfield role: x y\n", [], True, [])


def errors():
    from policy import analyse
    from model import PolicyError
    head = "# policy\nfield role: staff guest\nfield n: 0..9\n"
    cases = [
        ("an unknown value of a choice field", head + "rule A: role=boss -> ok\n", 4),
        ("< on a choice field", head + "\nrule A: role<staff -> ok\n", 5),
        ("a number that cannot be read", head + "rule A: n>=ten -> ok\n", 4),
        ("a rule name used twice", head + "rule A: n=1 -> ok\nrule A: n=2 -> ok\n", 5),
        ("a field name used twice", head + "field n: 0..3\n", 4),
        ("a line that is neither", head + "rule A: n=1 -> ok\nallow everybody\n", 5),
        ("a condition without a comparison", head + "rule A: n -> ok\n", 4),
        ("a rule without an outcome", head + "rule A: n=1\n", 4),
    ]
    for what, text, line in cases:
        try:
            got = analyse(text)
        except PolicyError as e:
            if e.line != line:
                return f"{what}: reported line {e.line}, expected {line}"
        except Exception as e:
            return f"{what}: raised {type(e).__name__} instead of PolicyError"
        else:
            return f"{what}: accepted without an error"


def random_small():
    import itertools
    import random
    rng = random.Random(41)
    for _ in range(250):
        fields = {"r": ["u", "v", "w"][:rng.randint(1, 3)], "x": (0, rng.randint(0, 6)), "y": (-2, rng.randint(-2, 3))}
        lines = ["field r: " + " ".join(fields["r"]), "field x: 0..%d" % fields["x"][1], "field y: -2..%d" % fields["y"][1]]
        for k in range(rng.randint(1, 6)):
            conds = []
            for _ in range(rng.randint(0, 3)):
                f = rng.choice("rxy")
                if f == "r":
                    conds.append("r" + rng.choice(["=", "!="]) + rng.choice(fields["r"]))
                else:
                    conds.append(f + rng.choice(["=", "!=", "<", "<=", ">", ">="]) + str(rng.randint(-3, 7)))
            lines.append("rule K%d: %s -> %s" % (k, " ".join(conds), rng.choice(["yes", "no"])))
        text = "\n".join(lines) + "\n"
        _, rules = ref_parse(text)
        every = [dict(zip("rxy", c)) for c in itertools.product(
            fields["r"], range(0, fields["x"][1] + 1), range(-2, fields["y"][1] + 1))]
        on = {r[0]: [i for i, q in enumerate(every) if applies(r, q)] for r in rules}
        conflicts = [(a[0], b[0]) for a, b in itertools.combinations(rules, 2) if a[2] != b[2] and set(on[a[0]]) & set(on[b[0]])]
        covered = set().union(*on.values())
        bad = judge(text, conflicts, len(covered) < len(every), [r[0] for r in rules if not on[r[0]]])
        if bad:
            return bad + " for the policy: " + " / ".join(lines)


def largest_allowed():
    lines = ["field role: a b c d", "field p: 0..1000000000", "field q: 0..1000000000", "field s: 0..1000000000"]
    for k in range(19):
        lines.append(f"rule N{k}: p>={k * 1000} p<{(k + 1) * 1000} q!={k} -> ok")
    lines += ["rule REST: p>=19000 -> ok", "rule Q: q<20 -> ok"]
    return judge("\n".join(lines), [], False, [])


check("badge numbers up to a billion, one value uncovered", huge)
check("!= leaves a single value", not_equal)
check("a gap that is one value wide", one_value_left)
check("the ends of a range and negative numbers", ends_and_negatives)
check("rules that agree are not a conflict", same_outcome_is_fine)
check("a policy without rules covers nobody", no_rules)
check("mistakes in the file are reported with the right line", errors)
check("250 small policies agree with trying every request", random_small)
check("the largest file the ticket allows", largest_allowed)
finish()
''',
    solution={"policy.py": '''
import itertools
import re

from model import PolicyError, Report

CONDITION = re.compile(r"^(\\w+)(!=|<=|>=|=|<|>)(\\S+)$")


def parse(text):
    fields, rules, names = {}, [], set()
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.split("#")[0].strip()
        if not line:
            continue
        m = re.match(r"^field\\s+(\\w+)\\s*:\\s*(.+)$", line)
        if m:
            name, spec = m.groups()
            if name in fields:
                raise PolicyError(number, f"field {name} is declared twice")
            span = re.match(r"^(-?\\d+)\\s*\\.\\.\\s*(-?\\d+)$", spec)
            fields[name] = (int(span[1]), int(span[2])) if span else spec.split()
            continue
        m = re.match(r"^rule\\s+(\\w+)\\s*:(.*)->\\s*(\\S+)$", line)
        if not m:
            raise PolicyError(number, "expected a field or a rule")
        name, body, outcome = m.groups()
        if name in names:
            raise PolicyError(number, f"rule {name} is declared twice")
        names.add(name)
        rules.append((name, [condition(c, fields, number) for c in body.split()], outcome))
    return fields, rules


def condition(text, fields, number):
    m = CONDITION.match(text)
    if not m:
        raise PolicyError(number, f"cannot read the condition {text}")
    name, op, value = m.groups()
    if name not in fields:
        raise PolicyError(number, f"unknown field {name}")
    if isinstance(fields[name], tuple):
        try:
            return name, op, int(value)
        except ValueError:
            raise PolicyError(number, f"{value} is not a number") from None
    if op not in ("=", "!="):
        raise PolicyError(number, f"{op} needs a number field")
    if value not in fields[name]:
        raise PolicyError(number, f"{name} has no value {value}")
    return name, op, value


def holds(op, x, v):
    return (x == v if op == "=" else x != v if op == "!=" else x < v if op == "<"
            else x <= v if op == "<=" else x > v if op == ">" else x >= v)


def analyse(text):
    fields, rules = parse(text)
    # Between two neighbouring numbers of the file no condition changes, so the
    # first value of each such stretch stands for all of it.
    samples = {}
    for name, domain in fields.items():
        if isinstance(domain, tuple):
            low, high = domain
            points = {low}
            for _, conditions, _ in rules:
                for f, _, v in conditions:
                    if f == name:
                        points.update(p for p in (v, v + 1) if low <= p <= high)
            samples[name] = sorted(points)
        else:
            samples[name] = list(domain)

    # For each field and sample value: the set of rules still possible, as bits.
    allowed = {}
    for name, values in samples.items():
        allowed[name] = {}
        for x in values:
            bits = 0
            for i, (_, conditions, _) in enumerate(rules):
                if all(holds(op, x, v) for f, op, v in conditions if f == name):
                    bits |= 1 << i
            allowed[name][x] = bits

    def witness(need):
        """A request to which every rule in `need` applies. Fields are independent."""
        request = {}
        for name, values in samples.items():
            for x in values:
                if allowed[name][x] & need == need:
                    request[name] = x
                    break
            else:
                return None
        return request

    report = Report()
    report.impossible = [r[0] for i, r in enumerate(rules) if witness(1 << i) is None]
    for i, j in itertools.combinations(range(len(rules)), 2):
        if rules[i][2] != rules[j][2]:
            request = witness(1 << i | 1 << j)
            if request is not None:
                report.conflicts.append((rules[i][0], rules[j][0], request))
    report.gap = find_gap(samples, allowed, (1 << len(rules)) - 1)
    return report


def find_gap(samples, allowed, every_rule):
    """Choose one value per field so that no rule survives, or return None."""
    names = list(samples)
    # Values that leave the same rules alive are interchangeable: keep one of each.
    options = [list({allowed[n][x]: x for x in reversed(samples[n])}.items()) for n in names]
    dead_ends = set()

    def search(k, alive):
        if alive == 0:
            return {n: samples[n][0] for n in names[k:]}
        if k == len(names) or (k, alive) in dead_ends:
            return None
        for bits, x in options[k]:
            found = search(k + 1, alive & bits)
            if found is not None:
                found[names[k]] = x
                return found
        dead_ends.add((k, alive))
        return None

    found = search(0, every_rule)
    return None if found is None else {n: found[n] for n in names}
'''},
    wrong=[
        ("tests only the numbers in the file and their upper neighbours, forgetting the start of the range", {"policy.py": '''
import itertools
import re
from model import PolicyError, Report


def analyse(text):
    fields, rules, seen = {}, [], set()
    for no, raw in enumerate(text.splitlines(), 1):
        s = raw.split("#")[0].strip()
        if not s:
            continue
        if s.startswith("field "):
            name, spec = [p.strip() for p in s[6:].split(":")]
            if name in fields:
                raise PolicyError(no, "twice")
            fields[name] = tuple(map(int, spec.split(".."))) if ".." in spec else spec.split()
        elif s.startswith("rule ") and "->" in s and ":" in s:
            name, rest = s[5:].split(":", 1)
            conds, out = rest.split("->")
            if name in seen:
                raise PolicyError(no, "twice")
            seen.add(name)
            cs = []
            for c in conds.split():
                m = re.match(r"(\\w+)(!=|<=|>=|=|<|>)(\\S+)$", c)
                if not m or m[1] not in fields:
                    raise PolicyError(no, "bad condition")
                f, op, v = m.groups()
                if isinstance(fields[f], tuple):
                    try:
                        v = int(v)
                    except ValueError:
                        raise PolicyError(no, "bad number")
                elif op not in ("=", "!=") or v not in fields[f]:
                    raise PolicyError(no, "bad choice")
                cs.append((f, op, v))
            rules.append((name, cs, out.strip()))
        else:
            raise PolicyError(no, "bad line")
    ops = {"=": lambda a, b: a == b, "!=": lambda a, b: a != b, "<": lambda a, b: a < b,
           "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b}
    pts = {}
    for f, d in fields.items():
        if isinstance(d, tuple):
            vals = {v + k for _, cs, _ in rules for g, _, v in cs if g == f for k in (0, 1)}
            pts[f] = sorted(v for v in vals if d[0] <= v <= d[1]) or [d[1]]
        else:
            pts[f] = d
    rep, on, pairs = Report(), {r[0]: False for r in rules}, {}
    for combo in itertools.product(*pts.values()):
        q = dict(zip(pts, combo))
        hit = [r for r in rules if all(ops[o](q[f], v) for f, o, v in r[1])]
        if not hit and rep.gap is None:
            rep.gap = q
        for r in hit:
            on[r[0]] = True
        for a, b in itertools.combinations(hit, 2):
            if a[2] != b[2]:
                pairs.setdefault((a[0], b[0]), q)
    order = [r[0] for r in rules]
    rep.conflicts = [(a, b, pairs[a, b]) for a, b in itertools.combinations(order, 2) if (a, b) in pairs]
    rep.impossible = [n for n in order if not on[n]]
    return rep
'''}),
        ("tries every number up to a cut-off, which works only for small ranges", {"policy.py": '''
import itertools
import re
from model import PolicyError, Report


def analyse(text):
    fields, rules = {}, []
    for no, raw in enumerate(text.splitlines(), 1):
        s = raw.split("#")[0].strip()
        if s.startswith("field "):
            name, spec = [p.strip() for p in s[6:].split(":")]
            if ".." in spec:
                a, b = map(int, spec.split(".."))
                fields[name] = range(a, min(b, a + 30) + 1)
            else:
                fields[name] = spec.split()
        elif s:
            name, conds, out = re.match(r"rule (\\w+):(.*)->(.*)", s).groups()
            cs = []
            for c in conds.split():
                f, op, v = re.match(r"(\\w+)(!=|<=|>=|=|<|>)(\\S+)$", c).groups()
                if f not in fields:
                    raise PolicyError(no, "unknown field")
                cs.append((f, op, int(v) if isinstance(fields[f], range) else v))
            rules.append((name, cs, out.strip()))
    ops = {"=": lambda a, b: a == b, "!=": lambda a, b: a != b, "<": lambda a, b: a < b,
           "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b}
    rep, used, pairs = Report(), set(), {}
    for combo in itertools.product(*fields.values()):
        q = dict(zip(fields, combo))
        hit = [r for r in rules if all(ops[o](q[f], v) for f, o, v in r[1])]
        used |= {r[0] for r in hit}
        if not hit and rep.gap is None:
            rep.gap = q
        for a, b in itertools.combinations(hit, 2):
            if a[2] != b[2]:
                pairs.setdefault((a[0], b[0]), q)
    order = [r[0] for r in rules]
    rep.conflicts = [(a, b, pairs[a, b]) for a, b in itertools.combinations(order, 2) if (a, b) in pairs]
    rep.impossible = [n for n in order if n not in used]
    return rep
'''}),
    ],
    hints=[
        "Split the work: read the text into fields and rules, then decide which requests are worth looking at, then answer the three questions.",
        "Take `field n: 0..9` with the rules `n<7` and `n>2`. Write down for each n which rules apply. How often does that list change?",
        "A number condition with value v can change its answer only between v − 1 and v, or between v and v + 1. So a few values represent the whole range. Do not forget the lowest value of the field.",
        "For one pair of rules, each field can be decided alone: is there a value that satisfies all conditions on this field from both rules? If every field has one, you have your request.",
        "A gap is harder, because one field cannot decide it. Trying all combinations of representative values is correct. If there are many, remember which rules are still possible after each field, and never explore the same situation twice.",
        "For errors, carry the line number along while you parse, and raise as soon as something does not fit. Count comments and blank lines too.",
    ],
    notes="""
    The central idea is that a finite set of representative values is enough. For each number v in the file, v and v + 1 start new stretches, and so does the lowest value of the field. Everything inside one stretch behaves alike.

    Conflicts and impossible rules decompose by field, because each rule is a plain conjunction. The gap does not decompose, since the rules together form an OR of ANDs. This is a real difference in difficulty: covering all requests is a hard problem in general, and the limits in the ticket keep it small. With 60 numbers the product over 4 fields can still reach several hundred thousand combinations times 22 rules, so merging equal values or remembering visited states matters.

    Valid alternatives: subtract boxes one rule at a time, or sweep over one field and recurse. Look for a clear separation of parsing and analysis, and for witnesses that contain every field, including fields no rule mentions.
    """,
    dims=["requirements", "correctness", "design", "performance"],
    questions=[("p1", "In `door.policy`, who has no rule at all?", "An adult guest at 21 o'clock",
                "R5 stops at hour 19 and R3 starts at 22. A guest of 18 or more at 20 or 21 o'clock matches nothing.",
                ["A student at 23 o'clock", "A guest of 17 at 21 o'clock", "An adult guest at 21 o'clock", "A staff member at 23 o'clock"])],
    change_request="The manager wants the *smallest* witness: compare the fields in file order, smallest number or first choice first. Which of your three answers already gives it, and what must change for the gap?",
    recovery="Keep the parser and the analysis in separate functions. If the analysis gets confused, test it on `door.policy` with the three number fields cut down to 0..3 and compare with trying every request.",
)

# ---------------------------------------------------------------- X06 subscription pause
RUNNER = '''
"""Reads acceptance.txt and compares each example with billing.charge_days.

An example looks like this. Days are whole numbers, day 0 is the start.

    example: a name in plain words
    pause 10
    resume 15
    until 70
    charged 0 35 65

Any number of pause and resume lines, in the order they happen.
"""


def read_examples(text):
    examples = []
    for number, raw in enumerate(text.splitlines(), 1):
        words = raw.split()
        if not words or words[0].startswith("#"):
            continue
        if words[0] == "example:":
            examples.append({"name": " ".join(words[1:]), "events": [], "until": None, "charged": None})
        elif not examples:
            raise ValueError(f"line {number}: start with an example: line")
        elif words[0] in ("pause", "resume"):
            examples[-1]["events"].append((words[0], int(words[1])))
        elif words[0] == "until":
            examples[-1]["until"] = int(words[1])
        elif words[0] == "charged":
            examples[-1]["charged"] = [int(w) for w in words[1:]]
        else:
            raise ValueError(f"line {number}: cannot read {raw!r}")
    for e in examples:
        if e["until"] is None or e["charged"] is None:
            raise ValueError(f"example {e['name']!r} needs an until line and a charged line")
    return examples


def first_mismatch(examples, charge_days):
    for e in examples:
        got = list(charge_days(list(e["events"]), e["until"]))
        if got != e["charged"]:
            return f"{e['name']}: charged on days {got}, the example says {e['charged']}"
    return None


if __name__ == "__main__":
    from billing import charge_days
    with open("acceptance.txt") as f:
        found = read_examples(f.read())
    print(first_mismatch(found, charge_days) or f"{len(found)} examples pass")
'''

_X06_REF = r'''
def model(events, until, least=3, most=60, stop_charge=False, restart=False, skip=False, exclusive=False, free_resume=False):
    """Walks day by day. Independent of any closed formula."""
    todo = list(events)
    paused_at = None
    end = None
    clock = 0
    due = 0
    charged = []
    days = range(0, until + (0 if exclusive else 1))
    for day in days:
        if paused_at is not None and day == end:
            paused_at = None
        while todo and todo[0][1] == day:
            kind, _ = todo.pop(0)
            if kind == "pause":
                if paused_at is None:
                    paused_at, end = day, day + most
                    asked = False
                elif restart:
                    end = day + most
            elif paused_at is not None and not asked:
                asked = True
                end = max(day, paused_at + least)
                if end == day:
                    paused_at = None
        running = paused_at is None
        if skip:
            if day % 30 == 0 and running:
                charged.append(day)
            continue
        if clock == due and (running or not stop_charge):
            charged.append(day)
            due += 30
        if running:
            clock += 1
    return charged
'''

lab(
    id="E01-X06", slot="transfer", title="“Let people pause their coffee”", family="e01-subscription-pause",
    skill="acceptance-tests", minutes=80,
    objective="Take a one-line request and a messy answer thread, write the examples that pin every rule down, and deliver the behaviour those examples describe.",
    ticket="""
    A coffee roaster charges subscribers on day 0 and then every 30 days. The support team wrote one line: “Let people pause their coffee.” Customers who are away for a month currently cancel, and one in three never comes back.

    The first version of the feature was described in a call and nobody agreed afterwards what had been said. So this time you deliver two files. `acceptance.txt` holds the examples that finance will sign. `billing.py` does what they say. The answers you collected are in `answers.txt`, newest last.

    Every rule in the answers needs an example that would fail if somebody ignored that rule. Your examples will be tried on programs that each ignore one. `python3 runner.py` compares your two files.
    """,
    files={
        "answers.txt": """
[Support, Monday]    If they pause, we skip the charges that fall into the
                     pause. The dates stay as they were.
[Finance, Tuesday]   Please ignore Monday. If somebody pauses on day 10 for
                     5 days, they have used 10 days of 30. After the pause
                     they get the other 20. So the next charge moves from day
                     30 to day 35, and everything after it moves too.
[Finance, Tuesday]   The day they pause is already a paused day. The day they
                     resume is a normal day again.
[Finance, Wednesday] A charge that is due on the very day they pause still
                     happens. Then the pause starts.
[Legal, Thursday]    A pause ends by itself after 60 paused days. We may not
                     hold a contract open longer than that.
[Warehouse, Friday]  We pack three days ahead. If they resume sooner, the
                     pause still lasts 3 days in total.
[Support, Friday]    People tap the button twice. A pause while paused, or a
                     resume while running, does nothing. That includes a
                     second tap while a short pause runs out its 3 days.
[Support, Friday]    They may pause as often as they like.

The report for finance lists all charge days up to and including the day
they ask for.
""",
        "billing.py": '''
PERIOD = 30


def charge_days(events, until):
    """The days on which a subscriber is charged, from day 0 up to `until`.

    events is a list such as [("pause", 10), ("resume", 15)], sorted by day.
    """
    return list(range(0, until + 1, PERIOD))
''',
        "runner.py": RUNNER,
        "acceptance.txt": """
# Examples for finance to sign.

example: nobody pauses
until 65
charged 0 30 60
""",
        "statement.py": '''
from billing import charge_days


def statement(name, events, until, price_cents):
    """The yearly statement a customer receives."""
    days = charge_days(events, until)
    total = price_cents * len(days)
    lines = [f"{name}: {len(days)} deliveries"]
    lines += [f"  day {d}: {price_cents // 100}.{price_cents % 100:02d}" for d in days]
    lines.append(f"  total: {total // 100}.{total % 100:02d}")
    return "\\n".join(lines)
''',
    },
    editable=["billing.py", "acceptance.txt"],
    visible=CHECK + r'''
def examples():
    from runner import read_examples
    with open("acceptance.txt") as f:
        return read_examples(f.read())


def enough():
    n = len(examples())
    if n < 6:
        return f"{n} examples, but the answers contain more rules than that"


def together():
    from billing import charge_days
    from runner import first_mismatch
    return first_mismatch(examples(), charge_days)


def tuesday():
    from billing import charge_days
    return differs(list(charge_days([("pause", 10), ("resume", 15)], 70)), [0, 35, 65], "the charge days for finance's own example")


check("there are examples to sign", enough)
check("billing.py does what your examples say", together)
check("finance's example from Tuesday", tuesday)
finish()
''',
    heldout=CHECK + _X06_REF + r'''
def bill(events, until):
    from billing import charge_days
    return list(charge_days(list(events), until))


def rows(*cases):
    def run():
        for events, until, want in cases:
            got = bill(events, until)
            if got != want:
                return f"events {events}, until day {until}: charged {got}, expected {want}"
    return run


def against_model():
    import random
    rng = random.Random(8)
    for _ in range(600):
        day, events = 0, []
        for _ in range(rng.randint(0, 7)):
            day += rng.choice([1, 1, 2, 3, 4, 10, 29, 30, 31, 59, 60, 61])
            events.append((rng.choice(["pause", "pause", "resume"]), day))
        until = rng.randint(0, 260)
        want = model(events, until)
        got = bill(events, until)
        if got != want:
            return f"events {events}, until day {until}: charged {got}, expected {want}"


def caller():
    from statement import statement
    got = statement("Ada", [("pause", 10), ("resume", 20)], 45, 1250)
    return differs(got, "Ada: 2 deliveries\n  day 0: 12.50\n  day 40: 12.50\n  total: 25.00", "the statement")


def examples():
    from runner import read_examples
    with open("acceptance.txt") as f:
        return read_examples(f.read())


def mismatch(**rule):
    from runner import first_mismatch
    return first_mismatch(examples(), lambda events, until: model(events, until, **rule))


def guards(**rule):
    def run():
        bad = mismatch()
        if bad:
            return "your examples contradict the answers. " + bad
        if mismatch(**rule) is None:
            return "a program that ignores this rule passes all your examples"
    return run


check("a pause on a charge day, then the clock stops", rows(([("pause", 30), ("resume", 40)], 80, [0, 30, 70]), ([("pause", 0), ("resume", 5)], 40, [0, 35])))
check("a forgotten pause ends after 60 days", rows(([("pause", 10)], 130, [0, 90, 120]), ([("pause", 10), ("resume", 80)], 95, [0, 90])))
check("a pause of one day lasts three", rows(([("pause", 10), ("resume", 11)], 70, [0, 33, 63]), ([("pause", 10), ("resume", 13)], 40, [0, 33])))
check("double taps change nothing", rows(([("pause", 10), ("pause", 20), ("resume", 25)], 50, [0, 45]), ([("resume", 5)], 40, [0, 30]),
                                        ([("pause", 10), ("resume", 11), ("pause", 12)], 40, [0, 33])))
check("several pauses add up", rows(([("pause", 5), ("resume", 10), ("pause", 20), ("resume", 30)], 80, [0, 45, 75])))
check("a pause that is still running at the end of the report", rows(([("pause", 29)], 31, [0]), ([("pause", 30)], 30, [0, 30])))
check("600 random subscribers match a day-by-day walk", against_model)
check("the customer statement uses the new days", caller)
check("your examples agree with the answers", lambda: mismatch())
check("example for: the clock stops instead of skipping charges", guards(skip=True))
check("example for: a charge due on the day of the pause happens", guards(stop_charge=True))
check("example for: a pause ends after 60 days", guards(most=10 ** 6))
check("example for: a pause lasts at least 3 days", guards(least=0))
check("example for: a second tap does not restart the 60 days", guards(restart=True))
check("example for: the last day of the report counts", guards(exclusive=True))
finish()
''',
    solution={
        "billing.py": '''
PERIOD = 30
SHORTEST_PAUSE = 3
LONGEST_PAUSE = 60


def pauses(events):
    """Turn button presses into pauses [first paused day, first normal day)."""
    found = []
    resumed = True
    for kind, day in events:
        running = not found or day >= found[-1][1]
        if kind == "pause" and running:
            found.append([day, day + LONGEST_PAUSE])
            resumed = False
        elif kind == "resume" and not running and not resumed:
            found[-1][1] = max(day, found[-1][0] + SHORTEST_PAUSE)
            resumed = True
    return found


def charge_days(events, until):
    """The days on which a subscriber is charged, from day 0 up to `until`.

    events is a list such as [("pause", 10), ("resume", 15)], sorted by day.
    A charge date moves by the full length of every pause that starts before it.
    """
    waiting = pauses(events)
    charged = []
    day = 0
    while True:
        while waiting and waiting[0][0] < day:
            first, end = waiting.pop(0)
            day += end - first
        if day > until:
            return charged
        charged.append(day)
        day += PERIOD
''',
        "acceptance.txt": """
# Examples for finance to sign. Day 0 is the first day of the subscription.

example: nobody pauses, and the last day of the report counts
until 60
charged 0 30 60

example: five days away move every later charge by five days
pause 10
resume 15
until 70
charged 0 35 65

example: a charge due on the day of the pause still happens
pause 30
resume 40
until 75
charged 0 30 70

example: a forgotten pause ends after 60 days
pause 10
until 125
charged 0 90 120

example: back after one day, but the pause lasts three
pause 10
resume 11
until 40
charged 0 33

example: tapping pause again does not start a new 60 days
pause 10
pause 40
until 100
charged 0 90

example: two pauses add up
pause 5
resume 10
pause 20
resume 30
until 80
charged 0 45 75
""",
    },
    wrong=[
        ("implements Monday's answer with a special case for Tuesday's example", {
            "billing.py": '''
def charge_days(events, until):
    paused = 0
    start = None
    for kind, day in events:
        if kind == "pause" and start is None:
            start = day
        elif kind == "resume" and start is not None:
            paused += day - start
            start = None
    days = [0]
    while days[-1] + 30 <= until:
        days.append(days[-1] + 30)
    return [0] + [d + paused for d in days[1:] if d + paused <= until]
''',
            "acceptance.txt": """
example: no pause
until 60
charged 0 30 60
example: five days
pause 10
resume 15
until 70
charged 0 35 65
example: ten days
pause 10
resume 20
until 70
charged 0 40 70
example: long
pause 10
resume 50
until 75
charged 0 70
example: twice
pause 5
resume 10
pause 20
resume 30
until 80
charged 0 45 75
example: short report
until 10
charged 0
"""}),
        ("correct program, but the examples only show ordinary pauses", {
            "billing.py": '''
def charge_days(events, until):
    spans, resumed = [], True
    for kind, day in events:
        running = not spans or day >= spans[-1][1]
        if kind == "pause" and running:
            spans.append([day, day + 60])
            resumed = False
        elif kind == "resume" and not running and not resumed:
            spans[-1][1] = max(day, spans[-1][0] + 3)
            resumed = True
    out, day = [], 0
    while True:
        while spans and spans[0][0] < day:
            a, b = spans.pop(0)
            day += b - a
        if day > until:
            return out
        out.append(day)
        day += 30
''',
            "acceptance.txt": """
example: no pause
until 65
charged 0 30 60
example: five days
pause 10
resume 15
until 70
charged 0 35 65
example: ten days
pause 10
resume 20
until 75
charged 0 40 70
example: forty days
pause 10
resume 50
until 75
charged 0 70
example: twice
pause 5
resume 10
pause 20
resume 30
until 80
charged 0 45 75
example: tiny report
until 10
charged 0
"""}),
    ],
    hints=[
        "Before you code, sort the answers into three piles: replaced, still in force, and still open. Is anything really open?",
        "Draw a line with days 0 to 40 for finance's example. Mark days 10 to 14 as paused. Count the normal days until the next charge.",
        "Two readings of a rule need one example that separates them. For “60 days”, an example with a pause of 20 days proves nothing.",
        "First turn button presses into clean pauses with a first day and an end day. Handle double taps, the 3-day minimum and the 60-day limit there and nowhere else.",
        "A charge date moves only because of pauses that start before it. A pause that starts on the charge day itself comes too late to move that charge.",
        "Useful examples: a pause on day 30, a pause with no resume and a report past day 90, a resume after 1 day, and a second pause tap on day 40 of a long pause.",
    ],
    notes="""
    The thread contains one contradiction that is resolved (Monday against Tuesday) and several rules that only matter at an edge. A learner who codes first tends to miss Wednesday's rule, because the ordinary examples never touch it.

    Separating “buttons to pauses” from “pauses to charge days” is the design idea. With clean intervals, the second half is six lines. The day-by-day walk in the check is another correct solution and easier to get right. It costs one step per day, which is fine for a yearly report.

    Judge `acceptance.txt` as a document. Would finance understand each name without seeing the code? Each example should have one reason to exist. The signature is worth nothing if an example only repeats another one.
    """,
    dims=["requirements", "correctness", "testing", "communication"],
    questions=[
        ("p1", "A subscriber pauses on day 30 and resumes on day 40. When are the first three charges?", "0, 30, 70",
         "The charge due on day 30 happens first. Then 10 paused days move the next one from 60 to 70.", ["0, 30, 60", "0, 30, 70", "0, 40, 70", "0, 40, 80"]),
        ("p2", "Which answer in the thread must not be implemented?", "Support, Monday", "Finance wrote “Please ignore Monday” and gave a rule that contradicts it.",
         ["Support, Monday", "Finance, Wednesday", "Legal, Thursday", "Support, Friday"]),
    ],
    change_request="Legal adds: at most 90 paused days in any one year. Write the two examples that would separate “the pause ends early” from “the button is refused”, and ask your question with them.",
    recovery="Keep your `acceptance.txt` and restore `billing.py`. Your examples then tell you exactly which rules still need code.",
)

"""E09 labs X01-X03: tests that cannot fail, an oracle by trying, a flaky pairing test."""
from authoring import lab
from strands.e05_harness import HARNESS

lab(
    id="E09-X01", slot="reading", title="Four green tests and a wrong water bill", family="e09-empty-tests-reading", skill="independent-oracle", minutes=22,
    objective="Say for each test where its expected value comes from, and predict which tests notice a given change.",
    ticket="""
    Kim used 50 cubic metres of water and got a bill of 150 euros. The price list says: the first 40 cubic metres of a quarter cost 2 euros each, and only the metres above 40 cost 3 euros each. Kim is right to complain, and so are 212 other households.

    The team is puzzled, because all four tests are green. Nobody has to repair anything today. Read the five files and find out what each test really compares. Work out the answers on paper first. Then you can run `python3 run_tests.py` and try a change yourself.
    """,
    files={
        "water_bill.py": r'''
"""Water bills for one quarter.

Price list: the first 40 cubic metres cost 2 euros each. Every further one costs 3 euros.
"""
LIMIT = 40


def bill(cubic_metres):
    if cubic_metres <= LIMIT:
        return cubic_metres * 2
    return cubic_metres * 3
''',
        "letters.py": r'''
"""The letter that a household receives."""
from water_bill import bill


def letter(name, cubic_metres):
    return f"{name}, please pay {bill(cubic_metres)} euros."
''',
        "approved.txt": r'''
Kim, please pay 150 euros.
''',
        "test_bills.py": r'''
"""All tests of the billing program."""
from unittest.mock import patch

from letters import letter
from water_bill import LIMIT, bill


def test_a_small_household():
    assert bill(10) == 20


def test_b_large_household():
    used = 50
    expected = used * 3 if used > LIMIT else used * 2
    assert bill(used) == expected


def test_c_letter():
    with patch("letters.bill", return_value=110):       # letters.py now uses a stand-in for bill
        assert letter("Kim", 50) == "Kim, please pay 110 euros."


def test_d_approved_letter():
    # approved.txt was written by the program itself and then accepted
    with open("approved.txt") as f:
        assert letter("Kim", 50) == f.read().strip()
''',
        "run_tests.py": r'''
"""Run every test and print its result."""
import test_bills

for name in sorted(dir(test_bills)):
    if name.startswith("test_"):
        try:
            getattr(test_bills, name)()
            print("pass", name)
        except AssertionError:
            print("FAIL", name)
''',
    },
    editable=["water_bill.py", "test_bills.py"], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "What should Kim pay for 50 cubic metres, by the price list and not by the program?", "110",
         "40 × 2 = 80 and 10 × 3 = 30. Only the metres above the limit cost 3 euros.", ["100", "110", "130", "150"]),
        ("q2", "Which is the smallest whole number of cubic metres for which `bill` returns a wrong amount?", "41",
         "Up to 40 the first branch is right. For 41 the program says 123, and the price list says 80 + 3 = 83.", ["1", "40", "41", "50"]),
        ("q3", "Somebody repairs `bill` and changes nothing else. Which tests turn red?", "b and d",
         "Test b repeats the wrong formula, and d compares with a letter that contains the wrong amount. Both protect the fault. A repair makes them fail.", ["none", "only d", "b and d", "a, b and d"]),
        ("q4", "Somebody breaks `bill` so that it always returns 20. Which tests stay green?", "a and c",
         "Test a happens to expect 20. Test c replaces `bill` with a stand-in, so it checks only the words of the letter.", ["none", "only a", "only c", "a and c"]),
        ("q5", "Which single new line would have found the fault on the first day?", "assert bill(41) == 83",
         "83 comes from the price list, worked out by hand. The other lines use an input that is right, or take the expected value from the program itself.",
         ["assert bill(40) == 80", "assert bill(41) == 41 * 3", "assert bill(41) == 83", "assert bill(50) == bill(50)"]),
        ("q6", "What does test c prove when it is green?", "The letter puts whatever bill returns into the right sentence",
         "The stand-in answers 110 for every call. That is a useful check of the sentence and says nothing about prices.",
         ["Kim gets the right bill", "The letter puts whatever bill returns into the right sentence", "bill(50) is 110"]),
    ],
    hints=[
        "For each test, underline the expected value. Then ask who produced it: a person with the price list, or the program?",
        "For q3, write down the new result of `bill(50)`. Then walk through the four tests with this number.",
        "`patch(\"letters.bill\", …)` swaps the function only inside letters.py and only while the `with` block runs.",
        "A test can be green for two reasons: the program is right, or the test cannot see the difference. For q4, look for the second reason.",
    ],
    notes="""
    Three kinds of empty test appear in one small file. Test b copies the formula. Test d approves the present output without reading it. Test c replaces the part that is wrong. Test a is a good test that is far away from the border.

    The important discovery is q3: a correct repair turns two tests red. A learner who trusts green tests would then undo the repair. Ask what must happen to b and d. Test b needs an expected value from the price list. The file of test d needs a person who reads the new letter before approving it.
    """,
    dims=["testing", "requirements"], prereqs=("E09-L01",),
)

lab(
    id="E09-X02", slot="implement", title="The machine that pays out too many tokens", family="e09-oracle-by-trying", skill="independent-oracle", minutes=30,
    objective="Write a slow, obviously right answer and use it to find the smallest input for which a fast function is wrong.",
    ticket="""
    A fair has a machine that pays winnings in tokens. The tokens are worth 1, 7 and 10 points. The rule says: pay with as few tokens as possible. The machine must be refilled twice a day, and the owner believes that it hands out too many tokens. The programmer has checked 1, 7, 10, 17 and 20 points by hand. All were right.

    Do not repair the machine today. Build the tool that finds the mistake. Write two functions in `oracle.py`. `fewest` finds the smallest number of tokens by trying, without looking at how the machine does it. `first_difference` compares a payout function with it and reports the smallest amount that is wrong. The tool will be used for other machines and other token values too, so it receives both as arguments.
    """,
    files={
        "machine.py": r'''
"""The payout of the token machine."""


def pay_out(amount, values):
    """Return the list of tokens to pay, or None if the amount cannot be paid."""
    tokens = []
    for value in sorted(values, reverse=True):
        while amount >= value:
            tokens.append(value)
            amount -= value
    return tokens if amount == 0 else None
''',
        "oracle.py": r'''
"""A slow and obviously right answer, and a search for the first mistake.

fewest(amount, values)
    The smallest number of tokens that add up to `amount`. Each value may be used many times.
    0 for the amount 0. None if no choice of tokens gives the amount.
    It may be slow. Amounts are at most 25. It must not use machine.py.

first_difference(pay_out, values, limit)
    Try the amounts 0, 1, 2, ... up to and including `limit`. Return the first amount for
    which pay_out(amount, values) is wrong, or None if there is none. An answer is right if
      - it is a list of tokens from `values` that add up to the amount, and no shorter list exists,
      - or it is None, and the amount cannot be paid at all.
    A payout function that raises an exception has given a wrong answer.
"""


def fewest(amount, values):
    raise NotImplementedError


def first_difference(pay_out, values, limit):
    raise NotImplementedError
''',
        "demo.py": r'''
"""Search for the smallest wrong payout of the real machine."""
from machine import pay_out
from oracle import fewest, first_difference

values = [1, 7, 10]
amount = first_difference(pay_out, values, 25)
print("first wrong amount:", amount)
if amount is not None:
    print("the machine pays", pay_out(amount, values), "and", fewest(amount, values), "tokens would be enough")
''',
    },
    editable=["oracle.py"],
    visible=HARNESS + r'''
oracle, machine = use("oracle"), use("machine")

@case("fewest finds small answers")
def _():
    for amount, want in ((0, 0), (7, 1), (9, 3), (17, 2), (20, 2)):
        got = oracle.fewest(amount, [1, 7, 10])
        if got != want:
            return f"fewest({amount}, [1, 7, 10]) should be {want}, got {got}"

@case("an amount that cannot be paid gives None")
def _():
    got = oracle.fewest(3, [2, 4])
    if got is not None:
        return f"3 cannot be made from 2 and 4, got {got}"

@case("the search finds a mistake of the real machine")
def _():
    got = oracle.first_difference(machine.pay_out, [1, 7, 10], 25)
    if got is None:
        return "no mistake found up to 25, but the owner is right: there is one"

done()
''',
    heldout=HARNESS + r'''
oracle, machine = use("oracle"), use("machine")

def table(limit, values):
    """The checker's own answer: grow the amounts step by step."""
    best = [0] + [None] * limit
    for amount in range(1, limit + 1):
        known = [best[amount - v] for v in values if v <= amount and best[amount - v] is not None]
        best[amount] = min(known) + 1 if known else None
    return best

def right(amount, values):
    if table(25, values)[amount] is None:
        return None
    tokens = []
    while amount:
        v = next(v for v in values if v <= amount and table(25, values)[amount - v] == table(25, values)[amount] - 1)
        tokens.append(v)
        amount -= v
    return tokens

SETS = [[1, 7, 10], [10, 1, 7], [3, 8], [4, 6, 9], [5], [6, 1, 9]]

@case("fewest is right for six sets of tokens")
def _():
    for values in SETS:
        want = table(25, values)
        for amount in range(26):
            got = oracle.fewest(amount, list(values))
            if got != want[amount]:
                return f"fewest({amount}, {values}) should be {want[amount]}, got {got}"

@case("the smallest wrong amount of the real machine is reported")
def _():
    for values in SETS:
        want = next((a for a in range(1, 26) if (len(machine.pay_out(a, values)) if machine.pay_out(a, values) else None) != table(25, values)[a]), None)
        got = oracle.first_difference(machine.pay_out, list(values), 25)
        if got != want:
            return f"tokens {values}: the first wrong amount is {want}, got {got}"

@case("a right machine is not accused")
def _():
    for values in SETS:
        got = oracle.first_difference(right, list(values), 25)
        if got is not None:
            return f"tokens {values}: amount {got} was reported, but {right(got, values)} is right"

def broken(at, answer):
    def pay_out(amount, values):
        if amount == at:
            if isinstance(answer, Exception):
                raise answer
            return answer
        return right(amount, values)
    return pay_out

@case("the limit itself is tried, and nothing beyond it")
def _():
    bad = broken(12, [12])
    got = oracle.first_difference(bad, [1, 7, 10], 12), oracle.first_difference(bad, [1, 7, 10], 11)
    if got != (12, None):
        return f"only 12 is wrong. With the limits 12 and 11 the search gave {got}"

for name, at, answer in (("the right number of tokens with a wrong sum", 14, [7, 1]), ("a token that does not exist", 9, [9]),
                         ("None for an amount that can be paid", 8, None), ("one token too many", 7, [1] * 7),
                         ("an exception", 10, IndexError("no token left")), ("nothing instead of an empty list for 0", 0, None)):
    @case("notices " + name)
    def _():
        got = oracle.first_difference(broken(at, answer), [1, 7, 10], 25)
        if got != at:
            return f"for {at} points the machine gave {answer!r}, but the search reported {got}"

@case("notices a payment for an amount that is impossible")
def _():
    got = oracle.first_difference(lambda a, v: [8] if a == 7 else right(a, v), [3, 8], 25)
    if got != 7:
        return f"7 cannot be paid with 3 and 8, the machine pays [8], the search reported {got}"

done()
''',
    solution={"oracle.py": r'''
"""A slow and obviously right answer, and a search for the first mistake."""


def fewest(amount, values):
    """Try every token as the last one, and keep the best result."""
    if amount == 0:
        return 0
    best = None
    for value in values:
        if value <= amount:
            rest = fewest(amount - value, values)
            if rest is not None and (best is None or rest + 1 < best):
                best = rest + 1
    return best


def is_right(answer, amount, values):
    need = fewest(amount, values)
    if answer is None or need is None:
        return answer is None and need is None
    return sum(answer) == amount and len(answer) == need and all(token in values for token in answer)


def first_difference(pay_out, values, limit):
    for amount in range(limit + 1):
        try:
            answer = pay_out(amount, values)
        except Exception:
            return amount
        if not is_right(answer, amount, values):
            return amount
    return None
'''},
    wrong=[
        ("The oracle takes the largest token first, exactly as the machine does. Both make the same mistake, so they agree and nothing is found for some sets of tokens.", {"oracle.py": r'''
def fewest(amount, values):
    count = 0
    for value in sorted(values, reverse=True):
        count += amount // value
        amount %= value
    return count if amount == 0 else None


def first_difference(pay_out, values, limit):
    for amount in range(limit + 1):
        try:
            answer = pay_out(amount, values)
        except Exception:
            return amount
        need = fewest(amount, values)
        if (None if answer is None else len(answer)) != need or (answer and sum(answer) != amount):
            return amount
    return None
'''}),
        ("The search compares only how many tokens are paid. A machine that pays the right number of tokens with a wrong total is called correct.", {"oracle.py": r'''
def fewest(amount, values):
    if amount == 0:
        return 0
    counts = [fewest(amount - v, values) for v in values if v <= amount]
    counts = [c for c in counts if c is not None]
    return min(counts) + 1 if counts else None


def first_difference(pay_out, values, limit):
    for amount in range(limit + 1):
        try:
            answer = pay_out(amount, values)
        except Exception:
            return amount
        if (None if answer is None else len(answer)) != fewest(amount, values):
            return amount
    return None
'''}),
    ],
    questions=[("p1", "The tokens are worth 1, 7 and 10. How many tokens does the machine pay for 14 points, and how many would be enough?", "5 and 2",
                "It takes 10 first and then four single points. Two tokens of 7 are enough.", ["2 and 2", "4 and 2", "5 and 2", "5 and 4"])],
    hints=[
        "Forget the machine for a moment. If you had to pay 14 points and could not think, what would you try?",
        "The last token in your hand is a 1, a 7 or a 10. What is left to pay in each of the three cases?",
        "`fewest(amount)` is one more than the best `fewest(amount - value)` over all values that fit. Amount 0 needs nothing.",
        "None is an answer too. Skip a choice whose rest cannot be paid. If no choice is left, return None.",
        "A right payout has three properties: the sum fits, every token exists, and the number is the smallest. Check all three, and put the call into `try`.",
    ],
    notes="""
    The learner writes a **brute force oracle**. Its strength is that it follows the definition and not the program. The recursion is slow, and that is fine for 25 points.

    The first wrong patch is the trap of this subject: an oracle with the same idea as the program has the same blind spot. For the tokens 1, 7, 10 both say 5 for 14 points.

    `first_difference` starts at 0 because the smallest failing input is the best bug report. Look for a check of the sum and of the token values. Many learners compare only the number. A table that grows from 0 upwards is an equally good solution and much faster.
    """,
    dims=["testing", "correctness"], prereqs=("E09-L01",),
    change_request="The owner asks for the *three* smallest wrong amounts, and for the machine to be repaired with your oracle as a safety net. What is the largest amount for which the slow oracle is still practical?",
)

PAIRS_OLD = r'''
def pair_up(names, earlier, rng=random):
    banned = {frozenset(pair) for pair in earlier}
    waiting = list(names)
    rng.shuffle(waiting)
    pairs = []
    while waiting:
        first = waiting.pop()
        free = [name for name in waiting if frozenset((first, name)) not in banned]
        partner = free[0] if free else waiting[0]
        waiting.remove(partner)
        pairs.append((first, partner))
    return pairs
'''

PAIRS_DOC = r'''
"""Learning pairs for the next week.

pair_up(names, earlier, rng)
    names     an even number of different names
    earlier   pairs (a, b) that have worked together already, in any order
    rng       the source of chance, a random.Random. The same start value gives the same pairs.
    Returns a list of pairs. Every name is in exactly one pair, and no earlier pair comes back.
    Different start values give different pairings where the rules allow it.
    Raises ValueError if the rules allow no pairing at all.
"""
import random

'''

PAIRS_SOL = PAIRS_DOC + r'''
def _complete(waiting, banned):
    """Pairs for everybody who waits, or None if that is impossible."""
    if not waiting:
        return []
    first, rest = waiting[0], waiting[1:]
    for partner in rest:
        if frozenset((first, partner)) not in banned:
            others = _complete([name for name in rest if name != partner], banned)
            if others is not None:
                return [(first, partner)] + others
    return None                     # every choice led to a dead end, so an earlier choice must change


def pair_up(names, earlier, rng=random):
    banned = {frozenset(pair) for pair in earlier}
    waiting = list(names)
    rng.shuffle(waiting)
    pairs = _complete(waiting, banned)
    if pairs is None:
        raise ValueError("no pairing without an earlier pair is possible")
    return pairs
'''

TEST_PAIRS = r'''
"""Tests for the pairing. Run: python3 test_pairs.py

run(pair_up) raises AssertionError if the function breaks its contract. Its verdict on a
function must be the same every time.
"""
import pairs

NAMES = ["Ada", "Bo", "Cem", "Dia", "Eli", "Fay"]
LAST_WEEK = [("Ada", "Bo"), ("Cem", "Dia"), ("Eli", "Fay")]


def run(pair_up):
    made = pair_up(NAMES, LAST_WEEK)
    assert sorted(name for pair in made for name in pair) == NAMES, "everybody is in exactly one pair"
    together = {frozenset(pair) for pair in LAST_WEEK}
    again = [pair for pair in made if frozenset(pair) in together]
    assert not again, f"{again} worked together last week already"


if __name__ == "__main__":
    run(pairs.pair_up)
    print("pass")
'''

TEST_PAIRS_SOL = TEST_PAIRS.replace("import pairs\n", "import random\n\nimport pairs\n").replace(r'''def run(pair_up):
    made = pair_up(NAMES, LAST_WEEK)
    assert''', r'''def check_one(pair_up, seed):
    made = pair_up(NAMES, LAST_WEEK, random.Random(seed))
    assert''').replace('exactly one pair"', 'exactly one pair, seed {seed}"').replace(', "everybody', ', f"everybody') \
    .replace('last week already"', 'last week already, seed {seed}"').replace(r'''

if __name__''', r'''

def run(pair_up):
    for seed in range(200):
        check_one(pair_up, seed)


if __name__''')

lab(
    id="E09-X03", slot="repair", title="The test that fails on some mornings", family="e09-flaky-pairing", skill="flaky-tests", minutes=50,
    objective="Turn a test that fails sometimes into one that fails every time, repair the cause in the program, and keep the assertion as strict as it was.",
    ticket="""
    A language school mixes its learners into new pairs each week. Nobody should get a partner from an earlier week again. The test for this rule is red about once in six runs. The team has a habit: press "run again" until it is green. Last Monday two learners sat together for the third time.

    So the red runs were telling the truth. `seeds.py` tries many start values for the random numbers and shows which ones break the rule. Use one of them to replay the fault as often as you like. Then repair `pairs.py`, and change `test_pairs.py` so that its verdict is the same on every run.

    Do not weaken what the test demands, do not repeat a failed run until it passes, and do not pick one lucky start value. A future version with the old fault must turn the test red at once.
    """,
    files={
        "pairs.py": PAIRS_DOC + PAIRS_OLD,
        "test_pairs.py": TEST_PAIRS,
        "seeds.py": r'''
"""Which start values break the rule? Run: python3 seeds.py"""
import random

from pairs import pair_up
from test_pairs import LAST_WEEK, NAMES

together = {frozenset(pair) for pair in LAST_WEEK}
bad = [seed for seed in range(200)
       if any(frozenset(pair) in together for pair in pair_up(NAMES, LAST_WEEK, random.Random(seed)))]
print(f"{len(bad)} of 200 start values break the rule: {bad[:12]}")
if bad:
    print(f"start value {bad[0]} gives", pair_up(NAMES, LAST_WEEK, random.Random(bad[0])))
''',
    },
    editable=["pairs.py", "test_pairs.py"],
    visible=HARNESS + r'''
import random
pairs, tests = use("pairs"), use("test_pairs")
together = {frozenset(p) for p in tests.LAST_WEEK}

@case("200 start values and no earlier pair")
def _():
    for seed in range(200):
        made = pairs.pair_up(tests.NAMES, tests.LAST_WEEK, random.Random(seed))
        again = [p for p in made if frozenset(p) in together]
        if again:
            return f"start value {seed}: {again} worked together before"

@case("your test accepts your repaired function")
def _():
    tests.run(pairs.pair_up)

done()
''',
    heldout=HARNESS + r'''
import itertools, random
pairs, tests = use("pairs"), use("test_pairs")

def broken(names, earlier, rng=random):
    """The version from last Monday."""
    banned = {frozenset(pair) for pair in earlier}
    waiting = list(names)
    rng.shuffle(waiting)
    made = []
    while waiting:
        first = waiting.pop()
        free = [n for n in waiting if frozenset((first, n)) not in banned]
        partner = free[0] if free else waiting[0]
        waiting.remove(partner)
        made.append((first, partner))
    return made

def matchings(names):
    """Every way to pair the names."""
    if not names:
        yield []
        return
    first, rest = names[0], names[1:]
    for partner in rest:
        for others in matchings([n for n in rest if n != partner]):
            yield [(first, partner)] + others

def allowed(names, earlier):
    banned = {frozenset(p) for p in earlier}
    return [m for m in matchings(list(names)) if not any(frozenset(p) in banned for p in m)]

def other(names, earlier, rng=random):
    """A correct version that works in a completely different way."""
    choice = allowed(names, earlier)
    if not choice:
        raise ValueError("impossible")
    return rng.choice(choice)

def verdict(fn):
    try:
        tests.run(fn)
    except AssertionError:
        return "red"
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return "green"

@case("the test is red for last Monday's version, thirty times out of thirty")
def _():
    got = [verdict(broken) for _i in range(30)]
    if got != ["red"] * 30:
        return f"{got.count('red')} of 30 runs were red. The old fault can slip through again"

@case("the test is green for your version, thirty times out of thirty")
def _():
    got = [verdict(pairs.pair_up) for _i in range(30)]
    if got != ["green"] * 30:
        return f"{got.count('green')} of 30 runs were green, for example {next(g for g in got if g != 'green')}"

@case("the test accepts another correct version")
def _():
    got = {verdict(other) for _i in range(5)}
    if got != {"green"}:
        return f"a correct function was judged {got}. The test must check the rule and not one fixed result"

@case("the test still notices a learner without a partner")
def _():
    def lonely(names, earlier, rng=random):
        return other(names, earlier, rng)[:-1]
    if verdict(lonely) == "green":
        return "two learners were left out and the test stayed green"

@case("many weeks of earlier pairs: right if possible, ValueError if not")
def _():
    rng = random.Random(9)
    for n in (2, 4, 6, 8):
        names = [f"n{i}" for i in range(n)]
        every = list(itertools.combinations(names, 2))
        for _i in range(60):
            earlier = [tuple(rng.sample(p, 2)) for p in rng.sample(every, rng.randint(0, len(every)))]
            possible = bool(allowed(names, earlier))
            try:
                made = pairs.pair_up(list(names), earlier, random.Random(_i))
            except ValueError:
                if possible:
                    return f"{n} names, earlier {earlier}: a pairing exists, but ValueError was raised"
                continue
            if not possible:
                return f"{n} names, earlier {earlier}: no pairing is possible, but the result was {made}"
            if sorted(x for p in made for x in p) != names or any(frozenset(p) in {frozenset(e) for e in earlier} for p in made):
                return f"{n} names, earlier {earlier}: got {made}"

@case("the same start value gives the same pairs, and different ones give variety")
def _():
    one = [pairs.pair_up(tests.NAMES, tests.LAST_WEEK, random.Random(5)) for _i in range(3)]
    if one[0] != one[1] or one[1] != one[2]:
        return f"start value 5 gave {one}"
    seen = {frozenset(map(frozenset, pairs.pair_up(tests.NAMES, tests.LAST_WEEK, random.Random(s)))) for s in range(200)}
    if len(seen) < 6:
        return f"200 start values gave only {len(seen)} different pairings, 8 are allowed"

@case("the lists of the caller stay as they were")
def _():
    names, earlier = list(tests.NAMES), list(tests.LAST_WEEK)
    pairs.pair_up(names, earlier, random.Random(1))
    if names != tests.NAMES or earlier != tests.LAST_WEEK:
        return "pair_up changed its arguments"

done()
''',
    solution={"pairs.py": PAIRS_SOL, "test_pairs.py": TEST_PAIRS_SOL},
    wrong=[
        ("The program is still wrong, and the test uses one start value for which nothing happens. The test is now always green, also for the old fault.", {
            "test_pairs.py": TEST_PAIRS.replace("import pairs\n", "import random\n\nimport pairs\n").replace("pair_up(NAMES, LAST_WEEK)", "pair_up(NAMES, LAST_WEEK, random.Random(1))")}),
        ("The repaired function mixes the names again until no earlier pair is left. If two learners are the whole group and have met before, this loop never ends.", {
            "pairs.py": PAIRS_DOC + r'''
def pair_up(names, earlier, rng=random):
    banned = {frozenset(pair) for pair in earlier}
    while True:
        waiting = list(names)
        rng.shuffle(waiting)
        pairs = list(zip(waiting[::2], waiting[1::2]))
        if not any(frozenset(pair) in banned for pair in pairs):
            return pairs
''', "test_pairs.py": TEST_PAIRS_SOL}),
        ("The program is repaired, but the test still draws new random numbers on every run. If the old fault comes back, the test is green on most mornings.", {"pairs.py": PAIRS_SOL}),
    ],
    questions=[("p1", "The test fails for about one start value in six. The team runs it again after each failure, up to three runs in total. How often does the fault still stop them?", "about 1 time in 200",
                "All three runs must fail: 1/6 × 1/6 × 1/6 = 1/216. Repeating hides the fault almost completely.", ["about 1 time in 6", "about 1 time in 18", "about 1 time in 200"])],
    hints=[
        "Run `seeds.py` and choose one start value that breaks the rule. Follow the function by hand with it. Who is left at the end?",
        "Look at the line with `if free else waiting[0]`. What does it do when only two people are left and they know each other?",
        "The last pair is forced. If it is not allowed, an *earlier* choice has to change. How could the function go back to one?",
        "Write a helper that pairs the first name with each possible partner in turn and then tries to pair the rest. If the rest cannot be paired, it takes the next partner.",
        "In the test, give `random.Random(seed)` to the function and go through a range of start values. Put the start value into the message, so that a red run can be repeated.",
    ],
    notes="""
    A flaky test has two possible causes: the test is careless, or the program is. Here it is both. The program has a dead end that depends on the order of the names. The test hides this behind chance that nobody can replay.

    The helper that goes back to an earlier choice is called backtracking. For large groups it is fast in practice, because an earlier partner is only one of many. Mixing again until it fits is attractive and never ends if no pairing exists. With a limit and a ValueError it would be wrong too, because it may give up although a pairing exists.

    In the test, look for three things: a controlled source of chance, many start values, and a message that names the start value. The assertion itself must stay as it was.
    """,
    dims=["testing", "correctness", "reliability"], prereqs=("E09-L03",),
    failure_injection="Every start value from 0 to 199, groups that cannot be paired, and the old version handed to the learner's test thirty times.",
    change_request="The groups may now have an odd number of learners, and one pair becomes a group of three. Write down the new rule for earlier partners in a group of three before you change the code.",
)

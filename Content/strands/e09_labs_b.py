"""E09 labs X04-X05: properties of a fair split, and a stand-in that keeps the real store's contract."""
from authoring import lab
from strands.e05_harness import HARNESS

SPLIT = r'''
"""Split the cost of a trip.

split(cents, shares)
    cents    the cost, a whole number, 0 or more
    shares   a list with one whole number for each person, 0 or more, not all 0.
             Somebody with share 2 pays about twice as much as somebody with share 1.

Contract:
    1. The result is a list of whole numbers, one for each person, in the order of `shares`.
    2. The amounts add up to exactly `cents`.
    3. Each amount is the exact part cents * share / (sum of shares), rounded down or up.
    4. Nobody with a larger share pays less than somebody with a smaller share.
    5. `shares` is not changed.
Which people pay the odd cents is not fixed, as long as rules 3 and 4 hold.
"""


def split(cents, shares):
    total = sum(shares)
    amounts = [cents * share // total for share in shares]
    left = cents - sum(amounts)
    by_rest = sorted(range(len(shares)), key=lambda i: -(cents * shares[i] % total))
    for i in by_rest[:left]:
        amounts[i] += 1
    return amounts
'''

SPLIT_MUTANTS = r'''
import math

def fair(cents, shares):
    """Correct in another way: the odd cents go to the largest shares that do not come out even."""
    total = sum(shares)
    amounts = [cents * s // total for s in shares]
    order = sorted((i for i in range(len(shares)) if cents * shares[i] % total), key=lambda i: (-shares[i], -i))
    for i in order[:cents - sum(amounts)]:
        amounts[i] += 1
    return amounts

def floor_only(cents, shares):
    return [cents * s // sum(shares) for s in shares]

def nearest(cents, shares):
    return [(2 * cents * s + sum(shares)) // (2 * sum(shares)) for s in shares]

def rest_to_first(cents, shares):
    amounts = floor_only(cents, shares)
    amounts[0] += cents - sum(amounts)
    return amounts

def rest_from_left(cents, shares):
    amounts = floor_only(cents, shares)
    for i in range(cents - sum(amounts)):
        amounts[i] += 1
    return amounts

def rest_to_small(cents, shares):
    total, amounts = sum(shares), floor_only(cents, shares)
    order = sorted((i for i in range(len(shares)) if cents * shares[i] % total), key=lambda i: shares[i])
    for i in order[:cents - sum(amounts)]:
        amounts[i] += 1
    return amounts

def with_floats(cents, shares):
    total = sum(shares)
    exact = [cents * (s / total) for s in shares]
    amounts = [math.floor(e) for e in exact]
    order = sorted(range(len(shares)), key=lambda i: amounts[i] - exact[i])
    for i in order[:cents - sum(amounts)]:
        amounts[i] += 1
    return amounts

def sorted_result(cents, shares):
    return sorted(fair(cents, shares), reverse=True)

def changes_shares(cents, shares):
    result = fair(cents, shares)
    shares.sort()
    return result

def forgets_the_ninth(cents, shares):
    return fair(cents, shares[:8]) + [0] * len(shares[8:]) if len(shares) > 8 and any(shares[:8]) else fair(cents, shares)

def nobody_pays_nothing(cents, shares):
    return fair(cents, [max(1, s) for s in shares])

def free_when_small(cents, shares):
    return [0] * len(shares) if cents < len(shares) else fair(cents, shares)

FAULTS = {
    "loses the odd cents": floor_only,
    "rounds each amount on its own": nearest,
    "gives all odd cents to the first person": rest_to_first,
    "gives odd cents to whoever stands first in the list": rest_from_left,
    "gives the odd cents to the smallest shares": rest_to_small,
    "calculates with floating-point numbers": with_floats,
    "returns the amounts sorted by size": sorted_result,
    "sorts the caller's list": changes_shares,
    "forgets everybody after the eighth person": forgets_the_ninth,
    "lets somebody with share 0 pay": nobody_pays_nothing,
    "says 0 for everybody if there are fewer cents than people": free_when_small,
}

def verdict(run, split):
    try:
        run(split)
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None
'''

lab(
    id="E09-X04", slot="testdesign", title="Who pays the odd cent?", family="e09-split-properties", skill="property-tests", minutes=45,
    objective="Turn the rules of a contract into properties, and check them on many generated inputs that include the rare ones.",
    ticket="""
    A band shares the cost of its tours. Some members use the van twice as much as others, so everybody has a share. After the last tour the bank account was short by 3 cents, and the drummer, who stayed at home, was asked for 1 cent. It is little money and a lot of argument.

    The program has been rewritten since then. The three examples in the old tests all pass, but they passed before as well. The band wants tests that try thousands of cases. Write `run(split)` in `test_split.py`. It receives a function and raises `AssertionError` if the function breaks the contract at the top of `split.py`.

    The contract leaves open who pays an odd cent. So you cannot compare with one fixed result. Your tests must accept every function that keeps the rules, and must give the same verdict on each run.
    """,
    files={
        "split.py": SPLIT,
        "test_split.py": r'''
"""Tests for the cost split. `run` receives the function."""


def run(split):
    assert split(100, [1, 1]) == [50, 50]
    assert split(90, [1, 2]) == [30, 60]
    assert split(10, [1, 1, 1, 1, 1]) == [2, 2, 2, 2, 2]


if __name__ == "__main__":
    from split import split
    run(split)
    print("the current version passes")
''',
    },
    editable=["test_split.py"],
    visible=HARNESS + SPLIT_MUTANTS + r'''
tests, current = use("test_split"), use("split")

@case("your tests accept the current version")
def _():
    why = verdict(tests.run, current.split)
    if why:
        return f"rejected with {why}"

for fault in ("loses the odd cents", "gives all odd cents to the first person"):
    @case(f"your tests catch a version that {fault}")
    def _():
        if verdict(tests.run, FAULTS[fault]) is None:
            return f"all tests passed. For example it splits 101 cents by [1, 1, 1] into {FAULTS[fault](101, [1, 1, 1])}"

done()
''',
    heldout=HARNESS + SPLIT_MUTANTS + r'''
tests, current = use("test_split"), use("split")

@case("accepts the current version")
def _():
    why = verdict(tests.run, current.split)
    if why:
        return why

@case("accepts another correct version that gives the odd cents to other people")
def _():
    why = verdict(tests.run, fair)
    if why:
        return f"rejected with {why}"

for fault, broken in FAULTS.items():
    @case(f"rejects a version that {fault}")
    def _():
        seen = [verdict(tests.run, broken) for _i in range(3)]
        if None in seen:
            return "every test passed on this broken version" if seen == [None] * 3 else "some runs passed and some failed, so the verdict depends on luck"

done()
''',
    solution={"test_split.py": r'''
"""Tests for the cost split. `run` receives the function."""
import random


def check(split, cents, shares):
    """All rules of the contract for one input."""
    given = list(shares)
    amounts = split(cents, given)
    case = f"split({cents}, {shares}) = {amounts}"
    assert given == shares, f"the list was changed: {case}"
    assert len(amounts) == len(shares), f"one amount for each person: {case}"
    assert all(type(a) is int for a in amounts), f"whole cents only: {case}"
    assert sum(amounts) == cents, f"the sum is wrong: {case}"
    total = sum(shares)
    for amount, share in zip(amounts, shares):
        low = cents * share // total
        high = -(-cents * share // total)
        assert low <= amount <= high, f"share {share} should pay {low} or {high}: {case}"
    for a, share_a in zip(amounts, shares):
        for b, share_b in zip(amounts, shares):
            assert not (share_a > share_b and a < b), f"share {share_a} pays less than share {share_b}: {case}"


def inputs(rng):
    """Small numbers make ties and zeros likely. A few large ones test the arithmetic."""
    for _ in range(1500):
        people = rng.randint(1, 12)
        shares = [rng.choice([0, 0, 1, 1, 2, 3, 7]) for _ in range(people)]
        if any(shares):
            yield rng.randint(0, 40), shares
    for _ in range(100):
        yield rng.randint(10 ** 17, 10 ** 18), [rng.randint(0, 10 ** 6) for _ in range(5)] + [1]


def run(split):
    check(split, 100, [1, 1, 1])
    for cents, shares in inputs(random.Random(4)):
        check(split, cents, shares)


if __name__ == "__main__":
    from split import split
    run(split)
    print("the current version passes")
'''},
    wrong=[
        ("The tests compare every result with the result of the current version. A correct version that gives an odd cent to somebody else is rejected.", {"test_split.py": r'''
import random


def reference(cents, shares):
    total = sum(shares)
    amounts = [cents * share // total for share in shares]
    order = sorted(range(len(shares)), key=lambda i: -(cents * shares[i] % total))
    for i in order[:cents - sum(amounts)]:
        amounts[i] += 1
    return amounts


def run(split):
    rng = random.Random(1)
    for _ in range(2000):
        shares = [rng.randint(0, 5) for _ in range(rng.randint(1, 12))] + [1]
        cents = rng.randint(0, 10 ** 17)
        given = list(shares)
        assert split(cents, given) == reference(cents, shares)
        assert given == shares
'''}),
        ("The tests check the sum and the number of people only. An amount may be far away from its fair part as long as another one makes up for it.", {"test_split.py": r'''
import random


def run(split):
    rng = random.Random(1)
    for _ in range(2000):
        shares = [rng.randint(0, 5) for _ in range(rng.randint(1, 12))] + [1]
        cents = rng.randint(0, 1000)
        given = list(shares)
        amounts = split(cents, given)
        assert given == shares and len(amounts) == len(shares)
        assert sum(amounts) == cents
        assert all(a == 0 for a, s in zip(amounts, shares) if s == 0)
        assert max(amounts) - min(amounts) <= cents
    assert split(100, [1, 1, 1]) != [34, 33, 34]
    assert max(split(200, [1, 1, 1])) == 67
'''}),
    ],
    questions=[("p1", "How many correct results are there for `split(100, [1, 1, 1])`?", "3",
                "Two people pay 33 and one pays 34. The contract does not say who, so each of the three may be the one.", ["1", "3", "6"])],
    hints=[
        "Take one rule of the contract. How can you see that it is broken when you know only the input and the result?",
        "Rule 3 in whole numbers: the lower bound is `cents * share // total`. The upper bound is the same or one more. When is it the same?",
        "Write `check(split, cents, shares)` with all rules. Then call it for many inputs. Put the input into the message.",
        "Small numbers find more mistakes than large ones here: few cents, many people, several zeros, several equal shares.",
        "Some faults need special inputs. Think of more than eight people, 0 cents, and amounts beyond 2⁵³, where floating-point numbers lose whole cents.",
        "Use `random.Random(4)` or another fixed start value. Then each run tries the same inputs.",
    ],
    notes="""
    Good solutions state rules and generate inputs. The rules need no knowledge of the algorithm, so they accept every correct version.

    Two things separate strong answers. First, the bounds are calculated in whole numbers. A test that uses `cents * share / total` has the same weakness as the version with floats. Second, the inputs are chosen with the rules in mind. Uniform large numbers almost never produce a zero share, a tie, or fewer cents than people.

    An honest gap: random inputs prove nothing about the inputs that were not tried. For up to 4 people, shares up to 3 and 12 cents, one could try every case instead.
    """,
    dims=["testing", "correctness"], prereqs=("E09-L02",),
    failure_injection="Eleven versions of the split, each with one realistic fault. Some show it only for zeros, for many people or for very large amounts.",
    change_request="The band wants the odd cents to rotate, so that the same person does not pay them on each tour. Which rule must be added, and what must the function know that it does not know today?",
)

STORE = r'''
"""The clinic's record store. It keeps one JSON file on the disk. This file is given.

Contract

put(key, record)   stores a copy of the record under this key and replaces an older one.
                   A key is text and not empty, otherwise ValueError.
                   A record is a dict with text keys. Its values are text, whole numbers,
                   True, False, None, or lists of these. Otherwise TypeError.
                   After an error nothing has changed.
get(key)           returns a copy of the record. KeyError if the key is unknown.
                   Changing the copy does not change the store.
remove(key)        removes the record. KeyError if the key is unknown.
keys(prefix="")    returns a new list of all keys that begin with the prefix, in sorted order.
"""
import json
import os

PLAIN = (str, int, bool, type(None))


def check(key, record):
    if type(key) is not str or not key:
        raise ValueError(f"a key is text and not empty, got {key!r}")
    if type(record) is not dict:
        raise TypeError("a record is a dict")
    for name, value in record.items():
        items = value if type(value) is list else [value]
        if type(name) is not str or not all(type(item) in PLAIN for item in items):
            raise TypeError(f"{name!r} holds something that cannot be stored: {value!r}")


class FileStore:
    def __init__(self, path):
        self.path = path

    def _load(self):
        if not os.path.exists(self.path):
            return {}
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def _save(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)

    def put(self, key, record):
        check(key, record)
        data = self._load()
        data[key] = record
        self._save(data)

    def get(self, key):
        return self._load()[key]

    def remove(self, key):
        data = self._load()
        del data[key]
        self._save(data)

    def keys(self, prefix=""):
        return sorted(key for key in self._load() if key.startswith(prefix))
'''

FAKE_OLD = r'''
"""A stand-in for FileStore. It lives in memory, so tests are fast and leave no files."""


class FakeStore:
    def __init__(self):
        self.data = {}

    def put(self, key, record):
        self.data[key] = record

    def get(self, key):
        return self.data[key]

    def remove(self, key):
        self.data.pop(key, None)

    def keys(self, prefix=""):
        return [key for key in self.data if key.startswith(prefix)]
'''

REMINDERS_OLD = r'''
"""Vaccination reminders for a small animal clinic.

Days are whole numbers. A key looks like "animal/Milo".
    register(store, name, owner, day)   a new animal, first vaccination due on this day.
                                        ValueError if the name exists already.
    vaccinate(store, name, day)         notes the visit. The next one is due 365 days later.
                                        KeyError if the animal is unknown.
    due(store, day)                     the names that are due on this day or earlier:
                                        longest waiting first, equal days by name.
    leave(store, name)                  the animal has moved away. True if it was known, else False.
"""


def register(store, name, owner, day):
    key = f"animal/{name}"
    if key in store.keys("animal/"):
        raise ValueError(f"{name} is registered already")
    store.put(key, {"owner": owner, "due": day, "visits": ()})


def vaccinate(store, name, day):
    record = store.get(f"animal/{name}")
    record["visits"] = [*record["visits"], day]
    record["due"] = day + 365


def due(store, day):
    waiting = [(store.get(key)["due"], key.split("/", 1)[1]) for key in store.keys("animal/")]
    return [name for when, name in sorted(waiting) if when <= day]


def leave(store, name):
    store.remove(f"animal/{name}")
    return True
'''

TEST_REMINDERS = r'''
"""The clinic's tests. They use the stand-in and they are green."""
from fake_store import FakeStore
from reminders import due, leave, register, vaccinate

store = FakeStore()
register(store, "Milo", "Kim", 10)
register(store, "Bella", "Lee", 5)
assert due(store, 10) == ["Bella", "Milo"]
vaccinate(store, "Bella", 7)
assert due(store, 10) == ["Milo"]
assert due(store, 372) == ["Milo", "Bella"]
assert leave(store, "Milo") is True
assert due(store, 372) == ["Bella"]
print("all tests pass with the stand-in")
'''

LIVE = r'''
"""The same morning with the real store. Run: python3 live.py"""
import os
import tempfile

from reminders import due, register, vaccinate
from store import FileStore

with tempfile.TemporaryDirectory() as folder:
    store = FileStore(os.path.join(folder, "clinic.json"))
    try:
        register(store, "Bella", "Lee", 5)
        vaccinate(store, "Bella", 7)
        print("due on day 10, expected nobody:", due(store, 10))
    except Exception as problem:
        print(f"{type(problem).__name__}: {problem}")
'''

CONTRACT_OLD = r'''
"""One set of checks for every store: the real one, the stand-in, and the next one.

check(make_store) calls make_store() whenever it needs a new and empty store. It raises
AssertionError if the store breaks the contract at the top of store.py. It uses only
put, get, remove and keys.
"""


def check(make_store):
    store = make_store()
    store.put("a", {"n": 1})
    assert store.get("a") == {"n": 1}
'''

CONTRACT_SOL = r'''
"""One set of checks for every store: the real one, the stand-in, and the next one."""


def raises(kind, action, *args):
    try:
        action(*args)
    except kind:
        return True
    except Exception as other:
        raise AssertionError(f"expected {kind.__name__}, got {type(other).__name__}")
    return False


def stores_copies(store):
    record = {"name": "Zoë", "days": [1, 2], "ok": True, "note": None}
    store.put("a", record)
    record["days"].append(3)
    record["name"] = "changed"
    assert store.get("a") == {"name": "Zoë", "days": [1, 2], "ok": True, "note": None}, "put must copy"
    copy = store.get("a")
    copy["name"] = "changed"
    copy["days"].append(3)
    assert store.get("a") == {"name": "Zoë", "days": [1, 2], "ok": True, "note": None}, "get must return a copy"
    store.put("a", {"n": 2})
    assert store.get("a") == {"n": 2}, "a second put replaces the whole record"


def lists_keys(store):
    assert store.keys() == [], "a new store is empty"
    for key in ("b/2", "a/9", "b/10", "ab"):
        store.put(key, {})
    assert store.keys() == ["a/9", "ab", "b/10", "b/2"], "sorted as text"
    assert store.keys("b/") == ["b/10", "b/2"]
    assert store.keys("/") == [], "a prefix stands at the beginning"
    store.keys().clear()
    assert len(store.keys()) == 4, "keys returns a new list"
    for key in store.keys("b/"):
        store.remove(key)
    assert store.keys() == ["a/9", "ab"]


def refuses_unknown_keys(store):
    assert raises(KeyError, store.get, "x"), "get of an unknown key"
    assert raises(KeyError, store.remove, "x"), "remove of an unknown key"
    store.put("x", {})
    store.remove("x")
    assert raises(KeyError, store.get, "x"), "get after remove"
    assert raises(KeyError, store.remove, "x"), "remove twice"


def refuses_bad_input(store):
    store.put("good", {"n": 1})
    for key in ("", 7, None):
        assert raises(ValueError, store.put, key, {}), f"the key {key!r}"
    for record in ([1], None, {"t": (1, 2)}, {"f": 1.5}, {"d": {"deep": 1}}, {"l": [[1]]}, {1: "a"}, {"s": {1}}):
        assert raises(TypeError, store.put, "good", record), f"the record {record!r}"
        assert store.get("good") == {"n": 1}, "a refused put changes nothing"
    assert store.keys() == ["good"]


def check(make_store):
    for part in (stores_copies, lists_keys, refuses_unknown_keys, refuses_bad_input):
        part(make_store())
    one, two = make_store(), make_store()
    one.put("a", {})
    assert two.keys() == [], "two stores share their records"
'''

FAKE_SOL = r'''
"""A stand-in for FileStore. It lives in memory, so tests are fast and leave no files."""
import copy

from store import check


class FakeStore:
    def __init__(self):
        self.data = {}

    def put(self, key, record):
        check(key, record)
        self.data[key] = copy.deepcopy(record)

    def get(self, key):
        return copy.deepcopy(self.data[key])

    def remove(self, key):
        del self.data[key]

    def keys(self, prefix=""):
        return sorted(key for key in self.data if key.startswith(prefix))
'''

REMINDERS_SOL = REMINDERS_OLD.replace('"visits": ()', '"visits": []').replace('''    record["due"] = day + 365
''', '''    record["due"] = day + 365
    store.put(f"animal/{name}", record)
''').replace('''    store.remove(f"animal/{name}")
    return True
''', '''    try:
        store.remove(f"animal/{name}")
    except KeyError:
        return False
    return True
''')

STORE_MUTANTS = r'''
import copy, os, tempfile
_clean = tempfile.TemporaryDirectory()
folder = _clean.name
made = [0]

def file_store():
    made[0] += 1
    return use("store").FileStore(os.path.join(folder, f"{made[0]}.json"))

def make(fault=None):
    """A correct store in memory, built separately, with one fault switched on."""
    real = use("store")
    shared = {}
    class Store:
        def __init__(self):
            self.d = shared if fault == "shares its records with other stores" else {}
        def put(self, key, record):
            if fault == "stores the record before it checks it" and type(key) is str and key:
                self.d[key] = copy.deepcopy(record)
            if fault == "accepts an empty key" and key == "":
                return
            if fault == "accepts tuples" and type(record) is dict:
                record = {k: list(v) if type(v) is tuple else v for k, v in record.items()}
            real.check(key, record)
            if fault == "adds to the old record instead of replacing it" and key in self.d:
                self.d[key].update(copy.deepcopy(record))
                return
            self.d[key] = record if fault == "keeps the caller's own record" else \
                dict(record) if fault == "copies the record but not the lists inside" else copy.deepcopy(record)
        def get(self, key):
            if fault == "returns None for an unknown key":
                return copy.deepcopy(self.d.get(key))
            return self.d[key] if fault == "hands out its own record" else copy.deepcopy(self.d[key])
        def remove(self, key):
            if fault == "removes unknown keys without a word":
                self.d.pop(key, None)
            else:
                del self.d[key]
        def keys(self, prefix=""):
            if fault == "lists keys in the order of arrival":
                return [k for k in self.d if k.startswith(prefix)]
            if fault == "finds the prefix anywhere in the key":
                return sorted(k for k in self.d if prefix in k)
            return sorted(k for k in self.d if k.startswith(prefix))
    return Store

FAULTS = ["keeps the caller's own record", "copies the record but not the lists inside", "hands out its own record",
          "returns None for an unknown key", "removes unknown keys without a word", "lists keys in the order of arrival",
          "finds the prefix anywhere in the key", "adds to the old record instead of replacing it", "accepts an empty key",
          "accepts tuples", "stores the record before it checks it", "shares its records with other stores"]

def verdict(check, make_store):
    try:
        check(make_store)
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None

def outcome(action, *args):
    try:
        return action(*args)
    except Exception as e:
        return type(e).__name__
'''

lab(
    id="E09-X05", slot="unassisted", title="Green with the stand-in, broken in the clinic", family="e09-faithful-stand-in", skill="test-boundaries", minutes=100,
    objective="Write one contract check for a real component and its stand-in, make the stand-in faithful, and repair the faults that it was hiding.",
    ticket="""
    A small animal clinic sends reminders when a vaccination is due. All tests are green. On the first morning with the real store the program stopped with an error as soon as somebody registered a dog. After a quick patch it ran, but Bella, who had been vaccinated the day before, still got a reminder.

    The tests use a stand-in for the store, because the real one writes files. The stand-in is friendlier than the real store: it accepts things that the real one refuses, and it forgives a missing step. `python3 live.py` shows the difference.

    Do three things. Write `check` in `contract.py`, so that one set of checks can judge every store. Make `fake_store.py` keep the contract, still in memory. Then repair `reminders.py`. The store itself in `store.py` is right and stays as it is. This lab has no guidance, so decide on your own order of work.
    """,
    files={"store.py": STORE, "fake_store.py": FAKE_OLD, "contract.py": CONTRACT_OLD, "reminders.py": REMINDERS_OLD,
           "test_reminders.py": TEST_REMINDERS, "live.py": LIVE},
    editable=["contract.py", "fake_store.py", "reminders.py", "test_reminders.py"],
    visible=HARNESS + STORE_MUTANTS + r'''
contract, fake, reminders = use("contract"), use("fake_store"), use("reminders")

@case("the contract check accepts the real store")
def _():
    why = verdict(contract.check, file_store)
    if why:
        return why

@case("the contract check accepts your stand-in")
def _():
    why = verdict(contract.check, fake.FakeStore)
    if why:
        return why

@case("the contract check notices a store that keeps the caller's own record")
def _():
    if verdict(contract.check, make("keeps the caller's own record")) is None:
        return "all checks passed"

@case("the morning in the clinic works with the real store")
def _():
    store = file_store()
    reminders.register(store, "Bella", "Lee", 5)
    reminders.vaccinate(store, "Bella", 7)
    got = reminders.due(store, 10)
    if got != []:
        return f"Bella was vaccinated on day 7, but day 10 still lists {got}"

done()
''',
    heldout=HARNESS + STORE_MUTANTS + r'''
import random
contract, fake, reminders = use("contract"), use("fake_store"), use("reminders")

@case("the contract check accepts the real store and another correct one")
def _():
    for name, maker in (("the real store", file_store), ("a store that was written separately", make())):
        why = verdict(contract.check, maker)
        if why:
            return f"{name} was rejected with {why}"

for fault in FAULTS:
    @case(f"the contract check rejects a store that {fault}")
    def _():
        if verdict(contract.check, make(fault)) is None:
            return "all checks passed on this broken store"

@case("your stand-in and the real store give the same answers in 60 random days")
def _():
    keys = ["a/1", "a/2", "b", "", "a"]
    records = [{}, {"n": 1}, {"l": [1, "x"]}, {"t": (1,)}, {"f": 0.5}, {"deep": {"x": 1}}, {"none": None, "b": False}, "text"]
    for day in range(60):
        rng = random.Random(day)
        real, mine, story = file_store(), fake.FakeStore(), []
        for _i in range(25):
            action = rng.choice(["put", "put", "put", "get", "change", "remove", "keys"])
            key, record = rng.choice(keys), rng.choice(records)
            story.append(f"{action} {key!r}")
            def do(store):
                if action == "put":
                    given = copy.deepcopy(record)
                    result = outcome(store.put, key, given)
                    if type(given) is dict:
                        given["later"] = 1
                    return result
                if action == "change":
                    got = outcome(store.get, key)
                    if type(got) is dict:
                        for value in got.values():
                            if type(value) is list:
                                value.append(9)
                        got["more"] = 2
                    return None
                return outcome(getattr(store, action), rng_prefix if action == "keys" else key)
            rng_prefix = rng.choice(["", "a", "a/", "/"])
            a, b = do(real), do(mine)
            if a != b:
                return f"after {', '.join(story[-4:])}: the real store says {a!r}, the stand-in {b!r}"

@case("the stand-in writes no files")
def _():
    before = sorted(os.listdir("."))
    store = fake.FakeStore()
    store.put("a", {"n": 1})
    after = sorted(os.listdir("."))
    if before != after:
        return f"new files: {set(after) - set(before)}"

for name, maker in (("the real store", file_store), ("a strict store in memory", make())):
    @case(f"a year in the clinic with {name}")
    def _():
        s, r = maker(), reminders
        for animal, day in (("Milo", 10), ("Bella", 5), ("Zoë/2", 10), ("Ace", 400)):
            r.register(s, animal, "Kim", day)
        if outcome(r.register, s, "Milo", "Lee", 99) != "ValueError":
            return "Milo was registered twice"
        if r.due(s, 10) != ["Bella", "Milo", "Zoë/2"]:
            return f"day 10: {r.due(s, 10)}"
        r.vaccinate(s, "Bella", 7)
        r.vaccinate(s, "Bella", 8)
        if r.due(s, 372) != ["Milo", "Zoë/2"] or r.due(s, 373) != ["Milo", "Zoë/2", "Bella"]:
            return f"Bella came on days 7 and 8. Day 372: {r.due(s, 372)}, day 373: {r.due(s, 373)}"
        if s.get("animal/Bella")["visits"] != [7, 8]:
            return f"visits of Bella: {s.get('animal/Bella')['visits']}"
        if outcome(r.vaccinate, s, "Rex", 1) != "KeyError" or "animal/Rex" in s.keys():
            return "Rex is unknown, so vaccinate must raise KeyError and store nothing"
        got = r.leave(s, "Milo"), r.leave(s, "Milo"), r.leave(s, "Rex")
        if got != (True, False, False):
            return f"Milo leaves, leaves again, and the unknown Rex leaves: {got}"
        if r.due(s, 999) != ["Zoë/2", "Bella", "Ace"]:
            return f"at the end: {r.due(s, 999)}"

done()
''',
    solution={"contract.py": CONTRACT_SOL, "fake_store.py": FAKE_SOL, "reminders.py": REMINDERS_SOL},
    wrong=[
        ("The reminders are repaired and the stand-in copies its records, but the contract check never tries wrong input. The next friendly stand-in will hide the next fault.", {
            "contract.py": CONTRACT_SOL.replace("refuses_unknown_keys, refuses_bad_input", "refuses_unknown_keys"), "fake_store.py": FAKE_SOL, "reminders.py": REMINDERS_SOL}),
        ("The stand-in makes a shallow copy. A list inside the record is still shared, so a change outside reaches the store.", {
            "contract.py": CONTRACT_SOL.replace('    record["days"].append(3)\n', '').replace('    copy["days"].append(3)\n', ''),
            "fake_store.py": FAKE_SOL.replace("copy.deepcopy(", "copy.copy("), "reminders.py": REMINDERS_SOL}),
        ("Leaving is reported as a success for an animal that nobody knows. The strict store raises KeyError there, and the program does not answer it.", {
            "contract.py": CONTRACT_SOL, "fake_store.py": FAKE_SOL,
            "reminders.py": REMINDERS_OLD.replace('"visits": ()', '"visits": []').replace('''    record["due"] = day + 365
''', '''    record["due"] = day + 365
    store.put(f"animal/{name}", record)
''')}),
    ],
    hints=[
        "Run `test_reminders.py` and `live.py`. Both use the same program. List every difference between the two stores that you can see in the code.",
        "Go through the contract sentence by sentence. For each sentence, write a few lines that would fail if a store ignored it. Run them against the real store first, so that you know your reading is right.",
        "*Copy* has two sides: the caller changes a record after `put`, and the caller changes a record after `get`. Lists inside the record count too.",
        "Once the stand-in is strict, the old tests of the reminders turn red. Which lines are red, and was the test wrong or the program?",
        "A refused `put` makes two promises: the right exception, and an unchanged store. Test both, with a key that exists already.",
    ],
    notes="""
    A stand-in is a claim about another component. The claim must be tested, and the cheapest way is to run the same checks against both. That is a contract test.

    The original stand-in differs in five ways: it keeps the caller's object, hands out its own object, forgives unknown keys, accepts every value, and lists keys in order of arrival. The first two hide the missing `put` in `vaccinate`. The fourth hides the tuple in `register`. The third hides the wrong answer of `leave`.

    `FakeStore` may import the `check` function from store.py. That is good design, because the rule lives in one place. Writing JSON text into a dict is another good solution. A stand-in that imports FileStore and writes to a temporary file is correct as well, but no longer a stand-in.

    Ask the learner which faults no stand-in can show: a full disk, a file that somebody else changes, a power cut while writing. For those the real store needs its own tests.
    """,
    dims=["testing", "correctness", "design"], prereqs=("E09-L04",),
    failure_injection="Twelve stores with one fault each, a random comparison of the stand-in with the real store, and the clinic's program on two strict stores.",
    change_request="The clinic wants `keys` to return at most 100 keys at a time. Change the contract first. Then list which of your checks, which store and which caller must follow.",
    recovery="Begin with `reminders.py` and `live.py` until the morning works. Then make the stand-in strict, and write the contract check last from the differences that you found.",
)

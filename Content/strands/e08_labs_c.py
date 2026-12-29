"""E08-X06: money that moves outside the local transaction, with an explicit state for the unknown outcome."""
from authoring import lab
from strands.e05_harness import HARNESS

BANK = r'''
"""The bank, as its handbook describes it. This file is given. Do not change it.

pay(key, account, cents)
    returns "done"      the transfer was made.
    raises Rejected     the bank refuses this account. No money has moved for this key.
    raises NotAccepted  the bank was closed for maintenance. This call has done nothing.
    raises NoAnswer     the line broke. The transfer was made during the call, or it will never be made.
    You choose the key. For 24 hours after a key was first used, the bank remembers it:
    the same key gets the same outcome again and no second transfer is made. The same key
    with another account or amount is a ValueError. After 24 hours the key is forgotten,
    and a call with it is a new transfer.

find(key)
    returns True        a transfer with this key was made.
    returns False       no such transfer is listed. The list is up to 2 hours behind.
    raises NoAnswer     the line broke.
"""
KEY_HOURS = 24
LAG_HOURS = 2


class Rejected(Exception):
    pass


class NotAccepted(Exception):
    pass


class NoAnswer(Exception):
    pass


class PowerCut(BaseException):
    """Our own computer stops here. Nothing in the program can catch this in real life."""


class Clock:
    """Whole hours. The tests move it by hand."""
    def __init__(self):
        self.now = 0


class Bank:
    def __init__(self, clock, plan=()):
        self.clock = clock
        self.plan = list(plan)          # what happens to the next calls of pay. Then all goes well.
        self.find_plan = []             # the same for find
        self.closed_accounts = set()
        self.transfers = []             # (key, account, cents, hour)
        self.calls = 0
        self._known = {}                # key -> (hour, account, cents, outcome)

    def pay(self, key, account, cents):
        self.calls += 1
        event = self.plan.pop(0) if self.plan else "ok"
        if event == "power cut before":
            raise PowerCut
        if event == "not accepted":
            raise NotAccepted
        if event == "lost request":
            raise NoAnswer
        outcome = self._execute(key, account, cents)
        if event == "power cut after":
            raise PowerCut
        if event == "lost answer":
            raise NoAnswer
        if outcome == "rejected":
            raise Rejected(account)
        return "done"

    def _execute(self, key, account, cents):
        if key in self._known:
            hour, *content, outcome = self._known[key]
            if self.clock.now < hour + KEY_HOURS:
                if content != [account, cents]:
                    raise ValueError("this key was used for another transfer")
                return outcome
        outcome = "rejected" if account in self.closed_accounts else "done"
        self._known[key] = (self.clock.now, account, cents, outcome)
        if outcome == "done":
            self.transfers.append((key, account, cents, self.clock.now))
        return outcome

    def find(self, key):
        if self.find_plan and self.find_plan.pop(0) == "no answer":
            raise NoAnswer
        return any(k == key and hour + LAG_HOURS <= self.clock.now for k, _, _, hour in self.transfers)
'''

DOC = r'''
"""Scholarship payouts. The foundation decides, this program tells the bank.

Contract

open_db(path)      opens the file and creates the tables if they are missing. The program
                   may stop at any moment and starts again with the same file.

request(db, payout_id, account, cents)
                   notes a payout. The id names the decision of the foundation, for example
                   "2031-spring/okafor". The same id with the same content changes nothing.
                   The same id with other content raises Conflict and changes nothing.
                   Two ids are two payouts, even with the same account and amount.

run(db, bank, clock)
                   one round over all open payouts. Trouble with one payout does not stop the others.
                   Only one copy of this program runs at a time.

status(db, payout_id)
    "planned"      certain: no money has moved for this payout.
    "unknown"      money may have moved. The help desk says: we are checking.
    "paid"         certain: the money has moved, exactly once.
    "rejected"     certain: no money has moved, and the bank refuses the account. Final.
    None           nobody has requested this payout.
                   The status is true at every moment, also while the bank is working
                   and after a power cut.

No payout is ever transferred twice. And no payout stays open for ever. In a good round the
bank works and answers. Then:
    planned                             it is paid in the next good round
    unknown, first try < 24 hours ago   it is settled in the next good round
    unknown, first try older than that  it is settled within two good rounds, as soon as
                                        the last try is at least 2 hours ago
"Settled" means paid or rejected.
"""
import sqlite3

from bank import KEY_HOURS, LAG_HOURS, NoAnswer, NotAccepted, Rejected


class Conflict(Exception):
    """This payout id already stands for something else."""

'''

STARTER = DOC + r'''
def open_db(path):
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("CREATE TABLE IF NOT EXISTS payouts (id TEXT PRIMARY KEY, account TEXT, cents INTEGER, state TEXT)")
    return db


def request(db, payout_id, account, cents):
    db.execute("INSERT OR REPLACE INTO payouts VALUES (?, ?, ?, 'planned')", (payout_id, account, cents))


def run(db, bank, clock):
    rows = db.execute("SELECT id, account, cents FROM payouts WHERE state = 'planned'").fetchall()
    for payout_id, account, cents in rows:
        key = f"{payout_id} at hour {clock.now}"
        try:
            bank.pay(key, account, cents)
        except (NoAnswer, NotAccepted, Rejected):
            continue                    # still planned, so the next round tries again
        db.execute("UPDATE payouts SET state = 'paid' WHERE id = ?", (payout_id,))


def status(db, payout_id):
    row = db.execute("SELECT state FROM payouts WHERE id = ?", (payout_id,)).fetchone()
    return row and row[0]
'''

SOL = DOC + r'''
def open_db(path):
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("""CREATE TABLE IF NOT EXISTS payouts (
        id TEXT PRIMARY KEY, account TEXT NOT NULL, cents INTEGER NOT NULL,
        state TEXT NOT NULL CHECK (state IN ('planned', 'unknown', 'paid', 'rejected')),
        first_try INTEGER,      -- the key may be known to the bank since this hour
        last_try INTEGER)""")   # no transfer was made after this hour
    return db


def request(db, payout_id, account, cents):
    db.execute("INSERT INTO payouts (id, account, cents, state) VALUES (?, ?, ?, 'planned') ON CONFLICT (id) DO NOTHING",
               (payout_id, account, cents))
    known = db.execute("SELECT account, cents FROM payouts WHERE id = ?", (payout_id,)).fetchone()
    if known != (account, cents):
        raise Conflict(f"{payout_id} already stands for {known}")


def _set_state(db, payout_id, state):
    db.execute("UPDATE payouts SET state = ? WHERE id = ?", (state, payout_id))


def _step(db, bank, now, payout_id, account, cents, state, first_try, last_try):
    key = "scholarship/" + payout_id
    if state == "unknown" and now >= first_try + KEY_HOURS:
        # The bank may have forgotten the key. Paying again could pay twice, so ask first.
        if bank.find(key):
            _set_state(db, payout_id, "paid")
            return
        if now < last_try + LAG_HOURS:
            return                      # the list may be behind, so "not found" proves nothing yet
        state = "planned"               # no try has moved money, and no old try can still do it
    if state == "planned":
        first_try = now
    # On disk before the call: if we stop now, the next start knows that money may have moved.
    db.execute("UPDATE payouts SET state = 'unknown', first_try = ?, last_try = ? WHERE id = ?", (first_try, now, payout_id))
    try:
        bank.pay(key, account, cents)
    except NotAccepted:
        if state == "planned":          # an earlier open try stays open
            _set_state(db, payout_id, "planned")
    except Rejected:
        _set_state(db, payout_id, "rejected")
    else:
        _set_state(db, payout_id, "paid")


def run(db, bank, clock):
    rows = db.execute("""SELECT id, account, cents, state, first_try, last_try FROM payouts
                         WHERE state IN ('planned', 'unknown') ORDER BY id""").fetchall()
    for row in rows:
        try:
            _step(db, bank, clock.now, *row)
        except NoAnswer:
            pass                        # the state on disk is already "unknown"


def status(db, payout_id):
    row = db.execute("SELECT state FROM payouts WHERE id = ?", (payout_id,)).fetchone()
    return row and row[0]
'''

DEMO = r'''
"""The spring payouts, replayed. Run: python3 demo.py"""
import os
import tempfile

from bank import Bank, Clock
from payouts import open_db, request, run, status

with tempfile.TemporaryDirectory() as folder:
    db = open_db(os.path.join(folder, "payouts.db"))
    clock = Clock()
    bank = Bank(clock, plan=["ok", "lost answer", "lost request"])
    names = ["adler", "okafor", "silva"]
    for name in names:
        request(db, f"2031-spring/{name}", f"account of {name}", 90000)
    for hour in (0, 1, 30):
        clock.now = hour
        run(db, bank, clock)
        print(f"hour {hour:2}:", {name: status(db, f"2031-spring/{name}") for name in names})
    for name in names:
        print(name, "received", sum(account.endswith(name) for _, account, _, _ in bank.transfers), "transfers")
    db.close()
'''

HELP = r'''
import os, random, tempfile
bank_file, payouts = use("bank"), use("payouts")

class World:
    """A database file, a bank and a clock. After a power cut the file is opened again."""
    def __init__(self, *plan):
        self.folder = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.folder.name, "payouts.db")
        self.clock = bank_file.Clock()
        self.bank = bank_file.Bank(self.clock, plan)
        self.db, self.wanted = None, {}
        self.open()

    def open(self):
        if self.db:
            self.db.close()
        self.db = payouts.open_db(self.path)
        self.db.execute("PRAGMA synchronous = OFF")

    def request(self, name, account=None, cents=500):
        account = account or "account of " + name
        payouts.request(self.db, name, account, cents)
        self.wanted[name] = (account, cents)

    def round(self, hour=None, plan=()):
        if hour is not None:
            self.clock.now = hour
        self.bank.plan += plan
        try:
            payouts.run(self.db, self.bank, self.clock)
        except bank_file.PowerCut:
            self.open()

    def status(self, name):
        return payouts.status(self.db, name)

    def count(self, name):
        return sum((account, cents) == self.wanted[name] for _, account, cents, _ in self.bank.transfers)

    def lie(self):
        """A reason if some status is not true, else None."""
        for content in set(self.wanted.values()):
            names = [n for n, c in self.wanted.items() if c == content]
            states = [self.status(n) for n in names]
            moved = sum((account, cents) == content for _, account, cents, _ in self.bank.transfers)
            if not set(states) <= {"planned", "unknown", "paid", "rejected"}:
                return f"hour {self.clock.now}: the status of {names} is {states}"
            if not states.count("paid") <= moved <= states.count("paid") + states.count("unknown"):
                return f"hour {self.clock.now}: {names} have status {states}, but the bank has made {moved} transfers"
        if any((account, cents) not in self.wanted.values() for _, account, cents, _ in self.bank.transfers):
            return "the bank received an account or amount that nobody requested"
'''

lab(
    id="E08-X06", slot="transfer", title="Three students were paid twice", family="e08-external-payout", skill="durable-deduplication", minutes=120,
    objective="Move money through an outside service at most once although answers get lost and power fails, and tell the truth while the outcome is unknown.",
    ticket="""
    A foundation pays 400 scholarships each spring. Its program sends each payout to a bank over a bad line. This year three students received the money twice. For two others the screen said *planned* for a week, although the money had arrived. The help desk told them to wait, and they borrowed money for rent.

    Finance found the cause: the program treats *no answer* as *nothing happened*. You can see it with `python3 demo.py`. The bank cannot take part in our database transaction. Its handbook is at the top of `bank.py`, and two details there matter: a key is remembered for 24 hours only, and the list of transfers runs up to 2 hours behind.

    Make `payouts.py` keep the contract at its top. You may change the table. The bank will not change. No payout may be transferred twice, and the status must be true at every moment, even right after a power cut.
    """,
    files={"bank.py": BANK, "payouts.py": STARTER, "demo.py": DEMO}, editable=["payouts.py"],
    visible=HARNESS + HELP + r'''
@case("a payout goes through and is paid once")
def _():
    w = World()
    w.request("ada")
    first = w.status("ada")
    w.round(0)
    w.round(1)
    if (first, w.status("ada"), w.count("ada")) != ("planned", "paid", 1):
        return f"status {first!r}, then {w.status('ada')!r} with {w.count('ada')} transfers"

@case("the answer is lost, and the next round does not pay twice")
def _():
    w = World("lost answer")
    w.request("ada")
    w.round(0)
    middle = w.status("ada")
    w.round(1)
    if (w.status("ada"), w.count("ada")) != ("paid", 1):
        return f"status {w.status('ada')!r} with {w.count('ada')} transfers"
    if middle != "unknown":
        return f"after the lost answer the status was {middle!r}, but nobody could know that"

@case("a power cut after the transfer does not lead to a second one")
def _():
    w = World("power cut after")
    w.request("ada")
    w.round(0)
    why = w.lie()
    if why:
        return why
    w.round(1)
    if (w.status("ada"), w.count("ada")) != ("paid", 1):
        return f"status {w.status('ada')!r} with {w.count('ada')} transfers"

@case("an account that the bank refuses is rejected")
def _():
    w = World()
    w.bank.closed_accounts.add("account of ada")
    w.request("ada")
    w.round(0)
    if w.status("ada") != "rejected":
        return f"status {w.status('ada')!r}"

@case("a changed request is a conflict")
def _():
    w = World()
    w.request("ada")
    w.request("ada")
    try:
        payouts.request(w.db, "ada", "account of ada", 700)
    except payouts.Conflict:
        return
    return "the id ada was accepted with two different amounts"

done()
''',
    heldout=HARNESS + HELP + r'''
@case("a repeated or conflicting request changes nothing, also after the payment")
def _():
    w = World()
    for hour in (0, 1):
        for cents, account in ((500, None), (700, None), (500, "another account")):
            before = w.status("ada")
            try:
                payouts.request(w.db, "ada", account or "account of ada", cents)
                if cents != 500 or account:
                    return "a request with other content was accepted"
            except payouts.Conflict:
                if cents == 500 and not account:
                    return "the same request was called a conflict"
            if before is not None and w.status("ada") != before:
                return f"the request changed the status from {before!r} to {w.status('ada')!r}"
            w.wanted["ada"] = ("account of ada", 500)
        w.round(hour)
    if [t[1:3] for t in w.bank.transfers] != [("account of ada", 500)]:
        return f"the bank made {[t[1:3] for t in w.bank.transfers]}"
    if w.status("never requested") is not None:
        return "a payout that nobody requested must have the status None"

@case("two payouts with the same account and amount are both paid")
def _():
    w = World("lost answer")
    w.request("spring", "family account")
    w.request("autumn", "family account")
    w.round(0)
    w.round(1)
    if w.count("spring") != 2 or w.status("spring") != "paid" or w.status("autumn") != "paid":
        return f"{w.count('spring')} transfers, status {w.status('spring')!r} and {w.status('autumn')!r}"

@case("while the bank is working, the help desk already sees unknown")
def _():
    w = World()
    seen = []
    pay = w.bank.pay
    def watched(*args):
        desk = payouts.open_db(w.path)
        seen.append(payouts.status(desk, "ada"))
        desk.close()
        return pay(*args)
    w.bank.pay = watched
    w.request("ada")
    w.round(0)
    if seen != ["unknown"]:
        return f"the status on disk during the call was {seen}. After a power cut the next start would believe it"

@case("both kinds of power cut leave a true status and end in one transfer")
def _():
    for event in ("power cut before", "power cut after"):
        w = World(event)
        w.request("ada")
        w.request("ben")
        w.round(0)
        if w.lie():
            return f"{event}: {w.lie()}"
        w.round(1)
        if [w.status(n) for n in ("ada", "ben")] != ["paid", "paid"] or w.lie():
            return f"{event}: {w.status('ada')}, {w.status('ben')}, {w.lie()}"

@case("a bank that did not accept the call leaves the payout planned")
def _():
    w = World("not accepted")
    w.request("ada")
    w.round(0)
    if w.status("ada") != "planned":
        return f"nothing has happened for certain, but the status is {w.status('ada')!r}"
    w.round(40)
    if w.status("ada") != "paid":
        return f"the bank works again, but the status is {w.status('ada')!r}"

@case("a call that was not accepted does not hide an earlier open one")
def _():
    w = World("lost answer", "not accepted")
    w.request("ada")
    w.round(0)
    w.round(1)
    if w.status("ada") != "unknown":
        return f"the first call has moved money, but after the second one the status is {w.status('ada')!r}"
    w.round(30)
    w.round(33)
    if (w.status("ada"), w.count("ada")) != ("paid", 1):
        return f"later: {w.status('ada')!r} with {w.count('ada')} transfers"

@case("after 24 hours the old key is not used to pay again")
def _():
    for hour in (23, 24, 25, 100):
        w = World("lost answer")
        w.request("ada")
        w.round(0)
        w.round(hour)
        w.round(hour + 1)
        if (w.status("ada"), w.count("ada")) != ("paid", 1):
            return f"answer lost at hour 0, next round at hour {hour}: {w.status('ada')!r} with {w.count('ada')} transfers"

@case("a request that never reached the bank is still paid after days")
def _():
    w = World("lost request")
    w.request("ada")
    w.round(0)
    w.round(50)
    w.round(51)
    if (w.status("ada"), w.count("ada")) != ("paid", 1):
        return f"{w.status('ada')!r} with {w.count('ada')} transfers"

@case("the second life of a payout is as careful as the first")
def _():
    w = World("lost request", "lost answer")
    w.request("ada")
    for hour in (0, 50, 51, 76, 80, 81):
        w.round(hour)
        if w.lie():
            return w.lie()
    if (w.status("ada"), w.count("ada")) != ("paid", 1):
        return f"{w.status('ada')!r} with {w.count('ada')} transfers"

@case("an empty list is not trusted while it may be behind")
def _():
    w = World("lost request", "lost answer")
    w.request("ada")
    w.round(0)
    w.round(23)                 # the transfer is made at hour 23
    w.round(24)                 # the key may be forgotten, and the list does not show the transfer yet
    if w.count("ada") != 1:
        return "last try at hour 23, round at hour 24: the list was empty and the payout was sent again"
    if w.status("ada") not in ("unknown", "paid"):
        return f"at hour 24 the status is {w.status('ada')!r}"
    w.round(25)
    if (w.status("ada"), w.count("ada")) != ("paid", 1):
        return f"at hour 25 the list shows the transfer, but the status is {w.status('ada')!r} with {w.count('ada')} transfers"

@case("an empty list that is behind does not start the 24 hours again")
def _():
    for event in ("not accepted", "lost request", "lost answer"):
        w = World("lost request", "lost answer", event)
        w.request("ada")
        for hour in (0, 23, 24, 47, 49, 80, 81):    # the transfer is made at hour 23
            w.round(hour)
            if w.lie():
                return f"tries at hours 0 and 23, then a round at hour 24 ({event}): {w.lie()}"
        if (w.status("ada"), w.count("ada")) != ("paid", 1):
            return f"tries at hours 0 and 23, then a round at hour 24 ({event}): {w.status('ada')!r} with {w.count('ada')} transfers"

@case("if the list gives no answer, the payout stays unknown and the others go on")
def _():
    w = World("lost answer", "lost request")
    w.request("ada")
    w.request("ben")
    w.round(0)
    w.request("cem")
    w.bank.find_plan = ["no answer", "no answer"]
    w.round(40)
    if [w.status(n) for n in ("ada", "ben", "cem")] != ["unknown", "unknown", "paid"]:
        return f"{[w.status(n) for n in ('ada', 'ben', 'cem')]}"
    w.round(41)
    w.round(42)
    if [w.count(n) for n in ("ada", "ben", "cem")] != [1, 1, 1] or w.lie():
        return f"later: {[w.count(n) for n in ('ada', 'ben', 'cem')]} transfers, {w.lie()}"

@case("one bad payout does not stop the round")
def _():
    w = World("lost request", "not accepted")
    w.bank.closed_accounts.add("account of c")
    for name in "abcd":
        w.request(name)
    w.round(0)
    got = [w.status(n) for n in "abcd"]
    if "paid" not in got or w.lie():        # the order of the round is free
        return f"the bank had trouble with three of four payouts: {got}, {w.lie()}"

@case("a settled payout is never sent to the bank again")
def _():
    w = World()
    w.bank.closed_accounts.add("account of ben")
    w.request("ada")
    w.request("ben")
    w.round(0)
    calls = w.bank.calls
    w.open()
    for hour in (1, 30, 200):
        w.round(hour)
    if w.bank.calls != calls or w.lie():
        return f"{w.bank.calls - calls} more calls, {w.lie()}"

def history(seed):
    r = random.Random(seed)
    w = World()
    w.bank.closed_accounts.add("account of p3")
    events = ["ok", "ok", "lost request", "lost answer", "not accepted", "power cut before", "power cut after"]
    diary = []
    for step in range(12):
        if step < 6:
            number = r.randrange(5)
            w.request(f"p{number}", "shared account" if number < 2 else None)
        w.bank.plan = [r.choice(events) for _ in range(r.randrange(7))]
        w.bank.find_plan = [r.choice(["ok", "no answer"]) for _ in range(r.randrange(4))]
        diary.append(f"hour {w.clock.now} {'/'.join(w.bank.plan[:3]) or 'all ok'}")
        w.round()
        if w.lie():
            return f"history {seed}: {w.lie()}. Before: {'; '.join(diary[-3:])}"
        w.clock.now += r.choice([0, 1, 1, 1, 2, 12, 22, 23, 23, 24, 30])
    w.bank.plan, w.bank.find_plan = [], []
    for _ in range(3):
        w.clock.now += 30
        w.round()
    for name in w.wanted:
        want = "rejected" if name == "p3" else "paid"
        if w.status(name) != want:
            return f"history {seed}: the bank has worked for 3 rounds, but {name} is {w.status(name)!r} and not {want!r}"
    return w.lie()

@case("100 random histories with power cuts and long pauses")
def _():
    for seed in range(100):
        why = history(seed)
        if why:
            return why

done()
''',
    solution={"payouts.py": SOL},
    wrong=[
        ("writes the unknown state only after the call has failed", {"payouts.py": SOL.replace(
            "    db.execute(\"UPDATE payouts SET state = 'unknown', first_try = ?, last_try = ? WHERE id = ?\", (first_try, now, payout_id))\n    try:\n        bank.pay(key, account, cents)\n",
            "    try:\n        bank.pay(key, account, cents)\n    except NoAnswer:\n        db.execute(\"UPDATE payouts SET state = 'unknown', first_try = ?, last_try = ? WHERE id = ?\", (first_try, now, payout_id))\n")}),
        ("repeats with the same key for ever", {"payouts.py": SOL.replace('if state == "unknown" and now >= first_try + KEY_HOURS:', "if False:")}),
        ("believes an empty list at once", {"payouts.py": SOL.replace("now < last_try + LAG_HOURS", "False")}),
        ("builds the key from account and amount", {"payouts.py": SOL.replace('"scholarship/" + payout_id', 'f"scholarship/{account}/{cents}"')}),
        ("goes back to planned whenever the bank did not accept", {"payouts.py": SOL.replace('        if state == "planned":          # an earlier open try stays open\n            _set_state', '        if True:\n            _set_state')}),
    ],
    hints=[
        "Make a table of all outcomes of `pay`. For each one, write whether money moved: yes, no, or cannot be known. Which status is true for each?",
        "The program can stop between any two lines. If it stops inside `bank.pay`, what does the file say? It must already say that money may have moved.",
        "The key must be the same for every try of one payout and different for two payouts. Which value already has this property?",
        "After 24 hours a second `pay` is a new transfer, so repeating is no longer safe. `find` can help. When does its answer False really mean that no transfer was made? Count from the last try and not from the first.",
        "Keep two hours for each payout: `first_try` for the life of the key, and `last_try` for the delay of the list. `NotAccepted` says something about this call only, so look at the state from before the call.",
    ],
    notes="""
    The local transaction ends where the network begins. No order of *commit* and *pay* makes both happen together. So the program records its intention first, makes the repeat harmless with a key, and reads the truth later when the key has expired.

    The two times come from two different promises. The bank forgets a key 24 hours after its first use, so count from the first try. The list may lack the newest 2 hours, so count from the last try. Mixing them up pays twice in rare cases, which is why the check walks through hour 23, 24 and 25.

    After `find` has proved that nothing moved, the same key or a new one is fine, provided that `first_try` starts again. A sharp learner may notice that the same key is safe even when the list is behind, because the bank still remembers a transfer that is too new for the list. That is correct, as long as the status stays *unknown* and the 24 hours are counted from the last try. Asking `find` early is allowed as an extra. Some learners never retry and only reconcile. That is safe, but the contract asks for a retry in the next round.

    Look at how the learner speaks about *unknown*. It is a real state of the business, not an error to hide. A good extension is an alarm for payouts that stay unknown for more than two days.
    """,
    dims=["requirements", "correctness", "design", "reliability"], prereqs=("E08-L02", "E08-L04"),
    questions=[
        ("q1", "The answer to a payment is lost at hour 0, but the transfer was made. The program calls `pay` with the same key at hour 25. How many transfers has the bank made then?", "2",
         "The bank forgot the key at hour 24, so the second call is a new transfer.", ["0", "1", "2"]),
        ("q2", "The last try was at hour 23 and got no answer. At hour 24 `find` returns False. What do you know?", "neither is certain",
         "The list is up to 2 hours behind. A transfer from hour 23 may not be listed before hour 25.", ["no money has moved", "money has moved", "neither is certain"]),
    ],
    failure_injection="Lost requests, lost answers, a closed bank, power cuts before and after the transfer, a silent list, and pauses of up to 30 hours between rounds.",
    change_request="The foundation wants to cancel payouts. For which statuses can the program say yes at once, and what should it do with a payout that is unknown?",
    recovery="Leave out the 24 hours at first. Get lost answers and power cuts right with one stable key, then add the old payouts.",
)

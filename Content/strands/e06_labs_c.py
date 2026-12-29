"""E06 lab X06: change a column while the shop stays open."""
from authoring import lab
from strands.e05_harness import HARNESS

PRICES = r'''
"""Reading and writing prices as text, for example "12.50 EUR"."""
import re

_PATTERN = re.compile(r" *(\d+)(?:\.(\d{1,2}))? ([A-Z]{3}) *")


def parse(text):
    """"12.50 EUR" -> (1250, "EUR"). Raise ValueError if the text is not a price."""
    match = _PATTERN.fullmatch(text)
    if not match:
        raise ValueError(f"not a price: {text!r}")
    whole, fraction, currency = match.groups()
    return int(whole) * 100 + int((fraction or "0").ljust(2, "0")), currency


def show(cents, currency):
    return f"{cents // 100}.{cents % 100:02} {currency}"
'''

SHOP_OLD = r'''
"""The box office program. It knows only the text column and runs until Sunday."""


def create(db):
    db.execute("CREATE TABLE ticket (id INTEGER PRIMARY KEY, seat TEXT NOT NULL, price TEXT NOT NULL)")


def add_ticket(db, seat, price):
    return db.execute("INSERT INTO ticket (seat, price) VALUES (?, ?)", (seat, price)).lastrowid


def reprice(db, ticket_id, price):
    db.execute("UPDATE ticket SET price = ? WHERE id = ?", (price, ticket_id))


def label(db, ticket_id):
    return db.execute("SELECT seat || ': ' || price FROM ticket WHERE id = ?", (ticket_id,)).fetchone()[0]
'''

SHOP_NEW = r'''
"""The web shop. It writes both forms of a price, so the box office stays correct."""
import prices


def add_ticket(db, seat, cents, currency):
    return db.execute(
        "INSERT INTO ticket (seat, price, amount_cents, currency) VALUES (?, ?, ?, ?)",
        (seat, prices.show(cents, currency), cents, currency)).lastrowid


def reprice(db, ticket_id, cents, currency):
    db.execute("UPDATE ticket SET price = ?, amount_cents = ?, currency = ? WHERE id = ?",
               (prices.show(cents, currency), cents, currency, ticket_id))


def price(db, ticket_id):
    """(cents, currency), or None if nobody can read this price.

    An empty amount means "not converted yet", and then the text decides. An amount
    that is filled in is trusted.
    """
    cents, currency, text = db.execute(
        "SELECT amount_cents, currency, price FROM ticket WHERE id = ?", (ticket_id,)).fetchone()
    if cents is not None:
        return cents, currency
    try:
        return prices.parse(text)
    except ValueError:
        return None
'''

BACKFILL_DOC = r'''
"""Moves ticket prices from text to a number and a currency while both shops are open.

expand(db)                Prepare the table: columns amount_cents and currency, and whatever
                          else you need. Both shops can work right after it. Calling it
                          again does no harm. The text column stays as it is.
backfill_batch(db, size)  Handle at most `size` tickets that are not converted yet, in one
                          short transaction, and return how many were handled. A ticket is
                          handled when it is converted, or listed as a problem because
                          prices.parse refuses its text. Return 0 if nothing is left.
problems(db)              Sorted ids of the tickets listed as a problem. When somebody gives
                          such a ticket a new price, it is no longer listed, and a later
                          batch looks at it again.
ready(db)                 True when every ticket is converted or listed as a problem.

At every moment, for every ticket: amount_cents is empty, or it agrees with the text.
A late batch must not cost much more than an early one.
If a batch is stopped by an error, no transaction stays open and the next call goes on.

`db` is in autocommit mode. The box office uses its own connection to the same file.
"""
import prices
'''

BACKFILL_V0 = BACKFILL_DOC + r'''

def expand(db):
    db.execute("ALTER TABLE ticket ADD COLUMN amount_cents INTEGER")
    db.execute("ALTER TABLE ticket ADD COLUMN currency TEXT")


def backfill_batch(db, size):
    rows = db.execute("SELECT id, price FROM ticket WHERE amount_cents IS NULL").fetchall()
    for ticket_id, text in rows:
        cents, currency = prices.parse(text)
        db.execute("UPDATE ticket SET amount_cents = ?, currency = ? WHERE id = ?", (cents, currency, ticket_id))
    return len(rows)


def problems(db):
    return []


def ready(db):
    return True
'''

BACKFILL_SOL = BACKFILL_DOC + r'''

def expand(db):
    columns = [row[1] for row in db.execute("PRAGMA table_info(ticket)")]
    if "amount_cents" in columns:
        return
    db.execute("BEGIN IMMEDIATE")
    try:
        db.execute("ALTER TABLE ticket ADD COLUMN amount_cents INTEGER")
        db.execute("ALTER TABLE ticket ADD COLUMN currency TEXT")
        db.execute("CREATE TABLE price_problem (ticket_id INTEGER PRIMARY KEY)")
        # A small work list. It holds exactly the tickets a batch still has to handle.
        db.execute("CREATE TABLE price_todo (ticket_id INTEGER PRIMARY KEY)")
        db.execute("INSERT INTO price_todo SELECT id FROM ticket")
        db.execute("""
            CREATE TRIGGER ticket_added AFTER INSERT ON ticket WHEN NEW.amount_cents IS NULL
            BEGIN
                INSERT OR IGNORE INTO price_todo VALUES (NEW.id);
            END""")
        # The box office changes only the text. Then the number is out of date and must go.
        db.execute("""
            CREATE TRIGGER ticket_text_changed AFTER UPDATE OF price ON ticket
            WHEN NEW.price IS NOT OLD.price AND NEW.amount_cents IS OLD.amount_cents AND NEW.currency IS OLD.currency
            BEGIN
                UPDATE ticket SET amount_cents = NULL, currency = NULL WHERE id = NEW.id;
                DELETE FROM price_problem WHERE ticket_id = NEW.id;
                INSERT OR IGNORE INTO price_todo VALUES (NEW.id);
            END""")
        # The web shop changes both. Then nothing is left to do for this ticket.
        db.execute("""
            CREATE TRIGGER ticket_amount_set AFTER UPDATE OF amount_cents ON ticket WHEN NEW.amount_cents IS NOT NULL
            BEGIN
                DELETE FROM price_problem WHERE ticket_id = NEW.id;
                DELETE FROM price_todo WHERE ticket_id = NEW.id;
            END""")
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise


def backfill_batch(db, size):
    # IMMEDIATE keeps the box office from changing a text between our read and our write.
    db.execute("BEGIN IMMEDIATE")
    try:
        rows = db.execute(
            "SELECT ticket.id, ticket.price FROM price_todo JOIN ticket ON ticket.id = price_todo.ticket_id LIMIT ?",
            (size,)).fetchall()
        for ticket_id, text in rows:
            try:
                cents, currency = prices.parse(text)
            except ValueError:
                db.execute("INSERT OR IGNORE INTO price_problem VALUES (?)", (ticket_id,))
                db.execute("DELETE FROM price_todo WHERE ticket_id = ?", (ticket_id,))
            else:
                db.execute("UPDATE ticket SET amount_cents = ?, currency = ? WHERE id = ?", (cents, currency, ticket_id))
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
    return len(rows)


def problems(db):
    return [row[0] for row in db.execute("SELECT ticket_id FROM price_problem ORDER BY ticket_id")]


def ready(db):
    return db.execute("SELECT NOT EXISTS (SELECT 1 FROM price_todo)").fetchone()[0] == 1
'''

BACKFILL_NO_TRIGGER = BACKFILL_DOC + r'''

def expand(db):
    if "amount_cents" in [row[1] for row in db.execute("PRAGMA table_info(ticket)")]:
        return
    db.execute("ALTER TABLE ticket ADD COLUMN amount_cents INTEGER")
    db.execute("ALTER TABLE ticket ADD COLUMN currency TEXT")
    db.execute("CREATE TABLE price_problem (ticket_id INTEGER PRIMARY KEY)")


STILL_OPEN = "amount_cents IS NULL AND id NOT IN (SELECT ticket_id FROM price_problem)"


def backfill_batch(db, size):
    db.execute("BEGIN IMMEDIATE")
    try:
        rows = db.execute(f"SELECT id, price FROM ticket WHERE {STILL_OPEN} LIMIT ?", (size,)).fetchall()
        for ticket_id, text in rows:
            try:
                db.execute("UPDATE ticket SET amount_cents = ?, currency = ? WHERE id = ?", (*prices.parse(text), ticket_id))
            except ValueError:
                db.execute("INSERT INTO price_problem VALUES (?)", (ticket_id,))
        db.execute("COMMIT")
    except BaseException:
        db.execute("ROLLBACK")
        raise
    return len(rows)


def problems(db):
    return [row[0] for row in db.execute("SELECT ticket_id FROM price_problem ORDER BY ticket_id")]


def ready(db):
    return db.execute(f"SELECT COUNT(*) FROM ticket WHERE {STILL_OPEN}").fetchone()[0] == 0
'''

BACKFILL_CHECK = r'''
import os, random, sqlite3, tempfile
prices = use("prices")
true_parse = prices.parse
hook = [None]        # a function that runs in the middle of a batch, once

def parse(text):
    if hook[0]:
        action, hook[0] = hook[0], None
        action()
    return true_parse(text)

prices.parse = parse
shop_old, shop_new, backfill = use("shop_old"), use("shop_new"), use("backfill")
folder = tempfile.mkdtemp()
made = [0]

def theatre(texts):
    """One file with two connections: the migration's and the box office's."""
    made[0] += 1
    path = os.path.join(folder, f"{made[0]}.db")
    db = sqlite3.connect(path, isolation_level=None, timeout=0)
    db.execute("PRAGMA synchronous = OFF")
    shop_old.create(db)
    ids = [shop_old.add_ticket(db, f"A{i}", t) for i, t in enumerate(texts, 1)]
    box = sqlite3.connect(path, isolation_level=None, timeout=0)
    box.execute("PRAGMA synchronous = OFF")
    return db, box, ids

def readable(text):
    try:
        return true_parse(text)
    except ValueError:
        return None

def disagreement(db):
    """The rule that must hold at every moment."""
    for i, text, cents, currency in db.execute("SELECT id, price, amount_cents, currency FROM ticket"):
        if cents is not None and (cents, currency) != readable(text):
            return f"ticket {i} says {text!r} but the number is {(cents, currency)}"

def finish(db, size=3, limit=500):
    for _i in range(limit):
        if backfill.backfill_batch(db, size) == 0:
            return None
    return f"after {limit} batches backfill_batch still does not return 0"

def complete(db):
    """After the last batch: everything converted or listed, and nothing else."""
    rows = db.execute("SELECT id, price, amount_cents, currency FROM ticket ORDER BY id").fetchall()
    bad = [r[0] for r in rows if readable(r[1]) is None]
    if list(backfill.problems(db)) != bad:
        return f"problems are {backfill.problems(db)}, expected {bad}"
    for i, text, cents, currency in rows:
        if i not in bad and (cents, currency) != true_parse(text):
            return f"ticket {i} with {text!r} has {(cents, currency)}"
    if backfill.ready(db) is not True:
        return f"ready returned {backfill.ready(db)}"
'''

lab(
    id="E06-X06", slot="transfer", title="Change the price column while tickets are on sale", family="e06-online-backfill", skill="schema-evolution", minutes=110,
    objective="Convert a column in small batches while an old and a new program keep writing to the same table, without ever showing a wrong value.",
    ticket="""
    A theatre stores ticket prices as text, "12.50 EUR". The new web shop needs a number and a currency. The festival has begun, so the box office cannot close and its program cannot be changed before Sunday. It keeps selling and repricing through its own connection while the web shop is already live.

    A trial run took one long transaction. The box office was blocked for four minutes, one ticket marked "free" stopped everything, and tickets repriced during the run showed the old amount in the web shop. Write the four functions in `backfill.py` to the contract at the top of that file. The most important rule: a missing number is acceptable, because the web shop then reads the text. A wrong number is not. You may add tables, indexes and triggers. You cannot change either shop or `prices.py`. Always call `prices.parse` to read a price.
    """,
    files={"prices.py": PRICES, "shop_old.py": SHOP_OLD, "shop_new.py": SHOP_NEW, "backfill.py": BACKFILL_V0, "demo.py": r'''
"""Six tickets, two of them unusual, converted in batches of two."""
import sqlite3

import backfill
import shop_new
import shop_old

db = sqlite3.connect(":memory:", isolation_level=None)
shop_old.create(db)
for number, price in enumerate(["12.50 EUR", "8 EUR", "free", "30.00 CHF", "7.5 EUR", "12,00 EUR"], 1):
    shop_old.add_ticket(db, f"A{number}", price)
backfill.expand(db)
while not backfill.ready(db):
    print("handled", backfill.backfill_batch(db, 2), "problems so far", backfill.problems(db))
print([shop_new.price(db, ticket) for ticket in range(1, 7)])
'''},
    editable=["backfill.py"],
    visible=HARNESS + BACKFILL_CHECK + r'''
@case("a quiet theatre is converted in batches of 2")
def _():
    db, box, ids = theatre(["12.50 EUR", "8 EUR", "30.00 CHF", "7.5 EUR", "9.99 EUR"])
    backfill.expand(db)
    sizes = [backfill.backfill_batch(db, 2) for _i in range(4)]
    if sizes != [2, 2, 1, 0]:
        return f"the batches handled {sizes}, expected [2, 2, 1, 0]"
    return disagreement(db) or complete(db)

@case("a ticket without a readable price does not stop the others")
def _():
    db, box, ids = theatre(["12.50 EUR", "free", "8 EUR"])
    backfill.expand(db)
    return finish(db, 2) or complete(db)

@case("the box office reprices a converted ticket")
def _():
    db, box, ids = theatre(["12.50 EUR", "8 EUR"])
    backfill.expand(db)
    finish(db)
    shop_old.reprice(box, 1, "5.00 EUR")
    if shop_new.price(db, 1) != (500, "EUR"):
        return f"the web shop shows {shop_new.price(db, 1)} for a ticket that costs 5.00 EUR"
    return finish(db) or complete(db)

done()
''',
    heldout=HARNESS + BACKFILL_CHECK + r'''
@case("a batch never handles more than its size and ends its transaction")
def _():
    db, box, ids = theatre([f"{i}.00 EUR" for i in range(1, 12)])
    backfill.expand(db)
    count = "SELECT COUNT(*) FROM ticket WHERE amount_cents IS NOT NULL"
    for _i in range(20):
        before = db.execute(count).fetchone()[0]
        n = backfill.backfill_batch(db, 3)
        now = db.execute(count).fetchone()[0]
        if now - before > 3 or n > 3 or n != now - before:
            return f"a batch of 3 converted {now - before} and returned {n}"
        if db.in_transaction:
            return "a transaction is still open after a batch"
        if n == 0:
            return complete(db)
    return "20 batches of 3 were not enough for 11 tickets"

@case("expand can be called twice and leaves the texts alone")
def _():
    db, box, ids = theatre(["12.5 EUR", "free"])
    backfill.expand(db)
    backfill.expand(db)
    finish(db)
    backfill.expand(db)
    if [shop_old.label(box, i) for i in ids] != ["A1: 12.5 EUR", "A2: free"]:
        return f"the box office now prints {[shop_old.label(box, i) for i in ids]}"
    return complete(db)

@case("tickets added by the box office after the last batch are found")
def _():
    db, box, ids = theatre(["1 EUR"])
    backfill.expand(db)
    finish(db)
    new = shop_old.add_ticket(box, "B1", "3.20 EUR")
    if backfill.ready(db) is not False:
        return "ready stayed True although a new ticket is not converted"
    if shop_new.price(db, new) != (320, "EUR"):
        return f"the web shop shows {shop_new.price(db, new)} for the new ticket"
    return finish(db) or complete(db)

@case("a repaired problem is looked at again, and a new problem is listed")
def _():
    db, box, ids = theatre(["free", "4 EUR", "gift"])
    backfill.expand(db)
    why = finish(db)
    if why or list(backfill.problems(db)) != [1, 3]:
        return why or f"problems are {backfill.problems(db)}"
    shop_old.reprice(box, 1, "2.00 EUR")
    shop_old.reprice(box, 2, "ask")
    shop_new.reprice(db, 3, 700, "EUR")
    if 1 in backfill.problems(db) or 3 in backfill.problems(db):
        return f"tickets with a new price are still listed: {backfill.problems(db)}"
    if shop_new.price(db, 2) is not None or shop_new.price(db, 3) != (700, "EUR"):
        return f"the web shop shows {shop_new.price(db, 2)} and {shop_new.price(db, 3)}"
    return finish(db) or complete(db)

@case("the box office reprices in the middle of a batch")
def _():
    for size in (1, 2, 5):
        db, box, ids = theatre(["1 EUR", "2 EUR", "3 EUR", "4 EUR"])
        backfill.expand(db)
        later = []
        def sale():
            for i in ids:
                try:
                    shop_old.reprice(box, i, f"{90 + i}.00 EUR")
                except sqlite3.OperationalError:       # locked out for a moment, so it tries again after the batch
                    later.append(i)
        hook[0] = sale
        backfill.backfill_batch(db, size)
        hook[0] = None
        why = disagreement(db)
        for i in later:
            shop_old.reprice(box, i, f"{90 + i}.00 EUR")
        why = why or disagreement(db) or finish(db) or complete(db)
        if why:
            return f"batch size {size}: {why}"
        if [shop_new.price(db, i) for i in ids] != [(9000 + 100 * i, "EUR") for i in ids]:
            return f"batch size {size}: the web shop shows {[shop_new.price(db, i) for i in ids]}"

@case("a batch that is stopped by an error can be continued")
def _():
    db, box, ids = theatre(["1 EUR", "2 EUR", "free", "4 EUR"])
    backfill.expand(db)
    def crash():
        raise KeyboardInterrupt("the operator pressed stop")
    backfill.backfill_batch(db, 1)
    hook[0] = crash
    try:
        backfill.backfill_batch(db, 3)
        return "the error never reached the caller"
    except KeyboardInterrupt:
        pass
    hook[0] = None
    if db.in_transaction:
        return "a transaction is still open"
    shop_old.reprice(box, 4, "44 EUR")
    return disagreement(db) or finish(db) or complete(db)

@case("a late batch costs about as much as an early one")
def _():
    db, box, ids = theatre([f"{i % 50}.00 EUR" for i in range(1, 1201)])
    backfill.expand(db)
    ticks = [0]
    def tick():
        ticks[0] += 1
        return 0
    costs = []
    for _i in range(30):
        ticks[0] = 0
        db.set_progress_handler(tick, 10)
        backfill.backfill_batch(db, 40)
        db.set_progress_handler(None, 0)
        costs.append(ticks[0])
    if costs[-1] > 3 * costs[0] + 50:
        return f"the first batch needed {costs[0]} units of work, the last one {costs[-1]}"
    return complete(db)

@case("40 random festival days, checked after every single step")
def _():
    texts = ["1 EUR", "2.5 EUR", "2.50 EUR", "free", "10.00 CHF", "7,00 EUR", " 3 EUR ", ""]
    for day in range(40):
        rng = random.Random(600 + day)
        db, box, ids = theatre([rng.choice(texts) for _i in range(rng.randint(0, 6))])
        backfill.expand(db)
        done_steps = []
        for _i in range(40):
            step = rng.choice(["old add", "new add", "old price", "old price", "new price", "batch", "batch"])
            if step == "old add":
                ids.append(shop_old.add_ticket(box, "X", rng.choice(texts)))
            elif step == "new add":
                ids.append(shop_new.add_ticket(db, "Y", rng.randint(0, 999), "EUR"))
            elif step == "batch":
                backfill.backfill_batch(db, rng.randint(1, 3))
            elif ids:
                i = rng.choice(ids)
                if step == "old price":
                    shop_old.reprice(box, i, rng.choice(texts))
                else:
                    cents = rng.choice([100, 250, 1000])
                    shop_new.reprice(db, i, cents, "EUR")
                    if shop_new.price(db, i) != (cents, "EUR"):
                        return f"day {day}: right after a web reprice to {cents} the shop shows {shop_new.price(db, i)}"
            done_steps.append(step)
            why = disagreement(db)
            if why:
                return f"day {day} after {done_steps[-3:]}: {why}"
        why = finish(db) or complete(db)
        if why:
            return f"day {day} at the end: {why}"

done()
''',
    solution={"backfill.py": BACKFILL_SOL},
    wrong=[
        ("converts only empty rows and never notices a later change by the box office", {"backfill.py": BACKFILL_NO_TRIGGER}),
        ("reads the batch before the transaction begins", {"backfill.py": BACKFILL_SOL.replace(
            '    db.execute("BEGIN IMMEDIATE")\n    try:\n        rows = db.execute(', '    rows = db.execute(').replace(
            '            (size,)).fetchall()\n        for ticket_id, text in rows:\n            try:\n                cents, currency = prices.parse(text)\n            except ValueError:\n',
            '            (size,)).fetchall()\n    readings = []\n    for ticket_id, text in rows:\n        try:\n            readings.append((ticket_id, prices.parse(text)))\n        except ValueError:\n            readings.append((ticket_id, None))\n    db.execute("BEGIN IMMEDIATE")\n    try:\n        for ticket_id, reading in readings:\n            if reading is None:\n').replace(
            "            else:\n                db.execute(\"UPDATE ticket SET amount_cents", "            else:\n                cents, currency = reading\n                db.execute(\"UPDATE ticket SET amount_cents")}),
        ("stores 0 for a price it cannot read", {"backfill.py": BACKFILL_SOL.replace(
            '                db.execute("INSERT OR IGNORE INTO price_problem VALUES (?)", (ticket_id,))\n                db.execute("DELETE FROM price_todo WHERE ticket_id = ?", (ticket_id,))',
            '                db.execute("UPDATE ticket SET amount_cents = 0, currency = \'EUR\' WHERE id = ?", (ticket_id,))\n                db.execute("INSERT OR IGNORE INTO price_problem VALUES (?)", (ticket_id,))')}),
    ],
    hints=[
        "Write the rule on paper: the number is empty, or it agrees with the text. Then list every statement in both shops that could break it.",
        "The box office cannot be changed, but the database can react to it. A trigger can empty the number when only the text changed.",
        "How does your trigger tell a box office update from a web shop update? Compare OLD and NEW for the amount as well.",
        "Between reading a text and writing its number, the box office may change the text. Begin the transaction before the read, with `BEGIN IMMEDIATE`, or check in the UPDATE that the text is still the same.",
        "A bad price must leave the set of open work, otherwise every batch sees it again. It must come back when somebody changes its text.",
        "Looking for empty numbers from the start of the table gets slower with every batch. A small table of ids that still need work, or a partial index, keeps the cost level.",
    ],
    notes="""
    This is expand and backfill with live writers. The invariant "empty or correct" is the whole design. It turns the race, the crash and the old program into one question: which statement can break it? The trigger protects converted rows from the box office. The lock, or a comparison of the old text in the UPDATE, protects the gap inside a batch.

    Alternatives that pass: a partial index `WHERE amount_cents IS NULL` with a list of problems, a "dirty" flag set by triggers, or a trigger that parses the text in SQL. Parsing in SQL duplicates the rules of `prices.py`, so ask how the two would be kept the same.

    The last step of such a change is not in the lab: after Sunday, when no program reads the text any more, drop the triggers and the column. Ask which evidence the learner would want before that step, because it is the one without a way back.
    """,
    dims=["requirements", "correctness", "reliability", "performance", "design"], prereqs=("E06-L04",),
    failure_injection="The box office writes between a batch's read and its write, unreadable prices, and an operator who stops a batch halfway.",
    recovery="Stop calling the batches. Both shops still work, because an empty number falls back to the text. Dropping the two columns and the triggers restores the old table.",
    change_request="From next season a price may have a discount code after the currency. Decide which programs must understand it first and in which order you release them.",
)

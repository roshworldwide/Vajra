"""E06 lab X05: migrate a populated database with duplicates and gaps."""
from authoring import lab
from strands.e05_harness import HARNESS

STORE = r'''
"""Opening the school's database, and the layout of version 1."""
import sqlite3


def connect(path):
    """Autocommit mode: a transaction exists only between BEGIN and COMMIT."""
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")
    return db


def create_v1(db, contacts, bookings):
    """contacts: (id, name, email, phone, created). bookings: (id, contact_id, lesson_day)."""
    db.execute("CREATE TABLE contacts (id INTEGER PRIMARY KEY, name TEXT, email TEXT, phone TEXT, created TEXT NOT NULL)")
    db.execute("CREATE TABLE bookings (id INTEGER PRIMARY KEY, contact_id INTEGER, lesson_day TEXT NOT NULL)")
    db.executemany("INSERT INTO contacts VALUES (?, ?, ?, ?, ?)", contacts)
    db.executemany("INSERT INTO bookings VALUES (?, ?, ?)", bookings)
    db.execute("PRAGMA user_version = 1")


SAMPLE_CONTACTS = [
    (1, "Ada Berg", "ada@post.example", None, "2024-02-01"),
    (2, "Bo", "", "555-20", "2024-03-10"),
    (4, "  ", " ADA@post.example ", "555-10", "2023-11-05"),
    (5, "Cem", None, None, "2025-01-01"),
]
SAMPLE_BOOKINGS = [
    (1, 1, "2026-05-01"), (2, 4, "2026-05-02"), (3, 2, "2026-05-02"), (4, 77, "2026-05-03"),
]
'''

OLD_APP = r'''
"""The reception's program. It cannot be updated before autumn."""


def card(db, contact_id):
    """(id, name, email, phone) of one contact, or None."""
    return db.execute("SELECT id, name, email, phone FROM contacts WHERE id = ?", (contact_id,)).fetchone()


def bookings_of(db, contact_id):
    """All bookings made under this contact id: (id, lesson_day)."""
    return db.execute("SELECT id, lesson_day FROM bookings WHERE contact_id = ? ORDER BY id", (contact_id,)).fetchall()
'''

NEW_APP = r'''
"""The new web program. It needs version 2."""


def find(db, email):
    """(id, name, phone, created) of the person with this email, or None."""
    return db.execute("SELECT id, name, phone, created FROM person WHERE email = ?", (email.strip().lower(),)).fetchone()


def schedule(db, person_id):
    """All bookings of a person: (id, lesson_day)."""
    return db.execute("SELECT id, lesson_day FROM booking WHERE person_id = ? ORDER BY lesson_day, id", (person_id,)).fetchall()


def add_person(db, name, email, phone, created):
    cursor = db.execute("INSERT INTO person (name, email, phone, created) VALUES (?, ?, ?, ?)", (name, email, phone, created))
    return cursor.lastrowid


def add_booking(db, person_id, lesson_day):
    return db.execute("INSERT INTO booking (person_id, lesson_day) VALUES (?, ?)", (person_id, lesson_day)).lastrowid
'''

MIGRATE_DOC = r'''
"""Moves the school's database from version 1 to version 2 and back.

upgrade(db)
  1. Contacts with the same email are one person. Capitals and spaces at the ends do
     not matter. A missing or blank email matches nobody.
  2. A person has the lowest of the contact ids. Name and phone are the first ones that
     are not blank, in the order of the ids, without spaces at the ends. If there is
     none, the name is "Unknown" and the phone is NULL. `created` is the earliest. The
     email is stored in small letters without spaces, or NULL.
  3. Every booking belongs to its person. A booking whose contact does not exist goes to
     booking_quarantine (id, contact_id, lesson_day). No booking disappears.
  4. old_app.py keeps working without changes: card() works for every old contact id and
     shows that id with the person's name, email and phone. bookings_of() returns what
     it returned before the upgrade.
  5. The database itself refuses a second person with the same email and a booking
     without an existing person.
  6. new_app.find and new_app.schedule use an index.
  7. user_version becomes 2. It is all or nothing, also when it is stopped at any moment.
     On version 2 it does nothing.

downgrade(db)
  8. Every original contact and booking is back, exactly as it was. Edits made to an
     existing person after the upgrade are not carried back. The school accepts that.
  9. People and bookings added after the upgrade are kept as contacts and bookings. A
     booking id or contact id from version 1 never comes to mean something else. That
     includes a contact id which only a booking mentions.
 10. user_version becomes 1. All or nothing. On version 1 it does nothing.

The connection comes from store.connect.
"""
'''

MIGRATE_V0 = MIGRATE_DOC + r'''

def upgrade(db):
    db.executescript("""
        CREATE TABLE person (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT UNIQUE, phone TEXT, created TEXT NOT NULL);
        INSERT OR IGNORE INTO person SELECT id, name, email, phone, created FROM contacts;
        CREATE TABLE booking (id INTEGER PRIMARY KEY, person_id INTEGER NOT NULL, lesson_day TEXT NOT NULL);
        INSERT INTO booking SELECT id, contact_id, lesson_day FROM bookings;
        CREATE TABLE booking_quarantine (id INTEGER PRIMARY KEY, contact_id INTEGER, lesson_day TEXT NOT NULL);
        DROP TABLE contacts;
        DROP TABLE bookings;
        PRAGMA user_version = 2;
    """)


def downgrade(db):
    raise RuntimeError("there is no way back yet")
'''

MIGRATE_SOL = MIGRATE_DOC + r'''
from contextlib import contextmanager


@contextmanager
def all_or_nothing(db):
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise


def version(db):
    return db.execute("PRAGMA user_version").fetchone()[0]


V2_TABLES = [
    # AUTOINCREMENT never hands out an id again, once the counter has passed it.
    """CREATE TABLE person (
        id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE, phone TEXT, created TEXT NOT NULL)""",
    "CREATE TABLE contact_person (contact_id INTEGER PRIMARY KEY, person_id INTEGER NOT NULL REFERENCES person(id))",
    """CREATE TABLE booking (
        id INTEGER PRIMARY KEY AUTOINCREMENT, person_id INTEGER NOT NULL REFERENCES person(id),
        lesson_day TEXT NOT NULL, old_contact_id INTEGER)""",
    "CREATE INDEX booking_person ON booking (person_id, lesson_day)",
    "CREATE TABLE booking_quarantine (id INTEGER PRIMARY KEY, contact_id INTEGER, lesson_day TEXT NOT NULL)",
    """CREATE VIEW contacts AS
        SELECT m.contact_id AS id, p.name, p.email, p.phone, p.created
        FROM contact_person AS m JOIN person AS p ON p.id = m.person_id""",
    """CREATE VIEW bookings AS
        SELECT id, COALESCE(old_contact_id, person_id) AS contact_id, lesson_day FROM booking""",
]


def clean(text):
    return (text or "").strip()


def merged_people(contacts):
    """Group contacts into people. Returns (people, contact id -> person id)."""
    groups = {}
    for contact in contacts:
        email = clean(contact[2]).lower()
        groups.setdefault(email or ("no email", contact[0]), []).append(contact)
    people, person_of = [], {}
    for key, group in groups.items():
        person_id = group[0][0]
        name = next((clean(c[1]) for c in group if clean(c[1])), "Unknown")
        phone = next((clean(c[3]) for c in group if clean(c[3])), None)
        people.append((person_id, name, key if isinstance(key, str) else None, phone, min(c[4] for c in group)))
        person_of.update((c[0], person_id) for c in group)
    return people, person_of


def reserve_ids(db, table, highest):
    """Make sure that new rows get an id above every id version 1 ever used."""
    if db.execute("UPDATE sqlite_sequence SET seq = max(seq, ?) WHERE name = ?", (highest, table)).rowcount == 0:
        db.execute("INSERT INTO sqlite_sequence (name, seq) VALUES (?, ?)", (table, highest))


def upgrade(db):
    if version(db) != 1:
        return
    with all_or_nothing(db):
        contacts = db.execute("SELECT id, name, email, phone, created FROM contacts ORDER BY id").fetchall()
        bookings = db.execute("SELECT id, contact_id, lesson_day FROM bookings ORDER BY id").fetchall()
        # The original rows stay in the file, so the way back needs no guessing.
        db.execute("ALTER TABLE contacts RENAME TO contacts_v1")
        db.execute("ALTER TABLE bookings RENAME TO bookings_v1")
        for statement in V2_TABLES:
            db.execute(statement)
        people, person_of = merged_people(contacts)
        db.executemany("INSERT INTO person (id, name, email, phone, created) VALUES (?, ?, ?, ?, ?)", people)
        db.executemany("INSERT INTO contact_person VALUES (?, ?)", person_of.items())
        for booking_id, contact_id, day in bookings:
            if contact_id in person_of:
                db.execute("INSERT INTO booking VALUES (?, ?, ?, ?)", (booking_id, person_of[contact_id], day, contact_id))
            else:
                db.execute("INSERT INTO booking_quarantine VALUES (?, ?, ?)", (booking_id, contact_id, day))
        used = [c[0] for c in contacts] + [b[1] for b in bookings if b[1] is not None]
        reserve_ids(db, "person", max(used, default=0))
        reserve_ids(db, "booking", max((b[0] for b in bookings), default=0))
        db.execute("PRAGMA user_version = 2")


def downgrade(db):
    if version(db) != 2:
        return
    with all_or_nothing(db):
        db.execute("DROP VIEW contacts")
        db.execute("DROP VIEW bookings")
        db.execute("ALTER TABLE contacts_v1 RENAME TO contacts")
        db.execute("ALTER TABLE bookings_v1 RENAME TO bookings")
        db.execute("""INSERT INTO contacts (id, name, email, phone, created)
                      SELECT id, name, email, phone, created FROM person
                      WHERE id NOT IN (SELECT person_id FROM contact_person)""")
        db.execute("""INSERT INTO bookings (id, contact_id, lesson_day)
                      SELECT id, person_id, lesson_day FROM booking WHERE old_contact_id IS NULL""")
        for table in ("booking", "booking_quarantine", "contact_person", "person"):
            db.execute(f"DROP TABLE {table}")
        db.execute("PRAGMA user_version = 1")
'''

MIGRATE_CHECK = r'''
import os, sqlite3, tempfile
store, old_app, new_app, migrate = use("store"), use("old_app"), use("new_app"), use("migrate")

def opened(contacts, bookings, path=":memory:"):
    db = store.connect(path)
    store.create_v1(db, contacts, bookings)
    return db

def v1_rows(db):
    return (db.execute("SELECT id, name, email, phone, created FROM contacts ORDER BY id").fetchall(),
            db.execute("SELECT id, contact_id, lesson_day FROM bookings ORDER BY id").fetchall())

def version(db):
    return db.execute("PRAGMA user_version").fetchone()[0]
'''

lab(
    id="E06-X05", slot="unassisted", title="One person, four contact cards", family="e06-duplicate-merge-migration", skill="schema-evolution", minutes=100,
    objective="Upgrade a populated database that contains duplicates, gaps and dangling references, keep an old reader working, and provide a tested way back.",
    ticket="""
    A language school stored a new contact card every time somebody booked by phone. One student now has four cards, some without a name, some with the email in capitals. A few bookings point to cards that somebody deleted by hand. The new web program needs one row per person.

    The first attempt in `migrate.py` ran on a copy of the data. Duplicate cards vanished, and their bookings pointed to nobody. The reception's old program stopped at once. When the laptop's battery died halfway, the file was neither version 1 nor version 2.

    Write `upgrade` and `downgrade` so that they follow the ten rules at the top of `migrate.py`. The old program cannot be changed before autumn, so both programs read the same file for months. If the new version disappoints, the school goes back and must not lose the bookings made in between.
    """,
    files={"store.py": STORE, "old_app.py": OLD_APP, "new_app.py": NEW_APP, "migrate.py": MIGRATE_V0, "demo.py": r'''
"""Upgrade the sample school and show what both programs see."""
import migrate
import new_app
import old_app
import store

db = store.connect(":memory:")
store.create_v1(db, store.SAMPLE_CONTACTS, store.SAMPLE_BOOKINGS)
migrate.upgrade(db)
print("new program:", new_app.find(db, "ada@post.example"))
for contact_id in (1, 2, 4, 5):
    print("old program:", old_app.card(db, contact_id), old_app.bookings_of(db, contact_id))
print("quarantine:", db.execute("SELECT * FROM booking_quarantine").fetchall())
'''},
    editable=["migrate.py"],
    visible=HARNESS + MIGRATE_CHECK + r'''
SC, SB = store.SAMPLE_CONTACTS, store.SAMPLE_BOOKINGS

@case("two cards with one email become one person")
def _():
    db = opened(SC, SB)
    migrate.upgrade(db)
    got = new_app.find(db, "ada@post.example")
    if got != (1, "Ada Berg", "555-10", "2023-11-05"):
        return f"expected (1, 'Ada Berg', '555-10', '2023-11-05'), got {got}"
    days = new_app.schedule(db, 1)
    if days != [(1, "2026-05-01"), (2, "2026-05-02")]:
        return f"this person has the bookings {days}"

@case("the reception's program still works for card 4")
def _():
    db = opened(SC, SB)
    migrate.upgrade(db)
    got = old_app.card(db, 4), old_app.bookings_of(db, 4)
    if got != ((4, "Ada Berg", "ada@post.example", "555-10"), [(2, "2026-05-02")]):
        return f"card and bookings are {got}"

@case("the booking without a card is in quarantine")
def _():
    db = opened(SC, SB)
    migrate.upgrade(db)
    got = db.execute("SELECT id, contact_id, lesson_day FROM booking_quarantine").fetchall()
    if got != [(4, 77, "2026-05-03")]:
        return f"quarantine holds {got}"

@case("the way back restores the original rows")
def _():
    db = opened(SC, SB)
    before = v1_rows(db)
    migrate.upgrade(db)
    migrate.downgrade(db)
    if v1_rows(db) != before or version(db) != 1:
        return f"version {version(db)}, rows {v1_rows(db)}"

done()
''',
    heldout=HARNESS + MIGRATE_CHECK + r'''
import random

SC, SB = store.SAMPLE_CONTACTS, store.SAMPLE_BOOKINGS

def school(seed):
    """A random school with many collisions."""
    rng = random.Random(seed)
    ids = sorted(rng.sample(range(1, 40), rng.randint(0, 12)))
    mails = ["a@x.example", "A@x.example", " a@X.example", "b@x.example", "B@X.EXAMPLE ", "c@x.example", "", "  ", None, None]
    contacts = [(i, rng.choice(["Ada", " Bo ", "", None, "  ", "Cem"]), rng.choice(mails), rng.choice([None, "", " 555-1 ", "555-2"]),
                 f"202{rng.randint(0, 5)}-0{rng.randint(1, 9)}-15") for i in ids]
    bookings = [(b, rng.choice([*ids, *ids, 41, 43, None] if ids else [41, None]), f"2026-06-{rng.randint(10, 28)}")
                for b in sorted(rng.sample(range(1, 60), rng.randint(0, 15)))]
    return contacts, bookings

def truth(contacts, bookings):
    """The rules, worked out card by card without any database."""
    def mail(c):
        return (c[2] or "").strip().lower()
    leader = {c[0]: min(o[0] for o in contacts if o is c or (mail(c) and mail(o) == mail(c))) for c in contacts}
    people = {}
    for pid in set(leader.values()):
        cards = [c for c in contacts if leader[c[0]] == pid]
        names = [c[1].strip() for c in cards if c[1] and c[1].strip()]
        phones = [c[3].strip() for c in cards if c[3] and c[3].strip()]
        people[pid] = (pid, names[0] if names else "Unknown", mail(cards[0]) or None, phones[0] if phones else None, min(c[4] for c in cards))
    return leader, people

@case("150 random schools follow rules 1 to 4")
def _():
    for seed in range(150):
        contacts, bookings = school(seed)
        leader, people = truth(contacts, bookings)
        db = opened(contacts, bookings)
        migrate.upgrade(db)
        got = {r[0]: r for r in db.execute("SELECT id, name, email, phone, created FROM person")}
        if got != people:
            wrong = [k for k in set(got) | set(people) if got.get(k) != people.get(k)][0]
            return f"school {seed}, person {wrong}: expected {people.get(wrong)}, got {got.get(wrong)}"
        placed = dict(db.execute("SELECT id, person_id FROM booking"))
        aside = {r[0]: r[1:] for r in db.execute("SELECT id, contact_id, lesson_day FROM booking_quarantine")}
        for b, c, day in bookings:
            if c in leader and placed.get(b) != leader[c]:
                return f"school {seed}: booking {b} belongs to person {placed.get(b)}, expected {leader[c]}"
            if c not in leader and aside.get(b) != (c, day):
                return f"school {seed}: booking {b} of unknown contact {c} is not in quarantine"
        if len(placed) + len(aside) != len(bookings):
            return f"school {seed}: {len(bookings)} bookings became {len(placed)} + {len(aside)}"
        for c in contacts:
            p = people[leader[c[0]]]
            if old_app.card(db, c[0]) != (c[0], p[1], p[2], p[3]):
                return f"school {seed}: old program shows card {c[0]} as {old_app.card(db, c[0])}"
            mine = [(b, d) for b, k, d in bookings if k == c[0]]
            if old_app.bookings_of(db, c[0]) != mine:
                return f"school {seed}: old program shows bookings {old_app.bookings_of(db, c[0])} for card {c[0]}, before it was {mine}"

@case("150 random schools come back exactly")
def _():
    for seed in range(150):
        db = opened(*school(seed))
        before = v1_rows(db)
        migrate.upgrade(db)
        migrate.downgrade(db)
        if v1_rows(db) != before or version(db) != 1:
            return f"school {seed}: the original rows are not back"
        db.execute("INSERT INTO contacts (name, email, phone, created) VALUES ('New', 'n@x.example', NULL, '2026-01-01')")
        migrate.upgrade(db)
        if new_app.find(db, "n@x.example") is None:
            return f"school {seed}: a second upgrade after the way back fails"

@case("the database refuses a duplicate email and a booking without a person")
def _():
    db = opened(SC, SB)
    migrate.upgrade(db)
    for what, action in (("second person with the same email", lambda: new_app.add_person(db, "X", "ada@post.example", None, "2026-01-01")),
                         ("booking for person 999", lambda: new_app.add_booking(db, 999, "2026-06-01"))):
        try:
            action()
        except sqlite3.IntegrityError:
            continue
        return f"the {what} was accepted"
    broken = db.execute("PRAGMA foreign_key_check").fetchall()
    if broken:
        return f"dangling references: {broken}"
    new_app.add_person(db, "No mail", None, None, "2026-01-01")
    new_app.add_person(db, "No mail either", None, None, "2026-01-01")

@case("both questions of the new program use an index")
def _():
    db = opened(SC, SB)
    migrate.upgrade(db)
    for name, action in (("find", lambda: new_app.find(db, "ada@post.example")), ("schedule", lambda: new_app.schedule(db, 1))):
        sent = []
        db.set_trace_callback(sent.append)
        action()
        db.set_trace_callback(None)
        lines = [r[3] for r in db.execute("EXPLAIN QUERY PLAN " + sent[0])]
        if any(x.startswith("SCAN") for x in lines) or not any("SEARCH" in x for x in lines):
            return f"the plan for {name} is {lines}"

@case("calling a step twice changes nothing")
def _():
    db = opened(SC, SB)
    migrate.downgrade(db)
    if version(db) != 1 or v1_rows(db) != (SC, SB):
        return "downgrade on version 1 changed something"
    migrate.upgrade(db)
    new_app.add_booking(db, 1, "2026-07-01")
    first = list(db.iterdump())
    migrate.upgrade(db)
    if list(db.iterdump()) != first:
        return "a second upgrade changed the file"

@case("work done after the upgrade survives the way back")
def _():
    # The highest card is a duplicate and the highest booking is in quarantine. Both ids look free in version 2.
    contacts = [(1, "Ada", "ada@x.example", None, "2024-01-01"), (2, "Bo", None, None, "2024-01-01"), (3, "A.", "ADA@x.example", None, "2024-01-01")]
    bookings = [(1, 3, "2026-05-01"), (2, 8, "2026-05-02")]
    db = opened(contacts, bookings)
    migrate.upgrade(db)
    dia = new_app.add_person(db, "Dia", "dia@x.example", "555-7", "2026-05-05")
    new_app.add_booking(db, dia, "2026-06-01")
    new_app.add_booking(db, 1, "2026-06-02")
    if old_app.card(db, 3) != (3, "Ada", "ada@x.example", None):
        return f"after adding a person, card 3 shows {old_app.card(db, 3)}"
    migrate.downgrade(db)
    c, b = v1_rows(db)
    if [r for r in c if r[0] in (1, 2, 3)] != contacts or [r for r in b if r[0] in (1, 2)] != bookings:
        return f"original rows changed: {c} {b}"
    new = [r for r in c if r[2] == "dia@x.example"]
    if len(c) != 4 or len(new) != 1 or new[0][1:] != ("Dia", "dia@x.example", "555-7", "2026-05-05"):
        return f"the new person came back as {new}, contacts are {c}"
    added = sorted((r[1], r[2]) for r in b if r[0] not in (1, 2))
    if len(b) != 4 or added != sorted([(new[0][0], "2026-06-01"), (1, "2026-06-02")]):
        return f"the new bookings came back as {added}"
    if new[0][0] == 8:
        return "the new person took id 8, so the dangling booking 2 now belongs to them"

def stopped_at_every_moment(step, start):
    """Interrupt `step` inside SQLite, throw the connection away, and look at the file."""
    folder = tempfile.mkdtemp()
    def attempt(stop_at):
        path = os.path.join(folder, f"{stop_at}.db")
        db = store.connect(path)
        start(db)
        before = "\n".join(db.iterdump()), version(db)
        count = [0]
        def tick():
            count[0] += 1
            return 1 if count[0] == stop_at else 0
        db.set_progress_handler(tick, 15)
        try:
            step(db)
            stopped = False
        except sqlite3.Error:
            stopped = True
        db.set_progress_handler(None, 0)
        inside = db.in_transaction
        db.close()
        again = store.connect(path)
        after = "\n".join(again.iterdump()), version(again)
        again.close()
        return count[0], stopped, inside, before == after
    total = attempt(-1)[0]
    if total < 5:
        return "the step did almost nothing"
    for stop_at in sorted({1 + (total - 1) * k // 45 for k in range(46)}):
        _n, stopped, inside, same = attempt(stop_at)
        if stopped and inside:
            return f"stopped at moment {stop_at} of {total}: a transaction is still open"
        if stopped and not same:
            return f"stopped at moment {stop_at} of {total}: the file is neither the old nor the new version"

@case("an upgrade stopped at any moment leaves version 1 untouched")
def _():
    return stopped_at_every_moment(migrate.upgrade, lambda db: store.create_v1(db, SC, SB))

@case("a downgrade stopped at any moment leaves version 2 untouched")
def _():
    def start(db):
        store.create_v1(db, SC, SB)
        migrate.upgrade(db)
        new_app.add_booking(db, new_app.add_person(db, "Dia", None, None, "2026-01-01"), "2026-06-01")
    return stopped_at_every_moment(migrate.downgrade, start)

done()
''',
    solution={"migrate.py": MIGRATE_SOL},
    wrong=[
        ("treats all missing emails as the same person", {"migrate.py": MIGRATE_SOL.replace('email or ("no email", contact[0])', "email").replace("key if isinstance(key, str) else None", "key or None")}),
        ("hands out ids that merged cards and quarantined bookings already used", {"migrate.py": MIGRATE_SOL.replace(" AUTOINCREMENT,", ",").replace(
            '        reserve_ids(db, "person", max(used, default=0))\n        reserve_ids(db, "booking", max((b[0] for b in bookings), default=0))\n', "")}),
        ("runs without one transaction around all steps", {"migrate.py": MIGRATE_SOL.replace('    db.execute("BEGIN IMMEDIATE")\n    try:\n        yield\n        db.execute("COMMIT")', "    try:\n        yield")}),
        ("forgets the index for a person's bookings", {"migrate.py": MIGRATE_SOL.replace('    "CREATE INDEX booking_person ON booking (person_id, lesson_day)",\n', "")}),
    ],
    hints=[
        "Do not delete the version 1 tables. Rename them. Then the way back copies nothing and guesses nothing.",
        "A view with the old name and the old columns keeps the old program working. You need a table that maps each old contact id to its person.",
        "Work out the groups in Python first: blank emails get a key of their own, for example the contact id.",
        "`executescript` commits any open transaction before it starts. Use `BEGIN IMMEDIATE`, single `execute` calls and `COMMIT`, and roll back on every error.",
        "Which ids look free in version 2 although version 1 used them? Think of a merged card with the highest id, and of a booking in quarantine.",
        "`INTEGER PRIMARY KEY AUTOINCREMENT` keeps its counter in the table `sqlite_sequence`. You can raise that counter.",
    ],
    notes="""
    The design that makes everything easier is *keep the original rows*. The downgrade is then two renames plus the rows added since. A solution that rebuilds the originals from the merged data cannot pass rule 8, because spaces, capitals and blank names are gone.

    The id trap in rule 9 is the hard part. After a merge, id 3 is free in `person` but still means a merged card for the reception. Reserving ids above the old maximum is the clean answer. Remapping new rows to fresh ids during the downgrade is also valid. The dangling booking for contact 8 shows a second form of the trap: a new contact must not adopt it.

    Accept triggers, extra columns or an additional history table. Ask for the rollout plan in words: upgrade, watch both programs, remove the views in autumn, delete the version 1 tables last. After that last step there is no downgrade, only a forward repair.
    """,
    dims=["requirements", "correctness", "reliability", "performance", "design"], prereqs=("E06-L04",),
    failure_injection="SQLite is interrupted at 46 moments of each step, the connection is dropped and the file is opened again.",
    recovery="Before the version 1 tables are deleted: downgrade. After that: a forward repair from the mapping table and a backup.",
    change_request="Two sisters share one email address and were merged. Design the smallest forward repair that splits them again and keeps both programs working.",
)

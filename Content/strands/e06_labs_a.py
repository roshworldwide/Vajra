"""E06 labs X01-X04: joins and constraints, plans, transaction tests."""
from authoring import lab
from strands.e05_harness import HARNESS

lab(
    id="E06-X01", slot="reading", title="What the loan desk's questions really ask", family="e06-join-null-reading", skill="relational-constraints", minutes=22,
    objective="Predict how many rows a join returns, what NULL does to counting and uniqueness, and which changes the database refuses.",
    ticket="""
    A sports club lends out equipment. Its committee got three numbers from the same database that do not fit together: five loans, six lines in the loan overview, and three "open" lines although only two items are out. Somebody suggested that the database is broken.

    It is not. Each query answers a slightly different question from the one the committee meant. Read the schema, the data and the queries. Work out each answer on paper, then run `desk.py` to compare. The goal is to explain every number to the committee without the word "bug".
    """,
    files={
        "schema.sql": r'''
CREATE TABLE member (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL,
    phone TEXT UNIQUE                      -- NULL means: we do not know it
);
CREATE TABLE item (
    id        INTEGER PRIMARY KEY,
    label     TEXT NOT NULL UNIQUE,
    daily_fee INTEGER NOT NULL CHECK (daily_fee >= 0)
);
CREATE TABLE loan (
    id          INTEGER PRIMARY KEY,
    member_id   INTEGER NOT NULL REFERENCES member(id),
    item_id     INTEGER NOT NULL REFERENCES item(id),
    days        INTEGER NOT NULL CHECK (days > 0),
    returned_on TEXT                       -- NULL means: still out
);
''',
        "data.sql": r'''
INSERT INTO member VALUES (1, 'Ada', '555-1'), (2, 'Bo', NULL), (3, 'Cem', NULL), (4, 'Dia', '555-4');
INSERT INTO item VALUES (1, 'kayak', 20), (2, 'helmet', 0), (3, 'tent', 15);
INSERT INTO loan VALUES
    (1, 1, 1, 2, '2026-05-03'),
    (2, 1, 2, 2, '2026-05-03'),
    (3, 2, 1, 1, NULL),
    (4, 2, 3, 3, NULL),
    (5, 4, 3, 1, '2026-05-09');
''',
        "queries.py": r'''
"""The three questions of the committee, as somebody once wrote them."""

LOANS_WITH_NAMES = """
    SELECT member.name, loan.id
    FROM member JOIN loan ON loan.member_id = member.id
"""

OVERVIEW = """
    SELECT member.name, loan.id
    FROM member LEFT JOIN loan ON loan.member_id = member.id
"""

OPEN_LOANS = """
    SELECT member.name, loan.id
    FROM member LEFT JOIN loan ON loan.member_id = member.id
    WHERE loan.returned_on IS NULL
"""

RETURN_COUNT = "SELECT COUNT(*), COUNT(returned_on) FROM loan"
''',
        "desk.py": r'''
"""Open the club's database in memory and print the answer to each question."""
import sqlite3
from pathlib import Path

import queries


def open_club():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(Path("schema.sql").read_text())
    db.executescript(Path("data.sql").read_text())
    return db


if __name__ == "__main__":
    club = open_club()
    for title in ("LOANS_WITH_NAMES", "OVERVIEW", "OPEN_LOANS", "RETURN_COUNT"):
        rows = club.execute(getattr(queries, title)).fetchall()
        print(f"{title}: {len(rows)} rows")
        for row in rows:
            print("   ", row)
''',
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "`phone` is UNIQUE, and Bo and Cem both have NULL. What happened when Cem was inserted?", "The row was accepted, because two unknown values do not count as equal",
         "NULL means unknown, and one unknown is not known to equal another. SQLite therefore allows many NULLs in a UNIQUE column. If a phone were required, the column would need NOT NULL as well.",
         ["The insert failed", "The row was accepted, because two unknown values do not count as equal", "Bo's row was replaced"]),
        ("q2", "How many rows does `LOANS_WITH_NAMES` return?", "5",
         "The inner join returns one row per matching pair, and each of the five loans matches exactly one member. Cem has no loan and does not appear.", ["3", "4", "5", "6"]),
        ("q3", "How many rows does `OVERVIEW` return?", "6",
         "A LEFT JOIN keeps every member. Cem has no match and appears once with NULL as the loan id. Five matches plus one makes six.", ["4", "5", "6", "20"]),
        ("q4", "What does `RETURN_COUNT` return?", "5 and 3",
         "`COUNT(*)` counts rows. `COUNT(returned_on)` counts rows where that column is not NULL. Two loans are still out.", ["5 and 5", "5 and 3", "3 and 3", "5 and 2"]),
        ("q5", "Two items are out, but `OPEN_LOANS` returns three rows. Who is on the extra row?", "Cem",
         "The LEFT JOIN gives Cem NULL in every loan column, and the test `returned_on IS NULL` cannot tell *still out* from *no loan at all*. An inner join asks the intended question.", ["Ada", "Bo", "Cem", "Dia"]),
        ("q6", "`desk.py` switches foreign keys on. What does `DELETE FROM item WHERE id = 2` do?", "It fails, because loan 2 still refers to the helmet",
         "The REFERENCES rule protects history. SQLite enforces it only when `PRAGMA foreign_keys = ON` was set on this connection. Without it the helmet disappears and loan 2 points to nothing.",
         ["It deletes the helmet and loan 2", "It deletes only the helmet", "It fails, because loan 2 still refers to the helmet"]),
    ],
    hints=[
        "Draw the member table and write each member's loan ids next to the name. One member stays empty.",
        "An inner join gives one row per pair that matches. A left join adds one row for each left row without a partner.",
        "NULL is not zero and not an empty text. Ask at each place: is this row counted, compared or skipped?",
        "For the open loans, look at the row of the member who never borrowed anything. What is `returned_on` there?",
    ],
    notes="""
    The common thread is that a query can be correct SQL and still answer another question. Q5 is the key item. A learner who answers it can explain why conditions on the right-hand table of a LEFT JOIN need care: put them into ON, or test the key, `loan.id IS NOT NULL`.

    Follow up by asking for one sentence per number for the committee. Good answers name the thing being counted: loans, members with their loans, and members who have no returned loan on that row.
    """,
    dims=["correctness", "communication"], prereqs=("E06-L01",),
)

GYM_HEAD = r'''
"""Members and visits of the climbing gym.

`db` is an open SQLite connection. Every function that changes something commits.
"""


def add_member(db, name):
    """Add a member and return the new id. Two people may have the same name."""
    cursor = db.execute("INSERT INTO member (name) VALUES (?)", (name,))
    db.commit()
    return cursor.lastrowid
'''

lab(
    id="E06-X02", slot="implement", title="Count the visits, including the zeros", family="e06-report-with-empty-groups", skill="relational-constraints", minutes=28,
    objective="Write one insert and one grouped query so that repeated scans change nothing and members without a visit still appear with a zero.",
    ticket="""
    A climbing gym scans a card at the door. Some members scan twice because the light turns green slowly, so the monthly list shows more visits than days in the month. The manager also wants to write to members who did not come at all, but those people are missing from the list.

    Write two functions in `gym.py`. `record_visit` stores at most one visit per member and day. `visits_in_month` returns every member with the number of visits in that month, also when it is 0. `add_member` is already there and shows how to pass a value to SQL. The table layout in `schema.sql` is fixed.
    """,
    files={
        "schema.sql": r'''
CREATE TABLE member (
    id   INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);
CREATE TABLE visit (
    member_id INTEGER NOT NULL REFERENCES member(id),
    day       TEXT NOT NULL,               -- for example 2026-03-31
    PRIMARY KEY (member_id, day)           -- one visit per member and day
);
''',
        "gym.py": GYM_HEAD + r'''

def record_visit(db, member_id, day):
    """Store a visit. Return True if it is new, False if that day was already stored.

    An unknown member must raise sqlite3.IntegrityError.
    """
    return False


def visits_in_month(db, month):
    """Return a list of (name, visits) for a month such as "2026-03".

    Every member has one entry, also with 0 visits. Most visits first.
    Members with the same number of visits are ordered by name.
    """
    return []
''',
        "demo.py": r'''
"""A small gym with three members."""
import sqlite3
from pathlib import Path

import gym


def open_gym(path=":memory:"):
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(Path("schema.sql").read_text())
    return db


if __name__ == "__main__":
    db = open_gym()
    ada, bo, cem = (gym.add_member(db, name) for name in ("Ada", "Bo", "Cem"))
    for member, day in ((ada, "2026-03-01"), (ada, "2026-03-01"), (ada, "2026-03-09"), (bo, "2026-04-01")):
        print("new visit" if gym.record_visit(db, member, day) else "already stored", member, day)
    print(gym.visits_in_month(db, "2026-03"))
''',
    },
    editable=["gym.py"],
    visible=HARNESS + r'''
demo, gym = use("demo"), use("gym")

@case("a new visit returns True and a second scan returns False")
def _():
    db = demo.open_gym()
    ada = gym.add_member(db, "Ada")
    got = [gym.record_visit(db, ada, "2026-03-01"), gym.record_visit(db, ada, "2026-03-01")]
    if got != [True, False]:
        return f"the two scans returned {got}"

@case("two members are counted and sorted")
def _():
    db = demo.open_gym()
    ada, bo = gym.add_member(db, "Ada"), gym.add_member(db, "Bo")
    for member, day in ((ada, "2026-03-01"), (bo, "2026-03-01"), (bo, "2026-03-02")):
        gym.record_visit(db, member, day)
    got = [tuple(r) for r in gym.visits_in_month(db, "2026-03")]
    if got != [("Bo", 2), ("Ada", 1)]:
        return f"expected [('Bo', 2), ('Ada', 1)], got {got}"

done()
''',
    heldout=HARNESS + r'''
import os, sqlite3, tempfile
demo, gym = use("demo"), use("gym")

def report(db, month):
    return [tuple(r) for r in gym.visits_in_month(db, month)]

@case("a member who never came is listed with 0")
def _():
    db = demo.open_gym()
    ada = gym.add_member(db, "Ada")
    gym.add_member(db, "Cem")
    gym.record_visit(db, ada, "2026-03-05")
    if report(db, "2026-03") != [("Ada", 1), ("Cem", 0)]:
        return f"got {report(db, '2026-03')}"

@case("a member who came only in another month is listed with 0")
def _():
    db = demo.open_gym()
    ada, bo = gym.add_member(db, "Ada"), gym.add_member(db, "Bo")
    for member, day in ((ada, "2026-03-31"), (bo, "2026-04-01"), (bo, "2026-02-28"), (bo, "2025-03-10")):
        gym.record_visit(db, member, day)
    if report(db, "2026-03") != [("Ada", 1), ("Bo", 0)]:
        return f"got {report(db, '2026-03')}"

@case("two members with the same name stay apart")
def _():
    db = demo.open_gym()
    a, b = gym.add_member(db, "Kim"), gym.add_member(db, "Kim")
    for member, day in ((a, "2026-03-01"), (a, "2026-03-02"), (b, "2026-03-01")):
        gym.record_visit(db, member, day)
    if report(db, "2026-03") != [("Kim", 2), ("Kim", 1)]:
        return f"got {report(db, '2026-03')}"

@case("equal counts are ordered by name")
def _():
    db = demo.open_gym()
    for name in ("Zoe", "Ada", "Mo"):
        gym.record_visit(db, gym.add_member(db, name), "2026-03-01")
    if report(db, "2026-03") != [("Ada", 1), ("Mo", 1), ("Zoe", 1)]:
        return f"got {report(db, '2026-03')}"

@case("an unknown member is refused")
def _():
    db = demo.open_gym()
    gym.add_member(db, "Ada")
    try:
        got = gym.record_visit(db, 999, "2026-03-01")
    except sqlite3.IntegrityError:
        db.rollback()
        n = db.execute("SELECT COUNT(*) FROM visit").fetchone()[0]
        return None if n == 0 else "a visit was stored for a member who does not exist"
    return f"no error, record_visit returned {got}"

@case("a name with an apostrophe works")
def _():
    db = demo.open_gym()
    gym.record_visit(db, gym.add_member(db, "O'Neil"), "2026-03-01")
    if report(db, "2026-03") != [("O'Neil", 1)]:
        return f"got {report(db, '2026-03')}"

@case("visits are still there after the program restarts")
def _():
    path = os.path.join(tempfile.mkdtemp(), "gym.db")
    db = demo.open_gym(path)
    ada = gym.add_member(db, "Ada")
    gym.record_visit(db, ada, "2026-03-01")
    db.close()
    again = sqlite3.connect(path)
    if again.execute("SELECT COUNT(*) FROM visit").fetchone()[0] != 1:
        return "the visit was never committed"

@case("an empty gym gives an empty list")
def _():
    got = gym.visits_in_month(demo.open_gym(), "2026-03")
    if list(got) != []:
        return f"got {got}"

done()
''',
    solution={"gym.py": GYM_HEAD + r'''

def record_visit(db, member_id, day):
    """Store a visit. Return True if it is new, False if that day was already stored.

    An unknown member must raise sqlite3.IntegrityError.
    """
    cursor = db.execute("INSERT OR IGNORE INTO visit (member_id, day) VALUES (?, ?)", (member_id, day))
    db.commit()
    return cursor.rowcount == 1


def visits_in_month(db, month):
    """Return a list of (name, visits) for a month such as "2026-03".

    The month test belongs to the join. In a WHERE it would remove the zeros.
    """
    return db.execute(
        """
        SELECT member.name, COUNT(visit.day) AS visits
        FROM member
        LEFT JOIN visit ON visit.member_id = member.id AND substr(visit.day, 1, 7) = ?
        GROUP BY member.id
        ORDER BY visits DESC, member.name
        """,
        (month,),
    ).fetchall()
'''},
    wrong=[
        ("puts the month test into WHERE, which removes the zeros", {"gym.py": GYM_HEAD + r'''

def record_visit(db, member_id, day):
    cursor = db.execute("INSERT OR IGNORE INTO visit VALUES (?, ?)", (member_id, day))
    db.commit()
    return cursor.rowcount == 1


def visits_in_month(db, month):
    return db.execute(
        "SELECT name, COUNT(day) FROM member LEFT JOIN visit ON member_id = id "
        "WHERE substr(day, 1, 7) = ? GROUP BY id ORDER BY COUNT(day) DESC, name", (month,)).fetchall()
'''}),
        ("counts rows, so an empty member gets 1", {"gym.py": GYM_HEAD + r'''

def record_visit(db, member_id, day):
    cursor = db.execute("INSERT OR IGNORE INTO visit VALUES (?, ?)", (member_id, day))
    db.commit()
    return cursor.rowcount == 1


def visits_in_month(db, month):
    return db.execute(
        "SELECT name, COUNT(*) FROM member LEFT JOIN visit ON member_id = id AND substr(day, 1, 7) = ? "
        "GROUP BY id ORDER BY COUNT(*) DESC, name", (month,)).fetchall()
'''}),
        ("groups by name, which merges two people", {"gym.py": GYM_HEAD + r'''

def record_visit(db, member_id, day):
    cursor = db.execute("INSERT OR IGNORE INTO visit VALUES (?, ?)", (member_id, day))
    db.commit()
    return cursor.rowcount == 1


def visits_in_month(db, month):
    return db.execute(
        "SELECT name, COUNT(day) AS n FROM member LEFT JOIN visit ON member_id = id AND substr(day, 1, 7) = ? "
        "GROUP BY name ORDER BY n DESC, name", (month,)).fetchall()
'''}),
    ],
    questions=[("p1", "A member has no visits. After `member LEFT JOIN visit`, how many rows does that member have, and what is `COUNT(visit.day)` for them?", "One row, and the count is 0",
                "The left join keeps the member on one row filled with NULL. `COUNT(column)` skips NULL, while `COUNT(*)` would count the row.",
                ["No row, and the count is 0", "One row, and the count is 0", "One row, and the count is 1"])],
    hints=[
        "Start with `record_visit`. The table already refuses a second visit on the same day. What would you like to happen instead of an error?",
        "`INSERT OR IGNORE` skips a row that breaks the primary key. `cursor.rowcount` tells you whether a row was added.",
        "For the report, begin with the table that must be complete: every member. Which kind of join keeps rows without a partner?",
        "Where does the month test go? In `WHERE` it also removes the rows filled with NULL. In `ON` it only decides which visits match.",
        "Group by the member's id, because names can repeat. Count a column of `visit`, not `*`.",
    ],
    notes="""
    The lab turns three reading-lab facts into code: a left join keeps the empty group, a condition in WHERE throws it out again, and `COUNT(*)` counts the NULL row. The uniqueness rule is already in the schema, so the best `record_visit` lets the database decide. A first `SELECT` followed by an `INSERT` also passes here, but it has a gap in which another door scanner could insert the same visit.

    Equally valid: a subquery per member, a range on the day (`>= '2026-03-01' AND < '2026-04-01'`), or `LIKE`. Doing the counting in Python passes as well. Ask what happens with 200,000 visits.
    """,
    dims=["requirements", "correctness"], prereqs=("E06-L01",),
    change_request="The manager now wants a list of members with no visit in the last three months. Which part of your query changes, and which part stays?",
)

SEED = r'''
"""Fills a database with 24,000 scans. The same every time, no randomness."""
import sqlite3
from pathlib import Path

DEPOTS = ["AMS", "BER", "CPH", "DUB", "EDI", "FRA", "GVA", "HEL"]


def rows():
    """300 scans per day for 80 days, spread over 8 depots."""
    from datetime import datetime, timedelta
    start = datetime(2026, 1, 10)
    for n in range(24_000):
        day, k = divmod(n, 300)
        moment = start + timedelta(days=day, seconds=k * 288 + k % 7)
        yield (f"PX{(n * 7919) % 6000:05}", DEPOTS[(n * 5 + n // 300) % 8], moment.isoformat(), "IN" if n % 3 else "OUT")


def extra_rows():
    """Real scanners sometimes send fractions of a second."""
    return [
        ("PX90001", "AMS", "2026-01-31T00:00:00", "IN"),
        ("PX90002", "AMS", "2026-01-31T23:59:59.750", "OUT"),
        ("PX90003", "AMS", "2026-02-01T00:00:00", "IN"),
    ]


def build(indexes=True):
    db = sqlite3.connect(":memory:")
    db.executescript(Path("schema.sql").read_text())
    db.executemany("INSERT INTO scan (parcel, depot, scanned_at, code) VALUES (?, ?, ?, ?)", [*rows(), *extra_rows()])
    if indexes:
        db.executescript(Path("indexes.sql").read_text())
    db.commit()
    return db
'''

QUERIES_V1 = r'''
"""The two questions the depots ask all day."""


def scans_on(db, depot, day):
    """All scans of one depot on one day, oldest first: (parcel, scanned_at, code)."""
    return db.execute(
        """
        SELECT parcel, scanned_at, code FROM scan
        WHERE depot = ? AND substr(scanned_at, 1, 10) = ?
        ORDER BY scanned_at, id
        """,
        (depot, day),
    ).fetchall()


def last_scan(db, parcel):
    """The newest scan of a parcel as (depot, scanned_at, code), or None.

    Staff type the number by hand, sometimes in small letters.
    """
    return db.execute(
        """
        SELECT depot, scanned_at, code FROM scan
        WHERE upper(parcel) = upper(?)
        ORDER BY scanned_at DESC, id DESC LIMIT 1
        """,
        (parcel,),
    ).fetchone()
'''

PLAN = r'''
"""Two ways to look at the cost of a query that do not depend on a clock."""


def explain(db, action):
    """Run action(db) and return SQLite's plan for every query it sent, one line each."""
    sent = []
    db.set_trace_callback(sent.append)
    try:
        action(db)
    finally:
        db.set_trace_callback(None)
    lines = []
    for sql in sent:
        if sql.lstrip().upper().startswith(("SELECT", "WITH")):
            lines += [row[3] for row in db.execute("EXPLAIN QUERY PLAN " + sql)]
    return lines


def work(db, action):
    """Run action(db) and return how many tens of SQLite's small internal steps it needed."""
    ticks = [0]

    def tick():
        ticks[0] += 1
        return 0

    db.set_progress_handler(tick, 10)
    try:
        action(db)
    finally:
        db.set_progress_handler(None, 0)
    return ticks[0]


if __name__ == "__main__":
    import queries
    import seed
    db = seed.build()
    for name, action in (
        ("scans_on", lambda d: queries.scans_on(d, "AMS", "2026-01-31")),
        ("last_scan", lambda d: queries.last_scan(d, "px00042")),
    ):
        print(f"{name}: {len(action(db) or [])} results or columns, work {work(db, action)}")
        for line in explain(db, action):
            print("   ", line)
'''

lab(
    id="E06-X03", slot="repair", title="The index nobody uses", family="e06-sargable-range-repair", skill="query-plans", minutes=40,
    objective="Read a query plan, change the query and the index together so that only the needed rows are visited, and prove that the answers stayed the same.",
    ticket="""
    Eight parcel depots open the same two screens all day: today's scans, and the last scan of one parcel. Both became slower every week and now take seconds. Last month somebody added an index on the time column. Nothing improved, and inserting got slower.

    Make both queries visit only the rows they need. You may change `queries.py` and `indexes.sql`. The answers must stay exactly the same, including scans at midnight and scans with fractions of a second. The scanners insert all day and every index makes each insert slower, so the table may have at most two indexes. Run `python3 plan.py` to see the plan and the amount of work. It counts SQLite's internal steps, so the number is the same on every computer. Parcel numbers are always stored in capital letters.
    """,
    files={
        "schema.sql": r'''
CREATE TABLE scan (
    id         INTEGER PRIMARY KEY,
    parcel     TEXT NOT NULL CHECK (parcel = upper(parcel)),
    depot      TEXT NOT NULL,
    scanned_at TEXT NOT NULL,        -- 2026-01-31T08:15:00, sometimes with .750 at the end
    code       TEXT NOT NULL
);
''',
        "indexes.sql": r'''
CREATE INDEX scan_time ON scan (scanned_at);
''',
        "seed.py": SEED, "queries.py": QUERIES_V1, "plan.py": PLAN,
    },
    editable=["queries.py", "indexes.sql"],
    visible=HARNESS + r'''
seed, queries, plan = use("seed"), use("queries"), use("plan")
db = seed.build()

@case("an ordinary day gives the same scans as before")
def _():
    got = [tuple(r) for r in queries.scans_on(db, "BER", "2026-02-10")]
    want = sorted((s, p, c) for p, d, s, c in seed.rows() if d == "BER" and s[:10] == "2026-02-10")
    if got != [(p, s, c) for s, p, c in want]:
        return f"expected {len(want)} scans in time order, got {len(got)}"

@case("neither query reads the whole table")
def _():
    lines = plan.explain(db, lambda d: queries.scans_on(d, "BER", "2026-02-10")) + plan.explain(db, lambda d: queries.last_scan(d, "PX00042"))
    scans = [x for x in lines if x.startswith("SCAN")]
    if scans:
        return f"the plan still says {scans}"

@case("at most two indexes")
def _():
    n = db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type = 'index' AND tbl_name = 'scan'").fetchone()[0]
    if n > 2:
        return f"the table has {n} indexes"

done()
''',
    heldout=HARNESS + r'''
seed, queries, plan = use("seed"), use("queries"), use("plan")
db = seed.build()
ALL = [*seed.rows(), *seed.extra_rows()]

def truth_day(depot, day):
    found = [(s, i, p, c) for i, (p, d, s, c) in enumerate(ALL) if d == depot and s[:10] == day]
    return [(p, s, c) for s, i, p, c in sorted(found)]

@case("midnight and fractions of a second are on the right day")
def _():
    for day in ("2026-01-30", "2026-01-31", "2026-02-01"):
        got = [tuple(r) for r in queries.scans_on(db, "AMS", day)]
        want = truth_day("AMS", day)
        if got != want:
            missing, extra = [r for r in want if r not in got], [r for r in got if r not in want]
            return f"{day}: missing {missing[:2]}, extra {extra[:2]}"

@case("every depot on 12 days, including the ends of months and an empty day")
def _():
    for depot in seed.DEPOTS:
        for day in ("2026-01-09", "2026-01-10", "2026-01-31", "2026-02-01", "2026-02-27", "2026-02-28", "2026-03-01", "2026-03-15", "2026-03-30", "2026-03-31", "2026-12-31", "2025-12-31"):
            if [tuple(r) for r in queries.scans_on(db, depot, day)] != truth_day(depot, day):
                return f"wrong answer for {depot} on {day}"

@case("the last scan is right for 200 parcels, typed in small letters")
def _():
    newest = {}
    for i, (p, d, s, c) in enumerate(ALL):
        if p not in newest or (s, i) > newest[p][0]:
            newest[p] = ((s, i), (d, s, c))
    for n in range(0, 6000, 30):
        p = f"PX{n:05}"
        got = queries.last_scan(db, p.lower())
        want = newest[p][1] if p in newest else None
        if (tuple(got) if got else None) != want:
            return f"{p}: expected {want}, got {got}"
    if queries.last_scan(db, "NOPE") is not None:
        return "an unknown parcel must give None"

@case("one day of one depot costs about as much as its rows")
def _():
    rows = len(queries.scans_on(db, "BER", "2026-02-10"))
    cost = plan.work(db, lambda d: queries.scans_on(d, "BER", "2026-02-10"))
    limit = 30 + 6 * rows
    if cost > limit:
        lines = plan.explain(db, lambda d: queries.scans_on(d, "BER", "2026-02-10"))
        return f"{rows} rows needed {cost} units of work, the limit is {limit}. The plan says {lines}"

@case("one parcel costs only a few steps")
def _():
    cost = plan.work(db, lambda d: queries.last_scan(d, "px00042"))
    if cost > 40:
        return f"{cost} units of work, the limit is 40. The plan says {plan.explain(db, lambda d: queries.last_scan(d, 'px00042'))}"

@case("at most two indexes, and new scans are still found")
def _():
    n = db.execute("SELECT COUNT(*) FROM sqlite_master WHERE type = 'index' AND tbl_name = 'scan'").fetchone()[0]
    if n > 2:
        return f"the table has {n} indexes"
    db.execute("INSERT INTO scan (parcel, depot, scanned_at, code) VALUES ('PX77777', 'HEL', '2026-06-01T10:00:00', 'IN')")
    if queries.last_scan(db, "PX77777") is None or len(queries.scans_on(db, "HEL", "2026-06-01")) != 1:
        return "a newly inserted scan is not found"

done()
''',
    solution={
        "indexes.sql": r'''
-- Equality first, then the range. The old index on the time alone is gone.
CREATE INDEX scan_depot_time ON scan (depot, scanned_at);
CREATE INDEX scan_parcel_time ON scan (parcel, scanned_at);
''',
        "queries.py": r'''
"""The two questions the depots ask all day."""
from datetime import date, timedelta


def scans_on(db, depot, day):
    """All scans of one depot on one day, oldest first: (parcel, scanned_at, code)."""
    next_day = (date.fromisoformat(day) + timedelta(days=1)).isoformat()
    return db.execute(
        """
        SELECT parcel, scanned_at, code FROM scan
        WHERE depot = ? AND scanned_at >= ? AND scanned_at < ?
        ORDER BY scanned_at, id
        """,
        (depot, day, next_day),
    ).fetchall()


def last_scan(db, parcel):
    """The newest scan of a parcel as (depot, scanned_at, code), or None.

    Stored numbers are in capitals, so only the typed value needs converting.
    """
    return db.execute(
        """
        SELECT depot, scanned_at, code FROM scan
        WHERE parcel = ?
        ORDER BY scanned_at DESC, id DESC LIMIT 1
        """,
        (parcel.upper(),),
    ).fetchone()
''',
    },
    wrong=[
        ("adds the right indexes but leaves the function around the time column", {
            "indexes.sql": "CREATE INDEX a ON scan (depot, scanned_at);\nCREATE INDEX b ON scan (parcel, scanned_at);\n",
            "queries.py": QUERIES_V1.replace("WHERE upper(parcel) = upper(?)", "WHERE parcel = upper(?)")}),
        ("ends the day at 23:59:59 and loses the last fraction of a second", {
            "indexes.sql": "CREATE INDEX a ON scan (depot, scanned_at);\nCREATE INDEX b ON scan (parcel, scanned_at);\n",
            "queries.py": QUERIES_V1.replace("WHERE upper(parcel) = upper(?)", "WHERE parcel = upper(?)").replace(
                "substr(scanned_at, 1, 10) = ?", "scanned_at BETWEEN ? AND ?").replace("(depot, day),", '(depot, day, day + "T23:59:59"),')}),
        ("indexes the depot only, so every scan of the depot is read", {
            "indexes.sql": "CREATE INDEX a ON scan (depot);\nCREATE INDEX b ON scan (parcel, scanned_at);\n",
            "queries.py": QUERIES_V1.replace("WHERE upper(parcel) = upper(?)", "WHERE parcel = upper(?)")}),
    ],
    questions=[("p1", "The table has an index on `scanned_at`, and the query tests `substr(scanned_at, 1, 10) = ?`. Why does the plan say SCAN?", "The index is sorted by the whole text, and the test asks about the result of a function",
                "SQLite can jump to a value or a range of the indexed column. It cannot know which column values give a certain `substr` without calculating it for every row.",
                ["The table is too small for an index", "The index is sorted by the whole text, and the test asks about the result of a function", "Text columns cannot be indexed"])],
    hints=[
        "Run `python3 plan.py`. SCAN means every row is visited. SEARCH means SQLite jumps to a part of an index.",
        "An index helps when the bare column is compared with a value. Which side of each comparison has a function around it?",
        "A day is a range: from the day itself up to, but not including, the next day. Texts in this format sort in time order.",
        "For `depot = ? AND scanned_at in a range`, the index should first group by the column with `=` and then be sorted by the column with the range.",
        "SEARCH alone is not proof. Compare the work with the number of rows returned. An index on the depot alone still reads 80 days.",
        "Do you still need the old index? Each one costs time on every insert.",
    ],
    notes="""
    Two changes have to happen together: the comparison must use the bare column, and the index must match it. With only the index, the plan improves from SCAN to SEARCH on the depot and still reads 80 days of rows. That is why the held-out check measures work and not the word SEARCH.

    The half-open range is the reliable form of "on this day". `BETWEEN … 23:59:59` loses the scan at 23:59:59.750. An index on the expression `substr(scanned_at, 1, 10)` is a valid alternative if the query uses the identical expression. A covering index that also contains `parcel` and `code` reads less, but makes each insert heavier.

    Ask the learner for the evidence they would put into the pull request: plan before and after, work before and after, and the same answers for the boundary days.
    """,
    dims=["correctness", "performance", "testing"], prereqs=("E06-L02",),
    failure_injection="Scans exactly at midnight and one at 23:59:59.750 on the last day of a month.",
    recovery="Dropping an index never changes data. If inserts become too slow, drop the newer index and the queries still give the same answers.",
    change_request="A manager wants all scans with code OUT per day over all depots. Decide whether this justifies a third index and how you would measure it.",
)

STOCK_DOC = r'''
"""Moving stock between two storage rooms.

move(db, item, source, target, qty) keeps this contract:

  * It moves `qty` pieces and adds exactly one line to `movement`.
  * If the target room never had the item, its stock line is created.
  * It raises ValueError, and changes nothing, if qty is not positive or the
    source room does not have enough.
  * It is all or nothing. If anything fails on the way, the error reaches the
    caller, stock and movement are as before, and no transaction stays open.

`db` is in autocommit mode: a transaction exists only between BEGIN and COMMIT.
"""
'''

ROOMS = r'''
"""A small stock room database and a connection that can fail on purpose."""
import sqlite3


def fresh_db():
    """Room A: 10 lamps and 3 chairs. Room B: 1 lamp. No chairs were ever in room B."""
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE stock (room TEXT, item TEXT, qty INTEGER NOT NULL, PRIMARY KEY (room, item))")
    db.execute("CREATE TABLE movement (id INTEGER PRIMARY KEY, item TEXT, source TEXT, target TEXT, qty INTEGER)")
    db.execute("INSERT INTO stock VALUES ('A', 'lamp', 10), ('A', 'chair', 3), ('B', 'lamp', 1)")
    return db


def picture(db):
    """Everything stored, as plain Python values that can be compared with ==."""
    stock = {(room, item): qty for room, item, qty in db.execute("SELECT room, item, qty FROM stock")}
    moves = db.execute("SELECT item, source, target, qty FROM movement ORDER BY id").fetchall()
    return stock, moves


class Flaky:
    """Passes everything on to `db`, but raises OSError instead of doing write number `fail_at`.

    INSERT, UPDATE, DELETE and COMMIT count as writes. The first one is number 1.
    """

    def __init__(self, db, fail_at):
        self.db = db
        self.fail_at = fail_at
        self.writes = 0

    def execute(self, sql, params=()):
        if sql.strip().upper().startswith(("INSERT", "UPDATE", "DELETE", "COMMIT")):
            self.writes += 1
            if self.writes == self.fail_at:
                raise OSError(f"simulated fault at write {self.fail_at}")
        return self.db.execute(sql, params)

    def __getattr__(self, name):
        return getattr(self.db, name)
'''

STOCK_MUTANTS = r'''
def make(fault=None):
    """A separately written `move`, with one fault switched on."""
    def move(db, item, source, target, qty):
        if qty <= 0 and fault != "accepts a negative quantity":
            raise ValueError("qty must be positive")
        db.execute("BEGIN IMMEDIATE")
        try:
            row = db.execute("SELECT qty FROM stock WHERE room = ? AND item = ?", (source, item)).fetchone()
            have = row[0] if row else 0
            if have < qty and fault != "lets the stock go below zero":
                if fault == "leaves a transaction open after a refusal":
                    raise KeyError("refused")
                raise ValueError(f"only {have} in {source}")
            if fault != "writes the movement line after the commit":
                db.execute("INSERT INTO movement (item, source, target, qty) VALUES (?, ?, ?, ?)", (item, source, target, qty))
            if fault == "commits halfway":
                db.execute("COMMIT")
                db.execute("BEGIN")
            if fault == "loses pieces when the target has no line yet":
                db.execute("UPDATE stock SET qty = qty + ? WHERE room = ? AND item = ?", (qty, target, item))
            else:
                db.execute("INSERT INTO stock VALUES (?, ?, ?) ON CONFLICT (room, item) DO UPDATE SET qty = qty + excluded.qty", (target, item, qty))
            db.execute("UPDATE stock SET qty = qty - ? WHERE room = ? AND item = ?", (qty, source, item))
            db.execute("COMMIT")
            if fault == "writes the movement line after the commit":
                db.execute("INSERT INTO movement (item, source, target, qty) VALUES (?, ?, ?, ?)", (item, source, target, qty))
        except KeyError:
            raise ValueError("refused")
        except Exception as e:
            if fault == "leaves a transaction open after an error" and not isinstance(e, ValueError):
                raise
            if db.in_transaction:
                db.execute("ROLLBACK")
            if fault == "hides the error from the caller" and not isinstance(e, ValueError):
                return None
            raise
    return move

def verdict(run, move):
    try:
        run(move)
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None
'''

lab(
    id="E06-X04", slot="testdesign", title="Prove that a move is all or nothing", family="e06-atomicity-tests", skill="transaction-boundaries", minutes=45,
    objective="Write tests that inject a fault at every write and show that neither half of a stock move can exist without the other.",
    ticket="""
    A furniture hire company moves stock between two rooms. In spring four lamps left room A and never arrived in room B, because the program stopped between two updates. The function was rewritten since then, and three contributors have offered "small clean-ups". The team wants tests before it accepts any of them.

    Write `run(move)` in `test_stock.py`. It receives a `move` function and must raise `AssertionError` if the function breaks the contract at the top of `stock.py`. `rooms.py` gives you a fresh database, a picture of everything stored, and `Flaky`, a connection that fails at the write you choose. Another correct version may use a different number of writes in a different order, so do not depend on either.
    """,
    files={
        "rooms.py": ROOMS,
        "stock.py": STOCK_DOC + r'''

def move(db, item, source, target, qty):
    if qty <= 0:
        raise ValueError("qty must be positive")
    db.execute("BEGIN IMMEDIATE")
    try:
        changed = db.execute(
            "UPDATE stock SET qty = qty - ? WHERE room = ? AND item = ? AND qty >= ?", (qty, source, item, qty)).rowcount
        if changed == 0:
            raise ValueError(f"not enough {item} in {source}")
        db.execute(
            "INSERT INTO stock VALUES (?, ?, ?) ON CONFLICT (room, item) DO UPDATE SET qty = qty + excluded.qty",
            (target, item, qty))
        db.execute("INSERT INTO movement (item, source, target, qty) VALUES (?, ?, ?, ?)", (item, source, target, qty))
        db.execute("COMMIT")
    except BaseException:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
''',
        "test_stock.py": r'''
"""Tests for the stock move. `run` receives a function with the contract of stock.move."""
from rooms import fresh_db, picture


def run(move):
    db = fresh_db()
    move(db, "lamp", "A", "B", 4)
    stock, moves = picture(db)
    assert stock[("A", "lamp")] == 6


if __name__ == "__main__":
    from stock import move
    run(move)
    print("the current version passes")
''',
    },
    editable=["test_stock.py"],
    visible=HARNESS + STOCK_MUTANTS + r'''
tests, stock = use("test_stock"), use("stock")

@case("your tests accept the current version")
def _():
    why = verdict(tests.run, stock.move)
    if why:
        return f"a correct version was rejected with {why}"

@case("your tests catch a version that commits halfway")
def _():
    if verdict(tests.run, make("commits halfway")) is None:
        return "the tests passed, so no fault was injected between its two halves"

done()
''',
    heldout=HARNESS + STOCK_MUTANTS + r'''
tests, stock = use("test_stock"), use("stock")

@case("accepts the current version")
def _():
    why = verdict(tests.run, stock.move)
    if why:
        return why

@case("accepts another correct version with a different order of writes")
def _():
    why = verdict(tests.run, make())
    if why:
        return f"rejected with {why}"

for fault in ("commits halfway", "writes the movement line after the commit", "hides the error from the caller",
              "leaves a transaction open after an error", "leaves a transaction open after a refusal",
              "lets the stock go below zero", "accepts a negative quantity", "loses pieces when the target has no line yet"):
    @case(f"rejects a version that {fault}")
    def _():
        if verdict(tests.run, make(fault)) is None:
            return "every test passed on this broken version"

done()
''',
    solution={"test_stock.py": r'''
"""Tests for the stock move. `run` receives a function with the contract of stock.move."""
from rooms import Flaky, fresh_db, picture


def moves_and_records(move):
    db = fresh_db()
    move(db, "lamp", "A", "B", 4)
    stock, moves = picture(db)
    assert stock == {("A", "lamp"): 6, ("B", "lamp"): 5, ("A", "chair"): 3}, stock
    assert moves == [("lamp", "A", "B", 4)], moves
    assert not db.in_transaction, "a transaction is still open after success"


def creates_the_target_line(move):
    db = fresh_db()
    move(db, "chair", "A", "B", 3)
    stock, _ = picture(db)
    assert stock[("A", "chair")] == 0 and stock.get(("B", "chair")) == 3, stock


def refuses_and_changes_nothing(move):
    for item, source, qty in (("lamp", "A", 11), ("chair", "B", 1), ("lamp", "A", 0), ("lamp", "A", -2)):
        db = fresh_db()
        before = picture(db)
        try:
            move(db, item, source, "C", qty)
        except ValueError:
            pass
        else:
            raise AssertionError(f"moving {qty} {item} from {source} must be refused")
        assert picture(db) == before, f"a refusal changed the data: {item} {qty}"
        assert not db.in_transaction, "a refusal left a transaction open"


def survives_a_fault_at_every_write(move):
    """Fail at write 1, 2, 3 … until the move finishes without reaching the fault."""
    for fail_at in range(1, 20):
        db = fresh_db()
        before = picture(db)
        flaky = Flaky(db, fail_at)
        try:
            move(flaky, "lamp", "A", "B", 4)
        except OSError:
            assert not db.in_transaction, f"fault {fail_at} left a transaction open"
            assert picture(db) == before, f"fault {fail_at} left half a move"
        else:
            assert flaky.writes < fail_at, f"fault {fail_at} was hidden from the caller"
            assert fail_at > 1, "the move wrote nothing"
            return
    raise AssertionError("the move never finished")


def run(move):
    moves_and_records(move)
    creates_the_target_line(move)
    refuses_and_changes_nothing(move)
    survives_a_fault_at_every_write(move)


if __name__ == "__main__":
    from stock import move
    run(move)
    print("the current version passes")
'''},
    wrong=[
        ("injects one fault only, at the second write", {"test_stock.py": r'''
from rooms import Flaky, fresh_db, picture


def run(move):
    db = fresh_db()
    move(db, "lamp", "A", "B", 4)
    assert picture(db)[0][("B", "lamp")] == 5
    for fail_at in (2, 3):
        db = fresh_db()
        before = picture(db)
        try:
            move(Flaky(db, fail_at), "lamp", "A", "B", 4)
        except OSError:
            pass
        assert picture(db) == before
    db = fresh_db()
    try:
        move(db, "lamp", "A", "B", 11)
    except ValueError:
        return
    raise AssertionError("11 of 10 lamps moved")
'''}),
        ("counts the writes of the current version", {"test_stock.py": r'''
from rooms import Flaky, fresh_db, picture


def run(move):
    db = fresh_db()
    flaky = Flaky(db, 1)
    try:
        move(flaky, "lamp", "A", "B", 4)
    except OSError:
        pass
    assert picture(db)[1] == []
    for fail_at, partial in ((2, 10), (3, 10), (4, 10)):
        db = fresh_db()
        flaky = Flaky(db, fail_at)
        try:
            move(flaky, "lamp", "A", "B", 4)
        except OSError:
            pass
        assert picture(db)[0][("A", "lamp")] == partial
        assert not db.in_transaction
    db = fresh_db()
    move(db, "lamp", "A", "B", 4)
    assert picture(db)[1] == [("lamp", "A", "B", 4)]
'''}),
    ],
    hints=[
        "Turn each line of the contract into one small test function with its own fresh database.",
        "Take a `picture` before the call and compare after it. For a refusal and for a fault the two must be equal.",
        "You do not know how many writes a version uses. Fail at write 1, then 2, then 3, until one call finishes without reaching the fault.",
        "If the function returns normally although `Flaky` reached its fault, the error was hidden. `flaky.writes` tells you how far it got.",
        "After every failure also ask `db.in_transaction`. A transaction that stays open keeps other programs out.",
    ],
    notes="""
    The central pattern is the sweep: fail at write 1, 2, 3 … until the operation completes. It needs no knowledge of the implementation and finds partial states nobody thought of. Tests that fail at one chosen write are fragile and miss the movement line that is written after the commit.

    A hidden error is the most dangerous mutant, because the data is consistent and the caller reports success. The check for it is an `else` branch: no exception although the fault was reached. Watch for tests that only catch `Exception` broadly, since they accept the wrong kind of error.

    A strong extension is to compare totals: lamps in all rooms must always be 11.
    """,
    dims=["testing", "reliability"], prereqs=("E06-L03",),
    failure_injection="`Flaky` raises OSError instead of the chosen write, including COMMIT.",
    change_request="The company wants to move several items in one call. State what all or nothing means for the whole list and extend the sweep.",
)

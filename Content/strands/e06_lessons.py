"""E06 lessons: data, SQL, migration."""
from authoring import lesson

lesson(
    id="E06-L01", title="Let the table refuse nonsense", skill="relational-constraints", minutes=24,
    objective="Describe a small set of facts as tables with keys and constraints, and predict which rows a join returns, including rows without a partner.",
    retrieve=("A dictionary maps a name to a phone number. What happens when two people have the same name?",
              "The second one replaces the first. A key must be something that never repeats, so a name is a poor key."),
    first="""
    A library keeps two card boxes. One box has a card per reader: number 1 is Ada, number 2 is Bo. The other box has a card per loan: "reader 1, Dune". The loan card does not repeat Ada's address. It only gives the number.

    Each box is a **table**, each card a **row**, and the number that never repeats is the **primary key**. The reader number on a loan card is a **foreign key**: it points into the other box.

    Suppose somebody writes a loan for reader 9, and there is no reader 9. A paper box accepts that. A database can refuse it. Such a rule is a **constraint**. The picture stops working here: nobody reads all the cards one by one. You describe which rows you want, and the database finds a way to get them.
    """,
    build="""
    **Two tables**

    | reader.id | name | | loan.id | reader_id | book |
    |---|---|---|---|---|---|
    | 1 | Ada | | 1 | 1 | Dune |
    | 2 | Bo | | 2 | 1 | Emma |
    | 3 | Cem | | 3 | 2 | Dune |

    **Join** means: put a loan next to its reader, for every pair where `loan.reader_id = reader.id`. That gives 3 rows. Cem has no loan and is missing.

    **Left join** keeps every row of the left table. Cem appears once, and the loan columns are NULL. That gives 4 rows.

    **NULL** means "no value known". It is not 0 and not an empty text. `x = NULL` is never true, so you write `x IS NULL`. `COUNT(*)` counts rows, `COUNT(book)` counts rows where `book` is not NULL.

    **How to choose constraints:**

    1. Which column identifies a row? Make it the primary key.
    2. Which columns must always be filled? `NOT NULL`.
    3. Which combination may appear only once? `UNIQUE`.
    4. Which column points to another table? `REFERENCES`.
    5. Which values make no sense? `CHECK`.

    **Invariant:** after every accepted change, all constraints hold. A change that breaks one is refused as a whole.
    """,
    reason="""
    **Why rules in the database and not only in the program?** Several programs, scripts and people write to the same file. A check in one program protects only that program. Also, "look first, then insert" has a gap between the two steps, where another program can insert the same value. `UNIQUE` has no such gap.

    **Correct counting.** A grouped query over a left join gives every reader one group. `COUNT(loan.id)` in Cem's group is 0, because the only row has NULL there. `COUNT(*)` would give 1.

    **Edge cases.** In SQLite a `UNIQUE` column accepts many NULLs, because two unknown values are not known to be equal. And SQLite checks foreign keys only after `PRAGMA foreign_keys = ON`, on every connection.

    **Cost.** A constraint costs a lookup on each insert. `UNIQUE` builds an index, which also makes searches on that column fast. Joining n loans to readers through the primary key takes about n lookups of O(log m) each.

    **Alternative.** You could store loans inside the reader as a list. Reading one reader is then easy. "Who has Dune?" must look at everybody, and a book title that changes must be changed in many places.

    **Beyond Python.** The rules live in the file, so a program in C++ or Rust that opens the same database gets the same protection.
    """,
    code='''
    import sqlite3

    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("CREATE TABLE reader (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
    db.execute("""CREATE TABLE loan (
        id INTEGER PRIMARY KEY,
        reader_id INTEGER NOT NULL REFERENCES reader(id),
        book TEXT NOT NULL,
        UNIQUE (reader_id, book))""")
    db.executemany("INSERT INTO reader VALUES (?, ?)", [(1, "Ada"), (2, "Bo"), (3, "Cem")])
    db.executemany("INSERT INTO loan VALUES (?, ?, ?)", [(1, 1, "Dune"), (2, 1, "Emma"), (3, 2, "Dune")])

    for reader_id, book in [(9, "Dune"), (1, "Dune")]:
        try:
            db.execute("INSERT INTO loan (reader_id, book) VALUES (?, ?)", (reader_id, book))
        except sqlite3.IntegrityError as error:
            print("refused:", error)

    rows = db.execute("""
        SELECT reader.name, COUNT(loan.id)
        FROM reader LEFT JOIN loan ON loan.reader_id = reader.id
        GROUP BY reader.id""")
    for name, loans in rows:
        print(name, loans)
    ''',
    lines={
        4: "SQLite ignores REFERENCES until you switch it on. Without this line the loan for reader 9 is accepted.",
        8: "A loan must name a reader who exists. The check happens inside the database, for every program.",
        10: "One reader can borrow a book only once at a time. The pair must be unique, not each column alone.",
        16: "The `?` marks pass values separately from the SQL text. A title like O'Hara's then cannot change the meaning of the statement.",
        21: "Count a column of the right-hand table. `COUNT(*)` would give Cem one loan.",
        22: "LEFT JOIN keeps Cem. A plain JOIN would leave out exactly the person you may want to find.",
        23: "Group by the key. Two readers named Ada would otherwise become one line.",
    },
    predict=("Which numbers does the program print for Ada, Bo and Cem?", "2, 1 and 0. Both extra loans were refused, and the left join keeps Cem."),
    blanks=[(8, "REFERENCES reader(id)", "How does the table say that this number must exist in the other table?"), (22, "LEFT JOIN", "Which join keeps readers without a loan?")],
    mistake=('''
    import sqlite3

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE reader (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
    db.execute("CREATE TABLE loan (id INTEGER PRIMARY KEY, reader_id INTEGER NOT NULL REFERENCES reader(id), book TEXT NOT NULL)")
    db.executemany("INSERT INTO reader VALUES (?, ?)", [(1, "Ada"), (2, "Bo"), (3, "Cem")])
    db.executemany("INSERT INTO loan VALUES (?, ?, ?)", [(1, 1, "Dune"), (2, 1, "Emma"), (3, 2, "Dune")])

    for reader_id, book in [(9, "Dune"), (1, "Dune")]:
        db.execute("INSERT INTO loan (reader_id, book) VALUES (?, ?)", (reader_id, book))

    rows = db.execute("""
        SELECT reader.name, COUNT(*)
        FROM reader LEFT JOIN loan ON loan.reader_id = reader.id
        GROUP BY reader.id""")
    for name, loans in rows:
        print(name, loans)
    ''', "No insert is refused, Ada has 3 loans and Cem has 1.",
             "Switch foreign keys on, add the UNIQUE rule, and count `loan.id` instead of `*`."),
    checks=[
        ("A left join of 4 readers with 6 loans, where one reader has no loan. How many rows?", ["6", "7", "24"], 1, "Six matching pairs, plus one row for the reader without a loan."),
        ("Which test finds loans that have not been returned?", ["returned_on = NULL", "returned_on IS NULL", "returned_on = ''"], 1, "A comparison with NULL is never true. IS NULL is a test of its own."),
        ("Two programs check “is this email free?” and then insert. What guarantees one row per email?", ["Checking twice", "A UNIQUE constraint", "A faster computer"], 1, "Both programs can check before either inserts. The constraint is tested in the same step as the insert."),
    ],
    exit="E06-X02", transfer="E06-X06",
    card=("When does a row of the left table disappear in a JOIN, and how do you keep it?", "When it has no partner on the right. LEFT JOIN keeps it once, with NULL in the right-hand columns."),
    prereqs=("B01-L07",),
    glossary={"primary key": "the column that identifies one row", "foreign key": "a column that holds the key of a row in another table", "constraint": "a rule the database checks at every change"},
)

lesson(
    id="E06-L02", title="Ask the database how it will search", skill="query-plans", minutes=26,
    objective="Read a query plan, write a condition that an index can use, and show the improvement with a measure that does not depend on the clock.",
    retrieve=("You look for one name in a sorted list of 1,000,000 names. About how many comparisons does halving need?", "About 20, because 2²⁰ is a little more than 1,000,000. An unsorted list may need all of them."),
    first="""
    A phone book is sorted by family name. Finding "Okafor" takes seconds. Finding everybody whose *first* name is Mia means reading every page, although the book is sorted. The order helps only if you ask in that order.

    An **index** is such a sorted list next to the table. It holds the values of one or more columns and says where each row is. A query that can jump into the list does a **search**. One that reads everything does a **scan**.

    With 5,000 rows a scan touches 5,000 rows. A search touches a handful. SQLite tells you which one it will do if you ask with `EXPLAIN QUERY PLAN`. The picture stops working here: a printed book never changes. An index has to be updated at every insert, so each one makes writing slower.
    """,
    build="""
    **Table:** `visit(id, door, at)` with 5,000 rows, 5 doors and times such as `2026-03-01T08:15`.

    **Question:** all visits at door 3 on 1 March.

    | Attempt | Index | Condition on the time | Plan |
    |---|---|---|---|
    | 1 | none | `substr(at,1,10) = '2026-03-01'` | SCAN, all 5,000 rows |
    | 2 | (door, at) | `substr(at,1,10) = '2026-03-01'` | SEARCH by door, 1,000 rows |
    | 3 | (door, at) | `at >= '2026-03-01' AND at < '2026-03-02'` | SEARCH by door and time, only the day |

    In attempt 2 the index is sorted by the full time. The query asks about the *result of a function*. SQLite cannot know which times give that result, so it looks at every visit of the door.

    **Rules for a useful index:**

    1. Compare the bare column with a value. No function and no calculation around the column.
    2. Put the columns with `=` first, then the one column with a range.
    3. Write a day as a half-open range: from the start of the day, up to but not including the next day.
    4. Check the plan, then check the amount of work.

    **Invariant to protect:** the answer before and after is the same set of rows.
    """,
    reason="""
    **Why the order of columns matters.** In an index on (door, at), all rows of door 3 are neighbours, and inside that group they are sorted by time. So "door 3, this day" is one connected piece. In an index on (at, door) a day is one piece too, but it holds all five doors.

    **Cost.** A search finds the first row in O(log n) steps and then walks along k matching entries. A scan is O(n). With n = 5,000 the gain is small. With 50,000,000 it decides whether the screen opens.

    **When a scan is right.** If a query needs a large part of the table, jumping back and forth costs more than reading it once. A database may ignore your index for that reason.

    **Counterexample to a quick proof.** "The plan says SEARCH, so it is fast." Attempt 2 also says SEARCH and still reads 1,000 rows for a day that has 50. Look at what is inside the brackets, and count the work.

    **Measuring without a clock.** Times change with other programs and caches. SQLite can call you back every few internal steps, and that count is the same on every run.

    **Tradeoff.** Each index takes space and slows down every insert. Remove an index when no plan uses it.

    **Elsewhere.** A B-tree in Rust (`BTreeMap::range`) or a sorted C++ `std::map` with `lower_bound` answers the same kind of range question in memory. A Python `dict` cannot, because it has no order by key.
    """,
    code='''
    import sqlite3

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE visit (id INTEGER PRIMARY KEY, door INTEGER, at TEXT)")
    rows = [(n % 5, f"2026-03-{n // 250 + 1:02}T{n % 250 // 12:02}:{n % 12 * 5:02}") for n in range(5000)]
    db.executemany("INSERT INTO visit (door, at) VALUES (?, ?)", rows)

    BY_FUNCTION = "SELECT id FROM visit WHERE door = 3 AND substr(at, 1, 10) = '2026-03-01'"
    BY_RANGE = "SELECT id FROM visit WHERE door = 3 AND at >= '2026-03-01' AND at < '2026-03-02'"

    def report(title, sql):
        steps = [0]
        def count():
            steps[0] += 10
        plan = db.execute("EXPLAIN QUERY PLAN " + sql).fetchone()[3]
        db.set_progress_handler(count, 10)
        found = {row[0] for row in db.execute(sql)}
        db.set_progress_handler(None, 0)
        print(f"{title}: {len(found)} rows, {steps[0]} steps, {plan}")
        return found

    first = report("no index", BY_FUNCTION)
    db.execute("CREATE INDEX visit_door_at ON visit (door, at)")
    second = report("index, function", BY_FUNCTION)
    third = report("index, range", BY_RANGE)
    print("same answer:", first == second == third)
    ''',
    lines={
        8: "`substr` hides the column. The index is sorted by `at`, not by the first ten letters of `at`.",
        9: "The same question as a range. The end is the next day and is not included, so 23:59 and any fraction of a second still count.",
        15: "Column 3 of the plan is the readable text. Read the brackets: they name the columns used for the jump.",
        16: "SQLite calls `count` after every 10 internal steps. That gives a cost you can compare on any computer.",
        22: "Measure before you change anything. Without this line you could not show an improvement.",
        23: "The column with `=` comes first, then the column with the range.",
        26: "A faster query with a different answer is a bug, so compare the sets.",
    },
    predict=("After the index is created, does the query with `substr` read about 50, 1,000 or 5,000 rows?", "About 1,000: it jumps to door 3 and then has to test every visit of that door."),
    blanks=[(23, "(door, at)", "Equality first, then the range. Which order is that?"), (9, "at < '2026-03-02'", "Where does the day end, if the end is not included?")],
    mistake=('''
    import sqlite3

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE visit (id INTEGER PRIMARY KEY, door INTEGER, at TEXT)")
    rows = [(n % 5, f"2026-03-{n // 250 + 1:02}T{n % 250 // 12:02}:{n % 12 * 5:02}") for n in range(5000)]
    db.executemany("INSERT INTO visit (door, at) VALUES (?, ?)", rows)
    db.execute("CREATE INDEX visit_at ON visit (at)")
    sql = "SELECT id FROM visit WHERE door = 3 AND substr(at, 1, 10) = '2026-03-01'"
    print(db.execute("EXPLAIN QUERY PLAN " + sql).fetchone()[3])
    ''', "The plan still says SCAN. The index costs time at every insert and is never used.",
             "Compare the bare column with a range, and begin the index with the column that is tested with `=`."),
    checks=[
        ("Which condition can jump into an index on `email`?", ["lower(email) = 'a@x.example'", "email = 'a@x.example'", "email LIKE '%@x.example'"], 1,
         "Only the second compares the bare column with a known start. The third could begin with anything."),
        ("Queries filter `shop = ?` and `day >= ?`. Which index fits best?", ["(day, shop)", "(shop, day)", "(day)"], 1,
         "The rows of one shop become one block, sorted by day. The range is then one connected piece."),
        ("The plan says `SEARCH … (door=?)` but the query also has a range on the time. What does that tell you?", ["The range is not used for the jump", "The query is as fast as possible", "The index is broken"], 0,
         "The brackets list the columns used to jump. The time is tested afterwards, row by row."),
    ],
    exit="E06-X03", transfer="E06-X06",
    card=("An index exists, but the plan says SCAN. Name two likely causes.", "The column is inside a function or calculation, or the index starts with a column the query does not test with `=` or a range."),
    prereqs=("E06-L01",),
    glossary={"index": "a sorted copy of some columns that points to the rows", "query plan": "the database's own description of how it will find the rows"},
)

lesson(
    id="E06-L03", title="Half a transfer in the morning", skill="transaction-boundaries", minutes=25,
    objective="Investigate data that is half changed, find the commit that allowed it, and draw the transaction around everything that must be true together.",
    retrieve=("A save must survive a power cut at every step. What made that possible for a file?", "One final step that switches from the complete old version to the complete new one."),
    first="""
    Two piggy banks, A with 50 coins and B with 10. You move 20. That is two actions: take 20 out of A, put 20 into B. Between them the 20 coins are in your hand. If you are called away at that moment, A has 30, B has 10, and 20 coins are nowhere.

    A **transaction** makes the two actions one. Everything after `BEGIN` is provisional. `COMMIT` makes all of it real in one step. If the program dies before that, the database returns to the state before `BEGIN`. `ROLLBACK` asks for the same thing on purpose.

    The picture stops working here: a transaction protects only what is in the database. An email that you sent between the two actions stays sent.
    """,
    build="""
    **Report:** "In the morning A + B was 40 instead of 60."

    **Investigation.** Write down what must always be true: A + B = 60. Then list the writes and ask after each one: if the program ended here, would the rule hold?

    | Point | A | B | Sum | Safe to stop? |
    |---|---|---|---|---|
    | before | 50 | 10 | 60 | yes |
    | after the first UPDATE | 30 | 10 | 40 | no |
    | after the second UPDATE | 30 | 30 | 60 | yes |

    There may be no commit at a "no". The faulty program committed after each UPDATE, and it stopped at the middle line.

    **How to draw the border:**

    1. Name the rule that connects the rows.
    2. Put every write that touches the rule between one BEGIN and one COMMIT.
    3. Put the reads that decide about the writes inside too. "Is there enough?" is part of the transfer.
    4. On any error, roll back and pass the error on.
    5. Prove it: fail on purpose at write 1, 2, 3 … and check the rule each time.

    **Invariant:** at every commit the rule is true. So it is true in every state that anybody can see after a crash.
    """,
    reason="""
    **Why it works.** SQLite writes the old pages, or the new ones, into a second file first. When the program opens the database after a crash, it finds an unfinished transaction and discards it. The commit is one small step at the end, like the rename of a finished draft.

    **Isolation.** Other connections do not see your changes before COMMIT. SQLite lets one writer in at a time. `BEGIN IMMEDIATE` takes the writer's place at the start. A plain `BEGIN` takes it at the first write, and between your read and that write another connection may have changed the row.

    **Counterexample.** "I put try/except around it, so it is safe." An `except` does not run when the power fails. And one that hides the error is worse: the caller tells the customer that the transfer worked.

    **Cost.** Each commit waits for the disk. 1,000 inserts in one transaction are far faster than 1,000 commits. But a long transaction keeps other writers out, so do not wait for a person or a network inside one.

    **Limits.** Two databases, or a database and an email service, have no common COMMIT. That case needs a different design, which you will meet in distributed systems.

    **Languages.** Python's `sqlite3` may open transactions by itself. With `isolation_level=None` you write BEGIN and COMMIT yourself, so the borders are visible. Many Rust and C++ wrappers roll back when the transaction object goes out of scope without a commit.
    """,
    code='''
    import sqlite3

    def fresh():
        db = sqlite3.connect(":memory:", isolation_level=None)
        db.execute("CREATE TABLE bank (name TEXT PRIMARY KEY, coins INTEGER NOT NULL CHECK (coins >= 0))")
        db.execute("INSERT INTO bank VALUES ('A', 50), ('B', 10)")
        return db

    def move(db, amount, fail_after, together):
        writes = ["UPDATE bank SET coins = coins - ? WHERE name = 'A'", "UPDATE bank SET coins = coins + ? WHERE name = 'B'"]
        if together:
            db.execute("BEGIN IMMEDIATE")
        try:
            for number, sql in enumerate(writes):
                if number == fail_after:
                    raise OSError("the program stopped here")
                db.execute(sql, (amount,))
            if together:
                db.execute("COMMIT")
        except Exception:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise

    for together in (False, True):
        for fail_after in (0, 1, None):
            db = fresh()
            try:
                move(db, 20, fail_after, together)
            except OSError:
                pass
            coins = [row[0] for row in db.execute("SELECT coins FROM bank ORDER BY name")]
            print("one transaction" if together else "separate writes", "stop after", fail_after, coins, "sum", sum(coins))
    ''',
    lines={
        4: "`isolation_level=None` stops Python from opening transactions by itself. You see exactly where each one begins and ends.",
        12: "From here on nothing is final. IMMEDIATE also keeps other writers out from the first line.",
        16: "The fault is part of the test. Without it both versions look equally good.",
        19: "The one step that makes both writes real.",
        20: "Catch it to clean up, not to hide it. Line 23 passes the error on.",
        21: "Some errors end the transaction by themselves. Rolling back twice would raise a second error and hide the first.",
        26: "Try every stopping point: before the first write, between the writes, and no fault at all.",
    },
    predict=("Which of the six printed sums is not 60?", "Only one: separate writes, stopped after 1. A has 30 and B still has 10, so the sum is 40."),
    blanks=[(12, "BEGIN IMMEDIATE", "Which statement makes the following writes provisional?"), (22, "ROLLBACK", "How do you return to the state before the transaction?")],
    mistake=('''
    import sqlite3

    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE bank (name TEXT PRIMARY KEY, coins INTEGER NOT NULL)")
    db.execute("INSERT INTO bank VALUES ('A', 50), ('B', 10)")

    def move(amount):
        try:
            db.execute("UPDATE bank SET coins = coins - ? WHERE name = 'A'", (amount,))
            raise OSError("the program stopped here")
            db.execute("UPDATE bank SET coins = coins + ? WHERE name = 'B'", (amount,))
        except OSError:
            print("something went wrong, please try again")

    move(20)
    print(db.execute("SELECT * FROM bank").fetchall())
    ''', "The message sounds harmless, but 20 coins are gone. Trying again takes another 20.",
             "Put both updates between BEGIN and COMMIT, roll back in the `except`, and raise the error again."),
    checks=[
        ("Where must there be no COMMIT?", ["At a point where a rule that connects rows is false", "After the last write", "Before the first read"], 0, "A crash right after a commit leaves exactly that state on disk."),
        ("“Is there enough stock?” is read before BEGIN and the stock is reduced after it. What is the risk?", ["Another connection changes the stock in between", "The read is slower", "None"], 0, "The decision then rests on an old value. The read belongs inside the transaction."),
        ("Inside a transaction the program sends an email and then fails. What does ROLLBACK undo?", ["The email and the rows", "Only the rows", "Nothing"], 1, "The database can take back only its own changes."),
    ],
    exit="E06-X04", transfer="E06-X06",
    card=("How do you decide what belongs into one transaction?", "Name the rule that connects the rows. All writes that touch it, and the reads that decide about them, go between one BEGIN and one COMMIT."),
    prereqs=("E06-L01", "E05-L01"),
    glossary={"transaction": "a group of changes that become real together or not at all", "commit": "the step that makes a transaction final", "rollback": "return to the state before the transaction"},
)

lesson(
    id="E06-L04", title="Change the table while the old program still reads it", skill="schema-evolution", minutes=28,
    objective="Plan a schema change in steps that keep an old reader working, clean up duplicates and gaps by a written rule, and say after which step the way back is closed.",
    retrieve=("A transaction makes a change all or nothing. Can it make an old program understand a new table?", "No. It protects the data during the change. The programs that read the data are a separate problem."),
    first="""
    A shared address book has one column, `name`: "Ada Berg", "Bo Lund". You want `first` and `last` instead. Your program can be updated tonight. Your colleague's phone app reads `name` and will not be updated for two months.

    If you replace the column, the app breaks tonight. So do it in three moves. **Expand:** add the new columns and keep the old one. **Backfill:** fill the new columns from the old one. **Contract:** remove the old column, but only when nobody reads it any more.

    Between the first and the last move both programs work. A **view** can help. It is a stored query that looks like a table, so the old name can stay while the real table behind it changes. The picture stops working with "Madonna": one name, no last name. Real data never fits the new form completely, and you need a rule for each gap *before* you start.
    """,
    build="""
    **Input:** table `card(id, email, name)` with 4 rows. **Goal:** `person` with a unique email.

    | card | email | name | Decision |
    |---|---|---|---|
    | 1 | ada@x | Ada | becomes person 1 |
    | 2 | *(empty)* | Bo | person 2, email NULL |
    | 3 | ADA@x | *(empty)* | same email as card 1, merged into person 1 |
    | 4 | NULL | Cem | person 4. A missing email is no reason to merge with card 2 |

    **Plan:**

    1. **Look before you write.** Count duplicates, blanks and references that point nowhere.
    2. **Write the rules** in plain words and let somebody confirm them.
    3. In one transaction: rename the old table, create the new one, copy by the rules, and store which card became which person.
    4. Create a view with the old name and the old columns.
    5. Record the version, for example with `PRAGMA user_version = 2`.
    6. Check: number of cards = number of links, no card without a person, and the old query still answers.

    **Invariant:** every old id can still be looked up, and every original value still exists somewhere, until you decide to delete it.
    """,
    reason="""
    **Correct:** the link table has one row per card, so nothing disappeared, and the view joins through it, so card 3 answers with Ada's data. Everything is in one transaction, so a stop halfway leaves version 1.

    **Rollback or forward repair.** While the old table is still in the file, going back means renaming it. After it is deleted, or after new rows were written that version 1 cannot express, there is no way back. From then on you repair *forwards*: a new small migration that corrects the data. Say in the plan which step closes the door.

    **Cost.** The copy takes O(n) and blocks other writers for that time. For a small file that is fine. For a busy shop, split the backfill into short batches and make sure that writes of the old program in between are noticed.

    **Counterexample.** `INSERT OR IGNORE` looks like an elegant way to drop duplicates. It also drops the phone number that only the second card had, and tells nobody.

    **Limits.** No tool can decide whether two cards with one email are one person. Two sisters may share an address. A migration makes a business decision on every row, so keep the original.

    **Other languages.** The same three moves apply to a struct that is sent between programs. In Rust, serde needs a default for a missing new field, and in C++ you check a version number before you read the rest.
    """,
    code='''
    import sqlite3

    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE card (id INTEGER PRIMARY KEY, email TEXT, name TEXT)")
    db.execute("INSERT INTO card VALUES (1, 'ada@x', 'Ada'), (2, '', 'Bo'), (3, 'ADA@x', ''), (4, NULL, 'Cem')")

    def old_program(card_id):
        return db.execute("SELECT name FROM card WHERE id = ?", (card_id,)).fetchone()

    def upgrade():
        db.execute("BEGIN IMMEDIATE")
        db.execute("ALTER TABLE card RENAME TO card_v1")
        db.execute("CREATE TABLE person (id INTEGER PRIMARY KEY, email TEXT UNIQUE, name TEXT NOT NULL)")
        db.execute("CREATE TABLE card_person (card_id INTEGER PRIMARY KEY, person_id INTEGER NOT NULL)")
        owner = {}
        for card_id, email, name in db.execute("SELECT id, email, name FROM card_v1 ORDER BY id").fetchall():
            key = (email or "").strip().lower() or None
            if key is not None and key in owner:
                db.execute("INSERT INTO card_person VALUES (?, ?)", (card_id, owner[key]))
                continue
            owner[key] = card_id
            db.execute("INSERT INTO person VALUES (?, ?, ?)", (card_id, key, name or "Unknown"))
            db.execute("INSERT INTO card_person VALUES (?, ?)", (card_id, card_id))
        db.execute("""CREATE VIEW card AS SELECT card_id AS id, email, name
                      FROM card_person JOIN person ON person.id = card_person.person_id""")
        db.execute("PRAGMA user_version = 2")
        db.execute("COMMIT")

    print("before:", [old_program(n) for n in (1, 2, 3, 4)])
    upgrade()
    print("after: ", [old_program(n) for n in (1, 2, 3, 4)])
    print("people:", db.execute("SELECT * FROM person").fetchall())
    ''',
    lines={
        12: "Rename, do not delete. The original values are the only way back.",
        14: "This table remembers which card became which person. Without it card 3 would point to nothing.",
        17: "One written rule for equal emails: no spaces, small letters. Blank becomes None.",
        18: "Two missing emails are not equal. Without `key is not None`, Bo and Cem would become one person.",
        24: "The view has the old name and the old columns, so the old program needs no change.",
        26: "The version number is inside the transaction. It can never say 2 while the tables are half built.",
    },
    predict=("What does the old program show for card 3 before and after the upgrade?", "Before: an empty name. After: Ada, because card 3 now leads to person 1."),
    blanks=[(18, "key is not None", "What must be true before two emails may be compared?"), (12, "RENAME TO card_v1", "How do you keep the original rows?")],
    mistake=('''
    import sqlite3

    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE card (id INTEGER PRIMARY KEY, email TEXT, name TEXT)")
    db.execute("INSERT INTO card VALUES (1, 'ada@x', 'Ada'), (2, '', 'Bo'), (3, 'ADA@x', ''), (4, NULL, 'Cem')")
    db.execute("CREATE TABLE person (id INTEGER PRIMARY KEY, email TEXT UNIQUE, name TEXT NOT NULL)")
    db.execute("INSERT OR IGNORE INTO person SELECT id, lower(coalesce(email, '')), name FROM card")
    db.execute("DROP TABLE card")
    print("people:", db.execute("SELECT * FROM person").fetchall())
    ''', "Only Ada and Bo are left. Cem had no email, was treated as a duplicate of Bo, and is gone.",
             "Store a missing email as NULL, decide merges by a written rule, link every old id, and keep the original table."),
    checks=[
        ("Which move comes last in expand, backfill, contract?", ["Adding the new column", "Copying the values", "Removing the old column"], 2, "It is the only one that breaks an old reader, so it waits until none is left."),
        ("The upgrade is live for a week and new people were added. Why is “restore Friday's backup” a poor rollback?", ["The backup is too large", "It loses everything written since Friday", "Backups cannot be restored"], 1, "A way back must keep the new work, or it must be a forward repair."),
        ("Three cards have no email. What should the migration do?", ["Merge them into one person", "Keep three people with email NULL", "Delete them"], 1, "Unknown is not equal to unknown. Merging would invent a fact."),
    ],
    exit="E06-X05", transfer="E06-X06",
    card=("Name the three moves of a schema change that keeps an old reader working.", "Expand: add the new form. Backfill: copy by written rules. Contract: remove the old form when nobody reads it any more."),
    prereqs=("E06-L03",),
    glossary={"view": "a stored query that can be read like a table", "backfill": "filling a new column or table from existing data", "forward repair": "a new change that corrects data instead of going back"},
)

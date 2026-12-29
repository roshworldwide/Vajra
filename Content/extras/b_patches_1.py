"""Patch reviews 1 to 4. Each check prints PASS or FAIL lines and is run on the old and on the new code."""
import textwrap

HEAD = '''import sys
import module

failed = False


def check(name, test):
    """`test` returns None when all is well, or a text that says what is wrong."""
    global failed
    try:
        problem = test()
    except Exception as error:
        problem = f"{type(error).__name__}: {error}"
    failed = failed or problem is not None
    print(f"PASS {name}" if problem is None else f"FAIL {name}: {problem}")


def same(got, wanted):
    return None if got == wanted else f"got {got!r}, wanted {wanted!r}"

'''


def script(body):
    return HEAD + textwrap.dedent(body) + "\nsys.exit(1 if failed else 0)\n"


patches = [
    {
        "id": "patch-bookings-between", "title": "Bookings between two days", "good": False, "kind": "Wrong boundary",
        "request": """
        A boat rental wants a list for a period. Please add `bookings_between(bookings, first, last)`. It returns all bookings that start on the days from `first` to `last`, and both days count. `start` is a date with a time. The existing function stays as it is.
        """,
        "claim": """
        I added `bookings_between`. The two days are turned into points in time, so the comparison is exact. Both comparisons use `<=`, so the first and the last day are both included.
        """,
        "before": '''
        """Bookings of a small boat rental."""


        def bookings_on(bookings, day):
            """All bookings that start on `day`."""
            return [b for b in bookings if b["start"].date() == day]
        ''',
        "after": '''
        """Bookings of a small boat rental."""
        from datetime import datetime, time


        def bookings_on(bookings, day):
            """All bookings that start on `day`."""
            return [b for b in bookings if b["start"].date() == day]


        def bookings_between(bookings, first, last):
            """All bookings that start on the days `first` to `last`, both included."""
            begin = datetime.combine(first, time.min)
            end = datetime.combine(last, time.min)
            return [b for b in bookings if begin <= b["start"] <= end]
        ''',
        "check": script('''
        from datetime import date, datetime

        TIMES = ["2026-06-30 23:59", "2026-07-01 00:00", "2026-07-02 09:15", "2026-07-03 00:00", "2026-07-03 14:30", "2026-07-04 00:00"]
        BOOKINGS = [{"start": datetime.fromisoformat(t)} for t in TIMES]


        def period(first, last):
            return [str(b["start"])[:16] for b in module.bookings_between(BOOKINGS, date(2026, 7, first), date(2026, 7, last))]


        check("the first day counts from midnight", lambda: None if TIMES[1] in period(1, 3) and TIMES[0] not in period(1, 3) else "wrong start")
        check("an afternoon on the last day counts", lambda: None if TIMES[4] in period(1, 3) else f"{TIMES[4]} is missing")
        check("midnight after the last day does not count", lambda: None if TIMES[5] not in period(1, 3) else f"{TIMES[5]} is included")
        check("a period of one day agrees with bookings_on", lambda: same(
            period(3, 3), [str(b["start"])[:16] for b in module.bookings_on(BOOKINGS, date(2026, 7, 3))]))
        '''),
        "why": """
        `end` is midnight at the *beginning* of the last day. So the last day is included for exactly one moment. A booking at 14:30 on that day is missing, and a period of a single day is nearly always empty.

        The sentence about `<=` sounds convincing, because it answers another question. It is about the sign and not about the value of `end`.

        A repair is `end = datetime.combine(last + timedelta(days=1), time.min)` with `begin <= start < end`. Comparing `first <= b["start"].date() <= last` is shorter and just as good. Your first test for any period should be one booking in the afternoon of the last day.
        """,
        "unseen": """
        Write `visits_per_month(visits, year, month)` on paper. It counts the visits in one month, and each visit has a date with a time. Name the three moments you would test in February and December before you write a line.
        """,
    },
    {
        "id": "patch-member-order", "title": "Members in a chosen order", "good": True, "kind": "Sound, although it builds SQL text",
        "request": """
        The list of members should be sortable by name, by joining date or by points, highest points first. The choice comes from the address of the page, for example `?sort=points`. An unknown word must not cause an error. Old callers of `members(db, club)` must see what they see today.
        """,
        "claim": """
        `members` has a new optional argument `sort`. The word from the page never becomes part of the statement. It only selects one of three fixed pieces of text. Equal dates and equal points are ordered by name.
        """,
        "before": '''
        """Members of sports clubs."""


        def members(db, club):
            """Rows (name, joined, points) of one club, ordered by name."""
            return db.execute(
                "SELECT name, joined, points FROM members WHERE club = ? ORDER BY name", (club,)
            ).fetchall()
        ''',
        "after": '''
        """Members of sports clubs."""

        ORDERS = {
            "name": "name",
            "joined": "joined, name",
            "points": "points DESC, name",
        }


        def members(db, club, sort="name"):
            """Rows (name, joined, points) of one club. An unknown `sort` means: by name."""
            order = ORDERS.get(sort, ORDERS["name"])
            return db.execute(
                f"SELECT name, joined, points FROM members WHERE club = ? ORDER BY {order}", (club,)
            ).fetchall()
        ''',
        "check": script('''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE members (name TEXT, club TEXT, joined TEXT, points INTEGER)")
        db.executemany("INSERT INTO members VALUES (?, ?, ?, ?)", [
            ("Cleo", "rowing", "2024-05-01", 7), ("Abel", "rowing", "2025-01-09", 7), ("Bea", "rowing", "2024-05-01", 12), ("Zoe", "chess", "2020-01-01", 99)])


        def names(*sort):
            return [row[0] for row in module.members(db, "rowing", *sort)]


        def hostile():
            for word in ("name; DROP TABLE members", "(SELECT 1)", "points--", "", "NAME"):
                if names(word) != ["Abel", "Bea", "Cleo"]:
                    return f"{word!r} changed the order to {names(word)}"
            return same(db.execute("SELECT COUNT(*) FROM members").fetchone()[0], 4)


        check("old callers get the order by name", lambda: same(names(), ["Abel", "Bea", "Cleo"]))
        check("by joining date, then name", lambda: same(names("joined"), ["Bea", "Cleo", "Abel"]))
        check("highest points first, then name", lambda: same(names("points"), ["Bea", "Abel", "Cleo"]))
        check("unknown and hostile words mean by name", hostile)
        '''),
        "why": """
        A statement that is put together from text deserves suspicion, so it was right to look twice. The question is *whose* text it is. `order` can only be one of three pieces that stand in the program. The word from the page is a key for looking up, and nothing more.

        A placeholder would not help here. `ORDER BY ?` sorts by a constant value, not by the column with that name, so every row would be equal. A fixed table of allowed pieces is the usual way.

        `club` also comes from outside, and it is passed as a parameter. A reviewer could ask for a line in the log when an unknown word arrives. That is a wish and no reason to stop the change.
        """,
        "unseen": """
        A page offers the filters `active`, `left` and `all` for a list of members. Write down how you would turn the word from the page into the right `WHERE` clause. Then name one word for which your version must do nothing dangerous, and say what the user sees.
        """,
    },
    {
        "id": "patch-save-settings", "title": "Settings that survive a crash", "good": False, "kind": "Invented option",
        "request": """
        If the computer stops while the settings are being saved, the file is sometimes empty afterwards. Please change `save` so that after a crash either the old or the new settings are there, complete.
        """,
        "claim": """
        `save` now writes to a second file and then swaps it in with `os.replace`, which is atomic. With `fsync=True`, `os.replace` also waits until the data has reached the disk. This is the standard pattern.
        """,
        "before": '''
        """Settings of the app, stored as JSON."""
        import json


        def load(path):
            return json.loads(path.read_text())


        def save(path, settings):
            path.write_text(json.dumps(settings))
        ''',
        "after": '''
        """Settings of the app, stored as JSON."""
        import json
        import os


        def load(path):
            return json.loads(path.read_text())


        def save(path, settings):
            """After a crash the file holds either the old or the new settings."""
            temporary = path.with_name(path.name + ".new")
            temporary.write_text(json.dumps(settings))
            os.replace(temporary, path, fsync=True)
        ''',
        "check": script('''
        import pathlib, tempfile

        folder = tempfile.TemporaryDirectory()
        path = pathlib.Path(folder.name) / "settings.json"


        def round_trip():
            path.write_text('{"size": 1}')
            module.save(path, {"size": 14, "name": "Zoë"})
            return same(module.load(path), {"size": 14, "name": "Zoë"})


        def interrupted():
            """The computer stops after half of the text has been written."""
            path.write_text('{"size": 1}')
            whole = pathlib.Path.write_text

            def half(self, text, *rest, **more):
                whole(self, text[:len(text) // 2], *rest, **more)
                raise OSError("power is gone")

            pathlib.Path.write_text = half
            try:
                module.save(path, {"size": 14})
            except OSError:
                pass
            finally:
                pathlib.Path.write_text = whole
            return None if path.read_text() == '{"size": 1}' else f"the file now contains {path.read_text()!r}"


        check("saved settings can be loaded again", round_trip)
        check("a crash in the middle keeps the old settings", interrupted)
        '''),
        "why": """
        The plan is good, but the option does not exist. `os.replace` takes a source, a destination and two rarely used folder arguments. `fsync=True` raises a `TypeError`, so nothing can be saved at all. The second file stays behind, which makes the first look at the folder even more confusing.

        Invented options look right because they *should* exist. “This is the standard pattern” is a reason to look it up, and no replacement for it. `help(os.replace)` takes five seconds, and one real call takes less.

        The waiting is a separate step, before the swap: open the second file, write, `flush()`, `os.fsync(file.fileno())`, close, and then `os.replace(temporary, path)`. So this patch needs an edit of three lines and not a new idea.
        """,
        "unseen": """
        Choose one function of the standard library that you used this week. Write down its arguments from memory, with their default values. Then compare with `help(...)`. What would have happened if you had relied on your memory?
        """,
    },
    {
        "id": "patch-search-limit", "title": "At most ten results", "good": False, "kind": "Changed behaviour nobody asked for",
        "request": """
        Please add an optional argument `limit` to `search`, so that the start page can show the first ten results. Three other programs use `search`. For calls without `limit` nothing may change.
        """,
        "claim": """
        Done. `limit` is optional, so the change is backwards compatible. While I was there, I made the search ignore capital letters and moved notes with a match in the title to the top. This is what people expect from a search.
        """,
        "before": '''
        """Search in a list of notes."""


        def search(notes, text):
            """Titles of all notes that contain `text`, in the order of the notes."""
            return [n["title"] for n in notes if text in n["title"] or text in n["body"]]
        ''',
        "after": '''
        """Search in a list of notes."""


        def search(notes, text, limit=None):
            """Titles of the notes that contain `text`, best matches first."""
            text = text.lower()
            hits = [n for n in notes if text in n["title"].lower() or text in n["body"].lower()]
            hits.sort(key=lambda n: text not in n["title"].lower())
            titles = [n["title"] for n in hits]
            return titles if limit is None else titles[:limit]
        ''',
        "check": script('''
        NOTES = [
            {"title": "Monday", "body": "TODO call the plumber"},
            {"title": "Animals", "body": "The mastodon is extinct"},
            {"title": "TODO list", "body": "empty"},
            {"title": "Friday", "body": "TODO water the plants"},
        ]

        check("a call without limit keeps the order of the notes", lambda: same(module.search(NOTES, "TODO")[:1], ["Monday"]))
        check("a call without limit finds the same notes as before", lambda: same(sorted(module.search(NOTES, "TODO")), ["Friday", "Monday", "TODO list"]))
        check("limit cuts the list", lambda: same(len(module.search(NOTES, "TODO", limit=2)), 2))
        check("limit 0 gives an empty list", lambda: same(module.search(NOTES, "TODO", limit=0), []))
        '''),
        "why": """
        The argument `limit` is right. The two additions change every existing call. One of the three programs looks for the mark `TODO` in capitals, and it now also finds the *mastodon*. Another one takes the first result as the oldest note, and that is no longer true.

        “Optional argument” only means that old calls still run. Compatible means that they still give the same answers.

        Both ideas may be good. They belong into a proposal of their own, with an argument that switches them on. Accept the line with `limit`, and send the rest back. A phrase like “while I was there” in a description is a reason to read more slowly.
        """,
        "unseen": """
        A function `mean(values)` returns `0` for an empty list. Somebody asks you to add an argument `digits` for rounding, and you notice the strange `0`. Write the message in which you deliver the one change and mention the other.
        """,
    },
]

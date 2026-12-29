"""Patch reviews 5 to 8. The helper at the top is the same small check frame as in part 1."""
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
        "id": "patch-run-lengths", "title": "The last run is missing", "good": True, "kind": "Sound, although it looks odd",
        "request": '''
        `run_lengths(["a", "a", "b"])` returns `[("a", 2)]`. The last run is always missing. Please repair it. The lists come from a file format in which `None` is a normal value.
        ''',
        "claim": '''
        The loop now goes one step further, over a marker called `_END` that is equal to nothing else. When the marker arrives, the last run is written down like all the others. The marker itself never appears in the result. An empty list gives an empty list.
        ''',
        "before": '''
        """Run lengths for a simple file format."""


        def run_lengths(items):
            """[(value, length), ...] for equal neighbours."""
            runs = []
            count = 0
            for i, item in enumerate(items):
                if i > 0 and item != items[i - 1]:
                    runs.append((items[i - 1], count))
                    count = 0
                count += 1
            return runs
        ''',
        "after": '''
        """Run lengths for a simple file format."""

        _END = object()


        def run_lengths(items):
            """[(value, length), ...] for equal neighbours."""
            runs = []
            previous, count = _END, 0
            for item in [*items, _END]:
                if item != previous:
                    if count:
                        runs.append((previous, count))
                    previous, count = item, 0
                count += 1
            return runs
        ''',
        "check": script('''
        from itertools import groupby, product


        def against_groupby():
            """All lists with up to 7 entries from three values, compared with another method."""
            for length in range(8):
                for items in product(("a", "b", None), repeat=length):
                    wanted = [(value, len(list(group))) for value, group in groupby(items)]
                    got = module.run_lengths(list(items))
                    if got != wanted:
                        return f"{list(items)} gives {got}, wanted {wanted}"


        check("the example from the request", lambda: same(module.run_lengths(["a", "a", "b"]), [("a", 2), ("b", 1)]))
        check("an empty list", lambda: same(module.run_lengths([]), []))
        check("None is a normal value", lambda: same(module.run_lengths([None, None, 0]), [(None, 2), (0, 1)]))
        check("all 3,280 short lists agree with itertools.groupby", against_groupby)
        '''),
        "why": '''
        The odd parts are there for a reason. `_END` is a new object, so it is different from every value in the file, also from `None`. As the last element it forces the loop to write down the final run. As the first `previous` it says that nothing has been seen, and `if count` stops the empty run at the start.

        Follow the empty list: the only element is `_END`, it equals `previous`, nothing is added. Follow `["a"]`: at `a` nothing is written, at `_END` the pair `("a", 1)` is.

        The usual repair, one more `append` after the loop, works too and needs a special case for the empty list. If the code surprises you, ask for a comment. Surprise alone is no reason to reject. Test the two ends of the loop, and then decide.
        ''',
        "unseen": '''
        A log contains lines, and a line that begins with a space continues the entry above it. Write `entries(lines)`, which joins them. Decide on paper what happens at the end of the file, for an empty file, and when the very first line begins with a space.
        ''',
    },
    {
        "id": "patch-unique-tags", "title": "Shorter code for unique tags", "good": False, "kind": "Right answers, quadratic work",
        "request": '''
        `unique` is called once at the start of the app, with up to 200,000 tags. It works. Can you make it shorter and easier to read? The result must stay the same.
        ''',
        "claim": '''
        I removed the set, because the list already knows which tags are in it. One data structure instead of two, less memory, and three lines fewer. All existing tests pass, and the results are identical.
        ''',
        "before": '''
        """Tags of a photo library."""


        def unique(tags):
            """Each tag once, in the order of its first appearance."""
            seen = set()
            result = []
            for tag in tags:
                if tag not in seen:
                    seen.add(tag)
                    result.append(tag)
            return result
        ''',
        "after": '''
        """Tags of a photo library."""


        def unique(tags):
            """Each tag once, in the order of its first appearance."""
            result = []
            for tag in tags:
                if tag not in result:
                    result.append(tag)
            return result
        ''',
        "check": script('''
        class Tag:
            """A tag that counts how often it is compared with another one."""
            compared = 0

            def __init__(self, text):
                self.text = text

            def __hash__(self):
                return hash(self.text)

            def __eq__(self, other):
                Tag.compared += 1
                return self.text == other.text


        def work(n):
            Tag.compared = 0
            module.unique([Tag(i) for i in range(n)])
            return Tag.compared


        def growth():
            small, large = work(500), work(2000)
            return None if large <= 10 * 2000 else f"500 tags need {small:,} comparisons, 2,000 tags need {large:,}"


        check("keeps the first of each tag, in order", lambda: same(module.unique(["sea", "dog", "sea", "ice", "dog"]), ["sea", "dog", "ice"]))
        check("an empty list", lambda: same(module.unique([]), []))
        check("work grows in step with the number of tags", growth)
        '''),
        "why": '''
        Every sentence of the claim is true. What it leaves out is the cost. `tag not in result` walks through the list, and the list gets longer. Four times as many tags cause sixteen times as many comparisons. For 200,000 different tags that is about 20 billion, and the app would seem to hang at the start.

        The tests pass because they check answers on small lists. The number 200,000 was in the request, and a review has to bring the two together.

        There is a version that is short *and* keeps the work small: `list(dict.fromkeys(tags))`. A dictionary keeps the order in which its keys were added. So ask for this instead of refusing the wish for shorter code.
        ''',
        "unseen": '''
        Write `common(a, b)`: all values of list `a` that also occur in list `b`, in the order of `a`. Both lists may have 100,000 entries. Then write down one test for the answer and one that would notice if somebody made it slow.
        ''',
    },
    {
        "id": "patch-attachment-folder", "title": "Only files from the folder", "good": True, "kind": "Sound repair of a path check",
        "request": '''
        `attachment(root, name)` must only give out files from the folder `root`. Somebody noticed that `../files-private/key.txt` can be read, although there is a check. Subfolders such as `2026/plan.txt` must still work.
        ''',
        "claim": '''
        The old check compared text, and `/data/files-private` begins with the same letters as `/data/files`. The new code first works out the real path, including links, and then compares whole folder names with `is_relative_to`. This method exists since Python 3.9.
        ''',
        "before": '''
        """Gives out attachments of messages."""
        import os


        def attachment(root, name):
            """The content of the file `name` inside the folder `root`."""
            base = os.path.abspath(root)
            path = os.path.abspath(os.path.join(base, name))
            if not path.startswith(base):
                raise PermissionError(name)
            with open(path, "rb") as file:
                return file.read()
        ''',
        "after": '''
        """Gives out attachments of messages."""
        from pathlib import Path


        def attachment(root, name):
            """The content of the file `name` inside the folder `root`."""
            base = Path(root).resolve()
            path = (base / name).resolve()
            if not path.is_relative_to(base):
                raise PermissionError(name)
            return path.read_bytes()
        ''',
        "check": script('''
        import pathlib, tempfile

        area = tempfile.TemporaryDirectory()
        top = pathlib.Path(area.name)
        files, private = top / "files", top / "files-private"
        (files / "2026").mkdir(parents=True)
        private.mkdir()
        (files / "map.txt").write_text("map")
        (files / "2026" / "plan.txt").write_text("plan")
        (private / "key.txt").write_text("synthetic, not a real key")
        (top / "notes.txt").write_text("outside")
        (files / "shortcut").symlink_to(private / "key.txt")


        def refused(name):
            try:
                got = module.attachment(str(files), name)
            except PermissionError:
                return None
            return f"gave out {got!r}"


        check("a file in the folder", lambda: same(module.attachment(str(files), "map.txt"), b"map"))
        check("a file in a subfolder", lambda: same(module.attachment(str(files), "2026/plan.txt"), b"plan"))
        check("a detour that stays inside", lambda: same(module.attachment(str(files), "2026/../map.txt"), b"map"))
        check("one level up is refused", lambda: refused("../notes.txt"))
        check("a neighbour with a similar name is refused", lambda: refused("../files-private/key.txt"))
        check("a full path is refused", lambda: refused(str(top / "notes.txt")))
        check("a link that leads outside is refused", lambda: refused("shortcut"))
        '''),
        "why": '''
        Three details deserve a close look, and all three are right. `resolve()` follows links and removes `..` *before* the comparison. `is_relative_to` compares whole parts of the path, so `files-private` is not inside `files`. And if `name` is a full path, `base / name` is that path itself, which the comparison then refuses.

        The method really exists, and one call proves it. Trying it out is the right reflex after a patch with an invented option.

        One limit remains: between the check and the reading, somebody could exchange a file for a link. This needs a person who may write into the folder. Note it down, and decide whether it matters for this program. It does not make the patch worse than the old code.
        ''',
        "unseen": '''
        A program stores uploads under the name that the sender chose. List four names that could cause harm or confusion. For each one decide between refusing it and storing the file under a name of your own, and give a reason.
        ''',
    },
    {
        "id": "patch-points-total", "title": "Show the new total", "good": False, "kind": "Lost update",
        "request": '''
        After points have been added, the screen should show the new total. Please let `add_points` return it. Two desks use the same database at the same time.
        ''',
        "claim": '''
        `add_points` reads the old total, adds the points, writes the result and returns it. So the number on the screen is exactly the number that was stored. The database makes sure that no statement is interrupted.
        ''',
        "before": '''
        """Points of the members of a climbing hall."""


        def add_points(db, name, points):
            db.execute("UPDATE members SET points = points + ? WHERE name = ?", (points, name))
            db.commit()
        ''',
        "after": '''
        """Points of the members of a climbing hall."""


        def add_points(db, name, points):
            """Add points and return the new total."""
            old = db.execute("SELECT points FROM members WHERE name = ?", (name,)).fetchone()[0]
            new = old + points
            db.execute("UPDATE members SET points = ? WHERE name = ?", (new, name))
            db.commit()
            return new
        ''',
        "check": script('''
        import sqlite3


        def fresh():
            db = sqlite3.connect(":memory:")
            db.execute("CREATE TABLE members (name TEXT PRIMARY KEY, points INTEGER)")
            db.execute("INSERT INTO members VALUES ('Noor', 100)")
            db.commit()
            return db


        class DeskOne:
            """Passes statements on. Directly after its first one, desk two does its whole job."""

            def __init__(self, db, desk_two):
                self.db, self.desk_two = db, desk_two

            def execute(self, *statement):
                result = self.db.execute(*statement)
                if self.desk_two:
                    job, self.desk_two = self.desk_two, None
                    job()
                return result

            def commit(self):
                self.db.commit()


        def total(db):
            return db.execute("SELECT points FROM members WHERE name = 'Noor'").fetchone()[0]


        def alone():
            db = fresh()
            return same(module.add_points(db, "Noor", 10), 110)


        def both():
            db = fresh()
            module.add_points(DeskOne(db, lambda: module.add_points(db, "Noor", 5)), "Noor", 10)
            return same(total(db), 115)


        check("one desk: 100 + 10 is returned as 110", alone)
        check("two desks: 100 + 10 + 5 is stored as 115", both)
        '''),
        "why": '''
        Desk one reads 100. Desk two reads 100 as well, writes 105 and is finished. Desk one writes 110. The 5 points are gone, and no error was reported.

        The claim is right that no single *statement* is interrupted. But the patch turned one statement into two, and the other desk fits into the gap between them. The old code had no gap.

        The check does not wait for bad luck. It lets desk two work exactly in the gap, so it fails every time.

        Keep the single statement and ask it for its result: `UPDATE members SET points = points + ? WHERE name = ? RETURNING points`. SQLite knows `RETURNING` since version 3.35. Read the row first and commit afterwards.
        ''',
        "unseen": '''
        A lending desk stores the number of free tents. Write the statement that lends one tent only if one is left, and describe how the program notices that there was none. Then write down the order of steps of two desks that would break a solution with `SELECT` and `UPDATE`.
        ''',
    },
]

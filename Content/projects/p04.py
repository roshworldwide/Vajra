"""P04 File index. Walking a tree safely, searching it, and refreshing only what changed."""
from authoring import project


def swap(source, old, new):
    """Replace one piece of a program, and insist that it is there exactly once."""
    assert source.count(old) == 1, (source.count(old), old)
    return source.replace(old, new)


KIT = r'''
import contextlib
import importlib
import io
import os
import subprocess
import sys
import tempfile
import traceback

sys.dont_write_bytecode = True
_failed = 0


class Missing(Exception):
    """Something the brief asks for is not there. The message is a whole sentence."""


def trouble(e):
    """An exception in one line, with the place in the project where it happened."""
    here = [f for f in traceback.extract_tb(e.__traceback__) if os.path.isfile(os.path.basename(f.filename))
            and not f.filename.endswith("_check.py")]
    place = f" ({os.path.basename(here[-1].filename)}, line {here[-1].lineno})" if here else ""
    return f"{type(e).__name__}: {e}{place}"


def check(name, fn):
    """fn returns None when all is well, or a sentence that says what is wrong."""
    global _failed
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            why = fn()
    except Missing as e:
        why = str(e)
    except BaseException as e:
        why = f"expected an answer, received {trouble(e)}"
    if why:
        _failed += 1
        why = str(why).replace("\r", "\\r").replace("\n", " | ")
        print(f"FAIL {name}: {why[:900]}", flush=True)
    else:
        print(f"PASS {name}", flush=True)


def finish():
    sys.exit(1 if _failed else 0)


def use(module, name):
    if not os.path.isfile(module + ".py"):
        raise Missing(f"given the project folder, expected a file {module}.py, received no such file")
    try:
        found = getattr(importlib.import_module(module), name, None)
    except (Exception, SystemExit) as e:
        raise Missing(f"given {module}.py, expected a file that can be imported, received {trouble(e)}")
    if found is None:
        raise Missing(f"given {module}.py, expected it to define {name}, received no such name")
    return found


def same(given, expected, call):
    """Compare one answer. The sentence says what was given, expected and received."""
    try:
        got = call()
    except Missing:
        raise
    except (Exception, SystemExit) as e:
        return f"given {given}, expected {expected!r}, received {trouble(e)}"
    if got != expected:
        return f"given {given}, expected {expected!r}, received {got!r}"


def same_lines(given, expected, got):
    """Compare printed lines and name the first one that differs."""
    for i in range(max(len(expected), len(got))):
        a = repr(expected[i]) if i < len(expected) else "nothing more"
        b = repr(got[i]) if i < len(got) else "nothing more"
        if a != b:
            return f"given {given}, expected line {i + 1} of the output to be {a}, received {b}"


START = 1_700_000_000 * 10 ** 9   # a fixed moment in nanoseconds, so that no check depends on today


def put(root, path, content, at=None):
    """Writes one file. `at` is its modification time in seconds after START."""
    full = os.path.join(root, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "wb") as f:
        f.write(content if isinstance(content, bytes) else content.encode("utf-8"))
    moment = START + round((at or 0) * 10 ** 9)
    os.utime(full, ns=(moment, moment))


@contextlib.contextmanager
def tree(files):
    """A temporary folder with these files. Locked things are unlocked before it is deleted."""
    with tempfile.TemporaryDirectory() as base:
        root = os.path.join(base, "notes")
        os.mkdir(root)
        for path, content in files.items():
            put(root, path, content)
        try:
            yield root
        finally:
            locked = [root]
            while locked:
                folder = locked.pop()
                os.chmod(folder, 0o700)
                for entry in os.scandir(folder):
                    if entry.is_dir(follow_symlinks=False):
                        locked.append(entry.path)


def walk(root):
    paths, problems = use("walk", "files_under")(root)
    return list(paths), list(problems)

'''

# Counts which files the learner's index opens. disk.read_bytes is replaced before index.py is
# imported, so both ways of importing it are covered.
WATCH = r'''
import disk

opened, hooks, _read = [], {}, disk.read_bytes


def _watched(path):
    name = os.path.basename(path)
    opened.append(name)
    before, after = hooks.pop(name, (None, None))
    if before:
        before(path)
    data = _read(path)
    if after:
        after(path)
    return data


disk.read_bytes = _watched


def refresh(index, root):
    """Calls the learner's refresh. Returns the new index, the report as four sorted lists, and what was opened."""
    del opened[:]
    index, report = use("index", "refresh")(index, root)
    return index, {k: sorted(report[k]) for k in ("added", "changed", "removed", "problems")}, sorted(opened)


def report(added=(), changed=(), removed=(), problems=()):
    return {"added": list(added), "changed": list(changed), "removed": list(removed), "problems": list(problems)}


def find(index, query):
    return [tuple(x) for x in use("index", "search")(index, query)]

'''

NOTES = {
    "readme.txt": """
Minutes of the garden association Sunny Slope.
One folder per year, one file per meeting.
""",
    "2022/april.txt": """
Present: 14 members.
The well gave no water in March. Plot 12 offers to look at the pump.
Decision: a new rope for the well, up to 40 euros.
""",
    "2022/october.txt": """
The pump at the well is repaired.
The fence behind plot 21 has a hole. Probably foxes.
""",
    "2023/april.txt": """
The hole in the fence is closed. The foxes now use the gate.
""",
    "2023/june.txt": """
Dry summer. Each plot may take 100 litres a day from the well.
The well is locked at night. Plot 12 has the key.
""",
    "2024/may.txt": """
Fence and gate get new paint. Colour: green, after a long discussion.
""",
}

DISK = '''
"""The two questions the index asks about a single file."""
import os


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def stamp(path):
    """Size and modification time. As long as both are the same, the file need not be read again."""
    info = os.stat(path)
    return (info.st_size, int(info.st_mtime))
'''

MAIN = '''
"""Searches a folder of notes. Run it with: python3 main.py notes well"""
import os
import sys

from disk import read_bytes


def main(arguments, store="index.json"):
    folder = arguments[0] if arguments else "notes"
    word = arguments[1].lower() if len(arguments) > 1 else "folder"
    for name in sorted(os.listdir(folder)):
        path = os.path.join(folder, name)
        if os.path.isfile(path) and word in read_bytes(path).decode("utf-8", "replace").lower():
            print(name)


if __name__ == "__main__":
    main(sys.argv[1:])
'''

MEMORY = '''
"""A folder that exists only in memory. It is needed from step 6 on.

It answers the same three questions as a real folder:

files()      a list of paths and a list of problems
stamp(path)  a value that changes when the file changes
read(path)   the bytes of the file

Like a real disk it raises FileNotFoundError or PermissionError.
"""


class MemoryFolder:
    def __init__(self, **files):
        self.contents = {}     # path -> bytes
        self.stamps = {}       # path -> number
        self.locked = set()    # paths that cannot be read
        self.reads = []        # every path that was read, in order
        for name, text in files.items():
            self.write(name, text)

    def write(self, path, text):
        self.contents[path] = text if isinstance(text, bytes) else text.encode("utf-8")
        self.stamps[path] = self.stamps.get(path, 0) + 1

    def delete(self, path):
        del self.contents[path]

    def files(self):
        return sorted(self.contents), []

    def stamp(self, path):
        if path not in self.contents:
            raise FileNotFoundError(path)
        return self.stamps[path]

    def read(self, path):
        self.reads.append(path)
        if path not in self.contents:
            raise FileNotFoundError(path)
        if path in self.locked:
            raise PermissionError(path)
        return self.contents[path]
'''

REPRODUCE = '''
"""The smallest scene in which the fault from step 4 shows itself."""


def fault_shows(folder):
    """Gets an empty folder. True if a refresh misses a change there, False if it does not."""
    return False
'''

TESTS = '''
"""Tests for update(index, source). Every function whose name starts with test_ is run."""
from index import search, update
from memory import MemoryFolder


def test_a_first_update_finds_a_word():
    index, report = update({}, MemoryFolder(a="the well"))
    assert search(index, "well") == [("a", 1)]
'''

WALK_DONE = '''
"""Lists the files below a folder without ever leaving it."""
import os


def files_under(root):
    """Paths of all regular files, relative to root, and a list of problems. Both are sorted.

    Links are never followed. If root itself cannot be opened, the OSError is passed on.
    """
    paths = []
    problems = []
    waiting = [""]
    while waiting:
        folder = waiting.pop()
        try:
            with os.scandir(os.path.join(root, folder)) as found:
                entries = list(found)
        except OSError:
            if folder == "":
                raise
            problems.append(f"{folder}: cannot be opened")
            continue
        for entry in entries:
            if entry.name.startswith("."):
                continue
            path = f"{folder}/{entry.name}" if folder else entry.name
            if entry.is_dir(follow_symlinks=False):
                waiting.append(path)
            elif entry.is_file(follow_symlinks=False):
                paths.append(path)
    return sorted(paths), sorted(problems)
'''

DISK_DONE = '''
"""Everything the program knows about a real disk."""
import os

from walk import files_under


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def stamp(path):
    """Size and modification time. As long as both are the same, the file need not be read again."""
    info = os.stat(path)
    return (info.st_size, info.st_mtime_ns)


class Folder:
    """A real folder as a source for the index."""

    def __init__(self, root):
        self.root = root

    def files(self):
        return files_under(self.root)

    def stamp(self, path):
        return stamp(os.path.join(self.root, path))

    def read(self, path):
        return read_bytes(os.path.join(self.root, path))
'''

INDEX_DONE = '''
"""The index: a dictionary with one entry per file. An entry holds the stamp and the word counts."""
import re

from disk import Folder


def split(text):
    """Runs of letters and digits, in small letters."""
    return re.findall(r"[^\\W_]+", text.lower())


def count_words(data):
    """Word counts of a file. Raises ValueError if the bytes are not UTF-8 text."""
    if b"\\0" in data:
        raise ValueError("zero byte")
    counts = {}
    for word in split(data.decode("utf-8")):
        counts[word] = counts.get(word, 0) + 1
    return counts


def update(index, source):
    """A new index for the present state of the source, and a report. The old index stays as it is."""
    paths, problems = source.files()
    problems = list(problems)
    new = {}
    changed = []
    for path in paths:
        try:
            # The stamp comes first. If the file changes while it is read, the next update sees it.
            stamp = source.stamp(path)
            if path in index and index[path]["stamp"] == stamp:
                new[path] = index[path]
                continue
            new[path] = {"stamp": stamp, "words": count_words(source.read(path))}
            if path in index:
                changed.append(path)
        except FileNotFoundError:
            continue   # it disappeared after it was listed
        except OSError:
            problems.append(f"{path}: cannot be opened")
        except ValueError:
            problems.append(f"{path}: not text")
    return new, {"added": sorted(set(new) - set(index)), "changed": sorted(changed),
                 "removed": sorted(set(index) - set(new)), "problems": sorted(problems)}


def refresh(index, root):
    """The same for a folder on the disk."""
    return update(index, Folder(root))


def build(root):
    index, report = refresh({}, root)
    return index, report["problems"]


def search(index, query):
    """Pairs of path and number of hits, for the files that contain every word of the query."""
    wanted = set(split(query))
    found = []
    for path, entry in index.items():
        if wanted and all(word in entry["words"] for word in wanted):
            found.append((path, sum(entry["words"][word] for word in wanted)))
    return sorted(found, key=lambda pair: (-pair[1], pair[0]))
'''

STORE_DONE = '''
"""Keeps an index between two runs. It is only a shortcut: whatever goes wrong, it can be built again."""
import json
import os


def save(path, root, index):
    files = {name: [list(entry["stamp"]), entry["words"]] for name, entry in index.items()}
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"root": os.path.abspath(root), "files": files}, f, ensure_ascii=False)


def load(path, root):
    """The saved index of this folder, or an empty one."""
    try:
        with open(path, encoding="utf-8") as f:
            saved = json.load(f)
        if saved["root"] != os.path.abspath(root):
            return {}
        # JSON turns a tuple into a list, and (1, 2) is not equal to [1, 2].
        return {name: {"stamp": tuple(stamp), "words": dict(words)} for name, (stamp, words) in saved["files"].items()}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {}
'''

MAIN_DONE = '''
"""Searches a folder of notes. Run it with: python3 main.py notes well pump"""
import sys

from index import refresh, search
from store import load, save


def main(arguments, store="index.json"):
    folder = arguments[0] if arguments else "notes"
    query = " ".join(arguments[1:])
    try:
        index, report = refresh(load(store, folder), folder)
    except OSError:
        print(f"The folder {folder} cannot be opened.")
        sys.exit(1)
    save(store, folder, index)
    print(f"added {len(report['added'])}, changed {len(report['changed'])}, removed {len(report['removed'])}")
    if query:
        found = search(index, query)
        for path, hits in found:
            print(f"{path} {hits}")
        if not found:
            print("nothing found")
    for problem in report["problems"]:
        print(f"problem: {problem}")


if __name__ == "__main__":
    main(sys.argv[1:])
'''

REPRODUCE_DONE = '''
"""The smallest scene in which the fault from step 4 shows itself."""
import os

from index import refresh, search

SECOND = 1_700_000_000 * 10 ** 9


def write(path, text, moment):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    os.utime(path, ns=(moment, moment))


def fault_shows(folder):
    """Gets an empty folder. True if a refresh misses a change there, False if it does not."""
    path = os.path.join(folder, "plan.txt")
    write(path, "plot 12", SECOND)
    index, _ = refresh({}, folder)
    write(path, "plot 21", SECOND + 400_000_000)   # same length, same second
    index, _ = refresh(index, folder)
    return search(index, "21") == []
'''

TESTS_DONE = '''
"""Tests for update(index, source). Every function whose name starts with test_ is run."""
from index import search, update
from memory import MemoryFolder


def hits(index, word):
    return [path for path, _ in search(index, word)]


def test_a_first_update_finds_a_word():
    index, report = update({}, MemoryFolder(a="the well"))
    assert search(index, "well") == [("a", 1)]


def test_a_deleted_file_is_gone():
    folder = MemoryFolder(a="the well", b="the well")
    index, _ = update({}, folder)
    folder.delete("a")
    index, report = update(index, folder)
    assert hits(index, "well") == ["b"]
    assert report["removed"] == ["a"]


def test_only_changed_files_are_read():
    folder = MemoryFolder(a="the well", b="the fence")
    index, _ = update({}, folder)
    folder.write("b", "the gate")
    folder.reads.clear()
    update(index, folder)
    assert folder.reads == ["b"]


def test_a_locked_file_does_not_hide_the_others():
    folder = MemoryFolder(a="well", b="well", c="well")
    folder.locked.add("b")
    index, report = update({}, folder)
    assert hits(index, "well") == ["a", "c"]
    assert report["problems"] == ["b: cannot be opened"]


def test_a_word_that_was_taken_out_is_not_found():
    folder = MemoryFolder(a="old well")
    index, _ = update({}, folder)
    folder.write("a", "new gate")
    index, report = update(index, folder)
    assert hits(index, "well") == []
    assert hits(index, "gate") == ["a"]
    assert report["changed"] == ["a"]


def test_the_old_index_stays_as_it_was():
    folder = MemoryFolder(a="well", b="well")
    old, _ = update({}, folder)
    folder.delete("a")
    folder.write("b", "gate")
    update(old, folder)
    assert hits(old, "well") == ["a", "b"]
'''

SOLUTION = {"walk.py": WALK_DONE, "disk.py": DISK_DONE, "index.py": INDEX_DONE, "store.py": STORE_DONE, "main.py": MAIN_DONE,
            "reproduce.py": REPRODUCE_DONE, "test_update.py": TESTS_DONE}


def version(**changes):
    """The reference solution with some files replaced."""
    return dict(SOLUTION, **{name.replace("_py", ".py"): body for name, body in changes.items()})


WALK_IGNORING = swap(swap(swap(WALK_DONE, '''"""Lists the files below a folder without ever leaving it."""
import os
''', '''"""Lists the files below a folder without ever leaving it."""
import os
from fnmatch import fnmatchcase

IGNORE_FILE = ".indexignore"


def ignored_patterns(root):
    """The lines of the ignore file at the top of the folder. No file means no patterns."""
    try:
        with open(os.path.join(root, IGNORE_FILE), encoding="utf-8") as f:
            lines = [line.strip() for line in f]
    except FileNotFoundError:
        return []
    return [line for line in lines if line and not line.startswith("#")]
'''), '''    waiting = [""]
''', '''    waiting = [""]
    patterns = ignored_patterns(root)
'''), '''            elif entry.is_file(follow_symlinks=False):
''', '''            elif entry.is_file(follow_symlinks=False) and not any(fnmatchcase(path, p) for p in patterns):
''')

project(
    id="P04", kind="foundation", title="A file index for nine years of notes", minutes=540,
    prereqs=["B03-L01", "B03-L02", "B05-L02", "E03-L03", "E09-L04", "E04-L01"],
    story="""
    Jonas has written the minutes of a garden association for nine years: thousands of small text files, one folder per year, on an old external disk. At every meeting somebody asks a question such as “When did we decide about the well?”, and Jonas searches while twelve people wait. Opening every file takes four minutes.

    Jonas wants an index: read everything once, then answer at once, and afterwards read only what has changed. The folder is not tidy. It contains a link that points back to its own parent. One folder belongs to somebody else and cannot be opened. There are photos that somebody named `.txt`. And sometimes the disk is not plugged in at all.

    The program must never hang, never leave the folder and never lose its memory because the disk was missing for a day. The starting program searches only the files at the very top of the folder.
    """,
    constraints="""
    - The program only reads inside the folder of notes. It never writes there and never changes a file.
    - Links are not followed, neither to files nor to folders. That is stricter than necessary, and it rules out loops and surprises.
    - Whether a file changed is decided by its size and its modification time. A change that keeps both is not noticed. Backup programs live with the same limit.
    - Every trouble with a single file or folder is reported by name, and the rest is still indexed.
    - Files are small enough to be read whole, one at a time.
    - Python 3.9 or newer, without extra packages, on a system with links and file permissions such as macOS or Linux.
    """,
    files=dict({"notes/" + path: text for path, text in NOTES.items()},
               **{"disk.py": DISK, "main.py": MAIN, "memory.py": MEMORY, "reproduce.py": REPRODUCE, "test_update.py": TESTS}),
    milestones=[
        dict(title="Walk through the tree and never leave it", brief="""
        Write `files_under(root)` in a new file `walk.py`. It returns two sorted lists: the paths of all files below the folder `root`, and the problems.

        Paths are relative to `root` and use `/`. For the supplied folder the first list starts with `2022/april.txt` and ends with `readme.txt`.

        - A name that starts with a dot is skipped, whether it is a file or a folder.
        - A link is skipped, whether it points to a file, to a folder or to nothing. One of Jonas's links points to its own parent, and following it would never end.
        - Only regular files are listed. A named pipe looks like a file and blocks for ever when somebody opens it.
        - A folder that cannot be opened becomes a problem such as `2021/private: cannot be opened`. Everything else is still listed.
        - If `root` **itself** cannot be opened, do not return two empty lists. Let the `OSError` pass to the caller. An empty list would mean “all files were deleted”.

        `os.scandir(path)` gives entries with a `name`. `entry.is_dir(follow_symlinks=False)` and `entry.is_file(follow_symlinks=False)` answer without following a link. For the traversal you can use recursion or a list of folders that still wait.

        To try it out, create a link yourself: `ln -s .. notes/loop`.
        """, check=KIT + r'''
def nested():
    with tree({"b.txt": "", "2024/may.txt": "", "2023/x/deep/a.txt": "", "2023/x.txt": "", "a b.md": ""}) as root:
        os.mkdir(os.path.join(root, "nothing here"))
        return same("five files in nested folders and one empty folder", (["2023/x.txt", "2023/x/deep/a.txt", "2024/may.txt", "a b.md", "b.txt"], []), lambda: walk(root))


def hidden():
    with tree({".secret": "", ".git/config": "", "a.txt": "", "x/.hidden.txt": "", "x/b.txt": ""}) as root:
        return same("two files, two hidden files and a hidden folder", (["a.txt", "x/b.txt"], []), lambda: walk(root))


def links():
    with tree({"a.txt": "", "x/b.txt": "", "../outside/c.txt": ""}) as root:
        for target, name in (("..", "x/loop"), (os.path.join(root, "x"), "again"), ("../outside", "out"), ("a.txt", "same.txt"), ("no such file", "broken")):
            os.symlink(target, os.path.join(root, name))
        return same("two files and five links (a loop, a second way to x, one to the outside, one to a file, one to nothing)", (["a.txt", "x/b.txt"], []), lambda: walk(root))


def locked():
    with tree({"a.txt": "", "2021/private/b.txt": "", "2021/c.txt": "", "z/d.txt": ""}) as root:
        os.chmod(os.path.join(root, "2021/private"), 0)
        return same("four files, one of them in the locked folder 2021/private", (["2021/c.txt", "a.txt", "z/d.txt"], ["2021/private: cannot be opened"]), lambda: walk(root))


def pipe():
    with tree({"a.txt": ""}) as root:
        os.mkfifo(os.path.join(root, "pipe.txt"))
        return same("one file and a named pipe called pipe.txt", (["a.txt"], []), lambda: walk(root))


def empty():
    with tree({}) as root:
        return same("an empty folder", ([], []), lambda: walk(root))


def no_root():
    with tree({"a.txt": ""}) as root:
        for given, path in (("a folder that does not exist", root + "-gone"), ("a path that is a file", root + "/a.txt")):
            try:
                got = walk(path)
            except OSError:
                continue
            return f"given {given}, expected an OSError, received {got!r}"
        os.chmod(root, 0)
        try:
            got = walk(root)
        except OSError:
            return None
        return f"given a root folder that is locked, expected an OSError, received {got!r}"


check("nested folders, sorted by path", nested)
check("hidden names are skipped", hidden)
check("links are not followed", links)
check("a locked folder is reported, the rest is listed", locked)
check("only regular files", pipe)
check("an empty folder", empty)
check("a root folder that cannot be opened", no_root)
finish()
'''),
        dict(title="Read once, then answer", brief="""
        Write two functions in a new file `index.py`.

        `build(root)` reads every file and returns the index and the sorted list of problems. The index is a dictionary with one entry per file. The key is the path from `files_under`. What an entry looks like is your decision.

        - A word is a run of letters and digits, in small letters. Digits matter here, because Jonas looks for plot 12.
        - A file with a zero byte, or with bytes that are not UTF-8, is not text. It is left out and reported as `photos/roof.txt: not text`.
        - A file that cannot be opened is left out and reported as `2021/letter.txt: cannot be opened`.
        - The problems from `files_under` are part of the list too.

        `search(index, query)` returns pairs of path and number of hits. A file is found only if it contains **every** word of the query. Its hits are all occurrences of these words together. The file with most hits comes first, and equal files are sorted by path.

        ```
        index, problems = build("notes")

        search(index, "Well, pump?")
        gives [("2022/april.txt", 3),
               ("2022/october.txt", 2)]
        ```

        The query is split like a text, so commas and capital letters do no harm. A word that is written twice in the query counts once. A query without any word finds nothing. `well` does not find `farewell`.

        `disk.py` has `read_bytes(path)`. Read all files through it, because later you will want to know which files were read.
        """, check=KIT + "NOTES = " + repr({k: v.lstrip("\n") for k, v in NOTES.items()}) + "\n" + r'''
def build(root):
    index, problems = use("index", "build")(root)
    return index, sorted(problems)


def find(index, query):
    return [tuple(x) for x in use("index", "search")(index, query)]


def queries(files, *pairs):
    with tree(files) as root:
        index, _ = build(root)
        for query, want in pairs:
            why = same(f"the files {sorted(files)} and the query {query!r}", want, lambda: find(index, query))
            if why:
                return why


def notes():
    return queries(NOTES, ("Well, pump?", [("2022/april.txt", 3), ("2022/october.txt", 2)]), ("plot 12", [("2023/june.txt", 3), ("2022/april.txt", 2)]))


def whole_words():
    return queries({"a.txt": "farewell, well-known line_2", "b.txt": "Farewell"}, ("well", [("a.txt", 1)]), ("LINE", [("a.txt", 1)]), ("known 2", [("a.txt", 2)]))


def order():
    files = {"c.txt": "gate gate", "a.txt": "gate", "b.txt": "gate gate", "d.txt": "fence"}
    return queries(files, ("gate", [("b.txt", 2), ("c.txt", 2), ("a.txt", 1)]))


def every_word():
    files = {"a.txt": "well fence", "b.txt": "well well well", "c.txt": "fence well gate"}
    return queries(files, ("well fence", [("a.txt", 2), ("c.txt", 2)]), ("gate gate", [("c.txt", 1)]), ("well roof", []), ("", []), ("?!", []))


def trouble_with_files():
    files = {"a.txt": "well", "photo.txt": b"\x89PNG\x00\x01 well", "old.txt": b"well bl\xe5b\xe6r", "letter.txt": "well", "x/b.txt": "well", "locked/c.txt": "well"}
    with tree(files) as root:
        os.chmod(os.path.join(root, "letter.txt"), 0)
        os.chmod(os.path.join(root, "locked"), 0)
        index, problems = build(root)
        return (same("two good files, a photo, an old encoding, a locked file and a locked folder",
                     ["letter.txt: cannot be opened", "locked: cannot be opened", "old.txt: not text", "photo.txt: not text"], lambda: problems)
                or same("the same folder and the query 'well'", [("a.txt", 1), ("x/b.txt", 1)], lambda: find(index, "well"))
                or same("the same folder, asked for the keys of the index", ["a.txt", "x/b.txt"], lambda: sorted(index)))


def letters():
    return queries({"a.txt": "\u00d8l og bl\u00e5b\u00e6r", "b.txt": ""}, ("BL\u00c5B\u00c6R \u00f8l", [("a.txt", 2)]))


check("the example with Jonas's notes", notes)
check("whole words only", whole_words)
check("most hits first, then by path", order)
check("every word of the query must occur", every_word)
check("letters of every alphabet", letters)
check("files that cannot be used are reported", trouble_with_files)
finish()
'''),
        dict(title="Read only what changed", brief="""
        Reading everything takes four minutes, and since yesterday two files have changed. Write `refresh(index, root)` in `index.py`. It gets an older index and returns a new one together with a report:

        ```
        index, report = refresh(index, "notes")
        report is {"added": ["2024/june.txt"],
                   "changed": ["2024/may.txt"],
                   "removed": ["readme.txt"],
                   "problems": []}
        ```

        All four lists are sorted. An empty index is `{}`, so `refresh({}, root)` is a first build.

        - `stamp(path)` in `disk.py` gives the size and the modification time of a file. If the stamp is the same as last time, the file is **not opened**. If it is different in any way, the file is read again.
        - *Added* are the paths that only the new index has. *Removed* are the paths that only the old index has. *Changed* are the paths in both whose file was read again.
        - A file that was deleted cannot be found any more. Neither can a word that was taken out of a file.
        - A file that cannot be used is a problem and is not in the new index. The next refresh tries it again.
        - A file can disappear after you have listed it and before you read it. Then it counts as not there, and there is nothing to report.
        - The index you were given stays as it was. If a refresh fails halfway, the old one must still be good.

        Ask for the stamp **before** you read the file. Think about a file that somebody saves at the very moment you read it, once in each order.
        """, check=KIT + WATCH + r'''
FILES = {"a.txt": "well", "b.txt": "fence", "x/c.txt": "gate", "d.txt": "roof"}


def given(what):
    return f"the files a.txt, b.txt, x/c.txt and d.txt, then {what}"


def nothing_changed():
    with tree(FILES) as root:
        index, first, _ = refresh({}, root)
        why = same("a folder with four files and an empty index", report(["a.txt", "b.txt", "d.txt", "x/c.txt"]), lambda: first)
        _, second, read = refresh(index, root)
        return why or same(given("a refresh without any change"), report(), lambda: second) or same(given("a refresh without any change, asked which files were opened"), [], lambda: read)


def some_changed():
    with tree(FILES) as root:
        index, _, _ = refresh({}, root)
        put(root, "b.txt", "new paint", 60)
        put(root, "x/e.txt", "well", 60)
        os.remove(os.path.join(root, "d.txt"))
        index, got, read = refresh(index, root)
        what = given("b.txt rewritten, x/e.txt added and d.txt deleted")
        return (same(what, report(["x/e.txt"], ["b.txt"], ["d.txt"]), lambda: got)
                or same(what + ", asked which files were opened", ["b.txt", "e.txt"], lambda: read)
                or same(what + ", and the query 'roof'", [], lambda: find(index, "roof")) or same(what + ", and the query 'fence'", [], lambda: find(index, "fence"))
                or same(what + ", and the query 'paint'", [("b.txt", 1)], lambda: find(index, "paint")) or same(what + ", and the query 'well'", [("a.txt", 1), ("x/e.txt", 1)], lambda: find(index, "well")))


def older():
    with tree(FILES) as root:
        index, _, _ = refresh({}, root)
        put(root, "b.txt", "hedge", -86400)
        index, got, _ = refresh(index, root)
        return same(given("b.txt replaced by a backup of the same length that is one day older"), report(changed=["b.txt"]), lambda: got) or same("that folder and the query 'hedge'", [("b.txt", 1)], lambda: find(index, "hedge"))


def problems():
    with tree(FILES) as root:
        index, _, _ = refresh({}, root)
        put(root, "a.txt", b"\x00\x01", 60)
        put(root, "b.txt", "locked now", 60)
        os.chmod(os.path.join(root, "b.txt"), 0)
        index, got, _ = refresh(index, root)
        why = same(given("a.txt turned into a photo and b.txt changed and locked"), report(removed=["a.txt", "b.txt"], problems=["a.txt: not text", "b.txt: cannot be opened"]), lambda: got)
        os.chmod(os.path.join(root, "b.txt"), 0o600)
        index, got, _ = refresh(index, root)
        return why or same("the same folder after b.txt was unlocked", report(["b.txt"], problems=["a.txt: not text"]), lambda: got)


def vanishes():
    with tree(FILES) as root:
        hooks["b.txt"] = (os.remove, None)
        index, got, _ = refresh({}, root)
        return same("four files, and b.txt disappears between listing and reading", report(["a.txt", "d.txt", "x/c.txt"]), lambda: got)


def saved_meanwhile():
    with tree(FILES) as root:
        hooks["b.txt"] = (None, lambda path: put(root, "b.txt", "a new sentence", 60))
        index, _, _ = refresh({}, root)
        index, _, _ = refresh(index, root)
        return same("b.txt is saved with new text while the first refresh reads it, then a second refresh and the query 'sentence'", [("b.txt", 1)], lambda: find(index, "sentence"))


def old_index():
    with tree(FILES) as root:
        old, _, _ = refresh({}, root)
        put(root, "b.txt", "new paint", 60)
        os.remove(os.path.join(root, "d.txt"))
        refresh(old, root)
        what = given("a refresh after b.txt was rewritten and d.txt deleted. In the OLD index, the query ")
        return same(what + "'fence'", [("b.txt", 1)], lambda: find(old, "fence")) or same(what + "'roof'", [("d.txt", 1)], lambda: find(old, "roof")) or same(what + "'paint'", [], lambda: find(old, "paint"))


def no_disk():
    with tree(FILES) as root:
        index, _, _ = refresh({}, root)
        try:
            _, got, _ = refresh(index, root + "-gone")
        except OSError:
            return None
        return f"given a disk that is not plugged in, expected an OSError, received the report {got!r}"


check("without a change nothing is opened", nothing_changed)
check("added, changed and removed files", some_changed)
check("an older file counts as changed too", older)
check("problems leave the index and are tried again", problems)
check("a file that disappears at the last moment", vanishes)
check("a file that is saved while it is read", saved_meanwhile)
check("the old index stays as it was", old_index)
check("a missing disk does not empty the index", no_disk)
finish()
'''),
        dict(title="The correction that never arrived", kind="debug", brief="""
        Jonas reports: “I wrote *plot 12* and refreshed the index. I saw at once that it should be *plot 21*, corrected it, saved and refreshed again. The search still finds plot 12 and not 21. If I drink a coffee before I correct it, everything works.”

        Coffee is the clue. The fault is in the code you were given, but do not go looking for it yet. First make it happen on purpose, without waiting and without luck:

        1. Which two properties decide whether a file is read again? What are they, before and after the correction?
        2. Write `fault_shows(folder)` in `reproduce.py`. It gets an empty folder, sets up the smallest scene, calls `refresh` twice and returns `True` if the change was missed.
        3. Only then repair the cause.

        `os.utime(path, ns=(moment, moment))` sets the modification time of a file to a number of nanoseconds. With it you can place two versions of a file as close together as you like.

        The reproduction must return `True` with the faulty code and `False` with the repaired code. After the repair, two versions are told apart as soon as their times on the disk differ at all, even by 100 nanoseconds. Look closely at the type of the number you compare: a decimal number in Python has about 16 digits, and that is not enough for nanoseconds since 1970.
        """, check=KIT + WATCH + r'''
def apart(seconds, words):
    with tree({"plan.txt": "plot 12"}) as root:
        index, _, _ = refresh({}, root)
        put(root, "plan.txt", "plot 21", seconds)
        index, got, _ = refresh(index, root)
        given = f"plan.txt with 'plot 12', and {words} later with 'plot 21'"
        return same(given, report(changed=["plan.txt"]), lambda: got) or same(given + ", and the query '21'", [("plan.txt", 1)], lambda: find(index, "21"))


def untouched():
    with tree({"plan.txt": "plot 12"}) as root:
        put(root, "plan.txt", "plot 12", 0.4)
        index, _, _ = refresh({}, root)
        _, got, read = refresh(index, root)
        return same("plan.txt without a change between two refreshes, asked which files were opened", [], lambda: read)


RUN = """
import os, sys
sys.path.insert(0, os.getcwd())
import disk
def stamp(path):
    info = os.stat(path)
    return (info.st_size, int(info.st_mtime)) if sys.argv[1] == 'faulty' else (info.st_size, info.st_mtime_ns)
if sys.argv[1] != 'own':
    disk.stamp = stamp
from reproduce import fault_shows
print('ANSWER', fault_shows(sys.argv[2]))
"""


def reproduction(kind, want, given):
    def run():
        with tempfile.TemporaryDirectory() as folder:
            p = subprocess.run([sys.executable, "-B", "-c", RUN, kind, folder], capture_output=True, encoding="utf-8", timeout=8, stdin=subprocess.DEVNULL)
        got = [x[7:] for x in p.stdout.splitlines() if x.startswith("ANSWER ")]
        got = got[-1] if got else ((p.stderr.strip().splitlines() or ["nothing"])[-1])
        if got != want:
            return f"given {given}, expected fault_shows to return {want}, received {got}"
    return run


check("a correction in the same second", lambda: apart(0.4, "0.4 seconds"))
check("a correction 100 nanoseconds later", lambda: apart(1e-7, "100 nanoseconds"))
check("a file without a change is still not opened", untouched)
check("the reproduction shows the fault", reproduction("faulty", "True", "the faulty stamp from the start of the project"))
check("the reproduction is quiet after a correct repair", reproduction("repaired", "False", "a stamp that was repaired"))
check("the reproduction is quiet with your disk.py", reproduction("own", "False", "your own disk.py"))
finish()
'''),
        dict(title="Remember the index until tomorrow", brief="""
        So far the index is gone when the program ends. Write `store.py`:

        - `save(path, root, index)` writes the index of the folder `root` into one JSON file.
        - `load(path, root)` returns it. The result is as good as the original: a refresh right afterwards opens **no file**.

        Unlike the progress of a flashcard program, an index is only a shortcut. Everything in it can be read again from the notes. So `load` never complains. If the file is missing, cut off or otherwise useless, it returns `{}`. It also returns `{}` if the file was saved for another folder, because paths such as `2022/april.txt` exist in many places.

        Then finish `main(arguments, store="index.json")` in `main.py`. The first argument is the folder, by default `notes`. All others together are the query. Every run refreshes, saves and answers:

        ```
        python3 main.py notes well pump
        added 6, changed 0, removed 0
        2022/april.txt 3
        2022/october.txt 2
        ```

        On the second run the first line is `added 0, changed 0, removed 0`.

        - Without a query only the first line and the problems are printed. If nothing matches, the program prints `nothing found`.
        - Problems come last, one per line: `problem: photos/roof.txt: not text`.
        - If the folder cannot be opened, the program prints `The folder notes cannot be opened.` with the given name and ends with exit status 1. The saved index is left alone.

        If the second run reads everything again although nothing changed, compare a stamp before saving with the same stamp after loading. Print both with `repr`.
        """, check=KIT + WATCH + "NOTES = " + repr({k: v.lstrip("\n") for k, v in NOTES.items()}) + "\n" + r'''
FILES = {"a.txt": "well", "x/b.txt": "bl\u00e5b\u00e6r well"}


def stored(root):
    return os.path.join(os.path.dirname(root), "index.json")


def restart():
    with tree(FILES) as root:
        index, _, _ = refresh({}, root)
        use("store", "save")(stored(root), root, index)
        again = use("store", "load")(stored(root), root)
        why = same("a saved and loaded index and the query 'BL\u00c5B\u00c6R well'", [("x/b.txt", 2)], lambda: find(again, "BL\u00c5B\u00c6R well"))
        _, got, read = refresh(again, root)
        return why or same("a saved and loaded index and a refresh without any change, asked which files were opened", [], lambda: read) or same("the same refresh, asked for its report", report(), lambda: got)


def useless():
    load = use("store", "load")
    with tree(FILES) as root:
        why = same("a path where no index was saved", {}, lambda: load(stored(root), root))
        index, _, _ = refresh({}, root)
        use("store", "save")(stored(root), root, index)
        with open(stored(root), encoding="utf-8") as f:
            whole = f.read()
        for text in ("", whole[:len(whole) // 2], "[]", "7", '{"files": 7}', "null"):
            with open(stored(root), "w", encoding="utf-8") as f:
                f.write(text)
            why = why or same(f"an index file with the text {text[:60]!r}", {}, lambda: load(stored(root), root))
        return why


def other_folder():
    with tree(FILES) as root, tree(FILES) as other:
        index, _, _ = refresh({}, root)
        use("store", "save")(stored(root), root, index)
        return same("an index that was saved for another folder with the same file names", {}, lambda: use("store", "load")(stored(root), other))


def run(root, *arguments, folder=None):
    """Runs main. Returns the printed lines and the exit status."""
    main, screen, status = use("main", "main"), io.StringIO(), 0
    with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
        try:
            main([folder or root, *arguments], store=stored(root))
        except SystemExit as e:
            status = e.code
    return screen.getvalue().replace(root, "notes").splitlines(), status


def program():
    with tree(NOTES) as root:
        hits = ["2022/april.txt 3", "2022/october.txt 2"]
        why = same("Jonas's notes and the query well pump", (["added 6, changed 0, removed 0"] + hits, 0), lambda: run(root, "well", "pump"))
        del opened[:]
        why = why or same("the same command a second time", (["added 0, changed 0, removed 0"] + hits, 0), lambda: run(root, "well", "pump")) or same("the same command a second time, asked which files were opened", [], lambda: list(opened))
        put(root, "2024/may.txt", "The pump is new, the well is old.", 90)
        return why or same("the same command after 2024/may.txt was changed", (["added 0, changed 1, removed 0", hits[0], "2022/october.txt 2", "2024/may.txt 2"], 0), lambda: run(root, "well", "pump"))


def words():
    with tree(dict(FILES, **{"photos/roof.txt": b"\x00\x01"})) as root:
        return (same("two texts and a photo, without a query", (["added 2, changed 0, removed 0", "problem: photos/roof.txt: not text"], 0), lambda: run(root))
                or same("the same folder and the query gate", (["added 0, changed 0, removed 0", "nothing found", "problem: photos/roof.txt: not text"], 0), lambda: run(root, "gate")))


def unplugged():
    with tree(FILES) as root:
        run(root)
        with open(stored(root), "rb") as f:
            before = f.read()
        gone = root + "-gone"
        why = same("a folder that is not there", (["The folder notes-gone cannot be opened."], 1), lambda: run(root, "well", folder=gone))
        with open(stored(root), "rb") as f:
            return why or same("the saved index after a run with a missing folder, compared with before", True, lambda: f.read() == before)


check("a loaded index is as good as the original", restart)
check("a useless index file gives an empty index", useless)
check("the index of another folder is not used", other_folder)
check("the program answers, and the second run opens nothing", program)
check("problems and empty results are printed", words)
check("a folder that is not there leaves the saved index alone", unplugged)
finish()
'''),
        dict(title="An index that knows no disk", kind="refactor", brief="""
        `refresh` now decides what to read, and it also talks to the disk. To test it you need real folders, locked files and artificial times. Separate the two.

        A **source** is any object with three methods:

        - `files()` returns the sorted paths and the problems.
        - `stamp(path)` returns a value that changes when the file changes.
        - `read(path)` returns the bytes.

        Write a class `Folder(root)` in `disk.py` that is such a source for a real folder. It uses the functions that exist. Move the decisions into a new function `update(index, source)` in `index.py`. It returns the same two things as `refresh` and never touches the disk itself. `refresh(index, root)` stays for its callers and becomes one line.

        `memory.py` contains a second source, a folder that exists only in memory. With it, this works without a single file:

        ```python
        folder = MemoryFolder(a="the well")
        index, report = update({}, folder)
        ```

        A stamp from another source can be a number, a text or a tuple. `update` compares it and does nothing else with it. For a real folder every answer stays as it was.
        """, check=KIT + WATCH + r'''
import random


class Source:
    """A folder in memory, written separately from memory.py. Stamps are texts."""

    def __init__(self, files):
        self.data = {path: (text.encode("utf-8") if isinstance(text, str) else text, "v1") for path, text in files.items()}
        self.trouble, self.problems, self.reads = {}, [], []

    def files(self):
        return sorted(set(self.data) | set(self.trouble)), list(self.problems)

    def stamp(self, path):
        if self.trouble.get(path) is FileNotFoundError:
            raise FileNotFoundError(path)
        return self.data[path][1]

    def read(self, path):
        self.reads.append(path)
        if path in self.trouble:
            raise self.trouble[path](path)
        return self.data[path][0]


def update(index, source):
    source.reads = []
    index, got = use("index", "update")(index, source)
    return index, {k: sorted(got[k]) for k in ("added", "changed", "removed", "problems")}


def in_memory():
    source = Source({"a": "the well", "b": "the fence", "c": "roof"})
    index, got = update({}, source)
    why = same("a source with the files a, b and c, and an empty index", report(["a", "b", "c"]), lambda: got) or same("that source and the query 'the well'", [("a", 2)], lambda: find(index, "the well"))
    source.data["b"] = (b"the gate", "v2")
    source.data["d"] = (b"well", "v1")
    del source.data["c"]
    index, got = update(index, source)
    return (why or same("that source after b changed, d came and c went", report(["d"], ["b"], ["c"]), lambda: got) or same("the same, asked which files were read", ["b", "d"], lambda: sorted(source.reads))
            or same("the same, and the query 'fence'", [], lambda: find(index, "fence")))


def failures():
    source = Source({"a": "well", "b": "well", "c": "well", "d": b"\xff\xfe well", "e": "well"})
    source.trouble = {"b": PermissionError, "c": FileNotFoundError, "ghost": FileNotFoundError}
    source.problems = ["cellar: cannot be opened"]
    index, got = update({}, source)
    want = report(["a", "e"], problems=["b: cannot be opened", "cellar: cannot be opened", "d: not text"])
    return same("a source in which b is locked, c and ghost disappear, d is not text and the folder cellar is closed", want, lambda: got) or same("the same source and the query 'well'", [("a", 1), ("e", 1)], lambda: find(index, "well"))


def folder_methods():
    with tree({"a.txt": "well", "x/b.txt": "gate"}) as root:
        folder = use("disk", "Folder")(root)
        why = same("Folder(root).files() for two files", (["a.txt", "x/b.txt"], []), lambda: tuple(list(x) for x in folder.files())) or same("Folder(root).read('x/b.txt')", b"gate", lambda: folder.read("x/b.txt"))
        before = folder.stamp("a.txt")
        put(root, "a.txt", "roof", 5)
        return why or same("two stamps of a.txt, before and after a change, compared", False, lambda: before == folder.stamp("a.txt"))


def as_before():
    rng = random.Random(17)
    with tree({}) as root:
        index, there = {}, {}
        for step in range(1, 61):
            old = dict(there)
            for _ in range(rng.randint(0, 3)):
                path = rng.choice(["a.txt", "b.txt", "x/a.txt", "x/y/c.txt", "z.txt"])
                if path in there and rng.random() < 0.4:
                    os.remove(os.path.join(root, path))
                    del there[path]
                else:
                    there[path] = (" ".join(rng.choice(["well", "gate", "roof"]) for _ in range(rng.randint(1, 4))), step)
                    put(root, path, *there[path])
            want = report(sorted(set(there) - set(old)), sorted(p for p in there if p in old and there[p] != old[p]), sorted(set(old) - set(there)))
            index, got, _ = refresh(index, root)
            why = same(f"a real folder after {step} rounds of random changes", want, lambda: got)
            for word in ("well", "gate", "roof"):
                hits = [(p, text.split().count(word)) for p, (text, _) in there.items() if word in text.split()]
                why = why or same(f"the same folder and the query {word!r}", sorted(hits, key=lambda h: (-h[1], h[0])), lambda: find(index, word))
            if why:
                return why


def supplied():
    folder = use("memory", "MemoryFolder")(a="the well")
    index, got = use("index", "update")({}, folder)
    return same("MemoryFolder(a='the well') and the query 'well'", [("a", 1)], lambda: find(index, "well")) or same("MemoryFolder(a='the well'), asked for what was added", ["a"], lambda: list(got["added"]))


check("update works on a source in memory", in_memory)
check("every kind of trouble in one source", failures)
check("the supplied MemoryFolder works", supplied)
check("Folder is a source for a real folder", folder_methods)
check("60 rounds of changes on a real folder give the same as before", as_before)
finish()
'''),
        dict(title="Tests for complaints you have not heard yet", kind="tests", brief="""
        Other associations use index programs with the same `update(index, source)`. Their users complain:

        1. “I deleted a file, and the search still finds it.”
        2. “The second refresh takes as long as the first.”
        3. “One file is locked, and half of the others are missing.”
        4. “I took a word out of a file. The search still finds the file by this word.”
        5. “I kept yesterday's index to compare. After today's refresh it had changed too.”

        Write tests in `test_update.py` that detect each of the five. You do not get the faulty programs. The check runs your file on each of them.

        - Use `MemoryFolder` from `memory.py`. It can change, delete and lock files, and it remembers in `reads` what was read.
        - Look at an index only through `search` and at the report. Another correct program may store its entries in a completely different way, and your tests must pass on it.
        - Write at least 5 tests. A good test sets up a scene in a few lines and checks one complaint.

        Ask yourself for each test what a program would have to look like to pass it and still deserve the complaint.
        """, check=KIT + r'''
import types

RIGHT = """
from disk import read_bytes


def tokens(text):
    return "".join(c if c.isalnum() else " " for c in text.lower()).split()


def update(index, source):
    listed, trouble = source.files()
    fresh, again, problems = {}, [], list(trouble)
    for path in listed:
        try:
            mark = source.stamp(path)
            known = index.get(path)
            if known is None or known[0] != mark:
                data = source.read(path)
                if 0 in data:
                    raise ValueError
                known = (mark, tuple(tokens(data.decode())))
                if path in index:
                    again.append(path)
            fresh[path] = known
        except FileNotFoundError:
            pass
        except OSError:
            problems.append(path + ": cannot be opened")
        except ValueError:
            problems.append(path + ": not text")
    return fresh, dict(added=sorted(p for p in fresh if p not in index), changed=again,
                       removed=sorted(p for p in index if p not in fresh), problems=sorted(problems))


def search(index, query):
    wanted, found = set(tokens(query)), []
    for path in sorted(index):
        words = index[path][1]
        if wanted and wanted <= set(words):
            found.append((path, sum(w in wanted for w in words)))
    return sorted(found, key=lambda pair: -pair[1])
"""


def changed(*pairs):
    source = RIGHT
    for old, new in pairs:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    return source


FAULTY = [
    ("a deleted file is still found", changed(("fresh, again, problems = {}, [], list(trouble)", "fresh, again, problems = dict(index), [], list(trouble)")), "a program that never forgets a file (complaint 1)"),
    ("everything is read every time", changed(("if known is None or known[0] != mark:", "if True:"), ("if path in index:", "if path in index and known[0] != index[path][0]:")), "a program that reads every file every time (complaint 2)"),
    ("one locked file hides the files after it", changed(("""problems.append(path + ": cannot be opened")""", """problems.append(path + ": cannot be opened"); break""")), "a program that stops at the first locked file (complaint 3)"),
    ("old words stay in a changed file", changed(("known = (mark, tuple(tokens(data.decode())))", "known = (mark, (known[1] if known else ()) + tuple(tokens(data.decode())))")), "a program that adds new words to the old ones (complaint 4)"),
    ("the old index is changed as well", changed(("    return fresh, dict(added", "    report = dict(added"), ("problems=sorted(problems))", "problems=sorted(problems))\n    index.clear()\n    index.update(fresh)\n    return index, report")), "a program that works inside the index it was given (complaint 5)"),
]


def outcome(source):
    """Runs test_update.py against one version of index.py. Returns (number of tests, first failure)."""
    module = types.ModuleType("index")
    exec(compile(source, "index.py", "exec"), module.__dict__)
    saved = sys.modules.get("index")
    sys.modules["index"] = module
    try:
        space = {"__name__": "test_update"}
        with open("test_update.py", encoding="utf-8") as f:
            exec(compile(f.read(), "test_update.py", "exec"), space)
        tests = [(k, v) for k, v in space.items() if k.startswith("test_") and callable(v)]
        for name, test in tests:
            try:
                test()
            except Exception as e:
                return len(tests), f"{name} failed with {type(e).__name__} {e}".strip()
        return len(tests), None
    finally:
        sys.modules.pop("index")
        if saved is not None:
            sys.modules["index"] = saved


def own():
    if not os.path.isfile("index.py"):
        raise Missing("given the project folder, expected a file index.py, received no such file")
    with open("index.py", encoding="utf-8") as f:
        count, failure = outcome(f.read())
    if failure:
        return f"given your own index.py, expected every test to pass, received: {failure}"
    if count < 5:
        return f"given test_update.py, expected at least 5 tests, received {count}"


def fair():
    failure = outcome(RIGHT)[1]
    if failure:
        return f"given a correct program that stores its entries differently, expected every test to pass, received: {failure}"


def caught(source, given):
    def run():
        if outcome(source)[1] is None:
            return f"given {given}, expected at least one failing test, received none"
    return run


check("your own index passes at least 5 tests", own)
check("another correct program passes too", fair)
for name, source, given in FAULTY:
    check(name, caught(source, given))
finish()
'''),
    ],
    solution=SOLUTION,
    wrong=[
        ("follows links to folders", version(walk_py=swap(WALK_DONE, "entry.is_dir(follow_symlinks=False)", "entry.is_dir()"))),
        ("skips a locked folder without a word", version(walk_py='''
import os


def files_under(root):
    os.listdir(root)
    paths = []
    for folder, folders, files in os.walk(root):
        folders[:] = [name for name in folders if not name.startswith(".")]
        for name in files:
            full = os.path.join(folder, name)
            if not name.startswith(".") and not os.path.islink(full) and os.path.isfile(full):
                paths.append(os.path.relpath(full, root))
    return sorted(paths), []
''')),
        ("finds files that contain any word of the query", version(index_py=swap(swap(INDEX_DONE, 'if wanted and all(word in entry["words"] for word in wanted):', 'if any(word in entry["words"] for word in wanted):'),
                                                                               'sum(entry["words"][word] for word in wanted)', 'sum(entry["words"].get(word, 0) for word in wanted)'))),
        ("takes the stamp after reading", version(index_py=swap(swap(INDEX_DONE, '''            new[path] = {"stamp": stamp, "words": count_words(source.read(path))}
''', '''            words = count_words(source.read(path))
            new[path] = {"stamp": source.stamp(path), "words": words}
'''), '''            # The stamp comes first. If the file changes while it is read, the next update sees it.
''', ""))),
        ("reads a file again only if it is newer", version(index_py=swap(INDEX_DONE, 'index[path]["stamp"] == stamp:', 'index[path]["stamp"][-1:] >= stamp[-1:]:'))),
        ("compares times as decimal numbers", version(disk_py=swap(DISK_DONE, "info.st_mtime_ns", "info.st_mtime"))),
        ("forgets that JSON turns a tuple into a list", version(store_py=swap(STORE_DONE, '"stamp": tuple(stamp)', '"stamp": stamp'))),
        ("tests only the first build", version(test_update_py='''
from index import search, update
from memory import MemoryFolder


def test_one():
    assert search(update({}, MemoryFolder(a="well"))[0], "well") == [("a", 1)]


def test_two():
    assert search(update({}, MemoryFolder(a="well", b="well well"))[0], "well") == [("b", 2), ("a", 1)]


def test_added():
    assert update({}, MemoryFolder(a="well"))[1]["added"] == ["a"]


def test_not_text():
    assert update({}, MemoryFolder(a=b"\\0"))[1]["problems"] == ["a: not text"]


def test_nothing():
    assert update({}, MemoryFolder())[0] == {}
''')),
    ],
    design_choices="""
    **From file to words, or from word to files?** Here each file has its own list of words. Replacing or removing a file is one step, and a search looks at every file. The usual search engine turns it around: each word knows its files. Then a search is almost free, and removing a file means visiting every word it contained. With a few thousand small files and one search per run, the simple form is fast enough. With millions of files it is not.

    **Size and time, or a checksum?** Size and time cost one question to the disk. A checksum notices every change and costs reading the whole file, which is exactly what you want to avoid. Some programs use the stamp first and the checksum only in doubt.

    **Ignore links or follow them carefully?** Following needs a memory of the folders already visited and a rule for links that lead outside. That is worth it for a photo collection built from links. For minutes in year folders, ignoring them is easy to explain, and nobody is surprised.
    """,
    debugging="""
    - “It works if I wait” means that time is part of the cause. Set the times yourself with `os.utime` instead of waiting.
    - If a search is wrong, ask three questions in this order. Is the path in the list? Was the file read again? Are the words right?
    - Print the stamp with `repr` before saving and after loading. `(7, 5)` and `[7, 5]` look similar and are not equal.
    - If a check with a locked file fails only on your computer, test whether you run it as the administrator. For root nothing is locked.
    - A test that waits is slow today and unreliable tomorrow.
    """,
    refactor="""
    The gain of the source is easy to measure: count the lines of a test with a real folder, and of the same test with `MemoryFolder`. Also try something that was out of reach before, such as a file that disappears between two questions.

    What stays mixed is `main`, which loads, refreshes, saves, searches and prints. Ask which of these you would need for a small window with a search field, and move exactly that into a function of its own.
    """,
    extensions=[
        "Show the line of the first hit below each path. Decide whether to store the text in the index or to open the file again, and measure how much larger the index file becomes.",
        "Allow the beginning of a word: `gard*` finds garden and gardens. Then make it fast for 5,000 files, for example with a sorted list of all words and binary search.",
        "Turn the index around, from word to files, behind the same functions. All checks must still pass. Measure when the new form pays off.",
        "Recognise a file that was moved or renamed without a change, and report it as moved instead of removed and added. Which cases stay uncertain?",
    ],
    rubric={
        "requirements": "The query `well pump` gives the two files of the example in the right order. You can say what the program does with links, and what that protects Jonas from.",
        "correctness": "After 60 rounds of random changes a refresh gives the same answers as a fresh build. Deleted files and deleted words cannot be found.",
        "testing": "At least 5 tests on a folder in memory catch all five complaints and pass on a program with different entries. No test sleeps.",
        "design": "`update` works with any source and does not import `os`. Only `disk.py` and `walk.py` know what a real folder is.",
        "reliability": "Loops, pipes, locked folders and disappearing files neither stop nor crash the program. Each one that Jonas can do something about is reported by name. A missing disk leaves the saved index alone.",
        "performance": "The second run opens no file. You can say what it still has to do for each file, and what that costs on a slow disk.",
        "communication": "`reproduce.py` shows the fault in a few lines. Your hand-off explains to Jonas why coffee helped.",
    },
    maintenance=dict(brief="""
    Jonas writes: “The folder `drafts` is full of half sentences, and my editor leaves files such as `may.txt.bak`. I do not want to find them.”

    A file called `.indexignore` at the top of the notes folder may now contain patterns, one per line:

    ```
    # not finished
    drafts/*
    *.bak
    ```

    - A pattern is compared with the whole path below the folder, such as `2024/may.txt.bak`. A `*` stands for any number of characters, also for `/`. `fnmatch.fnmatchcase(path, pattern)` in the standard library does exactly this. Large and small letters are different.
    - Blank lines and lines that start with `#` mean nothing.
    - An ignored file is not opened, not found and not reported as a problem.
    - The patterns are read at every refresh. A file that is ignored from now on leaves the index and is listed as removed. If the pattern is taken out again, the file comes back as added.
    - Without such a file nothing changes. A file with this name deeper in the tree has no effect.
    """, check=KIT + WATCH + r'''
FILES = {"a.txt": "well", "a.txt.bak": "well", "drafts/b.txt": "well", "drafts/x/c.txt": "well", "2024/may.txt": "well", "2024/may.txt.bak": "well", "Drafts.txt": "well"}
KEPT = ["2024/may.txt", "Drafts.txt", "a.txt"]


def patterns():
    with tree(dict(FILES, **{".indexignore": "# not finished\ndrafts/*\n\n*.bak\n"})) as root:
        index, got, read = refresh({}, root)
        what = "seven files and the patterns drafts/* and *.bak"
        return (same(what, report(KEPT), lambda: got) or same(what + ", asked which files were opened", ["Drafts.txt", "a.txt", "may.txt"], lambda: read)
                or same(what + ", and the query 'well'", [(p, 1) for p in KEPT], lambda: find(index, "well")))


def come_and_go():
    with tree(FILES) as root:
        index, _, _ = refresh({}, root)
        put(root, ".indexignore", "*.bak")
        index, got, _ = refresh(index, root)
        why = same("an index of seven files, and then the new pattern *.bak", report(removed=["2024/may.txt.bak", "a.txt.bak"]), lambda: got)
        put(root, ".indexignore", "", 5)
        index, got, _ = refresh(index, root)
        return why or same("the same folder after the pattern was taken out again", report(["2024/may.txt.bak", "a.txt.bak"]), lambda: got)


def quiet():
    with tree({"a.txt": "well", "roof.jpg": b"\x00", "key.jpg": "well", ".indexignore": "*.jpg\n"}) as root:
        os.chmod(os.path.join(root, "key.jpg"), 0)
        return same("a text, a photo, a locked photo and the pattern *.jpg", report(["a.txt"]), lambda: refresh({}, root)[1])


def whole_path():
    with tree({"may.txt": "well", "2024/may.txt": "well", "2024/may1.txt": "well", ".indexignore": "may.txt\n2024/may?.txt\n"}) as root:
        return same("may.txt, 2024/may.txt and 2024/may1.txt with the patterns may.txt and 2024/may?.txt", report(["2024/may.txt"]), lambda: refresh({}, root)[1])


def deeper():
    with tree({"a.txt": "well", "x/b.txt": "well", "x/.indexignore": "*\n"}) as root:
        return same("a file .indexignore inside the folder x", report(["a.txt", "x/b.txt"]), lambda: refresh({}, root)[1])


check("patterns keep files out", patterns)
check("a new pattern removes, a deleted pattern brings back", come_and_go)
check("ignored files cause no problems", quiet)
check("a pattern is compared with the whole path", whole_path)
check("only the file at the top counts", deeper)
finish()
''', solution={"walk.py": WALK_IGNORING}),
    timeout=30,
)

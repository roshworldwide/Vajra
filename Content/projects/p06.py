"""P06 Persistent task manager. Undo, atomic saves, schema versions, and a way back from a damaged file."""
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


import json


class PowerLoss(BaseException):
    """The computer goes dark. No program can catch this in real life."""


class SimulatedDisk:
    """A disk in memory. It can lose power at step n, or be full. Written separately from disk.py."""

    def __init__(self, files=None, crash_at=None, full=False):
        self.files, self.crash_at, self.full, self.steps = dict(files or {}), crash_at, full, 0

    def _step(self):
        self.steps += 1
        if self.crash_at is not None and self.steps >= self.crash_at:
            raise PowerLoss()

    def read(self, path):
        if self.crash_at is not None and self.steps >= self.crash_at:
            raise PowerLoss()
        if path not in self.files:
            raise FileNotFoundError(path)
        return self.files[path]

    def exists(self, path):
        return path in self.files

    def write(self, path, text):
        whole = self.crash_at is None or self.steps + 1 < self.crash_at
        self.files[path] = text if whole and not self.full else text[:len(text) // 2]
        self._step()
        if self.full:
            raise OSError(28, "No space left on device")

    def replace(self, old, new):
        self._step()
        if old not in self.files:
            raise FileNotFoundError(old)
        self.files[new] = self.files.pop(old)

    def delete(self, path):
        self._step()
        if path not in self.files:
            raise FileNotFoundError(path)
        del self.files[path]


def state(*titles):
    """A saved list in the format of version 3."""
    return {"version": 3, "next_id": len(titles) + 1, "undo": [],
            "tasks": [{"id": i, "title": title, "done": False, "tags": []} for i, title in enumerate(titles, 1)]}


def tidy(data):
    """What the brief talks about. A program may store more than that."""
    return data and {k: data.get(k) for k in ("version", "next_id", "undo", "tasks")}


def crashes(files, action):
    """Runs the action on a fresh disk again and again. The power fails at step 1, at step 2 and so on.

    Gives (step, the files that are left) for each run, and (None, files) for the run without a crash."""
    for step in range(1, 60):
        disk = SimulatedDisk(files, crash_at=step)
        try:
            action(disk)
        except PowerLoss:
            yield step, disk.files
            continue
        yield None, disk.files
        return
    raise AssertionError("the action needs more than 60 steps on the disk")


def program(files, *arguments):
    """Runs app.main on a disk in memory. Returns the printed lines, the exit status and the files."""
    main, screen, status, disk = use("app", "main"), io.StringIO(), 0, SimulatedDisk(files)
    with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
        try:
            main(list(arguments), path="tasks.json", disk=disk)
        except SystemExit as e:
            status = e.code or 0
    return screen.getvalue().splitlines(), status, disk.files

'''

TASKS = '''
"""The tasks and everything that can be done with them. Nothing here knows about files."""
from dataclasses import asdict, dataclass, field


@dataclass
class Task:
    id: int
    title: str
    done: bool = False
    tags: list = field(default_factory=list)


class TaskList:
    def __init__(self):
        self.tasks = []
        self.next_id = 1   # a number is never used twice, not even after a task was removed

    def find(self, number):
        for task in self.tasks:
            if task.id == number:
                return task
        raise LookupError(f"There is no task {number}.")

    def add(self, title):
        task = Task(self.next_id, title)
        self.next_id += 1
        self.tasks.append(task)
        return task

    def finish(self, number):
        task = self.find(number)
        task.done = True
        return task

    def remove(self, number):
        task = self.find(number)
        self.tasks.remove(task)
        return task

    def tag(self, number, word):
        task = self.find(number)
        if word not in task.tags:
            task.tags.append(word)
        return task

    def to_data(self):
        """Everything as dictionaries and lists, ready for JSON."""
        return {"version": 3, "next_id": self.next_id, "tasks": [asdict(task) for task in self.tasks]}

    @classmethod
    def from_data(cls, data):
        new = cls()
        new.next_id = data["next_id"]
        new.tasks = [Task(**row) for row in data["tasks"]]
        return new
'''

CLI = '''
"""Turns a line such as "add buy tape" into a change and an answer."""


def run(tasks, line):
    """Carries out one command. Returns the lines to print."""
    words = line.split()
    if len(words) == 0:
        return ["Nothing to do. Try help."]
    if words[0].lower() == "add":
        if len(words) == 1:
            return ["add needs a title"]
        else:
            task = tasks.add(" ".join(words[1:]))
            return [str(task.id) + " " + task.title + " added"]
    elif words[0].lower() == "done":
        if len(words) == 1:
            return ["done needs the number of a task"]
        else:
            out = []
            for word in words[1:]:
                if not word.isdecimal():
                    out.append("done needs the number of a task")
                else:
                    try:
                        task = tasks.find(int(word))
                        if task.done:
                            out.append(str(task.id) + " " + task.title + " was done before")
                        else:
                            tasks.finish(int(word))
                            out.append(str(task.id) + " " + task.title + " done")
                    except LookupError as e:
                        out.append(str(e))
            return out
    elif words[0].lower() == "remove":
        if len(words) == 1:
            return ["remove needs the number of a task"]
        elif not words[1].isdecimal():
            return ["remove needs the number of a task"]
        else:
            try:
                task = tasks.remove(int(words[1]))
                return [str(task.id) + " " + task.title + " removed"]
            except LookupError as e:
                return [str(e)]
    elif words[0].lower() == "tag":
        if len(words) == 1:
            return ["tag needs the number of a task"]
        elif not words[1].isdecimal():
            return ["tag needs the number of a task"]
        elif len(words) == 2:
            return ["tag needs a word"]
        else:
            try:
                task = tasks.tag(int(words[1]), words[2].lower())
                return [str(task.id) + " " + task.title + " #" + " #".join(task.tags)]
            except LookupError as e:
                return [str(e)]
    elif words[0].lower() == "list":
        out = []
        for task in tasks.tasks:
            if len(words) == 1 or words[1].lower() in task.tags:
                if task.done:
                    text = "[x] " + str(task.id) + " " + task.title
                else:
                    text = "[ ] " + str(task.id) + " " + task.title
                for tag in task.tags:
                    text = text + " #" + tag
                out.append(text)
        if len(out) == 0:
            return ["no tasks"]
        return out
    elif words[0].lower() == "help":
        out = []
        out.append("add TITLE        a new task")
        out.append("done NUMBER ...  these tasks are finished")
        out.append("remove NUMBER    delete a task")
        out.append("tag NUMBER WORD  put a word on a task")
        out.append("list [WORD]      all tasks, or those with a word")
        out.append("help             this list")
        return out
    else:
        return ["Unknown command: " + words[0] + ". Try help."]
'''

CLI_UNDO = swap(CLI, '''        out.append("help             this list")
        return out
''', '''        out.append("help             this list")
        out.append("undo             take back the last change")
        return out
    elif words[0].lower() == "undo":
        what = tasks.undo()
        if what is None:
            return ["nothing to undo"]
        else:
            return ["undone: " + what]
''')

APP = '''
"""A task list. Run it with: python3 app.py list"""
import sys

from cli import run
from tasks import TaskList


def main(arguments, path="tasks.json", disk=None):
    tasks = TaskList()
    for title in ("buy tape", "repair the lamp", "call the choir"):
        tasks.add(title)
    for line in run(tasks, " ".join(arguments) or "list"):
        print(line)
    print("(These are examples. Nothing is saved yet.)")


if __name__ == "__main__":
    main(sys.argv[1:])
'''

DISK = '''
"""The few things a program can ask of a disk, once for real and once in memory."""
import os


class Disk:
    """The real disk."""

    def read(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    def write(self, path, text):
        """Returns after the text has really reached the disk. Until then the file may be half full."""
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())

    def replace(self, old, new):
        """Gives the file `old` the name `new`. Happens completely or not at all."""
        os.replace(old, new)

    def exists(self, path):
        return os.path.exists(path)

    def delete(self, path):
        os.remove(path)


class PowerLoss(BaseException):
    """The computer goes dark. After that, the disk keeps what it has and does nothing more."""


class MemoryDisk:
    """A disk for tests. `files` holds the text of each file.

    MemoryDisk(files, crash_at=2) loses power at the second step that changes something. If this
    is a write, half of the text is left. With full=True every write stops halfway with an OSError.
    """

    def __init__(self, files=None, crash_at=None, full=False):
        self.files = dict(files or {})
        self.crash_at = crash_at
        self.full = full
        self.steps = 0

    def _crashes_now(self):
        self.steps += 1
        return self.crash_at is not None and self.steps >= self.crash_at

    def read(self, path):
        if path not in self.files:
            raise FileNotFoundError(path)
        return self.files[path]

    def write(self, path, text):
        half = text[:len(text) // 2]
        if self._crashes_now():
            self.files[path] = half
            raise PowerLoss()
        if self.full:
            self.files[path] = half
            raise OSError(28, "No space left on device")
        self.files[path] = text

    def replace(self, old, new):
        if self._crashes_now():
            raise PowerLoss()
        self.files[new] = self.files.pop(old)

    def exists(self, path):
        return path in self.files

    def delete(self, path):
        if self._crashes_now():
            raise PowerLoss()
        del self.files[path]
'''

STEPS = '''
"""Changes of the file format from one version to the next."""


def two_to_three(data):
    """Version 3 has tags, a counter for new numbers and a history for undo."""
    no_tags = []
    tasks = [dict(task, tags=no_tags) for task in data["tasks"]]
    highest = max((task["id"] for task in tasks), default=0)
    return {"version": 3, "next_id": highest + 1, "tasks": tasks, "undo": []}
'''

OLD_ONE = """
{"tasks": [
  {"text": "paint the door", "done": 1},
  {"text": "find a hat", "done": 0}
]}
"""

OLD_TWO = """
{"version": 2, "tasks": [
  {"id": 2, "title": "repair the lamp", "done": false},
  {"id": 5, "title": "call the choir", "done": true},
  {"id": 6, "title": "copy the script", "done": false},
  {"id": 9, "title": "borrow a ladder", "done": false}
]}
"""

SMALLEST = """
{"version": 2, "tasks": []}
"""

TESTS = '''
"""Tests for save and load in store.py. Every function whose name starts with test_ is run."""
from disk import MemoryDisk
from store import load, save

TASKS = {"version": 3, "next_id": 2, "undo": [], "tasks": [{"id": 1, "title": "buy tape", "done": False, "tags": []}]}


def test_what_was_saved_can_be_loaded():
    disk = MemoryDisk()
    save("t.json", TASKS, disk)
    assert load("t.json", disk)["tasks"] == TASKS["tasks"]
'''

TASKS_DONE = swap(swap(swap(swap(swap(swap(swap(swap(TASKS, '''from dataclasses import asdict, dataclass, field
''', '''from copy import deepcopy
from dataclasses import asdict, dataclass, field

STEPS_BACK = 20
'''), '''        self.next_id = 1   # a number is never used twice, not even after a task was removed
''', '''        self.next_id = 1   # a number is never used twice, not even after a task was removed
        self.history = []  # pairs: the name of a change, and all tasks as they were before it

    def remember(self, change):
        """Call this directly before a change. The rows are copies, so later changes do not reach them."""
        self.history.append([change, [asdict(task) for task in self.tasks]])
        del self.history[:-STEPS_BACK]

    def undo(self):
        """Takes back the last change and returns its name, or None if there is nothing to take back."""
        if not self.history:
            return None
        change, rows = self.history.pop()
        self.tasks = [Task(**row) for row in rows]
        return change
'''), '''        task = Task(self.next_id, title)
''', '''        self.remember(f"add {title}")
        task = Task(self.next_id, title)
'''), '''        task.done = True
''', '''        if not task.done:
            self.remember(f"finish {task.title}")
        task.done = True
'''), '''        self.tasks.remove(task)
''', '''        self.remember(f"remove {task.title}")
        self.tasks.remove(task)
'''), '''            task.tags.append(word)
''', '''            self.remember(f"tag {task.title} {word}")
            task.tags.append(word)
'''), '''"tasks": [asdict(task) for task in self.tasks]}
''', '''"tasks": [asdict(task) for task in self.tasks],
                "undo": deepcopy(self.history)}
'''), '''        new.next_id = data["next_id"]
''', '''        new.next_id = data["next_id"]
        new.history = deepcopy(data["undo"])
''')

CLI_DONE = '''
"""Turns a line such as "add buy tape" into a change and an answer."""


def with_number(command, word, action):
    """The answer of action(number), or a sentence that says what is wrong with the number."""
    if not word.isdecimal():
        return f"{command} needs the number of a task"
    try:
        return action(int(word))
    except LookupError as e:
        return str(e)


def label(task):
    return "".join([f"{task.id} {task.title}"] + [f" #{tag}" for tag in task.tags])


def add(tasks, words):
    if not words:
        return ["add needs a title"]
    task = tasks.add(" ".join(words))
    return [f"{task.id} {task.title} added"]


def done(tasks, words):
    def finish(number):
        task = tasks.find(number)
        if task.done:
            return f"{task.id} {task.title} was done before"
        tasks.finish(number)
        return f"{task.id} {task.title} done"
    return [with_number("done", word, finish) for word in words or [""]]


def remove(tasks, words):
    def take_away(number):
        task = tasks.remove(number)
        return f"{task.id} {task.title} removed"
    return [with_number("remove", words[0] if words else "", take_away)]


def tag(tasks, words):
    if len(words) == 1 and words[0].isdecimal():
        return ["tag needs a word"]
    return [with_number("tag", words[0] if words else "", lambda number: label(tasks.tag(number, words[1].lower())))]


def show(tasks, words):
    chosen = [task for task in tasks.tasks if not words or words[0].lower() in task.tags]
    return [("[x] " if task.done else "[ ] ") + label(task) for task in chosen] or ["no tasks"]


def show_help(tasks, words):
    return [text for _, text in COMMANDS.values()]


def undo(tasks, words):
    change = tasks.undo()
    return ["nothing to undo" if change is None else f"undone: {change}"]


COMMANDS = {
    "add": (add, "add TITLE        a new task"),
    "done": (done, "done NUMBER ...  these tasks are finished"),
    "remove": (remove, "remove NUMBER    delete a task"),
    "tag": (tag, "tag NUMBER WORD  put a word on a task"),
    "list": (show, "list [WORD]      all tasks, or those with a word"),
    "help": (show_help, "help             this list"),
    "undo": (undo, "undo             take back the last change"),
}


def run(tasks, line):
    """Carries out one command. Returns the lines to print."""
    words = line.split()
    if not words:
        return ["Nothing to do. Try help."]
    if words[0].lower() not in COMMANDS:
        return [f"Unknown command: {words[0]}. Try help."]
    command, _ = COMMANDS[words[0].lower()]
    return command(tasks, words[1:])
'''

STEPS_DONE = '''
"""Changes of the file format from one version to the next."""


def one_to_two(data):
    """Version 2 numbers the tasks, says title instead of text, and stores done as true or false."""
    tasks = [{"id": number, "title": task["text"], "done": bool(task["done"])}
             for number, task in enumerate(data["tasks"], 1)]
    return {"version": 2, "tasks": tasks}


def two_to_three(data):
    """Version 3 has tags, a counter for new numbers and a history for undo."""
    tasks = [dict(task, tags=[]) for task in data["tasks"]]   # a new list for every task
    highest = max((task["id"] for task in tasks), default=0)
    return {"version": 3, "next_id": highest + 1, "tasks": tasks, "undo": []}
'''

STORE_DONE = '''
"""Keeps a task list in a file, so that neither a power cut nor a damaged file loses it.

Beside tasks.json there is tasks.json.bak, the list before the last change. Both are only ever
replaced by a finished file, so at every moment both are whole.
"""
import json

from steps import one_to_two, two_to_three

VERSION = 3
UPGRADES = {1: one_to_two, 2: two_to_three}


class NewerVersion(ValueError):
    """The file comes from a newer program. It is fine, and this program must not touch it."""


class Damaged(ValueError):
    """The file is not a task list, or it is missing although there is a copy."""


def is_task_list(data):
    """Whether everything in the newest format is there and has the right type."""
    tasks = data["tasks"]
    numbers = [task["id"] for task in tasks]
    return (all(set(task) == {"id", "title", "done", "tags"} for task in tasks)
            and all(type(task["title"]) is str and type(task["done"]) is bool for task in tasks)
            and all(type(task["tags"]) is list and all(type(tag) is str for tag in task["tags"]) for task in tasks)
            and all(type(number) is int for number in numbers + [data["next_id"]])
            and len(set(numbers)) == len(numbers)
            and data["next_id"] > max(numbers, default=0)
            and type(data["undo"]) is list)


def understand(text):
    """The task list in a text, in the newest format."""
    try:
        data = json.loads(text)
        version = data.get("version", 1)
        if type(version) is int and version > VERSION:
            raise NewerVersion(f"This list was saved by a newer program (version {version}, this one knows {VERSION}).")
        while version != VERSION:
            data = UPGRADES[version](data)
            version = data["version"]
        fine = is_task_list(data)
    except NewerVersion:
        raise
    except (ValueError, LookupError, TypeError, AttributeError):
        fine = False
    if not fine:
        raise Damaged("This is not a task list.")
    return data


def read_text(path, disk):
    try:
        return disk.read(path)
    except UnicodeDecodeError:
        raise Damaged(f"{path} is not a text.") from None


def write_whole(path, text, disk):
    """Whoever looks at `path` sees the old text or the new one, and never a part."""
    disk.write(path + ".new", text)
    disk.replace(path + ".new", path)


def load(path, disk):
    """The saved list in the newest format, or None if nothing was ever saved. Never writes."""
    if disk.exists(path):
        return understand(read_text(path, disk))
    if disk.exists(path + ".bak"):
        raise Damaged(f"{path} is missing.")
    return None


def save(path, data, disk):
    """Saves the list and keeps the one before it, unless that one is damaged."""
    try:
        if load(path, disk) is not None:
            write_whole(path + ".bak", disk.read(path), disk)
    except Damaged:
        pass
    write_whole(path, json.dumps(data, indent=1), disk)


def restore(path, disk):
    """Puts the copy in the place of a damaged or missing file. Returns a sentence about it."""
    copy = path + ".bak"
    try:
        text = read_text(copy, disk) if disk.exists(copy) else ""
        understand(text)
    except Damaged:
        raise Damaged(f"{path} cannot be read and there is no good copy. Nothing was changed.") from None
    note = f"{path} was missing."
    if disk.exists(path):
        number = 1
        while disk.exists(f"{path}.damaged-{number}"):
            number += 1
        disk.replace(path, f"{path}.damaged-{number}")
        note = f"{path} was damaged and is now called {path}.damaged-{number}."
    write_whole(path, text, disk)
    return note + " Here is the list before the last change."
'''

APP_DONE = '''
"""A task list. Run it with: python3 app.py add buy tape"""
import sys

from cli import run
from disk import Disk
from store import Damaged, NewerVersion, load, restore, save
from tasks import TaskList


def main(arguments, path="tasks.json", disk=None):
    disk = disk or Disk()
    notes = []
    status = 0
    try:
        try:
            data = load(path, disk)
        except Damaged:
            notes.append(restore(path, disk))
            data = load(path, disk)
        tasks = TaskList() if data is None else TaskList.from_data(data)
        before = tasks.to_data()
        if arguments:
            answer = run(tasks, " ".join(arguments))
        else:
            answer = run(tasks, "list") + run(tasks, "help")
        if tasks.to_data() != before:
            save(path, tasks.to_data(), disk)
    except (NewerVersion, Damaged) as e:
        answer, status = [str(e)], 1
    except OSError as e:
        answer, status = [f"The disk refused: {e.strerror}"], 1
    for line in notes + answer:   # only now, because an answer is a promise that the change is saved
        print(line)
    if status:
        sys.exit(status)


if __name__ == "__main__":
    main(sys.argv[1:])
'''

SMALLEST_DONE = """
{"version": 2, "tasks": [
  {"id": 1, "title": "a", "done": false},
  {"id": 2, "title": "b", "done": false}
]}
"""

TESTS_DONE = '''
"""Tests for save and load in store.py. Every function whose name starts with test_ is run."""
import json

from disk import MemoryDisk, PowerLoss
from store import Damaged, NewerVersion, load, save


def tasks(*titles):
    rows = [{"id": i, "title": title, "done": False, "tags": []} for i, title in enumerate(titles, 1)]
    return {"version": 3, "next_id": len(titles) + 1, "undo": [], "tasks": rows}


def titles(files):
    """What a program finds that starts with these files."""
    data = load("t.json", MemoryDisk(files))
    return data and [task["title"] for task in data["tasks"]]


def refuses(error, files):
    try:
        load("t.json", MemoryDisk(files))
    except error:
        return True
    return False


OLD = json.dumps(tasks("old"))


def test_what_was_saved_can_be_loaded():
    disk = MemoryDisk()
    save("t.json", tasks("buy tape"), disk)
    assert load("t.json", disk)["tasks"] == tasks("buy tape")["tasks"]


def test_nothing_was_ever_saved():
    assert load("t.json", MemoryDisk()) is None


def test_a_power_cut_at_any_step_leaves_the_old_list_or_the_new_one():
    for step in range(1, 50):
        disk = MemoryDisk({"t.json": OLD}, crash_at=step)
        try:
            save("t.json", tasks("old", "new"), disk)
        except PowerLoss:
            assert titles(disk.files) in (["old"], ["old", "new"]), step
        else:
            break
    assert titles(disk.files) == ["old", "new"]


def test_a_newer_file_is_refused():
    assert refuses(NewerVersion, {"t.json": json.dumps(dict(tasks("old"), version=4))})


def test_a_damaged_file_is_not_an_empty_list():
    assert refuses(Damaged, {"t.json": OLD[:30]})


def test_saving_keeps_the_list_before():
    disk = MemoryDisk({"t.json": OLD})
    save("t.json", tasks("old", "new"), disk)
    assert titles({"t.json": disk.files["t.json.bak"]}) == ["old"]


def test_a_damaged_file_never_replaces_the_good_copy():
    disk = MemoryDisk({"t.json": OLD[:30], "t.json.bak": OLD})
    save("t.json", tasks("new"), disk)
    assert titles({"t.json": disk.files["t.json.bak"]}) == ["old"]
'''

SOLUTION = {"tasks.py": TASKS_DONE, "cli.py": CLI_DONE, "steps.py": STEPS_DONE, "store.py": STORE_DONE, "app.py": APP_DONE,
            "smallest.json": SMALLEST_DONE, "test_store.py": TESTS_DONE}


def version(**changes):
    """The reference solution with some files replaced."""
    return dict(SOLUTION, **{name.replace("_py", ".py"): body for name, body in changes.items()})


TASKS_REVISION = swap(swap(swap(TASKS_DONE, '''        self.history = []  #''', '''        self.revision = 0  # how often the list was saved when this program read it
        self.history = []  #'''), '''                "undo": deepcopy(self.history)}
''', '''                "undo": deepcopy(self.history), "revision": self.revision}
'''), '''        new.next_id = data["next_id"]
''', '''        new.next_id = data["next_id"]
        new.revision = data.get("revision", 0)
''')

STORE_REVISION = swap(swap(swap(swap(STORE_DONE, '''def is_task_list(data):
''', '''class Conflict(ValueError):
    """Somebody else saved the list after this program had read it."""


def is_task_list(data):
'''), '''            and type(data["undo"]) is list)
''', '''            and type(data["undo"]) is list
            and type(data.get("revision", 0)) is int)
'''), '''    """Saves the list and keeps the one before it, unless that one is damaged."""
    try:
        if load(path, disk) is not None:
            write_whole''', '''    """Saves the list and keeps the one before it, unless that one is damaged.

    The revision says on which list the change was based. If the file has another one, somebody was
    faster. Between this look and the last replace a small gap remains, which only a lock could close.
    """
    revision = data.get("revision", 0)
    try:
        current = load(path, disk)
        if current is not None:
            if current.get("revision", 0) != revision:
                raise Conflict("Somebody else has changed the list. Nothing was saved. Please repeat the command.")
            write_whole'''), "json.dumps(data, indent=1)", "json.dumps(dict(data, revision=revision + 1), indent=1)")

APP_REVISION = swap(swap(APP_DONE, "import Damaged, NewerVersion,", "import Conflict, Damaged, NewerVersion,"), "except (NewerVersion, Damaged) as e:", "except (Conflict, NewerVersion, Damaged) as e:")

project(
    id="P06", kind="foundation", title="A task list that survives a power cut", minutes=780,
    prereqs=["B03-L08", "E02-L04", "E03-L01", "E03-L03", "E06-L03", "E06-L04", "E09-L04"],
    story="""
    Sanna is the stage manager of an amateur theatre. In the weeks before a premiere, Sanna's list has more than a hundred entries: lamps to repair, hats to find, people to call. It lives on the old laptop behind the stage, whose battery is so weak that the machine goes dark whenever somebody trips over the cable.

    Last month that happened while the list was being saved. Afterwards the file was half as long as before and could not be opened. Sanna rebuilt the list from memory, and on opening night there was no ladder.

    You build a small task manager for the command line. It can take back a mistake, and it never loses more than the change that was being made at the moment the light went out. It also has to read the lists that two older programs left behind.
    """,
    constraints="""
    - Whatever happens during a save, afterwards the file holds the old list or the new one, completely.
    - The program never overwrites something that it could not read.
    - An answer such as “added” is printed only when the change is saved.
    - The number of a task is never used for a second task.
    - One program uses the file at a time. (This holds until the change request.)
    - Everything that touches the disk goes through the object `disk`, so that a power cut can be tested.
    - Python 3.9 or newer, without extra packages.
    """,
    files={"app.py": APP, "tasks.py": TASKS, "cli.py": CLI, "disk.py": DISK, "steps.py": STEPS, "old_one.json": OLD_ONE, "old_two.json": OLD_TWO,
           "smallest.json": SMALLEST, "test_store.py": TESTS},
    milestones=[
        dict(title="Take it back", brief="""
        Sanna types `remove 3` and means 4. Give `TaskList` in `tasks.py` a method `undo()`. It takes back the last change and returns its name. If there is nothing to take back, it returns `None`.

        | Change | Its name |
        |---|---|
        | `add("buy tape")` | `add buy tape` |
        | `finish(1)` | `finish buy tape` |
        | `remove(1)` | `remove buy tape` |
        | `tag(1, "props")` | `tag buy tape props` |

        - Several calls go back several changes, the latest first. The last 20 changes can be taken back, older ones are forgotten.
        - A task that was removed returns to its old position in the list.
        - Something that changes nothing is not a change: finishing a task that is done, adding a tag that is there, or naming a number that does not exist.
        - A number is still never used twice. If `add` gave number 4 and was taken back, the next task gets 5.
        - The program ends after each command. So the history must be part of what `to_data()` returns under the name `"undo"`, and `from_data` must bring it back. JSON has to be able to store it.

        Then add the command to `cli.py`. It answers `undone: remove buy tape` or `nothing to undo`. The help gets one more line at the end:

        ```
        undo             take back the last change
        ```

        Before you write anything, decide what you remember: how to reverse each change, or how everything looked before. Both work. If you keep the old state, make sure that later changes cannot reach it.
        """, check=KIT + r'''
def rows(tasks):
    return [(t.id, t.title, t.done, list(t.tags)) for t in tasks.tasks]


def filled(*titles):
    tasks = use("tasks", "TaskList")()
    if not hasattr(tasks, "undo"):
        raise Missing("given tasks.py, expected TaskList to have a method undo, received no such method")
    for title in titles:
        tasks.add(title)
    return tasks


def through_json(tasks):
    return use("tasks", "TaskList").from_data(json.loads(json.dumps(tasks.to_data())))


STORY = [("add", "buy tape"), ("add", "find a hat"), ("tag", 1, "props"), ("finish", 1), ("tag", 1, "shop"), ("remove", 1), ("add", "call Ida"), ("finish", 2)]
NAMES = ["add buy tape", "add find a hat", "tag buy tape props", "finish buy tape", "tag buy tape shop", "remove buy tape", "add call Ida", "finish find a hat"]


def back(between=lambda tasks: tasks):
    tasks, seen = filled(), []
    for step in STORY:
        seen.append(rows(tasks))
        getattr(tasks, step[0])(*step[1:])
        tasks = between(tasks)
    for i in reversed(range(len(STORY))):
        given = f"the changes {NAMES[:i + 1]} and then undo"
        why = same(given, NAMES[i], tasks.undo) or same(given + ", as (number, title, done, tags)", seen[i], lambda: rows(tasks))
        if why:
            return why
        tasks = between(tasks)
    return same("a list on which everything was taken back", None, tasks.undo)


def position():
    tasks = filled("a", "b", "c")
    tasks.remove(2)
    tasks.undo()
    return same("the tasks a, b, c after remove 2 and undo", ["a", "b", "c"], lambda: [t.title for t in tasks.tasks])


def no_change():
    tasks = filled("a")
    tasks.tag(1, "x")
    tasks.finish(1)
    tasks.finish(1)
    tasks.tag(1, "x")
    for action in (tasks.finish, tasks.remove, lambda n: tasks.tag(n, "y")):
        try:
            action(7)
        except LookupError:
            pass
    return same("a task that was tagged and finished, then five calls that change nothing, then undo", "finish a", tasks.undo) or same("a second undo after that", "tag a x", tasks.undo)


def numbers():
    tasks = filled("a", "b")
    tasks.undo()
    return same("two tasks, undo and a new task", [1, 3], lambda: (tasks.add("c"), [t.id for t in tasks.tasks])[1])


def twenty():
    tasks = filled(*(f"task {i}" for i in range(1, 26)))
    return same("25 new tasks and then 21 times undo", [f"add task {i}" for i in range(25, 5, -1)] + [None], lambda: [tasks.undo() for _ in range(21)])


def command():
    run, tasks = use("cli", "run"), filled("buy tape")
    return (same("the lines 'remove 1', 'undo', 'undo' and 'UNDO'", [["1 buy tape removed"], ["undone: remove buy tape"], ["undone: add buy tape"], ["nothing to undo"]],
                 lambda: [run(tasks, line) for line in ("remove 1", "undo", "undo", "UNDO")])
            or same("the last line of help", "undo             take back the last change", lambda: run(tasks, "help")[-1]))


check("eight changes and all the way back", back)
check("a removed task returns to its place", position)
check("what changes nothing is not a step", no_change)
check("numbers are not used again", numbers)
check("the last 20 changes are kept", twenty)
check("undo works after a restart", lambda: back(through_json))
check("the undo command", command)
finish()
'''),
        dict(title="Pull the plug", brief="""
        Now the list has to stay. Write a new file `store.py` with two functions:

        - `save(path, data, disk)` stores what `to_data()` returned, as JSON.
        - `load(path, disk)` returns the same data, or `None` if nothing was ever saved.

        Both touch files only through `disk`. Read `disk.py` first. A `Disk` is the real one. A `MemoryDisk(files, crash_at=2)` loses power at the second step that changes something. If that step is a `write`, half of the text is left. This is what happened to Sanna.

        **The power may fail at every single step of `save`. Afterwards `load` gives the old list or the new one, completely.** One operation in `disk.py` happens completely or not at all. Build on that one.

        - A helper file that a crash left behind does not disturb the next save. After a first save that worked, only the list itself is there.
        - If the disk is full, `write` raises an `OSError`. `save` lets it through, and the old list is still there.

        Then connect `app.py`. `main(arguments, path="tasks.json", disk=None)` uses the real disk if none is given.

        ```
        python3 app.py add buy tape
        1 buy tape added
        python3 app.py list
        [ ] 1 buy tape
        ```

        - The answer is printed after the save, never before it. If the power fails during the save, nothing has been promised.
        - A command that changes nothing does not write.
        - For an `OSError` it prints `The disk refused: No space left on device`, with the reason from `strerror`, and no other answer. The exit status is 1.
        - Without arguments the program prints the list and below it the help. The examples from the start are gone.
        """, check=KIT + r'''
def titles(data):
    return data and [task["title"] for task in data["tasks"]]


def round_trip():
    save, load, disk, data = use("store", "save"), use("store", "load"), SimulatedDisk(), state("buy tape", "find a hät")
    save("tasks.json", data, disk)
    return same("two tasks, saved and loaded", data, lambda: tidy(load("tasks.json", disk))) or same("an empty disk", None, lambda: load("tasks.json", SimulatedDisk()))


def power(files, before):
    save, load = use("store", "save"), use("store", "load")
    for step, left in crashes(files, lambda disk: save("tasks.json", state("old", "new"), disk)):
        want = [["old", "new"]] if step is None else [before, ["old", "new"]]
        try:
            got = titles(load("tasks.json", SimulatedDisk(left)))
        except Exception as e:
            got = trouble(e)
        if got not in want:
            return f"given the list {before} and a save of ['old', 'new'] with {'no power cut' if step is None else f'a power cut at step {step}'}, expected {' or '.join(map(str, want))} afterwards, received {got!r}"


def leftovers():
    save, disk = use("store", "save"), SimulatedDisk(crash_at=1)
    try:
        save("tasks.json", state("long " * 50), disk)
    except PowerLoss:
        pass
    again = SimulatedDisk(disk.files)
    save("tasks.json", state("a"), again)
    return (same("a power cut in the first save and a second save that works", ["tasks.json"], lambda: sorted(again.files))
            or same("the list after that", ["a"], lambda: titles(use("store", "load")("tasks.json", again))))


def full():
    save, old = use("store", "save"), json.dumps(state("old"))
    disk = SimulatedDisk({"tasks.json": old}, full=True)
    try:
        save("tasks.json", state("new"), disk)
        return "given a full disk, expected save to let the OSError through, received no error"
    except OSError:
        pass
    why = same("a full disk, the list afterwards", ["old"], lambda: titles(use("store", "load")("tasks.json", SimulatedDisk(disk.files))))
    if why:
        return why
    screen, status, disk = io.StringIO(), 0, SimulatedDisk({"tasks.json": old}, full=True)
    with contextlib.redirect_stdout(screen):
        try:
            use("app", "main")(["add", "new"], path="tasks.json", disk=disk)
        except SystemExit as e:
            status = e.code
    return same("a full disk and the command add new", (["The disk refused: No space left on device"], 1), lambda: (screen.getvalue().splitlines(), status))


def restart():
    files = {}
    for line, want in (("add buy tape", ["1 buy tape added"]), ("add find a hat", ["2 find a hat added"]), ("done 1", ["1 buy tape done"]), ("remove 2", ["2 find a hat removed"]),
                       ("list", ["[x] 1 buy tape"]), ("undo", ["undone: remove find a hat"]), ("undo", ["undone: finish buy tape"]), ("list", ["[ ] 1 buy tape", "[ ] 2 find a hat"])):
        lines, status, files = program(files, *line.split())
        why = same(f"the command {line}, with a new start for each command", (want, 0), lambda: (lines, status))
        if why:
            return why
    lines = program(files)[0]
    return same("no arguments", (["[ ] 1 buy tape", "[ ] 2 find a hat"], "add TITLE        a new task", "undo             take back the last change"), lambda: (lines[:2], lines[2], lines[-1]))


def promise():
    old = json.dumps(state("old"))
    for step in range(1, 60):
        disk, screen = SimulatedDisk({"tasks.json": old}, crash_at=step), io.StringIO()
        try:
            with contextlib.redirect_stdout(screen):
                use("app", "main")(["add", "new"], path="tasks.json", disk=disk)
        except PowerLoss:
            if screen.getvalue():
                return f"given the command add new and a power cut at step {step} of saving, expected no answer yet, received {screen.getvalue()!r}"
            continue
        return same("the command add new without a power cut", "2 new added\n", screen.getvalue)


def quiet():
    disk = SimulatedDisk({"tasks.json": json.dumps(state("a"))})
    for line in ("list", "help", "done 9", "undo", "nonsense"):
        with contextlib.redirect_stdout(io.StringIO()):
            use("app", "main")(line.split(), path="tasks.json", disk=disk)
        if disk.steps:
            return f"given the command {line}, which changes nothing, expected no step that changes the disk, received {disk.steps}"


def real():
    with tempfile.TemporaryDirectory() as folder:
        path, screen = os.path.join(folder, "tasks.json"), io.StringIO()
        with contextlib.redirect_stdout(screen):
            use("app", "main")(["add", "buy tape"], path=path)
            use("app", "main")(["list"], path=path)
        return same("the commands add buy tape and list on the real disk", ["1 buy tape added", "[ ] 1 buy tape"], screen.getvalue().splitlines) or same("the folder afterwards", ["tasks.json"], lambda: os.listdir(folder))


check("saved and loaded", round_trip)
check("a power cut at every step", lambda: power({"tasks.json": json.dumps(state("old"))}, ["old"]) or power({}, None))
check("a crash leaves nothing that disturbs", leftovers)
check("a full disk", full)
check("the program remembers", restart)
check("no answer before the save", promise)
check("commands that change nothing do not write", quiet)
check("the real disk", real)
finish()
'''),
        dict(title="Lists from older programs", brief="""
        Two older programs have left lists behind. The file format has a version, and your own format is number 3.

        | Version | How to recognise it | A task |
        |---|---|---|
        | 1 | there is no `"version"` | `{"text": "find a hat", "done": 0}` |
        | 2 | `"version": 2` | `{"id": 2, "title": "find a hat", "done": false}` |
        | 3 | `"version": 3` | as in `to_data()` |

        `steps.py` already has `two_to_three(data)`. Write `one_to_two(data)` beside it. The tasks get the numbers 1, 2, 3 in their order, `text` becomes `title`, and `done` becomes `true` or `false`. The result has `"version": 2`.

        Then teach `load` to go up step by step until version 3 is reached. A list of version 1 takes both steps. A direct way from 1 to 3 would be a third function to maintain, and with version 4 a fourth and a fifth.

        - `load` always returns version 3, and it writes nothing. The old file stays as it is until the first change is saved.
        - If the version is higher than 3, a newer program wrote the file. Raise `NewerVersion`, a class that you define in `store.py` as a kind of `ValueError`. The message is `This list was saved by a newer program (version 4, this one knows 3).`
        - The program prints this message and ends with status 1. It does this for every command, and the file stays untouched. Guessing here would destroy what the newer program knows and yours does not.

        `old_one.json` and `old_two.json` are examples to try.
        """, check=KIT + "OLD_ONE = '''" + OLD_ONE.lstrip("\n") + "'''\nOLD_TWO = '''" + OLD_TWO.lstrip("\n") + "'''\n" + r'''
def task(number, title, done):
    return {"id": number, "title": title, "done": done, "tags": []}


ONE = {"version": 3, "next_id": 3, "undo": [], "tasks": [task(1, "paint the door", True), task(2, "find a hat", False)]}
TWO = {"version": 3, "next_id": 10, "undo": [], "tasks": [task(2, "repair the lamp", False), task(5, "call the choir", True), task(6, "copy the script", False), task(9, "borrow a ladder", False)]}


def loaded(text, want, given):
    disk = SimulatedDisk({"tasks.json": text})
    return (same(given, want, lambda: tidy(use("store", "load")("tasks.json", disk)))
            or same(f"{given}, the files after load", {"tasks.json": text}, lambda: disk.files))


def newer():
    load, error = use("store", "load"), use("store", "NewerVersion")
    for number in (4, 12):
        text = json.dumps({"version": number, "groups": [{"tasks": []}]})
        want = f"This list was saved by a newer program (version {number}, this one knows 3)."
        try:
            got = load("tasks.json", SimulatedDisk({"tasks.json": text}))
        except error as e:
            if not isinstance(e, ValueError):
                return "given the class NewerVersion, expected a kind of ValueError, received another kind of exception"
            why = same(f"a file of version {number}", want, lambda: str(e))
        except Exception as e:
            return f"given a file of version {number}, expected NewerVersion, received {trouble(e)}"
        else:
            return f"given a file of version {number}, expected NewerVersion, received {got!r}"
        for line in ("list", "add buy tape", "undo"):
            why = why or same(f"a file of version {number} and the command {line}", ([want], 1, {"tasks.json": text}), lambda: program({"tasks.json": text}, *line.split()))
        if why:
            return why


def first_change():
    for text, want, number in ((OLD_ONE, ["[x] 1 paint the door", "[ ] 2 find a hat", "[ ] 3 buy tape"], 3),
                               (OLD_TWO, ["[ ] 2 repair the lamp", "[x] 5 call the choir", "[ ] 6 copy the script", "[ ] 9 borrow a ladder", "[ ] 10 buy tape"], 10)):
        lines, status, files = program({"tasks.json": text}, "add", "buy", "tape")
        given = f"a file of version {json.loads(text).get('version', 1)} and the command add buy tape"
        why = (same(given, ([f"{number} buy tape added"], 0), lambda: (lines, status)) or same(f"{given}, the version in the file", 3, lambda: json.loads(files["tasks.json"])["version"])
               or same(f"{given}, then list", want, lambda: program(files, "list")[0]))
        if why:
            return why


check("one step from 1 to 2", lambda: same("the data of old_one.json", {"version": 2, "tasks": [{"id": 1, "title": "paint the door", "done": True}, {"id": 2, "title": "find a hat", "done": False}]},
                                         lambda: use("steps", "one_to_two")(json.loads(OLD_ONE))))
check("a list of version 1", lambda: loaded(OLD_ONE, ONE, "the file old_one.json") or loaded('{"tasks": []}', state(), "a file of version 1 without tasks"))
check("a list of version 2", lambda: loaded(OLD_TWO, TWO, "the file old_two.json"))
check("a list of version 3 stays as it is", lambda: loaded(json.dumps(state("a", "b")), state("a", "b"), "a file of version 3 with two tasks"))
check("a newer file is refused and not touched", newer)
check("the first change saves the new format", first_change)
finish()
'''),
        dict(title="One tag, four tasks", kind="debug", brief="""
        Sanna opened the list of the second old program, `old_two.json`, and reports:

        “I typed `tag 2 electric`, for the lamp. The answer looked right. But then `list` showed *#electric* on **every** task, also on the choir. My colleague has the same old file, added a task first and tagged the lamp afterwards. There, only the lamp has the tag.”

        The error is in code that was supplied, not in yours.

        1. Reproduce both reports. Copy `old_two.json` to `tasks.json`, or call `main` with another `path`.
        2. The two reports differ in one step. What does the program do to the list in this step, apart from adding a task?
        3. Make the example smaller, until nothing can be left out. Put the smallest list that still shows the fault into `smallest.json`, in the format of version 2. The file is there and holds no task yet. The check takes your list, leaves out one task at a time, and expects the fault to disappear each time.
        4. Repair the cause in `steps.py`. If you only repair the place where the tags are shown or added, the next feature will meet the same fault.
        """, check=KIT + "OLD_TWO = '''" + OLD_TWO.lstrip("\n") + "'''\nFAULTY = '''" + STEPS.lstrip("\n") + "'''\n" + r'''
def spreads(step, data):
    """Whether a tag on one task appears on another one after this step."""
    tasks = step(data)["tasks"]
    for task in tasks:
        task["tags"].append("x")
        if any(other["tags"] for other in tasks if other is not task):
            return True
        task["tags"].clear()
    return False


space = {}
exec(compile(FAULTY, "steps.py", "exec"), space)
faulty = space["two_to_three"]


def smallest():
    if not os.path.isfile("smallest.json"):
        raise Missing("given the project folder, expected a file smallest.json, received no such file")
    with open("smallest.json", encoding="utf-8") as f:
        text = f.read()
    try:
        data = json.loads(text)
        assert data["version"] == 2
        assert all(set(task) == {"id", "title", "done"} for task in data["tasks"])
    except Exception:
        raise Missing(f"given smallest.json, expected a list in the format of version 2, received {text[:200]!r}")
    return data


def shows():
    data = smallest()
    if not spreads(faulty, data):
        return f"given smallest.json with {len(data['tasks'])} tasks and the supplied steps.py, expected a tag on one task to appear on another, received no such fault"


def nothing_to_spare():
    data = smallest()
    if not data["tasks"]:
        return "given smallest.json, expected a list with tasks, received none"
    for i, task in enumerate(data["tasks"]):
        if spreads(faulty, dict(data, tasks=data["tasks"][:i] + data["tasks"][i + 1:])):
            return f"given smallest.json without the task {task['title']!r}, expected the fault to be gone, received the fault again, so this task can be left out"


def report():
    files = program({"tasks.json": OLD_TWO}, "tag", "2", "electric")[2]
    why = same("old_two.json, tag 2 electric, then list", ["[ ] 2 repair the lamp #electric", "[x] 5 call the choir", "[ ] 6 copy the script", "[ ] 9 borrow a ladder"], lambda: program(files, "list")[0])
    files = program(files, "tag", "6", "paper")[2]
    return why or same("the same, then tag 6 paper and list paper", ["[ ] 6 copy the script #paper"], lambda: program(files, "list", "paper")[0])


def cause():
    if spreads(use("steps", "two_to_three"), json.loads(OLD_TWO)):
        return "given old_two.json and your two_to_three, expected a list of tags for each task, received tasks that share one list"


def rest():
    data = json.loads(OLD_TWO)
    want = {"version": 3, "next_id": 10, "undo": [], "tasks": [dict(task, tags=[]) for task in data["tasks"]]}
    return same("the data of old_two.json", want, lambda: use("steps", "two_to_three")(data)) or same("the old data after the step", json.loads(OLD_TWO), lambda: data)


check("your small list shows the fault", shows)
check("nothing can be left out of it", nothing_to_spare)
check("the lamp alone gets the tag", report)
check("the cause in steps.py is repaired", cause)
check("the step does the rest as before", rest)
finish()
'''),
        dict(title="When the file is damaged anyway", brief="""
        A disk can fail, and people open files in the wrong editor. Then Sanna needs yesterday's list and not an error message.

        **A copy.** Before `save` replaces a list, it keeps the old one as `tasks.json.bak` (the path with `.bak` behind it). Even if the power fails, both files are whole at every moment. A damaged file must never replace a good copy.

        **Noticing.** `load` raises `Damaged`, a class in `store.py` and a kind of `ValueError`, if the file is not a task list. That is not only broken JSON. `[]`, `{"tasks": 5}`, a task without a title and a file that is no text are damaged as well. A list that is missing although a copy exists is also `Damaged`. Why, you will see below.

        **Recovering.** `restore(path, disk)` puts the copy in place and returns a sentence for Sanna. The damaged file is not deleted, since somebody may still save something from it. It gets the first free name among `tasks.json.damaged-1`, `tasks.json.damaged-2` and so on. The program calls `restore` when `load` finds damage, prints the sentence, and then carries out the command. The sentence is:

        `tasks.json was damaged and is now called tasks.json.damaged-1. Here is the list before the last change.`

        If the list was missing, the sentence is `tasks.json was missing. Here is the list before the last change.`

        **Giving up.** If there is no good copy, `restore` raises `Damaged` and changes nothing. The program prints this and ends with status 1:

        ```
        tasks.json cannot be read and there is no good copy. Nothing was changed.
        ```

        The power can also fail during `restore`. Walk through its steps. After each of them, the next start must find the copy, and the damaged file must still exist somewhere. An empty list would be the worst result, because it looks as if everything were in order.
        """, check=KIT + r'''
OLDER, OLD = json.dumps(state("buy tape")), json.dumps(state("buy tape", "find a hat"))
ASIDE = "tasks.json was damaged and is now called tasks.json.damaged-1. Here is the list before the last change."
HOPELESS = "tasks.json cannot be read and there is no good copy. Nothing was changed."


def without_title():
    data = state("a")
    del data["tasks"][0]["title"]
    return json.dumps(data)


BAD = ["", OLD[:len(OLD) // 2], "[]", "null", '{"tasks": 5}', '{"version": 3}', '{"version": "three", "tasks": []}', without_title()]


def titles(text):
    try:
        return [task["title"] for task in json.loads(text)["tasks"]]
    except Exception:
        return f"a damaged file, {text[:40]!r}"


def kept():
    files = program({}, "add", "buy", "tape")[2]
    files = program(files, "add", "find", "a", "hat")[2]
    return same("the commands add buy tape and add find a hat, then the list and its copy", (["buy tape", "find a hat"], ["buy tape"]), lambda: (titles(files["tasks.json"]), titles(files.get("tasks.json.bak", ""))))


def power():
    save = use("store", "save")
    for step, left in crashes({"tasks.json": OLD, "tasks.json.bak": OLDER}, lambda disk: save("tasks.json", state("new"), disk)):
        now, copy = titles(left.get("tasks.json", "")), titles(left.get("tasks.json.bak", ""))
        if now not in (["buy tape", "find a hat"], ["new"]) or copy not in (["buy tape"], ["buy tape", "find a hat"]):
            return f"given a save with {'no power cut' if step is None else f'a power cut at step {step}'}, expected a whole list and a whole copy, received the list {now} and the copy {copy}"


def recovered():
    for bad in BAD:
        given = f"a file with the text {bad!r}, a good copy and the command list"
        lines, status, files = program({"tasks.json": bad, "tasks.json.bak": OLDER}, "list")
        why = (same(given, ([ASIDE, "[ ] 1 buy tape"], 0), lambda: (lines, status)) or same(f"{given}, the text of tasks.json.damaged-1", bad, lambda: files.get("tasks.json.damaged-1"))
               or same(f"{given}, then list once more", ["[ ] 1 buy tape"], lambda: program(files, "list")[0]))
        if why:
            return why
    lines, _, files = program({"tasks.json": "", "tasks.json.bak": OLDER, "tasks.json.damaged-1": "first"}, "add", "x")
    return (same("a second damaged file and the command add x", [ASIDE.replace("damaged-1", "damaged-2"), "2 x added"], lambda: lines)
            or same("the two damaged files after that", ("first", ""), lambda: (files.get("tasks.json.damaged-1"), files.get("tasks.json.damaged-2"))))


def missing():
    return same("no list, but a copy, and the command list", (["tasks.json was missing. Here is the list before the last change.", "[ ] 1 buy tape"], 0), lambda: program({"tasks.json.bak": OLDER}, "list")[:2])


def hopeless():
    for files in ({"tasks.json": "["}, {"tasks.json": "[", "tasks.json.bak": "{"}, {"tasks.json.bak": ""}):
        for line in ("list", "add x"):
            why = same(f"the files {files} and the command {line}", ([HOPELESS], 1, files), lambda: program(files, *line.split()))
            if why:
                return why


def during_recovery():
    main = use("app", "main")

    def start(disk):
        with contextlib.redirect_stdout(io.StringIO()):
            main(["list"], path="tasks.json", disk=disk)
    for step, left in crashes({"tasks.json": "broken", "tasks.json.bak": OLDER}, start):
        lines = program(left, "list")[0]
        if lines[-1:] != ["[ ] 1 buy tape"] or "broken" not in program(left, "list")[2].values():
            return f"given {'a recovery without a power cut' if step is None else f'a power cut at step {step} of the recovery'} and a new start, expected the list from the copy and the damaged file kept, received the lines {lines} and the files {sorted(left)}"


def good_copy():
    disk = SimulatedDisk({"tasks.json": "broken", "tasks.json.bak": OLDER})
    use("store", "save")("tasks.json", state("new"), disk)
    return same("a damaged list, a good copy and a save, the copy afterwards", ["buy tape"], lambda: titles(disk.files.get("tasks.json.bak", "")))


def no_text():
    load, error = use("store", "load"), use("store", "Damaged")
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "tasks.json")
        with open(path, "wb") as f:
            f.write(b"\xff\xfe\x00\x9c")
        try:
            got = load(path, use("disk", "Disk")())
        except error as e:
            return None if isinstance(e, ValueError) else "given the class Damaged, expected a kind of ValueError, received another kind of exception"
        except Exception as e:
            return f"given a file with bytes that are no text, expected Damaged, received {trouble(e)}"
        return f"given a file with bytes that are no text, expected Damaged, received {got!r}"


check("the list before is kept as a copy", kept)
check("a power cut leaves both files whole", power)
check("a damaged list is recovered", recovered)
check("a missing list is recovered", missing)
check("without a good copy nothing is changed", hopeless)
check("a power cut during the recovery", during_recovery)
check("a damaged file never replaces the copy", good_copy)
check("a file that is no text", no_text)
finish()
'''),
        dict(title="A table instead of a ladder", kind="refactor", brief="""
        `run` in `cli.py` is one long chain of `if` and `elif`. The sentence `needs the number of a task` is in it six times, and the help is a second list of all commands that has to be kept in step by hand.

        Turn the chain into a table. In `cli.py` there is a dictionary `COMMANDS`. Each key is the word for a command, in small letters. Each value is a pair of a function and its line in the help:

        ```
        COMMANDS["undo"]
        (undo, "undo             take back the last change")
        ```

        The function is called with the task list and with the words **after** the command, and returns the lines to print. `run(tasks, line)` stays the entrance. `help` prints the lines of the table in their order, so a new command is one function and one entry.

        No answer may change, not by a single character, also for strange input such as `DONE 1 x 9`, `tag 3` or an empty line. The check sends 300 random series of commands through your version and through the old chain and compares each answer.

        Move one branch at a time and run the check in between. The old chain can call the table for the commands that have already moved.
        """, check=KIT + "LADDER = '''" + CLI_UNDO.lstrip("\n") + "'''\n" + r'''
import random

space = {}
exec(compile(LADDER, "old cli.py", "exec"), space)
old_run = space["run"]


def random_line(rng):
    command = rng.choice(["add", "add", "add", "done", "done", "remove", "tag", "tag", "list", "undo", "undo", "help", "Add", "DONE", "List", "TAG", "paint", "", "Undo"])
    words = [rng.choice(["1", "2", "3", "4", "5", "9", "0", "-1", "x", "Props", "props", "shop", "two  words", "1.5"]) for _ in range(rng.choice([0, 1, 1, 1, 2, 2, 3]))]
    return rng.choice(["", "", "  "]) + " ".join([command] + words)


def as_before():
    run, TaskList = use("cli", "run"), use("tasks", "TaskList")
    rng = random.Random(46)
    for _ in range(300):
        old, new, lines = TaskList(), TaskList(), []
        for _ in range(12):
            lines.append(random_line(rng))
            why = same(f"the lines {lines!r}", old_run(old, lines[-1]), lambda: list(run(new, lines[-1]))) or same(f"the lines {lines!r}, the tasks afterwards", old.to_data(), new.to_data)
            if why:
                return why


def strange():
    run, TaskList = use("cli", "run"), use("tasks", "TaskList")
    for line, want in (("DONE 1 x 9", ["1 a done", "done needs the number of a task", "There is no task 9."]), ("tag 3", ["tag needs a word"]), ("", ["Nothing to do. Try help."]), ("Paint 1", ["Unknown command: Paint. Try help."])):
        tasks = TaskList()
        tasks.add("a")
        why = same(f"a list with the task a and the line {line!r}", want, lambda: list(run(tasks, line)))
        if why:
            return why


def table():
    commands = use("cli", "COMMANDS")
    want = ["add", "done", "help", "list", "remove", "tag", "undo"]
    if not isinstance(commands, dict):
        return f"given COMMANDS, expected a dictionary, received {type(commands).__name__}"
    why = same("COMMANDS, its words in alphabetical order", want, lambda: sorted(commands))
    for word, entry in commands.items():
        if not (isinstance(entry, tuple) and len(entry) == 2 and callable(entry[0]) and isinstance(entry[1], str)):
            why = why or f"given COMMANDS[{word!r}], expected a pair of a function and a text, received {entry!r}"
    return why


def one_more():
    run, commands, tasks = use("cli", "run"), use("cli", "COMMANDS"), use("tasks", "TaskList")()
    commands["count"] = (lambda tasks, words: [f"{len(tasks.tasks)} tasks, {words}"], "count            how many tasks there are")
    try:
        tasks.add("a")
        return (same("a new entry count in COMMANDS and the line 'Count all now'", ["1 tasks, ['all', 'now']"], lambda: run(tasks, "Count all now"))
                or same("a new entry count in COMMANDS, the last line of help", "count            how many tasks there are", lambda: run(tasks, "help")[-1]))
    finally:
        del commands["count"]


check("300 series of commands answer as before", as_before)
check("strange input", strange)
check("the table has all commands", table)
check("a new command needs one entry", one_more)
finish()
'''),
        dict(title="Tests that pull the plug", kind="tests", brief="""
        Other theatres want the program and will write their own `store.py`, for a network drive or a phone. Your tests in `test_store.py` decide which of these can be trusted with a list.

        Five versions have already cost somebody a list:

        1. It writes directly into the list. A power cut leaves half a file.
        2. It deletes the old list just before it gives the new one its name. In between there is no list.
        3. It opens a file of version 4 as if it were its own.
        4. It copies the old file to `.bak` without looking at it, and so replaces the good copy with a damaged file.
        5. For a damaged file it returns `None`, as if nothing had ever been saved.

        Write at least 6 tests that together catch all five. Use `MemoryDisk` from `disk.py`. To start again after a power cut, make a new `MemoryDisk` from the `files` of the old one.

        Your tests must pass on a correct store that works differently from yours. It has other names for its helper files and needs a different number of steps. So do not test at which step something happens. Try every step, until a save gets through.

        You may rely on what the milestones promise: `load`, `save`, `restore`, `Damaged`, `NewerVersion`, and the name of the copy.
        """, check=KIT + r'''
import types

RIGHT = """
import json


class NewerVersion(ValueError):
    pass


class Damaged(ValueError):
    pass


def parse(text):
    try:
        data = json.loads(text)
        number = data.get("version", 1)
        fine = all(type(t["id"]) is int and type(t["title"]) is str for t in data["tasks"]) and data["next_id"] > 0
    except (ValueError, LookupError, TypeError, AttributeError):
        number = data.get("version", 0) if "data" in locals() and isinstance(data, dict) else 0
        fine = False
    if type(number) is int and number > 3:
        raise NewerVersion(f"version {number}")
    if not fine:
        raise Damaged("not a task list")
    return data


def load(path, disk):
    if not disk.exists(path):
        if disk.exists(path + ".bak"):
            raise Damaged("missing")
        return None
    return parse(disk.read(path))


def put(path, text, disk):
    disk.write(path + "~1", "")
    disk.write(path + "~1", text)
    disk.replace(path + "~1", path + "~2")
    disk.replace(path + "~2", path)


def save(path, data, disk):
    try:
        old = load(path, disk) and disk.read(path)
    except Damaged:
        old = None
    if old:
        put(path + ".bak", old, disk)
    put(path, json.dumps(data), disk)


def restore(path, disk):
    text = disk.read(path + ".bak") if disk.exists(path + ".bak") else ""
    parse(text)
    number = 1
    while disk.exists(f"{path}.damaged-{number}"):
        number += 1
    if disk.exists(path):
        disk.replace(path, f"{path}.damaged-{number}")
    put(path, text, disk)
    return "restored"
"""


def changed(old, new):
    assert RIGHT.count(old) == 1, old
    return RIGHT.replace(old, new)


FAULTY = [
    ("a store that writes directly", changed("    put(path, json.dumps(data), disk)\n", "    disk.write(path, json.dumps(data))\n"), "a store that writes directly into the list (version 1)"),
    ("a store with a gap", changed("    put(path, json.dumps(data), disk)\n", "    disk.write(path + '~1', json.dumps(data))\n    if disk.exists(path):\n        disk.delete(path)\n    disk.replace(path + '~1', path)\n"), "a store that deletes the old list before the new one has its name (version 2)"),
    ("a store that opens newer files", changed("number > 3", "number > 99"), "a store that opens a file of version 4 (version 3)"),
    ("a store that spoils the copy", changed("        old = load(path, disk) and disk.read(path)\n", "        old = disk.exists(path) and disk.read(path)\n"), "a store that replaces the good copy with a damaged file (version 4)"),
    ("a store that hides damage", changed("    return parse(disk.read(path))\n", "    try:\n        return parse(disk.read(path))\n    except Damaged:\n        return None\n"), "a store that returns None for a damaged file (version 5)"),
]


def outcome(source):
    """Runs test_store.py against one version of store.py. Returns (number of tests, first failure)."""
    module = types.ModuleType("store")
    exec(compile(source, "store.py", "exec"), module.__dict__)
    saved = sys.modules.get("store")
    sys.modules["store"] = module
    try:
        space = {"__name__": "test_store"}
        with open("test_store.py", encoding="utf-8") as f:
            exec(compile(f.read(), "test_store.py", "exec"), space)
        tests = [(k, v) for k, v in space.items() if k.startswith("test_") and callable(v)]
        for name, test in tests:
            try:
                test()
            except KeyboardInterrupt:
                raise
            except BaseException as e:   # the PowerLoss of disk.py is not an Exception
                return len(tests), f"{name} failed with {type(e).__name__} {e}".strip()
        return len(tests), None
    finally:
        sys.modules.pop("store")
        if saved is not None:
            sys.modules["store"] = saved


def own():
    if not os.path.isfile("store.py"):
        raise Missing("given the project folder, expected a file store.py, received no such file")
    with open("store.py", encoding="utf-8") as f:
        count, failure = outcome(f.read())
    if failure:
        return f"given your own store.py, expected every test to pass, received: {failure}"
    if count < 6:
        return f"given test_store.py, expected at least 6 tests, received {count}"


def fair():
    failure = outcome(RIGHT)[1]
    if failure:
        return f"given a correct store with other helper files and more steps, expected every test to pass, received: {failure}"


def caught(source, given):
    def run():
        if outcome(source)[1] is None:
            return f"given {given}, expected at least one failing test, received none"
    return run


check("your own store passes at least 6 tests", own)
check("another correct store passes too", fair)
for name, source, given in FAULTY:
    check(name + " is caught", caught(source, given))
finish()
'''),
    ],
    solution=SOLUTION,
    wrong=[
        ("remembers the tasks themselves and not their old state", version(tasks_py=swap(TASKS_DONE, "[asdict(task) for task in self.tasks]])", "[vars(task) for task in self.tasks]])"))),
        ("takes the counter back together with the task", version(tasks_py=swap(TASKS_DONE, "        self.tasks = [Task(**row) for row in rows]\n", "        self.tasks = [Task(**row) for row in rows]\n        self.next_id = max((task.id for task in self.tasks), default=0) + 1\n"))),
        ("writes directly into the list", version(store_py=swap(STORE_DONE, '''    disk.write(path + ".new", text)
    disk.replace(path + ".new", path)
''', '''    disk.write(path, text)
'''))),
        ("answers before the change is saved", version(app_py=swap(APP_DONE, '''        if tasks.to_data() != before:
''', '''        for line in notes + answer:
            print(line)
        notes, answer = [], []
        if tasks.to_data() != before:
'''))),
        ("opens files of a newer version", version(store_py=swap(STORE_DONE, "if type(version) is int and version > VERSION:", "if type(version) is int and version > VERSION + 1:"))),
        ("gives all old tasks the same list of tags", version(steps_py=swap(swap(STEPS_DONE, "    tasks = [dict(task, tags=[]) for task", "    no_tags = []\n    tasks = [dict(task, tags=no_tags) for task"), "   # a new list for every task", ""))),
        ("copies the old file without looking at it", version(store_py=swap(STORE_DONE, "        if load(path, disk) is not None:\n", "        if disk.exists(path):\n"))),
        ("takes a missing list for an empty one", version(store_py=swap(STORE_DONE, '''    if disk.exists(path + ".bak"):
        raise Damaged(f"{path} is missing.")
''', ""))),
        ("repeats the unknown word in small letters", version(cli_py=swap(CLI_DONE, "Unknown command: {words[0]}.", "Unknown command: {words[0].lower()}."))),
        ("tests at which step the list changes", version(test_store_py=TESTS_DONE + '''

def test_the_fourth_step_is_the_last():
    disk = MemoryDisk({"t.json": OLD})
    save("t.json", tasks("new"), disk)
    assert disk.steps == 4
''')),
    ],
    design_choices="""
    **Remember the old state, or how to reverse a change?** Keeping all tasks as they were is short, and it is right for every future command without extra work. It stores the list up to 20 times. Reversing each change needs little space, and every new command needs a correct reversal of its own. For some hundred tasks the first is the better bargain.

    **One file that is replaced, or a log of changes?** Replacing the whole file is easy to reason about: there is an old file and a new one. The cost grows with the list, because every change writes everything. A log only adds a line per change. It is fast for long lists, but it must be able to cope with a half-written last line, and it has to be shortened from time to time. Databases use both ideas together.

    **Repair silently, or say so?** The program could take the copy without a word. Sanna would then miss the last change and not know why. One more line on the screen is the price for a list that can be trusted.
    """,
    debugging="""
    - For everything that has to do with power cuts, print `disk.files` after each step. The sequence of states is the whole truth.
    - If something works after a restart and not before, or the other way round, compare the data in memory with the data in the file, and ask what saving and loading does to them.
    - `a is b` answers whether two names mean the same object. `a == b` does not.
    - If an undo brings back the wrong state, look at the history directly after the change and not only at the moment of the undo.
    - Never try something out on the only copy of a file. Make a copy first, also of a damaged one.
    """,
    refactor="""
    A chain of branches grows with every command, and the help is easily forgotten. A table makes the rule visible: a command is a word, a function and a line of help.

    The proof is the comparison with the old version on many random inputs. It needs no list of expected answers, because the old code is the answer. Keep it in the project for as long as you are changing `cli.py`, and delete it afterwards.

    A next candidate is `main` in `app.py`. Loading, recovering, running and saving could become one function that knows nothing about printing.
    """,
    extensions=[
        "Add `redo`, which repeats a change that was taken back. Decide what happens to it when a new change comes in between.",
        "Give tasks a due date. This is version 4 of the format, so it needs a step from 3 to 4 and a test with a real file of version 3.",
        "Keep one copy for each of the last seven days in addition to `.bak`, and add a command that shows what differs between a copy and today.",
        "Replace the single file with a log of changes, and let the same tests decide whether it survives a power cut.",
    ],
    rubric={
        "requirements": "Undo works across restarts, both old formats open, and a damaged list is recovered with a sentence that says what happened.",
        "correctness": "You can name the state of the disk after each step of `save` and of `restore`, and say for each one what the next start finds.",
        "testing": "At least 6 tests catch all five faulty stores and pass on a correct one with other steps. The power cut is tried at every step.",
        "design": "`tasks.py` knows nothing about files, `store.py` nothing about commands, and only `disk.py` touches the disk. A new command is one function and one entry.",
        "reliability": "Nothing that could not be read is overwritten or deleted: not a newer file, not a damaged one, not the last good copy.",
        "performance": "You can say how much is written per change for a list of 100 tasks and for 100,000, and from where on you would choose a log.",
        "communication": "Your hand-off tells Sanna which files lie beside the list, what each is for, which of them may be deleted, and what can still be lost.",
    },
    maintenance=dict(brief="""
    The list now lies in a shared folder, and two people use it. Sanna writes: “Ida added the ladder while I ticked off the lamp. Both of us got an answer. The ladder is not on the list.”

    Both programs read the same list. Then one saved, and the other saved over it. Give the list a revision, a number that says how often it was saved.

    - The data have one more entry, `"revision"`. `save` writes the number it was given plus 1, and does not change the dictionary it got. A list without a revision counts as 0, in a file and in data.
    - If the list on the disk has another revision than the data to be saved, somebody was faster. `save` raises `Conflict`, a class in `store.py` and a kind of `ValueError`, and touches no file. If the list on the disk is damaged or missing, it is saved as before.
    - The program prints `Somebody else has changed the list. Nothing was saved. Please repeat the command.` and ends with status 1.
    - `undo` takes back tasks and never the revision.
    - The format stays version 3, so that old files still open.

    A small gap remains between looking at the revision and replacing the file. Say in your hand-off what could happen in it, and what you would need to close it.
    """, check=KIT + r'''
def load(files):
    return use("store", "load")("tasks.json", SimulatedDisk(files))


def saved(files, data):
    """Saves and returns the files, or the name of the error."""
    disk, conflict = SimulatedDisk(files), use("store", "Conflict")
    try:
        use("store", "save")("tasks.json", data, disk)
    except conflict as e:
        return "Conflict" if isinstance(e, ValueError) and disk.files == files else f"a Conflict that is no ValueError or left the files {sorted(disk.files)} changed"
    return disk.files


def two_windows():
    TaskList, start = use("tasks", "TaskList"), {"tasks.json": json.dumps(state("repair the lamp"))}
    for revision in (0, 1, 2):
        sanna, ida = TaskList.from_data(load(start)), TaskList.from_data(load(start))
        ida.add("borrow a ladder")
        sanna.tag(1, f"round{revision}")
        after = saved(start, ida.to_data())
        if not isinstance(after, dict):
            return f"given a list that nobody else has changed, expected it to be saved, received {after}"
        why = same("two programs that read the same list, and the second one to save", "Conflict", lambda: saved(after, sanna.to_data()))
        if why:
            return why
        start = after


def counts():
    data = state("a")
    copy = json.loads(json.dumps(data))
    files = saved({}, data)
    why = same("a first save of data without a revision, as (version, revision)", (3, 1), lambda: (lambda d: (d["version"], d["revision"]))(json.loads(files["tasks.json"])))
    files = saved(files, dict(data, revision=1))
    return (why or same("a second save of data with the revision 1", 2, lambda: json.loads(files["tasks.json"])["revision"]) or same("the dictionary that was given to save", copy, lambda: data)
            or same("data with the revision 7 and a list with the revision 2", "Conflict", lambda: saved(files, dict(data, revision=7))))


def commands():
    files = {"tasks.json": '{"tasks": [{"text": "find a hat", "done": 0}]}'}
    for number, line in enumerate(("add a", "done 1", "undo", "undo"), 1):
        lines, status, files = program(files, *line.split())
        why = same(f"command number {number}, {line}, as (status, revision)", (0, number), lambda: (status, json.loads(files["tasks.json"]).get("revision")))
        if why:
            return why


def program_conflict():
    before = program({}, "add", "repair", "the", "lamp")[2]
    others = program(before, "add", "borrow", "a", "ladder")[2]

    class Shared(SimulatedDisk):
        """Somebody else saves directly after the list was read for the first time."""
        waiting = True

        def read(self, path):
            text = super().read(path)
            if self.waiting and path == "tasks.json":
                self.waiting, self.files = False, dict(others)
            return text
    disk, screen, status = Shared(before), io.StringIO(), 0
    with contextlib.redirect_stdout(screen):
        try:
            use("app", "main")(["done", "1"], path="tasks.json", disk=disk)
        except SystemExit as e:
            status = e.code
    return (same("done 1 while somebody else adds a ladder", (["Somebody else has changed the list. Nothing was saved. Please repeat the command."], 1), lambda: (screen.getvalue().splitlines(), status))
            or same("the list after that", ["[ ] 1 repair the lamp", "[ ] 2 borrow a ladder"], lambda: program(disk.files, "list")[0])
            or same("the same command once more", ["1 repair the lamp done"], lambda: program(disk.files, "done", "1")[0]))


def damaged():
    good = json.dumps(dict(state("a"), revision=4))
    for files in ({"tasks.json": "[", "tasks.json.bak": good}, {"tasks.json.bak": good}):
        why = same(f"the files {sorted(files)} without a readable list, and data with the revision 5", 6, lambda: json.loads(saved(files, dict(state("b"), revision=5))["tasks.json"])["revision"])
        if why:
            return why


check("the second of two programs is refused", two_windows)
check("the revision counts the saves", counts)
check("old files and undo", commands)
check("the program says what happened", program_conflict)
check("a damaged or missing list is no conflict", damaged)
finish()
''', solution={"tasks.py": TASKS_REVISION, "store.py": STORE_REVISION, "app.py": APP_REVISION}),
    timeout=30,
)

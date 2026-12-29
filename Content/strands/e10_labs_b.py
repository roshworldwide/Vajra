"""E10 labs X04-X05: tests for the right to be forgotten, and an audit of packages that came from elsewhere."""
import hashlib

from authoring import _d, lab
from strands.e05_harness import HARNESS

CLUB = r'''
"""The members of a running club.

join(name, email)     returns the number of the new member: 1, 2, 3, ... A number is never used twice.
book(number, day)     books a training. The same booking twice counts once.
write(number, text)   puts a message on the board
board()               all messages, oldest first, as (number, text)
search(word)          the sorted numbers of members whose name, email or messages contain the word.
                      Upper and lower case make no difference.
mailing()             the sorted email addresses that get the newsletter
attendance()          {day: how many bookings}, for the hall that sends the bill
export(number)        {"name", "email", "days" (sorted), "messages"}, or None if nobody has this number
backup()              a copy of everything. restore(copy) goes back to it.

forget(number)        The member wants to be deleted. Returns True, or False if nobody has this number.
    1. Afterwards nothing of this member can be found by any method: no name, no email, no message.
    2. The attendance stays the same. It contains no names, and the bill must be right.
    3. All other members keep everything, also if they have the same name.
    4. The number is not given to a new member.
    5. A restore does not bring the member back, even if the copy is older than the deletion.
       Everything else is as it was in the copy, also the attendance.
"""
import copy


class Club:
    def __init__(self):
        self._next = 1
        self._forgotten = set()          # numbers only, nothing personal
        self._data = {"members": {}, "days": {}, "bookings": set(), "board": []}

    def join(self, name, email):
        number, self._next = self._next, self._next + 1
        self._data["members"][number] = (name, email)
        return number

    def book(self, number, day):
        if (number, day) not in self._data["bookings"]:
            self._data["bookings"].add((number, day))
            self._data["days"][day] = self._data["days"].get(day, 0) + 1

    def write(self, number, text):
        self._data["board"].append((number, text))

    def board(self):
        return list(self._data["board"])

    def search(self, word):
        word, found = word.lower(), set()
        for number, words in self._data["members"].items():
            if any(word in text.lower() for text in words):
                found.add(number)
        found |= {number for number, text in self._data["board"] if word in text.lower()}
        return sorted(found)

    def mailing(self):
        return sorted(email for name, email in self._data["members"].values())

    def attendance(self):
        return dict(self._data["days"])

    def export(self, number):
        if number not in self._data["members"]:
            return None
        name, email = self._data["members"][number]
        return {"name": name, "email": email, "days": sorted(d for n, d in self._data["bookings"] if n == number),
                "messages": [text for n, text in self._data["board"] if n == number]}

    def backup(self):
        return copy.deepcopy(self._data)

    def restore(self, saved):
        self._data = copy.deepcopy(saved)
        for number in self._forgotten:
            self._remove(number)

    def forget(self, number):
        if number not in self._data["members"]:
            return False
        self._forgotten.add(number)
        self._remove(number)
        return True

    def _remove(self, number):
        self._data["members"].pop(number, None)
        self._data["bookings"] = {(n, d) for n, d in self._data["bookings"] if n != number}
        self._data["board"] = [(n, text) for n, text in self._data["board"] if n != number]
'''

CLUB_MUTANTS = r'''
import copy

def make(fault=None):
    """The club again, with separate stores like a real system, and one fault switched on."""
    class Club:
        def __init__(self):
            self.count = 0
            self.gone = set()
            self.s = {"people": [], "letters": {}, "index": {}, "trainings": [], "notes": [], "hall": {}}

        def _index(self, number, text):
            self.s["index"].setdefault(number, []).append(text.lower())

        def join(self, name, email):
            if fault == "gives the number to the next new member" and self.gone:
                number = min(self.gone)
                self.gone.discard(number)
            else:
                self.count += 1
                number = self.count
            self.s["people"].append({"number": number, "name": name, "email": email})
            self.s["letters"][number] = email
            self._index(number, name)
            self._index(number, email)
            return number

        def book(self, number, day):
            if [number, day] not in self.s["trainings"]:
                self.s["trainings"].append([number, day])
                self.s["hall"][day] = self.s["hall"].get(day, 0) + 1

        def write(self, number, text):
            self.s["notes"].append([number, text])
            self._index(number, text)

        def board(self):
            return [tuple(note) for note in self.s["notes"]]

        def search(self, word):
            return sorted(n for n, texts in self.s["index"].items() if any(word.lower() in t for t in texts))

        def mailing(self):
            return sorted(self.s["letters"].values())

        def attendance(self):
            return dict(self.s["hall"])

        def export(self, number):
            for p in self.s["people"]:
                if p["number"] == number:
                    return {"name": p["name"], "email": p["email"], "days": sorted(d for n, d in self.s["trainings"] if n == number),
                            "messages": [t for n, t in self.s["notes"] if n == number]}
            return None

        def backup(self):
            return copy.deepcopy(self.s)

        def restore(self, saved):
            self.s = copy.deepcopy(saved)
            if fault == "brings the member back with an old copy":
                return
            for number in self.gone:
                self._clean(number)
            if fault == "brings the email back with an old copy":
                self.s["letters"] = copy.deepcopy(saved["letters"])

        def forget(self, number):
            person = next((p for p in self.s["people"] if p["number"] == number), None)
            if person is None:
                return fault == "says True for somebody who is not there"
            self.gone.add(number)
            if fault == "deletes everybody with the same name":
                for p in [p for p in self.s["people"] if p["name"] == person["name"]]:
                    self._clean(p["number"])
            if fault == "takes the trainings out of the attendance":
                for n, d in self.s["trainings"]:
                    if n == number:
                        self.s["hall"][d] -= 1
            if fault == "clears the whole board":
                self.s["notes"] = []
            self._clean(number)
            return True

        def _clean(self, number):
            s = self.s
            s["people"] = [p for p in s["people"] if p["number"] != number]
            if fault != "still sends the newsletter":
                s["letters"].pop(number, None)
            if fault == "still finds the name in the search":
                s["index"][number] = s["index"].get(number, [])[:1]
            elif fault == "still finds the messages in the search":
                s["index"][number] = s["index"].get(number, [])[2:]
            else:
                s["index"].pop(number, None)
            if fault != "leaves the messages on the board":
                s["notes"] = [x for x in s["notes"] if x[0] != number]
            s["trainings"] = [x for x in s["trainings"] if x[0] != number]
    return Club

FAULTS = ["still sends the newsletter", "still finds the name in the search", "still finds the messages in the search",
          "leaves the messages on the board", "takes the trainings out of the attendance", "deletes everybody with the same name",
          "clears the whole board", "gives the number to the next new member", "brings the member back with an old copy",
          "brings the email back with an old copy", "says True for somebody who is not there"]

def verdict(run, club):
    try:
        run(club)
    except Exception as e:
        return f"{type(e).__name__}: {e}"
    return None
'''

lab(
    id="E10-X04", slot="testdesign", title="Please delete me", family="e10-forget-tests", skill="data-minimisation", minutes=45,
    objective="Write tests which prove that a deletion reaches every copy of a person's data and touches nobody else.",
    ticket="""
    A runner left the club and asked to be deleted. The office pressed *Delete member* and confirmed it in a letter. Two weeks later the runner got the newsletter. The club apologised and deleted the address by hand. In June a hard disk failed, the club restored an older copy, and the newsletter came again. The runner has now written to the authority for data protection.

    The program has been rewritten. The rules for `forget` stand at the top of `club.py`. The only test checks that the member is no longer in the list. Write `run(Club)` in `test_forget.py`. It receives a class, uses its public methods, and raises `AssertionError` if a deletion leaves something behind, takes too much away, or is undone by a restore. The class may store its data in any way, so do not look inside. All people are invented.
    """,
    files={
        "club.py": CLUB,
        "test_forget.py": r'''
"""Tests for the deletion of a member. `run` receives a class with the contract of club.py."""


def run(Club):
    club = Club()
    ada = club.join("Ada", "ada@mail.example")
    assert club.forget(ada) is True
    assert club.export(ada) is None


if __name__ == "__main__":
    from club import Club
    run(Club)
    print("the current version passes")
''',
    },
    editable=["test_forget.py"],
    visible=HARNESS + CLUB_MUTANTS + r'''
tests, current = use("test_forget"), use("club")

@case("your tests accept the current version")
def _():
    why = verdict(tests.run, current.Club)
    if why:
        return f"rejected with {why}"

for fault in ("still sends the newsletter", "brings the member back with an old copy"):
    @case(f"your tests catch a club that {fault}")
    def _():
        if verdict(tests.run, make(fault)) is None:
            return "every test passed, so the story of the ticket could happen again"

done()
''',
    heldout=HARNESS + CLUB_MUTANTS + r'''
tests, current = use("test_forget"), use("club")

@case("accepts the current version")
def _():
    why = verdict(tests.run, current.Club)
    if why:
        return why

@case("accepts another correct version with separate stores")
def _():
    why = verdict(tests.run, make())
    if why:
        return f"rejected with {why}"

for fault in FAULTS:
    @case(f"rejects a club that {fault}")
    def _():
        if verdict(tests.run, make(fault)) is None:
            return "every test passed on this broken version"

done()
''',
    solution={"test_forget.py": r'''
"""Tests for the deletion of a member. `run` receives a class with the contract of club.py."""


def filled(Club):
    """Two members with the same name, and one more. Every kind of data exists for each."""
    club = Club()
    ada = club.join("Ada", "ada@mail.example")
    namesake = club.join("Ada", "second@mail.example")
    bo = club.join("Bo", "bo@mail.example")
    for number, word in ((ada, "blister"), (namesake, "marathon"), (bo, "shoes")):
        club.book(number, "Mon")
        club.write(number, f"Who can help with {word}?")
    club.book(ada, "Wed")
    return club, ada, namesake, bo


def others(club, ada, numbers):
    """Everything that must survive, in one value that can be compared."""
    return ([club.export(n) for n in numbers], [entry for entry in club.board() if entry[0] != ada],
            [address for address in club.mailing() if address != "ada@mail.example"], club.attendance())


def nothing_left(club, ada):
    assert club.export(ada) is None, "the record is still there"
    assert "ada@mail.example" not in club.mailing(), "the newsletter still has the address"
    assert all(number != ada and "blister" not in text for number, text in club.board()), "a message is still on the board"
    for word in ("ada", "ada@", "blister", "help"):
        assert ada not in club.search(word), f"the search for {word} still finds the member"


def deletes_everything_and_nobody_else(Club):
    club, ada, namesake, bo = filled(Club)
    before = others(club, ada, (namesake, bo))
    assert club.forget(ada) is True
    nothing_left(club, ada)
    assert others(club, ada, (namesake, bo)) == before, "somebody else, or the attendance, has changed"
    assert club.search("ada") == [namesake]
    assert club.forget(ada) is False, "nobody has this number any more"
    assert club.forget(999) is False
    assert club.join("Cem", "cem@mail.example") not in (ada, namesake, bo), "an old number was used again"


def survives_a_restore(Club):
    club, ada, namesake, bo = filled(Club)
    before = others(club, ada, (namesake, bo))
    copy = club.backup()
    club.forget(ada)
    club.write(bo, "written after the copy")
    for _ in range(2):
        club.restore(copy)
        nothing_left(club, ada)
        assert others(club, ada, (namesake, bo)) == before, "everything else is as it was in the copy"
    assert club.join("Cem", "cem@mail.example") not in (ada, namesake, bo)


def run(Club):
    deletes_everything_and_nobody_else(Club)
    survives_a_restore(Club)


if __name__ == "__main__":
    from club import Club
    run(Club)
    print("the current version passes")
'''},
    wrong=[
        ("The tests look for the deleted person in every place, but they never compare the other members. A deletion that takes a second person with the same name along is not noticed.", {"test_forget.py": r'''
def run(Club):
    club = Club()
    ada = club.join("Ada", "ada@mail.example")
    club.write(ada, "blister")
    club.book(ada, "Mon")
    copy = club.backup()
    assert club.forget(ada) is True
    for _ in range(2):
        assert club.export(ada) is None
        assert club.mailing() == []
        assert club.board() == []
        assert club.search("ada") == [] and club.search("blister") == []
        assert club.attendance() == {"Mon": 1}
        club.restore(copy)
    assert club.forget(ada) is False
    assert club.join("Bo", "bo@mail.example") != ada
'''}),
        ("After the restore only the member list is checked. The newsletter has its own list, and that is the one from the ticket.", {"test_forget.py": r'''
def run(Club):
    club = Club()
    ada, second = club.join("Ada", "ada@mail.example"), club.join("Ada", "two@mail.example")
    for n in (ada, second):
        club.write(n, f"blister {n}")
        club.book(n, "Mon")
    copy = club.backup()
    kept = club.export(second)
    assert club.forget(ada) is True and club.forget(ada) is False
    assert club.export(ada) is None and club.export(second) == kept
    assert club.mailing() == ["two@mail.example"]
    assert club.board() == [(second, f"blister {second}")]
    assert club.search("ada") == [second] and club.search("blister") == [second]
    assert club.attendance() == {"Mon": 2}
    assert club.join("Bo", "bo@mail.example") not in (ada, second)
    club.restore(copy)
    assert club.export(ada) is None
'''}),
    ],
    questions=[("p1", "The club keeps the numbers of deleted members in a list. Is that a contradiction to the deletion?", "No, the number alone says nothing about a person, and without it a restore would bring the person back",
                "After the deletion nothing links the number to a name. It is the smallest trace that still keeps the promise.",
                ["Yes, every trace must go", "No, the number alone says nothing about a person, and without it a restore would bring the person back", "Yes, but only for a year"])],
    hints=[
        "List every method that returns something. For each one, write down how a deleted member could still shine through.",
        "Fill the club so that each kind of data exists: a booking, a message, an address, a name. An empty club hides every fault.",
        "Add a second person with the same name. Save everything about the others in one value before the deletion, and compare afterwards.",
        "The search can find somebody by name, by address and by the words of a message. Try all three.",
        "Take the copy before the deletion, delete, restore, and then repeat *all* checks. A helper function saves writing.",
    ],
    notes="""
    A deletion has three sides: nothing is left, nothing else is lost, and it stays that way. Most first attempts test only the first side.

    The faults come from real systems. Personal data sits in several places: the record, a mailing list, a search index, a board, a copy. The attendance is the opposite case. It must stay, because it holds no names and somebody needs the count.

    A strong suite has one helper `nothing_left` that is called after the deletion and again after each restore. The most missed fault is the address that returns through the mailing list only.

    Discuss the limit: these tests see only what the methods show. Log files, exported tables and printed lists are outside. A real deletion needs a list of all places, which somebody has to keep up to date.
    """,
    dims=["testing", "requirements"], prereqs=("E10-L02",),
    failure_injection="Eleven versions of the club, each with one leftover, one loss or one resurrection.",
    change_request="Another member has quoted Ada's message in an own message, with the name. Write down what the club should do, who decides it, and how your tests would change.",
)

AUDIT_DOC = r'''
"""Check the packages of other people that are part of our program.

audit(folder, lock, policy) returns a sorted list of (package, problem). An empty list means: nothing to complain about.

folder   contains one folder for each package, with its files
lock     what we have reviewed and accepted:
         {"tiles": {"version": "2.4.0", "source": "https://packages.example/tiles-2.4.0.zip",
                    "needs": ["shapes"], "files": {"tiles.py": "<sha256 in hex>", "data/a.txt": "..."}}}
policy   our rules:
         {"direct": ["tiles"],                          what our own code uses
          "sources": ["https://packages.example/"],     where packages may come from
          "minimum": {"tiles": "2.3.1"}}                older versions have a known fault

Problems for a package in the lock:
    "changed file X"      a normal file that the lock names, but its content does not have the noted sum
    "missing file X"      the lock names it, but it is not there as a normal file
    "unknown file X"      a normal file in the package's folder that the lock does not name
    "unsafe path X"       the lock names an absolute path, or one with the part "..". It is not read.
    "link X"              a symbolic link, to a file or to a folder. It is not followed. So a file that the
                          lock expects there is missing as well. If the package's folder is a link, X is "."
    "unsafe name"         the package's name is not one plain folder name. Its files are not looked at.
    "source not allowed"  the source does not begin with one of the allowed ones, or its path has the
                          part "..", which can also be written as %2e%2e
    "too old"             the version is lower than the minimum
    "needs Y"             it needs the package Y, and Y is not in the lock
    "not used"            our own code does not need it, neither directly nor through other packages
Problems for others:
    "not in the lock"     a package that our code uses directly, or anything that lies in `folder`

X is the path inside the package with "/" between its parts. Allowed sources end with "/". Versions are numbers
with dots: 2.10.0 is higher than 2.9.1, and 2.4 is the same as 2.4.0. If `folder` or a package's folder does not
exist, it counts as empty. The function reads files only and never runs anything from a package.
"""
'''

AUDIT_SOL = AUDIT_DOC + r'''
import hashlib
import os
from urllib.parse import unquote


def is_plain_name(name):
    return name not in ("", ".", "..") and not any(sign in name for sign in "/\\\0")


def is_safe_path(path):
    return path != "" and not os.path.isabs(path) and ".." not in path.split("/")


def scan(root):
    """The normal files and the links below root. Links are never followed."""
    if os.path.islink(root):
        return set(), {"."}
    files, links, waiting = set(), set(), [""]
    while waiting:
        inner = waiting.pop()
        try:
            entries = list(os.scandir(os.path.join(root, inner)))
        except (FileNotFoundError, NotADirectoryError):
            continue
        for entry in entries:
            path = inner + entry.name
            if entry.is_symlink():
                links.add(path)
            elif entry.is_dir(follow_symlinks=False):
                waiting.append(path + "/")
            elif entry.is_file(follow_symlinks=False):
                files.add(path)
    return files, links


def checksum(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def file_problems(root, expected):
    files, links = scan(root)
    problems = [f"link {path}" for path in links]
    problems += [f"unknown file {path}" for path in files - set(expected)]
    for path, wanted in expected.items():
        if not is_safe_path(path):
            problems.append(f"unsafe path {path}")
        elif path not in files:
            problems.append(f"missing file {path}")
        elif checksum(os.path.join(root, path)) != wanted:
            problems.append(f"changed file {path}")
    return problems


def is_allowed(source, allowed):
    if ".." in unquote(source).split("/"):
        return False
    return any(source.startswith(start) for start in allowed)


def number(version):
    parts = [int(part) for part in version.split(".")]
    while parts and parts[-1] == 0:
        parts.pop()                     # 2.4 and 2.4.0 are the same
    return parts


def reachable(direct, lock):
    seen, waiting = set(), list(direct)
    while waiting:
        name = waiting.pop()
        if name in lock and name not in seen:
            seen.add(name)
            waiting += lock[name]["needs"]
    return seen


def audit(folder, lock, policy):
    problems = set()
    used = reachable(policy["direct"], lock)
    for name, entry in lock.items():
        found = file_problems(os.path.join(folder, name), entry["files"]) if is_plain_name(name) else ["unsafe name"]
        if not is_allowed(entry["source"], policy["sources"]):
            found.append("source not allowed")
        if name in policy["minimum"] and number(entry["version"]) < number(policy["minimum"][name]):
            found.append("too old")
        found += [f"needs {other}" for other in entry["needs"] if other not in lock]
        if name not in used:
            found.append("not used")
        problems |= {(name, problem) for problem in found}
    present = os.listdir(folder) if os.path.isdir(folder) else []
    problems |= {(name, "not in the lock") for name in [*present, *policy["direct"]] if name not in lock}
    return sorted(problems)
'''

AUDIT_HELP = r'''
import hashlib, os, sys, tempfile
audit_file = use("audit")
WATCH = {"outside": None, "opened": []}

def _hook(event, args):
    if event == "open" and WATCH["outside"] and isinstance(args[0], str) and os.path.realpath(args[0]).startswith(WATCH["outside"]):
        WATCH["opened"].append(args[0])

sys.addaudithook(_hook)

class World:
    """A vendor folder and a lock that fit together. Each test spoils one thing."""
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = os.path.join(self.temp.name, "vendor")
        self.outside = os.path.join(self.temp.name, "outside")
        os.makedirs(self.outside)
        with open(os.path.join(self.outside, "secret.txt"), "w") as f:
            f.write("secret")
        self.lock = {}
        self.policy = {"direct": ["tiles"], "sources": ["https://packages.example/", "https://mirror.example/ours/"], "minimum": {}}
        self.package("tiles", {"tiles.py": "a = 1", "data/colours.txt": "green", "data/deep/x.txt": "x"}, needs=["shapes"])
        self.package("shapes", {"shapes.py": "b = 2"})

    def package(self, name, files, needs=(), version="1.0.0", source=None):
        for path, text in files.items():
            self.put(name, path, text)
        self.lock[name] = {"version": version, "source": source or f"https://packages.example/{name}.zip", "needs": list(needs),
                           "files": {path: hashlib.sha256(text.encode()).hexdigest() for path, text in files.items()}}

    def put(self, name, path, text):
        full = os.path.join(self.folder, name, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(text)

    def path(self, *parts):
        return os.path.join(self.folder, *parts)

    def audit(self):
        WATCH["outside"], WATCH["opened"] = os.path.realpath(self.outside) + os.sep, []
        try:
            return audit_file.audit(self.folder, self.lock, self.policy)
        finally:
            WATCH["outside"] = None

def expect(world, *problems):
    got, want = world.audit(), sorted(problems)
    if WATCH["opened"]:
        return f"the audit has opened {WATCH['opened'][0]}, which lies outside the packages"
    if got != want:
        extra, lost = [p for p in got if p not in want], [p for p in want if p not in got]
        return f"not reported: {lost}, reported by mistake: {extra}" if extra or lost else f"expected the sorted list {want}, got {got}"
'''

VENDOR = {
    "vendor/tiles/tiles.py": r'''
"""Draws map tiles."""
from shapes import square


def tile(x, y):
    return square(x * 256, y * 256, 256)
''',
    "vendor/tiles/data/colours.txt": r'''
forest 2e7d32
water 1565c0
''',
    "vendor/shapes/shapes.py": r'''
"""Simple shapes."""


def square(x, y, size):
    return [(x, y), (x + size, y), (x + size, y + size), (x, y + size)]
''',
}


def _sum(path):
    return hashlib.sha256(_d(VENDOR[path]).encode()).hexdigest()


lab(
    id="E10-X05", slot="unassisted", title="Where does this code come from?", family="e10-package-audit", skill="dependency-provenance", minutes=105,
    objective="Verify a folder of foreign packages against a reviewed list, and report every difference without trusting anything that the packages say.",
    ticket="""
    A small team builds a hiking map. It uses packages that other people wrote, and keeps them in a folder. On Monday the map of one customer was different from all others. Somebody had "quickly repaired" a file inside a package on the build computer. Nobody had noticed for three weeks, and nobody could say what else was different.

    The team now has a lock file with the reviewed version, source and checksum of each package. What is missing is the program that compares the folder with it. Write `audit` in `audit.py`. Its contract stands at the top of the file. It runs before each build, and the build stops if the list is not empty.

    Assume that a package may be careless or hostile. A path in a lock file may point outside. A file may be a link to somewhere else. A source may only look like ours. The function must report such things and must not follow them. It must never run code from a package. This lab gives you no order of work.
    """,
    files={
        "audit.py": AUDIT_DOC + r'''
import hashlib
import os


def audit(folder, lock, policy):
    problems = []
    for name, entry in lock.items():
        for path, checksum in entry["files"].items():
            with open(os.path.join(folder, name, path), "rb") as f:
                if hashlib.sha256(f.read()).hexdigest() != checksum:
                    problems.append((name, f"changed file {path}"))
        if not entry["source"].startswith("https://"):
            problems.append((name, "source not allowed"))
        if name in policy["minimum"] and entry["version"] < policy["minimum"][name]:
            problems.append((name, "too old"))
    return sorted(problems)
''',
        "project.py": r'''
"""The lock and the policy of the map. Run: python3 project.py"""
import pprint

from audit import audit

LOCK = {
    "tiles": {
        "version": "2.4.0", "source": "https://packages.example/tiles-2.4.0.zip", "needs": ["shapes"],
        "files": {
            "tiles.py": "TILES_SUM",
            "data/colours.txt": "COLOURS_SUM",
        },
    },
    "shapes": {
        "version": "1.10.2", "source": "https://packages.example/shapes-1.10.2.zip", "needs": [],
        "files": {
            "shapes.py": "SHAPES_SUM",
        },
    },
}
POLICY = {"direct": ["tiles"], "sources": ["https://packages.example/"], "minimum": {"tiles": "2.3.1", "shapes": "1.9.0"}}

if __name__ == "__main__":
    pprint.pprint(audit("vendor", LOCK, POLICY))
'''.replace("TILES_SUM", _sum("vendor/tiles/tiles.py")).replace("COLOURS_SUM", _sum("vendor/tiles/data/colours.txt"))
        .replace("SHAPES_SUM", _sum("vendor/shapes/shapes.py")),
        **VENDOR,
    },
    editable=["audit.py"],
    visible=HARNESS + AUDIT_HELP + r'''
@case("a folder that fits the lock gives no problems")
def _():
    return expect(World())

@case("a changed file is reported")
def _():
    w = World()
    w.put("tiles", "data/colours.txt", "red")
    return expect(w, ("tiles", "changed file data/colours.txt"))

@case("a file that nobody has reviewed is reported")
def _():
    w = World()
    w.put("shapes", "extra.py", "c = 3")
    return expect(w, ("shapes", "unknown file extra.py"))

@case("a missing file is reported")
def _():
    w = World()
    os.remove(w.path("tiles", "tiles.py"))
    return expect(w, ("tiles", "missing file tiles.py"))

@case("a version below the minimum is reported")
def _():
    w = World()
    w.lock["tiles"]["version"], w.policy["minimum"] = "2.3.0", {"tiles": "2.3.1"}
    return expect(w, ("tiles", "too old"))

done()
''',
    heldout=HARNESS + AUDIT_HELP + r'''
@case("a clean folder, and the project of the map itself")
def _():
    project = use("project")
    got = audit_file.audit("vendor", project.LOCK, project.POLICY)
    return expect(World()) or (f"project.py: {got}" if got != [] else None)

@case("several problems at once come sorted, each once")
def _():
    w = World()
    w.put("tiles", "tiles.py", "a = 2")
    w.put("tiles", "data/new.txt", "n")
    os.remove(w.path("tiles", "data", "deep", "x.txt"))
    w.policy["direct"] = ["tiles", "fonts", "fonts"]
    w.put("fonts", "a.txt", "f")
    return expect(w, ("fonts", "not in the lock"), ("tiles", "changed file tiles.py"), ("tiles", "missing file data/deep/x.txt"), ("tiles", "unknown file data/new.txt"))

@case("versions are compared as numbers")
def _():
    for version, minimum, old in (("1.10.2", "1.9.0", False), ("1.9.0", "1.10.2", True), ("2.4", "2.4.0", False), ("2.4.0", "2.4", False),
                                  ("2.4", "2.4.1", True), ("10.0", "9.9.9", False), ("2.3.1", "2.3.1", False)):
        w = World()
        w.lock["tiles"]["version"], w.policy["minimum"] = version, {"tiles": minimum, "other": "9.0"}
        why = expect(w, *([("tiles", "too old")] if old else []))
        if why:
            return f"version {version}, minimum {minimum}: {why}"

@case("sources that only look like ours")
def _():
    for source, ok in (("https://mirror.example/ours/a/tiles.zip", True), ("http://packages.example/tiles.zip", False),
                       ("https://packages.example.evil.example/tiles.zip", False), ("https://packages.example@evil.example/tiles.zip", False),
                       ("https://mirror.example/theirs/tiles.zip", False), ("https://mirror.example/ours/../theirs/tiles.zip", False),
                       ("https://mirror.example/ours/%2e%2E/theirs/tiles.zip", False), ("https://evil.example/?https://packages.example/", False),
                       ("https://packages.example/tiles..zip", True), ("", False)):
        w = World()
        w.lock["tiles"]["source"] = source
        why = expect(w, *([] if ok else [("tiles", "source not allowed")]))
        if why:
            return f"source {source!r}: {why}"

@case("a path that leaves the package is reported and not read")
def _():
    for path in ("../../outside/secret.txt", "data/../../../outside/secret.txt", "data/../tiles.py"):
        w = World()
        w.lock["tiles"]["files"][path] = hashlib.sha256(b"secret").hexdigest()
        why = expect(w, ("tiles", f"unsafe path {path}"))
        if why:
            return f"{path}: {why}"
    w = World()
    path = os.path.join(w.outside, "secret.txt")
    w.lock["tiles"]["files"][path] = hashlib.sha256(b"secret").hexdigest()
    return expect(w, ("tiles", f"unsafe path {path}"))

@case("a link is reported and not followed, even if the content fits")
def _():
    w = World()
    os.symlink(os.path.join(w.outside, "secret.txt"), w.path("tiles", "note.txt"))
    w.lock["tiles"]["files"]["note.txt"] = hashlib.sha256(b"secret").hexdigest()
    os.symlink(os.path.join(w.outside, "nowhere"), w.path("shapes", "broken"))
    return expect(w, ("shapes", "link broken"), ("tiles", "link note.txt"), ("tiles", "missing file note.txt"))

@case("a linked folder is reported and not entered")
def _():
    w = World()
    os.symlink(w.outside, w.path("tiles", "more"))
    w.lock["tiles"]["files"]["more/secret.txt"] = hashlib.sha256(b"secret").hexdigest()
    return expect(w, ("tiles", "link more"), ("tiles", "missing file more/secret.txt"))

@case("a package whose folder is a link")
def _():
    w = World()
    os.rename(w.path("shapes"), os.path.join(w.outside, "shapes"))
    os.symlink(os.path.join(w.outside, "shapes"), w.path("shapes"))
    return expect(w, ("shapes", "link ."), ("shapes", "missing file shapes.py"))

@case("a package name that is a path")
def _():
    for name in ("../outside", "a/b", "..", ""):
        w = World()
        w.lock[name] = {"version": "1.0", "source": "https://packages.example/x.zip", "needs": [], "files": {"secret.txt": "00"}}
        w.lock["tiles"]["needs"].append(name)
        why = expect(w, (name, "unsafe name"))
        if why:
            return f"the name {name!r}: {why}"

@case("needs, circles and packages that nobody uses")
def _():
    w = World()
    w.package("a", {"a.py": "1"}, needs=["b"])
    w.package("b", {"b.py": "1"}, needs=["a", "gone"])
    w.package("c", {"c.py": "1"}, needs=["tiles"])
    why = expect(w, ("a", "not used"), ("b", "needs gone"), ("b", "not used"), ("c", "not used"))
    if why:
        return why
    w.lock["shapes"]["needs"] = ["a"]
    return expect(w, ("b", "needs gone"), ("c", "not used"))

@case("things in the folder that the lock does not know")
def _():
    w = World()
    os.makedirs(w.path("empty"))
    with open(w.path("notes.txt"), "w") as f:
        f.write("x")
    os.symlink(w.outside, w.path("shortcut"))
    return expect(w, ("empty", "not in the lock"), ("notes.txt", "not in the lock"), ("shortcut", "not in the lock"))

@case("a missing folder counts as empty")
def _():
    w = World()
    w.folder = os.path.join(w.temp.name, "nothing")
    gone = [("shapes", "missing file shapes.py")] + [("tiles", f"missing file {p}") for p in ("tiles.py", "data/colours.txt", "data/deep/x.txt")]
    return expect(w, *gone)

@case("nothing from a package is run, and nothing is changed")
def _():
    w = World()
    w.package("trap", {"__init__.py": "raise SystemExit('this package was run')", "trap.py": "import nothing_like_this"})
    w.lock["tiles"]["needs"].append("trap")
    before = repr((w.lock, w.policy)), sorted((d, tuple(f)) for d, _s, f in os.walk(w.folder))
    why = expect(w)
    after = repr((w.lock, w.policy)), sorted((d, tuple(f)) for d, _s, f in os.walk(w.folder))
    return why or ("the audit changed the lock, the policy or the folder" if before != after else None)

done()
''',
    solution={"audit.py": AUDIT_SOL},
    wrong=[
        ("Only the files that the lock names are checked. A foreign file that somebody adds to a package is never mentioned.", {
            "audit.py": AUDIT_SOL.replace('''    problems += [f"unknown file {path}" for path in files - set(expected)]
''', '')}),
        ("Versions are compared as texts. Version 1.10.2 then counts as older than 1.9.0, and a really old version can pass.", {
            "audit.py": AUDIT_SOL.replace("number(entry[\"version\"]) < number(policy[\"minimum\"][name])", "entry[\"version\"] < policy[\"minimum\"][name]")}),
        ("Links are read like normal files. The content is right today, but the link points to a place where anybody can change it tomorrow.", {
            "audit.py": AUDIT_SOL.replace('''            if entry.is_symlink():
                links.add(path)
            elif entry.is_dir(follow_symlinks=False):''', '''            if entry.is_dir():''').replace("entry.is_file(follow_symlinks=False)", "entry.is_file()")}),
        ("The source is only compared at its beginning. A path with two dots leads from the allowed folder to a neighbour.", {
            "audit.py": AUDIT_SOL.replace('''    if ".." in unquote(source).split("/"):
        return False
''', '')}),
    ],
    failure_injection="Changed, missing, added and linked files, paths and names that lead outside, sources that look familiar, circles of needs, and a package that would stop the program if it were run.",
    change_request="The team wants to update `shapes` to a new version. Describe the steps from the download to the new lock, and say at which step a person has to look. What does a fitting checksum prove, and what does it not prove?",
    recovery="Write `scan(root)` first and print its result for the folder `vendor`. As soon as you can trust the two sets, files and links, the file problems are a few lines.",
    hints=[
        "Sort the problems into three groups: what the lock says, what lies in the folder, and what follows from both. Work on one group at a time.",
        "Collect the real files of a package yourself with `os.walk` or `os.scandir`. Then you have two sets of paths, and the differences are easy to name.",
        "Before you open a path from the lock, decide whether it stays inside. Look at its parts: a path that is absolute or contains `..` is suspicious. Check for a link before you read, also in the folders on the way.",
        "`\"1.10.2\" < \"1.9.0\"` is True for texts. Turn a version into a tuple of whole numbers.",
        "`https://packages.example.evil.example/` begins with `https://packages.example`. And a path such as `/ok/../other/` leaves its start. Split the address with `urllib.parse.urlsplit` and compare the parts.",
        "For *not used*, start with the direct packages and follow `needs` until nothing new appears. Two packages may need each other.",
    ],
    notes="""
    The task has three independent parts, and good solutions show this in their structure: files, facts from the lock, and the graph of needs.

    The central decision is to scan the folder first and to compare two sets of paths. It answers *missing*, *unknown* and *link* at once. A solution that walks only through the lock cannot see an added file, and an added file can be the most dangerous one.

    Links and paths with `..` are the same problem: a name that leads somewhere else. Watch for solutions that check the path as text but then open a file through a linked folder. The check records every file that is opened outside.

    A checksum proves that the file is the one that was reviewed. It does not prove that the review was good, or that the source was honest on that day. In the discussion, ask who may change the lock file, because whoever can change both the package and the lock passes this audit.
    """,
    dims=["correctness", "reliability", "requirements"], prereqs=("E10-L04",),
)

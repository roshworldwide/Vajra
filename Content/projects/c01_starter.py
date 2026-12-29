"""C01 room booking: the repository the learner opens. Registers nothing."""

FILES = {
    "README.md": r'''
# Rooms

Room booking for Brackwater College. The library in Hamburg has the Glass Room and the
Attic Studio. The marine station in Halifax has the Pier Room.

    python3 demo.py                          one day of bookings as each person sees it
    python3 tools/door_signs.py 2026-03-04   the signs that the porter prints every morning
    python3 -m unittest discover -s tests    the tests

## Where things are

| File | What it does |
|---|---|
| rooms/desk.py | `BookingDesk`, the only thing the web page calls |
| rooms/engine.py | decides whether a wish is allowed |
| rooms/times.py | reads and writes times such as 2026-03-04T14:00 |
| rooms/store.py | the file service of the college. IT owns it, we may not change it |
| rooms/sign.py | the text of a door sign |
| tools/turns.py | lets two desks work at the same time, in an order you choose |
| data/ | rooms, people, bookings, and the old spreadsheet |
| docs/ | what people asked for, who may do what, how the old spreadsheet works |

Two desk computers use the program at the same time. Each runs its own copy, and they share
nothing except the file service. Python 3.9 or newer, standard library only.
''',
    "demo.py": r'''
"""One day in the Glass Room. Change the wishes below and run the file to try an idea."""
import json

from rooms.desk import BookingDesk
from rooms.store import Store

WISHES = [
    ("cem", "glass", "2026-03-04T12:00", "2026-03-04T13:00"),
    ("ben", "glass", "2026-03-04T09:30", "2026-03-04T10:00"),
    ("ana", "glass", "2026-03-04T08:30", "2026-03-04T12:30"),
]

if __name__ == "__main__":
    with open("data/rooms.json", encoding="utf-8") as f:
        rooms = json.load(f)
    with open("data/people.json", encoding="utf-8") as f:
        people = json.load(f)
    desk = BookingDesk(Store.from_file("data/bookings.json"), rooms, people)
    for wish in WISHES:
        try:
            print("confirmed ", desk.book(*wish)["id"], *wish)
        except Exception as e:
            print(f"{type(e).__name__:10}", *wish, "|", e)
    for b in desk.confirmed("glass"):
        print("  ", b["id"], b["start"], b["end"], b["owner"])
''',
    "docs/legacy.md": r'''
# The old spreadsheet

`data/legacy.csv` is the export of the spreadsheet that the library used until January. One
line is one booking. The columns are separated by semicolons:

    nr;room;date;from;to;name;state

- `nr` was typed by hand. A line was sometimes pasted twice.
- `room` was typed by hand too: "Glass Room", "glass", " GLASS ROOM ".
- `date` is day.month.year. Times use a full stop: `9.00`, `14.30`. A booking until midnight ends at `24.00`.
- `state` is `ok` or `storno`. Storno means cancelled.
- The spreadsheet never checked anything.

All times are the local time of the room.
''',
    "docs/permissions.md": r'''
# Who may do what

Agreed on 22 January by the library and the student council. What the table does not allow is
refused. A person who is not in data/people.json may do nothing at all.

| Action | guest | student | teacher | librarian |
|---|---|---|---|---|
| see which times are taken | yes | yes | yes | yes |
| see who has booked | never | only their own bookings | yes | yes |
| book for themselves | no | up to 120 minutes | up to 480 minutes | up to 480 minutes |
| book for another person | no | no | no | yes |
| cancel a booking | no | their own | their own | anybody's |
| book a weekly series | no | no | yes | yes |

The limit in minutes is the limit of the person at the keyboard. If a librarian books for a
student, 480 minutes count.

Where a name must stay hidden, the program shows the word "busy".
''',
    "docs/requests.md": r'''
# What people asked for

**Marit Lindqvist, librarian, 12 January.** The Glass Room was given to two groups again on
Friday. Both had written themselves into the spreadsheet. I had to send six people home.
Whatever you build, one room must never have two groups at the same time.

**Porter's desk, 13 January.** The key comes back at 11:00 and the next group takes it at
11:00. That has worked for twenty years. Please do not make us wait between groups.

**Ana, student, 14 January.** Last week the computer refused 09:00 to 12:00. Then it let me in
when I tried 09:01 to 12:00. There was a group from 10:00 to 11:00 in there. Very funny.

**Cem, student, 15 January.** People book five minutes "to make a phone call" and the room is
gone for the hour. Can there be a minimum?

**Marit Lindqvist, 16 January.** Agreed with the student council: nothing shorter than 15
minutes, and a student gets at most 120 minutes in one go. Both limits are allowed values
themselves. Teachers may take up to 480 minutes.

**Dr Okafor, teacher, 19 January.** My seminar is every Wednesday. I do not want to type it
twelve times. This can wait until the simple booking works.

**Student council, 20 January.** Students asked for coffee with the booking, a photo of the
room, and a waiting list. We said: not in the first version.
''',
    "data/bookings.json": r'''
[
  {"id": "B1", "room": "glass", "start": "2026-03-04T09:00", "end": "2026-03-04T10:30", "owner": "ana", "status": "confirmed"},
  {"id": "B2", "room": "glass", "start": "2026-03-04T10:30", "end": "2026-03-04T12:00", "owner": "okafor", "status": "confirmed"},
  {"id": "B3", "room": "attic", "start": "2026-03-04T13:00", "end": "2026-03-04T14:00", "owner": "ben", "status": "confirmed"},
  {"id": "B4", "room": "pier", "start": "2026-03-04T09:00", "end": "2026-03-04T11:00", "owner": "duarte", "status": "confirmed"},
  {"id": "B5", "room": "glass", "start": "2026-03-04T23:00", "end": "2026-03-05T01:00", "owner": "duarte", "status": "confirmed"}
]
''',
    "data/legacy.csv": r'''
nr;room;date;from;to;name;state
101;Glass Room;02.03.2026;9.00;10.00;ana;ok
102;glass;02.03.2026;10.00;11.30;ben;ok
103; GLASS ROOM ;02.03.2026;11.00;12.00;cem;ok
104;Attic Studio;02.03.2026;18.00;24.00;duarte;ok
105;attic;03.03.2026;0.00;1.00;duarte;ok
106;Glass Room;03.03.2026;14.00;15.00;ana;storno
107;Glass Room;03.03.2026;14.30;15.30;ben;ok
107;Glass Room;03.03.2026;14.30;15.30;ben;ok
108;Cellar;03.03.2026;9.00;10.00;cem;ok
109;Glass Room;04.03.2026;10.00;11.00;cem;ok
110;Pier Room;04.03.2026;13.00;14.00;okafor;ok
111;Glass Room;31.02.2026;9.00;10.00;ana;ok
112;Attic Studio;05.03.2026;16.00;15.00;ben;ok
113;Attic Studio;05.03.2026;9.00;12.45;frau-hansen;ok
114;Glass Room;06.03.2026;8.00;8.10;cem;ok
110;Pier Room;04.03.2026;16.00;17.00;okafor;ok
''',
    "data/people.json": r'''
{
  "ana": {"role": "student"},
  "ben": {"role": "student"},
  "cem": {"role": "student"},
  "visitor": {"role": "guest"},
  "okafor": {"role": "teacher"},
  "duarte": {"role": "teacher"},
  "lindqvist": {"role": "librarian"}
}
''',
    "data/rooms.json": r'''
{
  "glass": {"name": "Glass Room", "seats": 6, "zone": "Europe/Berlin"},
  "attic": {"name": "Attic Studio", "seats": 12, "zone": "Europe/Berlin"},
  "pier": {"name": "Pier Room", "seats": 20, "zone": "America/Halifax"}
}
''',
    "logs/pilot-week.log": r'''
# Pilot week, desk computers D1 and D2. Every line is one call to the file service.
# "read" gives the version of the file that the desk received, "save" the version after saving.
2026-02-18 09:12:40.105 D1 read  version 38
2026-02-18 09:12:40.231 D1 save  version 39  B31 glass 10:00-11:00 ana     confirmation mailed
2026-02-18 11:47:02.900 D2 read  version 39
2026-02-18 11:47:03.018 D2 save  version 40  B32 attic 15:00-16:00 cem     confirmation mailed
2026-02-18 14:20:07.115 D1 read  version 40
2026-02-18 14:20:07.140 D2 read  version 40
2026-02-18 14:20:07.262 D1 save  version 41  B33 glass 16:00-17:00 ana     confirmation mailed
2026-02-18 14:20:07.310 D2 save  version 42  B33 glass 16:30-17:30 cem     confirmation mailed
2026-02-18 16:55:31.002 D1 read  version 42
2026-02-18 16:55:31.119 D1 save  version 43  B34 glass 12:00-13:00 okafor  confirmation mailed
2026-02-19 08:03:55.710 D2 read  version 43
2026-02-19 08:03:55.744 D1 read  version 43
2026-02-19 08:03:55.803 D2 save  version 44  B35 attic 09:00-10:00 ben     confirmation mailed
2026-02-19 08:03:55.861 D1 save  version 45  B35 glass 09:00-10:00 duarte  confirmation mailed
2026-02-19 08:30:12.400 D2 read  version 45
2026-02-19 08:30:12.517 D2 save  version 46  B36 attic 11:00-12:00 cem     confirmation mailed
# End of the pilot. The file is at version 46 and holds B1 to B36 without a gap in the numbers.
''',
    "rooms/__init__.py": r'''
"""Room booking for Brackwater College."""
''',
    "rooms/desk.py": r'''
"""The booking desk. The web page creates one BookingDesk on each desk computer."""
from rooms.engine import RuleEngineFactory
from rooms.errors import BadRequest, Conflict
from rooms.times import parse


class BookingDesk:
    def __init__(self, store, rooms, people):
        self.store = store
        self.rooms = rooms
        self.people = people
        self.engine = RuleEngineFactory.create("default").build()

    def book(self, who, room, start, end):
        """Confirm a booking and return it."""
        if room not in self.rooms:
            raise BadRequest(f"There is no room {room!r}")
        parse(start)
        parse(end)
        version, bookings = self.store.load()
        wanted = {"id": f"B{len(bookings) + 1}", "room": room, "start": start, "end": end,
                  "owner": who, "status": "confirmed"}
        verdict = self.engine.evaluate(wanted, bookings)
        if not verdict.allowed:
            raise Conflict(verdict.reason, verdict.clashes)
        bookings.append(wanted)
        self.store.save(bookings)
        return wanted

    def confirmed(self, room):
        """All confirmed bookings of a room, earliest first."""
        found = [b for b in self.store.load()[1] if b["room"] == room and b["status"] == "confirmed"]
        return sorted(found, key=lambda b: parse(b["start"]))
''',
    "rooms/engine.py": r'''
"""Pluggable rule engine for bookings.

Rules are registered by name, grouped into profiles, assembled by a builder and evaluated by an
engine. New rules can be plugged in without touching the desk.
"""
import abc

from rooms.times import parse


class Verdict:
    def __init__(self, allowed, reason="", clashes=()):
        self.allowed = allowed
        self.reason = reason
        self.clashes = list(clashes)


class Rule(abc.ABC):
    """One pluggable rule."""

    @abc.abstractmethod
    def evaluate(self, wanted, existing):
        """Return a Verdict."""


class RuleRegistry:
    _rules = {}

    @classmethod
    def register(cls, name):
        def add(rule):
            cls._rules[name] = rule
            return rule
        return add

    @classmethod
    def lookup(cls, name):
        return cls._rules[name]


@RuleRegistry.register("overlap")
class OverlapRule(Rule):
    def evaluate(self, wanted, existing):
        for other in existing:
            if other["room"] != wanted["room"]:
                continue
            if parse(other["start"]) <= parse(wanted["start"]) < parse(other["end"]):
                return Verdict(False, f"The room is taken by {other['id']}", [other["id"]])
        return Verdict(True)


class RuleEngine:
    def __init__(self, rules):
        self._rules = rules

    def evaluate(self, wanted, existing):
        for rule in self._rules:
            verdict = rule.evaluate(wanted, existing)
            if not verdict.allowed:
                return verdict
        return Verdict(True)


class RuleEngineBuilder:
    def __init__(self):
        self._names = []

    def with_rule(self, name):
        self._names.append(name)
        return self

    def build(self):
        return RuleEngine([RuleRegistry.lookup(name)() for name in self._names])


class RuleEngineFactory:
    PROFILES = {"default": ["overlap"]}

    @classmethod
    def create(cls, profile):
        builder = RuleEngineBuilder()
        for name in cls.PROFILES[profile]:
            builder.with_rule(name)
        return builder


def span_text(start, end):
    """'2026-03-04T09:00', '2026-03-04T10:30' becomes '09:00 to 10:30'. Midnight at the end is 24:00."""
    last = "24:00" if end[11:] == "00:00" else end[11:]
    return f"{start[11:]} to {last}"
''',
    "rooms/errors.py": r'''
"""What can go wrong at the desk. The web page shows the text of the error to the person."""


class BadRequest(Exception):
    """The wish itself makes no sense: unknown room, end before start, too short, too long."""


class NotAllowed(Exception):
    """This person may not do this."""


class Conflict(Exception):
    """The room is taken. `clashes` holds the ids of the bookings in the way, earliest first."""

    def __init__(self, message, clashes=()):
        super().__init__(message)
        self.clashes = list(clashes)


class Busy(Exception):
    """The file service was too busy. Nothing was booked, and trying again later is safe."""
''',
    "rooms/sign.py": r'''
"""The sign on the door of a room for one day. It shows times and never names."""
from rooms.engine import span_text


def door_sign(room, bookings, day):
    """Return the text for `day`, for example '2026-03-04'. `room` is the short name of the room."""
    today = [b for b in bookings
             if b["room"] == room and b["status"] == "confirmed" and b["start"].startswith(day)]
    lines = [f"{room.upper()}  {day}"]
    for b in sorted(today, key=lambda b: b["start"]):
        lines.append("  taken " + span_text(b["start"], b["end"]))
    if len(lines) == 1:
        lines.append("  free all day")
    return "\n".join(lines)
''',
    "rooms/store.py": r'''
"""The file service of the college. IT owns this file. We may use it, but not change it.

Every desk computer talks to the same store. A call is never interrupted by another call, but
between two calls of one desk, the other desk may do anything.
"""
import copy
import json


class Store:
    def __init__(self, bookings=()):
        self._version = 0
        self._bookings = copy.deepcopy(list(bookings))

    @classmethod
    def from_file(cls, path):
        with open(path, encoding="utf-8") as f:
            return cls(json.load(f))

    def load(self):
        """Return (version, bookings). The list is a copy, so changing it changes nothing here."""
        return self._version, copy.deepcopy(self._bookings)

    def save(self, bookings):
        """Replace all bookings, whatever happened since you loaded them."""
        self._bookings = copy.deepcopy(list(bookings))
        self._version += 1

    def save_if(self, version, bookings):
        """Replace all bookings only if nobody has saved since `version`. Return True or False."""
        if version != self._version:
            return False
        self.save(bookings)
        return True
''',
    "rooms/times.py": r'''
"""Times are written as 2026-03-04T14:00. That is the local time of the room."""
from datetime import datetime

from rooms.errors import BadRequest

FORMAT = "%Y-%m-%dT%H:%M"


def parse(text):
    try:
        moment = datetime.strptime(text, FORMAT)
    except (TypeError, ValueError):
        raise BadRequest(f"{text!r} is not a time. Write it like 2026-03-04T14:00") from None
    if show(moment) != text:
        raise BadRequest(f"{text!r} is not a time. Write it like 2026-03-04T14:00")
    return moment


def show(moment):
    return moment.strftime(FORMAT)
''',
    "tests/test_desk.py": r'''
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rooms.desk import BookingDesk
from rooms.errors import Conflict
from rooms.store import Store

ROOMS = {"glass": {"name": "Glass Room", "seats": 6, "zone": "Europe/Berlin"}}
PEOPLE = {"ana": {"role": "student"}, "ben": {"role": "student"}}


class DeskTest(unittest.TestCase):
    def setUp(self):
        self.desk = BookingDesk(Store(), ROOMS, PEOPLE)

    def test_a_free_room_can_be_booked(self):
        booking = self.desk.book("ana", "glass", "2026-03-02T09:00", "2026-03-02T10:00")
        self.assertEqual(booking["status"], "confirmed")
        self.assertEqual(self.desk.confirmed("glass"), [booking])

    def test_the_same_time_is_refused(self):
        self.desk.book("ana", "glass", "2026-03-02T09:00", "2026-03-02T10:00")
        with self.assertRaises(Conflict):
            self.desk.book("ben", "glass", "2026-03-02T09:00", "2026-03-02T10:00")


if __name__ == "__main__":
    unittest.main()
''',
    "tools/door_signs.py": r'''
"""Print the door signs of all rooms for one day. The porter's computer starts this at 06:00."""
import importlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Each part of the sign is loaded by name, because the porter's computer once had an older copy.
PARTS = {"sign": "rooms.sign", "span": "rooms.engine", "store": "rooms.store"}


def main(day):
    parts = {name: importlib.import_module(path) for name, path in PARTS.items()}
    with open(os.path.join(ROOT, "data", "rooms.json"), encoding="utf-8") as f:
        rooms = json.load(f)
    bookings = parts["store"].Store.from_file(os.path.join(ROOT, "data", "bookings.json")).load()[1]
    for room in sorted(rooms):
        print(parts["sign"].door_sign(room, bookings, day))
    print("Opening hours: " + parts["span"].span_text(day + "T08:00", day + "T00:00"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2026-03-04")
''',
    "tools/turns.py": r'''
"""Two or more desks at the same time, in exactly the order you choose.

    results = run(store, {"D1": job1, "D2": job2}, "D1 D2 D2 D1")

A job is a function that takes a store and does something with it, for example

    def job1(store):
        return BookingDesk(store, ROOMS, PEOPLE).book("ana", "glass", ...)

Each word in the order allows one desk to make its next call to the store. All its other work
happens between the calls. When the words are used up, the remaining desks finish one after
the other. The result of a job is what it returned, or the exception that stopped it.
"""
import threading


class _Seat:
    """One desk. It runs in its own thread, but only while it has the turn."""

    def __init__(self, store, job):
        self._store = store
        self._job = job
        self._go = threading.Semaphore(0)
        self._pause = threading.Semaphore(0)
        self.ended = False
        self.result = None
        threading.Thread(target=self._work, daemon=True).start()
        self._pause.acquire()                       # until the first call to the store

    def _work(self):
        try:
            self.result = self._job(self)
        except BaseException as e:
            self.result = e
        self.ended = True
        self._pause.release()

    def _call(self, name, *args):
        self._pause.release()
        self._go.acquire()
        return getattr(self._store, name)(*args)

    def load(self):
        return self._call("load")

    def save(self, bookings):
        return self._call("save", bookings)

    def save_if(self, version, bookings):
        return self._call("save_if", version, bookings)

    def turn(self):
        if not self.ended:
            self._go.release()
            self._pause.acquire()


def run(store, jobs, order=""):
    seats = {name: _Seat(store, job) for name, job in jobs.items()}
    for name in order.split():
        seats[name].turn()
    for seat in seats.values():
        while not seat.ended:
            seat.turn()
    return {name: seat.result for name, seat in seats.items()}
''',
}

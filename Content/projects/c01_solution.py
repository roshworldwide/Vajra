"""C01 room booking: the reference solution and the later maintenance change. Registers nothing."""

SOLUTION = {
    "docs/handoff.md": r'''
# Handoff

For the next person who looks after the room booking.

- The rule that must never break: two confirmed bookings of one room never overlap
- Start of a booking: included
- End of a booking: excluded
- Run the tests: python3 -m unittest discover -s tests
- Owner of the file service: college IT, rooms/store.py is not ours
- Undo release 1.1: delete gap_minutes from data/rooms.json, no booking has to change
- Waiting for a decision: L-103, L-109
- Limit: the door sign lists a booking only on the day on which it starts
- Limit: a time that happens twice in October always means the first one, unless it is given in another zone
- Limit: every change writes the whole file, which is fine for thousands of bookings and not for millions
''',
    "docs/incident.md": r'''
# Two confirmations, one booking

During the pilot week two people received a confirmation for a booking that is not in the file.
Nobody noticed until they stood in front of the door. The log has no error line, because the
program never saw a problem.

- Lost bookings: ana, ben
- First wrong line: 2026-02-18 14:20:07.310
- Version D2 had read: 40
- Version in the file when D2 saved: 41

D2 had read version 40. D1 saved version 41 with Ana's booking. Then D2 replaced everything with
its own list, which still came from version 40, so Ana's booking was gone. On 19 February the
same happened to Ben. His room was a different one, so this is not only about overlapping times.

- Would a second check before saving help: no

A second check makes the gap shorter, but the other desk can still save between the check and the
save. The decision and the saving must depend on the same version.

- Call that closes the gap: save_if
- Prevention: a test plays every order of two desks and compares the confirmations with the file. The person who maintains rooms/desk.py owns it, and it runs before each release.
''',
    "docs/release-1.0.md": r'''
# Release 1.0, one room or three, one desk or two

New: roles, cancellations, weekly series, rooms in Halifax and Hamburg, and the old spreadsheet.

The import of data/legacy.csv into data/bookings.json gave these numbers:

- Confirmed: 8
- Cancelled: 1
- Held for a person: L-103, L-109
- Rejected lines: 10, 13, 14, 17
- Repeated lines: 1

The held bookings contradict another booking. Somebody at the library has to call both groups.

- Way back: remove_legacy(store) takes out every record that starts with L- and leaves new bookings alone
- Who has to act: Marit Lindqvist, librarian
''',
    "docs/rules.md": r'''
# Rules for the first version

A booking runs from its start to its end. The group is in the room at the start. At the end the
key is already with the next group, as the porter described on 13 January.

- Start of a booking: included
- End of a booking: excluded
- Shortest booking: 15 minutes
- Longest for a student: 120 minutes
- Longest for a teacher: 480 minutes

The Glass Room is booked from 10:00 to 11:00. A student asks for:

- Case A: allowed (11:00 to 12:00 starts at the moment the first booking ends)
- Case B: refused (09:00 to 12:00 lies around the whole booking)
- Case C: allowed (08:00 to 10:00 is exactly 120 minutes and ends when the group arrives)
- Case D: refused (14:00 to 14:10 is only 10 minutes)
- Case E: refused (10:59 to 11:30 shares one minute)

Not in the first version: coffee, photos of the rooms, a waiting list
Later: the weekly seminar of Dr Okafor
Open question: may a booking last past midnight, and which day does it then belong to?
''',
    "data/rooms.json": r'''
{
  "glass": {"name": "Glass Room", "seats": 6, "zone": "Europe/Berlin"},
  "attic": {"name": "Attic Studio", "seats": 12, "zone": "Europe/Berlin", "gap_minutes": 15},
  "pier": {"name": "Pier Room", "seats": 20, "zone": "America/Halifax"}
}
''',
    "rooms/desk.py": r'''
"""The booking desk. The web page creates one BookingDesk on each desk computer."""
from rooms.errors import BadRequest, Busy, Conflict, NotAllowed
from rooms.overlap import in_the_way
from rooms.times import days_later, instant, instants, on_the_wall, parse, show_utc

SHORTEST = 15
LONGEST = {"student": 120, "teacher": 480, "librarian": 480}     # a guest is missing on purpose
SEES_NAMES = ("teacher", "librarian")
RUNS_SERIES = ("teacher", "librarian")
TRIES = 20


class BookingDesk:
    def __init__(self, store, rooms, people):
        self.store = store
        self.rooms = rooms
        self.people = people

    def book(self, who, room, start, end, owner=None, zone=None):
        """Confirm one booking and return it.

        Only a librarian may name another owner. `zone` is the zone of the clock from which the
        two times were read. Without it, that is the clock in the room.
        """
        return self._reserve(who, room, [(start, end)], owner, zone)[0]

    def book_weekly(self, who, room, start, end, weeks, owner=None, zone=None):
        """Confirm the same time on the clock for some weeks. All of them, or none."""
        if self._role(who) not in RUNS_SERIES:
            raise NotAllowed(f"{who} may not book a series")
        if type(weeks) is not int or not 1 <= weeks <= 20:
            raise BadRequest("A series has 1 to 20 weeks")
        spans = [(days_later(start, 7 * n), days_later(end, 7 * n)) for n in range(weeks)]
        return self._reserve(who, room, spans, owner, zone)

    def _reserve(self, who, room, spans, owner, zone):
        role, owner = self._role(who), owner or who
        if role not in LONGEST:
            raise NotAllowed(f"{who} may not book a room")
        if owner != who and role != "librarian":
            raise NotAllowed(f"{who} may not book for {owner}")
        if owner not in self.people:
            raise BadRequest(f"Nobody here is called {owner!r}")
        if room not in self.rooms:
            raise BadRequest(f"There is no room {room!r}")
        times = [self._times(role, room, start, end, zone) for start, end in spans]

        def add(bookings):
            made, clashes = [], []
            # Counting the records would hand out an old number again after some were removed.
            number = 1 + max((int(b["id"][1:]) for b in bookings if b["id"].startswith("B")), default=0)
            for n, fields in enumerate(times):
                wanted = {"id": f"B{number + n}", "room": room, **fields, "owner": owner, "status": "confirmed"}
                clashes += [b["id"] for b in self._clashes(wanted, bookings)]
                made.append(wanted)
            if clashes:
                raise Conflict("The room is taken by " + ", ".join(clashes), clashes)
            bookings.extend(made)
            return made
        return self._change(add)

    def _times(self, role, room, start, end, zone):
        """The four time fields of a record. The length is measured in minutes that really pass."""
        here = self.rooms[room]["zone"]
        first, last = instant(start, zone or here), instant(end, zone or here)
        minutes = (last - first).total_seconds() / 60
        if not SHORTEST <= minutes <= LONGEST[role]:
            raise BadRequest(f"A booking lasts {SHORTEST} to {LONGEST[role]} minutes, not {minutes:.0f}")
        return {"start": on_the_wall(first, here), "end": on_the_wall(last, here),
                "start_utc": show_utc(first), "end_utc": show_utc(last)}

    def _clashes(self, wanted, bookings):
        settings = self.rooms[wanted["room"]]
        return in_the_way(wanted, bookings, settings["zone"], settings.get("gap_minutes", 0))

    def cancel(self, who, booking_id):
        """Cancel a booking and return its record. The record stays in the file."""
        role = self._role(who)

        def mark(bookings):
            for b in bookings:
                if b["id"] == booking_id:
                    if role != "librarian" and (role not in LONGEST or b["owner"] != who):
                        raise NotAllowed(f"{who} may not cancel {booking_id}")
                    if b["status"] != "cancelled":
                        b["status"], b["cancelled_by"] = "cancelled", who
                    return b
            raise BadRequest(f"There is no booking {booking_id!r}")
        return self._change(mark)

    def _change(self, change):
        """Load, change and save. If another desk saved in between, start again with its result."""
        for _ in range(TRIES):
            version, bookings = self.store.load()
            result = change(bookings)
            if self.store.save_if(version, bookings):
                return result
        raise Busy("Many people are booking at this moment. Nothing was changed, please try again.")

    def confirmed(self, room):
        """All confirmed bookings of a room, earliest first."""
        found = [b for b in self.store.load()[1] if b["room"] == room and b["status"] == "confirmed"]
        return sorted(found, key=lambda b: instants(b, self.rooms[room]["zone"]))

    def day(self, who, room, date):
        """The taken times that touch one day, with "busy" where this person may not see the name."""
        role = self._role(who)
        if room not in self.rooms:
            raise BadRequest(f"There is no room {room!r}")
        midnight = parse(f"{date}T00:00")
        seen = []
        for b in self.confirmed(room):
            if parse(b["end"]) > midnight and (parse(b["start"]) - midnight).days < 1:
                open_name = role in SEES_NAMES or (role == "student" and b["owner"] == who)
                seen.append({"start": b["start"], "end": b["end"], "owner": b["owner"] if open_name else "busy"})
        return seen

    def _role(self, who):
        if who not in self.people:
            raise NotAllowed(f"Nobody here is called {who!r}")
        return self.people[who]["role"]
''',
    "rooms/engine.py": r'''
"""Empty since milestone 4. The overlap rule is in rooms/overlap.py, span_text is in rooms/times.py."""
''',
    "rooms/legacy.py": r'''
"""Brings the old spreadsheet into the booking file. The format is described in docs/legacy.md.

An old line becomes a record with the id L-<nr>. Its status is
  confirmed   the time was free
  cancelled   the line said storno
  held        the line contradicts a confirmed booking. A person must decide. It blocks nothing.
"""
import re

from rooms.errors import BadRequest, Busy
from rooms.overlap import in_the_way
from rooms.times import days_later, instant, show_utc

TRIES = 20


def import_legacy(store, rooms, text):
    """Add all usable lines in one step and return a report. A second run adds nothing."""
    lines, rejected, repeated = _read(rooms, text)
    for _ in range(TRIES):
        version, bookings = store.load()
        known = {b["id"] for b in bookings}
        report = {"confirmed": [], "cancelled": [], "held": [], "rejected": rejected,
                  "repeated": repeated, "already": sum(r["id"] in known for r in lines)}
        for record in lines:
            if record["id"] in known:
                continue
            record = dict(record)
            if record["status"] == "confirmed" and in_the_way(record, bookings, rooms[record["room"]]["zone"]):
                record["status"] = "held"
            bookings.append(record)
            report[record["status"]].append(record["id"])
        if store.save_if(version, bookings):
            return report
    raise Busy("The booking file was too busy. Nothing was imported.")


def remove_legacy(store):
    """Take back the import. Everything that was booked since then stays. Return the removed ids."""
    for _ in range(TRIES):
        version, bookings = store.load()
        removed = [b["id"] for b in bookings if b["id"].startswith("L-")]
        if store.save_if(version, [b for b in bookings if not b["id"].startswith("L-")]):
            return removed
    raise Busy("The booking file was too busy. Nothing was removed.")


def _read(rooms, text):
    """Return (records, rejected lines, number of repeated lines). The header is line 1."""
    names = {}
    for room, settings in rooms.items():
        names[room.lower()] = names[settings["name"].lower()] = room
    records, rejected, repeated = {}, [], 0
    for number, line in enumerate(text.splitlines(), 1):
        if number == 1 or not line.strip():
            continue
        try:
            record = _record(rooms, names, line)
            first = records.setdefault(record["id"], record)
            if first is not record:
                if first != record:
                    raise BadRequest(f"number {record['id'][2:]} was used before for another booking")
                repeated += 1
        except BadRequest as e:
            rejected.append({"line": number, "why": str(e)})
    return list(records.values()), rejected, repeated


def _record(rooms, names, line):
    parts = [part.strip() for part in line.split(";")]
    if len(parts) != 7:
        raise BadRequest(f"expected 7 columns, found {len(parts)}")
    nr, room, date, start, end, name, state = parts
    room = names.get(" ".join(room.lower().split()))
    if room is None:
        raise BadRequest(f"unknown room {parts[1]!r}")
    if state not in ("ok", "storno"):
        raise BadRequest(f"unknown state {state!r}")
    zone = rooms[room]["zone"]
    start, end = _time(date, start), _time(date, end)
    first, last = instant(start, zone), instant(end, zone)
    if last <= first:
        raise BadRequest("the end is not after the start")
    return {"id": f"L-{nr}", "room": room, "start": start, "end": end, "start_utc": show_utc(first),
            "end_utc": show_utc(last), "owner": name, "status": "confirmed" if state == "ok" else "cancelled"}


def _time(date, clock):
    """'04.03.2026' and '9.00' become '2026-03-04T09:00'. The time 24.00 is midnight at the end of the day."""
    d = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", date)
    c = re.fullmatch(r"(\d{1,2})\.(\d{2})", clock)
    if not d or not c:
        raise BadRequest(f"cannot read the time {date} {clock}")
    day = f"{d[3]}-{int(d[2]):02}-{int(d[1]):02}"
    if clock == "24.00":
        return days_later(day + "T00:00", 1)
    return days_later(f"{day}T{int(c[1]):02}:{c[2]}", 0)
''',
    "rooms/overlap.py": r'''
"""Which bookings are in the way of a new one?

A booking owns its start but not its end, so 10:00 to 11:00 and 11:00 to 12:00 do not touch.
"""
from datetime import timedelta

from rooms.times import instants


def in_the_way(wanted, bookings, zone, gap_minutes=0):
    """The confirmed bookings of the same room that `wanted` would overlap, earliest first.

    `zone` is the zone of the room. Instants are compared, never the clock on somebody's wall.
    `gap_minutes` is the cleaning time between two different people. It counts in both directions.
    """
    start, end = instants(wanted, zone)
    found = []
    for b in bookings:
        if b["room"] == wanted["room"] and b["status"] == "confirmed":
            gap = timedelta(minutes=0 if b["owner"] == wanted["owner"] else gap_minutes)
            other_start, other_end = instants(b, zone)
            if start < other_end + gap and other_start < end + gap:
                found.append((other_start, b))
    return [b for _, b in sorted(found, key=lambda pair: pair[0])]
''',
    "rooms/sign.py": r'''
"""The sign on the door of a room for one day. It shows times and never names."""
from rooms.times import span_text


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
    "rooms/times.py": r'''
"""Times are written as 2026-03-04T14:00. That is the local time of the room."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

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


def span_text(start, end):
    """'2026-03-04T09:00', '2026-03-04T10:30' becomes '09:00 to 10:30'. Midnight at the end is 24:00."""
    last = "24:00" if end[11:] == "00:00" else end[11:]
    return f"{start[11:]} to {last}"


def days_later(text, days):
    """The same time on the clock, some days later."""
    return show(parse(text) + timedelta(days=days))


def clock_of(zone):
    try:
        return ZoneInfo(zone)
    except (ZoneInfoNotFoundError, ValueError):
        raise BadRequest(f"There is no time zone data for {zone!r} on this computer") from None


def instant(text, zone):
    """The moment at which the clocks in `zone` show `text`, as a UTC datetime.

    When the clocks go forward, some times never happen. They are refused. When the clocks go
    back, some times happen twice. The first one is meant.
    """
    clock = clock_of(zone)
    wall = parse(text)
    moment = wall.replace(tzinfo=clock).astimezone(timezone.utc)
    if moment.astimezone(clock).replace(tzinfo=None) != wall:
        raise BadRequest(f"{text} does not exist in {zone}, the clocks go forward over it")
    return moment


def on_the_wall(moment, zone):
    """What the clocks in `zone` show at this moment."""
    return show(moment.astimezone(clock_of(zone)))


def show_utc(moment):
    return show(moment) + "Z"


def instants(booking, zone):
    """Start and end of a stored booking in UTC. Records from before release 1.0 only have local times."""
    if "start_utc" in booking:
        return tuple(parse(booking[key][:-1]).replace(tzinfo=timezone.utc) for key in ("start_utc", "end_utc"))
    return instant(booking["start"], zone), instant(booking["end"], zone)
''',
    "tests/test_two_desks.py": r'''
"""Every order of two desks. A confirmation and the file must always agree."""
import itertools
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from rooms.desk import BookingDesk
from rooms.errors import BadRequest, Conflict, NotAllowed
from rooms.legacy import import_legacy, remove_legacy
from rooms.store import Store
from tools.turns import run

ROOMS = {"glass": {"name": "Glass Room", "seats": 6, "zone": "Europe/Berlin"},
         "attic": {"name": "Attic Studio", "seats": 12, "zone": "Europe/Berlin", "gap_minutes": 15}}
PEOPLE = {"ana": {"role": "student"}, "ben": {"role": "student"}, "okafor": {"role": "teacher"}}
ORDERS = [" ".join(o) for o in itertools.product(("D1", "D2"), repeat=6)]


def wish(who, room, start, end):
    return lambda store: BookingDesk(store, ROOMS, PEOPLE).book(who, room, start, end)


class TwoDesks(unittest.TestCase):
    def play(self, one, two):
        for order in ORDERS:
            store = Store()
            yield order, store, run(store, {"D1": one, "D2": two}, order)

    def test_only_one_of_two_overlapping_wishes_is_confirmed(self):
        one = wish("ana", "glass", "2026-03-02T09:00", "2026-03-02T10:00")
        two = wish("ben", "glass", "2026-03-02T09:30", "2026-03-02T10:30")
        for order, store, results in self.play(one, two):
            with self.subTest(order=order):
                confirmed = [r for r in results.values() if isinstance(r, dict)]
                self.assertEqual(store.load()[1], confirmed)
                self.assertEqual(len(confirmed), 1)

    def test_two_different_rooms_are_both_kept(self):
        one = wish("ana", "glass", "2026-03-02T09:00", "2026-03-02T10:00")
        two = wish("ben", "attic", "2026-03-02T09:00", "2026-03-02T10:00")
        for order, store, results in self.play(one, two):
            with self.subTest(order=order):
                self.assertEqual({b["owner"] for b in store.load()[1]}, {"ana", "ben"})


class Rules(unittest.TestCase):
    def setUp(self):
        self.store = Store()
        self.desk = BookingDesk(self.store, ROOMS, PEOPLE)

    def test_the_next_group_may_start_when_the_first_one_ends(self):
        self.desk.book("ana", "glass", "2026-03-02T10:00", "2026-03-02T11:00")
        self.desk.book("ben", "glass", "2026-03-02T11:00", "2026-03-02T12:00")
        self.assertEqual(len(self.desk.confirmed("glass")), 2)

    def test_the_studio_needs_a_gap(self):
        self.desk.book("ana", "attic", "2026-03-02T10:00", "2026-03-02T11:00")
        with self.assertRaises(Conflict):
            self.desk.book("ben", "attic", "2026-03-02T11:14", "2026-03-02T12:00")
        self.desk.book("ben", "attic", "2026-03-02T11:15", "2026-03-02T12:00")

    def test_a_student_may_not_book_a_series(self):
        with self.assertRaises(NotAllowed):
            self.desk.book_weekly("ana", "glass", "2026-03-02T10:00", "2026-03-02T11:00", 2)

    def test_a_time_that_the_clocks_skip_is_refused(self):
        with self.assertRaises(BadRequest):
            self.desk.book("ana", "glass", "2026-03-29T02:30", "2026-03-29T03:30")

    def test_the_import_can_be_taken_back(self):
        with open(os.path.join(ROOT, "data", "legacy.csv"), encoding="utf-8") as f:
            text = f.read().replace("Pier Room", "Glass Room")
        import_legacy(self.store, ROOMS, text)
        booking = self.desk.book("ana", "glass", "2026-05-04T10:00", "2026-05-04T11:00")
        remove_legacy(self.store)
        self.assertEqual(self.store.load()[1], [booking])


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
PARTS = {"sign": "rooms.sign", "span": "rooms.times", "store": "rooms.store"}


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
}

MAINTENANCE = {
    "rooms/desk.py": r'''
"""The booking desk. The web page creates one BookingDesk on each desk computer."""
from rooms.errors import BadRequest, Busy, Conflict, NotAllowed
from rooms.overlap import in_the_way
from rooms.times import days_later, instant, instants, on_the_wall, parse, show_utc

SHORTEST = 15
LONGEST = {"student": 120, "teacher": 480, "librarian": 480}     # a guest is missing on purpose
SEES_NAMES = ("teacher", "librarian")
RUNS_SERIES = ("teacher", "librarian")
TRIES = 20


class BookingDesk:
    def __init__(self, store, rooms, people):
        self.store = store
        self.rooms = rooms
        self.people = people

    def book(self, who, room, start, end, owner=None, zone=None):
        """Confirm one booking and return it.

        Only a librarian may name another owner. `zone` is the zone of the clock from which the
        two times were read. Without it, that is the clock in the room.
        """
        return self._reserve(who, room, [(start, end)], owner, zone)[0]

    def book_weekly(self, who, room, start, end, weeks, owner=None, zone=None):
        """Confirm the same time on the clock for some weeks. All of them, or none."""
        if self._role(who) not in RUNS_SERIES:
            raise NotAllowed(f"{who} may not book a series")
        if type(weeks) is not int or not 1 <= weeks <= 20:
            raise BadRequest("A series has 1 to 20 weeks")
        spans = [(days_later(start, 7 * n), days_later(end, 7 * n)) for n in range(weeks)]
        return self._reserve(who, room, spans, owner, zone)

    def _reserve(self, who, room, spans, owner, zone):
        role, owner = self._role(who), owner or who
        if role not in LONGEST:
            raise NotAllowed(f"{who} may not book a room")
        if owner != who and role != "librarian":
            raise NotAllowed(f"{who} may not book for {owner}")
        if owner not in self.people:
            raise BadRequest(f"Nobody here is called {owner!r}")
        if room not in self.rooms:
            raise BadRequest(f"There is no room {room!r}")
        times = [self._times(role, room, start, end, zone) for start, end in spans]

        def add(bookings):
            made, clashes = [], []
            # Counting the records would hand out an old number again after some were removed.
            number = 1 + max((int(b["id"][1:]) for b in bookings if b["id"].startswith("B")), default=0)
            for n, fields in enumerate(times):
                wanted = {"id": f"B{number + n}", "room": room, **fields, "owner": owner, "status": "confirmed"}
                clashes += [b["id"] for b in self._clashes(wanted, bookings)]
                made.append(wanted)
            if clashes:
                raise Conflict("The room is taken by " + ", ".join(clashes), clashes)
            bookings.extend(made)
            return made
        return self._change(add)

    def _times(self, role, room, start, end, zone):
        """The four time fields of a record. The length is measured in minutes that really pass."""
        here = self.rooms[room]["zone"]
        first, last = instant(start, zone or here), instant(end, zone or here)
        minutes = (last - first).total_seconds() / 60
        if not SHORTEST <= minutes <= LONGEST[role]:
            raise BadRequest(f"A booking lasts {SHORTEST} to {LONGEST[role]} minutes, not {minutes:.0f}")
        return {"start": on_the_wall(first, here), "end": on_the_wall(last, here),
                "start_utc": show_utc(first), "end_utc": show_utc(last)}

    def _clashes(self, wanted, bookings):
        settings = self.rooms[wanted["room"]]
        return in_the_way(wanted, bookings, settings["zone"], settings.get("gap_minutes", 0))

    def move(self, who, booking_id, start, end, zone=None):
        """Give a booking new times in the same room. If that is impossible, the old times stay."""
        role = self._role(who)

        def shift(bookings):
            b = self._own(who, role, booking_id, bookings, "move")
            if b["status"] != "confirmed":
                raise BadRequest(f"{booking_id} is {b['status']} and cannot be moved")
            wanted = {**b, **self._times(role, b["room"], start, end, zone)}
            others = [x for x in bookings if x is not b]
            clashes = [x["id"] for x in self._clashes(wanted, others)]
            if clashes:
                raise Conflict("The room is taken by " + ", ".join(clashes), clashes)
            b.update(wanted)
            return b
        return self._change(shift)

    def cancel(self, who, booking_id):
        """Cancel a booking and return its record. The record stays in the file."""
        role = self._role(who)

        def mark(bookings):
            b = self._own(who, role, booking_id, bookings, "cancel")
            if b["status"] != "cancelled":
                b["status"], b["cancelled_by"] = "cancelled", who
            return b
        return self._change(mark)

    def _change(self, change):
        """Load, change and save. If another desk saved in between, start again with its result."""
        for _ in range(TRIES):
            version, bookings = self.store.load()
            result = change(bookings)
            if self.store.save_if(version, bookings):
                return result
        raise Busy("Many people are booking at this moment. Nothing was changed, please try again.")

    @staticmethod
    def _own(who, role, booking_id, bookings, verb):
        """The booking with this id, if the person may change it."""
        for b in bookings:
            if b["id"] == booking_id:
                if role != "librarian" and (role not in LONGEST or b["owner"] != who):
                    raise NotAllowed(f"{who} may not {verb} {booking_id}")
                return b
        raise BadRequest(f"There is no booking {booking_id!r}")

    def confirmed(self, room):
        """All confirmed bookings of a room, earliest first."""
        found = [b for b in self.store.load()[1] if b["room"] == room and b["status"] == "confirmed"]
        return sorted(found, key=lambda b: instants(b, self.rooms[room]["zone"]))

    def day(self, who, room, date):
        """The taken times that touch one day, with "busy" where this person may not see the name."""
        role = self._role(who)
        if room not in self.rooms:
            raise BadRequest(f"There is no room {room!r}")
        midnight = parse(f"{date}T00:00")
        seen = []
        for b in self.confirmed(room):
            if parse(b["end"]) > midnight and (parse(b["start"]) - midnight).days < 1:
                open_name = role in SEES_NAMES or (role == "student" and b["owner"] == who)
                seen.append({"start": b["start"], "end": b["end"], "owner": b["owner"] if open_name else "busy"})
        return seen

    def _role(self, who):
        if who not in self.people:
            raise NotAllowed(f"Nobody here is called {who!r}")
        return self.people[who]["role"]
''',
}

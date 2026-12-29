"""C02 reading list: the reference solution and the later maintenance change. Registers nothing."""

SOLUTION = {
    "docs/incident.md": r'''
# "Saved" was not true

Tom's phone said "saved" for every link, and two of them are gone.

- Shown as saved before it was on the disk: 08:20:45.104
- Lost changes: Night trains to Vienna, Ferry timetable
- Why the second one was lost: the first change left half a line without an end, and the next change was written into the same line, so the whole line became unreadable
- Right order: first the disk, then the screen
- What must happen at the start: an unfinished last line is cut off before anything new is written

The log says "ignored" twice. The first time that was harmless, because the person had lost only
what was never written. The second time it hid a change that had been written completely.

- Prevention: a test lets the battery die at every step and in every part of a line, and compares what was promised with what is there after the start. The client team owns it.
''',
    "docs/policy.md": r'''
# What happens when two devices disagree

Worked out from docs/decisions.md. Before each case both devices know everything, and the highest
number is 10.

Case A, a new title on the phone and a read mark on the laptop: they are different fields.

- Case A title: Slow bread
- Case A read: yes

Case B, the laptop made two changes, so the second one has number 12.

- Case B title: Rye bread

Case C, both changes have number 11. The later name in the alphabet decides.

- Case C title: Sourdough

Case D, a deletion against two new titles.

- Case D on the phone: deleted
- Case D after restoring: Loaf

Case E, the clock of the tablet is wrong and does not matter. Its change has number 11.

- Case E number of the next change: 12

- Deletion against a new title: deletion wins, the title is kept for the bin
- Who can lose: somebody who renames a link at the same time as another person sees their title replaced
''',
    "docs/release-1.1.md": r'''
# Shelf 1.1

For users:

- Links that were saved without a network reach all devices, also when the battery dies.
- A deleted link stays deleted. It waits in the bin and can be restored.
- New: every link has a history, and one change can be undone.

For the people who look after it:

- Deletion against a new title: deletion wins
- Equal numbers: the later name in the alphabet wins
- Undo a change: device.undo(change_id), the ids are in device.history(item)
- Can version 1.0 read what 1.1 writes: yes, undo is an ordinary change
- Way back: install 1.0 again, no data has to be converted
- Run the tests: python3 -m unittest discover -s tests
- Limit: letters such as ø that Unicode does not split into a letter and a mark are not found without the mark
- Limit: the same link saved on two devices appears twice
- Limit: the service keeps every change for ever, also the text of deleted links
- Limit: two devices with the same name would make different changes with the same id, and the service would refuse them
''',
    "shelf/device.py": r'''
"""The reading list on one device.

Everything is built from changes. A change is a dict that never changes again, and it is on the
disk before the screen may say "saved":

    {"id": "12-phone", "number": 12, "by": "phone", "item": "3-phone", "set": {"title": "Slow bread"}}

For every field of a link, the change with the highest rank wins. That is a maximum, so the list
does not depend on the order in which the changes arrive or on how often they arrive.
"""
import json

from shelf.disk import Disk
from shelf.search import matches


class Gone(Exception):
    """There is no such link on this device, or it was deleted."""


def rank(change):
    return change["number"], change["by"]


class Device:
    def __init__(self, name, disk=None):
        self.name = name
        self.disk = disk or Disk()
        self.file = f"shelf-{name}.jsonl"
        self.changes = {}        # change id -> change, everything this device has ever seen
        self.fields = {}         # item id -> {field: the winning change}
        self.unconfirmed = {}    # own changes that the service has not returned yet
        self.cursor = 0          # last place in the log that we have received
        self.highest = 0         # highest number made or received
        self._start()

    # What the screens call

    def add(self, link, title):
        """Save a link and return its id."""
        return self._make(None, {"link": link, "title": title, "read": False, "deleted": False})

    def rename(self, item, title):
        self._make(self._present(item), {"title": title})

    def mark(self, item, read=True):
        self._make(self._present(item), {"read": bool(read)})

    def delete(self, item):
        """Put a link into the bin. Deleting it twice is the same as once."""
        if not self._value(item, "deleted"):
            self._make(item, {"deleted": True})

    def restore(self, item):
        """Take a link out of the bin again."""
        if self._value(item, "deleted"):
            self._make(item, {"deleted": False})

    def items(self):
        """All links, sorted by title and then by id."""
        return self._list(deleted=False)

    def bin(self):
        """The deleted links, in the same form and order."""
        return self._list(deleted=True)

    def search(self, wanted):
        return [x for x in self.items() if matches(x["title"], wanted)]

    def history(self, item):
        """Every change of one link, the lowest rank first."""
        self._value(item, "link")
        found = []
        for change in sorted(self.changes.values(), key=rank):
            if change["item"] == item:
                what, value = ("added", change["set"]["title"]) if "link" in change["set"] else next(iter(change["set"].items()))
                found.append({"change": change["id"], "by": change["by"], "what": what, "value": value})
        return found

    def undo(self, change_id):
        """Give a field the value from before one change. Return False if that change is not in effect."""
        change = self.changes.get(change_id)
        if change is None or "link" in change["set"]:
            return False
        item, field = change["item"], next(iter(change["set"]))
        if self.fields[item][field] is not change or (field != "deleted" and self._value(item, "deleted")):
            return False
        before = [c for c in self.changes.values()
                  if c["item"] == item and field in c["set"] and rank(c) < rank(change)]
        self._make(item, {field: max(before, key=rank)["set"][field]})
        return True

    # Talking to the service

    def waiting(self):
        """How many own changes the service has not confirmed yet."""
        return len(self.unconfirmed)

    def request(self):
        """What to send to the service now. Asking twice is harmless."""
        return {"device": self.name, "after": self.cursor, "changes": list(self.unconfirmed.values())}

    def receive(self, reply):
        """Take in a reply of the service. It may be old, and it may come twice."""
        if reply["after"] > self.cursor:
            return               # something between our cursor and this reply is missing
        if reply["cursor"] > self.cursor:
            news = reply["changes"][self.cursor - reply["after"]:]
            self._write({"got": news, "cursor": reply["cursor"]})
            self._took(news, reply["cursor"])

    # Inside

    def _list(self, deleted):
        found = [{"id": item, **{field: self._value(item, field) for field in ("link", "title", "read")}}
                 for item, fields in self.fields.items()
                 if "link" in fields and self._value(item, "deleted") == deleted]
        return sorted(found, key=lambda x: (x["title"].casefold(), x["id"]))

    def _value(self, item, field):
        if "link" not in self.fields.get(item, {}):
            raise Gone(f"There is no link {item!r} on {self.name}")
        return self.fields[item][field]["set"][field]

    def _present(self, item):
        if self._value(item, "deleted"):
            raise Gone(f"{item!r} was deleted")
        return item

    def _make(self, item, values):
        """Make a change of our own. Return the id of the link."""
        number = self.highest + 1
        change_id = f"{number}-{self.name}"
        change = {"id": change_id, "number": number, "by": self.name, "item": item or change_id, "set": values}
        self._write({"made": change})
        self._learn(change)
        self.unconfirmed[change_id] = change
        return change["item"]

    def _learn(self, change):
        """Take a change into account. Knowing it already makes no difference."""
        if change["id"] in self.changes:
            return
        self.changes[change["id"]] = change
        self.highest = max(self.highest, change["number"])
        fields = self.fields.setdefault(change["item"], {})
        for field in change["set"]:
            if field not in fields or rank(change) > rank(fields[field]):
                fields[field] = change

    def _took(self, news, cursor):
        for change in news:
            self._learn(change)
            self.unconfirmed.pop(change["id"], None)
        self.cursor = cursor

    def _write(self, entry):
        """One line per event. An unfinished line has no end, so the next start can see it."""
        self.disk.append(self.file, json.dumps(entry) + "\n")

    def _start(self):
        """Read the file. If the battery died in the middle of a line, cut the line off first.

        Otherwise the next line would be glued to the torn one, and both would be unreadable.
        """
        text = self.disk.read(self.file)
        good = text[:text.rfind("\n") + 1]
        if good != text:
            self.disk.replace(self.file, good)
        for line in good.splitlines():
            entry = json.loads(line)
            if "made" in entry:
                self._learn(entry["made"])
                self.unconfirmed[entry["made"]["id"]] = entry["made"]
            else:
                self._took(entry["got"], entry["cursor"])
''',
    "shelf/search.py": r'''
"""Finding links by their title.

Two texts that look the same must find each other, however they are stored. Accents on Latin
letters do not matter, because many people do not type them. In other scripts a mark makes a
different letter, so it stays.
"""
import unicodedata


def fold(text):
    """A form of the text that is only good for comparing."""
    text = unicodedata.normalize("NFKD", unicodedata.normalize("NFKD", text).casefold())
    kept, latin = [], False
    for c in text:
        if unicodedata.combining(c):
            if latin:
                continue
        else:
            latin = unicodedata.name(c, "").startswith("LATIN ")
        kept.append(c)
    return "".join(kept)


def matches(title, wanted):
    """True if every word that the person typed is somewhere in the title."""
    title = fold(title)
    return all(word in title for word in fold(wanted).split())
''',
    "tests/converge.py": r'''
"""Looks for two devices that disagree, or that agree on the wrong list.

find_problem(Device, Service) plays many seeded weeks with three devices and a bad network. It
returns None, or a text that says what went wrong in which seed.
"""
import random

NAMES = ("laptop", "phone", "tablet")


def find_problem(Device, Service, seeds=range(120)):
    for seed in seeds:
        problem = _week(Device, Service, random.Random(seed))
        if problem:
            return f"seed {seed}: {problem}"
    return None


def _week(Device, Service, rng):
    service = Service()
    devices = {name: Device(name) for name in NAMES}
    on_the_way = []                          # (device name, reply), in no particular order
    added, deleted, restored, titles = {}, set(), set(), {}
    for step in range(30):
        name = rng.choice(NAMES)
        device, action = devices[name], rng.random()
        known = [x["id"] for x in device.items()]
        if action < 0.15 or not known and action < 0.45:
            added[device.add(f"https://example.org/{step}", f"title {step}")] = f"title {step}"
        elif action < 0.35 and known:
            item = rng.choice(known)
            device.rename(item, f"title {step}")
            titles.setdefault(item, set()).add(f"title {step}")
        elif action < 0.42 and known:
            device.mark(rng.choice(known), rng.random() < 0.7)
        elif action < 0.50 and known:
            item = rng.choice(known)
            device.delete(item)
            deleted.add(item)
        elif action < 0.55 and device.bin():
            item = rng.choice(device.bin())["id"]
            device.restore(item)
            restored.add(item)
        elif action < 0.80:
            reply = service.answer(device.request())
            if rng.random() < 0.8:
                on_the_way += [(name, reply)] * rng.choice((1, 1, 2))
        elif on_the_way:
            to, reply = on_the_way.pop(rng.randrange(len(on_the_way)))
            devices[to].receive(reply)
    rng.shuffle(on_the_way)
    for to, reply in on_the_way:
        devices[to].receive(reply)
    for _ in range(2):
        for device in devices.values():
            device.receive(service.answer(device.request()))

    lists = {name: (device.items(), device.bin()) for name, device in devices.items()}
    first = lists["laptop"]
    for name, found in lists.items():
        if found != first:
            return f"laptop shows {first}, {name} shows {found}"
    shown, binned = ({x["id"]: x["title"] for x in part} for part in first)
    for item, title in added.items():
        if item not in shown and item not in binned:
            return f"all devices agree, but {title!r} is nowhere"
        if item not in deleted and item not in shown:
            return f"nobody deleted {title!r}, but it is in the bin"
        if item in deleted and item not in restored and item in shown:
            return f"{title!r} was deleted and never restored, but it is on the list"
        if {**shown, **binned}[item] not in titles.get(item, {title}):
            return f"{title!r} was renamed to one of {titles[item]}, but shows {({**shown, **binned})[item]!r}"
    return None
''',
    "tests/test_sync.py": r'''
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shelf.device import Device, Gone
from shelf.disk import Disk, PowerCut
from shelf.service import Service
from tests.converge import find_problem


def talk(service, *devices):
    for device in devices:
        device.receive(service.answer(device.request()))


class Sync(unittest.TestCase):
    def setUp(self):
        self.service, self.phone, self.laptop = Service(), Device("phone"), Device("laptop")
        self.item = self.phone.add("https://example.org/bread", "Bread")
        talk(self.service, self.phone, self.laptop)

    def test_120_seeded_weeks_end_with_the_same_list(self):
        self.assertIsNone(find_problem(Device, Service))

    def test_a_deletion_beats_a_higher_number(self):
        self.laptop.delete(self.item)
        self.phone.rename(self.item, "Rye")
        self.phone.rename(self.item, "Loaf")
        talk(self.service, self.laptop, self.phone, self.laptop)
        for device in (self.phone, self.laptop):
            self.assertEqual(device.items(), [])
            self.assertEqual(device.bin()[0]["title"], "Loaf")
            with self.assertRaises(Gone):
                device.rename(self.item, "Too late")

    def test_an_old_reply_changes_nothing(self):
        old = self.service.answer(self.laptop.request())
        self.phone.rename(self.item, "Rye")
        talk(self.service, self.phone, self.laptop)
        self.laptop.receive(old)
        self.assertEqual(self.laptop.items()[0]["title"], "Rye")
        self.assertEqual(self.laptop.request()["after"], 2)

    def test_undo_travels(self):
        self.laptop.rename(self.item, "Blub")
        talk(self.service, self.laptop, self.phone)
        change = self.phone.history(self.item)[-1]
        self.assertEqual((change["by"], change["value"]), ("laptop", "Blub"))
        self.assertTrue(self.phone.undo(change["change"]))
        self.assertFalse(self.phone.undo(change["change"]))
        talk(self.service, self.phone, self.laptop)
        self.assertEqual(self.laptop.items()[0]["title"], "Bread")


class Battery(unittest.TestCase):
    def test_what_was_promised_survives_every_cut(self):
        for steps in range(6):
            for part in (0, 0.5, 0.99):
                with self.subTest(steps=steps, part=part):
                    disk, promised = Disk(), []
                    disk.cut_after(steps, part)
                    try:
                        for n in range(6):
                            Device("phone", disk).add("https://example.org", f"link {n}")
                            promised.append(f"link {n}")
                    except PowerCut:
                        pass
                    disk.cut_after(None)
                    Device("phone", disk).add("https://example.org", "link 9")
                    self.assertEqual([x["title"] for x in Device("phone", disk).items()], promised + ["link 9"])


class Search(unittest.TestCase):
    def test_words_accents_and_other_scripts(self):
        phone = Device("phone")
        for title in ("E\u0301cole de voile", "Straße", "がっこう"):
            phone.add("https://example.org", title)
        for wanted, title in (("voile ecole", "E\u0301cole de voile"), ("STRASSE", "Straße"), ("がっこう", "がっこう")):
            self.assertEqual([x["title"] for x in phone.search(wanted)], [title])
        self.assertEqual(phone.search("かっこう"), [])


if __name__ == "__main__":
    unittest.main()
''',
}

MAINTENANCE = {
    "shelf/device.py": r'''
"""The reading list on one device.

Everything is built from changes. A change is a dict that never changes again, and it is on the
disk before the screen may say "saved":

    {"id": "12-phone", "number": 12, "by": "phone", "item": "3-phone", "set": {"title": "Slow bread"}}

For every field of a link, the change with the highest rank wins. That is a maximum, so the list
does not depend on the order in which the changes arrive or on how often they arrive.
"""
import json

from shelf.disk import Disk
from shelf.search import matches


class Gone(Exception):
    """There is no such link on this device, or it was deleted."""


def rank(change):
    return change["number"], change["by"]


class Device:
    def __init__(self, name, disk=None):
        self.name = name
        self.disk = disk or Disk()
        self.file = f"shelf-{name}.jsonl"
        self.changes = {}        # change id -> change, everything this device has ever seen
        self.fields = {}         # item id -> {field: the winning change}
        self.unconfirmed = {}    # own changes that the service has not returned yet
        self.cursor = 0          # last place in the log that we have received
        self.highest = 0         # highest number made or received
        self.places = {}         # change id -> its place in the log, once we know it
        self.all_seen = 0        # last place that every device has received
        self.stale = False       # True if the file still holds text of a removed link
        self._start()

    # What the screens call

    def add(self, link, title):
        """Save a link and return its id."""
        return self._make(None, {"link": link, "title": title, "read": False, "deleted": False})

    def rename(self, item, title):
        self._make(self._present(item), {"title": title})

    def mark(self, item, read=True):
        self._make(self._present(item), {"read": bool(read)})

    def delete(self, item):
        """Put a link into the bin. Deleting it twice is the same as once."""
        if not self._value(item, "deleted"):
            self._make(item, {"deleted": True})

    def restore(self, item):
        """Take a link out of the bin again."""
        if self._value(item, "deleted"):
            self._make(item, {"deleted": False})

    def items(self):
        """All links, sorted by title and then by id."""
        return self._list(deleted=False)

    def bin(self):
        """The deleted links, in the same form and order."""
        return self._list(deleted=True)

    def search(self, wanted):
        return [x for x in self.items() if matches(x["title"], wanted)]

    def history(self, item):
        """Every change of one link, the lowest rank first."""
        self._value(item, "link")
        found = []
        for change in sorted(self.changes.values(), key=rank):
            if change["item"] == item:
                what, value = ("added", change["set"]["title"]) if "link" in change["set"] else next(iter(change["set"].items()))
                found.append({"change": change["id"], "by": change["by"], "what": what, "value": value})
        return found

    def undo(self, change_id):
        """Give a field the value from before one change. Return False if that change is not in effect."""
        change = self.changes.get(change_id)
        if change is None or "link" in change["set"]:
            return False
        item, field = change["item"], next(iter(change["set"]))
        if self.fields[item][field] is not change or (field != "deleted" and self._value(item, "deleted")):
            return False
        before = [c for c in self.changes.values()
                  if c["item"] == item and field in c["set"] and rank(c) < rank(change)]
        self._make(item, {field: max(before, key=rank)["set"][field]})
        return True

    def clean(self):
        """Remove links from the bin for good, on all devices. Return their ids.

        Only links whose deletion has reached every device are ready. The removal is a change like
        the others, and it beats every other change of the link.
        """
        ready = []
        for x in self.bin():
            place = self.places.get(self.fields[x["id"]]["deleted"]["id"])
            if place is not None and place <= self.all_seen:
                ready.append(x["id"])
        for item in ready:
            self._make(item, {"removed": True})
        if self.stale:
            self._pack()
        return ready

    # Talking to the service

    def waiting(self):
        """How many own changes the service has not confirmed yet."""
        return len(self.unconfirmed)

    def request(self):
        """What to send to the service now. Asking twice is harmless."""
        return {"device": self.name, "after": self.cursor, "changes": list(self.unconfirmed.values())}

    def receive(self, reply):
        """Take in a reply of the service. It may be old, and it may come twice."""
        if reply["after"] > self.cursor:
            return               # something between our cursor and this reply is missing
        if reply["cursor"] > self.cursor or reply["all_seen"] > self.all_seen:
            news = reply["changes"][max(0, self.cursor - reply["after"]):]
            cursor, seen = max(self.cursor, reply["cursor"]), max(self.all_seen, reply["all_seen"])
            self._write({"got": news, "cursor": cursor, "all_seen": seen})
            self._took(news, cursor, seen)
            if self.stale:
                self._pack()

    # Inside

    def _list(self, deleted):
        found = [{"id": item, **{field: self._value(item, field) for field in ("link", "title", "read")}}
                 for item, fields in self.fields.items()
                 if "link" in fields and self._value(item, "deleted") == deleted]
        return sorted(found, key=lambda x: (x["title"].casefold(), x["id"]))

    def _value(self, item, field):
        if "link" not in self.fields.get(item, {}):
            raise Gone(f"There is no link {item!r} on {self.name}")
        return self.fields[item][field]["set"][field]

    def _present(self, item):
        if self._value(item, "deleted"):
            raise Gone(f"{item!r} was deleted")
        return item

    def _make(self, item, values):
        """Make a change of our own. Return the id of the link."""
        number = self.highest + 1
        change_id = f"{number}-{self.name}"
        change = {"id": change_id, "number": number, "by": self.name, "item": item or change_id, "set": values}
        self._write({"made": change})
        self._learn(change)
        self.unconfirmed[change_id] = change
        return change["item"]

    def _learn(self, change):
        """Take a change into account. Knowing it already makes no difference."""
        if change["id"] in self.changes:
            return
        self.highest = max(self.highest, change["number"])
        if self._removed(change["item"]) and "removed" not in change["set"]:
            self.stale = True
            return
        self.changes[change["id"]] = change
        fields = self.fields.setdefault(change["item"], {})
        for field in change["set"]:
            if field not in fields or rank(change) > rank(fields[field]):
                fields[field] = change
        if "removed" in change["set"]:
            self._forget(change["item"])

    def _removed(self, item):
        return "removed" in self.fields.get(item, {})

    def _forget(self, item):
        """Keep only the notes that the link was removed, and nothing of what it said."""
        self.changes = {key: c for key, c in self.changes.items() if c["item"] != item or "removed" in c["set"]}
        self.fields[item] = {"removed": self.fields[item]["removed"]}
        self.stale = True

    def _took(self, news, cursor, all_seen):
        for place, change in enumerate(news, cursor - len(news) + 1):
            self._learn(change)
            self.unconfirmed.pop(change["id"], None)
            self.places[change["id"]] = place
        self.cursor, self.all_seen = cursor, all_seen

    def _write(self, entry):
        """One line per event. An unfinished line has no end, so the next start can see it."""
        self.disk.append(self.file, json.dumps(entry) + "\n")

    def _start(self):
        """Read the file. If the battery died in the middle of a line, cut the line off first.

        Otherwise the next line would be glued to the torn one, and both would be unreadable.
        """
        text = self.disk.read(self.file)
        good = text[:text.rfind("\n") + 1]
        if good != text:
            self.disk.replace(self.file, good)
        for line in good.splitlines():
            entry = json.loads(line)
            if "made" in entry:
                self._learn(entry["made"])
                self.unconfirmed[entry["made"]["id"]] = entry["made"]
            elif "all" in entry:
                for change in entry["all"]:
                    self._learn(change)
                self.unconfirmed = {change["id"]: change for change in entry["unconfirmed"]}
                self.places, self.highest = entry["places"], entry["highest"]
                self.cursor, self.all_seen = entry["cursor"], entry["all_seen"]
            else:
                self._took(entry["got"], entry["cursor"], entry.get("all_seen", 0))
        if self.stale:
            self._pack()

    def _pack(self):
        """Write the file again without what was removed. One step, so the battery may die here too."""
        self.places = {key: place for key, place in self.places.items() if key in self.changes}
        entry = {"all": list(self.changes.values()), "unconfirmed": list(self.unconfirmed.values()), "places": self.places,
                 "highest": self.highest, "cursor": self.cursor, "all_seen": self.all_seen}
        self.disk.replace(self.file, json.dumps(entry) + "\n")
        self.stale = False
''',
}

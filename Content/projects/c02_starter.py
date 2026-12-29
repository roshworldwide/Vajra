"""C02 reading list: the repository the learner opens. Registers nothing."""

FILES = {
    "README.md": r'''
# Shelf

A reading list for people who read on trains. Links are saved on the phone and on the laptop,
with or without a network, and both show the same list as soon as they have talked to the
service.

    python3 demo.py                          a train ride with a phone and a laptop
    python3 -m unittest discover -s tests    the tests

| File | What it does |
|---|---|
| shelf/device.py | `Device`, the list on one phone or laptop. The screens call only this |
| shelf/service.py | the sync service. Noor's team owns it, we may not change it |
| shelf/search.py | finds links by title |
| shelf/disk.py | the storage of a device, with a battery that can die |
| docs/service.md | what the service promises, and what it does not |
| docs/complaints.md | letters from users |
| docs/decisions.md | what Ilse, who owns the product, has decided |
| data/titles.json | real titles that users have sent us, for the search |

Nothing here uses a real network. A request is a dict, a reply is a dict, and whoever runs
the program decides when each one arrives, or whether it arrives at all. Python 3.9 or newer,
standard library only.
''',
    "demo.py": r'''
"""A train ride. Change the steps and run the file to try an idea."""
from shelf.device import Device
from shelf.service import Service


def show(*devices):
    for device in devices:
        titles = [("read  " if x["read"] else "      ") + x["title"] for x in device.items()]
        print(f"  {device.name:7}", titles)


if __name__ == "__main__":
    service, phone, laptop = Service(), Device("phone"), Device("laptop")

    bread = phone.add("https://example.org/bread", "Bread")
    for device in (phone, laptop):
        device.receive(service.answer(device.request()))
    print("Both devices know one link.")
    show(phone, laptop)

    print("The phone asks for news. The answer is on its way when Henrik saves another link.")
    request = phone.request()
    reply = service.answer(request)
    phone.add("https://example.org/tunnels", "Tunnels")
    show(phone)
    phone.receive(reply)
    print("The answer arrives.")
    show(phone)

    print("Without a network, the phone gets a better title and the laptop a read mark.")
    phone.rename(bread, "Slow bread")
    laptop.mark(bread)
    for device in (phone, laptop, phone):
        device.receive(service.answer(device.request()))
    show(phone, laptop)
''',
    "docs/complaints.md": r'''
# Letters from users

**1. Henrik.** I saved six links on the phone. The laptop shows four of them, even days later. The
two that are missing are the last ones. I saved them while the list was refreshing.

**2. Aylin.** On the laptop I marked an article as read. On the phone I had corrected its title.
Now the title is the old one again. Sometimes it is the other way round.

**3. Henrik again.** I deleted a link on the laptop on Monday. On Wednesday my phone brought it
back. I deleted it again. On Friday it was back.

**4. Marie-Hélène, Strasbourg.** I search for "ecole" and find nothing. My list has four links
with "École" in the title. With the accent I find two of the four, and I cannot see any
difference between the titles.

**5. Tom, who tests the next version.** My battery died while I was saving links. Shelf said "saved" for all of them. After
charging, the last one was missing, and so was the first one that I saved afterwards.

**6. Aylin.** My niece played with the tablet and gave one of my links a new name. I do not
remember the old one. You must have it somewhere.
''',
    "docs/decisions.md": r'''
# Decisions about the list

Ilse, 3 March. These rules hold on every device, so that all devices reach the same list.

1. **Every change has a number.** It is one more than the highest number that the device has
   made or received so far. The first change of all has number 1. Clocks are never used, because
   the clock of Aylin's tablet says 2019. Adding a link is one change, with one number.
2. **The higher number wins.** If two numbers are equal, the device whose name comes later in the
   alphabet wins: `phone` beats `laptop`.
3. **Title and read mark are separate.** A new title never touches the read mark, and the other
   way round.
4. **Deletion beats a new title and a new read mark**, whatever the numbers say. A deleted link
   comes back only if somebody restores it.
5. **Between deleting and restoring** the higher number wins, as in rule 2.
6. **Nothing is thrown away.** A deleted link waits in the bin with everything that anybody
   changed. When it is restored, it shows the title that wins by rule 2, even if that title
   arrived while the link was in the bin.

I know that rule 2 is not always fair. Two people can rename a link at the same time, and one
of them loses. It is more important to me that both see the same title, and that the lost title
can be found again.
''',
    "docs/service.md": r'''
# The sync service

The service keeps a log of changes. Each change gets the next place in the log: 1, 2, 3 and so
on. It never looks into a change, except at its `id`.

**Request**, from a device:

    {"device": "phone", "after": 4, "changes": [{"id": ..., ...}, ...]}

`after` is the last place in the log that the device has received completely. `changes` are its
own changes that the service has not confirmed yet. A change is a dict of your design. It must
have an `id`, and it must survive being written as JSON.

**Reply:**

    {"device": "phone", "after": 4, "cursor": 7, "changes": [...], "all_seen": 3}

`changes` holds everything in the log after place 4 up to place 7, in order. That includes the
changes of the device itself, and this is how it learns that they arrived. `all_seen` is the
highest place that **every** device has received. A device is known as soon as it has sent one request.

**Promises**

- A change whose `id` is already in the log is not added again.
- If the same `id` comes with a different content, the service raises `Mixed` and the request has no effect.

**No promises**

- A request or a reply can be lost.
- A reply can arrive late, after newer replies.
- A reply can arrive twice.
''',
    "data/titles.json": r'''
{
  "note": "Titles as users saved them. Some were copied from web pages or PDF files, so the same word can be stored in different ways.",
  "titles": [
    "École de voile à Brest",
    "E\u0301cole buissonnie\u0300re",
    "Une vieille ECOLE",
    "Straßenbahn oder U-Bahn?",
    "STRASSENKUNST IN LYON",
    "The ﬁrst ﬂight of the season",
    "ＪＡＺＺ in Osaka",
    "がっこう の うた",
    "かっこう の うた",
    "Kaffee, Tee und Brot",
    "Bread, slow and simple to share",
    "Sharing bread on slow trains"
  ]
}
''',
    "logs/battery-day.log": r'''
# Tom's phone, a test version of 1.1, one morning. Each start reads the file, and each change adds one line to it.
08:14:02.310  change 88-phone  title "Slow bread"
08:14:02.322  disk   append, 97 of 97 characters written
08:14:02.325  screen "saved"
08:20:45.101  change 89-phone  title "Night trains to Vienna"
08:20:45.104  screen "saved"
08:20:45.119  disk   append, 41 of 109 characters written
08:20:45.119  power  lost
09:02:10.007  start  file has 41 good lines. Line 42 has no end and is ignored
09:02:31.450  change 89-phone  title "Ferry timetable"
09:02:31.466  disk   append, 102 of 102 characters written
09:02:31.470  screen "saved"
09:03:05.200  sync   no network
11:47:59.001  start  file has 41 good lines. Line 42 cannot be read and is ignored
11:48:20.777  sync   request after 120, no changes
''',
    "shelf/__init__.py": r'''
"""Shelf, a reading list that works on trains."""
''',
    "shelf/device.py": r'''
"""The reading list on one device."""
from shelf.search import matches


class Gone(Exception):
    """There is no such link on this device, or it was deleted."""


class Device:
    def __init__(self, name):
        self.name = name
        self.records = {}        # item id -> {"link", "title", "read"}
        self.outbox = []         # changes that the service should get
        self.cursor = 0          # last place in the log that we have received
        self.made = 0

    # What the screens call

    def add(self, link, title):
        """Save a link and return its id."""
        item = f"{self.name}-{self.made + 1}"
        self.records[item] = {"link": link, "title": title, "read": False}
        self._changed(item)
        return item

    def rename(self, item, title):
        self._record(item)["title"] = title
        self._changed(item)

    def mark(self, item, read=True):
        self._record(item)["read"] = read
        self._changed(item)

    def delete(self, item):
        self._record(item)
        del self.records[item]
        self._changed(item)

    def items(self):
        """All links, sorted by title and then by id."""
        found = [{"id": item, **record} for item, record in self.records.items()]
        return sorted(found, key=lambda x: (x["title"].casefold(), x["id"]))

    def search(self, wanted):
        return [x for x in self.items() if matches(x["title"], wanted)]

    # Talking to the service

    def waiting(self):
        """How many own changes the service has not confirmed yet."""
        return len(self.outbox)

    def request(self):
        """What to send to the service now."""
        return {"device": self.name, "after": self.cursor, "changes": self.outbox}

    def receive(self, reply):
        """Take in a reply of the service."""
        self.outbox = []
        for change in reply["changes"]:
            if change["record"] is None:
                self.records.pop(change["item"], None)
            else:
                self.records[change["item"]] = dict(change["record"])
        self.cursor = reply["cursor"]

    # Inside

    def _record(self, item):
        if item not in self.records:
            raise Gone(f"There is no link {item!r} on {self.name}")
        return self.records[item]

    def _changed(self, item):
        self.made += 1
        record = self.records.get(item)
        self.outbox.append({"id": f"{self.name}-{self.made}", "item": item, "record": dict(record) if record else None})
''',
    "shelf/disk.py": r'''
"""The storage of one device. It survives a restart, and the battery can die at any moment.

    disk.cut_after(2)          the third step from now fails
    disk.cut_after(2, 0.9)     the same, and 90 percent of an append are written before

Every append and every replace is one step.
"""


class PowerCut(Exception):
    pass


class Disk:
    def __init__(self):
        self.files = {}
        self.written = 0         # characters written so far. Writing wears the storage out
        self._left = None
        self._part = 0.5

    def cut_after(self, steps, part=0.5):
        self._left, self._part = steps, part

    def _alive(self):
        if self._left is None:
            return True
        self._left -= 1
        return self._left >= 0

    def read(self, name):
        """The whole text of a file, or an empty text if there is no such file."""
        return self.files.get(name, "")

    def append(self, name, text):
        """Add text at the end. If the battery dies, only the first part of it is there."""
        alive = self._alive()
        kept = text if alive else text[:int(len(text) * self._part)]
        self.files[name] = self.files.get(name, "") + kept
        self.written += len(kept)
        if not alive:
            raise PowerCut("the battery died")

    def replace(self, name, text):
        """Exchange the whole file. If the battery dies, the old text is still there."""
        if not self._alive():
            raise PowerCut("the battery died")
        self.files[name] = text
        self.written += len(text)
''',
    "shelf/search.py": r'''
"""Finding links by their title."""


def matches(title, wanted):
    """True if the title contains what the person typed."""
    return wanted.lower() in title.lower()
''',
    "shelf/service.py": r'''
"""The sync service, as a simulation. Noor's team owns this file. See docs/service.md."""
import json


class Mixed(Exception):
    """The same change id came with two different contents."""


def _copy(value):
    """What arrives on the other side is JSON, never the same Python object."""
    return json.loads(json.dumps(value))


class Service:
    def __init__(self):
        self._log = []
        self._by_id = {}
        self._seen = {}

    def answer(self, request):
        """Take in the changes of one device and return everything it does not have yet."""
        request = _copy(request)
        for change in request["changes"]:
            known = self._by_id.get(change["id"])
            if known is not None and known != change:
                raise Mixed(f"change {change['id']} is already in the log with another content")
        for change in request["changes"]:
            if change["id"] not in self._by_id:
                self._by_id[change["id"]] = change
                self._log.append(change)
        device, after = request["device"], request["after"]
        self._seen[device] = max(after, self._seen.get(device, 0))
        return _copy({"device": device, "after": after, "cursor": len(self._log),
                      "changes": self._log[after:], "all_seen": min(self._seen.values())})
''',
    "tests/test_device.py": r'''
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shelf.device import Device
from shelf.service import Service


class DeviceTest(unittest.TestCase):
    def test_a_link_travels_to_the_other_device(self):
        service, phone, laptop = Service(), Device("phone"), Device("laptop")
        item = phone.add("https://example.org/a", "Apples")
        phone.receive(service.answer(phone.request()))
        laptop.receive(service.answer(laptop.request()))
        self.assertEqual(laptop.items(), [{"id": item, "link": "https://example.org/a", "title": "Apples", "read": False}])

    def test_the_list_is_sorted_by_title(self):
        phone = Device("phone")
        for title in ("pears", "Apples", "figs"):
            phone.add("https://example.org/" + title, title)
        self.assertEqual([x["title"] for x in phone.items()], ["Apples", "figs", "pears"])


if __name__ == "__main__":
    unittest.main()
''',
}

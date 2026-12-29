"""C04 maintenance: the repository the learner opens. Registers nothing."""

FILES = {
    "README.md": r'''
# café, the intake desk

Visitors bring broken things on Saturdays. The desk takes them in, calls the next one for each
repairer, prints labels, and counts for the town at the end of the month.

    python3 -m cafe.cli --data desk.json add "desk lamp" --kind lamp --visitor "Ana Lindt" --phone "+49 30 5550 101"
    python3 -m cafe.cli --data desk.json next Tomas
    python3 -m cafe.cli --data desk.json pause R-001 --until 2026-10-17 --because "new switch"
    python3 -m cafe.cli --data desk.json finish R-001 repaired
    python3 -m cafe.cli --data desk.json report 2026-10

Other commands: `list`, `show ID`, `label ID`, `find TEXT`, `version`. With `--today 2026-10-03` the
desk types in on Sunday what was written on paper on Saturday.

`try.py` runs a few commands on a copy of `data/items.json`, a file from our own desk with changed
names. Change the commands in it as you like.

| Folder | What it holds |
|---|---|
| `cafe/` | the program |
| `vendor/` | code of other people, see `VENDORED.md` |
| `incoming/` | a new version of it that nobody has taken over yet |
| `releases/` | every release as one file, made by `tools/release.py` |
| `issues/` | wishes and faults, one file for each |
| `review/` | a change that somebody else has sent in |
| `logs/`, `data/` | from a real Saturday |

Read `CONTRIBUTING.md` before you change something.
''',
    "CHANGELOG.md": r'''
# Changelog

## 2.3.0 (2026-09-12)

- New: every item has `extra` for data that an older release does not know (issue 24).
- Changed: a file with an unknown field is refused. Until now the field was lost.

## 2.2.1 (2026-06-20)

- Fixed: the label printer cut long labels in half. A label has exactly four lines now (issue 29).

## 2.2.0 (2026-05-09)

- New: `pause` for items that wait for a part. They come back on the day that is given.
- New: `--today` for typing in on Sunday what was written on paper.

## 2.1.0 (2026-02-14)

- New: the report for the town.

## 2.0.0 (2025-11-08)

- New file format 3. Release 1 cannot read it.
''',
    "CONTRIBUTING.md": r'''
# How we work on this

Three people have looked after this program before you, each for about a year. These rules are what
kept it alive.

1. One change, one purpose. Files that have nothing to do with it stay as they are, also if you
   would have written them differently.
2. A repair comes with a test that fails without it. New tests go into new files. The tests that
   are there stay as they are, they say what people rely on.
3. The screen by the door and the report for the town are read by other programs. Their text
   changes only if an issue asks for it.
4. If two wishes contradict each other, what we have now stays the default. The new behaviour gets
   an option. Write down who asked, who objected, and what was decided.
5. The release before the current one must be able to open our file. The library runs it.
6. Code in `vendor/` is never edited, only replaced as a whole. `vendor/VENDORED.md` says what is there.
7. Released files in `releases/` are never changed.
''',
    "docs/format.md": r'''
# The data file

One JSON file, written in one step. The previous one stays next to it as `.bak`.

    {"format": 3, "items": [{"id": "R-001", "what": "...", ...}]}

The fields are in `cafe/model.py`. A release refuses a file with a format number that it does not
know, and a file with a field that it does not know. We prefer a refusal to a loss: up to 2.2 an
unknown field disappeared at the next save (issue 24).

Since 2.3.0 every item has `extra`, a dict that starts empty. A release leaves entries that it
does not know in there exactly as they are. It exists so that a new release can store more without
locking out the one before.
''',
    "try.py": r'''
"""Runs a few commands on a copy of data/items.json. Change the list as you like."""
import os
import shlex
import shutil
import sys
import tempfile

from cafe.cli import run

COMMANDS = """
--today 2026-10-03 list
--today 2026-10-03 show R-009
--today 2026-10-03 next Mei
--today 2026-10-03 report 2026-09
"""

with tempfile.TemporaryDirectory() as folder:
    path = os.path.join(folder, "items.json")
    shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "items.json"), path)
    for line in COMMANDS.strip().splitlines():
        print(f"$ {line}")
        run(["--data", path] + shlex.split(line), sys.stdout)
        print()
''',
    "cafe/__init__.py": r'''
"""The intake desk of a repair café."""
VERSION = "2.3.0"
''',
    "cafe/cli.py": r'''
"""The commands of the desk. README.md has examples.

run(argv, out) is the way in for everything: the terminal, the tests and the tools.
"""
import argparse
import datetime
import sys

from cafe import VERSION, dates, intake, labels, listing, reports, schedule, search, storage
from cafe.errors import CafeError


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise CafeError(message)


def parser():
    top = Parser(prog="cafe", add_help=False)
    top.add_argument("--data", default="desk.json")
    top.add_argument("--today", default=datetime.date.today().isoformat())
    commands = top.add_subparsers(dest="command", required=True, parser_class=Parser)

    add = commands.add_parser("add")
    add.add_argument("what")
    add.add_argument("--kind", required=True)
    add.add_argument("--visitor", required=True)
    add.add_argument("--phone", default="")
    add.add_argument("--note", default="")

    commands.add_parser("next").add_argument("repairer")

    pause = commands.add_parser("pause")
    pause.add_argument("id")
    pause.add_argument("--until", required=True)
    pause.add_argument("--because", default="waits for a part")

    finish = commands.add_parser("finish")
    finish.add_argument("id")
    finish.add_argument("result")

    commands.add_parser("label").add_argument("id")
    commands.add_parser("show").add_argument("id")
    commands.add_parser("find").add_argument("text")
    commands.add_parser("list")
    commands.add_parser("report").add_argument("month")
    commands.add_parser("version")
    return top


def show(item):
    lines = [f"{item.id}  {item.what} ({item.kind})", f"visitor: {item.visitor}, {item.phone or 'no phone'}", f"state: {item.state}"]
    if item.until:
        lines.append(f"until: {item.until}")
    return "\n".join(lines + [f"  {line}" for line in item.history]) + "\n"


def run(argv, out):
    """Carry out one command, write the answer to out, and return 0, or 2 if something was refused."""
    try:
        args = parser().parse_args(argv)
        out.write(carry_out(args))
        return 0
    except CafeError as error:
        out.write(f"cannot: {error}\n")
        return 2


def carry_out(args):
    if args.command == "version":
        return VERSION + "\n"
    today = dates.check(args.today)
    items = storage.load(args.data)
    if args.command == "list":
        return listing.listing(items)
    if args.command == "report":
        return reports.month_report(items, dates.check_month(args.month))
    if args.command == "find":
        found = search.find(items, args.text)
        return "".join(f"{item.id}  {item.what}, {item.state}\n" for item in found) or "nothing found\n"
    if args.command == "label":
        return labels.label(intake.get(items, args.id))
    if args.command == "show":
        return show(intake.get(items, args.id))

    # The commands from here on change something.
    if args.command == "add":
        item = intake.add(items, today, args.what, args.kind, args.visitor, args.phone, args.note)
        answer = f"{item.id} taken in\n"
    elif args.command == "next":
        item = schedule.next_for(items, args.repairer, today)
        if item is None:
            return f"nothing for {args.repairer} right now\n"
        intake.call(item, today, args.repairer)
        answer = f"{item.id}  {item.what}, {labels.short_name(item.visitor)}\n"
    elif args.command == "pause":
        item = intake.get(items, args.id)
        intake.pause(item, today, dates.check(args.until), args.because)
        answer = f"{item.id} waits until {item.until}\n"
    else:
        item = intake.get(items, args.id)
        intake.finish(item, today, args.result)
        answer = f"{item.id} finished: {item.result}\n"
    storage.save(args.data, items)
    return answer


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], sys.stdout))
''',
    "cafe/config.py": r'''
"""What is particular about our café."""

SKILLS = {
    "Tomas": ("lamp", "kitchen", "radio"),
    "Mei": ("clothes", "toy"),
    "Jonas": ("bike", "aid", "toy"),
}
KINDS = ("aid", "bike", "clothes", "kitchen", "lamp", "radio", "toy")
RESULTS = ("repaired", "advice", "given up")

LABEL_WIDTH = 24        # characters on one line of the label roll
LABEL_LINES = 4         # the printer cuts after the fourth line
''',
    "cafe/dates.py": r'''
"""Dates are written year-month-day everywhere: on screen, in the file and on the label."""
import datetime
import re

from cafe.errors import CafeError


def check(text):
    """Return the date, or refuse a day that does not exist."""
    match = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text.strip())
    try:
        datetime.date(*map(int, match.groups()))
    except (AttributeError, ValueError):
        raise CafeError(f"{text!r} is not a date, please write it like 2026-10-31") from None
    return text.strip()


def check_month(text):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", text):
        raise CafeError(f"{text!r} is not a month, please write it like 2026-10")
    return text


def month(date):
    return date[:7]
''',
    "cafe/errors.py": r'''
class CafeError(Exception):
    """Something the person at the desk can put right. The text is shown as it is."""
''',
    "cafe/intake.py": r'''
"""What happens to an item between the door and the way home."""
from cafe import config
from cafe.errors import CafeError
from cafe.model import Item


def get(items, item_id):
    for item in items:
        if item.id == item_id:
            return item
    raise CafeError(f"there is no item {item_id}")


def add(items, today, what, kind, visitor, phone, note=""):
    if kind not in config.KINDS:
        raise CafeError(f"we do not know the kind {kind!r}, only {', '.join(config.KINDS)}")
    if not what.strip() or not visitor.strip():
        raise CafeError("an item needs a name, and so does the visitor")
    number = max((int(item.id[2:]) for item in items), default=0) + 1
    item = Item(f"R-{number:03}", what.strip(), kind, visitor.strip(), phone.strip(), today, note)
    item.history.append(f"{today} taken in from {item.visitor}")
    items.append(item)
    return item


def call(item, today, repairer):
    item.state, item.repairer, item.until = "called", repairer, ""
    item.history.append(f"{today} called by {repairer}")


def pause(item, today, until, because):
    if item.state != "called":
        raise CafeError(f"{item.id} is not with a repairer, it is {item.state}")
    item.state, item.until = "paused", until
    item.history.append(f"{today} paused until {until}: {because}")


def finish(item, today, result):
    if result not in config.RESULTS:
        raise CafeError(f"the result is one of {', '.join(config.RESULTS)}")
    item.state, item.finished, item.result, item.until = "finished", today, result, ""
    item.history.append(f"{today} finished: {result}")
''',
    "cafe/labels.py": r'''
"""The paper label that is tied to an item."""
from cafe import config


def short_name(visitor):
    """Only as much of the name as we need to call somebody: "Ana Lindt" becomes "Ana L."."""
    first, *rest = visitor.split()
    return f"{first} {rest[-1][0]}." if rest else first


def label(item):
    """Exactly four lines, none of them wider than the roll."""
    lines = [f"{item.id}  {item.arrived}", item.what, short_name(item.visitor), item.kind]
    assert len(lines) == config.LABEL_LINES
    return "\n".join(line[:config.LABEL_WIDTH].rstrip() for line in lines) + "\n"
''',
    "cafe/listing.py": r'''
"""The list on the screen next to the door."""
from cafe.schedule import in_order
from vendor import tabular


def listing(items):
    rows = [(item.id, item.arrived, item.state, item.what, item.repairer or None, item.note) for item in in_order(items)]
    return tabular.table(rows, ["id", "arrived", "state", "what", "with", "note"])
''',
    "cafe/model.py": r'''
"""One item that somebody has brought to us."""
from dataclasses import asdict, dataclass, field, fields

from cafe.errors import CafeError


@dataclass
class Item:
    id: str
    what: str
    kind: str
    visitor: str
    phone: str
    arrived: str
    note: str = ""
    state: str = "waiting"          # waiting, called, paused, finished
    repairer: str = ""
    until: str = ""                 # for a paused item: the day on which its part is here
    finished: str = ""
    result: str = ""
    history: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)       # see docs/format.md

    def to_dict(self):
        return asdict(self)


def from_dict(data):
    unknown = set(data) - {f.name for f in fields(Item)}
    if unknown:
        raise CafeError(f"this file comes from a newer release, it has the field {sorted(unknown)[0]!r}")
    return Item(**data)
''',
    "cafe/reports.py": r'''
"""The numbers for the town, once a month."""
from cafe import config
from cafe.dates import month
from vendor import tabular


def month_report(items, wanted):
    """Items by kind: how many came in this month, and how the ones that were finished in it ended."""
    rows = []
    for kind in config.KINDS:
        came = sum(item.kind == kind and month(item.arrived) == wanted for item in items)
        ends = [sum(item.kind == kind and item.result == result and month(item.finished) == wanted for item in items)
                for result in config.RESULTS]
        if came or any(ends):
            rows.append([kind, came, *ends])
    text = f"Repair café, {wanted}\n\n" + tabular.table(rows, ["kind", "came", *config.RESULTS], align="lrrrr")
    done, repaired = sum(sum(row[2:]) for row in rows), sum(row[2] for row in rows)
    share = f"{100 * repaired // done} percent" if done else "nothing finished"
    return text + f"\nrepaired: {share}\n"
''',
    "cafe/schedule.py": r'''
"""Who is next?"""
from cafe import config
from cafe.errors import CafeError


def ready(item, today):
    return item.state == "waiting" or (item.state == "paused" and item.until <= today)


def in_order(items):
    """Whoever came first is first."""
    return sorted(items, key=lambda item: (item.arrived, item.id))


def next_for(items, repairer, today):
    """The next item that this person can repair, or None."""
    if repairer not in config.SKILLS:
        raise CafeError(f"we do not know {repairer!r}, only {', '.join(config.SKILLS)}")
    for item in in_order(items):
        if item.kind in config.SKILLS[repairer] and ready(item, today):
            return item
    return None
''',
    "cafe/search.py": r'''
"""Finds an item when the visitor has lost the label."""


def find(items, text):
    """All items with this text in their name, their note or the name of the visitor."""
    return [item for item in items if text in item.what or text in item.note or text in item.visitor]
''',
    "cafe/storage.py": r'''
"""Reads and writes the data file, see docs/format.md."""
import json
import os

from cafe.errors import CafeError
from cafe.model import from_dict

FORMAT = 3


def load(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if data.get("format") != FORMAT:
        raise CafeError(f"this file has format {data.get('format')}, this release reads format {FORMAT}")
    return [from_dict(entry) for entry in data["items"]]


def save(path, items):
    """Write a new file and exchange it in one step. The one before it is kept as .bak."""
    text = json.dumps({"format": FORMAT, "items": [item.to_dict() for item in items]}, ensure_ascii=False, indent=1)
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write(text + "\n")
    if os.path.exists(path):
        os.replace(path, path + ".bak")
    os.replace(path + ".new", path)
''',
    "data/items.json": r'''
{
 "format": 3,
 "items": [
  {
   "id": "R-001",
   "what": "toaster",
   "kind": "kitchen",
   "visitor": "Ben Okafor",
   "phone": "+49 30 5550 112",
   "arrived": "2026-09-05",
   "note": "smells burnt",
   "state": "finished",
   "repairer": "Tomas",
   "until": "",
   "finished": "2026-09-05",
   "result": "repaired",
   "history": [
    "2026-09-05 taken in from Ben Okafor",
    "2026-09-05 called by Tomas",
    "2026-09-05 finished: repaired"
   ],
   "extra": {}
  },
  {
   "id": "R-002",
   "what": "bicycle, back wheel",
   "kind": "bike",
   "visitor": "Lena Voss",
   "phone": "+49 30 5550 118",
   "arrived": "2026-09-05",
   "note": "",
   "state": "finished",
   "repairer": "Jonas",
   "until": "",
   "finished": "2026-09-05",
   "result": "repaired",
   "history": [
    "2026-09-05 taken in from Lena Voss",
    "2026-09-05 called by Jonas",
    "2026-09-05 finished: repaired"
   ],
   "extra": {}
  },
  {
   "id": "R-003",
   "what": "teddy bear",
   "kind": "toy",
   "visitor": "Ana Lindt",
   "phone": "+49 30 5550 101",
   "arrived": "2026-09-05",
   "note": "left ear\nand one eye",
   "state": "finished",
   "repairer": "Mei",
   "until": "",
   "finished": "2026-9-5",
   "result": "repaired",
   "history": [
    "2026-09-05 taken in from Ana Lindt",
    "2026-09-05 called by Mei",
    "2026-9-5 finished: repaired"
   ],
   "extra": {}
  },
  {
   "id": "R-004",
   "what": "winter coat",
   "kind": "clothes",
   "visitor": "Marek Dvorak",
   "phone": "+49 30 5550 127",
   "arrived": "2026-09-05",
   "note": "zip",
   "state": "finished",
   "repairer": "Mei",
   "until": "",
   "finished": "2026-09-05",
   "result": "advice",
   "history": [
    "2026-09-05 taken in from Marek Dvorak",
    "2026-09-05 called by Mei",
    "2026-09-05 finished: advice"
   ],
   "extra": {}
  },
  {
   "id": "R-005",
   "what": "kitchen radio",
   "kind": "radio",
   "visitor": "Sofia Brandt",
   "phone": "+49 30 5550 133",
   "arrived": "2026-09-05",
   "note": "",
   "state": "finished",
   "repairer": "Tomas",
   "until": "",
   "finished": "2026-9-5",
   "result": "given up",
   "history": [
    "2026-09-05 taken in from Sofia Brandt",
    "2026-09-05 called by Tomas",
    "2026-9-5 finished: given up"
   ],
   "extra": {}
  },
  {
   "id": "R-006",
   "what": "walking frame",
   "kind": "aid",
   "visitor": "Ana Lindt",
   "phone": "+49 30 5550 164",
   "arrived": "2026-09-05",
   "note": "brake",
   "state": "finished",
   "repairer": "Jonas",
   "until": "",
   "finished": "2026-09-05",
   "result": "repaired",
   "history": [
    "2026-09-05 taken in from Ana Lindt",
    "2026-09-05 called by Jonas",
    "2026-09-05 finished: repaired"
   ],
   "extra": {}
  },
  {
   "id": "R-007",
   "what": "coffee grinder",
   "kind": "kitchen",
   "visitor": "Yusuf Demir",
   "phone": "+49 30 5550 141",
   "arrived": "2026-09-19",
   "note": "",
   "state": "finished",
   "repairer": "Tomas",
   "until": "",
   "finished": "2026-09-19",
   "result": "repaired",
   "history": [
    "2026-09-19 taken in from Yusuf Demir",
    "2026-09-19 called by Tomas",
    "2026-09-19 finished: repaired"
   ],
   "extra": {}
  },
  {
   "id": "R-008",
   "what": "raincoat",
   "kind": "clothes",
   "visitor": "Lena Voss",
   "phone": "+49 30 5550 118",
   "arrived": "2026-09-19",
   "note": "a hole in the sleeve",
   "state": "finished",
   "repairer": "Mei",
   "until": "",
   "finished": "2026-09-19",
   "result": "repaired",
   "history": [
    "2026-09-19 taken in from Lena Voss",
    "2026-09-19 called by Mei",
    "2026-09-19 finished: repaired"
   ],
   "extra": {}
  },
  {
   "id": "R-009",
   "what": "reading lamp",
   "kind": "lamp",
   "visitor": "Ana Lindt",
   "phone": "+49 30 5550 101",
   "arrived": "2026-09-19",
   "note": "switch, call +49 30 5550 101 before 9",
   "state": "paused",
   "repairer": "Tomas",
   "until": "2026-9-28",
   "finished": "",
   "result": "",
   "history": [
    "2026-09-19 taken in from Ana Lindt",
    "2026-09-19 called by Tomas",
    "2026-09-19 paused until 2026-9-28: new switch, Ana Lindt brings it"
   ],
   "extra": {}
  },
  {
   "id": "R-010",
   "what": "wooden train",
   "kind": "toy",
   "visitor": "Ben Okafor",
   "phone": "+49 30 5550 112",
   "arrived": "2026-09-19",
   "note": "",
   "state": "finished",
   "repairer": "Mei",
   "until": "",
   "finished": "2026-09-19",
   "result": "repaired",
   "history": [
    "2026-09-19 taken in from Ben Okafor",
    "2026-09-19 called by Mei",
    "2026-09-19 finished: repaired"
   ],
   "extra": {}
  },
  {
   "id": "R-011",
   "what": "bicycle, brakes",
   "kind": "bike",
   "visitor": "Greta Holm",
   "phone": "+49 30 5550 150",
   "arrived": "2026-09-19",
   "note": "",
   "state": "paused",
   "repairer": "Jonas",
   "until": "2026-10-17",
   "finished": "",
   "result": "",
   "history": [
    "2026-09-19 taken in from Greta Holm",
    "2026-09-19 called by Jonas",
    "2026-09-19 paused until 2026-10-17: brake pads"
   ],
   "extra": {}
  },
  {
   "id": "R-012",
   "what": "record player",
   "kind": "radio",
   "visitor": "Marek Dvorak",
   "phone": "+49 30 5550 127",
   "arrived": "2026-09-19",
   "note": "runs too fast",
   "state": "finished",
   "repairer": "Tomas",
   "until": "",
   "finished": "2026-09-19",
   "result": "advice",
   "history": [
    "2026-09-19 taken in from Marek Dvorak",
    "2026-09-19 called by Tomas",
    "2026-09-19 finished: advice"
   ],
   "extra": {}
  },
  {
   "id": "R-013",
   "what": "sewing machine",
   "kind": "kitchen",
   "visitor": "Sofia Brandt",
   "phone": "+49 30 5550 133",
   "arrived": "2026-09-19",
   "note": "needle hits the plate",
   "state": "finished",
   "repairer": "Tomas",
   "until": "",
   "finished": "2026-09-19",
   "result": "given up",
   "history": [
    "2026-09-19 taken in from Sofia Brandt",
    "2026-09-19 called by Tomas",
    "2026-09-19 finished: given up"
   ],
   "extra": {}
  },
  {
   "id": "R-014",
   "what": "hand mixer",
   "kind": "kitchen",
   "visitor": "Greta Holm",
   "phone": "+49 30 5550 150",
   "arrived": "2026-09-19",
   "note": "",
   "state": "paused",
   "repairer": "Tomas",
   "until": "2026-10-10",
   "finished": "",
   "result": "",
   "history": [
    "2026-09-19 taken in from Greta Holm",
    "2026-09-19 called by Tomas",
    "2026-09-19 paused until 2026-10-10: new cable"
   ],
   "extra": {}
  },
  {
   "id": "R-015",
   "what": "lamp with a clip",
   "kind": "lamp",
   "visitor": "Yusuf Demir",
   "phone": "+49 30 5550 141",
   "arrived": "2026-10-03",
   "note": "",
   "state": "finished",
   "repairer": "Tomas",
   "until": "",
   "finished": "2026-10-03",
   "result": "repaired",
   "history": [
    "2026-10-03 taken in from Yusuf Demir",
    "2026-10-03 called by Tomas",
    "2026-10-03 finished: repaired"
   ],
   "extra": {}
  },
  {
   "id": "R-016",
   "what": "toaster, slow",
   "kind": "kitchen",
   "visitor": "Paula Reis",
   "phone": "+49 30 5550 172",
   "arrived": "2026-10-03",
   "note": "browns only\non one side",
   "state": "finished",
   "repairer": "Tomas",
   "until": "",
   "finished": "2026-10-03",
   "result": "advice",
   "history": [
    "2026-10-03 taken in from Paula Reis",
    "2026-10-03 called by Tomas",
    "2026-10-03 finished: advice"
   ],
   "extra": {}
  },
  {
   "id": "R-017",
   "what": "school bag",
   "kind": "clothes",
   "visitor": "Lena Voss",
   "phone": "+49 30 5550 118",
   "arrived": "2026-10-03",
   "note": "",
   "state": "waiting",
   "repairer": "",
   "until": "",
   "finished": "",
   "result": "",
   "history": [
    "2026-10-03 taken in from Lena Voss"
   ],
   "extra": {}
  },
  {
   "id": "R-018",
   "what": "doll's pram",
   "kind": "toy",
   "visitor": "Marek Dvorak",
   "phone": "+49 30 5550 127",
   "arrived": "2026-10-03",
   "note": "wheel",
   "state": "waiting",
   "repairer": "",
   "until": "",
   "finished": "",
   "result": "",
   "history": [
    "2026-10-03 taken in from Marek Dvorak"
   ],
   "extra": {}
  },
  {
   "id": "R-019",
   "what": "desk lamp",
   "kind": "lamp",
   "visitor": "Greta Holm",
   "phone": "+49 30 5550 150",
   "arrived": "2026-10-03",
   "note": "",
   "state": "waiting",
   "repairer": "",
   "until": "",
   "finished": "",
   "result": "",
   "history": [
    "2026-10-03 taken in from Greta Holm"
   ],
   "extra": {}
  }
 ]
}
''',
    "incoming/tabular-2.0/CHANGES.md": r'''
# tabular 2.0

- `table(rows, headers, align, missing)` is gone. Use `render(columns, rows, missing=, gap=)` with a list of `Column(title, align)`.
- `align` is a word for each column, `"left"` or `"right"`.
- New option `gap`. Columns are now separated by `" | "`.
- `None` is shown as `"-"`.
- The text no longer ends with a line break.
- A table without rows is an empty text.
- A line break in a cell raises `CellError`. Version 1.4 replaced it silently.
- A row with too few or too many cells raises `CellError`.
''',
    "incoming/tabular-2.0/tabular.py": r'''
"""tabular 2.0: plain text tables."""
__version__ = "2.0"


class CellError(ValueError):
    """A cell that would break the table."""


class Column:
    def __init__(self, title, align="left"):
        if align not in ("left", "right"):
            raise ValueError(f"align is 'left' or 'right', not {align!r}")
        self.title = title
        self.align = align


def render(columns, rows, *, missing="-", gap=" | "):
    """Return a table with a header, a rule and one line per row, without a line break at the end.

    A table without rows is an empty text. None is shown as `missing`.
    """
    rows = [list(row) for row in rows]
    if not rows:
        return ""
    body = []
    for row in rows:
        if len(row) != len(columns):
            raise CellError(f"a row has {len(row)} cells, the table has {len(columns)} columns")
        cells = [missing if value is None else str(value) for value in row]
        for text in cells:
            if "\n" in text:
                raise CellError(f"a cell cannot hold a line break: {text!r}")
        body.append(cells)
    titles = [column.title for column in columns]
    widths = [max(len(line[n]) for line in [titles] + body) for n in range(len(columns))]

    def line(cells):
        parts = [text.rjust(w) if column.align == "right" else text.ljust(w) for text, w, column in zip(cells, widths, columns)]
        return gap.join(parts).rstrip()

    return "\n".join([line(titles), gap.join("-" * w for w in widths)] + [line(cells) for cells in body])
''',
    "issues/024-lost-field.md": r'''
# 24: The library lost the shelf numbers

state: closed in 2.3.0
from: Pia, town library

We share your file and had added a field with the shelf number by hand. After your next Saturday all
the numbers were gone.

> Nadja: That was us. The program dropped what it did not know. From 2.3.0 on it refuses such a file,
> and there is `extra` for things that not everybody knows.
''',
    "issues/029-label-cut.md": r'''
# 29: Labels are cut in half

state: closed in 2.2.1
from: Mara, front desk

I added the phone number to the label myself, and now the printer cuts in the middle of it.

> Nadja: The roll is 24 characters wide and the printer cuts after four lines, always. Nothing more
> fits on it. And no phone numbers on something that hangs on a shelf, please.
''',
    "issues/033-needed-by.md": r'''
# 33: Some things are needed on a certain day

state: open
from: Mara, front desk

Yesterday somebody came with the brake of a walking frame. They have a hospital appointment on
Thursday, and there were eleven toasters before them. We need a date "needed by" for an item, and
whatever is needed within the next seven days has to be called first. Always, for everybody. I do
not want to explain it to each repairer.
''',
    "issues/035-nobody-overtakes.md": r'''
# 35: Nobody overtakes

state: open
from: Tomas, repairer

I hear that some people are going to be called first. Please don't. Two years ago we tried it, and
people stood at my table and argued who was more urgent. They sit in the room and see who came
before them. When I type `next Tomas`, I want the one who came first. As it is today.
''',
    "issues/036-library-stays.md": r'''
# 36: We stay on 2.3.0 until January

state: open
from: Pia, town library

Our computer is looked after by the town, and the next change there is in January. We open the same
file as you every Monday, sometimes we take in an item, and on Saturday you go on with it. Please do
not send us a file that 2.3.0 refuses. And if you store something new, it should still be there
after our Monday.
''',
    "issues/038-find-capitals.md": r'''
# 38: find does not find

state: open
from: Mara, front desk

`find Lamp` finds nothing, `find lamp` finds three. Nobody types capitals at the desk in the same way
twice. Ivo has sent a patch, see review/.
''',
    "issues/040-tabular-2.md": r'''
# 40: Take over tabular 2.0

state: open
from: Nadja, maintainer until September

tabular 1.4 gets no more repairs. Version 2.0 is in incoming/, I have not looked at it closely. The
call is different, and there may be more. The town reads our report with a program of its own, so it
must not change by a single character. The same goes for the list on the screen.
''',
    "issues/041-part-is-here.md": r'''
# 41: The part is here and nobody is called

state: open
from: Tomas, repairer

On 3 October I asked for the next item three times. The switch for the reading lamp R-009 had come on
28 September, and we never got to it. I found the lamp on the shelf on my own in the end.

And something else, maybe it is the same thing: when Mara typed in the afternoon of 3 October on
Sunday, the mixer R-014 was called. Its part comes on the 10th.

> Mara: I have attached the log. I typed everything as I always do.
''',
    "logs/desk-2026-10-03.log": r'''
09:58 --today 2026-10-03 add "lamp with a clip" --kind lamp --visitor "Yusuf Demir" --phone "+49 30 5550 141"
      R-015 taken in
10:02 --today 2026-10-03 add "toaster, slow" --kind kitchen --visitor "Paula Reis" --phone "+49 30 5550 172" --note "browns only
on one side"
      R-016 taken in
10:04 --today 2026-10-03 add "school bag" --kind clothes --visitor "Lena Voss" --phone "+49 30 5550 118"
      R-017 taken in
10:09 --today 2026-10-03 next Tomas
      R-015  lamp with a clip, Yusuf D.
10:15 --today 2026-10-03 finish R-015 repaired
      R-015 finished: repaired
10:21 --today 2026-10-03 add "doll's pram" --kind toy --visitor "Marek Dvorak" --phone "+49 30 5550 127" --note wheel
      R-018 taken in
10:30 --today 2026-10-03 next Tomas
      R-016  toaster, slow, Paula R.
10:34 --today 2026-10-03 finish R-016 advice
      R-016 finished: advice
10:41 --today 2026-10-03 next Tomas
      nothing for Tomas right now
10:52 --today 2026-10-03 add "desk lamp" --kind lamp --visitor "Greta Holm" --phone "+49 30 5550 150"
      R-019 taken in
11:05 --today 2026-10-03 find Lamp
      nothing found
---- typed in on Sunday, from paper ----
16:10 --today 2026-10-3 next Tomas
      R-014  hand mixer, Greta H.
16:11 --today 2026-10-3 next Tomas
      R-019  desk lamp, Greta H.
''',
    "releases/cafe-2.3.0.json": r'''
{
"version": "2.3.0",
"files": {
"cafe/__init__.py": [
"\"\"\"The intake desk of a repair café.\"\"\"",
"VERSION = \"2.3.0\"",
""
],
"cafe/cli.py": [
"\"\"\"The commands of the desk. README.md has examples.",
"",
"run(argv, out) is the way in for everything: the terminal, the tests and the tools.",
"\"\"\"",
"import argparse",
"import datetime",
"import sys",
"",
"from cafe import VERSION, dates, intake, labels, listing, reports, schedule, search, storage",
"from cafe.errors import CafeError",
"",
"",
"class Parser(argparse.ArgumentParser):",
"    def error(self, message):",
"        raise CafeError(message)",
"",
"",
"def parser():",
"    top = Parser(prog=\"cafe\", add_help=False)",
"    top.add_argument(\"--data\", default=\"desk.json\")",
"    top.add_argument(\"--today\", default=datetime.date.today().isoformat())",
"    commands = top.add_subparsers(dest=\"command\", required=True, parser_class=Parser)",
"",
"    add = commands.add_parser(\"add\")",
"    add.add_argument(\"what\")",
"    add.add_argument(\"--kind\", required=True)",
"    add.add_argument(\"--visitor\", required=True)",
"    add.add_argument(\"--phone\", default=\"\")",
"    add.add_argument(\"--note\", default=\"\")",
"",
"    commands.add_parser(\"next\").add_argument(\"repairer\")",
"",
"    pause = commands.add_parser(\"pause\")",
"    pause.add_argument(\"id\")",
"    pause.add_argument(\"--until\", required=True)",
"    pause.add_argument(\"--because\", default=\"waits for a part\")",
"",
"    finish = commands.add_parser(\"finish\")",
"    finish.add_argument(\"id\")",
"    finish.add_argument(\"result\")",
"",
"    commands.add_parser(\"label\").add_argument(\"id\")",
"    commands.add_parser(\"show\").add_argument(\"id\")",
"    commands.add_parser(\"find\").add_argument(\"text\")",
"    commands.add_parser(\"list\")",
"    commands.add_parser(\"report\").add_argument(\"month\")",
"    commands.add_parser(\"version\")",
"    return top",
"",
"",
"def show(item):",
"    lines = [f\"{item.id}  {item.what} ({item.kind})\", f\"visitor: {item.visitor}, {item.phone or 'no phone'}\", f\"state: {item.state}\"]",
"    if item.until:",
"        lines.append(f\"until: {item.until}\")",
"    return \"\\n\".join(lines + [f\"  {line}\" for line in item.history]) + \"\\n\"",
"",
"",
"def run(argv, out):",
"    \"\"\"Carry out one command, write the answer to out, and return 0, or 2 if something was refused.\"\"\"",
"    try:",
"        args = parser().parse_args(argv)",
"        out.write(carry_out(args))",
"        return 0",
"    except CafeError as error:",
"        out.write(f\"cannot: {error}\\n\")",
"        return 2",
"",
"",
"def carry_out(args):",
"    if args.command == \"version\":",
"        return VERSION + \"\\n\"",
"    today = dates.check(args.today)",
"    items = storage.load(args.data)",
"    if args.command == \"list\":",
"        return listing.listing(items)",
"    if args.command == \"report\":",
"        return reports.month_report(items, dates.check_month(args.month))",
"    if args.command == \"find\":",
"        found = search.find(items, args.text)",
"        return \"\".join(f\"{item.id}  {item.what}, {item.state}\\n\" for item in found) or \"nothing found\\n\"",
"    if args.command == \"label\":",
"        return labels.label(intake.get(items, args.id))",
"    if args.command == \"show\":",
"        return show(intake.get(items, args.id))",
"",
"    # The commands from here on change something.",
"    if args.command == \"add\":",
"        item = intake.add(items, today, args.what, args.kind, args.visitor, args.phone, args.note)",
"        answer = f\"{item.id} taken in\\n\"",
"    elif args.command == \"next\":",
"        item = schedule.next_for(items, args.repairer, today)",
"        if item is None:",
"            return f\"nothing for {args.repairer} right now\\n\"",
"        intake.call(item, today, args.repairer)",
"        answer = f\"{item.id}  {item.what}, {labels.short_name(item.visitor)}\\n\"",
"    elif args.command == \"pause\":",
"        item = intake.get(items, args.id)",
"        intake.pause(item, today, dates.check(args.until), args.because)",
"        answer = f\"{item.id} waits until {item.until}\\n\"",
"    else:",
"        item = intake.get(items, args.id)",
"        intake.finish(item, today, args.result)",
"        answer = f\"{item.id} finished: {item.result}\\n\"",
"    storage.save(args.data, items)",
"    return answer",
"",
"",
"if __name__ == \"__main__\":",
"    sys.exit(run(sys.argv[1:], sys.stdout))",
""
],
"cafe/config.py": [
"\"\"\"What is particular about our café.\"\"\"",
"",
"SKILLS = {",
"    \"Tomas\": (\"lamp\", \"kitchen\", \"radio\"),",
"    \"Mei\": (\"clothes\", \"toy\"),",
"    \"Jonas\": (\"bike\", \"aid\", \"toy\"),",
"}",
"KINDS = (\"aid\", \"bike\", \"clothes\", \"kitchen\", \"lamp\", \"radio\", \"toy\")",
"RESULTS = (\"repaired\", \"advice\", \"given up\")",
"",
"LABEL_WIDTH = 24        # characters on one line of the label roll",
"LABEL_LINES = 4         # the printer cuts after the fourth line",
""
],
"cafe/dates.py": [
"\"\"\"Dates are written year-month-day everywhere: on screen, in the file and on the label.\"\"\"",
"import datetime",
"import re",
"",
"from cafe.errors import CafeError",
"",
"",
"def check(text):",
"    \"\"\"Return the date, or refuse a day that does not exist.\"\"\"",
"    match = re.fullmatch(r\"(\\d{4})-(\\d{1,2})-(\\d{1,2})\", text.strip())",
"    try:",
"        datetime.date(*map(int, match.groups()))",
"    except (AttributeError, ValueError):",
"        raise CafeError(f\"{text!r} is not a date, please write it like 2026-10-31\") from None",
"    return text.strip()",
"",
"",
"def check_month(text):",
"    if not re.fullmatch(r\"\\d{4}-(0[1-9]|1[0-2])\", text):",
"        raise CafeError(f\"{text!r} is not a month, please write it like 2026-10\")",
"    return text",
"",
"",
"def month(date):",
"    return date[:7]",
""
],
"cafe/errors.py": [
"class CafeError(Exception):",
"    \"\"\"Something the person at the desk can put right. The text is shown as it is.\"\"\"",
""
],
"cafe/intake.py": [
"\"\"\"What happens to an item between the door and the way home.\"\"\"",
"from cafe import config",
"from cafe.errors import CafeError",
"from cafe.model import Item",
"",
"",
"def get(items, item_id):",
"    for item in items:",
"        if item.id == item_id:",
"            return item",
"    raise CafeError(f\"there is no item {item_id}\")",
"",
"",
"def add(items, today, what, kind, visitor, phone, note=\"\"):",
"    if kind not in config.KINDS:",
"        raise CafeError(f\"we do not know the kind {kind!r}, only {', '.join(config.KINDS)}\")",
"    if not what.strip() or not visitor.strip():",
"        raise CafeError(\"an item needs a name, and so does the visitor\")",
"    number = max((int(item.id[2:]) for item in items), default=0) + 1",
"    item = Item(f\"R-{number:03}\", what.strip(), kind, visitor.strip(), phone.strip(), today, note)",
"    item.history.append(f\"{today} taken in from {item.visitor}\")",
"    items.append(item)",
"    return item",
"",
"",
"def call(item, today, repairer):",
"    item.state, item.repairer, item.until = \"called\", repairer, \"\"",
"    item.history.append(f\"{today} called by {repairer}\")",
"",
"",
"def pause(item, today, until, because):",
"    if item.state != \"called\":",
"        raise CafeError(f\"{item.id} is not with a repairer, it is {item.state}\")",
"    item.state, item.until = \"paused\", until",
"    item.history.append(f\"{today} paused until {until}: {because}\")",
"",
"",
"def finish(item, today, result):",
"    if result not in config.RESULTS:",
"        raise CafeError(f\"the result is one of {', '.join(config.RESULTS)}\")",
"    item.state, item.finished, item.result, item.until = \"finished\", today, result, \"\"",
"    item.history.append(f\"{today} finished: {result}\")",
""
],
"cafe/labels.py": [
"\"\"\"The paper label that is tied to an item.\"\"\"",
"from cafe import config",
"",
"",
"def short_name(visitor):",
"    \"\"\"Only as much of the name as we need to call somebody: \"Ana Lindt\" becomes \"Ana L.\".\"\"\"",
"    first, *rest = visitor.split()",
"    return f\"{first} {rest[-1][0]}.\" if rest else first",
"",
"",
"def label(item):",
"    \"\"\"Exactly four lines, none of them wider than the roll.\"\"\"",
"    lines = [f\"{item.id}  {item.arrived}\", item.what, short_name(item.visitor), item.kind]",
"    assert len(lines) == config.LABEL_LINES",
"    return \"\\n\".join(line[:config.LABEL_WIDTH].rstrip() for line in lines) + \"\\n\"",
""
],
"cafe/listing.py": [
"\"\"\"The list on the screen next to the door.\"\"\"",
"from cafe.schedule import in_order",
"from vendor import tabular",
"",
"",
"def listing(items):",
"    rows = [(item.id, item.arrived, item.state, item.what, item.repairer or None, item.note) for item in in_order(items)]",
"    return tabular.table(rows, [\"id\", \"arrived\", \"state\", \"what\", \"with\", \"note\"])",
""
],
"cafe/model.py": [
"\"\"\"One item that somebody has brought to us.\"\"\"",
"from dataclasses import asdict, dataclass, field, fields",
"",
"from cafe.errors import CafeError",
"",
"",
"@dataclass",
"class Item:",
"    id: str",
"    what: str",
"    kind: str",
"    visitor: str",
"    phone: str",
"    arrived: str",
"    note: str = \"\"",
"    state: str = \"waiting\"          # waiting, called, paused, finished",
"    repairer: str = \"\"",
"    until: str = \"\"                 # for a paused item: the day on which its part is here",
"    finished: str = \"\"",
"    result: str = \"\"",
"    history: list = field(default_factory=list)",
"    extra: dict = field(default_factory=dict)       # see docs/format.md",
"",
"    def to_dict(self):",
"        return asdict(self)",
"",
"",
"def from_dict(data):",
"    unknown = set(data) - {f.name for f in fields(Item)}",
"    if unknown:",
"        raise CafeError(f\"this file comes from a newer release, it has the field {sorted(unknown)[0]!r}\")",
"    return Item(**data)",
""
],
"cafe/reports.py": [
"\"\"\"The numbers for the town, once a month.\"\"\"",
"from cafe import config",
"from cafe.dates import month",
"from vendor import tabular",
"",
"",
"def month_report(items, wanted):",
"    \"\"\"Items by kind: how many came in this month, and how the ones that were finished in it ended.\"\"\"",
"    rows = []",
"    for kind in config.KINDS:",
"        came = sum(item.kind == kind and month(item.arrived) == wanted for item in items)",
"        ends = [sum(item.kind == kind and item.result == result and month(item.finished) == wanted for item in items)",
"                for result in config.RESULTS]",
"        if came or any(ends):",
"            rows.append([kind, came, *ends])",
"    text = f\"Repair café, {wanted}\\n\\n\" + tabular.table(rows, [\"kind\", \"came\", *config.RESULTS], align=\"lrrrr\")",
"    done, repaired = sum(sum(row[2:]) for row in rows), sum(row[2] for row in rows)",
"    share = f\"{100 * repaired // done} percent\" if done else \"nothing finished\"",
"    return text + f\"\\nrepaired: {share}\\n\"",
""
],
"cafe/schedule.py": [
"\"\"\"Who is next?\"\"\"",
"from cafe import config",
"from cafe.errors import CafeError",
"",
"",
"def ready(item, today):",
"    return item.state == \"waiting\" or (item.state == \"paused\" and item.until <= today)",
"",
"",
"def in_order(items):",
"    \"\"\"Whoever came first is first.\"\"\"",
"    return sorted(items, key=lambda item: (item.arrived, item.id))",
"",
"",
"def next_for(items, repairer, today):",
"    \"\"\"The next item that this person can repair, or None.\"\"\"",
"    if repairer not in config.SKILLS:",
"        raise CafeError(f\"we do not know {repairer!r}, only {', '.join(config.SKILLS)}\")",
"    for item in in_order(items):",
"        if item.kind in config.SKILLS[repairer] and ready(item, today):",
"            return item",
"    return None",
""
],
"cafe/search.py": [
"\"\"\"Finds an item when the visitor has lost the label.\"\"\"",
"",
"",
"def find(items, text):",
"    \"\"\"All items with this text in their name, their note or the name of the visitor.\"\"\"",
"    return [item for item in items if text in item.what or text in item.note or text in item.visitor]",
""
],
"cafe/storage.py": [
"\"\"\"Reads and writes the data file, see docs/format.md.\"\"\"",
"import json",
"import os",
"",
"from cafe.errors import CafeError",
"from cafe.model import from_dict",
"",
"FORMAT = 3",
"",
"",
"def load(path):",
"    if not os.path.exists(path):",
"        return []",
"    with open(path, encoding=\"utf-8\") as f:",
"        data = json.load(f)",
"    if data.get(\"format\") != FORMAT:",
"        raise CafeError(f\"this file has format {data.get('format')}, this release reads format {FORMAT}\")",
"    return [from_dict(entry) for entry in data[\"items\"]]",
"",
"",
"def save(path, items):",
"    \"\"\"Write a new file and exchange it in one step. The one before it is kept as .bak.\"\"\"",
"    text = json.dumps({\"format\": FORMAT, \"items\": [item.to_dict() for item in items]}, ensure_ascii=False, indent=1)",
"    with open(path + \".new\", \"w\", encoding=\"utf-8\") as f:",
"        f.write(text + \"\\n\")",
"    if os.path.exists(path):",
"        os.replace(path, path + \".bak\")",
"    os.replace(path + \".new\", path)",
""
],
"vendor/__init__.py": [
"\"\"\"Code of other people, copied into this repository. See VENDORED.md.\"\"\"",
""
],
"vendor/tabular.py": [
"\"\"\"tabular 1.4: plain text tables.\"\"\"",
"__version__ = \"1.4\"",
"",
"",
"def table(rows, headers, align=\"\", missing=\"\"):",
"    \"\"\"Return a table with a header, a rule and one line per row. It ends with a line break.",
"",
"    align has one letter per column, \"l\" or \"r\". Columns without a letter are aligned left.",
"    None is shown as `missing`. A line break in a cell is shown as a space.",
"    \"\"\"",
"    def cell(value):",
"        return missing if value is None else \" \".join(str(value).split(\"\\n\"))",
"",
"    body = [[cell(value) for value in row] for row in rows]",
"    widths = [max(len(line[n]) for line in [list(headers)] + body) for n in range(len(headers))]",
"",
"    def line(cells):",
"        parts = []",
"        for n, text in enumerate(cells):",
"            right = n < len(align) and align[n] == \"r\"",
"            parts.append(text.rjust(widths[n]) if right else text.ljust(widths[n]))",
"        return \"  \".join(parts).rstrip()",
"",
"    return \"\\n\".join([line(headers), \"  \".join(\"-\" * w for w in widths)] + [line(cells) for cells in body]) + \"\\n\"",
""
]
}
}
''',
    "releases/published.txt": r'''
2.3.0
''',
    "review/patch-52.diff": r'''
--- a/cafe/search.py
+++ b/cafe/search.py
@@ -1,6 +1,21 @@
 """Finds an item when the visitor has lost the label."""
+import re
+
+_index = {"size": -1, "lines": []}
+
+
+def _lines(items):
+    """Joining the texts takes time, so it is done only when items have been added."""
+    if _index["size"] != len(items):
+        _index["size"] = len(items)
+        _index["lines"] = [(item, f"{item.what}\n{item.note}\n{item.visitor}") for item in items]
+    return _index["lines"]


 def find(items, text):
-    """All items with this text in their name, their note or the name of the visitor."""
-    return [item for item in items if text in item.what or text in item.note or text in item.visitor]
+    """All items with this text in their name, their note or the name of the visitor.
+
+    Capitals make no difference.
+    """
+    pattern = re.compile(text, re.IGNORECASE)
+    return [item for item, line in _lines(items) if pattern.search(line)]
--- a/cafe/config.py
+++ b/cafe/config.py
@@ -11,2 +11,2 @@
-LABEL_WIDTH = 24        # characters on one line of the label roll
+LABEL_WIDTH = 32        # characters on one line of the label roll
 LABEL_LINES = 4         # the printer cuts after the fourth line
''',
    "review/patch-52.md": r'''
# Patch 52: find without capitals, and faster

from: Ivo, second Saturday with us
for: issue 38

`find Lamp` now finds what `find lamp` finds. While I was there I made it faster. The texts are put
together once and kept, which helps the new screen that Mara wants to leave open all day: it loads
the items once and calls `find` again and again. With 5,000 items a search takes a fifth of the time.

I also raised the width of the label from 24 to 32, because the long names looked cut off.

I tried it with "lamp", "Lamp" and "Ana" and it works. No test yet, I was not sure where to put it.

The change is in patch-52.diff. The complete new search.py is in patched/.
''',
    "review/patched/search.py": r'''
"""Finds an item when the visitor has lost the label."""
import re

_index = {"size": -1, "lines": []}


def _lines(items):
    """Joining the texts takes time, so it is done only when items have been added."""
    if _index["size"] != len(items):
        _index["size"] = len(items)
        _index["lines"] = [(item, f"{item.what}\n{item.note}\n{item.visitor}") for item in items]
    return _index["lines"]


def find(items, text):
    """All items with this text in their name, their note or the name of the visitor.

    Capitals make no difference.
    """
    pattern = re.compile(text, re.IGNORECASE)
    return [item for item, line in _lines(items) if pattern.search(line)]
''',
    "tests/test_desk.py": r'''
"""What people rely on. python3 -m unittest discover -s tests"""
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cafe.cli import run


class Desk(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "desk.json")

    def cafe(self, *argv, today="2026-10-03"):
        out = io.StringIO()
        run(["--data", self.path, "--today", today, *argv], out)
        return out.getvalue()

    def add(self, what, kind="lamp", visitor="Ana Lindt", **options):
        return self.cafe("add", what, "--kind", kind, "--visitor", visitor, **options)

    def test_first_come_first_served(self):
        self.add("lamp")
        self.add("radio", kind="radio")
        self.add("bear", kind="toy")
        self.assertEqual(self.cafe("next", "Tomas"), "R-001  lamp, Ana L.\n")
        self.assertEqual(self.cafe("next", "Tomas"), "R-002  radio, Ana L.\n")
        self.assertEqual(self.cafe("next", "Tomas"), "nothing for Tomas right now\n")

    def test_a_paused_item_comes_back(self):
        self.add("lamp")
        self.cafe("next", "Tomas")
        self.assertEqual(self.cafe("pause", "R-001", "--until", "2026-10-17"), "R-001 waits until 2026-10-17\n")
        self.assertEqual(self.cafe("next", "Tomas", today="2026-10-16"), "nothing for Tomas right now\n")
        self.assertEqual(self.cafe("next", "Tomas", today="2026-10-17"), "R-001  lamp, Ana L.\n")

    def test_the_label_has_four_lines(self):
        self.add("a very long name for a very small thing")
        lines = self.cafe("label", "R-001").splitlines()
        self.assertEqual((len(lines), max(map(len, lines))), (4, 24))

    def test_the_list(self):
        self.add("lamp")
        self.assertEqual(self.cafe("list"), "id     arrived     state    what  with  note\n"
                                            "-----  ----------  -------  ----  ----  ----\n"
                                            "R-001  2026-10-03  waiting  lamp\n")

    def test_the_report(self):
        self.add("lamp")
        self.cafe("finish", "R-001", "repaired")
        self.assertEqual(self.cafe("report", "2026-10"), "Repair café, 2026-10\n\n"
                                                         "kind  came  repaired  advice  given up\n"
                                                         "----  ----  --------  ------  --------\n"
                                                         "lamp     1         1       0         0\n\n"
                                                         "repaired: 100 percent\n")

    def test_a_wrong_date_is_refused(self):
        self.assertEqual(self.add("lamp", today="2026-02-30"),
                         "cannot: '2026-02-30' is not a date, please write it like 2026-10-31\n")


if __name__ == "__main__":
    unittest.main()
''',
    "tools/release.py": r'''
"""Packs a release into one file, and unpacks it again.

    python3 tools/release.py                    pack the version that cafe/__init__.py names
    python3 tools/release.py unpack 2.3.0 DIR   put the files of a release into a folder

A version in releases/published.txt has left the house. It is never packed again.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDERS = ("cafe", "vendor")


def archive(version):
    return os.path.join(ROOT, "releases", f"cafe-{version}.json")


def pack():
    """Return a sentence that says what was done."""
    files = {}
    for folder in FOLDERS:
        for name in sorted(os.listdir(os.path.join(ROOT, folder))):
            if name.endswith(".py"):
                with open(os.path.join(ROOT, folder, name), encoding="utf-8") as f:
                    files[f"{folder}/{name}"] = f.read().split("\n")
    known = {}
    exec("\n".join(files["cafe/__init__.py"]), known)
    version = known["VERSION"]
    with open(os.path.join(ROOT, "releases", "published.txt"), encoding="utf-8") as f:
        if version in f.read().split():
            return f"{version} is published already, nothing was packed"
    with open(archive(version), "w", encoding="utf-8") as f:
        json.dump({"version": version, "files": files}, f, ensure_ascii=False, indent=0)
        f.write("\n")
    return f"packed {len(files)} files of {version}"


def unpack(version, target):
    with open(archive(version), encoding="utf-8") as f:
        files = json.load(f)["files"]
    for path, lines in files.items():
        os.makedirs(os.path.dirname(os.path.join(target, path)), exist_ok=True)
        with open(os.path.join(target, path), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))


if __name__ == "__main__":
    if sys.argv[1:2] == ["unpack"] and len(sys.argv) == 4:
        unpack(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 1:
        print(pack())
    else:
        sys.exit(__doc__)
''',
    "vendor/VENDORED.md": r'''
# What is in this folder

Never edit these files. Replace them as a whole, and update this page.

- file: vendor/tabular.py
- version: 1.4
- sha256: ead1b9fe383f3f4fa07655bcc921e8faea1b4452c53292dda0b85f8212d38fc6
- taken over: 2025-11-02 by Nadja
''',
    "vendor/__init__.py": r'''
"""Code of other people, copied into this repository. See VENDORED.md."""
''',
    "vendor/tabular.py": r'''
"""tabular 1.4: plain text tables."""
__version__ = "1.4"


def table(rows, headers, align="", missing=""):
    """Return a table with a header, a rule and one line per row. It ends with a line break.

    align has one letter per column, "l" or "r". Columns without a letter are aligned left.
    None is shown as `missing`. A line break in a cell is shown as a space.
    """
    def cell(value):
        return missing if value is None else " ".join(str(value).split("\n"))

    body = [[cell(value) for value in row] for row in rows]
    widths = [max(len(line[n]) for line in [list(headers)] + body) for n in range(len(headers))]

    def line(cells):
        parts = []
        for n, text in enumerate(cells):
            right = n < len(align) and align[n] == "r"
            parts.append(text.rjust(widths[n]) if right else text.ljust(widths[n]))
        return "  ".join(parts).rstrip()

    return "\n".join([line(headers), "  ".join("-" * w for w in widths)] + [line(cells) for cells in body]) + "\n"
''',
}

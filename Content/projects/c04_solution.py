"""C04 maintenance: the reference solution and the later maintenance change. Registers nothing."""

SOLUTION = {
    "README.md": r'''
# café, the intake desk

Visitors bring broken things on Saturdays. The desk takes them in, calls the next one for each
repairer, prints labels, and counts for the town at the end of the month.

    python3 -m cafe.cli --data desk.json add "desk lamp" --kind lamp --visitor "Ana Lindt" --phone "+49 30 5550 101"
    python3 -m cafe.cli --data desk.json next Tomas
    python3 -m cafe.cli --data desk.json pause R-001 --until 2026-10-17 --because "new switch"
    python3 -m cafe.cli --data desk.json finish R-001 repaired
    python3 -m cafe.cli --data desk.json report 2026-10

Some things are needed on a certain day. Whoever wants to call them first can do so. Without the
option nobody overtakes:

    python3 -m cafe.cli --data desk.json add "walking frame" --kind aid --visitor "Ben Okafor" --needed-by 2026-10-08
    python3 -m cafe.cli --data desk.json next Jonas --needed-first
    python3 -m cafe.cli --data desk.json list --needed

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

## 2.4.0 (2026-10-17)

- Fixed: dates typed without zeros, like 2026-9-28, were sorted and counted wrongly. Items whose part
  had come were not called, others were called too early, and the report left some out (issue 41).
- New: `add --needed-by DATE`, `next NAME --needed-first` and `list --needed` (issue 33). Without these
  options the order stays as it was (issue 35).
- Changed inside: tabular 2.0 instead of 1.4 (issue 40). The list and the report look the same.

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
    "docs/decision-needed-by.md": r'''
# Needed by a certain day

Mara wants items with a date to be called first, always (33). Tomas wants that nobody overtakes (35).
Both cannot be the default. Rule 4 in CONTRIBUTING.md decides which one it is.

- Asked for by: Mara, front desk, issue 33
- Objection by: Tomas, issue 35, people in the room see who came first
- Default order: as before, whoever came first is first
- Way to get the other order: an option for the command next, --needed-first
- Where the date is stored: in extra, so that 2.3.0 opens the file and keeps the date
- Who would be locked out by a new field: the library, issue 36
- On the label: nothing new, the roll has four lines of 24 characters and all four are used
- Not granted: "always, for everybody". Mara has to ask the repairers to use the option
- Look at it again: in January, when the library has changed its release
''',
    "docs/fix-41.md": r'''
# Issue 41

- Cause: a date typed as 2026-9-28 was kept without the zero, and dates are compared as text, where 9 comes after 1
- Also wrong because of it: the report for September left out what was finished on 2026-9-5, and the order of arrival could be wrong
- Why the tests did not notice: every date in them has two digits for month and day
- Repair: a date gets its zeros when it is typed, and when an item is read from the file, so old files need no work
''',
    "docs/handoff.md": r'''
# Handoff

- Issue 33: done, as an option and not as the default, see docs/decision-needed-by.md
- Issue 35: done, the usual order did not change
- Issue 36: stays open until January, 2.3.0 has to open our file until then
- Issue 38: open, patch 52 waits for a new version from Ivo
- Issue 40: done, only cafe/tables.py knows tabular
- Issue 41: done, dates get their zeros when they are typed and when they are read
- Do first: look at the patch from Ivo again, and answer within a week
- Do not touch: the text of list and report, other programs read them

Two limits that I found on my own. The full list is in limits.md.

- Limit: an item can be finished twice, and the second result replaces the first without a question
- Command: python3 -m cafe.cli --data data/items.json --today 2026-10-10 finish R-001 "given up"
- Shows: R-001 finished: given up

- Limit: a long name is cut on the label without any sign, so nobody sees that something is missing
- Command: python3 -m cafe.cli --data new.json --today 2026-10-10 add "bicycle with a very long name, blue" --kind bike --visitor "Ben Okafor" && python3 -m cafe.cli --data new.json label R-001
- Shows: bicycle with a very long
''',
    "docs/limits.md": r'''
# Known limits

Found by trying the program and reading the code. None of them was written down anywhere.

1. **An item can be finished twice.** `finish` does not look at the state. The second result replaces the
   first, and the report for the earlier month changes afterwards.
2. **An item can be finished without a repairer.** `finish` also takes one that is still waiting.
3. **Two desks at once lose work.** Each command reads the whole file and writes it back. If two
   commands overlap, the later one wins, and an item of the other desk is gone.
4. **Item 1000 comes before item 999.** Items of one day are ordered by their number as text, and
   `R-1000` is smaller than `R-999`.
5. **Labels are cut without a sign.** Long names lose their end, and letters that take two places on
   the printer are counted as one.
6. **There is one step back.** `.bak` holds the state before the last command, not that of last week.
7. **A phone number can be anything.** `add` takes any text, also an empty one, and nobody notices until
   the call.
8. **The share is cut, not rounded.** 2 of 3 is shown as 66 percent.
9. **A paused item cannot be paused again.** If a part is late, somebody has to call the item first, on a
   day on which nobody can work on it.
''',
    "docs/map.md": r'''
# Where things are

- Module that writes the data file: storage
- Modules that import tabular: listing, reports
- A field that 2.3.0 does not know: refused, the file is not opened at all
- Place for new data that 2.3.0 keeps: extra
- Open issues: 33, 35, 36, 38, 40, 41
- Issues that contradict each other: 33 and 35
- Who opens our file with an older release: the town library, issue 36
- Items in data/items.json: 19
- Paused items in data/items.json: 3
- Lines on a label: 4
- Tests today: 6
''',
    "docs/release-2.4.0.md": r'''
# Release 2.4.0

For the desk, the repairers, the town and the library.

- Fixed: an item whose part has come is called on that day, also if somebody typed the date without zeros (41)
- Numbers that change: reports for past months can now show more finished items than before, for September two more
- New: a date "needed by" for an item, and next NAME --needed-first for repairers who want to use it (33)
- Stays the same: next NAME without the option calls whoever came first (35), and list, label and report look as before
- For the library: 2.3.0 opens the file of 2.4.0 and keeps the new dates (36)
- Not in this release: find still looks at capitals (38), patch 52 is being changed
- Way back: docs/rollback.md, rehearsed on a copy of our own file
''',
    "docs/review-52.md": r'''
# Review of patch 52

Thank you, Ivo. The aim is right, and Mara will be glad about it. Two things break searches that work
today, so this cannot go in yet. `python3 review/reproduce_52.py` shows both.

- Verdict: changes requested
- Purpose of the patch: find items without regard to capitals, issue 38
- Defect 1: the texts are kept until the number of items changes. If a note changes, or another list has the same length, find answers from the old texts. The new screen stays open all day and would show this
- Defect 2: the text is used as a regular expression. "lamp (blue)" finds nothing, "." finds everything, and "(" stops the program with an error
- Outside the purpose: LABEL_WIDTH goes from 24 to 32. The roll is 24 wide, see issue 29, so the printer would cut again. Please take it out
- Good: capitals make no difference any more, also in notes and names, exactly as issue 38 asks
- Next step: compare lower-case texts without an index and without re, add a test in a new file, and send it again
''',
    "docs/rollback.md": r'''
# The way back to 2.3.0

- When: the desk cannot take in or call items for ten minutes, or a number in the report is wrong
- Who decides: whoever leads the desk that day, without asking anybody
- Step 1: stop the program on every screen and copy the data file to a safe place
- Step 2: python3 tools/release.py unpack 2.3.0 old
- Step 3: start the program from the folder old with the same data file, and compare the list
- What stays: all items, and the needed-by dates in extra
- What is missing then: the options --needed-by and --needed-first, and the repair of issue 41, so dates have to be typed with zeros
- Rehearsed with: 19 items from data/items.json, 21 at the end, nothing lost
''',
    "cafe/__init__.py": r'''
"""The intake desk of a repair café."""
VERSION = "2.4.0"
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
    add.add_argument("--needed-by", default="")

    following = commands.add_parser("next")
    following.add_argument("repairer")
    following.add_argument("--needed-first", action="store_true")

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
    commands.add_parser("list").add_argument("--needed", action="store_true")
    commands.add_parser("report").add_argument("month")
    commands.add_parser("version")
    return top


def show(item):
    lines = [f"{item.id}  {item.what} ({item.kind})", f"visitor: {item.visitor}, {item.phone or 'no phone'}", f"state: {item.state}"]
    if item.until:
        lines.append(f"until: {item.until}")
    if "needed_by" in item.extra:
        lines.append(f"needed by: {item.extra['needed_by']}")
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
        return listing.listing(items, args.needed)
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
        needed_by = args.needed_by and dates.check(args.needed_by)
        item = intake.add(items, today, args.what, args.kind, args.visitor, args.phone, args.note, needed_by)
        answer = f"{item.id} taken in\n"
    elif args.command == "next":
        item = schedule.next_for(items, args.repairer, today, args.needed_first)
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

NEEDED_SOON = 7         # days, for next --needed-first (issue 33)
''',
    "cafe/dates.py": r'''
"""Dates are written year-month-day everywhere: on screen, in the file and on the label.

They are compared as text. That works only if month and day always have two digits.
"""
import datetime
import re

from cafe.errors import CafeError


def check(text):
    """Return the date with two digits for month and day, or refuse a day that does not exist."""
    match = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text.strip())
    try:
        return datetime.date(*map(int, match.groups())).isoformat()
    except (AttributeError, ValueError):
        raise CafeError(f"{text!r} is not a date, please write it like 2026-10-31") from None


def check_month(text):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", text):
        raise CafeError(f"{text!r} is not a month, please write it like 2026-10")
    return text


def month(date):
    return date[:7]


def days_after(date, days):
    return (datetime.date.fromisoformat(date) + datetime.timedelta(days)).isoformat()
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


def add(items, today, what, kind, visitor, phone, note="", needed_by=""):
    if kind not in config.KINDS:
        raise CafeError(f"we do not know the kind {kind!r}, only {', '.join(config.KINDS)}")
    if not what.strip() or not visitor.strip():
        raise CafeError("an item needs a name, and so does the visitor")
    number = max((int(item.id[2:]) for item in items), default=0) + 1
    item = Item(f"R-{number:03}", what.strip(), kind, visitor.strip(), phone.strip(), today, note)
    item.history.append(f"{today} taken in from {item.visitor}")
    if needed_by:
        item.extra["needed_by"] = needed_by      # not a field, 2.3.0 has to open the file (issue 36)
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
    "cafe/listing.py": r'''
"""The list on the screen next to the door."""
from cafe import tables
from cafe.schedule import in_order


def listing(items, needed=False):
    """With needed=True there is one more column. The usual list stays as other programs know it."""
    headers = ["id", "arrived", "state", "what", "with", "note"]
    rows = [[item.id, item.arrived, item.state, item.what, item.repairer or None, item.note] for item in in_order(items)]
    if needed:
        headers.append("needed by")
        for row, item in zip(rows, in_order(items)):
            row.append(item.extra.get("needed_by"))
    return tables.table(rows, headers)
''',
    "cafe/model.py": r'''
"""One item that somebody has brought to us."""
from dataclasses import asdict, dataclass, field, fields

from cafe import dates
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
    item = Item(**data)
    # Files from 2.3.0 and older hold dates as they were typed, also without zeros.
    for name in ("arrived", "until", "finished"):
        if getattr(item, name):
            setattr(item, name, dates.check(getattr(item, name)))
    return item
''',
    "cafe/reports.py": r'''
"""The numbers for the town, once a month."""
from cafe import config, tables
from cafe.dates import month


def month_report(items, wanted):
    """Items by kind: how many came in this month, and how the ones that were finished in it ended."""
    rows = []
    for kind in config.KINDS:
        came = sum(item.kind == kind and month(item.arrived) == wanted for item in items)
        ends = [sum(item.kind == kind and item.result == result and month(item.finished) == wanted for item in items)
                for result in config.RESULTS]
        if came or any(ends):
            rows.append([kind, came, *ends])
    text = f"Repair café, {wanted}\n\n" + tables.table(rows, ["kind", "came", *config.RESULTS], align="lrrrr")
    done, repaired = sum(sum(row[2:]) for row in rows), sum(row[2] for row in rows)
    share = f"{100 * repaired // done} percent" if done else "nothing finished"
    return text + f"\nrepaired: {share}\n"
''',
    "cafe/schedule.py": r'''
"""Who is next?"""
from cafe import config
from cafe.dates import days_after
from cafe.errors import CafeError


def ready(item, today):
    return item.state == "waiting" or (item.state == "paused" and item.until <= today)


def in_order(items):
    """Whoever came first is first."""
    return sorted(items, key=lambda item: (item.arrived, item.id))


def next_for(items, repairer, today, needed_first=False):
    """The next item that this person can repair, or None.

    Nobody overtakes (issue 35), unless needed_first is asked for: then items that are needed
    within the next days come first, the earliest day before the others (issue 33).
    """
    if repairer not in config.SKILLS:
        raise CafeError(f"we do not know {repairer!r}, only {', '.join(config.SKILLS)}")
    found = [item for item in in_order(items) if item.kind in config.SKILLS[repairer] and ready(item, today)]
    if needed_first:
        soon = days_after(today, config.NEEDED_SOON)
        needed = [item for item in found if item.extra.get("needed_by", "9999") <= soon]
        found = sorted(needed, key=lambda item: item.extra["needed_by"]) or found
    return found[0] if found else None
''',
    "cafe/tables.py": r'''
"""Our tables. The only module that knows tabular.

The list and the report are read by other programs, so they look exactly as they did with tabular
1.4: two spaces between columns, nothing for None, a space for a line break, a header also without
rows, and a line break at the end.
"""
from vendor import tabular


def table(rows, headers, align=""):
    """align has one letter per column, "l" or "r". Columns without a letter are aligned left."""
    if not rows:
        return "  ".join(headers).rstrip() + "\n" + "  ".join("-" * len(title) for title in headers) + "\n"
    columns = [tabular.Column(title, "right" if align[n:n + 1] == "r" else "left") for n, title in enumerate(headers)]
    cells = [["" if value is None else str(value).replace("\n", " ") for value in row] for row in rows]
    return tabular.render(columns, cells, gap="  ") + "\n"
''',
    "releases/cafe-2.4.0.json": r'''
{
"version": "2.4.0",
"files": {
"cafe/__init__.py": [
"\"\"\"The intake desk of a repair café.\"\"\"",
"VERSION = \"2.4.0\"",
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
"    add.add_argument(\"--needed-by\", default=\"\")",
"",
"    following = commands.add_parser(\"next\")",
"    following.add_argument(\"repairer\")",
"    following.add_argument(\"--needed-first\", action=\"store_true\")",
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
"    commands.add_parser(\"list\").add_argument(\"--needed\", action=\"store_true\")",
"    commands.add_parser(\"report\").add_argument(\"month\")",
"    commands.add_parser(\"version\")",
"    return top",
"",
"",
"def show(item):",
"    lines = [f\"{item.id}  {item.what} ({item.kind})\", f\"visitor: {item.visitor}, {item.phone or 'no phone'}\", f\"state: {item.state}\"]",
"    if item.until:",
"        lines.append(f\"until: {item.until}\")",
"    if \"needed_by\" in item.extra:",
"        lines.append(f\"needed by: {item.extra['needed_by']}\")",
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
"        return listing.listing(items, args.needed)",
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
"        needed_by = args.needed_by and dates.check(args.needed_by)",
"        item = intake.add(items, today, args.what, args.kind, args.visitor, args.phone, args.note, needed_by)",
"        answer = f\"{item.id} taken in\\n\"",
"    elif args.command == \"next\":",
"        item = schedule.next_for(items, args.repairer, today, args.needed_first)",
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
"",
"NEEDED_SOON = 7         # days, for next --needed-first (issue 33)",
""
],
"cafe/dates.py": [
"\"\"\"Dates are written year-month-day everywhere: on screen, in the file and on the label.",
"",
"They are compared as text. That works only if month and day always have two digits.",
"\"\"\"",
"import datetime",
"import re",
"",
"from cafe.errors import CafeError",
"",
"",
"def check(text):",
"    \"\"\"Return the date with two digits for month and day, or refuse a day that does not exist.\"\"\"",
"    match = re.fullmatch(r\"(\\d{4})-(\\d{1,2})-(\\d{1,2})\", text.strip())",
"    try:",
"        return datetime.date(*map(int, match.groups())).isoformat()",
"    except (AttributeError, ValueError):",
"        raise CafeError(f\"{text!r} is not a date, please write it like 2026-10-31\") from None",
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
"",
"",
"def days_after(date, days):",
"    return (datetime.date.fromisoformat(date) + datetime.timedelta(days)).isoformat()",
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
"def add(items, today, what, kind, visitor, phone, note=\"\", needed_by=\"\"):",
"    if kind not in config.KINDS:",
"        raise CafeError(f\"we do not know the kind {kind!r}, only {', '.join(config.KINDS)}\")",
"    if not what.strip() or not visitor.strip():",
"        raise CafeError(\"an item needs a name, and so does the visitor\")",
"    number = max((int(item.id[2:]) for item in items), default=0) + 1",
"    item = Item(f\"R-{number:03}\", what.strip(), kind, visitor.strip(), phone.strip(), today, note)",
"    item.history.append(f\"{today} taken in from {item.visitor}\")",
"    if needed_by:",
"        item.extra[\"needed_by\"] = needed_by      # not a field, 2.3.0 has to open the file (issue 36)",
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
"from cafe import tables",
"from cafe.schedule import in_order",
"",
"",
"def listing(items, needed=False):",
"    \"\"\"With needed=True there is one more column. The usual list stays as other programs know it.\"\"\"",
"    headers = [\"id\", \"arrived\", \"state\", \"what\", \"with\", \"note\"]",
"    rows = [[item.id, item.arrived, item.state, item.what, item.repairer or None, item.note] for item in in_order(items)]",
"    if needed:",
"        headers.append(\"needed by\")",
"        for row, item in zip(rows, in_order(items)):",
"            row.append(item.extra.get(\"needed_by\"))",
"    return tables.table(rows, headers)",
""
],
"cafe/model.py": [
"\"\"\"One item that somebody has brought to us.\"\"\"",
"from dataclasses import asdict, dataclass, field, fields",
"",
"from cafe import dates",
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
"    item = Item(**data)",
"    # Files from 2.3.0 and older hold dates as they were typed, also without zeros.",
"    for name in (\"arrived\", \"until\", \"finished\"):",
"        if getattr(item, name):",
"            setattr(item, name, dates.check(getattr(item, name)))",
"    return item",
""
],
"cafe/reports.py": [
"\"\"\"The numbers for the town, once a month.\"\"\"",
"from cafe import config, tables",
"from cafe.dates import month",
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
"    text = f\"Repair café, {wanted}\\n\\n\" + tables.table(rows, [\"kind\", \"came\", *config.RESULTS], align=\"lrrrr\")",
"    done, repaired = sum(sum(row[2:]) for row in rows), sum(row[2] for row in rows)",
"    share = f\"{100 * repaired // done} percent\" if done else \"nothing finished\"",
"    return text + f\"\\nrepaired: {share}\\n\"",
""
],
"cafe/schedule.py": [
"\"\"\"Who is next?\"\"\"",
"from cafe import config",
"from cafe.dates import days_after",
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
"def next_for(items, repairer, today, needed_first=False):",
"    \"\"\"The next item that this person can repair, or None.",
"",
"    Nobody overtakes (issue 35), unless needed_first is asked for: then items that are needed",
"    within the next days come first, the earliest day before the others (issue 33).",
"    \"\"\"",
"    if repairer not in config.SKILLS:",
"        raise CafeError(f\"we do not know {repairer!r}, only {', '.join(config.SKILLS)}\")",
"    found = [item for item in in_order(items) if item.kind in config.SKILLS[repairer] and ready(item, today)]",
"    if needed_first:",
"        soon = days_after(today, config.NEEDED_SOON)",
"        needed = [item for item in found if item.extra.get(\"needed_by\", \"9999\") <= soon]",
"        found = sorted(needed, key=lambda item: item.extra[\"needed_by\"]) or found",
"    return found[0] if found else None",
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
"cafe/tables.py": [
"\"\"\"Our tables. The only module that knows tabular.",
"",
"The list and the report are read by other programs, so they look exactly as they did with tabular",
"1.4: two spaces between columns, nothing for None, a space for a line break, a header also without",
"rows, and a line break at the end.",
"\"\"\"",
"from vendor import tabular",
"",
"",
"def table(rows, headers, align=\"\"):",
"    \"\"\"align has one letter per column, \"l\" or \"r\". Columns without a letter are aligned left.\"\"\"",
"    if not rows:",
"        return \"  \".join(headers).rstrip() + \"\\n\" + \"  \".join(\"-\" * len(title) for title in headers) + \"\\n\"",
"    columns = [tabular.Column(title, \"right\" if align[n:n + 1] == \"r\" else \"left\") for n, title in enumerate(headers)]",
"    cells = [[\"\" if value is None else str(value).replace(\"\\n\", \" \") for value in row] for row in rows]",
"    return tabular.render(columns, cells, gap=\"  \") + \"\\n\"",
""
],
"vendor/__init__.py": [
"\"\"\"Code of other people, copied into this repository. See VENDORED.md.\"\"\"",
""
],
"vendor/tabular.py": [
"\"\"\"tabular 2.0: plain text tables.\"\"\"",
"__version__ = \"2.0\"",
"",
"",
"class CellError(ValueError):",
"    \"\"\"A cell that would break the table.\"\"\"",
"",
"",
"class Column:",
"    def __init__(self, title, align=\"left\"):",
"        if align not in (\"left\", \"right\"):",
"            raise ValueError(f\"align is 'left' or 'right', not {align!r}\")",
"        self.title = title",
"        self.align = align",
"",
"",
"def render(columns, rows, *, missing=\"-\", gap=\" | \"):",
"    \"\"\"Return a table with a header, a rule and one line per row, without a line break at the end.",
"",
"    A table without rows is an empty text. None is shown as `missing`.",
"    \"\"\"",
"    rows = [list(row) for row in rows]",
"    if not rows:",
"        return \"\"",
"    body = []",
"    for row in rows:",
"        if len(row) != len(columns):",
"            raise CellError(f\"a row has {len(row)} cells, the table has {len(columns)} columns\")",
"        cells = [missing if value is None else str(value) for value in row]",
"        for text in cells:",
"            if \"\\n\" in text:",
"                raise CellError(f\"a cell cannot hold a line break: {text!r}\")",
"        body.append(cells)",
"    titles = [column.title for column in columns]",
"    widths = [max(len(line[n]) for line in [titles] + body) for n in range(len(columns))]",
"",
"    def line(cells):",
"        parts = [text.rjust(w) if column.align == \"right\" else text.ljust(w) for text, w, column in zip(cells, widths, columns)]",
"        return gap.join(parts).rstrip()",
"",
"    return \"\\n\".join([line(titles), gap.join(\"-\" * w for w in widths)] + [line(cells) for cells in body])",
""
]
}
}
''',
    "review/reproduce_52.py": r'''
"""Shows the defects of patch 52.

    python3 review/reproduce_52.py [a search.py]

Without a path it looks at review/patched/search.py. It ends with 1 if it has found a defect.
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from cafe.model import Item


def load(path):
    spec = importlib.util.spec_from_file_location("search_under_review", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def item(number, what, note=""):
    return Item(f"R-{number:03}", what, "lamp", "Ana Lindt", "", "2026-10-03", note)


def ids(search, items, text):
    try:
        return [found.id for found in search.find(items, text)]
    except Exception as error:
        return f"{type(error).__name__}: {error}"


def defects(search):
    items = [item(1, "lamp (blue)"), item(2, "radio")]
    ids(search, items, "lamp")
    items[1].note = "new switch"
    got = ids(search, items, "switch")
    if got != ["R-002"]:
        yield f"old answers: the note of R-002 was changed to 'new switch', find 'switch' gives {got}"
    for number, (text, expected) in enumerate((("lamp (blue)", ["R-001"]), (".", []), ("(", ["R-001"]))):
        # Another number of items each time, so that the first defect cannot hide or cause this one.
        more = [item(1, "lamp (blue)"), item(2, "radio")] + [item(3 + n, "kettle") for n in range(number + 1)]
        got = ids(search, more, text)
        if got != expected:
            yield f"signs with a special meaning: find {text!r} gives {got}, expected {expected}"


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "patched", "search.py")
    found = list(defects(load(path)))
    for line in found:
        print(f"DEFECT {line}")
    print(f"{len(found)} defects found")
    sys.exit(1 if found else 0)
''',
    "tests/test_dates.py": r'''
"""Issue 41: dates that were typed without zeros."""
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cafe.cli import run


class Dates(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "desk.json")

    def cafe(self, today, *argv):
        out = io.StringIO()
        run(["--data", self.path, "--today", today, *argv], out)
        return out.getvalue()

    def paused(self, until):
        self.cafe("2026-09-19", "add", "lamp", "--kind", "lamp", "--visitor", "Ana Lindt")
        self.cafe("2026-09-19", "next", "Tomas")
        self.cafe("2026-09-19", "pause", "R-001", "--until", until)

    def test_a_part_that_has_come(self):
        self.paused("2026-9-28")
        self.assertEqual(self.cafe("2026-10-03", "next", "Tomas"), "R-001  lamp, Ana L.\n")

    def test_a_part_that_has_not_come(self):
        self.paused("2026-10-10")
        self.assertEqual(self.cafe("2026-10-3", "next", "Tomas"), "nothing for Tomas right now\n")

    def test_the_report_counts_every_way_to_write_a_day(self):
        self.paused("2026-10-10")
        self.cafe("2026-9-20", "finish", "R-001", "repaired")
        self.assertIn("repaired: 100 percent", self.cafe("2026-10-03", "report", "2026-09"))

    def test_a_file_from_before_the_repair(self):
        self.paused("2026-09-28")
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        data["items"][0]["until"] = "2026-9-28"
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        self.assertEqual(self.cafe("2026-10-03", "next", "Tomas"), "R-001  lamp, Ana L.\n")


if __name__ == "__main__":
    unittest.main()
''',
    "tests/test_needed_by.py": r'''
"""Issues 33 and 35: a date for things that are needed, and nobody overtakes without a wish."""
import io
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cafe.cli import run


class NeededBy(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "desk.json")
        self.cafe("add", "bike", "--kind", "bike", "--visitor", "Ana Lindt")
        self.cafe("add", "frame", "--kind", "aid", "--visitor", "Ben Okafor", "--needed-by", "2026-10-10")

    def cafe(self, *argv):
        out = io.StringIO()
        run(["--data", self.path, "--today", "2026-10-03", *argv], out)
        return out.getvalue()

    def test_nobody_overtakes(self):
        self.assertEqual(self.cafe("next", "Jonas"), "R-001  bike, Ana L.\n")

    def test_with_the_option_the_date_counts(self):
        self.assertEqual(self.cafe("next", "Jonas", "--needed-first"), "R-002  frame, Ben O.\n")
        self.assertEqual(self.cafe("next", "Jonas", "--needed-first"), "R-001  bike, Ana L.\n")

    def test_the_usual_list_has_no_new_column(self):
        self.assertNotIn("2026-10-10", self.cafe("list"))
        self.assertIn("2026-10-10", self.cafe("list", "--needed"))


if __name__ == "__main__":
    unittest.main()
''',
    "tools/rehearse.py": r'''
"""Rehearses the way back to 2.3.0 on a copy of a data file.

    python3 tools/rehearse.py [DATA]

Without a path it takes data/items.json. The file itself is only read. It ends with 1 if the way
back is not safe.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)

import release

OLD = "2.3.0"
DAY = "2026-10-05"


def cafe(folder, data, *command):
    """Run one command with the program in this folder. Return (worked, output)."""
    done = subprocess.run([sys.executable, "-B", "-m", "cafe.cli", "--data", data, "--today", DAY, *command],
                          cwd=folder, capture_output=True, text=True)
    return done.returncode == 0, (done.stdout + done.stderr).strip()


def items(path):
    with open(path, encoding="utf-8") as f:
        return {item["id"]: item for item in json.load(f)["items"]}


def rehearse(source, folder):
    """Yield (name, value, good) for everything that was looked at."""
    data, old = os.path.join(folder, "items.json"), os.path.join(folder, "old")
    shutil.copy(source, data)
    release.unpack(OLD, old)
    start = items(data)
    yield "Items at the start", len(start), True

    worked, answer = cafe(ROOT, data, "add", "rehearsal, new", "--kind", "aid", "--visitor", "Nobody", "--needed-by", "2026-10-08")
    yield "New release takes in an item", "yes" if worked else answer, worked
    before = items(data)
    dates = {name: item["extra"]["needed_by"] for name, item in before.items() if "needed_by" in item.get("extra", {})}

    worked, answer = cafe(old, data, "add", "rehearsal, old", "--kind", "aid", "--visitor", "Nobody")
    yield "Old release opens the file", "yes" if worked else answer, worked
    worked, answer = cafe(ROOT, data, "list")
    yield "New release opens it again", "yes" if worked else answer, worked

    after = items(data)
    yield "Items at the end", len(after), len(after) == len(start) + 2
    kept = sum(after.get(name, {}).get("extra", {}).get("needed_by") == date for name, date in dates.items())
    yield "Needed-by dates kept", f"{kept} of {len(dates)}", bool(dates) and kept == len(dates)
    same = sum(after.get(name) == item for name, item in before.items())
    yield "Items unchanged", f"{same} of {len(before)}", same == len(before)


def main(source):
    safe = True
    with tempfile.TemporaryDirectory() as folder:
        try:
            for name, value, good in rehearse(source, folder):
                print(f"{name}: {value}")
                safe = safe and good
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            print(f"Stopped: {type(error).__name__}: {error}")
            safe = False
    print(f"Rehearsal: {'passed' if safe else 'failed'}")
    return 0 if safe else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data", "items.json")))
''',
    "vendor/VENDORED.md": r'''
# What is in this folder

Never edit these files. Replace them as a whole, and update this page.

- file: vendor/tabular.py
- version: 2.0
- sha256: 1a772ad011d0d6ce32dd014b715d15910f824d562a9bba65615b5ba2abbe2aab
- taken over: 2026-10-10, for issue 40, before that it was 1.4
- used by: cafe/tables.py, and nothing else
''',
    "vendor/tabular.py": r'''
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
}

MAINTENANCE = {
    "cafe/cli.py": r'''
"""The commands of the desk. README.md has examples.

run(argv, out) is the way in for everything: the terminal, the tests and the tools.
"""
import argparse
import datetime
import sys

from cafe import VERSION, dates, intake, labels, listing, privacy, reports, schedule, search, storage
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
    add.add_argument("--needed-by", default="")

    following = commands.add_parser("next")
    following.add_argument("repairer")
    following.add_argument("--needed-first", action="store_true")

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
    commands.add_parser("list").add_argument("--needed", action="store_true")
    commands.add_parser("report").add_argument("month")
    commands.add_parser("forget").add_argument("phone")
    commands.add_parser("version")
    return top


def show(item):
    lines = [f"{item.id}  {item.what} ({item.kind})", f"visitor: {item.visitor}, {item.phone or 'no phone'}", f"state: {item.state}"]
    if item.until:
        lines.append(f"until: {item.until}")
    if "needed_by" in item.extra:
        lines.append(f"needed by: {item.extra['needed_by']}")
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
        return listing.listing(items, args.needed)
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
    if args.command == "forget":
        number = privacy.forget(items, args.phone)
        storage.save(args.data, items, keep_old=False)
        return f"removed from {number} items\n"
    if args.command == "add":
        needed_by = args.needed_by and dates.check(args.needed_by)
        item = intake.add(items, today, args.what, args.kind, args.visitor, args.phone, args.note, needed_by)
        answer = f"{item.id} taken in\n"
    elif args.command == "next":
        item = schedule.next_for(items, args.repairer, today, args.needed_first)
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
    "cafe/privacy.py": r'''
"""Removes a person from the file and leaves the numbers for the town as they are."""
import re

from cafe.errors import CafeError

GONE = "removed"


def digits(phone):
    return re.sub(r"\D", "", phone)


def forget(items, phone):
    """Return the number of items that belonged to this phone number."""
    wanted = digits(phone)
    if not wanted:
        raise CafeError("please give the phone number of the person")
    theirs = [item for item in items if digits(item.phone) == wanted]
    if not theirs:
        return 0
    still_here = [item.id for item in theirs if item.state != "finished"]
    if still_here:
        raise CafeError(f"we still have something to give back: {', '.join(still_here)}")
    number = re.compile(r"(?<!\d)\+?" + r"[\s()/-]*".join(wanted) + r"(?!\d)")
    for item in items:                          # somebody else's note can hold the number too
        clean(item, number)
    for item in theirs:                         # the name may belong to two people, so only here
        clean(item, re.compile(re.escape(item.visitor), re.IGNORECASE))
        item.visitor, item.phone = GONE, ""
    return len(theirs)


def clean(item, pattern):
    item.what = pattern.sub(GONE, item.what)
    item.note = pattern.sub(GONE, item.note)
    item.history = [pattern.sub(GONE, line) for line in item.history]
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


def save(path, items, keep_old=True):
    """Write a new file and exchange it in one step. The one before it is kept as .bak.

    With keep_old=False no older state remains, for data that somebody wants to have removed.
    """
    text = json.dumps({"format": FORMAT, "items": [item.to_dict() for item in items]}, ensure_ascii=False, indent=1)
    with open(path + ".new", "w", encoding="utf-8") as f:
        f.write(text + "\n")
    if keep_old and os.path.exists(path):
        os.replace(path, path + ".bak")
    os.replace(path + ".new", path)
    if not keep_old and os.path.exists(path + ".bak"):
        os.remove(path + ".bak")
''',
}

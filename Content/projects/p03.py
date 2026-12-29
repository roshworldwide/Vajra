"""P03 Flashcard scheduler. Calendar days, an injected clock, and progress that survives a restart."""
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


from datetime import date, datetime, timedelta, timezone


def day(text):
    return date(*map(int, text.split("-")))


def moment(text, offset):
    """moment("2026-05-05 00:20", 2) is that time on a clock two hours ahead of UTC."""
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=timezone(timedelta(hours=offset)))


def card(front, box=0, due=None, back="?"):
    return use("cards", "Card")(front, back, box, day(due) if due else None)


def seen(c):
    """The four things about a card that the brief talks about."""
    return (c.front, c.box, str(c.due))


class SetClock:
    """A clock that shows what the check wants. Call it to ask for the time."""

    def __init__(self, text, offset=2):
        self.set(text, offset)

    def set(self, text, offset=2):
        self.moment = moment(text, offset)

    def __call__(self):
        return self.moment


@contextlib.contextmanager
def folder_with(deck, progress=None):
    """A temporary folder. Gives the paths of the deck and of the progress file."""
    with tempfile.TemporaryDirectory() as folder:
        paths = os.path.join(folder, "deck.txt"), os.path.join(folder, "progress.json")
        for path, text in zip(paths, (deck, progress)):
            if text is not None:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
        yield paths


def text_of(path):
    with open(path, encoding="utf-8") as f:
        return f.read()

'''

CARDS = '''
"""What a card is, and how a deck is read from a text file."""
from dataclasses import dataclass
from datetime import date
from typing import Optional


@dataclass(frozen=True)
class Card:
    """One flashcard. A card cannot be changed, only replaced by a new one."""
    front: str
    back: str
    box: int = 0                 # 0 means: never answered
    due: Optional[date] = None   # None means: never answered


def read_deck(text):
    """One card per line, such as: bilet | ticket. All cards are new."""
    cards = {}
    for line in text.splitlines():
        if "|" in line and not line.startswith("#"):
            front, back = (part.strip() for part in line.split("|", 1))
            cards.setdefault(front, Card(front, back))
    return list(cards.values())
'''

CLOCK = '''
"""The only file that asks the computer for the time."""
from datetime import date, datetime, timedelta

FIRST_DAY = date(1970, 1, 1)


def now():
    """This moment, together with the distance to UTC at this place."""
    return datetime.now().astimezone()


def local_day(moment):
    """The calendar day on which a moment falls."""
    seconds = int(moment.timestamp())
    return FIRST_DAY + timedelta(days=seconds // 86400)
'''

APP = '''
"""Flashcards. Run it with: python3 app.py"""
import sys

from cards import read_deck
from clock import local_day, now


def main(arguments, clock=now, deck="deck.txt", progress="progress.json"):
    with open(deck, encoding="utf-8") as f:
        cards = read_deck(f.read())
    print(f"{local_day(clock())}: the deck has {len(cards)} cards")


if __name__ == "__main__":
    main(sys.argv[1:])
'''

DECK = """
# Polish for the night train
dworzec | railway station
bilet | ticket
opóźnienie | delay
peron | platform
żółty | yellow
kawa | coffee
granica | border
dziękuję | thank you
"""

LOG = """
2026-05-04 23:50 +02:00 stored as 2026-05-04
2026-05-05 00:20 +02:00 stored as 2026-05-04
2026-05-05 02:05 +02:00 stored as 2026-05-05
2026-06-12 23:30 +01:00 stored as 2026-06-12
2026-06-13 00:45 +01:00 stored as 2026-06-12
2026-08-20 19:40 -04:00 stored as 2026-08-20
2026-08-20 20:15 -04:00 stored as 2026-08-21
"""

FINDING = """
Which lines of log.txt have the wrong day? The first line has number 1.
Write all numbers after the colon, separated by spaces.
lines:
"""


def legacy_week():
    """A forecast that somebody wrote by copying one block six times."""
    out = ['"""How many cards come back on each of the next seven days."""', "from datetime import timedelta", "", "",
           "def forecast(cards, today):", "    lines = []"]
    for i in range(7):
        test = "card.due <= day" if i == 0 else "card.due == day"
        out += ["    day = today" if i == 0 else f"    day = today + timedelta(days={i})",
                '    name = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][day.weekday()]',
                "    n = 0", "    for card in cards:", "        if card.due is not None:", f"            if {test}:",
                "                n = n + 1", "    if n == 0:", '        lines.append(name + " " + str(day) + ": 0")',
                "    elif n > 20:", '        lines.append(name + " " + str(day) + ": " + str(n) + " " + "#" * 20 + "+")',
                "    else:", '        lines.append(name + " " + str(day) + ": " + str(n) + " " + "#" * n)']
    out += ["    n = 0", "    for card in cards:", "        if card.due is not None:", "            if card.due > today + timedelta(days=6):",
            "                n = n + 1", '    lines.append("later: " + str(n))', "    return lines", ""]
    return "\n".join(out)


WEEK = legacy_week()

TESTS = '''
"""Tests for schedule.py. Every function whose name starts with test_ is run."""
from datetime import date

from cards import Card
from schedule import is_due, review

MONDAY = date(2026, 5, 4)
TUESDAY = date(2026, 5, 5)


def test_a_new_card_comes_back_tomorrow():
    after = review(Card("bilet", "ticket"), True, MONDAY)
    assert (after.box, after.due) == (1, TUESDAY)


def test_a_card_is_due_after_its_day():
    assert is_due(Card("bilet", "ticket", 1, MONDAY), TUESDAY)
'''

TRY_TESTS = '''
"""Runs test_schedule.py on your own schedule.py and on the versions in suspects."""
import importlib
import sys


def first_failure(module):
    """The name of the first test that fails for this module, or None."""
    sys.modules["schedule"] = importlib.import_module(module)
    sys.modules.pop("test_schedule", None)
    tests = importlib.import_module("test_schedule")
    for name in dir(tests):
        if name.startswith("test_"):
            try:
                getattr(tests, name)()
            except AssertionError:
                return name


if __name__ == "__main__":
    for module in ("schedule", "suspects.punctual", "suspects.gentle"):
        failed = first_failure(module)
        print(f"{module}: " + (f"caught by {failed}" if failed else "passes every test"))
'''

PUNCTUAL = '''
"""A scheduler for people who are never late."""
from dataclasses import replace
from datetime import timedelta

DAYS = [0, 1, 2, 4, 9, 21]


def review(card, right, today):
    box = min(card.box + 1, 5) if right else 1
    return replace(card, box=box, due=(card.due or today) + timedelta(days=DAYS[box]))


def is_due(card, today):
    return card.due is not None and card.due <= today
'''

GENTLE = '''
"""A scheduler that forgives mistakes."""
from dataclasses import replace
from datetime import timedelta

DAYS = [0, 1, 2, 4, 9, 21]


def review(card, right, today):
    box = min(card.box + 1, 5) if right else max(card.box - 1, 1)
    return replace(card, box=box, due=today + timedelta(days=DAYS[box]))


def is_due(card, today):
    return card.due is not None and card.due <= today
'''

SCHEDULE_DONE = '''
"""When a card comes back. No clock and no files: every function is told which day it is."""
from dataclasses import replace
from datetime import timedelta

DAYS = {1: 1, 2: 2, 3: 4, 4: 9, 5: 21}
TOP = max(DAYS)


def review(card, right, today):
    """The card after an answer on the day `today`."""
    box = min(card.box + 1, TOP) if right else 1
    return replace(card, box=box, due=today + timedelta(days=DAYS[box]))


def is_due(card, today):
    return card.due is not None and card.due <= today


def tonight(cards, today, new_limit):
    """Due cards, the most urgent first, and after them a few new ones."""
    due = sorted((card for card in cards if is_due(card, today)), key=lambda card: (card.due, card.box))
    new = [card for card in cards if card.due is None]
    return due + new[:max(new_limit, 0)]
'''

STORE_DONE = '''
"""Progress as a JSON file that a person can read."""
import json
from datetime import date

from cards import Card


class StoreError(Exception):
    """The file is there and cannot be used. It has not been changed."""


def save(path, cards):
    rows = [{"front": card.front, "back": card.back, "box": card.box, "due": card.due and card.due.isoformat()}
            for card in cards]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)


def to_card(row):
    box = row["box"]
    if type(box) is not int or not 0 <= box <= 5:
        raise ValueError(f"box {box!r} does not exist")
    due = None if row["due"] is None else date.fromisoformat(row["due"])
    return Card(row["front"], row["back"], box, due)


def load(path):
    """The saved cards. A file that is not there means that nothing was saved yet."""
    try:
        with open(path, encoding="utf-8") as f:
            return [to_card(row) for row in json.load(f)]
    except FileNotFoundError:
        return []
    except (ValueError, KeyError, TypeError) as e:
        raise StoreError(f"{path} is damaged: {e}")
'''

CLOCK_DONE = '''
"""The only file that asks the computer for the time."""
from datetime import datetime


def now():
    """This moment, together with the distance to UTC at this place."""
    return datetime.now().astimezone()


def local_day(moment):
    """The calendar day that the clock on the wall shows at a moment."""
    return moment.date()
'''

SESSION_DONE = '''
"""One evening with the cards: joins the deck, the progress and the clock."""
from dataclasses import replace

from cards import read_deck
from clock import local_day
from schedule import review, tonight
from store import load, save


class Session:
    def __init__(self, deck, progress, clock, new_limit=5):
        self.progress = progress
        self.clock = clock
        self.new_limit = new_limit
        saved = {card.front: card for card in load(progress)}
        with open(deck, encoding="utf-8") as f:
            wanted = read_deck(f.read())
        self.cards = []
        for card in wanted:
            old = saved.pop(card.front, card)
            self.cards.append(replace(old, back=card.back))
        self.resting = list(saved.values())   # progress of cards that are not in the deck now

    def today(self):
        """Asks the clock every time, because an evening can go past midnight."""
        return local_day(self.clock())

    def tonight(self):
        return tonight(self.cards, self.today(), self.new_limit)

    def answer(self, front, right):
        """Records one answer, saves it at once and returns the new card."""
        for i, card in enumerate(self.cards):
            if card.front == front:
                self.cards[i] = review(card, right, self.today())
                save(self.progress, self.cards + self.resting)
                return self.cards[i]
        raise LookupError(f"There is no card {front}.")
'''

APP_DONE = '''
"""Flashcards.

python3 app.py                 the cards for tonight
python3 app.py right bilet     you knew the card bilet
python3 app.py wrong bilet     you did not
python3 app.py week            how many cards come back in the next days
"""
import sys

from clock import now
from session import Session
from store import StoreError
from week import forecast


def main(arguments, clock=now, deck="deck.txt", progress="progress.json"):
    try:
        session = Session(deck, progress, clock)
        if arguments[:1] == ["week"]:
            for line in forecast(session.cards, session.today()):
                print(line)
        elif len(arguments) == 2 and arguments[0] in ("right", "wrong"):
            card = session.answer(arguments[1], arguments[0] == "right")
            print(f"{card.front}: box {card.box}, again on {card.due}")
        else:
            cards = session.tonight()
            print(f"cards for {session.today()}: {len(cards)}")
            for card in cards:
                print("  " + card.front)
    except (LookupError, StoreError) as problem:
        print(problem)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
'''

WEEK_DONE = '''
"""How many cards come back on each of the next days."""
from datetime import timedelta

NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
LONGEST = 20


def bar(n):
    return "#" * min(n, LONGEST) + ("+" if n > LONGEST else "")


def forecast(cards, today, days=7):
    """One line per day, and one for everything after that. Overdue cards count for today."""
    waiting = [max((card.due - today).days, 0) for card in cards if card.due is not None]
    lines = []
    for ahead in range(days):
        day = today + timedelta(days=ahead)
        n = waiting.count(ahead)
        lines.append(f"{NAMES[day.weekday()]} {day}: {n} {bar(n)}".rstrip())
    lines.append(f"later: {sum(ahead >= days for ahead in waiting)}")
    return lines
'''

TESTS_DONE = '''
"""Tests for schedule.py. Every function whose name starts with test_ is run."""
from datetime import date

from cards import Card
from schedule import is_due, review

MONDAY = date(2026, 5, 4)
TUESDAY = date(2026, 5, 5)


def after(box, right, due=MONDAY, today=MONDAY):
    card = review(Card("bilet", "ticket", box, due), right, today)
    return card.box, card.due


def test_a_new_card_comes_back_tomorrow():
    assert after(0, True, due=None) == (1, TUESDAY)


def test_a_card_is_due_after_its_day():
    assert is_due(Card("bilet", "ticket", 1, MONDAY), TUESDAY)


def test_a_card_is_due_on_its_day_and_not_before():
    assert is_due(Card("bilet", "ticket", 1, TUESDAY), TUESDAY)
    assert not is_due(Card("bilet", "ticket", 1, TUESDAY), MONDAY)


def test_a_new_card_is_never_due():
    assert not is_due(Card("bilet", "ticket"), MONDAY)


def test_each_box_has_its_number_of_days():
    assert after(1, True) == (2, date(2026, 5, 6))
    assert after(2, True) == (3, date(2026, 5, 8))
    assert after(3, True) == (4, date(2026, 5, 13))


def test_the_top_box_is_the_last_one():
    assert after(5, True) == (5, date(2026, 5, 25))


def test_a_mistake_sends_a_card_to_the_first_box():
    assert after(4, False) == (1, TUESDAY)


def test_a_late_answer_counts_from_today():
    assert after(1, True, due=date(2026, 4, 1)) == (2, date(2026, 5, 6))
'''

SOLUTION = {"schedule.py": SCHEDULE_DONE, "store.py": STORE_DONE, "clock.py": CLOCK_DONE, "session.py": SESSION_DONE,
            "app.py": APP_DONE, "week.py": WEEK_DONE, "test_schedule.py": TESTS_DONE,
            "finding.txt": FINDING.replace("lines:\n", "lines: 2 5 7\n")}


def version(**changes):
    """The reference solution with some files replaced."""
    return dict(SOLUTION, **{name.replace("_py", ".py"): body for name, body in changes.items()})


CARDS_LATER = swap(CARDS, '''    due: Optional[date] = None   # None means: never answered
''', '''    due: Optional[date] = None   # None means: never answered
    first: Optional[date] = None   # the day of the first answer, None if it is not known
''')
SCHEDULE_LATER = swap(swap(SCHEDULE_DONE, '''    return replace(card, box=box, due=today + timedelta(days=DAYS[box]))
''', '''    first = today if card.box == 0 else card.first
    return replace(card, box=box, due=today + timedelta(days=DAYS[box]), first=first)
'''), '''    """Due cards, the most urgent first, and after them a few new ones."""
''', '''    """Due cards, the most urgent first, and after them what is left of today's new cards."""
    new_limit -= sum(card.first == today for card in cards)
''')
STORE_LATER = swap(swap(swap(STORE_DONE, '''"due": card.due and card.due.isoformat()}
''', '''"due": card.due and card.due.isoformat(),
             "first": card.first and card.first.isoformat()}
'''), '''    return Card(row["front"], row["back"], box, due)
''', '''    first = row.get("first")   # files from before this field was added do not have it
    return Card(row["front"], row["back"], box, due, first and date.fromisoformat(first))
'''), '''    rows = [{"front"''', '''    rows = [{"front"''')

project(
    id="P03", kind="foundation", title="A flashcard scheduler that respects midnight", minutes=420,
    prereqs=["B02-L04", "B03-L01", "B01-L07", "E02-L04", "E03-L01"],
    story="""
    Amara is a conductor on night trains between Lisbon, Paris and Warsaw, and learns Polish in the breaks. A break is ten minutes long and often starts just before midnight. Amara wants to open a laptop and see the cards that are due tonight, no more and no less.

    Two programs failed at this. The first one counted hours: a card answered at 23:50 came back at 23:50 the next day, so at the usual time it was missing. The second one used the clock of a server far away: an answer at 00:20 was filed under the day before.

    For Amara a day is what the calendar on the wall says, wherever the train is. You build the scheduler, and you build it so that you can test midnight without staying up for it.
    """,
    constraints="""
    - A day is the local calendar day at the place where Amara is. Hours never decide whether a card is due.
    - Only `clock.py` may ask the computer for the time. Everything else is told the time or the day.
    - There is one user and one computer. Progress is one JSON file of a few thousand cards at most.
    - Each answer is saved at once. A power cut *while* saving can still damage the file. That is accepted here and becomes the subject of the task manager project.
    - Python 3.9 or newer, without extra packages.
    """,
    files={"cards.py": CARDS, "clock.py": CLOCK, "app.py": APP, "deck.txt": DECK, "log.txt": LOG, "finding.txt": FINDING, "week.py": WEEK,
           "test_schedule.py": TESTS, "try_tests.py": TRY_TESTS, "suspects/punctual.py": PUNCTUAL, "suspects/gentle.py": GENTLE},
    milestones=[
        dict(title="When does a card come back?", brief="""
        Cards live in five boxes. The higher the box, the longer a card rests. Read `cards.py` first: a `Card` has a front, a back, a box and the day on which it is due. A new card is in box 0 and has no day.

        | Box | 1 | 2 | 3 | 4 | 5 |
        |---|---|---|---|---|---|
        | Days until it is due again | 1 | 2 | 4 | 9 | 21 |

        Write two functions in a new file `schedule.py`:

        - `review(card, right, today)` returns the card after an answer. A right answer moves it one box up, and box 5 is the last one. A wrong answer moves it to box 1. The new due day is `today` plus the days of the **new** box.
        - `is_due(card, today)` is true from the due day on, also when the day is long past. A new card is never due. New cards are handed out separately in the next step.

        Some answers given on 30 March 2026:

        | Card before | Answer | Card after |
        |---|---|---|
        | new | right | box 1, due 31 March |
        | box 2 | right | box 3, due 3 April |
        | box 4 | wrong | box 1, due 31 March |
        | box 5 | right | box 5, due 20 April |

        If an answer comes late, the days still count from the day of the answer.

        `today` is a `date`, and `today + timedelta(days=4)` is a date four days later. It knows the length of every month. A `Card` is frozen, so nobody can change it by accident. `dataclasses.replace(card, box=2)` makes a new one.
        """, check=KIT + r'''
def after(box, due, right, today, want_box, want_due):
    before = card("bilet", box, due)
    given = f"a card in box {box}, due {due}, answered {'right' if right else 'wrong'} on {today}"
    return same(given, ("bilet", want_box, want_due), lambda: seen(use("schedule", "review")(before, right, day(today))))


def due(box, on, today, want):
    return same(f"a card in box {box}, due {on}, on {today}", want, lambda: bool(use("schedule", "is_due")(card("bilet", box, on), day(today))))


def untouched():
    before = card("bilet", 2, "2026-03-30")
    use("schedule", "review")(before, True, day("2026-03-30"))
    return same("a card in box 2 that was answered", ("bilet", 2, "2026-03-30"), lambda: seen(before))


check("the first answer", lambda: after(0, None, True, "2026-03-30", 1, "2026-03-31") or after(0, None, False, "2026-03-30", 1, "2026-03-31"))
check("a right answer moves one box up", lambda: after(2, "2026-03-30", True, "2026-03-30", 3, "2026-04-03")
      or after(1, "2026-03-30", True, "2026-03-30", 2, "2026-04-01") or after(3, "2026-03-30", True, "2026-03-30", 4, "2026-04-08"))
check("a wrong answer goes back to box 1", lambda: after(4, "2026-03-30", False, "2026-03-30", 1, "2026-03-31"))
check("box 5 is the last box", lambda: after(5, "2026-03-30", True, "2026-03-30", 5, "2026-04-20") or after(4, "2026-03-30", True, "2026-03-30", 5, "2026-04-20"))
check("a late answer counts from the day it is given", lambda: after(2, "2026-03-01", True, "2026-03-30", 3, "2026-04-03") or after(1, "2028-02-01", True, "2028-02-28", 2, "2028-03-01"))
check("due from its day on", lambda: due(1, "2026-03-31", "2026-03-30", False) or due(1, "2026-03-31", "2026-03-31", True) or due(1, "2026-03-31", "2026-06-01", True))
check("a new card is not due", lambda: due(0, None, "2026-03-30", False))
check("the old card stays as it was", untouched)
finish()
'''),
        dict(title="Which cards come tonight?", brief="""
        Write `tonight(cards, today, new_limit)` in `schedule.py`. It returns the list of cards in the order in which Amara will see them. A break can end at any moment, so the most urgent card comes first.

        1. All cards that are due. The one that has waited longest comes first, so the earliest due day. For the same day, the lower box comes first, because those cards are less certain. If that is equal too, the order of the deck decides.
        2. After them new cards in the order of the deck, but at most `new_limit` of them.

        For 4 May 2026 and `new_limit` 1:

        | Card | Box | Due |
        |---|---|---|
        | dworzec | 0 | none |
        | bilet | 3 | 4 May |
        | peron | 1 | 4 May |
        | kawa | 4 | 2 May |
        | granica | 2 | 5 May |
        | żółty | 0 | none |

        The answer is kawa, peron, bilet, dworzec. The card granica is not due yet, and there is room for one new card only.

        The function changes nothing, not even the order of the list it is given. The limit counts new cards only. Cards that are due always come, however many there are.
        """, check=KIT + r'''
import random


def table():
    return [card("dworzec"), card("bilet", 3, "2026-05-04"), card("peron", 1, "2026-05-04"),
            card("kawa", 4, "2026-05-02"), card("granica", 2, "2026-05-05"), card("\u017c\u00f3\u0142ty")]


def order(cards, limit, want, given):
    return same(given, want, lambda: [c.front for c in use("schedule", "tonight")(cards, day("2026-05-04"), limit)])


def limits():
    return (order(table(), 0, ["kawa", "peron", "bilet"], "the six cards of the brief and new_limit 0")
            or order(table(), 9, ["kawa", "peron", "bilet", "dworzec", "\u017c\u00f3\u0142ty"], "the six cards of the brief and new_limit 9"))


def equal():
    cards = [card(name, 2, "2026-05-01") for name in ("peron", "bilet", "kawa")]
    return order(cards, 3, ["peron", "bilet", "kawa"], "peron, bilet and kawa in this order, all in box 2 and due 2026-05-01")


def unchanged():
    cards = table()
    before = [seen(c) for c in cards]
    use("schedule", "tonight")(cards, day("2026-05-04"), 2)
    return same("a deck that was asked for tonight's cards", before, lambda: [seen(c) for c in cards])


def mixed():
    rng = random.Random(3)
    for _ in range(300):
        cards = [card(f"c{i}", *rng.choice([(0, None), (rng.randint(1, 5), f"2026-05-0{rng.randint(1, 7)}")])) for i in range(rng.randint(0, 8))]
        limit, today, want = rng.randint(0, 3), day("2026-05-04"), []
        for back in range(3, -1, -1):
            for box in range(1, 6):
                want += [c.front for c in cards if c.box == box and c.due == today - timedelta(days=back)]
        want += [c.front for c in cards if c.box == 0][:limit]
        why = order(cards, limit, want, f"the cards {[seen(c) for c in cards]} and new_limit {limit}")
        if why:
            return why


check("the six cards of the brief", lambda: order(table(), 1, ["kawa", "peron", "bilet", "dworzec"], "the six cards of the brief and new_limit 1"))
check("the limit counts new cards only", limits)
check("the order of the deck decides at the end", equal)
check("no cards at all", lambda: order([], 5, [], "an empty deck"))
check("300 mixed decks agree with a second method", mixed)
check("the deck is not changed", unchanged)
finish()
'''),
        dict(title="Progress survives the night", brief="""
        Write `store.py` with `save(path, cards)` and `load(path)`. After saving and loading, every card is equal to what it was.

        The file is JSON: a list with one object per card, always with these four names.

        ```
        [{"front": "żółty", "back": "yellow",
          "box": 1, "due": "2026-05-05"},
         {"front": "kawa", "back": "coffee",
          "box": 0, "due": null}]
        ```

        - JSON has no dates. `str(day)` gives a text such as `2026-05-05`, and `date.fromisoformat(text)` turns it back.
        - Amara sometimes repairs a typing error in this file with an editor. So `żółty` must be readable in it and not appear as `\\u017c`. The file is UTF-8.
        - If the file does not exist, nothing was saved yet. `load` returns an empty list.
        - If the file exists and makes no sense, `load` raises `StoreError`, a class that you define in `store.py`. The message contains the path. The file stays exactly as it is.

        “Makes no sense” covers a file that is not JSON, a missing name such as `due`, a day that does not exist and a box that is not a whole number from 0 to 5.

        Why not return an empty list for a damaged file? Because the next save would then replace two years of progress by nothing.
        """, check=KIT + r'''
def there_and_back(cards):
    with folder_with("") as (_, path):
        use("store", "save")(path, cards)
        return use("store", "load")(path)


def round_trip():
    cards = [card("\u017c\u00f3\u0142ty", 1, "2026-05-05", "yellow"), card("kawa", back="coffee"), card('say "hi" | \\', 5, "2028-02-29", "")]
    return (same("three cards that were saved and loaded", cards, lambda: there_and_back(cards))
            or same("an empty deck that was saved and loaded", [], lambda: there_and_back([])))


def exact_format():
    import json
    with folder_with("") as (_, path):
        use("store", "save")(path, [card("\u017c\u00f3\u0142ty", 1, "2026-05-05", "yellow"), card("kawa", back="coffee")])
        text = text_of(path)
    want = [{"front": "\u017c\u00f3\u0142ty", "back": "yellow", "box": 1, "due": "2026-05-05"}, {"front": "kawa", "back": "coffee", "box": 0, "due": None}]
    got = [{k: row.get(k, "no such name") for k in want[0]} for row in json.loads(text)]
    if got != want:
        return f"given two cards, expected the file to hold {want!r}, received {got!r}"
    if "\u017c\u00f3\u0142ty" not in text:
        return f"given the card \u017c\u00f3\u0142ty, expected its name to be readable in the file, received {text[:120]!r}"


def shorter():
    with folder_with("") as (_, path):
        use("store", "save")(path, [card(f"card number {i}") for i in range(50)])
        use("store", "save")(path, [card("kawa")])
        return same("50 cards saved, and then one card saved to the same path", [("kawa", 0, "None")], lambda: [seen(c) for c in use("store", "load")(path)])


def missing():
    with folder_with("") as (_, path):
        return same("a path where no file is", [], lambda: use("store", "load")(path))


def damaged(*texts):
    def run():
        load, error = use("store", "load"), use("store", "StoreError")
        for text in texts:
            with folder_with("", text) as (_, path):
                try:
                    got = load(path)
                except error as e:
                    if path not in str(e):
                        return f"given a file with the text {text!r}, expected the path in the message, received {str(e)!r}"
                    if text_of(path) != text:
                        return f"given a file with the text {text!r}, expected it to stay as it is, received a changed file"
                    continue
                except Exception as e:
                    return f"given a file with the text {text!r}, expected a StoreError, received {trouble(e)}"
                return f"given a file with the text {text!r}, expected a StoreError, received {got!r}"
    return run


ROW = '[{"front": "kawa", "back": "coffee", "box": %s, "due": %s}]'
check("saved cards come back equal", round_trip)
check("the format, with readable letters", exact_format)
check("a shorter list replaces a longer one", shorter)
check("no file yet", missing)
check("a file that is not JSON", damaged("", '[{"front": "kawa"', "box 3"))
check("a file with a missing name or another shape", damaged('[{"front": "kawa", "back": "coffee", "box": 1}]', "[7]", "7"))
check("a day or a box that does not exist", damaged(ROW % (1, '"2026-02-30"'), ROW % (6, '"2026-05-05"'), ROW % (-1, '"2026-05-05"'), ROW % ('"2"', '"2026-05-05"')))
finish()
'''),
        dict(title="Filed under yesterday", kind="debug", brief="""
        `clock.py` was in the project from the start. Its function `local_day(moment)` says on which calendar day a moment falls. Amara wrote down a few answers with the time on the clock at that place and the day the program stored. You find them in `log.txt`.

        Some days are wrong. Not all of them are too early.

        1. Find **all** lines with a wrong day and write their numbers into `finding.txt`.
        2. What do the wrong lines have in common, and the right ones? Say it in one sentence before you read `clock.py`.
        3. Follow the first wrong line through `local_day` with pen and paper.
        4. Repair the cause.

        A moment here is a `datetime` that knows its distance to UTC. `+02:00` means that the clock on the wall is two hours ahead of UTC, the time that computers use among themselves. The right day is the one on the wall at the place where the answer was given, not on the computer that runs the program later.
        """, check=KIT + r'''
def falls(text, offset, want):
    return same(f"{text} on a clock with {offset:+} hours to UTC", want, lambda: str(use("clock", "local_day")(moment(text, offset))))


def finding():
    import re
    lines = [x.split(":", 1)[1] for x in text_of("finding.txt").splitlines() if x.startswith("lines:")]
    got = sorted({int(n) for n in re.findall(r"\d+", lines[-1])}) if lines else []
    if got != [2, 5, 7]:
        missing, extra = [n for n in (2, 5, 7) if n not in got], [n for n in got if n not in (2, 5, 7)]
        return f"given finding.txt with the lines {got}, expected exactly the lines with a wrong day, received {len(missing)} too few and {len(extra)} too many"


def log():
    for text, offset, want in (("2026-05-04 23:50", 2, "2026-05-04"), ("2026-05-05 00:20", 2, "2026-05-05"), ("2026-05-05 02:05", 2, "2026-05-05"),
                               ("2026-06-12 23:30", 1, "2026-06-12"), ("2026-06-13 00:45", 1, "2026-06-13"),
                               ("2026-08-20 19:40", -4, "2026-08-20"), ("2026-08-20 20:15", -4, "2026-08-20")):
        why = falls(text, offset, want)
        if why:
            return why


def answer():
    today = use("clock", "local_day")(moment("2026-05-05 00:20", 2))
    return same("a new card answered right at 00:20 on 5 May in Warsaw", ("bilet", 1, "2026-05-06"), lambda: seen(use("schedule", "review")(card("bilet"), True, today)))


check("the wrong lines are named", finding)
check("every line of the log", log)
check("one minute before and at midnight", lambda: falls("2026-12-31 23:59", 1, "2026-12-31") or falls("2027-01-01 00:00", 1, "2027-01-01"))
check("far to the west and far to the east", lambda: falls("2026-03-01 00:30", 14, "2026-03-01") or falls("2026-02-28 23:30", -11, "2026-02-28") or falls("2026-07-07 00:10", 5.5, "2026-07-07"))
check("an answer after midnight counts for the new day", answer)
finish()
'''),
        dict(title="An evening that goes past midnight", brief="""
        Now the parts come together. Write a class `Session` in `session.py`:

        - `Session(deck, progress, clock, new_limit=5)` gets two paths and a clock. A clock is anything you can call to get the current moment, such as `now` from `clock.py`. In a check it is a clock that shows any time you like.
        - `session.tonight()` returns the cards for the current day.
        - `session.answer(front, right)` records an answer for the card with this front, saves the progress **at once** and returns the new card. For an unknown front it raises a `LookupError` with the message `There is no card kot.`

        Three details decide whether Amara can rely on it:

        - An evening can start at 23:55 and end at 00:10. Ask the clock each time you need the day.
        - The deck file says which cards exist and what is on their backs. The progress file says how well they are known. A new line in the deck is a new card, and a corrected back is shown at once.
        - If a card disappears from the deck, it is not shown. Its progress stays in the progress file, because the line may come back tomorrow.

        Then finish `app.py`. The function `main` keeps its four parameters. For a new deck with only `bilet` and `kawa`, on 4 May 2026:

        ```
        python3 app.py
        cards for 2026-05-04: 2
          bilet
          kawa

        python3 app.py right bilet
        bilet: box 1, again on 2026-05-05
        ```

        `python3 app.py wrong bilet` records a wrong answer in the same way. An unknown card or a damaged progress file gives one line with the message and exit status 1.
        """, check=KIT + r'''
DECK = "bilet | ticket\nkawa | coffee\nperon | platform\n"


def start(paths, clock, limit=5):
    return use("session", "Session")(paths[0], paths[1], clock, limit)


def midnight():
    clock = SetClock("2031-05-04 23:55")
    with folder_with("bilet | ticket\n") as paths:
        session = start(paths, clock)
        clock.set("2031-05-05 00:10")
        why = same("a session opened at 23:55 on 4 May 2031 and a right answer at 00:10", ("bilet", 1, "2031-05-06"), lambda: seen(session.answer("bilet", True)))
        clock.set("2031-05-06 00:01")
        return why or same("the same session one minute after the next midnight", ["bilet"], lambda: [c.front for c in session.tonight()])


def at_once():
    clock = SetClock("2026-05-04 21:00")
    with folder_with(DECK) as paths:
        first = start(paths, clock)
        first.answer("kawa", True)
        second = start(paths, clock)
        clock.set("2026-05-05 06:00")
        return same("an answer for kawa, and a second session opened on the next morning without closing the first", ["kawa", "bilet", "peron"], lambda: [c.front for c in second.tonight()])


def limit():
    with folder_with(DECK) as paths:
        return same("a deck with three new cards and new_limit 2", ["bilet", "kawa"], lambda: [c.front for c in start(paths, SetClock("2026-05-04 21:00"), 2).tonight()])


def deck_changes():
    clock = SetClock("2026-05-04 21:00")
    with folder_with(DECK) as paths:
        for front in ("bilet", "kawa", "peron"):
            start(paths, clock).answer(front, True)
        with open(paths[0], "w", encoding="utf-8") as f:
            f.write("kawa | a cup of coffee\ngranica | border\nperon | platform\n")
        clock.set("2026-05-05 21:00")
        session = start(paths, clock)
        why = same("a deck in which bilet was removed, granica added and the back of kawa corrected", [("kawa", "a cup of coffee"), ("peron", "platform"), ("granica", "border")],
                   lambda: [(c.front, c.back) for c in session.tonight()])
        session.answer("kawa", True)
        with open(paths[0], "a", encoding="utf-8") as f:
            f.write("bilet | ticket\n")
        return why or same("the line bilet put back into the deck after another answer", ["peron", "bilet", "granica"], lambda: [c.front for c in start(paths, clock).tonight()])


def unknown():
    with folder_with(DECK) as paths:
        try:
            got = start(paths, SetClock("2026-05-04 21:00")).answer("kot", True)
        except LookupError as e:
            return same("an answer for the unknown card kot", "There is no card kot.", lambda: e.args[0])
        return f"given an answer for the unknown card kot, expected a LookupError, received {got!r}"


def app(paths, *arguments):
    """Runs main and returns the printed lines and the exit status."""
    main, screen, status = use("app", "main"), io.StringIO(), 0
    with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
        try:
            main(list(arguments), clock=SetClock("2026-05-04 23:58"), deck=paths[0], progress=paths[1])
        except SystemExit as e:
            status = e.code
    return screen.getvalue().splitlines(), status


def commands():
    with folder_with("bilet | ticket\nkawa | coffee\n") as paths:
        return (same("a new deck and no arguments", (["cards for 2026-05-04: 2", "  bilet", "  kawa"], 0), lambda: app(paths))
                or same("the arguments right bilet", (["bilet: box 1, again on 2026-05-05"], 0), lambda: app(paths, "right", "bilet"))
                or same("no arguments, after bilet was answered", (["cards for 2026-05-04: 1", "  kawa"], 0), lambda: app(paths))
                or same("the arguments wrong bilet", (["bilet: box 1, again on 2026-05-05"], 0), lambda: app(paths, "wrong", "bilet"))
                or same("the arguments right kot", (["There is no card kot."], 1), lambda: app(paths, "right", "kot")))


def app_damaged():
    with folder_with("bilet | ticket\n", '[{"front": "bi') as paths:
        lines, status = app(paths, "right", "bilet")
        if len(lines) != 1 or paths[1] not in lines[0] or status != 1:
            return f"given a damaged progress file, expected one line that names the file and exit status 1, received {lines!r} and exit status {status}"
        return same("a damaged progress file after the program ran", '[{"front": "bi', lambda: text_of(paths[1]))


check("the day changes during a session", midnight)
check("an answer is saved at once", at_once)
check("the limit for new cards", limit)
check("the deck changes and the progress stays", deck_changes)
check("a card that does not exist", unknown)
check("the commands of the program", commands)
check("a damaged progress file is reported and kept", app_damaged)
finish()
'''),
        dict(title="Seven copies of one block", kind="refactor", brief="""
        `week.py` was written by somebody in a hurry. `forecast(cards, today)` returns one line for each of the next seven days and one for everything later. It works. It is also the same block seven times, and Amara now asks for a forecast of two weeks.

        Rewrite `forecast` without changing a single answer for seven days:

        - Before you touch it, compare the blocks line by line. One of them differs from the others, and that is not a mistake.
        - Save some outputs of the old version as your yardstick. Include days without cards, more than 20 cards on a day, overdue cards and new cards.
        - Then replace the blocks by one loop, in small steps.

        Afterwards the number of days is a parameter: `forecast(cards, today, days=7)`. With `days=14` there are 14 lines, and `later` counts what lies behind the last of them.

        Finally, `python3 app.py week` prints the forecast for seven days, for example:

        ```
        Mon 2026-05-04: 2 ##
        Tue 2026-05-05: 0
        Wed 2026-05-06: 1 #
        Thu 2026-05-07: 0
        Fri 2026-05-08: 0
        Sat 2026-05-09: 0
        Sun 2026-05-10: 0
        later: 1
        ```
        """, check=KIT + "OLD = '''" + WEEK.replace('"""', "'").lstrip("\n") + "'''\n" + r'''
import random

space = {}
exec(OLD, space)
TODAY = day("2026-05-04")


def decks(count, seed):
    rng = random.Random(seed)
    for _ in range(count):
        size = rng.choice([0, 1, 4, 30, 130])
        yield [card(f"c{i}", *rng.choice([(0, None)] + [(2, str(TODAY + timedelta(days=rng.randint(-3, 9))))] * 9)) for i in range(size)]


def words(cards):
    return f"a deck of {len(cards)} cards with the due days {sorted(str(c.due)[5:] for c in cards)[:12]}"


def as_before():
    f = use("week", "forecast")
    for cards in decks(150, 6):
        for shift in (0, 3):
            today = TODAY + timedelta(days=shift)
            want = space["forecast"](cards, today)
            try:
                got = list(f(cards, today))
            except Exception as e:
                return f"given {words(cards)}, expected {len(want)} lines, received {trouble(e)}"
            why = same_lines(f"{words(cards)} on {today}", want, got)
            if why:
                return why


def other_lengths(days):
    f = use("week", "forecast")
    for cards in decks(40, days):
        want, names = [], "Mon Tue Wed Thu Fri Sat Sun".split()
        dues = [c.due for c in cards if c.due]
        for i in range(days):
            d = TODAY + timedelta(days=i)
            n = sum(due == d or (i == 0 and due < d) for due in dues)
            want.append((f"{names[i % 7]} {d}: {n} " + "#" * min(n, 20) + "+" * (n > 20)).strip())
        want.append(f"later: {sum((due - TODAY).days >= days for due in dues)}")
        try:
            got = list(f(cards, TODAY, days=days))
        except Exception as e:
            return f"given {words(cards)} and days={days}, expected {len(want)} lines, received {trouble(e)}"
        why = same_lines(f"{words(cards)} and days={days}", want, got)
        if why:
            return why


def week_command():
    progress = """[{"front": "a", "back": "", "box": 1, "due": "2026-05-01"}, {"front": "b", "back": "", "box": 1, "due": "2026-05-04"},
                   {"front": "c", "back": "", "box": 2, "due": "2026-05-06"}, {"front": "d", "back": "", "box": 5, "due": "2026-05-25"}]"""
    want = ["Mon 2026-05-04: 2 ##", "Tue 2026-05-05: 0", "Wed 2026-05-06: 1 #", "Thu 2026-05-07: 0", "Fri 2026-05-08: 0", "Sat 2026-05-09: 0", "Sun 2026-05-10: 0", "later: 1"]
    main, screen = use("app", "main"), io.StringIO()
    with folder_with("a | 1\nb | 2\nc | 3\nd | 4\ne | 5\n", progress) as paths:
        with contextlib.redirect_stdout(screen):
            main(["week"], clock=SetClock("2026-05-04 12:00"), deck=paths[0], progress=paths[1])
    return same_lines("the argument week, on 2026-05-04 with two cards waiting", want, screen.getvalue().splitlines())


check("seven days as before, for 300 decks and days", as_before)
check("two weeks", lambda: other_lengths(14))
check("a single day", lambda: other_lengths(1))
check("the command week", week_command)
finish()
'''),
        dict(title="Tests for other people's schedulers", kind="tests", brief="""
        Amara's colleagues want the scheduler too, and some have written their own `schedule.py`. Your tests decide which versions are safe to use.

        Extend `test_schedule.py` so that it covers `review` and `is_due`. `python3 try_tests.py` runs it on your version and on two versions in `suspects`. Both are written with good intentions, and both break a rule from the first step.

        - Your own version passes every test. So does any other version that keeps the rules, however it is written. Test only what a card looks like afterwards.
        - The check runs three more versions that you cannot see. They differ from the rules at an edge: the day itself, the last box, the card that is still new.
        - Use fixed days such as `date(2026, 5, 4)`. A test that asks for the real date can pass today and fail tomorrow.

        Try to predict for each of your tests which wrong version it would catch. A test for which you find none may still be useful, but you should be able to say why.
        """, check=KIT + "SUSPECTS = {'punctual': r'''" + PUNCTUAL + "''', 'gentle': r'''" + GENTLE + "'''}\n" + r'''
import types

RIGHT = """
from dataclasses import replace
from datetime import date

GAPS = (None, 1, 2, 4, 9, 21)


def review(card, right, today):
    box = 1
    if right and card.box > 0:
        box = card.box + (card.box < 5)
    return replace(card, box=box, due=date.fromordinal(today.toordinal() + GAPS[box]))


def is_due(card, today):
    return bool(card.due) and not card.due > today
"""


def changed(old, new):
    assert RIGHT.count(old) == 1, old
    return RIGHT.replace(old, new)


def outcome(source):
    """Runs test_schedule.py against one version of schedule.py. Returns (number of tests, first failure)."""
    module = types.ModuleType("schedule")
    exec(compile(source, "schedule.py", "exec"), module.__dict__)
    saved = sys.modules.get("schedule")
    sys.modules["schedule"] = module
    try:
        space = {"__name__": "test_schedule"}
        exec(compile(text_of("test_schedule.py"), "test_schedule.py", "exec"), space)
        tests = [(k, v) for k, v in space.items() if k.startswith("test_") and callable(v)]
        for name, test in tests:
            try:
                test()
            except Exception as e:
                return len(tests), f"{name} failed with {type(e).__name__} {e}".strip()
        return len(tests), None
    finally:
        sys.modules.pop("schedule")
        if saved is not None:
            sys.modules["schedule"] = saved


def passes(source, given):
    def run():
        count, failure = outcome(source)
        if failure:
            return f"given {given}, expected every test to pass, received: {failure}"
        if count < 5:
            return f"given test_schedule.py, expected at least 5 tests, received {count}"
    return run


def caught(source, given):
    def run():
        if outcome(source)[1] is None:
            return f"given {given}, expected at least one failing test, received none"
    return run


check("your own version passes at least 5 tests", passes(text_of("schedule.py") if os.path.isfile("schedule.py") else "", "your own schedule.py"))
check("another correct version passes too", passes(RIGHT, "another version that keeps the rules"))
check("suspects/punctual.py is caught", caught(SUSPECTS["punctual"], "suspects/punctual.py, made for people who are never late"))
check("suspects/gentle.py is caught", caught(SUSPECTS["gentle"], "suspects/gentle.py, which forgives mistakes"))
check("a version that shows cards one day late is caught", caught(changed("not card.due > today", "card.due < today"), "a version in which a card is due only after its day"))
check("a version without a last box is caught", caught(changed("(card.box < 5)", "1").replace("9, 21)", "9, 21, 45)"), "a version in which a card can leave box 5 upwards"))
check("a version that hands out every new card is caught", caught(changed("bool(card.due) and not card.due > today", "not (card.due and card.due > today)"), "a version in which new cards are due"))
finish()
'''),
    ],
    solution=SOLUTION,
    wrong=[
        ("counts the days from the old due day, so a late card is due again at once", version(schedule_py=swap(SCHEDULE_DONE, "due=today + timedelta", "due=(card.due or today) + timedelta"))),
        ("sorts by box first and lets old cards wait", version(schedule_py=swap(SCHEDULE_DONE, "(card.due, card.box)", "(card.box, card.due)"))),
        ("treats a damaged file like a missing one", version(store_py=swap(swap(STORE_DONE, "    except FileNotFoundError:\n        return []\n", ""), '''    except (ValueError, KeyError, TypeError) as e:
        raise StoreError(f"{path} is damaged: {e}")
''', '''    except (OSError, ValueError, KeyError, TypeError):
        return []
'''))),
        ("uses the time zone of the computer that runs the program", version(clock_py=swap(CLOCK_DONE, "return moment.date()", "return moment.astimezone().date()"))),
        ("asks the clock once, when the session starts", version(session_py=swap(swap(SESSION_DONE, '''        self.new_limit = new_limit
''', '''        self.new_limit = new_limit
        self.day = local_day(clock())
'''), "return local_day(self.clock())", "return self.day"))),
        ("drops the progress of cards that are not in the deck", version(session_py=swap(SESSION_DONE, "self.cards + self.resting", "self.cards"))),
        ("forgets overdue cards in the forecast", version(week_py=swap(WEEK_DONE, "[max((card.due - today).days, 0) for", "[(card.due - today).days for"))),
        ("tests only the middle boxes on punctual days", version(test_schedule_py='''
from datetime import date

from cards import Card
from schedule import is_due, review

DAY = date(2026, 5, 4)


def test_new():
    assert review(Card("a", "b"), True, DAY).box == 1


def test_two():
    assert review(Card("a", "b", 2, DAY), True, DAY).box == 3


def test_three():
    assert review(Card("a", "b", 3, DAY), True, DAY).due == date(2026, 5, 13)


def test_wrong():
    assert review(Card("a", "b", 1, DAY), False, DAY).box == 1


def test_due():
    assert is_due(Card("a", "b", 1, DAY), date(2026, 5, 9))
''')),
    ],
    design_choices="""
    **A day or a moment?** The program stores days. That is what Amara thinks in, and summer time cannot disturb it. The price: nobody can later find out at what time an answer was given. If you ever want to learn whether Amara remembers better in the morning, you need the moment and its distance to UTC as well.

    **Who owns the clock?** Each function could ask for the time itself. That is shorter, and then every test runs on a different day. Passing `today` keeps the rules free of clocks. Passing a clock to the session costs one parameter and lets a check jump over midnight. Replacing `datetime.now` from outside during a test is a third way. It works until somebody imports it under another name.

    **One file or a database?** A JSON file is readable, easy to copy and written completely each time. For a few thousand cards that takes milliseconds. SQLite would write only what changed and survive a power cut. It would also be a file that Amara cannot repair in an editor.
    """,
    debugging="""
    - For anything with days, write down three things: the time on the wall, the distance to UTC and the day you expect. Most errors are visible at that point.
    - Try 23:59, 00:00 and 00:01. Try a place east of UTC and one west of it. An error that appears only in one of them tells you the direction.
    - If something is wrong only after a restart, look at the file. If it is wrong only before, look at what the program keeps in memory.
    - Ask which clock was used. There are three: the wall, UTC and the computer that runs the program.
    """,
    refactor="""
    Copy and paste hides differences. Before you join several blocks, lay two of them side by side and mark each difference as “meant” or “accident”. Only then is a loop the same program.

    After `week.py`, look at `app.py`. It decides what a command means, calls the session and words the answer. As long as there are four commands, this is fine. With eight you will want a table from command to function.
    """,
    extensions=[
        "Show the back of a card on request: `python3 app.py show bilet`. Then decide whether looking at the back should count as a wrong answer, and write the rule down for Amara.",
        "Let Amara change the numbers of days per box in a small settings file. What should happen to cards that already have a due day?",
        "Spread a flood. After two weeks of holiday 300 cards are due. Find a rule that shows at most 60 per evening and still never lets a card wait forever, and test the “never forever” part.",
        "Import a deck that two people edited: the same front with two different backs. Report such conflicts instead of picking one silently.",
    ],
    rubric={
        "requirements": "The six cards of the example come in the order kawa, peron, bilet, dworzec. You can say why the limit does not touch cards that are due.",
        "correctness": "All seven lines of the log give the day on the wall. An answer at 00:10 counts for the new day even if the program was opened before midnight.",
        "testing": "At least 5 tests with fixed days catch five wrong schedulers and pass on two correct ones. No test asks for the real date.",
        "design": "Only `clock.py` asks for the time. `schedule.py` has neither files nor clocks. You can swap the store without touching the rules.",
        "reliability": "A damaged file is reported and never overwritten. Each answer is on the disk before the next card. Progress of removed cards survives.",
        "performance": "You can say what one answer costs with 5,000 cards, and which part of that is writing the file.",
        "communication": "`finding.txt` lists the wrong lines. Your hand-off states in one sentence what they had in common, and names what a power cut can still break.",
    },
    maintenance=dict(brief="""
    Amara writes: “Five new cards per day, that was the plan. On Monday I opened the program in three breaks and got five new ones each time. Now I drown in reviews.”

    From now on the limit holds for the **calendar day**, no matter how often the program is started. A new card counts for the day on which it gets its first answer.

    - With a limit of 5 and three new cards answered today, `tonight()` offers two more, also after a restart.
    - Right after midnight there are five again.
    - Answering a card a second time on the same day does not use up another place.
    - Cards that are due are shown as before, whatever the limit is.

    You need to store something that was not stored before. Amara's progress file from last week does not have it, and it must still load with every box and every due day intact. The four names in the file keep their meaning, and you may add a fifth.
    """, check=KIT + r'''
DECK = "".join(f"c{i} | {i}\n" for i in range(9))


def start(paths, clock, limit=5):
    return use("session", "Session")(paths[0], paths[1], clock, limit)


def fronts(session):
    return [c.front for c in session.tonight()]


def restart():
    clock = SetClock("2026-05-04 08:00")
    with folder_with(DECK) as paths:
        for front in ("c0", "c1", "c2"):
            start(paths, clock).answer(front, True)
        clock.set("2026-05-04 23:30")
        return same("a limit of 5, three new cards answered on this day, and a new start", ["c3", "c4"], lambda: fronts(start(paths, clock)))


def next_day():
    clock = SetClock("2026-05-04 23:50")
    with folder_with(DECK) as paths:
        session = start(paths, clock)
        for front in ("c0", "c1", "c2", "c3", "c4"):
            session.answer(front, True)
        why = same("a limit of 5 and five new cards answered on this day", [], lambda: fronts(session))
        clock.set("2026-05-05 00:05")
        return why or same("the same session after midnight", ["c0", "c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"], lambda: fronts(session))


def twice():
    clock = SetClock("2026-05-04 08:00")
    with folder_with(DECK) as paths:
        for right in (False, False, True):
            start(paths, clock).answer("c0", right)
        return same("a limit of 5 and one new card answered three times on this day", ["c1", "c2", "c3", "c4"], lambda: fronts(start(paths, clock)))


def later_answers():
    clock = SetClock("2026-05-04 08:00")
    with folder_with(DECK) as paths:
        start(paths, clock).answer("c0", True)
        clock.set("2026-05-05 08:00")
        start(paths, clock).answer("c0", True)
        return same("a limit of 5 and one old card reviewed on this day", ["c1", "c2", "c3", "c4", "c5"], lambda: fronts(start(paths, clock)))


OLD = """[{"front": "c0", "back": "0", "box": 3, "due": "2026-05-08"}, {"front": "c1", "back": "1", "box": 1, "due": "2026-05-04"},
          {"front": "c2", "back": "2", "box": 0, "due": null}]"""


def old_file():
    with folder_with(DECK, OLD) as paths:
        why = same("a progress file from last week", [("c0", 3, "2026-05-08"), ("c1", 1, "2026-05-04"), ("c2", 0, "None")], lambda: [seen(c) for c in use("store", "load")(paths[1])])
        clock = SetClock("2026-05-04 08:00")
        why = why or same("that file, with c1 due today and a limit of 2", ["c1", "c2", "c3"], lambda: fronts(start(paths, clock, 2)))
        start(paths, clock).answer("c1", True)
        return why or same("that file after c1 was answered", ["c2", "c3"], lambda: fronts(start(paths, clock, 2)))


check("the limit survives a restart", restart)
check("a new day brings new cards", next_day)
check("a second answer does not use up a place", twice)
check("reviews do not use up places", later_answers)
check("a progress file without the new information", old_file)
finish()
''', solution={"cards.py": CARDS_LATER, "schedule.py": SCHEDULE_LATER, "store.py": STORE_LATER}),
    timeout=30,
)

"""P05 Route planner. Weighted graph, quickest route, closed roads, and honest answers when there is none."""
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


import copy
import random
import signal

VALLEY = {
    "Kitchen": {"Mill": 7, "Bridge": 4}, "Mill": {"Kitchen": 7, "Bridge": 2, "Church": 5, "School": 6}, "Bridge": {"Kitchen": 4, "Mill": 2},
    "Church": {"Bridge": 3, "High Farm": 12}, "School": {"Mill": 6, "High Farm": 9}, "High Farm": {"School": 9, "Church": 12, "Quarry": 4},
    "Quarry": {}, "Lake House": {"Kitchen": 10}}


def valley():
    return copy.deepcopy(VALLEY)


def all_times(roads, start):
    """Quickest times without any cleverness: improve along every road until nothing improves."""
    times, better = {start: 0}, True
    while better:
        better = False
        for a in roads:
            for b, minutes in roads[a].items():
                if a in times and times[a] + minutes < times.get(b, 10 ** 9):
                    times[b], better = times[a] + minutes, True
    return times


def random_map(rng, size):
    names = "ABCDEFGH"[:size]
    roads = {a: {} for a in names}
    for _ in range(rng.randint(0, size * 3)):
        a, b = rng.choice(names), rng.choice(names)
        if a != b:
            roads[a][b] = rng.choice([1, 1, 2, 3, 5, 9])
    return roads


def limited(seconds, call):
    """Runs the call and gives up after this much computing time, not counting time spent waiting."""
    def stop(*_):
        raise TimeoutError(f"no answer after {seconds} seconds of computing")
    signal.signal(signal.SIGVTALRM, stop)
    signal.setitimer(signal.ITIMER_VIRTUAL, seconds)
    try:
        return call()
    finally:
        signal.setitimer(signal.ITIMER_VIRTUAL, 0)


def fault_in_route(roads, start, goal, got):
    """None if `got` is a quickest route from start to goal, otherwise what is wrong with it."""
    want = all_times(roads, start).get(goal)
    if want is None or got is None:
        return None if want is None and got is None else f"expected {'None' if want is None else f'a route of {want} minutes'}, received {got!r}"
    minutes, places = got
    places = list(places)
    if places[:1] != [start] or places[-1:] != [goal]:
        return f"expected places from {start} to {goal}, received {places!r}"
    for a, b in zip(places, places[1:]):
        if b not in roads.get(a, {}):
            return f"expected only roads of the map, received {places!r}, and no road leads from {a} to {b}"
    total = sum(roads[a][b] for a, b in zip(places, places[1:]))
    if minutes != want or total != want:
        return f"expected a route of {want} minutes, received {minutes!r} minutes for {places!r}, and its roads add up to {total}"

'''

ROADS = """
# Minutes by car. A dash is a road in both directions, > is a one-way road.
Kitchen - Mill : 7
Kitchen - Bridge : 4
Bridge - Mill : 2
Mill > Church : 5
Church > Bridge : 3
Mill - School : 6
School - High Farm : 9
Church - High Farm : 12
High Farm > Quarry : 4
Lake House > Kitchen : 10
"""

BROKEN = """
# Typed on a phone in the car
Kitchen - Mill : 7

Kitchen Bridge : 4
Bridge - Mill : -2
Mill > Church
Church - Church : 3
Mill - School : nan
School -  : 9
"""

PLAN = '''
"""Plans a drive. Run it with: python3 plan.py"""
import sys


def main(arguments, map_file="roads.txt"):
    with open(map_file, encoding="utf-8") as f:
        roads = [line.strip() for line in f if ":" in line and not line.startswith("#")]
    print(f"{len(roads)} roads on the map")
    for road in roads:
        print("  " + road)


if __name__ == "__main__":
    main(sys.argv[1:])
'''

CLOSURES = '''
"""Roads that are closed today."""


def without(roads, closed):
    """The map without some roads. `closed` holds pairs of places. A pair closes both directions."""
    open_roads = dict(roads)
    for a, b in closed:
        open_roads[a].pop(b, None)
        open_roads[b].pop(a, None)
    return open_roads
'''

TEST_CLOSURES = '''
"""Tests for closures.py. Every function whose name starts with test_ is run."""
from closures import without


def test_a_closed_road_is_gone():
    roads = {"A": {"B": 5}, "B": {"A": 5}}
    assert without(roads, [("A", "B")]) == {"A": {}, "B": {}}
'''

TEST_ROUTE = '''
"""Tests for route(roads, start, goal). Every function whose name starts with test_ is run."""
from planner import route


def test_one_road():
    assert route({"A": {"B": 5}, "B": {}}, "A", "B") == (5, ["A", "B"])
'''

ROADMAP_DONE = '''
"""Reads the map: a dictionary from each place to its neighbours, with the minutes to get there."""


class MapError(ValueError):
    """The map cannot be used. `problems` holds one text for each bad line."""

    def __init__(self, problems):
        super().__init__("; ".join(problems))
        self.problems = problems


def read_road(line):
    """One line as (from, to, minutes, one-way). Raises ValueError with the reason."""
    names, colon, minutes = line.partition(":")
    sign = " > " if " > " in names else " - "
    ends = [name.strip() for name in names.split(sign)]
    if not colon or len(ends) != 2 or "" in ends:
        raise ValueError("not a road such as: Mill - Church : 5")
    minutes = minutes.strip()
    if not minutes.isdecimal() or int(minutes) < 1:
        raise ValueError(f'"{minutes}" is not a whole number of minutes from 1 on')
    if ends[0] == ends[1]:
        raise ValueError(f"{ends[0]} leads to itself")
    return ends[0], ends[1], int(minutes), sign == " > "


def load_roads(lines):
    roads = {}
    problems = []

    def add(a, b, minutes):
        known = roads[a].get(b, minutes)
        roads[a][b] = min(known, minutes)

    for number, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue
        try:
            a, b, minutes, one_way = read_road(line)
        except ValueError as problem:
            problems.append(f"line {number}: {problem}")
            continue
        roads.setdefault(a, {})
        roads.setdefault(b, {})
        add(a, b, minutes)
        if not one_way:
            add(b, a, minutes)
    if problems:
        raise MapError(problems)
    return roads
'''

PLANNER_DONE = '''
"""Quickest routes on a map with minutes."""
from heapq import heappop, heappush


class UnknownPlace(LookupError):
    """A name that is not on the map."""


def known(roads, *places):
    for place in places:
        if place not in roads:
            raise UnknownPlace(f"There is no place called {place}.")


def search(roads, start):
    """For every place that can be reached: the quickest time and the place before it."""
    known(roads, start)
    found = {start: (0, None)}
    settled = set()
    waiting = [(0, start)]
    while waiting:
        minutes, place = heappop(waiting)
        if place in settled:
            continue   # an older, slower entry for a place that is already final
        settled.add(place)
        for neighbour, extra in roads[place].items():
            arrival = minutes + extra
            if neighbour not in found or arrival < found[neighbour][0]:
                found[neighbour] = (arrival, place)
                heappush(waiting, (arrival, neighbour))
    return found


def times_from(roads, start):
    """Minutes to every place that can be reached."""
    return {place: minutes for place, (minutes, _) in search(roads, start).items()}


def quickest(roads, start, goal):
    """Minutes from start to goal, or None if no road leads there."""
    known(roads, start, goal)
    return times_from(roads, start).get(goal)


def route(roads, start, goal):
    """The pair (minutes, places) for a quickest route, or None if no road leads there."""
    known(roads, start, goal)
    found = search(roads, start)
    if goal not in found:
        return None
    places = []
    place = goal
    while place is not None:
        places.append(place)
        place = found[place][1]
    return found[goal][0], places[::-1]
'''

CLOSURES_DONE = '''
"""Roads that are closed today."""


def without(roads, closed):
    """The map without some roads. `closed` holds pairs of places. A pair closes both directions.

    The map that was given stays as it is, so the neighbours need a copy of their own.
    """
    open_roads = {place: dict(neighbours) for place, neighbours in roads.items()}
    for a, b in closed:
        open_roads[a].pop(b, None)
        open_roads[b].pop(a, None)
    return open_roads
'''

PLAN_DONE = '''
"""Plans a drive.

python3 plan.py Kitchen Church                      the quickest route
python3 plan.py Kitchen Church "Bridge - Mill"      the same while a road is closed
python3 plan.py Kitchen                             the time to every place
"""
import sys

from closures import without
from planner import known, route, times_from
from roadmap import MapError, load_roads


def closed_road(roads, text):
    """The pair of places for a text such as "Bridge - Mill". Refuses a road that is not on the map."""
    ends = [name.strip() for name in text.split(" - ")]
    if len(ends) != 2:
        raise LookupError(f'"{text}" is not a road such as: Bridge - Mill')
    a, b = ends
    known(roads, a, b)
    if b not in roads[a] and a not in roads[b]:
        raise LookupError(f"There is no road between {a} and {b}.")
    return a, b


def answer(roads, start, goal, closed=()):
    """The lines to print for one request. `closed` holds texts such as "Bridge - Mill"."""
    open_roads = without(roads, [closed_road(roads, text) for text in closed])
    found = route(open_roads, start, goal)
    if found is None:
        if route(roads, start, goal) is None:
            return [f"No road leads from {start} to {goal}."]
        return [f"{goal} cannot be reached from {start} today. Closed: {', '.join(closed)}."]
    minutes, places = found
    lines = [f"{start} to {goal}: {minutes} minutes", f"  {start} 0"]
    arrival = 0
    for a, b in zip(places, places[1:]):
        arrival += open_roads[a][b]
        lines.append(f"  {b} {arrival}")
    return lines


def table(roads, start):
    """The time to every place, the nearest first. Places without a road come last."""
    times = times_from(roads, start)
    lines = [f"from {start}:"]
    lines += [f"  {place} {times[place]}" for place in sorted(times, key=lambda place: (times[place], place))]
    lines += [f"  {place}: no road" for place in sorted(roads) if place not in times]
    return lines


def main(arguments, map_file="roads.txt"):
    arguments = arguments or ["Kitchen", "High Farm"]
    try:
        with open(map_file, encoding="utf-8") as f:
            roads = load_roads(f)
        if len(arguments) == 1:
            lines = table(roads, arguments[0])
        else:
            lines = answer(roads, arguments[0], arguments[1], arguments[2:])
    except MapError as e:
        lines, status = e.problems, 1
    except LookupError as e:
        lines, status = [str(e)], 1
    else:
        status = 0
    for line in lines:
        print(line)
    if status:
        sys.exit(status)


if __name__ == "__main__":
    main(sys.argv[1:])
'''

TEST_CLOSURES_DONE = '''
"""Tests for closures.py. Every function whose name starts with test_ is run."""
from closures import without


def test_a_closed_road_is_gone():
    roads = {"A": {"B": 5}, "B": {"A": 5}}
    assert without(roads, [("A", "B")]) == {"A": {}, "B": {}}


def test_the_map_itself_stays_as_it_is():
    roads = {"A": {"B": 5}, "B": {"A": 5}}
    without(roads, [("A", "B")])
    assert roads == {"A": {"B": 5}, "B": {"A": 5}}
'''

TEST_ROUTE_DONE = '''
"""Tests for route(roads, start, goal). Every function whose name starts with test_ is run."""
from planner import route


def test_one_road():
    assert route({"A": {"B": 5}, "B": {}}, "A", "B") == (5, ["A", "B"])


def test_a_place_seen_early_can_be_reached_faster_later():
    roads = {"A": {"B": 9, "C": 1}, "C": {"B": 1}, "B": {"D": 1}, "D": {}}
    assert route(roads, "A", "D") == (3, ["A", "C", "B", "D"])


def test_more_roads_can_be_quicker():
    roads = {"A": {"B": 9, "C": 1}, "C": {"B": 1}, "B": {}}
    assert route(roads, "A", "B") == (2, ["A", "C", "B"])


def test_a_one_way_road_does_not_lead_back():
    assert route({"A": {"B": 5}, "B": {}}, "B", "A") is None


def test_no_road_at_all():
    assert route({"A": {}, "B": {}}, "A", "B") is None


def test_already_there():
    assert route({"A": {"B": 5}, "B": {"A": 5}}, "A", "A") == (0, ["A"])


def test_two_equal_routes():
    roads = {"A": {"B": 1, "C": 1}, "B": {"D": 1}, "C": {"D": 1}, "D": {}}
    minutes, places = route(roads, "A", "D")
    assert minutes == 2
    assert places in (["A", "B", "D"], ["A", "C", "D"])
'''

SOLUTION = {"roadmap.py": ROADMAP_DONE, "planner.py": PLANNER_DONE, "closures.py": CLOSURES_DONE, "plan.py": PLAN_DONE,
            "test_closures.py": TEST_CLOSURES_DONE, "test_route.py": TEST_ROUTE_DONE}


def version(**changes):
    """The reference solution with some files replaced."""
    return dict(SOLUTION, **{name.replace("_py", ".py"): body for name, body in changes.items()})


ROADMAP_FERRY = swap(swap(swap(swap(swap(swap(ROADMAP_DONE, '''"""Reads the map: a dictionary from each place to its neighbours, with the minutes to get there."""
''', '''"""Reads the map: a dictionary from each place to its neighbours.

A neighbour that is reached only by road has its minutes. If there is a ferry, it has a tuple of
pairs (minutes, every). A road leaves every minute, so in such a tuple it is (minutes, 1).
"""


def travel(link, now):
    """Minutes from `now` until arrival, with the time spent waiting for a ferry."""
    if isinstance(link, int):
        return link
    return min(-now % every + minutes for minutes, every in link)
'''), '''    """One line as (from, to, minutes, one-way). Raises ValueError with the reason."""
    names, colon, minutes = line.partition(":")
    sign = " > " if " > " in names else " - "
''', '''    """One line as (from, to, minutes, every, one-way). Raises ValueError with the reason."""
    names, colon, minutes = line.partition(":")
    ferry = " ~ " in names
    sign = " > " if " > " in names else " ~ " if ferry else " - "
'''), '''    minutes = minutes.strip()
    if not minutes.isdecimal() or int(minutes) < 1:
        raise ValueError(f'"{minutes}" is not a whole number of minutes from 1 on')
''', '''    minutes, every = minutes.strip(), "1"
    if ferry:
        minutes, word, every = (part.strip() for part in minutes.partition(" every "))
        if not word:
            raise ValueError("not a ferry such as: Harbour ~ Island : 25 every 60")
    for number in (minutes, every):
        if not number.isdecimal() or int(number) < 1:
            raise ValueError(f'"{number}" is not a whole number of minutes from 1 on')
'''), '''int(minutes), sign == " > "''', '''int(minutes), int(every), sign == " > "'''), '''    def add(a, b, minutes):
        known = roads[a].get(b, minutes)
        roads[a][b] = min(known, minutes)
''', '''    def add(a, b, minutes, every):
        known = roads[a].get(b, ())
        if every == 1 and (known == () or isinstance(known, int)):
            roads[a][b] = min(known or minutes, minutes)
        else:
            ways = ((known, 1),) if isinstance(known, int) else known
            roads[a][b] = ways + ((minutes, every),)
'''), '''            a, b, minutes, one_way = read_road(line)
''', '''            a, b, minutes, every, one_way = read_road(line)
''').replace("add(a, b, minutes)\n", "add(a, b, minutes, every)\n").replace("add(b, a, minutes)\n", "add(b, a, minutes, every)\n")

PLANNER_FERRY = swap(swap(swap(swap(swap(PLANNER_DONE, '''from heapq import heappop, heappush
''', '''from heapq import heappop, heappush

from roadmap import travel
'''), '''def search(roads, start):
    """For every place that can be reached: the quickest time and the place before it."""
''', '''def search(roads, start, at=0):
    """For every place that can be reached: the quickest time and the place before it.

    `at` is the time of departure in minutes after midnight. Being early never hurts, because one
    can always wait. So the first time a place leaves the heap is still its best time.
    """
'''), "for neighbour, extra in roads[place].items():\n            arrival = minutes + extra", "for neighbour, link in roads[place].items():\n            arrival = minutes + travel(link, at + minutes)"),
    '''def route(roads, start, goal):
''', '''def route(roads, start, goal, at=0):
'''), '''    found = search(roads, start)
''', '''    found = search(roads, start, at)
''')

PLAN_FERRY = swap(swap(swap(swap(swap(swap(PLAN_DONE, "from roadmap import MapError, load_roads", "from roadmap import MapError, load_roads, travel"),
    '''def answer(roads, start, goal, closed=()):
''', '''def clock(text):
    """"08:50" as minutes after midnight."""
    hours, colon, minutes = text.partition(":")
    if len(hours) == len(minutes) == 2 and (hours + minutes).isdecimal() and int(hours) < 24 and int(minutes) < 60:
        return int(hours) * 60 + int(minutes)
    raise LookupError(f'"{text}" is not a time such as 08:50')


def answer(roads, start, goal, closed=(), at=0):
'''), '''    found = route(open_roads, start, goal)
''', '''    found = route(open_roads, start, goal, at)
'''), "arrival += open_roads[a][b]", "arrival += travel(open_roads[a][b], at + arrival)"), '''    arguments = arguments or ["Kitchen", "High Farm"]
    try:
''', '''    arguments = list(arguments) or ["Kitchen", "High Farm"]
    at = 0
    try:
        if "--at" in arguments:
            i = arguments.index("--at")
            at = clock(" ".join(arguments[i + 1:i + 2]))
            del arguments[i:i + 2]
'''), "arguments[1], arguments[2:])", "arguments[1], arguments[2:], at)")

project(
    id="P05", kind="foundation", title="A route planner for closed roads", minutes=600,
    prereqs=["B06-L01", "B05-L01", "B03-L08", "E02-L04", "E03-L02", "E09-L01"],
    story="""
    Leila runs a kitchen that brings warm meals to people in a mountain valley. Every morning volunteers drive to farms they have never seen, and every morning some road is closed by snow or by a fallen tree. The first question on the phone is always the same: “How do I get there now, and when will I arrive?”

    Leila knows the valley by heart and works out each detour alone. On days when Leila is ill, the meals arrive cold. The map exists as a text file that three volunteers keep up to date, with the driving time of each road in minutes.

    You build the planner that answers in Leila's place. It has to be right on days when the short way is closed. And if there is no way at all, it has to say so, and say why, before somebody drives off.
    """,
    constraints="""
    - All times are whole minutes from 1 on. A negative or missing time is an error in the map, never a guess.
    - A map with mistakes is refused as a whole. A road that is silently missing would send a driver the wrong way without a warning.
    - A closure applies to one request. The map itself is never changed by a question.
    - Maps have at most some 20,000 places. An answer takes a few seconds at most.
    - If several routes are equally quick, any of them is a correct answer.
    - Python 3.9 or newer, without extra packages. `heapq` is part of Python.
    """,
    files={"plan.py": PLAN, "roads.txt": ROADS, "broken.txt": BROKEN, "closures.py": CLOSURES, "test_closures.py": TEST_CLOSURES, "test_route.py": TEST_ROUTE},
    milestones=[
        dict(title="A map you can trust", brief="""
        Write `load_roads(lines)` in a new file `roadmap.py`. It takes lines of text, for example an open file, and returns the map as a dictionary of dictionaries: from each place to its neighbours with the minutes.

        ```
        load_roads(["Mill - School : 6",
                    "Mill > Church : 5"])
        gives {"Mill": {"School": 6, "Church": 5},
               "School": {"Mill": 6},
               "Church": {}}
        ```

        - ` - ` is a road in both directions and ` > ` leads only from left to right. The sign has a space on each side, so `Saint-Luc` and `High Farm` are ordinary names.
        - Every place that is mentioned is a key, also one from which no road leads away.
        - If two roads join the same places in the same direction, the quicker one counts.
        - Blank lines and lines that start with `#` are skipped. They count for the line number.

        If any line is wrong, there is no map. The function raises `MapError`, a class that you define in `roadmap.py` as a kind of `ValueError`. Its attribute `problems` is a list with one text for **each** bad line, so that a volunteer can repair them all at once:

        | Line | Problem |
        |---|---|
        | `Mill > Church` | `line 6: not a road such as: Mill - Church : 5` |
        | `Bridge - Mill : -2` | `line 5: "-2" is not a whole number of minutes from 1 on` |
        | `Church - Church : 3` | `line 7: Church leads to itself` |

        The line numbers are those of `broken.txt`. An empty name and a missing sign are “not a road”. The time must consist of digits, so `0`, `nan`, `1.5` and an empty time are all refused.
        """, check=KIT + "BROKEN = '''" + BROKEN.lstrip("\n") + "'''\n" + r'''
def load(*lines):
    roads = use("roadmap", "load_roads")(line for line in lines)
    return {place: dict(neighbours) for place, neighbours in roads.items()}


def problems(lines, want):
    given, load_roads, error = f"the lines {lines!r}", use("roadmap", "load_roads"), use("roadmap", "MapError")
    try:
        got = load_roads(lines)
    except error as e:
        if not isinstance(e, ValueError):
            return "given the class MapError, expected a kind of ValueError, received another kind of exception"
        return same(given, want, lambda: list(e.problems))
    except Exception as e:
        return f"given {given}, expected a MapError, received {trouble(e)}"
    return f"given {given}, expected a MapError, received the map {got!r}"


def times():
    for text in ("0", "-2", "nan", "1.5", "", "five", "1e3"):
        why = problems([f"Mill - School : {text}"], [f'line 1: "{text}" is not a whole number of minutes from 1 on'])
        if why:
            return why


def shapes():
    for line in ("Kitchen Bridge : 4", "Mill > Church", "School -  : 9", " - School : 9", "A - B - C : 3", "Mill-School : 6"):
        why = problems([line], ["line 1: not a road such as: Mill - Church : 5"])
        if why:
            return why


def broken():
    return problems(BROKEN.splitlines(), ["line 4: not a road such as: Mill - Church : 5", 'line 5: "-2" is not a whole number of minutes from 1 on',
                                          "line 6: not a road such as: Mill - Church : 5", "line 7: Church leads to itself",
                                          'line 8: "nan" is not a whole number of minutes from 1 on', "line 9: not a road such as: Mill - Church : 5"])


check("roads in both directions and one-way roads", lambda: same("the lines 'Mill - School : 6' and 'Mill > Church : 5'", {"Mill": {"School": 6, "Church": 5}, "School": {"Mill": 6}, "Church": {}},
                                                                 lambda: load("Mill - School : 6\n", "Mill > Church : 5\n")))
check("names with spaces and hyphens", lambda: same("the line 'Saint-Luc > High Farm : 12'", {"Saint-Luc": {"High Farm": 12}, "High Farm": {}}, lambda: load("Saint-Luc > High Farm : 12\n")))
check("the quicker of two roads counts", lambda: same("'A - B : 4', 'B > A : 9' and 'A > B : 3'", {"A": {"B": 3}, "B": {"A": 4}}, lambda: load("A - B : 4", "B > A : 9", "A > B : 3")))
check("comments and blank lines", lambda: same("a comment, a blank line and nothing else", {}, lambda: load("# Minutes\n", "\n")))
check("times that are refused", times)
check("lines that are not a road", shapes)
check("every bad line of broken.txt is named", broken)
finish()
'''),
        dict(title="How long does it take?", brief="""
        Write `quickest(roads, start, goal)` in a new file `planner.py`. It returns the minutes of the quickest route.

        On the supplied map the direct road from Kitchen to Mill takes 7 minutes. By way of Bridge it is 4 + 2 = 6, so the answer is 6. From Kitchen to High Farm it is 21.

        - From a place to itself it takes 0 minutes.
        - If no road leads there, the answer is `None`. From Kitchen to Lake House there is none, because that road is one-way.
        - If one of the names is not on the map, raise `UnknownPlace`, a class that you define in `planner.py` as a kind of `LookupError`. The message is `There is no place called Mil.` A typing error must not look like a missing road.

        Dijkstra's method always continues from the unfinished place with the smallest time. Be precise about when a place is finished. Seeing it for the first time is not enough, as Mill shows: it is seen with 7 and ends with 6.

        One check uses a map with 14,400 places. If you look through all unfinished places each time to find the smallest, that takes too long. A heap finds it in a few steps.
        """, check=KIT + r'''
def time(roads, start, goal, want, given):
    return same(f"{given}, from {start} to {goal}", want, lambda: use("planner", "quickest")(roads, start, goal))


def supplied():
    for goal, want in (("Mill", 6), ("Bridge", 4), ("Church", 11), ("High Farm", 21), ("Quarry", 25)):
        why = time(valley(), "Kitchen", goal, want, "the map roads.txt")
        if why:
            return why


def unknown():
    quickest, error = use("planner", "quickest"), use("planner", "UnknownPlace")
    for start, goal in (("Kitchen", "Mil"), ("Mil", "Kitchen"), ("Mil", "Mil")):
        given = f"the map roads.txt, from {start} to {goal}"
        try:
            got = quickest(valley(), start, goal)
        except error as e:
            if not isinstance(e, LookupError):
                return "given the class UnknownPlace, expected a kind of LookupError, received another kind of exception"
            why = same(given, "There is no place called Mil.", lambda: str(e))
            if why:
                return why
            continue
        except Exception as e:
            return f"given {given}, expected UnknownPlace, received {trouble(e)}"
        return f"given {given}, expected UnknownPlace, received {got!r}"


def mixed():
    rng = random.Random(41)
    for _ in range(400):
        roads = random_map(rng, rng.randint(1, 7))
        start, goal = rng.choice(list(roads)), rng.choice(list(roads))
        why = time(copy.deepcopy(roads), start, goal, all_times(roads, start).get(goal), f"the map {roads!r}")
        if why:
            return why


def large():
    rng, n = random.Random(5), 120
    roads = {(r, c): {} for r in range(n) for c in range(n)}
    for r, c in list(roads):
        for other in ((r + 1, c), (r, c + 1)):
            if other in roads:
                roads[r, c][other] = roads[other][r, c] = 2 + (r * 7 + c * 3) % 5
    # A border without obstacles makes the best time easy to know: every step along it takes 1 minute.
    for i in range(n - 1):
        for a, b in (((i, 0), (i + 1, 0)), ((n - 1, i), (n - 1, i + 1))):
            roads[a][b] = roads[b][a] = 1
    return same("a map with 14,400 places, from one corner to the opposite one", 2 * (n - 1), lambda: limited(8, lambda: use("planner", "quickest")(roads, (0, 0), (n - 1, n - 1))))


check("the supplied map", supplied)
check("no way and no distance", lambda: time(valley(), "Kitchen", "Lake House", None, "the map roads.txt") or time(valley(), "Quarry", "Kitchen", None, "the map roads.txt")
      or time(valley(), "Quarry", "Quarry", 0, "the map roads.txt"))
check("one-way roads", lambda: time(valley(), "Lake House", "Kitchen", 10, "the map roads.txt") or time(valley(), "Church", "Mill", 5, "the map roads.txt"))
check("a name that is not on the map", unknown)
check("400 small maps agree with a slow method", mixed)
check("a large map", large)
finish()
'''),
        dict(title="Which way?", brief="""
        A number does not help a driver who has never been there. Write `route(roads, start, goal)` in `planner.py`. It returns the minutes together with the list of all places on the way, first and last included:

        ```
        route(roads, "Kitchen", "High Farm")
        gives (21, ["Kitchen", "Bridge", "Mill",
                    "School", "High Farm"])
        ```

        - From a place to itself the result is `(0, ["Kitchen"])`.
        - If no road leads there, the result is `None`. For an unknown name it raises `UnknownPlace` as before.
        - If several routes are equally quick, return any of them. The check adds up the minutes of your route and accepts each quickest one.

        You do not need to store a whole route for every place. It is enough to remember for each place from where you reached it best, and to walk back from the goal.

        Routes can have thousands of places. If you walk back with a function that calls itself, find out how deep Python lets you go.
        """, check=KIT + r'''
def way(roads, start, goal, given):
    before = copy.deepcopy(roads)
    try:
        got = use("planner", "route")(roads, start, goal)
    except Missing:
        raise
    except Exception as e:
        return f"given {given}, from {start} to {goal}, expected a route, received {trouble(e)}"
    if roads != before:
        return f"given {given}, from {start} to {goal}, expected the map to stay as it is, received a changed map"
    try:
        fault = fault_in_route(before, start, goal, got)
    except Exception:
        fault = f"expected a pair of minutes and places, received {got!r}"
    return fault and f"given {given}, from {start} to {goal}, {fault}"


def example():
    return same("the map roads.txt, from Kitchen to High Farm", (21, ["Kitchen", "Bridge", "Mill", "School", "High Farm"]), lambda: (lambda r: (r[0], list(r[1])))(use("planner", "route")(valley(), "Kitchen", "High Farm")))


def every_pair():
    for start in VALLEY:
        for goal in VALLEY:
            why = way(valley(), start, goal, "the map roads.txt")
            if why:
                return why


def mixed():
    rng = random.Random(42)
    for _ in range(400):
        roads = random_map(rng, rng.randint(1, 7))
        why = way(roads, rng.choice(list(roads)), rng.choice(list(roads)), f"the map {roads!r}")
        if why:
            return why


def long_way():
    n = 5000
    roads = {i: {i + 1: 1} for i in range(n)}
    roads[n] = {}
    return same("5,001 places in a row, from the first to the last", (n, n + 1, [0, 1, 2]), lambda: (lambda r: (r[0], len(r[1]), list(r[1])[:3]))(use("planner", "route")(roads, 0, n)))


def unknown():
    route, error = use("planner", "route"), use("planner", "UnknownPlace")
    try:
        got = route(valley(), "Kitchen", "Mil")
    except error as e:
        return same("the map roads.txt, from Kitchen to Mil", "There is no place called Mil.", lambda: str(e))
    return f"given the map roads.txt, from Kitchen to Mil, expected UnknownPlace, received {got!r}"


check("the example", example)
check("already there, and no way there", lambda: same("the map roads.txt, from Kitchen to Kitchen", (0, ["Kitchen"]), lambda: (lambda r: (r[0], list(r[1])))(use("planner", "route")(valley(), "Kitchen", "Kitchen")))
      or same("the map roads.txt, from Quarry to Kitchen", None, lambda: use("planner", "route")(valley(), "Quarry", "Kitchen")))
check("every pair of places on the supplied map", every_pair)
check("400 small maps", mixed)
check("a route with 5,001 places", long_way)
check("a name that is not on the map", unknown)
finish()
'''),
        dict(title="The road that stayed closed", kind="debug", brief="""
        `closures.py` was in the project from the start. `without(roads, closed)` returns the map without the closed roads, and it was used by a small tool that stays open all day. Leila reports:

        “At nine I asked for Kitchen to School with the road *Mill - School* closed. The detour was right. At ten the road was free again, and I asked without any closure. I got the detour once more. After a restart everything was fine.”

        1. Write down what must be the same at nine and at ten, and what must differ.
        2. Do in a few lines what Leila did, and print the map before and after each step. Look for the first step after which something is different that should not be.
        3. Write a test into `test_closures.py` that shows the fault. It must fail with the supplied `closures.py`.
        4. Repair the cause.

        The supplied test passes with the faulty code. It looks at what the function returns, and not at what else it does.

        Afterwards: `without` changes nothing that it was given. A pair still closes both directions, also for a one-way road and in whichever order the names are written.
        """, check=KIT + "FAULTY = '''" + CLOSURES.replace('"""', '"').lstrip("\n") + "'''\n" + r'''
import types

REPAIRED = FAULTY.replace("dict(roads)", "{a: {b: m for b, m in near.items()} for a, near in roads.items()}")


def closed(*pairs):
    return use("closures", "without")(valley(), list(pairs))


def again():
    without, route = use("closures", "without"), use("planner", "route")
    roads = valley()
    nine = route(without(roads, [("Mill", "School")]), "Kitchen", "School")
    ten = route(roads, "Kitchen", "School")
    return (same("Kitchen to School with Mill - School closed", 32, lambda: nine[0])
            or same("Kitchen to School without a closure, asked right afterwards", (12, ["Kitchen", "Bridge", "Mill", "School"]), lambda: (ten[0], list(ten[1]))))


def untouched():
    roads = valley()
    result = use("closures", "without")(roads, [("Mill", "School"), ("Kitchen", "Bridge")])
    why = same("the map roads.txt, after two roads were closed for one request", VALLEY, lambda: roads)
    result["Quarry"]["Kitchen"] = 1
    result["Church"].clear()
    return why or same("the map roads.txt, after somebody changed the map that was returned", VALLEY, lambda: roads)


def both_ways():
    for pair in (("Mill", "School"), ("School", "Mill"), ("Mill", "Church"), ("Church", "Mill")):
        want = {a: {b: m for b, m in near.items() if {a, b} != set(pair)} for a, near in VALLEY.items()}
        why = same(f"the map roads.txt with {pair[0]} - {pair[1]} closed", want, lambda: closed(pair))
        if why:
            return why


def outcome(source):
    module = types.ModuleType("closures")
    exec(compile(source, "closures.py", "exec"), module.__dict__)
    saved = sys.modules.get("closures")
    sys.modules["closures"] = module
    try:
        space = {"__name__": "test_closures"}
        with open("test_closures.py", encoding="utf-8") as f:
            exec(compile(f.read(), "test_closures.py", "exec"), space)
        for name, test in list(space.items()):
            if name.startswith("test_") and callable(test):
                try:
                    test()
                except Exception as e:
                    return f"{name} failed with {type(e).__name__} {e}".strip()
    finally:
        sys.modules.pop("closures")
        if saved is not None:
            sys.modules["closures"] = saved


def shows():
    if outcome(FAULTY) is None:
        return "given the supplied closures.py with its fault, expected at least one failing test in test_closures.py, received none"


def quiet():
    for given, source in (("another repaired closures.py", REPAIRED), ("your own closures.py", open("closures.py", encoding="utf-8").read())):
        failure = outcome(source)
        if failure:
            return f"given {given}, expected every test to pass, received: {failure}"


check("nine o'clock and ten o'clock", again)
check("the map that was given stays as it is", untouched)
check("a closure works in both directions", both_ways)
check("no closure at all", lambda: same("the map roads.txt and an empty list", VALLEY, lambda: closed()))
check("your test shows the fault", shows)
check("your test passes after a repair", quiet)
finish()
'''),
        dict(title="An answer for the phone", brief="""
        Now `plan.py` becomes the tool that a volunteer uses. Write `answer(roads, start, goal, closed=())`. It returns the lines to print. The closed roads are texts such as `"Mill - School"`. `main(arguments, map_file="roads.txt")` keeps its two parameters. It takes the start, the goal and any number of closed roads:

        ```
        python3 plan.py Kitchen "High Farm"
        Kitchen to High Farm: 21 minutes
          Kitchen 0
          Bridge 4
          Mill 6
          School 12
          High Farm 21
        ```

        Behind each place stands the time of arrival, counted from the start. With `"Mill - School"` as a third argument the way leads over Church and takes 23 minutes.

        Three situations look alike and need different answers:

        | Situation | Answer |
        |---|---|
        | No road, even on a good day | `No road leads from Kitchen to Lake House.` |
        | No road because of the closures | `High Farm cannot be reached from Kitchen today. Closed: Mill - School, Church - High Farm.` |
        | A name that is not on the map | `There is no place called Mil.` |

        The closed roads are listed as they were typed, in the same order. The first two are honest answers, so the exit status is 0. The third is a mistake in the question, and the exit status is 1. So are these:

        - A closed road that is not on the map: `There is no road between Kitchen and Church.` If this were ignored, a typing error would send somebody into the snow.
        - A closure without ` - `: `"Mill" is not a road such as: Bridge - Mill`
        - A map with mistakes: its problems, one per line, and nothing else.

        `answer` raises a `LookupError` with the message for an unknown name, an unknown road and a text that is not a road. `main` prints it. Without any argument the program answers for Kitchen and High Farm.
        """, check=KIT + "ROADS = '''" + ROADS.lstrip("\n") + "'''\nBROKEN = '''" + BROKEN.lstrip("\n") + "'''\n" + r'''
FIRST = ["Kitchen to High Farm: 21 minutes", "  Kitchen 0", "  Bridge 4", "  Mill 6", "  School 12", "  High Farm 21"]
DETOUR = ["Kitchen to High Farm: 23 minutes", "  Kitchen 0", "  Bridge 4", "  Mill 6", "  Church 11", "  High Farm 23"]


def run(*arguments, text=ROADS):
    """Runs main. Returns the printed lines and the exit status."""
    main, screen, status = use("plan", "main"), io.StringIO(), 0
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "map.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
            try:
                main(list(arguments), map_file=path)
            except SystemExit as e:
                status = e.code or 0
    return screen.getvalue().splitlines(), status


def printed(want, status, *arguments):
    return same(f"the arguments {list(arguments)!r}", (want, status), lambda: run(*arguments))


def lines():
    answer = use("plan", "answer")
    return (same("the map roads.txt, Kitchen to High Farm and nothing closed", FIRST, lambda: list(answer(valley(), "Kitchen", "High Farm")))
            or same("the same with Mill - School closed", DETOUR, lambda: list(answer(valley(), "Kitchen", "High Farm", ["Mill - School"])))
            or same("the map roads.txt, Mill to Mill", ["Mill to Mill: 0 minutes", "  Mill 0"], lambda: list(answer(valley(), "Mill", "Mill"))))


def cut_off():
    return (printed(["High Farm cannot be reached from Kitchen today. Closed: Mill - School, Church - High Farm."], 0, "Kitchen", "High Farm", "Mill - School", "Church - High Farm")
            or printed(["No road leads from Kitchen to Lake House."], 0, "Kitchen", "Lake House")
            or printed(["No road leads from Kitchen to Lake House."], 0, "Kitchen", "Lake House", "Mill - School"))


def mistakes():
    answer = use("plan", "answer")
    for goal, closed, want in (("Mil", [], "There is no place called Mil."), ("Mill", ["Kitchen - Church"], "There is no road between Kitchen and Church."), ("Mill", ["Mill"], '"Mill" is not a road such as: Bridge - Mill')):
        given = f"answer for Kitchen, {goal} and the closed roads {closed}"
        try:
            got = answer(valley(), "Kitchen", goal, closed)
        except LookupError as e:
            why = same(given, want, lambda: str(e))
            if why:
                return why
            continue
        return f"given {given}, expected a LookupError, received {got!r}"
    return (printed(["There is no place called Mil."], 1, "Kitchen", "Mil") or printed(["There is no place called Mil."], 1, "Kitchen", "Church", "Mil - School")
            or printed(["There is no road between Kitchen and Church."], 1, "Kitchen", "Mill", "Kitchen - Church")
            or printed(['"Mill" is not a road such as: Bridge - Mill'], 1, "Kitchen", "Church", "Mill"))


def one_way():
    return printed(["Kitchen to Church: 33 minutes", "  Kitchen 0", "  Bridge 4", "  Mill 6", "  School 12", "  High Farm 21", "  Church 33"], 0, "Kitchen", "Church", "Church - Mill")


def bad_map():
    want = ["line 4: not a road such as: Mill - Church : 5", 'line 5: "-2" is not a whole number of minutes from 1 on', "line 6: not a road such as: Mill - Church : 5",
            "line 7: Church leads to itself", 'line 8: "nan" is not a whole number of minutes from 1 on', "line 9: not a road such as: Mill - Church : 5"]
    return same("the map broken.txt, Kitchen to Mill", (want, 1), lambda: run("Kitchen", "Mill", text=BROKEN))


check("answer returns the lines", lines)
check("the program prints a route", lambda: printed(FIRST, 0, "Kitchen", "High Farm") or printed(DETOUR, 0, "Kitchen", "High Farm", "School - Mill") or printed(FIRST, 0))
check("no road, or no road today", cut_off)
check("a one-way road can be closed too", one_way)
check("mistakes in the question", mistakes)
check("a map with mistakes gives no route", bad_map)
finish()
'''),
        dict(title="One search is enough", kind="refactor", brief="""
        `quickest` and `route` probably contain the same search twice. Leila would now also like a list with the times to *all* places. A third copy would be the easy way and the wrong one.

        Put the search into one function of its own. `quickest` and `route` use it, and all their answers stay as they are. Any quickest route is still fine.

        Then write `times_from(roads, start)` in `planner.py`. It returns a dictionary from every place that can be reached to its minutes. The start itself is in it with 0. Places that cannot be reached are missing. An unknown start raises `UnknownPlace`.

        A single search already knows all these times. So `times_from` must not start one search per goal. The check counts how often you ask the map for the neighbours of a place, and allows 4 times per place on average.

        With one argument, the program prints the list. The nearest place comes first, equal times are in alphabetical order, and places without a road come last:

        ```
        python3 plan.py Kitchen
        from Kitchen:
          Kitchen 0
          Bridge 4
          Mill 6
          Church 11
          School 12
          High Farm 21
          Quarry 25
          Lake House: no road
        ```
        """, check=KIT + "ROADS = '''" + ROADS.lstrip("\n") + "'''\n" + r'''
class CountingMap(dict):
    """A map that counts how often somebody asks for the neighbours of a place."""
    asked = 0

    def __getitem__(self, place):
        self.asked += 1
        return dict.__getitem__(self, place)

    def get(self, place, other=None):
        self.asked += 1
        return dict.get(self, place, other)

    def items(self):
        self.asked += len(self)
        return dict.items(self)


def all_goals():
    times_from, rng = use("planner", "times_from"), random.Random(43)
    for _ in range(300):
        roads = random_map(rng, rng.randint(1, 8))
        start = rng.choice(list(roads))
        why = same(f"the map {roads!r} and the start {start}", all_times(roads, start), lambda: dict(times_from(roads, start)))
        if why:
            return why


def as_before():
    quickest, route, rng = use("planner", "quickest"), use("planner", "route"), random.Random(44)
    for _ in range(300):
        roads = random_map(rng, rng.randint(1, 7))
        start, goal = rng.choice(list(roads)), rng.choice(list(roads))
        given = f"the map {roads!r}, from {start} to {goal}"
        why = same(given, all_times(roads, start).get(goal), lambda: quickest(roads, start, goal))
        fault = fault_in_route(roads, start, goal, route(roads, start, goal))
        if why or fault:
            return why or f"given {given}, {fault}"


def counted():
    n = 400
    roads = CountingMap({i: {j: 1 + (i * 7 + j) % 9 for j in (i - 1, i + 1, (i * 13) % n) if 0 <= j < n and j != i} for i in range(n)})
    want = all_times(dict(roads), 0)
    roads.asked = 0
    got = dict(use("planner", "times_from")(roads, 0))
    if got != want:
        return f"given a map with {n} places, expected {len(want)} correct times, received {sum(got.get(p) == t for p, t in want.items())}"
    if roads.asked > 4 * n:
        return f"given a map with {n} places, expected at most {4 * n} questions for neighbours, received {roads.asked}"


def unknown():
    times_from, error = use("planner", "times_from"), use("planner", "UnknownPlace")
    try:
        got = times_from(valley(), "Mil")
    except error as e:
        return same("the start Mil", "There is no place called Mil.", lambda: str(e))
    return f"given the start Mil, expected UnknownPlace, received {got!r}"


def printed(text, *arguments):
    screen = io.StringIO()
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "map.txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        with contextlib.redirect_stdout(screen):
            use("plan", "main")(list(arguments), map_file=path)
    return screen.getvalue().splitlines()


check("times to all places, for 300 maps", all_goals)
check("quickest and route answer as before", as_before)
check("one search and not one per goal", counted)
check("a start that is not on the map", unknown)
check("the printed list", lambda: same_lines("the argument Kitchen", ["from Kitchen:", "  Kitchen 0", "  Bridge 4", "  Mill 6", "  Church 11", "  School 12", "  High Farm 21", "  Quarry 25", "  Lake House: no road"], printed(ROADS, "Kitchen")))
check("equal times in alphabetical order", lambda: same_lines("the map 'B - C : 2', 'B - A : 2', 'E > D : 1' and the argument B", ["from B:", "  B 0", "  A 2", "  C 2", "  D: no road", "  E: no road"], printed("B - C : 2\nB - A : 2\nE > D : 1\n", "B")))
finish()
'''),
        dict(title="Tests that send no driver into the snow", kind="tests", brief="""
        Other valleys want to use the planner and bring their own `route` function. Before they get your map, their program must pass your tests in `test_route.py`.

        Complaints from last winter, each about a different program:

        1. “It called a route final as soon as it had seen the place once. There was a quicker one.”
        2. “It chose the route with the fewest roads and not the one with the fewest minutes.”
        3. “It sent me up a one-way road in the wrong direction.”
        4. “There is no road to the lake house. The program did not say `None`, it gave me an empty route.”
        5. “I was already there, and it told me that there is no way.”

        Write at least 6 tests that together catch all five. Draw a map with three or four places for each complaint. The smaller the map, the clearer the test.

        Your tests must also pass on a correct program that differs from yours. It makes another choice when two routes are equally quick. So wherever your map has two quickest routes, the test has to accept both. One of your tests should have such a map on purpose.
        """, check=KIT + r'''
import types

RIGHT = """
class UnknownPlace(LookupError):
    pass


def route(roads, start, goal):
    for place in (start, goal):
        if place not in roads:
            raise UnknownPlace(f"There is no place called {place}.")
    open_places, final = {start: (0, [start])}, {}
    while open_places:
        place = min(sorted(open_places, reverse=True), key=lambda p: open_places[p][0])
        minutes, places = final[place] = open_places.pop(place)
        for other, extra in roads[place].items():
            if other not in final and (other not in open_places or minutes + extra < open_places[other][0]):
                open_places[other] = (minutes + extra, places + [other])
    return final.get(goal)
"""


def changed(*pairs):
    source = RIGHT
    for old, new in pairs:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    return source


FAULTY = [
    ("a program that is final too early", changed(("(other not in open_places or minutes + extra < open_places[other][0])", "other not in open_places")), "a program that never improves a place it has seen (complaint 1)"),
    ("a program that counts roads", changed(("key=lambda p: open_places[p][0]", "key=lambda p: len(open_places[p][1])"), ("minutes + extra < open_places[other][0]", "len(places) < len(open_places[other][1]) - 1")), "a program that prefers few roads (complaint 2)"),
    ("a program that ignores one-way signs", changed(("    open_places, final", "    roads = {a: {**{b: roads[b][a] for b in roads if a in roads[b]}, **roads[a]} for a in roads}\n    open_places, final")), "a program that drives through one-way roads in both directions (complaint 3)"),
    ("a program with an empty route", changed(("return final.get(goal)", "return final.get(goal, (0, []))")), "a program that returns (0, []) if there is no way (complaint 4)"),
    ("a program that is lost at the goal", changed(("return final.get(goal)", "return final.get(goal) if start != goal else None")), "a program that returns None if start and goal are the same (complaint 5)"),
]


def outcome(source):
    """Runs test_route.py against one version of planner.py. Returns (number of tests, first failure)."""
    module = types.ModuleType("planner")
    exec(compile(source, "planner.py", "exec"), module.__dict__)
    saved = sys.modules.get("planner")
    sys.modules["planner"] = module
    try:
        space = {"__name__": "test_route"}
        with open("test_route.py", encoding="utf-8") as f:
            exec(compile(f.read(), "test_route.py", "exec"), space)
        tests = [(k, v) for k, v in space.items() if k.startswith("test_") and callable(v)]
        for name, test in tests:
            try:
                test()
            except Exception as e:
                return len(tests), f"{name} failed with {type(e).__name__} {e}".strip()
        return len(tests), None
    finally:
        sys.modules.pop("planner")
        if saved is not None:
            sys.modules["planner"] = saved


def own():
    if not os.path.isfile("planner.py"):
        raise Missing("given the project folder, expected a file planner.py, received no such file")
    with open("planner.py", encoding="utf-8") as f:
        count, failure = outcome(f.read())
    if failure:
        return f"given your own planner.py, expected every test to pass, received: {failure}"
    if count < 6:
        return f"given test_route.py, expected at least 6 tests, received {count}"


def fair():
    failure = outcome(RIGHT)[1] or outcome(changed((", reverse=True", "")))[1]
    if failure:
        return f"given a correct program that chooses differently between equal routes, expected every test to pass, received: {failure}"


def caught(source, given):
    def run():
        if outcome(source)[1] is None:
            return f"given {given}, expected at least one failing test, received none"
    return run


check("your own planner passes at least 6 tests", own)
check("another correct program passes too", fair)
for name, source, given in FAULTY:
    check(name + " is caught", caught(source, given))
finish()
'''),
    ],
    solution=SOLUTION,
    wrong=[
        ("lets the last of two roads win", version(roadmap_py=swap(ROADMAP_DONE, "roads[a][b] = min(known, minutes)", "roads[a][b] = minutes").replace("        known = roads[a].get(b, minutes)\n", ""))),
        ("treats a place as final when it is first seen", version(planner_py=swap(PLANNER_DONE, "if neighbour not in found or arrival < found[neighbour][0]:", "if neighbour not in found:"))),
        ("walks back with a function that calls itself", version(planner_py=swap(PLANNER_DONE, '''    places = []
    place = goal
    while place is not None:
        places.append(place)
        place = found[place][1]
    return found[goal][0], places[::-1]
''', '''
    def back(place):
        return [] if place is None else back(found[place][1]) + [place]

    return found[goal][0], back(goal)
'''))),
        ("copies only the outer dictionary", version(closures_py=CLOSURES)),
        ("closes a road in one direction only", version(closures_py=swap(CLOSURES_DONE, "        open_roads[b].pop(a, None)\n", ""))),
        ("does not say that a closure is the reason", version(plan_py=swap(PLAN_DONE, "if route(roads, start, goal) is None:", "if True:"))),
        ("ignores a closed road that is not on the map", version(plan_py=swap(PLAN_DONE, '''    if b not in roads[a] and a not in roads[b]:
        raise LookupError(f"There is no road between {a} and {b}.")
''', ""))),
        ("starts one search per goal", version(planner_py=swap(PLANNER_DONE, '''    return {place: minutes for place, (minutes, _) in search(roads, start).items()}
''', '''    known(roads, start)
    times = {goal: search(roads, start).get(goal) for goal in roads}
    return {goal: found[0] for goal, found in times.items() if found}
'''))),
        ("insists on one of two equal routes", version(test_route_py=swap(TEST_ROUTE_DONE, 'places in (["A", "B", "D"], ["A", "C", "D"])', 'places == ["A", "B", "D"]'))),
    ],
    design_choices="""
    **Refuse the map or skip the bad line?** In the expense project a bad line was skipped and reported. Here the whole map is refused. A sum that lacks one receipt is a bit too small, and the report says so. A map that lacks one road gives a confident, wrong answer to somebody who never sees the report. The price is that one typing error stops everybody until it is repaired.

    **A new map per closure, or a list of forbidden roads?** Copying the map is easy to get right, and it costs work for every road at each request. The other way is to hand the closed roads to the search and skip them there. That is faster for large maps and mixes two ideas in one function. For a valley the copy is fine.

    **Search from the start, or stop at the goal?** A search that stops as soon as the goal is final does less work for near goals. A search that runs to the end answers every goal at once. With one function for both, `quickest` does more than it needs. If that ever matters, an optional goal is a small addition.
    """,
    debugging="""
    - Draw the map with three or four places. If the fault is still there, you can follow the search by hand.
    - For a wrong time, write down in which order places become final, and with which time. The times must never go down.
    - If the second question gets a wrong answer and the first does not, something was changed in between. Compare the data before and after the first call.
    - `a is b` tells you whether two names mean the same object.
    - A route that looks strange can still be right. Add up its minutes before you search for a fault.
    """,
    refactor="""
    Two functions that share twenty lines will be repaired in one place and forgotten in the other. After this step, a change to the search is a change in one function.

    Do it in this order. First make both copies equal, line by line, while the checks still pass. Then move the common part out. Then use it in one caller, run the checks, and only then in the other.

    A next candidate is `main`. It understands the arguments, reads a file, chooses between two kinds of output and handles errors.
    """,
    extensions=[
        "Close whole places, for example a village with a street festival. Decide what happens if the start itself is closed.",
        "Visit several farms in one tour and return to the kitchen. For up to 8 farms, trying every order is possible. Find out from which number on it is not.",
        "Show the second-best route as well, one that differs in at least one road, so that Leila has an answer ready if the first road closes during the day.",
        "Give each road an uncertainty, such as 6 to 11 minutes, and plan for the worst case. Show Leila an example in which the two plans differ.",
    ],
    rubric={
        "requirements": "Kitchen to High Farm gives 21 minutes, with a closure 23. You can name the three situations without a route and say why each needs its own sentence.",
        "correctness": "400 random maps agree with the slow method. You can say when a place is final, and why that needs times that are not negative.",
        "testing": "At least 6 tests on tiny maps catch all five faulty planners and accept both choices between equal routes. The test for the closure fails on the old code.",
        "design": "There is one search. Reading, searching, closing and wording are separate files, and none of them knows how another works.",
        "reliability": "A question never changes the map. A mistake in the map or in a name is reported and never turned into a route.",
        "performance": "The large map is answered well within the limit. You can say what the heap saves compared with looking through all open places.",
        "communication": "Your hand-off explains to Leila why the road stayed closed, without the word “dictionary”, and says what a volunteer must do when the map is refused.",
    },
    maintenance=dict(brief="""
    In spring the kitchen also delivers to an island. Leila writes: “The ferry takes 25 minutes, but it only leaves on the hour. Whether it is worth it depends on when you start.”

    The map gets a third kind of line:

    ```
    Harbour ~ Island : 25 every 60
    ```

    This ferry runs in both directions. It leaves on both sides whenever the minutes since midnight can be divided by 60, and takes 25 minutes. Whoever arrives earlier waits.

    - `route(roads, start, goal, at=0)` gets the time of departure in minutes after midnight. The minutes in the answer run from the departure and include all waiting. Departures go on after midnight in the same rhythm.
    - Between two places there can be a road **and** a ferry, or two ferries. Which one is quicker depends on the time of arrival there.
    - `python3 plan.py Kitchen Island --at 08:50` sets the time on the command line. `--at` and the time come last. Without it the start is at 00:00.
    - `"8.50" is not a time such as 08:50` is printed for a time that is none, with exit status 1.
    - A ferry line without `every` gives the problem `not a ferry such as: Harbour ~ Island : 25 every 60`. Both numbers must be whole and at least 1, with the same message as for a road.
    - A closure such as `"Harbour - Island"` stops the ferry as well. Maps without a ferry work as before, and how you store a ferry is your decision.

    Before you change the search, ask whether it is still right. A place is final as soon as it has the smallest time. Can it ever pay to arrive somewhere later?
    """, check=KIT + r'''
MAP = ["Kitchen - Harbour : 8", "Harbour ~ Island : 25 every 60", "Island > Lighthouse : 5"]


def way(lines, start, goal, at, minutes, places):
    def call():
        found = use("planner", "route")(use("roadmap", "load_roads")(lines), start, goal, at=at)
        return found and (found[0], list(found[1]))
    return same(f"the lines {lines!r}, from {start} to {goal} at minute {at}", (minutes, places), call)


def waiting():
    tour = ["Kitchen", "Harbour", "Island", "Lighthouse"]
    return (way(MAP, "Kitchen", "Lighthouse", 530, 40, tour) or way(MAP, "Kitchen", "Lighthouse", 532, 38, tour) or way(MAP, "Kitchen", "Lighthouse", 533, 97, tour)
            or way(MAP, "Island", "Kitchen", 0, 33, ["Island", "Harbour", "Kitchen"]) or way(MAP, "Kitchen", "Island", 1435, 90, tour[:3]))


def both():
    lines = ["A - B : 50", "A ~ B : 10 every 60", "A ~ B : 20 every 45"]
    return way(lines, "A", "B", 0, 10, ["A", "B"]) or way(lines, "A", "B", 1, 50, ["A", "B"]) or way(lines, "A", "B", 40, 25, ["A", "B"]) or way(lines[::-1], "B", "A", 61, 49, ["B", "A"])


def slow(links, start, at):
    """Improves arrival times along every link until nothing improves."""
    times, better = {start: at}, True
    while better:
        better = False
        for a, b, minutes, every in links:
            for x, y in ((a, b), (b, a)):
                if x in times:
                    leave = times[x]
                    while leave % every:
                        leave += 1
                    if leave + minutes < times.get(y, 10 ** 9):
                        times[y], better = leave + minutes, True
    return {place: time - at for place, time in times.items()}


def mixed():
    rng = random.Random(45)
    route, load_roads = use("planner", "route"), use("roadmap", "load_roads")
    for _ in range(300):
        links = [(*rng.sample("ABCDE", 2), rng.randint(1, 12), rng.choice([1, 1, 5, 7, 12])) for _ in range(rng.randint(1, 8))]
        lines = [f"{a} - {b} : {m}" if e == 1 else f"{a} ~ {b} : {m} every {e}" for a, b, m, e in links]
        start, at = links[0][0], rng.randint(0, 30)
        goal = rng.choice(sorted({p for link in links for p in link[:2]}))
        why = same(f"the lines {lines!r}, from {start} to {goal} at minute {at}", slow(links, start, at).get(goal), lambda: (route(load_roads(lines), start, goal, at=at) or [None])[0])
        if why:
            return why


def program():
    main = use("plan", "main")

    def run(*arguments):
        screen, status = io.StringIO(), 0
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "map.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(MAP) + "\n")
            with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
                try:
                    main(list(arguments), map_file=path)
                except SystemExit as e:
                    status = e.code or 0
        return screen.getvalue().splitlines(), status
    for arguments, want in (
            (("Kitchen", "Island", "--at", "08:50"), (["Kitchen to Island: 35 minutes", "  Kitchen 0", "  Harbour 8", "  Island 35"], 0)),
            (("Kitchen", "Island"), (["Kitchen to Island: 85 minutes", "  Kitchen 0", "  Harbour 8", "  Island 85"], 0)),
            (("Kitchen", "Island", "Harbour - Island", "--at", "08:50"), (["Island cannot be reached from Kitchen today. Closed: Harbour - Island."], 0)),
            (("Kitchen", "Island", "--at", "8.50"), (['"8.50" is not a time such as 08:50'], 1))):
        why = same(f"the arguments {list(arguments)!r}", want, lambda: run(*arguments))
        if why:
            return why


def bad_lines():
    lines = ["A ~ B : 25", "A ~ B : 25 every 0", "A ~ B : x every 60", "A ~ A : 5 every 60"]
    want = ["line 1: not a ferry such as: Harbour ~ Island : 25 every 60", 'line 2: "0" is not a whole number of minutes from 1 on', 'line 3: "x" is not a whole number of minutes from 1 on', "line 4: A leads to itself"]
    load_roads, error = use("roadmap", "load_roads"), use("roadmap", "MapError")
    try:
        got = load_roads(lines)
    except error as e:
        return same(f"the lines {lines!r}", want, lambda: list(e.problems))
    return f"given the lines {lines!r}, expected a MapError, received {got!r}"


check("waiting counts", waiting)
check("a road and two ferries between the same places", both)
check("300 small maps agree with a slow method", mixed)
check("the time on the command line", program)
check("ferry lines with mistakes", bad_lines)
finish()
''', solution={"roadmap.py": ROADMAP_FERRY, "planner.py": PLANNER_FERRY, "plan.py": PLAN_FERRY}),
    timeout=30,
)

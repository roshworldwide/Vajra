from authoring import lab
from strands.e01_kit import CHECK

lab(
    id="E04-X01", slot="reading", title="The photo search that takes a coffee break", family="e04-photo-search-reading",
    skill="profile-hotspot", minutes=35,
    objective="Read a small search program with its step counts, explain the growth, and say in advance which proposed change would help and which would not.",
    ticket="""
    A sports club has a photo archive with a search by tags. With last year's 1,000 photos it was fine. Now there are 4,000, and searching for `2024` and `trip` makes the old office computer wait. The same computer also ran out of memory twice when the archive was opened.

    Three volunteers have three ideas for a repair, and there is time for one. `counts.txt` holds the output of `python3 count.py`, which counts steps and does not depend on the computer. Read the code and the numbers, and answer the questions before anybody changes anything.
    """,
    files={
        "photos.py": '''
THUMBNAIL_BYTES = 150_000


class Photo:
    def __init__(self, name, tags, thumbnail):
        self.name = name
        self.tags = tags            # a list of 3 words
        self.thumbnail = thumbnail  # THUMBNAIL_BYTES bytes, kept in memory


def load(n, read_thumbnail):
    """The whole archive. Every photo is tagged trip and 2024, one in 400 also snow."""
    photos = []
    for i in range(n):
        third = "snow" if i % 400 == 0 else "sun"
        name = f"img{i:05d}"
        photos.append(Photo(name, ["trip", "2024", third], read_thumbnail(name, THUMBNAIL_BYTES)))
    return photos
''',
        "search.py": '''
from collections import Counter

steps = Counter()


def find(photos, wanted):
    """The names of all photos that have every wanted tag: each name once, sorted."""
    hits = []
    for photo in photos:
        steps["tag checks"] += len(wanted)
        if all(tag in photo.tags for tag in wanted):
            steps["name checks"] += len(hits)     # `in` looks through the whole list
            if photo.name not in hits:
                hits.append(photo.name)
    return sorted(hits)
''',
        "gallery.py": '''
from search import find


def page(photos, wanted, number, size=20):
    """The thumbnails of one result page."""
    names = set(find(photos, wanted)[number * size:(number + 1) * size])
    return [p.thumbnail for p in photos if p.name in names]
''',
        "count.py": '''
from photos import load
from search import find, steps

for wanted in (["2024", "trip"], ["snow", "trip"]):
    print("search for", " and ".join(wanted))
    for n in (1000, 2000, 4000):
        archive = load(n, lambda name, size: b"")   # no pictures needed for counting
        steps.clear()
        hits = find(archive, wanted)
        print(f"  {n} photos, {len(hits)} hits: {steps['tag checks']} tag checks, {steps['name checks']} name checks")
''',
        "counts.txt": """
search for 2024 and trip
  1000 photos, 1000 hits: 2000 tag checks, 499500 name checks
  2000 photos, 2000 hits: 4000 tag checks, 1999000 name checks
  4000 photos, 4000 hits: 8000 tag checks, 7998000 name checks
search for snow and trip
  1000 photos, 3 hits: 2000 tag checks, 3 name checks
  2000 photos, 5 hits: 4000 tag checks, 10 name checks
  4000 photos, 10 hits: 8000 tag checks, 45 name checks
""",
    },
    editable=[], visible=None, heldout=None, solution={}, wrong=[],
    questions=[
        ("q1", "Search for 2024 and trip. By which factor do the name checks grow when the archive doubles?", "about 4",
         "1,999,000 / 499,500 = 4.0 and 7,998,000 / 1,999,000 = 4.0. The list of hits is searched once per hit, so the work grows with the square.",
         ["about 2", "about 3", "about 4", "about 8"]),
        ("q2", "How many name checks do you predict for 8,000 photos that all match?", "31996000",
         "The i-th hit looks through i − 1 names. The sum is n(n − 1) / 2 = 8000 · 7999 / 2 = 31,996,000, close to 4 times the last value.",
         ["8000", "15996000", "31996000", "63992000"]),
        ("q3", "Idea 1: store the tags of each photo as a set, so that tag checks cost nothing. How much of the counted work disappears for 4,000 matching photos?", "about 0.1 percent",
         "8,000 of 8,006,000 steps. The other 7,998,000 remain, so nobody would notice.",
         ["about 0.1 percent", "about 10 percent", "about 50 percent", "almost all"]),
        ("q4", "Which single line makes the search slow for 2024 and trip?", "`if photo.name not in hits:`",
         "`in` on a list is a loop. With up to 3,999 names in `hits`, this line does nearly all the work.",
         ["`for photo in photos:`", "`if all(tag in photo.tags for tag in wanted):`", "`if photo.name not in hits:`", "`return sorted(hits)`"]),
        ("q5", "Idea 2: keep a set of the names already found, next to the list. Would a search for snow and trip with 4,000 photos become noticeably faster?",
         "No, only 45 of 8,045 steps are name checks",
         "With 10 hits the inner loop hardly runs. The change is right for the slow search and has no effect on this one.",
         ["Yes, about 100 times", "Yes, about twice", "No, only 45 of 8,045 steps are name checks"]),
        ("q6", "A colleague writes `return sorted({p.name for p in photos if all(t in p.tags for t in wanted)})`. Is the output identical to today's?", "Yes, for every archive",
         "A set keeps each name once, and `sorted` puts the names in the same order as before. The order in which they were found never mattered.",
         ["Yes, for every archive", "Only if no name appears twice", "No, a set loses the order"]),
        ("q7", "The archive grows to 20,000 photos. How much memory do the thumbnails take that `load` keeps?", "about 3 GB",
         "20,000 · 150,000 = 3,000,000,000 bytes. `find` never uses them.", ["about 3 MB", "about 300 MB", "about 3 GB", "about 30 GB"]),
        ("q8", "Idea 3 concerns the memory. Which change removes most of it and leaves `find` untouched?", "Read a thumbnail only when a result page shows it",
         "A page shows at most 20 pictures, 3 MB. The search needs names and tags only.",
         ["Turn the names into numbers", "Read a thumbnail only when a result page shows it", "Search the archive in two halves", "Use shorter tags"]),
    ],
    hints=[
        "In `counts.txt`, divide each number by the one above it. A single pass gives about 2, a loop inside a loop gives about 4.",
        "For q2, write down how many names are in `hits` when the first, second and third photo is checked. Then add up.",
        "Work out the share: the part you would remove divided by the total. Do that before you judge an idea.",
        "The same line of code can be the hotspot for one search and irrelevant for another. Compare the number of hits.",
        "For the memory, look at what `load` stores per photo and at who uses it.",
    ],
    notes="""
    The two searches run through the same code and have different hotspots. That is the point of the second half of `counts.txt`. A learner who answers “use a set” to everything has not looked at the share.

    q6 matters because the change is safe for a reason: the final `sorted` hides the order in which hits were found. Without it, the same change would alter the output.

    The memory problem is an architecture question. The search and the pictures have different needs, and `load` ties them together. Loading late costs up to 20 small reads per page, which nobody notices. A good follow-up is to ask how `gallery.page` would have to change.
    """,
    dims=["performance", "communication"],
    change_request="Choose one of the three ideas for this weekend and defend it in two sentences with one number each.",
    recovery="Nothing can break. `python3 count.py` prints the same numbers on every computer.",
)

# ------------------------------------------------------------ X02 cache model
lab(
    id="E04-X02", slot="implement", title="A pencil-and-paper cache", family="e04-direct-mapped-cache",
    skill="cost-model", minutes=35,
    objective="Write a tiny model of a memory cache that counts trips, and use it to explain why one reading order is slower.",
    ticket="""
    A museum has scanned its maps as large grids of heights. A volunteer wrote two programs that add up the same grid. One takes far longer, and nobody can say why. The volunteer asks for something that can be followed by hand, without a stopwatch.

    You will write the model they can follow. A cache has a fixed number of **slots**. Each slot holds one line of neighbouring values. `README.txt` gives the rule for which line goes where, with a worked example. Finish `trips` in `cache.py`. `maps.py` then prints the comparison for grids of three sizes.
    """,
    files={
        "README.txt": """
Memory is a row of values at positions 0, 1, 2, ...

A line is a group of line_size neighbours. The value at a position belongs to
line number   position // line_size.

The cache has `slots` slots, all empty at the start. A line can only be in
slot number   line % slots.

To read a position:
  the slot holds this line already   -> no trip
  the slot is empty or holds another -> one trip, and the line replaces it

Example: line_size 4, 2 slots, positions 0 1 5 8 0

  position  line  slot  slot holds   trip?
  0         0     0     nothing      yes
  1         0     0     line 0       no
  5         1     1     nothing      yes
  8         2     0     line 0       yes, line 2 replaces line 0
  0         0     0     line 2       yes
  4 trips
""",
        "cache.py": '''
def trips(positions, line_size, slots):
    """Count the trips to memory for reading `positions` in this order.

    See README.txt for the rules. positions can be a list or a generator.
    """
    count = 0
    for position in positions:
        count += 1
    return count
''',
        "maps.py": '''
from cache import trips


def by_row(rows, columns):
    for r in range(rows):
        for c in range(columns):
            yield r * columns + c


def by_column(rows, columns):
    for c in range(columns):
        for r in range(rows):
            yield r * columns + c


def compare(size, line_size=16, slots=64):
    """(trips by row, trips by column) for a square map."""
    return (trips(by_row(size, size), line_size, slots),
            trips(by_column(size, size), line_size, slots))


if __name__ == "__main__":
    for size in (32, 100, 256):
        rows, columns = compare(size)
        print(f"{size} x {size}: {rows} trips by row, {columns} by column")
''',
    },
    editable=["cache.py"],
    visible=CHECK + r'''
def t(*args):
    from cache import trips
    return trips(*args)


check("the example from README.txt", lambda: differs(t([0, 1, 5, 8, 0], 4, 2), 4, "the number of trips"))
check("neighbours share a line", lambda: differs(t([4, 5, 6, 7], 4, 2), 1, "the number of trips"))
check("a small map fits, so the order does not matter", lambda: differs(__import__("maps").compare(32), (64, 64), "row and column trips"))
finish()
''',
    heldout=CHECK + r'''
def t(*args):
    from cache import trips
    return trips(*args)


def first_read():
    return (differs(t([0], 4, 2), 1, "the trips for reading position 0 once")
            or differs(t([0, 0, 0], 1, 1), 1, "the trips for reading position 0 three times"))


def pushes_out():
    return (differs(t([0, 8, 0, 8, 0, 8], 4, 2), 6, "the trips when two lines fight for one slot")
            or differs(t([0, 4, 0, 4, 0, 4], 4, 2), 2, "the trips when two lines have different slots"))


def lines_not_positions():
    return differs(t([0, 5, 10, 15, 0, 5, 10, 15], 5, 4), 4, "the trips for 4 lines in 4 slots")


def generator():
    return differs(t((p for p in range(100)), 10, 3), 10, "the trips for a generator") or differs(t([], 4, 2), 0, "the trips for no reads")


def fresh():
    first = t([1, 2, 3], 4, 2)
    return differs((first, t([1, 2, 3], 4, 2)), (1, 1), "two separate measurements")


def big_maps():
    from maps import compare
    return (differs(compare(256), (4096, 65536), "row and column trips for 256 x 256")
            or differs(compare(100)[0], 625, "row trips for 100 x 100"))


def reference():
    import random
    rng = random.Random(12)
    for _ in range(300):
        size, slots = rng.randint(1, 6), rng.randint(1, 5)
        reads = [rng.randint(0, 40) for _ in range(rng.randint(0, 30))]
        want = 0
        for i, p in enumerate(reads):
            line = p // size
            earlier = [q // size for q in reads[:i] if (q // size) % slots == line % slots]
            want += not earlier or earlier[-1] != line
        got = t(list(reads), size, slots)
        if got != want:
            return f"positions {reads}, line size {size}, {slots} slots: got {got}, expected {want}"


check("the very first read is a trip", first_read)
check("lines that share a slot push each other out", pushes_out)
check("slots are chosen by line, not by position", lines_not_positions)
check("generators and empty input", generator)
check("each measurement starts with an empty cache", fresh)
check("the comparison for large maps", big_maps)
check("300 random reading orders", reference)
finish()
''',
    solution={"cache.py": '''
def trips(positions, line_size, slots):
    """Count the trips to memory for reading `positions` in this order.

    See README.txt for the rules. positions can be a list or a generator.
    """
    holds = [None] * slots   # which line is in each slot
    count = 0
    for position in positions:
        line = position // line_size
        slot = line % slots
        if holds[slot] != line:
            count += 1
            holds[slot] = line
    return count
'''},
    wrong=[
        ("starts with line 0 in every slot, so the first read of line 0 is free", {"cache.py": '''
def trips(positions, line_size, slots):
    holds = [0] * slots
    count = 0
    for position in positions:
        line = position // line_size
        if holds[line % slots] != line:
            count += 1
            holds[line % slots] = line
    return count
'''}),
        ("never throws a line out", {"cache.py": '''
def trips(positions, line_size, slots):
    seen = set()
    for position in positions:
        seen.add(position // line_size)
    return len(seen)
'''}),
        ("chooses the slot by position", {"cache.py": '''
def trips(positions, line_size, slots):
    holds = {}
    count = 0
    for position in positions:
        line = position // line_size
        slot = position % slots
        if holds.get(slot) != line:
            count += 1
            holds[slot] = line
    return count
'''}),
    ],
    hints=[
        "Go through the example in `README.txt` with a pencil. What do you have to remember between two reads?",
        "You need one memory per slot: which line is in it right now. A list with `slots` entries is enough.",
        "The slots are empty at the start. Line 0 is a real line, so 0 is not a good sign for “empty”.",
        "For each position calculate the line, then the slot, then compare the line with what the slot holds.",
        "`holds = [None] * slots`. If `holds[slot] != line`, count a trip and store the line there.",
    ],
    notes="""
    Six lines of code and one trap: an empty slot marked with 0 looks like line 0. The example in the README catches it only if the learner traces it.

    Once the function works, spend time with `maps.py`. At 32 × 32 the whole map fits (64 lines, 64 slots), and both orders need 64 trips. At 256 × 256, going down a column needs a new line every time, 65,536 trips against 4,096. That factor of 16 is the line size.

    A good question for strong learners: a map of 64 rows and 256 columns has only 64 lines per column, which would fit into 64 slots. Read by column it still needs 16,384 trips, because all these lines share slots 0, 16, 32 and 48. With 272 columns it needs 1,088. This is why programmers sometimes add unused columns.
    """,
    dims=["correctness", "performance"],
    questions=[("p1", "Line size 4, 2 slots. You read the positions 0, 8, 0, 8. How many trips?", "4",
                "Position 0 is in line 0, position 8 in line 2. Both need slot 0, so they push each other out every time.", ["1", "2", "3", "4"])],
    change_request="Real caches let a line choose between two or more slots and throw out the one used longest ago. Which line of your program changes, and which reading order from the checks profits?",
    recovery="Put the original file back. It counts every read as a trip, which is the right answer only if no line is ever reused.",
)

# ------------------------------------------------------------ X03 bus report
_STORE = '''
"""The archive of bus rides. It lives on a slow disk and is read page by page."""
import weakref


class Ride:
    __slots__ = ("stop", "minute", "delay", "__weakref__")

    def __init__(self, stop, minute, delay):
        self.stop = stop        # name of the stop
        self.minute = minute    # minutes after midnight
        self.delay = delay      # whole minutes, 0 or more


class Store:
    PAGE = 50

    def __init__(self, rides):
        self._rides = list(rides)
        self._alive = weakref.WeakSet()
        self.reads = 0          # pages read so far
        self.most_alive = 0     # the largest number of Ride objects in memory at once

    def page_count(self):
        return (len(self._rides) + self.PAGE - 1) // self.PAGE

    def read(self, page):
        """The rides of one page, in the order in which they happened."""
        self.reads += 1
        first = page * self.PAGE
        rides = [Ride(*r) for r in self._rides[first:first + self.PAGE]]
        self._alive.update(rides)
        self.most_alive = max(self.most_alive, len(self._alive))
        return rides
'''
_REPORT = '''
def report(store, stops):
    """One line per entry of `stops`, in the given order."""
    lines = []
    for stop in stops:
        count = 0
        total_delay = 0
        worst = None
        for page in range(store.page_count()):
            for ride in store.read(page):
                if ride.stop == stop:
                    count += 1
                    total_delay += ride.delay
                    if worst is None or ride.delay > worst.delay:
                        worst = ride
        if count == 0:
            lines.append(f"{stop}: no rides")
        else:
            clock = f"{worst.minute // 60:02d}:{worst.minute % 60:02d}"
            lines.append(f"{stop}: {count} rides, {total_delay / count:.1f} min late, worst {clock} (+{worst.delay})")
    return lines
'''

lab(
    id="E04-X03", slot="repair", title="The bus report that reads the disk forty times", family="e04-page-read-budget",
    skill="predict-then-measure", minutes=50,
    objective="Bring a report from one archive pass per stop down to a single pass, within a memory limit, and with output that is identical to the character.",
    ticket="""
    A bus company prints a delay report for its 40 stops every night. The archive has grown to several hundred pages on a slow disk, and the report now runs into the first shift. The small computer in the depot has little memory: **at no time may more than 200 rides be in memory**. An earlier repair loaded the whole archive at once and crashed there.

    `python3 measure.py` counts page reads for growing archives, so you do not need a clock. The new version may read each page **once**. The drivers' council compares the printed reports with last month's, so every line must stay the same, including odd ones. Predict the number of reads before you change `report.py`.
    """,
    files={
        "store.py": _STORE,
        "report.py": _REPORT,
        "sample.py": '''
"""Invented rides, the same on every run."""
import random


def rides(n, stops, seed=1):
    rng = random.Random(seed)
    names = stops + ["Depot"]    # rides at the depot are in the archive but not in the report
    return [(rng.choice(names), 300 + i % 1100, rng.choice([0, 0, 1, 2, 3, 7, 12])) for i in range(n)]


def stop_names(n):
    return [f"Stop {i + 1}" for i in range(n)]
''',
        "measure.py": '''
from report import report
from sample import rides, stop_names
from store import Store

if __name__ == "__main__":
    for n, stops in ((500, 10), (1000, 10), (1000, 20), (2000, 40)):
        store = Store(rides(n, stop_names(stops)))
        report(store, stop_names(stops))
        print(f"{store.page_count():>3} pages, {stops:>2} stops: {store.reads:>5} page reads, at most {store.most_alive} rides in memory")
''',
    },
    editable=["report.py"],
    visible=CHECK + r'''
from sample import rides, stop_names
from store import Store


def same_lines():
    from report import report
    store = Store([("Mill", 485, 2), ("Mill", 490, 5), ("Park", 500, 0), ("Mill", 600, 5)])
    return differs(report(store, ["Park", "Mill", "Zoo"]),
                   ["Park: 1 rides, 0.0 min late, worst 08:20 (+0)", "Mill: 3 rides, 4.0 min late, worst 08:10 (+5)", "Zoo: no rides"], "the report")


def one_pass():
    from report import report
    store = Store(rides(1000, stop_names(20)))
    report(store, stop_names(20))
    if store.reads > store.page_count():
        return f"{store.reads} page reads for an archive of {store.page_count()} pages"


check("a small report is unchanged", same_lines)
check("each page is read once", one_pass)
finish()
''',
    heldout="ORIGINAL = r'''" + _REPORT + "'''\n" + CHECK + r'''
from sample import rides, stop_names
from store import Store

_space = {}
exec(compile(ORIGINAL, "report_before.py", "exec"), _space)
before = _space["report"]


def compare(data, stops):
    from report import report
    want = before(Store(data), list(stops))
    got = report(Store(data), stops)
    if list(got) != want:
        for i, line in enumerate(want):
            if i >= len(got) or got[i] != line:
                return f"line {i + 1} is {got[i] if i < len(got) else 'missing'!r}, last month it was {line!r}"
        return f"{len(got)} lines, last month there were {len(want)}"


def many():
    for seed in range(30):
        stops = stop_names(1 + seed % 9)
        bad = compare(rides(seed * 23, stops, seed), stops + ["Harbour"])
        if bad:
            return bad


def repeated():
    data = rides(120, stop_names(3))
    return compare(data, ["Stop 2", "Stop 1", "Stop 2", "Nowhere", "Nowhere"]) or compare(data, []) or compare([], ["Stop 1"])


def budget(n, count):
    def run():
        from report import report
        store = Store(rides(n, stop_names(count)))
        report(store, stop_names(count))
        if store.reads > store.page_count():
            return f"{store.reads} page reads for {store.page_count()} pages and {count} stops"
        if store.most_alive > 200:
            return f"{store.most_alive} rides were in memory at once, the limit is 200"
    return run


def stops_unchanged():
    from report import report
    stops = ["Stop 2", "Stop 1", "Stop 2"]
    report(Store(rides(60, stop_names(2))), stops)
    return differs(stops, ["Stop 2", "Stop 1", "Stop 2"], "the list of stops afterwards")


check("30 archives give the same lines as before", many)
check("repeated stops, unknown stops, no stops, no rides", repeated)
check("20 pages, 40 stops: one pass and little memory", budget(1000, 40))
check("120 pages, 40 stops: one pass and little memory", budget(6000, 40))
check("the list of stops is not changed", stops_unchanged)
finish()
''',
    solution={"report.py": '''
def report(store, stops):
    """One line per entry of `stops`, in the given order.

    Reads the archive once. Only a few numbers per stop stay in memory.
    """
    totals = {stop: [0, 0, None, None] for stop in stops}   # rides, delay, worst delay, its minute
    for page in range(store.page_count()):
        for ride in store.read(page):
            entry = totals.get(ride.stop)
            if entry is None:
                continue
            entry[0] += 1
            entry[1] += ride.delay
            if entry[2] is None or ride.delay > entry[2]:
                entry[2], entry[3] = ride.delay, ride.minute

    lines = []
    for stop in stops:
        count, total_delay, worst, minute = totals[stop]
        if count == 0:
            lines.append(f"{stop}: no rides")
        else:
            clock = f"{minute // 60:02d}:{minute % 60:02d}"
            lines.append(f"{stop}: {count} rides, {total_delay / count:.1f} min late, worst {clock} (+{worst})")
    return lines
'''},
    wrong=[
        ("reads the whole archive into a list first", {"report.py": '''
def report(store, stops):
    rides = []
    for page in range(store.page_count()):
        rides.extend(store.read(page))
    lines = []
    for stop in stops:
        mine = [r for r in rides if r.stop == stop]
        if not mine:
            lines.append(f"{stop}: no rides")
            continue
        worst = max(mine, key=lambda r: r.delay)
        clock = f"{worst.minute // 60:02d}:{worst.minute % 60:02d}"
        lines.append(f"{stop}: {len(mine)} rides, {sum(r.delay for r in mine) / len(mine):.1f} min late, worst {clock} (+{worst.delay})")
    return lines
'''}),
        ("one pass, but the latest of the worst rides wins", {"report.py": '''
def report(store, stops):
    data = {stop: [0, 0, -1, 0] for stop in stops}
    for page in range(store.page_count()):
        for ride in store.read(page):
            if ride.stop in data:
                d = data[ride.stop]
                d[0] += 1
                d[1] += ride.delay
                if ride.delay >= d[2]:
                    d[2], d[3] = ride.delay, ride.minute
    lines = []
    for stop in stops:
        n, total, worst, minute = data[stop]
        lines.append(f"{stop}: {n} rides, {total / n:.1f} min late, worst {minute // 60:02d}:{minute % 60:02d} (+{worst})" if n else f"{stop}: no rides")
    return lines
'''}),
        ("prints each stop once, so a repeated stop disappears", {"report.py": '''
def report(store, stops):
    data = {stop: [0, 0, -1, 0] for stop in stops}
    for page in range(store.page_count()):
        for ride in store.read(page):
            if ride.stop in data:
                d = data[ride.stop]
                d[0] += 1
                d[1] += ride.delay
                if ride.delay > d[2]:
                    d[2], d[3] = ride.delay, ride.minute
    return [f"{s}: {n} rides, {t / n:.1f} min late, worst {m // 60:02d}:{m % 60:02d} (+{w})" if n else f"{s}: no rides"
            for s, (n, t, w, m) in data.items()]
'''}),
    ],
    hints=[
        "Run `measure.py` and explain each number as pages times something. Which factor do you want to get rid of?",
        "Swap the two loops: the archive outside, the stops inside. What must you remember for each stop while the archive passes by?",
        "Four numbers per stop are enough: rides, total delay, the worst delay and its time. You never need the rides themselves again.",
        "When two rides have the same delay, which one does the old report show? Look at `>` in the comparison.",
        "Keep the final loop over `stops` as it is. It decides order, repeats and the text for stops without rides.",
        "Save the old function under another name in a scratch file and compare both on many small archives before you look at the counts.",
    ],
    notes="""
    The prediction is reads = pages · stops before and reads = pages after. For 40 pages and 40 stops: 1,600 against 40. Learners should say this number before they run anything.

    The memory limit rules out the first idea most people have. It also shows why “one pass with a small summary per group” is such a common shape: it is what a database does for GROUP BY.

    Identical output has three traps: ties go to the earlier ride, a stop may be listed twice, and a stop without rides still gets a line. Keeping a reference to the worst ride per stop is fine here. It costs one ride per stop, and 40 more stay within the limit.
    """,
    dims=["performance", "correctness", "reliability"],
    questions=[("p1", "The archive has 400 pages and the report has 40 stops. How many page reads does the current program need?", "16000",
                "It reads all 400 pages once for each of the 40 stops: 400 · 40 = 16,000.", ["400", "440", "16000", "160000"])],
    change_request="The council also wants the median delay per stop. Why does your summary of four numbers no longer suffice, and what could you store instead when delays are whole minutes below 200?",
    recovery="Restore `report.py`. It is slow and correct, so it is your best source of expected results.",
    failure_injection="The store counts page reads and the number of rides that are alive in memory at the same time.",
)

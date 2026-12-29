"""Bridges 1 to 5. The broken code is right for a contest and wrong for the product named in its description."""
import textwrap

HEAD = '''import random
import sys
import module

failed = False


def check(name, test):
    """`test` returns None when all is well, or a text that says what is wrong."""
    global failed
    try:
        problem = test()
    except Exception as error:
        problem = f"{type(error).__name__}: {error}"
    failed = failed or problem is not None
    print(f"PASS {name}" if problem is None else f"FAIL {name}: {problem}")


def same(got, wanted):
    return None if got == wanted else f"got {got!r}, wanted {wanted!r}"

'''


def script(body):
    return HEAD + textwrap.dedent(body) + "\nsys.exit(1 if failed else 0)\n"


bridges = [
    {
        "id": "bridge-prefix-sums", "idea": "Prefix sums", "task": "Dashboard totals with late corrections",
        "question": "What invalidates a precomputed answer?", "exercise": "B03-E05", "lab": "E07-X04",
        "broken": '''
        """Daily sales for a dashboard. The shops send corrections days later."""


        class Dashboard:
            def __init__(self, daily):
                self.daily = list(daily)
                self.before = [0]              # before[i] = sum of the first i days
                for amount in self.daily:
                    self.before.append(self.before[-1] + amount)

            def correct(self, day, amount):
                """The amount of `day` was wrong. Every later total must use the new one."""
                self.daily[day] = amount

            def total(self, first, last):
                """Sum of the days first..last, both included."""
                return self.before[last + 1] - self.before[first]
        ''',
        "repaired": '''
        """Daily sales for a dashboard. The shops send corrections days later."""


        class Dashboard:
            def __init__(self, daily):
                self.daily = list(daily)
                self.before = [0] * (len(self.daily) + 1)
                self.valid = 0                 # before[0..valid] can be trusted

            def correct(self, day, amount):
                """The amount of `day` was wrong. Every later total must use the new one."""
                self.daily[day] = amount
                self.valid = min(self.valid, day)

            def total(self, first, last):
                """Sum of the days first..last, both included."""
                for i in range(self.valid, last + 1):
                    self.before[i + 1] = self.before[i] + self.daily[i]
                self.valid = max(self.valid, last + 1)
                return self.before[last + 1] - self.before[first]
        ''',
        "check": script('''
        def story():
            board = module.Dashboard([10, 20, 30, 40])
            board.total(0, 3)
            board.correct(1, 25)
            return same([board.total(0, 3), board.total(1, 1), board.total(2, 3), board.total(0, 0)], [105, 25, 70, 10])


        def many():
            rng = random.Random(21)
            for case in range(200):
                daily = [rng.randint(-5, 9) for _ in range(rng.randint(1, 9))]
                board = module.Dashboard(daily)
                for step in range(30):
                    a, b = sorted(rng.randrange(len(daily)) for _ in "ab")
                    if rng.random() < 0.4:
                        daily[a] = rng.randint(-5, 9)
                        board.correct(a, daily[a])
                    elif board.total(a, b) != sum(daily[a:b + 1]):
                        return f"days {daily}, {a} to {b}: got {board.total(a, b)}, wanted {sum(daily[a:b + 1])}"


        check("totals without corrections", lambda: same(module.Dashboard([5, 7, 9]).total(1, 2), 16))
        check("a correction reaches every total that contains the day", story)
        check("200 random histories agree with adding up by hand", many)
        '''),
        "left_out": """
        The contest list never changes, so a sum that was right once stays right. Here one correction on day `d` makes every stored sum from `d` on wrong.

        Three ways out. Add up the days again for each question: no stored sums, nothing can be out of date, and for 400 days this is fast enough. Repair the stored sums from the changed day on, as in the shown version. Or use a Fenwick tree, where both a correction and a question take about log n steps. It pays off when there are many days *and* many corrections.

        The code still does not tell people that a number has changed. If a total was printed on Monday and corrected on Wednesday, two people hold two different numbers. A dashboard should show up to which correction its total counts.
        """,
        "reverse": """
        Somebody says: “Our cycling club has a list of rides. We want to type any two dates and see the kilometres. Oh, and people often enter their rides a week late.”

        1. Write the smallest model: what is one entry, what is one question, and what may change?
        2. Find an example with three days in which a stored total becomes wrong.
        3. Ask for two numbers before you choose a method: how many days, and how many questions between two late entries?

        One answer: entries are (day, km), a question is a sum over days, and an entry may arrive for any past day. With 20 riders and a few questions a day, add up the rides each time. The model leaves out that a rider may be a member for only part of the year.
        """,
    },
    {
        "id": "bridge-binary-search", "idea": "Binary search", "task": "Find a regression in local version history",
        "question": "What if the same failure disappears and returns?", "exercise": "B04-E12", "lab": "E02-X03",
        "broken": '''
        """Which versions brought a failure into the program?"""


        def introductions(n, fails):
            """Versions are numbered 0 to n - 1, and version 0 passes. fails(v) runs the test on version v.

            Returns every version that fails although the version before it passes, in order.
            """
            good, bad = 0, n - 1
            if not fails(bad):
                return []
            while bad - good > 1:
                middle = (good + bad) // 2
                if fails(middle):
                    bad = middle
                else:
                    good = middle
            return [bad]
        ''',
        "repaired": '''
        """Which versions brought a failure into the program?"""


        def introductions(n, fails):
            """Versions are numbered 0 to n - 1, and version 0 passes. fails(v) runs the test on version v.

            Returns every version that fails although the version before it passes, in order.
            """
            found, failed_before = [], False
            for version in range(1, n):
                fails_now = fails(version)
                if fails_now and not failed_before:
                    found.append(version)
                failed_before = fails_now
            return found
        ''',
        "check": script('''
        def ask(history):
            """history is a text with one sign for each version: . passes, x fails."""
            runs = []

            def fails(v):
                runs.append(v)
                return history[v] == "x"

            return module.introductions(len(history), fails), runs


        def many():
            rng = random.Random(4)
            for case in range(300):
                history = "." + "".join(rng.choice("..x") for _ in range(rng.randint(0, 11)))
                wanted = [v for v in range(1, len(history)) if history[v - 1:v + 1] == ".x"]
                if ask(history)[0] != wanted:
                    return f"history {history}: got {ask(history)[0]}, wanted {wanted}"


        def no_double_runs():
            runs = ask("...xx..xxx")[1]
            return None if len(runs) == len(set(runs)) else "a version was tested twice"


        check("one failure that stays", lambda: same(ask("....xxxx")[0], [4]))
        check("a failure that was repaired and came back", lambda: same(ask("..xx...xx")[0], [2, 7]))
        check("a failure that is gone in the last version", lambda: same(ask("..xx..")[0], [2]))
        check("300 random histories", many)
        check("no version is tested twice", no_double_runs)
        '''),
        "left_out": """
        Halving needs one switch from “passes” to “fails”. Then each result says something about a whole half. If the failure comes and goes, a passing version in the middle tells you nothing about the versions before it.

        Halving still finds *one* place where a passing version is followed by a failing one, as long as the last version fails. What it cannot promise is that this place is the first or the only one.

        The price is real. With 1,000 versions and 30 seconds for each test, halving takes about 5 minutes and testing them all more than 8 hours. A common middle way: halve first, repair that place, run the test on the newest version again, and only continue when it is still red.

        The model also leaves out versions that cannot be built, and tests that sometimes fail by chance. Repeat a test before you trust it to decide about half of the history.
        """,
        "reverse": """
        A baker says: “Since some time in spring the bread is too dark. I changed the oven settings about sixty times. Which change was it? I can bake one test loaf an hour.”

        1. What are the versions, and what is the test? What does “too dark” mean, so that two people decide the same?
        2. Which fact do you need before you may halve? Ask the baker one question that checks it.
        3. Draw a history of eight settings for which halving names a change that is right and still not the first.

        One answer: 60 settings, one test loaf each, and a colour card as the limit. If the bread was good until one day and dark ever since, six loaves are enough. If it changed back and forth, look at the notes for each setting. The model leaves out the flour, which also changed in spring.
        """,
    },
    {
        "id": "bridge-sliding-window", "idea": "Sliding window", "task": "Count events over the last minute",
        "question": "What changes with late events or clock skew?", "exercise": "B04-E02", "lab": "E08-X02",
        "broken": '''
        """How many events happened during the last minute?"""
        from collections import deque

        WINDOW = 60


        class LastMinute:
            """An event counts at second `now` if now - 60 < its own time <= now.

            Phones without a network send events late. A phone with a fast clock
            sends times that lie in the future. They count once that second has come.
            """

            def __init__(self):
                self.times = deque()

            def record(self, time):
                self.times.append(time)

            def count(self, now):
                """`now` never goes backwards."""
                while self.times and self.times[0] <= now - WINDOW:
                    self.times.popleft()
                return len(self.times)
        ''',
        "repaired": '''
        """How many events happened during the last minute?"""
        from bisect import bisect_right, insort

        WINDOW = 60


        class LastMinute:
            """An event counts at second `now` if now - 60 < its own time <= now.

            Phones without a network send events late. A phone with a fast clock
            sends times that lie in the future. They count once that second has come.
            """

            def __init__(self):
                self.times = []                # always sorted by the time of the event

            def record(self, time):
                insort(self.times, time)

            def count(self, now):
                """`now` never goes backwards."""
                del self.times[:bisect_right(self.times, now - WINDOW)]
                return bisect_right(self.times, now)
        ''',
        "check": script('''
        def after(times, *moments):
            window = module.LastMinute()
            for time in times:
                window.record(time)
            return [window.count(now) for now in moments]


        def many():
            rng = random.Random(8)
            for case in range(300):
                window, times, now = module.LastMinute(), [], 0
                for step in range(25):
                    now += rng.randint(0, 25)
                    time = now + rng.choice((0, 0, -10, -45, -80, 5, 30))
                    window.record(time)
                    times.append(time)
                    wanted = sum(now - 60 < t <= now for t in times)
                    if window.count(now) != wanted:
                        return f"second {now}, events {times}: got {window.count(now)}, wanted {wanted}"


        check("events that arrive in order", lambda: same(after([10, 20, 65], 65, 80), [3, 1]))
        check("a late event behind a newer one leaves the window in time", lambda: same(after([100, 130, 95], 130, 156), [3, 2]))
        check("a late event that is already too old never counts", lambda: same(after([200, 130], 200), [1]))
        check("a time in the future counts when it comes", lambda: same(after([100, 125], 110, 125), [1, 2]))
        check("300 random streams agree with counting by hand", many)
        '''),
        "left_out": """
        In the contest the list is ordered, so the oldest entry is at the front. Here the order of *arrival* and the order of *happening* are different, and only one of them is meant.

        Two answers are possible for “how many at 12:00:00?”: what we knew at that second, and what we know now. Events that arrive later change the second one. For a live display the first is enough. For an invoice, wait some minutes before you close a period, and decide what happens to an event that comes even later.

        A sorted list costs a little for each late event. If only the arrival time matters, for example to protect a server from too many requests, use the clock of the server and the simple queue. Then no phone can cheat with its clock.
        """,
        "reverse": """
        A swimming pool says: “We want a sign at the door that shows how many people came in during the last quarter of an hour. There are three doors. The one at the back sends its numbers only when the network works.”

        1. What is one event, and which clock gives it its time?
        2. Give an example in which the sign shows 40 and later turns out to have been wrong.
        3. Is a wrong sign for two minutes a problem? Who can answer this?

        One answer: events are (door, time), and the question is a count over 15 minutes. If the back door is silent, the sign says “at least 40”. The model leaves out that people also leave. If the pool wants to know how full it is, this is the wrong question from the start.
        """,
    },
    {
        "id": "bridge-frequency-map", "idea": "Frequency maps", "task": "Deduplicate queue deliveries",
        "question": "Which identities must persist across restarts?", "exercise": "B03-E01", "lab": "E08-X03",
        "broken": '''
        """Donations arrive as messages. The queue may deliver a message again, also after a restart."""
        import sqlite3


        class Jar:
            def __init__(self, path):
                self.db = sqlite3.connect(path)
                self.db.execute("CREATE TABLE IF NOT EXISTS jar (id INTEGER PRIMARY KEY, cents INTEGER)")
                self.db.execute("INSERT OR IGNORE INTO jar VALUES (1, 0)")
                self.db.commit()
                self.deliveries = {}           # message id -> how often it came

            def receive(self, message_id, cents):
                """Each message counts once. Two messages with the same amount are two donations."""
                self.deliveries[message_id] = self.deliveries.get(message_id, 0) + 1
                if self.deliveries[message_id] == 1:
                    self.db.execute("UPDATE jar SET cents = cents + ?", (cents,))
                    self.db.commit()

            def total(self):
                return self.db.execute("SELECT cents FROM jar").fetchone()[0]

            def close(self):
                self.db.close()
        ''',
        "repaired": '''
        """Donations arrive as messages. The queue may deliver a message again, also after a restart."""
        import sqlite3


        class Jar:
            def __init__(self, path):
                self.db = sqlite3.connect(path)
                self.db.execute("CREATE TABLE IF NOT EXISTS jar (id INTEGER PRIMARY KEY, cents INTEGER)")
                self.db.execute("INSERT OR IGNORE INTO jar VALUES (1, 0)")
                self.db.execute("CREATE TABLE IF NOT EXISTS receipts (message_id TEXT PRIMARY KEY)")
                self.db.commit()

            def receive(self, message_id, cents):
                """Each message counts once. Two messages with the same amount are two donations."""
                with self.db:                  # receipt and amount are stored together, or not at all
                    new = self.db.execute("INSERT OR IGNORE INTO receipts VALUES (?)", (message_id,)).rowcount
                    if new:
                        self.db.execute("UPDATE jar SET cents = cents + ?", (cents,))

            def total(self):
                return self.db.execute("SELECT cents FROM jar").fetchone()[0]

            def close(self):
                self.db.close()
        ''',
        "check": script('''
        import os, tempfile

        folder = tempfile.TemporaryDirectory()
        used = 0


        def play(*steps):
            """Each step is (id, cents), or the word restart. Returns the total at the end."""
            global used
            used += 1
            path = os.path.join(folder.name, f"jar{used}.db")
            jar = module.Jar(path)
            for step in steps:
                if step == "restart":
                    jar.close()
                    jar = module.Jar(path)
                else:
                    jar.receive(*step)
            total = jar.total()
            jar.close()
            return total


        check("a repeated message counts once", lambda: same(play(("a", 500), ("a", 500)), 500))
        check("two donations of the same amount count twice", lambda: same(play(("a", 500), ("b", 500)), 1000))
        check("the total survives a restart", lambda: same(play(("a", 500), "restart"), 500))
        check("a message repeated after a restart counts once", lambda: same(play(("a", 500), "restart", ("a", 500)), 500))
        check("a new message after a restart counts", lambda: same(play(("a", 500), "restart", ("b", 70), ("a", 500)), 570))
        '''),
        "left_out": """
        A contest program runs once and ends. Its map lives exactly as long as the question. The jar lives for months, the process for hours, and the messages may come back at any time.

        What must survive is the *identity* of each message that already had an effect. How often it was delivered is of no use after a restart. The receipt also has to be stored in the same transaction as the amount. Otherwise a stop between the two loses a donation or counts it twice.

        Two things stay open. Receipts pile up, so you need to know how long the queue may repeat a message, and keep them longer than that. And the model takes the id on trust. If the same id arrives with another amount, somebody made a mistake, and a person should hear about it.
        """,
        "reverse": """
        A museum says: “Each visitor may get one free audio guide. We scan the ticket. Sometimes the scanner beeps twice, sometimes a family shows one ticket for four people. In the evening we switch everything off.”

        1. What is the identity here: the ticket, the person, or the scan?
        2. Give two scans that look the same and mean different things.
        3. What has to be stored before the lights go out?

        One answer: a ticket with a number of persons, and a count of guides handed out for each ticket, stored on disk. Then a second scan of a family ticket is allowed until four guides are out. The model leaves out the double beep, so the desk needs a moment in which the same scan is ignored, or a button to take one back.
        """,
    },
    {
        "id": "bridge-bfs", "idea": "BFS", "task": "Find the shortest user action sequence",
        "question": "What makes two UI states equivalent?", "exercise": "B05-E09", "lab": "E03-X04",
        "broken": '''
        """Finds the shortest list of actions that leads a user to a goal."""
        from collections import deque


        def shortest(start, actions, goal):
            """A state is a dict. actions(state) returns pairs (name, next state).

            Every state has the fields "screen" and "ticks", and an app may add more.
            "ticks" counts drawn frames. It grows with each action and never changes what a user can do.
            Returns the names of the actions, or None if the goal cannot be reached.
            """
            queue = deque([(start, [])])
            seen = {start["screen"]}
            while queue:
                state, path = queue.popleft()
                if goal(state):
                    return path
                for name, after in actions(state):
                    if after["screen"] not in seen:
                        seen.add(after["screen"])
                        queue.append((after, path + [name]))
            return None
        ''',
        "repaired": '''
        """Finds the shortest list of actions that leads a user to a goal."""
        from collections import deque


        def identity(state):
            """Everything that can change what the user may do next, and nothing else."""
            return tuple(sorted((field, value) for field, value in state.items() if field != "ticks"))


        def shortest(start, actions, goal):
            """A state is a dict. actions(state) returns pairs (name, next state).

            Every state has the fields "screen" and "ticks", and an app may add more.
            "ticks" counts drawn frames. It grows with each action and never changes what a user can do.
            Returns the names of the actions, or None if the goal cannot be reached.
            """
            queue = deque([(start, [])])
            seen = {identity(start)}
            while queue:
                state, path = queue.popleft()
                if goal(state):
                    return path
                for name, after in actions(state):
                    if identity(after) not in seen:
                        seen.add(identity(after))
                        queue.append((after, path + [name]))
            return None
        ''',
        "check": script('''
        class App:
            """A small app. Export is only offered when the expert mode is on."""

            def __init__(self):
                self.asked = 0

            def __call__(self, state):
                self.asked += 1
                if self.asked > 2000:
                    raise RuntimeError("the search does not end")

                def go(name, **change):
                    return name, {**state, **change, "ticks": state["ticks"] + 3}

                if state["screen"] == "home":
                    return [go("open settings", screen="settings"), go("open help", screen="help")] + (
                        [go("export", screen="export")] if state["expert"] else [])
                if state["screen"] == "settings":
                    return [go("switch expert mode", expert=not state["expert"]), go("back", screen="home")]
                return [go("back", screen="home")]


        START = {"screen": "home", "expert": False, "ticks": 0}


        def path_to(**wanted):
            return module.shortest(START, App(), lambda s: all(s.get(k) == v for k, v in wanted.items()))


        check("a screen that is one tap away", lambda: same(path_to(screen="help"), ["open help"]))
        check("the start itself needs no action", lambda: same(path_to(screen="home"), []))
        check("a way that passes the same screen twice", lambda: same(path_to(screen="export"), ["open settings", "switch expert mode", "back", "export"]))
        check("the same screen in another mode", lambda: same(path_to(screen="help", expert=True), ["open settings", "switch expert mode", "back", "open help"]))
        check("an impossible goal ends with None", lambda: same(path_to(screen="print"), None))
        '''),
        "left_out": """
        In a contest the statement says what a place is, for example a cell in a grid. In an app you have to decide. Two states are equal when every later action has the same effect in both.

        Leave out too much, and the search takes two different states for one. Here it forgets the expert mode and says that export is impossible. Put in too much, and nothing is ever equal. With the frame counter in the identity, the search for an impossible goal never ends.

        The model leaves out time, other users and answers from a network. It also counts each action as one step, although typing a password is more work than a tap. If actions have different costs, use Dijkstra's algorithm.

        A shortest path is a good test as well: if “export” suddenly needs six actions instead of four, somebody should notice.
        """,
        "reverse": """
        A bank machine is said to be “too complicated”. The manager wants to know how many key presses the shortest way to 50 euros needs, and whether there is a point from which nobody gets back.

        1. List what the machine remembers between two key presses. Which of these change what can happen next?
        2. Find two moments that look the same on the screen and are still different.
        3. How would you find a dead end with the same search?

        One answer: a state is (screen, amount typed, card inside, attempts left). The time on the display does not belong to it. For dead ends, search backwards from “card returned”, and list the states that are never reached. The model leaves out people who hesitate, and a machine that then takes the card.
        """,
    },
]

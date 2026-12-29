"""Bridges 6 to 10. The broken code is right for a contest and wrong for the product named in its description."""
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
        "id": "bridge-topological-order", "idea": "Topological ordering", "task": "Schedule parallel build steps",
        "question": "How do we report a cycle and cancel dependent work?", "exercise": "B06-E08", "lab": "E05-X05",
        "broken": '''
        """Runs the steps of a build in an order that respects their needs."""
        from collections import deque


        def build(needs, run):
            """needs: step -> list of steps that must succeed first. run(step) returns True on success.

            Returns {step: "done", "failed" or "cancelled"}. A step is cancelled, and not run,
            when a step it needs was not done. Steps that do not depend on the failure still run.
            If steps wait for each other in a circle, nothing runs, and a ValueError
            names the steps of the circle and no others.
            """
            waiting = {step: len(before) for step, before in needs.items()}
            after = {step: [] for step in needs}
            for step, before in needs.items():
                for other in before:
                    after[other].append(step)
            ready = deque(step for step in needs if waiting[step] == 0)
            result = {}
            while ready:
                step = ready.popleft()
                run(step)
                result[step] = "done"
                for other in after[step]:
                    waiting[other] -= 1
                    if waiting[other] == 0:
                        ready.append(other)
            return result
        ''',
        "repaired": '''
        """Runs the steps of a build in an order that respects their needs."""
        from collections import deque


        def order_of(needs):
            """All steps in a possible order. Steps in or behind a circle are missing."""
            waiting = {step: len(before) for step, before in needs.items()}
            after = {step: [] for step in needs}
            for step, before in needs.items():
                for other in before:
                    after[other].append(step)
            ready = deque(step for step in needs if waiting[step] == 0)
            order = []
            while ready:
                step = ready.popleft()
                order.append(step)
                for other in after[step]:
                    waiting[other] -= 1
                    if waiting[other] == 0:
                        ready.append(other)
            return order


        def circle(needs, stuck):
            """Each stuck step needs another stuck step. Following these needs must lead into a circle."""
            path = [next(step for step in needs if step in stuck)]
            while True:
                following = next(other for other in needs[path[-1]] if other in stuck)
                if following in path:
                    return path[path.index(following):]
                path.append(following)


        def build(needs, run):
            """needs: step -> list of steps that must succeed first. run(step) returns True on success.

            Returns {step: "done", "failed" or "cancelled"}. A step is cancelled, and not run,
            when a step it needs was not done. Steps that do not depend on the failure still run.
            If steps wait for each other in a circle, nothing runs, and a ValueError
            names the steps of the circle and no others.
            """
            order = order_of(needs)
            stuck = set(needs) - set(order)
            if stuck:
                raise ValueError("circle: " + ", ".join(circle(needs, stuck)))
            result = {}
            for step in order:
                if any(result[other] != "done" for other in needs[step]):
                    result[step] = "cancelled"
                else:
                    result[step] = "done" if run(step) else "failed"
            return result
        ''',
        "check": script('''
        NEEDS = {"package": ["app", "manual"], "app": ["parser", "icons"], "parser": [], "icons": [], "manual": []}


        def attempt(needs, broken=()):
            ran = []

            def run(step):
                ran.append(step)
                return step not in broken

            return module.build(needs, run), ran


        def respects_order():
            result, ran = attempt(NEEDS)
            late = [step for step in ran for other in NEEDS[step] if ran.index(other) > ran.index(step)]
            return same((set(result.values()), len(ran), late), ({"done"}, 5, []))


        def cancels():
            result, ran = attempt(NEEDS, broken=["icons"])
            wanted = {"parser": "done", "icons": "failed", "manual": "done", "app": "cancelled", "package": "cancelled"}
            return same(result, wanted) or same(sorted(ran), ["icons", "manual", "parser"])


        def reports_circle():
            needs = {"release": ["docs"], "docs": ["examples"], "examples": ["tool"], "tool": ["docs"], "icons": []}
            ran = []
            try:
                result = module.build(needs, lambda step: ran.append(step) or True)
            except ValueError as error:
                text = str(error)
                missing = [s for s in ("docs", "examples", "tool") if s not in text]
                extra = [s for s in ("release", "icons") if s in text]
                if missing or extra:
                    return f"the message {text!r} lacks {missing} and wrongly names {extra}"
                return None if not ran else f"{ran} ran although the build is impossible"
            return f"no error, and the result {result} hides {sorted(set(needs) - set(result))}"


        check("every step runs after the steps it needs", respects_order)
        check("a failure cancels what depends on it, and nothing else", cancels)
        check("a circle is reported before anything runs", reports_circle)
        '''),
        "left_out": """
        The contest promises that there is no circle, or asks for `-1`. A person who gets `-1` cannot repair anything. The product has to say *which* steps wait for each other, and leave out those that only wait behind them.

        The contest also has no steps that fail. Here a failure must travel along the arrows and stop everything that builds on it, while independent work goes on.

        This model runs one step after another. With several workers, a step can fail while others are still running. Decide whether those may finish, and wait for them before you report the end. It also leaves out how long steps take, how much memory they share, and results from yesterday that could be reused.

        Before writing a scheduler, look at the size. For ten steps a script that stops at the first error may be all you need.
        """,
        "reverse": """
        Somebody plans the move of an office: “The painters must be done before the carpet, the carpet before the desks, the desks before the network people. And the painters want to see the desks first, because of the colours.”

        1. Write down the arrows. What does an arrow mean here, in one sentence?
        2. Where is the circle? Say it so that the person can act on it.
        3. The carpet arrives two days late. Which work stops, and which goes on?

        One answer: the painters wait for the desks, and through the carpet the desks wait for the painters. A photo of one desk breaks the circle. If the carpet is late, desks and network wait, and the painting goes on. The model leaves out that painters and electricians cannot work in the same room at the same time.
        """,
    },
    {
        "id": "bridge-priority-queue", "idea": "Priority queue", "task": "Schedule background tasks",
        "question": "Can the oldest low-priority job starve?", "exercise": "B06-E01", "lab": "E05-X04",
        "broken": '''
        """Chooses which background task runs next."""
        import heapq


        class Tasks:
            """Priority 0 is urgent, 9 can wait.

            One minute of waiting weighs as much as one step of priority. So a task of priority 9
            that was added 9 minutes ago is as important as an urgent one that comes in now.
            If two tasks are equally important, the one that was added first goes first.
            """

            def __init__(self):
                self.heap = []

            def add(self, name, priority, minute):
                heapq.heappush(self.heap, (priority, minute, name))

            def next(self, minute):
                """Removes the most important task at this minute and returns its name."""
                return heapq.heappop(self.heap)[-1]
        ''',
        "repaired": '''
        """Chooses which background task runs next."""
        import heapq


        class Tasks:
            """Priority 0 is urgent, 9 can wait.

            One minute of waiting weighs as much as one step of priority. So a task of priority 9
            that was added 9 minutes ago is as important as an urgent one that comes in now.
            If two tasks are equally important, the one that was added first goes first.
            """

            def __init__(self):
                self.heap = []

            def add(self, name, priority, minute):
                # At minute m the importance is priority - (m - minute). The m is the same for all
                # tasks, so priority + minute gives the same order and never has to be updated.
                heapq.heappush(self.heap, (priority + minute, minute, name))

            def next(self, minute):
                """Removes the most important task at this minute and returns its name."""
                return heapq.heappop(self.heap)[-1]
        ''',
        "check": script('''
        def order(*tasks, at):
            line = module.Tasks()
            for task in tasks:
                line.add(*task)
            return [line.next(at) for _ in tasks]


        def patience():
            """Every minute one new urgent task arrives, and one task is done."""
            line = module.Tasks()
            line.add("clean up", 9, 0)
            for minute in range(500):
                line.add(f"urgent {minute}", 0, minute)
                if line.next(minute) == "clean up":
                    return None if minute <= 9 else f"it had to wait until minute {minute}"
            return "after 500 minutes it has still not run"


        def many():
            rng = random.Random(15)
            for case in range(200):
                line, waiting, minute = module.Tasks(), [], 0
                for step in range(20):
                    minute += rng.randint(0, 3)
                    task = (f"t{step:02}", rng.randint(0, 9), minute)
                    line.add(*task)
                    waiting.append(task)
                    if rng.random() < 0.6:
                        best = min(waiting, key=lambda t: (t[1] - (minute - t[2]), t[2], t[0]))
                        waiting.remove(best)
                        got = line.next(minute)
                        if got != best[0]:
                            return f"minute {minute}: got {got}, wanted {best[0]} from {[best, *waiting]}"


        check("added together, the urgent one goes first", lambda: same(order(("backup", 9, 0), ("alarm", 0, 0), ("mail", 4, 0), at=0), ["alarm", "mail", "backup"]))
        check("equal priority, the older one goes first", lambda: same(order(("a", 3, 2), ("b", 3, 1), at=2), ["b", "a"]))
        check("a new urgent task still passes a young unimportant one", lambda: same(order(("backup", 9, 0), ("alarm", 0, 5), at=5), ["alarm", "backup"]))
        check("an old unimportant task is not passed for ever", patience)
        check("200 random days agree with the rule applied by hand", many)
        '''),
        "left_out": """
        A contest gives you all tasks and stops when the queue is empty. A service never stops. If urgent work arrives as fast as it is done, a task with a low priority waits for ever, and no single decision was wrong.

        The repair changes one line, because all tasks age at the same speed. Then the order between two waiting tasks never changes, and a fixed key is enough. If some tasks should age faster than others, this trick fails, and you have to look at the tasks again.

        Ageing decides *who waits*. It does not create time. If more work arrives than can be done, the line grows, and the only honest answers are more workers or fewer tasks.

        The model also leaves out tasks that run for an hour. An urgent task cannot pass one that has already started. Watch the age of the oldest waiting task, because it shows starvation long before the first complaint.
        """,
        "reverse": """
        A repair shop for bicycles says: “Urgent repairs first, of course. But last month a man waited five weeks for a new bell, and he was angry.”

        1. Which rule does the shop use today? Write it as a sort key.
        2. Invent one week in which this rule never reaches the bell.
        3. Propose a rule with one number in it. What does this number promise, and to whom?

        One answer: every day of waiting counts like one step of urgency, on a scale from 0 to 14. Then a bell is passed by new urgent work for two weeks at most. The shop chooses the 14, because it is a promise to customers. The model leaves out that a bell takes five minutes and could be done in between.
        """,
    },
    {
        "id": "bridge-union-find", "idea": "DSU", "task": "Track merged customer groups in synthetic data",
        "question": "What happens when a merge must be undone?", "exercise": "B06-E10", "lab": "E06-X05",
        "broken": '''
        """Which customer records belong to the same person? All records here are invented."""


        class Customers:
            def __init__(self):
                self.parent = {}
                self.links = {}                # merge id -> the link it created

            def root(self, record):
                self.parent.setdefault(record, record)
                while self.parent[record] != record:
                    self.parent[record] = self.parent[self.parent[record]]
                    record = self.parent[record]
                return record

            def merge(self, merge_id, a, b):
                """Somebody decided that a and b are the same person."""
                a, b = self.root(a), self.root(b)
                if a != b:
                    self.parent[b] = a
                    self.links[merge_id] = b

            def undo(self, merge_id):
                """This one decision was a mistake. All other decisions stay valid."""
                if merge_id in self.links:
                    b = self.links.pop(merge_id)
                    self.parent[b] = b

            def same(self, a, b):
                return self.root(a) == self.root(b)
        ''',
        "repaired": '''
        """Which customer records belong to the same person? All records here are invented."""


        class Customers:
            def __init__(self):
                self.decisions = {}            # merge id -> (a, b), exactly as it was decided
                self.parent = {}

            def root(self, record):
                self.parent.setdefault(record, record)
                while self.parent[record] != record:
                    self.parent[record] = self.parent[self.parent[record]]
                    record = self.parent[record]
                return record

            def merge(self, merge_id, a, b):
                """Somebody decided that a and b are the same person."""
                self.decisions[merge_id] = (a, b)
                self.parent[self.root(b)] = self.root(a)

            def undo(self, merge_id):
                """This one decision was a mistake. All other decisions stay valid."""
                self.decisions.pop(merge_id, None)
                self.parent = {}               # the groups are only a result, so compute them again
                for a, b in self.decisions.values():
                    self.parent[self.root(b)] = self.root(a)

            def same(self, a, b):
                return self.root(a) == self.root(b)
        ''',
        "check": script('''
        def after(*steps):
            """A step is (id, a, b) for a merge, or just an id for undoing it."""
            customers = module.Customers()
            for step in steps:
                if isinstance(step, tuple):
                    customers.merge(*step)
                else:
                    customers.undo(step)
            return customers


        def groups(customers, *pairs):
            return "".join("y" if customers.same(*pair) else "n" for pair in pairs)


        def many():
            rng = random.Random(33)
            for case in range(300):
                customers, valid, story = module.Customers(), {}, []
                for step in range(8):
                    if valid and rng.random() < 0.35:
                        gone = rng.choice(sorted(valid))
                        del valid[gone]
                        customers.undo(gone)
                        story.append(f"undo {gone}")
                    else:
                        pair = tuple(rng.sample("ABCDE", 2))
                        valid[step] = pair
                        customers.merge(step, *pair)
                        story.append(f"{step}: {pair[0]}{pair[1]}")
                for a in "ABCDE":
                    near, new = {a}, True
                    while new:
                        new = {y for x, y in [*valid.values(), *((q, p) for p, q in valid.values())] if x in near} - near
                        near |= new
                    for b in "ABCDE":
                        if customers.same(a, b) != (b in near):
                            return f"after {'; '.join(story)}: {a} and {b} should be {'together' if b in near else 'apart'}"


        check("merging without undo", lambda: same(groups(after((1, "A", "B"), (2, "C", "D"), (3, "B", "C")), "AD", "AE"), "yn"))
        check("undoing the latest merge", lambda: same(groups(after((1, "A", "B"), (2, "C", "D"), 2), "AB", "CD"), "yn"))
        check("undoing an older merge keeps the later ones", lambda: same(groups(after((1, "A", "B"), (2, "B", "C"), (3, "C", "D"), 2), "AB", "CD", "AC"), "yyn"))
        check("two decisions support the same group, one is undone", lambda: same(groups(after((1, "A", "B"), (2, "A", "B"), 1), "AB"), "y"))
        check("300 random stories agree with following the decisions", many)
        '''),
        "left_out": """
        Union-find forgets on purpose. It keeps one arrow for each record and throws away why two groups were joined. That makes it fast, and it makes a single merge impossible to take out.

        The repair keeps the decisions as facts and treats the groups as a result that can be computed again. For some thousand decisions, computing everything after an undo takes a fraction of a second. If undoing is frequent and always takes back the *latest* merge, a union-find with a log is faster. For taking back any merge at any time there are heavier structures, and you should see a measured need first.

        The harder question is outside the code. While the two records were one, orders and notes were added. To whom do they belong after the split? This can only be answered if each order still names the original record. So never delete the old number when you merge.
        """,
        "reverse": """
        A family historian says: “I have 4,000 names from church books. Often two entries are the same person. I decide it by hand. Last week I noticed that a decision from March was wrong, and I had to start again.”

        1. What are the facts here, and what is only a conclusion?
        2. Show with four names how one wrong decision puts two families together.
        3. What must be stored with each decision, so that somebody can doubt it in ten years?

        One answer: facts are the entries and the decisions, each with a date, a reason and the two entries. Persons are groups that follow from them. Undoing removes one decision and computes the groups again. The model leaves out “perhaps”. A historian also needs decisions that count as uncertain.
        """,
    },
    {
        "id": "bridge-dynamic-programming", "idea": "Dynamic programming", "task": "Plan a project under a capacity budget",
        "question": "Which dependencies make the recurrence invalid?", "exercise": "B06-E04", "lab": "E01-X02",
        "broken": '''
        """Which features fit into the next release?"""


        def best_value(features, days):
            """features: name -> (days of work, value, names of the features it needs).

            Returns the largest total value that can be built within `days`.
            A feature can only be built if everything it needs is built as well.
            There are at most 15 features.
            """
            best = [0] * (days + 1)
            for work, value, needs in features.values():
                for free in range(days, work - 1, -1):
                    best[free] = max(best[free], best[free - work] + value)
            return best[days]
        ''',
        "repaired": '''
        """Which features fit into the next release?"""
        from itertools import combinations


        def best_value(features, days):
            """features: name -> (days of work, value, names of the features it needs).

            Returns the largest total value that can be built within `days`.
            A feature can only be built if everything it needs is built as well.
            There are at most 15 features.
            """
            best = 0
            for size in range(len(features) + 1):
                for chosen in combinations(features, size):          # at most 32,768 choices in all
                    work = sum(features[name][0] for name in chosen)
                    complete = all(other in chosen for name in chosen for other in features[name][2])
                    if work <= days and complete:
                        best = max(best, sum(features[name][1] for name in chosen))
            return best
        ''',
        "check": script('''
        SHOP = {
            "accounts": (5, 0, []),
            "wish list": (2, 6, ["accounts"]),
            "order history": (3, 7, ["accounts"]),
            "dark mode": (3, 4, []),
            "print view": (2, 3, []),
        }


        def by_deciding(features, days):
            """Another method: decide feature by feature, and look at the needs at the end."""
            names = list(features)

            def go(i, left, picked):
                if left < 0:
                    return 0
                if i == len(names):
                    ok = all(set(features[n][2]) <= picked for n in picked)
                    return sum(features[n][1] for n in picked) if ok else 0
                return max(go(i + 1, left, picked), go(i + 1, left - features[names[i]][0], picked | {names[i]}))

            return go(0, days, frozenset())


        def many():
            rng = random.Random(12)
            for case in range(200):
                names = "ABCDEFG"[:rng.randint(1, 7)]
                features = {n: (rng.randint(1, 5), rng.randint(0, 9), [m for m in names[:i] if rng.random() < 0.3]) for i, n in enumerate(names)}
                days = rng.randint(0, 14)
                got, wanted = module.best_value(features, days), by_deciding(features, days)
                if got != wanted:
                    return f"{features} in {days} days: got {got}, wanted {wanted}"


        check("features without needs", lambda: same(module.best_value({"a": (3, 5, []), "b": (4, 6, []), "c": (2, 3, [])}, 6), 9))
        check("7 days: the wish list needs the accounts", lambda: same(module.best_value(SHOP, 7), 7))
        check("10 days: the accounts are paid once and used twice", lambda: same(module.best_value(SHOP, 10), 13))
        check("nothing fits into 0 days", lambda: same(module.best_value(SHOP, 0), 0))
        check("200 random plans agree with another method", many)
        '''),
        "left_out": """
        The recurrence says: with `free` days left, the best value depends only on `free`. This is true when features have nothing to do with each other. As soon as one needs another, it also matters *what* has been chosen, and the number of days is not enough to know that.

        Adding the 5 days for the accounts to each feature that needs them is a tempting repair. Then two such features pay for the accounts twice, and the plan becomes too careful.

        With 15 features you can try all 32,768 choices, and the code can be read by everybody. For 40 features you would need more: if each feature needs at most one other, a table over the tree of needs works.

        The largest error is not in the algorithm. “3 days” and “value 7” are guesses. Try the plan with each estimate increased by half. If the choice changes, talk about the estimates and not about the code.
        """,
        "reverse": """
        A friend plans a flat with 3,000 euros: “The lamp gives the most joy for the money, then the shelf. But the shelf needs the drill, and with the drill I could also hang the lamp myself and save the electrician.”

        1. What is limited, what has a value, and which things need each other?
        2. Show with real prices that buying the best value for each euro first can go wrong.
        3. Which sentence of your friend does not fit into “needs” at all?

        One answer: money is limited, joy is the value, and the shelf needs the drill. The drill also makes the lamp *cheaper*, so a price depends on another choice. With six wishes, write down all combinations that make sense. The model leaves out that joy does not add up: the second lamp gives less than the first.
        """,
    },
    {
        "id": "bridge-string-matching", "idea": "String matching", "task": "Search a notebook",
        "question": "How should normalized Unicode offsets map back to the source?", "exercise": "B07-E11", "lab": "E02-X02",
        "broken": '''
        """Search in a notebook. The editor marks text[start:end] for each hit."""
        import unicodedata


        def plain(text):
            """Small letters without accents: Café becomes cafe, and Straße becomes strasse."""
            parts = unicodedata.normalize("NFD", text.casefold())
            return "".join(c for c in parts if not unicodedata.combining(c))


        def find(text, query):
            """All hits from left to right, as pairs (start, end) of positions in `text`.

            Capital letters and accents make no difference. Hits do not overlap.
            text[start:end] must be the piece that a person sees as the hit, with its accents.
            """
            text, query = plain(text), plain(query)
            hits = []
            start = text.find(query) if query else -1
            while start != -1:
                hits.append((start, start + len(query)))
                start = text.find(query, start + len(query))
            return hits
        ''',
        "repaired": '''
        """Search in a notebook. The editor marks text[start:end] for each hit."""
        import unicodedata


        def plain(text):
            """Small letters without accents: Café becomes cafe, and Straße becomes strasse."""
            parts = unicodedata.normalize("NFD", text.casefold())
            return "".join(c for c in parts if not unicodedata.combining(c))


        def find(text, query):
            """All hits from left to right, as pairs (start, end) of positions in `text`.

            Capital letters and accents make no difference. Hits do not overlap.
            text[start:end] must be the piece that a person sees as the hit, with its accents.
            """
            letters, origin = [], []           # origin[k] is the place in `text` that letters[k] came from
            for place, character in enumerate(text):
                for letter in plain(character):
                    letters.append(letter)
                    origin.append(place)
            letters, query = "".join(letters), plain(query)
            hits = []
            found = letters.find(query) if query else -1
            while found != -1:
                start, end = origin[found], origin[found + len(query) - 1] + 1
                while end < len(text) and unicodedata.combining(text[end]):
                    end += 1                   # an accent belongs to the letter before it
                if not hits or start >= hits[-1][1]:
                    hits.append((start, end))
                found = letters.find(query, found + len(query))
            return hits
        ''',
        "check": script('''
        ACCENT = "\\u0301"                          # a separate accent that is drawn on the letter before it


        def marked(text, query):
            return [text[start:end] for start, end in module.find(text, query)]


        check("plain text", lambda: same(module.find("one tone, one ton", "one"), [(0, 3), (5, 8), (10, 13)]))
        check("capital letters and accents make no difference", lambda: same(marked("Café, CAFE, café", "cafe"), ["Café", "CAFE", "café"]))
        check("a hit behind a letter that becomes two", lambda: same(marked("Straße nach Köln", "koln"), ["Köln"]))
        check("a hit behind a separate accent", lambda: same(marked("Cafe" + ACCENT + " menu", "menu"), ["menu"]))
        check("a separate accent is marked with its letter", lambda: same(marked("Cafe" + ACCENT + " menu", "CAFÉ"), ["Cafe" + ACCENT]))
        check("half of a letter marks the whole letter once", lambda: same(marked("Fuß", "s"), ["ß"]))
        check("an empty query finds nothing", lambda: same(module.find("abc", ""), []))
        '''),
        "left_out": """
        A contest text consists of small letters, and position 5 means one thing. Here there are two texts: the one a person wrote, and the simplified one that is searched. `ß` becomes two letters, and a separate accent disappears. From there on, all positions are shifted.

        So remember for each simplified letter where it came from. This costs one number for each letter. Which matching method you use afterwards does not matter. `str.find` is enough for a notebook, and a prefix function would have the same problem with positions.

        Some questions remain. In Swedish `ö` is a letter of its own, and a person may not want to find it with `o`. What looks like one sign can consist of several code points, for example a flag. And the editor may count differently from Python: Cocoa text on the Mac counts in units of 16 bits, so many emoji have length 2. Convert at the border between the two, in one place.
        """,
        "reverse": """
        A choir has 900 songs in one long file and says: “If I type *cafe*, I want to see all lines with it, with the word in colour. It should also find *café*. And please do not colour the wrong letters, as the old program did.”

        1. Which two texts does your model have, and what connects them?
        2. Find the shortest line for which the old program colours the wrong letters.
        3. The singers search 20 times in an evening. Is a fast method needed?

        One answer: the original line, a simplified line, and a list with one origin for each simplified letter. A line with a single `ß` before the word is enough to shift the colour. 900 songs are perhaps two million characters, so searching through all of them takes a moment and no index is necessary. The model leaves out typing errors, and those are what the singers will ask about next.
        """,
    },
]

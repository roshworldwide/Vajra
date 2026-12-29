"""Patch reviews 9 to 12. The helper at the top is the same small check frame as in part 1."""
import textwrap

HEAD = '''import sys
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


patches = [
    {
        "id": "patch-import-amounts", "title": "An import that never stops", "good": False, "kind": "Swallowed error",
        "request": """
        One bad line stops the whole import of the cash book. Please let it go on. `load_amounts` should return two lists: the amounts, and the numbers of all lines that could not be read. The treasurer corrects those lines by hand.
        """,
        "claim": """
        The import now always finishes. Lines without a name or without an amount are reported with their number. If an amount is not a clean number, 0 is used, so that the sum stays correct. I tried it with three broken files.
        """,
        "before": '''
        """Import of a cash book. A line looks like this: coffee;3.50"""


        def load_amounts(lines):
            """[(name, cents), ...]"""
            amounts = []
            for line in lines:
                name, text = line.split(";")
                amounts.append((name, round(float(text) * 100)))
            return amounts
        ''',
        "after": '''
        """Import of a cash book. A line looks like this: coffee;3.50"""


        def load_amounts(lines):
            """Returns ([(name, cents), ...], [numbers of unreadable lines])."""
            amounts, unreadable = [], []
            for number, line in enumerate(lines, start=1):
                name, _, text = line.partition(";")
                if not name or not text:
                    unreadable.append(number)
                    continue
                try:
                    cents = round(float(text) * 100)
                except ValueError:
                    cents = 0
                amounts.append((name, cents))
            return amounts, unreadable
        ''',
        "check": script('''
        check("good lines arrive in cents", lambda: same(module.load_amounts(["coffee;3.50", "tea;2"]), ([("coffee", 350), ("tea", 200)], [])))
        check("a line without an amount is reported", lambda: same(module.load_amounts(["coffee;3.50", "tea"]), ([("coffee", 350)], [2])))
        check("an amount with a comma is reported", lambda: same(module.load_amounts(["rent;12,50", "tea;2"]), ([("tea", 200)], [1])))
        '''),
        "why": """
        `rent;12,50` becomes 0 cents, and nobody hears about it. The sum does not “stay correct”. It is 12.50 too low, and the list for the treasurer is empty. The old program was annoying and honest. The new one is friendly and wrong.

        A zero is a valid amount. Once it is stored, nobody can tell an invented zero from a real one. This is why a replacement value is more dangerous than a missing line.

        The repair is small: in the `except` branch, add the number to `unreadable` and go on with the next line. When a patch says “never stops”, look for each place where it gives up, and ask who is told.
        """,
        "unseen": """
        A thermometer sometimes sends an empty text instead of a number. A program computes the daily average. Compare three ways to deal with the gap: use 0, repeat the last value, leave it out. Write for each what the person looking at the average should be told.
        """,
    },
    {
        "id": "patch-top-ten", "title": "Ten out of half a million", "good": True, "kind": "Sound speed-up",
        "request": """
        The start page shows the 10 best of 500,000 players. `top` sorts all of them for that. Please make it cheaper. The result must be exactly the same, also for players with equal points. `n` is between 0 and 100.
        """,
        "claim": """
        `heapq.nlargest` keeps only the best `n` while it walks through the list. The documentation says that it is equivalent to sorting with `reverse=True` and cutting off after `n`. So players with equal points keep their order, too.
        """,
        "before": '''
        """High scores."""


        def top(players, n):
            """The n best players. With equal points the one who comes first in the list."""
            return sorted(players, key=lambda p: p["points"], reverse=True)[:n]
        ''',
        "after": '''
        """High scores."""
        import heapq


        def top(players, n):
            """The n best players. With equal points the one who comes first in the list."""
            return heapq.nlargest(n, players, key=lambda p: p["points"])
        ''',
        "check": script('''
        import random
        from itertools import product


        def slow_top(points, n):
            """Picks the best remaining player n times. The first one wins a tie."""
            left, picked = list(range(len(points))), []
            while left and len(picked) < n:
                best = left[0]
                for i in left:
                    if points[i] > points[best]:
                        best = i
                left.remove(best)
                picked.append(best)
            return picked


        def all_small():
            for length in range(6):
                for points in product((1, 2, 3), repeat=length):
                    players = [{"id": i, "points": p} for i, p in enumerate(points)]
                    for n in range(8):
                        got = [p["id"] for p in module.top(players, n)]
                        if got != slow_top(points, n):
                            return f"points {points}, n = {n}: got players {got}, wanted {slow_top(points, n)}"


        class Points:
            """A number that counts how often it is compared."""
            compared = 0

            def __init__(self, value):
                self.value = value

            def __lt__(self, other):
                Points.compared += 1
                return self.value < other.value

            def __gt__(self, other):
                Points.compared += 1
                return self.value > other.value

            def __eq__(self, other):
                Points.compared += 1
                return self.value == other.value


        def effort():
            rng = random.Random(7)
            players = [{"id": i, "points": Points(rng.randrange(10 ** 6))} for i in range(20_000)]
            Points.compared = 0
            module.top(players, 10)
            return None if Points.compared <= 3 * 20_000 else f"{Points.compared:,} comparisons for 20,000 players"


        check("364 small lists with many ties agree with picking by hand", all_small)
        check("at most three comparisons for each player", effort)
        '''),
        "why": """
        Two things could go wrong here, and the check looks at both. The first is the order of equal players. The second is `n` larger than the list. Both agree with the old version on all small lists.

        The claim points to a sentence in the documentation that you can read yourself. That is what a good claim looks like. `sorted` with `reverse=True` keeps equal elements in their old order, and `nlargest` promises the same.

        There is one difference: for a negative `n` the slice `[:n]` returns nearly everything, and `nlargest` returns nothing. The request limits `n` to 0 to 100, so it does not matter. A careful reviewer writes it down and accepts the patch.

        How much time it saves on your computer is not said, and nobody claimed a number. Measure it before you put one into the release notes.
        """,
        "unseen": """
        You need the 5 smallest and the 5 largest values of a long file that you may read only once. Sketch the program. Then say for which file sizes you would rather sort everything, and why.
        """,
    },
    {
        "id": "patch-part-of-name", "title": "Find Omar with “mar”", "good": False, "kind": "Unsafe text inside SQL",
        "request": """
        The search for members only finds complete names. Please let it find parts of a name: `mar` should find Marie and Omar. A club must still see only its own members.
        """,
        "claim": """
        The search uses `LIKE` now. The percent signs have to stand inside the text, so the name is put in directly. The club is still a parameter. I remove semicolons, so nobody can start a second statement.
        """,
        "before": '''
        """Members of all clubs in one table."""


        def find_members(db, club, name):
            """Names of the members of `club` who are called `name`."""
            rows = db.execute("SELECT name FROM members WHERE club = ? AND name = ? ORDER BY name", (club, name))
            return [row[0] for row in rows]
        ''',
        "after": '''
        """Members of all clubs in one table."""


        def find_members(db, club, name):
            """Names of the members of `club` whose name contains `name`."""
            part = name.strip().replace(";", "")
            rows = db.execute(f"SELECT name FROM members WHERE club = ? AND name LIKE '%{part}%' ORDER BY name", (club,))
            return [row[0] for row in rows]
        ''',
        "check": script('''
        import sqlite3

        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE members (name TEXT, club TEXT)")
        db.executemany("INSERT INTO members VALUES (?, ?)", [("Marie", "judo"), ("Omar", "judo"), ("Lea O'Neill", "judo"), ("Marek", "chess")])


        def find(text):
            return module.find_members(db, "judo", text)


        def foreign():
            got = find("x' OR club LIKE '")
            return None if "Marek" not in got else f"the judo club received {got}"


        check("part of a name", lambda: same(find("mar"), ["Marie", "Omar"]))
        check("a name with an apostrophe", lambda: same(find("O'Neill"), ["Lea O'Neill"]))
        check("no search text shows members of another club", foreign)
        '''),
        "why": """
        The apostrophe is the first sign. A search for `O'Neill` ends the text too early, and the database reports an error. Where an honest name can break out of the text, a dishonest one can write the rest of the statement. One search text gives the judo club the members of all clubs. Taking away semicolons does not help, because no second statement is needed.

        The reason given for it is wrong as well. The percent signs can stay in the statement while the name stays a parameter: `name LIKE '%' || ? || '%'`.

        Then one question is left. `%` and `_` have a special meaning for `LIKE`. A search for `_` would find everybody. This shows no foreign members, so it is a small fault. `instr(lower(name), lower(?)) > 0` avoids it.

        Never try to clean text for SQL yourself. Keep it out of the statement.
        """,
        "unseen": """
        A page shows all bookings whose numbers the user has ticked, between 1 and 50 of them. Write the statement with `WHERE id IN (...)` so that only parameters carry values. What should happen if nothing is ticked?
        """,
    },
    {
        "id": "patch-two-invoices", "title": "Two invoices for one order", "good": True, "kind": "Sound, although it removes the retry",
        "request": """
        Some customers receive two or three invoices for one order. It happens when the invoice service is slow. The service cannot recognise a repeated request. It has `find(order_id)`, which returns the invoice numbers of an order, and it finishes or drops each request within one minute.

        Please make sure that an order gets one invoice. Our nightly job can call a new function for open orders.
        """,
        "claim": """
        `create_invoice` no longer tries again. After a timeout it reports `OutcomeUnknown`, because the invoice may exist. The nightly job calls `settle`, which looks first and creates an invoice only if there is none. Some orders will now wait until the night. I think this is better than a double invoice.
        """,
        "before": '''
        """Invoices are created by another service."""


        def create_invoice(service, order):
            """Returns the number of the new invoice."""
            for attempt in range(3):
                try:
                    return service.create(order["id"], order["cents"])
                except TimeoutError:
                    continue
            raise RuntimeError(f"no invoice for order {order['id']}")
        ''',
        "after": '''
        """Invoices are created by another service."""


        class OutcomeUnknown(RuntimeError):
            """No answer in time. The invoice may exist or not."""


        def create_invoice(service, order):
            """Returns the number of the new invoice, or raises OutcomeUnknown."""
            try:
                return service.create(order["id"], order["cents"])
            except TimeoutError as error:
                raise OutcomeUnknown(f"order {order['id']}") from error


        def settle(service, order):
            """For orders with an unknown outcome, at least one minute after the last attempt."""
            numbers = service.find(order["id"])
            return numbers[0] if numbers else create_invoice(service, order)
        ''',
        "check": script('''
        ORDER = {"id": "K-17", "cents": 4200}


        class Service:
            """Plays one step for each request: ok, late (invoice created, answer lost) or lost (nothing created)."""

            def __init__(self, *plan):
                self.plan, self.invoices = list(plan), []

            def create(self, order_id, cents):
                step = self.plan.pop(0) if self.plan else "ok"
                if step != "lost":
                    self.invoices.append((f"R{len(self.invoices) + 1}", order_id))
                if step != "ok":
                    raise TimeoutError
                return self.invoices[-1][0]

            def find(self, order_id):
                return [number for number, order in self.invoices if order == order_id]


        def day_and_night(*plan):
            """One attempt during the day, then the nightly job until the order is settled."""
            service = Service(*plan)
            try:
                module.create_invoice(service, ORDER)
            except RuntimeError:
                for night in range(5):
                    try:
                        module.settle(service, ORDER)
                        break
                    except RuntimeError:
                        continue
            return same(len(service.invoices), 1)


        def old_handler():
            try:
                module.create_invoice(Service("lost", "lost", "lost"), ORDER)
            except RuntimeError:
                return None
            return "no error was raised"


        check("a quick answer gives one invoice", lambda: day_and_night("ok"))
        check("created, but the answer was lost: one invoice", lambda: day_and_night("late", "late"))
        check("nothing created, answer lost: one invoice in the end", lambda: day_and_night("lost", "lost"))
        check("lost, then late: one invoice", lambda: day_and_night("lost", "late"))
        check("callers that catch RuntimeError still work", old_handler)
        '''),
        "why": """
        At first sight the patch makes the program weaker: it gives up earlier. But the old loop treated silence as “nothing happened”. The service had created the invoice, only the answer was too late, and each new attempt created another one.

        The new version says what it knows: the outcome is unknown. Later it asks the service for the facts. The waiting time matters. Within the first minute `find` could return nothing although an invoice is on its way. The request names this minute, and `settle` repeats it in its description.

        `OutcomeUnknown` is a kind of `RuntimeError`, so existing callers still catch it. One thing is left for you: check that the nightly job really collects these orders. The best solution would be a key that the service recognises. That needs a change on their side.
        """,
        "unseen": """
        A program sends a text message and gets no answer. Compare three plans: send again, never send again, ask a person. Name one kind of message for which each plan is the right one.
        """,
    },
]

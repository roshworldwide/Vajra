"""E08 lessons: distributed systems and system design."""
from authoring import lesson

lesson(
    id="E08-L01", title="When do you say “done”?", skill="delivery-guarantees", minutes=22,
    objective="Predict for every possible crash point whether a task is lost, done once or done twice, and name what the receiver must add to get one effect.",
    retrieve=("Two steps belong together, and a program can stop between them. How many different states can you find afterwards?", "Three: neither step, only the first, or both. The middle one causes the trouble."),
    first="""
    A robot waters a greenhouse. A list on the wall says "water bed 3". The robot has two things to do. It waters the bed, and it crosses the line off the list. Its battery may fail at any moment, and then somebody restarts it. It remembers nothing. It only reads the list.

    If it crosses the line off first and then stops, the bed stays dry. If it waters first and then stops, the line is still there, and the bed is watered twice.

    There is no third order. A program that takes tasks from a **queue** has the same two steps: do the work, and send an **acknowledgement**, which means "you can forget this task". The picture stops working at one point: a person sees that the soil is wet. The queue sees only the acknowledgement.
    """,
    build="""
    **Input:** a task that is offered again until it is acknowledged. **Output:** how often the effect happens. **State:** is the task still on the list?

    | The robot stops | Acknowledge first | Acknowledge last |
    |---|---|---|
    | before both steps | 1 effect | 1 effect |
    | between the steps | **0 effects** | **2 effects** |
    | after both steps | 1 effect | 1 effect |

    The two columns have names:

    - **At most once:** never twice, but perhaps never. Good for a sensor value that is replaced a second later.
    - **At least once:** never lost, but perhaps twice. Good for anything that must not disappear.

    A lost acknowledgement looks the same to the queue as a crash between the steps. So "acknowledge last" can also repeat a task when no program has crashed.

    **The way to one effect:** deliver at least once, and let the *receiver of the effect* recognise a repetition. Each task gets an id. The valve of bed 3 remembers the ids it has served. Remembering and opening must be one step that cannot be divided.

    **Invariant for "acknowledge last":** as long as the effect is not certain, the task is still on the list.
    """,
    reason="""
    **Why no order gives exactly one:** the two steps happen in two places. Whatever comes first can happen alone. A third step such as "note that I am about to begin" only adds a new gap.

    **Why the receiver can solve it:** it owns the effect and the memory. If both change together, no gap is left. The queue then may repeat as often as it likes.

    **How to test it.** Do not wait for a lucky crash. Number the steps and stop before each of them in turn. A run with *k* steps has only k + 1 cases, so you can try them all.

    **Counterexample.** "Our queue promises exactly once." Such a promise ends at the border of the queue. An email, a payment or a valve outside is not part of it.

    **Edge cases.** The order of two tasks can change, because a repeated task arrives late. Two robots can receive the same task if the first one is slow. And a task that always crashes the robot comes back for ever. After a fixed number of attempts, put it aside where a person will see it.

    **Cost.** The receiver needs memory for ids. It must keep them at least as long as a repetition can arrive.

    **Choice.** Ask what is worse, a missing effect or a double one. If both are bad, you need the id.
    """,
    code='''
    def run(order, crash_before, valve_remembers=False):
        """How often is the bed watered? The robot stops once, before the step with this number."""
        on_the_list = True
        watered = 0
        step = 0
        while on_the_list:
            for action in order:
                step += 1
                if step == crash_before:
                    break
                if action == "acknowledge":
                    on_the_list = False
                elif not (valve_remembers and watered):
                    watered += 1
        return watered

    first = ("acknowledge", "water")
    last = ("water", "acknowledge")
    crashes = ("never", 1, 2, 3)
    print("acknowledge first:", [run(first, c) for c in crashes])
    print("acknowledge last: ", [run(last, c) for c in crashes])
    print("last, with memory:", [run(last, c, valve_remembers=True) for c in crashes])
    ''',
    lines={
        5: "The number of steps continues after a restart. So the robot stops once and not in every round.",
        6: "The queue knows one thing only: has somebody acknowledged? Until then it offers the task again.",
        10: "A crash ends the round here. The next round starts from the list, because the robot has no other memory.",
        12: "From here on nobody will offer the task again, whether the bed is wet or dry.",
        13: "The valve compares and opens in one step. Here one task exists, so “has watered” stands for “knows this id”.",
        19: "All cases, not one lucky example. The third entry is the gap between the two steps.",
    },
    predict=("The robot waters first and acknowledges last. It stops before step 2. How often is the bed watered?", "Twice. The task is still on the list, so the restarted robot begins again."),
    blanks=[(6, "on_the_list", "What does the queue look at before it offers the task again?"), (13, "valve_remembers and watered", "When does the valve stay closed?")],
    mistake=('''
    def run(crash_before):
        on_the_list, watered, step = True, 0, 0
        while on_the_list:
            seen = set()                    # the robot starts and remembers what it has done
            for action in ("water", "acknowledge"):
                step += 1
                if step == crash_before:
                    break
                if action == "acknowledge":
                    on_the_list = False
                elif "bed 3" not in seen:
                    watered += 1
                    seen.add("bed 3")
        return watered

    print("robot with a memory:", [run(c) for c in ("never", 1, 2, 3)])
    ''', "The third number is still 2. The memory is lost in exactly the crash for which it was made.",
             "Keep the memory where the effect is, and change both in one step that survives a restart."),
    checks=[
        ("A bank message must never get lost. A second copy can be recognised by its number. Which order do you choose?", ["Acknowledge first", "Acknowledge last", "The order does not matter"], 1, "At least once, together with a receiver that recognises the number, gives one effect."),
        ("No program has crashed, and a task still arrives twice. How is that possible?", ["It is not possible", "The acknowledgement was lost", "The list was sorted"], 1, "The queue cannot tell a lost acknowledgement from a crash. It must repeat."),
        ("A thermometer sends a value every second. One value is lost. What is the sensible promise?", ["At most once", "At least once, with a table of ids", "Stop until it is found"], 0, "The next value replaces it. More effort would buy nothing."),
    ],
    exit="E08-X01", transfer="E08-X06",
    card=("Work and acknowledgement are two steps. What does each order promise, and who can turn it into one effect?", "Acknowledge first: at most once. Last: at least once. One effect needs a receiver that stores the id together with the effect."),
    prereqs=("E05-L01",),
    glossary={"queue": "a list of tasks that offers each task until somebody acknowledges it", "acknowledgement": "the message “this task is finished, forget it”", "at least once": "never lost, perhaps repeated", "at most once": "never repeated, perhaps lost"},
)

lesson(
    id="E08-L02", title="A receipt in the same drawer", skill="durable-deduplication", minutes=26,
    objective="Change a handler so that a repeated event has one effect, by storing a receipt and the effect in one transaction, and prove it with a crash at every point.",
    retrieve=("What does a transaction promise if the program stops before the commit?", "None of its changes remain. After the commit, all of them do."),
    first="""
    A café gives a free coffee for ten stamps. The till sends an event for each coffee: "event 71: one stamp for Mia". The line is bad, so the till sends an event again if it hears no answer. Mia is happy. The owner is not.

    So the person at the card box writes down each event number, and looks before stamping. That helps, unless the phone rings between writing and stamping. Then the number is in the book and the stamp is missing. In the other order the stamp is there twice.

    The solution is one drawer. The number and the stamp go in together, or neither does. In a database this drawer is a **transaction**, and the number in the book is called a **receipt**. The picture stops working at one point: a person can be interrupted for an hour. A database undoes the half-finished work by itself.
    """,
    build="""
    **Before the change.** The handler adds a stamp for each arrival. Two arrivals of one event give two stamps.

    **The change, in four parts:**

    1. A table `receipts` with the event id as **primary key**. The database then guarantees that an id exists only once, also when two workers arrive together.
    2. Begin a transaction. Insert the receipt.
    3. If the receipt is new, add the stamp. If it existed, change nothing.
    4. Commit. Acknowledge only after that.

    Follow a crash at each point:

    | The program stops | On disk | After the next delivery |
    |---|---|---|
    | after the receipt, before the stamp | nothing | 1 stamp |
    | after the stamp, before the commit | nothing | 1 stamp |
    | after the commit, before the acknowledgement | receipt and stamp | 1 stamp, the receipt is found |

    **Invariant:** the number of stamps on disk is the number of receipts on disk. It holds at every moment, because both change in one commit.

    A repeated event is a success and not an error. The handler acknowledges it, and the queue stops asking.
    """,
    reason="""
    **Correct:** let an event arrive any number of times. The first attempt that commits stores the receipt and the stamp. Each later attempt finds the receipt and changes nothing. Each earlier attempt left nothing behind. So there is exactly one stamp, provided that the queue repeats until one attempt succeeds.

    **What is an event id?** It must name what happened in the world, here one coffee sold. If the till makes a new id for each attempt, every repetition looks new. If the id is built from the customer and the hour, two real coffees become one.

    **Same id, other content.** Event 71 says Mia, and later event 71 says Noah. That is not a repetition. Compare the stored content, stop, and tell a person. Silence would hide a fault at the sender.

    **Cost.** One more insert for each event, in the same commit. The table grows. You may delete old receipts only when no repetition can come any more, so ask how long the queue keeps events.

    **Alternative.** Some effects need no receipt. "Set the address to 5 Lime Street" gives the same state however often it runs. Adding does not. A change with a version number is a third way.

    **Limit.** The drawer holds only what is inside this database. An email or a payment is outside. For those the receiver needs its own key, or you must compare both sides later.
    """,
    code='''
    import sqlite3

    class Crash(Exception):
        pass

    def new_cafe():
        db = sqlite3.connect(":memory:", isolation_level=None)
        db.execute("CREATE TABLE receipts (event TEXT PRIMARY KEY, card TEXT NOT NULL)")
        db.execute("CREATE TABLE cards (card TEXT PRIMARY KEY, stamps INTEGER NOT NULL)")
        db.execute("INSERT INTO cards VALUES ('mia', 0)")
        return db

    def handle(db, event, card, stop_at):
        def point(number):
            if number == stop_at:
                raise Crash
        db.execute("BEGIN IMMEDIATE")
        try:
            new = db.execute("INSERT INTO receipts VALUES (?, ?) ON CONFLICT DO NOTHING", (event, card)).rowcount
            point(1)
            if new:
                db.execute("UPDATE cards SET stamps = stamps + 1 WHERE card = ?", (card,))
            point(2)
            db.execute("COMMIT")
        except Crash:
            db.execute("ROLLBACK")
            raise
        point(3)

    for stop_at in (0, 1, 2, 3):
        db, deliveries = new_cafe(), 0
        acknowledged = False
        while not acknowledged:
            deliveries += 1
            try:
                handle(db, "event 71", "mia", stop_at if deliveries == 1 else 0)
                acknowledged = True
            except Crash:
                pass
        stamps = db.execute("SELECT stamps FROM cards").fetchone()[0]
        print(f"stopped at {stop_at}: {deliveries} deliveries, {stamps} stamp")
    ''',
    lines={
        8: "The primary key makes a second receipt with this id impossible. A check in the program alone could be passed by two workers at once.",
        17: "The transaction begins before the receipt is written. Everything up to the commit is one drawer.",
        19: "`rowcount` is 1 for a new receipt and 0 for a known one. Looking and writing are one step.",
        21: "The stamp depends on the receipt. A known event changes nothing and is still a success.",
        24: "This is the only moment at which something becomes lasting. Receipt and stamp appear together.",
        26: "A real crash needs no line like this. SQLite removes the unfinished transaction when the file is opened again.",
        28: "Point 3 is the famous one: the work is safe, but the queue does not know it yet.",
    },
    predict=("The program stops at point 3, after the commit. How many deliveries and how many stamps are there at the end?", "Two deliveries and one stamp. The second delivery finds the receipt."),
    blanks=[(19, "ON CONFLICT DO NOTHING", "What happens when the receipt is there already?"), (21, "if new", "When may the stamp be added?")],
    mistake=('''
    import sqlite3

    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE receipts (event TEXT PRIMARY KEY)")
    db.execute("CREATE TABLE cards (card TEXT PRIMARY KEY, stamps INTEGER)")
    db.execute("INSERT INTO cards VALUES ('mia', 0)")

    def handle(event, crash):
        new = db.execute("INSERT INTO receipts VALUES (?) ON CONFLICT DO NOTHING", (event,)).rowcount   # saved at once
        if crash:
            raise RuntimeError("the power fails here")
        if new:
            db.execute("UPDATE cards SET stamps = stamps + 1 WHERE card = 'mia'")

    for crash in (True, False):
        try:
            handle("event 71", crash)
            print("acknowledged")
        except RuntimeError as problem:
            print(problem)
    print("stamps:", db.execute("SELECT stamps FROM cards").fetchone()[0])
    ''', "The event is acknowledged and the card has 0 stamps. The receipt was saved alone, and it now blocks the stamp for ever.",
             "Begin a transaction before the receipt and commit after the stamp, so that a crash removes both."),
    checks=[
        ("Why is a set of ids in the memory of the worker not enough?", ["Sets are slow", "It is empty after a restart, and that is when repetitions come", "Ids can be long"], 1, "The crash that causes the repetition also clears the memory."),
        ("Event 71 arrives again, but now for another customer. What do you do?", ["Acknowledge it as a repetition", "Add the stamp for the other customer", "Stop and report a conflict"], 2, "The same id must mean the same thing. Here the sender has a fault, and hiding it would lose a stamp."),
        ("Which effect needs no receipt?", ["Set the opening hour to 8", "Add one stamp", "Send a letter"], 0, "Setting the same value twice gives the same state. The other two add up."),
    ],
    exit="E08-X03", transfer="E08-X06",
    card=("An event can arrive again after a crash. What do you store, and in which transaction?", "A receipt with the event id as primary key, in the same transaction as the effect. Acknowledge after the commit."),
    prereqs=("E08-L01", "E06-L03"),
    glossary={"receipt": "a stored note that this event has already had its effect", "deduplication": "recognising a repetition and giving it no second effect"},
)

lesson(
    id="E08-L03", title="The keeper who slept and came back", skill="version-ordering", minutes=25,
    objective="Read a timeline in which an old message wins over a new one, and prevent it with rising numbers instead of arrival times or clocks.",
    retrieve=("A handler gets the same message twice, with other messages in between. Which one can be harmful, the first or the second arrival?", "The second. It is old by then, and it can cover something newer."),
    first="""
    A canal gate has two keepers in two huts. Only one may move the gate. The office gives that person a badge for one hour. At 9:00 Lee gets the badge and writes a note: "open the gate". Then Lee falls asleep. At 10:00 the badge has run out, so the office gives one to Kim. Kim closes the gate, because a boat is inside. At 10:15 Lee wakes up and sends the note. The gate opens.

    Lee did nothing wrong *by Lee's own watch*. The note was correct when it was written. It was only old.

    So number the badges: 1 for Lee, 2 for Kim. The gate remembers the highest number it has seen and refuses lower ones. The note with number 1 now has no effect. The picture stops working at one point: a person notices that the light outside has changed. A frozen program notices nothing.
    """,
    build="""
    Investigate the accident first. Write one line for each moment, and mark where an old decision meets a new state:

    | Time | Event | Gate |
    |---|---|---|
    | 9:00 | Lee gets badge 1 for one hour, decides "open" | closed |
    | 9:05 | Lee freezes | closed |
    | 10:00 | Kim gets badge 2 | closed |
    | 10:05 | Kim sends "closed" with badge 2 | closed |
    | 10:15 | Lee sends "open" with badge 1 | **open** |

    A right that ends by itself is called a **lease**. It makes sure that somebody can take over. It does not stop the old holder from acting. The rising number is called a **fencing token**, and the *gate* checks it.

    **Rule:** keep the highest number seen. Refuse anything lower. **Invariant:** the state always belongs to the highest number that has arrived.

    **The same rule for copies.** Three phones exchange changes of a list. Give each change a version. A phone keeps the higher version, in whatever order they arrive. Then all phones end with the same list.

    **Removing needs a trace.** If a phone forgets an entry completely, a late message with version 1 looks new, and the entry returns. Keep a small mark instead: "removed at version 2". It is called a **tombstone**.
    """,
    reason="""
    **Why the number works:** the maximum of a set does not depend on the order in which you look at it, and looking twice changes nothing. So order and repetition cannot matter. That is the whole proof.

    **Why Lee cannot check alone.** Lee can look at the watch before sending. But the freeze can come after the look, or the message can be slow. Between the check and the arrival there is always a gap. Only the place that performs the change can check without a gap.

    **Why not clock times?** Two computers never agree exactly. If one clock is five minutes ahead, its changes win for five minutes although they are older. Within one source a counter is exact. Between several sources you need a rule for equal numbers, for example the name of the device.

    **What a counter hides.** Two phones can change the same entry without knowing of each other. The higher version wins, and the other change is lost. All phones agree, but one person is surprised. If that matters, keep both and ask.

    **Edge cases.** One holder may send several commands with the same token, so refuse *lower* and not *equal*. The highest number must survive a restart of the gate. Tombstones may be deleted only when no old message can arrive any more.

    **Cost.** One number for each entry or gate, and a comparison. A tombstone costs space for something that no longer exists.
    """,
    code='''
    from itertools import permutations

    class Gate:
        def __init__(self, checks_token):
            self.checks_token = checks_token
            self.highest = 0
            self.position = "closed"

        def move(self, token, position):
            if self.checks_token and token < self.highest:
                return "refused"
            self.highest = max(self.highest, token)
            self.position = position
            return "done"

    for checks in (False, True):
        gate = Gate(checks)
        kim = gate.move(2, "closed")
        lee = gate.move(1, "open")          # decided at 9:00, sent at 10:15
        print(f"gate checks: {checks!s:5}  Kim: {kim}, Lee: {lee}, the gate is {gate.position}")

    def receive(book, name, version, value):
        """value None means removed. The mark stays in the book."""
        known = book.get(name, (0, None))[0]
        if version > known:
            book[name] = (version, value)

    changes = [("bread", 1, "buy"), ("bread", 2, None), ("milk", 1, "buy"), ("milk", 3, "bought")]
    endings = set()
    for order in permutations(changes + changes[:1]):
        book = {}
        for change in order:
            receive(book, *change)
        endings.add(tuple(sorted(book.items())))
    print(len(endings), "ending for all orders:", endings)
    ''',
    lines={
        10: "The gate compares, not the keeper. Here no time passes between the check and the change.",
        12: "Remember the highest token even if the position stays the same. Otherwise Kim's takeover leaves no trace.",
        19: "Lee's command was right when it was made. Only the number shows that it is old.",
        24: "An unknown name has version 0, so every real version is newer.",
        25: "Strictly greater: a repeated change has the same version and does nothing.",
        26: "A removal is stored like any other change. The pair (2, None) is the tombstone.",
        30: "All orders of five arrivals, with one change arriving twice. One ending means that order and repetition do not matter.",
    },
    predict=("The gate checks tokens. Kim used token 2, and now Lee sends token 1. What does `move` return, and where is the gate?", "It returns refused, and the gate stays closed."),
    blanks=[(10, "token < self.highest", "Which tokens does the gate refuse?"), (25, "version > known", "When does a change replace what the book has?")],
    mistake=('''
    class Clock:
        now = 0                             # minutes after 9:00

    clock = Clock()
    gate = {"position": "closed"}

    def move(name, badge_ends, position, freeze=0):
        if clock.now >= badge_ends:
            return f"{name}: my badge has run out"
        clock.now += freeze                 # the program stands still, and does not know it
        gate["position"] = position
        return f"{name}: done at minute {clock.now}"

    print(move("Lee", 60, "open", freeze=75))
    print("the badge ended at minute 60, and the gate is", gate["position"])
    ''', "Lee checks the badge, freezes, and opens the gate at minute 75. The badge ended at minute 60.",
             "Send the token with the command, and let the gate refuse a lower one. A check by the sender always leaves a gap."),
    checks=[
        ("What does a lease alone promise?", ["The old holder can do nothing after the end", "Another one can take over after the end", "Both clocks are equal"], 1, "It limits the waiting time. Only a check at the target stops late commands."),
        ("A phone forgets a removed entry completely. An old message with version 1 arrives. What happens?", ["The entry returns", "The message is refused", "Nothing"], 0, "Without a trace, version 1 is higher than nothing. A tombstone would refuse it."),
        ("Why is the time on each device a poor version?", ["Times are long", "The clocks differ, so an older change can carry a later time", "Times cannot be compared"], 1, "A fast clock would win against changes that were made later."),
    ],
    exit="E08-X02", transfer="E08-X06",
    card=("An old command arrives after a new one. Who must refuse it, and by what?", "The target of the command, by comparing a rising number with the highest one it has seen."),
    prereqs=("E08-L01",),
    glossary={"lease": "a right that ends by itself after a fixed time", "fencing token": "a rising number that shows which holder of a lease is newer", "tombstone": "a mark which says that an entry was removed, and at which version"},
)

lesson(
    id="E08-L04", title="What does one more answer cost?", skill="consistency-cost", minutes=26,
    objective="Decide how many copies must confirm a write and answer a read, and state what this costs in waiting time, load and failures survived.",
    retrieve=("Five people each hold a note, and a new version reaches only some of them. How do you recognise the newest note among several?", "By its version number. The highest one wins, whatever the order of the answers."),
    first="""
    A choir keeps the date of the next concert in five heads. The date changes. You phone some singers and tell them. Later a guest phones some singers and asks.

    If you tell one singer and the guest asks one, they may reach different people. The guest gets the old date. If you tell all five, every guest is right, but one singer without a phone blocks you. If you tell three and the guest asks three, the two groups must share a singer, because three and three is more than five. The shared singer knows the new date.

    So you can buy certainty with phone calls. The picture stops working at one point: singers talk to each other and spread the news. Computers do so only if you program it, and until then an old copy stays old.
    """,
    build="""
    **Names:** *n* copies. A write waits for *w* confirmations. A read waits for *r* answers and takes the highest version.

    **Rule:** if w + r > n, every read meets every confirmed write. The reason is counting. If the groups shared nobody, they would need w + r different copies, and there are only n.

    The copies answer after 1, 4, 18, 20 and 70 ms. All are asked at the same moment. Then you wait for the slowest of the answers that you *need*:

    | w | r | Can a read be old? | A write waits | A read waits | Writing works with | Reading works with |
    |---|---|---|---|---|---|---|
    | 1 | 1 | yes | 1 ms | 1 ms | 4 down | 4 down |
    | 5 | 1 | no | 70 ms | 1 ms | 0 down | 4 down |
    | 3 | 3 | no | 18 ms | 18 ms | 2 down | 2 down |

    There is no best line. A library catalogue may use the first one. A register of blood reserves should not.

    **Estimate the load as well.** 2,000 reads per second that each ask 3 of 5 copies are 6,000 requests, or 1,200 for each copy. If one copy can serve 1,000, this does not fit, and you know it before you build it.

    **When the line between copies breaks,** the smaller group has two choices. It can stop, or it can answer with something that may be old. No design avoids this choice. Write down which one yours makes.
    """,
    reason="""
    **Proof by trying.** For small n you can test every pair of groups. The program below does that. It finds a pair without a common copy exactly when w + r ≤ n.

    **What the overlap does not give.** It speaks about *confirmed* writes. If a write reached one copy and then stopped, its outcome is **unknown**. One reader may see it and the next may not. A careful read therefore copies the newest value to a majority before it returns. That is a second round, so it can wait twice as long. With several writers, a write also needs two rounds: first learn the highest version, then send a higher one.

    **Reading and then writing** is a different problem. Two people read "4 seats left", and both write "3". Every read was fresh, and one seat was sold twice. This needs a comparison at the moment of writing, or one place that decides the order.

    **Even numbers.** Four copies need three for a majority and survive one failure. Three copies need two and also survive one. The fourth copy costs money and adds no safety against failures.

    **Effects outside.** A letter that is printed or money that is sent does not belong to the copies. No number of confirmations covers it. Give it a key that the receiver remembers, or compare both sides later, and keep an open state for *we do not know yet*.

    **Before you build it.** One database on one computer with a good backup has none of these questions. Use several copies when you can name the failure they are for. Stronger promises are worth their price where an old answer does harm, and only there.
    """,
    code='''
    from itertools import combinations

    def may_miss(n, w, r):
        """Is there a group of writers and a group of readers without a common copy?"""
        copies = range(n)
        for told in combinations(copies, w):
            for asked in combinations(copies, r):
                if not set(told) & set(asked):
                    return True
        return False

    def waits(delays, needed):
        """All copies are asked at once. When has the needed number of answers arrived?"""
        return sorted(delays)[needed - 1]

    n = 5
    delays = [18, 1, 70, 4, 20]
    print(" w  r  old possible  write waits  read waits  may be down (write, read)")
    for w, r in ((1, 1), (5, 1), (2, 3), (3, 3)):
        print(f"{w:2} {r:2}  {may_miss(n, w, r)!s:12}  {waits(delays, w):8} ms {waits(delays, r):8} ms  {n - w}, {n - r}")

    rule_holds = all(may_miss(n, w, r) == (w + r <= n)
                     for n in range(1, 8) for w in range(1, n + 1) for r in range(1, n + 1))
    print("w + r > n is the exact border for up to 7 copies:", rule_holds)

    reads_per_second, asked, capacity = 2000, 3, 1000
    load = reads_per_second * asked / n
    print(f"each copy serves {load:.0f} requests per second:", "fits" if load <= capacity else "too much")
    ''',
    lines={
        6: "Try every group that could have confirmed the write. You do not choose which copies are reachable.",
        8: "An empty intersection means that no asked copy knows the news. One such pair is enough to break the promise.",
        14: "You wait for the slowest answer that you need, not for the slowest copy. That is why 3 of 5 is much faster than 5 of 5.",
        19: "The line (2, 3) looks strong, but 2 + 3 is not more than 5.",
        22: "The rule is compared with the full search, in both directions, for all small cases.",
        27: "A stronger read asks more copies, so the load for each one grows. Check this before you check the speed.",
    },
    predict=("Five copies, w = 2 and r = 3. Can a read miss a confirmed write?", "Yes. Two copies know the news, and the other three can be the ones that answer. 2 + 3 is not more than 5."),
    blanks=[(8, "set(told) & set(asked)", "Which copies are in both groups?"), (14, "[needed - 1]", "In the sorted delays, which one is the last answer you need?")],
    mistake=('''
    from itertools import combinations

    def group_size(n):
        return n // 2                       # half of the copies should be enough

    for n in (4, 5):
        size = group_size(n)
        missed = [(told, asked) for told in combinations(range(n), size) for asked in combinations(range(n), size)
                  if not set(told) & set(asked)]
        print(f"{n} copies, groups of {size}: {len(missed)} pairs do not meet, for example {missed[0]}")
    ''', "With 4 copies and groups of 2 there are 6 pairs that never meet. Each half can then confirm its own truth.",
             "A majority is *more* than half: `n // 2 + 1`. For 4 copies that is 3."),
    checks=[
        ("Seven copies, and every read asks 3. How many must confirm a write so that no read misses it?", ["3", "4", "5"], 2, "w + 3 > 7 gives w = 5."),
        ("Copies answer after 5, 6 and 200 ms. A read needs 2 answers. How long does it wait?", ["5 ms", "6 ms", "200 ms"], 1, "The second answer arrives after 6 ms. The slow copy does not matter."),
        ("The line breaks and 2 of 5 copies are cut off together. A design needs majorities. What do these two do?", ["They continue as before", "They refuse, because they cannot reach a majority", "They choose a new majority of 2"], 1, "If they went on alone, the other three could decide something else. Refusing is the price of one truth."),
        ("A program confirms a write on 3 of 5 copies and then sends a letter. The program stops in between. What do the 3 confirmations say about the letter?", ["It was sent", "It was not sent", "Nothing"], 2, "The letter is outside the copies. It needs its own key, or a later comparison."),
    ],
    exit="E08-X05", transfer="E08-X06",
    card=("With n copies, when does every read meet every confirmed write, and what do you pay?", "When w + r > n. You wait for the slowest needed answer, load more copies, and stop when too few can be reached."),
    prereqs=("E08-L03",),
    glossary={"majority": "more than half of the copies", "confirmed": "enough copies have said that they stored it", "unknown outcome": "the write was sent, but nobody can say whether it took effect"},
)

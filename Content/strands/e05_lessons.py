"""E05 lessons: operating systems and concurrency."""
from authoring import lesson

lesson(
    id="E05-L01", title="Between two steps, somebody else can look", skill="step-interleaving", minutes=22,
    objective="Given two workers that read and then write one shared value, list an order of steps that loses an update and point to the exact step where the value becomes wrong.",
    retrieve=("A function returns `count + 1`. Does calling it change `count`?",
              "No. It hands back a new value. Something else has to store it. That gap between computing and storing is the subject of this lesson."),
    first="""
    Two friends keep a shared jar of 10 sweets and one sticky note on the lid with the number. To take a sweet you read the note, take one, and write the new number.

    Ana reads 10. Before Ana writes, Ben also reads 10. Ana writes 9. Ben writes 9. Two sweets are gone but the note says 9. Nobody made a mistake in arithmetic. Each used a number that had gone out of date.

    A list of who does which step, in which order, is called a **schedule**. A **lost update** is a change that a later write covers up. The picture stops working in one place: friends can see each other and talk. Two threads or two programs cannot, unless you write code that makes them wait.
    """,
    build="""
    **Input:** a starting value and a schedule. **Output:** the final value. Each worker has a private note, and each has two steps, `read` and `write`.

    | Step | Shared stock | A's note | B's note |
    |---|---|---|---|
    | start | 10 | – | – |
    | A read | 10 | 10 | – |
    | B read | 10 | 10 | 10 |
    | A write | 9 | 10 | 10 |
    | B write | 9 | 10 | 10 |

    **The rule to check after every step:** stock + number of sales = 10. It holds until the last row, where 9 + 2 = 11. So `B write` is the first wrong step, although the danger began at `B read`.

    1. Write down every step that touches shared data. A line such as `stock -= 1` is a read and a write.
    2. Choose an order in which one worker reads and another writes before the first one is done.
    3. Fill in the table and stop at the first row where the rule fails.

    The operating system may switch between threads or processes at any boundary between two steps. It may also stop a program completely there, for example at a power cut. A half-written file is the same problem with a different second party.
    """,
    reason="""
    **Why a schedule is evidence.** With real threads the fault may appear once in a million runs. A schedule makes it appear every time. That gives you a test which fails before the repair and passes after it.

    **How many orders are there?** Two workers with two steps each have 6 orders. In 2 of them one sale is complete before the other begins, and the result is right. The other 4 lose an update. With 10 steps each there are 184,756 orders, so trying a few by luck proves nothing.

    **A tempting repair that fails.** Waiting a moment before writing only changes which orders are likely. It removes none of them.

    **Alternative.** Give each worker its own counter and add them up at the end. Then nothing is shared and no order can hurt. The price is that nobody can see the exact total halfway.

    **Languages.** Python runs one thread's bytecode at a time in its usual build, but `stock -= 1` is several bytecodes, so an update can still be lost. In C++ two threads that write the same plain `int` without coordination are a data race, and the whole program has no defined meaning. Safe Rust refuses to compile that program.
    """,
    code="""
    def play(schedule, stock):
        note = {}
        sales = 0
        for worker, step in schedule:
            if step == "read":
                note[worker] = stock
            else:
                stock = note[worker] - 1
                sales += 1
            print(f"  {worker} {step:5} stock={stock} sales={sales} sum={stock + sales}")
        return stock

    apart = [("A", "read"), ("A", "write"), ("B", "read"), ("B", "write")]
    mixed = [("A", "read"), ("B", "read"), ("A", "write"), ("B", "write")]
    print("one after the other")
    print("final", play(apart, 10))
    print("mixed")
    print("final", play(mixed, 10))
    """,
    lines={
        2: "Each worker gets a private note. Without it both would always use the current stock, and the fault could not appear.",
        4: "The schedule is data. You decide the order, so the same run happens every time.",
        6: "Reading copies the shared value. The copy does not change when the stock changes later.",
        8: "The write trusts the note, not the stock. This is the line that covers up another worker's update.",
        10: "Stock plus sales must stay 10. The first row that prints another sum is the first wrong step.",
    },
    predict=("In the mixed schedule, what is the final stock, and what does the last `sum` show?",
             "Stock 9 and sum 11. Both workers sold from the same old number, so one of the two updates is missing."),
    blanks=[(6, "stock", "What does a worker copy when it reads?"), (8, "note[worker] - 1", "Which number does the worker trust when it writes?")],
    mistake=("""
    def play(schedule, stock):
        sales = 0
        for worker, step in schedule:
            if step == "write":
                stock = stock - 1
                sales += 1
            print(f"  {worker} {step:5} stock={stock} sales={sales} sum={stock + sales}")
        return stock

    apart = [("A", "read"), ("A", "write"), ("B", "read"), ("B", "write")]
    mixed = [("A", "read"), ("B", "read"), ("A", "write"), ("B", "write")]
    print("one after the other")
    print("final", play(apart, 10))
    print("mixed")
    print("final", play(mixed, 10))
    """, "Both schedules end with 8, so the model says that no order is dangerous.",
             "The model must keep the private copy. A test that treats read and write as one step can never show a lost update."),
    checks=[
        ("Which step in A read, B read, B write, A write is the first to leave a wrong stock?", ["B read", "B write", "A write"], 2,
         "After `B write` one sale is done and the stock is 9, which is right. `A write` covers it with another 9."),
        ("A test with real threads passes 1000 times. What do you know?", ["The code is safe", "None of the orders that happened showed the fault", "At most one update in 1000 is lost"], 1,
         "The test samples a few orders and tells you nothing about the others."),
        ("Which program has no lost update, whatever the order?", ["Each worker counts its own sales and the totals are added at the end", "Each worker reads the stock twice before writing", "Each worker writes as fast as it can"], 0,
         "Nothing is shared until all are done. The other two only make a bad order less likely."),
    ],
    exit="E05-X02", transfer="E05-X06",
    card=("Two workers each do *read, then write*. Which order loses an update, and what must you compare to notice it?",
          "Both read before either writes. Compare the stored value with an independent count, such as start − number of sales."),
    prereqs=("B01-L07",),
    glossary={"schedule": "a list that says which worker takes the next step", "lost update": "a stored change that another worker's later write covers up"},
)

lesson(
    id="E05-L02", title="Close the gap with a lock", skill="critical-section", minutes=26,
    objective="Mark the lines from the first read to the last dependent write, protect exactly those lines with a lock, and check the result for every order of two workers.",
    retrieve=("In a lost update, which two steps must not have another worker's write between them?",
              "The read of the shared value and the write that depends on it."),
    first="""
    The stock is 10 and two buyers each take one. Yesterday's fault needs one thing: Ben gets in between Ana's read and Ana's write. So put a door around both steps. Only one buyer can be inside.

    That door is a **lock**. A buyer takes it before reading and gives it back after writing. A second buyer who arrives finds it taken and waits outside. The lines inside are the **critical section**.

    With the lock, "A read, B read" cannot happen. B's turn is spent waiting. After A has written 9, B enters, reads 9 and writes 8. The lock has no idea which data it protects. That connection exists only in your head and your code, so every place that touches the stock must use the same lock.
    """,
    build="""
    We can pause a Python function halfway with `yield`. Each pause is a point where another worker may run. `next(worker)` lets it run to its next pause.

    | Turn | What happens | Owner | Stock |
    |---|---|---|---|
    | A | takes the lock, reads 10, pauses | A | 10 |
    | B | finds the lock taken, pauses | A | 10 |
    | A | writes 9, gives the lock back | – | 9 |
    | B | takes the lock, reads 9, pauses | B | 9 |
    | B | writes 8, gives the lock back | – | 8 |

    **Invariant:** while a worker is inside, nobody else changes the stock. So the number it read is still current when it writes.

    1. Find the first read of the shared value that a later write depends on.
    2. Find the last write that depends on it.
    3. Take the lock before the first and give it back after the last, on every way out.
    4. If a decision depends on the value, such as "is there one left?", the decision belongs inside too.

    When you need two locks, always take them in the same order, for example by name. If A holds lock 1 and waits for lock 2 while B holds lock 2 and waits for lock 1, both wait for ever. That is a **deadlock**. With one fixed order no such circle can form.
    """,
    reason="""
    **Correct:** the critical sections cannot overlap, so they happen in some order, one whole section after the other. Each reads what the previous one wrote. Two sales therefore take two off, whichever goes first.

    **Ends:** a waiting worker continues once the owner leaves. That needs two promises: every owner gives the lock back, also after an error, and no circle of owners waits for each other.

    **Cost:** inside the lock only one worker makes progress. If 40% of the work is inside, no number of workers can be more than 2.5 times as fast as one. Keep slow work such as sending or printing outside, but never move the read out to save time.

    **Counterexample.** Locking only the write looks tidy and changes nothing. Both workers have already read 10 when the first one takes the lock.

    **Alternative.** Keep a version number next to the value. Read both, compute, then write only if the version has not changed, and otherwise start again. That suits rare conflicts. Under heavy conflict it repeats a lot of work.

    **Languages.** In Python use `with lock:`, in C++ `std::scoped_lock`, which also takes several locks without deadlock. In Rust the `Mutex` owns the data, so you cannot reach the stock without taking the lock.
    """,
    code="""
    from itertools import permutations

    def buyer(shop, name, use_lock):
        while use_lock and shop["owner"] is not None:
            yield
        shop["owner"] = name
        seen = shop["stock"]
        yield
        shop["stock"] = seen - 1
        shop["owner"] = None

    def play(order, use_lock):
        shop = {"stock": 10, "owner": None}
        workers = {"A": buyer(shop, "A", use_lock), "B": buyer(shop, "B", use_lock)}
        for name in list(order) + ["A"] * 4 + ["B"] * 4:
            next(workers[name], None)
        return shop["stock"]

    orders = sorted(set(permutations("AABB")))
    print(len(orders), "orders")
    for use_lock in (False, True):
        results = {"".join(order): play(order, use_lock) for order in orders}
        print("lock" if use_lock else "no lock", results)
    """,
    lines={
        4: "Wait while somebody owns the lock. It is a loop, not an `if`: after waking up the lock may already be taken again.",
        6: "There is no `yield` between the check above and this line, so nobody can take the lock in between. Real locks get this guarantee from the processor.",
        7: "The first read is inside the lock. Move it above line 4 and the lock protects nothing.",
        8: "This pause is where the other buyer gets a turn. It is still here in the safe version. The lock makes it harmless.",
        10: "Give the lock back after the write. Forget this and the second buyer waits for ever.",
        15: "The extra turns let both workers finish after the listed order is used up. `next(w, None)` ignores a worker that has ended.",
        19: "All six orders are tried, not one lucky sample.",
    },
    predict=("Without the lock, for how many of the 6 orders is the final stock 9 instead of 8?",
             "Four. Only AABB and BBAA run one buyer completely before the other. With the lock all six give 8."),
    blanks=[(4, 'shop["owner"] is not None', "When must this buyer wait?"), (10, "None", "What does the owner field hold when the lock is free?")],
    mistake=("""
    from itertools import permutations

    def buyer(shop, name, use_lock):
        seen = shop["stock"]
        yield
        while use_lock and shop["owner"] is not None:
            yield
        shop["owner"] = name
        shop["stock"] = seen - 1
        shop["owner"] = None

    def play(order, use_lock):
        shop = {"stock": 10, "owner": None}
        workers = {"A": buyer(shop, "A", use_lock), "B": buyer(shop, "B", use_lock)}
        for name in list(order) + ["A"] * 4 + ["B"] * 4:
            next(workers[name], None)
        return shop["stock"]

    orders = sorted(set(permutations("AABB")))
    print(len(orders), "orders")
    for use_lock in (False, True):
        results = {"".join(order): play(order, use_lock) for order in orders}
        print("lock" if use_lock else "no lock", results)
    """, "The version with a lock still ends at 9 for the same four orders.",
             "The read must be inside the lock. A lock around the write alone protects a number that was already old."),
    checks=[
        ("Two transfers run at once: one locks card X then Y, the other locks Y then X. What can happen?", ["A lost update", "Both wait for each other for ever", "Nothing, because both use locks"], 1,
         "Each holds one lock and waits for the other. Taking locks in one fixed order prevents it."),
        ("`if stock > 0:` is checked before the lock, and the sale happens inside it. What is wrong?", ["The stock can go below zero", "The program deadlocks", "Nothing"], 0,
         "Two buyers can both see 1 and both sell. The decision depends on the shared value, so it belongs inside."),
        ("Which code can stay outside the lock?", ["Reading the old value", "Printing the receipt from a private copy", "Checking the limit"], 1,
         "A private copy is no longer shared. The other two depend on the current shared value."),
    ],
    exit="E05-X03", transfer="E05-X06",
    card=("Where does a critical section begin and end?", "From the first read that a later write depends on, to the last such write. Every way out must release the lock."),
    prereqs=("E05-L01",),
    glossary={"lock": "a thing only one worker can own at a time", "critical section": "the lines that must run without another worker in between", "deadlock": "a circle of workers in which each waits for the next"},
)

lesson(
    id="E05-L03", title="The program that would not quit", skill="bounded-shutdown", minutes=24,
    objective="Find out why a worker never stops, and write a shutdown whose number of remaining steps is fixed in advance and whose report accounts for every job.",
    retrieve=("What does a `while` loop need so that you can be sure it ends?",
              "Something that changes on every turn and must run out, such as a counter that goes down to zero."),
    first="""
    An app has three background jobs when you choose Quit. One needs 2 more steps, one needs 50, and one watches a folder and never ends by itself.

    Version 1 waits until all jobs are done. It never quits. Version 2 stops at once. The first job was nearly done, and its file is now half written. Both are wrong.

    A good shutdown has a **budget**. "Everyone gets 5 more steps. After that I ask you to stop. You get 2 steps to tidy up. Then I leave." That is at most 7 rounds, whatever the jobs do. Asking a job to stop is called **cancellation**. The job has to cooperate: it notices the request at certain points, tidies up and ends. A job that ignores it is left behind, and the report must say so.
    """,
    build="""
    **Investigation first.** The symptom is "the app hangs on Quit". Three explanations fit: a job without an end, a job that waits for something that never comes, or new jobs arriving faster than old ones finish. One cheap observation separates them. Print the names of the running and waiting jobs on every tenth round.

    | Round | Photo (2 left) | Export (50 left) | Watcher | Budget |
    |---|---|---|---|---|
    | 1 | 1 left | 49 left | running | 5 → 4 |
    | 2 | done | 48 left | running | 3 |
    | 5 | – | 45 left | running | 0 |
    | ask | – | told | told | – |
    | 6 | – | tidies, ends | ends | – |

    **Order of a bounded shutdown:**

    1. Refuse new work. Without this, step 3 may never run out.
    2. Record the jobs that were never started.
    3. Run the rest for at most `grace` rounds.
    4. Ask those that remain to stop.
    5. Run them for at most `cleanup` rounds.
    6. Record what still has not ended, and leave.

    **Invariant:** every accepted job is in exactly one place: waiting, running, or one list of the report.
    """,
    reason="""
    **It ends:** there are two loops and each counts down a fixed budget. No job can add to it. Apart from the one moment of asking, there are at most grace + cleanup rounds, and you can write that number in the manual.

    **Nothing is lost:** each job leaves *running* through one of the marked exits, and each exit adds it to one list. At the end the rest is added as abandoned. If the lists together are shorter than the number of accepted jobs, one exit forgot to record.

    **Counterexample.** `while running: step()` with a check of the budget *inside* a job is not bounded, because the one job that ignores the check decides for everybody.

    **Tests without a clock.** Count rounds, or pass in a clock that the test moves by hand. A test that really waits is slow, and it fails on a busy computer for no good reason.

    **Tradeoff.** A long grace period finishes more work and annoys the person who wants to leave. When a job can be continued next time, choose a short one. When a stopped job must be repeated from the beginning, allow more.

    **Languages and systems.** Python's `asyncio` cancels by raising `CancelledError` at an `await`. A Unix system sends SIGTERM first and SIGKILL later, which is the same three-stage plan. Rust and C++ have no safe way to stop a thread from outside, so the thread has to check a flag.
    """,
    code="""
    class StopPlease(Exception):
        pass

    def job(steps):
        try:
            for _ in range(steps):
                yield
        except StopPlease:
            yield

    def deaf():
        while True:
            try:
                yield
            except StopPlease:
                pass

    def one_round(running, ended, stop=False):
        for name, work in list(running.items()):
            try:
                if stop:
                    work.throw(StopPlease())
                else:
                    next(work)
            except StopIteration:
                del running[name]
                ended.append(name)

    def shutdown(running, grace, cleanup):
        finished, cancelled = [], []
        for _ in range(grace):
            one_round(running, finished)
        one_round(running, cancelled, stop=True)
        for _ in range(cleanup):
            one_round(running, cancelled)
        return {"finished": finished, "cancelled": cancelled, "abandoned": list(running)}

    jobs = {"photo": job(2), "export": job(50), "deaf": deaf()}
    for work in jobs.values():
        next(work)
    print(shutdown(jobs, grace=5, cleanup=2))
    """,
    lines={
        9: "After the request this job uses one more step to tidy up, and then ends.",
        15: "This job swallows the request. A shutdown that trusts every job would hang here.",
        19: "Walk over a copy, because jobs are removed inside the loop.",
        22: "`throw` continues the job at its last `yield`, but with an exception. That is how the request arrives.",
        31: "A counted loop. Whatever the jobs do, this part takes `grace` rounds.",
        33: "Jobs that end from here on were told to stop. They go into `cancelled`, because their work is not complete.",
        36: "Whatever is left is named, not forgotten. The next start needs this list.",
    },
    predict=("The export needs 50 steps. In which list does it end, and in which list is `deaf`?",
             "Export is cancelled: it is told after 5 rounds, tidies for one step and ends. `deaf` ignores the request and is abandoned after the 2 cleanup rounds."),
    blanks=[(31, "range(grace)", "How many rounds may the jobs continue normally?"), (36, "list(running)", "Which jobs did not end?")],
    mistake=("""
    def job(steps):
        for _ in range(steps):
            yield

    def shutdown(running, limit):
        report = {"finished": [], "cancelled": [], "abandoned": []}
        turn = 0
        while running and turn < limit:
            for name in list(running):
                if next(running[name], "end") == "end":
                    del running[name]
                    report["finished"].append(name)
            turn += 1
        return report

    jobs = {"photo": job(2), "export": job(50), "deaf": job(10**9)}
    for generator in jobs.values():
        next(generator)
    print(shutdown(jobs, 7))
    """, "The report lists only `photo`. Two jobs disappeared without a word, and nobody asked them to stop.",
             "Ask the remaining jobs to stop, give them a fixed number of turns, and report every job that is still there."),
    checks=[
        ("Which step must come first in a shutdown?", ["Cancel all running jobs", "Refuse new work", "Write the report"], 1,
         "While new work is accepted, the set of jobs can grow and no plan about it is final."),
        ("A job catches the request, tidies up and returns normally. Where does it belong in the report?", ["finished", "cancelled", "abandoned"], 1,
         "It ended because it was told to. Its work is not complete."),
        ("Which test of a shutdown is reliable?", ["Start real threads and check that two seconds are enough", "Count the steps each job received", "Run it a hundred times and look for a hang"], 1,
         "Counting steps gives the same answer on every computer. Elapsed time depends on what else is running."),
    ],
    exit="E05-X05", transfer="E05-X06",
    card=("Name the six steps of a bounded shutdown in order.",
          "Refuse new work, record what never started, run for a fixed grace, ask to stop, run for a fixed cleanup, record what is left."),
    prereqs=("E05-L01",),
    glossary={"cancellation": "a request to stop that the job itself carries out", "grace period": "the fixed amount of work a job may still do before it is asked to stop"},
)

lesson(
    id="E05-L04", title="A longer line is not a faster desk", skill="backpressure", minutes=22,
    objective="Predict how a queue grows when work arrives faster than it is done, and choose what the program does when a fixed number of places is full.",
    retrieve=("A lock makes concurrent sales correct. Does it let the shop serve more customers per hour?",
              "No. Inside the lock only one worker makes progress. Correct and fast are separate questions."),
    first="""
    A post desk serves 2 people per minute. 3 people arrive per minute. After one minute 1 person waits, after 10 minutes 10, after an hour 60. The last one waits half an hour.

    You can build a bigger waiting room. It fills too, a little later. The room was never the problem. 3 in and 2 out is.

    A program does the same with a list of jobs. An **unbounded queue** hides the trouble until memory runs out, and every answer comes too late to be useful. A **bounded queue** has a fixed number of places. When it is full, the arrival hears "no" at once and can slow down, come back later or go elsewhere. Passing that "no" back to the source is called **backpressure**. The picture stops working at one point: people leave a long line by themselves. Jobs do not.
    """,
    build="""
    **Input:** arrivals per round, jobs done per round, number of places. **Output:** how many wait, how long, and how many were refused.

    | Round | Arrive | Unbounded: waiting after 2 are served | 4 places: waiting | Refused so far |
    |---|---|---|---|---|
    | 1 | 3 | 1 | 1 | 0 |
    | 2 | 3 | 2 | 2 | 0 |
    | 3 | 3 | 3 | 2 | 1 |
    | 4 | 3 | 4 | 2 | 2 |
    | 10 | 3 | 10 | 2 | 8 |

    **Waiting time:** a new job waits about (jobs in front) ÷ (jobs done per round). With 4 places and 2 per round nobody waits longer than 2 rounds. Without a limit the wait grows by half a round every round.

    **What to do when full.** There are only four honest choices:

    1. **Wait.** The producer pauses. Good when it can, such as a program reading a file.
    2. **Refuse.** Return False or an error at once. Good for requests from outside.
    3. **Drop old data.** Good for values that replace each other, such as a temperature.
    4. **Disconnect the slow receiver.** Good when many share a source and one must not hold up the rest.

    The choice is a product decision. Ask who can use late data, and who can repeat a refused request.
    """,
    reason="""
    **Why the limit works.** With b places and s jobs done per round, a job that gets in waits at most b/s rounds, rounded up. Memory is at most b jobs. Both numbers are known before the program starts.

    **What it cannot do.** A limit creates no capacity. At 3 in and 2 out, one third of the work must be refused, slowed down or dropped, for as long as it lasts. If all of it matters you need a faster worker, a second worker, or fewer requests.

    **When a queue helps.** For short bursts. If 10 jobs arrive at once and then nothing for a while, a queue with 10 places loses none of them. Choose the size from the longest wait that is still useful: places = useful wait × jobs done per round.

    **Limits of the whole approach.** A bounded queue between two parts can block both, if each waits for the other's queue to have room. A retry after every refusal brings the load straight back, so retries need a pause and a limit too. And several bounded queues in a row still add up to a long wait.

    **Languages.** Python's `queue.Queue` is unbounded unless you pass `maxsize`. In Rust, `sync_channel(4)` is bounded and `channel()` is not. The C++ standard library has no ready-made queue for threads, so you build the limit from a mutex and a condition variable.
    """,
    code="""
    from collections import deque

    def simulate(rounds, arrive, serve, places):
        line = deque()
        refused = 0
        longest_wait = 0
        for now in range(rounds):
            for _ in range(arrive):
                if len(line) < places:
                    line.append(now)
                else:
                    refused += 1
            for _ in range(min(serve, len(line))):
                arrived = line.popleft()
                longest_wait = max(longest_wait, now - arrived)
        return len(line), longest_wait, refused

    print("places  waiting  longest wait  refused")
    for places in (4, 20, 10**9):
        waiting, wait, refused = simulate(rounds=120, arrive=3, serve=2, places=places)
        print(f"{places:<10} {waiting:4} {wait:10} {refused:10}")
    """,
    lines={
        9: "The limit is checked before the job is stored. Checked afterwards, the line would hold one job too many.",
        10: "Store the arrival round, not the job, so that the wait can be measured later.",
        12: "Refusals are counted. An uncounted refusal looks like a fast system that quietly loses work.",
        13: "`min` protects against serving more jobs than are waiting.",
        15: "The longest wait shows what an average would hide.",
    },
    predict=("After 120 rounds with 3 in and 2 out and no limit, how many jobs wait?",
             "120. The line grows by one per round. The oldest job in it has already waited about 40 rounds."),
    blanks=[(9, "len(line) < places", "When may a new job enter?"), (15, "now - arrived", "How long did this job wait?")],
    mistake=("""
    from collections import deque

    def simulate(rounds, arrive, serve, places):
        line = deque(maxlen=places)
        refused = 0
        longest_wait = 0
        for now in range(rounds):
            for _ in range(arrive):
                line.append(now)
            for _ in range(min(serve, len(line))):
                arrived = line.popleft()
                longest_wait = max(longest_wait, now - arrived)
        return len(line), longest_wait, refused

    print("places  waiting  longest wait  refused")
    for places in (4, 20, 10**9):
        waiting, wait, refused = simulate(rounds=120, arrive=3, serve=2, places=places)
        print(f"{places:<10} {waiting:4} {wait:10} {refused:10}")
    """, "`refused` is 0 for every size, although about a third of the jobs were never served.",
             "`deque(maxlen=…)` throws the oldest entry away without telling anyone. Check for room yourself and report the refusal."),
    checks=[
        ("Work arrives at 5 per second and is done at 4 per second, all day. What does a queue ten times as long change?", ["All work gets done", "It takes ten times longer until it is full", "The worker speeds up"], 1,
         "The difference of 1 per second stays. The longer queue fills later, and then every job waits longer."),
        ("A sensor sends the room temperature every second and the display is slow. What is the best reaction to a full queue?", ["Drop the old reading and keep the newest", "Refuse the newest reading", "Keep all readings"], 0,
         "A newer temperature replaces an older one. Showing old readings in order would put the display further and further behind."),
        ("Jobs are done at 10 per second and an answer is useless after 3 seconds. Which queue size fits?", ["3", "30", "3000"], 1,
         "30 places at 10 per second is a wait of 3 seconds. A longer line would hold only jobs that are already too late."),
    ],
    exit="E05-X04", transfer="E05-X06",
    card=("3 jobs arrive and 2 are done per round. What does a bounded queue give you, and what does it not give you?",
          "A known limit on memory and waiting, and an early “no”. It gives no extra capacity: one third must still be refused, slowed or dropped."),
    prereqs=("E05-L01",),
    glossary={"backpressure": "passing the message *I am full* back to the source of the work", "bounded queue": "a waiting line with a fixed number of places"},
)

from authoring import lesson

lesson(
    id="E04-L01", title="Count the trips, not the seconds", skill="cost-model", minutes=24,
    objective="Explain why two loops that read the same numbers can differ a lot in speed, and predict the difference by counting trips to memory.",
    retrieve=("Two programs both read n numbers once. What does O(n) say about which one is faster?",
              "Nothing. O(n) hides the constant factor, and here the factor is what we want to know."),
    first="""
    You need 64 eggs from the cellar. If you carry one box of 8 per trip, you walk 8 times. If you go down for each single egg, put the box back every time, and come up again, you walk 64 times. The number of eggs is the same. The walking is not.

    A processor fetches memory in boxes too. A box is called a **cache line**. On many machines it holds 64 bytes, which is 8 numbers of 8 bytes. Macs with an Apple chip use 128 bytes. Recently used lines are kept in a small, very fast store next to the processor, the **cache**. If the next number is in a line that is already there, it costs almost nothing. If not, that is a **miss**: a trip to the cellar.

    So a loop that reads neighbours uses all 8 eggs of each box. A loop that jumps far with every step uses one egg per box.

    The picture is too simple in one respect. Real processors guess what you will need and start walking early, and they have two or three cellars of different sizes. The count of trips still tells you which loop should win.
    """,
    build="""
    **Input:** the order in which a loop touches memory. **Output:** the number of trips, for a cache with a given line size and a given room.

    A grid with n rows and n columns is stored row after row. Cell (r, c) sits at position r · n + c. Take n = 64, 8 numbers per line and room for 32 lines.

    | Order | First positions | Lines they are in | Trips |
    |---|---|---|---|
    | row by row | 0, 1, 2, 3, … | 0, 0, 0, 0, … | 4096 / 8 = 512 |
    | column by column | 0, 64, 128, 192, … | 0, 8, 16, 24, … | 4096 |

    Going down one column touches 64 different lines. There is room for 32. When the loop comes back for the second column, the line it needs has been thrown out.

    **Invariant of the model:** the cache holds the most recently used lines, at most 32 of them.

    1. Turn each access into a position, and the position into a line: position // 8.
    2. If the line is in the cache, move it to “just used”.
    3. If not, count one trip, put it in, and throw out the line that was not used for the longest time.
    4. Compare the counts for both orders, for a small grid and for a large one.
    """,
    reason="""
    **Why the model predicts:** both loops do the same additions. If arithmetic is cheap and trips are expensive, the difference in trips is most of the difference in time. A trip to main memory costs as much as a hundred additions or more.

    **Why size matters:** a 16 × 16 grid has only 32 lines. Everything fits, so both orders need 32 trips. The slow order looks harmless in a small test. The difference appears once a column no longer fits in the cache. Always try at least one input that is larger than the cache.

    **What the model leaves out:** the guessing hardware, several levels of cache, other programs, and the cost of the loop itself. It gives you a direction and a rough factor. It does not give you milliseconds.

    **Tradeoff:** changing the order of two loops is free. Changing how data is stored helps one kind of access and hurts another. If you read by row in one place and by column in another, look at how often each happens.

    **Languages:** in C++ and Rust, an array of numbers is one solid block, so the effect is strong. A Python list stores references to objects that may lie anywhere, and the interpreter adds a large fixed cost to each step. There the same change gains much less, unless you use `array` or a library that stores solid blocks.
    """,
    code="""
    from collections import OrderedDict

    def trips(positions, line_size=8, room=32):
        cache = OrderedDict()
        count = 0
        for position in positions:
            line = position // line_size
            if line in cache:
                cache.move_to_end(line)
            else:
                count += 1
                cache[line] = True
                if len(cache) > room:
                    cache.popitem(last=False)
        return count

    for n in (16, 64):
        by_row = [r * n + c for r in range(n) for c in range(n)]
        by_column = [r * n + c for c in range(n) for r in range(n)]
        print(f"{n} x {n}: {len(by_row)} cells read either way")
        print("  same cells, other order:", sorted(by_row) == sorted(by_column))
        print("  trips row by row:       ", trips(by_row))
        print("  trips column by column: ", trips(by_column))
    """,
    lines={
        7: "Eight neighbours share one line. This division is the whole reason why neighbours are cheap.",
        9: "A line that was just used should stay. Without this step the model throws out lines in the order they arrived, which is a different machine.",
        11: "The one number we care about. No clock is involved, so every computer prints the same result.",
        14: "The cache is full, so the line that was unused for the longest time goes. This is what hurts the column order.",
        17: "Two sizes on purpose. The small grid fits in the cache and hides the problem.",
        21: "Proof that both loops do the same job. Only the order differs, so only the order can explain the difference.",
    },
    predict=("The 64 × 64 grid is read column by column. How many of the 4096 reads are trips?",
             "All 4096. A column touches 64 lines, there is room for 32, so each line is gone before it is needed again."),
    blanks=[(7, "position // line_size", "Which box contains this position?"), (13, "len(cache) > room", "When must a line leave?")],
    mistake=("""
    from collections import OrderedDict

    def trips(positions, line_size=8, room=32):
        cache = OrderedDict()
        count = 0
        for position in positions:
            line = position // line_size
            if line in cache:
                cache.move_to_end(line)
            else:
                count += 1
                cache[line] = True
                if len(cache) > room:
                    cache.popitem(last=False)
        return count

    n = 16
    by_row = [r * n + c for r in range(n) for c in range(n)]
    by_column = [r * n + c for c in range(n) for r in range(n)]
    print("  trips row by row:       ", trips(by_row))
    print("  trips column by column: ", trips(by_column))
    print("conclusion: the order does not matter")
    """, "Both orders need 32 trips, so the author concludes that the order does not matter. The whole grid has 32 lines and fits in the cache.",
             "Measure at several sizes, with at least one that is clearly larger than the cache. At 64 × 64 the factor is 8."),
    checks=[
        ("A line holds 8 numbers. You read every 8th number of a long array. How many reads are trips?", ["1 in 8", "1 in 2", "All of them"], 2,
         "Each read lands in a new line. You use one number out of every box."),
        ("Both loops give 32 trips on a small grid. What do you do next?", ["Conclude that they are equally fast", "Try a grid that does not fit in the cache", "Switch to a faster language"], 1,
         "When everything fits, the order cannot matter. The question is what happens when it does not fit."),
        ("What does the count of trips *not* tell you?", ["Which of the two loops touches memory more cleverly", "How many milliseconds the program will take", "Whether the cache is large enough for a column"], 1,
         "The model has no clock and leaves out several real effects. It predicts direction and rough factor."),
    ],
    exit="E04-X02", transfer="E04-X06",
    card=("Why can reading a large grid column by column be many times slower than row by row?",
          "Memory arrives in lines of neighbours. By row, each line serves 8 reads. By column, each read needs another line, and lines are thrown out before they are used again."),
    glossary={"cache line": "the block of neighbouring bytes that is fetched together, 64 or 128 of them", "miss": "an access whose line is not in the cache"},
)

lesson(
    id="E04-L02", title="Predict, change, measure, compare the output", skill="predict-then-measure", minutes=26,
    objective="Improve a slow scan in a fixed order: predict the count of steps, make one change, measure at growing sizes, and prove that the output is identical.",
    prereqs=["E04-L01"],
    retrieve=("Why do we count steps or trips before we use a clock?",
              "The count is the same on every run and every machine, and it explains the time. A clock only reports it."),
    first="""
    A doorman has a paper list of 400 names. Every guest means starting at the top and reading until the name turns up. With 400 guests that can be 400 · 400 = 160,000 names read. Next year there are twice as many guests and twice as many names. That is four times the work, not twice.

    Before you buy a better pen, say what you expect. “If the names were sorted into drawers by first letter, a guest would cost about 400 / 26 names.” That is a **prediction**: a number you can be wrong about. Then you try it and compare.

    Two words help. The **growth factor** is how much the work grows when the input doubles: about 2 for a single pass, about 4 for a scan inside a scan. **Identical output** means that the new way lets in exactly the same guests in the same order. A quick doorman who lets in the wrong people is not an improvement.

    A doorman remembers regular guests after a while. Our program does not, unless we build that in, so the comparison stops at the first evening.
    """,
    build="""
    **Input:** a slow function, a suspicion, and inputs that can grow. **Output:** a table that supports or refutes the suspicion.

    Prediction for n names and n guests who are not on the list:

    | n | scan: n · n | set: n + n | growth of the scan |
    |---|---|---|---|
    | 100 | 10,000 | 200 | – |
    | 200 | 40,000 | 400 | 4 |
    | 400 | 160,000 | 800 | 4 |

    **Invariant of an honest comparison:** same input, same output, one difference between the two programs.

    1. Write down what you think is slow and why, as a formula.
    2. Predict the count for three sizes, each twice the last.
    3. Count in the *old* program. If the growth is not what you predicted, your explanation is wrong. Stop and look again.
    4. Make one change.
    5. Count again at the same sizes.
    6. Compare the outputs on normal, empty, repeated and missing values.
    7. Only then use a clock, with an optimised build, to see whether anybody will notice.

    Step 3 is where most time is saved. People like to go straight from a suspicion to a change.
    """,
    reason="""
    **Why doubling works:** if the work is c · n², doubling n gives 4 · c · n², whatever c is. So the ratio shows the shape without knowing the constant. A ratio near 2 means one pass, a little above 2 means n log n, near 4 means a scan inside a scan.

    **Why the output needs its own check:** a set forgets order and repeats. The doorman's log must show guests in order of arrival, and someone who arrives twice appears twice. Many fast versions fail here, not in speed.

    **Edge case, small inputs:** for 5 names, a scan is quicker than building a set. If the list never grows, leave it alone.

    **Cost of the change:** the set needs memory for all n names. That is the usual trade: space for time.

    **Release builds:** in C++ and Rust, measure what you ship. A build without optimisation (`-O0`, or `cargo build` without `--release`) can be 3 to 50 times slower, and it slows some code much more than other code. A comparison of two debug builds can name the wrong winner.

    **Languages:** a hash set is `set` in Python, `std::unordered_set` in C++ and `HashSet` in Rust. The C++ one stores each element separately, so for small keys a sorted `std::vector` with binary search is often faster, because its elements lie next to each other.
    """,
    code="""
    def scan(names, guests):
        steps, inside = 0, []
        for guest in guests:
            for name in names:
                steps += 1
                if name == guest:
                    inside.append(guest)
                    break
        return inside, steps

    def lookup(names, guests):
        known = set(names)
        steps = len(names)
        inside = []
        for guest in guests:
            steps += 1
            if guest in known:
                inside.append(guest)
        return inside, steps

    before = None
    for n in (100, 200, 400):
        names = [f"name{i}" for i in range(n)]
        guests = [f"other{i}" for i in range(n - 3)] + ["name1", "name0", "name1"]
        old, old_steps = scan(names, guests)
        new, new_steps = lookup(names, guests)
        growth = f"{old_steps / before:.1f}" if before else "-"
        print(f"n={n}: scan {old_steps}, growth {growth}, lookup {new_steps}, same output: {old == new}")
        before = old_steps
    """,
    lines={
        5: "Count the thing you believe is expensive: one name read from the list. The count goes next to the work, not at the end.",
        12: "The one change. Everything else in `lookup` keeps the order and the repeats of the guests.",
        13: "Building the set is work as well. Leave this out and the new version looks better than it is.",
        22: "Three sizes, each twice the last. One size gives a number, three sizes give a shape.",
        24: "Mostly missing guests, which is the worst case for the scan. Three guests are found early, so the count lies a little below n · n. Two known names and a repeat check the output.",
        28: "Work and correctness in one line. A faster wrong answer must not pass unnoticed.",
    },
    predict=("n goes from 200 to 400, for both names and guests. By which factor does the work of the scan grow, and that of the lookup?",
             "The scan grows by about 4, the lookup by 2."),
    blanks=[(12, "set(names)", "Which structure answers “is it in there?” without a scan?"), (28, "old == new", "What must be true besides being faster?")],
    mistake=("""
    def scan(names, guests):
        steps, inside = 0, []
        for guest in guests:
            for name in names:
                steps += 1
                if name == guest:
                    inside.append(guest)
                    break
        return inside, steps

    def lookup(names, guests):
        steps = len(names) + len(guests)
        return sorted(set(names) & set(guests)), steps

    before = None
    for n in (100, 200, 400):
        names = [f"name{i}" for i in range(n)]
        guests = [f"other{i}" for i in range(n - 3)] + ["name1", "name0", "name1"]
        old, old_steps = scan(names, guests)
        new, new_steps = lookup(names, guests)
        growth = f"{old_steps / before:.1f}" if before else "-"
        print(f"n={n}: scan {old_steps}, growth {growth}, lookup {new_steps}, same output: {old == new}")
        before = old_steps
    """, "The counts look excellent, but “same output” is False. The intersection of two sets loses the order of arrival and the second visit of name1.",
             "Use the set only for the question “is this guest known?” and keep walking through the guests in their order."),
    checks=[
        ("Work goes 1,000, 2,100, 4,400 as the input doubles twice. What is the likely shape?", ["n", "n log n", "n²"], 1,
         "The ratios are 2.1 and about 2.1: slightly more than 2. For n² they would be near 4."),
        ("Your prediction was a growth of 4, and you measure 2. What now?", ["Apply the change anyway, it cannot hurt", "Your explanation is wrong, so look again before changing anything", "Measure until you get 4"], 1,
         "The suspected scan is not what costs the time. A change there would not help."),
        ("Which build do you measure in C++?", ["The debug build, because it is easier to read", "The optimised build that users run", "Both, and take the average"], 1,
         "Debug builds distort costs unevenly. An average of the two describes no program that anybody uses."),
    ],
    exit="E04-X03", transfer="E04-X06",
    card=("What are the four parts of an honest speed-up?",
          "A prediction with a formula, one change, counts at several doubled sizes, and proof that the output is identical."),
    glossary={"growth factor": "how much the work grows when the input doubles", "release build": "the optimised program that users run"},
)

lesson(
    id="E04-L03", title="Find where the work really is", skill="profile-hotspot", minutes=24,
    objective="Measure how the work of a program is spread over its parts, and calculate the best possible gain before you change one of them.",
    prereqs=["E04-L02"],
    retrieve=("You measured a growth factor of 2 where you expected 4. What does that tell you about your suspicion?",
              "It is wrong. The part you suspected does not dominate the work."),
    first="""
    Your monthly spending is 1,000. You are annoyed by a magazine for 10 and spend an evening cancelling it. The rent is 700. Even if every magazine in the world were free, you would save 1 percent.

    Programs are like that. One part looks ugly and gets the attention. Another part looks harmless and does the work. The part that does most of the work is called the **hotspot**. A **profile** is the bank statement of a program: a list of its parts and what each one costs.

    From the statement you can work out in advance what is possible. If a part costs 700 of 1,000 and you make it free, 300 remain. The program is then at most 1,000 / 300 = 3.3 times as fast. For the magazine it is 1,000 / 990 = 1.01.

    The comparison fails in one point. Rent is paid once a month, while the share of a program part changes with the input. A part with 5 percent today can have 90 percent when the data is ten times larger.
    """,
    build="""
    **Input:** a program with several stages. **Output:** the share of each stage and the best gain you could get from it.

    A report over 2,000 lines, with work counted in steps:

    | Stage | Steps | Share | Best possible factor |
    |---|---|---|---|
    | read | 2,000 | 0.2 % | 1.00 |
    | sort | 19,119 | 1.9 % | 1.02 |
    | remove repeats | 1,000,000 | 97.9 % | 48 |

    **Rule:** if a stage has the share p of the total, removing all of its cost makes the program 1 / (1 − p) times as fast. Making only that stage k times faster gives 1 / (1 − p + p / k).

    1. Run the program on an input of realistic size.
    2. Record the work per stage: counts, or a profiler such as `python3 -m cProfile`, Instruments or `perf`.
    3. Sort by share. Look at the largest one first.
    4. Compute the best possible factor. If it is 1.02, stop there and save your evening.
    5. Inside the hotspot, find the line that repeats, and ask why it repeats so often.
    6. Repeat with a larger input. The order of the list may change.

    A profiler reports “self” time and “total” time. A function with a large total and a small self time only calls the real culprit.
    """,
    reason="""
    **Why the formula holds:** call the total 1. The part you do not touch still costs 1 − p. The new total cannot be smaller than that, so the factor cannot be larger than 1 / (1 − p). This is known as Amdahl's law, and it is only arithmetic.

    **What it protects you from:** a perfect rewrite of a 4 percent stage gives 1.04. No one will notice, and new code brings new faults.

    **Failure you will meet:** a profile taken with a tiny example. With 20 lines, the sort looks like a quarter of the work. With 2,000 lines it is 2 percent. The small profile is correct, but it describes a program nobody complained about.

    **Alternative:** stop the running program a few times and look at what it is doing. If it is in the same function in 8 of 10 stops, that is your hotspot. It is crude and works everywhere.

    **Tradeoff:** the measuring itself costs time. A profiler that records every call makes small functions look more expensive than they are. One that takes samples disturbs less but misses rare events.

    **Languages:** in optimised C++ and Rust, small functions disappear into their callers, so the profile may name a function you did not suspect. In Python, one line that calls into a C library can be the hotspot and still look like one step.
    """,
    code="""
    from functools import cmp_to_key
    from collections import Counter

    work = Counter()

    def read(n):
        work["read"] += n
        return [f"item{(i * 7919) % 1000}" for i in range(n)]

    def order(rows):
        def compare(a, b):
            work["sort"] += 1
            return (a > b) - (a < b)
        return sorted(rows, key=cmp_to_key(compare))

    def without_repeats(rows):
        kept = []
        for row in rows:
            work["remove repeats"] += len(kept)
            if row not in kept:
                kept.append(row)
        return kept

    for n in (20, 2000):
        work.clear()
        without_repeats(order(read(n)))
        total = sum(work.values())
        print(f"{n} rows, {total} steps")
        for stage, steps in work.most_common():
            print(f"  {stage:<15}{steps / total:6.1%}  best factor {total / (total - steps):.2f}")
    """,
    lines={
        4: "One counter per stage. This is a home-made profiler for steps, and it gives the same result on every run.",
        12: "Count comparisons inside the sort, because they are its real work. Counting “one sort” would hide the cost.",
        19: "`row not in kept` may look at everything in `kept`. The line looks harmless, so its cost is counted explicitly, as an upper limit.",
        24: "A tiny input and a realistic one. At 20 rows all three stages have a visible share. At 2,000 rows only one is left.",
        29: "Sorted by cost. Read this list from the top and ignore your opinion about which code is ugly.",
        30: "The best factor you could get by making this stage free. It is the reason to start or not to start.",
    },
    predict=("The sort has a share of about 2 percent for 2,000 rows. If you made sorting free, about how much faster would the program be?",
             "About 2 percent. The other 98 percent of the work stays."),
    blanks=[(29, "work.most_common()", "Largest cost first."), (30, "total / (total - steps)", "Old total divided by what remains.")],
    mistake=("""
    from functools import cmp_to_key
    from collections import Counter

    work = Counter()

    def read(n):
        work["read"] += n
        return [f"item{(i * 7919) % 1000}" for i in range(n)]

    def order(rows):
        def compare(a, b):
            work["sort"] += 1
            return (a > b) - (a < b)
        return sorted(rows, key=cmp_to_key(compare))

    def without_repeats(rows):
        kept = []
        for row in rows:
            work["remove repeats"] += 1
            if row not in kept:
                kept.append(row)
        return kept

    for n in (20, 2000):
        work.clear()
        without_repeats(order(read(n)))
        total = sum(work.values())
        print(f"{n} rows, {total} steps")
        for stage, steps in work.most_common():
            print(f"  {stage:<15}{steps / total:6.1%}  best factor {total / (total - steps):.2f}")
    """, "The profile names the sort as the hotspot. The search through `kept` was counted as one step, although it can read a thousand entries.",
             "Count what a line really does. `in` on a list is a loop, so its cost is the length of the list."),
    checks=[
        ("A stage takes 50 percent of the time. You make it 10 times faster. How much faster is the whole program?", ["10 times", "5 times", "About 1.8 times"], 2,
         "1 / (0.5 + 0.05) = 1.82. The untouched half limits the gain."),
        ("The profile was made with 20 rows, but customers have 200,000. What is the problem?", ["Nothing, shares do not depend on size", "The hotspot may be a different one at the real size", "The profiler is too slow"], 1,
         "Parts that grow faster take over as the input grows."),
        ("`load()` has 98 percent total time and 1 percent self time. Where do you look?", ["Inside the functions that `load` calls", "At the first line of `load`", "Nowhere, 1 percent is small"], 0,
         "Its own lines cost little. The time is spent further down."),
    ],
    exit="E04-X01", transfer="E04-X06",
    card=("How do you calculate, before you start, what an optimisation can give at most?",
          "Take the share p of the part from a profile at realistic size. The whole program becomes at most 1 / (1 − p) times as fast."),
    glossary={"hotspot": "the part of a program that does most of the work", "profile": "a list of program parts with the cost of each"},
)

lesson(
    id="E04-L04", title="When the stopwatch lies", skill="measurement-limits", minutes=24,
    objective="Name the ways a timing can mislead, choose a fair way to compare two programs, and decide when a speed-up is not worth its price.",
    prereqs=["E04-L02", "E04-L03"],
    retrieve=("Which two things do you check before you trust a claim such as “twice as fast”?",
              "That the output is identical, and at which input sizes and with which build it was measured."),
    first="""
    You walk to the station in 10 minutes. On Monday it takes 14, because a train closed the crossing. On Tuesday 11, because of the rain. On no day does it take 6. The path has a true length, and everything that happens on the way only *adds* time.

    A program on a computer is walking through a busy town. Mail arrives, the screen redraws, the processor slows down because it is hot. These disturbances are called **noise**, and almost all of them make a run longer, never shorter.

    So if you time version A once and version B once, you may be comparing the rain. Say A needs 100 and B needs 97. One closed crossing hides a difference of 3 completely. If you repeat each one 9 times and take the *smallest* value, you get close to the empty street.

    Here is where the comparison stops. Sometimes the crowd is what you care about. If you build a server, users do feel the slow runs, and then the slowest 1 in 100 matters more than the best one.
    """,
    build="""
    **Input:** two versions that give the same output. **Output:** a decision, and an honest sentence about how sure you are.

    | Trap | What you see | Remedy |
    |---|---|---|
    | noise | A wins, then B wins | repeat, take the minimum or the median |
    | wrong build | B wins with `-O0`, A with `-O2` | measure the release build |
    | vanished work | 0 nanoseconds | use the result, for example print it |
    | cold start | the first run is slow | decide whether the first run matters |
    | order | the second one always wins | alternate A, B, A, B |

    **Invariant:** both versions meet the same conditions. Every advantage you give to one, you give to the other.

    1. Check the output first, then the counts. They need no clock.
    2. Decide what a user notices: total time, the slowest request, or memory.
    3. Alternate the two versions, 9 or more runs each.
    4. Compare the smallest values for a calculation, or the median and the slow end for a service.
    5. Report the size, the build, the machine and the spread. “97 against 100, spread 5” means: no visible difference.
    6. Ask what the change costs: more memory, more code, a new library.
    """,
    reason="""
    **Why the minimum:** if noise only adds, every timing is the true cost plus something ≥ 0. The smallest of many is the closest to the true cost. The average is pulled up by a single bad run.

    **When that is wrong:** if the work itself varies, for example because it depends on the input or on the network, the minimum describes only the luckiest case. Then report the median and the 99th percentile.

    **Vanished work:** an optimising compiler removes calculations whose result nobody uses. A loop that “takes 0 ns” was deleted. In C++ and Rust, print the result or pass it to a function the compiler cannot look into, such as `std::hint::black_box`.

    **Counts have limits too:** two programs with equal counts can differ by a factor of 10, because one reads neighbours and the other jumps. And fewer steps can be slower if each step is a trip to memory. Use counts to explain and clocks to confirm.

    **When to leave it alone:** the nightly job takes 40 seconds and nobody waits for it. A version that takes 4 seconds and that only one person understands is a bad trade. Speed is a feature with a price, like any other.

    **Memory counts:** a table that answers in one step but needs 6 GB does not fit on a machine with 8. Measure the peak, not only the time.
    """,
    code="""
    import random

    rng = random.Random(4)
    TRUE_COST = {"A": 100.0, "B": 97.0}

    def one_run(version):
        noise = rng.expovariate(1 / 6)
        if rng.random() < 0.1:
            noise += 60
        return TRUE_COST[version] + noise

    def mean(times):
        return sum(times) / len(times)

    def wrong_winner(summary, runs):
        wrong = 0
        for experiment in range(1000):
            a, b = [], []
            for repeat in range(runs):
                a.append(one_run("A"))
                b.append(one_run("B"))
            wrong += summary(a) <= summary(b)
        return wrong / 1000

    print("B is really 3 percent faster. How often does A win?")
    print(f"  one run each:           {wrong_winner(min, 1):.1%}")
    print(f"  mean of 9 runs each:    {wrong_winner(mean, 9):.1%}")
    print(f"  minimum of 9 runs each: {wrong_winner(min, 9):.1%}")
    """,
    lines={
        4: "Here we know the truth, because the timings are invented. That is the only way to test a method of measuring.",
        7: "Everyday noise: always positive, usually small. A run is never faster than its true cost.",
        8: "One run in ten is hit by something large, such as a backup that starts.",
        20: "A and B take turns. If the machine slows down for a minute, both suffer.",
        22: "Count how often the method names the wrong winner. This is the quality of the method, not of the programs.",
        27: "The average is no better here than a single run. One hit of 60 still adds almost 7 to the average of nine runs.",
        28: "Nine runs and the smallest value. Nearly all noise is gone, because one quiet run is enough.",
    },
    predict=("With one run each, how often does the slower version A look faster: about 1, 35 or 50 percent?",
             "About 35 percent. A single run is not much better than guessing for a difference of 3 percent."),
    blanks=[(28, "min", "Which summary suits noise that only adds time?"), (20, 'one_run("A")', "The two versions take turns.")],
    mistake=("""
    import random

    rng = random.Random(4)
    TRUE_COST = {"A": 100.0, "B": 97.0}

    def one_run(version, busy):
        noise = rng.expovariate(1 / 6) + (8 if busy else 0)
        return TRUE_COST[version] + noise

    def wrong_winner(runs):
        wrong = 0
        for experiment in range(1000):
            a = [one_run("A", busy=False) for repeat in range(runs)]
            b = [one_run("B", busy=True) for repeat in range(runs)]
            wrong += min(a) <= min(b)
        return wrong / 1000

    print("B is really 3 percent faster. How often does A win?")
    print(f"  minimum of 9 runs each: {wrong_winner(9):.1%}")
    """, "A wins almost every time, although B is faster. All runs of A came first, on a quiet machine. Then a backup started, and all runs of B were hit by it.",
             "Alternate the versions: A, B, A, B. Then a disturbance hits both, and the smallest values can be compared."),
    checks=[
        ("A loop in C++ takes 0 nanoseconds with `-O2`. What is the likely reason?", ["The processor is very fast", "The result is never used, so the compiler removed the loop", "The clock is broken"], 1,
         "Optimising compilers delete work without visible effect. Use the result."),
        ("A web service must feel quick to everybody. Which number do you report?", ["The fastest of 100 requests", "The median and the slowest 1 percent", "The first request"], 1,
         "Users meet the slow requests too. The fastest one describes nobody's typical day."),
        ("New: 97 ms, old: 100 ms, and repeated runs vary by 5 ms. The new code is twice as long. What do you do?", ["Merge it, faster is better", "Keep the old one, the gain is within the noise and has a price", "Measure once more and take the better result"], 1,
         "The data does not show a real gain, and the cost in code is certain."),
    ],
    exit="E04-X04", transfer="E04-X06",
    card=("Why is the smallest of several timings often better than the average, and when is it not?",
          "Noise only adds time, so the smallest value is closest to the true cost. If the slow cases matter to users, report the median and the slow end instead."),
    glossary={"noise": "disturbances that change a measurement but not the program", "median": "the middle value of the sorted timings"},
)

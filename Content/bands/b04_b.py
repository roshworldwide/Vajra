import textwrap

from authoring import lesson


def _at(code, notes):
    """Map a snippet of a source line to its line number, so notes stay attached when code moves."""
    rows = textwrap.dedent(code).strip("\n").split("\n")
    return {next(i for i, r in enumerate(rows, 1) if key in r): why for key, why in notes.items()}


def _gap(code, *items):
    rows = textwrap.dedent(code).strip("\n").split("\n")
    return [(next(i for i, r in enumerate(rows, 1) if hide in r), hide, hint) for hide, hint in items]


_SEARCH = """
def first_true(n, test):
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if test(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


prices = [2, 4, 4, 7, 9, 12]
for x in (1, 4, 5, 20):
    print("first price >=", x, "is at", first_true(len(prices), lambda i: prices[i] >= x))

rain = [0, 6, 1, 0, 2, 9]
found = first_true(len(rain), lambda i: rain[i] >= 5)
scanned = next(i for i, r in enumerate(rain) if r >= 5)
print("rain: halving says day", found, "but the first wet day is", scanned)
"""

lesson(
    id="B04-L05", title="Halve the range, keep the promise", skill="binary-search", minutes=22,
    objective="Find the first position where a condition becomes true by halving a range, state the promise the two borders keep, and recognise a condition for which halving is not allowed.",
    retrieve=("A loop keeps `lo < hi` and each turn either raises `lo` or lowers `hi`. Why must it end?",
              "The distance `hi - lo` is a whole number that shrinks every turn and cannot go below zero."),
    first="""
    You open a dictionary in the middle to find the first word starting with M. You see "karate". Everything before that page is too early, so you ignore the left half. You open the middle of what remains and see "piano". That page starts with P, so the first M word is here or earlier. A few more openings and you are there.

    You were asking one yes-or-no question about each page: "is this page at M or later?" In order, the answers are no, no, no, yes, yes, yes. There is a single place where no turns into yes, and you hunt for that border.

    This is **binary search**. A condition whose answers never go back from yes to no is called **monotone**.

    Shuffle the pages and the trick is gone. A "no" in the middle would tell you nothing about the pages before it.
    """,
    build="""
    **Input:** a number of positions n and a test for each position. **Output:** the first position where the test is true, or n if there is none.

    Prices 2, 4, 4, 7, 9, 12 and the test "price ≥ 5":

    | lo | hi | mid | price | test | next range |
    |---|---|---|---|---|---|
    | 0 | 6 | 3 | 7 | yes | 0..3 |
    | 0 | 3 | 1 | 4 | no | 2..3 |
    | 2 | 3 | 2 | 4 | no | 3..3 |

    lo and hi meet at 3. Position 3 holds the 7.

    **Invariant, the promise:** every position before `lo` is a no. Every position from `hi` on is a yes. The positions from `lo` to `hi − 1` are still unknown.

    1. Start with lo = 0 and hi = n. Nothing is known yet, so both promises are empty and true.
    2. While unknown positions remain, test the middle one.
    3. Yes: the border is at mid or earlier, so hi = mid.
    4. No: the border is after mid, so lo = mid + 1.
    5. When lo = hi, nothing is unknown. That position is the border.
    """,
    reason="""
    **Correct:** if `test(mid)` is no, monotonicity says every earlier position is a no as well, so lo may jump to mid + 1. If it is yes, every later position is a yes, so hi may drop to mid. Both promises survive. At the end they meet, and lo is the first yes.

    **Terminates:** when `lo < hi`, rounding down gives lo ≤ mid < hi. So hi = mid shrinks the range, and lo = mid + 1 shrinks it too. A different pairing such as `lo = mid` with the same rounding can stay on lo forever once two positions remain.

    **Cost:** each turn halves the unknown part. That is about log₂ n tests: 20 for a million positions, 30 for a billion. A scan needs up to n.

    **Counterexample:** daily rain 0, 6, 1, 0, 2, 9 with the test "at least 5" gives no, yes, no, no, no, yes. The middle day is a no, so the search discards the left half, and the correct answer, day 1, goes with it. It reports day 5. Nothing crashed. The program trusted a promise that the data never made.

    **Alternative:** Python's `bisect_left`, C++ `lower_bound` and Rust `partition_point` do this for sorted data. Write your own when the test is not a plain comparison.

    **Languages:** in C++ with `int`, `(lo + hi) / 2` can overflow for huge ranges. Use `lo + (hi - lo) / 2`. In Rust, `hi = mid - 1` on a `usize` of 0 panics in a debug build. The half-open version never needs it.
    """,
    code=_SEARCH,
    lines=_at(_SEARCH, {
        "lo, hi = 0, n": "hi starts at n, one past the end. That leaves room for the answer “no position works”.",
        "while lo < hi": "Unknown positions remain exactly while lo < hi. With `<=` the loop would test position n or never stop.",
        "mid = (lo": "Rounding down keeps mid below hi, so every turn makes progress.",
        "hi = mid": "mid itself may be the first yes, so keep it. Writing mid − 1 here can throw the answer away.",
        "lo = mid + 1": "mid is a no and cannot be the answer. Leave it out, or the loop can get stuck on it.",
        "for x in (1, 4, 5, 20)": "Four boundary cases: before everything, a repeated value, a missing value, after everything.",
        "found = first_true": "The function runs without complaint on unsuitable data. Checking that the test is monotone is your job.",
    }),
    predict=("For x = 4 the list has two 4s, at positions 1 and 2. Which one is reported, and why?",
             "Position 1. A yes only moves hi down to mid, so the search keeps looking for an earlier yes."),
    blanks=_gap(_SEARCH, ("lo, hi = 0, n", "Which range is unknown at the start, and where can “none” live?"),
                ("hi = mid", "mid is a yes. Can it still be the answer?"),
                ("lo = mid + 1", "mid is a no. Can it still be the answer?")),
    mistake=(_SEARCH.replace("            hi = mid\n", "            hi = mid - 1\n"),
             "For x = 4 it answers 0, where the price is 2. The search tested position 1, found a yes, and threw that position away.",
             "Use hi = mid when the range is half-open. The position you have just approved must stay inside the promise."),
    checks=[
        ("The loop ends with lo = hi = n. What does that mean?", ["The last position is the answer", "No position passes the test", "The input was not sorted"], 1,
         "The promise says every position before lo is a no. With lo = n, that is all of them."),
        ("Which test is monotone over days 1, 2, 3, … for a savings account that only receives money?",
         ["The balance is at least 500", "Today's deposit is at least 50", "The balance is an even number"], 0,
         "The balance never falls, so once it reaches 500 it stays there. The other two can flip back and forth."),
        ("The answers in order are no, yes, no, yes. What does this search return?",
         ["Always the first yes", "Always n", "Some position, but not reliably the first yes"], 2,
         "The algorithm still halves and still stops. The argument for discarding a half is what is missing."),
    ],
    exit="B04-E05", transfer="B04-E20",
    card=("State the two promises kept by lo and hi in a half-open search for the first yes.",
          "Everything before lo is a no. Everything from hi on is a yes. When they meet, that position is the first yes, or n if there is none."),
    prereqs=("B04-L01",),
    glossary={"monotone": "never switching back: once the answer is yes, it stays yes", "binary search": "finding a border by testing the middle of the unknown range"},
)

_PICK = """
def pick(n, k, s):
    low = k * (k + 1) // 2
    high = k * (2 * n - k + 1) // 2
    if not low <= s <= high:
        return None
    chosen = list(range(1, k + 1))
    extra = s - low
    ceiling = n
    for i in range(k - 1, -1, -1):
        step = min(extra, ceiling - chosen[i])
        chosen[i] += step
        extra -= step
        ceiling -= 1
    return chosen


for s in (5, 6, 11, 15, 16):
    got = pick(6, 3, s)
    if got is None:
        print(s, "impossible")
    else:
        print(s, got, "sum", sum(got), "distinct", len(set(got)) == 3)
"""

lesson(
    id="B04-L06", title="Find the limits, then build", skill="constructive-reasoning", minutes=22,
    objective="Derive a necessary condition for an object to exist, then give a construction that succeeds whenever the condition holds, so that yes and no are both proven.",
    retrieve=("What is 1 + 2 + … + k?", "k(k + 1)/2. For k = 3 it is 6."),
    first="""
    You have cards numbered 1 to 6 and must take exactly 3 of them. Can their sum be 11?

    Start with what is certain. The smallest three cards give 1 + 2 + 3 = 6. The largest three give 4 + 5 + 6 = 15. A sum of 5 or 16 is impossible, and nobody needs to try.

    That only rules things out. Is everything between 6 and 15 possible? Begin with 1, 2, 3 and slide the biggest card up. 1, 2, 4 has sum 7. Then 1, 2, 5 has 8 and 1, 2, 6 has 9. The top card is stuck now, so slide the next one: 1, 3, 6 has 10 and **1, 4, 6 has 11**. Each step adds exactly 1, so no sum is skipped.

    The first half is a **necessary condition**. The second half is a **construction**. You need both. A limit without a construction is only a guess that the answer is yes.
    """,
    build="""
    **Input:** n, k and s. **Output:** k different numbers from 1 to n with sum s, or the message that none exist.

    Sliding one step at a time works, but we can jump. For n = 6, k = 3, s = 11, start from 1, 2, 3 with 5 extra to hand out:

    | Card | Now | Highest place it may take | Step | Extra left |
    |---|---|---|---|---|
    | third | 3 | 6 | 3 | 2 |
    | second | 2 | 5 | 2 | 0 |
    | first | 1 | 4 | 0 | 0 |

    Result: 1, 4, 6.

    **Invariant:** the cards are different and increasing, and their sum plus the extra equals s.

    1. Compute the smallest and the largest possible sum. If s is outside, stop.
    2. Take 1 to k. The extra is s minus their sum.
    3. From the last card to the first, move it up as far as the extra and its ceiling allow.
    4. Lower the ceiling by one for the next card, so two cards never meet.
    """,
    reason="""
    **Why “no” is right:** any k different numbers from 1 to n have a sum of at least 1 + … + k and at most (n − k + 1) + … + n. Outside those limits, no search could succeed.

    **Why “yes” is right:** if every card moves to its ceiling, the sum is the largest possible sum. So the total room to move is exactly high − low. Since s ≤ high, the extra always fits. A card that stops early means the extra is gone, and the cards before it have not moved. The order stays strict.

    **Terminates:** k steps, one per card. **Cost:** O(k), plus printing.

    **Counterexample to skipping the second half:** a necessary condition is not always enough. "Split 1 to n into two groups with equal sums" needs an even total. For this particular set of numbers that turns out to be enough. For the set 1, 1, 4 the total is also even, and no split exists. The construction is what tells the two situations apart.

    **Alternative:** try all choices. C(6, 3) = 20 is fine, but C(60, 30) is above 10¹⁷. Keep the brute force as a tester for small n. That is how you find out that your condition was too weak.

    **Languages:** `k * (2n − k + 1)` no longer fits a signed 32-bit integer at n = k = 50,000. Use `long long` in C++ and `i64` in Rust, and multiply before you halve.
    """,
    code=_PICK,
    lines=_at(_PICK, {
        "low = k": "The smallest possible sum. Anything below it is impossible for every choice, not just for this method.",
        "high = k": "The largest possible sum: k numbers from n − k + 1 to n, average (2n − k + 1)/2.",
        "if not low": "The limits are checked once, here. Everything after this line may rely on success.",
        "for i in range(k - 1": "Start with the largest card. If the small ones moved first, they would run into their neighbours.",
        "step = min": "Move as far as the remaining extra asks for, but never above the ceiling.",
        "ceiling -= 1": "The next card must stay below this one. Without this line two cards end on the same number.",
        "print(s, got": "The program checks its own answer: right sum, no repeats. Do this whenever many answers are allowed.",
    }),
    predict=("For s = 15 the extra is 9. Which cards move, and by how much?",
             "All three move by 3: 3 → 6, 2 → 5 and 1 → 4. That uses 9, and the result is the largest choice 4, 5, 6."),
    blanks=_gap(_PICK, ("low <= s <= high", "Which sums can exist at all?"),
                ("min(extra, ceiling - chosen[i])", "Two things limit the step. Which ones?"),
                ("ceiling -= 1", "What keeps two cards from landing on the same number?")),
    mistake=(_PICK.replace("        ceiling -= 1\n", ""),
             "For s = 15 it prints [3, 6, 6]. The sum is right, but 6 was used twice, so the answer is illegal.",
             "Lower the ceiling after each card. Check every rule of the statement, not only the sum."),
    checks=[
        ("You proved that s must lie between low and high. What have you shown so far?",
         ["Every s in the range works", "Sums outside the range are impossible", "The construction is unique"], 1,
         "That is the necessary half. The range could still have holes until you show how to reach each value."),
        ("Your construction fails on one input that meets your condition. What are the two possible explanations?",
         ["The condition is too weak, or the construction is not good enough", "The input is illegal, or the computer is too slow", "The oracle is broken, or the condition is too strict"], 0,
         "Brute force on that small input tells you which. If brute force finds an answer, repair the construction."),
    ],
    exit="B04-E06", transfer="B04-E21",
    card=("What two arguments does a “build it or say impossible” task need?",
          "A necessary condition that proves every “impossible”, and a construction that always succeeds when the condition holds."),
    prereqs=("B02-L06",),
    glossary={"necessary condition": "something that must be true whenever an answer exists", "construction": "a method that produces an answer directly"},
)

_CYCLES = """
def cycles(goes_to):
    seen = [False] * len(goes_to)
    found = []
    for start in range(len(goes_to)):
        if seen[start]:
            continue
        loop = []
        spot = start
        while not seen[spot]:
            seen[spot] = True
            loop.append(spot)
            spot = goes_to[spot]
        found.append(loop)
    return found


goes_to = [2, 0, 1, 4, 3, 5]
loops = cycles(goes_to)
print("loops:", loops)
print("fewest swaps:", sum(len(loop) - 1 for loop in loops))

row, swaps = goes_to[:], 0
for i in range(len(row)):
    while row[i] != i:
        j = row[i]
        row[i], row[j] = row[j], row[i]
        swaps += 1
print("swaps really used:", swaps, "row:", row)
"""

lesson(
    id="B04-L07", title="Follow the arrows until they close", skill="permutation-cycles", minutes=20,
    objective="Split a rearrangement into its closed loops, and use the loops to compute the fewest swaps that put everything in place.",
    retrieve=("A list contains each of 0, 1, …, n − 1 exactly once. Can two positions point to the same place?",
              "No. Each target appears once, so each place has exactly one arrow coming in and one going out."),
    first="""
    Six people sit in chairs 0 to 5. Each holds a ticket with the chair they should be in: 2, 0, 1, 4, 3, 5.

    Follow the tickets from chair 0. It says 2. Chair 2 says 1. Chair 1 says 0, and you are back. Chairs 0, 2 and 1 form a loop. Chair 3 says 4, and chair 4 says 3: another loop. Chair 5 says 5, a loop of one. That person is already right.

    A list like this, where every chair is named exactly once, is a **permutation**. Its closed loops are called **cycles**. Following the arrows can never lead into the middle of an old loop, because every chair has only one arrow coming in.

    People swap places two at a time. The loop picture tells you how many swaps you need. It does not tell you how far anyone has to walk.
    """,
    build="""
    **Input:** `goes_to`, where the item at position i belongs at position `goes_to[i]`. **Output:** the loops and the fewest swaps.

    For 2, 0, 1, 4, 3, 5:

    | start | path | loop | swaps needed |
    |---|---|---|---|
    | 0 | 0 → 2 → 1 → 0 | 0, 2, 1 | 2 |
    | 1, 2 | seen already | – | – |
    | 3 | 3 → 4 → 3 | 3, 4 | 1 |
    | 5 | 5 → 5 | 5 | 0 |

    Total: 3 swaps.

    **Invariant:** every position marked as seen belongs to exactly one finished loop or to the loop being walked now.

    1. For each position that has not been seen, start a new loop.
    2. Mark it, record it, follow the arrow.
    3. Stop when the arrow leads to a marked position. That is always the start of this loop.
    4. A loop of length L needs L − 1 swaps. Add them up.
    """,
    reason="""
    **The walk closes at its start:** each position has one incoming arrow. The first repeated position cannot be in the middle of the loop, because its only incoming arrow has already been used. So it is the start.

    **Enough swaps:** swap the item at the start into its right place. That item is finished and the loop is one shorter. After L − 1 swaps the last item is right as well.

    **No fewer:** one swap can change the number of loops by at most one. It splits one loop in two or joins two loops. A finished row has n loops, each of length 1. Starting with c loops you need at least n − c swaps, and the method uses exactly n − c.

    **Cost:** each position is marked once, so the time is O(n) and the memory is O(n), even though the loops are nested.

    **Edge case:** counting misplaced items is not enough. 1, 0, 3, 2 and 1, 2, 3, 0 both have four misplaced items. The first needs 2 swaps and the second needs 3.

    **Alternative:** really carry out the swaps, as the last part of the program does. It gives the same number and the final row, but it destroys the input. Loops also answer other questions, such as what the row looks like after a billion repetitions.

    **Languages:** in C++, choose `std::vector<char>` or `std::vector<bool>` for the marks. In Rust, index with `usize` and copy the next position out before you change the vector.
    """,
    code=_CYCLES,
    lines=_at(_CYCLES, {
        "seen = [False]": "One mark per position. Without marks the inner loop would walk around the same loop forever.",
        "if seen[start]": "This position already belongs to a loop. Walking it again would count the loop twice.",
        "while not seen[spot]": "Stop at the first marked position. In a permutation that is always the start of this loop.",
        "spot = goes_to[spot]": "Follow the arrow, not the next index. Neighbouring positions have nothing to do with each other here.",
        "sum(len(loop) - 1": "The last item of a loop falls into place for free, so a loop of length L costs L − 1.",
        "while row[i] != i": "This part performs the swaps for real. Each swap puts one item in its final place.",
    }),
    predict=("Every item is already in place. How many loops are there among n positions, and how many swaps?",
             "n loops of length 1, and 0 swaps."),
    blanks=_gap(_CYCLES, ("while not seen[spot]", "When has the loop closed?"),
                ("spot = goes_to[spot]", "Where does the arrow lead?"),
                ("len(loop) - 1", "Why does a loop of three need only two swaps?")),
    mistake=(_CYCLES.replace("sum(len(loop) - 1 for loop in loops)", "sum(g != i for i, g in enumerate(goes_to)) // 2"),
             "It claims 2 swaps because five items are misplaced and 5 // 2 = 2. The real swaps underneath take 3.",
             "Half the misplaced items is right only when every loop has length 2. Count length − 1 for each loop."),
    checks=[
        ("A row of 10 items splits into loops of lengths 5, 3, 1 and 1. Fewest swaps?", ["8", "6", "5"], 1, "10 items minus 4 loops is 6. By loop: 4 + 2 + 0 + 0."),
        ("You swap two items that are in different loops. What happens to the number of loops?", ["It grows by one", "It stays the same", "It falls by one"], 2,
         "The two loops join into one. That is a step away from the goal, so a best plan never does it."),
        ("The list is 1, 1, 2. Why does the loop argument not apply?", ["Two arrows point to position 1, so it is not a permutation", "It is too short", "Position 0 is missing a mark"], 0,
         "With two arrows into one position, a walk can run into the middle of a loop and never return to its start."),
    ],
    exit="B04-E07", transfer="B04-E21",
    card=("Why does a loop of length L need exactly L − 1 swaps?",
          "Each swap can fix one item, and the last item is then right as well. One swap adds at most one loop, so fewer cannot work."),
    prereqs=("B03-L02",),
    glossary={"permutation": "a list that contains each position exactly once", "cycle": "a closed loop of positions under a permutation"},
)

_STACK = """
def next_greater(a):
    answer = [None] * len(a)
    waiting = []
    for i, x in enumerate(a):
        while waiting and a[waiting[-1]] < x:
            answer[waiting.pop()] = i
        waiting.append(i)
        print("read", x, "waiting:", [a[j] for j in waiting])
    return answer


heights = [5, 3, 4, 4, 6, 1]
answer = next_greater(heights)
for i, j in enumerate(answer):
    print(i, heights[i], "->", "nothing" if j is None else f"{heights[j]} at {j}")
"""

lesson(
    id="B04-L08", title="Keep only those still waiting", skill="monotonic-stack", minutes=22,
    objective="Find the next larger value for every position in one pass by keeping a stack of unanswered positions, and explain why each position is removed at most once.",
    retrieve=("You push 5, then 3, then pop. What comes out, and what is left on top?",
              "3 comes out. 5 is on top. A stack returns the most recent item first."),
    first="""
    People arrive in a queue one at a time: heights 5, 3, 4, 4, 6, 1. Each one asks, "Who is the first person behind me who is taller than I am?"

    5 has no answer yet and waits. 3 waits as well. Then 4 arrives. The 3 has its answer and stops waiting. The 5 does not care about a 4. The next 4 is not *taller* than the first 4, so both wait. Then 6 arrives and answers everyone at once: 4, 4 and 5.

    Look at the people waiting at any moment: 5, then 5 3, then 5 4, then 5 4 4. They never get taller towards the end. If someone short stood in front of someone taller, the short one would already have an answer.

    That list is a **monotonic stack**: a stack whose values keep one direction. In a real queue people may leave from the front. Here only the most recent end is ever touched.
    """,
    build="""
    **Input:** a list of numbers. **Output:** for each position, the first later position with a strictly larger value, or nothing.

    | i | value | leaves the stack | stack afterwards (values) |
    |---|---|---|---|
    | 0 | 5 | – | 5 |
    | 1 | 3 | – | 5 3 |
    | 2 | 4 | 3 → answer 2 | 5 4 |
    | 3 | 4 | – | 5 4 4 |
    | 4 | 6 | 4, 4, 5 → answer 4 | 6 |
    | 5 | 1 | – | 6 1 |

    Positions 4 and 5 are still waiting at the end, so they have no answer.

    **Invariant:** the stack holds exactly the positions without an answer so far, in order, and their values never increase from bottom to top.

    1. For each new value, look at the top of the stack.
    2. While the top is smaller, the new position is its answer. Pop it.
    3. Push the new position.
    4. Whoever remains at the end has no larger value after them.
    """,
    reason="""
    **Correct:** a position leaves the stack at the first later value that is larger. It cannot leave earlier, because only a larger value removes it. It cannot be overlooked either. If a new value is larger than some waiting value, it is also larger than everything above it on the stack, so all of those are popped first and the value is reached.

    **Cost:** a single step may pop many items, but each position is pushed once and popped at most once. So there are at most 2n stack operations in total: O(n) time and O(n) memory. For each position, scanning right until a larger value appears costs O(n²) on a falling list such as 5, 4, 3, 2, 1.

    **Edge case, ties:** with `<`, equal values do not answer each other. With `<=`, the first 4 would get the second 4. Both can be the right choice. It depends on whether the question says "taller" or "at least as tall".

    **Alternative:** go from right to left and keep the candidates that could still be an answer. It costs the same and some people find it easier to picture. The stack of waiting positions has one practical advantage: it works while the data is still arriving.

    **Store positions, not values.** From a position you can always look up the value. From a value you cannot recover where it was.

    **Languages:** C++ `std::vector` with `back` and `pop_back` works as a stack, but calling `back` on an empty vector is undefined behaviour. Rust's `last()` returns an `Option` and forces you to handle the empty case.
    """,
    code=_STACK,
    lines=_at(_STACK, {
        "answer = [None]": "Everyone starts without an answer. Those who never get one need no extra step at the end.",
        "waiting = []": "Positions that still need a larger value. The most recent one is on top.",
        "while waiting and": "`waiting and` guards the empty stack. `while`, because one tall value can answer several people.",
        "answer[waiting.pop()] = i": "The new position is the answer for the one that leaves. Storing i, not x, keeps the distance available.",
        "waiting.append(i)": "Every position waits at least once. Skip this line and nobody would ever get an answer.",
        "print(\"read\"": "The trace shows the invariant: the waiting values never rise from left to right.",
    }),
    predict=("The value 6 arrives while 5, 4, 4 are waiting. How many pops happen, and what is on the stack afterwards?",
             "Three pops, because all three are smaller. Then 6 is pushed and stands alone."),
    blanks=_gap(_STACK, ("a[waiting[-1]] < x", "When does the new value answer the one on top?"),
                ("answer[waiting.pop()] = i", "Who gets an answer, and what is it?"),
                ("waiting.append(i)", "Does the new position have its own answer yet?")),
    mistake=(_STACK.replace("while waiting and a[waiting[-1]] < x", "while waiting and a[waiting[-1]] <= x"),
             "The first 4 reports “4 at 3”. That neighbour is equally tall, not taller. Its real answer is the 6 at position 4.",
             "Pop only while the top is strictly smaller. Decide the tie rule from the wording before you write the comparison."),
    checks=[
        ("Which list makes the stack grow to its full size n?", ["1, 2, 3, 4, 5", "5, 4, 3, 2, 1", "3, 1, 3, 1, 3"], 1,
         "In a falling list nobody ever gets an answer, so everyone stays on the stack."),
        ("One step popped 1000 items. Does this ruin the O(n) bound?", ["No, those items were pushed once each and never return", "Yes, that step costs 1000", "Only if it happens on the last step"], 0,
         "Count pops over the whole run. There are never more pops than pushes, and there are n pushes."),
        ("You want the next *smaller* value instead. What changes?", ["Sort the list first", "Pop while the top is larger than the new value", "Push only small values"], 1,
         "The people waiting are now those without a smaller value after them. The comparison flips, and the rest stays."),
    ],
    exit="B04-E08",
    card=("What does the stack contain while you search for next larger values, and in which order are the values?",
          "Exactly the positions without an answer yet. Their values never increase from bottom to top."),
    prereqs=("B03-L08",),
    glossary={"monotonic stack": "a stack whose values stay in one direction because items that break the order are removed first"},
)

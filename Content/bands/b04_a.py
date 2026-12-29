from authoring import lesson

lesson(
    id="B04-L01", title="Count pairs from both ends", skill="two-pointers", minutes=18,
    objective="Given a sorted list and a limit, count every pair whose sum is at most the limit in one pass, and explain why each move settles a whole group of pairs.",
    retrieve=("In a sorted list, the smallest plus the largest value is above the target. Which of the two can you throw away for good?",
              "The largest. Its sum with the smallest partner is already too big, so every other partner makes it worse."),
    first="""
    A small lift carries two people and at most 9 units of weight. Five people wait in a line, lightest first: 1, 3, 4, 6, 8. How many different pairs could ride?

    Point one finger at the lightest person and one at the heaviest. 1 + 8 = 9 fits. Now something useful happens. If 1 can ride with the heaviest person, 1 can ride with **everyone** in between too. That is 4 pairs settled by a single check. Person 1 is finished, so the left finger moves on.

    Next, 3 + 8 = 11 is too heavy. Everyone still between the fingers weighs at least 3, so 8 has no partner left. The right finger moves in.

    The two fingers are called **two pointers**. The picture stops working when the line is not sorted, because then "everyone in between" says nothing about weight.
    """,
    build="""
    **Input:** a list of weights and a limit. **Output:** the number of pairs of different people whose sum is at most the limit.

    Sorted weights 1, 3, 4, 6, 8 at positions 0 to 4, limit 9:

    | left | right | sum | fits? | pairs added | what is settled |
    |---|---|---|---|---|---|
    | 0 (1) | 4 (8) | 9 | yes | 4 | every pair with 1 |
    | 1 (3) | 4 (8) | 11 | no | 0 | every pair with 8 |
    | 1 (3) | 3 (6) | 9 | yes | 2 | every pair with 3 |
    | 2 (4) | 3 (6) | 10 | no | 0 | every pair with 6 |
    | 2 | 2 | – | stop | – | nobody left to pair |

    Total: 6.

    **Invariant:** every pair with at least one person outside `left..right` has been judged exactly once.

    1. Sort. Put `left` at the start and `right` at the end.
    2. While `left < right`, look at the sum of the two ends.
    3. If it fits, add `right - left` and move `left` up.
    4. Otherwise move `right` down.
    5. Report the count.
    """,
    reason="""
    **Correct:** when the ends fit, `left` also fits with every position from `left + 1` to `right`, because those values are not larger than the right end. That is `right - left` pairs. When the ends do not fit, `right` fails with every remaining partner, because those partners are not smaller than the left end. So each removal judges all pairs of the removed person, and no pair is judged twice.

    **Terminates:** every turn moves one pointer by one, and they start n − 1 apart.

    **Cost:** O(n log n) to sort, then O(n) for the walk. Checking all pairs costs about n²/2. For 200,000 people that is 20 billion checks against 200,000 moves.

    **Edge cases:** zero or one person gives no turns and the answer 0. Equal weights are fine, because the argument only uses "not larger" and "not smaller".

    **Alternative:** for each person, binary search the heaviest allowed partner. It is also O(n log n), but you must avoid pairing someone with themselves and counting a pair twice.

    **Languages:** the count can reach about 2·10¹⁰ for 200,000 people. Python does not care. In C++ use `long long`, and in Rust convert the `usize` difference to `u64`.
    """,
    code="""
    def pairs_within(a, limit):
        left, right = 0, len(a) - 1
        count = 0
        while left < right:
            if a[left] + a[right] <= limit:
                count += right - left
                left += 1
            else:
                right -= 1
        return count


    weights = sorted([6, 1, 8, 3, 4])
    print("sorted:", weights)
    for limit in (3, 9, 100):
        print("limit", limit, "pairs", pairs_within(weights, limit))
    """,
    lines={
        2: "The pointers start at the extremes because the whole argument is about the lightest and heaviest people who remain.",
        4: "Strictly less. With `<=` the last turn would look at one person standing with themselves.",
        5: "`<=` because a sum equal to the limit is allowed. With `<`, limit 9 would lose 1 + 8 and 3 + 6.",
        6: "One check settles a group: `left` pairs with each of the `right - left` people after it.",
        9: "The heaviest person has no partner left. Moving `left` here would throw away pairs that were never judged.",
        13: "Sorting is what makes the argument true. Remove it and the program still runs, but the count is wrong.",
    },
    predict=("The limit is 100, so every pair fits. How many turns does the loop take for 5 people, and what does it add on each turn?",
             "4 turns. It adds 4, 3, 2 and 1, which is 10. That is every pair among 5 people."),
    blanks=[(5, "a[left] + a[right] <= limit", "What has to be true for the two ends to ride together?"),
            (6, "right - left", "How many partners does the left person have, all settled at once?"),
            (9, "right -= 1", "The ends are too heavy together. Who has no hope left?")],
    mistake=("""
    def pairs_within(a, limit):
        left, right = 0, len(a) - 1
        count = 0
        while left < right:
            if a[left] + a[right] <= limit:
                count += 1
                left += 1
            else:
                right -= 1
        return count


    weights = sorted([6, 1, 8, 3, 4])
    print("sorted:", weights)
    for limit in (3, 9, 100):
        print("limit", limit, "pairs", pairs_within(weights, limit))
    """, "With limit 100 it reports 4 pairs among 5 people, although all 10 pairs fit. Each person is finished after one partner is counted.",
             "Add `right - left`. Moving `left` abandons all its partners, so all of them must be counted before the move."),
    checks=[
        ("The ends are too heavy together. Why is it safe to drop the right person?",
         ["They are the heaviest person of all", "Everyone still between the pointers weighs at least as much as the left person", "They were already counted"], 1,
         "The left person is the lightest partner still available. If even that partner fails, the others fail too."),
        ("The list is 8, 1, 6 and nobody sorted it. What goes wrong?",
         ["The loop never ends", "It crashes at the last position", "It may drop a person who still has a partner"], 2,
         "The loop still ends and stays in range. The argument for dropping someone needs the order."),
        ("All n weights are 5 and the limit is 10. What is the count?", ["n − 1", "n(n − 1)/2", "0"], 1,
         "5 + 5 = 10 fits, so every pair counts. The additions are n − 1, n − 2, …, 1."),
    ],
    exit="B04-E01", transfer="B04-E19",
    card=("Counting pairs with sum ≤ limit in a sorted list: the two ends fit. How many pairs do you add, and which pointer moves?",
          "Add `right - left`, then move `left` up. The left value fits with everything up to `right`, so it is finished."),
    prereqs=("B02-L04", "B03-L07"),
    glossary={"two pointers": "two positions that move through data in a fixed direction, so the total number of moves stays linear"},
)

lesson(
    id="B04-L02", title="Slide a block of fixed length", skill="fixed-window", minutes=18,
    objective="Update the total of a block of k neighbours in constant time as it slides, and tell apart questions about blocks, subsequences and free choices.",
    retrieve=("You have prefix sums. How do you get the sum of positions 2 to 4 without adding three numbers?",
              "`prefix[5] - prefix[2]`: everything before position 5 minus everything before position 2."),
    first="""
    Hold a paper frame over a row of numbers: 4, 1, 5, 2, 3. The frame shows exactly three neighbours. At first it shows 4, 1, 5, and their total is 10.

    Slide the frame one place to the right. The 2 comes in and the 4 goes out. The 1 and the 5 did not change, so do not add them again. The new total is 10 + 2 − 4 = 8.

    That is a **fixed window**: a block of neighbours whose length never changes. One value enters, one leaves.

    The frame stops being the right picture when the question lets you pick numbers that are not neighbours. "Best three days in a row" and "best three days" sound alike and have different answers.
    """,
    build="""
    **Input:** a list and a length k. **Output:** the largest total of k neighbours.

    List 4, 1, 5, 2, 3 with k = 3:

    | last position i | enters | leaves | total | best |
    |---|---|---|---|---|
    | 2 | first block | – | 10 | 10 |
    | 3 | 2 | 4 | 8 | 10 |
    | 4 | 3 | 1 | 10 | 10 |

    **Invariant:** after handling position i, `total` is the sum of positions i − k + 1 to i.

    1. Add the first k values. That total is also the best so far.
    2. For each later position i, add `a[i]` and subtract `a[i - k]`.
    3. Update the best.

    Before you reach for a window, name the kind of choice:

    | Kind | Neighbours only? | Order kept? | From 4, 1, 5, 2, 3 |
    |---|---|---|---|
    | **subarray** | yes | yes | 1, 5, 2 |
    | **subsequence** | no | yes | 1, 2, 3 |
    | **subset** | no | no | 5, 4, 3 in any order |

    A window only ever sees subarrays.
    """,
    reason="""
    **Correct:** blocks ending at i − 1 and at i share everything except two values, so one addition and one subtraction restore the invariant. Every block of length k ends at exactly one i, so none is missed.

    **Cost:** O(n) time and O(1) extra space. Adding each block from scratch costs O(n·k). With n = 200,000 and k = 100,000 that is about 10¹⁰ additions.

    **Counterexample to a wrong reading:** the program below asks how many triples *rise*. Among the blocks there are 0. Among the subsequences there is 1, namely 1, 2, 3. If the order is free, all 10 triples can be made to rise. Same list, three answers. Decide which one the statement means before you write a loop.

    **Alternative:** prefix sums also give each block in O(1), and they answer blocks of any length. They cost O(n) memory. A window is better when values stream in, or when you track something that cannot be subtracted from a prefix.

    **Languages:** with real numbers, adding and subtracting many times lets rounding errors build up. In C++ and Rust, prefer integers, or rebuild the total now and then. Integer totals of 200,000 values up to 10⁹ need 64 bits.
    """,
    code="""
    from itertools import combinations


    def best_block(a, k):
        total = sum(a[:k])
        best = total
        for i in range(k, len(a)):
            total += a[i] - a[i - k]
            best = max(best, total)
        return best


    def rises(t):
        return all(x < y for x, y in zip(t, t[1:]))


    a = [4, 1, 5, 2, 3]
    k = 3
    blocks = [a[i:i + k] for i in range(len(a) - k + 1)]
    print("best 3 in a row:", best_block(a, k))
    print("best 3 anywhere:", max(sum(c) for c in combinations(a, k)))
    print("rising subarrays:", sum(rises(b) for b in blocks))
    print("rising subsequences:", sum(rises(c) for c in combinations(a, k)))
    print("subsets that can rise:", sum(rises(sorted(c)) for c in combinations(a, k)))
    """,
    lines={
        5: "The first block has nothing to slide from, so it is added in full.",
        6: "The first block is a real candidate. Starting `best` at 0 would fail when every total is negative.",
        7: "i is the last position of the block. It starts at k because positions 0 to k − 1 are the first block.",
        8: "One value enters and one leaves. The value leaving is k places behind the one entering.",
        21: "`combinations` ignores the neighbour rule, so 4 + 5 + 3 = 12 is allowed here and beats every block.",
        23: "`combinations` keeps the original order. That makes each result a subsequence.",
        24: "Sorting first throws the order away. Now only the chosen values matter, which is what subset means.",
    },
    predict=("The block 1, 5, 2 has total 8. Which two numbers do you need to get the next total?",
             "The 3 that enters and the 1 that leaves. 8 + 3 − 1 = 10."),
    blanks=[(7, "range(k, len(a))", "Which position is the first one outside the first block?"),
            (8, "a[i] - a[i - k]", "What enters, and what leaves?")],
    mistake=("""
    from itertools import combinations


    def best_block(a, k):
        total = sum(a[:k])
        best = total
        for i in range(k, len(a)):
            total += a[i] - a[i - k + 1]
            best = max(best, total)
        return best


    def rises(t):
        return all(x < y for x, y in zip(t, t[1:]))


    a = [4, 1, 5, 2, 3]
    k = 3
    blocks = [a[i:i + k] for i in range(len(a) - k + 1)]
    print("best 3 in a row:", best_block(a, k))
    print("best 3 anywhere:", max(sum(c) for c in combinations(a, k)))
    print("rising subarrays:", sum(rises(b) for b in blocks))
    print("rising subsequences:", sum(rises(c) for c in combinations(a, k)))
    print("subsets that can rise:", sum(rises(sorted(c)) for c in combinations(a, k)))
    """, "It reports 11 for the best block. No block of three has total 11. The 4 never left the total and the 1 left too early.",
             "Subtract `a[i - k]`. The new block is i − k + 1 to i, so the value just before it is the one to remove."),
    checks=[
        ("The block ends at position 7 and k = 4. Which positions are inside?", ["3 to 7", "4 to 7", "4 to 8"], 1,
         "7 − 4 + 1 = 4. Four positions: 4, 5, 6, 7."),
        ("“Pick any 5 days with the highest total sales.” Is a sliding block the right tool?",
         ["Yes, k is fixed at 5", "Yes, but only after computing prefix sums", "No, the days need not be neighbours"], 2,
         "Nothing says the days are in a row. That is a subset question: sort and take the five largest."),
        ("Which of these is a subsequence of 4, 1, 5, 2, 3 but not a subarray?", ["4, 5, 3", "5, 2, 3", "3, 2, 1"], 0,
         "4, 5, 3 keeps the order but skips values. 5, 2, 3 is a block. 3, 2, 1 breaks the order."),
    ],
    exit="B04-E02", transfer="B04-E19",
    card=("A block of length k moves so that it ends at position i. What do you add and what do you remove?",
          "Add `a[i]` and remove `a[i - k]`. The block is now i − k + 1 to i."),
    prereqs=("B03-L05",),
    glossary={"subarray": "a block of neighbouring elements", "subsequence": "elements in their original order, with gaps allowed",
              "subset": "any choice of elements, order ignored"},
)

_WINDOW = """
    def window_hit(a, target):
        left = total = 0
        for right, x in enumerate(a):
            total += x
            while total > target and left <= right:
                total -= a[left]
                left += 1
            if total == target and left <= right:
                return left, right
        return None


    def fixed_hit(a, target, k):
        for i in range(len(a) - k + 1):
            if sum(a[i:i + k]) == target:
                return i, i + k - 1
        return None


    def every_hit(a, target):
        for i in range(len(a)):
            for j in range(i, len(a)):
                if sum(a[i:j + 1]) == target:
                    return i, j
        return None


    for a, target in [([1, 1, 5, 3], 7), ([1, 1, 5, 3], 8), ([3, -2, 1], 2)]:
        print(a, "target", target)
        print("  variable window:", window_hit(a, target))
        print("  fixed length 3: ", fixed_hit(a, target, 3))
        print("  every block:    ", every_hit(a, target))
"""

lesson(
    id="B04-L03", title="A block that stretches and shrinks", skill="variable-window", minutes=22,
    objective="Grow and shrink a block of neighbours to meet a condition on its sum, and state exactly why the method fails when values can be negative.",
    retrieve=("A block of fixed length k slides one step. How many values change?",
              "Two. One enters on the right and one leaves on the left."),
    first="""
    You squeeze an accordion along a row of prices: 1, 1, 5, 3. You want neighbours that cost exactly 8.

    Pull the right side out: 1, 2, 7, 10. That is too much, so push the left side in. Drop a 1 and you have 9. Drop the other 1 and you have 8. Found: 5 and 3.

    This is a **variable window**. The right side always moves forward. The left side moves only when the total is too big. The length is whatever the numbers make it. A target of 7 is met by three values here, and 8 by two, so no single fixed length would find both.

    The accordion trusts one thing: pulling adds cost and pushing removes cost. With a negative number in the row, pushing can make the total go **up**, and the picture breaks.
    """,
    build="""
    **Input:** a list of positive numbers and a positive target. **Output:** the positions of a block with exactly that total, or nothing.

    List 1, 1, 5, 3 with target 8:

    | right | after adding | shrink steps | block | total |
    |---|---|---|---|---|
    | 0 | 1 | – | 0..0 | 1 |
    | 1 | 2 | – | 0..1 | 2 |
    | 2 | 7 | – | 0..2 | 7 |
    | 3 | 10 | drop 1, drop 1 | 2..3 | 8, found |

    **Invariant:** every start before `left` is useless for the current `right` and for every later one.

    1. Start with an empty block and total 0.
    2. For each `right`, add its value.
    3. While the total is above the target, remove the leftmost value and advance `left`.
    4. If the total equals the target, report the block.

    Now run the same steps on 3, −2, 1 with target 2:

    | right | after adding | shrink steps | total |
    |---|---|---|---|
    | 0 | 3 | drop 3 | 0 |
    | 1 | −2 | – | −2 |
    | 2 | −1 | – | −1 |

    Nothing found. Yet 3 − 2 + 1 = 2. The whole list was the answer, and it was lost the moment 3 was dropped.
    """,
    reason="""
    **Correct for positive values:** suppose the block from `left` to `right` is above the target. Extending it to the right only adds more, so this start can never reach the target again. Dropping it is safe. With negative values, "only adds more" is false. A later −2 can bring the total back down. So the argument fails, and so does the program.

    **Terminates:** `right` moves n times and `left` moves at most n times. Never more than 2n steps, even though one loop sits inside another.

    **Cost:** O(n) time, O(1) extra space. Trying every block with a running total is O(n²).

    **Fixed or variable?** If the statement gives the length, the block is fixed. If it gives a condition such as "at most", "at least" or "exactly this total", the length has to adapt. For "at most" and "at least", zeros are fine too. Negative values are the real problem.

    **Alternative:** for signed values, count prefix sums in a dictionary. It costs O(n) memory and needs no shrinking at all. Lesson B05-L05 builds it.

    **Languages:** in Rust, `left` and `right` are `usize`. Writing `right - left + 1` for an empty block, where `left` is `right + 1`, underflows and panics in a debug build. Write `right + 1 - left`.
    """,
    code=_WINDOW,
    lines={
        4: "The right side always advances and its value always joins first. The block may be too big for a moment.",
        5: "`while`, not `if`: one new value can force several old ones out. `left <= right` stops at an empty block.",
        6: "Remove the value before moving `left`. In the other order you subtract the wrong element.",
        8: "The total can match only after shrinking. `left <= right` refuses to call an empty block an answer.",
        14: "The fixed version tests length 3 and nothing else. It finds 7 and misses 8.",
        22: "The slow version makes no assumption about signs. That is why it is the judge here.",
        28: "The last case is the counterexample. It has a match, and the window cannot see it.",
    },
    predict=("For 3, −2, 1 and target 2, what does the window do right after it reads the 3?",
             "3 is above 2, so it drops the 3 at once. The only matching block starts with that 3, so it is lost for good."),
    blanks=[(5, "while", "Could one large value force out more than one old value?"),
            (6, "total -= a[left]", "What leaves the block?"),
            (8, "total == target", "When is the block an answer?")],
    mistake=(_WINDOW.replace("while total > target", "if total > target"),
             "For target 8 it prints None, although 5 + 3 = 8. After reading 3 the total is 10. One removal leaves 9 and the loop moves on.",
             "Shrink with `while`. Keep removing until the total is no longer above the target."),
    checks=[
        ("Two nested loops, yet the cost is O(n). Why?",
         ["The inner loop usually runs once", "`left` never moves back, so all its moves together are at most n", "Python runs `while` quickly"], 1,
         "Count the moves of `left` over the whole run, not per turn. It goes from 0 to n at most once."),
        ("Which change to the input breaks the shrinking rule?", ["Repeated values", "A very large target", "One negative value"], 2,
         "The rule needs every extension to keep the total from falling. A negative value breaks that promise."),
        ("“Find the smallest number of days in a row with total at least 50.” All values are positive. Fixed or variable?",
         ["Variable, the length is the unknown", "Fixed, because 50 is given", "Neither, it needs sorting"], 0,
         "The 50 is a condition on the total, not on the length."),
    ],
    exit="B04-E03", transfer="B04-E19",
    card=("Why does a shrinking window fail on [3, −2, 1] with target 2?",
          "It drops the 3 as soon as the total exceeds 2. A later −2 would have brought the total back down, so the start was not useless."),
    prereqs=("B04-L02",),
    glossary={"variable window": "a block of neighbours whose length changes to satisfy a condition"},
)

lesson(
    id="B04-L04", title="Merge bookings that overlap", skill="intervals", minutes=18,
    objective="Turn an unordered list of time ranges into separate blocks, decide what touching ends mean, and compute the covered time without counting anything twice.",
    retrieve=("How do you sort a list of (start, end) pairs by start in Python?",
              "`sorted(pairs)`. Tuples compare by their first element, then by the second when the first ones are equal."),
    first="""
    A room has five bookings, written down in the order people called: 13–17, 9–11, 18–19, 10–12, 14–15. For how many hours is the room in use?

    Adding the lengths gives 4 + 2 + 1 + 2 + 1 = 10. That is too much, because 10–11 was counted twice and 14–15 sits entirely inside 13–17.

    Draw them on a timeline as strips of tape. Overlapping strips become one longer strip. You end up with 9–12, 13–17 and 18–19, which is 3 + 4 + 1 = 8 hours.

    An **interval** is a range with a start and an end. Here 9–11 means from 9 up to, but not including, 11. So 9–11 and 11–12 touch without sharing any time. Tape has no opinion about that shared edge. Your program must have one.
    """,
    build="""
    **Input:** intervals [start, end) with start < end, in any order. **Output:** the separate blocks and their total length.

    Sorted by start: 9–11, 10–12, 13–17, 14–15, 18–19.

    | Next | Current block | start ≤ current end? | Block after |
    |---|---|---|---|
    | 9–11 | none | – | 9–11 |
    | 10–12 | 9–11 | yes | 9–12 |
    | 13–17 | 9–12 | no, close it | 13–17 |
    | 14–15 | 13–17 | yes | 13–17 |
    | 18–19 | 13–17 | no, close it | 18–19 |

    Look at 14–15. Its end is smaller than the block's end, so the block must not shrink.

    **Invariant:** the finished blocks and the current block cover exactly the intervals seen so far, and only the current block can still grow.

    1. Sort by start.
    2. If the next start is at most the current end, set the current end to the larger of the two ends.
    3. Otherwise start a new block.
    4. Add up the block lengths.
    """,
    reason="""
    **Correct:** starts arrive in increasing order. If the next start is beyond the current end, every later start is beyond it too. So nothing can ever touch the current block again, and closing it is safe. If the start is within the block, there is no uncovered moment between them, so one block describes both.

    **Terminates:** one pass over the sorted list.

    **Cost:** O(n log n) for sorting and O(n) for the pass. The output may hold n blocks.

    **Edge cases:** no intervals gives no blocks and total 0. One interval inside another is the case people forget. Taking the *newest* end instead of the *larger* end would cut 13–17 down to 13–15.

    **Touching ends:** with half-open ranges, merging 9–11 and 11–12 does not change the covered time. It does change the number of blocks. With closed day ranges, day 3–5 and day 6–8 leave no free day between them, so the test becomes `start <= end + 1`. Read the statement and decide.

    **Alternative:** if times are small whole numbers, mark each hour in an array or use a difference array. That is simple, but its cost grows with the length of the timeline instead of the number of bookings.

    **Languages:** Python tuples, C++ `std::pair` and Rust tuples all compare by the first field and then by the second, so a plain sort works in all three.
    """,
    code="""
    def merge(intervals):
        blocks = []
        for start, end in sorted(intervals):
            if blocks and start <= blocks[-1][1]:
                blocks[-1][1] = max(blocks[-1][1], end)
            else:
                blocks.append([start, end])
        return blocks


    bookings = [(13, 17), (9, 11), (18, 19), (10, 12), (14, 15)]
    blocks = merge(bookings)
    print("blocks:", blocks)
    print("hours in use:", sum(end - start for start, end in blocks))
    print("lengths added blindly:", sum(end - start for start, end in bookings))
    print("nothing booked:", merge([]))
    """,
    lines={
        3: "Sorting by start is what allows a block to be closed for good. Without it, a later booking could join two finished blocks.",
        4: "`blocks and` protects the first turn, when there is no last block. `<=` joins ranges that only touch.",
        5: "Keep the larger end. A booking inside the block must not pull the end back.",
        7: "A list, not a tuple, because its end may still change.",
        14: "Blocks do not overlap, so adding their lengths counts every hour once.",
        16: "The empty case must work without a special branch. Here the loop body never runs.",
    },
    predict=("After 13–17 becomes the current block, 14–15 arrives. What is the block afterwards?",
             "Still 13–17. The new end, 15, is smaller than 17, and the block keeps the larger one."),
    blanks=[(3, "sorted(intervals)", "Which order lets you close a block and never look back?"),
            (4, "start <= blocks[-1][1]", "When does the next booking belong to the last block?"),
            (5, "max(blocks[-1][1], end)", "Which end should survive?")],
    mistake=("""
    def merge(intervals):
        blocks = []
        for start, end in intervals:
            if blocks and start <= blocks[-1][1]:
                blocks[-1][1] = max(blocks[-1][1], end)
            else:
                blocks.append([start, end])
        return blocks


    bookings = [(13, 17), (9, 11), (18, 19), (10, 12), (14, 15)]
    blocks = merge(bookings)
    print("blocks:", blocks)
    print("hours in use:", sum(end - start for start, end in blocks))
    print("lengths added blindly:", sum(end - start for start, end in bookings))
    print("nothing booked:", merge([]))
    """, "It prints 13–17 and 18–19 and only 5 hours. The bookings at 9 and 10 start before 17, so the test called them overlaps and they vanished into the 13–17 block.",
             "Sort first. `start <= current end` means “overlaps” only when no earlier start can still arrive."),
    checks=[
        ("Sorted by start, the current block ends at 12 and the next booking starts at 13. Can a later booking still touch the current block?",
         ["Yes, if it is long enough", "No, later starts are at least 13", "Only if it ends before 12"], 1,
         "Starts never decrease after sorting, so every remaining booking begins at 13 or later."),
        ("Shifts are given as whole days, both ends included. Days 3–5 and 6–8 are staffed. Is any day between them free?",
         ["Yes, there is a gap at 5.5", "It depends on the sorting", "No, so they form one staffed stretch"], 2,
         "With whole closed days there is no day between 5 and 6. The join test is `start <= end + 1`."),
    ],
    exit="B04-E04", transfer="B04-E20",
    card=("Merging intervals sorted by start: the next one overlaps the current block. What is the block's new end, and why not the newest end?",
          "The larger of the two ends. The new interval may lie completely inside the block."),
    prereqs=("B02-L04",),
    glossary={"half-open interval": "a range [start, end) that includes its start and excludes its end"},
)

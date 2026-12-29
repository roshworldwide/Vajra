"""Band B02 (800-999), lessons L01-L08."""
from authoring import lesson

lesson(
    id="B02-L01", title="Follow the rules one event at a time", skill="simulation", minutes=15,
    objective="Turn a list of written rules into a loop that keeps the exact state after every event, and estimate its steps before looking for anything cleverer.",
    retrieve=("Your loop prints a wrong final answer. What is the fastest way to find the cause?",
              "Print the state after each step and find the first step where it is wrong. Everything after that is a consequence."),
    first="""
    Think of a phone battery at 50 percent. You charge it by 30, then it reads 80. You start a game that needs 90, and the phone refuses, so it still reads 80. You charge by 40, and it reads 100, not 120.

    The number on the screen is the **state**: everything you must remember to handle the next event. Here one number is enough. To **simulate** means to change the state exactly as the rules say, one event after another.

    You cannot add up all the events at the end. The refusal and the 100 limit depend on what the battery held *at that moment*. The picture stops working in one place: a real battery drains between events, while our program changes only when an event tells it to.
    """,
    build="""
    **Input:** the starting level, then a line of whole numbers. A positive number charges. A negative number is a request to use that much. **Output:** the final level and how many requests were refused.

    | Event | Level before | Rule that applies | Level after | Refused |
    |---|---|---|---|---|
    | 30 | 50 | charge | 80 | 0 |
    | −90 | 80 | not enough, refuse | 80 | 1 |
    | 40 | 80 | charge, stop at 100 | 100 | 1 |
    | −85 | 100 | use | 15 | 1 |
    | −5 | 15 | use | 10 | 1 |

    **Invariant:** after each event, `level` is what the screen shows and it lies from 0 to 100.

    1. Read the starting level and the events.
    2. For each event, decide which rule applies by looking at the level *before* the event.
    3. Apply that one rule. Update the counters that belong to it.
    4. Print the final state.

    Step 2 comes before step 3 for a reason. If you subtract first and check afterwards, you have already destroyed the value the rule asks about.
    """,
    reason="""
    **Correct:** the first state is given. If the state before an event is right and we apply the one matching rule, the state after it is right. Repeat that argument for each event and the last state is right too.

    **Is the direct way enough?** Count before you optimise. There is one turn per event and a few operations per turn. For 100,000 events that is about 100,000 turns. CPython manages well over ten million simple turns per second, so this ends in a blink. Nothing cleverer is needed, and a shortcut formula would only add places to be wrong.

    **When it is not enough:** if the input says “repeat this 10^15 times”, one turn per event is hopeless. Then you look for a repeating state.

    **Edge cases:** no events at all, a charge that lands exactly on 100, a request that uses exactly everything. The last one is allowed, because 0 is a legal level.

    **Space:** O(1) beyond the input. **Languages:** the logic is the same in Python, C++ and Rust. In C++ and Rust you also choose a type for the state. Here the level never leaves 0…100, but `level + amount` must also fit before you cap it.
    """,
    code=r"""
    level = int(input())
    refused = 0
    for word in input().split():
        amount = int(word)
        if amount >= 0:
            level = min(100, level + amount)
        elif level + amount < 0:
            refused += 1
        else:
            level += amount
        print("event", amount, "-> level", level)
    print("final", level, "refused", refused)
    """,
    stdin="50\n30 -90 40 -85 -5\n",
    lines={
        2: "A counter for refusals. It is part of the state even though the battery does not show it.",
        6: "The limit is applied at once. If you cap only at the end, a later request is judged against a level the phone never had.",
        7: "The question is asked before anything changes. `amount` is negative, so this checks whether the level would drop below zero.",
        8: "A refused request changes only the counter. The level must stay as it was.",
        11: "The trace. When an answer is wrong, compare these lines with your hand table and stop at the first difference.",
    },
    predict=("The level is 80 and a request for 90 arrives. What is the level afterwards: −10, 0 or 80?",
             "80. The request is refused as a whole. Nothing is used, and the refusal counter goes up by one."),
    blanks=[(6, "min(100, level + amount)", "Charge, but never show more than 100."),
            (7, "level + amount < 0", "Would this request take more than there is?")],
    mistake=(r"""
    level = int(input())
    refused = 0
    for word in input().split():
        amount = int(word)
        if level + amount < 0:
            refused += 1
        else:
            level += amount
        print("event", amount, "-> level", level)
    level = min(100, level)
    print("final", level, "refused", refused)
    """, "The third event shows level 120, which no phone can show. The final answer is 30 instead of 10.",
             "Apply the limit inside the loop, at the moment the charge happens."),
    checks=[
        ("The level is 95. The events are +10, then −98. What is the final level?", ["0", "2", "7", "100"], 1,
         "The charge stops at 100. Then 98 is used and 2 is left. Without the cap you would get 7."),
        ("A task has 200,000 events and each takes a few operations. What should you do first?",
         ["Search for a formula", "Write the direct loop", "Sort the events"], 1,
         "200,000 turns is small. Sorting would also destroy the order, and the order is the whole point."),
        ("Why is the check placed before the subtraction?",
         ["It is faster", "The rule is about the level before the event", "Python requires it"], 1,
         "After subtracting, the old level is gone and you would have to undo the change."),
    ],
    exit="B02-E01", transfer="B02-E19",
    card=("In a simulation, when do you test a rule: before or after changing the state?",
          "Before. Rules speak about the state at the moment the event arrives. Then apply exactly one rule."),
    prereqs=["B01-L05", "B01-L08"],
    glossary={"state": "everything the program must remember to handle the next event",
              "simulate": "carry out the rules step by step, exactly as written"},
)

lesson(
    id="B02-L02", title="Count with one box per value", skill="counting", minutes=14,
    objective="Tally many small values in one pass with a list of counters, including the values that never appear.",
    retrieve=("A list has 5 elements. Which positions are legal, and what happens at position 5?",
              "Positions 0 to 4. Reading or writing position 5 raises an IndexError in Python."),
    first="""
    Five lunch dishes are numbered 1 to 5. Six people call out a number: 2, 5, 2, 1, 2, 5. You could walk around the room five times, asking “who wants dish 1?”, then “dish 2?”, and so on. Or you could draw five boxes on paper and put one mark in the right box each time somebody speaks. One walk, and you are done.

    The row of boxes is a **tally**. In code it is a list of zeros, and the value itself is the position of the box. No searching is needed.

    Dishes 3 and 4 have empty boxes. That is information: the box exists even when nobody called the number. The picture stops working when the numbers are huge. You would not draw a billion boxes for six people.
    """,
    build="""
    **Input:** the number of options k, then the votes, each from 1 to k. **Output:** the count for every option, and how many options got no votes.

    Votes 2, 5, 2, 1 change the boxes like this:

    | Vote | box 1 | box 2 | box 3 | box 4 | box 5 |
    |---|---|---|---|---|---|
    | start | 0 | 0 | 0 | 0 | 0 |
    | 2 | 0 | 1 | 0 | 0 | 0 |
    | 5 | 0 | 1 | 0 | 0 | 1 |
    | 2 | 0 | 2 | 0 | 0 | 1 |
    | 1 | 1 | 2 | 0 | 0 | 1 |

    **Invariant:** after reading some votes, `count[v]` is the number of those votes equal to v, for every v.

    1. Make a list of k + 1 zeros. Position 0 stays unused, so option v lives at position v.
    2. For each vote v, add one to `count[v]`.
    3. Walk over the options 1 to k, not over the votes, and report each box.

    Step 3 decides whether you see the empty boxes. Walking over the votes can never show an option that nobody chose.
    """,
    reason="""
    **Correct:** every vote adds one to exactly one box, and the box is chosen by the value. So each box ends with the number of times its value occurred.

    **Direct alternative:** ask `votes.count(option)` for each option. That reads all n votes k times, so n·k steps. With 6 votes and 5 options it is 30 steps, and nobody would notice. With 100,000 votes and 100,000 options it is 10^10 steps, which takes minutes or worse. The tally needs n + k steps: 200,000.

    **Space:** k + 1 counters. That is the price. If values reach 10^9, a list of that size is out of the question. A map from value to count comes later, in the next band.

    **Edge cases:** no votes at all, every vote the same, the highest option k.

    **Languages:** a wrong position is the usual bug. Python raises IndexError. Rust stops with a panic. C++ `count[v]` on a vector does no check at all: it may silently write into other memory. Python has one more trap. Position −1 is legal and means the last element, so a value one too small can count in the wrong box without any error.
    """,
    code=r"""
    k = int(input())
    votes = list(map(int, input().split()))
    count = [0] * (k + 1)
    for v in votes:
        count[v] += 1
    unloved = 0
    for option in range(1, k + 1):
        print("option", option, "->", count[option])
        if count[option] == 0:
            unloved += 1
    print("options without votes:", unloved)
    """,
    stdin="5\n2 5 2 1 2 5\n",
    lines={
        3: "One extra box, so that option k has position k. With `[0] * k` the vote 5 would raise an IndexError.",
        5: "The value is the address. No search and no `if` chain.",
        7: "We visit every option, chosen or not. This is what makes empty boxes visible.",
        9: "Zero is a real answer here, not a missing one.",
    },
    predict=("Six people vote among five dishes. How many times does the line `count[v] += 1` run?",
             "6 times, once per vote. The number of dishes does not matter for that line."),
    blanks=[(3, "[0] * (k + 1)", "One box per option, and option k needs position k."),
            (5, "count[v] += 1", "Mark the box that belongs to this vote."),
            (7, "range(1, k + 1)", "Which numbers must be reported?")],
    mistake=(r"""
    k = int(input())
    votes = list(map(int, input().split()))
    count = [0] * (k + 1)
    for v in votes:
        count[v] += 1
    unloved = 0
    for option in sorted(set(votes)):
        print("option", option, "->", count[option])
        if count[option] == 0:
            unloved += 1
    print("options without votes:", unloved)
    """, "Options 3 and 4 are missing from the report and the last line says 0. The loop only visits options somebody chose.",
             "Loop over all options with `range(1, k + 1)`."),
    checks=[
        ("There are 1,000 votes among 10 options. About how many steps does the tally take?", ["about 1,010", "10,000", "1,000,000"], 0,
         "One step per vote and one per option. The approach that recounts for each option takes 10,000."),
        ("When is a plain list of counters a bad idea?",
         ["When many values repeat", "When values can be as large as 10^9", "When some values never appear"], 1,
         "The list needs one box per possible value. Repeats and missing values are no problem."),
        ("A vote of 0 slips in and nobody checks for it. What does the Python program do?",
         ["It crashes", "It adds to the unused box 0 and nobody notices", "It counts it as option 5"], 1,
         "Position 0 exists, so nothing fails. Bad input that stays silent is the dangerous kind."),
    ],
    exit="B02-E02", transfer="B02-E20",
    card=("You count values from 1 to k with a list. How long is the list, and over what do you loop when reporting?",
          "k + 1 boxes, so value k has a position. Loop over all values 1…k, so that zeros show up."),
    prereqs=["B01-L05", "B01-L06"],
    glossary={"tally": "a list with one counter per possible value"},
)

lesson(
    id="B02-L03", title="Which one is smallest, and who wins a tie", skill="argmin-ties", minutes=14,
    objective="Find the position of the best item in one pass and control on purpose which item wins when several are equal.",
    retrieve=("You look for the smallest number in a list. What is a safe starting value?",
              "The first element. It is a real candidate, so no guess about the range of values is needed."),
    first="""
    Five shops sell the same kettle for 30, 25, 40, 25 and 31. “What is the lowest price?” has one answer: 25. “Which shop is cheapest?” has two honest answers: shop 2 and shop 4.

    A program cannot say “either”. It will pick one, and the comparison sign you typed decides which. If you did not think about it, the choice was still made.

    The position of the smallest item has a name: the **argmin**. A rule for choosing between equals is a **tie-break**. Shops have streets and opening hours that could settle a tie. Your program knows only the numbers and the order in which they arrived, so the rule must be built from those.
    """,
    build="""
    **Input:** prices in shop order. **Output:** the lowest price, the first shop that has it and the last shop that has it.

    We keep two positions and move through the list once.

    | i | price | compare with 25 or 30 | first | last |
    |---|---|---|---|---|
    | 0 | 30 | start | 0 | 0 |
    | 1 | 25 | lower | 1 | 1 |
    | 2 | 40 | higher | 1 | 1 |
    | 3 | 25 | equal | 1 | 3 |
    | 4 | 31 | higher | 1 | 3 |

    **Invariant:** after position i, `first` is the earliest and `last` the latest position of the smallest price among positions 0…i.

    1. Start both at position 0.
    2. For each later position, compare its price with the price at the remembered position.
    3. For `first`, move only when the new price is **strictly lower**.
    4. For `last`, move when it is **lower or equal**.

    We remember a position, not just a value. From the position you can always get the price. From the price you cannot get the position without searching again.
    """,
    reason="""
    **Correct:** when an equal price arrives, `<` is false, so the earlier shop keeps its place. With `<=` the newcomer takes over. A lower price replaces both. So the invariant survives every step.

    **Cost:** n − 1 comparisons and two variables. The direct alternative is `min(prices)` followed by `prices.index(...)`. That is two passes, still O(n), and perfectly fine. Use the loop when the tie rule is unusual or the score is computed on the fly.

    **More than one rule:** for “lowest price, then shortest walk, then smallest number”, compare the tuples `(price, walk, number)`. Python compares tuples from left to right and looks at the next part only when the earlier parts are equal. Checking the parts with separate `if` statements often goes wrong, because a shorter walk must not beat a lower price.

    **Languages disagree about ties.** Python `min` and `max` return the first of the equal items. C++ `std::min_element` and `std::max_element` also return the first. Rust `min_by_key` returns the first, but `max_by_key` returns the **last**. Translating a program line by line can therefore change its answer. Write the tie rule into the key and the languages agree.

    **Edge cases:** one item, all items equal, the best item at either end.
    """,
    code=r"""
    prices = list(map(int, input().split()))
    first = 0
    last = 0
    for i in range(1, len(prices)):
        if prices[i] < prices[first]:
            first = i
        if prices[i] <= prices[last]:
            last = i
    print("lowest price:", prices[first])
    print("first shop with it:", first + 1)
    print("last shop with it:", last + 1)
    """,
    stdin="30 25 40 25 31\n",
    lines={
        2: "Position 0 is a real candidate. The loop can therefore start at 1.",
        5: "Strictly lower. An equal price later in the list does not move `first`.",
        7: "Lower or equal. The same loop with one more character gives the last position.",
        10: "People count shops from 1 and lists count from 0. Convert once, at the output.",
    },
    predict=("All five prices are 25. What are `first` and `last` at the end, as positions from 0?",
             "`first` stays 0, because nothing is strictly lower. `last` moves every time and ends at 4."),
    blanks=[(5, "prices[i] < prices[first]", "Move only for a better price, not for an equal one."),
            (7, "prices[i] <= prices[last]", "Equal prices should move this one.")],
    mistake=(r"""
    prices = list(map(int, input().split()))
    first = 0
    last = 0
    for i in range(1, len(prices)):
        if prices[i] < prices[i - 1]:
            first = i
        if prices[i] <= prices[last]:
            last = i
    print("lowest price:", prices[first])
    print("first shop with it:", first + 1)
    print("last shop with it:", last + 1)
    """, "It reports shop 4 as the first shop with the lowest price. Shop 4 is cheaper than its neighbour, shop 3, but not cheaper than shop 2.",
             "Compare with the best so far, `prices[first]`, not with the previous element."),
    checks=[
        ("Times are 9, 7, 7, 8. You use `<=` when looking for the smallest. Which position (from 0) do you get?", ["1", "2", "3"], 1,
         "Position 1 becomes best, then the equal 7 at position 2 replaces it."),
        ("Lowest price first, then shortest walk. Offers: (price 5, walk 9) and (price 6, walk 1). Who wins?",
         ["price 5, walk 9", "price 6, walk 1", "it is a tie"], 0,
         "The walk matters only when prices are equal. Here they differ, so the comparison is already decided."),
        ("You port `max(items, key=score)` from Python to Rust's `max_by_key`. What may change?",
         ["Nothing", "Which item is chosen when scores tie", "The best score itself"], 1,
         "Python keeps the first maximum, Rust's `max_by_key` returns the last one. The best score is the same."),
    ],
    exit="B02-E03", transfer="B02-E21",
    card=("Searching for the smallest item: which comparison keeps the *first* of several equal items?",
          "Strict `<` against the best so far. `<=` lets later equals take over and gives the last one."),
    prereqs=["B01-L05"],
    glossary={"argmin": "the position of the smallest item", "tie-break": "the rule that chooses between equal items"},
)

lesson(
    id="B02-L04", title="Sort by several rules at once", skill="sort-keys", minutes=16,
    objective="Build a sort key that expresses several ranking rules in order, including a falling rule and a clear tie-break.",
    retrieve=("How does Python compare the tuples (3, 9) and (3, 4)?",
              "The first parts are equal, so it looks at the second parts. 4 < 9, so (3, 4) is smaller."),
    first="""
    Four quiz players finish. Ana has 9 points in 50 seconds. Bo has 10 points in 70 seconds. Cy has 9 points in 40 seconds. Di has 10 points in 70 seconds. The rules say: more points first, then fewer seconds, then whoever signed up first.

    Imagine writing one card per player with the facts in the order the rules mention them: points, seconds, sign-up number. To compare two players you read the cards from left to right and stop at the first difference. That card is a **sort key**.

    Bo and Di agree on points and on seconds, so the sign-up number decides. One snag remains. Cards normally sort from small to large, but points should fall. The comparison with cards stops there: we need a small trick with a minus sign.
    """,
    build="""
    **Input:** the number of players, then a line `name points seconds` for each. **Output:** the ranking.

    Make every rule point the same way, small first. For “more points first” store the **negative** points: −10 is smaller than −9.

    | Player | Key |
    |---|---|
    | Ana | (−9, 50, 0) |
    | Bo | (−10, 70, 1) |
    | Cy | (−9, 40, 2) |
    | Di | (−10, 70, 3) |

    Sorted from small to large: Bo, Di, Cy, Ana.

    **Invariant of the key:** player x must come before player y exactly when key(x) < key(y). If two different players can have equal keys, a rule is missing.

    1. Convert numbers from text. Text sorts as `"10" < "9"`.
    2. Build one tuple per player, with parts in the order of the rules.
    3. Negate the parts that should fall.
    4. End with something unique, such as the sign-up number.
    5. Sort once and print.
    """,
    reason="""
    **Correct:** tuples are compared part by part, so the first differing rule decides. That is what the written rules say. The last part is unique, so the order is complete and there is only one right answer.

    **Cost:** O(n log n) comparisons. For 100,000 players that is about 1.7 million comparisons, well under a second. The direct alternative is to search for the best remaining player again and again, which takes about n²/2 steps. For 100 players that is 5,000 steps and harmless. For 100,000 it is five billion.

    **Sorting twice** also works, if you sort by the *least* important rule first. It relies on a **stable** sort, one that keeps equal items in their old order. Doing it in the natural order is a classic bug.

    **Languages:** Python's sort is stable. Rust's `sort` is stable, and `sort_unstable` is not. C++ `std::sort` is **not** stable, so use `std::stable_sort` or put the index in the key. A C++ comparator must answer “strictly before”. Writing `<=` breaks the contract of `std::sort` and can crash.

    **A limit of the minus sign:** it works for numbers only. Text that should fall needs a second stable sort or a custom comparison. In C++ and Rust, negating the smallest value of a type overflows. Rust offers `std::cmp::Reverse` for this.
    """,
    code=r"""
    players = []
    for number in range(int(input())):
        name, points, seconds = input().split()
        key = (-int(points), int(seconds), number)
        players.append((key, name))
    players.sort()
    for place, (key, name) in enumerate(players, 1):
        print(place, name, "points", -key[0], "seconds", key[1])
    """,
    stdin="4\nAna 9 50\nBo 10 70\nCy 9 40\nDi 10 70\n",
    lines={
        2: "`number` is the sign-up order. It costs nothing to keep and makes every key unique.",
        4: "The rules in order. The minus turns “more is better” into “smaller comes first”. `int` matters: as text, 10 sorts before 9.",
        6: "One sort handles all three rules, because the tuple already contains them.",
        8: "Undo the minus before showing the points to a person.",
    },
    predict=("With plain text points, which comes first when sorting from small to large: \"9\" or \"10\"?",
             "\"10\". Text is compared letter by letter, and \"1\" comes before \"9\"."),
    blanks=[(4, "-int(points)", "More points should come first in a small-to-large sort."),
            (4, "number", "What settles a complete tie?")],
    mistake=(r"""
    players = []
    for number in range(int(input())):
        name, points, seconds = input().split()
        key = (int(points), int(seconds), number)
        players.append((key, name))
    players.sort(reverse=True)
    for place, (key, name) in enumerate(players, 1):
        print(place, name, "points", key[0], "seconds", key[1])
    """, "Points are right, but Ana with 50 seconds is ranked above Cy with 40, and Di above Bo. `reverse=True` flipped all three rules.",
             "Flip only the rule that should fall: negate the points and sort normally."),
    checks=[
        ("Rules: oldest first, then name from A to Z. Which key fits a normal small-to-large sort?",
         ["(age, name)", "(-age, name)", "(name, -age)"], 1,
         "Oldest first means age falls, so negate it. Names keep their normal direction and come second."),
        ("You sort by points, and then sort the result again by seconds. Which rule dominates?",
         ["Points", "Seconds", "Both equally"], 1,
         "The last sort decides, and the earlier one survives only among equal seconds. Sort by the least important rule first."),
        ("Which of these may shuffle players with equal keys?", ["Python sorted", "Rust sort", "C++ std::sort"], 2,
         "`std::sort` makes no promise about equal items. The other two are stable."),
    ],
    exit="B02-E04", transfer="B02-E20",
    card=("Rank by points falling, then by time rising, then by arrival. What is the key?",
          "`(-points, time, arrival)` with numbers converted from text. `reverse=True` would flip all three."),
    prereqs=["B02-L03"],
    glossary={"sort key": "the value a sort compares instead of the item itself", "stable": "equal items keep their earlier order"},
)

lesson(
    id="B02-L05", title="Odd or even can rule out an answer", skill="parity", minutes=15,
    objective="Use what stays odd or even during every move to rule out impossible goals, without claiming that the right parity makes a goal possible.",
    retrieve=("What is the remainder of 7 divided by 2, and of 8 divided by 2?",
              "1 and 0. Odd numbers leave 1, even numbers leave 0."),
    first="""
    Take the numbers 4, 7 and 2. In front of each one you write a plus or a minus. With all pluses you get 13. Turn the 2 into −2 and you get 9. The total dropped by 4, twice the number you flipped.

    Every flip changes the total by twice something, so by an even amount. You start at 13, which is odd. Even steps from an odd number land on odd numbers forever. You can never make 6, however long you try.

    Whether a number is odd or even is its **parity**. It works like a light that no legal move can switch. The comparison ends there: the light tells you what is impossible, never what is possible. The total 3 is odd as well, and you still cannot make it.
    """,
    build="""
    **Input:** some whole numbers and a goal. **Output:** every total that signs can produce, and a verdict on the goal.

    All eight sign choices for 4, 7, 2:

    | Signs | Total | Parity |
    |---|---|---|
    | + + + | 13 | odd |
    | + + − | 9 | odd |
    | + − + | −1 | odd |
    | + − − | −5 | odd |
    | − + + | 5 | odd |
    | − + − | 1 | odd |
    | − − + | −9 | odd |
    | − − − | −13 | odd |

    **Invariant:** total − (sum of all numbers) is even, for every choice of signs.

    1. Name one legal move. Here: flip one sign.
    2. Ask how the quantity changes in that move. Here: by 2 · value, always even.
    3. Conclude that the parity equals the parity at the start.
    4. If the goal has the other parity, stop: impossible.
    5. If the parity agrees, you still need a separate argument or a search.
    """,
    reason="""
    **Correct:** one flip changes the total by ±2v, an even number. Any choice of signs is reached from “all plus” by flips. So every total has the parity of the plain sum. A goal with the other parity is ruled out with one subtraction and one remainder.

    **What it does not prove.** Goal 3 has the right parity, yet the table does not contain it. Parity is a one-way test: a mismatch proves “no”, agreement proves nothing. A complete answer needs a second fact, such as “the distance is small enough”, plus a way to reach the goal.

    **Cost:** the parity test needs n additions. Listing all sign choices takes 2ⁿ totals: 8 for three numbers, about a million for twenty, a billion for thirty. For a handful of numbers the direct listing is fine and even useful for testing the short argument.

    **Languages:** in Python `-5 % 2` is 1. In C++ and Rust it is **−1**. So `x % 2 == 1` misses negative odd numbers there. Write `x % 2 != 0` and it works in all three. Rust also has `rem_euclid`, which never gives a negative result.

    **Edge case:** zero is even.
    """,
    code=r"""
    values = list(map(int, input().split()))
    goal = int(input())
    totals = [0]
    for v in values:
        totals = [t + v for t in totals] + [t - v for t in totals]
    print("totals:", *sorted(totals))
    print("remainders:", *[t % 2 for t in sorted(totals)])
    if (sum(values) - goal) % 2 != 0:
        print(goal, "is ruled out by parity")
    elif goal in totals:
        print(goal, "is reachable")
    else:
        print(goal, "has the right parity but is not reachable")
    """,
    stdin="4 7 2\n3\n",
    lines={
        5: "Each number doubles the list: once added, once subtracted. This is the slow, honest check, and it is fine for a few numbers.",
        7: "All remainders agree. Seeing it is not a proof, but it tells you what to prove.",
        8: "The difference must be even. Written with `!= 0`, the test also survives negative numbers in C++ and Rust.",
        13: "The third case. Leaving it out turns a one-way test into a false promise.",
    },
    predict=("With the numbers 4, 7, 2, is the total 6 reachable?",
             "No. The plain sum is 13, odd. Every total is odd, and 6 is even."),
    blanks=[(5, "[t - v for t in totals]", "The other half: this number with a minus."),
            (8, "(sum(values) - goal) % 2 != 0", "When do the two parities differ?")],
    mistake=(r"""
    values = list(map(int, input().split()))
    goal = int(input())
    totals = [0]
    for v in values:
        totals = [t + v for t in totals] + [t - v for t in totals]
    print("totals:", *sorted(totals))
    print("remainders:", *[t % 2 for t in sorted(totals)])
    if (sum(values) - goal) % 2 != 0:
        print(goal, "is ruled out by parity")
    else:
        print(goal, "is reachable")
    """, "It says 3 is reachable, while the list of totals two lines above does not contain 3.",
             "Treat equal parity as “not ruled out”. Then check reachability with a second argument."),
    checks=[
        ("The numbers are 10 and 3. Which goal does parity rule out?", ["7", "8", "13"], 1,
         "The sum 13 is odd, so every total is odd. 8 is even."),
        ("The parity of the goal matches. What do you know?", ["The goal is reachable", "The goal is not ruled out by this test", "The goal is unreachable"], 1,
         "A mismatch proves impossibility. A match proves nothing on its own."),
        ("In C++, `x` is −5. What is `x % 2 == 1`?", ["true", "false", "a compile error"], 1,
         "`-5 % 2` is −1 in C++ and Rust, so the comparison fails although −5 is odd. Use `!= 0`."),
    ],
    exit="B02-E05", transfer="B02-E20",
    card=("Every move changes a number by an even amount. What can you conclude about a goal of the other parity, and about one of the same parity?",
          "Other parity: impossible. Same parity: not ruled out, but you still need a construction or a search."),
    prereqs=["B01-L02", "B01-L03"],
    glossary={"parity": "whether a whole number is odd or even"},
)

lesson(
    id="B02-L06", title="Build an answer you can check", skill="constructive-basic", minutes=16,
    objective="Construct one valid answer from a simple starting arrangement, prove it meets every condition and recognise when no answer exists.",
    retrieve=("What is 1 + 2 + 3 + 4 + 5, and what is the formula for the sum up to n?",
              "15. The formula is n(n + 1)/2, here 5 · 6 / 2."),
    first="""
    You must pay 13 coins into 4 boxes. Every box gets at least one coin, and no two boxes may hold the same amount. There are many ways. Nobody asks you to list them. One correct way is enough.

    Start with the smallest legal arrangement: 1, 2, 3, 4. That uses 10 coins and all amounts differ. Three coins are left over. Put them into the largest box: 1, 2, 3, 7. The amounts still differ, because the biggest one only moved further away from the others.

    A task like this is **constructive**: you build an answer and show that it obeys the rules. With real boxes you could shuffle coins until it looks right. A program needs a recipe that works for every input, so the recipe itself needs a reason.
    """,
    build="""
    **Input:** n and s. **Output:** n different positive whole numbers with sum s, or a message that it is impossible.

    First find the limit. The smallest n different positive numbers are 1, 2, …, n, with sum n(n + 1)/2. If s is smaller than that, nothing works.

    | n | s | Smallest sum | Left over | Answer |
    |---|---|---|---|---|
    | 4 | 9 | 10 | – | impossible |
    | 4 | 10 | 10 | 0 | 1 2 3 4 |
    | 4 | 13 | 10 | 3 | 1 2 3 7 |
    | 1 | 5 | 1 | 4 | 5 |

    **Invariant:** the row is strictly rising. A strictly rising row has no repeats.

    1. Compute the smallest possible sum.
    2. If s is below it, print that it is impossible.
    3. Otherwise build 1, 2, …, n.
    4. Add everything that is left over to the **last** number.
    5. Check the result against the original rules, not against your recipe.
    """,
    reason="""
    A constructive answer needs two separate arguments.

    **What we build is valid:** 1, 2, …, n is strictly rising. Making the last number bigger keeps it that way. The sum is n(n + 1)/2 plus the leftover, which is exactly s.

    **When we say “impossible”, it really is:** sort any n different positive numbers. The first is at least 1, the second at least 2, and so on. So the sum is at least n(n + 1)/2.

    **Why not another box?** Give one extra coin to the first box when n = 4 and s = 11. You get 2, 2, 3, 4, a repeat. The place where you put the leftover is the part that needs the reason.

    **Direct alternative:** try all combinations of n different numbers. For n = 4 and s = 13 that is a few hundred tries, and it is a good way to test your recipe. For n = 1000 it never ends. The recipe takes n steps.

    **Edge cases:** n = 1, s exactly at the limit, s one below it.

    **Languages:** n(n + 1)/2 for n = 100,000 is 5,000,050,000. That does not fit into 32 bits, so C++ `int` and Rust `i32` are too small even though n looks harmless.
    """,
    code=r"""
    n, s = map(int, input().split())
    smallest = n * (n + 1) // 2
    if s < smallest:
        print("impossible, the smallest sum is", smallest)
    else:
        row = list(range(1, n + 1))
        row[-1] += s - smallest
        print(*row)
        rising = all(row[i] < row[i + 1] for i in range(n - 1))
        print("all different:", rising)
        print("sum is right:", sum(row) == s)
    """,
    stdin="4 13\n",
    lines={
        2: "The limit. Without it the program would print something for n = 4, s = 9, and it would be wrong.",
        6: "The simplest legal arrangement. Everything else is a small change to it.",
        7: "The leftover goes to the end. Any other place can collide with the next number.",
        9: "This checks the rule from the task. It does not trust the recipe, so it can catch a mistake in it.",
    },
    predict=("n is 4 and s is 11. Which row does the recipe print?", "1 2 3 5. The smallest sum is 10 and the one leftover coin goes to the last number."),
    blanks=[(2, "n * (n + 1) // 2", "The smallest sum of n different positive numbers."),
            (7, "row[-1]", "Which number can grow without meeting another?")],
    mistake=(r"""
    n, s = map(int, input().split())
    smallest = n * (n + 1) // 2
    if s < smallest:
        print("impossible, the smallest sum is", smallest)
    else:
        row = list(range(1, n + 1))
        row[0] += s - smallest
        print(*row)
        rising = all(row[i] < row[i + 1] for i in range(n - 1))
        print("all different:", rising)
        print("sum is right:", sum(row) == s)
    """, "It prints 4 2 3 4. The sum is right, but the number 4 appears twice, and the check says False.",
             "Add the leftover to the last number, where nothing larger is in the way."),
    checks=[
        ("You want 5 different positive numbers with sum 14. What is the right output?", ["1 2 3 4 4", "impossible", "2 3 4 5 0"], 1,
         "The smallest sum is 15. The other options repeat a number or use zero."),
        ("Your program prints valid rows for every input you tried. What is still unproven?",
         ["That the rows are valid", "That it never says “impossible” wrongly", "That the program ends"], 1,
         "You need both halves: valid answers, and a real reason whenever you give up."),
        ("Several correct answers exist and yours differs from the sample output. What now?",
         ["Your answer is wrong", "Check it against the rules of the task", "Print all answers"], 1,
         "In constructive tasks any valid answer counts, unless the statement asks for a special one."),
    ],
    exit="B02-E06",
    card=("Which two things must you show about a constructive solution?",
          "What it prints obeys every rule. When it prints “impossible”, no answer can exist."),
    prereqs=["B01-L07", "B01-L08"],
    glossary={"constructive": "asks you to build one valid object instead of computing a single number"},
)

lesson(
    id="B02-L07", title="How big can this number get", skill="integer-width", minutes=18,
    objective="Find the largest value every step can reach and choose a type that holds it, before the multiplication happens and not after it.",
    retrieve=("How many different patterns can 3 bits hold?", "2 · 2 · 2 = 8. Each extra bit doubles the number."),
    first="""
    An old car shows its distance with five wheels, 00000 to 99999. Drive one more kilometre after 99999 and it shows 00000. The car did not travel backwards. The display ran out of wheels.

    Computers store most numbers the same way, with a fixed number of bits. That number is the **width**. A signed 32-bit box holds −2,147,483,648 to 2,147,483,647. A signed 64-bit box reaches about 9.2 · 10^18. When a result does not fit, we say it **overflows**.

    Try a square field with side 50,000 metres. Its area is 2,500,000,000. That is more than 2.1 billion, so it does not fit into 32 bits. The car helps us only up to here. Its display goes back to zero, while a signed box typically jumps to a large *negative* number.
    """,
    build="""
    **Input:** the side of a square. **Output:** the true area, what a 32-bit box would keep, and which boxes are large enough.

    | Type | Python name | C++ | Rust | Largest value |
    |---|---|---|---|---|
    | 32-bit signed | – | `int` | `i32` | 2,147,483,647 |
    | 64-bit signed | – | `long long` | `i64` | 9,223,372,036,854,775,807 |
    | grows as needed | `int` | – | – | memory |

    A 32-bit box keeps the value that differs from the true one by a multiple of 2³² = 4,294,967,296. For the area: 2,500,000,000 − 4,294,967,296 = −1,794,967,296.

    1. Take the largest allowed input.
    2. Follow it through **every** step: products, sums, sums of products.
    3. Write down the largest intermediate value, not only the final one.
    4. Choose a type that holds it. Convert **before** the operation.

    **Rule to keep:** the type of the inputs decides how a multiplication is carried out. The box that receives the result comes too late.

    Worked estimate: 100,000 prices of up to 10^9 each sum to 10^14. Each price fits into 32 bits, the sum needs 64.
    """,
    reason="""
    **C++:** `int side = 50000; long long area = side * side;` multiplies two `int` values first. The overflow happens before `area` is touched. Signed overflow is **undefined behaviour**: the language promises nothing. On this kind of Mac, clang without optimisation gave −1794967296, and the same line with `-O1` gave 2500000000. A program that is right in one build and wrong in another is worse than one that always fails. Write `1LL * side * side`.

    **Rust:** `side * side` with `i32` stops with “attempt to multiply with overflow” in a debug build. In a release build it silently gives −1794967296 by default. Write `side as i64 * side as i64`, or use `checked_mul`, which returns `None` when the result does not fit.

    **Python:** integers grow, so the answer is right. Very long numbers only get slower. A Python solution therefore hides a width problem that appears when you translate it.

    **Why not use 64 bits everywhere?** For most tasks, do. Memory is the counterargument: ten million `i32` take 40 MB, as `i64` 80 MB. And 64 bits overflow as well: 10^10 · 10^10 = 10^20. C++ `__int128` (a compiler extension) and Rust `i128` reach about 1.7 · 10^38.

    **Edge case:** the ranges are lopsided. −2,147,483,648 fits into 32 bits, 2,147,483,648 does not. So negating the smallest value overflows.

    **Cost:** the estimate takes a minute and no computer time.
    """,
    code=r"""
    def keep_32_bits(x):
        return (x + 2**31) % 2**32 - 2**31


    side = int(input())
    area = side * side
    print("true area:", area)
    print("in a 32-bit box:", keep_32_bits(area))
    print("fits 32 bits:", -2**31 <= area < 2**31)
    print("fits 64 bits:", -2**63 <= area < 2**63)
    """,
    stdin="50000\n",
    cpp=r"""
    #include <cstdint>
    #include <iostream>
    #include <limits>

    template <typename T>
    const char* fits(__int128 x) {
        return x >= std::numeric_limits<T>::min() && x <= std::numeric_limits<T>::max() ? "True" : "False";
    }

    int main() {
        std::int64_t side;
        if (!(std::cin >> side)) return 1;
        std::int64_t area = side * side;  // 64-bit inputs, so a 64-bit product
        std::cout << "true area: " << area << '\n';
        std::cout << "in a 32-bit box: " << static_cast<std::int32_t>(area) << '\n';
        std::cout << "fits 32 bits: " << fits<std::int32_t>(area) << '\n';
        std::cout << "fits 64 bits: " << fits<std::int64_t>(area) << '\n';
    }
    """,
    rust=r"""
    fn yes(b: bool) -> &'static str {
        if b { "True" } else { "False" }
    }

    fn main() {
        let mut line = String::new();
        std::io::stdin().read_line(&mut line).expect("input");
        let side: i64 = line.trim().parse().expect("integer");
        let area = side * side; // 64-bit inputs, so a 64-bit product
        println!("true area: {area}");
        println!("in a 32-bit box: {}", area as i32);
        println!("fits 32 bits: {}", yes(i32::try_from(area).is_ok()));
        println!("fits 64 bits: {}", yes(side.checked_mul(side).is_some()));
    }
    """,
    lines={
        2: "A small model of a 32-bit box. It shifts the range to start at zero, wraps with the remainder and shifts back.",
        6: "Python computes the true area. In C++ and Rust the type of `side` decides whether this line is safe.",
        9: "The lower limit is included and the upper is not: −2³¹ fits, 2³¹ does not.",
        10: "64 bits are enough here. For a side of 4,000,000,000 the area is 1.6 · 10^19 and even this line says False.",
    },
    predict=("The side is 46,340 and its square is 2,147,395,600. Does it fit into 32 bits? And 46,341, with square 2,147,488,281?",
             "The first fits, the second does not. The limit is 2,147,483,647, so sides above 46,340 overflow."),
    blanks=[(2, "2**32", "After how many values does a 32-bit box start over?"),
            (9, "area < 2**31", "Is the upper limit itself allowed?")],
    mistake=(r"""
    def keep_32_bits(x):
        return (x + 2**31) % 2**32 - 2**31


    side = int(input())
    area = keep_32_bits(side * side)
    print("true area:", area)
    print("in a 32-bit box:", keep_32_bits(area))
    print("fits 32 bits:", -2**31 <= area < 2**31)
    print("fits 64 bits:", -2**63 <= area < 2**63)
    """, "The “true” area is −1794967296 and the program claims it fits. This models `long long area = side * side;` with `int side`.",
             "Widen the inputs before the multiplication, for example `1LL * side * side`. Checking the damaged result proves nothing."),
    checks=[
        ("In C++, `int a = 100000, b = 100000; long long c = a * b;` Where does the overflow happen?",
         ["When storing into c", "In the multiplication, before c is involved", "Nowhere, c is wide enough"], 1,
         "Both inputs are `int`, so the product is computed as an `int`. Use `1LL * a * b`."),
        ("200,000 numbers of up to 10^9 are added. Which type does the sum need?", ["32-bit, because every number fits", "64-bit", "128-bit"], 1,
         "The sum can reach 2 · 10^14. That is far above 2.1 · 10^9 and far below 9.2 · 10^18."),
        ("What does Rust's `a.checked_mul(b)` return when the product does not fit?", ["0", "the wrapped value", "None"], 2,
         "`None` forces you to decide what to do. `wrapping_mul` is the one that returns the wrapped value."),
        ("Your Python program is right. You translate it to C++ with `int` and one large test fails. What do you suspect first?",
         ["The compiler", "An intermediate value above 2.1 billion", "The input format"], 1,
         "Python hides width problems. Follow the largest input through every step."),
    ],
    exit="B02-E07", transfer="B02-E21",
    card=("Why is `long long c = a * b;` with `int a, b` not safe?",
          "The product is computed in `int` first and can overflow before it is stored. Widen an input: `1LL * a * b`."),
    prereqs=["B01-L02"],
    glossary={"width": "the number of bits a type uses", "overflow": "a result that does not fit into its type",
              "undefined behaviour": "code for which the C++ language makes no promise about what happens"},
)

lesson(
    id="B02-L08", title="Count the steps before you optimise", skill="work-estimate", minutes=17,
    objective="Estimate how many steps a direct program takes for the largest input and decide with numbers whether it is already good enough.",
    retrieve=("A loop runs n times and contains another loop that runs n times. How often does the inner body run?",
              "n · n times. Nested loops multiply, loops that follow each other add."),
    first="""
    You want to know whether two of your 30 classmates share a locker code. You could compare every pair. That is 435 comparisons, a few minutes with pen and paper. A clever method would take longer to think of than to do.

    Now take a town with 30,000 people. Comparing every pair is 449,985,000 comparisons. At one per second you need fourteen years. Same method, a thousand times more people, a million times more work.

    So the useful question is not “is this method fast?” but “how many steps for **my** largest input?” That number is a **work estimate**. The comparison with pen and paper ends at the speed. A computer does millions of steps per second, so its limit lies much higher, but it exists.
    """,
    build="""
    **Input:** n. **Output:** the number of steps for three common shapes, compared with a budget.

    | Shape | Steps | n = 100 | n = 2,000 | n = 100,000 |
    |---|---|---|---|---|
    | one loop | n | 100 | 2,000 | 100,000 |
    | all pairs | n(n − 1)/2 | 4,950 | 1,999,000 | 5 · 10⁹ |
    | all triples | n(n − 1)(n − 2)/6 | 161,700 | 1.3 · 10⁹ | 1.7 · 10¹⁴ |

    **Rule of thumb:** plan with 10 million simple steps per second for CPython and 100 million for C++ or Rust. These are cautious figures. This Mac measured several times more in simple loops. Real inner loops often do more than one simple thing.

    1. Read the limits in the task and take the **largest** n.
    2. Count how often the innermost line runs. Nested loops multiply.
    3. Multiply by the work inside that line. `x in some_list` is a hidden loop.
    4. Compare with the budget for the time limit.
    5. If the direct program fits, write it. If not, you now know how much you must save.
    """,
    reason="""
    **Why it works:** almost all time is spent in the innermost line. Count that line and you know the order of magnitude. A factor of two does not matter. A factor of a thousand does.

    **When direct is enough:** n ≤ 2,000 and all pairs gives 2 million steps, well under a second even in Python. Write the two loops. They are easy to check, and you can use them later to test a faster version.

    **When it is not:** n = 100,000 and all pairs gives five billion steps. C++ needs seconds and Python needs minutes. Now a better idea is worth its risk.

    **The estimate can also be lower than it looks.** A loop `while i * i <= n` runs only √n times: 31,623 for n = 10^9. Halving a number until it reaches zero takes about 30 turns for 10^9.

    **Hidden loops:** `list.count`, `x in a_list`, `list.pop(0)` and slicing all walk through elements. One of them inside a loop turns n into n².

    **Languages:** the shape matters more than the language. C++ and Rust may be fifty times faster than CPython. Going from n² to n for n = 100,000 saves a factor of a hundred thousand.

    **Limits of the method:** it ignores memory, input reading and caches. When the estimate lands close to the budget, measure.
    """,
    code=r"""
    n = int(input())
    budget = 10_000_000
    shapes = [
        ("one loop", n),
        ("all pairs", n * (n - 1) // 2),
        ("all triples", n * (n - 1) * (n - 2) // 6),
    ]
    for name, steps in shapes:
        if steps <= budget:
            verdict = "write the direct version"
        else:
            verdict = f"about {steps // budget} times too much"
        print(f"{name}: {steps} steps, {verdict}")

    if n <= 300:
        turns = 0
        for i in range(n):
            for j in range(i + 1, n):
                turns += 1
        print("counted pairs:", turns)
    """,
    stdin="200\n",
    lines={
        2: "The budget is a decision, not a law. Ten million steps is a safe second in CPython.",
        5: "Each unordered pair once: n choices, n − 1 partners, divided by 2 because (a, b) and (b, a) are the same pair.",
        9: "Numbers decide. “It feels slow” is not a reason to write something complicated.",
        12: "How far off you are tells you what kind of idea you need. Three times too much is a detail, a thousand times needs a new method.",
        18: "Counting the turns of a small case confirms the formula. If they disagree, trust the count.",
    },
    predict=("For n = 200, how many pairs are there: 400, 19,900 or 40,000?",
             "19,900. That is 200 · 199 / 2. The figure 40,000 counts each pair twice and also pairs each item with itself."),
    blanks=[(5, "n * (n - 1) // 2", "Each unordered pair once."), (9, "steps <= budget", "When is the direct version good enough?"),
            (18, "range(i + 1, n)", "Start after i, so no pair is repeated.")],
    mistake=(r"""
    n = int(input())
    budget = 10_000_000
    shapes = [
        ("one loop", n),
        ("all pairs", n + n),
        ("all triples", n + n + n),
    ]
    for name, steps in shapes:
        if steps <= budget:
            verdict = "write the direct version"
        else:
            verdict = f"about {steps // budget} times too much"
        print(f"{name}: {steps} steps, {verdict}")

    if n <= 300:
        turns = 0
        for i in range(n):
            for j in range(i + 1, n):
                turns += 1
        print("counted pairs:", turns)
    """, "It predicts 400 steps for all pairs, but the count at the end says 19900. The program contradicts itself.",
             "Nested loops multiply. Only loops that run one after the other add up."),
    checks=[
        ("n is at most 1,000 and your direct solution looks at all pairs. What do you do?",
         ["Write it", "Look for an O(n) idea first", "Switch to C++"], 0,
         "About 500,000 steps. That is far below ten million."),
        ("A loop over 50,000 names contains `if name in seen_list`. How much work is that in the worst case?",
         ["about 50,000 steps", "about 1.25 billion steps", "about 800,000 steps"], 1,
         "The list grows to 50,000 entries and each check walks through it: 50,000 · 50,000 / 2."),
        ("How often does `while i * i <= n` run for n = 10^10 when i goes up by one?", ["10^10 times", "about 100,000 times", "about 33 times"], 1,
         "It stops when i passes √n = 100,000. The figure 33 would fit repeated halving."),
    ],
    exit="B02-E08", transfer="B02-E19",
    card=("How do you decide whether a direct solution is good enough?",
          "Take the largest n, count how often the innermost line runs (nested loops multiply), include hidden loops, and compare with about 10⁷ steps per second in Python."),
    prereqs=["B01-L06", "B02-L01"],
    glossary={"work estimate": "the number of steps a program takes for the largest input", "budget": "the number of steps you can afford in the time limit"},
)

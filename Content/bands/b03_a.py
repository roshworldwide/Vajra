"""Band B03 (1000-1199), lessons L01-L08."""
from authoring import lesson

lesson(
    id="B03-L01", title="Count anything with a map", skill="frequency-map", minutes=15,
    objective="Count how often each word or large number occurs in one pass with a dictionary, and say when recounting directly would be too slow.",
    retrieve=("You counted dishes 1 to 5 with a list of counters. Why does this fail for values up to 10^9?",
              "The list needs one box for every possible value, so a billion boxes, even if only six values occur."),
    first="""
    At the end of a street party you sort the lost property. There are gloves, hats, keys. You do not prepare a box for every thing that exists in the world. You take a new box only when a new kind of thing turns up, write its name on it and put a 1 inside. The next hat goes to the box that already says “hat”, and the 1 becomes a 2.

    A **dictionary** works like this. The label is the **key**, the number in the box is the **value**. A dictionary that stores how often each key occurs is a **frequency map**.

    You walk along your boxes to find a label. A dictionary does not walk. It computes from the key where the entry should be, so it finds “hat” about equally fast among ten boxes or among a million. This is where the street party stops helping.
    """,
    build="""
    **Input:** a line of words. **Output:** each different word with its count, most frequent first, equal counts from A to Z.

    | Word read | hat | key | glove |
    |---|---|---|---|
    | hat | 1 | – | – |
    | key | 1 | 1 | – |
    | hat | 2 | 1 | – |
    | glove | 2 | 1 | 1 |
    | key | 2 | 2 | 1 |

    **Invariant:** after reading some words, the map holds exactly the words seen so far, each with its number of occurrences.

    1. Start with an empty map.
    2. For each word, look up its count. If it is missing, use 0.
    3. Store that count plus one.
    4. To report, sort the keys by the pair (−count, word).

    Step 2 handles the first meeting with a word. If you store 0 at the first meeting and only add later, every count is one too small.
    """,
    reason="""
    **Correct:** each word changes only its own entry, by exactly one. So each entry ends with the number of occurrences, and a word that never appeared has no entry.

    **Direct solution:** for each different word, walk through the whole list and count. With d different words that is n·d steps.

    | n | different words | direct | map |
    |---|---|---|---|
    | 1,000 | 50 | 50,000 | 1,000 |
    | 200,000 | 100,000 | 2 · 10^10 | 200,000 |

    In the first row the difference does not matter: use whatever is easier to read. In the second row the direct way takes minutes and the map a fraction of a second.

    **Assumption:** a lookup takes O(1) on average. Input that is built to make many keys collide can slow it down, which matters in contests with hostile tests.

    **Alternative:** sort the words. Equal words then stand together and you count runs in O(n log n). This needs no map and gives alphabetical order for free.

    **Languages:** Python remembers the order of insertion. C++ `unordered_map` has no useful order, `map` is sorted. Rust's `HashMap` changes its order from run to run, `BTreeMap` is sorted. In C++, even *reading* `count[x]` creates an entry with 0. Use `find` or `contains` if you only want to look.
    """,
    code=r"""
    words = input().split()
    count = {}
    for word in words:
        count[word] = count.get(word, 0) + 1
    for word in sorted(count, key=lambda w: (-count[w], w)):
        print(word, count[word])
    print("different words:", len(count))
    print("umbrella:", count.get("umbrella", 0))
    """,
    stdin="hat key hat glove key hat scarf\n",
    lines={
        2: "The map starts empty. Boxes appear only for words that really occur.",
        4: "`get(word, 0)` means: the stored count, or 0 if this word is new. `count[word] + 1` would raise a KeyError at the first meeting.",
        5: "The report order comes from a sort key with two rules. Do not rely on the order inside the map.",
        8: "Asking for a missing word with `get` is safe and does not create an entry.",
    },
    predict=("After reading `hat key hat`, how many entries does the map have, and what is stored under `hat`?",
             "Two entries. Under `hat` it says 2, under `key` it says 1."),
    blanks=[(4, "count.get(word, 0) + 1", "The old count, or zero for a new word, plus this one."),
            (5, "(-count[w], w)", "Most frequent first, then A to Z.")],
    mistake=(r"""
    words = input().split()
    count = {}
    for word in words:
        if word in count:
            count[word] += 1
        else:
            count[word] = 0
    for word in sorted(count, key=lambda w: (-count[w], w)):
        print(word, count[word])
    print("different words:", len(count))
    print("umbrella:", count.get("umbrella", 0))
    """, "Every count is one too small: hat 2 instead of 3, and scarf appears with 0 although it was seen.",
             "The first meeting already counts. Store 1 for a new word, or use `get(word, 0) + 1` for all of them."),
    checks=[
        ("There are 500 numbers with values up to 10^12 and about 20 different ones. Which plan is reasonable?",
         ["A list of 10^12 counters", "A map, or even counting each value directly", "Only a sort works"], 1,
         "A list of that size is impossible. Direct counting takes about 10,000 steps, so here the map is a matter of taste."),
        ("In C++, `count` is an empty `unordered_map<int,int>`. You run `if (count[7] == 0)`. What is `count.size()` now?", ["0", "1", "7"], 1,
         "Reading with `[]` inserts a missing key with the value 0. `contains` or `find` do not."),
        ("You need the words in alphabetical order. What can you rely on?",
         ["The order in a Python dict", "The order in a Rust HashMap", "Only an explicit sort or a sorted map"], 2,
         "A Python dict keeps the order of insertion, which is not alphabetical. A Rust HashMap promises no order at all."),
    ],
    exit="B03-E01", transfer="B03-E19",
    card=("How do you count occurrences of large or non-numeric values in one pass, and what does it cost?",
          "Frequency map: `count[x] = count.get(x, 0) + 1`. O(n) on average, one entry per *different* value."),
    prereqs=["B02-L02", "B02-L04"],
    glossary={"dictionary": "a structure that finds a value by its key", "frequency map": "a dictionary from item to number of occurrences"},
)

lesson(
    id="B03-L02", title="Have I seen this before", skill="set-membership", minutes=14,
    objective="Answer many membership questions with a set, put the check and the insertion in the right order, and recognise when a plain list is fine.",
    retrieve=("A loop over 50,000 names contains `if name in seen_list`. Why is that slow?",
              "The check walks through the list. That is a hidden loop, about 1.25 billion comparisons in total."),
    first="""
    A doorman has a guest list. Guest “Mo” arrives. With a paper list the doorman runs a finger down the names. For 20 guests that is quick. For 20,000 guests the queue goes around the block.

    A **set** answers one question: is this item inside, yes or no? It has no positions, no order and no doubles. Adding “Mo” twice leaves one “Mo”. As with a dictionary, the place is computed from the item, so the answer comes about equally fast for 20 or 20,000 names.

    The doorman also has a memory of faces and can say who came first. A set cannot. If you need a count, an order or a position, a set is the wrong tool.
    """,
    build="""
    **Input:** a line with known badges, then a line with badges in order of arrival. **Output:** for each arrival `unknown`, `first time` or `repeat`.

    Known: a7, b2, c9. We use two sets: `known` never changes, `seen` grows.

    | Arrival | in known? | in seen? | Answer | seen afterwards |
    |---|---|---|---|---|
    | b2 | yes | no | first time | b2 |
    | x1 | no | – | unknown | b2 |
    | b2 | yes | yes | repeat | b2 |
    | a7 | yes | no | first time | b2, a7 |

    **Invariant:** before each arrival, `seen` holds exactly the known badges that arrived earlier.

    1. Build the set of known badges.
    2. Start with an empty set `seen`.
    3. For each arrival, ask the questions first.
    4. Only then add the badge to `seen`.

    If step 4 comes before step 3, every badge finds itself and is called a repeat.
    """,
    reason="""
    **Correct:** `seen` describes the past only. So “in seen” means “arrived earlier”, not “arrived now”. The three answers exclude each other and cover all cases.

    **Direct solution:** keep both as lists. With n known badges and q arrivals this takes up to n·q steps for the checks.

    A measurement on this Mac: 20,000 questions against 20,000 items took about 2.4 seconds with a list and less than a millisecond with a set. For 100 questions against 100 items both are too fast to notice. There a list is fine and keeps the order as a bonus.

    **Cost:** O(n + q) on average, O(n) memory. Building the set costs one walk through the data. So do not write `x in set(items)` inside the loop, because that builds the set again in every turn.

    **Alternative:** sort the known items once and use a search in the sorted list. It is a little slower but has no bad cases, and it can also answer “what is the next larger item?”.

    **Languages:** Python `s.remove(x)` raises an error for a missing item, `s.discard(x)` does not. In Rust, `seen.insert(x)` returns `true` when the item is new, so one call does the check and the insertion. In C++, `insert` returns a pair whose second part says the same.

    **What can be an item:** something that does not change. In Python a tuple works and a list does not.
    """,
    code=r"""
    known = set(input().split())
    seen = set()
    for badge in input().split():
        if badge not in known:
            answer = "unknown"
        elif badge in seen:
            answer = "repeat"
        else:
            answer = "first time"
            seen.add(badge)
        print(badge, answer)
    print("different known visitors:", len(seen))
    """,
    stdin="a7 b2 c9\nb2 x1 b2 a7 x1\n",
    lines={
        1: "Built once, before the loop. Building it inside the loop would cost a full walk for every arrival.",
        4: "Strangers are handled first, so they never enter `seen`.",
        6: "The question about the past. At this moment `seen` does not contain the current arrival.",
        10: "The insertion comes after the question. Moving this line above the checks makes every badge a repeat.",
        12: "A set has no doubles, so its size is the number of different visitors.",
    },
    predict=("Unknown badge x1 arrives twice. Is the second answer `repeat` or `unknown`?",
             "`unknown`. The first question already decides, and x1 is never added to `seen`."),
    blanks=[(4, "badge not in known", "Who is turned away before anything else?"),
            (6, "badge in seen", "Did this badge arrive earlier?"),
            (10, "seen.add(badge)", "Remember it for later arrivals.")],
    mistake=(r"""
    known = set(input().split())
    seen = set()
    for badge in input().split():
        seen.add(badge)
        if badge not in known:
            answer = "unknown"
        elif badge in seen:
            answer = "repeat"
        else:
            answer = "first time"
        print(badge, answer)
    print("different known visitors:", len(seen))
    """, "Every known badge is a `repeat`, even at its first arrival. The final count also includes the stranger x1.",
             "Ask first, insert afterwards. And insert only badges that are known."),
    checks=[
        ("You add 5, 5 and 7 to an empty set. What is its size?", ["1", "2", "3"], 1, "The second 5 changes nothing."),
        ("You have 30 items and ask 50 questions, once. Set or list?",
         ["Only a set is acceptable", "Either, 1,500 steps are nothing", "Neither"], 1,
         "The difference matters when both numbers are large. Here you can choose what reads better."),
        ("Where is the mistake in `for x in queries: if x in set(items): …`?",
         ["The set is rebuilt in every turn", "Sets cannot be used in an if", "The result is wrong"], 0,
         "The answers are right, but each turn walks through all items again. Build the set once before the loop."),
    ],
    exit="B03-E02", transfer="B03-E19",
    card=("You detect repeats with a set `seen`. What must happen first for each item: the check or the insertion? Why?",
          "The check. `seen` must describe only earlier items. Otherwise each item finds itself."),
    prereqs=["B03-L01", "B02-L08"],
    glossary={"set": "a collection without order and doubles that answers “is x inside?” quickly"},
)

lesson(
    id="B03-L03", title="Take the best next step, with a reason", skill="greedy-choice", minutes=17,
    objective="Build a solution from local choices, defend the choice with an exchange argument, and test it against all possibilities on small inputs.",
    retrieve=("Which two things must you show about a constructive solution?",
              "What it builds obeys the rules, and when it says “impossible” no solution exists."),
    first="""
    You have one charger and 60 minutes. Five devices need 45, 10, 30, 15 and 20 minutes. You want as many **full** batteries as possible. A half-full one does not count.

    Taking the 45-minute device first leaves room for only one more. Starting with the shortest gives 10, 15, 20: three devices in 45 minutes. The rest do not fit any more.

    “Always take the shortest one left” is a **greedy** rule: choose what looks best now and never take it back. In daily life you would perhaps call it impatient. In a program it is attractive, because it is short and fast. The danger is that it often looks right and is wrong. So a greedy rule without a reason is only a guess.
    """,
    build="""
    **Input:** the minutes available and the minutes each device needs. **Output:** the largest number of fully charged devices.

    | Device | Minutes left before | Fits? | Minutes left after | Full |
    |---|---|---|---|---|
    | 10 | 60 | yes | 50 | 1 |
    | 15 | 50 | yes | 35 | 2 |
    | 20 | 35 | yes | 15 | 3 |
    | 30 | 15 | no, stop | 15 | 3 |

    **Invariant:** after k devices, no other choice of k devices uses less time.

    1. Sort the needs from short to long.
    2. Take the next device if it fits.
    3. Stop at the first one that does not fit. All later ones need at least as long.

    **How to test the rule:** for up to about 15 devices, try all choices. Five devices have 2 · 2 · 2 · 2 · 2 = 32. Compare with the greedy answer on many small random inputs. Agreement is not a proof, but one disagreement ends the discussion.
    """,
    reason="""
    **The exchange argument:** take any best solution. Suppose it leaves out the shortest device s but contains a longer one t. Replace t by s. The number of devices stays the same and the time does not grow. So some best solution contains s. Remove s from the task and repeat the argument for the rest. In the end the greedy choice is a best solution.

    **When the rule breaks:** give each device a value, for example 45 minutes is worth 100 points and all others 5 points. Shortest-first collects 15 points, the long device alone 100. The exchange fails: replacing the long device by a short one keeps the count but loses value. A small change in the goal can destroy a greedy method.

    **Direct solution:** try all choices, 2ⁿ of them. For 5 devices that is 32, for 20 about a million, both fine. For 40 devices it is about 10^12 and hopeless. Greedy needs O(n log n) for the sort. So below 20 items the direct way is a serious option, above that you need the argument.

    **Edge cases:** nothing fits, everything fits, equal needs, zero minutes.

    **Languages:** the total of the needs can be far larger than each single need. With 200,000 needs of 10^9, a sum in C++ `int` or Rust `i32` overflows. Subtracting from the time left avoids the big sum.
    """,
    code=r"""
    from itertools import combinations

    available = int(input())
    needs = list(map(int, input().split()))

    left = available
    full = 0
    for minutes in sorted(needs):
        if minutes > left:
            break
        left -= minutes
        full += 1
        print("charge", minutes, "-> left", left)
    print("greedy:", full)

    if len(needs) <= 15:
        best = 0
        for size in range(len(needs) + 1):
            for choice in combinations(needs, size):
                if sum(choice) <= available:
                    best = max(best, size)
        print("all choices:", best)
    """,
    stdin="60\n45 10 30 15 20\n",
    lines={
        8: "The order is the whole idea. Without `sorted` the 45-minute device would be taken first.",
        9: "As soon as one device does not fit, no later one fits either, because they are at least as long.",
        11: "Subtracting from the remaining time avoids a large running sum.",
        16: "The direct solution as a safety net. It is only possible for few devices, and that is enough for testing.",
        22: "Both numbers must agree. If they ever differ, believe this one.",
    },
    predict=("There are 25 minutes and the needs are 20, 15, 10. How many devices does the rule charge?",
             "Two: 10 and 15 use exactly 25 minutes. Starting with 20 would leave room for none of the others."),
    blanks=[(8, "sorted(needs)", "In which order should devices be considered?"),
            (9, "minutes > left", "When is it time to stop?")],
    mistake=(r"""
    from itertools import combinations

    available = int(input())
    needs = list(map(int, input().split()))

    left = available
    full = 0
    for minutes in sorted(needs, reverse=True):
        if minutes > left:
            continue
        left -= minutes
        full += 1
        print("charge", minutes, "-> left", left)
    print("greedy:", full)

    if len(needs) <= 15:
        best = 0
        for size in range(len(needs) + 1):
            for choice in combinations(needs, size):
                if sum(choice) <= available:
                    best = max(best, size)
        print("all choices:", best)
    """, "Longest first charges only two devices, while the check over all choices finds three.",
             "The goal is the *number* of devices, so each one should cost as little time as possible. Sort from short to long."),
    checks=[
        ("Your greedy rule agrees with the direct solution on 10,000 random small inputs. What do you have?",
         ["A proof", "Good evidence, but you still need a reason", "Nothing"], 1,
         "Random tests can miss a rare case. The exchange argument covers all of them."),
        ("Now you want the largest total of charged *minutes* within 60 minutes. Needs 40, 30, 30. What does shortest-first give, and what is best?",
         ["60 and 60", "60 and 40", "40 and 60"], 0,
         "Here it happens to be best: 30 + 30. With needs 10 and 60 it would fail: it takes 10 and then nothing else. One lucky example proves nothing."),
        ("Which step belongs to an exchange argument?",
         ["Sort the items twice", "Replace an item of a best solution by the greedy item without making it worse", "Try all inputs"], 1,
         "If the exchange never hurts, some best solution contains the greedy choice."),
    ],
    exit="B03-E03",
    card=("What turns a greedy guess into a solution?",
          "An exchange argument: any best solution can be changed to contain the greedy choice without getting worse. Test against all possibilities on small inputs first."),
    prereqs=["B02-L04", "B02-L08"],
    glossary={"greedy": "always takes the choice that looks best now and never takes it back",
              "exchange argument": "shows that a best solution can be changed to agree with the greedy choice"},
)

lesson(
    id="B03-L04", title="The largest size that divides everything", skill="gcd-divisibility", minutes=16,
    objective="Compute the greatest common divisor by repeated remainders, explain why it is right, and use it for equal pieces and common multiples.",
    retrieve=("What does 84 % 60 give, and what does it mean?",
              "24. When you take 60 out of 84 as often as possible (once), 24 are left."),
    first="""
    You have two ribbons, 84 cm and 60 cm. You want to cut both into pieces of one common length, with nothing left over and pieces as long as possible.

    Length 10 fails: 84 leaves 4. Length 6 works: 14 pieces and 10 pieces. Length 12 works too: 7 and 5 pieces. Nothing longer does.

    12 is the **greatest common divisor**, short **gcd**. A divisor is a number that divides without a rest.

    Here is a trick with real ribbon. Lay the short one on the long one and look at the 24 cm that stick out. Any length that fits both ribbons also fits this rest. So you can forget the 84 and continue with 60 and 24. The ribbons get short very quickly. Real ribbon has a measuring error, while whole numbers have none, so the trick is exact only in the program.
    """,
    build="""
    **Input:** two positive whole numbers a and b. **Output:** their gcd and their **least common multiple** (lcm), the smallest number that both divide.

    | x | y | x % y |
    |---|---|---|
    | 84 | 60 | 24 |
    | 60 | 24 | 12 |
    | 24 | 12 | 0 |
    | 12 | 0 | stop |

    **Invariant:** the common divisors of x and y are the same as those of a and b.

    1. Start with x = a and y = b.
    2. While y is not zero, replace the pair (x, y) by (y, x % y).
    3. When y is zero, x is the gcd.
    4. The lcm is a / gcd · b.

    Both replacements in step 2 happen **at the same time**. If you set x first and then compute x % y, you compute y % y, which is always 0.

    For more than two numbers, combine them one after another: gcd(gcd(a, b), c).
    """,
    reason="""
    **Correct:** write x = q·y + r with r = x % y. A number that divides x and y also divides r = x − q·y. A number that divides y and r also divides x. So the pairs (x, y) and (y, r) have the same common divisors, and in particular the same largest one. At the end every number divides 0, so the answer is x.

    **Terminates:** the second number gets smaller in every turn and never negative.

    **Cost:** after two turns the first number has at least halved. For values up to 10^9 that is fewer than 50 turns.

    **Direct solution:** test every length from min(a, b) down to 1. For ribbons of 84 and 60 it takes 49 tests, and nobody would complain. For values around 10^9 it can take a billion tests for one pair. If you have many small numbers, below a few thousand, the direct way is still fine.

    **Overflow:** compute the lcm as `a / g * b`, not `a * b / g`. The product a·b of two numbers near 10^10 does not fit into 64 bits, although the lcm may fit.

    **Languages:** Python has `math.gcd` and `math.lcm`, C++ has `std::gcd` and `std::lcm` in `<numeric>`. Rust's standard library has no gcd, so you write these four lines yourself.

    **Edge cases:** gcd(a, 0) = a. If one number divides the other, the smaller is the gcd. If the gcd is 1, only length 1 works.
    """,
    code=r"""
    a, b = map(int, input().split())
    x, y = a, b
    while y != 0:
        print(f"{x} = {x // y} * {y} + {x % y}")
        x, y = y, x % y
    gcd = x
    lcm = a // gcd * b
    print("gcd:", gcd)
    print("lcm:", lcm)
    print("pieces:", a // gcd, "and", b // gcd)
    """,
    stdin="84 60\n",
    lines={
        2: "Work on copies. The original a and b are needed again for the lcm and for the number of pieces.",
        3: "Stop at zero, because `x % 0` is an error and because everything divides 0.",
        5: "Both sides are computed before anything is assigned. In C++ or Rust you need a temporary variable here.",
        7: "Divide first, then multiply. Python would survive the other order, a 64-bit integer might not.",
    },
    predict=("What happens in the first turn if you call it with 60 and 84 instead of 84 and 60?",
             "60 % 84 is 60, so the pair becomes (84, 60). The first turn only swaps them. The result is the same."),
    blanks=[(3, "y != 0", "When is there still a rest to work with?"), (5, "y, x % y", "The new pair, both at once."),
            (7, "a // gcd * b", "The common multiple, dividing before multiplying.")],
    mistake=(r"""
    a, b = map(int, input().split())
    x, y = a, b
    while y != 0:
        print(f"{x} = {x // y} * {y} + {x % y}")
        x = y
        y = x % y
    gcd = x
    lcm = a // gcd * b
    print("gcd:", gcd)
    print("lcm:", lcm)
    print("pieces:", a // gcd, "and", b // gcd)
    """, "It stops after one turn and claims gcd 60, although 84 is not divisible by 60. After `x = y` the rest `x % y` is always 0.",
             "Assign both at once: `x, y = y, x % y`. In other languages, save the rest in a temporary variable first."),
    checks=[
        ("What is gcd(35, 0) according to the algorithm?", ["0", "1", "35"], 2, "The loop does not run and x is 35. Every number divides 0."),
        ("Two lamps blink every 6 and every 10 seconds and start together. When do they blink together next?", ["after 16 s", "after 30 s", "after 60 s"], 1,
         "You need the lcm: 6 / 2 · 10 = 30. The product 60 is a common multiple, but not the smallest."),
        ("For which task is trying all lengths good enough?",
         ["One pair of numbers below 1,000", "100,000 pairs of numbers near 10^9", "One pair near 10^18"], 0,
         "At most 1,000 tests. The other two would need far more than 10^9 tests."),
    ],
    exit="B03-E04", transfer="B03-E21",
    card=("Why may you replace the pair (x, y) by (y, x % y) when looking for the gcd?",
          "Because x = q·y + r: whatever divides two of the numbers x, y, r in this equation divides the third. The common divisors stay the same."),
    prereqs=["B01-L02", "B02-L07"],
    glossary={"gcd": "greatest common divisor, the largest number that divides both", "lcm": "least common multiple, the smallest positive number that both divide"},
)

lesson(
    id="B03-L05", title="Answer range totals with one subtraction", skill="prefix-sums", minutes=16,
    objective="Prepare running totals once so that every range total costs one subtraction, and get the borders right by counting from zero elements.",
    retrieve=("An accumulator adds up a list. What does it hold after the first three elements?",
              "The total of these three. If you keep every intermediate value, you have the total of each beginning of the list."),
    first="""
    On a motorway every exit has a sign with its distance from the start: 0, 12, 20, 35, 41. How far is it from the exit at 12 to the exit at 41? You do not add up the pieces in between. You read two signs and subtract: 41 − 12 = 29.

    You can put such signs along any list of numbers. The signs hold the **running totals**, also called **prefix sums**. A prefix is a beginning of the list.

    One sign is easy to forget: the 0 at the start. It is the total of no elements at all, and without it you cannot measure from the very beginning. The motorway stops helping when numbers are negative. A running total may go down again, a distance sign never does. The subtraction works all the same.
    """,
    build="""
    **Input:** daily steps (or any numbers), then questions `l r`. **Output:** the total of days l to r, both included, with days counted from 1.

    | Days taken | 0 | 1 | 2 | 3 | 4 | 5 |
    |---|---|---|---|---|---|---|
    | value of the day | – | 4 | −1 | 6 | 2 | 5 |
    | total | 0 | 4 | 3 | 9 | 11 | 16 |

    Days 2 to 4: −1 + 6 + 2 = 7. With signs: total after 4 days minus total after 1 day, 11 − 4 = 7.

    **Invariant:** `total[i]` is the sum of the first i values. So `total` has n + 1 entries.

    1. Start with `total = [0]`.
    2. For each value, append the last total plus this value.
    3. For a question l, r print `total[r] - total[l - 1]`.

    Why l − 1? Day l should be inside the range. So you subtract everything that ends **before** day l.
    """,
    reason="""
    **Correct:** `total[r]` contains the values 1…r and `total[l − 1]` contains 1…l − 1. The difference leaves exactly l…r. For l = 1 you subtract `total[0]`, which is 0, and no special case is needed.

    **Direct solution:** add up the range for every question. That takes up to n steps per question, so up to n·q.

    | n | q | direct | with totals |
    |---|---|---|---|
    | 1,000 | 10 | 10,000 | 1,010 |
    | 200,000 | 200,000 | up to 4 · 10^10 | 400,000 |

    In the first row the difference does not matter. A simple `sum(a[l-1:r])` is short and hard to get wrong. It matters when *both* numbers are large.

    **Limits:** the totals are a snapshot. If a value changes, all later totals are wrong. The method also needs an operation that can be undone. Sums can be subtracted. A maximum cannot: from the maximum of 1…9 and of 1…4 you cannot get the maximum of 5…9.

    **Overflow:** 200,000 values of up to 10^9 give totals up to 2 · 10^14. The values fit into 32 bits, the totals need `long long` or `i64`.

    **Languages:** C++ has `std::partial_sum`, which does not create the leading 0. In Rust, `l - 1` with `usize` panics in a debug build when l is 0. Counting days from 1 and keeping the leading 0 avoids that.
    """,
    code=r"""
    values = list(map(int, input().split()))
    total = [0]
    for v in values:
        total.append(total[-1] + v)
    print("totals:", *total)

    for _ in range(int(input())):
        l, r = map(int, input().split())
        fast = total[r] - total[l - 1]
        direct = sum(values[l - 1:r])
        print(f"days {l} to {r}: {fast} (added directly: {direct})")
    """,
    stdin="4 -1 6 2 5\n3\n2 4\n1 5\n3 3\n",
    lines={
        2: "The total of zero values. It makes ranges that start at day 1 work without a special case.",
        4: "Each entry is built from the one before, so the preparation takes one pass.",
        9: "Two lookups and one subtraction, however long the range is.",
        10: "The direct way as a cross-check. For few short questions it would be good enough on its own.",
    },
    predict=("Totals are 0, 4, 3, 9, 11, 16. What is the total of days 3 to 3?", "9 − 3 = 6: `total[3] - total[2]`. A range of one day gives the value of that day."),
    blanks=[(2, "[0]", "The total of no values at all."), (4, "total[-1] + v", "The last total and one more value."),
            (9, "total[l - 1]", "Everything that ends before day l.")],
    mistake=(r"""
    values = list(map(int, input().split()))
    total = [0]
    for v in values:
        total.append(total[-1] + v)
    print("totals:", *total)

    for _ in range(int(input())):
        l, r = map(int, input().split())
        fast = total[r] - total[l]
        direct = sum(values[l - 1:r])
        print(f"days {l} to {r}: {fast} (added directly: {direct})")
    """, "Each range is missing its first day. Days 3 to 3 give 0 instead of 6.",
             "Day l belongs to the range. Subtract the total that ends one day earlier, `total[l - 1]`."),
    checks=[
        ("A list has 8 values. How many entries does `total` have?", ["7", "8", "9"], 2, "One for each number of taken values, from 0 to 8."),
        ("There are 300 values and 20 questions. Which solution is right?",
         ["Prefix sums only", "Either one, 6,000 steps are nothing", "Neither"], 1,
         "The direct sum is fine here. The preparation pays off when both numbers are large."),
        ("Can you answer “largest value in l…r” with the same trick?",
         ["Yes, store running maxima and subtract", "No, a maximum cannot be undone by subtraction", "Yes, but only for positive values"], 1,
         "Knowing the maximum of the longer beginning does not tell you whether it came from the part you want."),
    ],
    exit="B03-E05", transfer="B03-E20",
    card=("`total[i]` is the sum of the first i values. How do you get the sum of positions l to r (from 1, both included)?",
          "`total[r] - total[l - 1]`, with `total[0] = 0`."),
    prereqs=["B01-L08", "B02-L07"],
    glossary={"prefix": "a beginning of a list", "prefix sums": "the totals of all beginnings of a list, starting with 0"},
)

lesson(
    id="B03-L06", title="Record where a change starts and stops", skill="difference-array", minutes=16,
    objective="Apply many range additions by marking only their borders and rebuild the final values with one running total.",
    retrieve=("How do you get the running totals of a list, and what stands at the beginning?",
              "Keep adding the next value to the last total. The first entry is 0, the total of no values."),
    first="""
    A hotel notes guests. “Three people from day 2 to day 4.” You could write +3 on each of these days. For one booking that is easy. For a guest who stays from day 1 to day 300 it is 300 notes.

    Instead write two notes. On day 2: “3 arrive”. On day 5: “3 leave”. To know how many people are in the house on any day, walk from day 1 and keep a running number of guests.

    The notes are the **changes** from one day to the next. A list of such changes is a **difference array**. The house is full of people on days 2, 3 and 4, but the paper mentions only days 2 and 5. In a hotel, guests leave in the morning of the last day. In our task the last day is still included, so the note goes on the day **after** it.
    """,
    build="""
    **Input:** n days and bookings `l r k`: k guests from day l to day r, both included. **Output:** guests per day and the fullest day.

    Bookings for 6 days: (2, 4, 3), (1, 2, 5), (4, 6, 1).

    | Day | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
    |---|---|---|---|---|---|---|---|
    | changes | +5 | +3 | −5 | +1 | −3 | 0 | −1 |
    | guests | 5 | 8 | 3 | 4 | 1 | 1 | 0 |

    **Invariant:** the running total of the changes up to day d is the number of guests on day d, counting all bookings entered so far.

    1. Make n + 2 zeros, so that days 1 to n + 1 have a place.
    2. For each booking add k at day l and subtract k at day **r + 1**.
    3. Walk from day 1 to n with a running total.

    A booking that lasts until day n writes its end on day n + 1. That day does not exist in the hotel, but it needs a place in the list.
    """,
    reason="""
    **Correct:** look at one booking and one day d. If d < l, the total contains neither note: 0. If l ≤ d ≤ r it contains only +k. If d > r it contains +k and −k: 0. So the booking counts on exactly its days. Totals add up, so several bookings do too.

    **Direct solution:** add k to every day of every booking. That takes up to n·m steps for m bookings.

    With 365 days and 1,000 bookings that is at most 365,000 steps, and the direct loop is fine. With 200,000 days and 200,000 bookings it can be 4 · 10^10, while two notes per booking and one walk take 600,000 steps. The difference starts to matter when both are large *and* the ranges are long.

    **The mirror image:** prefix sums prepare once and then answer many range questions. A difference array collects many range changes and then prepares once. One is the reverse of the other.

    **Limits:** it works when all changes come before the first question. If changes and questions alternate, you need a stronger structure, which comes in a later band.

    **Edge cases:** r = n, a booking of one day, two bookings that meet: one ends on day 4, the next begins on day 5.

    **Languages:** in Python a list that is too short raises an IndexError at r = n. A C++ vector with `[]` writes past its end without any message. The number of guests can reach m · k, so check the width of the counter.
    """,
    code=r"""
    n, m = map(int, input().split())
    change = [0] * (n + 2)
    for _ in range(m):
        l, r, k = map(int, input().split())
        change[l] += k
        change[r + 1] -= k
    print("changes:", *change[1:])

    guests = 0
    fullest = 1
    most = 0
    for day in range(1, n + 1):
        guests += change[day]
        print("day", day, "guests", guests)
        if guests > most:
            most = guests
            fullest = day
    print("fullest day:", fullest, "with", most)
    """,
    stdin="6 3\n2 4 3\n1 2 5\n4 6 1\n",
    lines={
        2: "Position n + 1 must exist for bookings that last until the final day.",
        5: "From this day on, k more guests. All later days are covered automatically by the running total.",
        6: "The guests are still there on day r. The change happens one day later.",
        13: "The running total turns changes back into values. One pass serves all bookings.",
        15: "Strictly more, so the first of several equally full days is kept.",
    },
    predict=("One booking: days 3 to 3, two guests. Which two positions change?", "Position 3 gets +2 and position 4 gets −2."),
    blanks=[(2, "(n + 2)", "Which is the largest position that gets a note?"), (6, "r + 1", "On which day are the guests gone?"),
            (13, "guests += change[day]", "Turn the notes into a number of guests.")],
    mistake=(r"""
    n, m = map(int, input().split())
    change = [0] * (n + 2)
    for _ in range(m):
        l, r, k = map(int, input().split())
        change[l] += k
        change[r] -= k
    print("changes:", *change[1:])

    guests = 0
    fullest = 1
    most = 0
    for day in range(1, n + 1):
        guests += change[day]
        print("day", day, "guests", guests)
        if guests > most:
            most = guests
            fullest = day
    print("fullest day:", fullest, "with", most)
    """, "Everyone leaves one day too early. The fullest day is day 1 with 5 guests instead of day 2 with 8.",
             "Day r is still included, so subtract at `r + 1`."),
    checks=[
        ("Bookings run from l to r *without* the last day (checkout in the morning). Where do you subtract?", ["at r", "at r + 1", "at r − 1"], 0,
         "Now day r is the first day without the guests. Read the borders in the task before typing the index."),
        ("There are 100 days and 50 bookings. Is the direct loop over all days acceptable?",
         ["Yes, at most 5,000 steps", "No, it is always wrong", "Only in C++"], 0,
         "The direct loop is right and fast enough. The marks pay off with many long ranges."),
        ("When does the method not fit?", ["When ranges overlap", "When questions come between the changes", "When k is negative"], 1,
         "Every question would need a new walk. Overlaps and negative changes are harmless."),
    ],
    exit="B03-E06", transfer="B03-E20",
    card=("Many operations “add k to positions l…r”, then one look at the result. Which two positions do you change?",
          "`change[l] += k` and `change[r + 1] -= k`. A running total rebuilds the values."),
    prereqs=["B03-L05"],
    glossary={"difference array": "a list of changes between neighbouring positions; its running total gives the values"},
)

lesson(
    id="B03-L07", title="Find the partner while you walk", skill="pair-lookup", minutes=20,
    objective="Find two different positions with a given total using a lookup, and explain what sorting does to positions, duplicates and the ban on using one position twice.",
    retrieve=("When you detect repeats with a set, why does the check come before the insertion?",
              "So that the set holds only earlier items. Otherwise every item finds itself."),
    first="""
    Your voucher must be spent on exactly two things that cost 10 together. The shelf shows, from left to right: 5, 8, 5, 2.

    You stand at the first 5 and ask: “which partner do I need?” 10 − 5 = 5. Have I *already passed* a 5? No. You write down “5 at place 1” and walk on. At 8 you need 2, not seen yet. At the next 5 you need 5, and your note says place 1. Done: places 1 and 3.

    The number you need is the **complement**. You do not try pairs. You ask one precise question about the past at each step.

    Two traps are hidden here. The first 5 may not be its own partner, because one thing cannot be bought twice. And there are two 5s, equal in price but different in place. With real things you never confuse these cases. A program only sees numbers, so you must keep the places apart yourself.
    """,
    build="""
    **Input:** a target and the prices in shelf order. **Output:** two **different** places whose prices add up to the target, or a message that there are none.

    Target 10, prices 5, 8, 5, 2:

    | Place | Price | Needed | Notes before this step | Result |
    |---|---|---|---|---|
    | 1 | 5 | 5 | empty | write 5 → 1 |
    | 2 | 8 | 2 | 5 → 1 | write 8 → 2 |
    | 3 | 5 | 5 | 5 → 1, 8 → 2 | found: 1 and 3 |

    **Invariant:** before place j, the notes hold only places smaller than j.

    1. For each place, compute the needed price.
    2. **Look it up first.** If it is noted, you have a pair.
    3. Only then note the current price and place.

    **The sorted way.** Sort and look at both ends. If the sum is too small, move the left end to the right. If it is too large, move the right end to the left. Sorting changes three things:

    - **Places get lost.** Sorted prices are 2, 5, 5, 8. The 2 now stands first, but on the shelf it is at place 4. So sort pairs (price, place), not bare prices.
    - **Duplicates become neighbours.** The two 5s stay two entries with different places. They form a legal pair, and a set of prices would have merged them.
    - **“Same place” becomes “same entry”.** The ban turns into `lo < hi`. It is not a ban on equal prices.
    """,
    reason="""
    **The lookup is correct:** take a pair of places i < j with the right total. When the walk reaches j, place i is already noted, so the pair is found at j at the latest. The current place is not in the notes yet, so it can never be its own partner. If a price occurs several times, the note keeps the latest place. That is fine for finding *some* pair. If the task asks for a special one, for example the smallest first place, you must decide which place to keep.

    **The sorted way is correct:** if the two ends sum to too little, the left item cannot reach the target with any remaining partner, because the right end is the largest. So it can be dropped. The other case is symmetric.

    **They may name different pairs.** Here the lookup gives places 1 and 3 (5 + 5), the sorted walk gives 4 and 2 (2 + 8). Both are right unless the task demands a specific pair.

    | Way | Steps | Extra memory | Places |
    |---|---|---|---|
    | two loops, all pairs | n²/2 | none | kept |
    | lookup | n on average | up to n notes | kept |
    | sort, then both ends | n log n | n pairs | must be carried along |

    **When does it matter?** For n = 2,000 the two loops take 2 million steps: well under a second even in Python, and there is little to get wrong. For n = 200,000 they take 2 · 10^10 steps, and you need one of the others.

    **Languages:** the sum of two 32-bit prices can overflow in C++ and Rust. Use 64 bits before adding. In C++, `count[x]` on a map creates an entry, so use `find`. In Rust, `get` returns an `Option`, and the missing case cannot be forgotten.
    """,
    code=r"""
    target = int(input())
    prices = list(map(int, input().split()))

    noted = {}
    for place, price in enumerate(prices, 1):
        needed = target - price
        if needed in noted:
            print("lookup: places", noted[needed], "and", place)
            break
        noted[price] = place
    else:
        print("lookup: no pair")

    order = sorted((price, place) for place, price in enumerate(prices, 1))
    print("sorted (price, place):", *order)
    lo, hi = 0, len(order) - 1
    while lo < hi and order[lo][0] + order[hi][0] != target:
        if order[lo][0] + order[hi][0] < target:
            lo += 1
        else:
            hi -= 1
    if lo < hi:
        print("sorted: places", order[lo][1], "and", order[hi][1])
    else:
        print("sorted: no pair")
    """,
    stdin="10\n5 8 5 2\n",
    lines={
        7: "The question about the past. The current place is not noted yet, so it cannot be its own partner.",
        10: "Note the price only after the question. Placed before line 7, a single 5 would pair with itself.",
        14: "Each price travels together with its place. Sorting bare prices would destroy the answer to “which places?”.",
        17: "`lo < hi` is the ban on using one entry twice. Two equal prices are still allowed, because they are two entries.",
        19: "Even with the largest partner the sum is too small, so the left entry is useless and can go.",
        23: "Print the stored places, not `lo` and `hi`. Those are positions in the sorted list.",
    },
    predict=("Target 10, prices 5 and 3. Does the lookup find a pair?",
             "No. At the 5 it needs another 5, and nothing has been noted yet. One 5 cannot be used twice."),
    blanks=[(6, "target - price", "Which partner would complete the total?"), (7, "needed in noted", "Have I passed the partner already?"),
            (17, "lo < hi", "The two ends must be different entries.")],
    mistake=(r"""
    target = int(input())
    prices = list(map(int, input().split()))

    noted = {}
    for place, price in enumerate(prices, 1):
        noted[price] = place
        needed = target - price
        if needed in noted:
            print("lookup: places", noted[needed], "and", place)
            break
    else:
        print("lookup: no pair")

    order = sorted(prices)
    print("sorted:", *order)
    lo, hi = 0, len(order) - 1
    while lo < hi and order[lo] + order[hi] != target:
        if order[lo] + order[hi] < target:
            lo += 1
        else:
            hi -= 1
    if lo < hi:
        print("sorted: places", lo + 1, "and", hi + 1)
    else:
        print("sorted: no pair")
    """, "The lookup answers “places 1 and 1”: the first 5 found itself. The sorted part answers “places 1 and 4”. On the shelf these cost 5 and 2, which is 7.",
             "Ask before you note the current price. Sort pairs (price, place) and print the stored places."),
    checks=[
        ("Prices 4, 4 and target 8. What is the right answer?", ["no pair, equal prices are banned", "places 1 and 2", "places 1 and 1"], 1,
         "The ban is about using the same *place* twice. Two different places may hold equal prices."),
        ("You sort the bare prices 9, 1, 6 and find 1 and 6 at sorted positions 1 and 2. Which places were they on the shelf?",
         ["1 and 2", "2 and 3", "You always know from the sorted list"], 1,
         "On the shelf 1 is at place 2 and 6 at place 3. The sorted list no longer knows this, unless you carried the places along."),
        ("You put all prices into a set and count x with target − x in the set. What goes wrong for 5, 5, 5 and target 10?",
         ["Nothing, there are three pairs and it finds three", "The set keeps one 5, so the three pairs of places are lost", "It crashes"], 1,
         "A set merges duplicates. The places (1,2), (1,3) and (2,3) all vanish into one value."),
        ("n is 500 and you need one pair. Which statement is fair?",
         ["Two loops are good enough", "Only the lookup is acceptable", "You must sort first"], 0,
         "About 125,000 steps. Use the direct solution and compare a faster one with it."),
    ],
    exit="B03-E07", transfer="B03-E19",
    card=("You look for two different places with a given sum and want to sort first. What must you carry along, and how does the ban on using one place twice look afterwards?",
          "Carry the original place with each value. The ban becomes `lo < hi`: two different entries, which may hold equal values."),
    prereqs=["B03-L01", "B03-L02", "B02-L04"],
    glossary={"complement": "the value still missing to reach the target"},
)

lesson(
    id="B03-L08", title="Who is next: the newest or the oldest", skill="stack-queue", minutes=16,
    objective="Decide whether a process needs the most recent or the oldest waiting item, and implement it with a stack or a queue without hidden costs.",
    retrieve=("Which list operations contain a hidden loop?",
              "For example `x in a_list`, `list.count`, slicing and `list.pop(0)`: they walk through or move elements."),
    first="""
    Plates are washed and piled up. You put a clean plate on top, and the next person takes one from the top. The plate that came last leaves first. That is a **stack**.

    At a bakery people stand in line. Newcomers go to the end and the person at the front is served. Whoever came first leaves first. That is a **queue**.

    Both only store things and hand them back. The single difference is *which* item comes out. If you undo typing, you want the last action: a stack. If you serve customers, you want the first: a queue.

    In the kitchen you could pull a plate out of the middle. A stack does not offer that, and this is a strength: with fewer possible moves there is less to reason about.
    """,
    build="""
    **Input:** a line of events. A name means “this item arrives”, `next` means “hand one out”. **Output:** what a stack and what a queue would give each time.

    Events: a, b, next, c, next, next, next.

    | Event | stack before | stack gives | queue before | queue gives |
    |---|---|---|---|---|
    | next | a b | b | a b | a |
    | next (after c) | a c | c | b c | b |
    | next | a | a | c | c |
    | next | empty | nothing | empty | nothing |

    **Invariant:** both hold exactly the items that arrived and were not handed out yet, in order of arrival. The stack takes from the right end, the queue from the left end.

    1. On arrival, append the item at the right end.
    2. On `next`, first check that something is there.
    3. Stack: remove at the right end. Queue: remove at the left end.

    Step 2 is not optional. An empty structure is a normal situation, not an exception.
    """,
    reason="""
    **Correct:** items are always added on the right, so the order from left to right is the order of arrival. The right end is therefore the newest item and the left end the oldest.

    **Direct solution for a queue:** a Python list with `pop(0)`. The result is right, but each call moves all remaining items one place to the left. For 1,000 items nobody notices. Emptying a list of 200,000 items this way took about 2.6 seconds on this Mac, and 3 milliseconds with `collections.deque`. So for small queues either is fine. For large ones use `deque`, or keep a list and move a start position forward.

    **Cost:** `append` and `pop()` on a list and `append` and `popleft()` on a deque take O(1) on average. Over n events that is O(n) in total, because each item enters once and leaves at most once.

    **How to choose:** ask which waiting item the next step needs. Brackets, undo and nested tasks need the newest. Fair service and “nearest first” exploration need the oldest.

    **Languages:** a C++ `std::stack` separates `top()` from `pop()`, and `pop()` returns nothing. Calling either on an empty stack is undefined behaviour. Rust's `Vec::pop` returns an `Option`, so the empty case is visible in the type. Python raises an IndexError. For queues use `std::queue` or `std::deque` in C++ and `VecDeque` in Rust.
    """,
    code=r"""
    from collections import deque

    stack = []
    queue = deque()
    for event in input().split():
        if event == "next":
            newest = stack.pop() if stack else "nothing"
            oldest = queue.popleft() if queue else "nothing"
            print("stack gives", newest, "| queue gives", oldest)
        else:
            stack.append(event)
            queue.append(event)
    print("still waiting:", len(stack), "and", len(queue))
    """,
    stdin="a b next c next next next\n",
    lines={
        4: "A deque is quick at both ends. A plain list is quick only at the right end.",
        7: "`pop()` removes at the right end: the newest item. The check for an empty stack prevents an IndexError.",
        8: "`popleft()` removes at the left end: the oldest item.",
        11: "Both structures are filled in the same way. Only the removal differs.",
    },
    predict=("Items arrive as a, b, c. Then `next` twice. What do the stack and the queue give?",
             "The stack gives c, then b. The queue gives a, then b. Only the middle item agrees."),
    blanks=[(7, "stack.pop()", "Take the newest item."), (8, "queue.popleft()", "Take the oldest item."),
            (7, "if stack else \"nothing\"", "What if nobody is waiting?")],
    mistake=(r"""
    from collections import deque

    stack = []
    queue = deque()
    for event in input().split():
        if event == "next":
            newest = stack.pop() if stack else "nothing"
            oldest = queue.pop() if queue else "nothing"
            print("stack gives", newest, "| queue gives", oldest)
        else:
            stack.append(event)
            queue.append(event)
    print("still waiting:", len(stack), "and", len(queue))
    """, "Both columns are identical. The “queue” serves the person who arrived last.",
             "`pop()` always takes the right end, also on a deque. A queue needs `popleft()`."),
    checks=[
        ("A text editor should undo the latest change first. What do you store the changes in?", ["a stack", "a queue", "a set"], 0,
         "Undo needs the newest item. A set has no order at all."),
        ("A program handles at most 50 waiting jobs and uses `list.pop(0)`. Should you change it?",
         ["Yes, it is wrong", "Not for speed, 50 moves per call are nothing", "Yes, lists cannot be queues"], 1,
         "The result is right. The hidden loop matters when the queue holds many thousands of items."),
        ("What happens in C++ when you call `top()` on an empty `std::stack`?", ["It returns 0", "It throws an exception", "Undefined behaviour"], 2,
         "There is no check. Test `empty()` first. Rust and Python tell you about the problem."),
    ],
    exit="B03-E08",
    card=("How do you decide between a stack and a queue?",
          "Ask which waiting item comes next. The newest: stack (`append`, `pop`). The oldest: queue (`append`, `popleft` on a deque)."),
    prereqs=["B02-L01", "B02-L08"],
    glossary={"stack": "last in, first out", "queue": "first in, first out"},
)

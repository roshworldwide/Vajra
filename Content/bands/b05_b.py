import textwrap

from authoring import lesson


def _at(code, notes):
    """Map a snippet of a source line to its line number, so notes stay attached when code moves."""
    rows = textwrap.dedent(code).strip("\n").split("\n")
    return {next(i for i, r in enumerate(rows, 1) if key in r): why for key, why in notes.items()}


def _gap(code, *items):
    rows = textwrap.dedent(code).strip("\n").split("\n")
    return [(next(i for i, r in enumerate(rows, 1) if hide in r), hide, hint) for hide, hint in items]


_PREFIX = """
def count_exact(a, target):
    seen = {0: 1}
    prefix = count = 0
    for x in a:
        prefix += x
        count += seen.get(prefix - target, 0)
        seen[prefix] = seen.get(prefix, 0) + 1
    return count


def count_slowly(a, target):
    n = len(a)
    return sum(sum(a[i:j]) == target for i in range(n) for j in range(i + 1, n + 1))


for a, target in [([3, -2, 1], 2), ([1, -1, 1, -1], 0), ([2, 2, 2], 4), ([5], 0)]:
    print(a, "target", target, "->", count_exact(a, target), "check", count_slowly(a, target))
"""

lesson(
    id="B05-L05", title="Count exact sums with a memory of prefixes", skill="prefix-frequency", minutes=26,
    objective="Count all blocks of neighbours with an exact sum, even with negative values, by counting earlier prefix sums, and explain the role of the initial zero.",
    retrieve=("Why did the shrinking window miss the match in 3, −2, 1 with target 2?",
              "It dropped the 3 when the total was above 2. The later −2 would have brought the total back down."),
    first="""
    You note the height of a hiker after every hour: start 0, then +3, −2, +1. The heights are 0, 3, 1, 2.

    Question: during which stretch did the hiker gain exactly 2? A stretch goes from one note to a later note, and its gain is the difference. At the end the height is 2, so you need an earlier note with height 0. There is one: the start. The stretch is the whole hike.

    So at every note, look **back** and ask: "How many earlier notes are exactly 2 lower than this one?" You do not have to remember when they were written. A tally per height is enough.

    A height is a **prefix sum**: the total of everything so far. The hiker may go up and down freely. The tally does not mind, and that is why this method survives where the shrinking window failed. The first note, height 0 before any step, is easy to forget, and without it you miss every stretch that begins at the start.
    """,
    build="""
    **Input:** a list with any signs and a target. **Output:** the number of blocks of neighbours with exactly that sum.

    A block after position i up to position j has the sum prefix(j) − prefix(i). So for the current prefix p, count the earlier prefixes equal to p − target.

    List 3, −2, 1 with target 2:

    | value | prefix p | wanted: p − 2 | seen before | new matches |
    |---|---|---|---|---|
    | – | 0 | – | – | – |
    | 3 | 3 | 1 | 0 | 0 |
    | −2 | 1 | −1 | 0, 3 | 0 |
    | 1 | 2 | 0 | 0, 3, 1 | 1 |

    **Invariant:** before the lookup for position j, `seen` holds how often each prefix has occurred before j, including the empty prefix 0.

    1. Start with `seen = {0: 1}`: before anything is read, the total is 0 once.
    2. Add the next value to the prefix.
    3. Add the number of earlier prefixes equal to prefix − target.
    4. Only then record the current prefix.
    """,
    reason="""
    **Correct:** each block has exactly one start and one end. At its end, its start is one of the recorded prefixes, and the lookup counts it once. Nothing in this argument needs positive values.

    **The initial zero:** a block that begins at the first value has the empty prefix in front of it. Without `{0: 1}`, all these blocks are lost. For 3, −2, 1 that is the only match.

    **The order of steps 3 and 4:** with target 0, recording first would let the current prefix match itself. That would count an empty block at every position. The list 5 with target 0 must give 0, not 1.

    **Frequencies, not a set:** in 1, −1, 1, −1 the prefix 0 occurs three times. A set would remember it once and undercount.

    **Cost:** O(n) expected time and O(n) memory. The check of all blocks in the program adds from scratch and needs O(n³).

    **Alternative:** if all values are positive, the shrinking window needs only O(1) memory. If you want the *longest* block instead of the number, store the first position of each prefix instead of a tally.

    **Languages:** the count can reach n(n + 1)/2, so use 64 bits. Expected O(1) per lookup assumes that the hash function spreads the keys well. C++ `unordered_map` can be slowed down by hostile input, and `std::map` or sorting is a safe choice. Rust's `HashMap` is randomised by default.
    """,
    code=_PREFIX,
    lines=_at(_PREFIX, {
        "seen = {0: 1}": "The empty prefix. It represents the start of every block that begins at the first value.",
        "prefix += x": "The total of everything up to and including this value.",
        "count += seen.get": "Every earlier prefix equal to `prefix − target` is the start of one matching block.",
        "seen[prefix] =": "Record after counting. In the other order, target 0 would count empty blocks.",
        "return sum(sum(a[i:j])": "The slow judge tries every non-empty block. It has no idea about prefixes, so it is a fair check.",
        "for a, target in": "Signed values, repeated prefixes, overlapping blocks, and a case whose answer is 0.",
    }),
    predict=("For 1, −1, 1, −1 and target 0 the prefixes are 0, 1, 0, 1, 0. How many matching blocks are there?",
             "4. Three zeros give 3 pairs, and two ones give 1 pair."),
    blanks=_gap(_PREFIX, ("{0: 1}", "What total do you have before reading anything, and how often?"),
                ("prefix - target", "Which earlier total makes the difference equal to the target?"),
                ("seen.get(prefix, 0) + 1", "How often has this total occurred now?")),
    mistake=(_PREFIX.replace("seen = {0: 1}", "seen = {}"),
             "For 3, −2, 1 with target 2 it finds 0 instead of 1. Every block that begins at the first value is missing.",
             "Start with the empty prefix: `seen = {0: 1}`."),
    checks=[
        ("The current prefix is 7 and the target is −3. Which earlier prefix do you look up?", ["4", "10", "−10"], 1,
         "prefix − target = 7 − (−3) = 10. A fall from 10 to 7 is a block with sum −3."),
        ("What goes wrong if you record the prefix before the lookup?", ["Blocks that begin at the first value are lost", "Nothing, the order is free", "With target 0, an empty block is counted at every position"], 2,
         "The current prefix differs from itself by 0. Only target 0 reveals this fault."),
        ("Why is a set of prefixes not enough for counting?", ["The same prefix can occur several times, and each time starts a different block", "Sets cannot hold negative numbers", "Sets are too slow"], 0,
         "A set answers whether a match exists. The number of matches needs the number of occurrences."),
    ],
    exit="B05-E05", transfer="B05-E21",
    card=("Counting blocks with exact sum T: what is in the dictionary before you read the first value, and why?",
          "`{0: 1}`. The empty prefix is the starting point of every block that begins at the first value."),
    prereqs=("B03-L01", "B03-L05", "B04-L03"),
    glossary={"prefix sum": "the total of all values from the beginning up to a position", "frequency": "how often a value has occurred"},
)

_ANSWER = """
sticks = [7, 5, 9]


def pieces(length):
    return sum(s // length for s in sticks)


def longest_piece(need):
    lo, hi = 0, max(sticks) + 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if pieces(mid) >= need:
            lo = mid
        else:
            hi = mid
    return lo


print("pieces by length:", {length: pieces(length) for length in range(1, 10)})
for need in (3, 4, 10, 22):
    print("need", need, "-> longest piece", longest_piece(need))


def first_yes(check):
    lo, hi = 1, 12
    while lo < hi:
        mid = (lo + hi) // 2
        if check(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def ferry_at(t):
    return t >= 3 and t % 4 == 0


def ferry_by(t):
    return any(ferry_at(s) for s in range(1, t + 1))


for check in (ferry_at, ferry_by):
    pattern = "".join("Y" if check(t) else "n" for t in range(1, 13))
    print(check.__name__, pattern, "halving says", first_yes(check), "scan says", pattern.index("Y") + 1)
"""

lesson(
    id="B05-L06", title="Guess the answer, then check it", skill="search-on-answer", minutes=26,
    objective="Turn a question about the best value into a yes-or-no check, prove that the check switches only once, and only then search the value by halving.",
    retrieve=("What must be true about a yes-or-no test before you may halve the range?",
              "It must be monotone. Once the answer has switched, it never switches back."),
    first="""
    You have three sticks of length 7, 5 and 9. You want 4 pieces of equal whole length, cut from these sticks. Pieces cannot be glued. How long can they be?

    Finding the length directly is awkward. **Checking** a length is easy. Length 4? The sticks give 1 + 1 + 2 = 4 pieces. That works. Length 5? They give 1 + 1 + 1 = 3. Too few.

    Now notice: if length 4 works, then 3, 2 and 1 work too, because shorter pieces are never harder to get. If 5 fails, then 6, 7, … fail as well. There is one border, and you can halve your way to it.

    This is **search on the answer**: you search among possible answers, not among the input data. It works because "shorter is easier" is true here. Some checks have no such rule. You will meet one below.
    """,
    build="""
    **Input:** the sticks and the number of pieces needed. **Output:** the greatest whole length that works, or 0.

    Check: `pieces(L)` is the sum of `stick // L`. Is it at least 4?

    | L | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
    |---|---|---|---|---|---|---|---|
    | pieces | 21 | 9 | 6 | 4 | 3 | 2 | 2 |
    | enough? | yes | yes | yes | yes | no | no | no |

    We want the **last yes**. Keep `lo` on a yes and `hi` on a no:

    | lo | hi | mid | enough? |
    |---|---|---|---|
    | 0 | 10 | 5 | no |
    | 0 | 5 | 2 | yes |
    | 2 | 5 | 3 | yes |
    | 3 | 5 | 4 | yes |
    | 4 | 5 | stop | |

    **Invariant:** `lo` works, or is 0. `hi` does not work.

    1. State the check for a fixed candidate.
    2. Prove that it switches only once.
    3. Choose borders that are certain: one that works, one that cannot.
    4. Halve until they are neighbours. For the last yes the answer is `lo`, for the first yes it is `hi`.
    """,
    reason="""
    **Monotone:** `stick // L` never increases when L grows, so the sum never increases. The check goes from yes to no once. This one sentence is the licence for everything else.

    **Correct:** the borders keep their promise in every turn. When they are neighbours, lo works and lo + 1 does not. So lo is the greatest.

    **Terminates:** while hi − lo > 1, mid lies strictly between them, so the range shrinks.

    **Cost:** O(n log M) for n sticks of length up to M. With M = 10⁹ that is about 30 checks instead of a billion.

    **Counterexample, a check that is not monotone:** a ferry leaves at minutes 4, 8 and 12. You reach the pier at minute 3. When does your ferry leave? The check "a ferry leaves **at** minute t" gives no, no, no, yes, no, no, no, yes, … Halving over 1 to 12 tests 6, 9 and 11, hears no three times, and answers 12. The right answer is 4. A no at minute 6 said nothing about minutes 1 to 5.

    **The repair is a better question:** "has a ferry for me left **by** minute t?" Once that is a yes, it stays a yes. Same ferry, same halving, right answer. When a check flips back and forth, first look for an "at least" or "by now" version of it.

    **Alternative:** if no monotone version exists, list the candidates cleverly instead of halving. Exercise B05-E11 has such a case.

    **Languages:** choose `hi` with care in C++ and Rust. A generous border such as 10¹⁸ can overflow inside the check, even though the search itself is fine.
    """,
    code=_ANSWER,
    lines=_at(_ANSWER, {
        "return sum(s // length": "The check in one line. Each stick is cut on its own, and leftovers are lost.",
        "lo, hi = 0, max(sticks) + 1": "Certain borders: 0 stands for “nothing works”, and a piece longer than every stick is impossible.",
        "while hi - lo > 1": "Stop when the borders are neighbours. This form never tests length 0, which would divide by zero.",
        "if pieces(mid) >= need": "The question is always the same: does this candidate work?",
        "return lo": "The last yes. For a search for the first yes you would return hi.",
        "return t >= 3 and t % 4": "True only at the departures themselves, so the answers flip back to no. Halving is not allowed here.",
        "return any(ferry_at(s)": "“By minute t” collects everything so far. Once it is true, it stays true.",
        "pattern = \"\".join": "Print the pattern of Y and n for a small case before you trust a search. One switch is fine, several are not.",
    }),
    predict=("You need 10 pieces. The table shows 9 pieces for length 2 and 21 for length 1. What is the answer?",
             "1. Length 2 gives only 9 pieces, so it fails, and length 1 is the last yes."),
    blanks=_gap(_ANSWER, ("s // length", "How many pieces does one stick give?"),
                ("hi - lo > 1", "When is there still an untested length between the borders?"),
                ("pieces(mid) >= need", "What does it mean that a length works?")),
    mistake=(_ANSWER.replace("return sum(s // length for s in sticks)", "return sum(sticks) // length"),
             "For 4 pieces it answers 5, because 21 // 5 = 4. But from 7, 5 and 9 you can cut only three pieces of length 5.",
             "Check the real rule: each stick is cut separately. A wrong check gives a confident wrong answer, however good the search is."),
    checks=[
        ("“The smallest speed at which the trip takes at most 5 hours.” Which border do you return?", ["The last yes", "The first yes", "The middle"], 1,
         "Higher speeds are easier, so the answers go no, no, yes, yes. The smallest speed is the first yes."),
        ("How do you show that a check is monotone?", ["Test it on two examples", "Sort the input", "Argue that if a value works, every easier value works as well"], 2,
         "Examples can agree by luck. The argument has to cover all values."),
        ("Your check is wrong for one value in a million. What can happen?", ["The search may end far from the right answer", "The result is wrong by at most 1", "Nothing, halving corrects it"], 0,
         "One wrong answer can send the search into the wrong half, and it never returns."),
    ],
    exit="B05-E06",
    card=("Before you halve over possible answers, which sentence must you be able to prove?",
          "“If value x works, then every value on the easier side works too.” Without it, a no tells you nothing about the other half."),
    prereqs=("B04-L05",),
    glossary={"predicate": "a yes-or-no question about one candidate", "search on the answer": "halving over possible results instead of over the data"},
)

_BITS = """
def show(mask):
    return f"{mask:05b}"


LAMPS = "ABCDE"
mask = 0
mask |= 1 << 1
mask |= 1 << 3
print("B and D on:   ", show(mask), mask)
print("is D on?      ", (mask >> 3) & 1 == 1)
mask ^= 1 << 0
print("toggle A:     ", show(mask), mask)
mask &= ~(1 << 4)
print("switch E off: ", show(mask), mask)
print("names:        ", [LAMPS[i] for i in range(5) if mask >> i & 1])
other = 0b00110
print("in both:      ", show(mask & other))
print("in either:    ", show(mask | other))
print("in one only:  ", show(mask ^ other))
print("how many on:  ", mask.bit_count())
print("lowest one:   ", show(mask & -mask))
print("without it:   ", show(mask & (mask - 1)))
"""

lesson(
    id="B05-L07", title="A row of switches in one number", skill="bit-operations", minutes=22,
    objective="Represent a small set as the bits of an integer and use shifts, and, or, exclusive or and complement to test, add, remove and compare members.",
    retrieve=("Write 10 as a sum of different powers of two.", "10 = 8 + 2. In binary that is 1010."),
    first="""
    Five lamps, A to E, each on or off. You could keep five separate variables. Or you write one row of digits: 01010. Read from the **right**: A is 0, B is 1, C is 0, D is 1, E is 0. So B and D are on.

    The computer already stores numbers like that. 01010 in binary is the number 10. One integer holds the whole row, and one operation can act on all lamps at once.

    One digit of this row is a **bit**. A number used as a row of switches is a **mask**.

    Position 0 is on the right, because it is worth 1. That is the opposite of how we index lists, where position 0 is on the left. And lamps are only on or off, while the number 10 can also be added, compared and used as a dictionary key.
    """,
    build="""
    **Input:** a mask and a position i. **Tool:** `1 << i` is the number with only bit i set.

    - Is i in the set? `mask >> i & 1` moves bit i to the right end and hides the others.
    - Put i in: `mask | 1 << i`. With or, the bit becomes 1 or stays 1.
    - Take i out: `mask & ~(1 << i)`. And with 0 clears, and with 1 keeps.
    - Flip i: `mask ^ 1 << i`. Exclusive or with 1 turns the bit around.

    Start with 00000:

    | step | mask | number |
    |---|---|---|
    | put B in (bit 1) | 00010 | 2 |
    | put D in (bit 3) | 01010 | 10 |
    | flip A (bit 0) | 01011 | 11 |
    | take E out (bit 4) | 01011 | 11, it was already out |

    **Invariant:** bit i of the mask is 1 exactly when element i is in the set.

    For two whole sets, `a & b` is what they share, `a | b` is everything in at least one, and `a ^ b` is what belongs to exactly one. "All of `need` is in `mask`" is `mask & need == need` in Python.
    """,
    reason="""
    **Why each operation is right:** the operators work on every position separately, without carrying. So it is enough to check one position: `x | 1 = 1`, `x & 0 = 0`, `x & 1 = x`, `x ^ 1` is the opposite of x, and `x ^ 0 = x`.

    **Two useful tricks.** `mask & (mask − 1)` removes the lowest 1: subtracting 1 turns that 1 into 0 and the zeros below it into ones, and `&` then clears them. `mask & −mask` keeps only the lowest 1.

    **Cost:** one machine step for up to 64 elements. A comparison of two sets of 30 elements costs one `&` instead of up to 30 lookups.

    **Edge case:** flipping is not removing. `mask ^ (1 << 4)` switches E **on** if it was off. Use `& ~` when you mean "off, whatever it was".

    **Alternative:** a Python set is easier to read and has no limit on its values. Masks pay off when the universe is small, up to about 60 elements, and when you compare or enumerate many sets.

    **Languages, a real trap:** in C++, `==` binds more tightly than `&`, so `mask & need == need` means `mask & (need == need)`. Write `(mask & need) == need`. Python and Rust evaluate `&` first. In C++, `1 << 40` overflows an `int`: write `1LL << 40`. In Rust, a shift by the full width panics in a debug build, so use `1_u64 << i` with i below 64.
    """,
    code=_BITS,
    lines=_at(_BITS, {
        "mask |= 1 << 1": "`1 << 1` is 00010. Or puts B in and leaves everything else alone.",
        "(mask >> 3) & 1": "Shift D to the right end, then hide all other bits with `& 1`.",
        "mask ^= 1 << 0": "Exclusive or flips. A was off, so it is on now. Running this line twice would undo it.",
        "mask &= ~(1 << 4)": "`~(1 << 4)` has a 1 everywhere except at bit 4. E was off already and stays off.",
        "[LAMPS[i] for i in range(5)": "From the mask back to names. Bit i belongs to letter i, counted from the right.",
        "mask & -mask": "Isolates the lowest 1. You can use it to walk through the members one by one.",
        "mask & (mask - 1)": "Removes the lowest 1. Repeating this until 0 takes one step per member.",
    }),
    predict=("mask is 01011 and other is 00110. What is `mask ^ other`, and what does it mean?",
             "01101. Lamps A, C and D are on in exactly one of the two rows."),
    blanks=_gap(_BITS, ("(mask >> 3) & 1", "How do you look at bit 3 alone?"),
                ("mask ^= 1 << 0", "Which operator turns 0 into 1 and 1 into 0?"),
                ("~(1 << 4)", "Which number has a 0 only at position 4?")),
    mistake=(_BITS.replace("mask &= ~(1 << 4)", "mask ^= 1 << 4"),
             "“Switch E off” switches E on: the mask becomes 11011, or 27. E was off before, and exclusive or flips it.",
             "Use `mask &= ~(1 << 4)`. It gives “off” no matter what the state was."),
    checks=[
        ("Which expression is true exactly when every bit of `need` is set in `mask`?", ["mask & need != 0", "mask | need == need", "mask & need == need"], 2,
         "The first is true as soon as one bit is shared. The second says that mask has no bits outside need."),
        ("What is `1 << 5`?", ["5", "32", "10"], 1, "A 1 followed by five zeros in binary: 100000 is 32."),
        ("You apply `mask ^= key` twice with the same key. What is the result?", ["The original mask", "0", "key"], 0,
         "Each bit is flipped twice or not at all."),
    ],
    exit="B05-E07",
    card=("How do you switch bit i off without knowing its current state, and why is `^` wrong?",
          "`mask & ~(1 << i)`. Exclusive or flips, so it would switch the bit on if it was off."),
    prereqs=("B02-L05", "B03-L02"),
    glossary={"bit": "one binary digit", "mask": "an integer whose bits are used as a row of yes-or-no switches"},
)

_BACK = """
def exact_choices(prices, budget):
    prices = sorted(prices)
    found, chosen = [], []
    visited = 0

    def extend(start, left):
        nonlocal visited
        visited += 1
        if left == 0:
            found.append(chosen[:])
            return
        for i in range(start, len(prices)):
            if prices[i] > left:
                break
            chosen.append(prices[i])
            extend(i + 1, left - prices[i])
            chosen.pop()

    extend(0, budget)
    return found, visited


found, visited = exact_choices([6, 2, 5, 3, 7, 9], 10)
for menu in found:
    print(menu, "sum", sum(menu))
print("choices found:", len(found))
print("states visited:", visited, "of", 2 ** 6, "subsets")
"""

lesson(
    id="B05-L08", title="Try, go deeper, take it back", skill="backtracking", minutes=26,
    objective="Enumerate all solutions by extending a partial choice, undoing each step afterwards, and cutting off branches that cannot succeed.",
    retrieve=("A recursive call returns. What has happened to a list that the function changed without copying it?",
              "It keeps the changes. All calls share the same list unless someone makes a copy."),
    first="""
    A snack bar sells items for 2, 3, 5, 6, 7 and 9. You want to spend exactly 10, with each item at most once. Which choices are possible?

    Walk through it like a maze. Take 2, and 8 is left. Take 3 as well, and 5 is left. Take 5: exactly 0 left. Write down 2, 3, 5. Now **put the 5 back** and look at the next door: 6 is more than the 5 you have left, so all doors after it are closed too. Put the 3 back. Try 2 and 5 …

    You always do the same three things: take something, explore everything that follows, put it back. This is **backtracking**.

    In a real maze you leave footprints. Here the opposite is needed: after coming back, the basket must look exactly as it did before. Whatever you forget to put back spoils every later attempt.
    """,
    build="""
    **Input:** different prices and a budget. **Output:** all choices with exactly that sum.

    Sorted prices 2, 3, 5, 6, 7, 9 and budget 10. The beginning of the walk:

    | chosen | left | what happens |
    |---|---|---|
    | – | 10 | try 2 |
    | 2 | 8 | try 3 |
    | 2, 3 | 5 | try 5 |
    | 2, 3, 5 | 0 | record, return |
    | 2, 3 | 5 | 6 is too expensive, stop here, return |
    | 2 | 8 | try 5 |
    | 2, 5 | 3 | 6 is too expensive, return |

    **Invariant:** on entry to `extend(start, left)`, `chosen` holds a selection with sum budget − left, using only items before `start`. On return, `chosen` is the same as on entry.

    1. If nothing is left to spend, record a **copy** of the choice.
    2. For each later item: if it is too expensive, stop the loop, because the rest is even more expensive.
    3. Otherwise add it, solve the rest from the next item on, and remove it.

    Passing `i + 1` keeps the items in increasing order. That is how each choice appears only once.
    """,
    reason="""
    **Complete:** take any valid choice and sort it. At each level the loop offers its next item, and no cut removes it, because the rest of a valid choice never exceeds what is left. So it is found.

    **No duplicates:** items are added in increasing order of position, so there is one path per choice.

    **Terminates:** `start` grows with each level, so the depth is at most n.

    **Cost:** without cuts, there are 2ⁿ subsets. Cuts do not change the worst case, but they often remove most of the tree. Here the program visits far fewer than 64 states. For n = 20 a full enumeration is about a million, for n = 40 about a trillion. Look at n before you choose this method.

    **Why the cut is safe:** the prices are sorted and positive. If one item is too expensive, all later ones are as well. With negative prices this argument is false, and the cut would lose solutions.

    **Edge case:** `found.append(chosen)` stores the *same* list each time. After the walk it is empty, so every recorded solution looks empty. Copy it.

    **Alternative:** if you need only the *number* of choices and the budget is small, a table over the budget is much faster. That is lesson B06-L04. Backtracking is right when you need the choices themselves, or when the rules are too irregular for a table.

    **Languages:** in C++ pass the vector by reference and undo with `pop_back`. In Rust pass `&mut Vec`, and record with `clone()`. The compiler will not let you store the borrowed list by accident.
    """,
    code=_BACK,
    lines=_at(_BACK, {
        "prices = sorted(prices)": "Order makes the cut below valid: after the first item that is too expensive, all others are too.",
        "found.append(chosen[:])": "A copy. `chosen` will be changed again a moment later.",
        "for i in range(start": "Only later items. Starting at 0 every time would find 2, 3, 5 in all six orders.",
        "if prices[i] > left": "The cut. `break`, not `continue`, because the following prices are at least as large.",
        "extend(i + 1": "Explore everything that contains the current choice. `i + 1` means that each item is used at most once.",
        "chosen.pop()": "Put it back. This line restores the state that the next turn of the loop relies on.",
    }),
    predict=("The first solution found is 2, 3, 5. After recording it, how many items are removed before the next item is added?",
             "Two. The 5 is removed, no other item fits next to 2 and 3, then the 3 is removed, and 5 is tried next to 2."),
    blanks=_gap(_BACK, ("chosen[:]", "Why is storing the list itself not enough?"),
                ("prices[i] > left", "When are this item and all later ones hopeless?"),
                ("chosen.pop()", "What must happen after the deeper search returns?")),
    mistake=(_BACK.replace("            chosen.pop()\n", ""),
             "The first line, 2, 3, 5, is right. The second line should be 3, 7 but shows ten items with sum 49: everything that earlier attempts left in the basket.",
             "Pair every change with its undo, directly after the recursive call."),
    checks=[
        ("Why is the choice copied when it is recorded?", ["Copies are faster", "The same list keeps changing during the search", "Python cannot store lists in lists"], 1,
         "Without a copy, all entries of `found` are the same list, which is empty at the end."),
        ("The cut uses `break`. When would `break` be wrong?", ["If the prices were not sorted", "If the budget were even", "If there were only one solution"], 0,
         "In an unsorted list a cheaper item may still follow. Then you need `continue`."),
        ("Each item may now be used any number of times. What changes in the recursive call?", ["left stays the same", "chosen.pop() is removed", "extend(i, …) instead of extend(i + 1, …)"], 2,
         "Starting again at i allows the same item once more and still keeps the order."),
    ],
    exit="B05-E08",
    card=("What are the three steps inside a backtracking loop?",
          "Apply a choice, explore everything that follows, undo the choice. On return, the state equals the state on entry."),
    prereqs=("B05-L02", "B05-L03"),
    glossary={"backtracking": "building a solution step by step and undoing steps to try the alternatives", "pruning": "skipping branches that cannot lead to a solution"},
)

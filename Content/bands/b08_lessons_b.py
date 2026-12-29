from authoring import lesson

lesson(
    id="B08-L05", title="Search each half, then join", skill="meet-in-the-middle", minutes=26,
    objective="Turn a search over 2ⁿ choices into two lists of 2ⁿᐟ² partial results that are joined by sorting or lookup, and recognise when a problem can be split like that.",
    retrieve=("A sorted list holds many numbers. How do you find the largest one that is at most x, and what does it cost?",
              "`bisect_right(list, x) − 1` is its position, found in O(log n). If the position is −1 there is none."),
    first="""
    Six crates weigh 23, 31, 29, 44, 53 and 38 kg. A lift carries 100 kg. Which load comes closest without going over?

    There are 2⁶ = 64 loads. Trying them all is fine. With 36 crates there are 69 billion, and it is not.

    Split the crates into two halves. The first three give 8 partial loads: 0, 23, 29, 31, 52, 54, 60 and 83. The last three give 8 more: 0, 38, 44, 53, 82, 91, 97 and 135. Every full load is one entry of the first list plus one of the second.

    Now take 60 from the first list. There is room for 40 more. In the *sorted* second list the best partner is 38, giving 98. One lookup replaced eight additions. For 36 crates each list has 262,144 entries, which is small.
    """,
    build="""
    **Input:** weights and a limit. **Output:** the largest total that is at most the limit. The empty load counts as 0.

    1. Cut the list in half.
    2. Build all subset sums of each half. Start with [0]. For each weight x, append every existing sum plus x.
    3. Sort the second list.
    4. For each sum s of the first list with s ≤ limit, look up the largest partner that is at most limit − s.
    5. Keep the best s + partner.

    | first half s | room | best partner | total |
    |---|---|---|---|
    | 0 | 100 | 97 | 97 |
    | 23 | 77 | 53 | 76 |
    | 29 | 71 | 53 | 82 |
    | 31 | 69 | 53 | 84 |
    | 52 | 48 | 44 | 96 |
    | 54 | 46 | 44 | **98** |
    | 60 | 40 | 38 | **98** |
    | 83 | 17 | 0 | 83 |

    **Invariant of step 2:** after handling some of the weights, the list holds one sum for each subset of those weights, including the empty one. Each new weight doubles the list.
    """,
    reason="""
    **Correct:** a subset of all crates is a subset of the first half together with a subset of the second half, in exactly one way. For a fixed first part the best second part is the largest that still fits. Trying every first part therefore covers every subset.

    **Cost:** for halves of size h the lists have 2ʰ entries. Sorting costs 2ʰ·h, and so do all lookups. For n = 36 this is about 10 million basic steps instead of 6.9·10¹⁰. Memory is 2ʰ numbers. That is often the real limit: n = 50 would need 2²⁵ = 33 million sums per half.

    **Without log factor:** the sums can be generated in sorted order by merging, and two pointers replace the lookups, one going up and one going down.

    **When it applies:** the choice must split into two independent parts, and the condition on the whole must become a *question to a sorted list or a dictionary*: “at most limit − s”, “exactly target − s”, “same key”. It works for XOR, for vectors and for counting too.

    **Dynamic programming instead:** if the weights are small, a table over the sums costs n·limit. With weights near 10¹⁵ only the halves work.

    **Counting needs care.** The empty subset is one of the 2ⁿ choices. If the task says “at least one crate”, remove the pair (empty, empty) and nothing else. Other subsets may also have sum 0 when weights can be negative.

    **Languages:** 36 weights of 10¹⁵ add up to 3.6·10¹⁶, which fits in 64 bits. In C++ call `reserve(1 << h)` before filling the list. Appending to a vector while iterating over it invalidates the iterators.
    """,
    code="""
    from bisect import bisect_right

    def subset_sums(part):
        sums = [0]
        for x in part:
            sums += [s + x for s in sums]
        return sums

    def fullest(weights, limit):
        half = len(weights) // 2
        left = subset_sums(weights[:half])
        right = sorted(subset_sums(weights[half:]))
        best = 0
        for s in left:
            if s <= limit:
                partner = right[bisect_right(right, limit - s) - 1]
                best = max(best, s + partner)
        return best, len(left), len(right)

    best, a, b = fullest([23, 31, 29, 44, 53, 38], 100)
    print(f"best load {best} kg, using lists of {a} and {b} sums")
    """,
    lines={
        4: "The empty choice is a choice. Without the 0, every load would be forced to use both halves.",
        6: "The new list is built completely before it is appended. So x is used at most once per subset.",
        12: "Only one side has to be sorted, the one that is searched.",
        15: "If s alone is too heavy, no partner helps. The test also keeps the lookup position from becoming −1, because right[0] is 0.",
        16: "Largest partner that still fits. `bisect_left` would miss a partner that fits exactly.",
    },
    predict=("The limit drops to 97. Which load is the best now?",
             "97 kg, from 44 + 53. The first half contributes nothing, so its partial sum is 0."),
    blanks=[(4, "[0]", "Which subset exists before any weight is handled?"), (6, "[s + x for s in sums]", "Which new sums does the weight x create?"),
            (16, "limit - s", "How much room is left for the partner?")],
    mistake=("""
    from bisect import bisect_right

    def subset_sums(part):
        sums = [0]
        for x in part:
            sums += [s + x for s in sums]
        return sums

    def fullest(weights, limit):
        half = len(weights) // 2
        left = max(s for s in subset_sums(weights[:half]) if s <= limit)
        right = max(s for s in subset_sums(weights[half:]) if s <= limit - left)
        return left + right, 2 ** half, 2 ** (len(weights) - half)

    best, a, b = fullest([23, 31, 29, 44, 53, 38], 100)
    print(f"best load {best} kg, using lists of {a} and {b} sums")
    """, "It reports 83 kg. The first half is filled as well as possible on its own, and then nothing from the second half fits any more.",
             "Try *every* sum of the first half. The best whole does not consist of the best halves."),
    checks=[
        ("How many subset sums does each half have for n = 40?", ["about 1,600", "about 1 million", "about 1 trillion"], 1,
         "2²⁰ = 1,048,576."),
        ("You need the number of subsets with sum exactly T. What do you store for the second half?", ["The largest sum", "A dictionary from sum to how many subsets have it", "Only whether a sum occurs"], 1,
         "Several subsets may share a sum, and each of them forms its own pair with the first half."),
        ("Weights may be negative. Which line breaks?", ["`sums = [0]`", "`if s <= limit`", "`sorted(...)`"], 1,
         "A sum above the limit can still be repaired by a negative partner. The test must go, and the lookup must handle position −1."),
    ],
    exit="B08-E05", transfer="B08-E20",
    card=("There are 36 yes/no choices and huge weights. How do you avoid 2³⁶ cases?",
          "List the 2¹⁸ results of each half, sort one list, and for each entry of the other look up the best partner."),
    prereqs=["B04-L05", "B05-L08"],
)

lesson(
    id="B08-L06", title="Add, subtract, add again", skill="inclusion-exclusion", minutes=26,
    objective="Count objects that satisfy at least one, none or exactly r of several conditions by summing over sets of conditions with suitable signs and weights.",
    retrieve=("When is a number divisible by both a and b?",
              "Exactly when it is divisible by their least common multiple, a·b / gcd(a, b). Not by a·b in general: 12 is divisible by 4 and 6 but not by 24."),
    first="""
    Between 1 and 100 there are 25 multiples of 4, 16 multiples of 6 and 10 multiples of 10. How many numbers are a multiple of at least one of them?

    25 + 16 + 10 = 51 is too much. The number 12 is a multiple of 4 and of 6 and was counted twice. So subtract the numbers that are in two groups: 8 multiples of 12, 5 of 20 and 3 of 30. That gives 51 − 16 = 35.

    Now look at 60. It was added three times, for 4, 6 and 10. Then it was subtracted three times, for 12, 20 and 30. It is no longer counted at all. So add it back: 36.

    That is the principle of **inclusion and exclusion**. Each overlap was counted wrongly by the step before, and the next step repairs it.
    """,
    build="""
    **Input:** N and a list of numbers a₁ … aₖ. **Output:** how many of 1 … N are divisible by at least one of them.

    For a set S of conditions, let hits(S) be the number of objects that satisfy *all* conditions in S, whatever they do with the others. Here hits(S) = N div lcm(S).

    at least one = Σ over nonempty S of (−1)^(|S|+1) · hits(S)

    | size of S | sets | hits | sum | sign | running total |
    |---|---|---|---|---|---|
    | 1 | 4; 6; 10 | 25, 16, 10 | 51 | + | 51 |
    | 2 | 12; 20; 30 | 8, 5, 3 | 16 | − | 35 |
    | 3 | 60 | 1 | 1 | + | 36 |

    1. Go through all masks from 1 to 2ᵏ − 1.
    2. Build the lcm of the chosen numbers. Stop early when it exceeds N, because the hits are then 0.
    3. Add or subtract N div lcm depending on whether the size is odd or even.

    “None of the conditions” is N minus the result. This equals the same sum with the empty set included and all signs flipped.
    """,
    reason="""
    **Correct:** follow a single object that satisfies exactly t ≥ 1 conditions. It is counted in hits(S) for each nonempty S inside its t conditions. There are C(t, s) such sets of size s, so its total weight is C(t,1) − C(t,2) + C(t,3) − … . Because (1 − 1)ᵗ = 0, this alternating sum is exactly 1. An object with t = 0 is never counted. So every object that should count contributes 1.

    **Other questions, other weights.** The same argument tells you which weights to use. If size s gets the weight wₛ, an object with t conditions is counted Σ C(t, s)·wₛ times. Choose the weights so that this is 1 for the t you want and 0 for all others.

    **Why it helps:** “satisfies all of these” is often easy to count, while “satisfies none” is hard. You exchange one hard count for 2ᵏ easy ones.

    **Cost:** 2ᵏ sets. For k = 20 that is a million lcm steps. When hits(S) depends only on the *size* of S, group the sets: C(k, s) · hits(s), and only k + 1 terms remain. That handles k = 10⁶.

    **Edge cases:** equal numbers in the list are fine, since the lcm of 6 and 6 is 6 and the signs cancel. Using a product instead of the lcm gives a wrong result as soon as two numbers share a factor.

    **Languages:** Python integers never overflow. In C++ the lcm of numbers up to 10¹⁸ can pass 2⁶³. Compare `a / g > N / b` before multiplying. In Rust `checked_mul` says the same thing directly. Under a modulus, a subtraction can turn negative, so add the modulus before reducing in C++ and Rust.
    """,
    code="""
    from math import lcm

    def at_least_one(limit, numbers):
        k = len(numbers)
        by_size = [0] * (k + 1)
        for mask in range(1, 1 << k):
            common = 1
            for i in range(k):
                if mask >> i & 1:
                    common = lcm(common, numbers[i])
                    if common > limit:
                        break
            by_size[mask.bit_count()] += limit // common
        total = 0
        for size in range(1, k + 1):
            total += by_size[size] if size % 2 else -by_size[size]
            print(f"size {size}: {by_size[size]:3d} hits, running total {total}")
        return total

    answer = at_least_one(100, [4, 6, 10])
    direct = sum(any(x % a == 0 for a in (4, 6, 10)) for x in range(1, 101))
    print("formula", answer, "direct count", direct)
    """,
    lines={
        6: "Mask 0 is the empty set. It would count all numbers, and “at least one” does not want them.",
        7: "The lcm of no numbers is 1, because 1 divides everything.",
        11: "The lcm only grows, so no further number can bring a hit. In C++ this test also prevents overflow.",
        13: "Hits are collected per size only for display. The sign depends on nothing but the size.",
        16: "Odd sizes add, even sizes subtract. The first repair is a subtraction because pairs were counted twice.",
    },
    predict=("Add the number 12 to the list 4, 6, 10. How does the answer change?",
             "Not at all. Every multiple of 12 is already a multiple of 4. The new terms cancel each other."),
    blanks=[(10, "lcm(common, numbers[i])", "Which numbers are divisible by all chosen ones?"), (13, "limit // common", "How many multiples are there up to the limit?"),
            (16, "size % 2", "Which sizes are added?")],
    mistake=("""
    from math import prod

    def at_least_one(limit, numbers):
        k = len(numbers)
        by_size = [0] * (k + 1)
        for mask in range(1, 1 << k):
            common = prod(numbers[i] for i in range(k) if mask >> i & 1)
            by_size[mask.bit_count()] += limit // common
        total = 0
        for size in range(1, k + 1):
            total += by_size[size] if size % 2 else -by_size[size]
            print(f"size {size}: {by_size[size]:3d} hits, running total {total}")
        return total

    answer = at_least_one(100, [4, 6, 10])
    direct = sum(any(x % a == 0 for a in (4, 6, 10)) for x in range(1, 101))
    print("formula", answer, "direct count", direct)
    """, "The formula gives 44 and the direct count 36. The product 4 · 6 = 24 misses 12, 36, 60 and 84, which are multiples of both.",
             "“Divisible by all of them” means divisible by the least common multiple, not by the product."),
    checks=[
        ("An object satisfies exactly 4 conditions. How often is it counted after the sizes 1 and 2 (add, subtract)?", ["−2 times", "0 times", "1 time"], 0,
         "4 − 6 = −2. The sizes 3 and 4 add 4 and subtract 1, so it ends at 1."),
        ("There are 10⁶ conditions, and hits(S) depends only on |S|. How many terms do you need?", ["2 to the power 10⁶", "10⁶ + 1", "it is impossible"], 1,
         "All sets of the same size give the same number, so multiply it by C(k, s)."),
        ("You want the objects with none of the conditions. Which term do you add to the negated sum?", ["The number of all objects", "Zero", "The largest hits(S)"], 0,
         "The empty set demands nothing, so all objects satisfy it."),
    ],
    exit="B08-E06",
    card=("Why does alternating the signs count each object exactly once?",
          "An object with t ≥ 1 conditions is counted C(t,1) − C(t,2) + … times, and that is 1 because (1 − 1)ᵗ = 0."),
    prereqs=["B03-L04", "B06-L05"],
)

lesson(
    id="B08-L07", title="Count numbers without listing them", skill="digit-dp", minutes=28,
    objective="Count the integers up to a huge limit that have a digit property by choosing digits from the left and merging prefixes whose futures are identical.",
    retrieve=("Two numbers have the same number of digits. How do you compare them digit by digit?",
              "Go from the left. The first position where they differ decides. As long as all digits agree, neither is smaller."),
    first="""
    How many numbers from 0 to 352 have a digit sum that is a multiple of 7? You could check 353 numbers. For a limit with 18 digits you cannot.

    Choose the digits from the left, as if writing 000 to 352. If the first digit is 0, 1 or 2, the number is already smaller than 352. The other two digits are **free**: anything from 00 to 99.

    If the first digit is 3, you are still **tight**: the next digit may be at most 5. Choose 4 and you become free. Choose 5 and you stay tight, and the last digit may be at most 2.

    So there is only one tight prefix at each position, and everything else is free. For free prefixes only the digit sum so far matters, and even that only by its remainder. The prefixes 16 and 25 have the same future.
    """,
    build="""
    `ways(pos, rest, tight)` is the number of ways to choose the digits from position `pos` to the end, when the digit sum so far leaves the remainder `rest`.

    1. If all positions are filled, return 1 when `rest` is 0, and 0 otherwise.
    2. The largest allowed digit is the limit's digit if `tight`, else 9.
    3. For each allowed digit d, continue with `rest + d` modulo m. The new prefix is tight only if the old one was and d is the largest allowed digit.
    4. Add everything up. Store the result for this state.

    For the limit 352 and m = 7:

    | first digits | block | numbers with a digit sum divisible by 7 |
    |---|---|---|
    | 0 | 000–099 | 14 |
    | 1 | 100–199 | 13 |
    | 2 | 200–299 | 13 |
    | 30 to 34 | 300–349 | 8 |
    | 35 | 350–352 | 0 |

    The total is 48. The number 0 has digit sum 0 and is included.

    **Invariant:** `rest` and `tight` contain everything the remaining digits need to know about the prefix.
    """,
    reason="""
    **Correct:** every number from 0 to the limit, written with leading zeros, corresponds to exactly one sequence of choices. At the first position where it is smaller than the limit it becomes free and stays free. If it never becomes smaller, it is the limit itself, which the tight path counts.

    **Cost:** positions · m · 2 states with at most 10 choices each. For 18 digits and m = 100 that is 36,000 steps, instead of 10¹⁸ numbers.

    **Ranges:** the count for A … B is f(B) − f(A − 1). For A = 0 there is nothing to subtract. Treat that case separately, since −1 has no digits.

    **Leading zeros** are harmless for a digit sum. They are not harmless for “no digit repeats” or “contains a zero”: 007 is the number 7 and has no zero. Then add one more flag, `started`, that becomes true with the first nonzero digit. Decide on purpose what the number 0 itself should count as.

    **What belongs in the state:** ask what a future digit needs to know. The last digit? How many different digits so far? A remainder? Never store the prefix itself, or nothing merges.

    **Alternative:** a closed formula or a pattern, if there is one, is faster. The table always works and is easy to check: compare it with direct counting for all limits up to 1000.

    **Languages:** counts stay below 10¹⁸ + 1, which fits in 64 bits. In C++ and Rust use an array indexed by position, remainder and tight, filled with −1 for “not computed”. Python's `cache` does the same with a dictionary and more memory.
    """,
    code="""
    from functools import cache

    def count_up_to(limit, m):
        digits = [int(c) for c in str(limit)]

        @cache
        def ways(pos, rest, tight):
            if pos == len(digits):
                return 1 if rest == 0 else 0
            top = digits[pos] if tight else 9
            total = 0
            for d in range(top + 1):
                total += ways(pos + 1, (rest + d) % m, tight and d == top)
            return total

        answer = ways(0, 0, True)
        return answer, ways.cache_info().currsize

    direct = sum(sum(map(int, str(x))) % 7 == 0 for x in range(353))
    print("up to 352:", count_up_to(352, 7)[0], "direct:", direct)
    answer, states = count_up_to(10 ** 18, 7)
    print("up to 10^18:", answer, "with", states, "states")
    """,
    lines={
        7: "The three arguments are the whole state. Two prefixes with equal arguments have identical futures and share one computation.",
        9: "At the end the number is complete. It counts exactly when the remainder is 0.",
        10: "Free prefixes may use every digit. The tight one must not exceed the limit.",
        13: "The new prefix stays tight only if it was tight before *and* takes the largest allowed digit. A free prefix never becomes tight again.",
        16: "At the start nothing is smaller than the limit yet, so the empty prefix is tight.",
    },
    predict=("The limit is 359 instead of 352. By how much does the count rise?",
             "By 1. Among 353 to 359 only 356 has a digit sum divisible by 7, namely 14."),
    blanks=[(10, "digits[pos] if tight else 9", "Which digits are allowed here?"), (13, "tight and d == top", "When is the longer prefix still equal to the limit's prefix?"),
            (9, "rest == 0", "When does a complete number count?")],
    mistake=("""
    from functools import cache

    def count_up_to(limit, m):
        digits = [int(c) for c in str(limit)]

        @cache
        def ways(pos, rest):
            if pos == len(digits):
                return 1 if rest == 0 else 0
            total = 0
            for d in range(digits[pos] + 1):
                total += ways(pos + 1, (rest + d) % m)
            return total

        answer = ways(0, 0)
        return answer, ways.cache_info().currsize

    direct = sum(sum(map(int, str(x))) % 7 == 0 for x in range(353))
    print("up to 352:", count_up_to(352, 7)[0], "direct:", direct)
    answer, states = count_up_to(10 ** 18, 7)
    print("up to 10^18:", answer, "with", states, "states")
    """, "It limits every digit by the limit's digit at the same place. Then 199 is never counted, although 199 < 352, because 9 is larger than 5 and 2.",
             "Carry the flag `tight`. The limit restricts a digit only while all earlier digits equal the limit's."),
    checks=[
        ("The limit has 18 digits. How many tight prefixes of length 5 exist?", ["1", "5", "10⁵"], 0,
         "A tight prefix equals the first five digits of the limit. There is only one."),
        ("You count numbers without the digit 0. The limit is 1000. What happens without a `started` flag?",
         ["Nothing, it is correct", "Numbers with fewer than four digits are thrown away", "1000 is counted"], 1,
         "7 is written as 0007 and would be rejected because of its leading zeros."),
        ("The property is “digit sum divisible by m” with m = 1000 and 18 digits. How many remainders can really occur?",
         ["1000", "at most 163", "10"], 1, "The digit sum is at most 9 · 18 = 162. So only 0 to 162 occur."),
    ],
    exit="B08-E07", transfer="B08-E21",
    card=("In a digit DP, when does a prefix stop being limited, and can it be limited again?",
          "At the first digit that is smaller than the limit's digit. From then on it is free forever."),
    glossary={"tight": "the prefix still equals the prefix of the limit, so the next digit is restricted"},
    prereqs=["B05-L03"],
)

lesson(
    id="B08-L08", title="Which choice comes last?", skill="interval-dp", minutes=28,
    objective="Solve problems about a row of items by computing every contiguous block from smaller blocks, and choose the final action so that the two sides become independent.",
    retrieve=("A table entry depends on other entries. What must be true about the order in which you fill the table?",
              "Every entry must be final before another entry reads it."),
    first="""
    Four piles of sand stand in a row: 6, 4, 4 and 6 kg. Joining two *neighbouring* piles costs their total weight. You want one pile in the end.

    Joining the two small ones first looks smart: 4 + 4 costs 8. Then 6 + 8 costs 14, and 14 + 6 costs 20. Together 42.

    Another way: 6 + 4 costs 10, 4 + 6 costs 10, then 10 + 10 costs 20. Together 40. Better.

    Look at the *last* join. It always costs 20, because everything is in it. The only question is where the row is split just before it. If the split is after pile 2, the left two piles and the right two piles never influence each other. They are two smaller problems of the same kind, and each is a contiguous **interval** of the row.
    """,
    build="""
    `best[i][j]` is the smallest cost of joining the piles i … j into one. For a single pile it is 0.

    best[i][j] = weight(i … j) + the smallest value of best[i][k] + best[k+1][j] over all i ≤ k < j

    1. Compute prefix sums for the weights.
    2. Go through the widths 2, 3, …, n.
    3. For each block of that width try every split k.
    4. The answer is `best[0][n − 1]`.

    | width | block | weight | best split | cost |
    |---|---|---|---|---|
    | 2 | 6 4 | 10 | 0 + 0 | 10 |
    | 2 | 4 4 | 8 | 0 + 0 | 8 |
    | 2 | 4 6 | 10 | 0 + 0 | 10 |
    | 3 | 6 4 4 | 14 | 0 + 8 | 22 |
    | 3 | 4 4 6 | 14 | 8 + 0 | 22 |
    | 4 | 6 4 4 6 | 20 | 10 + 10 | **40** |

    **Invariant:** when width w starts, every block narrower than w is final. Both parts of a split are narrower, so the formula reads only finished entries.
    """,
    reason="""
    **Correct:** in any plan for i … j consider the final join. Before it there are exactly two piles, i … k and k+1 … j for some k. All earlier joins happen inside one of the two. If one part were not joined as cheaply as possible, replacing its plan would improve the whole. So the minimum over k is right.

    **First or last?** This is the main design question. Ask which action, taken as the last one, separates the row into independent parts. For joining, it is the final join. For *removing* items whose price depends on the current neighbours, the first removal does not separate anything, because left and right become neighbours. The item removed *last* does: while it stands, the two sides cannot see each other.

    **Cost:** about n²/2 blocks with up to n splits, so n³/6 steps. For n = 300 that is 4.5 million, for n = 3000 it is 4.5 billion, which is too slow. Memory is n².

    **Faster:** for this particular cost the best split moves right as the block moves right (Knuth). Restricting the search between the neighbours' best splits gives O(n²).

    **Greedy fails**, as the example shows: 42 against 40. If *any* two piles could be joined, not just neighbours, taking the two smallest would be optimal. The row changes the problem.

    **Circles:** if the last item is a neighbour of the first, write the row twice and take the best block of width n.

    **Languages:** the inner loop reads one row and one column. In C++ and Rust the column access is slow for large n, and storing a mirrored copy of the table helps.
    """,
    code="""
    piles = [6, 4, 4, 6]
    n = len(piles)
    start = [0]
    for p in piles:
        start.append(start[-1] + p)
    best = [[0] * n for _ in range(n)]
    split = [[0] * n for _ in range(n)]
    for width in range(2, n + 1):
        for i in range(n - width + 1):
            j = i + width - 1
            cheapest = None
            for k in range(i, j):
                cost = best[i][k] + best[k + 1][j]
                if cheapest is None or cost < cheapest:
                    cheapest, split[i][j] = cost, k
            best[i][j] = cheapest + start[j + 1] - start[i]

    def plan(i, j):
        if i == j:
            return str(piles[i])
        return f"({plan(i, split[i][j])} + {plan(split[i][j] + 1, j)})"

    print("cost:", best[0][n - 1])
    print("plan:", plan(0, n - 1))
    """,
    lines={
        6: "A single pile needs no join. The zeros on the diagonal are real base cases, not just initial values.",
        8: "Widths grow. A loop over i from left to right would read blocks that start further right and are not computed yet.",
        12: "k is the last pile of the left part. It stops before j, so the right part is never empty.",
        15: "Remember the split, otherwise you know the price but not the plan.",
        16: "The final join costs the weight of the whole block. It does not depend on k, so it is added after the search.",
    },
    predict=("Change the last pile from 6 to 1. Is it still best to join 6 + 4 and 4 + 1 first?",
             "It costs 10 + 5 + 15 = 30. Joining 4 + 1, then 4 + 5, then 6 + 9 costs 5 + 9 + 15 = 29, so the best split moved."),
    blanks=[(8, "range(2, n + 1)", "In which order do the blocks become final?"), (13, "best[i][k] + best[k + 1][j]", "What do the two sides cost?"),
            (16, "start[j + 1] - start[i]", "What does the final join cost?")],
    mistake=("""
    piles = [6, 4, 4, 6]
    cost = 0
    names = [str(p) for p in piles]
    while len(piles) > 1:
        k = min(range(len(piles) - 1), key=lambda i: piles[i] + piles[i + 1])
        cost += piles[k] + piles[k + 1]
        piles[k:k + 2] = [piles[k] + piles[k + 1]]
        names[k:k + 2] = [f"({names[k]} + {names[k + 1]})"]
    print("cost:", cost)
    print("plan:", names[0])
    """, "It always joins the cheapest neighbours and pays 42 instead of 40. The cheap first join forces two expensive ones.",
             "Compare all positions of the last split. Only the full comparison sees the later costs."),
    checks=[
        ("Which entries does `best[2][5]` read?", ["Only blocks inside 2 … 5 that are narrower", "All blocks that end at 5 or earlier", "`best[1][5]` and `best[2][6]`"], 0,
         "Each split gives the blocks 2 … k and k+1 … 5. Both lie inside and are narrower."),
        ("Removing an item costs the product of its weight and its current neighbours' weights. Which item splits the block into independent parts?",
         ["The one removed first", "The one removed last", "The heaviest one"], 1,
         "While the last item stands, removals on its left never see anything on its right."),
        ("n = 500. About how many split tests are made?", ["125,000", "21 million", "125 million"], 1,
         "n³/6 = 125,000,000 / 6 ≈ 21 million."),
    ],
    exit="B08-E08", transfer="B08-E19",
    card=("How do you find the right recurrence for a row of items?",
          "Ask which action, done last, leaves two independent contiguous blocks. Try all positions of that action and fill the table by width."),
    prereqs=["B05-L04", "B03-L05"],
)

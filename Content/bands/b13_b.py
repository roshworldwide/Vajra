from authoring import lesson

lesson(
    id="B13-L05", title="Play against your own algorithm", skill="adversary-bounds", minutes=45,
    objective="Prove how many questions every method needs by describing an opponent who answers consistently and gives away as little as possible.",
    retrieve=("What does *worst case* mean for a method that asks questions?",
              "The largest number of questions over all possible inputs."),
    first="""
    Eight boxes have different weights. With a balance you compare two boxes at a time. You want the heaviest **and** the lightest box. How many weighings does every method need?

    One way: find the heaviest with 7 weighings, then the lightest among the other seven with 6. That is 13. A better way: weigh the boxes in four pairs first. The heaviest is among the four winners, the lightest among the four losers. That costs 4 + 3 + 3 = 10.

    Is 9 possible? You cannot test all methods. But you can imagine an **opponent** who has not decided the weights yet. The opponent answers each weighing, always in a way that agrees with the earlier answers, and tells you as little as possible. If you stop too early, the opponent chooses weights for which your answer is wrong. If this opponent can hold out for 10 weighings against everyone, 10 is necessary.
    """,
    build="""
    **What must be known at the end?** Every box but the heaviest must have lost at least once. Otherwise it could be the heaviest. Every box but the lightest must have won at least once. With n boxes these are 2n − 2 pieces of news: *first loss* or *first win* of a box.

    **The opponent's rule:** keep for each box whether it has won and whether it has lost.

    | weighing | answer | news |
    |---|---|---|
    | two new boxes | any | 2 |
    | new box against a former winner | the winner wins again | 1 |
    | new box against a former loser | the loser loses again | 1 |
    | winner against loser | the winner wins | 0 |
    | two that have only won | any | 1 |
    | two that have only lost | any | 1 |
    | anything else | as the current weights say | at most 1 |

    Two pieces of news come only from two new boxes. This can happen at most ⌊n/2⌋ times. So at least 2n − 2 − ⌊n/2⌋ weighings are needed. For n = 8 this is 10, and the method with pairs is best.

    **A recipe for such proofs:**

    1. Say what must be known at the end.
    2. Measure the knowledge by a number.
    3. Give rules for the opponent that keep the gain per question small.
    4. Show that the answers never contradict each other.
    """,
    reason="""
    **Consistency is the critical step.** An opponent who contradicts himself proves nothing. The program keeps real weights and changes them only in harmless ways. A box that has never lost may be made heavier than all others: all its earlier results stay true. A box that has never won may be made lighter than all others. The rules of the table need only these two changes.

    **Check the table:** a new box against a former winner, who has also lost before: make the new box the lightest of all. The former winner wins. The new box gains its first loss: one piece of news. In the same way for a former loser. Two boxes that have only won: make one of them the heaviest; the other one gets its first loss. So the entries are right.

    **Upper and lower bound are different statements.** A method shows *this many are enough*. An opponent shows *fewer are impossible*. Only when both numbers agree is the question settled.

    **A fixed input is not an opponent.** Testing one difficult input shows how one method behaves on it. Another method may be fast there. The mistake below uses rising weights, and a method looks better than any method can be.

    **Counting possibilities** gives another lower bound: with three outcomes per question, q questions separate at most 3^q cases. It is easy to use, but often too weak. For this problem, 8·7 = 56 pairs give only 6 weighings with two outcomes each.

    **Use in contests:** think of the opponent *before* searching for a faster method. If the opponent wins, you save the time.
    """,
    code=r"""
    class Opponent:
        def __init__(self, n):
            self.weight = [0.0] * n
            self.won, self.lost = [False] * n, [False] * n
            self.top, self.bottom, self.asked, self.news = 0, 0, 0, 0

        def heavier(self, a, b):
            # is box a heavier than box b?
            self.asked += 1
            turn = self.lost[a] and not self.lost[b] or self.won[b] and not self.won[a]
            first, second = (b, a) if turn else (a, b)
            if not self.lost[first]:                # never lost: may become the heaviest
                self.top += 1
                self.weight[first] = self.top
            elif not self.won[second]:              # never won: may become the lightest
                self.bottom -= 1
                self.weight[second] = self.bottom
            elif self.weight[first] < self.weight[second]:
                first, second = second, first
            self.news += (not self.won[first]) + (not self.lost[second])
            self.won[first] = self.lost[second] = True
            return first == a

    def one_pass(n, heavier):
        big = small = 0
        for x in range(1, n):
            if heavier(x, big):
                big = x
            elif heavier(small, x):
                small = x

    def in_pairs(n, heavier):
        pairs = [(x, x + 1) if heavier(x, x + 1) else (x + 1, x) for x in range(0, n, 2)]
        big, small = pairs[0]
        for winner, loser in pairs[1:]:
            if heavier(winner, big):
                big = winner
            if heavier(small, loser):
                small = loser

    for method in (one_pass, in_pairs):
        rival = Opponent(8)
        method(8, rival.heavier)
        print(method.__name__, "weighings:", rival.asked, "news:", rival.news, "of", 2 * 8 - 2)
    print("lower bound:", 2 * 8 - 2 - 8 // 2)
    """,
    lines={
        10: "Prefer an answer that repeats what is known: former losers lose again, former winners win again.",
        13: "A box without a loss may get any larger weight. All earlier answers stay true.",
        16: "The same trick at the light end.",
        18: "Both results are fixed already, so the current weights decide.",
        20: "Count only first wins and first losses.",
        41: "The method talks only to the opponent. It never sees weights.",
    },
    predict=("How many weighings does the method with pairs need against the opponent for n = 8?",
             "10. This equals the lower bound, so neither the method nor the opponent can be improved."),
    blanks=[(12, "not self.lost[first]", "Which box may safely become the heaviest?"), (20, "(not self.lost[second])", "What is new about the second box?"), (45, "8 // 2", "How often can a weighing bring two pieces of news?")],
    mistake=(r"""
    def one_pass(n, heavier):
        big = small = 0
        for x in range(1, n):
            if heavier(x, big):
                big = x
            elif heavier(small, x):
                small = x

    asked = 0
    weights = [1, 2, 3, 4, 5, 6, 7, 8]      # one fixed input

    def heavier(a, b):
        global asked
        asked += 1
        return weights[a] > weights[b]

    one_pass(8, heavier)
    print("one_pass weighings:", asked)
    print("so 7 weighings are enough for 8 boxes")
    """, "It claims that 7 weighings are enough, although every method can be forced to use 10.",
             "A fixed input measures one method on one case. For a bound on all methods, let an opponent answer."),
    checks=[
        ("Why may the opponent change the weight of a box that has never lost?", ["Nobody looks", "Making it heavier keeps all its earlier results true", "Weights are random"], 1,
         "It has only won so far, and it still wins these comparisons with a larger weight."),
        ("A method uses 12 questions, and an opponent forces 10. What is known?", ["10 are enough", "The true number lies between 10 and 12", "The method is wrong"], 1,
         "The method gives an upper bound, the opponent a lower bound."),
        ("What happens if the opponent's answers contradict each other?", ["The bound becomes stronger", "The proof is worthless", "The method needs more questions"], 1,
         "No real input produces such answers, so they say nothing about real inputs."),
    ],
    exit="B13-E05", transfer="B13-E21", prereqs=["B12-L06", "B13-L03"],
    card=("What are the parts of an opponent proof?", "What must be known at the end, a measure of knowledge, rules that keep the gain per question small, and consistency."),
    glossary={"adversary": "an imagined opponent who chooses the input while the method is running", "lower bound": "a number of steps that no method can stay below in the worst case"},
)

lesson(
    id="B13-L06", title="Put the big tool away", skill="simpler-structure", minutes=35,
    objective="Look for a property of the costs or the data that makes most candidates useless, prove it, and replace a heavy method by a short one.",
    retrieve=("Which edge of a closed circle can always be left out of a cheapest connection?", "One with the highest cost in the circle."),
    first="""
    Six huts stand along a path at the heights 3, 9, 4, 4, 12, 7. A cable between two huts must be laid over the whole path between them. Its price is the difference between the highest and the lowest hut on this part. Connect all huts as cheaply as possible.

    There are 15 possible cables. For 200,000 huts there would be 20 billion. You know a fast method for cheapest connections, but it cannot even read that many cables. The first impulse is a bigger tool.

    Look at one long cable first: from hut 1 to hut 3, price 9 − 3 = 6. The short cables 1–2 and 2–3 cost 6 and 5. Neither is more expensive than the long one, because a shorter part cannot have a larger difference. So whenever you want to use a long cable, one of the short ones below it does the job. Only 5 cables matter: the ones between neighbours. The answer is 6 + 5 + 0 + 8 + 5 = 24, and the program is one line.
    """,
    build="""
    **Questions to ask before you take the big tool:**

    1. *Which candidates are never needed?* Compare a complicated one with the simple ones that could replace it.
    2. *How does the cost behave when the object grows?* Rising, falling, or neither?
    3. *Does the answer depend on less than the input?* On a sum, a count, the two largest values?
    4. *What does a slow program say?* Print which candidates the best solutions use. A pattern in the output is a conjecture.

    | observation | consequence |
    |---|---|
    | longer is never cheaper | only neighbours matter |
    | order inside a group is irrelevant | store counts |
    | only the largest value of a group is used | store one number per group |
    | the best answer always has one of k forms | try these k forms |

    **The proof is an exchange:** take any solution that uses a useless candidate and replace it, without making the solution worse. If this works for each one, the candidates can be deleted from the problem.

    **Do not skip the proof.** The program becomes very short, so nothing in it warns you when the property does not hold. The mistake below uses the same line for a price that behaves in the opposite way.
    """,
    reason="""
    **Lemma.** If the price of a part never falls when the part grows, some cheapest connection uses only neighbours.

    **Proof.** Take a cheapest connection with as few long cables as possible. Suppose it contains the cable i–j with j > i + 1. Remove it. The huts fall into two groups, with i in one and j in the other. On the way i, i + 1, …, j there is a pair k, k + 1 in which the group changes. Add the cable k–(k + 1). Everything is connected again. Its part lies inside i … j, so it costs no more. The connection has one long cable less, which contradicts the choice.

    All n − 1 neighbour cables are needed then, so the answer is their total: Σ |a_k − a_{k+1}|.

    **Where the condition enters:** in one place, *its part lies inside, so it costs no more*. For a price such as *the lowest hut on the part*, growing the part makes it cheaper. Then the long cables are attractive, and the lemma is false.

    **How to find such lemmas:** solve many tiny random cases with the slow method and record the structure of the solutions. Here the program compares the total over all cables with the total over neighbours, for 200 random rows. No difference is no proof, but one difference would end the idea at once.

    **Cost:** O(n) instead of O(n² log n). The simpler program is also easier to write correctly in every language: no sorting, no groups, no overflow except in the sum.

    **An honest rule:** if the big tool fits the limits and you know it well, use it. The search for structure pays when the tool is too slow, or when the statement contains an odd detail that the tool would ignore.
    """,
    code=r"""
    import random

    def connect(n, cables):
        group, total = list(range(n)), 0
        for price, i, j in sorted(cables):
            a, b = group[i], group[j]
            if a != b:
                total += price
                group = [b if g == a else g for g in group]
        return total

    def spread(part):
        return max(part) - min(part)

    def all_cables(row, price):
        n = len(row)
        return [(price(row[i:j + 1]), i, j) for i in range(n) for j in range(i + 1, n)]

    def neighbours_only(row, price):
        return sum(price(row[k:k + 2]) for k in range(len(row) - 1))

    row = [3, 9, 4, 4, 12, 7]
    print("all cables:", connect(6, all_cables(row, spread)), "neighbours:", neighbours_only(row, spread))

    rng = random.Random(1)
    different = 0
    for _ in range(200):
        row = [rng.randint(0, 20) for _ in range(rng.randint(2, 8))]
        different += connect(len(row), all_cables(row, spread)) != neighbours_only(row, spread)
    print("different totals in 200 random rows:", different)
    """,
    lines={
        5: "The general method: go through all cables from cheap to expensive.",
        13: "The largest minus the smallest value never falls when the part grows. The lemma needs only this.",
        17: "Quadratically many cables, each with its own part. Good enough for tiny rows.",
        20: "The whole solution once the lemma is proved.",
        29: "One difference would refute the idea. None makes a proof worth the effort.",
    },
    predict=("What do both methods print for the six huts?", "24 for both: 6 + 5 + 0 + 8 + 5."),
    blanks=[(13, "max(part) - min(part)", "What is the price of a part?"), (17, "range(i + 1, n)", "Which partners does hut i have?"), (20, "row[k:k + 2]", "Which parts are left after the lemma?")],
    mistake=(r"""
    def connect(n, cables):
        group, total = list(range(n)), 0
        for price, i, j in sorted(cables):
            a, b = group[i], group[j]
            if a != b:
                total += price
                group = [b if g == a else g for g in group]
        return total

    def all_cables(row, price):
        n = len(row)
        return [(price(row[i:j + 1]), i, j) for i in range(n) for j in range(i + 1, n)]

    def neighbours_only(row, price):
        return sum(price(row[k:k + 2]) for k in range(len(row) - 1))

    # new price: the lowest hut on the part
    row = [3, 9, 4, 4, 12, 7]
    print("all cables:", connect(6, all_cables(row, min)), "neighbours:", neighbours_only(row, min))
    """, "The two totals differ. The short program is too expensive, because long parts are cheap for this price.",
             "Check the condition of the lemma for the new price before you reuse the program. Here the price falls when the part grows."),
    checks=[
        ("For which price is the lemma true?", ["The smallest value of the part", "The number of huts on the part", "100 minus the largest value"], 1,
         "More huts cannot mean fewer huts. The other two can fall when the part grows."),
        ("200 random rows show no difference. What have you proved?", ["The lemma", "Nothing, but the idea is worth a proof", "The lemma for rows up to 8 huts"], 1,
         "Only 200 rows were tested, not all rows."),
        ("Your short program contains no trace of the property it relies on. What do you do?", ["Write the property as a comment and test against the slow method", "Use longer names", "Add the big tool as well"], 0,
         "The next reader, or you in an hour, must know when the program may be used."),
    ],
    exit="B13-E06", prereqs=["B07-L01", "B13-L03"],
    card=("Which question do you ask before taking a big tool?", "Which candidates are never needed, and how does the cost change when the object grows?"),
    glossary={"monotone": "never falling, or never rising, when the object grows"},
)

lesson(
    id="B13-L07", title="Two easy ideas, one hard problem", skill="idea-composition", minutes=45,
    objective="Split a condition into parts, give each part its own tool, and check that the tools still fit together.",
    retrieve=("How do you count windows whose total is exactly S?",
              "Go through the running totals and count how often the current total minus S occurred before."),
    first="""
    A market row sells fruit of the kinds a, b and c, each stall with a price: a2 b1 b3 a1 c2 c2 a5 a1. How many stretches of neighbouring stalls contain every kind an **even** number of times and cost at most 9 in total?

    Two conditions. Take them apart.

    *Only the prices:* a window that costs too much stays too expensive when it grows. So two pointers work.

    *Only the kinds:* write for each position which kinds have occurred an odd number of times so far. A stretch is good if this set is the same before and after it. So group equal sets.

    Together neither tool works alone. Growing a window can make the kinds right again, so two pointers skip good windows. Grouping knows nothing about prices. But inside **one group** only the prices are left. So run two pointers inside each group.
    """,
    build="""
    **How to compose:**

    1. Write the condition as *A and B*, or the process as *first A, then B*.
    2. Solve each part alone. Note what the tool needs: order, additivity, a fixed root, all data in advance.
    3. Look for the place where one part becomes constant. Here all positions of a group have the same set, so inside a group the kinds are settled.
    4. Check that the other tool still gets what it needs. The running totals in a group are still in rising order, because the prices are not negative.

    | position | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
    |---|---|---|---|---|---|---|---|---|---|
    | odd kinds | – | a | ab | a | – | c | – | a | – |
    | total | 0 | 2 | 3 | 6 | 7 | 9 | 11 | 16 | 17 |

    The group *–* has the totals 0, 7, 11, 17. Pairs with a difference of at most 9: 7−0, 11−7, 17−11. The group *a* has 2, 6, 16: only 6−2. So there are 4 stretches.

    **Common joints between tools:**

    - group by one quantity, sweep over another
    - fix the largest element, solve the rest as if it were free
    - replace a part by a short summary, then use a tool for summaries
    - turn one condition into the order of processing, keep the other in a data structure
    """,
    reason="""
    **Correctness.** A stretch from position i to position j (stalls i + 1 … j) has every kind an even number of times exactly if the sets of odd kinds at i and j are equal. Its price is T_j − T_i. So we count pairs i < j with equal sets and T_j − T_i ≤ W. Each pair belongs to exactly one group, so counting per group counts each stretch once.

    **Two pointers inside a group.** Let the positions of the group be p₁ < p₂ < …. Since prices are not negative, T rises along them. For j moving to the right, the first i with T_j − T_i ≤ W moves only to the right. All later i in the group are good as well. So the number of good i is a difference of two indices.

    **What could break the composition?** Negative prices: T is no longer sorted, and the pointer argument fails. Then you need a sorted structure per group. So the condition *prices ≥ 0* is not decoration. It is the joint that holds the two ideas together. When you compose, name the joint and test it.

    **Many kinds:** the set of odd kinds may be large. Give each kind a random 64-bit number and combine with exclusive or. Equal sets give equal numbers. Different sets give equal numbers with probability 2^−64 per pair.

    **Cost:** O(n) expected with a dictionary of groups. Each pointer only moves forward.

    **Test the parts separately.** With W very large only the kinds matter. With a single kind that occurs twice per stall, only the prices matter. If the whole fails, these two extreme settings tell you which half is wrong.
    """,
    code=r"""
    import random

    def count(kinds, prices, most):
        rng = random.Random(7)
        code = {}
        group = {0: [0]}                    # code of the odd kinds -> running totals, in order
        first = {0: 0}                      # group -> index of the first total that is still close enough
        odd = total = good = 0
        for kind, price in zip(kinds, prices):
            odd ^= code.setdefault(kind, rng.getrandbits(64))
            total += price
            totals = group.setdefault(odd, [])
            start = first.get(odd, 0)
            while start < len(totals) and total - totals[start] > most:
                start += 1
            first[odd] = start
            good += len(totals) - start
            totals.append(total)
        return good

    def slow(kinds, prices, most):
        n = len(kinds)
        return sum(all(kinds[i:j].count(k) % 2 == 0 for k in kinds) and sum(prices[i:j]) <= most
                   for i in range(n) for j in range(i + 1, n + 1))

    kinds, prices = "abbaccaa", [2, 1, 3, 1, 2, 2, 5, 1]
    print("stretches:", count(kinds, prices, 9), "slow check:", slow(kinds, prices, 9))
    print("without a price limit:", count(kinds, prices, 10 ** 9))

    rng = random.Random(3)
    rows = [("".join(rng.choices("abc", k=10)), rng.choices(range(6), k=10), rng.randint(0, 25)) for _ in range(300)]
    print("all 300 random rows agree:", all(count(*r) == slow(*r) for r in rows))
    """,
    lines={
        10: "Exclusive or switches a kind in or out of the set of odd kinds.",
        12: "The first idea: only positions with the same set can be the two ends.",
        14: "The second idea, inside the group: totals rise, so the pointer never goes back.",
        17: "All totals from `start` on are close enough, so they are counted together.",
        22: "The definition, written down directly. It checks both conditions at once.",
    },
    predict=("How many stretches have even counts if there is no price limit?",
             "The empty set occurs at 4 positions and {a} at 3. So 6 + 3 = 9 pairs."),
    blanks=[(10, "odd ^=", "How does one more fruit change the set?"), (14, "total - totals[start] > most", "When is a start too far away?"), (17, "len(totals) - start", "How many starts are good?")],
    mistake=(r"""
    def count(kinds, prices, most):
        # one window for everything: shrink it while it is too expensive, then look at the kinds
        good = left = total = 0
        odd = set()
        for right, (kind, price) in enumerate(zip(kinds, prices)):
            total += price
            odd ^= {kind}
            while total > most:
                total -= prices[left]
                odd ^= {kinds[left]}
                left += 1
            good += left <= right and not odd
        return good

    kinds, prices = "abbaccaa", [2, 1, 3, 1, 2, 2, 5, 1]
    print("stretches:", count(kinds, prices, 9))
    print("without a price limit:", count(kinds, prices, 10 ** 9))
    """, "It counts too few stretches. For each right end it looks at one window only, the longest affordable one. Shorter ones with even counts are missed.",
             "Use the pointers for the price only, and inside a group in which the kinds are already right. Then count all starts from the pointer on."),
    checks=[
        ("Which property makes two pointers right inside a group?", ["The kinds are letters", "The running totals rise", "The groups are small"], 1,
         "Because prices are not negative, a start that is too far away stays too far away."),
        ("Prices may now be negative. Which part survives?", ["Grouping by odd kinds", "Two pointers", "Both"], 0,
         "The grouping never used the prices. The order of the totals is lost."),
        ("A composed solution is wrong. What do you test first?", ["The largest input", "Inputs on which only one of the two conditions matters", "A different language"], 1,
         "This tells you which half fails, or that the fault is at the joint."),
    ],
    exit="B13-E07", prereqs=["B12-L06", "B13-L06"],
    card=("What do you look for when two tools must work together?", "A place where one condition becomes constant, and a check that the other tool still gets what it needs there."),
    glossary={"joint": "the property that lets two tools work together", "exclusive or": "an operation in which equal entries cancel"},
)

lesson(
    id="B13-L08", title="Build a problem that cannot be cheated", skill="problem-setting", minutes=45,
    objective="Set up a validator, a generator, a slow reference and a set of wrong programs, and use the survivors to improve the tests.",
    retrieve=("What is an oracle in testing?", "A simple and slow program whose answers you trust, used to check a fast one."),
    first="""
    You write a task: *given a row of numbers, choose some of them, no two next to each other, with the largest sum. Choosing nothing is allowed.* You have a solution and ten random tests. Is the task ready?

    Try to be the contestant who makes a typical mistake. One forgets that choosing nothing is allowed. One takes either all even or all odd places. One takes the largest number again and again.

    Now run these three wrong programs on your ten tests. If your generator only makes positive numbers, the first one passes everything. The task would accept a wrong solution, and nobody would notice. The tests are not finished when your solution passes. They are finished when all wrong solutions **fail**.
    """,
    build="""
    **The five parts of a task:**

    | part | question it answers |
    |---|---|
    | validator | does every test obey the constraints exactly as written? |
    | generator | which inputs do we make, and which shapes? |
    | reference | is the fast solution right? |
    | oracle | does a slow, independent program agree? |
    | mutants | would a typical mistake be noticed? |

    **Work in this order:**

    1. Write the statement with exact constraints. Write the validator from the statement, not from the generator.
    2. Write the oracle straight from the definition. It should share no idea with the reference.
    3. Compare both on thousands of tiny inputs.
    4. Collect mutants: off by one, wrong order of choice, forgotten empty case, number too large for 32 bits, slow method.
    5. Run every mutant on the tests. For each survivor ask: *which shape of input is missing?* Add a generator for this shape.

    **Shapes that find many mistakes:** the smallest input, all equal, all negative, rising, falling, one huge value, values near the limit, answers at the very beginning or end.

    **When several answers are right,** you need a *checker*, a program that tests the output against the definition. Test the checker too: feed it wrong and malformed outputs.
    """,
    reason="""
    **Why tiny inputs?** Most wrong ideas already fail for four or five elements. Tiny inputs are fast, the oracle can handle them, and a failing one can be understood by hand. Large inputs are for time and for overflow.

    **Why an independent oracle?** If the oracle uses the same idea as the reference, both can be wrong together. Trying all subsets shares nothing with a recurrence over prefixes.

    **What a surviving mutant tells you.** Either the tests have a gap, or the mutant is in fact correct. Both happen. In the second case you have found another solution, or your statement allows more than you thought. Decide it with a proof, not with more tests.

    **What the numbers mean.** *All mutants killed* is a statement about these mutants. Contestants invent new mistakes. So choose mutants of different types, and imitate real errors you made yourself.

    **Generators need a fixed seed.** Then a failure can be repeated. Print the seed or store the test.

    **Hiding places for errors in tasks:** the statement says *positive* and the validator allows 0. The checker accepts an empty output. The reference overflows on the largest test, and its wrong output becomes the expected one. For each of them there is a simple protection: compare the statement and the validator line by line, attack the checker, and let the oracle or a second reference confirm the large tests as well.

    **Cost:** building all this takes longer than the reference itself. It is the part of the work that makes the task fair.
    """,
    code=r"""
    import random
    from itertools import combinations

    def reference(row):
        take = skip = 0
        for x in row:
            take, skip = skip + x, max(take, skip)
        return max(take, skip)

    def oracle(row):
        spots = range(len(row))
        sets = [c for k in range(len(row) + 1) for c in combinations(spots, k)]
        return max(sum(row[i] for i in c) for c in sets if all(b - a > 1 for a, b in zip(c, c[1:])))

    def never_empty(row):
        return reference(row) if max(row) > 0 else max(row)

    def even_or_odd(row):
        return max(sum(row[::2]), sum(row[1::2]), 0)

    def largest_first(row):
        left, total = dict(enumerate(row)), 0
        while left and max(left.values()) > 0:
            i = max(left, key=left.get)
            total += left[i]
            for j in (i - 1, i, i + 1):
                left.pop(j, None)
        return total

    def valid(row):
        return 1 <= len(row) <= 8 and all(-20 <= x <= 20 for x in row)

    def report(name, low, high):
        rng = random.Random(5)
        tests = [[rng.randint(low, high) for _ in range(rng.randint(1, 8))] for _ in range(200)]
        assert all(valid(t) and reference(t) == oracle(t) for t in tests)
        for mutant in (never_empty, even_or_odd, largest_first):
            fails = sum(mutant(t) != reference(t) for t in tests)
            print(f"{name}: {mutant.__name__} {'killed by ' + str(fails) if fails else 'SURVIVES'}")

    report("positive", 1, 20)
    report("mixed", -20, 20)
    """,
    lines={
        7: "The best sum with this number chosen, and without it.",
        12: "All subsets, straight from the statement. It shares no idea with the reference.",
        16: "A mutant: correct except when every number is negative or zero.",
        31: "The validator repeats the constraints of the statement.",
        36: "First the reference must agree with the oracle. Otherwise the mutants are compared with nonsense.",
        38: "A mutant is killed if at least one test shows a different answer.",
    },
    predict=("Which mutant survives the tests with positive numbers only?",
             "`never_empty`. It is wrong only if no number is positive, and this generator never makes such a row."),
    blanks=[(7, "max(take, skip)", "What is the best sum if x is not chosen?"), (13, "b - a > 1", "When are two chosen places allowed?"), (42, "-20, 20", "Which values does the second generator need?")],
    mistake=(r"""
    import random

    def reference(row):
        take = skip = 0
        for x in row:
            take, skip = skip + x, max(take, skip)
        return max(take, skip)

    def never_empty(row):
        return reference(row) if max(row) > 0 else max(row)

    rng = random.Random(5)
    tests = [[rng.randint(1, 20) for _ in range(rng.randint(1, 8))] for _ in range(200)]
    print("reference passes:", all(reference(t) == reference(t) for t in tests))
    print("never_empty passes:", all(never_empty(t) == reference(t) for t in tests))
    print("200 tests, so the task is ready")
    """, "It declares the task ready, although a wrong program passes all 200 tests and the reference was only compared with itself.",
             "Compare the reference with an independent oracle, and add input shapes until every mutant fails."),
    checks=[
        ("A mutant survives 10,000 random tests. What do you do first?", ["Delete the mutant", "Find out whether it is wrong at all, and on which shape of input", "Add 10,000 more tests of the same kind"], 1,
         "More of the same rarely helps. Think about the input on which the two programs must differ."),
        ("Why should the oracle avoid the idea of the reference?", ["It must be shorter", "A common error would stay invisible", "It must be faster"], 1,
         "If both make the same mistake, they agree and are both wrong."),
        ("Several outputs are right. What does the judge need?", ["One fixed answer", "A checker that tests the output against the definition", "A larger time limit"], 1,
         "Comparing texts would reject correct answers."),
    ],
    exit="B13-E08", transfer="B13-E19", prereqs=["B12-L04", "B13-L05"],
    card=("When are the tests of a task finished?", "When the reference agrees with an independent oracle and every typical wrong program fails at least one test."),
    glossary={"mutant": "a program with one deliberate mistake", "validator": "a program that checks whether an input obeys the constraints", "checker": "a program that decides whether an output is correct"},
)

from authoring import lesson

lesson(
    id="B12-L05", title="Is this secretly another problem?", skill="uncommon-reductions", minutes=45,
    objective="Translate a problem with two-way choices into a graph of implications, and use a matching upper and lower bound to prove that a translated answer is best.",
    retrieve=("What is a strongly connected component of a directed graph?",
              "A largest group of nodes that can all reach each other along the arrows."),
    first="""
    Four people are invited. Ana or Ben must bring the key. Ben and Cem never come together. If Ana comes, Dia comes too. Dia or Cem must stay at home. Who can come?

    Each sentence has the form *this or that*. Ana comes **or** Ben comes. Ben stays away **or** Cem stays away. Ana stays away **or** Dia comes. Dia stays away **or** Cem stays away.

    A sentence *x or y* contains two orders. If x is false, y must be true. If y is false, x must be true. Suppose Cem comes. Then Ben stays away, so Ana must come, so Dia comes, so Cem must stay away. We assumed Cem comes and derived the opposite. So Cem stays at home in every solution.

    Following arrows is graph search. The invitation puzzle has become a question about reachability, and for that we have fast tools.
    """,
    build="""
    **Two nodes per person:** *comes* and *stays away*. The sentence *x or y* adds the arrows not x → y and not y → x.

    | sentence | arrow 1 | arrow 2 |
    |---|---|---|
    | A or B | not A → B | not B → A |
    | not B or not C | B → not C | C → not B |
    | not A or D | A → D | not D → not A |
    | not D or not C | D → not C | C → not D |

    1. Build the graph. A demand *x* alone is the sentence *x or x*.
    2. Find the strong components.
    3. If some x and not x share a component, there is no solution.
    4. Otherwise set x to true if its component comes later in the order of the arrows than that of not x.

    **What fits this frame:** any set of conditions in which each sentence mentions two yes-or-no choices. Numbers fit too, if you use the questions *is the value at least t?* E05 does this.

    **A different kind of translation: duality.** Many tasks ask for a smallest number of helpers and have a partner task that asks for a largest number of conflicts. If you find s helpers that suffice and s things that need different helpers, both are best, and the proof is finished. Typical pairs: fewest lines that hit all marks in a grid and most marks without a shared line; fewest chains and most elements that are pairwise not comparable.
    """,
    reason="""
    **Why step 3 is right:** within a component every node forces every other. If x forces not x and not x forces x, no value works.

    **Why step 4 is right:** the graph is symmetric. If u → v, then not v → not u. Suppose we made u true and v false although u → v. By our rule v comes before not v or in the same place, and symmetry gives u ≤ v < not v ≤ not u in the order of components. Then not u comes later than u, and the rule would have made u false.

    **Cost:** two nodes per choice, two arrows per sentence, linear time.

    **Where it stops:** sentences with three choices. *A or B or C* does not turn into arrows, and the general problem has no known fast algorithm. If your translation needs one such sentence, look for a different set of yes-or-no questions.

    **How to look for a reduction:** write the condition between two objects in symbols first. Then ask which known relation has the same rules. Is it transitive? Then think of orders and chains. Does it have two sides? Then think of pairings or flows. Is it *or*? Then think of implications.

    **A warning about duality:** the inequality *most conflicts ≤ fewest helpers* always holds. Equality is a theorem that needs a proof for each setting. On a ring it can fail where it holds on a line.

    **Languages:** a recursive component search can overflow the stack for 10⁵ nodes in all three languages. The code uses explicit stacks.
    """,
    code=r"""
    def solve(names, sentences):
        node = {}
        for i, name in enumerate(names):
            node[name], node["-" + name] = 2 * i, 2 * i + 1
        size = 2 * len(names)
        out, back = [[] for _ in range(size)], [[] for _ in range(size)]
        for x, y in sentences:
            x, y = node[x], node[y]
            for a, b in ((x ^ 1, y), (y ^ 1, x)):
                out[a].append(b)
                back[b].append(a)
        finished, seen = [], [False] * size
        for root in range(size):
            stack = [(root, False)]
            while stack:
                v, leaving = stack.pop()
                if leaving:
                    finished.append(v)
                elif not seen[v]:
                    seen[v] = True
                    stack += [(v, True)] + [(w, False) for w in out[v]]
        place = [-1] * size                 # number of the component, in the order of the arrows
        for number, root in enumerate(reversed(finished)):
            stack = [root]
            while stack:
                v = stack.pop()
                if place[v] < 0:
                    place[v] = number
                    stack += [w for w in back[v] if place[w] < 0]
        if any(place[v] == place[v ^ 1] for v in range(size)):
            return None
        return [name for name in names if place[node[name]] > place[node[name] ^ 1]]

    party = [("A", "B"), ("-B", "-C"), ("-A", "D"), ("-D", "-C")]
    print("coming:", solve("ABCD", party))
    print("with Ben ill:", solve("ABCD", party + [("-B", "-B")]))
    print("and Dia away:", solve("ABCD", party + [("-B", "-B"), ("-D", "-D")]))
    """,
    lines={
        4: "Neighbouring numbers for x and not x. Then `v ^ 1` is always the opposite.",
        9: "Both arrows. The second one is the same sentence read from the other side.",
        21: "The entry (v, True) comes up when everything below v is finished.",
        22: "Walking against the arrows in this order meets the components from the sources to the sinks.",
        30: "x and not x force each other. No assignment can work.",
        32: "The later component wins. Everything it forces is later still, so nothing it forces has been made false.",
    },
    predict=("Ben is ill and Dia is away. Which sentence cannot be satisfied?",
             "Without Ben, Ana must come. Ana needs Dia. So the program prints None."),
    blanks=[(9, "(y ^ 1, x)", "What follows if y is false?"), (30, "place[v] == place[v ^ 1]", "When is there no solution?"), (32, "place[node[name]] > place[node[name] ^ 1]", "Which of the two literals becomes true?")],
    mistake=(r"""
    def solve(names, sentences):
        chosen = set()
        for x, y in sentences:               # make the first part true unless its opposite is already chosen
            opposite = x[1:] if x[0] == "-" else "-" + x
            if x not in chosen and y not in chosen:
                chosen.add(y if opposite in chosen else x)
        return [name for name in names if name in chosen]

    party = [("A", "B"), ("-B", "-C"), ("-A", "D"), ("-D", "-C")]
    print("coming:", solve("ABCD", party))
    print("with Ben ill:", solve("ABCD", party + [("-B", "-B")]))
    print("and Dia away:", solve("ABCD", party + [("-B", "-B"), ("-D", "-D")]))
    """, "In the last line it prints a guest list although there is no solution. It repairs one sentence at a time and never checks what a choice forces.",
             "Record what each choice forces, as arrows. Decide only after the whole graph is known."),
    checks=[
        ("Which arrows belong to *not P or Q*?", ["P → Q only", "P → Q and not Q → not P", "Q → P and not P → not Q"], 1,
         "If P is true, Q must be true. If Q is false, P must be false."),
        ("You found 7 chains that cover everything and 7 elements that are pairwise not comparable. What follows?",
         ["Nothing yet", "7 is the best possible number of chains", "The order is a tree"], 1,
         "Two such elements can never share a chain, so at least 7 chains are needed, and 7 are enough."),
        ("x reaches not x, but not x does not reach x. What is the value of x?", ["true", "false", "no solution"], 1,
         "If x were true, not x would follow. So x is false in every solution, if one exists."),
    ],
    exit="B12-E05", prereqs=["B07-L01", "B08-L04", "B11-L07"],
    card=("Which two arrows does the sentence *x or y* add?", "not x → y and not y → x."),
    glossary={"literal": "a yes-or-no variable or its opposite", "2-SAT": "deciding a list of sentences that each contain two literals joined by *or*",
              "duality": "a pair of problems, one minimum and one maximum, whose values bound each other"},
)

lesson(
    id="B12-L06", title="Use luck, and prove how much", skill="randomized-reasoning", minutes=40,
    objective="Design a random test with one-sided error, bound its failure probability for every input, and choose the number of repetitions.",
    retrieve=("Two events have probabilities of at most p and q. What can you say about the probability that at least one happens?",
              "It is at most p + q, whether or not they depend on each other."),
    first="""
    A supplier claims that matrix C is the product of A and B. Checking by multiplying costs n³ steps. Take a small case:

    A = [[1, 2], [3, 4]], B = [[2, 0], [1, 1]]. The true product is [[4, 2], [10, 4]]. The supplier writes [[4, 2], [9, 5]].

    Choose a vector r and compare A·(B·r) with C·r. That costs only n² steps. With r = (1, 1): the first is (6, 14), the second is (6, 14). Equal. The error is invisible, because one entry is too small by 1 and the other too large by 1.

    With r = (1, 0): (4, 10) against (4, 9). Different. The claim is proved wrong.

    A supplier who knows your vector can always hide errors from it. So choose r **after** you have received C, at random. Then nobody can prepare for it.
    """,
    build="""
    Let D = A·B − C. The test computes D·r. If D is zero, D·r is always zero. If D is not zero, we want D·r ≠ 0 with a good probability.

    **Lemma.** Let each entry of r be 0 or 1, independently, with probability 1/2. If D ≠ 0, then D·r ≠ 0 with probability at least 1/2.

    Take a row d of D with an entry d_j ≠ 0. Fix all entries of r except r_j. The value of d·r is then s + d_j·r_j for a fixed s. For r_j = 0 it is s, for r_j = 1 it is s + d_j. These differ, so at most one of them is 0.

    | r | d = (−1, +1) times r | detected? |
    |---|---|---|
    | (0, 0) | 0 | no |
    | (1, 0) | −1 | yes |
    | (0, 1) | +1 | yes |
    | (1, 1) | 0 | no |

    1. Repeat t times with fresh random vectors.
    2. If one test shows a difference, answer *wrong*. This answer is certain.
    3. If all agree, answer *equal*. This is false with probability at most 2^(−t).

    **The pattern:** fix everything except one random choice. Show that at most a small part of its values is bad. The argument holds for each input, and no assumption about typical inputs is made.
    """,
    reason="""
    **One-sided error:** a difference is a proof. Only *equal* can be wrong. So repetitions help directly: all t tests must fail, and they are independent.

    **More values are better than more rounds:** draw r_j from 0 … p−1 and compute modulo a prime p. The same lemma gives a failure chance of 1/p per test, because s + d_j·r_j = 0 has exactly one solution. With p near 2^61 one round is enough.

    **Many questions:** for q questions add up the failure chances. A chance of 10^(−4) is fine once and hopeless 10⁵ times.

    **Birthday effect:** if you give random labels to m objects and rely on *different objects, different labels*, there are about m²/2 pairs that can collide. For m = 10⁵ and 32-bit labels a collision is likely. Use 64 bits.

    **When the argument is worthless:** if the input can depend on your random numbers. A fixed starting value in a published program allows someone to prepare a bad input. Use a fresh source in such a setting.

    **Counterexample to a common belief:** *random input is average, so the test is fine.* The lemma never says that the input is random. Only r is.

    **Languages:** Python: `random.randrange`. C++: `std::mt19937_64` with a seed from `std::random_device` or the clock, never `rand()`. Rust: the standard library has no generator, but `RandomState` from the hash map gives a random seed.
    """,
    code=r"""
    import random

    def times(M, r):
        return [sum(x * y for x, y in zip(row, r)) for row in M]

    def probably_equal(A, B, C, rounds):
        n = len(A)
        for _ in range(rounds):
            r = [random.randrange(2) for _ in range(n)]
            if times(A, times(B, r)) != times(C, r):
                return False                 # certain
        return True                          # wrong with probability at most 1 / 2 ** rounds

    A, B = [[1, 2], [3, 4]], [[2, 0], [1, 1]]
    good, bad = [[4, 2], [10, 4]], [[4, 2], [9, 5]]
    print("good product accepted:", probably_equal(A, B, good, 40))
    print("bad product accepted: ", probably_equal(A, B, bad, 40))
    caught = sum(not probably_equal(A, B, bad, 1) for _ in range(20000)) / 20000
    print("one round catches the error in about half of the runs:", 0.45 < caught < 0.55)
    """,
    lines={
        4: "One matrix times one vector: n² steps. The product A·B is never computed.",
        9: "Fresh random entries in each round, drawn after A, B and C are known.",
        10: "B first, then A. The brackets decide the cost: A·(B·r) is cheap, (A·B)·r is not.",
        11: "A difference proves that the matrices differ. There is no doubt left.",
        18: "An experiment for the lemma. This error sits in one row with two entries, and exactly 2 of 4 vectors reveal it.",
    },
    predict=("The wrong matrix differs from the product in a single entry. How often does one round detect it?",
             "In exactly half of the runs: whenever the random entry for this column is 1."),
    blanks=[(9, "random.randrange(2)", "Which values may an entry of r take?"), (10, "times(A, times(B, r))", "In which order do you multiply to stay at n²?")],
    mistake=(r"""
    def times(M, r):
        return [sum(x * y for x, y in zip(row, r)) for row in M]

    def probably_equal(A, B, C, rounds):
        n = len(A)
        for _ in range(rounds):
            r = [1] * n
            if times(A, times(B, r)) != times(C, r):
                return False
        return True

    A, B = [[1, 2], [3, 4]], [[2, 0], [1, 1]]
    good, bad = [[4, 2], [10, 4]], [[4, 2], [9, 5]]
    print("good product accepted:", probably_equal(A, B, good, 40))
    print("bad product accepted: ", probably_equal(A, B, bad, 40))
    print("one round catches the error in about half of the runs:", not probably_equal(A, B, bad, 1))
    """, "The bad product is accepted, 40 times in a row. The fixed vector compares row sums, and the two errors cancel.",
             "Draw r at random in every round. Repeating a fixed test adds nothing."),
    checks=[
        ("Each round misses a wrong matrix with probability at most 1/2. How many rounds give an error below one in a million?", ["6", "20", "500000"], 1, "2^(−20) is about 9.5·10^(−7)."),
        ("Where does the randomness in the guarantee come from?", ["From the input", "From our own choice of r", "From both"], 1, "The bound holds for every fixed input."),
        ("You compare 10⁵ objects through random 32-bit labels and need all labels different. Is that safe?", ["Yes, the chance per pair is tiny", "No, there are about 5·10⁹ pairs", "Only in C++"], 1,
         "5·10⁹ pairs times 2^(−32) gives more than one expected collision."),
    ],
    exit="B12-E06", transfer="B12-E19", prereqs=["B09-L07"],
    card=("How do you prove that a random test catches a wrong object?", "Fix all random choices except one. Show that few values of the last one hide the error."),
    glossary={"one-sided error": "only one of the two answers can be wrong", "union bound": "the chance that any of several bad events happens is at most the sum of their chances"},
)

lesson(
    id="B12-L07", title="Find a number that only falls", skill="monovariants", minutes=40,
    objective="Prove that a repeated repair process stops, bound its number of steps, and turn it into an algorithm.",
    retrieve=("How do you usually prove that a loop ends?", "Name a whole number that gets smaller in every turn and cannot go below a limit."),
    first="""
    A table of numbers:

    ```
    3  0  3
    0 -3 -1
    1  0  0
    ```

    You may take a whole row or a whole column and change all signs in it. Can you reach a table in which every row sum and every column sum is at least 0?

    Row 2 has sum −4. Change its signs: 0 3 1. Now the row sums are 6, 4, 1 and the column sums are 4, 3, 4. Done.

    In a larger table, repairing a row can spoil a column. Repairing the column can spoil another row. Why should this ever end? Look at the sum of **all** numbers. It was 3, now it is 11. Changing a row with the negative sum s adds −2s to the total. The total always rises. It cannot rise for ever, because it never exceeds the sum of the absolute values.
    """,
    build="""
    A **monovariant** is a number attached to each state that moves in only one direction. If it is a whole number with a limit, the process stops.

    Here the total is T. Repairs: change a row or column with a negative sum.

    | step | repair | its sum | T before | T after |
    |---|---|---|---|---|
    | 1 | row 1 | −3 | −9 | −3 |
    | 2 | row 2 | −1 | −3 | −1 |
    | 3 | row 3 | −5 | −1 | 9 |

    After these three steps no row is negative, but some columns are. The program shows the rest of the run.

    **From process to proof to algorithm:**

    1. Define one repair step. Prove: if the state is not good, some repair is possible.
    2. Find T with *each repair changes T by at least 1 in the same direction*.
    3. Find a limit for T. The number of steps is at most (limit − start).
    4. When no repair is possible, the state is good. This proves that a good state exists.

    **Where to look for T:** the total sum, the number of conflicts, the number of inversions, a sum of squares, the total length, a sum of positions. If the obvious number can rise and fall, try a weighted sum, or compare states like words in a dictionary: first by one number, then by the next.
    """,
    reason="""
    **Correct:** a repair of a row with sum s < 0 replaces s by −s, so T grows by 2·|s| ≥ 2. Let M be the sum of all absolute values. T lies between −M and M, so at most M repairs happen. At the end no row and no column has a negative sum.

    **Cost:** each repair costs O(rows + columns) if you keep the row and column sums up to date. The bound M can be large when the numbers are large. A bound on the number of steps that depends on the values is weaker than one that depends on n only.

    **One at a time.** The proof is about a single repair. If you change all bad rows and columns at the same moment, an entry in the crossing changes twice and T can fall. The small table from the beginning then swings for ever between two states.

    **Counterexample to a weak argument:** *the number of negative rows falls* is false. Repairing a column can make several rows negative. A quantity that usually falls proves nothing.

    **A second use:** sometimes T tells you the exact number of steps, not only a bound. If each step changes T by exactly 1 and the final state does not depend on the order, the number of steps is |T_end − T_start| for every order.

    **Alternative:** choose the state with the largest T directly. It has no possible repair. That proves existence in one line, but gives no algorithm.
    """,
    code=r"""
    table = [[1, -2, 2, -4], [-3, 4, -3, 1], [-4, 4, -1, -4]]

    def column(j):
        return sum(row[j] for row in table)

    limit = sum(abs(x) for row in table for x in row)
    steps = 0
    while True:
        bad_rows = [i for i, row in enumerate(table) if sum(row) < 0]
        bad_columns = [j for j in range(4) if column(j) < 0]
        if not bad_rows and not bad_columns:
            break
        if bad_rows:
            i = bad_rows[0]
            what = f"row {i + 1}"
            table[i] = [-x for x in table[i]]
        else:
            j = bad_columns[0]
            what = f"column {j + 1}"
            for row in table:
                row[j] = -row[j]
        steps += 1
        print(f"step {steps}: change {what}, total is now {sum(map(sum, table))} (limit {limit})")
    print("rows:", [sum(row) for row in table], "columns:", [column(j) for j in range(4)])
    """,
    lines={
        6: "The limit. It never changes, because a change of sign does not touch absolute values.",
        11: "Nothing to repair means that the goal is reached. This is the only way out of the loop.",
        14: "One repair, then look again. Repairs chosen from an old list may no longer be repairs.",
        23: "Watch the total. If it ever failed to rise, the argument or the program would be wrong.",
    },
    predict=("Can the total go up by exactly 1 in a step?", "No. It goes up by 2·|s|, an even number. So it keeps its parity during the whole run."),
    blanks=[(11, "not bad_rows and not bad_columns", "When may the loop stop?"), (16, "-x for x in table[i]", "What is one repair?")],
    mistake=(r"""
    table = [[1, -2, 2, -4], [-3, 4, -3, 1], [-4, 4, -1, -4]]

    def column(j):
        return sum(row[j] for row in table)

    for steps in range(1, 31):
        bad_rows = [i for i, row in enumerate(table) if sum(row) < 0]
        bad_columns = [j for j in range(4) if column(j) < 0]
        if not bad_rows and not bad_columns:
            break
        for i in bad_rows:
            table[i] = [-x for x in table[i]]
        for j in bad_columns:
            for row in table:
                row[j] = -row[j]
    print("rounds:", steps, "rows:", [sum(row) for row in table], "columns:", [column(j) for j in range(4)])
    """, "After 30 rounds there are still negative sums. Rows and columns were judged at the same time, and their crossings were changed twice.",
             "Do one repair, then judge again. The proof covers exactly this process and no other."),
    checks=[
        ("Which statement proves that a process stops?", ["Some number usually falls", "A whole number falls in every step and has a lower limit", "The states become simpler"], 1,
         "Every step and a limit: both parts are needed."),
        ("T is a real number that rises in every step and is at most 1. Must the process stop?", ["Yes", "No, the steps can become smaller and smaller", "Only if T starts at 0"], 1,
         "1/2, 3/4, 7/8, … rises for ever. If there are only finitely many states, it stops for that reason."),
        ("The number of conflicts falls by at least 1 per step and starts at m. What do you know?", ["Exactly m steps", "At most m steps", "At least m steps"], 1, "A step may remove several conflicts at once."),
    ],
    exit="B12-E07", transfer="B12-E20", prereqs=["B10-L06", "B12-L04"],
    card=("A repair can cause new damage elsewhere. How can you still prove that repairing ends?",
          "Find a whole number with a limit that moves in the same direction in every single repair."),
    glossary={"monovariant": "a quantity that changes in only one direction during a process", "local search": "improving a state by small steps until no step helps"},
)

lesson(
    id="B12-L08", title="Everybody searches at the same time", skill="parallel-binary-search", minutes=35,
    objective="Answer many first-moment questions together by sharing one sweep over time per round of halving.",
    retrieve=("What must be true about a yes-or-no question before you may halve the search range?",
              "It must change at most once: no, no, …, no, yes, yes, …. Then the border can be found by halving."),
    first="""
    Six villages. Each day one road opens: day 1: 1–2, day 2: 3–4, day 3: 2–3, day 4: 5–6, day 5: 4–5. Three people ask: *from which day on can I travel between my two villages?* The pairs are 1–4, 5–6 and 1–6.

    For one person you could halve: is it possible after day 3? But the test needs the state of the network after day 3, and building it costs three steps. With 10⁵ people and separate tests this is far too much.

    Now let all three ask at once. In the first round everybody wants to know about day 3. One walk through the days 1, 2, 3 answers all three. 1–4: yes. 5–6: no. 1–6: no. In the second round the first person asks about day 2 and the others about day 5. Again one walk through the days is enough, because the questions can be sorted by day.

    Each round costs one walk. The number of rounds is only log₂ of the number of days.
    """,
    build="""
    Each question has its own interval [low, high] that contains its answer. Day m+1 stands for *never*.

    | round | 1–4 asks | 5–6 asks | 1–6 asks | intervals afterwards |
    |---|---|---|---|---|
    | 1 | day 3: yes | day 3: no | day 3: no | [1,3], [4,6], [4,6] |
    | 2 | day 2: no | day 5: yes | day 5: yes | [3,3], [4,5], [4,5] |
    | 3 | – | day 4: yes | day 4: no | [3,3], [4,4], [5,5] |

    **Invariant:** for each question, all days before `low` say no, and all days from `high` on say yes.

    1. Put each open question into a list for its middle day.
    2. Start with an **empty** structure. Go through the days. After each event, answer the questions in that day's list.
    3. Yes: high = day. No: low = day + 1.
    4. Repeat until every interval has one element.

    The structure only has to support *add an event* and *test*. It never has to undo anything or to remember old versions. That is the gain: you may use a union structure, a Fenwick tree or a hash table as it is.
    """,
    reason="""
    **Correct:** a question asked on day d sees exactly the events 1 … d, since the sweep starts empty and follows the calendar. The test is monotone, because roads only open. So both updates keep the invariant.

    **Cost:** about log₂(m + 1) rounds. Each round costs m events and at most q tests. For union-find that is O((m + q) log m) times a very small factor.

    **When it is not allowed:** if roads can also close, *yes* can turn into *no* again. The method then returns some day at which the answer changes, not the first.

    **Alternatives:** persistent structures answer each question separately and also work when questions arrive one at a time. They cost more memory and more code. For this special question there is also a tree of merges in which the answer is the time stored at a common ancestor. Halving in parallel is the general tool: change the structure, keep the frame.

    **A stronger variant:** when counts can be split, divide the events instead of repeating the whole sweep. Each question goes to one half and takes the count of the other half along. Then each level handles every event only once.

    **Languages:** in all three languages keep the lists per day in one array sorted by the middle day (a counting sort). A vector of vectors works too, but allocates in every round.
    """,
    code=r"""
    roads = [(1, 2), (3, 4), (2, 3), (5, 6), (4, 5)]
    asks = [(1, 4), (5, 6), (1, 6), (2, 7)]
    n, m, q = 7, len(roads), len(asks)
    low, high = [1] * q, [m + 1] * q                # day m + 1 means never

    def find(v):
        while group[v] != v:
            group[v] = group[group[v]]
            v = group[v]
        return v

    round_number = 0
    while any(a < b for a, b in zip(low, high)):
        round_number += 1
        waiting = [[] for _ in range(m + 1)]
        for j in range(q):
            if low[j] < high[j]:
                waiting[(low[j] + high[j]) // 2].append(j)
        group = list(range(n + 1))                  # an empty network for each round
        for day in range(1, m + 1):
            a, b = roads[day - 1]
            group[find(a)] = find(b)
            for j in waiting[day]:
                x, y = asks[j]
                if find(x) == find(y):
                    high[j] = day
                else:
                    low[j] = day + 1
        print(f"after round {round_number}:", list(zip(low, high)))
    for (x, y), day in zip(asks, low):
        print(f"{x}-{y}:", f"day {day}" if day <= m else "never")
    """,
    lines={
        4: "The answer *never* gets its own day. Without it, a question that is never satisfied would end at day m.",
        18: "Each open question asks about the middle of its own interval. Different questions may meet on the same day.",
        19: "The roads of the last round must be gone. Otherwise a test on day 2 would already see later roads.",
        22: "The event of the day comes first, then the questions of the day.",
        26: "Yes on this day: the first yes is here or earlier.",
        28: "No on this day: the first yes is later.",
    },
    predict=("Village 7 has no road. Which intervals does the question 2–7 go through?",
             "[1,6], then [4,6], then [6,6]. Day 6 means never, and it is never tested."),
    blanks=[(18, "(low[j] + high[j]) // 2", "Which day does question j ask about?"), (19, "list(range(n + 1))", "How does each round begin?"), (28, "day + 1", "Where can the first yes be after a no?")],
    mistake=(r"""
    roads = [(1, 2), (3, 4), (2, 3), (5, 6), (4, 5)]
    asks = [(1, 4), (5, 6), (1, 6), (2, 7)]
    n, m, q = 7, len(roads), len(asks)
    low, high = [1] * q, [m + 1] * q
    group = list(range(n + 1))

    def find(v):
        while group[v] != v:
            v = group[v]
        return v

    while any(a < b for a, b in zip(low, high)):
        waiting = [[] for _ in range(m + 1)]
        for j in range(q):
            if low[j] < high[j]:
                waiting[(low[j] + high[j]) // 2].append(j)
        for day in range(1, m + 1):
            a, b = roads[day - 1]
            group[find(a)] = find(b)
            for j in waiting[day]:
                x, y = asks[j]
                if find(x) == find(y):
                    high[j] = day
                else:
                    low[j] = day + 1
    for (x, y), day in zip(asks, low):
        print(f"{x}-{y}:", f"day {day}" if day <= m else "never")
    """, "The question 1–4 gets day 1 instead of 3, and 1–6 gets day 4 instead of 5. From the second round on, all roads of the first round are still open.",
             "Reset the structure at the start of every round."),
    checks=[
        ("There are 10⁵ events and 10⁵ questions. About how many sweeps are needed?", ["1", "17", "10⁵"], 1, "log₂(10⁵ + 1) is about 17."),
        ("Why must the structure not support removal?", ["Because each sweep only adds events in order", "Because removal is impossible", "Because the questions are sorted by size"], 0,
         "Each round starts empty and moves forward in time."),
        ("What goes wrong if events can switch the answer from yes back to no?", ["Nothing", "The halving may miss the first yes", "The sweep becomes slower"], 1,
         "A *no* in the middle no longer tells you that all earlier days are *no*."),
    ],
    exit="B12-E08", prereqs=["B06-L02", "B05-L06", "B07-L07"],
    card=("How do 10⁵ questions share the tests of their binary searches?",
          "In each round sort them by their middle moment, sweep once through all events from an empty structure, and halve every interval."),
    glossary={"sweep": "one walk through all events in their order", "parallel binary search": "running many halving searches in rounds that share one sweep"},
)

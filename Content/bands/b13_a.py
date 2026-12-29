from authoring import lesson

lesson(
    id="B13-L01", title="Start at the end and undo", skill="reverse-construction", minutes=40,
    objective="Recover an unknown sequence of operations by finding what the last one must have been, undoing it, and repeating the step.",
    retrieve=("A stack holds unfinished work. Which entry do you take off first?",
              "The one that was put on last."),
    first="""
    A machine paints flags. Each stroke covers one whole row or one whole column with a single colour, and it hides everything below it. This is the finished flag:

    `R B R R`
    `W B W W`
    `G G G G`

    In which order were the strokes made? The first stroke is hard to see, because later ones may have covered it. The **last** stroke is easy: nothing covers it, so its whole line has one colour. Here that is the third row, G. It was painted last.

    Now forget the third row. We do not know what was under it, so its cells may be anything. The second column shows B, B and an unknown cell. So a B stroke can have been the last one before the G. Remove it as well. What remains in row 1 is only R, and in row 2 only W. All strokes are found, from the last to the first.
    """,
    build="""
    **The method in general:**

    1. Ask what the final state says about the *last* operation. It has usually left a complete trace.
    2. Undo it. Mark everything it destroyed as *unknown*, not as empty.
    3. Repeat with the smaller problem.
    4. Reverse the list you have collected.
    5. Replay the operations from the start and compare with the given state.

    **Unknown is an advantage.** An unknown cell fits every colour. With each undone stroke more lines become possible as the next one. So we never regret a removal.

    | after removing | lines with one colour left |
    |---|---|
    | nothing | row 3 |
    | row 3 | column 2 |
    | column 2 | row 1, row 2 |

    **Where else this helps:** deletions become insertions when time runs backwards. Merges become splits. A value that was overwritten needs no guess when only the last writer matters. In all these cases ask first: *which direction loses information?* Work in the other one.

    **When several operations could be the last,** you need an argument that the choice is harmless. For the flag we give it below. If no such argument exists, you must search.
    """,
    reason="""
    **Lemma.** If the flag can be painted at all, and some line L shows a single colour (unknown cells ignored), then there is a painting in which L is the last stroke.

    **Proof.** Take any painting, and add a stroke on L with its colour at the end. The visible cells do not change, because they already have this colour, and unknown cells may have any. If L was painted earlier too, drop the earlier stroke: everything it did is covered by the later one. So L is last.

    After removing L, the rest is the same problem with more unknown cells, and it can still be painted. By induction the method finds a full list whenever one exists. If no line with one colour is left while known cells remain, the last visible stroke of any painting would be such a line. So no painting exists.

    **Cost:** with R rows and C columns, the simple version looks at every line in every round: O((R + C) · RC). Keep for each line the number of cells per colour, and update these numbers when a cell becomes unknown. Then every cell is removed once from two lines, and the total is O(RC).

    **Check by replaying.** The replay costs little and tests the whole chain of thought. In a contest it catches the most frequent error of this method: a list in the wrong direction.

    **In C++ and Rust** collect into a vector and reverse it once at the end. Inserting at the front would cost quadratic time.
    """,
    code=r"""
    def recover(flag):
        height, width = len(flag), len(flag[0])
        cell = [list(row) for row in flag]
        lines = [("row", r, [(r, c) for c in range(width)]) for r in range(height)]
        lines += [("column", c, [(r, c) for r in range(height)]) for c in range(width)]
        strokes = []
        while True:
            for line in lines:
                kind, number, spots = line
                colours = {cell[r][c] for r, c in spots} - {"?"}
                if len(colours) == 1:
                    strokes.append((kind, number, colours.pop()))
                    for r, c in spots:
                        cell[r][c] = "?"
                    lines.remove(line)
                    break
            else:
                break
        if any(x != "?" for row in cell for x in row):
            return None
        return strokes[::-1]

    def paint(strokes, height, width):
        cell = [["."] * width for _ in range(height)]
        for kind, number, colour in strokes:
            for r in range(height):
                for c in range(width):
                    if (r if kind == "row" else c) == number:
                        cell[r][c] = colour
        return ["".join(row) for row in cell]

    flag = ["RBRR", "WBWW", "GGGG"]
    plan = recover(flag)
    for kind, number, colour in plan:
        print("paint", kind, number + 1, "with", colour)
    print("replay agrees:", paint(plan, 3, 4) == flag)
    print("RB / BR:", recover(["RB", "BR"]))
    """,
    lines={
        10: "Unknown cells fit every colour, so they are left out of the set.",
        12: "This line can have been the last stroke. Nothing visible speaks against it.",
        14: "We do not know what was under the stroke. `?` says exactly that.",
        17: "The `else` of a `for` loop runs when no line was found in the whole round.",
        20: "Known cells are left, but no line can be the last one. The flag is impossible.",
        21: "Found from last to first, so turn the list round.",
    },
    predict=("What does the program print for the flag `RB` / `BR`?",
             "None. Both rows and both columns show two colours, so no stroke can have been the last."),
    blanks=[(10, '- {"?"}', "Which cells must not count?"), (14, '"?"', "What do we know about the cells under the stroke?"), (21, "strokes[::-1]", "In which order were the strokes found?")],
    mistake=(r"""
    def recover(flag):
        height, width = len(flag), len(flag[0])
        cell = [list(row) for row in flag]
        lines = [("row", r, [(r, c) for c in range(width)]) for r in range(height)]
        lines += [("column", c, [(r, c) for r in range(height)]) for c in range(width)]
        strokes = []
        while True:
            for line in lines:
                kind, number, spots = line
                colours = {cell[r][c] for r, c in spots} - {"?"}
                if len(colours) == 1:
                    strokes.append((kind, number, colours.pop()))
                    for r, c in spots:
                        cell[r][c] = "?"
                    lines.remove(line)
                    break
            else:
                break
        return strokes

    def paint(strokes, height, width):
        cell = [["."] * width for _ in range(height)]
        for kind, number, colour in strokes:
            for r in range(height):
                for c in range(width):
                    if (r if kind == "row" else c) == number:
                        cell[r][c] = colour
        return ["".join(row) for row in cell]

    flag = ["RBRR", "WBWW", "GGGG"]
    plan = recover(flag)
    print("replay agrees:", paint(plan, 3, 4) == flag)
    print("painted:", " / ".join(paint(plan, 3, 4)))
    print("RB / BR:", recover(["RB", "BR"]))
    """, "The replay shows `RRRR` in the first row instead of `RBRR`, and an impossible flag gets an empty plan instead of None.",
             "Reverse the list, and check at the end whether known cells are left over."),
    checks=[
        ("Two lines show a single colour at the same time. Which one must you remove first?", ["The row", "The one with more known cells", "Either one"], 2,
         "The lemma holds for each of them, and removing one only makes more cells unknown."),
        ("Why are the cells of a removed stroke marked as unknown and not as unpainted?", ["Unpainted cells would be printed", "Something may have been painted there before", "It saves memory"], 1,
         "An earlier stroke may lie underneath, and its colour is hidden."),
        ("Edges are deleted one by one, and after each deletion you need the number of connected parts. Which direction is easier?", ["Forwards", "Backwards"], 1,
         "Backwards every deletion is an insertion, and joining parts is simple."),
    ],
    exit="B13-E01", prereqs=["B07-L01", "B12-L04"],
    card=("Why is it easier to find the last operation than the first?", "Nothing has covered or changed its trace. Undo it, mark what it destroyed as unknown, and repeat."),
    glossary={"peeling": "removing the last operation again and again until nothing is left", "replay": "carrying out the recovered operations from the start to check them"},
)

lesson(
    id="B13-L02", title="Let the computer suggest the invariant", skill="novel-invariants", minutes=45,
    objective="Explore small cases by program, test candidate signatures against all reachable states, and prove the candidate that survives.",
    retrieve=("What is an invariant of a process?", "A property or value that no allowed step changes."),
    first="""
    In a hall hang lanterns in three colours: amber, blue and coral. When two lanterns of **different** colours touch, both switch to the third colour. We start with 4 amber, 2 blue and 0 coral lanterns. Can all lanterns become coral?

    Play a little. (4, 2, 0) → an amber and a blue one touch → (3, 1, 2) → again → (2, 0, 4). Now amber and coral touch: (1, 2, 3). It goes on and on. Trying does not tell you that something is impossible.

    We need a number that never changes. The total is one: always 6. But the total does not separate (4, 2, 0) from (0, 0, 6). Look at amber − blue along the way: 2, 2, 2, −1. It changed by 3. That is a clue. For the goal the difference is 0.
    """,
    build="""
    **A routine for unknown processes:**

    1. Choose sizes so small that you can list *all* states.
    2. Join states that are one step apart. The groups that arise are the *classes*.
    3. Write down candidate signatures: sums, differences, alternating sums, each also modulo 2, 3, 4.
    4. For each candidate count two kinds of errors.

    | error | meaning |
    |---|---|
    | two values inside one class | it is not an invariant, throw it away |
    | one value for two classes | it is an invariant but too weak, combine it with another |

    5. A candidate without errors of either kind is a conjecture. Now prove it for all sizes.

    **How to prove it:**

    - *Never changes:* check every type of step. There are usually few.
    - *Strong enough:* show that each state can be brought to a normal form that depends only on the signature. Then two states with equal signatures meet in the same form.

    **For the lanterns:** when amber and blue touch, both lose 1, so the difference stays. When blue and coral touch, amber gains 2 and blue loses 1: the difference grows by 3. When amber and coral touch, it falls by 3. So amber − blue modulo 3 never changes. At the start it is 2, at the goal 0. The goal cannot be reached.
    """,
    reason="""
    **Why test both kinds of errors?** The first only shows that a value is safe for the answer *impossible*. For the answer *possible* you need the second. Many wrong solutions use a true invariant that is too weak and print YES too often.

    **Why small cases first?** A wrong candidate usually fails among a few dozen states. The computer finds the failure in a moment, and you do not waste an hour on a proof of something false. But surviving a test is not a proof: some invariants break only when the numbers get large enough for a new type of step.

    **Classes and directions.** The program joins states in both directions. A step may be impossible to undo. Then *same class* is weaker than *reachable*, and you must look at the start and end states separately. For the lanterns, a hall with only one colour is stuck; it can be reached but not left.

    **Cost of the search:** for total 6 there are 28 states. In general all states and all steps are visited once. That is cheap for tiny sizes and hopeless for the real input. The invariant replaces the search.

    **Looking for candidates systematically:** let each lantern colour have an unknown weight modulo m, and demand that each step keeps the total weight. This gives a few equations: x + y = 2z, y + z = 2x, z + x = 2y modulo m. For m = 3 there is a solution with different weights: 0, 1, 2. For m = 2 there is none.
    """,
    code=r"""
    def steps(state):
        for third in range(3):
            i, j = [c for c in range(3) if c != third]
            if state[i] and state[j]:
                after = list(state)
                after[i] -= 1
                after[j] -= 1
                after[third] += 2
                yield tuple(after)

    states = [(a, b, t - a - b) for t in range(1, 8) for a in range(t + 1) for b in range(t - a + 1)]
    group = {s: s for s in states}

    def find(s):
        while group[s] != s:
            s = group[s]
        return s

    for s in states:
        for after in steps(s):
            group[find(s)] = find(after)

    candidates = {
        "total": lambda s: sum(s),
        "total, a - b": lambda s: (sum(s), s[0] - s[1]),
        "total, a - b mod 2": lambda s: (sum(s), (s[0] - s[1]) % 2),
        "total, a - b mod 3": lambda s: (sum(s), (s[0] - s[1]) % 3),
    }
    for name, value in candidates.items():
        pairs = {(value(s), find(s)) for s in states}
        classes = len({c for _, c in pairs})
        values = len({v for v, _ in pairs})
        print(f"{name}: changes inside a class {len(pairs) - classes}, classes confused {len(pairs) - values}")
    print("(4,2,0) and (0,0,6) in one class:", find((4, 2, 0)) == find((0, 0, 6)))
    """,
    lines={
        8: "Both lanterns take the third colour, so it gains 2.",
        11: "All halls with 1 to 7 lanterns. Small sizes, but all of them.",
        21: "Join the states before and after the step.",
        30: "Each combination of a value and a class, counted once.",
        33: "More pairs than classes: some class has two values. More pairs than values: some value belongs to two classes.",
    },
    predict=("Which candidate shows 0 for both kinds of errors?",
             "The total together with a − b modulo 3. The total alone never changes but confuses classes. The others change inside a class."),
    blanks=[(8, "+= 2", "How many lanterns of the third colour are added?"), (21, "find(after)", "Which two states belong together?"), (27, "% 3", "By which number does the difference change?")],
    mistake=(r"""
    def amber_meets_blue(state):
        a, b, c = state
        return (a - 1, b - 1, c + 2)

    # test the candidate a - b along one line of play
    state, values = (4, 2, 0), set()
    while state[0] and state[1]:
        values.add(state[0] - state[1])
        state = amber_meets_blue(state)
    print("values of a - b:", sorted(values))
    print("a - b never changes, so it is the invariant:", len(values) == 1)
    print("(4,2,0) and (1,2,3) in one class:", 4 - 2 == 1 - 2)
    """, "It says that (4,2,0) and (1,2,3) are in different classes, although three steps lead from one to the other.",
             "Test every type of step from every small state, not one line of play."),
    checks=[
        ("A value is the same for all states of each class, but two classes share a value. What may you conclude from equal values?", ["The goal is reachable", "Nothing yet", "The goal is not reachable"], 1,
         "Different values prove *impossible*. Equal values prove nothing while the signature is too weak."),
        ("Your candidate survives all states up to size 7. What is it now?", ["A theorem", "A conjecture worth proving", "Useless"], 1,
         "The test removes wrong ideas quickly. The proof must still cover all sizes."),
        ("How do you prove that a signature is strong enough?", ["Check each type of step", "Bring every state to a form that depends only on the signature", "Test larger sizes"], 1,
         "Then two states with the same signature lead to the same form, so they are connected."),
    ],
    exit="B13-E02", transfer="B13-E20", prereqs=["B12-L07", "B13-L01"],
    card=("Which two errors do you count for a candidate invariant?", "Different values inside one class (not an invariant), and one value for several classes (too weak)."),
    glossary={"class": "a largest group of states connected by steps", "signature": "a short value computed from a state", "normal form": "a standard state to which all states of a class can be brought"},
)

lesson(
    id="B13-L03", title="Look at the most extreme object", skill="extremal-principle", minutes=40,
    objective="Prove existence and find constructions by choosing an object that is largest, smallest, first or last, and showing that a flaw would contradict the choice.",
    retrieve=("How does an exchange argument show that a choice is best?",
              "It takes any best solution, exchanges one part for our choice, and shows that the result is not worse."),
    first="""
    Five friends play table tennis, everybody once against everybody. There are no draws. They want to name a *captain*: someone who beat every other person **directly**, or beat somebody who beat that person.

    Results: Ana beat Cem, Dia and Eva. Ben beat Ana and Dia. Cem beat Ben. Dia beat Cem and Eva. Eva beat Ben and Cem.

    Is there always a captain? You could check all people for this table. But what about every possible table?

    Take the person with the **most wins**: Ana with three. Ana beat Cem, Dia and Eva directly. Only Ben is missing. Cem beat Ben, so Ana reaches Ben through Cem. Ana is a captain. This is no accident. Suppose somebody X could not be reached by the person with the most wins. Then X beat this person, and also everybody whom this person beat. So X would have more wins, which is impossible.
    """,
    build="""
    **The pattern of the argument:**

    1. Choose an object that is extreme in some measure: most wins, shortest length, lowest point, deepest node, first moment.
    2. Assume it has the flaw you want to exclude.
    3. Use the flaw to build an object that is *more* extreme.
    4. This contradicts the choice. So the extreme object has no flaw.

    **Why an extreme object exists:** a finite collection that is not empty has a largest and a smallest member. Say this in the proof. For infinite collections it can fail.

    **Choosing the measure is the creative part.**

    | you want | try |
    |---|---|
    | a node that reaches many | most outgoing links, or the last one finished in a search |
    | a plan without a certain conflict | the plan with the smallest total |
    | something without neighbours on one side | the leftmost, lowest or deepest one |
    | a closed circle | the end of a longest path |

    **From proof to program:** if the extreme object is easy to compute, you get a construction for free. The captain needs only the number of wins, no search over paths. If it is hard to compute, a *locally* extreme object is often enough: improve step by step until no step helps. Then the measure also shows that the process ends.
    """,
    reason="""
    **The captain proof in full.** Let v have the most wins, w of them. Suppose X is neither beaten by v nor by anybody whom v beat. There are no draws, so X beat v, and X beat all w people whom v beat. So X has at least w + 1 wins. This contradicts the choice of v.

    **What the argument used:** every pair has a result, and there are no draws. With missing games, *not beaten by* no longer means *beat*, and the proof collapses. Go through your own proof in the same way and mark where each condition enters. A condition that is never used is a warning sign.

    **The measure must fit.** *The winner of the last match* or *the person who beat the strongest player* are also special people. But a flaw does not create an even more special one, so there is no contradiction and no proof. The mistake below picks such a person.

    **The other direction is false.** A captain need not have the most wins. So the method finds *one* captain, not all.

    **Cost:** counting wins takes O(n²) time for a full table, which is the size of the input. Testing the definition for one person takes O(n²) as well, and for all people O(n³). The program does this only to check the result.

    **In a contest,** write the extreme choice as one line at the top of your notes: *let v be a … with the greatest …*. If you cannot complete the sentence, you do not have the idea yet.
    """,
    code=r"""
    beat = {
        "Ana": {"Cem", "Dia", "Eva"},
        "Ben": {"Ana", "Dia"},
        "Cem": {"Ben"},
        "Dia": {"Cem", "Eva"},
        "Eva": {"Ben", "Cem"},
    }

    def route(v, x):
        if x in beat[v]:
            return f"{v} > {x}"
        for middle in sorted(beat[v]):
            if x in beat[middle]:
                return f"{v} > {middle} > {x}"
        return None

    def captain():
        return max(beat, key=lambda v: len(beat[v]))

    top = captain()
    print("most wins:", top, len(beat[top]))
    for x in beat:
        if x != top:
            print("  ", route(top, x))
    others = [v for v in beat if v != top and all(route(v, x) for x in beat if x != v)]
    print("also captains:", others)
    """,
    lines={
        11: "One step is enough.",
        13: "Two steps: v beat the person in the middle, who beat x.",
        18: "The extreme choice. The proof needs exactly this measure.",
        25: "The slow definition, for comparison. It finds all captains.",
    },
    predict=("Can someone with only one or two wins be a captain as well?",
             "Yes. The list of other captains is not empty. The most wins are sufficient but not necessary."),
    blanks=[(13, "x in beat[middle]", "When does the person in the middle help?"), (18, "len(beat[v])", "In which measure is the captain extreme?")],
    mistake=(r"""
    beat = {
        "Ana": {"Cem", "Dia", "Eva"},
        "Ben": {"Ana", "Dia"},
        "Cem": {"Ben"},
        "Dia": {"Cem", "Eva"},
        "Eva": {"Ben", "Cem"},
    }

    def route(v, x):
        if x in beat[v]:
            return f"{v} > {x}"
        for middle in sorted(beat[v]):
            if x in beat[middle]:
                return f"{v} > {middle} > {x}"
        return None

    def captain():
        champion = "Ana"
        for x in beat:                       # whoever beats the champion takes the title
            if champion in beat[x]:
                champion = x
        return champion

    top = captain()
    print("last champion:", top, len(beat[top]))
    for x in beat:
        if x != top:
            print("  ", route(top, x))
    """, "It names Dia and prints None for Ana, whom Dia cannot reach in two steps.",
             "Choose by the number of wins. Only for this measure does an unreachable person lead to a contradiction."),
    checks=[
        ("Which condition does the captain proof need?", ["An odd number of people", "A result for every pair", "At least one person who won all games"], 1,
         "From *x was not beaten by v* the proof concludes *x beat v*."),
        ("What must the flaw of the extreme object produce?", ["A second extreme object", "An even more extreme object", "A smaller problem"], 1,
         "Only this contradicts the choice."),
        ("You can improve a plan step by step, and the total length falls each time. Why does this end?", ["There are finitely many plans, and none can return", "The computer is fast", "The length reaches 0"], 0,
         "The length falls strictly, so no plan appears twice."),
    ],
    exit="B13-E03", prereqs=["B12-L07", "B13-L02"],
    card=("What are the four steps of an extremal argument?", "Choose an extreme object, assume a flaw, build a more extreme one from the flaw, contradiction."),
    glossary={"extremal principle": "proving something by looking at an object that is largest or smallest in some measure", "measure": "the number by which objects are compared"},
)

lesson(
    id="B13-L04", title="Find the hole, then fill it", skill="proof-repair", minutes=45,
    objective="Test each sentence of a proof against small and strange cases, locate the first false one, and repair the argument and the program together.",
    retrieve=("In an induction, what may you assume about smaller cases?",
              "That the statement holds for them, but only if they fulfil all conditions of the statement."),
    first="""
    A postal worker wants a round tour that uses every street exactly once and ends where it began. All streets are connected, and an even number of streets meets at each corner. Here is a proof that this always works:

    1. Start anywhere and walk along unused streets until you are stuck.
    2. You can only be stuck at the start, since every other corner has an unused way out.
    3. Remove the used streets. Each corner still has an even number of streets.
    4. By induction the rest has a round tour. Join both tours.

    Test it. Streets: 1–2, 2–3, 3–1, 2–4, 4–5, 5–2, 3–6, 6–7, 7–3. Walk 1, 2, 3, 1. Stuck at the start, as step 2 says. The rest consists of 2–4–5 and 3–6–7. These two parts are **not connected**. The induction needs a connected rest. Step 4 is the hole.
    """,
    build="""
    **How to look for a hole:**

    1. Number the sentences.
    2. For each one ask: *what exactly does it use?* Write the condition next to it.
    3. Take the smallest examples, and then strange ones: empty, one element, all equal, not connected, value 0, two best answers.
    4. Find the **first** sentence that is false for some example. Later sentences do not matter yet.

    **Typical holes:**

    | sentence | what may be missing |
    |---|---|
    | *by induction* | the smaller case violates a condition |
    | *without loss of generality* | the two cases are not symmetric |
    | *exchange the two* | the exchange is forbidden or changes something else |
    | *each step improves* | it may stay equal, so the process may not end |
    | *both parts are independent* | they share an element |

    **How to repair:** keep what is true, and ask what the false sentence was *for*. In the tour proof, step 4 should deal with the remaining streets. The rest falls into connected parts. Each part is a smaller valid case. And each part touches the first tour, because the whole map was connected. So insert the tour of each part at a corner where they touch.

    **Then change the program at the same place.** A hole in the proof usually sits at a definite line of the code.
    """,
    reason="""
    **The repaired proof.** Induction on the number of streets. No streets: the tour is a single corner. Otherwise walk as in step 1 and return to the start, by step 2. Remove the used streets. Let K be a connected part of the rest that has at least one street. All its corners have an even number of streets, and it is smaller, so by induction it has a round tour.

    K contains a corner of the first tour. Suppose not. The map was connected, so some street led from a corner in K towards the first tour. The first such street that leaves K is not in the rest, since otherwise its far end would be in K. So it was used by the first tour, and then its corner in K is on the tour. This is a contradiction.

    So rotate the tour of K to begin at a common corner and insert it there. Do this for every part.

    **Why the example matters.** The false version works on every map where the rest happens to stay connected. Many tests pass. A proof with a hole and a program with a rare bug are the same thing, seen from two sides.

    **Cost:** splicing a list in the middle costs its length, so the simple program needs O(m²) for m streets. With a stack that holds the current walk, and output on the way back, the insertions happen by themselves in O(m).

    **What not to do:** adding a special case for the example you found. The example shows *where* the hole is, not how large it is.
    """,
    code=r"""
    streets = [(1, 2), (2, 3), (3, 1), (2, 4), (4, 5), (5, 2), (3, 6), (6, 7), (7, 3)]

    def walk(start, unused):
        # follow unused streets until no way is left
        tour = [start]
        while True:
            here = tour[-1]
            street = next((s for s in unused if here in s), None)
            if street is None:
                return tour
            unused.remove(street)
            tour.append(street[0] + street[1] - here)

    def round_tour(streets):
        unused = list(streets)
        tour = walk(streets[0][0], unused)
        while unused:
            at = next(i for i, corner in enumerate(tour) if any(corner in s for s in unused))
            extra = walk(tour[at], unused)
            print("  insert", extra, "at corner", tour[at])
            tour[at:at + 1] = extra
        return tour

    def valid(tour, streets):
        used = sorted(tuple(sorted(pair)) for pair in zip(tour, tour[1:]))
        return used == sorted(tuple(sorted(s)) for s in streets) and tour[0] == tour[-1]

    tour = round_tour(streets)
    print("tour:", tour)
    print("uses every street once and returns:", valid(tour, streets))
    """,
    lines={
        8: "Any unused street at the current corner will do. The proof needs no special choice.",
        12: "The other end of the street: the sum of both ends minus this one.",
        18: "The repair. Look for a corner of the tour that still has unused streets. Connectedness guarantees one.",
        21: "Replace the corner by a closed walk that begins and ends there. The tour stays unbroken.",
        25: "Test the result against the definition, not against the method.",
    },
    predict=("How many times is a walk inserted for the nine streets?",
             "Twice. The first walk is 1, 2, 3, 1. Then the part at corner 2 is inserted, and after it the part at corner 3."),
    blanks=[(12, "- here", "How do you get the other end of the street?"), (18, "corner in s for s in unused", "Which corners of the tour are useful?"), (21, "at:at + 1", "Which part of the tour is replaced?")],
    mistake=(r"""
    streets = [(1, 2), (2, 3), (3, 1), (2, 4), (4, 5), (5, 2), (3, 6), (6, 7), (7, 3)]

    def walk(start, unused):
        tour = [start]
        while True:
            here = tour[-1]
            street = next((s for s in unused if here in s), None)
            if street is None:
                return tour
            unused.remove(street)
            tour.append(street[0] + street[1] - here)

    def round_tour(streets):
        unused = list(streets)
        tour = walk(streets[0][0], unused)
        while unused:
            tour += walk(unused[0][0], unused)      # "by induction the rest has a tour, join both"
        return tour

    def valid(tour, streets):
        used = sorted(tuple(sorted(pair)) for pair in zip(tour, tour[1:]))
        return used == sorted(tuple(sorted(s)) for s in streets) and tour[0] == tour[-1]

    tour = round_tour(streets)
    print("tour:", tour)
    print("uses every street once and returns:", valid(tour, streets))
    """, "The tour jumps between corners that have no street between them, and the check prints False.",
             "Insert each further walk at a corner that lies on the tour already."),
    checks=[
        ("Which sentence do you repair first?", ["The last one", "The first false one", "The longest one"], 1,
         "Everything after it may rest on it. It may become true or unnecessary after the repair."),
        ("A proof says *by induction on the number of nodes, remove a node of the connected graph*. What do you check?", ["That the graph is small", "That the rest is still connected", "That the node has a neighbour"], 1,
         "The smaller case must fulfil the same conditions. Not every node can be removed without breaking the graph."),
        ("Your program fails on one example, and a special case makes it pass. What do you know?", ["The proof is repaired", "Only that this example passes", "The hole was small"], 1,
         "The example shows where the argument breaks. The repaired argument must cover all cases."),
    ],
    exit="B13-E04", prereqs=["B12-L04", "B13-L03"],
    card=("How do you repair a proof?", "Find the first false sentence with a small example, ask what it was for, and reach the same purpose in a way that is true."),
    glossary={"hole": "a step of a proof that does not follow from what came before", "round tour": "a closed walk that uses every street exactly once"},
)

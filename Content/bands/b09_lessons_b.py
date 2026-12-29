from authoring import lesson

lesson(
    id="B09-L05", title="Turn the story into pipes", skill="flow-modeling", minutes=40,
    objective="Model assignments, capacities and either-or decisions as a flow network, compute a maximum flow, and read a minimum cut as proof and as answer.",
    retrieve=("In bipartite matching an augmenting path takes an old pair back. Why is that necessary?",
              "An early pair may block a better plan. Taking it back is the only way to repair a decision without starting again."),
    first="""
    Water flows from a spring S to a town T. The pipes and their limits in litres: S→a 2, S→b 3, a→d 2, a→c 2, b→d 3, d→T 2, c→T 3.

    Send 2 litres along S→a→d→T. Now b has water, but it can only pass it to d, and the pipe d→T is full. Is that the end? No. Redirect the first 2 litres at a: let them take a→c→T instead of a→d→T. That frees d→T for 2 litres from b. Total 4.

    Could it be 5? Look at the pipes S→a and d→T, 2 + 2 = 4. Every way from S to T uses one of them. A set of pipes that separates S from T like this is called a **cut**, and any cut limits any flow.

    The surprising fact is that the largest flow always *equals* the smallest cut. So one computation answers two questions: how much can I send, and what is the cheapest way to separate two sides?
    """,
    build="""
    For every pipe u→v store the free capacity in both directions. Backwards it starts at 0. Sending x litres lowers the forward number by x and raises the backward number by x. The backward number means “this much can be taken back”.

    1. Search a way from S to T that uses only free capacity above 0.
    2. Send as much as the narrowest pipe on the way allows.
    3. Repeat until T cannot be reached.
    4. The places still reachable from S form one side of a smallest cut.

    | way | narrowest | total |
    |---|---|---|
    | S a d T | 2 | 2 |
    | S b d **a** c T | 2 | 4 |

    The second way uses d→a *backwards*. It takes back the 2 litres that went from a to d. Afterwards S still reaches b and d, but not a, c or T. The cut is {S→a, d→T} with 2 + 2 = 4.

    **Building blocks for models:**

    | in the story | in the network |
    |---|---|
    | a worker can take 3 tasks | S→worker with capacity 3 |
    | a pair is possible once | worker→task with capacity 1 |
    | a *place* has a limit | split it: in→out with that capacity |
    | a rule must never be broken | capacity infinite |
    """,
    reason="""
    **Why flow = cut:** let R be the places reachable at the end. T is not in R. Every pipe from R to the outside is full, otherwise its end would be reachable. Every pipe from outside into R is empty, otherwise the backward capacity would lead out. So the flow across the border equals the capacity of the pipes leaving R. No flow can exceed any cut, so both are optimal.

    **Whole numbers:** if all capacities are integers, each step sends an integer. So there is a maximum flow with integers only. That is why flows can model “take it or not”.

    **Cost:** shortest ways first gives O(V·E²) in the worst case (Edmonds–Karp). Dinic sends many shortest ways per round: O(V²·E), and O(E·√V) for unit-capacity matching networks. In contests a few thousand nodes with 10⁵ pipes are usually fine.

    **Either-or decisions as a cut:** each object ends on the S side or the T side. If object x on the T side costs c, add S→x with capacity c. If it costs d on the S side, add x→T with d. If separating x (S side) from y (T side) costs p, add x→y with p. The smallest cut is the cheapest decision. An infinite pipe x→y means: if x is on the S side, y must be too.

    **What cannot be modelled:** a penalty for being on the *same* side does not fit, unless the objects have two colours and you can swap the meaning for one colour.

    **Checking a model:** show both directions. Each legal plan gives a flow (or cut) with the same value, and each integer flow (or finite cut) gives a legal plan.

    **Languages:** store the pipes in one list, so that pipe e and its backward partner are e and e ^ 1. In Rust this avoids two mutable references. Use 64-bit capacities, and an “infinity” that is larger than the sum of all real capacities.
    """,
    code="""
    from collections import deque

    pipes = [("S", "a", 2), ("S", "b", 3), ("a", "d", 2), ("a", "c", 2),
             ("b", "d", 3), ("d", "T", 2), ("c", "T", 3)]
    free = {}
    for u, v, c in pipes:
        free.setdefault(u, {})[v] = c
        free.setdefault(v, {}).setdefault(u, 0)

    def search():
        came = {"S": None}
        queue = deque(["S"])
        while queue:
            u = queue.popleft()
            for v, c in free[u].items():
                if c > 0 and v not in came:
                    came[v] = u
                    queue.append(v)
        return came

    total = 0
    while "T" in (came := search()):
        way = ["T"]
        while came[way[-1]] is not None:
            way.append(came[way[-1]])
        way.reverse()
        amount = min(free[u][v] for u, v in zip(way, way[1:]))
        for u, v in zip(way, way[1:]):
            free[u][v] -= amount
            free[v][u] += amount
        total += amount
        print(" ".join(way), "+", amount)
    reached = search()
    cut = [(u, v, c) for u, v, c in pipes if u in reached and v not in reached]
    print("flow:", total)
    print("cut: ", cut, "=", sum(c for _, _, c in cut))
    """,
    lines={
        8: "The backward direction starts with 0. `setdefault` keeps a real pipe in the opposite direction if there is one.",
        16: "Only places with free capacity can be entered. Backward capacity counts as well.",
        27: "The narrowest pipe limits the whole way.",
        30: "This is the permission to change one's mind later. Without it the first bad choice is final.",
        33: "The last search failed to reach T. What it did reach is the S side of a smallest cut.",
        34: "Use the original capacities. Pipes that lead *into* the reached side do not count.",
    },
    predict=("The pipe d→T is widened from 2 to 10. What is the new maximum, and which cut proves it?",
             "5. The spring itself can only release 2 + 3 = 5 through S→a and S→b, and 5 litres do get through."),
    blanks=[(16, "c > 0", "Which pipes can be used by the search?"), (30, "free[v][u] += amount", "How does a later way take something back?"),
            (34, "u in reached and v not in reached", "Which pipes cross the border in the right direction?")],
    mistake=("""
    from collections import deque

    pipes = [("S", "a", 2), ("S", "b", 3), ("a", "d", 2), ("a", "c", 2),
             ("b", "d", 3), ("d", "T", 2), ("c", "T", 3)]
    free = {"T": {}}
    for u, v, c in pipes:
        free.setdefault(u, {})[v] = c

    def search():
        came = {"S": None}
        queue = deque(["S"])
        while queue:
            u = queue.popleft()
            for v, c in free[u].items():
                if c > 0 and v not in came:
                    came[v] = u
                    queue.append(v)
        return came

    total = 0
    while "T" in (came := search()):
        way = ["T"]
        while came[way[-1]] is not None:
            way.append(came[way[-1]])
        way.reverse()
        amount = min(free[u][v] for u, v in zip(way, way[1:]))
        for u, v in zip(way, way[1:]):
            free[u][v] -= amount
        total += amount
        print(" ".join(way), "+", amount)
    reached = search()
    cut = [(u, v, c) for u, v, c in pipes if u in reached and v not in reached]
    print("flow:", total)
    print("cut: ", cut, "=", sum(c for _, _, c in cut))
    """, "It stops with a flow of 2, although its own cut has the capacity 4. The two numbers must agree at the end. The first way blocks the pipe d→T, and nothing can be taken back.",
             "Add the amount to the backward direction of every pipe on the way."),
    checks=[
        ("At most 2 people may pass the crossing X. How do you model that?", ["Capacity 2 on every street at X", "Split X into X-in → X-out with capacity 2", "Remove all streets but 2"], 1,
         "The limit belongs to the place, not to single streets. All traffic must go through the inner pipe."),
        ("The maximum flow of an integer network is 7. What follows?", ["Some maximum flow uses only whole numbers", "Every maximum flow uses only whole numbers", "All capacities divide 7"], 0,
         "One integer solution exists. Others may split units between ways."),
        ("Taking project x forces you to buy tool y. Which pipe says so, if “taken” means the S side?", ["y→x infinite", "x→y infinite", "S→y infinite"], 1,
         "A cut with x on the S side and y on the T side would contain x→y and be infinitely expensive."),
    ],
    exit="B09-E05", transfer="B09-E20",
    card=("How do you prove that a flow is as large as possible?",
          "Show a cut with the same capacity. The places still reachable from the source after the last search give one."),
    glossary={"cut": "a split of all places into a source side and a target side; its capacity is the sum over pipes leaving the source side"},
    prereqs=["B08-L04", "B05-L01"],
)

lesson(
    id="B09-L06", title="Decide left or right without rounding", skill="geometry-robust", minutes=34,
    objective="Build geometric programs on exact integer sign tests and handle collinear, repeated and degenerate points on purpose.",
    retrieve=("How do you decide whether a/b < c/d for positive integers without division?",
              "Compare a·d with c·b. Both are exact integers."),
    first="""
    Stand at A = (0, 0) and look towards B = (4, 2). Is C = (3, 3) on your left or on your right?

    Compute (4 − 0)·(3 − 0) − (2 − 0)·(3 − 0) = 12 − 6 = 6. Positive means left. For C = (3, 1) you get 4 − 6 = −2, which means right. For C = (2, 1) you get 4 − 4 = 0: straight ahead, C lies on the line.

    This number is the **cross product**. It is twice the signed area of the triangle A B C. With integer coordinates it is an integer. So the three cases left, right and straight are decided *exactly*.

    Slopes look simpler: 2/4 against 3/3. But a vertical line has no slope, and rounding makes different slopes equal. The points (0, 0), (10⁹, 10⁹ − 1) and (2·10⁹ − 1, 2·10⁹ − 3) form a triangle of area ½. As floating-point numbers both slopes are 0.999999999, and the corner in the middle disappears.
    """,
    build="""
    turn(A, B, C) = (Bx − Ax)·(Cy − Ay) − (By − Ay)·(Cx − Ax)

    **Convex hull** of a set of points: the corners of the tightest rubber band around them.

    1. Remove repeated points and sort the rest by x, then y.
    2. Lower chain: go from left to right. Before adding p, remove the last point as long as the last two points and p do not turn left (turn ≤ 0).
    3. Upper chain: the same from right to left.
    4. Join both chains. The last point of each chain is the first of the other, so leave it out.

    For the points (0,0), (2,0), (4,0), (4,4), (0,4), (2,2), (4,0) the lower chain develops like this:

    | next point | removed | chain |
    |---|---|---|
    | (0,0) | – | (0,0) |
    | (0,4) | – | (0,0) (0,4) |
    | (2,0) | (0,4) | (0,0) (2,0) |
    | (2,2) | – | (0,0) (2,0) (2,2) |
    | (4,0) | (2,2), (2,0) | (0,0) (4,0) |
    | (4,4) | – | (0,0) (4,0) (4,4) |

    **Invariant:** the chain turns strictly left at every inner point, and no point seen so far lies below it.

    (2,0) is on the edge and is no corner, so it is removed. That is what the = in ≤ does.
    """,
    reason="""
    **Correct:** a point p that is removed lies above or on the segment between its neighbours in the chain, so it is not a corner of the band from below. At the end the chain turns left everywhere, so it is convex, and all points lie on or above it.

    **Cost:** O(n log n) for sorting. Each point is added and removed at most once per chain.

    **Degenerate inputs** are part of the problem, not exceptions:

    - One point, or many copies of it: the hull is one point.
    - All points on one line: the hull has two corners and area 0. A loop over “all edges” sees the same segment twice.
    - Several points with the same x: the second sort key y is needed.

    Decide for each task what should happen there: does a point on the border count as inside? Is a touching corner a crossing?

    **Size of the numbers:** differences of coordinates up to 10⁹ reach 2·10⁹, products 4·10¹⁸, and the difference of two products 8·10¹⁸. That still fits into a signed 64-bit integer (9.2·10¹⁸). With 2·10⁹ as the limit it does not.

    **When floats are fine:** lengths and angles that are only printed. Compute decisions first with integers, and take the square root at the very end. Never compare two floats for equality to decide a case.

    **Angles:** instead of `atan2`, sort directions by half plane first and by the sign of the cross product second. Then equal directions really are equal.

    **Languages:** Python integers are exact at any size. In C++ the product of two `int` values overflows long before it is stored in a `long long`; convert first. In Rust use `i64` or `i128`. Debug builds report an overflow, release builds wrap silently.
    """,
    code="""
    def turn(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def hull(points):
        p = sorted(set(points))
        if len(p) <= 2:
            return p
        chains = []
        for run in (p, p[::-1]):
            chain = []
            for q in run:
                while len(chain) >= 2 and turn(chain[-2], chain[-1], q) <= 0:
                    chain.pop()
                chain.append(q)
            chains += chain[:-1]
        return chains

    def double_area(corners):
        return sum(turn((0, 0), a, b) for a, b in zip(corners, corners[1:] + corners[:1]))

    square = [(0, 0), (2, 0), (4, 0), (4, 4), (0, 4), (2, 2), (4, 0)]
    line = [(0, 0), (1, 1), (3, 3), (2, 2)]
    big = 10 ** 9
    thin = [(0, 0), (big, big - 1), (2 * big - 1, 2 * big - 3)]
    for points in (square, line, [(5, 5), (5, 5)], thin):
        corners = hull(points)
        print("corners:", corners, " area:", double_area(corners) / 2)
    """,
    lines={
        2: "Six subtractions and multiplications, no division. With integers the sign is exact.",
        5: "`set` removes repeated points. A repeated point would give a turn of 0 with everything.",
        6: "With one or two different points there is nothing to walk around.",
        12: "`<= 0` removes points in the middle of an edge. With `< 0` they would stay as false corners.",
        15: "The last point of a chain starts the other chain. Keep it only once.",
        19: "Twice the area stays an integer. Divide only for printing.",
    },
    predict=("What does the program print for four points on one line?",
             "The two end points, (0, 0) and (3, 3), and the area 0. Each chain consists of the same two points, and each contributes one."),
    blanks=[(2, "(b[1] - a[1]) * (c[0] - a[0])", "Which product is subtracted?"), (12, "<= 0", "When is the last point no corner?"),
            (15, "chain[:-1]", "Which point would appear twice?")],
    mistake=("""
    def slope(a, b):
        return (b[1] - a[1]) / (b[0] - a[0]) if b[0] != a[0] else float("inf")

    def hull(points):
        p = sorted(set(points))
        if len(p) <= 2:
            return p
        chains = []
        for run in (p, p[::-1]):
            chain = []
            for q in run:
                while len(chain) >= 2 and slope(chain[-1], q) <= slope(chain[-2], chain[-1]):
                    chain.pop()
                chain.append(q)
            chains += chain[:-1]
        return chains

    square = [(0, 0), (2, 0), (4, 0), (4, 4), (0, 4), (2, 2), (4, 0)]
    line = [(0, 0), (1, 1), (3, 3), (2, 2)]
    big = 10 ** 9
    thin = [(0, 0), (big, big - 1), (2 * big - 1, 2 * big - 3)]
    for points in (square, line, [(5, 5), (5, 5)], thin):
        print("corners:", hull(points))
    """, "The first three shapes come out right, and that is why the fault survives testing. The thin triangle has only two corners left: after rounding both slopes are equal, so the middle corner is thrown away.",
             "Use the sign of the cross product. It treats all directions alike and is exact for integers."),
    checks=[
        ("turn(A, B, C) = 0. What do you know?", ["C lies on the line through A and B, if A ≠ B", "C lies between A and B", "A = B = C"], 0,
         "It may also lie outside the segment. “Between” needs a second test, for example with the coordinates."),
        ("Coordinates go up to 10⁶. Which type is safe for the cross product in C++?", ["int", "long long", "float"], 1,
         "Products reach 4·10¹², more than an int holds and more digits than a float stores."),
        ("You want to keep points that lie in the middle of a hull edge. Which change is right?", ["Pop while turn < 0", "Pop while turn ≤ 0", "Sort by y first"], 0,
         "Then collinear points stay. Be careful: if *all* points are collinear, both chains contain all of them."),
    ],
    exit="B09-E06",
    card=("How do you decide exactly whether C is left of the line A→B, and which case must you treat on purpose?",
          "By the sign of (B − A) × (C − A), computed in integers. The value 0 means collinear and needs its own rule."),
    glossary={"cross product": "twice the signed area of a triangle; its sign tells left, right or straight", "convex hull": "the smallest convex shape that contains all points"},
    prereqs=["B02-L07", "B03-L04"],
)

lesson(
    id="B09-L07", title="Averages that add up", skill="expected-value", minutes=34,
    objective="Compute expected values by splitting them into simple parts, and by solving equations between states, including states that can return to themselves.",
    retrieve=("A die shows 1 to 6 with equal chances. What is the average result, and must it be a possible result?",
              "3.5. The average does not have to be a value that can occur."),
    first="""
    Toss three fair coins in a row. How many *changes* between neighbours do you expect, such as heads–tails?

    List all 8 results: HHH 0, HHT 1, HTH 2, HTT 1, THH 1, THT 2, TTH 1, TTT 0. The average is 8/8 = 1.

    Shorter: look at one neighbouring pair. It differs with chance ½, so it contributes ½ on average. There are two pairs. ½ + ½ = 1.

    The two pairs share the middle coin, but that does not matter. The average of a sum is *always* the sum of the averages. This is **linearity of expectation**. With 1000 coins the list has 2¹⁰⁰⁰ rows, and the short way still takes one line: 999 · ½.

    It works for sums only. The average of a maximum or of a product is a different matter.
    """,
    build="""
    **First tool: indicators.** Write the quantity as a sum of 0/1 questions. The average of a 0/1 question is the chance of “yes”. Add the chances.

    **Second tool: states.** A piece stands on square 0 of a board with the squares 0 to 4. Each turn a die shows 1, 2 or 3, each with chance ⅓. If the piece would go beyond square 4, it stays where it is. How many turns does it take on average to reach 4?

    Let E(i) be the average number of further turns from square i. E(4) = 0. From square i one turn is used, then:

    E(i) = 1 + Σ over the possible moves of ⅓·E(i + d) + (number of impossible moves)·⅓·E(i)

    | i | possible moves | equation | E(i) |
    |---|---|---|---|
    | 3 | 1 | E = 1 + ⅓·0 + ⅔·E | 3 |
    | 2 | 1, 2 | E = 1 + ⅓·3 + ⅓·0 + ⅓·E | 3 |
    | 1 | 1, 2, 3 | E = 1 + ⅓·(3 + 3 + 0) | 3 |
    | 0 | 1, 2, 3 | E = 1 + ⅓·(3 + 3 + 3) | 4 |

    1. Name the states. 2. Write one equation per state: one step plus the average over what follows. 3. Bring E(i) to one side. 4. Solve in an order in which the right side is known.
    """,
    reason="""
    **Linearity, why:** E(X + Y) = Σ chance(result)·(X + Y). Split the sum into two sums. Nothing about independence is used.

    **State equations, why:** group all future courses by their first step. In each group the rest behaves like a fresh start from the next state, because the future depends only on the state.

    **Self-loops:** with chance p of leaving a state in a turn, the average waiting time is 1/p. In the table, square 3 is left with chance ⅓, so it takes 3 turns. The term with E(i) on the right side is easy to forget, and then the result is too small.

    **Is the average finite?** Yes, if the goal can be reached from every reachable state in a finite system. If some state cannot reach the goal, the equations may still have a solution, but it means nothing.

    **What does not split:** E(max(X, Y)) ≠ max(E(X), E(Y)). E(X·Y) = E(X)·E(Y) only if X and Y are independent, or at least uncorrelated. For whole numbers X ≥ 0 a useful trick is E(X) = Σ over t ≥ 1 of chance(X ≥ t).

    **Cycles between states:** if states can lead to one another in circles, the equations form a linear system. General elimination costs O(n³). Often there is a better order or a formula, for example on trees.

    **Exact or approximate:** with floats, a relative error of about 10⁻⁹ is typical, but subtracting nearly equal numbers loses digits. Many tasks ask for the result modulo a prime. Then a fraction a/b means a·b⁻¹ mod p, and the same equations work.

    **Languages:** Python has `Fraction` for exact tests on small cases. In C++ and Rust, keep sums of floats in `double` or `f64`, or use modular integers with 64-bit products.
    """,
    code="""
    from fractions import Fraction as F
    from itertools import product

    coins = 6
    by_pairs = (coins - 1) * F(1, 2)
    rows = list(product("HT", repeat=coins))
    by_list = F(sum(a != b for row in rows for a, b in zip(row, row[1:])), len(rows))
    print("changes in 6 tosses:", by_pairs, "=", by_list)

    goal, sides = 4, 3
    turns = [F(0)] * (goal + 1)
    for i in range(goal - 1, -1, -1):
        moves = min(sides, goal - i)                     # moves that stay on the board
        ahead = sum(turns[i + d] for d in range(1, moves + 1))
        turns[i] = (sides + ahead) / moves               # E = 1 + ahead/sides + (sides - moves)/sides * E
    print("turns from each square:", *turns)

    chance, average = {0: 1.0}, 0.0                      # check: add up P(not finished after t turns)
    for _ in range(400):
        average += sum(chance.values())
        after = {}
        for i, p in chance.items():
            for d in range(1, sides + 1):
                j = i + d if i + d <= goal else i
                if j != goal:
                    after[j] = after.get(j, 0) + p / sides
        chance = after
    print("check from square 0:", round(average, 9))
    """,
    lines={
        5: "Five neighbouring pairs, each different with chance ½. The pairs overlap, and it does not matter.",
        7: "The same number from the full list of 64 rows. For more coins only the first way remains possible.",
        12: "From the goal backwards. All squares ahead are finished before square i needs them.",
        15: "The equation after collecting E(i): multiply by `sides`, move the self-loop to the left, and divide by `moves`.",
        20: "E(T) = Σ chance(T > t). This check uses no equation, so it is independent of the formula above.",
        24: "A move beyond the goal is not made. The piece keeps its square but the turn is used up.",
    },
    predict=("The die now has only the side 1. How many turns does it take from square 0?",
             "4. There is one possible move from each square, and it always works, so E(i) = 1 + E(i + 1)."),
    blanks=[(13, "min(sides, goal - i)", "How many moves are possible from square i?"), (15, "(sides + ahead) / moves", "What is left when E(i) stands alone on the left?"),
            (12, "range(goal - 1, -1, -1)", "In which order are the right sides known?")],
    mistake=("""
    from fractions import Fraction as F

    goal, sides = 4, 3
    turns = [F(0)] * (goal + 1)
    for i in range(goal - 1, -1, -1):
        moves = min(sides, goal - i)
        ahead = sum(turns[i + d] for d in range(1, moves + 1))
        turns[i] = 1 + ahead / moves
    print("turns from each square:", *turns)
    """, "It averages over the possible moves only and forgets the turns in which the piece stays. Square 3 gets 1 turn instead of 3, and the start gets 22/9 instead of 4.",
             "Write the full equation with all three results of the die, including the one that leads back to the same square."),
    checks=[
        ("Ten people each put a hat in a box and take one at random. How many get their own hat on average?", ["1", "0.1", "It depends on the order of taking"], 0,
         "Each person has chance 1/10, and 10 · 1/10 = 1. The events are not independent, but only the sum matters."),
        ("An attempt works with chance 1/5. How many attempts are needed on average until the first success?", ["2.5", "4", "5"], 2,
         "E = 1 + 4/5·E gives E = 5."),
        ("Two machines need 4 hours each on average, with random variation. They run in parallel. When are both finished on average?",
         ["after 4 hours", "later than 4 hours", "earlier than 4 hours"], 1, "The later one decides. A delay of one machine is not made up by the other being early."),
    ],
    exit="B09-E07", transfer="B09-E21",
    card=("When may you add expected values, and what do you write for a state that can lead back to itself?",
          "Always, even for dependent parts. For a self-loop, put E on both sides and solve: E = 1 + (1 − p)·E + p·(what follows)."),
    glossary={"expected value": "the average over all results, weighted by their chances", "indicator": "a quantity that is 1 if something happens and 0 otherwise"},
    prereqs=["B06-L05", "B06-L08"],
)

lesson(
    id="B09-L08", title="Pay a little on both sides", skill="sqrt-decomposition", minutes=34,
    objective="Balance two costs with a block size near √n: move a window through sorted questions, or treat small and large objects differently.",
    retrieve=("A window with a count per value moves by one position. What changes?",
              "One value enters or leaves. Its count changes by 1, and every summary that depends only on counts can be repaired in O(1)."),
    first="""
    An array has 100,000 numbers. There are 100,000 questions of the form: how many pairs of equal numbers lie between position l and r?

    Moving a window by one step is cheap. But if the questions arrive in random order, both ends jump back and forth, on average about 27,000 positions per question. That is more than 5 billion steps in total.

    Sorting the questions by l helps the left end, but then the right end jumps. Sorting by r helps the right end only.

    The compromise: cut the positions into blocks of length 316. Sort the questions by the *block* of l, and inside a block by r. Within a block, the left end moves at most 316 steps per question, and the right end only moves forward, at most 100,000 steps per block. There are 316 blocks. Each end makes about 32 million steps in total. That is Mo's method.
    """,
    build="""
    1. Choose a block length B near n / √q.
    2. Sort the questions by (l div B, r). In every second block sort r downwards. This saves the way back.
    3. Keep a window [L, R) with the count of every value and the current answer.
    4. For each question, first *extend* the window at both ends, then shrink it. Store the answer under the number of the question.

    For the sequence 1 2 1 1 2, adding a value that occurs c times creates c new pairs. Removing a value that then occurs c times destroys c pairs.

    | step | window | counts | pairs |
    |---|---|---|---|
    | question 0–2 | 1 2 1 | 1:2, 2:1 | 1 |
    | extend right | 1 2 1 1 | 1:3, 2:1 | 3 |
    | extend right | 1 2 1 1 2 | 1:3, 2:2 | 4 |
    | shrink left | 2 1 1 2 | 1:2, 2:2 | 2 |

    **Invariant:** between two moves, the counts and the answer describe exactly the numbers in the window.

    **The second form: small and large.** If the groups have a total size of m, at most m/B groups are larger than B. Handle small groups directly with at most B steps. For the few large ones keep prepared results.
    """,
    reason="""
    **Cost of the moves:** q questions move the left end at most 2B each: O(q·B). In each of the n/B blocks the right end runs once through the array: O(n²/B). Both parts are equal for B = n/√q, and the sum is O(n·√q). For n = q = 10⁵ this is at most about 6·10⁷ simple steps. Random questions need less, about 2.6·10⁷.

    **Why extend before shrinking?** Otherwise L can pass R for a moment. The window is then “negative”, counts drop below 0, and formulas with counts give wrong values. Extending first avoids that.

    **Requirement:** adding *and* removing must both be cheap. For the number of different values this is true. For a maximum, removing is not. Then use a variant that only adds and rolls back.

    **All questions must be known in advance.** If they depend on earlier answers or the array changes, this method does not work directly.

    **The balance is the idea.** Two costs, one grows with B and the other falls with B. Their sum is smallest near the point where they are equal. If a move costs log n on one side and O(1) on the other, the best B is not √n but slightly shifted.

    **Compare:** an O(log n) structure is better when it exists, about 17 against 316 steps. Square-root methods shine where no such structure fits, because their requirements are so small.

    **Languages:** a move costs roughly 0.1 microseconds in Python, so 2.6·10⁷ moves took 2 to 3 seconds in our measurement. A C++ version took 0.7 seconds including input. Replace values by ranks first, so that the counts sit in an array. That saves a hash lookup in every single move.
    """,
    code="""
    from math import isqrt
    from random import Random

    def equal_pairs(a, questions, ordered=True):
        block = max(1, len(a) // max(1, isqrt(len(questions))))
        order = list(range(len(questions)))
        if ordered:
            def key(i):
                l, r = questions[i]
                b = l // block
                return b, -r if b % 2 else r
            order.sort(key=key)
        count = [0] * (max(a) + 1)
        L = R = pairs = steps = 0                 # the window is a[L:R]
        answers = [0] * len(questions)
        for i in order:
            l, r = questions[i][0], questions[i][1] + 1
            steps += abs(L - l) + abs(R - r)
            while L > l:
                L -= 1
                pairs += count[a[L]]
                count[a[L]] += 1
            while R < r:
                pairs += count[a[R]]
                count[a[R]] += 1
                R += 1
            while L < l:
                count[a[L]] -= 1
                pairs -= count[a[L]]
                L += 1
            while R > r:
                R -= 1
                count[a[R]] -= 1
                pairs -= count[a[R]]
            answers[i] = pairs
        return answers, steps

    print(equal_pairs([1, 2, 1, 1, 2], [(0, 2), (0, 4), (1, 4)])[0])
    rng = Random(1)
    a = [rng.randrange(50) for _ in range(2000)]
    questions = [tuple(sorted(rng.sample(range(2000), 2))) for _ in range(2000)]
    good, plain = equal_pairs(a, questions), equal_pairs(a, questions, ordered=False)
    print("same answers:", good[0] == plain[0])
    print("steps in given order:", plain[1], " in block order:", good[1])
    """,
    lines={
        5: "n / √q balances both ends. The outer `max` keeps the length at least 1 for tiny inputs.",
        11: "In odd blocks the right end walks back down. The next block continues from there instead of returning first.",
        21: "Count first, then add. The new number pairs with those that are already inside.",
        28: "Remove first, then count. It loses exactly the pairs with the ones that remain.",
        35: "Answers are computed in a different order from the input. The index puts each one back in its place.",
    },
    predict=("For 2000 questions on 2000 numbers, how many times fewer steps does the block order need, roughly: 2, 30 or 500?",
             "About 30. The given order needs around 2.1 million steps and the block order around 75,000."),
    blanks=[(5, "len(a) // max(1, isqrt(len(questions)))", "Which block length balances both costs?"), (11, "b, -r if b % 2 else r", "By what are the questions sorted?"),
            (35, "answers[i] = pairs", "Where does this answer belong?")],
    mistake=("""
    def equal_pairs(a, questions):
        count = [0] * (max(a) + 1)
        L = R = pairs = 0
        answers = []
        for l, r in sorted(questions):
            r += 1
            while R < r:
                count[a[R]] += 1
                pairs += count[a[R]]
                R += 1
            while L < l:
                pairs -= count[a[L]]
                count[a[L]] -= 1
                L += 1
            while R > r:
                R -= 1
                pairs -= count[a[R]]
                count[a[R]] -= 1
            answers.append(pairs)
        return answers

    print(equal_pairs([1, 2, 1, 1, 2], [(0, 2), (0, 4), (1, 4)]))
    """, "It prints 4, 9 and 6 instead of 1, 4 and 2. The number that just entered is counted as its own partner.",
             "Read the count *before* adding a number, and *after* removing one."),
    checks=[
        ("n = 10⁵ and q = 100. Which block length is sensible?", ["10", "316", "10,000"], 2,
         "n/√q = 10⁵/10. With few questions the left end may move further, and there should be few blocks."),
        ("Which quantity is unsuitable for this window method?", ["Number of different values", "Largest value", "Sum of squares of the counts"], 1,
         "When the largest value leaves the window, the counts alone do not give the next largest in O(1)."),
        ("A graph has 10⁵ edges. How many nodes can have more than 450 neighbours?", ["at most 444", "at most 100,000", "exactly 450"], 0,
         "The degrees add up to 2·10⁵, and 2·10⁵ / 450 ≈ 444."),
    ],
    exit="B09-E08", transfer="B09-E19",
    card=("How are the questions ordered in Mo's method, and why does it cost O(n·√q)?",
          "By the block of l, then by r. The left end moves at most two block lengths per question, the right end once through the array per block."),
    prereqs=["B04-L02", "B07-L07"],
)

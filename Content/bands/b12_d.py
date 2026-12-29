from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def table(n, beats):
    return f"{n}\n" + "".join("".join("1" if beats(i, j) else "0" for j in range(n)) + "\n" for i in range(n))


def gen_e04(rng, i):
    n = rng.randint(3, 8) if i < 12 else 60
    rank = list(range(n))
    rng.shuffle(rank)
    upset = [0.15, 0.3, 0.5][i % 3]
    win = [[False] * n for _ in range(n)]
    for a in range(n):
        for b in range(a):
            w = (rank[a] < rank[b]) != (rng.random() < upset)
            win[a][b], win[b][a] = w, not w
    return table(n, lambda a, b: win[a][b])


E04 = r"""
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    beats = data[1:1 + n]

    chain = []
    for v in range(n):
        at = 0
        while at < len(chain) and beats[v][chain[at]] == "0":
            at += 1
        chain.insert(at, v)

    first = next((i for i in range(2, n) if beats[chain[i]][chain[0]] == "1"), None)
    if first is None:
        print(-1)
        return
    ring = chain[:first + 1]
    waiting = []
    for v in chain[first + 1:]:
        waiting.append(v)
        m = len(ring)
        for x in range(m):
            if beats[v][ring[x]] == "1" and beats[ring[x - 1]][waiting[0]] == "1":
                ring = ring[:x] + waiting + ring[x:]
                waiting = []
                break
    if waiting:
        print(-1)
    else:
        print(*[v + 1 for v in ring])

main()
"""

exercise(
    id="B12-E04", slot="guided", title="A closed circle of winners", family="b12-circle-of-winners", skill="constructive-proof", level=2800, minutes=70,
    statement="""
    In a chess club every member has played every other member exactly once, and no game was drawn. For the anniversary photo all `n` members should stand in one circle so that each member has beaten the neighbour on the right.

    Find such a circle, or say that there is none.
    """,
    input="First line `n`. Then `n` lines of `n` characters. Character `j` of line `i` is `1` if member `i` beat member `j`, otherwise `0`. The diagonal is `0`.",
    output="The members in the order of the circle, starting anywhere, or `-1`. Each printed member has beaten the next one, and the last has beaten the first. Any correct circle is accepted.",
    constraints="3 ≤ n ≤ 2000. For i ≠ j exactly one of the two characters (i, j) and (j, i) is `1`.",
    samples=["4\n0110\n0010\n0001\n1100\n"],
    tests=["3\n010\n001\n100\n", "3\n011\n001\n000\n", "5\n01110\n00111\n00011\n00001\n10000\n",
           "6\n010000\n001000\n100000\n111010\n111001\n111100\n", "4\n0100\n0011\n1001\n1000\n", "5\n01011\n00100\n10001\n01101\n01000\n"],
    gen=gen_e04, n=14,
    solution=E04,
    oracle=r"""
    import sys
    data = sys.stdin.read().split()
    n = int(data[0])
    win = [[c == "1" for c in row] for row in data[1:]]

    def reach(forward):
        seen, todo = {0}, [0]
        while todo:
            v = todo.pop()
            for w in range(n):
                if w not in seen and (win[v][w] if forward else win[w][v]):
                    seen.add(w)
                    todo.append(w)
        return len(seen) == n

    if not (reach(True) and reach(False)):
        print(-1)
    else:
        ring = next([a, b, c] for a in range(n) for b in range(n) if win[a][b] for c in range(n) if win[b][c] and win[c][a])
        while len(ring) < n:
            rest = [v for v in range(n) if v not in ring]
            for v in rest:
                spot = [i for i in range(len(ring)) if win[ring[i - 1]][v] and win[v][ring[i]]]
                if spot:
                    ring.insert(spot[0], v)
                    break
            else:
                above = [v for v in rest if win[v][ring[0]]]
                below = [v for v in rest if not win[v][ring[0]]]
                b, a = next((b, a) for b in below for a in above if win[b][a])
                ring += [b, a]
        print(*[v + 1 for v in ring])
    """,
    checker=r"""
    def check(inp, out, expected):
        rows = inp.split()
        n, beats = int(rows[0]), rows[1:]
        try:
            got = [int(x) for x in out.split()]
        except ValueError:
            return False
        none = expected.split() == ["-1"]
        if got == [-1] or none:
            return got == [-1] and none
        if sorted(got) != list(range(1, n + 1)):
            return False
        return all(beats[got[i - 1] - 1][got[i] - 1] == "1" for i in range(n))
    """,
    wrong=[("prints the line of winners and never closes it", swap(E04, "first = next(", "print(*[v + 1 for v in chain])\n    return\n    first = next(")),
           ("sorts the members by number of wins", r"""
    import sys
    data = sys.stdin.read().split()
    n = int(data[0])
    print(*sorted(range(1, n + 1), key=lambda v: -data[v].count("1")))
    """),
           ("gives up when a single member cannot be inserted alone", swap(E04, "    if waiting:\n        print(-1)", "    if waiting or len(ring) < n:\n        print(-1)").replace(
               "        waiting.append(v)", "        waiting = [v]"))],
    hints=[
        "First forget the circle. Can the members always stand in a *line* so that each has beaten the next one? Build it by inserting one member at a time.",
        "Suppose the line is 1, 2, 3, 4 and member 3 beat member 1. Then 1, 2, 3 already form a circle. Member 4 lost to 3. Where can 4 enter if 4 beat member 2?",
        "Keep a circle of the first members of the line, and a list of waiting members directly after it. No waiting member has beaten anybody in the circle.",
        "Lists are enough, because n is 2000 and O(n²) table lookups are allowed. The order of the line guarantees that each waiting member beats the next one.",
        "Build the line. Find the first member after position 1 that beat the head: this gives the first circle. Then take the following members one at a time, add each to the waiting list, and look for a place x in the circle with: v beats ring[x], and ring[x−1] beats the first waiting member. Insert the whole waiting list there. If people still wait at the end, print −1.",
        "The test is `beats[v][ring[x]] == \"1\" and beats[ring[x - 1]][waiting[0]] == \"1\"`. In Python `ring[-1]` closes the circle for x = 0.",
    ],
    proof="""
    **Line.** Insert v before the first member u of the line that v has beaten. Everybody before u has beaten v, so both new neighbours are right. If there is no such u, put v at the end.

    **First circle.** Let the line be c₀, c₁, …. If nobody beat c₀, no circle exists, because the neighbour on the left of c₀ must have beaten c₀. Otherwise take the smallest i with c_i beating c₀. Then i ≥ 2, since c₀ beat c₁, and c₀ … c_i is a circle.

    **Growing.** Claim: before each step the circle R contains the first members of the line, and W is the list of the members after them, none of whom has beaten anybody in R. Let v be the next member. If v has beaten nobody in R, then v joins W and the claim holds. Otherwise there are two cases. *W was empty.* The last line member inside R has beaten v, and v has beaten someone in R. Going round R, somewhere a member who beat v is followed by a member whom v beat. That gap accepts v. *W was not empty.* Its first member w has beaten nobody in R, so every member of R has beaten w. Take any x with v beating x. The member before x has beaten w, so the list W, v fits in front of x. Inside the list each member has beaten the next one because they are neighbours in the line. In both cases the test in the program finds a gap, R grows by all waiting members, and W becomes empty.

    **When people still wait at the end,** W is a nonempty group that has beaten nobody outside it. A full circle would have to leave W at some place, from a member of W who has beaten a member of R. So no circle exists and −1 is right.
    """,
    complexity="O(n²) time, because each member scans the line once and the circle once. O(n²) characters of input, O(n) further memory.",
    failure="Trying to insert each remaining member alone. A member who has beaten nobody in the circle cannot enter alone, but can enter together with a later member who has.",
    transfer_q="The proof shows more: if a circle of all n exists, then circles of every length from 3 to n exist. How would you change the program to print one circle of each length?",
)


def gen_e05(rng, i):
    n, top = rng.randint(1, 5), rng.randint(1, 4)
    while (top + 1) ** n > 1100:
        n -= 1
    m = rng.randint(1, [6, 10, 14][i % 3])
    secret = [rng.randint(0, top) for _ in range(n)]
    rows = []
    while len(rows) < m:
        kind, a, b = rng.choice("ABC"), rng.randrange(n), rng.randrange(n)
        p, q = rng.randint(0, top), rng.randint(0, top)
        ok = {"A": secret[a] >= p or secret[b] >= q, "B": secret[a] <= p or secret[b] <= q, "C": secret[a] >= p or secret[b] <= q}[kind]
        if ok or (i % 2 and rng.random() < 0.35):
            rows.append(f"{kind} {a + 1} {p} {b + 1} {q}\n")
    return f"{n} {top} {m}\n" + "".join(rows)


E05 = r"""
import sys

def main():
    data = sys.stdin.read().split()
    n, top, m = int(data[0]), int(data[1]), int(data[2])
    wide = top + 2
    total = 2 * n * wide
    out = [[] for _ in range(total)]

    def at_least(i, t):      # literal: level of i is >= t
        return 2 * (i * wide + t)

    def either(a, b):        # clause: a or b
        out[a ^ 1].append(b)
        out[b ^ 1].append(a)

    for i in range(n):
        either(at_least(i, 0), at_least(i, 0))
        either(at_least(i, top + 1) ^ 1, at_least(i, top + 1) ^ 1)
        for t in range(top + 1):
            either(at_least(i, t + 1) ^ 1, at_least(i, t))
    for j in range(3, 3 + 5 * m, 5):
        kind = data[j]
        a, p, b, q = int(data[j + 1]) - 1, int(data[j + 2]), int(data[j + 3]) - 1, int(data[j + 4])
        first = at_least(a, p + 1) ^ 1 if kind == "B" else at_least(a, p)
        second = at_least(b, q) if kind == "A" else at_least(b, q + 1) ^ 1
        either(first, second)

    # Tarjan without recursion: components are numbered from the sinks upwards
    seen = [0] * total
    low = [0] * total
    comp = [-1] * total
    at = [0] * total
    clock = groups = 0
    open_nodes = []
    for root in range(total):
        if seen[root]:
            continue
        path = [root]
        while path:
            v = path[-1]
            if at[v] == 0:
                clock += 1
                seen[v] = low[v] = clock
                open_nodes.append(v)
            if at[v] < len(out[v]):
                w = out[v][at[v]]
                at[v] += 1
                if not seen[w]:
                    path.append(w)
                elif comp[w] < 0:
                    low[v] = min(low[v], seen[w])
                continue
            path.pop()
            if path:
                low[path[-1]] = min(low[path[-1]], low[v])
            if low[v] == seen[v]:
                while True:
                    w = open_nodes.pop()
                    comp[w] = groups
                    if w == v:
                        break
                groups += 1
            at[v] = -1
    if any(comp[x] == comp[x + 1] for x in range(0, total, 2)):
        print("IMPOSSIBLE")
        return
    print(*[max(t for t in range(top + 1) if comp[at_least(i, t)] < comp[at_least(i, t) ^ 1]) for i in range(n)])

main()
"""

exercise(
    id="B12-E05", slot="guided", title="Dimmers with house rules", family="b12-dimmer-levels", skill="uncommon-reductions", level=2830, minutes=75,
    statement="""
    A theatre has `n` dimmers. Each one is set to a whole level from 0 to `K`. The lighting crew has collected `m` rules. Each rule names two dimmers and says that at least one of two things must be true:

    - `A i p j q`: dimmer `i` is at level `p` or higher, or dimmer `j` is at level `q` or higher.
    - `B i p j q`: dimmer `i` is at level `p` or lower, or dimmer `j` is at level `q` or lower.
    - `C i p j q`: dimmer `i` is at level `p` or higher, or dimmer `j` is at level `q` or lower.

    Find levels that satisfy all the rules, or report that this is impossible.
    """,
    input="First line `n`, `K` and `m`. Then `m` lines, one rule each.",
    output="One line with the `n` levels, or `IMPOSSIBLE`. Any correct setting is accepted.",
    constraints="1 ≤ n, 1 ≤ K, n·(K + 2) ≤ 2·10^5, 1 ≤ m ≤ 2·10^5, 0 ≤ p, q ≤ K. i = j is allowed.",
    samples=["3 4 5\nA 1 3 2 2\nB 1 1 3 2\nC 3 4 2 1\nA 3 1 3 1\nB 2 0 1 2\n"],
    tests=["1 1 2\nA 1 1 1 1\nB 1 0 1 0\n", "1 3 2\nA 1 2 1 2\nB 1 2 1 2\n", "2 2 3\nA 1 2 1 2\nB 1 1 2 1\nA 2 1 2 1\n",
           "2 2 3\nA 1 2 1 2\nB 1 1 2 1\nA 2 2 2 2\n", "2 3 4\nC 1 3 2 0\nC 2 3 1 0\nA 1 1 2 1\nB 1 2 2 3\n",
           "3 1 4\nC 2 1 1 0\nC 3 1 2 0\nC 1 1 3 0\nA 1 1 2 1\n"],
    gen=gen_e05, n=14,
    solution=E05,
    oracle=r"""
    import itertools
    n, top, m = map(int, input().split())
    rules = []
    for _ in range(m):
        kind, i, p, j, q = input().split()
        rules.append((kind, int(i) - 1, int(p), int(j) - 1, int(q)))

    def fine(a):
        for kind, i, p, j, q in rules:
            first = a[i] <= p if kind == "B" else a[i] >= p
            second = a[j] >= q if kind == "A" else a[j] <= q
            if not (first or second):
                return False
        return True

    print(next((" ".join(map(str, a)) for a in itertools.product(range(top + 1), repeat=n) if fine(a)), "IMPOSSIBLE"))
    """,
    checker=r"""
    def check(inp, out, expected):
        lines = inp.split("\n")
        n, top, m = map(int, lines[0].split())
        none = expected.split() == ["IMPOSSIBLE"]
        if none or out.split() == ["IMPOSSIBLE"]:
            return none and out.split() == ["IMPOSSIBLE"]
        try:
            a = [int(x) for x in out.split()]
        except ValueError:
            return False
        if len(a) != n or not all(0 <= x <= top for x in a):
            return False
        for row in lines[1:1 + m]:
            kind, i, p, j, q = row.split()
            x, y, p, q = a[int(i) - 1], a[int(j) - 1], int(p), int(q)
            first = x <= p if kind == "B" else x >= p
            second = y >= q if kind == "A" else y <= q
            if not (first or second):
                return False
        return True
    """,
    wrong=[("draws each rule as one arrow and forgets the reversed one", swap(E05, "        out[b ^ 1].append(a)\n", "")),
           ("does not tie neighbouring levels together", swap(E05, """        for t in range(top + 1):
            either(at_least(i, t + 1) ^ 1, at_least(i, t))
""", "")),
           ("chooses a level per dimmer by looking at one rule at a time", r"""
    n, top, m = map(int, input().split())
    a = [0] * n
    for _ in range(m):
        kind, i, p, j, q = input().split()
        i, p, j, q = int(i) - 1, int(p), int(j) - 1, int(q)
        first = a[i] <= p if kind == "B" else a[i] >= p
        second = a[j] >= q if kind == "A" else a[j] <= q
        if not (first or second):
            a[i] = p
    print(*a)
    """)],
    hints=[
        "A dimmer has K + 1 possible levels, not two. Which yes-or-no questions about its level appear in the rules?",
        "With K = 3, ask three questions: is the level ≥ 1, ≥ 2, ≥ 3? Level 2 answers yes, yes, no. Which of the eight possible answer rows describe a level?",
        "The good rows are exactly those in which a yes for t + 1 forces a yes for t. This condition links only two questions. So does each rule.",
        "Everything has become a list of statements *x or y* over yes-or-no variables. Such a system is decided by strong components of an implication graph, in linear time.",
        "Variable (i, t) means level_i ≥ t for t = 0 … K + 1. Fix (i, 0) to yes and (i, K + 1) to no. Add the links between t + 1 and t. Translate *level ≤ p* to *not (level ≥ p + 1)*. Solve, then read each level as the largest t with yes.",
        "`either(a, b)` adds two arrows: from not a to b, and from not b to a. A single demand x is written as `either(x, x)`.",
    ],
    proof="""
    **Encoding.** A level L of dimmer i gives the row y_t = (L ≥ t) for t = 0 … K+1. It satisfies y₀ = yes, y_{K+1} = no and y_{t+1} → y_t. In the other direction, a row with these three properties has a last yes at some t from 0 to K, and it is the row of level t. So settings of the dimmers and solutions of the variable system correspond one to one, and each rule becomes one clause with two literals.

    **Solving.** A clause *a or b* means *not a → b* and *not b → a*. In any solution, truth spreads along arrows, so all literals in one strong component have the same value. If x and not x share a component there is no solution. Otherwise choose x to be true when its component comes later in topological order than the component of not x. The arrows are symmetric: u → v exists exactly when not v → not u exists. Suppose u is true, u → v, and v is false. Then comp(v) is not before comp(u), and comp(not v) is after comp(v). By symmetry not v → not u, so comp(not u) is not before comp(not v). Together comp(not u) comes after comp(u), and u would have been chosen false, a contradiction. So every arrow, and with it every clause, is satisfied. The program numbers components from the sinks, so *later* means a smaller number.
    """,
    complexity="O(n·K + m) time and memory. The graph has 2n(K+2) literals and two arrows per clause.",
    failure="Using one variable per exact level (*level = t*). Then *exactly one of these* needs quadratically many clauses, and *at least one of these* is no longer a clause with two literals.",
    transfer_q="A new kind of rule says: level_i + level_j ≥ s. Write it as a list of rules of type A. How many do you need?",
)


def gen_e06(rng, i):
    n = rng.randint(2, 14) if i < 10 else 240
    size = 6 if i < 10 else 10 ** 6
    m = max(2, -(-n // 4))
    pts = set()
    dx, dy = rng.choice([(1, 0), (0, 1), (1, 2), (2, -1), (1, 1)])
    x0, y0 = rng.randint(-3, 3), rng.randint(-3, 3)
    for t in range(m):
        pts.add((x0 + dx * t, y0 + dy * t))
    while len(pts) < n:
        pts.add((rng.randint(-size, size), rng.randint(-size, size)))
    pts = sorted(pts)
    rng.shuffle(pts)
    return f"{n}\n" + "".join(f"{x} {y}\n" for x, y in pts)


E06 = r"""
import random
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n = data[0]
    xs, ys = data[1::2], data[2::2]
    if n <= 60:
        pairs = [(i, j) for i in range(n) for j in range(i)]
    else:
        pairs = [random.sample(range(n), 2) for _ in range(300)]
    best = 0
    for i, j in pairs:
        dx, dy = xs[j] - xs[i], ys[j] - ys[i]
        shift = dx * ys[i] - dy * xs[i]
        count = sum(1 for x, y in zip(xs, ys) if dx * y - dy * x == shift)
        if count > best:
            best = count
    print(best)

main()
"""

exercise(
    id="B12-E06", slot="guided", title="The buried pipeline", family="b12-quarter-line", skill="randomized-reasoning", level=2800, minutes=50,
    statement="""
    A survey team has marked `n` different points where a metal detector gave a signal. Much of it is scrap. But somewhere a straight pipeline is buried, and it is known that **at least a quarter** of all points lie exactly on one straight line.

    Find the largest number of points that lie on one common straight line.
    """,
    input="First line `n`. Then `n` lines with two integers `x y`.",
    output="The largest number of points on one line.",
    constraints="2 ≤ n ≤ 10^5, −10^9 ≤ x, y ≤ 10^9. All points are different. Some line contains at least n/4 of them.",
    samples=["8\n0 0\n5 1\n1 2\n3 3\n2 4\n-4 1\n3 6\n0 5\n"],
    tests=["2\n0 0\n1000000000 -1000000000\n", "4\n0 0\n0 1\n1 0\n1 1\n", "5\n7 -3\n7 0\n7 9\n1 1\n2 2\n",
           "6\n1 1\n2 2\n3 3\n4 4\n5 5\n6 6\n", "7\n0 9\n0 0\n9 1\n1 1\n8 5\n2 2\n3 3\n", "5\n-1000000000 -1000000000\n1000000000 1000000000\n0 0\n999999999 1000000000\n1 0\n"],
    gen=gen_e06, n=12,
    solution=E06,
    oracle=r"""
    from math import gcd
    n = int(input())
    pts = [tuple(map(int, input().split())) for _ in range(n)]
    best = 0
    for i, (x, y) in enumerate(pts):
        lines = {}
        for u, v in pts[:i]:
            dx, dy = u - x, v - y
            g = gcd(dx, dy)
            if dx < 0 or (dx == 0 and dy < 0):
                g = -g
            key = (dx // g, dy // g)
            lines[key] = lines.get(key, 1) + 1
        best = max([best, *lines.values()])
    print(best)
    """,
    wrong=[("only tries lines through the first point", r"""
    n = int(input())
    pts = [tuple(map(int, input().split())) for _ in range(n)]
    x, y = pts[0]
    print(max(sum((u - x) * (q - y) == (v - y) * (p - x) for p, q in pts) for u, v in pts[1:]))
    """), ("only tries lines through points that are neighbours in the input", r"""
    n = int(input())
    pts = [tuple(map(int, input().split())) for _ in range(n)]
    print(max(sum((u - x) * (q - y) == (v - y) * (p - x) for p, q in pts) for (x, y), (u, v) in zip(pts, pts[1:])))
    """), ("draws lines with fixed slopes only: flat, upright and diagonal", r"""
    n = int(input())
    pts = [tuple(map(int, input().split())) for _ in range(n)]
    best = 0
    for f in (lambda x, y: x, lambda x, y: y, lambda x, y: x + y, lambda x, y: x - y):
        c = {}
        for x, y in pts:
            c[f(x, y)] = c.get(f(x, y), 0) + 1
        best = max(best, *c.values())
    print(best)
    """)],
    hints=[
        "Two points fix a line, and counting the points on one line takes one pass. How many lines would a full search have to test for 10⁵ points?",
        "Imagine 100 points with 25 on the pipeline. You pick two different points blindly. What is the chance that both are on the pipeline?",
        "The chance is about 1/4 · 1/4 = 1/16. A failed attempt costs time but does no harm: a count is never larger than the true answer.",
        "No structure is needed. Repeat: draw two different points, count the points on their line, keep the best count.",
        "For small n test all pairs, because then the chance for one attempt is worse than 1/16. For larger n make 300 attempts. Decide *on the line* with a cross product in whole numbers.",
        "A point (x, y) is on the line through points i and j when `dx * (y - ys[i]) == dy * (x - xs[i])`. The products reach 4·10^18, and the difference of two needs a comparison, not a subtraction, in 64 bits.",
    ],
    proof="""
    Let m ≥ n/4 be the size of the largest line. Every count the program makes belongs to a real line, so the result is never above m. It equals m as soon as one attempt draws two points of that line.

    **One attempt.** The chance is p = m(m−1)/(n(n−1)). For n > 60 we have m ≥ 16, and (m−1)/(n−1) ≥ (n/4 − 1)/(n − 1) ≥ (61/4 − 1)/60 > 0.237, because this expression grows with n. So p ≥ 0.25 · 0.237 > 0.059.

    **All attempts.** The draws are independent. All 300 miss with probability at most (1 − 0.059)^300 < e^(−17.7) < 3·10^(−8). For n ≤ 60 all pairs are tested, so the answer is certain. The bound does not depend on how the points are arranged. The chance comes only from our own draws, and no input can make it worse.
    """,
    complexity="O(T·n) time with T = 300, about 3·10^7 cross products, and O(1) extra memory. The error is one-sided and below 3·10^(−8) for each input.",
    failure="Stopping after a handful of attempts because the examples pass. With 20 attempts the failure chance is still about 0.94^20 ≈ 29%.",
    transfer_q="Only 1% of the points are on the line. How many attempts give the same safety, and at which share does testing all pairs through a hash table become cheaper?",
)

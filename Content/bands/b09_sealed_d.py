from authoring import exercise


def gen_e22(rng, i):
    n, q = rng.randint(1, 10), rng.randint(3, 9)
    near = [1, 2, n, 4][i % 4]
    top = [3, 9, 10 ** 9][i % 3]
    names = rng.sample(range(1, n + 1), n)
    return (f"{n} {q}\n{' '.join(str(rng.randint(1, top)) for _ in range(n))}\n"
            + "".join(f"{names[v]} {names[rng.randint(max(0, v - near), v - 1)]}\n" for v in range(1, n))
            + "".join(f"{rng.randint(0, 99)} {rng.randint(0, 99)}\n" for _ in range(q)))


exercise(
    id="B09-E22", slot="reserve", title="The middle price along the way", family="b09-median-on-tree-route", skill="persistent-structures", level=2350, minutes=60,
    statement="""
    `n` towns are connected by `n − 1` roads, and there is exactly one way between any two towns that uses no road twice. In town v a litre of milk costs `c(v)`.

    A trader asks `q` times: if I travel from a to b and write down the price in every town on the way, including a and b, what is the *middle* price? If the way has k towns and the prices are sorted, the middle one is number ⌈k/2⌉, so for an even k it is the smaller of the two in the middle.

    The trader must have each answer before asking the next question. Let z be the previous answer, and 0 at the beginning. The input contains x and y, and the towns are

    a = (x + z) mod n + 1 and b = (y + z) mod n + 1.
    """,
    input="First line `n q`. Second line c(1) … c(n). Then `n − 1` lines with two towns each. Then `q` lines `x y`.", output="One price per question.",
    constraints="1 ≤ n, q ≤ 100,000, 1 ≤ c ≤ 10^9, 0 ≤ x, y < 2^31",
    samples=["5 3\n4 1 5 2 3\n1 2\n1 3\n3 4\n3 5\n1 3\n0 0\n2 4\n"],
    tests=["1 2\n7\n0 0\n5 9\n", "2 2\n8 3\n1 2\n0 1\n0 0\n", "5 3\n2 2 2 2 2\n1 2\n2 3\n3 4\n4 5\n0 4\n1 1\n3 0\n", "6 4\n1000000000 1 999999999 2 500 500\n4 2\n4 6\n2 1\n2 3\n6 5\n0 2\n0 4\n1 5\n3 3\n",
           "7 4\n10 20 30 40 50 60 70\n1 2\n1 3\n1 4\n1 5\n1 6\n1 7\n1 2\n0 6\n5 5\n6 3\n",
           "400 150\n" + " ".join(str((v * v * 31 + v) % 211 + 1) for v in range(400)) + "\n" + "".join(f"{v} {max(1, v - 1 - (v * v) % 3)}\n" for v in range(2, 401)) + "".join(f"{t * 7907} {t * 104723 + 200}\n" for t in range(150))],
    gen=gen_e22, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        price = [0] + data[2:2 + n]
        values = sorted(set(price[1:]))
        rank = {x: i for i, x in enumerate(values)}
        adj = [[] for _ in range(n + 1)]
        at = 2 + n
        for i in range(at, at + 2 * n - 2, 2):
            adj[data[i]].append(data[i + 1])
            adj[data[i + 1]].append(data[i])
        at += 2 * n - 2
        full = 1
        while full < len(values):
            full *= 2
        # version[v]: how often each price occurs between town 1 and v. Node 0 is the empty tree.
        count, left, right = [0], [0], [0]
        version = [0] * (n + 1)
        parent, depth, order = [0] * (n + 1), [0] * (n + 1), [1]
        for v in order:
            old, place, half = version[parent[v]], rank[price[v]], full
            version[v] = len(count)
            while True:
                new = len(count)
                count.append(count[old] + 1)
                left.append(left[old])
                right.append(right[old])
                half //= 2
                if half == 0:
                    break
                if place < half:
                    old = left[old]
                    left[new] = new + 1
                else:
                    place -= half
                    old = right[old]
                    right[new] = new + 1
            for u in adj[v]:
                if u != parent[v]:
                    parent[u], depth[u] = v, depth[v] + 1
                    order.append(u)
        size, big = [1] * (n + 1), [0] * (n + 1)
        for v in reversed(order[1:]):
            size[parent[v]] += size[v]
            if big[parent[v]] == 0 or size[v] > size[big[parent[v]]]:
                big[parent[v]] = v
        top = [0] * (n + 1)
        for v in order:
            top[v] = top[parent[v]] if v != 1 and big[parent[v]] == v else v

        out, z = [], 0
        for i in range(at, at + 2 * q, 2):
            a, b = (data[i] + z) % n + 1, (data[i + 1] + z) % n + 1
            x, y = a, b
            while top[x] != top[y]:
                if depth[top[x]] >= depth[top[y]]:
                    x = parent[top[x]]
                else:
                    y = parent[top[y]]
            meet = x if depth[x] <= depth[y] else y
            need = (depth[a] + depth[b] - 2 * depth[meet] + 2) // 2      # rounded up half of the number of towns
            A, B, C, D = version[a], version[b], version[meet], version[parent[meet]]
            place, half = 0, full
            while half > 1:
                half //= 2
                small = count[left[A]] + count[left[B]] - count[left[C]] - count[left[D]]
                if need <= small:
                    A, B, C, D = left[A], left[B], left[C], left[D]
                else:
                    need -= small
                    place += half
                    A, B, C, D = right[A], right[B], right[C], right[D]
            z = values[place]
            out.append(z)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    price = list(map(int, input().split()))
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1)
        near[b - 1].append(a - 1)
    z = 0
    for _ in range(q):
        x, y = map(int, input().split())
        a, b = (x + z) % n, (y + z) % n
        came, queue = {b: None}, [b]
        for v in queue:
            for u in near[v]:
                if u not in came:
                    came[u] = v
                    queue.append(u)
        way = []
        while a is not None:
            way.append(price[a])
            a = came[a]
        z = sorted(way)[(len(way) - 1) // 2]
        print(z)
    """,
    wrong=[("leaves out the town where the two ways meet", """
    n, q = map(int, input().split())
    c = [0] + list(map(int, input().split()))
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)
    par, dep, o = [0] * (n + 1), [0] * (n + 1), [1]
    for v in o:
        for u in near[v]:
            if u != par[v]:
                par[u], dep[u] = v, dep[v] + 1
                o.append(u)
    z = 0
    for _ in range(q):
        x, y = map(int, input().split())
        a, b = (x + z) % n + 1, (y + z) % n + 1
        w = []
        while a != b:
            if dep[a] >= dep[b]:
                w.append(c[a]); a = par[a]
            else:
                w.append(c[b]); b = par[b]
        w = w or [c[a]]
        z = sorted(w)[(len(w) - 1) // 2]
        print(z)
    """), ("takes the larger of the two middle prices", """
    n, q = map(int, input().split())
    c = [0] + list(map(int, input().split()))
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)
    z = 0
    for _ in range(q):
        x, y = map(int, input().split())
        a, b = (x + z) % n + 1, (y + z) % n + 1
        p, o = {b: 0}, [b]
        for v in o:
            for u in near[v]:
                if u not in p:
                    p[u] = v
                    o.append(u)
        w = []
        while a:
            w.append(c[a]); a = p[a]
        z = sorted(w)[len(w) // 2]
        print(z)
    """), ("ignores the disguise of the towns", """
    n, q = map(int, input().split())
    c = [0] + list(map(int, input().split()))
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)
    for _ in range(q):
        x, y = map(int, input().split())
        a, b = x % n + 1, y % n + 1
        p, o = {b: 0}, [b]
        for v in o:
            for u in near[v]:
                if u not in p:
                    p[u] = v
                    o.append(u)
        w = []
        while a:
            w.append(c[a]); a = p[a]
        print(sorted(w)[(len(w) - 1) // 2])
    """)],
    hints=[
        "First solve an easier question: how many towns on the way from a to b have a price of at most x? With that you could close in on the middle price.",
        "A way with the prices 5, 1, 4, 2: sorted 1, 2, 4, 5. There are k = 4 towns, so number 2 counts, the price 2.",
        "Let P(v) be the table “how often does each price occur between town 1 and v”. If the ways from a and b to town 1 meet at m, then the way from a to b has the table P(a) + P(b) − P(m) − P(before m).",
        "P(v) differs from P(town before v) in a single price. So store each table as a binary tree over the prices, and build only the O(log n) changed nodes. Sums and differences of tables can then be read off node by node.",
        "Go down with four nodes at once. Let s be the number of prices in the left halves: left(a) + left(b) − left(m) − left(before m). If the wanted number is ≤ s, go left, otherwise subtract s and go right.",
        "The wanted number is `(depth[a] + depth[b] - 2 * depth[m] + 2) // 2`, because the way has depth(a) + depth(b) − 2·depth(m) + 1 towns and the half is rounded up.",
    ],
    proof="""
    The way from town 1 to a and the way from town 1 to b share exactly the towns up to m. P(a) + P(b) counts these towns twice and all others on the two ways once. Subtracting P(m) and P(before m) leaves the towns before m zero times, m once, and the towns after m on both sides once. That is exactly the way from a to b. All tables use the same division of the prices, so the count in any node of the combined table is the same combination of the four counts. The descent keeps this invariant: the wanted price is number `need` among the prices of the current node. If the left half has s ≥ need prices, it is there with the same number, otherwise it is number need − s on the right. At a leaf only one price remains. A new version copies only the nodes on one way down, and older versions are never changed, so all tables stay valid at the same time.
    """,
    complexity="O(n log n) time and memory for building, about 1.8 million nodes, and O(log n) per question.",
    failure="Sorting the questions to process them together. Each one depends on the previous answer, so the order is fixed.",
    transfer_q="The trader now asks how many *different* prices occur on the way. Why can this not be read from the four counts of a node, although the median can?",
)


def gen_e23(rng, i):
    n, q = rng.randint(1, 9), rng.randint(4, 10)
    c = [2, 4, 30][i % 3]
    if i % 5 == 4:
        a, b = rng.choice([(1, 2), (1, 0), (0, 1), (3, -1)])
        pts = [(a * t, b * t) for t in (rng.randint(-3, 3) for _ in range(n))]
    else:
        pts = [(rng.randint(-c, c), rng.randint(-c, c)) for _ in range(n)]
    ds = []
    while len(ds) < q:
        d = (rng.randint(-3, 3), rng.randint(-3, 3))
        if d != (0, 0):
            ds.append(d)
    return f"{n} {q}\n" + "".join(f"{x} {y}\n" for x, y in pts + ds)


exercise(
    id="B09-E23", slot="reserve", title="Which offer fits the taste", family="b09-direction-extreme", skill="geometry-robust", level=2310, minutes=50,
    statement="""
    A shop sells `n` kinds of tea. Kind i has the strength `x(i)` and the sweetness `y(i)`. Both can be negative, which means weaker or more bitter than usual. Kinds with the same values may occur several times.

    Then `q` customers come. Customer j describes their taste by two whole numbers `u` and `v`, not both 0: a kind of tea is worth u·x + v·y to them. A negative number means that the customer dislikes the property.

    For each customer print the value of the tea that is worth most to them.
    """,
    input="First line `n q`. Then `n` lines `x y`, then `q` lines `u v`.", output="One number per customer.",
    constraints="1 ≤ n, q ≤ 200,000, |x|, |y|, |u|, |v| ≤ 10^9",
    samples=["4 5\n1 1\n4 2\n2 5\n3 3\n1 0\n0 1\n1 1\n-1 -1\n-2 1\n"],
    tests=["1 3\n-5 7\n1 0\n0 -1\n-3 2\n", "3 4\n2 2\n2 2\n2 2\n1 1\n-1 0\n0 1\n5 -5\n", "3 6\n0 0\n1 1\n3 3\n1 -1\n-1 1\n1 1\n-1 -1\n2 -1\n0 1\n", "3 4\n4 0\n4 9\n4 -3\n1 0\n-1 0\n0 1\n1 -1\n", "4 4\n0 5\n-7 5\n3 5\n1 5\n0 1\n0 -1\n1 0\n-1 1\n",
           "4 8\n0 0\n4 0\n4 4\n0 4\n1 0\n0 1\n-1 0\n0 -1\n1 1\n1 -1\n-1 1\n-1 -1\n",
           "3 3\n-1000000000 -1000000000\n1000000000 999999999\n999999999 1000000000\n1000000000 1000000000\n-1000000000 -1000000000\n1000000000 -999999999\n",
           "60 40\n" + "".join(f"{(t * t * 13) % 101 - 50} {(t * t * t + 7 * t) % 97 - 48}\n" for t in range(60)) + "".join(f"{(t * 17) % 23 - 11} {(t * 29) % 31 - 15 + (1 if (t * 17) % 23 == 11 and (t * 29) % 31 == 15 else 0)}\n" for t in range(40))],
    gen=gen_e23, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        numbers = iter(data[2:])
        pairs = list(zip(numbers, numbers))
        teas = sorted(set(pairs[:n]))

        def chain(run, sign):
            # border from the smallest to the largest x; sign 1: upper side, sign -1: lower side
            line = []
            for x, y in run:
                while len(line) >= 2:
                    (ax, ay), (bx, by) = line[-2], line[-1]
                    if sign * ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) >= 0:
                        line.pop()
                    else:
                        break
                line.append((x, y))
            return line

        upper, lower = chain(teas, 1), chain(teas, -1)
        out = []
        for u, v in pairs[n:]:
            line = upper if v > 0 else lower
            if v == 0:
                x = teas[-1][0] if u > 0 else teas[0][0]
                out.append(u * x)
                continue
            lo, hi = 0, len(line) - 1                # the value rises along the line and then falls
            while lo < hi:
                mid = (lo + hi) // 2
                (ax, ay), (bx, by) = line[mid], line[mid + 1]
                if u * (bx - ax) + v * (by - ay) > 0:
                    lo = mid + 1
                else:
                    hi = mid
            out.append(u * line[lo][0] + v * line[lo][1])
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    teas = [tuple(map(int, input().split())) for _ in range(n)]
    for _ in range(q):
        u, v = map(int, input().split())
        print(max(u * x + v * y for x, y in teas))
    """,
    wrong=[("looks only at the upper side of the border", """
    n, q = map(int, input().split())
    T = sorted({tuple(map(int, input().split())) for _ in range(n)})
    L = []
    for p in T:
        while len(L) > 1 and (L[-1][0] - L[-2][0]) * (p[1] - L[-2][1]) - (L[-1][1] - L[-2][1]) * (p[0] - L[-2][0]) >= 0:
            L.pop()
        L.append(p)
    for _ in range(q):
        u, v = map(int, input().split())
        print(max(u * x + v * y for x, y in L))
    """), ("offers only the extreme kinds of each single property", """
    n, q = map(int, input().split())
    T = [tuple(map(int, input().split())) for _ in range(n)]
    s = lambda p: (p[1], p[0])
    E = [min(T), max(T), min(T, key=s), max(T, key=s), min(T, key=lambda p: (p[0], -p[1])), max(T, key=lambda p: (p[0], -p[1])), min(T, key=lambda p: (p[1], -p[0])), max(T, key=lambda p: (p[1], -p[0]))]
    for _ in range(q):
        u, v = map(int, input().split())
        print(max(u * x + v * y for x, y in E))
    """), ("walks to the better neighbour in the list sorted by strength", """
    n, q = map(int, input().split())
    T = sorted({tuple(map(int, input().split())) for _ in range(n)})
    for _ in range(q):
        u, v = map(int, input().split())
        lo, hi = 0, len(T) - 1
        f = lambda p: u * p[0] + v * p[1]
        while lo < hi:
            mid = (lo + hi) // 2
            if f(T[mid]) < f(T[mid + 1]):
                lo = mid + 1
            else:
                hi = mid
        print(f(T[lo]))
    """)],
    hints=[
        "Draw the kinds of tea as points. A customer with the taste (u, v) values a point more the further it lies in the direction (u, v).",
        "In the sample the tea (3,3) is best for nobody: seen from the origin it lies just behind the line between (4,2) and (2,5). For (1,1) the values are 2, 6, 7, 6. Which points can never be the only best ones?",
        "Imagine a line at right angles to (u, v) that is pushed in the direction (u, v) until it last touches a point. It then touches the outer border of all points. So only the corners of this border matter.",
        "Divide the border into an upper and a lower side, each sorted by x. A customer with v > 0 needs the upper side, one with v < 0 the lower. Along such a side the value first rises and then falls.",
        "Compare neighbours: the step from corner t to t + 1 changes the value by u·Δx + v·Δy. Search for the first corner whose step is not positive. For v = 0 the smallest or largest x decides alone.",
        "`if u * (bx - ax) + v * (by - ay) > 0: lo = mid + 1 else: hi = mid`. This works because the sign changes only once along the side.",
    ],
    proof="""
    The value u·x + v·y is linear. On a segment its largest value is at an end, and every point of the set is a mixture of the border's corners. So a best corner is as good as a best point. Let v > 0. If a corner is best and lies strictly below the upper side at the same x, then the point above it would have a larger value, which is a contradiction. So a best corner lies on the upper side, and for v < 0 on the lower one. On the upper side the slopes Δy/Δx fall strictly from left to right. The change of value along a side with Δx > 0 is Δx·(u + v·slope), so its sign is positive as long as the slope is above −u/v, and never again after that. The corners' values rise, possibly stay equal once, and fall. The search finds the first corner without a positive step, which is a largest value. If several points have the smallest or largest x, a vertical step occurs only at the end of a side and keeps this pattern. For v = 0 only x counts.
    """,
    complexity="O(n log n) for the border and O(log n) per customer. A value can reach 2·10¹⁸, and a step 4·10¹⁸, both within signed 64 bits. The test for the border needs up to 8·10¹⁸.",
    failure="Comparing the slope with −u/v in floating point, or dividing without thinking about the sign of v. The product form needs no division and no special rounding.",
    transfer_q="New kinds of tea now arrive between the customers. Which part of the solution breaks, and how could you group the kinds so that the border is not rebuilt each time?",
)


def gen_e24(rng, i):
    n = rng.randint(1, 8)
    out = [f"{n}\n"]
    for v in range(n):
        b = rng.randint(1, [2, 5, 9][i % 3])
        out.append(f"{rng.randint(1, b)} {b} {rng.choice([0, v, rng.randint(0, v)])}\n")
    return "".join(out)


exercise(
    id="B09-E24", slot="reserve", title="Up the wall, down the rope", family="b09-climb-with-falls", skill="expected-value", level=2280, minutes=50,
    statement="""
    A climbing wall has the holds 0 to `n`. A climber starts at hold 0 and wants to reach hold n.

    From hold i, with i < n, an attempt leads to hold i + 1 with the chance a(i)/b(i). Otherwise the climber falls and is caught by the rope at hold f(i), which is not above i. Then they try again from there. Every attempt takes one minute, whether it succeeds or not.

    How many minutes does it take on average to reach hold n?

    The average is a fraction P/Q. Print P·Q⁻¹ modulo 998,244,353, that is, the number r from 0 to 998,244,352 with r·Q ≡ P.
    """,
    input="First line `n`. Then `n` lines `a b f`, for the holds 0 to n − 1.", output="The average as described.",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ a ≤ b < 998,244,353, 0 ≤ f(i) ≤ i",
    samples=["2\n1 2 0\n1 2 0\n", "3\n1 1 0\n2 3 1\n1 2 1\n"],
    tests=["1\n1 1 0\n", "1\n1 3 0\n", "3\n1 2 0\n1 2 1\n1 2 2\n", "4\n1 1 0\n1 1 0\n1 1 0\n1 4 0\n", "5\n1 2 0\n1 3 0\n1 4 1\n1 5 2\n1 6 3\n", "2\n998244351 998244352 0\n1 998244352 1\n",
           "60\n" + "".join(f"{v % 5 + 1} {v % 5 + 1 + v % 7} {(v * v) % (v + 1)}\n" for v in range(60))],
    gen=gen_e24, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, M = data[0], 998244353
        # reach[i]: average minutes from hold 0 until hold i is reached for the first time
        reach = [0] * (n + 1)
        for i in range(n):
            a, b, f = data[3 * i + 1:3 * i + 4]
            # T = 1 + (b - a) / b * (reach[i] - reach[f] + T)   =>   T = (b + (b - a) * (reach[i] - reach[f])) / a
            step = (b + (b - a) * (reach[i] - reach[f])) % M * pow(a, -1, M) % M
            reach[i + 1] = (reach[i] + step) % M
        print(reach[n])

    main()
    """,
    oracle="""
    from fractions import Fraction
    n = int(input())
    holds = [tuple(map(int, input().split())) for _ in range(n)]
    # E[i]: average minutes from hold i to hold n. One equation per hold, solved by elimination with exact fractions.
    rows = []
    for i, (a, b, f) in enumerate(holds):
        row = {i: Fraction(1)}
        if i + 1 < n:
            row[i + 1] = row.get(i + 1, Fraction(0)) - Fraction(a, b)
        row[f] = row.get(f, Fraction(0)) - Fraction(b - a, b)
        rows.append((row, Fraction(1)))
    for c in range(n - 1, 0, -1):               # remove E[c] from all other equations
        pivot, constant = rows[c]
        p = pivot[c]
        for r in range(c):
            row, k = rows[r]
            if row.get(c):
                m = row.pop(c) / p
                for x, y in pivot.items():
                    if x != c:
                        row[x] = row.get(x, Fraction(0)) - m * y
                rows[r] = (row, k - m * constant)
    row, constant = rows[0]
    answer = constant / row[0]
    print(answer.numerator * pow(answer.denominator, -1, 998244353) % 998244353)
    """,
    wrong=[("adds up the tries per hold and forgets the way back up", """
    M = 998244353
    t = 0
    for _ in range(int(input())):
        a, b, f = map(int, input().split())
        t = (t + b * pow(a, -1, M)) % M
    print(t)
    """), ("assumes that every fall ends at hold 0", """
    M = 998244353
    t = 0
    for _ in range(int(input())):
        a, b, f = map(int, input().split())
        t = (t + (b + (b - a) * t) * pow(a, -1, M)) % M
    print(t)
    """), ("counts each way back only once", """
    M = 998244353
    r = [0]
    for i in range(int(input())):
        a, b, f = map(int, input().split())
        p = a * pow(b, -1, M)
        r.append((r[-1] + b * pow(a, -1, M) + (1 - p) * (r[i] - r[f])) % M)
    print(r[-1])
    """)],
    hints=[
        "The falls make the course of the climb complicated. But think about when hold i + 1 is reached for the *first* time. Must hold i have been reached before?",
        "One hold with the chance 1/2: on average 2 minutes. In the first sample the second hold sends the climber back to 0. From hold 1 to hold 2 it then takes 1 + ½·(2 + T) minutes, so T = 4. In total 6.",
        "Let T(i) be the average time from standing at hold i to the first arrival at i + 1. After a fall to f the climber needs T(f) + T(f + 1) + … + T(i − 1) to be back at i, and then T(i) again.",
        "With running totals R(i) = T(0) + … + T(i − 1) the way back costs R(i) − R(f). No system of equations is left, only one equation with the unknown T(i) on both sides.",
        "T = 1 + (1 − p)·(R(i) − R(f) + T). Solve for T: T = (1 + (1 − p)·(R(i) − R(f)))/p. With p = a/b this becomes (b + (b − a)·(R(i) − R(f)))/a.",
        "Modulo a prime, dividing by a means multiplying by `pow(a, -1, M)`. Do all other steps with whole numbers, and reduce the difference R(i) − R(f) modulo M as well.",
    ],
    proof="""
    The climber rises by at most one hold per attempt, so before the first arrival at i + 1 they must have been at i. The total average is therefore the sum of the T(i), where T(i) is the average time from hold i to the first arrival at i + 1. What happens after an arrival does not depend on the past, so this splitting is allowed. All chances a/b are positive, so every T(i) is finite. From i one minute passes. With chance p the goal is reached. Otherwise the climber is at f ≤ i, and to reach i + 1 they first have to pass f + 1, …, i for the first time from there. That takes T(f) + … + T(i − 1) = R(i) − R(f) on average, and then T(i) again. The equation T = 1 + (1 − p)(R(i) − R(f) + T) has exactly one solution since p > 0. Each step uses only values computed before. The denominators are products of numbers a below the prime, so they can all be inverted modulo the prime, and calculating with remainders gives the remainder of the true fraction.
    """,
    complexity="O(n log M) time because of one inverse per hold, O(n) memory. The true fraction may have millions of digits, which is why only a remainder is asked for.",
    failure="Writing one equation per hold and solving the system. That is correct but costs O(n³) steps in general. The order of first arrivals makes the system triangular.",
    transfer_q="Now the climber may also jump from i to i + 2 with a small chance. Why does the splitting into first arrivals fail, and what could you use as unknowns instead?",
)

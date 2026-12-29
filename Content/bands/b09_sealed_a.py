from authoring import exercise


def gen_e13(rng, i):
    n, q = rng.randint(1, 11), rng.randint(4, 12)
    near = [1, 2, n, 4][i % 4]
    names = rng.sample(range(1, n + 1), n)
    out = [f"{n} {q}\n", "".join(rng.choice("1110") for _ in range(n)) + "\n"]
    for v in range(1, n):
        out.append(f"{names[v]} {names[rng.randint(max(0, v - near), v - 1)]}\n")
    for t in range(q):
        if t == q - 1 or rng.random() < 0.6:
            out.append(f"? {rng.randint(1, n)} {rng.randint(1, n)}\n")
        else:
            out.append(f"! {rng.randint(1, n)}\n")
    return "".join(out)


exercise(
    id="B09-E13", slot="checkpoint", title="Walking home under the lamps", family="b09-lit-stretch-on-route", skill="heavy-light", level=2350, minutes=65,
    statement="""
    A village has `n` crossings and `n − 1` paths. There is exactly one way between any two crossings that uses no path twice. At every crossing stands a lamp, which is on or off.

    Handle `q` events:

    - `! v`: somebody switches the lamp at crossing v. If it was on it goes off, and the other way round.
    - `? a b`: a child walks from a to b along the only way. What is the largest number of crossings with a burning lamp that follow one another directly on this walk? The crossings a and b belong to the walk.
    """,
    input="First line `n q`. Second line `n` signs, 1 for on and 0 for off, for the crossings 1 to n. Then `n − 1` lines `a b`. Then `q` events, at least one `?`.", output="One number per `?`.",
    constraints="1 ≤ n, q ≤ 100,000",
    samples=["6 5\n110111\n1 2\n2 3\n2 4\n4 5\n1 6\n? 5 6\n? 3 5\n! 2\n? 5 6\n? 3 3\n"],
    tests=["1 3\n0\n? 1 1\n! 1\n? 1 1\n", "5 4\n11111\n1 2\n2 3\n3 4\n4 5\n? 1 5\n! 3\n? 1 5\n? 5 4\n", "7 4\n1111111\n4 2\n4 6\n2 1\n2 3\n6 5\n6 7\n? 1 7\n! 4\n? 1 7\n? 3 2\n",
           "8 5\n11101111\n1 2\n2 3\n3 4\n1 5\n5 6\n6 7\n7 8\n? 4 8\n? 8 4\n! 4\n! 5\n? 4 8\n",
           "300 80\n" + "".join("0" if (v * v + v) % 11 == 3 else "1" for v in range(300)) + "\n" + "".join(f"{v} {max(1, v - 1 - (v * v) % 4)}\n" for v in range(2, 301)) +
           "".join(f"? {(t * 67) % 300 + 1} {(t * 151 + 30) % 300 + 1}\n" if t % 4 else f"! {(t * 29) % 300 + 1}\n" for t in range(1, 81))],
    gen=gen_e13, n=14,
    solution="""
    import sys

    def main():
        data = sys.stdin.read().split()
        n, q = int(data[0]), int(data[1])
        lamp = data[2]
        adj = [[] for _ in range(n)]
        at = 3
        for _ in range(n - 1):
            a, b = int(data[at]) - 1, int(data[at + 1]) - 1
            at += 2
            adj[a].append(b)
            adj[b].append(a)
        parent, depth, order = [-1] * n, [0] * n, [0]
        for v in order:
            for u in adj[v]:
                if u != parent[v]:
                    parent[u], depth[u] = v, depth[v] + 1
                    order.append(u)
        size, heavy = [1] * n, [-1] * n
        for v in reversed(order[1:]):
            p = parent[v]
            size[p] += size[v]
            if heavy[p] < 0 or size[v] > size[heavy[p]]:
                heavy[p] = v
        top, pos, placed = [0] * n, [0] * n, 0
        for v in order:
            if parent[v] < 0 or heavy[parent[v]] != v:
                u = v
                while u >= 0:
                    top[u], pos[u] = v, placed
                    placed += 1
                    u = heavy[u]

        # A stretch is (length, burning at the start, burning at the end, longest).
        # Positions grow downwards along a chain.
        NOTHING, ON, OFF = (0, 0, 0, 0), (1, 1, 1, 1), (1, 0, 0, 0)

        def join(x, y):
            if x[0] == 0:
                return y
            if y[0] == 0:
                return x
            return (x[0] + y[0],
                    x[0] + y[1] if x[1] == x[0] else x[1],
                    y[0] + x[2] if y[2] == y[0] else y[2],
                    max(x[3], y[3], x[2] + y[1]))

        base = 1
        while base < n:
            base *= 2
        tree = [NOTHING] * (2 * base)
        for v in range(n):
            tree[base + pos[v]] = ON if lamp[v] == "1" else OFF
        for i in range(base - 1, 0, -1):
            tree[i] = join(tree[2 * i], tree[2 * i + 1])

        def block(l, r):
            front, back = NOTHING, NOTHING
            l, r = l + base, r + base + 1
            while l < r:
                if l & 1:
                    front = join(front, tree[l])
                    l += 1
                if r & 1:
                    r -= 1
                    back = join(tree[r], back)
                l //= 2
                r //= 2
            return join(front, back)

        out = []
        for _ in range(q):
            if data[at] == "!":
                i = base + pos[int(data[at + 1]) - 1]
                at += 2
                tree[i] = OFF if tree[i] == ON else ON
                while i > 1:
                    i //= 2
                    tree[i] = join(tree[2 * i], tree[2 * i + 1])
                continue
            a, b = int(data[at + 1]) - 1, int(data[at + 2]) - 1
            at += 3
            above_a, above_b = NOTHING, NOTHING       # collected parts, both read from top to bottom
            while top[a] != top[b]:
                if depth[top[a]] >= depth[top[b]]:
                    above_a = join(block(pos[top[a]], pos[a]), above_a)
                    a = parent[top[a]]
                else:
                    above_b = join(block(pos[top[b]], pos[b]), above_b)
                    b = parent[top[b]]
            if depth[a] >= depth[b]:
                above_a = join(block(pos[b], pos[a]), above_a)
            else:
                above_b = join(block(pos[a], pos[b]), above_b)
            n1, up, _, best1 = above_a                 # the walk goes up through part a and down through part b
            n2, down, _, best2 = above_b
            out.append(max(best1, best2, up + down))
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    on = [c == "1" for c in input().strip()]
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1)
        near[b - 1].append(a - 1)
    for _ in range(q):
        op = list(input().split())
        if op[0] == "!":
            on[int(op[1]) - 1] ^= True
            continue
        a, b = int(op[1]) - 1, int(op[2]) - 1
        came, stack = {b: None}, [b]
        while stack:
            v = stack.pop()
            for u in near[v]:
                if u not in came:
                    came[u] = v
                    stack.append(u)
        best = run = 0
        while a is not None:
            run = run + 1 if on[a] else 0
            best = max(best, run)
            a = came[a]
        print(best)
    """,
    wrong=[("counts all burning lamps on the way", """
    n, q = map(int, input().split())
    on = [int(c) for c in input().strip()]
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1); near[b - 1].append(a - 1)
    for _ in range(q):
        op = input().split()
        if op[0] == "!":
            on[int(op[1]) - 1] ^= 1
            continue
        a, b = int(op[1]) - 1, int(op[2]) - 1
        d, st = {a: on[a]}, [a]
        while st:
            v = st.pop()
            for u in near[v]:
                if u not in d:
                    d[u] = d[v] + on[u]
                    st.append(u)
        print(d[b])
    """), ("does not join the two sides at the highest crossing", """
    n, q = map(int, input().split())
    on = [int(c) for c in input().strip()]
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1); near[b - 1].append(a - 1)
    par, dep, order = [-1] * n, [0] * n, [0]
    for v in order:
        for u in near[v]:
            if u != par[v]:
                par[u], dep[u] = v, dep[v] + 1
                order.append(u)
    for _ in range(q):
        op = input().split()
        if op[0] == "!":
            on[int(op[1]) - 1] ^= 1
            continue
        a, b = int(op[1]) - 1, int(op[2]) - 1
        best, run = 0, [0, 0]
        while True:
            s = 0 if dep[a] >= dep[b] else 1
            v = a if s == 0 else b
            run[s] = run[s] + 1 if on[v] else 0
            best = max(best, *run)
            if a == b:
                break
            if s == 0:
                a = par[a]
            else:
                b = par[b]
        print(best)
    """)],
    hints=[
        "First imagine that the walk were a straight row with an unchanging direction. What do you need to know about two neighbouring pieces to get the longest stretch of the joined piece?",
        "The pieces 1 1 0 1 and 1 0 1 1: the longest stretches inside are 2 and 2. Across the border there is 1 + 1 = 2. For 0 1 1 and 1 1 0 the border gives 4, more than either piece alone.",
        "For each piece keep four numbers: its length, the burning stretch at its beginning, the one at its end, and the longest inside. Joining is possible from these alone, but the order of the pieces matters.",
        "Any way in the tree can be cut into O(log n) pieces that lie next to each other in one array. Over this array put a binary tree with the four numbers. One lamp changes one leaf.",
        "Collect two results, one for the side of a and one for the side of b, both read from top to bottom. A new piece always comes *above* what was collected. At the end the walk goes up one side and down the other: both top ends meet.",
        "Final answer: `max(best_a, best_b, start_a + start_b)`, where `start` is the burning stretch at the upper end. Take the highest crossing into only one of the two sides.",
    ],
    proof="""
    The four numbers of a joined piece follow from those of its parts: the beginning stretch is that of the first part, or the entire first part plus the beginning of the second if the first is completely lit. The end is symmetric. The longest is inside one part, or crosses the border and then has the length end(first) + start(second). So `join` is exact, and because it describes concatenation it can be applied in any grouping, but not in any order. Each chain lies in the array from top to bottom. While the tops differ, the chain with the deeper top belongs entirely to one side of the way, and the next piece on this side lies above the pieces collected before. So prepending keeps both results in top-to-bottom order. The last piece contains the highest crossing and is added to one side. The walk reads side a upwards and side b downwards, so the two upper ends touch. A stretch lies in one side or crosses this point.
    """,
    complexity="O(log n) joins per change, O(log² n) joins per question, O(n) memory.",
    failure="Joining the pieces of side b in the order in which they are met, without thinking about direction. The result is right for symmetric examples and wrong as soon as the lit stretches are at different ends.",
    transfer_q="A walk now also has to report *where* the longest stretch starts. Which additional number does each piece need, and what happens to it on the side that is walked upwards?",
)


def gen_e14(rng, i):
    n = rng.randint(1, 12)
    near = [1, 2, n, 3][i % 4]
    names = rng.sample(range(1, n + 1), n)
    top = [2, 4, n][i % 3]
    return f"{n}\n{' '.join(str(rng.randint(0, top)) for _ in range(n))}\n" + "".join(f"{names[v]} {names[rng.randint(max(0, v - near), v - 1)]}\n" for v in range(1, n))


exercise(
    id="B09-E14", slot="checkpoint", title="Everybody hears differently", family="b09-own-radius-count", skill="centroid", level=2320, minutes=60,
    statement="""
    `n` mountain huts are connected by `n − 1` trails, each one kilometre long. There is exactly one way between any two huts.

    Every hut has a siren. The keeper of hut v has good or bad ears: they hear a siren if the way from its hut to hut v is at most `r(v)` kilometres long. Keepers always hear their own siren.

    For each keeper, how many sirens do they hear?
    """,
    input="First line `n`. Second line r(1) … r(n). Then `n − 1` lines `a b`, one trail each.", output="`n` numbers on one line, for the huts 1 to n.",
    constraints="1 ≤ n ≤ 100,000, 0 ≤ r ≤ n",
    samples=["5\n1 0 2 4 1\n1 2\n2 3\n3 4\n2 5\n"],
    tests=["1\n0\n", "1\n1\n", "2\n0 2\n1 2\n", "6\n1 2 3 4 5 6\n1 2\n2 3\n3 4\n4 5\n5 6\n", "7\n1 1 1 2 2 0 3\n1 2\n1 3\n1 4\n1 5\n1 6\n1 7\n", "7\n2 2 2 2 2 2 2\n1 2\n1 3\n2 4\n2 5\n3 6\n3 7\n",
           "500\n" + " ".join(str((v * v) % 23) for v in range(500)) + "\n" + "".join(f"{v} {max(1, v - 1 - (v * 7) % 6)}\n" for v in range(2, 501))],
    gen=gen_e14, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        radius = [0] + data[1:n + 1]
        adj = [[] for _ in range(n + 1)]
        for i in range(n + 1, 3 * n - 1, 2):
            adj[data[i]].append(data[i + 1])
            adj[data[i + 1]].append(data[i])
        gone, size, heard = [False] * (n + 1), [0] * (n + 1), [0] * (n + 1)

        def account(members, sign):
            # members: (hut, distance to the center). Adds sign * number of members within reach.
            deepest = max(d for _, d in members)
            within = [0] * (deepest + 1)
            for _, d in members:
                within[d] += 1
            for d in range(1, deepest + 1):
                within[d] += within[d - 1]
            for v, d in members:
                rest = radius[v] - d
                if rest >= 0:
                    heard[v] += sign * within[min(rest, deepest)]

        todo = [1]
        while todo:
            start = todo.pop()
            order = [(start, 0)]
            for v, p in order:
                size[v] = 1
                for u in adj[v]:
                    if u != p and not gone[u]:
                        order.append((u, v))
            for v, p in reversed(order):
                size[p] += size[v]
            center, half = start, len(order) // 2
            for v, _ in order:
                if size[v] > half:
                    center = v
            gone[center] = True
            everybody = [(center, 0)]
            for branch in adj[center]:
                if gone[branch]:
                    continue
                walk = [(branch, center, 1)]
                for v, p, d in walk:
                    for u in adj[v]:
                        if u != p and not gone[u]:
                            walk.append((u, v, d + 1))
                part = [(v, d) for v, _, d in walk]
                account(part, -1)                     # these pairs do not pass the center
                everybody += part
                todo.append(branch)
            account(everybody, 1)
        print(*heard[1:])

    main()
    """,
    oracle="""
    n = int(input())
    r = list(map(int, input().split()))
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1)
        near[b - 1].append(a - 1)
    out = []
    for s in range(n):
        seen, ring, d = {s}, [s], 0
        while ring and d < r[s]:
            ring = [u for v in ring for u in near[v] if u not in seen and not seen.add(u)]
            d += 1
        out.append(len(seen))
    print(*out)
    """,
    wrong=[("lets the owner of the siren decide about the distance", """
    n = int(input())
    r = list(map(int, input().split()))
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1); near[b - 1].append(a - 1)
    out = [0] * n
    for s in range(n):
        d, q = {s: 0}, [s]
        for v in q:
            out[v] += 1
            if d[v] < r[s]:
                for u in near[v]:
                    if u not in d:
                        d[u] = d[v] + 1
                        q.append(u)
    print(*out)
    """), ("counts only huts below, seen from hut 1", """
    n = int(input())
    r = list(map(int, input().split()))
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1); near[b - 1].append(a - 1)
    par, order = [-1] * n, [0]
    for v in order:
        for u in near[v]:
            if u != par[v]:
                par[u] = v
                order.append(u)
    out = []
    for s in range(n):
        c, ring = 1, [s]
        for _ in range(r[s]):
            ring = [u for v in ring for u in near[v] if u != par[v]]
            c += len(ring)
        out.append(c)
    print(*out)
    """), ("adds branches without removing the ways that turn back", """
    n = int(input())
    r = list(map(int, input().split()))
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1); near[b - 1].append(a - 1)
    gone, out = [False] * n, [0] * n
    todo = [0]
    while todo:
        c = todo.pop()
        w = [(c, -1, 0)]
        for v, p, d in w:
            w += [(u, v, d + 1) for u in near[v] if u != p and not gone[u]]
        for v, _, d in w:
            out[v] += sum(d + e <= r[v] for _, _, e in w)
        gone[c] = True
        todo += [u for u in near[c] if not gone[u]]
    print(*out)
    """)],
    hints=[
        "Hearing is not symmetric: v may hear u although u does not hear v. So you need one count per keeper, not a number of pairs.",
        "Choose any hut c and look only at ways through c. Keeper v has the distance d(v) to c. Which huts do they hear over such a way?",
        "Exactly the huts u with d(u) ≤ r(v) − d(v), in a different direction from c. For all keepers together it is enough to know how many huts have a distance of at most x from c, for each x.",
        "An array of counts by distance, turned into running totals. If you then remove c and continue in the remaining pieces, every pair is handled once. Choose c so that the pieces become small quickly.",
        "For each removed hut c: account for all huts of the piece with their distances to c. Then for each direction from c do the same with only the huts in this direction, but subtract. Mark c and go on.",
        "`account(members, sign)`: build `within[x]` = members with distance ≤ x, then `heard[v] += sign * within[min(r(v) - d(v), deepest)]` if r(v) ≥ d(v).",
    ],
    proof="""
    Let v be a keeper and u a hut, u = v allowed. Among the huts on the way between them let c be the one that is removed first. Until then the way is complete, so v and u are both in the piece of c. If they lie in different directions from c, or one of them is c, the length of the way is d(v) + d(u). Then u is counted for v in the account of the whole piece exactly if d(u) ≤ r(v) − d(v), and never in an account of a single direction. For pieces handled earlier or later, v and u are either in the same direction from the removed hut, where the contribution is added once and subtracted once, or they are no longer in the same piece. So each pair is judged exactly once with its true distance. The hut itself is counted when it is removed, with distance 0. Since pieces at least halve, a hut takes part in O(log n) accounts, each with constant work per member.
    """,
    complexity="O(n log n) time: about 100,000 · 17 · 2 member visits. Memory O(n).",
    failure="Starting a search from each hut with its own radius. On a star with radius 2 every keeper hears everybody, and that is 10¹⁰ steps.",
    transfer_q="The trails now have different lengths, up to 10⁹. What replaces the array of running totals, and how does the running time change?",
)


def gen_e15(rng, i):
    n, q = rng.randint(1, 9), rng.randint(3, 9)
    top = [4, 8, 25][i % 3]
    out = [f"{n} {q}\n", " ".join(str(rng.randint(1, top)) for _ in range(n)) + "\n"]
    for _ in range(q):
        out.append(f"{rng.randint(0, 99)} {rng.randint(0, 99)} {rng.choice([0, 0, 1, 2, 5])}\n")
    return "".join(out)


exercise(
    id="B09-E15", slot="checkpoint", title="The amount you cannot pay", family="b09-smallest-unpayable", skill="persistent-structures", level=2340, minutes=60,
    statement="""
    Along a street stand `n` vending machines. In machine i lies one coin worth `a(i)` cents. For each of `q` walks you start with `c` coins of 1 cent in your pocket, pass the machines from `l` to `r` and take the coin out of each. The coins are put back before the next walk.

    Afterwards you can pay exactly those amounts that are the total of some of your coins. Nobody gives change. What is the smallest positive amount that you *cannot* pay?

    To protect the machines, the walks are given in disguise. Let z be the answer to the previous walk, and 0 before the first one. The input contains `x y c`, and the walk is

    l = (x + z) mod n + 1 and r = (y + z) mod n + 1, exchanged if l > r.
    """,
    input="First line `n q`. Second line a(1) … a(n). Then `q` lines `x y c`.", output="One line per walk: the smallest amount that cannot be paid.",
    constraints="1 ≤ n, q ≤ 100,000, 1 ≤ a ≤ 10^9, 0 ≤ x, y < 2^31, 0 ≤ c ≤ 10^9",
    samples=["5 3\n2 1 9 4 1\n0 4 0\n0 0 3\n3 1 1\n"],
    tests=["1 3\n1\n0 0 0\n0 0 5\n7 9 0\n", "1 1\n2\n0 0 0\n", "3 3\n2 2 2\n0 2 0\n1 1 1\n0 2 1\n", "6 4\n1 2 4 8 16 32\n0 5 0\n2 3 0\n0 0 0\n5 5 1000000000\n",
           "4 3\n1000000000 1000000000 1000000000 1000000000\n0 3 1000000000\n0 3 999999999\n1 2 0\n",
           "400 200\n" + " ".join(str([1, 2, 3, 5, 9, 17, 40, 100, 300, 900][(x * x + 3 * x) % 10] + x % 3) for x in range(400)) + "\n" + "".join(f"{t * 7919} {t * 104729 + 5} {t % 4}\n" for t in range(200))],
    gen=gen_e15, n=14,
    solution="""
    import sys
    from bisect import bisect_right

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        coins = data[2:2 + n]
        values = sorted(set(coins))
        rank = {x: i for i, x in enumerate(values)}
        size = 1
        while size < len(values):
            size *= 2
        # Version i holds the first i coins, by value. Node 0 is the empty tree.
        total, left, right = [0], [0], [0]
        roots = [0]
        for x in coins:
            old, place, half = roots[-1], rank[x], size
            roots.append(len(total))
            while True:
                new = len(total)
                total.append(total[old] + x)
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

        def sum_up_to(a, b, limit):
            # sum of the coins with value <= limit in version b that are not in version a
            end = bisect_right(values, limit)
            if end == len(values):
                return total[b] - total[a]
            answer, half = 0, size
            while half > 1:
                half //= 2
                if end >= half:
                    answer += total[left[b]] - total[left[a]]
                    end -= half
                    a, b = right[a], right[b]
                else:
                    a, b = left[a], left[b]
            return answer

        out, z = [], 0
        for i in range(2 + n, 2 + n + 3 * q, 3):
            l, r = (data[i] + z) % n, (data[i + 1] + z) % n
            if l > r:
                l, r = r, l
            z = data[i + 2] + 1                        # every amount below z can be paid
            while True:
                bigger = data[i + 2] + sum_up_to(roots[l], roots[r + 1], z) + 1
                if bigger == z:
                    break
                z = bigger
            out.append(z)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    z = 0
    for _ in range(q):
        x, y, c = map(int, input().split())
        l, r = sorted(((x + z) % n, (y + z) % n))
        part = a[l:r + 1]
        if c + sum(part) <= 3000:
            can = 1
            for v in [1] * c + part:
                can |= can << v                 # bit s: the amount s can be paid
            z = 1
            while can >> z & 1:
                z += 1
        else:
            z = c + 1                           # take the coins by value
            for v in sorted(part):
                if v > z:
                    break
                z += v
        print(z)
    """,
    wrong=[("takes the total of all coins plus one", """
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    z = 0
    for _ in range(q):
        x, y, c = map(int, input().split())
        l, r = sorted(((x + z) % n, (y + z) % n))
        z = c + sum(a[l:r + 1]) + 1
        print(z)
    """), ("looks for the smallest value that no single coin has", """
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    z = 0
    for _ in range(q):
        x, y, c = map(int, input().split())
        l, r = sorted(((x + z) % n, (y + z) % n))
        s = set(a[l:r + 1])
        z = c + 1
        while z in s:
            z += 1
        print(z)
    """), ("stops after enlarging the payable range once", """
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    z = 0
    for _ in range(q):
        x, y, c = map(int, input().split())
        l, r = sorted(((x + z) % n, (y + z) % n))
        z = c + 1 + sum(v for v in a[l:r + 1] if v <= c + 1)
        print(z)
    """)],
    hints=[
        "Forget the street first. You have the coins 1, 2, 2, 9. Which amounts can you pay, and which is the first gap?",
        "With 1, 2, 2 you can pay 0 to 5. The next coin 9 does not help with 6. If it were 6 or less, the range without gaps would grow to 5 plus its value.",
        "If all amounts below z can be paid with certain coins, every further coin of value ≤ z extends the range by its value. If the coins of value ≤ z have the total S, then all amounts up to S can be paid.",
        "So you need, again and again: the total of all coins with value ≤ z among the machines l to r. The disguise forces you to answer immediately. One tree over the values for each beginning of the street, sharing unchanged parts, gives this as a difference of two trees.",
        "Start with z = c + 1. Repeat: new z = 1 + c + (total of the coins with value ≤ z in l … r). Stop when z does not change. How many rounds can there be?",
        "The total for l … r and value ≤ z is (tree after r coins) − (tree after l − 1 coins), both read along the same way down. After every two rounds z has at least doubled.",
    ],
    proof="""
    Claim: before each round all amounts from 0 to z − 1 can be paid with the coins counted so far, which are the pocket coins and some coins of value ≤ z. At the start this holds with c pennies and z = c + 1. If a set of coins pays all amounts from 0 to t and a coin v ≤ t + 1 is added, all amounts from 0 to t + v can be paid. So taking all coins of value ≤ z, one after the other by value, gives every amount up to c + S, where S is their total, and the new z = c + S + 1 satisfies the claim. If z does not change, all other coins are larger than z, so they cannot take part in paying z, and the counted coins have the total z − 1. So z cannot be paid and is the answer. Number of rounds: if z grows from z₁ to z₂ to z₃, the third value includes a coin v with z₁ < v ≤ z₂, so z₃ ≥ z₂ + v > 2z₁. So there are O(log(total)) rounds.
    """,
    complexity="At most about 2·log₂(10¹⁴) ≈ 94 rounds per walk, each O(log n). With random values we counted at most 15 rounds, with Fibonacci numbers 44. Memory O(n log n): about 1.8 million nodes. Answers reach about 10¹⁴, so use 64 bits, also in (x + z).",
    failure="Sorting the coins of each walk. That is right but costs O(n log n) per walk, 10¹⁰ steps in total. And the walks cannot be sorted beforehand, because each depends on the previous answer.",
    transfer_q="Now the walk may take coins only from every machine whose number is even. Can the same structure be used? And what if it is every third machine, with a different start in each walk?",
    cpp=r"""
    #include <algorithm>
    #include <iostream>
    #include <vector>

    struct Node {
        long long total = 0;
        int left = 0, right = 0;
    };

    std::vector<Node> pool(1);                       // node 0 is the empty tree

    int insert(int old, int lo, int hi, int place, long long value) {
        const int now = static_cast<int>(pool.size());
        pool.push_back(pool[old]);
        pool[now].total += value;
        if (lo < hi) {
            const int mid = (lo + hi) / 2;
            if (place <= mid) {
                const int child = insert(pool[old].left, lo, mid, place, value);
                pool[now].left = child;              // assign after the call: the pool may have moved
            } else {
                const int child = insert(pool[old].right, mid + 1, hi, place, value);
                pool[now].right = child;
            }
        }
        return now;
    }

    // total of the first `end` values in version b without version a
    long long prefix(int a, int b, int size, int end) {
        if (end >= size) return pool[b].total - pool[a].total;
        long long answer = 0;
        int lo = 0, hi = size - 1;
        while (lo < hi) {
            const int mid = (lo + hi) / 2;
            if (end > mid) {
                answer += pool[pool[b].left].total - pool[pool[a].left].total;
                a = pool[a].right;
                b = pool[b].right;
                lo = mid + 1;
            } else {
                a = pool[a].left;
                b = pool[b].left;
                hi = mid;
            }
        }
        return answer;                               // position lo == end is not included
    }

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n, q;
        if (!(std::cin >> n >> q)) return 1;
        std::vector<long long> coin(n);
        for (auto& x : coin) std::cin >> x;
        std::vector<long long> values(coin);
        std::sort(values.begin(), values.end());
        values.erase(std::unique(values.begin(), values.end()), values.end());
        const int size = static_cast<int>(values.size());

        pool.reserve(static_cast<std::size_t>(n) * 19 + 2);
        std::vector<int> roots(n + 1, 0);
        for (int i = 0; i < n; ++i) {
            const int place = static_cast<int>(std::lower_bound(values.begin(), values.end(), coin[i]) - values.begin());
            roots[i + 1] = insert(roots[i], 0, size - 1, place, coin[i]);
        }
        long long z = 0;
        while (q--) {
            long long x, y, c;
            std::cin >> x >> y >> c;
            long long l = (x + z) % n, r = (y + z) % n;
            if (l > r) std::swap(l, r);
            z = c + 1;
            while (true) {
                const int end = static_cast<int>(std::upper_bound(values.begin(), values.end(), z) - values.begin());
                const long long bigger = c + 1 + prefix(roots[l], roots[r + 1], size, end);
                if (bigger == z) break;
                z = bigger;
            }
            std::cout << z << '\n';
        }
    }
    """,
    rust="""
    use std::io::Read;

    #[derive(Clone, Copy, Default)]
    struct Node {
        total: i64,
        left: usize,
        right: usize,
    }

    /// Adds `value` at `place` and returns the root of the new version.
    fn insert(pool: &mut Vec<Node>, old: usize, size: usize, mut place: usize, value: i64) -> usize {
        let root = pool.len();
        let (mut old, mut half) = (old, size);
        loop {
            let now = pool.len();
            let mut node = pool[old];
            node.total += value;
            half /= 2;
            if half == 0 {
                pool.push(node);
                return root;
            }
            if place < half {
                old = node.left;
                node.left = now + 1;
            } else {
                place -= half;
                old = node.right;
                node.right = now + 1;
            }
            pool.push(node);
        }
    }

    /// Total of the first `end` values in version `b` without version `a`.
    fn prefix(pool: &[Node], mut a: usize, mut b: usize, size: usize, mut end: usize) -> i64 {
        if end >= size {
            return pool[b].total - pool[a].total;
        }
        let (mut answer, mut half) = (0, size);
        while half > 1 {
            half /= 2;
            if end >= half {
                answer += pool[pool[b].left].total - pool[pool[a].left].total;
                end -= half;
                a = pool[a].right;
                b = pool[b].right;
            } else {
                a = pool[a].left;
                b = pool[b].left;
            }
        }
        answer
    }

    fn main() {
        let mut text = String::new();
        std::io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|t| t.parse::<i64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let q = numbers.next().expect("q") as usize;
        let coins: Vec<i64> = numbers.by_ref().take(n).collect();
        let mut values = coins.clone();
        values.sort_unstable();
        values.dedup();
        let size = values.len().next_power_of_two();

        let mut pool = vec![Node::default()]; // node 0 is the empty tree
        pool.reserve(n * 18);
        let mut roots = vec![0usize];
        for &x in &coins {
            let place = values.partition_point(|&v| v < x);
            let root = insert(&mut pool, roots[roots.len() - 1], size, place, x);
            roots.push(root);
        }
        let mut out = String::new();
        let mut z = 0i64;
        for _ in 0..q {
            let mut walk = || numbers.next().expect("walk");
            let (x, y, c) = (walk(), walk(), walk());
            let (l, r) = (((x + z) % n as i64) as usize, ((y + z) % n as i64) as usize);
            let (l, r) = (l.min(r), l.max(r));
            z = c + 1;
            loop {
                let end = values.partition_point(|&v| v <= z);
                // `end` equal to the number of values means: everything
                let end = if end == values.len() { size } else { end };
                let bigger = c + 1 + prefix(&pool, roots[l], roots[r + 1], size, end);
                if bigger == z {
                    break;
                }
                z = bigger;
            }
            out.push_str(&z.to_string());
            out.push('\\n');
        }
        print!("{out}");
    }
    """,
)

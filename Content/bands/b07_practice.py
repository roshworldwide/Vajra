from authoring import exercise


def gen_e01(rng, i):
    n = rng.randint(2, 9) if i < 11 else 60
    label = list(range(1, n + 1))
    rng.shuffle(label)
    pairs = {(rng.randint(max(0, v - 3), v - 1), v) for v in range(1, n)}
    for _ in range(rng.randint(0, max(1, n // 3))):
        a, b = sorted(rng.sample(range(n), 2))
        pairs.add((a, b))
    rows = [f"{label[a]} {label[b]}\n" for a, b in sorted(pairs)]
    rng.shuffle(rows)
    return f"{n} {len(rows)}\n" + "".join(rows)


exercise(
    id="B07-E01", slot="guided", title="The worst road to lose", family="b07-worst-closure", skill="scc-bridges", level=1820, minutes=32,
    statement="""
    `n` villages are joined by `m` two-way roads, and at the moment everybody can reach everybody. One road will be closed for repair. If the network then falls into two parts, every pair of villages in different parts is cut off from each other.

    Find the largest number of pairs that the closure of a single road can cut off.
    """,
    input="First line `n` and `m`. Then `m` lines `a b`. No two roads join the same two villages.",
    output="The largest number of separated pairs, or `0` if no single closure separates anybody.",
    constraints="2 ≤ n ≤ 2·10^5, n − 1 ≤ m ≤ 2·10^5, a ≠ b. The network is connected.",
    samples=["6 6\n1 2\n2 3\n3 1\n3 4\n4 5\n4 6\n", "3 3\n1 2\n2 3\n3 1\n"],
    tests=["2 1\n1 2\n", "4 3\n1 2\n1 3\n1 4\n", "5 4\n1 2\n2 3\n3 4\n4 5\n", "7 8\n1 2\n2 3\n3 1\n3 4\n4 5\n5 6\n6 7\n7 5\n", "6 7\n1 2\n2 3\n3 4\n4 1\n2 4\n4 5\n5 6\n"],
    gen=gen_e01, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        for i in range(m):
            a, b = data[2 + 2 * i], data[3 + 2 * i]
            adj[a].append((b, i))
            adj[b].append((a, i))
        tin = [-1] * (n + 1)
        via = [-1] * (n + 1)
        parent = [0] * (n + 1)
        order = []
        stack = [(1, -1, 0)]
        while stack:
            v, road, came = stack.pop()
            if tin[v] >= 0:
                continue
            tin[v], via[v], parent[v] = len(order), road, came
            order.append(v)
            for w, i in adj[v]:
                if tin[w] < 0:
                    stack.append((w, i, v))
        low = tin[:]
        size = [1] * (n + 1)
        best = 0
        for v in reversed(order):
            for w, i in adj[v]:
                if i != via[v]:
                    reach = low[w] if via[w] == i else tin[w]
                    if reach < low[v]:
                        low[v] = reach
            if via[v] >= 0:
                size[parent[v]] += size[v]
                if low[v] == tin[v]:
                    best = max(best, size[v] * (n - size[v]))
        print(best)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    roads = [(data[2 + 2 * i], data[3 + 2 * i]) for i in range(m)]
    best = 0
    for closed in range(m):
        near = {v: [] for v in range(1, n + 1)}
        for i, (a, b) in enumerate(roads):
            if i != closed:
                near[a].append(b)
                near[b].append(a)
        seen, todo = {1}, [1]
        while todo:
            for w in near[todo.pop()]:
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        best = max(best, len(seen) * (n - len(seen)))
    print(best)
    """,
    wrong=[("treats every road of the search tree as critical", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    adj = [[] for _ in range(n + 1)]
    for i in range(m):
        a, b = data[2 + 2 * i], data[3 + 2 * i]
        adj[a].append(b); adj[b].append(a)
    parent, order = {1: 0}, [1]
    for v in order:
        for w in adj[v]:
            if w not in parent:
                parent[w] = v
                order.append(w)
    size, best = [1] * (n + 1), 0
    for v in reversed(order[1:]):
        size[parent[v]] += size[v]
        best = max(best, size[v] * (n - size[v]))
    print(best)
    """), ("thinks only roads to dead ends are critical", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    degree = [0] * (n + 1)
    for x in data[2:]:
        degree[x] += 1
    print(n - 1 if 1 in degree[1:] else 0)
    """)],
    hints=[
        "If a road separates s villages from the rest, how many pairs are cut off?",
        "In sample 1, closing 3–4 leaves {1, 2, 3} and {4, 5, 6}: 9 pairs. Closing 4–5 cuts off only 5 pairs. Closing 1–2 cuts off none.",
        "A road matters only if it lies on no cycle. In a depth-first tree such a road has the whole subtree of its lower end on one side.",
        "You need three numbers per village: visiting time, the earliest time its subtree touches, and the size of its subtree.",
        "Walk depth first with your own stack and store the order. Go backwards through the order: compute low and size. If low[v] = tin[v] for v other than the start, try size[v] · (n − size[v]).",
        "The size step is `size[parent[v]] += size[v]`, in the same backward loop. Test `low[v] == tin[v]` only if v was entered by a road.",
    ],
    proof="Closing a road on a cycle separates nobody, because the rest of the cycle replaces it. A road on no cycle belongs to every spanning tree, so it is a tree road of the depth-first walk. Let v be its lower end. In an undirected depth-first walk all other roads join a village to an ancestor, so the subtree of v is connected to the rest by another road exactly if low[v] < tin[v]. If low[v] = tin[v], closing the road cuts off exactly the subtree, which gives size · (n − size) pairs. The program tries all such roads.",
    complexity="O(n + m) time and memory. The number of pairs reaches 10^10, so use 64 bits in C++ and Rust.",
    failure="Computing `low` only from a village's own roads and not from its children. Roads on longer cycles are then reported as critical.",
    transfer_q="You may add one new road before the closure happens. Which two villages would you join to protect as many roads as possible?",
)


def gen_e02(rng, i):
    n = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 9, 8][i % 14]
    wide = i % 3
    rows = []
    for v in range(2, n + 1):
        p = rng.randint(max(1, v - 1 - wide), v - 1)
        rows.append(f"{v} {p}\n" if rng.random() < .5 else f"{p} {v}\n")
    return f"{n}\n{' '.join(str(rng.randint(1, 9)) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B07-E02", slot="guided", title="Water points in the vineyard", family="b07-cover-self-or-neighbour", skill="tree-dp", level=1860, minutes=38,
    statement="""
    A vineyard has `n` terraces joined by `n − 1` stairs, so there is exactly one way between any two terraces. A water point on terrace `v` costs `c_v`. Every terrace must have a water point on the terrace itself or on a terrace directly joined to it by a stair.

    Find the least total cost.
    """,
    input="First line `n`. Second line `c_1 … c_n`. Then `n − 1` lines `a b`: a stair between `a` and `b`.",
    output="The least total cost.",
    constraints="1 ≤ n ≤ 2·10^5, 1 ≤ c_v ≤ 10^9",
    samples=["6\n9 2 3 9 9 4\n1 2\n2 3\n3 4\n4 5\n5 6\n"],
    tests=["1\n5\n", "2\n7 3\n1 2\n", "4\n1 1 1 1\n1 2\n2 3\n3 4\n", "5\n10 1 1 1 1\n1 2\n1 3\n1 4\n1 5\n", "5\n3 1 1 1 1\n1 2\n1 3\n1 4\n1 5\n", "7\n5 1 5 5 5 1 5\n1 2\n2 3\n3 4\n4 5\n5 6\n6 7\n"],
    gen=gen_e02, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        cost = [0] + data[1:n + 1]
        adj = [[] for _ in range(n + 1)]
        for j in range(n + 1, 3 * n - 1, 2):
            a, b = data[j], data[j + 1]
            adj[a].append(b)
            adj[b].append(a)
        parent = [0] * (n + 1)
        order = [1]
        for v in order:
            for w in adj[v]:
                if w != parent[v]:
                    parent[w] = v
                    order.append(w)
        inf = float("inf")
        own = cost[:]                 # water point on v
        dry = [0] * (n + 1)           # none on v, all below v is served, v may still wait
        extra = [inf] * (n + 1)       # least surcharge to give v a child with a water point
        for v in reversed(order):
            served = min(own[v], dry[v] + extra[v])
            p = parent[v]
            own[p] += min(own[v], dry[v])
            dry[p] += served
            extra[p] = min(extra[p], own[v] - served)
        print(min(own[1], dry[1] + extra[1]))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    cost = data[1:n + 1]
    cover = [1 << v for v in range(n)]
    for j in range(n + 1, 3 * n - 1, 2):
        a, b = data[j] - 1, data[j + 1] - 1
        cover[a] |= 1 << b
        cover[b] |= 1 << a
    best = sum(cost)
    for chosen in range(1, 1 << n):
        wet = price = 0
        for v in range(n):
            if chosen >> v & 1:
                wet |= cover[v]
                price += cost[v]
        if wet == (1 << n) - 1:
            best = min(best, price)
    print(best)
    """,
    wrong=[("demands a water point at one end of every stair", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    cost = [0] + data[1:n + 1]
    adj = [[] for _ in range(n + 1)]
    for j in range(n + 1, 3 * n - 1, 2):
        adj[data[j]].append(data[j + 1]); adj[data[j + 1]].append(data[j])
    parent, order = [0] * (n + 1), [1]
    for v in order:
        for w in adj[v]:
            if w != parent[v]:
                parent[w] = v
                order.append(w)
    on, off = cost[:], [0] * (n + 1)
    for v in reversed(order):
        on[parent[v]] += min(on[v], off[v])
        off[parent[v]] += on[v]
    print(min(on[1], off[1]) if n > 1 else cost[1])
    """), ("treats a terrace as served although none of its children has a point", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    cost = [0] + data[1:n + 1]
    adj = [[] for _ in range(n + 1)]
    for j in range(n + 1, 3 * n - 1, 2):
        adj[data[j]].append(data[j + 1]); adj[data[j + 1]].append(data[j])
    parent, order = [0] * (n + 1), [1]
    for v in order:
        for w in adj[v]:
            if w != parent[v]:
                parent[w] = v
                order.append(w)
    own, wait = cost[:], [0] * (n + 1)
    for v in reversed(order):
        leaf = v != 1 and len(adj[v]) == 1 or n == 1
        served = 10 ** 18 if leaf else wait[v]
        own[parent[v]] += min(own[v], wait[v])
        wait[parent[v]] += min(own[v], served)
    print(min(own[1], served))
    """)],
    hints=[
        "In how many ways can a terrace be served? List them from the point of view of terrace v: itself, someone below, someone above.",
        "In sample 1 the terraces form a line. Points on 2, 3 and 6 cost 2 + 3 + 4 = 9 and serve everybody. Terraces 4 and 5 share a stair and both have no point. That is allowed.",
        "Terrace v's parent needs to know one of three things: v has a point, v is served from below, or v still waits for the parent.",
        "Keep three costs per terrace, computed from the leaves up. Everything strictly below v must already be served in all three.",
        "own = c_v + Σ min(own, waiting) over the children. waiting = Σ min(own, served). served = waiting + the smallest surcharge own − min(own, served) of one child, so that at least one child has a point.",
        "At the root nobody above can help, so the answer is min(own, served). A leaf has served = ∞, because it has no child. `waiting` may include plans in which v is served anyway. That is harmless, because it only means that no help from above is *required*.",
    ],
    proof="Fix the state of v. If v has a point, every child is served, so each child may be in any state, and waiting is never dearer than served. If v has none, no child gets help from v, so each child must be in state own or served. The cheapest such choice is waiting[v]. To be served from below, at least one child must be in state own. Starting from the cheapest choice, switching one child costs own − min(own, served), so the smallest such surcharge is optimal. Different children share no terraces, so their costs add up. The root has no parent, so it must be own or served.",
    complexity="O(n) time and memory. Costs reach 2·10^14.",
    failure="Using only two states and asking for a point at one end of every stair. That is a stricter rule and costs too much on a line of four terraces.",
    transfer_q="A water point now reaches terraces up to two stairs away. How many different situations must a terrace report to its parent?",
)


def gen_e03(rng, i):
    n = [1, 2, 3, 5, 6, 7, 8, 9, 10, 12, 40, 500][i % 12]
    label = list(range(1, n + 1))
    rng.shuffle(label)
    back = 1 if i == 11 else rng.choice([1, 2, n])
    rows = []
    for v in range(1, n):
        p = rng.randint(max(0, v - back), v - 1)
        rows.append(f"{label[p]} {label[v]}\n")
    rng.shuffle(rows)
    q = 12
    asks = [f"{rng.randint(1, n)} {rng.randint(1, n)}\n" for _ in range(q)]
    return f"{n} {q}\n" + "".join(rows) + "".join(asks)


exercise(
    id="B07-E03", slot="guided", title="Walking towards each other", family="b07-walkers-meet", skill="lca-lifting", level=1840, minutes=35,
    statement="""
    A park has `n` benches joined by `n − 1` paths, and exactly one way leads from any bench to any other. Every path takes one minute to walk.

    Two friends stand at benches `a` and `b`. They start at the same moment and walk towards each other along the only way. For each of `q` pairs, print the bench where they meet, or `0` if they meet in the middle of a path.
    """,
    input="First line `n` and `q`. Then `n − 1` lines `x y`: a path between benches `x` and `y`. Then `q` lines `a b`.",
    output="One line per pair: the meeting bench or `0`.",
    constraints="1 ≤ n, q ≤ 10^5. `a` and `b` may be equal, and then they meet at once.",
    samples=["6 4\n1 2\n2 3\n3 4\n2 5\n5 6\n4 6\n1 4\n1 3\n5 5\n"],
    tests=["1 1\n1 1\n", "2 2\n2 1\n1 2\n2 2\n", "5 3\n1 2\n2 3\n3 4\n4 5\n1 5\n5 3\n4 2\n", "4 3\n3 1\n3 2\n3 4\n1 2\n1 3\n4 2\n", "7 2\n1 2\n1 3\n3 4\n4 5\n5 6\n6 7\n2 7\n7 1\n"],
    gen=gen_e03, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        p = 2
        for _ in range(n - 1):
            x, y = data[p], data[p + 1]
            p += 2
            adj[x].append(y)
            adj[y].append(x)
        parent = [0] * (n + 1)
        depth = [0] * (n + 1)
        parent[1] = 1
        order = [1]
        for v in order:
            for w in adj[v]:
                if w != parent[v]:
                    parent[w] = v
                    depth[w] = depth[v] + 1
                    order.append(w)
        up = [parent]
        while 1 << len(up) < n:
            last = up[-1]
            up.append([last[v] for v in last])

        def climb(v, steps):
            j = 0
            while steps:
                if steps & 1:
                    v = up[j][v]
                steps >>= 1
                j += 1
            return v

        out = []
        for _ in range(q):
            a, b = data[p], data[p + 1]
            p += 2
            if depth[a] < depth[b]:
                a, b = b, a
            x, y = climb(a, depth[a] - depth[b]), b
            if x != y:
                for row in reversed(up):
                    if row[x] != row[y]:
                        x, y = row[x], row[y]
                x = parent[x]
            length = depth[a] + depth[b] - 2 * depth[x]
            out.append(0 if length % 2 else climb(a, length // 2))
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = {v: [] for v in range(1, n + 1)}
    for j in range(2, 2 * n, 2):
        near[data[j]].append(data[j + 1])
        near[data[j + 1]].append(data[j])
    for j in range(2 * n, 2 * n + 2 * q, 2):
        a, b = data[j], data[j + 1]
        came, todo = {b: b}, [b]
        for v in todo:
            for w in near[v]:
                if w not in came:
                    came[w] = v
                    todo.append(w)
        way = [a]
        while way[-1] != b:
            way.append(came[way[-1]])
        print(way[len(way) // 2] if len(way) % 2 else 0)
    """,
    wrong=[("prints the lowest common ancestor", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    adj = [[] for _ in range(n + 1)]
    for j in range(2, 2 * n, 2):
        adj[data[j]].append(data[j + 1]); adj[data[j + 1]].append(data[j])
    parent, depth, order = [0] * (n + 1), [0] * (n + 1), [1]
    for v in order:
        for w in adj[v]:
            if w != parent[v]:
                parent[w], depth[w] = v, depth[v] + 1
                order.append(w)
    for j in range(2 * n, 2 * n + 2 * q, 2):
        a, b = data[j], data[j + 1]
        d = 0
        while a != b:
            if depth[a] < depth[b]:
                a, b = b, a
            a = parent[a]
            d += 1
        print(0 if d % 2 else a)
    """), ("always climbs from the first bench", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    adj = [[] for _ in range(n + 1)]
    for j in range(2, 2 * n, 2):
        adj[data[j]].append(data[j + 1]); adj[data[j + 1]].append(data[j])
    parent, depth, order = [0] * (n + 1), [0] * (n + 1), [1]
    parent[1] = 1
    for v in order:
        for w in adj[v]:
            if w != parent[v]:
                parent[w], depth[w] = v, depth[v] + 1
                order.append(w)
    for j in range(2 * n, 2 * n + 2 * q, 2):
        a, b = data[j], data[j + 1]
        x, y, d = a, b, 0
        while x != y:
            if depth[x] < depth[y]:
                x, y = y, x
            x = parent[x]
            d += 1
        for _ in range(d // 2):
            a = parent[a]
        print(0 if d % 2 else a)
    """)],
    hints=[
        "When is the meeting point a bench and not the middle of a path? What do you need to know about the length of the way?",
        "In the sample the way from 4 to 6 is 4–3–2–5–6, four paths. They meet after two minutes at bench 2. From 1 to 4 there are three paths, so the answer is 0.",
        "The way goes up from a to the lowest common ancestor and then down to b. The middle lies on the part that belongs to the deeper of the two.",
        "Store depths and jumps of 1, 2, 4, … steps. With them you find the common ancestor and climb any number of steps quickly.",
        "Let a be the deeper one. Find the ancestor x. length = depth[a] + depth[b] − 2 · depth[x]. If it is odd print 0, otherwise climb length / 2 steps from a.",
        "Why from a: its part of the way has depth[a] − depth[x] paths, and that is at least length / 2. So `climb(a, length // 2)` never passes x.",
    ],
    proof="Both friends walk one path per minute, so they meet after length / 2 minutes, at a bench exactly if the length is even. The way consists of depth[a] − depth[x] paths up from a to the common ancestor x and depth[b] − depth[x] paths down to b. If a is at least as deep as b, the first part has at least half of the total, so the middle bench is an ancestor of a, length / 2 steps up. The jumps give every ancestor by the binary form of the number of steps, and the ancestor search keeps two different nodes of equal depth until their parents agree.",
    complexity="O((n + q) log n) time and O(n log n) memory for the jump table.",
    failure="Climbing from the shallower bench. The climb then passes the common ancestor and leaves the way between the two.",
    transfer_q="The first friend now walks two paths per minute and the second one path per minute. How do you find the bench or path where they meet?",
)


def gen_e04(rng, i):
    n = rng.randint(1, 9) if i < 10 else 130
    q = rng.randint(4, 14) if i < 10 else 150
    top = [2, 3, 6][i % 3]
    ops = []
    for _ in range(q):
        if rng.random() < 0.45:
            ops.append(f"S {rng.randint(1, n)} {rng.randint(-top, top)}")
        else:
            l = rng.randint(1, n)
            ops.append(f"Q {l} {rng.randint(l, n)}")
    ops.append(f"Q 1 {n}")
    return f"{n} {len(ops)}\n{' '.join(str(rng.randint(-top, top)) for _ in range(n))}\n" + "\n".join(ops) + "\n"


exercise(
    id="B07-E04", slot="guided", title="How cold, and how often", family="b07-min-and-count", skill="segment-tree", level=1810, minutes=28,
    statement="""
    A row of `n` sensors reports temperatures. `S i x` sets sensor `i` to `x`. `Q l r` asks for the lowest temperature among the sensors `l` to `r` and for the number of sensors in this range that show exactly this lowest temperature.

    Process all operations in order.
    """,
    input="First line `n` and `q`. Second line: the first temperatures. Then `q` lines `S i x` or `Q l r`. There is at least one `Q`.",
    output="One line per `Q`: the lowest temperature and its count.",
    constraints="1 ≤ n, q ≤ 2·10^5, −10^9 ≤ temperatures ≤ 10^9, 1 ≤ l ≤ r ≤ n",
    samples=["6 5\n4 2 7 2 5 2\nQ 1 5\nS 4 9\nQ 1 5\nS 1 2\nQ 1 6\n"],
    tests=["1 3\n5\nQ 1 1\nS 1 -5\nQ 1 1\n", "5 2\n3 3 3 3 3\nQ 1 5\nQ 2 4\n", "3 3\n1 2 1\nQ 2 3\nQ 1 3\nQ 2 2\n", "7 4\n1000000000 1000000000 1000000000 1000000000 1000000000 1000000000 1000000000\nQ 1 7\nS 7 -1000000000\nQ 1 7\nQ 1 6\n"],
    gen=gen_e04, n=12,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        low = [0] * n + [int(x) for x in data[2:2 + n]]
        many = [1] * (2 * n)

        def pull(i):
            a, b = 2 * i, 2 * i + 1
            if low[a] < low[b]:
                low[i], many[i] = low[a], many[a]
            elif low[b] < low[a]:
                low[i], many[i] = low[b], many[b]
            else:
                low[i], many[i] = low[a], many[a] + many[b]

        for i in range(n - 1, 0, -1):
            pull(i)
        out = []
        p = 2 + n
        for _ in range(q):
            kind, a, b = data[p], int(data[p + 1]), int(data[p + 2])
            p += 3
            if kind == b"S":
                i = a - 1 + n
                low[i] = b
                while i > 1:
                    i //= 2
                    pull(i)
            else:
                best, count = float("inf"), 0
                l, r = a - 1 + n, b + n
                while l < r:
                    if l & 1:
                        if low[l] < best:
                            best, count = low[l], many[l]
                        elif low[l] == best:
                            count += many[l]
                        l += 1
                    if r & 1:
                        r -= 1
                        if low[r] < best:
                            best, count = low[r], many[r]
                        elif low[r] == best:
                            count += many[r]
                    l //= 2
                    r //= 2
                out.append(f"{best} {count}")
        print("\\n".join(out))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    t = list(map(int, input().split()))
    for _ in range(q):
        kind, a, b = input().split()
        a, b = int(a), int(b)
        if kind == "S":
            t[a - 1] = b
        else:
            part = t[a - 1:b]
            print(min(part), part.count(min(part)))
    """,
    wrong=[("adds the counts of all blocks, whatever their minimum is", """
    n, q = map(int, input().split())
    t = list(map(int, input().split()))
    size = 1
    while size * size < n:
        size += 1
    def block(k):
        part = t[k * size:(k + 1) * size]
        return min(part), part.count(min(part))
    for _ in range(q):
        kind, a, b = input().split()
        a, b = int(a), int(b)
        if kind == "S":
            t[a - 1] = b
            continue
        i, low, many = a - 1, 10 ** 10, 0
        while i < b:
            if i % size == 0 and i + size <= b:
                x, c = block(i // size)
                i += size
            else:
                x, c = t[i], 1
                i += 1
            low = min(low, x)
            many += c
        print(low, many)
    """), ("counts how often the lowest value of the range occurs in the whole row", """
    n, q = map(int, input().split())
    t = list(map(int, input().split()))
    for _ in range(q):
        kind, a, b = input().split()
        a, b = int(a), int(b)
        if kind == "S":
            t[a - 1] = b
        else:
            low = min(t[a - 1:b])
            print(low, t.count(low))
    """)],
    hints=[
        "Suppose the left half has lowest value 2 three times and the right half has lowest value 2 once. What is the result for both together? And if the right half has lowest value 1 once?",
        "Blocks (2, 3 times) and (5, 4 times) combine to (2, 3 times). The 4 disappears. Only equal minima add their counts.",
        "Each node must hold the pair (lowest value, count) for exactly its block.",
        "A segment tree works for every result that can be combined from two neighbouring blocks. Write the combine step first.",
        "combine(A, B): the pair with the smaller value. If the values are equal, that value with the sum of the counts. Use it in the build, in the update and in the query. Start the query with (∞, 0).",
        "The three cases are `a < b`, `b < a` and equality. In the update, write the leaf (its count stays 1), then combine again for each parent.",
    ],
    proof="For two neighbouring blocks, the lowest value of the union is the smaller of the two minima. A sensor shows it exactly if it is counted in a block whose minimum has this value, so the counts add up only for equal minima. So each node is right if its children are right, and a leaf is right with count 1. An update repairs all blocks that contain the changed sensor. The query splits the range into disjoint blocks and combines their pairs, starting from (∞, 0), which changes nothing.",
    complexity="O(n + q log n) time and O(n) memory.",
    failure="Storing only the minimum and trying to find the count afterwards. The count must be part of what each block stores.",
    transfer_q="You now want the two lowest *different* temperatures in a range. What must a block store, and how do two blocks combine?",
    cpp="""
    #include <iostream>
    #include <limits>
    #include <vector>
    using namespace std;

    struct Node {
        long long low;
        int many;
    };

    Node combine(const Node& a, const Node& b) {
        if (a.low < b.low) return a;
        if (b.low < a.low) return b;
        return {a.low, a.many + b.many};
    }

    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        int n, q;
        cin >> n >> q;
        vector<Node> tree(2 * n);
        for (int i = 0; i < n; ++i) {
            cin >> tree[n + i].low;
            tree[n + i].many = 1;
        }
        for (int i = n - 1; i > 0; --i) tree[i] = combine(tree[2 * i], tree[2 * i + 1]);
        while (q--) {
            char kind;
            long long a, b;
            cin >> kind >> a >> b;
            if (kind == 'S') {
                int i = static_cast<int>(a) - 1 + n;
                tree[i].low = b;
                for (i /= 2; i > 0; i /= 2) tree[i] = combine(tree[2 * i], tree[2 * i + 1]);
            } else {
                Node best{numeric_limits<long long>::max(), 0};
                int l = static_cast<int>(a) - 1 + n, r = static_cast<int>(b) + n;
                for (; l < r; l /= 2, r /= 2) {
                    if (l & 1) best = combine(best, tree[l++]);
                    if (r & 1) best = combine(best, tree[--r]);
                }
                cout << best.low << ' ' << best.many << '\\n';
            }
        }
    }
    """,
    rust="""
    use std::fmt::Write;
    use std::io::{self, Read};

    #[derive(Clone, Copy)]
    struct Node {
        low: i64,
        many: u32,
    }

    fn combine(a: Node, b: Node) -> Node {
        if a.low < b.low {
            a
        } else if b.low < a.low {
            b
        } else {
            Node { low: a.low, many: a.many + b.many }
        }
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut it = text.split_ascii_whitespace();
        let n: usize = it.next().unwrap().parse().unwrap();
        let q: usize = it.next().unwrap().parse().unwrap();
        let mut tree = vec![Node { low: 0, many: 1 }; 2 * n];
        for i in 0..n {
            tree[n + i].low = it.next().unwrap().parse().unwrap();
        }
        for i in (1..n).rev() {
            tree[i] = combine(tree[2 * i], tree[2 * i + 1]);
        }
        let mut out = String::new();
        for _ in 0..q {
            let kind = it.next().unwrap();
            let a: usize = it.next().unwrap().parse().unwrap();
            let b: i64 = it.next().unwrap().parse().unwrap();
            if kind == "S" {
                let mut i = a - 1 + n;
                tree[i].low = b;
                while i > 1 {
                    i /= 2;
                    tree[i] = combine(tree[2 * i], tree[2 * i + 1]);
                }
            } else {
                let mut best = Node { low: i64::MAX, many: 0 };
                let (mut l, mut r) = (a - 1 + n, b as usize + n);
                while l < r {
                    if l % 2 == 1 {
                        best = combine(best, tree[l]);
                        l += 1;
                    }
                    if r % 2 == 1 {
                        r -= 1;
                        best = combine(best, tree[r]);
                    }
                    l /= 2;
                    r /= 2;
                }
                writeln!(out, "{} {}", best.low, best.many).unwrap();
            }
        }
        print!("{out}");
    }
    """,
)


def gen_e05(rng, i):
    n = rng.randint(1, 8) if i < 11 else 60
    top = [12, 20, 30][i % 3] if i < 11 else 10 ** 9
    rows = []
    for _ in range(n):
        s = rng.randint(-top, top - 1)
        rows.append(f"{s} {rng.randint(s + 1, top)}\n")
    return f"{n} {rng.randint(1, min(n, 4))}\n" + "".join(rows)


exercise(
    id="B07-E05", slot="guided", title="Covered by at least k cameras", family="b07-covered-at-least-k", skill="compression-sweep", level=1800, minutes=25,
    statement="""
    A long straight fence is watched by `n` cameras. Camera `i` sees everything from metre `s_i` to metre `e_i`. The insurance pays for a stretch of fence only if at least `k` cameras see it.

    How many metres of fence are insured?
    """,
    input="First line `n` and `k`. Then `n` lines `s e`.",
    output="The total insured length in metres.",
    constraints="1 ≤ k ≤ n ≤ 2·10^5, −10^9 ≤ s < e ≤ 10^9",
    samples=["3 2\n0 10\n5 20\n8 12\n"],
    tests=["1 1\n-5 5\n", "2 2\n0 5\n5 9\n", "3 3\n0 9\n0 9\n0 9\n", "3 2\n0 4\n2 6\n4 8\n", "2 1\n-1000000000 1000000000\n0 1\n", "4 2\n0 3\n0 3\n10 13\n10 14\n", "4 1\n0 2\n2 4\n6 7\n6 9\n"],
    gen=gen_e05, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        starts = sorted(data[2::2])
        ends = sorted(data[3::2])
        insured = seen = 0
        i = j = 0
        last = starts[0]
        while j < n:
            here = starts[i] if i < n and starts[i] < ends[j] else ends[j]
            if seen >= k:
                insured += here - last
            while i < n and starts[i] == here:
                seen += 1
                i += 1
            while j < n and ends[j] == here:
                seen -= 1
                j += 1
            last = here
        print(insured)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    cams = list(zip(data[2::2], data[3::2]))
    low, high = min(data[2:]), max(data[2:])
    if high - low <= 5000:
        print(sum(sum(s <= m < e for s, e in cams) >= k for m in range(low, high)))
    else:
        marks = sorted(set(data[2:]))
        print(sum(b - a for a, b in zip(marks, marks[1:]) if sum(s <= a and b <= e for s, e in cams) >= k))
    """,
    wrong=[("counts stretches with exactly k cameras", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    events = sorted([(s, 1) for s in data[2::2]] + [(e, -1) for e in data[3::2]])
    total = seen = 0
    last = events[0][0]
    for x, d in events:
        if seen == k:
            total += x - last
        seen += d
        last = x
    print(total)
    """), ("adds the number of stretches instead of their length", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    events = sorted([(s, 1) for s in data[2::2]] + [(e, -1) for e in data[3::2]])
    total = seen = 0
    last = events[0][0]
    for x, d in events:
        if seen >= k and x > last:
            total += 1
        seen += d
        last = x
    print(total)
    """), ("ignores k and measures everything that is seen", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    total, right = 0, -10 ** 18
    for s, e in sorted(zip(data[2::2], data[3::2])):
        if e > right:
            total += e - max(s, right)
            right = e
    print(total)
    """)],
    hints=[
        "At which places along the fence can the number of cameras change at all?",
        "In the sample the places are 0, 5, 8, 10, 12 and 20. Between them the number of cameras is 1, 2, 3, 2, 1. With k = 2 the stretches 5–8, 8–10 and 10–12 count.",
        "Between two neighbouring places the number is constant. So one test decides the whole stretch.",
        "Sort all starts and all ends. A counter goes up at a start and down at an end. You also need the previous place.",
        "Go through the places in order. First: if the counter is at least k, add here − last. Then apply all changes at this place. Then last = here.",
        "The order inside the loop matters: use the counter *before* changing it, because it describes the stretch that ends here.",
    ],
    proof="The number of cameras that see a point changes only at starts and ends. Between two neighbouring places it equals the starts so far minus the ends so far, which is the counter after the changes at the left place. The program adds the length of a stretch exactly if this counter is at least k. Before the first start and after the last end the counter is 0, and k is at least 1, so nothing is missing. All changes at one place are applied together, so touching cameras cause no false stretch.",
    complexity="O(n log n) time for sorting, then O(n). O(n) memory. The size of the coordinates has no influence.",
    failure="Adding the length after changing the counter. The stretch is then judged by the cameras of the next stretch.",
    transfer_q="Camera i now has a quality q_i, and a stretch is insured if the *sum* of the qualities is at least K. What changes? And if the *best* quality must be at least K?",
)


def gen_e06(rng, i):
    if i < 11:
        n = rng.randint(1, 8)
        s = "".join(rng.choice("ab" if i % 3 else "aab") for _ in range(n))
        return f"{s}\n{rng.randint(1, 5)}\n"
    unit = "".join(rng.choice("abc") for _ in range(37))
    return f"{unit * 20}{unit[:11]}\n{rng.randint(10 ** 8, 10 ** 9)}\n"


exercise(
    id="B07-E06", slot="guided", title="The thrifty engraver", family="b07-shortest-with-k-copies", skill="string-borders", level=1810, minutes=25,
    statement="""
    An engraver must cut a line of letters in which a given word appears at least `k` times. The copies may overlap: in `ababa` the word `aba` appears twice. Every letter costs money, so the line should be as short as possible.

    Print the length of the shortest such line.
    """,
    input="First line: the word `s` of lowercase letters. Second line: `k`.",
    output="The least number of letters.",
    constraints="1 ≤ |s| ≤ 10^6, 1 ≤ k ≤ 10^9",
    samples=["aba\n3\n", "abc\n2\n"],
    tests=["a\n1\n", "a\n1000000000\n", "ab\n1\n", "aaaa\n3\n", "aabaaa\n2\n", "aabaaab\n4\n", "abcabcab\n5\n", "abacabadabacaba\n3\n", "zzzy\n1000000000\n"],
    gen=gen_e06, n=12,
    solution="""
    import sys

    def main():
        s, k = sys.stdin.read().split()
        k = int(k)
        n = len(s)
        border = [0] * n
        b = 0
        for i in range(1, n):
            while b and s[i] != s[b]:
                b = border[b - 1]
            if s[i] == s[b]:
                b += 1
            border[i] = b
        print(n + (k - 1) * (n - border[-1]))

    main()
    """,
    oracle="""
    s, k = input(), int(input())
    n = len(s)
    if k <= 6 and n <= 15:
        # Shortest walk over (letters of s that fit at the end, copies so far).
        level, seen, length = {("", 0)}, {("", 0)}, 0
        while not any(c == k for _, c in level):
            nxt = set()
            for tail, c in level:
                for letter in set(s):
                    line = tail + letter
                    d = c + (line[-n:] == s)
                    while not s.startswith(line) or len(line) > n:
                        line = line[1:]
                    if (line, d) not in seen:
                        seen.add((line, d))
                        nxt.add((line, d))
            level, length = nxt, length + 1
        print(length)
    else:
        shift = next(p for p in range(1, n + 1) if s[p:] == s[:n - p])
        print(n + (k - 1) * shift)
    """,
    wrong=[("does not let copies overlap", """
    s, k = input(), int(input())
    print(len(s) * k)
    """), ("falls back to zero on a mismatch", """
    s, k = input(), int(input())
    n, b = len(s), 0
    for i in range(1, n):
        if s[i] != s[b]:
            b = 0
        if s[i] == s[b]:
            b += 1
    print(n + (k - 1) * (n - b))
    """), ("lets the word overlap itself completely", """
    s, k = input(), int(input())
    n = len(s)
    b = max(x for x in range(n + 1) if s[:x] == s[n - x:])
    print(n + (k - 1) * (n - b))
    """)],
    hints=[
        "You already have one copy at the end of the line. How many new letters do you need for the next copy?",
        "For `aba` the next copy can use the last `a`, so two new letters are enough: 3, 5, 7, …",
        "The letters that both copies share are an ending of the word and also a beginning of it. You want them as long as possible, but not the whole word.",
        "The border table gives the longest such overlap in linear time. Only its last entry is needed.",
        "Compute the border b of the whole word. Each further copy costs n − b letters. Print n + (k − 1) · (n − b).",
        "On a mismatch use `b = border[b - 1]` in a `while` loop, then compare again. Test your table on `aabaaa`: 0 1 0 1 2 2.",
    ],
    proof="Look at the ends of the first k copies in any valid line. Two copies whose ends are d < n letters apart share n − d letters, and these are both an ending and a beginning of the word, so n − d is a border length and d ≥ n − b. If they are n or more apart, then d ≥ n − b as well. So the k ends stretch over at least (k − 1)(n − b) letters, and the first copy needs n letters. Writing each new copy with the longest overlap reaches this bound.",
    complexity="O(|s|) time and memory. The answer reaches 10^15, so use 64-bit integers.",
    failure="Resetting the overlap to 0 after a mismatch. For `aabaaa` that gives a border of 1 instead of 2.",
    transfer_q="The line must now contain two different words `s` and `t`, once each. Which overlaps do you have to compare, and what if one word lies inside the other?",
    cpp="""
    #include <iostream>
    #include <string>
    #include <vector>
    using namespace std;
    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        string s;
        long long k;
        cin >> s >> k;
        const size_t n = s.size();
        vector<size_t> border(n, 0);
        size_t b = 0;
        for (size_t i = 1; i < n; ++i) {
            while (b > 0 && s[i] != s[b]) b = border[b - 1];
            if (s[i] == s[b]) ++b;
            border[i] = b;
        }
        const long long len = static_cast<long long>(n);
        const long long fresh = len - static_cast<long long>(border[n - 1]);
        cout << len + (k - 1) * fresh << '\\n';
    }
    """,
    rust="""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut it = text.split_ascii_whitespace();
        let s = it.next().expect("word").as_bytes();
        let k: u64 = it.next().expect("k").parse().expect("integer");
        let n = s.len();
        let mut border = vec![0_usize; n];
        let mut b = 0;
        for i in 1..n {
            while b > 0 && s[i] != s[b] {
                b = border[b - 1];
            }
            if s[i] == s[b] {
                b += 1;
            }
            border[i] = b;
        }
        let fresh = (n - border[n - 1]) as u64;
        println!("{}", n as u64 + (k - 1) * fresh);
    }
    """,
)


def gen_e07(rng, i):
    n = rng.randint(1, 10) if i < 10 else 150
    top = [2, 4, 7][i % 3] if i < 10 else 25
    q = rng.randint(3, 10) if i < 10 else 120
    rows = []
    for _ in range(q):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)}\n")
    return f"{n} {q}\n{' '.join(str(rng.randint(1, top) * 1000003 % 999999937) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B07-E07", slot="guided", title="Different stickers", family="b07-distinct-in-range", skill="offline-queries", level=1850, minutes=32,
    statement="""
    A long strip carries `n` stickers. Each sticker shows a picture, given by its number. Children point at a part of the strip, from sticker `l` to sticker `r`, and ask how many *different* pictures it shows.

    All `q` questions are written down before you start. Answer them in the order in which they were asked.
    """,
    input="First line `n` and `q`. Second line: the picture numbers. Then `q` lines `l r`.",
    output="One line per question: the number of different pictures.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ picture number ≤ 10^9, 1 ≤ l ≤ r ≤ n",
    samples=["6 4\n5 7 5 5 9 7\n1 4\n3 6\n2 2\n1 6\n"],
    tests=["1 1\n8\n1 1\n", "4 3\n1 1 1 1\n1 4\n2 3\n4 4\n", "5 4\n1 2 3 4 5\n1 5\n5 5\n2 4\n1 1\n", "6 3\n1 2 1 2 1 2\n2 6\n1 6\n1 2\n", "4 2\n1000000000 1 1000000000 1\n1 3\n2 4\n"],
    gen=gen_e07, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        picture = data[2:2 + n]
        asks = data[2 + n:]
        ending = [[] for _ in range(n + 1)]
        for j in range(q):
            ending[asks[2 * j + 1]].append(j)
        tree = [0] * (n + 1)
        last = {}
        answer = [0] * q
        kinds = 0
        for r in range(1, n + 1):
            x = picture[r - 1]
            old = last.get(x, 0)
            if old:
                while old <= n:
                    tree[old] -= 1
                    old += old & -old
            else:
                kinds += 1
            last[x] = r
            i = r
            while i <= n:
                tree[i] += 1
                i += i & -i
            for j in ending[r]:
                before = 0
                i = asks[2 * j] - 1
                while i > 0:
                    before += tree[i]
                    i -= i & -i
                answer[j] = kinds - before
        print("\\n".join(map(str, answer)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    a = input().split()
    for _ in range(q):
        l, r = map(int, input().split())
        print(len(set(a[l - 1:r])))
    """,
    wrong=[("subtracts counts of different pictures in two beginnings", """
    n, q = map(int, input().split())
    a = input().split()
    kinds, seen = [0], set()
    for x in a:
        seen.add(x)
        kinds.append(len(seen))
    for _ in range(q):
        l, r = map(int, input().split())
        print(kinds[r] - kinds[l - 1])
    """), ("prints the answers in the order of the right ends", """
    n, q = map(int, input().split())
    a = input().split()
    asks = [tuple(map(int, input().split())) for _ in range(q)]
    for l, r in sorted(asks, key=lambda x: x[1]):
        print(len(set(a[l - 1:r])))
    """), ("never removes the earlier mark of a picture", """
    n, q = map(int, input().split())
    a = input().split()
    for _ in range(q):
        l, r = map(int, input().split())
        print(r - l + 1)
    """)],
    hints=[
        "A picture that appears five times in the part must be counted once. Which one of the five could stand for all of them?",
        "Stickers 5 7 5 5, part 1 to 4. Let the *last* 5 (position 4) and the last 7 (position 2) carry a mark. Two marks, two pictures. Now move l to 3: one mark is left.",
        "Fix the right end r. Mark for every picture its last position up to r. Then the answer for (l, r) is the number of marks at positions ≥ l.",
        "Moving r one step to the right moves only one mark. A Fenwick tree counts marks. The questions must be handled by increasing r.",
        "For r from 1 to n: remove the mark at the last position of picture[r], if there is one. Set a mark at r and remember r as the last position. Answer all questions that end at r: marks from l to r.",
        "Group the question numbers by right end: `ending[r].append(j)`. Store results as `answer[j] = …` and print at the end.",
    ],
    proof="After step r there is exactly one mark per picture that occurs in positions 1 to r, at its last occurrence. A picture occurs in the part l to r exactly if its last occurrence up to r is at least l. So the number of marks from l to r is the number of different pictures in the part. Step r changes only the mark of one picture, so the claim stays true. Every question is answered at the step of its right end and stored under its own number.",
    complexity="O((n + q) log n) time and O(n + q) memory.",
    failure="Marking the *first* occurrence of each picture. If the part begins after it, the picture is missed although it occurs again later.",
    transfer_q="Stickers may now be replaced between questions. Which part of this method breaks, and why does sorting by r no longer work?",
)


def gen_e08(rng, i):
    n = rng.randint(1, 9)
    letters = "ab" if i % 2 else "abc"
    words = []
    for _ in range(n):
        if words and rng.random() < 0.4:
            base = rng.choice(words)
            w = base[:rng.randint(1, len(base))] + "".join(rng.choice(letters) for _ in range(rng.randint(0, 2)))
        else:
            w = "".join(rng.choice(letters) for _ in range(rng.randint(1, 5)))
        words.append(w)
    return f"{n}\n" + "\n".join(words) + "\n"


exercise(
    id="B07-E08", slot="guided", title="As few keys as possible", family="b07-shortest-unique-prefix", skill="tries", level=1800, minutes=25,
    statement="""
    A phone completes names from their first letters. For each name in the list, find the shortest beginning that no *other* entry of the list starts with. Typing it is enough to select the name.

    Sometimes no such beginning exists, for example if the name is itself the beginning of another entry, or if the same name is in the list twice. Then print `-` for it.
    """,
    input="First line `n`. Then `n` lines with one name each, in lowercase letters.",
    output="`n` lines, in input order: the shortest beginning that selects the name, or `-`.",
    constraints="1 ≤ n ≤ 10^5. The names have at least one letter and at most 5·10^5 letters in total.",
    samples=["5\nanna\nanton\nbea\nbeate\nchris\n"],
    tests=["1\nz\n", "2\nab\nab\n", "3\na\nab\nabc\n", "3\nabc\nabd\nabe\n", "4\nkim\nkim\nkira\nlea\n", "2\naaaaaaaaaa\naaaaaaaaab\n"],
    gen=gen_e08, n=13,
    solution="""
    import sys

    def main():
        names = sys.stdin.read().split()[1:]
        child = [{}]
        through = [0]
        for name in names:
            v = 0
            for letter in name:
                w = child[v].get(letter)
                if w is None:
                    w = len(child)
                    child[v][letter] = w
                    child.append({})
                    through.append(0)
                v = w
                through[v] += 1
        out = []
        for name in names:
            v = 0
            answer = "-"
            for i, letter in enumerate(name, 1):
                v = child[v][letter]
                if through[v] == 1:
                    answer = name[:i]
                    break
            out.append(answer)
        print("\\n".join(out))

    main()
    """,
    oracle="""
    n = int(input())
    names = [input() for _ in range(n)]
    for i, name in enumerate(names):
        others = names[:i] + names[i + 1:]
        fits = [name[:k] for k in range(1, len(name) + 1) if not any(o.startswith(name[:k]) for o in others)]
        print(fits[0] if fits else "-")
    """,
    wrong=[("prints the whole name when nothing shorter works", """
    n = int(input())
    names = [input() for _ in range(n)]
    for i, name in enumerate(names):
        others = names[:i] + names[i + 1:]
        fits = [name[:k] for k in range(1, len(name) + 1) if not any(o.startswith(name[:k]) for o in others)]
        print(fits[0] if fits else name)
    """), ("removes repeated names first", """
    n = int(input())
    names = [input() for _ in range(n)]
    kinds = set(names)
    for name in names:
        fits = [name[:k] for k in range(1, len(name) + 1) if not any(o.startswith(name[:k]) for o in kinds - {name})]
        print(fits[0] if fits else "-")
    """), ("compares only with the next name in the list", """
    n = int(input())
    names = [input() for _ in range(n)] + [""]
    for name, after in zip(names, names[1:]):
        k = 1
        while k <= len(name) and after.startswith(name[:k]):
            k += 1
        print(name[:k] if k <= len(name) else "-")
    """)],
    hints=[
        "When is a beginning good enough? Say it as a count: how many entries of the list start with it?",
        "`bea` and `beate`: every beginning of `bea` is also a beginning of `beate`. So `bea` gets `-`, while `beate` gets `beat`.",
        "A beginning selects a name exactly if one single entry, the name itself, starts with it. Longer beginnings never have a larger count.",
        "Store all names in a trie and count at each node how many entries pass through it.",
        "Insert all names first. Then walk each name again from the root. The first node with count 1 gives the answer. If the name ends before that, print `-`.",
        "The second walk is `v = child[v][letter]` and then `if through[v] == 1`. Do not start answering before all names are inserted.",
    ],
    proof="The node of a beginning p has a count equal to the number of entries that start with p, because each entry adds 1 to each node on its path. The name itself always contributes 1. So no other entry starts with p exactly if the count is 1. The walk checks the beginnings from short to long, so the first hit is the shortest. If no node on the path has count 1, every beginning, including the full name, is also a beginning of another entry, and the answer is `-`. Equal names raise the count together and therefore both get `-`.",
    complexity="O(L) time and at most L + 1 nodes, where L is the total number of letters. An array of 26 children per node needs about 52 MB for 5·10^5 nodes.",
    failure="Answering while names are still being inserted. A later name can make an earlier beginning ambiguous.",
    transfer_q="The phone may show up to three suggestions. Now a beginning is good if at most three entries start with it. What changes in the walk?",
    cpp="""
    #include <array>
    #include <iostream>
    #include <string>
    #include <vector>
    using namespace std;
    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        int n;
        cin >> n;
        vector<string> names(n);
        vector<array<int, 26>> child(1);
        child[0].fill(0);
        vector<int> through(1, 0);
        for (string& name : names) {
            cin >> name;
            int v = 0;
            for (char letter : name) {
                const int c = letter - 'a';
                if (child[v][c] == 0) {
                    const int fresh = static_cast<int>(child.size());
                    child[v][c] = fresh;
                    child.emplace_back();
                    child.back().fill(0);
                    through.push_back(0);
                }
                v = child[v][c];
                ++through[v];
            }
        }
        for (const string& name : names) {
            int v = 0;
            size_t used = 0;
            bool found = false;
            while (used < name.size() && !found) {
                v = child[v][name[used] - 'a'];
                ++used;
                found = through[v] == 1;
            }
            cout << (found ? name.substr(0, used) : "-") << '\\n';
        }
    }
    """,
    rust="""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let names: Vec<&str> = text.split_ascii_whitespace().skip(1).collect();
        let mut child: Vec<[u32; 26]> = vec![[0; 26]];
        let mut through: Vec<u32> = vec![0];
        for name in &names {
            let mut v = 0_usize;
            for letter in name.bytes() {
                let c = (letter - b'a') as usize;
                if child[v][c] == 0 {
                    child[v][c] = child.len() as u32;
                    child.push([0; 26]);
                    through.push(0);
                }
                v = child[v][c] as usize;
                through[v] += 1;
            }
        }
        let mut out = String::new();
        for name in &names {
            let mut v = 0_usize;
            let mut answer = "-";
            for (i, letter) in name.bytes().enumerate() {
                v = child[v][(letter - b'a') as usize] as usize;
                if through[v] == 1 {
                    answer = &name[..=i];
                    break;
                }
            }
            out.push_str(answer);
            out.push('\\n');
        }
        print!("{out}");
    }
    """,
)


def gen_e09(rng, i):
    n = rng.randint(2, 7)
    m = rng.randint(1, n + 2)
    rows = []
    for _ in range(m):
        if rows and rng.random() < 0.3:
            a, b = rng.choice(rows)
            rows.append((b, a) if rng.random() < .5 else (a, b))
        else:
            rows.append(tuple(rng.sample(range(1, n + 1), 2)))
    return f"{n} {m}\n" + "".join(f"{a} {b}\n" for a, b in rows)


exercise(
    id="B07-E09", slot="debug", title="False alarm on the twin cable", family="b07-parallel-links", skill="scc-bridges", level=1830, minutes=28,
    statement="""
    A data centre has `n` machines and `m` cables. A cable is *critical* if unplugging it alone separates two machines that could reach each other before. The program below should list the numbers of all critical cables.

    Technicians report false alarms: some listed cables can be unplugged without any effect. No critical cable has ever been missed. Find the smallest network with a false alarm and repair the program.
    """,
    input="First line `n` and `m`. Then `m` lines `a b`. Cables are numbered 1 to `m` in this order. The network need not be connected.",
    output="First line: the number of critical cables. Second line: their numbers in increasing order, or an empty line if there are none.",
    constraints="2 ≤ n ≤ 2·10^5, 1 ≤ m ≤ 2·10^5, a ≠ b",
    samples=["5 5\n1 2\n2 3\n3 1\n3 4\n4 5\n"],
    tests=["2 1\n1 2\n", "2 2\n1 2\n2 1\n", "3 3\n1 2\n2 3\n2 3\n", "4 2\n1 2\n3 4\n", "4 5\n1 2\n1 2\n2 3\n3 4\n4 3\n", "3 3\n1 2\n1 2\n1 2\n"],
    gen=gen_e09, n=14,
    starter="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        for i in range(1, m + 1):
            a, b = data[2 * i], data[2 * i + 1]
            adj[a].append((b, i))
            adj[b].append((a, i))
        tin = [0] * (n + 1)
        low = [0] * (n + 1)
        via = [0] * (n + 1)
        parent = [0] * (n + 1)
        order = []
        for root in range(1, n + 1):
            stack = [(root, 0, 0)]
            while stack:
                v, cable, came = stack.pop()
                if tin[v]:
                    continue
                order.append(v)
                tin[v] = low[v] = len(order)
                via[v], parent[v] = cable, came
                for w, i in adj[v]:
                    if not tin[w]:
                        stack.append((w, i, v))
        for v in reversed(order):
            for w, i in adj[v]:
                if w == parent[v]:
                    continue
                low[v] = min(low[v], low[w] if parent[w] == v else tin[w])
        critical = sorted(via[v] for v in order if via[v] and low[v] == tin[v])
        print(len(critical))
        print(*critical)

    main()
    """,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        for i in range(1, m + 1):
            a, b = data[2 * i], data[2 * i + 1]
            adj[a].append((b, i))
            adj[b].append((a, i))
        tin = [0] * (n + 1)
        low = [0] * (n + 1)
        via = [0] * (n + 1)
        order = []
        for root in range(1, n + 1):
            stack = [(root, 0)]
            while stack:
                v, cable = stack.pop()
                if tin[v]:
                    continue
                order.append(v)
                tin[v] = low[v] = len(order)
                via[v] = cable
                for w, i in adj[v]:
                    if not tin[w]:
                        stack.append((w, i))
        for v in reversed(order):
            for w, i in adj[v]:
                if i == via[v]:
                    continue
                low[v] = min(low[v], low[w] if via[w] == i else tin[w])
        critical = sorted(via[v] for v in order if via[v] and low[v] == tin[v])
        print(len(critical))
        print(*critical)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    cables = {i: (data[2 * i], data[2 * i + 1]) for i in range(1, m + 1)}

    def parts(skip):
        group = list(range(n + 1))
        for i, (a, b) in cables.items():
            if i != skip and group[a] != group[b]:
                old, new = group[a], group[b]
                group = [new if g == old else g for g in group]
        return len(set(group[1:]))

    whole = parts(0)
    critical = [i for i in cables if parts(i) > whole]
    print(len(critical))
    print(*critical)
    """,
    wrong=[("counts twin cables as one cable", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    first = {}
    for i in range(1, m + 1):
        first.setdefault(frozenset(data[2 * i:2 * i + 2]), i)
    def parts(skip):
        group = list(range(n + 1))
        for pair, i in first.items():
            a, b = pair
            if i != skip and group[a] != group[b]:
                old, new = group[a], group[b]
                group = [new if g == old else g for g in group]
        return len(set(group[1:]))
    whole = parts(0)
    critical = sorted(i for i in first.values() if parts(i) > whole)
    print(len(critical))
    print(*critical)
    """), ("walks only from machine 1", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    cables = {i: (data[2 * i], data[2 * i + 1]) for i in range(1, m + 1)}
    def reach(skip):
        seen, grew = {1}, True
        while grew:
            grew = False
            for i, (a, b) in cables.items():
                if i != skip and (a in seen) != (b in seen):
                    seen |= {a, b}
                    grew = True
        return len(seen)
    critical = [i for i in cables if reach(i) < reach(0)]
    print(len(critical))
    print(*critical)
    """)],
    hints=[
        "A false alarm means low[v] stayed too large. Which connection from v to an earlier machine did the program refuse to look at?",
        "Take two machines and two cables between them. Neither cable is critical. Follow the program for machine 2.",
        "The walk must ignore the one cable it arrived by, because that cable is under test. Every other cable is a real detour.",
        "Machines are not enough to identify a cable. The cable number is already stored in the lists.",
        "In the backward loop, compare cable numbers: skip cable i only if it is the one used to enter v. Use the same idea to recognise a child.",
        "Replace the test on `w == parent[v]` by a test on `i` and `via[v]`, and the child test on `parent[w] == v` by one on `via[w]`.",
    ],
    proof="In the repaired program, low[v] is the smallest visiting time that the subtree of v touches by any cable other than the one above v. A second cable to the parent is such a cable, so low[v] ≤ tin[parent] < tin[v], and the cable above v is not listed. If no other cable leaves the subtree upwards, low[v] = tin[v], and unplugging the cable separates the subtree. A cable outside the search trees always closes a cycle and is never critical. Starting a walk at each unvisited machine covers all parts of the network.",
    complexity="O(n + m) time and memory.",
    failure="Removing repeated cables before the search. The remaining twin is then reported as critical, which is the same false alarm.",
    transfer_q="Now a *machine* may fail together with all its cables. Do twin cables still matter? Which comparison between low and tin do you need?",
)


def gen_e10(rng, i):
    n = rng.randint(1, 9)
    q = rng.randint(4, 12)
    first = "".join(f"{rng.randint(0, 5)} {rng.randint(0, 9)}\n" for _ in range(n))
    ops = []
    for _ in range(q):
        if rng.random() < 0.35:
            ops.append(f"S {rng.randint(1, n)} {rng.randint(0, 5)} {rng.randint(0, 9)}")
        else:
            l = rng.randint(1, n)
            ops.append(f"Q {l} {rng.randint(l, n)} {rng.randint(0, 9)}")
    ops.append(f"Q 1 {n} 1")
    return f"{n} {len(ops)}\n{first}" + "\n".join(ops) + "\n"


exercise(
    id="B07-E10", slot="debug", title="Machines in the wrong order", family="b07-ordered-merge", skill="segment-tree", level=1890, minutes=35,
    statement="""
    A factory line has `n` machines. Machine `i` turns a number `x` into `a_i · x + b_i`. A number that enters at machine `l` passes `l`, `l + 1`, …, `r` in this order. `S i a b` changes machine `i`. `Q l r x` asks what comes out, modulo 1,000,000,007.

    The program below keeps a tree of combined machines. It is right for many questions and wrong for others. Find a smallest failing case, explain which pieces are combined in the wrong order, and repair it.
    """,
    input="First line `n` and `q`. Then `n` lines `a_i b_i`. Then `q` lines `S i a b` or `Q l r x`. There is at least one `Q`.",
    output="One line per `Q`: the result modulo 1,000,000,007.",
    constraints="1 ≤ n, q ≤ 10^5, 0 ≤ a, b, x ≤ 10^9, 1 ≤ l ≤ r ≤ n",
    samples=["4 4\n2 1\n3 0\n1 5\n4 2\nQ 1 2 1\nQ 1 4 1\nS 2 0 7\nQ 1 4 1\n"],
    tests=["1 1\n5 6\nQ 1 1 7\n", "3 1\n2 1\n3 0\n1 5\nQ 1 3 1\n", "3 1\n1 1\n2 0\n3 1\nQ 1 2 0\n", "7 3\n1 1\n2 1\n3 1\n4 1\n5 1\n6 1\n7 1\nQ 1 7 1\nQ 1 6 1\nQ 2 7 1\n",
           "2 2\n1000000000 1000000000\n1000000000 1000000000\nQ 1 2 1000000000\nQ 2 2 1000000000\n"],
    gen=gen_e10, n=13,
    starter="""
    import sys

    MOD = 1_000_000_007

    def then(f, g):
        # first machine f, then machine g
        return (f[0] * g[0] % MOD, (f[1] * g[0] + g[1]) % MOD)

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        tree = [(1, 0)] * n
        p = 2
        for _ in range(n):
            tree.append((int(data[p]), int(data[p + 1])))
            p += 2
        for i in range(n - 1, 0, -1):
            tree[i] = then(tree[2 * i], tree[2 * i + 1])
        out = []
        for _ in range(q):
            a, b, c = int(data[p + 1]), int(data[p + 2]), int(data[p + 3])
            if data[p] == b"S":
                i = a - 1 + n
                tree[i] = (b, c)
                while i > 1:
                    i //= 2
                    tree[i] = then(tree[2 * i], tree[2 * i + 1])
            else:
                result = (1, 0)
                l, r = a - 1 + n, b + n
                while l < r:
                    if l & 1:
                        result = then(result, tree[l])
                        l += 1
                    if r & 1:
                        r -= 1
                        result = then(result, tree[r])
                    l //= 2
                    r //= 2
                out.append((result[0] * c + result[1]) % MOD)
            p += 4
        print("\\n".join(map(str, out)))

    main()
    """,
    solution="""
    import sys

    MOD = 1_000_000_007

    def then(f, g):
        # first machine f, then machine g
        return (f[0] * g[0] % MOD, (f[1] * g[0] + g[1]) % MOD)

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        tree = [(1, 0)] * n
        p = 2
        for _ in range(n):
            tree.append((int(data[p]), int(data[p + 1])))
            p += 2
        for i in range(n - 1, 0, -1):
            tree[i] = then(tree[2 * i], tree[2 * i + 1])
        out = []
        for _ in range(q):
            a, b, c = int(data[p + 1]), int(data[p + 2]), int(data[p + 3])
            if data[p] == b"S":
                i = a - 1 + n
                tree[i] = (b, c)
                while i > 1:
                    i //= 2
                    tree[i] = then(tree[2 * i], tree[2 * i + 1])
            else:
                left = right = (1, 0)
                l, r = a - 1 + n, b + n
                while l < r:
                    if l & 1:
                        left = then(left, tree[l])
                        l += 1
                    if r & 1:
                        r -= 1
                        right = then(tree[r], right)
                    l //= 2
                    r //= 2
                whole = then(left, right)
                out.append((whole[0] * c + whole[1]) % MOD)
            p += 4
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    line = [tuple(map(int, input().split())) for _ in range(n)]
    for _ in range(q):
        op = input().split()
        i, j, x = map(int, op[1:])
        if op[0] == "S":
            line[i - 1] = (j, x)
        else:
            for a, b in line[i - 1:j]:
                x = (a * x + b) % 1_000_000_007
            print(x)
    """,
    wrong=[("collects the right pieces separately but appends them at the end", """
    import sys
    M = 1_000_000_007
    def then(f, g):
        return (f[0] * g[0] % M, (f[1] * g[0] + g[1]) % M)
    data = sys.stdin.read().split()
    n, q = int(data[0]), int(data[1])
    tree = [(1, 0)] * n + [(int(data[2 + 2 * i]), int(data[3 + 2 * i])) for i in range(n)]
    p = 2 + 2 * n
    for i in range(n - 1, 0, -1):
        tree[i] = then(tree[2 * i], tree[2 * i + 1])
    for _ in range(q):
        a, b, c = map(int, data[p + 1:p + 4])
        if data[p] == "S":
            i = a - 1 + n
            tree[i] = (b, c)
            while i > 1:
                i //= 2
                tree[i] = then(tree[2 * i], tree[2 * i + 1])
        else:
            left = right = (1, 0)
            l, r = a - 1 + n, b + n
            while l < r:
                if l & 1:
                    left = then(left, tree[l]); l += 1
                if r & 1:
                    r -= 1; right = then(right, tree[r])
                l //= 2; r //= 2
            f = then(left, right)
            print((f[0] * c + f[1]) % M)
        p += 4
    """), ("sends the number through the machines from right to left", """
    n, q = map(int, input().split())
    line = [tuple(map(int, input().split())) for _ in range(n)]
    for _ in range(q):
        op = input().split()
        i, j, x = map(int, op[1:])
        if op[0] == "S":
            line[i - 1] = (j, x)
        else:
            for a, b in reversed(line[i - 1:j]):
                x = (a * x + b) % 1_000_000_007
            print(x)
    """)],
    hints=[
        "Does it matter whether a number is first doubled and then increased by 1, or the other way round? Then the order of the pieces matters too.",
        "Use three machines and the question 1 to 3. Write down in which order the loop picks up its pieces: which machines, and from which end?",
        "Pieces from the left end arrive from left to right. Pieces from the right end arrive from right to left.",
        "The tree itself is right: each node combines its left child, then its right child. Only the query mixes the pieces.",
        "Keep two results. New left pieces go *after* what you have on the left. New right pieces go *before* what you have on the right. At the end: left, then right.",
        "On the right side the arguments of `then` swap places: the new piece comes first. Both results start as the machine (1, 0), which changes nothing.",
    ],
    proof="Running f and then g gives x ↦ g₀(f₀x + f₁) + g₁, which `then` computes. Grouping does not matter for running machines one after another, but order does. During the query, the machines already collected on the left are those from l up to just before the current left node, in order. The machines collected on the right are those behind the current right border, up to r, in order. A new left piece follows directly after the left part, and a new right piece stands directly before the right part. So both parts stay in order, and joined they are exactly the machines l to r.",
    complexity="n + O(q log n) combinations of two machines, each with a few multiplications, and O(n) memory.",
    failure="Splitting into two results but still adding the right pieces at the end. The order is then wrong as soon as two pieces come from the right.",
    transfer_q="Every number should now run from machine r *down* to l. Can you answer that with the same tree? What does each node have to store in addition?",
)


def gen_e11(rng, i):
    unit = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
    s = unit * rng.randint(1, 5)
    if i % 3 == 1:
        s += unit[:rng.randint(0, len(unit))]
    if i % 3 == 2:
        s = "".join(rng.choice("ab") for _ in range(rng.randint(1, 9)))
    return s + "\n"


exercise(
    id="B07-E11", slot="contrast", title="How many copies of the motif", family="b07-whole-copies", skill="string-borders", level=1820, minutes=25,
    statement="""
    A ribbon carries a line of letters. The printer wants to know whether it is made of one motif, printed several times without a gap and without a rest. Among all motifs that work, the shortest one gives the largest number of copies. The whole line always counts as one copy of itself.

    The flawed program computes the largest border and divides. First supply one legal line where it is wrong, then write a correct program that prints the largest number of copies.
    """,
    input="One line with a word of lowercase letters.",
    output="The largest number of copies.",
    constraints="1 ≤ length ≤ 10^6",
    samples=["abcabcabc\n", "abcd\n"],
    tests=["ababa\n", "a\n", "aaaa\n", "abaab\n", "aabaabaa\n", "abab\n", "abaaba\n", "zz\n"],
    gen=gen_e11, n=14,
    flawed="""
    import sys

    s = sys.stdin.readline().strip()
    n = len(s)
    border = [0] * n
    b = 0
    for i in range(1, n):
        while b and s[i] != s[b]:
            b = border[b - 1]
        if s[i] == s[b]:
            b += 1
        border[i] = b
    print(n // (n - border[-1]))
    """,
    valid="""
    import sys

    lines = sys.stdin.read().split()
    if len(lines) != 1:
        print("invalid: give exactly one word")
    elif not (lines[0].isascii() and lines[0].isalpha() and lines[0].islower()):
        print("invalid: only lowercase letters a to z")
    elif len(lines[0]) > 10 ** 6:
        print("invalid: at most 10^6 letters")
    else:
        print("valid")
    """,
    solution="""
    import sys

    def main():
        s = sys.stdin.readline().strip()
        n = len(s)
        border = [0] * n
        b = 0
        for i in range(1, n):
            while b and s[i] != s[b]:
                b = border[b - 1]
            if s[i] == s[b]:
                b += 1
            border[i] = b
        shift = n - border[-1]
        print(n // shift if n % shift == 0 else 1)

    main()
    """,
    oracle="""
    s = input().strip()
    n = len(s)
    print(max(k for k in range(1, n + 1) if n % k == 0 and s[:n // k] * k == s))
    """,
    wrong=[("counts how often the first letter occurs", """
    s = input().strip()
    print(s.count(s[0]))
    """), ("counts copies of the motif without checking the rest", """
    s = input().strip()
    n = len(s)
    for p in range(1, n + 1):
        if all(s[i] == s[i - p] for i in range(p, n)):
            print(n // p)
            break
    """)],
    hints=[
        "The program divides the length by a shift. What must be true about this division if the ribbon has no rest?",
        "Try `ababa`. The largest border is `aba`, the shift is 2. The program says 2 copies. Two copies of what?",
        "A shift p says only that each letter equals the letter p places earlier. The line may still end in the middle of a motif.",
        "The border table is right and gives the smallest shift. Only the last step needs one more test.",
        "shift = n − border. If n is divisible by the shift, the answer is n / shift. Otherwise the answer is 1.",
        "`n % shift == 0` is the missing test. You do not need to try other shifts. The proof explains why.",
    ],
    proof="Let p = n − b be the smallest shift with s[i] = s[i − p]. If p divides n, the line is n / p copies of its first p letters, and no shorter motif works, because its length would be a smaller shift. If p does not divide n, suppose there were a motif of length d < n that divides n. Then d is also a shift and d ≥ p, and because d ≤ n / 2, we have p + d ≤ n. With p + d ≤ n, both shifts together give the shift g = gcd(p, d): from any position one can step by +d or −p and stay inside the line. Since p is the smallest shift, g = p, so p divides d and therefore n. This is a contradiction, so the answer is 1.",
    complexity="O(n) time and memory.",
    failure="Trusting the smallest shift alone. It describes a pattern that continues, not one that ends exactly at the edge.",
    transfer_q="You may cut letters off the right end of the ribbon. For every possible cut, how many copies does the rest contain? Which entries of the table do you need?",
)


def gen_e12(rng, i):
    n = rng.randint(1, 12)
    q = rng.randint(3, 9)
    mod = [10, 12, 7, 1000, 1, 97, 64][i % 7]
    rows = []
    for _ in range(q):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)}\n")
    return f"{n} {q} {mod}\n{' '.join(str(rng.randint(0 if i % 2 else 1, 9)) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B07-E12", slot="contrast", title="Products from a fixed table", family="b07-overlapping-blocks", skill="lca-lifting", level=1850, minutes=32,
    statement="""
    A list of `n` numbers never changes. Each of `q` questions asks for the product of the numbers at positions `l` to `r`, modulo `M`. `M` is not necessarily prime, and the list may contain zeros.

    The flawed program uses a table of blocks with lengths 1, 2, 4, … and answers each question with two blocks, the same way it is done for a minimum. First supply one legal input where it is wrong. Then write a correct program that is fast enough.
    """,
    input="First line `n q M`. Second line: the `n` numbers. Then `q` lines `l r`.",
    output="One line per question: the product modulo `M`.",
    constraints="1 ≤ n, q ≤ 10^5, 1 ≤ M ≤ 10^9, 0 ≤ numbers ≤ 10^9, 1 ≤ l ≤ r ≤ n",
    samples=["4 2 100\n3 1 1 7\n1 4\n1 2\n"],
    tests=["3 1 100\n2 3 5\n1 3\n", "1 1 1\n5\n1 1\n", "5 3 10\n2 5 0 3 4\n1 2\n3 5\n4 5\n", "6 2 1000000000\n999999999 999999999 999999999 2 5 1000000000\n1 5\n1 6\n", "7 3 12\n2 2 2 2 2 2 2\n1 7\n2 4\n3 7\n"],
    gen=gen_e12, n=14,
    flawed="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, q, mod = data[:3]
    rows = [[x % mod for x in data[3:3 + n]]]
    width = 1
    while 2 * width <= n:
        last = rows[-1]
        rows.append([last[i] * last[i + width] % mod for i in range(n - 2 * width + 1)])
        width *= 2
    for j in range(3 + n, 3 + n + 2 * q, 2):
        l, r = data[j] - 1, data[j + 1] - 1
        k = (r - l + 1).bit_length() - 1
        if r - l + 1 == 1 << k:
            print(rows[k][l])
        else:
            print(rows[k][l] * rows[k][r - (1 << k) + 1] % mod)
    """,
    valid="""
    import sys

    def problem(text):
        try:
            data = list(map(int, text.split()))
        except ValueError:
            return "only integers are allowed"
        if len(data) < 3:
            return "the first line needs n, q and M"
        n, q, mod = data[:3]
        if not (1 <= n <= 10 ** 5 and 1 <= q <= 10 ** 5 and 1 <= mod <= 10 ** 9):
            return "n, q or M is out of range"
        if len(data) != 3 + n + 2 * q:
            return "need n numbers and q pairs"
        if not all(0 <= x <= 10 ** 9 for x in data[3:3 + n]):
            return "numbers must be between 0 and 10^9"
        asks = data[3 + n:]
        if not all(1 <= l <= r <= n for l, r in zip(asks[::2], asks[1::2])):
            return "each question needs 1 <= l <= r <= n"
        return ""

    issue = problem(sys.stdin.read())
    print("invalid: " + issue if issue else "valid")
    """,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q, mod = data[:3]
        rows = [[x % mod for x in data[3:3 + n]]]
        width = 1
        while 2 * width <= n:
            last = rows[-1]
            rows.append([last[i] * last[i + width] % mod for i in range(n - 2 * width + 1)])
            width *= 2
        out = []
        for j in range(3 + n, 3 + n + 2 * q, 2):
            at = data[j] - 1
            length = data[j + 1] - at
            result = 1 % mod
            k = 0
            while length:
                if length & 1:
                    result = result * rows[k][at] % mod
                    at += 1 << k
                length >>= 1
                k += 1
            out.append(result)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q, mod = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        l, r = map(int, input().split())
        product = 1
        for x in a[l - 1:r]:
            product *= x
        print(product % mod)
    """,
    wrong=[("divides two products of beginnings", """
    n, q, mod = map(int, input().split())
    a = list(map(int, input().split()))
    p = [1]
    for x in a:
        p.append(p[-1] * x % mod)
    for _ in range(q):
        l, r = map(int, input().split())
        print(p[r] // p[l - 1] % mod if p[l - 1] else 0)
    """), ("multiplies by a modular inverse although M is not prime", """
    n, q, mod = map(int, input().split())
    a = list(map(int, input().split()))
    p = [1]
    for x in a:
        p.append(p[-1] * x % mod)
    for _ in range(q):
        l, r = map(int, input().split())
        print(p[r] * pow(p[l - 1], mod - 2, mod) % mod if mod > 2 else p[r] % mod)
    """)],
    hints=[
        "For a range of 3 numbers the program uses two blocks of length 2. Which number belongs to both blocks?",
        "Numbers 2 3 5, question 1 to 3. The blocks are 2·3 and 3·5. Their product is 90 and not 30.",
        "min(x, x) = x, so an overlap is harmless for a minimum. For a product every position must be used exactly once.",
        "The table of blocks is fine. Choose blocks that stand next to each other instead of overlapping ones.",
        "Write the length r − l + 1 in binary. For every bit that is set, use one block of that length and move the start behind it.",
        "In the loop: if the lowest bit of `length` is set, multiply by `rows[k][at]` and add 2ᵏ to `at`. Then halve the length and increase k.",
    ],
    proof="Row k of the table holds the product of the 2ᵏ numbers from each start position. The length of the range is a sum of different powers of two. The loop uses one block for each of them, and each block starts where the previous one ended. So the blocks cover the range without gap and without overlap, and the product of the blocks is the product of the range. Multiplication modulo M may be regrouped freely, and no division is used, so zeros and a composite M cause no trouble. The flawed version uses the positions in the overlap twice.",
    complexity="O(n log n) time and memory to build, O(log n) per question.",
    failure="Going back to products of beginnings and dividing. That fails as soon as a product has a common factor with M or is zero.",
    transfer_q="Can you answer each question with only *two* multiplications? Think of products that start at the middle of a block and grow to the left and to the right.",
)

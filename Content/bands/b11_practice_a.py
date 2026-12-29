from authoring import exercise


def gen_e01(rng, i):
    big = i >= 11
    n = rng.randint(1, 4) if not big else 6
    m = rng.randint(1, 4) if not big else 9
    caps = [rng.randint(1, 3 if not big else 4) for _ in range(n)]
    pairs = [(a, b) for a in range(1, n + 1) for b in range(1, m + 1) if rng.random() < (0.75 if not big else 0.85)]
    rng.shuffle(pairs)
    offers = {}
    for a, b in pairs:
        offers.setdefault(b, []).append(a)
    needs = [rng.randint(1, max(1, min(len(offers.get(b, [])), 2))) for b in range(1, m + 1)]
    top = [4, 9, 30][i % 3]
    return (f"{n} {m} {len(pairs)}\n{' '.join(map(str, caps))}\n{' '.join(map(str, needs))}\n"
            + "".join(f"{a} {b} {rng.randint(0, top)}\n" for a, b in pairs))


exercise(
    id="B11-E01", slot="guided", title="Interpreters for a conference", family="b11-interpreter-plan", skill="min-cost-flow", level=2610, minutes=60,
    statement="""
    A conference has `m` talks. Talk `j` must be translated by `r_j` *different* interpreters. There are `n` interpreters, and interpreter `i` is willing to do at most `c_i` talks. The talks do not overlap in time.

    You have `f` written offers. An offer says that interpreter `i` would do talk `j` for `p` euros. Without an offer, that interpreter cannot do that talk.

    Every talk must get all of its interpreters. What does the cheapest plan cost? If no plan works, say so.
    """,
    input="First line `n`, `m` and `f`. Second line `c_1 … c_n`. Third line `r_1 … r_m`. Then `f` lines `i j p`. No pair `i j` appears twice.",
    output="The lowest total cost, or `-1` if the talks cannot all be covered.",
    constraints="1 ≤ n, m ≤ 100, 0 ≤ f ≤ 2000, 1 ≤ c_i ≤ 100, 1 ≤ r_j ≤ n, the sum of all r_j is at most 400, 0 ≤ p ≤ 10^6",
    samples=["3 2 5\n1 2 1\n1 2\n1 1 1\n1 2 2\n2 1 7\n2 2 3\n3 2 9\n", "1 2 2\n1\n1 1\n1 1 5\n1 2 5\n"],
    tests=["1 1 0\n1\n1\n", "1 1 1\n1\n1\n1 1 0\n", "2 2 4\n1 1\n1 1\n1 1 1\n1 2 2\n2 1 3\n2 2 9\n", "2 1 2\n5 5\n2\n1 1 1000000\n2 1 1000000\n", "3 3 7\n1 1 1\n1 1 1\n1 1 1\n1 2 2\n2 1 2\n2 3 8\n3 2 9\n3 3 9\n1 3 9\n",
           "2 3 6\n2 1\n1 1 1\n1 1 5\n1 2 1\n1 3 1\n2 1 6\n2 2 3\n2 3 4\n"],
    gen=gen_e01, n=14,
    solution="""
    import sys
    from heapq import heappush, heappop

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m, f = data[0], data[1], data[2]
        caps = data[3:3 + n]
        needs = data[3 + n:3 + n + m]
        s, t = 0, n + m + 1
        out = [[] for _ in range(t + 1)]
        to, room, price = [], [], []

        def link(a, b, r, p):
            out[a].append(len(to))
            to.append(b)
            room.append(r)
            price.append(p)
            out[b].append(len(to))
            to.append(a)
            room.append(0)
            price.append(-p)

        for i, c in enumerate(caps, 1):
            link(s, i, c, 0)
        for j, r in enumerate(needs, 1):
            link(n + j, t, r, 0)
        for k in range(3 + n + m, 3 + n + m + 3 * f, 3):
            link(data[k], n + data[k + 1], 1, data[k + 2])
        height = [0] * (t + 1)
        missing, total = sum(needs), 0
        far = float("inf")
        while missing:
            dist = [far] * (t + 1)
            via = [-1] * (t + 1)
            dist[s] = 0
            heap = [(0, s)]
            while heap:
                d, v = heappop(heap)
                if d > dist[v]:
                    continue
                base = d + height[v]
                for e in out[v]:
                    if room[e]:
                        w = to[e]
                        new = base + price[e] - height[w]
                        if new < dist[w]:
                            dist[w] = new
                            via[w] = e
                            heappush(heap, (new, w))
            if dist[t] == far:
                print(-1)
                return
            for v in range(t + 1):
                if dist[v] < far:
                    height[v] += dist[v]
            push, v = missing, t
            while v != s:
                push = min(push, room[via[v]])
                v = to[via[v] ^ 1]
            v = t
            while v != s:
                room[via[v]] -= push
                room[via[v] ^ 1] += push
                v = to[via[v] ^ 1]
            missing -= push
            total += push * height[t]
        print(total)

    main()
    """,
    oracle="""
    from itertools import combinations
    n, m, f = map(int, input().split())
    caps = tuple(map(int, input().split()))
    needs = list(map(int, input().split()))
    fee = {}
    for _ in range(f):
        i, j, p = map(int, input().split())
        fee[i - 1, j - 1] = p
    best = {caps: 0}
    for j in range(m):
        able = [i for i in range(n) if (i, j) in fee]
        new = {}
        for left, cost in best.items():
            for team in combinations(able, needs[j]):
                if all(left[i] > 0 for i in team):
                    rest = tuple(c - (i in team) for i, c in enumerate(left))
                    price = cost + sum(fee[i, j] for i in team)
                    if price < new.get(rest, 1 << 60):
                        new[rest] = price
        best = new
    print(min(best.values(), default=-1))
    """,
    wrong=[("takes the cheapest usable offer again and again", """
    n, m, f = map(int, input().split())
    caps = [0] + list(map(int, input().split()))
    needs = [0] + list(map(int, input().split()))
    offers = sorted((tuple(map(int, input().split())) for _ in range(f)), key=lambda o: o[2])
    total = 0
    for i, j, p in offers:
        if caps[i] and needs[j]:
            caps[i] -= 1
            needs[j] -= 1
            total += p
    print(-1 if any(needs) else total)
    """), ("fills the talks one after another with the cheapest interpreters", """
    n, m, f = map(int, input().split())
    caps = [0] + list(map(int, input().split()))
    needs = [0] + list(map(int, input().split()))
    fee = {}
    for _ in range(f):
        i, j, p = map(int, input().split())
        fee.setdefault(j, []).append((p, i))
    total, fine = 0, True
    for j in range(1, m + 1):
        for p, i in sorted(fee.get(j, [])):
            if needs[j] and caps[i]:
                needs[j] -= 1
                caps[i] -= 1
                total += p
        fine = fine and needs[j] == 0
    print(total if fine else -1)
    """)],
    hints=[
        "What is one decision here? What limits how many decisions one interpreter, one talk and one offer can take part in?",
        "Two interpreters with one talk each. Fees: 1 and 2 for the first, 3 and 9 for the second. The cheapest offer costs 1. Is it part of the best plan?",
        "Let one unit of flow stand for one interpreter in one talk. It passes the interpreter, the offer and the talk. Each of the three has a capacity.",
        "Edges: source → interpreter i (capacity c_i, price 0), interpreter → talk (capacity 1, price p), talk j → sink (capacity r_j, price 0). You need a flow of size Σ r_j with the lowest price.",
        "Repeat: shortest path by price in the residual network (Dijkstra with corrected prices), push as much as possible, update the heights. If the sink becomes unreachable before all units are sent, print −1.",
        "Capacity 1 on each offer guarantees *different* interpreters for one talk. The corrected price is `price[e] + height[v] - height[w]`.",
    ],
    proof="Plans and whole-numbered flows of size Σ r_j correspond to each other. An offer is used if its edge carries one unit, the edges at the source keep each interpreter within c_i, and the edges at the sink can carry Σ r_j in total only if each talk receives exactly r_j units. They come from different interpreters, because each offer has capacity 1. The prices agree. The algorithm keeps the flow cheapest for its size: at the start there is no negative cycle, since fees are not negative. Pushing along a shortest path keeps all corrected prices of residual edges at 0 or above, so no negative cycle arises, and a flow without a negative residual cycle is cheapest for its size. If the sink is not reachable in the residual network, the flow is a maximum flow, so no plan can cover all talks.",
    complexity="At most R = Σ r_j ≤ 400 rounds of Dijkstra on a network with n + m + 2 nodes and n + m + f edges. That is O(R (n + m + f) log(n + m)).",
    failure="Fixing the cheapest offer first. It can block the only affordable interpreter of another talk.",
    transfer_q="An interpreter now asks for 20 euros more for every further talk: the second one costs 20 extra, the third 40 extra, and so on. How can the network express this? What if the price per talk *fell* instead?",
)


def gen_e02(rng, i):
    big = i >= 11
    n = 500 if big else rng.randint(1, 10)
    q = 150 if big else rng.randint(1, 6)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    top = 10 ** 9 if big else 6
    rows = []
    for v in range(1, n):
        low = 0 if i % 3 == 0 else max(0, v - 2)
        a, b = label[rng.randint(low, v - 1)], label[v]
        if rng.random() < 0.5:
            a, b = b, a
        rows.append(f"{a} {b} {rng.randint(1, top)}\n")
    rng.shuffle(rows)
    for _ in range(q):
        k = rng.randint(1, min(n, 12 if big else n))
        rows.append(f"{k} {' '.join(map(str, rng.sample(range(1, n + 1), k)))}\n")
    return f"{n} {q}\n" + "".join(rows)


exercise(
    id="B11-E02", slot="guided", title="Everybody visits everybody", family="b11-pairwise-visits", skill="virtual-trees", level=2620, minutes=60,
    statement="""
    `n` villages are connected by n − 1 roads with given lengths, and between any two villages there is exactly one way.

    Every evening a different group of families, each from a different village, decides to visit each other. During the following weeks each two families of the group meet once, and for that one of them drives to the other. Only the one-way distance counts.

    For each of `q` groups, compute the total distance over all pairs of families.
    """,
    input="First line `n` and `q`. Then n − 1 lines `a b len`. Then `q` lines, each with the size `k` of the group followed by `k` different villages.",
    output="One number per group, modulo 998,244,353.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ len ≤ 10^9, k ≥ 1. The sizes of all groups together are at most 2·10^5.",
    samples=["7 3\n1 2 3\n1 3 1\n2 4 2\n2 5 5\n5 6 1\n3 7 4\n3 4 6 7\n2 2 5\n1 3\n"],
    tests=["1 1\n1 1\n", "2 2\n2 1 1000000000\n2 1 2\n1 2\n", "4 2\n1 2 1\n2 3 1\n3 4 1\n4 1 2 3 4\n3 4 2 1\n", "5 2\n3 1 2\n3 2 2\n3 4 2\n3 5 2\n4 1 2 4 5\n5 5 4 3 2 1\n",
           "6 2\n6 5 1000000000\n5 4 1000000000\n4 3 1000000000\n3 2 1000000000\n2 1 1000000000\n6 1 2 3 4 5 6\n2 1 6\n"],
    gen=gen_e02, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        near = [[] for _ in range(n + 1)]
        p = 2
        for _ in range(n - 1):
            a, b, length = data[p], data[p + 1], data[p + 2]
            near[a].append((b, length))
            near[b].append((a, length))
            p += 3
        # from here on a node is known by its position in the walk
        place = [-1] * (n + 1)
        above, far = [], []
        stack = [(1, 0, 0)]
        while stack:
            v, up, d = stack.pop()
            here = len(above)
            place[v] = here
            above.append(up)
            far.append(d)
            for w, length in near[v]:
                if place[w] < 0:
                    stack.append((w, here, d + length))
        table = [above]
        width = 1
        while 2 * width <= n:
            last = table[-1]
            table.append([min(last[i], last[i + width]) for i in range(n - 2 * width + 1)])
            width *= 2

        def meet(a, b):
            if a == b:
                return a
            level = (b - a).bit_length() - 1
            row = table[level]
            return min(row[a + 1], row[b - (1 << level) + 1])

        out = []
        for _ in range(q):
            k = data[p]
            marked = sorted(place[v] for v in data[p + 1:p + 1 + k])
            p += 1 + k
            nodes = sorted(set(marked) | {meet(a, b) for a, b in zip(marked, marked[1:])})
            count = dict.fromkeys(nodes, 0)
            for v in marked:
                count[v] = 1
            total = 0
            for i in range(len(nodes) - 1, 0, -1):
                v = nodes[i]
                up = meet(nodes[i - 1], v)
                c = count[v]
                total += (far[v] - far[up]) * c * (k - c)
                count[up] += c
            out.append(total % 998244353)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = {v: [] for v in range(1, n + 1)}
    p = 2
    for _ in range(n - 1):
        a, b, length = data[p:p + 3]
        near[a].append((b, length))
        near[b].append((a, length))
        p += 3
    known = {}
    def distances(s):
        if s not in known:
            dist = {s: 0}
            todo = [s]
            while todo:
                v = todo.pop()
                for w, length in near[v]:
                    if w not in dist:
                        dist[w] = dist[v] + length
                        todo.append(w)
            known[s] = dist
        return known[s]
    for _ in range(q):
        k = data[p]
        group = data[p + 1:p + 1 + k]
        p += 1 + k
        print(sum(distances(a)[b] for i, a in enumerate(group) for b in group[:i]) % 998244353)
    """,
    wrong=[("adds the lengths of the smallest network, not of the visits", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = {v: [] for v in range(1, n + 1)}
    p = 2
    for _ in range(n - 1):
        a, b, length = data[p:p + 3]
        near[a].append((b, length))
        near[b].append((a, length))
        p += 3
    up, order = {1: (0, 0)}, [1]
    for v in order:
        for w, length in near[v]:
            if w not in up:
                up[w] = (v, length)
                order.append(w)
    for _ in range(q):
        k = data[p]
        count = dict.fromkeys(order, 0)
        for v in data[p + 1:p + 1 + k]:
            count[v] = 1
        p += 1 + k
        total = 0
        for v in reversed(order[1:]):
            if 0 < count[v] < k:
                total += up[v][1]
            count[up[v][0]] += count[v]
        print(total % 998244353)
    """), ("counts each pair twice", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = {v: [] for v in range(1, n + 1)}
    p = 2
    for _ in range(n - 1):
        a, b, length = data[p:p + 3]
        near[a].append((b, length))
        near[b].append((a, length))
        p += 3
    up, order = {1: (0, 0)}, [1]
    for v in order:
        for w, length in near[v]:
            if w not in up:
                up[w] = (v, length)
                order.append(w)
    for _ in range(q):
        k = data[p]
        count = dict.fromkeys(order, 0)
        for v in data[p + 1:p + 1 + k]:
            count[v] = 1
        p += 1 + k
        total = 0
        for v in reversed(order[1:]):
            total += 2 * up[v][1] * count[v] * (k - count[v])
            count[up[v][0]] += count[v]
        print(total % 998244353)
    """)],
    hints=[
        "Do not think in pairs, think in roads. How often is one particular road used if c families live on one side of it and k − c on the other?",
        "In the sample, the group 4, 6, 7 uses road 1–2 twice: for 4–7 and 6–7. With c = 2 below it, c · (k − c) = 2 · 1. Check the other roads.",
        "For one group the total is Σ length · c · (k − c) over all roads. Roads with the same c in a row can be treated together. c changes only at villages of the group and where their ways meet.",
        "Build the small tree of the group: sort by entry time, add the meeting points of neighbours, remove duplicates, sort again. At most 2k − 1 nodes.",
        "Go through the small tree's nodes from the last to the second. Parent = meeting point with the node before it. Add (distance difference) · c · (k − c), then add c to the parent.",
        "`total += (far[v] - far[up]) * c * (k - c)` and `count[up] += c`, with `far` the distance from the root. Start with count 1 for members of the group and 0 for the other nodes.",
    ],
    proof="A road separates the villages into two sides. The way between two families uses it exactly if they live on different sides, so it is used c(k − c) times. Summing over all roads gives the total. On the way between a node of the small tree and its parent there is no other family and no branch that leads to one. Otherwise that branching point would be a meeting point of two members and so a node of the small tree. So all roads on this way have the same c, the number of families in the subtree of v. Roads outside all these ways have c = 0 or c = k and add nothing. The list is closed under meeting points, because those of neighbours in entry order include all, and the meeting point of a node with its predecessor is its parent. Going backwards through the list, every child is treated before its parent, so counts are complete when they are used.",
    complexity="O(n log n) for the table of minima, then O(k log k) per group with meeting points in O(1). Together O((n + K) log n) for K = Σk. The total can exceed 64 bits before the remainder is taken: 2·10^14 · 10^10.",
    failure="Walking through the whole tree for each group. With 10^5 groups of two families this costs 2·10^10 steps.",
    transfer_q="Each family now brings a different number of people, and the distance counts for every person who drives, where the smaller family drives. Does Σ over roads still work? What if the larger number simply multiplies?",
)


def gen_e03(rng, i):
    if i >= 11:
        n = [900, 1500][i - 11]
        k = [1200, 60][i - 11]
        rows = []
        for _ in range(k):
            l = 0 if rng.random() < 0.8 else rng.randint(0, 2)
            rows.append(f"{l} {l + rng.choice([0, 1, 2, 5, 40, 10 ** 9 - 5])}\n")
        return f"{k} {n}\n" + "".join(rows)
    k = rng.randint(1, 5)
    n = rng.randint(0, 14)
    rows = []
    for _ in range(k):
        l = rng.choice([0, 0, 1, 2]) if i % 3 else rng.randint(0, 1)
        rows.append(f"{l} {l + rng.randint(0, 5)}\n")
    return f"{k} {n}\n" + "".join(rows)


exercise(
    id="B11-E03", slot="guided", title="Bags from two hundred thousand crates", family="b11-bags-with-limits", skill="generating-functions", level=2640, minutes=55,
    statement="""
    A market hall has `k` crates, each with a different kind of fruit. A customer packs a bag with *exactly* `n` pieces. From crate `i` the bag must contain at least `l_i` and at most `u_i` pieces.

    Pieces from the same crate cannot be told apart. So two bags are different only if they differ in the number of pieces of some kind.

    How many different bags are possible? Print the number modulo 1,000,000,007.
    """,
    input="First line `k` and `n`. Then `k` lines `l_i u_i`.",
    output="The number of bags modulo 1,000,000,007.",
    constraints="1 ≤ k ≤ 2·10^5, 0 ≤ n ≤ 5000, 0 ≤ l_i ≤ u_i ≤ 10^9",
    samples=["3 3\n0 2\n0 1\n0 1000\n", "2 5\n1 3\n2 2\n"],
    tests=["1 0\n0 0\n", "1 4\n0 3\n", "1 4\n4 4\n", "2 3\n2 5\n2 5\n", "4 6\n0 1\n0 1\n0 1\n0 1\n", "5 7\n0 0\n0 9\n0 0\n1 9\n0 2\n", "3 5000\n0 1000000000\n0 1000000000\n0 1000000000\n"],
    gen=gen_e03, n=13,
    solution="""
    import sys
    from operator import mul

    MOD = 10 ** 9 + 7

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        k, n = data[0], data[1]
        n -= sum(data[2:2 + 2 * k:2])
        if n < 0:
            print(0)
            return
        kinds = [0] * (n + 1)
        for i in range(2, 2 + 2 * k, 2):
            width = data[i + 1] - data[i] + 1
            if width <= n:
                kinds[width] += 1
        s = [k] * (n + 1)
        for width in range(1, n + 1):
            if kinds[width]:
                weight = kinds[width] * width
                for multiple in range(width, n + 1, width):
                    s[multiple] -= weight
        inverse = [0, 1] + [0] * n
        for j in range(2, n + 1):
            inverse[j] = (MOD - MOD // j) * inverse[MOD % j] % MOD
        # s is stored backwards, so that s[1..j] meets ways[j-1..0]
        back = s[:0:-1]
        ways = [1]
        for j in range(1, n + 1):
            ways.append(sum(map(mul, back[n - j:], ways)) * inverse[j] % MOD)
        print(ways[n])

    main()
    """,
    oracle="""
    MOD = 10 ** 9 + 7
    k, n = map(int, input().split())
    ways = [1] + [0] * n
    for _ in range(k):
        l, u = map(int, input().split())
        if n <= 40:
            ways = [sum(ways[t - x] for x in range(l, min(u, t) + 1)) for t in range(n + 1)]
        else:
            sums = [0]
            for w in ways:
                sums.append((sums[-1] + w) % MOD)
            ways = [(sums[max(0, t - l + 1)] - sums[max(0, t - u)]) % MOD for t in range(n + 1)]
    print(ways[n] % MOD)
    """,
    wrong=[("allows one piece too few from each crate", """
    MOD = 10 ** 9 + 7
    k, n = map(int, input().split())
    ways = [1] + [0] * n
    for _ in range(k):
        l, u = map(int, input().split())
        sums = [0]
        for w in ways:
            sums.append((sums[-1] + w) % MOD)
        ways = [(sums[max(0, t - l + 1)] - sums[max(0, t - max(l, u - 1))]) % MOD for t in range(n + 1)]
    print(ways[n] % MOD)
    """), ("forgets the lower limits", """
    MOD = 10 ** 9 + 7
    k, n = map(int, input().split())
    ways = [1] + [0] * n
    for _ in range(k):
        l, u = map(int, input().split())
        sums = [0]
        for w in ways:
            sums.append((sums[-1] + w) % MOD)
        ways = [(sums[t + 1] - sums[max(0, t - u)]) % MOD for t in range(n + 1)]
    print(ways[n] % MOD)
    """), ("ignores the upper limits", """
    from math import comb
    k, n = map(int, input().split())
    for _ in range(k):
        n -= int(input().split()[0])
    print(comb(n + k - 1, k - 1) % (10 ** 9 + 7) if n >= 0 else 0)
    """)],
    hints=[
        "Get rid of the lower limits first. What changes if you put l_i pieces of each kind into the bag at the very beginning?",
        "Now the limits are 0 … w_i − 1 with w_i = u_i − l_i + 1. For one crate with at most 2 pieces the series is 1 + x + x². Write it as a fraction.",
        "The whole product is Π(1 − x^(w_i)) / (1 − x)^k. A DP crate by crate costs k · n = 10^9 steps. Look for a way in which k and n are only added.",
        "Take the logarithm and differentiate. The product becomes a sum: s(j) = k − Σ w_i over all crates whose w_i divides j. Crates with the same width can be counted together.",
        "Compute s by going through the multiples of each width. Then ways(0) = 1 and j · ways(j) = Σ over t from 1 to j of s(t) · ways(j − t). Answer: ways(n) after the lower limits have been removed.",
        "Widths above n can be skipped. The division by j needs the modular inverse, which exists because j ≤ 5000 is smaller than the prime.",
    ],
    proof="Taking l_i pieces of each kind in advance is a bijection between legal bags of n pieces and bags of n' = n − Σ l_i pieces with limits 0 … u_i − l_i. If n' < 0 there is none. The number of the latter is the coefficient of x^(n') in A = Π (1 + x + … + x^(w_i − 1)) = Π (1 − x^(w_i)) / (1 − x)^k. For a product, x·A'/A is the sum of x·F'/F over its factors. For F = 1/(1 − x) this is x + x² + …, for F = 1 − x^w it is −w(x^w + x^(2w) + …). So the coefficient of x^j in the sum is s(j) as defined. Comparing coefficients of x^j in x·A' = S·A gives j · ways(j) = Σ s(t) · ways(j − t). Since j is invertible modulo the prime for 1 ≤ j ≤ 5000, all values follow from ways(0) = 1.",
    complexity="O(k + n log n + n²) time and O(n) memory (without the input). For n = 5000 the last part has 12.5 million products. The crate-by-crate DP needs O(k · n), about 10^9 steps.",
    failure="Writing (1 − x^u)/(1 − x) for \"at most u\". The first exponent that is missing is u + 1.",
    transfer_q="The hall now asks for all totals from 0 to 5000 and changes one crate at a time. How do you replace a single factor in O(n) without computing everything again?",
)


def gen_e04(rng, i):
    if i < 9:
        n = rng.randint(1, 8)
        top = [4, 9, 20][i % 3]
        a = [rng.randint(0, top) for _ in range(n)]
        d = [rng.randint(0, [1, 3, 6][i % 3]) for _ in range(n - 1)]
    elif i < 12:
        n, top = 250, 60
        a = [rng.randint(0, top) for _ in range(n)]
        d = [rng.randint(0, 5) for _ in range(n - 1)]
    else:
        n = 7
        a = [rng.randint(0, 10 ** 9) for _ in range(n)]
        d = [rng.randint(0, 2 * 10 ** 8) for _ in range(n - 1)]
    return f"{n}\n{' '.join(map(str, a))}\n{' '.join(map(str, d))}\n"


exercise(
    id="B11-E04", slot="guided", title="A path for wheelchairs", family="b11-bounded-steps-path", skill="slope-trick", level=2650, minutes=60,
    statement="""
    A garden path consists of `n` stone slabs in a row. Slab `i` lies at height `a_i` millimetres. For wheelchairs, the step between slab `i` and slab `i + 1` may be at most `d_i` millimetres, up or down. The limits differ, because some slabs have a ramp at their edge.

    A worker can raise or lower any slab. Changing a slab by one millimetre takes one minute. New heights are whole numbers and may also be negative.

    What is the shortest time in which the whole path can be made passable?
    """,
    input="First line `n`. Second line `a_1 … a_n`. Third line `d_1 … d_(n−1)` (empty if n = 1).",
    output="The smallest number of minutes.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ a_i ≤ 10^9, 0 ≤ d_i ≤ 10^9",
    samples=["4\n0 10 9 7\n2 3 1\n"],
    tests=["1\n5\n\n", "2\n0 1000000000\n0\n", "3\n5 5 5\n0 0\n", "3\n9 0 9\n1 1\n", "5\n1 2 3 4 5\n1 1 1 1\n", "5\n0 0 9 9 0\n4 0 4 1\n", "6\n3 8 1 8 3 0\n0 0 0 0 0\n"],
    gen=gen_e04, n=14,
    solution="""
    import sys
    from heapq import heappush, heappop, heappushpop

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        a = data[1:1 + n]
        d = data[1 + n:2 * n]
        left, right = [-a[0]], [a[0]]
        shift = 0
        cost = 0
        for x, step in zip(a[1:], d):
            shift += step
            # a corner in `left` is really at value - shift, one in `right` at value + shift
            low = -left[0] - shift
            high = right[0] + shift
            if x < low:
                cost += low - x
                heappush(left, -(x + shift))
                moved = -heappushpop(left, -(x + shift)) - shift
                heappush(right, moved - shift)
            elif x > high:
                cost += x - high
                heappush(right, x - shift)
                moved = heappushpop(right, x - shift) + shift
                heappush(left, -(moved + shift))
            else:
                heappush(left, -(x + shift))
                heappush(right, x - shift)
        print(cost)

    main()
    """,
    oracle="""
    n = int(input())
    a = list(map(int, input().split()))
    d = list(map(int, input().split())) if n > 1 else []
    if max(a) <= 200:
        values = range(max(a) + 1)
        best = [abs(v - a[0]) for v in values]
        for i in range(1, n):
            best = [abs(v - a[i]) + min(best[max(0, v - d[i - 1]):v + d[i - 1] + 1]) for v in values]
        print(min(best))
    else:
        # in some best solution every slab is linked by full steps to a slab that is not changed
        def places(i):
            found = {a[i]}
            for direction in (1, -1):
                now, j = {a[i]}, i
                reach = {0}
                while 0 <= j + direction < n:
                    limit = d[min(j, j + direction)]
                    reach = {r + s for r in reach for s in (-limit, limit)}
                    j += direction
                    found |= {a[j] + r for r in reach}
            return found
        best = {v: abs(v - a[0]) for v in places(0)}
        for i in range(1, n):
            best = {v: abs(v - a[i]) + min(c for u, c in best.items() if abs(u - v) <= d[i - 1])
                    for v in places(i) if any(abs(u - v) <= d[i - 1] for u in best)}
        print(min(best.values()))
    """,
    wrong=[("goes from left to right and changes each slab as little as possible", """
    n = int(input())
    a = list(map(int, input().split()))
    d = list(map(int, input().split())) if n > 1 else []
    cost, height = 0, a[0]
    for x, step in zip(a[1:], d):
        height = min(max(x, height - step), height + step)
        cost += abs(x - height)
    print(cost)
    """), ("moves only the left corners", """
    from heapq import heappush, heappushpop
    n = int(input())
    a = list(map(int, input().split()))
    d = list(map(int, input().split())) if n > 1 else []
    left, right, shift, cost = [-a[0]], [a[0]], 0, 0
    for x, step in zip(a[1:], d):
        shift += step
        low, high = -left[0] - shift, right[0]
        if x < low:
            cost += low - x
            heappush(left, -(x + shift))
            heappush(right, -heappushpop(left, -(x + shift)) - shift)
        elif x > high:
            cost += x - high
            heappush(right, x)
            heappush(left, -(heappushpop(right, x) + shift))
        else:
            heappush(left, -(x + shift))
            heappush(right, x)
    print(cost)
    """), ("treats the path as one level surface", """
    n = int(input())
    a = sorted(map(int, input().split()))
    print(sum(abs(x - a[n // 2]) for x in a))
    """)],
    hints=[
        "Let f(x) be the lowest cost for the first i slabs if slab i ends at height x. What does f look like for i = 1?",
        "Slab 1 lies at 0, and the step limit is 2. Then slab 2 can have any height from −2 to 2 without extra cost. What happened to the V shape when we moved on to the next slab?",
        "Allowing a step of d replaces f(x) by the smallest f in the range x − d … x + d. For a convex f the falling part moves left by d, the rising part moves right by d, and a flat piece opens between them.",
        "Keep two heaps: corners of the falling part (largest on top) and corners of the rising part (smallest on top). Keep one number that is subtracted from all left corners and added to all right ones.",
        "For slab x: increase the shift. If x lies between the two top corners, put x into both heaps. If x is below the left top, add the distance to the cost, put x into the left heap twice and move the left top to the right heap. Mirror this for x above the right top.",
        "Store `x + shift` in the left heap and `x - shift` in the right one. When a corner changes sides, first compute its real place, then store it with the other sign.",
    ],
    proof="Let f be the cost function for the first slabs, by the height of the last one. By induction it is convex and piecewise linear with slopes changing by 1 at each stored corner: it falls left of the largest left corner, rises right of the smallest right corner, and is constant in between. Moving to the next slab takes the minimum over [x − d, x + d]. Left of the flat part f falls, so the best choice there is x + d, which shifts this part to the left by d. The right part shifts to the right in the same way. Adding |x − a| changes the slope at a by 2. If a lies within the flat part, one new corner belongs to each side and the minimum stays. If a lies left of the flat part, both new corners are on the left, the slope between the two largest left corners becomes 0, and the largest one now starts the rising part. The new minimum is taken at the old left end and is larger by its distance to a. The third case is the mirror image. So the sum of these distances is the minimum of the last function. All corners are whole numbers, so whole heights are enough.",
    complexity="O(n log n) time and O(n) memory. Shifts reach 2·10^14, costs too, so use 64-bit integers.",
    failure="Deciding slab by slab. In the sample, going from left to right costs 13 minutes. It is better to raise slab 1 by 8, although it is the first one: then slab 2 can stay, and the total is 9.",
    transfer_q="Now a step up may be at most u_i and a step down at most v_i, with different values. Which of the two shifts belongs to which limit?",
)

from authoring import exercise


def gen_e01(rng, i):
    n = rng.randint(2, 9)
    near = [1, n, 3][i % 3]          # path, bushy, mixed
    names = rng.sample(range(1, n + 1), n)
    rows = [f"{names[v]} {names[rng.randint(max(0, v - near), v - 1)]} {rng.randint(1, 9)}\n" for v in range(1, n)]
    rng.shuffle(rows)
    k = rng.randint(1, max(1, n // 2))
    marked = rng.sample(range(1, n + 1), k)
    return f"{n} {k}\n{' '.join(map(str, marked))}\n" + "".join(rows)


exercise(
    id="B08-E01", slot="guided", title="The longest delivery", family="b08-farthest-marked-node", skill="rerooting", level=2000, minutes=35,
    statement="""
    A valley has `n` farms joined by `n − 1` roads, so there is exactly one route between any two farms. Each road has a length. `k` of the farms are customers.

    A dairy will be built next to one farm. For every possible farm, print the length of the longest single delivery: the distance to the customer that is farthest away. A customer may be served at its own farm, at distance 0.
    """,
    input="First line `n k`. Second line `k` different farm numbers, the customers. Then `n − 1` lines `a b w`: a road of length w between a and b.",
    output="`n` numbers on one line: the longest delivery for a dairy at farm 1, 2, …, n.",
    constraints="1 ≤ k ≤ n ≤ 200,000, 1 ≤ w ≤ 10^9",
    samples=["5 2\n3 5\n1 2 4\n2 3 1\n2 4 7\n4 5 2\n", "3 1\n2\n1 2 5\n2 3 6\n"],
    tests=["1 1\n1\n", "2 1\n1\n1 2 1000000000\n", "4 4\n1 2 3 4\n1 2 1\n2 3 1\n3 4 1\n", "6 2\n1 2\n1 2 3\n2 3 3\n3 4 3\n4 5 3\n5 6 3\n",
           "5 3\n2 3 4\n1 2 5\n1 3 5\n1 4 5\n1 5 5\n",
           "300 2\n1 300\n" + "".join(f"{v} {v + 1} {v % 7 + 1}\n" for v in range(1, 300))],
    gen=gen_e01, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        NONE = -1 << 62
        down = [NONE] * (n + 1)
        for v in data[2:2 + k]:
            down[v] = 0
        own = down[:]
        adj = [[] for _ in range(n + 1)]
        for i in range(2 + k, 2 + k + 3 * (n - 1), 3):
            a, b, w = data[i], data[i + 1], data[i + 2]
            adj[a].append((b, w))
            adj[b].append((a, w))
        parent = [0] * (n + 1)
        order = [1]
        for v in order:
            for u, w in adj[v]:
                if u != parent[v]:
                    parent[u] = v
                    order.append(u)
        for v in reversed(order):
            for u, w in adj[v]:
                if u != parent[v]:
                    down[v] = max(down[v], down[u] + w)
        up = [NONE] * (n + 1)
        for v in order:
            first, second = max(up[v], own[v]), min(up[v], own[v])
            for u, w in adj[v]:
                if u != parent[v]:
                    reach = down[u] + w
                    if reach > first:
                        first, second = reach, first
                    elif reach > second:
                        second = reach
            for u, w in adj[v]:
                if u != parent[v]:
                    up[u] = w + (second if down[u] + w == first else first)
        print(*(max(a, b) for a, b in zip(down[1:], up[1:])))

    main()
    """,
    oracle="""
    n, k = map(int, input().split())
    customers = list(map(int, input().split()))
    INF = 10 ** 18
    d = [[INF] * (n + 1) for _ in range(n + 1)]
    for v in range(1, n + 1):
        d[v][v] = 0
    near = {v: [] for v in range(1, n + 1)}
    for _ in range(n - 1):
        a, b, w = map(int, input().split())
        near[a].append((b, w))
        near[b].append((a, w))
    for c in customers:
        stack = [c]
        while stack:
            v = stack.pop()
            for u, w in near[v]:
                if d[c][u] == INF:
                    d[c][u] = d[c][v] + w
                    stack.append(u)
    print(*(max(d[c][v] for c in customers) for v in range(1, n + 1)))
    """,
    wrong=[("lets the walk go up and come straight back down the same road", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[0], data[1]
    NONE = -1 << 62
    down = [NONE] * (n + 1)
    for v in data[2:2 + k]:
        down[v] = 0
    adj = [[] for _ in range(n + 1)]
    for i in range(2 + k, 2 + k + 3 * (n - 1), 3):
        a, b, w = data[i:i + 3]
        adj[a].append((b, w))
        adj[b].append((a, w))
    parent, order = [0] * (n + 1), [1]
    for v in order:
        for u, w in adj[v]:
            if u != parent[v]:
                parent[u] = v
                order.append(u)
    for v in reversed(order):
        for u, w in adj[v]:
            if u != parent[v]:
                down[v] = max(down[v], down[u] + w)
    up = [NONE] * (n + 1)
    for v in order:
        for u, w in adj[v]:
            if u != parent[v]:
                up[u] = w + max(up[v], down[v])
    print(*(max(a, b) for a, b in zip(down[1:], up[1:])))
    """), ("treats every farm as a customer", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[0], data[1]
    adj = [[] for _ in range(n + 1)]
    for i in range(2 + k, 2 + k + 3 * (n - 1), 3):
        a, b, w = data[i:i + 3]
        adj[a].append((b, w))
        adj[b].append((a, w))
    def walk(s):
        d = {s: 0}
        stack = [s]
        while stack:
            v = stack.pop()
            for u, w in adj[v]:
                if u not in d:
                    d[u] = d[v] + w
                    stack.append(u)
        return d
    a = max(walk(1).items(), key=lambda t: t[1])[0]
    da = walk(a)
    b = max(da.items(), key=lambda t: t[1])[0]
    db = walk(b)
    print(*(max(da[v], db[v]) for v in range(1, n + 1)))
    """)],
    hints=[
        "You need n answers, one per farm. Only customers count as destinations. What is the answer for a farm that is the only customer?",
        "Take the first sample. For farm 4 the farthest customer is 3 at distance 8, although customer 5 is a direct neighbour. The best direction depends on where you stand.",
        "Root the tree at farm 1. From v, the farthest customer is v itself, below a child, or reached through the parent. Compute `down` first, then `up`.",
        "Use a list of the nodes with parents first. Read it backwards for `down`, forwards for `up`. A branch without customers has the value minus infinity.",
        "At v collect the values own, up and each child's down + w. Keep the best and the second best. Child u receives w + the best, unless u itself supplied the best; then it receives w + the second best.",
        "`own[v]` is 0 for a customer and minus infinity otherwise. Start with `first, second = max(up[v], own[v]), min(up[v], own[v])` before looking at the children.",
    ],
    proof="""
    Every route from v to a customer is empty (v is a customer), begins with a child, or begins with the parent p. `down[v]` is the maximum of the first two kinds, by induction from the leaves. A route from u to its parent v continues to v itself, to v's parent, or to a sibling of u, never back into u. `up[u]` takes the maximum of exactly those values, because excluding u from a maximum leaves the best if u did not supply it and the second best if it did. With equal best values the second best is the same number, so ties are harmless. Processing parents first makes `up[v]` final before the children read it.
    """,
    complexity="O(n) time and memory: every road is examined a constant number of times. Distances reach 2·10¹⁴, so 64-bit integers are enough.",
    failure="Passing v's overall best to every child. If the farthest customer lies below child u, the route for u would go up to v and return along the same road.",
    transfer_q="Now each farm needs the *second* farthest customer. How many values must each node keep so that one child can still be excluded?",
)


def gen_e02(rng, i):
    n, q = rng.randint(1, 8), rng.randint(4, 12)
    out = [f"{n} {q}\n", " ".join(str(rng.randint(-5, 9)) for _ in range(n)) + "\n"]
    for t in range(q):
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        kind = "Q" if t == q - 1 else rng.choice("SAAQQ" if i % 2 else "SSAQ")
        out.append(f"Q {l} {r}\n" if kind == "Q" else f"{kind} {l} {r} {rng.randint(-4, 6)}\n")
    return "".join(out)


exercise(
    id="B08-E02", slot="guided", title="New prices, then a surcharge", family="b08-set-add-sum", skill="lazy-propagation", level=2020, minutes=40,
    statement="""
    A shop has `n` articles in a row, each with a price in cents. The office sends `q` commands in order:

    - `S l r x`: set the price of every article from l to r to exactly x.
    - `A l r x`: add x to the price of every article from l to r. x may be negative.
    - `Q l r`: report the sum of the prices from l to r.

    Prices may become negative; the office treats them as vouchers.
    """,
    input="First line `n q`. Second line the `n` starting prices. Then `q` commands, one per line. At least one is a `Q`.",
    output="One line per `Q`: the sum.",
    constraints="1 ≤ n, q ≤ 100,000, 1 ≤ l ≤ r ≤ n, −10^6 ≤ starting price, x ≤ 10^6",
    samples=["5 6\n3 1 4 1 5\nS 2 4 10\nA 1 3 2\nQ 1 5\nS 1 5 0\nA 5 5 7\nQ 3 5\n"],
    tests=["1 3\n7\nA 1 1 3\nS 1 1 0\nQ 1 1\n", "4 4\n1 1 1 1\nA 1 4 5\nS 1 4 2\nA 1 2 1\nQ 1 3\n",
           "4 5\n1 2 3 4\nS 1 4 3\nA 1 4 -3\nQ 2 2\nA 3 4 1000000\nQ 1 4\n", "2 1\n-1000000 1000000\nQ 1 2\n",
           "8 7\n0 0 0 0 0 0 0 0\nS 1 8 5\nA 3 6 1\nS 5 8 0\nA 1 8 2\nQ 4 5\nQ 1 8\nQ 6 7\n"],
    gen=gen_e02, n=12,
    solution="""
    import sys

    def main():
        data = sys.stdin.read().split()
        n, q = int(data[0]), int(data[1])
        price = list(map(int, data[2:2 + n]))
        total = [0] * (4 * n)
        fixed = [None] * (4 * n)
        extra = [0] * (4 * n)

        def build(node, lo, hi):
            if lo == hi:
                total[node] = price[lo]
                return
            mid = (lo + hi) // 2
            build(2 * node, lo, mid)
            build(2 * node + 1, mid + 1, hi)
            total[node] = total[2 * node] + total[2 * node + 1]

        def apply(node, size, new, add):
            # The newest change: first an optional set, then an addition.
            if new is not None:
                total[node], fixed[node], extra[node] = new * size, new, 0
            total[node] += add * size
            extra[node] += add

        def push(node, lo, mid, hi):
            if fixed[node] is not None or extra[node]:
                apply(2 * node, mid - lo + 1, fixed[node], extra[node])
                apply(2 * node + 1, hi - mid, fixed[node], extra[node])
                fixed[node], extra[node] = None, 0

        def change(node, lo, hi, l, r, new, add):
            if l <= lo and hi <= r:
                apply(node, hi - lo + 1, new, add)
                return
            mid = (lo + hi) // 2
            push(node, lo, mid, hi)
            if l <= mid:
                change(2 * node, lo, mid, l, r, new, add)
            if r > mid:
                change(2 * node + 1, mid + 1, hi, l, r, new, add)
            total[node] = total[2 * node] + total[2 * node + 1]

        def ask(node, lo, hi, l, r):
            if l <= lo and hi <= r:
                return total[node]
            mid = (lo + hi) // 2
            push(node, lo, mid, hi)
            answer = 0
            if l <= mid:
                answer += ask(2 * node, lo, mid, l, r)
            if r > mid:
                answer += ask(2 * node + 1, mid + 1, hi, l, r)
            return answer

        build(1, 0, n - 1)
        at, out = 2 + n, []
        for _ in range(q):
            kind, l, r = data[at], int(data[at + 1]) - 1, int(data[at + 2]) - 1
            at += 3
            if kind == "Q":
                out.append(ask(1, 0, n - 1, l, r))
                continue
            x = int(data[at])
            at += 1
            if kind == "S":
                change(1, 0, n - 1, l, r, x, 0)
            else:
                change(1, 0, n - 1, l, r, None, x)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        op = input().split()
        l, r = int(op[1]) - 1, int(op[2])
        if op[0] == "Q":
            print(sum(a[l:r]))
        elif op[0] == "S":
            a[l:r] = [int(op[3])] * (r - l)
        else:
            a[l:r] = [v + int(op[3]) for v in a[l:r]]
    """,
    wrong=[("a set does not cancel the waiting additions", """
    import sys
    data = sys.stdin.read().split()
    n, q = int(data[0]), int(data[1])
    size = 1
    while size < n:
        size *= 2
    total = [0] * (2 * size)
    total[size:size + n] = map(int, data[2:2 + n])
    for v in range(size - 1, 0, -1):
        total[v] = total[2 * v] + total[2 * v + 1]
    fixed, extra = [None] * (2 * size), [0] * (2 * size)
    def apply(v, k, new, add):
        if new is not None:
            total[v] = new * k
            fixed[v] = new
        total[v] += add * k
        extra[v] += add
    def go(v, lo, k, l, r, new, add, ask):
        if r <= lo or lo + k <= l:
            return 0
        if l <= lo and lo + k <= r:
            if not ask:
                apply(v, k, new, add)
            return total[v]
        h = k // 2
        for c in (2 * v, 2 * v + 1):
            apply(c, h, fixed[v], extra[v])
        fixed[v], extra[v] = None, 0
        s = go(2 * v, lo, h, l, r, new, add, ask) + go(2 * v + 1, lo + h, h, l, r, new, add, ask)
        total[v] = total[2 * v] + total[2 * v + 1]
        return s
    at = 2 + n
    for _ in range(q):
        kind, l, r = data[at], int(data[at + 1]) - 1, int(data[at + 2])
        at += 3
        if kind == "Q":
            print(go(1, 0, size, l, r, None, 0, True))
        else:
            x = int(data[at]); at += 1
            go(1, 0, size, l, r, x if kind == "S" else None, x if kind == "A" else 0, False)
    """), ("forgets the block length when a tag arrives", """
    import sys
    data = sys.stdin.read().split()
    n, q = int(data[0]), int(data[1])
    size = 1
    while size < n:
        size *= 2
    total = [0] * (2 * size)
    total[size:size + n] = map(int, data[2:2 + n])
    for v in range(size - 1, 0, -1):
        total[v] = total[2 * v] + total[2 * v + 1]
    fixed, extra = [None] * (2 * size), [0] * (2 * size)
    def apply(v, k, new, add):
        if new is not None:
            total[v], fixed[v], extra[v] = new * k, new, 0
        total[v] += add
        extra[v] += add
    def go(v, lo, k, l, r, new, add, ask):
        if r <= lo or lo + k <= l:
            return 0
        if l <= lo and lo + k <= r:
            if not ask:
                apply(v, k, new, add)
            return total[v]
        h = k // 2
        for c in (2 * v, 2 * v + 1):
            apply(c, h, fixed[v], extra[v])
        fixed[v], extra[v] = None, 0
        s = go(2 * v, lo, h, l, r, new, add, ask) + go(2 * v + 1, lo + h, h, l, r, new, add, ask)
        total[v] = total[2 * v] + total[2 * v + 1]
        return s
    at = 2 + n
    for _ in range(q):
        kind, l, r = data[at], int(data[at + 1]) - 1, int(data[at + 2])
        at += 3
        if kind == "Q":
            print(go(1, 0, size, l, r, None, 0, True))
        else:
            x = int(data[at]); at += 1
            go(1, 0, size, l, r, x if kind == "S" else None, x if kind == "A" else 0, False)
    """)],
    hints=[
        "Commands arrive in time order. What is the price after “add 5, then set to 2”? And after “set to 2, then add 5”?",
        "Use one article. A waiting set 2 followed by add 5 must act as 7. A waiting add 5 followed by set 2 must act as 2.",
        "Any sequence of waiting changes can be written as one optional set followed by one addition. Keep every tag in that form.",
        "A segment tree with three numbers per node: the sum, the optional set value, and the addition that comes after it. The sum needs the block length.",
        "To apply (new, add) to a node: if new exists, the sum becomes new · size, the tag becomes new and the old addition is wiped. Then add · size goes to the sum and add to the tag. A push applies the parent's pair to both children and clears it.",
        "`if new is not None: total[node], fixed[node], extra[node] = new * size, new, 0`. The addition follows after this line, for both kinds of commands.",
    ],
    proof="""
    Write a tag as the function p → (f if a set f waits, else p) + e. Applying a set g afterwards gives the function p → g, which is the tag (g, 0). Applying an addition x gives (f, e + x). So the form is closed under both commands, and `apply` computes exactly this composition with the newer change last. A child's waiting tag is older than its parent's, because every operation that passes below the parent pushes first. Hence pushing composes in time order. The sum of a block of k prices changes to g·k or grows by x·k, so every stored sum is exact for its block, apart from tags above it, and those are pushed before a child is read.
    """,
    complexity="O(n + q log n) time and O(n) memory. Every price is at most 10⁶·(q + 1) in size, so sums stay below 10¹⁶ and fit in 64 bits.",
    failure="Keeping the old addition when a set arrives. The set wipes out everything before it, including additions that no child has seen yet.",
    transfer_q="Add a third command that multiplies a range by x. Which normal form do the tags have now, and how do you compose two of them?",
)

exercise(
    id="B08-E03", slot="guided", title="Late repairs cost money", family="b08-weighted-lateness-order", skill="bitmask-dp", level=2010, minutes=30,
    statement="""
    A workshop has one mechanic and `n` bicycles. Bicycle i needs `t` hours, was promised for hour `d`, and costs `f` euros for every hour it is late. The mechanic starts at hour 0, works without breaks and finishes a bicycle before starting the next one.

    A bicycle finished at hour c costs f · max(0, c − d). Find the smallest possible total cost over all orders.
    """,
    input="First line `n`. Then `n` lines `t d f`.", output="The smallest total cost.",
    constraints="1 ≤ n ≤ 18, 1 ≤ t ≤ 10^6, 0 ≤ d ≤ 2·10^7, 0 ≤ f ≤ 10^6",
    samples=["3\n4 5 1\n2 3 6\n3 9 2\n", "2\n5 5 1\n5 5 3\n"],
    tests=["1\n5 0 2\n", "1\n5 9 2\n", "3\n1 1 1\n1 1 1\n1 1 1\n", "4\n6 6 5\n1 7 1\n1 8 1\n1 9 1\n", "3\n1000000 0 1000000\n1000000 0 999999\n1000000 0 1\n",
           "4\n3 4 2\n5 6 9\n2 2 4\n4 14 7\n"],
    gen=lambda rng, i: (lambda n: f"{n}\n" + "".join(f"{rng.randint(1, 6)} {rng.randint(0, 3 * n)} {rng.randint(0, 5)}\n" for _ in range(n)))(rng.randint(3, 7)),
    n=12,
    solution="""
    def main():
        n = int(input())
        bikes = [tuple(map(int, input().split())) for _ in range(n)]
        full = 1 << n
        elapsed = [0] * full
        for s in range(1, full):
            low = s & -s
            elapsed[s] = elapsed[s ^ low] + bikes[low.bit_length() - 1][0]
        best = [0] * full
        for s in range(1, full):
            now = elapsed[s]
            cheapest = None
            for i in range(n):
                if s >> i & 1:
                    _, due, fine = bikes[i]
                    cost = best[s ^ 1 << i] + (fine * (now - due) if now > due else 0)
                    if cheapest is None or cost < cheapest:
                        cheapest = cost
            best[s] = cheapest
        print(best[full - 1])

    main()
    """,
    oracle="""
    from itertools import permutations
    n = int(input())
    bikes = [tuple(map(int, input().split())) for _ in range(n)]
    best = None
    for order in permutations(bikes):
        clock = cost = 0
        for t, d, f in order:
            clock += t
            cost += f * max(0, clock - d)
        best = cost if best is None else min(best, cost)
    print(best)
    """,
    wrong=[("always takes the earliest promise first", """
    n = int(input())
    bikes = sorted((tuple(map(int, input().split())) for _ in range(n)), key=lambda b: b[1])
    clock = cost = 0
    for t, d, f in bikes:
        clock += t
        cost += f * max(0, clock - d)
    print(cost)
    """), ("orders by fine per hour of work", """
    n = int(input())
    bikes = sorted((tuple(map(int, input().split())) for _ in range(n)), key=lambda b: -b[2] / b[0])
    clock = cost = 0
    for t, d, f in bikes:
        clock += t
        cost += f * max(0, clock - d)
    print(cost)
    """), ("charges the fine from the start of the repair instead of its end", """
    n = int(input())
    b = [tuple(map(int, input().split())) for _ in range(n)]
    best = [0] + [None] * ((1 << n) - 1)
    for s in range(1 << n):
        now = sum(b[i][0] for i in range(n) if s >> i & 1)
        for i in range(n):
            if not s >> i & 1:
                c = best[s] + b[i][2] * max(0, now - b[i][1])
                m = s | 1 << i
                if best[m] is None or c < best[m]:
                    best[m] = c
    print(best[-1])
    """)],
    hints=[
        "The fine counts from the promised hour to the hour when the bicycle is *finished*. In which order would you repair two bicycles that are both already late?",
        "Second sample: both need 5 hours and are due at hour 5. Whoever goes second is 5 hours late. So the cheaper one goes second: 5.",
        "Suppose a certain set of bicycles is finished. Does the clock depend on the order in which they were done?",
        "One number per set is enough: the smallest cost of finishing exactly this set. The clock is the sum of the times in the set, so it is not part of the state.",
        "For each set s in numeric order: now = total time of s. For each bicycle i in s, assume it was the last one: cost = best[s without i] + its fine at hour now. Keep the minimum.",
        "`elapsed[s] = elapsed[s ^ low] + time of the lowest bicycle`, with `low = s & -s`. The answer is `best[(1 << n) - 1]`.",
    ],
    proof="""
    Fix a set s and look at any order of it. Its last bicycle i finishes at the total time of s, whatever the order was, and pays a fixed fine. The others form an order of s without i with the same finishing times as before. Replacing that part by a cheapest order of the same set changes nothing for i. So the best cost of s is the minimum over i of best[s \\ {i}] plus the fine of i at the total time of s. The program computes this for all sets, smaller integers first, and s \\ {i} is always a smaller integer than s.
    """,
    complexity="O(2ⁿ·n) time and O(2ⁿ) memory: 4.7 million checks for n = 18. The cost can reach 18 · 10⁶ · 1.8·10⁷ ≈ 3.2·10¹⁴, so C++ and Rust need 64 bits.",
    failure="Trusting a sorting rule. Earliest promise first is optimal for the largest delay, and fine per hour is optimal when everything is late, but neither handles the mixture.",
    transfer_q="The mechanic needs extra time to change tools, depending on the previous bicycle. What must be added to the state, and what does that do to the running time?",
)


def gen_e04(rng, i):
    h, w = rng.randint(1, 4), rng.randint(1, 5)
    p = [0.1, 0.3, 0.45][i % 3]
    return f"{h} {w}\n" + "".join("".join("#" if rng.random() < p else "." for _ in range(w)) + "\n" for _ in range(h))


exercise(
    id="B08-E04", slot="guided", title="Tiles on a damaged floor", family="b08-tiles-on-damaged-floor", skill="bipartite-matching", level=2040, minutes=35,
    statement="""
    A floor is a grid of `h` by `w` squares. Some squares are damaged, marked `#`. The others are fine, marked `.`.

    A tile covers two fine squares that share an edge. Tiles must not overlap and must not touch a damaged square. What is the largest number of tiles you can lay?
    """,
    input="First line `h w`. Then `h` lines with `w` characters each, `.` or `#`.", output="The largest number of tiles.",
    constraints="1 ≤ h, w ≤ 40",
    samples=["3 3\n..#\n...\n#..\n", "2 3\n.#.\n#.#\n"],
    tests=["1 1\n.\n", "1 1\n#\n", "1 5\n.....\n", "2 3\n...\n.##\n", "1 4\n.##.\n", "3 5\n..#..\n.##..\n...#.\n", "3 4\n#...\n....\n...#\n", "4 4\n#...\n....\n....\n...#\n", "3 3\n.#.\n...\n.#.\n",
           "5 5\n.....\n.###.\n.....\n.###.\n.....\n"],
    gen=gen_e04, n=14,
    solution="""
    def main():
        h, w = map(int, input().split())
        rows = [input().strip() for _ in range(h)]
        fine = {(r, c) for r in range(h) for c in range(w) if rows[r][c] == "."}
        partner = {}

        def grow(start):
            came = {}
            queue = [start]
            for black in queue:
                r, c = black
                for white in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if white not in fine or white in came:
                        continue
                    came[white] = black
                    if white in partner:
                        queue.append(partner[white])
                        continue
                    while white is not None:          # flip the path back to the start
                        black = came[white]
                        after = partner.get(black)
                        partner[white], partner[black] = black, white
                        white = after
                    return True
            return False

        tiles = 0
        for r, c in sorted(fine):
            if (r + c) % 2 == 0:
                tiles += grow((r, c))
        print(tiles)

    main()
    """,
    oracle="""
    from functools import cache
    h, w = map(int, input().split())
    rows = [input().strip() for _ in range(h)]

    @cache
    def lay(cell, used):
        # used: the next w cells that are already covered, bit 0 is this cell
        if cell == h * w:
            return 0
        r, c = divmod(cell, w)
        best = lay(cell + 1, used >> 1)
        if rows[r][c] == "." and not used & 1:
            if c + 1 < w and rows[r][c + 1] == "." and not used & 2:
                best = max(best, 1 + lay(cell + 1, (used | 2) >> 1))
            if r + 1 < h and rows[r + 1][c] == ".":
                best = max(best, 1 + lay(cell + 1, (used | 1 << w) >> 1))
        return best

    print(lay(0, 0))
    """,
    wrong=[("lays tiles from the top left and never moves one", """
    h, w = map(int, input().split())
    g = [list(input().strip()) for _ in range(h)]
    n = 0
    for r in range(h):
        for c in range(w):
            if g[r][c] == ".":
                if c + 1 < w and g[r][c + 1] == ".":
                    g[r][c] = g[r][c + 1] = "x"
                    n += 1
                elif r + 1 < h and g[r + 1][c] == ".":
                    g[r][c] = g[r + 1][c] = "x"
                    n += 1
    print(n)
    """), ("takes the smaller colour count of the whole floor", """
    h, w = map(int, input().split())
    g = [input().strip() for _ in range(h)]
    count = [0, 0]
    for r in range(h):
        for c in range(w):
            if g[r][c] == ".":
                count[(r + c) % 2] += 1
    print(min(count))
    """)],
    hints=[
        "You may leave fine squares uncovered. The question is only how many tiles fit.",
        "Colour the floor like a chessboard. What do the two squares under one tile always have in common?",
        "Each tile joins one black and one white square, and each square is used at most once. That is a set of disjoint pairs between two sides.",
        "Black fine squares are the left side, white fine squares the right side, and neighbours are the possible pairs. Store the partner of each covered square.",
        "For each black square search for a chain: black → a white neighbour → its current partner → another white neighbour → … until a free white square. Then flip the tiles along the chain and count one more.",
        "In the search, remember `came[white] = black`. At a free white square walk back: pair it with `came[white]`, and continue with the white square that this black one had before.",
    ],
    proof="""
    Neighbouring squares have different parity of r + c, so every tile covers one black and one white square. A legal floor is therefore a matching in the bipartite graph of fine neighbours, and every matching is a legal floor. The search from a free black square finds an alternating path to a free white square whenever one exists, because it visits every white square reachable that way. Flipping the path adds one pair and keeps all squares used at most once. By Berge's theorem a matching without an augmenting path is largest, and a black square whose search failed cannot get a path through later flips. So one search per black square suffices.
    """,
    complexity="There are at most 800 black squares and 3200 possible pairs, so the searches take at most 800 · 3200 ≈ 2.6 million steps. Memory is O(h·w).",
    failure="Counting colours. Two fine squares of different colours may lie in different corners, cut off from each other by damage.",
    transfer_q="A tile now covers three squares in a row. Which step of the argument breaks, and what does that suggest about the difficulty?",
)

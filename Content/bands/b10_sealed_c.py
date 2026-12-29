from authoring import exercise


def gen_e19(rng, i):
    big = i >= 12
    n = 90 if big else rng.randint(1, 7)
    q = 450 if big else rng.randint(1, 18)
    ids = list(range(1, q + 1))
    rng.shuffle(ids)
    side = [rng.randint(0, 1) for _ in range(n + 1)]
    rows, tied = [], []
    for _ in range(q):
        x = rng.random()
        if x < 0.4:
            rows.append("?\n")
        elif x < 0.65 and tied:
            j = -1 if i % 2 else rng.randrange(len(tied))
            rows.append(f"- {tied.pop(j)}\n")
        else:
            a, b = rng.randint(1, n), rng.randint(1, n)
            if rng.random() < (0.98 if big else 0.7):
                for _ in range(20):
                    if side[a] != side[b]:
                        break
                    a, b = rng.randint(1, n), rng.randint(1, n)
            tied.append(ids.pop())
            rows.append(f"+ {tied[-1]} {a} {b}\n")
    return f"{n} {q}\n" + "".join(rows)


exercise(
    id="B10-E19", slot="transfer", title="How many light patterns are left?", family="b10-pattern-count-history", skill="offline-dynamic-connectivity", level=2560, minutes=70,
    statement="""
    An installation consists of `n` lamps with the numbers 1 to n. Each lamp glows either warm or cold. A pattern fixes the light of every single lamp, so with no further conditions there are 2ⁿ patterns.

    Visitors tie ribbons between lamps and untie them again. A ribbon between two lamps is happy only if one of them is warm and the other one cold. A pattern is *allowed* if all ribbons that are tied at the moment are happy.

    The complete protocol of the day lies in front of you. `+ id a b` means that ribbon `id` is tied between the lamps `a` and `b`. `- id` means that this ribbon is untied. `?` asks for the present number of allowed patterns. Several ribbons may hang between the same lamps, and a ribbon may be tied from a lamp to itself.
    """,
    input="First line `n` and `q`. Then `q` protocol lines. Each `id` is an integer from 1 to q and is used for only one ribbon.",
    output="For every `?` the number of allowed patterns modulo 1,000,000,007.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ q ≤ 200,000. Only ribbons that are tied at that moment are untied.",
    samples=["3 11\n?\n+ 1 1 2\n+ 2 2 3\n?\n+ 3 3 1\n?\n+ 4 1 1\n- 3\n?\n- 4\n?\n"],
    tests=["3 0\n", "1 1\n?\n", "40 1\n?\n", "1 4\n+ 1 1 1\n?\n- 1\n?\n", "5 5\n+ 1 1 2\n?\n+ 2 1 2\n?\n?\n", "6 9\n+ 1 1 2\n+ 2 2 3\n+ 3 1 3\n?\n+ 4 4 4\n- 1\n?\n- 4\n?\n",
           "4 7\n+ 7 1 2\n+ 1 3 4\n?\n+ 3 2 3\n?\n+ 2 4 1\n?\n", "7 9\n+ 1 1 2\n+ 2 2 3\n+ 3 3 4\n+ 4 4 5\n+ 5 5 1\n?\n- 3\n?\n?\n"],
    gen=gen_e19, n=14,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        size = 1
        while size < q:
            size *= 2
        tied = [[] for _ in range(2 * size)]
        since = {}
        ask = bytearray(size)

        def store(lo, hi, pair):
            lo += size
            hi += size
            while lo < hi:
                if lo & 1:
                    tied[lo].append(pair)
                    lo += 1
                if hi & 1:
                    hi -= 1
                    tied[hi].append(pair)
                lo >>= 1
                hi >>= 1

        p = 2
        for t in range(q):
            kind = data[p]
            if kind == b"+":
                since[data[p + 1]] = (t, (int(data[p + 2]), int(data[p + 3])))
                p += 4
            elif kind == b"-":
                start, pair = since.pop(data[p + 1])
                store(start, t, pair)
                p += 2
            else:
                ask[t] = 1
                p += 1
        for start, pair in since.values():
            store(start, q, pair)

        patterns = [1] * (n + 1)
        for k in range(1, n + 1):
            patterns[k] = patterns[k - 1] * 2 % (10 ** 9 + 7)
        above = list(range(n + 1))
        lamps = [1] * (n + 1)
        differs = [0] * (n + 1)
        history = []
        groups, unhappy = n, 0
        out, marks, stack = [], [], [1]
        while stack:
            v = stack.pop()
            if v == 0:
                keep = marks.pop()
                while len(history) > keep:
                    b = history.pop()
                    if b:
                        lamps[above[b]] -= lamps[b]
                        above[b] = b
                        differs[b] = 0
                        groups += 1
                    else:
                        unhappy -= 1
                continue
            marks.append(len(history))
            stack.append(0)
            for a, b in tied[v]:
                x = 1
                while above[a] != a:
                    x ^= differs[a]
                    a = above[a]
                while above[b] != b:
                    x ^= differs[b]
                    b = above[b]
                if a != b:
                    if lamps[a] < lamps[b]:
                        a, b = b, a
                    above[b] = a
                    differs[b] = x
                    lamps[a] += lamps[b]
                    groups -= 1
                    history.append(b)
                elif x:
                    unhappy += 1
                    history.append(0)
            if v < size:
                stack.append(2 * v + 1)
                stack.append(2 * v)
            elif ask[v - size]:
                out.append(0 if unhappy else patterns[groups])
        if out:
            print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    from itertools import product
    n, q = map(int, input().split())
    tied = {}
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            tied[row[1]] = (int(row[2]) - 1, int(row[3]) - 1)
        elif row[0] == "-":
            del tied[row[1]]
        elif n <= 9:
            print(sum(all(light[a] != light[b] for a, b in tied.values()) for light in product((0, 1), repeat=n)))
        else:
            near = [[] for _ in range(n)]
            for a, b in tied.values():
                near[a].append(b)
                near[b].append(a)
            light, count = {}, 1
            for s in range(n):
                if s in light:
                    continue
                light[s] = 0
                count *= 2
                todo = [s]
                while todo:
                    v = todo.pop()
                    for w in near[v]:
                        if w not in light:
                            light[w] = 1 - light[v]
                            todo.append(w)
                        elif light[w] == light[v]:
                            count = 0
            print(count % (10 ** 9 + 7))
    """,
    wrong=[("forgets that lamps without ribbons are free", """
    n, q = map(int, input().split())
    tied = {}
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            tied[row[1]] = (int(row[2]), int(row[3]))
        elif row[0] == "-":
            del tied[row[1]]
        else:
            near = {}
            for a, b in tied.values():
                near.setdefault(a, []).append(b)
                near.setdefault(b, []).append(a)
            light, count = {}, 1
            for s in near:
                if s not in light:
                    light[s] = 0
                    count = count * 2 % (10 ** 9 + 7)
                    todo = [s]
                    while todo:
                        v = todo.pop()
                        for w in near[v]:
                            if w not in light:
                                light[w] = 1 - light[v]
                                todo.append(w)
                            elif light[w] == light[v]:
                                count = 0
            print(count)
    """), ("leaves out only the groups with a conflict", """
    n, q = map(int, input().split())
    tied = {}
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            tied[row[1]] = (int(row[2]), int(row[3]))
        elif row[0] == "-":
            del tied[row[1]]
        else:
            near = {v: [] for v in range(1, n + 1)}
            for a, b in tied.values():
                near[a].append(b)
                near[b].append(a)
            light, count = {}, 1
            for s in near:
                if s not in light:
                    light[s] = 0
                    todo, fine = [s], True
                    while todo:
                        v = todo.pop()
                        for w in near[v]:
                            if w not in light:
                                light[w] = 1 - light[v]
                                todo.append(w)
                            elif light[w] == light[v]:
                                fine = False
                    if fine:
                        count = count * 2 % (10 ** 9 + 7)
            print(count)
    """), ("halves the number for every ribbon, needed or not", """
    n, q = map(int, input().split())
    tied, half = {}, pow(2, 10 ** 9 + 5, 10 ** 9 + 7)
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            tied[row[1]] = row[2] == row[3]
        elif row[0] == "-":
            del tied[row[1]]
        else:
            print(0 if any(tied.values()) else pow(2, n, 10 ** 9 + 7) * pow(half, len(tied), 10 ** 9 + 7) % (10 ** 9 + 7))
    """)],
    hints=[
        "Three lamps, no ribbons: 8 patterns. Tie 1–2. How many are left? Tie 2–3. How many now?",
        "Tie 1–2 twice. The second ribbon removes no pattern. Tie 1–2, 2–3, 3–1: no pattern is left, whatever the other lamps do. So a new ribbon can halve the number, leave it as it is, or make it 0.",
        "Inside a group of lamps connected by ribbons, one lamp determines all others. Groups do not influence each other. A lamp without ribbons is a group of its own.",
        "So two numbers describe the present moment: the number of groups, and the number of ribbons that contradict the others. Both must survive the removal of any ribbon.",
        "Give each ribbon its block of protocol lines, store it on a segment tree over the lines, and walk with a union-find that can undo and keeps a bit per parent pointer. A successful join lowers `groups` by 1, a contradiction raises `unhappy` by 1. Undo reverses both. Answer: 0 if unhappy > 0, else 2 to the power of groups.",
        "Precompute the powers of two up to n. At a leaf: `out.append(0 if unhappy else patterns[groups])`.",
    ],
    proof="Fix the ribbons tied at the moment. If a group contains a closed way with an odd number of ribbons, a ribbon from a lamp to itself included, no pattern can make them all happy, and the number is 0. Otherwise choose the light of one lamp per group. It determines the light of the whole group along the ribbons, without contradiction. Choices in different groups are independent, so there are exactly 2^g patterns for g groups, counting isolated lamps. The walk over the time tree delivers exactly the ribbons of the moment at each leaf, since the canonical blocks of a ribbon's lifetime are disjoint and cover it. During the walk, groups starts at n and falls by one per join of two different trees. A ribbon within one tree is compatible exactly if the bits on the paths of its two lamps differ. Otherwise it is counted in `unhappy`. Both numbers are restored on leaving, so they fit the leaf where they are read.",
    complexity="O(n + q log(q + 1) log(n + 1)) time and O(n + q log(q + 1)) memory. The powers of two are prepared once in O(n).",
    failure="Multiplying by 2 only for groups that contain a ribbon. Isolated lamps double the number too. The other trap: one contradictory group makes the whole number 0, not just its own factor.",
    transfer_q="Now the end of a ribbon's life is not known in advance, and each `?` must be answered at once. Which step fails first, and why? Describe a restricted version that you can still solve, for example only ties, or ribbons untied in reverse order, and state its limits.",
)


def gen_e20(rng, i):
    big = i >= 11
    n = 400 if big else rng.randint(1, 8)
    q = 400 if big else rng.randint(5, 14)
    cap = 10 ** 9 if big else rng.randint(1, 12)
    step = cap // (20 if big else 1) + 1
    d = [rng.randint(-step, step) for _ in range(n)]
    rows = []
    for _ in range(q):
        if rng.random() < 0.35:
            rows.append(f"C {rng.randint(1, n)} {rng.randint(-step, step)}\n")
        else:
            l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
            rows.append(f"Q {l} {r} {rng.randint(0, cap)}\n")
    return f"{n} {q} {cap}\n{' '.join(map(str, d))}\n" + "".join(rows)


exercise(
    id="B10-E20", slot="transfer", title="The rain tank", family="b10-clamped-tank", skill="mergeable-summaries", level=2470, minutes=50,
    statement="""
    A garden has a tank for `K` litres of rain water. The plan for the next `n` days says that on day `i` the content changes by `d_i` litres. If `d_i` is positive, it rains, and whatever does not fit into the tank runs away and is lost. If `d_i` is negative, plants are watered, but the tank cannot give more than it contains. Then it is empty at the end of that day.

    Two kinds of requests arrive:

    - `C i x`: the forecast changes, `d_i` is now `x`.
    - `Q l r s`: suppose the tank contains `s` litres on the morning of day `l`. How much does it contain on the evening of day `r`?
    """,
    input="First line `n`, `q` and `K`. Second line `d_1 … d_n`. Then `q` requests.",
    output="One number for each `Q`.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ K ≤ 10^9, −10^9 ≤ d_i, x ≤ 10^9, 1 ≤ l ≤ r ≤ n, 0 ≤ s ≤ K",
    samples=["5 5 10\n6 -9 4 8 -3\nQ 1 5 7\nQ 2 4 0\nC 2 -1\nQ 1 5 7\nQ 5 5 1\n"],
    tests=["1 2 5\n0\nQ 1 1 0\nQ 1 1 5\n", "2 3 1\n1000000000 -1000000000\nQ 1 2 0\nQ 1 1 1\nQ 2 2 1\n", "3 4 10\n-20 5 0\nQ 1 3 10\nQ 2 3 10\nC 3 -14\nQ 1 3 3\n",
           "4 4 6\n5 -5 5 -5\nQ 1 4 6\nQ 1 4 0\nQ 2 3 2\nQ 1 3 4\n", "7 3 9\n1 -2 3 -4 5 -6 7\nQ 2 6 4\nQ 1 7 9\nQ 3 7 0\n"],
    gen=gen_e20, n=13,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q, cap = int(data[0]), int(data[1]), int(data[2])
        size = 1
        while size < n:
            size *= 2
        shift = [0] * (2 * size)
        low = [0] * (2 * size)
        high = [cap] * (2 * size)

        def combine(v):
            a, b = 2 * v, 2 * v + 1
            shift[v] = shift[a] + shift[b]
            low[v] = min(high[b], max(low[b], low[a] + shift[b]))
            high[v] = min(high[b], max(low[b], high[a] + shift[b]))

        for i in range(n):
            shift[size + i] = int(data[3 + i])
        for v in range(size - 1, 0, -1):
            combine(v)
        out = []
        p = 3 + n
        for _ in range(q):
            if data[p] == b"C":
                v = size + int(data[p + 1]) - 1
                shift[v] = int(data[p + 2])
                p += 3
                v //= 2
                while v:
                    combine(v)
                    v //= 2
                continue
            lo, hi = size + int(data[p + 1]) - 1, size + int(data[p + 2])
            water = int(data[p + 3])
            p += 4
            later = []
            while lo < hi:
                if lo & 1:
                    water = min(high[lo], max(low[lo], water + shift[lo]))
                    lo += 1
                if hi & 1:
                    hi -= 1
                    later.append(hi)
                lo //= 2
                hi //= 2
            for v in reversed(later):
                water = min(high[v], max(low[v], water + shift[v]))
            out.append(water)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q, cap = map(int, input().split())
    d = list(map(int, input().split()))
    for _ in range(q):
        row = input().split()
        if row[0] == "C":
            d[int(row[1]) - 1] = int(row[2])
        else:
            water = int(row[3])
            for change in d[int(row[1]) - 1:int(row[2])]:
                water += change
                if water > cap:
                    water = cap
                if water < 0:
                    water = 0
            print(water)
    """,
    wrong=[("adds all changes and limits the result once at the end", """
    n, q, cap = map(int, input().split())
    d = list(map(int, input().split()))
    for _ in range(q):
        row = input().split()
        if row[0] == "C":
            d[int(row[1]) - 1] = int(row[2])
        else:
            print(max(0, min(cap, int(row[3]) + sum(d[int(row[1]) - 1:int(row[2])]))))
    """), ("lets the tank go below zero in between", """
    n, q, cap = map(int, input().split())
    d = list(map(int, input().split()))
    for _ in range(q):
        row = input().split()
        if row[0] == "C":
            d[int(row[1]) - 1] = int(row[2])
        else:
            water = int(row[3])
            for change in d[int(row[1]) - 1:int(row[2])]:
                water = min(cap, water + change)
            print(max(0, water))
    """), ("applies the days in the wrong order", """
    n, q, cap = map(int, input().split())
    d = list(map(int, input().split()))
    for _ in range(q):
        row = input().split()
        if row[0] == "C":
            d[int(row[1]) - 1] = int(row[2])
        else:
            water = int(row[3])
            for change in reversed(d[int(row[1]) - 1:int(row[2])]):
                water = max(0, min(cap, water + change))
            print(water)
    """)],
    hints=[
        "Draw the evening content of one day against its morning content. What does the picture look like for d = 4 and K = 10?",
        "Do the same for two days with changes 4 and −6. Morning contents 0 to 10 give 0, 0, 0, 1, 2, 3, 4, 4, 4, 4, 4. It is flat, then rises by one per litre, then is flat again.",
        "Every block of days turns a morning content s into min(high, max(low, s + shift)). Three numbers describe the whole block, whatever s is.",
        "Such a description can be computed from the descriptions of two neighbouring blocks. So keep it in a segment tree over the days.",
        "Combine an earlier block A with a later block B: shift = shift_A + shift_B. The new low is what B makes of low_A, the new high is what B makes of high_A. For a question, apply the blocks of l … r to s from left to right.",
        "The blocks on the right side of the range are found in reverse order. Collect them in a list and apply them backwards at the end.",
    ],
    proof="One day maps s to min(K, max(0, s + d)), which has the form f(s) = min(h, max(l, s + c)) with l ≤ h. Let g be another such map with c', l', h'. Put t = s + c + c', L = g(l) and H = g(h). Claim: g(f(s)) = min(H, max(L, t)). If s + c ≤ l, then f(s) = l and the result is L. Also t ≤ l + c' ≤ L or L = h', and both sides agree. The case s + c ≥ h is the mirror image. In between, f(s) = s + c and the result is t limited to [l', h']. If t already lies in this interval, then L ≤ t ≤ H and both sides are t. If t < l', then l + c' ≤ t < l' as well, so L = l' and both sides are l'. The case t > h' is again the mirror image. So the composition has the same form, with the numbers c + c', g(l) and g(h). By induction the three numbers of every block describe exactly the days in it, in their order. A question applies the blocks of its range from left to right, which is the composition of its days.",
    complexity="O(n + q log n) time and O(n) memory. The shifts reach 2·10^14, so use 64-bit integers.",
    failure="Storing only the sum and the lowest and highest partial sum of a block and guessing the rest. The order of combining matters, and the limits act in every single step.",
    transfer_q="For a question you must also report how much water ran away between day l and day r. Is this number still determined by a constant amount of information per block?",
)


def gen_e21(rng, i):
    big = i >= 11
    n = 120 if big else rng.randint(1, 7)
    m = 500 if big else rng.randint(0, 12)
    k = 60 if big else rng.randint(1, 5)
    rows = []
    for _ in range(m):
        a = rng.randint(1, n)
        b = rng.randint(1, n)
        rows.append(f"{a} {b} {rng.randint(1, k)}\n")
        if rng.random() < 0.3 and len(rows) < m:
            rows.append(f"{a} {b} {rng.randint(1, k)}\n")
        if len(rows) >= m:
            break
    return f"{n} {len(rows)} {k}\n" + "".join(rows)


exercise(
    id="B10-E21", slot="transfer", title="When one company switches off", family="b10-leave-one-out-parts", skill="rollback-dsu", level=2570, minutes=65,
    statement="""
    `n` villages are connected by `m` water pipes. Water can flow in both directions. Every pipe belongs to one of `k` companies.

    The county prepares for strikes. If company `c` goes on strike, all of its pipes are closed at once, and all other pipes stay open. The network then consists of some number of separate parts: two villages belong to the same part if water can still get from one to the other.

    For each company, find the number of parts during its strike. Only one company strikes at a time.
    """,
    input="First line `n`, `m` and `k`. Then `m` lines `a b c`: a pipe between the villages `a` and `b` that belongs to company `c`.",
    output="`k` lines: the number of parts for strikes of the companies 1 to k.",
    constraints="1 ≤ n, k ≤ 2·10^5, 0 ≤ m ≤ 2·10^5, 1 ≤ a, b ≤ n, 1 ≤ c ≤ k. Pipes may repeat, may lead back to their own village, and a company may own no pipe.",
    samples=["5 6 3\n1 2 1\n2 3 2\n1 3 2\n3 4 3\n3 4 1\n4 5 3\n"],
    tests=["1 0 1\n", "3 0 2\n", "2 2 2\n1 2 1\n1 2 1\n", "2 2 2\n1 2 1\n1 2 2\n", "4 4 4\n1 2 1\n2 3 2\n3 4 3\n4 1 4\n", "4 3 1\n1 2 1\n2 3 1\n3 4 1\n", "5 5 6\n1 1 2\n1 2 3\n2 3 3\n3 1 6\n4 5 6\n"],
    gen=gen_e21, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m, k = data[0], data[1], data[2]
        pipes = [[] for _ in range(k)]
        for j in range(3, 3 + 3 * m, 3):
            pipes[data[j + 2] - 1].append((data[j], data[j + 1]))
        parent = list(range(n + 1))
        size = [1] * (n + 1)
        log, marks = [], []
        parts = [0] * k
        OPEN, VISIT, BACK = 0, 1, 2
        todo = [(VISIT, 0, k)]
        while todo:
            kind, lo, hi = todo.pop()
            if kind == OPEN:
                marks.append(len(log))
                for c in range(lo, hi):
                    for a, b in pipes[c]:
                        while parent[a] != a:
                            a = parent[a]
                        while parent[b] != b:
                            b = parent[b]
                        if a != b:
                            if size[a] < size[b]:
                                a, b = b, a
                            parent[b] = a
                            size[a] += size[b]
                            log.append(b)
            elif kind == BACK:
                keep = marks.pop()
                while len(log) > keep:
                    b = log.pop()
                    size[parent[b]] -= size[b]
                    parent[b] = b
            elif hi - lo == 1:
                parts[lo] = n - len(log)
            else:
                mid = (lo + hi) // 2
                todo += [(BACK, 0, 0), (VISIT, mid, hi), (OPEN, lo, mid),
                         (BACK, 0, 0), (VISIT, lo, mid), (OPEN, mid, hi)]
        print("\\n".join(map(str, parts)))

    main()
    """,
    oracle="""
    n, m, k = map(int, input().split())
    pipes = [tuple(map(int, input().split())) for _ in range(m)]
    for strike in range(1, k + 1):
        near = [[] for _ in range(n + 1)]
        for a, b, c in pipes:
            if c != strike:
                near[a].append(b)
                near[b].append(a)
        seen, parts = set(), 0
        for s in range(1, n + 1):
            if s not in seen:
                parts += 1
                seen.add(s)
                todo = [s]
                while todo:
                    for w in near[todo.pop()]:
                        if w not in seen:
                            seen.add(w)
                            todo.append(w)
        print(parts)
    """,
    wrong=[("adds up what each single pipe of the company would cut", """
    n, m, k = map(int, input().split())
    pipes = [tuple(map(int, input().split())) for _ in range(m)]
    def count(skip):
        group = list(range(n + 1))
        parts = n
        for j, (a, b, c) in enumerate(pipes):
            if j != skip and group[a] != group[b]:
                old, new = group[a], group[b]
                group = [new if g == old else g for g in group]
                parts -= 1
        return parts
    whole = count(-1)
    extra = [0] * (k + 1)
    for j, (a, b, c) in enumerate(pipes):
        extra[c] += count(j) - whole
    for c in range(1, k + 1):
        print(whole + extra[c])
    """), ("looks at the pipes of the striking company alone", """
    n, m, k = map(int, input().split())
    pipes = [tuple(map(int, input().split())) for _ in range(m)]
    for strike in range(1, k + 1):
        group, parts = list(range(n + 1)), n
        for a, b, c in pipes:
            if c == strike and group[a] != group[b]:
                old, new = group[a], group[b]
                group = [new if g == old else g for g in group]
                parts -= 1
        print(parts)
    """)],
    hints=[
        "For one company the task is easy. What would it cost to repeat it for all 200,000 companies? Which work is done again and again?",
        "With four companies, the strikes of 1 and 2 both keep the pipes of 3 and 4. So these need to be added only once for both.",
        "Pipes can be added to a structure and taken back in reverse order. They cannot be taken out in any order. Arrange the work so that this is enough.",
        "Split the companies into two halves. Before you treat the left half, add all pipes of the right half. Then the same again inside the left half. Use a union-find with a log.",
        "visit(lo, hi) expects that all pipes of companies outside lo … hi are open. One company: answer = n − number of joins in the log. Otherwise: open the right half, visit the left half, take back; open the left half, visit the right half, take back.",
        "With an explicit list of tasks, push them in reverse order: back, visit right, open left, back, visit left, open right.",
    ],
    proof="Claim: when visit(lo, hi) starts, exactly the pipes of the companies outside [lo, hi) are open. At the start this holds, as no company is outside [0, k). Before the left half is visited, the pipes of the right half are opened, so then exactly the companies outside the left half are open. Afterwards this is undone, and the claim holds for the right half in the same way. For a single company c, all companies except c are open, which is the situation during its strike. Every successful join lowers the number of parts by one, and the log contains exactly the successful joins in force, so n − len(log) is the number of parts. Undo is always in reverse order, because each opening is followed by a complete visit that takes back everything it opened.",
    complexity="On each of the log₂ k levels, every pipe is opened at most once. That gives O((m log k + k) · log n + n) time in the worst case and O(n + m + k) memory.",
    failure="Adding the effects of single pipes. Two parallel pipes of one company each cut nothing alone, but together they cut the network.",
    transfer_q="Now each question names two companies that strike together, and there are 10^5 such pairs. Does the halving scheme still apply? Which method for whole histories could you use instead?",
)

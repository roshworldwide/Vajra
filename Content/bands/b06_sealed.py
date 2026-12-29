from authoring import exercise


def gen_e13(rng, i):
    n = rng.randint(2, 6)
    m = rng.randint(n - 1, 2 * n)
    rows = []
    for _ in range(m):
        a, b = rng.sample(range(1, n + 1), 2)
        rows.append(f"{a} {b} {rng.randint(1, 6)} {rng.randint(1, 4)} {rng.randint(0, 6)}\n")
    return f"{n} {m}\n" + "".join(rows)


exercise(
    id="B06-E13", slot="checkpoint", title="Island hopping by drawbridge", family="b06-periodic-openings", skill="dijkstra", level=1720, minutes=35,
    statement="""
    Islands 1 to `n` are joined by drawbridges that can be used in both directions. Bridge `i` repeats the same cycle from minute 0 on: its deck is down for `d_i` minutes, then up for `u_i` minutes, then down again, and so on. So the deck is down at minute `t` when `t mod (d_i + u_i) < d_i`.

    You may step onto a bridge at any whole minute at which its deck is down. The crossing takes `c_i` minutes and is never interrupted. You may wait on an island as long as you like. You start on island 1 at minute 0. When can you be on island `n` at the earliest?
    """,
    input="First line `n` and `m`. Then `m` lines `a b c d u`.",
    output="The earliest minute, or `-1` if island `n` cannot be reached.",
    constraints="2 ≤ n ≤ 10^5, 1 ≤ m ≤ 2·10^5, 1 ≤ c, d ≤ 10^9, 0 ≤ u ≤ 10^9, a ≠ b",
    samples=["3 3\n1 2 3 1 4\n2 3 2 2 5\n1 3 12 9 0\n", "3 1\n1 2 1 1 1\n"],
    tests=["2 1\n1 2 5 1 0\n", "3 2\n1 2 2 5 5\n2 3 1 2 3\n", "3 2\n1 2 3 5 5\n2 3 1 3 3\n", "3 2\n1 2 5 5 5\n2 3 1 5 5\n", "4 4\n1 2 1 1 0\n2 4 1 1 9\n1 3 4 1 0\n3 4 1 1 2\n",
           "3 2\n1 2 1000000000 1 1000000000\n2 3 1000000000 1 1000000000\n"],
    gen=gen_e13, n=14,
    solution="""
    import sys, heapq

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        for j in range(2, 2 + 5 * m, 5):
            a, b, c, d, u = data[j:j + 5]
            adj[a].append((b, c, d, d + u))
            adj[b].append((a, c, d, d + u))
        far = float("inf")
        seen = [far] * (n + 1)
        seen[1] = 0
        heap = [(0, 1)]
        while heap:
            t, v = heapq.heappop(heap)
            if t > seen[v]:
                continue
            if v == n:
                break
            for w, c, down, cycle in adj[v]:
                phase = t % cycle
                go = t if phase < down else t + cycle - phase
                if go + c < seen[w]:
                    seen[w] = go + c
                    heapq.heappush(heap, (go + c, w))
        print(seen[n] if seen[n] < far else -1)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    br = [data[j:j + 5] for j in range(2, 2 + 5 * m, 5)]
    reach, grew = {1}, True
    while grew:
        grew = False
        for a, b, *_ in br:
            if (a in reach) != (b in reach):
                reach |= {a, b}
                grew = True
    if n not in reach:
        print(-1)
    elif max(data) > 10 ** 6:
        # Too long to simulate: relax plain arrival times until nothing changes.
        at = {1: 0}
        for _ in range(n):
            for a, b, c, d, u in br:
                for x, y in ((a, b), (b, a)):
                    if x in at:
                        t = at[x]
                        while t % (d + u) >= d:
                            t += d + u - t % (d + u)
                        at[y] = min(at.get(y, t + c), t + c)
        print(at[n])
    else:
        arrivals = {0: {1}}
        here, t = set(), 0
        while n not in here:
            here |= arrivals.pop(t, set())
            for a, b, c, d, u in br:
                if t % (d + u) < d:
                    for x, y in ((a, b), (b, a)):
                        if x in here and y not in here:
                            arrivals.setdefault(t + c, set()).add(y)
            if n in here:
                break
            t += 1
        print(t)
    """,
    wrong=[("adds the full closing time whenever a bridge can be closed", """
    import sys, heapq
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    adj = [[] for _ in range(n + 1)]
    for j in range(2, 2 + 5 * m, 5):
        a, b, c, d, u = data[j:j + 5]
        adj[a].append((b, c, d, u)); adj[b].append((a, c, d, u))
    seen = {1: 0}
    heap = [(0, 1)]
    while heap:
        t, v = heapq.heappop(heap)
        if t > seen[v]:
            continue
        for w, c, d, u in adj[v]:
            go = t if t % (d + u) < d else t + u
            if go + c < seen.get(w, 10 ** 30):
                seen[w] = go + c
                heapq.heappush(heap, (go + c, w))
    print(seen.get(n, -1))
    """), ("still steps on at the minute when the deck goes up", """
    import sys, heapq
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    adj = [[] for _ in range(n + 1)]
    for j in range(2, 2 + 5 * m, 5):
        a, b, c, d, u = data[j:j + 5]
        adj[a].append((b, c, d, d + u)); adj[b].append((a, c, d, d + u))
    seen = {1: 0}
    heap = [(0, 1)]
    while heap:
        t, v = heapq.heappop(heap)
        if t > seen[v]:
            continue
        for w, c, d, k in adj[v]:
            go = t if t % k <= d else t + k - t % k
            if go + c < seen.get(w, 10 ** 30):
                seen[w] = go + c
                heapq.heappush(heap, (go + c, w))
    print(seen.get(n, -1))
    """)],
    hints=[
        "For one bridge and one arrival minute t, can you compute the first minute at which you may step on?",
        "A bridge is down for 2 minutes and up for 3. You arrive at minute 4. The phase is 4, so you wait until minute 5. Arriving at minute 5 also lets you start at 5.",
        "Compare two arrival times t1 ≤ t2 at the same bridge. Can the later arrival ever leave earlier? If not, being early is never a disadvantage.",
        "Since earlier is never worse, one number per island is enough: its earliest arrival. Settle the islands in that order with a heap.",
        "Pop (t, v). For each bridge: phase = t mod cycle. If phase < d go at t, otherwise at t + cycle − phase. Offer go + c to the other end.",
        "The new line compared with fixed road times is `go = t if phase < down else t + cycle - phase`.",
    ],
    proof="Let f(t) be the arrival over one bridge when you reach it at minute t. The first minute ≥ t with the deck down does not decrease when t grows, so f is nondecreasing, and f(t) ≥ t + c > t. So arriving earlier is never worse, and waiting is already contained in f. Settle islands by earliest arrival: when island v is popped at t, any other way to v leaves the settled part through an island reached at t or later, and each further bridge only adds time. So t is final. Without a chain of bridges to island n its label stays infinite.",
    complexity="O((n + m) log m) time and O(n + m) memory. Times stay below about 2·10^14.",
    failure="Fixing one waiting time per bridge before the search starts. The wait depends on the minute of arrival, so it must be computed when the island is settled.",
    transfer_q="A bridge now collapses if you are still on it when the deck goes up, so the whole crossing must fit into one down phase. Is earliest arrival still never a disadvantage?",
)


def gen_e14(rng, i):
    n = rng.randint(3, 12) if i < 11 else 70
    top = max(1, [n, 3, 5, n][i % 4])
    return f"{n}\n{' '.join(str(rng.randint(1, min(n, top))) for _ in range(n))}\n"


exercise(
    id="B06-E14", slot="checkpoint", title="Three steps up", family="b06-rising-triples", skill="fenwick", level=1730, minutes=32,
    statement="""
    A hiker noted a height class from 1 to `n` on each of `n` days. A *climb* is a choice of three days, not necessarily next to each other, such that the class on the second day is higher than on the first, and the class on the third day is higher than on the second.

    Count the climbs. Two climbs are different if they use different days, even when the classes are the same.
    """,
    input="First line `n`. Second line: `n` integers `h_1 … h_n` in order of the days.",
    output="The number of climbs.",
    constraints="1 ≤ n ≤ 2·10^5, 1 ≤ h_i ≤ n",
    samples=["5\n1 3 2 4 5\n", "4\n2 2 2 2\n"],
    tests=["1\n1\n", "2\n1 2\n", "3\n1 2 3\n", "3\n3 2 1\n", "5\n1 1 2 2 3\n", "6\n1 2 3 1 2 3\n", "7\n4 1 5 2 6 3 7\n"],
    gen=gen_e14, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, h = data[0], data[1:]
        ones = [0] * (n + 1)
        pairs = [0] * (n + 1)
        total = 0
        for x in h:
            smaller = ending = 0
            i = x - 1
            while i > 0:
                smaller += ones[i]
                ending += pairs[i]
                i -= i & -i
            total += ending
            i = x
            while i <= n:
                ones[i] += 1
                pairs[i] += smaller
                i += i & -i
        print(total)

    main()
    """,
    oracle="""
    from itertools import combinations
    n = int(input())
    h = list(map(int, input().split()))
    print(sum(a < b < c for a, b, c in combinations(h, 3)))
    """,
    wrong=[("accepts equal classes as a step up", """
    n = int(input())
    h = list(map(int, input().split()))
    print(sum(sum(h[i] <= h[j] for i in range(j)) * sum(h[k] >= h[j] for k in range(j + 1, n)) for j in range(n)))
    """), ("remembers each class only once", """
    n = int(input())
    h = list(map(int, input().split()))
    total = 0
    for j in range(n):
        low = {x for x in h[:j] if x < h[j]}
        high = {x for x in h[j + 1:] if x > h[j]}
        total += len(low) * len(high)
    print(total)
    """), ("looks only at neighbouring days", """
    n = int(input())
    h = list(map(int, input().split()))
    print(sum(h[i] < h[i + 1] < h[i + 2] for i in range(n - 2)))
    """)],
    hints=[
        "Fix the middle day of a climb. What do you need to count on its left and on its right?",
        "For 1 3 2 4 5 and the middle day with class 4: three smaller classes before it and one larger after it. That gives 3 climbs.",
        "While reading days from left to right, you need \"how many earlier days have a class below x\", with new days arriving all the time.",
        "The classes are at most n, so use them as positions. A structure with point updates and prefix sums over classes answers each question in O(log n).",
        "Keep two such structures. The first counts days per class. The second holds, per class, the number of rising pairs that end there. For each day x: read both below x, add to the total, then update both at x.",
        "For class x: `smaller` = first.prefix(x − 1), `ending` = second.prefix(x − 1). Then total += ending, first.add(x, 1), second.add(x, smaller).",
    ],
    proof="Process the days in order. Before day j the first structure holds, for each class, the number of earlier days with that class. The second holds the number of rising pairs whose later day has that class. For class x, the prefix below x of the first gives the rising pairs that end on day j, and the prefix below x of the second gives the climbs that end on day j. Both structures are then updated, so the claims hold for the next day. Each climb is counted once, at its last day. Using x − 1 excludes equal classes.",
    complexity="O(n log n) time and O(n) memory. The count reaches about 1.3·10^15, so 64-bit integers are needed in C++ and Rust.",
    failure="Updating the structures before reading them, or reading up to x instead of x − 1. Both let equal classes or the day itself slip in.",
    transfer_q="How would you count rising choices of k days for k up to 10? What does the cost become?",
)


def gen_e15(rng, i):
    n = rng.randint(2, 7) if i < 10 else 40
    pairs = [(a, b) for a in range(1, n + 1) for b in range(a + 1, n + 1)]
    rng.shuffle(pairs)
    m = min(len(pairs), rng.randint(1, 2 * n))
    q = rng.randint(1, m)
    order = rng.sample(range(1, m + 1), q)
    return f"{n} {m} {q}\n" + "".join(f"{a} {b}\n" for a, b in pairs[:m]) + " ".join(map(str, order)) + "\n"


exercise(
    id="B06-E15", slot="checkpoint", title="Roads closing for winter", family="b06-pairs-after-closures", skill="dsu-mst", level=1710, minutes=32,
    statement="""
    A mountain region has `n` villages and `m` two-way roads, numbered 1 to `m`. Snow closes `q` different roads, one after the other. Closed roads stay closed.

    After each closure, report how many pairs of villages can still visit each other, possibly through other villages. A pair is counted once, and a village is not paired with itself.
    """,
    input="First line `n m q`. Then `m` lines `a b`. The last line lists the `q` road numbers in closing order.",
    output="`q` lines: the number of connected pairs after each closure.",
    constraints="1 ≤ n ≤ 2·10^5, 1 ≤ q ≤ m ≤ 2·10^5, a ≠ b",
    samples=["4 4 3\n1 2\n2 3\n3 1\n3 4\n2 4 1\n"],
    tests=["2 1 1\n1 2\n1\n", "2 2 2\n1 2\n2 1\n1 2\n", "5 4 1\n1 2\n2 3\n3 4\n4 5\n3\n", "5 4 4\n1 2\n2 3\n3 4\n4 5\n2 4 1 3\n", "6 3 1\n1 2\n3 4\n5 6\n2\n"],
    gen=gen_e15, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m, q = data[0], data[1], data[2]
        roads = data[3:3 + 2 * m]
        closing = data[3 + 2 * m:3 + 2 * m + q]
        parent = list(range(n + 1))
        size = [1] * (n + 1)

        def join(j):
            a, b = roads[2 * j - 2], roads[2 * j - 1]
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            while parent[b] != b:
                parent[b] = parent[parent[b]]
                b = parent[b]
            if a == b:
                return 0
            if size[a] < size[b]:
                a, b = b, a
            gained = size[a] * size[b]
            parent[b] = a
            size[a] += size[b]
            return gained

        closed = [False] * (m + 1)
        for j in closing:
            closed[j] = True
        pairs = 0
        for j in range(1, m + 1):
            if not closed[j]:
                pairs += join(j)
        answer = []
        for j in reversed(closing):
            answer.append(pairs)
            pairs += join(j)
        print("\\n".join(map(str, reversed(answer))))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, q = data[:3]
    roads = {j: (data[1 + 2 * j], data[2 + 2 * j]) for j in range(1, m + 1)}
    for j in data[3 + 2 * m:]:
        del roads[j]
        near = {v: set() for v in range(1, n + 1)}
        for a, b in roads.values():
            near[a].add(b)
            near[b].add(a)
        connected = 0
        for s in near:
            seen, todo = {s}, [s]
            while todo:
                for w in near[todo.pop()] - seen:
                    seen.add(w)
                    todo.append(w)
            connected += len(seen) - 1
        print(connected // 2)
    """,
    wrong=[("starts from an empty map and forgets the roads that never close", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, q = data[:3]
    roads = data[3:3 + 2 * m]
    closing = data[3 + 2 * m:]
    parent, size = list(range(n + 1)), [1] * (n + 1)
    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    pairs, answer = 0, []
    for j in reversed(closing):
        answer.append(pairs)
        a, b = find(roads[2 * j - 2]), find(roads[2 * j - 1])
        if a != b:
            pairs += size[a] * size[b]
            parent[b] = a
            size[a] += size[b]
    print("\\n".join(map(str, reversed(answer))))
    """), ("reports the state before each closure", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, q = data[:3]
    roads = data[3:3 + 2 * m]
    closing = data[3 + 2 * m:]
    parent, size = list(range(n + 1)), [1] * (n + 1)
    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    def join(j):
        a, b = find(roads[2 * j - 2]), find(roads[2 * j - 1])
        if a == b:
            return 0
        gained = size[a] * size[b]
        parent[b] = a
        size[a] += size[b]
        return gained
    pairs = sum(join(j) for j in range(1, m + 1) if j not in set(closing))
    answer = []
    for j in reversed(closing):
        pairs += join(j)
        answer.append(pairs)
    print("\\n".join(map(str, reversed(answer))))
    """)],
    hints=[
        "How many pairs are connected inside one group of s villages? What happens to the total when one group splits?",
        "In the sample, the state after the last closure is easy to describe. How does the state before that closure differ from it?",
        "Splitting a group is hard to track. Merging two groups of sizes x and y is easy: exactly x · y new pairs appear.",
        "The whole closing order is known in advance. A structure that can only merge is enough if you choose the direction of time.",
        "Join all roads that never close and count the pairs. Then go through the closures from last to first: write down the current count, then reopen that road.",
        "In the backward loop the order is `answer.append(pairs)` and then `pairs += join(j)`. Reverse the answers at the end.",
    ],
    proof="After all closures, exactly the roads that never close remain. Their groups and the pair count are built directly. Going backwards, the state after closure j differs from the state after closure j − 1 only by road j. Before reopening road j the program records the count, which is the required answer for j. Reopening joins two groups of sizes x and y, or does nothing if the ends already share a group. The only new pairs have one village in each group, which is x · y. So the count stays exact in every step.",
    complexity="O((n + m) · α(n)) time and O(n + m) memory. The count reaches 2·10^10, which needs 64 bits.",
    failure="Recomputing the groups after each closure. That is correct, but with 2·10^5 closures it needs about 8·10^10 steps.",
    transfer_q="Some closed roads reopen later in the same list. Why does going backwards no longer turn everything into merges?",
)


def gen_e16(rng, i):
    top = [6, 9, 12, 20, 40, 90, 10, 15][i % 8]
    rows = []
    for _ in range(10):
        n = rng.randint(2, top)
        rows.append(f"{n} {rng.randint(0, min(n, n // 2 + 1))}")
    return f"{len(rows)}\n" + "\n".join(rows) + "\n"


exercise(
    id="B06-E16", slot="checkpoint", title="Shy guests at a round table", family="b06-circular-gaps", skill="combinatorics-mod", level=1760, minutes=35,
    statement="""
    A round table has `n` numbered chairs, so chair `n` is next to chair 1. The host reserves `k` chairs for guests who do not want a neighbour: no two reserved chairs may be next to each other. The guests themselves are not distinguished. Only the set of reserved chairs counts.

    For each of `q` tables, count the possible sets of reserved chairs modulo 1,000,000,007.
    """,
    input="First line `q`. Then `q` lines `n k`.",
    output="One line per table: the count modulo 1,000,000,007.",
    constraints="1 ≤ q ≤ 10^5, 2 ≤ n ≤ 10^6, 0 ≤ k ≤ n",
    samples=["4\n5 2\n4 2\n6 0\n3 2\n"],
    tests=["3\n2 0\n2 1\n2 2\n", "3\n3 0\n3 1\n3 3\n", "3\n6 3\n7 3\n8 4\n", "2\n60 25\n61 30\n", "2\n100 1\n100 51\n"],
    gen=gen_e16, n=10,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        mod = 1_000_000_007
        top = max(data[1::2])
        fact = [1] * (top + 1)
        for i in range(1, top + 1):
            fact[i] = fact[i - 1] * i % mod
        inv = [1] * (top + 1)
        inv[top] = pow(fact[top], mod - 2, mod)
        for i in range(top, 0, -1):
            inv[i - 1] = inv[i] * i % mod

        def choose(a, b):
            if b < 0 or b > a:
                return 0
            return fact[a] * inv[b] % mod * inv[a - b] % mod

        out = []
        for j in range(1, 1 + 2 * data[0], 2):
            n, k = data[j], data[j + 1]
            if k == 0:
                out.append(1)
            else:
                out.append((choose(n - k, k) + choose(n - k - 1, k - 1)) % mod)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    for j in range(1, 1 + 2 * data[0], 2):
        n, k = data[j], data[j + 1]
        total = 0
        for first in (0, 1):
            # state: (last chair taken, number taken) -> ways
            state = {(first, first): 1}
            for chair in range(2, n + 1):
                nxt = {}
                for (last, used), ways in state.items():
                    nxt[0, used] = nxt.get((0, used), 0) + ways
                    if not last and not (chair == n and first):
                        nxt[1, used + 1] = nxt.get((1, used + 1), 0) + ways
                state = nxt
            total += sum(ways for (last, used), ways in state.items() if used == k)
        print(total % 1_000_000_007)
    """,
    wrong=[("treats the table as a straight row", """
    from math import comb
    for _ in range(int(input())):
        n, k = map(int, input().split())
        print(comb(n - k + 1, k) % 1_000_000_007)
    """), ("counts only the sets in which chair 1 stays free", """
    from math import comb
    for _ in range(int(input())):
        n, k = map(int, input().split())
        print((comb(n - k, k) if n > k else 0) % 1_000_000_007)
    """)],
    hints=[
        "First solve the same question for a straight row of n chairs. What changes when the two ends touch?",
        "Four chairs in a circle, two reserved: only {1, 3} and {2, 4}. In a row {1, 4} would also be allowed.",
        "Split the sets into two groups: those that reserve chair 1 and those that do not. In each group the rest is a straight row.",
        "For a row of a chairs with b reserved and no neighbours, place the a − b free chairs first. The reserved ones go into different gaps, and there are a − b + 1 gaps.",
        "Chair 1 free: a row of n − 1 chairs with k reserved. Chair 1 reserved: chairs 2 and n must be free, so a row of n − 3 chairs with k − 1 reserved. Add both and treat k = 0 separately.",
        "The two terms simplify to `choose(n - k, k)` and `choose(n - k - 1, k - 1)`. `choose` must return 0 outside its range.",
    ],
    proof="In a row of a chairs with b reserved, put down the a − b free chairs. The reserved chairs must go into different gaps among a − b + 1, so there are C(a − b + 1, b) sets. In the circle, sets without chair 1 are the row sets of chairs 2 to n, which gives C(n − k, k). Sets with chair 1 exclude chairs 2 and n and leave k − 1 reserved chairs in a row of n − 3, which gives C(n − k − 1, k − 1). The cases are disjoint and cover everything. For n = 2 and k = 1 the formula gives 1 + 1 = 2, which is right. For k = 0 only the empty set counts.",
    complexity="O(N + q) time with N the largest n, and O(N) memory.",
    failure="Using the row formula. It also counts sets that reserve both chair 1 and chair n.",
    transfer_q="The guests now want at least two free chairs between them. Which two row problems do you get when you split by chair 1?",
)


def gen_e17(rng, i):
    n = rng.randint(1, 7)
    a, b = rng.randint(1, 14), rng.randint(1, 14)
    return f"{n} {a} {b}\n" + "".join(f"{rng.randint(1, 9)} {rng.randint(0, 15)}\n" for _ in range(n))


exercise(
    id="B06-E17", slot="checkpoint", title="Two vans, one warehouse", family="b06-two-bin-loading", skill="knapsack", level=1740, minutes=32,
    statement="""
    A warehouse closes tonight. Two vans are waiting. The first can carry `A` kilograms and the second `B` kilograms. There are `n` crates. Crate `i` weighs `w_i` kilograms and is worth `v_i` euros. A crate goes into the first van, into the second van, or stays behind. It cannot be split.

    What is the largest total worth that can be driven away?
    """,
    input="First line `n A B`. Then `n` lines `w_i v_i`.",
    output="The largest total worth.",
    constraints="1 ≤ n ≤ 60, 1 ≤ A, B ≤ 120, 1 ≤ w_i ≤ 120, 0 ≤ v_i ≤ 10^9",
    samples=["4 5 5\n3 5\n3 5\n2 4\n2 1\n", "2 3 3\n5 10\n4 9\n"],
    tests=["1 1 1\n1 7\n", "1 1 5\n4 7\n", "3 4 6\n4 10\n3 9\n3 9\n", "3 5 5\n4 8\n4 8\n2 7\n", "2 4 4\n2 1000000000\n2 1000000000\n", "5 6 7\n3 6\n4 7\n2 4\n5 9\n1 1\n"],
    gen=gen_e17, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, cap_a, cap_b = data[:3]
        best = [[0] * (cap_b + 1) for _ in range(cap_a + 1)]
        for i in range(n):
            w, v = data[3 + 2 * i], data[4 + 2 * i]
            for a in range(cap_a, -1, -1):
                row = best[a]
                other = best[a - w] if a >= w else None
                for b in range(cap_b, -1, -1):
                    top = row[b]
                    if b >= w and row[b - w] + v > top:
                        top = row[b - w] + v
                    if other is not None and other[b] + v > top:
                        top = other[b] + v
                    row[b] = top
        print(best[cap_a][cap_b])

    main()
    """,
    oracle="""
    import sys
    from itertools import product
    data = list(map(int, sys.stdin.read().split()))
    n, cap_a, cap_b = data[:3]
    w, v = data[3::2], data[4::2]
    best = 0
    for plan in product((0, 1, 2), repeat=n):
        load = [0, 0, 0]
        for i, place in enumerate(plan):
            load[place] += w[i]
        if load[1] <= cap_a and load[2] <= cap_b:
            best = max(best, sum(v[i] for i in range(n) if plan[i]))
    print(best)
    """,
    wrong=[("treats the vans as one big van", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, a, b = data[:3]
    cap = a + b
    best = [0] * (cap + 1)
    for i in range(n):
        w, v = data[3 + 2 * i], data[4 + 2 * i]
        for c in range(cap, w - 1, -1):
            best[c] = max(best[c], best[c - w] + v)
    print(best[cap])
    """), ("fills the first van as well as possible, then the second", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, a, b = data[:3]
    items = [(data[3 + 2 * i], data[4 + 2 * i]) for i in range(n)]
    total = 0
    for cap in (a, b):
        best = [(0, ())] * (cap + 1)
        for i, (w, v) in enumerate(items):
            for c in range(cap, w - 1, -1):
                worth, used = best[c - w]
                if worth + v > best[c][0]:
                    best[c] = (worth + v, used + (i,))
        total += best[cap][0]
        items = [x for i, x in enumerate(items) if i not in best[cap][1]]
    print(total)
    """)],
    hints=[
        "For one crate there are three possible decisions. What do you have to know about the vans to judge them?",
        "Two crates of 5 and 4 kilograms and two vans of 3 kilograms. The total capacity is 6, yet nothing fits.",
        "The free space of *both* vans matters. One number, such as the total free space, loses information.",
        "Use a table over pairs (a, b): the best worth when the first van may carry a and the second b, for the crates seen so far.",
        "For each crate, for a and b from high to low: the new value is the best of best[a][b], best[a − w][b] + v and best[a][b − w] + v, each only if the index exists.",
        "Go downwards in both directions, so that `best[a - w][b]` and `best[a][b - w]` still describe the earlier crates only.",
    ],
    proof="Let best[a][b] be the largest worth from the crates seen so far with loads at most a and b. A new crate stays, goes into the first van or goes into the second. The remaining crates then have limits (a, b), (a − w, b) or (a, b − w), and each case is optimal by assumption. The three cases cover all plans. Both loops run downwards, so all entries read still belong to the state before this crate, and no crate is loaded twice. After the last crate best[A][B] is the answer.",
    complexity="O(n · A · B) time, about 8.8·10^5 steps at the limits, and O(A · B) memory.",
    failure="Loading the first van optimally and then the second. The best first load can use exactly the small crates that the second van needs.",
    transfer_q="There are now ten vans that all carry the same weight, and only 15 crates. Which state would you use instead of ten capacities?",
)


def gen_e18(rng, i):
    n = rng.randint(1, 8) if i < 11 else 40
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    rows = []
    for _ in range(rng.randint(0, 2 * n) if n > 1 else 0):
        a, b = sorted(rng.sample(range(n), 2))
        rows.append(f"{perm[a]} {perm[b]}\n")
    return f"{n} {len(rows)}\n{' '.join(str(rng.randint(1, 4)) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B06-E18", slot="checkpoint", title="Which delays hurt", family="b06-critical-steps", skill="topological-dp", level=1750, minutes=35,
    statement="""
    A bridge is built in `n` stages. Stage `i` takes `t_i` days. A rule `a b` says that stage `a` must be finished before stage `b` starts. The rules never contradict each other. Any number of stages can run at the same time, and each one starts as early as possible.

    A stage is *tight* if the whole project would finish later whenever this stage alone took one day longer. Print the length of the project and all tight stages.
    """,
    input="First line `n` and `m`. Second line `t_1 … t_n`. Then `m` lines `a b`.",
    output="First line: the length of the project in days. Second line: the numbers of the tight stages in increasing order.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ m ≤ 2·10^5, 1 ≤ t_i ≤ 10^9. Following the rules never leads back to the same stage.",
    samples=["5 4\n3 2 4 1 2\n1 3\n2 3\n2 4\n3 5\n"],
    tests=["1 0\n4\n", "3 0\n5 5 2\n", "4 4\n1 2 2 1\n1 2\n1 3\n2 4\n3 4\n", "4 3\n1 1 1 9\n1 2\n2 3\n1 4\n", "3 2\n2 3 4\n3 2\n2 1\n", "4 2\n5 5 5 5\n4 1\n3 2\n"],
    gen=gen_e18, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        t = [0] + data[2:2 + n]
        out = [[] for _ in range(n + 1)]
        waiting = [0] * (n + 1)
        for j in range(2 + n, 2 + n + 2 * m, 2):
            out[data[j]].append(data[j + 1])
            waiting[data[j + 1]] += 1
        order = [v for v in range(1, n + 1) if waiting[v] == 0]
        before = [0] * (n + 1)
        for v in order:
            end = before[v] + t[v]
            for w in out[v]:
                if end > before[w]:
                    before[w] = end
                waiting[w] -= 1
                if waiting[w] == 0:
                    order.append(w)
        after = [0] * (n + 1)
        for v in reversed(order):
            longest = 0
            for w in out[v]:
                if after[w] > longest:
                    longest = after[w]
            after[v] = longest + t[v]
        length = max(before[v] + after[v] for v in range(1, n + 1))
        print(length)
        print(*[v for v in range(1, n + 1) if before[v] + after[v] == length])

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    t = [0] + data[2:2 + n]
    rules = [(data[j], data[j + 1]) for j in range(2 + n, 2 + n + 2 * m, 2)]

    def length():
        end = t[:]
        moved = True
        while moved:
            moved = False
            for a, b in rules:
                if end[a] + t[b] > end[b]:
                    end[b] = end[a] + t[b]
                    moved = True
        return max(end)

    normal = length()
    tight = []
    for v in range(1, n + 1):
        t[v] += 1
        if length() > normal:
            tight.append(v)
        t[v] -= 1
    print(normal)
    print(*tight)
    """,
    wrong=[("lists only one longest chain", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    t = [0] + data[2:2 + n]
    rules = [(data[j], data[j + 1]) for j in range(2 + n, 2 + n + 2 * m, 2)]
    end, prev = t[:], [0] * (n + 1)
    for _ in range(n):
        for a, b in rules:
            if end[a] + t[b] > end[b]:
                end[b] = end[a] + t[b]
                prev[b] = a
    v = max(range(1, n + 1), key=lambda x: end[x])
    total, chain = end[v], []
    while v:
        chain.append(v)
        v = prev[v]
    print(total)
    print(*sorted(chain))
    """), ("lists every stage that some other stage waits for at once", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    t = [0] + data[2:2 + n]
    rules = [(data[j], data[j + 1]) for j in range(2 + n, 2 + n + 2 * m, 2)]
    end = t[:]
    for _ in range(n):
        for a, b in rules:
            end[b] = max(end[b], end[a] + t[b])
    total = max(end)
    tight = {v for v in range(1, n + 1) if end[v] == total}
    tight |= {a for a, b in rules if end[a] + t[b] == end[b]}
    print(total)
    print(*sorted(tight))
    """)],
    hints=[
        "Which chains of stages decide the length of the project? What do you know about a stage that lies on such a chain?",
        "Two independent stages take 5 days each. If either one takes 6, the project takes 6. So both are tight. There are two longest chains, and following only one of them misses a stage.",
        "For a stage v, look at the longest chain that contains v. How do you compare its length with the project length?",
        "Split that chain at v: the longest work that must happen before v, the time of v, and the longest work that must follow it.",
        "Compute an order in which all rules point forwards. Forward pass: before[v]. Backward pass: after[v], including t[v]. The project length is the maximum of before[v] + after[v]. Tight stages reach that maximum.",
        "The backward pass is `after[v] = t[v] + max(after[w] for w in out[v])`, with 0 if nothing follows, over the reversed order.",
    ],
    proof="With unlimited helpers the project length is the largest total time of a chain of rules. The longest chain through v has length before[v] + after[v], where before[v] is the largest total of a chain that ends just before v, and after[v] the largest total of a chain that starts with v. Both are computed in an order where all needed values are final. If v lies on a chain of maximal length, one more day for v makes that chain and the project longer. If not, every chain through v is at least one day shorter than the maximum, because all times are whole numbers, so one extra day changes nothing. So the tight stages are exactly those with before[v] + after[v] equal to the length.",
    complexity="O(n + m) time and memory. Totals reach 2·10^14.",
    failure="Following one longest chain backwards. When several chains have the maximal length, the stages on the others are missed.",
    transfer_q="You may shorten exactly one stage by one day. Which stages would make the whole project shorter? Is being tight enough?",
)


def gen_e19(rng, i):
    k = rng.randint(1, 4)
    low = [2, 3, 5, 4][i % 4]
    coins = rng.sample(range(low, low + 14), k)
    return f"{k} {rng.randint(1, 160)}\n{' '.join(map(str, coins))}\n"


exercise(
    id="B06-E19", slot="transfer", title="Exact fares only", family="b06-residue-distances", skill="dijkstra", level=1790, minutes=45,
    statement="""
    A ticket machine accepts `k` kinds of tokens, worth `v_1 … v_k` cents. You own as many tokens of each kind as you like. The machine gives no change, so a fare can be paid only if some collection of tokens adds up to it exactly. A fare of 0 cents is paid with no tokens.

    How many of the fares 0, 1, 2, …, `T` can be paid?
    """,
    input="First line `k` and `T`. Second line `v_1 … v_k`.",
    output="The number of payable fares from 0 to `T`.",
    constraints="1 ≤ k ≤ 10, 0 ≤ T ≤ 10^15, 1 ≤ v_i ≤ 10^9. The smallest token is worth at most 2·10^4 cents.",
    samples=["2 12\n5 3\n", "1 10\n4\n"],
    tests=["1 0\n7\n", "2 5\n6 9\n", "2 50\n6 9\n", "3 43\n6 9 20\n", "3 100\n1 5 9\n", "3 30\n7 7 14\n", "2 1000000000000000\n4 6\n", "2 1000000000000000\n3 1000000000\n"],
    gen=gen_e19, n=12,
    solution="""
    import sys, heapq

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        limit = data[1]
        coins = sorted(set(data[2:]))
        base = coins[0]
        far = float("inf")
        least = [far] * base
        least[0] = 0
        heap = [(0, 0)]
        while heap:
            total, r = heapq.heappop(heap)
            if total > least[r]:
                continue
            for c in coins[1:]:
                nxt = total + c
                s = nxt % base
                if nxt < least[s]:
                    least[s] = nxt
                    heapq.heappush(heap, (nxt, s))
        print(sum((limit - x) // base + 1 for x in least if x <= limit))

    main()
    """,
    oracle="""
    import sys
    from math import gcd
    data = list(map(int, sys.stdin.read().split()))
    limit, coins = data[1], sorted(set(data[2:]))
    if limit <= 5000:
        ok = [True] + [False] * limit
        for x in range(1, limit + 1):
            ok[x] = any(c <= x and ok[x - c] for c in coins)
        print(sum(ok))
    else:
        # Two kinds a, b: x = i*a + j*b with 0 <= j < a/g is unique, so sum over j.
        a, b = coins
        g = gcd(a, b)
        print(sum((limit - j * b) // a + 1 for j in range(a // g) if j * b <= limit))
    """,
    wrong=[("assumes every multiple of the common divisor can be paid", """
    import sys
    from math import gcd
    data = list(map(int, sys.stdin.read().split()))
    g = 0
    for c in data[2:]:
        g = gcd(g, c)
    print(data[1] // g + 1)
    """), ("adds up the multiples of each token and mixes nothing", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    limit, coins = data[1], data[2:]
    if limit > 10 ** 6:
        print(sum(limit // c for c in coins) + 1)
    else:
        print(len({x for c in coins for x in range(0, limit + 1, c)}))
    """)],
    hints=[
        "T is far too large for a table of all fares. If a fare x can be paid, which larger fares can certainly be paid as well?",
        "Tokens 3 and 5. Among the fares that leave remainder 1 when divided by 3, the smallest payable one is 10. Then 13, 16, 19 and so on work too.",
        "Group the fares by their remainder modulo the smallest token. Each group is described completely by its smallest payable fare.",
        "The remainders are at most 20,000 nodes. Adding a token moves from one remainder to another and costs its value. You want the cheapest way to reach every remainder.",
        "least[0] = 0. Settle remainders by smallest total. From total x with token c, try x + c for the remainder (x + c) mod base. Then add up (T − least[r]) // base + 1 over all r with least[r] ≤ T.",
        "`s = (total + c) % base`, and relax `least[s]` with `total + c`. The counting line is a sum over `least`.",
    ],
    proof="Let b be the smallest token. If x can be paid, so can x + b. So the payable fares with remainder r are exactly L(r), L(r) + b, L(r) + 2b, …, where L(r) is the smallest payable fare with that remainder, if there is one. Every collection of tokens without b corresponds to a walk from remainder 0 whose cost is the total value, and every such walk to a collection. Extra tokens b do not change the remainder and only raise the total. So L(r) is the cheapest walk cost to r, and all costs are positive, which makes settling by smallest total correct. Counting the terms up to T in each group gives the answer.",
    complexity="O(b · k · log(b · k)) time and O(b · k) memory for the heap, with b ≤ 2·10^4 the smallest token. T does not matter.",
    failure="Building a table up to T, or relying on the common divisor. With 3 and 5 the divisor is 1, but 1, 2, 4 and 7 cannot be paid.",
    transfer_q="Which fare is the largest one that can *not* be paid? When does it exist, and how do you read it from the same table?",
)


def gen_e20(rng, i):
    n = rng.randint(1, 9)
    top = [4, 9, 20][i % 3]
    return f"{n}\n" + "".join(f"{rng.randint(1, top)} {rng.randint(0, top)}\n" for _ in range(n))


exercise(
    id="B06-E20", slot="transfer", title="The repair queue", family="b06-weighted-completion-order", skill="exchange-argument", level=1720, minutes=30,
    statement="""
    A storm has stopped `n` machines at the same moment. There is one mechanic. Repairing machine `i` takes `t_i` minutes, and the mechanic works on one machine at a time without a break. Until its repair is *finished*, machine `i` loses `d_i` euros per minute.

    In which order should the machines be repaired? Print the least total loss.
    """,
    input="First line `n`. Then `n` lines `t_i d_i`.",
    output="The least total loss.",
    constraints="1 ≤ n ≤ 10^5, 1 ≤ t_i ≤ 10^4, 0 ≤ d_i ≤ 10^4",
    samples=["3\n4 5\n1 2\n3 1\n"],
    tests=["1\n5 0\n", "1\n3 7\n", "2\n1 1\n10 9\n", "2\n2 3\n10 11\n", "2\n1 1\n10 20\n", "3\n2 4\n1 2\n3 6\n", "3\n5 0\n1 0\n2 1\n", "4\n10000 10000\n9999 10000\n10000 9999\n1 1\n"],
    gen=gen_e20, n=14,
    solution="""
    import sys
    from functools import cmp_to_key

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        jobs = list(zip(data[1::2], data[2::2]))
        jobs.sort(key=cmp_to_key(lambda a, b: a[0] * b[1] - b[0] * a[1]))
        clock = loss = 0
        for t, d in jobs:
            clock += t
            loss += clock * d
        print(loss)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    t, d = data[1::2], data[2::2]
    best = [0] + [None] * ((1 << n) - 1)
    clock = [0] * (1 << n)
    for done in range(1, 1 << n):
        low = (done & -done).bit_length() - 1
        clock[done] = clock[done & (done - 1)] + t[low]
        best[done] = min(best[done ^ (1 << last)] + clock[done] * d[last]
                         for last in range(n) if done >> last & 1)
    print(best[-1])
    """,
    wrong=[("repairs the quickest machine first", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    clock = loss = 0
    for t, d in sorted(zip(data[1::2], data[2::2]), key=lambda j: (j[0], -j[1])):
        clock += t
        loss += clock * d
    print(loss)
    """), ("repairs the most expensive machine first", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    clock = loss = 0
    for t, d in sorted(zip(data[1::2], data[2::2]), key=lambda j: (-j[1], j[0])):
        clock += t
        loss += clock * d
    print(loss)
    """), ("sorts by the difference of time and loss", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    clock = loss = 0
    for t, d in sorted(zip(data[1::2], data[2::2]), key=lambda j: j[0] - j[1]):
        clock += t
        loss += clock * d
    print(loss)
    """)],
    hints=[
        "There are n! orders. If you swap only two machines that stand next to each other, whose finishing times change?",
        "Machines (10 minutes, 9 euros) and (1 minute, 1 euro). First order: 10·9 + 11·1 = 101. Second order: 1·1 + 11·9 = 100. The difference is one.",
        "Let a stand directly before b and start at time x. Write down the loss of both for \"a then b\" and for \"b then a\". Almost everything cancels.",
        "What remains is a comparison of two products. It tells you which of two neighbours should come first, so it can be used for sorting.",
        "a comes before b if t_a · d_b < t_b · d_a. Sort with this rule. Then walk through the order with a running clock and add clock · d.",
        "Compare with whole-number products, not with a division: d may be 0, and rounded quotients can order two close machines the wrong way.",
    ],
    proof="Take an order in which a stands directly before b, starting at time x. The loss of the two is (x + t_a)·d_a + (x + t_a + t_b)·d_b. After swapping it is (x + t_b)·d_b + (x + t_a + t_b)·d_a. The first minus the second is t_a·d_b − t_b·d_a. All other machines keep their finishing times. So if t_a·d_b > t_b·d_a, swapping improves the order. An order without any such neighbours is sorted by t/d, with d = 0 at the end, and all orders sorted this way have the same loss, because swapping equal neighbours changes nothing. An optimal order exists and cannot be improved, so the sorted order is optimal.",
    complexity="O(n log n) time and O(n) memory. The loss reaches about 5·10^17, which fits a signed 64-bit integer.",
    failure="Sorting by time alone or by loss alone. Each ignores half of the comparison t_a · d_b against t_b · d_a.",
    transfer_q="Machine 1 must be repaired before machine 2, whatever they cost. Does sorting by the same rule and then fixing this pair still give an optimal order?",
    cpp="""
    #include <algorithm>
    #include <iostream>
    #include <vector>
    using namespace std;
    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        int n;
        cin >> n;
        vector<pair<long long, long long>> jobs(n);
        for (auto& [t, d] : jobs) cin >> t >> d;
        // Strict comparison: returning true for equal products would break std::sort.
        sort(jobs.begin(), jobs.end(), [](const auto& a, const auto& b) {
            return a.first * b.second < b.first * a.second;
        });
        long long clock = 0, loss = 0;
        for (const auto& [t, d] : jobs) {
            clock += t;
            loss += clock * d;
        }
        cout << loss << '\\n';
    }
    """,
    rust="""
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut it = text.split_ascii_whitespace().map(|x| x.parse::<u64>().expect("number"));
        let n = it.next().expect("n") as usize;
        let mut jobs: Vec<(u64, u64)> = Vec::with_capacity(n);
        for _ in 0..n {
            let t = it.next().expect("time");
            let d = it.next().expect("loss");
            jobs.push((t, d));
        }
        jobs.sort_by(|a, b| (a.0 * b.1).cmp(&(b.0 * a.1)));
        let (mut clock, mut loss) = (0_u64, 0_u64);
        for (t, d) in jobs {
            clock += t;
            loss += clock * d;
        }
        println!("{loss}");
    }
    """,
)


def gen_e21(rng, i):
    n = [1, 2, 4, 5, 6, 7, 8, 9, 10, 10, 9, 8][i % 12]
    rows = [(rng.randint(max(1, v - 4), v - 1), v, rng.randint(0, 6)) for v in range(2, n + 1)]
    k = rng.randint(1, min(n, 6))
    marked = rng.sample(range(1, n + 1), k)
    return f"{n} {k}\n{' '.join(map(str, marked))}\n" + "".join(f"{b} {a} {c}\n" if rng.random() < .5 else f"{a} {b} {c}\n" for a, b, c in rows)


exercise(
    id="B06-E21", slot="transfer", title="The last letter ends the shift", family="b06-collect-and-stop", skill="tree-traversal", level=1790, minutes=42,
    statement="""
    In a valley, `n` hamlets are joined by `n − 1` two-way paths, and every hamlet can be reached from every other. A postal worker has letters for `k` different hamlets. A colleague drops the worker off at any hamlet the worker likes, and the shift ends right after the last letter is delivered, wherever that is.

    How many metres must the worker walk at least?
    """,
    input="First line `n` and `k`. Second line: the `k` hamlets with letters. Then `n − 1` lines `a b c`: a path of `c` metres.",
    output="The least walking distance.",
    constraints="1 ≤ k ≤ n ≤ 2·10^5, 0 ≤ c ≤ 10^9",
    samples=["6 3\n2 5 6\n1 2 3\n1 3 4\n3 4 1\n3 5 2\n3 6 5\n"],
    tests=["1 1\n1\n", "4 1\n3\n1 2 5\n2 3 5\n3 4 5\n", "3 2\n1 3\n1 2 4\n2 3 6\n", "5 4\n2 3 4 5\n1 2 1\n1 3 2\n1 4 3\n1 5 4\n", "5 2\n2 3\n1 2 1\n1 3 1\n1 4 100\n1 5 100\n", "4 4\n1 2 3 4\n1 2 0\n2 3 7\n2 4 0\n"],
    gen=gen_e21, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        letters = data[2:2 + k]
        adj = [[] for _ in range(n + 1)]
        for j in range(2 + k, 2 + k + 3 * (n - 1), 3):
            a, b, c = data[j], data[j + 1], data[j + 2]
            adj[a].append((b, c))
            adj[b].append((a, c))

        def sweep(start):
            dist = [-1] * (n + 1)
            parent = [0] * (n + 1)
            dist[start] = 0
            order = [start]
            for v in order:
                for w, c in adj[v]:
                    if dist[w] < 0:
                        dist[w] = dist[v] + c
                        parent[w] = v
                        order.append(w)
            return dist, parent, order

        dist, parent, order = sweep(letters[0])
        need = [False] * (n + 1)
        for v in letters:
            need[v] = True
        walk = 0
        for v in reversed(order[1:]):
            if need[v]:
                need[parent[v]] = True
                walk += dist[v] - dist[parent[v]]
        end = max(letters, key=dist.__getitem__)
        from_end = sweep(end)[0]
        print(2 * walk - max(from_end[v] for v in letters))

    main()
    """,
    oracle="""
    import sys
    from itertools import permutations
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    letters = data[2:2 + k]
    big = 10 ** 15
    d = [[0 if a == b else big for b in range(n + 1)] for a in range(n + 1)]
    for j in range(2 + k, 2 + k + 3 * (n - 1), 3):
        a, b, c = data[j:j + 3]
        d[a][b] = d[b][a] = c
    for m in range(1, n + 1):
        for a in range(1, n + 1):
            for b in range(1, n + 1):
                d[a][b] = min(d[a][b], d[a][m] + d[m][b])
    print(min(sum(d[x][y] for x, y in zip(p, p[1:])) for p in permutations(letters)))
    """,
    wrong=[("walks back to where the shift began", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    letters = data[2:2 + k]
    adj = [[] for _ in range(n + 1)]
    for j in range(2 + k, 2 + k + 3 * (n - 1), 3):
        a, b, c = data[j:j + 3]
        adj[a].append((b, c)); adj[b].append((a, c))
    root = letters[0]
    up, order = {root: (0, 0)}, [root]
    for v in order:
        for w, c in adj[v]:
            if w not in up:
                up[w] = (v, c)
                order.append(w)
    need, walk = set(letters), 0
    for v in reversed(order[1:]):
        if v in need:
            need.add(up[v][0])
            walk += up[v][1]
    print(2 * walk)
    """), ("saves the longest path of the whole valley", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    letters = data[2:2 + k]
    adj = [[] for _ in range(n + 1)]
    for j in range(2 + k, 2 + k + 3 * (n - 1), 3):
        a, b, c = data[j:j + 3]
        adj[a].append((b, c)); adj[b].append((a, c))
    def sweep(root):
        dist, up, order = {root: 0}, {}, [root]
        for v in order:
            for w, c in adj[v]:
                if w not in dist:
                    dist[w] = dist[v] + c
                    up[w] = v
                    order.append(w)
        return dist, up, order
    dist, up, order = sweep(letters[0])
    need, walk = set(letters), 0
    for v in reversed(order[1:]):
        if v in need:
            need.add(up[v])
            walk += dist[v] - dist[up[v]]
    far = max(dist, key=dist.get)
    print(max(0, 2 * walk - max(sweep(far)[0].values())))
    """), ("starts at the first hamlet of the list", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    letters = data[2:2 + k]
    adj = [[] for _ in range(n + 1)]
    for j in range(2 + k, 2 + k + 3 * (n - 1), 3):
        a, b, c = data[j:j + 3]
        adj[a].append((b, c)); adj[b].append((a, c))
    root = letters[0]
    dist, up, order = {root: 0}, {}, [root]
    for v in order:
        for w, c in adj[v]:
            if w not in dist:
                dist[w] = dist[v] + c
                up[w] = v
                order.append(w)
    need, walk = set(letters), 0
    for v in reversed(order[1:]):
        if v in need:
            need.add(up[v])
            walk += dist[v] - dist[up[v]]
    print(2 * walk - max(dist[v] for v in letters))
    """)],
    hints=[
        "Which paths must be walked at least once? Which hamlets can you ignore completely?",
        "Suppose the worker had to return to the start. How often is each needed path walked then, and what is the total?",
        "Not returning saves something. If the shift starts at x and ends at y, the paths between x and y are walked once, all other needed paths twice.",
        "Two traversals and two sums: the length of the smallest part that connects all letter hamlets, and the largest distance between two letter hamlets.",
        "Root the valley at a letter hamlet. A path is needed if a letter lies below it. Add up these lengths: S. Find the farthest letter hamlet x from the root, then the farthest letter hamlet from x at distance D. Print 2·S − D.",
        "Go through the visiting order backwards: `if need[v]: need[parent[v]] = True; walk += length of the path above v`. Take the farthest *letter* hamlet, not the farthest hamlet.",
    ],
    proof="Let N be the smallest connected part that contains all letter hamlets, with total length S. Every path in N separates two letter hamlets, so it is walked at least once. A walk from x to y crosses each path that is not between x and y an even number of times, so at least twice if it lies in N. So the walk is at least 2S minus the distance of x and y inside N. The worker can choose x and y freely, and the largest distance between two hamlets of N is reached by two letter hamlets, because all ends of N have letters. A walk that goes round N and visits the branches off the x–y line on the way reaches this bound. The two-sweep argument for longest paths holds when only letter hamlets count as ends.",
    complexity="O(n) time and memory. The walk reaches at most about 4·10^14 metres.",
    failure="Subtracting the longest path of the whole valley. Its ends may lie in hamlets without letters, which the worker never visits.",
    transfer_q="The worker now starts at a fixed hamlet h, which may have no letter, and may still stop anywhere. What changes in both sums?",
)


def gen_e22(rng, i):
    n = rng.randint(1, 8)
    rows = []
    perm = list(range(2, n + 1))
    rng.shuffle(perm)
    perm = ([1] + perm) if i % 3 else (perm + [1])[::-1]
    if i % 4 == 2 and n > 2:
        perm[0], perm[1] = perm[1], perm[0]
    for _ in range(rng.randint(0, 2 * n) if n > 1 else 0):
        a, b = sorted(rng.sample(range(n), 2))
        rows.append(f"{perm[a]} {perm[b]} {rng.randint(1, 5)}\n")
    return f"{n} {len(rows)} {rng.randint(1, 9)}\n" + "".join(rows)


exercise(
    id="B06-E22", slot="reserve", title="Shopping list for a machine", family="b06-parts-explosion", skill="topological-dp", level=1730, minutes=32,
    statement="""
    A workshop builds machines from parts. Item 1 is the finished machine. A line `a b q` of the parts book says that one piece of item `a` directly contains `q` pieces of item `b`. An item with no such line for itself is bought. All other items are built in the workshop. No item contains itself, directly or indirectly. The book also lists items that the machine never uses.

    The workshop wants to build `x` machines. For every bought item, print how many pieces are needed.
    """,
    input="First line `n m x`. Then `m` lines `a b q`. The same pair `a b` may appear on several lines, and then the amounts add up.",
    output="One line for each bought item in increasing order: its number and the amount needed modulo 1,000,000,007.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ m ≤ 2·10^5, 1 ≤ x, q ≤ 10^9",
    samples=["5 5 2\n1 2 3\n1 3 1\n2 3 2\n3 4 4\n5 4 9\n"],
    tests=["1 0 7\n", "2 0 3\n", "3 3 1\n1 3 1\n1 2 1\n2 3 1\n", "4 4 1\n1 2 2\n4 2 5\n2 3 3\n1 3 1\n", "2 2 1\n1 2 3\n1 2 4\n", "3 2 1000000000\n1 2 1000000000\n2 3 1000000000\n", "3 2 5\n2 1 3\n1 3 2\n"],
    gen=gen_e22, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m, x = data[:3]
        mod = 1_000_000_007
        parts = [[] for _ in range(n + 1)]
        users = [0] * (n + 1)
        for j in range(3, 3 + 3 * m, 3):
            a, b, q = data[j], data[j + 1], data[j + 2]
            parts[a].append((b, q))
            users[b] += 1
        need = [0] * (n + 1)
        need[1] = x % mod
        ready = [v for v in range(1, n + 1) if users[v] == 0]
        while ready:
            v = ready.pop()
            amount = need[v]
            for w, q in parts[v]:
                need[w] = (need[w] + amount * q) % mod
                users[w] -= 1
                if users[w] == 0:
                    ready.append(w)
        print("\\n".join(f"{v} {need[v]}" for v in range(1, n + 1) if not parts[v]))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, x = data[:3]
    lines = [data[j:j + 3] for j in range(3, 3 + 3 * m, 3)]
    builds = {a for a, b, q in lines}
    # Open every item one level at a time, with exact numbers.
    stock = {1: x}
    total = {}
    while stock:
        nxt = {}
        for item, amount in stock.items():
            if item in builds:
                for a, b, q in lines:
                    if a == item:
                        nxt[b] = nxt.get(b, 0) + amount * q
            else:
                total[item] = total.get(item, 0) + amount
        stock = nxt
    for v in range(1, n + 1):
        if v not in builds:
            print(v, total.get(v, 0) % 1_000_000_007)
    """,
    wrong=[("opens an item as soon as it is seen", """
    import sys
    from collections import deque
    data = list(map(int, sys.stdin.read().split()))
    n, m, x = data[:3]
    parts = [[] for _ in range(n + 1)]
    for j in range(3, 3 + 3 * m, 3):
        parts[data[j]].append((data[j + 1], data[j + 2]))
    need = [0] * (n + 1)
    need[1] = x
    seen, queue = {1}, deque([1])
    while queue:
        v = queue.popleft()
        for w, q in parts[v]:
            need[w] += need[v] * q
            if w not in seen:
                seen.add(w)
                queue.append(w)
    for v in range(1, n + 1):
        if not parts[v]:
            print(v, need[v] % 1_000_000_007)
    """), ("starts with the machine only, so items used elsewhere never become ready", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, x = data[:3]
    parts = [[] for _ in range(n + 1)]
    users = [0] * (n + 1)
    for j in range(3, 3 + 3 * m, 3):
        parts[data[j]].append((data[j + 1], data[j + 2]))
        users[data[j + 1]] += 1
    need = [0] * (n + 1)
    need[1] = x
    ready = [1]
    while ready:
        v = ready.pop()
        for w, q in parts[v]:
            need[w] += need[v] * q
            users[w] -= 1
            if users[w] == 0:
                ready.append(w)
    for v in range(1, n + 1):
        if not parts[v]:
            print(v, need[v] % 1_000_000_007)
    """)],
    hints=[
        "How many pieces of item 3 does the sample need? It is used in two different places.",
        "In the sample, 2 machines need 6 of item 2. Those need 12 of item 3, and the machines need 2 more directly. If you open item 3 after seeing only the first 2, the result is wrong.",
        "The amount of an item is final only when all items that contain it have been handled.",
        "Count for every item how many lines use it. Handle an item when that count has reached 0.",
        "Set need[1] = x and all others to 0. Start with *all* items that no line uses. For each handled item v and line (w, q): need[w] += need[v] · q, and lower the count of w.",
        "An item that the machine never uses has need 0. It must still be handled, because it lowers the counts of its parts.",
    ],
    proof="The needed amount of w is the sum over all lines a w q of need[a] · q, plus x if w is the machine. An item is handled only after every line that contains it has been processed, so its sum is complete at that moment. Since no item contains itself, some unhandled item always has count 0, so all items are handled. Items outside the machine have need 0 and add nothing, but they must lower the counts. All steps are sums and products, so working with remainders is allowed.",
    complexity="O(n + m) time and memory.",
    failure="Starting only from item 1. If some unused item also contains a part, the count of that part never reaches 0 and its amount is never passed on.",
    transfer_q="The workshop has some finished pieces of each item on the shelf and uses them first. Can you still pass on amounts in the same order? Why does the modulus become a problem?",
)


def gen_e23(rng, i):
    n = rng.randint(1, 8) if i < 10 else 60
    ops, taken = [], set()
    for _ in range(rng.randint(5, 16) if i < 10 else 150):
        if taken and rng.random() < 0.4:
            s = rng.choice(sorted(taken))
            taken.discard(s)
            ops.append(f"L {s}")
        else:
            free = [s for s in range(1, n + 1) if s not in taken]
            k = rng.randint(1, max(1, len(free) + (rng.random() < 0.3)))
            ops.append(f"T {k}")
            if k <= len(free):
                taken.add(free[k - 1])
    if not any(o[0] == "T" for o in ops):
        ops.append("T 1")
    return f"{n} {len(ops)}\n" + "\n".join(ops) + "\n"


exercise(
    id="B06-E23", slot="reserve", title="The k-th empty seat", family="b06-kth-free-seat", skill="fenwick", level=1720, minutes=30,
    statement="""
    A cinema has one long row of `n` seats, numbered from 1. All are empty at first. A guest who enters asks for the `k`-th empty seat counted from seat 1 and sits down there. If there are fewer than `k` empty seats, the guest goes home. Guests may also leave, and then their seat is empty again.

    Process `T k` (a guest enters) and `L s` (the guest on seat `s` leaves) in order.
    """,
    input="First line `n` and `q`. Then `q` lines `T k` or `L s`. For every `L s`, seat `s` is occupied at that moment. There is at least one `T`.",
    output="One line per `T`: the seat number the guest takes, or `0` if the guest goes home.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ k ≤ n + 1, 1 ≤ s ≤ n",
    samples=["5 6\nT 2\nT 2\nT 3\nL 2\nT 2\nT 9\n"],
    tests=["1 3\nT 1\nT 1\nT 2\n", "1 3\nT 1\nL 1\nT 1\n", "4 5\nT 4\nT 3\nT 2\nT 1\nT 1\n", "8 4\nT 8\nT 8\nT 7\nT 1\n", "6 7\nT 1\nT 1\nT 1\nL 2\nL 1\nT 2\nT 2\n"],
    gen=gen_e23, n=12,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        tree = [i & -i for i in range(n + 1)]
        top = 1
        while top * 2 <= n:
            top *= 2
        free = n
        out = []
        for j in range(2, 2 + 2 * q, 2):
            x = int(data[j + 1])
            if data[j] == b"T":
                if x > free:
                    out.append(0)
                    continue
                pos, step, left = 0, top, x
                while step:
                    nxt = pos + step
                    if nxt <= n and tree[nxt] < left:
                        pos = nxt
                        left -= tree[nxt]
                    step >>= 1
                x = pos + 1
                out.append(x)
                change = -1
            else:
                change = 1
            free += change
            while x <= n:
                tree[x] += change
                x += x & -x
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    empty = list(range(1, n + 1))
    for _ in range(q):
        kind, x = input().split()
        x = int(x)
        if kind == "L":
            empty.append(x)
            empty.sort()
        elif x <= len(empty):
            print(empty.pop(x - 1))
        else:
            print(0)
    """,
    wrong=[("adds freed seats at the end of the list", """
    n, q = map(int, input().split())
    empty = list(range(1, n + 1))
    for _ in range(q):
        kind, x = input().split()
        x = int(x)
        if kind == "L":
            empty.append(x)
        elif x <= len(empty):
            print(empty.pop(x - 1))
        else:
            print(0)
    """), ("takes seat k if it is empty, otherwise the next empty one", """
    n, q = map(int, input().split())
    taken = set()
    for _ in range(q):
        kind, x = input().split()
        x = int(x)
        if kind == "L":
            taken.discard(x)
            continue
        while x in taken:
            x += 1
        if x <= n:
            taken.add(x)
            print(x)
        else:
            print(0)
    """)],
    hints=[
        "Write a 1 for an empty seat and a 0 for an occupied one. What does \"the k-th empty seat\" mean in this row of numbers?",
        "Seats 1 1 0 1 with k = 3. The running sums are 1, 2, 2, 3. The answer is the first position whose sum reaches 3, which is seat 4.",
        "The running sum never decreases from left to right, so the wanted seat can be searched for. The numbers change by one at a single position.",
        "You need point updates and running sums, both fast. Subtotals over blocks of power-of-two length also let you search directly.",
        "Start at position 0 with left = k. For steps from the largest power of two down to 1: if the block ending at pos + step holds fewer than `left` empty seats, jump over it and subtract its count. The seat is pos + 1.",
        "The jump test is `tree[pos + step] < left`, with a strict comparison. With `<=` you would skip the block that contains the wanted seat.",
    ],
    proof="Let c(s) be the number of empty seats among 1 to s. The wanted seat is the smallest s with c(s) ≥ k. The search keeps the claim that c(pos) = k − left < k, and that pos is a multiple of the current step times two. The block after pos of length `step` is exactly one stored subtotal. If it contains fewer than `left` empty seats, the seat lies behind it, otherwise inside it. After step 1 pos is the largest position with c(pos) < k, so the answer is pos + 1. Every entry and exit changes one value, and the update corrects all blocks that contain it.",
    complexity="O(n + q log n) time and O(n) memory.",
    failure="Keeping the empty seats in a sorted list, or scanning the row for each guest. Both are correct, but each step can move or read up to 2·10^5 entries.",
    transfer_q="A group of g guests wants g empty seats next to each other. Why do counts of empty seats no longer help, and what would a block have to store?",
)


def gen_e24(rng, i):
    n = rng.randint(1, 10)
    top = [3, 5, 8][i % 3]
    return f"{n}\n" + "".join(f"{rng.randint(1, top)} {rng.randint(1, 15)}\n" for _ in range(n))


exercise(
    id="B06-E24", slot="reserve", title="One cake per hour", family="b06-unit-deadlines", skill="exchange-argument", level=1740, minutes=30,
    statement="""
    A baker makes one cake per hour, starting at hour 0, and never works on two cakes at once. There are `n` orders. Order `i` is paid with `p_i` euros if its cake is finished by hour `d_i`. A late cake is worth nothing, so the baker refuses such an order.

    Which orders should the baker accept? Print the largest possible income.
    """,
    input="First line `n`. Then `n` lines `d_i p_i`.",
    output="The largest income in euros.",
    constraints="1 ≤ n ≤ 2·10^5, 1 ≤ d_i ≤ 10^9, 1 ≤ p_i ≤ 10^9",
    samples=["4\n1 5\n2 9\n2 7\n3 1\n"],
    tests=["1\n1 1\n", "3\n1 4\n1 6\n1 5\n", "3\n2 3\n2 8\n1 7\n", "3\n1000000000 1\n1000000000 1\n1000000000 1\n", "4\n1 2\n2 3\n3 100\n3 50\n", "5\n3 10\n1 9\n1 8\n3 7\n2 6\n", "3\n1 1\n2 1000000000\n2 1000000000\n"],
    gen=gen_e24, n=14,
    solution="""
    import sys, heapq

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        orders = sorted(zip(data[1::2], data[2::2]))
        kept = []
        income = 0
        for d, p in orders:
            heapq.heappush(kept, p)
            income += p
            if len(kept) > d:
                income -= heapq.heappop(kept)
        print(income)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    d, p = data[1::2], data[2::2]
    best = 0
    for mask in range(1 << n):
        chosen = [i for i in range(n) if mask >> i & 1]
        ends = sorted(d[i] for i in chosen)
        if all(hour <= end for hour, end in enumerate(ends, 1)):
            best = max(best, sum(p[i] for i in chosen))
    print(best)
    """,
    wrong=[("accepts by deadline and never changes its mind", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    hour = income = 0
    for d, p in sorted(zip(data[1::2], data[2::2]), key=lambda o: (o[0], -o[1])):
        if hour < d:
            hour += 1
            income += p
    print(income)
    """), ("bakes the best-paid cake next, as early as possible", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    hour = income = 0
    for d, p in sorted(zip(data[1::2], data[2::2]), key=lambda o: (-o[1], o[0])):
        if hour < d:
            hour += 1
            income += p
    print(income)
    """)],
    hints=[
        "When is a set of orders possible at all? Think about how many of them are due by hour 1, by hour 2, and so on.",
        "Orders (1, 2), (2, 3), (3, 100), (3, 50). Four orders, but only three hours. Which one do you give up, and when do you notice?",
        "Go through the orders by deadline. After looking at deadline d you may hold at most d orders. If you hold one too many, which one hurts least?",
        "You always need the smallest payment among the orders you hold, and new ones keep arriving.",
        "Sort by deadline. Accept every order for now. If more than d orders are held, drop the one with the smallest payment. The income is the sum of what is left.",
        "Keep the payments in a min-heap: push p, add it to the income, and if `len(heap) > d`, pop and subtract.",
    ],
    proof="A set is possible exactly when, for every hour h, at most h of its orders are due by h: bake them by deadline. The held set always satisfies this, so the income can be reached. Now show that dropped orders are never needed. Suppose y was dropped when d + 1 orders H were held, all due by d, and a best set O contains y. Let t < d_y be the last hour with exactly t orders of O due by t (0 if there is none). H has at most t orders due by t, so at least d + 1 − t of its orders are due after t. O has at most d − t orders due after t and by d. So some x in H is not in O and is due after t. Replace y by x. No limit is broken, because O had room at every hour between t and d_y, and p_x ≥ p_y. Repeating this in the order of the drops gives a best set without dropped orders. It is part of the final held set, and all payments are positive.",
    complexity="O(n log n) time and O(n) memory. The income reaches 2·10^14.",
    failure="Baking the best-paid cake first in the earliest free hour. It uses up hour 1, which another order with deadline 1 needs, while the best-paid cake could have waited.",
    transfer_q="Cakes now take different numbers of hours, and every order pays the same. Which order do you drop when a deadline is exceeded, and why?",
)

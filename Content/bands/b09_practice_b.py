from authoring import exercise


def gen_e05(rng, i):
    n, days = rng.randint(1, 3), rng.randint(2, 6)
    week = rng.randint(1, min(3, days))
    out, budget = [], 11
    for _ in range(n):
        k = rng.randint(0, min(days, budget))
        budget -= k
        out.append(f"{rng.randint(0, 5)} {rng.randint(1, 2)} {k} {' '.join(map(str, sorted(rng.sample(range(1, days + 1), k))))}".rstrip() + "\n")
    need = " ".join(str(rng.randint(0, 2)) for _ in range(days))
    return f"{n} {days} {week}\n{need}\n" + "".join(out)


exercise(
    id="B09-E05", slot="guided", title="Night shifts and fair weeks", family="b09-grouped-shift-limits", skill="flow-modeling", level=2230, minutes=50,
    statement="""
    A hospital plans the night shifts for `d` nights. Night j needs `need(j)` doctors. The nights are divided into blocks of `w` consecutive nights: nights 1 to w, w + 1 to 2w and so on. The last block may be shorter.

    Doctor i can work on certain nights only, at most `total` nights altogether, and at most `per` nights within any block. A doctor fills at most one place per night.

    How many of the needed places can be filled at most?
    """,
    input="First line `n d w`. Second line need(1) … need(d). Then one line per doctor: `total per c` and the c possible nights in increasing order.", output="The largest number of filled places.",
    constraints="1 ≤ n ≤ 100, 1 ≤ w ≤ d ≤ 60, 0 ≤ need ≤ 100, 0 ≤ total ≤ 60, 1 ≤ per ≤ 60",
    samples=["2 4 2\n1 1 2 1\n3 1 4 1 2 3 4\n2 2 3 2 3 4\n", "1 3 3\n1 1 1\n3 2 3 1 2 3\n"],
    tests=["1 1 1\n0\n1 1 1 1\n", "1 2 1\n1 1\n0 1 2 1 2\n", "3 1 1\n2\n1 1 1 1\n1 1 1 1\n1 1 1 1\n", "2 3 2\n1 1 1\n1 1 2 1 2\n2 1 2 1 3\n", "2 2 2\n1 1\n2 1 2 1 2\n1 1 1 1\n",
           "2 5 2\n1 1 1 1 1\n5 1 5 1 2 3 4 5\n1 1 3 1 3 5\n", "3 4 4\n1 1 1 1\n1 4 2 1 2\n1 4 2 1 3\n2 4 3 1 2 4\n"],
    gen=gen_e05, n=14,
    solution="""
    import sys
    from collections import deque

    def main():
        lines = sys.stdin.read().split("\\n")
        n, d, w = map(int, lines[0].split())
        need = list(map(int, lines[1].split()))
        to, room, adj = [], [], [[]]

        def node():
            adj.append([])
            return len(adj) - 1

        def pipe(a, b, capacity):
            adj[a].append(len(to)); to.append(b); room.append(capacity)
            adj[b].append(len(to)); to.append(a); room.append(0)

        source, sink = 0, node()
        nights = [node() for _ in range(d)]
        for j in range(d):
            pipe(nights[j], sink, need[j])
        for i in range(n):
            total, per, _, *free = map(int, lines[2 + i].split())
            doctor = node()
            pipe(source, doctor, total)
            blocks = {}
            for j in free:
                b = (j - 1) // w
                if b not in blocks:
                    blocks[b] = node()
                    pipe(doctor, blocks[b], per)
                pipe(blocks[b], nights[j - 1], 1)

        flow = 0
        while True:
            level = [-1] * len(adj)
            level[source] = 0
            queue = deque([source])
            while queue:
                v = queue.popleft()
                for e in adj[v]:
                    if room[e] and level[to[e]] < 0:
                        level[to[e]] = level[v] + 1
                        queue.append(to[e])
            if level[sink] < 0:
                break
            at = [0] * len(adj)

            def send(v, amount):                     # depth is at most the number of levels
                if v == sink:
                    return amount
                while at[v] < len(adj[v]):
                    e = adj[v][at[v]]
                    if room[e] and level[to[e]] == level[v] + 1:
                        got = send(to[e], min(amount, room[e]))
                        if got:
                            room[e] -= got
                            room[e ^ 1] += got
                            return got
                    at[v] += 1
                return 0

            while got := send(source, 1 << 60):
                flow += got
        print(flow)

    main()
    """,
    oracle="""
    n, d, w = map(int, input().split())
    need = tuple(map(int, input().split()))
    # all legal personal plans per doctor, combined over the remaining needs
    states = {need}
    for _ in range(n):
        total, per, c, *free = map(int, input().split())
        plans = [()]
        for j in free:
            plans += [p + (j - 1,) for p in plans]
        plans = [p for p in plans if len(p) <= total and all(sum(j // w == b for j in p) <= per for b in range(d))]
        states = {tuple(max(0, x - (j in p)) for j, x in enumerate(s)) for s in states for p in plans}
    print(sum(need) - min(map(sum, states)))
    """,
    wrong=[("ignores the limit per block", """
    n, d, w = map(int, input().split())
    need = list(map(int, input().split()))
    S = []
    for i in range(n):
        t, p, c, *f = map(int, input().split())
        S += [(i, f)] * t
    got = [[] for _ in range(d)]
    has = [set() for _ in range(n)]
    def go(k, seen):
        i, f = S[k]
        for j in f:
            j -= 1
            if j in seen or j in has[i]:
                continue
            seen.add(j)
            if len(got[j]) < need[j]:
                got[j].append(k); has[i].add(j)
                return True
            for x in range(len(got[j])):
                o = got[j][x]
                if go(o, seen):
                    has[S[o][0]].discard(j)
                    got[j][x] = k; has[i].add(j)
                    return True
        return False
    print(sum(go(k, set()) for k in range(len(S))))
    """), ("fills the nights in order with the doctor who has the most shifts left", """
    n, d, w = map(int, input().split())
    need = list(map(int, input().split()))
    D = []
    for i in range(n):
        t, p, c, *f = map(int, input().split())
        D.append([t, p, set(f), {}])
    filled = 0
    for j in range(1, d + 1):
        b = (j - 1) // w
        for x in sorted(D, key=lambda x: -x[0]):
            if filled_night := (need[j - 1] > 0 and j in x[2] and x[0] > 0 and x[3].get(b, 0) < x[1]):
                need[j - 1] -= 1
                x[0] -= 1
                x[3][b] = x[3].get(b, 0) + 1
                filled += 1
    print(filled)
    """)],
    hints=[
        "There are three kinds of limits: per doctor, per doctor and block, and per night. Which “places” in a network could carry them?",
        "Second sample: one doctor, three nights in one block, at most two per block. The answer is 2, although the doctor could work three nights in total.",
        "One unit of flow is one filled place. It should pass every limit that concerns it exactly once: the doctor, the doctor's block, the night.",
        "Nodes: a source, one per doctor, one per pair (doctor, block), one per night, a sink. The limits become capacities of pipes between them.",
        "source → doctor: total. doctor → (doctor, block): per. (doctor, block) → night: 1 if the doctor can work then. night → sink: need. The answer is the maximum flow.",
        "`pipe(blocks[b], nights[j - 1], 1)` with `b = (j - 1) // w`. Create a block node only when the doctor has a possible night in it.",
    ],
    proof="""
    Take a legal plan. For each filled place send one unit along source → doctor → (doctor, block) → night → sink. The doctor's pipe carries the number of nights of this doctor, the block pipe the nights within that block, the night's pipe the doctors of that night, and each inner pipe at most 1, because a doctor fills one place per night. All limits are kept, so this is a flow with the same value. In the other direction, all capacities are integers, so there is a maximum flow with integers. Its inner pipes carry 0 or 1. Let doctor i work on night j exactly if the pipe carries 1. The capacities then say that all limits are respected. So the largest plan and the largest flow have the same size.
    """,
    complexity="At most 100 + 100·60 + 60 + 2 nodes and about 12,000 pipes. The flow is at most 6000, so even one search per unit needs below 10⁸ steps. Dinic's rounds need far fewer.",
    failure="Putting the block limit on the night or on the doctor. It belongs to the *pair* of doctor and block, so this pair needs its own node.",
    transfer_q="Two particular doctors must never work on the same night. Can this be added as a capacity? What if the rule applies to a group of doctors of whom at most one may work per night?",
)


def gen_e06(rng, i):
    n, q = rng.randint(1, 7), rng.randint(5, 12)
    c = [2, 3, 5][i % 3]
    if i % 5 == 4:                               # everything on one line
        a, b = rng.choice([(1, 1), (1, 0), (0, 1), (2, -1)])
        pts = [(a * t, b * t) for t in (rng.randint(-2, 2) for _ in range(n))]
    else:
        pts = [(rng.randint(0, c), rng.randint(0, c)) for _ in range(n)]
    qs = [(rng.randint(-1, c + 1), rng.randint(-1, c + 1)) for _ in range(q)]
    return f"{n} {q}\n" + "".join(f"{x} {y}\n" for x, y in pts + qs)


exercise(
    id="B09-E06", slot="guided", title="Inside the fence, on it, or outside", family="b09-fence-membership", skill="geometry-robust", level=2210, minutes=50,
    statement="""
    A shepherd puts `n` posts into the ground and pulls a rope tightly around all of them. Several posts may stand at the same place. All posts may even stand on one line; then the rope is just a segment, and if they all stand at one place it is a single point.

    For each of `q` sheep decide:

    - `IN`: strictly inside the rope,
    - `ON`: exactly on the rope,
    - `OUT`: outside.

    If the rope has no inside, a sheep can only be `ON` or `OUT`.
    """,
    input="First line `n q`. Then `n` lines `x y` for the posts and `q` lines `x y` for the sheep. All coordinates are integers.", output="One word per sheep.",
    constraints="1 ≤ n, q ≤ 100,000, |coordinates| ≤ 10^9",
    samples=["5 5\n0 0\n4 0\n4 4\n0 4\n2 2\n2 3\n4 1\n5 1\n0 0\n2 0\n", "3 3\n0 0\n2 2\n4 4\n3 3\n5 5\n1 2\n"],
    tests=["1 2\n7 7\n7 7\n7 8\n", "3 2\n1 1\n1 1\n1 1\n1 1\n0 1\n", "2 4\n0 0\n0 6\n0 3\n0 7\n0 -1\n1 3\n", "3 6\n0 0\n6 0\n0 6\n3 3\n2 2\n7 0\n-1 0\n0 7\n0 6\n",
           "4 5\n-1000000000 -1000000000\n1000000000 -1000000000\n1000000000 1000000000\n-1000000000 1000000000\n999999999 1000000000\n0 0\n1000000000 0\n-1000000000 -999999999\n1000000000 1000000000\n",
           "3 4\n0 0\n1000000000 999999999\n999999999 999999998\n1000000000 999999999\n500000000 500000000\n999999998 999999997\n1 1\n",
           "7 8\n0 0\n2 0\n4 0\n4 2\n4 4\n2 4\n0 3\n1 0\n4 3\n1 4\n0 1\n0 4\n1 3\n3 4\n6 0\n"],
    gen=gen_e06, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        numbers = iter(data[2:])
        points = list(zip(numbers, numbers))

        def turn(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        posts = sorted(set(points[:n]))
        rope = []
        for run in (posts, posts[::-1]):
            chain = []
            for p in run:
                while len(chain) >= 2 and turn(chain[-2], chain[-1], p) <= 0:
                    chain.pop()
                chain.append(p)
            rope += chain[:-1]
        rope = rope or posts                       # a single place
        m = len(rope)
        first, last = rope[0], rope[-1]

        def where(s):
            if m <= 2:
                on = (turn(first, last, s) == 0 and min(first[0], last[0]) <= s[0] <= max(first[0], last[0])
                      and min(first[1], last[1]) <= s[1] <= max(first[1], last[1]))
                return "ON" if on and (m == 2 or s == first) else "OUT"
            right, left = turn(first, rope[1], s), turn(first, last, s)
            if right < 0 or left > 0:
                return "OUT"
            lo, hi = 1, m - 1                       # s lies between the rays to rope[lo] and rope[hi]
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if turn(first, rope[mid], s) >= 0:
                    lo = mid
                else:
                    hi = mid
            side = turn(rope[lo], rope[lo + 1], s)
            if side < 0:
                return "OUT"
            return "ON" if side == 0 or right == 0 or left == 0 else "IN"

        print("\\n".join(where(s) for s in points[n:n + q]))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    posts = [tuple(map(int, input().split())) for _ in range(n)]
    for _ in range(q):
        x, y = map(int, input().split())
        v = [(a - x, b - y) for a, b in posts]
        # s is strictly inside iff every direction has a post strictly in front of it
        directions = [(-b, a) for a, b in v] + [(b, -a) for a, b in v] + [(-a, -b) for a, b in v] + [(1, 0), (0, 1), (-1, 0), (0, -1)]
        worst = min(max(dx * a + dy * b for a, b in v) for dx, dy in directions if (dx, dy) != (0, 0))
        if worst > 0:
            print("IN")
        elif worst < 0:
            print("OUT")
        else:
            # on the border or outside in line with an edge: s must be a mixture of at most two posts
            on = (0, 0) in v or any(a * d == b * c and a * c + b * d < 0 for a, b in v for c, d in v)
            print("ON" if on else "OUT")
    """,
    wrong=[("a sheep in line with the first side counts as on the rope", """
    n, q = map(int, input().split())
    P = sorted({tuple(map(int, input().split())) for _ in range(n)})
    t = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    R = []
    for run in (P, P[::-1]):
        c = []
        for p in run:
            while len(c) > 1 and t(c[-2], c[-1], p) <= 0:
                c.pop()
            c.append(p)
        R += c[:-1]
    R = R or P
    for _ in range(q):
        s = tuple(map(int, input().split()))
        k = [t(R[i], R[(i + 1) % len(R)], s) for i in range(len(R))]
        print("ON" if 0 in k else "IN" if min(k) > 0 else "OUT")
    """), ("uses rounded slopes instead of exact products", """
    n, q = map(int, input().split())
    P = sorted({tuple(map(int, input().split())) for _ in range(n)})
    def t(a, b, c):
        return float(b[0] - a[0]) * float(c[1] - a[1]) - float(b[1] - a[1]) * float(c[0] - a[0])
    R = []
    for run in (P, P[::-1]):
        c = []
        for p in run:
            while len(c) > 1 and t(c[-2], c[-1], p) <= 1e-9:
                c.pop()
            c.append(p)
        R += c[:-1]
    R = R or P
    for _ in range(q):
        s = tuple(map(int, input().split()))
        res = "IN"
        for i in range(len(R)):
            a, b = R[i], R[(i + 1) % len(R)]
            k = t(a, b, s)
            if k < 0:
                res = "OUT"
                break
            if k == 0:
                inside = min(a[0], b[0]) <= s[0] <= max(a[0], b[0]) and min(a[1], b[1]) <= s[1] <= max(a[1], b[1])
                res = "ON" if inside else "OUT"
                break
        print(res)
    """)],
    hints=[
        "First clarify the special cases: one place, all posts on one line. What are the only possible answers there?",
        "Square with the corners (0,0), (4,0), (4,4), (0,4). The sheep at (5,0) is in line with the lower side but not on it. Your test must say OUT.",
        "The rope is the convex hull. Walking around it with the inside on the left, a sheep is inside exactly if it is strictly left of every side. That is O(n) per sheep. Which few sides are enough?",
        "Look from the first corner. The rays to the other corners divide the area into triangles, sorted by angle. A binary search with exact left/right tests finds the triangle.",
        "OUT if the sheep is right of the first ray or left of the last. Otherwise find the last ray that has the sheep on its left or on it. Then only the outer side of this triangle remains to be tested.",
        "With `side = turn(rope[lo], rope[lo + 1], s)`: negative is OUT, zero is ON. If it is positive, the sheep is ON when it lies on the first or last ray, otherwise IN.",
    ],
    proof="""
    Let the corners r₀, r₁, …, r₍ₘ₋₁₎ be in counterclockwise order, m ≥ 3. All of the hull lies in the angle at r₀ between the rays to r₁ and r₍ₘ₋₁₎, so a sheep outside this angle is OUT. The angle is smaller than 180°, and the rays to r₁, r₂, … have strictly growing angles, since no three corners are collinear. So the test “left of or on the ray” is true up to some corner and false afterwards, and the binary search finds the sector lo. Within a sector the hull is exactly the triangle r₀, r_lo, r_lo+1. A sheep in the sector is outside it exactly if it is strictly right of the side r_lo → r_lo+1. If it is on that side line, it is on the side itself, because it is within the sector. The other two edges of the triangle belong to the rope only if they are the first or the last ray. That gives the three cases. For one or two corners the segment is tested directly.
    """,
    complexity="O(n log n) for the rope and O(log n) per sheep. Coordinates differ by up to 2·10⁹, products by up to 8·10¹⁸, which still fits into signed 64 bits.",
    failure="Reading “turn = 0” as “on the side”. It only says “on the line through the side”, which continues beyond both posts.",
    transfer_q="The posts are now given as a fence in walking order, and the fence may have dents. Which part of the method fails, and what does a correct test cost per sheep?",
)


def gen_e07(rng, i):
    n = rng.randint(1, 9)
    near = [1, n, 3][i % 3]
    return f"{n}\n" + "".join(f"{v} {rng.randint(max(1, v - near), v - 1)} {rng.choice([0, 100, 50, 10, 25, rng.randint(0, 100)])}\n" for v in range(2, n + 1))


exercise(
    id="B09-E07", slot="guided", title="After the storm", family="b09-expected-connected-pairs", skill="expected-value", level=2200, minutes=40,
    statement="""
    `n` villages are connected by `n − 1` power lines without any circle, so there is exactly one connection between any two villages. Tonight there will be a storm. Line i breaks with a chance of `p` percent, independently of the others.

    Tomorrow two villages can help each other if no line on their connection is broken. How many pairs of villages can help each other on average?
    """,
    input="First line `n`. Then `n − 1` lines `a b p`: a line between a and b that breaks with p percent.", output="The average number of pairs. An error of 10⁻⁶ (relative or absolute) is allowed.",
    constraints="1 ≤ n ≤ 200,000, p is an integer from 0 to 100",
    samples=["3\n1 2 50\n2 3 50\n", "4\n1 2 0\n1 3 100\n3 4 10\n"],
    tests=["1\n", "2\n1 2 100\n", "2\n2 1 0\n", "5\n1 2 0\n2 3 0\n3 4 0\n4 5 0\n", "6\n1 2 20\n1 3 40\n1 4 60\n4 5 80\n4 6 10\n", "9\n1 2 30\n2 3 30\n3 4 30\n4 5 30\n5 6 30\n6 7 30\n7 8 30\n8 9 30\n"],
    gen=gen_e07, n=12, float_tol=1e-6,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        adj = [[] for _ in range(n + 1)]
        for i in range(1, 3 * n - 2, 3):
            a, b, p = data[i:i + 3]
            adj[a].append((b, (100 - p) / 100))
            adj[b].append((a, (100 - p) / 100))
        parent, hold, order = [0] * (n + 1), [0.0] * (n + 1), [1]
        for v in order:
            for u, s in adj[v]:
                if u != parent[v]:
                    parent[u], hold[u] = v, s
                    order.append(u)
        reach = [1.0] * (n + 1)          # average number of villages below v, v included, still connected to v
        pairs = 0.0
        for v in reversed(order[1:]):
            p = parent[v]
            part = hold[v] * reach[v]
            pairs += reach[p] * part     # one end in this branch, the other among those already joined at p
            reach[p] += part
        print(f"{pairs:.9f}")

    main()
    """,
    oracle="""
    from fractions import Fraction
    from itertools import product
    n = int(input())
    lines = [tuple(map(int, input().split())) for _ in range(n - 1)]
    average = Fraction(0)
    for broken in product((0, 1), repeat=n - 1):
        chance = Fraction(1)
        group = list(range(n + 1))
        for (a, b, p), x in zip(lines, broken):
            chance *= Fraction(p if x else 100 - p, 100)
            if not x:
                old, new = group[a], group[b]
                group = [new if g == old else g for g in group]
        if chance:
            average += chance * sum(group[a] == group[b] for a in range(1, n + 1) for b in range(1, a))
    print(float(average))
    """,
    wrong=[("computes the pairs of an average group", """
    n = int(input())
    keep = 0.0
    for _ in range(n - 1):
        a, b, p = map(int, input().split())
        keep += (100 - p) / 100
    groups = n - keep
    size = n / groups
    print(groups * size * (size - 1) / 2)
    """), ("counts only neighbouring villages", """
    n = int(input())
    print(sum((100 - int(input().split()[2])) / 100 for _ in range(n - 1)))
    """), ("counts only pairs in which one village lies above the other", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    adj = [[] for _ in range(n + 1)]
    for i in range(1, 3 * n - 2, 3):
        a, b, p = data[i:i + 3]
        adj[a].append((b, 1 - p / 100)); adj[b].append((a, 1 - p / 100))
    par, hold, order = [0] * (n + 1), [0] * (n + 1), [1]
    for v in order:
        for u, s in adj[v]:
            if u != par[v]:
                par[u], hold[u] = v, s
                order.append(u)
    reach = [1.0] * (n + 1)
    for v in reversed(order[1:]):
        reach[par[v]] += hold[v] * reach[v]
    print(sum(reach[1:]) - n)
    """)],
    hints=[
        "Do not think about all 2ⁿ⁻¹ outcomes. Think about one fixed pair of villages. What is the chance that it stays connected?",
        "First sample: the pairs 1–2 and 2–3 survive with ½ each, the pair 1–3 with ¼. The average number is ½ + ½ + ¼ = 1.25.",
        "The average of the number of pairs is the sum of the chances of all pairs, even though the pairs share lines. The chance of a pair is the product of the holding chances on its way.",
        "Root the tree. For each village v keep the average number of villages below v that stay connected to v, including v itself.",
        "Join the branches of v one after the other. If the branch of child c contributes x = hold(c)·reach(c), then the new pairs with their highest point at v are worth reach(v)·x. Then add x to reach(v).",
        "`pairs += reach[p] * part` must come before `reach[p] += part`, otherwise the branch is paired with itself.",
    ],
    proof="""
    The number of connected pairs is a sum of 0/1 quantities, one per pair, so its average is the sum over all pairs of the chance that the pair is connected. The lines break independently, so this chance is the product of the holding chances on the way between the two. Root the tree and assign each pair to the highest village v on its way. Let r(v) be the sum of the products from v to every village below it, v included with product 1. For two ends in different branches, or one end equal to v, the product splits at v into two factors. Summing over all pairs with highest village v gives the sum over the products of partial sums of different branches. Joining branch by branch adds exactly reach-so-far times the new branch. Each village is processed after all villages below it, so r is complete when it is passed upwards.
    """,
    complexity="O(n) time and memory. All numbers are sums and products of non-negative floats, so no digits are lost by subtraction, and the relative error stays near 10⁻¹².",
    failure="Averaging the group sizes first and then counting pairs. The number of pairs is not linear in the group size, so the average size is not enough.",
    transfer_q="How would you compute the average number of *groups* after the storm, and the average *size of the group* that contains village 1? Which one needs the tree structure?",
)


def gen_e08(rng, i):
    n, q = rng.randint(1, 14), rng.randint(3, 9)
    v = rng.randint(1, 5)
    out = [f"{n} {q}\n", " ".join(str(rng.randint(1, v)) for _ in range(n)) + "\n"]
    for _ in range(q):
        l = rng.randint(1, n)
        out.append(f"{l} {rng.randint(l, n)} {rng.randint(1, min(4, n))}\n")
    return "".join(out)


exercise(
    id="B09-E08", slot="guided", title="Popular in this stretch", family="b09-values-with-t-copies", skill="sqrt-decomposition", level=2210, minutes=45,
    statement="""
    A radio station has a log of `n` played songs, given by their numbers in order. An analyst asks `q` questions: in the part of the log from entry `l` to entry `r`, how many *different* songs were played at least `t` times?

    All questions are known in advance.
    """,
    input="First line `n q`. Second line the `n` song numbers. Then `q` lines `l r t`.", output="One number per question, in input order.",
    constraints="1 ≤ n, q ≤ 100,000, 1 ≤ song number ≤ 10^9, 1 ≤ l ≤ r ≤ n, 1 ≤ t ≤ n",
    samples=["7 4\n5 3 5 5 3 9 3\n1 7 1\n1 7 3\n2 5 2\n6 6 2\n"],
    tests=["1 1\n4\n1 1 1\n", "5 3\n2 2 2 2 2\n1 5 5\n1 4 5\n2 4 3\n", "6 3\n1 1000000000 1 1000000000 7 7\n1 6 2\n2 5 2\n5 6 2\n",
           "8 4\n1 2 3 4 1 2 3 4\n1 8 2\n1 7 2\n4 5 1\n8 8 1\n",
           "700 500\n" + " ".join(str((x * x * 3 + x // 9) % 37 + 1) for x in range(700)) + "\n" + "".join(f"{(l := (t * 313) % 700 + 1)} {l + (t * 71) % (701 - l)} {t % 15 + 1}\n" for t in range(500))],
    gen=gen_e08, n=14,
    solution="""
    import sys
    from math import isqrt

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        rank = {}
        song = [rank.setdefault(x, len(rank)) for x in data[2:2 + n]]
        ask = [(data[i] - 1, data[i + 1], data[i + 2]) for i in range(2 + n, 2 + n + 3 * q, 3)]
        block = max(1, n // max(1, isqrt(q)))
        order = sorted(range(q), key=lambda i: (ask[i][0] // block, -ask[i][1] if ask[i][0] // block % 2 else ask[i][1]))
        times = [0] * len(rank)
        popular = [0] * (n + 2)              # popular[t]: songs with at least t plays in the window
        L = R = 0
        out = [0] * q
        for i in order:
            l, r, t = ask[i]
            while L > l:
                L -= 1
                s = song[L]
                times[s] += 1
                popular[times[s]] += 1
            while R < r:
                s = song[R]
                times[s] += 1
                popular[times[s]] += 1
                R += 1
            while L < l:
                s = song[L]
                popular[times[s]] -= 1
                times[s] -= 1
                L += 1
            while R > r:
                R -= 1
                s = song[R]
                popular[times[s]] -= 1
                times[s] -= 1
            out[i] = popular[t]
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    from collections import Counter
    n, q = map(int, input().split())
    a = input().split()
    for _ in range(q):
        l, r, t = map(int, input().split())
        print(sum(c >= t for c in Counter(a[l - 1:r]).values()))
    """,
    wrong=[("counts the songs with exactly t plays", """
    from collections import Counter
    n, q = map(int, input().split())
    a = input().split()
    for _ in range(q):
        l, r, t = map(int, input().split())
        print(sum(c == t for c in Counter(a[l - 1:r]).values()))
    """), ("prints the answers in the order of processing", """
    from collections import Counter
    n, q = map(int, input().split())
    a = input().split()
    ask = sorted(tuple(map(int, input().split())) for _ in range(q))
    for l, r, t in ask:
        print(sum(c >= t for c in Counter(a[l - 1:r]).values()))
    """), ("lowers the wrong counter when a song leaves", """
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    times, pop = {}, [0] * (n + 2)
    L = R = 0
    for _ in range(q):
        l, r, t = map(int, input().split())
        l -= 1
        while L > l:
            L -= 1
            times[a[L]] = times.get(a[L], 0) + 1
            pop[times[a[L]]] += 1
        while R < r:
            times[a[R]] = times.get(a[R], 0) + 1
            pop[times[a[R]]] += 1
            R += 1
        while L < l:
            times[a[L]] -= 1
            pop[times[a[L]]] -= 1
            L += 1
        while R > r:
            R -= 1
            times[a[R]] -= 1
            pop[times[a[R]]] -= 1
        print(pop[t])
    """)],
    hints=[
        "A question is about a contiguous part and a threshold. Suppose the part grows by one entry at the end. Which numbers change?",
        "Log 5 3 5: song 5 has 2 plays, song 3 has 1. At least one play: 2 songs. At least two plays: 1 song. Now a 3 arrives. Only the answer for the threshold 2 changes.",
        "If a song goes from c to c + 1 plays, only the number of songs with *at least c + 1* plays rises by one. So all thresholds together can be kept up to date with one step.",
        "Two arrays: plays per song in the window, and for each t the number of songs with at least t plays. Then a question is a single lookup, and the only cost is moving the window.",
        "Order the questions by the block of l and within a block by r. Extend the window before you shrink it. Remember the original number of each question.",
        "Adding: `times[s] += 1; popular[times[s]] += 1`. Removing is the exact reverse: `popular[times[s]] -= 1; times[s] -= 1`.",
    ],
    proof="""
    Let P(t) be the number of songs with at least t plays in the window. If a song goes from c to c + 1 plays, it newly satisfies “at least c + 1” and nothing else changes, so exactly P(c + 1) rises by 1. Removing a play is the reverse. So the array is exact after every move, starting from the empty window with all zeros. Extending before shrinking ensures L ≤ R at all times, so no count becomes negative. When a question is reached the window is exactly its part, and P(t) is the answer. For the cost: within a block of length B the left end moves at most B between questions, and at most 2B between neighbouring blocks. The right end moves in one direction through a block of questions. With B = n/√q both parts cost O(n·√q).
    """,
    complexity="O(n·√q + q log q) time and O(n) memory. For n = q = 100,000 this is at most about 6·10⁷ window moves. With random questions we counted 2.6·10⁷ moves; they took 2 to 3 seconds in Python and 0.7 seconds in C++.",
    failure="Changing the counter after instead of before the number of plays is lowered. Then the thresholds are off by one, and the error grows with every move.",
    transfer_q="Now the question is: what is the largest number of plays of any song in the part? Which of the two arrays already gives the answer, and how, although the window also shrinks?",
)

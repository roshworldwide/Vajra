from authoring import exercise


def gen_e16(rng, i):
    n = rng.randint(1, 9)
    return f"{n} {rng.randint(1, min(n, 4))}\n{' '.join(str(rng.randint(1, [3, 6, 20][i % 3])) for _ in range(n))}\n"


exercise(
    id="B09-E16", slot="checkpoint", title="Nobody sees the stage", family="b09-split-for-few-blocked-views", skill="divide-conquer-dp", level=2280, minutes=55,
    statement="""
    `n` people stand in a line in front of a theatre. The front of the line enters first. The theatre has `k` halls. The line is cut into exactly `k` consecutive groups with at least one person each, and each group sits in one hall, in the order of the line.

    Within a hall, everybody complains about every person in front of them who is *taller* than they are. Equal heights are no problem.

    Cut the line so that there are as few complaints as possible. How many are there?
    """,
    input="First line `n k`. Second line the heights from the front to the back.", output="The smallest total number of complaints.",
    constraints="1 ≤ n ≤ 2000, 1 ≤ k ≤ min(n, 200), 1 ≤ height ≤ 10^9",
    samples=["6 2\n5 3 4 1 6 2\n", "5 3\n2 2 2 1 1\n"],
    tests=["1 1\n4\n", "4 1\n4 3 2 1\n", "4 4\n4 3 2 1\n", "7 3\n7 6 5 4 3 2 1\n", "8 2\n1 9 2 8 3 7 4 6\n", "6 2\n3 3 3 3 3 3\n",
           "260 12\n" + " ".join(str((x * 7919 + x * x) % 1009) for x in range(260)).replace(" 0 ", " 1 ") + "\n"],
    gen=gen_e16, n=14,
    solution="""
    import sys
    from array import array

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        a = data[2:2 + n]
        # cost[m][i]: complaints within the group m .. i - 1
        cost = [None] * n
        below = array("i", [0]) * (n + 1)
        for m in range(n - 1, -1, -1):
            row = below[:]
            tall, shorter = a[m], 0
            for i in range(m + 1, n):
                if a[i] < tall:
                    shorter += 1
                row[i + 1] += shorter
            cost[m] = below = row
        best = list(cost[0])                         # one group
        best[0] = 0
        for used in range(2, k + 1):
            after = [0] * (n + 1)
            todo = [(used, n, used - 1, n - 1)]
            while todo:
                lo, hi, first, last = todo.pop()
                mid = (lo + hi) // 2
                value, cut = None, first
                for m in range(first, min(last, mid - 1) + 1):
                    v = best[m] + cost[m][mid]
                    if value is None or v < value:
                        value, cut = v, m
                after[mid] = value
                if lo < mid:
                    todo.append((lo, mid - 1, first, cut))
                if mid < hi:
                    todo.append((mid + 1, hi, cut, last))
            best = after
        print(best[n])

    main()
    """,
    oracle="""
    from itertools import combinations
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    if n <= 10:
        def loud(g):
            return sum(x > y for i, y in enumerate(g) for x in g[:i])
        print(min(sum(loud(a[x:y]) for x, y in zip((0,) + c, c + (n,))) for c in combinations(range(1, n), k - 1)))
    else:
        INF = 10 ** 9
        # plain comparison of all cuts, with the costs counted pair by pair
        cost = [[0] * (n + 1) for _ in range(n)]
        for end in range(1, n + 1):
            blocked = 0
            for m in range(end - 2, -1, -1):
                blocked += a[m] > a[end - 1]
                cost[m][end] = cost[m][end - 1] + blocked
        row = [0] + [INF] * n
        for _ in range(k):
            row = [INF] + [min(row[m] + cost[m][e] for m in range(e)) for e in range(1, n + 1)]
        print(row[n])
    """,
    wrong=[("cuts where the height drops most", """
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    drops = sorted(range(1, n), key=lambda i: a[i] - a[i - 1])[:k - 1]
    c = [0] + sorted(drops) + [n]
    print(sum(a[i] > a[j] for x, y in zip(c, c[1:]) for j in range(x, y) for i in range(x, j)))
    """), ("makes groups of equal size", """
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    c = [n * t // k for t in range(k + 1)]
    print(sum(a[i] > a[j] for x, y in zip(c, c[1:]) for j in range(x, y) for i in range(x, j)))
    """), ("counts equal heights as complaints", """
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    INF = 10 ** 9
    row = [0] + [INF] * n
    for _ in range(k):
        new = [INF] * (n + 1)
        for m in range(n):
            loud = 0
            for e in range(m, n):
                loud += sum(a[x] >= a[e] for x in range(m, e))
                new[e + 1] = min(new[e + 1], row[m] + loud)
        row = new
    print(row[n])
    """)],
    hints=[
        "A complaint is a pair (front, back) in the same group with front taller than back. A cut removes all pairs that it separates.",
        "In the line 5 3 4 1 6 2 there are 9 such pairs. A cut after the third person leaves 5–3 and 5–4 in front, and 6–2 behind. Is there a better place?",
        "Let best[i] be the answer for the first i people with a given number of groups. With one more group: best over the start m of the last group. The number of complaints in m … i − 1 is needed in constant time, so prepare it for all pairs.",
        "The direct comparison costs k·n² = 8·10⁸ steps. If a person joins at the end, can it become better to start the last group *earlier*? Compare what a longer and a shorter last group pay for the new person.",
        "The best start never moves to the front when the line gets longer. Compute the middle end first over its whole window of starts, then the ends on its left with starts up to the best one, and those on its right with starts from it.",
        "Table: go with m from the back to the front. For fixed m count how many of m + 1 … i are shorter than person m, and add this to the table row of m + 1.",
    ],
    proof="""
    Let w(m, i) be the number of blocked pairs in the group m … i − 1. For a < b ≤ c < d the pairs counted by w(a, d) but not by w(a, c) are those with the back person in c … d − 1 and the front person in a or later. The pairs counted by w(b, d) but not by w(b, c) are the same, but only with front persons from b on. So w(a, d) − w(a, c) ≥ w(b, d) − w(b, c). This is the quadrangle inequality. Suppose for the end c the start b is at least as good as an earlier start a. Adding the inequality shows that b is at least as good for the later end d. So among the best starts, some choice never moves to the front as the end grows, and the windows used by the search always contain a best start. Each table entry is exact because w(m, i) is w(m + 1, i) plus the pairs with person m in front. Hence the result equals the full comparison.
    """,
    complexity="O(n²) time and memory for the table, 4 million entries for n = 2000, and O(k·n log n) for the search, about 4.4 million trials. The largest count is n²/2 = 2·10⁶.",
    failure="Cutting at the largest drop. A drop concerns two neighbours, but the number of complaints depends on all pairs of a group.",
    transfer_q="The line is now 100,000 people long and k is 20, so the table no longer fits. How can you keep the number of complaints of a *moving* group up to date, and why do the group borders move little in total?",
)


def gen_e17(rng, i):
    n = rng.randint(3, 8)
    pairs = [(x, y) for x in range(1, n + 1) for y in range(1, x)]
    m = rng.randint(min(len(pairs), n - 2), min(len(pairs), n + [0, 2, 4][i % 3]))
    a, b, c = rng.sample(range(1, n + 1), 3)
    return f"{n} {m}\n{a} {b} {c}\n" + "".join(f"{x} {y}\n" for x, y in rng.sample(pairs, m))


exercise(
    id="B09-E17", slot="checkpoint", title="Past the waterfall, never twice", family="b09-simple-route-through-stop", skill="flow-modeling", level=2330, minutes=60,
    statement="""
    A national park has `n` huts and `m` trails. Each trail joins two huts and can be walked in both directions.

    A guide wants to lead a group from hut `a` to hut `c` and pass the hut `b` at the waterfall on the way. The group gets bored when it comes to a hut a second time, so no hut may be visited twice.

    Print such a route, or `NO` if there is none. Any correct route is accepted.
    """,
    input="First line `n m`. Second line `a b c`, three different huts. Then `m` lines with two huts each. No trail appears twice and none leads from a hut to itself.",
    output="The huts of a route in order, beginning with a and ending with c, or `NO`.",
    constraints="3 ≤ n ≤ 100,000, 0 ≤ m ≤ 200,000",
    samples=["6 7\n1 3 5\n1 2\n2 3\n3 4\n4 2\n4 5\n3 6\n6 5\n", "4 3\n1 3 4\n1 2\n2 3\n2 4\n"],
    tests=["3 2\n1 2 3\n1 2\n2 3\n", "6 6\n1 2 3\n1 4\n4 2\n4 3\n1 5\n5 6\n6 2\n", "3 0\n1 2 3\n", "3 2\n1 2 3\n1 3\n3 2\n", "7 8\n1 4 7\n1 2\n2 3\n3 4\n4 5\n5 2\n3 7\n5 6\n6 1\n",
           "7 8\n1 2 3\n2 4\n4 1\n4 5\n5 3\n2 6\n6 7\n7 5\n1 7\n", "8 9\n1 5 8\n1 2\n2 5\n2 3\n3 8\n5 4\n4 3\n1 6\n6 4\n5 7\n",
           "6 6\n1 2 3\n1 4\n4 2\n4 5\n5 3\n2 6\n6 4\n",
           "602 900\n1 302 602\n" + "".join(f"{v} {v + 1}\n" for v in range(1, 602)) + "".join(f"{v} {v + 2}\n" for v in range(1, 598, 2))],
    gen=gen_e17, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m, a, b, c = data[:5]
        # hut v becomes an entrance 2v and an exit 2v + 1 with one unit of room between them
        target = 0
        to, room, adj = [], [], [[] for _ in range(2 * n + 2)]

        def pipe(u, v):
            adj[u].append(len(to)); to.append(v); room.append(1)
            adj[v].append(len(to)); to.append(u); room.append(0)

        for v in range(1, n + 1):
            if v != b:
                pipe(2 * v, 2 * v + 1)
        for i in range(5, 5 + 2 * m, 2):
            u, v = data[i], data[i + 1]
            if v != b:
                pipe(2 * u + 1, 2 * v)
            if u != b:
                pipe(2 * v + 1, 2 * u)
        pipe(2 * a + 1, target)
        pipe(2 * c + 1, target)
        start = 2 * b + 1
        for _ in range(2):                            # one unit for each half of the route
            came = [-1] * (2 * n + 2)
            came[start] = -2
            queue = [start]
            for u in queue:
                if u == target:
                    break
                for e in adj[u]:
                    if room[e] and came[to[e]] == -1:
                        came[to[e]] = e
                        queue.append(to[e])
            if came[target] == -1:
                print("NO")
                return
            u = target
            while u != start:
                e = came[u]
                room[e] -= 1
                room[e ^ 1] += 1
                u = to[e ^ 1]
        halves = {}
        for e in adj[start]:
            if e % 2 == 0 and room[e] == 0:           # a used trail that leaves b
                way = []
                v = to[e]
                while v != target:
                    if v % 2 == 0:
                        way.append(v // 2)
                    v = next(to[f] for f in adj[v] if f % 2 == 0 and room[f] == 0)
                halves[way[-1]] = way
        print(*reversed(halves[a]), b, *halves[c])

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, a, b, c = data[:5]
    near = [[] for _ in range(n + 1)]
    for i in range(5, 5 + 2 * m, 2):
        near[data[i]].append(data[i + 1])
        near[data[i + 1]].append(data[i])
    # complete search over routes without repetition, largest numbers first
    stack = [[a]]
    found = None
    while stack:
        way = stack.pop()
        if way[-1] == c:
            if b in way:
                found = way
                break
            continue
        stack += [way + [u] for u in sorted(near[way[-1]], reverse=n > 100) if u not in way]
    print(*found) if found else print("NO")
    """,
    checker="""
    def check(inp, out, expected):
        data = inp.split()
        try:
            n, m, a, b, c = map(int, data[:5])
            trails = set()
            for i in range(5, 5 + 2 * m, 2):
                x, y = int(data[i]), int(data[i + 1])
                trails.add((x, y))
                trails.add((y, x))
            words = out.split()
            if words == ["NO"]:
                return expected.split() == ["NO"]
            way = [int(w) for w in words]
        except ValueError:
            return False
        return (len(way) >= 3 and way[0] == a and way[-1] == c and b in way and len(set(way)) == len(way)
                and all(p in trails for p in zip(way, way[1:])))
    """,
    wrong=[("takes a shortest way to b and continues without the used huts", """
    import sys
    d = list(map(int, sys.stdin.read().split()))
    n, m, a, b, c = d[:5]
    near = [[] for _ in range(n + 1)]
    for i in range(5, 5 + 2 * m, 2):
        near[d[i]].append(d[i + 1]); near[d[i + 1]].append(d[i])
    def go(s, t, bad):
        came, q = {s: 0}, [s]
        for v in q:
            for u in near[v]:
                if u not in came and u not in bad:
                    came[u] = v
                    q.append(u)
        if t not in came:
            return None
        w = [t]
        while w[-1] != s:
            w.append(came[w[-1]])
        return w[::-1]
    p = go(a, b, {c})
    r = p and go(b, c, set(p) - {b})
    print(*(p + r[1:]) if r else ["NO"])
    """), ("forbids only the same trail, not the same hut", """
    import sys
    d = list(map(int, sys.stdin.read().split()))
    n, m, a, b, c = d[:5]
    near = [[] for _ in range(n + 1)]
    for i in range(5, 5 + 2 * m, 2):
        near[d[i]].append(d[i + 1]); near[d[i + 1]].append(d[i])
    def go(s, t):
        came, q = {s: 0}, [s]
        for v in q:
            for u in near[v]:
                if u not in came:
                    came[u] = v
                    q.append(u)
        if t not in came:
            return None
        w = [t]
        while w[-1] != s:
            w.append(came[w[-1]])
        return w[::-1]
    p, r = go(a, b), go(b, c)
    print(*(p + r[1:]) if p and r else ["NO"])
    """)],
    hints=[
        "A way from a to b and a way from b to c are easy to find separately. What must be true about these two ways together?",
        "Park with a = 1, b = 2, c = 3 and the trails 1–4, 4–2, 4–3, 1–5, 5–6, 6–2. The shortest way 1 4 2 uses hut 4, and then hut 3 cannot be reached. The longer way 1 5 6 2 leaves hut 4 free: 1 5 6 2 4 3. So a first choice must be changeable.",
        "Look at the route from the middle. Trails work in both directions, so you need two ways that *both start at b*, one to a and one to c, with no common hut except b.",
        "Send two units from b. Each other hut lets only one unit through, so split it into an entrance and an exit with one unit of room. Both a and c lead to a common target with room for one unit each.",
        "Search for a way with free room twice. The second search may push back along the first way and so reroute it. If the second search fails, the answer is NO.",
        "Afterwards follow the used connections from b. One chain ends in a, the other in c. Print the first one backwards, then b, then the second one.",
    ],
    proof="""
    A route without repetition through b consists of a way from b to a (walked backwards) and a way from b to c that share only b. Conversely, two such ways form a route. In the network each hut other than b passes at most one unit. Two disjoint ways therefore give a flow of 2. A whole-number flow of 2 uses both target connections once, so one unit ends in a and one in c. Each hut on them is passed by at most one unit. Hut a cannot also be a stop on the way to c, since its single unit goes to the target. So following the used connections from b gives two disjoint ways. A flow of 2 exists exactly if two augmenting searches succeed, because the largest flow is at most 2 and each search adds one unit. Separate used circles may exist in principle, but they are not reached from b.
    """,
    complexity="Two searches over 2n places and O(n + m) connections, so O(n + m) time and memory.",
    failure="Fixing the first way before looking for the second. If the second search is not allowed to change the first way, correct parks are reported as NO.",
    transfer_q="The group now also wants to see a second waterfall at hut d, in any order with b. Can you still ask for units of flow? Why does the simple picture stop working?",
)


def gen_e18(rng, i):
    n = rng.randint(3, 11)
    c = [1, 2, 4][i % 3]
    wx, wy = rng.randint(-3, 3), rng.randint(-3, 3)
    pts = []
    while len(pts) < n:
        x, y = rng.randint(-c, c), rng.randint(-c, c)
        if (x, y) != (0, 0):
            pts.append((x + wx, y + wy))
    return f"{n}\n{wx} {wy}\n" + "".join(f"{x} {y}\n" for x, y in pts)


exercise(
    id="B09-E18", slot="checkpoint", title="Three trees around the well", family="b09-triangles-around-point", skill="geometry-robust", level=2340, minutes=60,
    statement="""
    In a garden stand `n` trees and a well. Several trees may be recorded at the same position, but no tree is at the position of the well. Trees may stand in line with the well, on the same side or on opposite sides.

    For a festival, ribbons are stretched around three trees so that they form a triangle. In how many ways can you choose three trees such that the well lies *strictly inside* the triangle? A well on a ribbon does not count, and neither do three trees on one line. Trees at the same position are different trees.
    """,
    input="First line `n`. Second line the position of the well. Then `n` lines with the positions of the trees. All coordinates are integers.", output="The number of choices.",
    constraints="3 ≤ n ≤ 200,000, |coordinates| ≤ 10^9",
    samples=["5\n0 0\n2 0\n0 2\n-1 -1\n-2 0\n1 1\n", "4\n1 1\n0 0\n2 2\n2 0\n0 2\n"],
    tests=["3\n0 0\n1 0\n2 0\n3 0\n", "3\n0 0\n1 0\n-1 1\n-1 -1\n", "4\n0 0\n1 0\n-1 1\n-1 -1\n1 0\n", "6\n0 0\n1 0\n2 0\n-1 0\n-3 0\n0 1\n0 -1\n", "3\n5 5\n5 6\n6 5\n4 4\n",
           "4\n1000000000 1000000000\n-1000000000 -999999999\n-1000000000 -1000000000\n-999999999 -1000000000\n1000000000 999999999\n",
           "5\n0 0\n1000000000 999999999\n-999999999 -999999998\n-1000000000 -999999999\n1000000000 -1000000000\n-1000000000 1000000000\n",
           "90\n3 -2\n" + "".join(f"{(x * x * 7 + x) % 23 - 9 + (0 if ((x * x * 7 + x) % 23 - 9, (x * 13) % 19 - 11) != (3, -2) else 1)} {(x * 13) % 19 - 11}\n" for x in range(90))],
    gen=gen_e18, n=14,
    solution="""
    import sys
    from functools import cmp_to_key

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, wx, wy = data[:3]
        trees = [(data[i] - wx, data[i + 1] - wy) for i in range(3, 3 + 2 * n, 2)]

        def half(p):
            return 0 if p[1] > 0 or (p[1] == 0 and p[0] > 0) else 1

        def cross(p, q):
            return p[0] * q[1] - p[1] * q[0]

        def compare(p, q):
            if half(p) != half(q):
                return half(p) - half(q)
            c = cross(p, q)
            return -1 if c > 0 else 1 if c < 0 else 0

        trees.sort(key=cmp_to_key(compare))
        rays, count = [], []                         # different directions with the number of trees
        for p in trees:
            if rays and compare(rays[-1], p) == 0:
                count[-1] += 1
            else:
                rays.append(p)
                count.append(1)
        m = len(rays)
        before = [0]
        for c in count + count:
            before.append(before[-1] + c)

        good = n * (n - 1) * (n - 2) // 6
        j = 0
        for i in range(m):
            j = max(j, i + 1)
            while j < i + m and cross(rays[i], rays[j % m]) > 0:
                j += 1
            c, s = count[i], before[j] - before[i + 1]
            # all three within less than half a turn, starting at ray i
            good -= c * (s * (s - 1) // 2) + c * (c - 1) // 2 * s + c * (c - 1) * (c - 2) // 6
            # two of them exactly opposite; each line is handled once, from its ray in the first half
            if half(rays[i]) == 0 and j < i + m and cross(rays[i], rays[j % m]) == 0:
                o = count[j % m]
                good -= c * o * (n - c - o) + c * (c - 1) // 2 * o + c * (o * (o - 1) // 2)
        print(good)

    main()
    """,
    oracle="""
    from itertools import combinations
    n = int(input())
    x, y = map(int, input().split())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    def side(a, b):
        return (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
    total = 0
    for a, b, c in combinations(p, 3):
        u, v, w = side(a, b), side(b, c), side(c, a)
        total += (u > 0 and v > 0 and w > 0) or (u < 0 and v < 0 and w < 0)
    print(total)
    """,
    wrong=[("counts trees exactly opposite as if they were within half a turn", """
    from math import atan2, pi
    n = int(input())
    x, y = map(int, input().split())
    a = sorted(atan2(q - y, p - x) for p, q in (map(int, input().split()) for _ in range(n)))
    total = n * (n - 1) * (n - 2) // 6
    b = a + [t + 2 * pi for t in a]
    j = 0
    for i in range(n):
        while j < i + n and b[j] - b[i] <= pi + 1e-12:
            j += 1
        s = j - i - 1
        total -= s * (s - 1) // 2
    print(total)
    """), ("does not remove triangles with the well on a side", """
    from itertools import combinations
    n = int(input())
    x, y = map(int, input().split())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    s = lambda a, b: (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])
    t = 0
    for a, b, c in combinations(p, 3):
        k = (s(a, b), s(b, c), s(c, a))
        t += (min(k) >= 0 or max(k) <= 0) and any(k)
    print(t)
    """), ("treats trees at the same angle as one tree", """
    from itertools import combinations
    from math import gcd
    n = int(input())
    x, y = map(int, input().split())
    d = set()
    for _ in range(n):
        a, b = map(int, input().split())
        a, b = a - x, b - y
        g = gcd(a, b)
        d.add((a // g, b // g))
    c = lambda p, q: p[0] * q[1] - p[1] * q[0]
    print(sum((c(a, b) > 0) == (c(b, e) > 0) == (c(e, a) > 0) and 0 not in (c(a, b), c(b, e), c(e, a)) for a, b, e in combinations(d, 3)))
    """)],
    hints=[
        "Put the well at the origin. Does the distance of a tree from the well matter, or only its direction?",
        "Which choices are *bad*? Either all three trees are seen within less than half a turn, or two of them are exactly opposite each other. In the second sample, (0,0) and (2,2) are opposite as seen from the well at (1,1).",
        "Counting bad choices is easier than counting good ones. A choice within less than half a turn has exactly one first direction, going counterclockwise. So count it there.",
        "Group trees with the same direction and sort the directions by exact tests: first the half plane, then the sign of the cross product. A pointer finds how many trees lie less than half a turn ahead.",
        "For a direction with c trees and s trees strictly less than half a turn ahead, the bad choices starting here are c·C(s,2) + C(c,2)·s + C(c,3). For opposite directions with c and o trees: c·o·(n − c − o) + C(c,2)·o + c·C(o,2), once per line.",
        "The answer is C(n,3) minus both sums. The pointer advances while `cross(ray_i, ray_j) > 0`. If it stops at a ray with cross 0, that is the opposite direction.",
    ],
    proof="""
    Only directions from the well matter. Consider the three directions of a choice and the angles between neighbours around the well, which add up to 360°. The well is strictly inside the triangle exactly if all three angles are below 180°. If some angle is above 180°, the three directions fit into less than half a turn. If the largest angle is exactly 180°, two directions are opposite. These two cases exclude each other: directions within less than half a turn contain no opposite pair. In the first case there is a unique first direction, and the other trees are in the same direction or strictly less than half a turn ahead. The three products count the choices with one, two or three trees in the first direction. In the second case the opposite pair lies on one line through the well, and only one line is possible for three trees. The remaining tree is off this line or on one of its two sides, which gives the three terms. Subtracting both numbers from C(n,3) leaves the good choices.
    """,
    complexity="O(n log n) for sorting and O(n) for the pointer. Relative coordinates reach 2·10⁹ and cross products 8·10¹⁸, which fits into signed 64 bits. C(n,3) is about 1.3·10¹⁵.",
    failure="Computing angles with atan2. Two trees that are almost but not exactly opposite can differ by less than the rounding error, and then the choice is put into the wrong case.",
    transfer_q="Now count the choices of *four* trees whose tightest rope has the well strictly inside. Which part of the counting of bad choices stays the same?",
    cpp=r"""
    #include <algorithm>
    #include <iostream>
    #include <vector>

    struct Ray {
        long long x, y;
        int half() const { return y > 0 || (y == 0 && x > 0) ? 0 : 1; }
    };

    long long cross(const Ray& p, const Ray& q) { return p.x * q.y - p.y * q.x; }

    bool earlier(const Ray& p, const Ray& q) {
        if (p.half() != q.half()) return p.half() < q.half();
        return cross(p, q) > 0;
    }

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        long long n, wx, wy;
        if (!(std::cin >> n >> wx >> wy)) return 1;
        std::vector<Ray> trees(n);
        for (auto& t : trees) {
            std::cin >> t.x >> t.y;
            t.x -= wx;
            t.y -= wy;
        }
        std::sort(trees.begin(), trees.end(), earlier);

        std::vector<Ray> rays;
        std::vector<long long> count;
        for (const auto& t : trees) {
            if (!rays.empty() && !earlier(rays.back(), t)) {
                ++count.back();                      // sorted, so "not earlier" means the same direction
            } else {
                rays.push_back(t);
                count.push_back(1);
            }
        }
        const std::size_t m = rays.size();
        std::vector<long long> before(2 * m + 1, 0);
        for (std::size_t i = 0; i < 2 * m; ++i) before[i + 1] = before[i] + count[i % m];

        long long good = n * (n - 1) * (n - 2) / 6;  // about 8e15 before the division
        std::size_t j = 0;
        for (std::size_t i = 0; i < m; ++i) {
            j = std::max(j, i + 1);
            while (j < i + m && cross(rays[i], rays[j % m]) > 0) ++j;
            const long long c = count[i], s = before[j] - before[i + 1];
            good -= c * (s * (s - 1) / 2) + c * (c - 1) / 2 * s + c * (c - 1) * (c - 2) / 6;
            if (rays[i].half() == 0 && j < i + m && cross(rays[i], rays[j % m]) == 0) {
                const long long o = count[j % m];
                good -= c * o * (n - c - o) + c * (c - 1) / 2 * o + c * (o * (o - 1) / 2);
            }
        }
        std::cout << good << '\n';
    }
    """,
    rust="""
    use std::cmp::Ordering;
    use std::io::Read;

    type Ray = (i64, i64);

    fn half(p: Ray) -> u8 {
        if p.1 > 0 || (p.1 == 0 && p.0 > 0) { 0 } else { 1 }
    }

    fn cross(p: Ray, q: Ray) -> i64 {
        p.0 * q.1 - p.1 * q.0
    }

    fn compare(p: Ray, q: Ray) -> Ordering {
        half(p).cmp(&half(q)).then_with(|| 0.cmp(&cross(p, q)))
    }

    fn main() {
        let mut text = String::new();
        std::io::stdin().read_to_string(&mut text).expect("input");
        let data: Vec<i64> = text.split_ascii_whitespace().map(|t| t.parse().expect("integer")).collect();
        let (n, wx, wy) = (data[0], data[1], data[2]);
        let mut trees: Vec<Ray> = data[3..3 + 2 * n as usize].chunks_exact(2).map(|p| (p[0] - wx, p[1] - wy)).collect();
        trees.sort_unstable_by(|&p, &q| compare(p, q));

        let mut rays: Vec<(Ray, i64)> = Vec::new(); // direction and number of trees
        for &t in &trees {
            match rays.last_mut() {
                Some((r, c)) if compare(*r, t) == Ordering::Equal => *c += 1,
                _ => rays.push((t, 1)),
            }
        }
        let m = rays.len();
        let mut before = vec![0i64];
        for i in 0..2 * m {
            before.push(before[i] + rays[i % m].1);
        }

        let mut good = n * (n - 1) * (n - 2) / 6;
        let mut j = 0;
        for i in 0..m {
            let (ray, c) = rays[i];
            j = j.max(i + 1);
            while j < i + m && cross(ray, rays[j % m].0) > 0 {
                j += 1;
            }
            let s = before[j] - before[i + 1];
            good -= c * (s * (s - 1) / 2) + c * (c - 1) / 2 * s + c * (c - 1) * (c - 2) / 6;
            if half(ray) == 0 && j < i + m && cross(ray, rays[j % m].0) == 0 {
                let o = rays[j % m].1;
                good -= c * o * (n - c - o) + c * (c - 1) / 2 * o + c * (o * (o - 1) / 2);
            }
        }
        println!("{good}");
    }
    """,
)

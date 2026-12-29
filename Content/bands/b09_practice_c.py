from authoring import exercise


def gen_e09(rng, i):
    n = rng.randint(1, 9)
    c = [3, 5, 20][i % 3]
    return f"{n}\n" + "".join(f"{rng.randint(0, c)} {rng.randint(0, c)}\n" for _ in range(n))


exercise(
    id="B09-E09", slot="debug", title="The rope across the square", family="b09-farthest-pair-parallel-sides", skill="geometry-robust", level=2250, minutes=45,
    statement="""
    A circus wants to stretch one straight rope between two of its `n` tent posts and needs to know the longest possible one. The program below prints the *square* of the largest distance between two posts.

    It first finds the corners of the tightest fence around the posts. Then it walks around the fence with two pointers: for each side it moves the second pointer to a corner that is as far as possible from that side, and compares the distances. It takes O(n log n) time.

    On thousands of random layouts it was right. For posts at the four corners of a rectangle it prints the length of a side instead of the diagonal. Find out exactly when it fails, and repair it without giving up the running time.
    """,
    input="First line `n`. Then `n` lines `x y` with integers. Posts may repeat.", output="The square of the largest distance.",
    constraints="1 ≤ n ≤ 100,000, |coordinates| ≤ 10^9",
    samples=["4\n0 0\n5 0\n2 4\n3 1\n", "4\n0 0\n4 0\n4 3\n0 3\n"],
    tests=["1\n3 3\n", "3\n2 2\n2 2\n2 2\n", "3\n0 0\n1 1\n5 5\n", "4\n0 0\n6 0\n7 2\n1 2\n", "6\n0 0\n4 0\n6 2\n4 4\n0 4\n-2 2\n", "5\n0 0\n10 0\n10 1\n0 1\n5 5\n",
           "4\n-1000000000 -1000000000\n1000000000 -1000000000\n1000000000 1000000000\n-1000000000 1000000000\n", "4\n0 0\n9 0\n5 2\n4 2\n", "7\n0 0\n3 0\n6 0\n6 1\n5 1\n1 1\n0 1\n"],
    gen=gen_e09, n=13,
    starter="""
    import sys

    def turn(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def square(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        posts = sorted(set(zip(data[1::2], data[2::2])))
        fence = []
        for run in (posts, posts[::-1]):
            chain = []
            for p in run:
                while len(chain) >= 2 and turn(chain[-2], chain[-1], p) <= 0:
                    chain.pop()
                chain.append(p)
            fence += chain[:-1]
        m = len(fence)
        if m <= 2:
            print(square(fence[0], fence[-1]) if m else 0)
            return
        best, j = 0, 1
        for i in range(m):
            a, b = fence[i], fence[(i + 1) % m]
            while turn(a, b, fence[(j + 1) % m]) >= turn(a, b, fence[j]):
                j = (j + 1) % m
            best = max(best, square(a, fence[j]))
        print(best)

    main()
    """,
    solution="""
    import sys

    def turn(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def square(a, b):
        return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        posts = sorted(set(zip(data[1::2], data[2::2])))
        fence = []
        for run in (posts, posts[::-1]):
            chain = []
            for p in run:
                while len(chain) >= 2 and turn(chain[-2], chain[-1], p) <= 0:
                    chain.pop()
                chain.append(p)
            fence += chain[:-1]
        m = len(fence)
        if m <= 2:
            print(square(fence[0], fence[-1]) if m else 0)
            return
        best, j = 0, 1
        for i in range(m):
            a, b = fence[i], fence[(i + 1) % m]
            while turn(a, b, fence[(j + 1) % m]) > turn(a, b, fence[j]):
                j = (j + 1) % m
            far = [fence[j]]                         # the corners farthest from the side: one, or two if parallel
            if turn(a, b, fence[(j + 1) % m]) == turn(a, b, fence[j]):
                far.append(fence[(j + 1) % m])
            for c in far:
                best = max(best, square(a, c), square(b, c))
        print(best)

    main()
    """,
    oracle="""
    n = int(input())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    print(max((a - c) ** 2 + (b - d) ** 2 for a, b in p for c, d in p))
    """,
    wrong=[("compares all pairs if the fence has four corners and keeps the old walk otherwise", """
    n = int(input())
    P = sorted({tuple(map(int, input().split())) for _ in range(n)})
    t = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    s = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
    F = []
    for run in (P, P[::-1]):
        c = []
        for p in run:
            while len(c) > 1 and t(c[-2], c[-1], p) <= 0:
                c.pop()
            c.append(p)
        F += c[:-1]
    F = F or P
    m = len(F)
    if m <= 4:
        print(max(s(a, b) for a in F for b in F))
    else:
        best, j = 0, 1
        for i in range(m):
            a, b = F[i], F[(i + 1) % m]
            while t(a, b, F[(j + 1) % m]) >= t(a, b, F[j]):
                j = (j + 1) % m
            best = max(best, s(a, F[j]))
        print(best)
    """), ("starts at one post, goes to the farthest, and from there to the farthest again", """
    n = int(input())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    s = lambda a, b: (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
    a = max(p, key=lambda q: s(q, p[0]))
    print(max(s(a, q) for q in p))
    """), ("compares only the extreme posts in x and y direction", """
    n = int(input())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    e = [min(p), max(p), min(p, key=lambda q: (q[1], q[0])), max(p, key=lambda q: (q[1], q[0]))]
    print(max((a - c) ** 2 + (b - d) ** 2 for a, b in e for c, d in e))
    """)],
    hints=[
        "Run the rectangle by hand. For the lower side, which corners are farthest away from it, and at which one does the second pointer stop?",
        "Rectangle (0,0), (4,0), (4,3), (0,3), side from (0,0) to (4,0): the corners (4,3) and (0,3) are equally far. The program ends at (0,3) and compares it only with (0,0).",
        "A side can have two farthest corners only if the opposite side is parallel to it. On random layouts that almost never happens. Which of the two corners forms the diagonal with a?",
        "No other structure is needed. You only have to make sure that every corner with the largest distance from the side is compared with *both* ends of the side.",
        "Move the pointer only while the next corner is strictly farther. After that, if the next corner is equally far, compare it as well, but do not move on to it.",
        "Replace `>=` with `>`. Then build a list `far` with one or two corners, and take the maximum over `square(a, c)` and `square(b, c)` for c in `far`.",
    ],
    proof="""
    Let p and q be a farthest pair. Both are corners of the fence. Draw the lines through p and through q that are perpendicular to pq. All posts lie between them, since a post beyond one of them would be farther from the other end. Now turn both lines around p and q at the same speed, keeping them parallel, until one of them first touches a side, say the one at p. At this moment the fence still lies between the lines. So q is a corner with the largest distance from that side, and p is one of its ends. The repaired program examines every side, finds all corners with the largest distance from it (at most two, because no three corners are collinear), and compares them with both ends. So it meets the pair p, q. The distances of the corners from a side first rise and then fall around the fence, and the farthest corner only moves forward when the side does. Hence the pointer makes at most about 2m steps.
    """,
    complexity="O(n log n) for sorting, O(m) for the walk around m corners. Coordinates differ by up to 2·10⁹. The squared distance can reach 8·10¹⁸, just inside signed 64 bits.",
    failure="Declaring the rectangle a special case. Any two parallel sides cause the same fault, for example in a hexagon or a trapezoid.",
    transfer_q="You now look for the *smallest* width of the fence: two parallel lines as close as possible with all posts between them. Which sides and corners do you examine, and do parallel sides still need care?",
)


def gen_e10(rng, i):
    n = rng.randint(1, 12)
    near = [1, 2, n, 4][i % 4]
    return f"{n} {rng.randint(1, 5)}\n{' '.join(str(rng.randint(1, min(near, v - 1))) for v in range(2, n + 1))}\n"


exercise(
    id="B09-E10", slot="debug", title="Right answers that come too late", family="b09-wrong-half-on-a-line", skill="centroid", level=2230, minutes=45,
    statement="""
    A network has `n` stations. Each station v > 1 is connected to one earlier station: the one that comes `b(v)` places before it, so station v − b(v). There are no other connections. The program below counts the pairs of stations whose route has exactly `k` connections.

    All its answers are correct. For its test networks with 16,000 stations it needs a fraction of a second. But one customer operates a long pipeline, where almost every station is connected to the one before it. With that file the program does not finish within the limit of a few seconds.

    Find the reason. Do not guess: count how many stations are visited in total for a line of 1000, 2000 and 4000 stations. Then repair the program.
    """,
    input="First line `n k`. Second line b(2) … b(n); it is empty for n = 1.", output="The number of pairs with exactly k connections between them.",
    constraints="1 ≤ n ≤ 16,000, 1 ≤ k ≤ n, 1 ≤ b(v) < v",
    samples=["6 2\n1 2 2 3 3\n", "5 3\n1 1 1 1\n"],
    tests=["1 1\n\n", "2 1\n1\n", "2 2\n1\n", "7 2\n1 2 3 4 5 6\n", "4000 6\n" + " ".join(str((v * 7919 + v * v) % (v - 1) + 1) for v in range(2, 4001)) + "\n",
           "16000 9\n" + " ".join("1" for v in range(2, 16001)) + "\n"],
    gen=gen_e10, n=12,
    starter="""
    def main():
        n, k = map(int, input().split())
        back = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
        parent = [v - b for v, b in enumerate(back)]
        near = [[] for _ in range(n + 1)]
        for v in range(2, n + 1):
            near[v].append(parent[v])
            near[parent[v]].append(v)
        removed = [False] * (n + 1)

        def walk(start, skip):
            order = [(start, skip, 0)]
            for v, p, d in order:
                for u in near[v]:
                    if u != p and not removed[u]:
                        order.append((u, v, d + 1))
            return order

        found, todo = 0, [1]
        while todo:
            order = walk(todo.pop(), 0)
            size = {v: 1 for v, _, _ in order}
            for v, p, _ in reversed(order[1:]):
                size[p] += size[v]
            center = order[0][0]
            for v, _, _ in order:
                if size[v] > n // 2:
                    center = v
            count = {0: 1}
            for branch in near[center]:
                if removed[branch]:
                    continue
                far = [d + 1 for _, _, d in walk(branch, center)]
                for d in far:
                    found += count.get(k - d, 0)
                for d in far:
                    count[d] = count.get(d, 0) + 1
                todo.append(branch)
            removed[center] = True
        print(found)

    main()
    """,
    solution="""
    def main():
        n, k = map(int, input().split())
        back = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
        parent = [v - b for v, b in enumerate(back)]
        near = [[] for _ in range(n + 1)]
        for v in range(2, n + 1):
            near[v].append(parent[v])
            near[parent[v]].append(v)
        removed = [False] * (n + 1)

        def walk(start, skip):
            order = [(start, skip, 0)]
            for v, p, d in order:
                for u in near[v]:
                    if u != p and not removed[u]:
                        order.append((u, v, d + 1))
            return order

        found, todo = 0, [1]
        while todo:
            order = walk(todo.pop(), 0)
            size = {v: 1 for v, _, _ in order}
            for v, p, _ in reversed(order[1:]):
                size[p] += size[v]
            center = order[0][0]
            for v, _, _ in order:
                if size[v] > len(order) // 2:        # half of this piece, not of the whole network
                    center = v
            count = {0: 1}
            for branch in near[center]:
                if removed[branch]:
                    continue
                far = [d + 1 for _, _, d in walk(branch, center)]
                for d in far:
                    found += count.get(k - d, 0)
                for d in far:
                    count[d] = count.get(d, 0) + 1
                todo.append(branch)
            removed[center] = True
        print(found)

    main()
    """,
    oracle="""
    n, k = map(int, input().split())
    back = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    parent = [v - b for v, b in enumerate(back)]
    # below[v][d]: stations at depth d below v, only up to depth k; children have larger numbers
    below = [[1] for _ in range(n + 1)]
    found = 0
    for v in range(n, 1, -1):
        up, mine = below[parent[v]], below[v]
        for d, c in enumerate(mine[:k]):
            other = k - d - 1
            if other < len(up):
                found += c * up[other]
        for d, c in enumerate(mine[:k]):
            if d + 1 == len(up):
                up.append(0)
            up[d + 1] += c
    print(found)
    """,
    wrong=[("always removes the station with the most connections", """
    n, k = map(int, input().split())
    back = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    par = [v - b for v, b in enumerate(back)]
    near = [[] for _ in range(n + 1)]
    for v in range(2, n + 1):
        near[v].append(par[v]); near[par[v]].append(v)
    gone = [False] * (n + 1)
    def walk(s, skip):
        o = [(s, skip, 0)]
        for v, p, d in o:
            for u in near[v]:
                if u != p and not gone[u]:
                    o.append((u, v, d + 1))
        return o
    found, todo = 0, [1]
    while todo:
        o = walk(todo.pop(), 0)
        c = max(o, key=lambda t: sum(not gone[u] for u in near[t[0]]))[0]
        count = {0: 1}
        for b in near[c]:
            if gone[b]:
                continue
            far = [d + 1 for _, _, d in walk(b, c)]
            for d in far:
                found += count.get(k - d, 0)
            for d in far:
                count[d] = count.get(d, 0) + 1
            todo.append(b)
        gone[c] = True
    print(found)
    """), ("saves the comparison of branches and also counts pairs inside one branch", """
    n, k = map(int, input().split())
    back = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    par = [v - b for v, b in enumerate(back)]
    near = [[] for _ in range(n + 1)]
    for v in range(2, n + 1):
        near[v].append(par[v]); near[par[v]].append(v)
    gone = [False] * (n + 1)
    found, todo = 0, [1]
    while todo:
        s = todo.pop()
        o = [(s, 0, 0)]
        for v, p, d in o:
            o += [(u, v, d + 1) for u in near[v] if u != p and not gone[u]]
        size = {v: 1 for v, _, _ in o}
        for v, p, _ in reversed(o[1:]):
            size[p] += size[v]
        c = [v for v, _, _ in o if size[v] > len(o) // 2][-1]
        o = [(c, 0, 0)]
        for v, p, d in o:
            o += [(u, v, d + 1) for u in near[v] if u != p and not gone[u]]
        count = {}
        for _, _, d in o:
            found += count.get(k - d, 0)
            count[d] = count.get(d, 0) + 1
        gone[c] = True
        todo += [u for u in near[c] if not gone[u]]
    print(found)
    """)],
    hints=[
        "The answers are right, so do not look for a counting error. Add a counter to `walk` and print the total number of visited stations.",
        "Line of 1000 stations: with well-chosen centers about 20,000 visits are enough. How many does the program need, and what happens when the length doubles?",
        "Print the size of each piece and the chosen center. The first choice is good. What goes wrong from the second piece on?",
        "The rule “more than half below it” must refer to the piece that is being divided. Which number does the program use?",
        "In a piece with at most n/2 stations no station has more than n/2 below it. So the center remains the start, which is the end of the line next to the removed station. The piece shrinks by one.",
        "The size of the current piece is `len(order)`. One expression changes.",
    ],
    proof="""
    Correctness does not depend on which station is removed: every pair is counted at the first removed station on its route. The running time does. Let the piece have s stations. The stations with more than s/2 stations below them form one downward path from the start, and the last of them is chosen. Each of its child branches has at most s/2 stations, since otherwise the path would continue. The part on the other side has fewer than s/2, because the chosen station has more than half below it. So each piece is at most half as large as the one before, a station takes part in at most log₂ n + 1 pieces, and the total is O(n log n). In the old program the threshold n/2 is never exceeded in a smaller piece. The start is removed each time, and on a line a piece of size s leads to one of size s − 1. Both halves of the line shrink like that, and each piece is walked twice, which sums to about n²/2 visits.
    """,
    complexity="O(n log n) visits: about 4·10⁵ for n = 16,000. The faulty version needs more than 10⁸ on a line, but behaves well on bushy networks, where any choice shrinks the pieces quickly.",
    failure="Judging speed by random networks only. They are shallow, and almost every choice of a center works well there. Lines, stars and brooms belong in every performance test for trees.",
    transfer_q="Someone proposes to remove a *random* station of the piece each time. What happens on a line on average, and on which other shape would you test the idea?",
)


def gen_e11(rng, i):
    n = rng.randint(3, 9)
    c = [2, 4, 9][i % 3]
    return f"{n} {rng.randint(1, min(n, 4))}\n{' '.join(str(rng.randint(-c, c)) for _ in range(n))}\n"


exercise(
    id="B09-E11", slot="contrast", title="Profits, losses and the accountants", family="b09-signed-square-partition", skill="divide-conquer-dp", level=2270, minutes=50,
    statement="""
    A list of `n` bookings is divided among exactly `k` accountants. Each gets a contiguous, nonempty part. An accountant whose part has the total s must write a report with s² pages. The total number of pages should be as small as possible.

    The program below was written for a shop where all bookings were profits. There it was tested thoroughly. It relies on the fact that the best start of the last part never moves to the left when bookings are added at the end. Now the list also contains losses, that is, negative bookings.

    Supply one legal input where the program prints too many pages. Then write a correct program. Note the limits: you do not need the trick at all.
    """,
    input="First line `n k`. Second line the bookings in order.", output="The smallest total number of pages.",
    constraints="1 ≤ k ≤ n ≤ 200, −1000 ≤ booking ≤ 1000",
    samples=["5 2\n4 1 3 2 5\n"],
    tests=["1 1\n-7\n", "3 3\n-1 2 -3\n", "4 2\n5 -5 5 -5\n", "6 2\n1 -1 1 -1 1 -1\n", "5 2\n3 -2 -1 4 -4\n", "6 3\n-3 1 4 -5 2 2\n", "7 2\n2 2 -4 3 -3 1 1\n",
           "8 3\n9 -8 7 -6 5 -4 3 -2\n", "120 9\n" + " ".join(str((x * x * 17 + 5 * x) % 41 - 20) for x in range(120)) + "\n"],
    gen=gen_e11, n=14,
    flawed="""
    n, k = map(int, input().split())
    total = [0]
    for x in map(int, input().split()):
        total.append(total[-1] + x)
    INF = float("inf")
    row = [0] + [INF] * n
    for _ in range(k):
        after = [INF] * (n + 1)

        def solve(lo, hi, first, last):
            if lo > hi:
                return
            mid = (lo + hi) // 2
            best, cut = INF, first
            for m in range(first, min(last, mid - 1) + 1):
                value = row[m] + (total[mid] - total[m]) ** 2
                if value < best:
                    best, cut = value, m
            after[mid] = best
            solve(lo, mid - 1, first, cut)
            solve(mid + 1, hi, cut, last)

        solve(1, n, 0, n - 1)
        row = after
    print(row[n])
    """,
    valid="""
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    ok = 1 <= k <= n <= 200 and len(a) == n and all(-1000 <= x <= 1000 for x in a)
    print("valid" if ok else "invalid: need 1 <= k <= n <= 200 and n bookings from -1000 to 1000")
    """,
    solution="""
    def main():
        n, k = map(int, input().split())
        total = [0]
        for x in map(int, input().split()):
            total.append(total[-1] + x)
        INF = float("inf")
        row = [0] + [INF] * n
        for used in range(1, k + 1):
            after = [INF] * (n + 1)
            for i in range(used, n + 1):
                here = total[i]
                after[i] = min(row[m] + (here - total[m]) ** 2 for m in range(used - 1, i))
            row = after
        print(row[n])

    main()
    """,
    oracle="""
    from itertools import combinations
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    if n <= 10:
        print(min(sum(sum(a[x:y]) ** 2 for x, y in zip((0,) + c, c + (n,))) for c in combinations(range(1, n), k - 1)))
    else:
        # recursion over the *first* part, with a memo
        from functools import cache
        @cache
        def go(i, parts):
            if parts == 1:
                return sum(a[i:]) ** 2
            best, s = None, 0
            for j in range(i, n - parts + 1):
                s += a[j]
                v = s * s + go(j + 1, parts - 1)
                best = v if best is None or v < best else best
            return best
        print(go(0, k))
    """,
    wrong=[("widens each search window by one position on both sides", """
    n, k = map(int, input().split())
    t = [0]
    for x in map(int, input().split()):
        t.append(t[-1] + x)
    INF = float("inf")
    row = [0] + [INF] * n
    for _ in range(k):
        new = [INF] * (n + 1)
        todo = [(1, n, 0, n - 1)]
        while todo:
            lo, hi, a, b = todo.pop()
            if lo > hi:
                continue
            mid = (lo + hi) // 2
            best, cut = INF, a
            for m in range(max(0, a - 1), min(b + 1, mid - 1) + 1):
                v = row[m] + (t[mid] - t[m]) ** 2
                if v < best:
                    best, cut = v, m
            new[mid] = best
            todo += [(lo, mid - 1, a, cut), (mid + 1, hi, cut, b)]
        row = new
    print(row[n])
    """), ("allows fewer than k parts", """
    n, k = map(int, input().split())
    t = [0]
    for x in map(int, input().split()):
        t.append(t[-1] + x)
    INF = float("inf")
    row = [0] + [INF] * n
    for _ in range(k):
        row = [0] + [min(row[i], min(row[m] + (t[i] - t[m]) ** 2 for m in range(i))) for i in range(1, n + 1)]
    print(row[n])
    """)],
    hints=[
        "With profits only, a longer part always has a larger total. Which part of this is no longer true with losses?",
        "Look for a list where the best last part is short for a certain end, but becomes *long* when one more booking is added, because the new booking cancels an old one.",
        "The inequality behind the trick needs x·z ≥ 0, where x is the sum added at the front and z the sum added at the end. Choose x and z with different signs.",
        "For the correct program, n = 200 allows the plain comparison of all starts: k·n²/2 is 4 million.",
        "row[i] = best for the first i bookings with the current number of parts. For one more part: minimum over all m < i of row[m] + (total[i] − total[m])².",
        "Mark impossible cases with infinity: the first i bookings cannot form more than i nonempty parts. Start with `row = [0] + [INF] * n`.",
    ],
    proof="""
    Correct program: a division of the first i bookings into `used` nonempty parts has a last part that starts after some m with used − 1 ≤ m < i. The parts before it divide the first m bookings, and replacing them by a best division does not change the last part. So the minimum over all m is the optimum, and by induction every entry is exact. Why the other program fails: for a < b ≤ c < d let x, y, z be the sums of the pieces between them. Then cost(a, d) + cost(b, c) − cost(a, c) − cost(b, d) = (x + y + z)² + y² − (x + y)² − (y + z)² = 2xz. If x and z have different signs this is negative, and an *earlier* start can become better when the end moves to the right. The window passed to the right half then no longer contains the best start, and the program returns a value that is too large.
    """,
    complexity="O(k·n²) time, at most 4 million trials, and O(n) memory. Sums stay below 2·10⁵ in absolute value, squares below 4·10¹⁰.",
    failure="Keeping a fast method after its assumption has gone. The program does not crash and is often right, so the error is only noticed when somebody compares.",
    transfer_q="Someone proposes to add 1000 to every booking so that all are nonnegative. Why does this change the best division, although every part gets a known extra amount?",
)


def gen_e12(rng, i):
    s = rng.randint(1, 3)
    out, room = [f"{s}\n"], 5
    for t in range(s):
        m = rng.randint(1, max(1, min(4, room)))
        room -= m
        out.append(f"{m} {' '.join(str(rng.randint(1, [3, 6, 8][i % 3])) for _ in range(m))}\n")
    return "".join(out)


exercise(
    id="B09-E12", slot="contrast", title="The plan that is always late", family="b09-average-of-the-latest", skill="expected-value", level=2220, minutes=45,
    statement="""
    A project has `s` stages, one after the other. In each stage several teams work in parallel, and the next stage starts when *all* teams of the stage are finished. A team with the number `d` needs a whole number of days from 1 to d, each with the same chance, independently of everybody else.

    A manager wants to know how long the project takes on average. The program below adds up the stages, and for each stage it takes the slowest team *on average*. The manager notices that nearly all projects take longer than predicted.

    Supply one legal input where the prediction is wrong. Then write a correct program.
    """,
    input="First line `s`. Then one line per stage: the number `m` of teams, followed by their numbers d.", output="The average total number of days. An error of 10⁻⁶ (relative or absolute) is allowed.",
    constraints="1 ≤ s ≤ 20, 1 ≤ m, at most 100,000 teams in total, 1 ≤ d ≤ 50,000",
    samples=["2\n1 5\n1 4\n"],
    tests=["1\n1 1\n", "1\n2 2 2\n", "1\n3 1 1 1\n", "2\n2 1 6\n2 3 3\n", "1\n4 8 8 8 8\n", "1\n40 " + " ".join(["50000"] * 40) + "\n", "3\n2 100 200\n1 50000\n3 7 7 7\n",
           "1\n300 " + " ".join(str(x) for x in range(1, 301)) + "\n"],
    gen=gen_e12, n=13, float_tol=1e-6,
    flawed="""
    total = 0.0
    for _ in range(int(input())):
        m, *teams = map(int, input().split())
        total += max((d + 1) / 2 for d in teams)
    print(total)
    """,
    valid="""
    s = int(input())
    ok, count = 1 <= s <= 20, 0
    for _ in range(s):
        m, *teams = map(int, input().split())
        count += m
        ok = ok and m >= 1 and len(teams) == m and all(1 <= d <= 50000 for d in teams)
    print("valid" if ok and count <= 100000 else "invalid: check the counts and that every d is from 1 to 50000")
    """,
    solution="""
    import sys
    from math import exp, log

    def main():
        lines = sys.stdin.read().split("\\n")
        average = 0.0
        for line in lines[1:1 + int(lines[0])]:
            teams = sorted(map(int, line.split()[1:]))
            top = teams[-1]
            # chance that everybody is finished by day t = product of min(t, d) / d, computed with logarithms
            open_teams, logs = len(teams), sum(map(log, teams))
            at = 0
            average += 1.0                            # nobody is finished on day 0
            for t in range(1, top):
                while teams[at] <= t:
                    logs -= log(teams[at])
                    at += 1
                    open_teams -= 1
                average += 1.0 - exp(open_teams * log(t) - logs)
        print(f"{average:.9f}")

    main()
    """,
    oracle="""
    from fractions import Fraction
    from itertools import product
    from math import prod
    total = Fraction(0)
    for _ in range(int(input())):
        m, *teams = map(int, input().split())
        if prod(teams) <= 5000:
            outcomes = list(product(*(range(1, d + 1) for d in teams)))
            total += Fraction(sum(map(max, outcomes)), len(outcomes))
        elif len(set(teams)) == 1 and teams[0] > 1000:
            # equal dice: sum of t^m by exact integers
            d = teams[0]
            total += d - Fraction(sum(t ** m for t in range(1, d)), d ** m)
        else:
            # exact chances day by day: P(latest = t) = P(all <= t) - P(all <= t - 1)
            whole, before = prod(teams), 0
            for t in range(1, max(teams) + 1):
                now = prod(min(t, d) for d in teams) if m < 50 else None
                if now is None:
                    if t == 1:
                        now = 1
                    else:
                        now = before * t ** sum(d >= t for d in teams) // (t - 1) ** sum(d >= t for d in teams)
                total += Fraction(t * (now - before), whole)
                before = now
    print(float(total))
    """,
    wrong=[("takes the average over all teams", """
    t = 0.0
    for _ in range(int(input())):
        m, *d = map(int, input().split())
        t += sum(x + 1 for x in d) / 2 / m
    print(t)
    """), ("uses the formula for continuous times", """
    t = 0.0
    for _ in range(int(input())):
        m, *d = map(int, input().split())
        t += max(d) * m / (m + 1)
    print(t)
    """), ("starts counting at day 1 and loses one day per stage", """
    from math import exp, log
    t = 0.0
    for _ in range(int(input())):
        m, *d = map(int, input().split())
        for x in range(1, max(d)):
            t += 1 - exp(sum(log(min(x, y) / y) for y in d if y > x))
    print(t)
    """)],
    hints=[
        "The program uses averages twice: it adds the stages, and it takes a maximum within a stage. One of these steps is always allowed.",
        "One stage with two teams, both with d = 2. Write down all four outcomes and the day on which both are finished. What does the program predict?",
        "The average of a sum is the sum of the averages. The average of a maximum is at least the maximum of the averages, and usually larger. So treat each stage separately and compute the average of its latest finish.",
        "For whole numbers X ≥ 0: average of X = Σ over t ≥ 0 of chance(X > t). And “the latest is at most t” means that *every* team is finished by day t, which is a product.",
        "chance(all ≤ t) = Π min(t, d)/d. Teams with d ≤ t contribute 1. Sort the teams. While t grows, teams leave the product. Use logarithms, because the product of many small factors becomes 0.",
        "With c open teams and L = Σ log d over them, the chance is exp(c·log t − L). Add 1 for t = 0 and `1 - chance` for t = 1 … max(d) − 1.",
    ],
    proof="""
    The total time is the sum of the stage times, so its average is the sum of the stage averages, whatever the stages are. For one stage let X be the day on which the last team finishes. X is a whole number ≥ 1. Writing X as the number of days t ≥ 0 with t < X gives average(X) = Σ chance(X > t). The event X ≤ t means that every team is finished by day t. The teams are independent, so its chance is the product of min(t, d)/d. For t ≥ max(d) the chance of X > t is 0, so the sum ends at max(d) − 1. The program keeps the number and the logarithms of the teams with d > t and evaluates the product in constant time per day. The old program replaces average(max) by max(average). For two teams with d = 2 this gives 1.5, while the four outcomes 1, 2, 2, 2 have the average 1.75.
    """,
    complexity="O(M log M + s·D) for M teams and largest number D: about 10⁶ day steps. With 100,000 teams in one stage, a comparison with 40-digit arithmetic showed a relative error near 10⁻¹¹, far below the allowed 10⁻⁶.",
    failure="Improving the estimate by adding a safety margin. The gap depends on how many teams are similar in speed, so no fixed margin is right.",
    transfer_q="A stage is now finished as soon as the *first* team is done. Which event has a product as its chance now? Is max or min of the averages closer to the truth?",
)

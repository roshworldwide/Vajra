from authoring import exercise


def gen_e01(rng, i):
    n, q = rng.randint(2, 10), rng.randint(4, 12)
    near = [1, 2, n, 4][i % 4]
    names = rng.sample(range(1, n + 1), n)
    out = [f"{n} {q}\n"]
    for v in range(1, n):
        a, b = names[v], names[rng.randint(max(0, v - near), v - 1)]
        out.append(f"{a} {b} {rng.randint(1, 20)}\n" if rng.random() < 0.5 else f"{b} {a} {rng.randint(1, 20)}\n")
    for t in range(q):
        if t == q - 1 or rng.random() < 0.6:
            a, b = rng.sample(range(1, n + 1), 2)
            out.append(f"? {a} {b}\n")
        else:
            out.append(f"= {rng.randint(1, n - 1)} {rng.randint(1, 20)}\n")
    return "".join(out)


exercise(
    id="B09-E01", slot="guided", title="The weakest bridge on the way", family="b09-route-minimum-edges", skill="heavy-light", level=2200, minutes=55,
    statement="""
    `n` islands are joined by `n − 1` bridges, so there is exactly one route between any two islands. Each bridge has a load limit in tonnes. Inspectors change the limits during the day.

    Handle `q` messages in order:

    - `= i w`: bridge number i now has the limit w. Bridges are numbered 1 to n − 1 in input order.
    - `? a b`: a lorry wants to drive from island a to island b, a ≠ b. How heavy may it be at most, so that every bridge on its route carries it?
    """,
    input="First line `n q`. Then `n − 1` lines `a b w`, the bridges. Then `q` messages. At least one is a `?`.", output="One line per `?`: the largest allowed weight.",
    constraints="2 ≤ n ≤ 100,000, 1 ≤ q ≤ 100,000, 1 ≤ w ≤ 10^9",
    samples=["5 5\n1 2 10\n2 3 7\n2 4 9\n4 5 3\n? 1 3\n? 3 5\n= 4 20\n? 3 5\n? 1 4\n"],
    tests=["2 3\n2 1 5\n? 1 2\n= 1 8\n? 2 1\n", "4 4\n1 2 1\n1 3 5\n1 4 6\n? 3 4\n? 2 3\n= 3 2\n? 4 3\n",
           "6 5\n1 2 4\n2 3 3\n3 4 9\n4 5 8\n5 6 7\n? 4 6\n? 6 1\n= 2 10\n? 1 6\n? 2 3\n",
           "7 4\n3 1 9\n3 2 8\n1 4 7\n1 5 2\n2 6 6\n2 7 5\n? 4 1\n? 4 5\n? 4 7\n? 6 7\n",
           "300 60\n" + "".join(f"{v} {max(1, v - 1 - (v * v) % 3)} {(v * 7919) % 1000 + 1}\n" for v in range(2, 301)) +
           "".join(f"? {(t * 37) % 300 + 1} {(t * 101 + 7) % 300 + 1}\n" if t % 3 and (t * 37) % 300 != (t * 101 + 7) % 300 else f"= {(t * 53) % 299 + 1} {(t * 991) % 1000 + 1}\n" for t in range(59)) + "? 1 300\n"],
    gen=gen_e01, n=14,
    solution="""
    import sys

    def main():
        data = sys.stdin.read().split()
        n, q = int(data[0]), int(data[1])
        adj = [[] for _ in range(n + 1)]
        ends, limit = [None], [0]
        at = 2
        for i in range(1, n):
            a, b, w = int(data[at]), int(data[at + 1]), int(data[at + 2])
            at += 3
            adj[a].append(b)
            adj[b].append(a)
            ends.append((a, b))
            limit.append(w)
        parent, depth, order = [0] * (n + 1), [0] * (n + 1), [1]
        for v in order:
            for u in adj[v]:
                if u != parent[v]:
                    parent[u], depth[u] = v, depth[v] + 1
                    order.append(u)
        size, heavy = [1] * (n + 1), [0] * (n + 1)
        for v in reversed(order[1:]):
            p = parent[v]
            size[p] += size[v]
            if heavy[p] == 0 or size[v] > size[heavy[p]]:
                heavy[p] = v
        top, pos, placed = [0] * (n + 1), [0] * (n + 1), 0
        for v in order:
            if v == 1 or heavy[parent[v]] != v:
                u = v
                while u:
                    top[u], pos[u] = v, placed
                    placed += 1
                    u = heavy[u]
        INF = 1 << 60
        tree = [INF] * (2 * n)

        def lower_end(i):
            a, b = ends[i]
            return a if depth[a] > depth[b] else b

        for i in range(1, n):
            tree[n + pos[lower_end(i)]] = limit[i]
        for i in range(n - 1, 0, -1):
            tree[i] = min(tree[2 * i], tree[2 * i + 1])

        def block(l, r):
            best = INF
            l, r = l + n, r + n
            while l <= r:
                best = min(best, tree[l], tree[r])
                l, r = (l + 1) // 2, (r - 1) // 2
            return best

        out = []
        for _ in range(q):
            kind, a, b = data[at], int(data[at + 1]), int(data[at + 2])
            at += 3
            if kind == "=":
                i = n + pos[lower_end(a)]
                tree[i] = b
                while i > 1:
                    i //= 2
                    tree[i] = min(tree[2 * i], tree[2 * i + 1])
                continue
            best = INF
            while top[a] != top[b]:
                if depth[top[a]] < depth[top[b]]:
                    a, b = b, a
                best = min(best, block(pos[top[a]], pos[a]))
                a = parent[top[a]]
            l, r = sorted((pos[a], pos[b]))
            out.append(min(best, block(l + 1, r)))      # position l is the common ancestor
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    near = {v: [] for v in range(1, n + 1)}
    limit = [0]
    for i in range(1, n):
        a, b, w = map(int, input().split())
        near[a].append((b, i))
        near[b].append((a, i))
        limit.append(w)
    for _ in range(q):
        op = input().split()
        a, b = int(op[1]), int(op[2])
        if op[0] == "=":
            limit[a] = b
            continue
        best, stack = {a: 10 ** 18}, [a]
        while stack:
            v = stack.pop()
            for u, i in near[v]:
                if u not in best:
                    best[u] = min(best[v], limit[i])
                    stack.append(u)
        print(best[b])
    """,
    wrong=[("includes the bridge above the common ancestor", """
    n, q = map(int, input().split())
    near = {v: [] for v in range(1, n + 1)}
    limit, ends = [10 ** 18], [None]
    for i in range(1, n):
        a, b, w = map(int, input().split())
        near[a].append((b, i)); near[b].append((a, i))
        limit.append(w)
    par, dep, up = {1: 0}, {1: 0}, {1: 0}
    order = [1]
    for v in order:
        for u, i in near[v]:
            if u != par[v]:
                par[u], dep[u], up[u] = v, dep[v] + 1, i
                order.append(u)
    for _ in range(q):
        op = input().split()
        a, b = int(op[1]), int(op[2])
        if op[0] == "=":
            limit[a] = b
            continue
        r = 10 ** 18
        while a != b:
            if dep[a] < dep[b]:
                a, b = b, a
            r = min(r, limit[up[a]])
            a = par[a]
        print(min(r, limit[up[a]]))
    """), ("answers all questions with the limits of the morning", """
    n, q = map(int, input().split())
    near = {v: [] for v in range(1, n + 1)}
    for i in range(1, n):
        a, b, w = map(int, input().split())
        near[a].append((b, w)); near[b].append((a, w))
    for _ in range(q):
        op = input().split()
        if op[0] == "=":
            continue
        a, b = int(op[1]), int(op[2])
        best, stack = {a: 10 ** 18}, [a]
        while stack:
            v = stack.pop()
            for u, w in near[v]:
                if u not in best:
                    best[u] = min(best[v], w)
                    stack.append(u)
        print(best[b])
    """)],
    hints=[
        "The answer is the smallest limit on the route. Limits belong to bridges, but trees are usually numbered by their nodes. How can each bridge get a node of its own?",
        "Root the tree at island 1. Each other island has exactly one bridge towards the root. In the sample, bridge 4 (4–5) belongs to island 5.",
        "With chains along the largest subtrees, every route is a few contiguous pieces of one array. The value of a position is the limit of the bridge *above* that island.",
        "Chains plus a segment tree for minima. The change of one bridge is a point change. A route question is O(log n) range questions.",
        "While the chain tops differ: take the node with the deeper top, ask from its top to itself, and jump to the parent of the top. On the common chain leave out the upper end, because its bridge leads away from the route.",
        "Last step: `l, r = sorted((pos[a], pos[b]))`, then ask for `l + 1 … r`. If l = r the range is empty and must give infinity.",
    ],
    proof="""
    Each bridge is stored at its lower island, so the route from a to b consists of the bridges stored at all islands of the route except the highest one, the common ancestor. In the loop the chain with the deeper top cannot contain the common ancestor above or at its top, so all islands from the top down to a belong to the route and are not the highest. Their bridges are taken, including the one above the top, which is crossed by the jump. When both nodes share a chain, the upper one is the common ancestor and is excluded. So exactly the bridges of the route are asked. The segment tree returns the current minimum of each contiguous piece. Every jump crosses a light edge, below which the subtree is at most half as large, so there are at most log₂ n jumps on each side.
    """,
    complexity="O(n) preparation, O(log n) per change and O(log² n) per question. Memory O(n).",
    failure="Including the position of the common ancestor. The program then also uses the bridge above it. This stays hidden when the ancestor is the root or when that bridge is strong.",
    transfer_q="Now a message can also lower the limits of *all* bridges on a route by x. Which part of the structure changes, and which part stays the same?",
)


def gen_e02(rng, i):
    n = rng.randint(1, 11)
    near = [1, 2, n, 3][i % 4]
    names = rng.sample(range(1, n + 1), n)
    l = rng.randint(1, 12)
    rows = "".join(f"{names[v]} {names[rng.randint(max(0, v - near), v - 1)]} {rng.randint(1, 5)}\n" for v in range(1, n))
    return f"{n} {l} {l + rng.randint(0, 8)}\n" + rows


exercise(
    id="B09-E02", slot="guided", title="Radio pairs at the right distance", family="b09-path-length-band", skill="centroid", level=2230, minutes=50,
    statement="""
    A cave system has `n` chambers and `n − 1` tunnels. There is exactly one way between any two chambers. The tunnels have different lengths.

    Two radio stations work well together if the way between them is at least `lo` and at most `hi` metres long. If they are closer they disturb each other, if they are further apart the signal is too weak.

    How many pairs of chambers are suitable? The order within a pair does not matter.
    """,
    input="First line `n lo hi`. Then `n − 1` lines `a b w`: a tunnel of length w between a and b.", output="The number of suitable pairs.",
    constraints="1 ≤ n ≤ 100,000, 1 ≤ lo ≤ hi ≤ 10^14, 1 ≤ w ≤ 10^9",
    samples=["5 3 5\n1 2 2\n2 3 1\n2 4 3\n4 5 4\n", "3 5 9\n1 2 2\n2 3 2\n"],
    tests=["1 1 1\n", "2 7 7\n1 2 7\n", "2 8 9\n1 2 7\n", "6 2 2\n1 2 1\n1 3 1\n1 4 1\n1 5 1\n1 6 1\n", "7 3 4\n1 2 1\n2 3 1\n3 4 1\n4 5 1\n5 6 1\n6 7 1\n",
           "4 1 100000000000000\n1 2 1000000000\n2 3 1000000000\n3 4 1000000000\n",
           "400 50 90\n" + "".join(f"{v} {max(1, v - 1 - (v * v) % 5)} {(v * 31) % 9 + 1}\n" for v in range(2, 401))],
    gen=gen_e02, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, lo, hi = data[:3]
        adj = [[] for _ in range(n + 1)]
        for i in range(3, 3 * n, 3):
            a, b, w = data[i:i + 3]
            adj[a].append((b, w))
            adj[b].append((a, w))
        gone = [False] * (n + 1)
        size = [0] * (n + 1)

        def pairs(dist):
            # pairs i < j of the sorted list with lo <= dist[i] + dist[j] <= hi
            def up_to(limit):
                i, j, found = 0, len(dist) - 1, 0
                while i < j:
                    if dist[i] + dist[j] <= limit:
                        found += j - i
                        i += 1
                    else:
                        j -= 1
                return found
            dist.sort()
            return up_to(hi) - up_to(lo - 1)

        answer, todo = 0, [1]
        while todo:
            start = todo.pop()
            order = [(start, 0)]
            for v, p in order:
                size[v] = 1
                for u, _ in adj[v]:
                    if u != p and not gone[u]:
                        order.append((u, v))
            for v, p in reversed(order):
                size[p] += size[v]
            half, center = len(order) // 2, start
            for v, _ in order:
                if size[v] > half:
                    center = v
            gone[center] = True
            everything = [0]
            for branch, w in adj[center]:
                if gone[branch]:
                    continue
                walk = [(branch, center, w)]
                for v, p, d in walk:
                    for u, x in adj[v]:
                        if u != p and not gone[u]:
                            walk.append((u, v, d + x))
                part = [d for _, _, d in walk]
                answer -= pairs(part)
                everything += part
                todo.append(branch)
            answer += pairs(everything)
        print(answer)

    main()
    """,
    oracle="""
    n, lo, hi = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b, w = map(int, input().split())
        near[a].append((b, w))
        near[b].append((a, w))
    found = 0
    for s in range(1, n + 1):
        d, stack = {s: 0}, [s]
        while stack:
            v = stack.pop()
            for u, w in near[v]:
                if u not in d:
                    d[u] = d[v] + w
                    stack.append(u)
        found += sum(lo <= x <= hi for u, x in d.items() if u > s)
    print(found)
    """,
    wrong=[("does not subtract the pairs inside one branch", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, lo, hi = data[:3]
    adj = [[] for _ in range(n + 1)]
    for i in range(3, 3 * n, 3):
        a, b, w = data[i:i + 3]
        adj[a].append((b, w)); adj[b].append((a, w))
    gone = [False] * (n + 1)
    ans, todo = 0, [1]
    while todo:
        c = todo.pop()
        walk = [(c, 0, 0)]
        for v, p, d in walk:
            walk += [(u, v, d + x) for u, x in adj[v] if u != p and not gone[u]]
        ds = sorted(d for _, _, d in walk)
        ans += sum(lo <= ds[i] + ds[j] <= hi for i in range(len(ds)) for j in range(i))
        gone[c] = True
        todo += [u for u, _ in adj[c] if not gone[u]]
    print(ans)
    """), ("forgets the pairs that end in the removed chamber", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, lo, hi = data[:3]
    adj = [[] for _ in range(n + 1)]
    for i in range(3, 3 * n, 3):
        a, b, w = data[i:i + 3]
        adj[a].append((b, w)); adj[b].append((a, w))
    gone = [False] * (n + 1)
    ans, todo = 0, [1]
    while todo:
        c = todo.pop()
        gone[c] = True
        seen = []
        for u, x in adj[c]:
            if gone[u]:
                continue
            walk = [(u, c, x)]
            for v, p, d in walk:
                walk += [(t, v, d + y) for t, y in adj[v] if t != p and not gone[t]]
            ans += sum(lo <= d + e <= hi for _, _, d in walk for e in seen)
            seen += [d for _, _, d in walk]
            todo.append(u)
    print(ans)
    """), ("leaves out pairs with exactly the lower distance", """
    n, lo, hi = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b, w = map(int, input().split())
        near[a].append((b, w)); near[b].append((a, w))
    found = 0
    for s in range(1, n + 1):
        d, stack = {s: 0}, [s]
        while stack:
            v = stack.pop()
            for u, w in near[v]:
                if u not in d:
                    d[u] = d[v] + w
                    stack.append(u)
        found += sum(lo < x <= hi for u, x in d.items() if u > s)
    print(found)
    """)],
    hints=[
        "“At least lo and at most hi” can be split: the number of pairs up to hi minus the number of pairs up to lo − 1. So one kind of count is enough.",
        "Fix one chamber c. For all ways that pass through c, the length is d(a) + d(b), where d is the distance to c and a and b lie in different directions from c.",
        "After counting all ways through c, remove c. No remaining pair has its way through c, and each remaining piece is a smaller problem. Choose c so that the pieces are at most half as large.",
        "For each removed chamber: a list of all distances in its piece, sorted. Two pointers count the pairs with a sum up to a limit. Pairs from the same direction must be taken out again.",
        "count(piece) = pairs(all distances, with one 0 for c itself) − Σ over directions of pairs(distances in this direction). Add up over all removed chambers.",
        "Two pointers on the sorted list: if `dist[i] + dist[j] <= limit`, then i pairs with everything from i + 1 to j. Add `j - i` and increase i. Otherwise decrease j.",
    ],
    proof="""
    Take any pair of chambers and the first removed chamber c on the way between them. Such a chamber exists, because all chambers are removed in the end. Until c is removed the whole way is intact, so both ends lie in the piece of c. If they lie in different directions from c, or one of them is c, the length of the way is d(a) + d(b), and the pair is counted once in the full list and in no direction list. A pair in the same direction from c is counted in the full list with a wrong length and subtracted again with the same wrong length. So it contributes 0 here and is counted correctly later. Every pair is therefore counted exactly once, with its true length.
    """,
    complexity="Each chamber takes part in at most log₂ n + 1 pieces. Sorting costs O(log n) per element, so O(n log² n) in total. Distances reach 10¹⁴, so C++ and Rust need 64 bits.",
    failure="Removing any chamber instead of the balance point. The counts stay right, but on a long corridor the work grows quadratically.",
    transfer_q="The tunnels are now all 1 metre long. How can you replace the sorting, and what is the cost then?",
)


def gen_e03(rng, i):
    n, q = rng.randint(1, 7), rng.randint(4, 14)
    out = [f"{n} {q}\n", " ".join(str(rng.randint(-5, 9)) for _ in range(n)) + "\n"]
    versions = 1
    for t in range(q):
        v = rng.randrange(versions)
        if t == q - 1 or rng.random() < 0.45:
            l = rng.randint(1, n)
            out.append(f"? {v} {l} {rng.randint(l, n)}\n")
        else:
            out.append(f"= {v} {rng.randint(1, n)} {rng.randint(-9, 9)}\n")
            versions += 1
    return "".join(out)


exercise(
    id="B09-E03", slot="guided", title="The budget with many branches", family="b09-branching-array-sums", skill="persistent-structures", level=2220, minutes=45,
    statement="""
    A club plans its budget: a list of `n` amounts, positive or negative. The first plan is version 0. Nobody ever overwrites a plan. Instead, anyone can take *any* existing version and derive a new one that differs in a single amount. The new version gets the next free number: 1, 2, 3 and so on.

    Handle `q` commands:

    - `= v i x`: create a new version from version v, in which amount number i is x.
    - `? v l r`: print the sum of the amounts l to r in version v.
    """,
    input="First line `n q`. Second line the amounts of version 0. Then the commands. At least one is a `?`. Every version that is mentioned exists already.",
    output="One line per `?`: the sum.",
    constraints="1 ≤ n, q ≤ 100,000, 1 ≤ l ≤ r ≤ n, amounts between −10^9 and 10^9",
    samples=["4 6\n5 -2 7 1\n= 0 2 10\n= 0 4 100\n= 1 1 0\n? 0 1 4\n? 2 2 4\n? 3 1 2\n"],
    tests=["1 3\n4\n= 0 1 9\n? 0 1 1\n? 1 1 1\n", "3 5\n1 2 3\n= 0 1 7\n= 1 1 8\n= 1 3 0\n? 3 1 3\n? 2 1 3\n", "2 1\n-1000000000 1000000000\n? 0 1 2\n",
           "5 6\n0 0 0 0 0\n= 0 3 5\n= 1 3 5\n= 0 5 1\n? 2 1 5\n? 3 3 5\n? 0 1 5\n",
           "120 150\n" + " ".join(str((x * 71) % 200 - 100) for x in range(120)) + "\n" + "".join(f"= {(t * t) // 7 % (t + 1)} {(t * 43) % 120 + 1} {(t * 97) % 301 - 150}\n" for t in range(80)) +
           "".join(f"? {(t * 29) % 81} {(l := (t * 17) % 100 + 1)} {l + (t * 7) % (121 - l)}\n" for t in range(70))],
    gen=gen_e03, n=14,
    solution="""
    import sys

    def main():
        data = sys.stdin.read().split()
        n, q = int(data[0]), int(data[1])
        size = 1
        while size < n:
            size *= 2
        # version 0 uses the usual numbering: children of i are 2i and 2i + 1
        total = [0] * size + [int(x) for x in data[2:2 + n]] + [0] * (size - n)
        for i in range(size - 1, 0, -1):
            total[i] = total[2 * i] + total[2 * i + 1]
        left = [2 * i if i < size else 0 for i in range(2 * size)]
        right = [2 * i + 1 if i < size else 0 for i in range(2 * size)]
        roots = [1]

        def derive(node, place, x):
            # copy the way from the root down to `place`, then repair the sums on the way back
            root = len(total)
            fresh = []
            half = size
            while True:
                new = len(total)
                total.append(total[node])
                left.append(left[node])
                right.append(right[node])
                fresh.append(new)
                half //= 2
                if half == 0:
                    break
                if place < half:
                    node = left[node]
                    left[new] = new + 1
                else:
                    place -= half
                    node = right[node]
                    right[new] = new + 1
            total[fresh[-1]] = x
            for v in reversed(fresh[:-1]):
                total[v] = total[left[v]] + total[right[v]]
            return root

        def before(node, end):
            # sum of the first `end` amounts of the version with this root
            if end == size:
                return total[node]
            answer, half = 0, size
            while half > 1:
                half //= 2
                if end >= half:
                    answer += total[left[node]]
                    end -= half
                    node = right[node]
                else:
                    node = left[node]
            return answer

        at, out = 2 + n, []
        for _ in range(q):
            v, a, b = int(data[at + 1]), int(data[at + 2]), int(data[at + 3])
            if data[at] == "=":
                roots.append(derive(roots[v], a - 1, b))
            else:
                out.append(before(roots[v], b) - before(roots[v], a - 1))
            at += 4
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    plans = [list(map(int, input().split()))]
    for _ in range(q):
        op, *rest = input().split()
        v, a, b = map(int, rest)
        if op == "=":
            copy = plans[v][:]
            copy[a - 1] = b
            plans.append(copy)
        else:
            print(sum(plans[v][a - 1:b]))
    """,
    wrong=[("changes the old version together with the new one", """
    n, q = map(int, input().split())
    plans = [list(map(int, input().split()))]
    for _ in range(q):
        op, *rest = input().split()
        v, a, b = map(int, rest)
        if op == "=":
            copy = plans[v]
            copy[a - 1] = b
            plans.append(copy)
        else:
            print(sum(plans[v][a - 1:b]))
    """), ("always derives from the latest version", """
    n, q = map(int, input().split())
    plans = [list(map(int, input().split()))]
    for _ in range(q):
        op, *rest = input().split()
        v, a, b = map(int, rest)
        if op == "=":
            copy = plans[-1][:]
            copy[a - 1] = b
            plans.append(copy)
        else:
            print(sum(plans[v][a - 1:b]))
    """), ("adds the new amount instead of replacing the old one", """
    n, q = map(int, input().split())
    plans = [list(map(int, input().split()))]
    for _ in range(q):
        op, *rest = input().split()
        v, a, b = map(int, rest)
        if op == "=":
            copy = plans[v][:]
            copy[a - 1] += b
            plans.append(copy)
        else:
            print(sum(plans[v][a - 1:b]))
    """)],
    hints=[
        "Version 5 can be based on version 2, and version 6 on version 2 as well. So the versions do not form a line. Which data does a new version really have to own?",
        "With 4 amounts and a binary tree of sums, a change of amount 2 alters three nodes: the leaf, its parent and the root. The right half of the tree is untouched.",
        "A node that exists is never changed again. A new version creates new nodes on the way from its root to the changed leaf, and points to old nodes everywhere else.",
        "Keep three growing lists: sum, left child, right child. Keep one more list with the root of each version. Copying a full list for each version would need up to 10¹⁰ numbers.",
        "derive(old node, place, x): append a copy of the old node. If it is a leaf, set the sum to x. Otherwise derive the child that contains the place, let the copy point to it, and recompute the sum.",
        "For a question start at `roots[v]` and use the child lists instead of 2i and 2i + 1. Everything else is the ordinary range sum.",
    ],
    proof="""
    Claim: the tree below `roots[v]` always shows the amounts of version v. It holds for version 0. When a version is derived, only new entries are appended, and the fields of earlier nodes are never written. So all older versions stay correct. The new root leads to copies along one path. At each copy, the child that does not contain the changed place is the old child, which is right because these amounts are equal in both versions. The other child is the next copy, and the last copy is the leaf with the value x. The sums on the path are recomputed from the leaf upwards, so each new node holds the sum of its two children. The question adds whole subtrees that lie before a position and therefore returns the sum of a beginning; the difference of two beginnings is the sum from l to r.
    """,
    complexity="O(log n) time per command. Memory O(n + q log n): at most 262,144 + 100,000 · 18 ≈ 2.1 million nodes. Sums reach 10¹⁴ and need 64 bits.",
    failure="Writing into a shared node. In Python `copy = plans[v]` does not copy a list, and in a node structure one careless assignment changes the past of several versions.",
    transfer_q="Add the command “= v w l r”: a new version equal to v, except that the amounts l to r come from version w. How many new nodes are needed?",
)


def gen_e04(rng, i):
    n = rng.randint(1, 9)
    k = rng.randint(1, min(n, 4))
    return f"{n} {k}\n" + "".join(f"{rng.randint(1, 9)} {rng.randint(0, 9)}\n" for _ in range(n))


exercise(
    id="B09-E04", slot="guided", title="Winding through the tapes", family="b09-tape-retrieval-partition", skill="divide-conquer-dp", level=2240, minutes=50,
    statement="""
    An archive writes `n` recordings onto at most `k` magnetic tapes. The order is fixed: the first tape gets the first few recordings, the next tape the following ones, and so on.

    To play a recording, the tape is wound from its beginning to the *end* of that recording. Recording i has the length `l` and is requested `f` times a year. After each request the tape is rewound, and rewinding costs nothing.

    Choose where each tape ends, so that the total winding length per year is as small as possible.
    """,
    input="First line `n k`. Then `n` lines `l f` in the fixed order.", output="The smallest total winding length.",
    constraints="1 ≤ k ≤ 20, 1 ≤ n ≤ 50,000, k ≤ n, 1 ≤ l ≤ 10^4, 0 ≤ f ≤ 10^4",
    samples=["4 2\n5 1\n3 4\n2 2\n6 3\n", "3 3\n4 2\n1 5\n9 1\n"],
    tests=["1 1\n7 3\n", "3 1\n2 1\n2 1\n2 1\n", "5 2\n9 0\n1 9\n1 9\n1 9\n1 9\n", "6 3\n1 1\n1 1\n1 1\n1 1\n1 1\n1 1\n", "4 2\n1 0\n1 0\n1 0\n1 0\n",
           "600 7\n" + "".join(f"{(x * 389) % 97 + 1} {(x * x) % 53}\n" for x in range(600))],
    gen=gen_e04, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        # A: total length, F: total requests, W: winding length if everything were on one tape
        A, F, W = [0], [0], [0]
        for i in range(2, 2 + 2 * n, 2):
            A.append(A[-1] + data[i])
            F.append(F[-1] + data[i + 1])
            W.append(W[-1] + data[i + 1] * A[-1])
        row = W[:]                                    # one tape
        for _ in range(k - 1):
            better = row[:]                           # an unused tape is allowed
            todo = [(1, n, 0, n - 1)]
            while todo:
                lo, hi, first, last = todo.pop()
                if lo > hi:
                    continue
                mid = (lo + hi) // 2
                best, cut = None, first
                w, f = W[mid], F[mid]
                for m in range(first, min(last, mid - 1) + 1):
                    value = row[m] + w - W[m] - A[m] * (f - F[m])
                    if best is None or value < best:
                        best, cut = value, m
                if best < better[mid]:
                    better[mid] = best
                todo.append((lo, mid - 1, first, cut))
                todo.append((mid + 1, hi, cut, last))
            row = better
        print(row[n])

    main()
    """,
    oracle="""
    n, k = map(int, input().split())
    rec = [tuple(map(int, input().split())) for _ in range(n)]
    INF = float("inf")
    best = [0] + [INF] * n
    for _ in range(k):
        after = [0] + [INF] * n
        for start in range(n):
            if best[start] == INF:
                continue
            length = cost = 0
            for end in range(start, n):
                length += rec[end][0]
                cost += length * rec[end][1]
                after[end + 1] = min(after[end + 1], best[start] + cost)
        best = [min(a, b) for a, b in zip(best, after)]
    print(best[n])
    """,
    wrong=[("gives every tape about the same total length", """
    n, k = map(int, input().split())
    rec = [tuple(map(int, input().split())) for _ in range(n)]
    whole = sum(l for l, _ in rec)
    length = cost = used = 0
    for l, f in rec:
        if length and length + l > whole / k and used < k - 1:
            used, length = used + 1, 0
        length += l
        cost += length * f
    print(cost)
    """), ("winds only to the beginning of a recording", """
    n, k = map(int, input().split())
    rec = [tuple(map(int, input().split())) for _ in range(n)]
    INF = float("inf")
    best = [0] + [INF] * n
    for _ in range(k):
        after = best[:]
        for s in range(n):
            if best[s] < INF:
                length = cost = 0
                for e in range(s, n):
                    cost += length * rec[e][1]
                    length += rec[e][0]
                    after[e + 1] = min(after[e + 1], best[s] + cost)
        best = after
    print(best[n])
    """), ("splits the tape with the largest saving, one after the other", """
    n, k = map(int, input().split())
    rec = [tuple(map(int, input().split())) for _ in range(n)]
    def cost(a, b):
        s = c = 0
        for l, f in rec[a:b]:
            s += l
            c += s * f
        return c
    cuts = [0, n]
    for _ in range(k - 1):
        opts = []
        for a, b in zip(cuts, cuts[1:]):
            whole = cost(a, b)
            opts += [(cost(a, m) + cost(m, b) - whole, m) for m in range(a + 1, b)]
        if opts:
            cuts = sorted(cuts + [min(opts)[1]])
    print(sum(cost(a, b) for a, b in zip(cuts, cuts[1:])))
    """)],
    hints=[
        "What does a recording cost if it is the third one on its tape? Which lengths count, and how often?",
        "First sample with the tape break after two recordings: 5·1 + 8·4 = 37 on the first tape, 2·2 + 8·3 = 28 on the second. Total 65. Try the other breaks.",
        "Let row[i] be the best cost of the first i recordings with a certain number of tapes. For one more tape: row'[i] = minimum over m < i of row[m] + cost(m, i). First make cost(m, i) computable in constant time.",
        "Three prefix sums do it: lengths A, requests F and W = Σ f·A. Then cost(m, i) = W[i] − W[m] − A[m]·(F[i] − F[m]).",
        "The best m never moves left when i grows. Compute the middle i first by trying its whole window. Then handle the left half with the window up to the best m, and the right half from it.",
        "Why it is monotone: moving the start from a to b saves (A[b] − A[a])·f for every later recording. The more recordings follow, the larger the saving, so a later start becomes more attractive.",
    ],
    proof="""
    With A, F and W as in the hints, the cost of putting m+1 … i on one tape is Σ f_t·(A[t] − A[m]) = W[i] − W[m] − A[m]·(F[i] − F[m]). For a < b ≤ c < d the difference [cost(a, d) + cost(b, c)] − [cost(a, c) + cost(b, d)] equals (A[b] − A[a])·(F[d] − F[c]), which is ≥ 0, because lengths and requests are not negative. This is the quadrangle inequality. If b is at least as good as a for the end c, adding the inequality shows that b is at least as good for the end d. So some best cut for a larger end is never left of a best cut for a smaller end. The windows passed to the two halves therefore always contain a best cut, and the search returns the same minimum as the full comparison. Unused tapes are covered by starting from the previous row.
    """,
    complexity="O(k·n log n): about 19 · 50,000 · 17 ≈ 1.6·10⁷ trials. The full comparison needs 2.4·10¹⁰. Costs reach 5·10⁴ · 10⁴ · 5·10⁸ = 2.5·10¹⁷, so use 64 bits.",
    failure="Using the monotone window without checking the inequality. It holds here only because no length and no request count is negative.",
    transfer_q="Rewinding now costs as much as winding, but only the difference to the current position is wound when requests follow each other in random order. Does the cost still depend on a contiguous group only? Does the inequality still hold?",
)

from authoring import exercise


def gen_e13(rng, i):
    if i < 11:
        n, k = rng.randint(1, 9), rng.randint(1, 4)
        days, top = [6, 10, 14][i % 3], [5, 9, 30][i % 3]
    else:
        n, k = 40, i - 9
        days, top = 60, 1000
    rows = []
    for _ in range(n):
        s = rng.randint(1, days - 1)
        e = rng.randint(s + 1, min(days, s + [days, 5][i % 2]))
        rows.append(f"{s} {e} {rng.randint(1, top) * (e - s if rng.random() < 0.5 else 1)}\n")
    return f"{n} {k}\n" + "".join(rows)


exercise(
    id="B11-E13", slot="checkpoint", title="Cameras for hire", family="b11-camera-bookings", skill="min-cost-flow", level=2680, minutes=75,
    statement="""
    A small shop hires out `k` cameras of the same type. For the coming season there are `n` requests. Request `i` wants one camera from the morning of day `s_i` until the morning of day `e_i` and pays `w_i` euros. A camera that comes back in the morning can go out again on the same day.

    The shop accepts or rejects each request as a whole. A customer keeps the same camera all the time, and no camera can be with two customers at once.

    What is the largest sum the shop can earn?
    """,
    input="First line `n` and `k`. Then `n` lines `s_i e_i w_i`.",
    output="The largest possible sum.",
    constraints="1 ≤ n ≤ 2000, 1 ≤ k ≤ 100, 1 ≤ s_i < e_i ≤ 10^9, 1 ≤ w_i ≤ 10^6",
    samples=["5 2\n1 4 5\n2 6 9\n3 5 4\n4 8 6\n5 9 7\n", "3 1\n1 3 2\n3 5 2\n2 4 3\n"],
    tests=["1 1\n1 1000000000 1000000\n", "3 100\n1 5 1\n1 5 2\n1 5 3\n", "4 2\n1 5 4\n1 5 4\n1 5 4\n1 5 5\n", "4 1\n1 10 10\n1 4 4\n4 7 4\n7 10 4\n", "6 2\n1 3 6\n2 5 8\n4 7 6\n6 9 8\n1 9 13\n3 6 5\n", "5 2\n1 4 5\n3 6 5\n5 8 5\n7 10 5\n2 9 11\n",
           "7 2\n1 3 3\n2 4 3\n3 5 3\n4 6 3\n1 6 7\n2 5 5\n1 2 1\n"],
    gen=gen_e13, n=13,
    solution="""
    import sys
    from heapq import heappush, heappop

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        days = sorted(set(data[2::3]) | set(data[3::3]))
        number = {d: i for i, d in enumerate(days)}
        last = len(days) - 1
        out = [[] for _ in days]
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

        for v in range(last):
            link(v, v + 1, k, 0)
        for i in range(2, 2 + 3 * n, 3):
            link(number[data[i]], number[data[i + 1]], 1, -data[i + 2])
        far = float("inf")
        height = [0] + [far] * last
        for v in range(last):
            for e in out[v]:
                if room[e]:
                    height[to[e]] = min(height[to[e]], height[v] + price[e])
        earned, left = 0, k
        while left and height[last] < 0:
            dist = [far] * (last + 1)
            via = [-1] * (last + 1)
            dist[0] = 0
            heap = [(0, 0)]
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
            for v in range(last + 1):
                height[v] += dist[v]
            push, v = left, last
            while v:
                push = min(push, room[via[v]])
                v = to[via[v] ^ 1]
            v = last
            while v:
                room[via[v]] -= push
                room[via[v] ^ 1] += push
                v = to[via[v] ^ 1]
            left -= push
            earned -= push * height[last]
        print(earned)

    main()
    """,
    oracle="""
    n, k = map(int, input().split())
    wishes = sorted(tuple(map(int, input().split())) for _ in range(n))
    # state: the days on which the k cameras are free again
    best = {(0,) * min(k, n): 0}
    for s, e, w in wishes:
        new = dict(best)
        for free, money in best.items():
            free = tuple(max(f, s) for f in free)
            if money > new.get(free, -1):
                new[free] = money
            if free[0] <= s:
                busy = tuple(sorted(free[1:] + (e,)))
                if money + w > new.get(busy, -1):
                    new[busy] = money + w
        best = {}
        for free, money in new.items():
            free = tuple(sorted(max(f, s) for f in free))
            best[free] = max(best.get(free, 0), money)
    print(max(best.values()))
    """,
    wrong=[("accepts the best paid requests first", """
    n, k = map(int, input().split())
    wishes = sorted((tuple(map(int, input().split())) for _ in range(n)), key=lambda t: -t[2])
    taken, money = [], 0
    for s, e, w in wishes:
        points = [s] + [a for a, b, _ in taken if s < a < e]
        if all(sum(a <= p < b for a, b, _ in taken) < k for p in points):
            taken.append((s, e, w))
            money += w
    print(money)
    """), ("fills one camera as well as possible, then the next", """
    from bisect import bisect_right
    n, k = map(int, input().split())
    wishes = sorted((tuple(map(int, input().split())) for _ in range(n)), key=lambda t: t[1])
    money = 0
    for _ in range(k):
        ends = [t[1] for t in wishes]
        best = [(0, ())]
        for i, (s, e, w) in enumerate(wishes):
            before = best[bisect_right(ends, s, 0, i)]
            best.append(max(best[-1], (before[0] + w, before[1] + (i,)), key=lambda t: t[0]))
        money += best[-1][0]
        gone = set(best[-1][1])
        wishes = [t for i, t in enumerate(wishes) if i not in gone]
        if not wishes:
            break
    print(money)
    """)],
    hints=[
        "When can a set of requests be served by k cameras? Find a condition that does not mention single cameras.",
        "One camera, requests 1–3 for 2 euros, 3–5 for 2 euros, 2–4 for 3 euros. The best paid one is not part of the best plan. With two cameras, the best plan of the first camera may be wrong as well.",
        "Follow a single camera through the season. Each morning it is either in the shop or goes to a customer and turns up again at a later morning.",
        "Let the cameras be k units that travel along the days. Waiting costs nothing and has room for all of them. A request is a jump from s to e with room for one unit and the price −w.",
        "Use only the days that occur. The first potentials come from one pass in day order, since all edges lead forward. Then up to k times: Dijkstra with corrected prices, push along the path, update. Stop when a path no longer brings money.",
        "`link(v, v + 1, k, 0)` for neighbouring days, `link(day[s], day[e], 1, -w)` for each request. The last height is the price of the next path. It grows from round to round.",
    ],
    proof="A plan gives each camera a path from the first day to the last: it waits, or it jumps from s to e with an accepted request. These k paths together are a flow of k units in which each request edge carries at most one unit, and the price is minus the earnings. Conversely, a whole-numbered flow of k units in this network without cycles splits into k paths. Give each path to one camera. The request edges on it follow each other in time, so the camera is never needed twice, and each request is served by one camera. So the largest sum is minus the lowest price of a flow of k units. The first potentials are the true distances, because every edge leads to a later day and all edges into a day are looked at before those out of it. So all corrected prices are at least 0 at the start. Successive shortest paths keep the flow cheapest for its size, and the price of the paths never falls from one round to the next. As soon as a path costs 0, all later ones cost at least 0, and since waiting is free, exactly 0. Stopping there is right.",
    complexity="At most k rounds of Dijkstra on up to 2n nodes and 3n edges: O(k n log n). For n = 2000 and k = 100 these are 100 rounds on 4000 nodes. The network does not grow with the length of the season.",
    failure="Planning camera by camera. The best plan for one camera can take a request that would fit better between two others.",
    transfer_q="Each camera must now spend one full day in the shop for cleaning after each booking. What changes in the network? And if only every second customer causes cleaning?",
)


def gen_e14(rng, i):
    big = i >= 11
    n = 400 if big else rng.randint(1, 9)
    q = 110 if big else rng.randint(1, 6)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    rows = []
    for v in range(1, n):
        low = 0 if i % 3 == 0 else max(0, v - 2)
        rows.append(f"{label[rng.randint(low, v - 1)]} {label[v]} {rng.randint(1, 60 if big else 5)}\n")
    rng.shuffle(rows)
    for _ in range(q):
        k = rng.randint(1, min(n, 14))
        rows.append(f"{k} " + " ".join(f"{v} {rng.randint(1, 1500 if big else 7)}" for v in rng.sample(range(1, n + 1), k)) + "\n")
    return f"{n} {q}\n" + "".join(rows)


exercise(
    id="B11-E14", slot="checkpoint", title="One cable network per season", family="b11-network-worth-building", skill="virtual-trees", level=2720, minutes=80,
    statement="""
    `n` villages are connected by n − 1 roads, so that there is exactly one way between any two of them. A company can lay a cable along a road. That costs as much as the road is long.

    Each season some villages offer a payment for a connection. The company then builds one single network. It may begin in any village, and it must hang together: it consists of some villages and of roads between them, and every village of the network can be reached inside it. The company receives the payments of all villages in the network that made an offer. It may lead cables through villages that pay nothing. A network of a single village needs no cable.

    At the end of each season everything is removed again. What is the largest profit in each of the `q` seasons?
    """,
    input="First line `n` and `q`. Then n − 1 lines `a b len`. Then `q` lines: the number `k` of offers, followed by `k` pairs `v r`: village `v` offers `r` euros. Within one season each village makes at most one offer.",
    output="One number per season: payments minus cable costs, as large as possible.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ len, r ≤ 10^9, k ≥ 1. All k together are at most 2·10^5.",
    samples=["7 3\n1 2 3\n1 3 1\n2 4 2\n2 5 5\n3 6 4\n3 7 1\n3 4 4 5 6 6 3\n2 7 2 1 3\n4 4 3 5 7 6 9 7 1\n"],
    tests=["1 2\n1 1 5\n1 1 1000000000\n", "2 2\n1 2 5\n2 1 5 2 5\n2 1 6 2 7\n", "4 1\n1 2 3\n1 3 3\n1 4 3\n3 2 5 3 5 4 5\n", "5 2\n1 2 1\n2 3 1\n3 4 1\n4 5 1\n3 1 2 3 1 5 2\n2 1 3 5 3\n", "6 1\n1 2 3\n2 3 3\n2 4 3\n1 5 3\n5 6 3\n4 3 5 4 5 6 4 1 1\n",
           "4 1\n4 3 1000000000\n3 2 1000000000\n2 1 1000000000\n4 1 1000000000 2 1000000000 3 1000000000 4 1000000000\n"],
    gen=gen_e14, n=13,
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
            return min(table[level][a + 1], table[level][b - (1 << level) + 1])

        out = []
        for _ in range(q):
            k = data[p]
            offer = {}
            for j in range(p + 1, p + 1 + 2 * k, 2):
                offer[place[data[j]]] = data[j + 1]
            p += 1 + 2 * k
            homes = sorted(offer)
            nodes = sorted(set(homes) | {meet(a, b) for a, b in zip(homes, homes[1:])})
            worth = {v: offer.get(v, 0) for v in nodes}
            for i in range(len(nodes) - 1, 0, -1):
                v = nodes[i]
                up = meet(nodes[i - 1], v)
                gain = worth[v] - far[v] + far[up]
                if gain > 0:
                    worth[up] += gain
            out.append(max(worth.values()))
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    roads = []
    p = 2
    for _ in range(n - 1):
        roads.append((data[p] - 1, data[p + 1] - 1, data[p + 2]))
        p += 3
    if n <= 10:
        # every set of villages: it hangs together if it contains (size - 1) roads
        parts = []
        for part in range(1, 1 << n):
            inside = [length for a, b, length in roads if part >> a & 1 and part >> b & 1]
            if len(inside) == bin(part).count("1") - 1:
                parts.append((part, sum(inside)))
    else:
        near = [[] for _ in range(n)]
        for a, b, length in roads:
            near[a].append((b, length))
            near[b].append((a, length))
        order, up = [n - 1], {n - 1: (n - 1, 0)}
        for v in order:
            for w, length in near[v]:
                if w not in up:
                    up[w] = (v, length)
                    order.append(w)
    for _ in range(q):
        k = data[p]
        offer = [0] * n
        for j in range(p + 1, p + 1 + 2 * k, 2):
            offer[data[j] - 1] = data[j + 1]
        p += 1 + 2 * k
        if n <= 10:
            print(max(sum(offer[v] for v in range(n) if part >> v & 1) - cost for part, cost in parts))
        else:
            for v in reversed(order[1:]):
                offer[up[v][0]] += max(0, offer[v] - up[v][1])
            print(max(offer))
    """,
    wrong=[("starts at the best village and adds villages that pay for their own way", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = [[] for _ in range(n + 1)]
    p = 2
    for _ in range(n - 1):
        a, b, length = data[p:p + 3]
        near[a].append((b, length))
        near[b].append((a, length))
        p += 3
    for _ in range(q):
        k = data[p]
        offer = dict(zip(data[p + 1:p + 1 + 2 * k:2], data[p + 2:p + 2 + 2 * k:2]))
        p += 1 + 2 * k
        start = max(offer, key=offer.get)
        part, profit = {start}, offer.pop(start)
        while True:
            dist, came, todo = dict.fromkeys(part, 0), {}, list(part)
            while todo:
                v = todo.pop()
                for w, length in near[v]:
                    if w not in dist:
                        dist[w], came[w] = dist[v] + length, v
                        todo.append(w)
            good = [v for v in offer if v in part or offer[v] > dist[v]]
            if not good:
                break
            v = max(good, key=lambda v: offer[v] - dist[v])
            profit += offer.pop(v) - dist[v]
            while v not in part:
                part.add(v)
                v = came[v]
        print(profit)
    """), ("connects either all villages with offers or only the best one", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = [[] for _ in range(n + 1)]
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
        offer = dict(zip(data[p + 1:p + 1 + 2 * k:2], data[p + 2:p + 2 + 2 * k:2]))
        p += 1 + 2 * k
        count = dict.fromkeys([0] + order, 0)
        cost = 0
        for v in reversed(order):
            count[v] += v in offer
            if 0 < count[v] < k:
                cost += up[v][1]
            count[up[v][0]] += count[v]
        print(max(max(offer.values()), sum(offer.values()) - cost))
    """), ("counts only networks that go down from village 1 and forgets the best part below", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = [[] for _ in range(n + 1)]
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
        worth = [0] * (n + 1)
        for j in range(p + 1, p + 1 + 2 * k, 2):
            worth[data[j]] = data[j + 1]
        p += 1 + 2 * k
        for v in reversed(order[1:]):
            worth[up[v][0]] += max(0, worth[v] - up[v][1])
        print(worth[1])
    """)],
    hints=[
        "Solve a single season first, and take your time: all n villages may be looked at. Which value would you compute for each village?",
        "A village in the middle pays nothing, and three villages around it, each 3 away, offer 5 each. No pair pays for its cable: 5 + 5 − 6 = 4 is less than the 5 of a single village. What about all three?",
        "Let worth(v) be the best profit of a network whose highest village is v. It is the offer of v plus, for each branch below, worth(child) − length, if this is positive.",
        "Villages without an offer that lie on an unbranched stretch never change a decision. So for one season only the villages with offers and the places where their ways meet matter: at most 2k − 1.",
        "Sort the offering villages by the time of first visit, add the meeting points of neighbours, remove duplicates. Go through this list backwards, and pass max(0, worth − distance to the parent) on to the parent. The answer is the largest worth.",
        "`gain = worth[v] - far[v] + far[up]`, and `if gain > 0: worth[up] += gain`. The parent is the meeting point with the entry before it.",
    ],
    proof="Every network has exactly one village v that is highest, seen from village 1. Below v it consists of independent parts, one for each branch it enters. For a branch over the child c, the best contribution is worth(c) − length, or 0 if the branch is not entered. So worth(v) = offer(v) + Σ max(0, worth(c) − length), and the answer is the maximum over all v. Now the small tree. Take a stretch between a node x of the small tree and its parent y. A village z strictly between has no offer, and only the branch towards x contains offers. So worth(z) = max(0, worth of the next village below − length). Applying this along the stretch gives max(0, worth(x) − distance) at y, because once the value has reached 0 it stays 0, and otherwise the lengths add up. The villages z themselves are never better than x. Branches without any offer contribute 0. So the maximum over the small tree with total distances equals the maximum over the whole tree. In reverse visiting order every node is finished before it is passed on.",
    complexity="O(n log n) once for the table of minima, then O(k log k) per season. Together O((n + K) log n) for K = Σk. Values reach 2·10^14.",
    failure="Growing the network village by village and demanding that each new village pays for its own cable. Several villages can share a cable that none of them could pay alone.",
    transfer_q="The company now has to include one particular village in every season, a different one each time. How do you get this answer from the same small tree? What do you need besides the values from below?",
)


def gen_e15(rng, i):
    if i < 9:
        n = rng.randint(1, 7)
        sizes = [s for s in range(1, n + 2) if rng.random() < 0.55] or [n]
    elif i < 12:
        n = [30, 55, 70][i - 9]
        sizes = [s for s in range(1, n + 1) if rng.random() < [0.5, 0.2, 0.9][i - 9]]
    else:
        n = 64
        sizes = [1, 2, 4, 8, 16, 32, 64]
    rng.shuffle(sizes)
    return f"{n} {len(sizes)}\n{' '.join(map(str, sizes))}\n"


exercise(
    id="B11-E15", slot="checkpoint", title="Rings of gifts", family="b11-gift-rings", skill="generating-functions", level=2700, minutes=70,
    statement="""
    `n` different people draw lots for presents. Everybody gives exactly one present and receives exactly one. It can happen that somebody draws their own name.

    If you follow the presents from giver to receiver, you always come back to the start. So the people fall into *rings*. A ring of size 1 is a person with their own present. In a ring of size 2, two people give to each other.

    The organiser accepts a draw only if the size of *every* ring is on their list of `k` permitted sizes.

    How many draws are accepted? And how many rings do all accepted draws have together? Two draws are different if somebody gives their present to a different person.
    """,
    input="First line `n` and `k`. Second line the `k` permitted sizes, all different.",
    output="Two numbers modulo 998,244,353: the number of accepted draws, and the total number of rings in them.",
    constraints="1 ≤ n ≤ 5000, 1 ≤ k ≤ 5000, every size is between 1 and 10^9",
    samples=["4 2\n1 3\n", "3 1\n2\n"],
    tests=["1 1\n1\n", "1 1\n5\n", "2 2\n2 1\n", "5 1\n5\n", "6 3\n2 3 1000000000\n", "7 7\n7 6 5 4 3 2 1\n", "8 2\n4 2\n", "8 1\n3\n"],
    gen=gen_e15, n=13,
    solution="""
    from operator import mul

    MOD = 998244353

    def main():
        n, k = map(int, input().split())
        sizes = [s for s in map(int, input().split()) if s <= n]
        inverse = [0, 1] + [0] * n
        for j in range(2, n + 1):
            inverse[j] = (MOD - MOD // j) * inverse[MOD % j] % MOD
        # back[n - s] tells whether size s is permitted
        back = [0] * n
        for s in sizes:
            back[n - s] = 1
        share = [1]
        for m in range(1, n + 1):
            share.append(sum(map(mul, back[n - m:], share)) * inverse[m] % MOD)
        rings = sum(inverse[s] * share[n - s] for s in sizes)
        everything = 1
        for j in range(2, n + 1):
            everything = everything * j % MOD
        print(share[n] * everything % MOD, rings * everything % MOD)

    main()
    """,
    oracle="""
    from itertools import permutations
    n, k = map(int, input().split())
    sizes = set(map(int, input().split()))
    MOD = 998244353
    if n <= 7:
        draws = total = 0
        for gives_to in permutations(range(n)):
            seen, rings, fine = set(), 0, True
            for start in range(n):
                size, v = 0, start
                while v not in seen:
                    seen.add(v)
                    v = gives_to[v]
                    size += 1
                if size:
                    rings += 1
                    fine = fine and size in sizes
            if fine:
                draws += 1
                total += rings
        print(draws % MOD, total % MOD)
    else:
        # ways[m][r]: accepted draws of m people with exactly r rings; person m sits in a ring with s - 1 others
        ways = [[1] + [0] * n]
        for m in range(1, n + 1):
            row = [0] * (n + 1)
            orders = 1
            for s in range(1, m + 1):
                if s in sizes:
                    for r, w in enumerate(ways[m - s][:m - s + 1]):
                        row[r + 1] += orders * w
                orders *= m - s
            ways.append(row)
        print(sum(ways[n]) % MOD, sum(r * w for r, w in enumerate(ways[n])) % MOD)
    """,
    wrong=[("counts each draw once for every ring", """
    MOD = 998244353
    n, k = map(int, input().split())
    sizes = [s for s in map(int, input().split()) if s <= n]
    a = [1]
    for m in range(1, n + 1):
        orders, total, member = 1, 0, set(sizes)
        for s in range(1, m + 1):
            orders = orders * (m - s + 1) % MOD
            if s in member:
                total += orders * pow(s, MOD - 2, MOD) * a[m - s]
        a.append(total % MOD)
    print(a[n], a[n])
    """), ("treats a ring and its mirror image as the same", """
    MOD = 998244353
    n, k = map(int, input().split())
    sizes = set(map(int, input().split()))
    half = (MOD + 1) // 2
    a, t = [1], [0]
    for m in range(1, n + 1):
        orders, draws, rings = 1, 0, 0
        for s in range(1, m + 1):
            if s in sizes:
                w = orders * (half if s > 2 else 1) % MOD
                draws += w * a[m - s]
                rings += w * (a[m - s] + t[m - s])
            orders = orders * (m - s) % MOD
        a.append(draws % MOD)
        t.append(rings % MOD)
    print(a[n], t[n])
    """), ("counts only the sizes of the rings, not who sits where", """
    MOD = 998244353
    n, k = map(int, input().split())
    ways, rings = [1] + [0] * n, [0] * (n + 1)
    for s in map(int, input().split()):
        for m in range(s, n + 1):
            rings[m] = (rings[m] + rings[m - s] + ways[m - s]) % MOD
            ways[m] = (ways[m] + ways[m - s]) % MOD
    print(ways[n], rings[n])
    """)],
    hints=[
        "How many different rings can s particular people form? Test your formula with s = 1, 2 and 3.",
        "Four people, sizes 1 and 3: all alone (1 draw, 4 rings), or one person alone and three in a ring (4 · 2 = 8 draws with 2 rings each). So 9 draws and 20 rings.",
        "The people are different, so divide by n! and count shares. A ring of size s contributes 1/s, because (s − 1)! / s! = 1/s. Sets of rings then become the exponential of the series of a single ring.",
        "Let C be the sum of x^s / s over all permitted s, and A = e^C. From A' = C' · A you get a formula in which the fractions 1/s have disappeared.",
        "share(0) = 1 and m · share(m) = Σ share(m − s) over permitted s ≤ m. For the rings: pick out one ring of a draw, the rest is any accepted draw. This is the product C · A.",
        "Draws = n! · share(n). Rings = n! · Σ (1/s) · share(n − s). Leave out sizes above n.",
    ],
    proof="From s people you can form s!/s = (s − 1)! rings: s! orders, of which s turns each describe the same ring. Let a(m) be the number of accepted draws for m people and share(m) = a(m)/m!. Look at one fixed person. If their ring has size s, choose the order of the others in it in (m − 1)(m − 2)…(m − s + 1) = (m − 1)!/(m − s)! ways, and an accepted draw for the remaining m − s people. So a(m) = Σ (m − 1)!/(m − s)! · a(m − s). Dividing by (m − 1)! gives m · share(m) = Σ share(m − s). For the total number of rings, count pairs of an accepted draw and one marked ring in it. Every draw occurs in as many pairs as it has rings. The marked ring of size s can be chosen in C(n, s) · (s − 1)! ways, the rest in a(n − s) ways. The product is n!/(s · (n − s)!) · a(n − s) = n! · share(n − s)/s. Summing over s gives the second formula. All divisors are at most 5000 and so invertible modulo the prime.",
    complexity="O(n · min(k, n)) additions and O(n) inverses. For n = 5000 these are at most 12.5 million products with 0 or 1. A table by people and number of rings needs O(n² · k).",
    failure="Taking the number of draws for the number of rings after fixing one person's ring. That counts exactly one ring per draw.",
    transfer_q="How do you get the sum of the *squares* of the numbers of rings, which is needed for the spread around the average? Mark two rings, equal or different.",
)

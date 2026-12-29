from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e16(rng, i):
    if i < 11:
        n = rng.randint(2, 12)
    else:
        n = 400
    shape = i % 3
    rows = []
    for v in range(2, n + 1):
        p = rng.randint(1, v - 1) if shape == 0 else rng.randint(max(1, v - 3), v - 1) if shape == 1 else rng.randint(1, max(1, v // 3))
        rows.append((p, v))
    name = list(range(1, n + 1))
    rng.shuffle(name)
    rng.shuffle(rows)
    return f"{n}\n" + "".join(f"{name[a - 1]} {name[b - 1]}\n" for a, b in rows)


E16 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n = data[0]
    near = [[] for _ in range(n + 1)]
    for j in range(1, 2 * n - 1, 2):
        near[data[j]].append(data[j + 1])
        near[data[j + 1]].append(data[j])
    tour = []
    stack = [(1, 0, 0, False)]
    while stack:
        v, parent, odd, leaving = stack.pop()
        if leaving:
            tour.append(v)
            continue
        if odd:
            stack.append((v, parent, odd, True))
        else:
            tour.append(v)
        for w in near[v]:
            if w != parent:
                stack.append((w, v, 1 - odd, False))
    print(*tour)

main()
"""

exercise(
    id="B12-E16", slot="checkpoint", title="The night guard's round", family="b12-three-hop-round", skill="constructive-proof", level=2870, minutes=70,
    statement="""
    A museum has `n` rooms joined by corridors. Between any two rooms there is exactly one route. The night guard has to sign a sheet in every room exactly once and return to the room where the round began.

    Between two signatures the guard may walk through at most **three** corridors, passing rooms without signing. The same limit holds for the way from the last room back to the first.

    Plan such a round.
    """,
    input="First line `n`. Then `n − 1` lines `a b`, one per corridor.",
    output="The `n` rooms in the order of the signatures. Any correct order is accepted. A correct round always exists.",
    constraints="1 ≤ n ≤ 2·10^5",
    samples=["7\n1 2\n2 3\n1 4\n4 5\n1 6\n6 7\n"],
    tests=["1\n", "2\n2 1\n", "3\n1 2\n2 3\n", "6\n1 2\n2 3\n3 4\n4 5\n5 6\n", "7\n4 1\n4 2\n4 3\n4 5\n4 6\n4 7\n",
           "10\n1 2\n2 3\n3 4\n1 5\n5 6\n6 7\n1 8\n8 9\n9 10\n"],
    gen=gen_e16, n=12,
    solution=E16,
    oracle=r"""
    import sys
    sys.setrecursionlimit(10000)
    n = int(input())
    near = {v: [] for v in range(1, n + 1)}
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b)
        near[b].append(a)

    def walk(u, v):
        # all rooms on both sides of corridor u-v, starting in u and ending in v
        def side(x, other):
            y = next((y for y in near[x] if y != other), None)
            if y is None:
                return [x]
            near[x].remove(y)
            near[y].remove(x)
            return sidewalk(x, y, other)
        return side(u, v) + side(v, u)[::-1]

    def sidewalk(x, y, other):
        # x keeps its remaining corridors except the one to `other`; y hangs below x
        near[x].append(y)
        near[y].append(x)
        near[x].remove(other)
        near[other].remove(x)
        path = walk(x, y)
        near[x].append(other)
        near[other].append(x)
        return path

    if n == 1:
        print(1)
    else:
        print(*walk(1, near[1][0]))
    """,
    checker=r"""
    def check(inp, out, expected):
        d = list(map(int, inp.split()))
        n = d[0]
        try:
            tour = [int(x) for x in out.split()]
        except ValueError:
            return False
        if sorted(tour) != list(range(1, n + 1)):
            return False
        near = [[] for _ in range(n + 1)]
        for j in range(1, 2 * n - 1, 2):
            near[d[j]].append(d[j + 1])
            near[d[j + 1]].append(d[j])
        parent, depth, order = [0] * (n + 1), [0] * (n + 1), [1]
        for v in order:
            for w in near[v]:
                if w != parent[v]:
                    parent[w], depth[w] = v, depth[v] + 1
                    order.append(w)
        for i in range(n):
            a, b, steps = tour[i - 1], tour[i], 0
            while a != b and steps <= 3:
                if depth[a] < depth[b]:
                    a, b = b, a
                a = parent[a]
                steps += 1
            if a != b or steps > 3:
                return False
        return True
    """,
    wrong=[("signs every room when it is first entered", swap(E16, "        if odd:\n", "        if False:\n")),
           ("signs every room when it is left for the last time", swap(E16, "        if odd:\n", "        if True:\n")),
           ("goes ring by ring around room 1", r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    near = [[] for _ in range(n + 1)]
    for j in range(1, 2 * n - 1, 2):
        near[data[j]].append(data[j + 1])
        near[data[j + 1]].append(data[j])
    order, seen = [1], {1}
    for v in order:
        for w in near[v]:
            if w not in seen:
                seen.add(w)
                order.append(w)
    print(*order)
    """)],
    hints=[
        "On a row of rooms 1–2–3–4–5–6 a guard who signs everything on the way out is far from the start at the end. Which rooms should be left for the way back?",
        "On the row, sign 1, 3, 5 on the way out and 6, 4, 2 on the way back. No step is longer than two corridors. What could *out* and *back* mean in a tree?",
        "Demand more than the task asks for. For a part of the tree hanging below room v, look for an order that begins in v and ends in a child of v. Or the reverse: it begins in a child of v and ends in v.",
        "One depth-first walk with its own stack is enough. Each room is signed either when it is entered or when it is left, and only the parity of its depth decides.",
        "Start in room 1 with depth 0. At even depth sign on entering. At odd depth sign on leaving, after all rooms below. Then check the gaps between neighbouring parts.",
        "On the stack an odd room is pushed again as *leaving* before its children. When this entry comes up, all rooms below are finished: `if odd: stack.append((v, parent, odd, True))`.",
    ],
    proof="""
    Let P(v) be the order for the part below v that signs v first (even depth), and Q(v) the one that signs v last (odd depth). With children c₁ … c_r:
    P(v) = v, Q(c₁), …, Q(c_r) and Q(v) = P(c₁), …, P(c_r), v.

    **Lemma.** P(v) begins in v and ends in a child of v, or is just v. Q(v) begins in a child of v and ends in v, or is just v. Inside both, consecutive rooms are at most three corridors apart.

    **Proof by induction on the size of the part.** A single room is clear.

    *P(v).* From v to the beginning of Q(c₁): that is c₁ or a child of c₁, at most 2 corridors. From the end of Q(c_i), which is c_i, to the beginning of Q(c_{i+1}), which is c_{i+1} or a child of it: at most 1 + 1 + 1 = 3. The last room is c_r, a child of v.

    *Q(v).* It begins with P(c₁), so with c₁, a child of v. From the end of P(c_i), which is c_i or a child of it, to c_{i+1}: at most 3. From the end of P(c_r) to v: at most 2. The last room is v.

    **Whole round.** The answer is P(1). For n ≥ 2 it begins in room 1 and ends in a child of room 1, so the way back is one corridor. The depth-first walk with parity produces exactly P(1), and each room is signed once.
    """,
    complexity="O(n) time and memory. The walk uses its own stack, because a row of 2·10^5 rooms would break recursion.",
    failure="Trying to prove the bare statement by induction. *The part below v has a round* is too weak: the rounds of two children cannot be joined with short steps. The start and the end of each partial order must be part of the claim.",
    transfer_q="Why can the limit not be lowered to two corridors? Find the smallest tree for which no round exists.",
)


def gen_e17(rng, i):
    n = rng.randint(1, 9) if i < 11 else 60
    v = rng.choice([1, 2, 3])
    span = [6, 10, 14][i % 3] if i < 11 else 60
    return f"{n} {v}\n" + "".join(f"{rng.randint(0, span)} {rng.randint(-span, span)}\n" for _ in range(n))


exercise(
    id="B12-E17", slot="checkpoint", title="Photographers on the coast road", family="b12-fewest-photographers", skill="uncommon-reductions", level=2850, minutes=60,
    statement="""
    Along a straight coast road `n` moments are worth a photo. Moment `i` happens at time `t_i` at road position `x_i`. A photographer who is at the right position at the right time gets the picture at once, and can take several pictures at the same time and place.

    Photographers ride scooters along the road, in both directions, at up to `v` metres per second. Each of them may begin the day anywhere. What is the smallest number of photographers that can capture all moments?
    """,
    input="First line `n` and `v`. Then `n` lines `t_i x_i`, in no particular order.",
    output="The smallest number of photographers.",
    constraints="1 ≤ n ≤ 2·10^5, 1 ≤ v ≤ 10^9, 0 ≤ t_i ≤ 10^9, −10^9 ≤ x_i ≤ 10^9. Moments may coincide.",
    samples=["5 1\n0 0\n0 10\n5 5\n10 -5\n12 12\n"],
    tests=["1 5\n3 -3\n", "4 2\n1 1\n1 1\n1 2\n1 2\n", "3 1\n0 0\n1 1\n2 2\n", "4 1000000000\n0 -1000000000\n1 0\n2 1000000000\n2 -1000000000\n",
           "6 1\n0 0\n1 5\n2 10\n3 5\n4 0\n9 5\n", "5 1\n0 0\n0 1\n0 2\n0 3\n4 1\n"],
    gen=gen_e17, n=14,
    solution=r"""
    import sys
    from bisect import bisect_left

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, v = data[0], data[1]
        turned = sorted((v * data[j] - data[j + 1], v * data[j] + data[j + 1]) for j in range(2, 2 + 2 * n, 2))
        tails = []                      # tails[c]: largest possible last value of a falling row of length c + 1, negated
        for _, b in turned:
            at = bisect_left(tails, -b)
            if at == len(tails):
                tails.append(-b)
            else:
                tails[at] = -b
        print(len(tails))

    main()
    """,
    oracle=r"""
    n, v = map(int, input().split())
    p = sorted(tuple(map(int, input().split())) for _ in range(n))
    after = [[j for j in range(i + 1, n) if abs(p[j][1] - p[i][1]) <= v * (p[j][0] - p[i][0])] for i in range(n)]
    # each photographer is a chain; every "next picture" link saves one person
    before = [None] * n

    def link(i, tried):
        for j in after[i]:
            if j not in tried:
                tried.add(j)
                if before[j] is None or link(before[j], tried):
                    before[j] = i
                    return True
        return False

    print(n - sum(link(i, set()) for i in range(n)))
    """,
    wrong=[("sends the first photographer who can make it", r"""
    n, v = map(int, input().split())
    p = sorted(tuple(map(int, input().split())) for _ in range(n))
    crew = []
    for t, x in p:
        for c in range(len(crew)):
            if abs(crew[c][1] - x) <= v * (t - crew[c][0]):
                crew[c] = (t, x)
                break
        else:
            crew.append((t, x))
    print(len(crew))
    """), ("counts the largest number of different places at one time", r"""
    n, v = map(int, input().split())
    at = {}
    for _ in range(n):
        t, x = map(int, input().split())
        at.setdefault(t, set()).add(x)
    print(max(map(len, at.values())))
    """), ("needs a new photographer for equal moments", r"""
    import sys
    from bisect import bisect_right
    data = list(map(int, sys.stdin.read().split()))
    n, v = data[:2]
    turned = sorted((v * data[j] - data[j + 1], v * data[j] + data[j + 1]) for j in range(2, 2 + 2 * n, 2))
    tails = []
    for _, b in turned:
        at = bisect_right(tails, -b)
        tails[at:at + 1] = [-b]
    print(len(tails))
    """)],
    hints=[
        "When can the same person capture moment i and later moment j? Write the condition without an absolute value.",
        "Take v = 1 and the moments (0, 0), (0, 10), (5, 5). Moment 3 can follow either of the first two. Draw time upwards and position to the side. Which region can a person reach from one moment?",
        "|x_j − x_i| ≤ v(t_j − t_i) means two inequalities: v·t − x must not fall, and v·t + x must not fall. So use a = v·t − x and b = v·t + x as new coordinates.",
        "One person captures a list of moments in which a and b both never fall. If in a group of moments no two fit one person, each needs an own photographer. The largest such group is also enough.",
        "Sort by a, and for equal a by b. A group in which no two fit one person is a strictly falling row of b values. Find the longest strictly falling row in O(n log n).",
        "Keep the list of best end values for each length, with b negated so that it is sorted upwards, and place each new value with `bisect_left`.",
    ],
    proof="""
    **New coordinates.** Moments i and j fit one person in this order exactly when |x_j − x_i| ≤ v(t_j − t_i). That is the same as a_i ≤ a_j and b_i ≤ b_j for a = vt − x and b = vt + x. Adding both gives t_i ≤ t_j, so the time order is included. The relation is transitive: a person who can go from i to j and from j to k can do both. So a photographer is a chain for the order *a and b do not fall*, and we want the fewest chains that contain all moments.

    **Lower bound.** In a strictly falling row (a rising strictly, b falling strictly) no two moments fit one person. A row of length L needs L people.

    **Upper bound.** Sort by (a, b). Let h(i) be the length of the longest strictly falling row of b that ends at moment i in this order. Take two moments i before j in the sorted order with h(i) = h(j). Then b_i ≤ b_j, because b_i > b_j would allow the row of i to be extended by j, so h(j) ≥ h(i) + 1. And a_i ≤ a_j by the sorting. So all moments with the same h form one chain, and L = max h people are enough.

    **Link to the program.** In a falling row, two moments with equal a cannot both appear, as b rises among them in the sorted order. So a strictly falling row of b has strictly rising a. The program computes the length of the longest such row with the standard list of best ends.
    """,
    complexity="O(n log n) time, O(n) memory. The coordinates reach about 10^18 + 10^9 in size, which fits a signed 64-bit integer.",
    failure="Going through time and always sending the first person who can make it. Which person you send matters later, and the smallest index is not a good rule.",
    transfer_q="The road is now a closed ring of length L. Which part of the argument breaks first: the new coordinates, the lower bound or the upper bound?",
)


def gen_e18(rng, i):
    n = rng.randint(1, 9) if i < 11 else 150
    q = rng.randint(3, 9) if i < 11 else 150
    top = [3, 6, 12][i % 3] if i < 11 else 10 ** 9
    flats = [f"{rng.randint(1, top)} {rng.randint(1, top)}\n" for _ in range(n)]
    asks = [f"{rng.randint(1, top)} {rng.randint(1, top)} {rng.randint(1, max(1, n // 2))}\n" for _ in range(q)]
    return f"{n} {q}\n" + "".join(flats) + "".join(asks)


E18 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, q = data[0], data[1]
    rent, way = data[2:2 + 2 * n:2], data[3:3 + 2 * n:2]
    base = 2 + 2 * n
    max_rent, max_way, left = data[base::3], data[base + 1::3], data[base + 2::3]
    ranks = {c: r for r, c in enumerate(sorted(set(way) | set(max_way)), 1)}
    size = len(ranks)
    way = [ranks[c] for c in way]
    max_way = [ranks[c] for c in max_way]
    answer = [0] * q
    tree = [0] * (size + 1)
    # one job: adverts low..high (sorted by rent) and clients (sorted by limit) whose advert lies there or nowhere
    jobs = [(0, n - 1, sorted(range(n), key=rent.__getitem__), sorted(range(q), key=max_rent.__getitem__))]
    while jobs:
        low, high, flats, clients = jobs.pop()
        if not clients:
            continue
        if low == high:
            f = flats[0]
            for c in clients:
                if left[c] == 1 and rent[f] <= max_rent[c] and way[f] <= max_way[c]:
                    answer[c] = f + 1
            continue
        mid = (low + high) // 2
        old, new = [f for f in flats if f <= mid], [f for f in flats if f > mid]
        stay, go = [], []
        at = 0
        for c in clients:
            while at < len(new) and rent[new[at]] <= max_rent[c]:
                p = way[new[at]]
                while p <= size:
                    tree[p] += 1
                    p += p & -p
                at += 1
            found, p = 0, max_way[c]
            while p:
                found += tree[p]
                p &= p - 1
            if found >= left[c]:
                stay.append(c)
            else:
                left[c] -= found
                go.append(c)
        for f in new[:at]:
            p = way[f]
            while p <= size:
                tree[p] -= 1
                p += p & -p
        jobs.append((mid + 1, high, new, stay))
        jobs.append((low, mid, old, go))
    print("\n".join(map(str, answer)))

main()
"""

exercise(
    id="B12-E18", slot="checkpoint", title="The third newest flat", family="b12-kth-in-quadrant", skill="parallel-binary-search", level=2920, minutes=80,
    statement="""
    A housing site has `n` adverts, numbered 1 to n in the order in which they were posted. A larger number means a newer advert. Advert `i` has a rent `r_i` and a travel time `c_i`.

    There are `q` clients. A client accepts adverts with rent at most `R` and travel time at most `C`, and wants to see the `k`-th newest among them. For `k` = 1 this is the newest acceptable advert.

    For each client, print the number of this advert, or `0` if fewer than `k` adverts are acceptable.
    """,
    input="First line `n` and `q`. Then `n` lines `r_i c_i`. Then `q` lines `R C k`.",
    output="One line per client.",
    constraints="1 ≤ n, q ≤ 10^5, 1 ≤ r_i, c_i, R, C ≤ 10^9, 1 ≤ k ≤ n",
    samples=["6 4\n5 3\n2 9\n4 4\n7 1\n3 3\n6 2\n5 4 1\n5 4 2\n7 3 3\n5 4 4\n"],
    tests=["1 2\n5 5\n5 5 1\n4 5 1\n", "3 3\n1 1\n1 1\n1 1\n1 1 1\n1 1 2\n1 1 3\n", "4 2\n9 9\n8 8\n7 7\n6 6\n8 8 2\n5 5 1\n",
           "5 3\n1 5\n2 4\n3 3\n4 2\n5 1\n3 4 2\n5 5 5\n3 3 1\n"],
    gen=gen_e18, n=13,
    solution=E18,
    oracle=r"""
    n, q = map(int, input().split())
    flats = [tuple(map(int, input().split())) for _ in range(n)]
    for _ in range(q):
        R, C, k = map(int, input().split())
        good = [i for i, (r, c) in enumerate(flats, 1) if r <= R and c <= C]
        print(good[-k] if len(good) >= k else 0)
    """,
    wrong=[("counts from the oldest advert", r"""
    n, q = map(int, input().split())
    flats = [tuple(map(int, input().split())) for _ in range(n)]
    for _ in range(q):
        R, C, k = map(int, input().split())
        good = [i for i, (r, c) in enumerate(flats, 1) if r <= R and c <= C]
        print(good[k - 1] if len(good) >= k else 0)
    """), ("sends a client to the older half without taking off the adverts already found", swap(E18, "                left[c] -= found\n", "")),
           ("leaves old adverts in the counting structure", swap(E18, "                tree[p] -= 1\n", "                pass\n")),
           ("treats the limits as strict", swap(E18, "rent[new[at]] <= max_rent[c]", "rent[new[at]] < max_rent[c]"))],
    hints=[
        "For one client: how could you test whether the answer is newer than advert 500? What do you have to count?",
        "In the sample the first two clients accept rent ≤ 5 and time ≤ 4. Among the adverts 4, 5, 6 only advert 5 fits. So the newest is 5, and the second newest must be searched among the adverts 1, 2, 3 — as *the newest* there.",
        "Split the adverts into an old and a new half. If the new half contains at least k acceptable adverts, the answer is in it. Otherwise it is in the old half, with k reduced by the number found.",
        "All clients can be split together. Inside one job, sort the new adverts and the clients by rent. Sweep the rent upwards and count travel times with a Fenwick tree.",
        "A job is a range of advert numbers with its clients. If the range is one advert, check it. Otherwise count for each client in the new half, send the client to one half, clean the tree, and create two jobs. Keep the sorted order when you split the lists.",
        "`if found >= k: stay` else `k -= found` and go to the older half. Clean the tree by undoing the additions, not by building a new one.",
    ],
    proof="""
    **Invariant of a job.** For each client c in a job with range low … high and present value k_c: the wanted advert of c is the k_c-th newest acceptable advert inside the range, if the range has that many. Otherwise the original answer is 0. For the first job this is the definition.

    **Split.** Let g be the number of acceptable adverts in mid+1 … high. All of them are newer than those in low … mid. If g ≥ k_c, the k_c newest of the range all lie in the new half, so the client keeps k_c and goes there. If g < k_c, exactly g acceptable adverts of the range are newer than everything in the old half. The wanted one is then number k_c − g in the old half, or does not exist. Both cases keep the invariant.

    **Counting.** Both lists are sorted by rent, because stable splitting keeps the order. When client c is handled, exactly the new adverts with rent ≤ R_c are in the tree, and the prefix sum up to C_c counts those with a small enough travel time. After the job all additions are undone, so each job starts with an empty tree.

    **End.** A range of one advert is checked directly, with k_c = 1 and both limits. If the client's number of acceptable adverts was too small from the start, the client reaches a single advert at which the test fails, and the answer stays 0.
    """,
    complexity="Each advert and each client appears in one job per level, and there are ⌈log₂ n⌉ + 1 levels. O((n + q) log n log(n + q)) time, O(n + q) memory.",
    failure="Running an ordinary halving for each client over a sweep through the adverts. The test then needs a count under two limits at once, and a simple tree over travel times cannot deliver it.",
    transfer_q="Clients must be answered immediately, one after another. Which structure from an earlier band replaces the common splitting, and how does the memory change?",
)

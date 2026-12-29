from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e19(rng, i):
    n = rng.randint(2, 8) if i < 11 else 60
    extra = [1, 2, 4][i % 3] if i < 11 else 6
    rows = []
    for v in range(2, n + 1):
        rows.append((rng.randint(max(1, v - 3), v - 1), v))
    for _ in range(rng.randint(0, extra) if i < 11 else extra):
        rows.append(tuple(rng.sample(range(1, n + 1), 2)))
    rng.shuffle(rows)
    return f"{n} {len(rows)}\n" + "".join(f"{a} {b}\n" for a, b in rows)


E19 = r"""
import random
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m = data[0], data[1]
    near = [[] for _ in range(n + 1)]
    for j in range(m):
        a, b = data[2 + 2 * j], data[3 + 2 * j]
        near[a].append((b, j))
        near[b].append((a, j))
    label = [0] * m
    mark = [0] * (n + 1)
    via = [-1] * (n + 1)
    parent = [0] * (n + 1)
    seen = [False] * (n + 1)
    seen[1] = True
    used = [False] * m
    order = [1]
    for v in order:
        for w, j in near[v]:
            if used[j]:
                continue
            used[j] = True
            if seen[w]:
                label[j] = random.getrandbits(64)
                mark[v] ^= label[j]
                mark[w] ^= label[j]
            else:
                seen[w] = True
                via[w], parent[w] = j, v
                order.append(w)
    for v in reversed(order[1:]):
        label[via[v]] = mark[v]
        mark[parent[v]] ^= mark[v]
    groups = {}
    for x in label:
        groups[x] = groups.get(x, 0) + 1
    single = groups.pop(0, 0)
    total = single * (m - single) + single * (single - 1) // 2
    total += sum(g * (g - 1) // 2 for g in groups.values())
    print(total)

main()
"""

exercise(
    id="B12-E19", slot="transfer", title="Two works on the same day", family="b12-two-road-cut", skill="randomized-reasoning", level=2900, minutes=70,
    statement="""
    A region has `n` towns and `m` roads. At present one can travel from every town to every other. Two towns can be joined by several roads.

    The road office wants to close two different roads on the same day. This is a disaster if afterwards some town can no longer reach some other town. It does not matter whether one of the two closures alone would already have done this.

    How many pairs of roads lead to a disaster?
    """,
    input="First line `n` and `m`. Then `m` lines `a b`.",
    output="The number of pairs.",
    constraints="2 ≤ n ≤ 2·10^5, n − 1 ≤ m ≤ 2·10^5, a ≠ b. The network is connected.",
    samples=["4 5\n1 2\n2 3\n3 1\n3 4\n4 3\n"],
    tests=["2 1\n1 2\n", "2 2\n1 2\n2 1\n", "2 3\n1 2\n2 1\n1 2\n", "4 3\n1 2\n2 3\n3 4\n", "5 5\n1 2\n2 3\n3 4\n4 5\n5 1\n",
           "4 6\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4\n", "6 7\n1 2\n2 3\n3 1\n3 4\n4 5\n5 6\n6 4\n"],
    gen=gen_e19, n=12,
    solution=E19,
    oracle=r"""
    n, m = map(int, input().split())
    roads = [tuple(map(int, input().split())) for _ in range(m)]

    def pieces(skip):
        group = list(range(n + 1))

        def find(v):
            while group[v] != v:
                group[v] = group[group[v]]
                v = group[v]
            return v
        left = n
        for j, (a, b) in enumerate(roads):
            if j not in skip:
                a, b = find(a), find(b)
                if a != b:
                    group[a] = b
                    left -= 1
        return left

    print(sum(pieces((i, j)) > 1 for i in range(m) for j in range(i)))
    """,
    wrong=[("counts only pairs with a road that is already critical alone", swap(E19, "    total += sum(g * (g - 1) // 2 for g in groups.values())\n", "")),
           ("forgets the roads that are critical alone", swap(E19, "total = single * (m - single) + single * (single - 1) // 2", "total = 0")),
           ("only cuts off single towns with two roads", r"""
    n, m = map(int, input().split())
    at = [set() for _ in range(n + 1)]
    for j in range(m):
        a, b = map(int, input().split())
        at[a].add(j); at[b].add(j)
    bad = set()
    for s in at[1:]:
        if len(s) == 1:
            x = next(iter(s))
            bad |= {frozenset((x, y)) for y in range(m) if y != x}
        elif len(s) == 2:
            bad.add(frozenset(s))
    print(len(bad))
    """)],
    hints=[
        "Split the pairs into two kinds: pairs in which one road alone is already a disaster, and pairs in which only the combination is. The first kind can be counted with known tools.",
        "On a ring of five towns every pair of roads is a disaster, although no single road is. On a square with both diagonals no pair is. What do two roads of a ring have in common?",
        "Take two roads, neither critical alone. Together they cut the network exactly when every closed loop contains both of them or neither.",
        "Comparing sets of loops for each road is too expensive. Give each loop of a small basis a random 64-bit number, and give each road the XOR of the numbers of the loops that contain it.",
        "Build a spanning tree. Each road outside the tree closes one basic loop; give it a random number. A tree road gets the XOR of all roads outside the tree that pass over it, computed from the leaves upwards. Label 0 means critical alone. Count equal nonzero labels, and all pairs that contain a zero label.",
        "`mark[v] ^= label; mark[w] ^= label` for each road outside the tree. Then, from the leaves upwards, the road above v gets `mark[v]`, and `mark[parent] ^= mark[v]`.",
    ],
    proof="""
    Call a road critical if closing it alone splits the network. A pair with a critical road is always a disaster. With s critical roads there are s(m−s) + s(s−1)/2 such pairs.

    **Lemma 1.** Let e and f be two roads that are not critical. Closing both splits the network exactly when each closed loop contains both or neither. *If it splits:* take a side X of the split. Every road between X and the rest is e or f. Neither is critical, so both cross. A loop crosses the border of X an even number of times and uses each road once, so it contains both or neither. *If it does not split:* the ends of e are still joined by a route without e and f. Together with e it is a loop that contains e but not f.

    **Lemma 2.** It is enough to look at the basic loops, one for each road outside a spanning tree. Every loop is the XOR of basic loops, as a set of roads: take the basic loops of its roads outside the tree. The XOR has the same roads outside the tree, and the difference lies inside the tree and has an even number of roads at every town, so it is empty. If e and f lie in the same basic loops, they have the same parity in every loop.

    **Labels.** The label of a road is the XOR of the random numbers of the basic loops through it. A road is critical exactly when it lies in no loop, and then its label is 0. Two roads in the same basic loops have equal labels. If two roads lie in different sets of basic loops, their labels differ by the XOR of a nonempty set of independent random numbers. This is 0 with probability 2^(−64). The same holds for a road in some loop getting the label 0. There are fewer than m² ≤ 4·10^10 comparisons, so all are right with probability above 1 − 3·10^(−9).
    """,
    complexity="O(n + m) expected time with a dictionary, O(n + m) memory. The number of pairs reaches 2·10^10.",
    failure="Counting only towns with two roads. Two far apart roads can cut the map into two large halves.",
    transfer_q="Now three roads are closed on the same day. Which condition on the labels replaces *equal*, and why is counting suddenly much harder?",
)


def gen_e20(rng, i):
    n = rng.randint(1, 8) if i < 12 else 14
    top = [4, 8, 14][i % 3]
    row = [rng.randint(0, top) for _ in range(n)]
    if i % 4 == 1:
        row = [top * 2] + [0] * (n - 1)
    return f"{n}\n{' '.join(map(str, row))}\n"


E20 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, a = data[0], data[1:]
    B = [0]
    for i, x in enumerate(a, 1):
        B.append(B[-1] + x + i)
    hull = []
    for i in range(n + 1):
        while len(hull) >= 2:
            p, q = hull[-2], hull[-1]
            if (B[q] - B[p]) * (i - q) >= (B[i] - B[q]) * (q - p):
                hull.pop()
            else:
                break
        hull.append(i)
    cuts = [0]
    for p, q, r in zip(hull, hull[1:], hull[2:]):
        before, rest = divmod(B[q] - B[p], q - p)
        if rest == 0 or before != (B[r] - B[q]) // (r - q):
            cuts.append(q)              # a whole number lies between the two slopes
    cuts.append(n)
    moves, level, final = 0, 0, []
    for p, q in zip(cuts, cuts[1:]):
        step, extra = divmod(B[q] - B[p], q - p)
        for i in range(p + 1, q + 1):
            rise = step + (i > q - extra)
            level += rise
            final.append(rise - i)
            moves += B[i] - level
    print(moves)
    print(*final)

main()
"""

exercise(
    id="B12-E20", slot="transfer", title="Beads on a row of trays", family="b12-rolling-beads", skill="monovariants", level=2950, minutes=90,
    statement="""
    There are `n` trays in a row. Tray `i` holds `a_i` beads. If a tray holds at least two beads more than the tray directly to its right, one bead of it may roll to the tray on the right. That is one move. Nothing else ever moves, and beads in the last tray stay there.

    A child makes moves, choosing freely among all possible ones, until no move is possible. Two children who start with the same row can make very different choices. Still they always make the same number of moves and end with the same row.

    Print this number of moves and the final row.
    """,
    input="First line `n`. Second line `a_1 … a_n`.",
    output="First line: the number of moves. Second line: the final row.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ a_i ≤ 10^8",
    samples=["4\n5 0 1 0\n"],
    tests=["1\n9\n", "2\n0 7\n", "2\n7 0\n", "3\n2 1 0\n", "5\n3 3 3 3 3\n", "6\n0 9 0 0 9 0\n", "5\n12 0 0 0 0\n", "6\n4 2 0 5 3 1\n", "7\n6 4 3 3 1 6 0\n"],
    gen=gen_e20, n=14,
    solution=E20,
    oracle=r"""
    import random
    n = int(input())
    a = list(map(int, input().split()))
    pick = random.Random(5)
    moves = 0
    while True:
        ready = [i for i in range(n - 1) if a[i] - a[i + 1] >= 2]
        if not ready:
            break
        i = pick.choice(ready)
        a[i] -= 1
        a[i + 1] += 1
        moves += 1
    print(moves)
    print(*a)
    """,
    wrong=[("keeps every corner of the hull, also where no whole step fits", swap(E20, "if rest == 0 or before != (B[r] - B[q]) // (r - q):", "if True:")),
           ("settles each pair of neighbours once from left to right", r"""
    n = int(input())
    a = list(map(int, input().split()))
    moves = 0
    for i in range(n - 1):
        d = max(0, (a[i] - a[i + 1]) // 2)
        a[i] -= d
        a[i + 1] += d
        moves += d
    print(moves)
    print(*a)
    """), ("puts the leftover beads into the first trays of a stretch", swap(E20, "(i > q - extra)", "(i <= p + extra)")),
           ("treats a difference of one as enough for a move", swap(swap(E20, "B.append(B[-1] + x + i)", "B.append(B[-1] + x)"), "final.append(rise - i)", "final.append(rise)"))],
    hints=[
        "Look at one border between two trays. What does a move across this border change, if you only watch the total number of beads to the left of each border?",
        "For 5 0 1 0 the left totals are 5, 5, 6. A move from tray 1 lowers the first total by 1 and leaves the others alone. How does the condition for a move read in terms of three neighbouring totals?",
        "Let S_i be the beads in the first i trays. A move lowers one S_i by 1. It is possible exactly when 2·S_i − S_{i−1} − S_{i+1} ≥ 2. So the number of moves is the sum of all drops, and the process ends at a row of totals with 2·S_i − S_{i−1} − S_{i+1} ≤ 1 everywhere.",
        "Add i(i+1)/2 to S_i. The final condition becomes: the differences of B_i = S_i + i(i+1)/2 never fall. So the final B is the largest whole-numbered curve with non-falling steps that lies nowhere above the starting B.",
        "Compute B. Build its lower hull, and drop each corner whose two slopes lie strictly between the same whole numbers. Between two remaining corners p and q share the rise B_q − B_p among q − p steps as evenly as possible, the larger steps last. Each step minus i is the final content of tray i. Sum the differences between old and new B.",
        "For a stretch use `step, extra = divmod(B[q] - B[p], q - p)`. The last `extra` steps are step + 1, the others step.",
    ],
    proof="""
    **Totals.** Let S_i be the number of beads in the trays 1 … i, with S_0 = 0. S_n never changes. A move from tray i to i+1 lowers S_i by 1 and changes no other total. It is allowed when a_i − a_{i+1} ≥ 2, that is 2S_i − S_{i−1} − S_{i+1} ≥ 2. The sum of all S_i falls by 1 per move and is never negative, so the process ends.

    **The floor.** Call an integer sequence G *still* if G_0 = 0, G_n = S_n and 2G_i − G_{i−1} − G_{i+1} ≤ 1 for 0 < i < n. If F and G are still, so is their larger value at each place: if the maximum at i is F_i, then 2F_i ≤ 1 + F_{i−1} + F_{i+1}, and the maxima at the neighbours are not smaller. So among all still sequences that are nowhere above the start S there is a largest one, G. (There is at least one: the end of any run of the process.)

    **No run goes below G.** Suppose S ≥ G everywhere and S_i = G_i. Then 2S_i − S_{i−1} − S_{i+1} ≤ 2G_i − G_{i−1} − G_{i+1} ≤ 1, so a move at i is not allowed. So S ≥ G stays true. At the end S is still, lies nowhere above the start, and is therefore ≤ G. Hence every run ends exactly at G and has Σ (S_i − G_i) moves.

    **Computing G.** With B_i = S_i + i(i+1)/2, *still* means that the steps B_{i+1} − B_i never fall. So we want the largest integer sequence H with non-falling steps, H ≤ B and equal ends. Take the lower hull of B. Keep a corner only if some whole number lies between the slopes on its two sides, ends included. Between two kept corners p and q either the slope is one whole number k, or all slopes lie strictly between k and k+1. Define H_i as the larger of B_p + k(i − p) and B_q − (k+1)(q − i). Both lines run below the hull, because at p the slopes change from at most k to more than k, and at q from less than k+1 to at least k+1. They meet at a whole place, so H takes steps k first and k+1 afterwards. At a kept corner with whole number m between the slopes, the steps before are ≤ m and the steps after are ≥ m. So H is allowed.

    **H is the largest.** Let G be any allowed sequence and p < i < q. If the step of G into i is at most k, all its steps from p to i are at most k, and G_i ≤ B_p + k(i − p). Otherwise all steps after i are at least k+1, and G_i ≤ B_q − (k+1)(q − i). Both are ≤ H_i.
    """,
    complexity="O(n) time and memory. The number of moves is at most about n²·max(a)/8 = 5·10^17, and the products in the hull test stay below 5·10^18. Both fit signed 64-bit integers.",
    failure="Keeping every corner of the ordinary hull. If the slopes on both sides lie between the same two whole numbers, no legal final row can pass through that corner. For example, the left side may end with a step k+1 while the right side begins with k.",
    transfer_q="Beads may now also roll to the left under the same rule. Is the final row still independent of the choices? Test small rows before you try to prove anything.",
)

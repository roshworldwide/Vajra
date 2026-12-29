from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e10(rng, i):
    b = rng.randint(1, 4) if i < 11 else 6
    n = rng.randint(1, 9) if i < 11 else 16
    k = rng.randint(1, min(n, 4))
    heavy = i % 2
    cards = [rng.randrange(1 << b) & (rng.randrange(1 << b) if heavy else -1) for _ in range(n)]
    return f"{b} {n} {k}\n{' '.join(map(str, cards))}\n"


E10 = r"""
def main():
    MOD = 1_000_000_007
    b, n, k = map(int, input().split())
    count = [0] * (1 << b)
    for card in map(int, input().split()):
        count[card] += 1
    for bit in range(b):
        for s in range(1 << b):
            if s >> bit & 1:
                count[s] += count[s ^ (1 << bit)]
    choose = [0] * (n + 1)
    top = [1] * (n + 1)
    for x in range(1, n + 1):
        top[x] = top[x - 1] * x % MOD
    for x in range(k, n + 1):
        choose[x] = top[x] * pow(top[k] * top[x - k], MOD - 2, MOD) % MOD
    ways = [choose[c] for c in count]
    for bit in range(b):
        for s in range(1 << b):
            if s >> bit & 1:
                ways[s] -= ways[s ^ (1 << bit)]
    print(*[w % MOD for w in ways])

main()
"""
E10_BAD = swap(E10, """    for bit in range(b):
        for s in range(1 << b):
            if s >> bit & 1:
                ways""", """    for s in range(1 << b):
        for bit in range(b):
            if s >> bit & 1:
                ways""")

exercise(
    id="B12-E10", slot="debug", title="Stamps counted twice, removed three times", family="b12-stamp-exact-union", skill="subset-convolution", level=2800, minutes=45,
    statement="""
    There are `b` kinds of stamps and `n` loyalty cards. Each card already carries some of the stamps, written as a number whose bit `j` is 1 if stamp `j` is present. Different cards may look the same but still count as different cards.

    For **every** set `S` of stamps, count the choices of exactly `k` cards that together show the stamps of `S` and no others. The program below is right for one stamp and for many small inputs. With more stamps it can go wrong. Find a small failing input and repair the program.
    """,
    input="First line `b`, `n` and `k`. Second line `n` numbers, the cards.",
    output="One line with 2^b numbers: the counts for S = 0 … 2^b − 1, modulo 1,000,000,007.",
    constraints="1 ≤ b ≤ 18, 1 ≤ k ≤ n ≤ 2·10^5, 0 ≤ card < 2^b",
    samples=["2 4 2\n1 2 1 3\n"],
    tests=["1 3 2\n0 1 1\n", "2 2 1\n0 3\n", "3 3 2\n0 0 7\n", "3 4 3\n1 2 4 4\n", "3 5 5\n0 0 0 0 0\n", "2 5 2\n0 0 0 1 2\n"],
    gen=gen_e10, n=12,
    starter=E10_BAD,
    solution=E10,
    oracle=r"""
    from itertools import combinations
    b, n, k = map(int, input().split())
    cards = list(map(int, input().split()))
    out = [0] * (1 << b)
    for group in combinations(cards, k):
        seen = 0
        for c in group:
            seen |= c
        out[seen] += 1
    print(*[x % (10 ** 9 + 7) for x in out])
    """,
    wrong=[("the unrepaired program", E10_BAD),
           ("subtracts only the sets with one stamp fewer, using the old values", swap(E10, """    for bit in range(b):
        for s in range(1 << b):
            if s >> bit & 1:
                ways[s] -= ways[s ^ (1 << bit)]""", """    old = ways[:]
    for bit in range(b):
        for s in range(1 << b):
            if s >> bit & 1:
                ways[s] -= old[s ^ (1 << bit)]""")),
           ("counts choices that fit inside S but do not fill it", swap(E10, "ways[s] -= ways[s ^ (1 << bit)]", "pass"))],
    hints=[
        "The program has three stages. What should `count[S]` mean after the first one, and what should `ways[S]` mean directly after the second?",
        "Take cards 0, 0 and 7 with k = 2. Every pair inside S = {} counts once for each S. By hand, the exact answer is 1 for S = 0, 2 for S = 7 and 0 elsewhere. Compare with the output.",
        "Before the last stage, ways[S] counts the choices whose stamps lie *inside* S. The last stage must remove each choice with a smaller union exactly once.",
        "The pair (0, 0) is a choice inside all eight sets. Follow what happens to ways[7] in the last stage: how often is the contribution of (0, 0) removed?",
        "Removing works stamp by stamp: finish one stamp for all sets before you start the next. After stamp j, ways[S] counts the choices that match S exactly on the stamps 0 … j and lie inside S on the others.",
        "Exchange the two loop headers of the last stage, so that `for bit in range(b)` is the outer one.",
    ],
    proof="""
    **Stage 1 and 2.** count[S] is the number of cards inside S. A choice of k cards lies inside S exactly when each of its cards does, so ways[S] = C(count[S], k) is the number of choices whose union is a subset of S.

    **Stage 3, repaired.** Claim: after handling stamps 0 … j, ways[S] counts the choices whose union U agrees with S on the stamps 0 … j and is contained in S on the stamps above j. Before the first stamp this is what stage 2 delivers. Take stamp j and a set S that contains it. The present value counts choices where U may or may not contain j. Those without j are exactly the ones counted by ways[S without j]. That entry is not changed while stamp j is handled, because it does not contain j. After the subtraction only the choices with j in U remain. For S without j the condition U ⊆ S already forces agreement. After the last stamp U = S.

    **Why the starter fails.** With the sets in the outer loop, ways[S without j] is already final when S reads it, for all stamps at once. For S = {0, 1, 2} the program subtracts only the exact counts of the three sets of size two, and never the choices with a smaller union. So the pair (0, 0) stays in ways[7].
    """,
    complexity="O(b · 2^b + n) time apart from the modular inverses, which cost O(n log MOD) here and can be tabulated. O(2^b + n) memory.",
    failure="Testing only with b ≤ 2 and cards that are never empty. Then no union is two stamps smaller than S, and the wrong order gives the right numbers.",
    transfer_q="You now want choices of *any* number of cards, including none. Which single line changes?",
)


def gen_e11(rng, i):
    n = rng.randint(6, 14) if i < 11 else 300
    if i % 3 == 0 and i < 11:
        a, b, s = [1, 5, 6], [2, 3, 7], rng.randint(0, 5)
        rng.shuffle(a); rng.shuffle(b)
        row = [x + s for x in a] + [rng.randint(1, 4) for _ in range(rng.randint(0, 3))] + [x + s for x in b]
    elif i < 11:
        row = [rng.randint(1, 4) for _ in range(n)]
    else:
        base = [rng.randint(1, 10 ** 9) for _ in range(20)]
        row = []
        for _ in range(15):
            rng.shuffle(base)
            row += base
        row[rng.randrange(300)] += 1
    n = len(row)
    asks = []
    if i % 3 == 0 and i < 11:
        asks.append(f"1 {n - 2} 3\n")
    for _ in range(8 if i < 11 else 120):
        c = rng.randint(1, max(1, n // 2)) if i < 11 or rng.random() < 0.3 else 20 * rng.randint(1, 5)
        x, y = rng.randint(1, n - c + 1), rng.randint(1, n - c + 1)
        if i >= 11 and rng.random() < 0.8:
            x, y = (x - 1) // 20 * 20 + 1, (y - 1) // 20 * 20 + 1
        asks.append(f"{x} {y} {c}\n")
    return f"{n} {len(asks)}\n{' '.join(map(str, row))}\n" + "".join(asks)


exercise(
    id="B12-E11", slot="contrast", title="Same parts, different order", family="b12-same-bag-windows", skill="randomized-reasoning", level=2800, minutes=45,
    statement="""
    Boxes roll past a scanner. The scanner stores the part number of each of the `n` boxes in order. An auditor asks `q` questions. A question names two stretches of the same length: do they contain the same part numbers, each equally often, perhaps in a different order?

    The author of the program below argues: "If two groups of the same size have the same sum and the same sum of squares, they must be the same group." This holds for groups of two numbers. **It is false in general.** Supply one legal input for which the program gives a wrong answer. Then write a program you can defend.
    """,
    input="First line `n` and `q`. Second line the part numbers `a_1 … a_n`. Then `q` lines `i j c`: compare `a_i … a_{i+c−1}` with `a_j … a_{j+c−1}`.",
    output="One line per question: `SAME` or `DIFFERENT`.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ a_i ≤ 10^9, c ≥ 1, and both stretches lie inside the row. They may overlap.",
    samples=["6 3\n4 2 4 4 4 2\n1 4 3\n1 2 2\n1 3 3\n"],
    tests=["1 1\n7\n1 1 1\n", "6 1\n1 5 6 2 3 7\n1 4 3\n", "8 2\n1 1 2 2 1 2 1 2\n1 5 4\n1 3 2\n", "4 3\n3 3 1 1\n1 2 2\n1 3 2\n2 3 1\n",
           "6 2\n1000000000 999999996 999999995 999999999 999999998 999999994\n1 4 3\n2 1 2\n", "6 1\n1 1 2 1 2 2\n1 4 3\n"],
    gen=gen_e11, n=12,
    flawed=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    first, second = [0], [0]
    for x in data[2:2 + n]:
        first.append(first[-1] + x)
        second.append(second[-1] + x * x)
    for at in range(2 + n, 2 + n + 3 * q, 3):
        i, j, c = data[at] - 1, data[at + 1] - 1, data[at + 2]
        same = first[i + c] - first[i] == first[j + c] - first[j] and second[i + c] - second[i] == second[j + c] - second[j]
        print("SAME" if same else "DIFFERENT")
    """,
    valid=r"""
    import sys
    try:
        lines = [[int(x) for x in row.split()] for row in sys.stdin.read().strip().split("\n")]
        n, q = lines[0]
        ok = 1 <= n <= 200000 and 1 <= q <= 200000 and len(lines) == q + 2 and len(lines[1]) == n
        ok = ok and all(1 <= x <= 10 ** 9 for x in lines[1])
        ok = ok and all(len(r) == 3 and r[2] >= 1 and 1 <= min(r[:2]) and max(r[:2]) + r[2] - 1 <= n for r in lines[2:])
    except (ValueError, IndexError):
        ok = False
    print("valid" if ok else "invalid: check the counts, the limits and the ends of both stretches")
    """,
    solution=r"""
    import random
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        PRIME = (1 << 61) - 1
        label = {}
        upto = [0]
        for x in data[2:2 + n]:
            if x not in label:
                label[x] = random.randrange(PRIME)
            upto.append((upto[-1] + label[x]) % PRIME)
        out = []
        for at in range(2 + n, 2 + n + 3 * q, 3):
            i, j, c = data[at] - 1, data[at + 1] - 1, data[at + 2]
            gap = upto[i + c] - upto[i] - upto[j + c] + upto[j]
            out.append("DIFFERENT" if gap % PRIME else "SAME")
        print("\n".join(out))

    main()
    """,
    oracle=r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        i, j, c = map(int, input().split())
        print("SAME" if sorted(a[i - 1:i - 1 + c]) == sorted(a[j - 1:j - 1 + c]) else "DIFFERENT")
    """,
    wrong=[("compares which numbers occur, but not how often", r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        i, j, c = map(int, input().split())
        print("SAME" if set(a[i - 1:i - 1 + c]) == set(a[j - 1:j - 1 + c]) else "DIFFERENT")
    """), ("combines random labels with XOR, so pairs of equal parts vanish", r"""
    import random
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    label = {x: random.getrandbits(62) for x in a}
    p = [0]
    for x in a:
        p.append(p[-1] ^ label[x])
    for _ in range(q):
        i, j, c = map(int, input().split())
        i, j = i - 1, j - 1
        print("SAME" if p[i + c] ^ p[i] == p[j + c] ^ p[j] else "DIFFERENT")
    """), ("compares the sums only", r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        i, j, c = map(int, input().split())
        print("SAME" if sum(a[i - 1:i - 1 + c]) == sum(a[j - 1:j - 1 + c]) else "DIFFERENT")
    """)],
    hints=[
        "For a counterexample you need two different groups of equal size with equal sums and equal sums of squares. How large must the groups be at least?",
        "With two numbers, sum and sum of squares fix the group. With three numbers there is one more degree of freedom. Shift both groups so that they start small and search among the numbers 1 to 7.",
        "A fixed formula of the part numbers can always be fooled by someone who knows it. What changes if the numbers that are added are chosen by you, at random, after the input is fixed?",
        "Give every different part number a random label. A dictionary holds the labels, and running sums of labels answer each question in O(1).",
        "Draw labels from 0 to P − 1 for a large prime P. Build running sums modulo P. Two stretches count as SAME when their label sums are equal modulo P.",
        "`gap = upto[i+c] - upto[i] - upto[j+c] + upto[j]`, then test `gap % P == 0`. Use addition, not XOR, because the number of copies matters.",
    ],
    proof="""
    **Counterexample.** {1, 5, 6} and {2, 3, 7}: both sums are 12, both sums of squares are 62. The input `1 5 6 2 3 7` with the question `1 4 3` breaks the flawed program.

    **The random version.** Fix one question. For each part number v let d_v be its count in the first stretch minus its count in the second. The program tests whether D = Σ d_v · label(v) is 0 modulo P = 2^61 − 1. If the stretches hold the same parts, all d_v are 0 and the test always says SAME. Otherwise some d_w is not 0. Since |d_w| ≤ n < P, d_w is not divisible by P and has an inverse. Fix all labels except that of w. Then D = 0 holds for exactly one value of label(w) out of P. So the wrong answer SAME has probability 1/P.

    **All questions together.** The chance that any of q questions is answered wrongly is at most q/P ≤ 2·10^5 / 2.3·10^18 < 10^(−12). This assumes that the input does not depend on our random labels. If the input could be chosen after seeing them, the argument would be worthless.
    """,
    complexity="O(n + q) expected time with a dictionary, and O(n) memory. The error is one-sided: SAME can be wrong with probability below 10^(−12), DIFFERENT is always right.",
    failure="Adding a third fixed formula, such as the sum of cubes. There are larger groups that agree on that as well. More formulas move the counterexample further away but never remove it.",
    transfer_q="The labels now come from a generator with a fixed, published starting value. Who can still trust the program, and who can break it?",
)


def star_tree(rng, n, bias):
    rows, hubs = [], [1]
    for v in range(2, n + 1):
        p = rng.choice(hubs) if rng.random() < bias else rng.randint(1, v - 1)
        if rng.random() < 0.15:
            hubs.append(v)
        rows.append((p, v))
    name = list(range(1, n + 1))
    rng.shuffle(name)
    return [(name[a - 1], name[b - 1]) for a, b in rows], name


def gen_e12(rng, i):
    n = rng.randint(2, 9) if i < 11 else 45
    edges, name = star_tree(rng, n, [0.9, 0.5, 0.2][i % 3])
    value = [rng.randint(-3, 9) for _ in range(n)]
    if i % 2 == 0:
        value[name[0] - 1] = rng.randint(15, 30)
    k = rng.randint(1, max(1, n * 2 // 3))
    return f"{n} {k}\n{' '.join(map(str, value))}\n" + "".join(f"{a} {b}\n" for a, b in edges)


exercise(
    id="B12-E12", slot="contrast", title="The fee trick meets a tree", family="b12-tree-exactly-k", skill="lagrangian-dp", level=2850, minutes=70,
    statement="""
    Towns are joined by roads that form a tree. Exactly `k` towns get a festival. Two towns joined directly by a road must not both get one. Town `i` brings a profit `v_i`, which may be negative. Find the largest total profit, or report that no legal choice exists.

    The author of the program below first solved the task for towns in a row. There, a fixed fee per festival leads to the best plan for exactly `k`. The author then writes: "A tree is just a row with branches, so the same trick works." **This claim is false.** Supply one legal input for which the program prints a wrong number. Then write a correct program.
    """,
    input="First line `n` and `k`. Second line `v_1 … v_n`. Then `n − 1` lines `a b`, one per road.",
    output="The largest total profit of exactly `k` towns, or `IMPOSSIBLE`.",
    constraints="1 ≤ k ≤ n ≤ 3000, −10^9 ≤ v_i ≤ 10^9. The roads form a tree.",
    samples=["5 2\n4 7 3 1 6\n1 2\n2 3\n3 4\n4 5\n"],
    tests=["1 1\n-4\n", "2 2\n5 5\n1 2\n", "4 2\n100 1 1 1\n1 2\n1 3\n1 4\n", "4 3\n100 1 1 1\n1 2\n1 3\n1 4\n", "5 3\n-1 -2 -3 -4 -5\n1 2\n2 3\n3 4\n4 5\n",
           "6 4\n9 1 1 1 1 1\n1 2\n1 3\n1 4\n1 5\n1 6\n", "7 5\n0 0 0 0 0 0 0\n1 2\n1 3\n2 4\n2 5\n3 6\n3 7\n"],
    gen=gen_e12, n=13,
    flawed=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    value = [0] + data[2:2 + n]
    near = [[] for _ in range(n + 1)]
    for j in range(2 + n, len(data), 2):
        near[data[j]].append(data[j + 1])
        near[data[j + 1]].append(data[j])
    parent, order = [0] * (n + 1), [1]
    for v in order:
        for w in near[v]:
            if w != parent[v]:
                parent[w] = v
                order.append(w)

    def relaxed(fee):                       # best profit after fees, then as many festivals as possible
        take = [(x - fee, 1) for x in value]
        skip = [(0, 0)] * (n + 1)
        for v in reversed(order[1:]):
            p = parent[v]
            best = max(take[v], skip[v])
            take[p] = (take[p][0] + skip[v][0], take[p][1] + skip[v][1])
            skip[p] = (skip[p][0] + best[0], skip[p][1] + best[1])
        return max(take[1], skip[1])

    low, high = -4 * 10 ** 12, 4 * 10 ** 12
    if relaxed(low)[1] < k:
        print("IMPOSSIBLE")
    else:
        while low < high:                   # largest fee that still allows k festivals
            fee = (low + high + 1) // 2
            if relaxed(fee)[1] >= k:
                low = fee
            else:
                high = fee - 1
        print(relaxed(low)[0] + low * k)
    """,
    valid=r"""
    import sys
    try:
        rows = [[int(x) for x in r.split()] for r in sys.stdin.read().strip().split("\n")]
        (n, k), value, roads = rows[0], rows[1], rows[2:]
        ok = 1 <= k <= n <= 3000 and len(value) == n and len(roads) == n - 1 and all(abs(x) <= 10 ** 9 for x in value)
        group = list(range(n + 1))

        def find(v):
            while group[v] != v:
                v = group[v]
            return v
        for a, b in roads:
            a, b = (find(x) if 1 <= x <= n else 0 for x in (a, b))
            ok = ok and a != b and a > 0 and b > 0
            group[a] = b
    except (ValueError, IndexError):
        ok = False
    print("valid" if ok else "invalid: need n profits within the limits and n - 1 roads that form a tree")
    """,
    solution=r"""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        value = [0] + data[2:2 + n]
        near = [[] for _ in range(n + 1)]
        for j in range(2 + n, 2 + n + 2 * (n - 1), 2):
            near[data[j]].append(data[j + 1])
            near[data[j + 1]].append(data[j])
        parent, order = [0] * (n + 1), [1]
        for v in order:
            for w in near[v]:
                if w != parent[v]:
                    parent[w] = v
                    order.append(w)
        BAD = -(1 << 60)

        def join(a, b):
            c = [BAD] * min(k + 1, len(a) + len(b) - 1)
            for i, x in enumerate(a):
                if x > BAD:
                    for j in range(min(len(b), len(c) - i)):
                        if b[j] > BAD and x + b[j] > c[i + j]:
                            c[i + j] = x + b[j]
            return c

        take = [[BAD, x] for x in value]
        skip = [[0, BAD] for _ in value]
        for v in reversed(order[1:]):
            p = parent[v]
            best = [max(x, y) for x, y in zip(take[v], skip[v])]
            take[p] = join(take[p], skip[v])
            skip[p] = join(skip[p], best)
            take[v] = skip[v] = None
        answer = max(take[1][k], skip[1][k]) if k < len(take[1]) else BAD
        print(answer if answer > BAD else "IMPOSSIBLE")

    main()
    """,
    oracle=r"""
    from itertools import combinations
    n, k = map(int, input().split())
    v = [0] + list(map(int, input().split()))
    roads = [tuple(map(int, input().split())) for _ in range(n - 1)]
    if n <= 12:
        best = None
        for group in combinations(range(1, n + 1), k):
            s = set(group)
            if not any(a in s and b in s for a, b in roads):
                t = sum(v[x] for x in group)
                best = t if best is None else max(best, t)
        print("IMPOSSIBLE" if best is None else best)
    else:
        # full-width tables, recursion on "remove a leaf": a leaf merges into its neighbour
        LOW = float("-inf")
        yes = [None] + [{1: v[x]} for x in range(1, n + 1)]
        no = [None] + [{0: 0} for _ in range(n)]
        near = {x: set() for x in range(1, n + 1)}
        for a, b in roads:
            near[a].add(b); near[b].add(a)
        alive = set(near)
        while len(alive) > 1:
            x = min(y for y in alive if len(near[y]) == 1)
            p = near[x].pop()
            near[p].remove(x)
            alive.remove(x)
            free = {c: max(yes[x].get(c, LOW), no[x].get(c, LOW)) for c in yes[x].keys() | no[x].keys()}
            for own, other in ((yes, no[x]), (no, free)):
                new = {}
                for i, s in own[p].items():
                    for j, t in other.items():
                        new[i + j] = max(new.get(i + j, LOW), s + t)
                own[p] = new
        x = alive.pop()
        best = max(yes[x].get(k, LOW), no[x].get(k, LOW))
        print("IMPOSSIBLE" if best == LOW else best)
    """,
    wrong=[("takes the most profitable town that is still allowed, k times", r"""
    n, k = map(int, input().split())
    v = [0] + list(map(int, input().split()))
    near = [set() for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].add(b); near[b].add(a)
    free, total = set(range(1, n + 1)), 0
    for _ in range(k):
        if not free:
            total = None
            break
        x = max(free, key=lambda t: v[t])
        total += v[x]
        free -= near[x] | {x}
    print("IMPOSSIBLE" if total is None else total)
    """)],
    hints=[
        "The fee trick needs one property of the best totals f(1), f(2), f(3), …. Which one? On what kind of tree could it fail?",
        "Take one town in the middle worth 100 and three neighbours worth 1 each. Write down f(1), f(2) and f(3). Compare the gains.",
        "In a row, two plans can always be mixed so that both get the middle number of festivals. In a tree, one town can block many others, so one festival may have to be exchanged for three.",
        "With n ≤ 3000 you can afford the exact number of festivals as part of the state: for each town and each count, the best profit with and without a festival in the town.",
        "Work from the leaves to the root. For a town keep two lists, take and skip, indexed by the number of festivals in its part. Joining a child combines two lists: best over all ways to share the count. A taken town may only use the skip list of the child.",
        "`c[i + j] = max(c[i + j], a[i] + b[j])`, where the lists are only as long as the parts are large. This keeps the total work quadratic.",
    ],
    proof="""
    **Why the claim fails.** Take the star with centre 100 and leaves 1, 1, 1. Then f(1) = 100, f(2) = 2 and f(3) = 3. The gains are −98 and +1, so they increase. For no fee is k = 2 optimal: f(2) − 2t is largest only if 2 − 2t ≥ 100 − t and 2 − 2t ≥ 3 − 3t, that is t ≤ −98 and t ≥ 1. The flawed program finds a fee at which 1 and 3 festivals tie, or jumps over 2, and then prints a value on the line between them, which no plan reaches. In a row the swap works because the towns in which two plans differ form alternating chains. A chain has at most one more town from one plan than from the other. In a tree a component can hold one town of one plan and three of the other.

    **Correctness of the table.** For a town v and the children joined so far, take[v][c] is the best profit with exactly c festivals in v and the parts of these children, with a festival in v. skip[v][c] is the same without one. A child w interacts with v only through the road v–w. If v is taken, w must be skipped. Otherwise w is free. Given the state of v, the parts are independent, so the best total for a count c is the maximum over all splits c = i + j. By induction over the joins both tables are right, and the answer is the better of the two at the root for count k. If both are unreachable, no legal choice exists.
    """,
    complexity="O(n²) time in total: joining lists of lengths a and b costs a·b, which can be charged to the pairs of towns that meet for the first time at v. Each pair is charged once. O(n) list entries are alive at a time.",
    failure="Checking the fee trick only on paths and on trees with equal profits. There the gains do not increase, and all tests pass.",
    transfer_q="The tree is a caterpillar: a long row where every town of the row has at most one extra leaf. Is the claim true there? Try to prove it or to break it.",
)

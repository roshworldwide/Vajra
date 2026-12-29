from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e19(rng, i):
    if i < 4:
        m = rng.randint(2, 5000)
    elif i < 6:
        m = rng.randint(10 ** 8, 10 ** 9 + 7)
    elif i == 6:
        m = 2 ** 59
    else:
        m = rng.randint(10 ** 17, 10 ** 18)
    b = [rng.randint(0, m - 1), rng.randint(2, 300) % m][i % 2]
    return f"{b} {m}\n"


E19 = r"""
def main():
    base, mod = map(int, input().split())
    size = 2
    while True:
        # a group is (value, positions that count +1, positions that count -1)
        groups, power = [], 1 % mod
        for i in range(size):
            groups.append((power, [i], []))
            power = power * base % mod
        while len(groups) > 1 and groups[0][0]:
            groups.sort(key=lambda g: g[0])
            joined = []
            for j in range(0, len(groups) - 1, 2):
                small, large = groups[j], groups[j + 1]
                joined.append((large[0] - small[0], large[1] + small[2], large[2] + small[1]))
            groups = sorted(joined, key=lambda g: g[0])
        if groups[0][0] == 0:
            _, plus, minus = groups[0]
            break
        size *= 2
    first, second = ["a"] * size, ["a"] * size
    for i in plus:
        first[size - 1 - i] = "b"
    for i in minus:
        second[size - 1 - i] = "b"
    print("".join(first))
    print("".join(second))

main()
"""

exercise(
    id="B13-E19", slot="transfer", title="Two texts, one fingerprint", family="b13-same-fingerprint", skill="problem-setting", level=3120, minutes=90,
    statement="""
    A contestant's program compares long texts by their fingerprints only. You want to add a test that breaks it. The fingerprint is computed like this, where `a` counts as 1, `b` as 2, …, `z` as 26:

    ```
    f = 0
    for each letter: f = (f * B + number of the letter) mod M
    ```

    You know `B` and `M`. Produce two **different** texts of the **same length** with the same fingerprint. Each text may have at most 200,000 letters.

    `M` can be as large as 10^18. So trying random texts until two agree will not work within the time limit.
    """,
    input="One line with `B` and `M`.",
    output="Two lines with the two texts, made of lowercase letters. Any correct pair is accepted.",
    constraints="2 ≤ M ≤ 10^18, 0 ≤ B < M. M need not be a prime.",
    samples=["10 97\n", "131 1000000007\n"],
    tests=["0 2\n", "1 1000000000000000000\n", "2 1000000000000000000\n", "999999999999999999 1000000000000000000\n", "31 576460752303423488\n", "257 999999999999999989\n"],
    gen=gen_e19, n=10,
    solution=E19,
    oracle=r"""
    B, M = map(int, input().split())
    if M <= 5000:
        # more texts than values: try all texts of three letters
        seen = {}
        for t in range(26 ** 3):
            text = [t // 676, t // 26 % 26, t % 26]
            f = 0
            for x in text:
                f = (f * B + x + 1) % M
            if f in seen:
                print("".join(chr(97 + x) for x in seen[f]))
                print("".join(chr(97 + x) for x in text))
                break
            seen[f] = text
    else:
        # short vectors of the lattice of all rows d with d[0] + d[1]*B + d[2]*B^2 + ... = 0 mod M
        n = 22
        rows = [[M] + [0] * (n - 1)]
        for i in range(1, n):
            rows.append([-pow(B, i, M)] + [int(j == i) for j in range(1, n)])

        def dot(u, v):
            return sum(x * y for x, y in zip(u, v))

        # lattice reduction with whole numbers only (d: determinants, lam: scaled projections)
        d, lam = [1] + [0] * n, [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1):
                u = dot(rows[i], rows[j])
                for h in range(j):
                    u = (d[h + 1] * u - lam[i][h] * lam[j][h]) // d[h]
                if j < i:
                    lam[i][j] = u
                else:
                    d[i + 1] = u

        def shrink(k, l):
            if 2 * abs(lam[k][l]) > d[l + 1]:
                q = (2 * lam[k][l] + d[l + 1]) // (2 * d[l + 1])
                rows[k] = [x - q * y for x, y in zip(rows[k], rows[l])]
                lam[k][l] -= q * d[l + 1]
                for i in range(l):
                    lam[k][i] -= q * lam[l][i]

        k = 1
        while k < n:
            shrink(k, k - 1)
            m = lam[k][k - 1]
            if 4 * (d[k + 1] * d[k - 1] + m * m) < 3 * d[k] * d[k]:
                rows[k], rows[k - 1] = rows[k - 1], rows[k]
                for j in range(k - 1):
                    lam[k][j], lam[k - 1][j] = lam[k - 1][j], lam[k][j]
                new = (d[k - 1] * d[k + 1] + m * m) // d[k]
                for i in range(k + 1, n):
                    t = lam[i][k]
                    lam[i][k] = (d[k + 1] * lam[i][k - 1] - m * t) // d[k]
                    lam[i][k - 1] = (new * t + m * lam[i][k]) // d[k + 1]
                d[k] = new
                k = max(1, k - 1)
            else:
                for l in range(k - 2, -1, -1):
                    shrink(k, l)
                k += 1
        best = min(rows, key=lambda r: max(map(abs, r)))
        print("".join(chr(97 + max(x, 0)) for x in reversed(best)))
        print("".join(chr(97 + max(-x, 0)) for x in reversed(best)))
    """,
    checker=r"""
    def check(inp, out, expected):
        base, mod = map(int, inp.split())
        rows = out.split()
        if len(rows) != 2 or rows[0] == rows[1] or len(rows[0]) != len(rows[1]) or not 1 <= len(rows[0]) <= 200000:
            return False
        marks = []
        for text in rows:
            if not all("a" <= c <= "z" for c in text):
                return False
            f = 0
            for c in text:
                f = (f * base + ord(c) - 96) % mod
            marks.append(f)
        return marks[0] == marks[1]
    """,
    wrong=[("uses the doubling pair that breaks fingerprints with a power of two", r"""
    B, M = map(int, input().split())
    u, v = "a", "b"
    for _ in range(11):
        u, v = u + v, v + u
    print(u)
    print(v)
    """), ("exchanges two letters", r"""
    print("ab")
    print("ba")
    """), ("tries 50000 random texts and hopes for two equal values", r"""
    import random
    B, M = map(int, input().split())
    rng = random.Random(1)
    seen, answer = {}, ("a", "b")
    for _ in range(50000):
        text = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz", k=14))
        f = 0
        for c in text:
            f = (f * B + ord(c) - 96) % M
        if seen.setdefault(f, text) != text:
            answer = (seen[f], text)
            break
    print(answer[0])
    print(answer[1])
    """)],
    hints=[
        "Only the difference of the two texts matters. If the letters at a place differ by d_i, what must be true for the sum of d_i · B^i?",
        "You need a sum of powers of B with the factors +1, 0 and −1, not all 0, that is 0 modulo M. Try B = 10, M = 97: 10^0 = 1, 10^1 = 10, 10^2 = 3, 10^3 = 30, 10^4 = 9, 10^5 = 90.",
        "Do not look for the sum in one step. If you have many numbers below M, two of them are close together. Their difference is much smaller than M.",
        "Sort the powers and subtract neighbours in pairs. You get half as many numbers, but they are smaller by a large factor. Each of them is still a sum of powers with factors ±1, and no power is used twice.",
        "Repeat: sort, subtract neighbours, until a 0 appears. If it does not appear, start again with twice as many powers. For each number keep the list of places with +1 and of places with −1.",
        "At the end write `b` in the first text at all places with +1, and in the second text at all places with −1; everywhere else both have `a`. The power B^i belongs to the letter i places before the last one.",
    ],
    proof="""
    **The pair is correct.** The fingerprint is Σ x_i · B^i modulo M, where x_i is the number of the letter i places before the end. Each group is a value v ≥ 0 together with two lists of places P and Q, and v ≡ Σ_{P} B^i − Σ_{Q} B^i modulo M. This holds for single powers, and it is kept when two groups are subtracted. The groups of one round use different places, since each group goes into at most one pair. So no place occurs twice in a group, and P and Q together are never empty. If v = 0, the two texts have equal fingerprints, and they differ at each place in P and Q.

    **A zero is found.** We show that size 2^17 is always enough. Say that a round has the property (q, R) if at least q of its values are at most R. Assume (q, R) with q divisible by 4. In sorted order, the first q values form q/2 neighbouring pairs. Their differences are lengths of disjoint pieces of the range from 0 to R, so they add up to at most R. Fewer than q/4 of them can be larger than 4R/q, because q/4 such pieces alone would be longer than R together. So at least q/4 differences are at most 4R/q. The next round has the property (q/4, 4R/q). Other, larger values in the round do no harm.

    At the start all 2^17 values are below M ≤ 10^18 < 2^60, so (2^17, 2^60) holds. The rounds have q = 2^17, 2^15, 2^13, …, 2^3, and the bound is divided by 2^15, 2^13, 2^11, …, 2^1. After these eight rounds the bound is 2^60 / 2^64 < 1, and q = 2 values fulfil it. Whole numbers below 1 are 0. If a 0 appears earlier, the program stops earlier. So the length never exceeds 2^17 = 131072.

    **In practice** the values behave like random numbers, and in our runs 2048 or 4096 powers were enough for M near 10^18.
    """,
    complexity="O(L log² L) for the final length L with simple sorting, and O(L log L) memory for the lists. L ≤ 131072 is proved, and in our runs L was at most 4096.",
    failure="Using the well-known pair of texts built by doubling. It works for every odd B when M = 2^64, because the differences are divisible by high powers of two. For other moduli it proves nothing.",
    transfer_q="The contestant now uses two fingerprints with different B and M at the same time. How can they be combined into one modulus, and which length does the proof then give?",
)


def gen_e20(rng, i):
    n = rng.randint(1, 5) if i < 12 else 200
    k = rng.choice([2, 3, 4, 5, 6]) if n <= 4 else rng.choice([2, 3, 4]) if i < 12 else 10 ** 9 - i % 2
    m = rng.randint(0, n + 1) if n > 1 else 0
    if i == 12:
        m = 230
    rows = []
    for _ in range(m):
        a, b = rng.sample(range(1, n + 1), 2)
        rows.append((a, b, rng.choice("SO")))
    start = [rng.randrange(k) for _ in range(n)]
    goal = [rng.randrange(k) for _ in range(n)]
    if i % 3:
        goal = start[:]
        for a, b, kind in rows:
            t = rng.randrange(k)
            goal[a - 1] = (goal[a - 1] + t) % k
            goal[b - 1] = (goal[b - 1] + (t if kind == "S" else -t)) % k
        if i % 3 == 2:
            v = rng.randrange(n)
            goal[v] = (goal[v] + rng.choice([1, 2])) % k
    return f"{n} {m} {k}\n{' '.join(map(str, start))}\n{' '.join(map(str, goal))}\n" + "".join("%d %d %s\n" % r for r in rows)


E20 = r"""
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n, m, k = int(data[0]), int(data[1]), int(data[2])
    change = [0] + [int(data[3 + n + i]) - int(data[3 + i]) for i in range(n)]
    near = [[] for _ in range(n + 1)]
    for j in range(3 + 2 * n, 3 + 2 * n + 3 * m, 3):
        a, b = int(data[j]), int(data[j + 1])
        flip = -1 if data[j + 2] == b"S" else 1
        near[a].append((b, flip))
        near[b].append((a, flip))
    sign = [0] * (n + 1)
    possible, free, halves = True, 0, 0
    for root in range(1, n + 1):
        if sign[root]:
            continue
        sign[root] = 1
        part, balanced, total = [root], True, 0
        for v in part:
            total += sign[v] * change[v]
            for w, flip in near[v]:
                if sign[w] == 0:
                    sign[w] = sign[v] * flip
                    part.append(w)
                elif sign[w] != sign[v] * flip:
                    balanced = False
        if balanced:
            free += len(part) - 1
            possible = possible and total % k == 0
        else:
            free += len(part)
            if k % 2 == 0:
                halves += 1
                possible = possible and total % 2 == 0
    p = 1_000_000_007
    print("YES" if possible else "NO")
    print(pow(k, free - halves, p) * pow(k // 2, halves, p) % p)

main()
"""

exercise(
    id="B13-E20", slot="transfer", title="Dials that turn in pairs", family="b13-coupled-dials", skill="novel-invariants", level=3060, minutes=70,
    statement="""
    A safe has `n` dials. Each shows a number from 0 to `k − 1`, and after `k − 1` comes 0 again. Some pairs of dials are connected by rods. A rod is turned one step at a time, in either direction. There are two kinds:

    - Kind `S` turns both of its dials one step in the **same** direction.
    - Kind `O` turns them one step in **opposite** directions.

    Dials cannot be turned directly. You know the current numbers and the numbers that open the safe. Can the safe be opened? And how many different settings of all dials can be reached from the current one?
    """,
    input="First line `n`, `m` and `k`. Second line the current numbers, third line the wanted numbers. Then `m` lines `a b t`: a rod of kind `t` between the dials `a` and `b`.",
    output="First line `YES` or `NO`. Second line the number of reachable settings, including the current one, modulo 1,000,000,007.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ m ≤ 2·10^5, 2 ≤ k ≤ 10^9, a ≠ b. Several rods may join the same two dials.",
    samples=["3 2 5\n0 0 0\n1 3 2\n1 2 S\n2 3 S\n", "3 3 4\n0 0 0\n1 0 0\n1 2 S\n2 3 S\n1 3 S\n"],
    tests=["1 0 7\n3\n3\n", "1 0 7\n3\n4\n", "2 2 6\n0 0\n2 0\n1 2 S\n1 2 O\n", "2 2 5\n0 0\n1 0\n1 2 S\n1 2 O\n", "3 3 4\n0 0 0\n1 1 2\n1 2 O\n2 3 O\n1 3 O\n", "4 2 3\n0 1 2 0\n1 2 2 1\n1 2 S\n3 4 O\n", "3 3 2\n0 0 0\n1 0 0\n1 2 S\n2 3 O\n1 3 S\n", "3 3 4\n1 2 3\n3 2 3\n1 2 S\n2 3 O\n1 3 O\n"],
    gen=gen_e20, n=13,
    solution=E20,
    oracle=r"""
    n, m, k = map(int, input().split())
    start = tuple(map(int, input().split()))
    goal = tuple(map(int, input().split()))
    rods = []
    for _ in range(m):
        a, b, t = input().split()
        rods.append((int(a) - 1, int(b) - 1, 1 if t == "S" else -1))
    p = 10 ** 9 + 7
    if k ** n <= 20000:
        seen, work = {start}, [start]
        for s in work:
            for a, b, t in rods:
                for d in (1, -1):
                    x = list(s)
                    x[a] = (x[a] + d) % k
                    x[b] = (x[b] + d * t) % k
                    x = tuple(x)
                    if x not in seen:
                        seen.add(x)
                        work.append(x)
        print("YES" if goal in seen else "NO")
        print(len(seen) % p)
    else:
        # bring the rows of the rods, together with k times each unit row, to triangular form with whole numbers
        from math import gcd
        rows = {}

        def insert(r):
            r = {c: x % k for c, x in r.items() if x % k}
            while r:
                c = min(r)
                if c not in rows:
                    rows[c] = {c: k}
                s = rows[c]
                q = r[c] // s[c]
                r = {x: y for x in set(r) | set(s) if (y := (r.get(x, 0) - q * s.get(x, 0)) if x == c else (r.get(x, 0) - q * s.get(x, 0)) % k)}
                if c in r:
                    rows[c], r = r, s
                    if c not in r:
                        continue
                    r = dict(r)

        for a, b, t in rods:
            insert({a: 1, b: t})
        want = {i: (y - x) % k for i, (x, y) in enumerate(zip(start, goal))}
        possible, count = True, 1
        for c in range(n):
            s = rows.get(c, {c: k})
            count = count * (k // s[c]) % p
            if want[c] % s[c]:
                possible = False
                want[c] = 0
            q = want[c] // s[c]
            for x, y in s.items():
                want[x] = (want[x] - q * y) % k
        print("YES" if possible else "NO")
        print(count)
    """,
    wrong=[("treats every connected group as free", swap(E20, "part, balanced, total = [root], True, 0", "part, balanced, total = [root], not near[root], 0")),
           ("treats every group as if its rods had no conflict", swap(E20, "balanced = False", "pass")),
           ("forgets the even numbers k", swap(E20, "if k % 2 == 0:", "if False:"))],
    hints=[
        "Treat each connected group of dials separately. For two dials and one rod, which number never changes? Look at both kinds of rods.",
        "With rods of kind O the sum of the two dials stays the same, with kind S the difference. Now take three dials in a triangle with three S rods and k = 4. Turn the first rod forward, the second backward and the third forward. What happened?",
        "Try to give each dial a sign + or − so that no rod changes the signed sum. Kind S needs opposite signs at its ends, kind O equal signs. When is this impossible?",
        "If the signs fit in the whole group, the signed sum modulo k is unchanged, and it is the only condition. If they do not fit, a closed tour of rods turns a single dial by 2 and leaves all others as they were.",
        "Spread signs through each group with a search. Group of size s with fitting signs: the signed sum of the changes must be 0 modulo k, and k^(s−1) settings can be reached. With a conflict and odd k: everything, k^s. With a conflict and even k: the sum of the changes must be even, and half of k^s can be reached.",
        "While searching: `sign[w] = -sign[v]` for kind S, `sign[w] = sign[v]` for kind O. If w already has the other sign, the group has a conflict. Multiply the numbers of all groups.",
    ],
    proof="""
    The order of the turns does not matter, only how often each rod is turned. Let x_v be the change of dial v. Groups are independent, so look at one connected group with s dials.

    **Moving along a tour.** Take a rod from u to v. Turning it changes u by some amount c and v by ±c. So for any walk from u to v there is a sequence of turns that changes u by 1, leaves the inner dials of the walk as they were, and changes only v besides: at each inner dial choose the direction of the next rod so that the change is cancelled. The change at v is +1 or −1. It is −σ, where σ is the product over the rods of the walk of −1 for kind S and +1 for kind O.

    **Fitting signs.** Suppose signs e_v exist with e_u = −e_v for kind S and e_u = e_v for kind O. A turn of kind S changes Σ e_v x_v by e_u + e_v = 0, and one of kind O by e_u − e_v = 0. So Σ e_v x_v = 0 modulo k is necessary. It is also enough: with walks to a fixed dial r, give each other dial its wanted change. Then only x_r is left, and it is fixed by the condition, because e_r = ±1. The s − 1 other changes are free, which gives k^(s−1) settings.

    **Conflict.** The search spreads signs along a tree. If a rod contradicts them, the tree and this rod contain a closed walk from some dial r to itself with σ = −1. By the first paragraph the turns along it change r by 1 at the start and by −σ = +1 at the end, so by 2 altogether, and nothing else. For odd k, 2 can be inverted modulo k, so r can be changed by any amount. With the walks to r everything can be reached: k^s settings. For even k each turn changes Σ x_v by 2, 0 or −2, so this sum stays even, and *even* has a meaning modulo k. If the sum is even, bring all dials but r to their wanted change; the rest at r is even and can be done with changes of 2. For any choice of the s − 1 other dials exactly k/2 changes of r are allowed. This gives k^s / 2 settings.

    With signs ±1 the signed sum and the plain sum are equal modulo 2, so the program may test the signed sum.
    """,
    complexity="O(n + m) time and memory for the search, and two powers.",
    failure="Solving a system of equations modulo k. For numbers k that are not prime, elimination needs care with divisors, and with 2·10^5 dials it is far too slow.",
    transfer_q="A third kind of rod turns one dial by 1 and the other by 2. Which part of the sign argument can be saved, and what replaces the signs?",
)


def gen_e21(rng, i):
    n = rng.randint(2, 8) if i < 9 else [16, 33, 45][i - 9]
    rows = []
    for v in range(2, n + 1):
        if i % 3 == 0:
            p = rng.randint(1, v - 1)
        elif i % 3 == 1:
            p = rng.randint(max(1, v - 3), v - 1)
        else:
            p = v - (v & -v) if v & (v - 1) else v // 2 or 1       # doubling shape: many colours are possible
            p = max(1, min(v - 1, p))
        rows.append((v, p))
    name = list(range(1, n + 1))
    rng.shuffle(name)
    rng.shuffle(rows)
    return f"{n}\n" + "".join(f"{name[a - 1]} {name[b - 1]}\n" for a, b in rows)


E21 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n = data[0]
    near = [[] for _ in range(n + 1)]
    for j in range(1, 2 * n - 1, 2):
        near[data[j]].append(data[j + 1])
        near[data[j + 1]].append(data[j])
    top = n.bit_length() + 1

    def climb(count):                       # highest colour, if count[g] neighbours can get any colour up to g
        step = 0
        for g in range(1, top):
            step = min(g, step + count[g])
        return step + 1

    parent = [0] * (n + 1)
    order = [1]
    for v in order:
        for w in near[v]:
            if w != parent[v]:
                parent[w] = v
                order.append(w)
    up = [0] * (n + 1)                      # up[v]: highest colour of v while its parent is not painted
    down = [0] * (n + 1)                    # down[v]: highest colour of v's parent while v is not painted
    counts = [None] * (n + 1)
    for v in reversed(order):
        count = [0] * (top + 1)
        for w in near[v]:
            if w != parent[v]:
                count[up[w]] += 1
        counts[v] = count
        up[v] = climb(count)
    best, centre = 0, 0
    for v in order:
        count = counts[v]
        if parent[v]:
            count[down[v]] += 1
        whole = climb(count)
        if whole > best:
            best, centre = whole, v
        for w in near[v]:
            if w != parent[v]:
                count[up[w]] -= 1
                down[w] = climb(count)
                count[up[w]] += 1

    plan, seen = [], [False] * (n + 1)
    work = [(centre, 0, best)]              # paint this village in this colour before its neighbour `came`
    while work:
        v, came, colour = work.pop()
        plan.append(v)
        seen[v] = True
        reach = sorted((down[v] if w == parent[v] else up[w], w) for w in near[v] if w != came)
        need = 1
        for g, w in reach:
            if need < colour and g >= need:
                work.append((w, v, need))
                need += 1
    plan.reverse()
    plan += [v for v in range(1, n + 1) if not seen[v]]
    print(best)
    print(*plan)

main()
"""

exercise(
    id="B13-E21", slot="transfer", title="The painter who wastes colours", family="b13-wasteful-painter", skill="adversary-bounds", level=3100, minutes=90,
    statement="""
    `n` houses are connected by `n − 1` streets, so that there is exactly one route between any two houses. A painter visits all houses in an order that **you** choose. The colours have the numbers 1, 2, 3, … At each house the painter uses the smallest number that no painted neighbour has. Neighbours are houses joined by a street.

    With a sensible order two colours are enough. You sell paint, and you want the opposite. Find an order for which the painter uses as many different colours as possible.
    """,
    input="First line `n`. Then `n − 1` lines `a b`: a street between the houses `a` and `b`.",
    output="First line the greatest possible number of colours. Second line an order of all houses that reaches it. Any such order is accepted.",
    constraints="1 ≤ n ≤ 2·10^5",
    samples=["4\n1 2\n2 3\n3 4\n", "5\n3 1\n3 2\n3 4\n3 5\n"],
    tests=["1\n", "2\n1 2\n", "8\n1 2\n1 3\n3 4\n1 5\n5 6\n5 7\n7 8\n", "7\n1 2\n2 3\n3 4\n4 5\n5 6\n6 7\n", "8\n1 2\n2 3\n3 4\n2 5\n5 6\n3 7\n7 8\n", "9\n1 2\n1 3\n1 4\n2 5\n3 6\n4 7\n7 8\n8 9\n"],
    gen=gen_e21, n=12,
    solution=E21,
    oracle=r"""
    import sys
    from functools import lru_cache
    from itertools import permutations
    sys.setrecursionlimit(5000)
    n = int(input())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)

    def paint(order):
        colour = [0] * (n + 1)
        for v in order:
            used = {colour[w] for w in near[v]}
            colour[v] = next(c for c in range(1, n + 2) if c not in used)
        return max(colour)

    if n <= 7:
        best = max(permutations(range(1, n + 1)), key=paint)
        print(paint(best))
        print(*best)
    else:
        # look for a finished painting in which every house sees all smaller colours; paint it colour by colour
        limit = n.bit_length()

        def share(v, came, colour, beside):
            # colours for the other neighbours of v, or None
            others = [w for w in near[v] if w != came]
            able = {w: [d for d in range(1, limit + 1) if d != colour and good(w, v, d, colour)] for w in others}
            if any(not able[w] for w in others):
                return None
            holder = {}

            def place(d, tried):
                for w in others:
                    if d in able[w] and w not in tried:
                        tried.add(w)
                        old = next((x for x, y in holder.items() if y == w), None)
                        if old is None or place(old, tried):
                            holder[d] = w
                            return True
                return False

            for d in range(1, colour):
                if d != beside and not place(d, set()):
                    return None
            out = {w: able[w][0] for w in others}
            out.update({w: d for d, w in holder.items()})
            return out

        @lru_cache(maxsize=None)
        def good(v, came, colour, beside):
            return share(v, came, colour, beside) is not None

        for best in range(limit, 0, -1):
            centre = next((v for v in range(1, n + 1) if good(v, 0, best, 0)), None)
            if centre:
                break
        colour, work = {centre: best}, [(centre, 0, 0)]
        while work:
            v, came, beside = work.pop()
            for w, d in share(v, came, colour[v], beside).items():
                colour[w] = d
                work.append((w, v, colour[v]))
        print(best)
        print(*sorted(range(1, n + 1), key=lambda v: colour[v]))
    """,
    checker=r"""
    def check(inp, out, expected):
        d = list(map(int, inp.split()))
        n = d[0]
        try:
            x = [int(t) for t in out.split()]
        except ValueError:
            return False
        if len(x) != n + 1 or x[0] != int(expected.split()[0]) or sorted(x[1:]) != list(range(1, n + 1)):
            return False
        near = [[] for _ in range(n + 1)]
        for j in range(1, 2 * n - 1, 2):
            near[d[j]].append(d[j + 1])
            near[d[j + 1]].append(d[j])
        colour = [0] * (n + 1)
        for v in x[1:]:
            used = {colour[w] for w in near[v]}
            c = 1
            while c in used:
                c += 1
            colour[v] = c
        return max(colour) == x[0]
    """,
    wrong=[("claims the limit that follows from the number of houses", r"""
    n = int(input())
    for _ in range(n - 1):
        input()
    print(n.bit_length())
    print(*range(1, n + 1))
    """), ("paints houses with few streets first", r"""
    n = int(input())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)
    order = sorted(range(1, n + 1), key=lambda v: len(near[v]))
    colour = [0] * (n + 1)
    for v in order:
        used = {colour[w] for w in near[v]}
        colour[v] = next(c for c in range(1, n + 2) if c not in used)
    print(max(colour))
    print(*order)
    """), ("only tries house 1 as the last house of the plan", swap(E21, "if whole > best:", "if v == 1:")),
           ("takes the number of neighbours plus one as the highest colour", swap(E21, "step = min(g, step + count[g])", "step += count[g]"))],
    hints=[
        "When does a house get colour c? What must its neighbours look like at this moment?",
        "On the path 1–2–3–4, paint 1, then 4, then 3, then 2. The colours are 1, 1, 2, 3. House 2 got colour 3 because one neighbour had 1 and the other had 2.",
        "For a street v–w let g(v | w) be the highest colour that v can get while w is not yet painted. Then only the part of the town on the side of v matters. Can v also get every smaller colour?",
        "The parts behind the different neighbours of v do not influence each other as long as v is unpainted. So v gets colour c if c − 1 different neighbours can take the colours 1, …, c − 1. Sort their values g and match them in rising order.",
        "Compute g for all streets in both directions: first upwards from the leaves, then downwards. The values are at most log₂ n + 1, so for each house keep how many neighbours have each value, and take one out when needed. To find the order, start at the best house and choose neighbours for the colours 1, 2, … again.",
        "With `count[g]` the climb is `step = min(g, step + count[g])` for g = 1, 2, …; the highest colour is `step + 1`. Write each house before the neighbours it needs, reverse the list, and add all other houses at the end.",
    ],
    proof="""
    For neighbours v and w let T(v | w) be the part of the town that contains v after the street v–w is removed. Let g(v | w) be the highest colour that v can get in any order in which w is painted after v.

    **Values.** Suppose v gets colour c before w is painted. Then other neighbours u₁, …, u_{c−1} of v had the colours 1, …, c − 1 at this time. They were painted before v. So the colour of u_j depends only on houses in T(u_j | v), and j ≤ g(u_j | v). In the other direction, let u₁, …, u_{c−1} be different neighbours with g(u_j | v) ≥ j. By induction on the size of the part, u_j can get colour exactly j before v: for a smaller colour than the highest one, simply use fewer neighbours. The parts T(u_j | v) are separate and no street joins them, so the orders can be carried out one after the other. Then v sees the colours 1, …, c − 1, no others, and gets c.

    So g(v | w) − 1 is the greatest number L for which L neighbours can be assigned to 1, …, L with g(u_j) ≥ j. Going through the values in rising order and assigning the next number whenever the value allows it is best: if a value is at least the next number, using it never harms, because later values are at least as large. With counted values this is `step = min(g, step + count[g])`.

    **The answer.** For the house that gets the highest colour the same argument holds with all neighbours. So the maximum over all houses is an upper bound for every order, and the plan reaches it. The houses added at the end cannot raise the number above this bound, and no colour is skipped, because a house with colour c has neighbours with all smaller colours.

    **The plan.** In the list each house stands before the houses of its needed parts. In reversed order all needed parts come first. When a house v in the plan is painted, its painted neighbours are exactly the needed ones: the house `came` follows later, and all other neighbours of v are not in the plan before the end.

    **Size of the values.** A house with colour c needs separate parts with the colours 1, …, c − 1. So it needs at least 1 + (1 + 2 + … + 2^{c−2}) = 2^{c−1} houses, and c ≤ 1 + log₂ n.
    """,
    complexity="O(n log n) time: each street needs one climb over at most log₂ n + 1 values in each direction. O(n log n) memory for the counts.",
    failure="Fixing one house as the root and computing the values only upwards. The house with the highest colour can be anywhere, and its best plan can use the part above it.",
    transfer_q="The painter may now look one step ahead and is told the whole town, but not the order. Can he still be forced to use more than two colours? Describe what he should do.",
)

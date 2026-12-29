from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e22(rng, i):
    n = rng.randint(1, 20) if i < 11 else 300
    far = max(1, min(n, 6))
    reach = sorted(rng.sample(range(1, far + 1), rng.randint(1, min(3, far))))
    lead = rng.randint(0, n // 3)
    old = [0] * lead + [rng.randint(0, 1) for _ in range(n - lead)]
    now = old[:]
    for _ in range(rng.randint(0, 2 * n)):
        now = [now[j] ^ (sum(now[j - d] for d in reach if j >= d) & 1) for j in range(n)]
    if i % 3 == 2:
        now[rng.randrange(n)] ^= 1
    return f"{n} {len(reach)}\n{' '.join(map(str, reach))}\n{''.join(map(str, old))}\n{''.join(map(str, now))}\n"


E22 = r"""
import sys

def main():
    data = sys.stdin.read().split()
    n, s = int(data[0]), int(data[1])
    reach = sorted(map(int, data[2:2 + s]))
    old, now = int(data[2 + s][::-1], 2), int(data[3 + s][::-1], 2)     # lamp 1 is the lowest bit
    every = (1 << n) - 1
    if old == 0:
        print(0 if now == 0 else -1)
        return
    first = (old & -old).bit_length() - 1
    minutes, jump = 0, 1
    while first + reach[0] * jump < n:
        if (old ^ now) >> (first + reach[0] * jump) & 1:
            state = old
            for d in reach:
                if d * jump < n:
                    old ^= state << (d * jump)
            old &= every
            minutes += jump
        jump *= 2
    print(minutes if old == now else -1)

main()
"""

exercise(
    id="B13-E22", slot="reserve", title="How long has this been running", family="b13-lamps-elapsed", skill="reverse-construction", level=3060, minutes=75,
    statement="""
    A row of `n` lamps is controlled by a machine with fixed distances d_1 < d_2 < … < d_s. Once per minute all lamps change at the same moment. Lamp `i` looks at the lamps i − d_1, i − d_2, …, i − d_s, as far as they exist. If an **odd** number of them was lit before the change, lamp `i` switches: from off to on, or from on to off. Otherwise it stays as it is.

    You have two photographs of the row. The first is older. How many minutes at least lie between them?
    """,
    input="First line `n` and `s`. Second line the distances. Third line the older photograph, fourth line the newer one: `n` characters each, `1` for a lit lamp, `0` for a dark one, lamp 1 first.",
    output="The smallest possible number of minutes (0 is allowed), or `-1` if the second photograph can never follow the first.",
    constraints="1 ≤ n ≤ 5·10^5, 1 ≤ s ≤ 5, 1 ≤ d_1 < … < d_s ≤ n",
    samples=["6 1\n1\n100000\n101000\n", "5 2\n1 3\n01000\n01101\n"],
    tests=["1 1\n1\n1\n1\n", "1 1\n1\n1\n0\n", "3 1\n1\n000\n000\n", "3 1\n2\n000\n001\n", "7 2\n2 3\n1000000\n1011000\n", "8 1\n3\n01000000\n01001001\n", "8 1\n1\n00100000\n00110011\n", "6 1\n1\n100000\n110100\n"],
    gen=gen_e22, n=13,
    solution=E22,
    oracle=r"""
    n, s = map(int, input().split())
    reach = list(map(int, input().split()))
    old = [int(c) for c in input().strip()]
    now = [int(c) for c in input().strip()]
    start, minutes = old, 0
    while old != now:
        old = [old[j] ^ (sum(old[j - d] for d in reach if j >= d) % 2) for j in range(n)]
        minutes += 1
        if old == start:
            minutes = -1
            break
    print(minutes)
    """,
    wrong=[("compares at the first lamp of the row instead of the first lit one", swap(E22, "first = (old & -old).bit_length() - 1", "first = 0")),
           ("never checks that the whole row agrees at the end", swap(E22, "minutes if old == now else -1", "minutes")),
           ("moves by the length of the jump but forgets the smallest distance in the comparison", swap(E22, "if (old ^ now) >> (first + reach[0] * jump) & 1:", "if (old ^ now) >> (first + jump) & 1:"))],
    hints=[
        "Write a row as a polynomial over 0 and 1, with x^i for lamp i + 1 lit. What does one minute do to it?",
        "One minute multiplies by 1 + P, where P = x^d₁ + … + x^d_s, and everything from x^n on is dropped. Compute two minutes: (1 + P)² with coefficients modulo 2.",
        "Modulo 2 the mixed terms vanish. So 2^j minutes multiply by 1 + P(x^(2^j)): this is a single minute with all distances 2^j times as large.",
        "Write the unknown number of minutes in binary. Find its lowest digit first: at which lamp does an odd number of minutes change something for certain, and an even number nothing?",
        "Let f be the first lit lamp. After an odd number of minutes lamp f + d₁ has changed; after an even number it has not. So compare the photographs there. If they differ, advance the old one by a minute. Continue with 2 minutes and lamp f + 2·d₁, then 4 minutes, and so on.",
        "Stop when f + d₁·2^j lies outside the row. Then compare the whole rows: equal gives the sum of the used jumps, different gives −1. With long integers a jump is `old ^= state << (d * jump)` for each distance.",
    ],
    proof="""
    Let A(x) and B(x) be the two rows as polynomials modulo 2 and modulo x^n, and P(x) = Σ x^{d_i}. One minute turns A into A·(1 + P): the term A·x^d lights the positions that have a lit lamp at distance d before them, and adding modulo 2 counts whether their number is odd. We look for the smallest T ≥ 0 with A·(1 + P)^T = B.

    **Squares.** Modulo 2 we have (U + V)² = U² + V². So (1 + P(x))^(2^j) = 1 + P(x^(2^j)). A jump of 2^j minutes is one minute with the distances d_i · 2^j.

    **The digits of T.** If A = 0, the row never changes. Otherwise let f be the lowest exponent in A, and d = d₁. Suppose a solution T is a multiple of 2^j, T = m·2^j. Then (1 + P)^T = (1 + P(x^(2^j)))^m = 1 + m·x^(d·2^j) + higher terms. Multiplying by A = x^f + higher terms, the first changed position is not before f + d·2^j, and at this position A and B differ by exactly m modulo 2. So the comparison there reveals whether m is odd. If so, one jump of 2^j is applied to A. The rest of T is then a multiple of 2^(j+1). The lowest exponent f stays, since every change happens above it. So if a solution T exists, the program finds its digits for all j with f + d·2^j < n.

    **Smallest solution.** Let J be the first number with f + d·2^J ≥ n. A jump of 2^J minutes changes nothing, because all changes would lie outside the row. So T and T modulo 2^J lead to the same row, and the smallest solution is below 2^J. It consists of exactly the digits found. In the end the program compares the complete rows. If they agree, the sum of the jumps is a solution. If a solution exists, the digits are forced and the rows agree. So −1 is printed exactly when there is none.
    """,
    complexity="At most log₂ n jumps with s shifts of n bits each: O(s · n log n / 64) word operations. O(n / 64) words of memory.",
    failure="Running the machine minute by minute until the rows agree. The number of minutes can be close to n, and each minute costs n steps.",
    transfer_q="The lamps now stand in a circle. For which numbers n does the row still return to every earlier state, and why does the method fail otherwise?",
)


def gen_e23(rng, i):
    n = rng.randint(1, 11) if i < 11 else 300
    m = rng.randint(1, 8) if i < 11 else 120
    rows = []
    for v in range(2, n + 1):
        p = v - 1 if i % 3 == 0 and rng.random() < 0.8 else rng.randint(max(1, v - 4), v - 1) if i % 3 == 1 else rng.randint(1, v - 1)
        rows.append((v, p))
    name = list(range(1, n + 1))
    rng.shuffle(name)
    near = [[] for _ in range(n)]
    for a, b in rows:
        near[a - 1].append(b - 1)
        near[b - 1].append(a - 1)
    routes = []
    for _ in range(m):
        a = b = rng.randrange(n)
        for _ in range(rng.randint(0, 4 if n < 20 else 12)):
            b = rng.choice(near[b]) if near[b] else b
        routes.append((name[a], name[b]))
    return f"{n} {m}\n" + "".join(f"{name[a - 1]} {name[b - 1]}\n" for a, b in rows) + "".join("%d %d\n" % r for r in routes)


E23 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m = data[0], data[1]
    near = [[] for _ in range(n + 1)]
    for j in range(2, 2 * n, 2):
        near[data[j]].append(data[j + 1])
        near[data[j + 1]].append(data[j])
    parent, depth, order = [0] * (n + 1), [0] * (n + 1), [1]
    for v in order:
        for w in near[v]:
            if w != parent[v]:
                parent[w] = v
                depth[w] = depth[v] + 1
                order.append(w)
    size, heavy = [1] * (n + 1), [0] * (n + 1)
    size[0] = 0
    for v in reversed(order):
        p = parent[v]
        if p:
            size[p] += size[v]
            if size[v] > size[heavy[p]]:
                heavy[p] = v
    head = [0] * (n + 1)
    for v in order:
        head[v] = head[parent[v]] if parent[v] and heavy[parent[v]] == v else v

    def meet(a, b):
        while head[a] != head[b]:
            if depth[head[a]] < depth[head[b]]:
                a, b = b, a
            a = parent[head[a]]
        return a if depth[a] < depth[b] else b

    routes = []
    for i in range(1, m + 1):
        a, b = data[2 * n + 2 * i - 2], data[2 * n + 2 * i - 1]
        routes.append((-depth[meet(a, b)], meet(a, b), i, a, b))
    routes.sort()
    covered = [False] * (n + 1)             # true for every room at or below a chosen one
    rooms, proof = [], []
    for _, top, i, a, b in routes:
        if covered[a] or covered[b]:
            continue
        rooms.append(top)
        proof.append(i)
        covered[top] = True
        work = [top]
        while work:
            v = work.pop()
            for w in near[v]:
                if w != parent[v] and not covered[w]:
                    covered[w] = True
                    work.append(w)
    print(len(rooms))
    print(*rooms)
    print(*proof)

main()
"""

exercise(
    id="B13-E23", slot="reserve", title="Guards with a proof attached", family="b13-route-checkpoints", skill="extremal-principle", level=3000, minutes=70,
    statement="""
    A cave system has `n` rooms and `n − 1` tunnels, so that there is exactly one route between any two rooms. Every night `m` tours take place. Tour `i` walks along the route from room `u_i` to room `v_i`, both ends included. Guards are placed in rooms. Each tour must pass at least one guard.

    The owner wants as few guards as possible, and does not believe claims without evidence. So besides the rooms you must also name tours, as many as there are guards, so that no two of the named tours have a room in common. Every such tour needs its own guard, so nobody can do with fewer.
    """,
    input="First line `n` and `m`. Then `n − 1` lines `a b` with the tunnels. Then `m` lines `u_i v_i`.",
    output="First line the number `k` of guards. Second line `k` rooms. Third line the numbers of `k` tours, no two of which share a room. Any correct answer is accepted.",
    constraints="1 ≤ n, m ≤ 2·10^5. A tour may start and end in the same room.",
    samples=["6 4\n1 2\n2 3\n2 4\n4 5\n4 6\n1 3\n5 6\n3 5\n6 6\n"],
    tests=["1 1\n1 1\n", "3 2\n1 2\n1 3\n2 1\n3 1\n", "5 3\n1 2\n2 3\n3 4\n4 5\n1 2\n2 4\n4 5\n", "7 4\n1 2\n1 3\n2 4\n2 5\n3 6\n3 7\n4 5\n6 7\n5 6\n1 1\n", "4 3\n2 1\n3 1\n4 1\n2 3\n3 4\n2 4\n"],
    gen=gen_e23, n=13,
    solution=E23,
    oracle=r"""
    from itertools import combinations
    n, m = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)

    def way(a, b):
        came, work = {a: 0}, [a]
        for v in work:
            for w in near[v]:
                if w not in came:
                    came[w] = v
                    work.append(w)
        out = []
        while b:
            out.append(b)
            b = came[b]
        return frozenset(out)

    tours = [way(*map(int, input().split())) for _ in range(m)]
    if n <= 11:
        k = next(k for k in range(1, n + 1) if any(all(t & set(g) for t in tours) for g in combinations(range(1, n + 1), k)))
        rooms = next(g for g in combinations(range(1, n + 1), k) if all(t & set(g) for t in tours))
        proof = next(p for p in combinations(range(m), k) if all(not tours[x] & tours[y] for x, y in combinations(p, 2)))
    else:
        # cut off leaves one by one; a leaf gets a guard only if an open tour consists of it alone
        degree = [len(x) for x in near]
        left, open_tours = set(range(1, n + 1)), {i: set(t) for i, t in enumerate(tours)}
        rooms, proof = [], []
        while left:
            v = next(v for v in left if degree[v] <= 1)
            alone = [i for i, t in open_tours.items() if t == {v}]
            if alone:
                rooms.append(v)
                proof.append(alone[0])
                open_tours = {i: t for i, t in open_tours.items() if v not in t}
            for t in open_tours.values():
                t.discard(v)
            left.remove(v)
            for w in near[v]:
                degree[w] -= 1
    print(len(rooms))
    print(*rooms)
    print(*(i + 1 for i in proof))
    """,
    checker=r"""
    def check(inp, out, expected):
        d = list(map(int, inp.split()))
        n, m = d[0], d[1]
        try:
            x = [int(t) for t in out.split()]
        except ValueError:
            return False
        if not x or x[0] != int(expected.split()[0]) or len(x) != 1 + 2 * x[0]:
            return False
        rooms, proof = set(x[1:1 + x[0]]), x[1 + x[0]:]
        if len(rooms) != x[0] or not rooms <= set(range(1, n + 1)):
            return False
        if len(set(proof)) != x[0] or not all(1 <= i <= m for i in proof):
            return False
        near = [[] for _ in range(n + 1)]
        for j in range(2, 2 * n, 2):
            near[d[j]].append(d[j + 1])
            near[d[j + 1]].append(d[j])
        parent, depth, order = [0] * (n + 1), [0] * (n + 1), [1]
        for v in order:
            for w in near[v]:
                if w != parent[v]:
                    parent[w] = v
                    depth[w] = depth[v] + 1
                    order.append(w)
        used, wanted = set(), set(proof)
        for i in range(1, m + 1):
            a, b = d[2 * n + 2 * i - 2], d[2 * n + 2 * i - 1]
            way = [a, b] if a != b else [a]
            while a != b:
                if depth[a] < depth[b]:
                    a, b = b, a
                a = parent[a]
                way.append(a)
            way = set(way)
            if not way & rooms:
                return False
            if i in wanted:
                if way & used:
                    return False
                used |= way
        return True
    """,
    wrong=[("handles the tours in the order of their numbers", swap(E23, "    routes.sort()\n", "")),
           ("handles the short tours first", swap(E23, "routes.append((-depth[meet(a, b)], meet(a, b), i, a, b))", "routes.append((depth[a] + depth[b] - 2 * depth[meet(a, b)], meet(a, b), i, a, b))")),
           ("puts the guard at the first end of the tour", swap(E23, "        rooms.append(top)\n", "        top = a\n        rooms.append(top)\n"))],
    hints=[
        "First solve it for a cave that is a single line of rooms. Which tour do you look at first, and where does its guard stand?",
        "On a line, take the tour whose right end is furthest to the left, and place the guard at this right end. Every other tour that meets it contains this room. What is the corresponding tour in a tree?",
        "Choose room 1 as the top of the cave. Each tour has a highest room. Look at the tour whose highest room is deepest. Any other tour that meets it must go through its highest room.",
        "So handle the tours by falling depth of their highest rooms. If no guard stands on a tour yet, place one in its highest room and add the tour to the evidence.",
        "When is a tour already guarded? All guards so far stand at least as deep as its highest room. So it passes a guard exactly if one of its two ends lies at or below a guard. Mark all rooms below each new guard.",
        "Marking: walk down from the guard and stop at rooms that are already marked, so each room is marked once. The highest room of a tour is the meeting point of the ways from both ends to room 1.",
    ],
    proof="""
    Let room 1 be the top. For a tour t let h(t) be its highest room. The tours are handled by falling depth of h(t).

    **The test.** Let tour t have the ends a and b, and let every guard so far stand at least as deep as h(t). If a is at or below a guard g, then both g and h(t) lie on the way from a to the top. Since g is not above h(t), it lies between a and h(t), so it is on the tour. The same holds for b. In the other direction, a guard on the tour lies between one of the ends and h(t), so this end is at or below it. So the program places a guard exactly when none stands on the tour, and in the end all tours are guarded.

    **The evidence.** We show that no two tours in the list share a room. Let t come before t′ in the list, and suppose both contain room x. The guard of t stands in h(t), and x is at or below h(t). Room x lies between an end a′ of t′ and h(t′). So a′ is at or below x, and also at or below h(t). When t′ was handled, a′ was marked, and t′ would have been skipped. This is a contradiction.

    **Fewest guards.** The program names as many tours as guards. The named tours share no room, so any arrangement needs a separate guard for each. So the number is the smallest possible, and the output itself proves it.
    """,
    complexity="O(n + m log n + m log m): each room is marked once, and a meeting point needs O(log n) jumps. O(n + m) memory.",
    failure="Placing guards in the rooms visited by most tours. A popular room can guard many tours that would be guarded anyway by the rooms needed for others.",
    transfer_q="Room i now costs c_i if a guard stands there. Why does the evidence with separate tours no longer suffice, and what could replace it?",
)


def gen_e24(rng, i):
    n = rng.randint(1, 10) if i < 11 else 300
    q = 12 if i < 11 else 150
    low = [-1, -3, -10 ** 9][i % 3]
    p = [0.5, 0.75, 0.95][i % 3]
    draw = lambda: 1 if rng.random() < p else rng.randint(low, 0)
    rows = []
    for _ in range(q):
        if rng.random() < 0.35:
            rows.append(f"S {rng.randint(1, n)} {draw()}\n")
        else:
            a, b = sorted((rng.randint(1, n), rng.randint(1, n)))
            rows.append(f"Q {a} {b}\n")
    return f"{n} {q}\n{' '.join(str(draw()) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B13-E24", slot="reserve", title="Where may the round begin", family="b13-good-starts", skill="simpler-structure", level=3000, minutes=45,
    statement="""
    There are `n` stalls in a row. At stall `i` a player gains a_i coins. The number a_i is never larger than 1. It can be negative, and then the player loses coins.

    For a game, the stalls `l` to `r` are arranged in a circle, so stall `l` follows stall `r`. The player starts with no coins at one of these stalls, walks once around the circle and visits every stall exactly once. The start is called *good* if the player owns **at least one** coin after every single stall.

    Two kinds of events happen: a number a_i is changed, or you are asked how many good starts the circle from `l` to `r` has.
    """,
    input="First line `n` and `q`. Second line `a_1 … a_n`. Then `q` lines: `S i x` sets a_i to x, and `Q l r` asks for the circle `l … r`.",
    output="For each `Q` the number of good starts.",
    constraints="1 ≤ n, q ≤ 3·10^5, −10^9 ≤ a_i, x ≤ 1, 1 ≤ l ≤ r ≤ n. There is at least one `Q`.",
    samples=["6 5\n1 1 -1 1 1 0\nQ 1 6\nQ 2 3\nS 3 1\nQ 1 5\nQ 6 6\n"],
    tests=["1 3\n1\nQ 1 1\nS 1 0\nQ 1 1\n", "3 1\n1 1 1\nQ 1 3\n", "4 2\n1 1 1 -2\nQ 1 4\nQ 1 3\n", "5 3\n1 -1000000000 1 1 1\nQ 1 5\nQ 3 5\nQ 2 2\n", "4 2\n0 0 1 0\nQ 1 4\nQ 1 2\n"],
    gen=gen_e24, n=13,
    solution=r"""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        a = [0] + [int(x) for x in data[2:2 + n]]
        tree = a[:]
        for i in range(1, n + 1):
            if i + (i & -i) <= n:
                tree[i + (i & -i)] += tree[i]

        def upto(i):
            total = 0
            while i:
                total += tree[i]
                i &= i - 1
            return total

        out = []
        for j in range(2 + n, 2 + n + 3 * q, 3):
            x, y = int(data[j + 1]), int(data[j + 2])
            if data[j] == b"S":
                change, a[x] = y - a[x], y
                while x <= n:
                    tree[x] += change
                    x += x & -x
            else:
                out.append(max(0, upto(y) - upto(x - 1)))
        print("\n".join(map(str, out)))

    main()
    """,
    oracle=r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "S":
            a[x - 1] = y
        else:
            ring, good = a[x - 1:y], 0
            for s in range(len(ring)):
                coins = 0
                for v in ring[s:] + ring[:s]:
                    coins += v
                    if coins < 1:
                        break
                else:
                    good += 1
            print(good)
    """,
    wrong=[("prints the sum even if it is negative", r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "S":
            a[x - 1] = y
        else:
            print(sum(a[x - 1:y]))
    """), ("allows the player to have 0 coins on the way", r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "S":
            a[x - 1] = y
        else:
            ring, good = a[x - 1:y], 0
            for s in range(len(ring)):
                coins, fine = 0, True
                for v in ring[s:] + ring[:s]:
                    coins += v
                    fine = fine and coins >= 0
                good += fine
            print(good)
    """), ("does not close the circle", r"""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "S":
            a[x - 1] = y
        else:
            good = 0
            for s in range(x - 1, y):
                coins, fine = 0, True
                for v in a[s:y]:
                    coins += v
                    fine = fine and coins >= 1
                good += fine
            print(good)
    """)],
    hints=[
        "Compute some small circles by hand and write the number of good starts next to the circle. Look at 1 1 −1, at 1 1 1, at 1 0 and at 1 1 −1 1 1 0.",
        "The results are 1, 3, 1 and 3. Compare them with another number that is easy to compute from the same circle.",
        "The conjecture: the number of good starts is the sum of the circle, or 0 if the sum is negative. Where does the condition a_i ≤ 1 enter? Try the circle 2 0 to see that it is needed.",
        "For the proof, walk around the circle again and again and draw the number of coins. With a positive sum S it rises by S per round. Because it never rises by more than 1 at a time, no level is skipped on the way up.",
        "A start is good exactly if its level is never reached again later. Each level has exactly one last visit. How many last visits fall into one round?",
        "So each question is a sum over l … r. A tree of partial sums (Fenwick tree) handles changes and sums in O(log n). Print `max(0, sum)`.",
    ],
    proof="""
    Take a circle with the values b_1, …, b_m, all at most 1, and the sum S. Continue the values periodically without end, and let p(t) be the sum of the first t values. So p(t + m) = p(t) + S. The start before value t + 1 is good if p(t + j) > p(t) for j = 1, …, m.

    **S ≤ 0.** After a full round the player has S coins, which is not at least one. So no start is good.

    **S > 0.** *A start is good exactly if p(u) > p(t) for all u > t.* One direction is clear. For the other, write u = t + j + c·m with 1 ≤ j ≤ m and c ≥ 0. Then p(u) = p(t + j) + c·S > p(t).

    Extend p to negative t in the same way. As t grows, p(t) grows beyond every bound, and for t → −∞ it falls below every bound. Consider a whole number h. There is a time at which p is below h, and later p stays above h. Since p rises by at most 1 per step, it cannot pass h without taking the value h. So the last time t with p(t) ≤ h exists and has p(t) = h. After it, all values are above h, so this t is a good start. In the other direction every good start t is the last time for the level h = p(t). So good starts and whole numbers h correspond to each other one to one.

    Moving on by one round turns the last time for h into the last time for h + S. So the good starts within one round correspond to the levels h, counted modulo S. There are exactly S of them.
    """,
    complexity="O(n + q log n) time and O(n) memory. The sums can reach −3·10^14 and need 64-bit integers.",
    failure="Keeping smallest running totals in a balanced tree and counting starts with it. This leads to a hard question about circular ranges, while the answer depends only on the sum.",
    transfer_q="Now the player may be left without coins after the last stall, but not before. Let the sum be 0. Show that there is at most one good start, and find a circle that has none.",
)

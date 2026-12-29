from authoring import exercise


def gen_e22(rng, i):
    if i < 10:
        n = [1, 2, 3, 4, 5, 6, 7, 8, 4, 8][i]
        top = [3, 6, 10 ** 9][i % 3]
    else:
        n, top = [(128, 10 ** 9), (257, 10 ** 9), (400, 50)][i - 10]
    rows = []
    for _ in range(n):
        a, b = rng.randint(0, top), rng.randint(0, top)
        rows.append(f"{a} {b if a else max(1, b)}\n")
    asked = sorted(rng.sample(range(n + 1), min(n + 1, 60)))
    if n not in asked:
        asked.append(n)
    rng.shuffle(asked)
    return f"{n} {len(asked)}\n" + "".join(rows) + " ".join(map(str, asked)) + "\n"


exercise(
    id="B11-E22", slot="reserve", title="A wall of wheels", family="b11-wheel-wall", skill="generating-functions", level=2720, minutes=75,
    statement="""
    A game of chance has `n` wheels. Wheel `i` has `a_i` green and `b_i` red fields, and all fields of a wheel are different, because they carry different pictures. When the player pulls the lever, every wheel stops at one of its fields. An *outcome* tells for each wheel at which field it stopped.

    The operator needs, for `q` different numbers `k`: how many outcomes show green on exactly `k` wheels?
    """,
    input="First line `n` and `q`. Then `n` lines `a_i b_i`. Last line: the `q` numbers `k`.",
    output="One number per question, modulo 998,244,353.",
    constraints="1 ≤ n ≤ 5·10^4, 1 ≤ q ≤ n + 1, 0 ≤ a_i, b_i ≤ 10^9, a_i + b_i ≥ 1, 0 ≤ k ≤ n",
    samples=["3 4\n1 2\n3 1\n2 2\n0 1 2 3\n"],
    tests=["1 2\n5 0\n1 0\n", "2 3\n0 4\n3 0\n0 1 2\n", "2 3\n1 1\n1 1\n2 1 0\n", "4 5\n2 1\n2 1\n2 1\n2 1\n4 3 2 1 0\n", "3 4\n998244353 1\n1 998244353\n1000000000 1000000000\n0 1 2 3\n", "5 6\n1 1\n1 2\n1 3\n1 4\n1 5\n0 5 1 4 2 3\n"],
    gen=gen_e22, n=13,
    solution="""
    import sys
    from operator import mul

    MOD = 998244353

    def prepare(size):
        # rounds[s] holds the factors of round s and their inverses
        root = pow(3, (MOD - 1) // size, MOD)
        powers = [1] * (size // 2)
        for i in range(1, size // 2):
            powers[i] = powers[i - 1] * root % MOD
        # w^(-i) = -w^(size/2 - i)
        back = [1] + [MOD - x for x in powers[:0:-1]]
        rounds, step = [], 1
        while step < size:
            rounds.append(([x for x in powers[::step] for _ in range(step)],
                           [x for x in back[::step] for _ in range(step)]))
            step *= 2
        return rounds

    def forward(a, rounds):
        half = len(a) // 2
        for factors, _ in rounds:
            left, right = a[:half], a[half:]
            a[0::2] = [(x + y) % MOD for x, y in zip(left, right)]
            a[1::2] = [(x - y) * f % MOD for x, y, f in zip(left, right, factors)]

    def backward(a, rounds):
        for _, factors in reversed(rounds):
            left = a[0::2]
            right = [y * f % MOD for y, f in zip(a[1::2], factors)]
            a[:] = [x + y for x, y in zip(left, right)] + [x - y for x, y in zip(left, right)]
        shrink = pow(len(a), MOD - 2, MOD)
        a[:] = [x * shrink % MOD for x in a]

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        known = {}

        def product(a, b):
            if len(a) < len(b):
                a, b = b, a
            need = len(a) + len(b) - 1
            if len(b) <= 64:
                # short: every place of the result is a sum of at most 64 products
                k = len(b)
                b = b[::-1]
                pad = [0] * (k - 1)
                a = pad + a + pad
                return [sum(map(mul, a[i:i + k], b)) % MOD for i in range(need)]
            size = 1
            while size < need - 1:
                size *= 2
            if size not in known:
                known[size] = prepare(size)
            rounds = known[size]
            fa = a + [0] * (size - len(a))
            fb = b + [0] * (size - len(b))
            forward(fa, rounds)
            forward(fb, rounds)
            c = [x * y % MOD for x, y in zip(fa, fb)]
            backward(c, rounds)
            if need > size:
                # exactly one place is folded: the highest one, whose value is known, onto place 0
                last = a[-1] * b[-1] % MOD
                c[0] = (c[0] - last) % MOD
                c.append(last)
            return c[:need]

        parts = [[data[2 * i + 3] % MOD, data[2 * i + 2] % MOD] for i in range(n)]
        while len(parts) > 1:
            joined = [product(parts[i], parts[i + 1]) for i in range(0, len(parts) - 1, 2)]
            if len(parts) % 2:
                joined.append(parts[-1])
            parts = joined
        print("\\n".join([str(parts[0][k]) for k in data[2 + 2 * n:2 + 2 * n + q]]))

    main()
    """,
    oracle="""
    from itertools import product
    n, q = map(int, input().split())
    wheels = [tuple(map(int, input().split())) for _ in range(n)]
    asked = list(map(int, input().split()))
    fields = 1
    for a, b in wheels:
        fields *= a + b
    if fields <= 20000:
        count = [0] * (n + 1)
        for outcome in product(*(range(a + b) for a, b in wheels)):
            count[sum(field < a for field, (a, b) in zip(outcome, wheels))] += 1
    else:
        count = [1] + [0] * n
        for a, b in wheels:
            count = [(count[k] * b + (count[k - 1] * a if k else 0)) % 998244353 for k in range(n + 1)]
    for k in asked:
        print(count[k] % 998244353)
    """,
    wrong=[("forgets the red fields of the other wheels", """
    n, q = map(int, input().split())
    count = [1] + [0] * n
    for _ in range(n):
        a, b = map(int, input().split())
        for k in range(n, 0, -1):
            count[k] = (count[k] + count[k - 1] * a) % 998244353
    for k in map(int, input().split()):
        print(count[k])
    """), ("uses a transform that is one place too short when n is a power of two", """
    n, q = map(int, input().split())
    count = [1] + [0] * n
    for _ in range(n):
        a, b = map(int, input().split())
        count = [(count[k] * b + (count[k - 1] * a if k else 0)) % 998244353 for k in range(n + 1)]
    if n & (n - 1) == 0:
        count[0] = count[n] = (count[0] + count[n]) % 998244353
    for k in map(int, input().split()):
        print(count[k])
    """), ("counts outcomes with at least k green wheels", """
    n, q = map(int, input().split())
    count = [1] + [0] * n
    for _ in range(n):
        a, b = map(int, input().split())
        count = [(count[k] * b + (count[k - 1] * a if k else 0)) % 998244353 for k in range(n + 1)]
    for k in map(int, input().split()):
        print(sum(count[k:]) % 998244353)
    """)],
    hints=[
        "Take two wheels and count by hand the outcomes with 0, 1 and 2 green ones. Which products do you add for exactly one green?",
        "Wheels (1 green, 2 red) and (3 green, 1 red): 0 green: 2 · 1, 1 green: 1 · 1 + 2 · 3, 2 green: 1 · 3. That looks like (2 + 1x)(1 + 3x).",
        "The answers are the coefficients of Π (b_i + a_i x). Multiplying the factors one after another costs n² steps. The cost depends on the order of the multiplications.",
        "Multiply neighbours in pairs, then the results in pairs again. Each round has total length about n, and there are log₂ n rounds. Each product uses the fast transform.",
        "parts = list of [b_i, a_i]. While there is more than one: replace each pair by its product, carry a left-over one along. At the end print the asked coefficients.",
        "A product of lengths p and r has length p + r − 1. The size of the transform must be at least that. For short factors the simple double loop is faster.",
    ],
    proof="Expand Π (b_i + a_i x). Each term chooses, for every wheel, either b_i or a_i x. A term with x^k has chosen green for exactly k wheels, and its value is the number of outcomes with this pattern of colours, since the fields are chosen independently. So the coefficient of x^k is the number of outcomes with exactly k green wheels. The order of the multiplications does not change the product. The transform of size s computes the product modulo x^s − 1, that is, it folds the exponents e and e + s together. If s is at least the length of the product, no exponent reaches s and nothing is folded. The program also allows s to be one smaller. Then only the highest exponent s is folded, onto place 0. Its coefficient is the product of the two highest coefficients, so it can be taken away there and put in its right place. The prime 998244353 = 119 · 2^23 + 1 has roots of unity for all sizes needed, up to 2^16.",
    complexity="In each of the log₂ n rounds the lengths add up to at most 2n, so a round costs O(n log n) and everything O(n log² n). Multiplying one factor after another costs O(n²), which is 2.5·10^9 multiplications for n = 5·10^4.",
    failure="Multiplying a large product again and again by a single small factor. Even with a fast transform this is slower than the simple method.",
    transfer_q="A technician now replaces one wheel each night, and each time only the number for one fixed k is asked. Which intermediate results would you keep? How much of them changes per night?",
)


def gen_e23(rng, i):
    big = i >= 11
    q = [330, 420][i - 11] if big else rng.randint(2, 14)
    top = [10 ** 9, 30][i - 11] if big else [3, 5, 8][i % 3]
    rows = []
    for j in range(q):
        if rng.random() < 0.5 and j < q - 1:
            rows.append(f"1 {rng.randint(0, top)} {rng.randint(0, top)} {rng.choice([-1, 1, 1]) * rng.randint(1, 10 ** 9 if i == 11 else 9)}\n")
        else:
            x = sorted(rng.randint(0, top) for _ in range(2))
            y = sorted(rng.randint(0, top) for _ in range(2))
            rows.append(f"2 {x[0]} {y[0]} {x[1]} {y[1]}\n")
    return f"{q}\n" + "".join(rows)


exercise(
    id="B11-E23", slot="reserve", title="The forester's ledger", family="b11-forest-ledger", skill="offline-divide-conquer", level=2700, minutes=80,
    statement="""
    A forester keeps a ledger about a large area. Every point has two whole coordinates. The entries of the ledger are in the order in which they were written:

    - `1 x y w`: at the point `(x, y)` the volume of wood changed by `w` cubic metres. Growth is positive, felling is negative.
    - `2 x1 y1 x2 y2`: an inspector wanted to know the volume in the rectangle from `(x1, y1)` to `(x2, y2)`, border included. The right answer counts only changes that were written down *before* this entry.

    At the beginning the volume is 0 everywhere. A point can appear in many entries. The ledger is complete now, but the inspectors never got their answers. Work out all of them.
    """,
    input="First line `q`. Then `q` lines with the entries.",
    output="One number per question, in the order of the ledger.",
    constraints="1 ≤ q ≤ 10^5, 0 ≤ all coordinates ≤ 10^9, x1 ≤ x2, y1 ≤ y2, w is between −10^9 and 10^9. The ledger contains at least one question.",
    samples=["6\n1 2 3 5\n2 1 1 2 3\n1 4 1 7\n1 2 3 -2\n2 2 1 4 3\n2 3 2 9 9\n"],
    tests=["1\n2 0 0 1000000000 1000000000\n", "2\n1 0 0 4\n2 0 0 0 0\n", "3\n2 0 0 5 5\n1 1 1 1\n2 1 1 1 1\n", "5\n1 3 3 2\n1 3 3 2\n2 3 3 3 3\n2 0 0 2 3\n2 3 4 9 9\n", "6\n1 1 5 1\n1 5 1 10\n1 5 5 100\n1 1 1 1000\n2 2 1 5 5\n2 1 2 5 4\n", "4\n1 1000000000 1000000000 1000000000\n1 1000000000 0 1000000000\n1 0 1000000000 -1000000000\n2 0 0 1000000000 1000000000\n"],
    gen=gen_e23, n=13,
    solution="""
    import sys
    from bisect import bisect_left, bisect_right

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        changes = []
        p = 1
        entries = []
        for _ in range(data[0]):
            if data[p] == 1:
                entries.append(data[p + 1:p + 4])
                changes.append(data[p + 2])
                p += 4
            else:
                entries.append(data[p + 1:p + 5])
                p += 5
        levels = sorted(set(changes))
        top = len(levels)
        # (x, low, high, w, number): number < 0 is a change at tree place `low`,
        # otherwise w * (volume left of or at x, tree places low + 1 to high) belongs to that answer
        steps = []
        asked = 0
        for e in entries:
            if len(e) == 3:
                steps.append((e[0], bisect_left(levels, e[1]) + 1, 0, e[2], -1))
            else:
                low, high = bisect_left(levels, e[1]), bisect_right(levels, e[3])
                steps.append((e[2], low, high, 1, asked))
                steps.append((e[0] - 1, low, high, -1, asked))
                asked += 1
        answer = [0] * asked
        tree = [0] * (top + 1)
        by_x = lambda s: s[0]
        # short blocks: compare every question with every earlier change
        blocks = []
        for start in range(0, len(steps), 32):
            block = steps[start:start + 32]
            seen = []
            for s in block:
                x, low, high, sign, number = s
                if number < 0:
                    seen.append((x, low, sign))
                else:
                    for cx, y, w in seen:
                        if cx <= x and low < y <= high:
                            answer[number] += sign * w
            block.sort(key=by_x)
            blocks.append(block)
        while len(blocks) > 1:
            joined = []
            for b in range(0, len(blocks) - 1, 2):
                early = [s for s in blocks[b] if s[4] < 0]
                late = [s for s in blocks[b + 1] if s[4] >= 0]
                k = 0
                for x, low, high, sign, number in late:
                    while k < len(early) and early[k][0] <= x:
                        y, w = early[k][1], early[k][3]
                        while y <= top:
                            tree[y] += w
                            y += y & -y
                        k += 1
                    total = 0
                    # below the common part of both walks the two sums are equal
                    while high > low:
                        total += tree[high]
                        high -= high & -high
                    while low > high:
                        total -= tree[low]
                        low -= low & -low
                    answer[number] += sign * total
                for s in early[:k]:
                    y, w = s[1], s[3]
                    while y <= top:
                        tree[y] -= w
                        y += y & -y
                joined.append(sorted(blocks[b] + blocks[b + 1], key=by_x))
            if len(blocks) % 2:
                joined.append(blocks[-1])
            blocks = joined
        print("\\n".join(map(str, answer)))

    main()
    """,
    oracle="""
    q = int(input())
    ledger = []
    for _ in range(q):
        kind, *e = map(int, input().split())
        if kind == 1:
            ledger.append(e)
        else:
            x1, y1, x2, y2 = e
            print(sum(w for x, y, w in ledger if x1 <= x <= x2 and y1 <= y <= y2))
    """,
    wrong=[("counts changes that were written down later", """
    q = int(input())
    entries = [list(map(int, input().split())) for _ in range(q)]
    for e in entries:
        if e[0] == 2:
            print(sum(c[3] for c in entries if c[0] == 1 and e[1] <= c[1] <= e[3] and e[2] <= c[2] <= e[4]))
    """), ("leaves out the left border", """
    q = int(input())
    ledger = []
    for _ in range(q):
        kind, *e = map(int, input().split())
        if kind == 1:
            ledger.append(e)
        else:
            print(sum(w for x, y, w in ledger if e[0] < x <= e[2] and e[1] <= y <= e[3]))
    """), ("replaces the volume at a point instead of changing it", """
    q = int(input())
    volume = {}
    for _ in range(q):
        kind, *e = map(int, input().split())
        if kind == 1:
            volume[e[0], e[1]] = e[2]
        else:
            print(sum(w for (x, y), w in volume.items() if e[0] <= x <= e[2] and e[1] <= y <= e[3]))
    """)],
    hints=[
        "How would you answer the questions if all changes came first and all questions afterwards?",
        "A question from x1 to x2 is \"everything up to x2\" minus \"everything up to x1 − 1\". What remains is a condition on x with only one side.",
        "A change counts for a question if it is earlier in the ledger, has x small enough, and has y in the range. The first condition can be settled by splitting the ledger in the middle.",
        "Across the cut all changes on the left come before all questions on the right. So sort both by x and keep a Fenwick tree of the volumes by y.",
        "Join blocks of size 1, 2, 4, … in ledger order. For each pair: go through the questions of the late block by x, insert the changes of the early block with x at most that large, and add or subtract the sum over the range of y. Then remove the inserted changes and merge.",
        "Turn each question into two steps, `(x2, +1)` and `(x1 - 1, -1)`, both with the same range of y. Only y values of changes need a place in the tree.",
    ],
    proof="The volume in the rectangle is S(x2) − S(x1 − 1), where S(x) is the sum of all earlier changes with first coordinate at most x and second coordinate from y1 to y2. So each question becomes two one-sided steps. If a change and a later step stand in the same short block at the start, they are compared directly. Otherwise they come together at exactly one level from two neighbouring blocks, the change in the early one and the step in the late one. There the change is inserted before the step asks exactly if its x is at most the x of the step, since both blocks are sorted by x. The tree then adds its w exactly if its y lies in the range. So each change that counts is added once per step, with the right sign. A change after the question never stands in the early block of such a pair, so it is never counted. Removing the inserted changes leaves an empty tree for the next pair. Leaving out y values that belong to no change is allowed, because the borders of the range are turned into numbers of places by searching in the sorted list.",
    complexity="At most 2q steps, log₂(2q) levels, and O(log q) per step and level: O(q log² q) time and O(q) memory. The sums stay within 10^14. Looking at every earlier change for each question needs up to 2.5·10^9 checks.",
    failure="Sorting by x straight away. Then a question can see changes that were only written down after it.",
    transfer_q="Now the inspectors stand beside the forester and want each answer at once. Which data structure would you nest into which? What does it cost in memory compared with this solution?",
)


def gen_e24(rng, i):
    if i < 8:
        k = rng.randint(1, 3)
        rows = [rng.randint(0, [4, 6, 8][i % 3]) for _ in range(k)]
    elif i < 12:
        k = [30, 200, 60, 200][i - 8]
        rows = [rng.randint(0, [60, 90, 400, 1500][i - 8]) for _ in range(k)]
    else:
        rows = [rng.randint(0, 10 ** 9) for _ in range(300)]
    return f"{len(rows)}\n{' '.join(map(str, rows))}\n"


exercise(
    id="B11-E24", slot="reserve", title="Putting out lanterns in pairs", family="b11-lantern-pairs", skill="grundy-games", level=2790, minutes=90,
    statement="""
    In a park there are `k` straight rows of burning lanterns. Row `i` has `n_i` lanterns. Two guards put them out in a kind of game.

    They take turns. A move puts out two burning lanterns that stand directly next to each other in the same row. A lantern that is out stays out, and it still stands between its neighbours: two lanterns with a dark one between them are not next to each other. Whoever finds no such pair any more loses.

    Both guards play without mistakes. In how many rows can the first guard make a first move that wins for certain?
    """,
    input="First line `k`. Second line `n_1 … n_k`.",
    output="The number of rows with a winning first move. It is `0` if the second guard wins.",
    constraints="1 ≤ k ≤ 10^5, 0 ≤ n_i ≤ 10^9",
    samples=["3\n4 2 3\n", "2\n5 5\n"],
    tests=["1\n0\n", "1\n1\n", "1\n2\n", "1\n5\n", "2\n2 3\n", "3\n6 7 1\n", "1\n15\n", "1\n35\n", "2\n15 49\n", "3\n17 52 4\n", "2\n1000000000 999999966\n", "4\n18 32 53 87\n"],
    gen=gen_e24, n=13,
    solution="""
    def main():
        k = int(input())
        rows = list(map(int, input().split()))
        # results of all moves and value of a row, for 0 to 174 lanterns
        after, value = [], []
        for n in range(175):
            results = {value[i] ^ value[n - 2 - i] for i in range(n // 2)}
            v = 0
            while v in results:
                v += 1
            after.append(results)
            value.append(v)
        # from 141 lanterns on, 34 more change nothing
        small = [n if n < 175 else 141 + (n - 141) % 34 for n in rows]
        x = 0
        for n in small:
            x ^= value[n]
        print(sum(value[n] ^ x in after[n] for n in small) if x else 0)

    main()
    """,
    oracle="""
    from functools import lru_cache
    k = int(input())
    rows = list(map(int, input().split()))

    def moves(state):
        for r, n in enumerate(state):
            for i in range(n - 1):
                yield r, tuple(sorted(state[:r] + (i, n - 2 - i) + state[r + 1:]))

    @lru_cache(maxsize=None)
    def winning(state):
        state = tuple(n for n in state if n > 1)
        return any(not winning(s) for r, s in moves(state))

    if k <= 3 and max(rows) <= 8:
        print(len({r for r, s in moves(tuple(rows)) if not winning(s)}))
    else:
        # table up to 1534 straight from the rule; longer rows are shortened by 34 only down to that size
        limit = min(max(rows), 1534)
        value = []
        for n in range(limit + 1):
            seen = {value[i] ^ value[n - 2 - i] for i in range(n // 2)}
            value.append(next(v for v in range(n + 2) if v not in seen))
        rows = [n if n <= limit else 1501 + (n - 1501) % 34 for n in rows]
        x = 0
        for n in rows:
            x ^= value[n]
        good = {n: any(value[i] ^ value[n - 2 - i] ^ value[n] ^ x == 0 for i in range(n // 2)) for n in set(rows)}
        print(sum(good[n] for n in rows))
    """,
    wrong=[("uses the period from the very beginning", """
    k = int(input())
    rows = [n % 34 for n in map(int, input().split())]
    value = []
    for n in range(35):
        seen = {value[i] ^ value[n - 2 - i] for i in range(n // 2)}
        value.append(next(v for v in range(n + 2) if v not in seen))
    x = 0
    for n in rows:
        x ^= value[n]
    print(sum(any(value[i] ^ value[n - 2 - i] ^ value[n] == x for i in range(n // 2)) for n in rows) if x else 0)
    """), ("counts the rows as if always the first two lanterns went out", """
    k = int(input())
    rows = list(map(int, input().split()))
    print(sum(n > 1 for n in rows) if sum(n // 2 for n in rows) % 2 else 0)
    """), ("treats a row with n lanterns as a pile of n // 2 coins", """
    k = int(input())
    rows = [n // 2 for n in map(int, input().split())]
    x = 0
    for a in rows:
        x ^= a
    print(sum(a ^ x < a for a in rows) if x else 0)
    """)],
    hints=[
        "What is left of a row after one move? Which parts can no longer influence each other?",
        "Rows with 0 to 6 lanterns have the values 0, 0, 1, 1, 2, 0, 3. Check the value for 5: the possible splits are 0 + 3 and 1 + 2.",
        "A move turns a row of n into two rows i and n − 2 − i. The value of n is the smallest number that no value(i) ⊕ value(n − 2 − i) has. A table to 10^9 is impossible, so look at the values for a few hundred lanterns.",
        "The values repeat every 34 lanterns, but not from the start. The last exception is a row of 52. If the repetition holds for long enough, it holds for ever. Find out how long is long enough.",
        "Compute the table to 174 and for each n the set of values after one move. Shorten larger n by multiples of 34 into the range 141 to 174. X = XOR of all values. Row n has a winning move exactly if value(n) ⊕ X is in its set.",
        "`small = n if n < 175 else 141 + (n - 141) % 34`. If X = 0, print 0. Rows with the same number of lanterns each count.",
    ],
    proof="Putting out two neighbours splits a row of n into independent rows of i and n − 2 − i lanterns. So the value g(n) is the smallest number not in M(n) = {g(i) ⊕ g(n − 2 − i)}, and the whole game has the value X, the XOR over all rows. A move in row n wins exactly if it leaves the value 0, which means that it gives this row the value g(n) ⊕ X. For X = 0 this is impossible, since g(n) is not in M(n). Now the long rows. The table up to 174 shows g(n + 34) = g(n) for all n from 53 to 140. Claim: this holds for all n ≥ 53. Take n ≥ 141 and assume it for all smaller numbers from 53 on. A move from n + 34 leaves parts i ≤ j with i + j = n + 32 ≥ 173, so j ≥ 87. Then j − 34 ≥ 53, and by assumption g(j) = g(j − 34). So the same value results from the move in row n that leaves i and j − 34. Conversely, a move from n leaves i ≤ j with i + j = n − 2 ≥ 139, so j ≥ 70, and g(j + 34) = g(j), so row n + 34 has a move with the same value. Hence M(n + 34) = M(n) and g(n + 34) = g(n). This proves the claim and also shows that from 141 on, the sets M repeat too. So shortening a row into the range 141 to 174 changes neither its value nor its winning moves.",
    complexity="The table takes 175² / 4 steps, independent of the input. After that O(k). Without the repetition a table up to 10^9 would need about 10^17 steps.",
    failure="Seeing a repetition in the table and using it from 0 on, or trusting it without a reason why it cannot break later.",
    transfer_q="Now each row is closed to a ring around a pond. What does the first move in a ring of n lanterns leave? How do you get the value of a ring from the table you already have?",
)

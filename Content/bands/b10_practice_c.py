from authoring import exercise


def gen_e09(rng, i):
    n = rng.randint(1, 7) if i < 10 else 300
    q = rng.randint(3, 8) if i < 10 else 300
    top = [3, 5, 8][i % 3] if i < 10 else 10 ** 9
    if i in (3, 6):
        top_m = 0
    else:
        top_m = top
    offers = [f"{rng.randint(0, top_m)} {rng.randint(0, 4 * top if i < 10 else top)}\n" for _ in range(n)]
    xs = [rng.randint(0, 12 if i < 10 else top) for _ in range(q)]
    return f"{n} {q}\n" + "".join(offers) + " ".join(map(str, xs)) + "\n"


exercise(
    id="B10-E09", slot="debug", title="The price finder and the tiny shop", family="b10-parallel-tariffs", skill="hull-optimization", level=2430, minutes=40,
    statement="""
    A comparison site knows `n` electricity tariffs. Tariff `i` costs `m_i` cents per unit plus a fixed fee of `b_i` cents. For each of `q` customers, who use `x` units, the program below should print the lowest total price.

    It has worked for months with long price lists. This week a new supplier sent a list with only a few, very similar tariffs, and some customers were shown a price that is too high.

    Find a small list that shows the fault, explain it, and repair the program without giving up its speed.
    """,
    input="First line `n` and `q`. Then `n` lines `m_i b_i`. Last line `q` values of `x`.",
    output="`q` lines: the lowest price for each customer.",
    constraints="1 ≤ n, q ≤ 2·10^5, 0 ≤ m_i, b_i, x ≤ 10^9",
    samples=["4 5\n5 0\n1 14\n3 5\n2 6\n1 2 3 8 9\n"],
    tests=["2 2\n4 9\n4 2\n0 3\n", "2 2\n4 2\n4 9\n0 3\n", "3 3\n0 5\n0 1\n0 3\n0 1 1000000000\n", "1 2\n1000000000 1000000000\n0 1000000000\n",
           "4 4\n5 0\n2 6\n0 100\n0 7\n1 2 3 50\n", "5 3\n3 8\n3 6\n1 9\n1 12\n1 7\n0 1 5\n"],
    gen=gen_e09, n=12,
    starter="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        tariffs = [(data[2 + 2 * i], data[3 + 2 * i]) for i in range(n)]
        tariffs.sort(key=lambda t: -t[0])
        hull = []
        for m3, b3 in tariffs:
            if hull and hull[-1][0] == m3:
                continue
            while len(hull) >= 2:
                (m1, b1), (m2, b2) = hull[-2], hull[-1]
                if (b3 - b1) * (m1 - m2) <= (b2 - b1) * (m1 - m3):
                    hull.pop()
                else:
                    break
            hull.append((m3, b3))
        out = []
        for x in data[2 + 2 * n:]:
            lo, hi = 0, len(hull) - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if hull[mid][0] * x + hull[mid][1] <= hull[mid + 1][0] * x + hull[mid + 1][1]:
                    hi = mid
                else:
                    lo = mid + 1
            out.append(hull[lo][0] * x + hull[lo][1])
        print("\\n".join(map(str, out)))

    main()
    """,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        tariffs = [(data[2 + 2 * i], data[3 + 2 * i]) for i in range(n)]
        tariffs.sort(key=lambda t: (-t[0], t[1]))
        hull = []
        for m3, b3 in tariffs:
            if hull and hull[-1][0] == m3:
                continue
            while len(hull) >= 2:
                (m1, b1), (m2, b2) = hull[-2], hull[-1]
                if (b3 - b1) * (m1 - m2) <= (b2 - b1) * (m1 - m3):
                    hull.pop()
                else:
                    break
            hull.append((m3, b3))
        out = []
        for x in data[2 + 2 * n:]:
            lo, hi = 0, len(hull) - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if hull[mid][0] * x + hull[mid][1] <= hull[mid + 1][0] * x + hull[mid + 1][1]:
                    hi = mid
                else:
                    lo = mid + 1
            out.append(hull[lo][0] * x + hull[lo][1])
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    tariffs = [tuple(map(int, input().split())) for _ in range(n)]
    for x in map(int, input().split()):
        print(min(m * x + b for m, b in tariffs))
    """,
    wrong=[("lets the later of two parallel tariffs replace the earlier one", """
    n, q = map(int, input().split())
    fee = {}
    for _ in range(n):
        m, b = map(int, input().split())
        fee[m] = b
    for x in map(int, input().split()):
        print(min(m * x + b for m, b in fee.items()))
    """), ("replaces a parallel tariff but does not check the one before it again", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    tariffs = sorted(((data[2 + 2 * i], data[3 + 2 * i]) for i in range(n)), key=lambda t: -t[0])
    hull = []
    for m3, b3 in tariffs:
        if hull and hull[-1][0] == m3:
            hull[-1] = (m3, min(b3, hull[-1][1]))
            continue
        while len(hull) >= 2:
            (m1, b1), (m2, b2) = hull[-2], hull[-1]
            if (b3 - b1) * (m1 - m2) <= (b2 - b1) * (m1 - m3):
                hull.pop()
            else:
                break
        hull.append((m3, b3))
    for x in data[2 + 2 * n:]:
        lo, hi = 0, len(hull) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if hull[mid][0] * x + hull[mid][1] <= hull[mid + 1][0] * x + hull[mid + 1][1]:
                hi = mid
            else:
                lo = mid + 1
        print(hull[lo][0] * x + hull[lo][1])
    """)],
    hints=[
        "The price shown is too high, never too low. So the best tariff is missing from the list the program keeps. Where can a tariff be thrown away?",
        "What is the smallest list in which two tariffs are \"very similar\"? Try two tariffs, in both orders.",
        "Two tariffs with the same price per unit never meet. The one with the lower fee wins for every x. The program must keep that one.",
        "Look at the sorting. In which order do tariffs with equal m arrive in the loop? Python's sort keeps the input order for equal keys.",
        "Either sort so that the lowest fee comes first among equal m, or find the lowest fee per m before you build the list.",
        "The key can be a pair: `key=lambda t: (-t[0], t[1])`. The `continue` is then correct.",
    ],
    proof="After sorting by (−m, b), the first tariff of each group with equal m has the lowest fee in its group. For every x it is at most as expensive as the others of the group, so skipping them never changes the minimum. The remaining tariffs have strictly falling slopes. Then all differences of slopes in the three-line test are positive, and the test removes a line only if it is nowhere strictly lowest. The search finds the first tariff that is not worse than its right neighbour, which is the lowest one, because neighbours meet at growing x.",
    complexity="O(n log n + q log n) time, O(n) memory. Products reach 10^18 for prices and about 10^18 for the cross products too, so 64-bit signed integers are just enough here.",
    failure="Replacing the last line when a cheaper parallel one arrives, and stopping there. The lower line can also make the line before it useless, so the test must run again.",
    transfer_q="The site also wants the *name* of the best tariff, and for equal prices the one that came first in the list. Which comparisons need a second look?",
)


def gen_e10(rng, i):
    sizes = [(1, 1), (2, 2), (3, 3), (2, 4), (3, 4), (5, 5), (4, 6), (1, 5), (8, 10), (7, 7), (65, 193), (100, 150)]
    n, m = sizes[i % len(sizes)]
    top = 1000 if i >= 8 else 4
    return f"{n} {m}\n{' '.join(str(rng.randint(0, top)) for _ in range(n))}\n{' '.join(str(rng.randint(1, top)) for _ in range(m))}\n"


exercise(
    id="B10-E10", slot="debug", title="The total that disappeared", family="b10-lost-last-total", skill="convolution", level=2400, minutes=35,
    statement="""
    Two boxes contain numbered tickets. The first box has `a_i` tickets with the number `i`, for i from 0 to n − 1. The second box has `b_j` tickets with the number `j`, for j from 0 to m − 1. Somebody draws one ticket from each box and adds the numbers.

    The program below should print, for every total from 0 to n + m − 2, in how many ways it can be drawn, modulo 998,244,353.

    Its author tested it with boxes of 3 and 2 numbers, and with many random sizes. Still, for a few sizes the last total is missing in the output, and the first one is too large. Find the smallest such sizes and repair the program.
    """,
    input="First line `n` and `m`. Second line `a_0 … a_(n−1)`. Third line `b_0 … b_(m−1)`.",
    output="n + m − 1 numbers on one line, modulo 998,244,353.",
    constraints="1 ≤ n, m ≤ 10^5, 0 ≤ a_i, b_j ≤ 1000",
    samples=["3 2\n1 2 1\n3 1\n"],
    tests=["1 1\n5\n7\n", "1 2\n3\n1 1\n", "2 2\n1 1\n1 1\n", "2 3\n1 0\n0 0 2\n", "4 5\n1 1 1 1\n1 1 1 1 1\n", "9 8\n1 0 0 0 0 0 0 0 1\n1 0 0 0 0 0 0 1\n", "1 9\n2\n1 2 3 4 5 6 7 8 9\n"],
    gen=gen_e10, n=12,
    starter="""
    import sys

    MOD = 998244353

    def transform(a, w):
        n = len(a)
        if n == 1:
            return a
        even = transform(a[0::2], w * w % MOD)
        odd = transform(a[1::2], w * w % MOD)
        out, x = [0] * n, 1
        for k in range(n // 2):
            t = x * odd[k] % MOD
            out[k] = (even[k] + t) % MOD
            out[k + n // 2] = (even[k] - t) % MOD
            x = x * w % MOD
        return out

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        a, b = data[2:2 + n], data[2 + n:2 + n + m]
        highest = n + m - 2
        size = 1
        while size < highest:
            size *= 2
        fa, fb = [0] * size, [0] * size
        for i, x in enumerate(a):
            fa[i % size] += x
        for j, x in enumerate(b):
            fb[j % size] += x
        w = pow(3, (MOD - 1) // size, MOD)
        product = [x * y % MOD for x, y in zip(transform(fa, w), transform(fb, w))]
        back = transform(product, pow(w, MOD - 2, MOD))
        shrink = pow(size, MOD - 2, MOD)
        print(*[x * shrink % MOD for x in back][:highest + 1])

    main()
    """,
    solution="""
    import sys

    MOD = 998244353

    def transform(a, w):
        n = len(a)
        if n == 1:
            return a
        even = transform(a[0::2], w * w % MOD)
        odd = transform(a[1::2], w * w % MOD)
        out, x = [0] * n, 1
        for k in range(n // 2):
            t = x * odd[k] % MOD
            out[k] = (even[k] + t) % MOD
            out[k + n // 2] = (even[k] - t) % MOD
            x = x * w % MOD
        return out

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        a, b = data[2:2 + n], data[2 + n:2 + n + m]
        need = n + m - 1
        size = 1
        while size < need:
            size *= 2
        w = pow(3, (MOD - 1) // size, MOD)
        fa = transform(a + [0] * (size - n), w)
        fb = transform(b + [0] * (size - m), w)
        back = transform([x * y % MOD for x, y in zip(fa, fb)], pow(w, MOD - 2, MOD))
        shrink = pow(size, MOD - 2, MOD)
        print(*[x * shrink % MOD for x in back[:need]])

    main()
    """,
    oracle="""
    n, m = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    ways = [0] * (n + m - 1)
    for i in range(n):
        for j in range(m):
            ways[i + j] += a[i] * b[j]
    print(*[x % 998244353 for x in ways])
    """,
    wrong=[("adds a zero at the end, but leaves the first total wrong", """
    n, m = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    size = 1
    while size < n + m - 2:
        size *= 2
    ways = [0] * size
    for i in range(n):
        for j in range(m):
            ways[(i + j) % size] += a[i] * b[j]
    ways.append(0)
    print(*[x % 998244353 for x in ways[:n + m - 1]])
    """), ("chooses the size from the longer box only", """
    n, m = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    size = 1
    while size < 2 * max(n, m) - 2:
        size *= 2
    ways = [0] * size
    for i in range(n):
        for j in range(m):
            ways[(i + j) % size] += a[i] * b[j]
    print(*[x % 998244353 for x in ways[:n + m - 1]])
    """)],
    hints=[
        "How many different totals are there for boxes with 2 and 2 numbers? List them, then count them.",
        "Totals 0, 1 and 2 are three values. Which transform size does the program choose for highest = 2?",
        "In a transform of size N, position N is the same as position 0. So all positions 0 … highest must be smaller than N.",
        "\"Smaller than N\" for the highest position means N ≥ highest + 1. Compare this with the loop condition.",
        "Use the number of totals, need = n + m − 1, and double the size while it is below need. After that, no index has to be taken modulo the size.",
        "The bug appears exactly when n + m − 2 is a power of two: 1, 2, 4, 8, … So the boxes (1, 2) and (2, 2) already show it.",
    ],
    proof="The product polynomial has positions 0 … n + m − 2. A transform of size N delivers it modulo x^N − 1, that is, position s is added to position s mod N. All positions stay in place exactly if N ≥ n + m − 1. The old loop guarantees only N ≥ n + m − 2. This is not enough exactly when N = n + m − 2, so when that number is a power of two. Then only the highest position wraps, onto position 0. That explains both symptoms: the first total is too large by a_(n−1)·b_(m−1), and only N = n + m − 2 numbers exist, so the last one is missing. With the new condition the result is exact modulo the prime.",
    complexity="O(N log N) time and memory O(N) with N < 2(n + m). The recursion depth is log₂ N, at most 18.",
    failure="Repairing the output instead of the size: the missing number can be added, but the first one is still polluted.",
    transfer_q="For which task is the *wrapped* result exactly what you want? Describe one with a round table.",
)


def gen_e11(rng, i):
    big = i >= 11
    n = 60 if big else rng.randint(1, 6)
    q = 350 if big else rng.randint(4, 18)
    rows, active, name = [], [], 0
    for _ in range(q):
        x = rng.random()
        if x < 0.35:
            rows.append("?\n")
        elif x < 0.6 and active:
            rows.append(f"- {active.pop(rng.randrange(len(active)))}\n")
        else:
            name += 1
            active.append(name)
            rows.append(f"+ {name} {rng.randint(1, n)} {rng.randint(1, n)}\n")
    return f"{n} {q}\n" + "".join(rows)


exercise(
    id="B10-E11", slot="contrast", title="The spare cable", family="b10-spare-after-removal", skill="offline-dynamic-connectivity", level=2450, minutes=55,
    statement="""
    A computer lab has `n` machines. Cables are plugged in and pulled out during the day, and the log of the whole day is available. For every `?` in the log, print the number of separate groups of machines at that moment.

    The flawed program below has a simple idea: "A cable that joined two groups when it was plugged in is *important*. When an important cable is pulled, there is one group more. When any other cable is pulled, nothing changes."

    Do not repair it yet. First give one legal log for which it prints a wrong number. Then write a correct program for the full limits.
    """,
    input="First line `n` and `q`. Then `q` lines: `+ id a b` plugs in cable `id` between `a` and `b`, `- id` pulls it out, `?` asks. An id is used for one cable only.",
    output="One number for each `?`.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ id ≤ q, 1 ≤ a, b ≤ n. A pulled cable was plugged in at that moment. The log contains at least one `?`.",
    samples=["4 7\n+ 1 1 2\n+ 2 2 3\n?\n- 1\n?\n+ 3 1 3\n?\n"],
    tests=["1 1\n?\n", "3 5\n+ 1 1 2\n+ 2 2 3\n+ 3 3 1\n- 1\n?\n", "2 5\n+ 1 1 2\n+ 2 1 2\n- 1\n?\n?\n", "2 4\n+ 1 1 1\n?\n- 1\n?\n",
           "4 11\n+ 1 1 2\n+ 2 2 3\n+ 3 3 4\n+ 4 4 1\n- 2\n?\n- 4\n?\n+ 5 2 4\n?\n?\n", "5 3\n?\n+ 1 5 1\n?\n"],
    gen=gen_e11, n=13,
    flawed="""
    n, q = map(int, input().split())
    important = {}

    def root_table():
        root = list(range(n + 1))
        for a, b in important.values():
            old, new = root[a], root[b]
            root = [new if r == old else r for r in root]
        return root

    root = root_table()
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            a, b = int(row[2]), int(row[3])
            if root[a] != root[b]:
                important[row[1]] = (a, b)
                root = root_table()
        elif row[0] == "-":
            if row[1] in important:
                del important[row[1]]
                root = root_table()
        else:
            print(n - len(important))
    """,
    valid="""
    def problem():
        try:
            n, q = map(int, input().split())
            if not (1 <= n <= 200000 and 1 <= q <= 200000):
                return "n and q must be between 1 and 200000"
            used, active, asked = set(), set(), 0
            for _ in range(q):
                row = input().split()
                if row == ["?"]:
                    asked += 1
                elif row and row[0] == "+" and len(row) == 4:
                    name, a, b = map(int, row[1:])
                    if name in used or not 1 <= name <= q:
                        return "each id from 1 to q may be plugged in once"
                    if not (1 <= a <= n and 1 <= b <= n):
                        return "machines are numbered 1 to n"
                    used.add(name)
                    active.add(name)
                elif row and row[0] == "-" and len(row) == 2:
                    if int(row[1]) not in active:
                        return "only a plugged cable can be pulled"
                    active.remove(int(row[1]))
                else:
                    return "unknown line"
            return "" if asked else "the log needs at least one ?"
        except (ValueError, EOFError):
            return "the format is wrong"

    text = problem()
    print("invalid: " + text if text else "valid")
    """,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        born, ends = {}, {}
        spans = []
        asked = 0
        p = 2
        for _ in range(q):
            kind = data[p]
            if kind == b"+":
                born[data[p + 1]] = asked
                ends[data[p + 1]] = (int(data[p + 2]), int(data[p + 3]))
                p += 4
            elif kind == b"-":
                spans.append((born.pop(data[p + 1]), asked, ends[data[p + 1]]))
                p += 2
            else:
                asked += 1
                p += 1
        for name, start in born.items():
            spans.append((start, asked, ends[name]))
        size = 1
        while size < asked:
            size *= 2
        stored = [[] for _ in range(2 * size)]
        for lo, hi, pair in spans:
            lo += size
            hi += size
            while lo < hi:
                if lo & 1:
                    stored[lo].append(pair)
                    lo += 1
                if hi & 1:
                    hi -= 1
                    stored[hi].append(pair)
                lo //= 2
                hi //= 2
        parent = list(range(n + 1))
        weight = [1] * (n + 1)
        log, marks, out = [], [], []
        stack = [1]
        while stack:
            v = stack.pop()
            if v < 0:
                keep = marks.pop()
                while len(log) > keep:
                    b = log.pop()
                    weight[parent[b]] -= weight[b]
                    parent[b] = b
                continue
            marks.append(len(log))
            stack.append(-1)
            for a, b in stored[v]:
                while parent[a] != a:
                    a = parent[a]
                while parent[b] != b:
                    b = parent[b]
                if a != b:
                    if weight[a] < weight[b]:
                        a, b = b, a
                    parent[b] = a
                    weight[a] += weight[b]
                    log.append(b)
            if v < size:
                stack.append(2 * v + 1)
                stack.append(2 * v)
            elif v - size < asked:
                out.append(n - len(log))
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    plugged = {}
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            plugged[row[1]] = (int(row[2]), int(row[3]))
        elif row[0] == "-":
            del plugged[row[1]]
        else:
            near = {v: set() for v in range(1, n + 1)}
            for a, b in plugged.values():
                near[a].add(b)
                near[b].add(a)
            left, groups = set(near), 0
            while left:
                groups += 1
                todo = [left.pop()]
                while todo:
                    for w in near[todo.pop()] & left:
                        left.discard(w)
                        todo.append(w)
            print(groups)
    """,
    wrong=[("counts cables, not groups", """
    n, q = map(int, input().split())
    active = {}
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            active[row[1]] = row[2] != row[3]
        elif row[0] == "-":
            del active[row[1]]
        else:
            print(max(1, n - sum(active.values())))
    """), ("promotes one spare cable without checking that it reconnects the two parts", """
    n, q = map(int, input().split())
    important, spare = {}, {}
    def root_table():
        root = list(range(n + 1))
        for a, b in important.values():
            old, new = root[a], root[b]
            root = [new if r == old else r for r in root]
        return root
    for _ in range(q):
        row = input().split()
        if row[0] == "+":
            root = root_table()
            a, b = int(row[2]), int(row[3])
            (important if root[a] != root[b] else spare)[row[1]] = (a, b)
        elif row[0] == "-":
            if row[1] in spare:
                del spare[row[1]]
            else:
                del important[row[1]]
                if spare:
                    name = next(iter(spare))
                    important[name] = spare.pop(name)
        else:
            print(n - len(important))
    """)],
    hints=[
        "What does the word *important* mean at the moment a cable is plugged in? Can this change later without touching the cable?",
        "You need a cable that joins nothing new when it comes, but is needed later. Three machines and three cables are enough.",
        "After 1–2, 2–3, 1–3, pull 1–2. All three machines are still connected through machine 3. The flawed program says there are two groups.",
        "Repairing the idea means finding a replacement cable after each removal, which is hard to do fast. Since the whole log is known, avoid removals instead.",
        "Each cable is plugged in during one block of questions. Store it in the canonical nodes of a segment tree over the questions, walk the tree, join on entry, undo on exit. At a leaf print n minus the number of successful joins.",
        "Only the `?` lines need leaves: count the questions so far when a cable comes and when it goes. The pair of these two counts is its half-open block.",
    ],
    proof="Counterexample: after 1–2, 2–3, 3–1 the last cable is not important. When 1–2 is pulled, the program reports one group more, but 1–3–2 still connects all three. Importance depends on the order of plugging and not only on the present cables, so no fixed label per cable can be right. The correct program numbers the questions. A cable is seen by question t exactly if it was plugged in before t and not pulled before t, which means that t lies in its half-open block. The canonical nodes cover this block without overlap, so on the way to leaf t each such cable is joined exactly once, and all others are undone or not yet joined. Every successful join lowers the number of groups by one. The log contains only successful joins at this point, so n − len(log) is the number of groups.",
    complexity="O(n + q log q log n) time and O(n + q log q) memory. The flawed program is also slow, but its speed is not the fault.",
    failure="Promoting any spare cable after a removal. It must connect exactly the two parts that were separated, and finding such a cable is the hard part of the online problem.",
    transfer_q="Suppose cables are always pulled in the reverse order of plugging. What becomes of the flawed idea then?",
)


def gen_e12(rng, i):
    big = i >= 11
    n = 500 if big else rng.randint(1, 10)
    q = 400 if big else rng.randint(4, 12)
    kinds = [2, 3, 3, 4][i % 4]
    votes = [rng.randint(1, kinds) for _ in range(n)]
    rows = []
    for _ in range(q):
        l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
        rows.append(f"{l} {r}\n")
    return f"{n} {q}\n{' '.join(map(str, votes))}\n" + "".join(rows)


exercise(
    id="B10-E12", slot="contrast", title="More than half of the voices", family="b10-majority-in-range", skill="mergeable-summaries", level=2420, minutes=45,
    statement="""
    During a long meeting `n` votes were cast one after the other. Vote `i` names candidate `v_i`. For a question `l r`, look only at the votes from number `l` to number `r`. If some candidate has *more than half* of these votes, print this candidate, otherwise print `0`.

    The flawed program below stores for each block of votes a pair: a candidate and a number. When it joins two blocks with different candidates, it keeps the pair with the larger number. At the end it even counts the real votes of the candidate it found, so it never prints a false winner.

    Still, it is wrong. Give one legal input that shows it. Then write a correct program.
    """,
    input="First line `n` and `q`. Second line `v_1 … v_n`. Then `q` lines `l r`.",
    output="One line per question.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ v_i ≤ 10^9, 1 ≤ l ≤ r ≤ n",
    samples=["6 4\n3 3 1 3 2 2\n1 4\n1 6\n5 6\n3 4\n"],
    tests=["1 1\n9\n1 1\n", "5 3\n1 1 2 2 2\n1 5\n1 4\n2 5\n", "8 3\n1 1 1 2 2 2 2 2\n1 8\n1 6\n2 7\n", "7 2\n1 2 3 3 3 1 3\n1 7\n1 6\n", "9 2\n1 1 2 3 3 2 2 2 2\n1 9\n3 9\n", "4 3\n1000000000 7 1000000000 1000000000\n1 4\n1 2\n1 3\n"],
    gen=gen_e12, n=13,
    flawed="""
    from bisect import bisect_left, bisect_right

    n, q = map(int, input().split())
    votes = list(map(int, input().split()))
    places = {}
    for i, c in enumerate(votes):
        places.setdefault(c, []).append(i)

    def join(x, y):
        if x[0] == y[0]:
            return (x[0], x[1] + y[1])
        return x if x[1] >= y[1] else y

    tree = [(0, 0)] * n + [(c, 1) for c in votes]
    for v in range(n - 1, 0, -1):
        tree[v] = join(tree[2 * v], tree[2 * v + 1])
    for _ in range(q):
        l, r = map(int, input().split())
        lo, hi, best = l - 1 + n, r + n, (0, 0)
        while lo < hi:
            if lo & 1:
                best = join(best, tree[lo])
                lo += 1
            if hi & 1:
                hi -= 1
                best = join(best, tree[hi])
            lo //= 2
            hi //= 2
        where = places[best[0]]
        real = bisect_right(where, r - 1) - bisect_left(where, l - 1)
        print(best[0] if 2 * real > r - l + 1 else 0)
    """,
    valid="""
    def problem():
        try:
            n, q = map(int, input().split())
            if not (1 <= n <= 200000 and 1 <= q <= 200000):
                return "n and q must be between 1 and 200000"
            votes = list(map(int, input().split()))
            if len(votes) != n or not all(1 <= v <= 10 ** 9 for v in votes):
                return "the second line needs n candidates from 1 to 10^9"
            for _ in range(q):
                l, r = map(int, input().split())
                if not 1 <= l <= r <= n:
                    return "each question needs 1 <= l <= r <= n"
            return ""
        except (ValueError, EOFError):
            return "the format is wrong"

    text = problem()
    print("invalid: " + text if text else "valid")
    """,
    solution="""
    import sys
    from bisect import bisect_left, bisect_right

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        votes = data[2:2 + n]
        places = {}
        for i, c in enumerate(votes):
            places.setdefault(c, []).append(i)
        who = [0] * n + votes
        lead = [0] * n + [1] * n
        for v in range(n - 1, 0, -1):
            a, b = 2 * v, 2 * v + 1
            if who[a] == who[b]:
                who[v], lead[v] = who[a], lead[a] + lead[b]
            elif lead[a] >= lead[b]:
                who[v], lead[v] = who[a], lead[a] - lead[b]
            else:
                who[v], lead[v] = who[b], lead[b] - lead[a]
        out = []
        for j in range(2 + n, 2 + n + 2 * q, 2):
            l, r = data[j] - 1, data[j + 1]
            lo, hi = l + n, r + n
            c, k = 0, 0
            while lo < hi:
                part = []
                if lo & 1:
                    part.append(lo)
                    lo += 1
                if hi & 1:
                    hi -= 1
                    part.append(hi)
                for v in part:
                    if who[v] == c:
                        k += lead[v]
                    elif lead[v] > k:
                        c, k = who[v], lead[v] - k
                    else:
                        k -= lead[v]
                lo //= 2
                hi //= 2
            where = places.get(c, [])
            real = bisect_left(where, r) - bisect_left(where, l)
            out.append(c if 2 * real > r - l else 0)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    from collections import Counter
    n, q = map(int, input().split())
    votes = list(map(int, input().split()))
    for _ in range(q):
        l, r = map(int, input().split())
        c, k = Counter(votes[l - 1:r]).most_common(1)[0]
        print(c if 2 * k > r - l + 1 else 0)
    """,
    wrong=[("prints the most frequent candidate even without a majority", """
    from collections import Counter
    n, q = map(int, input().split())
    votes = list(map(int, input().split()))
    for _ in range(q):
        l, r = map(int, input().split())
        print(Counter(votes[l - 1:r]).most_common(1)[0][0])
    """), ("accepts exactly half of the votes", """
    n, q = map(int, input().split())
    votes = list(map(int, input().split()))
    for _ in range(q):
        l, r = map(int, input().split())
        part = sorted(votes[l - 1:r])
        c = part[len(part) // 2]
        print(c if 2 * part.count(c) >= len(part) else 0)
    """)],
    hints=[
        "The final count protects against false winners. What kind of mistake is left?",
        "A real winner can be lost on the way. Try votes where the winner is spread over several blocks, for example 1 1 2 2 2.",
        "If two votes for different candidates are removed together, a candidate with more than half of the votes still has more than half of the rest.",
        "Store for each block a candidate and its *surplus* after such pairs were removed. Two surpluses for different candidates cancel each other.",
        "join: same candidate, add the surpluses; different candidates, keep the larger one's candidate with the *difference*. After the last join, count the real votes of the remaining candidate in l … r with binary search in its list of places.",
        "In code the only change in the joining rule is `return (x[0], x[1] - y[1])` when x has the larger number, and the mirrored line for y.",
    ],
    proof="Counterexample: votes 1 1 2 2 2, question 1 5. Depending on the blocks, the two votes for 1 beat a part of the votes for 2, and the pair for 2 is thrown away, although 2 has three of five votes. In the correct rule each block's summary stands for this fact: its votes can be split into pairs with two different candidates, plus `lead` votes that all name `who`. For single votes it is true. For two blocks with the same candidate, join the rests. With different candidates, form min(lead) new pairs from the two rests. If a candidate w has more than half of the votes in the range, each pair contains at most one vote for w. So w cannot live in the pairs alone, and the rest must name w. So the only possible winner is `who`, and the real count decides.",
    complexity="O(n + q log n) time and O(n) memory. The summary has constant size. Counting real votes costs O(log n) with sorted places.",
    failure="Trusting the candidate without counting. The surplus shows who *could* have a majority, not that one exists: for 1 2 3 the rest names one candidate.",
    transfer_q="A question now asks for all candidates with more than a *third* of the votes. How many can there be, and what must a block store?",
)

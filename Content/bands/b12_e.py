from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e07(rng, i):
    if i < 11:
        k = rng.randint(2, 3)
        n = rng.randint(3, 8 if k == 2 else 7)
        p = [0.5, 0.75, 1.0][i % 3]
    else:
        n, k, p = 70, 4, 0.35
    pairs = [(a, b) for a in range(1, n + 1) for b in range(1, a) if rng.random() < p]
    rng.shuffle(pairs)
    return f"{n} {len(pairs)} {k}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


E07 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m, k = data[:3]
    rivals = [[] for _ in range(n)]
    for j in range(3, 3 + 2 * m, 2):
        a, b = data[j] - 1, data[j + 1] - 1
        rivals[a].append(b)
        rivals[b].append(a)
    hall = [0] * n
    count = [[0] * k for _ in range(n)]
    for v in range(n):
        count[v][0] = len(rivals[v])
    todo = list(range(n))
    while todo:
        v = todo.pop()
        row, old = count[v], hall[v]
        if row[old] * k <= len(rivals[v]):
            continue
        new = row.index(min(row))
        hall[v] = new
        for w in rivals[v]:
            count[w][old] -= 1
            count[w][new] += 1
            if hall[w] == new:
                todo.append(w)
    print(*[h + 1 for h in hall])

main()
"""

exercise(
    id="B12-E07", slot="guided", title="Rivals in the market halls", family="b12-market-halls", skill="monovariants", level=2800, minutes=50,
    statement="""
    A city moves `n` stall holders into `k` market halls. There are `m` pairs of rivals. Every stall holder signs only under one condition: at most one `k`-th of their own rivals may be in the same hall. With 7 rivals and 3 halls that means at most 2 rivals, because 3 would be more than 7/3.

    The halls are large enough for everybody. Find an assignment that all stall holders sign. One always exists.
    """,
    input="First line `n`, `m` and `k`. Then `m` lines `a b`: stall holders `a` and `b` are rivals.",
    output="One line with `n` hall numbers from 1 to `k`. Any correct assignment is accepted.",
    constraints="1 ≤ n ≤ 10^5, 0 ≤ m ≤ 2·10^5, 2 ≤ k ≤ 10. No pair appears twice, a ≠ b. Nobody has more than 100 rivals.",
    samples=["5 7 2\n1 2\n1 3\n2 3\n3 4\n4 5\n3 5\n1 4\n"],
    tests=["1 0 2\n", "2 1 2\n1 2\n", "3 3 2\n1 2\n2 3\n3 1\n", "4 6 3\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4\n", "6 5 2\n1 2\n1 3\n1 4\n1 5\n1 6\n",
           "6 9 2\n1 4\n1 5\n1 6\n2 4\n2 5\n2 6\n3 4\n3 5\n3 6\n"],
    gen=gen_e07, n=13,
    solution=E07,
    oracle=r"""
    import itertools
    n, m, k = map(int, input().split())
    pairs = [tuple(int(x) - 1 for x in input().split()) for _ in range(m)]
    degree = [0] * n
    for a, b in pairs:
        degree[a] += 1
        degree[b] += 1

    def crowd(h):
        same = [0] * n
        for a, b in pairs:
            if h[a] == h[b]:
                same[a] += 1
                same[b] += 1
        return same

    if n <= 8:
        # the assignment with the fewest rival pairs under one roof
        best = min(itertools.product(range(k), repeat=n), key=lambda h: sum(crowd(h)))
    else:
        best = [v * 7 % k for v in range(n)]
        while True:
            same = crowd(best)
            bad = [v for v in range(n) if same[v] * k > degree[v]]
            if not bad:
                break
            v = bad[-1]
            best[v] = min(range(k), key=lambda c: sum(best[a + b - v] == c for a, b in pairs if v in (a, b)))
    print(*[h + 1 for h in best])
    """,
    checker=r"""
    def check(inp, out, expected):
        d = list(map(int, inp.split()))
        n, m, k = d[:3]
        try:
            h = [int(x) for x in out.split()]
        except ValueError:
            return False
        if len(h) != n or not all(1 <= x <= k for x in h):
            return False
        same, degree = [0] * (n + 1), [0] * (n + 1)
        for j in range(3, 3 + 2 * m, 2):
            a, b = d[j], d[j + 1]
            for v in (a, b):
                degree[v] += 1
                same[v] += h[a - 1] == h[b - 1]
        return all(same[v] * k <= degree[v] for v in range(1, n + 1))
    """,
    wrong=[("places everybody once, in the best hall at that moment", r"""
    n, m, k = map(int, input().split())
    rivals = [[] for _ in range(n)]
    for _ in range(m):
        a, b = (int(x) - 1 for x in input().split())
        rivals[a].append(b); rivals[b].append(a)
    hall = [-1] * n
    for v in range(n):
        row = [sum(hall[w] == c for w in rivals[v]) for c in range(k)]
        hall[v] = row.index(min(row))
    print(*[h + 1 for h in hall])
    """), ("moves all unhappy stall holders at the same time", r"""
    n, m, k = map(int, input().split())
    rivals = [[] for _ in range(n)]
    for _ in range(m):
        a, b = (int(x) - 1 for x in input().split())
        rivals[a].append(b); rivals[b].append(a)
    hall = [0] * n
    for _ in range(50):
        new = hall[:]
        for v in range(n):
            row = [sum(hall[w] == c for w in rivals[v]) for c in range(k)]
            if row[hall[v]] * k > len(rivals[v]):
                new[v] = row.index(min(row))
        hall = new
    print(*[h + 1 for h in hall])
    """), ("deals out the halls in turn", r"""
    n, m, k = map(int, input().split())
    print(*[v % k + 1 for v in range(n)])
    """)],
    hints=[
        "Start with any assignment. Somebody is unhappy. What is the obvious thing to do for that person, and what could go wrong for the others?",
        "Take three mutual rivals and two halls, all in hall 1. Everybody has 2 rivals there, more than 2/2 = 1. Move one of them. Count the pairs of rivals under one roof before and after.",
        "Watch one number for the whole city: the pairs of rivals who share a hall. If an unhappy person moves to the hall with the fewest of their rivals, this number falls by at least 1.",
        "Keep a table count[v][hall] with the rivals of v in each hall, and a to-do list of people to check. With the table a check costs O(1).",
        "Put everybody in hall 1 and on the to-do list. Take a person from the list. If they are unhappy, move them to the hall with the smallest count, update the counts of all their rivals, and put the rivals in the new hall back on the list.",
        "The unhappy test is `count[v][hall[v]] * k > len(rivals[v])`. Multiplying avoids fractions.",
    ],
    proof="""
    **A better hall exists.** Let v have d rivals. The k counts of v add up to d, so the smallest count is at most d/k. If v is unhappy, the count in the present hall is greater than d/k. So the smallest count is strictly smaller.

    **The falling number.** Let P be the number of rival pairs in the same hall. When v moves alone, only pairs that contain v change. P falls by the old count and rises by the new one, so it falls by at least 1. P starts at no more than m and is never negative, so there are at most m moves. The process stops.

    **When it stops, everybody is happy.** Invariant: each unhappy person is on the to-do list. At the start everybody is on it. A person who was found happy can become unhappy only when a rival enters their hall, and then the program puts them back. A person who has just moved has at most d/k rivals in the new hall and is happy. An empty list therefore means that nobody is unhappy. This also proves that a valid assignment always exists.
    """,
    complexity="At most m moves. Each costs O(D + k) for a largest number of rivals D, and adds at most D checks of O(1). In total O(n·k + m·(D + k)), about 2·10^7 steps here.",
    failure="Moving all unhappy people in one round. Two rivals may both run to the other hall and meet again. The number P no longer has to fall, and the process can swing for ever.",
    transfer_q="Each pair of rivals now has a strength, and the rule is about the sum of strengths. Does the argument still prove that the process stops? What happens to the bound on the number of moves?",
)


def gen_e08(rng, i):
    big = i == 12
    n = 60 if big else rng.randint(1, 7)
    m = 150 if big else rng.randint(1, 9)
    q = 150 if big else rng.randint(2, 8)
    top = [1, 4, 9][i % 3] if not big else 10 ** 9
    rows = [f"{rng.randint(1, n)} {rng.randint(1, top)}\n" for _ in range(m)]
    asks = []
    for _ in range(q):
        l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
        asks.append(f"{l} {r} {rng.randint(1, max(2, top * m // 2))}\n")
    return f"{n} {m} {q}\n" + "".join(rows) + "".join(asks)


E08 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m, q = data[:3]
    days = [(data[j], data[j + 1]) for j in range(3, 3 + 2 * m, 2)]
    base = 3 + 2 * m
    asks = [tuple(data[j:j + 3]) for j in range(base, base + 3 * q, 3)]
    low, high = [0] * q, [m] * q          # answer as an index 0..m, m = never
    while True:
        bucket = [[] for _ in range(m)]
        busy = False
        for j in range(q):
            if low[j] < high[j]:
                bucket[(low[j] + high[j]) // 2].append(j)
                busy = True
        if not busy:
            break
        tree = [0] * (n + 1)
        for t in range(m):
            shelf, amount = days[t]
            while shelf <= n:
                tree[shelf] += amount
                shelf += shelf & -shelf
            for j in bucket[t]:
                left, right, need = asks[j]
                stock = 0
                while right:
                    stock += tree[right]
                    right &= right - 1
                left -= 1
                while left:
                    stock -= tree[left]
                    left &= left - 1
                if stock >= need:
                    high[j] = t
                else:
                    low[j] = t + 1
    print("\n".join(str(x + 1) if x < m else "-1" for x in low))

main()
"""

exercise(
    id="B12-E08", slot="guided", title="The first day with enough stock", family="b12-first-full-day", skill="parallel-binary-search", level=2800, minutes=50,
    statement="""
    A warehouse has `n` shelves in a row, all empty at first. On day `t` exactly one delivery arrives: `x_t` boxes for shelf `p_t`. Nothing is ever taken away.

    There are `q` customers. A customer has the shelves `l` to `r` and needs `c` boxes in total from them. For each customer, find the first day on whose evening the shelves `l … r` together hold at least `c` boxes.
    """,
    input="First line `n`, `m` and `q`. Then `m` lines `p_t x_t` for the days 1 … m. Then `q` lines `l r c`.",
    output="One line per customer: the first day, or `-1` if the shelves never hold enough.",
    constraints="1 ≤ n, m, q ≤ 10^5, 1 ≤ x_t ≤ 10^9, 1 ≤ l ≤ r ≤ n, 1 ≤ c ≤ 10^14",
    samples=["4 5 4\n2 3\n4 1\n1 2\n2 2\n3 5\n1 2 5\n2 3 5\n4 4 2\n1 4 1\n"],
    tests=["1 1 2\n1 5\n1 1 5\n1 1 6\n", "3 3 3\n1 1\n1 1\n1 1\n1 1 3\n2 3 1\n1 3 2\n", "5 4 3\n5 10\n1 10\n3 10\n2 10\n1 3 20\n2 4 20\n1 5 40\n",
           "2 3 2\n1 1000000000\n2 1000000000\n1 1000000000\n1 2 2000000001\n1 1 2000000000\n"],
    gen=gen_e08, n=13,
    solution=E08,
    oracle=r"""
    n, m, q = map(int, input().split())
    days = [tuple(map(int, input().split())) for _ in range(m)]
    for _ in range(q):
        l, r, c = map(int, input().split())
        got, answer = 0, -1
        for t, (p, x) in enumerate(days, 1):
            if l <= p <= r:
                got += x
                if got >= c:
                    answer = t
                    break
        print(answer)
    """,
    wrong=[("asks for more than c instead of at least c", swap(E08, "if stock >= need:", "if stock > need:")),
           ("keeps the boxes of the previous round on the shelves", swap(swap(E08, "        tree = [0] * (n + 1)\n", ""), "    while True:\n", "    tree = [0] * (n + 1)\n    while True:\n")),
           ("asks each customer before the delivery of the day is on the shelf", swap(E08, "high[j] = t\n                else:\n                    low[j] = t + 1", "high[j] = t\n                else:\n                    low[j] = t + 1").replace(
               "bucket[(low[j] + high[j]) // 2]", "bucket[min(m - 1, (low[j] + high[j]) // 2 + 1)]"))],
    hints=[
        "For one customer the stock of their shelves never falls. So the days split into *not enough yet* and *enough*. How would you find the border for a single customer?",
        "One customer needs about log m tests. Each test is *how much is on the shelves l..r after day t*. Now 10⁵ customers want tests at different days. In which order would you answer them?",
        "Each customer has an interval [low, high] that contains the answer. In one round every customer asks about the middle of their own interval. All these questions together need only one walk through the days.",
        "A Fenwick tree over the shelves gives range sums while the days pass. Lists of customers per day tell you whom to serve after each delivery.",
        "Repeat: put each open customer into the list of their middle day. Start with an empty tree. For each day add the delivery, then answer the customers in that day's list and halve their intervals. Stop when all intervals are single days. Day m + 1 stands for never.",
        "Inside a round: `if stock >= need: high[j] = t` and otherwise `low[j] = t + 1`. A fresh tree is needed for each round.",
    ],
    proof="""
    Fix a customer and let F(t) be the stock of their shelves after day t. All deliveries are positive, so F never falls, and the days with F(t) ≥ c form a final block of the calendar, which may be empty.

    **Invariant for each customer:** every day before `low` has F < c, and every day from `high` on has F ≥ c, where the artificial day m (counting from 0) stands for *never* and counts as enough. It holds at the start. In a round, the tree contains exactly the deliveries of the days 0 … t when the customer asks about t, because it starts empty and grows day by day. So the test is right, and both updates keep the invariant.

    **End.** While low < high, the middle satisfies low ≤ t < high, so the interval gets strictly shorter, and its length is at most halved. After at most ⌈log₂(m + 1)⌉ rounds low = high, and the invariant says that this day is the first one with enough stock.
    """,
    complexity="⌈log₂(m+1)⌉ rounds, each with m updates and at most q range sums: O((m + q) log m log n) time and O(n + m + q) memory.",
    failure="Reusing the tree of the last round. The deliveries are then counted twice, and the found days come out too early.",
    transfer_q="Some deliveries are now negative (returns). Why does the method break, and for which kind of question would it still be correct?",
)


def gen_e09(rng, i):
    n = rng.randint(2, 7) if i < 11 else 50
    q = rng.randint(8, 18) if i < 11 else 500
    boss = [0] * (n + 1)

    def top(v):
        while boss[v]:
            v = boss[v]
        return v
    rows = []
    while len(rows) < q:
        kind = rng.choice("JJLDDD")
        a, b = rng.randint(1, n), rng.randint(1, n)
        if kind == "J":
            if boss[a] or top(b) == a:
                continue
            boss[a] = b
            rows.append(f"J {a} {b}\n")
        elif kind == "L":
            if not boss[a]:
                continue
            boss[a] = 0
            rows.append(f"L {a}\n")
        else:
            rows.append(f"D {a}\n")
    return f"{n} {q}\n" + "".join(rows)


E09 = r"""
import sys

def main():
    lines = sys.stdin.read().split("\n")
    n, q = map(int, lines[0].split())
    size = [0] + [1] * n
    up = [0] * (n + 1)
    left = [0] * (n + 1)
    right = [0] * (n + 1)

    def pull(x):
        size[x] = 1 + size[left[x]] + size[right[x]]

    def is_top(x):
        p = up[x]
        return p == 0 or (left[p] != x and right[p] != x)

    def rotate(x):
        p = up[x]
        g = up[p]
        if not is_top(p):
            if left[g] == p:
                left[g] = x
            else:
                right[g] = x
        if left[p] == x:
            b = right[x]
            left[p], right[x] = b, p
        else:
            b = left[x]
            right[p], left[x] = b, p
        if b:
            up[b] = p
        up[p], up[x] = x, g
        pull(p)
        pull(x)

    def splay(x):
        while not is_top(x):
            p = up[x]
            if not is_top(p):
                rotate(p if (left[up[p]] == p) == (left[p] == x) else x)
            rotate(x)

    def access(x):          # afterwards x is on top and holds exactly the chain from the head to x
        last, y = 0, x
        while y:
            splay(y)
            right[y] = last
            pull(y)
            last, y = y, up[y]
        splay(x)

    out = []
    for line in lines[1:1 + q]:
        kind, *who = line.split()
        a = int(who[0])
        access(a)
        if kind == "J":
            up[a] = int(who[1])
        elif kind == "L":
            up[left[a]] = 0
            left[a] = 0
            pull(a)
        else:
            out.append(size[a] - 1)
    print("\n".join(map(str, out)))

main()
"""

exercise(
    id="B12-E09", slot="debug", title="The chart that forgets who left", family="b12-chart-depth", skill="dynamic-forests", level=2820, minutes=60,
    statement="""
    A company chart is a forest. At first all `n` people work alone. `J a b`: person `a`, who has no boss, starts to work for `b` and brings the whole team along. `L a`: person `a` leaves the boss, again with the whole team. `D a`: print how many people are above `a`, counting the boss, the boss's boss and so on.

    The program below keeps the chart in search trees that rearrange themselves. It is fast, and it answers most questions correctly. After some sequences it prints a number that is too large. Find a short sequence that shows it, and repair the program.
    """,
    input="First line `n` and `q`. Then `q` lines in the format above.",
    output="One line per `D`.",
    constraints="1 ≤ n ≤ 10^5, 1 ≤ q ≤ 2·10^5. All changes are legal: in `J a b`, person `a` has no boss and `b` is not in the team of `a`. In `L a`, person `a` has a boss. At least one line is a `D`.",
    samples=["4 8\nJ 2 1\nJ 3 2\nD 3\nJ 4 3\nD 4\nL 3\nD 4\nD 2\n"],
    tests=["1 1\nD 1\n", "3 5\nJ 3 2\nJ 2 1\nD 3\nD 2\nD 1\n", "3 6\nJ 2 1\nJ 3 1\nD 2\nD 3\nD 1\nD 2\n",
           "5 11\nJ 2 1\nJ 3 2\nJ 4 3\nJ 5 4\nD 5\nD 3\nL 3\nD 3\nD 5\nJ 3 1\nD 5\n", "2 5\nJ 1 2\nD 1\nL 1\nD 1\nD 2\n"],
    gen=gen_e09, n=12,
    starter=swap(E09, "            right[y] = last\n            pull(y)\n", "            right[y] = last\n"),
    solution=E09,
    oracle=r"""
    n, q = map(int, input().split())
    boss = [0] * (n + 1)
    for _ in range(q):
        kind, *who = input().split()
        a = int(who[0])
        if kind == "J":
            boss[a] = int(who[1])
        elif kind == "L":
            boss[a] = 0
        else:
            steps = 0
            while boss[a]:
                a = boss[a]
                steps += 1
            print(steps)
    """,
    wrong=[("the unrepaired program", swap(E09, "            right[y] = last\n            pull(y)\n", "            right[y] = last\n")),
           ("cuts the pointer upwards but keeps the pointer downwards", swap(E09, "            left[a] = 0\n            pull(a)", "            pull(a)"))],
    hints=[
        "The answers are sometimes too large, never too small. Which people are counted although they are not above `a`?",
        "Try three people: 2 works for 1, 3 works for 2. Ask D 3, then D 2, then D 1. Write down the search tree and the stored sizes after each question.",
        "The stored size of a node must equal 1 + the sizes of its two children at any time when somebody reads it. List all lines that change a child.",
        "Rotations refresh sizes. The line in access that replaces the deeper part of the chain also changes a child, but it is not a rotation.",
        "After every change of `left` or `right`, recompute the size of that node before anything reads it. Check the three places: rotate, access and L.",
        "The loop body in access should read: splay(y), set right[y], pull(y), move up.",
    ],
    proof="""
    **The fault.** When x is already on top of its search tree and has a deeper part on its right, access(x) cuts that part off, and no rotation follows. The old size stays. `D x` then counts people *below* x as well. If the loop runs more than once, the last splay rotates x above all other touched nodes and refreshes them on the way, which hides the fault.

    **The repaired program.** Invariant: at the end of each operation, size[y] = 1 + size[left[y]] + size[right[y]] for every y. A rotation changes the children of p and x only, and recomputes p, then x. For ancestors of x inside the same search tree the set below them does not change. In access, y is on top when its right child is replaced, so y is the only node with a changed set, and it is recomputed at once. The same holds for a in `L a`. `J a b` changes no child at all, only a pointer from a search tree to the person above it.

    After access(a), the search tree of a contains exactly the chain from the head of the team to a. So size[a] − 1 is the number of people above a.
    """,
    complexity="O(log n) amortized per line, as for every structure of this kind, and O(n) memory. The extra line costs O(1) per step of access.",
    failure="Adding a correction to the printed answer, for example subtracting the size of the right child. The stored sizes stay wrong and spoil a later question.",
    transfer_q="Instead of the number of people above a, you want the number of people in the whole team *below* a. Which further value must each node store?",
)

from authoring import exercise


def gen_e19(rng, i):
    big = i >= 11
    n = [450, 330][i - 11] if big else rng.randint(1, 11)
    top = [10 ** 9, 25][i - 11] if big else [3, 5, 9][i % 3]
    rows = []
    for j in range(n):
        drift = j * top // n if i % 2 else 0
        w, h = (min(top, 1 + (drift + rng.randint(0, top)) // (2 if i % 2 else 1)) for _ in range(2))
        rows.append(f"{w} {h} {rng.randint(1, 10 ** 9 if i == 11 else 9)}\n")
    return f"{n}\n" + "".join(rows)


exercise(
    id="B11-E19", slot="transfer", title="An evening at the auction", family="b11-auction-line", skill="offline-divide-conquer", level=2700, minutes=80,
    statement="""
    An auction offers `n` paintings one after another, in the order of the catalogue. A museum wants to hang the paintings it buys in one line, in the order in which it bought them. In this line, every painting must be wider *and* higher than the one before it. Equal is not enough.

    The museum can afford every painting. For each one it knows how many visitors it will attract. Paintings that it lets go are gone.

    How many visitors can the best line attract? The catalogue is known before the auction.
    """,
    input="First line `n`. Then `n` lines `w_i h_i v_i` in the order of the auction: width, height and number of visitors.",
    output="The largest total number of visitors.",
    constraints="1 ≤ n ≤ 10^5, 1 ≤ w_i, h_i, v_i ≤ 10^9",
    samples=["6\n2 3 4\n4 1 9\n3 5 3\n5 4 6\n4 6 5\n6 6 2\n"],
    tests=["1\n1 1 1\n", "3\n5 5 2\n5 6 3\n6 5 4\n", "3\n3 3 7\n2 2 7\n1 1 7\n", "4\n1 1 1000000000\n2 2 1000000000\n3 3 1000000000\n4 4 1000000000\n", "4\n1 1 1\n2 2 1\n3 3 1\n1 9 5\n", "5\n1 4 3\n2 1 3\n3 5 3\n4 2 3\n5 3 3\n"],
    gen=gen_e19, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        wide, high, best = data[1::3], data[2::3], data[3::3]
        level = {h: r for r, h in enumerate(sorted(set(high)), 1)}
        top = len(level)
        rank = [level[h] for h in high]
        value = best[:]
        tree = [0] * (top + 1)
        width_of = wide.__getitem__

        def solve(lo, hi):
            if hi - lo <= 24:
                # short parts: comparing all pairs is faster than sorting
                for j in range(lo + 1, hi):
                    w, h, total = wide[j], high[j], best[j] - value[j]
                    for i in range(lo, j):
                        if wide[i] < w and high[i] < h and best[i] > total:
                            total = best[i]
                    best[j] = total + value[j]
                return
            mid = (lo + hi) // 2
            solve(lo, mid)
            early = sorted(range(lo, mid), key=width_of)
            k = 0
            for j in sorted(range(mid, hi), key=width_of):
                while k < len(early) and wide[early[k]] < wide[j]:
                    y, total = rank[early[k]], best[early[k]]
                    while y <= top and tree[y] < total:
                        tree[y] = total
                        y += y & -y
                    k += 1
                y, total = rank[j] - 1, 0
                while y > 0:
                    if tree[y] > total:
                        total = tree[y]
                    y -= y & -y
                if total + value[j] > best[j]:
                    best[j] = total + value[j]
            for i in early[:k]:
                y = rank[i]
                while y <= top and tree[y]:
                    tree[y] = 0
                    y += y & -y
            solve(mid, hi)

        solve(0, n)
        print(max(best))

    main()
    """,
    oracle="""
    n = int(input())
    pictures = [tuple(map(int, input().split())) for _ in range(n)]
    if n <= 11:
        best = 0
        for choice in range(1, 1 << n):
            line = [pictures[i] for i in range(n) if choice >> i & 1]
            if all(a[0] < b[0] and a[1] < b[1] for a, b in zip(line, line[1:])):
                best = max(best, sum(p[2] for p in line))
        print(best)
    else:
        total = []
        for j, (w, h, v) in enumerate(pictures):
            total.append(v + max((total[i] for i in range(j) if pictures[i][0] < w and pictures[i][1] < h), default=0))
        print(max(total))
    """,
    wrong=[("accepts equal widths and heights", """
    n = int(input())
    pictures = [tuple(map(int, input().split())) for _ in range(n)]
    total = []
    for j, (w, h, v) in enumerate(pictures):
        total.append(v + max((total[i] for i in range(j) if pictures[i][0] <= w and pictures[i][1] <= h), default=0))
    print(max(total))
    """), ("ignores the order of the auction", """
    n = int(input())
    pictures = sorted(tuple(map(int, input().split())) for _ in range(n))
    total = []
    for j, (w, h, v) in enumerate(pictures):
        total.append(v + max((total[i] for i in range(j) if pictures[i][0] < w and pictures[i][1] < h), default=0))
    print(max(total))
    """), ("continues only the longest line, not the most valuable one", """
    n = int(input())
    pictures = [tuple(map(int, input().split())) for _ in range(n)]
    total = []
    for j, (w, h, v) in enumerate(pictures):
        length, visitors = max((total[i] for i in range(j) if pictures[i][0] < w and pictures[i][1] < h), default=(0, 0))
        total.append((length + 1, visitors + v))
    print(max(t[1] for t in total))
    """), ("handles the right half before the results of the left half reach it", """
    n = int(input())
    pictures = [tuple(map(int, input().split())) for _ in range(n)]
    best = [p[2] for p in pictures]
    def solve(lo, hi):
        if hi - lo < 2:
            return
        mid = (lo + hi) // 2
        solve(lo, mid)
        solve(mid, hi)
        for j in range(mid, hi):
            for i in range(lo, mid):
                if pictures[i][0] < pictures[j][0] and pictures[i][1] < pictures[j][1]:
                    best[j] = max(best[j], best[i] + pictures[j][2])
    solve(0, n)
    print(max(best))
    """)],
    hints=[
        "Let best(j) be the most visitors of a line that ends with painting j. Which earlier paintings can stand directly before j?",
        "Paintings (1, 1), (2, 2), (3, 3) with one visitor each. best is 1, 2, 3. To get the 3, you need the *finished* value of painting 2.",
        "There are three conditions: earlier in the catalogue, narrower, lower. Checking all pairs takes n² steps. One of the conditions can be settled by splitting the catalogue in the middle.",
        "For pairs across the cut only width and height are left: go through both halves by width and keep the largest best for each height in a Fenwick tree for maxima.",
        "solve(lo, hi): first solve the left half completely. Then let it contribute to the right half. Only then solve the right half. For the contribution, insert strictly narrower paintings and ask for heights strictly below.",
        "The query is `rank[j] - 1`. A maximum cannot be taken back, so clean the tree by writing 0 along the paths of the inserted paintings.",
    ],
    proof="best(j) = v_j + the largest best(i) over all i < j with w_i < w_j and h_i < h_j, or v_j alone. The last step of a line shows this, and the answer is the largest best(j). We show by induction on the length of a part: if solve(lo, hi) is called when every j in the part has received the contributions of all i < lo, then at its end all best values in the part are final. In a short part the program goes from left to right and compares each j with all earlier i of the part, so every value is final before it is used. Otherwise the left half fulfils the assumption, so its values are final after the first call. The step across the cut gives each j on the right exactly the allowed i from the left half: i < j holds, the strictly narrower ones are in the tree when j asks, and the question covers strictly lower heights. Now every j on the right has the contributions of all i < mid, so the second call is allowed and finishes the right half. The start solve(0, n) has nothing to wait for. A place in the tree covers everything that the places before it on a path cover. So an insertion may stop at the first place that is large enough, and clearing may stop at the first 0. Every position that was changed lies on the path of an inserted painting, so the tree is empty again afterwards.",
    complexity="O(n log² n) time: each painting takes part in log₂ n steps across a cut, each with sorting and tree operations of O(log n). Memory O(n). The recursion is only log₂ n deep. Totals reach 10^14.",
    failure="Solving both halves first and combining them afterwards, as when counting pairs. The right half then works with values that are not finished.",
    transfer_q="The museum now also wants to know how many different best lines there are. Which operation in the tree changes, and what must you watch for with equal totals?",
)


def gen_e20(rng, i):
    if i < 10:
        n = rng.randint(2, 6)
        top = [2, 3, 4][i % 3] if n < 5 else 2
    else:
        n, top = [(150, 30), (260, 60), (90, 7)][i - 10]
    label = list(range(2, n + 1))
    rng.shuffle(label)
    label = [1] + label
    boss = [0] * (n + 1)
    for v in range(1, n):
        low = 0 if i % 3 == 0 else max(0, v - 2)
        boss[label[v]] = label[rng.randint(low, v - 1)]
    files = [rng.randint(0, top) for _ in range(n)]
    return f"{n}\n{' '.join(map(str, boss[2:]))}\n{' '.join(map(str, files))}\n"


exercise(
    id="B11-E20", slot="transfer", title="Passing files upstairs", family="b11-files-to-the-top", skill="grundy-games", level=2690, minutes=65,
    statement="""
    An authority has `n` offices. Office 1 is the head office. Every other office `i` has exactly one superior office `b_i`, and if you go from superior to superior you always reach the head office in the end. In office `i` there are `a_i` files, which all look alike.

    Two clerks play a game during the lunch break. In turn, each one chooses an office other than the head office and passes at least one of the files that lie there at that moment to its superior office. It may be all of them. Files in the head office stay there. Whoever cannot move any file loses.

    Both play without mistakes. How many different first moves win for the clerk who begins? Two moves are different if they start in different offices or if the number of files is different.
    """,
    input="First line `n`. Second line `b_2 … b_n`. Third line `a_1 … a_n`.",
    output="The number of winning first moves.",
    constraints="2 ≤ n ≤ 2·10^5, 0 ≤ a_i ≤ 10^9. The number of a superior office may be larger than that of the office itself.",
    samples=["4\n1 2 2\n5 1 3 2\n", "3\n1 1\n0 2 2\n"],
    tests=["2\n1\n0 0\n", "2\n1\n7 1000000000\n", "3\n1 2\n0 0 4\n", "3\n3 1\n0 3 1\n", "4\n1 2 3\n1 1 1 1\n", "6\n1 1 2 3 3\n0 4 1 3 5 2\n", "5\n1 1 1 1\n9 1 2 4 7\n", "5\n1 2 1 4\n0 5 1 3 9\n"],
    gen=gen_e20, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        boss = [0, 0] + data[1:n]
        files = [0] + data[n:2 * n]
        below = [[] for _ in range(n + 1)]
        for v in range(2, n + 1):
            below[boss[v]].append(v)
        odd = [False] * (n + 1)
        order = [1]
        for v in order:
            for w in below[v]:
                odd[w] = not odd[v]
                order.append(w)
        x = 0
        for v in range(2, n + 1):
            if odd[v]:
                x ^= files[v]
        wins = 0
        if x:
            for v in range(2, n + 1):
                if odd[v]:
                    wins += files[v] ^ x < files[v]
                else:
                    there = files[boss[v]]
                    wins += 1 <= (there ^ x) - there <= files[v]
        print(wins)

    main()
    """,
    oracle="""
    from functools import lru_cache
    n = int(input())
    boss = [0] + [b - 1 for b in map(int, input().split())]
    files = tuple(map(int, input().split()))

    def moves(state):
        for v in range(1, n):
            for m in range(1, state[v] + 1):
                new = list(state)
                new[v] -= m
                new[boss[v]] += m
                new[0] = 0
                yield tuple(new)

    @lru_cache(maxsize=None)
    def winning(state):
        return any(not winning(s) for s in moves(state))

    size = 1
    for a in files[1:]:
        size *= a + 1
    if n <= 6 and sum(files[1:]) <= 14 and size <= 3000:
        print(sum(not winning(s) for s in moves((0,) + files[1:])))
    else:
        # too large for a full search: try every single move and look at the binary columns of the odd floors
        def floor(v):
            steps = 0
            while v:
                v = boss[v]
                steps += 1
            return steps
        odd = [floor(v) % 2 for v in range(n)]
        columns = [sum(files[v] >> b & 1 for v in range(n) if odd[v]) % 2 for b in range(31)]
        def balanced(v, new):
            return all((columns[b] + (files[v] >> b & 1) + (new >> b & 1)) % 2 == 0 for b in range(31))
        count = 0
        for v in range(1, n):
            target = v if odd[v] else boss[v]
            if files[v] <= 1000:
                sizes = range(1, files[v] + 1)
            else:
                # only one new number can balance all columns
                goal = sum(((files[target] >> b & 1) ^ columns[b]) << b for b in range(31))
                sizes = [abs(goal - files[target])]
            for m in sizes:
                if 1 <= m <= files[v]:
                    count += balanced(target, files[target] + (-m if odd[v] else m))
        print(count)
    """,
    wrong=[("counts the files of all offices", """
    n = int(input())
    boss = [0, 0] + list(map(int, input().split()))
    files = [0] + list(map(int, input().split()))
    x = 0
    for a in files[2:]:
        x ^= a
    print(sum(a ^ x < a for a in files[2:]) if x else 0)
    """), ("forgets winning moves that raise the number in an odd office", """
    n = int(input())
    boss = [0, 0] + list(map(int, input().split()))
    files = [0] + list(map(int, input().split()))
    odd = [None, False] + [None] * (n - 1)
    for v in range(2, n + 1):
        way = []
        while odd[v] is None:
            way.append(v)
            v = boss[v]
        for w in reversed(way):
            odd[w] = not odd[boss[w]]
    x = 0
    for v in range(2, n + 1):
        x ^= files[v] if odd[v] else 0
    print(sum(files[v] ^ x < files[v] for v in range(2, n + 1) if odd[v]))
    """), ("moves every file on its own and counts steps", """
    n = int(input())
    boss = [0, 0] + list(map(int, input().split()))
    files = [0] + list(map(int, input().split()))
    steps = 0
    for v in range(2, n + 1):
        w, d = v, 0
        while w != 1:
            w, d = boss[w], d + 1
        steps += d * files[v]
    print(sum(files[2:]) if steps % 2 else 0)
    """)],
    hints=[
        "First solve the case in which all offices report directly to the head office. Which game with piles is this?",
        "Now a chain: head office – A – B, with 0 files in A and 4 in B. Who wins? What can the second clerk do after each move of the first?",
        "Files that lie two steps from the head office can always be passed on by the opponent, in the same number. Look only at the offices with an odd number of steps to the top.",
        "Let X be the XOR of the numbers of files in all offices with an odd number of steps. Every move changes exactly one of these numbers. A position is lost exactly if X = 0.",
        "If X = 0, print 0. An odd office with a files gives one winning move if (a ⊕ X) < a. An even office with a files, whose superior has c files, gives one if m = (c ⊕ X) − c is between 1 and a.",
        "Compute the steps with a queue from the head office down, because superior offices can have larger numbers. The head office has 0 steps and cannot be chosen.",
    ],
    proof="Every move brings files closer to the head office, so the game ends. Call an office odd if it is an odd number of steps from the head office. A move from an odd office goes to an even one, so it lowers one odd number and leaves the other odd ones alone. A move from an even office goes to an odd one and raises exactly that number. So each move changes exactly one odd number, and it really changes it. If X = 0, then X ≠ 0 after any move. If X ≠ 0, some odd number a has a 1 at the highest digit of X, and then (a ⊕ X) < a, so passing on a − (a ⊕ X) files leads to X = 0. At the end no file is left outside the head office and X = 0. By induction on the length of the game, exactly the positions with X = 0 are lost for the clerk to move. So the winning first moves are those that lead to X = 0. The one odd number that changes must turn from c into c ⊕ X. For a move from the odd office itself this needs c ⊕ X < c. For a move from an even office below it, the number passed must be m = (c ⊕ X) − c with 1 ≤ m ≤ a. So every office gives at most one winning move, and the program counts them all.",
    complexity="O(n) time and memory. The number of possible moves, up to 2·10^14, plays no role.",
    failure="Counting only moves that make a pile smaller. In this game a pile that matters can also grow, and such a move can win at once.",
    transfer_q="The head office now throws files away, and a clerk may also pass files *down* to an office directly below, but in total only 100 times per game. Does the set of lost positions change?",
)


def gen_e21(rng, i):
    big = i >= 11
    n = [58, 40][i - 11] if big else rng.randint(1, 6)
    q = [300, 420][i - 11] if big else rng.randint(4, 13)
    rows = []
    for _ in range(q):
        if n > 1 and rng.random() < 0.55:
            a, b = rng.sample(range(1, n + 1), 2)
            if i % 3 == 0 and abs(a - b) > 2:
                b = a + 1 if a < n else a - 1
            rows.append(f"1 {a} {b}\n")
        else:
            rows.append(f"2 {rng.randint(1, n)}\n")
    return f"{n} {q}\n" + "".join(rows)


exercise(
    id="B11-E21", slot="transfer", title="Garlands between the towns", family="b11-garland-parity", skill="xor-basis", level=2750, minutes=75,
    statement="""
    In a valley with `n` towns, some roads are to be decorated with garlands for a festival. At the beginning there are no roads, and no town has a choir. Then `q` events happen one after another:

    - `1 a b`: a new road between the towns `a` and `b` is opened. There may already be other roads between them.
    - `2 a`: if town `a` has no choir, one is founded. If it has a choir, the choir breaks up.

    An old custom says: in a town *with* a choir, an odd number of decorated roads must end. In a town *without* a choir the number must be even, and 0 is even.

    After each event the mayor asks: in how many ways can the roads that exist now be split into decorated and undecorated ones so that the custom is respected in all towns?
    """,
    input="First line `n` and `q`. Then `q` lines with the events.",
    output="`q` lines: the number of ways after each event, modulo 1,000,000,007.",
    constraints="1 ≤ n, q ≤ 2·10^5, a ≠ b for each road",
    samples=["4 8\n2 1\n2 3\n1 1 2\n1 2 3\n1 3 1\n1 1 3\n2 4\n2 2\n"],
    tests=["1 2\n2 1\n2 1\n", "2 5\n1 1 2\n1 1 2\n1 2 1\n2 1\n2 2\n", "4 6\n2 1\n2 3\n1 1 2\n1 3 4\n1 2 3\n1 4 1\n", "3 4\n1 1 2\n1 2 3\n1 3 1\n2 2\n", "5 7\n1 1 2\n1 3 4\n1 2 1\n1 4 3\n2 1\n2 5\n2 2\n"],
    gen=gen_e21, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        MOD = 10 ** 9 + 7
        parent = list(range(n + 1))
        size = [1] * (n + 1)
        choirs = [0] * (n + 1)

        def find(v):
            while parent[v] != v:
                parent[v] = parent[parent[v]]
                v = parent[v]
            return v

        unhappy, ways = 0, 1
        out = []
        p = 2
        for _ in range(q):
            a = find(data[p + 1])
            if data[p] == 1:
                b = find(data[p + 2])
                p += 3
                if a == b:
                    ways = 2 * ways % MOD
                else:
                    if size[a] < size[b]:
                        a, b = b, a
                    parent[b] = a
                    size[a] += size[b]
                    unhappy -= 2 * (choirs[a] & choirs[b])
                    choirs[a] ^= choirs[b]
            else:
                p += 2
                choirs[a] ^= 1
                unhappy += 1 if choirs[a] else -1
            out.append(0 if unhappy else ways)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    MOD = 10 ** 9 + 7
    want = 0
    if n <= 8:
        # ways[p]: number of choices for which exactly the towns in p have an odd number
        ways = [1] + [0] * (2 ** n - 1)
        for _ in range(q):
            event = list(map(int, input().split()))
            if event[0] == 1:
                road = 1 << (event[1] - 1) | 1 << (event[2] - 1)
                ways = [ways[p] + ways[p ^ road] for p in range(2 ** n)]
            else:
                want ^= 1 << (event[1] - 1)
            print(ways[want] % MOD)
    else:
        rows, roads = [], 0
        def reduce(x):
            for row in rows:
                x = min(x, x ^ row)
            return x
        for _ in range(q):
            event = list(map(int, input().split()))
            if event[0] == 1:
                roads += 1
                rest = reduce(1 << (event[1] - 1) | 1 << (event[2] - 1))
                if rest:
                    rows.append(rest)
                    rows.sort(reverse=True)
            else:
                want ^= 1 << (event[1] - 1)
            print(0 if reduce(want) else pow(2, roads - len(rows), MOD))
    """,
    wrong=[("checks only that the total number of choirs is even", """
    n, q = map(int, input().split())
    parent = list(range(n + 1))
    def find(v):
        while parent[v] != v:
            v = parent[v]
        return v
    choir, ways = set(), 1
    for _ in range(q):
        event = list(map(int, input().split()))
        if event[0] == 1:
            a, b = find(event[1]), find(event[2])
            if a == b:
                ways = ways * 2 % (10 ** 9 + 7)
            parent[a] = b
        else:
            choir ^= {event[1]}
        print(0 if len(choir) % 2 else ways)
    """), ("assumes that all towns are connected already", """
    n, q = map(int, input().split())
    parent = list(range(n + 1))
    def find(v):
        while parent[v] != v:
            v = parent[v]
        return v
    choir, roads = set(), 0
    for _ in range(q):
        event = list(map(int, input().split()))
        if event[0] == 1:
            roads += 1
            parent[find(event[1])] = find(event[2])
        else:
            choir ^= {event[1]}
        groups = [find(v) for v in choir]
        fine = all(groups.count(g) % 2 == 0 for g in set(groups))
        print(pow(2, max(0, roads - n + 1), 10 ** 9 + 7) if fine else 0)
    """), ("treats parallel roads as one road", """
    n, q = map(int, input().split())
    parent = list(range(n + 1))
    def find(v):
        while parent[v] != v:
            v = parent[v]
        return v
    choir, known, ways = set(), set(), 1
    for _ in range(q):
        event = list(map(int, input().split()))
        if event[0] == 1:
            pair = (min(event[1:]), max(event[1:]))
            a, b = find(event[1]), find(event[2])
            if a == b and pair not in known:
                ways = ways * 2 % (10 ** 9 + 7)
            known.add(pair)
            parent[a] = b
        else:
            choir ^= {event[1]}
        groups = [find(v) for v in choir]
        print(ways if all(groups.count(g) % 2 == 0 for g in set(groups)) else 0)
    """)],
    hints=[
        "Write each road as a set of its two end towns. What happens to the set of towns with an odd number when one more road is decorated?",
        "Two towns with a choir and a chain of roads between them: decorate the whole chain. In the towns on the way two decorated roads end. What if the two towns are not connected?",
        "It is a question about XOR combinations with n binary digits: how many sets of roads give exactly the set of choir towns? With n = 2·10^5 digits you cannot store a full basis. Which roads are superfluous for it?",
        "A road is superfluous exactly if its two ends are already connected. A set of towns can be reached exactly if every connected group contains an even number of them.",
        "Keep the groups, and for each group whether its number of choirs is odd. Count the odd groups. A road inside a group doubles the number of ways. A road between two groups joins them: two odd groups become one even group.",
        "The answer is 0 as long as the number of odd groups is not 0, otherwise `ways`. Joining: `odd_groups -= 2 * (odd[a] & odd[b])` and `odd[a] ^= odd[b]`.",
    ],
    proof="Decorating a road changes the parity at its two ends. So a choice of roads yields the XOR of its two-town sets. In each connected group every road adds 2 to the sum of the counts, so the number of towns with an odd count is even. Hence a group with an odd number of choirs makes the custom impossible. Now let every group have an even number of choirs. Pair them up inside the groups, and for each pair change the state of all roads on some way between the two. Inner towns of the way change twice, the two ends once. So a suitable choice exists. For the number: two suitable choices differ by a set of roads that leaves an even number at every town, and adding such a set to a suitable choice gives a suitable one. So the number of suitable choices equals the number Z of these even sets. A road that joins two groups when it is opened cannot be in any even set at that moment, because in one of the two groups it alone would give an odd sum. So Z stays the same. A road inside a group doubles Z: an even set without the new road is counted before, and those with the new road are the choices with odd counts exactly at its two ends, of which there are Z as well, since both ends lie in the same group. Starting from Z = 1 without roads, the program keeps Z, the parity of each group and the number of odd groups.",
    complexity="O((n + q) log n) with union by size, and nearly linear with shortened paths. Memory O(n). A basis of numbers with n binary digits would need up to n²/8 = 5·10^9 bytes.",
    failure="Checking only whether the number of choirs in the whole valley is even. Each connected group must be even by itself.",
    transfer_q="Roads can now also be closed again, and all events are known in advance. Which structure lets you take back the last joins, and how do you order the work in time?",
)

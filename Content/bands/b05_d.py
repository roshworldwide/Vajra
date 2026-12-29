from authoring import exercise


def _row(values):
    return " ".join(map(str, values))


def _gen_beat(rng, i):
    r, c = (rng.randint(1, 5), rng.randint(2, 6)) if i < 11 else (20, 22)
    g = [[rng.choice("...012#" if i % 3 else ".01122#") for _ in range(c)] for _ in range(r)]
    a, b = rng.sample(range(r * c), 2)
    g[a // c][a % c], g[b // c][b % c] = "S", "T"
    return "\n".join([f"{r} {c}", *("".join(x) for x in g)]) + "\n"


exercise(
    id="B05-E13", slot="checkpoint", title="The three-beat floor", family="b05-three-beat-floor", skill="bfs-fewest-edges", level=1540, minutes=28,
    statement="""
    In a game show, a player crosses a floor of tiles while music plays. The player stands on tile `S` at beat 0. On **every** following beat the player must step to a tile that shares a side with the current one. Standing still is not allowed. Tiles may be visited again.

    Some tiles are safe only at certain beats. A tile marked `0`, `1` or `2` is safe only when the beat number leaves this remainder after division by 3. Tiles marked `.` are always safe, and so are `S` and `T`. Tiles marked `#` are never safe. The player must arrive on a safe tile each time.

    At which beat can the player reach `T` at the earliest?
    """,
    input="First line: `R C`. Then `R` lines with `C` characters each. `S` and `T` occur once each.",
    output="The earliest beat, or `-1` if the player can never reach `T`.",
    constraints="1 ≤ R, C ≤ 300, R·C ≥ 2",
    samples=["2 3\nS2T\n..#\n", "1 4\nS.0T\n"],
    tests=["1 2\nST\n", "1 3\nS#T\n", "1 3\nS1T\n", "1 3\nS0T\n", "1 5\nS.21T\n", "2 2\nS0\n#T\n", "3 3\nS.0\n.#1\n..T\n", "2 4\nS..0\n###T\n", "1 6\n..S.1T\n"],
    gen=_gen_beat, n=13,
    solution="""
    import sys
    from collections import deque

    def main():
        data = sys.stdin.read().split()
        rows, cols = int(data[0]), int(data[1])
        floor = data[2:2 + rows]
        for r in range(rows):
            for c in range(cols):
                if floor[r][c] == "S":
                    start = (r, c)
        seen = {(start[0], start[1], 0)}
        queue = deque([(start[0], start[1], 0)])
        while queue:
            r, c, beat = queue.popleft()
            if floor[r][c] == "T":
                return beat
            phase = (beat + 1) % 3
            for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if not (0 <= y < rows and 0 <= x < cols):
                    continue
                tile = floor[y][x]
                if tile == "#" or (tile in "012" and int(tile) != phase):
                    continue
                if (y, x, phase) not in seen:
                    seen.add((y, x, phase))
                    queue.append((y, x, beat + 1))
        return -1

    print(main())
    """,
    oracle="""
    r, c = map(int, input().split())
    g = [input().strip() for _ in range(r)]
    cells = {(i, j): g[i][j] for i in range(r) for j in range(c) if g[i][j] != "#"}
    here = {p for p, t in cells.items() if t == "S"}
    goal = next(p for p, t in cells.items() if t == "T")
    answer = -1
    for beat in range(1, 3 * r * c + 2):
        safe = {p for p, t in cells.items() if t in ".ST" or int(t) == beat % 3}
        here = {(i + a, j + b) for i, j in here for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))} & safe
        if goal in here:
            answer = beat
            break
        if not here:
            break
    print(answer)
    """,
    wrong=[("visits every tile only once", """
    from collections import deque
    r, c = map(int, input().split())
    g = [input().strip() for _ in range(r)]
    s = next((i, j) for i in range(r) for j in range(c) if g[i][j] == "S")
    d = {s: 0}
    q = deque([s])
    ans = -1
    while q:
        i, j = q.popleft()
        if g[i][j] == "T":
            ans = d[i, j]
            break
        t = d[i, j] + 1
        for y, x in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= y < r and 0 <= x < c and (y, x) not in d and g[y][x] != "#" and (g[y][x] in ".ST" or int(g[y][x]) == t % 3):
                d[y, x] = t
                q.append((y, x))
    print(ans)
    """), ("lets the player wait on a tile", """
    from collections import deque
    r, c = map(int, input().split())
    g = [input().strip() for _ in range(r)]
    s = next((i, j) for i in range(r) for j in range(c) if g[i][j] == "S")
    d = {(s, 0): 0}
    q = deque([(s, 0)])
    ans = -1
    while q:
        (i, j), p = q.popleft()
        t = d[(i, j), p]
        if g[i][j] == "T":
            ans = t
            break
        n = (p + 1) % 3
        for y, x in ((i, j), (i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= y < r and 0 <= x < c and ((y, x), n) not in d and g[y][x] != "#" and (g[y][x] in ".ST" or int(g[y][x]) == n):
                d[(y, x), n] = t + 1
                q.append(((y, x), n))
    print(ans)
    """), ("checks the tile at the beat of leaving", """
    from collections import deque
    r, c = map(int, input().split())
    g = [input().strip() for _ in range(r)]
    s = next((i, j) for i in range(r) for j in range(c) if g[i][j] == "S")
    d = {(s, 0): 0}
    q = deque([(s, 0)])
    ans = -1
    while q:
        (i, j), p = q.popleft()
        t = d[(i, j), p]
        if g[i][j] == "T":
            ans = t
            break
        n = (p + 1) % 3
        for y, x in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= y < r and 0 <= x < c and ((y, x), n) not in d and g[y][x] != "#" and (g[y][x] in ".ST" or int(g[y][x]) == p):
                d[(y, x), n] = t + 1
                q.append(((y, x), n))
    print(ans)
    """)],
    hints=[
        "Is it enough to know on which tile the player stands? What else decides the next possible steps?",
        "The floor `S.0T`: the tile `0` can be entered at beats 3, 6, … The player reaches the `.` at beat 1 and must step back and forth. At which beat are they next to the `0` with the right remainder?",
        "Two moments with the same tile and the same remainder of the beat have the same future. Moments with different remainders do not.",
        "Explore pairs (tile, beat modulo 3) in rings. There are at most 3·R·C of them. A queue and a set of seen pairs are enough.",
        "Start with (S, 0). From a pair, the next remainder is (remainder + 1) mod 3. Add every neighbour that is safe at that remainder and whose pair is new. The first arrival at T is the answer.",
        "The mark is `(y, x, phase)`, with `phase = (beat + 1) % 3`. Compare `int(tile)` with `phase`, the beat of arrival.",
    ],
    proof="""
    Which steps are possible depends only on the tile and the beat modulo 3. So the game is a graph whose nodes are pairs (tile, remainder), and each beat follows one edge. The earliest beat at which T is reached is the smallest number of edges from (S, 0) to any pair with tile T.

    The queue visits pairs in nondecreasing order of beats, and each pair is marked at its earliest beat. A later visit to the same pair has the same future but starts later, so it can be ignored. If T is never found, no pair with T is reachable.
    """,
    complexity="O(R·C) time and memory, with a factor 3 for the remainders.",
    failure="Marking a tile as visited without the beat. Sometimes the player must return to a tile to arrive at a better moment.",
    transfer_q="The music now has a period of 5 beats for some tiles and 3 for others. How many situations do you have to tell apart?",
)


def _gen_crane(rng, i):
    cases = []
    for _ in range(rng.randint(2, 4)):
        n = rng.randint(1, 6)
        a = [rng.randint(1, 4) for _ in range(n)]
        every = [(x, y) for x in range(1, n + 1) for y in range(x + 1, n + 1)]
        links = rng.sample(every, min(len(every), rng.randint(0, n)))
        cases.append("\n".join([f"{n} {len(links)}", _row(a), *(_row(p) for p in links)]))
    if i >= 11:
        n = 600
        a = sorted(rng.randint(1, 300) for _ in range(n))
        links = [(j, j + 6) for j in range(1, n - 5)]
        for j in range(3):
            at = [k for k in range(j, n, 6)]
            values = [a[k] for k in at]
            rng.shuffle(values)
            for k, v in zip(at, values):
                a[k] = v
        cases.append("\n".join([f"{n} {len(links)}", _row(a), *(_row(p) for p in links)]))
    return "\n".join([str(len(cases)), *cases]) + "\n"


exercise(
    id="B05-E14", slot="checkpoint", title="The crane with few settings", family="b05-allowed-swaps", skill="dfs-components", level=1500, minutes=25,
    statement="""
    `n` containers stand in a row, and each has a weight. A crane can exchange the containers at two positions, but only for certain pairs of positions. Each permitted exchange can be used as often as you like, in any order.

    Can the crane arrange the containers so that the weights never decrease from left to right? Answer this for several independent yards.
    """,
    input="First line: the number of yards. Each yard: a line `n m`, a line with `n` weights, then `m` lines `x y`: the containers at positions `x` and `y` can be exchanged.",
    output="For each yard, `YES` or `NO` on its own line.",
    constraints="1 ≤ yards ≤ 20, 1 ≤ n ≤ 50,000 and 0 ≤ m ≤ 50,000 per yard, x ≠ y, 1 ≤ weight ≤ 10^9",
    samples=["3\n4 2\n3 2 1 2\n1 2\n2 3\n3 1\n2 1 1\n1 2\n3 0\n1 1 2\n"],
    tests=["1\n1 0\n5\n", "2\n2 0\n2 1\n2 1\n2 1\n1 2\n", "2\n3 1\n3 2 1\n1 3\n3 1\n3 1 2\n1 3\n", "2\n4 2\n4 3 2 1\n1 4\n2 3\n4 2\n4 3 2 1\n1 3\n2 4\n", "1\n5 4\n5 4 3 2 1\n1 2\n2 3\n3 4\n4 5\n", "2\n4 1\n2 1 2 2\n1 2\n4 1\n2 2 1 2\n1 2\n", "2\n5 2\n2 2 1 2 3\n1 3\n4 5\n4 2\n2 2 1 1\n1 3\n2 4\n"],
    gen=_gen_crane, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        at = 1
        for _ in range(data[0]):
            n, m = data[at], data[at + 1]
            weight = data[at + 2:at + 2 + n]
            at += 2 + n
            near = [[] for _ in range(n)]
            for i in range(at, at + 2 * m, 2):
                x, y = data[i] - 1, data[i + 1] - 1
                near[x].append(y)
                near[y].append(x)
            at += 2 * m
            wanted = sorted(weight)
            seen = [False] * n
            possible = True
            for start in range(n):
                if seen[start]:
                    continue
                seen[start] = True
                to_visit, group = [start], []
                while to_visit:
                    u = to_visit.pop()
                    group.append(u)
                    for v in near[u]:
                        if not seen[v]:
                            seen[v] = True
                            to_visit.append(v)
                if sorted(weight[p] for p in group) != sorted(wanted[p] for p in group):
                    possible = False
                    break
            print("YES" if possible else "NO")

    main()
    """,
    oracle="""
    import sys
    it = iter(map(int, sys.stdin.read().split()))
    for _ in range(next(it)):
        n, m = next(it), next(it)
        a = tuple(next(it) for _ in range(n))
        ex = [(next(it) - 1, next(it) - 1) for _ in range(m)]
        if n <= 6:
            seen, todo = {a}, [a]
            for s in todo:
                for x, y in ex:
                    t = list(s)
                    t[x], t[y] = t[y], t[x]
                    if tuple(t) not in seen:
                        seen.add(tuple(t))
                        todo.append(tuple(t))
            print("YES" if tuple(sorted(a)) in seen else "NO")
        else:
            tag = list(range(n))
            moved = True
            while moved:
                moved = False
                for x, y in ex + ex[::-1]:
                    low = min(tag[x], tag[y])
                    if tag[x] != low or tag[y] != low:
                        tag[x] = tag[y] = low
                        moved = True
            final = [0] * n
            for g in set(tag):
                spots = [i for i in range(n) if tag[i] == g]
                for i, v in zip(spots, sorted(a[i] for i in spots)):
                    final[i] = v
            print("YES" if all(p <= q for p, q in zip(final, final[1:])) else "NO")
    """,
    wrong=[("needs a direct exchange between a container and its place", """
    import sys
    it = iter(map(int, sys.stdin.read().split()))
    for _ in range(next(it)):
        n, m = next(it), next(it)
        a = [next(it) for _ in range(n)]
        ex = {frozenset((next(it) - 1, next(it) - 1)) for _ in range(m)}
        b = sorted(a)
        ok = all(a[i] == b[i] or any(b[j] == a[i] and frozenset((i, j)) in ex for j in range(n)) for i in range(n))
        print("YES" if ok else "NO")
    """), ("sends equal weights always to the first suitable place", """
    import sys
    it = iter(map(int, sys.stdin.read().split()))
    for _ in range(next(it)):
        n, m = next(it), next(it)
        a = [next(it) for _ in range(n)]
        g = list(range(n))
        def find(x):
            while g[x] != x:
                g[x] = g[g[x]]
                x = g[x]
            return x
        for _ in range(m):
            x, y = find(next(it) - 1), find(next(it) - 1)
            g[x] = y
        b = sorted(a)
        print("YES" if all(find(i) == find(b.index(a[i])) for i in range(n)) else "NO")
    """), ("applies each exchange once if it helps", """
    import sys
    it = iter(map(int, sys.stdin.read().split()))
    for _ in range(next(it)):
        n, m = next(it), next(it)
        a = [next(it) for _ in range(n)]
        for _ in range(m):
            x, y = sorted((next(it) - 1, next(it) - 1))
            if a[x] > a[y]:
                a[x], a[y] = a[y], a[x]
        print("YES" if a == sorted(a) else "NO")
    """)],
    hints=[
        "Positions 1–2 and 2–3 are permitted. Can the containers at positions 1 and 3 change places?",
        "Weights 3 2 1 with the exchanges 1–2 and 2–3: yes. Weights 2 1 1 with only 1–2: the 2 cannot reach position 3.",
        "Inside a set of positions joined by permitted exchanges, every arrangement can be reached. Nothing ever leaves such a set.",
        "Treat positions as nodes and permitted exchanges as links. You need the connected groups and a sorted copy of the weights.",
        "Sort the weights to get the wanted row. For each group of positions, compare the weights that are there now with the weights that are wanted there, as collections with repetitions.",
        "The test per group is `sorted(weight[p] for p in group) == sorted(wanted[p] for p in group)`.",
    ],
    proof="""
    An exchange keeps both containers inside the same connected group of positions, so each group's collection of weights never changes. If the wanted row needs a different collection in some group, it is impossible.

    If all collections agree, each group can be arranged as wanted. Along a chain of permitted exchanges u, …, v, exchanging forward and then backward swaps the containers at u and v and leaves the others where they were. So any two containers of a group can change places, and with such swaps every arrangement is reachable. The wanted row is the sorted one, because it is the only one that never decreases.
    """,
    complexity="O((n + m) + n log n) time per yard and O(n + m) memory.",
    failure="Requiring a direct permitted exchange for each container. Several exchanges in a row reach further.",
    transfer_q="Each permitted exchange can now be used only once. Why does the argument with groups break down?",
)


def _gen_pass(rng, i):
    if i >= 11:
        n = 1500
        return f"{n} 60 {rng.randint(150, 300)}\n{_row(rng.randint(0, 20) for _ in range(n))}\n"
    n = rng.randint(1, 11)
    return f"{n} {rng.randint(1, 5)} {rng.randint(1, 14)}\n{_row(rng.randint(0, 9) for _ in range(n))}\n"


exercise(
    id="B05-E15", slot="checkpoint", title="Single tickets or a group ticket", family="flat-fee-blocks", skill="dp-linear", level=1460, minutes=22,
    statement="""
    A traveller has planned `n` train rides, which take place in a fixed order. Ride `i` costs `a[i]` with a single ticket. The railway also sells a group ticket for a flat price `f`. It covers up to `L` rides **in a row**, starting with any ride. The traveller may buy as many group tickets as they like.

    What is the smallest total price for all rides?
    """,
    input="First line: `n L f`. Second line: `n` prices.",
    output="The smallest total price.",
    constraints="1 ≤ n ≤ 3000, 1 ≤ L ≤ 100, 0 ≤ f ≤ 10^9, 0 ≤ a[i] ≤ 10^9",
    samples=["7 3 10\n2 5 6 1 1 9 4\n", "2 5 7\n4 4\n"],
    tests=["1 1 5\n3\n", "1 3 5\n8\n", "4 2 0\n1 2 3 4\n", "5 5 100\n1 2 3 4 5\n", "6 3 9\n1 4 4 4 4 1\n", "6 2 7\n5 5 5 5 5 5\n", "5 3 10\n1 1 9 9 9\n", "4 3 5\n0 0 6 0\n"],
    gen=_gen_pass, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, length, flat = data[:3]
    price = data[3:3 + n]
    best = [0] * (n + 1)
    for i in range(1, n + 1):
        single = best[i - 1] + price[i - 1]
        group = min(best[max(0, i - length):i]) + flat
        best[i] = min(single, group)
    print(best[n])
    """,
    oracle="""
    n, length, flat = map(int, input().split())
    a = list(map(int, input().split()))
    big = float("inf")
    left = [0] + [big] * length
    for x in a:
        now = [big] * (length + 1)
        for have in range(length + 1):
            if left[have] == big:
                continue
            if have:
                now[have - 1] = min(now[have - 1], left[have])
            now[0] = min(now[0], left[have] + x)
            now[length - 1] = min(now[length - 1], left[have] + flat)
        left = now
    print(min(left))
    """,
    wrong=[("buys a group ticket whenever the next L rides cost more", """
    n, L, f = map(int, input().split())
    a = list(map(int, input().split()))
    i = total = 0
    while i < n:
        if sum(a[i:i + L]) > f:
            total += f
            i += L
        else:
            total += a[i]
            i += 1
    print(total)
    """), ("a group ticket must cover exactly L rides", """
    n, L, f = map(int, input().split())
    a = list(map(int, input().split()))
    best = [0] * (n + 1)
    for i in range(1, n + 1):
        best[i] = best[i - 1] + a[i - 1]
        if i >= L:
            best[i] = min(best[i], best[i - L] + f)
    print(best[n])
    """), ("cuts the rides into fixed groups of L", """
    n, L, f = map(int, input().split())
    a = list(map(int, input().split()))
    print(sum(min(f, sum(a[i:i + L])) for i in range(0, n, L)))
    """)],
    hints=[
        "Look only at the last ride. In which ways can it be paid?",
        "Prices 1 1 9 9 9, L = 3, f = 10. Buying a group ticket at the start wastes it on cheap rides. The best total is 12.",
        "Let best[i] be the smallest price for the first i rides. The last ride has a single ticket, or it is covered by a group ticket that began at most L − 1 rides earlier.",
        "One list of length n + 1, with best[0] = 0.",
        "For each i: single = best[i − 1] + a[i]. Group = f + the smallest best[j] for j from i − L to i − 1. Take the smaller one.",
        "Keep the lower border inside the list: `min(best[max(0, i - length):i]) + flat`.",
    ],
    proof="""
    In an optimal plan for the first i rides, the last ride is paid in one of two ways. With a single ticket, the first i − 1 rides must be paid optimally. With a group ticket covering rides j + 1 to i, where 1 ≤ i − j ≤ L, the first j rides must be paid optimally. The formula takes the minimum over all these cases, so no plan is missed and each case is a real plan.

    Overlapping group tickets never help, because the later one can start after the earlier one ends. By induction from best[0] = 0, best[n] is right.
    """,
    complexity="O(n·L) time, 300,000 steps at the limits, and O(n) memory.",
    failure="Deciding from left to right with a fixed rule. The best start of a group ticket depends on what comes later and before.",
    transfer_q="There is a second group ticket with another length and price. How does the rule for best[i] change?",
)


def _gen_average(rng, i):
    if i >= 11:
        n = 1300
        return f"{n} {rng.randint(-3, 3)}\n{_row(rng.randint(-12, 12) for _ in range(n))}\n"
    n = rng.randint(1, 10)
    return f"{n} {rng.randint(-2, 3)}\n{_row(rng.randint(-4, 6) for _ in range(n))}\n"


exercise(
    id="B05-E16", slot="checkpoint", title="Exactly on average", family="exact-average-stretches", skill="prefix-frequency", level=1470, minutes=20,
    statement="""
    A weather station writes down one temperature per day, in whole degrees, possibly below zero. A climate report calls a period of one or more days in a row **typical** if its average temperature is exactly `A` degrees. Rounding is not allowed.

    How many periods are typical?
    """,
    input="First line: `n A`. Second line: `n` temperatures.",
    output="The number of typical periods.",
    constraints="1 ≤ n ≤ 200,000, −10^9 ≤ A, temperature ≤ 10^9",
    samples=["5 2\n1 3 2 2 5\n", "3 0\n0 0 0\n"],
    tests=["1 4\n4\n", "1 4\n5\n", "4 -1\n-3 1 -1 -1\n", "4 1\n1 2 1 2\n", "6 3\n0 6 0 6 0 6\n", "3 1000000000\n1000000000 1000000000 999999999\n", "4 -2\n-2 -3 -2 -1\n", "5 1\n-1 0 1 2 3\n"],
    gen=_gen_average, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, average = data[:2]
    seen = {0: 1}
    balance = count = 0
    for t in data[2:2 + n]:
        balance += t - average
        earlier = seen.get(balance, 0)
        count += earlier
        seen[balance] = earlier + 1
    print(count)
    """,
    oracle="""
    n, A = map(int, input().split())
    t = list(map(int, input().split()))
    good = 0
    for i in range(n):
        s = 0
        for j in range(i, n):
            s += t[j]
            good += s == A * (j - i + 1)
    print(good)
    """,
    wrong=[("rounds the average down", """
    n, A = map(int, input().split())
    t = list(map(int, input().split()))
    good = 0
    for i in range(n):
        s = 0
        for j in range(i, n):
            s += t[j]
            good += s // (j - i + 1) == A
    print(good)
    """), ("counts periods whose sum is A", """
    n, A = map(int, input().split())
    seen, p, c = {0: 1}, 0, 0
    for t in map(int, input().split()):
        p += t
        c += seen.get(p - A, 0)
        seen[p] = seen.get(p, 0) + 1
    print(c)
    """), ("misses periods that begin on the first day", """
    n, A = map(int, input().split())
    seen, p, c = {}, 0, 0
    for t in map(int, input().split()):
        p += t - A
        c += seen.get(p, 0)
        seen[p] = seen.get(p, 0) + 1
    print(c)
    """)],
    hints=[
        "“Average exactly A” involves both a sum and a length. Can you rewrite it so that the length disappears?",
        "Temperatures 1 3 with A = 2. Measured from 2, they are −1 and +1, and these add up to 0.",
        "Subtract A from every temperature. A period is typical exactly when its new sum is 0, which means that the running total is the same before and after it.",
        "A dictionary from running total to its frequency, starting with total 0 seen once.",
        "For each day: add t − A to the running total, add the number of earlier equal totals to the answer, then record the total.",
        "The lookup needs no shift here: `count += seen.get(balance, 0)`, followed by the increase of `seen[balance]`.",
    ],
    proof="""
    A period with k days and sum s has average A exactly when s = k·A, that is, when the sum of (t − A) over the period is 0. With B(j) as the sum of these differences over the first j days and B(0) = 0, the period from day i + 1 to day j is typical exactly when B(i) = B(j).

    When day j is processed, the dictionary contains the frequencies of B(0) to B(j − 1). Adding the frequency of B(j) counts every typical period that ends on day j exactly once.
    """,
    complexity="O(n) expected time and O(n) memory. Running totals can reach 4·10^14 in absolute value, so use 64-bit integers.",
    failure="Comparing a rounded average. Integer division makes 7 / 3 look like 2.",
    transfer_q="How many periods have an average of *at least* A? Why is a dictionary of equal totals not enough for this?",
)


def _gen_digits(rng, i):
    if i >= 11:
        a = [rng.randrange(1 << 20) for _ in range(1500)]
        return f"1500 {rng.choice([2, 20])}\n{_row(a)}\n"
    bits = rng.randint(3, 6)
    n = rng.randint(3, 9)
    chance = [rng.choice([0.4, 0.6, 0.9]) for _ in range(bits)]
    a = [sum((rng.random() < p) << j for j, p in enumerate(chance)) for _ in range(n)]
    return f"{n} {rng.randint(1, 3)}\n{_row(a)}\n"


exercise(
    id="B05-E17", slot="checkpoint", title="Turn the same digits around", family="b05-limited-inversion", skill="bit-operations", level=1530, minutes=25,
    statement="""
    A device stores `n` numbers, each with exactly 20 binary digits. A filter can be set to turn around the digits at certain positions: at those positions every 0 becomes 1 and every 1 becomes 0. The filter always treats **all** numbers in the same way, and it can be set to at most `b` positions.

    Choose the positions so that the sum of all numbers after filtering is as small as possible. Print this sum. Choosing no position at all is allowed.
    """,
    input="First line: `n b`. Second line: `n` numbers in decimal notation.",
    output="The smallest possible sum.",
    constraints="1 ≤ n ≤ 100,000, 0 ≤ b ≤ 20, 0 ≤ number < 2^20",
    samples=["3 1\n6 5 4\n", "2 2\n0 3\n"],
    tests=["1 0\n9\n", "1 20\n1048575\n", "3 2\n7 7 7\n", "4 1\n8 7 7 7\n", "5 1\n12 12 12 3 5\n", "3 1\n8 12 4\n", "6 2\n1 2 3 4 5 6\n", "5 1\n8 8 8 7 7\n", "5 1\n12 12 12 4 4\n", "5 1\n9 9 9 1 1\n", "7 2\n21 21 21 21 5 1 1\n"],
    gen=_gen_digits, n=13,
    solution="""
    import sys

    data = list(map(int, sys.stdin.buffer.read().split()))
    n, limit = data[:2]
    numbers = data[2:2 + n]
    gains = []
    for bit in range(20):
        ones = sum(x >> bit & 1 for x in numbers)
        gain = (2 * ones - n) << bit
        if gain > 0:
            gains.append(gain)
    gains.sort(reverse=True)
    print(sum(numbers) - sum(gains[:limit]))
    """,
    oracle="""
    from itertools import combinations
    n, b = map(int, input().split())
    a = list(map(int, input().split()))
    width = max(a).bit_length()
    if b >= width:
        total = 0
        for p in range(width):
            column = [format(x, "020b")[19 - p] for x in a]
            total += min(column.count("0"), column.count("1")) * 2 ** p
        print(total)
    else:
        best = sum(a)
        for size in range(1, b + 1):
            for spots in combinations(range(width), size):
                key = sum(2 ** p for p in spots)
                best = min(best, sum(x ^ key for x in a))
        print(best)
    """,
    wrong=[("prefers positions with the most ones, whatever they are worth", """
    n, b = map(int, input().split())
    a = list(map(int, input().split()))
    c = sorted(((2 * sum(x >> p & 1 for x in a) - n, p) for p in range(20)), reverse=True)
    key = sum(1 << p for g, p in c[:b] if g > 0)
    print(sum(x ^ key for x in a))
    """), ("takes the highest useful positions first", """
    n, b = map(int, input().split())
    a = list(map(int, input().split()))
    good = [p for p in range(19, -1, -1) if 2 * sum(x >> p & 1 for x in a) > n]
    key = sum(1 << p for p in good[:b])
    print(sum(x ^ key for x in a))
    """), ("ignores the limit", """
    n, b = map(int, input().split())
    a = list(map(int, input().split()))
    print(sum(min(c, n - c) << p for p in range(20) for c in [sum(x >> p & 1 for x in a)]))
    """)],
    hints=[
        "Turn around only the last binary digit of all numbers. By how much does the sum change? On what does this depend?",
        "Numbers 6, 5, 4 are 110, 101, 100. The position worth 4 contains three ones. Turning it around saves 3 · 4 = 12.",
        "Positions do not influence each other. If a position worth v has c ones among n numbers, turning it around changes the sum by v·(n − 2c).",
        "A list with 20 savings, one per position. No search over combinations is needed.",
        "For each position compute the saving (2c − n)·v. Keep the positive ones, sort them, and subtract the b largest from the original sum.",
        "Count ones with `sum(x >> bit & 1 for x in numbers)`. The saving is `(2 * ones - n) << bit`.",
    ],
    proof="""
    The sum of all numbers is the sum over positions of (value of the position) · (number of ones there). Turning around position p changes only its own term: c ones become n − c ones, so the sum falls by 2^p·(2c − n). The effect of a set of positions is therefore the sum of the separate effects.

    With at most b positions, the total saving is largest when the b largest positive savings are chosen: replacing any chosen saving by a larger one that was not chosen, or dropping one that is not positive, never makes the result worse.
    """,
    complexity="O(20·n + 20 log 20) time and O(1) memory beyond the input. The sum stays below about 1.1·10^11.",
    failure="Judging a position only by its number of ones, or only by its value. The saving is the product of both.",
    transfer_q="The sum should now be as *large* as possible, with exactly b positions turned around. What changes in the choice?",
)


def _gen_machines(rng, i):
    if i >= 11:
        m, need = 60, 3000
        rows = [f"{rng.randint(1, 50)} {rng.randint(1, 9)} {rng.randint(0, 200)}" for _ in range(m)]
    else:
        m, need = rng.randint(1, 4), rng.randint(1, 25)
        rows = [f"{rng.randint(1, 6)} {rng.randint(1, 4)} {rng.randint(0, 9)}" for _ in range(m)]
    return "\n".join([f"{m} {need}", *rows]) + "\n"


exercise(
    id="B05-E18", slot="checkpoint", title="Machines that need a break", family="b05-resting-machines", skill="search-on-answer", level=1570, minutes=28,
    statement="""
    A workshop must produce `N` parts. It has `m` machines, and all start at minute 0. Machine `i` needs `a` minutes for one part. After every `x` finished parts it must cool down for `y` minutes before it starts the next part. The machines work independently of each other and at the same time.

    After how many minutes are at least `N` parts finished for the first time? A part counts at the moment it is finished.
    """,
    input="First line: `m N`. Then `m` lines `a x y`.",
    output="The smallest number of minutes.",
    constraints="1 ≤ m ≤ 1000, 1 ≤ N ≤ 10^12, 1 ≤ a, x ≤ 10^6, 0 ≤ y ≤ 10^6",
    samples=["2 7\n2 3 5\n4 10 1\n", "1 4\n3 2 10\n"],
    tests=["1 1\n5 1 9\n", "1 2\n5 1 9\n", "1 3\n5 3 100\n", "1 4\n5 3 100\n", "3 9\n1 1 0\n1 1 0\n1 1 0\n", "2 5\n1 1 100\n7 5 0\n", "1 1000000000000\n1000000 1 1000000\n", "1 1000000000000\n1 1000000 0\n"],
    gen=_gen_machines, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    m, need = data[:2]
    machines = [tuple(data[2 + 3 * i:5 + 3 * i]) for i in range(m)]

    def finished(t):
        parts = 0
        for a, x, y in machines:
            rounds, rest = divmod(t, a * x + y)
            parts += rounds * x + min(x, rest // a)
        return parts

    def alone(a, x, y):
        breaks = (need - 1) // x
        return need * a + breaks * y

    lo, hi = 0, min(alone(*mach) for mach in machines)
    while lo < hi:
        mid = (lo + hi) // 2
        if finished(mid) >= need:
            hi = mid
        else:
            lo = mid + 1
    print(lo)
    """,
    oracle="""
    import heapq
    m, need = map(int, input().split())
    info = [tuple(map(int, input().split())) for _ in range(m)]
    if m == 1:
        a, x, y = info[0]
        whole, extra = divmod(need, x)
        if extra:
            print(whole * (a * x + y) + extra * a)
        else:
            print(whole * a * x + (whole - 1) * y)
    else:
        events = [(a, i, 1) for i, (a, x, y) in enumerate(info)]
        heapq.heapify(events)
        for _ in range(need):
            t, i, made = heapq.heappop(events)
            a, x, y = info[i]
            heapq.heappush(events, (t + a + (y if made % x == 0 else 0), i, made + 1))
        print(t)
    """,
    wrong=[("ignores the breaks", """
    m, need = map(int, input().split())
    ms = [tuple(map(int, input().split())) for _ in range(m)]
    lo, hi = 0, 10**19
    while lo < hi:
        t = (lo + hi) // 2
        if sum(t // a for a, x, y in ms) >= need:
            hi = t
        else:
            lo = t + 1
    print(lo)
    """), ("lets machines produce during the break", """
    m, need = map(int, input().split())
    ms = [tuple(map(int, input().split())) for _ in range(m)]
    lo, hi = 0, 10**19
    while lo < hi:
        t = (lo + hi) // 2
        if sum(t // (a * x + y) * x + t % (a * x + y) // a for a, x, y in ms) >= need:
            hi = t
        else:
            lo = t + 1
    print(lo)
    """), ("counts only complete rounds", """
    m, need = map(int, input().split())
    ms = [tuple(map(int, input().split())) for _ in range(m)]
    lo, hi = 0, 10**19
    while lo < hi:
        t = (lo + hi) // 2
        if sum(t // (a * x + y) * x for a, x, y in ms) >= need:
            hi = t
        else:
            lo = t + 1
    print(lo)
    """)],
    hints=[
        "Forget the question for a moment. If someone tells you the time t, how many parts are finished?",
        "One machine with a = 3, x = 2, y = 10. Parts are finished at minutes 3, 6, 19, 22, … How many are there at minute 18?",
        "The number of finished parts never falls as time passes. So “at least N parts at time t” switches once from no to yes.",
        "No simulation per part. For each machine, split t into complete rounds of a·x + y minutes and a rest.",
        "Parts at time t = rounds · x + min(x, rest // a). Add this over all machines. Halve between 0 and the time that one machine alone would need.",
        "`rounds, rest = divmod(t, a * x + y)`. The `min` is needed because the end of a round is a break without production.",
    ],
    proof="""
    A machine repeats rounds of a·x + y minutes: x parts, then a break. After t minutes it has completed ⌊t / (a·x + y)⌋ rounds. In the current round it has finished ⌊rest / a⌋ parts, but never more than x. So `finished` is exact.

    Finished parts never disappear, so `finished(t)` never decreases and the check “at least N” switches once. The time a single machine needs for all N parts is long enough, so it is a safe upper border. Halving therefore ends at the first minute with at least N parts. That minute is a whole number, because all parts are finished at whole minutes.
    """,
    complexity="O(m log T) time, where T is at most about 2·10^18, so about 61 checks of 1000 machines. O(m) memory. In C++ and Rust the sum of parts can exceed 64 bits: stop adding once N is reached, or use 128 bits.",
    failure="Forgetting `min(x, …)`. During the break the formula then counts parts that nobody makes.",
    transfer_q="Machine i now starts only at minute s. Which line changes, and is the check still monotone?",
)


def _gen_queues(rng, i):
    letters = "AB" if i % 3 == 0 else "ABC"
    if i >= 11:
        n, m = 90, 80
    else:
        n, m = rng.randint(3, 6), rng.randint(4, 6)
    return "".join(rng.choice(letters) for _ in range(n)) + "\n" + "".join(rng.choice(letters) for _ in range(m)) + "\n"


exercise(
    id="B05-E19", slot="transfer", title="Two queues, one counter", family="b05-merge-queues-setups", skill="dp-grid", level=1590, minutes=30,
    statement="""
    Two queues of customers wait in front of one counter. The clerk always calls the first person of one of the two queues, until both are empty. Nobody can overtake inside a queue.

    Each customer has a request of a certain type, written as a capital letter. When a customer has a different type than the customer directly before them, the clerk has to change the tools. The first customer needs no change. In which order should the clerk call the customers to change tools as rarely as possible? Print the smallest number of changes.
    """,
    input="Two lines. Each contains one queue as a word of capital letters, first person first.",
    output="The smallest number of tool changes.",
    constraints="1 ≤ length of each queue ≤ 800",
    samples=["ABBA\nBAB\n", "AAC\nCCA\n"],
    tests=["A\nA\n", "A\nB\n", "ABAB\nABAB\n", "ABC\nCBA\n", "AAAA\nB\n", "ABCABC\nBCA\n", "ABABAB\nBBBBBA\n", "CAB\nABCAB\n", "ZQ\nQZQ\n", "BAABC\nCBBC\n", "CCCAC\nABBBCC\n", "ABC\nCBAC\n"],
    gen=_gen_queues, n=12,
    solution="""
    def main():
        a = input().strip()
        b = input().strip()
        n, m = len(a), len(b)
        big = n + m + 5
        from_a = [big] * (m + 1)
        from_b = [big] * (m + 1)
        for i in range(n + 1):
            new_a = [big] * (m + 1)
            new_b = [big] * (m + 1)
            for j in range(m + 1):
                if i:
                    if i == 1 and j == 0:
                        best = 0
                    else:
                        best = big
                        if i > 1:
                            best = from_a[j] + (a[i - 1] != a[i - 2])
                        if j:
                            best = min(best, from_b[j] + (a[i - 1] != b[j - 1]))
                    new_a[j] = best
                if j:
                    if j == 1 and i == 0:
                        best = 0
                    else:
                        best = big
                        if j > 1:
                            best = new_b[j - 1] + (b[j - 1] != b[j - 2])
                        if i:
                            best = min(best, new_a[j - 1] + (b[j - 1] != a[i - 1]))
                    new_b[j] = best
            from_a, from_b = new_a, new_b
        print(min(from_a[m], from_b[m]))

    main()
    """,
    oracle="""
    from collections import deque
    from itertools import combinations
    a, b = input().strip(), input().strip()
    n, m = len(a), len(b)
    if n + m <= 12:
        best = n + m
        for spots in combinations(range(n + m), n):
            taken = set(spots)
            x, y = iter(a), iter(b)
            row = [next(x) if p in taken else next(y) for p in range(n + m)]
            best = min(best, sum(p != q for p, q in zip(row, row[1:])))
        print(best)
    else:
        dist = {(0, 0, ""): 0}
        q = deque([(0, 0, "")])
        done = set()
        while q:
            s = q.popleft()
            if s in done:
                continue
            done.add(s)
            i, j, last = s
            if i == n and j == m:
                print(dist[s])
                break
            for t, ch in (((i + 1, j), a[i:i + 1]), ((i, j + 1), b[j:j + 1])):
                if ch:
                    cost = int(last not in ("", ch))
                    key = (*t, ch)
                    if dist[s] + cost < dist.get(key, n + m + 9):
                        dist[key] = dist[s] + cost
                        (q.append if cost else q.appendleft)(key)
    """,
    wrong=[("keeps the current type as long as possible", """
    a, b = input().strip(), input().strip()
    best = None
    for first in (0, 1):
        i = j = changes = 0
        last = (b if first else a)[0]
        while i < len(a) or j < len(b):
            if i < len(a) and a[i] == last:
                i += 1
            elif j < len(b) and b[j] == last:
                j += 1
            else:
                changes += 1
                if i < len(a):
                    last = a[i]
                else:
                    last = b[j]
        best = changes if best is None else min(best, changes)
    print(best)
    """), ("serves one queue completely and then the other", """
    a, b = input().strip(), input().strip()
    def inner(s):
        return sum(x != y for x, y in zip(s, s[1:]))
    print(min(inner(a + b), inner(b + a)))
    """), ("remembers only how many people were served, not who was last", """
    a, b = input().strip(), input().strip()
    n, m = len(a), len(b)
    best = {(0, 0): (0, "")}
    for i in range(n + 1):
        for j in range(m + 1):
            if i + j == 0:
                continue
            opts = []
            if i:
                c, l = best[i - 1, j]
                opts.append((c + (l not in ("", a[i - 1])), a[i - 1]))
            if j:
                c, l = best[i, j - 1]
                opts.append((c + (l not in ("", b[j - 1])), b[j - 1]))
            best[i, j] = min(opts)
    print(best[n, m][0])
    """)],
    hints=[
        "In the middle of the day, what do you need to know to continue in the best way? You do not need the whole order so far.",
        "Queues `AAC` and `CCA`. Calling A A C C C A needs 2 changes. What did the clerk know after the third customer?",
        "The situation is: i people called from the first queue, j from the second, and which queue the last person came from.",
        "Two tables over (i, j): best number of changes if the last person came from queue one, and if they came from queue two.",
        "To end with person i of queue one, the person before was i − 1 of queue one or j of queue two. Add 1 if the types differ. The other table works the same way.",
        "`best = min(from_a[j] + (a[i-1] != a[i-2]), from_b[j] + (a[i-1] != b[j-1]))`, where both tables belong to i − 1. Treat the very first customer separately with 0.",
    ],
    proof="""
    After i calls from the first queue and j from the second, future costs depend only on i, j and the type of the last customer. That type is a[i] or b[j], according to the queue. So two values per pair (i, j) describe everything.

    If the last call was person i of queue one, the call before was person i − 1 of queue one or person j of queue two, and the calls up to that point must be optimal for that situation. Otherwise replacing them would improve the total. Both cases are considered, and the same holds for queue two. Going through i and j in increasing order makes all needed values ready, and the smaller value at (n, m) is the answer.
    """,
    complexity="O(n·m) time, about 1.3 million updates at the limits, and O(m) memory.",
    failure="Storing one best value per (i, j) without the last queue. The cheaper beginning may end with the wrong type.",
    transfer_q="A change from type p to type q now costs w[p][q] minutes. Which parts of the solution stay the same?",
)


def _gen_cards(rng, i):
    n = 3 + i % 4 if i < 10 else 7
    p = list(range(1, n + 1))
    if i % 4 == 3:
        rng.shuffle(p)
    else:
        for _ in range(rng.randint(1, 9)):
            j = rng.randint(0, n - 3)
            p[j:j + 3] = [p[j + 1], p[j + 2], p[j]]
    return f"{n}\n{_row(p)}\n"


exercise(
    id="B05-E20", slot="transfer", title="Three cards at a time", family="b05-rotate-three", skill="bfs-fewest-edges", level=1550, minutes=28,
    statement="""
    Cards with the numbers 1 to `n` lie in a row. The only permitted move is this: choose three cards that lie next to each other, take the leftmost of the three, and put it to the right of the other two. So `x y z` becomes `y z x`. All other cards stay where they are.

    What is the smallest number of moves that brings the cards into the order 1, 2, …, `n`?
    """,
    input="First line: `n`. Second line: the current order of the cards.",
    output="The smallest number of moves, or `-1` if the order can never be reached.",
    constraints="3 ≤ n ≤ 8",
    samples=["3\n3 1 2\n", "4\n2 1 3 4\n"],
    tests=["3\n1 2 3\n", "3\n2 3 1\n", "3\n3 2 1\n", "4\n4 3 2 1\n", "5\n5 1 2 3 4\n", "5\n2 3 4 5 1\n", "6\n6 5 4 3 2 1\n", "7\n7 6 5 4 3 2 1\n"],
    gen=_gen_cards, n=12,
    solution="""
    from collections import deque

    n = int(input())
    start = tuple(map(int, input().split()))
    goal = tuple(range(1, n + 1))
    moves = {start: 0}
    queue = deque([start])
    while queue and goal not in moves:
        row = queue.popleft()
        for i in range(n - 2):
            x, y, z = row[i:i + 3]
            new = row[:i] + (y, z, x) + row[i + 3:]
            if new not in moves:
                moves[new] = moves[row] + 1
                queue.append(new)
    print(moves.get(goal, -1))
    """,
    oracle="""
    n = int(input())
    want = "".join(input().split())
    turned = sum(want[i] > want[j] for i in range(n) for j in range(i + 1, n))
    if turned % 2:
        print(-1)
    else:
        level, known, steps = {"12345678"[:n]}, set(), 0
        while want not in level:
            known |= level
            level = {s[:i] + s[i + 2] + s[i:i + 2] + s[i + 3:] for s in level for i in range(n - 2)} - known
            steps += 1
        print(steps)
    """,
    wrong=[("assumes that each move repairs two inversions", """
    n = int(input())
    a = list(map(int, input().split()))
    v = sum(a[i] > a[j] for i in range(n) for j in range(i + 1, n))
    print(-1 if v % 2 else v // 2)
    """), ("moves the smallest missing card to the front each time", """
    n = int(input())
    a = list(map(int, input().split()))
    steps = 0
    for want in range(1, n + 1):
        while a.index(want) > want - 1:
            j = a.index(want)
            if j - 2 >= want - 1:
                a[j - 2:j + 1] = [a[j - 1], a[j], a[j - 2]]
            elif want - 1 + 2 < n:
                k = want - 1
                a[k:k + 3] = [a[k + 1], a[k + 2], a[k]]
            else:
                steps = -1
                break
            steps += 1
        if steps < 0:
            break
    print(steps)
    """), ("also allows moving the rightmost card to the left", """
    from collections import deque
    n = int(input())
    s = tuple(map(int, input().split()))
    g = tuple(range(1, n + 1))
    d = {s: 0}
    q = deque([s])
    while q and g not in d:
        r = q.popleft()
        for i in range(n - 2):
            x, y, z = r[i:i + 3]
            for t in ((y, z, x), (z, x, y)):
                w = r[:i] + t + r[i + 3:]
                if w not in d:
                    d[w] = d[r] + 1
                    q.append(w)
    print(d.get(g, -1))
    """)],
    hints=[
        "How many different orders of 8 cards exist? Is that a number a computer can handle?",
        "`2 3 1` needs two moves, although `3 1 2` needs only one. The same three cards can be more or less convenient.",
        "Think of each complete order as a place on a map, and of each move as a road of length 1.",
        "A queue of orders and a dictionary from order to number of moves. Tuples can be dictionary keys, lists cannot.",
        "Start at the given order. Generate all orders that are one move away, ring by ring, until the wanted order appears or nothing new is found.",
        "A new order is `row[:i] + (y, z, x) + row[i + 3:]`. If the queue runs empty without the goal, print −1.",
    ],
    proof="""
    Each order is a node, and each permitted move is an edge from one order to the next. The smallest number of moves is the smallest number of edges from the given order to 1, 2, …, n. The search visits orders in rings of equal distance, so the first number stored for an order is minimal.

    There are only n! orders, at most 40,320, and each is stored once, so the search ends. If the wanted order has not appeared by then, no sequence of moves leads to it. This happens for half of all orders: a move changes the number of inversions by 2 or 0, so its parity never changes.
    """,
    complexity="At most n!/2 reachable orders with n − 2 moves each: about 120,000 steps of length n for n = 8. Memory for 20,160 orders.",
    failure="Looking for a clever rule such as counting inversions. A move can repair two inversions, but such a move is not always available.",
    transfer_q="You get 10,000 starting orders for the same n = 8. How do you answer all of them with a single search?",
)


def _gen_ring(rng, i):
    if i >= 11:
        n = 1100
        return f"{n} {rng.randint(-5, 5)}\n{_row(rng.randint(-9, 9) for _ in range(n))}\n"
    n = rng.randint(2, 9)
    return f"{n} {rng.randint(-3, 5)}\n{_row(rng.randint(-3, 4) for _ in range(n))}\n"


exercise(
    id="B05-E21", slot="transfer", title="Pieces of a round necklace", family="b05-ring-exact-arcs", skill="prefix-frequency", level=1590, minutes=30,
    statement="""
    A necklace is a closed ring of `n` beads, numbered 1 to `n` in order. Bead `n` is next to bead 1. Each bead has a value, which can be negative.

    A **piece** consists of 1 to `n − 1` beads that lie next to each other on the ring, so at least one bead always stays outside. Pieces with different sets of beads are different. How many pieces have a total value of exactly `T`?
    """,
    input="First line: `n T`. Second line: the values of the beads.",
    output="The number of pieces with total `T`.",
    constraints="2 ≤ n ≤ 200,000, −10^9 ≤ value ≤ 10^9, −10^14 ≤ T ≤ 10^14",
    samples=["4 3\n1 2 -1 2\n", "3 0\n0 0 0\n"],
    tests=["2 5\n5 5\n", "2 3\n1 2\n", "3 6\n1 2 3\n", "4 2\n1 1 1 1\n", "5 -4\n-1 -3 7 -2 -2\n", "5 1\n-1 2 0 -1 1\n", "6 0\n1 -1 1 -1 1 -1\n", "3 5\n4 9 1\n"],
    gen=_gen_ring, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.read().split()))
        n, target = data[:2]
        beads = data[2:2 + n]
        prefix = [0]
        for x in beads + beads:
            prefix.append(prefix[-1] + x)
        ends = {}
        for e in range(n + 1, 2 * n):
            ends[prefix[e]] = ends.get(prefix[e], 0) + 1
        count = 0
        for start in range(n - 1, -1, -1):
            joins, leaves = prefix[start + 1], prefix[start + n]
            ends[joins] = ends.get(joins, 0) + 1
            ends[leaves] -= 1
            count += ends.get(prefix[start] + target, 0)
        print(count)

    main()
    """,
    oracle="""
    n, t = map(int, input().split())
    b = list(map(int, input().split()))
    hits = 0
    for i in range(n):
        s = 0
        for step in range(n - 1):
            s += b[(i + step) % n]
            hits += s == t
    print(hits)
    """,
    wrong=[("cuts the necklace open and forgets pieces across the cut", """
    n, t = map(int, input().split())
    b = list(map(int, input().split()))
    seen, p, c = {0: 1}, 0, 0
    for x in b:
        p += x
        c += seen.get(p - t, 0)
        seen[p] = seen.get(p, 0) + 1
    if sum(b) == t:
        c -= 1
    print(c)
    """), ("doubles the row and counts everything in it", """
    n, t = map(int, input().split())
    b = list(map(int, input().split()))
    seen, p, c = {0: 1}, 0, 0
    for x in b + b:
        p += x
        c += seen.get(p - t, 0)
        seen[p] = seen.get(p, 0) + 1
    print(c)
    """), ("counts the full ring once per starting bead", """
    n, t = map(int, input().split())
    b = list(map(int, input().split()))
    c = 0
    for i in range(n):
        s = 0
        for k in range(n):
            s += b[(i + k) % n]
            c += s == t
    print(c)
    """)],
    hints=[
        "Cut the ring open between bead n and bead 1. Which pieces do you still see in the row, and which ones are cut in two?",
        "Values 1 2 −1 2 with T = 3. The piece 1 2 lies in the row. The piece of bead 4 and bead 1 crosses the cut. Look for more.",
        "A piece that crosses the cut leaves out a block inside the row. Its total is (sum of all beads) − (total of that block).",
        "A dictionary of running totals, as for a straight row. Either use it twice, or once on the doubled row with entries that expire.",
        "Doubled row: a piece starts at s in 0 … n − 1 and ends 1 to n − 1 beads later. Keep the frequencies of exactly those n − 1 end totals while s moves.",
        "When s goes down by one, the total `prefix[s + 1]` joins the possible ends and `prefix[s + n]` leaves. Count the ends equal to `prefix[s] + T`.",
    ],
    proof="""
    Write the beads twice in a row. Each piece has a unique first bead s in the first copy and a length from 1 to n − 1, because different pairs give different sets of beads. Its total is P(e) − P(s), where e is s plus the length. So for each s we need the number of e from s + 1 to s + n − 1 with P(e) = P(s) + T.

    The dictionary holds the frequencies of P(e) for exactly this range: when s decreases by one, one end joins and one leaves. Each piece is counted once, at its start. The full ring is never counted, since its length n is outside the range.
    """,
    complexity="O(n) expected time and O(n) memory. The answer can reach n(n − 1), about 4·10^10.",
    failure="Doubling the row without a limit on the length. Pieces longer than the ring and repeated pieces are then counted.",
    transfer_q="Pieces may now have at most L beads. Which part of the solution changes, and which part of the complement idea stops working?",
)


def _gen_corners(rng, i):
    while True:
        if i < 9:
            r, c = rng.randint(2, 4), rng.randint(2, 5)
        else:
            r, c = 6, rng.randint(4, 6)
        cells = [(y, x) for y in range(r) for x in range(c)]
        g = [["."] * c for _ in range(r)]
        blocked = rng.randint(0, 3 if i < 9 else 4)
        if i % 4:
            blocked += (r * c - blocked) % 3
        if blocked >= r * c:
            continue
        for y, x in rng.sample(cells, blocked):
            g[y][x] = "#"
        return "\n".join([f"{r} {c}", *("".join(row) for row in g)]) + "\n"


exercise(
    id="B05-E22", slot="reserve", title="Corner tiles", family="b05-corner-tiles", skill="backtracking", level=1560, minutes=28,
    statement="""
    A small terrace is a grid. Cells marked `#` are taken by plant pots, and the cells marked `.` must be covered with tiles. There is only one kind of tile. It covers three cells and has the shape of a corner: a 2 × 2 square without one of its four cells. Tiles can be turned freely.

    Every free cell must be covered by exactly one tile, and no tile may stick out over the edge or lie on a pot. In how many different ways can the terrace be covered? All tiles look the same.
    """,
    input="First line: `R C`. Then `R` lines with `C` characters. At least one cell is free.",
    output="The number of ways.",
    constraints="1 ≤ R, C ≤ 6",
    samples=["2 3\n...\n...\n", "3 3\n...\n...\n...\n"],
    tests=["1 3\n...\n", "2 2\n..\n.#\n", "2 2\n#.\n..\n", "2 2\n.#\n..\n", "2 2\n..\n#.\n", "2 2\n..\n..\n", "3 4\n....\n....\n....\n", "4 4\n....\n....\n....\n...#\n", "3 3\n.#.\n...\n.#.\n", "6 6\n......\n......\n......\n......\n......\n......\n"],
    gen=_gen_corners, n=12,
    solution="""
    import sys

    data = sys.stdin.read().split()
    rows, cols = int(data[0]), int(data[1])
    free = [[ch == "." for ch in line] for line in data[2:2 + rows]]
    SHAPES = (
        ((0, 0), (0, 1), (1, 0)),
        ((0, 0), (0, 1), (1, 1)),
        ((0, 0), (1, 0), (1, 1)),
        ((0, 0), (1, 0), (1, -1)),
    )

    def cover(cell):
        while cell < rows * cols and not free[cell // cols][cell % cols]:
            cell += 1
        if cell == rows * cols:
            return 1
        r, c = divmod(cell, cols)
        ways = 0
        for shape in SHAPES:
            spots = [(r + y, c + x) for y, x in shape]
            if all(y < rows and 0 <= x < cols and free[y][x] for y, x in spots):
                for y, x in spots:
                    free[y][x] = False
                ways += cover(cell + 1)
                for y, x in spots:
                    free[y][x] = True
        return ways

    total = sum(map(sum, free))
    print(cover(0) if total % 3 == 0 else 0)
    """,
    oracle="""
    r, c = map(int, input().split())
    g = [input().strip() for _ in range(r)]
    open_cells = frozenset((i, j) for i in range(r) for j in range(c) if g[i][j] == ".")
    pieces = []
    for i in range(r - 1):
        for j in range(c - 1):
            square = {(i, j), (i, j + 1), (i + 1, j), (i + 1, j + 1)}
            pieces += [frozenset(square - {gone}) for gone in square if square - {gone} <= open_cells]
    by_cell = {p: [t for t in pieces if p in t] for p in open_cells}
    memo = {frozenset(): 1}
    def ways(left):
        if left not in memo:
            p = min(left, key=lambda q: (q[1], q[0]))
            memo[left] = sum(ways(left - t) for t in by_cell[p] if t <= left)
        return memo[left]
    print(ways(open_cells))
    """,
    wrong=[("knows only three of the four corner shapes", """
    r, c = map(int, input().split())
    f = [[ch == "." for ch in input().strip()] for _ in range(r)]
    S = (((0, 0), (0, 1), (1, 0)), ((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 0), (1, 1)))
    def go(k):
        while k < r * c and not f[k // c][k % c]:
            k += 1
        if k == r * c:
            return 1
        i, j = divmod(k, c)
        w = 0
        for s in S:
            p = [(i + a, j + b) for a, b in s]
            if all(a < r and 0 <= b < c and f[a][b] for a, b in p):
                for a, b in p:
                    f[a][b] = False
                w += go(k + 1)
                for a, b in p:
                    f[a][b] = True
        return w
    print(go(0))
    """), ("allows free cells to stay uncovered", """
    r, c = map(int, input().split())
    f = [[ch == "." for ch in input().strip()] for _ in range(r)]
    S = (((0, 0), (0, 1), (1, 0)), ((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 0), (1, -1)))
    need = sum(map(sum, f)) // 3
    def go(k, t):
        if k == r * c:
            return int(t == need)
        i, j = divmod(k, c)
        w = go(k + 1, t)
        if f[i][j]:
            for s in S:
                p = [(i + a, j + b) for a, b in s]
                if all(a < r and 0 <= b < c and f[a][b] for a, b in p):
                    for a, b in p:
                        f[a][b] = False
                    w += go(k + 1, t + 1)
                    for a, b in p:
                        f[a][b] = True
        return w
    print(go(0, 0))
    """), ("does not pick the tile up again", """
    r, c = map(int, input().split())
    f = [[ch == "." for ch in input().strip()] for _ in range(r)]
    S = (((0, 0), (0, 1), (1, 0)), ((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 0), (1, -1)))
    def go(k):
        while k < r * c and not f[k // c][k % c]:
            k += 1
        if k == r * c:
            return 1
        i, j = divmod(k, c)
        w = 0
        for s in S:
            p = [(i + a, j + b) for a, b in s]
            if all(a < r and 0 <= b < c and f[a][b] for a, b in p):
                for a, b in p:
                    f[a][b] = False
                w += go(k + 1)
        return w
    print(go(0))
    """)],
    hints=[
        "Look at the first free cell in reading order. Must some tile cover it? In how many positions can such a tile lie?",
        "A 2 × 3 terrace has two coverings. Draw both. Which cell do the first tiles have in common?",
        "If all cells before a certain cell are covered, the tile on that cell can only extend to the right and downwards. That leaves four shapes.",
        "A grid of flags for free cells, changed and restored during the search. No list of finished coverings is needed.",
        "Find the first free cell. For each of the four shapes that fits: mark its cells, count the ways for the rest, unmark them. If no free cell is left, there is 1 way.",
        "The fourth shape is the one people forget: `(0, 0), (1, 0), (1, -1)`. It extends to the lower left.",
    ],
    proof="""
    In every covering, exactly one tile lies on the first free cell. Because all earlier cells are taken, this tile contains no cell above it or to its left in the same row. Four of the possible corner positions remain, and they are the four listed shapes. Different shapes lead to different coverings, and each covering uses one of them, so the numbers add up.

    Before each attempt the grid is the same, because the cells are released after the recursive call. With no free cell left there is exactly one way to do nothing. Every tile covers three cells, so a number of free cells that is not divisible by 3 gives 0.
    """,
    complexity="Exponential in the number of cells, at most 4^(cells / 3) attempts in theory. For 6 × 6 the real search is small, because most positions fail at once.",
    failure="Forgetting the shape that extends to the lower left. The result is right for some small terraces and too small for others.",
    transfer_q="For a terrace of 4 × 200 cells this search is hopeless. Which information about a half-covered terrace would be enough to continue?",
)


def _gen_relief(rng, i):
    r, c = (rng.randint(1, 6), rng.randint(1, 7)) if i < 11 else (40, 45)
    if i % 3 and i < 11:
        r, c = r + 2, c + 2
    top = 3 if i % 2 else 2
    g = [[rng.randint(1, top) for _ in range(c)] for _ in range(r)]
    if i % 3:
        for y in range(r):
            for x in range(c):
                if y in (0, r - 1) or x in (0, c - 1):
                    g[y][x] = top + (rng.random() < 0.95)
    return "\n".join([f"{r} {c}", *(_row(x) for x in g)]) + "\n"


exercise(
    id="B05-E23", slot="reserve", title="Where the rain stays", family="b05-plateau-basins", skill="dfs-components", level=1500, minutes=25,
    statement="""
    A map gives the height of every cell of a region. Cells that share a side and have the same height belong to one plain. A plain can be a single cell.

    After heavy rain, water stays on a plain only if it cannot flow away. It flows away if some cell next to the plain, sharing a side with one of its cells, is **lower**. It also flows away if a cell of the plain lies on the edge of the map. Count the plains on which water stays, and the number of cells they have in total.
    """,
    input="First line: `R C`. Then `R` lines with `C` heights each.",
    output="Two integers: the number of plains on which water stays, and their total number of cells.",
    constraints="1 ≤ R, C ≤ 300, 0 ≤ height ≤ 10^9",
    samples=["4 5\n5 5 5 5 5\n5 2 2 5 5\n5 5 2 3 5\n5 5 5 5 5\n", "3 3\n1 1 1\n1 1 1\n1 1 1\n"],
    tests=["1 1\n4\n", "3 3\n2 2 2\n2 1 2\n2 2 2\n", "3 3\n1 2 2\n2 1 2\n2 2 2\n", "3 5\n3 3 3 3 3\n3 1 1 1 1\n3 3 3 3 3\n", "4 6\n4 4 4 4 4 4\n4 2 2 2 1 4\n4 2 4 2 2 4\n4 4 4 4 4 4\n", "5 5\n9 9 9 9 9\n9 1 9 1 9\n9 9 1 9 9\n9 1 9 1 9\n9 9 9 9 9\n", "3 6\n5 5 5 5 5 5\n5 3 3 3 2 5\n5 5 5 5 5 5\n",
           "3 6\n3 3 3 3 3 3\n3 1 2 2 2 3\n3 3 3 3 3 3\n", "5 5\n3 3 3 3 3\n3 1 2 2 3\n3 2 2 2 3\n3 2 1 1 3\n3 3 3 3 3\n"],
    gen=_gen_relief, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        rows, cols = data[:2]
        height = [data[2 + r * cols:2 + (r + 1) * cols] for r in range(rows)]
        seen = [[False] * cols for _ in range(rows)]
        plains = cells = 0
        for r in range(rows):
            for c in range(cols):
                if seen[r][c]:
                    continue
                level = height[r][c]
                seen[r][c] = True
                to_visit = [(r, c)]
                size, holds = 0, True
                while to_visit:
                    y, x = to_visit.pop()
                    size += 1
                    for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if not (0 <= v < rows and 0 <= u < cols):
                            holds = False
                        elif height[v][u] < level:
                            holds = False
                        elif height[v][u] == level and not seen[v][u]:
                            seen[v][u] = True
                            to_visit.append((v, u))
                if holds:
                    plains += 1
                    cells += size
        print(plains, cells)

    main()
    """,
    oracle="""
    r, c = map(int, input().split())
    h = {}
    for i in range(r):
        for j, v in enumerate(input().split()):
            h[i, j] = int(v)
    boss = {p: p for p in h}
    def find(p):
        while boss[p] != p:
            boss[p] = boss[boss[p]]
            p = boss[p]
        return p
    dry = set()
    for (i, j), v in h.items():
        for q in ((i, j + 1), (i + 1, j)):
            if h.get(q) == v:
                boss[find((i, j))] = find(q)
    for (i, j), v in h.items():
        if any(h.get(q, -1) < v for q in ((i, j + 1), (i + 1, j), (i, j - 1), (i - 1, j))):
            dry.add(find((i, j)))
    wet = [find(p) for p in h if find(p) not in dry]
    print(len(set(wet)), len(wet))
    """,
    wrong=[("stops exploring as soon as the water escapes", """
    r, c = map(int, input().split())
    h = [list(map(int, input().split())) for _ in range(r)]
    seen = [[False] * c for _ in range(r)]
    n = cells = 0
    for a in range(r):
        for b in range(c):
            if seen[a][b]:
                continue
            seen[a][b] = True
            todo, size, ok = [(a, b)], 0, True
            while todo and ok:
                y, x = todo.pop()
                size += 1
                for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if not (0 <= v < r and 0 <= u < c) or h[v][u] < h[a][b]:
                        ok = False
                        break
                    if h[v][u] == h[a][b] and not seen[v][u]:
                        seen[v][u] = True
                        todo.append((v, u))
            if ok:
                n += 1
                cells += size
    print(n, cells)
    """), ("judges every cell on its own", """
    r, c = map(int, input().split())
    h = [list(map(int, input().split())) for _ in range(r)]
    n = 0
    for y in range(1, r - 1):
        for x in range(1, c - 1):
            n += h[y][x] <= min(h[y + 1][x], h[y - 1][x], h[y][x + 1], h[y][x - 1])
    print(n, n)
    """), ("treats the edge of the map as a wall", """
    r, c = map(int, input().split())
    h = [list(map(int, input().split())) for _ in range(r)]
    seen = [[False] * c for _ in range(r)]
    n = cells = 0
    for a in range(r):
        for b in range(c):
            if seen[a][b]:
                continue
            seen[a][b] = True
            todo, size, ok = [(a, b)], 0, True
            while todo:
                y, x = todo.pop()
                size += 1
                for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= v < r and 0 <= u < c:
                        if h[v][u] < h[a][b]:
                            ok = False
                        elif h[v][u] == h[a][b] and not seen[v][u]:
                            seen[v][u] = True
                            todo.append((v, u))
            if ok:
                n += 1
                cells += size
    print(n, cells)
    """)],
    hints=[
        "Can you judge a single cell without looking at the rest of its plain?",
        "Heights 3 3 3 2 in a row, surrounded by 5s. The first 3 has no lower neighbour, but its plain has one at the other end.",
        "A plain is a connected group of cells with equal height. One lower neighbour or one cell on the edge anywhere in the group decides for all of it.",
        "Marks for visited cells, a list used as a stack, a size counter and one flag per plain.",
        "Start at each unmarked cell. Walk over the whole plain, even after the flag has become false. At the end, count the plain if the flag is still true.",
        "Inside the walk only equal heights are followed. Lower heights and positions outside the map set `holds = False` and do not end the loop.",
    ],
    proof="""
    Two cells belong to the same plain exactly when a chain of side neighbours with equal height joins them, so a walk over equal heights from an unmarked cell collects exactly one plain. During the walk all neighbours of all its cells are examined. The flag stays true exactly when none of them is lower and none lies outside the map, which is the given condition.

    The walk always finishes the plain, so all its cells are marked and it is counted at most once. Every cell is tried as a start, so no plain is missed.
    """,
    complexity="O(R·C) time and memory. Each cell is visited once and has four neighbours.",
    failure="Leaving the walk early when the water escapes. The remaining cells of the plain are then treated as a new plain, which can look watertight.",
    transfer_q="Water on a plain now rises until it can flow away over the lowest neighbour. Why is looking at single plains no longer enough?",
)


def _gen_turns(rng, i):
    r, c = (rng.randint(2, 5), rng.randint(3, 5)) if i < 11 else (28, 30)
    g = [[rng.randint(-9, 9) for _ in range(c)] for _ in range(r)]
    return "\n".join([f"{r} {c} {rng.randint(0, 3) if i < 11 else 6}", *(_row(x) for x in g)]) + "\n"


exercise(
    id="B05-E24", slot="reserve", title="A truck that hates corners", family="b05-few-turns-path", skill="dp-grid", level=1590, minutes=30,
    statement="""
    A long truck drives through a city whose blocks form a grid. It starts in the top left cell and must reach the bottom right cell. It drives only to the right or downwards. Every cell has a value: income if it is positive, a toll if it is negative. The values of all visited cells are added, including the first and the last one.

    Turning is hard. A **turn** is a change of direction between two consecutive moves. The first move is not a turn. At most `t` turns are allowed. What is the largest possible total?
    """,
    input="First line: `R C t`. Then `R` lines with `C` integers each.",
    output="The largest total, or `IMPOSSIBLE` if no permitted route exists.",
    constraints="1 ≤ R, C ≤ 60, 0 ≤ t ≤ 10, −10^6 ≤ value ≤ 10^6",
    samples=["3 3 1\n1 9 1\n1 9 1\n1 9 1\n", "3 3 2\n1 9 1\n1 9 1\n1 9 1\n"],
    tests=["1 1 0\n-5\n", "1 4 0\n1 -2 3 4\n", "3 1 0\n1\n2\n3\n", "2 2 0\n1 1\n1 1\n", "2 2 1\n1 5\n7 1\n", "3 4 2\n0 0 0 0\n5 5 5 5\n0 0 0 0\n", "4 4 3\n1 1 -9 -9\n-9 1 1 -9\n-9 -9 1 1\n-9 -9 -9 1\n", "4 4 5\n1 1 -9 -9\n-9 1 1 -9\n-9 -9 1 1\n-9 -9 -9 1\n",
           "3 3 2\n3 3 7\n5 9 3\n6 8 8\n", "4 3 2\n0 5 7\n9 8 4\n1 4 2\n0 9 5\n", "4 4 3\n0 2 3 0\n9 7 1 0\n1 8 6 5\n7 0 4 2\n"],
    gen=_gen_turns, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.read().split()))
        rows, cols, limit = data[:3]
        low = float("-inf")
        nothing = [low] * (limit + 1)
        above = [(nothing, nothing)] * cols
        for r in range(rows):
            current = []
            left = (nothing, nothing)
            for c in range(cols):
                value = data[3 + r * cols + c]
                if r == 0 and c == 0:
                    first = [value] + [low] * limit
                    here = (first, first)
                else:
                    right, down = nothing[:], nothing[:]
                    for k in range(limit + 1):
                        right[k] = max(left[0][k], left[1][k - 1] if k else low) + value
                        down[k] = max(above[c][1][k], above[c][0][k - 1] if k else low) + value
                    here = (right, down)
                current.append(here)
                left = here
            above = current
        best = max(max(above[-1][0]), max(above[-1][1]))
        print("IMPOSSIBLE" if best == low else best)

    main()
    """,
    oracle="""
    import sys
    from itertools import combinations
    data = list(map(int, sys.stdin.read().split()))
    R, C, t = data[:3]
    g = [data[3 + r * C:3 + (r + 1) * C] for r in range(R)]
    if R + C <= 10:
        best = None
        for downs in combinations(range(R + C - 2), R - 1):
            way = [k in downs for k in range(R + C - 2)]
            if sum(p != q for p, q in zip(way, way[1:])) > t:
                continue
            r = c = 0
            s = g[0][0]
            for d in way:
                r, c = (r + 1, c) if d else (r, c + 1)
                s += g[r][c]
            best = s if best is None else max(best, s)
        print("IMPOSSIBLE" if best is None else best)
    else:
        flat = {(0, 0, d): g[0][0] for d in "RD"}
        best = []
        for _ in range(t + 1):
            nxt = {}
            for (r, c, d), s in flat.items():
                while True:
                    r, c = (r, c + 1) if d == "R" else (r + 1, c)
                    if r == R or c == C:
                        break
                    s += g[r][c]
                    key = (r, c, "D" if d == "R" else "R")
                    if s > nxt.get(key, float("-inf")):
                        nxt[key] = s
            best += [s for (r, c, d), s in nxt.items() if (r, c) == (R - 1, C - 1)]
            flat = nxt
        print(max(best) if best else "IMPOSSIBLE")
    """,
    wrong=[("keeps only the best total per cell and direction", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    R, C, t = data[:3]
    g = [data[3 + r * C:3 + (r + 1) * C] for r in range(R)]
    L = float("-inf")
    b = {}
    for r in range(R):
        for c in range(C):
            if r == c == 0:
                b[r, c] = ((g[0][0], 0), (g[0][0], 0))
                continue
            bad = ((L, 0), (L, 0))
            a, d = b.get((r, c - 1), bad), b.get((r - 1, c), bad)
            def pick(same, other):
                o = [(same[0], -same[1])]
                if other[1] < t:
                    o.append((other[0], -other[1] - 1))
                v, k = max(o)
                return (v + g[r][c], -k)
            b[r, c] = (pick(a[0], a[1]), pick(d[1], d[0]))
    v = max(b[R - 1, C - 1])[0]
    print("IMPOSSIBLE" if v == L else v)
    """), ("counts the first move as a turn", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    R, C, t = data[:3]
    g = [data[3 + r * C:3 + (r + 1) * C] for r in range(R)]
    L = float("-inf")
    best = {(0, 0, "", 0): g[0][0]}
    for r in range(R):
        for c in range(C):
            for d in ("", "R", "D"):
                for k in range(t + 1):
                    s = best.get((r, c, d, k), L)
                    if s == L:
                        continue
                    for y, x, e in ((r, c + 1, "R"), (r + 1, c, "D")):
                        q = k + (e != d)
                        if y < R and x < C and q <= t:
                            best[y, x, e, q] = max(best.get((y, x, e, q), L), s + g[y][x])
    v = [s for (r, c, d, k), s in best.items() if (r, c) == (R - 1, C - 1)]
    print(max(v) if v else "IMPOSSIBLE")
    """), ("ignores the limit on turns", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    R, C, t = data[:3]
    L = float("-inf")
    b = {}
    for r in range(R):
        for c in range(C):
            v = data[3 + r * C + c]
            b[r, c] = v + (0 if r == c == 0 else max(b.get((r - 1, c), L), b.get((r, c - 1), L)))
    print(b[R - 1, C - 1])
    """)],
    hints=[
        "Two trucks stand on the same cell. When can one of them still do something that the other cannot?",
        "A 3 × 3 city with 9s in the middle column and t = 1. The middle column needs two turns: one to enter it and one to leave it.",
        "The future depends on the cell, on the direction of the last move and on the number of turns used so far.",
        "For each cell, two lists of length t + 1: best totals after arriving from the left, and after arriving from above, by number of turns.",
        "Arriving with a move to the right and k turns: the move before was also to the right with k turns, or it was downwards with k − 1 turns. Downwards is the mirror image.",
        "At the start, put the value into both lists at k = 0. Then the first move never counts as a turn. Unreachable entries are −∞.",
    ],
    proof="""
    Which continuations are permitted, and what they add, depends only on the cell, the last direction and the number of turns used. So among all routes that agree in these three, only the best total matters. A route that arrives by a move to the right with k turns had its previous move to the right with k turns, or downwards with k − 1 turns. The formula takes the better of both, and the case of arriving from above is symmetric.

    The start may count as having either direction, so the first move is free. In reading order both source cells are finished. The best entry of the last cell over all k ≤ t is the answer, and if every entry is −∞, no permitted route exists.
    """,
    complexity="O(R·C·t) time, about 80,000 entries at the limits, and O(C·t) memory.",
    failure="Keeping only the best total per cell. A slightly worse route with a turn to spare can win later.",
    transfer_q="Each turn now costs p instead of being limited. Which part of the state can you drop?",
)

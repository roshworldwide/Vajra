from authoring import exercise


def gen_e13(rng, i):
    n = rng.randint(1, 8)
    m = rng.randint(0, 2 * n) if n > 1 else 0
    rows = [f"{a} {b}\n" for a, b in (rng.sample(range(1, n + 1), 2) for _ in range(m))]
    return f"{n} {m}\n{' '.join(str(rng.randint(1, 9)) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B07-E13", slot="checkpoint", title="Starting a phone chain", family="b07-seed-the-message", skill="scc-bridges", level=1880, minutes=38,
    statement="""
    A club has `n` members. When member `a` hears news, `a` calls certain other members, and each of them then calls the people on their own list, and so on. A line `a b` means that `a` calls `b`. This does not mean that `b` calls `a`.

    The office wants everybody to hear the news. Telling member `v` directly costs `c_v` cents. Whom should the office tell so that the total cost is as small as possible? Print this cost.
    """,
    input="First line `n` and `m`. Second line `c_1 … c_n`. Then `m` lines `a b`.",
    output="The least total cost.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ m ≤ 2·10^5, 1 ≤ c_v ≤ 10^9, a ≠ b. Lines may repeat.",
    samples=["6 6\n5 2 9 4 1 7\n1 2\n2 3\n3 1\n3 4\n6 4\n4 5\n"],
    tests=["1 0\n5\n", "3 0\n1 2 3\n", "2 2\n8 3\n1 2\n2 1\n", "3 2\n9 1 1\n1 2\n1 3\n", "4 4\n5 6 1 2\n1 2\n2 1\n3 4\n4 3\n", "5 5\n4 4 4 1 1\n1 2\n2 3\n3 1\n1 4\n4 5\n", "3 3\n1000000000 1000000000 1000000000\n1 2\n1 2\n3 2\n"],
    gen=gen_e13, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        cost = [0] + data[2:2 + n]
        out = [[] for _ in range(n + 1)]
        back = [[] for _ in range(n + 1)]
        for j in range(2 + n, 2 + n + 2 * m, 2):
            out[data[j]].append(data[j + 1])
            back[data[j + 1]].append(data[j])
        seen = [False] * (n + 1)
        finished = []
        for root in range(1, n + 1):
            stack = [root]
            while stack:
                v = stack.pop()
                if v < 0:
                    finished.append(-v)
                elif not seen[v]:
                    seen[v] = True
                    stack.append(-v)
                    for w in out[v]:
                        if not seen[w]:
                            stack.append(w)
        group = [0] * (n + 1)
        total = 0
        for root in reversed(finished):
            if group[root]:
                continue
            group[root] = root
            stack = [root]
            cheapest = cost[root]
            called_from_outside = False
            while stack:
                v = stack.pop()
                if cost[v] < cheapest:
                    cheapest = cost[v]
                for w in back[v]:
                    if group[w] == 0:
                        group[w] = root
                        stack.append(w)
                    elif group[w] != root:
                        called_from_outside = True
            if not called_from_outside:
                total += cheapest
        print(total)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    cost = data[2:2 + n]
    hears = [1 << v for v in range(n)]
    calls = [(data[j] - 1, data[j + 1] - 1) for j in range(2 + n, 2 + n + 2 * m, 2)]
    for _ in range(n):
        for a, b in calls:
            hears[a] |= hears[b]
    best = sum(cost)
    for told in range(1, 1 << n):
        reached = price = 0
        for v in range(n):
            if told >> v & 1:
                reached |= hears[v]
                price += cost[v]
        if reached == (1 << n) - 1:
            best = min(best, price)
    print(best)
    """,
    wrong=[("tells only the members whom nobody calls", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    called = set(data[3 + n::2])
    print(sum(data[1 + v] for v in range(1, n + 1) if v not in called))
    """), ("tells the cheapest member of each connected part", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    part = list(range(n + 1))
    for j in range(2 + n, 2 + n + 2 * m, 2):
        a, b = part[data[j]], part[data[j + 1]]
        part = [b if p == a else p for p in part]
    best = {}
    for v in range(1, n + 1):
        best[part[v]] = min(best.get(part[v], 10 ** 18), data[1 + v])
    print(sum(best.values()))
    """)],
    hints=[
        "Suppose nobody ever calls member v. What must the office do? Now suppose v is called, but only by people who first need to hear the news from v.",
        "In the sample, members 1, 2 and 3 call each other in a circle. Telling any one of them informs all three. The cheapest is member 2, for 2 cents.",
        "Members who can all reach each other behave like one person. Between such groups, calls never lead round in a circle.",
        "Find the groups first. Then ask for each group whether some call comes in from another group.",
        "Compute the groups of mutually reachable members. For each group store its lowest cost and whether a call from another group arrives. Add up the lowest costs of the groups without incoming calls.",
        "While collecting a group by walking against the calls, a caller that already belongs to another group is an incoming call from outside.",
    ],
    proof="If one member of a group of mutually reachable members hears the news, all of them do. A group that no other group calls can only be informed by telling one of its members directly, so at least its lowest cost must be paid. These payments concern different groups, so their sum is a lower bound. It is also enough: go backwards along calls from any other group to a calling group, again and again. The groups contain no circle among each other, so this ends at a group without incoming calls, whose news travels forward to the group where we started.",
    complexity="O(n + m) time and memory. The cost reaches 2·10^14.",
    failure="Counting only members without callers. In a closed circle everybody has a caller, but nobody outside starts the chain.",
    transfer_q="The office may add new calls instead of telling people directly. How many calls must be added at least so that telling member 1 is enough?",
)


def gen_e14(rng, i):
    n = rng.randint(1, 9) if i < 11 else 120
    q = rng.randint(3, 10) if i < 11 else 120
    up = [6, 9, 4][i % 3]
    row = [rng.randint(-4, up) for _ in range(n)]
    ops = [f"{rng.randint(1, n)} {rng.randint(-5, up)}\n" for _ in range(q)]
    return f"{n} {q}\n{' '.join(map(str, row))}\n" + "".join(ops)


exercise(
    id="B07-E14", slot="checkpoint", title="The first day in the red", family="b07-first-overdraft", skill="segment-tree", level=1900, minutes=38,
    statement="""
    A bakery plans its account for the next `n` days. The account starts at 0 euros. On day `i` it changes by `d_i` euros, which can be negative. The balance of a day is the balance after its change.

    The plan is corrected `q` times. Each correction sets the change of one day to a new value and stays in force. After each correction, print the first day whose balance is below 0, or `0` if no day is below 0.
    """,
    input="First line `n` and `q`. Second line `d_1 … d_n`. Then `q` lines `i x`: the change of day `i` becomes `x`.",
    output="One line per correction.",
    constraints="1 ≤ n, q ≤ 2·10^5, −10^9 ≤ d_i, x ≤ 10^9",
    samples=["5 4\n3 -2 4 -6 1\n4 -5\n1 1\n2 9\n5 -100\n"],
    tests=["1 3\n0\n1 -1\n1 0\n1 5\n", "3 2\n0 0 0\n2 0\n3 -1\n", "4 3\n5 -5 5 -5\n4 -6\n1 4\n2 -4\n", "2 2\n1000000000 -1000000000\n1 999999999\n1 1000000000\n", "6 3\n1 1 1 1 1 -9\n6 -5\n3 -3\n3 1\n"],
    gen=gen_e14, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        size = 1
        while size < n:
            size *= 2
        total = [0] * (2 * size)
        lowest = [0] * (2 * size)
        for i in range(n):
            total[size + i] = lowest[size + i] = data[2 + i]
        for v in range(size - 1, 0, -1):
            a, b = 2 * v, 2 * v + 1
            total[v] = total[a] + total[b]
            lowest[v] = min(lowest[a], total[a] + lowest[b])
        out = []
        p = 2 + n
        for _ in range(q):
            v = size + data[p] - 1
            total[v] = lowest[v] = data[p + 1]
            p += 2
            v //= 2
            while v:
                a, b = 2 * v, 2 * v + 1
                total[v] = total[a] + total[b]
                lowest[v] = min(lowest[a], total[a] + lowest[b])
                v //= 2
            if lowest[1] >= 0:
                out.append(0)
                continue
            v, before = 1, 0
            while v < size:
                v *= 2
                if before + lowest[v] >= 0:
                    before += total[v]
                    v += 1
            out.append(v - size + 1)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    d = list(map(int, input().split()))
    for _ in range(q):
        i, x = map(int, input().split())
        d[i - 1] = x
        balance, answer = 0, 0
        for day, change in enumerate(d, 1):
            balance += change
            if balance < 0:
                answer = day
                break
        print(answer)
    """,
    wrong=[("prints the first day with a negative change", """
    n, q = map(int, input().split())
    d = list(map(int, input().split()))
    for _ in range(q):
        i, x = map(int, input().split())
        d[i - 1] = x
        print(next((k for k, c in enumerate(d, 1) if c < 0), 0))
    """), ("prints the day with the lowest balance", """
    n, q = map(int, input().split())
    d = list(map(int, input().split()))
    for _ in range(q):
        i, x = map(int, input().split())
        d[i - 1] = x
        b, best, day = 0, 0, 0
        for k, c in enumerate(d, 1):
            b += c
            if b < best:
                best, day = b, k
        print(day)
    """), ("treats a balance of exactly 0 as red", """
    n, q = map(int, input().split())
    d = list(map(int, input().split()))
    for _ in range(q):
        i, x = map(int, input().split())
        d[i - 1] = x
        b = answer = 0
        for k, c in enumerate(d, 1):
            b += c
            if b <= 0:
                answer = k
                break
        print(answer)
    """)],
    hints=[
        "How many balances change when the change of day 1 is corrected? So can you store the balances themselves?",
        "Split the days into two halves. If the first half goes below 0 somewhere, the answer is there. If not, what do you need to carry into the second half?",
        "For a block of days store two numbers: its total change, and the lowest balance inside the block if it starts from 0.",
        "These two numbers can be combined from two neighbouring blocks. Keep them in a tree over the days. A correction then touches one block per level.",
        "combine: total = tA + tB, lowest = min(lA, tA + lB). To find the day, start at the root with before = 0. If before + lowest of the left block is below 0, go left. Otherwise add its total to before and go right.",
        "Use a number of leaves that is a power of two, with changes of 0 after day n. If `lowest[1] >= 0`, print 0 without searching.",
    ],
    proof="For a block that starts with balance s, the lowest balance inside is s + lowest, and the balance after it is s + total. The combine rule follows by looking at the left and the right half. A correction repairs all blocks that contain the day. The search keeps this claim: before is the balance before the current block, no earlier day is below 0, and the block contains a day below 0. If the left half has such a day, the first one is there. If not, the search moves right with the updated balance. At a single day the claim says that this day is the first one below 0. The days added after n have change 0. The first of them could be below 0 only if day n is too, so they are never the answer.",
    complexity="O(n + q log n) time and O(n) memory. Balances reach 2·10^14.",
    failure="Storing the balances and updating all later days after each correction. That costs O(n) per correction, up to 4·10^10 steps in total.",
    transfer_q="The question is now: what is the smallest starting amount that keeps every day at 0 or above? Which stored number answers it directly?",
)


def gen_e15(rng, i):
    h, v = rng.randint(1, 8), rng.randint(1, 8)
    top = [5, 8, 12][i % 3]
    scale = 1 if i % 4 else 10 ** 8 // 2
    rows = []
    for _ in range(h):
        a, b = sorted(rng.sample(range(-top, top + 1), 2))
        rows.append(f"{rng.randint(-top, top) * scale} {a * scale} {b * scale}\n")
    for _ in range(v):
        a, b = sorted(rng.sample(range(-top, top + 1), 2))
        rows.append(f"{rng.randint(-top, top) * scale} {a * scale} {b * scale}\n")
    return f"{h} {v}\n" + "".join(rows)


exercise(
    id="B07-E15", slot="checkpoint", title="Pipes and cables", family="b07-pipe-crossings", skill="compression-sweep", level=1870, minutes=38,
    statement="""
    A plan of a basement floor shows `h` water pipes and `c` cables. Every pipe runs exactly west to east, every cable exactly south to north. Wherever a pipe and a cable share a point, a protective sleeve is needed. This includes the case where one of them just touches the end of the other.

    Each pair of a pipe and a cable that share a point needs one sleeve. How many sleeves are needed?
    """,
    input="First line `h` and `c`. Then `h` lines `y x1 x2`: a pipe at height `y` from `x1` to `x2`. Then `c` lines `x y1 y2`: a cable at position `x` from `y1` to `y2`.",
    output="The number of sleeves.",
    constraints="1 ≤ h, c ≤ 10^5, all coordinates between −10^9 and 10^9, x1 < x2, y1 < y2",
    samples=["2 2\n1 0 5\n4 2 9\n3 0 4\n9 4 6\n"],
    tests=["1 1\n0 0 1\n0 0 1\n", "1 1\n0 0 1\n2 -1 1\n", "1 1\n5 -5 5\n0 -5 4\n", "1 2\n0 -10 10\n-10 0 1\n10 -1 0\n", "3 1\n1 0 2\n1 0 2\n1 1 3\n1 1 9\n", "2 2\n1000000000 -1000000000 1000000000\n-1000000000 -1000000000 1000000000\n-1000000000 -1000000000 1000000000\n1000000000 -1000000000 1000000000\n"],
    gen=gen_e15, n=14,
    solution="""
    import sys
    from bisect import bisect_left, bisect_right

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        h, c = data[0], data[1]
        pipes = data[2:2 + 3 * h]
        cables = data[2 + 3 * h:]
        heights = sorted(set(pipes[0::3]))
        k = len(heights)
        tree = [0] * (k + 1)
        events = []
        for j in range(0, 3 * h, 3):
            level = bisect_left(heights, pipes[j]) + 1
            events.append((pipes[j + 1], 0, level, 1))
            events.append((pipes[j + 2], 2, level, -1))
        for j in range(0, 3 * c, 3):
            below = bisect_left(heights, cables[j + 1])
            upto = bisect_right(heights, cables[j + 2])
            events.append((cables[j], 1, below, upto))
        events.sort()
        sleeves = 0
        for x, kind, a, b in events:
            if kind == 1:
                while b > 0:
                    sleeves += tree[b]
                    b -= b & -b
                while a > 0:
                    sleeves -= tree[a]
                    a -= a & -a
            else:
                while a <= k:
                    tree[a] += b
                    a += a & -a
        print(sleeves)

    main()
    """,
    oracle="""
    h, c = map(int, input().split())
    pipes = [tuple(map(int, input().split())) for _ in range(h)]
    cables = [tuple(map(int, input().split())) for _ in range(c)]
    print(sum(x1 <= x <= x2 and y1 <= y <= y2 for y, x1, x2 in pipes for x, y1, y2 in cables))
    """,
    wrong=[("does not count touching ends", """
    h, c = map(int, input().split())
    pipes = [tuple(map(int, input().split())) for _ in range(h)]
    cables = [tuple(map(int, input().split())) for _ in range(c)]
    print(sum(x1 < x < x2 and y1 < y < y2 for y, x1, x2 in pipes for x, y1, y2 in cables))
    """), ("removes a pipe before it handles a cable at the same place", """
    h, c = map(int, input().split())
    pipes = [tuple(map(int, input().split())) for _ in range(h)]
    cables = [tuple(map(int, input().split())) for _ in range(c)]
    print(sum(x1 <= x < x2 and y1 <= y <= y2 for y, x1, x2 in pipes for x, y1, y2 in cables))
    """), ("keeps only one pipe per height", """
    h, c = map(int, input().split())
    pipes = [tuple(map(int, input().split())) for _ in range(h)]
    cables = [tuple(map(int, input().split())) for _ in range(c)]
    print(sum(len({y for y, x1, x2 in pipes if x1 <= x <= x2 and y1 <= y <= y2}) for x, y1, y2 in cables))
    """)],
    hints=[
        "Imagine a vertical line that moves from west to east over the plan. Which pipes can a cable at position x meet?",
        "When the line is at x, exactly the pipes with x1 ≤ x ≤ x2 are cut by it. For the cable you only need those whose height lies between y1 and y2.",
        "Pipes appear at x1 and disappear after x2. In between, their heights do not change. The cable asks one question about the present heights.",
        "You need \"how many present heights lie between y1 and y2\", with heights coming and going. Only the order of the heights matters, so number them.",
        "Make three kinds of events: pipe begins, cable, pipe ends. Sort them by x. At the same x use exactly this order. Count with point updates and prefix sums over the numbered heights.",
        "Give the kinds the numbers 0, 1 and 2, so that sorting pairs (x, kind) already produces the right order at equal x.",
    ],
    proof="When the cable at x is handled, all pipes with x1 ≤ x have been added, because beginnings come first at equal x. Exactly those with x2 < x have been removed, because ends at x come after the cable. So the structure holds the pipes that contain position x. Among them, the ones with a height from y1 to y2, ends included, share a point with the cable, and no others do. Numbering the heights keeps their order, and the two searches find the first number not below y1 and the last one not above y2. Every pair is counted once, at its cable.",
    complexity="O((h + c) log (h + c)) time and O(h + c) memory. The count reaches 10^10, so use 64-bit integers.",
    failure="Sorting the events only by x. At equal x a pipe may then be removed before the touching cable is counted.",
    transfer_q="How would you find, for each cable, the *lowest* pipe that it touches? Which question do you ask the structure then?",
)


def gen_e16(rng, i):
    n = rng.randint(1, 8)
    ring = "".join(rng.choice("ab") for _ in range(n))
    if i % 4 == 1:
        part = "".join(rng.choice("ab") for _ in range(rng.randint(1, 3)))
        ring = part * rng.randint(1, 3)
    n = len(ring)
    m = rng.randint(1, 3 * n) if i % 2 else rng.randint(1, max(1, n // 2))
    start = rng.randrange(n)
    text = "".join(ring[(start + j) % n] for j in range(m))
    if rng.random() < 0.15:
        text = text[:-1] + ("a" if text[-1] == "b" else "b")
    return f"{ring}\n{text}\n"


exercise(
    id="B07-E16", slot="checkpoint", title="Reading around the ring", family="b07-ring-reading", skill="string-borders", level=1840, minutes=30,
    statement="""
    Letters are engraved around the outside of a ring. You can start reading at any letter and always read clockwise. After the last letter the text continues with the first one, and you may go around as often as you like.

    A museum note says which text `t` can be read on the ring. At how many of the ring's letters can you start so that the next letters, as many as `t` has, spell exactly `t`?
    """,
    input="First line: the letters of the ring, clockwise from a mark. Second line: the text `t`. Both use lowercase letters.",
    output="The number of starting letters.",
    constraints="1 ≤ length of the ring ≤ 2·10^5, 1 ≤ length of `t` ≤ 2·10^5",
    samples=["abcab\nabab\n", "ab\nababa\n"],
    tests=["a\na\n", "a\naaaa\n", "ab\nab\n", "aaaa\naa\n", "abc\nca\n", "abc\ncb\n", "abab\nba\n", "abab\nbababab\n", "xyz\nxyzxyzxyzx\n"],
    gen=gen_e16, n=14,
    solution="""
    import sys

    def main():
        ring, t = sys.stdin.read().split()
        n, m = len(ring), len(t)
        border = [0] * m
        k = 0
        for i in range(1, m):
            while k and t[i] != t[k]:
                k = border[k - 1]
            if t[i] == t[k]:
                k += 1
            border[i] = k
        found = k = pos = 0
        for _ in range(n + m - 1):
            letter = ring[pos]
            pos += 1
            if pos == n:
                pos = 0
            while k and letter != t[k]:
                k = border[k - 1]
            if letter == t[k]:
                k += 1
            if k == m:
                found += 1
                k = border[k - 1]
        print(found)

    main()
    """,
    oracle="""
    ring = input()
    t = input()
    n = len(ring)
    print(sum(all(ring[(s + j) % n] == letter for j, letter in enumerate(t)) for s in range(n)))
    """,
    wrong=[("searches in two rounds of the ring, whatever the length of the text", """
    ring, t = input(), input()
    line = ring + ring
    print(sum(line.startswith(t, s) for s in range(len(ring))))
    """), ("counts the first start again after a full round", """
    ring, t = input(), input()
    n, m = len(ring), len(t)
    line = ring * (m // n + 2)
    line = line[:n + m]
    print(sum(line.startswith(t, s) for s in range(n + 1)))
    """), ("misses finds that overlap the one before", """
    ring, t = input(), input()
    n, m = len(ring), len(t)
    line = (ring * (m // n + 2))[:n + m - 1]
    print(line.count(t))
    """)],
    hints=[
        "Unroll the ring into a line. How long must the line be so that every start has enough letters, and no start appears twice?",
        "For a ring of 2 letters and a text of 5 letters you need starts 1 and 2, and the last start reads 5 letters. That is 6 letters.",
        "With n starts and m letters each, exactly n + m − 1 letters of the unrolled line are needed. Starts in this line and starts on the ring then correspond one to one.",
        "You need all places where t occurs in a line, including places that overlap. The table of longest borders of t gives this without going back in the line.",
        "Build the table for t. Read n + m − 1 letters, jumping back to the first letter of the ring at its end. Count each time all m letters fit, and continue with the longest border.",
        "You do not have to build the line. Keep a position on the ring and set it to 0 when it reaches n.",
    ],
    proof="The unrolled line L with L[i] = ring[i mod n] and length n + m − 1 contains exactly n places of length m, at starts 0 to n − 1. The place at start s spells what you read when you start at letter s of the ring. So the number of occurrences of t in L is the answer. The search keeps k as the length of the longest beginning of t that ends at the current letter. After a mismatch or a full match it continues with the next shorter border, so no occurrence is missed, not even an overlapping one.",
    complexity="O(n + m) time and O(m) memory besides the input.",
    failure="Searching in the ring written twice. That is too short when t is longer than the ring plus one letter, and it counts one start too many when the search includes position n.",
    transfer_q="The ring may also be read anticlockwise. When is a start counted in both directions, and how do you avoid a second full solution?",
)


def gen_e17(rng, i):
    n = rng.randint(1, 10) if i < 11 else 150
    top = [2, 4, 6][i % 3] if i < 11 else 40
    q = rng.randint(3, 10) if i < 11 else 120
    rows = []
    for _ in range(q):
        l = rng.randint(1, n)
        rows.append(f"{l} {rng.randint(l, n)}\n")
    return f"{n} {q}\n{' '.join(str(rng.randint(1, top)) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B07-E17", slot="checkpoint", title="Not that song again", family="b07-closest-repeat", skill="offline-queries", level=1910, minutes=38,
    statement="""
    A radio station has the full list of `n` songs played last year, in order. A listener complains about a part of the list, from song `l` to song `r`: the same song came again much too soon.

    For each of `q` complaints, find two equal songs inside the part whose positions are as close together as possible, and print the difference of their positions. Print `-1` if no song appears twice in the part. All complaints are known before you start.
    """,
    input="First line `n` and `q`. Second line: the song numbers. Then `q` lines `l r`.",
    output="One line per complaint, in input order.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ song number ≤ 10^9, 1 ≤ l ≤ r ≤ n",
    samples=["7 4\n3 8 3 5 8 8 3\n1 5\n1 7\n2 4\n4 7\n"],
    tests=["1 1\n9\n1 1\n", "2 2\n4 4\n1 2\n2 2\n", "6 3\n1 2 3 1 2 3\n1 6\n2 5\n2 4\n", "5 3\n7 7 1 1 1\n2 3\n1 3\n3 5\n", "8 4\n1 2 2 1 5 6 7 5\n1 8\n3 8\n4 8\n1 4\n", "4 2\n1000000000 1 2 1000000000\n1 4\n2 4\n"],
    gen=gen_e17, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        song = data[2:2 + n]
        asks = data[2 + n:]
        ending = [[] for _ in range(n + 1)]
        for j in range(q):
            ending[asks[2 * j + 1]].append(j)
        far = n + 1
        best = [far] * (n + 1)          # minimum over positions >= i, stored in blocks
        last = {}
        answer = [-1] * q
        for r in range(1, n + 1):
            x = song[r - 1]
            i = last.get(x, 0)
            gap = r - i
            while i > 0:
                if gap < best[i]:
                    best[i] = gap
                i -= i & -i
            last[x] = r
            for j in ending[r]:
                i = asks[2 * j]
                low = far
                while i <= n:
                    if best[i] < low:
                        low = best[i]
                    i += i & -i
                if low < far:
                    answer[j] = low
        print("\\n".join(map(str, answer)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    a = input().split()
    for _ in range(q):
        l, r = map(int, input().split())
        part = a[l - 1:r]
        print(next((d for d in range(1, len(part)) if any(x == y for x, y in zip(part, part[d:]))), -1))
    """,
    wrong=[("uses pairs that begin before the part", """
    n, q = map(int, input().split())
    a = input().split()
    for _ in range(q):
        l, r = map(int, input().split())
        best, last = n + 1, {}
        for i, x in enumerate(a[:r], 1):
            if x in last and i >= l:
                best = min(best, i - last[x])
            last[x] = i
        print(best if best <= n else -1)
    """), ("compares only the first and the last play of a song", """
    n, q = map(int, input().split())
    a = input().split()
    for _ in range(q):
        l, r = map(int, input().split())
        first, last = {}, {}
        for i in range(l, r + 1):
            first.setdefault(a[i - 1], i)
            last[a[i - 1]] = i
        gaps = [last[x] - first[x] for x in first if last[x] > first[x]]
        print(min(gaps) if gaps else -1)
    """)],
    hints=[
        "If a song is played at positions 3, 8 and 10, which of the three pairs can never be the answer?",
        "In the list 3 8 3 5 8 8 3 the useful pairs are (1, 3), (2, 5), (5, 6) and (3, 7). Each play is paired only with the play of the same song just before it.",
        "There are fewer than n useful pairs. A pair (p, r′) counts for the part l to r exactly if p ≥ l and r′ ≤ r.",
        "Handle the complaints by increasing r and add pairs as soon as their right end is reached. Then only one condition, p ≥ l, is left.",
        "For r from 1 to n: if the song was played before at p, store the gap r − p at position p, keeping the minimum. Then, for each complaint that ends at r, take the minimum over positions ≥ l.",
        "Stored values only get smaller, so a Fenwick tree with minimum works. Turn its direction round: updates walk down from p, questions walk up from l.",
    ],
    proof="If two equal songs in the part are not neighbours among the plays of this song, a play between them gives a smaller gap inside the same part. So only pairs of consecutive plays matter. When r has been handled, exactly the pairs with right end ≤ r are stored, at their left ends. A complaint (l, r) allows exactly the stored pairs with left end ≥ l, and the smallest gap among them is asked for. The tree takes minima over all positions from l to n: the walk down from p visits exactly those blocks that contain p in the mirrored structure, and values never have to be raised again.",
    complexity="O((n + q) log n) time and O(n + q) memory.",
    failure="Finding the closest repeat for every right end and forgetting the left end. The earlier play may lie before the part.",
    transfer_q="For each part, how many songs in it are played at least twice? You can use the same pairs. What do you store when a song is played for the third time?",
)


def gen_e18(rng, i):
    n = [1, 2, 3, 5, 6, 7, 8, 9, 10, 10, 10, 9, 8, 10][i % 14]
    label = list(range(2, n + 1))
    rng.shuffle(label)
    label = [1] + label
    back = rng.choice([1, 2, 3, n])
    rows = []
    for v in range(1, n):
        a, b = label[rng.randint(max(0, v - back), v - 1)], label[v]
        rows.append(f"{b} {a}\n" if rng.random() < .5 else f"{a} {b}\n")
    rng.shuffle(rows)
    return f"{n} {rng.randint(1, n)}\n{' '.join(str(rng.randint(-6, 9)) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B07-E18", slot="checkpoint", title="Opening exactly k rooms", family="b07-rooted-k-rooms", skill="tree-dp", level=1930, minutes=42,
    statement="""
    A museum has `n` rooms joined by `n − 1` doors, so there is exactly one way between any two rooms. Visitors come in through room 1. Because of a lack of guards, exactly `k` rooms can be open. Visitors must be able to reach every open room from the entrance through open rooms only, and room 1 itself must be open.

    Room `v` changes the visitors' mood by `w_v`, which can be negative. Find the largest possible sum of `w_v` over the open rooms.
    """,
    input="First line `n` and `k`. Second line `w_1 … w_n`. Then `n − 1` lines `a b`: a door between `a` and `b`.",
    output="The largest sum.",
    constraints="1 ≤ k ≤ n ≤ 2000, −10^9 ≤ w_v ≤ 10^9",
    samples=["6 4\n1 -2 3 9 4 -5\n1 2\n1 3\n2 4\n2 5\n3 6\n"],
    tests=["1 1\n-7\n", "3 3\n1 -5 -6\n1 2\n2 3\n", "3 2\n0 -5 -6\n1 2\n1 3\n", "5 3\n0 -1 2 10 2\n1 2\n1 3\n2 4\n3 5\n", "4 3\n-1000000000 -1000000000 -1000000000 -1000000000\n4 3\n3 2\n2 1\n", "7 4\n0 1 -3 1 20 1 1\n1 2\n1 3\n2 4\n3 5\n4 6\n6 7\n"],
    gen=gen_e18, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        mood = [0] + data[2:2 + n]
        adj = [[] for _ in range(n + 1)]
        for j in range(2 + n, 3 * n, 2):
            a, b = data[j], data[j + 1]
            adj[a].append(b)
            adj[b].append(a)
        parent = [0] * (n + 1)
        order = [1]
        for v in order:
            for w in adj[v]:
                if w != parent[v]:
                    parent[w] = v
                    order.append(w)
        low = float("-inf")
        # best[v][s]: best sum with exactly s open rooms in the part below v, v open if s > 0
        best = [[0, mood[v]] for v in range(n + 1)]
        for v in reversed(order[1:]):
            mine, p = best[v], parent[v]
            above = best[p]
            size = min(k, len(above) + len(mine) - 2)
            merged = [low] * (size + 1)
            merged[0] = 0
            for s in range(1, len(above)):
                base = above[s]
                for t in range(min(len(mine), size - s + 1)):
                    if base + mine[t] > merged[s + t]:
                        merged[s + t] = base + mine[t]
            best[p] = merged
            best[v] = None
        print(best[1][k])

    main()
    """,
    oracle="""
    import sys
    from itertools import combinations
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    mood = [0] + data[2:2 + n]
    doors = [(data[j], data[j + 1]) for j in range(2 + n, 3 * n, 2)]
    best = None
    for rest in combinations(range(2, n + 1), k - 1):
        rooms = {1, *rest}
        reach, grew = {1}, True
        while grew:
            grew = False
            for a, b in doors:
                if a in rooms and b in rooms and (a in reach) != (b in reach):
                    reach |= {a, b}
                    grew = True
        if reach == rooms:
            total = sum(mood[v] for v in rooms)
            best = total if best is None else max(best, total)
    print(best)
    """,
    wrong=[("always opens the best room next to the open ones", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    mood = [0] + data[2:2 + n]
    adj = [[] for _ in range(n + 1)]
    for j in range(2 + n, 3 * n, 2):
        adj[data[j]].append(data[j + 1]); adj[data[j + 1]].append(data[j])
    rooms = {1}
    while len(rooms) < k:
        rooms.add(max((w for v in rooms for w in adj[v] if w not in rooms), key=lambda w: (mood[w], -w)))
    print(sum(mood[v] for v in rooms))
    """), ("ignores that open rooms must be reachable", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    mood = data[2:2 + n]
    print(mood[0] + sum(sorted(mood[1:], reverse=True)[:k - 1]))
    """), ("may open fewer than k rooms", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    mood = [0] + data[2:2 + n]
    adj = [[] for _ in range(n + 1)]
    for j in range(2 + n, 3 * n, 2):
        adj[data[j]].append(data[j + 1]); adj[data[j + 1]].append(data[j])
    def solve(v, p):
        best = [0, mood[v]]
        for w in adj[v]:
            if w != p:
                sub = solve(w, v)
                new = [0] + [-10 ** 18] * (len(best) + len(sub) - 2)
                for s in range(1, len(best)):
                    for t in range(len(sub)):
                        new[s + t] = max(new[s + t], best[s] + sub[t])
                best = new
        return best
    print(max(solve(1, 0)[1:k + 1]))
    """)],
    hints=[
        "If room 4 is open, which other rooms must be open too? What does this say about the shape of the open part?",
        "Rooms: 1 with neighbours 2 (mood −1) and 3 (mood 2). Behind 2 lies 4 (mood 10), behind 3 lies 5 (mood 2). For k = 3, the bad room 2 is worth opening.",
        "From above, room v sees only two facts about what lies behind it: how many rooms are open there and what they bring together.",
        "For each room keep a list over s: the best sum with exactly s open rooms in its part, where s = 0 means that the room itself is closed.",
        "Start each room with [0, w_v]. Merge a child into its parent: new[s + t] = max(parent[s] + child[t]) for s ≥ 1 and t ≥ 0. The parent must be open as soon as anything below it is.",
        "Limit the loops to the sizes the lists really have. Then all merges together cost about n² steps and not n · k · k.",
    ],
    proof="An open part that contains room 1 and is connected is a set in which the parent of every open room is open. Fix v as open. The choices below different children are independent, and below each child either nothing is open or the child is open with a valid set of t rooms. So the best sums combine by trying every split of the number of rooms, which is what the merge does. s = 0 is kept with value 0 and is never combined with open rooms below, because the loop starts at s = 1. By induction from the leaves, best[1][k] is the best sum with exactly k rooms.",
    complexity="O(n²) time at worst: each pair of rooms is charged once, at the merge where their parts meet. O(n) lists with O(n) numbers in total are alive at any time.",
    failure="Growing the open part by the best neighbouring room. A room with a bad value can be the only way to a very good one.",
    transfer_q="Room 1 does not have to be open any more; the k open rooms must only be connected. What do you have to change, and where do you read the answer?",
)


def gen_e19(rng, i):
    n = rng.randint(2, 12) if i < 11 else 120
    top = [3, 7, 15, 31][i % 4] if i < 11 else (1 << 20) - 1
    a = [rng.randint(0, top) for _ in range(n)]
    limit = rng.randint(1, top + 1)
    return f"{n} {limit}\n{' '.join(map(str, a))}\n"


exercise(
    id="B07-E19", slot="transfer", title="Radios that disturb each other", family="b07-xor-below-limit", skill="tries", level=1960, minutes=42,
    statement="""
    Each of `n` radios has a code, a whole number. Two radios with codes `a` and `b` have the *distance* `a ⊕ b`, where ⊕ is the bitwise exclusive or: a bit of the result is 1 exactly when the two codes differ in this bit. Two radios disturb each other if their distance is less than `K`.

    How many pairs of radios disturb each other? Two radios can have the same code. Their distance is then 0.
    """,
    input="First line `n` and `K`. Second line: the `n` codes.",
    output="The number of pairs.",
    constraints="2 ≤ n ≤ 5·10^4, 0 ≤ code < 2^20, 1 ≤ K ≤ 2^20",
    samples=["4 3\n1 2 3 6\n", "3 1\n5 5 5\n"],
    tests=["2 1\n0 1\n", "2 2\n0 1\n", "3 4\n3 4 7\n", "4 1048576\n0 1048575 5 9\n", "5 8\n7 8 15 16 0\n", "4 5\n0 4 5 1\n"],
    gen=gen_e19, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, limit = data[0], data[1]
        if limit >= 1 << 20:
            print(n * (n - 1) // 2)
            return
        zero, one, count = [0], [0], [0]
        pairs = 0
        for x in data[2:2 + n]:
            v = 0
            alive = True
            u = 0
            for bit in range(19, -1, -1):
                b = x >> bit & 1
                if alive:
                    same, other = (one[u], zero[u]) if b else (zero[u], one[u])
                    if limit >> bit & 1:
                        if same:
                            pairs += count[same]
                        u = other
                    else:
                        u = same
                    alive = u != 0
                w = one[v] if b else zero[v]
                if w == 0:
                    w = len(count)
                    zero.append(0)
                    one.append(0)
                    count.append(0)
                    if b:
                        one[v] = w
                    else:
                        zero[v] = w
                count[w] += 1
                v = w
        print(pairs)

    main()
    """,
    oracle="""
    from itertools import combinations
    n, limit = map(int, input().split())
    codes = list(map(int, input().split()))
    print(sum((a ^ b) < limit for a, b in combinations(codes, 2)))
    """,
    wrong=[("uses the ordinary difference of the codes", """
    n, limit = map(int, input().split())
    a = list(map(int, input().split()))
    print(sum(abs(a[i] - a[j]) < limit for i in range(n) for j in range(i)))
    """), ("also counts distances equal to K", """
    n, limit = map(int, input().split())
    a = list(map(int, input().split()))
    print(sum(a[i] ^ a[j] <= limit for i in range(n) for j in range(i)))
    """), ("counts only distances below the highest power of two in K", """
    n, limit = map(int, input().split())
    a = list(map(int, input().split()))
    top = limit.bit_length() - 1
    print(sum((a[i] ^ a[j]) >> top == 0 for i in range(n) for j in range(i)))
    """)],
    hints=[
        "How do you compare two binary numbers of the same length by hand? At which bit is it decided which one is smaller?",
        "K = 5 is 101. A distance is less than 5 if it starts with 0, or if it starts with 10 and then has 0 where K has 1.",
        "Go from the highest bit to the lowest. As long as the distance agrees with K, nothing is decided. When K has a 1 and the distance a 0, it is smaller, whatever follows.",
        "For a fixed code x you must count many codes at once that share their first bits. Which structure groups numbers by their first bits?",
        "Keep the earlier codes in a binary tree with counts, highest bit first. For x walk down: if the bit of K is 1, add the count of the branch with the same bit as x, then go to the other branch. If it is 0, go to the branch with the same bit.",
        "Stop when a branch does not exist. Reaching the end means distance = K, which does not count. K = 2^20 does not fit into 20 bits, so treat it separately.",
    ],
    proof="Write the distance and K with 20 bits. The distance is less than K exactly if, at the first bit where they differ, K has 1 and the distance 0. The walk for x keeps the node of all earlier codes whose distance to x agrees with K in the bits seen so far. At a bit where K has 1, the codes with the same bit as x have distance bit 0, so all of them are below K, and they are counted at once. The codes with the other bit still agree with K. At a bit where K has 0, only the codes with the same bit as x can still agree, and the others are above K. So each smaller distance is counted at exactly one bit. Every pair is counted once, when its later code is handled.",
    complexity="O(20 · n) steps and at most 20 · n nodes, about 10^6 for the largest n.",
    failure="Sorting the codes and comparing neighbours. 7 and 8 are neighbours in value, but their distance is 15.",
    transfer_q="Radios are now switched on and off, and after each change you must report the number of disturbing pairs. Which parts of the solution can stay?",
)


def gen_e20(rng, i):
    n = rng.randint(1, 9)
    q = 8
    to = [rng.randint(1, n) for _ in range(n)]
    dust = [rng.randint(0, 9) for _ in range(n)]
    high = [6, 30, 10 ** 12][i % 3]
    rows = [f"{rng.randint(1, n)} {rng.randint(0, high)}\n" for _ in range(q)]
    return f"{n} {q}\n{' '.join(map(str, to))}\n{' '.join(map(str, dust))}\n" + "".join(rows)


exercise(
    id="B07-E20", slot="transfer", title="The parcel that never arrives", family="b07-jump-table", skill="lca-lifting", level=1870, minutes=38,
    statement="""
    In a badly planned sorting centre each station `v` sends every parcel to one fixed station `t_v`, which may be `v` itself. So a parcel is passed on forever. Whenever it *leaves* station `v`, it picks up `g_v` grams of dust.

    For each of `q` parcels you know the station where it starts and the number `k` of times it has been passed on so far. Print where it is now and how many grams of dust it has picked up.
    """,
    input="First line `n` and `q`. Second line `t_1 … t_n`. Third line `g_1 … g_n`. Then `q` lines `s k`.",
    output="One line per parcel: its station and its dust in grams.",
    constraints="1 ≤ n, q ≤ 5·10^4, 0 ≤ g_v ≤ 10^6, 0 ≤ k ≤ 10^12",
    samples=["4 3\n2 3 2 4\n5 1 10 7\n1 1\n1 4\n4 1000000000000\n"],
    tests=["1 2\n1\n3\n1 0\n1 5\n", "3 3\n2 3 1\n1 2 4\n1 3\n2 3000000000\n3 1\n", "5 3\n2 3 4 5 5\n1 1 1 1 0\n1 4\n1 3\n1 999999999999\n", "2 2\n2 1\n1000000 1000000\n1 1000000000000\n2 999999999999\n"],
    gen=gen_e20, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        jump = [0] + data[2:2 + n]
        gain = [0] + data[2 + n:2 + 2 * n]
        place = data[2 + 2 * n::2]
        steps = data[3 + 2 * n::2]
        dust = [0] * q
        open_parcels = range(q)
        while True:
            for j in open_parcels:
                if steps[j] & 1:
                    v = place[j]
                    dust[j] += gain[v]
                    place[j] = jump[v]
                steps[j] >>= 1
            open_parcels = [j for j in open_parcels if steps[j]]
            if not open_parcels:
                break
            gain = [g + gain[w] for g, w in zip(gain, jump)]
            jump = [jump[w] for w in jump]
        print("\\n".join(f"{v} {d}" for v, d in zip(place, dust)))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    to = [0] + data[2:2 + n]
    dust = [0] + data[2 + n:2 + 2 * n]
    for j in range(2 + 2 * n, len(data), 2):
        v, k = data[j], data[j + 1]
        when, total = {}, [0]
        way = []
        while v not in when and len(way) < k:
            when[v] = len(way)
            way.append(v)
            total.append(total[-1] + dust[v])
            v = to[v]
        if len(way) == k:
            print(v, total[k])
            continue
        start = when[v]
        lap = len(way) - start
        laps, rest = divmod(k - start, lap)
        print(way[start + rest], total[start + rest] + laps * (total[-1] - total[start]))
    """,
    wrong=[("takes k modulo n", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    to, dust = [0] + data[2:2 + n], [0] + data[2 + n:2 + 2 * n]
    for j in range(2 + 2 * n, len(data), 2):
        v, k = data[j], data[j + 1]
        lap = 0
        x = v
        for _ in range(n):
            lap += dust[x]
            x = to[x]
        total = k // n * lap
        for _ in range(k % n):
            total += dust[v]
            v = to[v]
        print(v, total)
    """), ("adds the dust of the station where the parcel arrives", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    jump, gain = [0] + data[2:2 + n], [0] + data[2 + n:2 + 2 * n]
    gain = [gain[w] for w in jump]
    asks = [[data[j], data[j + 1], 0] for j in range(2 + 2 * n, len(data), 2)]
    for _ in range(41):
        for a in asks:
            if a[1] & 1:
                a[2] += gain[a[0]]
                a[0] = jump[a[0]]
            a[1] >>= 1
        gain = [gain[v] + gain[jump[v]] for v in range(n + 1)]
        jump = [jump[jump[v]] for v in range(n + 1)]
    for v, _, d in asks:
        print(v, d)
    """)],
    hints=[
        "10^12 single steps are too many. If you knew for every station where a parcel is after 1000 steps, how would you find its place after 2000?",
        "Station 1 goes to 2, 2 to 3, 3 to 2. After two steps: 1 → 3, 2 → 2, 3 → 3. After four steps, apply the two-step rule twice: 1 → 3.",
        "Every k is a sum of different powers of two. The parts can be done in any order, because each table works for every station.",
        "For each power of two keep two lists over the stations: the station after that many steps, and the dust collected on the way.",
        "Start with the lists for one step. For each bit of k, lowest first: if it is set, add the dust for the current station and move the parcel. Then double the lists: dust[v] + dust[jump[v]] and jump[jump[v]].",
        "You do not have to keep all lists. Handle all parcels together, bit by bit, and overwrite the lists. Compute the new dust before the new jumps.",
    ],
    proof="Claim: in round i the lists give the station after 2^i steps and the dust collected during them. This holds for i = 0. Taking 2^(i+1) steps means taking 2^i steps from v and then 2^i steps from where one arrives, so the doubled lists are right. A parcel with k steps uses the lists of exactly the set bits of k. After the bits seen so far it stands where the corresponding number of steps leads, and its dust is the sum over these steps. After the highest bit all k steps are done.",
    complexity="O((n + q) log k) time, at most 40 rounds, and O(n + q) memory. The dust reaches 10^18, which still fits a signed 64-bit integer.",
    failure="Replacing k by k mod n. The parcel may first follow a tail before it enters a loop, and the length of the loop is usually not n.",
    transfer_q="Each station now also has a warning light, and you want to know how many *different* stations a parcel has visited after k steps. Why do doubled lists not add up any more?",
)


def gen_e21(rng, i):
    n = rng.randint(2, 8)
    m = rng.randint(1, 2 * n)
    q = rng.randint(3, 9)
    top = [4, 9][i % 2]
    a = "".join("%d %d %d\n" % (*rng.sample(range(1, n + 1), 2), rng.randint(1, top)) for _ in range(m))
    b = "".join(f"{rng.randint(1, n)} {rng.randint(1, top + 1)}\n" for _ in range(q))
    return f"{n} {m} {q}\n{a}{b}"


exercise(
    id="B07-E21", slot="transfer", title="How far can this lorry go", family="b07-threshold-reach", skill="offline-queries", level=1900, minutes=35,
    statement="""
    `n` villages are joined by `m` two-way roads. Each road crosses an old bridge that carries at most `w` tonnes. A lorry of `x` tonnes can use a road exactly if `x ≤ w`.

    A haulier asks `q` questions of this kind: a lorry of `x` tonnes stands in village `v`. In how many villages can it be, counting `v` itself, if it may drive as long as it likes? All questions are given at once.
    """,
    input="First line `n m q`. Then `m` lines `a b w`. Then `q` lines `v x`.",
    output="One line per question, in input order.",
    constraints="1 ≤ n, m, q ≤ 2·10^5, a ≠ b, 1 ≤ w, x ≤ 10^9",
    samples=["5 5 4\n1 2 5\n2 3 3\n3 1 4\n3 4 2\n4 5 9\n1 4\n5 3\n2 2\n4 10\n"],
    tests=["2 1 3\n1 2 7\n1 7\n1 8\n2 6\n", "3 1 2\n1 2 1\n3 1\n2 1\n", "4 3 3\n1 2 3\n2 3 2\n3 4 1\n1 1\n1 2\n1 3\n", "2 2 2\n1 2 3\n1 2 8\n1 5\n2 9\n", "3 3 2\n1 2 1000000000\n2 3 1000000000\n1 3 1\n1 1000000000\n3 1\n"],
    gen=gen_e21, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m, q = data[:3]
        roads = data[3:3 + 3 * m]
        asks = data[3 + 3 * m:]
        by_limit = sorted(range(m), key=lambda i: -roads[3 * i + 2])
        by_load = sorted(range(q), key=lambda j: -asks[2 * j + 1])
        parent = list(range(n + 1))
        size = [1] * (n + 1)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        answer = [0] * q
        used = 0
        for j in by_load:
            v, x = asks[2 * j], asks[2 * j + 1]
            while used < m and roads[3 * by_limit[used] + 2] >= x:
                i = 3 * by_limit[used]
                used += 1
                a, b = find(roads[i]), find(roads[i + 1])
                if a != b:
                    if size[a] < size[b]:
                        a, b = b, a
                    parent[b] = a
                    size[a] += size[b]
            answer[j] = size[find(v)]
        print("\\n".join(map(str, answer)))

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, q = data[:3]
    roads = [data[j:j + 3] for j in range(3, 3 + 3 * m, 3)]
    for j in range(3 + 3 * m, len(data), 2):
        v, x = data[j], data[j + 1]
        near = {}
        for a, b, w in roads:
            if w >= x:
                near.setdefault(a, []).append(b)
                near.setdefault(b, []).append(a)
        seen, todo = {v}, [v]
        for u in todo:
            for w in near.get(u, []):
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        print(len(seen))
    """,
    wrong=[("refuses roads whose limit equals the weight", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, q = data[:3]
    roads = [data[j:j + 3] for j in range(3, 3 + 3 * m, 3)]
    for j in range(3 + 3 * m, len(data), 2):
        seen, grew = {data[j]}, True
        while grew:
            grew = False
            for a, b, w in roads:
                if w > data[j + 1] and (a in seen) != (b in seen):
                    seen |= {a, b}
                    grew = True
        print(len(seen))
    """), ("prints the answers in the order of the weights", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, q = data[:3]
    roads = [data[j:j + 3] for j in range(3, 3 + 3 * m, 3)]
    asks = [(data[j], data[j + 1]) for j in range(3 + 3 * m, len(data), 2)]
    for v, x in sorted(asks, key=lambda a: -a[1]):
        seen, grew = {v}, True
        while grew:
            grew = False
            for a, b, w in roads:
                if w >= x and (a in seen) != (b in seen):
                    seen |= {a, b}
                    grew = True
        print(len(seen))
    """), ("counts only villages that are one road away", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, q = data[:3]
    roads = [data[j:j + 3] for j in range(3, 3 + 3 * m, 3)]
    for j in range(3 + 3 * m, len(data), 2):
        v, x = data[j], data[j + 1]
        print(len({v} | {b if a == v else a for a, b, w in roads if w >= x and v in (a, b)}))
    """)],
    hints=[
        "Two lorries of 5 and 3 tonnes ask from the same village. Which roads can the lighter one use that the heavier one cannot?",
        "In the sample, a 10-tonne lorry can use no road. At 9 tonnes the road 4–5 opens, at 5 the road 1–2, at 4 the road 3–1. Roads only open when the weight goes down.",
        "For a fixed weight the answer is the size of the group of v in the network of usable roads. From heavy to light, groups only grow together.",
        "A structure that merges groups and knows their sizes is enough, if you handle the questions from the heaviest to the lightest lorry.",
        "Sort the roads by limit and the questions by weight, both from large to small. Before a question with weight x, add all roads with limit ≥ x. The answer is the size of the group of v, stored under the number of the question.",
        "Sort question *numbers*, not questions, so that `answer[j]` can be filled in any order and printed in input order.",
    ],
    proof="The questions do not influence each other, so their order may be changed. When a question with weight x is handled, all roads with limit ≥ x have been added, because the roads are sorted and the pointer moves on while the condition holds. No other road has been added, because earlier questions had weights of at least x. So two villages are in the same group exactly if the lorry can drive between them, and the size of the group of v is the answer.",
    complexity="O(m log m + q log q) time for sorting, then almost linear, and O(n + m + q) memory.",
    failure="Starting a new search for every question. With 2·10^5 questions and roads that is about 10^11 steps.",
    transfer_q="Each question must now be answered before the next one is known. What would you have to store about the merging so that you can look up the size at any weight later?",
)


def gen_e22(rng, i):
    n = rng.randint(1, 11)
    top = [3, 6, 11][i % 3]
    scale = 1 if i % 2 else 90909090
    return f"{n}\n{' '.join(str(rng.randint(1, top) * scale) for _ in range(n))}\n{' '.join(str(rng.randint(1, 20)) for _ in range(n))}\n"


exercise(
    id="B07-E22", slot="reserve", title="The best-paid staircase photo", family="b07-heaviest-rise", skill="compression-sweep", level=1850, minutes=30,
    statement="""
    `n` people stand in a row from left to right. The photographer may ask any of them to step out, but nobody changes places. In the picture, each person must be strictly taller than the person to the left.

    Person `i` is `h_i` micrometres tall and pays `p_i` cents to be in the picture. What is the largest amount the photographer can earn?
    """,
    input="First line `n`. Second line `h_1 … h_n`. Third line `p_1 … p_n`.",
    output="The largest amount in cents.",
    constraints="1 ≤ n ≤ 2·10^5, 1 ≤ h_i, p_i ≤ 10^9",
    samples=["5\n3 1 4 2 5\n6 2 2 7 1\n"],
    tests=["1\n9\n4\n", "3\n5 5 5\n1 9 3\n", "4\n4 3 2 1\n1 2 3 4\n", "4\n1 2 3 4\n1 1 1 1\n", "4\n1 2 3 100\n1 1 1 10\n", "5\n100 1 2 3 4\n50 1 1 1 1\n", "3\n1 1000000000 999999999\n1000000000 1000000000 999999999\n"],
    gen=gen_e22, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        tall = data[1:n + 1]
        pay = data[n + 1:2 * n + 1]
        rank = {h: i for i, h in enumerate(sorted(set(tall)), 1)}
        k = len(rank)
        best = [0] * (k + 1)
        for h, p in zip(tall, pay):
            place = rank[h]
            before = 0
            i = place - 1
            while i > 0:
                if best[i] > before:
                    before = best[i]
                i -= i & -i
            total = before + p
            i = place
            while i <= k:
                if total > best[i]:
                    best[i] = total
                i += i & -i
        answer = 0
        i = k
        while i > 0:
            answer = max(answer, best[i])
            i -= i & -i
        print(answer)

    main()
    """,
    oracle="""
    n = int(input())
    h = list(map(int, input().split()))
    p = list(map(int, input().split()))
    best = 0
    for stay in range(1, 1 << n):
        row = [i for i in range(n) if stay >> i & 1]
        if all(h[a] < h[b] for a, b in zip(row, row[1:])):
            best = max(best, sum(p[i] for i in row))
    print(best)
    """,
    wrong=[("keeps the longest row and adds up its payments", """
    n = int(input())
    h = list(map(int, input().split()))
    p = list(map(int, input().split()))
    best = []
    for i in range(n):
        before = max((best[j] for j in range(i) if h[j] < h[i]), default=(0, 0))
        best.append((before[0] + 1, before[1] + p[i]))
    print(max(best)[1])
    """), ("allows equal heights next to each other", """
    n = int(input())
    h = list(map(int, input().split()))
    p = list(map(int, input().split()))
    best = []
    for i in range(n):
        best.append(p[i] + max((best[j] for j in range(i) if h[j] <= h[i]), default=0))
    print(max(best))
    """), ("keeps everybody who is taller than the last one kept", """
    n = int(input())
    h = list(map(int, input().split()))
    p = list(map(int, input().split()))
    last = total = 0
    for x, y in zip(h, p):
        if x > last:
            last = x
            total += y
    print(total)
    """)],
    hints=[
        "Suppose person i is the last one in the picture. What do you need to know about the people before to find the best amount for this case?",
        "Heights 3 1 4 2 5 with payments 6 2 2 7 1. Ending at height 2: 2 + 7 = 9. Ending at height 5: the best earlier amount below 5 is 9, so 10.",
        "Let f(i) be the best amount with person i as the last one. f(i) = p_i + the largest f(j) with j before i and h_j < h_i.",
        "While going from left to right you need a maximum over all smaller heights. Heights reach 10^9, but only their order matters.",
        "Number the different heights. Keep a structure with \"raise the value at one height\" and \"maximum over all heights below\". For each person: ask, add the payment, store.",
        "The stored values only grow, so a Fenwick tree with maximum is enough. Ask for `rank − 1` to exclude equal heights.",
    ],
    proof="Every picture has a last person i. If someone stands before i in the picture, the part up to that person j is itself a valid picture with last person j, and h_j < h_i. So f(i) = p_i + max f(j) over these j, or p_i alone. When person i is handled, the structure holds, for each height, the largest f among the earlier people of this height. The maximum over the numbers below the one of h_i therefore runs over exactly the allowed j. Numbering keeps the order of heights and gives equal heights the same number, so equal heights are excluded. The answer is the largest f.",
    complexity="O(n log n) time and O(n) memory. The amount reaches 2·10^14.",
    failure="Looking for the longest row first. The row with the most people can pay less than a shorter one.",
    transfer_q="Neighbouring people in the picture must now differ by at least D micrometres. Which question do you ask the structure, and how do you find its limit?",
)


def gen_e23(rng, i):
    m = rng.randint(1, 6)
    stamp = "".join(rng.choice("ab" if i % 3 else "aab") for _ in range(m))
    text = ""
    while len(text) < rng.randint(1, 14):
        text += stamp[:rng.randint(1, m)]
    if rng.random() < 0.25:
        j = rng.randrange(len(text))
        text = text[:j] + rng.choice("abc") + text[j + 1:]
    return f"{stamp}\n{text}\n"


exercise(
    id="B07-E23", slot="reserve", title="Tearing the paper strips", family="b07-prefix-tiles", skill="string-borders", level=1950, minutes=40,
    statement="""
    An artist owns a large stack of paper strips. Every strip carries the same word `w`. A strip can be torn once, and then only its *left* part is used. A strip may also be used whole. The artist lays such pieces side by side, without gaps and without covering anything, to spell a text `t`.

    What is the smallest number of pieces that spells `t`? Print `-1` if it cannot be done.
    """,
    input="First line: the word `w`. Second line: the text `t`. Both use lowercase letters.",
    output="The smallest number of pieces, or `-1`.",
    constraints="1 ≤ |w|, |t| ≤ 2·10^5",
    samples=["aab\naaabaa\n", "abc\nabcb\n"],
    tests=["a\na\n", "a\naaaaa\n", "ab\naab\n", "ab\nb\n", "abab\nabababab\n", "aaab\naaaaaab\n", "abaababa\nabaabaababaab\n", "xy\nxyxz\n"],
    gen=gen_e23, n=14,
    solution="""
    import sys

    def main():
        w, t = sys.stdin.read().split()
        m, n = len(w), len(t)
        border = [0] * m
        k = 0
        for i in range(1, m):
            while k and w[i] != w[k]:
                k = border[k - 1]
            if w[i] == w[k]:
                k += 1
            border[i] = k
        pieces = [0] * (n + 1)
        k = 0
        for i in range(n):
            if k == m:
                k = border[k - 1]
            while k and t[i] != w[k]:
                k = border[k - 1]
            if t[i] == w[k]:
                k += 1
            if k == 0:
                print(-1)
                return
            pieces[i + 1] = pieces[i + 1 - k] + 1
        print(pieces[n])

    main()
    """,
    oracle="""
    w = input()
    t = input()
    n = len(t)
    parts = {w[:k] for k in range(1, len(w) + 1)}
    best = [0] + [None] * n
    for i in range(1, n + 1):
        ways = [best[j] + 1 for j in range(i) if best[j] is not None and t[j:i] in parts]
        best[i] = min(ways) if ways else None
    print(-1 if best[n] is None else best[n])
    """,
    wrong=[("lays the longest piece that fits from the left", """
    w, t = input(), input()
    at = count = 0
    while at < len(t):
        k = 0
        while k < len(w) and at + k < len(t) and w[k] == t[at + k]:
            k += 1
        if k == 0:
            count = -1
            break
        at += k
        count += 1
    print(count)
    """), ("uses whole strips first and tears only the last one", """
    w, t = input(), input()
    at = count = 0
    while t.startswith(w, at) and at < len(t):
        at += len(w)
        count += 1
    if at < len(t):
        count = count + 1 if w.startswith(t[at:]) else -1
    print(count)
    """)],
    hints=[
        "Look at the last piece. It ends at the end of the text. Which lengths can it have?",
        "w = `aab`, t = `aaab`. Taking the longest piece from the left gives `aa`, then `a`, and then `b` cannot be laid. But `a` + `aab` works.",
        "If the first i letters can be laid with c pieces, then every shorter beginning of t needs at most c pieces: tear the last piece shorter.",
        "So for each end the longest possible last piece is best. You need, for every position in t, the longest beginning of w that ends there.",
        "Build the border table of w. Read t and keep k, the longest beginning of w that ends at the current letter. If k = 0, print −1. Otherwise pieces[i] = pieces[i − k] + 1.",
        "After a full match k equals |w|, so go to `border[k - 1]` before you compare the next letter, or `w[k]` is out of range.",
    ],
    proof="Let c(i) be the smallest number of pieces for the first i letters. If these letters can be laid with c pieces, then so can any shorter beginning with at most c pieces: drop the pieces behind the cut and tear the one that contains it. This is allowed, because a beginning of a beginning of w is again a beginning of w. So c never decreases, and a beginning that cannot be laid makes all longer ones impossible. The last piece has some length j, for which the first j letters of w end at position i, and c(i) = 1 + min c(i − j). As c never decreases, the largest j is best, and this is exactly the k of the search. If k = 0, no piece can end at i.",
    complexity="O(|w| + |t|) time and memory.",
    failure="Taking the longest piece from the left. It can end in the middle of a place where a new strip would have to begin.",
    transfer_q="Now only the *right* part of each torn strip may be used. How can you reuse the whole solution without writing a new search?",
)


def gen_e24(rng, i):
    n = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 60, 400][i % 12]
    label = list(range(1, n + 1))
    rng.shuffle(label)
    back = 1 if i == 11 else rng.choice([1, 2, 3, n])
    rows = []
    for v in range(1, n):
        a, b = label[rng.randint(max(0, v - back), v - 1)], label[v]
        rows.append(f"{b} {a}\n" if rng.random() < .5 else f"{a} {b}\n")
    rng.shuffle(rows)
    q = rng.randint(1, 9) if i < 10 else 25
    walks = "".join(f"{rng.randint(1, n)} {rng.randint(1, n)}\n" for _ in range(q))
    return f"{n} {q}\n" + "".join(rows) + walks


exercise(
    id="B07-E24", slot="reserve", title="The most worn corridor", family="b07-path-load", skill="lca-lifting", level=1890, minutes=38,
    statement="""
    A hospital has `n` wards joined by `n − 1` corridors, so there is exactly one way between any two wards. Last night `q` nurses walked, each once, from one ward to another by the only way.

    The caretaker wants to repair the corridor that was used most often. Print its number and how many nurses walked through it. If several corridors share the largest number, print the one with the smallest number.
    """,
    input="First line `n` and `q`. Then `n − 1` lines `a b`: corridor 1, 2, … in this order. Then `q` lines `s t`: a walk from ward `s` to ward `t`. `s` and `t` may be equal.",
    output="Two integers: the corridor and the number of nurses.",
    constraints="2 ≤ n ≤ 10^5, 1 ≤ q ≤ 10^5",
    samples=["5 3\n1 2\n2 3\n2 4\n4 5\n1 5\n3 4\n5 2\n"],
    tests=["2 1\n1 2\n1 1\n", "2 2\n2 1\n1 2\n2 1\n", "4 2\n1 2\n2 3\n3 4\n1 4\n2 3\n", "5 3\n1 2\n1 3\n1 4\n1 5\n2 3\n4 5\n3 5\n", "6 2\n4 6\n6 1\n1 2\n2 3\n3 5\n4 5\n6 2\n", "3 2\n3 1\n3 2\n1 2\n3 3\n"],
    gen=gen_e24, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        for i in range(1, n):
            a, b = data[2 * i], data[2 * i + 1]
            adj[a].append((b, i))
            adj[b].append((a, i))
        parent = [0] * (n + 1)
        depth = [0] * (n + 1)
        above = [0] * (n + 1)
        parent[1] = 1
        order = [1]
        for v in order:
            for w, i in adj[v]:
                if w != parent[v]:
                    parent[w] = v
                    above[w] = i
                    depth[w] = depth[v] + 1
                    order.append(w)
        up = [parent]
        while 1 << len(up) < n:
            last = up[-1]
            up.append([last[v] for v in last])
        down = up[::-1]
        count = [0] * (n + 1)
        for j in range(2 * n, 2 * n + 2 * q, 2):
            a, b = data[j], data[j + 1]
            count[a] += 1
            count[b] += 1
            if depth[a] < depth[b]:
                a, b = b, a
            lift = depth[a] - depth[b]
            level = 0
            while lift:
                if lift & 1:
                    a = up[level][a]
                lift >>= 1
                level += 1
            if a != b:
                for row in down:
                    if row[a] != row[b]:
                        a, b = row[a], row[b]
                a = parent[a]
            count[a] -= 2
        load = [0] * n
        for v in reversed(order[1:]):
            load[above[v]] = count[v]
            count[parent[v]] += count[v]
        most = max(load[1:])
        print(load.index(most, 1), most)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    near = {v: [] for v in range(1, n + 1)}
    for i in range(1, n):
        a, b = data[2 * i], data[2 * i + 1]
        near[a].append((b, i))
        near[b].append((a, i))
    used = [0] * n
    for j in range(2 * n, 2 * n + 2 * q, 2):
        s, t = data[j], data[j + 1]
        came, todo = {s: (s, 0)}, [s]
        for v in todo:
            for w, i in near[v]:
                if w not in came:
                    came[w] = (v, i)
                    todo.append(w)
        while t != s:
            t, i = came[t]
            used[i] += 1
    best = max(range(1, n), key=lambda i: (used[i], -i))
    print(best, used[best])
    """,
    wrong=[("subtracts 1 at the meeting ward, as if wards were counted", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    adj = [[] for _ in range(n + 1)]
    for i in range(1, n):
        a, b = data[2 * i], data[2 * i + 1]
        adj[a].append((b, i)); adj[b].append((a, i))
    parent, depth, above, order = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1), [1]
    for v in order:
        for w, i in adj[v]:
            if w != parent[v]:
                parent[w], depth[w], above[w] = v, depth[v] + 1, i
                order.append(w)
    count = [0] * (n + 1)
    for j in range(2 * n, 2 * n + 2 * q, 2):
        a, b = data[j], data[j + 1]
        count[a] += 1
        count[b] += 1
        while a != b:
            if depth[a] < depth[b]:
                a, b = b, a
            a = parent[a]
        count[a] -= 1
    load = [0] * n
    for v in reversed(order[1:]):
        load[above[v]] = count[v]
        count[parent[v]] += count[v]
    most = max(load[1:])
    print(load.index(most, 1), most)
    """), ("counts how many walks start or end at a corridor", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    ends = data[2 * n:]
    load = [sum(ends.count(x) for x in data[2 * i:2 * i + 2]) for i in range(1, n)]
    most = max(load)
    print(load.index(most) + 1, most)
    """)],
    hints=[
        "Choose ward 1 as the root. Each corridor then has a lower end. When does a walk from s to t use the corridor above ward v?",
        "It uses it exactly if one of s and t lies in the part below v and the other does not.",
        "Put +1 on s and +1 on t. The sum of all marks below v then counts each walk once for every end below v. When does this count too much?",
        "If both ends lie below v, the walk was counted twice but does not pass above v. The lowest ward that has both ends below it is where this starts. Correct it there.",
        "For each walk: +1 at s, +1 at t, −2 at their lowest common ancestor. Then add up all marks from the leaves to the root. The sum at v is the number of nurses in the corridor above v.",
        "Find the common ancestor with jumps of 1, 2, 4, … steps. Do the adding in reverse visiting order: first store the sum of v for its corridor, then add it to the parent.",
    ],
    proof="Root the building at ward 1 and look at the corridor above v. A walk uses it exactly if one of its ends lies below v (v included) and the other does not. The marks of one walk that lie below v add up to 0 if no end is below v, because then the common ancestor is not below v either. They add up to 1 if exactly one end is below v, because the common ancestor lies above v. If both ends are below v, the common ancestor is too, and the sum is 1 + 1 − 2 = 0. So the sum below v is the number of walks through the corridor. For s = t all marks cancel. The backward pass computes all these sums.",
    complexity="O((n + q) log n) time and O(n log n) memory for the jump table.",
    failure="Subtracting 1 at the common ancestor. That rule fits visited *wards*. For corridors it leaves one mark too many, and this mark is carried up into every corridor above the meeting ward.",
    transfer_q="The caretaker now asks for the most visited *ward*, with both ends of each walk counted. Which marks do you change?",
)

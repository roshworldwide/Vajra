from authoring import exercise


def gen_e16(rng, i):
    big = i >= 11
    n = rng.randint(1, 5) if not big else 12
    q = rng.randint(5, 22) if not big else 700
    top = [8, 20, 40][i % 3] if not big else 10 ** 9
    step = [4, 6, 9][i % 3] if not big else 10 ** 7
    rows = []
    for _ in range(q):
        if rng.random() < (0.35 if not big else 0.25):
            k = rng.randint(1, min(3, n))
            meters = rng.sample(range(1, n + 1), k)
            rows.append(f"W {rng.randint(1, top)} {k} {' '.join(map(str, meters))}\n")
        else:
            rows.append(f"A {rng.randint(1, n)} {rng.randint(1, step)}\n")
    return f"{n} {len(rows)}\n" + "".join(rows)


exercise(
    id="B10-E16", slot="checkpoint", title="Warnings that watch several meters", family="b10-shared-warnings", skill="amortized-analysis", level=2560, minutes=65,
    statement="""
    A building has `n` water meters. Two kinds of messages arrive during the day:

    - `W T k m_1 … m_k` sets up a new warning. It watches `k` different meters, at most three. It goes off as soon as the water that has run through these meters *together, since the warning was set up*, reaches `T` litres. A warning goes off once and is then finished. Warnings are numbered 1, 2, 3, … in the order in which they are set up.
    - `A i x` reports that `x` more litres have run through meter `i`.

    After every message of the second kind, say which warnings go off at this moment. You must answer before you read the next message.
    """,
    input="First line `n` and `q`. Then `q` messages.",
    output="For every `A` one line: the numbers of the warnings that go off now, in ascending order, or `-` if there are none.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ k ≤ 3, 1 ≤ T ≤ 10^9, 1 ≤ x ≤ 10^9. At most 2·10^4 of the messages are `W`.",
    samples=["3 7\nW 12 3 1 2 3\nA 1 4\nW 3 1 2\nA 2 3\nA 3 3\nA 1 2\nA 1 50\n"],
    tests=["1 3\nW 5 1 1\nA 1 4\nA 1 1\n", "2 5\nA 1 100\nW 10 2 1 2\nA 2 9\nA 1 1\nA 1 1\n", "3 6\nW 12 3 1 2 3\nA 1 4\nA 2 3\nA 3 3\nA 1 1\nA 1 1\n",
           "2 6\nW 3 2 1 2\nW 3 2 2 1\nW 4 1 1\nA 1 2\nA 2 1\nA 1 2\n", "1 2\nA 1 1000000000\nA 1 1\n", "3 8\nW 1 3 3 2 1\nA 2 1\nW 1 1 2\nW 2 2 2 3\nA 2 1\nA 3 1\nA 3 1\nA 1 1\n"],
    gen=gen_e16, n=13,
    solution="""
    import sys
    from heapq import heappush, heappop

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        flow = [0] * (n + 1)
        alarms = [[] for _ in range(n + 1)]
        watched, goal, turn = [()], [0], [0]

        def arm(w):
            meters = watched[w]
            missing = goal[w]
            for m in meters:
                missing -= flow[m]
            turn[w] += 1
            if missing <= 0:
                return True
            share = -(-missing // len(meters))
            for m in meters:
                heappush(alarms[m], (flow[m] + share, w, turn[w]))
            return False

        out = []
        p = 2
        for _ in range(q):
            if data[p] == b"W":
                k = int(data[p + 2])
                meters = tuple(map(int, data[p + 3:p + 3 + k]))
                watched.append(meters)
                goal.append(int(data[p + 1]) + sum([flow[m] for m in meters]))
                turn.append(0)
                arm(len(watched) - 1)
                p += 3 + k
            else:
                m = int(data[p + 1])
                flow[m] += int(data[p + 2])
                p += 3
                now = []
                heap = alarms[m]
                while heap and heap[0][0] <= flow[m]:
                    _, w, version = heappop(heap)
                    if version == turn[w] and arm(w):
                        now.append(w)
                now.sort()
                out.append(" ".join(map(str, now)) if now else "-")
        print("\\n".join(out))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    warnings = []
    for _ in range(q):
        row = input().split()
        if row[0] == "W":
            warnings.append([int(row[1]), set(row[3:])])
        else:
            now = []
            for number, w in enumerate(warnings, 1):
                if w[0] > 0 and row[1] in w[1]:
                    w[0] -= int(row[2])
                    if w[0] <= 0:
                        now.append(number)
            print(*now if now else "-")
    """,
    wrong=[("counts the water from before the warning was set up", """
    n, q = map(int, input().split())
    flow, warnings = [0] * (n + 1), []
    for _ in range(q):
        row = input().split()
        if row[0] == "W":
            warnings.append([int(row[1]), list(map(int, row[3:])), True])
        else:
            flow[int(row[1])] += int(row[2])
            now = []
            for number, w in enumerate(warnings, 1):
                if w[2] and int(row[1]) in w[1] and sum(flow[m] for m in w[1]) >= w[0]:
                    w[2] = False
                    now.append(number)
            print(*now if now else "-")
    """), ("sets the new share only on the meter that moved", """
    from heapq import heappush, heappop
    n, q = map(int, input().split())
    flow, alarms = [0] * (n + 1), [[] for _ in range(n + 1)]
    warnings = [None]
    def share(w):
        missing = w[0] - sum(flow[m] for m in w[1])
        return missing, (missing + len(w[1]) - 1) // len(w[1])
    for _ in range(q):
        row = input().split()
        if row[0] == "W":
            meters = list(map(int, row[3:]))
            w = [int(row[1]) + sum(flow[m] for m in meters), meters, True]
            warnings.append(w)
            for m in meters:
                heappush(alarms[m], (flow[m] + share(w)[1], len(warnings) - 1))
        else:
            i = int(row[1])
            flow[i] += int(row[2])
            now = []
            while alarms[i] and alarms[i][0][0] <= flow[i]:
                number = heappop(alarms[i])[1]
                w = warnings[number]
                if w[2]:
                    missing, part = share(w)
                    if missing <= 0:
                        w[2] = False
                        now.append(number)
                    else:
                        heappush(alarms[i], (flow[i] + part, number))
            print(*sorted(now) if now else "-")
    """), ("goes off when a single meter has reached its first share", """
    n, q = map(int, input().split())
    warnings = []
    for _ in range(q):
        row = input().split()
        if row[0] == "W":
            k = int(row[2])
            warnings.append([-(-int(row[1]) // k), {m: 0 for m in row[3:]}, True])
        else:
            now = []
            for number, w in enumerate(warnings, 1):
                if w[2] and row[1] in w[1]:
                    w[1][row[1]] += int(row[2])
                    if w[1][row[1]] >= w[0]:
                        w[2] = False
                        now.append(number)
            print(*now if now else "-")
    """)],
    hints=[
        "One meter may be watched by 20,000 warnings, and 180,000 reports may follow. Can you afford to look at all warnings after every report?",
        "A warning needs 12 more litres from three meters. Meter 1 has moved by 2, meter 2 by 3, meter 3 by 3. Do you know without adding up that the warning cannot have gone off?",
        "If `R` litres are missing and none of the k meters has moved by at least R/k since you last looked, the sum has not reached R.",
        "Give each of its meters a share, R/k rounded up. Look at the warning again only when one meter has used up its share. Keep a heap of such limits for each meter.",
        "arm(w): compute R from the meter readings. R ≤ 0: it goes off. Otherwise put (reading + share, w, round) into the heap of each of its meters. A report raises the reading and takes out all limits that are reached. Skip entries from an old round, call arm for the others.",
        "Old entries stay in the other heaps. Give each warning a round number that grows with each arm, and compare: `if version == turn[w]`.",
    ],
    proof="Correct: let R be the amount that was missing when the warning was last armed, and s = ⌈R/k⌉. While each of its meters has moved by less than s, that is by at most s − 1, the total movement is at most k(s − 1) < R, so it cannot be due. As soon as one meter reaches its limit, the entry is taken out during that very report, and the exact sum decides. So a warning goes off exactly at the report at which its sum reaches T. Fast: when a warning is armed again, one meter has moved by at least R/k, so the new amount is at most R(1 − 1/k) ≤ (2/3)·R. With T ≤ 10^9 this can happen at most about 52 times per warning, as (3/2)^52 > 10^9. Each arming creates at most three entries, and every entry is removed at most once. The potential is the sum of log(R) over the open warnings.",
    complexity="O(q + w · k² · log T) heap operations in the worst case for w warnings, each O(log(size of the heap)). With w = 2·10^4 these are a few million. Looking at every warning after every report needs up to 1.8·10^5 · 2·10^4 = 3.6·10^9 checks. Memory is bounded by the number of entries.",
    failure="Giving a new share only to the meter that moved. The other meters keep shares from an older, larger rest, and together they can pass the goal unnoticed.",
    transfer_q="Reports can now also be negative, because a meter was read wrongly. Which sentence of the argument breaks first?",
)


def gen_e17(rng, i):
    if i < 8:
        c = rng.randint(1, 3)
        m = rng.randint(1, 4)
        n = rng.randint(1, 8)
    elif i < 11:
        c, m, n = rng.choice([2, 5, 10 ** 9]), rng.randint(2, 8), rng.randint(50, 700)
    else:
        c, m, n = [2, 10 ** 9][i - 11], [6, 14][i - 11], rng.randint(10 ** 17, 10 ** 18)
    keys = min(c, 2 if i % 3 else 3)
    word = [rng.randint(1, keys) for _ in range(m)]
    if i % 4 == 0 and m > 1:
        word = [word[j % ((m + 1) // 2)] for j in range(m)]
    return f"{n} {c} {m}\n{' '.join(map(str, word))}\n"


exercise(
    id="B10-E17", slot="checkpoint", title="Random keys at a code lock", family="b10-code-somewhere-inside", skill="linear-recurrences", level=2520, minutes=60,
    statement="""
    A door has a keypad with `c` keys, numbered 1 to c. The secret code is a sequence of `m` keys. The keypad has no reset and no enter key. The door opens at the moment when the last `m` pressed keys are exactly the code. After that further presses do no harm.

    A child presses exactly `n` keys. In how many of the possible sequences of `n` presses does the door open at least once? Print the number modulo 1,000,000,007.
    """,
    input="First line `n`, `c` and `m`. Second line the code, `m` key numbers.",
    output="The number of sequences modulo 1,000,000,007.",
    constraints="1 ≤ n ≤ 10^18, 1 ≤ c ≤ 10^9, 1 ≤ m ≤ 25",
    samples=["4 2 2\n1 1\n", "4 2 2\n1 2\n"],
    tests=["1 1 1\n1\n", "3 1 5\n1 1 1 1 1\n", "5 1 5\n1 1 1 1 1\n", "7 2 3\n1 2 1\n", "8 2 4\n1 1 2 1\n", "6 3 2\n3 1\n", "9 2 5\n1 1 2 1 1\n",
           "1000000000000000000 26 25\n1 2 1 2 1 2 1 2 1 2 1 2 1 2 1 2 1 2 1 2 1 2 1 2 3\n"],
    gen=gen_e17, n=13,
    solution="""
    import sys

    MOD = 10 ** 9 + 7

    def main():
        data = list(map(int, sys.stdin.read().split()))
        n, c, m = data[0], data[1], data[2]
        code = data[3:3 + m]
        border = [0] * (m + 1)
        k = 0
        for i in range(1, m):
            while k and code[i] != code[k]:
                k = border[k]
            if code[i] == code[k]:
                k += 1
            border[i + 1] = k
        keys = sorted(set(code))
        step = [[0] * m for _ in range(m)]
        for state in range(m):
            step[state][0] += c - len(keys)
            for key in keys:
                k = state
                while k and code[k] != key:
                    k = border[k]
                if code[k] == key:
                    k += 1
                if k < m:
                    step[state][k] += 1

        def times(x, y):
            columns = list(zip(*y))
            return [[sum(a * b for a, b in zip(row, col)) % MOD for col in columns] for row in x]

        row = [[1] + [0] * (m - 1)]
        left = n
        while left:
            if left & 1:
                row = times(row, step)
            left >>= 1
            if left:
                step = times(step, step)
        print((pow(c, n, MOD) - sum(row[0])) % MOD)

    main()
    """,
    oracle="""
    from itertools import product
    MOD = 10 ** 9 + 7
    n, c, m = map(int, input().split())
    code = tuple(map(int, input().split()))

    def closed_counts(limit):
        # ways[t]: sequences of t keys without the code; the state is the longest useful ending
        used = sorted(set(code))
        now, ways = {(): 1}, [1]
        for _ in range(limit):
            nxt = {}
            for end, k in now.items():
                for key, copies in [(x, 1) for x in used] + [(None, c - len(used))]:
                    text = end + (key,)
                    if text == code or copies == 0:
                        continue
                    while text and text != code[:len(text)]:
                        text = text[1:]
                    nxt[text] = (nxt.get(text, 0) + k * copies) % MOD
            now = nxt
            ways.append(sum(now.values()) % MOD)
        return ways

    def find_rule(s):
        # Berlekamp-Massey: s[i] = sum(rule[j] * s[i - 1 - j])
        rule, old, last, gap = [], [], 1, 1
        for i, x in enumerate(s):
            miss = (x - sum(a * s[i - 1 - j] for j, a in enumerate(rule))) % MOD
            if miss == 0:
                gap += 1
                continue
            f = miss * pow(last, MOD - 2, MOD) % MOD
            fix = [0] * (gap - 1) + [f] + [-f * a % MOD for a in old]
            new = [(rule[j] if j < len(rule) else 0) + (fix[j] if j < len(fix) else 0) for j in range(max(len(rule), len(fix)))]
            if len(new) > len(rule):
                old, last, gap = rule, miss, 0
            rule = [a % MOD for a in new]
            gap += 1
        return rule

    def far_term(rule, s, n):
        k = len(rule)
        if k == 0:
            return 0
        value = [1]
        for bit in bin(n)[2:]:
            p = [0] * (2 * len(value))
            for i, a in enumerate(value):
                for j, b in enumerate(value):
                    p[i + j + (bit == "1")] += a * b
            for d in range(len(p) - 1, k - 1, -1):
                for i in range(k):
                    p[d - 1 - i] = (p[d - 1 - i] + p[d] * rule[i]) % MOD
            value = [x % MOD for x in p[:k]]
        return sum(a * b for a, b in zip(value, s)) % MOD

    if n <= 20 and c ** n <= 7000:
        print(sum(any(t[i:i + m] == code for i in range(n - m + 1)) for t in product(range(1, c + 1), repeat=n)) % MOD)
    elif n <= 1000:
        print((pow(c, n, MOD) - closed_counts(n)[n]) % MOD)
    else:
        first = closed_counts(2 * m + 6)
        print((pow(c, n, MOD) - far_term(find_rule(first), first, n)) % MOD)
    """,
    wrong=[("adds up the possible places of the code", """
    MOD = 10 ** 9 + 7
    n, c, m = map(int, input().split())
    print((n - m + 1) * pow(c, n - m, MOD) % MOD if n >= m else 0)
    """), ("starts from nothing after every wrong key", """
    MOD = 10 ** 9 + 7
    n, c, m = map(int, input().split())
    code = input().split()
    if n > 5000:
        n = 5000 + n % 5000
    ways = [1] + [0] * m
    for _ in range(n):
        new = [0] * (m + 1)
        for state in range(m):
            new[state + 1] = (new[state + 1] + ways[state]) % MOD
            new[0] = (new[0] + ways[state] * (c - 1)) % MOD
        new[m] = (new[m] + ways[m] * c) % MOD
        ways = new
    print(ways[m])
    """)],
    hints=[
        "For the code 1 1 and four presses, how many sequences contain it at two different places? So what goes wrong if you multiply places by free keys?",
        "Compare the codes 1 1 and 1 2 on a keypad with two keys. The answers for four presses are 8 and 11. The number depends on how the code overlaps itself.",
        "While the door is still closed, only one thing about the past matters: the longest end of the pressed sequence that is also a beginning of the code.",
        "That gives m states, 0 to m − 1 matching keys. Count the sequences that never open the door, and subtract from c^n. All keys that do not occur in the code behave alike.",
        "Build the m × m table of transitions with the borders of the code (from state s with key x: shorten while code[s] ≠ x). Raise it to the power n, starting in state 0. Answer: c^n minus the sum over all states.",
        "`step[state][0] += c - len(keys)` covers all foreign keys at once. For the others compute the next state, and add 1 only if it is below m.",
    ],
    proof="Call a sequence closed if it does not contain the code. For a closed sequence let its state be the length of the longest ending that is a beginning of the code, which is at most m − 1. After one more key x, every ending that is a beginning of the code consists of a shorter such ending plus x. All these shorter ones are borders of the present state, so the next state depends only on the state and x. The sequence stops being closed exactly when the next state is m. So the number of closed sequences by state after n keys is the start vector times the n-th power of the table. All keys outside the code lead to state 0, so c − |keys| of them can be counted together. Each of the c^n sequences is either closed or opens the door at least once.",
    complexity="O(m³ log n) time and O(m²) memory. For m = 25 that is about 60 squarings with 15,625 products each. The counts satisfy a recurrence of order m, so O(m² log n) is possible too.",
    failure="Going back to state 0 after a wrong key. For the code 1 1 2 and the keys 1 1 1 2, the third key keeps two matching keys, not zero.",
    transfer_q="There are two valid codes, and none is contained in the other. What does a state have to describe now, and how many states can there be?",
)


def gen_e18(rng, i):
    big = i >= 11
    n = 250 if big else rng.randint(1, 8)
    d = 300 if big else rng.randint(1, 9)
    top = 10 ** 9 if big else [4, 7, 12][i % 3]
    rows = []
    for _ in range(n):
        l, r = sorted((rng.randint(1, d), rng.randint(1, d)))
        rows.append(f"{l} {r} {rng.randint(0, top)} {rng.randint(0, 5 * top if not big else top)}\n")
    xs = [rng.randint(0, 9 if not big else (10 ** 9 if rng.random() < 0.5 else 5)) for _ in range(d)]
    return f"{n} {d}\n" + "".join(rows) + " ".join(map(str, xs)) + "\n"


exercise(
    id="B10-E18", slot="checkpoint", title="Offers with an expiry date", family="b10-dated-offers", skill="hull-optimization", level=2590, minutes=75,
    statement="""
    A bakery buys flour every day. Suppliers have sent `n` offers. Offer `i` is valid from day `l_i` to day `r_i`, both included. On such a day, `x` sacks cost `m_i · x + b_i` euros in total, where `b_i` is the price for delivery.

    The bakery plans `D` days. On day `t` it needs `x_t` sacks and accepts exactly one valid offer. Even on a day with `x_t = 0` it has to accept one and pay for the delivery.

    Find the lowest price for each day.
    """,
    input="First line `n` and `D`. Then `n` lines `l_i r_i m_i b_i`. Last line `x_1 … x_D`.",
    output="`D` lines: the lowest price for days 1 to D, or `-1` for a day without a valid offer.",
    constraints="1 ≤ n, D ≤ 10^5, 1 ≤ l_i ≤ r_i ≤ D, 0 ≤ m_i, b_i, x_t ≤ 10^9",
    samples=["4 6\n1 3 5 0\n2 5 2 6\n3 3 0 7\n5 5 9 1\n2 3 2 0 1 4\n"],
    tests=["1 1\n1 1 3 4\n0\n", "1 3\n2 2 1 1\n5 5 5\n", "3 2\n1 2 4 9\n1 2 4 3\n1 1 4 1\n0 2\n", "2 4\n1 4 1000000000 1000000000\n2 3 999999999 1000000000\n1000000000 1000000000 0 1\n",
           "5 5\n1 5 5 0\n1 5 3 5\n1 5 2 6\n1 5 1 14\n1 5 0 40\n1 2 3 9 50\n"],
    gen=gen_e18, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, days = data[0], data[1]
        offers = [tuple(data[2 + 4 * i:6 + 4 * i]) for i in range(n)]
        offers.sort(key=lambda o: (-o[2], o[3]))
        size = 1
        while size < days:
            size *= 2
        slopes = [[] for _ in range(2 * size)]
        fees = [[] for _ in range(2 * size)]
        for l, r, m, b in offers:
            lo, hi = l - 1 + size, r + size
            while lo < hi:
                blocks = []
                if lo & 1:
                    blocks.append(lo)
                    lo += 1
                if hi & 1:
                    hi -= 1
                    blocks.append(hi)
                for v in blocks:
                    ms, bs = slopes[v], fees[v]
                    if ms and ms[-1] == m:
                        continue
                    while len(ms) >= 2 and (b - bs[-2]) * (ms[-2] - ms[-1]) <= (bs[-1] - bs[-2]) * (ms[-2] - m):
                        ms.pop()
                        bs.pop()
                    ms.append(m)
                    bs.append(b)
                lo //= 2
                hi //= 2
        need = data[2 + 4 * n:]
        front = [0] * (2 * size)
        answer = [-1] * days
        for t in sorted(range(days), key=need.__getitem__):
            x = need[t]
            v = t + size
            best = -1
            while v:
                ms = slopes[v]
                if ms:
                    bs, j = fees[v], front[v]
                    price = ms[j] * x + bs[j]
                    while j + 1 < len(ms):
                        other = ms[j + 1] * x + bs[j + 1]
                        if other > price:
                            break
                        price = other
                        j += 1
                    front[v] = j
                    if best < 0 or price < best:
                        best = price
                v //= 2
            answer[t] = best
        print("\\n".join(map(str, answer)))

    main()
    """,
    oracle="""
    n, days = map(int, input().split())
    offers = [tuple(map(int, input().split())) for _ in range(n)]
    for t, x in enumerate(map(int, input().split()), 1):
        print(min((m * x + b for l, r, m, b in offers if l <= t <= r), default=-1))
    """,
    wrong=[("ignores the dates", """
    n, days = map(int, input().split())
    offers = [tuple(map(int, input().split())) for _ in range(n)]
    for x in map(int, input().split()):
        print(min(m * x + b for l, r, m, b in offers))
    """), ("takes the valid offer with the lowest price per sack", """
    n, days = map(int, input().split())
    offers = [tuple(map(int, input().split())) for _ in range(n)]
    for t, x in enumerate(map(int, input().split()), 1):
        valid = [(m, b) for l, r, m, b in offers if l <= t <= r]
        print(min(valid)[0] * x + min(valid)[1] if valid else -1)
    """), ("throws an offer away for good when others beat it, although they expire earlier", """
    n, days = map(int, input().split())
    offers = sorted((tuple(map(int, input().split())) for _ in range(n)), key=lambda o: (-o[2], o[3]))
    hull = []
    for l, r, m, b in offers:
        if hull and hull[-1][2] == m:
            continue
        while len(hull) >= 2 and (b - hull[-2][3]) * (hull[-2][2] - hull[-1][2]) <= (hull[-1][3] - hull[-2][3]) * (hull[-2][2] - m):
            hull.pop()
        hull.append((l, r, m, b))
    for t, x in enumerate(map(int, input().split()), 1):
        print(min((m * x + b for l, r, m, b in hull if l <= t <= r), default=-1))
    """)],
    hints=[
        "Solve two easier tasks first. What if all offers were valid on all days? What if no price per sack mattered, only the fee?",
        "Offer A beats offer B for every number of sacks, but A is valid only on day 3. May you delete B? So a deletion is only allowed inside a set of days for which both are valid.",
        "Each period of validity can be cut into a few standard blocks of days. Inside one block every stored offer is valid on every day.",
        "Give every block of a segment tree over the days its own lower envelope of lines. Day t asks the log₂ D blocks that contain it.",
        "Sort the offers once by falling m, then insert them in this order into their blocks, so that each block receives its lines sorted. Treat the days in order of growing x. Then the best line in each block only moves to the right, and a pointer per block is enough.",
        "At a block: `while the next line is not more expensive at x: move the pointer`. The minimum over all blocks from the leaf to the root is the day's price.",
    ],
    proof="The blocks of an offer are disjoint and cover exactly its valid days. So the offers stored in the blocks above leaf t are exactly the offers valid on day t, and the minimum over these blocks is the right price. Within a block, a line is removed only if it is nowhere strictly lowest among the lines of the same block, and all of these are valid on the same days. So the minimum of the block is unchanged for each of its days. Lines arrive with falling slope because the offers are sorted before they are distributed. The days are treated in order of growing x, and along an envelope the lowest line moves towards smaller slopes as x grows. So a pointer that skipped a line never needs it again. If no block above t holds a line, no offer is valid and −1 is printed.",
    complexity="O((n + D) log D) after sorting, since each line is inserted into O(log D) blocks, removed at most once per block, and each pointer only moves forward. Memory O(n log D). Prices reach 10^18 + 10^9.",
    failure="Building one envelope for all offers. A line that is useless today may be the only valid one tomorrow.",
    transfer_q="The offers are not known in advance: on each day some arrive with their end date, and the price of that day is due at once. Which parts of the solution can stay?",
)

from authoring import exercise


def _row(values):
    return " ".join(map(str, values))


def _gen_outage(rng, i):
    if i >= 11:
        a = [rng.randint(0, 99) if rng.random() < 0.97 else -1 for _ in range(1500)]
        return f"1500 30\n{_row(a)}\n"
    n = rng.randint(1, 9)
    a = [-1 if rng.random() < 0.2 else rng.randint(0, 5) for _ in range(n)]
    return f"{n} {rng.randint(1, max(1, n // 2 + 1))}\n{_row(a)}\n"


exercise(
    id="B04-E13", slot="checkpoint", title="Planned outage", family="circular-shutdown", skill="fixed-window", level=1260, minutes=20,
    statement="""
    A service repeats the same pattern of traffic every cycle of `n` hours, numbered 1 to `n`. After hour `n` comes hour 1 again. An update needs the service to be off for `k` hours without a break. It may start at any hour and may run past hour `n` into the next cycle.

    Some hours are protected: the service must stay on. They are marked with −1. For every other hour you know how many users would be affected.

    Choose the start hour that affects the fewest users in total. If several are equally good, choose the smallest start hour.
    """,
    input="First line: `n k`. Second line: `n` integers, each −1 or the number of affected users.",
    output="The start hour and the total number of affected users, or `-1` if no start hour is allowed.",
    constraints="1 ≤ k ≤ n ≤ 200,000, −1 ≤ value ≤ 10^9",
    samples=["6 3\n2 9 -1 4 1 3\n", "3 2\n-1 5 -1\n"],
    tests=["1 1\n0\n", "1 1\n-1\n", "4 4\n1 2 3 4\n", "5 2\n3 3 3 3 3\n", "5 3\n0 9 9 9 0\n", "6 2\n0 -1 0 0 -1 0\n", "7 3\n1 5 5 5 5 1 1\n", "4 4\n0 0 -1 0\n"],
    gen=_gen_outage, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n, k = data[:2]
    a = data[2:2 + n]
    total = sum(x for x in a[:k] if x >= 0)
    blocked = sum(x < 0 for x in a[:k])
    best = None
    for start in range(n):
        if blocked == 0 and (best is None or total < best[1]):
            best = (start + 1, total)
        gone, new = a[start], a[(start + k) % n]
        if gone < 0:
            blocked -= 1
        else:
            total -= gone
        if new < 0:
            blocked += 1
        else:
            total += new
    print(-1 if best is None else f"{best[0]} {best[1]}")
    """,
    oracle="""
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    twice = a + a
    options = []
    for s in range(n):
        part = twice[s:s + k]
        if min(part) >= 0:
            options.append((sum(part), s + 1))
    if options:
        cost, s = min(options)
        print(s, cost)
    else:
        print(-1)
    """,
    wrong=[("never runs past the end of the cycle", """
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    options = [(sum(a[s:s + k]), s + 1) for s in range(n - k + 1) if min(a[s:s + k]) >= 0]
    if options:
        cost, s = min(options)
        print(s, cost)
    else:
        print(-1)
    """), ("treats a protected hour as one user fewer", """
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    b = a + a
    cost, s = min((sum(b[s:s + k]), s + 1) for s in range(n))
    print(s, cost)
    """), ("prefers the later start on a tie", """
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    b = a + a
    options = [(sum(b[s:s + k]), -s) for s in range(n) if min(b[s:s + k]) >= 0]
    if options:
        cost, s = min(options)
        print(1 - s, cost)
    else:
        print(-1)
    """)],
    hints=[
        "How many different start hours are there? Do starts near hour n count as well?",
        "Take n = 5, k = 3 and the values 0 9 9 9 0. Write down the hours covered by a start at hour 3, at hour 4 and at hour 5, and their totals.",
        "The outage has a fixed length. From one start hour to the next, exactly one hour leaves and one joins, also across the end of the cycle.",
        "Two running numbers: the total of affected users, and how many protected hours are inside. Positions wrap with `% n`.",
        "Prepare the first k hours. For each start: record it if no protected hour is inside and the total is strictly better. Then remove `a[start]` and add `a[(start + k) % n]`.",
        "Keep −1 out of the total: a protected hour changes `blocked`, every other hour changes `total`.",
    ],
    proof="""
    Start hours 1 to n describe every possible outage, because the pattern repeats. The outage from start s covers the hours s, s + 1, …, s + k − 1 modulo n. Moving to s + 1 removes hour s and adds hour s + k modulo n, so both running numbers stay exact.

    A start is legal exactly when no protected hour is inside. The best is replaced only by a strictly smaller total and starts are visited in increasing order, so ties keep the smallest start hour.
    """,
    complexity="O(n) time and O(1) memory beyond the input.",
    failure="Checking only n − k + 1 starts. Outages that cross the end of the cycle are then never considered.",
    transfer_q="The update can be split into two separate outages of k hours each. What do you need to know about every position to find the best pair?",
)


def _gen_overload(rng, i):
    n = rng.randint(1, 7) if i < 11 else 250
    span = 10 if i < 11 else 10**9
    rows = []
    for _ in range(n):
        s = rng.randint(0, span - 1)
        rows.append(f"{s} {rng.randint(s + 1, span)} {rng.randint(1, 5)}")
    cap = rng.randint(3, 10) if i < 11 else 330
    return "\n".join([f"{n} {cap}", *rows]) + "\n"


exercise(
    id="B04-E14", slot="checkpoint", title="When the fuse blows", family="first-overload", skill="intervals", level=1300, minutes=22,
    statement="""
    A workshop has `n` machines on one fuse. Machine `i` is switched on at second `s`, switched off at second `e`, and draws `w` units of power in between. At second `e` it no longer draws anything. A machine that stops at the same second in which another one starts does not add to it.

    The fuse holds `C` units. It blows at the first second at which the running machines together draw **more** than `C`. Find that second.
    """,
    input="First line: `n C`. Then `n` lines `s e w`.",
    output="The first second with too much power drawn, or `-1` if the fuse holds.",
    constraints="1 ≤ n ≤ 100,000, 1 ≤ C ≤ 10^14, 0 ≤ s < e ≤ 10^9, 1 ≤ w ≤ 10^9",
    samples=["4 5\n6 9 3\n1 4 2\n3 7 3\n4 8 1\n", "2 4\n0 5 4\n5 9 4\n"],
    tests=["1 1\n0 1 2\n", "1 2\n0 1 2\n", "3 6\n2 8 2\n2 8 2\n2 8 3\n", "4 3\n0 2 3\n2 4 3\n4 6 3\n5 7 1\n", "2 1999999999\n0 1000000000 1000000000\n999999999 1000000000 1000000000\n", "3 4\n7 9 5\n3 4 2\n3 5 3\n"],
    gen=_gen_overload, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.buffer.read().split()))
    n, cap = data[:2]
    events = []
    for i in range(2, 2 + 3 * n, 3):
        s, e, w = data[i:i + 3]
        events.append((s, w))
        events.append((e, -w))
    events.sort()
    load = 0
    answer = -1
    for time, change in events:
        load += change
        if load > cap:
            answer = time
            break
    print(answer)
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, cap = data[:2]
    jobs = [tuple(data[2 + 3 * i:5 + 3 * i]) for i in range(n)]
    late = [s for s, _, _ in jobs if sum(w for a, b, w in jobs if a <= s < b) > cap]
    print(min(late) if late else -1)
    """,
    wrong=[("starts are handled before stops in the same second", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, cap = data[:2]
    ev = []
    for i in range(2, 2 + 3 * n, 3):
        s, e, w = data[i:i + 3]
        ev += [(s, 0, w), (e, 1, -w)]
    load, ans = 0, -1
    for t, _, c in sorted(ev):
        load += c
        if load > cap:
            ans = t
            break
    print(ans)
    """), ("the fuse blows at exactly C", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, cap = data[:2]
    ev = []
    for i in range(2, 2 + 3 * n, 3):
        s, e, w = data[i:i + 3]
        ev += [(s, w), (e, -w)]
    load, ans = 0, -1
    for t, c in sorted(ev):
        load += c
        if load >= cap:
            ans = t
            break
    print(ans)
    """), ("machines never switch off", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, cap = data[:2]
    jobs = sorted(tuple(data[2 + 3 * i:5 + 3 * i]) for i in range(n))
    load, ans = 0, -1
    for s, e, w in jobs:
        load += w
        if load > cap:
            ans = s
            break
    print(ans)
    """)],
    hints=[
        "At which seconds can the power draw change at all? Between them nothing happens.",
        "Two machines of 4 units, one from 0 to 5, one from 5 to 9, and a fuse of 4. The answer is −1. What order of updates at second 5 gives that?",
        "The load after all changes up to second t is the sum of the machines that run at second t.",
        "A list of changes (time, amount), sorted by time. Two entries per machine instead of one slot per second.",
        "Add +w at s and −w at e. Sort so that, at equal times, the negative changes come first. Add up the changes and stop at the first load above C.",
        "In Python, tuples `(time, change)` already sort negative changes first. The test is `if load > cap`.",
    ],
    proof="""
    The draw changes only at start and stop seconds. Before the changes of second t are applied, load equals the draw just before t. The negative changes of second t come first and can only lower it, then the positive ones raise it step by step to the draw at second t. So a partial load above C while adding positives implies that the full draw at t is also above C, and if the full draw is above C, the last positive change reveals it.

    Times are visited in increasing order, so the first such time is the answer.
    """,
    complexity="O(n log n) time for sorting 2n changes, O(n) memory.",
    failure="Handling a start before a stop in the same second. That creates an overload that never exists.",
    transfer_q="Now a machine still draws power during its last second `e`. Which single detail of the ordering changes?",
)


def _gen_lockers(rng, i):
    n = rng.randint(1, 9) if i < 11 else 300
    p = list(range(1, n + 1))
    rng.shuffle(p)
    return f"{n}\n{_row(p)}\n{_row(rng.randint(1, 9 if i < 11 else 10**9) for _ in range(n))}\n"


exercise(
    id="B04-E15", slot="checkpoint", title="Lost locker keys", family="b04-locker-keys", skill="permutation-cycles", level=1320, minutes=20,
    statement="""
    A gym has `n` locked lockers and one key for each. By accident, every key was locked inside some locker, one key per locker. Locker `i` contains the key of locker `p[i]`.

    A technician can drill locker `i` open for `c[i]` euros. Any locker you hold the key for can be opened for free, and then you can take the key inside it. What is the smallest total cost to open every locker?
    """,
    input="First line: `n`. Second line: `p[1] … p[n]`, each number from 1 to `n` exactly once. Third line: `c[1] … c[n]`.",
    output="The smallest total cost.",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ c[i] ≤ 10^9",
    samples=["5\n2 1 4 5 3\n7 3 9 4 6\n"],
    tests=["1\n1\n8\n", "3\n1 2 3\n4 5 6\n", "4\n2 3 4 1\n9 8 7 6\n", "4\n2 3 4 1\n1 8 7 6\n", "6\n4 5 6 1 2 3\n5 5 5 5 5 5\n", "2\n2 1\n1000000000 999999999\n", "6\n3 1 2 6 4 5\n2 9 9 9 9 1\n"],
    gen=_gen_lockers, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    key = [x - 1 for x in data[1:1 + n]]
    cost = data[1 + n:1 + 2 * n]
    opened = [False] * n
    total = 0
    for start in range(n):
        if opened[start]:
            continue
        cheapest = cost[start]
        spot = start
        while not opened[spot]:
            opened[spot] = True
            cheapest = min(cheapest, cost[spot])
            spot = key[spot]
        total += cheapest
    print(total)
    """,
    oracle="""
    n = int(input())
    key = [int(x) - 1 for x in input().split()]
    cost = list(map(int, input().split()))
    if n <= 10:
        best = None
        for plan in range(1, 1 << n):
            opened = {i for i in range(n) if plan >> i & 1}
            price = sum(cost[i] for i in opened)
            grew = True
            while grew:
                more = {key[i] for i in opened} - opened
                opened |= more
                grew = bool(more)
            if len(opened) == n and (best is None or price < best):
                best = price
        print(best)
    else:
        label = list(range(n))
        low = cost[:]
        changed = True
        while changed:
            changed = False
            for i in range(n):
                j = key[i]
                a, b = min(label[i], label[j]), min(low[i], low[j])
                if (label[i], low[i]) != (a, b) or (label[j], low[j]) != (a, b):
                    label[i] = label[j] = a
                    low[i] = low[j] = b
                    changed = True
        print(sum(dict(zip(label, low)).values()))
    """,
    wrong=[("drills the first locker found instead of the cheapest one", """
    n = int(input())
    key = [int(x) - 1 for x in input().split()]
    cost = list(map(int, input().split()))
    seen = [False] * n
    total = 0
    for i in range(n):
        if not seen[i]:
            total += cost[i]
            while not seen[i]:
                seen[i] = True
                i = key[i]
    print(total)
    """), ("drills one locker and hopes", """
    n = int(input())
    input()
    print(min(map(int, input().split())))
    """), ("drills only lockers that contain their own key", """
    n = int(input())
    key = [int(x) - 1 for x in input().split()]
    cost = list(map(int, input().split()))
    own = sum(c for i, c in enumerate(cost) if key[i] == i)
    rest = [c for i, c in enumerate(cost) if key[i] != i]
    print(own + (min(rest) if rest else 0))
    """)],
    hints=[
        "Drill one locker and follow the keys. Which lockers end up open?",
        "p = 2 1 4 5 3. Drilling locker 1 opens 1 and 2 and nothing else. How many separate groups are there?",
        "The arrows i → p[i] form closed loops. Drilling any locker of a loop opens the whole loop and no other loop.",
        "A list of marks is enough. Follow the arrows and remember the smallest cost on the way.",
        "For each locker that is not marked: walk its loop, mark everything, keep the minimum cost, add it to the total.",
        "Inside the walk: `cheapest = min(cheapest, cost[spot])`, then `spot = key[spot]`.",
    ],
    proof="""
    Every key is in exactly one locker, so p is a permutation and its arrows form disjoint closed loops. Opening a locker gives the key to the next locker of the same loop, so one drilled locker opens its whole loop. It never gives a key to another loop.

    So at least one locker must be drilled in every loop, which costs at least the loop's minimum, and drilling exactly the cheapest locker of each loop is enough. The sum of the minima is optimal.
    """,
    complexity="O(n) time and memory. Every locker is visited once.",
    failure="Paying for the first locker you meet in each group. The group can be opened from any of its lockers, so take the cheapest.",
    transfer_q="Some keys are lost, so some lockers contain no key at all. Which lockers must be drilled now, whatever they cost?",
)


def _gen_peak(rng, i):
    if i >= 10:
        return f"1500\n{_row(rng.randint(1, 60) for _ in range(1500))}\n"
    n = rng.randint(1, 10)
    return f"{n}\n{_row(rng.randint(1, 5) for _ in range(n))}\n"


exercise(
    id="B04-E16", slot="checkpoint", title="Finishing on a high", family="ends-on-peak", skill="monotonic-stack", level=1370, minutes=22,
    statement="""
    A runner logs one score per day for `n` days. The coach looks at every possible period of one or more days in a row. A period **finishes on a high** if no day in it has a higher score than its last day.

    How many periods finish on a high? Every single day is a period of its own and counts.
    """,
    input="First line: `n`. Second line: `n` scores.",
    output="The number of periods, as one integer.",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ score ≤ 10^9",
    samples=["4\n2 1 2 3\n", "3\n5 5 5\n"],
    tests=["1\n9\n", "5\n1 2 3 4 5\n", "5\n5 4 3 2 1\n", "6\n3 1 2 3 1 4\n", "6\n1 1000000000 1 1000000000 1 1\n", "7\n4 2 4 2 4 2 5\n"],
    gen=_gen_peak, n=11,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    score = data[1:1 + n]
    higher = []
    total = 0
    for i, x in enumerate(score):
        while higher and score[higher[-1]] <= x:
            higher.pop()
        nearest = higher[-1] if higher else -1
        total += i - nearest
        higher.append(i)
    print(total)
    """,
    oracle="""
    n = int(input())
    a = list(map(int, input().split()))
    count = 0
    for i in range(n):
        top = 0
        for j in range(i, n):
            top = max(top, a[j])
            count += a[j] == top
    print(count)
    """,
    wrong=[("an equal earlier score ends the period", """
    n = int(input())
    a = list(map(int, input().split()))
    st, total = [], 0
    for i, x in enumerate(a):
        while st and a[st[-1]] < x:
            st.pop()
        total += i - (st[-1] if st else -1)
        st.append(i)
    print(total)
    """), ("only rising periods", """
    n = int(input())
    a = list(map(int, input().split()))
    total = run = 0
    for i, x in enumerate(a):
        run = run + 1 if i and a[i - 1] <= x else 1
        total += run
    print(total)
    """), ("forgets single days", """
    n = int(input())
    a = list(map(int, input().split()))
    print(sum(a[j] >= max(a[i:j + 1]) for j in range(n) for i in range(j)))
    """)],
    hints=[
        "Fix the last day of the period. Which first days are allowed?",
        "Scores 2 1 2 3. Periods ending on the third day can start on day 3, 2 or 1, so that day contributes 3.",
        "For last day j, the first day may be anything after the nearest earlier day with a strictly higher score. The contribution is a distance.",
        "Keep a stack of days whose scores strictly fall from bottom to top. Days with a score not higher than today's can never be a barrier again.",
        "For each day: pop while the top is at most today's score. The top is now the nearest higher day, or there is none. Add the distance and push today.",
        "`nearest = higher[-1] if higher else -1`, and `total += i - nearest`.",
    ],
    proof="""
    Fix the last day j. A period starting at i finishes on a high exactly when no day from i to j is higher than day j, which means i lies after the nearest earlier day h with a strictly higher score. There are j − h such starts, with h = −1 if no such day exists. Summing over j counts each period once, by its last day.

    When day j arrives, days with a score of at most a[j] are popped. A popped day can never be the nearest higher day later, because day j is closer and at least as high. So the top of the stack is h.
    """,
    complexity="O(n) time, as each day is pushed once and popped at most once. O(n) memory. The answer can reach n(n + 1)/2, about 2·10^10.",
    failure="Popping only strictly lower scores. An equal earlier day then acts as a barrier although the statement allows equality.",
    transfer_q="Count the periods in which the first day *and* the last day are both at least as high as everything between them.",
)


def _gen_weather(rng, i):
    r, s = rng.randint(0, 9), rng.randint(0, 9)
    if r + s == 0:
        s = 3
    if i >= 10:
        r, s = rng.randint(14, 20), rng.randint(2, 20)
    return f"{r} {s} {rng.randint(1, 5 if i % 3 else 10)}\n"


exercise(
    id="B04-E17", slot="checkpoint", title="Weather for the film", family="b04-exact-longest-run", skill="constructive-reasoning", level=1380, minutes=25,
    statement="""
    A film script needs a season with exactly `r` rainy days and exactly `s` sunny days. The director also wants the longest stretch of equal weather to last **exactly** `m` days. A stretch is a group of days in a row that all have the same weather.

    Write such a season as a string of `R` and `S`. If several seasons work, print any of them. If none works, print `IMPOSSIBLE`.
    """,
    input="Three integers `r s m` on one line.",
    output="A string with `r` letters `R` and `s` letters `S`, or `IMPOSSIBLE`.",
    constraints="0 ≤ r, s ≤ 1000, r + s ≥ 1, 1 ≤ m ≤ 1000",
    samples=["5 2 3\n", "7 1 3\n"],
    tests=["1 0 1\n", "0 4 4\n", "0 4 3\n", "3 3 1\n", "4 3 1\n", "5 3 1\n", "8 2 3\n", "9 2 3\n", "2 2 3\n", "6 6 6\n", "10 1 5\n", "2 9 4\n"],
    gen=_gen_weather, n=12,
    checker="""
    def check(inp, out, expected):
        r, s, m = map(int, inp.split())
        words = out.split()
        if len(words) != 1:
            return False
        line = words[0]
        if expected.split() == ["IMPOSSIBLE"] or line == "IMPOSSIBLE":
            return expected.split() == [line]
        if line.count("R") != r or line.count("S") != s or len(line) != r + s:
            return False
        longest = run = 0
        for i, ch in enumerate(line):
            run = run + 1 if i and line[i - 1] == ch else 1
            longest = max(longest, run)
        return longest == m
    """,
    solution="""
    r, s, m = map(int, input().split())
    many, few = max(r, s), min(r, s)
    big, small = ("R", "S") if r >= s else ("S", "R")
    if many < m or many > (few + 1) * m:
        print("IMPOSSIBLE")
    else:
        blocks = [m] * (many // m)
        if many % m:
            blocks.append(many % m)
        g = len(blocks)
        gaps = [few // g + (i < few % g) for i in range(g)]
        print("".join(big * b + small * q for b, q in zip(blocks, gaps)))
    """,
    oracle="""
    import sys
    from functools import lru_cache
    r, s, m = map(int, input().split())

    @lru_cache(None)
    def finish(r, s, last, run, hit):
        if r == 0 and s == 0:
            return "" if hit else None
        for ch, left in (("S", s), ("R", r)):
            if left == 0:
                continue
            now = run + 1 if ch == last else 1
            if now > m:
                continue
            rest = finish(r - (ch == "R"), s - (ch == "S"), ch, now, hit or now == m)
            if rest is not None:
                return ch + rest
        return None

    print(finish(r, s, "", 0, False) or "IMPOSSIBLE")
    """,
    wrong=[("keeps stretches at most m but never checks that m is reached", """
    r, s, m = map(int, input().split())
    many, few = max(r, s), min(r, s)
    big, small = ("R", "S") if r >= s else ("S", "R")
    if many > (few + 1) * m:
        print("IMPOSSIBLE")
    else:
        g = max(1, -(-many // m))
        a = [many // g + (i < many % g) for i in range(g)]
        b = [few // g + (i < few % g) for i in range(g)]
        print("".join(big * x + small * y for x, y in zip(a, b)))
    """), ("thinks each stretch needs its own separator", """
    r, s, m = map(int, input().split())
    many, few = max(r, s), min(r, s)
    big, small = ("R", "S") if r >= s else ("S", "R")
    if many < m or many > max(1, few) * m:
        print("IMPOSSIBLE")
    else:
        blocks = [m] * (many // m) + ([many % m] if many % m else [])
        g = len(blocks)
        gaps = [few // g + (i < few % g) for i in range(g)]
        print("".join(big * b + small * q for b, q in zip(blocks, gaps)))
    """), ("puts all leftover days of the rarer weather at the end", """
    r, s, m = map(int, input().split())
    many, few = max(r, s), min(r, s)
    big, small = ("R", "S") if r >= s else ("S", "R")
    if many < m or many > (few + 1) * m:
        print("IMPOSSIBLE")
    else:
        out = ""
        while many:
            b = min(m, many)
            many -= b
            out += big * b
            if few and many:
                out += small
                few -= 1
        print(out + small * few)
    """)],
    hints=[
        "Which of the two kinds of weather causes trouble? Look at the more frequent one first.",
        "Seven rainy days, one sunny day, m = 3. One sunny day separates the rain into at most two stretches, and 3 + 3 is less than 7.",
        "Two conditions are necessary: the more frequent kind has at least m days, and at most (rarer + 1)·m days. Show that together they are enough.",
        "Two lists of block lengths are enough, one per kind of weather. Cut the frequent kind into blocks of m plus one remainder. Nothing has to be searched.",
        "Make the blocks. Spread the rarer days over the gaps after each block as evenly as possible. Join block, gap, block, gap, …",
        "With g blocks, gap i gets `few // g + (i < few % g)` days. Only the last gap may stay empty. Check why that is safe.",
    ],
    proof="""
    Let x ≥ y be the two counts. Some stretch has length m, so x ≥ m. The y rarer days separate the x days into at most y + 1 stretches of at most m days, so x ≤ (y + 1)·m. Both conditions are necessary.

    Suppose they hold. Cut x into g = ⌈x / m⌉ blocks, the first of length m. Then g ≤ y + 1. Spread y over the g gaps evenly. Because y ≥ g − 1 and the larger shares come first, at most the last gap is empty, so no two blocks join. Each gap has at most ⌈y / g⌉ ≤ m days, because y ≤ x ≤ g·m. The longest stretch is exactly m.
    """,
    complexity="O(r + s) time and memory, the size of the output.",
    failure="Making sure that no stretch exceeds m but never producing one of length m. “Exactly” needs both.",
    transfer_q="Only the longest *rainy* stretch must be exactly m, and sunny stretches are free. How do the conditions change?",
)


def _gen_events(rng, i):
    if i >= 11:
        n, m, top, d = 900, 800, 100000, 700
    else:
        n, m, top, d = rng.randint(1, 8), rng.randint(1, 8), 12, rng.randint(0, 4)
    a = [rng.randint(0, top) for _ in range(n)]
    b = [rng.randint(0, top) for _ in range(m)]
    return f"{n} {m} {d}\n{_row(a)}\n{_row(b)}\n"


exercise(
    id="B04-E18", slot="checkpoint", title="Two clocks, one incident", family="cross-list-near-pairs", skill="two-pointers", level=1330, minutes=20,
    statement="""
    Two servers each kept a log of error times in milliseconds. The logs are not in order. An engineer suspects a common cause and wants to know how often errors on the two servers happened close together.

    A **link** is a pair made of one entry from the first log and one entry from the second log whose times differ by at most `d`. One entry can take part in many links. Count all links.
    """,
    input="First line: `n m d`. Second line: `n` times. Third line: `m` times.",
    output="The number of links.",
    constraints="1 ≤ n, m ≤ 200,000, 0 ≤ d ≤ 10^9, 0 ≤ time ≤ 10^9",
    samples=["4 3 2\n10 3 5 20\n4 11 7\n", "2 2 0\n5 5\n5 5\n"],
    tests=["1 1 0\n3\n4\n", "1 5 1\n5\n3 4 5 6 7\n", "3 3 1000000000\n0 500000000 1000000000\n1000000000 0 7\n", "4 4 1\n1 1 1 1\n2 2 2 2\n", "5 2 3\n1 2 3 4 5\n9 8\n", "3 3 1\n1 4 7\n2 5 8\n"],
    gen=_gen_events, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m, d = data[:3]
    a = sorted(data[3:3 + n])
    b = sorted(data[3 + n:3 + n + m])
    first = after = links = 0
    for t in a:
        while first < m and b[first] < t - d:
            first += 1
        while after < m and b[after] <= t + d:
            after += 1
        links += after - first
    print(links)
    """,
    oracle="""
    n, m, d = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    print(sum(-d <= x - y <= d for x in a for y in b))
    """,
    wrong=[("uses every entry at most once", """
    n, m, d = map(int, input().split())
    a = sorted(map(int, input().split()))
    b = sorted(map(int, input().split()))
    i = j = links = 0
    while i < n and j < m:
        if abs(a[i] - b[j]) <= d:
            links += 1
            i += 1
            j += 1
        elif a[i] < b[j]:
            i += 1
        else:
            j += 1
    print(links)
    """), ("does not sort the logs", """
    n, m, d = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    first = after = links = 0
    for t in a:
        while first < m and b[first] < t - d:
            first += 1
        while after < m and b[after] <= t + d:
            after += 1
        links += max(0, after - first)
    print(links)
    """), ("a difference of exactly d is not close", """
    n, m, d = map(int, input().split())
    a = list(map(int, input().split()))
    b = list(map(int, input().split()))
    print(sum(abs(x - y) < d for x in a for y in b))
    """)],
    hints=[
        "Pick one entry of the first log. Which times in the second log are linked to it?",
        "Entry 5 with d = 2 is linked to every time from 3 to 7. If the second log were sorted, where would those entries be?",
        "In a sorted second log, the partners of each entry form one block. When the entry gets later, both ends of the block move right or stay.",
        "Two positions in the sorted second log: the first partner, and the first entry that is too late.",
        "Sort both logs. For each t in the first: advance `first` past times below t − d, advance `after` past times up to t + d, add the difference.",
        "The inner loops are `while first < m and b[first] < t - d` and `while after < m and b[after] <= t + d`.",
    ],
    proof="""
    In the sorted second log the partners of t are the entries from t − d to t + d. They start at the first entry that is at least t − d and end just before the first entry above t + d. Their number is after − first.

    The first log is processed in increasing order, so t − d and t + d never decrease and both positions only move right. After the loops they stand exactly at the two borders for t. Every link is counted once, at its entry of the first log.
    """,
    complexity="O(n log n + m log m) time for sorting and O(n + m) for the walk. O(n + m) memory.",
    failure="Pairing entries off one by one. The task counts links, and one entry can have many.",
    transfer_q="Count only links in which the second server's error came *after* the first one's. Which border changes?",
)


def _gen_crew(rng, i):
    if i >= 11:
        n = 1200
        rows = [f"{rng.randint(0, 3000)} {rng.randint(0, 1)}" for _ in range(n)]
        return "\n".join([f"{n} 400 25", *rows]) + "\n"
    n = rng.randint(1, 9)
    rows = [f"{rng.randint(0, 9)} {rng.randint(0, 1)}" for _ in range(n)]
    return "\n".join([f"{n} {rng.randint(0, 5)} {rng.randint(0, 3)}", *rows]) + "\n"


exercise(
    id="B04-E19", slot="transfer", title="A crew that gets along", family="b04-balanced-crew", skill="variable-window", level=1370, minutes=24,
    statement="""
    A rescue station has `n` volunteers. Each has an experience score, and some are still trainees. A crew works well if the highest and the lowest score in it differ by at most `d`. The rules also allow at most `m` trainees in a crew.

    The station wants the largest crew that satisfies both conditions. You may pick anyone you like, and you may leave anyone out. Print its size.
    """,
    input="First line: `n d m`. Then `n` lines `score t`, where `t` is 1 for a trainee and 0 otherwise.",
    output="The size of the largest allowed crew (0 if nobody can be picked).",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ d ≤ 10^9, 0 ≤ m ≤ n, 0 ≤ score ≤ 10^9",
    samples=["6 3 1\n5 0\n2 1\n4 1\n3 0\n9 0\n4 1\n"],
    tests=["1 0 0\n4 1\n", "1 0 0\n4 0\n", "5 2 1\n1 0\n2 1\n2 1\n2 1\n3 0\n", "4 0 4\n7 1\n7 1\n7 0\n8 0\n", "5 10 0\n1 1\n2 0\n3 1\n4 0\n5 1\n", "6 1 2\n9 0\n1 0\n8 1\n2 1\n9 1\n1 0\n", "3 1000000000 1\n0 1\n1000000000 1\n500000000 0\n"],
    gen=_gen_crew, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.buffer.read().split()))
    n, d, m = data[:3]
    people = sorted(zip(data[3::2], data[4::2]))
    left = trainees = best = 0
    for right in range(n):
        score, trainee = people[right]
        trainees += trainee
        while score - people[left][0] > d:
            trainees -= people[left][1]
            left += 1
        skilled = right - left + 1 - trainees
        best = max(best, skilled + min(m, trainees))
    print(best)
    """,
    oracle="""
    import sys
    from itertools import combinations
    data = list(map(int, sys.stdin.read().split()))
    n, d, m = data[:3]
    p = list(zip(data[3::2], data[4::2]))
    if n <= 9:
        best = 0
        for size in range(1, n + 1):
            for crew in combinations(p, size):
                scores = [s for s, _ in crew]
                if max(scores) - min(scores) <= d and sum(t for _, t in crew) <= m:
                    best = size
        print(best)
    else:
        best = 0
        for low in {s for s, _ in p}:
            flags = [t for s, t in p if low <= s <= low + d]
            best = max(best, flags.count(0) + min(m, flags.count(1)))
        print(best)
    """,
    wrong=[("drops the lowest scores until few enough trainees remain", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, d, m = data[:3]
    p = sorted(zip(data[3::2], data[4::2]))
    left = tr = best = 0
    for right in range(n):
        tr += p[right][1]
        while left <= right and (p[right][0] - p[left][0] > d or tr > m):
            tr -= p[left][1]
            left += 1
        best = max(best, right - left + 1)
    print(best)
    """), ("ignores the order of the scores", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, d, m = data[:3]
    p = list(zip(data[3::2], data[4::2]))
    best = 0
    for i in range(n):
        lo = hi = p[i][0]
        sk = tr = 0
        for s, t in p[i:]:
            lo, hi = min(lo, s), max(hi, s)
            if hi - lo > d:
                break
            tr += t
            sk += 1 - t
            best = max(best, sk + min(m, tr))
    print(best)
    """), ("ignores the limit on trainees", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, d, m = data[:3]
    s = sorted(data[3::2])
    print(max(sum(low <= x <= low + d for x in s) for low in set(s)))
    """)],
    hints=[
        "Does the order of the volunteers in the input matter? What does matter about a crew's scores?",
        "Scores 1, 2, 2, 2, 3 where the three 2s are trainees, d = 2, m = 1. The best crew has 3 people: 1, 3 and one of the trainees.",
        "Fix the allowed range of scores. Then take every skilled person in the range, and as many trainees as the rule allows.",
        "Sort by score. The people in a score range are then neighbours, and two counters describe them.",
        "Move the right end one person at a time. While the score range exceeds d, remove from the left. The size is skilled + min(m, trainees).",
        "Do not shrink because of trainees. The line that decides the size is `best = max(best, skilled + min(m, trainees))`.",
    ],
    proof="""
    Let a best crew have highest score H. All its members have scores from H − d to H. Among the people in this range, a crew can contain every skilled person and at most m trainees, and that choice is allowed. So the best size for H is skilled + min(m, trainees).

    After sorting, the people with scores from H − d to H, up to position right, are the block from left to right. The last person with score H sees the complete range. Extending the block only adds candidates, so taking the maximum over all right ends gives the answer.
    """,
    complexity="O(n log n) time for sorting, then O(n). O(n) memory.",
    failure="Shrinking the block when there are too many trainees. Extra trainees in the middle can be left out without losing the people around them.",
    transfer_q="The rule now demands *at least* m trainees in the crew. Which score ranges are allowed, and what is their best size?",
)


def _gen_tickets(rng, i):
    if i >= 11:
        n, q, top, width = 250, 250, 10**9, 4 * 10**6
    else:
        n, q, top, width = rng.randint(0, 6), rng.randint(1, 6), 22, 5
    rows = []
    for _ in range(n):
        l = rng.randint(1, top)
        rows.append(f"{l} {min(top, l + rng.randint(0, width))}")
    ks = [rng.randint(1, 20 if i < 11 else 10**9) for _ in range(q)]
    return "\n".join([f"{n} {q}", *rows, _row(ks)]) + "\n"


exercise(
    id="B04-E20", slot="transfer", title="The next number in the book", family="kth-free-seat", skill="binary-search", level=1390, minutes=26,
    statement="""
    An invoice book has numbers 1, 2, 3, … without end. Several departments reserved ranges of numbers for themselves. A range `l r` covers every number from `l` to `r`, both included. Departments did not talk to each other, so ranges may overlap.

    All remaining numbers are given out in increasing order to walk-in customers. For each question `k`, print the number that the `k`-th walk-in customer receives.
    """,
    input="First line: `n q`. Then `n` lines `l r`. The last line has `q` integers `k`.",
    output="One number per question, each on its own line.",
    constraints="0 ≤ n ≤ 100,000, 1 ≤ q ≤ 100,000, 1 ≤ l ≤ r ≤ 10^9, 1 ≤ k ≤ 10^9",
    samples=["3 4\n4 6\n9 9\n5 7\n1 3 4 6\n", "0 2\n5 1\n"],
    tests=["1 2\n1 5\n1 2\n", "2 3\n2 3\n4 5\n1 2 3\n", "3 3\n1 10\n2 3\n5 6\n1 2 3\n", "2 4\n3 3\n5 5\n2 3 4 5\n", "1 2\n1000000000 1000000000\n999999999 1000000000\n", "3 5\n6 8\n6 8\n2 2\n1 2 4 5 6\n"],
    gen=_gen_tickets, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.buffer.read().split()))
    n, q = data[:2]
    ranges = sorted(zip(data[2:2 + 2 * n:2], data[3:2 + 2 * n:2]))
    free_before = []
    taken_through = []
    taken = end = 0
    for l, r in ranges:
        if l > end:
            free_before.append(l - 1 - taken)
            taken += r - l + 1
            taken_through.append(taken)
            end = r
        elif r > end:
            taken += r - end
            taken_through[-1] = taken
            end = r
    out = []
    for k in data[2 + 2 * n:2 + 2 * n + q]:
        lo, hi = 0, len(free_before)
        while lo < hi:
            mid = (lo + hi) // 2
            if free_before[mid] >= k:
                hi = mid
            else:
                lo = mid + 1
        out.append(k + (taken_through[lo - 1] if lo else 0))
    print("\\n".join(map(str, out)))
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    ranges = [(data[2 + 2 * i], data[3 + 2 * i]) for i in range(n)]
    cuts = sorted({1, *(l for l, r in ranges), *(r + 1 for l, r in ranges)})
    free = []
    for a, b in zip(cuts, cuts[1:]):
        if not any(l <= a <= r for l, r in ranges):
            free.append((a, b - a))
    free.append((cuts[-1], float("inf")))
    for k in data[2 + 2 * n:]:
        for a, size in free:
            if k <= size:
                print(a + k - 1)
                break
            k -= size
    """,
    wrong=[("counts overlapping reservations twice", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    ranges = sorted((data[2 + 2 * i], data[3 + 2 * i]) for i in range(n))
    for k in data[2 + 2 * n:]:
        x = k
        for l, r in ranges:
            if l <= x:
                x += r - l + 1
        print(x)
    """), ("skips only ranges that start before k itself", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    ranges = sorted((data[2 + 2 * i], data[3 + 2 * i]) for i in range(n))
    for k in data[2 + 2 * n:]:
        end = taken = 0
        for l, r in ranges:
            if l <= k and r > end:
                taken += r - max(end, l - 1)
                end = r
        print(k + taken)
    """)],
    hints=[
        "How far is the k-th free number from k itself? What pushes it to the right?",
        "Ranges 4–6 and 5–7 reserve 4, 5, 6 and 7, so four numbers, not six. The 4th customer gets number 8.",
        "First turn the reservations into separate blocks. For each block, compute how many free numbers come before it. These counts never decrease.",
        "Two sorted lists: free numbers before each block, and reserved numbers up to the end of each block.",
        "For k, find the first block with at least k free numbers before it. All earlier blocks lie before the k-th free number. The answer is k plus everything reserved in them.",
        "The test for halving is `free_before[mid] >= k`. With the border lo, the answer is `k + taken_through[lo - 1]`, or k if lo is 0.",
    ],
    proof="""
    After joining overlaps, the blocks are disjoint and increasing. Block i starts at L and has L − 1 minus (numbers reserved in earlier blocks) free numbers before it. This count never decreases with i. The k-th free number lies behind block i exactly when fewer than k free numbers come before that block. So the blocks in front of it form a first part of the list, and halving finds where that part ends.

    The k-th free number has k free numbers and all reserved numbers of those blocks up to and including itself, so its value is k plus their total size.
    """,
    complexity="O(n log n + q log n) time and O(n) memory. The size of the numbers does not matter.",
    failure="Comparing block starts with k instead of with the number of free places. Each skipped block moves the target and may bring another block into play.",
    transfer_q="The reverse question: given an invoice number that is free, which walk-in customer received it?",
)


def _gen_twins(rng, i):
    n = rng.randint(2, 6) if i < 11 else 40
    titles = [f"b{j}" for j in range(1, n)]
    row = titles + [rng.choice(titles)]
    goal = row[:]
    rng.shuffle(row)
    rng.shuffle(goal)
    return f"{n}\n{_row(row)}\n{_row(goal)}\n"


exercise(
    id="B04-E21", slot="transfer", title="One title, two copies", family="b04-twin-copy-swaps", skill="permutation-cycles", level=1395, minutes=28,
    statement="""
    A shelf holds `n` books. All titles are different, except that exactly one title appears twice. The two copies look the same, and nobody cares which is which.

    A librarian has the current order and the wanted order. In one step the librarian takes any two books and exchanges their places. What is the smallest number of steps that turns the current order into the wanted order?
    """,
    input="First line: `n`. Second line: `n` titles, the current order. Third line: the wanted order, with the same titles. A title is a word of lowercase letters and digits.",
    output="The smallest number of exchanges.",
    constraints="2 ≤ n ≤ 100,000, each title has at most 10 characters",
    samples=["4\nivy oak ivy elm\nelm ivy ivy oak\n", "3\na b a\na b a\n"],
    tests=["2\nx x\nx x\n", "3\na a b\nb a a\n", "4\na b c a\nb a a c\n", "5\na b c d a\na a b c d\n", "5\nd a c a b\na b a c d\n", "6\na b c d e a\nb a d c a e\n", "6\np q r p s t\nt p q r p s\n"],
    gen=_gen_twins, n=13,
    solution="""
    def loops(goes_to):
        seen = [False] * len(goes_to)
        count = 0
        for spot in range(len(goes_to)):
            if not seen[spot]:
                count += 1
                while not seen[spot]:
                    seen[spot] = True
                    spot = goes_to[spot]
        return count

    n = int(input())
    row = input().split()
    goal = input().split()
    places = {}
    for i, title in enumerate(goal):
        places.setdefault(title, []).append(i)
    best = n
    for turn in (0, 1):
        goes_to = []
        copy = turn
        for title in row:
            spots = places[title]
            if len(spots) == 2:
                goes_to.append(spots[copy])
                copy = 1 - copy
            else:
                goes_to.append(spots[0])
        best = min(best, n - loops(goes_to))
    print(best)
    """,
    oracle="""
    n = int(input())
    row = tuple(input().split())
    goal = tuple(input().split())
    if n <= 6:
        level, seen, steps = {row}, {row}, 0
        while goal not in level:
            nxt = set()
            for state in level:
                for i in range(n):
                    for j in range(i):
                        s = list(state)
                        s[i], s[j] = s[j], s[i]
                        nxt.add(tuple(s))
            level = nxt - seen
            seen |= nxt
            steps += 1
        print(steps)
    else:
        twin = next(t for t in row if row.count(t) == 2)
        results = []
        for flip in (False, True):
            now, want = list(row), list(goal)
            now[now.index(twin)] = "copy one"
            spots = [i for i, t in enumerate(want) if t == twin]
            want[spots[flip]] = "copy one"
            steps = 0
            for i in range(n):
                if now[i] != want[i]:
                    j = now.index(want[i])
                    now[i], now[j] = now[j], now[i]
                    steps += 1
            results.append(steps)
        print(min(results))
    """,
    wrong=[("sends the first copy to the first place without trying the other way", """
    n = int(input())
    row = input().split()
    goal = input().split()
    places = {}
    for i, t in enumerate(goal):
        places.setdefault(t, []).append(i)
    go = [places[t].pop(0) for t in row]
    seen, loops = [False] * n, 0
    for i in range(n):
        if not seen[i]:
            loops += 1
            while not seen[i]:
                seen[i] = True
                i = go[i]
    print(n - loops)
    """), ("counts half of the misplaced books", """
    n = int(input())
    row = input().split()
    goal = input().split()
    print((sum(a != b for a, b in zip(row, goal)) + 1) // 2)
    """), ("fills the shelf from the left with the first suitable book", """
    n = int(input())
    row = input().split()
    goal = input().split()
    steps = 0
    for i in range(n):
        if row[i] != goal[i]:
            j = row.index(goal[i], i)
            row[i], row[j] = row[j], row[i]
            steps += 1
    print(steps)
    """)],
    hints=[
        "First imagine that all titles are different. What do you know about the fewest exchanges then?",
        "Current a b c a, wanted b a a c. Decide which copy goes to which place, in both ways, and count the steps for each.",
        "Once you fix which copy goes where, every book has one target place. The fewest exchanges are n minus the number of closed loops.",
        "A dictionary from title to its places in the wanted order. Only one title has two places.",
        "Build the target list twice: first copy to the first place, and first copy to the second place. Count loops for both and take the smaller number of steps.",
        "While reading the current order, let `copy` alternate between 0 and 1 for the double title, starting at 0 in one attempt and at 1 in the other.",
    ],
    proof="""
    Any sequence of exchanges carries each physical copy to one of the two wanted places, so it realises one of exactly two assignments. For a fixed assignment every book has a single target, and the smallest number of exchanges is n minus the number of closed loops: an exchange raises the number of loops by at most one, and the finished shelf has n loops.

    The best plan is the better of the two assignments, so computing both and taking the minimum is optimal.
    """,
    complexity="O(n) expected time with a dictionary, O(n) memory. The two attempts only double the work.",
    failure="Fixing the assignment of the two copies by reading order. The other assignment can save one step.",
    transfer_q="Now three copies of one title exist. How many assignments are there? What happens to this method when many titles are repeated?",
)


def _gen_snow(rng, i):
    if i >= 11:
        return f"1500\n{_row(rng.randint(1, 10**9) for _ in range(1500))}\n"
    n = rng.randint(1, 10)
    top = 4 if i % 2 else 9
    return f"{n}\n{_row(rng.randint(1, top) for _ in range(n))}\n"


exercise(
    id="B04-E22", slot="reserve", title="Snowballs on a slope", family="snowball-absorb", skill="monotonic-stack", level=1280, minutes=20,
    statement="""
    Snowballs roll down a slope one after another and come to rest in a line against a wall. Each new ball arrives at the open end of the line. If the last ball in the line is **not larger** than the arriving ball, the arriving ball swallows it, grows by its size, and rolls on to the next one. It stops behind the first ball that is larger than it is now, or at the wall.

    Given the sizes in order of arrival, print the final line, starting at the wall.
    """,
    input="First line: `n`. Second line: `n` sizes in order of arrival.",
    output="The sizes of the resting balls from the wall outwards, separated by spaces.",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ size ≤ 10^9",
    samples=["5\n9 4 2 3 1\n", "4\n1 1 2 4\n"],
    tests=["1\n6\n", "4\n5 4 3 2\n", "4\n5 4 3 3\n", "3\n10 6 6\n", "5\n8 4 2 1 1\n", "6\n7 3 5 2 2 9\n", "3\n1000000000 1000000000 1000000000\n"],
    gen=_gen_snow, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.read().split()))
    line = []
    for size in data[1:1 + data[0]]:
        while line and line[-1] <= size:
            size += line.pop()
        line.append(size)
    print(*line)
    """,
    oracle="""
    n = int(input())
    a = list(map(int, input().split()))
    total = [0]
    for x in a:
        total.append(total[-1] + x)
    starts = []
    for i in range(n):
        borders = starts + [i]
        k = len(borders) - 1
        while k > 0 and total[borders[k]] - total[borders[k - 1]] <= total[i + 1] - total[borders[k]]:
            k -= 1
        starts = borders[:k + 1]
    ends = starts[1:] + [n]
    print(*[total[e] - total[s] for s, e in zip(starts, ends)])
    """,
    wrong=[("compares with the size at arrival instead of the grown size", """
    n = int(input())
    line = []
    for x in map(int, input().split()):
        size = x
        while line and line[-1] <= x:
            size += line.pop()
        line.append(size)
    print(*line)
    """), ("swallows at most one ball", """
    n = int(input())
    line = []
    for x in map(int, input().split()):
        if line and line[-1] <= x:
            x += line.pop()
        line.append(x)
    print(*line)
    """), ("does not swallow equal balls", """
    n = int(input())
    line = []
    for x in map(int, input().split()):
        while line and line[-1] < x:
            x += line.pop()
        line.append(x)
    print(*line)
    """)],
    hints=[
        "What does the line look like at rest? Compare neighbouring sizes, starting at the wall.",
        "Sizes 1 1 2 4. The second ball becomes 2. The third has size 2, swallows it and becomes 4. What does the fourth do?",
        "At rest, sizes strictly fall from the wall outwards. A new ball only ever meets the outermost ball next.",
        "A list used as a stack: the open end is the top.",
        "For each arriving size: while the top is not larger than the current size, pop it and add it. Then push the result.",
        "The loop is `while line and line[-1] <= size: size += line.pop()`. The comparison uses the grown size each time.",
    ],
    proof="""
    The program follows the rule exactly: the arriving ball meets resting balls from the open end inwards, swallows while the next one is not larger than its current size, and stops otherwise. So the stack equals the line after every arrival.

    It ends because each swallow removes one ball. Every ball is pushed once and can be removed only once, so over all arrivals there are at most n swallows. After each arrival the next ball inwards is strictly larger, so sizes strictly fall towards the open end.
    """,
    complexity="O(n) time over all arrivals and O(n) memory. Sums can reach 2·10^14, so use 64-bit integers in C++ and Rust.",
    failure="Comparing with the original size. A ball that has grown can swallow balls that were too large for it at first.",
    transfer_q="The resting ball now survives a tie and swallows the arriving one. Does the final line still have strictly falling sizes?",
)


def _gen_cameras(rng, i):
    n = rng.randint(1, 8) if i < 11 else 180
    top = 14 if i < 11 else 2000
    rows = []
    for _ in range(n):
        s = rng.randint(0, top - 1)
        rows.append(f"{s} {rng.randint(s + 1, min(top, s + (6 if i < 11 else 60)))}")
    return "\n".join([str(n), *rows]) + "\n"


exercise(
    id="B04-E23", slot="reserve", title="Which camera could go?", family="b04-redundant-camera", skill="intervals", level=1395, minutes=28,
    statement="""
    A museum has `n` cameras. Camera `i` records from second `s` up to, but not including, second `e`. The manager wants to save power and asks about each camera separately: if **only this one** were switched off, would every second that is recorded now still be recorded by some other camera?

    Print the number of cameras for which the answer is yes.
    """,
    input="First line: `n`. Then `n` lines `s e`.",
    output="The number of cameras that could be switched off on their own.",
    constraints="1 ≤ n ≤ 100,000, 0 ≤ s < e ≤ 10^9",
    samples=["4\n0 5\n4 9\n3 6\n12 15\n", "2\n1 4\n1 4\n"],
    tests=["1\n0 1\n", "3\n0 10\n2 3\n9 10\n", "3\n0 4\n4 8\n2 6\n", "3\n0 3\n3 6\n0 6\n", "5\n0 4\n2 6\n4 8\n6 10\n0 10\n", "2\n0 5\n5 9\n", "3\n0 1000000000\n0 500000000\n500000000 1000000000\n"],
    gen=_gen_cameras, n=12,
    solution="""
    import sys

    data = list(map(int, sys.stdin.buffer.read().split()))
    n = data[0]
    cams = list(zip(data[1::2], data[2::2]))
    times = sorted({t for cam in cams for t in cam})
    index = {t: i for i, t in enumerate(times)}
    change = [0] * len(times)
    for s, e in cams:
        change[index[s]] += 1
        change[index[e]] -= 1
    single = [0]
    active = 0
    for i in range(len(times) - 1):
        active += change[i]
        single.append(single[-1] + (active == 1))
    print(sum(single[index[s]] == single[index[e]] for s, e in cams))
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    cams = [(data[1 + 2 * i], data[2 + 2 * i]) for i in range(n)]
    good = 0
    for i, (s, e) in enumerate(cams):
        reach = s
        for a, b in sorted(cams[:i] + cams[i + 1:]):
            if a <= reach:
                reach = max(reach, b)
        good += reach >= e
    print(good)
    """,
    wrong=[("needs one other camera that covers everything alone", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    c = [(data[1 + 2 * i], data[2 + 2 * i]) for i in range(n)]
    print(sum(any(j != i and c[j][0] <= c[i][0] and c[i][1] <= c[j][1] for j in range(n)) for i in range(n)))
    """), ("switches cameras off one after another and keeps them off", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    c = [(data[1 + 2 * i], data[2 + 2 * i]) for i in range(n)]
    gone = 0
    for cam in list(c):
        rest = c[:]
        rest.remove(cam)
        reach = cam[0]
        for a, b in sorted(rest):
            if a <= reach:
                reach = max(reach, b)
        if reach >= cam[1]:
            c = rest
            gone += 1
    print(gone)
    """), ("checks only the first and last second", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    c = [(data[1 + 2 * i], data[2 + 2 * i]) for i in range(n)]
    def seen(t, skip):
        return any(j != skip and a <= t < b for j, (a, b) in enumerate(c))
    print(sum(seen(s, i) and seen(e - 1, i) for i, (s, e) in enumerate(c)))
    """)],
    hints=[
        "When does switching off a camera lose something? Describe such a second by the number of cameras recording it.",
        "Cameras 0–5, 4–9 and 3–6. The middle one, 3–6, is covered by the other two together, although neither covers it alone.",
        "A camera is needed exactly when some second inside its time is recorded by one camera only.",
        "Between two neighbouring start or end times the number of active cameras is constant. Work with these pieces, not with seconds.",
        "Sort all times. Compute the number of active cameras per piece with +1 and −1 changes. Build a running count of pieces with exactly one camera. For each camera compare the count at its start and at its end.",
        "`single[index[s]] == single[index[e]]` means that no piece inside the camera's time depends on it alone.",
    ],
    proof="""
    Switching off camera i loses second t exactly when i records t and nobody else does, which means that t is recorded by exactly one camera and lies inside i's time. So i can go exactly when no such second lies inside its time.

    The number of active cameras changes only at start and end times, so it is constant on each piece between neighbouring times. The running count of pieces with exactly one active camera has the same value at s and at e exactly when no such piece lies inside [s, e).
    """,
    complexity="O(n log n) time for sorting the times, O(n) memory. The length of the recording does not matter.",
    failure="Looking for a single camera that contains the other. Two cameras together can cover a third one.",
    transfer_q="The manager wants to switch off *as many as possible at the same time*. Why does this count not answer that question?",
)


def _gen_limit(rng, i):
    if i >= 11:
        n, m, w, top = 1200, 5, 40, 6000
    else:
        n, m, w, top = rng.randint(1, 12), rng.randint(1, 3), rng.randint(1, 6), 15
    times = sorted(rng.randint(0, top) for _ in range(n))
    return f"{n} {m} {w}\n{_row(times)}\n"


exercise(
    id="B04-E24", slot="reserve", title="Too many requests", family="b04-rate-limit", skill="variable-window", level=1290, minutes=20,
    statement="""
    A public service protects itself against busy clients. When a request arrives at second `t`, the service counts the requests of this client that it **accepted** at a second later than `t − W`. If there are already `m` of them, the new request is refused. Otherwise it is accepted.

    Refused requests leave no trace. Requests are handled in the order given, also when several arrive in the same second. How many requests are refused, and which is the first one refused?
    """,
    input="First line: `n m W`. Second line: `n` arrival seconds in nondecreasing order.",
    output="Two integers: the number of refused requests and the position of the first refused request, counted from 1 (0 if none is refused).",
    constraints="1 ≤ n ≤ 200,000, 1 ≤ m ≤ n, 1 ≤ W ≤ 10^9, 0 ≤ arrival ≤ 10^9",
    samples=["7 2 5\n1 2 3 6 7 7 12\n", "3 1 2\n1 3 5\n"],
    tests=["1 1 1\n0\n", "4 1 10\n5 5 5 5\n", "5 2 10\n0 9 10 11 19\n", "6 1 4\n0 1 2 3 4 5\n", "6 2 3\n0 0 1 2 3 3\n", "4 4 1000000000\n0 0 0 1000000000\n", "8 2 10\n8 9 10 11 12 18 19 20\n"],
    gen=_gen_limit, n=12,
    solution="""
    import sys
    from collections import deque

    data = list(map(int, sys.stdin.read().split()))
    n, m, width = data[:3]
    recent = deque()
    refused = first = 0
    for number, t in enumerate(data[3:3 + n], 1):
        while recent and recent[0] <= t - width:
            recent.popleft()
        if len(recent) < m:
            recent.append(t)
        else:
            refused += 1
            first = first or number
    print(refused, first)
    """,
    oracle="""
    n, m, w = map(int, input().split())
    accepted = []
    bad = []
    for i, t in enumerate(map(int, input().split())):
        if len(accepted) >= m and t - accepted[-m] < w:
            bad.append(i + 1)
        else:
            accepted.append(t)
    print(len(bad), bad[0] if bad else 0)
    """,
    wrong=[("refused requests count as well", """
    from collections import deque
    n, m, w = map(int, input().split())
    q, bad = deque(), []
    for i, t in enumerate(map(int, input().split()), 1):
        while q and q[0] <= t - w:
            q.popleft()
        if len(q) >= m:
            bad.append(i)
        q.append(t)
    print(len(bad), bad[0] if bad else 0)
    """), ("fixed time slots instead of the last W seconds", """
    n, m, w = map(int, input().split())
    used, bad = {}, []
    for i, t in enumerate(map(int, input().split()), 1):
        slot = t // w
        if used.get(slot, 0) >= m:
            bad.append(i)
        else:
            used[slot] = used.get(slot, 0) + 1
    print(len(bad), bad[0] if bad else 0)
    """), ("a request exactly W seconds old still counts", """
    from collections import deque
    n, m, w = map(int, input().split())
    q, bad = deque(), []
    for i, t in enumerate(map(int, input().split()), 1):
        while q and q[0] < t - w:
            q.popleft()
        if len(q) >= m:
            bad.append(i)
        else:
            q.append(t)
    print(len(bad), bad[0] if bad else 0)
    """)],
    hints=[
        "Which old requests matter when a new one arrives? Which will never matter again?",
        "m = 1, W = 4, requests at 0 1 2 3 4 5. The ones at 1, 2 and 3 are refused, and the one at 4 is accepted. If you refuse 4 as well, refused requests are being remembered.",
        "Arrival seconds never decrease. Once an accepted request is too old for one arrival, it is too old for all later arrivals.",
        "A queue of accepted seconds: old ones leave at the front, new ones join at the back.",
        "For each t: drop accepted seconds that are at most t − W. If fewer than m remain, accept and append t. Otherwise count a refusal and remember the first one.",
        "The clean-up line is `while recent and recent[0] <= t - width: recent.popleft()`.",
    ],
    proof="""
    Before each decision, the queue holds exactly the accepted requests later than t − W. Seconds are nondecreasing, so whatever is removed for one t is also too old for every later t. Accepted requests are appended and refused ones are not, so the queue length is the number that the rule asks for.

    The decisions therefore agree with the rule one by one, and so do the number of refusals and the first refusal.
    """,
    complexity="O(n) time, because each accepted request enters and leaves the queue at most once. At most m entries are stored.",
    failure="Cutting time into fixed slots of W seconds. A client can then send 2m requests around the border of two slots.",
    transfer_q="The service now limits the total *size* of accepted requests in the last W seconds. What do you store besides the seconds?",
)

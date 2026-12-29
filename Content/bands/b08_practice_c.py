from authoring import exercise


def gen_e09(rng, i):
    n, q = rng.randint(2, 9), rng.randint(4, 12)
    out = [f"{n} {q}\n"]
    for t in range(q):
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        if t == q - 1 or rng.random() < 0.45:
            out.append(f"? {l} {r}\n")
        else:
            out.append(f"= {l} {r} {rng.choice([0, 0, 30, 70, 100, rng.randint(1, 100)])}\n")
    return "".join(out)


exercise(
    id="B08-E09", slot="debug", title="The lamps that will not go out", family="b08-zero-is-not-nothing", skill="lazy-propagation", level=2020, minutes=30,
    statement="""
    A long hall has `n` lamps. At the start all of them are off, which is brightness 0. A control desk understands two commands:

    - `= l r x`: set the brightness of the lamps l to r to x percent.
    - `? l r`: show the brightness of the brightest lamp from l to r.

    The program below runs the desk. Most evenings it is right. Sometimes the caretaker switches part of the hall off, and later the desk claims that lamps there are still burning.

    Find a short command list that shows the fault. Then repair the program.
    """,
    input="First line `n q`. Then `q` commands, one per line. At least one is a `?`.", output="One line per `?`: the largest brightness.",
    constraints="1 ≤ n, q ≤ 100,000, 1 ≤ l ≤ r ≤ n, 0 ≤ x ≤ 100",
    samples=["4 4\n= 1 4 50\n= 2 3 80\n? 1 2\n? 4 4\n"],
    tests=["4 3\n= 1 4 50\n= 1 4 0\n? 2 2\n", "2 2\n? 1 2\n? 2 2\n", "4 5\n= 1 2 30\n? 1 1\n= 1 4 0\n= 3 3 10\n? 1 2\n", "1 3\n= 1 1 100\n= 1 1 0\n? 1 1\n",
           "8 6\n= 1 8 90\n= 1 4 0\n? 1 4\n? 3 3\n= 4 4 5\n? 1 3\n"],
    gen=gen_e09, n=12,
    starter="""
    import sys

    def main():
        data = sys.stdin.read().split()
        n, q = int(data[0]), int(data[1])
        best = [0] * (4 * n)
        waiting = [0] * (4 * n)

        def push(node):
            if waiting[node]:
                for child in (2 * node, 2 * node + 1):
                    best[child] = waiting[node]
                    waiting[child] = waiting[node]
                waiting[node] = 0

        def assign(node, lo, hi, l, r, x):
            if r < lo or hi < l:
                return
            if l <= lo and hi <= r:
                best[node] = x
                waiting[node] = x
                return
            push(node)
            mid = (lo + hi) // 2
            assign(2 * node, lo, mid, l, r, x)
            assign(2 * node + 1, mid + 1, hi, l, r, x)
            best[node] = max(best[2 * node], best[2 * node + 1])

        def ask(node, lo, hi, l, r):
            if r < lo or hi < l:
                return 0
            if l <= lo and hi <= r:
                return best[node]
            push(node)
            mid = (lo + hi) // 2
            return max(ask(2 * node, lo, mid, l, r), ask(2 * node + 1, mid + 1, hi, l, r))

        at = 2
        for _ in range(q):
            kind, l, r = data[at], int(data[at + 1]), int(data[at + 2])
            at += 3
            if kind == "=":
                assign(1, 1, n, l, r, int(data[at]))
                at += 1
            else:
                print(ask(1, 1, n, l, r))

    main()
    """,
    solution="""
    import sys

    def main():
        data = sys.stdin.read().split()
        n, q = int(data[0]), int(data[1])
        best = [0] * (4 * n)
        waiting = [None] * (4 * n)

        def push(node):
            if waiting[node] is not None:
                for child in (2 * node, 2 * node + 1):
                    best[child] = waiting[node]
                    waiting[child] = waiting[node]
                waiting[node] = None

        def assign(node, lo, hi, l, r, x):
            if r < lo or hi < l:
                return
            if l <= lo and hi <= r:
                best[node] = x
                waiting[node] = x
                return
            push(node)
            mid = (lo + hi) // 2
            assign(2 * node, lo, mid, l, r, x)
            assign(2 * node + 1, mid + 1, hi, l, r, x)
            best[node] = max(best[2 * node], best[2 * node + 1])

        def ask(node, lo, hi, l, r):
            if r < lo or hi < l:
                return 0
            if l <= lo and hi <= r:
                return best[node]
            push(node)
            mid = (lo + hi) // 2
            return max(ask(2 * node, lo, mid, l, r), ask(2 * node + 1, mid + 1, hi, l, r))

        at, out = 2, []
        for _ in range(q):
            kind, l, r = data[at], int(data[at + 1]), int(data[at + 2])
            at += 3
            if kind == "=":
                assign(1, 1, n, l, r, int(data[at]))
                at += 1
            else:
                out.append(ask(1, 1, n, l, r))
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    history = []
    for _ in range(q):
        op = input().split()
        l, r = int(op[1]), int(op[2])
        if op[0] == "=":
            history.append((l, r, int(op[3])))
            continue
        top = 0
        for lamp in range(l, r + 1):
            for a, b, x in reversed(history):
                if a <= lamp <= b:
                    top = max(top, x)
                    break
        print(top)
    """,
    wrong=[("uses −1 for “off” in the tag and also stores it as the brightness", """
    import sys
    data = sys.stdin.read().split()
    n, q = int(data[0]), int(data[1])
    best, waiting = [0] * (4 * n), [0] * (4 * n)
    def push(v):
        if waiting[v]:
            for c in (2 * v, 2 * v + 1):
                best[c] = waiting[c] = waiting[v]
            waiting[v] = 0
    def go(v, lo, hi, l, r, x):
        if r < lo or hi < l:
            return -5
        if l <= lo and hi <= r:
            if x is not None:
                best[v] = waiting[v] = x or -1
            return best[v]
        push(v)
        mid = (lo + hi) // 2
        a = max(go(2 * v, lo, mid, l, r, x), go(2 * v + 1, mid + 1, hi, l, r, x))
        best[v] = max(best[2 * v], best[2 * v + 1])
        return a
    at = 2
    for _ in range(q):
        kind, l, r = data[at], int(data[at + 1]), int(data[at + 2])
        at += 3
        if kind == "=":
            go(1, 1, n, l, r, int(data[at])); at += 1
        else:
            print(go(1, 1, n, l, r, None))
    """), ("pushes the 0 always, even when nothing is waiting", """
    import sys
    data = sys.stdin.read().split()
    n, q = int(data[0]), int(data[1])
    best, waiting = [0] * (4 * n), [0] * (4 * n)
    def go(v, lo, hi, l, r, x):
        if r < lo or hi < l:
            return 0
        if l <= lo and hi <= r:
            if x is not None:
                best[v] = waiting[v] = x
            return best[v]
        for c in (2 * v, 2 * v + 1):
            best[c] = waiting[c] = waiting[v]
        waiting[v] = 0
        mid = (lo + hi) // 2
        a = max(go(2 * v, lo, mid, l, r, x), go(2 * v + 1, mid + 1, hi, l, r, x))
        best[v] = max(best[2 * v], best[2 * v + 1])
        return a
    at = 2
    for _ in range(q):
        kind, l, r = data[at], int(data[at + 1]), int(data[at + 2])
        at += 3
        if kind == "=":
            go(1, 1, n, l, r, int(data[at])); at += 1
        else:
            print(go(1, 1, n, l, r, None))
    """)],
    hints=[
        "Which kind of command is involved when the desk is wrong? Which values never cause trouble?",
        "Try four lamps: set all to 50, set all to 0, then ask about lamp 2 alone. Ask about all four lamps as well. Only one of the answers is wrong.",
        "The number on a node is always right. The tag tells the children what to do. How does the program tell “nothing is waiting” from “switch off is waiting”?",
        "The value 0 has two meanings here. A tag needs one more state than there are brightness values.",
        "Choose a mark that is not a brightness, for example `None` or −1, for “nothing is waiting”. Use it at the start, in the test inside `push`, and when the tag is cleared.",
        "Three lines change: `waiting = [None] * (4 * n)`, `if waiting[node] is not None:` and `waiting[node] = None`.",
    ],
    proof="""
    With a separate mark for “nothing is waiting”, each tag has exactly one meaning. The invariant is: the brightness of a lamp is the tag of its highest ancestor with a waiting tag, or the value of its leaf if there is none. `assign` on a fully covered node sets a tag above everything older. `push` hands the tag to both children, overwrites their older tags and clears it, so the rule still holds. In the old program a waiting 0 looked like “nothing”. `push` then skipped it, an older tag or value further down became visible again, and the lamps seemed to burn.
    """,
    complexity="O(log n) per command and O(n) memory.",
    failure="Changing the test in `push` but not the initial values. Then every node starts with a waiting 0, which happens to be harmless only because all lamps start at 0.",
    transfer_q="The hall now starts with given brightness values instead of 0. Which of the partial repairs that work today would fail then?",
)


def gen_e10(rng, i):
    n = rng.randint(1, 9)
    top = [6, 15, 60, 400][i % 4]
    return f"{n}\n{' '.join(str(rng.choice([-1, 1]) * rng.randint(1, top)) for _ in range(n))}\n"


exercise(
    id="B08-E10", slot="debug", title="The balance that was there all along", family="b08-nonempty-closest-to-zero", skill="meet-in-the-middle", level=2040, minutes=35,
    statement="""
    A bookkeeper has `n` entries, positive or negative, none of them 0. They want to pick **at least one** entry so that the total of the picked entries is as close to 0 as possible. The program below prints the smallest possible distance from 0.

    It has worked for months. Then a list arrived in which three of the first entries cancel out exactly, and the program printed a number above 0.

    Explain which picks the program throws away, find a small input that shows it, and repair it.
    """,
    input="First line `n`. Second line `n` integers, none of them 0.", output="The smallest possible |total| over all picks with at least one entry.",
    constraints="1 ≤ n ≤ 34, 1 ≤ |entry| ≤ 10^15",
    samples=["4\n8 -3 7 -6\n", "3\n5 9 14\n"],
    tests=["1\n-7\n", "2\n4 -4\n", "6\n2 3 -5 100 200 400\n", "6\n100 200 400 7 -9 2\n", "4\n1000000000000000 -999999999999999 5 9\n", "5\n10 -10 3 50 90\n",
           "8\n50 -20 -30 64 1000 2000 4000 8000\n",
           "34\n" + " ".join(str(97 * (i + 3)) for i in range(34)) + "\n",
           "30\n" + " ".join(str((-1) ** i * (i * i + 11)) for i in range(30)) + "\n"],
    gen=gen_e10, n=12,
    starter="""
    from bisect import bisect_left

    def sums(part):
        out = [0]
        for x in part:
            out += [s + x for s in out]
        return out

    def main():
        n = int(input())
        v = list(map(int, input().split()))
        left, right = sums(v[:n // 2]), sorted(sums(v[n // 2:]))
        best = 10 ** 18
        for s in left:
            at = bisect_left(right, -s)
            for k in range(at - 1, at + 2):
                if 0 <= k < len(right):
                    if s == 0 and right[k] == 0:
                        continue                      # that is the empty pick
                    best = min(best, abs(s + right[k]))
        print(best)

    main()
    """,
    solution="""
    from bisect import bisect_left

    def nonempty_sums(part):
        out = []
        for x in part:
            out += [s + x for s in out] + [x]
        return out

    def main():
        n = int(input())
        v = list(map(int, input().split()))
        left, right = nonempty_sums(v[:n // 2]), sorted(nonempty_sums(v[n // 2:]))
        best = min(abs(s) for s in left + right)          # picks inside one half
        for s in left:                                    # picks that use both halves
            at = bisect_left(right, -s)
            for k in (at - 1, at):
                if 0 <= k < len(right):
                    best = min(best, abs(s + right[k]))
        print(best)

    main()
    """,
    oracle="""
    n = int(input())
    v = list(map(int, input().split()))
    if n <= 12:
        print(min(abs(sum(x for i, x in enumerate(v) if m >> i & 1)) for m in range(1, 1 << n)))
    else:
        reach = set()                 # all totals of nonempty picks, small entries only
        for x in v:
            reach |= {s + x for s in reach} | {x}
        print(min(map(abs, reach)))
    """,
    wrong=[("allows the empty pick", """
    from bisect import bisect_left
    def sums(part):
        out = [0]
        for x in part:
            out += [s + x for s in out]
        return out
    n = int(input())
    v = list(map(int, input().split()))
    left, right = sums(v[:n // 2]), sorted(sums(v[n // 2:]))
    best = 10 ** 18
    for s in left:
        at = bisect_left(right, -s)
        for k in (at - 1, at):
            if 0 <= k < len(right):
                best = min(best, abs(s + right[k]))
    print(best)
    """), ("forces an entry from each half", """
    from bisect import bisect_left
    def sums(part):
        out = []
        for x in part:
            out += [s + x for s in out] + [x]
        return out
    n = int(input())
    v = list(map(int, input().split()))
    left, right = sums(v[:n // 2]), sorted(sums(v[n // 2:]))
    best = 10 ** 18
    for s in left:
        at = bisect_left(right, -s)
        for k in (at - 1, at):
            if 0 <= k < len(right):
                best = min(best, abs(s + right[k]))
    print(best)
    """), ("checks for a cancelling group only in the first half", """
    from bisect import bisect_left
    def sums(part):
        out = [0]
        for x in part:
            out += [s + x for s in out]
        return out
    n = int(input())
    v = list(map(int, input().split()))
    left, right = sums(v[:n // 2]), sorted(sums(v[n // 2:]))
    best = 0 if left.count(0) > 1 else 10 ** 18
    for s in left:
        at = bisect_left(right, -s)
        for k in range(at - 1, at + 2):
            if 0 <= k < len(right) and not (s == 0 and right[k] == 0):
                best = min(best, abs(s + right[k]))
    print(best)
    """)],
    hints=[
        "The comment says “that is the empty pick”. Is that true every time the line is reached?",
        "Take the entries 2, 3, −5, 100, 200, 400. The best pick is obvious. Which partial totals does each half give, and which pair would report it?",
        "A total of 0 and an empty pick are different things. The program stores only totals, so it cannot tell them apart.",
        "Keep the empty pick out of the lists from the beginning. Then no pair has to be skipped.",
        "Build lists of nonempty totals. The best answer is the smallest of: |s| inside the first half, |s| inside the second half, and |s + t| for one total from each.",
        "`out += [s + x for s in out] + [x]`, starting from an empty list, creates only nonempty picks. For n = 1 one of the lists stays empty, so check the positions.",
    ],
    proof="""
    Every nonempty pick is of exactly one kind: only entries of the first half, only entries of the second half, or a nonempty part of both. `nonempty_sums` lists the total of each nonempty subset once: a new entry x is combined with all earlier nonempty subsets or stands alone. The first two kinds are covered by the minimum over both lists. For the third kind, fix s. In a sorted list the value closest to −s is at the insertion position or directly before it, so two candidates are enough. The old program identified the empty pick by “both totals are 0”. That also removes a nonempty cancelling group combined with nothing, and exactly this pick was the answer.
    """,
    complexity="O(2ⁿᐟ²·n) time and O(2ⁿᐟ²) memory: two lists of 131,071 totals for n = 34.",
    failure="Using a value as a marker for “empty”. The same value can be produced by real data.",
    transfer_q="Now at least two entries must be picked. Which extra information do you keep with each partial total, and how large does it get?",
)


def gen_e11(rng, i):
    n, m = rng.randint(3, 7), rng.randint(3, 7)
    rows = []
    for _ in range(n):
        k = rng.randint(1, min(m, 2 + i % 2))
        rows.append(f"{k} {' '.join(map(str, sorted(rng.sample(range(1, m + 1), k))))}\n")
    return f"{n} {m}\n" + "".join(rows)


exercise(
    id="B08-E11", slot="contrast", title="The careful coordinator", family="b08-fewest-options-first", skill="bipartite-matching", level=2060, minutes=40,
    statement="""
    `n` volunteers and `m` shifts. Each volunteer lists the shifts they can take. A volunteer gets at most one shift, and a shift needs only one volunteer. How many shifts can be filled at most?

    The program below is not naive. It serves the volunteers with the fewest options first, and gives each of them the free shift that the fewest volunteers have listed. The coordinator says that this always works.

    Supply one legal input where the result is too small. Then write a correct program.
    """,
    input="First line `n m`. Then one line per volunteer: `k` and k different shift numbers in increasing order.", output="The largest number of filled shifts.",
    constraints="1 ≤ n, m ≤ 500, 0 ≤ k ≤ m, at most 10,000 listed options in total",
    samples=["3 3\n2 1 2\n1 1\n2 2 3\n"],
    tests=["1 1\n0\n", "2 1\n1 1\n1 1\n", "4 4\n2 1 2\n2 1 3\n2 1 4\n1 1\n", "5 5\n2 1 2\n2 1 2\n2 1 3\n2 3 4\n2 3 5\n",
           "6 6\n2 1 2\n2 1 3\n2 2 3\n2 3 4\n3 4 5 6\n2 4 5\n", "3 2\n2 1 2\n2 1 2\n2 1 2\n",
           "5 6\n2 3 6\n2 3 5\n2 4 5\n2 2 6\n2 4 5\n", "5 5\n3 3 4 5\n2 1 4\n2 2 3\n2 1 3\n2 2 3\n",
           "6 6\n2 2 3\n2 1 6\n2 3 5\n2 1 2\n2 4 6\n2 1 6\n"],
    gen=gen_e11, n=14,
    flawed="""
    n, m = map(int, input().split())
    options = [list(map(int, input().split()))[1:] for _ in range(n)]
    listed = [0] * (m + 1)
    for shifts in options:
        for s in shifts:
            listed[s] += 1
    taken = set()
    for shifts in sorted(options, key=len):
        free = [s for s in shifts if s not in taken]
        if free:
            taken.add(min(free, key=lambda s: listed[s]))
    print(len(taken))
    """,
    valid="""
    n, m = map(int, input().split())
    ok = 1 <= n <= 500 and 1 <= m <= 500
    total = 0
    for _ in range(n):
        row = list(map(int, input().split()))
        k, shifts = row[0], row[1:]
        total += k
        ok = ok and k == len(shifts) and all(1 <= s <= m for s in shifts) and all(a < b for a, b in zip(shifts, shifts[1:]))
    print("valid" if ok and total <= 10000 else "invalid: check the counts, the order and the limits")
    """,
    solution="""
    def main():
        n, m = map(int, input().split())
        options = [list(map(int, input().split()))[1:] for _ in range(n)]
        holder = [-1] * (m + 1)
        shift_of = [0] * n

        def place(start):
            came = {}
            queue = [start]
            for person in queue:
                for s in options[person]:
                    if s in came:
                        continue
                    came[s] = person
                    if holder[s] >= 0:
                        queue.append(holder[s])
                        continue
                    while s:
                        person = came[s]
                        holder[s] = person
                        shift_of[person], s = s, shift_of[person]
                    return True
            return False

        print(sum(place(p) for p in range(n)))

    main()
    """,
    oracle="""
    n, m = map(int, input().split())
    reach = {0}                       # sets of shifts that can be filled at the same time
    for _ in range(n):
        shifts = list(map(int, input().split()))[1:]
        reach |= {used | 1 << s for used in reach for s in shifts if not used >> s & 1}
    print(max(bin(used).count("1") for used in reach))
    """,
    wrong=[("recomputes the remaining options each round but never revises a decision", """
    n, m = map(int, input().split())
    left = {i: set(map(int, input().split()[1:])) for i in range(n)}
    done = 0
    while True:
        left = {i: s for i, s in left.items() if s}
        if not left:
            break
        i = min(left, key=lambda i: (len(left[i]), i))
        s = min(left[i], key=lambda s: (sum(s in t for t in left.values()), s))
        del left[i]
        for t in left.values():
            t.discard(s)
        done += 1
    print(done)
    """), ("counts the shifts that somebody can take", """
    n, m = map(int, input().split())
    s = set()
    for _ in range(n):
        s |= set(input().split()[1:])
    print(min(n, len(s)))
    """)],
    hints=[
        "The rule uses only counts. A count cannot tell you *which* volunteers compete for a shift. Look for people with equally many options.",
        "Let several volunteers have two options each. Then the first rule only says “take them in the given order”. Now make the second rule choose badly.",
        "Give the first volunteer a choice between a shift that two others need badly, and a shift that three people list but nobody needs.",
        "For the correct program, a taken shift is not lost. Its holder may be able to move. Keep the holder of each shift.",
        "For each volunteer search outward: their shifts, the holders of those shifts, the other shifts of these holders, and so on. When a free shift appears, move everybody along this chain.",
        "Store `came[s] = person` when the search first reaches shift s. At a free shift walk back: give s to `came[s]`, and continue with the shift this person had before.",
    ],
    proof="""
    The holders always form a valid plan, since each shift has one holder and each person at most one shift. A successful search ends at a free shift. Moving the people along the chain keeps every placed person placed and fills one more shift. When the search from a person fails, it has seen a set of people and shifts such that all shifts listed by these people are held by these people. So at least one of them must stay without a shift in every plan, and later changes cannot help. By Berge's theorem the final plan is largest. The flawed program never moves anybody. A tie or a misleading count is enough to block a chain that a later volunteer needs.
    """,
    complexity="O(n · K) for K listed options in total: at most 500 · 10,000 = 5 million steps. Memory O(n + m + K).",
    failure="Improving the ordering rule again and again. Local counts cannot see a competition that runs over several people.",
    transfer_q="Is the coordinator's rule correct if every volunteer lists a contiguous range of shifts? Which other rule is known to work in that case?",
)


def gen_e12(rng, i):
    n = rng.randint(3, 9)
    near = [1, 2, n][i % 3]
    names = rng.sample(range(1, n + 1), n)
    rows = [f"{names[v]} {names[rng.randint(max(0, v - near), v - 1)]}\n" for v in range(1, n)]
    return f"{n}\n{' '.join(str(rng.choice([0, 1, 1, 2, 7])) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B08-E12", slot="contrast", title="Tired legs count twice", family="b08-squared-distance-sum", skill="rerooting", level=2080, minutes=45,
    statement="""
    `n` villages are joined by `n − 1` paths of length 1, so there is one route between any two. In village v live `p` people. A clinic is to be built in one village. A person who walks d kilometres rates the trip with d² points, because long walks hurt much more than short ones.

    We want the smallest possible sum of points over all people. The program below first finds the village with the smallest ordinary sum of walking distances, and then computes the points for that village. Its author argues that a village that is good for the distances is also good for the squares.

    Supply one legal input where the printed sum is not the smallest. Then write a correct program.
    """,
    input="First line `n`. Second line the numbers p for villages 1 to n. Then `n − 1` lines `a b`, one path each.", output="The smallest sum of points.",
    constraints="1 ≤ n ≤ 200,000, 0 ≤ p ≤ 100",
    samples=["4\n1 1 1 1\n1 2\n2 3\n3 4\n"],
    tests=["1\n5\n", "2\n3 4\n1 2\n", "5\n3 0 0 0 2\n1 2\n2 3\n3 4\n4 5\n", "6\n4 1 1 1 1 1\n1 2\n2 3\n3 4\n4 5\n5 6\n", "3\n0 0 0\n1 2\n2 3\n",
           "7\n1 1 1 1 1 1 1\n1 2\n1 3\n1 4\n4 5\n5 6\n6 7\n",
           "400\n" + " ".join(str(1 if v < 220 else 3 if v > 398 else 0) for v in range(400)) + "\n" + "".join(f"{v} {v + 1}\n" for v in range(1, 400))],
    gen=gen_e12, n=14,
    flawed="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, p = data[0], [0] + data[1:data[0] + 1]
    adj = [[] for _ in range(n + 1)]
    for i in range(n + 1, 3 * n - 1, 2):
        adj[data[i]].append(data[i + 1])
        adj[data[i + 1]].append(data[i])

    def distances(s):
        far = [-1] * (n + 1)
        far[s], queue = 0, [s]
        for v in queue:
            for u in adj[v]:
                if far[u] < 0:
                    far[u] = far[v] + 1
                    queue.append(u)
        return far, queue

    far, order = distances(1)
    below = p[:]
    for v in reversed(order):
        for u in adj[v]:
            if far[u] > far[v]:
                below[v] += below[u]
    total = [0] * (n + 1)
    total[1] = sum(a * b for a, b in zip(p[1:], far[1:]))
    for v in order:
        for u in adj[v]:
            if far[u] > far[v]:
                total[u] = total[v] + below[1] - 2 * below[u]
    clinic = min(range(1, n + 1), key=lambda v: total[v])
    far, _ = distances(clinic)
    print(sum(a * b * b for a, b in zip(p[1:], far[1:])))
    """,
    valid="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    ok = 1 <= n <= 200000 and len(data) == 1 + n + 2 * (n - 1) and all(0 <= x <= 100 for x in data[1:n + 1])
    if ok:
        root = list(range(n + 1))
        def find(v):
            while root[v] != v:
                root[v] = root[root[v]]
                v = root[v]
            return v
        for i in range(n + 1, len(data), 2):
            a, b = data[i], data[i + 1]
            if not (1 <= a <= n and 1 <= b <= n) or find(a) == find(b):
                ok = False
                break
            root[find(a)] = find(b)
    print("valid" if ok else "invalid: the paths must connect all villages without a circle")
    """,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        adj = [[] for _ in range(n)]
        for i in range(n + 1, 3 * n - 1, 2):
            a, b = data[i] - 1, data[i + 1] - 1
            adj[a].append(b)
            adj[b].append(a)
        parent, order = [-1] * n, [0]
        for v in order:
            for u in adj[v]:
                if u != parent[v]:
                    parent[u] = v
                    order.append(u)
        # people, sum of distances and sum of squares inside the subtree, seen from its top
        c, s, q = data[1:n + 1], [0] * n, [0] * n
        for v in reversed(order[1:]):
            p = parent[v]
            c[p] += c[v]
            s[p] += s[v] + c[v]
            q[p] += q[v] + 2 * s[v] + c[v]
        people = c[0]
        S, Q = s[:], q[:]                       # the same for the whole valley, final for the root
        for v in order[1:]:
            p = parent[v]
            rest = people - c[v]
            rest_s = S[p] - (s[v] + c[v])
            rest_q = Q[p] - (q[v] + 2 * s[v] + c[v])
            S[v] = s[v] + rest_s + rest
            Q[v] = q[v] + rest_q + 2 * rest_s + rest
        print(min(Q))

    main()
    """,
    oracle="""
    n = int(input())
    p = list(map(int, input().split()))
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1)
        near[b - 1].append(a - 1)
    best = None
    for s in range(n):
        ring, seen, d, points = [s], {s}, 0, 0
        while ring:
            points += d * d * sum(p[v] for v in ring)
            ring = [u for v in ring for u in near[v] if u not in seen and not seen.add(u)]
            d += 1
        best = points if best is None else min(best, points)
    print(best)
    """,
    wrong=[("builds in the middle of the longest route", """
    n = int(input())
    p = [0] + list(map(int, input().split()))
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b)
        near[b].append(a)
    def walk(s):
        d, came, q = {s: 0}, {s: 0}, [s]
        for v in q:
            for u in near[v]:
                if u not in d:
                    d[u], came[u] = d[v] + 1, v
                    q.append(u)
        return d, came, q[-1]
    a = walk(1)[2]
    d, came, b = walk(a)
    v = b
    for _ in range(d[b] // 2):
        v = came[v]
    print(sum(p[u] * k * k for u, k in walk(v)[0].items()))
    """), ("squares the new distances without the middle term", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    adj = [[] for _ in range(n)]
    for i in range(n + 1, 3 * n - 1, 2):
        a, b = data[i] - 1, data[i + 1] - 1
        adj[a].append(b)
        adj[b].append(a)
    parent, order = [-1] * n, [0]
    for v in order:
        for u in adj[v]:
            if u != parent[v]:
                parent[u] = v
                order.append(u)
    c, q = data[1:n + 1], [0] * n
    for v in reversed(order[1:]):
        p = parent[v]
        c[p] += c[v]
        q[p] += q[v] + c[v]
    Q = q[:]
    for v in order[1:]:
        Q[v] = Q[parent[v]] + c[0] - 2 * c[v]
    print(min(Q))
    """)],
    hints=[
        "For ordinary distances only the *number* of people on each side of a path matters. Does a square care how far away they already are?",
        "Put 3 people at one end of a long line and 2 at the other end. Which village is best for plain distances, and which for squares?",
        "Moving every person of a group one step further changes d² into (d + 1)² = d² + 2d + 1. So the new sum of squares needs the old sum of squares, the old sum of distances and the number of people.",
        "Keep three numbers for each side of each path: people, sum of distances, sum of squares. All three can be added and subtracted.",
        "First collect the three numbers for every subtree. Then go from parent to child: subtract the child's share from the parent's full numbers, move the rest one step away, and add the child's own numbers.",
        "With `rest`, `rest_s` and `rest_q` for the other side: `Q[v] = q[v] + rest_q + 2 * rest_s + rest`. Compute `rest_s` before `S[v]`.",
    ],
    proof="""
    For a group with c people, distance sum s and square sum q seen from a village, one step away gives (c, s + c, q + 2s + c), because Σ(d + 1)² = Σd² + 2Σd + Σ1. Bottom-up, the triple of a subtree is its own people plus the shifted triples of its children. Top-down, the triple of the whole valley seen from p minus the shifted triple of child v is the triple of everything outside the subtree of v, seen from p. One more shift moves the viewpoint to v. Adding v's own triple gives the full values for v. So every Q[v] is exact and the minimum is the answer. The author's claim fails because the plain distance sum is decided by majorities, while squares are pulled by few people far away.
    """,
    complexity="O(n) time and memory. The largest sum is about 100 · Σd² ≤ 100 · n³/3 ≈ 2.7·10¹⁷ for a line, which fits in 64 bits.",
    failure="Trusting that one good measure implies another. With 3 people at one end of a line and 2 at the other, plain distances put the clinic at the end with 3 people, squares put it near the middle.",
    transfer_q="People now rate a trip with d³ points. How many numbers must each side of a path carry, and what is the rule for one step?",
)

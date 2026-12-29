from authoring import exercise

exercise(
    id="B08-E17", slot="checkpoint", title="Couples in the front row", family="b08-exactly-k-adjacent-couples", skill="inclusion-exclusion", level=2080, minutes=45,
    statement="""
    `m` couples and `s` single guests sit down in one row of 2m + s chairs. All guests are different people, so there are (2m + s)! ways to seat them.

    In how many of these ways do **exactly** `k` of the couples sit next to each other? The two people of a couple may sit in either order. Print the number modulo 998244353.
    """,
    input="Three integers `m s k`.", output="The number of seatings modulo 998244353.",
    constraints="0 ≤ m ≤ 500,000, 0 ≤ s ≤ 1,000,000, 1 ≤ 2m + s, 0 ≤ k ≤ m",
    samples=["1 1 1\n", "2 0 0\n"],
    tests=["0 1 0\n", "1 0 1\n", "1 0 0\n", "2 0 2\n", "2 0 1\n", "3 1 1\n", "3 0 0\n", "40 5 3\n", "90 0 0\n", "60 100 60\n", "0 20 0\n", "120 1 1\n"],
    gen=lambda rng, i: (lambda m: f"{m} {rng.randint(0 if m else 1, 6)} {rng.randint(0, min(m, 1 + i))}\n")(rng.randint(1, 3 + 4 * i)), n=10,
    solution="""
    def main():
        P = 998244353
        m, s, k = map(int, input().split())
        total = 2 * m + s
        fact = [1] * (total + 1)
        for i in range(1, total + 1):
            fact[i] = fact[i - 1] * i % P
        inverse = [1] * (m + 1)
        inverse[m] = pow(fact[m], P - 2, P)
        for i in range(m, 0, -1):
            inverse[i - 1] = inverse[i] * i % P

        def choose(a, b):
            return fact[a] * inverse[b] % P * inverse[a - b] % P

        answer, two = 0, pow(2, k, P)
        for extra in range(m - k + 1):
            glued = k + extra
            term = choose(m - k, extra) * two % P * fact[total - glued] % P
            answer += -term if extra % 2 else term
            two = two * 2 % P
        print(answer * choose(m, k) % P)

    main()
    """,
    oracle="""
    # Seat the couples one after the other between the people who already sit.
    P = 998244353
    m, s, k = map(int, input().split())
    ways = {0: 1}
    for i in range(1, s + 1):
        ways[0] = ways[0] * i % P
    people = s
    for _ in range(m):
        after = {}
        for near, w in ways.items():
            for j, places in ((near - 1, near), (near, people + 1 - near)):
                if places > 0:
                    # partner: 2 places next to the first one, j places split a couple, the rest is neutral
                    for t, q in ((j + 1, 2), (j - 1, j), (j, people - j)):
                        if q > 0:
                            after[t] = (after.get(t, 0) + w * places * q) % P
        ways, people = after, people + 2
    print(ways.get(k, 0) % P)
    """,
    wrong=[("glues k couples and seats the rest freely", """
    from math import comb, factorial
    m, s, k = map(int, input().split())
    print(comb(m, k) * 2 ** k * factorial(2 * m + s - k) % 998244353)
    """), ("forgets that the two people of a couple can swap", """
    from math import comb, factorial
    m, s, k = map(int, input().split())
    t = sum((-1) ** e * comb(m - k, e) * factorial(2 * m + s - k - e) for e in range(m - k + 1))
    print(comb(m, k) * t % 998244353)
    """), ("chooses the additional couples among all couples", """
    from math import comb, factorial
    m, s, k = map(int, input().split())
    t = sum((-1) ** e * comb(m, e) * 2 ** (k + e) * factorial(2 * m + s - k - e) for e in range(m - k + 1))
    print(comb(m, k) * t % 998244353)
    """)],
    hints=[
        "“Exactly k” means that the other m − k couples must *not* sit together. Which part is easy to count, together or apart?",
        "Two couples, no singles: 24 seatings. If couple A is glued together there are 2 · 3! = 12. In how many of these 12 is couple B together as well?",
        "If you fix a set of g couples and glue each into one block, the row has 2m + s − g objects and each block can be turned around. That counts seatings where *at least* these couples sit together.",
        "First choose which k couples sit together. For the other m − k couples you want none together. Correct the count over all numbers of additionally glued couples.",
        "answer = C(m, k) · Σ over e from 0 to m − k of (−1)ᵉ · C(m − k, e) · 2^(k+e) · (2m + s − k − e)!. Prepare factorials and inverse factorials.",
        "Keep `two = 2^(k+e)` and double it in each round. In languages with fixed-width integers add the modulus after a subtraction.",
    ],
    proof="""
    Fix the set K of the k couples that sit together. For a set E of other couples, the seatings in which all couples of K ∪ E sit together number 2^(k+e) · (2m + s − k − e)!, because each such couple becomes one block with two inner orders, and blocks and people can be arranged freely. A seating in which exactly t of the other m − k couples sit together is counted Σ C(t, e)·(−1)ᵉ = (1 − 1)ᵗ times by the alternating sum over E. That is 1 for t = 0 and 0 otherwise. So the sum counts the seatings where K sits together and no other couple does. The number depends only on the sizes, which gives the factor C(m − k, e), and different sets K describe disjoint groups of seatings, which gives C(m, k).
    """,
    complexity="O(m + s) time and memory for the factorials, and O(m − k) terms. All values are reduced modulo the prime 998244353, which is larger than 2m + s, so the inverses exist.",
    failure="Reading “glue k couples” as “exactly k couples together”. In these seatings other couples may sit together by accident, and seatings with more couples are counted several times.",
    transfer_q="The guests sit around a round table, and rotations count as the same seating. Which factor changes, and which small case needs special care?",
)


exercise(
    id="B08-E18", slot="checkpoint", title="Serial numbers without stutter", family="b08-kth-without-triple", skill="digit-dp", level=2060, minutes=45,
    statement="""
    A factory gives its machines increasing serial numbers. It skips every number in which the same digit appears three times in a row, because workers misread such numbers. So 1 to 110 are used, 111 is skipped, 112 is used, 1000 is skipped and 1001 is used.

    For each of `q` machines you know that it was the K-th machine built. What is its serial number?
    """,
    input="First line `q`. Then `q` lines with one integer `K` each.", output="One serial number per line.",
    constraints="1 ≤ q ≤ 2000, 1 ≤ K ≤ 10^17",
    samples=["4\n1\n110\n111\n1000\n"],
    tests=["1\n99\n", "3\n100\n112\n113\n", "5\n981\n982\n990\n991\n992\n", "2\n100000000000000000\n99999999999999999\n",
           "3\n9999\n10000\n100000\n", "4\n1000000\n123456789\n9876543210\n55555555555\n"],
    gen=lambda rng, i: (lambda q: f"{q}\n" + "".join(f"{rng.randint(1, 10 ** rng.randint(1, 4 + i))}\n" for _ in range(q)))(rng.randint(1, 5)), n=10,
    solution="""
    def main():
        # one[r], two[r]: ways to append r digits when the last digit stands alone / stands twice
        one, two = [1], [1]
        for _ in range(20):
            a, b = one[-1], two[-1]
            one.append(9 * a + b)
            two.append(9 * a)

        def serial(k):
            length = 1
            while k > 9 * one[length - 1]:
                k -= 9 * one[length - 1]
                length += 1
            text, last, run = 0, -1, 0
            for left in range(length - 1, -1, -1):
                for d in range(10):
                    if last < 0 and d == 0:
                        continue
                    if d != last:
                        ways = one[left]
                    elif run == 1:
                        ways = two[left]
                    else:
                        continue
                    if k <= ways:
                        run = run + 1 if d == last else 1
                        last = d
                        text = 10 * text + d
                        break
                    k -= ways
            return text

        for _ in range(int(input())):
            print(serial(int(input())))

    main()
    """,
    oracle="""
    from functools import cache

    def used_up_to(limit):
        s = str(limit)
        @cache
        def go(i, last, run, tight):
            if i == len(s):
                return 1 if last >= 0 else 0
            total = 0
            for d in range((int(s[i]) if tight else 9) + 1):
                t = tight and d == int(s[i])
                if last < 0 and d == 0:
                    total += go(i + 1, -1, 0, t)
                elif d != last:
                    total += go(i + 1, d, 1, t)
                elif run < 2:
                    total += go(i + 1, d, run + 1, t)
            return total
        return go(0, -1, 0, True)

    names = [x for x in range(1, 12000) if not any(str(d) * 3 in str(x) for d in range(10))]
    for _ in range(int(input())):
        k = int(input())
        if k <= len(names):
            print(names[k - 1])
            continue
        lo, hi = 1, 2 * 10 ** 17
        while lo < hi:
            mid = (lo + hi) // 2
            if used_up_to(mid) >= k:
                hi = mid
            else:
                lo = mid + 1
        print(lo)
    """,
    wrong=[("counts the endings after a pair as if the pair never dissolved", """
    one, two = [1], [1]
    for _ in range(20):
        a, b = one[-1], two[-1]
        one.append(9 * a + b)
        two.append(9 * b)
    def serial(k):
        length = 1
        while k > 9 * one[length - 1]:
            k -= 9 * one[length - 1]
            length += 1
        s = ""
        for left in range(length - 1, -1, -1):
            for d in "0123456789":
                if not s and d == "0" or s[-2:] == d + d:
                    continue
                w = two[left] if s[-1:] == d else one[left]
                if k <= w:
                    s += d
                    break
                k -= w
        return s
    for _ in range(int(input())):
        print(serial(int(input())))
    """), ("treats a pair like a single digit when it counts the endings", """
    f = [1]
    for _ in range(20):
        f.append(f[-1] * 10 - (f[-2] if len(f) > 1 else 0))
    def serial(k):
        L = 1
        while k > 9 * f[L - 1]:
            k -= 9 * f[L - 1]
            L += 1
        s = ""
        for left in range(L - 1, -1, -1):
            for d in "0123456789":
                if not s and d == "0" or s[-2:] == d + d:
                    continue
                if k <= f[left]:
                    s += d
                    break
                k -= f[left]
        return s or "0"
    for _ in range(int(input())):
        print(serial(int(input())))
    """), ("lets leading zeros take part in a run", """
    one, two = [1], [1]
    for _ in range(20):
        a, b = one[-1], two[-1]
        one.append(9 * a + b)
        two.append(9 * a)
    def serial(k):
        s = ""
        for left in range(18, -1, -1):
            for d in "0123456789":
                if s[-2:] == d + d and s.strip("0"):
                    continue
                w = two[left] if s[-1:] == d else one[left]
                if k < w or d == "9":
                    s += d
                    break
                k -= w
        return int(s)
    for _ in range(int(input())):
        print(serial(int(input())))
    """)],
    hints=[
        "K counts only the used numbers. The 111th machine has the number 112. How would you find the 10¹⁷-th without listing?",
        "How many used numbers have exactly three digits? There are 900 three-digit numbers, and 9 of them are 111, 222, …, 999.",
        "Suppose you know how many ways there are to complete a given beginning. Then you can decide the digits from the left and skip whole groups.",
        "For the completion only two facts matter: whether the last digit currently stands alone or twice, and how many digits are still missing. Two short lists are enough.",
        "one[r + 1] = 9·one[r] + two[r] and two[r + 1] = 9·one[r], both starting with 1. First find the length: 9·one[L − 1] numbers have L digits. Then for each position try the digits upwards and subtract the group sizes until K fits.",
        "`ways = one[left] if d != last else two[left]` when the run has length 1. When the run already has length 2, skip the digit d = last. The first digit starts at 1.",
    ],
    proof="""
    Appending r digits to a beginning without a triple works as follows. If the last digit stands alone, 9 digits start a new single run and one digit makes a pair. If it stands twice, only the 9 other digits are allowed. This gives the recurrences for `one` and `two`, and shows that the number of completions depends on nothing else. Numbers with fewer digits are smaller, so subtracting the sizes 9·one[L − 1] finds the right length. Among numbers of the same length, those with a smaller digit at the first difference are smaller. So for a fixed beginning the groups for d = 0, 1, 2, … follow one another in increasing order. The algorithm walks through the groups and keeps K as the position inside the chosen group. At the end the group has one member, the K-th used number.
    """,
    complexity="At most 18 positions with 10 digits per query, so about 180 steps each. The answer for K = 10¹⁷ has 18 digits, and all counters fit in 64 bits.",
    failure="Searching the answer by counting the used numbers up to a guess. That works, but each guess needs its own digit count. The direct construction is shorter and has fewer borders to get wrong.",
    transfer_q="Now a digit may not appear three times *anywhere* in the number. What does the state look like, and how many states are there?",
)


def gen_e19(rng, i):
    m = rng.randint(2, 4)
    dead = [0.1, 0.35, 0.55][i % 3]
    n = rng.randint(2, 7)
    rows = ["".join("." if rng.random() < dead else rng.choice("ABCD"[:m]) for _ in range(m)) for _ in range(m)]
    return f"{m} {n}\n" + "\n".join(rows) + "\n" + "".join(rng.choice("ABCD"[:m]) for _ in range(n)) + "\n"


exercise(
    id="B08-E19", slot="transfer", title="What is left in the tube?", family="b08-reaction-table-row", skill="interval-dp", level=2110, minutes=45,
    statement="""
    A thin tube holds `n` drops in a row. Each drop is one of `m` substances, named A, B, C and so on. Two drops that touch can react and become a single drop. A table says what comes out: the entry in row X and column Y is the result when X is directly to the left of Y. A dot means that this pair does not react. The result can depend on the order of the two.

    You choose which neighbouring pair reacts next, again and again. Which substances can be the one that is left when only a single drop remains?
    """,
    input="First line `m n`. Then `m` lines with `m` characters each: the table. Last line the row of `n` drops.",
    output="All possible last substances in alphabetical order, written together without spaces, or `none` if it is impossible to reach a single drop.",
    constraints="1 ≤ m ≤ 6, 1 ≤ n ≤ 200",
    samples=["2 3\nBA\nB.\nAAA\n", "2 3\nBA\n..\nABA\n"],
    tests=["1 1\n.\nA\n", "1 5\nA\nAAAAA\n", "1 2\n.\nAA\n", "3 4\nBCA\nAAC\nCBB\nABCA\n", "3 5\n.C.\nA.B\n.AC\nABABC\n",
           "6 60\nBCDEFA\nAAFEDC\nCB.DEF\nFEDCBA\nABCDEF\nDDAA.B\n" + "ABCDEFFEDCBAACEBDF" * 3 + "ABCDEF\n",
           "3 90\nB..\n.C.\n..A\n" + "A" * 90 + "\n", "3 64\nB..\n.C.\n..A\n" + "A" * 64 + "\n"],
    gen=gen_e19, n=14,
    solution="""
    def main():
        m, n = map(int, input().split())
        table = [input().strip() for _ in range(m)]
        row = input().strip()
        # mix[p][q]: all results of a left drop from the set p and a right drop from the set q
        size = 1 << m
        mix = [[0] * size for _ in range(size)]
        for p in range(size):
            for q in range(size):
                out = 0
                for x in range(m):
                    if p >> x & 1:
                        for y in range(m):
                            if q >> y & 1 and table[x][y] != ".":
                                out |= 1 << ord(table[x][y]) - 65
                mix[p][q] = out
        can = [[0] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            can[i][i] = 1 << ord(row[i]) - 65
            mine = can[i]
            for j in range(i + 1, n):
                got = 0
                for k in range(i, j):
                    got |= mix[mine[k]][can[k + 1][j]]
                mine[j] = got
        last = can[0][n - 1]
        print("".join(chr(65 + x) for x in range(m) if last >> x & 1) or "none")

    main()
    """,
    oracle="""
    m, n = map(int, input().split())
    table = [input().strip() for _ in range(m)]
    row = input().strip()
    if n <= 8:
        level = {row}
        for _ in range(n - 1):
            level = {s[:i] + table[ord(s[i]) - 65][ord(s[i + 1]) - 65] + s[i + 2:] for s in level for i in range(len(s) - 1)}
            level = {s for s in level if "." not in s}
        print("".join(sorted(level)) or "none")
    else:
        # grow prefixes: end[j] = pairs (start, substance), handled like a chart parser with an agenda
        found = {(i, i + 1, c) for i, c in enumerate(row)}
        agenda = list(found)
        starts, stops = {}, {}
        while agenda:
            a, b, x = agenda.pop()
            starts.setdefault(a, []).append((b, x))
            stops.setdefault(b, []).append((a, x))
            new = [(a, c, table[ord(x) - 65][ord(y) - 65]) for c, y in starts.get(b, [])]
            new += [(z, b, table[ord(y) - 65][ord(x) - 65]) for z, y in stops.get(a, [])]
            for item in new:
                if item[2] != "." and item not in found:
                    found.add(item)
                    agenda.append(item)
        print("".join(sorted(x for a, b, x in found if a == 0 and b == n)) or "none")
    """,
    wrong=[("always lets the leftmost pair react", """
    m, n = map(int, input().split())
    t = [input().strip() for _ in range(m)]
    s = input().strip()
    x = s[0]
    for y in s[1:]:
        x = t[ord(x) - 65][ord(y) - 65]
        if x == ".":
            break
    print("none" if x == "." else x)
    """), ("adds only one drop at a time, at the left or right end", """
    m, n = map(int, input().split())
    t = [input().strip() for _ in range(m)]
    s = input().strip()
    can = [{(i): {s[i]} for i in range(n)}]
    now = [{c} for c in s]
    for w in range(1, n):
        nxt = []
        for i in range(n - w):
            g = {t[ord(a) - 65][ord(s[i + w]) - 65] for a in now[i]} | {t[ord(s[i]) - 65][ord(a) - 65] for a in now[i + 1]}
            nxt.append(g - {"."})
        now = nxt
    print("".join(sorted(now[0])) or "none")
    """), ("ignores which drop is on the left", """
    m, n = map(int, input().split())
    t = [input().strip() for _ in range(m)]
    s = input().strip()
    can = [[set() for _ in range(n)] for _ in range(n)]
    for i in range(n - 1, -1, -1):
        can[i][i] = {s[i]}
        for j in range(i + 1, n):
            for k in range(i, j):
                for a in can[i][k]:
                    for b in can[k + 1][j]:
                        can[i][j] |= {t[ord(a) - 65][ord(b) - 65], t[ord(b) - 65][ord(a) - 65]}
            can[i][j] -= {"."}
    print("".join(sorted(can[0][n - 1])) or "none")
    """)],
    hints=[
        "Different orders of reactions can give different results. You need all possible results, not one.",
        "First sample: AA→B, AB→A, BA→B, and BB does not react. Left pair first: (AA)A = BA = B. Right pair first: A(AA) = AB = A. Both are possible.",
        "Every drop that exists later comes from a contiguous part of the original row. Look at the very last reaction. What are its two drops made of?",
        "For each contiguous part of the row store the *set* of substances it can become. There are at most 6 substances, so a set fits into a small integer.",
        "A part i … j can become Z if there is a cut k, an X from the set of i … k and a Y from the set of k+1 … j with table[X][Y] = Z. Handle short parts before long ones.",
        "Prepare `mix[p][q]` for all pairs of sets once. Then the inner loop is a single line: `got |= mix[can[i][k]][can[k + 1][j]]`.",
    ],
    proof="""
    Each drop at any moment stands for a contiguous part of the original row, because only neighbours react. Suppose the part i … j becomes one drop Z. The last reaction joins two drops X and Y, which stand for i … k and k+1 … j for some k. All earlier reactions happened inside one of the two parts, so X is a possible result of the first and Y of the second, and the table gives Z. In the other direction, if X and Y are possible results of the two parts, carry out the reactions of both and join them. So the set of the part i … j is exactly the union over all cuts of the results of mixing the two sets. Parts of length 1 have exactly their own substance. With i going down and j going up, both smaller parts are known in time.
    """,
    complexity="O(4ᵐ·m²) to prepare the table of sets and about n³/6 = 1.3 million cuts for n = 200. Memory O(n² + 4ᵐ).",
    failure="Keeping only one result for each part. A result that looks useless in the middle may be the only one that reacts with the rest.",
    transfer_q="Each reaction now releases a certain amount of heat, given by the table. How do you find the largest total heat for each possible last substance?",
)


def gen_e20(rng, i):
    m, n = rng.randint(1, 5), rng.randint(1, 7)
    start = "".join(str(rng.choice([0, 1, 2])) for _ in range(m))
    rows = []
    for _ in range(n):
        d = sorted(rng.sample(range(1, m + 1), rng.randint(1, m)))
        rows.append(f"{len(d)} {' '.join(map(str, d))}\n")
    return f"{m} {n}\n{start}\n" + "".join(rows)


exercise(
    id="B08-E20", slot="transfer", title="The panel of three-way dials", family="b08-three-state-dials", skill="meet-in-the-middle", level=2130, minutes=50,
    statement="""
    A control panel has `m` dials. Each dial points to 0, 1 or 2. Under the dials are `n` buttons. Pressing a button moves certain dials one step forward: 0 → 1 → 2 → 0. Every button has its own fixed list of dials. A button can be pressed as often as you like.

    You know where the dials point now. What is the smallest number of presses after which all dials point to 0?
    """,
    input="First line `m n`. Second line the current positions as a string of `m` digits. Then one line per button: the number of its dials, then the dial numbers in increasing order.",
    output="The smallest number of presses, or −1 if it is impossible.",
    constraints="1 ≤ m ≤ 30, 1 ≤ n ≤ 22",
    samples=["2 2\n12\n1 1\n2 1 2\n", "2 1\n12\n2 1 2\n"],
    tests=["1 1\n0\n1 1\n", "1 1\n1\n1 1\n", "1 1\n2\n1 1\n", "3 3\n111\n2 1 2\n2 2 3\n2 1 3\n", "3 3\n111\n2 1 2\n2 1 2\n1 1\n", "4 5\n2101\n4 1 2 3 4\n1 1\n2 2 3\n1 4\n3 1 2 4\n",
           "6 18\n120212\n" + "".join(f"{len(d)} {' '.join(map(str, d))}\n" for d in ([x for x in range(1, 7) if (b * 5 + 3 * x * x) % 7 < 3 or x == b % 6 + 1] for b in range(18))),
           "8 14\n21021120\n" + "".join(f"{len(d)} {' '.join(map(str, d))}\n" for d in ([x for x in range(1, 9) if (b * x + b) % 5 < 2 or x == b % 8 + 1] for b in range(14)))],
    gen=gen_e20, n=14,
    solution="""
    def main():
        m, n = map(int, input().split())
        now = input().strip()
        ones = int("01" * m, 2)                     # the low bit of every two-bit lane

        def pack(digits):
            return sum(d << 2 * i for i, d in enumerate(digits))

        def step(state, button):
            total = state + button                   # lanes hold 0..3 here
            three = total & (total >> 1) & ones
            return total - 3 * three

        buttons = []
        for _ in range(n):
            dials = list(map(int, input().split()))[1:]
            buttons.append(pack([1 if d + 1 in dials else 0 for d in range(m)]))

        def reach(start, part):
            cost = {start: 0}
            for b in part:
                for state, presses in list(cost.items()):
                    for extra in (1, 2):
                        state = step(state, b)
                        if cost.get(state, 99) > presses + extra:
                            cost[state] = presses + extra
            return cost

        left = reach(pack(map(int, now)), buttons[:n // 2])
        right = reach(0, buttons[n // 2:])
        best = 99
        for state, presses in right.items():
            opposite = (state & ones) << 1 | (state >> 1) & ones      # 1 and 2 change places
            best = min(best, presses + left.get(opposite, 99))
        print(best if best < 99 else -1)

    main()
    """,
    oracle="""
    m, n = map(int, input().split())
    start = tuple(map(int, input().strip()))
    buttons = []
    for _ in range(n):
        dials = set(map(int, input().split()[1:]))
        buttons.append([1 if d in dials else 0 for d in range(1, m + 1)])
    far = {start: 0}
    queue = [start]
    for s in queue:
        for b in buttons:
            t = tuple((x + y) % 3 for x, y in zip(s, b))
            if t not in far:
                far[t] = far[s] + 1
                queue.append(t)
    print(far.get((0,) * m, -1))
    """,
    wrong=[("presses each button at most once", """
    m, n = map(int, input().split())
    s = list(map(int, input().strip()))
    b = [set(map(int, input().split()[1:])) for _ in range(n)]
    far = {tuple(s): 0}
    for d in b:
        for t, c in list(far.items()):
            u = tuple((x + (i in d)) % 3 for i, x in enumerate(t, 1))
            far[u] = min(far.get(u, 99), c + 1)
    print(far.get((0,) * m, -1))
    """), ("looks for equal instead of opposite positions in the second half", """
    m, n = map(int, input().split())
    s = tuple(map(int, input().strip()))
    b = [set(map(int, input().split()[1:])) for _ in range(n)]
    def reach(start, part):
        far = {start: 0}
        for d in part:
            for t, c in list(far.items()):
                for e in (1, 2):
                    t = tuple((x + (i in d)) % 3 for i, x in enumerate(t, 1))
                    far[t] = min(far.get(t, 99), c + e)
        return far
    a, z = reach(s, b[:n // 2]), reach((0,) * m, b[n // 2:])
    r = min((c + z[t] for t, c in a.items() if t in z), default=-1)
    print(r)
    """), ("repairs the dials one after the other with the first button that fits", """
    m, n = map(int, input().split())
    s = list(map(int, input().strip()))
    b = [sorted(map(int, input().split()[1:])) for _ in range(n)]
    c = 0
    for d in range(1, m + 1):
        for x in b:
            if x[0] == d and s[d - 1]:
                k = 3 - s[d - 1]
                c += k
                for y in x:
                    s[y - 1] = (s[y - 1] + k) % 3
    print(-1 if any(s) else c)
    """)],
    hints=[
        "Does the order of the presses matter? How often is it useful to press the same button?",
        "Three presses of one button change nothing. So each button is pressed 0, 1 or 2 times. For 22 buttons that is 3²², about 31 billion plans.",
        "Split the buttons into two groups. The first group brings the panel into some position. What must the second group do from there, seen on its own?",
        "For each group make a dictionary: change of the dials → fewest presses. Each has at most 3¹¹ = 177,147 entries.",
        "Start the first dictionary with the current positions. For each change in the second dictionary look up the position that it turns into all zeros: 0 stays 0, 1 needs 2, 2 needs 1. Add the presses and keep the minimum.",
        "To be fast, store a dial in two bits of an integer. After adding a button, lanes with the value 3 must become 0: `three = t & (t >> 1) & ones`, then `t - 3 * three`.",
    ],
    proof="""
    Presses commute, and three presses of the same button cancel, so an optimal plan presses each button 0, 1 or 2 times. The total change is the sum modulo 3 of the changes of both groups. `reach` contains, for every change that a group can produce, the fewest presses: a button extends all earlier results by 0, 1 or 2 presses, and the minimum is kept. A complete plan is a pair of group plans. The dials end at 0 exactly when the position after the first group plus the change of the second is 0 modulo 3 on every dial, so the first position is the opposite of the change. For a fixed change of the second group, the cheapest partner is the one stored in the dictionary. The minimum over all changes is the answer, and if no pair fits, the goal cannot be reached.
    """,
    complexity="O(3ⁿᐟ²) dictionary operations and memory: 2 · 177,147 entries for n = 22. A panel fits in 60 bits, so one step takes constant time.",
    failure="Solving a system of equations modulo 3. That finds *a* solution, but when there are many, finding the one with the fewest presses is again a search over all of them.",
    transfer_q="Dials with 4 positions instead of 3, still one step per press. What changes in the number of plans, and for which n is this method still practical?",
)

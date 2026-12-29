from authoring import exercise


def gen_e22(rng, i):
    big = i >= 11
    n = 500 if big else rng.randint(1, 10)
    m = 450 if big else rng.randint(1, 10)
    letters = ["ab", "abc", "a"][i % 3] if not big else "ab"
    a = "".join(rng.choice(letters) for _ in range(n))
    b = "".join(rng.choice(letters if i % 4 else "ab") for _ in range(m))
    if i % 5 == 2:
        cut = rng.randint(0, n - 1)
        b = (b + a[cut:cut + max(1, n // 2)])[-m - 3:]
    return f"{a}\n{b}\n"


exercise(
    id="B10-E22", slot="reserve", title="Only in the first notebook", family="b10-pieces-missing-elsewhere", skill="suffix-structures", level=2520, minutes=60,
    statement="""
    A researcher compares two old notebooks. Each contains one long line of lowercase letters. A *phrase* of a notebook is any piece of consecutive letters of its line, at least one letter long. Equal pieces are the same phrase, even if they stand at different places.

    How many different phrases of the first notebook do not occur anywhere in the second one?
    """,
    input="First line: the text `a` of the first notebook. Second line: the text `b` of the second one.",
    output="The number of different phrases of `a` that are not phrases of `b`.",
    constraints="1 ≤ |a|, |b| ≤ 2·10^5",
    samples=["abaab\nbaa\n"],
    tests=["a\na\n", "a\nb\n", "aaaa\naa\n", "aa\naaaaa\n", "abcabc\ncab\n", "abab\nbaba\n", "zxy\nabczx\n", "banana\nbandana\n"],
    gen=gen_e22, n=13,
    solution="""
    import sys

    def main():
        a, b = sys.stdin.read().split()
        s = [ord(c) - 96 for c in a] + [27] + [ord(c) - 96 for c in b]
        n, first = len(s), len(a)
        # rank all endings by their first k letters. k grows fourfold: four ranks are packed into one number.
        # 0 stands for a place behind the end of the text.
        rank, k = s, 1
        while True:
            base = max(rank) + 1
            width = 4 if k > 1 else 8
            key = rank
            for j in range(1, width):
                key = [x * base + y for x, y in zip(key, rank[j * k:] + [0] * (j * k))]
            order = sorted(range(n), key=key.__getitem__)
            rank = [1] * n
            r = 1
            last = key[order[0]]
            for x in order:
                if key[x] != last:
                    last = key[x]
                    r += 1
                rank[x] = r
            if r == n:
                break
            k *= width
        rank = [r - 1 for r in rank]
        lcp = [0] * (n + 1)
        h = 0
        for i in range(n):
            if rank[i] == 0:
                h = 0
                continue
            j = order[rank[i] - 1]
            while i + h < n and j + h < n and s[i + h] == s[j + h]:
                h += 1
            lcp[rank[i]] = h
            if h:
                h -= 1
        known = [0] * n
        near_a = near_b = 0
        for p in range(n):
            near_a = min(near_a, lcp[p])
            near_b = min(near_b, lcp[p])
            if order[p] < first:
                known[p] = max(near_a, near_b)
                near_a = n
            else:
                near_b = n
        near_b = 0
        total = 0
        for p in range(n - 1, -1, -1):
            if order[p] < first:
                total += max(0, first - order[p] - max(known[p], near_b))
            else:
                near_b = n
            near_b = min(near_b, lcp[p])
        print(total)

    main()
    """,
    oracle="""
    a, b = input(), input()
    def phrases(t):
        return {t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)}
    if len(a) <= 60:
        print(len(phrases(a) - phrases(b)))
    else:
        total = 0
        for k in range(1, len(a) + 1):
            there = {b[i:i + k] for i in range(len(b) - k + 1)}
            total += len({a[i:i + k] for i in range(len(a) - k + 1)} - there)
        print(total)
    """,
    wrong=[("subtracts the number of phrases of the second text", """
    a, b = input(), input()
    def phrases(t):
        return {t[i:j] for i in range(len(t)) for j in range(i + 1, len(t) + 1)}
    print(max(0, len(phrases(a[:300])) - len(phrases(b[:300]))))
    """), ("compares each ending of the first text only with the nearest one above", """
    a, b = input(), input()
    ends = sorted([(a[i:], 0) for i in range(len(a))] + [(b[i:], 1) for i in range(len(b))])
    total, before = 0, ""
    for text, owner in ends:
        h = 0
        while h < min(len(text), len(before)) and text[h] == before[h]:
            h += 1
        if owner == 0:
            total += len(text) - h
        before = text
    print(total)
    """), ("counts missing phrases once per place", """
    a, b = input(), input()
    a, b = a[:300], b[:300]
    print(sum(a[i:j] not in b for i in range(len(a)) for j in range(i + 1, len(a) + 1)))
    """)],
    hints=[
        "Take one ending of the first text and look at its beginnings, from short to long. If one of them is missing in the second text, what about all longer ones?",
        "For `abaab` and `baa`, look at the ending `aab`. The beginnings a and aa occur in the second text, aab does not. So from length 3 on everything is missing.",
        "For each ending of the first text two limits matter: how much of it occurs somewhere in the second text, and how much was already counted at an earlier ending of the first text.",
        "Sort the endings of both texts in one list, with a separator between the texts. The best partner of an ending is its nearest neighbour of the wanted kind, above or below.",
        "Go down the list and keep the smallest common-prefix value since the last ending of a, and since the last ending of b. Go up the list for the nearest ending of b below. For an ending of length L: add max(0, L − the largest of the three values).",
        "Reset with a large value when you pass an ending of the wanted kind: `near_b = n`. Then take the minimum with each common-prefix value on the way.",
    ],
    proof="Join the texts with a separator that occurs in neither. Two different endings cannot share the separator at the same distance, since it occurs only once, so common prefixes never run across it. The common prefix of two endings is the smallest value between them. So among all endings of b, the one with the longest common prefix with a given ending of a is the nearest above or the nearest below. Let h be the larger of these two values. A beginning of this ending occurs in b exactly if its length is at most h, because every occurrence in b begins some ending of b. Let g be the common prefix with the previous ending of a. Beginnings of length ≤ g were already counted, longer ones appear for the first time. So exactly the lengths above max(g, h) are new missing phrases of this ending, and each phrase is counted once.",
    complexity="O((|a| + |b|) log² (|a| + |b|)) for sorting, linear work for the rest. The program ranks the endings by their first 8, 32, 128, … letters, so it needs only half as many rounds as with doubling. The result reaches 2·10^10.",
    failure="Looking only at the neighbour above. The closest relative of an ending in the second text may stand below it.",
    transfer_q="There are now ten other notebooks, and a phrase must be missing in all of them. How much of the method changes? And if it must be missing in at least one?",
)


def gen_e23(rng, i):
    c = [1, 2, 2, 3, 3, 4][i % 6]
    if i < 8:
        n = rng.randint(1, 7 if c < 4 else 5)
    elif i < 11:
        n = rng.randint(20, 90)
    else:
        n = rng.randint(10 ** 17, 10 ** 18)
    every = [(x, y, z) for x in range(1, c + 1) for y in range(1, c + 1) for z in range(1, c + 1)]
    share = [0.2, 0.35, 0.5][i % 3] if i < 11 else 0.3
    banned = [t for t in every if rng.random() < share]
    rng.shuffle(banned)
    return f"{n} {c} {len(banned)}\n" + "".join(f"{x} {y} {z}\n" for x, y, z in banned)


exercise(
    id="B10-E23", slot="reserve", title="Lanterns around the lake", family="b10-ring-patterns", skill="linear-recurrences", level=2540, minutes=55,
    statement="""
    `n` lanterns stand on a round path around a lake. Each gets one of `c` colours. The town has a list of `f` ugly triples `x y z`.

    A walker starts at some lantern, walks clockwise and never stops, so after the last lantern the first one comes again, and again. The arrangement is accepted if the walker never sees the colours x, y, z of an ugly triple directly one after another, in this order. This rule also holds for small lakes: with one lantern of colour 2, the walker sees 2, 2, 2, …

    The lanterns are numbered. Two arrangements are different if some lantern has a different colour. How many arrangements are accepted? Print the number modulo 1,000,000,007.
    """,
    input="First line `n`, `c` and `f`. Then `f` different lines `x y z`.",
    output="The number of accepted arrangements modulo 1,000,000,007.",
    constraints="1 ≤ n ≤ 10^18, 1 ≤ c ≤ 4, 0 ≤ f ≤ c³, 1 ≤ x, y, z ≤ c",
    samples=["4 2 2\n1 1 1\n2 2 2\n", "1 2 1\n2 2 2\n"],
    tests=["1 1 1\n1 1 1\n", "5 1 0\n", "2 2 1\n1 2 1\n", "2 2 1\n1 1 2\n", "3 2 1\n1 1 2\n", "3 3 0\n", "1000000000000000000 2 1\n1 2 1\n", "6 3 4\n1 2 3\n2 3 1\n3 1 2\n1 1 1\n"],
    gen=gen_e23, n=13,
    solution="""
    import sys

    MOD = 10 ** 9 + 7

    def times(x, y):
        columns = list(zip(*y))
        return [[sum(a * b for a, b in zip(row, col)) % MOD for col in columns] for row in x]

    def main():
        data = list(map(int, sys.stdin.read().split()))
        n, c, f = data[0], data[1], data[2]
        ugly = {tuple(v - 1 for v in data[3 + 3 * i:6 + 3 * i]) for i in range(f)}
        states = c * c
        step = [[0] * states for _ in range(states)]
        for x in range(c):
            for y in range(c):
                for z in range(c):
                    if (x, y, z) not in ugly:
                        step[x * c + y][y * c + z] = 1
        result = [[int(i == j) for j in range(states)] for i in range(states)]
        while n:
            if n & 1:
                result = times(result, step)
            n >>= 1
            if n:
                step = times(step, step)
        print(sum(result[i][i] for i in range(states)) % MOD)

    main()
    """,
    oracle="""
    from itertools import product
    MOD = 10 ** 9 + 7
    n, c, f = map(int, input().split())
    ugly = {tuple(map(int, input().split())) for _ in range(f)}

    def count(length):
        # fix the first two colours, extend one lantern at a time, close the ring at the end
        total = 0
        for a, b in product(range(1, c + 1), repeat=2):
            ways = {(a, b): 1}
            for _ in range(length - 2):
                new = {}
                for (x, y), k in ways.items():
                    for z in range(1, c + 1):
                        if (x, y, z) not in ugly:
                            new[y, z] = (new.get((y, z), 0) + k) % MOD
                ways = new
            total += sum(k for (x, y), k in ways.items() if (x, y, a) not in ugly and (y, a, b) not in ugly)
        return total % MOD

    def find_rule(s):
        # Berlekamp-Massey: s[i] = sum(rule[j] * s[i - 1 - j])
        rule, old, last, gap = [], [], 1, 1
        for i, x in enumerate(s):
            miss = (x - sum(a * s[i - 1 - j] for j, a in enumerate(rule))) % MOD
            if miss == 0:
                gap += 1
                continue
            g = miss * pow(last, MOD - 2, MOD) % MOD
            fix = [0] * (gap - 1) + [g] + [-g * a % MOD for a in old]
            new = [(rule[j] if j < len(rule) else 0) + (fix[j] if j < len(fix) else 0) for j in range(max(len(rule), len(fix)))]
            if len(new) > len(rule):
                old, last, gap = rule, miss, 0
            rule = [a % MOD for a in new]
            gap += 1
        return rule

    if n <= 20 and c ** n <= 3000:
        good = 0
        for ring in product(range(1, c + 1), repeat=n):
            good += all((ring[i % n], ring[(i + 1) % n], ring[(i + 2) % n]) not in ugly for i in range(n))
        print(good % MOD)
    elif n <= 200:
        print(count(n))
    else:
        s = [count(length) for length in range(3, 45)]
        rule = find_rule(s)
        k, value = len(rule), [1]
        for bit in bin(n - 3)[2:]:
            p = [0] * (2 * len(value))
            for i, a in enumerate(value):
                for j, b in enumerate(value):
                    p[i + j + (bit == "1")] += a * b
            for d in range(len(p) - 1, k - 1, -1):
                for i in range(k):
                    p[d - 1 - i] = (p[d - 1 - i] + p[d] * rule[i]) % MOD
            value = [v % MOD for v in p[:k]]
        print(sum(a * b for a, b in zip(value, s)) % MOD)
    """,
    wrong=[("does not close the ring", """
    MOD = 10 ** 9 + 7
    n, c, f = map(int, input().split())
    ugly = {tuple(map(int, input().split())) for _ in range(f)}
    n = min(n, 3000)
    if n == 1:
        print(c)
    else:
        ways = {(x, y): 1 for x in range(1, c + 1) for y in range(1, c + 1)}
        for _ in range(n - 2):
            new = {}
            for (x, y), k in ways.items():
                for z in range(1, c + 1):
                    if (x, y, z) not in ugly:
                        new[y, z] = (new.get((y, z), 0) + k) % MOD
            ways = new
        print(sum(ways.values()) % MOD)
    """), ("treats arrangements that can be turned into each other as equal", """
    from itertools import product
    n, c, f = map(int, input().split())
    ugly = {tuple(map(int, input().split())) for _ in range(f)}
    if n > 9:
        print(0)
    else:
        seen = set()
        for ring in product(range(1, c + 1), repeat=n):
            if all((ring[i % n], ring[(i + 1) % n], ring[(i + 2) % n]) not in ugly for i in range(n)):
                seen.add(min(ring[i:] + ring[:i] for i in range(n)))
        print(len(seen))
    """), ("accepts everything on lakes with fewer than three lanterns", """
    from itertools import product
    n, c, f = map(int, input().split())
    ugly = {tuple(map(int, input().split())) for _ in range(f)}
    if n < 3:
        print(c ** n)
    elif n > 9:
        print(0)
    else:
        print(sum(all((r[i], r[(i + 1) % n], r[(i + 2) % n]) not in ugly for i in range(n)) for r in product(range(1, c + 1), repeat=n)))
    """)],
    hints=[
        "First cut the ring open. How would you count straight rows of n lanterns without ugly triples? What do you have to remember while you go along the row?",
        "Take n = 2 with the colours 1, 2. The walker sees 1, 2, 1, 2, … Which triples appear? Two of them, one from each start.",
        "The last two colours decide what may come next. A walk around the lake starts with some pair and must come back to the *same* pair after n steps.",
        "Let M be the table with a 1 where the pair (x, y) may be followed by (y, z). Then the entry (s, t) of Mⁿ counts the ways from s to t in n steps. Which entries do you need?",
        "Build the c² × c² table, raise it to the power n by repeated squaring, and add up the entries on the diagonal.",
        "`print(sum(result[i][i] for i in range(states)) % MOD)`. No special treatment of n = 1 and n = 2 is needed.",
    ],
    proof="Assign to an arrangement u_1 … u_n, read on for ever with period n, the sequence of pairs (u_1, u_2), (u_2, u_3), …, (u_n, u_1), and back to (u_1, u_2). This is a closed walk with n steps in the graph whose nodes are pairs and whose arrows are the allowed triples. The arrangement is accepted exactly if all n triples along the walk are allowed. Conversely, a closed walk of n steps from the pair (x, y) fixes u_1 = x, u_2 = y and so on. Its first n colours give an arrangement, and since the walk returns to its start, reading on repeats them. So accepted arrangements and closed walks with a marked start correspond one to one, also for n = 1, where the walk is a loop at (x, x), and for n = 2. The number of closed walks from s is the entry (s, s) of Mⁿ, and the sum over s is the sum of the diagonal.",
    complexity="O(c⁶ log n) time and O(c⁴) memory: at most about 120 products of 16 × 16 tables.",
    failure="Counting straight rows and correcting only the triple that ends at the first lantern. Two triples cross the cut, and for n ≤ 2 even more.",
    transfer_q="Arrangements that become equal by turning should now count once. Which numbers of accepted arrangements for smaller n would you need?",
)


def gen_e24(rng, i):
    big = i >= 11
    n = 900 if big else rng.randint(1, 9)
    top = 10 ** 9 if big else [3, 9, 30][i % 3]
    label = list(range(2, n + 1))
    rng.shuffle(label)
    label = [1] + label
    down = [0] * (n + 1)
    for j in range(1, n):
        low = 0 if i % 3 == 0 else max(0, j - 2)
        down[label[j]] = label[rng.randint(low, j - 1)]
    return f"{n}\n{' '.join(str(rng.randint(0, top)) for _ in range(n))}\n{' '.join(map(str, down[2:]))}\n"


exercise(
    id="B10-E24", slot="reserve", title="The middle reading upstream", family="b10-upstream-median", skill="mergeable-summaries", level=2500, minutes=60,
    statement="""
    `n` measuring stations stand along a river and its side streams. Station 1 is at the mouth. The water of every other station `v` flows directly to one station `d_v`, and from there on to the mouth.

    Today station `v` measured the value `w_v`. For each station, look at all readings of the stations whose water passes it, including its own. Sort these `k` readings in ascending order. The *middle reading* is the one at place ⌈k/2⌉. With two readings that is the smaller one.

    Find the middle reading for every station.
    """,
    input="First line `n`. Second line `w_1 … w_n`. Third line `d_2 … d_n` (empty if n = 1).",
    output="`n` lines: the middle readings of the stations 1 to n.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ w_v ≤ 10^9. The numbers of the stations follow no order along the river.",
    samples=["6\n5 1 9 1 7 3\n1 1 2 2 3\n"],
    tests=["1\n0\n", "2\n4 2\n1\n", "4\n8 8 8 8\n1 1 1\n", "5\n1 2 3 4 5\n1 2 3 4\n", "5\n10 40 20 50 30\n3 1 2 3\n", "7\n0 9 9 9 1 1 1\n1 1 1 2 3 4\n"],
    gen=gen_e24, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        reading = [0] + data[1:1 + n]
        down = [0, 0] + data[1 + n:2 * n]
        values = sorted(set(reading[1:]))
        place = {w: j for j, w in enumerate(values)}
        levels = 0
        while 1 << levels < len(values):
            levels += 1
        left, right, count = [0], [0], [0]
        root = [0] * (n + 1)
        for v in range(1, n + 1):
            j = place[reading[v]]
            root[v] = len(count)
            for bit in range(levels - 1, -1, -1):
                here = len(count)
                count.append(1)
                if j >> bit & 1:
                    left.append(0)
                    right.append(here + 1)
                else:
                    left.append(here + 1)
                    right.append(0)
            count.append(1)
            left.append(0)
            right.append(0)
        above = [[] for _ in range(n + 1)]
        for v in range(2, n + 1):
            above[down[v]].append(v)
        order = [1]
        for v in order:
            order.extend(above[v])
        answer = [0] * (n + 1)
        for v in reversed(order):
            k = (count[root[v]] + 1) // 2
            node, j = root[v], 0
            for _ in range(levels):
                j *= 2
                if count[left[node]] >= k:
                    node = left[node]
                else:
                    k -= count[left[node]]
                    node = right[node]
                    j += 1
            answer[v] = values[j]
            u = down[v]
            if u == 0:
                continue
            pairs = [(root[u], root[v])]
            while pairs:
                a, b = pairs.pop()
                count[a] += count[b]
                if left[a] and left[b]:
                    pairs.append((left[a], left[b]))
                elif left[b]:
                    left[a] = left[b]
                if right[a] and right[b]:
                    pairs.append((right[a], right[b]))
                elif right[b]:
                    right[a] = right[b]
        print("\\n".join(map(str, answer[1:])))

    main()
    """,
    oracle="""
    n = int(input())
    w = [0] + list(map(int, input().split()))
    down = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    readings = [[] for _ in range(n + 1)]
    for v in range(1, n + 1):
        u = v
        while u:
            readings[u].append(w[v])
            u = down[u]
    for v in range(1, n + 1):
        k = len(readings[v])
        print(sorted(readings[v])[(k + 1) // 2 - 1])
    """,
    wrong=[("takes the middle of the middle readings", """
    n = int(input())
    w = [0] + list(map(int, input().split()))
    down = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    above = [[] for _ in range(n + 1)]
    for v in range(2, n + 1):
        above[down[v]].append(v)
    order = [1]
    for v in order:
        order.extend(above[v])
    middle = [0] * (n + 1)
    for v in reversed(order):
        part = sorted([w[v]] + [middle[u] for u in above[v]])
        middle[v] = part[(len(part) + 1) // 2 - 1]
    print("\\n".join(map(str, middle[1:])))
    """), ("takes the larger of two middle readings", """
    n = int(input())
    w = [0] + list(map(int, input().split()))
    down = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    readings = [[] for _ in range(n + 1)]
    for v in range(1, n + 1):
        u = v
        while u:
            readings[u].append(w[v])
            u = down[u]
    for v in range(1, n + 1):
        print(sorted(readings[v])[len(readings[v]) // 2])
    """), ("removes equal readings first", """
    n = int(input())
    w = [0] + list(map(int, input().split()))
    down = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    readings = [set() for _ in range(n + 1)]
    for v in range(1, n + 1):
        u = v
        while u:
            readings[u].add(w[v])
            u = down[u]
    for v in range(1, n + 1):
        print(sorted(readings[v])[(len(readings[v]) + 1) // 2 - 1])
    """)],
    hints=[
        "Two side streams have the middle readings 3 and 5. What can you say about the middle reading of both together? Try to find two very different examples.",
        "Readings 3 in one stream and 5, 5, 5 in the other: together the middle reading is 5. Readings 3, 3, 3 and 5: together it is 3. The two middles were 3 and 5 both times. So they are not enough, and you need counts of all values.",
        "If you know, for every range of values, how many readings lie in it, you can find the k-th smallest by going left or right log₂ times.",
        "Give each station a sparse counting tree over the sorted values, which starts with a single path. When a stream flows into another, merge the two trees node by node.",
        "merge(a, b): count[a] += count[b]. For the left and right child separately: both exist, merge them; only b has one, hang it below a. Then the k-th smallest: if the left count is ≥ k, go left, otherwise subtract it and go right.",
        "Handle the stations upstream first: build an order from the mouth and read it backwards. Read the answer of v before its tree is merged into that of d_v.",
    ],
    proof="Each tree node stands for a range of value numbers and stores how many readings of the collected stations fall into it. For a single station this is a path with ones. If both trees have a node for the same range, the counts add up and the children are merged in the same way. If only one has it, its subtree already describes the union. So after merging, the tree of v describes the readings of all stations upstream of v. The search keeps the claim that the wanted reading is the k-th smallest within the present node, and at a leaf the value is found. Equal readings share a leaf but are counted individually. For the cost, all paths together have at most n(log₂ n + 2) nodes. Every step of a merge that looks at a pair of nodes makes node b disappear for good. So all merges together take no more steps than nodes were created.",
    complexity="O(n log n) time and memory for building, merging and all searches. No recursion is needed, so a river of 2·10^5 stations in one line causes no problem.",
    failure="Building the middle reading from the middle readings of the side streams. A median is not a mergeable summary.",
    transfer_q="Which place in the sorted list may differ from station to station without any change to the method? And what happens if a reading is corrected later?",
)

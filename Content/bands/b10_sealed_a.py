from authoring import exercise


def gen_e13(rng, i):
    n = rng.randint(1, 8) if i < 11 else 200
    m = rng.randint(1, 14) if i < 11 else 500
    rows = []
    for j in range(1, m + 1):
        low = [0, max(0, j - 3), 0][i % 3]
        rows.append(f"{rng.randint(low, j - 1)} {rng.randint(1, n)} {rng.randint(1, n)}\n")
    return f"{n} {m}\n" + "".join(rows)


exercise(
    id="B10-E13", slot="checkpoint", title="Drafts of an island map", family="b10-draft-tree", skill="rollback-dsu", level=2460, minutes=50,
    statement="""
    An office designs bridges for `n` islands. Draft 0 shows the islands without any bridge. Every later draft is made in the same way: somebody picks an *older* draft `p`, copies it, and draws one more bridge into the copy. The older draft stays as it is and may be copied again.

    A bridge may repeat another one or lead from an island to itself.

    For each new draft the mayor wants to know: how many islands does the largest group have in which everybody can reach everybody over bridges?
    """,
    input="First line `n` and `m`. Then `m` lines `p a b` for the drafts 1 to m: draft `p` is copied and a bridge between the islands `a` and `b` is added.",
    output="`m` lines: the size of the largest group in drafts 1 to m.",
    constraints="1 ≤ n, m ≤ 2·10^5, 0 ≤ p < number of the new draft, 1 ≤ a, b ≤ n",
    samples=["5 6\n0 1 2\n1 2 3\n1 4 5\n3 2 4\n0 3 3\n2 4 5\n"],
    tests=["1 1\n0 1 1\n", "2 3\n0 1 2\n0 2 2\n2 1 2\n", "4 4\n0 1 2\n0 3 4\n0 2 3\n0 1 4\n", "6 7\n0 1 2\n1 2 3\n2 3 4\n1 5 6\n4 4 5\n0 1 6\n6 2 6\n", "4 5\n0 1 2\n1 1 2\n2 3 4\n3 2 3\n2 1 3\n"],
    gen=gen_e13, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        copies = [[] for _ in range(m + 1)]
        for j in range(1, m + 1):
            copies[data[3 * j - 1]].append(j)
        parent = list(range(n + 1))
        size = [1] * (n + 1)
        answer = [1] * (m + 1)
        largest = 1
        log = []
        stack = copies[0][:]
        while stack:
            j = stack.pop()
            if j < 0:
                b, largest = log.pop()
                if b:
                    size[parent[b]] -= size[b]
                    parent[b] = b
                continue
            a, b = data[3 * j], data[3 * j + 1]
            while parent[a] != a:
                a = parent[a]
            while parent[b] != b:
                b = parent[b]
            if a == b:
                log.append((0, largest))
            else:
                if size[a] < size[b]:
                    a, b = b, a
                log.append((b, largest))
                parent[b] = a
                size[a] += size[b]
                if size[a] > largest:
                    largest = size[a]
            answer[j] = largest
            stack.append(-j)
            stack.extend(copies[j])
        print("\\n".join(map(str, answer[1:])))

    main()
    """,
    oracle="""
    n, m = map(int, input().split())
    drafts = [[]]
    for _ in range(m):
        p, a, b = map(int, input().split())
        drafts.append(drafts[p] + [(a, b)])
        group = {v: {v} for v in range(1, n + 1)}
        for x, y in drafts[-1]:
            if group[x] is not group[y]:
                both = group[x] | group[y]
                for v in both:
                    group[v] = both
        print(max(len(g) for g in group.values()))
    """,
    wrong=[("copies the newest draft every time", """
    n, m = map(int, input().split())
    group = {v: {v} for v in range(1, n + 1)}
    for _ in range(m):
        p, a, b = map(int, input().split())
        if group[a] is not group[b]:
            both = group[a] | group[b]
            for v in both:
                group[v] = both
        print(max(len(g) for g in group.values()))
    """), ("does not restore the largest size when it leaves a draft", """
    n, m = map(int, input().split())
    drafts, order = [[]], {0: []}
    rows = [tuple(map(int, input().split())) for _ in range(m)]
    for j, (p, a, b) in enumerate(rows, 1):
        drafts.append(drafts[p] + [(a, b)])
        order.setdefault(p, []).append(j)
        order.setdefault(j, [])
    answer, largest, stack = [0] * (m + 1), 1, [0]
    while stack:
        j = stack.pop()
        group = {v: {v} for v in range(1, n + 1)}
        for x, y in drafts[j]:
            if group[x] is not group[y]:
                both = group[x] | group[y]
                for v in both:
                    group[v] = both
        largest = max(largest, max(len(g) for g in group.values()))
        answer[j] = largest
        stack.extend(order[j])
    print("\\n".join(map(str, answer[1:])))
    """)],
    hints=[
        "How do drafts 2 and 3 of the sample differ? What do they have in common, and where is it stored?",
        "Draw an arrow from each draft to its copies. The sample gives 0 → 1, 1 → 2, 1 → 3, 3 → 4, 0 → 5, 2 → 6. What shape is that?",
        "The bridges of a draft are exactly those on the way from draft 0 to it. Two neighbouring drafts on this way differ by one bridge.",
        "Walk through the tree of drafts depth first. Going down adds a bridge, going back up removes the one that was added last. A union-find with a log can do both.",
        "Enter draft j: log the hung root and the present largest size, join, update the largest size, store the answer. Then visit all copies of j. Leave j: take the last log entry back, including the largest size.",
        "The largest size cannot be computed backwards, so the log entry is a pair: `(b, largest_before)`.",
    ],
    proof="Every draft except 0 has exactly one source with a smaller number, so the drafts form a tree with root 0, and the bridges of draft j are those on the path from the root to j. The walk keeps this invariant: when it is at draft j, the structure contains exactly the bridges on this path. Entering adds one bridge. Leaving undoes the latest join, which belongs to j, because all copies of j have been entered and left in between. The largest size after a join is the maximum of the old value and the new group's size, since no other group changes. It is restored from the log, so it is right again on the way back. Each draft is entered once, and its answer is read at that moment.",
    complexity="O(n + m log n) time and O(n + m) memory. The walk uses its own stack, because a chain of 2·10^5 drafts is possible.",
    failure="Treating the largest size like the group sizes and forgetting to restore it. A deep draft then leaves its large value behind for its neighbours.",
    transfer_q="A draft may now also be made by merging *all* bridges of two older drafts. Why does the walk no longer work?",
)


def gen_e14(rng, i):
    n = rng.randint(1, 13) if i < 11 else 900
    if i == 11:
        s = "".join(rng.choice("ab") for _ in range(n))
    elif i == 12:
        part = "".join(rng.choice("abc") for _ in range(37))
        s = (part * 30)[:n]
        s = s[:400] + "z" + s[401:]
    else:
        s = "".join(rng.choice("ab" if i % 2 else "abc") for _ in range(n))
    return s + "\n"


exercise(
    id="B10-E14", slot="checkpoint", title="One stamp for the whole banner", family="b10-stamp-savings", skill="suffix-structures", level=2500, minutes=60,
    statement="""
    An engraver has to put a text `s` on a long banner. Engraving one letter takes one minute. To save time, a single rubber stamp may be made. It carries some word `w`, a piece of consecutive letters of the text.

    Wherever `w` occurs in the text, the stamp can be used. Occurrences may overlap, and every one of them counts. The time to make the stamp eats up exactly the gain of one occurrence. So if `w` has length `L` and occurs `k` times, the stamp saves `(k − 1) · L` minutes.

    What is the largest saving that a well-chosen word can bring?
    """,
    input="One line with the text `s`, lowercase letters only.",
    output="The largest saving. It is `0` if no word occurs twice.",
    constraints="1 ≤ |s| ≤ 2·10^5",
    samples=["abcabcab\n", "xyz\n"],
    tests=["a\n", "aa\n", "aaaaaa\n", "abababab\n", "aabaabaabaab\n", "abcdabcdxabcd\n", "abcdefghabcdefgh\n", "aaaabbbbaaaa\n"],
    gen=gen_e14, n=13,
    solution="""
    import sys

    def main():
        s = sys.stdin.readline().strip()
        n = len(s)
        rank = [ord(c) - 96 for c in s]
        order = sorted(range(n), key=rank.__getitem__)
        k = 1
        while True:
            base = max(n, 27) + 1
            key = [rank[i] * base + (rank[i + k] + 1 if i + k < n else 0) for i in range(n)]
            order.sort(key=key.__getitem__)
            rank = [0] * n
            r = 0
            for x, y in zip(order, order[1:]):
                if key[x] != key[y]:
                    r += 1
                rank[y] = r
            if r == n - 1:
                break
            k *= 2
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
        best = 0
        stack = []
        for i in range(1, n + 1):
            start = i
            while stack and stack[-1][1] >= lcp[i]:
                start, height = stack.pop()
                if height * (i - start) > best:
                    best = height * (i - start)
            stack.append((start, lcp[i]))
        print(best)

    main()
    """,
    oracle="""
    from collections import Counter
    s = input()
    best = 0
    for length in range(1, len(s)):
        times = Counter(s[i:i + length] for i in range(len(s) - length + 1))
        best = max(best, (max(times.values()) - 1) * length)
    print(best)
    """,
    wrong=[("looks only for the longest word that occurs twice", """
    s = input()
    best = 0
    for length in range(1, len(s)):
        words = [s[i:i + length] for i in range(len(s) - length + 1)]
        if len(set(words)) < len(words):
            best = length * (max(words.count(w) for w in words) - 1)
    print(best)
    """), ("counts only occurrences that do not overlap", """
    s = input()
    best = 0
    for length in range(1, len(s)):
        for w in {s[i:i + length] for i in range(len(s) - length + 1)}:
            best = max(best, (s.count(w) - 1) * length)
    print(best)
    """), ("counts the first occurrence as a gain too", """
    s = input()
    best = 0
    for length in range(1, len(s)):
        words = [s[i:i + length] for i in range(len(s) - length + 1)]
        k = max(words.count(w) for w in words)
        if k > 1:
            best = max(best, k * length)
    print(best)
    """)],
    hints=[
        "Compare a short word that occurs often with a long word that occurs twice. Neither kind always wins. In `aaaaaa`, which length is best?",
        "Write the endings of `abcabcab` in sorted order: ab, abcab, abcabcab, b, bcab, bcabcab, cab, cabcab. The word `ab` begins the first three. How many common-prefix values lie between these three?",
        "A word of length L that occurs k times begins k neighbouring endings. So there are k − 1 neighbouring common-prefix values, and all of them are at least L.",
        "The saving (k − 1) · L is the area of a rectangle under the list of common-prefix values. You are looking for the largest one.",
        "Sort the endings (doubling), compute the common-prefix list, then scan it with a stack of (start, height) with growing heights. When a lower value arrives, close the higher rectangles and measure their areas.",
        "Put a 0 at the end of the list so that all rectangles are closed: `while stack and stack[-1][1] >= lcp[i]: start, height = stack.pop()`.",
    ],
    proof="Let w have length L ≥ 1 and k ≥ 2 occurrences. The endings that begin with w are neighbours in sorted order, and each neighbouring pair among them shares at least L letters. So there is a rectangle of width k − 1 and height L under the list, and the largest area is at least the saving. Conversely, take a rectangle of width c and height L ≥ 1. The c + 1 endings around it all share their first L letters, since the common prefix of two endings is the smallest value between them. These letters form a word of length L with at least c + 1 occurrences, so its saving is at least c · L. Therefore both maxima are equal. The stack finds, for every value, the widest stretch in which no value is smaller, and the largest rectangle has such a stretch.",
    complexity="O(n log² n) for the sorted endings, O(n) for the common prefixes and for the stack. The saving can reach about n²/4 = 10^10, so use 64-bit integers.",
    failure="Taking the longest repeated word. In `aabaabaabaab` a shorter word with more occurrences saves more.",
    transfer_q="The banner consists of several separate texts, and a word may not run from one into the next. What do you change before sorting, and which values in the list need care?",
)


def gen_e15(rng, i):
    n = rng.randint(1, 9) if i < 10 else [255, 1024, 1500][i - 10]
    letters = "rgb" if i % 2 else "rg"
    a = "".join(rng.choice(letters) for _ in range(n))
    if i % 3 == 0:
        r = rng.randrange(n)
        b = a[r:] + a[:r]
    else:
        b = "".join(rng.choice(letters) for _ in range(n))
    return f"{a}\n{b}\n"


exercise(
    id="B10-E15", slot="checkpoint", title="Two rings of a lock", family="b10-ring-alignment", skill="convolution", level=2450, minutes=55,
    statement="""
    A puzzle lock has a fixed outer ring and a movable inner ring. Each ring has `n` fields, and each field is red, green or blue. The fields are numbered 0 to n − 1 clockwise from the top. Field 0 of the inner ring starts next to field 0 of the outer one.

    If the inner ring is turned clockwise by `r` steps, its field `j` comes to stand next to the outer field `(j + r) mod n`. A pair of neighbouring fields *fits* if both have the same colour.

    Find the largest number of fitting pairs that a turn can produce, and the smallest `r` from 0 to n − 1 that produces it.
    """,
    input="First line: the colours of the outer fields 0 … n − 1. Second line: the colours of the inner ones. The letters are `r`, `g` and `b`.",
    output="Two integers: the largest number of fitting pairs, and the smallest `r`.",
    constraints="1 ≤ n ≤ 10^5. Both lines have the same length.",
    samples=["rrgb\ngbrr\n", "rgb\nrgb\n"],
    tests=["r\nr\n", "r\nb\n", "rg\ngr\n", "rrrr\nrrrr\n", "rgrg\ngrgr\n", "rrgrb\nbrrgr\n", "rbbbbbb\nbbbbbbr\n", "ggb\nrrg\n"],
    gen=gen_e15, n=13,
    solution="""
    import sys

    MOD = 998244353

    def main():
        outer, inner = sys.stdin.read().split()
        n = len(outer)
        size = 2
        while size < 2 * n - 1:
            size *= 2
        half = size // 2
        root = pow(3, (MOD - 1) // size, MOD)
        powers = [1] * half
        for i in range(1, half):
            powers[i] = powers[i - 1] * root % MOD
        # factors for each round, and their inverses: w^(-i) = -w^(half - i)
        back = [1] + [MOD - x for x in powers[:0:-1]]
        rounds, step = [], 1
        while step < size:
            rounds.append(([x for x in powers[::step] for _ in range(step)],
                           [x for x in back[::step] for _ in range(step)]))
            step *= 2

        def forward(a):
            for factors, _ in rounds:
                left, right = a[:half], a[half:]
                a[0::2] = [(x + y) % MOD for x, y in zip(left, right)]
                a[1::2] = [(x - y) * f % MOD for x, y, f in zip(left, right, factors)]

        # the places of a transformed list are in a different order, but the same one for all lists
        total = [0] * size
        for colour in "rgb":
            fa, fb = [0] * size, [0] * size
            for i in range(n):
                if outer[i] == colour:
                    fa[i] = 1
                if inner[i] == colour:
                    fb[n - 1 - i] = 1
            forward(fa)
            forward(fb)
            total = [(t + x * y) % MOD for t, x, y in zip(total, fa, fb)]
        # undo the rounds in reverse order
        for _, factors in reversed(rounds):
            left = total[0::2]
            right = [y * f % MOD for y, f in zip(total[1::2], factors)]
            total = [x + y for x, y in zip(left, right)] + [x - y for x, y in zip(left, right)]
        shrink = pow(size, MOD - 2, MOD)
        fits = [0] * n
        for s in range(2 * n - 1):
            fits[(s + 1) % n] += total[s] * shrink % MOD
        best = max(fits)
        print(best, fits.index(best))

    main()
    """,
    oracle="""
    outer, inner = input(), input()
    n = len(outer)
    best = (-1, 0)
    for r in range(n):
        turned = inner[n - r:] + inner[:n - r]
        fits = sum(x == y for x, y in zip(outer, turned))
        if fits > best[0]:
            best = (fits, r)
    print(*best)
    """,
    wrong=[("turns the inner ring the other way", """
    outer, inner = input(), input()
    n = len(outer)
    fits = [sum(outer[i] == inner[(i + r) % n] for i in range(n)) for r in range(n)]
    print(max(fits), fits.index(max(fits)))
    """), ("shifts the inner ring without going around", """
    outer, inner = input(), input()
    n = len(outer)
    fits = [sum(outer[j + r] == inner[j] for j in range(n - r)) for r in range(n)]
    print(max(fits), fits.index(max(fits)))
    """), ("reports the largest best turn", """
    outer, inner = input(), input()
    n = len(outer)
    fits = [sum(outer[(j + r) % n] == inner[j] for j in range(n)) for r in range(n)]
    print(max(fits), n - 1 - fits[::-1].index(max(fits)))
    """)],
    hints=[
        "Look at one colour alone. When does a red outer field i stand next to a red inner field j?",
        "In the sample, outer `rrgb` and inner `gbrr`. The red outer fields are 0 and 1, the red inner ones 2 and 3. List i − j modulo 4 for all four pairs. Which r appears twice?",
        "The number of fitting pairs for r is the number of pairs (i, j) of the same colour with i − j ≡ r modulo n. Add up the three colours.",
        "Pairs with a given sum can be counted for all sums at once with a fast product. Mirror the inner ring to turn the difference into a sum.",
        "For each colour: A[i] = 1 for outer fields, B[n − 1 − j] = 1 for inner fields. Multiply with a transform of size ≥ 2n − 1. Position s belongs to r = (s + 1) mod n. Add both positions that belong to the same r.",
        "The three products can be added while they are still transformed. Then one inverse transform is enough: `total[x] += fa[x] * fb[x]`.",
    ],
    proof="Turned by r, inner field j stands next to outer field i exactly if i ≡ j + r. So the number of fits is the number of equal-coloured pairs with i − j ≡ r modulo n, and each pair has one of three colours. In the product for one colour, a pair (i, j) contributes to position s = i + n − 1 − j. Then i − j = s − (n − 1), which is congruent to s + 1. The positions s range from 0 to 2n − 2, so the chosen size avoids unwanted wrapping, and folding by (s + 1) mod n collects exactly the pairs of one r. Adding transformed lists equals adding the lists, because the transform is linear. The counts are at most n, far below the modulus. The first position of the maximum is the smallest r.",
    complexity="O(n log n): six forward transforms and one inverse transform of size below 4n. The program leaves the transformed lists in a mixed order, which is the same for all of them, and undoes its rounds backwards. This saves sorting the places. Comparing all n turns directly costs O(n²), 10^10 steps.",
    failure="Mixing up the direction. The largest number of fits is then still right, because all turns are tried, but the reported r belongs to the opposite turn.",
    transfer_q="Some fields are white and fit every colour. How do you count the fits for each r now, and how many products do you need?",
)

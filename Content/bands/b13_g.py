from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e11(rng, i):
    n = rng.randint(3, 6) if i < 12 else 11
    good = [(j, j + 1) for t in range(n) for j in range(t % 2, n - 1, 2)]      # odd-even rounds sort
    if i % 4 == 0:
        net = good[:]
    elif i % 4 == 1:
        net = good[:]
        net.pop(rng.randrange(len(net)))
    elif i % 4 == 2:
        # reverse is sorted by the first gates, the rest is random
        net = [(j, n - 1 - j) for j in range(n // 2)]
        net += [tuple(sorted(rng.sample(range(n), 2))) for _ in range(rng.randint(0, n))]
    else:
        net = [tuple(sorted(rng.sample(range(n), 2))) for _ in range(rng.randint(n, 3 * n))]
    return f"{n} {len(net)}\n" + "".join(f"{a + 1} {b + 1}\n" for a, b in net)


E11_FLAWED = r"""
n, m = map(int, input().split())
row = list(range(n, 0, -1))
for _ in range(m):
    i, j = map(int, input().split())
    if row[i - 1] > row[j - 1]:
        row[i - 1], row[j - 1] = row[j - 1], row[i - 1]
print("SORTS" if row == sorted(row) else "FAILS")
"""

exercise(
    id="B13-E11", slot="contrast", title="If it survives the worst case", family="b13-break-the-sorter", skill="problem-setting", level=3000, minutes=60,
    statement="""
    Parcels lie on `n` parallel belts, one per belt. A sorting line consists of `m` gates that work one after another. Gate `i j` with i < j compares the parcels on belts `i` and `j` and puts the lighter one on belt `i` and the heavier one on belt `j`. The gates are fixed. They do not react to earlier results. The line *sorts* if every possible arrangement of parcels ends with rising weights from belt 1 to belt `n`.

    A tester claims: "The worst arrangement is the completely reversed one. A line that sorts this one sorts everything." The program below is built on this claim. When all gates join neighbouring belts, the claim is even a theorem. **For general gates it is false.** Supply one legal line for which the program gives a wrong answer. Then write a program that is always right.
    """,
    input="First line `n` and `m`. Then `m` lines `i j`, the gates in their order.",
    output="`SORTS` if every arrangement ends up sorted, otherwise `FAILS`.",
    constraints="2 ≤ n ≤ 16, 0 ≤ m ≤ 200, 1 ≤ i < j ≤ n",
    samples=["3 3\n1 2\n2 3\n1 2\n"],
    tests=["2 0\n", "2 1\n1 2\n", "3 1\n1 3\n", "3 3\n1 3\n1 2\n2 3\n", "3 3\n1 2\n1 3\n2 3\n", "4 5\n1 2\n3 4\n1 3\n2 4\n2 3\n", "4 4\n1 2\n3 4\n1 3\n2 4\n", "4 2\n1 4\n2 3\n", "5 9\n1 2\n4 5\n3 5\n3 4\n2 5\n1 4\n1 3\n2 4\n2 3\n",
           "4 6\n1 4\n2 3\n1 3\n2 4\n1 2\n3 4\n", "4 4\n2 4\n1 3\n3 4\n1 2\n"],
    gen=gen_e11, n=14,
    flawed=E11_FLAWED,
    valid=r"""
    import sys
    try:
        rows = [[int(x) for x in r.split()] for r in sys.stdin.read().strip().split("\n")]
        n, m = rows[0]
        ok = 2 <= n <= 16 and 0 <= m <= 200 and len(rows) == m + 1
        ok = ok and all(len(r) == 2 and 1 <= r[0] < r[1] <= n for r in rows[1:])
    except (ValueError, IndexError):
        ok = False
    print("valid" if ok else "invalid: need m gates i j with 1 <= i < j <= n")
    """,
    solution=r"""
    import sys

    def main():
        data = list(map(int, sys.stdin.read().split()))
        n, m = data[0], data[1]
        size = 1 << n
        everything = (1 << size) - 1
        belt = []
        for b in range(n):                  # bit r of belt[b]: is parcel b heavy in arrangement r?
            half = 1 << b
            block = ((1 << half) - 1) << half
            width = 2 * half
            while width < size:
                block |= block << width
                width *= 2
            belt.append(block)
        for g in range(2, 2 + 2 * m, 2):
            i, j = data[g] - 1, data[g + 1] - 1
            belt[i], belt[j] = belt[i] & belt[j], belt[i] | belt[j]
        bad = any(x & (everything ^ y) for x, y in zip(belt, belt[1:]))
        print("FAILS" if bad else "SORTS")

    main()
    """,
    oracle=r"""
    from itertools import permutations, product
    n, m = map(int, input().split())
    gates = [tuple(int(x) - 1 for x in input().split()) for _ in range(m)]
    starts = permutations(range(n)) if n <= 6 else product((0, 1), repeat=n)
    answer = "SORTS"
    for start in starts:
        row = list(start)
        for i, j in gates:
            if row[i] > row[j]:
                row[i], row[j] = row[j], row[i]
        if any(x > y for x, y in zip(row, row[1:])):
            answer = "FAILS"
            break
    print(answer)
    """,
    wrong=[("tests only the reversed arrangement", E11_FLAWED),
           ("demands only that every pair of belts has a gate somewhere", r"""
    n, m = map(int, input().split())
    pairs = {tuple(map(int, input().split())) for _ in range(m)}
    print("SORTS" if len(pairs) == n * (n - 1) // 2 else "FAILS")
    """), ("tests the reversed arrangement and all shifts of it", r"""
    n, m = map(int, input().split())
    gates = [tuple(int(x) - 1 for x in input().split()) for _ in range(m)]
    fine = True
    for s in range(n):
        row = [(s - x) % n for x in range(n)]
        for i, j in gates:
            if row[i] > row[j]:
                row[i], row[j] = row[j], row[i]
        fine = fine and row == sorted(row)
    print("SORTS" if fine else "FAILS")
    """)],
    hints=[
        "For the counterexample try three belts. Which single gate already sorts the reversed row 3 2 1?",
        "The gate 1–3 turns 3 2 1 into 1 2 3. Now let 2 1 3 run through the same line. What comes out?",
        "For the correct program you cannot test 16! arrangements. Show that arrangements with only light and heavy parcels are enough. If a line leaves a heavier parcel before a lighter one, call everything from the heavier one upwards *heavy*.",
        "So 2^n arrangements of zeros and ones remain, at most 65536. For a gate on zeros and ones, belt i gets *both are 1* and belt j gets *at least one is 1*.",
        "Keep one long bit row per belt, with one bit for each of the 2^n arrangements. A gate is one AND and one OR on whole bit rows. At the end look for an arrangement with a 1 on belt i and a 0 on belt i + 1.",
        "`belt[i], belt[j] = belt[i] & belt[j], belt[i] | belt[j]` and finally `belt[i] & ~belt[i + 1]` for all i.",
    ],
    proof="""
    **Counterexample to the claim.** Three belts and the single gate 1–3. The reversed row 3 2 1 becomes 1 2 3. The row 2 1 3 stays 2 1 3.

    **Lemma (two kinds are enough).** If a line fails on some arrangement, it fails on one with only two different weights. Let f be a function that never decreases. Then min(f(x), f(y)) = f(min(x, y)), and the same holds for max. So if the arrangement x₁ … x_n ends as y₁ … y_n, then f(x₁) … f(x_n) ends as f(y₁) … f(y_n): this is true for each gate, hence for the whole line. Now let the line fail on x, with y_i > y_{i+1}. Choose f(t) = 1 for t ≥ y_i and 0 otherwise. The arrangement f(x₁) … f(x_n) consists of zeros and ones, and it ends with a 1 on belt i and a 0 on belt i+1. The line fails on it.

    In the other direction, a line that fails on zeros and ones fails on some arrangement, since equal weights are allowed. If all weights must differ, number the zeros 1, 2, … and the ones after them. With f as above the result shows a heavy parcel before a light one.

    **Program.** The initial bit rows list all 2^n arrangements. For zeros and ones the minimum is AND and the maximum is OR. The final test finds a neighbouring pair 1, 0, and a row of zeros and ones is unsorted exactly if such a pair exists.

    **Why the claim is a theorem for neighbouring belts.** Run the reversed row y and any other row x side by side. At every moment this holds: if i < j and x_i > x_j, then y_i > y_j. At the start it is true, because y is reversed. Look at a gate on belts k and k + 1, and at a belt j to the right of both. If the smaller of x_k, x_{k+1} is above x_j, both are, so both y-values are above y_j, and so is the smaller one. If the larger one is above x_j, one of them is, and then the larger y-value is above y_j. Belts to the left work in the same way. So when y ends sorted, x has no wrong pair either. A gate between distant belts k and l has a belt j between them. There x_l > x_j is not a wrong pair and says nothing about y, and the argument breaks. The counterexample uses exactly this.
    """,
    complexity="O((m + n)·2^n / 64) word operations, about 200 · 1024 for the largest input, and O(n·2^n / 64) words of memory.",
    failure="Testing a few hundred random arrangements. A line can fail on a single one of the 65536 zero-one arrangements, and random tests will usually miss it.",
    transfer_q="How many arrangements must any correct test method look at in the worst case, if it may only observe results? Can you build a line that fails on exactly one zero-one arrangement?",
)


def gen_e12(rng, i):
    size = rng.randint(3, 11)
    n = rng.randint(1, 7)
    rows = []
    for _ in range(n):
        s = rng.randrange(size)
        length = rng.randint(0, size - 1) if i % 3 == 0 else rng.randint(size // 3, max(size // 3, 2 * size // 3)) if i % 3 == 1 else rng.randint(0, size // 3)
        rows.append(f"{s} {(s + length) % size}\n")
    return f"{n} {size}\n" + "".join(rows)


exercise(
    id="B13-E12", slot="contrast", title="One camera fewer than needed", family="b13-ring-stabbing", skill="proof-repair", level=3060, minutes=75,
    statement="""
    A ring-shaped corridor has positions 0 to `L − 1`; after `L − 1` comes 0 again. There are `n` exhibits. Exhibit `i` can be seen from the positions s_i, s_i + 1, …, e_i, walking in the direction of rising numbers and passing from `L − 1` to 0 if necessary. Cameras are mounted at positions. Each exhibit must be seen by at least one camera. What is the smallest number of cameras?

    For a **straight** corridor there is a theorem: the smallest number of cameras equals the largest number of exhibits whose stretches do not share a position, two by two. The author of the program below writes: "A ring is locally straight, so the theorem holds here as well," and computes the largest number of such exhibits, correctly. **The claim is false on a ring.** Supply one legal input for which the printed number is wrong. Then write a correct program.
    """,
    input="First line `n` and `L`. Then `n` lines `s_i e_i`.",
    output="The smallest number of cameras.",
    constraints="1 ≤ n ≤ 2·10^5, 1 ≤ L ≤ 10^9, 0 ≤ s_i, e_i < L. A stretch with s_i = e_i is a single position.",
    samples=["4 12\n1 4\n3 6\n8 10\n11 2\n"],
    tests=["1 1\n0 0\n", "3 6\n0 3\n2 5\n4 1\n", "2 5\n4 0\n1 3\n", "5 10\n0 4\n2 6\n4 8\n6 0\n8 2\n", "3 9\n0 0\n3 3\n6 6\n", "4 8\n1 0\n2 1\n5 4\n7 6\n", "2 1000000000\n999999999 0\n5 7\n", "4 6\n4 0\n5 1\n1 2\n3 4\n"],
    gen=gen_e12, n=14,
    flawed=r"""
    n, L = map(int, input().split())
    arcs = []
    for _ in range(n):
        s, e = map(int, input().split())
        arcs.append((s, s + (e - s) % L))
    line = sorted(arcs + [(s + L, e + L) for s, e in arcs], key=lambda a: a[1])
    best = 0
    for s, e in arcs:                       # the largest group of separate stretches that contains this one
        count, last = 1, e
        for a, b in line:
            if a > last and b < s + L:
                count += 1
                last = b
        best = max(best, count)
    print(best)
    """,
    valid=r"""
    import sys
    try:
        rows = [[int(x) for x in r.split()] for r in sys.stdin.read().strip().split("\n")]
        n, L = rows[0]
        ok = 1 <= n <= 200000 and 1 <= L <= 10 ** 9 and len(rows) == n + 1
        ok = ok and all(len(r) == 2 and 0 <= r[0] < L and 0 <= r[1] < L for r in rows[1:])
    except (ValueError, IndexError):
        ok = False
    print("valid" if ok else "invalid: need n lines s e with 0 <= s, e < L")
    """,
    solution=r"""
    import sys
    from bisect import bisect_right

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, L = data[0], data[1]
        arcs = sorted((s, s + (e - s) % L) for s, e in zip(data[2::2], data[3::2]))
        line = arcs + [(s + L, e + L) for s, e in arcs] + [(s + 2 * L, e + 2 * L) for s, e in arcs]
        size = len(line)
        starts = [s for s, _ in line]
        ends = [e for _, e in line] + [1 << 60]
        first = [size] * (size + 1)         # among the stretches from this index on: the one that ends first
        for i in range(size - 1, -1, -1):
            first[i] = i if ends[i] <= ends[first[i + 1]] else first[i + 1]
        jump = [[first[bisect_right(starts, ends[i])] for i in range(size)] + [size]]
        while 1 << len(jump) <= n:
            last = jump[-1]
            jump.append([last[x] for x in last])
        best = n
        for i in range(n):                  # one camera stands at the end of stretch i
            limit, at, count = ends[i] + L, i, 1
            for level in range(len(jump) - 1, -1, -1):
                if ends[jump[level][at]] < limit:
                    at = jump[level][at]
                    count += 1 << level
            best = min(best, count)
        print(best)

    main()
    """,
    oracle=r"""
    from itertools import combinations
    n, L = map(int, input().split())
    arcs = [tuple(map(int, input().split())) for _ in range(n)]
    if L <= 12:
        places = range(L)
    else:
        places = sorted({e for _, e in arcs})
    seen = [sum(1 << i for i, (s, e) in enumerate(arcs) if (p - s) % L <= (e - s) % L) for p in places]
    for k in range(1, n + 1):
        if any(sum(1 << i for i in range(n) if any(seen[c] >> i & 1 for c in group)) == (1 << n) - 1 for group in combinations(range(len(seen)), min(k, len(seen)))):
            print(k)
            break
    """,
    wrong=[("cuts the ring at position 0 and starts there", r"""
    n, L = map(int, input().split())
    arcs = []
    for _ in range(n):
        s, e = map(int, input().split())
        arcs.append((s, s + (e - s) % L))
    first = min(e for _, e in arcs)
    count, last = 1, first
    for s, e in sorted(arcs + [(s + L, e + L) for s, e in arcs], key=lambda a: a[1]):
        if s > last and not s <= first + L <= e and s < first + L:
            count += 1
            last = e
    print(count)
    """), ("mounts a camera where most unseen exhibits are visible", r"""
    n, L = map(int, input().split())
    arcs = [tuple(map(int, input().split())) for _ in range(n)]
    left, count = arcs[:], 0
    while left:
        p = max(sorted({e for _, e in left}), key=lambda p: sum((p - s) % L <= (e - s) % L for s, e in left))
        left = [(s, e) for s, e in left if not (p - s) % L <= (e - s) % L]
        count += 1
    print(count)
    """)],
    hints=[
        "On a straight corridor, stretches that meet two by two always have a common position. Try to draw three stretches on a ring that meet two by two but have no position in common.",
        "Take L = 6 and the stretches 0–3, 2–5 and 4–1. Each pair shares a position. How many cameras are needed?",
        "For the correct program: a camera can be moved forward until it stands at the end of a stretch that it sees, and it loses nothing. If one camera is fixed, the ring is cut open there and the rest is a straight corridor.",
        "On the straight rest the best next camera is forced: the smallest end among all stretches that start after the last camera. So each end has one *next* end. Trying every first camera and following these links is right but can take n² steps.",
        "Unroll the ring three times and sort by start. Compute the next link for each stretch and tables for 1, 2, 4, 8, … links. For each first camera count the links that stay before one full turn. The smallest count plus one is the answer.",
        "The next link of stretch i is `first[bisect_right(starts, ends[i])]`, where `first[x]` is the stretch with the smallest end from index x on. Follow a table entry only if the end reached is below `ends[i] + L`.",
    ],
    proof="""
    **Counterexample.** L = 6 with 0–3, 2–5, 4–1. The first two share 2 and 3, the last two 4 and 5, the first and the last 0 and 1. So no two are separate, and the flawed program prints 1. No position lies in all three, so 2 cameras are needed. The straight-line proof takes the stretch that ends first; everything that meets it must contain its end. On a ring nothing ends *first*, and a stretch can meet another one from the other side.

    **Normal form.** Take a best set of cameras. Move a camera forward until it reaches the first end of a stretch that it sees. It still sees all of them. So some best set has every camera at an end.

    **Forced continuation.** Fix a camera at p = e_i and unroll the ring from p to p + L, where the same camera stands again. Suppose the last camera so far is at q. Look at the stretches that start after q. Let x be the smallest end among them. If x ≥ p + L, every stretch that starts in (q, p + L] ends at or after p + L, so the camera at p sees it, and we are finished. Otherwise the stretch with end x lies inside (q, p + L), so another camera is needed at a position ≤ x. Among all these positions x is the best: every unseen stretch that starts at or before x also ends at x or later, so it is seen from x, and a later camera leaves no more work for the rest. By induction the number of links is the smallest possible for this first camera.

    **All first cameras.** Some best set contains a camera at an end e_i. The program tries all n of them and takes the smallest count. Links always increase the end, so the condition *end < p + L* is true for a first part of the links and false afterwards, and the doubling tables find the border. Three copies of the ring are enough, because p < 2L and all positions used stay below 3L.
    """,
    complexity="O(n log n) time and memory, with at most 18 tables of 3n links. Positions stay below 3·10^9 and need 64-bit integers.",
    failure="Cutting the ring at a fixed place, for example at the smallest end. A best set need not have a camera there, and the result can be one too large.",
    transfer_q="The two numbers can differ on a ring. Can they differ by more than 1? Try to prove a bound from the argument with one fixed camera.",
)

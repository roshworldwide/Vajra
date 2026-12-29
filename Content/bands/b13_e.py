from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e07(rng, i):
    n = rng.randint(3, 14) if i < 11 else 400
    m = rng.randint(1, max(1, n // 2)) if i < 11 else 9
    kinds = [2, 3, 4][i % 3]
    song = [rng.randint(1, kinds) for _ in range(n)]
    if i % 2:
        at = rng.randint(0, n - m)
        names = rng.sample(range(5, 5 + 2 * kinds), kinds)
        poem = [names[x - 1] for x in song[at:at + m]]
    else:
        poem = [rng.randint(1, kinds) for _ in range(m)]
    if i == 12:
        song = [1 + (t % 3) for t in range(n)]
        poem = [7, 8, 9, 7, 8, 9, 7]
        m = 7
    return f"{n} {m}\n{' '.join(map(str, song))}\n{' '.join(map(str, poem))}\n"


E07 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m = data[0], data[1]

    def shape(row):                     # distance to the previous line with the same rhyme, 0 if there is none
        last, out = {}, []
        for i, x in enumerate(row):
            out.append(i - last[x] if x in last else 0)
            last[x] = i
        return out

    song, poem = shape(data[2:2 + n]), shape(data[2 + n:2 + n + m])

    def fits(back, q):                  # may a line with this distance follow q matched lines?
        return (back if back <= q else 0) == poem[q]

    border = [0] * m
    for i in range(1, m):
        q = border[i - 1]
        while not fits(poem[i], q):
            q = border[q - 1]
        border[i] = q + 1
    found, q = [], 0
    for i, back in enumerate(song):
        if q == m:
            q = border[m - 1]
        while not fits(back, q):
            q = border[q - 1]
        q += 1
        if q == m:
            found.append(i - m + 2)
    print(len(found))
    print(*found)

main()
"""
# For m = 1 the border of the full poem is 0, and position 0 accepts every line.

exercise(
    id="B13-E07", slot="guided", title="The same rhyme in another language", family="b13-rhyme-shape", skill="idea-composition", level=3000, minutes=65,
    statement="""
    Every line of a long song ends in a rhyme sound, and sounds are written as numbers. So the song is a row of `n` numbers. A short poem is a row of `m` numbers in the same way.

    The poem was translated, so its sounds have changed. A stretch of `m` lines of the song has the **same rhyme pattern** as the poem if there is a dictionary that turns the poem's sounds into the sounds of the stretch: equal sounds stay equal, and different sounds stay different. For example, 7 7 2 has the pattern of 1 1 5, but not of 1 1 1 and not of 1 5 5.

    Find all stretches with the pattern of the poem.
    """,
    input="First line `n` and `m`. Second line the song. Third line the poem.",
    output="First line: the number of such stretches. Second line: the numbers of their first lines in rising order (empty if there are none).",
    constraints="1 ≤ m ≤ n ≤ 5·10^5, all sounds are between 1 and 10^9",
    samples=["9 4\n3 1 3 1 2 1 2 2 5\n8 4 8 4\n"],
    tests=["1 1\n5\n9\n", "4 1\n1 2 2 3\n7\n", "6 3\n1 1 1 1 1 1\n2 2 2\n", "6 3\n1 2 3 4 5 6\n9 9 1\n", "7 3\n1 2 1 3 1 2 2\n5 6 7\n", "8 4\n1 1 2 2 1 1 3 3\n4 4 9 9\n",
           "8 3\n1 2 2 1 3 3 1 1\n6 5 5\n", "10 5\n1 2 1 2 1 2 1 1 2 1\n3 4 3 4 3\n"],
    gen=gen_e07, n=13,
    solution=E07,
    oracle=r"""
    n, m = map(int, input().split())
    song = list(map(int, input().split()))
    poem = list(map(int, input().split()))
    found = []
    for s in range(n - m + 1):
        there, back = {}, {}
        if all(there.setdefault(a, b) == b and back.setdefault(b, a) == a for a, b in zip(poem, song[s:s + m])):
            found.append(s + 1)
    print(len(found))
    print(*found)
    """,
    wrong=[("lets two different sounds of the poem become the same sound", r"""
    n, m = map(int, input().split())
    song = list(map(int, input().split()))
    poem = list(map(int, input().split()))
    found = []
    for s in range(n - m + 1):
        there = {}
        if all(there.setdefault(a, b) == b for a, b in zip(poem, song[s:s + m])):
            found.append(s + 1)
    print(len(found))
    print(*found)
    """), ("compares the distances without checking whether the earlier line is still inside the stretch",
           swap(E07, "(back if back <= q else 0) == poem[q]", "back == poem[q]").replace("while not fits(back, q):", "while q and not fits(back, q):").replace(
               "while not fits(poem[i], q):", "while q and not fits(poem[i], q):")),
           ("starts from zero after a full match", swap(E07, "q = border[m - 1]", "q = 0"))],
    hints=[
        "The names of the sounds do not matter. Which facts about a line remain when you forget all names?",
        "Write for each line how many lines back the same sound last occurred, or 0. For 8 4 8 4 this gives 0 0 2 2. For the stretch 1 3 1 2 it gives 0 0 2 0. What happens to these numbers when a stretch starts in the middle of the song?",
        "Two rows have the same pattern exactly when their distance rows are equal, where a distance that leads out of the stretch counts as 0.",
        "So you look for one row of numbers inside another, with a comparison that depends on the number q of lines already matched. The border method for exact search works for this comparison as well.",
        "Compute the distances for song and poem. A distance d after q matched lines is read as d if d ≤ q, and as 0 otherwise. Build the border table of the poem with this rule, then run through the song and fall back along the borders.",
        "`fits(d, q)` is `(d if d <= q else 0) == poem_distance[q]`. For q = 0 it is always true, so the loop `while not fits(d, q): q = border[q - 1]` ends.",
    ],
    proof="""
    For a row x and a position i let d(i) be the distance to the previous equal entry, or 0 if there is none.

    **Lemma 1.** Rows x and y of equal length have the same pattern exactly when their distance rows are equal. If a dictionary exists, equal entries of x are at the same places as equal entries of y, so the distances agree. In the other direction, let the distances be equal. By induction on i, x_i = x_j ⇔ y_i = y_j for all j < i. If d(i) = 0, both entries are new. Otherwise x_i equals x at place i − d(i), y_i equals y at the same place, and the claim holds for this earlier place. So the assignment x_i → y_i is a dictionary in both directions.

    **Lemma 2.** *Same pattern* is an equivalence relation, and if x and y have the same pattern, so have the parts of x and y at the same places. Both follow from the definition with a dictionary.

    **Why borders work.** Let border(q) be the greatest b < q such that the first b lines of the poem have the same pattern as the last b of its first q lines. Suppose the last q lines of the song match the first q of the poem, and the next line does not fit. Any shorter match of length b + 1 needs that the last b lines of the song match the first b of the poem. By Lemma 2 the last b lines of the song have the same pattern as the last b of the first q lines of the poem. So b must be one of the values border(q), border(border(q)), …, and the program tries them from the largest down. For exact search the same argument is used; it needs nothing but Lemma 2. The same reasoning applies to building the table.

    **The test.** Inside a stretch in which q lines came before, a distance d ≤ q points into the stretch and stays, and a larger one points outside and counts as 0. In the poem's own prefix this is automatic, since d(q) ≤ q. So `fits` compares the correct distances, and with Lemma 1 the search is exact.
    """,
    complexity="O(n + m) expected time with a dictionary for the last positions. Each fallback lowers q, and q rises by one per line. O(n + m) memory.",
    failure="Comparing ready-made distance rows of the song. A line whose partner lies before the stretch must count as new, so the same line needs different values in different stretches.",
    transfer_q="Now the lines are heights of notes, and two melodies match if the same positions are higher and lower. Which small amount of information about each note replaces the distance?",
)


def gen_e08(rng, i):
    m = rng.randint(1, 5) if i < 11 else 9
    n = rng.randint(1, 9) if i < 11 else 60
    p = [0.25, 0.4, 0.55][i % 3] if i < 11 else 0.3
    return f"{n} {m}\n" + "".join("".join("1" if rng.random() < p else "0" for _ in range(m)) + "\n" for _ in range(n))


exercise(
    id="B13-E08", slot="guided", title="The smallest suite that kills every mutant", family="b13-mutant-suite", skill="problem-setting", level=3040, minutes=60,
    statement="""
    You are preparing a programming task. You have written `m` *mutants*: programs that contain one typical mistake each. You also have `n` candidate tests. For every test you know which mutants fail on it. A mutant is killed by a suite if it fails on at least one test of the suite.

    The judge should run quickly, so the suite should be small. Find the smallest number of tests that kills all mutants, and the number of different suites of this size. Tests are numbered, so two tests that kill the same mutants are still different tests. A suite is a set; the order does not matter.
    """,
    input="First line `n` and `m`. Then `n` lines of `m` characters. Character `j` of line `i` is `1` if mutant `j` fails on test `i`.",
    output="The smallest size and the number of suites of this size modulo 1,000,000,007. If some mutant survives all tests, print `-1`.",
    constraints="1 ≤ n ≤ 10^5, 1 ≤ m ≤ 18",
    samples=["5 3\n110\n011\n001\n100\n001\n", "2 3\n110\n010\n"],
    tests=["1 1\n1\n", "1 1\n0\n", "3 1\n1\n1\n1\n", "4 2\n10\n10\n01\n01\n", "4 4\n1000\n0100\n0010\n0001\n", "6 4\n1100\n0011\n1010\n0101\n1110\n0111\n", "5 3\n000\n000\n111\n111\n110\n"],
    gen=gen_e08, n=13,
    solution=r"""
    import sys

    def main():
        rows = sys.stdin.read().split()
        n, m = int(rows[0]), int(rows[1])
        inside = [0] * (1 << m)             # inside[S]: tests that kill only mutants from S
        for row in rows[2:2 + n]:
            inside[int(row, 2)] += 1
        for b in range(m):
            for s in range(1 << m):
                if s >> b & 1:
                    inside[s] += inside[s ^ (1 << b)]
        sign = [1 if bin(s).count("1") % 2 == m % 2 else -1 for s in range(1 << m)]
        power = sign[:]
        orders = 1
        for size in range(1, m + 1):
            power = [p * c for p, c in zip(power, inside)]
            orders *= size
            lists = sum(power)              # exact: lists of `size` tests that kill everything
            if lists:
                print(size, lists // orders % 1_000_000_007)
                return
        print(-1)

    main()
    """,
    oracle=r"""
    from itertools import combinations
    n, m = map(int, input().split())
    tests = [int(input(), 2) for _ in range(n)]
    full = (1 << m) - 1
    if n <= 9:
        for size in range(1, n + 1):
            good = 0
            for suite in combinations(tests, size):
                killed = 0
                for t in suite:
                    killed |= t
                good += killed == full
            if good:
                print(size, good % (10 ** 9 + 7))
                break
        else:
            print(-1)
    else:
        # table over (number of tests chosen, mutants killed), test by test
        table = [{0: 1}] + [{} for _ in range(m)]
        for t in tests:
            for size in range(m, 0, -1):
                for killed, ways in list(table[size - 1].items()):
                    table[size][killed | t] = table[size].get(killed | t, 0) + ways
        size = next((s for s in range(1, m + 1) if table[s].get(full)), None)
        print(-1 if size is None else f"{size} {table[size][full] % (10 ** 9 + 7)}")
    """,
    wrong=[("always adds the test that kills most of the remaining mutants", r"""
    n, m = map(int, input().split())
    tests = [int(input(), 2) for _ in range(n)]
    left, size, ways = (1 << m) - 1, 0, 1
    while left:
        gain = max(bin(t & left).count("1") for t in tests)
        if gain == 0:
            break
        best = [t for t in tests if bin(t & left).count("1") == gain]
        ways *= len(best)
        left &= ~best[0]
        size += 1
    print(-1 if left else f"{size} {ways % (10 ** 9 + 7)}")
    """), ("counts the same suite once for every order", r"""
    from itertools import permutations
    n, m = map(int, input().split())
    tests = [int(input(), 2) for _ in range(n)]
    full = (1 << m) - 1
    if n > 9:
        print(0)
    else:
        for size in range(1, min(n, m) + 1):
            good = 0
            for suite in permutations(tests, size):
                killed = 0
                for t in suite:
                    killed |= t
                good += killed == full
            if good:
                print(size, good % (10 ** 9 + 7))
                break
        else:
            print(-1)
    """), ("treats equal tests as one", r"""
    from itertools import combinations
    n, m = map(int, input().split())
    tests = sorted({int(input(), 2) for _ in range(n)})
    full = (1 << m) - 1
    for size in range(1, min(len(tests), 6) + 1):
        good = 0
        for suite in combinations(tests, size):
            killed = 0
            for t in suite:
                killed |= t
            good += killed == full
        if good:
            print(size, good % (10 ** 9 + 7))
            break
    else:
        print(-1)
    """)],
    hints=[
        "How large can the smallest suite be at most, if some suite kills all m mutants?",
        "In the first sample the tests kill {1,2}, {2,3}, {3}, {1}, {3}. No single test is enough. Tests 1 and 2 are a suite of size 2. Find the other suites of size 2.",
        "Each test of a smallest suite kills some mutant that no other test of the suite kills. So the size is at most m, and a smallest suite never needs a test twice.",
        "Count *lists* of k tests, repetition allowed. For a set S of mutants, let c(S) be the number of tests that kill only mutants from S. Then c(S)^k lists stay inside S.",
        "Compute c(S) for all S with sums over subsets. For k = 1, 2, …, m form Σ over S of (−1)^(m − |S|) · c(S)^k. This is the number of lists that kill everything. Stop at the first k where it is not 0, and divide by k!.",
        "Keep an array with sign · c(S)^k and multiply it by c(S) in each round. In C++ or Rust compute with two large primes, because a nonzero count could be 0 modulo one of them.",
    ],
    proof="""
    **Size.** Let a suite of smallest size k kill all mutants. If one of its tests killed only mutants that others in the suite kill as well, it could be dropped. So each test has a mutant of its own, and k ≤ m.

    **Lists.** For fixed k let L(U) be the number of lists (t₁, …, t_k) of tests, repetition allowed, in which the killed mutants together are exactly U. A list has all its kills inside S exactly when each test does, so Σ_{U ⊆ S} L(U) = c(S)^k. Consider Σ_S (−1)^{m−|S|} c(S)^k. A list with union U is counted with total weight Σ (−1)^{m−|S|} over U ⊆ S ⊆ all mutants. This is 1 if U contains all mutants. Otherwise the sets S with and without one fixed missing mutant cancel, and it is 0. So the sum is L(all mutants).

    **From lists to suites.** If a suite of size j < k existed, a list of length k with repetitions would exist, but the program has then stopped earlier, at j. At the first k with a nonzero count no smaller suite exists. So no list contains a test twice: leaving out the repetition would give a smaller suite. Each suite of size k therefore appears as exactly k! lists, one per order. The division is exact, so it is done before the remainder is taken.

    If no k ≤ m gives a nonzero count, no suite kills all mutants, by the first paragraph.
    """,
    complexity="O(2^m · m + n·m) operations. In Python the powers are exact numbers of up to about 300 bits. O(2^m) memory.",
    failure="Taking the test with the most kills first. Two medium tests can do together what a large test cannot complete with any single partner.",
    transfer_q="Each test has a running time, and the total time should be smallest instead of the number of tests. Which part of the method still works?",
)

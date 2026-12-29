"""Band B02 (800-999), sealed exercises E13-E24."""
from authoring import exercise


def gen_lift(rng, i):
    top = 8 if i < 9 else 10**9
    n, f = rng.randint(1, 6), rng.randint(1, top)
    rows = []
    for _ in range(n):
        a = rng.randint(1, top)
        b = rng.choice([x for x in (rng.randint(1, top), a - 1, a + 1) if x != a and 1 <= x <= top] or [1 if a > 1 else 2])
        rows.append(f"{a} {b}")
    return f"{n} {f}\n" + "\n".join(rows) + "\n"


exercise(
    id="B02-E13", slot="checkpoint", title="The lift that never stops for me", family="lift-pass-count", skill="simulation", level=930, minutes=18,
    statement="""
    A lift serves `n` people, strictly one after another in the given order. It starts on floor 1. For each person it drives from where it is to the floor where the person waits, and then to the floor where the person wants to go. It never picks up anyone on the way.

    You wait on floor `f` and nobody else uses that floor on purpose, except perhaps some of the `n` people. The lift **passes** you each time it drives through floor `f` without stopping there on that drive. Starting or ending a drive on your floor is not passing.

    Print the number of floors travelled in total and how often the lift passes you.
    """,
    input="First line: `n` and `f`. Then `n` lines with two different floors: where the person waits and where they want to go.",
    output="Two integers: floors travelled, and the number of times the lift passes floor `f`.",
    constraints="1 ≤ n ≤ 100,000, all floors lie from 1 to 10^9",
    samples=["2 4\n6 2\n3 4\n"],
    tests=["1 1\n1 2\n", "1 5\n5 1\n", "1 3\n5 1\n", "3 2\n1 3\n3 1\n1 3\n", "2 1000000000\n1000000000 1\n1000000000 999999999\n", "2 7\n7 8\n8 7\n"],
    gen=gen_lift, n=12,
    solution=r"""
    n, f = map(int, input().split())
    here = 1
    travelled = 0
    passed = 0
    for _ in range(n):
        for stop in map(int, input().split()):
            travelled += abs(stop - here)
            if min(here, stop) < f < max(here, stop):
                passed += 1
            here = stop
    print(travelled, passed)
    """,
    oracle=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    f = data[1]
    stops = [1] + data[2:]
    total = seen = 0
    for a, b in zip(stops, stops[1:]):
        step = 1 if b > a else -1
        path = range(a, b, step)          # every floor of the drive except the last
        total += len(path)
        seen += f in path and f != a
    print(total, seen)
    """,
    wrong=[("ignores the empty drive to the waiting person", r"""
    n, f = map(int, input().split())
    travelled = passed = 0
    for _ in range(n):
        a, b = map(int, input().split())
        travelled += abs(a - b)
        passed += min(a, b) < f < max(a, b)
    print(travelled, passed)
    """), ("counts starts and stops on floor f as passing", r"""
    n, f = map(int, input().split())
    here = 1
    travelled = passed = 0
    for _ in range(n):
        for stop in map(int, input().split()):
            travelled += abs(stop - here)
            passed += min(here, stop) <= f <= max(here, stop)
            here = stop
    print(travelled, passed)
    """)],
    hints=[
        "How many separate drives does the lift make for one person? Do not forget how it gets to them.",
        "f = 4, one person from 6 to 2. The drives are 1 → 6 and 6 → 2. That is 5 + 4 floors, and the lift passes you twice.",
        "Between two drives, one fact is enough: the floor on which the lift stands now.",
        "Three integers: the current floor, the total distance and the number of passes. Floors are too many to visit one by one.",
        "For each stop in order: add the distance from the current floor, check whether f lies strictly between the two floors, then set the current floor to this stop.",
        "The check is `min(here, stop) < f < max(here, stop)`. Both signs are strict, because the ends are stops.",
    ],
    proof="The route is the list of stops 1, a₁, b₁, a₂, b₂, … and the program goes through exactly these drives in order. A drive between two floors covers their difference and passes every floor strictly between them once. Summing over all drives gives both numbers. A drive of length zero adds nothing to either.",
    complexity="O(n) time and O(1) space. Moving floor by floor can take 2·10^5 · 10^9 steps. The total reaches 2 · 10^14, so C++ and Rust need 64 bits.",
    failure="Forgetting the drive to the person who waits. It is not written in the input as a pair, but the rules describe it.",
    transfer_q="Every stop on a floor now takes ten seconds, and driving takes two seconds per floor. What else must you count to print the total time?",
)


def gen_pages(rng, i):
    a = rng.randint(1, 10 ** rng.randint(1, 9))
    return f"{a} {min(10**9, a + rng.randint(0, 40))}\n"


exercise(
    id="B02-E14", slot="checkpoint", title="The stamp that wears out", family="digit-wear", skill="counting", level=900, minutes=15,
    statement="""
    An old machine prints house numbers with ten rubber stamps, one for each digit 0 to 9. For house 505 it uses the stamp 5 twice and the stamp 0 once.

    Today it prints every number from `a` to `b`, both included. Which stamp is used most, and how often? If several stamps are used equally often, name the **largest** digit among them.
    """,
    input="Two integers `a` and `b`.", output="The digit and the number of uses.", constraints="1 ≤ a ≤ b ≤ 10^9, b − a ≤ 50,000",
    samples=["9 12\n", "505 505\n"], tests=["1 9\n", "10 10\n", "1000000000 1000000000\n", "98 102\n", "1 50001\n", "999950000 1000000000\n", "7 7\n"],
    gen=gen_pages, n=11,
    solution=r"""
    a, b = map(int, input().split())
    used = [0] * 10
    for number in range(a, b + 1):
        for digit in str(number):
            used[int(digit)] += 1
    best = 0
    for digit in range(10):
        if used[digit] >= used[best]:
            best = digit
    print(best, used[best])
    """,
    oracle=r"""
    def uses(limit, d):
        total, unit = 0, 1
        while unit <= limit:
            high, here, low = limit // (unit * 10), limit // unit % 10, limit % unit
            full = high - 1 if d == 0 else high
            if d == 0 and high == 0:
                break
            total += full * unit
            if here > d:
                total += unit
            elif here == d:
                total += low + 1
            unit *= 10
        return total

    a, b = map(int, input().split())
    table = [(uses(b, d) - uses(a - 1, d), d) for d in range(10)]
    count, digit = max(table)
    print(digit, count)
    """,
    wrong=[("names the smallest digit in a tie", r"""
    a, b = map(int, input().split())
    used = [0] * 10
    for number in range(a, b + 1):
        for d in str(number):
            used[int(d)] += 1
    print(used.index(max(used)), max(used))
    """), ("counts a digit once per number even if it appears twice", r"""
    a, b = map(int, input().split())
    used = [0] * 10
    for number in range(a, b + 1):
        for d in set(str(number)):
            used[int(d)] += 1
    best = max(range(10), key=lambda d: (used[d], d))
    print(best, used[best])
    """), ("leaves out the last number", r"""
    a, b = map(int, input().split())
    used = [0] * 10
    for number in range(a, b):
        for d in str(number):
            used[int(d)] += 1
    best = max(range(10), key=lambda d: (used[d], d))
    print(best, used[best])
    """)],
    hints=[
        "The answer has two parts: a digit and a number of uses. What must you know about all ten digits to give it?",
        "From 9 to 12 the machine prints 9, 10, 11, 12. The stamp 1 is used four times: once in 10, twice in 11 and once in 12.",
        "After some numbers, each of ten counters holds the uses of its digit so far.",
        "A list of ten counters, where the digit is the position. The numbers themselves need not be stored.",
        "Go through all numbers and all their digits and add one for each. Then find the largest counter, preferring later positions when equal.",
        "`for digit in str(number): used[int(digit)] += 1`. In the final search use `>=`, so that a larger digit wins a tie.",
    ],
    proof="Every printed digit adds one to exactly its own counter, so the counters are the true numbers of uses. The final loop goes from 0 to 9 and replaces the best on `>=`, so it ends with the largest digit among those with the maximal count.",
    complexity="O((b − a + 1) · 10) steps: at most about 500,000 digits, so counting directly is enough. If b − a could be 10^9, you would need a formula per digit position.",
    failure="Using `used.index(max(used))`. It returns the first position with the maximum, which is the smallest digit.",
    transfer_q="All numbers are now printed with leading zeros so that they have the same length. Which counter changes, and can a number before `a` matter?",
)


def gen_bottles(rng, i):
    n = rng.randint(1, 7)
    rows = []
    for _ in range(n):
        if i % 3 == 2:
            b = 10**9 - rng.randint(0, 4)
            a = b - rng.randint(0, 2)
        else:
            b = rng.randint(1, 8)
            a = rng.randint(0, b)
        rows.append(f"{a} {b}")
    return f"{n}\n" + "\n".join(rows) + "\n"


exercise(
    id="B02-E15", slot="checkpoint", title="Fullest bottle first", family="exact-ratio-order", skill="sort-keys", level=980, minutes=20,
    statement="""
    A laboratory has `n` bottles. Bottle `i` holds `a` millilitres and has room for `b`. A robot must place them in a row, the fullest bottle first. How full a bottle is means the exact share a / b, not the amount.

    Bottles that are exactly equally full are placed by number, the smaller number first. Print the row. The measurements are precise: two different shares may lie only about a billionth of a billionth apart.
    """,
    input="First line: `n`. Then `n` lines with `a` and `b`. Bottles are numbered from 1.",
    output="The bottle numbers from the fullest to the emptiest, separated by spaces.",
    constraints="1 ≤ n ≤ 1000, 0 ≤ a ≤ b ≤ 10^9, b ≥ 1",
    samples=["4\n1 2\n3 4\n50 100\n2 2\n"],
    tests=["1\n0 1\n", "2\n999999998 999999999\n999999999 1000000000\n", "3\n0 5\n0 1\n1 1000000000\n", "3\n1 3\n333333333 1000000000\n333333333 999999999\n",
           "4\n2 6\n1 3\n3 9\n1 2\n", "2\n1 1000\n9 1000\n"],
    gen=gen_bottles, n=12,
    solution=r"""
    from fractions import Fraction

    n = int(input())
    rows = []
    for number in range(1, n + 1):
        a, b = map(int, input().split())
        rows.append((-Fraction(a, b), number))
    rows.sort()
    print(*[number for _, number in rows])
    """,
    oracle=r"""
    n = int(input())
    bottles = [tuple(map(int, input().split())) for _ in range(n)]
    order = [0] * n
    for i, (a, b) in enumerate(bottles):
        ahead = 0
        for j, (c, d) in enumerate(bottles):
            left, right = c * b, a * d
            if left > right or (left == right and j < i):
                ahead += 1
        order[ahead] = i + 1
    print(*order)
    """,
    wrong=[("divides with floating-point numbers", r"""
    n = int(input())
    rows = []
    for number in range(1, n + 1):
        a, b = map(int, input().split())
        rows.append((-(a / b), number))
    rows.sort()
    print(*[r[1] for r in rows])
    """), ("compares whole percentages", r"""
    n = int(input())
    rows = []
    for number in range(1, n + 1):
        a, b = map(int, input().split())
        rows.append((-(100 * a // b), number))
    rows.sort()
    print(*[r[1] for r in rows])
    """), ("reverses the order of equal bottles", r"""
    from fractions import Fraction
    n = int(input())
    rows = []
    for number in range(1, n + 1):
        a, b = map(int, input().split())
        rows.append((Fraction(a, b), number))
    rows.sort(reverse=True)
    print(*[r[1] for r in rows])
    """)],
    hints=[
        "Which of two bottles comes first? Answer that for one pair, without rounding anything.",
        "Compare 999999998/999999999 with 999999999/1000000000. A calculator shows 1 twice, but the second is larger.",
        "For positive b and d, a/b > c/d means exactly a·d > c·b. Only whole numbers are involved.",
        "One key per bottle: the exact share, falling, then the number. Python has an exact fraction type in `fractions`.",
        "Read the bottles, build pairs (−share, number) with an exact share, sort them and print the numbers.",
        "`-Fraction(a, b)` is an exact falling key. Put `number` behind it for bottles that are equally full.",
    ],
    proof="`Fraction` stores and compares shares exactly, so the first part of the key puts fuller bottles first and treats 1/2 and 50/100 as equal. For equal shares the number decides, rising. Numbers are unique, so there is exactly one order that obeys both rules and sorting finds it.",
    complexity="O(n log n) comparisons, each on numbers below 10^9 and products below 10^18. Those products fit into 64 bits, so C++ and Rust can compare a·d with c·b directly.",
    failure="Sorting by `a / b`. Two shares can differ by 10^-18, while a double near 1 resolves only about 10^-16. Different bottles then look equal.",
    transfer_q="The values a and b may now reach 10^12. What happens to the products in 64 bits, and what would you do in C++?",
)


def gen_score(rng, i):
    top = 30 if i < 9 else 10**12
    return f"{rng.randint(0, top)} {rng.randint(0, top)}\n"


exercise(
    id="B02-E16", slot="checkpoint", title="How many rounds were played", family="one-or-three-rounds", skill="parity", level=950, minutes=18,
    statement="""
    Two players play a card game in rounds. Every round has exactly one winner, who gets either 1 point or 3 points. The other player gets nothing.

    You find a note with the final score, `a` to `b`, but nobody wrote down how many rounds there were. How many different numbers of rounds are possible?
    """,
    input="Two integers `a` and `b`.", output="How many different numbers of rounds fit the score.", constraints="0 ≤ a, b ≤ 10^12",
    samples=["4 2\n", "0 0\n"], tests=["1 0\n", "2 2\n", "3 0\n", "3 3\n", "5 5\n", "0 7\n", "1000000000000 999999999999\n", "2 1\n"],
    gen=gen_score, n=12,
    solution=r"""
    a, b = map(int, input().split())
    print(a // 3 + b // 3 + 1)
    """,
    oracle=r"""
    a, b = map(int, input().split())
    if a + b <= 80:
        rounds = set()
        for x in range(a // 3 + 1):
            for y in range(b // 3 + 1):
                rounds.add((a - 3 * x) + x + (b - 3 * y) + y)
        print(len(rounds))
    else:
        def fewest(points):
            r = -(-points // 3)
            return r if (points - r) % 2 == 0 else r + 1
        print(len(range(fewest(a) + fewest(b), a + b + 1, 2)))
    """,
    wrong=[("counts every number between the fewest and the most rounds", r"""
    a, b = map(int, input().split())
    low = -(-a // 3) + -(-b // 3)
    print(a + b - low + 1)
    """), ("puts both scores into one pot", r"""
    a, b = map(int, input().split())
    print((a + b) // 3 + 1)
    """), ("multiplies the choices of both players", r"""
    a, b = map(int, input().split())
    print((a // 3 + 1) * (b // 3 + 1))
    """)],
    hints=[
        "What is the largest possible number of rounds? What do you have to do to make it smaller?",
        "Take 4 to 2. All rounds worth 1 gives 6 rounds. Replace three of the first player's rounds with one round of 3: now it is 4. Is 5 possible?",
        "Replacing three rounds of 1 with one round of 3 keeps the score and lowers the number of rounds by exactly 2.",
        "No list is needed. Count how often each player can make this replacement.",
        "The first player can replace 0 to a // 3 times, the second 0 to b // 3 times. Each total number of replacements gives a different number of rounds.",
        "With t replacements in total there are a + b − 2t rounds. How many values can t take?",
    ],
    proof="Let the players win x and y rounds of 3 points. Then there are a − 3x + x + b − 3y + y = a + b − 2(x + y) rounds. Here x runs from 0 to ⌊a/3⌋ and y from 0 to ⌊b/3⌋, independently. So x + y takes every value from 0 to ⌊a/3⌋ + ⌊b/3⌋, and different sums give different numbers of rounds.",
    complexity="O(1) time and space. Listing all combinations takes about a·b/9 steps, good enough for scores up to a few thousand and a good test for the formula.",
    failure="Assuming that every number between the smallest and the largest is possible. The number of rounds always has the parity of a + b.",
    transfer_q="A win is now worth 2 or 3 points. Does the parity of the number of rounds still stay fixed?",
)


def gen_board(rng, i):
    return f"{rng.randint(1, 4)} {rng.randint(1, 4)}\n"


exercise(
    id="B02-E17", slot="checkpoint", title="Odd lamps", family="odd-rows-and-columns", skill="constructive-basic", level=990, minutes=22,
    statement="""
    A board has `r` rows and `c` columns of lamps. All are off. The artist wants an **odd** number of glowing lamps in every row and also an odd number in every column. Electricity is expensive, so the total number of glowing lamps must be as small as possible.

    Print one such board, or `IMPOSSIBLE` if none exists. If several boards are equally good, any of them is accepted.
    """,
    input="Two integers `r` and `c`.", output="Either `IMPOSSIBLE` or `r` lines of `c` characters each, `1` for a glowing lamp and `0` for a dark one, without spaces.",
    constraints="1 ≤ r, c ≤ 100",
    samples=["2 4\n", "2 3\n"], tests=["1 1\n", "1 2\n", "1 5\n", "5 1\n", "3 3\n", "3 5\n", "6 2\n", "100 100\n", "99 100\n", "37 99\n"],
    gen=gen_board, n=10,
    checker=r"""
    def check(inp, out, expected):
        r, c = map(int, inp.split())
        if expected.strip() == "IMPOSSIBLE":
            return out.strip() == "IMPOSSIBLE"
        rows = out.split()
        if len(rows) != r or any(len(x) != c or set(x) - {"0", "1"} for x in rows):
            return False
        if any(x.count("1") % 2 == 0 for x in rows):
            return False
        if any(sum(x[j] == "1" for x in rows) % 2 == 0 for j in range(c)):
            return False
        return out.count("1") == expected.count("1")
    """,
    solution=r"""
    r, c = map(int, input().split())
    if (r - c) % 2 != 0:
        print("IMPOSSIBLE")
    else:
        board = [[0] * c for _ in range(r)]
        for i in range(max(r, c)):
            row = i if i < r else 0
            column = i if i < c else 0
            board[row][column] = 1
        for line in board:
            print("".join(map(str, line)))
    """,
    oracle=r"""
    r, c = map(int, input().split())
    if r * c <= 12:
        best = None
        for mask in range(1 << (r * c)):
            rows = [[mask >> (i * c + j) & 1 for j in range(c)] for i in range(r)]
            if all(sum(x) % 2 for x in rows) and all(sum(x) % 2 for x in zip(*rows)):
                if best is None or bin(mask).count("1") < best[0]:
                    best = (bin(mask).count("1"), rows)
        if best is None:
            print("IMPOSSIBLE")
        else:
            for x in best[1]:
                print(*x, sep="")
    elif r % 2 != c % 2:
        print("IMPOSSIBLE")
    else:
        # put the surplus into the last row or the last column
        for i in range(r):
            line = ["0"] * c
            if i < min(r, c) - 1:
                line[i] = "1"
            elif c >= r:
                line[i:] = "1" * (c - i)
            else:
                line[-1] = "1"
            print("".join(line))
    """,
    wrong=[("lights only the diagonal", r"""
    r, c = map(int, input().split())
    if (r - c) % 2:
        print("IMPOSSIBLE")
    else:
        for i in range(r):
            print("".join("1" if i == j else "0" for j in range(c)))
    """), ("believes only square boards work", r"""
    r, c = map(int, input().split())
    if r != c:
        print("IMPOSSIBLE")
    else:
        for i in range(r):
            print("".join("1" if i == j else "0" for j in range(c)))
    """), ("finds a valid board that wastes lamps", r"""
    r, c = map(int, input().split())
    if (r - c) % 2:
        print("IMPOSSIBLE")
    else:
        g = [[0] * c for _ in range(r)]
        for i in range(1, r):
            g[i][0] = 1
        for j in range(1, c):
            g[0][j] = 1
        g[0][0] = r % 2
        for row in g:
            print("".join(map(str, row)))
    """)],
    hints=[
        "Count all glowing lamps twice: once by rows, once by columns. What do the two counts say about r and c?",
        "Try 2 × 3 and then 2 × 4. For 2 × 4 a board with four lamps works. For 2 × 3 nothing does.",
        "The sum of r odd numbers has the parity of r, and the sum of c odd numbers has the parity of c. Both sums are the same number of lamps.",
        "A two-dimensional list is enough. Every row needs at least one lamp and every column needs at least one, so max(r, c) is a lower limit.",
        "Light one lamp per row and column along the diagonal. The remaining rows or columns still need one lamp each. Put all of these into one line, whose count then grows by an even number.",
        "If there are more columns than rows, the remaining columns get their lamp in row 0. How many are there, and is that number even?",
    ],
    proof="The number of lamps is a sum of r odd row counts and also of c odd column counts, so r and c have equal parity or no board exists. Every line needs a lamp, so max(r, c) lamps are necessary. The construction uses exactly that many. Say c ≥ r: each column has one lamp, rows other than 0 have one, and row 0 has 1 + (c − r), which is odd because c − r is even. The case r > c is the same with roles exchanged.",
    complexity="O(r·c) time and space for printing the board. Trying all boards takes 2^(r·c) attempts: 4,096 for 3 × 4, impossible for 10 × 10.",
    failure="Finding a valid board and stopping there. A full border also works for many sizes but uses nearly twice as many lamps.",
    transfer_q="Every row must be odd, but every column must be even. Which sizes are possible now?",
)


def gen_plates(rng, i):
    return f"{rng.randint(1, 10 ** rng.randint(1, 5))}\n"


exercise(
    id="B02-E18", slot="checkpoint", title="Plates from one sheet", family="rectangles-within-area", skill="work-estimate", level=990, minutes=20,
    statement="""
    A workshop cuts rectangular plates. Both sides are whole centimetres, at least 1. A plate of 3 by 5 is the same as a plate of 5 by 3, because it can be turned.

    How many different plates have an area of at most `N` square centimetres?
    """,
    input="One integer `N`.", output="The number of different plates.", constraints="1 ≤ N ≤ 10^10",
    samples=["4\n", "1\n"], tests=["2\n", "3\n", "9\n", "10\n", "12\n", "100\n", "9999999999\n", "10000000000\n"],
    gen=gen_plates, n=10,
    solution=r"""
    N = int(input())
    plates = 0
    short = 1
    while short * short <= N:
        plates += N // short - short + 1
        short += 1
    print(plates)
    """,
    oracle=r"""
    from math import isqrt
    N = int(input())
    if N <= 3000:
        print(sum(1 for w in range(1, N + 1) for h in range(w, N // w + 1)))
    else:
        # ordered pairs (w, h) with w * h <= N, grouped by equal quotients
        ordered, w = 0, 1
        while w <= N:
            q = N // w
            last = N // q
            ordered += q * (last - w + 1)
            w = last + 1
        print((ordered + isqrt(N)) // 2)
    """,
    wrong=[("counts 3 by 5 and 5 by 3 separately for long plates", r"""
    N = int(input())
    plates = 0
    w = 1
    while w * w <= N:
        plates += N // w
        w += 1
    print(plates)
    """), ("forgets squares", r"""
    N = int(input())
    plates = 0
    w = 1
    while w * w <= N:
        plates += N // w - w
        w += 1
    print(plates)
    """), ("tries every width up to N", r"""
    N = int(input())
    plates = 0
    for w in range(1, N + 1):
        if N // w >= w:
            plates += N // w - w + 1
    print(plates)
    """)],
    hints=[
        "To count each plate once, decide which side you call the short one.",
        "N = 4: the plates are 1×1, 1×2, 1×3, 1×4 and 2×2. So the answer is 5. Group them by the short side.",
        "For a fixed short side s, the long side runs from s to N // s without gaps.",
        "No nested loop and no list. For each short side the number of long sides is a subtraction.",
        "Go through the short sides s = 1, 2, 3, … as long as s · s ≤ N. For each add the number of long sides.",
        "For N = 10^10 the short side ends at 100,000. The number of integers from s to N // s is `N // s - s + 1`.",
    ],
    proof="Each plate has exactly one form with short side s ≤ long side t. Then s·s ≤ s·t ≤ N, so s is among the visited values. For fixed s the area condition is t ≤ N/s, so t takes the whole values from s to ⌊N/s⌋. Adding these counts covers every plate once.",
    complexity="O(√N) steps, 100,000 at the limit. Listing all plates one by one takes about N · ln N / 2 steps, fine for N = 10^5 and far too slow for 10^10. Trying every width up to N takes 10^10 steps.",
    failure="Looping over all widths up to N. The answer is right for small tests, but the estimate of 10^10 turns says that it will never finish in time.",
    transfer_q="The plates must now have an area of *exactly* N. How does your loop change, and how many steps does it take?",
)


def gen_cards(rng, i):
    n = rng.randint(1, 8)
    m = rng.randint(0, 12) if i % 2 else rng.randint(10**14, 10**15)
    return f"{n} {m}\n{' '.join(str(rng.randint(1, n)) for _ in range(n))}\n"


def _long_tail():
    n = 1000
    nxt = list(range(2, n + 1)) + [988]
    return f"{n} 999999999999999\n{' '.join(map(str, nxt))}\n"


exercise(
    id="B02-E19", slot="transfer", title="Follow the cards", family="card-jumps-far", skill="work-estimate", level=999, minutes=25,
    statement="""
    There are `n` cards on a table, numbered 1 to `n`. Each card shows the number of a card, possibly its own. You put your finger on card 1. In each move you read the number on the card under your finger and move the finger to that card.

    On which card is your finger after exactly `m` moves?
    """,
    input="First line: `n` and `m`. Second line: `n` integers, the numbers shown on cards 1 to `n`.",
    output="The number of the card after `m` moves.", constraints="1 ≤ n ≤ 1000, 0 ≤ m ≤ 10^15",
    samples=["5 7\n2 3 4 5 3\n", "1 1000000000000000\n1\n"],
    tests=["3 0\n2 3 1\n", "3 3\n2 3 1\n", "4 1000000000000000\n2 3 4 1\n", "6 1000000000000000\n2 3 4 5 6 5\n", "2 1\n2 2\n", _long_tail()],
    gen=gen_cards, n=12,
    solution=r"""
    n, m = map(int, input().split())
    shows = [0] + list(map(int, input().split()))
    route = []
    first_visit = [-1] * (n + 1)
    card = 1
    while first_visit[card] == -1:
        first_visit[card] = len(route)
        route.append(card)
        card = shows[card]

    start = first_visit[card]
    length = len(route) - start
    if m < len(route):
        print(route[m])
    else:
        print(route[start + (m - start) % length])
    """,
    oracle=r"""
    n, m = map(int, input().split())
    jump = [int(x) - 1 for x in input().split()]
    place = 0
    while m:
        if m & 1:
            place = jump[place]
        jump = [jump[j] for j in jump]
        m >>= 1
    print(place + 1)
    """,
    wrong=[("reduces the moves by n, as if all cards formed one ring", r"""
    n, m = map(int, input().split())
    shows = [0] + list(map(int, input().split()))
    card = 1
    for _ in range(m % n):
        card = shows[card]
    print(card)
    """), ("assumes the route returns to card 1", r"""
    n, m = map(int, input().split())
    shows = [0] + list(map(int, input().split()))
    seen, order, card = set(), [], 1
    while card not in seen:
        seen.add(card)
        order.append(card)
        card = shows[card]
    print(order[m % len(order)])
    """), ("makes every single move", r"""
    n, m = map(int, input().split())
    shows = [0] + list(map(int, input().split()))
    card = 1
    for _ in range(m):
        card = shows[card]
    print(card)
    """)],
    hints=[
        "Estimate first: how long does it take to make 10^15 moves one by one? And how many different cards are there?",
        "Cards 2 3 4 5 3. The finger goes 1, 2, 3, 4, 5, 3, 4, 5, … Two cards appear once and three repeat forever.",
        "The next card depends only on the current card. So once a card comes back, everything after it repeats too.",
        "Store the route as a list and, for each card, the position at which it was visited first.",
        "Move until you reach a card you already know. The part before its first visit happens once. The part from there on repeats. Take the remaining moves modulo the length of the repeating part.",
        "If the repeated card was first at position `start`, the ring has `len(route) - start` cards. For large m the position is `start + (m - start) % length`.",
    ],
    proof="There are only n cards, so within n moves some card repeats. The next card is determined by the current one, so from the first visit of that card on, the route is periodic with length L = (second visit) − (first visit). For m before the repeat, the stored route gives the answer. For larger m, positions m and start + (m − start) mod L show the same card.",
    complexity="O(n) time and space, at most 1000 moves are really made. The direct program is right too, but at 10^7 moves per second it needs more than three years for 10^15 moves.",
    failure="Using `m % length` without the part before the ring. The first cards of the route may never be visited again.",
    transfer_q="How would you find the smallest m ≥ 1 for which the finger is on card 1 again, or detect that this never happens?",
)


def gen_swaps(rng, i):
    n = rng.randint(1, 5) if i < 9 else rng.randint(6, 12)
    values = rng.sample(range(1, 30), n)
    return f"{n} {rng.randint(0, 9 if n < 6 else 60)}\n{' '.join(map(str, values))}\n"


exercise(
    id="B02-E20", slot="transfer", title="The impatient librarian", family="exact-adjacent-swaps", skill="parity", level=999, minutes=25,
    statement="""
    A shelf holds `n` books with different numbers. The librarian wants them in rising order from left to right. The only move is to swap two books that stand directly next to each other.

    A bet makes it harder: the librarian must make **exactly** `k` moves, no fewer and no more, and the shelf must be in order after the last one. Is that possible?
    """,
    input="First line: `n` and `k`. Second line: the book numbers from left to right.", output="`YES` or `NO`.",
    constraints="1 ≤ n ≤ 1000, 0 ≤ k ≤ 10^9, book numbers are different and lie from 1 to 10^9",
    samples=["3 3\n2 1 3\n", "3 2\n2 1 3\n"],
    tests=["1 0\n8\n", "1 4\n8\n", "2 1000000000\n1 2\n", "2 999999999\n1 2\n", "4 5\n4 3 2 1\n", "4 6\n4 3 2 1\n", "4 7\n4 3 2 1\n", "4 8\n4 3 2 1\n", "5 4\n5 1 2 3 4\n", "3 1\n3 2 1\n"],
    gen=gen_swaps, n=13,
    solution=r"""
    n, k = map(int, input().split())
    books = list(map(int, input().split()))
    wrong_pairs = 0
    for i in range(n):
        for j in range(i + 1, n):
            if books[i] > books[j]:
                wrong_pairs += 1
    if n == 1:
        possible = k == 0
    else:
        possible = wrong_pairs <= k and (k - wrong_pairs) % 2 == 0
    print("YES" if possible else "NO")
    """,
    oracle=r"""
    n, k = map(int, input().split())
    books = tuple(map(int, input().split()))
    goal = tuple(sorted(books))
    if n <= 5:
        # all shelves reachable after exactly t moves; from t = 10 on they alternate
        turns = k if k <= 12 else 12 + k % 2
        shelves = {books}
        for _ in range(turns):
            shelves = {s[:i] + (s[i + 1], s[i]) + s[i + 2:] for s in shelves for i in range(n - 1)}
        print("YES" if goal in shelves else "NO")
    else:
        row, moves = list(books), 0
        for value in goal:
            place = row.index(value)
            moves += place
            row.pop(place)
        spare = k - moves
        print("YES" if spare >= 0 and spare % 2 == 0 else "NO")
    """,
    wrong=[("only asks whether k moves are enough", r"""
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    need = sum(a[i] > a[j] for i in range(n) for j in range(i + 1, n))
    print("YES" if need <= k else "NO")
    """), ("counts books on the wrong place instead of wrong pairs", r"""
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    need = sum(x != y for x, y in zip(a, sorted(a)))
    print("YES" if need <= k and (k - need) % 2 == 0 else "NO")
    """), ("forgets that a single book cannot be swapped", r"""
    n, k = map(int, input().split())
    a = list(map(int, input().split()))
    need = sum(a[i] > a[j] for i in range(n) for j in range(i + 1, n))
    print("YES" if need <= k and (k - need) % 2 == 0 else "NO")
    """)],
    hints=[
        "What is the smallest number of moves that sorts the shelf? And what can the librarian do with moves that are left over?",
        "Shelf 2 1 3. One move sorts it. With three moves: swap, swap back, swap. With two moves you always end up wrong.",
        "Look at pairs of books in the wrong order. One move changes the order of exactly one pair of books.",
        "Two nested loops over all pairs are enough: about 500,000 pairs for 1000 books.",
        "Count the wrong pairs w. The move count k works if it is at least w and the surplus can be spent on swapping the same two books back and forth. Then check the smallest shelf.",
        "The surplus is `k - w` and has to be even. For n = 1 there is no pair to swap, so only k = 0 works.",
    ],
    proof="A move exchanges two neighbours, so exactly one pair changes between right and wrong and the number of wrong pairs w changes by ±1. The goal has w = 0. So at least w moves are needed, and k must have the parity of w. Conversely, while a shelf is unsorted there is a wrong neighbour pair, and swapping it lowers w by one, so w moves suffice. An even surplus is spent swapping one pair back and forth, which needs n ≥ 2.",
    complexity="O(n²) time, about 500,000 comparisons at the limit, so counting pairs directly is good enough. O(n) space.",
    failure="Checking only that k is large enough. The librarian is forced to make every move, and one extra swap always damages the order.",
    transfer_q="A move may now swap *any* two books, not just neighbours. Does each move still change the parity of the number of wrong pairs?",
)


def gen_desks(rng, i):
    n = rng.randint(1, 7)
    top = 4 if i < 9 else 10**6
    return f"{n}\n" + "".join(f"{rng.randint(-top, top)} {rng.randint(-top, top)} {rng.randint(1, 4)}\n" for _ in range(n))


def _many_desks():
    import random
    rng = random.Random(77)
    n = 700
    return f"{n}\n" + "".join(f"{rng.randint(-10**6, 10**6)} {rng.randint(-10**6, 10**6)} {rng.randint(1, 1000)}\n" for _ in range(n))


exercise(
    id="B02-E21", slot="transfer", title="Where to put the coffee machine", family="central-desk-weighted", skill="argmin-ties", level=970, minutes=22,
    statement="""
    An office has `n` desks on a grid of corridors. The desk at (x, y) belongs to somebody who fetches `w` cups of coffee per day. The coffee machine will be placed at one of the desks. People walk only along the corridors, so the way from (x, y) to (p, q) is |x − p| + |y − q|. Only the way to the machine counts, once per cup.

    Choose the desk for which all people together walk the least. If several desks are equally good, take the one with the smallest number. Print its number and the total distance per day.
    """,
    input="First line: `n`. Then `n` lines with `x`, `y` and `w`. Desks are numbered from 1.",
    output="The number of the desk and the total distance.",
    constraints="1 ≤ n ≤ 1000, −10^6 ≤ x, y ≤ 10^6, 1 ≤ w ≤ 1000",
    samples=["3\n0 0 1\n4 0 1\n4 3 5\n"],
    tests=["1\n5 5 9\n", "2\n0 0 1\n10 0 1\n", "2\n0 0 1\n10 0 2\n", "4\n0 0 1\n0 2 1\n2 0 1\n2 2 1\n", "3\n1 1 1\n1 1 1\n1 1 1\n", "4\n0 0 1\n1 0 1\n2 0 1\n100 0 1\n", _many_desks()],
    gen=gen_desks, n=12,
    solution=r"""
    n = int(input())
    desks = [tuple(map(int, input().split())) for _ in range(n)]
    best_total = None
    best_desk = 0
    for number, (p, q, _) in enumerate(desks, 1):
        total = 0
        for x, y, w in desks:
            total += w * (abs(x - p) + abs(y - q))
        if best_total is None or total < best_total:
            best_total = total
            best_desk = number
    print(best_desk, best_total)
    """,
    oracle=r"""
    n = int(input())
    desks = [tuple(map(int, input().split())) for _ in range(n)]
    weight = sum(d[2] for d in desks)

    def along(axis):
        # total weighted distance to each coordinate, updated from left to right
        points = sorted((d[axis], d[2]) for d in desks)
        here = points[0][0]
        total = sum(w * (v - here) for v, w in points)
        left, result = 0, {}
        for v, w in points:
            total += (v - here) * (left - (weight - left))
            here = v
            result[v] = total
            left += w
        return result

    xs, ys = along(0), along(1)
    print(*min((xs[x] + ys[y], i) for i, (x, y, _) in enumerate(desks, 1))[::-1])
    """,
    wrong=[("lets a later desk win a tie", r"""
    n = int(input())
    d = [tuple(map(int, input().split())) for _ in range(n)]
    best, desk = 10**18, 0
    for i, (p, q, _) in enumerate(d, 1):
        t = sum(w * (abs(x - p) + abs(y - q)) for x, y, w in d)
        if t <= best:
            best, desk = t, i
    print(desk, best)
    """), ("ignores how many cups each person fetches when choosing", r"""
    n = int(input())
    d = [tuple(map(int, input().split())) for _ in range(n)]
    def walk(i):
        return sum(abs(x - d[i][0]) + abs(y - d[i][1]) for x, y, w in d)
    i = min(range(n), key=walk)
    print(i + 1, sum(w * (abs(x - d[i][0]) + abs(y - d[i][1])) for x, y, w in d))
    """), ("takes the desk nearest to the average position", r"""
    n = int(input())
    d = [tuple(map(int, input().split())) for _ in range(n)]
    s = sum(w for _, _, w in d)
    ax = sum(x * w for x, _, w in d) / s
    ay = sum(y * w for _, y, w in d) / s
    i = min(range(n), key=lambda i: abs(d[i][0] - ax) + abs(d[i][1] - ay))
    print(i + 1, sum(w * (abs(x - d[i][0]) + abs(y - d[i][1])) for x, y, w in d))
    """)],
    hints=[
        "How many places are possible for the machine? For one of them, how would you compute the total?",
        "Desks (0,0), (4,0), (4,3) with 1, 1 and 5 cups. At desk 3 the total is 7 + 3 = 10. At desk 2 it is 4 + 15 = 19.",
        "After trying some desks, remember the smallest total and the first desk that reached it.",
        "The list of desks and two remembered numbers. First estimate: 1000 candidates times 1000 people.",
        "For each desk as a candidate, add up cups times distance over all people. Replace the remembered desk only if the new total is strictly smaller.",
        "One candidate costs `sum(w * (abs(x - p) + abs(y - q)) for x, y, w in desks)`. What do you do with this number afterwards?",
    ],
    proof="The program computes the exact total for every allowed place, because the machine must stand at a desk. It keeps the smallest total. Desks are tried by rising number and a later desk replaces an earlier one only when it is strictly better, so the smallest number wins a tie.",
    complexity="O(n²) time: a million distance computations at the limit, which is affordable. O(n) space. The total can reach 1000 · 1000 · 4·10^6 = 4·10^12, so C++ and Rust need 64 bits.",
    failure="Choosing the desk nearest to the average position. One far desk pulls the average away, although the best place hardly moves.",
    transfer_q="The machine may now stand at any crossing, not only at a desk. Why can you choose x and y separately then?",
)


def gen_word(rng, i):
    letters = "abc"[: rng.randint(1, 3)] if i % 3 else "abcdefgh"
    return "".join(rng.choice(letters) for _ in range(rng.randint(2, 14))) + "\n"


exercise(
    id="B02-E22", slot="reserve", title="Two different letters", family="unequal-pairs-count", skill="counting", level=940, minutes=16,
    statement="""
    A game shows a string of lowercase letters. The player taps two different positions. The tap scores if the two positions show **different** letters. The order of the two taps does not matter: tapping positions 2 and 5 is the same as tapping 5 and 2.

    How many scoring choices does the string offer?
    """,
    input="One string.", output="The number of scoring choices.", constraints="2 to 100,000 lowercase letters",
    samples=["abca\n"], tests=["aa\n", "ab\n", "zzzzzz\n", "abcdefghijklmnopqrstuvwxyz\n", "aabbcc\n", "abacabadabacaba\n", "ab" * 9000 + "\n"],
    gen=gen_word, n=12,
    solution=r"""
    text = input().strip()
    n = len(text)
    count = [0] * 26
    for letter in text:
        count[ord(letter) - ord("a")] += 1
    choices = n * (n - 1) // 2
    for c in count:
        choices -= c * (c - 1) // 2
    print(choices)
    """,
    oracle=r"""
    s = input().strip()
    seen = {}
    total = 0
    for j, ch in enumerate(s):
        total += j - seen.get(ch, 0)
        seen[ch] = seen.get(ch, 0) + 1
    print(total)
    """,
    wrong=[("counts every choice twice", r"""
    s = input().strip()
    print(sum(len(s) - s.count(c) for c in s))
    """), ("counts different letters instead of positions", r"""
    s = input().strip()
    k = len(set(s))
    print(k * (k - 1) // 2)
    """), ("compares all pairs of positions", r"""
    s = input().strip()
    total = 0
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            total += s[i] != s[j]
    print(total)
    """)],
    hints=[
        "How many ways are there to choose two positions at all? Which of them do not score?",
        "`abca` has 6 choices. Only one of them shows equal letters: positions 1 and 4. So 5 score.",
        "Scoring choices plus non-scoring choices give all choices. One of the two groups is easy to count.",
        "26 counters. The positions of the letters do not matter, only how often each letter occurs.",
        "Count each letter. Start with n(n − 1)/2 choices. For every letter that occurs c times, remove the choices inside its group.",
        "A letter that occurs c times has `c * (c - 1) // 2` choices with itself. For c = 0 and c = 1 that is zero.",
    ],
    proof="There are n(n − 1)/2 choices of two positions. A choice does not score exactly when both positions show the same letter, and each such choice belongs to one letter. A letter with c occurrences has c(c − 1)/2 of them. Subtracting all groups leaves the scoring choices.",
    complexity="O(n) time, 26 counters. Comparing all pairs takes n²/2 steps: half a million for 1,000 letters, which is fine, but five billion for 100,000. The answer can pass 4.8 · 10^9, so it needs 64 bits.",
    failure="Adding n − count for each position. That counts each choice from both sides, so the result is twice too large.",
    transfer_q="The player taps three positions and scores if all three letters are different. Can you still compute it from the counters alone?",
)


def gen_combo(rng, i):
    return "".join(rng.choice("HHHM" if i % 2 else "HMM") for _ in range(rng.randint(1, 22))) + "\n"


exercise(
    id="B02-E23", slot="reserve", title="The combo meter", family="combo-scoring", skill="simulation", level=950, minutes=16,
    statement="""
    A dart machine records throws as hits `H` and misses `M`. The first hit after a miss (or at the start) is worth 1 point, the next hit directly after it 2 points, then 3, 4 and 5. Every further hit in the same series is worth 5 points as well. A miss gives nothing and ends the series.

    After three misses in a row the machine switches off at once. Throws after that are not counted, even if they are in the recording. Print the score and the number of throws the machine counted.
    """,
    input="One string of `H` and `M`.", output="Two integers: the score and the number of counted throws.", constraints="1 to 100,000 throws",
    samples=["HHMHMMMHH\n"], tests=["M\n", "HHHHHHH\n", "MMMH\n", "MMHMMHMMH\n", "HMHMHM\n", "MM\n", "HHHHHMHHHHHHMMM\n", "H" * 3000 + "MM" + "H" * 3 + "MMM" + "H" * 10 + "\n"],
    gen=gen_combo, n=13,
    solution=r"""
    throws = input().strip()
    score = 0
    series = 0
    misses = 0
    counted = 0
    for throw in throws:
        counted += 1
        if throw == "H":
            series += 1
            misses = 0
            score += min(series, 5)
        else:
            series = 0
            misses += 1
            if misses == 3:
                break
    print(score, counted)
    """,
    oracle=r"""
    text = input().strip()
    stop = text.find("MMM")
    if stop != -1:
        text = text[:stop + 3]
    score = 0
    for run in text.split("M"):
        k = len(run)
        score += k * (k + 1) // 2 if k <= 5 else 15 + 5 * (k - 5)
    print(score, len(text))
    """,
    wrong=[("switches off after three misses in total", r"""
    s = input().strip()
    score = series = misses = counted = 0
    for t in s:
        counted += 1
        if t == "H":
            series += 1
            score += min(series, 5)
        else:
            series = 0
            misses += 1
            if misses == 3:
                break
    print(score, counted)
    """), ("has no upper limit for a hit", r"""
    s = input().strip()
    score = series = misses = counted = 0
    for t in s:
        counted += 1
        if t == "H":
            series += 1
            misses = 0
            score += series
        else:
            series = 0
            misses += 1
            if misses == 3:
                break
    print(score, counted)
    """), ("does not count the miss that switches the machine off", r"""
    s = input().strip()
    score = series = misses = counted = 0
    for t in s:
        if t == "M" and misses == 2:
            break
        counted += 1
        if t == "H":
            series += 1
            misses = 0
            score += min(series, 5)
        else:
            series = 0
            misses += 1
    print(score, counted)
    """)],
    hints=[
        "Which facts about the past does the machine need to judge the next throw?",
        "`HHMHMMMHH`: points 1, 2, 0, 1, then three misses. The score is 4 and seven throws are counted. The last two hits are ignored.",
        "Before each throw, one counter is the length of the current series of hits, the other the length of the current series of misses. At least one of them is zero.",
        "Four integers: score, hits in a row, misses in a row and counted throws.",
        "For each throw, count it. On a hit, extend the series, clear the misses and add the points. On a miss, clear the series, extend the misses and stop at three.",
        "The points for a hit are `min(series, 5)`, after `series` has been increased. Where does `misses = 0` belong?",
    ],
    proof="The two counters always equal the current runs of hits and misses, because each throw extends one and clears the other. So every hit gets the value defined by its place in the series, capped at 5. The loop ends right after the third miss in a row, which is itself counted, or at the end of the recording.",
    complexity="O(n) time for n throws, O(1) space. One pass over at most 100,000 throws needs no better idea.",
    failure="Never setting the misses back to zero after a hit. The machine then switches off after three misses in total.",
    transfer_q="The machine now allows one “joker”: the first miss does not end the series. Which additional fact belongs to the state?",
)


exercise(
    id="B02-E24", slot="reserve", title="Marks on a long ruler", family="distinct-gaps-ruler", skill="constructive-basic", level=999, minutes=22,
    statement="""
    A ruler is 1,000,000,000 millimetres long. You may put `n` marks on it, at whole positions from 0 to 1,000,000,000. The ruler is called **clear** if no distance appears twice: for any two different pairs of marks, the distances within the pairs are different.

    The marks 0, 1, 3 are clear, with distances 1, 2 and 3. The marks 0, 1, 2 are not, because the distance 1 appears twice. Print the positions of `n` marks in rising order such that the ruler is clear. Any valid answer is accepted.
    """,
    input="One integer `n`.", output="`n` different positions in rising order, separated by spaces.", constraints="1 ≤ n ≤ 30",
    samples=["3\n"], tests=["1\n", "2\n", "4\n", "5\n", "6\n", "8\n", "9\n", "12\n", "17\n", "20\n", "29\n", "30\n"],
    checker=r"""
    def check(inp, out, expected):
        n = int(inp)
        try:
            marks = [int(w) for w in out.split()]
        except ValueError:
            return False
        if len(marks) != n or any(not 0 <= m <= 10**9 for m in marks):
            return False
        if any(marks[i] >= marks[i + 1] for i in range(n - 1)):
            return False
        gaps = [marks[j] - marks[i] for i in range(n) for j in range(i + 1, n)]
        return len(set(gaps)) == len(gaps)
    """,
    solution=r"""
    n = int(input())
    print(*[2**i for i in range(n)])
    """,
    oracle=r"""
    n = int(input())
    marks, gaps, candidate = [], set(), 0
    while len(marks) < n:
        new = {candidate - m for m in marks}
        if not new & gaps:
            marks.append(candidate)
            gaps |= new
        candidate += 1
    print(*marks)
    """,
    wrong=[("uses square numbers", r"""
    n = int(input())
    print(*[i * i for i in range(n)])
    """), ("lets the gap grow by one each time", r"""
    n = int(input())
    marks = [0]
    for gap in range(1, n):
        marks.append(marks[-1] + gap)
    print(*marks)
    """), ("uses powers of three and leaves the ruler", r"""
    n = int(input())
    print(*[3**i for i in range(n)])
    """)],
    hints=[
        "It is not enough that neighbouring marks have different gaps. Which other distances exist?",
        "Marks 0, 1, 3, 6: the neighbouring gaps are 1, 2, 3, all different. But 3 also is the distance from 0 to 3.",
        "If each new mark lies so far away that its distances are larger than everything before, no distance can repeat.",
        "No search is needed. A simple rule for the position of mark number i is enough, plus a check that the last one fits on the ruler.",
        "Try doubling: each mark at twice the position of the one before. Compare the smallest new distance with the largest old one.",
        "For marks 1, 2, 4, 8 the new distances with 8 are 7, 6 and 4. The older ones are 1, 2, 3. How large is mark 30?",
    ],
    proof="The marks are 1, 2, 4, …, 2^(n−1). A new mark 2^i has distance at least 2^i − 2^(i−1) = 2^(i−1) to every older mark. Older distances are at most 2^(i−1) − 1. So new distances never equal old ones, and among themselves they differ because the older marks differ. The largest mark is 2^29 = 536,870,912, which fits.",
    complexity="O(n) time. Building the marks by searching for the next possible position also works: it puts mark 30 at 1311. The formula needs no search and has a one-line proof.",
    failure="Checking only neighbouring gaps. The rule speaks about all pairs, and 1 + 2 = 3 already breaks the pattern 0, 1, 3, 6.",
    transfer_q="The ruler is only 1000 millimetres long. For which n does doubling still fit, and which method could go further?",
)

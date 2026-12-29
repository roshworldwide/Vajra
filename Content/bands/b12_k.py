from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e23(rng, i):
    if i < 12:
        a, b = rng.randint(1, 5), rng.randint(1, 5)
        p = [0.25, 0.45, 0.7][i % 3]
    else:
        a, b, p = 30, 34, 0.06
    doors = [(x, y) for x in range(1, a + 1) for y in range(1, b + 1) if rng.random() < p]
    rng.shuffle(doors)
    return f"{a} {b} {len(doors)}\n" + "".join(f"{x} {y}\n" for x, y in doors)


E23 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    a, b, m = data[:3]
    size = a + b
    near = [[] for _ in range(size)]
    for j in range(3, 3 + 2 * m, 2):
        x, y = data[j] - 1, a + data[j + 1] - 1
        near[x].append(y)
        near[y].append(x)
    mate = [-1] * size
    while True:                             # phases of shortest improving routes
        level = [-1] * size
        queue = [x for x in range(a) if mate[x] < 0]
        for x in queue:
            level[x] = 0
        found = False
        for x in queue:
            for y in near[x]:
                z = mate[y]
                if z < 0:
                    found = True
                elif level[z] < 0:
                    level[z] = level[x] + 1
                    queue.append(z)
        if not found:
            break
        at = [0] * size
        for root in range(a):
            if mate[root] >= 0:
                continue
            route = [root]
            while route:
                x = route[-1]
                if at[x] == len(near[x]):
                    level[x] = -2
                    route.pop()
                    continue
                y = near[x][at[x]]
                at[x] += 1
                z = mate[y]
                if z < 0:
                    for v in reversed(route):
                        mate[v], y = y, mate[v]
                        mate[mate[v]] = v
                    break
                if level[z] == level[x] + 1:
                    route.append(z)
    lost = [False] * size
    queue = [v for v in range(size) if mate[v] < 0]
    for v in queue:
        lost[v] = True
    for v in queue:
        for w in near[v]:
            u = mate[w]
            if not lost[u]:
                lost[u] = True
                queue.append(u)
    text = "".join("L" if x else "W" for x in lost)
    print(text[:a])
    print(text[a:])

main()
"""

exercise(
    id="B12-E23", slot="reserve", title="The last door", family="b12-last-unvisited-room", skill="uncommon-reductions", level=2940, minutes=75,
    statement="""
    A castle has an east wing with `a` rooms and a west wing with `b` rooms. All `m` doors lead from a room in one wing to a room in the other.

    Two children play with one lantern. It stands in a start room. The children take turns, and the first child begins. In a turn a child must carry the lantern through one door into a room where it has not been yet. The start room counts as visited. Whoever cannot move loses.

    Both children play perfectly. For each room, decide who wins when the lantern starts there.
    """,
    input="First line `a`, `b` and `m`. Then `m` lines `x y`: a door between east room `x` and west room `y`.",
    output="Two lines: one character for each east room, then one for each west room. `W` means that the first child wins from this start room, `L` that the first child loses.",
    constraints="1 ≤ a, b ≤ 5000, 0 ≤ m ≤ 50000. No door is listed twice.",
    samples=["3 2 3\n1 1\n2 1\n2 2\n"],
    tests=["1 1 0\n", "1 1 1\n1 1\n", "2 2 4\n1 1\n1 2\n2 1\n2 2\n", "1 4 4\n1 1\n1 2\n1 3\n1 4\n", "3 3 5\n1 1\n2 1\n2 2\n3 2\n3 3\n", "4 3 6\n1 1\n2 1\n3 1\n4 1\n4 2\n4 3\n"],
    gen=gen_e23, n=13,
    solution=E23,
    oracle=r"""
    import sys
    from functools import lru_cache
    sys.setrecursionlimit(10000)
    a, b, m = map(int, input().split())
    near = [set() for _ in range(a + b)]
    for _ in range(m):
        x, y = map(int, input().split())
        near[x - 1].add(a + y - 1)
        near[a + y - 1].add(x - 1)
    if a + b <= 12:
        @lru_cache(maxsize=None)
        def wins(room, seen):
            return any(not wins(w, seen | 1 << w) for w in near[room] if not seen >> w & 1)
        text = "".join("W" if wins(v, 1 << v) else "L" for v in range(a + b))
    else:
        # too large to play out: a start room loses exactly when the largest pairing does not shrink without it
        def pairs(closed):
            mate = {}

            def improve(x, tried):
                for y in near[x]:
                    if y != closed and y not in tried:
                        tried.add(y)
                        if y not in mate or improve(mate[y], tried):
                            mate[y] = x
                            return True
                return False
            return sum(improve(x, set()) for x in range(a) if x != closed)
        full = pairs(-1)
        text = "".join("L" if pairs(v) == full else "W" for v in range(a + b))
    print(text[:a])
    print(text[a:])
    """,
    wrong=[("calls a room lost only if one particular pairing leaves it out", swap(E23, """    for v in queue:
        for w in near[v]:
            u = mate[w]
            if not lost[u]:
                lost[u] = True
                queue.append(u)
""", "")),
           ("decides by the number of doors: odd wins", r"""
    a, b, m = map(int, input().split())
    d = [0] * (a + b)
    for _ in range(m):
        x, y = map(int, input().split())
        d[x - 1] += 1; d[a + y - 1] += 1
    t = "".join("W" if x % 2 else "L" for x in d)
    print(t[:a]); print(t[a:])
    """), ("says that every room with a door wins", r"""
    a, b, m = map(int, input().split())
    d = [0] * (a + b)
    for _ in range(m):
        x, y = map(int, input().split())
        d[x - 1] += 1; d[a + y - 1] += 1
    t = "".join("W" if x else "L" for x in d)
    print(t[:a]); print(t[a:])
    """)],
    hints=[
        "Play on a row of rooms. With two rooms in a row the first child wins from both. With three rooms in a row, from which rooms does the first child win?",
        "In a row of four rooms, group the rooms as (1, 2) and (3, 4). The first child always walks to the partner of the present room. What can the second child do then?",
        "Suppose the rooms are divided into pairs of neighbours, with some rooms left over. A child who always answers with the partner room never gets stuck, unless the other child can enter a room without a partner.",
        "So use a largest possible pairing. Rooms that some largest pairing leaves out are the lost start rooms. They can all be found from one largest pairing.",
        "Find a largest pairing with improving routes. Put all rooms without a partner into a queue as lost. From a lost room v, go through each door to w and then to the partner u of w. Then u is lost too. Do this for both wings.",
        "The spreading step is `for w in near[v]: u = mate[w]`, then mark u. The room w always has a partner, because otherwise the pairing could grow.",
    ],
    proof="""
    Let M be a largest pairing of rooms along doors.

    **If some largest pairing M leaves out v, the first child loses from v.** The second child always answers a move into w by carrying the lantern to the partner of w. We show that this is possible. After each answer the lantern has followed a route from v that uses doors outside M and doors of M in turn. If the first child now enters a room w without a partner, the route from v to w starts and ends in rooms without partners. Exchanging its doors in and out of M would give a larger pairing. So w has a partner. The partner has not been visited, since visited rooms other than v come in complete pairs. The second child is never stuck.

    **If every largest pairing contains v, the first child wins from v.** Take any largest M. The first child always moves to the partner of the present room. At the beginning the partner of v is free. Later, suppose the second child enters a room x without a partner. The route from v to x begins with a door of M and ends with a door outside M. Exchanging along it gives a pairing of the same size that leaves out v, a contradiction. So x has a partner, and it is unvisited as before.

    **Finding all rooms that can be left out.** If M leaves out v, w is a neighbour of v and u its partner, then replacing the pair (w, u) by (v, w) gives a largest pairing that leaves out u. So every marked room is lost. In the other direction, let a largest pairing N leave out x while M contains x. In the doors that belong to exactly one of M and N, x is the end of a route that starts with a door of M. This route has as many doors of M as of N, as both are largest, so it ends in a room that M leaves out. Read backwards it is a chain of marking steps that reaches x.
    """,
    complexity="O(m·√(a + b)) for the largest pairing with phases, then O(a + b + m) for the spreading. O(a + b + m) memory.",
    failure="Marking only the rooms that one computed pairing leaves out. Another largest pairing may leave out other rooms, and those are lost as well.",
    transfer_q="The doors may now also lead to rooms in the same wing. Which part of the proof still holds word for word, and which part of the program does not?",
)


def gen_e24(rng, i):
    if i < 11:
        n = rng.randint(3, 11)
        kind = i % 4
        if kind == 0:
            pool = range(1, n + rng.randint(1, 6))
        elif kind == 1:
            pool = [2 ** j for j in range(12)] + [3 * 2 ** j for j in range(6)]
        elif kind == 2:
            pool = range(2, 60, 2)
        else:
            pool = range(1, 40)
        row = rng.sample(list(pool), n)
    else:
        n = 150
        row = rng.sample(range(1, 220 if i == 11 else 10 ** 9), n)
    return f"{n}\n{' '.join(map(str, row))}\n"


E24 = r"""
import random

def main():
    n = int(input())
    a = list(map(int, input().split()))
    FULL = 1 << 64
    while True:
        turn = random.randrange(FULL)
        crew = [x for x in a if FULL < 3 * (x * turn % FULL) < 2 * FULL]
        if 3 * len(crew) > n:
            break
    print(len(crew))
    print(*crew)

main()
"""

exercise(
    id="B12-E24", slot="reserve", title="Weights that never add up", family="b12-no-sum-crew", skill="randomized-reasoning", level=2960, minutes=70,
    statement="""
    A museum owns `n` different old weights with whole masses. For an exhibition the curator wants to choose some of them so that no chosen weight balances two chosen weights: there are no chosen masses x, y and z with x + y = z. Here x and y may also be the same weight, counted twice. So 3 and 6 cannot both be chosen.

    The exhibition must show **more than a third** of the collection. If `s` weights are chosen, then 3·s > n is required. Whatever the masses are, this is always possible. Find such a choice.
    """,
    input="First line `n`. Second line the masses `a_1 … a_n`.",
    output="First line `s`. Second line the `s` chosen masses in any order. Any correct choice is accepted.",
    constraints="1 ≤ n ≤ 2000, 1 ≤ a_i ≤ 10^9, all different",
    samples=["7\n1 2 3 4 5 6 7\n"],
    tests=["1\n5\n", "2\n4 2\n", "3\n1 2 3\n", "6\n1 2 4 8 16 32\n", "9\n2 4 6 8 10 12 14 16 18\n", "6\n1000000000 500000000 250000000 125000000 1 2\n",
           "14\n10 11 13 17 20 21 23 27 22 24 28 26 30 34\n"],
    gen=gen_e24, n=13,
    solution=E24,
    oracle=r"""
    import random
    n = int(input())
    a = sorted(map(int, input().split()))

    def clean(group):
        s = set(group)
        return not any(x + y in s for x in group for y in group)

    if n <= 12:
        best = max((g for g in ([a[j] for j in range(n) if m >> j & 1] for m in range(1 << n)) if clean(g)), key=len)
    else:
        rng = random.Random(1)
        best = []
        while 3 * len(best) <= n:
            # upper half only, then random greedy filling
            order = a[n // 2:] + a[:n // 2] if rng.random() < 0.3 else rng.sample(a, n)
            best, have = [], set()
            for x in order:
                if 2 * x in have or (x % 2 == 0 and x // 2 in have):
                    continue
                if any(x + y in have or x - y in have for y in best):
                    continue
                best.append(x)
                have.add(x)
    print(len(best))
    print(*best)
    """,
    checker=r"""
    def check(inp, out, expected):
        rows = inp.split()
        n, a = int(rows[0]), set(map(int, rows[1:]))
        try:
            got = [int(x) for x in out.split()]
        except ValueError:
            return False
        if not got or got[0] != len(got) - 1:
            return False
        crew = got[1:]
        s = set(crew)
        if len(s) != len(crew) or not s <= a or 3 * len(crew) <= n:
            return False
        return not any(x + y in s for x in crew for y in crew)
    """,
    wrong=[("takes the largest weights, a little more than a third", r"""
    n = int(input())
    a = sorted(map(int, input().split()))
    s = n // 3 + 1
    print(s)
    print(*a[-s:])
    """), ("takes all odd masses", r"""
    n = int(input())
    a = [x for x in map(int, input().split()) if x % 2]
    print(len(a))
    print(*a)
    """), ("goes upwards and takes whatever still fits", r"""
    n = int(input())
    s = []
    for x in sorted(map(int, input().split())):
        if not any(x - y in s for y in s):
            s.append(x)
    print(len(s))
    print(*s)
    """), ("draws once and hopes", swap(E24, "if 3 * len(crew) > n:", "if crew or n:"))],
    hints=[
        "Odd masses never add up to an odd mass. That is a good choice if there are many odd masses. What is the common idea behind it that could work for every collection?",
        "On a clock with circumference 1, take the open middle third from 1/3 to 2/3. Add two places in it. Can the sum, taken round the clock, lie in the middle third again?",
        "Choose a random turn θ and send mass a to the place a·θ on the clock. If a + b = c, then the places add up in the same way. So the masses that land in the middle third are always a legal choice.",
        "Each mass lands in the middle third with probability 1/3. So on average n/3 masses are chosen. You need a little more than the average, and a random variable that is not constant sometimes exceeds its average.",
        "Repeat: draw a random 64-bit number t, compute a·t modulo 2^64 for each mass, and take the masses with 2^64 < 3·(that value) < 2^65. Stop when 3·s > n.",
        "In C++ and Rust unsigned 64-bit multiplication already works modulo 2^64. Compare with the two constants 2^64/3 rounded down and 2·2^64/3 rounded down, or use 128 bits.",
    ],
    proof="""
    **The choice is always legal.** Let x, y, z land in the open middle third of the clock and suppose x + y = z. The places of x and y add up to a number strictly between 2/3 and 4/3. Round the clock this is above 2/3 or below 1/3, never inside the middle third. But it is the place of z, a contradiction. The case x = y is included.

    **Enough weights, sometimes.** Let X(θ) be the number of chosen masses for a real turn θ in [0, 1). For each a, the point a·θ is uniform on the clock, so the mean of X is exactly n/3.

    **How often is X above its mean?** Let m be the smallest mass, let f be 1 on the middle third and 0 elsewhere, and look at the wave e^(−2πi·m·θ). The average of f(aθ) times this wave is 0 unless m is a multiple of a. Since a ≥ m, only a = m remains, and it gives c = ∫ from 1/3 to 2/3 of e^(−2πiθ) dθ with |c| = sin(π/3)/π > 0.275. So the average of |X − n/3| is at least 0.275. Positive and negative parts balance, so the average of max(0, X − n/3) is at least 0.137. This quantity never exceeds 2n/3. Therefore X > n/3 with probability at least 0.137 / (2n/3) > 0.2/n. The expected number of draws is below 5n. In practice it is a handful.

    **Whole numbers instead of real turns.** θ = t/2^64 with a random whole t. X is a step function with at most 3·Σa ≤ 6·10^12 steps. Between real and discrete turns the probability changes by at most about 6·10^12 / 2^64 < 4·10^(−7), which is far below 0.2/n ≥ 10^(−4).
    """,
    complexity="O(n) per draw and fewer than 5n expected draws, so O(n²) expected time, at most about 2·10^7 steps. O(n) memory. The result is always correct; only the running time is random.",
    failure="Relying on a fixed pattern such as *odd masses* or *the heaviest third*. For masses 1, 2, 4, 8, 16, 32 both fail.",
    transfer_q="Now x + y = z is only forbidden for three different weights. Which larger share can you always guarantee with a similar idea, or does the bound stay the same?",
)

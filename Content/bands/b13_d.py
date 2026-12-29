from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def flat_map(rng, n, flips, drop=0.0):
    """Edges of a random planar map: grow a triangulation, then flip diagonals towards even degrees."""
    faces = {frozenset((0, 1, 2)), frozenset((0, 1, 3)), frozenset((0, 2, 3)), frozenset((1, 2, 3))}
    for v in range(4, n):
        f = rng.choice(sorted(faces, key=sorted))
        a, b, c = sorted(f)
        faces -= {f}
        faces |= {frozenset((a, b, v)), frozenset((a, c, v)), frozenset((b, c, v))}
    near = [set() for _ in range(n)]
    for f in faces:
        for a in f:
            near[a] |= f - {a}
    for _ in range(flips):
        a = rng.randrange(n)
        b = rng.choice(sorted(near[a]))
        c, d = sorted(x for x in near[a] & near[b] if frozenset((a, b, x)) in faces)
        if d in near[c] or min(len(near[a]), len(near[b])) <= 3:
            continue
        gain = len(near[a]) + len(near[b]) - len(near[c]) - len(near[d])
        if gain < 2 and rng.random() < 0.85:
            continue
        faces -= {frozenset((a, b, c)), frozenset((a, b, d))}
        faces |= {frozenset((c, d, a)), frozenset((c, d, b))}
        near[a].remove(b); near[b].remove(a)
        near[c].add(d); near[d].add(c)
    name = list(range(1, n + 1))
    rng.shuffle(name)
    edges = [(name[a], name[b]) for a in range(n) for b in sorted(near[a]) if a < b and rng.random() >= drop]
    rng.shuffle(edges)
    return f"{n} {len(edges)}\n" + "".join(f"{a} {b}\n" for a, b in edges)


def gen_e04(rng, i):
    n = [6, 9, 12, 16, 20, 24, 28, 32, 40, 50, 60, 90][i]
    return flat_map(rng, n, 40 * n, 0.1 if i % 4 == 1 else 0.0)


E04 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m = data[0], data[1]
    near = [set() for _ in range(n + 1)]
    for j in range(2, 2 + 2 * m, 2):
        a, b = data[j], data[j + 1]
        near[a].add(b)
        near[b].add(a)
    present = [False] + [True] * n
    low = [v for v in range(1, n + 1) if len(near[v]) <= 5]
    story = []                                  # what was done, to be undone backwards
    while low:
        v = low.pop()
        if not present[v] or len(near[v]) > 5:
            continue
        around = list(near[v])
        present[v] = False
        for w in around:
            near[w].remove(v)
        story.append((v, around))
        if len(around) == 5:
            a, b = next((a, b) for a in around for b in around if a != b and b not in near[a])
            if len(near[a]) < len(near[b]):
                a, b = b, a
            present[b] = False                  # b melts into a
            for w in near[b]:
                near[w].remove(b)
                near[w].add(a)
                near[a].add(w)
            low += [w for w in near[b] if len(near[w]) <= 5]
            story.append((b, a))
            if len(near[a]) <= 5:
                low.append(a)
        low += [w for w in around if present[w] and len(near[w]) <= 5]
    colour = [0] * (n + 1)
    for v, what in reversed(story):
        if isinstance(what, int):
            colour[v] = colour[what]
        else:
            used = {colour[w] for w in what}
            colour[v] = next(c for c in range(1, 6) if c not in used)
    print(*colour[1:])

main()
"""

exercise(
    id="B13-E04", slot="guided", title="Five paints and a hole in the proof", family="b13-five-paints", skill="proof-repair", level=3080, minutes=90,
    statement="""
    A map shows `n` districts. Some pairs share a border. The border graph can be drawn on paper without crossing lines. Paint each district with one of **five** colours, so that districts with a common border get different colours.

    A colleague offers this proof that it always works: "Such a graph always has a district with at most five neighbours. Remove it. Paint the rest, which is possible by induction. Put the district back and give it a colour that no neighbour has."

    The first sentence is true. The last one has a hole. Find it, repair the proof, and turn the repaired proof into a program.
    """,
    input="First line `n` and `m`. Then `m` lines `a b`: these districts share a border.",
    output="One line with `n` colours from 1 to 5. Any correct painting is accepted.",
    constraints="1 ≤ n ≤ 10^5, 0 ≤ m ≤ 3n. No pair appears twice, a ≠ b. The graph can be drawn without crossings.",
    samples=["6 12\n1 2\n1 3\n1 4\n1 5\n2 3\n3 4\n4 5\n5 2\n6 2\n6 3\n6 4\n6 5\n"],
    tests=["1 0\n", "4 6\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4\n",
           "12 30\n1 2\n1 3\n1 4\n1 5\n1 6\n2 3\n3 4\n4 5\n5 6\n6 2\n12 7\n12 8\n12 9\n12 10\n12 11\n7 8\n8 9\n9 10\n10 11\n11 7\n2 7\n2 8\n3 8\n3 9\n4 9\n4 10\n5 10\n5 11\n6 11\n6 7\n"],
    gen=gen_e04, n=12,
    solution=E04,
    oracle=r"""
    import sys
    sys.setrecursionlimit(10000)
    n, m = map(int, input().split())
    near = [set() for _ in range(n)]
    for _ in range(m):
        a, b = map(int, input().split())
        near[a - 1].add(b - 1)
        near[b - 1].add(a - 1)
    colour = [0] * n

    def fill(left):
        # always continue with the district that has the fewest free colours
        if not left:
            return True
        v = min(left, key=lambda x: (5 - len({colour[w] for w in near[x]} - {0}), -len(near[x])))
        used = {colour[w] for w in near[v]}
        for c in range(1, 6):
            if c not in used:
                colour[v] = c
                if fill(left - {v}):
                    return True
        colour[v] = 0
        return False

    fill(frozenset(range(n)))
    print(*colour)
    """,
    checker=r"""
    def check(inp, out, expected):
        d = list(map(int, inp.split()))
        n, m = d[0], d[1]
        try:
            c = [int(x) for x in out.split()]
        except ValueError:
            return False
        if len(c) != n or not all(1 <= x <= 5 for x in c):
            return False
        return all(c[d[j] - 1] != c[d[j + 1] - 1] for j in range(2, 2 + 2 * m, 2))
    """,
    wrong=[("follows the broken proof and needs a sixth colour", swap(swap(E04, "if len(around) == 5:", "if False:"), "range(1, 6) if", "range(1, 7) if")),
           ("melts two neighbours together without checking that they share no border", swap(E04, "if a != b and b not in near[a])", "if a != b)")),
           ("paints the districts in the order of their numbers", r"""
    n, m = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(m):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)
    colour = [0] * (n + 1)
    for v in range(1, n + 1):
        used = {colour[w] for w in near[v]}
        colour[v] = next(c for c in range(1, n + 2) if c not in used)
    print(*colour[1:])
    """)],
    hints=[
        "Read the last sentence of the proof slowly. For how many neighbours is it certainly true? What if a district has exactly five?",
        "Five neighbours may carry five different colours. Then nothing is left. You would like to know in advance that two of them have the same colour.",
        "Could all five neighbours share borders with each other? Together with the removed district they would form six districts that all touch each other. That cannot be drawn without crossings.",
        "So two of the five neighbours, a and b, share no border. After the district is removed, treat a and b as one district. The graph can still be drawn, because they can be joined through the empty place.",
        "Keep neighbour sets and a list of districts with at most five neighbours. Remove one. If it had five neighbours, melt two that do not touch into one, moving the smaller set into the larger one. Record everything. Then go backwards: a melted district copies its colour, a removed one takes a free colour.",
        "Undo step: `colour[v] = colour[a]` for a melted district; otherwise `colour[v] = first colour not used around v`, where *around v* is the list saved when v was removed.",
    ],
    proof="""
    **The hole.** With at most four neighbours, one of five colours is free. With five neighbours, the painting that induction delivers may use five different colours around the district. Then the last sentence is false.

    **A district with at most five neighbours exists.** A graph with n ≥ 3 nodes that can be drawn without crossings has at most 3n − 6 edges. The degrees add up to less than 6n, so some degree is at most 5.

    **Repair.** We prove by induction on n: every such graph can be painted with five colours. For n = 1 this is clear. Let v have at most five neighbours.

    *At most four neighbours.* Remove v, paint the rest by induction, and give v a free colour.

    *Exactly five neighbours.* Not all pairs among them can share a border. Otherwise v and its neighbours would be six nodes with all 15 edges, but at most 3·6 − 6 = 12 are possible. Let a and b be two neighbours of v without a common border. Remove v and melt a and b into one node, which gets all neighbours of both. The result can be drawn without crossings: shrink the lines a–v and v–b in the old drawing until the three nodes meet in one point. It has n − 2 nodes. Paint it by induction. Give a and b both the colour of the melted node. This is allowed, because a and b share no border, and every neighbour of either was a neighbour of the melted node. The five neighbours of v now use at most four colours, so a colour is free for v.

    **Program.** It performs these steps in a loop and records them. The colours are assigned in reverse order, so every colour that is read has already been set. The candidate list always contains every present district with at most five neighbours, because each district whose set changes is checked again. So the loop ends only when no district is left.
    """,
    complexity="Each melting moves the smaller set into the larger, so a border entry is moved O(log n) times. O((n + m) log n) expected time with hash sets, O(n + m) memory.",
    failure="Trying to repair the painting afterwards by recolouring a neighbour. That can also work, with a careful argument about two-coloured chains, but swapping a single colour usually creates a new conflict.",
    transfer_q="Why does the same repair not prove that four colours are enough? Name the exact step that fails when v has four or five neighbours and only four colours exist.",
)


def gen_e05(rng, i):
    n = rng.randint(1, 7)
    order = list(range(1, n + 1))
    rng.shuffle(order)
    p = [0.3, 0.6, 0.85, 1.0][i % 4]
    rows = [(order[a], order[b]) for b in range(n) for a in range(b) if rng.random() < p]
    rng.shuffle(rows)
    return f"{n} {len(rows)} {rng.randint(1, n)}\n" + "".join(f"{a} {b}\n" for a, b in rows)


E05 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m, k = data[:3]
    below = [[] for _ in range(n + 1)]
    waiting = [0] * (n + 1)
    for j in range(3, 3 + 2 * m, 2):
        below[data[j]].append(data[j + 1])
        waiting[data[j + 1]] += 1
    order = [v for v in range(1, n + 1) if waiting[v] == 0]
    for v in order:
        for w in below[v]:
            waiting[w] -= 1
            if waiting[w] == 0:
                order.append(w)
    better = [0] * (n + 1)                  # bit x of better[v]: x is certainly better than v
    for v in order:
        mine = better[v] | 1 << v
        for w in below[v]:
            better[w] |= mine
    worse = [0] * (n + 1)
    for v in reversed(order):
        for w in below[v]:
            worse[v] |= worse[w] | 1 << w
    for v in order:
        if bin(better[v]).count("1") == k - 1 and bin(worse[v]).count("1") == n - k:
            print("SETTLED", v)
            return
    x = order[k - 1]
    if bin(better[x]).count("1") != k - 1:  # move x up as far as the answers allow
        first = [v for v in order if better[x] >> v & 1]
        other = first + [x] + [v for v in order if v != x and not better[x] >> v & 1]
    else:                                   # move x down as far as the answers allow
        last = [v for v in order if worse[x] >> v & 1]
        other = [v for v in order if v != x and not worse[x] >> v & 1] + [x] + last
    print("OPEN")
    print(*order)
    print(*other)

main()
"""

exercise(
    id="B13-E05", slot="guided", title="The judge who stopped too early", family="b13-unsettled-rank", skill="adversary-bounds", level=3000, minutes=65,
    statement="""
    A tasting judge compares wines in pairs. There is a strict true ranking of all `n` wines, and every comparison names the better one correctly. After `m` comparisons the judge stops and announces the wine in place `k` of the ranking.

    You represent a winery that doubts the result. If the answers so far fix the wine in place `k`, you must accept it. Otherwise you can win the case by presenting two complete rankings. Both must agree with all answers, but they must have different wines in place `k`.
    """,
    input="First line `n`, `m` and `k`. Then `m` lines `a b`: wine `a` was better than wine `b`.",
    output="`SETTLED x` if wine `x` is in place `k` of every possible ranking. Otherwise `OPEN`, followed by two lines with one ranking each, best wine first. Any valid pair of rankings is accepted.",
    constraints="1 ≤ k ≤ n ≤ 2000, 0 ≤ m ≤ 20000. The answers do not contradict each other. A pair may appear more than once.",
    samples=["5 5 3\n1 2\n1 3\n2 3\n3 4\n3 5\n", "4 3 2\n1 2\n1 3\n3 4\n"],
    tests=["1 0 1\n", "3 0 2\n", "3 2 1\n1 2\n1 3\n", "3 2 2\n1 2\n1 3\n", "4 3 4\n1 2\n2 3\n3 4\n", "6 5 3\n1 3\n2 3\n3 4\n3 5\n3 6\n", "4 4 2\n1 2\n1 2\n1 3\n1 4\n"],
    gen=gen_e05, n=14,
    solution=E05,
    oracle=r"""
    from itertools import permutations
    n, m, k = map(int, input().split())
    facts = [tuple(map(int, input().split())) for _ in range(m)]
    seen = {}
    for p in permutations(range(1, n + 1)):
        place = {v: i for i, v in enumerate(p)}
        if p[k - 1] not in seen and all(place[a] < place[b] for a, b in facts):
            seen[p[k - 1]] = p
            if len(seen) == 2:
                break
    if len(seen) == 1:
        print("SETTLED", *seen)
    else:
        print("OPEN")
        for p in seen.values():
            print(*p)
    """,
    checker=r"""
    def check(inp, out, expected):
        d = list(map(int, inp.split()))
        n, m, k = d[:3]
        words, good = out.split(), expected.split()
        if not words or not good or words[0] != good[0]:
            return False
        if words[0] == "SETTLED":
            return words == good
        try:
            x = [int(t) for t in words[1:]]
        except ValueError:
            return False
        first, second = x[:n], x[n:]
        for p in (first, second):
            if sorted(p) != list(range(1, n + 1)):
                return False
            place = {v: i for i, v in enumerate(p)}
            if any(place[d[j]] > place[d[j + 1]] for j in range(3, 3 + 2 * m, 2)):
                return False
        return first[k - 1] != second[k - 1]
    """,
    wrong=[("counts only wines that were compared directly", swap(swap(E05, "better[w] |= mine", "better[w] |= 1 << v"), "worse[v] |= worse[w] | 1 << w", "worse[v] |= 1 << w")),
           ("presents the same place-k wine twice when it can only move down", swap(E05, "if bin(better[x]).count(\"1\") != k - 1:", "if True:")),
           ("calls it settled when k − 1 wines are known to be better", swap(E05, " and bin(worse[v]).count(\"1\") == n - k", ""))],
    hints=[
        "What does it take for a wine to be in place k with certainty? Think about how many wines must be known to be better, and how many worse.",
        "In the second sample, wine 1 is best. Wine 4 is worse than 3. Write down all possible rankings: 1 2 3 4, 1 3 2 4 and 1 3 4 2. Which wines can be second?",
        "Knowledge spreads: if a beats b and b beats c, then a is better than c. For each wine count all that are certainly better (B) and all that are certainly worse (W). Which places can the wine take?",
        "Exactly the places B + 1 to n − W are possible. So a wine is fixed in place k only if B = k − 1 and W = n − k. Sets of up to 2000 wines are best kept as bit sets.",
        "Build one ranking by repeatedly taking a wine that no remaining wine beats. Let x be its wine in place k. If B(x) ≠ k − 1, make a second ranking: the wines better than x, then x, then the rest. Otherwise: everything not worse than x, then x, then the worse ones.",
        "To keep a partial list consistent, filter the first ranking instead of sorting again: `[v for v in order if better[x] >> v & 1]` has the right inner order.",
    ],
    proof="""
    Let B(x) be the set of wines that are better than x by a chain of answers, and W(x) the set of those that are worse.

    **Lemma.** x can be in place p exactly when |B(x)| + 1 ≤ p ≤ n − |W(x)|. The bounds are clear, since B(x) must stand before x and W(x) behind it. We only need the two extreme places. Take any valid ranking L. Move all of B(x) to the front, then x, then the others, and keep the order of L within each group. If a beats b, the order stays right: if b is in B(x), so is a; if b = x, then a is in B(x); if b is among the others, then a is in an earlier group or stands before b as in L. So this ranking is valid, and x has place |B(x)| + 1. The other end works in the same way.

    **Settled.** If |B(x)| = k − 1 and |W(x)| = n − k, the lemma leaves only place k for x, and the program announces x. This is right.

    **Open.** Otherwise let x be the wine in place k of the first ranking. Then |B(x)| ≤ k − 1 and |W(x)| ≤ n − k, and at least one of these is strict, because x is not settled. If |B(x)| < k − 1, the moved ranking puts x in place |B(x)| + 1 < k. If |W(x)| < n − k, the other one puts x behind place k. Then a different wine has place k, and the two rankings prove that the answers do not decide the case.

    **What this means for any judge.** An opponent who controls the truth can wait with the decision between the two rankings until the judge announces a result, and then choose the other one. So no correct method may stop before some wine satisfies both counts.
    """,
    complexity="O((n + m)·n/64) word operations for the bit sets, about 7·10^5 for the largest input, and O(n²/64) words of memory.",
    failure="Looking only at the wine that is in place k of one ranking and asking whether its direct neighbours were compared. The ranking can also change through wines that are far away.",
    transfer_q="The judge announces the set of the best k wines, not their order. Which counts must be satisfied now, and for how many wines?",
)


def gen_e06(rng, i):
    n = rng.randint(2, 8) if i < 11 else 60
    if i % 3 == 0:
        row = [rng.randint(1, 30) for _ in range(n)]
    elif i % 3 == 1:
        g = rng.choice([2, 3, 6])
        row = [g * rng.choice([1, 2, 3, 4, 5, 6, 10, 12]) for _ in range(n)]
    else:
        row = [2 ** rng.randint(0, 6) * 3 ** rng.randint(0, 4) * 5 ** rng.randint(0, 2) for _ in range(n)]
    if i == 11:
        row = [x * 10 ** 6 for x in row]
    return f"{n}\n{' '.join(map(str, row))}\n"


exercise(
    id="B13-E06", slot="guided", title="Long tunnels are cheap here", family="b13-widest-span-cheapest", skill="simpler-structure", level=3000, minutes=45,
    statement="""
    Along a mountain ridge there are `n` stations with the numbers `a_1 … a_n`. A tunnel may be dug directly between any two stations i < j. Because of an odd law, its price is the greatest common divisor of **all** numbers from a_i to a_j, both ends included.

    The stations must be connected so that everybody can reach everybody, directly or through other stations. What is the lowest total price?

    There are about 2·10^10 possible tunnels. You do not need a clever way to go through them.
    """,
    input="First line `n`. Second line `a_1 … a_n`.",
    output="The lowest total price.",
    constraints="2 ≤ n ≤ 2·10^5, 1 ≤ a_i ≤ 10^12",
    samples=["5\n12 6 4 10 15\n"],
    tests=["2\n9 6\n", "3\n6 6 6\n", "3\n4 7 4\n", "4\n8 12 18 27\n", "6\n30 30 30 7 30 30\n", "5\n1000000000000 1000000000000 999999999999 1000000000000 1000000000000\n"],
    gen=gen_e06, n=12,
    solution=r"""
    import sys
    from math import gcd

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, a = data[0], data[1:]
        from_right = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            from_right[i] = gcd(from_right[i + 1], a[i])
        total, from_left = from_right[0], a[0]
        for i in range(1, n - 1):
            from_left = gcd(from_left, a[i])
            total += min(from_left, from_right[i])
        print(total)

    main()
    """,
    oracle=r"""
    from math import gcd
    n = int(input())
    a = list(map(int, input().split()))
    tunnels = []
    for i in range(n):
        g = a[i]
        for j in range(i + 1, n):
            g = gcd(g, a[j])
            tunnels.append((g, i, j))
    group, total = list(range(n)), 0
    for g, i, j in sorted(tunnels):
        x, y = group[i], group[j]
        if x != y:
            total += g
            group = [y if t == x else t for t in group]
    print(total)
    """,
    wrong=[("digs only between neighbours", r"""
    from math import gcd
    n = int(input())
    a = list(map(int, input().split()))
    print(sum(gcd(x, y) for x, y in zip(a, a[1:])))
    """), ("digs everything from the first station", r"""
    from math import gcd
    n = int(input())
    a = list(map(int, input().split()))
    g, total = a[0], 0
    for x in a[1:]:
        g = gcd(g, x)
        total += g
    print(total)
    """), ("pays the smallest price for every tunnel", r"""
    from math import gcd
    n = int(input())
    print(gcd(*map(int, input().split())) * (n - 1))
    """)],
    hints=[
        "What happens to the price when you make a tunnel longer at one end? Can it rise?",
        "Take 4 7 4. The tunnel 1–3 costs 1. The tunnels 1–2 and 2–3 also cost 1. Now take 30 30 7. Which tunnels would you never dig?",
        "A longer stretch has a divisor that divides the old one, so it is never more expensive. Compare a tunnel i–j in the middle with the three tunnels i–n, 1–n and 1–j.",
        "In a loop, the most expensive link is unnecessary. So only tunnels that touch station 1 or station n matter. That is about 2n tunnels instead of n²/2.",
        "The tunnel 1–n is the cheapest of all, so take it. Each other station v then needs one tunnel, to 1 or to n. These choices do not influence each other.",
        "Total = gcd of everything + Σ over the inner stations of min(gcd(a_1 … a_v), gcd(a_v … a_n)). Two passes compute all values.",
    ],
    proof="""
    Write c(i, j) for the price. If the stretch i … j lies inside the stretch p … q, then c(p, q) divides c(i, j), so c(p, q) ≤ c(i, j).

    **Inner tunnels are unnecessary.** Let 1 < i < j < n. The tunnels i–n, 1–n and 1–j form a loop with i–j. All three stretches contain i … j, so none of them costs more. Take a cheapest connected plan that contains the fewest inner tunnels. If it contains the inner tunnel i–j, remove it. The plan falls into two parts with i and j on different sides. The route i, n, 1, j must cross from one part to the other, so one of the three tunnels joins the parts again. The price does not rise, and there is one inner tunnel less. This contradicts the choice. So some cheapest plan uses only tunnels that touch 1 or n.

    **The best such plan.** The tunnel 1–n has the widest stretch and the lowest price G. If a cheapest plan does not contain it, add it and remove another tunnel of the loop that arises. The price does not rise. The removed tunnel also touches 1 or n, so the form of the plan is kept. Now 1 and n are connected. A connected plan without loops has n − 1 tunnels, and each remaining one joins an inner station v to 1 or to n. Exactly one per inner station is needed. The cheaper choice for v costs min(c(1, v), c(v, n)), and the choices are independent.
    """,
    complexity="O(n + log max a) divisions in total for the running divisors, up to a small factor, and O(n) memory. The total stays below 2·10^17.",
    failure="Reaching for a fast method for cheapest connections on a dense graph, with search structures for range divisors. It can be made to work, takes hundreds of lines, and hides that almost all tunnels are useless.",
    transfer_q="The price is now the *largest* number between a_i and a_j. In which direction does the comparison of stretches go, and which tunnels survive?",
)

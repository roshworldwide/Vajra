from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e13(rng, i):
    n, m = (rng.randint(2, 7), rng.randint(3, 14)) if i < 11 else (50, 300)
    rows = []
    for t in range(m):
        if i % 3 == 0:
            a = t % n + 1
            b = a % n + 1
            if rng.random() < 0.3:
                a, b = rng.sample(range(1, n + 1), 2)
        else:
            a, b = rng.sample(range(1, n + 1), 2)
        rows.append(f"{a} {b}\n")
    return f"{n} {m}\n" + "".join(rows)


E13 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m = data[0], data[1]
    ends = [(data[j], data[j + 1]) for j in range(2, 2 + 2 * m, 2)]
    up = [0] * (n + 1)
    left = [0] * (n + 1)
    right = [0] * (n + 1)
    flip = [False] * (n + 1)

    def push(x):
        if flip[x]:
            a, b = left[x], right[x]
            left[x], right[x] = b, a
            flip[a] = not flip[a]
            flip[b] = not flip[b]
            flip[x] = False

    def is_top(x):
        p = up[x]
        return p == 0 or (left[p] != x and right[p] != x)

    def rotate(x):
        p = up[x]
        g = up[p]
        if not is_top(p):
            if left[g] == p:
                left[g] = x
            else:
                right[g] = x
        if left[p] == x:
            b = right[x]
            left[p], right[x] = b, p
        else:
            b = left[x]
            right[p], left[x] = b, p
        if b:
            up[b] = p
        up[p], up[x] = x, g

    def splay(x):
        chain = [x]
        while not is_top(chain[-1]):
            chain.append(up[chain[-1]])
        for y in reversed(chain):
            push(y)
        while not is_top(x):
            p = up[x]
            if not is_top(p):
                rotate(p if (left[up[p]] == p) == (left[p] == x) else x)
            rotate(x)

    def access(x):
        last, y = 0, x
        while y:
            splay(y)
            right[y] = last
            last, y = y, up[y]
        splay(x)

    def make_root(x):
        access(x)
        flip[x] = not flip[x]

    start = total = 0
    for end, (a, b) in enumerate(ends):
        while True:
            make_root(a)
            access(b)
            if not up[a]:
                break
            u, v = ends[start]          # the oldest cable leaves the window
            make_root(u)
            access(v)
            left[v] = 0
            up[u] = 0
            start += 1
        make_root(a)
        up[a] = b
        total += end - start + 1
    print(total)

main()
"""

exercise(
    id="B12-E13", slot="checkpoint", title="Quiet pages of the logbook", family="b12-loopless-stretches", skill="dynamic-forests", level=2860, minutes=70,
    statement="""
    A telephone company has a logbook with `m` lines. Line `t` names two different villages that were joined by a new cable on day `t`. The same two villages can appear more than once, and each time it is another cable.

    A historian picks some consecutive lines of the logbook, at least one, and draws only the cables of these lines on an empty map. The choice is called quiet if the drawing contains no closed loop. Two cables between the same villages are a loop.

    How many choices of consecutive lines are quiet?
    """,
    input="First line `n` (villages) and `m`. Then `m` lines `a b`.",
    output="The number of quiet choices.",
    constraints="2 ≤ n ≤ 10^5, 1 ≤ m ≤ 10^5, a ≠ b",
    samples=["4 5\n1 2\n2 3\n3 1\n3 4\n1 2\n"],
    tests=["2 1\n1 2\n", "2 4\n1 2\n2 1\n1 2\n1 2\n", "5 4\n1 2\n2 3\n3 4\n4 5\n", "4 8\n1 2\n2 3\n3 4\n4 1\n1 3\n2 4\n1 2\n3 4\n",
           "6 7\n1 2\n3 4\n5 6\n2 3\n4 5\n6 1\n1 4\n", "3 6\n1 2\n2 3\n1 3\n1 2\n2 3\n1 3\n"],
    gen=gen_e13, n=12,
    solution=E13,
    oracle=r"""
    n, m = map(int, input().split())
    ends = [tuple(map(int, input().split())) for _ in range(m)]
    total = 0
    for s in range(m):
        group = list(range(n + 1))
        members = [[v] for v in range(n + 1)]
        for a, b in ends[s:]:
            x, y = group[a], group[b]
            if x == y:
                break
            total += 1
            for v in members[x]:
                group[v] = y
            members[y] += members[x]
    print(total)
    """,
    wrong=[("starts afresh behind the newest line whenever a loop closes", r"""
    n, m = map(int, input().split())
    group = list(range(n + 1))
    start = total = 0
    for t in range(m):
        a, b = map(int, input().split())
        if group[a] == group[b]:
            group = list(range(n + 1))
            start = t
        x, y = group[a], group[b]
        group = [y if g == x else g for g in group]
        total += t - start + 1
    print(total)
    """), ("only notices repeated pairs", r"""
    n, m = map(int, input().split())
    last, start, total = {}, 0, 0
    for t in range(m):
        key = tuple(sorted(map(int, input().split())))
        start = max(start, last.get(key, -1) + 1)
        last[key] = t
        total += t - start + 1
    print(total)
    """), ("removes only one old cable when a loop closes", swap(E13, "            start += 1\n        make_root(a)", "            start += 1\n            break\n        make_root(a)"))],
    hints=[
        "Fix the last line of the choice. If the lines 5 to 9 are quiet, what do you know about the lines 6 to 9?",
        "In the sample the lines 1–2, 2–3 are quiet, and 3–1 closes a loop. Which old lines must go before 3–1 can enter? Is it enough to drop the very first one?",
        "For each last line there is an earliest possible first line, and it never moves backwards. So lines enter at one end and leave at the other, each at most once.",
        "The lines in play always form a forest. You must answer *are a and b connected?*, add a cable, and remove the oldest cable, which can be anywhere in the forest. An ordinary union structure cannot remove. A forest of splay trees can.",
        "Keep `start`. For each new line (a, b): while a and b are connected, remove the cable of line `start` and increase `start`. Then add (a, b). Add end − start + 1 to the total.",
        "Connected test: make_root(a), access(b), then look whether `up[a]` is nonzero. Removal of (u, v): make_root(u), access(v), then clear `left[v]` and `up[u]`.",
    ],
    proof="""
    **Part of a quiet choice is quiet.** Taking cables away cannot create a loop. So for each last line e there is a smallest first line s(e) such that exactly the choices s(e) … e, s(e)+1 … e, …, e … e are quiet. If s(e+1) were smaller than s(e), then s(e+1) … e would be part of a quiet choice and quiet, which contradicts the choice of s(e). So s never moves backwards.

    **The loop keeps this value.** Before line e is added, the lines start … e−1 are quiet with start = s(e−1) (for e = 0 the window is empty). The new cable closes a loop exactly when its ends are already connected by the cables in play. While they are, start … e is not quiet, so s(e) > start and the oldest cable must go. When they are not connected, start … e is quiet and every earlier start has been excluded, so start = s(e). The program then adds e − s(e) + 1 choices.

    **The structure is used legally.** Cables are added only between unconnected villages, so the graph in play is a forest at every moment. Each removal names a cable that is present. After make_root(u) and access(v) the route from u to v is the single cable, u is the left child of v, and clearing the two pointers removes it. If two cables join the same villages, they are never in play together, so the pair of villages identifies the cable.
    """,
    complexity="Each line enters once and leaves at most once, and there are at most 2m connection tests. O((n + m) log n) amortized time, O(n + m) memory. The count reaches about 5·10^9.",
    failure="Restarting from the newest line when a loop closes. Often only a few old lines are to blame, and the quiet choices that start in between are lost.",
    transfer_q="A choice now counts as quiet if its drawing has at most one loop. What must the structure store in addition, and is the start still never moving backwards?",
)


def gen_e14(rng, i):
    n = rng.randint(1, 8) if i < 11 else 45
    k = rng.randint(1, n)
    top = [4, 9, 30][i % 3] if i < 11 else 10 ** 6
    xs = sorted(rng.sample(range(1, max(3 * n, top) + 1), n))
    ws = [rng.randint(1, top) for _ in range(n)]
    return f"{n} {k}\n" + "".join(f"{x} {w}\n" for x, w in zip(xs, ws))


E14 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, k = data[0], data[1]
    x, w = [0] + data[2::2], [0] + data[3::2]
    W, M = [0] * (n + 1), [0] * (n + 1)
    for i in range(1, n + 1):
        W[i] = W[i - 1] + w[i]
        M[i] = M[i - 1] + 2 * w[i] * x[i]       # all costs are doubled

    def relaxed(fee):
        # cheapest (doubled cost + fee * stations), and the number of stations used
        cost, used = [0] * (n + 1), [0] * (n + 1)
        line = [0] * (n + 1)                    # line i: value at 2x is line[i] - W[i] * 2x
        deck = [0]
        head = 0
        for j in range(1, n + 1):
            at = 2 * x[j]
            while head + 1 < len(deck) and line[deck[head + 1]] - W[deck[head + 1]] * at <= line[deck[head]] - W[deck[head]] * at:
                head += 1
            i = deck[head]
            cost[j] = line[i] - W[i] * at + at * W[j] - M[j] + fee
            used[j] = used[i] + 1
            line[j] = cost[j] + M[j]
            while len(deck) - head >= 2:
                a, b = deck[-2], deck[-1]
                if (line[b] - line[a]) * (W[j] - W[b]) >= (line[j] - line[b]) * (W[b] - W[a]):
                    deck.pop()
                else:
                    break
            deck.append(j)
        return cost[n], used[n]

    low, high = 0, x[n] * W[n] + 1          # smallest t such that fee 2t + 1 uses at most k stations
    while low < high:
        t = (low + high) // 2
        if relaxed(2 * t + 1)[1] <= k:
            high = t
        else:
            low = t + 1
    print((relaxed(2 * low)[0] - 2 * low * k) // 2)

main()
"""

exercise(
    id="B12-E14", slot="checkpoint", title="Grape carts rolling downhill", family="b12-forward-stations", skill="lagrangian-dp", level=2900, minutes=80,
    statement="""
    A vineyard lies along one long slope. There are `n` parcels. Parcel `i` is `x_i` metres from the top and yields `w_i` kilograms of grapes. Carts can only roll downhill, so grapes from a parcel go to the next pressing station at the same place or further down. Moving one kilogram by one metre costs one cent.

    The owner wants to build exactly `k` stations. Every station stands at a parcel, no parcel gets two, and there must be a station at the lowest parcel, because otherwise its grapes could not be pressed.

    Find the lowest possible total transport cost.
    """,
    input="First line `n` and `k`. Then `n` lines `x_i w_i`, from the top to the bottom.",
    output="The lowest total cost in cents.",
    constraints="1 ≤ k ≤ n ≤ 2·10^5, 1 ≤ x_1 < x_2 < … < x_n ≤ 10^6, 1 ≤ w_i ≤ 10^6",
    samples=["5 2\n1 4\n3 1\n4 6\n8 2\n9 3\n"],
    tests=["1 1\n5 7\n", "3 3\n1 9\n2 9\n3 9\n", "3 1\n1 1000000\n2 1\n1000000 1000000\n", "6 3\n1 1\n2 1\n3 1\n4 1\n5 1\n6 1\n",
           "6 2\n1 5\n2 1\n10 1\n11 9\n20 1\n21 1\n", "7 4\n1 2\n3 2\n5 2\n7 2\n9 2\n11 2\n13 2\n"],
    gen=gen_e14, n=13,
    solution=E14,
    oracle=r"""
    n, k = map(int, input().split())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    INF = float("inf")
    best = [0] + [INF] * n
    for _ in range(k):
        new = [INF] * (n + 1)
        for j in range(1, n + 1):
            price = 0
            for i in range(j - 1, -1, -1):
                price += p[i][1] * (p[j - 1][0] - p[i][0])
                if best[i] + price < new[j]:
                    new[j] = best[i] + price
        best = new
    print(best[n])
    """,
    wrong=[("puts stations at the parcels with the largest yield", r"""
    n, k = map(int, input().split())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    chosen = {n - 1} | set(sorted(range(n - 1), key=lambda i: -p[i][1])[:k - 1])
    total, at = 0, None
    for i in range(n - 1, -1, -1):
        if i in chosen:
            at = p[i][0]
        total += p[i][1] * (at - p[i][0])
    print(total)
    """), ("gives back the fee for the number of stations it happened to use",
           swap(E14, "print((relaxed(2 * low)[0] - 2 * low * k) // 2)", "v, c = relaxed(2 * low)\n    print((v - 2 * low * c) // 2)")),
           ("adds one station at a time and never moves the old ones", r"""
    n, k = map(int, input().split())
    p = [tuple(map(int, input().split())) for _ in range(n)]

    def cost(chosen):
        total, at = 0, None
        for i in range(n - 1, -1, -1):
            if i in chosen:
                at = p[i][0]
            total += p[i][1] * (at - p[i][0])
        return total
    chosen = {n - 1}
    for _ in range(k - 1):
        chosen.add(min((i for i in range(n) if i not in chosen), key=lambda i: cost(chosen | {i})))
    print(cost(chosen))
    """)],
    hints=[
        "Stations cut the row of parcels into k consecutive groups, and each group rolls to its last parcel. Write the cost of one group with running sums of w and of w·x.",
        "Compute the best costs for k = 1, 2, 3, 4 in the sample. By how much does each further station reduce the cost? Compare the reductions.",
        "Each further station saves at most as much as the one before. So a fixed fee per station makes a plan with some number of stations optimal, and a higher fee never leads to more stations.",
        "For one fee the plan is a row of decisions: best[j] = min over i of best[i] + cost(i, j) + fee. For fixed i this is a straight line in x_j. The slopes and the queries are both sorted, so a queue of lines answers in O(1) amortized.",
        "Double all costs, so that all savings are even. Odd fees then never tie. Search for the smallest t for which fee 2t + 1 uses at most k stations. Evaluate once with fee 2t, subtract 2t·k, and halve.",
        "With W and M as running sums, the group i+1 … j costs `x[j] * (W[j] - W[i]) - (M[j] - M[i])`. The line of i has slope −W[i] and height best[i] + M[i].",
    ],
    proof="""
    Let c(i, j) = Σ_{i<t≤j} w_t (x_j − x_t), and let f(k) be the best cost with exactly k groups.

    **Lemma 1.** For a ≤ b < c ≤ d: c(a, c) + c(b, d) ≤ c(a, d) + c(b, c). The right side minus the left side is (x_d − x_c)·(w_{a+1} + … + w_b) ≥ 0, because only the parcels in (a, b] change their target.

    **Lemma 2.** f(k−1) + f(k+1) ≥ 2 f(k). Take best plans with borders 0 = a₀ < … < a_{k−1} = n and 0 = b₀ < … < b_{k+1} = n. Let i be the largest index in 0 … k−2 with a_i ≤ b_{i+1}. It exists, as a₀ = 0. Then b_{i+2} ≤ a_{i+1}: for i < k−2 because i+1 fails the condition, and for i = k−2 because a_{k−1} = n. So the group (b_{i+1}, b_{i+2}] lies inside (a_i, a_{i+1}]. Exchange the tails: a₀ … a_i, b_{i+2} … b_{k+1} has i + 1 + (k − 1 − i) = k groups, and b₀ … b_{i+1}, a_{i+1} … a_{k−1} has (i+1) + 1 + (k−2−i) = k groups. Lemma 1 with a = a_i, b = b_{i+1}, c = b_{i+2}, d = a_{i+1} says that the total does not grow.

    **Search.** After doubling, all savings f(j) − f(j+1) are even and, by Lemma 2, never increase with j. For fee F the function f(j) + F·j is smallest at every j with *savings before j ≥ F ≥ savings from j on*. An odd F never equals a saving, so the number of stations is unique, also for every prefix of the row. Ties between lines therefore never hide a different count. With t minimal, fee 2t+1 uses at most k and fee 2t−1 uses more than k stations. So all savings before k are at least 2t and all from k on are at most 2t. Hence k is optimal for fee 2t, and f(k) = relaxed(2t) − 2t·k.
    """,
    complexity="O(n log(X·W)) time with about 58 passes, O(n) memory. Doubled costs reach 4·10^17 and fit 64 bits. The products in the line comparison do not: use 128 bits in C++ or Rust.",
    failure="Reading the number of stations at a fee where several numbers are optimal, and correcting with that number. The correction must always use k.",
    transfer_q="Carts may now roll uphill at twice the price. Which lemma must be proved again, and what happens to the line trick?",
)


def gen_e15(rng, i):
    n = rng.randint(1, 7) if i < 11 else 8
    p = [0.3, 0.5, 0.8][i % 3]
    pairs = [(a, b) for a in range(1, n + 1) for b in range(1, a) if rng.random() < p]
    k = rng.randint(1, max(1, min(n, 4)))
    return f"{n} {len(pairs)} {k}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


E15 = r"""
import sys

def main():
    MOD = 1_000_000_007
    data = list(map(int, sys.stdin.read().split()))
    n, m, k = data[:3]
    near = [0] * n
    for j in range(3, 3 + 2 * m, 2):
        a, b = data[j] - 1, data[j + 1] - 1
        near[a] |= 1 << b
        near[b] |= 1 << a
    size = 1 << n
    rows = [[0] * size for _ in range(n + 1)]
    for s in range(1, size):
        seen = fresh = s & -s
        while fresh:
            v = (fresh & -fresh).bit_length() - 1
            fresh &= fresh - 1
            more = near[v] & s & ~seen
            seen |= more
            fresh |= more
        if seen == s:
            rows[bin(s).count("1")][s] = 1
    for row in rows:
        for b in range(n):
            bit = 1 << b
            for s in range(size):
                if s & bit:
                    row[s] += row[s ^ bit]

    def times(p, q):
        r = [0] * (n + 1)
        for i, x in enumerate(p):
            if x:
                for j in range(n + 1 - i):
                    r[i + j] += x * q[j]
        return [x % MOD for x in r]

    total = 0
    for s in range(size):
        base = [row[s] for row in rows]
        power, e = [1] + [0] * n, k
        while e:
            if e & 1:
                power = times(power, base)
            base = times(base, base)
            e >>= 1
        total += power[n] if (n - bin(s).count("1")) % 2 == 0 else -power[n]
    for x in range(2, k + 1):
        total = total * pow(x, MOD - 2, MOD) % MOD
    print(total % MOD)

main()
"""

exercise(
    id="B12-E15", slot="checkpoint", title="Teams that can pass a message", family="b12-connected-teams", skill="subset-convolution", level=2880, minutes=70,
    statement="""
    A camp has `n` children. Some pairs know each other. The leaders want to split all children into exactly `k` teams. Teams have no names and no order, and no team is empty.

    A team works only if a message can reach everybody inside it, passed on from one child to another child of the same team who knows them. A team of one child always works.

    In how many ways can the children be split? Print the number modulo 1,000,000,007.
    """,
    input="First line `n`, `m` and `k`. Then `m` lines `a b`: children `a` and `b` know each other.",
    output="The number of ways modulo 1,000,000,007.",
    constraints="1 ≤ k ≤ n ≤ 16, 0 ≤ m ≤ n(n−1)/2. No pair appears twice, a ≠ b.",
    samples=["4 3 2\n1 2\n2 3\n3 4\n", "4 4 2\n1 2\n2 3\n3 4\n4 1\n"],
    tests=["1 0 1\n", "3 0 2\n", "3 0 3\n", "5 4 2\n1 2\n1 3\n1 4\n1 5\n", "4 6 2\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4\n", "6 6 3\n1 2\n2 3\n3 1\n4 5\n5 6\n6 4\n"],
    gen=gen_e15, n=12,
    solution=E15,
    oracle=r"""
    n, m, k = map(int, input().split())
    know = {frozenset(map(int, input().split())) for _ in range(m)}

    def works(team):
        got, rest = [team[0]], set(team[1:])
        for v in got:
            new = {w for w in rest if frozenset((v, w)) in know}
            got += new
            rest -= new
        return not rest

    def split(child, teams):
        if child > n:
            return int(len(teams) == k and all(works(t) for t in teams))
        total = 0
        for t in teams:
            t.append(child)
            total += split(child + 1, teams)
            t.pop()
        if len(teams) < k:
            teams.append([child])
            total += split(child + 1, teams)
            teams.pop()
        return total

    print(split(1, []) % (10 ** 9 + 7))
    """,
    wrong=[("treats the teams as numbered", swap(E15, "    for x in range(2, k + 1):\n        total = total * pow(x, MOD - 2, MOD) % MOD\n", "")),
           ("lets a child belong to several teams", swap(E15, "base = [row[s] for row in rows]", "base = [sum(row[s] for row in rows)] + [0] * n").replace("power[n]", "power[0]")),
           ("demands that all children of a team know each other", swap(E15, "        if seen == s:", "        if all(s & ~near[v] == 1 << v for v in range(n) if s >> v & 1):"))],
    hints=[
        "First decide for each of the 2^n groups of children whether it works as a team. How can you do that quickly with bit operations?",
        "Suppose teams were numbered 1 … k. How many times is each split of the children counted then?",
        "A list of k working teams is a split of all children exactly when two things hold: together they contain everybody, and their sizes add up to n.",
        "For a group S, let a polynomial record how many working teams lie inside S, sorted by size. Its k-th power counts lists of k teams inside S, sorted by total size.",
        "Compute the working groups. Build, for each size, the sums over subsets. For each S raise the polynomial to the power k and take the coefficient of z^n. Add these with sign + if n − |S| is even and − otherwise. Divide by k!.",
        "The final sum is `total += sign * power[n]` over all S. Division by k! means multiplying with modular inverses. This is allowed because k is smaller than the prime.",
    ],
    proof="""
    Let P_S(z) = Σ z^{|T|} over all working teams T ⊆ S. The coefficient of z^n in P_S(z)^k is the number A(S) of lists (T₁, …, T_k) of working teams inside S whose sizes add up to n.

    **Signs.** Consider Σ_S (−1)^{n−|S|} A(S). A list with union U is counted in A(S) for all S that contain U. Its total weight is Σ (−1)^{n−|S|} over U ⊆ S ⊆ all. If U is everybody, this is 1. Otherwise choose a child outside U; the sets with and without this child cancel in pairs, and the weight is 0. So the signed sum counts exactly the lists with full union and sizes adding up to n.

    **Such lists are splits.** Each child is in at least one team because the union is full. The sizes add up to n, so on average each child is in one team, and therefore each child is in exactly one team. In the other direction, each split into k teams gives k! different lists, because the teams are nonempty and disjoint and so are pairwise different. Dividing by k! gives the number of splits. The prime is larger than k, so k! has an inverse.
    """,
    complexity="O(2^n · n²) for the sums over subsets of all sizes and O(2^n · n² log k) for the powers: about 10^8 simple steps for n = 16 in C++ or Rust. O(2^n · n) memory.",
    failure="Forgetting the sizes. The signed sum alone counts coverings, in which one child may be in two teams.",
    transfer_q="You need the answer for every k from 1 to n. How can you avoid running the whole calculation n times?",
)

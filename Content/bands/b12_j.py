from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e21(rng, i):
    n = rng.randint(2, 6) if i < 12 else 30
    m = rng.randint(n - 1, 10) if i < 12 else 120
    top = [2, 4, 9][i % 3] if i < 12 else 50
    rows = []
    for v in range(2, n + 1):
        if rng.random() < 0.93 or i >= 12:
            rows.append((rng.randint(1, v - 1), v))
    while len(rows) < m:
        rows.append(tuple(rng.sample(range(1, n + 1), 2)))
    out = [f"{a} {b} {rng.randint(1, top)} {rng.randint(0, 1)}\n" for a, b in rows]
    rng.shuffle(out)
    return f"{n} {len(out)} {rng.randint(0, n - 1)}\n" + "".join(out)


E21 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m, k = data[:3]
    kinds = [[], []]
    for j in range(3, 3 + 4 * m, 4):
        a, b, w, t = data[j:j + 4]
        kinds[t].append((w, a, b))
    plain, radio = sorted(kinds[0]), sorted(kinds[1])

    def build(fee, radio_first):
        # cheapest network when each radio link costs `fee` more: (cost, radio links used, links used)
        group = list(range(n + 1))
        cost = used = links = i = j = 0
        while i < len(plain) or j < len(radio):
            if i == len(plain):
                take = True
            elif j == len(radio):
                take = False
            else:
                x, y = radio[j][0] + fee, plain[i][0]
                take = x < y or (x == y and radio_first)
            if take:
                w, a, b = radio[j]
                j += 1
            else:
                w, a, b = plain[i]
                i += 1
            while group[a] != a:
                group[a] = group[group[a]]
                a = group[a]
            while group[b] != b:
                group[b] = group[group[b]]
                b = group[b]
            if a != b:
                group[a] = b
                links += 1
                cost += w + fee * take
                used += take
        return cost, used, links

    top = max([w for w, _, _ in plain + radio], default=0) + 1
    low, high = -top, top
    if build(0, True)[2] < n - 1 or build(low, True)[1] < k or build(high, False)[1] > k:
        print(-1)
        return
    while low < high:                       # largest fee at which k radio links are still possible
        fee = (low + high + 1) // 2
        if build(fee, True)[1] >= k:
            low = fee
        else:
            high = fee - 1
    print(build(low, True)[0] - low * k)

main()
"""

exercise(
    id="B12-E21", slot="transfer", title="All licences must be used", family="b12-exactly-k-licences", skill="lagrangian-dp", level=2920, minutes=75,
    statement="""
    A company connects `n` offices. There are `m` possible links. A link joins two offices and has a price. Some links are cables, the others are radio links. Each radio link needs a licence.

    The company builds exactly `n − 1` links, so that every office can reach every other one. The authority has granted `k` licences under one condition: **all** of them must be used. So exactly `k` of the built links must be radio links.

    Find the lowest total price, or `-1` if there is no such network.
    """,
    input="First line `n`, `m` and `k`. Then `m` lines `a b w t`: a link between `a` and `b` with price `w`. It is a radio link if `t` = 1 and a cable if `t` = 0.",
    output="The lowest total price or `-1`.",
    constraints="2 ≤ n ≤ 10^5, 1 ≤ m ≤ 2·10^5, 0 ≤ k ≤ n − 1, 1 ≤ w ≤ 10^6, a ≠ b. Several links may join the same offices.",
    samples=["4 6 2\n1 2 1 0\n2 3 2 0\n3 4 1 0\n1 3 5 1\n2 4 3 1\n1 4 9 1\n", "3 2 0\n1 2 4 1\n2 3 4 0\n"],
    tests=["2 1 1\n1 2 5 1\n", "2 1 0\n1 2 5 1\n", "3 1 0\n1 2 5 0\n", "4 6 2\n1 2 3 0\n2 3 3 0\n3 4 3 0\n1 2 3 1\n2 3 3 1\n3 4 3 1\n",
           "4 6 1\n1 2 1 0\n2 3 1 0\n3 4 1 0\n1 2 7 1\n2 3 7 1\n3 4 7 1\n", "5 8 3\n1 2 2 1\n2 3 2 1\n3 1 2 1\n4 5 2 1\n1 4 6 0\n2 5 6 0\n3 4 1 0\n4 5 1 0\n"],
    gen=gen_e21, n=13,
    solution=E21,
    oracle=r"""
    from itertools import combinations
    n, m, k = map(int, input().split())
    links = [tuple(map(int, input().split())) for _ in range(m)]
    if m <= 12:
        best = -1
        for net in combinations(links, n - 1):
            if sum(t for *_, t in net) != k:
                continue
            group = list(range(n + 1))
            for a, b, _, _ in net:
                x, y = group[a], group[b]
                group = [y if g == x else g for g in group]
            if len(set(group[1:])) == 1:
                price = sum(w for _, _, w, _ in net)
                best = price if best < 0 else min(best, price)
        print(best)
    else:
        # start with as few radio links as possible, then raise the number by the cheapest single exchange
        def grow(order):
            group, net = list(range(n + 1)), []
            for e in order:
                x, y = group[e[0]], group[e[1]]
                if x != y:
                    group = [y if g == x else g for g in group]
                    net.append(e)
            return net
        net = grow(sorted(links, key=lambda e: (e[3], e[2])))
        used = sum(e[3] for e in net)
        while len(net) == n - 1 and used < k:
            best = None
            for r in links:
                if r[3] and r not in net:
                    route = {r[0]: []}
                    todo = [r[0]]
                    for v in todo:
                        for e in net:
                            for x, y in ((e[0], e[1]), (e[1], e[0])):
                                if x == v and y not in route:
                                    route[y] = route[v] + [e]
                                    todo.append(y)
                    for e in route[r[1]]:
                        if not e[3] and (best is None or r[2] - e[2] < best[0]):
                            best = (r[2] - e[2], e, r)
            if best is None:
                break
            net.remove(best[1])
            net.append(best[2])
            used += 1
        print(sum(e[2] for e in net) if len(net) == n - 1 and used == k else -1)
    """,
    wrong=[("corrects with the number of radio links it happened to use", swap(E21, "print(build(low, True)[0] - low * k)", "c = build(low, True)\n    print(c[0] - low * c[1])")),
           ("takes the k cheapest radio links first and completes the network with cables", r"""
    n, m, k = map(int, input().split())
    links = sorted((tuple(map(int, input().split())) for _ in range(m)), key=lambda e: (1 - e[3], e[2]))
    group, price, radio, count = list(range(n + 1)), 0, 0, 0
    for a, b, w, t in links:
        x, y = group[a], group[b]
        if x != y and (t == 0 or radio < k):
            group = [y if g == x else g for g in group]
            price += w; radio += t; count += 1
    print(price if count == n - 1 and radio == k else -1)
    """), ("never notices that too many radio links are unavoidable", swap(E21, " or build(high, False)[1] > k", ""))],
    hints=[
        "Forget the licences. Which network is cheapest, and how many radio links does it contain? You need a way to push this number up or down gently.",
        "In the sample the cheapest network costs 4 and has no radio link. What happens to it if every radio link becomes 2 cheaper? And 3 cheaper?",
        "Add a fee to the price of each radio link, negative or positive. A higher fee never leads to more radio links. For a suitable fee a cheapest network with exactly k radio links exists.",
        "Two sorted lists, cables and radio links, can be merged for any fee without sorting again. A union structure builds the cheapest network. Ties decide how many radio links you get, so choose the tie rule on purpose.",
        "Check three failures first: not connected, too few radio links even with a very low fee, too many even with a very high fee. Then find the largest fee for which *radio first on ties* gives at least k radio links. The answer is the cost with fees minus fee · k.",
        "The comparison in the merge is `x < y or (x == y and radio_first)`. The result line uses k and not the number of radio links in the network that was built.",
    ],
    proof="""
    For an integer fee t let C(t) be the lowest cost of a connecting network when each radio link costs t more. Let hi(t) and lo(t) be the largest and smallest number of radio links in networks of cost C(t). The sorted building method finds hi(t) if radio links come first among equal prices, and lo(t) if they come last.

    **Lemma 1 (no gaps).** For fixed t every number between lo(t) and hi(t) occurs in a cheapest network. Let T and U be two cheapest networks. Take a link e in U but not in T, and add it to T. This closes a loop. Removing e from U splits U into two sides, and the loop has another link f that crosses between them; f is not in U. Then T + e − f and U − e + f are both networks. Their costs add up to 2·C(t), and neither is below C(t), so e and f have the same price including fees. T + e − f is again cheapest, contains one more link of U, and its number of radio links differs from that of T by at most 1. After finitely many steps T has become U, so all numbers in between occurred.

    **Lemma 2 (chain).** lo(t) = hi(t+1). Prices are integers. For a fee strictly between t and t+1 no radio link ties with a cable. The order of links is then the same as for fee t with cables first, and the same as for fee t+1 with radio links first. All three give networks with the same number of radio links.

    **Conclusion.** For a fee below −max w all radio links come before all cables, so hi is the largest possible number of radio links in any network. For a fee above max w, lo is the smallest possible number. If k is outside, the answer is −1. Otherwise the intervals [lo(t), hi(t)] cover everything in between by Lemma 2, and the largest t with hi(t) ≥ k satisfies lo(t) ≤ k. By Lemma 1 a network of cost C(t) with exactly k radio links exists. Its real price is C(t) − t·k. No network with k radio links is cheaper, because with fees it costs at least C(t).
    """,
    complexity="O(m log m + m α(n) log W) time with about 21 merges, W being the largest price. O(n + m) memory.",
    failure="Trusting the number of radio links that the building method reports. With equal prices this number depends on the tie rule, and the exact k may be hidden between lo and hi.",
    transfer_q="Every office number 1 link counts instead: exactly k links must touch office 1. What changes in the program, and why does the proof stay the same?",
)


def gen_e22(rng, i):
    b = rng.randint(1, 4) if i < 12 else 7
    n = rng.randint(1, 10) if i < 12 else 200
    q = rng.randint(3, 8) if i < 12 else 200
    row = " ".join(str(rng.randrange(1 << b)) for _ in range(n))
    return f"{b} {n} {q}\n{row}\n" + "".join(f"{rng.randrange(1 << b)} {rng.randint(0, b if i % 2 else 1)}\n" for _ in range(q))


E22 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    b, n, q = data[:3]
    size = 1 << b
    table = [[0] * size for _ in range(b + 1)]     # table[c][s]: volunteers who miss exactly c tools of s
    for own in data[3:3 + n]:
        table[0][own] += 1
    for j in range(b):
        bit = 1 << j
        for c in range(j + 1, -1, -1):
            row, less = table[c], table[c - 1] if c else None
            for s in range(size):
                if not s & bit:
                    without, owns = row[s], row[s | bit]
                    row[s] = without + owns
                    row[s | bit] = owns + (less[s] if c else 0)
    for c in range(1, b + 1):
        row, less = table[c], table[c - 1]
        for s in range(size):
            row[s] += less[s]
    base = 3 + n
    print("\n".join(str(table[data[base + 2 * i + 1]][data[base + 2 * i]]) for i in range(q)))

main()
"""

exercise(
    id="B12-E22", slot="reserve", title="A few tools can be borrowed", family="b12-borrowed-tools", skill="subset-convolution", level=2880, minutes=55,
    statement="""
    A repair network knows `b` kinds of tools. Each of its `n` volunteers owns some of them, at most one of each kind. A set of tools is written as a number whose bit `j` is 1 if tool `j` is in the set.

    There are `q` jobs. A job needs a set of tools. The workshop lends up to `d` missing tools to one volunteer, and the limit `d` is different for each job. A volunteer can take the job if at most `d` of the needed tools are missing in the volunteer's own set. Extra tools do no harm.

    For each job, count the volunteers who can take it.
    """,
    input="First line `b`, `n` and `q`. Second line the `n` tool sets. Then `q` lines `s d`: the needed set and the limit.",
    output="One line per job.",
    constraints="1 ≤ b ≤ 16, 1 ≤ n, q ≤ 2·10^5, 0 ≤ d ≤ b, all sets are between 0 and 2^b − 1",
    samples=["3 5 5\n7 5 1 0 2\n7 0\n7 1\n7 2\n3 1\n6 1\n"],
    tests=["1 1 2\n0\n1 0\n1 1\n", "2 3 3\n0 0 0\n3 1\n3 2\n0 0\n", "2 4 4\n0 1 2 3\n3 0\n3 1\n1 0\n2 1\n", "4 3 3\n15 15 8\n7 2\n7 3\n8 0\n"],
    gen=gen_e22, n=13,
    solution=E22,
    oracle=r"""
    b, n, q = map(int, input().split())
    own = list(map(int, input().split()))
    for _ in range(q):
        s, d = map(int, input().split())
        print(sum(bin(s & ~x).count("1") <= d for x in own))
    """,
    wrong=[("counts every difference, also extra tools", r"""
    b, n, q = map(int, input().split())
    own = list(map(int, input().split()))
    for _ in range(q):
        s, d = map(int, input().split())
        print(sum(bin(s ^ x).count("1") <= d for x in own))
    """), ("adds up the exact counts for all sets with d tools fewer, so some volunteers count twice", r"""
    from itertools import combinations
    b, n, q = map(int, input().split())
    own = list(map(int, input().split()))
    for _ in range(q):
        s, d = map(int, input().split())
        tools = [1 << j for j in range(b) if s >> j & 1]
        total = 0
        for lent in combinations(tools, min(d, len(tools))):
            rest = s - sum(lent)
            total += sum(x & rest == rest for x in own)
        print(total)
    """), ("handles the numbers of missing tools upwards and reads values that are already new",
           swap(E22, "for c in range(j + 1, -1, -1):", "for c in range(j + 2):"))],
    hints=[
        "For a limit of 0 you count volunteers who own the whole needed set. How would you find this number for all 2^b sets at once?",
        "Take the volunteers 7, 5, 1, 0, 2 and the needed set 7. They miss 0, 1, 2, 3 and 2 tools. A table with one row per number of missing tools answers every limit for this set.",
        "Handle the tools one after another. For a single tool there are only four situations: needed or not, owned or not. Only *needed and not owned* costs one loan.",
        "Use a table[c][s] with b + 1 rows and 2^b columns. After tool j, the entry knows exactly how many volunteers match s on the later tools and miss c of the tools 0 … j of s.",
        "Start with table[0][own] += 1. For tool j and every s without it, call the old entries *without* = table[c][s] and *owns* = table[c][s + j]. New table[c][s] = without + owns. New table[c][s + j] = owns + the old table[c−1][s]. At the end add up the rows so that c means *at most c*.",
        "Go through c from large to small. Then table[c−1][s] still holds its old value when row c needs it.",
    ],
    proof="""
    **Claim.** After the tools 0 … j have been handled, table[c][s] is the number of volunteers x such that x and s agree on every tool above j, and exactly c tools among 0 … j are in s but not in x.

    **Start.** Before any tool is handled, x and s must agree everywhere and c = 0. This is the initial table.

    **Step.** Let s not contain tool j. Volunteers counted for s after the step agree with s above j and may own tool j or not. Neither costs a loan, because j is not needed. Those who do not own it are counted in the old entry (c, s), those who own it in the old entry (c, s + j). For the set s + j, a volunteer who owns j needs c loans among the earlier tools: old entry (c, s + j). A volunteer who does not own j needs one loan for j and c − 1 among the earlier ones: old entry (c − 1, s). These cases are complete and do not overlap. The loop over c goes downwards, so row c − 1 is still old when it is read, and inside row c both entries of a pair are read before they are written.

    **End.** After all tools the first condition is empty. The running sum over c turns *exactly c* into *at most c*, which is the question of a job.
    """,
    complexity="O(2^b · b²) for the table, about 10^7 steps for b = 16, plus O(n + q). O(2^b · b) memory, about 1.1 million counters.",
    failure="Lending a fixed group of d tools and adding the counts of owners of the rest. A volunteer who misses fewer than d tools is then found several times.",
    transfer_q="Each tool now has its own rent, a small whole number, and a job has a budget. What does the index c mean now, and how large does it get?",
)

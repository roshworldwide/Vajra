from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e09(rng, i):
    c = rng.randint(1, 3) if i < 12 else 30
    rows = []
    for _ in range(c):
        m = rng.randint(1, 4) if i < 12 else 8
        jobs = [(rng.randint(1, 6), rng.randint(0, [4, 9, 20][i % 3])) for _ in range(m)]
        if i % 2 and m > 1:
            jobs[0] = (rng.randint(3, 6), 0)
            jobs[1] = (1, rng.randint(9, 20))
        rows.append(f"{m} " + " ".join(f"{p} {w}" for p, w in jobs) + "\n")
    return f"{c}\n" + "".join(rows)


E09_BAD = r"""
import heapq
import sys
from fractions import Fraction

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    chains, at = [], 1
    for _ in range(data[0]):
        m = data[at]
        chains.append(list(zip(data[at + 1:at + 1 + 2 * m:2], data[at + 2:at + 2 + 2 * m:2])))
        at += 1 + 2 * m
    heap = [(-Fraction(ch[0][1], ch[0][0]), c, 0) for c, ch in enumerate(chains)]
    heapq.heapify(heap)
    clock = cost = 0
    while heap:
        _, c, j = heapq.heappop(heap)
        p, w = chains[c][j]
        clock += p
        cost += w * clock
        if j + 1 < len(chains[c]):
            p, w = chains[c][j + 1]
            heapq.heappush(heap, (-Fraction(w, p), c, j + 1))
    print(cost)

main()
"""

exercise(
    id="B13-E09", slot="debug", title="The repair shop's proof", family="b13-chained-repairs", skill="proof-repair", level=3040, minutes=75,
    statement="""
    A repair shop has one mechanic and several customers. Each customer brings a list of jobs that must be done in the given order. Between two jobs of one customer, jobs of other customers may be done. A job takes `p` hours. It has a price `w` for waiting: if it is finished at hour `T`, the shop loses `w·T`. Find the smallest total loss.

    The program below always continues with the job that has the largest `w/p` among the first open jobs of all customers. Its author gives a proof: "Suppose two neighbouring jobs in the plan are in the wrong order of w/p. Exchange them. The loss falls. So the plan with falling w/p is best." For customers with a single job this is right. For longer lists the program can lose money. Find a small input that shows it, find the place where the proof does not apply, and repair both.
    """,
    input="First line the number of customers `c`. Then one line per customer: the number of jobs `m`, followed by `m` pairs `p w` in the required order.",
    output="The smallest total loss.",
    constraints="1 ≤ c, at most 2·10^5 jobs in total, m ≥ 1, 1 ≤ p ≤ 10^4, 0 ≤ w ≤ 10^4",
    samples=["2\n2 1 2 2 1\n1 3 4\n"],
    tests=["1\n1 5 0\n", "1\n3 2 1 1 5 3 0\n", "2\n2 3 0 1 20\n1 2 2\n", "3\n1 2 3\n1 1 9\n1 4 4\n", "2\n3 4 1 1 1 1 30\n2 2 3 5 5\n", "2\n2 1 1 1 1\n2 1 1 1 1\n"],
    gen=gen_e09, n=13,
    starter=E09_BAD,
    solution=r"""
    import sys
    from functools import cmp_to_key

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        blocks, at = [], 1
        for _ in range(data[0]):
            m = data[at]
            stack = []                      # blocks of this customer: (hours, weight, first job, end)
            for j in range(at + 1, at + 1 + 2 * m, 2):
                p, w, start = data[j], data[j + 1], j
                while stack and stack[-1][1] * p <= w * stack[-1][0]:
                    q, v, start, _ = stack.pop()
                    p += q
                    w += v
                stack.append((p, w, start, j + 2))
            blocks += stack
            at += 1 + 2 * m
        blocks.sort(key=cmp_to_key(lambda x, y: y[1] * x[0] - x[1] * y[0]))
        clock = cost = 0
        for _, _, start, end in blocks:
            for j in range(start, end, 2):
                clock += data[j]
                cost += data[j + 1] * clock
        print(cost)

    main()
    """,
    oracle=r"""
    c = int(input())
    chains = []
    for _ in range(c):
        d = list(map(int, input().split()))
        chains.append(list(zip(d[1::2], d[2::2])))
    if c <= 3:
        from functools import lru_cache

        @lru_cache(maxsize=None)
        def best(done):
            clock = sum(p for ch, k in zip(chains, done) for p, _ in ch[:k])
            options = []
            for i, ch in enumerate(chains):
                if done[i] < len(ch):
                    p, w = ch[done[i]]
                    options.append(w * (clock + p) + best(done[:i] + (done[i] + 1,) + done[i + 1:]))
            return min(options, default=0)
        print(best((0,) * c))
    else:
        # always run the best beginning of any remaining list, chosen by trying all beginnings
        clock = cost = 0
        while any(chains):
            top = None
            for i, ch in enumerate(chains):
                hours = weight = 0
                for k, (p, w) in enumerate(ch, 1):
                    hours += p
                    weight += w
                    if top is None or weight * top[1] > top[0] * hours:
                        top = (weight, hours, i, k)
            _, _, i, k = top
            for p, w in chains[i][:k]:
                clock += p
                cost += w * clock
            chains[i] = chains[i][k:]
        print(cost)
    """,
    wrong=[("the unrepaired program", E09_BAD),
           ("treats each customer's whole list as one block", r"""
    from fractions import Fraction
    c = int(input())
    chains = []
    for _ in range(c):
        d = list(map(int, input().split()))
        chains.append(list(zip(d[1::2], d[2::2])))
    chains.sort(key=lambda ch: -Fraction(sum(w for _, w in ch), sum(p for p, _ in ch)))
    clock = cost = 0
    for ch in chains:
        for p, w in ch:
            clock += p
            cost += w * clock
    print(cost)
    """), ("sorts all jobs and ignores the order within a list", r"""
    from fractions import Fraction
    c = int(input())
    jobs = []
    for _ in range(c):
        d = list(map(int, input().split()))
        jobs += zip(d[1::2], d[2::2])
    jobs.sort(key=lambda j: -Fraction(j[1], j[0]))
    clock = cost = 0
    for p, w in jobs:
        clock += p
        cost += w * clock
    print(cost)
    """)],
    hints=[
        "Which jobs does the program never look at? What could such a job change about the decision?",
        "Customer 1 has the jobs (3 h, weight 0) and (1 h, weight 20). Customer 2 has one job (2 h, weight 2). The program starts with customer 2. Compute the loss of both possible starts.",
        "Exchanging two neighbours is not always allowed: two jobs of one customer must keep their order. So a plan can be stuck although w/p is not falling. Such a pair should be moved as one unit.",
        "If a job has a smaller or equal w/p than the next job of the same customer, there is a best plan in which nothing is done between them. Glue them into a block with the sum of hours and the sum of weights.",
        "For each customer use a stack. Push the next job as a block. While the block below has a smaller or equal ratio, glue the two together. At the end the ratios fall from bottom to top. Sort the blocks of all customers by falling ratio and compute the loss job by job.",
        "Compare without fractions: glue if `w_below * p_top <= w_top * p_below`.",
    ],
    proof="""
    Write ρ(X) = weight / hours for a group X of jobs done one directly after the other. **Exchange:** if X is directly followed by Y, doing Y first changes the loss by W(X)·P(Y) − W(Y)·P(X). So exchanging does not hurt when ρ(X) ≤ ρ(Y).

    **The hole.** The author exchanges neighbours of the same customer, which is forbidden. So a best allowed plan may contain neighbours with rising w/p, and the argument says nothing about it.

    **Blocks.** The stack cuts each list into blocks with strictly falling ρ. In each block B, every beginning X of B satisfies ρ(X) ≤ ρ(B), and so the remaining end Y satisfies ρ(Y) ≥ ρ(B). This holds for single jobs. It survives gluing A (below) and C (above) with ρ(A) ≤ ρ(C): the glued block B has a ratio between the two. A beginning inside A has ratio ≤ ρ(A) ≤ ρ(B). A beginning that contains A and a part of C leaves out an end of C. That end has ratio ≥ ρ(C) ≥ ρ(B), and taking away a part with at least the average ratio leaves a ratio ≤ ρ(B).

    **Lemma.** Some best plan does every block without interruption. Take a best plan with the fewest interruptions in total. Suppose block B is split into parts B₁, …, B_s with gaps between them. The ratios cannot fall strictly from part to part, because then ρ(B₁) > ρ(B), although B₁ is a beginning of B. So ρ(B_i) ≤ ρ(B_{i+1}) for some i. The gap Z between these two parts holds only jobs of other customers, since the jobs of a block follow one another in their list. If ρ(Z) ≥ ρ(B_i), exchange B_i and Z. Otherwise ρ(Z) < ρ(B_i) ≤ ρ(B_{i+1}), and we exchange Z and B_{i+1}. The loss does not rise, no customer's order is violated, and the two parts now touch. An uninterrupted run of any other block lies completely inside Z or completely outside, so it stays in one piece. The number of interruptions has fallen, a contradiction.

    **End.** Now whole blocks are arranged. Neighbouring blocks of different customers with rising ρ can be exchanged without loss. Blocks of one customer have strictly falling ρ, so sorting by falling ρ never violates an order. The sorted plan is best.
    """,
    complexity="O(N log N) for N jobs. The stacks cost O(N) in total, since each gluing removes a block. The loss can reach 4·10^18 and still fits a signed 64-bit integer.",
    failure="Looking one more job ahead. A list can hide its valuable job behind any number of cheap ones, so every fixed look-ahead fails.",
    transfer_q="A job may now wait for several earlier jobs, not only for one. Which step of the proof uses that each customer's jobs form a row?",
)


def gen_e10(rng, i):
    import heapq
    n = rng.randint(2, 7) if i < 13 else 60
    m = rng.randint(n - 1, 3 * n)
    top = [1, 2, 5][i % 3]
    arcs = []
    for _ in range(m):
        a, b = rng.randint(1, n), rng.randint(1, n)
        arcs.append((a, b, rng.randint(0, top) if rng.random() < 0.6 else 0))
    if i % 2 and n >= 3:
        a, b = rng.sample(range(2, n + 1), 2)
        arcs += [(a, b, 0), (b, a, 0)]
    out = [[] for _ in range(n + 1)]
    for a, b, w in arcs:
        out[a].append((b, w))
    d = [-1] * (n + 1)
    heap = [(0, 1)]
    while heap:
        t, v = heapq.heappop(heap)
        if d[v] < 0:
            d[v] = t
            for w, c in out[v]:
                heapq.heappush(heap, (t + c, w))
    if i % 4 == 1:
        # lower a group that is closed under free roads
        v = rng.randint(2, n)
        group = {v}
        for _ in range(n):
            group |= {b for a, b, c in arcs if a in group and c == 0} | {a for a, b, c in arcs if b in group and c == 0}
        if 1 not in group:
            for u in group:
                if d[u] > 0:
                    d[u] -= 1
    elif i % 4 == 2:
        v = rng.randint(1, n)
        d[v] += rng.choice([-1, 1])
        d[v] = max(-1, d[v])
    elif i % 4 == 3 and i % 8 == 7:
        v = rng.randint(2, n)
        d[v] = -1 if d[v] >= 0 else 3
    rng.shuffle(arcs)
    return f"{n} {len(arcs)}\n{' '.join(map(str, d[1:]))}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in arcs)


E10_BAD = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, m = data[0], data[1]
    d = [-1] + data[2:2 + n]
    if d[1] != 0:
        print("WRONG")
        return
    explained = [False] * (n + 1)
    explained[1] = True
    for j in range(2 + n, 2 + n + 3 * m, 3):
        a, b, w = data[j:j + 3]
        if d[a] < 0:
            continue
        if d[b] < 0 or d[b] > d[a] + w:
            print("WRONG")
            return
        if d[b] == d[a] + w:
            explained[b] = True
    print("OK" if all(explained[v] or d[v] < 0 for v in range(1, n + 1)) else "WRONG")

main()
"""

exercise(
    id="B13-E10", slot="debug", title="The checker that trusted a rumour", family="b13-distance-certificate", skill="problem-setting", level=3000, minutes=55,
    statement="""
    You are setting a task: given one-way roads with travel times, print for each town the shortest travel time from town 1. A travel time can be 0. Your judge must decide whether a contestant's list of times is right, and it should be faster than solving the task again.

    The checker below accepts a list if three things hold. Town 1 has time 0. No road shows that a time is too large. And each other town with a time has a road that explains it exactly. All correct lists pass. But a contestant found a **wrong** list that is accepted too. Find such a list and repair the checker. It must still run in linear time.
    """,
    input="First line `n` and `m`. Second line the claimed times `d_1 … d_n`, where `-1` means that the town cannot be reached. Then `m` lines `a b w`: a road from `a` to `b` with time `w`.",
    output="`OK` if the list is completely right, otherwise `WRONG`.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ m ≤ 2·10^5, 0 ≤ w ≤ 10^9, −1 ≤ d_i ≤ 10^15. Roads from a town to itself and repeated roads are possible.",
    samples=["4 4\n0 3 5 -1\n1 2 3\n2 3 2\n1 3 9\n4 1 1\n", "3 2\n0 4 6\n1 2 5\n2 3 1\n"],
    tests=["1 0\n0\n", "1 0\n-1\n", "3 3\n0 1 1\n1 2 5\n2 3 0\n3 2 0\n", "3 3\n0 5 5\n1 2 5\n2 3 0\n3 2 0\n", "2 1\n0 7\n2 2 0\n", "2 1\n0 -1\n1 2 3\n", "3 2\n0 4 4\n2 3 0\n3 2 0\n", "2 0\n0 -1\n", "2 1\n0 0\n1 2 0\n"],
    gen=gen_e10, n=14,
    starter=E10_BAD,
    solution=r"""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        d = [-1] + data[2:2 + n]
        if d[1] != 0:
            print("WRONG")
            return
        exact = [[] for _ in range(n + 1)]
        for j in range(2 + n, 2 + n + 3 * m, 3):
            a, b, w = data[j:j + 3]
            if d[a] < 0:
                continue
            if d[b] < 0 or d[b] > d[a] + w:
                print("WRONG")
                return
            if d[b] == d[a] + w:
                exact[a].append(b)
        seen = [False] * (n + 1)
        seen[1] = True
        queue = [1]
        for v in queue:
            for w in exact[v]:
                if not seen[w]:
                    seen[w] = True
                    queue.append(w)
        print("OK" if all(seen[v] or d[v] < 0 for v in range(1, n + 1)) else "WRONG")

    main()
    """,
    oracle=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    claim = data[2:2 + n]
    roads = [data[j:j + 3] for j in range(2 + n, 2 + n + 3 * m, 3)]
    INF = float("inf")
    best = [INF] * (n + 1)
    best[1] = 0
    for _ in range(n):
        for a, b, w in roads:
            best[b] = min(best[b], best[a] + w)
    print("OK" if claim == [-1 if x == INF else x for x in best[1:]] else "WRONG")
    """,
    wrong=[("the unrepaired checker", E10_BAD),
           ("only checks that no road shows a shorter way", swap(E10_BAD, "all(explained[v] or d[v] < 0 for v in range(1, n + 1))", "True")),
           ("only accepts explanations from towns with a strictly smaller time", swap(E10_BAD, "if d[b] == d[a] + w:", "if d[b] == d[a] + w and w > 0:"))],
    hints=[
        "The three conditions say that each time is *explained* by another time. Who explains the explanation?",
        "Let two towns be joined by roads of time 0 in both directions. Give both the same time. Which towns explain these times?",
        "An explanation is only worth something if it leads back to town 1. With positive times this is automatic, because each step back makes the time smaller. With time 0 it can run in a circle.",
        "Call a road exact if d_b = d_a + w. Every town with a time must be reachable from town 1 along exact roads. That is one search.",
        "Keep the first two conditions. Collect the exact roads. Start a search in town 1 along exact roads only. Accept if every town with a time was reached.",
        "Replace the array `explained` by lists `exact[a].append(b)` and run a queue from town 1.",
    ],
    proof="""
    Let D(v) be the true shortest time, or infinite if v cannot be reached.

    **No claimed time is too large.** The checks say: d_1 = 0, and for every road a → b with d_a ≥ 0 the value d_b exists and d_b ≤ d_a + w. Follow a shortest route from town 1 to v. By induction along the route every town on it has a claimed time that is at most its true time. So each reachable town has a time, and d_v ≤ D(v).

    **No claimed time is too small.** If the search reaches v along exact roads, the times along this route add up to d_v. So a real route of length d_v exists, and D(v) ≤ d_v. A town with a claimed time that is not reached leads to WRONG.

    Together, OK implies d_v = D(v) for all reachable towns, and −1 for all others: a town with d_v ≥ 0 has a real route.

    **Right lists are accepted.** For the true times both inequalities hold, and every shortest route consists of exact roads. So the search reaches each reachable town.

    **The fault.** The old checker asked for one exact road into each town. Take the roads 1 → 2 (5), 2 → 3 (0), 3 → 2 (0) and the list 0 1 1. No time is too large, and 2 and 3 explain each other. The list is wrong, since both true times are 5. If all travel times are positive, going back along exact roads makes the time strictly smaller, so it must end in town 1, and the old checker is right. The hole opens only for time 0.
    """,
    complexity="O(n + m) time and memory. No priority queue is needed, which is the advantage over solving the task again.",
    failure="Forbidding explanations by roads with time 0. This rejects correct lists in which the shortest route uses such a road.",
    transfer_q="Contestants must now also print the previous town on a shortest route for each town. How can this extra information make the checker simpler, and which test for circles is still necessary?",
)

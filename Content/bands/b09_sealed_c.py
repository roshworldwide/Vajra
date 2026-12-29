from authoring import exercise


def gen_e19(rng, i):
    n = rng.randint(1, 8)
    pairs = [(x, y) for x in range(1, n + 1) for y in range(1, x)]
    m = rng.randint(0, len(pairs)) if i % 3 else min(len(pairs), n - 1)
    chosen = [(v, 1) for v in range(2, n + 1)] if i % 3 == 0 else rng.sample(pairs, m)
    q = rng.randint(4, 14)
    out = [f"{n} {len(chosen)} {q}\n"] + [f"{a} {b}\n" for a, b in chosen]
    for t in range(q):
        out.append(f"? {rng.randint(1, n)}\n" if t == q - 1 or rng.random() < 0.45 else f"+ {rng.randint(1, n)} {rng.randint(1, 9)}\n")
    return "".join(out)


exercise(
    id="B09-E19", slot="transfer", title="The red number on the app", family="b09-unread-counters", skill="sqrt-decomposition", level=2300, minutes=55,
    statement="""
    A messenger has `n` users and `m` friendships. Friendship is mutual. Most users have few friends, but some have nearly everybody as a friend.

    Two kinds of events happen, `q` in total:

    - `+ v k`: user v posts k messages. They appear as unread for every friend of v, but not for v.
    - `? v`: user v opens the app. Print the number of unread messages of v. After that all of them count as read.

    Print the number for each `?`.
    """,
    input="First line `n m q`. Then `m` lines `a b`, one friendship each, no pair twice and nobody with themselves. Then `q` events, at least one `?`.", output="One number per `?`.",
    constraints="1 ≤ n, q ≤ 100,000, 0 ≤ m ≤ 100,000, 1 ≤ k ≤ 10^6",
    samples=["4 3 7\n1 2\n1 3\n3 4\n+ 1 5\n+ 4 2\n? 3\n? 3\n+ 1 1\n? 2\n? 4\n"],
    tests=["1 0 3\n+ 1 4\n? 1\n? 1\n", "2 1 6\n1 2\n+ 1 3\n+ 2 4\n? 1\n? 2\n+ 1 1000000\n? 2\n", "3 1 4\n2 3\n+ 2 1\n? 1\n? 3\n? 2\n",
           "5 4 9\n1 2\n1 3\n1 4\n1 5\n+ 1 1\n? 2\n+ 1 1\n? 3\n? 2\n+ 5 7\n+ 4 1\n? 1\n? 1\n",
           "400 399 600\n" + "".join(f"1 {v}\n" for v in range(2, 401)) + "".join("+ 1 {}\n".format(t % 9 + 1) if t % 3 == 0 else "? {}\n".format((t * 37) % 400 + 1) if t % 3 == 1 else "+ {} 2\n".format((t * 53) % 400 + 1) for t in range(600))],
    gen=gen_e19, n=14,
    solution="""
    import sys
    from math import isqrt

    def main():
        data = sys.stdin.buffer.read().split()
        n, m, q = int(data[0]), int(data[1]), int(data[2])
        friends = [[] for _ in range(n + 1)]
        at = 3
        for _ in range(m):
            a, b = int(data[at]), int(data[at + 1])
            at += 2
            friends[a].append(b)
            friends[b].append(a)
        limit = isqrt(2 * m) + 1
        popular = [len(f) > limit for f in friends]
        stars = [[u for u in f if popular[u]] for f in friends]
        seen = [[0] * len(s) for s in stars]          # posts of each popular friend at the last visit
        posts = [0] * (n + 1)                          # total posts, kept for popular users only
        waiting = [0] * (n + 1)                        # unread posts delivered by all other users
        out = []
        for _ in range(q):
            v = int(data[at + 1])
            if data[at] == b"+":
                k = int(data[at + 2])
                at += 3
                if popular[v]:
                    posts[v] += k
                else:
                    for u in friends[v]:
                        waiting[u] += k
            else:
                at += 2
                unread, old = waiting[v], seen[v]
                waiting[v] = 0
                for i, u in enumerate(stars[v]):
                    unread += posts[u] - old[i]
                    old[i] = posts[u]
                out.append(unread)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, m, q = map(int, input().split())
    friends = {frozenset(map(int, input().split())) for _ in range(m)}
    log, last = [], {}
    for t in range(q):
        op = input().split()
        v = int(op[1])
        if op[0] == "+":
            log.append((t, v, int(op[2])))
        else:
            print(sum(k for s, u, k in log if s > last.get(v, -1) and frozenset((u, v)) in friends))
            last[v] = t
    """,
    wrong=[("counts the own posts as unread too", """
    n, m, q = map(int, input().split())
    f = [{v} for v in range(n + 1)]
    for _ in range(m):
        a, b = map(int, input().split())
        f[a].add(b); f[b].add(a)
    w = [0] * (n + 1)
    for _ in range(q):
        op = input().split()
        v = int(op[1])
        if op[0] == "+":
            for u in f[v]:
                w[u] += int(op[2])
        else:
            print(w[v])
            w[v] = 0
    """), ("keeps one read mark per posting user for all friends together", """
    n, m, q = map(int, input().split())
    f = [[] for _ in range(n + 1)]
    for _ in range(m):
        a, b = map(int, input().split())
        f[a].append(b); f[b].append(a)
    posts, seen = [0] * (n + 1), [0] * (n + 1)
    for _ in range(q):
        op = input().split()
        v = int(op[1])
        if op[0] == "+":
            posts[v] += int(op[2])
        else:
            print(sum(posts[u] - seen[u] for u in f[v]))
            for u in f[v]:
                seen[u] = posts[u]
    """), ("never marks messages as read", """
    n, m, q = map(int, input().split())
    f = [[] for _ in range(n + 1)]
    for _ in range(m):
        a, b = map(int, input().split())
        f[a].append(b); f[b].append(a)
    w = [0] * (n + 1)
    for _ in range(q):
        op = input().split()
        v = int(op[1])
        if op[0] == "+":
            for u in f[v]:
                w[u] += int(op[2])
        else:
            print(w[v])
    """)],
    hints=[
        "There are two simple programs: one works when a message is posted, the other when somebody opens the app. For which network is each one slow?",
        "User 1 is a friend of 100,000 others and posts 100,000 times. Delivering costs 10¹⁰ steps. If instead user 1 opens the app each time and collects from all friends, that is just as slow.",
        "The sum of all friend counts is 2m = 200,000. How many users can have more than 450 friends?",
        "Treat the two groups differently. Users with few friends deliver at once to a counter of each friend. Users with many friends only increase their own total.",
        "When v opens the app: take the delivered counter and set it to 0. Then add, for each *popular* friend u of v, the posts of u since the last visit of v. That needs a remembered value for each pair (v, popular friend).",
        "With the limit √(2m), delivering costs at most √(2m) steps, and nobody has more than √(2m) popular friends. Loop: `unread += posts[u] - old[i]; old[i] = posts[u]`.",
    ],
    proof="""
    Let v open the app, and consider a friend u. If u is not popular, each post of u was added to the counter of v at once. The counter was set to 0 at the last visit, so it holds exactly the later posts of all such friends. If u is popular, posts[u] is the total of all posts of u, and the remembered value is this total at the last visit of v, or 0 if there was none. The difference is exactly the later posts. Each friend belongs to one of the two groups, so the sum is the number of unread messages. After the visit both parts are reset for v only, and other users keep their own values. For the cost let D = √(2m). A user who delivers has at most about D friends. All friend counts add up to 2m, so there are fewer than 2m/D = D popular users, and a visit looks at no more than D of them.
    """,
    complexity="O(√m) per event and O(n + m) memory. For m = 100,000 the limit is 448, so 100,000 events need at most 4.5·10⁷ simple steps.",
    failure="Testing only with networks in which everybody has about the same number of friends. Both simple programs are fast there, and the star is the case that breaks them.",
    transfer_q="Friendships can now also be ended and made during the day. Which stored values must be corrected at that moment, and what should happen when a user becomes popular?",
)


def gen_e20(rng, i):
    n, m = rng.randint(1, 7), rng.randint(1, 5)
    top = [6, 12, 30][i % 3]
    out = [f"{n} {m}\n", " ".join(str(rng.randint(1, top)) for _ in range(m)) + "\n"]
    for _ in range(n):
        k = rng.randint(0, min(m, 3))
        tools = rng.sample(range(1, m + 1), k)
        out.append(f"{rng.randint(0, top)} {k} {' '.join(f'{t} {rng.randint(1, max(2, top // 2))}' for t in tools)}".rstrip() + "\n")
    return "".join(out)


exercise(
    id="B09-E20", slot="transfer", title="Buy it, borrow it, or say no", family="b09-buy-or-rent", skill="flow-modeling", level=2340, minutes=60,
    statement="""
    A small workshop is offered `n` jobs. Job i pays `p(i)` euros. The workshop may accept any of them and decline the others.

    There are `m` kinds of tools. A tool can be *bought* once for `c(j)` euros, and then it can be used for all jobs. Or it can be *rented* for a single job. The rent depends on the job and the tool.

    An accepted job needs all tools on its list, each one bought or rented. Jobs are done one after another, so one bought tool is enough.

    What is the largest profit, that is, payments minus costs?
    """,
    input="First line `n m`. Second line the prices c(1) … c(m). Then one line per job: `p k`, followed by k pairs `tool rent`.", output="The largest possible profit.",
    constraints="1 ≤ n, m ≤ 300, 0 ≤ p ≤ 10^6, 1 ≤ c, rent ≤ 10^6, at most 3000 pairs in total, no tool twice in one job",
    samples=["3 2\n10 7\n8 1 1 6\n9 2 1 5 2 4\n3 1 2 5\n", "1 1\n5\n4 1 1 4\n"],
    tests=["1 1\n5\n9 0\n", "1 1\n3\n10 1 1 8\n", "2 1\n10\n6 1 1 100\n6 1 1 100\n", "2 1\n10\n5 1 1 100\n5 1 1 100\n", "3 3\n4 4 4\n5 2 1 9 2 9\n5 2 2 9 3 9\n5 2 1 9 3 9\n",
           "3 1\n9\n4 1 1 4\n5 1 1 3\n6 1 1 4\n", "2 2\n1000000 1000000\n1000000 2 1 400000 2 500000\n1000000 2 1 600000 2 700000\n",
           "30 12\n" + " ".join(str((j * 37) % 50 + 40) for j in range(12)) + "\n" + "".join(f"{(i * i * 7) % 60 + 10} 3 {i % 12 + 1} {(i * 11) % 25 + 5} {(i + 4) % 12 + 1} {(i * 17) % 25 + 5} {(i + 9) % 12 + 1} {(i * 5) % 25 + 5}\n" for i in range(30))],
    gen=gen_e20, n=14,
    solution="""
    import sys
    from collections import deque

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        source, sink = 0, n + m + 1
        to, room, adj = [], [], [[] for _ in range(n + m + 2)]

        def pipe(a, b, capacity):
            adj[a].append(len(to)); to.append(b); room.append(capacity)
            adj[b].append(len(to)); to.append(a); room.append(0)

        for j in range(m):
            pipe(n + 1 + j, sink, data[2 + j])
        at, offered = 2 + m, 0
        for i in range(1, n + 1):
            pay, k = data[at], data[at + 1]
            at += 2
            offered += pay
            pipe(source, i, pay)
            for _ in range(k):
                pipe(i, n + data[at], data[at + 1])
                at += 2

        lost = 0
        while True:
            level = [-1] * (n + m + 2)
            level[source] = 0
            queue = deque([source])
            while queue:
                v = queue.popleft()
                for e in adj[v]:
                    if room[e] and level[to[e]] < 0:
                        level[to[e]] = level[v] + 1
                        queue.append(to[e])
            if level[sink] < 0:
                break
            pointer = [0] * (n + m + 2)
            path, v = [], source
            while True:                               # find ways in the level graph without recursion
                if v == sink:
                    amount = min(room[e] for e in path)
                    lost += amount
                    for e in path:
                        room[e] -= amount
                        room[e ^ 1] += amount
                    path, v = [], source
                while pointer[v] < len(adj[v]):
                    e = adj[v][pointer[v]]
                    if room[e] and level[to[e]] == level[v] + 1:
                        break
                    pointer[v] += 1
                if pointer[v] < len(adj[v]):
                    path.append(adj[v][pointer[v]])
                    v = to[path[-1]]
                elif v == source:
                    break
                else:                                 # dead end: step back and skip this pipe
                    v = to[path.pop() ^ 1]
                    pointer[v] += 1
        print(offered - lost)

    main()
    """,
    oracle="""
    n, m = map(int, input().split())
    price = list(map(int, input().split()))
    jobs = []
    for _ in range(n):
        p, k, *rest = map(int, input().split())
        jobs.append((p, {rest[2 * i] - 1: rest[2 * i + 1] for i in range(k)}))
    best = 0
    if n <= m:
        for chosen in range(1 << n):
            mine = [jobs[i] for i in range(n) if chosen >> i & 1]
            best = max(best, sum(p for p, _ in mine) - sum(min(price[j], sum(r.get(j, 0) for _, r in mine)) for j in range(m)))
    else:
        # choose the bought tools; then every job decides for itself
        for bought in range(1 << m):
            value = -sum(price[j] for j in range(m) if bought >> j & 1)
            for p, r in jobs:
                value += max(0, p - sum(c for j, c in r.items() if not bought >> j & 1))
            best = max(best, value)
    print(best)
    """,
    wrong=[("decides about buying as if all jobs were accepted", """
    n, m = map(int, input().split())
    c = list(map(int, input().split()))
    J = []
    for _ in range(n):
        p, k, *r = map(int, input().split())
        J.append((p, {r[2 * i] - 1: r[2 * i + 1] for i in range(k)}))
    buy = [sum(r.get(j, 0) for _, r in J) > c[j] for j in range(m)]
    print(max(0, sum(max(0, p - sum(v for j, v in r.items() if not buy[j])) for p, r in J) - sum(c[j] for j in range(m) if buy[j])))
    """), ("never rents", """
    n, m = map(int, input().split())
    c = list(map(int, input().split()))
    J = []
    for _ in range(n):
        p, k, *r = map(int, input().split())
        J.append((p, set(r[::2])))
    best = 0
    if m <= 12:
        for b in range(1 << m):
            best = max(best, sum(p for p, r in J if all(b >> j - 1 & 1 for j in r)) - sum(c[j] for j in range(m) if b >> j & 1))
    print(best)
    """), ("accepts jobs one by one while each brings a profit", """
    n, m = map(int, input().split())
    c = list(map(int, input().split()))
    J = []
    for _ in range(n):
        p, k, *r = map(int, input().split())
        J.append((p, {r[2 * i] - 1: r[2 * i + 1] for i in range(k)}))
    total, bought = 0, set()
    for p, r in sorted(J, key=lambda x: -x[0]):
        cost = sum(min(v, c[j]) for j, v in r.items() if j not in bought)
        if p > cost:
            total += p - cost
            bought |= {j for j, v in r.items() if c[j] <= v}
    print(total)
    """)],
    hints=[
        "Suppose you already know which tools are bought. How does each job then decide? And if you know the accepted jobs, how does each tool decide?",
        "First sample: accept jobs 1 and 2 and buy tool 1 for 10. Then tool 2 is rented for 4. Profit 8 + 9 − 10 − 4 = 3. Accepting all three jobs and buying both tools gives 20 − 17 = 3 as well. No decision gives more, but you had to look at jobs and tools together to see that.",
        "Start from the sum of all payments and look at the *losses*: a declined job loses p, a bought tool c, and a rent is due if a job is accepted and the tool is not bought. The total loss should be small.",
        "Each job and each tool has two states. Losses occur for a state, or for one particular combination of two states. That is precisely the cost of splitting a network into two sides.",
        "Pipes: source → job with p, job → tool with the rent, tool → sink with c. A job on the source side is accepted. A tool on the source side is bought. Which pipes are cut in each case?",
        "The answer is (sum of all p) − (maximum flow), because the maximum flow equals the cheapest cut. In contrast to the version without renting, the middle pipes have finite capacity.",
    ],
    proof="""
    Take any decision and put accepted jobs and bought tools on the source side, all others on the sink side. The pipe source → job is cut exactly if the job is declined, and costs p. The pipe tool → sink is cut exactly if the tool is bought, and costs c. The pipe job → tool is cut exactly if the job is accepted and the tool is not bought, and costs the rent, which is then due. So the cut costs exactly the total loss compared with receiving all payments for free. Conversely every split of the network gives a decision with this loss. Profit = Σp − loss, so the largest profit belongs to the cheapest cut. By the theorem of maximum flow and minimum cut its cost equals the largest flow, which the program computes. Every tool is either bought or rented for each accepted job, so all allowed decisions are covered. Buying and also renting is never cheaper.
    """,
    complexity="602 nodes and at most 3600 pipes. All ways in a new network have three steps, and later rounds allow longer ones. Dinic's method needs few rounds here. Values stay below 3·10⁸.",
    failure="Deciding about each tool alone. Whether buying pays depends on which jobs are accepted, and that depends on the tools.",
    transfer_q="Two particular jobs now bring a bonus of b euros if *both* are accepted. How can you add this to the network? What if the bonus were paid only if exactly one is accepted?",
)


def gen_e21(rng, i):
    n, q = rng.randint(1, 8), rng.randint(3, 7)
    near = [1, n, 2][i % 3]
    names = rng.sample(range(1, n + 1), n)
    return f"{n} {q}\n" + "".join(f"{names[v]} {names[rng.randint(max(0, v - near), v - 1)]}\n" for v in range(1, n)) + "".join(f"{rng.randint(1, n)} {rng.randint(1, n)}\n" for _ in range(q))


exercise(
    id="B09-E21", slot="transfer", title="The forgetful postman", family="b09-tree-walk-hitting-time", skill="expected-value", level=2360, minutes=60,
    statement="""
    A village has `n` houses and `n − 1` paths, and there is exactly one way between any two houses that uses no path twice.

    A forgetful postman wants to go from house `a` to house `b`. At every house that is not b they choose one of the paths leaving this house, each with the same chance, and walk along it. They remember nothing, so they may walk straight back. As soon as they reach b they stop.

    How many paths do they walk on average? Answer `q` such questions. The answer is always a whole number.
    """,
    input="First line `n q`. Then `n − 1` lines with two houses each. Then `q` lines `a b`.", output="One whole number per question.",
    constraints="1 ≤ n, q ≤ 100,000",
    samples=["4 4\n1 2\n2 3\n2 4\n1 2\n2 1\n1 4\n3 3\n"],
    tests=["1 1\n1 1\n", "2 2\n1 2\n1 2\n2 1\n", "5 4\n1 2\n2 3\n3 4\n4 5\n1 5\n5 1\n3 1\n2 4\n", "6 4\n1 2\n1 3\n1 4\n1 5\n1 6\n1 2\n2 1\n2 3\n6 5\n", "8 5\n4 2\n4 6\n2 1\n2 3\n6 5\n6 7\n7 8\n1 8\n8 1\n3 5\n4 8\n8 4\n"],
    gen=gen_e21, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        for i in range(2, 2 * n, 2):
            adj[data[i]].append(data[i + 1])
            adj[data[i + 1]].append(data[i])
        parent, depth, order = [0] * (n + 1), [0] * (n + 1), [1]
        for v in order:
            for u in adj[v]:
                if u != parent[v]:
                    parent[u], depth[u] = v, depth[v] + 1
                    order.append(u)
        size, big = [1] * (n + 1), [0] * (n + 1)
        for v in reversed(order[1:]):
            p = parent[v]
            size[p] += size[v]
            if size[v] > size[big[p]] or big[p] == 0:
                big[p] = v
        up, down, top = [0] * (n + 1), [0] * (n + 1), [0] * (n + 1)
        top[1] = 1
        for v in order[1:]:
            p = parent[v]
            up[v] = up[p] + 2 * size[v] - 1             # average number of steps from v to house 1
            down[v] = down[p] + 2 * (n - size[v]) - 1   # and from house 1 to v
            top[v] = top[p] if big[p] == v else v
        out = []
        for i in range(2 * n, 2 * n + 2 * q, 2):
            a, b = data[i], data[i + 1]
            x, y = a, b
            while top[x] != top[y]:
                if depth[top[x]] >= depth[top[y]]:
                    x = parent[top[x]]
                else:
                    y = parent[top[y]]
            meet = x if depth[x] <= depth[y] else y
            out.append(up[a] - up[meet] + down[b] - down[meet])
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    from fractions import Fraction
    n, q = map(int, input().split())
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1)
        near[b - 1].append(a - 1)
    for _ in range(q):
        a, b = (int(x) - 1 for x in input().split())
        # E[b] = 0 and E[v] = 1 + average of E over the neighbours: solve the equations exactly
        rows = []
        for v in range(n):
            row = [Fraction(0)] * (n + 1)
            row[v] = Fraction(1)
            if v != b:
                row[n] = Fraction(1)
                for u in near[v]:
                    row[u] -= Fraction(1, len(near[v]))
            rows.append(row)
        for c in range(n):
            p = next(r for r in range(c, n) if rows[r][c])
            rows[c], rows[p] = rows[p], rows[c]
            rows[c] = [x / rows[c][c] for x in rows[c]]
            for r in range(n):
                if r != c and rows[r][c]:
                    f = rows[r][c]
                    rows[r] = [x - f * y for x, y in zip(rows[r], rows[c])]
        print(rows[a][n])
    """,
    wrong=[("uses the square of the distance, which is right only from the end of a line", """
    n, q = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)
    for _ in range(q):
        a, b = map(int, input().split())
        d, o = {a: 0}, [a]
        for v in o:
            for u in near[v]:
                if u not in d:
                    d[u] = d[v] + 1
                    o.append(u)
        print(d[b] ** 2)
    """), ("treats both directions of a path as equally long", """
    n, q = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)
    for _ in range(q):
        a, b = map(int, input().split())
        d, o = {a: 0}, [a]
        for v in o:
            for u in near[v]:
                if u not in d:
                    d[u] = d[v] + 1
                    o.append(u)
        print(d[b] * (n - 1))
    """), ("swaps the way there and the way back", """
    n, q = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a].append(b); near[b].append(a)
    for _ in range(q):
        b, a = map(int, input().split())
        par, o = {b: 0}, [b]
        for v in o:
            for u in near[v]:
                if u not in par:
                    par[u] = v
                    o.append(u)
        s = {v: 1 for v in o}
        for v in reversed(o[1:]):
            s[par[v]] += s[v]
        t = 0
        while a != b:
            t += 2 * s[a] - 1
            a = par[a]
        print(t)
    """)],
    hints=[
        "To get from a to b the postman must pass every house on the direct way, in this order. So the total average is a sum. Of what?",
        "Two houses joined by a path, and the first has two more houses hanging on it that are dead ends. From the first house the average to the second is 5, although the distance is 1. Check it with one equation.",
        "Let T be the average number of steps until the postman first gets from v to its neighbour p. It depends only on the part of the village that hangs on v when the path v–p is removed.",
        "If v has the children c₁, c₂, … in this part, then T(v) = 1 + (1/deg v)·Σ (T(cᵢ) + T(v)). Solve for T(v) and guess the general form from small cases.",
        "T = 2·(number of houses on the side of v) − 1. Upwards that is 2·size(v) − 1, downwards 2·(n − size(v)) − 1. Now add up along the way for many questions.",
        "Running totals from house 1: up[v] and down[v]. With m the house where the ways from a and b to house 1 meet, the answer is up[a] − up[m] + down[b] − down[m].",
    ],
    proof="""
    In a village without circles every walk from a to b passes all houses of the direct way in order. After the first arrival at one of them the rest of the walk does not depend on the past. So the average is the sum of the averages for the single paths of the way. For one path from v to p let S be the set of houses on the side of v and s its size. Claim: T(v → p) = 2s − 1. For s = 1 the only path leads to p, so T = 1. Otherwise let v have the neighbours c₁ … c_d in S with parts of sizes sᵢ, so Σsᵢ = s − 1. With chance 1/(d + 1) each path is taken. A step to cᵢ costs on average T(cᵢ → v) more steps before the postman is back at v. So T·(d + 1) = (d + 1) + Σ(2sᵢ − 1) + d·T, and T = d + 1 + 2(s − 1) − d = 2s − 1. The running totals add these values for the upward part from a to the meeting house and for the downward part to b.
    """,
    complexity="O(n) preparation and O(log n) per question. The largest answer is (n − 1)², about 10¹⁰, from one end of a line to the other, so use 64 bits.",
    failure="Assuming that a longer direct way always takes longer on average. The size of the parts where the postman can get lost matters more than the distance.",
    transfer_q="The postman now remembers the last path and never walks straight back unless they are in a dead end. Which step of the proof has to be set up anew?",
)

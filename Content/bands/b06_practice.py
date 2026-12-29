from authoring import exercise


def gen_e01(rng, i):
    n = rng.randint(2, 7) if i < 9 else 60
    m = rng.randint(1, 2 * n) if i < 9 else 150
    fees = [rng.randint(0, 6) for _ in range(n)]
    roads = [(rng.randint(1, n), rng.randint(1, n), rng.randint(0, 9)) for _ in range(m)]
    return f"{n} {m}\n{' '.join(map(str, fees))}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in roads)


exercise(
    id="B06-E01", slot="guided", title="Every town wants a stamp", family="b06-path-with-node-fees", skill="dijkstra", level=1600, minutes=25,
    statement="""
    A courier drives from town 1 to town `n`. Each two-way road takes a known number of minutes. In every town the courier passes *through*, the waybill must be stamped, and town `v` needs `s_v` minutes for that. No stamp is needed in town 1 at the start or in town `n` on arrival.

    Find the least total time, or report that town `n` cannot be reached.
    """,
    input="First line `n` and `m`. Second line `s_1 … s_n`. Then `m` lines `a b c`: a road between `a` and `b` that takes `c` minutes. A road may join a town to itself, and two towns may share several roads.",
    output="The least number of minutes, or `-1`.",
    constraints="2 ≤ n ≤ 2·10^5, 1 ≤ m ≤ 2·10^5, 0 ≤ s_v, c ≤ 10^9",
    samples=["4 4\n9 5 1 7\n1 2 2\n2 4 2\n1 3 3\n3 4 4\n", "3 1\n1 1 1\n1 2 5\n"],
    tests=["2 1\n100 100\n1 2 7\n", "2 2\n5 5\n1 2 7\n1 2 3\n", "2 1\n0 0\n1 1 4\n",
           "4 4\n0 0 0 0\n1 2 4\n1 3 1\n3 2 1\n2 4 1\n", "4 3\n1000000000 1000000000 1000000000 1000000000\n1 2 1000000000\n2 3 1000000000\n3 4 1000000000\n"],
    gen=gen_e01, n=10,
    solution="""
    import sys, heapq

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        fee = [0] + data[2:2 + n]
        fee[1] = 0
        adj = [[] for _ in range(n + 1)]
        p = 2 + n
        for _ in range(m):
            a, b, c = data[p], data[p + 1], data[p + 2]
            p += 3
            adj[a].append((b, c))
            adj[b].append((a, c))
        inf = float("inf")
        dist = [inf] * (n + 1)
        dist[1] = 0
        heap = [(0, 1)]
        while heap:
            d, v = heapq.heappop(heap)
            if d > dist[v]:
                continue
            if v == n:
                break
            leave = d + fee[v]
            for w, c in adj[v]:
                if leave + c < dist[w]:
                    dist[w] = leave + c
                    heapq.heappush(heap, (leave + c, w))
        print(dist[n] if dist[n] < inf else -1)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[0], data[1]
    fee = [0] + data[2:2 + n]
    arcs = []
    for j in range(m):
        a, b, c = data[2 + n + 3 * j: 5 + n + 3 * j]
        for x, y in ((a, b), (b, a)):
            arcs.append((x, y, c + (0 if y == n else fee[y])))
    big = 10 ** 18
    cost = [big] * (n + 1)
    cost[1] = 0
    for _ in range(n):
        for x, y, c in arcs:
            if cost[x] < big and cost[x] + c < cost[y]:
                cost[y] = cost[x] + c
    print(cost[n] if cost[n] < big else -1)
    """,
    wrong=[("takes the route with the fewest roads", """
    import sys
    from collections import deque
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[0], data[1]
    fee = [0] + data[2:2 + n]
    fee[1] = fee[n] = 0
    adj = [[] for _ in range(n + 1)]
    for j in range(m):
        a, b, c = data[2 + n + 3 * j: 5 + n + 3 * j]
        adj[a].append((b, c)); adj[b].append((a, c))
    dist = {1: 0}
    q = deque([1])
    while q:
        v = q.popleft()
        for w, c in adj[v]:
            if w not in dist:
                dist[w] = dist[v] + c + fee[w]
                q.append(w)
    print(dist.get(n, -1))
    """), ("also pays the stamp in the last town", """
    import sys, heapq
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[0], data[1]
    fee = [0] + data[2:2 + n]
    adj = [[] for _ in range(n + 1)]
    for j in range(m):
        a, b, c = data[2 + n + 3 * j: 5 + n + 3 * j]
        adj[a].append((b, c)); adj[b].append((a, c))
    dist = [10 ** 18] * (n + 1)
    dist[1] = 0
    heap = [(0, 1)]
    while heap:
        d, v = heapq.heappop(heap)
        if d > dist[v]:
            continue
        for w, c in adj[v]:
            if d + c + fee[w] < dist[w]:
                dist[w] = d + c + fee[w]
                heapq.heappush(heap, (dist[w], w))
    print(dist[n] if dist[n] < 10 ** 18 else -1)
    """)],
    hints=[
        "Write down exactly which towns charge a stamp on the route 1 → 2 → 4. Is the first one free? Is the last?",
        "In sample 1, the route through town 2 costs 2 + 5 + 2 = 9 and the route through town 3 costs 3 + 1 + 4 = 8. The shorter drive loses.",
        "Let the label of a town be the earliest *arrival* time. Leaving it costs its stamp, and that is always at least 0. So labels still never get cheaper after they are settled.",
        "Use a heap of (arrival time, town). Always continue from the earliest arrival, because no later arrival can improve it.",
        "Pop (d, v). Skip it if d is larger than the stored label. Compute the leaving time d + s_v, with s_1 treated as 0. For each road, try leaving time + c as a new label for the other end.",
        "The key line is `leave = d + fee[v]`, computed once per popped town, with `fee[1] = 0`. Stop when `n` is popped, before its fee is added.",
    ],
    proof="Move each stamp onto the roads that leave the town. Every step then costs s_v + c ≥ 0 for v ≠ 1 and c ≥ 0 from town 1, and the cost of a route is the sum of its steps. With nonnegative steps the smallest unsettled label is final: any other route to that town leaves the settled part through a label at least as large and then only adds. Town n is read on arrival, so its stamp is never paid. Returning to town 1 never helps, so setting its fee to 0 does not create a cheaper answer.",
    complexity="O((n + m) log m) time and O(n + m) memory. Totals stay below 4·10^14, which fits 64 bits.",
    failure="Charging the stamp on arrival and then forgetting to remove it for the last town, or using BFS because the roads look short.",
    transfer_q="Town v stamps for free if you arrive before minute 100 and takes s_v minutes afterwards. Is it still safe to settle towns by earliest arrival? When could arriving later help?",
    cpp="""
    #include <iostream>
    #include <queue>
    #include <vector>
    using namespace std;
    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        int n, m;
        cin >> n >> m;
        vector<long long> fee(n + 1);
        for (int v = 1; v <= n; ++v) cin >> fee[v];
        fee[1] = 0;
        vector<vector<pair<int, long long>>> adj(n + 1);
        for (int i = 0; i < m; ++i) {
            int a, b;
            long long c;
            cin >> a >> b >> c;
            adj[a].push_back({b, c});
            adj[b].push_back({a, c});
        }
        const long long INF = 4'000'000'000'000'000'000LL;
        vector<long long> dist(n + 1, INF);
        using Item = pair<long long, int>;
        priority_queue<Item, vector<Item>, greater<Item>> heap;
        dist[1] = 0;
        heap.push({0, 1});
        while (!heap.empty()) {
            auto [d, v] = heap.top();
            heap.pop();
            if (d > dist[v]) continue;
            if (v == n) break;
            long long leave = d + fee[v];
            for (auto [w, c] : adj[v]) {
                if (leave + c < dist[w]) {
                    dist[w] = leave + c;
                    heap.push({dist[w], w});
                }
            }
        }
        cout << (dist[n] == INF ? -1 : dist[n]) << '\\n';
    }
    """,
    rust="""
    use std::cmp::Reverse;
    use std::collections::BinaryHeap;
    use std::io::{self, Read};

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut it = text.split_ascii_whitespace().map(|x| x.parse::<u64>().expect("number"));
        let mut next = || it.next().expect("more input");
        let n = next() as usize;
        let m = next() as usize;
        let mut fee = vec![0_u64; n + 1];
        for v in 1..=n {
            fee[v] = next();
        }
        fee[1] = 0;
        let mut adj: Vec<Vec<(usize, u64)>> = vec![Vec::new(); n + 1];
        for _ in 0..m {
            let a = next() as usize;
            let b = next() as usize;
            let c = next();
            adj[a].push((b, c));
            adj[b].push((a, c));
        }
        let mut dist = vec![u64::MAX; n + 1];
        let mut heap = BinaryHeap::new();
        dist[1] = 0;
        heap.push(Reverse((0_u64, 1_usize)));
        while let Some(Reverse((d, v))) = heap.pop() {
            if d > dist[v] {
                continue;
            }
            if v == n {
                break;
            }
            let leave = d + fee[v];
            for &(w, c) in &adj[v] {
                if leave + c < dist[w] {
                    dist[w] = leave + c;
                    heap.push(Reverse((dist[w], w)));
                }
            }
        }
        if dist[n] == u64::MAX {
            println!("-1");
        } else {
            println!("{}", dist[n]);
        }
    }
    """,
)


def gen_e02(rng, i):
    n = rng.randint(1, 6)
    k = rng.randint(0, 3)
    m = rng.randint(max(0, n - 2), 9)
    a = "".join(f"{rng.randint(1, n)} {rng.randint(1, n)}\n" for _ in range(k))
    b = "".join(f"{rng.randint(1, n)} {rng.randint(1, n)} {rng.randint(0, 8)}\n" for _ in range(m))
    return f"{n} {k} {m}\n{a}{b}"


exercise(
    id="B06-E02", slot="guided", title="Heating pipes, some already laid", family="b06-mst-with-existing-links", skill="dsu-mst", level=1620, minutes=25,
    statement="""
    A nursery has `n` greenhouses. `k` heating pipes are already in the ground, and heat flows through them in both directions. The builder offers `m` further pipes, each with a price.

    Buy a set of pipes so that heat can get from every greenhouse to every other one. Find the least total price, or report that even buying everything is not enough.
    """,
    input="First line `n k m`. Then `k` lines `a b`: existing pipes. Then `m` lines `a b c`: a pipe between `a` and `b` for price `c`.",
    output="The least total price, or `-1`.",
    constraints="1 ≤ n ≤ 10^5, 0 ≤ k, m ≤ 2·10^5, 0 ≤ c ≤ 10^9. Existing pipes may repeat or form loops.",
    samples=["5 2 4\n1 2\n2 1\n2 3 4\n1 3 6\n3 4 5\n4 5 1\n", "3 1 1\n1 2\n1 2 5\n"],
    tests=["1 0 0\n", "2 1 0\n1 2\n", "2 0 1\n1 2 0\n", "2 0 0\n", "4 3 2\n1 2\n2 3\n3 1\n3 4 9\n1 4 7\n", "3 0 3\n1 2 1000000000\n2 3 1000000000\n1 3 1000000000\n"],
    gen=gen_e02, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k, m = data[:3]
        parent = list(range(n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        groups = n
        p = 3
        for _ in range(k):
            a, b = find(data[p]), find(data[p + 1])
            p += 2
            if a != b:
                parent[a] = b
                groups -= 1
        offers = sorted((data[q + 2], data[q], data[q + 1]) for q in range(p, p + 3 * m, 3))
        total = 0
        for c, a, b in offers:
            a, b = find(a), find(b)
            if a != b:
                parent[a] = b
                groups -= 1
                total += c
        print(total if groups == 1 else -1)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k, m = data[:3]
    old = [(data[3 + 2 * j], data[4 + 2 * j]) for j in range(k)]
    q = 3 + 2 * k
    offers = [tuple(data[q + 3 * j: q + 3 * j + 3]) for j in range(m)]
    best = -1
    for mask in range(1 << m):
        links = old + [offers[j][:2] for j in range(m) if mask >> j & 1]
        price = sum(offers[j][2] for j in range(m) if mask >> j & 1)
        if best != -1 and price >= best:
            continue
        reach, grew = {1}, True
        while grew:
            grew = False
            for a, b in links:
                if (a in reach) != (b in reach):
                    reach |= {a, b}
                    grew = True
        if len(reach) == n:
            best = price
    print(best)
    """,
    wrong=[("ignores the pipes that already exist", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k, m = data[:3]
    parent = list(range(n + 1))
    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    q = 3 + 2 * k
    total, used = 0, 0
    for c, a, b in sorted((data[j + 2], data[j], data[j + 1]) for j in range(q, q + 3 * m, 3)):
        a, b = find(a), find(b)
        if a != b:
            parent[a] = b
            total += c
            used += 1
    print(total if used == n - 1 else -1)
    """), ("counts every existing pipe as one useful link", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, k, m = data[:3]
    parent = list(range(n + 1))
    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for j in range(k):
        parent[find(data[3 + 2 * j])] = find(data[4 + 2 * j])
    q = 3 + 2 * k
    total, used = 0, k
    for c, a, b in sorted((data[j + 2], data[j], data[j + 1]) for j in range(q, q + 3 * m, 3)):
        a, b = find(a), find(b)
        if a != b:
            parent[a] = b
            total += c
            used += 1
    print(total if used == n - 1 else -1)
    """)],
    hints=[
        "What does an existing pipe cost you, and what does it change before you buy anything?",
        "In sample 1, greenhouses 1 and 2 are joined twice. After those two pipes there are 4 separate groups, not 3.",
        "Keep one fact true: two greenhouses share a group exactly when the pipes chosen so far connect them. Also keep the number of groups.",
        "A DSU answers \"same group?\" quickly. Merge the existing pipes first, for free. Then look at the offers by price.",
        "groups = n. For each existing pipe: if its ends differ, merge and lower groups. Sort the offers. For each: if its ends differ, merge, lower groups, add the price. Print the total if groups is 1.",
        "Use one merge step for both phases: `a, b = find(a), find(b)`, then `if a != b: parent[a] = b; groups -= 1`. Only the second phase adds a price.",
    ],
    proof="Existing pipes are free, so using all of them never hurts. Treat each group they form as one node. Among the offers, take the cheapest one that joins two different groups. If a best plan does not contain it, adding it closes a cycle that contains another bought pipe between the two sides, and that pipe is not cheaper. Swapping them keeps the plan connected and no more expensive. Repeating this gives an optimal plan. If the count of groups does not reach 1, no offer joins the remaining groups, so no plan exists.",
    complexity="O((k + m) · α(n) + m log m) time, where α is a function below 5 for any real input, and O(n + m) memory.",
    failure="Testing for n − 1 bought or listed pipes. Existing pipes can repeat, so only merges that really join two groups may be counted.",
    transfer_q="Now the city pays you the price of every *existing* pipe you dig up again. Heat must still reach everyone. Which pipes do you dig up, and how does the order of the links change?",
)


def gen_e03(rng, i):
    n = rng.randint(1, 8) if i < 10 else 150
    q = rng.randint(3, 14) if i < 10 else 200
    a = [rng.randint(-9, 9) for _ in range(n)]
    ops = []
    for _ in range(q):
        if rng.random() < 0.5:
            ops.append(f"S {rng.randint(1, n)} {rng.randint(-9, 9)}")
        else:
            l = rng.randint(1, n)
            ops.append(f"Q {l} {rng.randint(l, n)}")
    ops.append(f"Q 1 {n}")
    return f"{n} {len(ops)}\n{' '.join(map(str, a))}\n" + "\n".join(ops) + "\n"


exercise(
    id="B06-E03", slot="guided", title="The corrected logbook", family="b06-point-set-range-sum", skill="fenwick", level=1600, minutes=22,
    statement="""
    A weather hut stores one reading per day. Volunteers later correct single days, and between corrections researchers ask for the sum over a range of days.

    Process the log in order. `S i x` *replaces* the reading of day `i` by `x`. `Q l r` asks for the current sum of days `l` to `r`.
    """,
    input="First line `n` and `q`. Second line: the `n` readings. Then `q` lines, each `S i x` or `Q l r`. There is at least one `Q`.",
    output="One line per `Q`: the sum at that moment.",
    constraints="1 ≤ n, q ≤ 2·10^5, −10^9 ≤ readings and x ≤ 10^9, 1 ≤ i ≤ n, 1 ≤ l ≤ r ≤ n",
    samples=["5 5\n2 7 1 8 3\nQ 2 4\nS 3 5\nQ 2 4\nS 3 5\nQ 1 3\n"],
    tests=["1 3\n-5\nQ 1 1\nS 1 4\nQ 1 1\n", "4 4\n1 1 1 1\nS 1 3\nS 1 3\nQ 1 4\nQ 2 4\n", "3 2\n1000000000 1000000000 1000000000\nQ 1 3\nQ 3 3\n",
           "8 3\n1 2 3 4 5 6 7 8\nS 8 0\nQ 1 8\nQ 8 8\n"],
    gen=gen_e03, n=12,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        value = [0] + [int(x) for x in data[2:2 + n]]
        tree = value[:]
        for i in range(1, n + 1):
            up = i + (i & -i)
            if up <= n:
                tree[up] += tree[i]
        out = []
        p = 2 + n
        for _ in range(q):
            kind, a, b = data[p], int(data[p + 1]), int(data[p + 2])
            p += 3
            if kind == b"S":
                change = b - value[a]
                value[a] = b
                while a <= n:
                    tree[a] += change
                    a += a & -a
            else:
                total = 0
                while b > 0:
                    total += tree[b]
                    b -= b & -b
                a -= 1
                while a > 0:
                    total -= tree[a]
                    a -= a & -a
                out.append(total)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "S":
            a[x - 1] = y
        else:
            print(sum(a[x - 1:y]))
    """,
    wrong=[("answers from a prefix table built once", """
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    p = [0]
    for x in a:
        p.append(p[-1] + x)
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "S":
            a[x - 1] = y
        else:
            print(p[y] - p[x - 1])
    """), ("adds the new reading instead of replacing", """
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "S":
            a[x - 1] += y
        else:
            print(sum(a[x - 1:y]))
    """)],
    hints=[
        "Read the word *replaces* again. What do you need to know about day i before you can update a sum?",
        "In the sample, `S 3 5` appears twice. The second one must change nothing. What does your update do then?",
        "Keep two things in step: the plain array of current readings, and subtotals that always match that array.",
        "A Fenwick tree changes O(log n) subtotals per correction. A static prefix table would need O(n) work for each one.",
        "For `S i x`: change = x − value[i]; store x; add the change to every cell that covers i. For `Q l r`: prefix(r) − prefix(l − 1).",
        "The part people forget: `change = b - value[a]` and then `value[a] = b`, before the loop that walks upwards.",
    ],
    proof="Cell j of the tree equals the sum of the current readings in the block of j & −j days ending at j. This holds after building. A correction changes one reading by x − old, and the upward walk visits exactly the cells whose block contains that day, so adding the change to each of them keeps the claim true. A prefix is split into disjoint blocks by the downward walk, and a range is the difference of two prefixes.",
    complexity="O(n + q log n) time and O(n) memory. Sums reach 2·10^14, so use 64-bit integers in C++ and Rust.",
    failure="Passing the new value to `add`. The tree then holds the old reading plus the new one.",
    transfer_q="All corrections now come before all questions. Which simpler structure is enough, and what does it cost?",
    cpp="""
    #include <iostream>
    #include <vector>
    using namespace std;
    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        int n, q;
        cin >> n >> q;
        vector<long long> value(n + 1, 0), tree(n + 1, 0);
        auto add = [&](int i, long long change) {
            for (; i <= n; i += i & -i) tree[i] += change;
        };
        auto prefix = [&](int i) {
            long long total = 0;
            for (; i > 0; i -= i & -i) total += tree[i];
            return total;
        };
        for (int i = 1; i <= n; ++i) {
            cin >> value[i];
            add(i, value[i]);
        }
        while (q--) {
            char kind;
            long long a, b;
            cin >> kind >> a >> b;
            if (kind == 'S') {
                add(static_cast<int>(a), b - value[a]);
                value[a] = b;
            } else {
                cout << prefix(static_cast<int>(b)) - prefix(static_cast<int>(a) - 1) << '\\n';
            }
        }
    }
    """,
    rust="""
    use std::fmt::Write;
    use std::io::{self, Read};

    struct Fenwick {
        tree: Vec<i64>,
    }

    impl Fenwick {
        fn new(n: usize) -> Self {
            Fenwick { tree: vec![0; n + 1] }
        }
        fn add(&mut self, mut i: usize, change: i64) {
            while i < self.tree.len() {
                self.tree[i] += change;
                i += i & i.wrapping_neg();
            }
        }
        fn prefix(&self, mut i: usize) -> i64 {
            let mut total = 0;
            while i > 0 {
                total += self.tree[i];
                i -= i & i.wrapping_neg();
            }
            total
        }
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut it = text.split_ascii_whitespace();
        let n: usize = it.next().unwrap().parse().unwrap();
        let q: usize = it.next().unwrap().parse().unwrap();
        let mut value = vec![0_i64; n + 1];
        let mut sums = Fenwick::new(n);
        for i in 1..=n {
            value[i] = it.next().unwrap().parse().unwrap();
            sums.add(i, value[i]);
        }
        let mut out = String::new();
        for _ in 0..q {
            let kind = it.next().unwrap();
            let a: usize = it.next().unwrap().parse().unwrap();
            let b: i64 = it.next().unwrap().parse().unwrap();
            if kind == "S" {
                sums.add(a, b - value[a]);
                value[a] = b;
            } else {
                writeln!(out, "{}", sums.prefix(b as usize) - sums.prefix(a - 1)).unwrap();
            }
        }
        print!("{out}");
    }
    """,
)


def gen_e04(rng, i):
    n = rng.randint(1, 10)
    t = rng.randint(1, 25)
    return f"{n} {t}\n" + "".join(f"{rng.randint(1, 9)} {rng.randint(0, 12)}\n" for _ in range(n))


exercise(
    id="B06-E04", slot="guided", title="No dead air", family="b06-exact-fill-value", skill="knapsack", level=1640, minutes=25,
    statement="""
    A radio host must fill exactly `T` minutes. Silence is not allowed, and neither is running over. There are `n` recorded pieces. Piece `i` lasts `m_i` minutes and is expected to please `a_i` listeners. Each piece can be played at most once.

    Find the largest total number of pleased listeners for a programme of exactly `T` minutes, or report that no such programme exists.
    """,
    input="First line `n` and `T`. Then `n` lines `m_i a_i`.",
    output="The largest total, or `-1` if exactly `T` minutes cannot be filled.",
    constraints="1 ≤ n ≤ 100, 1 ≤ T ≤ 10^4, 1 ≤ m_i ≤ 10^4, 0 ≤ a_i ≤ 10^9",
    samples=["4 10\n6 30\n5 14\n5 13\n4 9\n", "2 7\n5 100\n4 100\n"],
    tests=["1 5\n5 0\n", "1 5\n4 9\n", "1 6\n3 8\n", "3 4\n2 1\n2 1\n5 1000000000\n", "3 6\n1 5\n2 5\n3 5\n", "2 9\n9 1\n9 2\n"],
    gen=gen_e04, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, t = data[0], data[1]
        best = [-1] * (t + 1)
        best[0] = 0
        for i in range(n):
            m, a = data[2 + 2 * i], data[3 + 2 * i]
            for c in range(t, m - 1, -1):
                before = best[c - m]
                if before >= 0 and before + a > best[c]:
                    best[c] = before + a
        print(best[t])

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, t = data[:2]
    items = [(data[2 + 2 * i], data[3 + 2 * i]) for i in range(n)]
    best = -1
    for mask in range(1 << n):
        length = joy = 0
        for i in range(n):
            if mask >> i & 1:
                length += items[i][0]
                joy += items[i][1]
        if length == t:
            best = max(best, joy)
    print(best)
    """,
    wrong=[("allows silence at the end", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, t = data[:2]
    best = [0] * (t + 1)
    for i in range(n):
        m, a = data[2 + 2 * i], data[3 + 2 * i]
        for c in range(t, m - 1, -1):
            best[c] = max(best[c], best[c - m] + a)
    print(best[t])
    """), ("plays a piece more than once", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, t = data[:2]
    best = [-1] * (t + 1)
    best[0] = 0
    for i in range(n):
        m, a = data[2 + 2 * i], data[3 + 2 * i]
        for c in range(m, t + 1):
            if best[c - m] >= 0:
                best[c] = max(best[c], best[c - m] + a)
    print(best[t])
    """)],
    hints=[
        "What should the program print when the pieces are 5 and 4 minutes long and T is 7? Which of your table entries would claim otherwise?",
        "With one piece of 5 minutes and T = 5 and 0 pleased listeners, the answer is 0, not −1. So \"zero joy\" and \"impossible\" must look different.",
        "Let `best[c]` be the largest joy of a set of pieces that lasts *exactly* c minutes, or a marker if no set does.",
        "One array over minutes 0 to T is enough. Only `best[0] = 0` is possible before any piece is considered.",
        "For each piece (m, a): for c from T down to m, if `best[c − m]` is possible, try `best[c − m] + a`. Print `best[T]`.",
        "Start with `best = [-1] * (t + 1)` and `best[0] = 0`. The guard `if before >= 0` stops impossible lengths from spreading.",
    ],
    proof="Claim: after the first i pieces, best[c] is the largest joy over subsets of those pieces with total length exactly c, or −1 if there is none. With no pieces only length 0 works. A subset for piece i either omits it, which is the old best[c], or contains it, and then the rest is a subset of the earlier pieces with length exactly c − m. The downward loop reads old entries, so each piece is used at most once. The guard keeps impossible lengths impossible.",
    complexity="O(n · T) time, 10^6 steps at the limits, and O(T) memory.",
    failure="Starting with zeros everywhere. That solves \"at most T minutes\" and hides the silence at the end.",
    transfer_q="The host may now leave up to 2 minutes of silence in total. Can you still use the same table? Which entries do you look at in the end?",
)


def gen_e05(rng, i):
    q = 9
    top = [6, 9, 12, 30, 60, 400, 2000, 8, 10, 14][i % 10]
    rows = []
    for _ in range(q):
        n = rng.randint(1, top)
        r = rng.randint(0, n)
        rows.append(f"{n} {r} {rng.randint(0, n if rng.random() < .3 else n - r)}")
    return f"{q}\n" + "\n".join(rows) + "\n"


exercise(
    id="B06-E05", slot="guided", title="Day crew and night crew", family="b06-two-disjoint-groups", skill="combinatorics-mod", level=1630, minutes=22,
    statement="""
    A lighthouse has `n` volunteers. The keeper needs `r` of them for the day crew and `s` *others* for the night crew. Nobody can be in both. The two crews are different jobs, but inside a crew all places are equal.

    For each of `q` seasons, count the possible pairs of crews modulo 1,000,000,007.
    """,
    input="First line `q`. Then `q` lines `n r s`.",
    output="One line per season: the count modulo 1,000,000,007.",
    constraints="1 ≤ q ≤ 10^5, 1 ≤ n ≤ 10^6, 0 ≤ r, s ≤ n",
    samples=["4\n4 1 2\n5 2 2\n3 2 2\n6 0 0\n"],
    tests=["1\n1 0 1\n", "1\n1 1 1\n", "2\n2 1 1\n2 2 0\n", "2\n1000000 3 2\n1000000 0 1\n", "3\n30 15 15\n30 10 10\n30 0 30\n"],
    gen=gen_e05, n=10,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        mod = 1_000_000_007
        q = data[0]
        top = max(data[1::3])
        fact = [1] * (top + 1)
        for i in range(1, top + 1):
            fact[i] = fact[i - 1] * i % mod
        inv = [1] * (top + 1)
        inv[top] = pow(fact[top], mod - 2, mod)
        for i in range(top, 0, -1):
            inv[i - 1] = inv[i] * i % mod
        out = []
        for j in range(q):
            n, r, s = data[1 + 3 * j: 4 + 3 * j]
            rest = n - r - s
            if rest < 0:
                out.append(0)
            else:
                out.append(fact[n] * inv[r] % mod * inv[s] % mod * inv[rest] % mod)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    from math import comb
    for _ in range(int(input())):
        n, r, s = map(int, input().split())
        ways = comb(n, r) * comb(n - r, s) if s <= n - r else 0
        print(ways % 1_000_000_007)
    """,
    wrong=[("lets one volunteer join both crews", """
    from math import comb
    for _ in range(int(input())):
        n, r, s = map(int, input().split())
        print(comb(n, r) * comb(n, s) % 1_000_000_007)
    """), ("treats the crews as interchangeable", """
    from math import comb
    for _ in range(int(input())):
        n, r, s = map(int, input().split())
        ways = comb(n, r) * comb(n - r, s) if r + s <= n else 0
        if r == s and r > 0:
            ways //= 2
        print(ways % 1_000_000_007)
    """), ("divides remainders", """
    import sys
    m = 1_000_000_007
    data = list(map(int, sys.stdin.read().split()))
    f = [1]
    for i in range(1, max(data[1::3]) + 1):
        f.append(f[-1] * i % m)
    for j in range(1, len(data), 3):
        n, r, s = data[j:j + 3]
        print(f[n] // (f[r] * f[s] * f[n - r - s]) % m if r + s <= n else 0)
    """)],
    hints=[
        "If Ana is in the day crew and Ben in the night crew, is that the same as the reverse? Decide this before you count.",
        "Take n = 4, r = 1, s = 2. Four choices for the day crew. Then 3 people are left, and 3 ways to pick two of them. That makes 12.",
        "Line up all n volunteers. The first r are the day crew, the next s the night crew. How many line-ups describe the same pair of crews?",
        "Factorials and inverse factorials up to the largest n answer each season with a few multiplications.",
        "rest = n − r − s. If rest < 0 the answer is 0. Otherwise it is n! times the inverses of r!, s! and rest!.",
        "`fact[n] * inv[r] % mod * inv[s] % mod * inv[rest] % mod`. Check `rest < 0` before you index anything.",
    ],
    proof="Each of the n! line-ups gives a pair of crews: the first r people and the next s people. The same pair comes from every reordering inside the day crew, inside the night crew and among the rest, which is r! · s! · rest! line-ups. So the count is n! / (r! s! rest!). The modulus is a prime above n, so each factorial has an inverse and multiplying by the inverses gives the remainder of the whole-number quotient. If r + s > n there are not enough people, so the count is 0.",
    complexity="O(N + q) time after one fast power, where N is the largest n, and O(N) memory.",
    failure="Choosing the night crew from all n volunteers. For n = 1, r = s = 1 that gives 1 instead of 0.",
    transfer_q="Each crew now also names one of its own members as leader. By what factor does the answer change, and what happens when a crew is empty?",
)


def gen_e06(rng, i):
    n = rng.randint(1, 9) if i < 10 else 120
    g = rng.randint(0, 3)
    top = 15 if i < 10 else 400
    rows = []
    for _ in range(n):
        s = rng.randint(0, top)
        rows.append(f"{s} {s + rng.randint(1, 7)}")
    return f"{n} {g}\n" + "\n".join(rows) + "\n"


exercise(
    id="B06-E06", slot="guided", title="One pitch, wet paint", family="b06-most-intervals-with-gap", skill="exchange-argument", level=1600, minutes=20,
    statement="""
    A sports ground has one pitch. `n` teams each want it from minute `s` to minute `e`. After every match the lines are repainted, and the next match cannot start until `g` minutes after the previous one ended.

    Accept as many requests as possible. Requests cannot be moved or shortened. Print how many you can accept.
    """,
    input="First line `n` and `g`. Then `n` lines `s e`.",
    output="The largest number of accepted requests.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ g ≤ 10^9, 0 ≤ s < e ≤ 10^9",
    samples=["4 1\n0 3\n3 5\n4 6\n7 9\n"],
    tests=["1 5\n0 1\n", "3 0\n0 5\n4 6\n5 9\n", "3 0\n0 10\n1 2\n3 4\n", "2 1000000000\n0 1\n999999999 1000000000\n", "3 2\n0 1\n3 4\n6 7\n", "3 3\n0 1\n3 4\n4 5\n", "3 1\n2 5\n2 5\n2 5\n"],
    gen=gen_e06, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, g = data[0], data[1]
        jobs = sorted(zip(data[3::2], data[2::2]))
        count = 0
        ready = 0
        for e, s in jobs:
            if s >= ready:
                count += 1
                ready = e + g
        print(count)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, g = data[:2]
    jobs = sorted((data[2 + 2 * i], data[3 + 2 * i]) for i in range(n))
    best = [1] * n
    for i in range(n):
        for j in range(i):
            if jobs[j][1] + g <= jobs[i][0]:
                best[i] = max(best[i], best[j] + 1)
    print(max(best))
    """,
    wrong=[("takes requests by start time", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, g = data[:2]
    count = ready = 0
    for s, e in sorted(zip(data[2::2], data[3::2])):
        if s >= ready:
            count += 1
            ready = e + g
    print(count)
    """), ("takes the shortest requests first", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, g = data[:2]
    taken = []
    for s, e in sorted(zip(data[2::2], data[3::2]), key=lambda j: (j[1] - j[0], j[0])):
        if all(e + g <= a or b + g <= s for a, b in taken):
            taken.append((s, e))
    print(len(taken))
    """), ("refuses a match that starts exactly when the paint is dry", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, g = data[:2]
    count, ready = 0, -1
    for e, s in sorted(zip(data[3::2], data[2::2])):
        if s > ready:
            count += 1
            ready = e + g
    print(count)
    """)],
    hints=[
        "What single number about the matches accepted so far decides whether the next one fits?",
        "Requests 0–10, 1–2, 3–4 with g = 0. Which one should you refuse? What do the other two have in common?",
        "After any number of accepted matches, you want the pitch to be ready again as early as possible.",
        "Sort by end time. One number, the minute when the paint is dry, is all you must remember.",
        "ready = 0, count = 0. For each request by end time: if s ≥ ready, accept it and set ready = e + g.",
        "Sort pairs `(e, s)`. The loop body is one test, `if s >= ready`, and two assignments.",
    ],
    proof="Let f be the request with the earliest end and P any best plan. The first match in P ends no earlier than f. Replace it by f: the paint dries no later than before, so the rest of P still fits, and the number of matches is unchanged. So some best plan starts with f. The requests that can still follow are exactly those with s ≥ e_f + g, and the same argument applies to them. The loop makes exactly these choices.",
    complexity="O(n log n) time for sorting and O(n) memory.",
    failure="Sorting by start time. One early, very long request then blocks many short ones.",
    transfer_q="The repainting time now depends on the match just played: g_i minutes after match i. By what should you sort, and does the swap argument still hold?",
)


def gen_e07(rng, i):
    n = [1, 2, 3, 5, 6, 7, 8, 9, 40, 700][i % 10]
    rows = []
    for v in range(2, n + 1):
        p = v - 1 if i == 9 else rng.randint(max(1, v - 4), v - 1)
        rows.append((p, v, rng.randint(0 if i % 2 else 1, 6)))
    rng.shuffle(rows)
    return f"{n}\n" + "".join(f"{a} {b} {c}\n" for a, b, c in rows)


exercise(
    id="B06-E07", slot="guided", title="Where to park the rescue van", family="b06-tree-radius", skill="tree-traversal", level=1650, minutes=28,
    statement="""
    A cave system has `n` chambers joined by `n − 1` tunnels, so there is exactly one way between any two chambers. Tunnel `i` is `c_i` metres long.

    Choose the chamber for the rescue van so that the farthest chamber is as near as possible. Print the chamber and that worst distance. If several chambers are equally good, choose the smallest number.
    """,
    input="First line `n`. Then `n − 1` lines `a b c`.",
    output="Two integers: the chamber and its distance to the farthest chamber.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ c ≤ 10^9",
    samples=["5\n1 2 3\n2 3 4\n2 4 2\n4 5 6\n"],
    tests=["1\n", "2\n1 2 5\n", "4\n1 2 1\n2 3 1\n3 4 1\n", "4\n4 1 1\n4 2 1\n4 3 10\n", "3\n1 2 0\n2 3 0\n", "6\n3 1 1000000000\n3 2 1000000000\n3 4 1000000000\n4 5 1000000000\n5 6 1000000000\n"],
    gen=gen_e07, n=10,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        adj = [[] for _ in range(n + 1)]
        for j in range(1, 3 * n - 2, 3):
            a, b, c = data[j], data[j + 1], data[j + 2]
            adj[a].append((b, c))
            adj[b].append((a, c))

        def sweep(start):
            dist = [-1] * (n + 1)
            dist[start] = 0
            stack = [start]
            while stack:
                v = stack.pop()
                for w, c in adj[v]:
                    if dist[w] < 0:
                        dist[w] = dist[v] + c
                        stack.append(w)
            return dist

        first = sweep(1)
        a = max(range(1, n + 1), key=first.__getitem__)
        from_a = sweep(a)
        b = max(range(1, n + 1), key=from_a.__getitem__)
        from_b = sweep(b)
        worst, where = min((max(from_a[v], from_b[v]), v) for v in range(1, n + 1))
        print(where, worst)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    near = {v: {} for v in range(1, n + 1)}
    for j in range(1, 3 * n - 2, 3):
        a, b, c = data[j:j + 3]
        near[a][b] = near[b][a] = c
    best = None
    for s in range(1, n + 1):
        far, layer = 0, [(s, 0, 0)]
        while layer:
            nxt = []
            for v, came, d in layer:
                if d > far:
                    far = d
                for w, c in near[v].items():
                    if w != came:
                        nxt.append((w, v, d + c))
            layer = nxt
        if best is None or far < best[1]:
            best = (s, far)
    print(*best)
    """,
    wrong=[("parks in the chamber with the most tunnels", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    adj = [[] for _ in range(n + 1)]
    for j in range(1, 3 * n - 2, 3):
        a, b, c = data[j:j + 3]
        adj[a].append((b, c)); adj[b].append((a, c))
    v = max(range(1, n + 1), key=lambda x: (len(adj[x]), -x))
    dist, stack = {v: 0}, [v]
    while stack:
        x = stack.pop()
        for w, c in adj[x]:
            if w not in dist:
                dist[w] = dist[x] + c
                stack.append(w)
    print(v, max(dist.values()))
    """), ("rounds half of the longest path", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    adj = [[] for _ in range(n + 1)]
    for j in range(1, 3 * n - 2, 3):
        a, b, c = data[j:j + 3]
        adj[a].append((b, c)); adj[b].append((a, c))
    def sweep(s):
        dist, stack = {s: 0}, [s]
        while stack:
            x = stack.pop()
            for w, c in adj[x]:
                if w not in dist:
                    dist[w] = dist[x] + c
                    stack.append(w)
        return dist
    d1 = sweep(1)
    a = max(d1, key=d1.get)
    da = sweep(a)
    b = max(da, key=da.get)
    db = sweep(b)
    r = (da[b] + 1) // 2
    print(min(range(1, n + 1), key=lambda v: (max(da[v], db[v]), v)), r)
    """)],
    hints=[
        "For one fixed chamber, what number do you compute? Then what do you do over all chambers?",
        "Tunnels 1–2, 2–3, 3–4, each 1 metre long. The farthest chamber from 2 is 4, at 2 metres. From 1 it is 4, at 3 metres. Which ends appear again and again?",
        "Let A and B be the ends of a longest path. For every chamber, A or B is a farthest chamber.",
        "Three sweeps give all you need: one to find A, one from A, which also finds B, and one from B. Use an explicit stack.",
        "worst(v) = max(distA[v], distB[v]). Take the smallest pair (worst(v), v).",
        "After the sweeps: `min((max(from_a[v], from_b[v]), v) for v in range(1, n + 1))`. The pair handles the tie rule.",
    ],
    proof="Let A–B be a longest path, found by two sweeps. Take any chamber v and let t be the chamber of A–B closest to v. If some chamber u were farther from v than both A and B, then replacing one half of A–B by the path towards u would give a longer path than A–B, which is impossible. So the worst distance of v is the larger of its distances to A and B. The program evaluates this for every v and takes the smallest value, with the smallest number on ties.",
    complexity="O(n) time and memory for three sweeps. Distances reach 2·10^14.",
    failure="Taking half of the longest path as the answer. The middle point usually lies inside a tunnel, where no chamber is.",
    transfer_q="The van may now also park inside a tunnel, at any point. What is the best worst distance then, and why do you no longer need to look at every chamber?",
)


def gen_e08(rng, i):
    n = rng.randint(1, 7) if i < 10 else 80
    m = rng.randint(0, 2 * n)
    perm = list(range(1, n + 1))
    rng.shuffle(perm)
    rows = []
    for _ in range(m if n > 1 else 0):
        a, b = sorted(rng.sample(range(n), 2))
        if i % 4 == 3 and rng.random() < 0.25:
            a, b = b, a
        rows.append(f"{perm[a]} {perm[b]}\n")
    return f"{n} {len(rows)}\n{' '.join(str(rng.randint(1, 9)) for _ in range(n))}\n" + "".join(rows)


exercise(
    id="B06-E08", slot="guided", title="Dinner for two hundred", family="b06-earliest-finish", skill="topological-dp", level=1620, minutes=25,
    statement="""
    A kitchen has `n` steps. Step `i` takes `t_i` minutes. Some steps must be *finished* before others may start. There are enough cooks to run any number of steps at the same time.

    Find the earliest minute at which everything is done. If the rules contradict each other, so that some steps can never start, print `-1`.
    """,
    input="First line `n` and `m`. Second line `t_1 … t_n`. Then `m` lines `a b`: step `a` must be finished before step `b` starts.",
    output="The earliest finishing minute, or `-1`.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ m ≤ 2·10^5, 1 ≤ t_i ≤ 10^9, a ≠ b. Rules may repeat.",
    samples=["4 3\n3 2 4 1\n1 4\n2 4\n4 3\n", "3 3\n1 1 1\n1 2\n2 3\n3 2\n"],
    tests=["1 0\n5\n", "2 0\n5 7\n", "2 2\n1 1\n1 2\n2 1\n", "4 5\n1 1 1 1\n1 4\n1 3\n4 3\n3 2\n4 2\n", "3 2\n10 1 1\n1 3\n2 3\n", "3 2\n1 10 1\n1 3\n2 3\n", "4 3\n2 9 4 1\n3 4\n2 4\n1 4\n", "3 3\n2 3 4\n3 2\n3 2\n2 1\n",
           "4 3\n1000000000 1000000000 1000000000 1000000000\n4 3\n3 2\n2 1\n"],
    gen=gen_e08, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        time = [0] + data[2:2 + n]
        out = [[] for _ in range(n + 1)]
        waiting = [0] * (n + 1)
        for j in range(2 + n, 2 + n + 2 * m, 2):
            out[data[j]].append(data[j + 1])
            waiting[data[j + 1]] += 1
        start = [0] * (n + 1)
        ready = [v for v in range(1, n + 1) if waiting[v] == 0]
        done = finish = 0
        while ready:
            v = ready.pop()
            done += 1
            end = start[v] + time[v]
            finish = max(finish, end)
            for w in out[v]:
                if end > start[w]:
                    start[w] = end
                waiting[w] -= 1
                if waiting[w] == 0:
                    ready.append(w)
        print(finish if done == n else -1)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    t = [0] + data[2:2 + n]
    rules = [(data[j], data[j + 1]) for j in range(2 + n, 2 + n + 2 * m, 2)]
    end = t[:]
    for turn in range(n + 1):
        changed = False
        for a, b in rules:
            if end[a] + t[b] > end[b]:
                end[b] = end[a] + t[b]
                changed = True
        if not changed:
            break
    print(-1 if changed else max(end))
    """,
    wrong=[("keeps the last rule instead of the latest finish", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    t = [0] + data[2:2 + n]
    out = [[] for _ in range(n + 1)]
    wait = [0] * (n + 1)
    for j in range(2 + n, 2 + n + 2 * m, 2):
        out[data[j]].append(data[j + 1]); wait[data[j + 1]] += 1
    start = [0] * (n + 1)
    ready = [v for v in range(1, n + 1) if wait[v] == 0]
    done = best = 0
    while ready:
        v = ready.pop()
        done += 1
        best = max(best, start[v] + t[v])
        for w in out[v]:
            start[w] = start[v] + t[v]
            wait[w] -= 1
            if wait[w] == 0:
                ready.append(w)
    print(best if done == n else -1)
    """), ("handles the steps in numeric order", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    t = [0] + data[2:2 + n]
    out = [[] for _ in range(n + 1)]
    for j in range(2 + n, 2 + n + 2 * m, 2):
        out[data[j]].append(data[j + 1])
    start = [0] * (n + 1)
    for v in range(1, n + 1):
        for w in out[v]:
            start[w] = max(start[w], start[v] + t[v])
    print(max(start[v] + t[v] for v in range(1, n + 1)))
    """)],
    hints=[
        "If a step waits for two others that end at minutes 3 and 8, when can it start?",
        "In sample 1, steps 1 and 2 end at 3 and 2. Step 4 runs from 3 to 4. Step 3 runs from 4 to 8. The sum of all times would be 10.",
        "When you handle a step, its start time must already be final. That needs all its predecessors to be handled first.",
        "Keep a waiting count per step and a list of ready steps. The steps never handled are the ones caught by a contradiction.",
        "For each ready step v: end = start[v] + t[v]. For each follower w: start[w] = max(start[w], end), lower its count, and add it to the ready list at 0. Compare the number of handled steps with n.",
        "The update is `start[w] = max(start[w], end)`. Use `max`, because the slowest predecessor decides.",
    ],
    proof="A step becomes ready only after all its predecessors were handled, so start[v] is then the largest finish among them, which is the earliest legal start. By induction along the order every step gets its earliest finish, and the whole dinner ends at the largest of them. With enough cooks nothing else delays a step. If the rules contain a cycle, its steps wait for each other and are never handled. If there is no cycle, some unhandled step always has count 0, so all n are handled.",
    complexity="O(n + m) time and memory. Finishing times reach 2·10^14.",
    failure="Overwriting the start time instead of taking the maximum. It works when the slowest predecessor happens to be handled last.",
    transfer_q="There is now only one cook. What is the earliest finishing time, and why does the order hardly matter any more?",
)


def gen_e09(rng, i):
    n = rng.randint(2, 7) if i < 10 else 60
    m = rng.randint(n - 1, 2 * n + 2) if i < 10 else 120
    rows = [f"{rng.randint(1, n)} {rng.randint(1, n)} {rng.randint(0, 1)}\n" for _ in range(m)]
    return f"{n} {m}\n" + "".join(rows)


exercise(
    id="B06-E09", slot="debug", title="Too many matches used", family="b06-zero-one-relabel", skill="dijkstra", level=1640, minutes=22,
    statement="""
    Mira walks through old cellars. Each corridor is lit (0) or dark (1), can be used in both directions, and joins two rooms. Walking through a dark corridor burns one match. The program below should print the least number of matches needed to get from room 1 to room `n`, or `-1` if there is no way.

    Visitors report that it sometimes asks for more matches than necessary. Find the smallest map that shows this, explain it, and repair the program.
    """,
    input="First line `n` and `m`. Then `m` lines `a b d` with `d` = 0 or 1.",
    output="The least number of matches, or `-1`.",
    constraints="2 ≤ n ≤ 2·10^5, 1 ≤ m ≤ 2·10^5",
    samples=["4 4\n1 2 1\n2 4 1\n1 3 0\n3 4 1\n", "3 1\n1 2 0\n"],
    tests=["3 3\n1 3 1\n1 2 0\n2 3 0\n", "2 1\n1 2 1\n", "2 2\n1 2 1\n1 2 0\n", "2 1\n1 1 0\n", "5 6\n1 5 1\n1 2 0\n2 3 0\n3 4 0\n4 5 0\n5 1 1\n", "4 3\n1 2 1\n2 3 1\n3 4 1\n"],
    gen=gen_e09, n=12,
    starter="""
    import sys
    from collections import deque

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        for j in range(2, 2 + 3 * m, 3):
            a, b, d = data[j], data[j + 1], data[j + 2]
            adj[a].append((b, d))
            adj[b].append((a, d))
        used = [-1] * (n + 1)
        used[1] = 0
        queue = deque([1])
        while queue:
            v = queue.popleft()
            for w, d in adj[v]:
                if used[w] == -1:
                    used[w] = used[v] + d
                    if d == 0:
                        queue.appendleft(w)
                    else:
                        queue.append(w)
        print(used[n])

    main()
    """,
    solution="""
    import sys
    from collections import deque

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        adj = [[] for _ in range(n + 1)]
        for j in range(2, 2 + 3 * m, 3):
            a, b, d = data[j], data[j + 1], data[j + 2]
            adj[a].append((b, d))
            adj[b].append((a, d))
        far = n + 1
        used = [far] * (n + 1)
        used[1] = 0
        queue = deque([1])
        while queue:
            v = queue.popleft()
            for w, d in adj[v]:
                if used[v] + d < used[w]:
                    used[w] = used[v] + d
                    if d == 0:
                        queue.appendleft(w)
                    else:
                        queue.append(w)
        print(used[n] if used[n] < far else -1)

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    rows = [data[j:j + 3] for j in range(2, 2 + 3 * m, 3)]

    def spread(rooms):
        grew = True
        while grew:
            grew = False
            for a, b, d in rows:
                if d == 0 and (a in rooms) != (b in rooms):
                    rooms |= {a, b}
                    grew = True
        return rooms

    rooms = spread({1})
    matches = 0
    while n not in rooms:
        more = set(rooms)
        for a, b, d in rows:
            if a in rooms or b in rooms:
                more |= {a, b}
        more = spread(more)
        if more == rooms:
            matches = -1
            break
        rooms = more
        matches += 1
    print(matches)
    """,
    wrong=[("counts corridors instead of dark corridors", """
    import sys
    from collections import deque
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    adj = [[] for _ in range(n + 1)]
    for j in range(2, 2 + 3 * m, 3):
        a, b, d = data[j:j + 3]
        adj[a].append(b); adj[b].append(a)
    dist = {1: 0}
    q = deque([1])
    while q:
        v = q.popleft()
        for w in adj[v]:
            if w not in dist:
                dist[w] = dist[v] + 1
                q.append(w)
    print(dist.get(n, -1))
    """), ("follows lit corridors first but still never relabels", """
    import sys
    from collections import deque
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    adj = [[] for _ in range(n + 1)]
    for j in range(2, 2 + 3 * m, 3):
        a, b, d = data[j:j + 3]
        adj[a].append((d, b)); adj[b].append((d, a))
    used = {1: 0}
    q = deque([1])
    while q:
        v = q.popleft()
        for d, w in sorted(adj[v]):
            if w not in used:
                used[w] = used[v] + d
                q.appendleft(w) if d == 0 else q.append(w)
    print(used.get(n, -1))
    """)],
    hints=[
        "The program never claims too few matches. So for some room it must hold on to a number that is too large. When is that number written?",
        "Try three rooms: a dark corridor 1–3, and lit corridors 1–2 and 2–3. The answer should be 0.",
        "In BFS the first sighting of a room is the cheapest one, because every step costs the same. Is that true here?",
        "The deque is fine: free steps go to the front, paid steps to the back. The rule that decides *whether* to relabel is not.",
        "Start every room with a very large number. Relabel whenever the new number is smaller, even if the room already has one.",
        "Replace the test `used[w] == -1` with a comparison between `used[v] + d` and `used[w]`, and change the start values so that the comparison works.",
    ],
    proof="In the repaired program a label is lowered whenever a cheaper way is found, and it always belongs to a real route. The deque holds labels in nondecreasing order that differ by at most 1: free steps put the same value in front, and paid steps put value + 1 at the back. So rooms leave the deque in order of matches, and the first time a room leaves, its label is final, as in Dijkstra's method. In the broken version a room first seen through a dark corridor keeps that label even if a free way appears later.",
    complexity="O(n + m) time. A label can drop at most once after it is first set, so each room enters the deque at most twice.",
    failure="Sorting the neighbours so that lit corridors come first. It repairs the three-room map, but a free way with more steps can still arrive too late.",
    transfer_q="Dark corridors now cost 1 or 2 matches. Does putting nodes only at the front or the back still keep the deque in order? What would you use instead?",
)


def gen_e10(rng, i):
    n = rng.randint(2, 7)
    q = rng.randint(4, 14)
    ops = []
    for _ in range(q):
        if rng.random() < 0.6:
            ops.append(f"J {rng.randint(1, n)} {rng.randint(1, n)}")
        else:
            ops.append(f"C {rng.randint(1, n)}")
    ops += [f"C {v}" for v in range(1, n + 1)]
    return f"{n} {len(ops)}\n" + "\n".join(ops) + "\n"


exercise(
    id="B06-E10", slot="debug", title="More members than pupils", family="b06-group-size-count", skill="dsu-mst", level=1620, minutes=20,
    statement="""
    A school has `n` pupils. At first each pupil forms a club alone. `J a b` means that the club of pupil `a` and the club of pupil `b` agree to become one club. `C a` asks how many pupils are now in the club of pupil `a`.

    The program below passed its first tests. Later it reported a club with more members than the school has pupils. Find the shortest log that shows the fault, then repair the program.
    """,
    input="First line `n` and `q`. Then `q` lines, each `J a b` or `C a`. There is at least one `C`.",
    output="One line per `C`: the number of pupils in that club.",
    constraints="1 ≤ n, q ≤ 2·10^5",
    samples=["5 6\nJ 1 2\nJ 3 4\nC 2\nJ 2 4\nC 3\nC 5\n"],
    tests=["2 4\nJ 1 2\nJ 2 1\nC 1\nC 2\n", "1 2\nJ 1 1\nC 1\n", "4 6\nJ 1 2\nJ 2 3\nJ 1 3\nC 3\nJ 3 4\nC 1\n", "3 1\nC 3\n", "6 7\nJ 1 2\nJ 3 4\nJ 5 6\nJ 1 3\nJ 4 6\nJ 2 5\nC 6\n"],
    gen=gen_e10, n=12,
    starter="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        parent = list(range(n + 1))
        size = [1] * (n + 1)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        out = []
        p = 2
        for _ in range(q):
            if data[p] == b"J":
                a, b = find(int(data[p + 1])), find(int(data[p + 2]))
                p += 3
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
            else:
                out.append(size[find(int(data[p + 1]))])
                p += 2
        print("\\n".join(map(str, out)))

    main()
    """,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        parent = list(range(n + 1))
        size = [1] * (n + 1)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        out = []
        p = 2
        for _ in range(q):
            if data[p] == b"J":
                a, b = find(int(data[p + 1])), find(int(data[p + 2]))
                p += 3
                if a == b:
                    continue
                if size[a] < size[b]:
                    a, b = b, a
                parent[b] = a
                size[a] += size[b]
            else:
                out.append(size[find(int(data[p + 1]))])
                p += 2
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    club = {v: {v} for v in range(1, n + 1)}
    for _ in range(q):
        op = input().split()
        if op[0] == "J":
            joined = club[int(op[1])] | club[int(op[2])]
            for v in joined:
                club[v] = joined
        else:
            print(len(club[int(op[1])]))
    """,
    wrong=[("skips only the exact pair a = b", """
    n, q = map(int, input().split())
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for _ in range(q):
        op = input().split()
        if op[0] == "J":
            if op[1] == op[2]:
                continue
            a, b = find(int(op[1])), find(int(op[2]))
            parent[b] = a
            size[a] += size[b]
        else:
            print(size[find(int(op[1]))])
    """), ("reads the size of the pupil, not of the club", """
    n, q = map(int, input().split())
    parent = list(range(n + 1))
    size = [1] * (n + 1)
    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for _ in range(q):
        op = input().split()
        if op[0] == "J":
            a, b = find(int(op[1])), find(int(op[2]))
            if a != b:
                parent[b] = a
                size[a] += size[b]
        else:
            print(size[int(op[1])])
    """)],
    hints=[
        "A size larger than n means some pupil was counted twice. Which line changes a size?",
        "What should happen after `J 1 2` and then `J 2 1`? Follow both lines by hand with n = 2.",
        "For every representative r, `size[r]` must equal the number of pupils whose representative is r. When does a join break this?",
        "The structure is right. Only one case is missing: the two pupils may already share a club.",
        "After finding both representatives, compare them. If they are equal, nothing changes. Otherwise merge as before.",
        "Add one test directly after the two `find` calls, before the sizes are compared. Mind that `p` has already moved.",
    ],
    proof="Claim: for each representative r, size[r] is the number of pupils in its club. It holds at the start. If the two representatives differ, the clubs share no pupil, so the new size is the sum. If they are equal, nothing may change, and the repaired program changes nothing. The broken program adds size[a] to itself in that case, which doubles the count while the set of pupils stays the same.",
    complexity="O((n + q) log n) at worst, because clubs are merged by size, and close to linear with path shortening.",
    failure="Testing `a == b` on the pupils' numbers instead of on their representatives. Two different pupils can already be in the same club.",
    transfer_q="The school also wants the number of clubs after every join. Which single counter is enough, and when does it change?",
)


def gen_e11(rng, i):
    n = rng.randint(1, 10)
    rows = []
    for _ in range(n):
        s = rng.randint(0, 14)
        rows.append(f"{s} {s + rng.randint(1, 6)} {rng.randint(0, 20)}")
    return f"{n}\n" + "\n".join(rows) + "\n"


exercise(
    id="B06-E11", slot="contrast", title="The best-paid stage", family="b06-weighted-intervals", skill="exchange-argument", level=1700, minutes=30,
    statement="""
    A theatre has one stage and `n` offers. Offer `i` uses the stage from hour `s` to hour `e` and pays `p`. Two shows may touch, but not overlap. The theatre wants the largest total payment.

    The flawed program accepts offers by earliest end, a rule that is proven to give the largest *number* of shows. First supply one legal input where it earns less than possible. Then write a correct program.
    """,
    input="First line `n`. Then `n` lines `s e p`.",
    output="The largest total payment.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ s < e ≤ 10^9, 0 ≤ p ≤ 10^9",
    samples=["3\n1 3 5\n3 6 5\n6 7 2\n"],
    tests=["3\n1 3 10\n2 5 90\n4 7 10\n", "1\n0 1 0\n", "2\n0 5 8\n5 6 1\n", "2\n0 4 3\n3 4 9\n", "4\n0 10 100\n0 3 40\n3 6 40\n6 10 40\n", "4\n0 10 100\n0 3 30\n3 6 30\n6 10 30\n",
           "3\n0 1000000000 1000000000\n0 1 1000000000\n1 1000000000 1000000000\n"],
    gen=gen_e11, n=12,
    flawed="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    offers = sorted((data[j + 1], data[j], data[j + 2]) for j in range(1, 1 + 3 * data[0], 3))
    free_from = money = 0
    for e, s, p in offers:
        if s >= free_from:
            money += p
            free_from = e
    print(money)
    """,
    valid="""
    import sys

    def problem(text):
        try:
            data = list(map(int, text.split()))
        except ValueError:
            return "only integers are allowed"
        if not data or not 1 <= data[0] <= 200000:
            return "n must be between 1 and 200000"
        if len(data) != 1 + 3 * data[0]:
            return "need exactly n lines with three numbers"
        for j in range(1, len(data), 3):
            s, e, p = data[j:j + 3]
            if not (0 <= s < e <= 10 ** 9 and 0 <= p <= 10 ** 9):
                return "each offer needs 0 <= s < e <= 10^9 and 0 <= p <= 10^9"
        return ""

    issue = problem(sys.stdin.read())
    print("invalid: " + issue if issue else "valid")
    """,
    solution="""
    import sys
    from bisect import bisect_right

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        offers = sorted((data[j + 1], data[j], data[j + 2]) for j in range(1, 1 + 3 * n, 3))
        ends = [offer[0] for offer in offers]
        best = [0] * (n + 1)
        for i, (e, s, p) in enumerate(offers):
            k = bisect_right(ends, s, 0, i)
            best[i + 1] = max(best[i], best[k] + p)
        print(best[n])

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    offers = [tuple(data[j:j + 3]) for j in range(1, 1 + 3 * n, 3)]
    best = 0
    for mask in range(1 << n):
        chosen = sorted(offers[i] for i in range(n) if mask >> i & 1)
        if all(a[1] <= b[0] for a, b in zip(chosen, chosen[1:])):
            best = max(best, sum(x[2] for x in chosen))
    print(best)
    """,
    wrong=[("accepts the best-paid offers first", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    offers = [tuple(data[j:j + 3]) for j in range(1, 1 + 3 * data[0], 3)]
    taken, money = [], 0
    for s, e, p in sorted(offers, key=lambda o: (-o[2], o[1])):
        if all(e <= a or b <= s for a, b in taken):
            taken.append((s, e))
            money += p
    print(money)
    """), ("does not allow shows to touch", """
    import sys
    from bisect import bisect_left
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    offers = sorted((data[j + 1], data[j], data[j + 2]) for j in range(1, 1 + 3 * n, 3))
    ends = [o[0] for o in offers]
    best = [0]
    for i, (e, s, p) in enumerate(offers):
        best.append(max(best[i], best[bisect_left(ends, s, 0, i)] + p))
    print(best[-1])
    """)],
    hints=[
        "The rule gives the most shows. What would have to be true about the payments for the most shows to be the most money?",
        "Three offers are enough. Two short, badly paid ones, and one well-paid show that overlaps both.",
        "In the swap proof one show replaces another. Which of the two checks, \"still legal\" and \"no worse\", fails now?",
        "Sort by end and keep `best[i]`: the most money from the first i offers. A binary search finds the offers that end in time.",
        "For offer i: skip it, which gives best[i], or take it, which gives p + best[k], where k offers end no later than s. Store the larger value as best[i + 1].",
        "`k = bisect_right(ends, s, 0, i)` counts the earlier offers with end ≤ s. They are a prefix of the sorted list, so `best[k]` fits.",
    ],
    proof="Sort by end. An optimal choice from the first i + 1 offers either omits offer i, and then best[i] is right, or contains it. In that case all other chosen shows end by s, and the offers that end by s form a prefix of length k, so the rest is worth at most best[k], and that value can be reached. The maximum of both cases is correct, and by induction so is best[n]. The flawed rule fails on 1–3 for 10, 2–5 for 90 and 4–7 for 10: it earns 20, while the middle show alone pays 90.",
    complexity="O(n log n) time for sorting and n binary searches, O(n) memory.",
    failure="Trying to rescue the greedy rule with another order, such as pay or pay per hour. Each of these has its own small counterexample.",
    transfer_q="The theatre now has two equal stages. Does `best[k] + p` still describe everything that matters after an offer is taken?",
)


def gen_e12(rng, i):
    n = rng.randint(1, 7)
    m = rng.randint(0, 2 * n + 1)
    low = [-3, -5, 0, -2][i % 4]
    rows = [f"{rng.randint(1, n)} {rng.randint(1, n)} {rng.randint(low, 7)}\n" for _ in range(m)]
    return f"{n} {m}\n" + "".join(rows)


exercise(
    id="B06-E12", slot="contrast", title="Roads that pay you back", family="b06-negative-cycle-distances", skill="dijkstra", level=1780, minutes=40,
    statement="""
    A delivery firm drives one-way roads between `n` depots. A road costs `c` euros. Some roads have a negative cost, because the firm gets a subsidy there. For every depot, find the least total cost of a drive from depot 1. A drive may use a road many times.

    Print `none` if a depot cannot be reached, and `undefined` if the cost can be pushed below any limit. The flawed program always settles the cheapest open depot. First supply one legal input where it is wrong. Then write a correct program.
    """,
    input="First line `n` and `m`. Then `m` lines `a b c`: a one-way road from `a` to `b` with cost `c`.",
    output="`n` lines. Line `v` holds the least cost for depot `v`, or `none`, or `undefined`.",
    constraints="1 ≤ n ≤ 500, 0 ≤ m ≤ 5000, −10^4 ≤ c ≤ 10^4",
    samples=["5 4\n1 2 4\n1 3 1\n3 2 2\n4 5 -1\n"],
    tests=["4 4\n1 2 2\n1 3 3\n3 2 -2\n2 4 1\n", "5 5\n1 2 1\n2 3 -2\n3 2 1\n3 4 5\n1 5 6\n", "3 2\n2 3 -1\n3 2 -1\n", "1 1\n1 1 -1\n", "1 1\n1 1 0\n", "1 0\n",
           "3 3\n1 2 1\n2 3 -1\n3 2 1\n", "4 4\n1 2 5\n3 4 -5\n4 3 1\n3 2 1\n", "6 6\n1 2 0\n2 3 -1\n3 2 0\n3 4 1\n4 5 1\n5 6 1\n"],
    gen=gen_e12, n=14,
    flawed="""
    import sys, heapq
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    adj = [[] for _ in range(n + 1)]
    for j in range(2, 2 + 3 * m, 3):
        adj[data[j]].append((data[j + 1], data[j + 2]))
    cost = {1: 0}
    settled = set()
    heap = [(0, 1)]
    while heap:
        d, v = heapq.heappop(heap)
        if v in settled:
            continue
        settled.add(v)
        for w, c in adj[v]:
            if w not in settled and d + c < cost.get(w, float("inf")):
                cost[w] = d + c
                heapq.heappush(heap, (cost[w], w))
    for v in range(1, n + 1):
        print(cost.get(v, "none"))
    """,
    valid="""
    import sys

    def problem(text):
        try:
            data = list(map(int, text.split()))
        except ValueError:
            return "only integers are allowed"
        if len(data) < 2:
            return "the first line needs n and m"
        n, m = data[:2]
        if not (1 <= n <= 500 and 0 <= m <= 5000):
            return "need 1 <= n <= 500 and 0 <= m <= 5000"
        if len(data) != 2 + 3 * m:
            return "need exactly m lines with three numbers"
        for j in range(2, len(data), 3):
            a, b, c = data[j:j + 3]
            if not (1 <= a <= n and 1 <= b <= n and -10 ** 4 <= c <= 10 ** 4):
                return "a road leaves the allowed ranges"
        return ""

    issue = problem(sys.stdin.read())
    print("invalid: " + issue if issue else "valid")
    """,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        roads = [(data[j], data[j + 1], data[j + 2]) for j in range(2, 2 + 3 * m, 3)]
        inf = float("inf")
        cost = [inf] * (n + 1)
        cost[1] = 0
        improved = []
        for _ in range(n):
            improved = []
            for a, b, c in roads:
                if cost[a] + c < cost[b]:
                    cost[b] = cost[a] + c
                    improved.append(b)
            if not improved:
                break
        adj = [[] for _ in range(n + 1)]
        for a, b, c in roads:
            adj[a].append(b)
        bad = [False] * (n + 1)
        stack = []
        for v in improved:
            if not bad[v]:
                bad[v] = True
                stack.append(v)
        while stack:
            for w in adj[stack.pop()]:
                if not bad[w]:
                    bad[w] = True
                    stack.append(w)
        for v in range(1, n + 1):
            print("undefined" if bad[v] else "none" if cost[v] == inf else cost[v])

    main()
    """,
    oracle="""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    big = 10 ** 12
    d = [[0 if a == b else big for b in range(n)] for a in range(n)]
    for j in range(2, 2 + 3 * m, 3):
        a, b, c = data[j] - 1, data[j + 1] - 1, data[j + 2]
        d[a][b] = min(d[a][b], c)
    for k in range(n):
        for a in range(n):
            for b in range(n):
                if d[a][k] < big and d[k][b] < big:
                    d[a][b] = max(-big, min(d[a][b], d[a][k] + d[k][b]))
    for v in range(n):
        if d[0][v] == big:
            print("none")
        elif any(d[0][k] < big and d[k][k] < 0 and d[k][v] < big for k in range(n)):
            print("undefined")
        else:
            print(d[0][v])
    """,
    wrong=[("marks only depots that improve in the last round", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    roads = [data[j:j + 3] for j in range(2, 2 + 3 * m, 3)]
    inf = float("inf")
    cost = [inf] * (n + 1)
    cost[1] = 0
    for _ in range(n - 1):
        for a, b, c in roads:
            cost[b] = min(cost[b], cost[a] + c)
    bad = {b for a, b, c in roads if cost[a] + c < cost[b]}
    for v in range(1, n + 1):
        print("undefined" if v in bad else "none" if cost[v] == inf else cost[v])
    """), ("declares everything undefined as soon as any negative cycle exists", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m = data[:2]
    roads = [data[j:j + 3] for j in range(2, 2 + 3 * m, 3)]
    inf = float("inf")
    cost = [inf] * (n + 1)
    cost[1] = 0
    any_cost = [0] * (n + 1)
    for _ in range(n):
        last = False
        for a, b, c in roads:
            cost[b] = min(cost[b], cost[a] + c)
            if any_cost[a] + c < any_cost[b]:
                any_cost[b] = any_cost[a] + c
                last = True
    for v in range(1, n + 1):
        print("undefined" if last and m else "none" if cost[v] == inf else cost[v])
    """)],
    hints=[
        "There are three kinds of answers. For each kind, write down a depot in a small map that has it.",
        "Roads 1→2 for 2, 1→3 for 3 and 3→2 for −2. The flawed program settles depot 2 at cost 2. What is the least cost?",
        "Without a negative cycle, some cheapest drive uses at most n − 1 roads. So what does an improvement in round n prove?",
        "A plain list of roads is enough for the rounds. For the spreading step you also need the outgoing roads of each depot.",
        "Run n rounds over all roads. Remember which depots improved in round n. Every depot reachable from one of them is `undefined`. The rest have a final cost or `none`.",
        "After the rounds, start a stack with the depots in `improved` and follow the outgoing roads. An unreachable depot never improves, because infinity plus c is still infinity.",
    ],
    proof="After round k, cost[v] is at most the cost of every drive to v with at most k roads. Without a reachable negative cycle a cheapest drive needs at most n − 1 roads, so round n changes nothing and the costs are exact. With a reachable negative cycle, add the round-n inequalities cost[a] + c ≥ cost[b] around it: if no depot on the cycle improved, the sum would say the cycle costs at least 0, a contradiction. So every such cycle has a depot in the improved list, and everything reachable from it can be made cheaper without limit. Conversely, a depot that improves in round n now costs less than every drive with at most n − 1 roads. So its drive repeats a depot, and the repeated loop must have a negative cost. That depot is undefined too. Cycles that depot 1 cannot reach never get a finite cost and have no effect.",
    complexity="O(n · m) time, 2.5·10^6 road checks at the limits, and O(n + m) memory.",
    failure="Marking only the depots that change in the last round. Depots further along the road are undefined as well, but their numbers may not have moved yet.",
    transfer_q="Only depot n matters. Which negative cycles can you now ignore, and how do you test for that before running any rounds?",
)

from authoring import exercise


def gen_e13(rng, i):
    n = rng.randint(2, 8)
    near = [1, n, 3, n][i % 4]
    hub = i % 4 == 3
    names = rng.sample(range(1, n + 1), n)
    rows = [f"{names[v]} {names[0 if hub and rng.random() < 0.6 else rng.randint(max(0, v - near), v - 1)]}\n" for v in range(1, n)]
    return f"{n}\n" + "".join(rows)


exercise(
    id="B08-E13", slot="checkpoint", title="One call per minute", family="b08-tree-broadcast-all-starts", skill="rerooting", level=2100, minutes=50,
    statement="""
    `n` members of a club keep in touch by phone. There are `n − 1` friendships, and every member can be reached from every other over a chain of friends, in exactly one way.

    One member hears some news at minute 0. In each minute, every member who already knows the news can call one friend who does not know it yet. A call takes one minute, and from the next minute on the friend can make calls too.

    For each member as the first one to know, how many minutes pass at least until everybody knows?
    """,
    input="First line `n`. Then `n − 1` lines `a b`, one friendship each.", output="`n` numbers on one line: the smallest time when member 1, 2, …, n starts.",
    constraints="1 ≤ n ≤ 200,000",
    samples=["4\n1 2\n1 3\n1 4\n", "5\n1 2\n2 3\n3 4\n4 5\n"],
    tests=["1\n", "2\n2 1\n", "6\n1 2\n1 3\n1 4\n4 5\n5 6\n", "7\n1 2\n1 3\n2 4\n2 5\n3 6\n3 7\n", "8\n1 2\n2 3\n2 4\n2 5\n5 6\n5 7\n5 8\n"],
    gen=gen_e13, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        adj = [[] for _ in range(n + 1)]
        for i in range(1, 2 * n - 1, 2):
            adj[data[i]].append(data[i + 1])
            adj[data[i + 1]].append(data[i])
        parent, order = [0] * (n + 1), [1]
        for v in order:
            for u in adj[v]:
                if u != parent[v]:
                    parent[u] = v
                    order.append(u)
        down = [0] * (n + 1)
        for v in reversed(order):
            times = sorted((down[u] for u in adj[v] if u != parent[v]), reverse=True)
            down[v] = max((t + i for i, t in enumerate(times, 1)), default=0)
        up = [0] * (n + 1)           # time the parent needs for its side without this member
        answer = [0] * (n + 1)
        for v in order:
            sides = [(up[v] if u == parent[v] else down[u], u) for u in adj[v]]
            sides.sort(reverse=True)
            k = len(sides)
            # tail[i]: best value of t + position for i.. when each moves up one place
            tail = [0] * (k + 1)
            for i in range(k - 1, -1, -1):
                tail[i] = max(tail[i + 1], sides[i][0] + i)
            head = 0
            for i, (t, u) in enumerate(sides):
                if u != parent[v]:
                    up[u] = max(head, tail[i + 1])
                head = max(head, t + i + 1)
            answer[v] = head
        print(*answer[1:])

    main()
    """,
    oracle="""
    from itertools import product
    n = int(input())
    near = [[] for _ in range(n)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        near[a - 1].append(b - 1)
        near[b - 1].append(a - 1)
    full = (1 << n) - 1
    out = []
    for s in range(n):
        states, minute = {1 << s}, 0
        while full not in states:
            minute += 1
            after = set()
            for know in states:
                calls = []
                for v in range(n):
                    if know >> v & 1:
                        free = [u for u in near[v] if not know >> u & 1]
                        if free:
                            calls.append(free)
                for pick in product(*calls):
                    m = know
                    for u in pick:
                        m |= 1 << u
                    after.add(m)
            states = after
        out.append(minute)
    print(*out)
    """,
    wrong=[("calls the friends in the order of the list", """
    n = int(input())
    adj = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        adj[a].append(b)
        adj[b].append(a)
    def need(v, p):
        return max((need(u, v) + i for i, u in enumerate((u for u in adj[v] if u != p), 1)), default=0)
    print(*(need(v, 0) for v in range(1, n + 1)))
    """), ("assumes that everybody calls all friends at once", """
    n = int(input())
    adj = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b = map(int, input().split())
        adj[a].append(b)
        adj[b].append(a)
    def need(v, p):
        return max((need(u, v) + 1 for u in adj[v] if u != p), default=0)
    print(*(need(v, 0) for v in range(1, n + 1)))
    """), ("keeps the old call positions after one friend is left out", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n = data[0]
    adj = [[] for _ in range(n + 1)]
    for i in range(1, 2 * n - 1, 2):
        adj[data[i]].append(data[i + 1])
        adj[data[i + 1]].append(data[i])
    parent, order = [0] * (n + 1), [1]
    for v in order:
        for u in adj[v]:
            if u != parent[v]:
                parent[u] = v
                order.append(u)
    down = [0] * (n + 1)
    for v in reversed(order):
        t = sorted((down[u] for u in adj[v] if u != parent[v]), reverse=True)
        down[v] = max((x + i for i, x in enumerate(t, 1)), default=0)
    up, ans = [0] * (n + 1), [0] * (n + 1)
    for v in order:
        s = sorted(((up[v] if u == parent[v] else down[u], u) for u in adj[v]), reverse=True)
        for i, (t, u) in enumerate(s):
            if u != parent[v]:
                up[u] = max((x + j for j, (x, w) in enumerate(s, 1) if w != u), default=0)
        ans[v] = max((x + j for j, (x, w) in enumerate(s, 1)), default=0)
    print(*ans[1:])
    """)],
    hints=[
        "First solve it for one fixed starter. Whom should a member call first: the friend with the smallest or with the largest group behind them?",
        "A starter has two friends. One has nobody else to call. The other still needs 3 minutes for their own group. Order A gives max(1, 2 + 3) = 5, order B gives max(1 + 3, 2) = 4.",
        "If the friends need t₁ ≥ t₂ ≥ … minutes for their own sides, the starter needs the maximum of tᵢ + i. This is a value per *direction* of each friendship.",
        "Fix member 1 at the top. Compute the time for each member's own side from below, then for each member the time their upper friend needs without them.",
        "Leaving out friend number i of the sorted list moves all later friends one place forward. So you need the maximum of tⱼ + j before i and the maximum of tⱼ + j − 1 after i. Both can be prepared in one pass each.",
        "`tail[i] = max(tail[i + 1], t[i] + i)` with positions counted from 0, and `head = max(head, t[i] + i + 1)` while going forward. The value for friend i is `max(head, tail[i + 1])`.",
    ],
    proof="""
    Waiting never helps, so a member who knows the news calls until all friends know it. If the friends' sides need t₁, t₂, …, the friend called in minute i is finished at i + tᵢ. Suppose a friend with a smaller value a is called directly before one with a larger value b, in the minutes i and i + 1. Their finishing times have the maximum b + i + 1. After swapping, the maximum is max(b + i, a + i + 1), which is not larger. So the descending order is optimal. The tree splits into independent sides, so the value of a direction depends only on the directions behind it. The bottom-up pass computes the directions away from member 1. The top-down pass computes the others: for child i the parent uses all other sides, still in descending order, where those behind i move one place forward. Finally the answer for v uses all of its friends.
    """,
    complexity="Sorting the friends of all members costs O(n log n) in total, everything else is linear. Memory O(n).",
    failure="Recomputing the maximum for each left-out friend from scratch. A member with 200,000 friends then costs 4·10¹⁰ steps. The star shape shows it.",
    transfer_q="Each friendship now has its own call length w. Is descending order of t still optimal? If not, which order is, and why?",
)


def gen_e14(rng, i):
    n = rng.randint(1, 10)
    k = rng.randint(1, max(1, n // 2 + 1))
    top = [3, 8, 14][i % 3]
    return (f"{n} {k}\n{' '.join(str(rng.randint(0, 12)) for _ in range(k))}\n{' '.join(str(rng.randint(1, k)) for _ in range(n))}\n"
            f"{' '.join(str(rng.randint(0, top)) for _ in range(n))}\n")


exercise(
    id="B08-E14", slot="checkpoint", title="How long should the festival run?", family="b08-first-hearing-minus-rent", skill="lazy-propagation", level=2120, minutes=50,
    statement="""
    A city can hold a festival on any consecutive days out of the next `n` days, but at least on one day. On day d the band b(d) is in town, and renting the stage costs c(d).

    There are `k` bands. The first time visitors hear band x during the festival, the city earns joy j(x). Hearing the same band again during the festival adds nothing.

    The value of a festival is the joy of all different bands heard, minus the rent of all its days. Find the largest possible value. It may be negative.
    """,
    input="First line `n k`. Second line j(1) … j(k). Third line b(1) … b(n). Fourth line c(1) … c(n).", output="The largest value.",
    constraints="1 ≤ n, k ≤ 200,000, 0 ≤ j, c ≤ 10^9, 1 ≤ b ≤ k",
    samples=["5 2\n5 4\n1 2 1 1 2\n3 1 2 6 1\n", "3 1\n2\n1 1 1\n5 4 7\n"],
    tests=["1 1\n0\n1\n0\n", "1 1\n1000000000\n1\n1000000000\n", "4 4\n1 1 1 1\n1 2 3 4\n0 0 0 0\n", "6 2\n10 1\n1 2 2 2 2 1\n1 1 1 1 1 1\n",
           "6 3\n7 7 7\n1 2 3 1 2 3\n6 5 4 3 2 1\n",
           "600 40\n" + " ".join(str((x * 7919) % 997) for x in range(40)) + "\n" + " ".join(str((d * d + 3 * d) % 40 + 1) for d in range(600)) + "\n" + " ".join(str((d * 31) % 83) for d in range(600)) + "\n"],
    gen=gen_e14, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        joy = [0] + data[2:2 + k]
        band = data[2 + k:2 + k + n]
        rent = data[2 + k + n:]
        # Entry l of the tree: value of the festival from day l to the current day.
        # top[v] = largest entry below v, waiting[v] included, notes of ancestors excluded.
        top, waiting = [0] * (4 * n), [0] * (4 * n)

        def add(v, lo, hi, l, r, x):
            if l <= lo and hi <= r:
                top[v] += x
                waiting[v] += x
                return
            mid = (lo + hi) // 2
            if l <= mid:
                add(2 * v, lo, mid, l, r, x)
            if r > mid:
                add(2 * v + 1, mid + 1, hi, l, r, x)
            top[v] = max(top[2 * v], top[2 * v + 1]) + waiting[v]

        def largest(v, lo, hi, r):
            # largest entry among 0..r
            if hi <= r:
                return top[v]
            mid = (lo + hi) // 2
            best = largest(2 * v, lo, mid, r)
            if r > mid:
                best = max(best, largest(2 * v + 1, mid + 1, hi, r))
            return best + waiting[v]

        last = [-1] * (k + 1)
        answer = None
        for day in range(n):
            b = band[day]
            add(1, 0, n - 1, last[b] + 1, day, joy[b])
            add(1, 0, n - 1, 0, day, -rent[day])
            last[b] = day
            now = largest(1, 0, n - 1, day)
            if answer is None or now > answer:
                answer = now
        print(answer)

    main()
    """,
    oracle="""
    n, k = map(int, input().split())
    joy = list(map(int, input().split()))
    band = list(map(int, input().split()))
    rent = list(map(int, input().split()))
    best = None
    for l in range(n):
        heard, value = set(), 0
        for r in range(l, n):
            if band[r] not in heard:
                heard.add(band[r])
                value += joy[band[r] - 1]
            value -= rent[r]
            best = value if best is None else max(best, value)
    print(best)
    """,
    wrong=[("counts the joy of a band every time", """
    n, k = map(int, input().split())
    joy = list(map(int, input().split()))
    band = list(map(int, input().split()))
    rent = list(map(int, input().split()))
    best, run = None, 0
    for b, c in zip(band, rent):
        run = max(run, 0) + joy[b - 1] - c
        best = run if best is None else max(best, run)
    print(best)
    """), ("allows a festival without any day", """
    n, k = map(int, input().split())
    joy = list(map(int, input().split()))
    band = list(map(int, input().split()))
    rent = list(map(int, input().split()))
    best = 0
    for l in range(n):
        heard, value = set(), 0
        for r in range(l, n):
            if band[r] not in heard:
                heard.add(band[r])
                value += joy[band[r] - 1]
            value -= rent[r]
            best = max(best, value)
    print(best)
    """), ("restarts as soon as the current value is negative", """
    n, k = map(int, input().split())
    joy = list(map(int, input().split()))
    band = list(map(int, input().split()))
    rent = list(map(int, input().split()))
    best, value, heard = None, 0, set()
    for b, c in zip(band, rent):
        if value < 0:
            value, heard = 0, set()
        if b not in heard:
            heard.add(b)
            value += joy[b - 1]
        value -= c
        best = value if best is None else max(best, value)
    print(best)
    """)],
    hints=[
        "A festival is a block of days. There are n²/2 blocks. What does adding one more day at the end change for *all* starting days at once?",
        "Bands 1 2 1 on three days. When day 3 is added, a festival that starts on day 1 has heard band 1 already. One that starts on day 2 or 3 has not.",
        "Fix the last day r. For each first day l keep the value V(l). Moving to r + 1 subtracts the rent from all V(l), and adds the joy only for those l that lie after the previous day of the same band.",
        "Both changes hit a contiguous range of first days, and you need the largest V. Which structure adds to a range and reports a maximum?",
        "For each day r: add j(b) to the positions prev(b) + 1 … r, subtract c(r) from the positions 1 … r, set prev(b) = r, and compare the answer with the largest value among the positions 1 … r.",
        "Ask only for the positions 1 … r. Later positions still hold 0. They stand for festivals that have not started, and they would hide a negative answer.",
    ],
    proof="""
    Claim: after handling day r, V(l) is the value of the festival l … r, for every l ≤ r. It holds before day 1, when no l exists. When day r arrives, position r still holds 0, the value of an empty block ending before r, so treat it like the others. Each block gains day r and pays c(r). The band b(r) is new for the block starting at l exactly when its previous day is before l, that is l > prev. So adding the joy to prev + 1 … r and subtracting the rent from 1 … r keeps the claim. Every festival has a last day r and a first day l ≤ r, so the maximum over all r of the largest V(l) with l ≤ r is the answer.
    """,
    complexity="Two range additions and one maximum per day, so O(n log n) time and O(n + k) memory. Values stay between −2·10¹⁴ and 2·10¹⁴, so use 64 bits.",
    failure="Using the running-maximum trick for ordinary block sums. Dropping early days can make a band *new* again, so the best start for day r + 1 need not be the best start for day r.",
    transfer_q="Hearing a band for the second time now cancels its joy, and later repeats change nothing. Which ranges do you update when a new day arrives?",
    cpp=r"""
    #include <algorithm>
    #include <iostream>
    #include <vector>

    struct Tree {
        int n;
        std::vector<long long> top, waiting;
        explicit Tree(int size) : n(size), top(4 * size), waiting(4 * size) {}

        void add(int l, int r, long long x) { add(1, 0, n - 1, l, r, x); }
        long long largest(int r) const { return largest(1, 0, n - 1, r); }

    private:
        void add(int v, int lo, int hi, int l, int r, long long x) {
            if (l <= lo && hi <= r) {
                top[v] += x;
                waiting[v] += x;
                return;
            }
            const int mid = (lo + hi) / 2;
            if (l <= mid) add(2 * v, lo, mid, l, r, x);
            if (r > mid) add(2 * v + 1, mid + 1, hi, l, r, x);
            top[v] = std::max(top[2 * v], top[2 * v + 1]) + waiting[v];
        }
        long long largest(int v, int lo, int hi, int r) const {
            if (hi <= r) return top[v];
            const int mid = (lo + hi) / 2;
            long long best = largest(2 * v, lo, mid, r);
            if (r > mid) best = std::max(best, largest(2 * v + 1, mid + 1, hi, r));
            return best + waiting[v];
        }
    };

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n, k;
        if (!(std::cin >> n >> k)) return 1;
        std::vector<long long> joy(k + 1), rent(n);
        std::vector<int> band(n), last(k + 1, -1);
        for (int x = 1; x <= k; ++x) std::cin >> joy[x];
        for (int& b : band) std::cin >> b;
        for (long long& c : rent) std::cin >> c;

        Tree tree(n);
        long long answer = -rent[0];
        for (int day = 0; day < n; ++day) {
            const int b = band[day];
            tree.add(last[b] + 1, day, joy[b]);
            tree.add(0, day, -rent[day]);
            last[b] = day;
            answer = std::max(answer, tree.largest(day));
        }
        std::cout << answer << '\n';
    }
    """,
    rust="""
    use std::io::Read;

    struct Tree {
        n: usize,
        top: Vec<i64>,
        waiting: Vec<i64>,
    }

    impl Tree {
        fn new(n: usize) -> Self {
            Tree { n, top: vec![0; 4 * n], waiting: vec![0; 4 * n] }
        }

        fn add(&mut self, l: usize, r: usize, x: i64) {
            self.add_in(1, 0, self.n - 1, l, r, x);
        }

        fn add_in(&mut self, v: usize, lo: usize, hi: usize, l: usize, r: usize, x: i64) {
            if l <= lo && hi <= r {
                self.top[v] += x;
                self.waiting[v] += x;
                return;
            }
            let mid = (lo + hi) / 2;
            if l <= mid {
                self.add_in(2 * v, lo, mid, l, r, x);
            }
            if r > mid {
                self.add_in(2 * v + 1, mid + 1, hi, l, r, x);
            }
            self.top[v] = self.top[2 * v].max(self.top[2 * v + 1]) + self.waiting[v];
        }

        fn largest(&self, v: usize, lo: usize, hi: usize, r: usize) -> i64 {
            if hi <= r {
                return self.top[v];
            }
            let mid = (lo + hi) / 2;
            let mut best = self.largest(2 * v, lo, mid, r);
            if r > mid {
                best = best.max(self.largest(2 * v + 1, mid + 1, hi, r));
            }
            best + self.waiting[v]
        }
    }

    fn main() {
        let mut text = String::new();
        std::io::stdin().read_to_string(&mut text).expect("input");
        let data: Vec<i64> = text.split_ascii_whitespace().map(|t| t.parse().expect("integer")).collect();
        let (n, k) = (data[0] as usize, data[1] as usize);
        let joy = &data[2..2 + k];
        let band = &data[2 + k..2 + k + n];
        let rent = &data[2 + k + n..2 + k + 2 * n];

        let mut tree = Tree::new(n);
        let mut first_open = vec![0usize; k]; // first start day that has not heard this band yet
        let mut answer = i64::MIN;
        for day in 0..n {
            let b = band[day] as usize - 1;
            tree.add(first_open[b], day, joy[b]);
            tree.add(0, day, -rent[day]);
            first_open[b] = day + 1;
            answer = answer.max(tree.largest(1, 0, n - 1, day));
        }
        println!("{answer}");
    }
    """,
)


def gen_e15(rng, i):
    n, k = rng.randint(2, 5), rng.randint(1, 3)
    rows = [" ".join("0" if a == b else str(rng.randint(1, 12)) for b in range(n + 1)) for a in range(n + 1)]
    return f"{n} {k}\n" + "\n".join(rows) + "\n"


exercise(
    id="B08-E15", slot="checkpoint", title="Everything before the ice melts", family="b08-vans-earliest-last-stop", skill="bitmask-dp", level=2140, minutes=50,
    statement="""
    An ice factory has `k` vans and `n` customers. All vans leave the factory at the same moment. Each customer must be visited by exactly one van. A van drives directly from stop to stop in the order you choose, and it does not have to come back. A van may also stay at home.

    The driving times are given for every ordered pair of places. One-way streets make them different in the two directions, and a detour over another place may be shorter than the direct way. Vans still always drive directly. Unloading takes no time.

    How early can the last customer be served?
    """,
    input="First line `n k`. Then `n + 1` lines with `n + 1` numbers each: the driving time from place i to place j. Place 0 is the factory, places 1 to n are the customers.",
    output="The earliest possible time at which all customers are served.",
    constraints="1 ≤ n ≤ 12, 1 ≤ k ≤ 5, times from 1 to 10^6, 0 on the diagonal",
    samples=["3 2\n0 4 9 5\n4 0 3 8\n9 3 0 2\n5 8 2 0\n", "2 1\n0 5 7\n1 0 9\n1 1 0\n"],
    tests=["1 5\n0 7\n1 0\n", "3 3\n0 5 6 7\n1 0 1 1\n1 1 0 1\n1 1 1 0\n", "4 2\n0 1 10 10 10\n9 0 1 9 9\n9 9 0 1 9\n9 9 9 0 1\n9 9 9 9 0\n",
           "4 1\n0 1 2 3 4\n5 0 6 7 8\n9 1 0 2 3\n4 5 6 0 7\n8 9 1 2 0\n", "4 4\n0 1 1 1 1000000\n1 0 1 1 1\n1 1 0 1 1\n1 1 1 0 1\n1 1 1 1 0\n"],
    gen=gen_e15, n=14,
    solution="""
    def main():
        n, k = map(int, input().split())
        time = [list(map(int, input().split())) for _ in range(n + 1)]
        INF = 10 ** 18
        full = 1 << n
        ends = [[INF] * n for _ in range(full)]       # one van serves the set and ends here
        for v in range(n):
            ends[1 << v][v] = time[0][v + 1]
        alone = [INF] * full                          # one van serves the set
        alone[0] = 0
        for s in range(1, full):
            row = ends[s]
            alone[s] = min(row)
            for v in range(n):
                if row[v] < INF:
                    way = time[v + 1]
                    for u in range(n):
                        if not s >> u & 1:
                            t = row[v] + way[u + 1]
                            if t < ends[s | 1 << u][u]:
                                ends[s | 1 << u][u] = t
        best = alone[:]
        for _ in range(k - 1):
            better = best[:]
            for s in range(1, full):
                low = s & -s
                rest = s ^ low
                part = rest
                while True:                           # the new van serves `part` and the lowest customer
                    mine = alone[part | low]
                    if mine < better[s]:
                        others = best[rest ^ part]
                        better[s] = min(better[s], mine if mine > others else others)
                    if part == 0:
                        break
                    part = (part - 1) & rest
            best = better
        print(best[full - 1])

    main()
    """,
    oracle="""
    from itertools import permutations, product
    n, k = map(int, input().split())
    t = [list(map(int, input().split())) for _ in range(n + 1)]
    def van(stops):
        return min(sum(t[a][b] for a, b in zip((0,) + p, p)) for p in permutations(stops))
    best = None
    for who in product(range(k), repeat=n):
        last = max(van([c + 1 for c in range(n) if who[c] == v]) for v in range(k))
        best = last if best is None else min(best, last)
    print(best)
    """,
    wrong=[("splits the best single tour into equal pieces", """
    from itertools import permutations
    n, k = map(int, input().split())
    t = [list(map(int, input().split())) for _ in range(n + 1)]
    tour = min(permutations(range(1, n + 1)), key=lambda p: sum(t[a][b] for a, b in zip((0,) + p, p)))
    size = -(-n // k)
    worst = 0
    for i in range(0, n, size):
        p = tour[i:i + size]
        worst = max(worst, sum(t[a][b] for a, b in zip((0,) + p, p)))
    print(worst)
    """), ("gives each customer to the van that arrives there first", """
    n, k = map(int, input().split())
    t = [list(map(int, input().split())) for _ in range(n + 1)]
    vans = [(0, 0)] * k
    open_ = set(range(1, n + 1))
    while open_:
        c, i, u = min((clock + t[at][u], i, u) for i, (clock, at) in enumerate(vans) for u in open_)
        vans[i] = (c, u)
        open_.discard(u)
    print(max(c for c, _ in vans))
    """), ("adds the times of the vans instead of taking the latest", """
    from itertools import permutations, product
    n, k = map(int, input().split())
    t = [list(map(int, input().split())) for _ in range(n + 1)]
    def van(stops):
        return min(sum(t[a][b] for a, b in zip((0,) + p, p)) for p in permutations(stops))
    print(min(sum(van([c + 1 for c in range(n) if w[c] == v]) for v in range(k)) for w in product(range(k), repeat=n)))
    """)],
    hints=[
        "Two decisions are mixed here: which van serves which customers, and in which order each van drives. Can you separate them?",
        "First forget that there are several vans. For each group of customers, how early can one van finish exactly this group?",
        "The time of one van depends on its group only. So compute it once per group. For k vans, take away the group of the last van and look at what remains.",
        "Two tables over sets: `alone[s]` from the order problem with the last stop in the state, and `best[s]` for the vans handled so far. The empty group takes time 0.",
        "For each further van and each set s: try every part of s for this van. The time is max(alone[part], best[s without part]). Going through all parts of all sets costs 3ⁿ.",
        "`part = (part - 1) & rest` runs through all subsets of `rest`. Let the new van always serve the lowest customer of s, so that equal divisions are not tried twice.",
    ],
    proof="""
    `ends[s][v]` is the earliest time at which one van has served s and stands at v. Removing the last stop leaves a plan for a smaller set, which can be replaced by the earliest one, so the forward loop is correct. A plan for j vans on a set s gives some van the lowest customer of s, together with a part P. That van needs at least `alone[P + low]`, the other j − 1 vans need at least the best value for the rest, and both bounds can be reached at the same time, because the vans do not influence each other. The finish is the larger of the two. Trying every P therefore gives the optimum. A van that stays at home is covered because `better` starts as a copy of `best`.
    """,
    complexity="O(2ⁿ·n²) for the single tours and O(k·3ⁿ) for the division: 590,000 steps and at most 4 · 531,441 ≈ 2.1 million for n = 12, k = 5. Memory O(2ⁿ·n).",
    failure="Optimising the total driving time and dividing it afterwards. The latest van decides, so a longer total with a fairer division can be better.",
    transfer_q="The vans now have different speeds. Which step uses that all vans are equal, and how does the cost change?",
)


def gen_e16(rng, i):
    n = rng.randint(2, 7)
    span, side = [10, 16, 24][i % 3], [3, 5, 6][i % 3]
    rows = []
    for _ in range(n):
        s = rng.randint(0, span)
        rows.append(f"{s} {s + rng.randint(1, 4)} {rng.randint(0, side)} {rng.randint(0, side)}\n")
    return f"{n}\n" + "".join(rows)


exercise(
    id="B08-E16", slot="checkpoint", title="Not enough camera crews", family="b08-fewest-crews-on-grid", skill="bipartite-matching", level=2110, minutes=45,
    statement="""
    A TV station wants to film `n` events in a city with straight streets. Event i lasts from minute `s` to minute `e` and takes place at the crossing (x, y). A crew must be there for the whole event.

    A crew needs one minute per block, so |x₁ − x₂| + |y₁ − y₂| minutes from one crossing to another. It can start driving the moment an event ends, and it may arrive exactly when the next event starts. Crews can begin their day anywhere.

    How many crews does the station need at least?
    """,
    input="First line `n`. Then `n` lines `s e x y`.", output="The smallest number of crews.",
    constraints="1 ≤ n ≤ 400, 0 ≤ s < e ≤ 10^6, 0 ≤ x, y ≤ 10^6",
    samples=["4\n0 2 0 0\n1 3 4 0\n5 6 2 0\n6 8 1 1\n", "2\n0 5 0 0\n6 7 1 1\n"],
    tests=["1\n0 1 5 5\n", "2\n0 5 0 0\n7 8 1 1\n", "3\n0 1 0 0\n0 1 0 0\n0 1 0 0\n", "3\n0 1 0 0\n1 2 0 0\n2 3 0 0\n",
           "5\n0 1 0 0\n0 1 3 0\n3 4 2 0\n4 5 0 0\n9 10 9 9\n", "4\n0 1 0 0\n0 1 2 0\n2 3 1 0\n3 4 4 0\n", "4\n0 3 1 1\n0 3 1 0\n4 5 1 1\n4 6 2 0\n",
           "4\n6 7 1 3\n1 4 2 3\n1 2 3 0\n5 8 3 3\n", "4\n2 3 5 0\n1 2 1 4\n3 5 5 0\n7 9 3 3\n"],
    gen=gen_e16, n=14,
    solution="""
    def main():
        n = int(input())
        events = sorted(tuple(map(int, input().split())) for _ in range(n))
        after = [[j for j in range(n) if e + abs(x - events[j][2]) + abs(y - events[j][3]) <= events[j][0]]
                 for s, e, x, y in events]
        before = [-1] * n              # before[j]: the event that the same crew films directly before j
        following = [-1] * n

        def extend(start):
            came = {}
            queue = [start]
            for i in queue:
                for j in after[i]:
                    if j in came:
                        continue
                    came[j] = i
                    if before[j] >= 0:
                        queue.append(before[j])
                        continue
                    while j >= 0:
                        i = came[j]
                        before[j] = i
                        following[i], j = j, following[i]
                    return True
            return False

        print(n - sum(extend(i) for i in range(n)))

    main()
    """,
    oracle="""
    n = int(input())
    ev = sorted(tuple(map(int, input().split())) for _ in range(n))
    best = n
    def go(i, crews):
        global best
        if len(crews) >= best:
            return
        if i == n:
            best = len(crews)
            return
        s, e, x, y = ev[i]
        for c, (a, b, p, q) in enumerate(crews):
            if b + abs(p - x) + abs(q - y) <= s:
                go(i + 1, crews[:c] + [ev[i]] + crews[c + 1:])
        go(i + 1, crews + [ev[i]])
    go(0, [])
    print(best)
    """,
    wrong=[("sends the crew that becomes free last but still arrives in time", """
    n = int(input())
    ev = sorted(tuple(map(int, input().split())) for _ in range(n))
    crews = []
    for s, e, x, y in ev:
        ok = [c for c in crews if c[1] + abs(c[2] - x) + abs(c[3] - y) <= s]
        if ok:
            crews.remove(max(ok, key=lambda c: c[1]))
        crews.append((s, e, x, y))
    print(len(crews))
    """), ("sends the nearest crew that arrives in time", """
    n = int(input())
    ev = sorted(tuple(map(int, input().split())) for _ in range(n))
    crews = []
    for s, e, x, y in ev:
        ok = [c for c in crews if c[1] + abs(c[2] - x) + abs(c[3] - y) <= s]
        if ok:
            crews.remove(min(ok, key=lambda c: abs(c[2] - x) + abs(c[3] - y)))
        crews.append((s, e, x, y))
    print(len(crews))
    """), ("counts the events that run at the same time", """
    n = int(input())
    ev = [tuple(map(int, input().split())) for _ in range(n)]
    print(max(sum(s <= t < e for s, e, _, _ in ev) for t in {v[0] for v in ev}))
    """)],
    hints=[
        "At the start imagine one crew per event. When do you save a crew?",
        "In the first sample, event 1 can be followed by event 3 or by event 4. Event 2 can only be followed by event 3. How many crews do you save, and with which choice?",
        "Each time an event is directly followed by another one with the same crew, one crew is saved. An event has at most one direct successor and at most one direct predecessor.",
        "So you look for as many pairs (event, next event) as possible, with each event used at most once as the first and at most once as the second. Which structure has these two sides?",
        "Build for each event the list of events that can follow. Try to give every event a successor. If the successor is taken, let its current predecessor look for another one. The answer is n minus the number of pairs.",
        "The list is `after[i] = [j … if e_i + distance ≤ s_j]`. Because s < e, an event can never follow itself, and the chains cannot form a circle.",
    ],
    proof="""
    A plan splits the events into chains, one per crew. A plan with c crews has n − c pairs of consecutive events, and each event occurs at most once as the first and once as the second part of a pair. In the other direction, take any set of allowed pairs with that property. Following the pairs gives chains. No circle is possible, because the starting time strictly grows along a pair (s < e ≤ s of the next). So the set describes a plan with n minus the number of pairs crews. The fewest crews therefore correspond to the most pairs, which is a largest matching between “events as first” and “events as second”. The search for alternating chains finds it, by Berge's theorem.
    """,
    complexity="Up to n²/2 = 80,000 allowed pairs and n searches, so at most 3.2·10⁷ steps for n = 400, and far fewer in practice. Memory O(n²).",
    failure="Assigning crews event by event. The choice for an early event can take away the only crew that reaches a later one, and the plain rule never corrects it.",
    transfer_q="Every crew must now also start and end the day at the studio at (0, 0) between minute 0 and minute T. Does that change the pairs, the events that are possible at all, or both?",
)

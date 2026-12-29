from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def forest_ops(rng, n, q, top):
    """Legal random operations for B12-E01: lay, remove, reload, ask."""
    group = list(range(n + 1))
    edges, rows = [], []

    def regroup():
        for v in range(1, n + 1):
            group[v] = v
        for a, b in edges:
            x, y = group[a], group[b]
            for v in range(1, n + 1):
                if group[v] == x:
                    group[v] = y
    while len(rows) < q:
        kind = rng.choice([1, 1, 2, 3, 4, 4, 4])
        u, v = rng.randint(1, n), rng.randint(1, n)
        if kind == 1:
            if group[u] == group[v]:
                kind = 4
            else:
                edges.append((u, v))
                x, y = group[u], group[v]
                for w in range(1, n + 1):
                    if group[w] == x:
                        group[w] = y
        if kind == 2:
            if not edges:
                continue
            u, v = edges.pop(rng.randrange(len(edges)))
            if rng.random() < 0.5:
                u, v = v, u
            regroup()
        rows.append(f"3 {u} {rng.randint(1, top)}\n" if kind == 3 else f"{kind} {u} {v}\n")
    loads = " ".join(str(rng.randint(1, top)) for _ in range(n))
    return f"{n} {q}\n{loads}\n" + "".join(rows)


def gen_e01(rng, i):
    if i < 10:
        return forest_ops(rng, rng.randint(2, 7), rng.randint(6, 16), [5, 9, 50][i % 3])
    if i == 10:
        return forest_ops(rng, 60, 400, 10 ** 9)
    n = 40
    rows = [f"1 {v} {v + 1}\n" for v in range(1, n)]
    for _ in range(160):
        u, v = rng.randint(1, n), rng.randint(1, n)
        rows.append(f"3 {u} {rng.randint(1, 99)}\n4 {rng.randint(1, 5)} {rng.randint(n - 5, n)}\n4 {u} {v}\n")
    return f"{n} {n - 1 + 480}\n{' '.join(['50'] * n)}\n" + "".join(rows)


E01 = r"""
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    load = [0] + [int(x) for x in data[2:2 + n]]
    best = load[:]
    up = [0] * (n + 1)
    left = [0] * (n + 1)
    right = [0] * (n + 1)
    flip = [False] * (n + 1)

    def pull(x):
        best[x] = max(load[x], best[left[x]], best[right[x]])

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
        pull(p)
        pull(x)

    def splay(x):
        chain = [x]
        while not is_top(chain[-1]):
            chain.append(up[chain[-1]])
        for y in reversed(chain):
            push(y)
        while not is_top(x):
            p = up[x]
            if not is_top(p):
                g = up[p]
                rotate(p if (left[g] == p) == (left[p] == x) else x)
            rotate(x)

    def access(x):
        last, y = 0, x
        while y:
            splay(y)
            right[y] = last
            pull(y)
            last, y = y, up[y]
        splay(x)

    def make_root(x):
        access(x)
        flip[x] = not flip[x]

    out = []
    at = 2 + n
    for _ in range(q):
        kind, a, b = int(data[at]), int(data[at + 1]), int(data[at + 2])
        at += 3
        if kind == 1:
            make_root(a)
            up[a] = b
        elif kind == 2:
            make_root(a)
            access(b)
            left[b] = 0
            up[a] = 0
            pull(b)
        elif kind == 3:
            access(a)
            load[a] = b
            pull(a)
        else:
            make_root(a)
            access(b)
            out.append(best[b] if a == b or up[a] else -1)
    print("\n".join(map(str, out)))

main()
"""

exercise(
    id="B12-E01", slot="guided", title="Cables between mountain huts", family="b12-cable-forest-path", skill="dynamic-forests", level=2800, minutes=80,
    statement="""
    Mountain huts are joined by supply cables. At every moment there is at most one route between two huts, because the crew never lays a cable that would close a loop. Hut `i` draws a load `w_i`.

    Four things happen during the season. `1 u v` lays a cable between two huts that are not connected yet. `2 u v` removes the cable that runs directly between `u` and `v`. `3 u x` sets the load of hut `u` to `x`. `4 u v` asks for the largest load among all huts on the route from `u` to `v`, both ends included.
    """,
    input="First line `n` and `q`. Second line `w_1 … w_n`. Then `q` lines in the format above. At the start there are no cables.",
    output="For each line of type 4, the largest load on the route, or `-1` if there is no route.",
    constraints="1 ≤ n ≤ 10^5, 1 ≤ q ≤ 2·10^5, 1 ≤ w_i, x ≤ 10^9. Lines of type 1 and 2 are always legal. For type 4, u = v is allowed. At least one line has type 4.",
    samples=["5 9\n4 9 2 7 1\n1 1 2\n1 2 3\n4 1 3\n1 3 5\n2 2 3\n4 1 5\n1 1 5\n3 1 3\n4 3 1\n"],
    tests=["1 2\n5\n4 1 1\n3 1 8\n", "2 5\n3 8\n4 1 2\n1 2 1\n4 1 2\n2 1 2\n4 2 1\n",
           "4 8\n1 2 3 4\n1 1 2\n1 2 3\n1 3 4\n4 4 1\n3 4 1\n4 1 4\n2 3 2\n4 1 4\n",
           "6 12\n6 5 4 3 2 1\n1 6 5\n1 5 4\n1 4 3\n4 6 3\n1 1 3\n4 6 1\n2 4 5\n4 6 1\n1 6 1\n4 5 4\n3 1 1\n4 5 4\n"],
    gen=gen_e01, n=12,
    solution=E01,
    oracle=r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    load = [0] + data[2:2 + n]
    near = [set() for _ in range(n + 1)]
    for j in range(2 + n, 2 + n + 3 * q, 3):
        kind, a, b = data[j:j + 3]
        if kind == 1:
            near[a].add(b); near[b].add(a)
        elif kind == 2:
            near[a].remove(b); near[b].remove(a)
        elif kind == 3:
            load[a] = b
        else:
            seen = {a: load[a]}
            queue = [a]
            for v in queue:
                for w in near[v]:
                    if w not in seen:
                        seen[w] = max(seen[v], load[w])
                        queue.append(w)
            print(seen.get(b, -1))
    """,
    wrong=[("forgets that turning the tree round reverses the order inside a path", swap(E01, "flip[x] = not flip[x]", "pass")),
           ("changes a load without bringing the hut to the top first", swap(E01, "access(a)\n            load[a] = b", "load[a] = b")),
           ("says connected whenever a cable was ever laid", r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    load = [0] + data[2:2 + n]
    near = [set() for _ in range(n + 1)]
    for j in range(2 + n, 2 + n + 3 * q, 3):
        kind, a, b = data[j:j + 3]
        if kind == 1:
            near[a].add(b); near[b].add(a)
        elif kind == 3:
            load[a] = b
        elif kind == 4:
            seen = {a: load[a]}
            queue = [a]
            for v in queue:
                for w in near[v]:
                    if w not in seen:
                        seen[w] = max(seen[v], load[w])
                        queue.append(w)
            print(seen.get(b, -1))
    """)],
    hints=[
        "The network is a forest at every moment. You need one route at a time, and the forest changes between questions. What would a search from u cost on a long chain of huts?",
        "Take the chain 1–2–3–4 and ask for 4 to 1. If the whole route were stored as one balanced search tree ordered along the route, the answer would be the maximum kept in its root.",
        "Every hut marks at most one downward cable as preferred. Preferred cables form vertical chains. Each chain is one search tree ordered by depth, and the root of that search tree remembers the hut above the chain.",
        "Use splay trees for the chains. They can be cut and joined at any depth, and each node keeps the maximum of its own part. A reversal flag on a node lets you turn a chain upside down in one step.",
        "access(x): go upwards from x; splay the current hut, replace its deeper part by the chain you came from, move to the hut above. make_root(x): access(x), then reverse. Ask(u, v): make_root(u), access(v), read the maximum stored at v.",
        "The heart is `while y: splay(y); right[y] = last; pull(y); last, y = y, up[y]`. After make_root(u) and access(v), the huts are connected exactly when `u == v` or `up[u]` is not 0.",
    ],
    proof="""
    **What the structure represents.** Invariant: the search trees partition the huts into vertical chains of a rooted version of the forest, in-order equals increasing depth, and the root of each search tree points to the parent of its shallowest hut. A rotation keeps the in-order. In access, replacing the right part of y by the chain below keeps every chain vertical. So after access(v) the search tree of v holds exactly the huts from the tree's root to v, and after make_root(u) that is the route from u to v. Its stored maximum is the answer. Reversing the root chain changes only which end is the root, so make_root is legal. If u and v are not connected, access(v) never touches u, and u stays the top of a search tree without a parent. If they are connected and different, u lies below v in one search tree and has a parent.

    **Cost.** Let s(x) be the number of huts in the search tree below x, including all search trees that hang below it by path pointers, and let r(x) = log₂ s(x). Use the potential 2·Σ r(x). The usual splay lemma holds for any fixed positive weights, so one splay of x to the top t costs at most 3(r(t) − r(x)) + 1 rotations in amortized terms. In one access, the next hut y has s(y) ≥ s(previous top), so the k splays telescope to at most 3·log₂ n + k. After the loop x sits at depth k − 1, because each new top took the previous one as its right child. The last splay therefore performs k − 1 rotations, and the second half of the potential pays for them. So an access costs O(log n) amortized. Laying a cable raises only r(b) after b is at the top, by at most log₂ n.
    """,
    complexity="O((n + q) log n) amortized time and O(n) memory. A single operation can cost O(n), but a sequence cannot.",
    failure="Treating the splay root as the tree root. The search tree is ordered by depth, so its root is just some hut on the route. The real root is the leftmost node, after the reversal flags have been pushed down.",
    transfer_q="All events are known in advance and no answer is needed before the last one. Which of the earlier techniques replaces this structure, and what does it cost?",
    cpp=r"""
    #include <algorithm>
    #include <cstdio>
    #include <utility>
    #include <vector>

    struct Forest {
        std::vector<int> load, best, up, left, right;
        std::vector<char> flip;
        explicit Forest(int n) : load(n + 1), best(n + 1), up(n + 1), left(n + 1), right(n + 1), flip(n + 1) {}

        void pull(int x) { best[x] = std::max({load[x], best[left[x]], best[right[x]]}); }
        void push(int x) {
            if (!flip[x]) return;
            std::swap(left[x], right[x]);
            flip[left[x]] ^= 1;
            flip[right[x]] ^= 1;
            flip[x] = 0;
        }
        bool is_top(int x) const {
            int p = up[x];
            return p == 0 || (left[p] != x && right[p] != x);
        }
        void rotate(int x) {
            int p = up[x], g = up[p], b;
            if (!is_top(p)) (left[g] == p ? left[g] : right[g]) = x;
            if (left[p] == x) {
                b = right[x];
                left[p] = b;
                right[x] = p;
            } else {
                b = left[x];
                right[p] = b;
                left[x] = p;
            }
            if (b) up[b] = p;
            up[p] = x;
            up[x] = g;
            pull(p);
            pull(x);
        }
        void splay(int x) {
            static std::vector<int> chain;
            chain.assign(1, x);
            while (!is_top(chain.back())) chain.push_back(up[chain.back()]);
            for (auto it = chain.rbegin(); it != chain.rend(); ++it) push(*it);
            while (!is_top(x)) {
                int p = up[x];
                if (!is_top(p)) rotate((left[up[p]] == p) == (left[p] == x) ? p : x);
                rotate(x);
            }
        }
        void access(int x) {
            for (int last = 0, y = x; y; last = y, y = up[y]) {
                splay(y);
                right[y] = last;
                pull(y);
            }
            splay(x);
        }
        void make_root(int x) {
            access(x);
            flip[x] ^= 1;
        }
    };

    int main() {
        int n, q;
        if (std::scanf("%d %d", &n, &q) != 2) return 1;
        Forest f(n);
        for (int i = 1; i <= n; ++i) {
            if (std::scanf("%d", &f.load[i]) != 1) return 1;
            f.best[i] = f.load[i];
        }
        while (q--) {
            int kind, a, b;
            if (std::scanf("%d %d %d", &kind, &a, &b) != 3) return 1;
            if (kind == 1) {
                f.make_root(a);
                f.up[a] = b;
            } else if (kind == 2) {
                f.make_root(a);
                f.access(b);
                f.left[b] = 0;
                f.up[a] = 0;
                f.pull(b);
            } else if (kind == 3) {
                f.access(a);
                f.load[a] = b;
                f.pull(a);
            } else {
                f.make_root(a);
                f.access(b);
                std::printf("%d\n", a == b || f.up[a] ? f.best[b] : -1);
            }
        }
    }
    """,
    rust=r"""
    use std::io::{self, Read, Write};

    struct Forest {
        load: Vec<i32>,
        best: Vec<i32>,
        up: Vec<usize>,
        kid: Vec<[usize; 2]>,
        flip: Vec<bool>,
        chain: Vec<usize>,
    }

    impl Forest {
        fn new(load: Vec<i32>) -> Self {
            let n = load.len();
            Forest { best: load.clone(), load, up: vec![0; n], kid: vec![[0, 0]; n], flip: vec![false; n], chain: Vec::new() }
        }
        fn pull(&mut self, x: usize) {
            let [a, b] = self.kid[x];
            self.best[x] = self.load[x].max(self.best[a]).max(self.best[b]);
        }
        fn push(&mut self, x: usize) {
            if self.flip[x] {
                self.kid[x].swap(0, 1);
                let [a, b] = self.kid[x];
                self.flip[a] = !self.flip[a];
                self.flip[b] = !self.flip[b];
                self.flip[x] = false;
            }
        }
        fn is_top(&self, x: usize) -> bool {
            let p = self.up[x];
            p == 0 || !self.kid[p].contains(&x)
        }
        fn side(&self, x: usize) -> usize {
            usize::from(self.kid[self.up[x]][1] == x)
        }
        fn rotate(&mut self, x: usize) {
            let p = self.up[x];
            let g = self.up[p];
            let d = self.side(x);
            if !self.is_top(p) {
                let e = self.side(p);
                self.kid[g][e] = x;
            }
            let b = self.kid[x][1 - d];
            self.kid[p][d] = b;
            self.kid[x][1 - d] = p;
            if b != 0 {
                self.up[b] = p;
            }
            self.up[p] = x;
            self.up[x] = g;
            self.pull(p);
            self.pull(x);
        }
        fn splay(&mut self, x: usize) {
            self.chain.clear();
            let mut y = x;
            self.chain.push(y);
            while !self.is_top(y) {
                y = self.up[y];
                self.chain.push(y);
            }
            while let Some(y) = self.chain.pop() {
                self.push(y);
            }
            while !self.is_top(x) {
                let p = self.up[x];
                if !self.is_top(p) {
                    let first = if self.side(p) == self.side(x) { p } else { x };
                    self.rotate(first);
                }
                self.rotate(x);
            }
        }
        fn access(&mut self, x: usize) {
            let (mut last, mut y) = (0, x);
            while y != 0 {
                self.splay(y);
                self.kid[y][1] = last;
                self.pull(y);
                last = y;
                y = self.up[y];
            }
            self.splay(x);
        }
        fn make_root(&mut self, x: usize) {
            self.access(x);
            self.flip[x] = !self.flip[x];
        }
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut it = text.split_ascii_whitespace().map(|t| t.parse::<i32>().expect("integer"));
        let mut next = || it.next().expect("number");
        let n = next() as usize;
        let q = next();
        let mut load = vec![0];
        load.extend((0..n).map(|_| next()));
        let mut f = Forest::new(load);
        let mut out = String::new();
        for _ in 0..q {
            let (kind, a, b) = (next(), next() as usize, next());
            match kind {
                1 => {
                    f.make_root(a);
                    f.up[a] = b as usize;
                }
                2 => {
                    let b = b as usize;
                    f.make_root(a);
                    f.access(b);
                    f.kid[b][0] = 0;
                    f.up[a] = 0;
                    f.pull(b);
                }
                3 => {
                    f.access(a);
                    f.load[a] = b;
                    f.pull(a);
                }
                _ => {
                    let b = b as usize;
                    f.make_root(a);
                    f.access(b);
                    let answer = if a == b || f.up[a] != 0 { f.best[b] } else { -1 };
                    out.push_str(&format!("{answer}\n"));
                }
            }
        }
        io::stdout().write_all(out.as_bytes()).expect("output");
    }
    """,
)


def gen_e02(rng, i):
    n = rng.randint(1, 9) if i < 11 else 60
    k = rng.randint(1, n)
    span = [3, 9, 30][i % 3]
    return f"{n} {k}\n{' '.join(str(rng.randint(-span, span)) for _ in range(n))}\n"


E02 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, k = data[0], data[1]
    e = data[2:2 + n]

    def relaxed(fee):
        # best (total - fee * runs), and the fewest runs that reach it
        off_v, off_c = 0, 0
        on_v, on_c = -(1 << 62), 0
        for x in e:
            if off_v - fee > on_v or (off_v - fee == on_v and off_c + 1 < on_c):
                on_v, on_c = off_v - fee, off_c + 1
            on_v += x
            if on_v > off_v or (on_v == off_v and on_c < off_c):
                off_v, off_c = on_v, on_c
        return off_v, off_c

    low, high = min(e) - 1, sum(x for x in e if x > 0) + 1
    if low > -1:
        low = -1
    while low < high:
        fee = (low + high) // 2
        if relaxed(fee)[1] <= k:
            high = fee
        else:
            low = fee + 1
    print(relaxed(low)[0] + low * k)

main()
"""

exercise(
    id="B12-E02", slot="guided", title="Exactly k pump runs", family="b12-exact-k-bursts", skill="lagrangian-dp", level=2810, minutes=60,
    statement="""
    A pump station knows the profit of every hour of the next `n` hours. A profit can be negative when power is expensive. The operator must plan **exactly** `k` runs. A run is a block of one or more consecutive hours. Two runs never share an hour, but one run may start in the hour right after another one ends.

    Find the largest total profit of the hours in which the pump runs.
    """,
    input="First line `n` and `k`. Second line the profits `e_1 … e_n`.",
    output="The largest total profit.",
    constraints="1 ≤ k ≤ n ≤ 2·10^5, −10^9 ≤ e_i ≤ 10^9",
    samples=["7 2\n3 -1 4 -9 2 6 -5\n", "4 4\n-3 5 -2 1\n"],
    tests=["1 1\n-7\n", "3 1\n-4 -2 -9\n", "5 3\n2 2 2 2 2\n", "6 2\n-1 -1 -1 -1 -1 -1\n", "5 2\n0 0 0 0 0\n",
           "8 3\n5 -1 5 -1 5 -1 5 -1\n", "4 3\n1000000000 -1000000000 1000000000 -1000000000\n"],
    gen=gen_e02, n=13,
    solution=E02,
    oracle=r"""
    n, k = map(int, input().split())
    e = list(map(int, input().split()))
    BAD = -10 ** 30
    idle = [0] + [BAD] * k
    busy = [BAD] * (k + 1)
    for x in e:
        nb = [BAD] + [max(busy[j], idle[j - 1]) + x for j in range(1, k + 1)]
        idle = [max(idle[j], nb[j]) for j in range(k + 1)]
        busy = nb
    print(idle[k])
    """,
    wrong=[("gives back the fee for the runs it happened to use, not for k runs",
            swap(E02, "print(relaxed(low)[0] + low * k)", "v, c = relaxed(low)\n    print(v + low * c)")),
           ("never lets the fee go below zero, so it cannot be forced to add bad runs",
            swap(E02, "low, high = min(e) - 1,", "low, high = 0,").replace("if low > -1:\n        low = -1", "pass")),
           ("takes the best block k times and never changes its mind", r"""
    n, k = map(int, input().split())
    e = list(map(int, input().split()))
    free = [True] * n
    total = 0
    for _ in range(k):
        best = None
        for i in range(n):
            s = 0
            for j in range(i, n):
                if not free[j]:
                    break
                s += e[j]
                if best is None or s > best[0]:
                    best = (s, i, j)
        if best is None:
            break
        total += best[0]
        for t in range(best[1], best[2] + 1):
            free[t] = False
    print(total)
    """)],
    hints=[
        "The word *exactly* makes this hard. Without it, how would you find the best plan with any number of runs in one pass?",
        "For profits 3 −1 4 −9 2 6 −5 the best totals for 1, 2, 3 runs are 8, 14, 15. The gains are 8, 6, 1. Compute one more value and look at how the gains behave.",
        "Let f(k) be the best total with exactly k runs. The gains f(k+1) − f(k) never increase. So a fixed fee per run makes some number of runs optimal, and a larger fee makes that number smaller or equal.",
        "Search for the fee. For one fee a single pass with two states is enough: the pump is off, or it is on. Each state keeps the best value and the fewest runs that reach it.",
        "Find the smallest integer fee for which the fewest optimal runs are at most k. The answer is the relaxed value for this fee plus fee · k. The fee must be allowed to be negative.",
        "Inside the pass: `on = max(on, off - fee) + x`, then `off = max(off, on)`, both with run counters. After the search print `value + fee * k`, not `value + fee * runs`.",
    ],
    proof="""
    **Lemma (gains never increase).** f(k−1) + f(k+1) ≤ 2·f(k) for 1 ≤ k < n. Take an optimal plan A with k−1 runs and an optimal plan B with k+1 runs. Walk through time and let each plan toggle its state at every start and every end of a run. At one moment, an end comes before a start. Let D be the number of toggles of B so far minus the number of toggles of A so far. D begins at 0, finishes at 2(k+1) − 2(k−1) = 4, and changes by −1, 0 or +1 at each step, so at some moment D = 2. An even D means both plans are in the same state, both on or both off. Swap everything after this moment. Both results are legal plans. The first has 2(k−1) + 2 toggles, which is k runs, and the second has 2(k+1) − 2 toggles, also k runs. The total profit of both together has not changed, so 2·f(k) ≥ f(k−1) + f(k+1).

    **Consequence.** For an integer fee t, the maximisers of f(j) − t·j are all j between a = number of gains > t and b = number of gains ≥ t. The gains are integers, so b for fee t equals a for fee t − 1. The smallest t with a ≤ k therefore has a ≤ k ≤ b, so k is itself a maximiser and f(k) = (relaxed value) + t·k. All gains lie between min(e) or 0 and the sum of the positive profits: the last gain is f(n) − f(n−1) = min(0, min(e)), because n−1 runs either join two neighbours or leave out one hour. So the search range is wide enough.
    """,
    complexity="O(n log R) time, where R ≤ 2·10^14 + 10^9 is the range of the fee, so about 48 passes. O(1) memory beyond the input.",
    failure="Returning value + fee · runs. When several run counts are optimal for the final fee, the counter shows one of them, not k. The fee must be paid back exactly k times.",
    transfer_q="Runs must now be separated by at least one idle hour. Which step of the swap argument has to be checked again, and does it survive?",
)


def gen_e03(rng, i):
    n = rng.randint(1, 4) if i < 9 else 7
    top = [3, 10 ** 9 + 6, 1][i % 3]
    row = lambda: " ".join(str(rng.randint(0, top)) for _ in range(1 << n))
    return f"{n}\n{row()}\n{row()}\n"


E03 = r"""
import sys

def main():
    MOD = 1_000_000_007
    data = list(map(int, sys.stdin.buffer.read().split()))
    n = data[0]
    size = 1 << n
    f, g = data[1:1 + size], data[1 + size:1 + 2 * size]
    ones = [0] * size
    for s in range(1, size):
        ones[s] = ones[s >> 1] + (s & 1)

    def layers(a):
        rows = [[0] * size for _ in range(n + 1)]
        for s in range(size):
            rows[ones[s]][s] = a[s]
        for row in rows:
            for b in range(n):
                bit = 1 << b
                for s in range(size):
                    if s & bit:
                        row[s] = (row[s] + row[s ^ bit]) % MOD
        return rows

    F, G = layers(f), layers(g)
    answer = [0] * size
    for total in range(n + 1):
        row = [sum(F[i][s] * G[total - i][s] for i in range(total + 1)) % MOD for s in range(size)]
        for b in range(n):
            bit = 1 << b
            for s in range(size):
                if s & bit:
                    row[s] = (row[s] - row[s ^ bit]) % MOD
        for s in range(size):
            if ones[s] == total:
                answer[s] = row[s]
    print(*answer)

main()
"""

exercise(
    id="B12-E03", slot="guided", title="Two crews share the jobs", family="b12-two-crew-split", skill="subset-convolution", level=2800, minutes=55,
    statement="""
    There are `n` jobs, numbered 0 to n−1. Crew A can carry out exactly the set of jobs `T` in `f(T)` different ways. Crew B can do so in `g(T)` ways. A crew may also get no job at all, which has its own number of ways.

    For **every** set `S` of jobs, count the ways to give each job of `S` to exactly one crew and to let both crews carry out their jobs. A set is written as a number: bit `j` is 1 if job `j` belongs to it. Print all counts modulo 1,000,000,007.
    """,
    input="First line `n`. Second line `f(0) … f(2^n − 1)`. Third line `g(0) … g(2^n − 1)`.",
    output="One line with 2^n numbers: the counts for S = 0, 1, …, 2^n − 1.",
    constraints="1 ≤ n ≤ 17, 0 ≤ f, g < 1,000,000,007",
    samples=["2\n1 2 3 4\n1 1 5 0\n"],
    tests=["1\n0 0\n5 7\n", "1\n2 3\n4 5\n", "2\n1 1 1 1\n1 1 1 1\n", "3\n0 1 1 0 1 0 0 0\n0 1 1 0 1 0 0 0\n",
           "2\n1000000006 1000000006 1000000006 1000000006\n1000000006 1000000006 1000000006 1000000006\n"],
    gen=gen_e03, n=11,
    solution=E03,
    oracle=r"""
    n = int(input())
    f = list(map(int, input().split()))
    g = list(map(int, input().split()))
    out = []
    for s in range(1 << n):
        total, t = 0, s
        while True:
            total += f[t] * g[s ^ t]
            if t == 0:
                break
            t = (t - 1) & s
        out.append(total % (10 ** 9 + 7))
    print(*out)
    """,
    wrong=[("lets both crews do the same job", r"""
    n = int(input())
    f = list(map(int, input().split()))
    g = list(map(int, input().split()))
    M = 10 ** 9 + 7
    out = [0] * (1 << n)
    for a in range(1 << n):
        for b in range(1 << n):
            out[a | b] = (out[a | b] + f[a] * g[b]) % M
    print(*out)
    """), ("cancels a job that both crews were given", r"""
    n = int(input())
    f = list(map(int, input().split()))
    g = list(map(int, input().split()))
    M = 10 ** 9 + 7
    out = [0] * (1 << n)
    for a in range(1 << n):
        for b in range(1 << n):
            out[a ^ b] = (out[a ^ b] + f[a] * g[b]) % M
    print(*out)
    """), ("walks over the jobs inside the loop over the sets",
           swap(E03, """            for b in range(n):
                bit = 1 << b
                for s in range(size):
                    if s & bit:""", """            for s in range(size):
                for b in range(n):
                    bit = 1 << b
                    if s & bit:"""))],
    hints=[
        "For one set S you add f(T)·g(S without T) over all T inside S. How many pairs (S, T) are there in total for n = 17?",
        "For n = 2 and S = {0, 1} there are four splits: ∅|01, 0|1, 1|0, 01|∅. A pair such as 01|0 covers S too, but job 0 is done twice. What tells it apart from the four good ones?",
        "Two sets inside S with union S are disjoint exactly when their sizes add up to the size of S.",
        "Split f and g into layers by set size. For each layer build the sums over all subsets. Products of such sums combine pairs whose union lies inside S, and the layers remember the sizes.",
        "Layer f and g. Transform each layer job by job. For every S and every total size t, add F[i][S] · G[t−i][S]. Undo the transformation on each total layer. Read answer[S] only from layer |S|.",
        "Forward for one job b: `row[s] += row[s ^ bit]` for every s that contains it. Backward uses minus. The loop over jobs is the outer one in both directions.",
    ],
    proof="""
    **Lemma 1 (subset sums).** After handling jobs 0..b, row[S] is the sum of the original values over all T ⊆ S that agree with S on every job above b. This is true at the start with no jobs handled. For job b and S containing b, the sets counted so far contain b, and row[S without b] has just the ones that do not, so the sum of both is right. For S without b nothing changes. After all jobs, row[S] is the sum over all T ⊆ S. The backward pass undoes the same steps in the same order of jobs. Different jobs commute, so it restores the original values.

    **Lemma 2 (products).** For fixed sizes i and j, F_i[S]·G_j[S] = Σ f(A)·g(B) over |A| = i, |B| = j, A ⊆ S, B ⊆ S. The condition A, B ⊆ S is the same as A ∪ B ⊆ S. Summing over i + j = t and undoing the transformation leaves in layer t the sum over all pairs with A ∪ B = S and |A| + |B| = t.

    **Conclusion.** We read layer |S| at S, so we add pairs with A ∪ B = S and |A| + |B| = |S|. Because |A| + |B| = |A ∪ B| + |A ∩ B|, these are exactly the disjoint pairs with union S, which are the splits we want.
    """,
    complexity="O(2^n · n²) time and O(2^n · n) memory: about 3.8·10^7 steps for n = 17, against 3^17 ≈ 1.3·10^8 for listing every split. The gap grows with n.",
    failure="Dropping the size layers. The transformation alone also counts splits in which both crews do the same job.",
    transfer_q="Now each job may be done by A, by B, or by both together. Which part of the program becomes unnecessary?",
    cpp=r"""
    #include <bit>
    #include <cstdint>
    #include <iostream>
    #include <vector>

    constexpr std::uint64_t MOD = 1'000'000'007;
    using Row = std::vector<std::uint32_t>;

    std::vector<Row> layers(const Row& a, int n) {
        std::vector<Row> rows(n + 1, Row(a.size(), 0));
        for (std::uint32_t s = 0; s < a.size(); ++s) rows[std::popcount(s)][s] = a[s];
        for (Row& row : rows)
            for (int b = 0; b < n; ++b)
                for (std::uint32_t s = 0; s < a.size(); ++s)
                    if (s >> b & 1) row[s] = static_cast<std::uint32_t>((std::uint64_t{row[s]} + row[s ^ (1u << b)]) % MOD);
        return rows;
    }

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n;
        if (!(std::cin >> n)) return 1;
        const std::uint32_t size = 1u << n;
        Row f(size), g(size), answer(size);
        for (auto& x : f) std::cin >> x;
        for (auto& x : g) std::cin >> x;
        const auto F = layers(f, n), G = layers(g, n);
        Row row(size);
        for (int total = 0; total <= n; ++total) {
            for (std::uint32_t s = 0; s < size; ++s) {
                std::uint64_t sum = 0;
                for (int i = 0; i <= total; ++i) sum = (sum + std::uint64_t{F[i][s]} * G[total - i][s]) % MOD;
                row[s] = static_cast<std::uint32_t>(sum);
            }
            for (int b = 0; b < n; ++b)
                for (std::uint32_t s = 0; s < size; ++s)
                    if (s >> b & 1) row[s] = static_cast<std::uint32_t>((row[s] + MOD - row[s ^ (1u << b)]) % MOD);
            for (std::uint32_t s = 0; s < size; ++s)
                if (std::popcount(s) == total) answer[s] = row[s];
        }
        for (std::uint32_t s = 0; s < size; ++s) std::cout << answer[s] << (s + 1 == size ? '\n' : ' ');
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    const MOD: u64 = 1_000_000_007;

    fn layers(a: &[u64], n: usize) -> Vec<Vec<u64>> {
        let mut rows = vec![vec![0_u64; a.len()]; n + 1];
        for (s, &x) in a.iter().enumerate() {
            rows[s.count_ones() as usize][s] = x;
        }
        for row in rows.iter_mut() {
            for b in 0..n {
                for s in 0..row.len() {
                    if s >> b & 1 == 1 {
                        row[s] = (row[s] + row[s ^ (1 << b)]) % MOD;
                    }
                }
            }
        }
        rows
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut it = text.split_ascii_whitespace().map(|t| t.parse::<u64>().expect("integer"));
        let n = it.next().expect("n") as usize;
        let size = 1_usize << n;
        let f: Vec<u64> = it.by_ref().take(size).collect();
        let g: Vec<u64> = it.by_ref().take(size).collect();
        let (big_f, big_g) = (layers(&f, n), layers(&g, n));
        let mut answer = vec![0_u64; size];
        for total in 0..=n {
            let mut row: Vec<u64> = (0..size)
                .map(|s| (0..=total).fold(0, |sum, i| (sum + big_f[i][s] * big_g[total - i][s]) % MOD))
                .collect();
            for b in 0..n {
                for s in 0..size {
                    if s >> b & 1 == 1 {
                        row[s] = (row[s] + MOD - row[s ^ (1 << b)]) % MOD;
                    }
                }
            }
            for s in 0..size {
                if s.count_ones() as usize == total {
                    answer[s] = row[s];
                }
            }
        }
        let words: Vec<String> = answer.iter().map(u64::to_string).collect();
        println!("{}", words.join(" "));
    }
    """,
)

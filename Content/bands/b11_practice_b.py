from authoring import exercise


def gen_e05(rng, i):
    big = i >= 11
    n = [500, 350][i - 11] if big else rng.randint(1, 12)
    top = [10 ** 9, 12][i - 11] if big else [2, 4, 8][i % 3]
    return f"{n}\n" + "".join(f"{rng.randint(1, top)} {rng.randint(1, top)} {rng.randint(1, top)}\n" for _ in range(n))


exercise(
    id="B11-E05", slot="guided", title="Faster in all three", family="b11-strictly-better-thrice", skill="offline-divide-conquer", level=2620, minutes=55,
    statement="""
    `n` athletes took part in a triathlon. For each of them, the times for swimming, cycling and running are known in whole seconds.

    Athlete A *clearly beats* athlete B if A was faster in all three parts. The same time in one part is not faster, so then A does not clearly beat B.

    For every athlete, count the athletes who clearly beat them.
    """,
    input="First line `n`. Then `n` lines with the three times of one athlete.",
    output="`n` lines: the counts, in the order of the input.",
    constraints="1 ≤ n ≤ 10^5, every time is between 1 and 10^9. Times may be equal, even all three.",
    samples=["6\n3 2 4\n1 4 1\n4 4 5\n2 1 1\n5 3 5\n5 5 6\n"],
    tests=["1\n1 1 1\n", "3\n7 7 7\n7 7 7\n7 7 7\n", "4\n1 1 1\n1 2 2\n2 1 2\n2 2 2\n", "4\n4 4 4\n3 3 3\n2 2 2\n1 1 1\n", "5\n1 5 1\n1 4 2\n1 3 3\n2 6 4\n2 1 9\n", "3\n1000000000 1000000000 1000000000\n1 1 1\n1 1000000000 1\n"],
    gen=gen_e05, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        swim, ride, run = data[1::3], data[2::3], data[3::3]
        level = {t: r for r, t in enumerate(sorted(set(run)), 1)}
        top = len(level)
        last = [level[t] for t in run]
        order = sorted(range(n), key=lambda i: (swim[i], -ride[i]))
        blocks = [[i] for i in order]
        beaten = [0] * n
        tree = [0] * (top + 1)
        key = ride.__getitem__
        while len(blocks) > 1:
            joined = []
            for b in range(0, len(blocks) - 1, 2):
                early, late = blocks[b], blocks[b + 1]
                k = 0
                for j in late:
                    limit = ride[j]
                    while k < len(early) and ride[early[k]] < limit:
                        y = last[early[k]]
                        while y <= top:
                            tree[y] += 1
                            y += y & -y
                        k += 1
                    y = last[j] - 1
                    while y > 0:
                        beaten[j] += tree[y]
                        y -= y & -y
                for i in early[:k]:
                    y = last[i]
                    while y <= top:
                        tree[y] -= 1
                        y += y & -y
                joined.append(sorted(early + late, key=key))
            if len(blocks) % 2:
                joined.append(blocks[-1])
            blocks = joined
        print("\\n".join(map(str, beaten)))

    main()
    """,
    oracle="""
    n = int(input())
    times = [tuple(map(int, input().split())) for _ in range(n)]
    for a, b, c in times:
        print(sum(x < a and y < b and z < c for x, y, z in times))
    """,
    wrong=[("counts equal times as faster", """
    n = int(input())
    times = [tuple(map(int, input().split())) for _ in range(n)]
    for a, b, c in times:
        print(sum(x <= a and y <= b and z <= c for x, y, z in times) - 1)
    """), ("does not handle equal swimming times when sorting", """
    n = int(input())
    times = [tuple(map(int, input().split())) for _ in range(n)]
    order = sorted(range(n), key=lambda i: times[i])
    count = [0] * n
    for p, j in enumerate(order):
        for i in order[:p]:
            count[j] += times[i][1] < times[j][1] and times[i][2] < times[j][2]
    print("\\n".join(map(str, count)))
    """), ("compares the sums of the times", """
    n = int(input())
    times = [tuple(map(int, input().split())) for _ in range(n)]
    for t in times:
        print(sum(max(u) < max(t) and sum(u) < sum(t) for u in times))
    """)],
    hints=[
        "How would you solve it with only two parts, swimming and cycling? Which data structure do you need?",
        "Sort by swimming time. Two athletes with the *same* swimming time stand one after the other. Who may count for whom? What do you do so that neither counts?",
        "Order equal swimming times by falling cycling time. Then an earlier athlete with the same swimming time never has a smaller cycling time, and the strict comparison of cycling times excludes the pair.",
        "Split the sorted list in halves. Across the cut, \"earlier in the list\" is given. Sort both halves by cycling time and keep a Fenwick tree over the running times.",
        "Work from small blocks to large ones. For two neighbouring blocks, both sorted by cycling: for each late athlete insert the early ones with a strictly smaller cycling time, then ask how many inserted running times are smaller. Remove the inserted ones, merge the blocks.",
        "The first sort key is `(swim[i], -ride[i])`. Replace running times by their ranks 1, 2, 3, … so that they fit into the tree.",
    ],
    proof="Let the list be sorted by (swim ascending, ride descending). If i clearly beats j, its swimming time is smaller, so i stands before j. Conversely, let i stand before j with ride[i] < ride[j] and run[i] < run[j]. The swimming time of i is at most that of j. If they were equal, the second key would give ride[i] ≥ ride[j], a contradiction. So i clearly beats j. It remains to count, for each j, the earlier i with both other times smaller. Each pair of positions is in two different neighbouring blocks at exactly one level. There, i is in the early block. The early athletes inserted before j are those with a strictly smaller cycling time, because both blocks are sorted by it, and the tree counts those with a smaller running time. So every such pair is counted exactly once.",
    complexity="O(n log² n): on each of the log₂ n levels every athlete causes a constant number of tree operations. Merging two sorted blocks is linear, also with Python's sort, which recognises sorted runs. Memory O(n). Comparing all pairs needs 10^10 steps for n = 10^5.",
    failure="Sorting by swimming time and leaving ties to chance. Athletes with the same swimming time then beat each other.",
    transfer_q="There is now a fourth part. How can you repeat the idea inside itself, and what does the cost become? From which n on would comparing bit sets be the better choice?",
    cpp="""
    #include <algorithm>
    #include <iostream>
    #include <numeric>
    #include <string>
    #include <tuple>
    #include <vector>

    struct Fenwick {
        std::vector<int> tree;
        explicit Fenwick(std::size_t n) : tree(n + 1, 0) {}
        void add(std::size_t y, int amount) {
            for (; y < tree.size(); y += y & (~y + 1)) tree[y] += amount;
        }
        int up_to(std::size_t y) const {
            int total = 0;
            for (; y > 0; y -= y & (~y + 1)) total += tree[y];
            return total;
        }
    };

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::size_t n;
        if (!(std::cin >> n)) return 1;
        std::vector<int> swim(n), ride(n), run(n);
        for (std::size_t i = 0; i < n; ++i) std::cin >> swim[i] >> ride[i] >> run[i];
        std::vector<int> sorted = run;
        std::sort(sorted.begin(), sorted.end());
        sorted.erase(std::unique(sorted.begin(), sorted.end()), sorted.end());
        std::vector<std::size_t> rank(n);
        for (std::size_t i = 0; i < n; ++i)
            rank[i] = static_cast<std::size_t>(std::lower_bound(sorted.begin(), sorted.end(), run[i]) - sorted.begin()) + 1;

        std::vector<std::size_t> order(n);
        std::iota(order.begin(), order.end(), std::size_t{0});
        std::sort(order.begin(), order.end(), [&](std::size_t a, std::size_t b) {
            return std::make_tuple(swim[a], -ride[a]) < std::make_tuple(swim[b], -ride[b]);
        });
        auto slower = [&](std::size_t a, std::size_t b) { return ride[a] < ride[b]; };
        std::vector<int> beaten(n, 0);
        Fenwick tree(sorted.size());
        for (std::size_t width = 1; width < n; width *= 2) {
            for (std::size_t lo = 0; lo + width < n; lo += 2 * width) {
                const std::size_t mid = lo + width, hi = std::min(n, lo + 2 * width);
                std::size_t k = lo;
                for (std::size_t p = mid; p < hi; ++p) {
                    const std::size_t j = order[p];
                    for (; k < mid && ride[order[k]] < ride[j]; ++k) tree.add(rank[order[k]], 1);
                    beaten[j] += tree.up_to(rank[j] - 1);
                }
                while (k > lo) tree.add(rank[order[--k]], -1);
                const auto first = order.begin() + static_cast<std::ptrdiff_t>(lo);
                std::inplace_merge(first, first + static_cast<std::ptrdiff_t>(width),
                                   order.begin() + static_cast<std::ptrdiff_t>(hi), slower);
            }
        }
        std::string out;
        for (int b : beaten) out += std::to_string(b) + '\\n';
        std::cout << out;
    }
    """,
    rust="""
    use std::cmp::Reverse;
    use std::io::{self, Read, Write};

    struct Fenwick {
        tree: Vec<i32>,
    }

    impl Fenwick {
        fn add(&mut self, mut y: usize, amount: i32) {
            while y < self.tree.len() {
                self.tree[y] += amount;
                y += y & y.wrapping_neg();
            }
        }

        fn up_to(&self, mut y: usize) -> i32 {
            let mut total = 0;
            while y > 0 {
                total += self.tree[y];
                y -= y & y.wrapping_neg();
            }
            total
        }
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|w| w.parse::<u32>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let mut times = Vec::with_capacity(n);
        for _ in 0..n {
            let mut next = || numbers.next().expect("time");
            times.push((next(), next(), next()));
        }
        let mut levels: Vec<u32> = times.iter().map(|t| t.2).collect();
        levels.sort_unstable();
        levels.dedup();
        let rank: Vec<usize> = times.iter().map(|t| levels.partition_point(|&x| x < t.2) + 1).collect();

        let mut order: Vec<usize> = (0..n).collect();
        order.sort_by_key(|&i| (times[i].0, Reverse(times[i].1)));
        let mut beaten = vec![0_i32; n];
        let mut tree = Fenwick { tree: vec![0; levels.len() + 1] };
        let mut width = 1;
        while width < n {
            for block in order.chunks_mut(2 * width) {
                if block.len() <= width {
                    continue;
                }
                let (early, late) = block.split_at(width);
                let mut k = 0;
                for &j in late {
                    while k < early.len() && times[early[k]].1 < times[j].1 {
                        tree.add(rank[early[k]], 1);
                        k += 1;
                    }
                    beaten[j] += tree.up_to(rank[j] - 1);
                }
                for &i in &early[..k] {
                    tree.add(rank[i], -1);
                }
                block.sort_by_key(|&i| times[i].1); // two sorted runs: linear for a merge sort
            }
            width *= 2;
        }
        let mut out = String::new();
        for b in beaten {
            out.push_str(&b.to_string());
            out.push('\\n');
        }
        io::stdout().write_all(out.as_bytes()).expect("output");
    }
    """,
)


def gen_e06(rng, i):
    big = i >= 11
    n = 60 if big else rng.randint(1, 7)
    label = list(range(1, n + 1))
    rng.shuffle(label)
    arrows = [(label[a], label[b]) for a in range(n) for b in range(a) if rng.random() < (0.12 if big else [0.35, 0.6, 0.85][i % 3])]
    rng.shuffle(arrows)
    k = [2, 40][i - 11] if big else rng.randint(1, 3)
    boats = [rng.randint(1, n) for _ in range(k)]
    return f"{n} {len(arrows)} {k}\n" + "".join(f"{a} {b}\n" for a, b in arrows) + " ".join(map(str, boats)) + "\n"


exercise(
    id="B11-E06", slot="guided", title="Boats that only go downstream", family="b11-boats-winning-moves", skill="grundy-games", level=2600, minutes=45,
    statement="""
    A board shows `n` harbours and `m` one-way channels. All channels lead downstream, so no boat can ever return to a harbour it has left. `k` boats lie in the harbours. Several boats may share a harbour.

    Two players take turns. A move takes one boat and sends it along one channel to the next harbour. Whoever has no move left loses. Both players play without mistakes.

    In how many ways can the first player open the game so that they win for certain? Moves of different boats are different, even if the boats start in the same harbour.
    """,
    input="First line `n`, `m` and `k`. Then `m` lines `a b`: a channel from harbour `a` to harbour `b`. No channel appears twice. Last line: the harbours of the boats.",
    output="The number of winning first moves. It is `0` if the second player wins.",
    constraints="1 ≤ n, k ≤ 2·10^5, 0 ≤ m ≤ 4·10^5. The harbours are not numbered in any special order.",
    samples=["5 6 2\n5 4\n5 2\n4 2\n4 1\n2 1\n3 1\n5 3\n", "3 2 2\n1 2\n2 3\n1 1\n"],
    tests=["1 0 1\n1\n", "2 1 1\n2 1\n2\n", "2 1 3\n2 1\n2 2 2\n", "4 5 1\n4 3\n4 2\n4 1\n3 2\n2 1\n4\n", "4 6 2\n1 2\n1 3\n1 4\n2 3\n2 4\n3 4\n1 2\n", "6 5 3\n1 2\n2 3\n3 4\n4 5\n5 6\n1 2 3\n"],
    gen=gen_e06, n=12,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m, k = data[0], data[1], data[2]
        ahead = [[] for _ in range(n + 1)]
        behind = [[] for _ in range(n + 1)]
        for j in range(3, 3 + 2 * m, 2):
            ahead[data[j]].append(data[j + 1])
            behind[data[j + 1]].append(data[j])
        boats = data[3 + 2 * m:3 + 2 * m + k]
        open_channels = [len(a) for a in ahead]
        ready = [v for v in range(1, n + 1) if open_channels[v] == 0]
        g = [0] * (n + 1)
        for v in ready:
            reachable = {g[w] for w in ahead[v]}
            while g[v] in reachable:
                g[v] += 1
            for u in behind[v]:
                open_channels[u] -= 1
                if open_channels[u] == 0:
                    ready.append(u)
        total = 0
        there = {}
        for v in boats:
            total ^= g[v]
            there[v] = there.get(v, 0) + 1
        wins = 0
        if total:
            for v, count in there.items():
                goal = g[v] ^ total
                wins += count * sum(g[w] == goal for w in ahead[v])
        print(wins)

    main()
    """,
    oracle="""
    import sys
    sys.setrecursionlimit(10000)
    from functools import lru_cache
    data = list(map(int, sys.stdin.read().split()))
    n, m, k = data[:3]
    ahead = {v: [] for v in range(1, n + 1)}
    for j in range(3, 3 + 2 * m, 2):
        ahead[data[j]].append(data[j + 1])
    boats = data[3 + 2 * m:]

    @lru_cache(maxsize=None)
    def winning(position):
        return any(not winning(p) for p in moves(position))

    def moves(position):
        for i in range(len(position)):
            for w in ahead[position[i]]:
                yield tuple(sorted(position[:i] + (w,) + position[i + 1:]))

    if k <= 3:
        print(sum(not winning(p) for p in moves(tuple(boats))))
    else:
        # two boats in one harbour can be answered with mirrored moves, so only odd harbours decide the winner;
        # each harbour is measured by comparing it with single chains of growing length
        @lru_cache(maxsize=None)
        def loses_with_chain(v, chain):
            return not any(loses_with_chain(w, chain) for w in ahead[v]) and not any(loses_with_chain(v, c) for c in range(chain))
        size = {v: next(c for c in range(n + 1) if loses_with_chain(v, c)) for v in ahead}
        def first_loses(row):
            digits = [0] * 12
            for v in row:
                for b in range(12):
                    digits[b] ^= size[v] // 2 ** b % 2
            return not any(digits)
        base = {}
        for v in boats:
            base[v] = base.get(v, 0) + 1
        good = 0
        for v, count in base.items():
            rest = list(boats)
            rest.remove(v)
            good += count * sum(first_loses(rest + [w]) for w in ahead[v])
        print(good)
    """,
    wrong=[("counts moves to harbours without channels", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, k = data[:3]
    ahead = {v: [] for v in range(1, n + 1)}
    for j in range(3, 3 + 2 * m, 2):
        ahead[data[j]].append(data[j + 1])
    print(sum(not ahead[w] for v in data[3 + 2 * m:] for w in ahead[v]))
    """), ("judges every boat alone as won or lost", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, k = data[:3]
    ahead = {v: [] for v in range(1, n + 1)}
    for j in range(3, 3 + 2 * m, 2):
        ahead[data[j]].append(data[j + 1])
    won = {}
    for _ in range(n + 1):
        for v in ahead:
            won[v] = any(not won.get(w, False) for w in ahead[v])
    boats = data[3 + 2 * m:]
    odd = sum(won[v] for v in boats) % 2
    print(sum(won[w] != won[v] for v in boats for w in ahead[v]) if odd else 0)
    """), ("counts boats with a winning move, not the moves", """
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, m, k = data[:3]
    ahead = {v: [] for v in range(1, n + 1)}
    for j in range(3, 3 + 2 * m, 2):
        ahead[data[j]].append(data[j + 1])
    g = dict.fromkeys(ahead, 0)
    for _ in range(n + 1):
        for v in ahead:
            seen, x = {g[w] for w in ahead[v]}, 0
            while x in seen:
                x += 1
            g[v] = x
    total = 0
    for v in data[3 + 2 * m:]:
        total ^= g[v]
    print(sum(any(g[w] == g[v] ^ total for w in ahead[v]) for v in data[3 + 2 * m:]) if total else 0)
    """)],
    hints=[
        "Start with a single boat. Which harbours are lost for the player to move? In what order can you decide this?",
        "Two boats in the same harbour: the second player wins by copying every move. So two won positions can add up to a lost one, and yes/no per boat is not enough.",
        "Give each harbour the smallest number that no direct next harbour has. A position is lost exactly if the XOR over all boats is 0.",
        "Compute the numbers from the harbours without exits backwards. You need the channels in both directions, and for each harbour the number of next harbours that are not finished yet.",
        "X = XOR over all boats. If X = 0, print 0. Otherwise a move of a boat from v to w wins exactly if g(w) = g(v) ⊕ X. Count these moves for each harbour with boats and multiply by the number of boats there.",
        "Group boats by harbour first. Otherwise 200,000 boats in a harbour with 200,000 channels cost 4·10^10 steps.",
    ],
    proof="No boat can return, so the harbours have an order in which all next harbours come first, and every game ends. The numbers g are the Grundy values of a single boat. A position with several boats is a sum of independent games, so its value is the XOR X of the boats' values, and the player to move loses exactly if it is 0. A first move from v to w changes the value to X ⊕ g(v) ⊕ g(w). It wins exactly if the opponent then faces 0, that is, if g(w) = g(v) ⊕ X. If X = 0, this would need g(w) = g(v), which the definition of the smallest missing number excludes, so there is no winning move. Counting the channels with this property, once for each boat in v, gives all winning first moves.",
    complexity="O(n + m + k). The smallest missing number of a harbour with d channels is found in O(d) steps, because it is at most d.",
    failure="Working with won and lost harbours instead of numbers. That is right for one boat and wrong from two boats on.",
    transfer_q="The rule changes: whoever makes the last move loses. Compare the empty board with two boats that may each choose between a harbour one step and a harbour zero steps before the end. Both have XOR 0. Do they still have the same winner?",
)


def gen_e07(rng, i):
    if i >= 11:
        n = [13, 14][i - 11]
    else:
        n = rng.randint(1, 8)
    top = [5, 9, 20][i % 3]
    share = [0.12, 0.25, 0.4][i % 3]
    value = [rng.randint(-top, top) for _ in range(n)]
    pairs = [(a, b) for a in range(1, n + 1) for b in range(1, n + 1) if a != b and rng.random() < share / (1 if i < 11 else 2)]
    rng.shuffle(pairs)
    return f"{n} {len(pairs)}\n{' '.join(map(str, value))}\n" + "".join(f"{a} {b}\n" for a, b in pairs)


exercise(
    id="B11-E07", slot="guided", title="Measures with strings attached", family="b11-measures-with-needs", skill="cut-duality", level=2630, minutes=60,
    statement="""
    A city council votes on `n` measures. Experts have estimated the effect of each one on the budget: measure `i` brings `v_i` thousand euros. If `v_i` is negative, it costs money.

    Some measures only make sense together with others. A pair `a b` means: whoever decides on `a` must decide on `b` too. It says nothing about `b` without `a`. Such chains may be long, and two measures may also need each other.

    The council wants the largest possible total effect. Among all best plans it prefers the one with the fewest measures. Deciding on nothing is allowed and brings 0.
    """,
    input="First line `n` and `m`. Second line `v_1 … v_n`. Then `m` lines `a b`.",
    output="Two integers: the best total effect, and the smallest number of measures with which it can be reached.",
    constraints="1 ≤ n ≤ 400, 0 ≤ m ≤ 3000, −10^6 ≤ v_i ≤ 10^6, a ≠ b. No pair appears twice.",
    samples=["6 5\n10 4 3 -8 -8 5\n1 4\n2 4\n2 5\n3 5\n6 1\n", "2 1\n5 -5\n1 2\n"],
    tests=["1 0\n-3\n", "1 0\n0\n", "3 3\n-2 5 -2\n1 2\n2 3\n3 1\n", "4 3\n-1 -1 -1 4\n4 3\n3 2\n2 1\n", "4 4\n6 6 -7 -5\n1 3\n2 3\n1 4\n2 4\n", "5 2\n3 0 -3 2 0\n1 3\n4 5\n", "3 1\n1000000 1000000 -1000000\n1 3\n"],
    gen=gen_e07, n=13,
    solution="""
    import sys
    from collections import deque

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, m = data[0], data[1]
        value = [0] + data[2:2 + n]
        s, t = 0, n + 1
        out = [[] for _ in range(n + 2)]
        to, room = [], []

        def link(a, b, r):
            out[a].append(len(to))
            to.append(b)
            room.append(r)
            out[b].append(len(to))
            to.append(a)
            room.append(0)

        gains = sum(v for v in value if v > 0)
        for i in range(1, n + 1):
            if value[i] > 0:
                link(s, i, value[i])
            elif value[i] < 0:
                link(i, t, -value[i])
        for j in range(2 + n, 2 + n + 2 * m, 2):
            link(data[j], data[j + 1], gains + 1)

        flow = 0
        while True:
            level = [-1] * (n + 2)
            level[s] = 0
            queue = deque([s])
            while queue:
                v = queue.popleft()
                for e in out[v]:
                    if room[e] and level[to[e]] < 0:
                        level[to[e]] = level[v] + 1
                        queue.append(to[e])
            if level[t] < 0:
                break
            tried = [0] * (n + 2)
            path, v = [], s
            while True:
                if v == t:
                    push = min(room[e] for e in path)
                    flow += push
                    for e in path:
                        room[e] -= push
                        room[e ^ 1] += push
                    path, v = [], s
                    continue
                if tried[v] < len(out[v]):
                    e = out[v][tried[v]]
                    if room[e] and level[to[e]] == level[v] + 1:
                        path.append(e)
                        v = to[e]
                    else:
                        tried[v] += 1
                elif path:
                    v = to[path.pop() ^ 1]
                    tried[v] += 1
                else:
                    break
        print(gains - flow, sum(level[i] >= 0 for i in range(1, n + 1)))

    main()
    """,
    oracle="""
    n, m = map(int, input().split())
    value = list(map(int, input().split()))
    needs = [0] * n
    for _ in range(m):
        a, b = map(int, input().split())
        needs[a - 1] |= 1 << (b - 1)
    best = (0, 0)
    for plan in range(1 << n):
        total, size = 0, 0
        for i in range(n):
            if plan >> i & 1:
                if needs[i] & ~plan:
                    break
                total += value[i]
                size += 1
        else:
            best = max(best, (total, -size))
    print(best[0], -best[1])
    """,
    wrong=[("decides on every measure that pays off together with everything it needs", """
    n, m = map(int, input().split())
    value = list(map(int, input().split()))
    needs = [[] for _ in range(n)]
    for _ in range(m):
        a, b = map(int, input().split())
        needs[a - 1].append(b - 1)
    chosen = set()
    for i in range(n):
        group, todo = {i}, [i]
        while todo:
            for w in needs[todo.pop()]:
                if w not in group:
                    group.add(w)
                    todo.append(w)
        if sum(value[v] for v in group) > 0:
            chosen |= group
    print(sum(value[v] for v in chosen), len(chosen))
    """), ("reads the pairs in the wrong direction", """
    n, m = map(int, input().split())
    value = list(map(int, input().split()))
    needs = [0] * n
    for _ in range(m):
        a, b = map(int, input().split())
        needs[b - 1] |= 1 << (a - 1)
    best = (0, 0)
    for plan in range(1 << n):
        chosen = [i for i in range(n) if plan >> i & 1]
        if all(needs[i] & ~plan == 0 for i in chosen):
            best = max(best, (sum(value[i] for i in chosen), -len(chosen)))
    print(best[0], -best[1])
    """), ("reports the largest best plan", """
    n, m = map(int, input().split())
    value = list(map(int, input().split()))
    needs = [0] * n
    for _ in range(m):
        a, b = map(int, input().split())
        needs[a - 1] |= 1 << (b - 1)
    best = (0, 0)
    for plan in range(1 << n):
        chosen = [i for i in range(n) if plan >> i & 1]
        if all(needs[i] & ~plan == 0 for i in chosen):
            best = max(best, (sum(value[i] for i in chosen), len(chosen)))
    print(best[0], best[1])
    """)],
    hints=[
        "Two measures bring 7 each. Both need the same two measures that cost 7 and 5. Is one of them worth it alone? Both together?",
        "Start by assuming that you get all positive amounts, without any condition. Which two kinds of loss reduce this sum in a real plan?",
        "You lose v_i for every positive measure you drop, and |v_i| for every negative one you take. Dropping b while taking a is forbidden. Each of the three belongs to one kind of edge.",
        "Source side = decided. Edges: source → i with capacity v_i for positive ones, i → sink with |v_i| for negative ones, a → b with a capacity larger than all gains. The smallest loss is a minimum cut.",
        "Compute a maximum flow. Best effect = sum of the positive values − flow. Then search from the source over edges with room left. The measures reached form the smallest best plan.",
        "The last breadth-first search of the flow algorithm already has the answer: count the measures with `level[i] >= 0`.",
    ],
    proof="Every plan is a cut: put the chosen measures on the source side. If the plan is legal, no edge a → b is cut, and the capacity is the sum of the dropped positive values and of |v_i| of the chosen negative ones. That is (sum of positive values) − (effect of the plan). An illegal plan cuts an edge that costs more than the plan \"nothing\", so it is never minimal. So the smallest cut gives the best effect. For the size: let R be the set reachable from the source after a maximum flow. Take any minimum cut with source side S. The flow fills every edge out of S completely and leaves edges into S empty, so in the residual network no edge leaves S. Therefore R ⊆ S. R itself is a minimum cut. So R is contained in every best plan and is the unique smallest one.",
    complexity="One maximum flow on n + 2 nodes and n + m edges. Dinic's algorithm is bounded by O(n² (n + m)) and is far faster on such networks.",
    failure="Looking at one measure at a time together with its needs. Two measures can share a cost that neither could pay alone.",
    transfer_q="How do you find the *largest* best plan from the same flow? From which node do you start the search, and in which direction?",
)


def gen_e08(rng, i):
    big = i >= 11
    n = 300 if big else rng.randint(1, 8)
    q = 250 if big else rng.randint(2, 8)
    bits = [60, 9][i - 11] if big else [3, 4, 5][i % 3]
    pool = [rng.randrange(1 << bits) for _ in range(max(1, n // 2) if not big else (40 if bits == 60 else 300))]
    switches = []
    for _ in range(n):
        x = rng.choice(pool)
        if rng.random() < 0.6:
            x ^= rng.choice(pool)
        switches.append(x)
    goals = []
    for _ in range(q):
        if rng.random() < 0.6:
            g = 0
            for x in rng.sample(switches, rng.randint(0, n)):
                g ^= x
            goals.append(g)
        else:
            goals.append(rng.randrange(1 << bits))
    return f"{n} {q}\n{' '.join(map(str, switches))}\n{' '.join(map(str, goals))}\n"


exercise(
    id="B11-E08", slot="guided", title="The switch cabinet", family="b11-switch-combinations", skill="xor-basis", level=2600, minutes=40,
    statement="""
    A cabinet has 60 lamps and `n` switches. Each switch is wired to some of the lamps. Pressing it changes exactly these lamps: the ones that are on go off, and the ones that are off go on.

    A wiring is given as a whole number. Lamp `b` (from 0 to 59) belongs to the switch if the number has a 1 at the binary digit with the value 2^b. A light pattern is written as a number in the same way.

    At first all lamps are off. For each of `q` patterns: in how many ways can you choose a *set* of switches so that pressing each of them once produces exactly this pattern?
    """,
    input="First line `n` and `q`. Second line the `n` wirings. Third line the `q` patterns.",
    output="`q` lines: the number of sets modulo 1,000,000,007.",
    constraints="1 ≤ n, q ≤ 2·10^5, all wirings and patterns are at least 0 and below 2^60. Several switches may have the same wiring.",
    samples=["4 4\n6 5 3 8\n11 1 0 14\n"],
    tests=["1 2\n0\n0 1\n", "3 2\n7 7 7\n7 0\n", "2 3\n1152921504606846975 576460752303423488\n576460752303423487 1152921504606846975 1\n", "5 4\n1 2 4 8 16\n31 0 32 21\n", "4 2\n0 0 0 0\n0 5\n", "6 3\n9 10 3 12 5 6\n15 1 8\n"],
    gen=gen_e08, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, q = data[0], data[1]
        basis = [0] * 61
        rank = 0
        for x in data[2:2 + n]:
            while x:
                b = x.bit_length()
                if basis[b] == 0:
                    basis[b] = x
                    rank += 1
                    break
                x ^= basis[b]
        ways = pow(2, n - rank, 10 ** 9 + 7)
        out = []
        for x in data[2 + n:2 + n + q]:
            while x:
                b = basis[x.bit_length()]
                if b == 0:
                    break
                x ^= b
            out.append(0 if x else ways)
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    switches = list(map(int, input().split()))
    goals = list(map(int, input().split()))
    MOD = 10 ** 9 + 7
    if max(switches + goals) < 1024:
        ways = [0] * 1024
        ways[0] = 1
        for x in switches:
            ways = [(ways[p] + ways[p ^ x]) % MOD for p in range(1024)]
        for g in goals:
            print(ways[g])
    else:
        # Gauss-Jordan on the 60 lamp equations; one unknown (0 or 1) per switch, one extra column per goal
        rows = []
        for lamp in range(60):
            row = 0
            for x in switches + goals:
                row = row * 2 + (x >> lamp & 1)
            rows.append(row)
        rank = 0
        for column in range(n + q - 1, q - 1, -1):
            pivot = next((r for r in range(rank, 60) if rows[r] >> column & 1), None)
            if pivot is None:
                continue
            rows[rank], rows[pivot] = rows[pivot], rows[rank]
            for r in range(60):
                if r != rank and rows[r] >> column & 1:
                    rows[r] ^= rows[rank]
            rank += 1
        for j in range(q):
            contradiction = any(row >> (q - 1 - j) & 1 for row in rows[rank:])
            print(0 if contradiction else pow(2, n - rank, MOD))
    """,
    wrong=[("forgets that switches can be superfluous", """
    n, q = map(int, input().split())
    basis = [0] * 61
    for x in map(int, input().split()):
        while x and basis[x.bit_length()]:
            x ^= basis[x.bit_length()]
        if x:
            basis[x.bit_length()] = x
    for x in map(int, input().split()):
        while x and basis[x.bit_length()]:
            x ^= basis[x.bit_length()]
        print(0 if x else 1)
    """), ("stores a wiring without reducing it", """
    n, q = map(int, input().split())
    basis = [0] * 61
    for x in map(int, input().split()):
        basis[x.bit_length()] = x
    rank = sum(b > 0 for b in basis)
    for x in map(int, input().split()):
        while x and basis[x.bit_length()]:
            x ^= basis[x.bit_length()]
        print(0 if x else pow(2, n - rank, 10 ** 9 + 7))
    """), ("counts the empty set as no way to get darkness", """
    n, q = map(int, input().split())
    basis, rank = [0] * 61, 0
    for x in map(int, input().split()):
        while x and basis[x.bit_length()]:
            x ^= basis[x.bit_length()]
        if x:
            basis[x.bit_length()] = x
            rank += 1
    for x in map(int, input().split()):
        dark = x == 0
        while x and basis[x.bit_length()]:
            x ^= basis[x.bit_length()]
        print(0 if x else (pow(2, n - rank, 10 ** 9 + 7) - dark) % (10 ** 9 + 7))
    """)],
    hints=[
        "Does the order of pressing matter? What happens if the same switch is pressed twice? Which operation on numbers behaves like this?",
        "Wirings 6, 5, 3, 8. Pressing 6 and 5 gives 3, the same as the third switch alone. So pattern 3 has two ways. How many ways does pattern 0 have?",
        "If a switch can be replaced by a combination of others, it does not create new patterns. But it doubles the number of ways for every pattern that is possible.",
        "Keep one number per highest binary digit. Reduce each new wiring with the stored ones. If something is left, store it. The number of stored ones is the rank r.",
        "ways = 2^(n − r). For each pattern: while it is not 0, take the stored number with the same highest digit. If there is none, the answer is 0. Otherwise XOR and go on. If 0 is reached, the answer is `ways`.",
        "`x.bit_length()` gives the place of the highest 1. Pattern 0 needs no special case, since the loop does not start.",
    ],
    proof="Pressing a set of switches produces the XOR of their wirings. Replacing a wiring x by x ⊕ b for a stored b that is itself a combination of switches does not change which patterns are possible. So the stored numbers produce exactly the possible patterns. They have different highest digits. If a pattern is a combination, the highest digit of the pattern is that of the largest stored number in the combination, so the reduction removes it and what is left is again a combination. At the end 0 is left. If the reduction stops with something else, the pattern is no combination. For the number of ways, look at the map that sends a set of switches to its pattern. It respects XOR (symmetric difference of sets). So any two possible patterns have equally many sets. There are 2^n sets and 2^r possible patterns, because different subsets of the r stored numbers give different patterns. That leaves 2^(n − r) sets for each.",
    complexity="O((n + q) · 60) steps in the worst case and O(60) memory for the basis.",
    failure="Answering 1 for every possible pattern. Superfluous switches multiply the ways.",
    transfer_q="Every switch now has a price, and for each pattern the cheapest set is wanted. The basis alone does not solve this. Which smaller question about prices can a basis answer?",
    cpp="""
    #include <array>
    #include <bit>
    #include <cstdint>
    #include <iostream>
    #include <string>

    class XorBasis {
    public:
        void insert(std::uint64_t x) {
            x = reduce(x);
            if (x != 0) {
                by_top[top(x)] = x;
                ++members;
            }
        }
        std::uint64_t reduce(std::uint64_t x) const {
            while (x != 0 && by_top[top(x)] != 0) x ^= by_top[top(x)];
            return x;
        }
        int rank() const { return members; }

    private:
        static std::size_t top(std::uint64_t x) { return static_cast<std::size_t>(std::bit_width(x)) - 1; }
        std::array<std::uint64_t, 64> by_top{};
        int members = 0;
    };

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n, q;
        if (!(std::cin >> n >> q)) return 1;
        XorBasis basis;
        for (int i = 0; i < n; ++i) {
            std::uint64_t x;
            std::cin >> x;
            basis.insert(x);
        }
        constexpr std::uint64_t mod = 1'000'000'007;
        std::uint64_t ways = 1;
        for (int i = basis.rank(); i < n; ++i) ways = ways * 2 % mod;
        std::string out;
        for (int i = 0; i < q; ++i) {
            std::uint64_t x;
            std::cin >> x;
            out += std::to_string(basis.reduce(x) == 0 ? ways : 0) + '\\n';
        }
        std::cout << out;
    }
    """,
    rust="""
    use std::io::{self, Read, Write};

    struct XorBasis {
        by_top: [u64; 64],
        rank: usize,
    }

    impl XorBasis {
        fn new() -> Self {
            XorBasis { by_top: [0; 64], rank: 0 }
        }

        fn reduce(&self, mut x: u64) -> u64 {
            while x != 0 {
                let member = self.by_top[x.ilog2() as usize];
                if member == 0 {
                    break;
                }
                x ^= member;
            }
            x
        }

        fn insert(&mut self, x: u64) {
            let rest = self.reduce(x);
            if rest != 0 {
                self.by_top[rest.ilog2() as usize] = rest;
                self.rank += 1;
            }
        }
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|w| w.parse::<u64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let q = numbers.next().expect("q") as usize;
        let mut basis = XorBasis::new();
        for wiring in numbers.by_ref().take(n) {
            basis.insert(wiring);
        }
        let ways = (basis.rank..n).fold(1_u64, |w, _| w * 2 % 1_000_000_007);
        let mut out = String::new();
        for pattern in numbers.take(q) {
            let answer = if basis.reduce(pattern) == 0 { ways } else { 0 };
            out.push_str(&answer.to_string());
            out.push('\\n');
        }
        io::stdout().write_all(out.as_bytes()).expect("output");
    }
    """,
)

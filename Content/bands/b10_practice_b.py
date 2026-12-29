from authoring import exercise


def gen_e05(rng, i):
    if i >= 12:
        n = 900
        fee = [10 ** 12, 40000][i - 12]
        return f"{n} {fee}\n{' '.join(str(rng.randint(1, 10 ** 4 if i == 12 else 60)) for _ in range(n))}\n"
    n = rng.randint(1, 11)
    top = [3, 6, 12][i % 3]
    return f"{n} {rng.choice([0, 1, 5, 20, 60, 200])}\n{' '.join(str(rng.randint(1, top)) for _ in range(n))}\n"


exercise(
    id="B10-E05", slot="guided", title="The heavy ferry", family="b10-ferry-crossings", skill="hull-optimization", level=2450, minutes=55,
    statement="""
    `n` lorries wait in one lane for a ferry. Lorry `i` weighs `w_i` tonnes. The lane has no space for overtaking, so each crossing takes some number of lorries from the front of the lane.

    A crossing with a total load of `L` tonnes costs `C + L²` euros: a fixed fee, and fuel that grows quickly with the load. The ferry has no weight limit.

    What is the lowest total cost to bring all lorries across?
    """,
    input="First line `n` and `C`. Second line `w_1 … w_n`.",
    output="The lowest total cost.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ C ≤ 10^12, 1 ≤ w_i ≤ 10^4",
    samples=["5 10\n1 3 2 1 4\n"],
    tests=["1 0\n7\n", "4 0\n2 2 2 2\n", "4 1000000000000\n10000 10000 10000 10000\n", "2 8\n2 2\n", "2 7\n2 2\n", "2 9\n2 2\n", "6 18\n3 3 3 3 3 3\n", "8 30\n9 1 1 1 1 1 1 9\n"],
    gen=gen_e05, n=14,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, fee = data[0], data[1]
        slope, base = [0], [0]
        front = 0
        s = best = 0
        for w in data[2:2 + n]:
            s += w
            while front + 1 < len(slope) and slope[front + 1] * s + base[front + 1] <= slope[front] * s + base[front]:
                front += 1
            best = fee + s * s + slope[front] * s + base[front]
            m, b = -2 * s, best + s * s
            while len(slope) - front >= 2 and (b - base[-2]) * (slope[-2] - slope[-1]) <= (base[-1] - base[-2]) * (slope[-2] - m):
                slope.pop()
                base.pop()
            slope.append(m)
            base.append(b)
        print(best)

    main()
    """,
    oracle="""
    n, fee = map(int, input().split())
    w = list(map(int, input().split()))
    if n <= 12:
        best = None
        for cuts in range(1 << (n - 1)):
            cost, load = 0, 0
            for i in range(n):
                load += w[i]
                if i == n - 1 or cuts >> i & 1:
                    cost += fee + load * load
                    load = 0
            if best is None or cost < best:
                best = cost
        print(best)
    else:
        rest = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            load, options = 0, []
            for j in range(i, n):
                load += w[j]
                options.append(fee + load * load + rest[j + 1])
            rest[i] = min(options)
        print(rest[0])
    """,
    wrong=[("adds a lorry whenever this is cheaper than a new crossing for it alone", """
    n, fee = map(int, input().split())
    total = load = 0
    for i, w in enumerate(map(int, input().split())):
        if i and (load + w) ** 2 - load ** 2 <= fee + w * w:
            total += (load + w) ** 2 - load ** 2
            load += w
        else:
            total += fee + w * w
            load = w
    print(total)
    """), ("never removes useless lines, so the pointer stops at one of them", """
    n, fee = map(int, input().split())
    lines, front, s = [(0, 0)], 0, 0
    for w in map(int, input().split()):
        s += w
        while front + 1 < len(lines) and lines[front + 1][0] * s + lines[front + 1][1] <= lines[front][0] * s + lines[front][1]:
            front += 1
        best = fee + s * s + lines[front][0] * s + lines[front][1]
        lines.append((-2 * s, best))
    print(best)
    """), ("fills every crossing to about the square root of the fee", """
    n, fee = map(int, input().split())
    total = load = 0
    for w in map(int, input().split()):
        if load and (load + w) ** 2 > fee:
            total += fee + load * load
            load = 0
        load += w
    print(total + fee + load * load)
    """)],
    hints=[
        "Fix the last crossing. It takes the lorries j + 1 to i. What is the cost of everything before it?",
        "Two lorries of 2 tonnes. Together they cost C + 16, separately 2C + 8. For which C does the answer change?",
        "Let S[i] be the total weight of the first i lorries. best[i] = C + min over j of best[j] + (S[i] − S[j])². Multiply the square out and sort the parts by i and j.",
        "For a fixed j the part that matters is a line in S[i]: slope −2·S[j], fee best[j] + S[j]². You need the lowest line at x = S[i]. Slopes fall and x grows, so a queue of lines with a moving front is enough.",
        "For each lorry: update S; move the front forward while the next line is not worse at S; compute best; build the new line; remove lines from the back while the middle one of the last three is useless; append.",
        "Useless test for the lines 1, 2 and new 3: `(b3 - b1) * (m1 - m2) <= (b2 - b1) * (m1 - m3)`. Do not remove lines in front of the pointer.",
    ],
    proof="The last crossing of an optimal plan for the first i lorries takes the lorries j + 1 … i for some j. The crossings before it must be optimal for the first j, otherwise replace them. That gives the recurrence. Expanding the square leaves C + S[i]² plus the minimum over j of the line with slope −2S[j] and fee best[j] + S[j]² at x = S[i]. All weights are positive, so slopes fall strictly and x grows strictly. A line that is useless in the sense of the three-line test is never strictly lowest, so removing it keeps the minimum. The front moves on only if the next line is not worse at the present x. Since the next line has the smaller slope, it stays not worse for all later x, so the skipped line is never needed again.",
    complexity="O(n) after reading: every line enters and leaves the queue at most once. S reaches 2·10^9 and the result about 4·10^18. The cross products reach about 3·10^28, so C++ and Rust need 128-bit integers there.",
    failure="Deciding lorry by lorry whether to start a new crossing. A cheap decision now can force an expensive split later.",
    transfer_q="Now weights of 0 are allowed. Which two lines can then have the same slope, and does the three-line test still make the right choice?",
    cpp="""
    #include <cstdint>
    #include <iostream>
    #include <vector>

    struct Line {
        std::int64_t m, b;
        std::int64_t at(std::int64_t x) const {
            // |m * x| is at most 8 * 10^18, just below the 64-bit limit of 9.2 * 10^18
            return m * x + b;
        }
    };

    bool useless(const Line& l1, const Line& l2, const Line& l3) {
        return static_cast<__int128>(l3.b - l1.b) * (l1.m - l2.m)
            <= static_cast<__int128>(l2.b - l1.b) * (l1.m - l3.m);
    }

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        int n;
        std::int64_t fee;
        if (!(std::cin >> n >> fee)) return 1;
        std::vector<Line> lines{{0, 0}};
        lines.reserve(static_cast<std::size_t>(n) + 1);
        std::size_t front = 0;
        std::int64_t s = 0, best = 0;
        for (int i = 0; i < n; ++i) {
            std::int64_t w;
            std::cin >> w;
            s += w;
            while (front + 1 < lines.size() && lines[front + 1].at(s) <= lines[front].at(s)) ++front;
            best = fee + (s * s + lines[front].at(s));
            const Line next{-2 * s, best + s * s};
            while (lines.size() - front >= 2 && useless(lines[lines.size() - 2], lines.back(), next)) lines.pop_back();
            lines.push_back(next);
        }
        std::cout << best << '\\n';
    }
    """,
    rust="""
    use std::io::{self, Read};

    #[derive(Clone, Copy)]
    struct Line {
        m: i64,
        b: i64,
    }

    impl Line {
        fn at(self, x: i64) -> i128 {
            i128::from(self.m) * i128::from(x) + i128::from(self.b)
        }
    }

    fn useless(l1: Line, l2: Line, l3: Line) -> bool {
        i128::from(l3.b - l1.b) * i128::from(l1.m - l2.m) <= i128::from(l2.b - l1.b) * i128::from(l1.m - l3.m)
    }

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|w| w.parse::<i64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let fee = numbers.next().expect("fee");
        let mut lines = vec![Line { m: 0, b: 0 }];
        let mut front = 0;
        let (mut s, mut best) = (0_i64, 0_i64);
        for w in numbers.take(n) {
            s += w;
            while front + 1 < lines.len() && lines[front + 1].at(s) <= lines[front].at(s) {
                front += 1;
            }
            let total = i128::from(fee) + i128::from(s) * i128::from(s) + lines[front].at(s);
            best = i64::try_from(total).expect("the best cost fits into 64 bits");
            let next = Line { m: -2 * s, b: best + s * s };
            while lines.len() - front >= 2 && useless(lines[lines.len() - 2], lines[lines.len() - 1], next) {
                lines.pop();
            }
            lines.push(next);
        }
        println!("{best}");
    }
    """,
)


def gen_e06(rng, i):
    big = i >= 11
    n = 400 if big else rng.randint(1, 9)
    q = 400 if big else rng.randint(4, 16)
    top = 10 ** 9 if big else [3, 9, 40][i % 3]
    a = [rng.randint(0, top) for _ in range(n)]
    rows = []
    for _ in range(q):
        l, r = sorted((rng.randint(1, n), rng.randint(1, n)))
        x = rng.random()
        if x < 0.5:
            rows.append(f"H {l} {r}\n")
        elif x < 0.65:
            rows.append(f"W {l} {rng.randint(0, top)}\n")
        else:
            rows.append(f"S {l} {r}\n")
    return f"{n} {q}\n{' '.join(map(str, a))}\n" + "".join(rows)


exercise(
    id="B10-E06", slot="guided", title="Lamps on a dimmer", family="b10-halving-range", skill="amortized-analysis", level=2420, minutes=45,
    statement="""
    A stage has `n` lamps in a row. The brightness of each is a whole number. The control desk knows three commands:

    - `H l r` halves the brightness of every lamp from `l` to `r`. Each lamp rounds down on its own, so 7 becomes 3 and 1 becomes 0.
    - `W i x` sets lamp `i` to brightness `x`.
    - `S l r` asks for the sum of the brightness of the lamps from `l` to `r`.

    Answer all sums.
    """,
    input="First line `n` and `q`. Second line the brightness of lamps 1 to n. Then `q` commands.",
    output="One number for each `S`.",
    constraints="1 ≤ n, q ≤ 2·10^5, 1 ≤ l ≤ r ≤ n, 1 ≤ i ≤ n, every brightness between 0 and 10^9. At most 10^4 of the commands are `W`.",
    samples=["5 7\n7 1 4 3 8\nS 1 5\nH 1 4\nS 1 5\nH 1 2\nH 1 2\nS 1 3\nS 1 1\n"],
    tests=["1 3\n0\nH 1 1\nS 1 1\nS 1 1\n", "2 6\n1 1\nH 1 2\nS 1 2\nW 1 5\nH 1 2\nS 1 1\nS 1 2\n", "4 3\n1 1 1 1\nS 1 4\nH 1 4\nS 1 4\n", "3 4\n1000000000 1000000000 1000000000\nS 1 3\nH 2 3\nS 1 3\nS 3 3\n",
           "3 9\n0 0 0\nH 1 3\nW 2 9\nH 1 3\nS 1 3\nH 2 2\nS 2 2\nW 3 4\nH 3 3\nS 1 3\n"],
    gen=gen_e06, n=13,
    solution="""
    import sys

    def main():
        data = sys.stdin.buffer.read().split()
        n, q = int(data[0]), int(data[1])
        size = 1
        while size < n:
            size *= 2
        total = [0] * (2 * size)
        total[size:size + n] = map(int, data[2:2 + n])
        for v in range(size - 1, 0, -1):
            total[v] = total[2 * v] + total[2 * v + 1]
        out = []
        p = 2 + n
        for _ in range(q):
            kind, x, y = data[p], int(data[p + 1]), int(data[p + 2])
            p += 3
            if kind == b"W":
                v = size + x - 1
                change = y - total[v]
                while v:
                    total[v] += change
                    v //= 2
                continue
            lo, hi = size + x - 1, size + y
            blocks = []
            while lo < hi:
                if lo & 1:
                    blocks.append(lo)
                    lo += 1
                if hi & 1:
                    hi -= 1
                    blocks.append(hi)
                lo //= 2
                hi //= 2
            if kind == b"S":
                out.append(sum([total[v] for v in blocks]))
                continue
            # level by level: all blocks that still contain light
            bright = [v for v in blocks if total[v]]
            opened = []
            while bright:
                inner = [v for v in bright if v < size]
                for v in bright:
                    if v >= size:
                        total[v] //= 2
                opened.append(inner)
                bright = [c for v in inner for c in (2 * v, 2 * v + 1) if total[c]]
            # repair the sums from the lamps upwards, first inside the blocks, then above them
            for inner in reversed(opened):
                for v in inner:
                    total[v] = total[2 * v] + total[2 * v + 1]
            for v in (size + x - 1, size + y - 1):
                v //= 2
                while v:
                    total[v] = total[2 * v] + total[2 * v + 1]
                    v //= 2
        print("\\n".join(map(str, out)))

    main()
    """,
    oracle="""
    n, q = map(int, input().split())
    lamp = list(map(int, input().split()))
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "H":
            lamp[x - 1:y] = [b // 2 for b in lamp[x - 1:y]]
        elif kind == "W":
            lamp[x - 1] = y
        else:
            print(sum(lamp[x - 1:y]))
    """,
    wrong=[("halves the sum of a block instead of each lamp", """
    n, q = map(int, input().split())
    lamp = list(map(int, input().split()))
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "H":
            part = lamp[x - 1:y]
            goal = sum(part) // 2
            part = [b // 2 for b in part]
            part[0] += goal - sum(part)
            lamp[x - 1:y] = part
        elif kind == "W":
            lamp[x - 1] = y
        else:
            print(sum(lamp[x - 1:y]))
    """), ("skips a lamp for ever once it was dark", """
    n, q = map(int, input().split())
    lamp = list(map(int, input().split()))
    skip = [b == 0 for b in lamp]
    for _ in range(q):
        kind, x, y = input().split()
        x, y = int(x), int(y)
        if kind == "H":
            for i in range(x - 1, y):
                if not skip[i]:
                    lamp[i] //= 2
                    skip[i] = lamp[i] == 0
        elif kind == "W":
            lamp[x - 1] = y
        else:
            print(sum(lamp[x - 1:y]))
    """)],
    hints=[
        "Can you compute the new sum of a block from its old sum alone? Try the blocks (1, 1) and (2, 0).",
        "Both blocks have sum 2. After halving, one has sum 0, the other sum 1. So a stored sum cannot be halved. You have to reach the single lamps.",
        "How many times can one lamp with brightness 10^9 really change by halving? After that, halving it again does nothing.",
        "Keep a segment tree with sums. A block with sum 0 contains only dark lamps, so you never need to enter it.",
        "H: split l … r into blocks. For each block: sum 0, skip; one lamp, halve it; otherwise open both halves. Then repair the sums of all opened blocks from the lamps upwards, and the sums above the range. W: change the lamp and the sums above. S: add up the blocks.",
        "Repair with `total[v] = total[2 * v] + total[2 * v + 1]`, once for each opened block and lower blocks first. Walking from every single lamp to the root would change the same upper sums again and again.",
    ],
    proof="Correctness: every stored sum is repaired after each change of a lamp, and skipping a block with sum 0 is safe because brightness is never negative, so all its lamps are 0 and stay 0. Cost: let Φ be the sum of the bit lengths of all lamps. At the start Φ ≤ 30n. W raises Φ by at most 30. Halving a lamp that is not 0 lowers Φ by exactly 1. So at most 30(n + q) real halvings happen. During H, a block is opened only if its sum is positive, and then it contains a lamp that is really halved. Each real halving is responsible for at most log₂ n + 1 opened blocks above it, and each opened block looks at two children and is repaired once. Outside of this, H touches only the O(log n) blocks of the range.",
    complexity="O((n + w) · log V · log n + q · log n) in total, with V = 10^9 and w commands `W`, although a single command may touch every lamp. Halving each lamp of a range one by one needs up to n · q = 4·10^10 steps. Memory O(n). Sums reach 2·10^14.",
    failure="Storing a pending \"halve\" for a whole block, as you would for \"add\". Rounding happens per lamp, so the block sum cannot be updated.",
    transfer_q="The desk gets a fourth command that doubles all lamps from l to r. Does the cost bound survive? Give a short sequence of commands that decides it.",
)


def gen_e07(rng, i):
    k = [1, 2, 3, 4, 5, 3][i % 6]
    c = [rng.choice([0, 0, 1, 1, 2, 3, 10 ** 9]) if i > 5 else rng.randint(0, 3) for _ in range(k)]
    if i < 7:
        n = rng.randint(0, 14)
    elif i < 10:
        n = rng.randint(200, 2500)
    else:
        n = rng.randint(10 ** 17, 10 ** 18)
    return f"{n} {k}\n{' '.join(map(str, c))}\n"


exercise(
    id="B10-E07", slot="guided", title="Beads by the metre", family="b10-bead-rows-far", skill="linear-recurrences", level=2420, minutes=45,
    statement="""
    A workshop threads beads onto a string until the string is exactly `n` millimetres full. Beads have whole lengths from 1 to `k` millimetres. For length `i` there are `c_i` colours in stock, and there is no shortage of any bead. If `c_i` is 0, that length does not exist.

    Two strings are different if they differ in the length or the colour of the bead at some place, counted from the left end. A string is never turned around.

    How many different full strings are possible? Print the number modulo 1,000,000,007. The empty string counts as the only full string for `n = 0`.
    """,
    input="First line `n` and `k`. Second line `c_1 … c_k`.",
    output="The number of strings modulo 1,000,000,007.",
    constraints="0 ≤ n ≤ 10^18, 1 ≤ k ≤ 100, 0 ≤ c_i ≤ 10^9",
    samples=["4 3\n1 0 2\n", "1000000000000000000 2\n1 1\n"],
    tests=["0 1\n5\n", "1 1\n0\n", "10 1\n3\n", "5 2\n0 7\n", "6 2\n0 7\n", "3 5\n1 1 1 1 1\n", "1000000000000000000 1\n2\n", "2 4\n0 0 9 9\n", "7 3\n2 1 1\n"],
    gen=gen_e07, n=12,
    solution="""
    import sys

    MOD = 10 ** 9 + 7

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        c = [x % MOD for x in data[2:2 + k]]

        def reduce(p):
            for d in range(len(p) - 1, k - 1, -1):
                top = p[d] % MOD
                if top:
                    for i in range(k):
                        p[d - 1 - i] += top * c[i]
            return [x % MOD for x in p[:k]]

        value = [1]
        for bit in bin(n)[2:]:
            square = [0] * (2 * k - 1)
            for i, a in enumerate(value):
                if a:
                    for j, b in enumerate(value):
                        square[i + j] += a * b
            if bit == "1":
                square.insert(0, 0)
            value = reduce(square)
        first = [1]
        for m in range(1, k):
            first.append(sum(c[i] * first[m - 1 - i] for i in range(m)) % MOD)
        print(sum(a * b for a, b in zip(value, first)) % MOD)

    main()
    """,
    oracle="""
    MOD = 10 ** 9 + 7
    n, k = map(int, input().split())
    c = list(map(int, input().split()))
    if n <= 3000:
        ways = [1] + [0] * n
        for length in range(n):
            for i in range(k):
                if length + i + 1 <= n:
                    ways[length + i + 1] = (ways[length + i + 1] + ways[length] * c[i]) % MOD
        print(ways[n])
    else:
        def product(x, y):
            return [[sum(a * b for a, b in zip(row, col)) % MOD for col in zip(*y)] for row in x]
        step = [c[:]] + [[int(j == i) for j in range(k)] for i in range(k - 1)]
        result = [[int(i == j) for j in range(k)] for i in range(k)]
        while n:
            if n % 2:
                result = product(result, step)
            step = product(step, step)
            n //= 2
        print(result[0][0])
    """,
    wrong=[("starts with one string for each of the first lengths", """
    MOD = 10 ** 9 + 7
    n, k = map(int, input().split())
    c = list(map(int, input().split()))
    a = [1] * k
    for m in range(k, min(n, 5000) + 1):
        a.append(sum(c[i] * a[m - 1 - i] for i in range(k)) % MOD)
    print(a[min(n, 5000)])
    """), ("ignores the order of the beads", """
    MOD = 10 ** 9 + 7
    n, k = map(int, input().split())
    c = list(map(int, input().split()))
    if n > 5000:
        n %= 5000
    ways = [1] + [0] * n
    for i in range(k):
        for _ in range(min(c[i], 5)):
            for m in range(i + 1, n + 1):
                ways[m] = (ways[m] + ways[m - i - 1]) % MOD
    print(ways[n])
    """)],
    hints=[
        "Look at the last bead of a full string. What can its length be, and what is left when you take it off?",
        "Lengths 1 (one colour) and 3 (two colours): the counts for n = 0, 1, 2, 3, 4 are 1, 1, 1, 3, 5. Check that 5 = 1·3 + 2·1.",
        "f(n) = c_1·f(n − 1) + … + c_k·f(n − k), with f(0) = 1 and f = 0 for negative lengths. Every f(n) is a fixed mixture of f(0) … f(k − 1).",
        "The mixture for n is the remainder of x^n modulo x^k − c_1·x^(k−1) − … − c_k. Compute it with repeated squaring.",
        "value = 1. For every binary digit of n from the highest: square value; if the digit is 1, shift by one position; reduce to degree below k from the top down. Compute f(0) … f(k − 1) directly. Answer: Σ value[i]·f(i).",
        "For the first terms the sum is shorter: `first[m] = Σ c[i] * first[m - 1 - i]` for i from 0 to m − 1 only.",
    ],
    proof="Taking off the last bead gives a bijection between full strings of length n ≥ 1 and pairs of a bead of length i and a full string of length n − i. This proves the recurrence with f(0) = 1. Define a linear map L on polynomials by L(x^m) = f(m). For m ≥ 0 the recurrence at m + k says L(x^m · (x^k − c_1x^(k−1) − … − c_k)) = 0. So L vanishes on every multiple of this polynomial, and L(x^n) equals L of the remainder, which is the stated mixture of f(0) … f(k − 1). Squaring and shifting follow the binary digits of n, so the exponent is n at the end. Reducing from the highest power down is complete, because each replacement creates only lower powers.",
    complexity="O(k² log n) time and O(k) memory. For k = 100 and n = 10^18 these are about 2·60·10^4 products. Matrix powers would need O(k³ log n).",
    failure="Taking 1 for all of f(1) … f(k − 1). These lengths follow the same rule with fewer terms. If c_1 = 0, f(1) is 0.",
    transfer_q="No two neighbouring beads may have the same length. Which states do you need now, and is there still a fixed rule for n?",
)


def gen_e08(rng, i):
    n = rng.randint(1, 9) if i < 11 else 1200
    colours = max(1, [2, 3, 5][i % 3]) if i < 11 else 500
    label = list(range(2, n + 1))
    rng.shuffle(label)
    label = [1] + label
    parent = [0] * (n + 1)
    for j in range(1, n):
        low = 0 if i % 3 == 0 else max(0, j - 2)
        parent[label[j]] = label[rng.randint(low, j - 1)]
    return f"{n}\n{' '.join(str(rng.randint(1, colours)) for _ in range(n))}\n{' '.join(map(str, parent[2:]))}\n"


exercise(
    id="B10-E08", slot="guided", title="Badges nobody else wears", family="b10-single-badges-below", skill="mergeable-summaries", level=2410, minutes=40,
    statement="""
    A company has `n` employees. Employee 1 is the head. Everybody else has exactly one direct boss. The *group* of an employee consists of the employee and of everybody below, at any depth.

    Every employee wears a badge in some colour. A colour is *rare* in a group if exactly one member of that group wears it.

    For every employee, find the number of rare colours in their group.
    """,
    input="First line `n`. Second line the badge colours of employees 1 to n, as integers. Third line the bosses of employees 2 to n (empty if n = 1).",
    output="`n` lines: the number of rare colours for employees 1 to n.",
    constraints="1 ≤ n ≤ 2·10^5, 1 ≤ colour ≤ 10^9. Following bosses upwards always leads to employee 1. A boss may have a larger number than the employee.",
    samples=["6\n4 7 4 9 7 7\n1 1 2 2 3\n"],
    tests=["1\n5\n", "3\n1 1 1\n1 2\n", "5\n1 2 3 4 5\n1 1 1 1\n", "5\n1 1 2 2 3\n3 1 3 4\n", "4\n8 8 9 9\n1 1 1\n", "7\n1 2 1 2 1 2 1\n1 2 3 4 5 6\n"],
    gen=gen_e08, n=13,
    solution="""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        colour = [0] + data[1:1 + n]
        boss = [0, 0] + data[1 + n:2 * n]
        below = [[] for _ in range(n + 1)]
        for v in range(2, n + 1):
            below[boss[v]].append(v)
        order = [1]
        for v in order:
            order.extend(below[v])
        bag = [None] + [{c: 1} for c in colour[1:]]
        rare = [1] * (n + 1)
        answer = [0] * (n + 1)
        for v in reversed(order):
            answer[v] = rare[v]
            up = boss[v]
            if up == 0:
                continue
            small, large, count = bag[v], bag[up], rare[up]
            if len(small) > len(large):
                small, large, count = large, small, rare[v]
            for c, k in small.items():
                old = large.get(c, 0)
                large[c] = old + k
                if old == 0:
                    count += k == 1
                elif old == 1:
                    count -= 1
            bag[up], rare[up] = large, count
            bag[v] = None
        print("\\n".join(map(str, answer[1:])))

    main()
    """,
    oracle="""
    from collections import Counter
    n = int(input())
    colour = [0] + list(map(int, input().split()))
    boss = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    groups = [[] for _ in range(n + 1)]
    for v in range(1, n + 1):
        u = v
        while u:
            groups[u].append(colour[v])
            u = boss[u]
    for v in range(1, n + 1):
        print(list(Counter(groups[v]).values()).count(1))
    """,
    wrong=[("adds the results of the groups below", """
    n = int(input())
    colour = list(map(int, input().split()))
    boss = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    total = [0] * (n + 1)
    for v in range(1, n + 1):
        u = v
        while u:
            total[u] += 1
            u = boss[u]
    print("\\n".join(map(str, total[1:])))
    """), ("counts different colours, not rare ones", """
    n = int(input())
    colour = [0] + list(map(int, input().split()))
    boss = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    seen = [set() for _ in range(n + 1)]
    for v in range(1, n + 1):
        u = v
        while u:
            seen[u].add(colour[v])
            u = boss[u]
    print("\\n".join(str(len(s)) for s in seen[1:]))
    """), ("lets a colour become rare again when it meets a third time", """
    n = int(input())
    colour = [0] + list(map(int, input().split()))
    boss = [0, 0] + (list(map(int, input().split())) if n > 1 else [])
    odd = [set() for _ in range(n + 1)]
    for v in range(1, n + 1):
        u = v
        while u:
            odd[u] ^= {colour[v]}
            u = boss[u]
    print("\\n".join(str(len(s)) for s in odd[1:]))
    """)],
    hints=[
        "A colour is rare in two different subgroups. Is it rare in the group that contains both?",
        "In the sample, employee 2 has colours 7, 9, 7. The rare ones: only 9. Employee 3 has 4 and 7, both rare. What happens to colour 7 when both groups meet at employee 1?",
        "The number of rare colours cannot be merged, but the counts per colour can. The number of rare colours changes only for colours that are moved.",
        "One dictionary colour → count per employee, plus the present number of rare colours. Always pour the smaller dictionary into the larger one.",
        "Employees in an order with bosses first, read backwards. Store the answer for v. Then choose small and large among v and the boss; start with large's rare number; for every colour in small update the count and the number; give the result to the boss.",
        "For a moved colour with k copies and `old` copies in the large one: old = 0 and k = 1 adds one rare colour, old = 1 removes one, everything else changes nothing.",
    ],
    proof="When v is handled, all groups below have been merged into its dictionary, so it holds the exact number of every colour in the group of v. This follows by induction from the leaves. The number of rare colours is kept exact: a colour that is not moved keeps its count. A moved colour with k ≥ 1 copies has old + k copies afterwards, which is 1 only for old = 0 and k = 1, and it was rare in the large dictionary only for old = 1. The update treats exactly these cases. The answer for v is read before v's dictionary is merged into the boss's, so later changes do not affect it.",
    complexity="O(n log n) expected dictionary steps, because the smaller dictionary is poured into the larger one, and O(n) memory. The order is computed with a list, so chains of 2·10^5 employees are no problem.",
    failure="Pouring the employee's dictionary into the boss's without comparing sizes. A chain of n employees then costs about n²/2 steps.",
    transfer_q="Report for each group the colour that occurs most often. Can this be kept up to date in the same way when dictionaries are merged? And if members could also leave?",
)

from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e01(rng, i):
    n = rng.randint(1, 10) if i < 11 else 300
    pieces, rows = [n], []
    for _ in range(rng.randint(0, n - 1) if i % 3 else n - 1):
        big = [p for p in pieces if p > 1]
        s = rng.choice(big)
        pieces.remove(s)
        a = rng.randint(1, s - 1) if i % 2 else s // 2
        pieces += [a, s - a]
        rows.append([a, s - a])
    if i % 4 == 3 and rows and i < 11:
        rng.shuffle(rows)
        rows[-1][0] += rng.randint(0, 1)
    return f"{n} {len(rows)}\n" + "".join(f"{a} {b}\n" for a, b in rows)


E01 = r"""
import sys

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n, q = data[0], data[1]
    log = [(data[j], data[j + 1]) for j in range(2, 2 + 2 * q, 2)]
    have = [0] * (n + 1)
    have[n] = 1
    for a, b in log:
        if a + b > n or have[a + b] == 0:
            print("IMPOSSIBLE")
            return
        have[a + b] -= 1
        have[a] += 1
        have[b] += 1
    pile = [[] for _ in range(n + 1)]       # one room of each present piece, by size
    kept, fresh = [], 1
    for size in range(1, n + 1):
        for _ in range(have[size]):
            pile[size].append(fresh)
            kept += [(v, v + 1) for v in range(fresh, fresh + size - 1)]
            fresh += size
    cut = []
    for a, b in reversed(log):
        u = pile[a].pop()
        v = pile[b].pop()
        cut.append((u, v))
        pile[a + b].append(u)
    for u, v in cut[::-1] + kept:
        print(u, v)

main()
"""

exercise(
    id="B13-E01", slot="guided", title="Only the demolition log survived", family="b13-demolition-log", skill="reverse-construction", level=3000, minutes=60,
    statement="""
    A tunnel system had `n` rooms and `n − 1` tunnels, and every room could be reached from every other. Then tunnels were blown up one after another. Each explosion split one connected part of the system into two. After each explosion the engineer wrote down only the sizes of the two new parts, first one, then the other.

    The plans are lost. From the log, reconstruct some possible system and say which tunnel was blown up each time. If no system fits the log, say so.
    """,
    input="First line `n` and `q`, the number of explosions. Then `q` lines `a b`: a part with a + b rooms was split into parts with `a` and `b` rooms.",
    output="`IMPOSSIBLE`, or `n − 1` lines `u v`, one per tunnel, with rooms numbered 1 to n. The first `q` lines are the destroyed tunnels in the order of the log, `u` on the side with `a` rooms and `v` on the side with `b` rooms. The others follow in any order. Any fitting system is accepted.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ q ≤ n − 1, 1 ≤ a, b ≤ n",
    samples=["6 3\n2 4\n1 3\n1 1\n", "5 2\n2 3\n2 2\n"],
    tests=["1 0\n", "2 1\n1 1\n", "4 0\n", "4 3\n2 2\n1 1\n1 1\n", "7 6\n3 4\n1 2\n2 2\n1 1\n1 1\n1 1\n", "3 1\n2 2\n", "6 4\n3 3\n1 2\n1 2\n2 1\n"],
    gen=gen_e01, n=12,
    solution=E01,
    oracle=r"""
    # forwards: split concrete sets of rooms, decide the inner tunnels at the very end
    n, q = map(int, input().split())
    parts, cut, fine = [list(range(1, n + 1))], [], True
    for _ in range(q):
        a, b = map(int, input().split())
        big = next((p for p in parts if len(p) == a + b), None)
        if big is None:
            fine = False
            break
        parts.remove(big)
        left, right = big[:a], big[a:]
        parts += [left, right]
        cut.append((left[-1], right[-1]))
    if not fine:
        print("IMPOSSIBLE")
    else:
        for u, v in cut:
            print(u, v)
        for p in parts:
            for v in p[1:]:
                print(p[0], v)
    """,
    checker=r"""
    def check(inp, out, expected):
        d = list(map(int, inp.split()))
        n, q = d[0], d[1]
        none = expected.split() == ["IMPOSSIBLE"]
        if none or out.split() == ["IMPOSSIBLE"]:
            return none and out.split() == ["IMPOSSIBLE"]
        try:
            x = [int(t) for t in out.split()]
        except ValueError:
            return False
        if len(x) != 2 * (n - 1) or not all(1 <= v <= n for v in x):
            return False
        group, size = list(range(n + 1)), [1] * (n + 1)

        def find(v):
            while group[v] != v:
                group[v] = group[group[v]]
                v = group[v]
            return v
        edges = list(zip(x[::2], x[1::2]))
        for j in list(range(q, n - 1)) + list(range(q - 1, -1, -1)):
            u, v = find(edges[j][0]), find(edges[j][1])
            if u == v:
                return False
            if j < q and (size[u], size[v]) != (d[2 + 2 * j], d[3 + 2 * j]):
                return False
            group[u] = v
            size[v] += size[u]
        return True
    """,
    wrong=[("never checks whether a part of the needed size exists", r"""
    import sys
    data = list(map(int, sys.stdin.read().split()))
    n, q = data[:2]
    sys.setrecursionlimit(10000)
    parts, cut = [list(range(1, n + 1))], []
    for j in range(2, 2 + 2 * q, 2):
        a, b = data[j], data[j + 1]
        big = max(parts, key=len)
        parts.remove(big)
        parts += [big[:a] or big, big[a:] or big]
        cut.append((parts[-2][-1], parts[-1][-1]))
    for u, v in cut:
        print(u, v)
    for p in parts:
        for v in p[1:]:
            print(p[0], v)
    """), ("prints the destroyed tunnels in the order in which they were rebuilt", swap(E01, "cut[::-1] + kept", "cut + kept")),
           ("uses the same part twice when both halves have equal size", swap(E01, "u = pile[a].pop()\n        v = pile[b].pop()", "u = pile[a][-1]\n        v = pile[b].pop()\n        if a != b:\n            pile[a].pop()")),
           ],
    hints=[
        "Forget the tunnels for a moment. Which information about the parts can you follow through the log, line by line?",
        "Take n = 6 with the log 2 4, 1 3, 1 1. The sizes develop as {6}, {2, 4}, {2, 1, 3}, then 1 1 splits the part of size 2. The final sizes are 1, 1, 1, 3. Now play the log backwards.",
        "Backwards, each explosion becomes the building of one tunnel between two parts. Only their sizes matter. Parts of equal size can stand in for each other.",
        "Keep one stack of parts per size. A part is represented by any one of its rooms, because a tunnel may start in any room.",
        "Forward pass: count the parts per size, and report IMPOSSIBLE when a + b is missing. Then create the final parts, for example as simple rows of rooms. Backward pass: take a part of size a and a part of size b, join them, and put the result on the stack for a + b.",
        "In the backward pass: `u = pile[a].pop(); v = pile[b].pop()`. For a = b this takes two different parts, because the first one has already left the stack.",
    ],
    proof="""
    **Sizes are forced.** Let M_i be the collection of part sizes after i explosions. M_0 = {n}. The i-th line removes a + b and adds a and b. So M_i depends only on the log. If a + b is missing in M_{i−1}, no system fits. This is the only reason for IMPOSSIBLE, as the construction shows.

    **Construction backwards.** Claim: after undoing the explosions q, q−1, …, i+1 we hold a collection of trees whose sizes are exactly M_i, and blowing up the chosen tunnels in the order i+1, …, q would produce the log lines i+1, …, q. For i = q we create the parts as rows with the sizes M_q, and nothing is left to show. For the step to i−1, M_i contains a and b (for a = b twice), because line i has just put them there. We join a tree of size a with a different tree of size b by one tunnel. The sizes are now M_i − {a, b} + {a + b} = M_{i−1}. Blowing up this tunnel first gives back the trees from before, with sizes a and b on the correct sides, and the remaining lines follow by the claim.

    At i = 0 there is one tree with n rooms. It has n − 1 tunnels, and all q log lines come true in order.
    """,
    complexity="O(n + q) time and memory. Each room and each tunnel is created once, and each stack operation is O(1).",
    failure="Trying to draw the tree forwards. At the first explosion you would have to decide where the tunnel runs, long before you know which parts will be split later.",
    transfer_q="The log now also names one room next to each explosion. Which argument breaks, and what must be stored for each part instead of its size?",
)


def gen_e02(rng, i):
    n = rng.randint(1, 4) if i < 11 else 40
    top = [1, 3, 7][i % 3] if i < 11 else 2 ** 60 - 1
    if i == 11:
        base = [rng.randint(0, top) for _ in range(9)]
        row = []
        for _ in range(n):
            x = 0
            for b in base:
                x ^= b * rng.randint(0, 1)
            row.append(x)
    else:
        row = [rng.randint(0, top) for _ in range(n)]
    if n == 4 and top == 7:
        row[3] &= 3
        row = [x & 3 for x in row]
    return f"{n}\n{' '.join(map(str, row))}\n"


exercise(
    id="B13-E02", slot="guided", title="How many displays can appear?", family="b13-register-orbit", skill="novel-invariants", level=3000, minutes=60,
    statement="""
    An old computer shows `n` registers in a row. Each holds a whole number. There is one kind of instruction: choose two different positions `i` and `j`, and replace the number in register `i` by the XOR of the numbers in registers `i` and `j`. Register `j` keeps its number.

    A display is the row of all `n` numbers in order. How many different displays can appear, starting from the given one and using any number of instructions? The starting display counts too.
    """,
    input="First line `n`. Second line the numbers `r_1 … r_n`.",
    output="The number of displays modulo 1,000,000,007.",
    constraints="1 ≤ n ≤ 2·10^5, 0 ≤ r_i < 2^60",
    samples=["2\n1 2\n", "3\n5 5 0\n"],
    tests=["1\n7\n", "1\n0\n", "3\n0 0 0\n", "2\n6 6\n", "3\n1 2 3\n", "3\n1 2 4\n", "4\n1 1 1 1\n"],
    gen=gen_e02, n=13,
    solution=r"""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n = data[0]
        MOD = 1_000_000_007
        basis = [0] * 60
        rank = 0
        for x in data[1:1 + n]:
            while x:
                top = x.bit_length() - 1
                if basis[top] == 0:
                    basis[top] = x
                    rank += 1
                    break
                x ^= basis[top]
        rows = pow(2, n, MOD)
        answer = 1
        for i in range(rank):
            answer = answer * (rows - pow(2, i, MOD)) % MOD
        print(answer)

    main()
    """,
    oracle=r"""
    n = int(input())
    start = tuple(map(int, input().split()))
    if n <= 4:
        seen, todo = {start}, [start]
        for d in todo:
            for i in range(n):
                for j in range(n):
                    if i != j:
                        e = d[:i] + (d[i] ^ d[j],) + d[i + 1:]
                        if e not in seen:
                            seen.add(e)
                            todo.append(e)
        print(len(seen) % (10 ** 9 + 7))
    else:
        # rank by elimination on columns (bits), then count ordered lists row by row:
        # ways[d] = number of prefixes of the display whose numbers span d dimensions
        M = 10 ** 9 + 7
        columns = [sum((x >> b & 1) << i for i, x in enumerate(start)) for b in range(60)]
        r = 0
        while any(columns):
            p = next(c for c in columns if c)
            low = p & -p
            columns = [c ^ p if c & low else c for c in columns]
            r += 1
        ways = [1] + [0] * r
        for _ in range(n):
            ways = [(ways[d] * 2 ** d + (ways[d - 1] * (2 ** r - 2 ** (d - 1)) if d else 0)) % M for d in range(r + 1)]
        print(ways[r])
    """,
    wrong=[("counts every row of numbers from the span, also those that lost information", r"""
    n = int(input())
    basis = []
    for x in map(int, input().split()):
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
    print(pow(2, n * len(basis), 10 ** 9 + 7))
    """), ("only counts the orders of the numbers", r"""
    from math import factorial
    from collections import Counter
    n = int(input())
    a = list(map(int, input().split()))
    r = factorial(n)
    for c in Counter(a).values():
        r //= factorial(c)
    print(r % (10 ** 9 + 7))
    """), ("mixes up the number of registers and the rank", r"""
    n = int(input())
    basis = []
    for x in map(int, input().split()):
        for b in basis:
            x = min(x, x ^ b)
        if x:
            basis.append(x)
    r, t = len(basis), 1
    for i in range(r):
        t = t * (2 ** r - 2 ** i)
    print(t % (10 ** 9 + 7))
    """)],
    hints=[
        "Which displays can certainly not appear? Look for something that an instruction can neither create nor destroy.",
        "Write down all displays that appear from 1 2. There are six: every ordered pair of different numbers from {1, 2, 3}. Now try 5 5 0 and then 1 2 3 with a short program.",
        "Collect all numbers that can be made as XOR of some registers. An instruction does not change this set. The same instruction twice undoes itself.",
        "The set is a vector space over 0 and 1. Its dimension r comes from a basis with one number per leading bit. The remaining question: can every display with the same set be reached?",
        "Yes. From any display you can reach a tidy form by elimination, and all instructions can be undone. So count rows of n numbers that together produce a given space of dimension r.",
        "Write such a row as a table with n rows and r columns of bits. It produces the whole space exactly when its r columns are independent: (2^n − 1)(2^n − 2)(2^n − 4)… with r factors.",
    ],
    proof="""
    **Invariant.** Let V be the set of all XOR combinations of the registers. Replacing r_i by r_i ⊕ r_j gives numbers that lie in V, so the new set is contained in V. The same instruction again restores r_i, so V is contained in the new set. Hence V never changes.

    **Every display with the same V is reached.** Three instructions exchange two registers: i ← i⊕j, j ← j⊕i, i ← i⊕j. So Gaussian elimination can be carried out with instructions. It turns any display with span V into the tidy display b₁, …, b_r, 0, …, 0, where b₁, …, b_r is the reduced basis of V, which depends on V only. Since each instruction can be undone, two displays with the same V reach each other through the tidy one. For n = 1 there is no instruction, and the only display with the same V is the start itself.

    **Counting.** Fix the basis of V. A display is then an n × r table of bits: row i says how r_i is combined from the basis. The display spans V exactly when the table has rank r, that is, when its r columns are independent vectors with n bits. The first column can be anything except 0: 2^n − 1 choices. Column i+1 must avoid the 2^i combinations of the earlier ones: 2^n − 2^i choices. The product over i = 0 … r−1 is the answer. For r = 0 it is 1.
    """,
    complexity="O(n·60) time for the basis and O(60) memory beyond the input.",
    failure="Counting all rows with numbers from V. Displays such as 0 0 0 use only numbers from V, but they can never be reached, because no instruction loses information.",
    transfer_q="A second instruction is added: set a register to 0. Which displays can appear now, and is their number still given by a product?",
    cpp=r"""
    #include <array>
    #include <bit>
    #include <cstdint>
    #include <iostream>

    int main() {
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        constexpr std::uint64_t MOD = 1'000'000'007;
        int n;
        if (!(std::cin >> n)) return 1;
        std::array<std::uint64_t, 64> basis{};
        int rank = 0;
        std::uint64_t rows = 1;
        for (int i = 0; i < n; ++i) {
            rows = rows * 2 % MOD;
            std::uint64_t x;
            std::cin >> x;
            while (x != 0) {
                const int top = std::bit_width(x) - 1;
                if (basis[top] == 0) {
                    basis[top] = x;
                    ++rank;
                    break;
                }
                x ^= basis[top];
            }
        }
        std::uint64_t answer = 1, power = 1;
        for (int i = 0; i < rank; ++i) {
            answer = answer * ((rows + MOD - power) % MOD) % MOD;
            power = power * 2 % MOD;
        }
        std::cout << answer << '\n';
    }
    """,
    rust=r"""
    use std::io::{self, Read};

    const MOD: u64 = 1_000_000_007;

    fn main() {
        let mut text = String::new();
        io::stdin().read_to_string(&mut text).expect("input");
        let mut it = text.split_ascii_whitespace().map(|t| t.parse::<u64>().expect("integer"));
        let n = it.next().expect("n") as usize;
        let mut basis = [0_u64; 64];
        let mut rank = 0;
        let mut rows = 1_u64;
        for mut x in it.take(n) {
            rows = rows * 2 % MOD;
            while x != 0 {
                let top = 63 - x.leading_zeros() as usize;
                if basis[top] == 0 {
                    basis[top] = x;
                    rank += 1;
                    break;
                }
                x ^= basis[top];
            }
        }
        let (mut answer, mut power) = (1_u64, 1_u64);
        for _ in 0..rank {
            answer = answer * ((rows + MOD - power) % MOD) % MOD;
            power = power * 2 % MOD;
        }
        println!("{answer}");
    }
    """,
)


def gen_e03(rng, i):
    k = rng.randint(1, 4) if i < 12 else 2
    n = rng.randint(k, 11) if i < 12 else 45
    pts = set()
    centres = [(rng.randint(0, 40), rng.randint(0, 40)) for _ in range(k)]
    while len(pts) < n:
        if i % 3 == 0:
            pts.add((rng.randint(0, 9), rng.randint(0, 9)))
        else:
            x, y = rng.choice(centres)
            pts.add((x + rng.randint(-2, 2), y + rng.randint(-2, 2)))
    pts = list(pts)
    rng.shuffle(pts)
    return f"{n} {k}\n" + "".join(f"{x} {y}\n" for x, y in pts)


exercise(
    id="B13-E03", slot="guided", title="Never more than twice the best", family="b13-factor-two-clinics", skill="extremal-principle", level=3000, minutes=55,
    statement="""
    A region has `n` villages at different places on a map grid. Travel follows the grid: the distance between (x, y) and (u, v) is |x − u| + |y − v|. The region will build clinics in `k` of the villages. The reach of a plan is the largest distance from any village to its nearest clinic.

    Finding the smallest possible reach is far too slow for this many villages. The ministry accepts any plan whose reach is **at most twice** the smallest possible one, provided that you can guarantee it.

    Choose `k` villages.
    """,
    input="First line `n` and `k`. Then `n` lines `x y`.",
    output="The numbers of `k` different villages on one line, in any order. Any plan within the factor of two is accepted.",
    constraints="1 ≤ k ≤ n ≤ 2·10^5, k ≤ 50, |x|, |y| ≤ 10^9, all places are different",
    samples=["6 2\n0 0\n1 0\n0 2\n9 9\n10 9\n9 7\n"],
    tests=["1 1\n5 5\n", "3 3\n0 0\n1 1\n2 2\n", "5 1\n0 0\n10 0\n5 0\n4 0\n6 0\n", "7 3\n0 0\n1 0\n2 0\n3 0\n4 0\n100 0\n200 0\n",
           "8 2\n0 0\n0 1\n1 0\n1 1\n50 50\n50 51\n51 50\n1000000000 -1000000000\n"],
    gen=gen_e03, n=13,
    solution=r"""
    import sys

    def main():
        data = list(map(int, sys.stdin.buffer.read().split()))
        n, k = data[0], data[1]
        xs, ys = data[2::2], data[3::2]
        chosen = [0]
        near = [abs(x - xs[0]) + abs(y - ys[0]) for x, y in zip(xs, ys)]
        while len(chosen) < k:
            far = max(range(n), key=near.__getitem__)
            chosen.append(far)
            a, b = xs[far], ys[far]
            near = [min(d, abs(x - a) + abs(y - b)) for d, x, y in zip(near, xs, ys)]
        print(*[c + 1 for c in chosen])

    main()
    """,
    oracle=r"""
    from itertools import combinations
    n, k = map(int, input().split())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    d = [[abs(a - c) + abs(b - e) for c, e in p] for a, b in p]
    best = min(combinations(range(n), k), key=lambda g: max(min(d[c][v] for c in g) for v in range(n)))
    print(*[c + 1 for c in best])
    """,
    checker=r"""
    def check(inp, out, expected):
        from itertools import combinations
        d = list(map(int, inp.split()))
        n, k = d[0], d[1]
        p = list(zip(d[2::2], d[3::2]))
        try:
            got = [int(x) for x in out.split()]
        except ValueError:
            return False
        if len(got) != k or len(set(got)) != k or not all(1 <= g <= n for g in got):
            return False
        far = [[abs(a - c) + abs(b - e) for c, e in p] for a, b in p]

        def reach(group):
            return max(min(far[c][v] for c in group) for v in range(n))
        best = min(reach(g) for g in combinations(range(n), k))
        return reach([g - 1 for g in got]) <= 2 * best
    """,
    wrong=[("builds in the first k villages of the list", r"""
    n, k = map(int, input().split())
    print(*range(1, k + 1))
    """), ("sorts the villages and takes evenly spaced ones", r"""
    n, k = map(int, input().split())
    p = sorted((tuple(map(int, input().split())), i + 1) for i in range(n))
    print(*[p[(2 * j + 1) * n // (2 * k)][1] for j in range(k)])
    """), ("takes the k villages farthest from the centre of the map", r"""
    n, k = map(int, input().split())
    p = [tuple(map(int, input().split())) for _ in range(n)]
    cx, cy = sum(x for x, _ in p) / n, sum(y for _, y in p) / n
    print(*sorted(range(1, n + 1), key=lambda i: -abs(p[i - 1][0] - cx) - abs(p[i - 1][1] - cy))[:k])
    """)],
    hints=[
        "You cannot compute the smallest reach. So how could you ever prove that a plan is at most twice as bad? You need a reason why *every* plan must have a certain reach.",
        "Suppose you find k + 1 villages that are pairwise at least 10 apart. Whatever k clinics are built, two of these villages use the same clinic. What does the triangle inequality say?",
        "Then every plan has a reach of at least 5. So you want a plan whose reach is r, together with k + 1 villages that are pairwise at least r apart.",
        "Choose the clinics one after another, and always take an extreme village: the one that is farthest from all clinics chosen so far.",
        "Start with any village. Store for each village the distance to its nearest clinic. Repeat k − 1 times: take the village with the largest stored distance as the next clinic and update all distances.",
        "The update is `near[v] = min(near[v], distance(v, new clinic))`. No sorting and no pair table is needed.",
    ],
    proof="""
    Let r be the reach of the computed plan and z a village at distance r from its nearest clinic. If r = 0 there is nothing to show.

    **The k + 1 villages are far apart.** Consider the k clinics c₁, …, c_k in the order of their choice, and z. Take c_i and c_j with i < j. When c_j was chosen it had the largest distance to the clinics c₁ … c_{j−1}. The village z was available at that moment, and its distance to these clinics was at least r, because more clinics can only make it smaller. So c_j was at least r away from c_i. The village z is at least r away from every clinic by definition. So all pairs among the k + 1 villages have distance at least r.

    **Every plan has a reach of at least r/2.** Let any k clinics be given. Each of the k + 1 villages has a nearest clinic, so two of them, p and q, share a clinic c. By the triangle inequality r ≤ d(p, q) ≤ d(p, c) + d(c, q). One of the two terms is at least r/2.

    So the smallest possible reach is at least r/2, and our plan is within the factor of two. The chosen villages are different: as long as fewer than k ≤ n clinics exist, some village has a positive distance, and a chosen one has distance 0.
    """,
    complexity="O(n·k) time, at most 10^7 distance computations, and O(n) memory.",
    failure="Looking for the plan with the best reach and getting lost in special cases. The task asks for a guarantee, and a guarantee needs a lower bound for all other plans.",
    transfer_q="Clinics may now stand anywhere on the grid, not only in villages. Does the same program still guarantee the factor of two? Check each line of the proof.",
)

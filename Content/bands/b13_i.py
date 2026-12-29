from authoring import exercise


def swap(code, old, new):
    """One small edit to a correct program. Fails loudly when the edit does not apply."""
    assert code.count(old) >= 1, old
    return code.replace(old, new, 1)


def gen_e16(rng, i):
    rows = []
    for _ in range(4):
        if i < 8:
            rows.append((rng.randint(1, 60), rng.randint(1, 9), rng.randint(1, 9)))
        elif i < 11:
            rows.append((rng.randint(10 ** 5, 10 ** 12), rng.randint(1, 60), rng.randint(1, 60)))
        else:
            a = rng.randint(1, 10 ** 9)
            rows.append((rng.randint(10 ** 17, 10 ** 18), a, rng.choice([a, max(1, a // 7), min(10 ** 9, a * 3)])))
    return f"{len(rows)}\n" + "".join("%d %d %d\n" % r for r in rows)


E16 = r"""
def enough(n, a, b, budget):
    # can `budget` handle n numbers? a <= b
    total, j = 0, 0
    while j * b <= budget:
        i = (budget - j * b) // a           # at most this many cheap replies together with j dear ones
        ways = 1
        for t in range(1, j + 2):           # ways = C(i + j + 1, j + 1), built from left to right
            ways = ways * (i + t) // t
            if ways >= n:
                return True
        total += ways
        if total >= n:
            return True
        j += 1
    return False

def main():
    for _ in range(int(input())):
        n, a, b = map(int, input().split())
        a, b = min(a, b), max(a, b)
        low, high = 0, 60 * b
        while low < high:
            mid = (low + high) // 2
            if enough(n, a, b, mid):
                high = mid
            else:
                low = mid + 1
        print(low)

main()
"""

exercise(
    id="B13-E16", slot="checkpoint", title="Answers with different prices", family="b13-uneven-answers", skill="adversary-bounds", level=3040, minutes=75,
    statement="""
    A clerk has hidden one of `n` files in a row of drawers with the numbers 1 to `n`. You name a drawer. The clerk replies in one of three ways:

    - "Here it is." This reply is free, and the search is over.
    - "Further down", so the file has a smaller number. This reply costs `a`.
    - "Further up", so the file has a larger number. This reply costs `b`.

    You must continue until the clerk says "Here it is". Which total cost can you guarantee, no matter where the file is, if you ask in the best possible way?
    """,
    input="First line the number of cases `t`. Then `t` lines `n a b`.",
    output="For each case the smallest cost that is always enough.",
    constraints="1 ≤ t ≤ 200, 1 ≤ n ≤ 10^18, 1 ≤ a, b ≤ 10^9",
    samples=["4\n1 5 7\n2 5 7\n3 5 7\n6 1 3\n"],
    tests=["3\n1000000000000000000 1 1\n1000000000000000000 1000000000 1\n1000000000000000000 1000000000 1000000000\n", "4\n7 1 1\n8 1 1\n10 1 10\n12 10 1\n", "3\n576460752303423488 1 1\n576460752303423487 1 1\n999999999999999999 999999999 1000000000\n", "2\n2 1000000000 1\n2 1 1000000000\n"],
    gen=gen_e16, n=14,
    solution=E16,
    oracle=r"""
    from heapq import heappush, heappop
    from math import comb

    def by_table(n, a, b):
        cost = [0, 0]
        for size in range(2, n + 1):
            cost.append(min(max((a + cost[g - 1]) if g > 1 else 0, (b + cost[size - g]) if g < size else 0) for g in range(1, size + 1)))
        return cost[n]

    def by_levels(n, a, b):
        # all costs i*a + j*b in rising order, each with the number of reply lists that have i and j of each kind
        heap, seen, total = [(0, 0, 0)], {(0, 0)}, 0
        while True:
            c, i, j = heappop(heap)
            total += comb(i + j, i)
            if total >= n:
                return c
            for x, y in ((i + 1, j), (i, j + 1)):
                if (x, y) not in seen:
                    seen.add((x, y))
                    heappush(heap, (x * a + y * b, x, y))

    def by_jumps(n, a, b):
        # rows of equal j: search the cost with exact sums of whole rows
        a, b = min(a, b), max(a, b)
        low, high = -1, 60 * b
        while high - low > 1:
            mid = (low + high) // 2
            if sum(comb((mid - j * b) // a + j + 1, j + 1) for j in range(mid // b + 1)) >= n:
                high = mid
            else:
                low = mid
        return high

    for _ in range(int(input())):
        n, a, b = map(int, input().split())
        if n <= 60:
            print(by_table(n, a, b))
        elif max(a, b) <= 60 * min(a, b):
            print(by_levels(n, a, b))
        else:
            print(by_jumps(n, a, b))
    """,
    wrong=[("always asks for the middle drawer", r"""
    from functools import lru_cache
    for _ in range(int(input())):
        n, a, b = map(int, input().split())

        @lru_cache(maxsize=None)
        def cost(size):
            if size <= 1:
                return 0
            down = (size - 1) // 2
            up = size - 1 - down
            return max(a + cost(down) if down else 0, b + cost(up))
        print(cost(n))
    """), ("assumes that the last drawer need not be named, so one drawer more fits", swap(E16, "enough(n, a, b, mid)", "enough(max(1, n - 1), a, b, mid)")),
           ("counts pairs (i, j) instead of orders of replies", r"""
    for _ in range(int(input())):
        n, a, b = map(int, input().split())
        a, b = min(a, b), max(a, b)
        low, high = 0, 2 * 10 ** 27
        while low < high:
            mid = (low + high) // 2
            total = 0
            j = 0
            while j * b <= mid and total < n and j < 3000:
                total += (mid - j * b) // a + 1
                j += 1
            if total >= n:
                high = mid
            else:
                low = mid + 1
        print(low)
    """)],
    hints=[
        "Turn the question around: with a fixed budget C, how many drawers can be handled at most?",
        "Let a = 5, b = 7. With C < 5 only one drawer can be handled. With C = 5 it is two drawers: name the upper one first. With C = 7 three are possible.",
        "Let N(C) be this number. The first question splits the row: below it at most N(C − a) drawers, above it at most N(C − b). So N(C) = 1 + N(C − a) + N(C − b), and N is 0 for negative budgets.",
        "The clerk can force this bound. Unfolded, N(C) is the number of lists of the replies *down* and *up* with total cost at most C. Different drawers belong to different lists.",
        "Count lists with j expensive replies: there are at most i = ⌊(C − j·b)/a⌋ cheap ones, and all counts from 0 to i are allowed. The sum of C(x + j, j) for x = 0 … i is C(i + j + 1, j + 1). Search for the smallest C with N(C) ≥ n.",
        "Let b be the larger price. A budget of 60·b always suffices, so j stays at most 60. Build each binomial as `ways = ways * (i + t) // t` and stop as soon as it reaches n. In C++ or Rust use 128 bits for the product.",
    ],
    proof="""
    Let N(C) be the greatest number of drawers for which a guaranteed cost of C is possible, with N(C) = 0 for C < 0.

    **Recurrence.** For C ≥ 0 let the first question leave x drawers below and y above. If the clerk says *down*, a is paid, and the x drawers must be handled with C − a. So x ≤ N(C − a), and in the same way y ≤ N(C − b). If a group is empty, the reply cannot come, which agrees with N ≥ 0. So N(C) ≤ 1 + N(C − a) + N(C − b). Equality is reached by splitting in exactly this way. A smaller number of drawers can be handled as well: leave out the missing ones in the plan.

    This is also the statement about the clerk as an opponent: if n > N(C), then for every question one side is too large for its remaining budget, and the clerk sends you there.

    **Counting.** Let S(C) be the number of finite lists of replies *down* and *up*, including the empty one, with total cost at most C. The empty list counts 1. The others begin with *down* or *up*. So S fulfils the same recurrence with the same start, and N = S.

    Let a ≤ b. Lists with j times *up* and x times *down* number C(x + j, j), and x may run from 0 to i = ⌊(C − jb)/a⌋. The sum over x is C(i + j + 1, j + 1): choose the place of the last of j + 1 marks in a row of i + j + 1 places. So N(C) = Σ_j C(i_j + j + 1, j + 1) over all j with jb ≤ C.

    **Search.** N never falls. For C = 60b all lists of at most 60 replies fit, so N(60b) ≥ 2^61 − 1 > 10^18. The program finds the smallest C with N(C) ≥ n. During the construction of a binomial the values C(i + t, t) rise with t, and each division is exact. So stopping early when n is reached is right, and products stay below 10^18 · (6·10^10 + 61) < 2^127.
    """,
    complexity="About 36 search steps, each with at most 61²/2 short multiplications: around 7·10^4 operations per case. O(1) memory.",
    failure="A table over budgets. The budget can reach 6·10^10. Another trap is to split the row in the ratio of the prices, which is only right in the limit.",
    transfer_q="The reply \"Here it is\" now costs c. Why does the answer change by exactly c for n = 1, and what happens for larger n?",
    cpp=r"""
#include <cstdio>
#include <algorithm>
using namespace std;
typedef unsigned long long u64;
typedef unsigned __int128 u128;

static bool enough(u64 n, u64 a, u64 b, u64 budget) {
    u128 total = 0;
    for (u64 j = 0; j * b <= budget; j++) {
        u64 i = (budget - j * b) / a;
        u128 ways = 1;
        for (u64 t = 1; t <= j + 1; t++) {
            ways = ways * (i + t) / t;
            if (ways >= n) return true;
        }
        total += ways;
        if (total >= n) return true;
    }
    return false;
}

int main() {
    int t;
    if (scanf("%d", &t) != 1) return 0;
    while (t--) {
        u64 n, a, b;
        if (scanf("%llu %llu %llu", &n, &a, &b) != 3) return 0;
        if (a > b) swap(a, b);
        u64 low = 0, high = 60 * b;
        while (low < high) {
            u64 mid = (low + high) / 2;
            if (enough(n, a, b, mid)) high = mid;
            else low = mid + 1;
        }
        printf("%llu\n", low);
    }
}
""",
    rust=r"""
use std::io::{self, Read};

fn enough(n: u64, a: u64, b: u64, budget: u64) -> bool {
    let mut total: u128 = 0;
    let mut j: u64 = 0;
    while j * b <= budget {
        let i = (budget - j * b) / a;
        let mut ways: u128 = 1;
        for t in 1..=(j + 1) {
            ways = ways * (i + t) as u128 / t as u128;
            if ways >= n as u128 {
                return true;
            }
        }
        total += ways;
        if total >= n as u128 {
            return true;
        }
        j += 1;
    }
    false
}

fn main() {
    let mut text = String::new();
    io::stdin().read_to_string(&mut text).unwrap();
    let mut num = text.split_ascii_whitespace().map(|x| x.parse::<u64>().unwrap());
    let t = num.next().unwrap();
    for _ in 0..t {
        let n = num.next().unwrap();
        let x = num.next().unwrap();
        let y = num.next().unwrap();
        let (a, b) = (x.min(y), x.max(y));
        let (mut low, mut high) = (0u64, 60 * b);
        while low < high {
            let mid = (low + high) / 2;
            if enough(n, a, b, mid) {
                high = mid;
            } else {
                low = mid + 1;
            }
        }
        println!("{}", low);
    }
}
""",
)


def gen_e17(rng, i):
    n = rng.randint(2, 9) if i < 11 else 200
    q = 14 if i < 11 else 400
    chain = i % 3 == 0
    rows = [f"{v} {rng.randint(max(1, v - 2) if chain else 1, v - 1)} {rng.randint(0, 9) if i % 4 else rng.randint(1, 10 ** 9)}\n" for v in range(2, n + 1)]
    ask = [f"{'M' if rng.random() < 0.55 else 'Q'} {rng.randint(1, n)}\n" for _ in range(q)]
    return f"{n} {q}\n" + "".join(rows) + "".join(ask)


E17 = r"""
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n, q = int(data[0]), int(data[1])
    near = [[] for _ in range(n + 1)]
    for j in range(2, 2 + 3 * (n - 1), 3):
        a, b, w = int(data[j]), int(data[j + 1]), int(data[j + 2])
        near[a].append((b, w))
        near[b].append((a, w))
    depth = [0] * (n + 1)
    place = [0] * (n + 1)                   # number of the village in the order of the first visit
    parent = [0] * (n + 1)
    order, work = [], [1]
    while work:
        v = work.pop()
        place[v] = len(order)
        order.append(v)
        for w, c in near[v]:
            if w != parent[v]:
                parent[w] = v
                depth[w] = depth[v] + c
                work.append(w)
    # table[k][i]: first visited parent among the villages order[i .. i + 2^k - 1]
    table = [[place[parent[v]] if v != 1 else 0 for v in order]]
    while 2 << (len(table) - 1) <= n:
        last, half = table[-1], 1 << (len(table) - 1)
        table.append([min(last[i], last[i + half]) for i in range(n - 2 * half + 1)])

    def dist(a, b):
        if a == b:
            return 0
        i, j = place[a], place[b]
        if i > j:
            i, j = j, i
        k = (j - i).bit_length() - 1
        top = order[min(table[k][i + 1], table[k][j - (1 << k) + 1])]
        return depth[a] + depth[b] - 2 * depth[top]

    size = 1
    while size < n:
        size *= 2
    ends = [None] * (2 * size)              # two crews that are farthest apart, with their distance

    def join(x, y):
        if x is None or y is None:
            return x or y
        best = x if x[0] >= y[0] else y
        for a in x[1:]:
            for b in y[1:]:
                d = dist(a, b)
                if d > best[0]:
                    best = (d, a, b)
        return best

    out = []
    at = 2 + 3 * (n - 1)
    for j in range(at, at + 2 * q, 2):
        v = int(data[j + 1])
        if data[j] == b"M":
            i = size + v - 1
            ends[i] = (0, v, v) if ends[i] is None else None
            i //= 2
            while i:
                ends[i] = join(ends[2 * i], ends[2 * i + 1])
                i //= 2
        elif ends[1] is None:
            out.append(-1)
        else:
            out.append(max(dist(v, ends[1][1]), dist(v, ends[1][2])))
    print("\n".join(map(str, out)))

main()
"""

exercise(
    id="B13-E17", slot="checkpoint", title="How far is the last crew", family="b13-farthest-crew", skill="simpler-structure", level=3000, minutes=75,
    statement="""
    Villages in a valley are connected by `n − 1` roads with given lengths, so that there is exactly one route between any two villages. Repair crews are on duty in some villages. At the beginning there is none.

    Two kinds of events happen:

    - `M v`: if a crew is on duty in village `v`, it leaves. Otherwise a crew arrives there.
    - `Q v`: the head office asks for the distance from village `v` to the crew that is farthest away.
    """,
    input="First line `n` and `q`. Then `n − 1` lines `a b w`: a road of length `w` between `a` and `b`. Then `q` lines with the events.",
    output="For each `Q` one line with the distance, or `-1` if no crew is on duty.",
    constraints="1 ≤ n, q ≤ 10^5, 0 ≤ w ≤ 10^9. There is at least one `Q`.",
    samples=["5 7\n1 2 3\n2 3 4\n2 4 1\n4 5 6\nQ 1\nM 3\nQ 3\nM 5\nQ 1\nM 3\nQ 4\n"],
    tests=["1 3\nQ 1\nM 1\nQ 1\n", "4 8\n1 2 0\n2 3 0\n3 4 0\nM 1\nM 4\nQ 2\nM 1\nM 4\nQ 2\nM 2\nQ 4\n", "7 9\n1 2 5\n1 3 5\n1 4 5\n2 5 1\n3 6 2\n4 7 3\nM 5\nM 6\nM 7\nQ 7\nQ 1\nM 7\nQ 7\nM 6\nQ 5\n",
           "6 9\n1 2 1\n2 3 1\n3 4 1\n4 5 1\n5 6 1\nM 1\nM 6\nM 3\nQ 3\nM 6\nQ 6\nM 1\nQ 1\nQ 3\n"],
    gen=gen_e17, n=13,
    solution=E17 + "\n",
    oracle=r"""
    n, q = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b, w = map(int, input().split())
        near[a].append((b, w)); near[b].append((a, w))
    crews = set()
    for _ in range(q):
        kind, v = input().split()
        v = int(v)
        if kind == "M":
            crews ^= {v}
        else:
            far, work = -1, [(v, 0, 0)]
            while work:
                x, came, d = work.pop()
                if x in crews and d > far:
                    far = d
                work += [(y, x, d + w) for y, w in near[x] if y != came]
            print(far)
    """,
    wrong=[("keeps the old farthest pair when one of its crews leaves", r"""
    n, q = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b, w = map(int, input().split())
        near[a].append((b, w)); near[b].append((a, w))

    def far_from(v):
        d = {v: 0}
        work = [v]
        while work:
            x = work.pop()
            for y, w in near[x]:
                if y not in d:
                    d[y] = d[x] + w
                    work.append(y)
        return d

    crews, pair = set(), None
    for _ in range(q):
        kind, v = input().split()
        v = int(v)
        if kind == "M":
            crews ^= {v}
            if not crews:
                pair = None
            elif v in crews:
                if pair is None:
                    pair = (v, v)
                else:
                    d = far_from(v)
                    a, b = pair
                    old = far_from(a)[b]
                    if max(d[a], d[b]) > old:
                        pair = (v, a if d[a] >= d[b] else b)
        else:
            print(-1 if pair is None else max(far_from(v)[pair[0]], far_from(v)[pair[1]]))
    """), ("joins two groups by comparing only their own farthest pairs", swap(E17, "        for a in x[1:]:\n            for b in y[1:]:\n                d = dist(a, b)\n                if d > best[0]:\n                    best = (d, a, b)\n", "")),
           ("remembers only the crew farthest from village 1", r"""
    n, q = map(int, input().split())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b, w = map(int, input().split())
        near[a].append((b, w)); near[b].append((a, w))

    def far_from(v):
        d = {v: 0}
        work = [v]
        while work:
            x = work.pop()
            for y, w in near[x]:
                if y not in d:
                    d[y] = d[x] + w
                    work.append(y)
        return d

    base, crews = far_from(1), set()
    for _ in range(q):
        kind, v = input().split()
        v = int(v)
        if kind == "M":
            crews ^= {v}
        else:
            print(far_from(v)[max(crews, key=lambda c: (base[c], -c))] if crews else -1)
    """)],
    hints=[
        "The question looks as if it needed information about every village. Suppose you may remember only two crews. Which two would you choose?",
        "Draw a path with crews at both ends and one in the middle. For which villages is the middle crew the farthest? Then add side branches.",
        "Let A and B be the two crews with the greatest distance from each other. Show: for every village, the farthest crew is A or B (or one at the same distance).",
        "So only the farthest pair must be kept up to date. Suppose two groups of crews are given with their farthest pairs. Among which crews must you look for the farthest pair of the union?",
        "The four ends of the two pairs are enough, so six distances decide. Put a balanced tree of groups over the village numbers. An arrival or departure changes one leaf and the groups above it.",
        "`join(x, y)` returns the best of x, y and the four mixed pairs. For fast distances use depths and the meeting point of two villages, found with a table over the visiting order. The answer to `Q v` is the larger of the distances to the two ends stored at the top.",
    ],
    proof="""
    Write d for the distance. Let S be a nonempty set of crews, and let A, B in S have the greatest distance.

    **Lemma 1.** For every village v, the greatest distance from v to a crew in S is max(d(v, A), d(v, B)). Let C be any crew in S. We use a fact about trees: among the three sums d(v,C) + d(A,B), d(v,A) + d(B,C), d(v,B) + d(A,C) the two largest are equal. To see it, look at the smallest subtree that joins the four villages. It has the form of the letter H, possibly with a bar or legs of length 0. Two of the sums count the four legs and twice the bar, and the third counts only the legs. So d(v,C) + d(A,B) is at most the larger of the other two, say d(v,A) + d(B,C). Since d(B,C) ≤ d(A,B), we get d(v,C) ≤ d(v,A). The other case gives d(v,C) ≤ d(v,B).

    **Lemma 2.** Let S and T be sets with farthest pairs (A, B) and (C, D). Then some farthest pair of S ∪ T lies among A, B, C, D. Let X, Y be a farthest pair of the union. If both are in S, (A, B) is as good; the same holds for T. Let X be in S and Y in T. By Lemma 1 with v = Y, X can be replaced by A or B without loss. By Lemma 1 for T, with v the new end, Y can be replaced by C or D.

    **Program.** By Lemma 2 each node of the balanced tree holds a farthest pair of its group, or nothing for an empty group. An event changes one leaf and rebuilds the nodes above it. By Lemma 1 the pair at the top answers every question.

    **Distances.** d(a, b) = depth(a) + depth(b) − 2·depth(m), where m is the meeting point. Let a be visited before b. Among the villages visited after a, up to and including b, the child of m on the way to b occurs, and its parent is m. All these villages lie below m, so none has a parent visited earlier than m. So the earliest parent in this range is m.
    """,
    complexity="O(n log n) for the table, O(log n) per event with four distances per level, O(1) per question. O(n log n) memory.",
    failure="Storing for every village the distances to all crews in its part of the valley, in some clever decomposition with deletable heaps. It is correct but much longer, and the pair of ends makes it unnecessary.",
    transfer_q="Roads may now have negative lengths. Which step of the proof of Lemma 1 breaks, and what is a small example?",
)


def gen_e18(rng, i):
    n = rng.randint(2, 40) if i < 11 else 700
    kinds = [1, 2, 3, 2][i % 4]
    rows = []
    for v in range(2, n + 1):
        p = v - 1 if i % 3 == 0 and rng.random() < 0.9 else rng.randint(max(1, v - 6), v - 1) if i % 3 == 1 else rng.randint(1, v - 1)
        rows.append(f"{v} {p} {rng.randint(1, kinds) * (10 ** 8 if i % 2 else 1)}\n")
    rng.shuffle(rows)
    return f"{n}\n" + "".join(rows)


E18 = r"""
import random
import sys

FULL = (1 << 64) - 1

def add(x, y):                              # 64 digits 0, 1, 2 at once: (low bits, high bits), digit by digit mod 3
    a, b = x
    c, d = y
    t = (a | d) ^ (b | c)
    return (b | d) ^ t, (a | c) ^ t

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    n = data[0]
    near = [[] for _ in range(n + 1)]
    code = {}
    for j in range(1, 1 + 3 * (n - 1), 3):
        a, b, c = data[j:j + 3]
        if c not in code:
            low, high = random.getrandbits(64), random.getrandbits(64)
            while low & high:               # digit 3 does not exist: draw these places again
                again = low & high
                low = low & ~again | random.getrandbits(64) & again
                high = high & ~again | random.getrandbits(64) & again
            code[c] = (low, high)
        near[a].append((b, c))
        near[b].append((a, c))
    mark = [(0, 0)] * (n + 1)
    parent = [0] * (n + 1)
    order = [1]
    for v in order:
        for w, c in near[v]:
            if w != parent[v]:
                parent[w] = v
                mark[w] = add(mark[v], code[c])
                order.append(w)
    below = [None] * (n + 1)
    total = 0
    for v in reversed(order):
        here = mark[v]
        big = {here: 1}
        for w, _ in near[v]:
            if w == parent[v]:
                continue
            small = below[w]
            below[w] = None
            if len(small) > len(big):
                small, big = big, small
            for x, count in small.items():
                low, high = add(x, here)
                total += count * big.get((high, low), 0)    # exchanging the parts gives the negative
            for x, count in small.items():
                big[x] = big.get(x, 0) + count
        below[v] = big
    print(total)

main()
"""

exercise(
    id="B13-E18", slot="checkpoint", title="Every colour in packs of three", family="b13-triple-label-routes", skill="idea-composition", level=3080, minutes=80,
    statement="""
    A network of `n` huts is connected by `n − 1` paths, so that there is exactly one route between any two huts. Each path is marked with a colour, given as a number.

    A guide sells coloured ribbons in packs of three equal ones. On a route, each path needs one ribbon of its colour. A route is *without waste* if for every colour the number of paths with this colour is a multiple of 3. The number 0 is a multiple of 3.

    How many pairs of different huts have a route without waste?
    """,
    input="First line `n`. Then `n − 1` lines `a b c`: a path between huts `a` and `b` with colour `c`.",
    output="The number of unordered pairs.",
    constraints="1 ≤ n ≤ 10^5, 1 ≤ c ≤ 10^9",
    samples=["7\n1 2 5\n2 3 5\n3 4 5\n4 5 5\n4 6 8\n1 7 5\n"],
    tests=["1\n", "2\n1 2 1\n", "4\n1 2 9\n1 3 9\n1 4 9\n", "7\n1 2 1\n2 3 2\n3 4 1\n4 5 2\n5 6 1\n6 7 2\n", "8\n1 2 3\n2 3 3\n1 4 3\n4 5 3\n1 6 3\n5 7 3\n3 8 3\n"],
    gen=gen_e18, n=13,
    solution=E18,
    oracle=r"""
    n = int(input())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b, c = map(int, input().split())
        near[a].append((b, c)); near[b].append((a, c))
    total = 0
    for start in range(1, n + 1):
        rest, open_colours = {}, 0          # remainders of the colour counts on the current route
        work = [(start, 0, 0, False)]
        while work:
            v, came, c, leave = work.pop()
            if leave:
                old = rest[c]
                rest[c] = (old - 1) % 3
                open_colours += (rest[c] != 0) - (old != 0)
                continue
            if came:
                old = rest.get(c, 0)
                rest[c] = (old + 1) % 3
                open_colours += (rest[c] != 0) - (old != 0)
                total += open_colours == 0 and v > start
                work.append((v, came, c, True))
            for w, k in near[v]:
                if w != came:
                    work.append((w, v, k, False))
    print(total)
    """,
    wrong=[("ignores the highest hut of the route", swap(E18, "low, high = add(x, here)", "low, high = add(x, (0, 0))")),
           ("counts pairs with equal marks, as one would for packs of two", swap(E18, "total += count * big.get((high, low), 0)", "total += count * big.get(x, 0)")),
           ("checks only that the length of the route is a multiple of 3", r"""
    n = int(input())
    near = [[] for _ in range(n + 1)]
    for _ in range(n - 1):
        a, b, c = map(int, input().split())
        near[a].append(b); near[b].append(a)
    total = 0
    for start in range(1, n + 1):
        work = [(start, 0, 0)]
        while work:
            v, came, d = work.pop()
            total += v > start and d % 3 == 0
            work += [(w, v, d + 1) for w in near[v] if w != came]
    print(total)
    """)],
    hints=[
        "First take packs of two. Then a route is fine if every colour occurs an even number of times. Which single number per hut would solve this?",
        "For packs of two, the two ways up from the highest hut cancel out. With three ribbons they do not: a colour that occurs once on the common part would be counted twice, and 2 is not 0 modulo 3.",
        "For each hut take the counts of all colours modulo 3 on the way from hut 1. For huts u, v with highest common hut t the route has the counts H(u) + H(v) − 2·H(t). Modulo 3, −2 is the same as 1.",
        "So the condition is H(u) + H(v) + H(t) = 0. A row of counts per hut is too long. Give each colour a random row of 64 digits 0, 1, 2, and let H be the sum of the rows digit by digit modulo 3.",
        "The condition depends on t, so count at each t separately. Keep a dictionary from H to the number of huts below t. Join the dictionaries of the branches, always going through the smaller one: for x look up −(x + H(t)) in the larger one, and only then insert.",
        "Store 64 digits in two words: bit in `low` for digit 1, bit in `high` for digit 2. Sum of (a, b) and (c, d): `t = (a | d) ^ (b | c)`, result `((b | d) ^ t, (a | c) ^ t)`. The negative exchanges the two words.",
    ],
    proof="""
    **Condition.** Let h(v) be the row of colour counts on the way from hut 1 to v, modulo 3. For huts u, v let t be the hut on their route closest to hut 1. The ways to u and to v share exactly the way to t. So the route has the counts h(u) + h(v) − 2h(t) = h(u) + h(v) + h(t) modulo 3. It is without waste exactly when this row is zero.

    **Short marks.** Each colour c gets a random row R_c of 64 independent digits, each 0, 1 or 2 with equal probability, and H(v) is the sum of h(v)_c · R_c over all colours. If the counts of a route are all zero, so is H(u) + H(v) + H(t). If some count m_c is not zero modulo 3, fix the rows of all other colours. The sum is zero only if m_c · R_c has one particular value. Since m_c is 1 or 2, this determines each digit of R_c, and the probability is 3^−64. There are fewer than 5·10^9 pairs, so the probability of any wrong decision is below 5·10^9 · 3^−64 < 10^−20.

    **Each pair is counted once.** At hut t the dictionary starts with t itself, and the branches are added one after the other. A pair u, v with highest hut t is met exactly when the later of the two groups is joined, where t counts as the first group. The program looks for H(v) = −(H(u) + H(t)), which is the condition. When the smaller and larger dictionary are exchanged, the pairs between the two groups stay the same, and the condition is symmetric. New entries are inserted only after all look-ups, so no pair within a group is counted.

    **Digit sum.** For one digit let (a, b) mean a + 2b with not both 1. The formula with t = (a | d) ^ (b | c) can be checked for the nine combinations: for example 1 + 1: a = c = 1, t = 1 ^ 1 = 0, result (0, 1), which is 2. And 1 + 2: a = d = 1, t = 1 ^ 0 = 1, result (1 ^ 1, 1 ^ 1) = 0.

    **Time.** Let the smaller dictionary have s entries when two are joined. If at least half of them meet an equal entry in the larger one, at least s/2 entries disappear. Only n entries ever exist, so all joins of this kind cost at most 2n moves. Otherwise the new dictionary has at least 1.5·s entries. An entry is never in a smaller dictionary than before, so this can happen to it only O(log n) times.
    """,
    complexity="O(n log n) expected time with hash dictionaries, O(n) memory. Each step uses a few operations on 64-bit words.",
    failure="Using exclusive or, as for packs of two. It counts modulo 2 and cannot tell one path of a colour from three.",
    transfer_q="Now the packs contain m ribbons, with m up to 10. Which part of the condition changes, and how would you choose the random marks when m is not a prime?",
)

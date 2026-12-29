from authoring import exercise


def gen_e05(rng, i):
    n = rng.randint(1, 11)
    top = [3, 8, 30][i % 3]
    v = [rng.randint(-top, top) for _ in range(n)]
    a, b = sorted((rng.randint(-2 * top, 3 * top), rng.randint(-2 * top, 3 * top)))
    return f"{n} {a} {b}\n{' '.join(map(str, v))}\n"


exercise(
    id="B08-E05", slot="guided", title="Letters with money and bills", family="b08-subsets-in-sum-band", skill="meet-in-the-middle", level=2010, minutes=30,
    statement="""
    There are `n` closed letters on a table. Letter i contains a cheque for v euros, or a bill if v is negative. You may take any set of letters, including none.

    You want the total of what you take to lie between `lo` and `hi`, both included. How many different sets of letters do that? Two letters with the same amount are still different letters.
    """,
    input="First line `n lo hi`. Second line `n` integers v.", output="The number of sets.",
    constraints="1 ≤ n ≤ 36, −10^15 ≤ v ≤ 10^15, −10^17 ≤ lo ≤ hi ≤ 10^17",
    samples=["4 0 3\n2 -1 5 -4\n", "3 0 0\n0 0 7\n"],
    tests=["1 0 0\n5\n", "1 5 5\n5\n", "1 -9 -1\n5\n", "2 -3 -3\n-1 -2\n", "4 7 7\n7 7 7 7\n", "5 0 0\n0 0 0 0 0\n",
           "20 -4 9\n1 -1 2 -2 3 -3 4 -4 5 -5 6 -6 7 -7 8 -8 9 -9 10 -10\n",
           "30 100 140\n" + " ".join(str((i * 37) % 61 - 25) for i in range(30)) + "\n",
           "36 1000000000000000 5000000000000000\n" + " ".join(str((-1) ** i * (i % 5 + 1) * 10 ** 15 // 5) for i in range(36)) + "\n"],
    gen=gen_e05, n=11,
    solution="""
    from bisect import bisect_left, bisect_right

    def sums(part):
        out = [0]
        for x in part:
            out += [s + x for s in out]
        return out

    def main():
        n, lo, hi = map(int, input().split())
        v = list(map(int, input().split()))
        left, right = sums(v[:n // 2]), sorted(sums(v[n // 2:]))
        print(sum(bisect_right(right, hi - s) - bisect_left(right, lo - s) for s in left))

    main()
    """,
    oracle="""
    from collections import Counter
    n, lo, hi = map(int, input().split())
    ways = Counter({0: 1})
    for x in map(int, input().split()):
        grown = Counter(ways)
        for total, c in ways.items():
            grown[total + x] += c
        ways = grown
    print(sum(c for total, c in ways.items() if lo <= total <= hi))
    """,
    wrong=[("counts different totals instead of different sets", """
    from bisect import bisect_left, bisect_right
    def sums(part):
        out = {0}
        for x in part:
            out |= {s + x for s in out}
        return sorted(out)
    n, lo, hi = map(int, input().split())
    v = list(map(int, input().split()))
    left, right = sums(v[:n // 2]), sums(v[n // 2:])
    print(sum(bisect_right(right, hi - s) - bisect_left(right, lo - s) for s in left))
    """), ("skips partial sums that are already above the upper limit", """
    from bisect import bisect_left, bisect_right
    def sums(part):
        out = [0]
        for x in part:
            out += [s + x for s in out]
        return out
    n, lo, hi = map(int, input().split())
    v = list(map(int, input().split()))
    left, right = sums(v[:n // 2]), sorted(sums(v[n // 2:]))
    print(sum(bisect_right(right, hi - s) - bisect_left(right, lo - s) for s in left if s <= hi))
    """), ("leaves out the upper end of the band", """
    from bisect import bisect_left
    def sums(part):
        out = [0]
        for x in part:
            out += [s + x for s in out]
        return out
    n, lo, hi = map(int, input().split())
    v = list(map(int, input().split()))
    left, right = sums(v[:n // 2]), sorted(sums(v[n // 2:]))
    print(sum(bisect_left(right, hi - s) - bisect_left(right, lo - s) for s in left))
    """)],
    hints=[
        "You count sets, not totals. Taking nothing is one of the sets, with total 0.",
        "Second sample: 0, 0 and 7 with the band 0 to 0. The sets are: none, first, second, both zeros. That makes 4, all with the same total.",
        "Every set is a set from the first half plus a set from the second half, in exactly one way. If the first part has total s, the second must lie between lo − s and hi − s.",
        "Two lists of up to 2¹⁸ sums, duplicates included. Sort one of them, so that a band is a contiguous piece.",
        "For each s of the first list: count the entries of the sorted list that are ≤ hi − s and subtract the entries that are < lo − s. Add up.",
        "`bisect_right(right, hi - s) - bisect_left(right, lo - s)` is the size of the piece. Do not skip any s: bills in the other half can still pull the total down.",
    ],
    proof="""
    The list of a half contains one entry for each subset of that half, because each letter doubles the list: old entries without it, new entries with it. A set of all letters corresponds to exactly one pair (left subset, right subset), and its total is the sum of the two entries. For a fixed left entry s, the total is in [lo, hi] exactly when the right entry is in [lo − s, hi − s]. In a sorted list these entries are contiguous, and the difference of the two positions is their number, equal entries included. Summing over all left entries counts every valid set once.
    """,
    complexity="O(2ⁿᐟ²·n) time and O(2ⁿᐟ²) memory: 2¹⁸ lookups in a list of 2¹⁸ numbers for n = 36. Sums stay below 3.6·10¹⁶ and the shifted limits below 1.4·10¹⁷, so 64 bits are enough. The count is at most 2³⁶.",
    failure="Removing duplicates or stopping early. Equal totals belong to different sets, and with negative amounts a partial total above the limit is not lost.",
    transfer_q="Now at most five letters may be taken. How do you change the lists, and how many lookups are needed?",
    cpp=r"""
    #include <algorithm>
    #include <iostream>
    #include <vector>

    static std::vector<long long> sums(const std::vector<long long>& part) {
        std::vector<long long> out{0};
        out.reserve(std::size_t{1} << part.size());
        for (long long x : part) {
            const std::size_t size = out.size();
            for (std::size_t i = 0; i < size; ++i) out.push_back(out[i] + x);
        }
        return out;
    }

    int main() {
        int n;
        long long lo, hi;
        if (!(std::cin >> n >> lo >> hi)) return 1;
        std::vector<long long> first, second;
        for (int i = 0; i < n; ++i) {
            long long v;
            std::cin >> v;
            (i < n / 2 ? first : second).push_back(v);
        }
        const auto left = sums(first);
        auto right = sums(second);
        std::sort(right.begin(), right.end());
        long long count = 0;
        for (long long s : left) {
            count += std::upper_bound(right.begin(), right.end(), hi - s)
                   - std::lower_bound(right.begin(), right.end(), lo - s);
        }
        std::cout << count << '\n';
    }
    """,
    rust="""
    use std::io::Read;

    fn sums(part: &[i64]) -> Vec<i64> {
        let mut out = Vec::with_capacity(1 << part.len());
        out.push(0);
        for &x in part {
            for i in 0..out.len() {
                out.push(out[i] + x);
            }
        }
        out
    }

    fn main() {
        let mut text = String::new();
        std::io::stdin().read_to_string(&mut text).expect("input");
        let mut numbers = text.split_ascii_whitespace().map(|t| t.parse::<i64>().expect("integer"));
        let n = numbers.next().expect("n") as usize;
        let lo = numbers.next().expect("lo");
        let hi = numbers.next().expect("hi");
        let values: Vec<i64> = numbers.take(n).collect();
        let (first, second) = values.split_at(n / 2);
        let left = sums(first);
        let mut right = sums(second);
        right.sort_unstable();
        let count: usize = left
            .iter()
            .map(|s| right.partition_point(|&x| x <= hi - s) - right.partition_point(|&x| x < lo - s))
            .sum();
        println!("{count}");
    }
    """,
)

exercise(
    id="B08-E06", slot="guided", title="Exactly one bell", family="b08-exactly-one-period", skill="inclusion-exclusion", level=2000, minutes=30,
    statement="""
    A tower has `k` bells. Bell i rings at every minute that is a multiple of a: at minute a, 2a, 3a and so on. Different bells may have the same period.

    During the minutes 1 to `t`, how many minutes are there in which exactly one bell rings?
    """,
    input="First line `t k`. Second line the `k` periods.", output="The number of minutes with exactly one ringing bell.",
    constraints="1 ≤ t ≤ 10^18, 1 ≤ k ≤ 16, 1 ≤ a ≤ 10^18",
    samples=["12 2\n2 3\n", "100 3\n4 6 10\n"],
    tests=["10 1\n3\n", "10 1\n11\n", "30 2\n5 5\n", "30 3\n1 2 3\n", "1000000000000000000 3\n2 3 7\n", "999999999999999999 4\n6 10 15 6\n",
           "1000000000000000000 2\n1000000000000000000 2\n", "5000 16\n2 3 5 7 11 13 17 19 23 29 31 37 41 43 47 53\n", "60 4\n2 2 2 2\n",
           "1000000000000000000 5\n12 18 20 45 8\n"],
    gen=lambda rng, i: (lambda k: f"{rng.randint(1, [40, 300, 3000][i % 3])} {k}\n{' '.join(str(rng.randint(1 + i % 2, 12)) for _ in range(k))}\n")(rng.randint(2, 7)),
    n=12,
    solution="""
    from math import gcd

    def main():
        t, k = map(int, input().split())
        periods = list(map(int, input().split()))
        answer = 0

        def choose(i, common, size):
            # sets that extend the current one with bells i, i+1, ...
            nonlocal answer
            for j in range(i, k):
                bigger = common // gcd(common, periods[j]) * periods[j]
                if bigger <= t:
                    weight = (size + 1) if size % 2 == 0 else -(size + 1)
                    answer += weight * (t // bigger)
                    choose(j + 1, bigger, size + 1)

        choose(0, 1, 0)
        print(answer)

    main()
    """,
    oracle="""
    from math import lcm
    t, k = map(int, input().split())
    a = list(map(int, input().split()))
    small = [x for x in a if x <= t]
    cycle = lcm(*small) if small else 1
    def count(upto):
        ring = [0] * (upto + 1)
        for x in small:
            for m in range(x, upto + 1, x):
                ring[m] += 1
        return sum(r == 1 for r in ring)
    if t <= 200000:
        print(count(t))
    elif cycle <= 200000:
        print(t // cycle * count(cycle) + count(t % cycle))
    else:                      # only used for a period close to t together with 2
        far = [x for x in small if x > 200000]
        near = [x for x in small if x <= 200000]
        small = near
        cycle = lcm(*near)
        base = t // cycle * count(cycle) + count(t % cycle)
        for x in far:
            assert t // x == 1 and len(far) == 1
            base += {0: 1, 1: -1}.get(sum(x % y == 0 for y in near), 0)
        print(base)
    """,
    wrong=[("counts minutes with at least one bell", """
    from math import lcm
    t, k = map(int, input().split())
    a = list(map(int, input().split()))
    def go(i, c, sign):
        s = 0
        for j in range(i, k):
            b = lcm(c, a[j])
            if b <= t:
                s += sign * (t // b) + go(j + 1, b, -sign)
        return s
    print(go(0, 1, 1))
    """), ("subtracts pairs once and stops caring about larger groups", """
    from math import lcm
    t, k = map(int, input().split())
    a = list(map(int, input().split()))
    s = sum(t // x for x in a)
    for i in range(k):
        for j in range(i):
            s -= 2 * (t // lcm(a[i], a[j]))
    print(s)
    """), ("multiplies the periods", """
    t, k = map(int, input().split())
    a = list(map(int, input().split()))
    def go(i, c, size):
        s = 0
        for j in range(i, k):
            b = c * a[j]
            if b <= t:
                s += (size + 1) * (1 if size % 2 == 0 else -1) * (t // b) + go(j + 1, b, size + 1)
        return s
    print(go(0, 1, 0))
    """)],
    hints=[
        "Two bells with the same period always ring together. How many good minutes do they produce?",
        "First sample: bell 2 rings at 2, 4, 6, 8, 10, 12 and bell 3 at 3, 6, 9, 12. Together 10 rings. Minutes 6 and 12 must not count at all. How much must you subtract per such minute?",
        "Take a minute with exactly c ringing bells. It is seen C(c, s) times when you go through all groups of size s. Choose a weight for each size so that the total is 1 for c = 1 and 0 for c > 1.",
        "For a group of bells, the minutes in which all of them ring are the multiples of their lcm: t div lcm. Go through the groups recursively and stop when the lcm exceeds t.",
        "Size 1 gets the weight 1, size 2 gets −2. Test size 3: a minute with three bells has 3·1 − 3·2 + 1·w = 0, so w = 3. The pattern is +s for odd s and −s for even s.",
        "`bigger = common // gcd(common, a) * a`. If `bigger <= t`, add `weight * (t // bigger)` and continue with the later bells.",
    ],
    proof="""
    Consider a minute with exactly c ≥ 1 ringing bells. A group S contributes to this minute exactly when all its bells ring, so S is a subset of these c bells. The minute is counted Σ C(c, s)·(−1)^(s+1)·s times over s = 1 … c. Since s·C(c, s) = c·C(c − 1, s − 1), the sum is c·Σ C(c − 1, j)·(−1)^j over j = 0 … c − 1, which is c·(1 − 1)^(c−1). That is 1 for c = 1 and 0 for c ≥ 2. Minutes without bells are never counted. Groups whose lcm exceeds t have no common minute up to t, and neither has any larger group, so skipping them changes nothing.
    """,
    complexity="At most 2¹⁶ − 1 groups with one gcd each, so O(2ᵏ·log t). In C++ and Rust the product inside the lcm can pass 2⁶⁴: compare `a / g > t / common` before multiplying. The partial sums stay below 2¹⁶·16·10¹⁸, so use 128-bit integers there.",
    failure="Using the weights for “at least one”. A minute with two bells must be counted zero times, so pairs are subtracted twice.",
    transfer_q="Now count the minutes in which exactly two bells ring. Which weight does a group of size s get?",
)


def gen_e07(rng, i):
    a = rng.randint(0, [150, 3000, 10 ** 6][i % 3])
    if i % 4 == 3:
        a = 10 ** rng.randint(5, 17) - rng.randint(1, 1500)
    return f"{a} {a + rng.randint(0, 2500)} {rng.randint(1, 4 + i % 4)}\n"


exercise(
    id="B08-E07", slot="guided", title="Plates with exactly k digits in use", family="b08-distinct-digit-count", skill="digit-dp", level=2020, minutes=35,
    statement="""
    A workshop engraves the numbers from `a` to `b` on metal plates, without leading zeros. It has one stamp for each digit. For a plate it needs exactly those stamps whose digit occurs in the number: 1337 needs the three stamps 1, 3 and 7. The number 0 needs the stamp 0.

    How many of the plates need exactly `k` different stamps?
    """,
    input="Three integers `a b k`.", output="The number of plates.",
    constraints="0 ≤ a ≤ b ≤ 10^18, 1 ≤ k ≤ 10",
    samples=["95 112 2\n", "0 10 1\n"],
    tests=["0 0 1\n", "0 0 2\n", "0 9 1\n", "100 100 2\n", "7 7 1\n", "0 1000 2\n", "0 1000000000000000000 10\n", "0 1000000000000000000 2\n",
           "0 1000000000000 5\n", "999999999999998000 1000000000000000000 2\n", "1022 1022 3\n", "1000 1111 3\n"],
    gen=gen_e07, n=14,
    solution="""
    from functools import cache

    @cache
    def free(left, used, k):
        # ways to append `left` arbitrary digits when `used` different ones have occurred
        if used > k:
            return 0
        if left == 0:
            return 1 if used == k else 0
        return used * free(left - 1, used, k) + (10 - used) * free(left - 1, used + 1, k)

    def up_to(limit, k):
        if limit < 0:
            return 0
        digits = [int(c) for c in str(limit)]
        size = len(digits)
        count = 1 if k == 1 else 0                        # the number 0
        for length in range(1, size):                     # shorter numbers
            count += 9 * free(length - 1, 1, k)
        seen = set()
        for i, top in enumerate(digits):                  # same length, first smaller digit at i
            for d in range(1 if i == 0 else 0, top):
                count += free(size - 1 - i, len(seen | {d}), k)
            seen.add(top)
        if limit > 0 and len(seen) == k:
            count += 1
        return count

    def main():
        a, b, k = map(int, input().split())
        print(up_to(b, k) - up_to(a - 1, k))

    main()
    """,
    oracle="""
    from math import comb
    a, b, k = map(int, input().split())
    if b - a <= 20000:
        print(sum(len(set(str(x))) == k for x in range(a, b + 1)))
    else:
        # 0 .. 10^e: strings of length L with exactly k digits, nine tenths start with a nonzero digit
        e = len(str(b)) - 1
        assert a == 0 and b == 10 ** e
        total = (k == 1) + (k == 2)
        for length in range(1, e + 1):
            onto = sum((-1) ** j * comb(k, j) * (k - j) ** length for j in range(k + 1))
            total += comb(10, k) * onto * 9 // 10
        print(total)
    """,
    wrong=[("counts leading zeros as a used digit", """
    from functools import cache
    a, b, k = map(int, input().split())
    def f(limit):
        if limit < 0:
            return 0
        s = str(limit).zfill(19)
        @cache
        def go(i, used, tight):
            if i == len(s):
                return int(bin(used).count("1") == k)
            top = int(s[i]) if tight else 9
            return sum(go(i + 1, used | 1 << d, tight and d == top) for d in range(top + 1))
        return go(0, 0, True)
    print(f(b) - f(a - 1))
    """), ("forgets that the number 0 needs a stamp", """
    from functools import cache
    a, b, k = map(int, input().split())
    def f(limit):
        if limit < 0:
            return 0
        s = str(limit)
        @cache
        def go(i, used, tight):
            if i == len(s):
                return int(bin(used).count("1") == k)
            top = int(s[i]) if tight else 9
            return sum(go(i + 1, 0 if used == 0 and d == 0 else used | 1 << d, tight and d == top) for d in range(top + 1))
        return go(0, 0, True)
    print(f(b) - f(a - 1))
    """), ("leaves out the plate a", """
    from functools import cache
    a, b, k = map(int, input().split())
    def f(limit):
        s = str(limit)
        @cache
        def go(i, used, tight):
            if i == len(s):
                return int(max(1, bin(used).count("1")) == k)
            top = int(s[i]) if tight else 9
            return sum(go(i + 1, 0 if used == 0 and d == 0 else used | 1 << d, tight and d == top) for d in range(top + 1))
        return go(0, 0, True)
    print(f(b) - f(a))
    """)],
    hints=[
        "Leading zeros are not engraved. Which plates between 0 and 10 need exactly one stamp?",
        "All of 0 to 9 need one stamp and 10 needs two. If you write 7 as 07, you would wrongly need the stamp 0.",
        "Count from 0 to b and subtract the count from 0 to a − 1. For a free rest of the number, how many different digits were used is enough; which ones does not matter.",
        "`free(left, used)`: the number of ways to append `left` digits. A next digit is one of the `used` old ones, or one of the 10 − used new ones.",
        "Count separately: the number 0, numbers shorter than the limit (first digit 1 to 9, rest free), numbers of the same length grouped by the first position where they are smaller, and the limit itself.",
        "`free(left, used) = used * free(left - 1, used) + (10 - used) * free(left - 1, used + 1)`, and `free(0, used)` is 1 exactly when `used == k`.",
    ],
    proof="""
    Every number x with 0 ≤ x ≤ limit falls into exactly one group: x = 0, x has fewer digits than the limit, x has the same length and is first smaller at some position i, or x equals the limit. In the second group the first digit has 9 choices and one digit is used. In the third group the prefix before i equals the limit's prefix and the digit at i is smaller, not 0 at the first position. After that everything is free. For free positions, the number of completions depends only on how many different digits have occurred, because permuting the digit names maps completions to completions. The recurrence splits by whether the next digit is old or new. So `up_to` counts correctly, and the difference gives the range from a to b.
    """,
    complexity="O(D·k) values of `free` and O(10·D) steps per limit with D = 19 digits. Counts stay below 10¹⁸ + 1.",
    failure="Treating leading zeros as digits. Then 7 seems to need the stamps 0 and 7, and all short numbers are counted for the wrong k.",
    transfer_q="Now the plate must use exactly k stamps and be divisible by 7. Which facts about the prefix does the free part need now?",
)


def gen_e08(rng, i):
    n = rng.randint(1, 6)
    length = rng.randint(n + 1, 20)
    xs = sorted(rng.sample(range(1, length), n))
    return f"{n} {length}\n" + "".join(f"{x} {rng.randint(0, 9)}\n" for x in xs)


exercise(
    id="B08-E08", slot="guided", title="Taking down the lanterns", family="b08-remove-between-neighbours", skill="interval-dp", level=2030, minutes=35,
    statement="""
    A rope of length `L` hangs between two posts at positions 0 and L. On it hang `n` lanterns at different positions.

    You take the lanterns down one at a time, in any order. When you unhook a lantern of weight w, the rope swings between its nearest remaining neighbours on the left and right, which may be a lantern or a post. The effort is w times the distance between these two neighbours. The posts always stay.

    Find the smallest total effort.
    """,
    input="First line `n L`. Then `n` lines `x w`, sorted by increasing position x.", output="The smallest total effort.",
    constraints="1 ≤ n ≤ 300, 1 ≤ x < L ≤ 10^9, all x different, 0 ≤ w ≤ 10^6",
    samples=["3 10\n2 5\n4 1\n9 3\n", "2 10\n1 1\n9 9\n"],
    tests=["1 5\n2 7\n", "2 10\n5 1\n6 1\n", "4 10\n1 9\n2 0\n3 9\n4 0\n", "5 100\n10 1\n20 2\n50 3\n80 2\n90 1\n", "3 1000000000\n1 1000000\n2 1000000\n999999999 1000000\n",
           "4 12\n3 4\n5 4\n7 4\n9 4\n"],
    gen=gen_e08, n=14,
    solution="""
    def main():
        n, length = map(int, input().split())
        x, w = [0], [0]
        for _ in range(n):
            a, b = map(int, input().split())
            x.append(a)
            w.append(b)
        x.append(length)
        m = n + 2
        # best[l][r]: everything strictly between l and r is taken down, l and r still hang
        best = [[0] * m for _ in range(m)]
        for width in range(2, m):
            for l in range(m - width):
                r = l + width
                span = x[r] - x[l]
                row = best[l]
                row[r] = min(row[k] + best[k][r] + w[k] * span for k in range(l + 1, r))
        print(best[0][m - 1])

    main()
    """,
    oracle="""
    from itertools import permutations
    n, length = map(int, input().split())
    lamps = [tuple(map(int, input().split())) for _ in range(n)]
    best = None
    for order in permutations(range(n)):
        hanging = set(range(n))
        effort = 0
        for i in order:
            hanging.discard(i)
            left = max([lamps[j][0] for j in hanging if j < i], default=0)
            right = min([lamps[j][0] for j in hanging if j > i], default=length)
            effort += lamps[i][1] * (right - left)
        best = effort if best is None else min(best, effort)
    print(best)
    """,
    wrong=[("always unhooks the lantern that is cheapest right now", """
    n, length = map(int, input().split())
    p = [(0, 0)] + [tuple(map(int, input().split())) for _ in range(n)] + [(length, 0)]
    total = 0
    while len(p) > 2:
        c, i = min((p[i][1] * (p[i + 1][0] - p[i - 1][0]), i) for i in range(1, len(p) - 1))
        total += c
        del p[i]
    print(total)
    """), ("heaviest lantern first", """
    n, length = map(int, input().split())
    p = [(0, 0)] + [tuple(map(int, input().split())) for _ in range(n)] + [(length, 0)]
    total = 0
    while len(p) > 2:
        i = max(range(1, len(p) - 1), key=lambda i: p[i][1])
        total += p[i][1] * (p[i + 1][0] - p[i - 1][0])
        del p[i]
    print(total)
    """), ("splits the row at the lantern that is taken first", """
    n, length = map(int, input().split())
    p = [(0, 0)] + [tuple(map(int, input().split())) for _ in range(n)] + [(length, 0)]
    m = n + 2
    best = [[0] * m for _ in range(m)]
    for width in range(2, m):
        for l in range(m - width):
            r = l + width
            best[l][r] = min(best[l][k] + best[k][r] + p[k][1] * (p[k + 1][0] - p[k - 1][0]) for k in range(l + 1, r))
    print(best[0][m - 1])
    """)],
    hints=[
        "The price of a lantern depends on what is still hanging next to it. A heavy lantern should go while its neighbours are close.",
        "Second sample: positions 1 and 9 with weights 1 and 9. Heavy first: 9·(10 − 1) + 1·10 = 91. Light first: 1·9 + 9·10 = 99. The order matters.",
        "After the first removal its two neighbours see each other, so left and right are not separate. Which removal does leave two separate sides?",
        "Consider the lantern k that is taken *last* between l and r. Its neighbours are then exactly l and r. Until then it shields the two sides from each other. Store the best effort for every pair (l, r).",
        "best[l][r] = minimum over k between l and r of best[l][k] + best[k][r] + w[k]·(x[r] − x[l]). Neighbouring l and r give 0. Increase the distance r − l step by step.",
        "Add the posts as positions 0 and L to the list. The answer is `best[0][n + 1]`, and the outer loop is `for width in range(2, n + 2)`.",
    ],
    proof="""
    Fix l and r, both still hanging, and an order for all lanterns strictly between them. Let k be the last one. At that moment nothing else hangs between l and r, so its effort is w_k·(x_r − x_l), whatever happened before. All other lanterns between l and r are removed while l, k and r hang. For those left of k, the nearest neighbours lie in [l, k], and for those right of k in [k, r]. So the two groups do not influence each other, and each can be done with its own smallest effort, interleaved in any way. Minimising over k gives the recurrence. The empty gap costs 0, and larger gaps read only smaller ones.
    """,
    complexity="About n³/6 steps, which is 4.6 million for n = 300, and O(n²) memory. The total is at most 300 · 10⁶ · 10⁹ = 3·10¹⁷, so use 64 bits.",
    failure="Splitting at the first removal. Afterwards the lanterns on both sides can become direct neighbours, so their costs are not independent.",
    transfer_q="The effort is now w times the distance to the *nearer* of the two neighbours. Does the same recurrence still work? Which sentence of the proof do you have to check?",
)
